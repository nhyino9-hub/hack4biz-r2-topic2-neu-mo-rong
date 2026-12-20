"""Application service orchestrating Backend -> AI Service B3 + V2 Contextual Assistant bridge."""

from __future__ import annotations

from typing import Any

from app.application.errors import ResourceNotFoundError
from app.application.ports import AiAdvisorPort, MerchantReadRepository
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
        "root_cause_code": order["root_cause_code"],
        "open_exposure_vnd": int(order["open_exposure_vnd"]),
        "changes_books": bool(order["changes_books"]),
        "approval_level": int(order["approval_level"]),
        "order_time": order.get("order_time"),
        "gmv_vnd": order.get("gmv_vnd"),
        "seller_basis_vnd": order.get("seller_basis_vnd"),
        "customer_payable_vnd": order.get("customer_payable_vnd"),
        "fees": order.get("fees"),
        "contractual_net_vnd": order.get("contractual_net_vnd"),
        "expected_payout_date": order.get("expected_payout_date"),
        "owner_team": order.get("owner_team"),
        "evidence": masked_evidence,
        **consent_fields,
    }


def _resolve_consent_fields(
    consent_record: dict[str, Any] | None,
    override: dict[str, Any],
) -> dict[str, Any]:
    api_status = str((consent_record or {}).get("status") or "").upper()
    if api_status == "REVOKED":
        return {
            "consent_status": "REVOKED",
            "consent_granted": False,
            "consent_ai_granted": False,
            "consent_vpbank_granted": False,
        }
    return {
        "consent_status": override.get("consent_status") or ("GRANTED" if override.get("consent_ai_granted") or override.get("consent_granted") else None),
        "consent_granted": override.get("consent_granted"),
        "consent_ai_granted": override.get("consent_ai_granted"),
        "consent_vpbank_granted": override.get("consent_vpbank_granted"),
    }


class AiBridgeService:
    """Backend application service mediating all browser requests to the internal AI Service."""

    def __init__(
        self,
        *,
        repository: MerchantReadRepository,
        ai_advisor: AiAdvisorPort,
    ) -> None:
        self._repository = repository
        self._ai = ai_advisor

    def _require_order(self, order_id: str) -> dict[str, Any]:
        self._repository.ensure_ready()
        order = self._repository.order(order_id)
        if order is None:
            raise ResourceNotFoundError(f"Order not found: {order_id}")
        return order

    def _require_merchant(self, merchant_id: str) -> dict[str, Any]:
        self._repository.ensure_ready()
        dashboard = self._repository.dashboard(merchant_id)
        if dashboard is None:
            raise ResourceNotFoundError(f"Merchant not found: {merchant_id}")
        return dashboard

    def explain_order(self, order_id: str, consent_override: dict[str, Any]) -> dict[str, Any]:
        order = self._require_order(order_id)
        consent_rec = self._repository.consent(order["merchant_id"])
        consent_fields = _resolve_consent_fields(consent_rec, consent_override)
        return self._ai.explain_order(_mask_order_payload(order, consent_fields))

    def generate_draft(
        self, order_id: str, draft_type: str, consent_override: dict[str, Any]
    ) -> dict[str, Any]:
        order = self._require_order(order_id)
        consent_rec = self._repository.consent(order["merchant_id"])
        consent_fields = _resolve_consent_fields(consent_rec, consent_override)
        payload = {**_mask_order_payload(order, consent_fields), "draft_type": draft_type}
        return self._ai.generate_draft(payload)

    def suggest_vpbank(self, order_id: str, consent_override: dict[str, Any]) -> dict[str, Any]:
        order = self._require_order(order_id)
        consent_rec = self._repository.consent(order["merchant_id"])
        consent_fields = _resolve_consent_fields(consent_rec, consent_override)
        return self._ai.suggest_vpbank(_mask_order_payload(order, consent_fields))

    def advise_vpbank(self, merchant_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        self._require_merchant(merchant_id)
        consent_rec = self._repository.consent(merchant_id)
        consent_fields = _resolve_consent_fields(consent_rec, payload)
        return self._ai.advise_vpbank({**payload, "merchant_id": merchant_id, **consent_fields})

    def summarize_period(self, merchant_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        self._require_merchant(merchant_id)
        consent_rec = self._repository.consent(merchant_id)
        consent_fields = _resolve_consent_fields(consent_rec, payload)
        return self._ai.summarize_period({**payload, "merchant_id": merchant_id, **consent_fields})

    def summarize_cashflow(self, merchant_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        self._require_merchant(merchant_id)
        consent_rec = self._repository.consent(merchant_id)
        consent_fields = _resolve_consent_fields(consent_rec, payload)
        return self._ai.summarize_cashflow({**payload, "merchant_id": merchant_id, **consent_fields})

    def assistant_query(self, payload: dict[str, Any]) -> dict[str, Any]:
        page_ctx = payload.get("page_context") or {}
        merchant_id = str(page_ctx.get("merchant_id") or "").strip()
        if not merchant_id:
            raise ResourceNotFoundError("Missing merchant_id in page_context")
        self._require_merchant(merchant_id)
        consent_rec = self._repository.consent(merchant_id)
        consent_fields = _resolve_consent_fields(consent_rec, payload)

        sanitized_history = [
            {
                "role": t.get("role", "user"),
                "content": mask_text(str(t.get("content") or "")),
                "merchant_id": t.get("merchant_id"),
                "order_id": t.get("order_id"),
            }
            for t in (payload.get("history") or ())
            if isinstance(t, dict)
        ]

        forwarded = {
            **payload,
            "question": mask_text(str(payload.get("question") or "")),
            "history": sanitized_history,
            **consent_fields,
        }
        return self._ai.assistant_query(forwarded)

    def get_investigation(self, investigation_id: str, *, merchant_id: str) -> dict[str, Any]:
        self._require_merchant(merchant_id)
        report = self._ai.get_investigation(investigation_id, merchant_id=merchant_id)
        if report is None:
            raise ResourceNotFoundError(f"Investigation not found: {investigation_id}")
        return report
