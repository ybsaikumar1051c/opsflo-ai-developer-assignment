"""SQLite storage for classified complaints."""

import sqlite3
from contextlib import closing
from pathlib import Path

from models import ComplaintRecord

DEFAULT_DB_PATH = Path(__file__).parent / "database" / "maintenance.db"

# The CHECK constraints enforce the allowed values in the database as well.
CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS maintenance_complaints (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint     TEXT NOT NULL,
    category      TEXT NOT NULL
                  CHECK (category IN ('Electrical', 'Mechanical', 'Sensor', 'Unknown')),
    priority      TEXT NOT NULL CHECK (priority IN ('Low', 'Medium', 'High')),
    explanation   TEXT NOT NULL,
    classified_by TEXT NOT NULL,
    created_at    DATETIME NOT NULL
)
"""


def _connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute(CREATE_TABLE)
    return connection


def save_complaint(record: ComplaintRecord, db_path: Path = DEFAULT_DB_PATH) -> ComplaintRecord:
    """Insert the record and return it with its new database id."""
    # "with connection" commits on success and rolls back on error.
    with closing(_connect(db_path)) as connection, connection:
        # Named parameters keep user text out of the SQL (no injection).
        cursor = connection.execute(
            """INSERT INTO maintenance_complaints
                   (complaint, category, priority, explanation, classified_by, created_at)
               VALUES
                   (:complaint, :category, :priority, :explanation, :classified_by, :created_at)""",
            record.model_dump(mode="json", exclude={"id"}),
        )
        return record.model_copy(update={"id": cursor.lastrowid})


def list_complaints(db_path: Path = DEFAULT_DB_PATH) -> list[ComplaintRecord]:
    with closing(_connect(db_path)) as connection:
        rows = connection.execute("SELECT * FROM maintenance_complaints ORDER BY id").fetchall()
    return [ComplaintRecord(**dict(row)) for row in rows]
