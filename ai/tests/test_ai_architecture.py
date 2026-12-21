"""Architecture guardrails (AD-1 4-layer AST) and DI tests for the AI service."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.config import AiConfig
from app.container import build_ai_container
from app.main import create_app

APP_ROOT = Path(__file__).resolve().parents[1] / "app"

LAYER_FORBIDDEN_IMPORTS: dict[str, tuple[str, ...]] = {
    "domain": (
        "app.api",
        "app.application",
        "app.infrastructure",
        "app.container",
        "app.config",
        "app.main",
        "fastapi",
        "httpx",
        "os",
        "urllib",
        "requests",
        "sqlite3",
    ),
    "application": (
        "app.api",
        "app.infrastructure",
        "app.container",
        "fastapi",
        "httpx",
        "os",
    ),
    "api": (
        "app.infrastructure",
        "httpx",
        "os",
    ),
    "infrastructure": (
        "app.api",
        "app.container",
        "fastapi",
    ),
}


def _imported_modules(py_file: Path, *, app_root: Path = APP_ROOT) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    package_root = app_root.parent
    rel_parts = py_file.resolve().relative_to(package_root.resolve()).with_suffix("").parts
    pkg_parts = rel_parts[:-1]

    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module_parts = tuple(node.module.split(".")) if node.module else ()
            if node.level > 0:
                up = node.level - 1
                if up > len(pkg_parts):
                    if node.module:
                        modules.add(node.module)
                    for alias in node.names:
                        if alias.name != "*":
                            modules.add(
                                f"{node.module}.{alias.name}"
                                if node.module
                                else alias.name
                            )
                    continue
                base_parts = pkg_parts[: len(pkg_parts) - up] + module_parts
            else:
                base_parts = module_parts

            if base_parts:
                modules.add(".".join(base_parts))
            for alias in node.names:
                if alias.name != "*":
                    modules.add(".".join((*base_parts, alias.name)))
    return modules


def _has_forbidden_prefix(modules: set[str], forbidden: tuple[str, ...]) -> list[str]:
    return [
        mod
        for mod in sorted(modules)
        if any(mod == p or mod.startswith(p + ".") for p in forbidden)
    ]


def assert_layer_import_boundaries(app_root: Path = APP_ROOT) -> None:
    """Scan `app_root/<layer>/**/*.py` recursively and fail on any AD-1 violation."""
    violations: list[str] = []
    for layer, forbidden in LAYER_FORBIDDEN_IMPORTS.items():
        layer_dir = app_root / layer
        if not layer_dir.is_dir():
            continue
        for path in sorted(layer_dir.rglob("*.py")):
            hits = _has_forbidden_prefix(
                _imported_modules(path, app_root=app_root),
                forbidden,
            )
            if hits:
                rel = path.relative_to(app_root).as_posix()
                violations.append(f"{rel}: {', '.join(hits)}")
    if violations:
        raise AssertionError(
            "AD-1 layer import boundary violation(s):\n- " + "\n- ".join(violations)
        )


class _FakeLlm:
    def generate_text(self, prompt: str) -> str:
        return f"FAKE_LLM_OUTPUT: {prompt}"


class AiArchitectureAndDiTests(unittest.TestCase):
    def test_layer_import_boundaries(self) -> None:
        for layer in LAYER_FORBIDDEN_IMPORTS:
            self.assertTrue(
                (APP_ROOT / layer).is_dir(),
                f"Missing expected AI architecture layer directory: {layer}",
            )
        assert_layer_import_boundaries(APP_ROOT)

    def test_di_injection_consent_gate_and_in_transit_lock(self) -> None:
        client = TestClient(
            create_app(
                container=build_ai_container(
                    config=AiConfig.from_env(env_file=None, environ={}),
                    llm_provider=_FakeLlm(),
                )
            )
        )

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
