import asyncio
from pathlib import Path
import tempfile
import unittest

import httpx

import api
from chatbot_core.service import HealthcareChatbotService
from chatbot_core.storage import ChatHistoryStore
from config import AppSettings


class TestChatbotAPI(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        db_path = str(Path(self.tmp_dir.name) / "api_test.db")
        self._orig_service = api._service
        api._service = HealthcareChatbotService(
            settings=AppSettings(gemini_api_key="", database_path=db_path),
            store=ChatHistoryStore(db_path=db_path),
        )

    def tearDown(self):
        api._service = self._orig_service
        self.tmp_dir.cleanup()

    def _request(self, method: str, path: str, **kwargs):
        async def _call():
            transport = httpx.ASGITransport(app=api.app)
            async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
                return await client.request(method, path, **kwargs)

        return asyncio.run(_call())

    def test_health_and_conditions_endpoints(self):
        resp = self._request("GET", "/health")
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["status"], "ok")
        self.assertGreaterEqual(body["conditions_loaded"], 8)

        cond = self._request("GET", "/api/v1/conditions?specialty=Neurology")
        self.assertEqual(cond.status_code, 200)
        self.assertGreaterEqual(cond.json()["count"], 2)

    def test_triage_and_chat_endpoints(self):
        triage = self._request("POST", "/api/v1/triage", json={"symptoms": "high fever and stiff neck"})
        self.assertEqual(triage.status_code, 200)
        self.assertEqual(triage.json()["urgency"], "urgent")

        chat = self._request(
            "POST",
            "/api/v1/chat",
            json={"session_id": "api-test-session", "message": "I have mild heartburn after spicy dinner"},
        )
        self.assertEqual(chat.status_code, 200)
        data = chat.json()
        self.assertIn("Disclaimer:", data["reply_text"])
        self.assertTrue(data["matched_conditions"])

        sess = self._request("GET", "/api/v1/sessions/api-test-session")
        self.assertEqual(sess.status_code, 200)
        self.assertEqual(sess.json()["summary"]["message_count"], 2)


if __name__ == "__main__":
    unittest.main()
