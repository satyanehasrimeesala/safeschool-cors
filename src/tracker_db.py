"""SQLite-backed preparedness tracker for per-school readiness tasks."""

import sqlite3
from datetime import date
from pathlib import Path
from typing import List
import pandas as pd

DEFAULT_ITEMS: List[str] = [
    "Evacuation plan posted",
    "Drill held this term",
    "Emergency contacts updated",
    "First-aid kit checked",
]


def init_db(db_path: str | Path) -> None:
    """Create the preparedness_tasks table if it does not exist."""
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS preparedness_tasks (
                school_id TEXT NOT NULL,
                item_name TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                last_updated TEXT NOT NULL,
                PRIMARY KEY (school_id, item_name)
            )
            """
        )
        conn.commit()


def ensure_school_items(db_path: str | Path, school_id: str) -> None:
    """Insert default preparedness items for a school if missing."""
    today = date.today().isoformat()
    with sqlite3.connect(db_path) as conn:
        for item in DEFAULT_ITEMS:
            conn.execute(
                """
                INSERT OR IGNORE INTO preparedness_tasks (school_id, item_name, status, last_updated)
                VALUES (?, ?, 'Pending', ?)
                """,
                (school_id, item, today),
            )
        conn.commit()


def get_school_tasks(db_path: str | Path, school_id: str) -> pd.DataFrame:
    """Return all preparedness tasks for a school as a DataFrame."""
    ensure_school_items(db_path, school_id)
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(
            "SELECT item_name, status, last_updated FROM preparedness_tasks WHERE school_id = ? ORDER BY item_name",
            conn,
            params=(school_id,),
        )


def update_task_status(db_path: str | Path, school_id: str, item_name: str, status: str) -> None:
    """Update the status and last_updated date for a school's preparedness task."""
    today = date.today().isoformat()
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            UPDATE preparedness_tasks
            SET status = ?, last_updated = ?
            WHERE school_id = ? AND item_name = ?
            """,
            (status, today, school_id, item_name),
        )
        conn.commit()
