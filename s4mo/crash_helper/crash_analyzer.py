from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from s4mo.crash_helper.exception_reader import ExceptionFile
from s4mo.models import ModFile
from s4mo.scanner.suspicious_detector import recently_changed


@dataclass(frozen=True)
class CrashAnalysis:
    problem_type: str
    attention_order: tuple[str, ...]
    suspicious_mods: tuple[ModFile, ...]
    recommendation: str
    extracted_names: tuple[str, ...]  # file names extracted from stack trace


# Patterns to extract mod file references from exception text
_MOD_FILE_PATTERNS = (
    re.compile(r'["\']([^"\']*\.ts4script)["\']', re.IGNORECASE),
    re.compile(r'["\']([^"\']*\.package)["\']', re.IGNORECASE),
    re.compile(r'File\s+"([^"]+\.(?:ts4script|package))"', re.IGNORECASE),
    re.compile(r'(?:Mods|mods)[/\\]([^\s"\'<>|:*?]+\.(?:ts4script|package))', re.IGNORECASE),
)

_PROBLEM_PATTERNS = (
    (re.compile(r'AttributeError|NoneType|has no attribute', re.IGNORECASE),
     "Ошибка атрибута — script-мод обращается к несуществующему объекту игры."),
    (re.compile(r'ImportError|ModuleNotFoundError|No module named', re.IGNORECASE),
     "Ошибка импорта — script-мод не может загрузить зависимость."),
    (re.compile(r'TypeError|unexpected.*argument|takes.*positional', re.IGNORECASE),
     "Ошибка типа — script-мод несовместим с текущей версией игры."),
    (re.compile(r'KeyError|IndexError|list index out of range', re.IGNORECASE),
     "Ошибка данных — script-мод обращается к несуществующим данным."),
    (re.compile(r'trait|career|aspiration', re.IGNORECASE),
     "Возможная ошибка gameplay-мода, trait или career."),
    (re.compile(r'\bcas\b|create.a.sim', re.IGNORECASE),
     "Возможная проблема CAS/CC-файла."),
    (re.compile(r'ui|interface|panel|column', re.IGNORECASE),
     "Возможная ошибка UI-мода."),
)


def _extract_mod_names_from_text(text: str) -> list[str]:
    """Extract mod file names referenced in exception text."""
    names: list[str] = []
    for pattern in _MOD_FILE_PATTERNS:
        for match in pattern.finditer(text):
            raw = match.group(1)
            # Take just the filename, not the full path
            name = Path(raw).name.lower()
            if name and name not in names:
                names.append(name)
    return names


def _match_mods_by_name(extracted_names: list[str], mods: tuple[ModFile, ...]) -> list[ModFile]:
    """Find installed mods whose filenames match extracted names from the exception."""
    matched: list[ModFile] = []
    for name in extracted_names:
        name_lower = name.lower()
        for mod in mods:
            if mod.file_name.lower() == name_lower and not mod.is_disabled:
                matched.append(mod)
                break
    return matched


def analyze_crash(exception_files: tuple[ExceptionFile, ...], mods: tuple[ModFile, ...]) -> CrashAnalysis:
    text = _read_exception_text(exception_files)
    lowered = text.lower()

    # Determine problem type from exception patterns
    problem_type = "Возможная ошибка script-мода или UI-мода."
    attention_order = ("UI-моды", "Script-моды", "Gameplay-моды", "Недавно добавленные моды")

    for pattern, description in _PROBLEM_PATTERNS:
        if pattern.search(text):
            problem_type = description
            break

    # Adjust attention order based on problem type
    if "trait" in lowered or "career" in lowered or "aspiration" in lowered:
        attention_order = ("Traits", "Careers", "Gameplay-моды", "Script-моды")
    elif "cas" in lowered or "create-a-sim" in lowered:
        attention_order = ("Hair", "Clothes", "Makeup", "Skin", "Недавно добавленные моды")
    elif "ui" in lowered or "interface" in lowered:
        attention_order = ("UI-моды", "Script-моды", "Gameplay-моды")

    # Extract mod names from stack trace
    extracted_names = _extract_mod_names_from_text(text)

    # Cross-reference with installed mods — these go first
    directly_matched = _match_mods_by_name(extracted_names, mods)

    # Fallback: high-risk mods + recently changed
    risky = [
        file for file in mods
        if (file.risk_level == "high" or file.category in {"UI", "Script Mods", "Gameplay"})
        and not file.is_disabled
        and file not in directly_matched
    ]
    recent = [
        file for file in recently_changed(mods, limit=12)
        if not file.is_disabled and file not in directly_matched
    ]

    # Combine: directly matched first, then risky, then recent
    combined = directly_matched + risky[:8] + recent[:6]
    suspicious = tuple(dict.fromkeys(combined))[:15]

    # Build recommendation
    if directly_matched:
        names_str = ", ".join(m.file_name for m in directly_matched[:3])
        recommendation = (
            f"В файле ошибки упомянуты: {names_str}. "
            "Отключите эти файлы и запустите игру снова."
        )
    else:
        recommendation = (
            "Временно отключите подозрительные файлы и запустите игру снова. "
            "Начинайте с UI/script-модов."
        )

    return CrashAnalysis(
        problem_type=problem_type,
        attention_order=attention_order,
        suspicious_mods=suspicious,
        recommendation=recommendation,
        extracted_names=tuple(extracted_names),
    )


def _read_exception_text(exception_files: tuple[ExceptionFile, ...], limit_per_file: int = 120_000) -> str:
    chunks: list[str] = []
    for exception_file in exception_files[:4]:
        try:
            chunks.append(exception_file.path.read_text(encoding="utf-8", errors="ignore")[:limit_per_file])
        except OSError:
            continue
    return "\n".join(chunks)
