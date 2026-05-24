"""
database.py – SQLite connection helper for tasks 8.1 and 8.2.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "app.db"


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # allows dict-style access
    return conn


def init_db():
    """Create all tables if they don't exist. Call once on startup."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Task 8.1 – users table (plain passwords per assignment requirement)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    NOT NULL,
            password TEXT    NOT NULL
        )
    """)

    # Task 8.2 – todos table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT    NOT NULL,
            description TEXT    NOT NULL,
            completed   INTEGER NOT NULL DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()
