from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


EXCEPTION_FILES = ("lastException.txt", "lastUIException.txt", "lastCrash.txt", "mc_lastexception.html")


@dataclass(frozen=True)
class ExceptionFile:
    path: Path
    file_name: str
    size_bytes: int
    modified_at: datetime


def find_exception_files(sims4_path: Path) -> tuple[ExceptionFile, ...]:
    sims4_path = sims4_path.expanduser().resolve()
    if not sims4_path.exists() or not sims4_path.is_dir():
        return tuple()

    found: list[ExceptionFile] = []
    for name in EXCEPTION_FILES:
        path = sims4_path / name
        try:
            if not path.exists() or not path.is_file():
                continue
            stat = path.stat()
        except OSError:
            continue
        found.append(
            ExceptionFile(
                path=path,
                file_name=path.name,
                size_bytes=stat.st_size,
                modified_at=datetime.fromtimestamp(stat.st_mtime),
            )
        )

    try:
        better_exception_paths = sims4_path.glob("**/Better Exceptions*")
        for path in better_exception_paths:
            try:
                if path.is_file():
                    stat = path.stat()
                    found.append(
                        ExceptionFile(
                            path=path,
                            file_name=path.name,
                            size_bytes=stat.st_size,
                            modified_at=datetime.fromtimestamp(stat.st_mtime),
                        )
                    )
            except OSError:
                continue
    except OSError:
        pass

    return tuple(sorted(found, key=lambda item: item.modified_at, reverse=True))
