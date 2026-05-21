from __future__ import annotations

from s4mo.models import ModFile


def top_heavy_files(files: tuple[ModFile, ...], limit: int = 50, extension_filter: str = "all") -> tuple[ModFile, ...]:
    filtered = files
    if extension_filter == "package":
        filtered = tuple(file for file in files if file.extension == ".package")
    elif extension_filter == "script":
        filtered = tuple(file for file in files if file.extension == ".ts4script")
    elif extension_filter == "archives":
        filtered = tuple(file for file in files if file.extension in {".zip", ".rar", ".7z"})
    elif extension_filter == "disabled":
        filtered = tuple(file for file in files if file.is_disabled)
    return tuple(sorted(filtered, key=lambda item: item.size_bytes, reverse=True)[:limit])
