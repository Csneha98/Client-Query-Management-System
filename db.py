"""
db.py
-----
Single place that controls how the app talks to the database.

By default this uses SQLite (file: cqms.db) so the project runs on any
laptop with zero setup. If you want to use MySQL (as the project PDF
suggests), set USE_MYSQL = True and fill in the MYSQL_CONFIG below,
then `pip install mysql-connector-python`.
"""

import sqlite3

# ---------------------------------------------------------------
# Toggle this to True if you have a MySQL server running locally.
# ---------------------------------------------------------------
USE_MYSQL = False

MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password",
    "database": "cqms",
}

SQLITE_PATH = "cqms.db"


def get_connection():
    """Return a live DB connection (SQLite or MySQL based on USE_MYSQL)."""
    if USE_MYSQL:
        import mysql.connector
        return mysql.connector.connect(**MYSQL_CONFIG)
    else:
        conn = sqlite3.connect(SQLITE_PATH, check_same_thread=False)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn


def placeholder():
    """SQLite uses '?' for parameters, MySQL uses '%s'. This keeps SQL
    statements working with either backend."""
    return "%s" if USE_MYSQL else "?"
