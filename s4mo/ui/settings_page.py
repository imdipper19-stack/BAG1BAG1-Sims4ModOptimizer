from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QCheckBox, QComboBox, QFormLayout, QLineEdit, QVBoxLayout, QWidget

from s4mo.config import AppConfig, DEFAULT_GITHUB_REPO
from s4mo.ui.components import Card, Header, make_button


class SettingsPage(QWidget):
    config_saved = Signal(object)
    open_logs_requested = Signal()
    check_updates_requested = Signal()

    def __init__(self, config: AppConfig) -> None:
        super().__init__()
        self.config = config
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)
        root.addWidget(Header("Настройки", "Пути, язык, тема и правила безопасности."))

        card = Card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)
        form = QFormLayout()
        form.setSpacing(14)
        self.mods_input = QLineEdit(self.config.mods_path)
        self.sims_input = QLineEdit(self.config.sims4_path)
        self.language_combo = QComboBox()
        self.language_combo.addItems(["ru", "en"])
        self.language_combo.setCurrentText(self.config.language)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["light", "dark"])
        self.theme_combo.setCurrentText(self.config.theme)
        self.backup_checkbox = QCheckBox("Создавать backup перед массовыми действиями")
        self.backup_checkbox.setChecked(self.config.create_backup_before_actions)
        self.cache_checkbox = QCheckBox("Автоматически предлагать очистку localthumbcache")
        self.cache_checkbox.setChecked(self.config.auto_clean_localthumbcache)
        self.github_repo_input = QLineEdit(self.config.github_repo)
        self.github_repo_input.setPlaceholderText(DEFAULT_GITHUB_REPO)
        self.prerelease_checkbox = QCheckBox("Показывать pre-release обновления")
        self.prerelease_checkbox.setChecked(self.config.include_prerelease_updates)

        mods_row = QHBoxLayout()
        mods_row.addWidget(self.mods_input)
        mods_button = make_button("Выбрать")
        mods_button.clicked.connect(lambda: self._choose_folder(self.mods_input))
        mods_row.addWidget(mods_button)
        sims_row = QHBoxLayout()
        sims_row.addWidget(self.sims_input)
        sims_button = make_button("Выбрать")
        sims_button.clicked.connect(lambda: self._choose_folder(self.sims_input))
        sims_row.addWidget(sims_button)

        form.addRow("Путь к Mods", mods_row)
        form.addRow("Путь к The Sims 4", sims_row)
        form.addRow("Язык", self.language_combo)
        form.addRow("Тема", self.theme_combo)
        form.addRow("GitHub Releases", self.github_repo_input)
        form.addRow("", self.backup_checkbox)
        form.addRow("", self.cache_checkbox)
        form.addRow("", self.prerelease_checkbox)
        layout.addLayout(form)

        save_button = make_button("Сохранить настройки", primary=True)
        save_button.clicked.connect(self._save)
        logs_button = make_button("Открыть папку логов")
        logs_button.clicked.connect(self.open_logs_requested.emit)
        updates_button = make_button("Проверить обновления")
        updates_button.clicked.connect(self.check_updates_requested.emit)
        layout.addWidget(save_button)
        layout.addWidget(updates_button)
        layout.addWidget(logs_button)
        root.addWidget(card)
        root.addStretch()

    def _choose_folder(self, target: QLineEdit) -> None:
        start = target.text() or str(Path.home())
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку", start)
        if folder:
            target.setText(folder)

    def _save(self) -> None:
        self.config.mods_path = self.mods_input.text().strip()
        self.config.sims4_path = self.sims_input.text().strip()
        self.config.language = self.language_combo.currentText()
        self.config.theme = self.theme_combo.currentText()
        self.config.create_backup_before_actions = self.backup_checkbox.isChecked()
        self.config.auto_clean_localthumbcache = self.cache_checkbox.isChecked()
        self.config.github_repo = self.github_repo_input.text().strip() or DEFAULT_GITHUB_REPO
        self.config.include_prerelease_updates = self.prerelease_checkbox.isChecked()
        self.config_saved.emit(self.config)

    def set_config(self, config: AppConfig) -> None:
        self.config = config
        self.mods_input.setText(config.mods_path)
        self.sims_input.setText(config.sims4_path)
        self.language_combo.setCurrentText(config.language)
        self.theme_combo.setCurrentText(config.theme)
        self.backup_checkbox.setChecked(config.create_backup_before_actions)
        self.cache_checkbox.setChecked(config.auto_clean_localthumbcache)
        self.github_repo_input.setText(config.github_repo)
        self.prerelease_checkbox.setChecked(config.include_prerelease_updates)
