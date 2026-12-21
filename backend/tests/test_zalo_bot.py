"""Unit and API tests for 2-way Zalo Bot Platform integration."""

from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path
from typing import Any

import httpx
from fastapi.testclient import TestClient

from app.config import Config, load_timezone
from app.container import build_container
from app.infrastructure.zalo_bot_client import HttpZaloBotClient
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
                ],
            )
            conn.executemany(
                "INSERT INTO merchant_channel_kpis VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    ("MCH-HH", "SHOPEE", 3, 1, 1, 0.333333, 3000000, 60000, 0.02, 2.0, 1, 1485000, 1985000, -500000, "2026-12-02"),
                    ("MCH-SME", "WEB", 2, 1, 0, 0.5, 2500000, 50000, 0.02, 2.0, 1, 1800000, 1800000, 0, "2026-12-02"),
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
    def __init__(self, *, configured: bool = True, fail_send: bool = False) -> None:
        self.configured = configured
        self.fail_send = fail_send
        self.sent_messages: list[dict[str, str]] = []
        self.registered_webhooks: list[dict[str, str]] = []

    def is_configured(self) -> bool:
        return self.configured

    def send_message(self, *, chat_id: str, text: str) -> dict[str, Any]:
        self.sent_messages.append({"chat_id": chat_id, "text": text})
        if self.fail_send:
            return {"ok": False, "status_code": 502, "detail": "Mock send failure"}
        return {"ok": True, "status_code": 200, "detail": "Sent via fake Zalo Bot"}

    def set_webhook(self, *, url: str, secret_token: str) -> dict[str, Any]:
        self.registered_webhooks.append({"url": url, "secret_token": secret_token})
        return {"ok": True, "status_code": 200, "detail": "Webhook set via fake Zalo Bot"}


class _FakeAiAdvisor:
    def __init__(self) -> None:
        self.queries: list[dict[str, Any]] = []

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
        order_id = (query_payload.get("page_context") or {}).get("order_id")
        return {
            "thread_id": query_payload["thread_id"],
            "status": "answered",
            "answer": (
                f"Đơn {order_id or 'tổng quan'} đang lệch 1.485.000 đ (SĐT test 0912345678 sẽ được ẩn)."
            ),
            "evidence_refs": ["SETT-001", "ORD-HH-BIG"],
            "advisory_only": True,
            "disclaimer": "Chỉ mang tính tham khảo — cần xác nhận trước khi hành động.",
        }

    def get_investigation(self, investigation_id: str, *, merchant_id: str) -> dict | None:
        return None


def _text_event(
    text: str,
    *,
    chat_id: str = "6ede9afa66b88fe6d6a9",
    message_id: str = "msg-1",
    is_bot: bool = False,
) -> dict[str, Any]:
    return {
        "event_name": "message.text.received",
        "message": {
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
                "chat_type": "PRIVATE",
            },
            "text": text,
        },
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
            zalo_bot_token="123456:fake-token",
            zalo_bot_webhook_secret=self.secret,
            zalo_bot_default_chat_id="6ede9afa66b88fe6d6a9",
            zalo_bot_default_merchant_id="MCH-HH",
        )
        self.container = build_container(
            self.cfg,
            ai_advisor=self.fake_ai,
            zalo_bot_client=self.fake_zalo,
        )
        self.client = TestClient(create_app(container=self.container))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _login(self, profile: str = "merchant_owner", merchant_ids: list[str] | None = None) -> dict[str, str]:
        res = self.client.post(
            "/api/auth/demo",
            json={
                "profile": profile,
                "merchant_ids": merchant_ids or ["MCH-HH", "MCH-SME"],
                "display_name": "Chủ Shop Demo",
            },
        )
        self.assertEqual(res.status_code, 200)
        return {"X-Session-Token": res.json()["session_token"]}

    def _grant_ai_consent(self, merchant_id: str) -> None:
        hdr = self._login("merchant_owner", [merchant_id])
        res = self.client.post(
            f"/api/merchants/{merchant_id}/consent",
            headers=hdr,
            json={"purpose": "ai_explanation", "granted": True, "representative_name": "Chủ Shop"},
        )
        self.assertEqual(res.status_code, 200)

    def test_webhook_rejects_missing_or_wrong_secret_fail_closed(self) -> None:
        res_missing = self.client.post("/api/integrations/zalo/webhook", json=_text_event("/help"))
        self.assertEqual(res_missing.status_code, 403)

        res_wrong = self.client.post(
            "/api/integrations/zalo/webhook",
            headers={"X-Bot-Api-Secret-Token": "wrong-secret"},
            json=_text_event("/help"),
        )
        self.assertEqual(res_wrong.status_code, 403)
        self.assertEqual(self.fake_zalo.sent_messages, [])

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

    def test_webhook_ignores_bot_messages_and_deduplicates_retries(self) -> None:
        hdr = {"X-Bot-Api-Secret-Token": self.secret}

        res_bot = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("hello", message_id="msg-bot", is_bot=True),
        )
        self.assertEqual(res_bot.status_code, 200)
        self.assertFalse(res_bot.json()["accepted"])
        self.assertEqual(len(self.fake_zalo.sent_messages), 0)

        # First delivery succeeds
        res_1 = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/id", message_id="msg-dup-1"),
        )
        self.assertEqual(res_1.status_code, 200)
        self.assertTrue(res_1.json()["queued"])
        self.assertEqual(len(self.fake_zalo.sent_messages), 1)
        self.assertIn("6ede9afa66b88fe6d6a9", self.fake_zalo.sent_messages[0]["text"])

        # Retry with same message_id is ignored
        res_2 = self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("/id", message_id="msg-dup-1"),
        )
        self.assertEqual(res_2.status_code, 200)
        self.assertFalse(res_2.json()["accepted"])
        self.assertEqual(len(self.fake_zalo.sent_messages), 1)

    def test_commands_help_shops_switch_and_summary(self) -> None:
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

        # Second turn includes prior conversation history
        self.client.post(
            "/api/integrations/zalo/webhook",
            headers=hdr,
            json=_text_event("Vậy bước tiếp theo nên làm gì?", message_id="ai-3"),
        )
        self.assertEqual(len(self.fake_ai.queries), 2)
        self.assertEqual(len(self.fake_ai.queries[1]["history"]), 2)

    def test_outbound_alert_dispatch_uses_zalo_bot_platform(self) -> None:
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

    def test_set_webhook_and_status_endpoints(self) -> None:
        auth_hdr = self._login("merchant_owner", ["MCH-HH"])

        status_res = self.client.get("/api/integrations/zalo/status", headers=auth_hdr)
        self.assertEqual(status_res.status_code, 200)
        status_body = status_res.json()
        self.assertTrue(status_body["bot_configured"])
        self.assertTrue(status_body["webhook_secret_configured"])
        self.assertNotIn("123456:fake-token", json.dumps(status_body))
        self.assertNotIn(self.secret, json.dumps(status_body))

        # Reject non-HTTPS webhook URL
        bad_res = self.client.post(
            "/api/integrations/zalo/set-webhook",
            headers=auth_hdr,
            json={"webhook_url": "http://localhost:8000/api/integrations/zalo/webhook"},
        )
        self.assertEqual(bad_res.status_code, 400)

        ok_res = self.client.post(
            "/api/integrations/zalo/set-webhook",
            headers=auth_hdr,
            json={"webhook_url": "https://dosana-api.onrender.com/api/integrations/zalo/webhook"},
        )
        self.assertEqual(ok_res.status_code, 200)
        self.assertTrue(ok_res.json()["ok"])
        self.assertEqual(len(self.fake_zalo.registered_webhooks), 1)
        self.assertEqual(self.fake_zalo.registered_webhooks[0]["secret_token"], self.secret)


