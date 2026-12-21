from __future__ import annotations

import uuid
from collections.abc import Callable

from app.application.errors import WriteError
from app.application.ports import (
    AiAdvisorPort,
    MerchantReadRepository,
    WriteRepository,
)
from app.application.write_service import WriteService
from app.domain.cashflow import (
    BASE_AS_OF,
    HEALTH_DISCLAIMER,
    MILESTONES,
    build_timeline,
    compute_cashflow_health,
    validate_summary_bullets,
)
from app.domain.permissions import (
    PERMISSION_RECONCILIATION_VIEW,
    PERMISSION_VPBANK_SUMMARY_VIEW,
)

AI_SOURCES = {"mock", "http"}
HEALTH_CORE_KEYS = (
    "as_of",
    "total_orders",
    "cs1",
    "cs2",
    "cs3a",
    "cs3b",
    "cs4",
    "cs5",
    "rating",
    "thresholds",
    "parameter_source",
    "not_credit_score",
    "disclaimer",
)
VPBANK_DISCLAIMER = (
    "Bản tóm tắt VPBank chỉ được mô phỏng, không gửi thật và không tự động "
    "chia sẻ; cần người có thẩm quyền xác nhận trước khi hành động."
)


class CashflowService:
    def __init__(
        self,
        repository: MerchantReadRepository,
        write_repository: WriteRepository,
        write_service: WriteService,
        advisor: AiAdvisorPort,
        mask_text: Callable[[str], str],
        clock: Callable[[], str],
    ) -> None:
        self._repository = repository
        self._write_repository = write_repository
        self._write_service = write_service
        self._advisor = advisor
        self._mask_text = mask_text
        self._clock = clock

    def _authenticate_actor(
        self,
        merchant_id: str,
        actor_id: str,
        role: str,
        *,
        allow_vpbank_view: bool = False,
    ) -> dict:
        self._repository.ensure_ready()
        actor = self._write_service.authenticate(actor_id, role)
        if actor["merchant_id"] != merchant_id:
            raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")
        if allow_vpbank_view:
            WriteService.require_any_permission(
                actor,
                (
                    PERMISSION_RECONCILIATION_VIEW,
                    PERMISSION_VPBANK_SUMMARY_VIEW,
                ),
            )
        else:
            WriteService.require_permission(
                actor, PERMISSION_RECONCILIATION_VIEW
            )
        return actor

    def _load_inputs(self, merchant_id: str) -> tuple[dict, str]:
        data = self._repository.cashflow_inputs(merchant_id)
        if data is None:
            raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")
        base_as_of = data.get("base_as_of") or BASE_AS_OF.isoformat()
        return data, base_as_of

    @staticmethod
    def _consent_from_tx(tx, merchant_id: str) -> dict | None:
        try:
            consent = tx.get_consent(merchant_id)
        except Exception:
            return None
        return consent if isinstance(consent, dict) else None

    def _read_consent(self, merchant_id: str) -> dict | None:
        try:
            with self._write_repository.transaction() as tx:
                return self._consent_from_tx(tx, merchant_id)
        except Exception:
            return None

    def _audit_entry(
        self,
        actor: dict,
        action: str,
        reason: str | None,
        now: str,
    ) -> dict:
        return {
            "audit_id": f"AUD-{uuid.uuid4().hex}",
            "at": now,
            "actor": actor["actor_id"],
            "action": action,
            "order_id": None,
            "merchant_id": actor["merchant_id"],
            "source_record_ids_json": "[]",
            "role": actor["role"],
            "action_id": None,
            "before_status": None,
            "after_status": None,
            "reason": self._mask_text(reason) if reason else None,
            "idempotency_key": None,
        }

    def _record_blocked_best_effort(
        self, actor: dict, action: str, reason: str, now: str
    ) -> None:
        try:
            with self._write_repository.transaction() as tx:
                tx.insert_audit(self._audit_entry(actor, action, reason, now))
        except Exception:
            pass

    @staticmethod
    def _summary_stub(status: str) -> dict:
        return {
            "status": status,
            "bullets": None,
            "source": None,
            "model": None,
            "generated_at": None,
            "advisory_only": True,
            "disclaimer": HEALTH_DISCLAIMER,
            "notice": None,
        }

    @staticmethod
    def _summary_payload(health: dict) -> dict:
        cs4 = health["cs4"]
        rating = health["rating"]
        return {
            "as_of": health["as_of"],
            "total_orders": health["total_orders"],
            "cs1": dict(health["cs1"]),
            "cs2": dict(health["cs2"]),
            "cs3a": dict(health["cs3a"]),
            "cs3b": dict(health["cs3b"]),
            "cs4": {
                **cs4,
                "channels": [dict(channel) for channel in cs4["channels"]],
            },
            "cs5": dict(health["cs5"]),
            "rating": {
                **rating,
                "reasons": [dict(reason) for reason in rating["reasons"]],
            },
            "thresholds": dict(health["thresholds"]),
        }

    @staticmethod
    def _pick(raw: dict, *keys: str):
        for key in keys:
            if key in raw:
                return raw[key]
        return None

    def _normalize_summary(
        self, raw: object, health: dict, generated_at: str
    ) -> dict | None:
        if not isinstance(raw, dict):
            return None
        if self._pick(raw, "advisory_only", "advisoryOnly") is not True:
            return None
        disclaimer = self._pick(raw, "disclaimer")
        if not isinstance(disclaimer, str) or not disclaimer.strip():
            return None
        bullets = self._pick(raw, "bullets")
        if not isinstance(bullets, (list, tuple)):
            return None
        if not validate_summary_bullets(bullets, health).ok:
            return None
        source = self._pick(raw, "source")
        if not isinstance(source, str) or source not in AI_SOURCES:
            fallback = getattr(self._advisor, "source", "mock")
            source = fallback if fallback in AI_SOURCES else "mock"
        model = self._pick(raw, "model")
        if not isinstance(model, str) or not model.strip():
            fallback = getattr(self._advisor, "model", "unknown")
            model = (
                fallback
                if isinstance(fallback, str) and fallback.strip()
                else "unknown"
            )
        return {
            "status": "generated",
            "bullets": list(bullets),
            "source": source,
            "model": model,
            "generated_at": generated_at,
            "advisory_only": True,
            "disclaimer": disclaimer,
            "notice": None,
        }

    def timeline(
        self, merchant_id: str, milestone: str, actor_id: str, role: str
    ) -> dict:
        self._authenticate_actor(merchant_id, actor_id, role)
        if milestone not in MILESTONES:
            raise WriteError("VALIDATION_ERROR", 422, "milestone không hợp lệ.")
        data, base_as_of = self._load_inputs(merchant_id)
        return build_timeline(merchant_id, data["rows"], milestone, base_as_of)

    def health(self, merchant_id: str, actor_id: str, role: str) -> dict:
        self._authenticate_actor(merchant_id, actor_id, role)
        data, base_as_of = self._load_inputs(merchant_id)
        health = compute_cashflow_health(merchant_id, data["rows"], base_as_of)
        consent = self._read_consent(merchant_id)
        ai_on = bool(consent and consent.get("ai_explanation"))
        health["ai_summary"] = self._summary_stub(
            "not_requested" if ai_on else "consent_required"
        )
        return health

    def ai_summary(self, merchant_id: str, actor_id: str, role: str) -> dict:
        actor = self._authenticate_actor(merchant_id, actor_id, role)
        data, base_as_of = self._load_inputs(merchant_id)
        health = compute_cashflow_health(merchant_id, data["rows"], base_as_of)
        payload = self._summary_payload(health)
        now = self._clock()
        blocked: WriteError | None = None
        with self._write_repository.transaction() as tx:
            consent = self._consent_from_tx(tx, merchant_id)
            if not consent or not bool(consent.get("ai_explanation")):
                tx.insert_audit(
                    self._audit_entry(
                        actor, "AI_REQUEST_BLOCKED", "CONSENT_REQUIRED", now
                    )
                )
                blocked = WriteError(
                    "CONSENT_REQUIRED",
                    403,
                    "Cần bật đồng ý AI trước khi tạo tóm tắt dòng tiền.",
                )
        if blocked is not None:
            raise blocked

        try:
            raw = self._advisor.summarize_cashflow(payload)
        except Exception as exc:
            self._record_blocked_best_effort(
                actor, "AI_REQUEST_BLOCKED", "AI_UNAVAILABLE", self._clock()
            )
            raise WriteError(
                "AI_UNAVAILABLE", 503, "AI service hiện không khả dụng."
            ) from exc

        generated_at = self._clock()
        final_error: WriteError | None = None
        response: dict | None = None
        with self._write_repository.transaction() as tx:
            consent_read_failed = False
            try:
                consent = tx.get_consent(merchant_id)
            except Exception:
                consent = None
                consent_read_failed = True
            if consent_read_failed:
                tx.insert_audit(
                    self._audit_entry(
                        actor,
                        "AI_REQUEST_BLOCKED",
                        "CONSENT_REQUIRED",
                        generated_at,
                    )
                )
                final_error = WriteError(
                    "CONSENT_REQUIRED",
                    403,
                    "Không đọc được đồng ý AI; từ chối theo fail-closed.",
                )
            elif not consent or not bool(consent.get("ai_explanation")):
                tx.insert_audit(
                    self._audit_entry(
                        actor,
                        "AI_REQUEST_BLOCKED",
                        "CONSENT_REVOKED",
                        generated_at,
                    )
                )
                final_error = WriteError(
                    "CONSENT_REVOKED",
                    403,
                    "Đồng ý AI đã bị thu hồi trong lúc gọi AI.",
                )
            else:
                response = self._normalize_summary(raw, health, generated_at)
                if response is None:
                    tx.insert_audit(
                        self._audit_entry(
                            actor,
                            "AI_REQUEST_BLOCKED",
                            "AI_UNAVAILABLE",
                            generated_at,
                        )
                    )
                    final_error = WriteError(
                        "AI_UNAVAILABLE", 503, "AI trả về nội dung không hợp lệ."
                    )
                else:
                    tx.insert_audit(
                        self._audit_entry(
                            actor,
                            "AI_CASHFLOW_SUMMARY_REQUESTED",
                            None,
                            generated_at,
                        )
                    )
        if final_error is not None:
            raise final_error
        if response is None:
            raise WriteError(
                "AI_UNAVAILABLE", 503, "AI trả về nội dung không hợp lệ."
            )
        return response

    def vpbank_preview(
        self, merchant_id: str, actor_id: str, role: str
    ) -> dict:
        return self._vpbank_summary(merchant_id, actor_id, role, create=False)

    def vpbank_create(self, merchant_id: str, actor_id: str, role: str) -> dict:
        return self._vpbank_summary(merchant_id, actor_id, role, create=True)

    def _vpbank_summary(
        self,
        merchant_id: str,
        actor_id: str,
        role: str,
        *,
        create: bool,
    ) -> dict:
        actor = self._authenticate_actor(
            merchant_id, actor_id, role, allow_vpbank_view=True
        )
        data, base_as_of = self._load_inputs(merchant_id)
        health = compute_cashflow_health(merchant_id, data["rows"], base_as_of)
        now = self._clock()
        blocked: WriteError | None = None
        with self._write_repository.transaction() as tx:
            consent = self._consent_from_tx(tx, merchant_id)
            if not consent or not bool(consent.get("vpbank_sharing")):
                tx.insert_audit(
                    self._audit_entry(
                        actor, "VPBANK_SUMMARY_BLOCKED", "CONSENT_REQUIRED", now
                    )
                )
                blocked = WriteError(
                    "CONSENT_REQUIRED",
                    403,
                    "Cần bật đồng ý chia sẻ VPBank trước khi tạo bản tóm tắt.",
                )
        if blocked is not None:
            raise blocked

        ai_summary = self._vpbank_ai_summary(merchant_id, health)

        post_sharing = self._read_consent(merchant_id)
        if not post_sharing or not bool(post_sharing.get("vpbank_sharing")):
            blocked_time = self._clock()
            with self._write_repository.transaction() as tx:
                tx.insert_audit(
                    self._audit_entry(
                        actor,
                        "VPBANK_SUMMARY_BLOCKED",
                        "CONSENT_REQUIRED",
                        blocked_time,
                    )
                )
            raise WriteError(
                "CONSENT_REQUIRED",
                403,
                "Đồng ý chia sẻ VPBank đã bị thu hồi.",
            )

        generated_at = self._clock()
        summary_id = f"VPB-{uuid.uuid4().hex}" if create else None
        response = {
            "summary_id": summary_id,
            "merchant_id": merchant_id,
            "period": {
                "as_of": health["as_of"],
                "label": MILESTONES["T2"].label,
            },
            "generated_at": generated_at,
            "health": {key: health[key] for key in HEALTH_CORE_KEYS},
            "ai_summary": ai_summary,
            "delivery": {
                "mode": "simulated",
                "sent": False,
                "recipient": "VPBank",
            },
            "contains_pii": False,
            "disclaimer": VPBANK_DISCLAIMER,
        }
        event = (
            "VPBANK_SUMMARY_CREATED_SIMULATED"
            if create
            else "VPBANK_SUMMARY_PREVIEWED"
        )
        with self._write_repository.transaction() as tx:
            tx.insert_audit(self._audit_entry(actor, event, None, generated_at))
        return response

    def _vpbank_ai_summary(self, merchant_id: str, health: dict) -> dict:
        consent = self._read_consent(merchant_id)
        if not consent or not bool(consent.get("ai_explanation")):
            return self._summary_stub("consent_required")
        payload = self._summary_payload(health)
        try:
            raw = self._advisor.summarize_cashflow(payload)
        except Exception:
            return self._summary_stub("unavailable")
        generated_at = self._clock()
        post_consent = self._read_consent(merchant_id)
        if not post_consent or not bool(post_consent.get("ai_explanation")):
            return self._summary_stub("consent_required")
        normalized = self._normalize_summary(raw, health, generated_at)
        if normalized is None:
            return self._summary_stub("unavailable")
        return normalized
