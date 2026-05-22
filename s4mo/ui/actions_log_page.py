from __future__ import annotations

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QHBoxLayout, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from s4mo.database import Database
from s4mo.ui.components import Card, Header, make_button


class ActionsLogPage(QWidget):
    restore_action_requested = Signal(int, str, str)

    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        self.rows: list[object] = []
        self._build()
        self.refresh()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)
        root.addWidget(Header("Журнал", "История безопасных действий и точечный откат отключённых файлов."))

        controls = QHBoxLayout()
        refresh_button = make_button("Обновить")
        refresh_button.clicked.connect(self.refresh)
        restore_button = make_button("Откатить выбранное", primary=True)
        restore_button.clicked.connect(self._restore_selected)
        controls.addWidget(refresh_button)
        controls.addWidget(restore_button)
        controls.addStretch()
        root.addLayout(controls)

        card = Card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Дата", "Действие", "Исходный путь", "Новый путь", "Откат", "ID"])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setColumnHidden(5, True)
        layout.addWidget(self.table)
        root.addWidget(card, 1)

    def refresh(self) -> None:
        self.rows = self.database.last_actions(limit=250)
        self.table.setRowCount(len(self.rows))
        for row_index, row in enumerate(self.rows):
            values = [
                row["created_at"],
                action_label(row["action_type"]),
                row["original_path"],
                row["new_path"],
                "доступен" if row["rollback_available"] else "нет",
                str(row["id"]),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row_index, column, item)
        self.table.resizeColumnsToContents()

    def _restore_selected(self) -> None:
        selected = self.table.selectedItems()
        if not selected:
            return
        row_index = selected[0].row()
        row = self.rows[row_index]
        if row["action_type"] != "disable_file" or not row["rollback_available"]:
            return
        self.restore_action_requested.emit(int(row["id"]), row["new_path"], row["original_path"])


def action_label(action_type: str) -> str:
    labels = {
        "disable_file": "Отключение",
        "restore_file": "Восстановление",
    }
    return labels.get(action_type, action_type)
