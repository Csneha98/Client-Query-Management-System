"""
auth.py
-------
Handles password hashing and user login/registration logic,
exactly as described in the project PDF (SHA-256 via hashlib).
"""

import hashlib
from db import get_connection, placeholder


def hash_password(password: str) -> str:
    """Hash a plain-text password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username: str, password: str, role: str) -> tuple[bool, str]:
    """Insert a new user. Returns (success, message)."""
    if not username or not password:
        return False, "Username and password cannot be empty."

    conn = get_connection()
    cur = conn.cursor()
    ph = placeholder()
    try:
        cur.execute(
            f"INSERT INTO users (username, hashed_password, role) VALUES ({ph}, {ph}, {ph})",
            (username, hash_password(password), role),
        )
        conn.commit()
        return True, "Registration successful. Please log in."
    except Exception as e:
        # Covers UNIQUE constraint failures on username for both SQLite/MySQL
        if "UNIQUE" in str(e).upper() or "DUPLICATE" in str(e).upper():
            return False, "Username already exists."
        return False, f"Error: {e}"
    finally:
        cur.close()
        conn.close()


def login_user(username: str, password: str, role: str) -> tuple[bool, str]:
    """Check username + password + role against the users table."""
    conn = get_connection()
    cur = conn.cursor()
    ph = placeholder()
    cur.execute(
        f"SELECT hashed_password FROM users WHERE username = {ph} AND role = {ph}",
        (username, role),
    )
    row = cur.fetchone()
    cur.close()
    conn.close()

    if row is None:
        return False, "No such user / role combination found."
    if row[0] == hash_password(password):
        return True, "Login successful."
    return False, "Incorrect password."
