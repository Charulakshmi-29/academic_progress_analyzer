"""
db.py — Database connection handler for Academic Progress Analyzer.

Provides a `get_connection()` function that returns a MySQL connection
and a `get_cursor()` context manager for safe, auto-closing cursors.
"""

import os

import mysql.connector
from mysql.connector import Error

# ── Connection configuration ──────────────────────────────────────────────────
DB_CONFIG = {
    "host":     os.environ.get("DB_HOST", "localhost"),
    "user":     os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),   # set DB_PASSWORD in your environment
    "database": os.environ.get("DB_NAME", "academic_progress_analyzer"),
}


def get_connection():
    """Return a new MySQL connection using DB_CONFIG.

    Raises:
        SystemExit: prints an error and exits if the connection fails.
    """
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"\n[DB ERROR] Could not connect to MySQL: {e}")
        print("  ► Make sure MySQL is running and DB_CONFIG in db.py is correct.")
        raise SystemExit(1)


def execute_query(query: str, params: tuple = (), fetch: bool = False):
    """Execute a single parameterised query.

    Args:
        query  : SQL string with %s placeholders.
        params : Tuple of values to bind (prevents SQL injection).
        fetch  : If True, return fetchall() results; else return lastrowid.

    Returns:
        list[tuple] if fetch=True, else int (lastrowid).
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        if fetch:
            result = cursor.fetchall()
            return result
        else:
            conn.commit()
            return cursor.lastrowid
    except Error as e:
        print(f"\n[QUERY ERROR] {e}")
        print(f"  Query : {query}")
        print(f"  Params: {params}")
        return [] if fetch else -1
    finally:
        cursor.close()
        conn.close()


def execute_many(query: str, data: list):
    """Execute a parameterised query for multiple rows (batch insert).

    Args:
        query : SQL string with %s placeholders.
        data  : List of tuples to insert.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.executemany(query, data)
        conn.commit()
    except Error as e:
        print(f"\n[BATCH ERROR] {e}")
    finally:
        cursor.close()
        conn.close()
