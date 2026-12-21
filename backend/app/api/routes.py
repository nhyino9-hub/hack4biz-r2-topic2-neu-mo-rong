from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Body, Depends, Header, Query

from app.api import schemas
from app.api.dependencies import (
    get_ai_bridge_service,
    get_ai_service,
    get_cashflow_service,
    get_channel_score_service,
    get_demo_mode,
    get_query_service,
    get_write_service,
)
from app.application.ai_bridge_service import AiBridgeService
from app.application.ai_service import AiService
from app.application.cashflow_service import CashflowService
from app.application.channel_service import ChannelScoreService
from app.application.errors import WriteError
from app.application.query_service import MerchantQueryService
from app.application.write_service import WriteService

router = APIRouter()


@router.get("/health", response_model=schemas.HealthResponse)
def health() -> dict:
    return {"status": "ok"}


@router.get("/api/merchants", response_model=list[schemas.Merchant])
def list_merchants(
    service: MerchantQueryService = Depends(get_query_service),
) -> list[dict]:
    return service.list_merchants()


@router.get(
    "/api/merchants/{merchant_id}/dashboard",
    response_model=schemas.MerchantDashboard,
)
def merchant_dashboard(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
) -> dict:
    return service.get_dashboard(merchant_id)


@router.get(
    "/api/merchants/{merchant_id}/channel-scores",
    response_model=schemas.ChannelScoresResponse,
)
def merchant_channel_scores(
    merchant_id: str,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: ChannelScoreService = Depends(get_channel_score_service),
) -> dict:
    return service.get_channel_scores(merchant_id, x_demo_actor_id, x_demo_role)


@router.get(
    "/api/merchants/{merchant_id}/orders",
    response_model=list[schemas.OrderSummary],
)
def merchant_orders(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
) -> list[dict]:
    return service.list_orders(merchant_id)


