"""Tests for provider fallback warning when API key is missing."""

from __future__ import annotations

import unittest

from app.config import AiConfig
from app.container import build_ai_container


class ProviderFallbackWarningTests(unittest.TestCase):
    def test_openrouter_without_key_falls_back_to_mock_and_logs_warning(self) -> None:
        cfg = AiConfig.from_env(env_file=None, environ={"AI_PROVIDER": "openrouter"})
        container = build_ai_container(config=cfg)
        self.addCleanup(container.close)

        with self.assertLogs("app.container", level="WARNING") as cm:
            harness = container.get_harness()

        self.assertTrue(harness.is_mock)
        self.assertEqual(len(cm.output), 1)
        self.assertIn("openrouter", cm.output[0])
        self.assertIn("OPENROUTER_API_KEY", cm.output[0])

    def test_openrouter_with_fake_key_is_not_mock(self) -> None:
        cfg = AiConfig.from_env(
            env_file=None,
            environ={
                "AI_PROVIDER": "openrouter",
                "OPENROUTER_API_KEY": "sk-fake-test-key",
            },
        )
        container = build_ai_container(config=cfg)
        self.addCleanup(container.close)

        harness = container.get_harness()

        self.assertFalse(harness.is_mock)


if __name__ == "__main__":
    unittest.main()
