"""
MediQueue Analytics Module
--------------------------
Provides pure Pandas functions to compute administrator KPIs,
department-wise workload summaries, and daily appointment trends
from an already-fetched (and optionally filtered) DataFrame.
"""

import pandas as pd


def _is_empty(df: pd.DataFrame | None) -> bool:
    """Return True if the DataFrame is None or contains zero rows."""
    return df is None or df.empty


def _count_by_status(df: pd.DataFrame | None, status_name: str) -> int:
    """Count rows matching a given appointment status safely."""
    if _is_empty(df) or "status" not in df.columns:
        return 0
    return int((df["status"] == status_name).sum())


def get_total_appointments(df: pd.DataFrame | None) -> int:
    """Calculate total number of appointments in the dataset."""
    if _is_empty(df):
        return 0
    return int(len(df))


def get_completed_appointments(df: pd.DataFrame | None) -> int:
    """Calculate number of Completed appointments."""
    return _count_by_status(df, "Completed")


def get_cancelled_appointments(df: pd.DataFrame | None) -> int:
    """Calculate number of Cancelled appointments."""
    return _count_by_status(df, "Cancelled")


def get_scheduled_appointments(df: pd.DataFrame | None) -> int:
    """Calculate number of Scheduled appointments."""
    return _count_by_status(df, "Scheduled")


def get_noshow_appointments(df: pd.DataFrame | None) -> int:
    """Calculate number of No-show appointments."""
    return _count_by_status(df, "No-show")


def get_cancellation_rate(df: pd.DataFrame | None) -> float:
    """
    Calculate cancellation rate percentage:
    (Cancelled appointments / Total appointments) * 100.
    Returns 0.0 if there are no appointments.
    """
    total = get_total_appointments(df)
    if total == 0:
        return 0.0
    cancelled = get_cancelled_appointments(df)
    return round((cancelled / total) * 100, 2)


def get_average_waiting_time(df: pd.DataFrame | None) -> float | None:
    """
    Calculate average waiting time (in minutes) strictly from valid
    Completed appointments where consultation actually started.
    Excludes Cancelled, Scheduled, No-show, and missing wait times.
    Returns None if no valid waiting times exist.
    """
    if _is_empty(df):
        return None

    valid_waits = pd.to_numeric(
        df.loc[df["status"] == "Completed", "waiting_time_minutes"],
        errors="coerce",
    ).dropna()

    if valid_waits.empty:
        return None

    return round(float(valid_waits.mean()), 2)


def get_kpi_summary(df: pd.DataFrame | None) -> dict:
    """Return all top-level dashboard KPIs in a clean dictionary."""
    return {
        "total_appointments": get_total_appointments(df),
        "completed_appointments": get_completed_appointments(df),
        "cancelled_appointments": get_cancelled_appointments(df),
        "scheduled_appointments": get_scheduled_appointments(df),
        "noshow_appointments": get_noshow_appointments(df),
        "cancellation_rate": get_cancellation_rate(df),
        "avg_waiting_time_minutes": get_average_waiting_time(df),
    }


def get_department_workload(df: pd.DataFrame | None) -> pd.DataFrame:
    """
    Aggregate appointment counts, cancellation rate, and average waiting time
    per department.
    """
    columns = [
        "department",
        "total_appointments",
        "completed_appointments",
        "cancelled_appointments",
        "scheduled_appointments",
        "noshow_appointments",
        "cancellation_rate",
        "avg_waiting_time_minutes",
    ]
    if _is_empty(df):
        return pd.DataFrame(columns=columns)

    rows = []
    for dept, dept_df in df.groupby("department", dropna=True):
        rows.append(
            {
                "department": dept,
                "total_appointments": get_total_appointments(dept_df),
                "completed_appointments": get_completed_appointments(dept_df),
                "cancelled_appointments": get_cancelled_appointments(dept_df),
                "scheduled_appointments": get_scheduled_appointments(dept_df),
                "noshow_appointments": get_noshow_appointments(dept_df),
                "cancellation_rate": get_cancellation_rate(dept_df),
                "avg_waiting_time_minutes": get_average_waiting_time(dept_df),
            }
        )

    summary_df = pd.DataFrame(rows, columns=columns)
    summary_df = summary_df.sort_values(
        by=["total_appointments", "department"], ascending=[False, True]
    ).reset_index(drop=True)
    return summary_df


def get_daily_trends(df: pd.DataFrame | None) -> pd.DataFrame:
    """
    Aggregate daily appointment counts by status and average waiting time
    sorted chronologically by appointment_date.
    """
    columns = [
        "appointment_date",
        "total_appointments",
        "completed_appointments",
        "cancelled_appointments",
        "scheduled_appointments",
        "noshow_appointments",
        "avg_waiting_time_minutes",
    ]
    if _is_empty(df):
        return pd.DataFrame(columns=columns)

    temp = df.copy()
    temp["appointment_date"] = pd.to_datetime(temp["appointment_date"], errors="coerce")
    temp = temp.dropna(subset=["appointment_date"])

    if temp.empty:
        return pd.DataFrame(columns=columns)

    rows = []
    for appt_date, day_df in temp.groupby("appointment_date"):
        rows.append(
            {
                "appointment_date": appt_date,
                "total_appointments": get_total_appointments(day_df),
                "completed_appointments": get_completed_appointments(day_df),
                "cancelled_appointments": get_cancelled_appointments(day_df),
                "scheduled_appointments": get_scheduled_appointments(day_df),
                "noshow_appointments": get_noshow_appointments(day_df),
                "avg_waiting_time_minutes": get_average_waiting_time(day_df),
            }
        )

    trends_df = pd.DataFrame(rows, columns=columns)
    trends_df = trends_df.sort_values(by="appointment_date", ascending=True).reset_index(
        drop=True
    )
    return trends_df
