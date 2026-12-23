"""Application service orchestrating Backend -> AI Service B3 + V2 Contextual Assistant bridge."""

from __future__ import annotations

import re
from typing import Any

from app.application.auth_service import AuthService, SessionClaims
from app.application.errors import (
    AiConsentDeniedError,
    AiDraftLockedError,
    ResourceNotFoundError,
)
from app.application.ports import (
    AiAdvisorPort,
    ConsentWriteRepository,
    MerchantReadRepository,
)
from app.pii import mask_text


def _mask_order_payload(order: dict[str, Any], consent_fields: dict[str, Any]) -> dict[str, Any]:
    masked_evidence = []
    for item in order.get("evidence") or ():
        if not isinstance(item, dict):
            continue
        masked_evidence.append(
            {
                "source": item.get("source", "System"),
                "record_id": item.get("record_id", ""),
                "summary": mask_text(str(item.get("summary") or "")),
                "amount_vnd": item.get("amount_vnd"),
                "mismatch": item.get("mismatch"),
            }
        )
    return {
        "order_id": order["order_id"],
        "merchant_id": order["merchant_id"],
        "channel_code": order["channel_code"],
        "method_code": order.get("method_code"),
        "root_cause_code": order["root_cause_code"],
        "contributing_signals": list(order.get("contributing_signals") or ()),
        "open_exposure_vnd": int(order["open_exposure_vnd"]),
        "changes_books": bool(order["changes_books"]),
        "approval_level": int(order["approval_level"]),
        "order_time": order.get("order_time"),
        "gmv_vnd": order.get("gmv_vnd"),
        "seller_basis_vnd": order.get("seller_basis_vnd"),
        "customer_payable_vnd": order.get("customer_payable_vnd"),
        "fees": order.get("fees"),
        "contractual_net_vnd": order.get("contractual_net_vnd"),
        "estimated_net_vnd": order.get("estimated_net_vnd"),
        "rail_assumption": bool(order.get("rail_assumption", False)),
        "expected_payout_date": order.get("expected_payout_date"),
        "owner_team": order.get("owner_team"),
        "evidence": masked_evidence,
        **consent_fields,
    }


def _locale(client_payload: dict[str, Any]) -> str:
    return "en" if client_payload.get("locale") == "en" else "vi"


def _infer_purposes_from_record(consent_record: dict[str, Any] | None) -> dict[str, bool]:
    if not consent_record or str(consent_record.get("status") or "").upper() != "GRANTED":
        return {"data_processing": False, "ai_explanation": False, "vpbank_sharing": False}
    raw = str(consent_record.get("purpose") or "")
    lower = raw.lower()
    tokens = raw.replace(",", " ").split()
    return {
        "data_processing": (
            "data_processing" in lower
            or "nạp dữ liệu" in lower
            or "xử lý dữ liệu" in lower
        ),
        "ai_explanation": (
            "ai_explanation" in lower
            or "giải thích" in lower
            or "trí tuệ nhân tạo" in lower
            or any(tok == "AI" for tok in tokens)
        ),
        "vpbank_sharing": (
            "vpbank_sharing" in lower
            or "vpbank" in lower
            or "dòng tiền" in lower
            or "hạn mức" in lower
            or "ngân hàng" in lower
        ),
    }


_MERCHANT_ID_RE = re.compile(r"(?<![A-Za-z0-9])MCH-\d+(?![A-Za-z0-9])", re.IGNORECASE)

_UNTRUSTED_CLIENT_FIELDS = frozenset(
    {
        "consent_source",
        "consent_status",
        "consent_granted",
        "consent_ai_granted",
        "consent_vpbank_granted",
        "actor_role",
        "authorized_merchant_ids",
    }
)


def _strip_untrusted_fields(payload: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in payload.items() if k not in _UNTRUSTED_CLIENT_FIELDS}


def _resolve_consent_fields(
    consent_record: dict[str, Any] | None,
    *,
    db_purpose_summary: dict[str, Any] | None = None,
    require_vpbank: bool = False,
) -> dict[str, Any]:
    api_status = str((consent_record or {}).get("status") or "").upper()
    system_revoked = bool((db_purpose_summary or {}).get("system_revoked"))

    if api_status == "REVOKED" or system_revoked:
        raise AiConsentDeniedError(
            "Merchant consent has been REVOKED — AI access is denied (fail-closed)."
        )

    if db_purpose_summary is not None and db_purpose_summary.get("has_records"):
        purposes = db_purpose_summary.get("purposes") or {}
        ai_ok = bool(purposes.get("ai_explanation", False))
        vpbank_ok = bool(purposes.get("vpbank_sharing", False))
    elif api_status == "GRANTED":
        inferred = _infer_purposes_from_record(consent_record)
        ai_ok = inferred["ai_explanation"]
        vpbank_ok = inferred["vpbank_sharing"]
    else:
        # DB status is PENDING or missing -> fail closed, never trust client booleans
        ai_ok = False
        vpbank_ok = False

    if require_vpbank and not (ai_ok and vpbank_ok):
        raise AiConsentDeniedError(
            "Dual consent (ai_explanation and vpbank_sharing) is required in DB for RM/bank queries."
        )
    if not ai_ok:
        raise AiConsentDeniedError(
            "AI explanation consent is PENDING or not granted in DB (fail-closed)."
        )
    return {
        "consent_status": "GRANTED",
        "consent_granted": True,
        "consent_ai_granted": ai_ok,
        "consent_vpbank_granted": vpbank_ok,
    }


