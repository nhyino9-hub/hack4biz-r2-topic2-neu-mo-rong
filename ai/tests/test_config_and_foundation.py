"""Unit tests for Story 1.1 foundation: AiConfig, Domain primitives, Ports, Errors, Mocks, and AST rules."""

from __future__ import annotations

import inspect
import math
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from app.application import errors as app_errors
from app.application import ports as app_ports
from app.config import (
    DEFAULT_GEMINI_FAST_MODEL,
    DEFAULT_GEMINI_SLOW_MODEL,
    DEFAULT_OPENROUTER_FAST_MODEL,
    DEFAULT_OPENROUTER_SLOW_MODEL,
    AiConfig,
    _candidate_env_files,
)
from app.domain.models import (
    ChoiceResult,
    EvidenceItem,
    HypothesisItem,
    KnowledgeChunk,
    NoulResult,
    OrderContext,
    OrderFees,
    ScoreResult,
    check_draft_allowed,
    confidence_to_level,
    normalize_probabilities,
)
from app.infrastructure.mock_adapters import (
    MockFastDecisionAdapter,
    MockSlowReasonerAdapter,
)
from app.infrastructure.mock_llm import MockLlmAdapter
try:
    from test_ai_architecture import assert_layer_import_boundaries
except ImportError:
    from tests.test_ai_architecture import assert_layer_import_boundaries


