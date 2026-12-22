"""Table-driven tests for unaccented, abbreviated, colloquial intent understanding, greeting, and clarify UX."""

from __future__ import annotations

import re
import unittest
from collections.abc import Sequence
from typing import Any

from fastapi.testclient import TestClient

from app.application.assistant_service import (
    _classify_intent,
    _detect_draft_type,
    _extract_anomaly_filters,
    _extract_period,
    _has_period_attempt,
    _has_unresolved_time_range,
    _prepare_question,
    _resolve_target_order_id,
)
from app.config import AiConfig
from app.container import build_ai_container
from app.domain.agent_tools import default_suggested_questions
from app.domain.guardrails import detect_response_locale, extract_vnd_integers
from app.infrastructure.mock_adapters import MockFastDecisionAdapter
from app.domain.models import (
    ActorRole,
    AssistantQueryContext,
    CaseLifecycleStats,
    ChannelEvaluationInput,
    ConsentContext,
    ConversationTurn,
    Locale,
    OrderContext,
    PageContext,
    PeriodOverviewMetrics,
    SnapshotData,
    TargetContext,
)
from app.main import create_app


def _make_query(
    question: str,
    *,
    actor_role: ActorRole = "merchant_owner",
    screen_id: str = "SC-2",
    merchant_id: str = "MCH-018",
    order_id: str | None = None,
    target_context: TargetContext | None = None,
    history: tuple[ConversationTurn, ...] = (),
    locale: Locale = "vi",
) -> AssistantQueryContext:
    return AssistantQueryContext(
        thread_id="thread-intent-test",
        question=question,
        page_context=PageContext(
            screen_id=screen_id,
            merchant_id=merchant_id,
            order_id=order_id,
            as_of_date="2026-12-02",
        ),
        target_context=target_context,
        actor_role=actor_role,
        consent=ConsentContext(consent_ai_granted=True, consent_vpbank_granted=True),
        history=history,
        locale=locale,
    )


class _StubToolGateway:
    """Deterministic in-memory ToolGatewayPort stub for end-to-end AssistantService tests."""

    def get_order_context(self, merchant_id: str, order_id: str) -> OrderContext | None:
        return None

    def get_period_metrics(
        self,
        merchant_id: str,
        *,
        period_from: str | None = None,
        period_to: str | None = None,
        channel_code: str | None = None,
    ) -> PeriodOverviewMetrics | None:
        return PeriodOverviewMetrics(
            total_orders=42,
            gmv_vnd=150_000_000,
            match_rate=0.9,
            open_exposure_vnd=2_500_000,
            in_transit_vnd=8_000_000,
            open_discrepancies=4,
        )

    def get_anomaly_summary(
        self,
        merchant_id: str,
        *,
        channel_code: str | None = None,
        root_cause_code: str | None = None,
        priority: str | None = None,
        approval_status: str | None = None,
        period_from: str | None = None,
        period_to: str | None = None,
    ) -> dict[str, Any] | None:
        return {
            "total_orders": 42,
            "total_anomalies": 4,
            "in_transit_excluded": 3,
            "matched_orders": 35,
            "matched_vnd": 135_000_000,
            "total_open_exposure_vnd": 2_500_000,
            "total_abs_exposure_vnd": 2_500_000,
            "overpaid_count": 1,
            "underpaid_count": 3,
            "by_priority": {"P1": {"count": 1, "open_exposure_vnd": 1_000_000}},
            "by_root_cause": [
                {
                    "root_cause_code": "COD_NOT_REMITTED",
                    "count": 3,
                    "open_exposure_vnd": 1_500_000,
                }
            ],
            "by_channel": [
                {
                    "channel_code": "SHOPEE",
                    "count": 4,
                    "open_exposure_vnd": 2_500_000,
                }
            ],
            "as_of_date": "2026-12-02",
            "rule_version": "b1-v1",
        }

    def get_case_stats(
        self,
        merchant_id: str,
        *,
        period_from: str,
        period_to: str,
        channel_code: str | None = None,
        root_cause_code: str | None = None,
        owner_team: str | None = None,
        mode: str = "standard",
    ) -> CaseLifecycleStats:
        return CaseLifecycleStats(
            merchant_id=merchant_id,
            period_from=period_from,
            period_to=period_to,
            new_created=2,
            resolved=1,
            open_at_end=1,
        )

    def get_approval_status(self, merchant_id: str, order_id: str) -> dict[str, Any] | None:
        return None

    def get_channel_evaluations(self, merchant_id: str) -> list[ChannelEvaluationInput]:
        return []

    def get_rm_portfolio_summary(
        self,
        authorized_merchant_ids: Sequence[str],
    ) -> list[dict[str, Any]]:
        return [
            {
                "merchant_id": mid,
                "open_discrepancies": 4,
                "open_exposure_vnd": 2_500_000,
            }
            for mid in authorized_merchant_ids
        ]

    def create_snapshot(
        self,
        merchant_id: str,
        *,
        order_id: str | None = None,
        as_of_date: str | None = None,
    ) -> SnapshotData | None:
        return None


