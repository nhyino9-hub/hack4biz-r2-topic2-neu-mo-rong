from __future__ import annotations

import atexit
import os
import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from app.config import Config
from app.pipeline import PipelineOutcome, run_pipeline

_STATE: dict[str, PipelineOutcome] = {}


def get_pipeline() -> PipelineOutcome:
    """Build the full pipeline once per test process into a temp output DB."""
    if _STATE:
        return _STATE["value"]
    config = Config.from_env()
    if not config.sqlite_path.exists():
        raise unittest.SkipTest(f"dataset missing: {config.sqlite_path}")
    output_dir = Path(tempfile.mkdtemp(prefix="b1-pipeline-"))
    atexit.register(shutil.rmtree, output_dir, True)
    config = replace(config, output_db=output_dir / "reconciliation.sqlite")
    outcome = run_pipeline(config)
    os.environ["B1_OUTPUT_DB"] = str(config.output_db)
    _STATE["value"] = outcome
    return outcome
