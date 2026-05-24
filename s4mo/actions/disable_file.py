from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from s4mo.models import ActionRecord
from s4mo.scanner.mod_scanner import DISABLED_FOLDER_NAME
from s4mo.utils import is_relative_to, unique_destination


def disable_file(mods_path: Path, file_path: Path) -> ActionRecord:
    mods_path = mods_path.resolve()
    file_path = file_path.resolve()
    if not file_path.exists() or not file_path.is_file():
        raise FileNotFoundError(file_path)
    if not is_relative_to(file_path, mods_path):
        raise ValueError("File is outside the selected Mods folder.")

    disabled_root = mods_path / DISABLED_FOLDER_NAME
    if is_relative_to(file_path, disabled_root):
        raise ValueError("File is already inside the disabled quarantine folder.")

    relative_path = file_path.relative_to(mods_path)
    destination = unique_destination(disabled_root / relative_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.move(str(file_path), str(destination))
    except PermissionError as exc:
        raise PermissionError(
            f"Не удалось переместить файл — возможно, он используется другой программой или игрой.\n{file_path.name}"
        ) from exc
    if not destination.exists() or file_path.exists():
        raise OSError(f"File move verification failed: {file_path} -> {destination}")

    return ActionRecord(
        action_type="disable_file",
        original_path=file_path,
        new_path=destination,
        created_at=datetime.now(),
        rollback_available=True,
    )
