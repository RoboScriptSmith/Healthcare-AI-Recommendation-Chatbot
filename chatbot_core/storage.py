"""SQLite persistence layer for chat sessions, messages, and user feedback."""

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Iterator, List, Optional

from chatbot_core.models import ChatMessage, ChatSessionSummary


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ChatHistoryStore:
    """Lightweight SQLite repository managing conversation history."""

    def __init__(self, db_path: str = "./data/chatbot_history.db"):
        self.db_path = db_path
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    urgency TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    helpful INTEGER NOT NULL,
                    comment TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )

    def add_message(
        self, session_id: str, role: str, content: str, urgency: Optional[str] = None
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO messages (session_id, role, content, urgency, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (session_id, role, content, urgency, _utc_now_iso()),
            )

    def get_messages(self, session_id: str, limit: int = 50) -> List[ChatMessage]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT role, content, urgency, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY id ASC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        return [
            ChatMessage(
                role=row["role"],
                content=row["content"],
                urgency=row["urgency"],
                created_at=row["created_at"],
            )
            for row in rows
        ]


    def record_feedback(self, session_id: str, helpful: bool, comment: str = "") -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO feedback (session_id, helpful, comment, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, 1 if helpful else 0, comment.strip(), _utc_now_iso()),
            )

    def get_session_summary(self, session_id: str) -> Optional[ChatSessionSummary]:
        urgency_rank = {"emergency": 4, "urgent": 3, "routine": 2, "self_care": 1}
        with self._connect() as conn:
            msg_rows = conn.execute(
                "SELECT urgency, created_at FROM messages WHERE session_id = ? ORDER BY id DESC",
                (session_id,),
            ).fetchall()
            if not msg_rows:
                return None
            fb_row = conn.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN helpful = 1 THEN 1 ELSE 0 END), 0) AS helpful_count,
                    COALESCE(SUM(CASE WHEN helpful = 0 THEN 1 ELSE 0 END), 0) AS unhelpful_count
                FROM feedback
                WHERE session_id = ?
                """,
                (session_id,),
            ).fetchone()

        highest = "self_care"
        for row in msg_rows:
            urg = row["urgency"] or "self_care"
            if urgency_rank.get(urg, 0) > urgency_rank.get(highest, 0):
                highest = urg

        return ChatSessionSummary(
            session_id=session_id,
            message_count=len(msg_rows),
            highest_urgency=highest,
            helpful_count=int(fb_row["helpful_count"]),
            unhelpful_count=int(fb_row["unhelpful_count"]),
            updated_at=msg_rows[0]["created_at"],
        )

    def clear_session(self, session_id: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
            conn.execute("DELETE FROM feedback WHERE session_id = ?", (session_id,))
