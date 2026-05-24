from __future__ import annotations

import zipfile
import shutil as _shutil
from datetime import datetime
import json
from pathlib import Path

from s4mo.utils import is_relative_to, unique_destination


def _check_disk_space(backup_dir: Path, files: list[Path]) -> None:
    """Raise OSError if there is not enough free space for the backup."""
    total_size = sum(f.stat().st_size for f in files if f.exists())
    # Need at least the uncompressed size (zip compression helps but we can't guarantee ratio)
    free = _shutil.disk_usage(backup_dir).free
    if free < total_size:
        needed_mb = total_size / 1024 / 1024
        free_mb = free / 1024 / 1024
        raise OSError(
            f"Недостаточно места на диске для backup.\n"
            f"Нужно: {needed_mb:.0f} MB, доступно: {free_mb:.0f} MB"
        )


def create_backup(mods_path: Path, backup_dir: Path | None = None, selected_files: list[Path] | None = None) -> Path:
    mods_path = mods_path.expanduser().resolve()
    if not mods_path.exists() or not mods_path.is_dir():
        raise NotADirectoryError(mods_path)

    if backup_dir is None:
        backup_dir = mods_path.parent / "S4MO_Backups"
    backup_dir = backup_dir.expanduser().resolve()
    if is_relative_to(backup_dir, mods_path):
        raise ValueError("Backup folder must be outside the selected Mods folder.")
    backup_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_path = unique_destination(backup_dir / f"Mods_backup_{timestamp}.zip")
    temp_archive_path = archive_path.with_name(f"{archive_path.name}.tmp")
    files = _resolve_backup_files(mods_path, selected_files)

    _check_disk_space(backup_dir, files)

    manifest = {
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mods_path": str(mods_path),
        "selected_only": selected_files is not None,
        "files": [],
    }

    try:
        with zipfile.ZipFile(temp_archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for file_path in files:
                relative_path = file_path.relative_to(mods_path).as_posix()
                stat = file_path.stat()
                archive.write(file_path, relative_path)
                manifest["files"].append(
                    {
                        "path": relative_path,
                        "size_bytes": stat.st_size,
                    }
                )
            archive.writestr(
                "S4MO_BACKUP_MANIFEST.json",
                json.dumps(manifest, ensure_ascii=False, indent=2),
            )
        temp_archive_path.replace(archive_path)
        # Verify the archive is readable after creation
        try:
            with zipfile.ZipFile(archive_path, "r") as verify:
                bad = verify.testzip()
                if bad is not None:
                    archive_path.unlink(missing_ok=True)
                    raise OSError(f"Backup archive is corrupted at: {bad}")
        except zipfile.BadZipFile as exc:
            archive_path.unlink(missing_ok=True)
            raise OSError(f"Backup archive failed integrity check: {exc}") from exc
    except Exception:
        temp_archive_path.unlink(missing_ok=True)
        raise

    return archive_path


def _resolve_backup_files(mods_path: Path, selected_files: list[Path] | None) -> list[Path]:
    if selected_files is None:
        return [path.resolve() for path in mods_path.rglob("*") if path.is_file()]

    resolved_files: list[Path] = []
    for file_path in selected_files:
        resolved = file_path.expanduser().resolve()
        if not is_relative_to(resolved, mods_path):
            raise ValueError(f"Backup file is outside the selected Mods folder: {file_path}")
        if not resolved.exists() or not resolved.is_file():
            raise FileNotFoundError(resolved)
        resolved_files.append(resolved)
    return resolved_files
