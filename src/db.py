"""
MediQueue Database Access Module
--------------------------------
Provides simple, read-only helper functions to connect to data/mediqueue.db
and fetch appointment records, department lists, and date boundaries.
"""

from datetime import date, datetime
from pathlib import Path
import sqlite3
import pandas as pd


# Project root directory (works cleanly when opened in VS Code or run via CLI)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "mediqueue.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """
    Open a connection to the SQLite database.
    Raises a clear error if the database file does not exist yet.
    """
    resolved_path = Path(db_path)
    if not resolved_path.exists():
        raise FileNotFoundError(
            f"SQLite database not found at '{resolved_path}'. "
            "Please run 'python src/etl.py' first to create and populate the database."
        )

    return sqlite3.connect(resolved_path)


def _format_date_filter(value: str | date | datetime | None) -> str | None:
    """Convert a date, datetime, or string into a 'YYYY-MM-DD' string for SQL filtering."""
    if value is None:
        return None
    if isinstance(value, (date, datetime)):
        return value.strftime("%Y-%m-%d")
    return str(value).strip() or None


def fetch_appointments(
    start_date: str | date | datetime | None = None,
    end_date: str | date | datetime | None = None,
    departments: str | list[str] | tuple[str, ...] | None = None,
    db_path: Path = DB_PATH,
) -> pd.DataFrame:
    """
    Fetch appointment records from SQLite into a Pandas DataFrame.
    Supports optional start_date, end_date, and department(s) filters.
    """
    query = """
    SELECT
        appointment_id,
        patient_id,
        doctor_name,
        department,
        appointment_date,
        check_in_time,
        consultation_start,
        status,
        waiting_time_minutes
    FROM appointments
    """

    conditions: list[str] = []
    params: list[object] = []

    start_str = _format_date_filter(start_date)
    if start_str is not None:
        conditions.append("appointment_date >= ?")
        params.append(start_str)

    end_str = _format_date_filter(end_date)
    if end_str is not None:
        conditions.append("appointment_date <= ?")
        params.append(end_str)

    if departments is not None:
        # Allow either a single department name or a list/tuple of names
        dept_list = [departments] if isinstance(departments, str) else list(departments)
        dept_list = [d.strip() for d in dept_list if d and d.strip()]

        if not dept_list:
            # An explicitly empty department selection returns zero rows
            conditions.append("1 = 0")
        else:
            placeholders = ", ".join(["?"] * len(dept_list))
            conditions.append(f"department IN ({placeholders})")
            params.extend(dept_list)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY appointment_date ASC, check_in_time ASC, appointment_id ASC;"

    with get_connection(db_path) as conn:
        df = pd.read_sql_query(query, conn, params=params)

    # Ensure clean column types for downstream analytics
    if not df.empty:
        df["appointment_date"] = pd.to_datetime(df["appointment_date"], format="%Y-%m-%d")
        df["waiting_time_minutes"] = pd.to_numeric(
            df["waiting_time_minutes"], errors="coerce"
        ).astype("Int64")

    return df


def fetch_departments(db_path: Path = DB_PATH) -> list[str]:
    """Return a sorted list of distinct department names in the database."""
    query = """
    SELECT DISTINCT department
    FROM appointments
    WHERE department IS NOT NULL
    ORDER BY department ASC;
    """
    with get_connection(db_path) as conn:
        rows = conn.execute(query).fetchall()

    return [row[0] for row in rows]


def fetch_date_bounds(db_path: Path = DB_PATH) -> tuple[date | None, date | None]:
    """Return the (earliest_date, latest_date) tuple from the appointments table."""
    query = """
    SELECT MIN(appointment_date), MAX(appointment_date)
    FROM appointments;
    """
    with get_connection(db_path) as conn:
        min_str, max_str = conn.execute(query).fetchone()

    if not min_str or not max_str:
        return None, None

    return date.fromisoformat(min_str), date.fromisoformat(max_str)