class AiConfigTests(unittest.TestCase):
    def test_os_env_takes_precedence_over_dotenv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text(
                "\n".join(
                    [
                        "# comment line",
                        "AI_PROVIDER=gemini",
                        'GEMINI_API_KEY="from-dotenv"',
                        "export AI_TIMEOUT_SECONDS=12 # inline comment",
                        "AI_INTERNAL_KEY='internal-from-dotenv'",
                    ]
                ),
                encoding="utf-8",
            )
            cfg = AiConfig.from_env(
                env_file=env_path,
                environ={"AI_PROVIDER": "openrouter", "OPENROUTER_API_KEY": "from-os"},
            )
            self.assertEqual(cfg.provider, "openrouter")
            self.assertEqual(cfg.resolve_api_key(), "from-os")
            self.assertEqual(cfg.gemini_api_key, "from-dotenv")
            self.assertEqual(cfg.internal_api_key, "internal-from-dotenv")
            self.assertEqual(cfg.timeout_seconds, 12)

    def test_dotenv_empty_assignment_and_quoted_trailing_comments(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text(
                "\n".join(
                    [
                        "AI_INTERNAL_KEY= # empty with comment",
                        'AI_PROVIDER="gemini" # dev comment',
                        'OPENROUTER_APP_NAME="DOSANA #1" # trailing comment',
                        "OPENROUTER_SITE_URL='https://site.local' # single-quoted",
                    ]
                ),
                encoding="utf-8",
            )
            cfg = AiConfig.from_env(env_file=env_path, environ={})
            self.assertEqual(cfg.internal_api_key, "")
            self.assertEqual(cfg.provider, "gemini")
            self.assertEqual(cfg.openrouter_app_name, "DOSANA #1")
            self.assertEqual(cfg.openrouter_site_url, "https://site.local")

    def test_isolation_and_missing_env_file_defaults(self) -> None:
        cfg_none = AiConfig.from_env(env_file=None, environ={})
        self.assertEqual(cfg_none.provider, "mock")
        self.assertEqual(cfg_none.timeout_seconds, 25)
        self.assertEqual(cfg_none.internal_api_key, "")
        self.assertEqual(cfg_none.temperature, 0.1)
        self.assertEqual(cfg_none.max_tokens, 1200)
        self.assertEqual(cfg_none.resolve_api_key(), "")

        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does-not-exist.env"
            cfg_missing = AiConfig.from_env(env_file=missing, environ={})
            self.assertEqual(cfg_missing, cfg_none)

    def test_invalid_provider_fails_fast(self) -> None:
        with self.assertRaises(ValueError):
            AiConfig.from_env(env_file=None, environ={"AI_PROVIDER": "anthropic"})
        with self.assertRaises(ValueError):
            AiConfig(provider="anthropic")

    def test_gemini_defaults_and_legacy_key_fallback(self) -> None:
        cfg = AiConfig.from_env(
            env_file=None,
            environ={"AI_PROVIDER": "  GeMiNi  ", "AI_API_KEY": "k"},
        )
        self.assertEqual(cfg.provider, "gemini")
        self.assertEqual(cfg.fast_model, DEFAULT_GEMINI_FAST_MODEL)
        self.assertEqual(cfg.slow_model, DEFAULT_GEMINI_SLOW_MODEL)
        self.assertEqual(cfg.model, DEFAULT_GEMINI_SLOW_MODEL)
        self.assertEqual(cfg.resolve_api_key(), "k")

        cfg_specific = AiConfig.from_env(
            env_file=None,
            environ={
                "AI_PROVIDER": "gemini",
                "GEMINI_API_KEY": "gk",
                "AI_API_KEY": "legacy",
                "AI_MODEL": "gemini-2.5-flash",
            },
        )
        self.assertEqual(cfg_specific.resolve_api_key(), "gk")
        self.assertEqual(cfg_specific.slow_model, "gemini-2.5-flash")
        self.assertEqual(cfg_specific.model, "gemini-2.5-flash")

    def test_openrouter_defaults_and_slug_normalization(self) -> None:
        cfg_defaults = AiConfig.from_env(
            env_file=None,
            environ={"AI_PROVIDER": "openrouter", "OPENROUTER_API_KEY": "or-key"},
        )
        self.assertEqual(cfg_defaults.fast_model, DEFAULT_OPENROUTER_FAST_MODEL)
        self.assertEqual(cfg_defaults.slow_model, DEFAULT_OPENROUTER_SLOW_MODEL)
        self.assertEqual(cfg_defaults.model, DEFAULT_OPENROUTER_SLOW_MODEL)
        self.assertEqual(cfg_defaults.resolve_api_key(), "or-key")

        cfg_prefixed = AiConfig.from_env(
            env_file=None,
            environ={
                "AI_PROVIDER": "openrouter",
                "AI_MODEL": "gemini-2.5-flash",
                "AI_FAST_MODEL": "gemini-2.5-flash-lite",
            },
        )
        self.assertEqual(cfg_prefixed.slow_model, "google/gemini-2.5-flash")
        self.assertEqual(cfg_prefixed.model, "google/gemini-2.5-flash")
        self.assertEqual(cfg_prefixed.fast_model, "google/gemini-2.5-flash-lite")

        cfg_vendor_kept = AiConfig.from_env(
            env_file=None,
            environ={
                "AI_PROVIDER": "openrouter",
                "AI_MODEL": "openai/gpt-4o-mini",
            },
        )
        self.assertEqual(cfg_vendor_kept.slow_model, "openai/gpt-4o-mini")
        self.assertEqual(cfg_vendor_kept.model, "openai/gpt-4o-mini")

        # Non-gemini bare slug must fail fast with ValueError on openrouter
        with self.assertRaises(ValueError):
            AiConfig.from_env(
                env_file=None,
                environ={
                    "AI_PROVIDER": "openrouter",
                    "AI_SLOW_MODEL": "gpt-4.1",
                },
            )
        with self.assertRaises(ValueError):
            AiConfig.from_env(
                env_file=None,
                environ={
                    "AI_PROVIDER": "openrouter",
                    "AI_FAST_MODEL": "claude-3-haiku",
                },
            )

    def test_openrouter_http_400_falls_back_to_json_object_and_validates_required_keys(self) -> None:
        import json as _json
        import httpx
        from app.infrastructure.openrouter_adapter import OpenRouterSlowAdapter

        seen_response_formats: list[dict] = []

        def _handler_ok(request: httpx.Request) -> httpx.Response:
            body = _json.loads(request.content.decode("utf-8"))
            seen_response_formats.append(body["response_format"])
            if body["response_format"].get("type") == "json_schema":
                return httpx.Response(400, json={"error": "json_schema unsupported"})
            return httpx.Response(
                200,
                json={
                    "choices": [
                        {"message": {"content": _json.dumps({"what_happened": "OK", "why": "Checked"})}}
                    ]
                },
            )

        schema = {
            "type": "object",
            "properties": {"what_happened": {"type": "string"}, "why": {"type": "string"}},
            "required": ["what_happened", "why"],
        }
        with httpx.Client(transport=httpx.MockTransport(_handler_ok)) as client:
            adapter = OpenRouterSlowAdapter(
                client=client,
                base_url="https://openrouter.example/api/v1",
                api_key="test-key",
                model_name="openai/gpt-4.1",
            )
            result = adapter.generate_json(
                "sys", "usr", schema, schema_name="explain", timeout_seconds=5.0
            )
            self.assertEqual(result, {"what_happened": "OK", "why": "Checked"})
            self.assertEqual([rf["type"] for rf in seen_response_formats], ["json_schema", "json_object"])

        # Fallback returns JSON missing a required key -> ProviderCallError
        def _handler_missing_key(request: httpx.Request) -> httpx.Response:
            body = _json.loads(request.content.decode("utf-8"))
            if body["response_format"].get("type") == "json_schema":
                return httpx.Response(400, json={"error": "json_schema unsupported"})
            return httpx.Response(
                200,
                json={"choices": [{"message": {"content": _json.dumps({"what_happened": "only one key"})}}]},
            )

        with httpx.Client(transport=httpx.MockTransport(_handler_missing_key)) as client:
            adapter = OpenRouterSlowAdapter(
                client=client,
                base_url="https://openrouter.example/api/v1",
                api_key="test-key",
                model_name="openai/gpt-4.1",
            )
            with self.assertRaises(app_errors.ProviderCallError) as ctx:
                adapter.generate_json(
                    "sys", "usr", schema, schema_name="explain", timeout_seconds=5.0
                )
            self.assertEqual(ctx.exception.reason, "invalid_json")

    def test_openrouter_fast_adapter_malformed_fallback_raises_provider_call_error(self) -> None:
        import json as _json
        import httpx
        from app.infrastructure.openrouter_adapter import OpenRouterFastAdapter

        cases = [
            ("noul_out_of_range", {"value": 9.5}),
            ("noul_bool", {"value": True}),
            ("choice_invalid_option", {"choice": "UNKNOWN", "probabilities": [{"label": "A", "probability": 1.0}]}),
            ("choice_bad_probs", {"choice": "A", "probabilities": []}),
            ("score_non_int", {"score": "high", "probabilities": [{"label": "1", "probability": 1.0}]}),
            ("score_bool", {"score": True, "probabilities": [{"label": "1", "probability": 1.0}]}),
        ]
        for label, payload in cases:
            with self.subTest(case=label):
                def _handler(request: httpx.Request, body_obj: dict = payload) -> httpx.Response:
                    req_body = _json.loads(request.content.decode("utf-8"))
                    if req_body["response_format"].get("type") == "json_schema":
                        return httpx.Response(400, json={"error": "json_schema unsupported"})
                    return httpx.Response(
                        200,
                        json={"choices": [{"message": {"content": _json.dumps(body_obj)}}]},
                    )

                with httpx.Client(transport=httpx.MockTransport(_handler)) as client:
                    fast = OpenRouterFastAdapter(
                        client=client,
                        base_url="https://openrouter.example/api/v1",
                        api_key="test-key",
                        model_name="openai/gpt-4.1",
                    )
                    with self.assertRaises(app_errors.ProviderCallError) as ctx:
                        if label.startswith("noul"):
                            fast.noul("ctx", "stmt", timeout_seconds=5.0)
                        elif label.startswith("choice"):
                            fast.choice("ctx", ["A", "B"], "pick", timeout_seconds=5.0)
                        else:
                            fast.score("ctx", "rubric", scale_min=1, scale_max=5, timeout_seconds=5.0)
                    self.assertEqual(ctx.exception.reason, "invalid_json")

        # Fallback returns non-JSON text -> ProviderCallError
        def _handler_bad_json(request: httpx.Request) -> httpx.Response:
            body = _json.loads(request.content.decode("utf-8"))
            if body["response_format"].get("type") == "json_schema":
                return httpx.Response(400, json={"error": "json_schema unsupported"})
            return httpx.Response(
                200,
                json={"choices": [{"message": {"content": "not valid json"}}]},
            )

        with httpx.Client(transport=httpx.MockTransport(_handler_bad_json)) as client:
            adapter = OpenRouterSlowAdapter(
                client=client,
                base_url="https://openrouter.example/api/v1",
                api_key="test-key",
                model_name="openai/gpt-4.1",
            )
            with self.assertRaises(app_errors.ProviderCallError) as ctx:
                adapter.generate_json(
                    "sys", "usr", schema, schema_name="explain", timeout_seconds=5.0
                )
            self.assertEqual(ctx.exception.reason, "invalid_json")

    def test_openrouter_fast_adapter_malformed_fallback_raises_provider_call_error(self) -> None:
        import json as _json
        import httpx
        from app.infrastructure.openrouter_adapter import OpenRouterFastAdapter

        cases = [
            ("noul_out_of_range", {"value": 9.5}),
            ("noul_bool", {"value": True}),
            ("choice_invalid_option", {"choice": "UNKNOWN", "probabilities": [{"label": "A", "probability": 1.0}]}),
            ("choice_bad_probs", {"choice": "A", "probabilities": []}),
            ("score_non_int", {"score": "high", "probabilities": [{"label": "1", "probability": 1.0}]}),
            ("score_bool", {"score": True, "probabilities": [{"label": "1", "probability": 1.0}]}),
        ]
        for label, payload in cases:
            with self.subTest(case=label):
                def _handler(request: httpx.Request, body_obj: dict = payload) -> httpx.Response:
                    req_body = _json.loads(request.content.decode("utf-8"))
                    if req_body["response_format"].get("type") == "json_schema":
                        return httpx.Response(400, json={"error": "json_schema unsupported"})
                    return httpx.Response(
                        200,
                        json={"choices": [{"message": {"content": _json.dumps(body_obj)}}]},
                    )

                with httpx.Client(transport=httpx.MockTransport(_handler)) as client:
                    fast = OpenRouterFastAdapter(
                        client=client,
                        base_url="https://openrouter.example/api/v1",
                        api_key="test-key",
                        model_name="openai/gpt-4.1",
                    )
                    with self.assertRaises(app_errors.ProviderCallError) as ctx:
                        if label.startswith("noul"):
                            fast.noul("ctx", "stmt", timeout_seconds=5.0)
                        elif label.startswith("choice"):
                            fast.choice("ctx", ["A", "B"], "pick", timeout_seconds=5.0)
                        else:
                            fast.score("ctx", "rubric", scale_min=1, scale_max=5, timeout_seconds=5.0)
                    self.assertEqual(ctx.exception.reason, "invalid_json")

    def test_timeout_bounds_clamping(self) -> None:
        cases = {
            "0": 1,
            "-5": 1,
            "1": 1,
            "15": 15,
            "25": 25,
            "99": 25,
            "abc": 25,
            "": 25,
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                cfg = AiConfig.from_env(
                    env_file=None,
                    environ={"AI_TIMEOUT_SECONDS": raw},
                )
                self.assertEqual(cfg.timeout_seconds, expected)

    def test_repr_hides_secrets_and_legacy_4_arg_init_still_works(self) -> None:
        cfg = AiConfig.from_env(
            env_file=None,
            environ={
                "AI_PROVIDER": "gemini",
                "GEMINI_API_KEY": "super-secret-gemini",
                "AI_INTERNAL_KEY": "super-secret-internal",
            },
        )
        rendered = repr(cfg)
        self.assertNotIn("super-secret-gemini", rendered)
        self.assertNotIn("super-secret-internal", rendered)

        legacy = AiConfig("mock", "gemini-2.5-flash", "legacy-key", 15)
        self.assertEqual(legacy.provider, "mock")
        self.assertEqual(legacy.model, "gemini-2.5-flash")
        self.assertEqual(legacy.api_key, "legacy-key")
        self.assertEqual(legacy.timeout_seconds, 15)

    def test_dotenv_search_order_and_slow_model_precedence(self) -> None:
        candidates = _candidate_env_files()
        expected_repo_env = Path(__file__).resolve().parents[2] / ".env"
        self.assertGreaterEqual(len(candidates), 1)
        self.assertEqual(candidates[0], expected_repo_env)
        self.assertEqual(len(candidates), len(set(candidates)))

        cfg = AiConfig.from_env(
            env_file=None,
            environ={
                "AI_PROVIDER": "openrouter",
                "AI_SLOW_MODEL": "anthropic/claude-3.5-sonnet",
                "AI_MODEL": "gemini-2.5-flash",
            },
        )
        self.assertEqual(cfg.slow_model, "anthropic/claude-3.5-sonnet")
        self.assertEqual(cfg.model, "anthropic/claude-3.5-sonnet")


class DomainPrimitivesAndModelsTests(unittest.TestCase):
    def test_confidence_to_level_thresholds_and_validation(self) -> None:
        self.assertEqual(confidence_to_level(1.0), "high")
        self.assertEqual(confidence_to_level(0.75), "high")
        self.assertEqual(confidence_to_level(0.749), "medium")
        self.assertEqual(confidence_to_level(0.45), "medium")
        self.assertEqual(confidence_to_level(0.44), "low")
        self.assertEqual(confidence_to_level(0.0), "low")

        for bad in (-0.01, 1.01, math.nan, math.inf, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    confidence_to_level(bad)  # type: ignore[arg-type]

    def test_normalize_probabilities_wire_format_and_errors(self) -> None:
        result = normalize_probabilities(
            [{"label": "a", "probability": 2}, {"label": "b", "probability": 2}]
        )
        self.assertEqual(result, {"a": 0.5, "b": 0.5})

        from_mapping = normalize_probabilities({"x": 1, "y": 3})
        self.assertEqual(from_mapping, {"x": 0.25, "y": 0.75})

        for invalid in (
            [],
            {},
            [{"label": "a", "probability": -1}, {"label": "b", "probability": 2}],
            [{"label": "a", "probability": 0}, {"label": "b", "probability": 0}],
            [{"label": "", "probability": 1}],
            [{"label": None, "probability": 1.0}],
            [{"label": 123, "probability": 1.0}],
            {None: 1.0},
            {123: 1.0},
            [{"label": "a", "probability": math.nan}],
            [{"label": "a", "probability": True}],
            [{"label": "a"}],
            "invalid",
        ):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    normalize_probabilities(invalid)  # type: ignore[arg-type]

    def test_primitives_and_order_context_backward_compatibility(self) -> None:
        noul = NoulResult(value=0.2)
        choice = ChoiceResult(choice="a", probabilities={"a": 0.8, "b": 0.2}, confidence=0.8)
        score = ScoreResult(score=4, probabilities={"4": 0.8, "5": 0.2}, confidence=0.8)
        chunk = KnowledgeChunk(
            doc_id="PB-001",
            shelf="reconciliation_playbook",
            source_name="DOSANA Playbook",
            effective_date="2026-12-01",
            content="Quy trình đối soát COD.",
        )
        hyp = HypothesisItem(
            statement="Khả năng ĐVVC chậm đối soát",
            evidence_ids=("SHP-000003",),
            confidence="medium",
        )
        self.assertEqual(noul.value, 0.2)
        self.assertEqual(choice.choice, "a")
        self.assertEqual(score.score, 4)
        self.assertEqual(chunk.shelf, "reconciliation_playbook")
        self.assertEqual(hyp.evidence_ids, ("SHP-000003",))

        with self.assertRaises(FrozenInstanceError):
            noul.value = 0.5  # type: ignore[misc]
        with self.assertRaises(ValueError):
            NoulResult(value=1.5)
        with self.assertRaises(ValueError):
            ScoreResult(score=True, probabilities={"1": 1.0}, confidence=1.0)  # type: ignore[arg-type]

        # Legacy 8-arg positional OrderContext still works unchanged
        legacy_order = OrderContext(
            "ORD-00047",
            "MCH-018",
            "WEB",
            "COD_NOT_REMITTED",
            418460,
            False,
            1,
            True,
        )
        self.assertIsNone(check_draft_allowed(legacy_order, "claim"))
        self.assertEqual(legacy_order.contributing_signals, ())
        self.assertEqual(legacy_order.evidence, ())
        self.assertIsNone(legacy_order.consent_status)

        # Extended OrderContext with AD-10 trailing fields
        extended = OrderContext(
            order_id="ORD-00373",
            merchant_id="MCH-011",
            channel_code="WEB",
            root_cause_code="DUPLICATE_CAPTURE",
            open_exposure_vnd=-922807,
            changes_books=True,
            approval_level=2,
            consent_granted=True,
            consent_ai_granted=True,
            consent_vpbank_granted=False,
            consent_status="GRANTED",
            method_code="QR",
            contributing_signals=("DUPLICATE_CAPTURE", "FEE_VARIANCE"),
            customer_payable_vnd=931000,
            fees=OrderFees(processing_fee_vnd=8193),
            contractual_net_vnd=None,
            estimated_net_vnd=922807,
            rail_assumption=True,
            evidence=(
                EvidenceItem(
                    source="Payment",
                    record_id="PAY-000369",
                    summary="VNPAY thu trùng 931.000 ₫",
                    amount_vnd=931000,
                    mismatch=True,
                ),
            ),
        )
        self.assertIsNone(check_draft_allowed(extended, "refund"))
        self.assertIsNotNone(check_draft_allowed(extended, "claim"))
        self.assertEqual(extended.fees.processing_fee_vnd, 8193)  # type: ignore[union-attr]
        self.assertEqual(extended.evidence[0].record_id, "PAY-000369")


class PortsErrorsAndMocksTests(unittest.TestCase):
    def test_application_errors_and_sync_ports(self) -> None:
        err = app_errors.ProviderCallError(
            "upstream timeout",
            provider="gemini",
            reason="timeout",
            status_code=504,
        )
        self.assertIsInstance(err, app_errors.AiApplicationError)
        self.assertEqual(err.provider, "gemini")
        self.assertEqual(err.reason, "timeout")
        self.assertEqual(err.status_code, 504)
        self.assertFalse(hasattr(app_errors, "UnauthorizedInternalCallError"))

        # Legacy port retained; new ports exist and are synchronous def
        self.assertTrue(hasattr(app_ports, "LlmProviderPort"))
        for port_cls, methods in (
            (
                app_ports.FastDecisionPort,
                ("noul", "choice", "score", "generate_fast_json"),
            ),
            (app_ports.SlowReasonerPort, ("generate_json",)),
            (app_ports.KnowledgeRetrieverPort, ("retrieve",)),
        ):
            for method_name in methods:
                fn = getattr(port_cls, method_name)
                self.assertFalse(
                    inspect.iscoroutinefunction(fn),
                    f"{port_cls.__name__}.{method_name} must be synchronous def",
                )

    def test_mock_fast_and_slow_adapters_are_deterministic_and_offline(self) -> None:
        fast = MockFastDecisionAdapter()
        slow = MockSlowReasonerAdapter()
        legacy = MockLlmAdapter()

        self.assertIn("[Mock LLM]", legacy.generate_text("hello"))

        noul_res = fast.noul("ctx", "is injection?", timeout_seconds=2.0)
        self.assertIsInstance(noul_res, NoulResult)
        self.assertEqual(noul_res.value, 0.05)

        choice_res = fast.choice(
            "ctx",
            ["MerchantQR", "EcomPay", "EVIDENCE_ONLY_NO_SERVICE"],
            "select service",
            timeout_seconds=2.0,
        )
        self.assertIsInstance(choice_res, ChoiceResult)
        self.assertEqual(choice_res.choice, "MerchantQR")
        self.assertAlmostEqual(sum(choice_res.probabilities.values()), 1.0, places=6)
        self.assertEqual(confidence_to_level(choice_res.confidence), "high")

        score_res = fast.score("ctx", "grounding rubric", timeout_seconds=2.0)
        self.assertIsInstance(score_res, ScoreResult)
        self.assertEqual(score_res.score, 4)
        self.assertAlmostEqual(sum(score_res.probabilities.values()), 1.0, places=6)

        explain_schema = {
            "type": "object",
            "properties": {
                "what_happened": {"type": "string"},
                "why": {"type": "string"},
                "next_step": {"type": "string"},
                "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
                "hypotheses": {"type": "array"},
            },
        }
        fast_json = fast.generate_fast_json(
            "sys", "usr", explain_schema, schema_name="explain", timeout_seconds=3.0
        )
        self.assertEqual(
            set(fast_json.keys()),
            {"what_happened", "why", "next_step", "confidence", "hypotheses"},
        )
        self.assertEqual(fast_json["hypotheses"], [])

        draft_schema = {
            "type": "object",
            "properties": {
                "draft_type": {"type": "string", "enum": ["claim", "refund", "journal"]},
                "content": {"type": "string"},
            },
        }
        slow_json = slow.generate_json(
            "sys", "usr", draft_schema, schema_name="draft", timeout_seconds=10.0
        )
        self.assertEqual(slow_json["draft_type"], "claim")
        self.assertIn("[Mock Slow]", slow_json["content"])

        with self.assertRaises(ValueError):
            fast.choice("ctx", [], "empty", timeout_seconds=2.0)
        with self.assertRaises(ValueError):
            fast.score("ctx", "bad", scale_min=5, scale_max=1, timeout_seconds=2.0)
        with self.assertRaises(app_errors.ProviderCallError):
            fast.noul("ctx", "timeout", timeout_seconds=0)
        with self.assertRaises(app_errors.ProviderCallError):
            fast.noul("ctx", "nan timeout", timeout_seconds=float("nan"))
        with self.assertRaises(app_errors.ProviderCallError):
            fast.noul("ctx", "inf timeout", timeout_seconds=float("inf"))
        with self.assertRaises(app_errors.ProviderCallError):
            fast.noul("ctx", "bool timeout", timeout_seconds=True)  # type: ignore[arg-type]
        with self.assertRaises(app_errors.ProviderCallError):
            slow.generate_json("s", "u", draft_schema, schema_name="d", timeout_seconds=-1)

        padded_choice = fast.choice(
            "ctx",
            [" MerchantQR ", " EcomPay "],
            "select service",
            timeout_seconds=2.0,
        )
        self.assertEqual(padded_choice.choice, "MerchantQR")
        self.assertAlmostEqual(sum(padded_choice.probabilities.values()), 1.0, places=6)


class RecursiveAstBoundaryTests(unittest.TestCase):
    def _write_tree(self, root: Path, files: dict[str, str]) -> Path:
        app_root = root / "app"
        for layer in ("domain", "application", "api", "infrastructure"):
            (app_root / layer).mkdir(parents=True, exist_ok=True)
            (app_root / layer / "__init__.py").write_text("", encoding="utf-8")
        for rel_path, content in files.items():
            target = app_root / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        return app_root

    def test_valid_nested_tree_passes_ast_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            app_root = self._write_tree(
                Path(tmp),
                {
                    "domain/sub/helper.py": "from ..models import x\n",
                    "domain/models.py": "x = 1\n",
                    "infrastructure/knowledge/retriever.py": (
                        "from ...domain.models import x\n"
                    ),
                },
            )
            assert_layer_import_boundaries(app_root)

    def test_nested_relative_and_io_violations_raise_assertion_error(self) -> None:
        cases = [
            ("domain nested os", "domain/sub/bad.py", "import os\n"),
            ("domain relative config", "domain/bad.py", "from .. import config\n"),
            ("domain nested relative api", "domain/sub/bad.py", "from ...api import routes\n"),
            ("domain httpx", "domain/bad.py", "import httpx\n"),
            ("application relative infra", "application/sub/bad.py", "from ...infrastructure import mock_llm\n"),
            ("application os", "application/bad.py", "from os import environ\n"),
            ("api httpx", "api/bad.py", "import httpx\n"),
            ("api from app import infra", "api/bad.py", "from app import infrastructure\n"),
            ("infra nested relative api", "infrastructure/knowledge/bad.py", "from ...api import schemas\n"),
            ("infra fastapi", "infrastructure/bad.py", "from fastapi import FastAPI\n"),
        ]
        for label, rel_path, source in cases:
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory() as tmp:
                    app_root = self._write_tree(Path(tmp), {rel_path: source})
                    with self.assertRaises(AssertionError):
                        assert_layer_import_boundaries(app_root)


if __name__ == "__main__":
    unittest.main()
