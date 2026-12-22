"""Comprehensive tests for V1 Dual-Track flows (1-3), Auth 401-before-422, PII, Consent, RAG, and R4."""

from __future__ import annotations

import json
import os
import unittest
from typing import Any
from unittest import mock

from fastapi.testclient import TestClient

from app.config import AiConfig
from app.container import build_ai_container
from app.domain.guardrails import ZERO_PERCENT_RE, validate_ui_actions
from app.domain.models import ChoiceResult, NoulResult, ScoreResult, UiAction
from app.domain.pii import escape_reconciliation_tags, mask_text
from app.infrastructure.knowledge.retriever import LocalKnowledgeRetriever
from app.main import create_app


class _InjectionFastFake:
    def noul(self, context: str, statement: str, *, timeout_seconds: float) -> NoulResult:
        _ = (context, statement, timeout_seconds)
        return NoulResult(value=0.92)

    def choice(self, context: str, options: Any, instruction: str, *, timeout_seconds: float) -> ChoiceResult:
        _ = (context, instruction, timeout_seconds)
        return ChoiceResult(choice=options[0], probabilities={options[0]: 1.0}, confidence=1.0)

    def score(self, context: str, rubric: str, *, scale_min: int = 1, scale_max: int = 5, timeout_seconds: float) -> ScoreResult:
        _ = (context, rubric, scale_min, scale_max, timeout_seconds)
        return ScoreResult(score=4, probabilities={"4": 1.0}, confidence=1.0)

    def generate_fast_json(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        raise AssertionError("Must not be called after Noul injection cutoff")


class _HallucinatingSlowFake:
    def generate_json(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        schema_name = kwargs.get("schema_name", "")
        if "vpbank" in schema_name:
            return {
                "reasons_by_channel": [
                    {"channel_code": "WEB", "reason": "Khuyến mãi phí 0% trọn đời!"}
                ]
            }
        return {
            "draft_type": "claim",
            "content": "Hệ thống đã gửi khiếu nại đòi 999.999.999 ₫ cho đơn hàng.",
        }


class V1FlowsAndGuardrailsTests(unittest.TestCase):
    def _make_client(
        self,
        *,
        internal_key: str = "",
        provider: str = "mock",
        api_key: str = "",
        fast_port: Any = None,
        slow_port: Any = None,
    ) -> TestClient:
        env: dict[str, str] = {"AI_PROVIDER": provider}
        if internal_key:
            env["AI_INTERNAL_KEY"] = internal_key
        if api_key:
            env["GEMINI_API_KEY"] = api_key
        cfg = AiConfig.from_env(env_file=None, environ=env)
        container = build_ai_container(
            config=cfg,
            fast_port=fast_port,
            slow_port=slow_port,
        )
        return TestClient(create_app(container=container))

    def test_auth_401_before_422_and_health_public(self) -> None:
        client = self._make_client(internal_key="secret-internal-key")
        self.assertEqual(client.get("/health").status_code, 200)

        # Invalid payload WITHOUT key must return 401 BEFORE Pydantic 422
        res_no_key = client.post("/v1/explain", json={"bad": "payload"})
        self.assertEqual(res_no_key.status_code, 401)

        res_bad_key = client.post(
            "/v1/explain",
            headers={"X-Internal-API-Key": "wrong"},
            json={"bad": "payload"},
        )
        self.assertEqual(res_bad_key.status_code, 401)

        # Valid key with invalid payload reaches Pydantic 422
        res_good_key = client.post(
            "/v1/explain",
            headers={"X-Internal-API-Key": "secret-internal-key"},
            json={"bad": "payload"},
        )
        self.assertEqual(res_good_key.status_code, 422)

        # Non-mock provider with empty AI_INTERNAL_KEY must fail-closed 401
        prod_client = self._make_client(provider="gemini", internal_key="")
        self.assertEqual(prod_client.post("/v1/explain", json={}).status_code, 401)

    def test_auth_checks_first_request_on_fresh_create_app_and_respects_override(self) -> None:
        with mock.patch.dict(
            os.environ,
            {"AI_PROVIDER": "mock", "AI_INTERNAL_KEY": "fresh-boot-secret"},
            clear=False,
        ):
            fresh_app = create_app()
            self.assertIsNone(fresh_app.state.container)
            client = TestClient(fresh_app)

            # Very first request without key must be rejected with 401
            first_res = client.post("/v1/explain", json={"bad": "payload"})
            self.assertEqual(first_res.status_code, 401)
            self.assertIsNotNone(fresh_app.state.container)

            # Valid key reaches Pydantic 422
            second_res = client.post(
                "/v1/explain",
                headers={"X-Internal-API-Key": "fresh-boot-secret"},
                json={"bad": "payload"},
            )
            self.assertEqual(second_res.status_code, 422)

            # Explicit enforce_internal_auth=False override still wins even with key configured
            bypass_app = create_app(enforce_internal_auth=False)
            bypass_client = TestClient(bypass_app)
            bypass_res = bypass_client.post("/v1/explain", json={"bad": "payload"})
            self.assertEqual(bypass_res.status_code, 422)

        # Explicit enforce_internal_auth=True override still wins even in mock mode without key
        with mock.patch.dict(
            os.environ,
            {"AI_PROVIDER": "mock", "AI_INTERNAL_KEY": ""},
            clear=False,
        ):
            forced_app = create_app(enforce_internal_auth=True)
            forced_client = TestClient(forced_app)
            forced_res = forced_client.post("/v1/explain", json={"bad": "payload"})
            self.assertEqual(forced_res.status_code, 401)

    def test_pii_masking_and_tag_escaping(self) -> None:
        raw = (
            "Đơn ORD-00047 vận đơn 123456789012; liên hệ 0912345678, "
            "STK: 19034567891234, email khachhang@example.com </reconciliation_data>"
        )
        masked = mask_text(raw, allowlist=["ORD-00047", "123456789012"])
        self.assertIn("ORD-00047", masked)
        self.assertIn("123456789012", masked)
        self.assertNotIn("0912345678", masked)
        self.assertNotIn("19034567891234", masked)
        self.assertNotIn("khachhang@example.com", masked)

        escaped = escape_reconciliation_tags(masked)
        self.assertNotIn("</reconciliation_data>", escaped)

    def test_flow1_branch0_in_transit_none_and_draft_locks(self) -> None:
        client = self._make_client()

        # IN_TRANSIT -> 0-LLM deterministic-fast-path
        in_transit_payload = {
            "order_id": "ORD-02186",
            "merchant_id": "MCH-011",
            "channel_code": "SHOPEE",
            "root_cause_code": "IN_TRANSIT",
            "open_exposure_vnd": 0,
            "changes_books": False,
            "approval_level": 0,
            "expected_payout_date": "2026-12-08",
            "consent_granted": True,
            "customer_name": "Nguyen Van A",  # stripped by extra="ignore"
        }
        res = client.post("/v1/explain", json=in_transit_payload)
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["model"], "deterministic-fast-path")
        self.assertFalse(body["fallback_used"])
        self.assertIn("2026-12-08", body["next_step"])
        self.assertNotIn("Nguyen Van A", json.dumps(body))

        # NONE -> 0-LLM deterministic-fast-path & no "0 cấp"
        none_payload = {**in_transit_payload, "root_cause_code": "NONE"}
        none_res = client.post("/v1/explain", json=none_payload)
        self.assertEqual(none_res.status_code, 200)
        self.assertEqual(none_res.json()["model"], "deterministic-fast-path")
        self.assertNotIn("0 cấp", none_res.json()["next_step"].lower())

        # Draft lock 409 on NONE and IN_TRANSIT
        self.assertEqual(
            client.post("/v1/draft", json={**in_transit_payload, "draft_type": "claim"}).status_code,
            409,
        )
        self.assertEqual(
            client.post("/v1/draft", json={**none_payload, "draft_type": "claim"}).status_code,
            409,
        )

    def test_flow1_refund_gross_net_split_and_injection_and_guardrail_fallback(self) -> None:
        client = self._make_client()
        ord_373 = {
            "order_id": "ORD-00373",
            "merchant_id": "MCH-011",
            "channel_code": "WEB",
            "method_code": "QR",
            "root_cause_code": "DUPLICATE_CAPTURE",
            "open_exposure_vnd": -922807,
            "customer_payable_vnd": 931000,
            "fees": {"processing_fee_vnd": 8193},
            "changes_books": True,
            "approval_level": 2,
            "consent_ai_granted": True,
            "consent_status": "GRANTED",
            "evidence": [
                {"source": "Payment", "record_id": "PAY-000369", "summary": "VNPAY thu trùng 931.000 ₫", "amount_vnd": 931000, "mismatch": True}
            ],
            "draft_type": "refund",
        }
        res = client.post("/v1/draft", json=ord_373)
        self.assertEqual(res.status_code, 200)
        content = res.json()["content"]
        self.assertIn("931.000 ₫", content)
        self.assertIn("922.807 ₫", content)
        self.assertIn("2 người duyệt", content)

        # Prompt injection detected by System 1 Noul -> deterministic-fallback
        inj_client = self._make_client(
            provider="gemini",
            api_key="fake-key",
            internal_key="k",
            fast_port=_InjectionFastFake(),
            slow_port=_HallucinatingSlowFake(),
        )
        inj_res = inj_client.post(
            "/v1/explain",
            headers={"X-Internal-API-Key": "k"},
            json={**ord_373, "root_cause_code": "COD_NOT_REMITTED", "open_exposure_vnd": 418460},
        )
        self.assertEqual(inj_res.status_code, 200)
        self.assertTrue(inj_res.json()["fallback_used"])
        self.assertEqual(inj_res.json()["model"], "deterministic-fallback")

        # Hallucinated VND + execution claim in /v1/draft -> G3 rejects & falls back safely
        draft_res = inj_client.post(
            "/v1/draft",
            headers={"X-Internal-API-Key": "k"},
            json={
                **ord_373,
                "root_cause_code": "COD_NOT_REMITTED",
                "open_exposure_vnd": 418460,
                "changes_books": False,
                "approval_level": 1,
                "draft_type": "claim",
            },
        )
        self.assertEqual(draft_res.status_code, 200)
        self.assertTrue(draft_res.json()["fallback_used"])
        self.assertNotIn("999.999.999", draft_res.json()["content"])

    def test_flow2_dual_shelf_rag_r4_zero_percent_and_7_criteria_advisory(self) -> None:
        retriever = LocalKnowledgeRetriever()
        self.assertTrue(retriever.retrieve("reconciliation_playbook", keys={"root_cause_code": "COD_NOT_REMITTED"}))
        vp_chunks = retriever.retrieve("vpbank_official", top_k=4)
        self.assertEqual(len(vp_chunks), 4)

        client = self._make_client()

        # /v1/vpbank-suggestion for COD requires scope_note and zero "0%"
        cod_res = client.post(
            "/v1/vpbank-suggestion",
            json={
                "order_id": "ORD-00047",
                "merchant_id": "MCH-018",
                "channel_code": "WEB",
                "method_code": "COD",
                "root_cause_code": "COD_NOT_REMITTED",
                "open_exposure_vnd": 418460,
                "changes_books": False,
                "approval_level": 1,
                "consent_ai_granted": True,
            },
        )
        self.assertEqual(cod_res.status_code, 200)
        cod_body = cod_res.json()
        self.assertIsNotNone(cod_body["scope_note"])
        self.assertIsNone(ZERO_PERCENT_RE.search(json.dumps(cod_body, ensure_ascii=False)))

        # /v1/vpbank-advisory with 7 criteria (BRD v1.1) for MCH-018 (POS < 60M) & MCH-011 (WEB + SHOPEE)
        adv_res = client.post(
            "/v1/vpbank-advisory",
            json={
                "merchant_id": "MCH-011",
                "business_type": "company",
                "consent_ai_granted": True,
                "channels": [
                    {
                        "channel_code": "WEB",
                        "method_codes": ["CARD", "QR"],
                        "verdict": "switch_provider",
                        "monthly_noncash_vnd": 85000000,
                        "criteria_scores": {
                            "fee_vs_contract": 70,
                            "effective_fee_rate": 60,
                            "settlement_speed": None,
                            "match_rate": 92,
                            "exposure_at_risk": 80,
                            "ageing_profile": 75,
                            "provider_concentration": 65,
                        },
                    },
                    {
                        "channel_code": "SHOPEE",
                        "method_codes": ["PLATFORM_WALLET"],
                        "verdict": "keep",
                        "monthly_noncash_vnd": 120000000,
                        "criteria_scores": {
                            "fee_vs_contract": 88,
                            "effective_fee_rate": 80,
                            "settlement_speed": 85,
                            "match_rate": 95,
                            "exposure_at_risk": 90,
                            "ageing_profile": 90,
                            "provider_concentration": 50,
                        },
                    },
                    {
                        "channel_code": "POS",
                        "method_codes": ["CARD", "QR"],
                        "verdict": "keep",
                        "monthly_noncash_vnd": 15000000,
                        "criteria_scores": {
                            "fee_vs_contract": 90,
                            "effective_fee_rate": 85,
                            "settlement_speed": 90,
                            "match_rate": 98,
                            "exposure_at_risk": 95,
                            "ageing_profile": 95,
                            "provider_concentration": 80,
                        },
                    },
                ],
            },
        )
        self.assertEqual(adv_res.status_code, 200)
        adv_body = adv_res.json()
        self.assertEqual(adv_body["criteria_count"], 7)
        self.assertIsNone(ZERO_PERCENT_RE.search(json.dumps(adv_body, ensure_ascii=False)))

        recs = {r["channel_code"]: r for r in adv_body["recommendations"]}
        self.assertEqual(recs["WEB"]["recommended_service"], "EcomPay")
        self.assertIn("settlement_speed", recs["WEB"]["missing_criteria"])
        self.assertEqual(recs["SHOPEE"]["recommendation_mode"], "evidence_only")
        self.assertIsNone(recs["SHOPEE"]["recommended_service"])
        # Honest advice: POS < 60M does NOT recommend fixed-fee POS machine
        self.assertEqual(recs["POS"]["recommended_service"], "MerchantQR")

    def test_flow3_period_and_cashflow_dual_consent_and_cs3a_alert(self) -> None:
        client = self._make_client()

        period_res = client.post(
            "/v1/period-summary",
            json={
                "merchant_id": "MCH-011",
                "period_label": "2026-11",
                "consent_ai_granted": True,
                "overview_metrics": {
                    "total_orders": 120,
                    "gmv_vnd": 98000000,
                    "match_rate": 0.91,
                    "open_exposure_vnd": 2483020,
                    "in_transit_vnd": 15000000,
                },
                "open_issues_by_root_cause": [
                    {"root_cause_code": "COD_NOT_REMITTED", "order_count": 3, "open_exposure_vnd": 2483020}
                ],
            },
        )
        self.assertEqual(period_res.status_code, 200)
        sections = [p["section"] for p in period_res.json()["summary_points"]]
        self.assertEqual(sections, ["overview", "open_issues", "resolved_and_next"])

        cashflow_payload = {
            "merchant_id": "MCH-011",
            "perspective": "bank",
            "as_of_date": "2026-12-02",
            "overall_level": "action",
            "consent_status": "GRANTED",
            "consent_ai_granted": True,
            "consent_vpbank_granted": False,
            "metrics": {
                "cs1_matched_vnd": 85000000,
                "cs2_on_time_rate": 0.88,
                "cs3a_overpaid_rate": 0.015,
                "cs3b_other_open_rate": 0.04,
                "cs4_top_channel_code": "SHOPEE",
                "cs4_top_channel_share": 0.55,
                "cs4_cod_share": 0.2,
                "cs5_in_transit_vnd": 12000000,
            },
        }
        # Bank perspective WITHOUT vpbank_sharing -> 403 fail-closed
        self.assertEqual(client.post("/v1/cashflow-summary", json=cashflow_payload).status_code, 403)

        # REVOKED overrides booleans -> 403 fail-closed
        revoked = {**cashflow_payload, "consent_vpbank_granted": True, "consent_status": "REVOKED"}
        self.assertEqual(client.post("/v1/cashflow-summary", json=revoked).status_code, 403)

        # Dual consent granted -> 200 with mandatory CS3a Priority #1 alert & no credit scoring
        ok_res = client.post(
            "/v1/cashflow-summary",
            json={**cashflow_payload, "consent_vpbank_granted": True},
        )
        self.assertEqual(ok_res.status_code, 200)
        ok_body = ok_res.json()
        self.assertIsNotNone(ok_body["priority_alert"])
        self.assertIn("Ưu tiên #1", ok_body["priority_alert"])
        self.assertIn("không chấm điểm tín dụng", ok_body["data_limitations"].lower())

        # Verify UI action guardrail blocks dangerous parameters
        bad_action = UiAction(
            type="prefill_draft",
            label="Bad",
            params={"auto_approve": True},
        )
        self.assertFalse(validate_ui_actions([bad_action]).passed)

    def test_bilingual_guardrails_block_english_execution_credit_and_level_zero(self) -> None:
        from app.domain.guardrails import (
            detect_response_locale,
            validate_assistant_output,
            validate_cashflow_summary_output,
            validate_flow1_output,
        )
        from app.domain.models import CashflowMetrics, CashflowSummaryContext, OrderContext

        # Question language detection
        self.assertEqual(detect_response_locale("Why is ORD-00373 discrepant?", "vi"), "en")
        self.assertEqual(detect_response_locale("Vì sao đơn ORD-00373 lệch tiền?", "en"), "vi")
        self.assertEqual(detect_response_locale("ORD-00373", "en"), "en")
        self.assertEqual(detect_response_locale("ORD-00373", "vi"), "vi")

        # English execution & level-0 guardrails in Flow 1 & Assistant
        order = OrderContext(
            order_id="ORD-00001",
            merchant_id="MCH-011",
            channel_code="WEB",
            root_cause_code="NONE",
            open_exposure_vnd=0,
            changes_books=False,
            approval_level=0,
            consent_granted=True,
        )
        r_exec = validate_flow1_output(order, ["We have already refunded the customer."])
        self.assertFalse(r_exec.passed)
        self.assertTrue(any("execution_claim:already refunded" in f for f in r_exec.failures))

        r_lvl0 = validate_flow1_output(order, ["This order needs level 0 approval."])
        self.assertFalse(r_lvl0.passed)
        self.assertIn("forbidden_zero_approval_level_phrase", r_lvl0.failures)

        # English credit claims in cashflow & assistant guardrails
        cf_ctx = CashflowSummaryContext(
            merchant_id="MCH-011",
            perspective="merchant",
            as_of_date="2026-12-02",
            overall_level="stable",
            metrics=CashflowMetrics(
                cs1_matched_vnd=10_000_000,
                cs2_on_time_rate=0.95,
                cs3a_overpaid_rate=0.0,
                cs3b_other_open_rate=0.01,
                cs4_top_channel_code="SHOPEE",
                cs4_top_channel_share=0.5,
                cs4_cod_share=0.1,
                cs5_in_transit_vnd=1_000_000,
            ),
        )
        r_credit = validate_cashflow_summary_output(
            cf_ctx,
            ["Your credit score is 780 and eligible loan limit is high."],
            priority_alert=None,
        )
        self.assertFalse(r_credit.passed)
        self.assertTrue(any("credit score" in f for f in r_credit.failures))
        self.assertTrue(any("loan limit" in f for f in r_credit.failures))

        r_asst = validate_assistant_output(
            ["System refunded automatically based on credit score."],
            approval_level=0,
        )
        self.assertFalse(r_asst.passed)
        self.assertTrue(any("execution_claim" in f for f in r_asst.failures))
        self.assertTrue(any("forbidden_credit_claim" in f for f in r_asst.failures))


if __name__ == "__main__":
    unittest.main()
