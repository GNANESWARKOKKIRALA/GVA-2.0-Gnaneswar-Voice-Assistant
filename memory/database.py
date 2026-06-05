"""
GVA 2.0 - SQLite Database Layer
Tables: user_facts, conversation_history, reminders, preferences
"""

import sqlite3
import json
from datetime import datetime
from typing import Optional, Any, List, Dict
from utils.logger import get_logger

logger = get_logger(__name__)

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS user_facts (
    key        TEXT PRIMARY KEY,
    value      TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS conversation_history (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    role       TEXT NOT NULL,
    content    TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reminders (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    message    TEXT NOT NULL,
    remind_at  TEXT NOT NULL,
    triggered  INTEGER DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS preferences (
    key        TEXT PRIMARY KEY,
    value      TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


class Database(object):
    """SQLite wrapper for all GVA persistent data."""

    def __init__(self, db_path):
        self.path = str(db_path)
        self._conn = None
        self._connect()
        self._create_tables()

    # ──────────────────────────────────────────────────────────────────
    # Connection
    # ──────────────────────────────────────────────────────────────────

    def _connect(self):
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        logger.debug("SQLite connected: %s", self.path)

    def _create_tables(self):
        self._conn.executescript(CREATE_SQL)
        self._conn.commit()

    # ──────────────────────────────────────────────────────────────────
    # User facts
    # ──────────────────────────────────────────────────────────────────

    def set_fact(self, key, value):
        now = datetime.now().isoformat()
        self._conn.execute(
            "INSERT OR REPLACE INTO user_facts (key, value, updated_at) VALUES (?,?,?)",
            (key.lower(), value, now)
        )
        self._conn.commit()

    def get_fact(self, key):
        # type: (str) -> Optional[str]
        row = self._conn.execute(
            "SELECT value FROM user_facts WHERE key=?", (key.lower(),)
        ).fetchone()
        return row["value"] if row else None

    def get_all_facts(self):
        # type: () -> Dict[str, str]
        rows = self._conn.execute("SELECT key, value FROM user_facts").fetchall()
        return {r["key"]: r["value"] for r in rows}

    def delete_fact(self, key):
        self._conn.execute("DELETE FROM user_facts WHERE key=?", (key.lower(),))
        self._conn.commit()

    # ──────────────────────────────────────────────────────────────────
    # Conversation history
    # ──────────────────────────────────────────────────────────────────

    def add_message(self, role, content):
        self._conn.execute(
            "INSERT INTO conversation_history (role, content, created_at) VALUES (?,?,?)",
            (role, content, datetime.now().isoformat())
        )
        self._conn.commit()

    def get_recent_messages(self, n=10):
        # type: (int) -> List[dict]
        rows = self._conn.execute(
            "SELECT role, content FROM conversation_history ORDER BY id DESC LIMIT ?", (n,)
        ).fetchall()
        return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]

    # ──────────────────────────────────────────────────────────────────
    # Preferences
    # ──────────────────────────────────────────────────────────────────

    def set_preference(self, key, value):
        self._conn.execute(
            "INSERT OR REPLACE INTO preferences (key, value, updated_at) VALUES (?,?,?)",
            (key, json.dumps(value), datetime.now().isoformat())
        )
        self._conn.commit()

    def get_preference(self, key, default=None):
        row = self._conn.execute(
            "SELECT value FROM preferences WHERE key=?", (key,)
        ).fetchone()
        if row:
            try:
                return json.loads(row["value"])
            except Exception:
                return row["value"]
        return default

    # ──────────────────────────────────────────────────────────────────
    # Reminders
    # ──────────────────────────────────────────────────────────────────

    def add_reminder(self, message, remind_at):
        self._conn.execute(
            "INSERT INTO reminders (message, remind_at, created_at) VALUES (?,?,?)",
            (message, remind_at.isoformat(), datetime.now().isoformat())
        )
        self._conn.commit()

    def get_pending_reminders(self):
        # type: () -> List[dict]
        now = datetime.now().isoformat()
        rows = self._conn.execute(
            "SELECT id, message, remind_at FROM reminders WHERE triggered=0 AND remind_at<=?",
            (now,)
        ).fetchall()
        return [dict(r) for r in rows]

    def mark_triggered(self, reminder_id):
        self._conn.execute(
            "UPDATE reminders SET triggered=1 WHERE id=?", (reminder_id,)
        )
        self._conn.commit()

    # ──────────────────────────────────────────────────────────────────
    # Cleanup
    # ──────────────────────────────────────────────────────────────────

    def close(self):
        if self._conn:
            self._conn.close()

    def __del__(self):
        self.close()
