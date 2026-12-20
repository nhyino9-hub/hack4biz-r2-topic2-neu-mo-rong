"""FastAPI application factory with lifespan cleanup, ASGI auth, and exception mapping."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.auth import InternalApiKeyMiddleware
from app.api.routes import router
from app.application.errors import ConsentRequiredError, DraftLockedError
from app.container import AiContainer

TITLE = "DOSANA AI Advisory & Contextual Assistant Service"
VERSION = "0.2"


def create_app(
    container: AiContainer | None = None,
    *,
    enforce_internal_auth: bool | None = None,
) -> FastAPI:
    @asynccontextmanager
    async def _lifespan(fastapi_app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            active: AiContainer | None = getattr(fastapi_app.state, "container", None)
            if active is not None:
                active.close()

    app = FastAPI(title=TITLE, version=VERSION, lifespan=_lifespan)
    app.state.container = container

    app.add_middleware(
        InternalApiKeyMiddleware,
        enforce_internal_auth=enforce_internal_auth,
    )

    @app.exception_handler(ConsentRequiredError)
    def _handle_consent_required(
        _request: Request, exc: ConsentRequiredError
    ) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": str(exc)})

    @app.exception_handler(DraftLockedError)
    def _handle_draft_locked(
        _request: Request, exc: DraftLockedError
    ) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(Exception)
    def _handle_unexpected(_request: Request, _exc: Exception) -> JSONResponse:
        # Never leak raw prompts, API keys, or PII on HTTP 500
        return JSONResponse(
            status_code=500,
            content={"detail": "Lỗi nội bộ dịch vụ AI — vui lòng thử lại sau."},
        )

    app.include_router(router)
    return app


app = create_app()
