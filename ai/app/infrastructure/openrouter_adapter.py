"""OpenRouter REST adapters (strict json_schema, shared httpx.Client, retries=0)."""

from __future__ import annotations

import json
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


def _parse_and_validate_json_response(
    response: httpx.Response,
    *,
    json_schema: dict[str, Any],
) -> dict[str, Any]:
    try:
        payload = response.json()
        content = payload["choices"][0]["message"]["content"]
        parsed = json.loads(content)
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise ProviderCallError(
            "OpenRouter returned invalid JSON structure.",
            provider="openrouter",
            reason="invalid_json",
        ) from exc
    if not isinstance(parsed, dict):
        raise ProviderCallError(
            "OpenRouter JSON root must be an object.",
            provider="openrouter",
            reason="invalid_json",
        )
    required_keys = json_schema.get("required") or ()
    missing = [key for key in required_keys if key not in parsed]
    if missing:
        raise ProviderCallError(
            f"OpenRouter JSON missing required key(s): {', '.join(missing)}.",
            provider="openrouter",
            reason="invalid_json",
        )
    return parsed


def _call_openrouter_json(
    *,
    client: httpx.Client,
    base_url: str,
    api_key: str,
    model_name: str,
    app_name: str,
    site_url: str,
    system_prompt: str,
    user_prompt: str,
    json_schema: dict[str, Any],
    schema_name: str,
    temperature: float,
    max_tokens: int,
    timeout_seconds: float,
) -> dict[str, Any]:
    if not api_key:
        raise ProviderCallError("Missing OpenRouter API key.", provider="openrouter", reason="missing_key")
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-Title": app_name,
    }
    if site_url:
        headers["HTTP-Referer"] = site_url

    def _post(body: dict[str, Any]) -> httpx.Response:
        try:
            return client.post(url, headers=headers, json=body, timeout=timeout_seconds)
        except httpx.TimeoutException as exc:
            raise ProviderCallError(
                "OpenRouter request timed out.", provider="openrouter", reason="timeout"
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderCallError(
                "OpenRouter HTTP transport error.", provider="openrouter", reason="network_error"
            ) from exc

    strict_body = {
        "model": model_name,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": schema_name,
                "strict": True,
                "schema": json_schema,
            },
        },
    }
    response = _post(strict_body)

    if response.status_code == 400:
        fallback_system = (
            f"{system_prompt}\n"
            "Return ONLY a single valid JSON object conforming to this JSON schema: "
            f"{json.dumps(json_schema, ensure_ascii=False)}"
        )
        fallback_body = {
            "model": model_name,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": fallback_system},
                {"role": "user", "content": user_prompt},
            ],
            "response_format": {"type": "json_object"},
        }
        response = _post(fallback_body)

    if response.status_code >= 400:
        raise ProviderCallError(
            f"OpenRouter returned HTTP {response.status_code}.",
            provider="openrouter",
            reason="http_error",
            status_code=response.status_code,
        )

    return _parse_and_validate_json_response(response, json_schema=json_schema)


