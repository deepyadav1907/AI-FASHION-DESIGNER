"""SQLite persistence layer for fashion conversations."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "chat_history.db"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(str(DATABASE_PATH), timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    return connection


def get_current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def init_database() -> None:
    connection = get_connection()
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT 'New Chat',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                message TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_messages_conversation_id
                ON messages(conversation_id);

            CREATE INDEX IF NOT EXISTS idx_conversations_updated_at
                ON conversations(updated_at);
            """
        )
        connection.commit()
    finally:
        connection.close()


def create_conversation(title: str = "New Chat") -> int | None:
    title = (title or "New Chat").strip()[:120] or "New Chat"
    now = get_current_time()
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO conversations(title, created_at, updated_at) VALUES (?, ?, ?)",
            (title, now, now),
        )
        connection.commit()
        return int(cursor.lastrowid)
    except sqlite3.Error as error:
        connection.rollback()
        print(f"Create conversation error: {error}")
        return None
    finally:
        connection.close()


def get_conversation(conversation_id: int) -> dict[str, Any] | None:
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT id, title, created_at, updated_at FROM conversations WHERE id = ?",
            (conversation_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        connection.close()


def update_conversation_title(conversation_id: int, title: str) -> bool:
    title = " ".join((title or "").split())[:120]
    if not title:
        return False
    connection = get_connection()
    try:
        cursor = connection.execute(
            "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
            (title, get_current_time(), conversation_id),
        )
        connection.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as error:
        connection.rollback()
        print(f"Rename conversation error: {error}")
        return False
    finally:
        connection.close()


def add_message(
    conversation_id: int,
    role: str,
    message: str,
) -> int | None:
    if role not in {"user", "assistant"}:
        raise ValueError("role must be 'user' or 'assistant'")
    message = str(message or "").strip()
    if not message:
        raise ValueError("message cannot be empty")

    now = get_current_time()
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO messages(
                conversation_id, role, message, created_at
            ) VALUES (?, ?, ?, ?)
            """,
            (conversation_id, role, message, now),
        )
        connection.execute(
            "UPDATE conversations SET updated_at = ? WHERE id = ?",
            (now, conversation_id),
        )
        connection.commit()
        return int(cursor.lastrowid)
    except sqlite3.Error as error:
        connection.rollback()
        print(f"Add message error: {error}")
        return None
    finally:
        connection.close()


def get_all_conversations() -> list[dict[str, Any]]:
    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT id, title, created_at, updated_at
            FROM conversations
            ORDER BY updated_at DESC, id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_conversation_messages(conversation_id: int) -> list[dict[str, Any]]:
    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT id, conversation_id, role, message, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_complete_conversation(conversation_id: int) -> dict[str, Any] | None:
    conversation = get_conversation(conversation_id)
    if not conversation:
        return None
    conversation["messages"] = get_conversation_messages(conversation_id)
    return conversation


def delete_conversation(conversation_id: int) -> bool:
    connection = get_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM conversations WHERE id = ?",
            (conversation_id,),
        )
        connection.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as error:
        connection.rollback()
        print(f"Delete conversation error: {error}")
        return False
    finally:
        connection.close()


def generate_conversation_title(message: str, max_length: int = 45) -> str:
    clean = " ".join(str(message or "").split())
    if not clean:
        return "New Chat"
    return clean if len(clean) <= max_length else clean[: max_length - 3] + "..."


def database_exists() -> bool:
    return DATABASE_PATH.exists()


def get_database_path() -> str:
    return str(DATABASE_PATH)


init_database()
