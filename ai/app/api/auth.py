"""ASGI internal API key authentication middleware (401 before 422, /health public)."""

from __future__ import annotations

import hmac
import json
from typing import Any

from app.api.dependencies import resolve_ai_container


class InternalApiKeyMiddleware:
    """Enforces X-Internal-API-Key on /v1/* using constant-time comparison before Pydantic validation."""

    def __init__(self, app: Any, *, enforce_internal_auth: bool | None = None) -> None:
        self._app = app
        self._enforce_override = enforce_internal_auth

    def _resolve_auth_policy(self, scope: dict[str, Any]) -> tuple[bool, str]:
        fastapi_app = scope.get("app")
        if fastapi_app is None or getattr(fastapi_app, "state", None) is None:
            return (bool(self._enforce_override), "")
        container = resolve_ai_container(fastapi_app)
        cfg = container.config
        expected = cfg.internal_api_key or ""
        if self._enforce_override is not None:
            return (self._enforce_override, expected)
        # Fail-closed whenever key is configured OR provider is non-mock (live production)
        should_enforce = bool(expected) or cfg.provider != "mock"
        return (should_enforce, expected)

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self._app(scope, receive, send)
            return

        path = str(scope.get("path") or "")
        if path == "/health" or not path.startswith("/v1/"):
            await self._app(scope, receive, send)
            return

        should_enforce, expected_key = self._resolve_auth_policy(scope)
        if not should_enforce:
            await self._app(scope, receive, send)
            return

        headers = {
            k.decode("latin-1").lower(): v.decode("latin-1")
            for k, v in scope.get("headers", ())
        }
        provided = headers.get("x-internal-api-key", "")

        if not expected_key or not provided or not hmac.compare_digest(provided, expected_key):
            body = json.dumps(
                {"detail": "Thiếu hoặc sai khóa nội bộ X-Internal-API-Key."},
                ensure_ascii=False,
            ).encode("utf-8")
            await send(
                {
                    "type": "http.response.start",
                    "status": 401,
                    "headers": [
                        (b"content-type", b"application/json; charset=utf-8"),
                        (b"content-length", str(len(body)).encode("ascii")),
                    ],
                }
            )
            await send({"type": "http.response.body", "body": body})
            return

        await self._app(scope, receive, send)
