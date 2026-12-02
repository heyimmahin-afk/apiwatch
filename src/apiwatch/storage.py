from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from platformdirs import user_data_path


def database_path() -> Path:
    return Path(user_data_path("apiwatch")) / "apiwatch.db"


def connect(path: Path | None = None) -> sqlite3.Connection:
    db_path = path or database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(db_path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute(
        "CREATE TABLE IF NOT EXISTS endpoints ("
        "id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, url TEXT NOT NULL, "
        "expected_status INTEGER NOT NULL DEFAULT 200, timeout REAL NOT NULL DEFAULT 10)"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS checks ("
        "id INTEGER PRIMARY KEY, endpoint_id INTEGER NOT NULL, "
        "checked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, success INTEGER NOT NULL, "
        "status_code INTEGER, response_ms REAL, error TEXT, "
        "FOREIGN KEY(endpoint_id) REFERENCES endpoints(id) ON DELETE CASCADE)"
    )
    db.commit()
    return db


def add_endpoint(db: sqlite3.Connection, name: str, url: str,
                 expected_status: int = 200, timeout: float = 10) -> None:
    db.execute(
        "INSERT INTO endpoints(name, url, expected_status, timeout) VALUES (?, ?, ?, ?)",
        (name, url, expected_status, timeout),
    )
    db.commit()


def get_endpoints(db: sqlite3.Connection) -> list[dict[str, Any]]:
    return [dict(row) for row in db.execute("SELECT * FROM endpoints ORDER BY name")]


def get_endpoint(db: sqlite3.Connection, name: str) -> dict[str, Any] | None:
    row = db.execute("SELECT * FROM endpoints WHERE name = ?", (name,)).fetchone()
    return dict(row) if row else None


def remove_endpoint(db: sqlite3.Connection, name: str) -> bool:
    db.execute("DELETE FROM checks WHERE endpoint_id IN "
               "(SELECT id FROM endpoints WHERE name = ?)", (name,))
    cur = db.execute("DELETE FROM endpoints WHERE name = ?", (name,))
    db.commit()
    return cur.rowcount > 0


def save_check(db: sqlite3.Connection, endpoint_id: int, success: bool,
               status_code: int | None, response_ms: float | None,
               error: str | None) -> None:
    db.execute(
        "INSERT INTO checks(endpoint_id, success, status_code, response_ms, error) "
        "VALUES (?, ?, ?, ?, ?)",
        (endpoint_id, int(success), status_code, response_ms, error),
    )
    db.commit()


def get_history(db: sqlite3.Connection, name: str, limit: int = 20) -> list[dict[str, Any]]:
    rows = db.execute(
        "SELECT c.* FROM checks c JOIN endpoints e ON e.id = c.endpoint_id "
        "WHERE e.name = ? ORDER BY c.id DESC LIMIT ?", (name, limit)
    )
    return [dict(row) for row in rows]


def export_checks(db: sqlite3.Connection) -> str:
    rows = db.execute(
        "SELECT e.name, e.url, c.checked_at, c.success, c.status_code, "
        "c.response_ms, c.error FROM checks c JOIN endpoints e ON e.id = c.endpoint_id "
        "ORDER BY c.id"
    )
    return json.dumps([dict(row) for row in rows], indent=2)
