from __future__ import annotations

from s4mo.crash_helper.crash_analyzer import CrashAnalysis


def build_recommendations(analysis: CrashAnalysis) -> tuple[str, ...]:
    return (
        f"Тип проблемы: {analysis.problem_type}",
        "Что проверить в первую очередь: " + ", ".join(analysis.attention_order),
        analysis.recommendation,
        "Программа показывает возможные проблемы и не гарантирует, что файл сломан.",
    )
