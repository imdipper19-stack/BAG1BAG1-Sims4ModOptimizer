from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Callable

from s4mo.models import ModFile, ScanResult, ScanSummary
from s4mo.scanner.category_detector import detect_category, detect_risk_level
from s4mo.scanner.duplicate_finder import find_duplicates


SUPPORTED_EXTENSIONS = {".package", ".ts4script", ".zip", ".rar", ".7z", ".txt", ".json", ".cfg", ".disabled"}
ARCHIVE_EXTENSIONS = {".zip", ".rar", ".7z"}
DISABLED_FOLDER_NAME = "_Disabled_By_S4MO"
ProgressCallback = Callable[[int, int, str], None]
CancelCallback = Callable[[], bool]


class ScanCancelled(RuntimeError):
    pass


def scan_mods_folder(
    mods_path: Path,
    compute_hashes: bool = True,
    progress_callback: ProgressCallback | None = None,
    cancel_callback: CancelCallback | None = None,
    hash_cache: dict[tuple[str, int, str], str] | None = None,
) -> ScanResult:
    mods_path = mods_path.expanduser().resolve()
    if not mods_path.exists():
        raise FileNotFoundError(f"Mods folder does not exist: {mods_path}")
    if not mods_path.is_dir():
        raise NotADirectoryError(f"Mods path is not a folder: {mods_path}")

    scanned_at = datetime.now()
    files: list[ModFile] = []
    category_sizes: dict[str, int] = defaultdict(int)
    subfolders = 0
    discovered: list[tuple[Path, str, object]] = []

    _emit_progress(progress_callback, 0, 0, "Индексация файлов...")
    for path in _iter_mods_tree(mods_path):
        _raise_if_cancelled(cancel_callback)
        try:
            if path.is_dir():
                subfolders += 1
                continue
            extension = path.suffix.lower()
            if extension not in SUPPORTED_EXTENSIONS:
                continue
            stat = path.stat()
            # Skip symlinks to avoid scanning files outside the Mods folder
            if path.is_symlink():
                continue
        except OSError:
            continue
        discovered.append((path, extension, stat))

    hash_candidates: set[Path] = set()
    if compute_hashes:
        size_buckets: dict[int, list[Path]] = defaultdict(list)
        for path, _extension, stat in discovered:
            size_buckets[stat.st_size].append(path)
        hash_candidates = {
            path
            for bucket in size_buckets.values()
            if len(bucket) > 1
            for path in bucket
        }

    total = max(len(discovered), 1)
    hash_total = max(len(hash_candidates), 1)
    hashed = 0
    new_hashes: dict[tuple[str, int, str], str] = {}
    for index, (path, extension, stat) in enumerate(discovered, start=1):
        _raise_if_cancelled(cancel_callback)
        relative_path = path.relative_to(mods_path).as_posix()
        category = detect_category(path, relative_path)
        risk_level = detect_risk_level(path, relative_path, category)
        is_disabled = DISABLED_FOLDER_NAME.lower() in {part.lower() for part in path.parts} or extension == ".disabled"
        suspicious_reason = _suspicious_reason(path, category, risk_level)
        file_hash = None
        if path in hash_candidates:
            cache_key = (
                str(path),
                stat.st_size,
                datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            )
            if hash_cache and cache_key in hash_cache:
                file_hash = hash_cache[cache_key]
            else:
                hashed += 1
                _emit_progress(progress_callback, hashed, hash_total, f"Хэширование: {path.name}")
                _raise_if_cancelled(cancel_callback)
                file_hash = sha256_file(path)
                if file_hash is not None:
                    new_hashes[cache_key] = file_hash

        mod_file = ModFile(
            path=path,
            relative_path=relative_path,
            file_name=path.name,
            extension=extension,
            size_bytes=stat.st_size,
            hash_sha256=file_hash,
            category=category,
            risk_level=risk_level,
            is_script=extension == ".ts4script",
            is_disabled=is_disabled,
            modified_at=datetime.fromtimestamp(stat.st_mtime),
            scanned_at=scanned_at,
            suspicious_reason=suspicious_reason,
        )
        files.append(mod_file)
        category_sizes[category] += stat.st_size
        if index % 250 == 0 or index == len(discovered):
            _emit_progress(progress_callback, index, total, f"Сканирование: {index}/{len(discovered)}")

    file_tuple = tuple(sorted(files, key=lambda item: item.relative_path.lower()))
    _emit_progress(progress_callback, total, total, "Поиск дубликатов...")
    _raise_if_cancelled(cancel_callback)
    duplicates = find_duplicates(file_tuple) if compute_hashes else tuple()
    summary = ScanSummary(
        total_files=len(file_tuple),
        total_size_bytes=sum(file.size_bytes for file in file_tuple),
        package_files=sum(1 for file in file_tuple if file.extension == ".package"),
        script_mods=sum(1 for file in file_tuple if file.extension == ".ts4script"),
        archives=sum(1 for file in file_tuple if file.extension in ARCHIVE_EXTENSIONS),
        disabled_files=sum(1 for file in file_tuple if file.is_disabled),
        subfolders=subfolders,
        suspicious_files=sum(1 for file in file_tuple if file.suspicious_reason),
        high_risk_files=sum(1 for file in file_tuple if file.risk_level == "high"),
    )

    return ScanResult(
        mods_path=mods_path,
        files=file_tuple,
        summary=summary,
        duplicate_groups=duplicates,
        category_sizes=dict(sorted(category_sizes.items(), key=lambda item: item[1], reverse=True)),
        scanned_at=scanned_at,
        new_hashes=new_hashes,
    )


def _emit_progress(callback: ProgressCallback | None, current: int, total: int, message: str) -> None:
    if callback is not None:
        callback(current, total, message)


def _raise_if_cancelled(callback: CancelCallback | None) -> None:
    if callback is not None and callback():
        raise ScanCancelled("Сканирование отменено пользователем.")


def _iter_mods_tree(root: Path):
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            children = sorted(current.iterdir(), key=lambda item: item.name.lower())
        except OSError:
            continue
        for child in children:
            yield child
            try:
                if child.is_dir() and not child.is_symlink():
                    stack.append(child)
            except OSError:
                continue


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str | None:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as file:
            for chunk in iter(lambda: file.read(chunk_size), b""):
                digest.update(chunk)
    except OSError:
        return None
    return digest.hexdigest()


def _suspicious_reason(path: Path, category: str, risk_level: str) -> str | None:
    extension = path.suffix.lower()
    if extension in ARCHIVE_EXTENSIONS:
        return "Архив в Mods: возможно, мод забыли распаковать."
    if risk_level == "high":
        return "Файл высокого риска после обновлений игры."
    return None
