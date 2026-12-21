"""FastAPI dependency providers backed by the application container."""

from __future__ import annotations

from fastapi import Depends, Header, Request

from app.application.ai_bridge_service import AiBridgeService
from app.application.auth_service import AuthService, SessionClaims
from app.application.errors import AuthenticationError
from app.application.ops_service import OperationsService
from app.application.ports import ConsentWriteRepository
from app.application.query_service import MerchantQueryService
from app.application.zalo_bot_service import ZaloBotService
from app.container import AppContainer, build_container


def get_container(request: Request) -> AppContainer:
    configured: AppContainer | None = getattr(request.app.state, "container", None)
    if configured is not None:
        return configured
    return build_container()


def get_query_service(
    container: AppContainer = Depends(get_container),
) -> MerchantQueryService:
    return container.get_query_service()


def get_ai_bridge_service(
    container: AppContainer = Depends(get_container),
) -> AiBridgeService:
    return container.get_ai_bridge_service()


def get_auth_service(
    container: AppContainer = Depends(get_container),
) -> AuthService:
    return container.get_auth_service()


def get_consent_writer(
    container: AppContainer = Depends(get_container),
) -> ConsentWriteRepository:
    return container.get_consent_writer()


def get_ops_service(
    container: AppContainer = Depends(get_container),
) -> OperationsService:
    return container.get_ops_service()


def get_zalo_bot_service(
    container: AppContainer = Depends(get_container),
) -> ZaloBotService:
    return container.get_zalo_bot_service()


def get_optional_session(
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
    auth_service: AuthService = Depends(get_auth_service),
) -> SessionClaims | None:
    if x_session_token is None or not x_session_token.strip():
        return None
    return auth_service.verify_token(x_session_token)


def get_required_session(
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
    auth_service: AuthService = Depends(get_auth_service),
) -> SessionClaims:
    if x_session_token is None or not x_session_token.strip():
        raise AuthenticationError("Missing X-Session-Token header.")
    return auth_service.verify_token(x_session_token)


def verify_zalo_webhook_secret(
    x_bot_api_secret_token: str | None = Header(
        default=None, alias="X-Bot-Api-Secret-Token"
    ),
    zalo_service: ZaloBotService = Depends(get_zalo_bot_service),
) -> None:
    zalo_service.verify_webhook_secret(x_bot_api_secret_token)
