from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock

from config import AppSettings
from chatbot_core.models import UrgencyLevel
from chatbot_core.service import HealthcareChatbotService
from chatbot_core.storage import ChatHistoryStore


class TestHealthcareChatbotService(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp_dir.name) / "service_test.db")
        self.store = ChatHistoryStore(db_path=self.db_path)
        self.settings = AppSettings(gemini_api_key="", database_path=self.db_path)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_offline_fallback_flow_and_persistence(self):
        service = HealthcareChatbotService(settings=self.settings, store=self.store)
        reply = service.ask("demo-session", "I have a sore throat and runny nose")
        self.assertEqual(reply.model_used, "offline-fallback")
        self.assertEqual(reply.triage.urgency, UrgencyLevel.SELF_CARE)
        self.assertTrue(reply.matched_conditions)
        self.assertIn("Disclaimer:", reply.reply_text)
        self.assertEqual(len(service.get_history("demo-session")), 2)

    def test_mocked_llm_emergency_guardrail(self):
        mock_llm = MagicMock()
        mock_llm.generate.return_value = ("Take 500 mg aspirin right now.", "gemini-1.5-flash")
        service = HealthcareChatbotService(settings=self.settings, store=self.store, llm_client=mock_llm)
        reply = service.ask("emerg-session", "Severe chest pain and shortness of breath")
        self.assertEqual(reply.triage.urgency, UrgencyLevel.EMERGENCY)
        self.assertIn("URGENT SAFETY NOTICE:", reply.reply_text)
        self.assertNotIn("500 mg", reply.reply_text)


if __name__ == "__main__":
    unittest.main()
