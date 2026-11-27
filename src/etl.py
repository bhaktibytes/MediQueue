"""
MediQueue ETL Pipeline
----------------------
Extracts department-wise raw CSV files from data/raw/, cleans and validates
appointment records, computes waiting times where consultation started, and
loads the unified dataset into data/mediqueue.db.
"""

from pathlib import Path
import sqlite3
import pandas as pd


# Project root directory (works cleanly when opened in VS Code or run via CLI)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
DB_PATH = PROJECT_ROOT / "data" / "mediqueue.db"

# Expected schema in every department CSV
REQUIRED_COLUMNS = [
    "appointment_id",
    "patient_id",
    "doctor_name",
    "appointment_date",
    "check_in_time",
    "consultation_start",
    "status",
]

# Allowed standardized statuses
VALID_STATUSES = {"Completed", "Cancelled", "Scheduled", "No-show"}

# Mapping to standardize status variations (case/spacing/spelling)
STATUS_MAP = {
    "completed": "Completed",
    "cancelled": "Cancelled",
    "canceled": "Cancelled",
    "scheduled": "Scheduled",
    "no-show": "No-show",
    "no show": "No-show",
    "noshow": "No-show",
}

# Mapping to standardize department names derived from CSV filenames
DEPARTMENT_MAP = {
    "cardiology": "Cardiology",
    "orthopedics": "Orthopedics",
    "pediatrics": "Pediatrics",
    "neurology": "Neurology",
    "general_medicine": "General Medicine",
    "general medicine": "General Medicine",
}


def standardize_department_name(raw_name: str) -> str:
    """Convert filename-based department names into clean display titles."""
    cleaned = raw_name.strip().lower().replace("-", "_")
    if cleaned in DEPARTMENT_MAP:
        return DEPARTMENT_MAP[cleaned]
    return cleaned.replace("_", " ").title()


def standardize_status(raw_status: object) -> str | None:
    """Normalize status text and return None if the status is invalid or missing."""
    if pd.isna(raw_status):
        return None
    cleaned = str(raw_status).strip().lower()
    return STATUS_MAP.get(cleaned)


def clean_optional_text(value: object) -> str | None:
    """Trim whitespace from optional text fields, preserving missing values as None."""
    if pd.isna(value):
        return None
    text = str(value).strip()
    return text if text else None


