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
    _prepare_question,
)
from app.config import AiConfig
from app.container import build_ai_container
from app.domain.agent_tools import default_suggested_questions
from app.domain.guardrails import detect_response_locale, extract_vnd_integers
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
            # Required out-of-scope & collision guard cases (off-topic queries must be declined)
            ("thời tiết hôm nay", "out_of_scope"),
            ("cà phê ngon không", "out_of_scope"),
            ("đơn giản thôi", "out_of_scope"),
            ("hoan hao qua", "out_of_scope"),
            ("phi cong", "out_of_scope"),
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

    def test_rm_vpbank_routes_portfolio_greetings_and_declines_off_topic(self) -> None:
        cases: tuple[tuple[str, str], ...] = (
            ("xin chào", "greeting"),
            ("bạn làm được gì", "greeting"),
            ("Có bnhieu giao dịch thất thường vậy", "rm_portfolio"),
            ("tháng 11 bán được bao nhiêu", "rm_portfolio"),
            ("thời tiết hôm nay", "out_of_scope"),
            ("cà phê ngon không", "out_of_scope"),
            ("Kiểm tra lại đơn ORD-00373", "rm_portfolio"),
        )
        for question, expected_intent in cases:
            with self.subTest(question=question, expected=expected_intent):
                self.assertEqual(
                    _classify_intent(
                        _make_query(question, actor_role="rm_vpbank", screen_id="SC-7")
                    ),
                    expected_intent,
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

        # Out-of-scope (VI & EN) -> polite refusal, out_of_scope=True, AI + system feature choices, no invented VND
        for oos_q, loc in (
            ("thời tiết hôm nay", "vi"),
            ("cà phê ngon không", "vi"),
            ("what is the weather today", "en"),
        ):
            with self.subTest(oos_q=oos_q, locale=loc):
                res = client.post(
                    "/v1/assistant/query",
                    json={
                        "thread_id": f"thread-oos-{loc}",
                        "question": oos_q,
                        "locale": loc,
                        "consent_ai_granted": True,
                        "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-018"},
                    },
                )
                self.assertEqual(res.status_code, 200)
                body = res.json()
                self.assertEqual(body["status"], "answered")
                self.assertTrue(body["facts"].get("out_of_scope"))
                self.assertEqual(extract_vnd_integers(body["answer"]), set())
                self.assertGreaterEqual(len(body.get("suggested_questions") or ()), 4)
                self.assertGreaterEqual(len(body.get("ui_actions") or ()), 4)
                self.assertTrue(
                    all(a.get("requires_confirm") is True for a in body["ui_actions"])
                )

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
            # Accent-collision guards -> out_of_scope (must not collide with domain intents)
            ("Cách tính lãi vay", "out_of_scope"),
            ("bạn nhập dữ liệu kiểu gì", "out_of_scope"),
            ("đóng tiền điện", "out_of_scope"),
            ("tiện thể văn phòng ở đâu", "out_of_scope"),
            ("thu trung bình mỗi ngày", "out_of_scope"),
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
            ("help me", "out_of_scope"),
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
            ("co bao nhieu don lech", "anomaly_query"),
            ("vì sao", "order_explain"),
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


if __name__ == "__main__":
    unittest.main()
