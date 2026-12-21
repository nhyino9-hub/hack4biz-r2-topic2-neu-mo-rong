from __future__ import annotations

import os
import secrets
from dataclasses import dataclass
from datetime import date, timedelta, timezone, tzinfo
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

BACKEND_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_DIR = BACKEND_DIR / "data"
DEFAULT_OUTPUT_DB = BACKEND_DIR / ".local" / "reconciliation.sqlite"

CONTRACT_VERSION = "0.1"
RULE_VERSION = "b1-1"

DEFAULT_AS_OF = "2026-12-02"
DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"
DEFAULT_AI_URL = "http://127.0.0.1:8001"
DEFAULT_AI_HTTP_TIMEOUT_SECONDS = 65
DEFAULT_ALERT_WEBHOOK_TIMEOUT_SECONDS = 5.0
DEFAULT_ZALO_BOT_API_BASE_URL = "https://bot-api.zaloplatforms.com"
_DEFAULT_EPHEMERAL_AUTH_SECRET = secrets.token_hex(32)


def _load_root_dotenv() -> dict[str, str]:
    env_path = BACKEND_DIR.parent / ".env"
    if not env_path.is_file():
        return {}
    values: dict[str, str] = {}
    for raw_line in env_path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        k, v = line.split("=", 1)
        val = v.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        values[k.strip()] = val
    return values


def _env_or_dotenv(name: str, default: str) -> str:
    raw = os.environ.get(name)
    if raw is not None and raw.strip():
        return raw.strip()
    dotenv_val = _load_root_dotenv().get(name, "").strip()
    return dotenv_val or default


def _env_int(name: str, default: int, *, minimum: int = 1) -> int:
    raw = _env_or_dotenv(name, str(default))
    try:
        return max(minimum, int(raw))
    except ValueError:
        return default


def _env_float(
    name: str, default: float, *, minimum: float = 0.2, maximum: float = 5.0
) -> float:
    raw = _env_or_dotenv(name, str(default))
    try:
        parsed = float(raw)
    except ValueError:
        return default
    return max(minimum, min(parsed, maximum))


def _env_bool(name: str, default: bool) -> bool:
    raw = _env_or_dotenv(name, "true" if default else "false").strip().lower()
    if raw in ("false", "0", "no", "off"):
        return False
    if raw in ("true", "1", "yes", "on"):
        return True
    return default


def load_timezone(name: str) -> tzinfo:
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        if name == DEFAULT_TIMEZONE:
            return timezone(timedelta(hours=7), DEFAULT_TIMEZONE)
        raise


def _env_str(name: str, default: str) -> str:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip()


def _env_path(name: str, default: Path) -> Path:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    return Path(raw.strip()).expanduser().resolve()


def _env_date(name: str, default: str) -> date:
    return date.fromisoformat(_env_str(name, default))


def cors_origins_from_env() -> list[str]:
    raw = os.environ.get("CORS_ORIGINS")
    if raw is None or not raw.strip():
        return ["*"]
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return origins or ["*"]


@dataclass(frozen=True)
class Config:
    dataset_dir: Path
    output_db: Path
    as_of_date: date
    timezone: tzinfo
    contract_version: str = CONTRACT_VERSION
    rule_version: str = RULE_VERSION
    ai_url: str = DEFAULT_AI_URL
    ai_internal_key: str = ""
    ai_http_timeout_seconds: int = DEFAULT_AI_HTTP_TIMEOUT_SECONDS
    auth_secret: str = _DEFAULT_EPHEMERAL_AUTH_SECRET
    auth_demo_enabled: bool = True
    google_client_id: str = ""
    google_verify_online: bool = False
    zalo_webhook_url: str = ""
    email_webhook_url: str = ""
    alert_webhook_timeout_seconds: float = DEFAULT_ALERT_WEBHOOK_TIMEOUT_SECONDS
    zalo_bot_token: str = ""
    zalo_bot_webhook_secret: str = ""
    zalo_bot_default_chat_id: str = ""
    zalo_bot_default_merchant_id: str = ""
    zalo_bot_chat_merchant_map: str = ""
    zalo_bot_display_name: str = ""
    zalo_bot_api_base_url: str = DEFAULT_ZALO_BOT_API_BASE_URL

    @classmethod
    def from_env(cls) -> "Config":
        google_client_id = _env_or_dotenv("GOOGLE_CLIENT_ID", "")
        return cls(
            dataset_dir=_env_path("B1_DATASET_DIR", DEFAULT_DATASET_DIR),
            output_db=_env_path("B1_OUTPUT_DB", DEFAULT_OUTPUT_DB),
            as_of_date=_env_date("B1_AS_OF_DATE", DEFAULT_AS_OF),
            timezone=load_timezone(_env_str("B1_TIMEZONE", DEFAULT_TIMEZONE)),
            ai_url=_env_or_dotenv("AI_URL", DEFAULT_AI_URL),
            ai_internal_key=_env_or_dotenv("AI_INTERNAL_KEY", ""),
            ai_http_timeout_seconds=_env_int(
                "AI_HTTP_TIMEOUT_SECONDS", DEFAULT_AI_HTTP_TIMEOUT_SECONDS, minimum=5
            ),
            auth_secret=_env_or_dotenv(
                "AUTH_SESSION_SECRET", _DEFAULT_EPHEMERAL_AUTH_SECRET
            ),
            auth_demo_enabled=_env_bool("AUTH_DEMO_ENABLED", True),
            google_client_id=google_client_id,
            google_verify_online=_env_bool(
                "GOOGLE_VERIFY_ONLINE", bool(google_client_id)
            ),
            zalo_webhook_url=_env_or_dotenv("ZALO_WEBHOOK_URL", ""),
            email_webhook_url=_env_or_dotenv("EMAIL_WEBHOOK_URL", ""),
            alert_webhook_timeout_seconds=_env_float(
                "ALERT_WEBHOOK_TIMEOUT_SECONDS",
                DEFAULT_ALERT_WEBHOOK_TIMEOUT_SECONDS,
                minimum=0.2,
                maximum=5.0,
            ),
            zalo_bot_token=_env_or_dotenv("ZALO_BOT_TOKEN", ""),
            zalo_bot_webhook_secret=_env_or_dotenv("ZALO_BOT_WEBHOOK_SECRET", ""),
            zalo_bot_default_chat_id=_env_or_dotenv("ZALO_BOT_DEFAULT_CHAT_ID", ""),
            zalo_bot_default_merchant_id=_env_or_dotenv(
                "ZALO_BOT_DEFAULT_MERCHANT_ID", ""
            ),
            zalo_bot_chat_merchant_map=_env_or_dotenv(
                "ZALO_BOT_CHAT_MERCHANT_MAP", ""
            ),
            zalo_bot_display_name=_env_or_dotenv("ZALO_BOT_DISPLAY_NAME", ""),
            zalo_bot_api_base_url=_env_or_dotenv(
                "ZALO_BOT_API_BASE_URL", DEFAULT_ZALO_BOT_API_BASE_URL
            ),
        )

    @property
    def sqlite_path(self) -> Path:
        return self.dataset_dir / "data" / "revenue_assurance.sqlite"

    @property
    def reference_dir(self) -> Path:
        return self.dataset_dir / "reference"

    @property
    def practice_path(self) -> Path:
        return self.dataset_dir / "practice_set" / "practice_t2_payouts.csv"

    @property
    def manifest_path(self) -> Path:
        return BACKEND_DIR / "data-manifest.json"
