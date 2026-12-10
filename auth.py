"""
Authentication and Session Management for Bengaluru Carbon Emission Tracker.

Provides SQLite-backed user registration/login, bcrypt password hashing,
and HMAC-SHA256 signed HTTP-only session cookies.
"""

import os
import re
import hmac
import json
import time
import base64
import hashlib
import secrets
import sqlite3
from typing import Optional, Dict, Any

import bcrypt
from fastapi import Request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "users.db")
SECRET_FILE = os.path.join(DATA_DIR, ".secret_key")

SESSION_COOKIE_NAME = "blr_carbon_session"
SESSION_TTL_SECONDS = 60 * 60 * 24 * 7  # 7 days

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def _get_secret_key() -> bytes:
    """Loads or generates a persistent HMAC secret key for session signing."""
    env_secret = os.environ.get("CARBON_SECRET_KEY")
    if env_secret:
        return env_secret.encode("utf-8")

    os.makedirs(DATA_DIR, exist_ok=True)
    if os.path.exists(SECRET_FILE):
        with open(SECRET_FILE, "r", encoding="utf-8") as f:
            key = f.read().strip()
            if key:
                return key.encode("utf-8")

    new_key = secrets.token_hex(32)
    with open(SECRET_FILE, "w", encoding="utf-8") as f:
        f.write(new_key)
    return new_key.encode("utf-8")


def get_db_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    """Opens a SQLite connection with row dictionary access."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    """Hashes a plaintext password with bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Verifies a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def init_db(db_path: str = DB_PATH) -> None:
    """Initializes the SQLite users table and seeds a demo student account."""
    conn = get_db_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'student',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()

        # Seed a demo user for quick project presentation if not already present
        demo_email = "student@bengaluru.edu"
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (demo_email,)).fetchone()
        if not existing:
            conn.execute(
                "INSERT INTO users (full_name, email, password_hash, role) VALUES (?, ?, ?, ?)",
                ("Bengaluru Student", demo_email, hash_password("Bengaluru@2026"), "student"),
            )
            conn.commit()
    finally:
        conn.close()


def validate_registration_fields(full_name: str, email: str, password: str) -> Optional[str]:
    """Validates registration inputs; returns an error message or None if valid."""
    if not full_name or len(full_name.strip()) < 2:
        return "Full name must be at least 2 characters long."
    if len(full_name.strip()) > 80:
        return "Full name must be under 80 characters."
    clean_email = (email or "").strip().lower()
    if not EMAIL_REGEX.match(clean_email):
        return "Please enter a valid email address."
    if not password or len(password) < 6:
        return "Password must be at least 6 characters long."
    if len(password.encode("utf-8")) > 72:
        return "Password must be 72 characters or fewer."
    return None


def create_user(full_name: str, email: str, password: str, db_path: str = DB_PATH) -> Dict[str, Any]:
    """Registers a new user in SQLite and returns the public user record."""
    err = validate_registration_fields(full_name, email, password)
    if err:
        raise ValueError(err)

    clean_name = full_name.strip()
    clean_email = email.strip().lower()
    pw_hash = hash_password(password)

    conn = get_db_connection(db_path)
    try:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (clean_email,)).fetchone()
        if existing:
            raise ValueError("An account with this email already exists.")

        cursor = conn.execute(
            "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
            (clean_name, clean_email, pw_hash),
        )
        conn.commit()
        user_id = cursor.lastrowid
        return {
            "id": user_id,
            "full_name": clean_name,
            "email": clean_email,
            "role": "student",
        }
    finally:
        conn.close()


def authenticate_user(email: str, password: str, db_path: str = DB_PATH) -> Optional[Dict[str, Any]]:
    """Checks email & password credentials and returns user dict or None."""
    clean_email = (email or "").strip().lower()
    if not clean_email or not password:
        return None

    conn = get_db_connection(db_path)
    try:
        row = conn.execute(
            "SELECT id, full_name, email, password_hash, role FROM users WHERE email = ?",
            (clean_email,),
        ).fetchone()
        if not row:
            return None
        if not verify_password(password, row["password_hash"]):
            return None
        return {
            "id": row["id"],
            "full_name": row["full_name"],
            "email": row["email"],
            "role": row["role"],
        }
    finally:
        conn.close()


def create_session_token(user: Dict[str, Any]) -> str:
    """Creates a signed session token containing user identity and expiry."""
    payload = {
        "id": user["id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "role": user.get("role", "student"),
        "exp": int(time.time()) + SESSION_TTL_SECONDS,
    }
    payload_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    payload_b64 = base64.urlsafe_b64encode(payload_bytes).decode("ascii")
    sig = hmac.new(_get_secret_key(), payload_b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{payload_b64}.{sig}"


def verify_session_token(token: str) -> Optional[Dict[str, Any]]:
    """Verifies signature and expiration of a session token."""
    if not token or "." not in token:
        return None
    try:
        payload_b64, sig = token.split(".", 1)
        expected_sig = hmac.new(_get_secret_key(), payload_b64.encode("ascii"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected_sig):
            return None
        payload_json = base64.urlsafe_b64decode(payload_b64.encode("ascii")).decode("utf-8")
        payload = json.loads(payload_json)
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return {
            "id": payload["id"],
            "full_name": payload["full_name"],
            "email": payload["email"],
            "role": payload.get("role", "student"),
        }
    except Exception:
        return None


def get_current_user(request: Request) -> Optional[Dict[str, Any]]:
    """Extracts the authenticated user from the request's session cookie."""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        return None
    return verify_session_token(token)


# Ensure SQLite DB and demo account exist on module import
init_db()
