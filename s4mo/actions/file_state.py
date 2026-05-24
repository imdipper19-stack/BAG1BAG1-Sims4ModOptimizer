from __future__ import annotations

from pathlib import Path

from s4mo.actions.disable_file import disable_file
from s4mo.actions.restore_file import restore_file
from s4mo.models import ActionRecord
from s4mo.scanner.mod_scanner import DISABLED_FOLDER_NAME
from s4mo.utils import is_relative_to


def disabled_path_for(mods_path: Path, original_path: Path) -> Path:
    mods_path = mods_path.resolve()
    original_path = original_path.resolve()
    if not is_relative_to(original_path, mods_path):
        raise ValueError("File is outside the selected Mods folder.")
    return mods_path / DISABLED_FOLDER_NAME / original_path.relative_to(mods_path)


def set_active_subset(
    mods_path: Path,
    active_paths: set[Path],
    candidate_paths: set[Path],
) -> list[ActionRecord]:
    mods_path = mods_path.resolve()
    disabled_root = mods_path / DISABLED_FOLDER_NAME

    # Normalize all paths; candidate_paths may contain either original or
    # already-disabled paths — we always work with the *original* location.
    def _to_original(path: Path) -> Path:
        path = path.resolve()
        if is_relative_to(path, disabled_root):
            return mods_path / path.relative_to(disabled_root)
        return path

    normalized_active = {_to_original(path) for path in active_paths}
    normalized_candidates = {_to_original(path) for path in candidate_paths}

    for path in normalized_active | normalized_candidates:
        if not is_relative_to(path, mods_path):
            raise ValueError(f"File is outside the selected Mods folder: {path}")

    records: list[ActionRecord] = []

    for original_path in sorted(normalized_candidates, key=lambda item: str(item).lower()):
        should_be_active = original_path in normalized_active
        disabled_path = disabled_path_for(mods_path, original_path)

        if should_be_active:
            # Restore if currently disabled
            if not original_path.exists() and disabled_path.exists():
                records.append(restore_file(mods_path, disabled_path, original_path))
        else:
            # Disable if currently active
            if original_path.exists():
                records.append(disable_file(mods_path, original_path))
            # If already disabled — nothing to do

    return records


def restore_all_disabled(mods_path: Path) -> list[ActionRecord]:
    mods_path = mods_path.resolve()
    disabled_root = mods_path / DISABLED_FOLDER_NAME
    if not disabled_root.exists():
        return []

    records: list[ActionRecord] = []
    for disabled_path in sorted(disabled_root.rglob("*"), key=lambda item: str(item).lower()):
        if disabled_path.is_file():
            relative_path = disabled_path.relative_to(disabled_root)
            records.append(restore_file(mods_path, disabled_path, mods_path / relative_path))
    return records