class IntentUnderstandingTests(unittest.TestCase):
    def _build_client(self) -> TestClient:
        cfg = AiConfig.from_env(env_file=None, environ={"AI_PROVIDER": "mock"})
        container = build_ai_container(config=cfg, tool_gateway=_StubToolGateway())
        return TestClient(create_app(container=container))

    def test_prepare_question_preserves_diacritics_and_expands_chat_abbreviations(self) -> None:
        cases: tuple[tuple[str, str], ...] = (
            ("Có bnhieu giao dịch thất thường vậy", "có bao nhiêu giao dịch thất thường vậy"),
            ("bn gd bat thuong", "bao nhiêu giao dịch bat thuong"),
            ("bnh don lech dc ko", "bao nhiêu don lech được không"),
            ("đc hok", "được không"),
            ("dt t11 k", "doanh thu tháng 11 không"),
            ("Đơn nào bị lỗi?", "đơn nào bị lỗi?"),
            ("500k T+1", "500k t+1"),
        )
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(_prepare_question(raw), expected)

    def test_second_pass_unaccented_abbreviated_and_colloquial_intents(self) -> None:
        cases: tuple[tuple[str, str], ...] = (
            # Required anomaly_query cases
            ("Có bnhieu giao dịch thất thường vậy", "anomaly_query"),
            ("giao dich bat thuong", "anomaly_query"),
            ("đơn nào bị lỗi", "anomaly_query"),
            ("kênh nào lệch nhiều nhất", "anomaly_query"),
            ("co bao nhieu don lech", "anomaly_query"),
            ("hôm nay có gì cần xử lý", "anomaly_query"),
            # Additional anomaly_query normalized/abbreviated cases
            ("bn gd bi lech", "anomaly_query"),
            ("don hang sai lech", "anomaly_query"),
            ("don nao bi loi k", "anomaly_query"),
            # Required period_metrics cases
            ("tháng 11 bán được bao nhiêu", "period_metrics"),
            ("tiền của tôi đang ở đâu", "period_metrics"),
            # Additional period_metrics normalized/abbreviated cases
            ("dt t11", "period_metrics"),
            ("thang 11 ban dc bnhieu", "period_metrics"),
            ("tien dang ve", "period_metrics"),
            ("tong quan doanh thu", "period_metrics"),
            # Required greeting cases (vi/en, accented & unaccented)
            ("xin chào", "greeting"),
            ("bạn làm được gì", "greeting"),
            ("xin chao", "greeting"),
            ("ban lam dc gi", "greeting"),
            ("hello", "greeting"),
            ("hi", "greeting"),
            ("what can you do", "greeting"),
            # Other intents' unaccented main phrases
            ("kiem tra lai giup minh", "reinvestigate"),
            ("dieu tra lai", "reinvestigate"),
            ("thang 11 co bao nhieu ho so moi", "case_stats"),
            ("soan nhap khieu nai", "prefill_draft"),
            ("dien san ban nhap", "prefill_draft"),
            ("bieu phi kenh thanh toan", "vpbank_advisory"),
            ("tat chia se du lieu thi sao", "consent_guide"),
            ("hang cho duyet", "approval_status"),
            ("cap duyet hai nguoi", "approval_status"),
            ("vi sao don nay thieu tien", "order_explain"),
            ("don nay bi loi", "order_explain"),
            # Required clarify & collision guard cases
            ("thời tiết hôm nay", "out_of_scope"),
            ("cà phê ngon không", "out_of_scope"),
            ("đơn giản thôi", "out_of_scope"),
            ("hoan hao qua", "out_of_scope"),
            ("phi cong", "clarify"),
            ("an chao ngon khong", "out_of_scope"),
        )
        for question, expected_intent in cases:
            with self.subTest(question=question, expected=expected_intent):
                self.assertEqual(_classify_intent(_make_query(question)), expected_intent)

    def test_existing_accented_and_english_phrases_unchanged(self) -> None:
        cases: tuple[tuple[str, str], ...] = (
            ("Kiểm tra lại giúp anh đơn này", "reinvestigate"),
            ("Reinvestigate order ORD-00223", "reinvestigate"),
            ("Từ 01/11 đến 30/11/2026 có bao nhiêu hồ sơ mới và đã giải quyết?", "case_stats"),
            ("How many new cases in November?", "case_stats"),
            ("Điền sẵn bản nháp hoàn tiền cho đơn này giúp anh", "prefill_draft"),
            ("Prepare an advisory draft for order ORD-00373", "prefill_draft"),
            ("Đề xuất kênh thu và biểu phí VPBank 01/08/2026", "vpbank_advisory"),
            ("Recommend VPBank fee schedule", "vpbank_advisory"),
            ("Nếu tắt chia sẻ dữ liệu thì RM sẽ xem được gì?", "consent_guide"),
            ("How does consent work?", "consent_guide"),
            ("Có bao nhiêu giao dịch bất thường?", "anomaly_query"),
            ("Lọc giúp anh các đơn rủi ro cao kênh Shopee đang chờ duyệt", "anomaly_query"),
            ("Filter high-risk P1 anomalies on Shopee pending approval", "anomaly_query"),
            ("Đơn này cần mấy cấp duyệt và có cần 2 người không?", "approval_status"),
            ("Check approval status for this order", "approval_status"),
            ("Tháng này tổng quan doanh thu thế nào?", "period_metrics"),
            ("Show revenue overview for this period", "period_metrics"),
            ("Vì sao đơn ORD-00373 bị lệch tiền?", "order_explain"),
            ("Why is order ORD-00373 discrepant?", "order_explain"),
        )
        for question, expected_intent in cases:
            with self.subTest(question=question, expected=expected_intent):
                self.assertEqual(_classify_intent(_make_query(question)), expected_intent)

    def test_rm_vpbank_routes_to_rm_portfolio_unless_off_topic(self) -> None:
        questions = (
            "Có bnhieu giao dịch thất thường vậy",
            "tháng 11 bán được bao nhiêu",
            "thang 11 the nao",
            "Kiểm tra lại đơn ORD-00373",
        )
        for question in questions:
            with self.subTest(question=question):
                self.assertEqual(
                    _classify_intent(
                        _make_query(question, actor_role="rm_vpbank", screen_id="SC-7")
                    ),
                    "rm_portfolio",
                )
        for question, expected in (
            ("xin chào", "greeting"),
            ("bạn làm được gì", "greeting"),
            ("thời tiết hôm nay", "out_of_scope"),
            ("cà phê ngon không", "out_of_scope"),
            ("bieu phi vpbank", "vpbank_advisory"),
        ):
            with self.subTest(question=question):
                self.assertEqual(
                    _classify_intent(
                        _make_query(question, actor_role="rm_vpbank", screen_id="SC-7")
                    ),
                    expected,
                )

    def test_period_extraction_supports_normalized_and_abbreviated_months(self) -> None:
        cases: tuple[tuple[str, tuple[str | None, str | None], bool], ...] = (
            ("tháng 11 bán được bao nhiêu", ("2026-11-01", "2026-11-30"), True),
            ("thang 11 ban dc bao nhieu", ("2026-11-01", "2026-11-30"), True),
            ("dt t11", ("2026-11-01", "2026-11-30"), True),
            ("dt t11/2025", ("2025-11-01", "2025-11-30"), True),
            ("thang 13", (None, None), True),
            ("tiền của tôi đang ở đâu", (None, None), False),
        )
        for question, expected_range, expected_attempt in cases:
            with self.subTest(question=question):
                ctx = _make_query(question)
                self.assertEqual(_extract_period(ctx), expected_range)
                self.assertEqual(_has_period_attempt(ctx), expected_attempt)

    def test_anomaly_filter_extraction_supports_normalized_questions(self) -> None:
        unaccented = _extract_anomaly_filters(
            _make_query("loc don rui ro cao kenh shopee cho duyet")
        )
        self.assertEqual(unaccented["priority"], "P1")
        self.assertEqual(unaccented["channel_code"], "SHOPEE")
        self.assertEqual(unaccented["approval_status"], "PENDING_APPROVAL")

        pos_cod = _extract_anomaly_filters(
            _make_query("don cod chua nop tai quay da duyet")
        )
        self.assertEqual(pos_cod["channel_code"], "POS")
        self.assertEqual(pos_cod["root_cause_code"], "COD_NOT_REMITTED")
        self.assertEqual(pos_cod["approval_status"], "APPROVED")

        accented = _extract_anomaly_filters(
            _make_query("Lọc giúp anh các đơn rủi ro cao kênh Shopee đang chờ duyệt")
        )
        self.assertEqual(accented["priority"], "P1")
        self.assertEqual(accented["channel_code"], "SHOPEE")
        self.assertEqual(accented["approval_status"], "PENDING_APPROVAL")

    def test_greeting_and_clarify_responses_end_to_end(self) -> None:
        client = self._build_client()

        # Greeting (VI) -> status answered, no digits, default suggested questions
        for greeting_q in ("xin chào", "bạn làm được gì"):
            with self.subTest(greeting_q=greeting_q):
                res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": f"thread-greet-{greeting_q}",
                        "question": greeting_q,
                        "consent_ai_granted": True,
                        "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
                    },
                )
                self.assertEqual(res.status_code, 200)
                body = res.json()
                self.assertEqual(body["status"], "answered")
                self.assertIsNone(re.search(r"\d", body["answer"]))
                self.assertEqual(
                    body["suggested_questions"],
                    list(default_suggested_questions(actor_role="merchant_owner", locale="vi")),
                )

        # Greeting (EN)
        res_en = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-greet-en",
                "question": "hello",
                "locale": "en",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(res_en.status_code, 200)
        body_en = res_en.json()
        self.assertEqual(body_en["status"], "answered")
        self.assertIsNone(re.search(r"\d", body_en["answer"]))
        self.assertEqual(
            body_en["suggested_questions"],
            list(default_suggested_questions(actor_role="merchant_owner", locale="en")),
        )

        # Clarify (VI & EN) -> status needs_clarification, helpful message with 3 examples, no invented VND
        for clarify_q, loc in (
            ("ai nợ tiền tôi", "vi"),
            ("Tuần này thế nào?", "vi"),
            ("how was last week", "en"),
        ):
            with self.subTest(clarify_q=clarify_q, locale=loc):
                res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": f"thread-clarify-{loc}",
                        "question": clarify_q,
                        "locale": loc,
                        "consent_ai_granted": True,
                        "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
                    },
                )
                self.assertEqual(res.status_code, 200)
                body = res.json()
                self.assertEqual(body["status"], "needs_clarification")
                self.assertEqual(extract_vnd_integers(body["answer"]), set())
                example_lines = [
                    line for line in body["answer"].splitlines() if line.strip().startswith("- ")
                ]
                self.assertEqual(len(example_lines), 3)

        # Normalized period query end-to-end uses November range
        res_nov = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-nov",
                "question": "dt t11",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(res_nov.status_code, 200)
        nov_body = res_nov.json()
        self.assertEqual(nov_body["status"], "answered")
        self.assertEqual(nov_body["filters_used"]["period_from"], "2026-11-01")
        self.assertEqual(nov_body["filters_used"]["period_to"], "2026-11-30")

    def test_root_cause_filter_collision_guards(self) -> None:
        no_rc_cases: tuple[str, ...] = (
            "Mức thu trung bình của các giao dịch bất thường",
            "muc thu trung binh cua cac giao dich bat thuong",
            "Kiểm tra thiếu sót trong các giao dịch bất thường",
            "kiem tra thieu sot trong cac giao dich bat thuong",
        )
        for question in no_rc_cases:
            with self.subTest(question=question):
                ctx = _make_query(question)
                self.assertEqual(_classify_intent(ctx), "anomaly_query")
                filters = _extract_anomaly_filters(ctx)
                self.assertIsNone(filters["root_cause_code"])

        positive_rc_cases: tuple[tuple[str, str], ...] = (
            ("Đơn bị thu trùng", "DUPLICATE_CAPTURE"),
            ("don bi thu trung", "DUPLICATE_CAPTURE"),
            ("Khách trả thiếu tiền", "PARTIAL_PAYMENT"),
            ("khach tra thieu tien", "PARTIAL_PAYMENT"),
        )
        for question, expected_rc in positive_rc_cases:
            with self.subTest(question=question, expected_rc=expected_rc):
                filters = _extract_anomaly_filters(_make_query(question))
                self.assertEqual(filters["root_cause_code"], expected_rc)

    def test_period_guards_for_weekdays_tiers_and_may(self) -> None:
        no_period_cases: tuple[tuple[str, str], ...] = (
            ("Giao dịch bất thường T7 này", "anomaly_query"),
            ("Giao dịch bất thường từ T2 đến T6 tuần này", "anomaly_query"),
            ("order T1 anomalies", "anomaly_query"),
            ("co may don lech", "anomaly_query"),
            ("co may giao dich bat thuong", "anomaly_query"),
            ("May I check anomalies?", "anomaly_query"),
            ("May don lech", "anomaly_query"),
            ("May don bi lech", "anomaly_query"),
            ("May giao dich bi loi", "anomaly_query"),
            ("May we check anomalies?", "anomaly_query"),
            ("doanh thu T2 đến T6", "period_metrics"),
            ("doanh thu T2-T6", "period_metrics"),
            ("doanh thu T7 hôm qua", "period_metrics"),
            ("doanh thu T7, CN", "period_metrics"),
            ("doanh thu T2 vừa rồi", "period_metrics"),
            ("doanh thu T2 toi T6", "period_metrics"),
            ("doanh thu T7 hom qua", "period_metrics"),
            ("doanh thu T7 chu nhat", "period_metrics"),
            ("doanh thu T2 hom nay", "period_metrics"),
            ("doanh thu T2 vua roi", "period_metrics"),
        )
        for question, expected_intent in no_period_cases:
            with self.subTest(question=question):
                ctx = _make_query(question)
                self.assertEqual(_classify_intent(ctx), expected_intent)
                self.assertEqual(_extract_period(ctx), (None, None))
                self.assertFalse(_has_period_attempt(ctx))

        period_found_cases: tuple[tuple[str, str, tuple[str, str]], ...] = (
            ("dt t11", "period_metrics", ("2026-11-01", "2026-11-30")),
            ("dt t11/2025", "period_metrics", ("2025-11-01", "2025-11-30")),
            ("dt t9", "period_metrics", ("2026-09-01", "2026-09-30")),
            ("dt t3", "period_metrics", ("2026-03-01", "2026-03-31")),
            ("doanh thu t9/2026", "period_metrics", ("2026-09-01", "2026-09-30")),
            ("revenue in May", "period_metrics", ("2026-05-01", "2026-05-31")),
            ("May 2025 revenue", "period_metrics", ("2025-05-01", "2025-05-31")),
            ("Show revenue May", "period_metrics", ("2026-05-01", "2026-05-31")),
            ("May revenue", "period_metrics", ("2026-05-01", "2026-05-31")),
        )
        for question, expected_intent, expected_range in period_found_cases:
            with self.subTest(question=question):
                ctx = _make_query(question)
                self.assertEqual(_classify_intent(ctx), expected_intent)
                self.assertEqual(_extract_period(ctx), expected_range)
                self.assertTrue(_has_period_attempt(ctx))

    def test_draft_type_stays_claim_without_ghi_so_false_positive(self) -> None:
        cases: tuple[tuple[str, int, bool, str], ...] = (
            ("Soạn nháp và ghi số tiền lệch cho đơn này", 500_000, False, "claim"),
            ("dien nhap, ghi so tien lech", 500_000, False, "claim"),
            ("dien nhap but toan", 500_000, False, "journal"),
        )
        for question, exposure_vnd, changes_books, expected_draft in cases:
            with self.subTest(question=question, expected_draft=expected_draft):
                self.assertEqual(_classify_intent(_make_query(question)), "prefill_draft")
                self.assertEqual(
                    _detect_draft_type(question, exposure_vnd, changes_books),
                    expected_draft,
                )

    def test_accent_collision_clarify_greeting_and_new_intents(self) -> None:
        cases: tuple[tuple[str, str], ...] = (
            # Accent-collision guards -> clarify
            ("Cách tính lãi vay", "out_of_scope"),
            ("bạn nhập dữ liệu kiểu gì", "clarify"),
            ("đóng tiền điện", "clarify"),
            ("tiện thể văn phòng ở đâu", "out_of_scope"),
            ("thu trung bình mỗi ngày", "clarify"),
            # Greetings & bn/comma/identity phrases
            ("bn lam dc gi", "greeting"),
            ("chao bn", "greeting"),
            ("hi, dosana", "greeting"),
            ("chào, bạn", "greeting"),
            ("bạn được ai tạo ra", "greeting"),
            ("bạn được tạo bởi ai", "greeting"),
            ("ban duoc ai tao ra", "greeting"),
            ("ai tạo ra bạn", "greeting"),
            ("bạn do ai tạo ra", "greeting"),
            ("ai làm ra bạn", "greeting"),
            ("bạn tên gì", "greeting"),
            ("bạn tên là gì", "greeting"),
            ("bạn có thể làm được gì", "greeting"),
            ("bạn biết làm gì", "greeting"),
            ("who made you", "greeting"),
            ("help", "greeting"),
            ("Help?", "greeting"),
            ("help me", "clarify"),
            ("help me check anomalies", "anomaly_query"),
            # Mixed accented/unaccented typing
            ("giao dịch that thuong", "anomaly_query"),
            # New period_metrics & anomaly_query phrases + payout consistency
            ("ai đang giữ tiền của tôi", "period_metrics"),
            ("ai đang giữ tiền", "period_metrics"),
            ("ai giữ tiền", "period_metrics"),
            ("payout qua han", "period_metrics"),
            ("payout quá hạn", "period_metrics"),
            ("show me errors", "anomaly_query"),
            ("list wrong orders", "anomaly_query"),
            ("any failed orders", "anomaly_query"),
        )
        for question, expected_intent in cases:
            with self.subTest(question=question, expected=expected_intent):
                self.assertEqual(_classify_intent(_make_query(question)), expected_intent)

    def test_page_context_order_id_runs_second_pass_before_order_explain(self) -> None:
        cases: tuple[tuple[str, str], ...] = (
            ("xin chào", "greeting"),
            ("cảm ơn bạn", "greeting"),
            ("co bao nhieu don lech", "anomaly_query"),
            ("Đã khớp được bao nhiêu tiền?", "period_metrics"),
            ("vì sao", "order_explain"),
            ("chi tiết", "order_explain"),
            ("đơn đó thì sao", "order_explain"),
            ("ok", "clarify"),
            ("thời tiết hôm nay", "out_of_scope"),
        )
        for question, expected_intent in cases:
            with self.subTest(question=question, expected=expected_intent):
                ctx = _make_query(question, screen_id="SC-3", order_id="ORD-00373")
                self.assertEqual(_classify_intent(ctx), expected_intent)

    def test_order_context_from_page_or_history_overrides_single_order_followups(self) -> None:
        history_with_order = (
            ConversationTurn(
                role="user",
                content="Xem đơn ORD-00373",
                merchant_id="MCH-018",
                order_id="ORD-00373",
            ),
        )
        order_followup_cases: tuple[tuple[str, str], ...] = (
            ("sao bị lệch tiền vậy", "anomaly_query"),
            ("bị lệch bao nhiêu", "anomaly_query"),
            ("nó bị lệch bao nhiêu tiền", "anomaly_query"),
            ("đơn hàng bị lệch bao nhiêu", "anomaly_query"),
            ("lệch tiền là do đâu", "anomaly_query"),
            ("đơn bị lỗi gì", "anomaly_query"),
            ("sao đơn bị lỗi", "anomaly_query"),
            ("chưa khớp chỗ nào", "anomaly_query"),
            ("không khớp ở đâu", "anomaly_query"),
            ("cần xử lý thế nào", "anomaly_query"),
            ("bị trừ tiền hai lần à", "anomaly_query"),
            ("tiền đang ở đâu", "period_metrics"),
            ("tiền của đơn đang ở đâu", "period_metrics"),
            ("dòng tiền của đơn", "period_metrics"),
            ("ai đang giữ tiền", "period_metrics"),
        )
        for question, expected_without_order in order_followup_cases:
            with self.subTest(scope="page_context", question=question):
                ctx = _make_query(question, screen_id="SC-3", order_id="ORD-00373")
                self.assertEqual(_classify_intent(ctx), "order_explain")
            with self.subTest(scope="history", question=question):
                ctx = _make_query(question, history=history_with_order)
                self.assertEqual(_classify_intent(ctx), "order_explain")
            with self.subTest(scope="no_order", question=question):
                ctx = _make_query(question)
                self.assertEqual(_classify_intent(ctx), expected_without_order)

        shop_wide_cases: tuple[tuple[str, str], ...] = (
            ("co bao nhieu don lech", "anomaly_query"),
            ("don shopee nao bi lech", "anomaly_query"),
            ("danh sách đơn lỗi", "anomaly_query"),
            ("mấy giao dịch bị lỗi", "anomaly_query"),
            ("liệt kê đơn bị lệch", "anomaly_query"),
            ("tất cả đơn lỗi", "anomaly_query"),
            ("kênh shopee bị lệch bao nhiêu", "anomaly_query"),
            ("tỷ lệ khớp bao nhiêu", "period_metrics"),
            ("giao dich shopee nao bi lech", "anomaly_query"),
            ("t11 bán đc bn", "period_metrics"),
        )
        for question, expected_intent in shop_wide_cases:
            with self.subTest(scope="page_context", question=question):
                ctx = _make_query(question, screen_id="SC-3", order_id="ORD-00373")
                self.assertEqual(_classify_intent(ctx), expected_intent)
            with self.subTest(scope="history", question=question):
                ctx = _make_query(question, history=history_with_order)
                self.assertEqual(_classify_intent(ctx), expected_intent)
            with self.subTest(scope="no_order", question=question):
                ctx = _make_query(question)
                self.assertEqual(_classify_intent(ctx), expected_intent)

    def test_detect_response_locale_for_unaccented_vi_and_english(self) -> None:
        cases: tuple[tuple[str, Locale, Locale], ...] = (
            ("phi vpbank la bao nhieu", "vi", "vi"),
            ("co bao nhieu don lech", "vi", "vi"),
            ("don shopee nao bi lech", "vi", "vi"),
            ("Why is order ORD-00373 discrepant?", "vi", "en"),
            ("Recommend VPBank fee schedule", "vi", "en"),
            ("List wrong orders", "vi", "en"),
            ("How much revenue from Giao Hang Tiet Kiem?", "vi", "en"),
            ("Is the Giao Hang Nhanh order late?", "vi", "en"),
            ("Show orders for merchant Hoan Kiem", "vi", "en"),
        )
        for question, requested, expected in cases:
            with self.subTest(question=question, requested=requested):
                self.assertEqual(detect_response_locale(question, requested), expected)

    def test_order_context_sticky_guard_and_followup_cues(self) -> None:
        history_with_order = (
            ConversationTurn(
                role="user",
                content="Xem đơn ORD-00373",
                merchant_id="MCH-018",
                order_id="ORD-00373",
            ),
        )
        non_order_cases: tuple[tuple[str, str], ...] = (
            ("thời tiết hôm nay", "out_of_scope"),
            ("thoi tiet hom nay", "clarify"),
            ("cà phê ngon không", "out_of_scope"),
            ("ok", "clarify"),
            ("what do you eat?", "out_of_scope"),
            ("cảm ơn bạn", "greeting"),
            ("cam on ban", "greeting"),
            ("thanks", "greeting"),
            ("Đã khớp được bao nhiêu tiền?", "period_metrics"),
            ("da khop duoc bao nhieu tien", "period_metrics"),
            ("Tổng tiền đang chờ về", "period_metrics"),
            ("tong tien dang cho ve", "period_metrics"),
            ("how many orders are in transit?", "period_metrics"),
        )
        for question, expected_intent in non_order_cases:
            for scope_name, ctx in (
                ("page_context", _make_query(question, screen_id="SC-3", order_id="ORD-00373")),
                ("history", _make_query(question, history=history_with_order)),
            ):
                with self.subTest(scope=scope_name, question=question):
                    self.assertEqual(_classify_intent(ctx), expected_intent)

        followup_cue_cases: tuple[str, ...] = (
            "đơn đó",
            "don do",
            "cái này",
            "cai nay",
            "nó sao rồi",
            "no sao roi",
            "thì sao",
            "thi sao",
            "chi tiết",
            "chi tiet",
            "tell me about it",
            "what about that",
            "this one",
            "more",
        )
        for question in followup_cue_cases:
            for scope_name, ctx in (
                ("page_context", _make_query(question, screen_id="SC-3", order_id="ORD-00373")),
                ("history", _make_query(question, history=history_with_order)),
            ):
                with self.subTest(scope=scope_name, question=question):
                    self.assertEqual(_classify_intent(ctx), "order_explain")

        # Explicit target_context.order_id always routes to order_explain
        ctx_target = _make_query(
            "xem giúp mình",
            target_context=TargetContext(order_id="ORD-00373"),
        )
        self.assertEqual(_classify_intent(ctx_target), "order_explain")

    def test_thanks_messages_get_short_polite_greeting_reply(self) -> None:
        client = self._build_client()
        cases: tuple[tuple[str, Locale, str | None], ...] = (
            ("cảm ơn", "vi", None),
            ("cảm ơn bạn", "vi", "ORD-00373"),
            ("cam on nhieu", "vi", "ORD-00373"),
            ("thanks", "en", None),
            ("thank you", "en", "ORD-00373"),
        )
        for question, loc, open_order_id in cases:
            with self.subTest(question=question, locale=loc, order_id=open_order_id):
                page_ctx: dict[str, Any] = {"screen_id": "SC-3" if open_order_id else "SC-1", "merchant_id": "MCH-018"}
                if open_order_id:
                    page_ctx["order_id"] = open_order_id
                res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": f"thread-thanks-{question}",
                        "question": question,
                        "locale": loc,
                        "consent_ai_granted": True,
                        "page_context": page_ctx,
                    },
                )
                self.assertEqual(res.status_code, 200)
                body = res.json()
                self.assertEqual(body["status"], "answered")
                self.assertEqual(body["facts"].get("intent"), "greeting")
                self.assertIsNone(re.search(r"\d", body["answer"]))
                if loc == "en":
                    self.assertIn("welcome", body["answer"].lower())
                else:
                    self.assertIn("không có gì", body["answer"].lower())

    def test_shop_wide_money_and_count_questions_end_to_end(self) -> None:
        client = self._build_client()
        for open_order_id in (None, "ORD-00373"):
            page_ctx: dict[str, Any] = {
                "screen_id": "SC-3" if open_order_id else "SC-1",
                "merchant_id": "MCH-018",
            }
            if open_order_id:
                page_ctx["order_id"] = open_order_id

            # 1. Matched money (accented & unaccented)
            for q in ("Đã khớp được bao nhiêu tiền?", "da khop duoc bao nhieu tien"):
                with self.subTest(question=q, order_id=open_order_id):
                    res = client.post(
                        "/v1/assistant/query",
                        json={
                            "thread_id": f"thread-matched-{open_order_id}",
                            "question": q,
                            "consent_ai_granted": True,
                            "page_context": page_ctx,
                        },
                    )
                    self.assertEqual(res.status_code, 200)
                    body = res.json()
                    self.assertEqual(body["status"], "answered")
                    self.assertEqual(body["facts"].get("matched_vnd"), 135_000_000)
                    self.assertIn("135.000.000 ₫", body["answer"])

            # 2. In-transit money (accented & unaccented)
            for q in ("Tổng tiền đang chờ về", "tong tien dang cho ve"):
                with self.subTest(question=q, order_id=open_order_id):
                    res = client.post(
                        "/v1/assistant/query",
                        json={
                            "thread_id": f"thread-transit-vnd-{open_order_id}",
                            "question": q,
                            "consent_ai_granted": True,
                            "page_context": page_ctx,
                        },
                    )
                    self.assertEqual(res.status_code, 200)
                    body = res.json()
                    self.assertEqual(body["status"], "answered")
                    self.assertEqual(body["facts"].get("in_transit_vnd"), 8_000_000)
                    self.assertIn("8.000.000 ₫", body["answer"])

            # 3. In-transit order count (EN)
            with self.subTest(question="how many orders are in transit?", order_id=open_order_id):
                res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": f"thread-transit-cnt-{open_order_id}",
                        "question": "how many orders are in transit?",
                        "consent_ai_granted": True,
                        "page_context": page_ctx,
                    },
                )
                self.assertEqual(res.status_code, 200)
                body = res.json()
                self.assertEqual(body["status"], "answered")
                self.assertEqual(body["facts"].get("in_transit_orders"), 3)
                self.assertIn("3 orders", body["answer"])

        # Never invent matched_vnd when tool gateway does not provide it
        class _MinimalSummaryGateway(_StubToolGateway):
            def get_anomaly_summary(self, merchant_id: str, **kwargs: Any) -> dict[str, Any] | None:
                base = super().get_anomaly_summary(merchant_id, **kwargs)
                assert base is not None
                base.pop("matched_vnd", None)
                base.pop("matched_orders", None)
                return base

        min_cfg = AiConfig.from_env(env_file=None, environ={"AI_PROVIDER": "mock"})
        min_client = TestClient(
            create_app(container=build_ai_container(config=min_cfg, tool_gateway=_MinimalSummaryGateway()))
        )
        res_min = min_client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-no-invent",
                "question": "Đã khớp được bao nhiêu tiền?",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(res_min.status_code, 200)
        min_body = res_min.json()
        self.assertIn("matched_vnd", min_body["facts"])
        self.assertIsNone(min_body["facts"]["matched_vnd"])
        self.assertIn("matched_orders", min_body["facts"])
        self.assertIsNone(min_body["facts"]["matched_orders"])
        self.assertNotIn("135.000.000", min_body["answer"])

    def test_time_ranges_table_driven_and_formatted_period_and_apply_filter(self) -> None:
        def _query_as_of(question: str, as_of: str) -> AssistantQueryContext:
            return AssistantQueryContext(
                thread_id="thread-time-range",
                question=question,
                page_context=PageContext(
                    screen_id="SC-1",
                    merchant_id="MCH-018",
                    as_of_date=as_of,
                ),
                consent=ConsentContext(consent_ai_granted=True, consent_vpbank_granted=True),
            )

        # Table-driven relative & quarter time ranges (2026-12-02 = Wednesday; 2026-01-05 = Monday)
        cases: tuple[tuple[str, str, tuple[str | None, str | None]], ...] = (
            ("doanh thu hôm qua", "2026-12-02", ("2026-12-01", "2026-12-01")),
            ("doanh thu hom qua", "2026-12-02", ("2026-12-01", "2026-12-01")),
            ("yesterday revenue", "2026-12-02", ("2026-12-01", "2026-12-01")),
            ("doanh thu hôm nay", "2026-12-02", ("2026-12-02", "2026-12-02")),
            ("doanh thu hom nay", "2026-12-02", ("2026-12-02", "2026-12-02")),
            ("today revenue", "2026-12-02", ("2026-12-02", "2026-12-02")),
            ("doanh thu tuần này", "2026-12-02", ("2026-11-30", "2026-12-06")),
            ("doanh thu tuan nay", "2026-12-02", ("2026-11-30", "2026-12-06")),
            ("this week revenue", "2026-12-02", ("2026-11-30", "2026-12-06")),
            ("doanh thu tuần trước", "2026-12-02", ("2026-11-23", "2026-11-29")),
            ("doanh thu tuan truoc", "2026-12-02", ("2026-11-23", "2026-11-29")),
            ("last week revenue", "2026-12-02", ("2026-11-23", "2026-11-29")),
            ("doanh thu tháng này", "2026-12-02", ("2026-12-01", "2026-12-31")),
            ("doanh thu thang nay", "2026-12-02", ("2026-12-01", "2026-12-31")),
            ("this month revenue", "2026-12-02", ("2026-12-01", "2026-12-31")),
            ("doanh thu tháng trước", "2026-12-02", ("2026-11-01", "2026-11-30")),
            ("doanh thu thang truoc", "2026-12-02", ("2026-11-01", "2026-11-30")),
            ("last month revenue", "2026-12-02", ("2026-11-01", "2026-11-30")),
            ("doanh thu quý 1", "2026-12-02", ("2026-01-01", "2026-03-31")),
            ("doanh thu quy 2", "2026-12-02", ("2026-04-01", "2026-06-30")),
            ("Q3 revenue", "2026-12-02", ("2026-07-01", "2026-09-30")),
            ("q4 revenue", "2026-12-02", ("2026-10-01", "2026-12-31")),
            ("quý 2/2025 doanh thu", "2026-12-02", ("2025-04-01", "2025-06-30")),
            ("Q1 2025 revenue", "2026-12-02", ("2025-01-01", "2025-03-31")),
            # Year-boundary rollovers (2026-01-05 is Monday)
            ("tuần trước doanh thu", "2026-01-05", ("2025-12-29", "2026-01-04")),
            ("tháng trước doanh thu", "2026-01-05", ("2025-12-01", "2025-12-31")),
            # Unresolvable weekday range & May modal guard
            ("doanh thu từ T2 đến T6", "2026-12-02", (None, None)),
            ("May I check revenue?", "2026-12-02", (None, None)),
            ("revenue in May", "2026-12-02", ("2026-05-01", "2026-05-31")),
        )
        for question, as_of, expected_range in cases:
            with self.subTest(question=question, as_of=as_of):
                self.assertEqual(_extract_period(_query_as_of(question, as_of)), expected_range)

        client = self._build_client()

        # period_metrics states period as dd/mm/yyyy - dd/mm/yyyy
        res_pm = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-pm-q3",
                "question": "Doanh thu quý 3 thế nào?",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018", "as_of_date": "2026-12-02"},
            },
        )
        self.assertEqual(res_pm.status_code, 200)
        pm_body = res_pm.json()
        self.assertEqual(pm_body["filters_used"]["period_from"], "2026-07-01")
        self.assertEqual(pm_body["filters_used"]["period_to"], "2026-09-30")
        self.assertIn("01/07/2026 - 30/09/2026", pm_body["answer"])

        # anomaly_query states period as dd/mm/yyyy - dd/mm/yyyy AND puts ISO period in apply_filter.params
        res_an = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-an-lw",
                "question": "Tuần trước có bao nhiêu đơn lệch?",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-018", "as_of_date": "2026-12-02"},
            },
        )
        self.assertEqual(res_an.status_code, 200)
        an_body = res_an.json()
        self.assertIn("23/11/2026 - 29/11/2026", an_body["answer"])
        an_filter = next(a for a in an_body["ui_actions"] if a["type"] == "apply_filter")
        self.assertEqual(an_filter["params"]["period_from"], "2026-11-23")
        self.assertEqual(an_filter["params"]["period_to"], "2026-11-29")

        # case_stats states period as dd/mm/yyyy - dd/mm/yyyy AND puts ISO period in apply_filter.params
        res_cs = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-cs-lm",
                "question": "Tháng trước có bao nhiêu hồ sơ mới?",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-018", "as_of_date": "2026-12-02"},
            },
        )
        self.assertEqual(res_cs.status_code, 200)
        cs_body = res_cs.json()
        self.assertIn("01/11/2026 - 30/11/2026", cs_body["answer"])
        cs_filter = next(a for a in cs_body["ui_actions"] if a["type"] == "apply_filter")
        self.assertEqual(cs_filter["params"]["period_from"], "2026-11-01")
        self.assertEqual(cs_filter["params"]["period_to"], "2026-11-30")

        # Unresolvable range says so and names the period actually used
        res_unres = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-unres-pm",
                "question": "Doanh thu từ T2 đến T6 bao nhiêu?",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018", "as_of_date": "2026-12-02"},
            },
        )
        self.assertEqual(res_unres.status_code, 200)
        unres_body = res_unres.json()
        self.assertEqual(unres_body["status"], "answered")
        self.assertIn("chưa thể xác định", unres_body["answer"].lower())
        self.assertIn("02/12/2026", unres_body["answer"])

        res_unres_cs = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-unres-cs",
                "question": "Từ T2 đến T6 có bao nhiêu hồ sơ mới?",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-018", "as_of_date": "2026-12-02"},
            },
        )
        self.assertEqual(res_unres_cs.status_code, 200)
        unres_cs_body = res_unres_cs.json()
        self.assertEqual(unres_cs_body["status"], "answered")
        self.assertIn("chưa thể xác định", unres_cs_body["answer"].lower())
        self.assertIn("01/11/2026 - 30/11/2026", unres_cs_body["answer"])

    def test_review_fixes_order_context_precedence_and_narrowed_cues(self) -> None:
        history_with_order = (
            ConversationTurn(
                role="user",
                content="Xem đơn ORD-00373",
                merchant_id="MCH-018",
                order_id="ORD-00373",
            ),
        )

        def _open_order_contexts(question: str) -> tuple[tuple[str, AssistantQueryContext], ...]:
            return (
                ("page_context", _make_query(question, screen_id="SC-3", order_id="ORD-00373")),
                ("history", _make_query(question, history=history_with_order)),
            )

        # Point 1c: must explain the open order (accented, unaccented & English)
        must_explain_cases: tuple[str, ...] = (
            "nó đã khớp chưa?",
            "no da khop chua?",
            "đơn đã khớp chưa",
            "don da khop chua",
            "tiền của nó đang về chưa?",
            "tien cua no dang ve chua?",
            "Is it in transit?",
            "is that order in transit?",
            "tổng tiền của đơn là bao nhiêu",
            "tong tien cua don la bao nhieu",
            "Cảm ơn, thế nó bị gì?",
            "Cam on, the no bi gi?",
            "the no da khop chua?",
            "the no lech bao nhieu?",
            "Cảm ơn. Chi tiết hơn?",
            "Cam on. Chi tiet hon?",
        )
        for question in must_explain_cases:
            for scope_name, ctx in _open_order_contexts(question):
                with self.subTest(group="must_explain", scope=scope_name, question=question):
                    self.assertEqual(_classify_intent(ctx), "order_explain")

        # Point 1a: explicit order ID beats open order
        for scope_name, ctx in _open_order_contexts("đơn ORD-00047 đã khớp chưa?"):
            with self.subTest(group="explicit_id", scope=scope_name):
                self.assertEqual(_classify_intent(ctx), "order_explain")
                self.assertEqual(_resolve_target_order_id(ctx), "ORD-00047")

        # Point 1b & 1d: must stay shop-wide
        must_stay_shop_wide: tuple[tuple[str, str], ...] = (
            ("tiền đã khớp được bao nhiêu", "period_metrics"),
            ("tien da khop duoc bao nhieu", "period_metrics"),
            ("bao nhiêu đơn đang về", "period_metrics"),
            ("bao nhieu don dang ve", "period_metrics"),
        )
        for question, expected_intent in must_stay_shop_wide:
            for scope_name, ctx in _open_order_contexts(question):
                with self.subTest(group="shop_wide", scope=scope_name, question=question):
                    self.assertEqual(_classify_intent(ctx), expected_intent)

        # Point 2: must NOT return the open order
        must_not_return_order: tuple[str, ...] = (
            "thời tiết tuần này thế nào",
            "thoi tiet tuan nay the nao",
            "Tuần này thế nào?",
            "Tuan nay the nao?",
            "is it raining today?",
            "that's all",
            "no",
            "no more",
            "no problem",
            "no idea",
            "ai no tien toi",
            "Nội dung bài hát này là gì",
            "Noi dung bai hat nay la gi",
        )
        for question in must_not_return_order:
            for scope_name, ctx in _open_order_contexts(question):
                with self.subTest(group="not_order", scope=scope_name, question=question):
                    self.assertNotEqual(_classify_intent(ctx), "order_explain")

        # Point 2: thanks alone, "appreciate it", and "thank you for that" get the thanks reply
        client = self._build_client()
        thanks_cases: tuple[tuple[str, Locale], ...] = (
            ("Cảm ơn", "vi"),
            ("appreciate it", "en"),
            ("thank you for that", "en"),
        )
        for question, loc in thanks_cases:
            for scope_name, payload_extra in (
                ("no_order", {"page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"}}),
                (
                    "page_context",
                    {
                        "page_context": {
                            "screen_id": "SC-3",
                            "merchant_id": "MCH-018",
                            "order_id": "ORD-00373",
                        }
                    },
                ),
                (
                    "history",
                    {
                        "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
                        "history": [
                            {
                                "role": "user",
                                "content": "Xem đơn ORD-00373",
                                "merchant_id": "MCH-018",
                                "order_id": "ORD-00373",
                            }
                        ],
                    },
                ),
            ):
                with self.subTest(group="thanks", scope=scope_name, question=question):
                    res = client.post(
                        "/v1/assistant/query",
                        json={
                            "thread_id": f"thread-thanks-4e-{scope_name}-{question}",
                            "question": question,
                            "locale": loc,
                            "consent_ai_granted": True,
                            **payload_extra,
                        },
                    )
                    self.assertEqual(res.status_code, 200)
                    body = res.json()
                    self.assertEqual(body["status"], "answered")
                    self.assertEqual(body["facts"].get("intent"), "greeting")
                    self.assertIsNone(re.search(r"\d", body["answer"]))
                    if loc == "en":
                        self.assertIn("welcome", body["answer"].lower())
                    else:
                        self.assertIn("không có gì", body["answer"].lower())

    def test_review_fixes_basic_anomaly_questions_and_order_list_action(self) -> None:
        client = self._build_client()

        anomaly_cases: tuple[tuple[str, str, tuple[str | None, str | None], bool], ...] = (
            ("có đơn nào lệch không", "2026-12-02", (None, None), False),
            ("hom qua co don nao lech khong", "2026-12-02", ("2026-12-01", "2026-12-01"), False),
            ("hom qua co don nao lech khong", "2026-01-01", ("2025-12-31", "2025-12-31"), False),
            ("hôm nay có đơn nào lệch", "2026-12-02", ("2026-12-02", "2026-12-02"), False),
            ("hôm nay có đơn nào lệch", "2026-01-01", ("2026-01-01", "2026-01-01"), False),
            ("không có đơn nào lệch à", "2026-12-02", (None, None), False),
            ("từ thứ 2 đến giờ có gì lệch", "2026-12-02", (None, None), True),
            ("t2-t6 có đơn nào lệch", "2026-12-02", (None, None), True),
        )
        for question, as_of, expected_period, expect_unresolved in anomaly_cases:
            with self.subTest(question=question, as_of=as_of):
                res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": f"thread-basic-anom-{as_of}",
                        "question": question,
                        "consent_ai_granted": True,
                        "page_context": {
                            "screen_id": "SC-2",
                            "merchant_id": "MCH-018",
                            "as_of_date": as_of,
                        },
                    },
                )
                self.assertEqual(res.status_code, 200)
                body = res.json()
                self.assertEqual(body["status"], "answered")
                self.assertIn("total_anomalies", body["facts"])
                self.assertEqual(body["filters_used"].get("period_from"), expected_period[0])
                self.assertEqual(body["filters_used"].get("period_to"), expected_period[1])
                if expect_unresolved:
                    self.assertIn("chưa thể xác định", body["answer"].lower())
                else:
                    self.assertNotIn("chưa thể xác định", body["answer"].lower())

        # "cho tôi xem danh sách đơn" -> anomaly summary with button opening orders screen (SC-2)
        for q in ("cho tôi xem danh sách đơn", "cho toi xem danh sach don"):
            with self.subTest(question=q):
                res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": "thread-list-orders",
                        "question": q,
                        "consent_ai_granted": True,
                        "page_context": {
                            "screen_id": "SC-1",
                            "merchant_id": "MCH-018",
                            "as_of_date": "2026-12-02",
                        },
                    },
                )
                self.assertEqual(res.status_code, 200)
                body = res.json()
                self.assertEqual(body["status"], "answered")
                self.assertTrue(
                    any(
                        a["type"] in ("apply_filter", "navigate")
                        and a["params"].get("screen_id") == "SC-2"
                        for a in body["ui_actions"]
                    ),
                    f"Expected SC-2 action in {body['ui_actions']}",
                )

    def test_review_fixes_time_ranges_2026_12_02_and_2026_01_01_and_unresolved(self) -> None:
        def _query_as_of(question: str, as_of: str) -> AssistantQueryContext:
            return AssistantQueryContext(
                thread_id="thread-time-4e",
                question=question,
                page_context=PageContext(
                    screen_id="SC-1",
                    merchant_id="MCH-018",
                    as_of_date=as_of,
                ),
                consent=ConsentContext(consent_ai_granted=True, consent_vpbank_granted=True),
            )

        resolved_cases: tuple[tuple[str, str, tuple[str, str]], ...] = (
            # Single dates (as of 2026-12-02 and 2026-01-01)
            ("doanh thu 28/11", "2026-12-02", ("2026-11-28", "2026-11-28")),
            ("doanh thu 28/11", "2026-01-01", ("2025-11-28", "2025-11-28")),
            ("doanh thu 28/11/2026", "2026-12-02", ("2026-11-28", "2026-11-28")),
            ("doanh thu 2026-11-28", "2026-12-02", ("2026-11-28", "2026-11-28")),
            ("doanh thu ngày 28/11", "2026-12-02", ("2026-11-28", "2026-11-28")),
            ("doanh thu ngay 28/11", "2026-01-01", ("2025-11-28", "2025-11-28")),
            # Last N days (inclusive ending on as-of date)
            ("doanh thu 7 ngày qua", "2026-12-02", ("2026-11-26", "2026-12-02")),
            ("doanh thu 7 ngày gần đây", "2026-12-02", ("2026-11-26", "2026-12-02")),
            ("doanh thu 7 ngay gan day", "2026-01-01", ("2025-12-26", "2026-01-01")),
            ("tiền thu 7 ngày qua", "2026-12-02", ("2026-11-26", "2026-12-02")),
            ("tiền thu 7 ngày qua", "2026-01-01", ("2025-12-26", "2026-01-01")),
            ("last 7 days revenue", "2026-12-02", ("2026-11-26", "2026-12-02")),
            ("last 7 days revenue", "2026-01-01", ("2025-12-26", "2026-01-01")),
            # Relative quarters
            ("doanh thu quý này", "2026-12-02", ("2026-10-01", "2026-12-31")),
            ("doanh thu quy nay", "2026-01-01", ("2026-01-01", "2026-03-31")),
            ("this quarter revenue", "2026-12-02", ("2026-10-01", "2026-12-31")),
            ("doanh thu quý trước", "2026-12-02", ("2026-07-01", "2026-09-30")),
            ("doanh thu quy truoc", "2026-01-01", ("2025-10-01", "2025-12-31")),
            ("last quarter revenue", "2026-01-01", ("2025-10-01", "2025-12-31")),
            # Years
            ("doanh thu năm nay", "2026-12-02", ("2026-01-01", "2026-12-31")),
            ("this year revenue", "2026-01-01", ("2026-01-01", "2026-12-31")),
            ("doanh thu năm 2026", "2026-12-02", ("2026-01-01", "2026-12-31")),
            ("doanh thu nam 2026", "2026-01-01", ("2026-01-01", "2026-12-31")),
            # Day before yesterday
            ("doanh thu hôm kia", "2026-12-02", ("2026-11-30", "2026-11-30")),
            ("doanh thu hom kia", "2026-01-01", ("2025-12-30", "2025-12-30")),
            # Compound ranges
            ("doanh thu từ 28/11 đến nay", "2026-12-02", ("2026-11-28", "2026-12-02")),
            ("doanh thu từ 28/11 đến nay", "2026-01-01", ("2025-11-28", "2026-01-01")),
            ("doanh thu từ hôm qua đến hôm nay", "2026-12-02", ("2026-12-01", "2026-12-02")),
            ("doanh thu tu hom qua den hom nay", "2026-01-01", ("2025-12-31", "2026-01-01")),
            ("doanh thu từ tháng 10 đến tháng 11", "2026-12-02", ("2026-10-01", "2026-11-30")),
            ("doanh thu tu thang 10 den thang 11", "2026-01-01", ("2025-10-01", "2025-11-30")),
            # Past-year rollover & year-crossing range
            ("doanh thu tháng 12", "2026-01-01", ("2025-12-01", "2025-12-31")),
            ("doanh thu quý 4", "2026-01-01", ("2025-10-01", "2025-12-31")),
            ("doanh thu từ 31/12 đến 2/1", "2026-12-02", ("2025-12-31", "2026-01-02")),
            ("doanh thu từ 31/12 đến 2/1", "2026-01-01", ("2025-12-31", "2026-01-02")),
        )
        for question, as_of, expected_range in resolved_cases:
            with self.subTest(group="resolved", question=question, as_of=as_of):
                ctx = _query_as_of(question, as_of)
                self.assertEqual(_extract_period(ctx, as_of_date=as_of), expected_range)
                self.assertFalse(_has_unresolved_time_range(question, as_of_date=as_of))

        unresolved_expressions: tuple[str, ...] = (
            "quý 3 và quý 4",
            "so sánh tháng này với tháng trước",
            "tuần trước nữa",
            "thứ hai tuần trước",
            "tháng này năm ngoái",
            "tuần tới",
            "tuần 48",
            "last monday",
            "từ thứ 2 đến giờ",
            "t2-t6",
        )
        client = self._build_client()
        for expr in unresolved_expressions:
            for as_of in ("2026-12-02", "2026-01-01"):
                with self.subTest(group="unresolved_helper", expr=expr, as_of=as_of):
                    ctx = _query_as_of(f"doanh thu {expr}", as_of)
                    self.assertEqual(_extract_period(ctx, as_of_date=as_of), (None, None))
                    self.assertFalse(_has_period_attempt(ctx))
                    self.assertTrue(_has_unresolved_time_range(f"doanh thu {expr}", as_of_date=as_of))

            # Verify unresolved note in period_metrics, anomaly_query, and case_stats (no partial range)
            for intent_kind, q_text in (
                ("period_metrics", f"doanh thu {expr}"),
                ("anomaly_query", f"{expr} có đơn nào lệch không"),
                ("case_stats", f"{expr} có bao nhiêu hồ sơ mới?"),
            ):
                with self.subTest(group="unresolved_e2e", intent_kind=intent_kind, expr=expr):
                    res = client.post(
                        "/v1/assistant/query",
                        json={
                            "thread_id": f"thread-unres-{intent_kind}-{expr}",
                            "question": q_text,
                            "consent_ai_granted": True,
                            "page_context": {
                                "screen_id": "SC-2",
                                "merchant_id": "MCH-018",
                                "as_of_date": "2026-12-02",
                            },
                        },
                    )
                    self.assertEqual(res.status_code, 200)
                    body = res.json()
                    self.assertEqual(body["status"], "answered")
                    ans_lower = body["answer"].lower()
                    self.assertTrue(
                        "chưa thể xác định" in ans_lower or "could not resolve" in ans_lower,
                        f"Missing unresolved-range note for {q_text!r}: {body['answer']}",
                    )
                    if intent_kind == "case_stats":
                        self.assertIn("01/11/2026 - 30/11/2026", body["answer"])
                    else:
                        self.assertIn("02/12/2026", body["answer"])

        # Explicit weekday vs revenue/collection "thu" disambiguation
        weekday_unresolved_questions: tuple[str, ...] = (
            "thứ 7 có đơn nào lệch",
            "thu 7 co don nao lech",
            "doanh thu thứ 7",
            "doanh thu thu 7",
        )
        for q_text in weekday_unresolved_questions:
            with self.subTest(group="weekday_unresolved", question=q_text):
                ctx = _query_as_of(q_text, "2026-12-02")
                self.assertEqual(_extract_period(ctx, as_of_date="2026-12-02"), (None, None))
                self.assertFalse(_has_period_attempt(ctx))
                self.assertTrue(_has_unresolved_time_range(q_text, as_of_date="2026-12-02"))
                res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": f"thread-weekday-{q_text}",
                        "question": q_text,
                        "consent_ai_granted": True,
                        "page_context": {
                            "screen_id": "SC-2",
                            "merchant_id": "MCH-018",
                            "as_of_date": "2026-12-02",
                        },
                    },
                )
                self.assertEqual(res.status_code, 200)
                body = res.json()
                self.assertEqual(body["status"], "answered")
                self.assertIn("chưa thể xác định", body["answer"].lower())
                self.assertIn("02/12/2026", body["answer"])

    def test_time_wording_is_resolved_whole_or_reported(self) -> None:
        nov = ("2026-11-01", "2026-11-30")
        resolved: dict[str, tuple[str, str]] = {
            "doanh thu từ 15/11": ("2026-11-15", "2026-12-02"),
            "doanh thu kể từ ngày 15/11": ("2026-11-15", "2026-12-02"),
            "doanh thu từ tháng 10 đến nay": ("2026-10-01", "2026-12-02"),
            "doanh thu tu quy 3 den nay": ("2026-07-01", "2026-12-02"),
            "doanh thu từ tuần trước đến nay": ("2026-11-23", "2026-12-02"),
            "doanh thu 1/11 - nay": ("2026-11-01", "2026-12-02"),
            "doanh thu từ 15/11 trở đi": ("2026-11-15", "2026-12-02"),
            "revenue since November": ("2026-11-01", "2026-12-02"),
            "revenue from November": nov,
            "doanh thu 1-15/11": ("2026-11-01", "2026-11-15"),
            "doanh thu từ 1 đến 15/11": ("2026-11-01", "2026-11-15"),
            "doanh thu giữa 1/11 và 15/11": ("2026-11-01", "2026-11-15"),
            "revenue between 1/11 and 15/11": ("2026-11-01", "2026-11-15"),
            "revenue Nov 1 to Nov 15": ("2026-11-01", "2026-11-15"),
            "doanh thu 1/11/26 đến 15/11/26": ("2026-11-01", "2026-11-15"),
            "doanh thu tháng 10-11": ("2026-10-01", "2026-11-30"),
            "doanh thu tháng 10 và 11": ("2026-10-01", "2026-11-30"),
            "doanh thu ngày 28 tháng 11": ("2026-11-28", "2026-11-28"),
            "doanh thu 28-11-2026": ("2026-11-28", "2026-11-28"),
            "revenue November 28": ("2026-11-28", "2026-11-28"),
            "doanh thu 11/2026": nov,
            "revenue Nov 2026": nov,
            "revenue in Nov": nov,
            "doanh thu 2025": ("2025-01-01", "2025-12-31"),
            "doanh thu tuần qua": ("2026-11-26", "2026-12-02"),
            "doanh thu tháng qua": ("2026-11-03", "2026-12-02"),
            "doanh thu 7 ngày vừa qua": ("2026-11-26", "2026-12-02"),
            "doanh thu trong 7 ngày": ("2026-11-26", "2026-12-02"),
            "revenue past week": ("2026-11-26", "2026-12-02"),
            "doanh thu Q4/2026": ("2026-10-01", "2026-12-31"),
            "doanh thu quí 4/2026": ("2026-10-01", "2026-12-31"),
            "doanh thu quí 3": ("2026-07-01", "2026-09-30"),
            "doanh thu 1.11 đến 15.11": ("2026-11-01", "2026-11-15"),
            "doanh thu 01-11 đến 15-11": ("2026-11-01", "2026-11-15"),
            "doanh thu 11-2026": nov,
            "doanh thu tuần rồi": ("2026-11-23", "2026-11-29"),
            "doanh thu tháng rồi": nov,
            "doanh thu tháng trc": nov,
            "doanh thu hqua": ("2026-12-01", "2026-12-01"),
            "doanh thu 20 tháng 11": ("2026-11-20", "2026-11-20"),
            "doanh thu 20-25 tháng 11": ("2026-11-20", "2026-11-25"),
            "doanh thu tu 20 den 25 thang 11": ("2026-11-20", "2026-11-25"),
            "revenue Oct to Nov 2026": ("2026-10-01", "2026-11-30"),
            "revenue Oct-Nov": ("2026-10-01", "2026-11-30"),
            "doanh thu 2 tuần qua": ("2026-11-19", "2026-12-02"),
            "doanh thu cả ngày hôm qua": ("2026-12-01", "2026-12-01"),
            "doanh thu trong tháng 11": nov,
            "doanh thu sau khi trừ phí tháng 11": nov,
            "doanh thu trước phí tháng 11": nov,
        }
        for question, expected in resolved.items():
            with self.subTest(group="resolved", question=question):
                self.assertEqual(
                    _extract_period(_make_query(question), as_of_date="2026-12-02"), expected
                )

        reported = (
            "trước 15/11", "sau ngày 15/11", "đến 15/11", "so với tháng trước",
            "3 tháng gần nhất", "last 2 weeks", "3 days ago", "gần đây", "mấy ngày nay",
            "sáng nay", "24h qua", "7 ngày trước", "tháng mười một", "quý IV", "quý 3 và quý 4",
            "từ quý 1 đến quý 3", "tháng vừa qua", "lệch thứ hai",
            "trong tháng", "trong tuần", "7 ngày", "28.11", "từ tháng 9 đến 15/11",
            "1 tháng nay", "nửa tháng nay", "nửa tháng qua", "mấy hôm nay", "3 hôm nay",
            "đến hết tháng 11", "early November", "since the beginning of November", "H2 2026",
            "month to date", "last weekend", "fourth quarter", "năm rồi",
            "as of today", "by November 15", "1st to 15th of November", "through November",
            "up to November", "September to date", "Q3 to date", "ngoài tháng 11", "trừ tháng 11",
            "không tính tháng 11", "excluding November", "except last week", "dưới 1/11", "quý 3 4",
        )
        for expr in reported:
            with self.subTest(group="reported", expr=expr):
                self.assertTrue(
                    _has_unresolved_time_range(f"doanh thu {expr}", as_of_date="2026-12-02")
                )

        no_time = (
            "shop mở 24/7, doanh thu bao nhiêu", "1/2 doanh thu", "đã khớp 3/4 doanh thu chưa",
            "khach thu 5 don doanh thu", "một ngày bán được bao nhiêu", "doanh thu đơn 3",
            "quý khách", "năm đơn doanh thu", "May I see revenue", "tổng thu phí",
            "doanh thu trên 2.000.000 đồng", "ORD-00047 doanh thu",
            "doanh thu theo tháng", "doanh thu mỗi ngày", "tháng nào doanh thu cao nhất",
            "doanh thu 3-5 đơn", "phí 1.5% doanh thu",
        )
        for question in no_time:
            with self.subTest(group="no_time", question=question):
                self.assertFalse(_has_unresolved_time_range(question, as_of_date="2026-12-02"))
                self.assertEqual(
                    _extract_period(_make_query(question), as_of_date="2026-12-02"), (None, None)
                )
        # Could be 10 December or 10 of 12 orders: say so instead of guessing.
        self.assertTrue(
            _has_unresolved_time_range("10/12 đơn đã khớp à", as_of_date="2026-12-02")
        )

    def test_every_total_names_its_period(self) -> None:
        client = self._build_client()
        for question in ("doanh thu bao nhiêu", "có đơn nào lệch không", "doanh thu kiểu lạ nào đó"):
            with self.subTest(question=question):
                res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": f"thread-period-{question}",
                        "question": question,
                        "consent_ai_granted": True,
                        "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-018"},
                    },
                )
                self.assertIn("toàn kỳ dữ liệu đến 02/12/2026", res.json()["answer"])

    def test_open_order_wins_over_time_and_shop_metrics(self) -> None:
        explain = (
            "đơn này hôm nay về tiền chưa", "vì sao đơn này lệch từ hôm qua",
            "đơn này ngày 28/11 sao lệch", "tiền của nó hôm nay về chưa",
            "tại sao thiếu tiền từ hôm qua", "is this order due today?",
            "why is this order late this week?", "đơn này thuộc kênh nào",
            "how many fees does this order have?", "don nay bi thu hai lan",
            "lần thứ hai bị trừ phí của đơn này", "mã này đang về chưa", "tổng tiền đơn",
            "đơn về chưa", "tiền về chưa", "đơn trên khớp chưa", "đơn thiếu bao nhiêu tiền",
            "what is this?", "and that?", "has this been matched?", "does that match?",
            "sao lại lệch", "ai xử lý", "thiếu bao nhiêu", "lệch bao nhiêu", "sao thiếu 20k",
            "how much is missing", "xử lý thế nào", "phải làm gì tiếp", "what should I do next",
            "chứng từ đâu", "khách trả chưa", "đã đối soát chưa", "when will I get paid",
            "bao lâu thì tiền về", "có nghiêm trọng không", "đơn có lệch không",
            "Sao lại thế?", "chuyện gì xảy ra", "what happened?", "bằng chứng", "cách khắc phục",
            "rủi ro thế nào", "ngày đặt hàng", "đơn đặt ngày nào", "bước tiếp theo",
            "khiếu nại thế nào", "có cần khiếu nại không",
            "nguyên nhân là gì", "nguyên nhân do đâu", "what is the root cause", "trạng thái là gì",
            "what is the status", "thu thừa bao nhiêu", "có thu thừa không",
            "was the customer overpaid", "this transaction looks wrong",
            "what about this transaction", "phi bao nhieu", "da hoan chua vay",
            "quyết toán khi nào", "when is the settlement", "payout when", "status of my order",
            "tiền phát cho khách chưa",
        )
        shop_wide = {
            "xem đơn lệch": "anomaly_query",
            "đơn lệch nhiều nhất": "anomaly_query",
            "đơn p1": "anomaly_query",
            "list discrepant orders": "anomaly_query",
            "chi tiết giao dịch bất thường": "anomaly_query",
            "chi tiết đơn lệch tháng này": "anomaly_query",
            "đơn bị lệch tuần này": "anomaly_query",
            "why are there so many anomalies this week?": "anomaly_query",
            "đơn quá hạn": "period_metrics",
            "đơn hôm nay": "period_metrics",
            "có đơn mới không": "period_metrics",
            "tell me more about revenue": "period_metrics",
            "what is the revenue, is it good?": "period_metrics",
            "doanh thu tháng này, nó tăng không": "period_metrics",
            "tháng trước thì sao": "period_metrics",
            "thời tiết hôm nay": "out_of_scope",
            "ai no tien toi": "clarify",
            "chuyển khoản nhầm rồi": "clarify",
            "tồn kho còn bao nhiêu": "clarify",
            "how do I use this app": "clarify",
            "tiền đã khớp được bao nhiêu": "period_metrics",
            "tháng này doanh thu bao nhiêu": "period_metrics",
            "vì sao doanh thu tháng này giảm": "period_metrics",
            "có đơn nào lệch không": "anomaly_query",
            "hôm nay có đơn nào lệch": "anomaly_query",
        }
        history = (
            ConversationTurn(
                role="user", content="ORD-00047", merchant_id="MCH-018", order_id="ORD-00047"
            ),
        )
        for scope in ("page_context", "history"):
            for question, expected in [(q, "order_explain") for q in explain] + list(shop_wide.items()):
                with self.subTest(scope=scope, question=question):
                    ctx = AssistantQueryContext(
                        thread_id="t",
                        question=question,
                        page_context=PageContext(
                            screen_id="SC-2",
                            merchant_id="MCH-018",
                            order_id="ORD-00047" if scope == "page_context" else None,
                        ),
                        history=history if scope == "history" else (),
                    )
                    self.assertEqual(_classify_intent(ctx), expected)

    def test_review_fixes_channel_matched_money_and_period_metrics_facts(self) -> None:
        calls: list[dict[str, Any]] = []

        class _RecordingGateway(_StubToolGateway):
            def get_period_metrics(
                self,
                merchant_id: str,
                *,
                period_from: str | None = None,
                period_to: str | None = None,
                channel_code: str | None = None,
            ) -> PeriodOverviewMetrics | None:
                calls.append(
                    {
                        "method": "get_period_metrics",
                        "period_from": period_from,
                        "period_to": period_to,
                        "channel_code": channel_code,
                    }
                )
                return super().get_period_metrics(
                    merchant_id,
                    period_from=period_from,
                    period_to=period_to,
                    channel_code=channel_code,
                )

            def get_anomaly_summary(
                self,
                merchant_id: str,
                *,
                channel_code: str | None = None,
                root_cause_code: str | None = None,
                priority: str | None = None,
                approval_status: str | None = None,
                period_from: str | None = None,
                period_to: str | None = None,
            ) -> dict[str, Any] | None:
                calls.append(
                    {
                        "method": "get_anomaly_summary",
                        "period_from": period_from,
                        "period_to": period_to,
                        "channel_code": channel_code,
                    }
                )
                base = super().get_anomaly_summary(
                    merchant_id,
                    channel_code=channel_code,
                    root_cause_code=root_cause_code,
                    priority=priority,
                    approval_status=approval_status,
                    period_from=period_from,
                    period_to=period_to,
                )
                assert base is not None
                if channel_code == "SHOPEE":
                    base["matched_vnd"] = 48_500_000
                    base["matched_orders"] = 14
                return base

        cfg = AiConfig.from_env(env_file=None, environ={"AI_PROVIDER": "mock"})
        container = build_ai_container(config=cfg, tool_gateway=_RecordingGateway())
        client = TestClient(create_app(container=container))

        # Point 5: Matched money for one channel uses channel from question and names it in answer
        res_shopee = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-shopee-matched",
                "question": "Đã khớp được bao nhiêu tiền trên Shopee?",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(res_shopee.status_code, 200)
        shopee_body = res_shopee.json()
        self.assertEqual(shopee_body["status"], "answered")
        self.assertEqual(shopee_body["filters_used"].get("channel_code"), "SHOPEE")
        self.assertEqual(shopee_body["facts"]["matched_vnd"], 48_500_000)
        self.assertEqual(shopee_body["facts"]["matched_orders"], 14)
        self.assertIn("SHOPEE", shopee_body["answer"])
        self.assertIn("48.500.000 ₫", shopee_body["answer"])
        self.assertTrue(
            any(c["method"] == "get_period_metrics" and c["channel_code"] == "SHOPEE" for c in calls)
        )
        self.assertTrue(
            any(c["method"] == "get_anomaly_summary" and c["channel_code"] == "SHOPEE" for c in calls)
        )

        # Point 6: General overview without matched/in-transit wording still loads summary & sets all 5 facts
        calls.clear()
        res_overview = client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-overview-facts",
                "question": "Tổng quan doanh thu",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(res_overview.status_code, 200)
        ov_body = res_overview.json()
        self.assertTrue(any(c["method"] == "get_anomaly_summary" for c in calls))
        for key in ("matched_vnd", "matched_orders", "in_transit_orders", "period_from", "period_to"):
            self.assertIn(key, ov_body["facts"])
        self.assertEqual(ov_body["facts"]["matched_vnd"], 135_000_000)
        self.assertEqual(ov_body["facts"]["matched_orders"], 35)
        self.assertEqual(ov_body["facts"]["in_transit_orders"], 3)
        self.assertIsNone(ov_body["facts"]["period_from"])
        self.assertIsNone(ov_body["facts"]["period_to"])
        # Phrase check still controls wording (overview does not add matched_vnd clause unless asked)
        self.assertNotIn("135.000.000 ₫", ov_body["answer"])

        # Point 6: Dated call followed by undated call in live-model agent loop clears old period_from/period_to
        class _TwoTurnPeriodSlowPort:
            def __init__(self) -> None:
                self.turns = 0

            def generate_json(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
                self.turns += 1
                if self.turns == 1:
                    return {
                        "response_type": "tool_call",
                        "answer": "",
                        "tool_name": "get_period_metrics",
                        "tool_args_json": '{"period_from": "2026-11-01", "period_to": "2026-11-30"}',
                        "suggested_questions": [],
                    }
                if self.turns == 2:
                    return {
                        "response_type": "tool_call",
                        "answer": "",
                        "tool_name": "get_period_metrics",
                        "tool_args_json": "{}",
                        "suggested_questions": [],
                    }
                return {
                    "response_type": "answer",
                    "answer": "Tiền đã khớp toàn kỳ đạt 135.000.000 ₫ (GMV 150.000.000 ₫).",
                    "tool_name": None,
                    "tool_args_json": "{}",
                    "suggested_questions": ["Có bao nhiêu giao dịch bất thường?"],
                }

        live_cfg = AiConfig.from_env(
            env_file=None,
            environ={"AI_PROVIDER": "gemini", "GEMINI_API_KEY": "fake-key"},
        )
        live_container = build_ai_container(
            config=live_cfg,
            tool_gateway=_RecordingGateway(),
            fast_port=MockFastDecisionAdapter(),
            slow_port=_TwoTurnPeriodSlowPort(),
        )
        live_client = TestClient(create_app(container=live_container, enforce_internal_auth=False))
        live_res = live_client.post(
            "/v1/assistant/query",
            json={
                "thread_id": "thread-live-undated",
                "question": "So sánh tổng quan doanh thu toàn kỳ",
                "consent_ai_granted": True,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
            },
        )
        self.assertEqual(live_res.status_code, 200)
        live_body = live_res.json()
        self.assertEqual(live_body["status"], "answered")
        self.assertFalse(live_body["fallback_used"])
        self.assertEqual(live_body["facts"]["matched_vnd"], 135_000_000)
        self.assertIsNone(live_body["facts"]["period_from"])
        self.assertIsNone(live_body["facts"]["period_to"])


if __name__ == "__main__":
    unittest.main()
