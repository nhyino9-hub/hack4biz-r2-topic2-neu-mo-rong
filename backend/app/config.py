from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from zoneinfo import ZoneInfo

BACKEND_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_DIR = BACKEND_DIR / "data"
DEFAULT_OUTPUT_DB = BACKEND_DIR / ".local" / "reconciliation.sqlite"

CONTRACT_VERSION = "0.1"
RULE_VERSION = "b1-1"

DEFAULT_AS_OF = "2026-12-02"
DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"


def _env_path(name: str, default: Path) -> Path:
    raw = os.environ.get(name)
    if not raw:
        return default
    return Path(raw).expanduser().resolve()


def _env_date(name: str, default: str) -> date:
    return date.fromisoformat(os.environ.get(name, default))


@dataclass(frozen=True)
class Config:
    dataset_dir: Path
    output_db: Path
    as_of_date: date
    timezone: ZoneInfo
    contract_version: str = CONTRACT_VERSION
    rule_version: str = RULE_VERSION

    @classmethod
    def from_env(cls) -> "Config":
        return cls(
            dataset_dir=_env_path("B1_DATASET_DIR", DEFAULT_DATASET_DIR),
            output_db=_env_path("B1_OUTPUT_DB", DEFAULT_OUTPUT_DB),
            as_of_date=_env_date("B1_AS_OF_DATE", DEFAULT_AS_OF),
            timezone=ZoneInfo(os.environ.get("B1_TIMEZONE", DEFAULT_TIMEZONE)),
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
