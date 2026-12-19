"""Architecture guardrails (AST layer checks) and Dependency Injection unit tests."""

from __future__ import annotations

import ast
import unittest
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

from app.application.errors import StorageUnavailableError
from app.application.pipeline_service import ReconciliationPipelineService
from app.application.ports import PersistMeta, PersistStats
from app.config import Config, load_timezone
from app.container import build_container
from app.domain.models import Dataset, Merchant
from app.domain.quarantine import QuarantineReport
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
    hits: list[str] = []
    for mod in sorted(modules):
        for prefix in forbidden:
            if mod == prefix or mod.startswith(prefix + "."):
                hits.append(mod)
    return hits


class _FakeReadRepository:
    def __init__(self, ready: bool = True) -> None:
        self.ready = ready
        self.merchants_data = [
            {
                "merchant_id": "MCH-FAKE",
                "trade_name": "Cửa hàng Fake DI",
                "business_type": "company",
                "channels": ["WEB"],
            }
        ]

    def ensure_ready(self) -> None:
        if not self.ready:
            raise StorageUnavailableError("fake store offline")

    def merchants(self) -> list[dict]:
        return self.merchants_data

    def dashboard(self, merchant_id: str) -> dict | None:
        if merchant_id != "MCH-FAKE":
            return None
        return {
            "merchant_id": "MCH-FAKE",
            "channels": [],
            "ageing": [],
            "non_revenue_credits": [],
        }

    def orders(self, merchant_id: str) -> list[dict] | None:
        return [] if merchant_id == "MCH-FAKE" else None

    def order(self, order_id: str) -> dict | None:
        return None

    def audit_logs(self, merchant_id: str) -> list[dict] | None:
        return [] if merchant_id == "MCH-FAKE" else None

    def consent(self, merchant_id: str) -> dict | None:
        if merchant_id != "MCH-FAKE":
            return None
        return {
            "merchant_id": "MCH-FAKE",
            "vpbank_sharing": False,
            "ai_explanation": False,
            "updated_at": None,
            "updated_by": None,
        }


class _FakeWriteTransaction:
    _ACTORS = {
        "fake_submitter": {
            "actor_id": "fake_submitter",
            "display_name": "Fake Submitter",
            "role": "SUBMITTER",
            "merchant_id": "MCH-FAKE",
        }
    }

    def get_actor(self, actor_id: str) -> dict | None:
        return self._ACTORS.get(actor_id)

    def get_latest_proposal(self, order_id: str) -> dict | None:
        return None


class _FakeWriteRepository:
    @contextmanager
    def transaction(self):
        yield _FakeWriteTransaction()


class _FakeDatasetSource:
    def __init__(self, dataset: Dataset) -> None:
        self.dataset = dataset
        self.loaded = False

    def load(self) -> Dataset:
        self.loaded = True
        return self.dataset


class _FakeWriter:
    def __init__(self) -> None:
        self.initialized = False
        self.persisted_meta: PersistMeta | None = None

    def initialize(self) -> None:
        self.initialized = True

    def persist(self, dataset, engine, results, bundle, meta: PersistMeta) -> PersistStats:
        self.persisted_meta = meta
        return PersistStats(
            batch_id="fake-batch",
            computed_at="2026-12-02T00:00:00+00:00",
            results=len(results),
            evidence_links=0,
            proposals=0,
            kpi_rows=len(bundle.channels),
            ageing_rows=len(bundle.ageing),
            non_revenue_rows=len(bundle.non_revenue),
        )


