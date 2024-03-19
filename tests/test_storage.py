from pathlib import Path
import tempfile
import unittest

from chatbot_core.storage import ChatHistoryStore


class TestChatHistoryStore(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp_dir.name) / "test_chat.db")
        self.store = ChatHistoryStore(db_path=self.db_path)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_add_messages_feedback_and_summary(self):
        self.store.add_message("sess-1", "user", "I have chest pain", urgency="emergency")
        self.store.add_message("sess-1", "assistant", "Seek emergency care.", urgency="emergency")
        self.store.record_feedback("sess-1", helpful=True, comment="Clear warning")

        messages = self.store.get_messages("sess-1")
        self.assertEqual(len(messages), 2)
        summary = self.store.get_session_summary("sess-1")
        self.assertIsNotNone(summary)
        self.assertEqual(summary.highest_urgency, "emergency")
        self.assertEqual(summary.helpful_count, 1)

    def test_clear_session_removes_records(self):
        self.store.add_message("sess-2", "user", "Mild cold", urgency="self_care")
        self.store.clear_session("sess-2")
        self.assertIsNone(self.store.get_session_summary("sess-2"))


if __name__ == "__main__":
    unittest.main()
