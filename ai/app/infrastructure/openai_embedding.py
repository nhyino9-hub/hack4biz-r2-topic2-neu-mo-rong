"""OpenAI-compatible REST embedding adapter implementing EmbeddingPort (supports OpenAI & OpenRouter)."""

from __future__ import annotations

import math
from collections.abc import Sequence

import httpx

from app.application.errors import ProviderCallError


class OpenAiEmbeddingAdapter:
    """Calls OpenAI-compatible `/embeddings` endpoint with bounded timeout and zero retries."""

    def __init__(
        self,
        *,
        client: httpx.Client,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        model_name: str = "text-embedding-3-small",
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self._client = client
        self._api_key = api_key.strip()
        self._base_url = base_url.rstrip("/")
        self._model_name = model_name.strip() or "text-embedding-3-small"
        self._extra_headers = dict(extra_headers or {})

    def embed(
        self,
        texts: Sequence[str],
        *,
        timeout_seconds: float = 5.0,
    ) -> list[list[float]]:
        items = [str(t) for t in texts]
        if not items:
            return []
        if not self._api_key:
            raise ProviderCallError(
                "Missing embedding API key.",
                provider="openai_embedding",
                reason="missing_key",
            )

        url = f"{self._base_url}/embeddings"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            **self._extra_headers,
        }
        body = {
            "model": self._model_name,
            "input": items,
        }
        try:
            response = self._client.post(
                url,
                headers=headers,
                json=body,
                timeout=max(0.05, float(timeout_seconds)),
            )
        except httpx.TimeoutException as exc:
            raise ProviderCallError(
                "Embedding request timed out.",
                provider="openai_embedding",
                reason="timeout",
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderCallError(
                "Embedding HTTP transport error.",
                provider="openai_embedding",
                reason="network_error",
            ) from exc

        if response.status_code >= 400:
            raise ProviderCallError(
                f"Embedding endpoint returned HTTP {response.status_code}.",
                provider="openai_embedding",
                reason="http_error",
                status_code=response.status_code,
            )

        try:
            payload = response.json()
            if not isinstance(payload, dict):
                raise TypeError("Embedding response root must be a JSON object.")
            data = payload["data"]
            if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
                raise TypeError("Embedding response 'data' must be a list of objects.")
            ordered = sorted(data, key=lambda item: int(item.get("index", 0)))
            vectors = [[float(x) for x in item["embedding"]] for item in ordered]
            if any(not vec or any(not math.isfinite(val) for val in vec) for vec in vectors):
                raise ValueError("Embedding vector contains non-finite values.")
        except (ValueError, KeyError, TypeError) as exc:
            raise ProviderCallError(
                "Embedding endpoint returned invalid JSON payload.",
                provider="openai_embedding",
                reason="invalid_json",
            ) from exc

        if len(vectors) != len(items):
            raise ProviderCallError(
                "Embedding count mismatch.",
                provider="openai_embedding",
                reason="invalid_json",
            )
        return vectors
