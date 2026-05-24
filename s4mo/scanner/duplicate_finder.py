from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

from s4mo.models import DuplicateGroup, ModFile


COPY_PATTERNS = (
    r"\s*\(\d+\)$",
    r"[\s_-]+copy$",
    r"[\s_-]+копия$",
    r"[\s_-]+duplicate$",
    r"[\s_-]+old$",
    r"[\s_-]+new$",
    r"[\s_-]+backup$",
    r"[\s_-]+bak$",
    r"[\s_-]+fixed$",
    r"[\s_-]+updated$",
    r"[\s_-]+v\d+(\.\d+)*$",
)


def find_duplicates(files: tuple[ModFile, ...]) -> tuple[DuplicateGroup, ...]:
    return find_exact_duplicates(files) + find_similar_name_duplicates(files)


def find_exact_duplicates(files: tuple[ModFile, ...]) -> tuple[DuplicateGroup, ...]:
    buckets: dict[tuple[int, str], list[ModFile]] = defaultdict(list)
    for file in files:
        if file.hash_sha256:
            buckets[(file.size_bytes, file.hash_sha256)].append(file)

    groups: list[DuplicateGroup] = []
    for index, ((_, file_hash), bucket) in enumerate(sorted(buckets.items()), start=1):
        if len(bucket) < 2:
            continue
        groups.append(
            DuplicateGroup(
                group_id=f"exact-{index:04d}-{file_hash[:10]}",
                duplicate_type="exact",
                files=tuple(sorted(bucket, key=lambda item: item.relative_path.lower())),
                reason="Файлы имеют одинаковый SHA-256 хэш.",
            )
        )
    return tuple(groups)


def normalize_duplicate_name(file_name: str) -> str:
    name = file_name.lower()
    for suffix in (".disabled", ".package", ".ts4script", ".zip", ".rar", ".7z", ".txt", ".json", ".cfg"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    name = Path(name).stem
    name = re.sub(r"[\s_.-]+", " ", name).strip()

    previous = None
    while previous != name:
        previous = name
        for pattern in COPY_PATTERNS:
            name = re.sub(pattern, "", name).strip()
    return re.sub(r"\s+", " ", name)


COMMON_SKIP_NAMES = frozenset({"hair", "skin", "body", "face", "eyes", "lips", "nose", "ears", "head"})


def find_similar_name_duplicates(files: tuple[ModFile, ...]) -> tuple[DuplicateGroup, ...]:
    buckets: dict[tuple[str, str], list[ModFile]] = defaultdict(list)
    for file in files:
        normalized = normalize_duplicate_name(file.file_name)
        if len(normalized) >= 6 and normalized not in COMMON_SKIP_NAMES:  # increased from 4 to reduce false positives
            buckets[(file.category, normalized)].append(file)

    groups: list[DuplicateGroup] = []
    for index, ((category, name), bucket) in enumerate(sorted(buckets.items()), start=1):
        unique_names = {file.file_name.lower() for file in bucket}
        if len(bucket) < 2 or len(unique_names) < 2:
            continue
        groups.append(
            DuplicateGroup(
                group_id=f"similar-{index:04d}",
                duplicate_type="similar_name",
                files=tuple(sorted(bucket, key=lambda item: item.relative_path.lower())),
                reason=f"Похожие названия в категории {category}: {name}. Проверьте перед отключением.",
            )
        )
    return tuple(groups)
