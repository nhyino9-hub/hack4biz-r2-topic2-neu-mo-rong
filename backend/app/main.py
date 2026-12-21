from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.application.errors import (
    AiConsentDeniedError,
    AiDraftLockedError,
    AiServiceTimeoutError,
    AiServiceUnavailableError,
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    ResourceNotFoundError,
    StorageUnavailableError,
    ValidationError,
)
from app.config import cors_origins_from_env
from app.container import AppContainer

TITLE = "B1 Merchant Revenue Assurance Reconciliation"
VERSION = "0.2"


def create_app(container: AppContainer | None = None) -> FastAPI:
    app = FastAPI(title=TITLE, version=VERSION)
    app.state.container = container

    @app.exception_handler(ValidationError)
    def _handle_validation_error(
        _request: Request, exc: ValidationError
    ) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(ConflictError)
    def _handle_conflict_error(
        _request: Request, exc: ConflictError
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(AuthenticationError)
    def _handle_authentication_error(
        _request: Request, exc: AuthenticationError
    ) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": str(exc)})

    @app.exception_handler(AuthorizationError)
    def _handle_authorization_error(
        _request: Request, exc: AuthorizationError
    ) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": str(exc)})

    @app.exception_handler(ResourceNotFoundError)
    def _handle_not_found(_request: Request, exc: ResourceNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(StorageUnavailableError)
    def _handle_storage_unavailable(
        _request: Request, exc: StorageUnavailableError
    ) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(exc)})

    @app.exception_handler(AiConsentDeniedError)
    def _handle_ai_consent_denied(
        _request: Request, exc: AiConsentDeniedError
    ) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": str(exc)})

    @app.exception_handler(AiDraftLockedError)
    def _handle_ai_draft_locked(
        _request: Request, exc: AiDraftLockedError
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(AiServiceUnavailableError)
    def _handle_ai_unavailable(
        _request: Request, exc: AiServiceUnavailableError
    ) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(exc)})

    @app.exception_handler(AiServiceTimeoutError)
    def _handle_ai_timeout(
        _request: Request, exc: AiServiceTimeoutError
    ) -> JSONResponse:
        return JSONResponse(status_code=504, content={"detail": str(exc)})

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins_from_env(),
        allow_methods=["GET", "POST", "PUT", "OPTIONS"],
        allow_headers=["*"],
    )
    app.include_router(router)
    return app


app = create_app()
