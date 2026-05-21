from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget

from s4mo.models import DuplicateGroup, ScanResult
from s4mo.ui.components import Card, Header, MetricCard, SectionTitle, make_button
from s4mo.utils import format_datetime, format_size


class DuplicatesPage(QWidget):
    disable_files_requested = Signal(list)
    open_folder_requested = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.groups: tuple[DuplicateGroup, ...] = tuple()
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)
        root.addWidget(Header("Дубликаты", "Повторяющиеся и похожие файлы, которые можно безопасно проверить и отключить."))

        metrics = QHBoxLayout()
        self.total_card = MetricCard("Групп дубликатов", "0", "Всего групп", "#9b51e0")
        self.exact_card = MetricCard("Точных дубликатов", "0", "По SHA-256", "#9b51e0")
        self.similar_card = MetricCard("Похожих файлов", "0", "По названию", "#2da44e")
        self.selected_card = MetricCard("Выбрано к действию", "0", "Файлов", "#f59f00")
        for card in (self.total_card, self.exact_card, self.similar_card, self.selected_card):
            metrics.addWidget(card)
        root.addLayout(metrics)

        content = QHBoxLayout()
        content.setSpacing(18)
        table_card = Card()
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(0, 0, 0, 0)
        self.tree = QTreeWidget()
        self.tree.setColumnCount(6)
        self.tree.setHeaderLabels(["Файл", "Размер", "Категория", "Путь", "Статус", "Изменён"])
        self.tree.setAlternatingRowColors(True)
        self.tree.itemChanged.connect(self._update_selected_count)
        table_layout.addWidget(self.tree)
        content.addWidget(table_card, 4)

        side = Card()
        side_layout = QVBoxLayout(side)
        side_layout.setContentsMargins(18, 18, 18, 18)
        side_layout.setSpacing(12)
        side_layout.addWidget(SectionTitle("Действия"))
        disable_button = make_button("Отключить выбранные", primary=True)
        disable_button.clicked.connect(self._emit_disable)
        open_button = make_button("Открыть папку")
        open_button.clicked.connect(self._emit_open_folder)
        side_layout.addWidget(disable_button)
        side_layout.addWidget(open_button)
        advice = QLabel(
            "Точные дубликаты обычно безопаснее отключать. Похожие названия требуют ручной проверки."
        )
        advice.setWordWrap(True)
        advice.setStyleSheet("color: #667085; background: transparent;")
        side_layout.addWidget(advice)
        side_layout.addStretch()
        content.addWidget(side, 1)
        root.addLayout(content, 1)

    def set_result(self, result: ScanResult) -> None:
        self.groups = result.duplicate_groups
        self.total_card.set_value(str(len(result.duplicate_groups)), "Всего групп")
        self.exact_card.set_value(str(len(result.exact_duplicate_groups)), "По SHA-256")
        self.similar_card.set_value(str(len(result.similar_duplicate_groups)), "По названию")
        self.tree.blockSignals(True)
        self.tree.clear()
        for group in result.duplicate_groups:
            group_label = "Точный дубликат" if group.duplicate_type == "exact" else "Возможная копия"
            parent = QTreeWidgetItem([group.group_id, format_size(group.size_bytes), "", group.reason, group_label, ""])
            parent.setFlags(parent.flags() | Qt.ItemIsAutoTristate | Qt.ItemIsUserCheckable)
            parent.setCheckState(0, Qt.Unchecked)
            self.tree.addTopLevelItem(parent)
            for index, file in enumerate(group.files):
                status = "Оригинал" if index == 0 else group_label
                item = QTreeWidgetItem(
                    [
                        file.file_name,
                        format_size(file.size_bytes),
                        file.category,
                        file.relative_path,
                        status,
                        format_datetime(file.modified_at),
                    ]
                )
                item.setData(0, Qt.UserRole, str(file.path))
                item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                item.setCheckState(0, Qt.Unchecked)
                parent.addChild(item)
            parent.setExpanded(True)
        self.tree.blockSignals(False)
        self.tree.resizeColumnToContents(0)
        self._update_selected_count()

    def selected_files(self) -> list[Path]:
        selected: list[Path] = []
        root_count = self.tree.topLevelItemCount()
        for root_index in range(root_count):
            parent = self.tree.topLevelItem(root_index)
            for child_index in range(parent.childCount()):
                child = parent.child(child_index)
                if child.checkState(0) == Qt.Checked:
                    selected.append(Path(child.data(0, Qt.UserRole)))
        return selected

    def _update_selected_count(self) -> None:
        files = self.selected_files()
        size = sum(path.stat().st_size for path in files if path.exists())
        self.selected_card.set_value(str(len(files)), format_size(size))

    def _emit_disable(self) -> None:
        self.disable_files_requested.emit([str(path) for path in self.selected_files()])

    def _emit_open_folder(self) -> None:
        files = self.selected_files()
        if files:
            self.open_folder_requested.emit(str(files[0].parent))
