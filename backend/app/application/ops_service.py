"""Package 3 Operations Service: Daily Summary, Maker-Checker / Sole-Owner 2-Step, Manual Close, MCP Sync & Alerts."""

from __future__ import annotations

import re
import threading
import time
import unicodedata
from collections.abc import Callable
from datetime import date, datetime, timedelta, timezone, tzinfo
from typing import Any
from uuid import uuid4

from app.application.auth_service import AuthService, SessionClaims
from app.application.errors import (
    AuthorizationError,
    ConflictError,
    ResourceNotFoundError,
    ValidationError,
)
from app.application.ports import NotificationPort, OpsWriteRepository
from app.pii import mask_text

MAKER_CHECKER_THRESHOLD_VND = 1_000_000
VALID_APPROVAL_POLICIES: tuple[str, ...] = ("DUAL_CONTROL", "SOLE_OWNER_2STEP")
VALID_ALERT_CHANNELS: tuple[str, ...] = ("zalo", "email")
MANUAL_CLOSE_FORBIDDEN_ROOT_CAUSES: frozenset[str] = frozenset(
    {"IN_TRANSIT", "NONE", "DUPLICATE_CAPTURE", "CANCEL_NOT_REFUNDED"}
)
P1_OVERPAID_ROOT_CAUSES: frozenset[str] = frozenset(
    {"DUPLICATE_CAPTURE", "CANCEL_NOT_REFUNDED"}
)
MANUAL_CLOSE_MIN_REASON_LEN = 5
MANUAL_CLOSE_MAX_REASON_LEN = 500
DEFAULT_BASE_AS_OF = "2026-12-02"
DEFAULT_VN_TZ = timezone(timedelta(hours=7), "Asia/Ho_Chi_Minh")

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_RM_APPROVER_RE = re.compile(r"(?<![a-z0-9])rm(?![a-z0-9])")


def _mask_strict(text: str) -> str:
    """Mask phones, bank accounts, and email addresses before logs or outbound alerts."""
    masked = mask_text(text)
    return _EMAIL_RE.sub("***@***", masked)


def _format_vnd(amount: int) -> str:
    sign = "-" if amount < 0 else ""
    digits = f"{abs(int(amount)):,}".replace(",", ".")
    return f"{sign}{digits} ₫"


def _normalize_approver_name(name: str) -> str:
    nfc = unicodedata.normalize("NFC", name or "")
    stripped = "".join(ch for ch in nfc if unicodedata.category(ch) != "Cf")
    collapsed = " ".join(stripped.strip().split())
    return collapsed.casefold()


def _is_forbidden_rm_approver_name(name: str) -> bool:
    norm = _normalize_approver_name(name)
    return bool(norm) and (
        _RM_APPROVER_RE.search(norm) is not None or "vpbank" in norm
    )


def _same_approver(a: str, b: str) -> bool:
    norm_a = _normalize_approver_name(a)
    norm_b = _normalize_approver_name(b)
    return bool(norm_a) and norm_a == norm_b


