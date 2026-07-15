import json
import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = os.environ.get("DATABASE_PATH", str(DATA_DIR / "unipath.db"))
SEED_PATH = DATA_DIR / "seed_data.json"

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    district TEXT,
    stream TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS programs (
    id TEXT PRIMARY KEY,
    university TEXT NOT NULL,
    program_name TEXT NOT NULL,
    eligible_streams TEXT NOT NULL,
    faculty TEXT
);

CREATE TABLE IF NOT EXISTS cutoff_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    program_id TEXT NOT NULL,
    year INTEGER NOT NULL,
    district TEXT NOT NULL,
    quota_type TEXT NOT NULL,
    zscore_cutoff REAL NOT NULL,
    FOREIGN KEY (program_id) REFERENCES programs (id)
);

CREATE TABLE IF NOT EXISTS aptitude_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    test_name TEXT NOT NULL,
    attempt_date TEXT NOT NULL,
    score REAL NOT NULL,
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS counselor_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    role TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables and seed reference data if the database is empty."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()

    count = conn.execute("SELECT COUNT(*) AS c FROM programs").fetchone()["c"]
    if count == 0:
        _seed(conn)
    conn.close()


def _seed(conn):
    with open(SEED_PATH, encoding="utf-8") as f:
        seed = json.load(f)

    for program in seed["programs"]:
        conn.execute(
            """INSERT INTO programs (id, university, program_name, eligible_streams, faculty)
               VALUES (?, ?, ?, ?, ?)""",
            (
                program["id"],
                program["university"],
                program["program_name"],
                json.dumps(program["eligible_streams"]),
                program.get("faculty"),
            ),
        )

    for row in seed["cutoff_history"]:
        conn.execute(
            """INSERT INTO cutoff_history (program_id, year, district, quota_type, zscore_cutoff)
               VALUES (?, ?, ?, ?, ?)""",
            (row["program_id"], row["year"], row["district"], row["quota_type"], row["zscore_cutoff"]),
        )

    conn.commit()


def get_static_reference():
    """Districts, streams, and quota types are static lists served straight from seed data."""
    with open(SEED_PATH, encoding="utf-8") as f:
        seed = json.load(f)
    return {
        "districts": seed["districts"],
        "streams": seed["streams"],
        "quota_types": seed["quota_types"],
    }
