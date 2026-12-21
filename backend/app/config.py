from __future__ import annotations

import os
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


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    value = raw.strip().lower()
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    return default


def _env_int_min(name: str, default: int, minimum: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return max(minimum, default)
    try:
        value = int(raw.strip())
    except ValueError:
        return max(minimum, default)
    return max(minimum, value)


DEFAULT_CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]


def cors_origins_from_env() -> list[str]:
    raw = os.environ.get("CORS_ORIGINS")
    if raw is None or not raw.strip():
        return list(DEFAULT_CORS_ORIGINS)
    origins = [
        origin.strip()
        for origin in raw.split(",")
        if origin.strip() and origin.strip() != "*"
    ]
    return origins or list(DEFAULT_CORS_ORIGINS)


@dataclass(frozen=True)
class Config:
    dataset_dir: Path
    output_db: Path
    as_of_date: date
    timezone: tzinfo
    contract_version: str = CONTRACT_VERSION
    rule_version: str = RULE_VERSION
    demo_mode: bool = True
    ai_mode: str = "mock"
    ai_url: str = ""
    ai_timeout_seconds: int = 60
    ai_internal_key: str = ""
    ai_http_timeout_seconds: int = DEFAULT_AI_HTTP_TIMEOUT_SECONDS

    @classmethod
    def from_env(cls) -> "Config":
        ai_mode = _env_str("AI_MODE", "mock").lower()
        if ai_mode not in {"mock", "http"}:
            raise ValueError(f"invalid AI_MODE: {ai_mode}")
        return cls(
            dataset_dir=_env_path("B1_DATASET_DIR", DEFAULT_DATASET_DIR),
            output_db=_env_path("B1_OUTPUT_DB", DEFAULT_OUTPUT_DB),
            as_of_date=_env_date("B1_AS_OF_DATE", DEFAULT_AS_OF),
            timezone=load_timezone(_env_str("B1_TIMEZONE", DEFAULT_TIMEZONE)),
            demo_mode=_env_bool("DOSANA_DEMO_MODE", True),
            ai_mode=ai_mode,
            ai_url=_env_str("AI_URL", ""),
            ai_timeout_seconds=_env_int_min("AI_TIMEOUT_SECONDS", 60, 60),
            ai_internal_key=_env_str("AI_INTERNAL_KEY", ""),
            ai_http_timeout_seconds=_env_int(
                "AI_HTTP_TIMEOUT_SECONDS", DEFAULT_AI_HTTP_TIMEOUT_SECONDS, minimum=5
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
