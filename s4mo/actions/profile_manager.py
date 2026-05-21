from __future__ import annotations

from dataclasses import dataclass

from s4mo.models import ModFile


@dataclass(frozen=True)
class ProfilePlan:
    name: str
    active_categories: tuple[str, ...]
    active_files: tuple[ModFile, ...]
    files_to_disable: tuple[ModFile, ...]


def plan_profile(name: str, files: tuple[ModFile, ...], active_categories: tuple[str, ...]) -> ProfilePlan:
    active_set = set(active_categories)
    active_files = tuple(file for file in files if file.category in active_set)
    files_to_disable = tuple(file for file in files if file.category not in active_set and not file.is_disabled)
    return ProfilePlan(
        name=name,
        active_categories=active_categories,
        active_files=active_files,
        files_to_disable=files_to_disable,
    )
