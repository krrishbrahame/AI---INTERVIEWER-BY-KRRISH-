"""Local account storage for the Streamlit authentication flow."""

import hashlib
import hmac
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any


DB_PATH = Path(__file__).with_name("auth.db")
PBKDF2_ITERATIONS = 200_000
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AccountError(ValueError):
    """A user-facing account validation error."""


class AccountExistsError(AccountError):
    """Raised when an account already exists for an email address."""


def _connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path, timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(db_path: Path = DB_PATH) -> None:
    with closing(_connect(db_path)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL UNIQUE,
                    full_name TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )


def _normalize_email(email: str) -> str:
    normalized = email.strip().lower()
    if not EMAIL_PATTERN.fullmatch(normalized):
        raise AccountError("Enter a valid email address.")
    return normalized


def _validate_password(password: str) -> None:
    if not 8 <= len(password) <= 128:
        raise AccountError("Password must contain 8–128 characters.")


def _hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    return "pbkdf2_sha256${}${}${}".format(
        PBKDF2_ITERATIONS,
        salt.hex(),
        digest.hex(),
    )


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt_hex, digest_hex = stored_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_text)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
    except (ValueError, TypeError):
        return False

    actual = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(actual, expected)


def create_account(
    full_name: str,
    email: str,
    password: str,
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    clean_name = full_name.strip()
    if not 2 <= len(clean_name) <= 80:
        raise AccountError("Name must contain 2–80 characters.")

    normalized_email = _normalize_email(email)
    _validate_password(password)
    initialize_database(db_path)

    try:
        with closing(_connect(db_path)) as connection:
            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO users (email, full_name, password_hash)
                    VALUES (?, ?, ?)
                    """,
                    (normalized_email, clean_name, _hash_password(password)),
                )
                account_id = cursor.lastrowid
    except sqlite3.IntegrityError as error:
        raise AccountExistsError(
            "An account already exists for this email address."
        ) from error

    return {
        "id": account_id,
        "email": normalized_email,
        "full_name": clean_name,
    }


def authenticate(
    email: str,
    password: str,
    db_path: Path = DB_PATH,
) -> dict[str, Any] | None:
    normalized_email = _normalize_email(email)
    initialize_database(db_path)

    with closing(_connect(db_path)) as connection:
        row = connection.execute(
            "SELECT id, email, full_name, password_hash FROM users WHERE email = ?",
            (normalized_email,),
        ).fetchone()

    if row is None or not _verify_password(password, row["password_hash"]):
        return None
    return {
        "id": row["id"],
        "email": row["email"],
        "full_name": row["full_name"],
    }
