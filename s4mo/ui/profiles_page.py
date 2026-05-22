from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QCheckBox, QComboBox, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget

from s4mo.actions.profile_manager import plan_profile
from s4mo.database import Database
from s4mo.models import ScanResult
from s4mo.ui.components import Card, Header, SectionTitle, make_button


PROFILE_CATEGORIES = ("Hair", "Clothes", "Shoes", "Makeup", "Skin", "BuildBuy", "Gameplay", "Traits", "Careers", "UI", "Script Mods", "Overrides")


class ProfilesPage(QWidget):
    activate_categories_requested = Signal(list)
    activate_saved_profile_requested = Signal(int)
    restore_all_requested = Signal()

    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        self.result: ScanResult | None = None
        self.checkboxes: dict[str, QCheckBox] = {}
        self.profile_combo = QComboBox()
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)
        root.addWidget(Header("Профили", "Создавайте наборы категорий для CAS, BuildBuy, безопасного запуска и тестов после патча."))

        card = Card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)
        layout.addWidget(SectionTitle("Создать профиль"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Например: Только CAS")
        layout.addWidget(self.name_input)
        grid = QGridLayout()
        for index, category in enumerate(PROFILE_CATEGORIES):
            checkbox = QCheckBox(category)
            checkbox.setChecked(category in {"Hair", "Clothes", "Shoes", "Makeup", "Skin"})
            self.checkboxes[category] = checkbox
            grid.addWidget(checkbox, index // 4, index % 4)
        layout.addLayout(grid)

        actions = QHBoxLayout()
        create_button = make_button("Создать профиль", primary=True)
        create_button.clicked.connect(self._create_profile)
        preview_button = make_button("Посчитать план")
        preview_button.clicked.connect(self._preview_plan)
        activate_button = make_button("Активировать выбранное")
        activate_button.clicked.connect(self._activate_current)
        restore_button = make_button("Восстановить все моды")
        restore_button.clicked.connect(self.restore_all_requested.emit)
        actions.addWidget(create_button)
        actions.addWidget(preview_button)
        actions.addWidget(activate_button)
        actions.addWidget(restore_button)
        actions.addStretch()
        layout.addLayout(actions)

        self.summary = QLabel("Выберите категории и нажмите «Посчитать план».")
        self.summary.setWordWrap(True)
        self.summary.setStyleSheet("color: #667085; background: transparent;")
        layout.addWidget(self.summary)
        root.addWidget(card)

        saved_card = Card()
        saved_layout = QVBoxLayout(saved_card)
        saved_layout.setContentsMargins(20, 18, 20, 18)
        saved_layout.setSpacing(12)
        saved_layout.addWidget(SectionTitle("Сохранённые профили"))
        saved_layout.addWidget(self.profile_combo)
        saved_actions = QHBoxLayout()
        activate_saved = make_button("Активировать профиль", primary=True)
        activate_saved.clicked.connect(self._activate_saved_profile)
        refresh_saved = make_button("Обновить список")
        refresh_saved.clicked.connect(self._refresh_profiles)
        saved_actions.addWidget(activate_saved)
        saved_actions.addWidget(refresh_saved)
        saved_actions.addStretch()
        saved_layout.addLayout(saved_actions)
        self.profiles_label = QLabel()
        self.profiles_label.setStyleSheet("color: #344054;")
        saved_layout.addWidget(self.profiles_label)
        root.addWidget(saved_card)
        root.addStretch()
        self._refresh_profiles()

    def set_result(self, result: ScanResult) -> None:
        self.result = result

    def _active_categories(self) -> tuple[str, ...]:
        return tuple(category for category, checkbox in self.checkboxes.items() if checkbox.isChecked())

    def _create_profile(self) -> None:
        name = self.name_input.text().strip() or "Новый профиль"
        profile_id = self.database.create_profile(name)
        if self.result is not None:
            active_categories = set(self._active_categories())
            self.database.replace_profile_items(
                profile_id,
                [(file.relative_path, file.category in active_categories) for file in self.result.files],
            )
        self.name_input.clear()
        self._refresh_profiles()

    def _preview_plan(self) -> None:
        if self.result is None:
            self.summary.setText("Сначала просканируйте папку Mods.")
            return
        plan = plan_profile(self.name_input.text().strip() or "Профиль", self.result.files, self._active_categories())
        self.summary.setText(
            f"Профиль «{plan.name}»: активно {len(plan.active_files)} файлов, "
            f"будет отключено {len(plan.files_to_disable)} файлов. Массовое применение добавим после подтверждения backup."
        )

    def _activate_current(self) -> None:
        self.activate_categories_requested.emit(list(self._active_categories()))

    def _activate_saved_profile(self) -> None:
        profile_id = self.profile_combo.currentData()
        if profile_id is not None:
            self.activate_saved_profile_requested.emit(int(profile_id))

    def _refresh_profiles(self) -> None:
        profiles = self.database.profiles()
        self.profile_combo.clear()
        if not profiles:
            self.profiles_label.setText("Профилей пока нет.")
            return
        for row in profiles:
            self.profile_combo.addItem(row["name"], int(row["id"]))
        self.profiles_label.setText("Созданные профили: " + ", ".join(row["name"] for row in profiles[:8]))
