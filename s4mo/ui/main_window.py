from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Qt, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices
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
from s4mo.actions.report_manager import save_basic_report
from s4mo.actions.restore_file import restore_file
from s4mo.config import AppConfig, load_config, save_config
from s4mo.database import Database
from s4mo.logging_setup import LOG_DIR
from s4mo.models import ModFile, ScanResult
from s4mo.scanner.mod_scanner import DISABLED_FOLDER_NAME, ScanCancelled, scan_mods_folder
from s4mo.ui.components import MacTitleBar, PlumbobLogo, make_button
from s4mo.ui.actions_log_page import ActionsLogPage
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
    progress = Signal(int, int, str)

    def __init__(self, mods_path: Path) -> None:
        super().__init__()
        self.mods_path = mods_path
        self.cancel_requested = False

    def cancel(self) -> None:
        self.cancel_requested = True

    @Slot()
    def run(self) -> None:
        try:
            self.finished.emit(
                scan_mods_folder(
                    self.mods_path,
                    compute_hashes=True,
                    progress_callback=lambda current, total, message: self.progress.emit(current, total, message),
                    cancel_callback=lambda: self.cancel_requested,
                )
            )
        except ScanCancelled as exc:
            self.failed.emit(str(exc))
        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Sims 4 Mod Optimizer")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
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

        self.title_bar = MacTitleBar("Sims 4 Mod Optimizer")
        self.title_bar.close_button.clicked.connect(self.close)
        self.title_bar.minimize_button.clicked.connect(self.showMinimized)
        self.title_bar.maximize_button.clicked.connect(self._toggle_maximized)
        outer.addWidget(self.title_bar)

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
        self.actions_log = ActionsLogPage(self.database)
        self.settings = SettingsPage(self.config)

        self.pages = [
            self.dashboard,
            self.heavy_files,
            self.duplicates,
            self.conflicts,
            self.profiles,
            self.fifty,
            self.crash,
            self.actions_log,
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
        self.dashboard.disable_heavy_requested.connect(self.disable_heavy_cc)
        self.dashboard.report_requested.connect(self.save_report)
        self.dashboard.cancel_scan_requested.connect(self.cancel_scan)
        self.duplicates.disable_files_requested.connect(self.disable_files)
        self.duplicates.open_folder_requested.connect(self.open_folder)
        self.heavy_files.disable_files_requested.connect(self.disable_files)
        self.heavy_files.open_folder_requested.connect(self.open_folder)
        self.conflicts.disable_files_requested.connect(self.disable_files)
        self.conflicts.open_folder_requested.connect(self.open_folder)
        self.crash.open_folder_requested.connect(self.open_folder)
        self.crash.disable_suspicious_requested.connect(self.disable_files)
        self.crash.fifty_requested.connect(lambda: self.switch_page(5))
        self.crash.fifty_suspicious_requested.connect(self.start_fifty_for_suspicious)
        self.crash.clean_cache_requested.connect(self.clean_default_cache)
        self.crash.backup_requested.connect(self.create_backup)
        self.crash.open_error_requested.connect(self.open_file)
        self.crash.open_mods_requested.connect(self.open_mods_folder)
        self.profiles.activate_categories_requested.connect(self.activate_profile_categories)
        self.profiles.activate_saved_profile_requested.connect(self.activate_saved_profile)
        self.profiles.restore_all_requested.connect(self.restore_all_mods)
        self.fifty.apply_split_requested.connect(self.apply_fifty_split)
        self.actions_log.restore_action_requested.connect(self.restore_logged_action)
        self.settings.config_saved.connect(self.on_config_saved)
        self.settings.open_logs_requested.connect(lambda: self.open_folder(str(LOG_DIR)))

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(190)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(14, 16, 14, 12)
        layout.setSpacing(8)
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
        layout.addSpacing(10)

        items = [
            ("Обзор", 0),
            ("Моды", 1),
            ("Дубликаты", 2),
            ("Конфликты", 3),
            ("Профили", 4),
            ("50/50 поиск", 5),
            ("Краш-помощник", 6),
            ("Журнал", 7),
            ("Настройки", 8),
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
        promo_layout.setContentsMargins(12, 12, 12, 12)
        promo_layout.setSpacing(9)
        image_label = QLabel()
        image_label.setObjectName("PromoImage")
        asset_path = Path(__file__).resolve().parents[1] / "assets" / "sidebar_sims_group.png"
        if asset_path.exists():
            from PySide6.QtGui import QPixmap

            image_label.setPixmap(QPixmap(str(asset_path)).scaled(154, 54, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            image_label.setFixedSize(154, 62)
            image_label.setAlignment(Qt.AlignCenter)
            promo_layout.addWidget(image_label)
        promo_title = QLabel("Sims 4 Mod Optimizer")
        promo_title.setWordWrap(True)
        promo_title.setStyleSheet("font-weight: 800; background: transparent; font-size: 12px;")
        promo_hint = QLabel("Оптимизируйте свою игру.\nИграйте без проблем.")
        promo_hint.setWordWrap(True)
        promo_hint.setStyleSheet("color: #667085; background: transparent; font-size: 12px;")
        author = QLabel('<a href="https://t.me/BAG1BAG1">Автор мода:<br>@BAG1BAG1</a>')
        author.setOpenExternalLinks(False)
        author.linkActivated.connect(lambda url: QDesktopServices.openUrl(QUrl(url)))
        author.setStyleSheet("color: #1264f5; background: transparent; font-weight: 700; font-size: 12px;")
        promo_layout.addWidget(promo_title)
        promo_layout.addWidget(promo_hint)
        promo_layout.addWidget(author)
        layout.addWidget(promo)
        self.switch_page(0)
        return sidebar

    def _toggle_maximized(self) -> None:
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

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
        self.scan_worker.progress.connect(self.on_scan_progress)
        self.scan_worker.finished.connect(self.scan_thread.quit)
        self.scan_worker.failed.connect(self.scan_thread.quit)
        self.scan_thread.finished.connect(self.scan_thread.deleteLater)
        self.scan_thread.start()

    def cancel_scan(self) -> None:
        if self.scan_worker is not None:
            self.scan_worker.cancel()
            self.status_footer.setText("Остановка сканирования...")

    def on_scan_progress(self, current: int, total: int, message: str) -> None:
        if total > 0:
            self.status_footer.setText(f"{message} ({current}/{total})")
        else:
            self.status_footer.setText(message)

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
        self.actions_log.refresh()
        self.start_scan()

    def disable_heavy_cc(self) -> None:
        if self.current_result is None:
            QMessageBox.information(self, "Тяжёлые CC", "Сначала просканируйте папку Mods.")
            return
        candidates = [
            file
            for file in self.current_result.files
            if file.extension == ".package"
            and not file.is_disabled
            and file.risk_level == "low"
            and file.category in {"Hair", "Clothes", "Shoes", "Makeup", "Skin", "BuildBuy"}
        ]
        candidates = sorted(candidates, key=lambda item: item.size_bytes, reverse=True)[:20]
        if not candidates:
            QMessageBox.information(self, "Тяжёлые CC", "Не найдено крупных low-risk CC-файлов для отключения.")
            return
        total_size = format_size(sum(file.size_bytes for file in candidates))
        preview = "\n".join(f"- {file.file_name} ({format_size(file.size_bytes)})" for file in candidates[:8])
        answer = QMessageBox.question(
            self,
            "Отключить тяжёлые CC",
            f"Будут отключены {len(candidates)} самых тяжёлых low-risk CC-файлов.\n"
            f"Общий размер: {total_size}\n\n{preview}\n\nПродолжить?",
        )
        if answer != QMessageBox.Yes:
            return
        self.disable_files([str(file.path) for file in candidates])

    def save_report(self) -> None:
        if self.current_result is None:
            QMessageBox.information(self, "Отчёт", "Сначала просканируйте папку Mods.")
            return
        try:
            path = save_basic_report(self.current_result)
        except Exception as exc:
            QMessageBox.critical(self, "Отчёт", str(exc))
            return
        QMessageBox.information(self, "Отчёт сохранён", str(path))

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
        self.actions_log.refresh()
        self.start_scan()

    def restore_logged_action(self, action_id: int, disabled_path: str, original_path: str) -> None:
        mods_path = self._ensure_mods_path()
        if mods_path is None:
            return
        try:
            record = restore_file(mods_path, Path(disabled_path), Path(original_path))
            self.database.log_action(record)
            self.database.set_rollback_available(action_id, False)
        except Exception as exc:
            QMessageBox.critical(self, "Откат", str(exc))
            return
        self.actions_log.refresh()
        QMessageBox.information(self, "Откат", "Выбранное действие откатилось.")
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
        self.actions_log.refresh()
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

    def activate_saved_profile(self, profile_id: int) -> None:
        if self.current_result is None:
            QMessageBox.information(self, "Профили", "Сначала просканируйте папку Mods.")
            return
        mods_path = self._ensure_mods_path()
        if mods_path is None:
            return
        items = self.database.profile_items(profile_id)
        if not items:
            QMessageBox.information(self, "Профили", "В профиле нет сохранённых файлов. Создайте профиль после сканирования.")
            return
        active_relative = {row["file_path"] for row in items if row["should_be_active"]}
        all_relative = {row["file_path"] for row in items}
        active = {self.current_result.mods_path / path for path in active_relative}
        candidates = {self.current_result.mods_path / path for path in all_relative}
        answer = QMessageBox.question(
            self,
            "Активировать профиль",
            f"Применить сохранённый профиль?\nАктивных файлов: {len(active)}\nВсего в профиле: {len(candidates)}",
        )
        if answer != QMessageBox.Yes:
            return
        self._apply_active_subset(mods_path, active, candidates, "Сохранённый профиль применён")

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

    def start_fifty_for_suspicious(self, paths: list[str]) -> None:
        if not paths:
            QMessageBox.information(self, "50/50", "Сначала разберите ошибки, чтобы получить список подозрительных файлов.")
            return
        self.switch_page(5)
        self.fifty.start_with_paths(paths)

    def _apply_active_subset(self, mods_path: Path, active: set[Path], candidates: set[Path], title: str) -> None:
        try:
            records = set_active_subset(mods_path, active, candidates)
            for record in records:
                self.database.log_action(record)
        except Exception as exc:
            QMessageBox.critical(self, title, str(exc))
            return
        QMessageBox.information(self, title, f"Перемещено файлов: {len(records)}")
        self.actions_log.refresh()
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
        box = QMessageBox(self)
        box.setWindowTitle("Очистить кэш")
        box.setText("Выберите режим очистки.")
        local_button = box.addButton("Только localthumbcache", QMessageBox.AcceptRole)
        all_button = box.addButton("Все временные файлы", QMessageBox.DestructiveRole)
        box.addButton("Отмена", QMessageBox.RejectRole)
        box.exec()
        clicked = box.clickedButton()
        if clicked not in {local_button, all_button}:
            return
        try:
            removed = clean_cache(sims_path, clean_all_temporary=clicked == all_button)
        except Exception as exc:
            QMessageBox.critical(self, "Кэш", str(exc))
            return
        QMessageBox.information(self, "Кэш", f"Удалено файлов: {len(removed)}")

    def open_folder(self, folder: str) -> None:
        path = Path(folder)
        if path.exists():
            os.startfile(path)

    def open_mods_folder(self) -> None:
        mods_path = self._ensure_mods_path()
        if mods_path is not None:
            self.open_folder(str(mods_path))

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

    def _short_path(self, value: str | Path, max_chars: int = 50) -> str:
        text = str(value)
        if len(text) <= max_chars:
            return text
        path = Path(text)
        parts = path.parts
        if len(parts) >= 3:
            compact = str(Path("...").joinpath(*parts[-3:]))
            if len(compact) <= max_chars:
                return compact
        return "..." + text[-max(0, max_chars - 3):]

    def _update_footer(self) -> None:
        mods_path = self._short_path(self.config.mods_path, 52) if self.config.mods_path else "не выбрана"
        self.mods_footer.setText(f"Mods: {mods_path}")
        if self.current_result is None:
            self.scan_footer.setText("Проверка: ещё не было")
        else:
            self.scan_footer.setText(f"Проверка: {format_datetime(self.current_result.scanned_at)}")
        self.db_footer.setText(f"База: {self._short_path(self.database.path, 42)}")
