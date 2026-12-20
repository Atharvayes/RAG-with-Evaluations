
import os
import sqlite3

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


class ConversationStore:

    def __init__(self, db_path="data/conversations.db"):

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # Restrict access to the database directory on Unix systems.
        if os.name == "posix":
            os.chmod(self.db_path.parent, 0o700)

        self._initialize_database()

        if self.db_path.exists() and os.name == "posix":
            os.chmod(self.db_path, 0o600)

    def _connect(self):

        connection = sqlite3.connect(
            self.db_path,
            timeout=10
        )

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")

        return connection

    @staticmethod
    def _timestamp():
        return datetime.now(timezone.utc).isoformat()

    def _initialize_database(self):

        with self._connect() as connection:

            # WAL improves concurrent read/write behavior.
            connection.execute("PRAGMA journal_mode = WAL")

            connection.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    username TEXT NOT NULL UNIQUE,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    user_id TEXT,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(user_id)
                        REFERENCES users(id)
                        ON DELETE CASCADE
                )
            """)

            # Migrate existing databases without deleting old records.
            columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(conversations)"
                ).fetchall()
            }

            if "user_id" not in columns:
                connection.execute("""
                    ALTER TABLE conversations
                    ADD COLUMN user_id TEXT
                    REFERENCES users(id)
                    ON DELETE CASCADE
                """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL
                        CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(conversation_id)
                        REFERENCES conversations(id)
                        ON DELETE CASCADE
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_conversations_user_updated
                ON conversations(user_id, updated_at DESC)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_messages_conversation
                ON messages(conversation_id, id)
            """)

    @staticmethod
    def _validate_user_id(user_id):

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("A valid user ID is required.")

        return user_id

    def create_conversation(self, user_id, title="New Conversation"):

        user_id = self._validate_user_id(user_id)

        if not isinstance(title, str) or not title.strip():
            title = "New Conversation"

        title = title.strip()[:100]

        conversation_id = str(uuid4())
        timestamp = self._timestamp()

        with self._connect() as connection:

            # The foreign key ensures that the owner exists.
            connection.execute("""
                INSERT INTO conversations (
                    id, user_id, title, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                conversation_id,
                user_id,
                title,
                timestamp,
                timestamp
            ))

        return conversation_id

    def add_message(self, user_id, conversation_id, role, content):

        user_id = self._validate_user_id(user_id)

        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Message content cannot be empty.")

        if len(content) > 20000:
            raise ValueError("Message content is too long.")

        timestamp = self._timestamp()

        with self._connect() as connection:

            # Ownership is checked in the same transaction as insertion.
            owner = connection.execute("""
                SELECT id
                FROM conversations
                WHERE id = ? AND user_id = ?
            """, (conversation_id, user_id)).fetchone()

            if owner is None:
                raise PermissionError("Conversation not found.")

            cursor = connection.execute("""
                INSERT INTO messages (
                    conversation_id, role, content, created_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                conversation_id,
                role,
                content,
                timestamp
            ))

            connection.execute("""
                UPDATE conversations
                SET updated_at = ?
                WHERE id = ? AND user_id = ?
            """, (
                timestamp,
                conversation_id,
                user_id
            ))

            if role == "user":

                conversation = connection.execute("""
                    SELECT title
                    FROM conversations
                    WHERE id = ? AND user_id = ?
                """, (conversation_id, user_id)).fetchone()

                if conversation["title"] == "New Conversation":

                    title = content.strip().replace("\n", " ")[:60]

                    connection.execute("""
                        UPDATE conversations
                        SET title = ?
                        WHERE id = ? AND user_id = ?
                    """, (
                        title,
                        conversation_id,
                        user_id
                    ))

            return cursor.lastrowid

    def get_history(self, user_id, conversation_id, limit=12):

        user_id = self._validate_user_id(user_id)

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Invalid history limit.")

        limit = max(1, min(limit, 100))

        with self._connect() as connection:

            rows = connection.execute("""
                SELECT m.role, m.content, m.created_at
                FROM messages AS m
                INNER JOIN conversations AS c
                    ON c.id = m.conversation_id
                WHERE c.id = ? AND c.user_id = ?
                ORDER BY m.id DESC
                LIMIT ?
            """, (
                conversation_id,
                user_id,
                limit
            )).fetchall()

        return [dict(row) for row in reversed(rows)]

    def list_conversations(self, user_id, limit=50):

        user_id = self._validate_user_id(user_id)

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Invalid conversation limit.")

        limit = max(1, min(limit, 100))

        with self._connect() as connection:

            rows = connection.execute("""
                SELECT id, title, created_at, updated_at
                FROM conversations
                WHERE user_id = ?
                ORDER BY updated_at DESC
                LIMIT ?
            """, (
                user_id,
                limit
            )).fetchall()

        return [dict(row) for row in rows]

    def get_conversation(self, user_id, conversation_id):

        user_id = self._validate_user_id(user_id)

        with self._connect() as connection:

            row = connection.execute("""
                SELECT id, title, created_at, updated_at
                FROM conversations
                WHERE id = ? AND user_id = ?
            """, (
                conversation_id,
                user_id
            )).fetchone()

        return dict(row) if row else None

    def delete_conversation(self, user_id, conversation_id):

        user_id = self._validate_user_id(user_id)

        with self._connect() as connection:

            cursor = connection.execute("""
                DELETE FROM conversations
                WHERE id = ? AND user_id = ?
            """, (
                conversation_id,
                user_id
            ))

            return cursor.rowcount > 0
