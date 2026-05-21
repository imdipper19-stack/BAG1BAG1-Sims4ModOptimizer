from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Qt, Signal, Slot
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from s4mo.actions.backup_manager import create_backup
from s4mo.actions.cache_cleaner import clean_cache
from s4mo.actions.disable_file import disable_file
from s4mo.actions.file_state import restore_all_disabled, set_active_subset
from s4mo.actions.restore_file import restore_file
from s4mo.config import AppConfig, load_config, save_config
from s4mo.database import Database
from s4mo.models import ModFile, ScanResult
from s4mo.scanner.mod_scanner import DISABLED_FOLDER_NAME, scan_mods_folder
from s4mo.ui.components import PlumbobLogo, make_button
from s4mo.ui.conflicts_page import ConflictsPage
from s4mo.ui.crash_helper_page import CrashHelperPage
from s4mo.ui.dashboard_page import DashboardPage
from s4mo.ui.duplicates_page import DuplicatesPage
from s4mo.ui.fifty_fifty_page import FiftyFiftyPage
from s4mo.ui.heavy_files_page import HeavyFilesPage
from s4mo.ui.profiles_page import ProfilesPage
from s4mo.ui.settings_page import SettingsPage
from s4mo.ui.styles import APP_STYLESHEET
from s4mo.utils import format_datetime, format_size