class HttpZaloBotClientUnitTests(unittest.TestCase):
    def test_send_message_chunks_masks_pii_and_redacts_token(self) -> None:
        captured: list[tuple[str, dict[str, Any]]] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append((str(request.url), json.loads(request.content.decode("utf-8"))))
            return httpx.Response(200, json={"ok": True, "result": {"message_id": "m1"}})

        http_client = httpx.Client(transport=httpx.MockTransport(handler))
        adapter = HttpZaloBotClient(
            bot_token="SECRET_TOKEN_XYZ",
            api_base_url="https://bot-api.zaloplatforms.com",
            client=http_client,
        )

        long_text = ("Dòng đối soát 0901234567 " * 120).strip()
        res = adapter.send_message(chat_id="chat-42", text=long_text)
        self.assertTrue(res["ok"])
        self.assertGreaterEqual(res["chunks_sent"], 2)
        self.assertTrue(
            all(url == "https://bot-api.zaloplatforms.com/botSECRET_TOKEN_XYZ/sendMessage" for url, _ in captured)
        )
        for _, payload in captured:
            self.assertEqual(payload["chat_id"], "chat-42")
            self.assertLessEqual(len(payload["text"]), 2000)
            self.assertNotIn("0901234567", payload["text"])

        # Token redaction on error description
        def err_handler(_request: httpx.Request) -> httpx.Response:
            return httpx.Response(401, json={"ok": False, "description": "Invalid token SECRET_TOKEN_XYZ"})

        err_adapter = HttpZaloBotClient(
            bot_token="SECRET_TOKEN_XYZ",
            client=httpx.Client(transport=httpx.MockTransport(err_handler)),
        )
        err_res = err_adapter.send_message(chat_id="chat-42", text="test")
        self.assertFalse(err_res["ok"])
        self.assertNotIn("SECRET_TOKEN_XYZ", err_res["detail"])


if __name__ == "__main__":
    unittest.main()
