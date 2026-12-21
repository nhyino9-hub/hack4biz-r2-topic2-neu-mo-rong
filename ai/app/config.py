"""Provider-agnostic configuration loader for the DOSANA AI Service (AD-9)."""

from __future__ import annotations

import math
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

VALID_PROVIDERS: tuple[str, ...] = ("mock", "gemini", "openrouter")

DEFAULT_GEMINI_FAST_MODEL = "gemini-2.5-flash-lite"
DEFAULT_GEMINI_SLOW_MODEL = "gemini-3.5-flash-lite"
DEFAULT_OPENROUTER_FAST_MODEL = "google/gemini-2.5-flash-lite"
DEFAULT_OPENROUTER_SLOW_MODEL = "google/gemini-2.5-flash"
DEFAULT_OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_OPENROUTER_APP_NAME = "DOSANA AI Advisory Service"
DEFAULT_OPENAI_BASE_URL = "https://api.openai.com/v1"
DEFAULT_EMBEDDING_MODEL = "text-embedding-3-small"

MIN_TIMEOUT_SECONDS = 1
MAX_TIMEOUT_SECONDS = 25
DEFAULT_TIMEOUT_SECONDS = 25
DEFAULT_TEMPERATURE = 0.1
DEFAULT_MAX_TOKENS = 1200

_AUTO = object()


def _candidate_env_files() -> tuple[Path, ...]:
    """Return `.env` search candidates in AD-9 priority order."""
    repo_root = Path(__file__).resolve().parents[2]
    cwd = Path.cwd().resolve()
    raw_candidates = (
        repo_root / ".env",
        cwd / ".env",
        cwd.parent / ".env",
    )
    seen: set[Path] = set()
    unique: list[Path] = []
    for candidate in raw_candidates:
        if candidate not in seen:
            seen.add(candidate)
            unique.append(candidate)
    return tuple(unique)


def _strip_inline_comment(value: str) -> str:
    """Strip an unquoted inline comment preceded by whitespace."""
    for idx, ch in enumerate(value):
        if ch == "#" and idx > 0 and value[idx - 1].isspace():
            return value[:idx].rstrip()
    return value


def _parse_env_value(raw_value: str) -> str:
    """Parse a `.env` RHS value, preserving `#` inside quotes and stripping inline comments."""
    val = raw_value.strip()
    if not val:
        return ""
    if val[0] in ('"', "'"):
        quote = val[0]
        closing = val.find(quote, 1)
        if closing != -1:
            trailing = val[closing + 1 :].strip()
            if not trailing or trailing.startswith("#"):
                return val[1:closing]
    if val.startswith("#"):
        return ""
    return _strip_inline_comment(val)


def _parse_dotenv(path: Path) -> dict[str, str]:
    """Parse a `.env` file using stdlib Python only; skip missing files silently."""
    if not path.is_file():
        return {}
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue
        key, raw_value = line.split("=", 1)
        key = key.strip()
        if not key:
            continue
        values[key] = _parse_env_value(raw_value)
    return values


def _load_dotenv(env_file: Path | str | None | object) -> dict[str, str]:
    if env_file is None:
        return {}
    if env_file is _AUTO:
        for candidate in _candidate_env_files():
            if candidate.is_file():
                return _parse_dotenv(candidate)
        return {}
    if isinstance(env_file, (str, Path)):
        return _parse_dotenv(Path(env_file))
    raise TypeError(f"Unsupported env_file type: {type(env_file).__name__}")


def _normalize_model_slug(model_name: str, provider: str) -> str:
    """Apply OpenRouter `google/` prefix ONLY for bare `gemini-*` slugs; reject other bare slugs."""
    cleaned = model_name.strip()
    if provider == "openrouter" and cleaned and "/" not in cleaned:
        if cleaned.lower().startswith("gemini-"):
            return f"google/{cleaned}"
        raise ValueError(
            f"OpenRouter model slug {cleaned!r} must include a vendor prefix "
            "(e.g. 'openai/gpt-4.1'); only bare 'gemini-*' slugs auto-prefix with 'google/'."
        )
    return cleaned


def _parse_timeout_seconds(raw: str) -> int:
    text = raw.strip()
    if not text:
        return DEFAULT_TIMEOUT_SECONDS
    try:
        parsed = int(text)
    except ValueError:
        return DEFAULT_TIMEOUT_SECONDS
    if parsed <= 0:
        return MIN_TIMEOUT_SECONDS
    if parsed > MAX_TIMEOUT_SECONDS:
        return MAX_TIMEOUT_SECONDS
    return parsed


def _parse_temperature(raw: str) -> float:
    text = raw.strip()
    if not text:
        return DEFAULT_TEMPERATURE
    try:
        parsed = float(text)
    except ValueError:
        return DEFAULT_TEMPERATURE
    if not math.isfinite(parsed):
        return DEFAULT_TEMPERATURE
    return min(max(parsed, 0.0), 2.0)


def _parse_max_tokens(raw: str) -> int:
    text = raw.strip()
    if not text:
        return DEFAULT_MAX_TOKENS
    try:
        parsed = int(text)
    except ValueError:
        return DEFAULT_MAX_TOKENS
    if parsed <= 0:
        return DEFAULT_MAX_TOKENS
    return parsed


