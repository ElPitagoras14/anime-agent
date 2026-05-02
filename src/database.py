import sqlite3
from datetime import datetime
from pathlib import Path
from uuid import uuid4

DB_PATH = Path(__file__).parent.parent / "sessions.db"


def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                thread_id TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                created_at DATETIME NOT NULL,
                updated_at DATETIME NOT NULL
            )
            """
        )
        conn.commit()


def create_session(title: str = "Nueva conversación") -> str:
    thread_id = str(uuid4())
    now = datetime.now()
    with _get_connection() as conn:
        conn.execute(
            "INSERT INTO sessions (thread_id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (thread_id, title, now, now),
        )
        conn.commit()
    return thread_id


def get_all_sessions() -> list:
    with _get_connection() as conn:
        rows = conn.execute("SELECT * FROM sessions ORDER BY updated_at DESC")
        return list(rows.fetchall())


def get_session(thread_id: str):
    with _get_connection() as conn:
        row = conn.execute("SELECT * FROM sessions WHERE thread_id = ?", (thread_id,))
        return row.fetchone()


def update_session_title(thread_id: str, title: str) -> None:
    now = datetime.now()
    with _get_connection() as conn:
        conn.execute(
            "UPDATE sessions SET title = ?, updated_at = ? WHERE thread_id = ?",
            (title, now, thread_id),
        )
        conn.commit()


def update_session_timestamp(thread_id: str) -> None:
    now = datetime.now()
    with _get_connection() as conn:
        conn.execute(
            "UPDATE sessions SET updated_at = ? WHERE thread_id = ?",
            (now, thread_id),
        )
        conn.commit()


def delete_session(thread_id: str) -> None:
    with _get_connection() as conn:
        conn.execute("DELETE FROM sessions WHERE thread_id = ?", (thread_id,))
        conn.commit()