@router.get("/api/orders/{order_id}", response_model=schemas.OrderDetail)
def order_detail(
    order_id: str,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.get_order_detail(order_id, x_demo_actor_id, x_demo_role)


@router.get(
    "/api/merchants/{merchant_id}/audit-logs",
    response_model=list[schemas.AuditLogEntry],
)
def merchant_audit_logs(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
) -> list[dict]:
    return service.list_audit_logs(merchant_id)


@router.get(
    "/api/merchants/{merchant_id}/consent",
    response_model=schemas.MerchantConsent,
)
def merchant_consent(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
) -> dict:
    return service.get_consent(merchant_id)


@router.get("/api/demo-actors", response_model=list[schemas.DemoActor])
def demo_actors(
    merchant_id: str | None = None,
    demo_mode: bool = Depends(get_demo_mode),
    service: WriteService = Depends(get_write_service),
) -> list[dict]:
    if not demo_mode:
        raise WriteError("NOT_FOUND", 404, "Demo mode is disabled.")
    return service.list_demo_actors(merchant_id)


@router.post(
    "/api/demo/reset",
    response_model=schemas.DemoResetResponse,
)
def demo_reset(
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    demo_mode: bool = Depends(get_demo_mode),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.reset_demo(x_demo_actor_id, x_demo_role, demo_mode)


@router.get(
    "/api/merchants/{merchant_id}/roles",
    response_model=schemas.RolesConfigResponse,
)
def merchant_roles(
    merchant_id: str,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.list_roles_config(merchant_id, x_demo_actor_id, x_demo_role)


@router.post(
    "/api/merchants/{merchant_id}/roles",
    response_model=schemas.RoleView,
)
def create_merchant_role(
    merchant_id: str,
    body: schemas.RoleCreateRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.create_role(
        merchant_id,
        x_demo_actor_id,
        x_demo_role,
        body.name,
        body.permissions,
    )


@router.put(
    "/api/merchants/{merchant_id}/roles/{role_id}",
    response_model=schemas.RoleView,
)
def update_merchant_role(
    merchant_id: str,
    role_id: str,
    body: schemas.RoleUpdateRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.update_role(
        merchant_id,
        role_id,
        x_demo_actor_id,
        x_demo_role,
        body.name,
        body.permissions,
    )


@router.delete(
    "/api/merchants/{merchant_id}/roles/{role_id}",
    response_model=schemas.RoleDeleteResponse,
)
def delete_merchant_role(
    merchant_id: str,
    role_id: str,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.delete_role(
        merchant_id,
        role_id,
        x_demo_actor_id,
        x_demo_role,
    )


@router.put(
    "/api/merchants/{merchant_id}/actors/{actor_id}/role",
    response_model=schemas.ActorRoleAssignmentResponse,
)
def assign_merchant_actor_role(
    merchant_id: str,
    actor_id: str,
    body: schemas.ActorRoleAssignRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.assign_actor_role(
        merchant_id,
        actor_id,
        body.role_id,
        x_demo_actor_id,
        x_demo_role,
    )


@router.get(
    "/api/merchants/{merchant_id}/policy",
    response_model=schemas.PolicyResponse,
)
def merchant_policy(
    merchant_id: str,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.get_policy(merchant_id, x_demo_actor_id, x_demo_role)


@router.put(
    "/api/merchants/{merchant_id}/policy",
    response_model=schemas.PolicyResponse,
)
def update_merchant_policy(
    merchant_id: str,
    body: schemas.PolicyUpdateRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.update_policy(
        merchant_id,
        body.policy,
        x_demo_actor_id,
        x_demo_role,
    )


@router.post(
    "/api/proposals/{action_id}/submit",
    response_model=schemas.ProposalView,
)
def submit_proposal(
    action_id: str,
    body: schemas.SubmitRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    idempotency_key: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.submit(
        action_id,
        x_demo_actor_id,
        x_demo_role,
        idempotency_key,
        body.expected_version,
        body.note,
    )


@router.post(
    "/api/proposals/{action_id}/approve",
    response_model=schemas.ProposalView,
)
def approve_proposal(
    action_id: str,
    body: schemas.ApproveRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    idempotency_key: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.approve(
        action_id,
        x_demo_actor_id,
        x_demo_role,
        idempotency_key,
        body.expected_version,
        body.note,
    )


@router.post(
    "/api/proposals/{action_id}/reject",
    response_model=schemas.ProposalView,
)
def reject_proposal(
    action_id: str,
    body: schemas.RejectRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    idempotency_key: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.reject(
        action_id,
        x_demo_actor_id,
        x_demo_role,
        idempotency_key,
        body.expected_version,
        body.reason,
    )


@router.post(
    "/api/orders/{order_id}/wait-confirmations",
    response_model=schemas.WaitConfirmationResponse,
)
def wait_confirmations(
    order_id: str,
    body: schemas.WaitConfirmationRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    idempotency_key: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.wait_confirmation(
        order_id,
        x_demo_actor_id,
        x_demo_role,
        idempotency_key,
        body.note,
    )


@router.put(
    "/api/merchants/{merchant_id}/consent",
    response_model=schemas.MerchantConsent,
)
def update_merchant_consent(
    merchant_id: str,
    body: schemas.ConsentUpdateRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: WriteService = Depends(get_write_service),
) -> dict:
    return service.update_consent(
        merchant_id,
        x_demo_actor_id,
        x_demo_role,
        body.vpbank_sharing,
        body.ai_explanation,
    )


# --- AI bridge (B3/V2) + write-integrated explain/draft share the same paths. ---
# Demo-actor headers select the contract-v0.2 write flow; otherwise the B3/V2 bridge.


@router.post("/api/orders/{order_id}/explain")
def explain_order(
    order_id: str,
    payload: dict[str, Any] = Body(default_factory=dict),
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    write_service: AiService = Depends(get_ai_service),
    bridge_service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    if x_demo_actor_id or x_demo_role:
        if payload:
            raise WriteError("VALIDATION_ERROR", 422, "Dữ liệu yêu cầu không hợp lệ.")
        return write_service.explain_order(order_id, x_demo_actor_id, x_demo_role)
    return bridge_service.explain_order(order_id, payload)


@router.post("/api/orders/{order_id}/draft")
def draft_order(
    order_id: str,
    payload: dict[str, Any] = Body(default_factory=dict),
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    write_service: AiService = Depends(get_ai_service),
    bridge_service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    if x_demo_actor_id or x_demo_role:
        if set(payload) - {"draft_type"}:
            raise WriteError("VALIDATION_ERROR", 422, "Dữ liệu yêu cầu không hợp lệ.")
        return write_service.draft_order(
            order_id, x_demo_actor_id, x_demo_role, payload.get("draft_type")
        )
    draft_type = str(payload.get("draft_type") or "claim")
    return bridge_service.generate_draft(order_id, draft_type, payload)


@router.post("/api/orders/{order_id}/vpbank-suggestion")
def suggest_vpbank_ai(
    order_id: str,
    payload: dict[str, Any] = Body(default_factory=dict),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.suggest_vpbank(order_id, payload)


@router.post("/api/merchants/{merchant_id}/vpbank-advisory")
def advise_vpbank_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.advise_vpbank(merchant_id, payload)


@router.post("/api/merchants/{merchant_id}/period-summary")
def period_summary_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.summarize_period(merchant_id, payload)


@router.post("/api/merchants/{merchant_id}/cashflow-summary")
def cashflow_summary_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.summarize_cashflow(merchant_id, payload)


@router.post("/api/assistant/query")
def assistant_query_ai(
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.assistant_query(payload)


@router.get("/api/assistant/investigations/{investigation_id}")
def get_assistant_investigation(
    investigation_id: str,
    merchant_id: str = Query(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
) -> dict:
    return service.get_investigation(investigation_id, merchant_id=merchant_id)


@router.get(
    "/api/merchants/{merchant_id}/cashflow/timeline",
    response_model=schemas.CashflowTimelineResponse,
)
def cashflow_timeline(
    merchant_id: str,
    milestone: str = "T2",
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: CashflowService = Depends(get_cashflow_service),
) -> dict:
    return service.timeline(merchant_id, milestone, x_demo_actor_id, x_demo_role)


@router.get(
    "/api/merchants/{merchant_id}/cashflow-health",
    response_model=schemas.CashflowHealthResponse,
)
def cashflow_health(
    merchant_id: str,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: CashflowService = Depends(get_cashflow_service),
) -> dict:
    return service.health(merchant_id, x_demo_actor_id, x_demo_role)


@router.post(
    "/api/merchants/{merchant_id}/cashflow-health/ai-summary",
    response_model=schemas.CashflowAiSummary,
)
def cashflow_ai_summary(
    merchant_id: str,
    body: schemas.CashflowAiSummaryRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: CashflowService = Depends(get_cashflow_service),
) -> dict:
    return service.ai_summary(merchant_id, x_demo_actor_id, x_demo_role)


@router.get(
    "/api/merchants/{merchant_id}/vpbank-summary/preview",
    response_model=schemas.VpbankSummaryResponse,
)
def vpbank_summary_preview(
    merchant_id: str,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: CashflowService = Depends(get_cashflow_service),
) -> dict:
    return service.vpbank_preview(merchant_id, x_demo_actor_id, x_demo_role)


@router.post(
    "/api/merchants/{merchant_id}/vpbank-summary",
    response_model=schemas.VpbankSummaryResponse,
)
def vpbank_summary_create(
    merchant_id: str,
    body: schemas.CashflowAiSummaryRequest,
    x_demo_actor_id: str = Header(default=""),
    x_demo_role: str = Header(default=""),
    service: CashflowService = Depends(get_cashflow_service),
) -> dict:
    return service.vpbank_create(merchant_id, x_demo_actor_id, x_demo_role)
