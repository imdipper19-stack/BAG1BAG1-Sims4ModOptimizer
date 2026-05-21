from __future__ import annotations

from pathlib import Path

from s4mo.actions.disable_file import disable_file
from s4mo.actions.restore_file import restore_file
from s4mo.models import ActionRecord
from s4mo.scanner.mod_scanner import DISABLED_FOLDER_NAME


def disabled_path_for(mods_path: Path, original_path: Path) -> Path:
    mods_path = mods_path.resolve()
    original_path = original_path.resolve()
    return mods_path / DISABLED_FOLDER_NAME / original_path.relative_to(mods_path)


def set_active_subset(
    mods_path: Path,
    active_paths: set[Path],
    candidate_paths: set[Path],
) -> list[ActionRecord]:
    mods_path = mods_path.resolve()
    normalized_active = {path.resolve() for path in active_paths}
    normalized_candidates = {path.resolve() for path in candidate_paths}
    records: list[ActionRecord] = []

    for original_path in sorted(normalized_candidates, key=lambda item: str(item).lower()):
        should_be_active = original_path in normalized_active
        disabled_path = disabled_path_for(mods_path, original_path)

        if should_be_active:
            if not original_path.exists() and disabled_path.exists():
                records.append(restore_file(mods_path, disabled_path, original_path))
        else:
            if original_path.exists():
                records.append(disable_file(mods_path, original_path))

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
