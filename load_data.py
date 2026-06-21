"""
load_data.py
------------
Step 2 of the project: loads the synthetic_client_queries.csv dataset
(provided with the project) into the 'queries' table. This simulates
"initial query logs" as mentioned in the problem statement.

Run this once, after init_db.py:
    python load_data.py
"""

import pandas as pd
from db import get_connection, placeholder

CSV_PATH = "synthetic_client_queries.csv"  # place the CSV next to this script


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Basic data cleaning before inserting into SQL."""
    df = df.copy()

    # Standardize column names to match our 'queries' table
    df = df.rename(columns={
        "client_email": "client_email",
        "client_mobile": "client_mobile",
        "date_raised": "query_created_time",
        "date_closed": "query_closed_time",
    })

    # Drop exact duplicate rows
    df = df.drop_duplicates()

    # Drop rows missing the essentials
    df = df.dropna(subset=["query_id", "client_email", "query_heading"])

    # Trim whitespace in text columns
    text_cols = ["client_email", "query_heading", "query_description", "status"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Normalize status values (CSV uses 'Opened'/'Closed') -> our schema uses 'Open'/'Closed'
    df["status"] = df["status"].str.strip().str.capitalize()
    df["status"] = df["status"].replace({"Opened": "Open"})

    # Closed rows must have a close date; open rows should have NULL (NaN)
    df.loc[df["status"] == "Open", "query_closed_time"] = None

    return df


def load_to_db():
    df = pd.read_csv(CSV_PATH)
    print(f"Loaded {len(df)} raw rows from CSV.")

    df = clean_data(df)
    print(f"{len(df)} rows remain after cleaning.")

    conn = get_connection()
    cur = conn.cursor()
    ph = placeholder()

    insert_sql = f"""
        INSERT OR IGNORE INTO queries
        (query_id, client_email, client_mobile, query_heading,
         query_description, status, query_created_time, query_closed_time)
        VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph})
    """
    # MySQL doesn't support 'INSERT OR IGNORE' -> use plain INSERT IGNORE syntax
    if ph == "%s":
        insert_sql = insert_sql.replace("INSERT OR IGNORE", "INSERT IGNORE")

    rows = df[[
        "query_id", "client_email", "client_mobile", "query_heading",
        "query_description", "status", "query_created_time", "query_closed_time"
    ]].values.tolist()

    cur.executemany(insert_sql, rows)
    conn.commit()
    print(f"✅ Inserted (or skipped existing) {len(rows)} rows into 'queries' table.")

    cur.close()
    conn.close()


if __name__ == "__main__":
    load_to_db()
