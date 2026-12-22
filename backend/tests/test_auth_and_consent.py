"""Unit & API tests for Package 2 signed sessions, RBAC, purpose-separated consent & fail-closed DB enforcement."""

from __future__ import annotations

import base64
import json
import re
import sqlite3
import tempfile
import time
import unittest
from datetime import date, datetime
from pathlib import Path
from typing import Any
from unittest import mock

from fastapi.testclient import TestClient

from app.application.ai_bridge_service import AiBridgeService
from app.application.auth_service import AuthService
from app.application.errors import AuthenticationError, AuthorizationError
from app.config import Config, load_timezone
from app.container import build_container
from app.domain.models import (
    Contract,
    Dataset,
    Merchant,
    Payment,
    SalesOrder,
)
from app.ingest.quarantine import QuarantineReport
from app.main import create_app
from app.pipeline import run_pipeline

TZ = load_timezone("Asia/Ho_Chi_Minh")


def _make_fake_google_jwt(payload: dict[str, Any]) -> str:
    def _b64(obj: dict[str, Any]) -> str:
        raw = json.dumps(obj, separators=(",", ":")).encode("utf-8")
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")

    return f"{_b64({'alg': 'RS256', 'typ': 'JWT'})}.{_b64(payload)}.fake-signature"


def _build_two_merchant_dataset() -> Dataset:
    def _order(oid: str, mid: str) -> SalesOrder:
        return SalesOrder(
            order_id=oid,
            merchant_id=mid,
            channel_code="WEB",
            channel_order_ref=f"REF-{oid}",
            order_time=datetime(2026, 11, 2, 10, 0, tzinfo=TZ),
            fulfillment_status="delivered",
            promise_deliver_by=None,
            delivered_at=None,
            cancelled_at=None,
            oms_payment_status="paid",
            oms_settlement_status="",
            oms_paid_amount_vnd=200000,
            gmv_vnd=200000,
            discount_merchant_vnd=0,
            discount_platform_vnd=0,
            shipping_customer_vnd=0,
            shipping_merchant_vnd=0,
            seller_basis_vnd=200000,
            customer_payable_vnd=200000,
            vat_rate_bps=0,
        )

    o1 = _order("ORD-10001", "MCH-011")
    o2 = _order("ORD-20002", "MCH-030")
    p1 = Payment(
        "PAY-1", "MCH-011", "ORD-10001", "WEB", "VNPAY", "QR_GATEWAY", "TXN-1", "REF-ORD-10001",
        o1.order_time, o1.order_time, "success", 200000, 2000, 198000, "",
    )
    c1 = Contract(
        "CTR-1", "MCH-011", "QR", "VNPAY", "QR_GATEWAY", date(2026, 9, 1), None,
        100, 0, 0, 0, 0, 1, 17,
    )
    return Dataset(
        counts={"sales_orders": 2},
        tables={"bank_statement": ()},
        merchants={
            "MCH-011": Merchant("MCH-011", "Denim Dust", "company", ("WEB",), True),
            "MCH-018": Merchant("MCH-018", "Tiệm Bánh Mì", "household", ("WEB",), True),
            "MCH-030": Merchant("MCH-030", "Other Shop", "company", ("WEB",), True),
        },
        orders={"ORD-10001": o1, "ORD-20002": o2},
        payments=(p1,),
        cod_shipments={},
        settlements={},
        settlement_lines=(),
        contracts=(c1,),
        sla_policies={},
        practice=(),
        quarantine=QuarantineReport(),
    )


class _RecordingAiPort:
    def __init__(self) -> None:
        self.last_payload: dict[str, Any] = {}
        self.call_count: int = 0

    def explain_order(self, order_payload: dict) -> dict:
        self.call_count += 1
        self.last_payload = order_payload
        return {"what_happened": "ok", "why": "ok", "next_step": "ok"}

    def generate_draft(self, draft_payload: dict) -> dict:
        self.call_count += 1
        self.last_payload = draft_payload
        return {"draft_type": draft_payload["draft_type"], "content": "draft"}

    def suggest_vpbank(self, order_payload: dict) -> dict:
        self.call_count += 1
        self.last_payload = order_payload
        return {"service": "MerchantQR"}

    def advise_vpbank(self, advisory_payload: dict) -> dict:
        self.call_count += 1
        self.last_payload = advisory_payload
        return {"merchant_id": advisory_payload["merchant_id"], "recommendations": []}

    def summarize_period(self, summary_payload: dict) -> dict:
        self.call_count += 1
        self.last_payload = summary_payload
        return {"period_label": "2026-11", "summary_points": []}

    def summarize_cashflow(self, cashflow_payload: dict) -> dict:
        self.call_count += 1
        self.last_payload = cashflow_payload
        return {"perspective": cashflow_payload.get("perspective", "merchant"), "summary_points": []}

    def assistant_query(self, query_payload: dict) -> dict:
        self.call_count += 1
        self.last_payload = query_payload
        return {
            "thread_id": query_payload["thread_id"],
            "status": "answered",
            "answer": "Verified",
            "ui_actions": [],
            "advisory_only": True,
            "disclaimer": "Advisory",
        }

    def get_investigation(self, investigation_id: str, *, merchant_id: str) -> dict | None:
        self.call_count += 1
        _ = (investigation_id, merchant_id)
        return None