class OperationsService:
    """Server-enforced Package 3 operations over injected OpsWriteRepository and NotificationPort."""

    def __init__(
        self,
        *,
        ops_store: OpsWriteRepository,
        notifier: NotificationPort,
        tz: tzinfo = DEFAULT_VN_TZ,
        clock: Callable[[], datetime] | None = None,
        cache_ttl_seconds: float = 30.0,
        shared_state: dict[str, Any] | None = None,
    ) -> None:
        self._store = ops_store
        self._notifier = notifier
        self._tz = tz
        self._clock = clock or (lambda: datetime.now(self._tz))
        self._cache_ttl = max(0.0, float(cache_ttl_seconds))
        if shared_state is not None:
            self._meta_lock: threading.Lock = shared_state.setdefault(
                "meta_lock", threading.Lock()
            )
            self._merchant_locks: dict[str, threading.Lock] = shared_state.setdefault(
                "merchant_locks", {}
            )
            self._summary_cache: dict[tuple[str, str], tuple[float, dict[str, Any]]] = (
                shared_state.setdefault("summary_cache", {})
            )
        else:
            self._meta_lock = threading.Lock()
            self._merchant_locks = {}
            self._summary_cache = {}

    def _now_vn(self) -> datetime:
        now = self._clock()
        if now.tzinfo is None:
            return now.replace(tzinfo=self._tz)
        return now.astimezone(self._tz)

    def _now_iso(self) -> str:
        return self._now_vn().isoformat(timespec="seconds")

    def _get_merchant_lock(self, merchant_id: str) -> threading.Lock:
        with self._meta_lock:
            lock = self._merchant_locks.get(merchant_id)
            if lock is None:
                lock = threading.Lock()
                self._merchant_locks[merchant_id] = lock
            return lock

    def _invalidate_summary_cache(self, merchant_id: str) -> None:
        with self._meta_lock:
            self._summary_cache.pop((merchant_id, "merchant"), None)
            self._summary_cache.pop((merchant_id, "rm"), None)

    # --- Approval Policy & Tenant Approvers ---

    def list_approvers(
        self,
        merchant_id: str,
        *,
        session: SessionClaims,
    ) -> list[dict[str, Any]]:
        """Return PII-safe list of approvers within the merchant tenant (excludes RM)."""
        AuthService.require_order_level_access(session)
        AuthService.require_merchant_access(session, merchant_id)
        meta = self._store.get_merchant_meta(merchant_id)
        if meta is None:
            raise ResourceNotFoundError("merchant not found")

        business_type = str(meta.get("business_type") or "household")
        role_label_map = {
            "merchant_owner": (
                "Giám đốc SME" if business_type == "company" else "Chủ hộ kinh doanh"
            ),
            "accountant": "Kế toán",
        }

        approvers: list[dict[str, Any]] = []
        seen_keys: set[str] = set()

        def _add(display_name: str, role_label: str, *, is_current_user: bool = False) -> None:
            cleaned = _mask_strict((display_name or "").strip())[:120]
            norm = _normalize_approver_name(cleaned)
            if not norm or norm in seen_keys:
                return
            if _is_forbidden_rm_approver_name(cleaned):
                return
            seen_keys.add(norm)
            approvers.append(
                {
                    "id": f"apr-{len(approvers) + 1}",
                    "display_name": cleaned,
                    "role_label": role_label,
                    "is_current_user": is_current_user,
                }
            )

        _add(
            session.display_name,
            role_label_map.get(session.actor_role, "Thành viên cửa hàng"),
            is_current_user=True,
        )

        if business_type == "company":
            defaults = (
                ("Giám đốc doanh nghiệp SME", "Chủ doanh nghiệp"),
                ("Kế toán trưởng", "Kế toán"),
                ("Kế toán viên", "Kế toán"),
            )
        else:
            defaults = (
                ("Chủ hộ kinh doanh", "Chủ cửa hàng"),
                ("Quản lý cửa hàng", "Quản lý"),
                ("Kế toán viên", "Kế toán"),
            )
        for name, role_lbl in defaults:
            _add(name, role_lbl)

        for historical_name in self._store.list_merchant_approver_names(merchant_id):
            _add(historical_name, "Đã từng phê duyệt")

        return approvers

    def get_policy(
        self, merchant_id: str, *, session: SessionClaims | None = None
    ) -> dict[str, Any]:
        if session is not None:
            AuthService.require_merchant_access(session, merchant_id)
        policy = self._store.get_policy(merchant_id)
        if policy is None:
            raise ResourceNotFoundError("merchant not found")
        return policy

    def update_policy(
        self,
        merchant_id: str,
        *,
        approval_policy: str,
        session: SessionClaims,
    ) -> dict[str, Any]:
        AuthService.require_merchant_access(session, merchant_id)
        if session.actor_role != "merchant_owner":
            raise AuthorizationError(
                "Chỉ chủ cửa hàng (merchant_owner) mới được thay đổi chính sách phê duyệt."
            )
        normalized = (approval_policy or "").strip().upper()
        if normalized not in VALID_APPROVAL_POLICIES:
            raise ValidationError(
                f"Invalid approval_policy '{approval_policy}'. Expected one of: {', '.join(VALID_APPROVAL_POLICIES)}."
            )
        current = self._store.get_policy(merchant_id)
        if current is None:
            raise ResourceNotFoundError("merchant not found")
        if current["business_type"] == "company" and normalized == "SOLE_OWNER_2STEP":
            raise AuthorizationError(
                "Doanh nghiệp SME (company) bắt buộc áp dụng DUAL_CONTROL và không được hạ xuống SOLE_OWNER_2STEP."
            )

        updated = self._store.set_policy(
            merchant_id=merchant_id,
            approval_policy=normalized,
            updated_by=f"{session.actor_role}:{session.display_name}",
            updated_at=self._now_iso(),
        )
        self._invalidate_summary_cache(merchant_id)
        return updated

    # --- Maker-Checker & Sole-Owner 2-Step Approvals ---

    def get_order_ops_state(
        self, order_id: str, *, session: SessionClaims | None = None
    ) -> dict[str, Any]:
        if session is not None:
            AuthService.require_order_level_access(session)
        snap = self._store.get_order_ops_snapshot(order_id)
        if snap is None:
            raise ResourceNotFoundError("order not found")
        if session is not None:
            AuthService.require_merchant_access(session, snap["merchant_id"])
        return {
            "order_id": snap["order_id"],
            "merchant_id": snap["merchant_id"],
            "business_type": snap["business_type"],
            "approval_policy": snap["approval_policy"],
            "approval_status": snap["approval_status"],
            "open_exposure_vnd": snap["open_exposure_vnd"],
            "approval_level": snap["approval_level"],
            "changes_books": snap["changes_books"],
            "root_cause_code": snap["root_cause_code"],
            "manually_closed": snap["closure"] is not None,
            "closure": snap["closure"],
            "approvals": snap["approvals"],
        }

    def submit_approval(
        self,
        order_id: str,
        *,
        action: str = "APPROVE",
        approver_1: str = "",
        approver_2: str | None = None,
        step: int | None = None,
        expected_exposure_vnd: int,
        note: str = "",
        idempotency_key: str | None = None,
        session: SessionClaims,
    ) -> dict[str, Any]:
        AuthService.require_order_level_access(session)

        clean_idem = (idempotency_key or "").strip() or None
        if clean_idem is not None:
            existing = self._store.find_approval_by_idempotency_key(clean_idem)
            if existing is not None:
                AuthService.require_merchant_access(session, existing["merchant_id"])
                if existing["order_id"] != order_id:
                    raise ConflictError(
                        "idempotency_key đã được dùng cho một đơn hàng khác."
                    )
                if int(existing["expected_exposure_vnd"]) != int(expected_exposure_vnd) or (
                    step is not None and int(existing["step"]) != int(step)
                ):
                    raise ConflictError(
                        "idempotency_key đã được dùng với thông số phê duyệt khác."
                    )
                return {**existing, "idempotent_replay": True}

        snap = self._store.get_order_ops_snapshot(order_id)
        if snap is None:
            raise ResourceNotFoundError("order not found")
        merchant_id = str(snap["merchant_id"])
        AuthService.require_merchant_access(session, merchant_id)

        # Exposure drift guard (409)
        if int(expected_exposure_vnd) != int(snap["open_exposure_vnd"]):
            raise ConflictError(
                f"Phát hiện lệch số liệu (exposure drift): client gửi {_format_vnd(expected_exposure_vnd)}, "
                f"hệ thống hiện ghi nhận {_format_vnd(snap['open_exposure_vnd'])}. Vui lòng tải lại đơn."
            )

        # Terminal / ineligible state guards (409)
        if snap["closure"] is not None:
            raise ConflictError("Đơn hàng đã đóng thủ công (MANUALLY_CLOSED), không thể phê duyệt.")
        if snap["root_cause_code"] in ("NONE", "IN_TRANSIT") or int(snap["approval_level"]) == 0:
            raise ConflictError("Đơn hàng thuộc nhóm NONE / IN_TRANSIT nên không cần phê duyệt.")
        if snap["approval_status"] == "APPROVED":
            raise ConflictError("Đơn hàng đã được phê duyệt hoàn tất (APPROVED).")

        normalized_action = (action or "APPROVE").strip().upper()
        if normalized_action not in ("APPROVE", "REJECT"):
            raise ValidationError("action phải là 'APPROVE' hoặc 'REJECT'.")

        policy = str(snap["approval_policy"])
        if policy == "SOLE_OWNER_2STEP" and session.actor_role != "merchant_owner":
            raise AuthorizationError(
                "Chính sách SOLE_OWNER_2STEP yêu cầu vai trò chủ cửa hàng (merchant_owner) xác nhận hoặc từ chối."
            )

        needs_level2 = (
            int(snap["approval_level"]) >= 2
            or abs(int(snap["open_exposure_vnd"])) > MAKER_CHECKER_THRESHOLD_VND
            or bool(snap["changes_books"])
        )
        actor_label = f"{session.actor_role}:{session.display_name}"
        primary_approver = (approver_1 or "").strip() or session.display_name
        if not primary_approver:
            raise ValidationError("Tên người duyệt 1 không được để trống.")
        if _is_forbidden_rm_approver_name(primary_approver):
            raise ValidationError("Tên người duyệt 1 không được là RM hoặc đại diện VPBank.")
        if approver_2 and _is_forbidden_rm_approver_name(approver_2):
            raise ValidationError("Tên người duyệt 2 không được là RM hoặc đại diện VPBank.")

        now_iso = self._now_iso()
        approval_id = f"APR-{uuid4().hex[:12].upper()}"

        if normalized_action == "REJECT":
            record = self._store.record_approval(
                approval_id=approval_id,
                order_id=order_id,
                merchant_id=merchant_id,
                approval_policy=policy,
                step=step or 1,
                status="REJECTED",
                approver_1=primary_approver,
                approver_2=(approver_2 or "").strip() or None,
                expected_exposure_vnd=int(expected_exposure_vnd),
                note=note,
                idempotency_key=clean_idem,
                at=now_iso,
                audit_actor=actor_label,
                audit_action=f"APPROVAL_REJECTED ({policy})",
            )
            self._invalidate_summary_cache(merchant_id)
            return record

        prior_pending = (
            next(
                (
                    a
                    for a in reversed(snap["approvals"])
                    if a["status"] == "PENDING_APPROVAL" and int(a["step"]) == 1
                ),
                None,
            )
            if snap["approval_status"] == "PENDING_APPROVAL"
            else None
        )

        if policy == "SOLE_OWNER_2STEP":
            if not needs_level2:
                resolved_step = 1
                next_status = "APPROVED"
                audit_action = "APPROVED_SOLE_OWNER_L1"
            else:
                requested_step = step if step in (1, 2) else (2 if prior_pending is not None else 1)
                if requested_step == 1:
                    if prior_pending is not None:
                        raise ConflictError(
                            "Bước 1 (STEP_1_INITIATED) đã hoàn tất; vui lòng xác nhận Bước 2 (step=2)."
                        )
                    resolved_step = 1
                    next_status = "PENDING_APPROVAL"
                    audit_action = "STEP_1_INITIATED"
                else:
                    if prior_pending is None:
                        raise ConflictError(
                            "Cần hoàn tất Bước 1 (STEP_1_INITIATED) trước khi xác nhận Bước 2 (SOLE_OWNER_2STEP)."
                        )
                    resolved_step = 2
                    next_status = "APPROVED"
                    audit_action = "STEP_2_CONFIRMED_SOLE_OWNER"

            record = self._store.record_approval(
                approval_id=approval_id,
                order_id=order_id,
                merchant_id=merchant_id,
                approval_policy=policy,
                step=resolved_step,
                status=next_status,
                approver_1=primary_approver,
                approver_2=None,
                expected_exposure_vnd=int(expected_exposure_vnd),
                note=note,
                idempotency_key=clean_idem,
                at=now_iso,
                audit_actor=actor_label,
                audit_action=audit_action,
            )
            self._invalidate_summary_cache(merchant_id)
            return record

        # Policy == DUAL_CONTROL (SME Maker-Checker)
        secondary_approver = (approver_2 or "").strip() or None
        if not needs_level2:
            record = self._store.record_approval(
                approval_id=approval_id,
                order_id=order_id,
                merchant_id=merchant_id,
                approval_policy=policy,
                step=1,
                status="APPROVED",
                approver_1=primary_approver,
                approver_2=secondary_approver,
                expected_exposure_vnd=int(expected_exposure_vnd),
                note=note,
                idempotency_key=clean_idem,
                at=now_iso,
                audit_actor=actor_label,
                audit_action="APPROVED_DUAL_CONTROL_L1",
            )
            self._invalidate_summary_cache(merchant_id)
            return record

        # Level 2 DUAL_CONTROL: supports both single-call dual submission and two-step Maker -> Checker
        if secondary_approver is not None:
            maker_name = prior_pending["approver_1"] if prior_pending is not None else primary_approver
            if _same_approver(maker_name, secondary_approver):
                raise ConflictError(
                    "Người duyệt 2 phải khác Người duyệt 1 trong chính sách DUAL_CONTROL."
                )
            record = self._store.record_approval(
                approval_id=approval_id,
                order_id=order_id,
                merchant_id=merchant_id,
                approval_policy=policy,
                step=2,
                status="APPROVED",
                approver_1=maker_name,
                approver_2=secondary_approver,
                expected_exposure_vnd=int(expected_exposure_vnd),
                note=note,
                idempotency_key=clean_idem,
                at=now_iso,
                audit_actor=actor_label,
                audit_action="CHECKER_APPROVED_DUAL_CONTROL",
            )
            self._invalidate_summary_cache(merchant_id)
            return record

        # Only approver_1 provided for Level 2 DUAL_CONTROL
        if step == 2:
            raise ValidationError(
                "Cần nhập Tên người duyệt 2 khác Người duyệt 1 để hoàn tất DUAL_CONTROL cấp 2."
            )
        if prior_pending is not None:
            raise ConflictError(
                "Đơn đã có Người duyệt 1 (PENDING_APPROVAL); cần Người duyệt 2 khác để phê duyệt hoàn tất."
            )
        record = self._store.record_approval(
            approval_id=approval_id,
            order_id=order_id,
            merchant_id=merchant_id,
            approval_policy=policy,
            step=1,
            status="PENDING_APPROVAL",
            approver_1=primary_approver,
            approver_2=None,
            expected_exposure_vnd=int(expected_exposure_vnd),
            note=note,
            idempotency_key=clean_idem,
            at=now_iso,
            audit_actor=actor_label,
            audit_action="MAKER_SUBMITTED_DUAL_CONTROL",
        )
        self._invalidate_summary_cache(merchant_id)
        return record

    # --- Manual Case Closure ---

    def manual_close_order(
        self,
        order_id: str,
        *,
        reason: str,
        confirmed_step2: bool = False,
        expected_exposure_vnd: int | None = None,
        session: SessionClaims,
    ) -> dict[str, Any]:
        if session.actor_role != "merchant_owner":
            raise AuthorizationError(
                "Chỉ chủ cửa hàng (merchant_owner) mới có quyền đóng thủ công hồ sơ ngoại lệ."
            )

        trimmed_reason = (reason or "").strip()
        if (
            len(trimmed_reason) < MANUAL_CLOSE_MIN_REASON_LEN
            or len(trimmed_reason) > MANUAL_CLOSE_MAX_REASON_LEN
        ):
            raise ValidationError(
                f"Lý do đóng thủ công phải có độ dài từ {MANUAL_CLOSE_MIN_REASON_LEN} "
                f"đến {MANUAL_CLOSE_MAX_REASON_LEN} ký tự."
            )

        snap = self._store.get_order_ops_snapshot(order_id)
        if snap is None:
            raise ResourceNotFoundError("order not found")
        merchant_id = str(snap["merchant_id"])
        AuthService.require_merchant_access(session, merchant_id)

        if expected_exposure_vnd is not None and int(expected_exposure_vnd) != int(
            snap["open_exposure_vnd"]
        ):
            raise ConflictError(
                "Giá trị sai lệch mở đã thay đổi (exposure drift); vui lòng tải lại đơn trước khi đóng thủ công."
            )

        root_cause = str(snap["root_cause_code"])
        if root_cause in MANUAL_CLOSE_FORBIDDEN_ROOT_CAUSES:
            raise ConflictError(
                f"Không được đóng thủ công đơn thuộc nhóm '{root_cause}' "
                "(cấm đóng thủ công IN_TRANSIT, NONE, DUPLICATE_CAPTURE và CANCEL_NOT_REFUNDED)."
            )

        if snap["closure"] is not None:
            raise ConflictError("Đơn hàng đã được đóng thủ công trước đó.")

        if str(snap.get("approval_status") or "").upper() == "APPROVED":
            raise ConflictError(
                "Đơn hàng đã được phê duyệt (APPROVED); không thể đóng thủ công đè lên trạng thái đã duyệt."
            )

        exposure_vnd = int(snap["open_exposure_vnd"])
        if abs(exposure_vnd) > MAKER_CHECKER_THRESHOLD_VND and not confirmed_step2:
            raise ConflictError(
                "Đơn hàng có sai lệch vượt 1.000.000 ₫ yêu cầu xác nhận bước 2 (confirmed_step2=true) trước khi đóng thủ công."
            )

        masked_reason = _mask_strict(trimmed_reason)
        closure_id = f"CLS-{uuid4().hex[:12].upper()}"
        record = self._store.record_manual_close(
            closure_id=closure_id,
            order_id=order_id,
            merchant_id=merchant_id,
            root_cause_code=root_cause,
            open_exposure_vnd=exposure_vnd,
            reason=masked_reason,
            confirmed_step2=bool(confirmed_step2),
            closed_by=f"{session.actor_role}:{session.display_name}",
            closed_at=self._now_iso(),
        )
        self._invalidate_summary_cache(merchant_id)
        return record

    # --- Proactive Daily Summary ---

    def get_daily_summary(
        self,
        merchant_id: str,
        *,
        session: SessionClaims | None = None,
        force_refresh: bool = False,
    ) -> dict[str, Any]:
        if session is not None:
            AuthService.require_merchant_access(session, merchant_id)

        is_rm = session is not None and session.actor_role == "rm_vpbank"
        cache_key = (merchant_id, "rm" if is_rm else "merchant")

        now_mono = time.monotonic()
        if not force_refresh and self._cache_ttl > 0:
            with self._meta_lock:
                cached_entry = self._summary_cache.get(cache_key)
                if cached_entry is not None and (now_mono - cached_entry[0]) <= self._cache_ttl:
                    return {**cached_entry[1], "cached": True}

        inputs = self._store.get_daily_summary_inputs(merchant_id)
        if inputs is None:
            raise ResourceNotFoundError("merchant not found")

        base_orders: list[dict[str, Any]] = inputs["base_orders"]
        closed_ids: set[str] = inputs["closed_order_ids"]
        sim_orders: list[dict[str, Any]] = inputs["simulated_orders"]

        as_of_candidates = [str(inputs["base_as_of_date"] or DEFAULT_BASE_AS_OF)]
        for sim in sim_orders:
            sim_date = str(sim.get("as_of_date") or "").strip()
            if sim_date:
                as_of_candidates.append(sim_date)
        effective_as_of = max(as_of_candidates)

        total_orders = len(base_orders)
        matched_orders = 0
        p1_overpaid_count = 0
        p1_overpaid_vnd = 0
        overdue_discrepancy_count = 0
        overdue_discrepancy_vnd = 0
        in_transit_count = 0
        in_transit_vnd = 0
        manually_closed_count = 0
        open_candidates: list[dict[str, Any]] = []

        for row in base_orders:
            oid = str(row["order_id"])
            rc = str(row["root_cause_code"])
            exposure = int(row["open_exposure_vnd"])
            is_exc = bool(row["is_exception"])

            if rc == "NONE":
                matched_orders += 1
                continue

            if rc == "IN_TRANSIT":
                in_transit_count += 1
                net_val = (
                    row["contractual_net_vnd"]
                    if row["contractual_net_vnd"] is not None
                    else (
                        row["estimated_net_vnd"]
                        if row["estimated_net_vnd"] is not None
                        else row["customer_payable_vnd"]
                    )
                )
                in_transit_vnd += int(net_val or 0)
                continue

            if oid in closed_ids:
                manually_closed_count += 1
                continue

            if str(row.get("approval_status") or "").upper() == "APPROVED":
                continue

            if is_exc:
                if exposure < 0 or rc in P1_OVERPAID_ROOT_CAUSES:
                    p1_overpaid_count += 1
                    p1_overpaid_vnd += abs(exposure)
                else:
                    overdue_discrepancy_count += 1
                    overdue_discrepancy_vnd += exposure
                open_candidates.append(
                    {
                        "order_id": oid,
                        "channel_code": str(row["channel_code"]),
                        "root_cause_code": rc,
                        "priority": str(row["priority"]),
                        "open_exposure_vnd": exposure,
                    }
                )

        prio_rank = {"P1": 0, "P2": 1, "P3": 2, "NONE": 3}
        open_candidates.sort(
            key=lambda item: (
                prio_rank.get(item["priority"], 3),
                0 if item["open_exposure_vnd"] < 0 else 1,
                -abs(int(item["open_exposure_vnd"])),
                item["order_id"],
            )
        )
        top_actions = [] if is_rm else open_candidates[:3]

        match_rate: float | None = (
            round(matched_orders / total_orders, 6) if total_orders > 0 else None
        )

        sim_count = len(sim_orders)
        sim_exposure_vnd = sum(abs(int(s["open_exposure_vnd"])) for s in sim_orders if s["is_exception"])
        is_simulated = sim_count > 0

        headline_vi = (
            f"Tóm tắt ngày {effective_as_of} ({merchant_id}): "
            f"{p1_overpaid_count} đơn P1 thu thừa ({_format_vnd(p1_overpaid_vnd)}), "
            f"{overdue_discrepancy_count} đơn lệch/quá hạn ({_format_vnd(overdue_discrepancy_vnd)}); "
            f"tách riêng {in_transit_count} đơn đang về trong hạn ({_format_vnd(in_transit_vnd)}, không phải thất thoát)."
        )
        headline_en = (
            f"Daily Summary as of {effective_as_of} ({merchant_id}): "
            f"{p1_overpaid_count} P1 overpaid orders ({_format_vnd(p1_overpaid_vnd)}), "
            f"{overdue_discrepancy_count} overdue/discrepancy orders ({_format_vnd(overdue_discrepancy_vnd)}); "
            f"{in_transit_count} in-transit orders within SLA ({_format_vnd(in_transit_vnd)}, excluded from losses)."
        )

        summary: dict[str, Any] = {
            "merchant_id": merchant_id,
            "as_of_date": effective_as_of,
            "timezone": "Asia/Ho_Chi_Minh",
            "generated_at": self._now_iso(),
            "cached": False,
            "total_orders": total_orders,
            "matched_orders": matched_orders,
            "match_rate": match_rate,
            "p1_overpaid_count": p1_overpaid_count,
            "p1_overpaid_vnd": p1_overpaid_vnd,
            "overdue_discrepancy_count": overdue_discrepancy_count,
            "overdue_discrepancy_vnd": overdue_discrepancy_vnd,
            "in_transit_count": in_transit_count,
            "in_transit_vnd": in_transit_vnd,
            "manually_closed_count": manually_closed_count,
            "simulated_order_count": sim_count,
            "simulated_exposure_vnd": sim_exposure_vnd,
            "is_simulated": is_simulated,
            "headline_vi": headline_vi,
            "headline_en": headline_en,
            "top_actions": top_actions,
            "advisory_only": True,
        }

        if self._cache_ttl > 0:
            with self._meta_lock:
                self._summary_cache[cache_key] = (now_mono, dict(summary))

        return summary

    # --- Isolated MCP Mock Sync & Reset ---

    def mcp_sync(
        self,
        merchant_id: str,
        *,
        channel_code: str | None = None,
        as_of_date: str | None = None,
        session: SessionClaims,
    ) -> dict[str, Any]:
        AuthService.require_order_level_access(session)
        AuthService.require_merchant_access(session, merchant_id)

        lock = self._get_merchant_lock(merchant_id)
        with lock:
            meta = self._store.get_merchant_meta(merchant_id)
            if meta is None:
                raise ResourceNotFoundError("merchant not found")

            existing_sim = self._store.list_simulated_orders(merchant_id)
            existing_ids = {str(item["order_id"]) for item in existing_sim}
            current_max_date = max(
                [DEFAULT_BASE_AS_OF, *(str(s["as_of_date"]) for s in existing_sim)]
            )

            if as_of_date:
                try:
                    requested_dt = date.fromisoformat(as_of_date.strip()[:10])
                except ValueError as exc:
                    raise ValidationError("as_of_date phải theo định dạng YYYY-MM-DD.") from exc
                if requested_dt < date.fromisoformat(DEFAULT_BASE_AS_OF):
                    raise ValidationError(
                        f"as_of_date không được nhỏ hơn mốc gốc {DEFAULT_BASE_AS_OF}."
                    )
                target_as_of = requested_dt.isoformat()
            else:
                next_dt = date.fromisoformat(current_max_date) + timedelta(days=1)
                target_as_of = next_dt.isoformat()

            channels = list(meta.get("channels") or ["WEB"])
            chosen_channel = (channel_code or "").strip().upper() or str(channels[0])
            batch_seq = len(existing_sim) // 3 + 1
            batch_id = f"MCP-{merchant_id}-{batch_seq:03d}-{uuid4().hex[:6].upper()}"
            now_iso = self._now_iso()

            templates = [
                {
                    "suffix": "01",
                    "gmv_vnd": 450_000,
                    "customer_payable_vnd": 450_000,
                    "open_exposure_vnd": 0,
                    "root_cause_code": "NONE",
                    "is_exception": False,
                    "priority": "NONE",
                    "approval_level": 0,
                    "approval_status": "NONE",
                    "changes_books": False,
                    "owner_team": "operations",
                },
                {
                    "suffix": "02",
                    "gmv_vnd": 620_000,
                    "customer_payable_vnd": 620_000,
                    "open_exposure_vnd": 0,
                    "root_cause_code": "IN_TRANSIT",
                    "is_exception": False,
                    "priority": "NONE",
                    "approval_level": 0,
                    "approval_status": "NONE",
                    "changes_books": False,
                    "owner_team": "operations",
                },
                {
                    "suffix": "03",
                    "gmv_vnd": 1_250_000,
                    "customer_payable_vnd": 1_250_000,
                    "open_exposure_vnd": 385_000,
                    "root_cause_code": "SETTLEMENT_LATE",
                    "is_exception": True,
                    "priority": "P2",
                    "approval_level": 1,
                    "approval_status": "PROPOSED",
                    "changes_books": False,
                    "owner_team": "finance_ops",
                },
            ]

            new_rows: list[dict[str, Any]] = []
            seq_cursor = len(existing_sim) + 1
            for idx, tpl in enumerate(templates):
                candidate_id = f"SIM-{merchant_id}-{seq_cursor + idx:04d}"
                while candidate_id in existing_ids:
                    seq_cursor += 1
                    candidate_id = f"SIM-{merchant_id}-{seq_cursor + idx:04d}"
                existing_ids.add(candidate_id)
                new_rows.append(
                    {
                        "order_id": candidate_id,
                        "channel_code": chosen_channel,
                        "order_time": f"{target_as_of}T09:{15 + idx * 10:02d}:00+07:00",
                        "as_of_date": target_as_of,
                        "gmv_vnd": tpl["gmv_vnd"],
                        "customer_payable_vnd": tpl["customer_payable_vnd"],
                        "open_exposure_vnd": tpl["open_exposure_vnd"],
                        "root_cause_code": tpl["root_cause_code"],
                        "is_exception": tpl["is_exception"],
                        "priority": tpl["priority"],
                        "approval_level": tpl["approval_level"],
                        "approval_status": tpl["approval_status"],
                        "changes_books": tpl["changes_books"],
                        "owner_team": tpl["owner_team"],
                        "batch_id": batch_id,
                    }
                )

            persisted = self._store.append_simulated_orders(
                merchant_id=merchant_id,
                rows=new_rows,
                actor=f"{session.actor_role}:{session.display_name}",
                at=now_iso,
            )
            self._invalidate_summary_cache(merchant_id)

            return {
                "merchant_id": merchant_id,
                "batch_id": batch_id,
                "added_count": persisted["added_count"],
                "total_simulated_count": persisted["total_simulated_count"],
                "as_of_date": target_as_of,
                "is_simulated": True,
                "orders": persisted["orders"],
            }

    def mcp_reset(
        self,
        merchant_id: str,
        *,
        session: SessionClaims,
    ) -> dict[str, Any]:
        AuthService.require_order_level_access(session)
        AuthService.require_merchant_access(session, merchant_id)

        lock = self._get_merchant_lock(merchant_id)
        with lock:
            res = self._store.reset_simulated_orders(
                merchant_id=merchant_id,
                actor=f"{session.actor_role}:{session.display_name}",
                at=self._now_iso(),
            )
            self._invalidate_summary_cache(merchant_id)
            return {
                "merchant_id": merchant_id,
                "removed_count": res["removed_count"],
                "total_simulated_count": 0,
                "as_of_date": DEFAULT_BASE_AS_OF,
                "is_simulated": False,
            }

    def list_simulated_orders(
        self,
        merchant_id: str,
        *,
        session: SessionClaims | None = None,
    ) -> list[dict[str, Any]]:
        if session is not None:
            AuthService.require_order_level_access(session)
            AuthService.require_merchant_access(session, merchant_id)
        return self._store.list_simulated_orders(merchant_id)

    # --- PII-Masked Deduplicated Zalo / Email Alerts ---

    def dispatch_alert(
        self,
        merchant_id: str,
        *,
        channel: str,
        dedupe_key: str | None = None,
        custom_note: str = "",
        locale: str = "vi",
        session: SessionClaims,
    ) -> dict[str, Any]:
        AuthService.require_order_level_access(session)
        AuthService.require_merchant_access(session, merchant_id)

        normalized_channel = (channel or "").strip().lower()
        if normalized_channel not in VALID_ALERT_CHANNELS:
            raise ValidationError(
                f"Kênh cảnh báo không hợp lệ '{channel}'. Hỗ trợ: {', '.join(VALID_ALERT_CHANNELS)}."
            )

        lock = self._get_merchant_lock(merchant_id)
        with lock:
            summary = self.get_daily_summary(
                merchant_id, session=session, force_refresh=True
            )
            resolved_dedupe = (dedupe_key or "").strip() or (
                f"{merchant_id}:{normalized_channel}:{summary['as_of_date']}:"
                f"p1={summary['p1_overpaid_count']}:ov={summary['overdue_discrepancy_count']}"
            )

            existing = self._store.find_alert_by_dedupe_key(merchant_id, resolved_dedupe)
            if existing is not None and existing.get("merchant_id") == merchant_id:
                return {
                    "dispatch_id": existing["dispatch_id"],
                    "merchant_id": merchant_id,
                    "channel": normalized_channel,
                    "dedupe_key": resolved_dedupe,
                    "status": "SKIPPED_DUPLICATE",
                    "mode": "dedupe_cache",
                    "deduplicated": True,
                    "summary_text": existing["summary_text"],
                    "dispatched_at": existing["dispatched_at"],
                }

            note_clean = _mask_strict((custom_note or "").strip())[:240]
            if locale == "en":
                subject = f"[DOSANA] Reconciliation summary {merchant_id} — {summary['as_of_date']}"
                message = f"{summary['headline_en']} (For reference only — contains no customer personal data.)"
            else:
                subject = f"[DOSANA] Tóm tắt đối soát {merchant_id} — {summary['as_of_date']}"
                message = (
                    f"{summary['headline_vi']} "
                    "(Chỉ mang tính tham khảo — không chứa thông tin cá nhân khách hàng.)"
                )
            if note_clean:
                message = f"{message} {'Note' if locale == 'en' else 'Ghi chú'}: {note_clean}"
            masked_message = _mask_strict(message)

            delivery = self._notifier.send(
                channel=normalized_channel,
                merchant_id=merchant_id,
                subject=_mask_strict(subject),
                message=masked_message,
                metadata={
                    "as_of_date": summary["as_of_date"],
                    "p1_overpaid_count": summary["p1_overpaid_count"],
                    "p1_overpaid_vnd": summary["p1_overpaid_vnd"],
                    "overdue_discrepancy_count": summary["overdue_discrepancy_count"],
                    "overdue_discrepancy_vnd": summary["overdue_discrepancy_vnd"],
                    "in_transit_count": summary["in_transit_count"],
                    "in_transit_vnd": summary["in_transit_vnd"],
                    "dedupe_key": resolved_dedupe,
                },
            )

            dispatch_id = f"ALT-{uuid4().hex[:12].upper()}"
            now_iso = self._now_iso()
            delivered = bool(delivery.get("delivered", False))
            status_val = str(delivery.get("status") or ("SANDBOX_LOGGED" if delivered else "FAILED"))
            mode_val = str(delivery.get("mode") or "sandbox")

            if not delivered or status_val == "FAILED":
                # Do NOT persist a blocking dedupe_key on failed delivery so retries can succeed.
                return {
                    "dispatch_id": dispatch_id,
                    "merchant_id": merchant_id,
                    "channel": normalized_channel,
                    "dedupe_key": resolved_dedupe,
                    "status": "FAILED",
                    "mode": mode_val,
                    "deduplicated": False,
                    "summary_text": masked_message,
                    "dispatched_at": now_iso,
                }

            persisted = self._store.record_alert_dispatch(
                dispatch_id=dispatch_id,
                merchant_id=merchant_id,
                channel=normalized_channel,
                dedupe_key=resolved_dedupe,
                status=status_val,
                summary_text=masked_message,
                dispatched_at=now_iso,
                actor=f"{session.actor_role}:{session.display_name}",
            )
            self._invalidate_summary_cache(merchant_id)
            return {
                "dispatch_id": persisted["dispatch_id"],
                "merchant_id": merchant_id,
                "channel": normalized_channel,
                "dedupe_key": resolved_dedupe,
                "status": persisted["status"],
                "mode": mode_val,
                "deduplicated": False,
                "summary_text": persisted["summary_text"],
                "dispatched_at": persisted["dispatched_at"],
            }
