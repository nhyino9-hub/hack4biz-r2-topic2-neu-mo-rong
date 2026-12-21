from __future__ import annotations

import uuid
from collections.abc import Callable

from app.application.errors import WriteError
from app.application.ports import (
    AiAdvisorPort,
    MerchantReadRepository,
    WriteRepository,
    WriteTransaction,
)
from app.domain.ai_guard import (
    DRAFT_TYPES,
    build_ai_payload,
    context_from_order,
    validate_ai_text,
)
from app.domain.permissions import (
    LEGACY_ROLE_ALIASES,
    PERMISSION_RECONCILIATION_VIEW,
)
from app.application.write_service import WriteService

EXPLAIN_KIND = "explain"
DRAFT_KIND = "draft"
AI_SOURCES = {"mock", "http"}


class AiService:
    def __init__(
        self,
        repository: WriteRepository,
        read_repository: MerchantReadRepository,
        advisor: AiAdvisorPort,
        mask_text: Callable[[str], str],
        clock: Callable[[], str],
    ) -> None:
        self._repository = repository
        self._read_repository = read_repository
        self._advisor = advisor
        self._mask_text = mask_text
        self._clock = clock

    def explain_order(self, order_id: str, actor_id: str, role: str) -> dict:
        return self._run(EXPLAIN_KIND, order_id, actor_id, role, None)

    def draft_order(
        self,
        order_id: str,
        actor_id: str,
        role: str,
        draft_type: str | None = None,
    ) -> dict:
        selected = "claim" if draft_type is None else draft_type
        if selected not in DRAFT_TYPES:
            raise WriteError("VALIDATION_ERROR", 422, "draft_type không hợp lệ.")
        return self._run(DRAFT_KIND, order_id, actor_id, role, selected)

    @staticmethod
    def _authenticate(tx: WriteTransaction, actor_id: str, role: str) -> dict:
        if not isinstance(actor_id, str) or not actor_id.strip():
            raise WriteError(
                "ACTOR_REQUIRED",
                401,
                "Thiếu X-Demo-Actor-Id hoặc actor không có trong roster.",
            )
        actor = tx.get_actor(actor_id)
        if actor is None:
            raise WriteError(
                "ACTOR_REQUIRED",
                401,
                "Actor không có trong roster demo.",
            )
        assigned_role_id = actor.get("role_id")
        role_matches = False
        if isinstance(role, str) and role:
            if assigned_role_id and role == assigned_role_id:
                role_matches = True
            elif role in LEGACY_ROLE_ALIASES and role == actor.get("role"):
                role_matches = True
        if not role_matches:
            raise WriteError(
                "ROLE_FORBIDDEN",
                403,
                "Vai trò không khớp roster demo.",
            )
        return actor

    def _audit_entry(
        self,
        actor: dict,
        action: str,
        order_id: str,
        reason: str | None,
        now: str,
    ) -> dict:
        return {
            "audit_id": f"AUD-{uuid.uuid4().hex}",
            "at": now,
            "actor": actor["actor_id"],
            "action": action,
            "order_id": order_id,
            "merchant_id": actor["merchant_id"],
            "source_record_ids_json": "[]",
            "role": actor["role"],
            "action_id": None,
            "before_status": None,
            "after_status": None,
            "reason": self._mask_text(reason) if reason else None,
            "idempotency_key": None,
        }

    def _record_blocked(
        self,
        tx: WriteTransaction,
        actor: dict,
        order_id: str,
        reason: str,
        now: str,
    ) -> None:
        tx.insert_audit(
            self._audit_entry(actor, "AI_REQUEST_BLOCKED", order_id, reason, now)
        )

    def _record_blocked_best_effort(
        self,
        actor: dict,
        order_id: str,
        reason: str,
        now: str,
    ) -> None:
        try:
            with self._repository.transaction() as tx:
                self._record_blocked(tx, actor, order_id, reason, now)
        except Exception:
            pass

    def _load_order(self, tx: WriteTransaction, order_id: str) -> dict | None:
        order = None
        getter = getattr(tx, "get_order", None)
        if callable(getter):
            order = getter(order_id)
        if order is None:
            order = self._read_repository.order(order_id)
        return dict(order) if isinstance(order, dict) else None

    @staticmethod
    def _pick(raw: dict, *keys: str):
        for key in keys:
            if key in raw:
                return raw[key]
        return None

    def _normalize_response(
        self,
        kind: str,
        raw: object,
        order_id: str,
        draft_type: str | None,
        generated_at: str,
        context: object,
    ) -> dict | None:
        if not isinstance(raw, dict):
            return None
        if self._pick(raw, "advisory_only", "advisoryOnly") is not True:
            return None
        disclaimer = self._pick(raw, "disclaimer")
        if (
            not isinstance(disclaimer, str)
            or not disclaimer.strip()
            or not validate_ai_text(disclaimer, context).ok
        ):
            return None
        source = self._pick(raw, "source")
        if not isinstance(source, str) or source not in AI_SOURCES:
            fallback = getattr(self._advisor, "source", "mock")
            source = fallback if fallback in AI_SOURCES else "mock"
        model = self._pick(raw, "model")
        if not isinstance(model, str) or not model.strip():
            fallback = getattr(self._advisor, "model", "unknown")
            model = fallback if isinstance(fallback, str) and fallback.strip() else "unknown"

        if kind == EXPLAIN_KIND:
            what_happened = self._pick(raw, "what_happened", "whatHappened")
            why = self._pick(raw, "why")
            next_step = self._pick(raw, "next_step", "nextStep")
            for text in (what_happened, why, next_step):
                if not isinstance(text, str) or not text.strip():
                    return None
                if not validate_ai_text(text, context).ok:
                    return None
            return {
                "orderId": order_id,
                "whatHappened": what_happened,
                "why": why,
                "nextStep": next_step,
                "advisoryOnly": True,
                "disclaimer": disclaimer,
                "generatedAt": generated_at,
                "source": source,
                "model": model,
            }

        content = self._pick(raw, "content", "text")
        if not isinstance(content, str) or not content.strip():
            return None
        returned_type = self._pick(raw, "draft_type", "draftType")
        if returned_type is None:
            returned_type = draft_type
        if not isinstance(returned_type, str) or returned_type not in DRAFT_TYPES:
            return None
        if draft_type is not None and returned_type != draft_type:
            return None
        if not validate_ai_text(content, context).ok:
            return None
        return {
            "orderId": order_id,
            "draftType": returned_type,
            "text": content,
            "advisoryOnly": True,
            "disclaimer": disclaimer,
            "generatedAt": generated_at,
            "source": source,
            "model": model,
        }

    def _run(
        self,
        kind: str,
        order_id: str,
        actor_id: str,
        role: str,
        draft_type: str | None,
    ) -> dict:
        self._read_repository.ensure_ready()
        now = self._clock()
        blocked: WriteError | None = None
        payload: dict | None = None
        context = None
        actor: dict | None = None
        with self._repository.transaction() as tx:
            actor = self._authenticate(tx, actor_id, role)
            order = self._load_order(tx, order_id)
            if order is None or order.get("merchant_id") != actor["merchant_id"]:
                raise WriteError("NOT_FOUND", 404, "Không tìm thấy đơn hàng.")
            permissions = WriteService.permissions_for_actor(tx, actor)
            if PERMISSION_RECONCILIATION_VIEW not in permissions:
                raise WriteError(
                    "ROLE_FORBIDDEN",
                    403,
                    "Vai trò không được phép cho hành động này.",
                )
            if kind == DRAFT_KIND and order.get("root_cause_code") == "IN_TRANSIT":
                self._record_blocked(
                    tx, actor, order_id, "ORDER_IN_TRANSIT_LOCKED", now
                )
                blocked = WriteError(
                    "ORDER_IN_TRANSIT_LOCKED",
                    409,
                    "Đơn đang IN_TRANSIT; bản nháp bị khóa.",
                )
            else:
                try:
                    consent = tx.get_consent(actor["merchant_id"])
                except Exception:
                    consent = None
                if not consent or not bool(consent.get("ai_explanation")):
                    self._record_blocked(tx, actor, order_id, "CONSENT_REQUIRED", now)
                    blocked = WriteError(
                        "CONSENT_REQUIRED",
                        403,
                        "Cần bật đồng ý AI trước khi gọi giải thích hoặc bản nháp.",
                    )
                else:
                    source_order = dict(order)
                    source_order["changes_books"] = bool(
                        source_order.get("changes_books", False)
                    )
                    source_order["consent_granted"] = True
                    try:
                        payload = build_ai_payload(source_order, draft_type)
                    except ValueError:
                        self._record_blocked(
                            tx, actor, order_id, "AI_UNAVAILABLE", now
                        )
                        blocked = WriteError(
                            "AI_UNAVAILABLE",
                            503,
                            "Dữ liệu đơn không hợp lệ cho AI.",
                        )
                    else:
                        context = context_from_order(
                            source_order,
                            expected_payout_date=order.get("expected_payout_date"),
                        )
        if blocked is not None:
            raise blocked
        if actor is None or payload is None:
            raise WriteError("AI_UNAVAILABLE", 503, "Không thể chuẩn bị yêu cầu AI.")

        try:
            if kind == EXPLAIN_KIND:
                raw = self._advisor.explain_order(payload)
            else:
                raw = self._advisor.draft_order(payload)
        except Exception as exc:
            self._record_blocked_best_effort(
                actor, order_id, "AI_UNAVAILABLE", self._clock()
            )
            raise WriteError(
                "AI_UNAVAILABLE", 503, "AI service hiện không khả dụng."
            ) from exc

        generated_at = self._clock()
        final_error: WriteError | None = None
        response: dict | None = None
        with self._repository.transaction() as tx:
            consent_read_failed = False
            try:
                consent = tx.get_consent(actor["merchant_id"])
            except Exception:
                consent = None
                consent_read_failed = True
            if consent_read_failed:
                self._record_blocked(
                    tx, actor, order_id, "CONSENT_REQUIRED", generated_at
                )
                final_error = WriteError(
                    "CONSENT_REQUIRED",
                    403,
                    "Không đọc được đồng ý AI; từ chối theo fail-closed.",
                )
            elif not consent or not bool(consent.get("ai_explanation")):
                self._record_blocked(tx, actor, order_id, "CONSENT_REVOKED", generated_at)
                final_error = WriteError(
                    "CONSENT_REVOKED",
                    403,
                    "Đồng ý AI đã bị thu hồi trong lúc gọi AI.",
                )
            else:
                response = self._normalize_response(
                    kind,
                    raw,
                    order_id,
                    draft_type,
                    generated_at,
                    context,
                )
                if response is None:
                    self._record_blocked(
                        tx, actor, order_id, "AI_UNAVAILABLE", generated_at
                    )
                    final_error = WriteError(
                        "AI_UNAVAILABLE",
                        503,
                        "AI trả về nội dung không hợp lệ.",
                    )
                else:
                    stored_payload = {
                        **response,
                        "order_id": order_id,
                        "merchant_id": actor["merchant_id"],
                        "created_at": generated_at,
                        "model": response["model"],
                        "kind": kind,
                    }
                    tx.insert_ai_analysis(
                        {
                            "analysis_id": f"AIA-{uuid.uuid4().hex}",
                            "order_id": order_id,
                            "merchant_id": actor["merchant_id"],
                            "created_at": generated_at,
                            "model": response["model"],
                            "payload": stored_payload,
                        }
                    )
                    action = (
                        "AI_EXPLAIN_REQUESTED"
                        if kind == EXPLAIN_KIND
                        else "AI_DRAFT_REQUESTED"
                    )
                    tx.insert_audit(
                        self._audit_entry(actor, action, order_id, None, generated_at)
                    )
        if final_error is not None:
            raise final_error
        if response is None:
            raise WriteError("AI_UNAVAILABLE", 503, "AI trả về nội dung không hợp lệ.")
        return response
