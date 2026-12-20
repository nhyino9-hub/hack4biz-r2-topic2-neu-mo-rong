"""Google Gemini REST adapters (x-goog-api-key header only, thinkingConfig auto-tuning, retries=0)."""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from typing import Any

import httpx

from app.application.errors import ProviderCallError
from app.domain.models import (
    ChoiceResult,
    NoulResult,
    ScoreResult,
    normalize_probabilities,
)

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"


def _thinking_config_for_model(model_name: str, *, fast: bool) -> dict[str, Any] | None:
    """Match Gemini generation family so fast track avoids 400 errors across 2.5 vs 3.x."""
    lowered = model_name.lower()
    if "gemini-2.5" in lowered:
        return {"thinkingBudget": 0} if fast else None
    if re.search(r"gemini-[34]\.", lowered):
        return {"thinkingLevel": "LOW"} if fast else None
    return None


def _extract_json_payload(data: dict[str, Any], *, provider: str) -> dict[str, Any]:
    candidates = data.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise ProviderCallError("Gemini returned no candidates.", provider=provider, reason="empty_response")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(str(p.get("text", "")) for p in parts if isinstance(p, dict)).strip()
    if not text:
        raise ProviderCallError("Gemini returned empty text.", provider=provider, reason="empty_response")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ProviderCallError(
            "Gemini returned invalid JSON.", provider=provider, reason="invalid_json"
        ) from exc
    if not isinstance(parsed, dict):
        raise ProviderCallError(
            "Gemini JSON root must be an object.", provider=provider, reason="invalid_json"
        )
    return parsed


