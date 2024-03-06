import os
import unittest
from unittest.mock import patch

from config import AppSettings, load_settings


class TestConfig(unittest.TestCase):
    def test_defaults_without_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            settings = load_settings()
        self.assertIsInstance(settings, AppSettings)
        self.assertFalse(settings.has_api_key)
        self.assertEqual(settings.gemini_model, "gemini-1.5-flash")
        self.assertEqual(settings.max_history_turns, 8)
        self.assertTrue(settings.triage_strict_mode)

    def test_custom_env_clamps_invalid_ranges(self):
        env = {
            "GEMINI_API_KEY": "test-key-value",
            "GEMINI_TEMPERATURE": "2.5",
            "MAX_HISTORY_TURNS": "0",
            "TRIAGE_STRICT_MODE": "false",
        }
        with patch.dict(os.environ, env, clear=True):
            settings = load_settings()
        self.assertTrue(settings.has_api_key)
        self.assertEqual(settings.temperature, 1.0)
        self.assertEqual(settings.max_history_turns, 1)
        self.assertFalse(settings.triage_strict_mode)


if __name__ == "__main__":
    unittest.main()
