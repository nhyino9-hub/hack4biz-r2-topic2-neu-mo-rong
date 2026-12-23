"""Server-signed HMAC-SHA256 role session service (pure stdlib, ZERO framework/IO)."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, Literal

from app.application.errors import (
    AuthenticationError,
    AuthorizationError,
    StorageUnavailableError,
)
from app.application.ports import MerchantReadRepository
from app.pii import mask_text

ActorRole = Literal["merchant_owner", "accountant", "rm_vpbank"]
AuthProvider = Literal["demo", "google"]

TOKEN_PREFIX = "dosana.v1"
DEFAULT_SESSION_TTL_SECONDS = 8 * 3600
PINNED_HOUSEHOLD_FIRST: tuple[str, ...] = ("MCH-018", "MCH-011", "MCH-028")
PINNED_SME_FIRST: tuple[str, ...] = ("MCH-011", "MCH-018", "MCH-028")

_PROFILE_SPECS: dict[str, dict[str, Any]] = {
    "merchant_owner": {
        "actor_role": "merchant_owner",
        "business_segment": "household",
        "default_name": "Chủ hộ kinh doanh",
        "preferred_merchants": PINNED_HOUSEHOLD_FIRST,
    },
    "household_owner": {
        "actor_role": "merchant_owner",
        "business_segment": "household",
        "default_name": "Chủ hộ kinh doanh",
        "preferred_merchants": PINNED_HOUSEHOLD_FIRST,
    },
    "sme_owner": {
        "actor_role": "merchant_owner",
        "business_segment": "sme",
        "default_name": "Giám đốc doanh nghiệp SME",
        "preferred_merchants": PINNED_SME_FIRST,
    },
    "accountant": {
        "actor_role": "accountant",
        "business_segment": "sme",
        "default_name": "Kế toán trưởng",
        "preferred_merchants": PINNED_SME_FIRST,
    },
    "rm_vpbank": {
        "actor_role": "rm_vpbank",
        "business_segment": "bank_rm",
        "default_name": "Chuyên viên QHKH VPBank (RM)",
        "preferred_merchants": PINNED_SME_FIRST,
    },
}


@dataclass(frozen=True)
class SessionClaims:
    sub: str
    profile: str
    actor_role: ActorRole
    display_name: str
    business_segment: str
    auth_provider: AuthProvider
    authorized_merchant_ids: tuple[str, ...]
    issued_at: int
    expires_at: int

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "sub": self.sub,
            "profile": self.profile,
            "actor_role": self.actor_role,
            "display_name": self.display_name,
            "business_segment": self.business_segment,
            "auth_provider": self.auth_provider,
            "authorized_merchant_ids": list(self.authorized_merchant_ids),
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
        }


@dataclass(frozen=True)
class IssuedSession:
    token: str
    claims: SessionClaims

    def to_response_dict(self) -> dict[str, Any]:
        return {
            "session_token": self.token,
            **self.claims.to_public_dict(),
        }


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(raw: str) -> bytes:
    padding = "=" * ((4 - len(raw) % 4) % 4)
    try:
        return base64.urlsafe_b64decode((raw + padding).encode("ascii"))
    except Exception as exc:
        raise AuthenticationError("Malformed base64url token segment.") from exc


def _safe_display_name(raw_name: str | None, fallback: str) -> str:
    if not raw_name or not raw_name.strip():
        return fallback
    cleaned = raw_name.strip()
    if "@" in cleaned:
        cleaned = cleaned.split("@", 1)[0]
    cleaned = mask_text(cleaned)[:60].strip()
    return cleaned or fallback


def _default_google_jwt_parse(
    id_token: str,
    *,
    expected_client_id: str,
    now: int,
) -> dict[str, Any]:
    parts = id_token.strip().split(".")
    if len(parts) != 3 or any(not p for p in parts):
        raise AuthenticationError("Invalid Google ID token format.")
    try:
        header = json.loads(_b64url_decode(parts[0]).decode("utf-8"))
        payload = json.loads(_b64url_decode(parts[1]).decode("utf-8"))
    except AuthenticationError:
        raise
    except Exception as exc:
        raise AuthenticationError("Unable to decode Google ID token JSON.") from exc

    if not isinstance(header, dict) or not isinstance(payload, dict):
        raise AuthenticationError("Malformed Google ID token claims.")

    sub = str(payload.get("sub") or "").strip()
    if not sub:
        raise AuthenticationError("Google ID token missing subject claim.")

    exp = payload.get("exp")
    if exp is None or isinstance(exp, bool) or not isinstance(exp, (int, float)):
        raise AuthenticationError("Google ID token missing or invalid exp claim.")
    if int(exp) <= now:
        raise AuthenticationError("Google ID token has expired.")

    iss = str(payload.get("iss") or "").strip()
    if iss not in ("accounts.google.com", "https://accounts.google.com"):
        raise AuthenticationError("Google ID token missing or invalid issuer claim.")

    if expected_client_id:
        aud = str(payload.get("aud") or "").strip()
        if aud != expected_client_id:
            raise AuthenticationError("Google ID token audience mismatch.")

    return payload


class AuthService:
    """Signs and verifies HMAC-SHA256 role sessions for Demo and Google login."""

    def __init__(
        self,
        *,
        secret: str,
        demo_enabled: bool = True,
        google_client_id: str = "",
        repository: MerchantReadRepository | None = None,
        clock: Callable[[], int] | None = None,
        google_verifier: Callable[[str], dict[str, Any]] | None = None,
    ) -> None:
        if not secret or not secret.strip():
            raise ValueError("AuthService secret must be non-empty.")
        self._secret = secret.encode("utf-8")
        self._demo_enabled = bool(demo_enabled)
        self._google_client_id = google_client_id.strip()
        self._repository = repository
        self._clock = clock or (lambda: int(time.time()))
        self._google_verifier = google_verifier

    def get_public_config(self) -> dict[str, Any]:
        return {
            "google_client_id": self._google_client_id,
            "demo_enabled": self._demo_enabled,
        }

    def _sign(self, payload_b64: str) -> str:
        digest = hmac.new(
            self._secret,
            f"{TOKEN_PREFIX}.{payload_b64}".encode("ascii"),
            hashlib.sha256,
        ).digest()
        return _b64url_encode(digest)

    def _encode_claims(self, claims: SessionClaims) -> str:
        payload_bytes = json.dumps(
            claims.to_public_dict(),
            separators=(",", ":"),
            sort_keys=True,
            ensure_ascii=False,
        ).encode("utf-8")
        payload_b64 = _b64url_encode(payload_bytes)
        sig_b64 = self._sign(payload_b64)
        return f"{TOKEN_PREFIX}.{payload_b64}.{sig_b64}"

    def _resolve_authorized_merchants(
        self,
        preferred: tuple[str, ...],
        requested_ids: Sequence[str] | None = None,
    ) -> tuple[str, ...]:
        available_ids: list[str] = []
        if self._repository is not None:
            try:
                self._repository.ensure_ready()
                available_ids = [
                    str(m["merchant_id"])
                    for m in self._repository.merchants()
                    if isinstance(m, dict) and m.get("merchant_id")
                ]
            except StorageUnavailableError:
                available_ids = []

        if requested_ids is not None:
            cleaned = [mid.strip() for mid in requested_ids if mid and mid.strip()]
            if available_ids:
                allowed = [mid for mid in cleaned if mid in available_ids]
                if allowed:
                    return tuple(dict.fromkeys(allowed))
                if cleaned:
                    pinned = [mid for mid in preferred if mid in available_ids]
                    if pinned:
                        return tuple(pinned)
            elif cleaned:
                return tuple(dict.fromkeys(cleaned))

        if available_ids:
            pinned = [mid for mid in preferred if mid in available_ids]
            rest = [mid for mid in available_ids if mid not in pinned]
            return tuple(pinned + rest)

        return preferred

    def _resolve_profile(self, profile: str) -> tuple[str, dict[str, Any]]:
        normalized = (profile or "merchant_owner").strip().lower()
        spec = _PROFILE_SPECS.get(normalized)
        if spec is None:
            raise AuthenticationError(f"Unsupported auth profile: {profile}")
        return normalized, spec

    def issue_demo_session(
        self,
        profile: str = "merchant_owner",
        *,
        display_name: str | None = None,
        merchant_ids: Sequence[str] | None = None,
        ttl_seconds: int = DEFAULT_SESSION_TTL_SECONDS,
    ) -> IssuedSession:
        if not self._demo_enabled:
            raise AuthorizationError(
                "Demo login is disabled by server configuration (AUTH_DEMO_ENABLED=false)."
            )
        normalized, spec = self._resolve_profile(profile)
        now = self._clock()
        ttl = max(60, int(ttl_seconds))
        authorized = self._resolve_authorized_merchants(
            spec["preferred_merchants"],
            merchant_ids,
        )
        claims = SessionClaims(
            sub=f"demo:{normalized}",
            profile=normalized,
            actor_role=spec["actor_role"],
            display_name=_safe_display_name(display_name, spec["default_name"]),
            business_segment=spec["business_segment"],
            auth_provider="demo",
            authorized_merchant_ids=authorized,
            issued_at=now,
            expires_at=now + ttl,
        )
        return IssuedSession(token=self._encode_claims(claims), claims=claims)

    def issue_google_session(
        self,
        id_token: str,
        *,
        profile: str = "merchant_owner",
        merchant_ids: Sequence[str] | None = None,
        ttl_seconds: int = DEFAULT_SESSION_TTL_SECONDS,
    ) -> IssuedSession:
        if not id_token or not id_token.strip():
            raise AuthenticationError("Google ID token is required.")
        normalized, spec = self._resolve_profile(profile)
        now = self._clock()
        if self._google_verifier is not None:
            google_claims = self._google_verifier(id_token.strip())
        else:
            if not self._demo_enabled:
                raise AuthorizationError(
                    "Google login without a cryptographic verifier is disabled when AUTH_DEMO_ENABLED=false."
                )
            google_claims = _default_google_jwt_parse(
                id_token,
                expected_client_id=self._google_client_id,
                now=now,
            )

        sub = str(google_claims.get("sub") or "").strip()
        if not sub:
            raise AuthenticationError("Verified Google token missing subject.")

        raw_name = google_claims.get("name") or google_claims.get("given_name")
        ttl = max(60, int(ttl_seconds))
        authorized = self._resolve_authorized_merchants(
            spec["preferred_merchants"],
            merchant_ids,
        )
        claims = SessionClaims(
            sub=f"google:{sub[:40]}",
            profile=normalized,
            actor_role=spec["actor_role"],
            display_name=_safe_display_name(
                str(raw_name) if raw_name else None,
                spec["default_name"],
            ),
            business_segment=spec["business_segment"],
            auth_provider="google",
            authorized_merchant_ids=authorized,
            issued_at=now,
            expires_at=now + ttl,
        )
        return IssuedSession(token=self._encode_claims(claims), claims=claims)

    def verify_token(self, token: str, *, now: int | None = None) -> SessionClaims:
        raw = (token or "").strip()
        if not raw.isascii():
            raise AuthenticationError("Invalid session token format.")
        parts = raw.split(".")
        if len(parts) != 4 or f"{parts[0]}.{parts[1]}" != TOKEN_PREFIX:
            raise AuthenticationError("Invalid session token format.")

        payload_b64, sig_b64 = parts[2], parts[3]
        expected_sig = self._sign(payload_b64)
        if not hmac.compare_digest(sig_b64, expected_sig):
            raise AuthenticationError("Invalid session token signature.")

        try:
            payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
        except AuthenticationError:
            raise
        except Exception as exc:
            raise AuthenticationError("Corrupted session token payload.") from exc

        if not isinstance(payload, dict):
            raise AuthenticationError("Invalid session token payload.")

        current_time = self._clock() if now is None else int(now)
        expires_at = payload.get("expires_at")
        issued_at = payload.get("issued_at")
        if (
            isinstance(expires_at, bool)
            or not isinstance(expires_at, int)
            or isinstance(issued_at, bool)
            or not isinstance(issued_at, int)
        ):
            raise AuthenticationError("Invalid session timestamp claims.")
        if expires_at <= current_time:
            raise AuthenticationError("Session token has expired.")

        actor_role = payload.get("actor_role")
        if actor_role not in ("merchant_owner", "accountant", "rm_vpbank"):
            raise AuthenticationError("Invalid actor_role in session token.")

        auth_provider = payload.get("auth_provider")
        if auth_provider not in ("demo", "google"):
            raise AuthenticationError("Invalid auth_provider in session token.")

        raw_mids = payload.get("authorized_merchant_ids")
        if (
            not isinstance(raw_mids, list)
            or len(raw_mids) == 0
            or not all(isinstance(m, str) and m.strip() for m in raw_mids)
        ):
            raise AuthenticationError("Invalid or empty authorized_merchant_ids claim.")

        return SessionClaims(
            sub=str(payload.get("sub") or ""),
            profile=str(payload.get("profile") or actor_role),
            actor_role=actor_role,
            display_name=str(payload.get("display_name") or ""),
            business_segment=str(payload.get("business_segment") or "household"),
            auth_provider=auth_provider,
            authorized_merchant_ids=tuple(raw_mids),
            issued_at=issued_at,
            expires_at=expires_at,
        )

    @staticmethod
    def require_merchant_access(session: SessionClaims, merchant_id: str) -> None:
        if not session.authorized_merchant_ids or merchant_id not in session.authorized_merchant_ids:
            raise AuthorizationError(
                f"Session is not authorized to access merchant {merchant_id}."
            )

    @staticmethod
    def require_order_level_access(session: SessionClaims) -> None:
        if session.actor_role == "rm_vpbank":
            raise AuthorizationError(
                "VPBank RM role is restricted to aggregate views and cannot access order-level details."
            )
