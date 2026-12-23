from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Body, Depends, Query, Request

from app.api import schemas
from app.api.dependencies import (
    get_ai_bridge_service,
    get_auth_service,
    get_consent_writer,
    get_ops_service,
    get_query_service,
    get_required_session,
    get_zalo_bot_service,
    verify_zalo_webhook_secret,
)
from app.application.ai_bridge_service import AiBridgeService
from app.application.auth_service import AuthService, SessionClaims
from app.application.errors import (
    AiConsentDeniedError,
    AuthorizationError,
    ValidationError,
)
from app.application.ops_service import OperationsService
from app.application.ports import ConsentWriteRepository
from app.application.query_service import MerchantQueryService
from app.application.zalo_bot_service import ZaloBotService

router = APIRouter()


@router.get("/health", response_model=schemas.HealthResponse)
def health() -> dict:
    return {"status": "ok"}


# --- Package 2 Auth & Role Session Endpoints ---


@router.post("/api/auth/demo", response_model=schemas.SessionResponse)
def auth_demo_login(
    payload: schemas.DemoLoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    issued = auth_service.issue_demo_session(
        payload.profile,
        display_name=payload.display_name,
        merchant_ids=payload.merchant_ids,
    )
    return issued.to_response_dict()


@router.post("/api/auth/google", response_model=schemas.SessionResponse)
def auth_google_login(
    payload: schemas.GoogleLoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    issued = auth_service.issue_google_session(
        payload.id_token,
        profile=payload.profile,
        merchant_ids=payload.merchant_ids,
    )
    return issued.to_response_dict()


@router.get("/api/auth/config", response_model=schemas.AuthConfigResponse)
def auth_config(
    auth_service: AuthService = Depends(get_auth_service),
) -> dict:
    return auth_service.get_public_config()


@router.get("/api/auth/me", response_model=schemas.SessionMeResponse)
def auth_me(
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return session.to_public_dict()


# --- B1/B2 Merchant Read Endpoints (X-Session-Token required; RBAC-enforced) ---


@router.get("/api/merchants", response_model=list[schemas.Merchant])
def list_merchants(
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims = Depends(get_required_session),
) -> list[dict]:
    merchants = service.list_merchants()
    by_id = {m["merchant_id"]: m for m in merchants}
    return [by_id[mid] for mid in session.authorized_merchant_ids if mid in by_id]


@router.get(
    "/api/merchants/{merchant_id}/dashboard",
    response_model=schemas.MerchantDashboard,
)
def merchant_dashboard(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    consent_writer: ConsentWriteRepository = Depends(get_consent_writer),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    AuthService.require_merchant_access(session, merchant_id)
    if session.actor_role == "rm_vpbank":
        summary = consent_writer.get_purpose_consents(merchant_id)
        if summary is not None:
            vpbank_ok = (
                not summary.get("system_revoked")
                and bool((summary.get("purposes") or {}).get("vpbank_sharing"))
            )
        else:
            consent_rec = service.get_consent(merchant_id)
            purpose_text = str(consent_rec.get("purpose") or "").lower()
            vpbank_ok = (
                str(consent_rec.get("status") or "").upper() == "GRANTED"
                and (
                    "vpbank_sharing" in purpose_text
                    or "vpbank" in purpose_text
                    or "dòng tiền" in purpose_text
                )
            )
        if not vpbank_ok:
            raise AiConsentDeniedError(
                "VPBank RM requires active vpbank_sharing consent to view merchant dashboard."
            )
    return service.get_dashboard(merchant_id)


@router.get(
    "/api/merchants/{merchant_id}/channel-advisory",
    response_model=schemas.MerchantChannelAdvisory,
)
def merchant_channel_advisory(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    consent_writer: ConsentWriteRepository = Depends(get_consent_writer),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    AuthService.require_merchant_access(session, merchant_id)
    if session.actor_role == "rm_vpbank":
        summary = consent_writer.get_purpose_consents(merchant_id)
        if summary is not None:
            vpbank_ok = (
                not summary.get("system_revoked")
                and bool((summary.get("purposes") or {}).get("vpbank_sharing"))
            )
        else:
            consent_rec = service.get_consent(merchant_id)
            purpose_text = str(consent_rec.get("purpose") or "").lower()
            vpbank_ok = (
                str(consent_rec.get("status") or "").upper() == "GRANTED"
                and (
                    "vpbank_sharing" in purpose_text
                    or "vpbank" in purpose_text
                    or "dòng tiền" in purpose_text
                )
            )
        if not vpbank_ok:
            raise AiConsentDeniedError(
                "VPBank RM requires active vpbank_sharing consent to view merchant channel advisory."
            )
    return service.get_channel_advisory(merchant_id)


@router.get(
    "/api/merchants/{merchant_id}/orders",
    response_model=list[schemas.OrderSummary],
)
def merchant_orders(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims = Depends(get_required_session),
) -> list[dict]:
    AuthService.require_order_level_access(session)
    AuthService.require_merchant_access(session, merchant_id)
    return service.list_orders(merchant_id)


@router.get("/api/orders/{order_id}", response_model=schemas.OrderDetail)
def order_detail(
    order_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    AuthService.require_order_level_access(session)
    order = service.get_order(order_id)
    AuthService.require_merchant_access(session, order["merchant_id"])
    return order


@router.get(
    "/api/merchants/{merchant_id}/audit-logs",
    response_model=list[schemas.AuditLogEntry],
)
def merchant_audit_logs(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims = Depends(get_required_session),
) -> list[dict]:
    AuthService.require_order_level_access(session)
    AuthService.require_merchant_access(session, merchant_id)
    return service.list_audit_logs(merchant_id)


@router.get(
    "/api/merchants/{merchant_id}/consent",
    response_model=schemas.MerchantConsent,
)
def merchant_consent(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    AuthService.require_merchant_access(session, merchant_id)
    return service.get_consent(merchant_id)


@router.post(
    "/api/merchants/{merchant_id}/consent",
    response_model=schemas.ConsentWriteResponse,
)
def update_merchant_consent(
    merchant_id: str,
    payload: schemas.ConsentWriteRequest,
    consent_writer: ConsentWriteRepository = Depends(get_consent_writer),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    if session.actor_role == "rm_vpbank":
        raise AuthorizationError(
            "VPBank RM role cannot modify merchant consent records."
        )
    AuthService.require_merchant_access(session, merchant_id)
    actor_label = f"{session.actor_role}:{session.display_name}"
    rep_name = payload.representative_name.strip() or session.display_name

    return consent_writer.record_consent(
        merchant_id=merchant_id,
        purpose=payload.purpose,
        granted=payload.granted,
        actor_label=actor_label,
        representative_name=rep_name,
    )


# --- B3 & V2 Contextual AI Assistant Bridge (X-Session-Token required; DB consent enforced) ---


@router.post("/api/orders/{order_id}/explain")
def explain_order_ai(
    order_id: str,
    payload: dict[str, Any] = Body(default_factory=dict),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return service.explain_order(order_id, payload, session=session)


@router.post("/api/orders/{order_id}/draft")
def draft_order_ai(
    order_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    draft_type = str(payload.get("draft_type") or "claim")
    return service.generate_draft(order_id, draft_type, payload, session=session)


@router.post("/api/orders/{order_id}/vpbank-suggestion")
def suggest_vpbank_ai(
    order_id: str,
    payload: dict[str, Any] = Body(default_factory=dict),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return service.suggest_vpbank(order_id, payload, session=session)


@router.post("/api/merchants/{merchant_id}/vpbank-advisory")
def advise_vpbank_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return service.advise_vpbank(merchant_id, payload, session=session)


@router.post("/api/merchants/{merchant_id}/period-summary")
def period_summary_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return service.summarize_period(merchant_id, payload, session=session)


@router.post("/api/merchants/{merchant_id}/cashflow-summary")
def cashflow_summary_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return service.summarize_cashflow(merchant_id, payload, session=session)


@router.post("/api/assistant/query")
def assistant_query_ai(
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return service.assistant_query(payload, session=session)


@router.get("/api/assistant/investigations/{investigation_id}")
def get_assistant_investigation(
    investigation_id: str,
    merchant_id: str = Query(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return service.get_investigation(
        investigation_id, merchant_id=merchant_id, session=session
    )


# --- Package 3 Operations: Daily Summary, Policy, Approvals, Manual Close, MCP Sync & Alerts ---


@router.get(
    "/api/merchants/{merchant_id}/daily-summary",
    response_model=schemas.DailySummaryResponse,
)
def merchant_daily_summary(
    merchant_id: str,
    refresh: bool = Query(default=False),
    ops: OperationsService = Depends(get_ops_service),
    service: MerchantQueryService = Depends(get_query_service),
    consent_writer: ConsentWriteRepository = Depends(get_consent_writer),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    AuthService.require_merchant_access(session, merchant_id)
    if session.actor_role == "rm_vpbank":
        summary = consent_writer.get_purpose_consents(merchant_id)
        if summary is not None:
            vpbank_ok = (
                not summary.get("system_revoked")
                and bool((summary.get("purposes") or {}).get("vpbank_sharing"))
            )
        else:
            consent_rec = service.get_consent(merchant_id)
            purpose_text = str(consent_rec.get("purpose") or "").lower()
            vpbank_ok = (
                str(consent_rec.get("status") or "").upper() == "GRANTED"
                and (
                    "vpbank_sharing" in purpose_text
                    or "vpbank" in purpose_text
                    or "dòng tiền" in purpose_text
                )
            )
        if not vpbank_ok:
            raise AiConsentDeniedError(
                "VPBank RM requires active vpbank_sharing consent to view merchant daily summary."
            )
    return ops.get_daily_summary(merchant_id, session=session, force_refresh=refresh)


@router.get(
    "/api/merchants/{merchant_id}/policy",
    response_model=schemas.MerchantPolicyResponse,
)
def get_merchant_policy(
    merchant_id: str,
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return ops.get_policy(merchant_id, session=session)


@router.put(
    "/api/merchants/{merchant_id}/policy",
    response_model=schemas.MerchantPolicyResponse,
)
def update_merchant_policy(
    merchant_id: str,
    payload: schemas.MerchantPolicyUpdateRequest,
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return ops.update_policy(
        merchant_id,
        approval_policy=payload.approval_policy,
        session=session,
    )


@router.get(
    "/api/merchants/{merchant_id}/approvers",
    response_model=list[schemas.MerchantApproverItem],
)
def list_merchant_approvers(
    merchant_id: str,
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> list[dict]:
    return ops.list_approvers(merchant_id, session=session)


@router.get(
    "/api/orders/{order_id}/approvals",
    response_model=schemas.OrderOpsStateResponse,
)
def get_order_approvals(
    order_id: str,
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return ops.get_order_ops_state(order_id, session=session)


@router.post(
    "/api/orders/{order_id}/approvals",
    response_model=schemas.OrderApprovalRecord,
)
def submit_order_approval(
    order_id: str,
    payload: schemas.OrderApprovalRequest,
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return ops.submit_approval(
        order_id,
        action=payload.action,
        approver_1=payload.approver_1,
        approver_2=payload.approver_2,
        step=payload.step,
        expected_exposure_vnd=payload.expected_exposure_vnd,
        note=payload.note,
        idempotency_key=payload.idempotency_key,
        session=session,
    )


@router.post(
    "/api/orders/{order_id}/manual-close",
    response_model=schemas.ManualCloseRecord,
)
def manual_close_order(
    order_id: str,
    payload: schemas.ManualCloseRequest,
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return ops.manual_close_order(
        order_id,
        reason=payload.reason,
        confirmed_step2=payload.confirmed_step2,
        expected_exposure_vnd=payload.expected_exposure_vnd,
        session=session,
    )


@router.post(
    "/api/merchants/{merchant_id}/mcp-sync",
    response_model=schemas.McpSyncResponse,
)
def mcp_sync_merchant(
    merchant_id: str,
    payload: schemas.McpSyncRequest = Body(default_factory=schemas.McpSyncRequest),
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return ops.mcp_sync(
        merchant_id,
        channel_code=payload.channel_code,
        as_of_date=payload.as_of_date,
        session=session,
    )


@router.post(
    "/api/merchants/{merchant_id}/mcp-reset",
    response_model=schemas.McpResetResponse,
)
def mcp_reset_merchant(
    merchant_id: str,
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return ops.mcp_reset(merchant_id, session=session)


@router.get(
    "/api/merchants/{merchant_id}/simulated-orders",
    response_model=list[schemas.SimulatedOrderItem],
)
def list_merchant_simulated_orders(
    merchant_id: str,
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> list[dict]:
    return ops.list_simulated_orders(merchant_id, session=session)


@router.post(
    "/api/merchants/{merchant_id}/alerts/dispatch",
    response_model=schemas.AlertDispatchResponse,
)
def dispatch_merchant_alert(
    merchant_id: str,
    payload: schemas.AlertDispatchRequest,
    ops: OperationsService = Depends(get_ops_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return ops.dispatch_alert(
        merchant_id,
        channel=payload.channel,
        dedupe_key=payload.dedupe_key,
        custom_note=payload.custom_note,
        locale=payload.locale,
        session=session,
    )


# --- Zalo Bot Platform 2-Way Webhook & Management ---


@router.post(
    "/api/integrations/zalo/webhook",
    response_model=schemas.ZaloWebhookAckResponse,
    dependencies=[Depends(verify_zalo_webhook_secret)],
)
async def zalo_bot_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    zalo_service: ZaloBotService = Depends(get_zalo_bot_service),
) -> dict:
    raw_body = await request.body()
    if not raw_body or not raw_body.strip():
        return {"ok": True, "accepted": False, "queued": False}
    try:
        payload = json.loads(raw_body)
    except ValueError as exc:
        raise ValidationError("Invalid JSON payload.") from exc
    if not isinstance(payload, dict):
        return {"ok": True, "accepted": False, "queued": False}
    incoming = zalo_service.parse_incoming_event(payload)
    if incoming is None:
        return {"ok": True, "accepted": False, "queued": False}
    background_tasks.add_task(zalo_service.handle_message, incoming)
    return {"ok": True, "accepted": True, "queued": True}


@router.post(
    "/api/integrations/zalo/set-webhook",
    response_model=schemas.ZaloSetWebhookResponse,
)
def zalo_bot_set_webhook(
    payload: schemas.ZaloSetWebhookRequest,
    zalo_service: ZaloBotService = Depends(get_zalo_bot_service),
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return zalo_service.register_webhook(payload.webhook_url, session=session)


@router.get(
    "/api/integrations/zalo/status",
    response_model=schemas.ZaloBotStatusResponse,
)
def zalo_bot_status(
    zalo_service: ZaloBotService = Depends(get_zalo_bot_service),
    _session: SessionClaims = Depends(get_required_session),
) -> dict:
    return zalo_service.get_status()
