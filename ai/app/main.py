from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.application.errors import ConsentRequiredError, DraftLockedError
from app.container import AiContainer

TITLE = "DOSANA AI Advisory Service"
VERSION = "0.1"


def create_app(container: AiContainer | None = None) -> FastAPI:
    app = FastAPI(title=TITLE, version=VERSION)
    app.state.container = container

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

    app.include_router(router)
    return app


app = create_app()
