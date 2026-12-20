
import re
import sqlite3

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

from email_validator import validate_email, EmailNotValidError
from flask_login import UserMixin
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


DATABASE_PATH = Path("data/conversations.db")


class User(UserMixin):

    def __init__(self, user_id, username, email):
        self.id = user_id
        self.username = username
        self.email = email


class AuthenticationService:

    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.initialize_database()

    def _connect(self):
        connection = sqlite3.connect(
            self.db_path,
            timeout=5
        )

        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")

        return connection

    @staticmethod
    def _timestamp():
        return datetime.now(timezone.utc).isoformat()

    def initialize_database(self):

        with self._connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    username TEXT NOT NULL UNIQUE,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    @staticmethod
    def _validate_username(username):

        if not isinstance(username, str):
            raise ValueError("Invalid username.")

        username = username.strip()

        if not re.fullmatch(r"[A-Za-z0-9_-]{3,30}", username):
            raise ValueError(
                "Username must contain 3–30 characters "
                "and use only letters, numbers, underscores or hyphens."
            )

        return username

    @staticmethod
    def _validate_email(email):

        if not isinstance(email, str):
            raise ValueError("Invalid email address.")

        try:
            validated = validate_email(
                email.strip(),
                check_deliverability=False
            )

            return validated.normalized.lower()

        except EmailNotValidError:
            raise ValueError("Invalid email address.")

    @staticmethod
    def _validate_password(password):

        if not isinstance(password, str):
            raise ValueError("Invalid password.")

        if len(password) < 12:
            raise ValueError(
                "Password must contain at least 12 characters."
            )

        if len(password) > 128:
            raise ValueError(
                "Password cannot exceed 128 characters."
            )

        return password

    def register_user(self, username, email, password):

        username = self._validate_username(username)
        email = self._validate_email(email)
        password = self._validate_password(password)

        user_id = str(uuid4())

        password_hash = generate_password_hash(
            password,
            method="scrypt"
        )

        try:
            with self._connect() as connection:

                connection.execute("""
                    INSERT INTO users (
                        id,
                        username,
                        email,
                        password_hash,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    user_id,
                    username,
                    email,
                    password_hash,
                    self._timestamp()
                ))

        except sqlite3.IntegrityError:
            raise ValueError(
                "Username or email is already registered."
            )

        return User(
            user_id=user_id,
            username=username,
            email=email
        )

    def authenticate_user(self, email, password):

        if not isinstance(email, str) or not isinstance(password, str):
            return None

        email = email.strip().lower()

        with self._connect() as connection:

            row = connection.execute("""
                SELECT id, username, email, password_hash
                FROM users
                WHERE email = ?
            """, (email,)).fetchone()

        if not row:
            return None

        if not check_password_hash(
            row["password_hash"],
            password
        ):
            return None

        return User(
            user_id=row["id"],
            username=row["username"],
            email=row["email"]
        )

    def get_user_by_id(self, user_id):

        with self._connect() as connection:

            row = connection.execute("""
                SELECT id, username, email
                FROM users
                WHERE id = ?
            """, (user_id,)).fetchone()

        if not row:
            return None

        return User(
            user_id=row["id"],
            username=row["username"],
            email=row["email"]
        )
