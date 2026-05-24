from __future__ import annotations

import logging
import sqlite3
from datetime import datetime
from pathlib import Path

from s4mo.config import DATABASE_PATH
from s4mo.models import ActionRecord, DuplicateGroup, ModFile
from s4mo.utils import format_datetime


SCHEMA_VERSION = 2
LOGGER = logging.getLogger(__name__)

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

CREATE TABLE IF NOT EXISTS hash_cache (
    file_path TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    modified_at TEXT NOT NULL,
    hash_sha256 TEXT NOT NULL,
    PRIMARY KEY (file_path, size_bytes, modified_at)
);

CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER NOT NULL
);
"""


class ClosingConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


class Database:
    def __init__(self, path: Path = DATABASE_PATH) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, factory=ClosingConnection)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        return connection

    def init_schema(self) -> None:
        try:
            self._init_schema_once()
        except sqlite3.DatabaseError:
            recovered = self._quarantine_database_files()
            LOGGER.info("SQLite database was recreated after corruption; quarantined files: %s", recovered)
            self._init_schema_once()

    def _init_schema_once(self) -> None:
        with self.connect() as connection:
            connection.executescript(SCHEMA)
            row = connection.execute(
                "SELECT version FROM schema_version ORDER BY version DESC LIMIT 1"
            ).fetchone()
            current_version = row["version"] if row else 0
            if current_version < SCHEMA_VERSION:
                self._migrate(connection, current_version)

    def _quarantine_database_files(self) -> list[Path]:
        """Move a broken SQLite database aside so the app can start with a fresh DB."""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        recovered: list[Path] = []
        for source in (self.path, self.path.with_name(f"{self.path.name}-wal"), self.path.with_name(f"{self.path.name}-shm")):
            if not source.exists():
                continue
            target = self._unique_recovery_path(source, timestamp)
            source.replace(target)
            recovered.append(target)
        return recovered

    def _unique_recovery_path(self, source: Path, timestamp: str) -> Path:
        suffix = "".join(source.suffixes) or source.suffix
        stem = source.name.removesuffix(suffix) if suffix else source.name
        candidate = source.with_name(f"{stem}.corrupt-{timestamp}{suffix}")
        counter = 1
        while candidate.exists():
            candidate = source.with_name(f"{stem}.corrupt-{timestamp}-{counter}{suffix}")
            counter += 1
        return candidate

    def _migrate(self, connection: sqlite3.Connection, from_version: int) -> None:
        """Apply incremental migrations."""
        if from_version < 1:
            # Initial schema — already created by executescript
            pass
        if from_version < 2:
            # Add hash_cache table (already in SCHEMA via CREATE TABLE IF NOT EXISTS)
            pass
        # Update version record
        connection.execute("DELETE FROM schema_version")
        connection.execute("INSERT INTO schema_version (version) VALUES (?)", (SCHEMA_VERSION,))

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

    def delete_profile(self, profile_id: int) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM profile_items WHERE profile_id = ?", (profile_id,))
            connection.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))

    def profiles(self) -> list[sqlite3.Row]:
        with self.connect() as connection:
            return list(connection.execute("SELECT * FROM profiles ORDER BY created_at DESC").fetchall())

    # ------------------------------------------------------------------ #
    # Hash cache                                                           #
    # ------------------------------------------------------------------ #

    def all_hash_cache(self) -> dict[tuple[str, int, str], str]:
        """Return all cached hashes as a dict keyed by (file_path, size_bytes, modified_at)."""
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT file_path, size_bytes, modified_at, hash_sha256 FROM hash_cache"
            ).fetchall()
            return {
                (row["file_path"], row["size_bytes"], row["modified_at"]): row["hash_sha256"]
                for row in rows
            }

    def get_cached_hashes(
        self, candidates: list[tuple[str, int, str]]
    ) -> dict[tuple[str, int, str], str]:
        """Return cached hashes for (path, size, mtime) tuples that exist in cache."""
        if not candidates:
            return {}
        with self.connect() as connection:
            result = {}
            for file_path, size_bytes, modified_at in candidates:
                row = connection.execute(
                    "SELECT hash_sha256 FROM hash_cache "
                    "WHERE file_path = ? AND size_bytes = ? AND modified_at = ?",
                    (file_path, size_bytes, modified_at),
                ).fetchone()
                if row:
                    result[(file_path, size_bytes, modified_at)] = row["hash_sha256"]
            return result

    def update_hash_cache(self, entries: list[tuple[str, int, str, str]]) -> None:
        """Insert or replace hash cache entries: (file_path, size_bytes, modified_at, hash_sha256)."""
        if not entries:
            return
        with self.connect() as connection:
            connection.executemany(
                """INSERT OR REPLACE INTO hash_cache
                   (file_path, size_bytes, modified_at, hash_sha256)
                   VALUES (?, ?, ?, ?)""",
                entries,
            )

    def prune_hash_cache(self, known_paths: set[str]) -> None:
        """Remove cache entries for files that no longer exist in the mods folder."""
        with self.connect() as connection:
            if not known_paths:
                connection.execute("DELETE FROM hash_cache")
                return
            # Use a single DELETE with NOT IN for efficiency
            placeholders = ",".join("?" * len(known_paths))
            connection.execute(
                f"DELETE FROM hash_cache WHERE file_path NOT IN ({placeholders})",
                list(known_paths),
            )