def _call_gemini_json(
    *,
    client: httpx.Client,
    api_key: str,
    model_name: str,
    system_prompt: str,
    user_prompt: str,
    json_schema: dict[str, Any],
    temperature: float,
    max_tokens: int,
    timeout_seconds: float,
    fast: bool,
) -> dict[str, Any]:
    if not api_key:
        raise ProviderCallError("Missing Gemini API key.", provider="gemini", reason="missing_key")
    url = f"{GEMINI_API_BASE}/models/{model_name}:generateContent"
    generation_config: dict[str, Any] = {
        "temperature": temperature,
        "maxOutputTokens": max_tokens,
        "responseMimeType": "application/json",
        "responseJsonSchema": json_schema,
    }
    thinking = _thinking_config_for_model(model_name, fast=fast)
    if thinking is not None:
        generation_config["thinkingConfig"] = thinking

    body = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": generation_config,
    }
    try:
        response = client.post(
            url,
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            json=body,
            timeout=timeout_seconds,
        )
    except httpx.TimeoutException as exc:
        raise ProviderCallError(
            "Gemini request timed out.", provider="gemini", reason="timeout"
        ) from exc
    except httpx.HTTPError as exc:
        raise ProviderCallError(
            "Gemini HTTP transport error.", provider="gemini", reason="network_error"
        ) from exc

    if response.status_code >= 400:
        raise ProviderCallError(
            f"Gemini returned HTTP {response.status_code}.",
            provider="gemini",
            reason="http_error",
            status_code=response.status_code,
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise ProviderCallError(
            "Gemini HTTP body is not valid JSON.", provider="gemini", reason="invalid_json"
        ) from exc
    return _extract_json_payload(payload, provider="gemini")


class GeminiFastAdapter:
    """System 1 Gemini adapter implementing FastDecisionPort."""

    def __init__(
        self,
        *,
        client: httpx.Client,
        api_key: str,
        model_name: str,
        temperature: float = 0.1,
        max_tokens: int = 800,
    ) -> None:
        self._client = client
        self._api_key = api_key
        self._model_name = model_name
        self._temperature = temperature
        self._max_tokens = max_tokens

    def noul(self, context: str, statement: str, *, timeout_seconds: float) -> NoulResult:
        schema = {
            "type": "object",
            "properties": {"value": {"type": "number", "minimum": 0.0, "maximum": 1.0}},
            "required": ["value"],
        }
        data = _call_gemini_json(
            client=self._client,
            api_key=self._api_key,
            model_name=self._model_name,
            system_prompt="Return ONLY JSON {'value': float in [0,1]} estimating whether the statement is true.",
            user_prompt=f"Statement: {statement}\nContext:\n{context}",
            json_schema=schema,
            temperature=0.0,
            max_tokens=128,
            timeout_seconds=timeout_seconds,
            fast=True,
        )
        return NoulResult(value=float(data["value"]))

    def choice(
        self,
        context: str,
        options: Sequence[str],
        instruction: str,
        *,
        timeout_seconds: float,
    ) -> ChoiceResult:
        cleaned = [opt.strip() for opt in options if opt.strip()]
        if not cleaned:
            raise ValueError("options must contain at least one non-empty option.")
        schema = {
            "type": "object",
            "properties": {
                "choice": {"type": "string", "enum": cleaned},
                "probabilities": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "label": {"type": "string", "enum": cleaned},
                            "probability": {"type": "number", "minimum": 0.0, "maximum": 1.0},
                        },
                        "required": ["label", "probability"],
                    },
                },
            },
            "required": ["choice", "probabilities"],
        }
        data = _call_gemini_json(
            client=self._client,
            api_key=self._api_key,
            model_name=self._model_name,
            system_prompt="Classify strictly into one of the provided options and return normalized probabilities.",
            user_prompt=f"Instruction: {instruction}\nOptions: {cleaned}\nContext:\n{context}",
            json_schema=schema,
            temperature=0.0,
            max_tokens=256,
            timeout_seconds=timeout_seconds,
            fast=True,
        )
        probs = normalize_probabilities(data["probabilities"])
        chosen = str(data["choice"]).strip()
        return ChoiceResult(choice=chosen, probabilities=probs, confidence=probs.get(chosen, 0.5))

    def score(
        self,
        context: str,
        rubric: str,
        *,
        scale_min: int = 1,
        scale_max: int = 5,
        timeout_seconds: float,
    ) -> ScoreResult:
        if scale_min > scale_max:
            raise ValueError("scale_min must be <= scale_max.")
        labels = [str(v) for v in range(scale_min, scale_max + 1)]
        schema = {
            "type": "object",
            "properties": {
                "score": {"type": "integer", "minimum": scale_min, "maximum": scale_max},
                "probabilities": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "label": {"type": "string", "enum": labels},
                            "probability": {"type": "number", "minimum": 0.0, "maximum": 1.0},
                        },
                        "required": ["label", "probability"],
                    },
                },
            },
            "required": ["score", "probabilities"],
        }
        data = _call_gemini_json(
            client=self._client,
            api_key=self._api_key,
            model_name=self._model_name,
            system_prompt="Score the context strictly against the rubric and return JSON.",
            user_prompt=f"Rubric: {rubric}\nScale: {scale_min}..{scale_max}\nContext:\n{context}",
            json_schema=schema,
            temperature=0.0,
            max_tokens=256,
            timeout_seconds=timeout_seconds,
            fast=True,
        )
        probs = normalize_probabilities(data["probabilities"])
        chosen = int(data["score"])
        return ScoreResult(score=chosen, probabilities=probs, confidence=probs.get(str(chosen), 0.5))

    def generate_fast_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        *,
        schema_name: str,
        timeout_seconds: float,
    ) -> dict[str, Any]:
        _ = schema_name
        return _call_gemini_json(
            client=self._client,
            api_key=self._api_key,
            model_name=self._model_name,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_schema=json_schema,
            temperature=self._temperature,
            max_tokens=self._max_tokens,
            timeout_seconds=timeout_seconds,
            fast=True,
        )


class GeminiSlowAdapter:
    """System 2 Gemini adapter implementing SlowReasonerPort."""

    def __init__(
        self,
        *,
        client: httpx.Client,
        api_key: str,
        model_name: str,
        temperature: float = 0.1,
        max_tokens: int = 1200,
    ) -> None:
        self._client = client
        self._api_key = api_key
        self._model_name = model_name
        self._temperature = temperature
        self._max_tokens = max_tokens

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        *,
        schema_name: str,
        timeout_seconds: float,
    ) -> dict[str, Any]:
        _ = schema_name
        return _call_gemini_json(
            client=self._client,
            api_key=self._api_key,
            model_name=self._model_name,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_schema=json_schema,
            temperature=self._temperature,
            max_tokens=self._max_tokens,
            timeout_seconds=timeout_seconds,
            fast=False,
        )
