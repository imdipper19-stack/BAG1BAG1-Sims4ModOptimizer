from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from s4mo.models import ActionRecord
from s4mo.scanner.mod_scanner import DISABLED_FOLDER_NAME
from s4mo.utils import is_relative_to, unique_destination


def restore_file(mods_path: Path, disabled_path: Path, original_path: Path | None = None) -> ActionRecord:
    mods_path = mods_path.resolve()
    disabled_path = disabled_path.resolve()
    disabled_root = mods_path / DISABLED_FOLDER_NAME

    if not disabled_path.exists() or not disabled_path.is_file():
        raise FileNotFoundError(disabled_path)
    if not is_relative_to(disabled_path, disabled_root):
        raise ValueError("File is not inside the disabled quarantine folder.")

    if original_path is None:
        relative_path = disabled_path.relative_to(disabled_root)
        original_path = mods_path / relative_path
    else:
        original_path = original_path.resolve()
        if not is_relative_to(original_path, mods_path):
            raise ValueError("Restore destination is outside the selected Mods folder.")

    destination = unique_destination(original_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(disabled_path), str(destination))

    return ActionRecord(
        action_type="restore_file",
        original_path=disabled_path,
        new_path=destination,
        created_at=datetime.now(),
        rollback_available=False,
    )
