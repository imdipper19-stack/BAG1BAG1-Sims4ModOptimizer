from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from s4mo.models import ModFile, ScanResult
from s4mo.scanner.duplicate_finder import normalize_duplicate_name
from s4mo.ui.components import Card, Header, configure_data_table, make_button


class ConflictsPage(QWidget):
    disable_files_requested = Signal(list)
    open_folder_requested = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.conflicts: list[tuple[str, str, str, str, tuple[str, ...]]] = []
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)
        root.addWidget(Header("Конфликты", "Простой поиск потенциальных конфликтов по названиям и категориям."))
        hint = QLabel("Это предварительный анализ: для .package ресурсов Type/Group/Instance будет отдельный этап после MVP.")
        hint.setWordWrap(True)
        hint.setObjectName("MutedText")
        root.addWidget(hint)
        controls = QHBoxLayout()
        disable_button = make_button("Отключить выбранные", primary=True)
        disable_button.clicked.connect(self._emit_disable)
        open_button = make_button("Открыть папку")
        open_button.clicked.connect(self._emit_open_folder)
        controls.addWidget(disable_button)
        controls.addWidget(open_button)
        controls.addStretch()
        root.addLayout(controls)
        card = Card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Тип", "Причина", "Файлы", "Риск"])
        configure_data_table(self.table)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.ExtendedSelection)
        self.table.setSortingEnabled(True)
        layout.addWidget(self.table)
        root.addWidget(card, 1)

    def set_result(self, result: ScanResult) -> None:
        self.conflicts = find_simple_conflicts(result.files)
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(self.conflicts))
        for row, conflict in enumerate(self.conflicts):
            display_values = conflict[:4]
            for column, value in enumerate(display_values):
                item = QTableWidgetItem(value)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                if column == 0:
                    item.setData(Qt.UserRole, list(conflict[4]))
                self.table.setItem(row, column, item)
        self.table.setSortingEnabled(True)

    def _selected_paths(self) -> list[Path]:
        rows = {index.row() for index in self.table.selectedIndexes()}
        paths: list[Path] = []
        for row in rows:
            item = self.table.item(row, 0)
            if item is None:
                continue
            paths.extend(Path(path) for path in item.data(Qt.UserRole) or [])
        return paths

    def _emit_disable(self) -> None:
        self.disable_files_requested.emit([str(path) for path in self._selected_paths()])

    def _emit_open_folder(self) -> None:
        paths = self._selected_paths()
        if paths:
            self.open_folder_requested.emit(str(paths[0].parent))


def find_simple_conflicts(files: tuple[ModFile, ...]) -> list[tuple[str, str, str, str, tuple[str, ...]]]:
    # Only consider active (non-disabled) files for conflict detection
    active_files = tuple(file for file in files if not file.is_disabled)
    conflicts: list[tuple[str, str, str, str, tuple[str, ...]]] = []

    by_script_name: dict[str, list[ModFile]] = defaultdict(list)
    for file in active_files:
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
                    tuple(str(file.path) for file in bucket),
                )
            )

    for category in ("UI", "Overrides", "Gameplay"):
        bucket = [file for file in active_files if file.category == category and file.risk_level in {"medium", "high"}]
        if len(bucket) > 1:
            conflicts.append(
                (
                    category,
                    f"Несколько файлов категории {category} могут затрагивать одни игровые области.",
                    "\n".join(file.relative_path for file in bucket[:5]),
                    "Средний",
                    tuple(str(file.path) for file in bucket),
                )
            )

    return conflicts[:50]
