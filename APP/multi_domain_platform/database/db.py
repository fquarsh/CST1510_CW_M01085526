"""Database bootstrap for the Multi‑Domain Intelligence Platform.

Creates the SQLite schema and optionally seeds a small sample dataset.

Tables:
- users (username, password_hash, role)
- cyber_incidents (title, severity, status, date)
- datasets_metadata (name, source, category, size)
- it_tickets (title, priority, status, created_date)

Run standalone:
    python -m database.db
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Iterable

import csv

from services.auth_manager import PasswordHasher

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "platform.db"
DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def connect(db_path: str | os.PathLike[str] = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Connect to SQLite DB and enable foreign keys."""
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    """Create all tables if they do not exist."""
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS cyber_incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            severity TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            date TEXT
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS datasets_metadata (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            source TEXT,
            category TEXT,
            size INTEGER
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS it_tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            created_date TEXT
        );
        """
    )

    conn.commit()


def table_count(conn: sqlite3.Connection, table: str) -> int:
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    return int(cur.fetchone()[0])


def seed_sample_data(
    conn: sqlite3.Connection,
    *,
    users: Iterable[tuple[str, str, str]] = (),
    incidents: Iterable[tuple[str, str, str, str]] = (),
    datasets: Iterable[tuple[str, str, str, int]] = (),
    tickets: Iterable[tuple[str, str, str, str]] = (),
) -> None:
    """Seed sample rows (only inserts if the corresponding table is empty)."""
    cur = conn.cursor()

    if table_count(conn, "users") == 0 and users:
        cur.executemany(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            list(users),
        )

    if table_count(conn, "cyber_incidents") == 0 and incidents:
        cur.executemany(
            "INSERT INTO cyber_incidents (title, severity, status, date) VALUES (?, ?, ?, ?)",
            list(incidents),
        )

    if table_count(conn, "datasets_metadata") == 0 and datasets:
        cur.executemany(
            "INSERT INTO datasets_metadata (name, source, category, size) VALUES (?, ?, ?, ?)",
            list(datasets),
        )

    if table_count(conn, "it_tickets") == 0 and tickets:
        cur.executemany(
            "INSERT INTO it_tickets (title, priority, status, created_date) VALUES (?, ?, ?, ?)",
            list(tickets),
        )

    conn.commit()


def _detect_delimiter(line: str) -> str:
    for delim in (",", "\t", ":", ";", "|"):
        if delim in line:
            return delim
    return ","


def load_users_from_txt(path: Path) -> list[tuple[str, str, str]]:
    """Load users from a text file.

    Supported formats per line (blank lines and # comments ignored):
      - username,password,role
      - username:password:role
      - username password role

    Role defaults to 'user' when missing.
    Passwords are assumed to be **plain text** and will be hashed before insert.
    """

    users: list[tuple[str, str, str]] = []
    if not path.exists():
        return users

    hasher = PasswordHasher()
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            # Prefer explicit delimiter formats; fall back to whitespace split.
            delim = _detect_delimiter(line)
            parts = [p.strip() for p in line.split(delim) if p.strip()]
            if len(parts) < 2:
                parts = [p.strip() for p in line.split() if p.strip()]

            if len(parts) < 2:
                continue

            username = parts[0]
            password_plain = parts[1]
            role = parts[2] if len(parts) >= 3 else "user"

            users.append((username, hasher.hash_password(password_plain), role))

    return users


def _csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", errors="ignore", newline="") as f:
        reader = csv.DictReader(f)
        return [{k.strip(): (v.strip() if isinstance(v, str) else "") for k, v in row.items()} for row in reader]


def load_incidents_from_csv(path: Path) -> list[tuple[str, str, str, str]]:
    """Expected headers: title,severity,status,date (case-insensitive)."""
    rows = _csv_rows(path)
    out: list[tuple[str, str, str, str]] = []
    for r in rows:
        title = r.get("title") or r.get("Title") or ""
        if not title:
            continue
        severity = r.get("severity") or r.get("Severity") or "Medium"
        status = r.get("status") or r.get("Status") or "open"
        date = r.get("date") or r.get("Date") or ""
        out.append((title, severity, status, date))
    return out


def load_datasets_from_csv(path: Path) -> list[tuple[str, str, str, int]]:
    """Expected headers: name,source,category,size (size is integer)."""
    rows = _csv_rows(path)
    out: list[tuple[str, str, str, int]] = []
    for r in rows:
        name = r.get("name") or r.get("Name") or ""
        if not name:
            continue
        source = r.get("source") or r.get("Source") or ""
        category = r.get("category") or r.get("Category") or ""
        size_raw = r.get("size") or r.get("Size") or "0"
        try:
            size = int(str(size_raw).replace(",", ""))
        except Exception:
            size = 0
        out.append((name, source, category, size))
    return out


def load_tickets_from_csv(path: Path) -> list[tuple[str, str, str, str]]:
    """Expected headers: title,priority,status,created_date (case-insensitive)."""
    rows = _csv_rows(path)
    out: list[tuple[str, str, str, str]] = []
    for r in rows:
        title = r.get("title") or r.get("Title") or ""
        if not title:
            continue
        priority = r.get("priority") or r.get("Priority") or "Medium"
        status = r.get("status") or r.get("Status") or "open"
        created = r.get("created_date") or r.get("created") or r.get("Created") or r.get("Created Date") or ""
        out.append((title, priority, status, created))
    return out


def seed_from_files(conn: sqlite3.Connection, data_dir: Path = DEFAULT_DATA_DIR) -> None:
    """Seed DB from local files in ./data if the corresponding tables are empty.

    Files (all optional):
      - users.txt
      - cyber_incidents.csv
      - datasets.csv
      - it_tickets.csv
    """
    data_dir = Path(data_dir)
    if not data_dir.exists():
        return

    users_path = data_dir / "users.txt"
    incidents_path = data_dir / "cyber_incidents.csv"
    datasets_path = data_dir / "datasets.csv"
    tickets_path = data_dir / "it_tickets.csv"

    seed_sample_data(
        conn,
        users=load_users_from_txt(users_path),
        incidents=load_incidents_from_csv(incidents_path),
        datasets=load_datasets_from_csv(datasets_path),
        tickets=load_tickets_from_csv(tickets_path),
    )


def seed_from_data_dir(conn: sqlite3.Connection, data_dir: Path = DEFAULT_DATA_DIR) -> None:
    """Backward-compatible alias."""
    seed_from_files(conn, data_dir)


def init_db(db_path: str | os.PathLike[str] = DEFAULT_DB_PATH) -> Path:
    """Create schema and seed with demo data if empty."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = connect(db_path)
    try:
        create_tables(conn)

        # 1) Try seeding from local files first (users.txt / CSVs).
        seed_from_files(conn, DEFAULT_DATA_DIR)

        # 2) Fill any remaining empty tables with demo data.
        seed_sample_data(
            conn,
            incidents=[
                ("Suspicious login attempt", "High", "open", "2025-12-01"),
                ("Phishing email reported", "Medium", "open", "2025-12-05"),
                ("Endpoint malware detected", "Critical", "in progress", "2025-12-10"),
            ],
            datasets=[
                ("Customer churn sample", "CRM Export", "business", 12_345_678),
                ("Web traffic logs", "NGINX", "logs", 88_000_000),
                ("IoT sensor readings", "MQTT", "timeseries", 5_600_000),
            ],
            tickets=[
                ("Laptop not booting", "High", "open", "2025-12-11"),
                ("VPN access request", "Low", "open", "2025-12-12"),
                ("Email sync issue", "Medium", "resolved", "2025-12-13"),
            ],
        )
    finally:
        conn.close()

    return db_path


if __name__ == "__main__":
    path = init_db(DEFAULT_DB_PATH)
    print(f"Database ready at: {path}")