class OpenRouterFastAdapter:
    """System 1 OpenRouter adapter implementing FastDecisionPort."""

    def __init__(
        self,
        *,
        client: httpx.Client,
        base_url: str,
        api_key: str,
        model_name: str,
        app_name: str = "DOSANA AI Advisory Service",
        site_url: str = "",
        temperature: float = 0.1,
        max_tokens: int = 800,
    ) -> None:
        self._client = client
        self._base_url = base_url
        self._api_key = api_key
        self._model_name = model_name
        self._app_name = app_name
        self._site_url = site_url
        self._temperature = temperature
        self._max_tokens = max_tokens

    def noul(self, context: str, statement: str, *, timeout_seconds: float) -> NoulResult:
        schema = {
            "type": "object",
            "additionalProperties": False,
            "properties": {"value": {"type": "number"}},
            "required": ["value"],
        }
        data = _call_openrouter_json(
            client=self._client,
            base_url=self._base_url,
            api_key=self._api_key,
            model_name=self._model_name,
            app_name=self._app_name,
            site_url=self._site_url,
            system_prompt="Return ONLY JSON {'value': float in [0,1]} estimating whether the statement is true.",
            user_prompt=f"Statement: {statement}\nContext:\n{context}",
            json_schema=schema,
            schema_name="noul_result",
            temperature=0.0,
            max_tokens=128,
            timeout_seconds=timeout_seconds,
        )
        raw_val = data.get("value")
        if isinstance(raw_val, bool):
            raise ProviderCallError(
                "OpenRouter noul returned boolean instead of numeric probability.",
                provider="openrouter",
                reason="invalid_json",
            )
        try:
            return NoulResult(value=float(raw_val))
        except (ValueError, TypeError) as exc:
            raise ProviderCallError(
                "OpenRouter noul returned invalid probability value.",
                provider="openrouter",
                reason="invalid_json",
            ) from exc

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
            "additionalProperties": False,
            "properties": {
                "choice": {"type": "string", "enum": cleaned},
                "probabilities": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "label": {"type": "string", "enum": cleaned},
                            "probability": {"type": "number"},
                        },
                        "required": ["label", "probability"],
                    },
                },
            },
            "required": ["choice", "probabilities"],
        }
        data = _call_openrouter_json(
            client=self._client,
            base_url=self._base_url,
            api_key=self._api_key,
            model_name=self._model_name,
            app_name=self._app_name,
            site_url=self._site_url,
            system_prompt="Classify strictly into one of the provided options and return probabilities.",
            user_prompt=f"Instruction: {instruction}\nOptions: {cleaned}\nContext:\n{context}",
            json_schema=schema,
            schema_name="choice_result",
            temperature=0.0,
            max_tokens=256,
            timeout_seconds=timeout_seconds,
        )
        try:
            probs = normalize_probabilities(data["probabilities"])
            raw_choice = data["choice"]
            if not isinstance(raw_choice, str):
                raise TypeError("choice must be string")
            chosen = raw_choice.strip()
            if chosen not in cleaned:
                raise ValueError(f"choice {chosen!r} is not in allowed options")
            return ChoiceResult(
                choice=chosen,
                probabilities=probs,
                confidence=probs.get(chosen, 0.5),
            )
        except (KeyError, ValueError, TypeError) as exc:
            raise ProviderCallError(
                "OpenRouter choice returned malformed fallback payload.",
                provider="openrouter",
                reason="invalid_json",
            ) from exc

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
            "additionalProperties": False,
            "properties": {
                "score": {"type": "integer"},
                "probabilities": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "label": {"type": "string", "enum": labels},
                            "probability": {"type": "number"},
                        },
                        "required": ["label", "probability"],
                    },
                },
            },
            "required": ["score", "probabilities"],
        }
        data = _call_openrouter_json(
            client=self._client,
            base_url=self._base_url,
            api_key=self._api_key,
            model_name=self._model_name,
            app_name=self._app_name,
            site_url=self._site_url,
            system_prompt="Score the context strictly against the rubric.",
            user_prompt=f"Rubric: {rubric}\nScale: {scale_min}..{scale_max}\nContext:\n{context}",
            json_schema=schema,
            schema_name="score_result",
            temperature=0.0,
            max_tokens=256,
            timeout_seconds=timeout_seconds,
        )
        try:
            probs = normalize_probabilities(data["probabilities"])
            raw_score = data["score"]
            if isinstance(raw_score, bool):
                raise TypeError("score must not be bool")
            chosen = int(raw_score)
            if chosen < scale_min or chosen > scale_max:
                raise ValueError("score out of scale bounds")
            return ScoreResult(
                score=chosen,
                probabilities=probs,
                confidence=probs.get(str(chosen), 0.5),
            )
        except (KeyError, ValueError, TypeError) as exc:
            raise ProviderCallError(
                "OpenRouter score returned malformed fallback payload.",
                provider="openrouter",
                reason="invalid_json",
            ) from exc

    def generate_fast_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        *,
        schema_name: str,
        timeout_seconds: float,
    ) -> dict[str, Any]:
        return _call_openrouter_json(
            client=self._client,
            base_url=self._base_url,
            api_key=self._api_key,
            model_name=self._model_name,
            app_name=self._app_name,
            site_url=self._site_url,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_schema=json_schema,
            schema_name=schema_name,
            temperature=self._temperature,
            max_tokens=self._max_tokens,
            timeout_seconds=timeout_seconds,
        )


class OpenRouterSlowAdapter:
    """System 2 OpenRouter adapter implementing SlowReasonerPort."""

    def __init__(
        self,
        *,
        client: httpx.Client,
        base_url: str,
        api_key: str,
        model_name: str,
        app_name: str = "DOSANA AI Advisory Service",
        site_url: str = "",
        temperature: float = 0.1,
        max_tokens: int = 1200,
    ) -> None:
        self._client = client
        self._base_url = base_url
        self._api_key = api_key
        self._model_name = model_name
        self._app_name = app_name
        self._site_url = site_url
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
        return _call_openrouter_json(
            client=self._client,
            base_url=self._base_url,
            api_key=self._api_key,
            model_name=self._model_name,
            app_name=self._app_name,
            site_url=self._site_url,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_schema=json_schema,
            schema_name=schema_name,
            temperature=self._temperature,
            max_tokens=self._max_tokens,
            timeout_seconds=timeout_seconds,
        )
