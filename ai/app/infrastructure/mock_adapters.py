"""Deterministic offline mock adapters for System 1 (Fast) and System 2 (Slow) ports (AD-5, AD-9)."""

from __future__ import annotations

import copy
import math
from collections.abc import Mapping, Sequence
from typing import Any

from app.application.errors import ProviderCallError
from app.domain.models import (
    ChoiceResult,
    NoulResult,
    ScoreResult,
    normalize_probabilities,
)


def _ensure_positive_timeout(timeout_seconds: float) -> None:
    if (
        isinstance(timeout_seconds, bool)
        or not isinstance(timeout_seconds, (int, float))
        or not math.isfinite(timeout_seconds)
        or timeout_seconds <= 0
    ):
        raise ProviderCallError(
            f"Mock adapter received invalid timeout_seconds={timeout_seconds!r}.",
            provider="mock",
            reason="timeout",
        )


def _synthesize_value(field_name: str, prop_schema: Mapping[str, Any], tag: str) -> Any:
    if "enum" in prop_schema and prop_schema["enum"]:
        return prop_schema["enum"][0]

    schema_type = prop_schema.get("type")
    if isinstance(schema_type, list):
        non_null = [t for t in schema_type if t != "null"]
        schema_type = non_null[0] if non_null else "null"

    if schema_type == "string":
        if field_name == "what_happened":
            return f"[{tag}] Tóm tắt đối soát đơn hàng từ dữ liệu đầu vào."
        if field_name == "why":
            return f"[{tag}] Nguyên nhân xác định dựa trên mã lỗi và chứng từ đính kèm."
        if field_name == "next_step":
            return f"[{tag}] Kiểm tra chứng từ và trình phê duyệt theo đúng cấp duyệt."
        if field_name == "confidence":
            return "high"
        if field_name == "draft_type":
            return "claim"
        if field_name == "content":
            return f"[{tag}] Tiêu đề: Bản nháp xử lý đối soát (cần con người kiểm tra và phê duyệt)."
        return f"[{tag}] {field_name}"
    if schema_type == "integer":
        return int(prop_schema.get("minimum", 0))
    if schema_type == "number":
        return float(prop_schema.get("minimum", 0.0))
    if schema_type == "boolean":
        return False
    if schema_type == "array":
        return []
    if schema_type == "object":
        nested_props = prop_schema.get("properties")
        if isinstance(nested_props, Mapping):
            return {
                k: _synthesize_value(str(k), v, tag)
                for k, v in nested_props.items()
                if isinstance(v, Mapping)
            }
        return {}
    return None


def _synthesize_from_schema(
    json_schema: Mapping[str, Any], *, schema_name: str, tag: str
) -> dict[str, Any]:
    properties = json_schema.get("properties")
    if isinstance(properties, Mapping) and properties:
        return {
            str(field_name): _synthesize_value(str(field_name), prop_schema, tag)
            for field_name, prop_schema in properties.items()
            if isinstance(prop_schema, Mapping)
        }
    return {"schema_name": schema_name, "mock": True}


class MockFastDecisionAdapter:
    """Deterministic System 1 adapter implementing FastDecisionPort without network calls."""

    def __init__(
        self,
        *,
        default_noul_value: float = 0.05,
        default_choice_confidence: float = 0.85,
        default_score: int = 4,
        default_fast_json: dict[str, Any] | None = None,
    ) -> None:
        if not (0.0 <= default_noul_value <= 1.0):
            raise ValueError("default_noul_value must be within [0.0, 1.0].")
        if not (0.0 < default_choice_confidence <= 1.0):
            raise ValueError("default_choice_confidence must be within (0.0, 1.0].")
        self._default_noul_value = float(default_noul_value)
        self._default_choice_confidence = float(default_choice_confidence)
        self._default_score = int(default_score)
        self._default_fast_json = default_fast_json

    def noul(
        self,
        context: str,
        statement: str,
        *,
        timeout_seconds: float,
    ) -> NoulResult:
        _ensure_positive_timeout(timeout_seconds)
        _ = (context, statement)
        return NoulResult(value=self._default_noul_value)

    def choice(
        self,
        context: str,
        options: Sequence[str],
        instruction: str,
        *,
        timeout_seconds: float,
    ) -> ChoiceResult:
        _ensure_positive_timeout(timeout_seconds)
        _ = (context, instruction)
        cleaned_options = [opt.strip() for opt in options if opt.strip()]
        if not cleaned_options:
            raise ValueError("options must contain at least one non-empty option.")

        selected = cleaned_options[0]
        if len(cleaned_options) == 1:
            probs = {selected: 1.0}
        else:
            primary = self._default_choice_confidence
            remainder = max(1.0 - primary, 0.0) / (len(cleaned_options) - 1)
            raw_weights = [
                {"label": opt, "probability": primary if idx == 0 else remainder}
                for idx, opt in enumerate(cleaned_options)
            ]
            probs = normalize_probabilities(raw_weights)
        return ChoiceResult(
            choice=selected,
            probabilities=probs,
            confidence=probs[selected],
        )

    def score(
        self,
        context: str,
        rubric: str,
        *,
        scale_min: int = 1,
        scale_max: int = 5,
        timeout_seconds: float,
    ) -> ScoreResult:
        _ensure_positive_timeout(timeout_seconds)
        _ = (context, rubric)
        if scale_min > scale_max:
            raise ValueError("scale_min must be <= scale_max.")

        chosen = min(max(self._default_score, scale_min), scale_max)
        labels = [str(v) for v in range(scale_min, scale_max + 1)]
        chosen_label = str(chosen)
        if len(labels) == 1:
            probs = {chosen_label: 1.0}
        else:
            primary = self._default_choice_confidence
            remainder = max(1.0 - primary, 0.0) / (len(labels) - 1)
            raw_weights = [
                {
                    "label": label,
                    "probability": primary if label == chosen_label else remainder,
                }
                for label in labels
            ]
            probs = normalize_probabilities(raw_weights)
        return ScoreResult(
            score=chosen,
            probabilities=probs,
            confidence=probs[chosen_label],
        )

    def generate_fast_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        *,
        schema_name: str,
        timeout_seconds: float,
    ) -> dict[str, Any]:
        _ensure_positive_timeout(timeout_seconds)
        _ = (system_prompt, user_prompt)
        if self._default_fast_json is not None:
            return copy.deepcopy(self._default_fast_json)
        return _synthesize_from_schema(
            json_schema, schema_name=schema_name, tag="Mock Fast"
        )


class MockSlowReasonerAdapter:
    """Deterministic System 2 adapter implementing SlowReasonerPort without network calls."""

    def __init__(self, *, default_response: dict[str, Any] | None = None) -> None:
        self._default_response = default_response

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        *,
        schema_name: str,
        timeout_seconds: float,
    ) -> dict[str, Any]:
        _ensure_positive_timeout(timeout_seconds)
        _ = (system_prompt, user_prompt)
        if self._default_response is not None:
            return copy.deepcopy(self._default_response)
        return _synthesize_from_schema(
            json_schema, schema_name=schema_name, tag="Mock Slow"
        )
