from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import cors_origins_from_env

TITLE = "B1 Merchant Revenue Assurance Reconciliation"
VERSION = "0.1"


def create_app() -> FastAPI:
    app = FastAPI(title=TITLE, version=VERSION)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins_from_env(),
        allow_methods=["GET"],
        allow_headers=["*"],
    )
    app.include_router(router)
    return app


app = create_app()
