from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.application.errors import (
    AiConsentDeniedError,
    AiDraftLockedError,
    AiServiceTimeoutError,
    AiServiceUnavailableError,
    ResourceNotFoundError,
    StorageUnavailableError,
    WriteError,
)
from app.config import cors_origins_from_env
from app.container import AppContainer

TITLE = "B1 Merchant Revenue Assurance Reconciliation"
VERSION = "0.2"


def _is_write_path(request: Request) -> bool:
    path = request.url.path
    if path.startswith("/api/proposals/"):
        return True
    if path.endswith("/wait-confirmations"):
        return True
    if request.method == "POST" and path.startswith("/api/orders/"):
        if path.endswith("/explain") or path.endswith("/draft"):
            return True
    if request.method == "POST" and path.startswith("/api/merchants/"):
        if path.endswith("/cashflow-health/ai-summary") or path.endswith(
            "/vpbank-summary"
        ):
            return True
    if (
        request.method == "PUT"
        and path.startswith("/api/merchants/")
        and path.endswith("/consent")
    ):
        return True
    if path.startswith("/api/merchants/"):
        parts = path.rstrip("/").split("/")
        if "roles" in parts or "policy" in parts:
            return True
        if "actors" in parts and parts[-1] == "role":
            return True
    return False


def create_app(container: AppContainer | None = None) -> FastAPI:
    app = FastAPI(title=TITLE, version=VERSION)
    app.state.container = container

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

    @app.exception_handler(WriteError)
    def _handle_write_error(
        _request: Request, exc: WriteError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status,
            content={"detail": {"code": exc.code, "message": exc.message}},
        )

    @app.exception_handler(RequestValidationError)
    async def _handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        if _is_write_path(request):
            return JSONResponse(
                status_code=422,
                content={
                    "detail": {
                        "code": "VALIDATION_ERROR",
                        "message": "Dữ liệu yêu cầu không hợp lệ.",
                    }
                },
            )
        return await request_validation_exception_handler(request, exc)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins_from_env(),
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=[
            "Content-Type",
            "X-Demo-Actor-Id",
            "X-Demo-Role",
            "Idempotency-Key",
        ],
        allow_credentials=False,
    )
    app.include_router(router)
    return app


app = create_app()
