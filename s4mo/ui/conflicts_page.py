from __future__ import annotations

from collections import defaultdict

from PySide6.QtWidgets import QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from s4mo.models import ModFile, ScanResult
from s4mo.scanner.duplicate_finder import normalize_duplicate_name
from s4mo.ui.components import Card, Header


class ConflictsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)
        root.addWidget(Header("Конфликты", "Простой поиск потенциальных конфликтов по названиям и категориям."))
        hint = QLabel("Это предварительный анализ: для .package ресурсов Type/Group/Instance будет отдельный этап после MVP.")
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #667085;")
        root.addWidget(hint)
        card = Card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Тип", "Причина", "Файлы", "Риск"])
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)
        root.addWidget(card, 1)

    def set_result(self, result: ScanResult) -> None:
        conflicts = find_simple_conflicts(result.files)
        self.table.setRowCount(len(conflicts))
        for row, conflict in enumerate(conflicts):
            for column, value in enumerate(conflict):
                self.table.setItem(row, column, QTableWidgetItem(value))
        self.table.resizeColumnsToContents()


def find_simple_conflicts(files: tuple[ModFile, ...]) -> list[tuple[str, str, str, str]]:
    conflicts: list[tuple[str, str, str, str]] = []

    by_script_name: dict[str, list[ModFile]] = defaultdict(list)
    for file in files:
        if file.extension == ".ts4script":
            by_script_name[normalize_duplicate_name(file.file_name)].append(file)
    for name, bucket in by_script_name.items():
        if len(bucket) > 1:
            conflicts.append(
                (
                    "Script",
                    f"Похоже, установлены несколько версий {name}.",
                    "\n".join(file.relative_path for file in bucket[:5]),
                    "Высокий",
                )
            )

    for category in ("UI", "Overrides", "Gameplay"):
        bucket = [file for file in files if file.category == category and file.risk_level in {"medium", "high"}]
        if len(bucket) > 1:
            conflicts.append(
                (
                    category,
                    f"Несколько файлов категории {category} могут затрагивать одни игровые области.",
                    "\n".join(file.relative_path for file in bucket[:5]),
                    "Средний",
                )
            )

    return conflicts[:50]
