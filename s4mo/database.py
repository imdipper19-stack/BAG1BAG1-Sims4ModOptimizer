from __future__ import annotations

import sqlite3
from pathlib import Path

from s4mo.config import DATABASE_PATH
from s4mo.models import ActionRecord, DuplicateGroup, ModFile
from s4mo.utils import format_datetime


SCHEMA = """
CREATE TABLE IF NOT EXISTS mods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path TEXT NOT NULL UNIQUE,
    file_name TEXT NOT NULL,
    extension TEXT,
    size_bytes INTEGER,
    hash_sha256 TEXT,
    category TEXT,
    risk_level TEXT,
    is_script INTEGER,
    is_disabled INTEGER,
    modified_at TEXT,
    scanned_at TEXT
);

CREATE TABLE IF NOT EXISTS duplicates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id TEXT,
    file_id INTEGER,
    duplicate_type TEXT,
    FOREIGN KEY(file_id) REFERENCES mods(id)
);

CREATE TABLE IF NOT EXISTS actions_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action_type TEXT,
    original_path TEXT,
    new_path TEXT,
    created_at TEXT,
    rollback_available INTEGER
);

CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS profile_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER,
    file_path TEXT,
    should_be_active INTEGER,
    FOREIGN KEY(profile_id) REFERENCES profiles(id)
);
"""


class Database:
    def __init__(self, path: Path = DATABASE_PATH) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def init_schema(self) -> None:
        with self.connect() as connection:
            connection.executescript(SCHEMA)

    def replace_scan(self, files: tuple[ModFile, ...], duplicates: tuple[DuplicateGroup, ...]) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM duplicates")
            connection.execute("DELETE FROM mods")
            connection.executemany(
                """
                INSERT INTO mods (
                    file_path, file_name, extension, size_bytes, hash_sha256, category,
                    risk_level, is_script, is_disabled, modified_at, scanned_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        file.relative_path,
                        file.file_name,
                        file.extension,
                        file.size_bytes,
                        file.hash_sha256,
                        file.category,
                        file.risk_level,
                        int(file.is_script),
                        int(file.is_disabled),
                        format_datetime(file.modified_at),
                        format_datetime(file.scanned_at),
                    )
                    for file in files
                ],
            )
            rows = connection.execute("SELECT id, file_path FROM mods").fetchall()
            file_ids = {row["file_path"]: row["id"] for row in rows}
            duplicate_rows = []
            for group in duplicates:
                for file in group.files:
                    file_id = file_ids.get(file.relative_path)
                    if file_id is not None:
                        duplicate_rows.append((group.group_id, file_id, group.duplicate_type))
            connection.executemany(
                "INSERT INTO duplicates (group_id, file_id, duplicate_type) VALUES (?, ?, ?)",
                duplicate_rows,
            )

    def log_action(self, record: ActionRecord) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO actions_log (
                    action_type, original_path, new_path, created_at, rollback_available
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    record.action_type,
                    str(record.original_path),
                    str(record.new_path),
                    format_datetime(record.created_at),
                    int(record.rollback_available),
                ),
            )

    def last_actions(self, limit: int = 50) -> list[sqlite3.Row]:
        with self.connect() as connection:
            return list(
                connection.execute(
                    "SELECT * FROM actions_log ORDER BY id DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            )

    def rollback_actions(self, limit: int = 25) -> list[sqlite3.Row]:
        with self.connect() as connection:
            return list(
                connection.execute(
                    """
                    SELECT * FROM actions_log
                    WHERE action_type = 'disable_file' AND rollback_available = 1
                    ORDER BY id DESC
                    LIMIT ?
                    """,
                    (limit,),
                ).fetchall()
            )

    def set_rollback_available(self, action_id: int, available: bool) -> None:
        with self.connect() as connection:
            connection.execute(
                "UPDATE actions_log SET rollback_available = ? WHERE id = ?",
                (int(available), action_id),
            )

    def create_profile(self, name: str) -> int:
        from datetime import datetime

        with self.connect() as connection:
            cursor = connection.execute(
                "INSERT INTO profiles (name, created_at) VALUES (?, ?)",
                (name, format_datetime(datetime.now())),
            )
            return int(cursor.lastrowid)

    def replace_profile_items(self, profile_id: int, items: list[tuple[str, bool]]) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM profile_items WHERE profile_id = ?", (profile_id,))
            connection.executemany(
                "INSERT INTO profile_items (profile_id, file_path, should_be_active) VALUES (?, ?, ?)",
                [(profile_id, file_path, int(active)) for file_path, active in items],
            )

    def profile_items(self, profile_id: int) -> list[sqlite3.Row]:
        with self.connect() as connection:
            return list(
                connection.execute(
                    "SELECT * FROM profile_items WHERE profile_id = ? ORDER BY file_path",
                    (profile_id,),
                ).fetchall()
            )

    def profiles(self) -> list[sqlite3.Row]:
        with self.connect() as connection:
            return list(connection.execute("SELECT * FROM profiles ORDER BY created_at DESC").fetchall())
