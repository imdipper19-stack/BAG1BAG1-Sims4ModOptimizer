from __future__ import annotations

import zipfile
from datetime import datetime
from pathlib import Path


def create_backup(mods_path: Path, backup_dir: Path | None = None, selected_files: list[Path] | None = None) -> Path:
    mods_path = mods_path.expanduser().resolve()
    if not mods_path.exists() or not mods_path.is_dir():
        raise NotADirectoryError(mods_path)

    if backup_dir is None:
        backup_dir = mods_path.parent / "S4MO_Backups"
    backup_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_path = backup_dir / f"Mods_backup_{timestamp}.zip"
    files = selected_files if selected_files is not None else [path for path in mods_path.rglob("*") if path.is_file()]

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for file_path in files:
            file_path = file_path.resolve()
            if file_path.exists() and file_path.is_file():
                archive.write(file_path, file_path.relative_to(mods_path))

    return archive_path