@dataclass(frozen=True)
class AiConfig:
    """Immutable AI service configuration (keeps legacy fields + AD-9 Dual-Track fields)."""

    provider: str = "mock"
    model: str = DEFAULT_GEMINI_SLOW_MODEL
    api_key: str = field(default="", repr=False)
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS
    internal_api_key: str = field(default="", repr=False)
    gemini_api_key: str = field(default="", repr=False)
    openrouter_api_key: str = field(default="", repr=False)
    openrouter_base_url: str = DEFAULT_OPENROUTER_BASE_URL
    openrouter_site_url: str = ""
    openrouter_app_name: str = DEFAULT_OPENROUTER_APP_NAME
    openai_api_key: str = field(default="", repr=False)
    openai_base_url: str = DEFAULT_OPENAI_BASE_URL
    embedding_model: str = DEFAULT_EMBEDDING_MODEL
    fast_model: str = DEFAULT_GEMINI_FAST_MODEL
    slow_model: str = DEFAULT_GEMINI_SLOW_MODEL
    temperature: float = DEFAULT_TEMPERATURE
    max_tokens: int = DEFAULT_MAX_TOKENS

    def __post_init__(self) -> None:
        if self.provider not in VALID_PROVIDERS:
            allowed = ", ".join(VALID_PROVIDERS)
            raise ValueError(
                f"Unsupported AI_PROVIDER {self.provider!r}; expected one of: {allowed}."
            )

    def resolve_api_key(self) -> str:
        """Resolve the active provider API key with legacy `AI_API_KEY` fallback."""
        if self.provider == "gemini":
            return self.gemini_api_key or self.api_key
        if self.provider == "openrouter":
            return self.openrouter_api_key or self.api_key
        return ""

    @classmethod
    def from_env(
        cls,
        env_file: Path | str | None | object = _AUTO,
        *,
        environ: Mapping[str, str] | None = None,
    ) -> AiConfig:
        """Load config with precedence: OS environment > `.env` > AD-9 defaults."""
        dotenv_values = _load_dotenv(env_file)
        source_env: Mapping[str, str] = os.environ if environ is None else environ
        merged: dict[str, str] = dict(dotenv_values)
        for key, value in source_env.items():
            merged[key] = value

        raw_provider = merged.get("AI_PROVIDER", "").strip().lower()
        provider = raw_provider or "mock"
        if provider not in VALID_PROVIDERS:
            allowed = ", ".join(VALID_PROVIDERS)
            raise ValueError(
                f"Unsupported AI_PROVIDER {provider!r}; expected one of: {allowed}."
            )

        if provider == "openrouter":
            default_fast = DEFAULT_OPENROUTER_FAST_MODEL
            default_slow = DEFAULT_OPENROUTER_SLOW_MODEL
        else:
            default_fast = DEFAULT_GEMINI_FAST_MODEL
            default_slow = DEFAULT_GEMINI_SLOW_MODEL

        raw_fast = merged.get("AI_FAST_MODEL", "").strip()
        raw_slow = merged.get("AI_SLOW_MODEL", "").strip()
        raw_legacy_model = merged.get("AI_MODEL", "").strip()

        fast_model = _normalize_model_slug(raw_fast or default_fast, provider)
        slow_model = _normalize_model_slug(
            raw_slow or raw_legacy_model or default_slow, provider
        )

        internal_api_key = merged.get("AI_INTERNAL_KEY", "").strip()
        gemini_api_key = merged.get("GEMINI_API_KEY", "").strip()
        openrouter_api_key = merged.get("OPENROUTER_API_KEY", "").strip()
        openai_api_key = merged.get("OPENAI_API_KEY", "").strip()
        legacy_api_key = merged.get("AI_API_KEY", "").strip()

        if provider == "gemini":
            effective_api_key = gemini_api_key or legacy_api_key
        elif provider == "openrouter":
            effective_api_key = openrouter_api_key or legacy_api_key
        else:
            effective_api_key = legacy_api_key

        openrouter_base_url = (
            merged.get("OPENROUTER_BASE_URL", "").strip()
            or DEFAULT_OPENROUTER_BASE_URL
        )
        openrouter_site_url = merged.get("OPENROUTER_SITE_URL", "").strip()
        openrouter_app_name = (
            merged.get("OPENROUTER_APP_NAME", "").strip()
            or DEFAULT_OPENROUTER_APP_NAME
        )
        openai_base_url = (
            merged.get("OPENAI_BASE_URL", "").strip()
            or DEFAULT_OPENAI_BASE_URL
        )
        embedding_model = (
            merged.get("AI_EMBEDDING_MODEL", "").strip()
            or DEFAULT_EMBEDDING_MODEL
        )

        timeout_seconds = _parse_timeout_seconds(
            merged.get("AI_TIMEOUT_SECONDS", "")
        )
        temperature = _parse_temperature(merged.get("AI_TEMPERATURE", ""))
        max_tokens = _parse_max_tokens(merged.get("AI_MAX_TOKENS", ""))

        return cls(
            provider=provider,
            model=slow_model,
            api_key=effective_api_key,
            timeout_seconds=timeout_seconds,
            internal_api_key=internal_api_key,
            gemini_api_key=gemini_api_key,
            openrouter_api_key=openrouter_api_key,
            openrouter_base_url=openrouter_base_url,
            openrouter_site_url=openrouter_site_url,
            openrouter_app_name=openrouter_app_name,
            openai_api_key=openai_api_key,
            openai_base_url=openai_base_url,
            embedding_model=embedding_model,
            fast_model=fast_model,
            slow_model=slow_model,
            temperature=temperature,
            max_tokens=max_tokens,
        )
