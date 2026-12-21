"""Infrastructure adapter that verifies real Google ID tokens via Google's tokeninfo endpoint."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

import httpx

from app.application.errors import AuthenticationError

DEFAULT_GOOGLE_TOKENINFO_URL = "https://oauth2.googleapis.com/tokeninfo"
VALID_GOOGLE_ISSUERS = frozenset({"https://accounts.google.com", "accounts.google.com"})


class GoogleTokenInfoVerifier:
    """Cryptographically verifies Google Identity Services ID tokens with Google."""

    def __init__(
        self,
        *,
        expected_client_id: str,
        tokeninfo_url: str = DEFAULT_GOOGLE_TOKENINFO_URL,
        timeout_seconds: float = 5.0,
        client: httpx.Client | None = None,
        clock: Callable[[], int] | None = None,
    ) -> None:
        self._expected_client_id = expected_client_id.strip()
        self._tokeninfo_url = tokeninfo_url
        self._timeout = max(0.5, min(float(timeout_seconds), 5.0))
        self._client = client
        self._clock = clock or (lambda: int(time.time()))

    def __call__(self, id_token: str) -> dict[str, Any]:
        token = (id_token or "").strip()
        if not token or len(token.split(".")) != 3:
            raise AuthenticationError("Invalid Google ID token format.")

        try:
            if self._client is not None:
                response = self._client.get(
                    self._tokeninfo_url,
                    params={"id_token": token},
                    timeout=self._timeout,
                )
            else:
                with httpx.Client(timeout=self._timeout) as client:
                    response = client.get(
                        self._tokeninfo_url,
                        params={"id_token": token},
                    )
        except httpx.HTTPError as exc:
            raise AuthenticationError(
                "Unable to verify Google ID token with Google."
            ) from exc

        if response.status_code != 200:
            raise AuthenticationError("Google rejected the provided ID token.")

        try:
            data = response.json()
        except ValueError as exc:
            raise AuthenticationError("Malformed response from Google token verifier.") from exc

        if not isinstance(data, dict):
            raise AuthenticationError("Malformed payload from Google token verifier.")

        iss = str(data.get("iss") or "").strip()
        if iss not in VALID_GOOGLE_ISSUERS:
            raise AuthenticationError("Google ID token issuer is invalid.")

        aud = str(data.get("aud") or "").strip()
        if self._expected_client_id and aud != self._expected_client_id:
            raise AuthenticationError("Google ID token audience does not match GOOGLE_CLIENT_ID.")

        sub = str(data.get("sub") or "").strip()
        if not sub:
            raise AuthenticationError("Google ID token missing subject.")

        raw_exp = data.get("exp")
        try:
            exp = int(str(raw_exp))
        except (TypeError, ValueError) as exc:
            raise AuthenticationError("Google ID token missing valid expiration.") from exc

        if exp <= self._clock():
            raise AuthenticationError("Google ID token has expired.")

        # Return only non-PII display fields (never expose raw email).
        sanitized: dict[str, Any] = {
            "sub": sub,
            "aud": aud,
            "iss": iss,
            "exp": exp,
        }
        if isinstance(data.get("name"), str) and data["name"].strip():
            sanitized["name"] = data["name"].strip()
        if isinstance(data.get("given_name"), str) and data["given_name"].strip():
            sanitized["given_name"] = data["given_name"].strip()
        return sanitized
