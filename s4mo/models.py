from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class ModFile:
    path: Path
    relative_path: str
    file_name: str
    extension: str
    size_bytes: int
    hash_sha256: str | None
    category: str
    risk_level: str
    is_script: bool
    is_disabled: bool
    modified_at: datetime
    scanned_at: datetime
    suspicious_reason: str | None = None


@dataclass(frozen=True)
class DuplicateGroup:
    group_id: str
    duplicate_type: str
    files: tuple[ModFile, ...]
    reason: str

    @property
    def size_bytes(self) -> int:
        return sum(file.size_bytes for file in self.files)


@dataclass(frozen=True)
class ScanSummary:
    total_files: int = 0
    total_size_bytes: int = 0
    package_files: int = 0
    script_mods: int = 0
    archives: int = 0
    disabled_files: int = 0
    subfolders: int = 0
    suspicious_files: int = 0
    high_risk_files: int = 0


@dataclass(frozen=True)
class ScanResult:
    mods_path: Path
    files: tuple[ModFile, ...]
    summary: ScanSummary
    duplicate_groups: tuple[DuplicateGroup, ...] = field(default_factory=tuple)
    category_sizes: dict[str, int] = field(default_factory=dict)
    scanned_at: datetime = field(default_factory=datetime.now)
    new_hashes: dict[tuple[str, int, str], str] = field(default_factory=dict)

    @property
    def exact_duplicate_groups(self) -> tuple[DuplicateGroup, ...]:
        return tuple(group for group in self.duplicate_groups if group.duplicate_type == "exact")

    @property
    def similar_duplicate_groups(self) -> tuple[DuplicateGroup, ...]:
        return tuple(group for group in self.duplicate_groups if group.duplicate_type == "similar_name")


@dataclass(frozen=True)
class ActionRecord:
    action_type: str
    original_path: Path
    new_path: Path
    created_at: datetime
    rollback_available: bool = True
