from __future__ import annotations

from datetime import datetime

from s4mo.models import ModFile


def suspicious_after_update(files: tuple[ModFile, ...], update_date: datetime | None = None) -> tuple[ModFile, ...]:
    candidates = [file for file in files if file.risk_level == "high" or file.suspicious_reason]
    if update_date is not None:
        candidates = [file for file in candidates if file.modified_at >= update_date]
    return tuple(sorted(candidates, key=lambda item: item.modified_at, reverse=True))


def recently_changed(files: tuple[ModFile, ...], limit: int = 20) -> tuple[ModFile, ...]:
    return tuple(sorted(files, key=lambda item: item.modified_at, reverse=True)[:limit])
