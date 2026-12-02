import json
import sqlite3

from models import RunDetail, RunSummary

DB_PATH = "results.db"


def _connect() -> sqlite3.Connection:
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row  # lets us read columns by name
    db.execute(
        """CREATE TABLE IF NOT EXISTS results (
            calculation TEXT,
            run_name TEXT,
            inputs TEXT,
            result TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (calculation, run_name)
        )"""
    )
    return db


def save_result(calculation: str, run_name: str, inputs: dict, result: dict) -> None:
    """Store a finished calculation (inputs and result) in SQLite, replacing any run with the same name."""
    with _connect() as db:
        db.execute(
            "INSERT OR REPLACE INTO results (calculation, run_name, inputs, result) VALUES (?, ?, ?, ?)",
            (calculation, run_name, json.dumps(inputs), json.dumps(result)),
        )


def get_run(calculation: str, run_name: str) -> RunDetail | None:
    """Return a stored run, or None."""
    with _connect() as db:
        row = db.execute(
            "SELECT inputs, result, created_at FROM results WHERE calculation = ? AND run_name = ?",
            (calculation, run_name),
        ).fetchone()
    if row is None:
        return None
    return RunDetail(
        status="complete",
        inputs=json.loads(row["inputs"]),
        result=json.loads(row["result"]),
        created_at=row["created_at"],
    )


def list_runs(calculation: str) -> list[RunSummary]:
    """Return every stored run of a calculation, newest first."""
    with _connect() as db:
        rows = db.execute(
            "SELECT run_name, inputs, created_at FROM results WHERE calculation = ? ORDER BY created_at DESC",
            (calculation,),
        ).fetchall()
    return [
        RunSummary(run_name=r["run_name"], inputs=json.loads(r["inputs"]), created_at=r["created_at"])
        for r in rows
    ]


def rename_run(calculation: str, run_name: str, new_run_name: str) -> None:
    with _connect() as db:
        db.execute(
            "UPDATE results SET run_name = ? WHERE calculation = ? AND run_name = ?",
            (new_run_name, calculation, run_name),
        )
