from __future__ import annotations

from dataclasses import dataclass

from s4mo.crash_helper.exception_reader import ExceptionFile
from s4mo.models import ModFile
from s4mo.scanner.suspicious_detector import recently_changed


@dataclass(frozen=True)
class CrashAnalysis:
    problem_type: str
    attention_order: tuple[str, ...]
    suspicious_mods: tuple[ModFile, ...]
    recommendation: str


def analyze_crash(exception_files: tuple[ExceptionFile, ...], mods: tuple[ModFile, ...]) -> CrashAnalysis:
    text = _read_exception_text(exception_files)
    lowered = text.lower()

    problem_type = "Возможная ошибка script-мода или UI-мода."
    attention_order = ("UI-моды", "Script-моды", "Gameplay-моды", "Недавно добавленные моды")
    if "trait" in lowered or "career" in lowered:
        problem_type = "Возможная ошибка gameplay-мода, trait или career."
        attention_order = ("Traits", "Careers", "Gameplay-моды", "Script-моды")
    elif "cas" in lowered:
        problem_type = "Возможная проблема CAS/CC-файла."
        attention_order = ("Hair", "Clothes", "Makeup", "Skin", "Недавно добавленные моды")

    risky = [file for file in mods if file.risk_level == "high" or file.category in {"UI", "Script Mods", "Gameplay"}]
    recent = list(recently_changed(mods, limit=12))
    suspicious = tuple(dict.fromkeys(risky[:12] + recent[:8]))

    return CrashAnalysis(
        problem_type=problem_type,
        attention_order=attention_order,
        suspicious_mods=suspicious[:12],
        recommendation="Временно отключите подозрительные файлы и запустите игру снова. Начинайте с UI/script-модов.",
    )


def _read_exception_text(exception_files: tuple[ExceptionFile, ...], limit_per_file: int = 120_000) -> str:
    chunks: list[str] = []
    for exception_file in exception_files[:4]:
        try:
            chunks.append(exception_file.path.read_text(encoding="utf-8", errors="ignore")[:limit_per_file])
        except OSError:
            continue
    return "\n".join(chunks)
