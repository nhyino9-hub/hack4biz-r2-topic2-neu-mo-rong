"""Architecture guardrails and DI tests for the AI service skeleton."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.container import build_ai_container
from app.main import create_app

APP_ROOT = Path(__file__).resolve().parents[1] / "app"


def _imported_modules(py_file: Path) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def _has_forbidden_prefix(modules: set[str], forbidden: tuple[str, ...]) -> list[str]:
    return [
        mod
        for mod in sorted(modules)
        if any(mod == p or mod.startswith(p + ".") for p in forbidden)
    ]


class _FakeLlm:
    def generate_text(self, prompt: str) -> str:
        return f"FAKE_LLM_OUTPUT: {prompt}"


class AiArchitectureAndDiTests(unittest.TestCase):
    def test_layer_import_boundaries(self) -> None:
        for path in sorted((APP_ROOT / "domain").glob("*.py")):
            self.assertEqual(
                _has_forbidden_prefix(
                    _imported_modules(path),
                    ("app.api", "app.application", "app.infrastructure", "app.container", "fastapi"),
                ),
                [],
                path.name,
            )
        for path in sorted((APP_ROOT / "application").glob("*.py")):
            self.assertEqual(
                _has_forbidden_prefix(
                    _imported_modules(path),
                    ("app.api", "app.infrastructure", "app.container", "fastapi"),
                ),
                [],
                path.name,
            )
        for path in sorted((APP_ROOT / "api").glob("*.py")):
            self.assertEqual(
                _has_forbidden_prefix(_imported_modules(path), ("app.infrastructure",)),
                [],
                path.name,
            )

    def test_di_injection_consent_gate_and_in_transit_lock(self) -> None:
        client = TestClient(create_app(container=build_ai_container(llm_provider=_FakeLlm())))

        self.assertEqual(client.get("/health").json(), {"status": "ok"})

        base_payload = {
            "order_id": "ORD-00047",
            "merchant_id": "MCH-018",
            "channel_code": "WEB",
            "root_cause_code": "COD_NOT_REMITTED",
            "open_exposure_vnd": 418460,
            "changes_books": False,
            "approval_level": 1,
            "consent_granted": False,
        }
        # Consent gate -> 403
        self.assertEqual(client.post("/v1/explain", json=base_payload).status_code, 403)

        # Injected fake LLM works when consent granted
        granted = {**base_payload, "consent_granted": True}
        explain = client.post("/v1/explain", json=granted)
        self.assertEqual(explain.status_code, 200)
        self.assertIn("FAKE_LLM_OUTPUT:", explain.json()["what_happened"])
        self.assertTrue(explain.json()["advisory_only"])

        # IN_TRANSIT draft lock -> 409
        in_transit = {
            **granted,
            "root_cause_code": "IN_TRANSIT",
            "draft_type": "claim",
        }
        self.assertEqual(client.post("/v1/draft", json=in_transit).status_code, 409)


if __name__ == "__main__":
    unittest.main()