class AiBridgeService:
    """Backend application service mediating all browser requests to the internal AI Service."""

    def __init__(
        self,
        *,
        repository: MerchantReadRepository,
        ai_advisor: AiAdvisorPort,
        consent_writer: ConsentWriteRepository | None = None,
    ) -> None:
        self._repository = repository
        self._ai = ai_advisor
        self._consent_writer = consent_writer

    def _require_order(
        self, order_id: str, session: SessionClaims
    ) -> dict[str, Any]:
        AuthService.require_order_level_access(session)
        self._repository.ensure_ready()
        order = self._repository.order(order_id)
        if order is None:
            raise ResourceNotFoundError(f"Order not found: {order_id}")
        AuthService.require_merchant_access(session, order["merchant_id"])
        return order

    def _require_merchant(
        self, merchant_id: str, session: SessionClaims
    ) -> dict[str, Any]:
        AuthService.require_merchant_access(session, merchant_id)
        self._repository.ensure_ready()
        dashboard = self._repository.dashboard(merchant_id)
        if dashboard is None:
            raise ResourceNotFoundError(f"Merchant not found: {merchant_id}")
        return dashboard

    def _load_db_purpose_summary(self, merchant_id: str) -> dict[str, Any] | None:
        if self._consent_writer is None:
            return None
        try:
            return self._consent_writer.get_purpose_consents(merchant_id)
        except Exception as exc:
            raise AiConsentDeniedError("Consent lookup failed (fail-closed).") from exc

    def _resolve_merchant_consent(
        self,
        merchant_id: str,
        *,
        require_vpbank: bool = False,
    ) -> dict[str, Any]:
        try:
            consent_rec = self._repository.consent(merchant_id)
        except AiConsentDeniedError:
            raise
        except Exception as exc:
            raise AiConsentDeniedError("Consent lookup failed (fail-closed).") from exc
        db_summary = self._load_db_purpose_summary(merchant_id)
        return _resolve_consent_fields(
            consent_rec,
            db_purpose_summary=db_summary,
            require_vpbank=require_vpbank,
        )

    def _authorized_merchants_for_assistant(
        self,
        session: SessionClaims,
        *,
        checked_merchant_id: str,
    ) -> list[str]:
        if session.actor_role != "rm_vpbank":
            return list(session.authorized_merchant_ids)
        consented: list[str] = []
        for mid in session.authorized_merchant_ids:
            if mid == checked_merchant_id:
                consented.append(mid)
                continue
            try:
                self._resolve_merchant_consent(mid, require_vpbank=True)
            except AiConsentDeniedError:
                continue
            consented.append(mid)
        return consented

    def explain_order(
        self,
        order_id: str,
        consent_override: dict[str, Any],
        *,
        session: SessionClaims,
    ) -> dict[str, Any]:
        order = self._require_order(order_id, session=session)
        consent_fields = self._resolve_merchant_consent(order["merchant_id"])
        return self._ai.explain_order(
            {**_mask_order_payload(order, consent_fields), "locale": _locale(consent_override)}
        )

    def generate_draft(
        self,
        order_id: str,
        draft_type: str,
        consent_override: dict[str, Any],
        *,
        session: SessionClaims,
    ) -> dict[str, Any]:
        order = self._require_order(order_id, session=session)
        consent_fields = self._resolve_merchant_consent(order["merchant_id"])
        rc = str(order.get("root_cause_code") or "").upper()
        if rc == "IN_TRANSIT":
            raise AiDraftLockedError(
                "Đơn đang trong hạn quyết toán (IN_TRANSIT) — chưa được lập nháp khiếu nại hay xử lý."
            )
        if rc == "NONE":
            raise AiDraftLockedError(
                "Đơn hàng đã đối soát khớp (NONE) — không phát sinh nháp xử lý."
            )
        payload = {
            **_mask_order_payload(order, consent_fields),
            "draft_type": draft_type,
            "locale": _locale(consent_override),
        }
        return self._ai.generate_draft(payload)

    def suggest_vpbank(
        self,
        order_id: str,
        consent_override: dict[str, Any],
        *,
        session: SessionClaims,
    ) -> dict[str, Any]:
        _ = consent_override
        order = self._require_order(order_id, session=session)
        consent_fields = self._resolve_merchant_consent(order["merchant_id"])
        return self._ai.suggest_vpbank(_mask_order_payload(order, consent_fields))

    def advise_vpbank(
        self,
        merchant_id: str,
        payload: dict[str, Any],
        *,
        session: SessionClaims,
    ) -> dict[str, Any]:
        self._require_merchant(merchant_id, session=session)
        consent_fields = self._resolve_merchant_consent(
            merchant_id,
            require_vpbank=(session.actor_role == "rm_vpbank"),
        )
        forwarded = _strip_untrusted_fields(payload)
        return self._ai.advise_vpbank({**forwarded, "merchant_id": merchant_id, **consent_fields})

    def summarize_period(
        self,
        merchant_id: str,
        payload: dict[str, Any],
        *,
        session: SessionClaims,
    ) -> dict[str, Any]:
        self._require_merchant(merchant_id, session=session)
        consent_fields = self._resolve_merchant_consent(
            merchant_id,
            require_vpbank=(session.actor_role == "rm_vpbank"),
        )
        forwarded = _strip_untrusted_fields(payload)
        return self._ai.summarize_period({**forwarded, "merchant_id": merchant_id, **consent_fields})

    def summarize_cashflow(
        self,
        merchant_id: str,
        payload: dict[str, Any],
        *,
        session: SessionClaims,
    ) -> dict[str, Any]:
        self._require_merchant(merchant_id, session=session)
        effective_payload = _strip_untrusted_fields(payload)
        if session.actor_role == "rm_vpbank":
            effective_payload["perspective"] = "bank"
        require_vpbank = (
            effective_payload.get("perspective") == "bank"
            or session.actor_role == "rm_vpbank"
        )
        consent_fields = self._resolve_merchant_consent(
            merchant_id,
            require_vpbank=require_vpbank,
        )
        return self._ai.summarize_cashflow(
            {**effective_payload, "merchant_id": merchant_id, **consent_fields}
        )

    def assistant_query(
        self,
        payload: dict[str, Any],
        *,
        session: SessionClaims,
    ) -> dict[str, Any]:
        raw_page_ctx = payload.get("page_context")
        page_ctx = raw_page_ctx if isinstance(raw_page_ctx, dict) else {}
        merchant_id = str(page_ctx.get("merchant_id") or "").strip()
        if not merchant_id:
            raise ResourceNotFoundError("Missing merchant_id in page_context")
        self._require_merchant(merchant_id, session=session)

        require_vpbank = session.actor_role == "rm_vpbank"
        consent_fields = self._resolve_merchant_consent(
            merchant_id,
            require_vpbank=require_vpbank,
        )
        authorized_merchants = self._authorized_merchants_for_assistant(
            session,
            checked_merchant_id=merchant_id,
        )
        authorized_merchant_set = {mid.upper() for mid in authorized_merchants}

        raw_history = payload.get("history")
        history_items = raw_history if isinstance(raw_history, list) else []
        sanitized_history: list[dict[str, Any]] = []
        for turn in history_items:
            if not isinstance(turn, dict):
                continue
            turn_merchant = str(turn.get("merchant_id") or "").strip()
            if turn_merchant != merchant_id:
                continue
            raw_content = str(turn.get("content") or "")
            if require_vpbank and any(
                mentioned.upper() not in authorized_merchant_set
                for mentioned in _MERCHANT_ID_RE.findall(raw_content)
            ):
                continue
            raw_role = str(turn.get("role") or "user").strip().lower()
            safe_role = "assistant" if raw_role == "assistant" else "user"
            raw_order = turn.get("order_id")
            safe_order = (
                None
                if require_vpbank
                else (str(raw_order).strip() or None if raw_order is not None else None)
            )
            sanitized_history.append(
                {
                    "role": safe_role,
                    "content": mask_text(raw_content),
                    "merchant_id": merchant_id,
                    "order_id": safe_order,
                }
            )
        sanitized_history = sanitized_history[-20:]

        forwarded: dict[str, Any] = {
            **_strip_untrusted_fields(payload),
            "question": mask_text(str(payload.get("question") or "")),
            "history": sanitized_history,
            **consent_fields,
            # Server-verified session always overrides client-supplied RBAC fields
            "actor_role": session.actor_role,
            "authorized_merchant_ids": authorized_merchants,
        }
        return self._ai.assistant_query(forwarded)

    def get_investigation(
        self,
        investigation_id: str,
        *,
        merchant_id: str,
        session: SessionClaims,
    ) -> dict[str, Any]:
        AuthService.require_order_level_access(session)
        self._require_merchant(merchant_id, session=session)
        self._resolve_merchant_consent(merchant_id)
        report = self._ai.get_investigation(investigation_id, merchant_id=merchant_id)
        if report is None:
            raise ResourceNotFoundError(f"Investigation not found: {investigation_id}")
        return report
