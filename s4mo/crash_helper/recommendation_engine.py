from __future__ import annotations

from s4mo.crash_helper.crash_analyzer import CrashAnalysis


def build_recommendations(analysis: CrashAnalysis) -> tuple[str, ...]:
    lines = [
        f"Тип проблемы: {analysis.problem_type}",
        "Что проверить в первую очередь: " + ", ".join(analysis.attention_order),
    ]
    if analysis.extracted_names:
        lines.append("Упомянуто в логе: " + ", ".join(analysis.extracted_names[:5]))
        if not analysis.suspicious_mods:
            lines.append(
                "Файл ошибки назвал мод, но программа не нашла его в текущем скане. "
                "Запустите «Проверить Mods» и повторите разбор ошибки."
            )
    elif not analysis.suspicious_mods:
        lines.append(
            "Файл ошибки не содержит точное имя .package или .ts4script. "
            "Это нормально для lastException: игра часто показывает только тип сбоя. "
            "Начните с UI/script-модов, недавно добавленных файлов и 50/50 поиска."
        )
    lines.append(analysis.recommendation)
    lines.append("Программа показывает возможные проблемы и не гарантирует, что файл сломан.")
    return tuple(lines)
