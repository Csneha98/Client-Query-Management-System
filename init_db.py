"""
init_db.py
----------
Step 1 of the project: creates the two tables we need.

    users   -> login credentials (username, hashed_password, role)
    queries -> client support queries (matches the CSV dataset columns)

Run this once:
    python init_db.py
"""

from db import get_connection

CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    role            TEXT NOT NULL CHECK(role IN ('Client', 'Support'))
);
"""

CREATE_QUERIES_TABLE = """
CREATE TABLE IF NOT EXISTS queries (
    query_id          TEXT PRIMARY KEY,
    client_email      TEXT NOT NULL,
    client_mobile     TEXT NOT NULL,
    query_heading     TEXT NOT NULL,
    query_description TEXT NOT NULL,
    status            TEXT NOT NULL DEFAULT 'Open' CHECK(status IN ('Open','Closed')),
    query_created_time TEXT NOT NULL,
    query_closed_time  TEXT
);
"""


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(CREATE_USERS_TABLE)
    cur.execute(CREATE_QUERIES_TABLE)
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Tables 'users' and 'queries' are ready.")


if __name__ == "__main__":
    init_db()
