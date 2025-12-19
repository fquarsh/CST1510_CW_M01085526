from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any, Iterable


class DatabaseManager:
    """Centralizes DB connections + query execution (Week 11 refactoring style)."""

    def __init__(self, db_path: str | os.PathLike[str]):
        self._db_path = str(db_path)
        self._conn: sqlite3.Connection | None = None

    def connect(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON;")
        return self._conn

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def execute(self, sql: str, params: Iterable[Any] = ()) -> None:
        conn = self.connect()
        conn.execute(sql, tuple(params))
        conn.commit()

    def fetch_one(self, sql: str, params: Iterable[Any] = ()) -> dict[str, Any] | None:
        conn = self.connect()
        cur = conn.execute(sql, tuple(params))
        row = cur.fetchone()
        return dict(row) if row is not None else None

    def fetch_all(self, sql: str, params: Iterable[Any] = ()) -> list[dict[str, Any]]:
        conn = self.connect()
        cur = conn.execute(sql, tuple(params))
        rows = cur.fetchall()
        return [dict(r) for r in rows]


def default_db_path() -> Path:
    return Path(__file__).resolve().parent.parent / "database" / "platform.db"
