from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget, QProgressBar

from s4mo.models import ScanResult
from s4mo.ui.components import ActionRow, Card, Header, MetricCard, SectionTitle, clear_layout, make_button
from s4mo.utils import format_size


class DashboardPage(QWidget):
    scan_requested = Signal()
    duplicates_requested = Signal()
    conflicts_requested = Signal()
    backup_requested = Signal()
    cache_requested = Signal()
    crash_helper_requested = Signal()
    profiles_requested = Signal()
    fifty_requested = Signal()
    restore_requested = Signal()
    disable_heavy_requested = Signal()
    report_requested = Signal()
    cancel_scan_requested = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.metric_cards: dict[str, MetricCard] = {}
        self.category_layout = QVBoxLayout()
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        top = QHBoxLayout()
        top.addWidget(Header("Добро пожаловать!", "Держите свою папку Mods в идеальном состоянии."))
        top.addStretch()
        self._scan_button = make_button("Проверить Mods", primary=True)
        self._scan_button.clicked.connect(self.scan_requested.emit)
        self._cancel_button = make_button("Остановить")
        self._cancel_button.clicked.connect(self.cancel_scan_requested.emit)
        self._cancel_button.setVisible(False)
        top.addWidget(self._scan_button)
        top.addWidget(self._cancel_button)
        root.addLayout(top)

        # Scan progress bar (hidden by default)
        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 100)
        self._progress_bar.setValue(0)
        self._progress_bar.setTextVisible(True)
        self._progress_bar.setFormat("Сканирование... %p%")
        self._progress_bar.setFixedHeight(22)
        self._progress_bar.setVisible(False)
        root.addWidget(self._progress_bar)

        metrics = QGridLayout()
        metrics.setSpacing(10)
        specs = [
            ("mods",       "Найдено модов:",          "0",   "Всего файлов в папке",      "#1264f5", "folder"),
            ("size",       "Вес папки:",               "0 B", "Общий размер",              "#2da44e", "drive"),
            ("duplicates", "Дубликаты:",               "0",   "Групп дубликатов",          "#f59f00", "duplicate"),
            ("conflicts",  "Конфликты:",               "0",   "Возможных конфликтов",      "#ef4444", "warning"),
            ("scripts",    "Script mods:",             "0",   "Файлов скриптов",           "#9b51e0", "code"),
            ("suspicious", "Подозрительные:",          "0",   "Требуют проверки",          "#ef4444", "warning"),
        ]
        for index, (key, label, value, hint, accent, icon) in enumerate(specs):
            card = MetricCard(label, value, hint, accent, icon)
            self.metric_cards[key] = card
            metrics.addWidget(card, index // 3, index % 3)
        root.addLayout(metrics)

        self.warning_banner = Card()
        self.warning_banner.setObjectName("WarningBanner")
        banner_layout = QHBoxLayout(self.warning_banner)
        banner_layout.setContentsMargins(16, 12, 16, 12)
        self.status_label = QLabel("Статус: выберите папку Mods и запустите проверку.")
        self.status_label.setObjectName("WarningTitle")
        self.status_hint = QLabel("Программа не удаляет моды автоматически и показывает только возможные проблемы.")
        self.status_hint.setObjectName("WarningText")
        banner_text = QVBoxLayout()
        banner_text.addWidget(self.status_label)
        banner_text.addWidget(self.status_hint)
        banner_layout.addLayout(banner_text)
        banner_layout.addStretch()
        root.addWidget(self.warning_banner)

        lower = QHBoxLayout()
        lower.setSpacing(12)
        categories_card = Card()
        categories_layout = QVBoxLayout(categories_card)
        categories_layout.setContentsMargins(14, 12, 14, 12)
        categories_layout.setSpacing(10)
        categories_layout.addWidget(SectionTitle("Самые тяжёлые категории"))
        categories_layout.addLayout(self.category_layout)
        lower.addWidget(categories_card, 3)

        actions_card = Card()
        actions_layout = QVBoxLayout(actions_card)
        actions_layout.setContentsMargins(14, 12, 14, 12)
        actions_layout.setSpacing(8)
        actions_layout.addWidget(SectionTitle("Быстрые действия"))
        actions_scroll = QScrollArea()
        actions_scroll.setWidgetResizable(True)
        actions_scroll.setFrameShape(QScrollArea.NoFrame)
        actions_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        actions_content = QWidget()
        actions_content_layout = QVBoxLayout(actions_content)
        actions_content_layout.setContentsMargins(0, 0, 8, 0)
        actions_content_layout.setSpacing(8)
        actions = [
            ("Проверить Mods", "Полная проверка папки Mods", self.scan_requested, "folder"),
            ("Найти дубликаты", "Показать точные и похожие копии", self.duplicates_requested, "duplicates"),
            ("Найти конфликты", "Найти простые конфликтные признаки", self.conflicts_requested, "conflicts"),
            ("Создать профиль", "Собрать набор категорий", self.profiles_requested, "profiles"),
            ("Запустить 50/50 поиск", "Пошагово найти проблемный мод", self.fifty_requested, "fifty"),
            ("Отключить тяжёлые CC", "Переместить крупные low-risk package", self.disable_heavy_requested, "warning"),
            ("Сделать backup", "Создать резервную копию Mods", self.backup_requested, "backup"),
            ("Очистить кэш", "Удалить кэш после изменений", self.cache_requested, "cache"),
            ("Вернуть последнее", "Откатить последнее отключение", self.restore_requested, "restore"),
            ("Сохранить отчёт", "Экспортировать базовый отчёт", self.report_requested, "report"),
            ("Помощник после вылета", "Разобрать lastException/lastCrash", self.crash_helper_requested, "crash"),
        ]
        for title, subtitle, signal, icon in actions:
            row = ActionRow(title, subtitle, icon=icon)
            row.button.clicked.connect(signal.emit)
            actions_content_layout.addWidget(row)
        actions_content_layout.addStretch()
        actions_scroll.setWidget(actions_content)
        actions_layout.addWidget(actions_scroll)
        lower.addWidget(actions_card, 2)
        root.addLayout(lower, 1)

        self._show_empty_categories()

    def set_scanning(self, scanning: bool) -> None:
        """Show/hide scan progress UI."""
        self._scan_button.setEnabled(not scanning)
        self._cancel_button.setVisible(scanning)
        self._progress_bar.setVisible(scanning)
        if scanning:
            self._progress_bar.setValue(0)
            self._progress_bar.setFormat("Сканирование...")
        else:
            self._progress_bar.setVisible(False)

    def update_progress(self, current: int, total: int, message: str) -> None:
        """Update the progress bar during scanning."""
        if total > 0:
            self._progress_bar.setValue(int(current / total * 100))
        self._progress_bar.setFormat(f"{message} ({current}/{total})" if total > 0 else message)

    def set_result(self, result: ScanResult, conflict_count: int = 0, suspicious_after_update: int = 0) -> None:
        summary = result.summary
        self.metric_cards["mods"].set_value(f"{summary.total_files:,}".replace(",", " "), "Всего файлов в папке")
        self.metric_cards["size"].set_value(format_size(summary.total_size_bytes), "Общий размер")
        self.metric_cards["duplicates"].set_value(str(len(result.duplicate_groups)), "Групп дубликатов")
        self.metric_cards["conflicts"].set_value(str(conflict_count), "Возможных конфликтов")
        self.metric_cards["scripts"].set_value(str(summary.script_mods), "Файлов скриптов")
        self.metric_cards["suspicious"].set_value(
            str(summary.suspicious_files),
            f"Высокий риск: {summary.high_risk_files}" if suspicious_after_update == 0
            else f"После обновления: {suspicious_after_update}",
        )

        if summary.high_risk_files or summary.suspicious_files:
            self.status_label.setText("Статус: есть файлы, которые стоит проверить.")
            self.status_hint.setText(
                f"Высокий риск: {summary.high_risk_files}. Архивы, UI/script и неизвестные файлы показаны как подозрительные."
            )
        else:
            self.status_label.setText("Статус: критичных признаков не найдено.")
            self.status_hint.setText("Можно перейти к дубликатам или тяжёлым файлам для ручной оптимизации.")

        clear_layout(self.category_layout)
        total = max(summary.total_size_bytes, 1)
        for category, size in list(result.category_sizes.items())[:6]:
            self.category_layout.addWidget(CategoryBar(category, size, size / total))
        if not result.category_sizes:
            self._show_empty_categories()

    def _show_empty_categories(self) -> None:
        clear_layout(self.category_layout)
        label = QLabel("После сканирования здесь появятся самые тяжёлые категории.")
        label.setObjectName("MutedText")
        self.category_layout.addWidget(label)


class CategoryBar(QWidget):
    def __init__(self, category: str, size: int, ratio: float) -> None:
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        name = QLabel(category)
        name.setMinimumWidth(120)
        name.setObjectName("StrongText")
        progress = QProgressBar()
        progress.setRange(0, 1000)
        progress.setValue(int(ratio * 1000))
        progress.setTextVisible(False)
        size_label = QLabel(format_size(size))
        size_label.setMinimumWidth(80)
        size_label.setObjectName("BodyText")
        percent = QLabel(f"{ratio * 100:.1f}%")
        percent.setMinimumWidth(55)
        percent.setObjectName("MutedText")
        layout.addWidget(name)
        layout.addWidget(progress, 1)
        layout.addWidget(size_label)
        layout.addWidget(percent)
