"""
database.py — SQLite wrapper for Purologix water test reports.
"""

import sqlite3
import os

DB_PATH = os.environ.get("DB_PATH", "purologix.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                code        TEXT PRIMARY KEY,
                customer_name TEXT,
                customer_email TEXT,
                customer_phone TEXT,
                address     TEXT,
                water_source TEXT,
                test_date   TEXT,
                html        TEXT,
                created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


def code_exists(code: str) -> bool:
    with get_conn() as conn:
        row = conn.execute("SELECT 1 FROM reports WHERE code = ?", (code,)).fetchone()
        return row is not None


def save_report(code: str, customer: dict, html: str):
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO reports (code, customer_name, customer_email, customer_phone,
                                  address, water_source, test_date, html)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            code,
            customer.get("customer_name", ""),
            customer.get("customer_email", ""),
            customer.get("customer_phone", ""),
            customer.get("address", ""),
            customer.get("water_source", "city"),
            customer.get("test_date", ""),
            html,
        ))
        conn.commit()


def get_report(code: str):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM reports WHERE code = ?", (code,)).fetchone()
        return dict(row) if row else None


def list_reports(limit: int = 100):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT code, customer_name, address, water_source, test_date, created_at "
            "FROM reports ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]
