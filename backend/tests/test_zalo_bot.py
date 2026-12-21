"""Unit, concurrency, security, and API tests for 2-way Zalo Bot Platform integration."""

from __future__ import annotations

import gc
import json
import logging
import os
import sqlite3
import tempfile
import threading
import time
import unittest
import weakref
from datetime import date
from pathlib import Path
from typing import Any
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from app.application.errors import ResourceNotFoundError
from app.application.zalo_bot_service import (
    MAX_CHAT_HISTORIES,
    MAX_CHAT_MERCHANTS,
    MAX_DEDUPE_MESSAGE_IDS,
    IncomingZaloMessage,
    ZaloBotService,
    _strip_leading_bot_mention,
)
from app.config import Config, load_timezone
from app.container import _SHARED_ZALO_STATE_BY_CLIENT, build_container
from app.infrastructure.notifier import HttpNotificationAdapter
from app.infrastructure.zalo_bot_client import (
    MAX_ZALO_CHUNKS,
    MAX_ZALO_TEXT_CHARS,
    HttpZaloBotClient,
    _utf16_len,
)
from app.main import create_app
from app.persistence.store import ReconciliationStore


def _seed_zalo_test_db(db_path: Path) -> None:
    store = ReconciliationStore(db_path)
    store.initialize()
    conn = sqlite3.connect(db_path)
    try:
        with conn:
            conn.executemany(
                "INSERT INTO merchants (merchant_id, trade_name, business_type, channels_json) VALUES (?, ?, ?, ?)",
                [
                    ("MCH-HH", "Tiệm Tạp Hóa Minh", "household", json.dumps(["SHOPEE", "WEB"])),
                    ("MCH-SME", "Công ty TNHH Sao Việt", "company", json.dumps(["WEB"])),
                    ("MCH-EXTRA", "Cửa hàng thứ ba", "household", json.dumps(["WEB"])),
                ],
            )
            conn.executemany(
                "INSERT INTO merchant_channel_kpis VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    ("MCH-HH", "SHOPEE", 3, 1, 1, 0.333333, 3000000, 60000, 0.02, 2.0, 1, 1485000, 1985000, -500000, "2026-12-02"),
                    ("MCH-SME", "WEB", 2, 1, 0, 0.5, 2500000, 50000, 0.02, 2.0, 1, 1800000, 1800000, 0, "2026-12-02"),
                    ("MCH-EXTRA", "WEB", 1, 1, 0, 1.0, 1000000, 20000, 0.02, 1.0, 0, 0, 0, 0, "2026-12-02"),
                ],
            )
            orders = [
                ("ORD-HH-BIG", "MCH-HH", "SHOPEE", "SHOPEE", "WALLET", "DEFAULT", "CTR-1", "2026-11-20T10:00:00+07:00", 1500000, 1500000, 1500000, 15000, 0, 0, 0, 1485000, None, 0, "2026-11-24", 0, 1485000, "SETTLEMENT_LATE", 1, "P2", "finance_ops", 2, "PROPOSED", 0, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
                ("ORD-HH-DUP", "MCH-HH", "WEB", "VNPAY", "QR", "DEFAULT", "CTR-2", "2026-11-22T10:00:00+07:00", 500000, 500000, 500000, 5000, 0, 0, 0, 495000, None, 0, "2026-11-25", 995000, -500000, "DUPLICATE_CAPTURE", 1, "P1", "cs_refund", 2, "PROPOSED", 1, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
                ("ORD-SME-L2", "MCH-SME", "WEB", "ONEPAY", "CARD", "CARD_DOM", "CTR-4", "2026-11-22T11:00:00+07:00", 2000000, 2000000, 2000000, 20000, 0, 0, 0, 1980000, None, 0, "2026-11-26", 180000, 1800000, "SETTLEMENT_LATE", 1, "P2", "finance_ops", 2, "PROPOSED", 0, "[]", "[]", "b1-1", "0.1", "2026-12-02", "2026-12-02T12:00:00+00:00"),
            ]
            conn.executemany(
                "INSERT INTO reconciliation_results VALUES (" + ", ".join("?" for _ in range(34)) + ")",
                orders,
            )
    finally:
        conn.close()


class _FakeZaloBotClient:
    def __init__(
        self,
        *,
        configured: bool = True,
        fail_send: bool = False,
        raise_on_send: Exception | None = None,
    ) -> None:
        self.configured = configured
        self.fail_send = fail_send
        self.raise_on_send = raise_on_send
        self._lock = threading.Lock()
        self.sent_messages: list[dict[str, Any]] = []
        self.registered_webhooks: list[dict[str, str]] = []

    def is_configured(self) -> bool:
        return self.configured

    def send_message(
        self,
        *,
        chat_id: str,
        text: str,
        preserve_literal: str | None = None,
    ) -> dict[str, Any]:
        if self.raise_on_send is not None:
            raise self.raise_on_send
        with self._lock:
            self.sent_messages.append(
                {
                    "chat_id": chat_id,
                    "text": text,
                    "preserve_literal": preserve_literal,
                }
            )
        if self.fail_send:
            return {"ok": False, "status_code": 502, "detail": "Mock send failure"}
        return {"ok": True, "status_code": 200, "detail": "Sent via fake Zalo Bot"}

    def set_webhook(self, *, url: str, secret_token: str) -> dict[str, Any]:
        with self._lock:
            self.registered_webhooks.append({"url": url, "secret_token": secret_token})
        return {"ok": True, "status_code": 200, "detail": "Webhook set via fake Zalo Bot"}


class _FakeAiAdvisor:
    def __init__(self) -> None:
        self.queries: list[dict[str, Any]] = []
        self.raise_exc: Exception | None = None

    def explain_order(self, order_payload: dict) -> dict:
        return {"summary": "ok"}

    def generate_draft(self, draft_payload: dict) -> dict:
        return {"body": "ok"}

    def suggest_vpbank(self, order_payload: dict) -> dict:
        return {"service": "VPBank"}

    def advise_vpbank(self, advisory_payload: dict) -> dict:
        return {"recommendations": []}

    def summarize_period(self, period_payload: dict) -> dict:
        return {"summary_points": []}

    def summarize_cashflow(self, cashflow_payload: dict) -> dict:
        return {"summary_points": []}

    def assistant_query(self, query_payload: dict) -> dict:
        self.queries.append(query_payload)
        if self.raise_exc is not None:
            raise self.raise_exc
        order_id = (query_payload.get("page_context") or {}).get("order_id")
        return {
            "thread_id": query_payload["thread_id"],
            "status": "answered",
            "answer": (
                f"Đơn {order_id or 'tổng quan'} đang lệch 1.485.000 đ (SĐT test 0912345678 sẽ được ẩn)."
            ),
            "evidence_refs": ["SETT-001", order_id or "ORD-HH-BIG"],
            "advisory_only": True,
            "disclaimer": "Chỉ mang tính tham khảo — cần xác nhận trước khi hành động.",
        }

    def get_investigation(self, investigation_id: str, *, merchant_id: str) -> dict | None:
        return None


def _text_event(
    text: Any,
    *,
    chat_id: Any = "6ede9afa66b88fe6d6a9",
    message_id: Any = "msg-1",
    is_bot: Any = False,
    mentions: Any = None,
    chat_type: str = "PRIVATE",
) -> dict[str, Any]:
    msg: dict[str, Any] = {
        "message_id": message_id,
        "date": 1750316131602,
        "message_type": "CHAT_TEXT",
        "from": {
            "id": chat_id,
            "display_name": "Nguyễn Văn A",
            "is_bot": is_bot,
        },
        "chat": {
            "id": chat_id,
            "chat_type": chat_type,
        },
        "text": text,
    }
    if mentions is not None:
        msg["mentions"] = mentions
    return {
        "event_name": "message.text.received",
        "message": msg,
    }


class ZaloBotIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "zalo_test.sqlite"
        _seed_zalo_test_db(self.db_path)
        self.secret = "dosana-zalo-secret-2026"
        self.fake_zalo = _FakeZaloBotClient(configured=True)
        self.fake_ai = _FakeAiAdvisor()
        self.cfg = Config(
            dataset_dir=Path(self._tmp.name),
            output_db=self.db_path,
            as_of_date=date(2026, 12, 2),
            timezone=load_timezone("Asia/Ho_Chi_Minh"),
            auth_secret="test-auth-secret-zalo",
            zalo_bot_token="123456789012:fake-token",
            zalo_bot_webhook_secret=self.secret,
            zalo_bot_default_chat_id="6ede9afa66b88fe6d6a9",
            zalo_bot_default_merchant_id="MCH-HH",
            zalo_bot_display_name="DOSANA Bot",
        )
        self.container = build_container(
            self.cfg,
            ai_advisor=self.fake_ai,
            zalo_bot_client=self.fake_zalo,
        )
        self.client = TestClient(create_app(container=self.container))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _login(
        self,
        profile: str = "merchant_owner",
        merchant_ids: list[str] | None = None,
        client: TestClient | None = None,
    ) -> dict[str, str]:
        target_client = client or self.client
        res = target_client.post(
            "/api/auth/demo",
            json={
                "profile": profile,
                "merchant_ids": merchant_ids or ["MCH-HH", "MCH-SME", "MCH-EXTRA"],
                "display_name": "Chủ Shop Demo",
            },
        )
        self.assertEqual(res.status_code, 200)
        return {"X-Session-Token": res.json()["session_token"]}

    def _grant_ai_consent(self, merchant_id: str, client: TestClient | None = None) -> None:
        target_client = client or self.client
        hdr = self._login("merchant_owner", [merchant_id], client=target_client)
        res = target_client.post(
            f"/api/merchants/{merchant_id}/consent",
            headers=hdr,
            json={"purpose": "ai_explanation", "granted": True, "representative_name": "Chủ Shop"},
        )
        self.assertEqual(res.status_code, 200)

    def test_webhook_rejects_missing_or_wrong_secret_before_body_parse(self) -> None:
        # Missing secret + valid body -> 403
        res_missing = self.client.post("/api/integrations/zalo/webhook", json=_text_event("/help"))
        self.assertEqual(res_missing.status_code, 403)

        # Missing secret + empty body -> 403 (no pre-auth 422)
        res_empty_no_secret = self.client.post("/api/integrations/zalo/webhook", content=b"")
        self.assertEqual(res_empty_no_secret.status_code, 403)

        # Bad secret + malformed JSON body -> 403 before JSON parse (no 422 echo)
        res_bad_json_no_auth = self.client.post(
            "/api/integrations/zalo/webhook",
            headers={
                "X-Bot-Api-Secret-Token": "wrong-secret",
                "Content-Type": "application/json",
            },
            content=b"{malformed-secret-probe",
        )
        self.assertEqual(res_bad_json_no_auth.status_code, 403)
        self.assertNotIn("malformed-secret-probe", res_bad_json_no_auth.text)
        self.assertEqual(self.fake_zalo.sent_messages, [])

        # Valid secret + empty probe body -> 200 accepted=False
        res_probe = self.client.post(
            "/api/integrations/zalo/webhook",
            headers={"X-Bot-Api-Secret-Token": self.secret},
            content=b"",
        )
        self.assertEqual(res_probe.status_code, 200)
        self.assertEqual(res_probe.json(), {"ok": True, "accepted": False, "queued": False})

        # Valid secret + invalid non-empty JSON -> 400 (no 422 echo)
        res_invalid = self.client.post(
            "/api/integrations/zalo/webhook",
            headers={
                "X-Bot-Api-Secret-Token": self.secret,
                "Content-Type": "application/json",
            },
            content=b"{not-json",
        )
        self.assertEqual(res_invalid.status_code, 400)

        # Fail-closed when secret is unconfigured
        cfg_no_secret = Config(
            dataset_dir=Path(self._tmp.name),
            output_db=self.db_path,
            as_of_date=date(2026, 12, 2),
            timezone=load_timezone("Asia/Ho_Chi_Minh"),
            zalo_bot_webhook_secret="",
        )
        client_unconfigured = TestClient(
            create_app(container=build_container(cfg_no_secret, zalo_bot_client=self.fake_zalo))
        )
        res_unconf = client_unconfigured.post(
            "/api/integrations/zalo/webhook",
            headers={"X-Bot-Api-Secret-Token": ""},
            json=_text_event("/help"),
        )
        self.assertEqual(res_unconf.status_code, 403)

    def test_numeric_19_digit_chat_id_preserved_through_http_client_and_no_env_names(self) -> None:
        captured: list[dict[str, Any]] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(json.loads(request.content.decode("utf-8")))
            return httpx.Response(200, json={"ok": True, "result": {"message_id": "m-id"}})

        real_client = HttpZaloBotClient(
            bot_token="123456789012:REAL_SECRET_ABC",
            client=httpx.Client(transport=httpx.MockTransport(handler)),
        )
        container = build_container(
            self.cfg,
            ai_advisor=self.fake_ai,
            zalo_bot_client=real_client,
        )
        api = TestClient(create_app(container=container))
        numeric_chat_id = "2452345234523452345"

        res = api.post(
            "/api/integrations/zalo/webhook",
            headers={"X-Bot-Api-Secret-Token": self.secret},
            json=_text_event("/id", chat_id=numeric_chat_id, message_id="num-id-1"),
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(captured), 1)
        self.assertEqual(captured[0]["chat_id"], numeric_chat_id)
        self.assertIn(numeric_chat_id, captured[0]["text"])
        self.assertNotIn("ZALO_BOT_DEFAULT_CHAT_ID", captured[0]["text"])
        self.assertNotIn("ZALO_BOT_TOKEN", captured[0]["text"])

    def test_numeric_sim_and_ord_ids_intact_dynamic_as_of_date_and_unknown_order_fallback(self) -> None:
        captured: list[dict[str, Any]] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(json.loads(request.content.decode("utf-8")))
            return httpx.Response(200, json={"ok": True, "result": {"message_id": "m-sim"}})

        real_client = HttpZaloBotClient(
            bot_token="123456789012:REAL_SECRET_ABC",
            client=httpx.Client(transport=httpx.MockTransport(handler)),
        )
        container = build_container(
            self.cfg,
            ai_advisor=self.fake_ai,
            zalo_bot_client=real_client,
        )
        api = TestClient(create_app(container=container))
        self._grant_ai_consent("MCH-HH", client=api)

        # Advance effective as_of_date via MCP sync to 2026-12-03
        owner_hdr = self._login("merchant_owner", ["MCH-HH"], client=api)
        sync_res = api.post(
            "/api/merchants/MCH-HH/mcp-sync",
            headers=owner_hdr,
            json={"as_of_date": "2026-12-03"},
        )
        self.assertEqual(sync_res.status_code, 200)

        res = api.post(
            "/api/integrations/zalo/webhook",
            headers={"X-Bot-Api-Secret-Token": self.secret},
            json=_text_event(
                "Đơn SIM-MCH-202612020001 bị lệch tiền, khách gọi 0987654321",
                message_id="sim-order-1",
            ),
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(self.fake_ai.queries), 1)
        page_ctx = self.fake_ai.queries[0]["page_context"]
        self.assertEqual(page_ctx["order_id"], "SIM-MCH-202612020001")
        self.assertEqual(page_ctx["screen_id"], "order_detail")
        self.assertEqual(page_ctx["as_of_date"], "2026-12-03")
        self.assertNotIn("0987654321", self.fake_ai.queries[0]["question"])

        # Outbound reply through HttpZaloBotClient preserves >=10-digit SIM ID & masks PII
        self.assertEqual(len(captured), 1)
        self.assertIn("SIM-MCH-202612020001", captured[0]["text"])
        self.assertNotIn("0912345678", captured[0]["text"])

        # Unknown order -> safe Vietnamese fallback mentioning the order ID
        self.fake_ai.raise_exc = ResourceNotFoundError("order not found")
        res_unknown = api.post(
            "/api/integrations/zalo/webhook",
            headers={"X-Bot-Api-Secret-Token": self.secret},
            json=_text_event("Kiểm tra ORD-202612029999", message_id="ord-unknown-1"),
        )
        self.assertEqual(res_unknown.status_code, 200)
        self.assertIn("ORD-202612029999", captured[-1]["text"])
        self.assertIn("Không tìm thấy đơn hàng", captured[-1]["text"])

    def test_webhook_ignores_bot_messages_and_deduplicates_retries_and_evicts_on_failure(self) -> None:
        hdr = {"X-Bot-Api-Secret-Token": self.secret}

        res_bot = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("hello", message_id="msg-bot", is_bot=True),
        )
        self.assertEqual(res_bot.status_code, 200)
        self.assertFalse(res_bot.json()["accepted"])
        self.assertEqual(len(self.fake_zalo.sent_messages), 0)

        # First delivery fails -> message_id is evicted so Zalo retry succeeds
        self.fake_zalo.fail_send = True
        res_fail = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/id", message_id="msg-retry-evict"),
        )
        self.assertEqual(res_fail.status_code, 200)
        self.assertTrue(res_fail.json()["queued"])
        self.assertEqual(len(self.fake_zalo.sent_messages), 1)

        self.fake_zalo.fail_send = False
        res_retry = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/id", message_id="msg-retry-evict"),
        )
        self.assertEqual(res_retry.status_code, 200)
        self.assertTrue(res_retry.json()["queued"])
        self.assertEqual(len(self.fake_zalo.sent_messages), 2)

        # Second retry after success IS deduplicated
        res_dup = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/id", message_id="msg-retry-evict"),
        )
        self.assertEqual(res_dup.status_code, 200)
        self.assertFalse(res_dup.json()["accepted"])
        self.assertEqual(len(self.fake_zalo.sent_messages), 2)

        # Exception in send_message also evicts message_id
        self.fake_zalo.raise_on_send = RuntimeError("socket reset")
        res_exc = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/id", message_id="msg-exc-evict"),
        )
        self.assertEqual(res_exc.status_code, 200)
        self.fake_zalo.raise_on_send = None
        res_after_exc = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/id", message_id="msg-exc-evict"),
        )
        self.assertEqual(res_after_exc.status_code, 200)
        self.assertTrue(res_after_exc.json()["queued"])

    def test_concurrent_duplicate_webhooks_cold_start_run_exactly_once(self) -> None:
        fresh_fake = _FakeZaloBotClient(configured=True)
        fresh_container = build_container(
            self.cfg,
            ai_advisor=self.fake_ai,
            zalo_bot_client=fresh_fake,
        )
        fresh_app = create_app(container=fresh_container)
        barrier = threading.Barrier(4)
        results: list[dict[str, Any]] = []
        results_lock = threading.Lock()

        def worker() -> None:
            with TestClient(fresh_app) as thread_client:
                barrier.wait()
                resp = thread_client.post(
                    "/api/integrations/zalo/webhook",
                    headers={"X-Bot-Api-Secret-Token": self.secret},
                    json=_text_event("/id", message_id="msg-concurrent-1"),
                )
                with results_lock:
                    results.append(resp.json())

        threads = [threading.Thread(target=worker) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        queued_count = sum(1 for r in results if r.get("queued"))
        self.assertEqual(queued_count, 1)
        self.assertEqual(len(fresh_fake.sent_messages), 1)

    def test_background_errors_send_vietnamese_fallback_never_abort_silently(self) -> None:
        hdr = {"X-Bot-Api-Secret-Token": self.secret}
        self._grant_ai_consent("MCH-HH")

        # Unexpected exception inside AI query
        self.fake_ai.raise_exc = RuntimeError("unexpected ai explosion")
        res_ai = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("Có đơn nào bất thường không?", message_id="bg-err-ai"),
        )
        self.assertEqual(res_ai.status_code, 200)
        self.assertEqual(len(self.fake_zalo.sent_messages), 1)
        self.assertIn("sự cố tạm thời", self.fake_zalo.sent_messages[-1]["text"])
        self.assertIn("Chỉ mang tính tham khảo", self.fake_zalo.sent_messages[-1]["text"])

        # Unexpected exception inside /summary
        with patch.object(
            self.container.get_ops_service().__class__,
            "get_daily_summary",
            side_effect=RuntimeError("summary db crash"),
        ):
            res_sum = self.client.post(
                "/api/integrations/zalo/webhook",
                headers=hdr,
                json=_text_event("/summary", message_id="bg-err-summary"),
            )
        self.assertEqual(res_sum.status_code, 200)
        self.assertEqual(len(self.fake_zalo.sent_messages), 2)
        self.assertIn("sự cố tạm thời", self.fake_zalo.sent_messages[-1]["text"])

    def test_commands_help_shops_switch_reset_and_summary(self) -> None:
        hdr = {"X-Bot-Api-Secret-Token": self.secret}

        self.client.post("/api/integrations/zalo/webhook", headers=hdr, json=_text_event("/help", message_id="c1"))
        self.assertIn("MCH-HH", self.fake_zalo.sent_messages[-1]["text"])

        self.client.post("/api/integrations/zalo/webhook", headers=hdr, json=_text_event("/shops", message_id="c2"))
        self.assertIn("MCH-SME", self.fake_zalo.sent_messages[-1]["text"])

        self.client.post("/api/integrations/zalo/webhook", headers=hdr, json=_text_event("/shop MCH-SME", message_id="c3"))
        self.assertIn("Đã chuyển sang cửa hàng MCH-SME", self.fake_zalo.sent_messages[-1]["text"])

        self.client.post("/api/integrations/zalo/webhook", headers=hdr, json=_text_event("/summary", message_id="c4"))
        summary_reply = self.fake_zalo.sent_messages[-1]["text"]
        self.assertIn("MCH-SME", summary_reply)
        self.assertIn("1.800.000 đ", summary_reply)
        self.assertIn("Chỉ mang tính tham khảo", summary_reply)

        self.client.post("/api/integrations/zalo/webhook", headers=hdr, json=_text_event("/reset", message_id="c5"))
        self.assertIn("Đã làm mới lịch sử", self.fake_zalo.sent_messages[-1]["text"])

    def test_summary_enforces_fail_closed_consent_on_revoked_merchant(self) -> None:
        hdr = {"X-Bot-Api-Secret-Token": self.secret}

        # 1. Explicit data_processing revocation blocks /summary even if ai_explanation is granted afterward
        owner_hdr = self._login("merchant_owner", ["MCH-HH"])
        rev_res = self.client.post(
            "/api/merchants/MCH-HH/consent",
            headers=owner_hdr,
            json={"purpose": "data_processing", "granted": False, "representative_name": "Chủ Shop"},
        )
        self.assertEqual(rev_res.status_code, 200)

        self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/summary", message_id="sum-rev-dp"),
        )
        dp_reply = self.fake_zalo.sent_messages[-1]["text"]
        self.assertIn("thu hồi", dp_reply)
        self.assertNotIn("1.485.000 đ", dp_reply)

        # Grant ai_explanation afterward -> latest row is now ai_explanation GRANTED,
        # but data_processing remains revoked so /summary must stay blocked.
        self._grant_ai_consent("MCH-HH")
        self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/summary", message_id="sum-rev-dp-after-ai"),
        )
        dp_after_ai_reply = self.fake_zalo.sent_messages[-1]["text"]
        self.assertIn("thu hồi", dp_after_ai_reply)
        self.assertNotIn("1.485.000 đ", dp_after_ai_reply)

        # 2. System-level REVOKED consent blocks /summary on MCH-SME
        conn = sqlite3.connect(self.db_path)
        try:
            with conn:
                conn.execute(
                    "INSERT INTO merchant_consents VALUES ('CON-REV-SME','MCH-SME','Admin','Thu hồi toàn bộ','REVOKED','2099-01-01T00:00:00+00:00')"
                )
        finally:
            conn.close()

        self.client.post("/api/integrations/zalo/webhook", headers=hdr, json=_text_event("/shop MCH-SME", message_id="sw-sme"))
        self.client.post("/api/integrations/zalo/webhook", headers=hdr, json=_text_event("/summary", message_id="sum-rev-sys"))
        sys_reply = self.fake_zalo.sent_messages[-1]["text"]
        self.assertIn("REVOKED", sys_reply)
        self.assertNotIn("1.800.000 đ", sys_reply)

        # 3. Failing consent_writer fails closed on /summary
        class _BrokenConsentWriter:
            def record_consent(self, **kwargs: Any) -> dict:
                raise RuntimeError("consent db down")

            def get_purpose_consents(self, merchant_id: str) -> dict | None:
                raise RuntimeError("consent db down")

        broken_fake = _FakeZaloBotClient(configured=True)
        broken_client = TestClient(
            create_app(
                container=build_container(
                    self.cfg,
                    consent_writer=_BrokenConsentWriter(),
                    zalo_bot_client=broken_fake,
                )
            )
        )
        broken_client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/summary", message_id="sum-broken-consent"),
        )
        self.assertIn("fail-closed", broken_fake.sent_messages[-1]["text"])
        self.assertNotIn("1.485.000 đ", broken_fake.sent_messages[-1]["text"])

    def test_group_chat_mention_edge_cases_and_payload_hardening(self) -> None:
        # Unstripped text sliced accurately by mention pos/len
        self.assertEqual(
            _strip_leading_bot_mention(
                "  @DOSANA Bot /summary",
                {"mentions": [{"pos": 2, "len": 11}]},
                bot_display_name="DOSANA Bot",
            ),
            "/summary",
        )
        # Bool pos/len must be ignored (bool is subclass of int in Python!)
        self.assertEqual(
            _strip_leading_bot_mention(
                "@DOSANA Bot /summary",
                {"mentions": [{"pos": False, "len": True}]},
                bot_display_name="DOSANA Bot",
            ),
            "/summary",
        )
        # Preserves prose containing /word with multi-word bot display name
        self.assertEqual(
            _strip_leading_bot_mention(
                "@DOSANA Bot kiểm tra tỷ lệ lệch /word hôm nay",
                {},
                bot_display_name="DOSANA Bot",
            ),
            "kiểm tra tỷ lệ lệch /word hôm nay",
        )
        # Preserves prose containing /word even without bot_display_name
        self.assertEqual(
            _strip_leading_bot_mention(
                "@dosana kiểm tra tỷ lệ /word hôm nay",
                {},
                bot_display_name="",
            ),
            "kiểm tra tỷ lệ /word hôm nay",
        )
        # Bare @bot -> /help
        self.assertEqual(
            _strip_leading_bot_mention("@DOSANA Bot", {}, bot_display_name="DOSANA Bot"),
            "/help",
        )
        self.assertEqual(
            _strip_leading_bot_mention("@dosana", {}, bot_display_name=""),
            "/help",
        )

        # Prose mentioning /summary after @mention must NOT be hijacked into /summary command
        self.assertEqual(
            _strip_leading_bot_mention(
                "@dosana giải thích lệnh /summary",
                {},
                bot_display_name="",
            ),
            "giải thích lệnh /summary",
        )
        self.assertEqual(
            _strip_leading_bot_mention(
                "@dosana xem lại /summary hôm qua",
                {},
                bot_display_name="",
            ),
            "xem lại /summary hôm qua",
        )

        # End-to-end: "@dosana giải thích lệnh /summary" routes to AI with prose intact
        self._grant_ai_consent("MCH-HH")
        hdr = {"X-Bot-Api-Secret-Token": self.secret}
        self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event(
                "@dosana giải thích lệnh /summary",
                chat_id="group-prose",
                message_id="grp-prose-1",
                chat_type="GROUP",
            ),
        )
        self.assertEqual(len(self.fake_ai.queries), 1)
        self.assertEqual(self.fake_ai.queries[0]["question"], "giải thích lệnh /summary")

        # End-to-end group webhook tests
        self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event(
                "@DOSANA Bot /id",
                chat_id="group-999",
                message_id="grp-1",
                chat_type="GROUP",
                mentions=[{"pos": 0, "len": 11}],
            ),
        )
        self.assertEqual(self.fake_zalo.sent_messages[-1]["chat_id"], "group-999")
        self.assertIn("group-999", self.fake_zalo.sent_messages[-1]["text"])

        self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event(
                "@DOSANA Bot /summary",
                chat_id="group-999",
                message_id="grp-2",
                chat_type="GROUP",
            ),
        )
        self.assertIn("Tóm tắt đối soát", self.fake_zalo.sent_messages[-1]["text"])

        # Malformed non-string text or bool chat_id ignored cleanly
        bad_text_res = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event({"nested": 1}, message_id="bad-text-1"),
        )
        self.assertEqual(bad_text_res.status_code, 200)
        self.assertFalse(bad_text_res.json()["accepted"])

    def test_allowlist_blocks_cross_merchant_reads_and_routes_alerts_per_merchant(self) -> None:
        mapped_fake = _FakeZaloBotClient(configured=True)
        mapped_cfg = Config(
            dataset_dir=Path(self._tmp.name),
            output_db=self.db_path,
            as_of_date=date(2026, 12, 2),
            timezone=load_timezone("Asia/Ho_Chi_Minh"),
            auth_secret="test-auth-secret-zalo",
            zalo_bot_token="123456789012:fake-token",
            zalo_bot_webhook_secret=self.secret,
            zalo_bot_default_chat_id="c1",
            zalo_bot_default_merchant_id="MCH-HH",
            zalo_bot_chat_merchant_map="c1:MCH-HH,c2:MCH-SME",
        )
        mapped_client = TestClient(
            create_app(
                container=build_container(
                    mapped_cfg,
                    ai_advisor=self.fake_ai,
                    zalo_bot_client=mapped_fake,
                )
            )
        )
        hdr = {"X-Bot-Api-Secret-Token": self.secret}

        # c1 sees only MCH-HH in /shops and cannot switch to MCH-SME
        mapped_client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/shops", chat_id="c1", message_id="al-1"),
        )
        self.assertIn("MCH-HH", mapped_fake.sent_messages[-1]["text"])
        self.assertNotIn("MCH-SME", mapped_fake.sent_messages[-1]["text"])

        mapped_client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/shop MCH-SME", chat_id="c1", message_id="al-2"),
        )
        self.assertIn("không có quyền", mapped_fake.sent_messages[-1]["text"])

        mapped_client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/summary", chat_id="c1", message_id="al-3"),
        )
        self.assertIn("MCH-HH", mapped_fake.sent_messages[-1]["text"])
        self.assertNotIn("MCH-SME", mapped_fake.sent_messages[-1]["text"])

        # Unmapped chat c999 limited to /id and /help (no merchant leak)
        mapped_client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/id", chat_id="c999", message_id="al-4"),
        )
        self.assertIn("c999", mapped_fake.sent_messages[-1]["text"])

        mapped_client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/help", chat_id="c999", message_id="al-5"),
        )
        self.assertNotIn("MCH-HH", mapped_fake.sent_messages[-1]["text"])
        self.assertNotIn("MCH-SME", mapped_fake.sent_messages[-1]["text"])

        mapped_client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/summary", chat_id="c999", message_id="al-6"),
        )
        self.assertIn("chưa được cấp quyền", mapped_fake.sent_messages[-1]["text"])
        self.assertNotIn("1.485.000", mapped_fake.sent_messages[-1]["text"])

        # Outbound alerts route MCH-SME -> c2, MCH-HH -> c1, unmapped MCH-EXTRA -> sandbox (no leak!)
        mapped_fake.sent_messages.clear()
        auth_sme = self._login("merchant_owner", ["MCH-SME"], client=mapped_client)
        res_sme = mapped_client.post(
            "/api/merchants/MCH-SME/alerts/dispatch",
            headers=auth_sme,
            json={"channel": "zalo", "custom_note": "Cảnh báo SME"},
        )
        self.assertEqual(res_sme.status_code, 200)
        self.assertEqual(res_sme.json()["mode"], "zalo_bot")
        self.assertEqual(res_sme.json()["status"], "SENT")
        self.assertEqual(mapped_fake.sent_messages[-1]["chat_id"], "c2")

        auth_extra = self._login("merchant_owner", ["MCH-EXTRA"], client=mapped_client)
        res_extra = mapped_client.post(
            "/api/merchants/MCH-EXTRA/alerts/dispatch",
            headers=auth_extra,
            json={"channel": "zalo", "custom_note": "Cảnh báo unmapped"},
        )
        self.assertEqual(res_extra.status_code, 200)
        self.assertEqual(res_extra.json()["mode"], "sandbox")
        self.assertEqual(len(mapped_fake.sent_messages), 1)

        # Configured map without MCH-HH must NOT fall back to zalo_default_chat_id even if
        # zalo_default_merchant_id == MCH-HH
        partial_fake = _FakeZaloBotClient(configured=True)
        partial_cfg = Config(
            dataset_dir=Path(self._tmp.name),
            output_db=self.db_path,
            as_of_date=date(2026, 12, 2),
            timezone=load_timezone("Asia/Ho_Chi_Minh"),
            auth_secret="test-auth-secret-zalo",
            zalo_bot_token="123456789012:fake-token",
            zalo_bot_webhook_secret=self.secret,
            zalo_bot_default_chat_id="c1-default",
            zalo_bot_default_merchant_id="MCH-HH",
            zalo_bot_chat_merchant_map="c2:MCH-SME",
        )
        partial_api = TestClient(
            create_app(container=build_container(partial_cfg, zalo_bot_client=partial_fake))
        )
        auth_hh_partial = self._login("merchant_owner", ["MCH-HH"], client=partial_api)
        res_hh_partial = partial_api.post(
            "/api/merchants/MCH-HH/alerts/dispatch",
            headers=auth_hh_partial,
            json={
                "channel": "zalo",
                "dedupe_key": "partial-map-no-fallback-1",
                "custom_note": "Không được fallback c1-default",
            },
        )
        self.assertEqual(res_hh_partial.status_code, 200)
        self.assertEqual(res_hh_partial.json()["mode"], "sandbox")
        self.assertEqual(partial_fake.sent_messages, [])

        # Non-empty malformed map (e.g. "c1=MCH-HH") fails closed in both ZaloBotService and Notifier
        malformed_fake = _FakeZaloBotClient(configured=True)
        malformed_cfg = Config(
            dataset_dir=Path(self._tmp.name),
            output_db=self.db_path,
            as_of_date=date(2026, 12, 2),
            timezone=load_timezone("Asia/Ho_Chi_Minh"),
            auth_secret="test-auth-secret-zalo",
            zalo_bot_token="123456789012:fake-token",
            zalo_bot_webhook_secret=self.secret,
            zalo_bot_default_chat_id="c1-default",
            zalo_bot_default_merchant_id="MCH-HH",
            zalo_bot_chat_merchant_map="c1=MCH-HH",
        )
        malformed_api = TestClient(
            create_app(container=build_container(malformed_cfg, zalo_bot_client=malformed_fake))
        )
        malformed_api.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/summary", chat_id="c1", message_id="mal-sum-1"),
        )
        self.assertIn("chưa được cấp quyền", malformed_fake.sent_messages[-1]["text"])
        self.assertNotIn("1.485.000", malformed_fake.sent_messages[-1]["text"])

        malformed_fake.sent_messages.clear()
        auth_hh_mal = self._login("merchant_owner", ["MCH-HH"], client=malformed_api)
        res_mal_alert = malformed_api.post(
            "/api/merchants/MCH-HH/alerts/dispatch",
            headers=auth_hh_mal,
            json={
                "channel": "zalo",
                "dedupe_key": "malformed-map-fail-closed-1",
                "custom_note": "Malformed map alert",
            },
        )
        self.assertEqual(res_mal_alert.status_code, 200)
        self.assertEqual(res_mal_alert.json()["mode"], "sandbox")
        self.assertEqual(malformed_fake.sent_messages, [])

    def test_natural_language_enforces_consent_masks_pii_and_keeps_history(self) -> None:
        hdr = {"X-Bot-Api-Secret-Token": self.secret}

        # Before consent is granted in DB -> fail-closed Vietnamese explanation
        self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("Kiểm tra giúp tôi đơn ORD-HH-BIG, SĐT khách 0987654321", message_id="ai-1"),
        )
        self.assertEqual(len(self.fake_ai.queries), 0)
        self.assertIn("ai_explanation", self.fake_zalo.sent_messages[-1]["text"])

        # Grant consent in DB -> AI query succeeds with masked input & masked output
        self._grant_ai_consent("MCH-HH")
        self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("Kiểm tra giúp tôi đơn ORD-HH-BIG, SĐT khách 0987654321", message_id="ai-2"),
        )
        self.assertEqual(len(self.fake_ai.queries), 1)
        sent_query = self.fake_ai.queries[0]
        self.assertEqual(sent_query["page_context"]["merchant_id"], "MCH-HH")
        self.assertEqual(sent_query["page_context"]["order_id"], "ORD-HH-BIG")
        self.assertNotIn("0987654321", sent_query["question"])

        reply = self.fake_zalo.sent_messages[-1]["text"]
        self.assertIn("ORD-HH-BIG", reply)
        self.assertIn("SETT-001", reply)
        self.assertNotIn("0912345678", reply)

        # Second turn includes prior conversation history & masks ord-/sim- email local parts
        self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("Liên hệ ord-admin@shop.vn xem bước tiếp theo nên làm gì?", message_id="ai-3"),
        )
        self.assertEqual(len(self.fake_ai.queries), 2)
        self.assertEqual(len(self.fake_ai.queries[1]["history"]), 2)
        self.assertNotIn("ord-admin", self.fake_ai.queries[1]["question"])
        self.assertNotIn("@shop.vn", self.fake_ai.queries[1]["question"])
        self.assertIsNone(self.fake_ai.queries[1]["page_context"]["order_id"])

    def test_outbound_alert_dispatch_uses_zalo_bot_platform_and_respects_webhook_priority(self) -> None:
        auth_hdr = self._login("merchant_owner", ["MCH-HH"])
        res = self.client.post(
            "/api/merchants/MCH-HH/alerts/dispatch",
            headers=auth_hdr,
            json={"channel": "zalo", "custom_note": "Kiểm tra ngay"},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["mode"], "zalo_bot")
        self.assertEqual(body["status"], "SENT")
        self.assertEqual(len(self.fake_zalo.sent_messages), 1)
        self.assertEqual(self.fake_zalo.sent_messages[0]["chat_id"], "6ede9afa66b88fe6d6a9")
        self.assertIn("[DOSANA]", self.fake_zalo.sent_messages[0]["text"])

        # Strict Zalo error response -> alert dispatch FAILED and does NOT lock dedupe_key
        attempt = {"count": 0}

        def flaky_handler(_request: httpx.Request) -> httpx.Response:
            attempt["count"] += 1
            if attempt["count"] == 1:
                return httpx.Response(200, json={"error": -201, "message": "Token expired"})
            return httpx.Response(200, json={"ok": True, "result": {"message_id": "ok-2"}})

        flaky_zalo = HttpZaloBotClient(
            bot_token="123456789012:SECRET_XYZ",
            client=httpx.Client(transport=httpx.MockTransport(flaky_handler)),
        )
        flaky_api = TestClient(
            create_app(container=build_container(self.cfg, zalo_bot_client=flaky_zalo))
        )
        flaky_hdr = self._login("merchant_owner", ["MCH-HH"], client=flaky_api)
        r1 = flaky_api.post(
            "/api/merchants/MCH-HH/alerts/dispatch",
            headers=flaky_hdr,
            json={"channel": "zalo", "dedupe_key": "retry-key-1"},
        )
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.json()["status"], "FAILED")
        self.assertEqual(r1.json()["mode"], "zalo_bot")

        r2 = flaky_api.post(
            "/api/merchants/MCH-HH/alerts/dispatch",
            headers=flaky_hdr,
            json={"channel": "zalo", "dedupe_key": "retry-key-1"},
        )
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.json()["status"], "SENT")
        self.assertFalse(r2.json()["deduplicated"])

        # ZALO_WEBHOOK_URL takes priority over zalo_bot_client
        webhook_calls: list[str] = []

        def webhook_handler(request: httpx.Request) -> httpx.Response:
            webhook_calls.append(str(request.url))
            return httpx.Response(200, json={"ok": True})

        notifier = HttpNotificationAdapter(
            zalo_webhook_url="https://hooks.example.com/zalo",
            client=httpx.Client(transport=httpx.MockTransport(webhook_handler)),
            zalo_bot_client=self.fake_zalo,
            zalo_default_chat_id="6ede9afa66b88fe6d6a9",
        )
        priority_res = notifier.send(
            channel="zalo",
            merchant_id="MCH-HH",
            subject="Test",
            message="Body",
            metadata={},
        )
        self.assertEqual(priority_res["mode"], "webhook")
        self.assertEqual(webhook_calls, ["https://hooks.example.com/zalo"])

    def test_set_webhook_rbac_url_secret_and_status_endpoints(self) -> None:
        # Unauthenticated -> 401
        unauth = self.client.post(
            "/api/integrations/zalo/set-webhook",
            json={"webhook_url": "https://dosana-api.onrender.com/api/integrations/zalo/webhook"},
        )
        self.assertEqual(unauth.status_code, 401)

        # accountant -> 403, never calls outbound setWebhook
        acc_hdr = self._login("accountant", ["MCH-HH"])
        acc_res = self.client.post(
            "/api/integrations/zalo/set-webhook",
            headers=acc_hdr,
            json={"webhook_url": "https://dosana-api.onrender.com/api/integrations/zalo/webhook"},
        )
        self.assertEqual(acc_res.status_code, 403)

        # rm_vpbank -> 403, never calls outbound setWebhook
        rm_hdr = self._login("rm_vpbank", ["MCH-HH"])
        rm_res = self.client.post(
            "/api/integrations/zalo/set-webhook",
            headers=rm_hdr,
            json={"webhook_url": "https://dosana-api.onrender.com/api/integrations/zalo/webhook"},
        )
        self.assertEqual(rm_res.status_code, 403)
        self.assertEqual(self.fake_zalo.registered_webhooks, [])

        # merchant_owner status does not leak secrets
        owner_hdr = self._login("merchant_owner", ["MCH-HH"])
        status_res = self.client.get("/api/integrations/zalo/status", headers=owner_hdr)
        self.assertEqual(status_res.status_code, 200)
        status_body = status_res.json()
        self.assertTrue(status_body["bot_configured"])
        self.assertTrue(status_body["webhook_secret_configured"])
        self.assertNotIn("123456789012:fake-token", json.dumps(status_body))
        self.assertNotIn(self.secret, json.dumps(status_body))

        # Reject non-HTTPS, localhost, private IP, link-local, embedded creds, malformed URLs/ports
        bad_urls = [
            "http://dosana-api.onrender.com/webhook",
            "https://localhost/api/integrations/zalo/webhook",
            "https://127.0.0.1/api/integrations/zalo/webhook",
            "https://[::1]/api/integrations/zalo/webhook",
            "https://[::1/webhook",
            "https://dosana-api.onrender.com:99999/webhook",
            "https://dosana-api.onrender.com:abc/webhook",
            "https://10.0.0.5/api/integrations/zalo/webhook",
            "https://169.254.169.254/latest/meta-data",
            "https://user:pass@dosana-api.onrender.com/webhook",
            "https://internal-service/webhook",
        ]
        for bad_url in bad_urls:
            bad_res = self.client.post(
                "/api/integrations/zalo/set-webhook",
                headers=owner_hdr,
                json={"webhook_url": bad_url},
            )
            self.assertEqual(bad_res.status_code, 400, f"Expected 400 for {bad_url}")
        self.assertEqual(self.fake_zalo.registered_webhooks, [])

        # Reject bad secret (too short or invalid chars) & unconfigured token -> 400
        bad_secret_cfg = Config(
            dataset_dir=Path(self._tmp.name),
            output_db=self.db_path,
            as_of_date=date(2026, 12, 2),
            timezone=load_timezone("Asia/Ho_Chi_Minh"),
            auth_secret="test-auth-secret-zalo",
            zalo_bot_webhook_secret="short",
        )
        bad_secret_fake = _FakeZaloBotClient(configured=True)
        bad_secret_api = TestClient(
            create_app(container=build_container(bad_secret_cfg, zalo_bot_client=bad_secret_fake))
        )
        bad_secret_hdr = self._login("merchant_owner", ["MCH-HH"], client=bad_secret_api)
        res_short = bad_secret_api.post(
            "/api/integrations/zalo/set-webhook",
            headers=bad_secret_hdr,
            json={"webhook_url": "https://dosana-api.onrender.com/api/integrations/zalo/webhook"},
        )
        self.assertEqual(res_short.status_code, 400)
        self.assertEqual(bad_secret_fake.registered_webhooks, [])

        unconf_fake = _FakeZaloBotClient(configured=False)
        unconf_api = TestClient(
            create_app(container=build_container(self.cfg, zalo_bot_client=unconf_fake))
        )
        unconf_hdr = self._login("merchant_owner", ["MCH-HH"], client=unconf_api)
        res_unconf = unconf_api.post(
            "/api/integrations/zalo/set-webhook",
            headers=unconf_hdr,
            json={"webhook_url": "https://dosana-api.onrender.com/api/integrations/zalo/webhook"},
        )
        self.assertEqual(res_unconf.status_code, 400)
        self.assertEqual(unconf_fake.registered_webhooks, [])

        # Valid merchant_owner + public HTTPS URL -> 200
        ok_res = self.client.post(
            "/api/integrations/zalo/set-webhook",
            headers=owner_hdr,
            json={"webhook_url": "https://dosana-api.onrender.com/api/integrations/zalo/webhook"},
        )
        self.assertEqual(ok_res.status_code, 200)
        self.assertTrue(ok_res.json()["ok"])
        self.assertEqual(len(self.fake_zalo.registered_webhooks), 1)
        self.assertEqual(self.fake_zalo.registered_webhooks[0]["secret_token"], self.secret)

    def test_container_notifier_timeout_bound_weakkey_cleanup_and_display_name_config(self) -> None:
        bounded_cfg = Config(
            dataset_dir=Path(self._tmp.name),
            output_db=self.db_path,
            as_of_date=date(2026, 12, 2),
            timezone=load_timezone("Asia/Ho_Chi_Minh"),
            alert_webhook_timeout_seconds=1.5,
            zalo_bot_token="123456789012:token",
        )
        container = build_container(bounded_cfg)
        notifier = container.get_notifier()
        self.assertIsInstance(notifier, HttpNotificationAdapter)
        assert isinstance(notifier, HttpNotificationAdapter)
        self.assertIsInstance(notifier._zalo_bot_client, HttpZaloBotClient)
        assert isinstance(notifier._zalo_bot_client, HttpZaloBotClient)
        self.assertLessEqual(notifier._zalo_bot_client._timeout, 5.0)
        self.assertAlmostEqual(notifier._zalo_bot_client._timeout, 1.5)

        # WeakKeyDictionary releases custom client state on GC
        gc.collect()
        before_count = len(_SHARED_ZALO_STATE_BY_CLIENT)
        ephemeral = _FakeZaloBotClient(configured=True)
        ephemeral_ref = weakref.ref(ephemeral)
        c_tmp = build_container(self.cfg, zalo_bot_client=ephemeral)
        c_tmp.get_zalo_bot_service()
        self.assertIn(ephemeral, _SHARED_ZALO_STATE_BY_CLIENT)
        self.assertEqual(len(_SHARED_ZALO_STATE_BY_CLIENT), before_count + 1)
        del c_tmp
        del ephemeral
        gc.collect()
        self.assertIsNone(ephemeral_ref())
        self.assertEqual(len(_SHARED_ZALO_STATE_BY_CLIENT), before_count)

        # Config.from_env reads ZALO_BOT_DISPLAY_NAME
        with patch.dict(os.environ, {"ZALO_BOT_DISPLAY_NAME": "DOSANA Trợ Lý"}):
            env_cfg = Config.from_env()
            self.assertEqual(env_cfg.zalo_bot_display_name, "DOSANA Trợ Lý")

    def test_lru_state_bounds_enforced(self) -> None:
        svc = self.container.get_zalo_bot_service()
        for i in range(MAX_DEDUPE_MESSAGE_IDS + 20):
            svc._is_duplicate_message(f"m-{i}")
        self.assertLessEqual(len(svc._state["seen_message_ids"]), MAX_DEDUPE_MESSAGE_IDS)

        for i in range(MAX_CHAT_MERCHANTS + 20):
            svc._set_chat_merchant(f"chat-{i}", "MCH-HH")
        self.assertLessEqual(len(svc._state["chat_merchants"]), MAX_CHAT_MERCHANTS)

        for i in range(MAX_CHAT_HISTORIES + 20):
            svc._append_history(
                f"chat-{i}",
                "MCH-HH",
                user_text="hi",
                assistant_text="hello",
            )
        self.assertLessEqual(len(svc._state["chat_histories"]), MAX_CHAT_HISTORIES)