class AuthServiceUnitTests(unittest.TestCase):
    def test_hmac_sign_verify_expiry_and_tamper_rejection(self) -> None:
        now = 1_760_000_000
        service = AuthService(
            secret="test-secret-key",
            demo_enabled=True,
            clock=lambda: now,
        )
        issued = service.issue_demo_session("sme_owner", ttl_seconds=300)
        self.assertEqual(issued.claims.actor_role, "merchant_owner")
        self.assertEqual(issued.claims.business_segment, "sme")

        verified = service.verify_token(issued.token, now=now + 10)
        self.assertEqual(verified.actor_role, "merchant_owner")
        self.assertEqual(verified.profile, "sme_owner")

        # Tampered signature -> 401 AuthenticationError
        tampered = issued.token[:-2] + ("AA" if not issued.token.endswith("AA") else "BB")
        with self.assertRaises(AuthenticationError):
            service.verify_token(tampered, now=now + 10)

        # Expired token -> 401 AuthenticationError
        with self.assertRaises(AuthenticationError):
            service.verify_token(issued.token, now=now + 301)

    def test_verify_token_rejects_non_ascii_with_authentication_error(self) -> None:
        now = 1_760_000_000
        service = AuthService(
            secret="test-secret-key",
            demo_enabled=True,
            clock=lambda: now,
        )
        issued = service.issue_demo_session("merchant_owner", ttl_seconds=300)
        for bad_token in (
            "dosana.v1.tiếngviệt.sig",
            f"{issued.token[:-1]}é",
            "dosana.v1.abc.def\u2603",
        ):
            with self.subTest(bad_token=bad_token):
                with self.assertRaises(AuthenticationError):
                    service.verify_token(bad_token, now=now + 10)

    def test_demo_disabled_raises_authorization_error(self) -> None:
        service = AuthService(secret="s", demo_enabled=False)
        with self.assertRaises(AuthorizationError):
            service.issue_demo_session("merchant_owner")

        # Without a cryptographic google_verifier, Google login also fails closed 403 when demo disabled
        valid_jwt = _make_fake_google_jwt(
            {
                "sub": "u1",
                "iss": "https://accounts.google.com",
                "exp": int(time.time()) + 3600,
            }
        )
        with self.assertRaises(AuthorizationError):
            service.issue_google_session(valid_jwt)

    def test_google_jwt_requires_exp_and_iss_and_empty_scope_fails_closed(self) -> None:
        from app.application.auth_service import SessionClaims

        now = 1_760_000_000
        service = AuthService(secret="s", demo_enabled=True, clock=lambda: now)

        # Missing exp -> 401
        no_exp = _make_fake_google_jwt({"sub": "u1", "iss": "https://accounts.google.com"})
        with self.assertRaises(AuthenticationError):
            service.issue_google_session(no_exp)

        # Missing iss -> 401
        no_iss = _make_fake_google_jwt({"sub": "u1", "exp": now + 3600})
        with self.assertRaises(AuthenticationError):
            service.issue_google_session(no_iss)

        # Invalid iss -> 401
        bad_iss = _make_fake_google_jwt(
            {"sub": "u1", "iss": "https://evil.example", "exp": now + 3600}
        )
        with self.assertRaises(AuthenticationError):
            service.issue_google_session(bad_iss)

        # Empty authorized_merchant_ids fails closed in verify_token and require_merchant_access
        empty_claims = SessionClaims(
            sub="demo:merchant_owner",
            profile="merchant_owner",
            actor_role="merchant_owner",
            display_name="Owner",
            business_segment="household",
            auth_provider="demo",
            authorized_merchant_ids=(),
            issued_at=now,
            expires_at=now + 300,
        )
        empty_token = service._encode_claims(empty_claims)
        with self.assertRaises(AuthenticationError):
            service.verify_token(empty_token, now=now + 10)
        with self.assertRaises(AuthorizationError):
            AuthService.require_merchant_access(empty_claims, "MCH-011")


class AuthAndConsentApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "reconciliation.sqlite"
        cfg = Config(
            Path(self._tmp.name),
            self.db_path,
            date(2026, 12, 2),
            TZ,
            auth_secret="unit-test-hmac-secret",
            auth_demo_enabled=True,
            google_client_id="google-test-client.apps.googleusercontent.com",
        )
        run_pipeline(cfg, dataset=_build_two_merchant_dataset(), persist=True)
        self.ai_port = _RecordingAiPort()
        self.cfg = cfg
        self.app = create_app(container=build_container(cfg, ai_advisor=self.ai_port))
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_demo_google_and_me_auth_flows_and_demo_disabled_403(self) -> None:
        # 1. Demo login for sme_owner -> canonical merchant_owner
        res = self.client.post("/api/auth/demo", json={"profile": "sme_owner"})
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["actor_role"], "merchant_owner")
        self.assertEqual(body["business_segment"], "sme")
        self.assertEqual(body["authorized_merchant_ids"], ["MCH-011", "MCH-018", "MCH-030"])
        token = body["session_token"]

        # 2. /api/auth/me with valid, missing, and forged tokens
        self.assertEqual(
            self.client.get("/api/auth/me", headers={"X-Session-Token": token}).status_code,
            200,
        )
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)
        self.assertEqual(
            self.client.get("/api/auth/me", headers={"X-Session-Token": "dosana.v1.bad.sig"}).status_code,
            401,
        )

        # 3. Google ID token login with matching aud & valid exp (masks email/PII)
        valid_jwt = _make_fake_google_jwt(
            {
                "sub": "google-user-123",
                "aud": "google-test-client.apps.googleusercontent.com",
                "iss": "https://accounts.google.com",
                "exp": int(time.time()) + 3600,
                "name": "owner0912345678@company.vn",
            }
        )
        g_res = self.client.post(
            "/api/auth/google",
            json={"id_token": valid_jwt, "profile": "accountant"},
        )
        self.assertEqual(g_res.status_code, 200)
        g_body = g_res.json()
        self.assertEqual(g_body["actor_role"], "accountant")
        self.assertEqual(g_body["auth_provider"], "google")
        self.assertNotIn("@", g_body["display_name"])
        self.assertNotIn("0912345678", g_body["display_name"])

        # Wrong aud -> 401
        bad_aud_jwt = _make_fake_google_jwt(
            {"sub": "u", "aud": "wrong-client", "exp": int(time.time()) + 3600}
        )
        self.assertEqual(
            self.client.post("/api/auth/google", json={"id_token": bad_aud_jwt}).status_code,
            401,
        )

        # 4. AUTH_DEMO_ENABLED=false disables /api/auth/demo -> 403
        disabled_cfg = Config(
            Path(self._tmp.name),
            self.db_path,
            date(2026, 12, 2),
            TZ,
            auth_secret="unit-test-hmac-secret",
            auth_demo_enabled=False,
        )
        disabled_client = TestClient(
            create_app(container=build_container(disabled_cfg, ai_advisor=self.ai_port))
        )
        self.assertEqual(
            disabled_client.post("/api/auth/demo", json={"profile": "merchant_owner"}).status_code,
            403,
        )

    def test_rm_scope_enforcement_and_unauthorized_merchant_blocked(self) -> None:
        # Requesting unknown merchant_ids falls back to known preferred merchants (never returns unknown IDs)
        unknown_req = self.client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-UNKNOWN-999"]},
        ).json()
        self.assertNotIn("MCH-UNKNOWN-999", unknown_req["authorized_merchant_ids"])
        self.assertTrue(unknown_req["authorized_merchant_ids"])

        owner_token = self.client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-011"]},
        ).json()["session_token"]
        owner_headers = {"X-Session-Token": owner_token}

        rm_token = self.client.post(
            "/api/auth/demo",
            json={"profile": "rm_vpbank", "merchant_ids": ["MCH-011"]},
        ).json()["session_token"]
        headers = {"X-Session-Token": rm_token}

        # Unauthenticated POST /consent -> 401
        self.assertEqual(
            self.client.post(
                "/api/merchants/MCH-011/consent",
                json={"purpose": "vpbank_sharing", "granted": True},
            ).status_code,
            401,
        )

        # RM sees only authorized merchants in list
        merchants = self.client.get("/api/merchants", headers=headers).json()
        self.assertEqual([m["merchant_id"] for m in merchants], ["MCH-011"])

        # RM blocked on dashboard, advise-vpbank, period-summary before vpbank_sharing is granted -> 403
        self.assertEqual(
            self.client.get("/api/merchants/MCH-011/dashboard", headers=headers).status_code,
            403,
        )
        self.assertEqual(
            self.client.post("/api/merchants/MCH-011/vpbank-advisory", headers=headers, json={}).status_code,
            403,
        )
        self.assertEqual(
            self.client.post("/api/merchants/MCH-011/period-summary", headers=headers, json={}).status_code,
            403,
        )

        # Grant ai_explanation only -> RM STILL blocked on dashboard & AI endpoints -> 403
        self.assertEqual(
            self.client.post(
                "/api/merchants/MCH-011/consent",
                headers=owner_headers,
                json={"purpose": "ai_explanation", "granted": True},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get("/api/merchants/MCH-011/dashboard", headers=headers).status_code,
            403,
        )
        self.assertEqual(
            self.client.post("/api/merchants/MCH-011/vpbank-advisory", headers=headers, json={}).status_code,
            403,
        )
        self.assertEqual(
            self.client.post("/api/merchants/MCH-011/period-summary", headers=headers, json={}).status_code,
            403,
        )

        # Grant vpbank_sharing -> RM allowed on dashboard, advise-vpbank, period-summary of authorized merchant
        self.assertEqual(
            self.client.post(
                "/api/merchants/MCH-011/consent",
                headers=owner_headers,
                json={"purpose": "vpbank_sharing", "granted": True},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get("/api/merchants/MCH-011/dashboard", headers=headers).status_code,
            200,
        )
        self.assertEqual(
            self.client.post("/api/merchants/MCH-011/vpbank-advisory", headers=headers, json={}).status_code,
            200,
        )
        self.assertEqual(
            self.client.post("/api/merchants/MCH-011/period-summary", headers=headers, json={}).status_code,
            200,
        )
        self.assertEqual(
            self.client.get("/api/merchants/MCH-030/dashboard", headers=headers).status_code,
            403,
        )

        # RM blocked from order-level endpoints (SC-2 / SC-3 / audit-logs / investigations) & consent writes -> 403
        self.assertEqual(
            self.client.get("/api/merchants/MCH-011/orders", headers=headers).status_code,
            403,
        )
        self.assertEqual(
            self.client.get("/api/merchants/MCH-011/audit-logs", headers=headers).status_code,
            403,
        )
        self.assertEqual(
            self.client.get("/api/orders/ORD-10001", headers=headers).status_code,
            403,
        )
        self.assertEqual(
            self.client.post("/api/orders/ORD-10001/explain", headers=headers, json={}).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(
                "/api/assistant/investigations/inv-1?merchant_id=MCH-011",
                headers=headers,
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(
                "/api/merchants/MCH-011/consent",
                headers=headers,
                json={"purpose": "vpbank_sharing", "granted": True},
            ).status_code,
            403,
        )

    def test_purpose_separated_consent_persistence_audit_and_fail_closed_enforcement(self) -> None:
        owner_token = self.client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-011"]},
        ).json()["session_token"]
        owner_headers = {"X-Session-Token": owner_token}

        rm_token = self.client.post(
            "/api/auth/demo",
            json={"profile": "rm_vpbank", "merchant_ids": ["MCH-011"]},
        ).json()["session_token"]
        rm_headers = {"X-Session-Token": rm_token}

        query_body = {
            "thread_id": "t-sec-01",
            "question": "Check anomalies",
            "actor_role": "merchant_owner",  # RM will try to spoof this!
            "authorized_merchant_ids": ["MCH-011", "MCH-030"],  # Client tries to spoof!
            "consent_ai_granted": True,  # Client tries to bypass DB PENDING!
            "consent_vpbank_granted": True,
            "page_context": {"screen_id": "SC-2", "merchant_id": "MCH-011"},
        }

        # 1. DB is PENDING -> fails closed 403 even though client sent consent_ai_granted=True
        self.assertEqual(
            self.client.post("/api/assistant/query", headers=owner_headers, json=query_body).status_code,
            403,
        )
        # Request without X-Session-Token (even with legacy consent_source="db") is rejected -> 401
        self.assertEqual(
            self.client.post(
                "/api/assistant/query",
                json={**query_body, "consent_source": "db"},
            ).status_code,
            401,
        )

        # 2. Grant ONLY data_processing -> writes merchant_consents + audit_logs; AI still 403!
        dp_res = self.client.post(
            "/api/merchants/MCH-011/consent",
            headers=owner_headers,
            json={
                "purpose": "data_processing",
                "granted": True,
                "representative_name": "Chủ shop 0912345678",
            },
        )
        self.assertEqual(dp_res.status_code, 200)
        dp_body = dp_res.json()
        self.assertTrue(dp_body["purposes"]["data_processing"])
        self.assertFalse(dp_body["purposes"]["ai_explanation"])
        self.assertFalse(dp_body["purposes"]["vpbank_sharing"])
        self.assertNotIn("0912345678", dp_body["representative_name"])

        # AI still blocked because data_processing != ai_explanation
        self.assertEqual(
            self.client.post("/api/assistant/query", headers=owner_headers, json=query_body).status_code,
            403,
        )

        # 3. Grant ai_explanation -> Owner AI query succeeds (200); RM still blocked (needs vpbank_sharing)
        ai_res = self.client.post(
            "/api/merchants/MCH-011/consent",
            headers=owner_headers,
            json={"purpose": "ai_explanation", "granted": True},
        )
        self.assertEqual(ai_res.status_code, 200)
        self.assertTrue(ai_res.json()["purposes"]["ai_explanation"])
        self.assertFalse(ai_res.json()["purposes"]["vpbank_sharing"])

        owner_ok = self.client.post("/api/assistant/query", headers=owner_headers, json=query_body)
        self.assertEqual(owner_ok.status_code, 200)
        # Server overrode spoofed authorized_merchant_ids
        self.assertEqual(self.ai_port.last_payload["authorized_merchant_ids"], ["MCH-011"])
        self.assertEqual(self.ai_port.last_payload["actor_role"], "merchant_owner")

        # RM still denied 403 because vpbank_sharing=False in DB
        self.assertEqual(
            self.client.post("/api/assistant/query", headers=rm_headers, json=query_body).status_code,
            403,
        )

        # 4. Grant vpbank_sharing -> RM succeeds AND server enforces actor_role="rm_vpbank"
        vp_res = self.client.post(
            "/api/merchants/MCH-011/consent",
            headers=owner_headers,
            json={"purpose": "vpbank_sharing", "granted": True},
        )
        self.assertEqual(vp_res.status_code, 200)
        rm_ok = self.client.post("/api/assistant/query", headers=rm_headers, json=query_body)
        self.assertEqual(rm_ok.status_code, 200)
        self.assertEqual(self.ai_port.last_payload["actor_role"], "rm_vpbank")
        self.assertEqual(self.ai_port.last_payload["authorized_merchant_ids"], ["MCH-011"])

        # Audit logs recorded all 3 consent events with masked PII
        logs = self.client.get("/api/merchants/MCH-011/audit-logs", headers=owner_headers).json()
        self.assertEqual(len(logs), 3)
        self.assertTrue(all(entry["order_id"] == "CONSENT" for entry in logs))
        self.assertNotIn("0912345678", json.dumps(logs))

        # 5. Revoke ai_explanation -> Owner AI blocked 403 immediately
        rev_ai = self.client.post(
            "/api/merchants/MCH-011/consent",
            headers=owner_headers,
            json={"purpose": "ai_explanation", "granted": False},
        )
        self.assertEqual(rev_ai.status_code, 200)
        self.assertFalse(rev_ai.json()["purposes"]["ai_explanation"])
        self.assertTrue(rev_ai.json()["purposes"]["data_processing"])
        self.assertEqual(
            self.client.post("/api/assistant/query", headers=owner_headers, json=query_body).status_code,
            403,
        )

        # 6. System-level REVOKED row cannot be self-re-enabled (403)
        con = sqlite3.connect(self.db_path)
        try:
            con.execute(
                "INSERT INTO merchant_consents VALUES ('CON-SYS-REV','MCH-011','System Admin','Thu hồi toàn bộ','REVOKED','2099-01-01T00:00:00+00:00')"
            )
            con.commit()
        finally:
            con.close()

        self.assertEqual(
            self.client.post(
                "/api/merchants/MCH-011/consent",
                headers=owner_headers,
                json={"purpose": "ai_explanation", "granted": True},
            ).status_code,
            403,
        )

    def test_seeded_future_timestamp_consent_folds_chronologically_by_rowid_and_monotonic_at(self) -> None:
        owner_token = self.client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-018"]},
        ).json()["session_token"]
        owner_headers = {"X-Session-Token": owner_token}

        # Seed a future-dated legacy GRANTED row (2026-12-02T00:00:00Z) for vpbank_sharing
        con = sqlite3.connect(self.db_path)
        try:
            con.execute(
                "INSERT INTO merchant_consents VALUES ('CON-SEED-FUTURE','MCH-018','Seed Rep','Chia sẻ dòng tiền VPBank','GRANTED','2026-12-02T00:00:00Z')"
            )
            con.commit()
        finally:
            con.close()

        # Revoking vpbank_sharing afterward must take effect even if host clock < 2026-12-02
        rev = self.client.post(
            "/api/merchants/MCH-018/consent",
            headers=owner_headers,
            json={"purpose": "vpbank_sharing", "granted": False},
        )
        self.assertEqual(rev.status_code, 200)
        rev_body = rev.json()
        self.assertFalse(rev_body["purposes"]["vpbank_sharing"])
        self.assertGreater(rev_body["at"], "2026-12-02T00:00:00+00:00")

        # GET /consent matches folded state (PENDING since no purpose remains active)
        get_res = self.client.get("/api/merchants/MCH-018/consent", headers=owner_headers)
        self.assertEqual(get_res.status_code, 200)
        self.assertEqual(get_res.json()["status"], "PENDING")

        # Granting data_processing keeps vpbank_sharing False and GET /consent reflects only data_processing
        dp = self.client.post(
            "/api/merchants/MCH-018/consent",
            headers=owner_headers,
            json={"purpose": "data_processing", "granted": True},
        )
        self.assertEqual(dp.status_code, 200)
        self.assertTrue(dp.json()["purposes"]["data_processing"])
        self.assertFalse(dp.json()["purposes"]["vpbank_sharing"])
        get_res2 = self.client.get("/api/merchants/MCH-018/consent", headers=owner_headers).json()
        self.assertEqual(get_res2["status"], "GRANTED")
        self.assertEqual(get_res2["purpose"], "data_processing")

    def test_auth_config_and_google_tokeninfo_verifier(self) -> None:
        import httpx
        from app.infrastructure.google_verifier import GoogleTokenInfoVerifier

        # Public auth config exposes client id & demo toggle without secrets
        cfg_res = self.client.get("/api/auth/config")
        self.assertEqual(cfg_res.status_code, 200)
        self.assertEqual(
            cfg_res.json(),
            {
                "google_client_id": "google-test-client.apps.googleusercontent.com",
                "demo_enabled": True,
            },
        )

        now = 1_760_000_000

        def _handler(request: httpx.Request) -> httpx.Response:
            token = request.url.params.get("id_token", "")
            if token == "a.b.good":
                return httpx.Response(
                    200,
                    json={
                        "sub": "1122334455",
                        "aud": "google-test-client.apps.googleusercontent.com",
                        "iss": "https://accounts.google.com",
                        "exp": str(now + 3600),
                        "name": "Huy Mai",
                        "email": "huy@gmail.com",
                    },
                )
            if token == "a.b.wrongaud":
                return httpx.Response(
                    200,
                    json={
                        "sub": "1122334455",
                        "aud": "other.apps.googleusercontent.com",
                        "iss": "https://accounts.google.com",
                        "exp": str(now + 3600),
                    },
                )
            if token == "a.b.expired":
                return httpx.Response(
                    200,
                    json={
                        "sub": "1122334455",
                        "aud": "google-test-client.apps.googleusercontent.com",
                        "iss": "https://accounts.google.com",
                        "exp": str(now - 10),
                    },
                )
            return httpx.Response(400, json={"error_description": "Invalid Value"})

        with httpx.Client(transport=httpx.MockTransport(_handler)) as mock_http:
            verifier = GoogleTokenInfoVerifier(
                expected_client_id="google-test-client.apps.googleusercontent.com",
                client=mock_http,
                clock=lambda: now,
            )
            claims = verifier("a.b.good")
            self.assertEqual(claims["sub"], "1122334455")
            self.assertEqual(claims["name"], "Huy Mai")
            self.assertNotIn("email", claims)

            for bad_tok in ("a.b.wrongaud", "a.b.expired", "a.b.rejected", "not-a-jwt"):
                with self.subTest(bad_tok=bad_tok):
                    with self.assertRaises(AuthenticationError):
                        verifier(bad_tok)

    def test_read_and_ai_endpoints_require_valid_session_token(self) -> None:
        cases: list[tuple[str, str, dict[str, Any] | None]] = [
            ("GET", "/api/merchants", None),
            ("GET", "/api/merchants/MCH-011/dashboard", None),
            ("GET", "/api/merchants/MCH-011/orders", None),
            ("GET", "/api/orders/ORD-10001", None),
            ("GET", "/api/merchants/MCH-011/audit-logs", None),
            ("GET", "/api/merchants/MCH-011/consent", None),
            ("GET", "/api/assistant/investigations/inv-001?merchant_id=MCH-011", None),
            ("POST", "/api/orders/ORD-10001/explain", {}),
            ("POST", "/api/orders/ORD-10001/draft", {"draft_type": "claim"}),
            ("POST", "/api/orders/ORD-10001/vpbank-suggestion", {}),
            (
                "POST",
                "/api/merchants/MCH-011/vpbank-advisory",
                {"business_type": "company", "channels": []},
            ),
            ("POST", "/api/merchants/MCH-011/period-summary", {"period_label": "2026-11"}),
            ("POST", "/api/merchants/MCH-011/cashflow-summary", {"perspective": "merchant"}),
            (
                "POST",
                "/api/assistant/query",
                {
                    "thread_id": "t-unauth",
                    "question": "Check",
                    "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-011"},
                },
            ),
        ]
        auth_variants: list[tuple[str, dict[str, str]]] = [
            ("missing_token", {}),
            ("invalid_token", {"X-Session-Token": "dosana.v1.invalid.signature"}),
        ]
        for method, path, body in cases:
            for auth_label, headers in auth_variants:
                with self.subTest(method=method, path=path, auth=auth_label):
                    kwargs: dict[str, Any] = {"headers": headers}
                    if body is not None:
                        kwargs["json"] = body
                    res = self.client.request(method, path, **kwargs)
                    self.assertEqual(res.status_code, 401)

    def test_all_non_public_api_routes_reject_unauthenticated_requests(self) -> None:
        public_api_paths = {
            "/api/auth/demo",
            "/api/auth/google",
            "/api/auth/config",
            "/api/integrations/zalo/webhook",
        }
        checked: list[tuple[str, str]] = []
        openapi_paths: dict[str, dict[str, Any]] = self.app.openapi().get("paths", {})
        for route_path, path_item in sorted(openapi_paths.items()):
            if not route_path.startswith("/api"):
                continue
            if route_path in public_api_paths:
                continue

            concrete_path = route_path
            for placeholder, value in (
                ("{merchant_id}", "MCH-011"),
                ("{order_id}", "ORD-10001"),
                ("{investigation_id}", "inv-001"),
            ):
                concrete_path = concrete_path.replace(placeholder, value)
            if "{" in concrete_path:
                concrete_path = re.sub(r"\{[^}]+\}", "test-id", concrete_path)

            for method_lower in sorted(path_item.keys()):
                method = method_lower.upper()
                if method not in ("GET", "POST", "PUT", "PATCH", "DELETE"):
                    continue
                checked.append((method, route_path))
                with self.subTest(method=method, path=route_path):
                    kwargs: dict[str, Any] = {}
                    if method in ("POST", "PUT", "PATCH"):
                        kwargs["json"] = {}
                    res = self.client.request(method, concrete_path, **kwargs)
                    self.assertEqual(
                        res.status_code,
                        401,
                        f"{method} {route_path} returned {res.status_code} without X-Session-Token",
                    )

        self.assertGreater(len(checked), 15)

    def test_owner_cannot_bypass_pending_db_consent_or_spoof_actor_role_in_body(self) -> None:
        owner_token = self.client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": ["MCH-011"]},
        ).json()["session_token"]
        owner_headers = {"X-Session-Token": owner_token}

        consent_res = self.client.get("/api/merchants/MCH-011/consent", headers=owner_headers)
        self.assertEqual(consent_res.status_code, 200)
        self.assertEqual(consent_res.json()["status"], "PENDING")

        spoofed_cases: list[tuple[str, dict[str, Any]]] = [
            (
                "/api/orders/ORD-10001/explain",
                {
                    "consent_granted": True,
                    "consent_ai_granted": True,
                    "consent_status": "GRANTED",
                    "actor_role": "rm_vpbank",
                },
            ),
            (
                "/api/orders/ORD-10001/draft",
                {
                    "draft_type": "claim",
                    "consent_granted": True,
                    "consent_ai_granted": True,
                    "actor_role": "rm_vpbank",
                },
            ),
            (
                "/api/orders/ORD-10001/vpbank-suggestion",
                {
                    "consent_granted": True,
                    "consent_ai_granted": True,
                    "actor_role": "rm_vpbank",
                },
            ),
            (
                "/api/merchants/MCH-011/vpbank-advisory",
                {
                    "business_type": "company",
                    "channels": [],
                    "consent_granted": True,
                    "consent_ai_granted": True,
                    "consent_vpbank_granted": True,
                    "actor_role": "rm_vpbank",
                },
            ),
            (
                "/api/merchants/MCH-011/period-summary",
                {
                    "period_label": "2026-11",
                    "consent_granted": True,
                    "consent_ai_granted": True,
                    "actor_role": "rm_vpbank",
                },
            ),
            (
                "/api/merchants/MCH-011/cashflow-summary",
                {
                    "perspective": "merchant",
                    "consent_granted": True,
                    "consent_ai_granted": True,
                    "actor_role": "rm_vpbank",
                },
            ),
            (
                "/api/assistant/query",
                {
                    "thread_id": "t-bypass-pending",
                    "question": "Tóm tắt đơn ORD-10001",
                    "consent_granted": True,
                    "consent_ai_granted": True,
                    "consent_vpbank_granted": True,
                    "consent_status": "GRANTED",
                    "actor_role": "rm_vpbank",
                    "page_context": {"screen_id": "SC-3", "merchant_id": "MCH-011"},
                },
            ),
        ]

        for path, body in spoofed_cases:
            with self.subTest(path=path):
                res = self.client.post(path, headers=owner_headers, json=body)
                self.assertEqual(res.status_code, 403)

        self.assertEqual(self.ai_port.call_count, 0)
        self.assertEqual(self.ai_port.last_payload, {})

        # Grant only ai_explanation in DB: spoofed vpbank consent & rm_vpbank role must be overridden
        grant_ai = self.client.post(
            "/api/merchants/MCH-011/consent",
            headers=owner_headers,
            json={"purpose": "ai_explanation", "granted": True},
        )
        self.assertEqual(grant_ai.status_code, 200)
        self.assertTrue(grant_ai.json()["purposes"]["ai_explanation"])
        self.assertFalse(grant_ai.json()["purposes"]["vpbank_sharing"])

        query_res = self.client.post(
            "/api/assistant/query",
            headers=owner_headers,
            json={
                "thread_id": "t-spoof-role-and-vpbank",
                "question": "Tóm tắt đơn ORD-10001",
                "consent_vpbank_granted": True,
                "actor_role": "rm_vpbank",
                "page_context": {"screen_id": "SC-3", "merchant_id": "MCH-011"},
            },
        )
        self.assertEqual(query_res.status_code, 200)
        self.assertEqual(self.ai_port.call_count, 1)
        self.assertEqual(self.ai_port.last_payload["actor_role"], "merchant_owner")
        self.assertIs(self.ai_port.last_payload["consent_vpbank_granted"], False)

    def test_rm_assistant_query_forwards_only_dual_consented_merchants(self) -> None:
        all_mids = ["MCH-011", "MCH-018", "MCH-030"]
        owner_login = self.client.post(
            "/api/auth/demo",
            json={"profile": "merchant_owner", "merchant_ids": all_mids},
        )
        self.assertEqual(owner_login.status_code, 200)
        self.assertEqual(owner_login.json()["authorized_merchant_ids"], all_mids)
        owner_headers = {"X-Session-Token": owner_login.json()["session_token"]}

        rm_login = self.client.post(
            "/api/auth/demo",
            json={"profile": "rm_vpbank", "merchant_ids": all_mids},
        )
        self.assertEqual(rm_login.status_code, 200)
        self.assertEqual(rm_login.json()["authorized_merchant_ids"], all_mids)
        rm_headers = {"X-Session-Token": rm_login.json()["session_token"]}

        # MCH-011 grants both ai_explanation and vpbank_sharing.
        for purpose in ("ai_explanation", "vpbank_sharing"):
            res = self.client.post(
                "/api/merchants/MCH-011/consent",
                headers=owner_headers,
                json={"purpose": purpose, "granted": True},
            )
            self.assertEqual(res.status_code, 200)

        # MCH-018 grants only ai_explanation (must be excluded for RM).
        res = self.client.post(
            "/api/merchants/MCH-018/consent",
            headers=owner_headers,
            json={"purpose": "ai_explanation", "granted": True},
        )
        self.assertEqual(res.status_code, 200)

        # MCH-030 has no consent yet (PENDING -> excluded).
        rm_query = {
            "thread_id": "t-rm-scope",
            "question": "Tóm tắt danh mục cửa hàng",
            "page_context": {"screen_id": "SC-7", "merchant_id": "MCH-011"},
        }
        rm_res = self.client.post(
            "/api/assistant/query", headers=rm_headers, json=rm_query
        )
        self.assertEqual(rm_res.status_code, 200)
        self.assertEqual(self.ai_port.last_payload["actor_role"], "rm_vpbank")
        self.assertEqual(
            self.ai_port.last_payload["authorized_merchant_ids"], ["MCH-011"]
        )

        # MCH-030 grants both consents -> RM sees MCH-011 and MCH-030 (MCH-018 still excluded).
        for purpose in ("ai_explanation", "vpbank_sharing"):
            res = self.client.post(
                "/api/merchants/MCH-030/consent",
                headers=owner_headers,
                json={"purpose": purpose, "granted": True},
            )
            self.assertEqual(res.status_code, 200)

        rm_res2 = self.client.post(
            "/api/assistant/query", headers=rm_headers, json=rm_query
        )
        self.assertEqual(rm_res2.status_code, 200)
        self.assertEqual(
            self.ai_port.last_payload["authorized_merchant_ids"],
            ["MCH-011", "MCH-030"],
        )

        # MCH-030 revokes vpbank_sharing -> excluded from RM scope.
        rev_res = self.client.post(
            "/api/merchants/MCH-030/consent",
            headers=owner_headers,
            json={"purpose": "vpbank_sharing", "granted": False},
        )
        self.assertEqual(rev_res.status_code, 200)

        rm_res3 = self.client.post(
            "/api/assistant/query", headers=rm_headers, json=rm_query
        )
        self.assertEqual(rm_res3.status_code, 200)
        self.assertEqual(
            self.ai_port.last_payload["authorized_merchant_ids"], ["MCH-011"]
        )

        # System-level REVOKED merchant is also excluded from RM scope.
        con = sqlite3.connect(self.db_path)
        try:
            con.execute(
                "INSERT INTO merchant_consents VALUES "
                "('CON-RM-SYS-REV','MCH-030','System Admin','Thu hồi toàn bộ','REVOKED','2099-01-01T00:00:00+00:00')"
            )
            con.commit()
        finally:
            con.close()

        rm_res4 = self.client.post(
            "/api/assistant/query", headers=rm_headers, json=rm_query
        )
        self.assertEqual(rm_res4.status_code, 200)
        self.assertEqual(
            self.ai_port.last_payload["authorized_merchant_ids"], ["MCH-011"]
        )

        # Owner's payload still contains all of the owner's authorized merchants.
        owner_res = self.client.post(
            "/api/assistant/query",
            headers=owner_headers,
            json={
                "thread_id": "t-owner-scope",
                "question": "Tóm tắt tình hình đối soát",
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-011"},
            },
        )
        self.assertEqual(owner_res.status_code, 200)
        self.assertEqual(self.ai_port.last_payload["actor_role"], "merchant_owner")
        self.assertEqual(
            self.ai_port.last_payload["authorized_merchant_ids"], all_mids
        )

    def test_rm_assistant_query_filters_history_by_dual_consented_merchants(self) -> None:
        all_mids = ["MCH-011", "MCH-018", "MCH-030"]
        owner_headers = {
            "X-Session-Token": self.client.post(
                "/api/auth/demo",
                json={"profile": "merchant_owner", "merchant_ids": all_mids},
            ).json()["session_token"]
        }
        rm_headers = {
            "X-Session-Token": self.client.post(
                "/api/auth/demo",
                json={"profile": "rm_vpbank", "merchant_ids": all_mids},
            ).json()["session_token"]
        }

        # MCH-011 grants both consents; MCH-030 grants only ai_explanation (not dual).
        for purpose in ("ai_explanation", "vpbank_sharing"):
            res = self.client.post(
                "/api/merchants/MCH-011/consent",
                headers=owner_headers,
                json={"purpose": purpose, "granted": True},
            )
            self.assertEqual(res.status_code, 200)
        res = self.client.post(
            "/api/merchants/MCH-030/consent",
            headers=owner_headers,
            json={"purpose": "ai_explanation", "granted": True},
        )
        self.assertEqual(res.status_code, 200)

        history = [
            {
                "role": "assistant",
                "content": "So sánh danh mục MCH-011 và MCH-030 trong kỳ",
                "merchant_id": "MCH-011",
            },
            {
                "role": "user",
                "content": "Kiểm tra lại số liệu mch-030 giúp tôi",
                "merchant_id": "MCH-011",
            },
            {
                "role": "assistant",
                "content": "Tham khảo thêm MCH-999 ngoài phạm vi phiên",
                "merchant_id": "MCH-011",
            },
            {
                "role": "user",
                "content": "Tóm tắt MCH-011 trong tháng này",
                "merchant_id": "MCH-011",
            },
            {
                "role": "assistant",
                "content": "MCH-011 có tỷ lệ khớp cao.",
                "merchant_id": "MCH-011",
            },
        ]
        rm_query = {
            "thread_id": "t-rm-history",
            "question": "Cập nhật dòng tiền hiện tại",
            "history": history,
            "page_context": {"screen_id": "SC-7", "merchant_id": "MCH-011"},
        }

        # While MCH-030 lacks dual consent, turns mentioning MCH-030 / mch-030 / MCH-999 are dropped.
        rm_res1 = self.client.post(
            "/api/assistant/query", headers=rm_headers, json=rm_query
        )
        self.assertEqual(rm_res1.status_code, 200)
        self.assertEqual(
            self.ai_port.last_payload["authorized_merchant_ids"], ["MCH-011"]
        )
        self.assertEqual(
            [t["content"] for t in self.ai_port.last_payload["history"]],
            [
                "Tóm tắt MCH-011 trong tháng này",
                "MCH-011 có tỷ lệ khớp cao.",
            ],
        )

        # Once MCH-030 grants vpbank_sharing too, MCH-030 and mch-030 turns are kept; MCH-999 stays dropped.
        res = self.client.post(
            "/api/merchants/MCH-030/consent",
            headers=owner_headers,
            json={"purpose": "vpbank_sharing", "granted": True},
        )
        self.assertEqual(res.status_code, 200)

        rm_res2 = self.client.post(
            "/api/assistant/query", headers=rm_headers, json=rm_query
        )
        self.assertEqual(rm_res2.status_code, 200)
        self.assertEqual(
            self.ai_port.last_payload["authorized_merchant_ids"],
            ["MCH-011", "MCH-030"],
        )
        self.assertEqual(
            [t["content"] for t in self.ai_port.last_payload["history"]],
            [
                "So sánh danh mục MCH-011 và MCH-030 trong kỳ",
                "Kiểm tra lại số liệu mch-030 giúp tôi",
                "Tóm tắt MCH-011 trong tháng này",
                "MCH-011 có tỷ lệ khớp cao.",
            ],
        )

        # After MCH-030 revokes vpbank_sharing, turns mentioning MCH-030 / mch-030 are dropped again.
        rev_res = self.client.post(
            "/api/merchants/MCH-030/consent",
            headers=owner_headers,
            json={"purpose": "vpbank_sharing", "granted": False},
        )
        self.assertEqual(rev_res.status_code, 200)

        rm_res3 = self.client.post(
            "/api/assistant/query", headers=rm_headers, json=rm_query
        )
        self.assertEqual(rm_res3.status_code, 200)
        self.assertEqual(
            self.ai_port.last_payload["authorized_merchant_ids"], ["MCH-011"]
        )
        self.assertEqual(
            [t["content"] for t in self.ai_port.last_payload["history"]],
            [
                "Tóm tắt MCH-011 trong tháng này",
                "MCH-011 có tỷ lệ khớp cao.",
            ],
        )

        # Owner's history is unchanged (all MCH-011-tagged turns remain, regardless of mentions).
        owner_res = self.client.post(
            "/api/assistant/query",
            headers=owner_headers,
            json={
                "thread_id": "t-owner-history",
                "question": "Tóm tắt đối soát",
                "history": history,
                "page_context": {"screen_id": "SC-1", "merchant_id": "MCH-011"},
            },
        )
        self.assertEqual(owner_res.status_code, 200)
        self.assertEqual(self.ai_port.last_payload["actor_role"], "merchant_owner")
        self.assertEqual(
            [t["content"] for t in self.ai_port.last_payload["history"]],
            [t["content"] for t in history],
        )

    def test_rm_assistant_query_consent_lookup_failure_omits_only_failing_merchant(self) -> None:
        all_mids = ["MCH-011", "MCH-018", "MCH-030"]
        owner_headers = {
            "X-Session-Token": self.client.post(
                "/api/auth/demo",
                json={"profile": "merchant_owner", "merchant_ids": all_mids},
            ).json()["session_token"]
        }
        rm_headers = {
            "X-Session-Token": self.client.post(
                "/api/auth/demo",
                json={"profile": "rm_vpbank", "merchant_ids": all_mids},
            ).json()["session_token"]
        }

        # All three merchants grant both consents in the real DB.
        for mid in all_mids:
            for purpose in ("ai_explanation", "vpbank_sharing"):
                res = self.client.post(
                    f"/api/merchants/{mid}/consent",
                    headers=owner_headers,
                    json={"purpose": purpose, "granted": True},
                )
                self.assertEqual(res.status_code, 200)

        failed_lookups: list[str] = []

        class _FlakyConsentWriter:
            def __init__(self, inner: Any, failing_merchant_id: str) -> None:
                self._inner = inner
                self._failing_merchant_id = failing_merchant_id

            def get_purpose_consents(self, merchant_id: str) -> dict[str, Any]:
                if merchant_id == self._failing_merchant_id:
                    failed_lookups.append(merchant_id)
                    raise RuntimeError("simulated consent lookup failure")
                return self._inner.get_purpose_consents(merchant_id)

            def __getattr__(self, name: str) -> Any:
                return getattr(self._inner, name)

        orig_init = AiBridgeService.__init__

        def _wrapped_init(
            svc: AiBridgeService,
            *,
            repository: Any,
            ai_advisor: Any,
            consent_writer: Any = None,
        ) -> None:
            wrapped_writer = (
                _FlakyConsentWriter(consent_writer, "MCH-030")
                if consent_writer is not None
                else None
            )
            orig_init(
                svc,
                repository=repository,
                ai_advisor=ai_advisor,
                consent_writer=wrapped_writer,
            )

        ai_port = _RecordingAiPort()
        with mock.patch.object(AiBridgeService, "__init__", _wrapped_init):
            flaky_client = TestClient(
                create_app(container=build_container(self.cfg, ai_advisor=ai_port))
            )
            res = flaky_client.post(
                "/api/assistant/query",
                headers=rm_headers,
                json={
                    "thread_id": "t-rm-flaky-consent",
                    "question": "Tóm tắt danh mục",
                    "history": [
                        {
                            "role": "assistant",
                            "content": "Tổng hợp MCH-011 và MCH-018",
                            "merchant_id": "MCH-011",
                        },
                        {
                            "role": "assistant",
                            "content": "Số liệu riêng của MCH-030",
                            "merchant_id": "MCH-011",
                        },
                    ],
                    "page_context": {"screen_id": "SC-7", "merchant_id": "MCH-011"},
                },
            )

        self.assertEqual(res.status_code, 200)
        self.assertEqual(failed_lookups, ["MCH-030"])
        self.assertEqual(
            ai_port.last_payload["authorized_merchant_ids"],
            ["MCH-011", "MCH-018"],
        )
        self.assertEqual(
            [t["content"] for t in ai_port.last_payload["history"]],
            ["Tổng hợp MCH-011 và MCH-018"],
        )


if __name__ == "__main__":
    unittest.main()
