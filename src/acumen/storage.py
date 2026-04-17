"""Storage layer — JSON + SQLite persistence for audiological results."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Optional

from acumen.models import (
    CompanogramResult,
    ConductionResult,
    FlakegramResult,
    FullDiagnostic,
    IsolationResult,
    SRTResult,
    TestigramResult,
)


def _to_dict(obj: Any) -> dict:
    """Convert a dataclass result to a JSON-serializable dict."""
    if hasattr(obj, "__dataclass_fields__"):
        result = {}
        for key, value in obj.__dict__.items():
            if key.startswith("_"):
                continue
            result[key] = _to_dict(value)
        return result
    elif isinstance(value, list):
        return [_to_dict(item) for item in obj]
    elif isinstance(value, dict):
        return {k: _to_dict(v) for k, v in obj.items()}
    elif isinstance(value, tuple):
        return list(value)
    else:
        return obj


def result_to_dict(obj: Any) -> Any:
    """Recursively convert a dataclass result to JSON-serializable form."""
    if obj is None:
        return None
    if isinstance(obj, (str, int, float, bool)):
        return obj
    if isinstance(obj, tuple):
        return [result_to_dict(item) for item in obj]
    if isinstance(obj, list):
        return [result_to_dict(item) for item in obj]
    if isinstance(obj, dict):
        return {k: result_to_dict(v) for k, v in obj.items()}
    if hasattr(obj, "__dataclass_fields__"):
        result = {}
        for key in obj.__dataclass_fields__:
            value = getattr(obj, key)
            result[key] = result_to_dict(value)
        return result
    return str(obj)


class AcumenStore:
    """SQLite-backed store for audiological diagnostic results."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        if db_path is None:
            db_path = os.path.join(os.getcwd(), ".acumen", "acumen.db")
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the SQLite database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS diagnostics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_root TEXT NOT NULL,
                    diagnostic_type TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    result_json TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_diagnostics_type
                ON diagnostics (diagnostic_type)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_diagnostics_project
                ON diagnostics (project_root)
            """)

    def save(
        self,
        project_root: str,
        diagnostic_type: str,
        result: Any,
    ) -> int:
        """Save a diagnostic result to the store."""
        result_dict = result_to_dict(result)
        result_json = json.dumps(result_dict, indent=2, default=str)
        timestamp = datetime.now(timezone.utc).isoformat()

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO diagnostics (project_root, diagnostic_type, timestamp, result_json)
                VALUES (?, ?, ?, ?)
                """,
                (project_root, diagnostic_type, timestamp, result_json),
            )
            return cursor.lastrowid  # type: ignore[return-value]

    def load_latest(
        self,
        project_root: str,
        diagnostic_type: str,
    ) -> Optional[dict]:
        """Load the most recent diagnostic result."""
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                """
                SELECT result_json FROM diagnostics
                WHERE project_root = ? AND diagnostic_type = ?
                ORDER BY timestamp DESC LIMIT 1
                """,
                (project_root, diagnostic_type),
            ).fetchone()
            if row:
                return json.loads(row[0])
            return None

    def load_history(
        self,
        project_root: str,
        diagnostic_type: str,
        limit: int = 10,
    ) -> list[dict]:
        """Load historical diagnostic results."""
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT result_json, timestamp FROM diagnostics
                WHERE project_root = ? AND diagnostic_type = ?
                ORDER BY timestamp DESC LIMIT ?
                """,
                (project_root, diagnostic_type, limit),
            ).fetchall()
            return [
                {"timestamp": row[1], "data": json.loads(row[0])}
                for row in rows
            ]

    def list_projects(self) -> list[str]:
        """List all projects with stored diagnostics."""
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT DISTINCT project_root FROM diagnostics"
            ).fetchall()
            return [row[0] for row in rows]


def save_result_json(
    result: Any,
    output_path: str,
) -> str:
    """Save a diagnostic result as a JSON file."""
    result_dict = result_to_dict(result)
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result_dict, f, indent=2, default=str)
    return output_path
