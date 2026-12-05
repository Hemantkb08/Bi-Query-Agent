import os
import re
import sqlite3

DB_PATH = "data/expenses.db"

EXPENSES_DATA = [
    ("Thomso", "Cultural", 50000, "2026-10-15"),
    ("Cognizance", "Technical", 80000, "2026-03-10"),
    ("Sangram", "Sports", 30000, "2026-02-20"),
    ("E-Summit", "Technical", 60000, "2026-09-05"),
    ("Thomso", "Cultural", 25000, "2026-10-16"),
    ("General", "Administrative", 15000, "2026-01-12"),
    ("Cognizance", "Technical", 40000, "2026-03-11"),
    ("Sangram", "Sports", 20000, "2026-02-21"),
    ("E-Summit", "Technical", 35000, "2026-09-06"),
    ("General", "Administrative", 10000, "2026-01-15"),
]

FORBIDDEN = ["insert", "update", "delete", "drop", "alter", "create",
             "replace", "attach", "pragma", "truncate", "vacuum"]


def setup_database():
    """Create the table and insert sample data only if it is empty."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_name TEXT,
        category TEXT,
        amount REAL,
        expense_date TEXT
    )
    """)

    cursor.execute("SELECT COUNT(*) FROM expenses")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
        INSERT INTO expenses (event_name, category, amount, expense_date)
        VALUES (?, ?, ?, ?)
        """, EXPENSES_DATA)
        print("Sample data inserted successfully!")
    else:
        print("Database already has data, skipping insert.")

    conn.commit()
    conn.close()


def get_categories():
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    rows = conn.execute("SELECT DISTINCT category FROM expenses").fetchall()
    conn.close()
    return [r[0] for r in rows]


def validate_sql(sql: str) -> str:
    # remove markdown fences if the LLM adds them
    sql = re.sub(r"^```(?:sql)?|```$", "", sql.strip(), flags=re.IGNORECASE).strip()
    sql = sql.rstrip(";").strip()

    if not sql.lower().startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")
    if ";" in sql:
        raise ValueError("Multiple statements are not allowed.")
    for word in FORBIDDEN:
        if re.search(rf"\b{word}\b", sql, re.IGNORECASE):
            raise ValueError(f"Forbidden keyword detected: {word}")
    return sql


def execute_query(query: str):
    """Validate, then run on a read-only connection. Returns (columns, rows)."""
    query = validate_sql(query)

    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        columns = [d[0] for d in cursor.description]
        rows = cursor.fetchall()
        return columns, rows
    finally:
        conn.close()