class HttpZaloBotClientUnitTests(unittest.TestCase):
    def test_send_message_utf16_chunks_emoji_advisory_suffix_and_mid_chunk_stop(self) -> None:
        captured: list[tuple[str, dict[str, Any]]] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append((str(request.url), json.loads(request.content.decode("utf-8"))))
            return httpx.Response(200, json={"ok": True, "result": {"message_id": "m1"}})

        adapter = HttpZaloBotClient(
            bot_token="123456789012:SECRET_TOKEN_XYZ",
            api_base_url="https://bot-api.zaloplatforms.com",
            client=httpx.Client(transport=httpx.MockTransport(handler)),
        )

        # >6000 chars + emojis (each emoji is 2 UTF-16 code units!)
        long_text = ("🚨💰 Đơn SIM-MCH-202612020001 lệch SĐT 0901234567 " * 200).strip()
        res = adapter.send_message(chat_id="chat-42", text=long_text)
        self.assertTrue(res["ok"])
        self.assertLessEqual(res["chunks_sent"], MAX_ZALO_CHUNKS)
        self.assertEqual(len(captured), MAX_ZALO_CHUNKS)
        for _, payload in captured:
            self.assertEqual(payload["chat_id"], "chat-42")
            self.assertLessEqual(_utf16_len(payload["text"]), MAX_ZALO_TEXT_CHARS)
            self.assertNotIn("0901234567", payload["text"])
        # Advisory-only disclaimer preserved on truncated final chunk & SIM ID intact
        self.assertIn("SIM-MCH-202612020001", captured[0][1]["text"])
        self.assertIn("Chỉ mang tính tham khảo", captured[-1][1]["text"])
        self.assertIn("advisory-only", captured[-1][1]["text"])

        # Mid-chunk error stops early with ok=False and chunks_sent=1
        calls = {"n": 0}

        def mid_fail_handler(_request: httpx.Request) -> httpx.Response:
            calls["n"] += 1
            if calls["n"] == 1:
                return httpx.Response(200, json={"ok": True})
            return httpx.Response(500, json={"ok": False, "description": "Server error"})

        mid_adapter = HttpZaloBotClient(
            bot_token="123456789012:SECRET_TOKEN_XYZ",
            client=httpx.Client(transport=httpx.MockTransport(mid_fail_handler)),
        )
        mid_res = mid_adapter.send_message(chat_id="chat-42", text=long_text)
        self.assertFalse(mid_res["ok"])
        self.assertEqual(mid_res["chunks_sent"], 1)
        self.assertEqual(calls["n"], 2)

    def test_strict_zalo_checks_pre_mask_token_redaction_and_invalid_url(self) -> None:
        numeric_token = "123456789012:AAH_SECRET_TAIL_99"

        # 1. HTTP 200 HTML -> ok=False
        html_adapter = HttpZaloBotClient(
            bot_token=numeric_token,
            client=httpx.Client(
                transport=httpx.MockTransport(
                    lambda _r: httpx.Response(200, text="<html>502 Bad Gateway</html>")
                )
            ),
        )
        self.assertFalse(html_adapter.send_message(chat_id="c1", text="hi")["ok"])

        # 2. HTTP 200 {"ok": false} with numeric-prefix token echoed -> redacted BEFORE mask_text
        false_adapter = HttpZaloBotClient(
            bot_token=numeric_token,
            client=httpx.Client(
                transport=httpx.MockTransport(
                    lambda _r: httpx.Response(
                        200,
                        json={
                            "ok": False,
                            "description": f"Bad token {numeric_token} for phone 0912345678",
                        },
                    )
                )
            ),
        )
        false_res = false_adapter.send_message(chat_id="c1", text="hi")
        self.assertFalse(false_res["ok"])
        self.assertNotIn("AAH_SECRET_TAIL_99", false_res["detail"])
        self.assertNotIn("123456789012", false_res["detail"])
        self.assertNotIn("0912345678", false_res["detail"])
        self.assertIn("[REDACTED]", false_res["detail"])

        # 3. HTTP 200 {"error": -201} -> ok=False
        err_code_adapter = HttpZaloBotClient(
            bot_token=numeric_token,
            client=httpx.Client(
                transport=httpx.MockTransport(
                    lambda _r: httpx.Response(
                        200,
                        json={"error": -201, "message": f"Invalid {numeric_token}"},
                    )
                )
            ),
        )
        err_code_res = err_code_adapter.send_message(chat_id="c1", text="hi")
        self.assertFalse(err_code_res["ok"])
        self.assertNotIn("AAH_SECRET_TAIL_99", err_code_res["detail"])

        # 4. HTTP 200 {} (missing ok/error) -> ok=False
        empty_adapter = HttpZaloBotClient(
            bot_token=numeric_token,
            client=httpx.Client(
                transport=httpx.MockTransport(lambda _r: httpx.Response(200, json={}))
            ),
        )
        self.assertFalse(empty_adapter.send_message(chat_id="c1", text="hi")["ok"])

        # 5. httpx.InvalidURL handled cleanly without crashing or leaking token
        def invalid_url_handler(_r: httpx.Request) -> httpx.Response:
            raise httpx.InvalidURL(f"Bad URL /bot{numeric_token}/sendMessage")

        inv_adapter = HttpZaloBotClient(
            bot_token=numeric_token,
            client=httpx.Client(transport=httpx.MockTransport(invalid_url_handler)),
        )
        inv_res = inv_adapter.send_message(chat_id="c1", text="hi")
        self.assertFalse(inv_res["ok"])
        self.assertEqual(inv_res["status_code"], 0)
        self.assertNotIn("AAH_SECRET_TAIL_99", inv_res["detail"])

    def test_httpx_and_httpcore_log_filters_redact_bot_token(self) -> None:
        secret_tok = "987654321098:LOG_SECRET_TOKEN_77"
        _ = HttpZaloBotClient(bot_token=secret_tok)

        for logger_name in ("httpx", "httpcore", "httpcore.http11"):
            target_logger = logging.getLogger(logger_name)
            record = target_logger.makeRecord(
                logger_name,
                logging.INFO,
                __file__,
                1,
                "HTTP Request: %s %s %r",
                (
                    "POST",
                    httpx.URL(f"https://bot-api.zaloplatforms.com/bot{secret_tok}/sendMessage"),
                    "HTTP/1.1 200 OK",
                ),
                None,
            )
            for flt in target_logger.filters:
                flt.filter(record)
            rendered = record.getMessage()
            self.assertIn("/bot[REDACTED]/sendMessage", rendered)
            self.assertNotIn(secret_tok, rendered)
            self.assertNotIn("LOG_SECRET_TOKEN_77", rendered)

    def test_preserve_literal_keeps_chat_id_while_masking_other_pii_and_shared_deadline(self) -> None:
        sent: list[str] = []

        def handler(request: httpx.Request) -> httpx.Response:
            sent.append(json.loads(request.content.decode("utf-8"))["text"])
            return httpx.Response(200, json={"ok": True})

        adapter = HttpZaloBotClient(
            bot_token="123456789012:TOK",
            client=httpx.Client(transport=httpx.MockTransport(handler)),
        )
        adapter.send_message(
            chat_id="2452345234523452345",
            text=(
                "ID: 2452345234523452345 | SĐT 0912345678 | STK 112233445566 | "
                "a@b.co | ord-admin@shop.vn | sim-billing@shop.vn | SIM-MCH-202612020001"
            ),
            preserve_literal="2452345234523452345",
        )
        self.assertEqual(len(sent), 1)
        self.assertIn("2452345234523452345", sent[0])
        self.assertIn("SIM-MCH-202612020001", sent[0])
        self.assertNotIn("0912345678", sent[0])
        self.assertNotIn("112233445566", sent[0])
        self.assertNotIn("a@b.co", sent[0])
        self.assertNotIn("ord-admin@shop.vn", sent[0])
        self.assertNotIn("ord-admin", sent[0])
        self.assertNotIn("sim-billing@shop.vn", sent[0])
        self.assertNotIn("sim-billing", sent[0])

        # Shared deadline across chunks stops when budget is exhausted
        def slow_handler(_request: httpx.Request) -> httpx.Response:
            time.sleep(0.25)
            return httpx.Response(200, json={"ok": True})

        bounded = HttpZaloBotClient(
            bot_token="123456789012:TOK",
            timeout_seconds=0.2,
            client=httpx.Client(transport=httpx.MockTransport(slow_handler)),
        )
        multi_chunk_text = ("Dòng thử nghiệm deadline " * 120).strip()
        timeout_res = bounded.send_message(chat_id="c1", text=multi_chunk_text)
        self.assertFalse(timeout_res["ok"])
        self.assertEqual(timeout_res["chunks_sent"], 1)


if __name__ == "__main__":
    unittest.main()