class LayeredArchitectureGuardrailTests(unittest.TestCase):
    def test_domain_layer_has_no_outer_or_io_imports(self) -> None:
        forbidden = (
            "app.api",
            "app.application",
            "app.persistence",
            "app.ingest",
            "app.container",
            "app.main",
            "fastapi",
            "sqlite3",
        )
        for path in sorted((APP_ROOT / "domain").glob("*.py")):
            hits = _has_forbidden_prefix(_imported_modules(path), forbidden)
            self.assertEqual(hits, [], f"{path.name} imports forbidden modules: {hits}")

    def test_application_layer_has_no_framework_or_infrastructure_imports(self) -> None:
        forbidden = (
            "app.api",
            "app.persistence",
            "app.ingest",
            "app.container",
            "app.main",
            "fastapi",
            "sqlite3",
        )
        for path in sorted((APP_ROOT / "application").glob("*.py")):
            hits = _has_forbidden_prefix(_imported_modules(path), forbidden)
            self.assertEqual(hits, [], f"{path.name} imports forbidden modules: {hits}")

    def test_api_layer_does_not_import_infrastructure_or_sqlite(self) -> None:
        forbidden = (
            "app.persistence",
            "app.ingest",
            "sqlite3",
        )
        for path in sorted((APP_ROOT / "api").glob("*.py")):
            hits = _has_forbidden_prefix(_imported_modules(path), forbidden)
            self.assertEqual(hits, [], f"{path.name} imports forbidden modules: {hits}")


class DependencyInjectionTests(unittest.TestCase):
    def test_api_accepts_injected_fake_repository_without_sqlite(self) -> None:
        cfg = Config(Path("."), Path("unused.sqlite"), date(2026, 12, 2), load_timezone("Asia/Ho_Chi_Minh"))
        container = build_container(
            cfg,
            read_repository=_FakeReadRepository(ready=True),
            write_repository=_FakeWriteRepository(),
        )
        client = TestClient(create_app(container=container))

        res = client.get("/api/merchants")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()[0]["merchant_id"], "MCH-FAKE")

        self.assertEqual(client.get("/api/merchants/MCH-FAKE/dashboard").status_code, 200)
        self.assertEqual(client.get("/api/merchants/UNKNOWN/dashboard").status_code, 404)
        self.assertEqual(
            client.get(
                "/api/orders/ORD-UNKNOWN",
                headers={
                    "X-Demo-Actor-Id": "fake_submitter",
                    "X-Demo-Role": "SUBMITTER",
                },
            ).status_code,
            404,
        )

    def test_api_translates_storage_unavailable_to_503(self) -> None:
        cfg = Config(Path("."), Path("unused.sqlite"), date(2026, 12, 2), load_timezone("Asia/Ho_Chi_Minh"))
        container = build_container(cfg, read_repository=_FakeReadRepository(ready=False))
        client = TestClient(create_app(container=container))

        res = client.get("/api/merchants")
        self.assertEqual(res.status_code, 503)
        self.assertEqual(res.json(), {"detail": "fake store offline"})

    def test_pipeline_service_runs_with_injected_source_and_writer(self) -> None:
        cfg = Config(Path("."), Path("unused.sqlite"), date(2026, 12, 2), load_timezone("Asia/Ho_Chi_Minh"))
        empty_ds = Dataset(
            counts={},
            tables={},
            merchants={"MCH-1": Merchant("MCH-1", "Demo", "company", ("WEB",), True)},
            orders={},
            payments=(),
            cod_shipments={},
            settlements={},
            settlement_lines=(),
            contracts=(),
            sla_policies={},
            practice=(),
            quarantine=QuarantineReport(),
        )
        source = _FakeDatasetSource(empty_ds)
        writer = _FakeWriter()
        service = ReconciliationPipelineService(
            config=cfg,
            dataset_source=source,
            writer=writer,
            dataset_hash_provider=lambda: "fake-hash-123",
        )

        outcome = service.run(persist=True)
        self.assertTrue(source.loaded)
        self.assertTrue(writer.initialized)
        self.assertIsNotNone(writer.persisted_meta)
        self.assertEqual(writer.persisted_meta.dataset_hash, "fake-hash-123")
        self.assertEqual(outcome.stats.batch_id, "fake-batch")


if __name__ == "__main__":
    unittest.main()
