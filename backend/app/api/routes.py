from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Body, Depends, Query

from app.api import schemas
from app.api.dependencies import (
    get_ai_bridge_service,
    get_auth_service,
    get_consent_writer,
    get_optional_session,
    get_query_service,
    get_required_session,
)
from app.application.ai_bridge_service import AiBridgeService
from app.application.auth_service import AuthService, SessionClaims
from app.application.errors import AiConsentDeniedError, AuthorizationError
from app.application.ports import ConsentWriteRepository
from app.application.query_service import MerchantQueryService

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


@router.get("/api/auth/me", response_model=schemas.SessionMeResponse)
def auth_me(
    session: SessionClaims = Depends(get_required_session),
) -> dict:
    return session.to_public_dict()


# --- B1/B2 Merchant Read Endpoints (RBAC-enforced when X-Session-Token is present) ---


@router.get("/api/merchants", response_model=list[schemas.Merchant])
def list_merchants(
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> list[dict]:
    merchants = service.list_merchants()
    if session is not None and session.authorized_merchant_ids:
        allowed = set(session.authorized_merchant_ids)
        return [m for m in merchants if m["merchant_id"] in allowed]
    return merchants


@router.get(
    "/api/merchants/{merchant_id}/dashboard",
    response_model=schemas.MerchantDashboard,
)
def merchant_dashboard(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    consent_writer: ConsentWriteRepository = Depends(get_consent_writer),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    if session is not None:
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
    "/api/merchants/{merchant_id}/orders",
    response_model=list[schemas.OrderSummary],
)
def merchant_orders(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> list[dict]:
    if session is not None:
        AuthService.require_order_level_access(session)
        AuthService.require_merchant_access(session, merchant_id)
    return service.list_orders(merchant_id)


@router.get("/api/orders/{order_id}", response_model=schemas.OrderDetail)
def order_detail(
    order_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    if session is not None:
        AuthService.require_order_level_access(session)
    order = service.get_order(order_id)
    if session is not None:
        AuthService.require_merchant_access(session, order["merchant_id"])
    return order


@router.get(
    "/api/merchants/{merchant_id}/audit-logs",
    response_model=list[schemas.AuditLogEntry],
)
def merchant_audit_logs(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> list[dict]:
    if session is not None:
        AuthService.require_merchant_access(session, merchant_id)
    return service.list_audit_logs(merchant_id)


@router.get(
    "/api/merchants/{merchant_id}/consent",
    response_model=schemas.MerchantConsent,
)
def merchant_consent(
    merchant_id: str,
    service: MerchantQueryService = Depends(get_query_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    if session is not None:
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


# --- B3 & V2 Contextual AI Assistant Bridge ---


@router.post("/api/orders/{order_id}/explain")
def explain_order_ai(
    order_id: str,
    payload: dict[str, Any] = Body(default_factory=dict),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    return service.explain_order(order_id, payload, session=session)


@router.post("/api/orders/{order_id}/draft")
def draft_order_ai(
    order_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    draft_type = str(payload.get("draft_type") or "claim")
    return service.generate_draft(order_id, draft_type, payload, session=session)


@router.post("/api/orders/{order_id}/vpbank-suggestion")
def suggest_vpbank_ai(
    order_id: str,
    payload: dict[str, Any] = Body(default_factory=dict),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    return service.suggest_vpbank(order_id, payload, session=session)


@router.post("/api/merchants/{merchant_id}/vpbank-advisory")
def advise_vpbank_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    return service.advise_vpbank(merchant_id, payload, session=session)


@router.post("/api/merchants/{merchant_id}/period-summary")
def period_summary_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    return service.summarize_period(merchant_id, payload, session=session)


@router.post("/api/merchants/{merchant_id}/cashflow-summary")
def cashflow_summary_ai(
    merchant_id: str,
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    return service.summarize_cashflow(merchant_id, payload, session=session)


@router.post("/api/assistant/query")
def assistant_query_ai(
    payload: dict[str, Any] = Body(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    return service.assistant_query(payload, session=session)


@router.get("/api/assistant/investigations/{investigation_id}")
def get_assistant_investigation(
    investigation_id: str,
    merchant_id: str = Query(...),
    service: AiBridgeService = Depends(get_ai_bridge_service),
    session: SessionClaims | None = Depends(get_optional_session),
) -> dict:
    return service.get_investigation(
        investigation_id, merchant_id=merchant_id, session=session
    )
