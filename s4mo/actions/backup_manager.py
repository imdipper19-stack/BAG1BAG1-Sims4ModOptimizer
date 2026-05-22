from __future__ import annotations

import zipfile
from datetime import datetime
import json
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

    manifest = {
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mods_path": str(mods_path),
        "selected_only": selected_files is not None,
        "files": [],
    }

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for file_path in files:
            file_path = file_path.resolve()
            if file_path.exists() and file_path.is_file():
                relative_path = file_path.relative_to(mods_path).as_posix()
                archive.write(file_path, relative_path)
                manifest["files"].append(
                    {
                        "path": relative_path,
                        "size_bytes": file_path.stat().st_size,
                    }
                )
        archive.writestr(
            "S4MO_BACKUP_MANIFEST.json",
            json.dumps(manifest, ensure_ascii=False, indent=2),
        )

    return archive_path