def extract_raw_data(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """
    Read all department CSV files from data/raw/, assign the department
    based on each filename, and combine them into one raw DataFrame.
    """
    csv_files = sorted(raw_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {raw_dir}")

    dataframes = []
    for file_path in csv_files:
        # Read all columns as strings first so date/time formats are validated explicitly
        df = pd.read_csv(file_path, dtype=str, keep_default_na=True)
        validate_required_columns(df, file_path.name)

        # Derive department name from filename (e.g., general_medicine.csv -> general_medicine)
        df["department"] = standardize_department_name(file_path.stem)
        dataframes.append(df)

    combined_df = pd.concat(dataframes, ignore_index=True)
    return combined_df


def validate_required_columns(df: pd.DataFrame, source_name: str) -> None:
    """Ensure a CSV file contains all required appointment columns."""
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"File '{source_name}' is missing required columns: {missing_cols}"
        )


def parse_valid_time(date_str: str, time_str: object) -> pd.Timestamp | None:
    """
    Parse an HH:MM time string on a given valid date.
    Returns None if empty or invalid.
    """
    cleaned_time = clean_optional_text(time_str)
    if cleaned_time is None:
        return None

    parsed = pd.to_datetime(
        f"{date_str} {cleaned_time}",
        format="%Y-%m-%d %H:%M",
        errors="coerce",
    )
    return None if pd.isna(parsed) else parsed


def transform_appointments(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Clean, validate, deduplicate, and enrich raw appointment data.
    Returns the cleaned DataFrame and a summary report dictionary.
    """
    df = raw_df.copy()
    total_raw_records = len(df)

    # 1. Clean text columns without inventing missing values
    df["appointment_id"] = df["appointment_id"].apply(clean_optional_text)
    df["patient_id"] = df["patient_id"].apply(clean_optional_text)
    df["doctor_name"] = df["doctor_name"].apply(clean_optional_text)
    df["appointment_date"] = df["appointment_date"].apply(clean_optional_text)
    df["check_in_time"] = df["check_in_time"].apply(clean_optional_text)
    df["consultation_start"] = df["consultation_start"].apply(clean_optional_text)
    df["status"] = df["status"].apply(standardize_status)

    # 2. Remove duplicate appointment IDs (keep the first occurrence)
    non_null_id_mask = df["appointment_id"].notna()
    duplicate_mask = non_null_id_mask & df["appointment_id"].duplicated(keep="first")
    duplicate_records_removed = int(duplicate_mask.sum())
    df = df[~duplicate_mask].copy()

    # 3. Validate appointment_date (YYYY-MM-DD) and standardized status
    parsed_dates = pd.to_datetime(
        df["appointment_date"], format="%Y-%m-%d", errors="coerce"
    )
    valid_id_mask = df["appointment_id"].notna()
    valid_date_mask = parsed_dates.notna()
    valid_status_mask = df["status"].isin(VALID_STATUSES)

    valid_record_mask = valid_id_mask & valid_date_mask & valid_status_mask
    invalid_records_rejected = int((~valid_record_mask).sum())

    # Keep only records with valid ID, valid date, and valid status
    clean_df = df[valid_record_mask].copy()
    clean_df["appointment_date"] = parsed_dates[valid_record_mask].dt.strftime("%Y-%m-%d")

    # 4. Validate timestamps and calculate waiting time (only when consultation started)
    invalid_timestamp_count = 0
    missing_value_count = 0
    waiting_times: list[int | None] = []
    cleaned_check_ins: list[str | None] = []
    cleaned_consult_starts: list[str | None] = []

    for row in clean_df.itertuples(index=False):
        check_in_raw = row.check_in_time
        consult_raw = row.consultation_start

        check_in_dt = parse_valid_time(row.appointment_date, check_in_raw)
        consult_dt = parse_valid_time(row.appointment_date, consult_raw)

        # Flag malformed non-empty time strings (e.g., "25:90" or "N/A")
        has_bad_check_in = check_in_raw is not None and check_in_dt is None
        has_bad_consult = consult_raw is not None and consult_dt is None

        # Check logical order when both timestamps exist
        has_negative_wait = (
            check_in_dt is not None
            and consult_dt is not None
            and consult_dt < check_in_dt
        )

        if has_bad_check_in or has_bad_consult or has_negative_wait:
            invalid_timestamp_count += 1

        # Count records that have genuine missing fields (patient_id, doctor_name,
        # or missing check-in/consultation times on a Completed appointment)
        missing_core_info = pd.isna(row.patient_id) or pd.isna(row.doctor_name)
        missing_completed_times = row.status == "Completed" and (
            pd.isna(check_in_raw) or pd.isna(consult_raw)
        )
        if missing_core_info or missing_completed_times:
            missing_value_count += 1

        # Keep clean formatted HH:MM values where valid; clear invalid ones to None
        valid_check_in_str = (
            check_in_dt.strftime("%H:%M") if (check_in_dt is not None and not has_negative_wait) else None
        )
        valid_consult_str = (
            consult_dt.strftime("%H:%M") if (consult_dt is not None and not has_negative_wait) else None
        )
        cleaned_check_ins.append(valid_check_in_str)
        cleaned_consult_starts.append(valid_consult_str)

        # Calculate waiting time ONLY for Completed appointments with valid timestamps
        if (
            row.status == "Completed"
            and check_in_dt is not None
            and consult_dt is not None
            and not has_negative_wait
        ):
            wait_mins = int((consult_dt - check_in_dt).total_seconds() // 60)
            waiting_times.append(wait_mins)
        else:
            # Cancelled, Scheduled, No-show, or incomplete timestamps get NULL waiting time
            waiting_times.append(None)

    clean_df["check_in_time"] = cleaned_check_ins
    clean_df["consultation_start"] = cleaned_consult_starts
    clean_df["waiting_time_minutes"] = pd.Series(waiting_times, index=clean_df.index, dtype="Int64")

    # Arrange final column order cleanly
    final_columns = [
        "appointment_id",
        "patient_id",
        "doctor_name",
        "department",
        "appointment_date",
        "check_in_time",
        "consultation_start",
        "status",
        "waiting_time_minutes",
    ]
    clean_df = clean_df[final_columns].reset_index(drop=True)

    report = {
        "total_raw_records": total_raw_records,
        "valid_records_loaded": len(clean_df),
        "duplicate_records_removed": duplicate_records_removed,
        "invalid_records_rejected": invalid_records_rejected,
        "records_with_missing_values": missing_value_count,
        "records_with_invalid_timestamps": invalid_timestamp_count,
        "records_with_calculated_waiting_time": int(clean_df["waiting_time_minutes"].notna().sum()),
    }
    return clean_df, report


def load_to_sqlite(clean_df: pd.DataFrame, db_path: Path = DB_PATH) -> None:
    """
    Create the SQLite appointments table (with unique appointment_id)
    and safely load the cleaned dataset so reruns never create duplicates.
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)

    create_table_sql = """
    CREATE TABLE IF NOT EXISTS appointments (
        appointment_id TEXT PRIMARY KEY,
        patient_id TEXT,
        doctor_name TEXT,
        department TEXT NOT NULL,
        appointment_date TEXT NOT NULL,
        check_in_time TEXT,
        consultation_start TEXT,
        status TEXT NOT NULL,
        waiting_time_minutes INTEGER
    );
    """

    insert_sql = """
    INSERT INTO appointments (
        appointment_id,
        patient_id,
        doctor_name,
        department,
        appointment_date,
        check_in_time,
        consultation_start,
        status,
        waiting_time_minutes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
    """

    # Convert pandas NA/NaN values to Python None so SQLite stores true NULLs
    records = [
        (
            row.appointment_id,
            None if pd.isna(row.patient_id) else row.patient_id,
            None if pd.isna(row.doctor_name) else row.doctor_name,
            row.department,
            row.appointment_date,
            None if pd.isna(row.check_in_time) else row.check_in_time,
            None if pd.isna(row.consultation_start) else row.consultation_start,
            row.status,
            None if pd.isna(row.waiting_time_minutes) else int(row.waiting_time_minutes),
        )
        for row in clean_df.itertuples(index=False)
    ]

    with sqlite3.connect(db_path) as conn:
        conn.execute(create_table_sql)
        # Clear existing rows before reloading so the pipeline is idempotent
        conn.execute("DELETE FROM appointments;")
        conn.executemany(insert_sql, records)
        conn.commit()


def print_etl_report(report: dict) -> None:
    """Print a clean, readable ETL execution summary."""
    print("\n=== MediQueue ETL Execution Report ===")
    print(f"Total raw records                    : {report['total_raw_records']}")
    print(f"Valid records loaded                 : {report['valid_records_loaded']}")
    print(f"Duplicate records removed            : {report['duplicate_records_removed']}")
    print(f"Invalid records rejected             : {report['invalid_records_rejected']}")
    print(f"Records with missing values          : {report['records_with_missing_values']}")
    print(f"Records with invalid timestamps      : {report['records_with_invalid_timestamps']}")
    print(f"Records with calculated waiting time : {report['records_with_calculated_waiting_time']}")
    print("======================================\n")


def run_etl(raw_dir: Path = RAW_DATA_DIR, db_path: Path = DB_PATH) -> dict:
    """Run the full Extract -> Transform -> Load pipeline."""
    raw_df = extract_raw_data(raw_dir)
    clean_df, report = transform_appointments(raw_df)
    load_to_sqlite(clean_df, db_path)
    print_etl_report(report)
    return report


if __name__ == "__main__":
    run_etl()
