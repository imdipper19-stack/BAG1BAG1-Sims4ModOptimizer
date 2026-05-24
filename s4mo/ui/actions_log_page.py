from __future__ import annotations

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from s4mo.database import Database
from s4mo.ui.components import Card, Header, configure_data_table, make_button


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

        search_row = QHBoxLayout()
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("Поиск по пути файла...")
        self._search_input.setMaximumWidth(400)
        self._search_input.textChanged.connect(self._apply_search)
        search_row.addWidget(self._search_input)
        search_row.addStretch()
        root.addLayout(search_row)

        card = Card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Дата", "Действие", "Исходный путь", "Новый путь", "Откат", "ID"])
        configure_data_table(self.table)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setColumnHidden(5, True)
        self.table.setSortingEnabled(True)
        layout.addWidget(self.table)
        root.addWidget(card, 1)

    def refresh(self) -> None:
        self.rows = self.database.last_actions(limit=250)
        self.table.setSortingEnabled(False)  # disable during fill to keep row↔data in sync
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
                # Store the DB row id in every cell so we can retrieve it after sorting
                item.setData(Qt.UserRole, int(row["id"]))
                self.table.setItem(row_index, column, item)
        self.table.setSortingEnabled(True)
        self._apply_search()

    def _apply_search(self) -> None:
        query = self._search_input.text().strip().lower()
        for row in range(self.table.rowCount()):
            # Search in original_path (col 2) and new_path (col 3)
            orig = self.table.item(row, 2)
            new = self.table.item(row, 3)
            text = ""
            if orig:
                text += orig.text().lower()
            if new:
                text += new.text().lower()
            match = query in text if query else True
            self.table.setRowHidden(row, not match)

    def _restore_selected(self) -> None:
        selected = self.table.selectedItems()
        if not selected:
            return
        # Retrieve the DB row id stored in UserRole (safe after sorting)
        action_id = selected[0].data(Qt.UserRole)
        if action_id is None:
            return
        # Look up the full row by id
        row = next((r for r in self.rows if int(r["id"]) == int(action_id)), None)
        if row is None:
            return
        if row["action_type"] != "disable_file" or not row["rollback_available"]:
            return
        self.restore_action_requested.emit(int(row["id"]), row["new_path"], row["original_path"])


def action_label(action_type: str) -> str:
    labels = {
        "disable_file": "Отключение",
        "restore_file": "Восстановление",
    }
    return labels.get(action_type, action_type)
