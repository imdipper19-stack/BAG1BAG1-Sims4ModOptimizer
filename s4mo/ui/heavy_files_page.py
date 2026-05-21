from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from s4mo.models import ModFile, ScanResult
from s4mo.scanner.size_analyzer import top_heavy_files
from s4mo.ui.components import Card, Header, make_button
from s4mo.utils import format_datetime, format_size


class HeavyFilesPage(QWidget):
    disable_files_requested = Signal(list)
    open_folder_requested = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.files: tuple[ModFile, ...] = tuple()
        self.visible_files: tuple[ModFile, ...] = tuple()
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)
        root.addWidget(Header("Моды", "Самые тяжёлые файлы, категории, риск и быстрые действия."))

        controls = QHBoxLayout()
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Все", "Package", "Script", "Archives", "Disabled"])
        self.filter_combo.currentIndexChanged.connect(self._refresh_table)
        controls.addWidget(self.filter_combo)
        controls.addStretch()
        disable_button = make_button("Отключить выбранные", primary=True)
        disable_button.clicked.connect(self._emit_disable)
        open_button = make_button("Открыть папку")
        open_button.clicked.connect(self._emit_open_folder)
        controls.addWidget(disable_button)
        controls.addWidget(open_button)
        root.addLayout(controls)

        card = Card()
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Файл", "Категория", "Размер", "Риск", "Путь", "Изменён"])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.ExtendedSelection)
        card_layout.addWidget(self.table)
        root.addWidget(card, 1)

    def set_result(self, result: ScanResult) -> None:
        self.files = result.files
        self._refresh_table()

    def _refresh_table(self) -> None:
        key = self.filter_combo.currentText().lower()
        mapping = {"все": "all", "package": "package", "script": "script", "archives": "archives", "disabled": "disabled"}
        self.visible_files = top_heavy_files(self.files, limit=100, extension_filter=mapping.get(key, "all"))
        self.table.setRowCount(len(self.visible_files))
        for row, file in enumerate(self.visible_files):
            values = [
                file.file_name,
                file.category,
                format_size(file.size_bytes),
                risk_label(file.risk_level),
                file.relative_path,
                format_datetime(file.modified_at),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setData(Qt.UserRole, str(file.path))
                self.table.setItem(row, column, item)
        self.table.resizeColumnsToContents()

    def selected_files(self) -> list[Path]:
        rows = {index.row() for index in self.table.selectedIndexes()}
        return [Path(self.table.item(row, 0).data(Qt.UserRole)) for row in sorted(rows)]

    def _emit_disable(self) -> None:
        self.disable_files_requested.emit([str(path) for path in self.selected_files()])

    def _emit_open_folder(self) -> None:
        files = self.selected_files()
        if files:
            self.open_folder_requested.emit(str(files[0].parent))


def risk_label(value: str) -> str:
    return {"low": "Низкий", "medium": "Средний", "high": "Высокий"}.get(value, value)
