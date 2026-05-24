from __future__ import annotations

import shutil
from pathlib import Path


LOCALTHUMBCACHE = "localthumbcache.package"
TEMPORARY_FILES = {
    "localthumbcache.package",
    "avatarcache.package",
    "lastException.txt",
    "lastUIException.txt",
    "lastCrash.txt",
}
TEMPORARY_DIRS = {"onlinethumbnailcache"}


def clean_cache(sims4_path: Path, clean_all_temporary: bool = False) -> list[Path]:
    sims4_path = sims4_path.expanduser().resolve()
    removed: list[Path] = []
    if not sims4_path.exists() or not sims4_path.is_dir():
        raise NotADirectoryError(sims4_path)

    file_names = TEMPORARY_FILES if clean_all_temporary else {LOCALTHUMBCACHE}
    for name in file_names:
        path = sims4_path / name
        if path.exists() and path.is_file():
            try:
                path.unlink()
            except FileNotFoundError:
                continue
            removed.append(path)

    if clean_all_temporary:
        for name in TEMPORARY_DIRS:
            path = sims4_path / name
            if path.exists() and path.is_dir():
                try:
                    shutil.rmtree(path)
                except FileNotFoundError:
                    continue
                removed.append(path)

    return removed