class ScanWorker(QObject):
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, mods_path: Path) -> None:
        super().__init__()
        self.mods_path = mods_path

    @Slot()
    def run(self) -> None:
        try:
            self.finished.emit(scan_mods_folder(self.mods_path, compute_hashes=True))
        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Sims 4 Mod Optimizer")
        self.setStyleSheet(APP_STYLESHEET)
        self.config = load_config()
        self.database = Database()
        self.current_result: ScanResult | None = None
        self.scan_thread: QThread | None = None
        self.scan_worker: ScanWorker | None = None
        self.nav_buttons: list[QPushButton] = []
        self._build()
        self._update_footer()

    def _build(self) -> None:
        root = QWidget()
        root.setObjectName("AppRoot")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        main = QHBoxLayout()
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)
        main.addWidget(self._build_sidebar())

        self.stack = QStackedWidget()
        self.dashboard = DashboardPage()
        self.heavy_files = HeavyFilesPage()
        self.duplicates = DuplicatesPage()
        self.conflicts = ConflictsPage()
        self.profiles = ProfilesPage(self.database)
        self.fifty = FiftyFiftyPage()
        self.crash = CrashHelperPage()
        self.settings = SettingsPage(self.config)

        self.pages = [
            self.dashboard,
            self.heavy_files,
            self.duplicates,
            self.conflicts,
            self.profiles,
            self.fifty,
            self.crash,
            self.settings,
        ]
        for page in self.pages:
            self.stack.addWidget(page)
        main.addWidget(self.stack, 1)
        outer.addLayout(main, 1)
        outer.addWidget(self._build_footer())

        self.dashboard.scan_requested.connect(self.start_scan)
        self.dashboard.duplicates_requested.connect(lambda: self.switch_page(2))
        self.dashboard.conflicts_requested.connect(lambda: self.switch_page(3))
        self.dashboard.backup_requested.connect(self.create_backup)
        self.dashboard.cache_requested.connect(self.clean_default_cache)
        self.dashboard.crash_helper_requested.connect(lambda: self.switch_page(6))
        self.dashboard.profiles_requested.connect(lambda: self.switch_page(4))
        self.dashboard.fifty_requested.connect(lambda: self.switch_page(5))
        self.dashboard.restore_requested.connect(self.restore_last_disabled)
        self.duplicates.disable_files_requested.connect(self.disable_files)
        self.duplicates.open_folder_requested.connect(self.open_folder)
        self.heavy_files.disable_files_requested.connect(self.disable_files)
        self.heavy_files.open_folder_requested.connect(self.open_folder)
        self.crash.open_folder_requested.connect(self.open_folder)
        self.crash.disable_suspicious_requested.connect(self.disable_files)
        self.crash.fifty_requested.connect(lambda: self.switch_page(5))
        self.crash.clean_cache_requested.connect(self.clean_default_cache)
        self.crash.backup_requested.connect(self.create_backup)
        self.crash.open_error_requested.connect(self.open_file)
        self.profiles.activate_categories_requested.connect(self.activate_profile_categories)
        self.profiles.restore_all_requested.connect(self.restore_all_mods)
        self.fifty.apply_split_requested.connect(self.apply_fifty_split)
        self.settings.config_saved.connect(self.on_config_saved)

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(290)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(28, 32, 28, 24)
        layout.setSpacing(16)
        layout.setAlignment(Qt.AlignTop)

        logo = PlumbobLogo()
        logo_wrap = QHBoxLayout()
        logo_wrap.addStretch()
        logo_wrap.addWidget(logo)
        logo_wrap.addStretch()
        layout.addLayout(logo_wrap)
        title = QLabel("Sims 4\nMod Optimizer")
        title.setObjectName("SidebarTitle")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        version = QLabel("v0.1.0")
        version.setObjectName("SidebarSubtitle")
        version.setAlignment(Qt.AlignCenter)
        layout.addWidget(version, alignment=Qt.AlignCenter)
        layout.addSpacing(18)

        items = [
            ("Обзор", 0),
            ("Моды", 1),
            ("Дубликаты", 2),
            ("Конфликты", 3),
            ("Профили", 4),
            ("50/50 поиск", 5),
            ("Помощник после вылета", 6),
            ("Настройки", 7),
        ]
        for label, index in items:
            button = QPushButton(label)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, page_index=index: self.switch_page(page_index))
            self.nav_buttons.append(button)
            layout.addWidget(button)

        layout.addStretch()
        promo = QWidget()
        promo.setObjectName("Card")
        promo_layout = QVBoxLayout(promo)
        promo_layout.setContentsMargins(16, 14, 16, 14)
        image_label = QLabel()
        asset_path = Path(__file__).resolve().parents[1] / "assets" / "sidebar_sims_group.png"
        if asset_path.exists():
            from PySide6.QtGui import QPixmap

            image_label.setPixmap(QPixmap(str(asset_path)).scaled(220, 92, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))
            image_label.setFixedHeight(92)
            image_label.setAlignment(Qt.AlignCenter)
            promo_layout.addWidget(image_label)
        promo_title = QLabel("Sims 4 Mod Optimizer")
        promo_title.setStyleSheet("font-weight: 800; background: transparent;")
        promo_hint = QLabel("Оптимизируйте свою игру.\nИграйте без проблем.")
        promo_hint.setStyleSheet("color: #667085; background: transparent;")
        author = QLabel('<a href="https://t.me/BAG1BAG1">Автор мода: @BAG1BAG1</a>')
        author.setOpenExternalLinks(False)
        author.linkActivated.connect(lambda url: QDesktopServices.openUrl(QUrl(url)))
        author.setStyleSheet("color: #1264f5; background: transparent; font-weight: 700;")
        promo_layout.addWidget(promo_title)
        promo_layout.addWidget(promo_hint)
        promo_layout.addWidget(author)
        layout.addWidget(promo)
        self.switch_page(0)
        return sidebar

    def _build_footer(self) -> QWidget:
        footer = QWidget()
        footer.setObjectName("Footer")
        footer.setFixedHeight(52)
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(24, 0, 24, 0)
        self.mods_footer = QLabel()
        self.scan_footer = QLabel()
        self.db_footer = QLabel()
        self.status_footer = QLabel("Актуально")
        layout.addWidget(self.mods_footer, 2)
        layout.addWidget(self.scan_footer, 2)
        layout.addWidget(self.db_footer, 2)
        layout.addStretch()
        layout.addWidget(self.status_footer)
        return footer

    def switch_page(self, index: int) -> None:
        if hasattr(self, "stack"):
            self.stack.setCurrentIndex(index)
        for button_index, button in enumerate(self.nav_buttons):
            active = button_index == index
            button.setChecked(active)
            button.setProperty("active", active)
            button.style().unpolish(button)
            button.style().polish(button)

    def start_scan(self) -> None:
        mods_path = self._ensure_mods_path()
        if mods_path is None:
            return
        self.status_footer.setText("Сканирование...")
        self.scan_thread = QThread()
        self.scan_worker = ScanWorker(mods_path)
        self.scan_worker.moveToThread(self.scan_thread)
        self.scan_thread.started.connect(self.scan_worker.run)
        self.scan_worker.finished.connect(self.on_scan_finished)
        self.scan_worker.failed.connect(self.on_scan_failed)
        self.scan_worker.finished.connect(self.scan_thread.quit)
        self.scan_worker.failed.connect(self.scan_thread.quit)
        self.scan_thread.finished.connect(self.scan_thread.deleteLater)
        self.scan_thread.start()

    def on_scan_finished(self, result: ScanResult) -> None:
        self.current_result = result
        self.database.replace_scan(result.files, result.duplicate_groups)
        self.dashboard.set_result(result)
        self.heavy_files.set_result(result)
        self.duplicates.set_result(result)
        self.conflicts.set_result(result)
        self.profiles.set_result(result)
        self.fifty.set_result(result)
        self.crash.set_context(result, self.config.sims4_dir)
        self.status_footer.setText("Актуально")
        self._update_footer()
        QMessageBox.information(
            self,
            "Сканирование завершено",
            f"Найдено файлов: {result.summary.total_files}\n"
            f"Размер: {format_size(result.summary.total_size_bytes)}\n"
            f"Групп дубликатов: {len(result.duplicate_groups)}",
        )

    def on_scan_failed(self, message: str) -> None:
        self.status_footer.setText("Ошибка")
        QMessageBox.critical(self, "Ошибка сканирования", message)

    def disable_files(self, files: list[str]) -> None:
        if not files:
            QMessageBox.information(self, "Нет выбора", "Выберите файлы для отключения.")
            return
        mods_path = self._ensure_mods_path()
        if mods_path is None:
            return
        answer = QMessageBox.question(
            self,
            "Отключить файлы",
            f"Переместить выбранные файлы в _Disabled_By_S4MO?\nФайлов: {len(files)}",
        )
        if answer != QMessageBox.Yes:
            return
        if self.config.create_backup_before_actions and len(files) > 1:
            try:
                create_backup(mods_path, selected_files=[Path(file_name) for file_name in files])
            except Exception as exc:
                backup_answer = QMessageBox.question(
                    self,
                    "Backup не создан",
                    f"Не удалось создать backup: {exc}\nПродолжить отключение без backup?",
                )
                if backup_answer != QMessageBox.Yes:
                    return
        moved = 0
        errors: list[str] = []
        for file_name in files:
            try:
                record = disable_file(mods_path, Path(file_name))
                self.database.log_action(record)
                moved += 1
            except Exception as exc:
                errors.append(f"{file_name}: {exc}")
        QMessageBox.information(self, "Готово", f"Отключено файлов: {moved}\nОшибок: {len(errors)}")
        self.start_scan()

    def restore_last_disabled(self) -> None:
        mods_path = self._ensure_mods_path()
        if mods_path is None:
            return
        rows = self.database.rollback_actions(limit=1)
        if not rows:
            QMessageBox.information(self, "Откат", "Нет действий, доступных для отката.")
            return
        row = rows[0]
        try:
            record = restore_file(mods_path, Path(row["new_path"]), Path(row["original_path"]))
            self.database.log_action(record)
            self.database.set_rollback_available(int(row["id"]), False)
        except Exception as exc:
            QMessageBox.critical(self, "Откат", str(exc))
            return
        QMessageBox.information(self, "Откат", "Файл возвращён обратно.")
        self.start_scan()

    def restore_all_mods(self) -> None:
        mods_path = self._ensure_mods_path()
        if mods_path is None:
            return
        answer = QMessageBox.question(self, "Восстановить все моды", "Вернуть все файлы из _Disabled_By_S4MO обратно?")
        if answer != QMessageBox.Yes:
            return
        try:
            records = restore_all_disabled(mods_path)
            for record in records:
                self.database.log_action(record)
        except Exception as exc:
            QMessageBox.critical(self, "Восстановление", str(exc))
            return
        QMessageBox.information(self, "Восстановление", f"Восстановлено файлов: {len(records)}")
        self.start_scan()

    def activate_profile_categories(self, categories: list[str]) -> None:
        if self.current_result is None:
            QMessageBox.information(self, "Профили", "Сначала просканируйте папку Mods.")
            return
        mods_path = self._ensure_mods_path()
        if mods_path is None:
            return
        active_categories = set(categories)
        active = {self._original_mod_path(file) for file in self.current_result.files if file.category in active_categories}
        candidates = {self._original_mod_path(file) for file in self.current_result.files}
        answer = QMessageBox.question(
            self,
            "Активировать профиль",
            f"Оставить активными категории: {', '.join(categories)}?\nОстальные файлы будут перемещены в _Disabled_By_S4MO.",
        )
        if answer != QMessageBox.Yes:
            return
        self._apply_active_subset(mods_path, active, candidates, "Профиль применён")

    def apply_fifty_split(self, active_paths: list[str], candidate_paths: list[str]) -> None:
        mods_path = self._ensure_mods_path()
        if mods_path is None:
            return
        answer = QMessageBox.question(
            self,
            "Применить 50/50 шаг",
            "Активная группа будет возвращена в Mods, остальные кандидаты будут отключены. Продолжить?",
        )
        if answer != QMessageBox.Yes:
            return
        self._apply_active_subset(
            mods_path,
            {Path(path) for path in active_paths},
            {Path(path) for path in candidate_paths},
            "Шаг 50/50 применён",
        )

    def _apply_active_subset(self, mods_path: Path, active: set[Path], candidates: set[Path], title: str) -> None:
        try:
            records = set_active_subset(mods_path, active, candidates)
            for record in records:
                self.database.log_action(record)
        except Exception as exc:
            QMessageBox.critical(self, title, str(exc))
            return
        QMessageBox.information(self, title, f"Перемещено файлов: {len(records)}")
        self.start_scan()

    def _original_mod_path(self, file: ModFile) -> Path:
        if self.current_result is None or not file.is_disabled:
            return file.path
        parts = Path(file.relative_path).parts
        if parts and parts[0].lower() == DISABLED_FOLDER_NAME.lower():
            return self.current_result.mods_path.joinpath(*parts[1:])
        return file.path

    def create_backup(self) -> None:
        mods_path = self._ensure_mods_path()
        if mods_path is None:
            return
        try:
            archive = create_backup(mods_path)
        except Exception as exc:
            QMessageBox.critical(self, "Backup", str(exc))
            return
        QMessageBox.information(self, "Backup создан", str(archive))

    def clean_default_cache(self) -> None:
        sims_path = self.config.sims4_dir
        if sims_path is None:
            QMessageBox.information(self, "Кэш", "Укажите путь к папке The Sims 4 в настройках.")
            return
        answer = QMessageBox.question(
            self,
            "Очистить кэш",
            "Удалить только localthumbcache.package?\nДля всех временных файлов используйте настройки позже.",
        )
        if answer != QMessageBox.Yes:
            return
        try:
            removed = clean_cache(sims_path, clean_all_temporary=False)
        except Exception as exc:
            QMessageBox.critical(self, "Кэш", str(exc))
            return
        QMessageBox.information(self, "Кэш", f"Удалено файлов: {len(removed)}")

    def open_folder(self, folder: str) -> None:
        path = Path(folder)
        if path.exists():
            os.startfile(path)

    def open_file(self, file_path: str) -> None:
        path = Path(file_path)
        if path.exists():
            os.startfile(path)

    def on_config_saved(self, config: AppConfig) -> None:
        self.config = config
        save_config(config)
        self.settings.set_config(config)
        self.crash.set_context(self.current_result, self.config.sims4_dir)
        self._update_footer()
        QMessageBox.information(self, "Настройки", "Настройки сохранены.")

    def _ensure_mods_path(self) -> Path | None:
        if self.config.mods_path and Path(self.config.mods_path).exists():
            return Path(self.config.mods_path)
        folder = QFileDialog.getExistingDirectory(
            self,
            "Выберите папку Mods",
            str(Path.home() / "Documents" / "Electronic Arts" / "The Sims 4" / "Mods"),
        )
        if not folder:
            return None
        self.config.mods_path = folder
        sims4_path = Path(folder).parent
        if not self.config.sims4_path and sims4_path.name.lower() == "the sims 4":
            self.config.sims4_path = str(sims4_path)
        save_config(self.config)
        self.settings.set_config(self.config)
        self._update_footer()
        return Path(folder)

    def _update_footer(self) -> None:
        mods_path = self.config.mods_path or "не выбрана"
        self.mods_footer.setText(f"Папка Mods: {mods_path}")
        if self.current_result is None:
            self.scan_footer.setText("Последняя проверка: ещё не было")
        else:
            self.scan_footer.setText(f"Последняя проверка: {format_datetime(self.current_result.scanned_at)}")
        self.db_footer.setText(f"База данных: {self.database.path}")
