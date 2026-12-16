from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.application.errors import ResourceNotFoundError, StorageUnavailableError
from app.config import cors_origins_from_env
from app.container import AppContainer

TITLE = "B1 Merchant Revenue Assurance Reconciliation"
VERSION = "0.1"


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

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins_from_env(),
        allow_methods=["GET"],
        allow_headers=["*"],
    )
    app.include_router(router)
    return app


app = create_app()
