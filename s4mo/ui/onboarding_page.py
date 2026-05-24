from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from s4mo.ui.components import AppLogo, Card, make_button


class OnboardingPage(QWidget):
    """First-run setup page shown when no Mods folder is configured."""

    setup_complete = Signal(str, str)  # mods_path, sims4_path

    def __init__(self) -> None:
        super().__init__()
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setAlignment(Qt.AlignCenter)

        card = Card()
        card.setFixedWidth(520)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(40, 36, 40, 36)
        layout.setSpacing(20)

        # Logo + title
        logo_row = QHBoxLayout()
        logo_row.addStretch()
        logo_row.addWidget(AppLogo(64))
        logo_row.addStretch()
        layout.addLayout(logo_row)

        title = QLabel("Добро пожаловать в\nSims 4 Mod Optimizer")
        title.setAlignment(Qt.AlignCenter)
        title.setObjectName("OnboardingTitle")
        layout.addWidget(title)

        subtitle = QLabel(
            "Программа поможет найти дубликаты, тяжёлые файлы и подозрительные моды.\n"
            "Для начала укажите папку Mods."
        )
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setWordWrap(True)
        subtitle.setObjectName("MutedText")
        layout.addWidget(subtitle)

        # Mods path row
        mods_label = QLabel("Папка Mods:")
        mods_label.setObjectName("StrongText")
        layout.addWidget(mods_label)

        mods_row = QHBoxLayout()
        self._mods_input = QLineEdit()
        self._mods_input.setPlaceholderText(
            "Например: C:/Users/Name/Documents/Electronic Arts/The Sims 4/Mods"
        )
        # Try to pre-fill with default path
        default = Path.home() / "Documents" / "Electronic Arts" / "The Sims 4" / "Mods"
        if default.exists():
            self._mods_input.setText(str(default))
        mods_row.addWidget(self._mods_input)
        browse_btn = make_button("Обзор")
        browse_btn.clicked.connect(self._browse_mods)
        mods_row.addWidget(browse_btn)
        layout.addLayout(mods_row)

        self._status = QLabel("")
        self._status.setWordWrap(True)
        self._status.setObjectName("ErrorText")
        layout.addWidget(self._status)

        start_btn = make_button("Начать работу", primary=True)
        start_btn.setFixedHeight(44)
        start_btn.clicked.connect(self._confirm)
        layout.addWidget(start_btn)

        hint = QLabel(
            "Программа не удаляет файлы автоматически. Все действия требуют подтверждения."
        )
        hint.setAlignment(Qt.AlignCenter)
        hint.setWordWrap(True)
        hint.setObjectName("HintText")
        layout.addWidget(hint)

        root.addWidget(card, alignment=Qt.AlignCenter)

    def _browse_mods(self) -> None:
        current = self._mods_input.text().strip()
        start = current if current and Path(current).exists() else str(Path.home())
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку Mods", start)
        if folder:
            self._mods_input.setText(folder)

    def _confirm(self) -> None:
        mods_path = self._mods_input.text().strip()
        if not mods_path:
            self._status.setText("Укажите путь к папке Mods.")
            return
        path = Path(mods_path)
        if not path.exists():
            self._status.setText("Папка не найдена. Проверьте путь.")
            return
        if not path.is_dir():
            self._status.setText("Указанный путь не является папкой.")
            return
        # Auto-detect sims4 path
        sims4_path = ""
        parent = path.parent
        if parent.name.lower() == "the sims 4":
            sims4_path = str(parent)
        self.setup_complete.emit(str(path), sims4_path)
