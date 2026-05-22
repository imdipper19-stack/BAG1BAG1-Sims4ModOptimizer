from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QScrollArea, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from s4mo.crash_helper.crash_analyzer import analyze_crash
from s4mo.crash_helper.exception_reader import find_exception_files
from s4mo.crash_helper.recommendation_engine import build_recommendations
from s4mo.models import ScanResult
from s4mo.ui.components import ActionRow, Card, Header, SectionTitle, make_button
from s4mo.utils import format_datetime, format_size


class CrashHelperPage(QWidget):
    open_folder_requested = Signal(str)
    disable_suspicious_requested = Signal(list)
    fifty_requested = Signal()
    fifty_suspicious_requested = Signal(list)
    clean_cache_requested = Signal()
    backup_requested = Signal()
    open_error_requested = Signal(str)
    open_mods_requested = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.result: ScanResult | None = None
        self.sims4_path: Path | None = None
        self.suspicious_paths: list[str] = []
        self.exception_paths: list[str] = []
        self._build()

    def _build(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        content_widget = QWidget()
        root = QVBoxLayout(content_widget)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)
        root.addWidget(Header("Помощник после вылета", "Разбор последних ошибок и рекомендаций."))

        self.banner = Card()
        self.banner.setObjectName("WarningBanner")
        banner_layout = QVBoxLayout(self.banner)
        banner_layout.setContentsMargins(20, 16, 20, 16)
        self.banner_title = QLabel("Нажмите «Разобрать ошибки», чтобы проверить lastException/lastCrash.")
        self.banner_title.setStyleSheet("font-size: 17px; font-weight: 800; background: transparent;")
        self.banner_hint = QLabel("Путь Sims 4 можно указать в настройках.")
        self.banner_hint.setStyleSheet("color: #344054; background: transparent;")
        banner_layout.addWidget(self.banner_title)
        banner_layout.addWidget(self.banner_hint)
        root.addWidget(self.banner)

        content = QHBoxLayout()
        left = Card()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(20, 18, 20, 18)
        left_layout.addWidget(SectionTitle("Источники ошибки"))
        self.exceptions_table = QTableWidget(0, 4)
        self.exceptions_table.setHorizontalHeaderLabels(["Файл", "Размер", "Изменён", "Путь"])
        self.exceptions_table.setAlternatingRowColors(True)
        left_layout.addWidget(self.exceptions_table)
        content.addWidget(left, 2)

        right = Card()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(20, 18, 20, 18)
        right_layout.setSpacing(12)
        right_layout.addWidget(SectionTitle("Что сделать"))
        actions_scroll = QScrollArea()
        actions_scroll.setWidgetResizable(True)
        actions_scroll.setFrameShape(QScrollArea.NoFrame)
        actions_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        actions_content = QWidget()
        actions_layout = QVBoxLayout(actions_content)
        actions_layout.setContentsMargins(0, 0, 8, 0)
        actions_layout.setSpacing(8)
        analyze_button = make_button("Разобрать ошибки", primary=True)
        analyze_button.clicked.connect(self.analyze)
        actions_layout.addWidget(analyze_button)
        disable_row = ActionRow("Отключить подозрительные", "Переместить найденные моды в Disabled")
        disable_row.button.clicked.connect(lambda: self.disable_suspicious_requested.emit(self.suspicious_paths))
        fifty_row = ActionRow("50/50 по подозрительным", "Сузить найденную группу")
        fifty_row.button.clicked.connect(lambda: self.fifty_suspicious_requested.emit(self.suspicious_paths))
        cache_row = ActionRow("Очистить localthumbcache", "Удалить кэш миниатюр игры")
        cache_row.button.clicked.connect(self.clean_cache_requested.emit)
        backup_row = ActionRow("Сделать backup", "Создать резервную копию Mods")
        backup_row.button.clicked.connect(self.backup_requested.emit)
        open_row = ActionRow("Открыть файл ошибки", "Просмотреть детали crash-лога")
        open_row.button.clicked.connect(self._open_first_exception)
        mods_row = ActionRow("Открыть папку Mods", "Показать выбранную папку Mods")
        mods_row.button.clicked.connect(self.open_mods_requested.emit)
        for row in (disable_row, fifty_row, cache_row, backup_row, open_row, mods_row):
            actions_layout.addWidget(row)
        actions_layout.addStretch()
        actions_scroll.setWidget(actions_content)
        right_layout.addWidget(actions_scroll, 1)
        content.addWidget(right, 1)
        root.addLayout(content)

        table_card = Card()
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(20, 18, 20, 18)
        table_layout.addWidget(SectionTitle("Подозрительные моды"))
        self.mods_table = QTableWidget(0, 4)
        self.mods_table.setMinimumHeight(150)
        self.mods_table.setHorizontalHeaderLabels(["Мод", "Риск", "Категория", "Изменён"])
        self.mods_table.setAlternatingRowColors(True)
        table_layout.addWidget(self.mods_table)
        self.recommendation_label = QLabel("")
        self.recommendation_label.setWordWrap(True)
        self.recommendation_label.setStyleSheet("color: #344054; background: transparent;")
        table_layout.addWidget(self.recommendation_label)
        root.addWidget(table_card, 1)
        scroll.setWidget(content_widget)
        outer.addWidget(scroll)

    def set_context(self, result: ScanResult | None, sims4_path: Path | None) -> None:
        self.result = result
        self.sims4_path = sims4_path

    def analyze(self) -> None:
        if self.sims4_path is None:
            self.banner_title.setText("Путь к папке The Sims 4 не выбран.")
            self.banner_hint.setText("Укажите путь в настройках или выберите папку Mods.")
            return
        exceptions = find_exception_files(self.sims4_path)
        self.exception_paths = [str(exception.path) for exception in exceptions]
        self.exceptions_table.setRowCount(len(exceptions))
        for row, exception_file in enumerate(exceptions):
            values = [
                exception_file.file_name,
                format_size(exception_file.size_bytes),
                format_datetime(exception_file.modified_at),
                str(exception_file.path),
            ]
            for column, value in enumerate(values):
                self.exceptions_table.setItem(row, column, QTableWidgetItem(value))
        self.exceptions_table.resizeColumnsToContents()

        mods = self.result.files if self.result is not None else tuple()
        analysis = analyze_crash(exceptions, mods)
        self.suspicious_paths = [str(file.path) for file in analysis.suspicious_mods]
        if exceptions:
            self.banner_title.setText("Обнаружена ошибка после последнего запуска.")
            self.banner_hint.setText(analysis.problem_type)
        else:
            self.banner_title.setText("Файлы ошибок не найдены.")
            self.banner_hint.setText("Если игра вылетала, проверьте путь к папке The Sims 4.")

        self.mods_table.setRowCount(len(analysis.suspicious_mods))
        for row, file in enumerate(analysis.suspicious_mods):
            values = [file.file_name, file.risk_level, file.category, format_datetime(file.modified_at)]
            for column, value in enumerate(values):
                self.mods_table.setItem(row, column, QTableWidgetItem(value))
        self.mods_table.resizeColumnsToContents()
        self.recommendation_label.setText("\n".join(build_recommendations(analysis)))

    def _open_first_exception(self) -> None:
        if self.exception_paths:
            self.open_error_requested.emit(self.exception_paths[0])
