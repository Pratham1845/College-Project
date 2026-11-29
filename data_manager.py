"""CSV-backed storage helpers for employees, assessments and action records."""

import os
import tempfile
import uuid
from datetime import datetime
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

EMPLOYEE_COLUMNS = [
    "employee_id",
    "employee_name",
    "department",
    "designation",
    "email",
    "date_added",
]

ASSESSMENT_COLUMNS = [
    "assessment_id",
    "employee_id",
    "assessment_date",
    "q1",
    "q2",
    "q3",
    "q4",
    "q5",
    "q6",
    "q7",
    "q8",
    "q9",
    "q10",
    "burnout_score",
    "risk_category",
]

ACTION_COLUMNS = [
    "action_id",
    "employee_id",
    "assessment_id",
    "action_description",
    "follow_up_date",
    "status",
    "follow_up_notes",
    "date_created",
]


def ensure_data_storage():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    initialize_csv("employees.csv", EMPLOYEE_COLUMNS)
    initialize_csv("assessments.csv", ASSESSMENT_COLUMNS)
    initialize_csv("actions.csv", ACTION_COLUMNS)


def initialize_csv(filename: str, columns):
    path = DATA_DIR / filename
    if not path.exists() or path.stat().st_size == 0:
        pd.DataFrame(columns=columns).to_csv(path, index=False)
        return

    try:
        frame = pd.read_csv(path)
        missing = [column for column in columns if column not in frame.columns]
        if missing:
            for column in missing:
                frame[column] = ""
            frame = frame.reindex(columns=columns)
            safe_write_csv(frame, path)
    except pd.errors.EmptyDataError:
        pd.DataFrame(columns=columns).to_csv(path, index=False)


def safe_write_csv(frame: pd.DataFrame, path: Path):
    """Write to a temporary file, then replace the CSV atomically."""
    temp_path = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            suffix=".csv",
            dir=str(path.parent),
            delete=False,
        ) as temp_file:
            temp_path = temp_file.name
            frame.to_csv(temp_file, index=False)
        os.replace(temp_path, path)
    except Exception as error:
        if temp_path:
            try:
                os.unlink(temp_path)
            except OSError:
                pass
        raise RuntimeError(f"Could not safely update {path.name}: {error}") from error


def read_csv(filename: str, columns):
    ensure_data_storage()
    path = DATA_DIR / filename
    try:
        frame = pd.read_csv(path)
    except (FileNotFoundError, pd.errors.EmptyDataError, pd.errors.ParserError, OSError):
        frame = pd.DataFrame(columns=columns)

    for column in columns:
        if column not in frame.columns:
            frame[column] = ""
    return frame.reindex(columns=columns)


def append_csv(filename: str, columns, record: dict):
    frame = read_csv(filename, columns)
    new_row = pd.DataFrame([{column: record.get(column, "") for column in columns}])
    updated = pd.concat([frame, new_row], ignore_index=True)
    safe_write_csv(updated, DATA_DIR / filename)
    return updated


def replace_csv(filename: str, columns, frame: pd.DataFrame):
    normalized = frame.reindex(columns=columns)
    safe_write_csv(normalized, DATA_DIR / filename)
    return normalized


def read_employees():
    return read_csv("employees.csv", EMPLOYEE_COLUMNS)


def read_assessments():
    return read_csv("assessments.csv", ASSESSMENT_COLUMNS)


def read_actions():
    return read_csv("actions.csv", ACTION_COLUMNS)


def append_employee(record: dict):
    return append_csv("employees.csv", EMPLOYEE_COLUMNS, record)


def append_assessment(record: dict):
    return append_csv("assessments.csv", ASSESSMENT_COLUMNS, record)


def append_action(record: dict):
    return append_csv("actions.csv", ACTION_COLUMNS, record)


def replace_employees(frame: pd.DataFrame):
    return replace_csv("employees.csv", EMPLOYEE_COLUMNS, frame)


def replace_assessments(frame: pd.DataFrame):
    return replace_csv("assessments.csv", ASSESSMENT_COLUMNS, frame)


def replace_actions(frame: pd.DataFrame):
    return replace_csv("actions.csv", ACTION_COLUMNS, frame)


def unique_employee_id(prefix: str = "EMP") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"


def unique_assessment_id() -> str:
    return f"ASS-{uuid.uuid4().hex[:10].upper()}"


def unique_action_id() -> str:
    return f"ACT-{uuid.uuid4().hex[:10].upper()}"


def utc_now_string() -> str:
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M")
