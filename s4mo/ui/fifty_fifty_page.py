from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QProgressBar, QVBoxLayout, QWidget

from s4mo.actions.fifty_fifty_state import (
    SavedFiftyFiftyState,
    clear_fifty_fifty_state,
    load_fifty_fifty_state,
    save_fifty_fifty_state,
)
from s4mo.models import ModFile, ScanResult
from s4mo.ui.components import Card, Header, SectionTitle, make_button


@dataclass
class FiftyFiftySession:
    candidates: list[ModFile]
    step: int = 1
    max_steps: int = 1

    def split(self) -> tuple[list[ModFile], list[ModFile]]:
        middle = max(1, len(self.candidates) // 2)
        return self.candidates[:middle], self.candidates[middle:]


class FiftyFiftyPage(QWidget):
    apply_split_requested = Signal(list, list)

    def __init__(self) -> None:
        super().__init__()
        self.result: ScanResult | None = None
        self.session: FiftyFiftySession | None = None
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)
        root.addWidget(Header("50/50 поиск", "Пошагово сузьте список файлов, которые вызывают вылет или баги."))

        card = Card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(12)
        self.step_label = QLabel("Поиск ещё не начат.")
        self.step_label.setObjectName("FiftyStepTitle")
        self.hint_label = QLabel("После сканирования нажмите «Начать 50/50».")
        self.hint_label.setObjectName("MutedText")
        self.hint_label.setWordWrap(True)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.step_label)
        layout.addWidget(self.hint_label)
        layout.addWidget(self.progress)

        groups = QHBoxLayout()
        self.active_label = GroupCard("Активная группа", "0 файлов", "success")
        self.disabled_label = GroupCard("Отключённая группа", "0 файлов", "danger")
        groups.addWidget(self.active_label)
        groups.addWidget(self.disabled_label)
        layout.addLayout(groups)

        buttons = QGridLayout()
        buttons.setHorizontalSpacing(8)
        buttons.setVerticalSpacing(8)
        for column in range(3):
            buttons.setColumnStretch(column, 1)
        start = make_button("Начать 50/50", primary=True)
        apply = make_button("Применить текущий шаг")
        reset = make_button("Сбросить")
        works = make_button("Игра работает")
        crashes = make_button("Игра вылетает", danger=True)
        bugs = make_button("Есть баги")
        start.clicked.connect(self.start_session)
        apply.clicked.connect(self.apply_current_split)
        reset.clicked.connect(self.reset_session)
        works.clicked.connect(lambda: self.answer(active_has_problem=False))
        crashes.clicked.connect(lambda: self.answer(active_has_problem=True))
        bugs.clicked.connect(lambda: self.answer(active_has_problem=True))
        for index, button in enumerate((start, apply, reset, works, crashes, bugs)):
            button.setMinimumHeight(40)
            buttons.addWidget(button, index // 3, index % 3)
        layout.addLayout(buttons)
        root.addWidget(card)

        self.result_card = Card()
        result_layout = QVBoxLayout(self.result_card)
        result_layout.setContentsMargins(20, 18, 20, 18)
        result_layout.addWidget(SectionTitle("Вероятные проблемные файлы"))
        self.result_label = QLabel("Пока список пуст.")
        self.result_label.setWordWrap(True)
        self.result_label.setObjectName("MutedText")
        result_layout.addWidget(self.result_label)
        root.addWidget(self.result_card, 1)

    def set_result(self, result: ScanResult) -> None:
        self.result = result
        if not self._restore_saved_session(result):
            self.session = None
            self.step_label.setText("Готово к запуску 50/50.")
            self.hint_label.setText(f"Доступно файлов для поиска: {len(result.files)}.")
            self.active_label.set_value("0 файлов")
            self.disabled_label.set_value("0 файлов")
            self.result_label.setText("Пока список пуст.")
            self.progress.setValue(0)

    def start_session(self) -> None:
        if self.result is None or not self.result.files:
            self.hint_label.setText("Сначала просканируйте папку Mods.")
            return
        candidates = [file for file in self.result.files if not file.is_disabled]
        self._start_from_candidates(candidates)

    def start_with_paths(self, paths: list[str]) -> None:
        if self.result is None:
            self.hint_label.setText("Сначала просканируйте папку Mods.")
            return
        path_set = set(paths)
        candidates = [file for file in self.result.files if str(file.path) in path_set and not file.is_disabled]
        if not candidates:
            self.hint_label.setText("Нет подозрительных активных файлов для 50/50.")
            return
        self._start_from_candidates(candidates)

    def _start_from_candidates(self, candidates: list[ModFile]) -> None:
        max_steps = 1
        count = len(candidates)
        while count > 8:
            count = count // 2
            max_steps += 1
        self.session = FiftyFiftySession(candidates=candidates, max_steps=max_steps)
        self._save_session()
        self._render_session()

    def answer(self, active_has_problem: bool) -> None:
        if self.session is None:
            return
        active, disabled = self.session.split()
        self.session.candidates = active if active_has_problem else disabled
        self.session.step += 1
        self._save_session()
        self._render_session()

    def apply_current_split(self) -> None:
        if self.session is None:
            self.hint_label.setText("Сначала начните 50/50 поиск.")
            return
        active, disabled = self.session.split()
        # active = files to keep enabled, disabled = files to disable
        # all candidates = active + disabled
        self.apply_split_requested.emit(
            [str(file.path) for file in active],
            [str(file.path) for file in active + disabled],
        )

    def reset_session(self) -> None:
        self.session = None
        clear_fifty_fifty_state()
        self.step_label.setText("Поиск сброшен.")
        self.hint_label.setText("Нажмите «Начать 50/50», чтобы создать новый набор.")
        self.active_label.set_value("0 файлов")
        self.disabled_label.set_value("0 файлов")
        self.result_label.setText("Пока список пуст.")
        self.progress.setValue(0)

    def _render_session(self) -> None:
        if self.session is None:
            return
        active, disabled = self.session.split()
        self.step_label.setText(f"Шаг {self.session.step} из {self.session.max_steps}")
        self.hint_label.setText("Запустите игру и выберите результат проверки активной группы.")
        self.active_label.set_value(f"{len(active)} файлов")
        self.disabled_label.set_value(f"{len(disabled)} файлов")
        value = min(100, int(self.session.step / max(self.session.max_steps, 1) * 100))
        self.progress.setValue(value)
        suspects = self.session.candidates
        if len(suspects) <= 8 or self.session.step > self.session.max_steps:
            self.result_label.setText("\n".join(file.relative_path for file in suspects[:12]) or "Список пуст.")
        else:
            self.result_label.setText(f"Осталось кандидатов: {len(suspects)}.")

    def _save_session(self) -> None:
        if self.result is None or self.session is None:
            return
        save_fifty_fifty_state(
            SavedFiftyFiftyState(
                mods_path=str(self.result.mods_path),
                candidates=[file.relative_path for file in self.session.candidates],
                step=self.session.step,
                max_steps=self.session.max_steps,
            )
        )

    def _restore_saved_session(self, result: ScanResult) -> bool:
        state = load_fifty_fifty_state()
        if state is None or state.mods_path != str(result.mods_path):
            return False
        files_by_relative = {file.relative_path: file for file in result.files}
        candidates = [files_by_relative[path] for path in state.candidates if path in files_by_relative]
        if not candidates:
            return False
        self.session = FiftyFiftySession(
            candidates=candidates,
            step=max(1, state.step),
            max_steps=max(1, state.max_steps),
        )
        self._render_session()
        return True


class GroupCard(Card):
    def __init__(self, title: str, value: str, tone: str) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        title_label = QLabel(title)
        title_label.setObjectName("GroupCardTitleSuccess" if tone == "success" else "GroupCardTitleDanger")
        self.value = QLabel(value)
        self.value.setObjectName("GroupCardValue")
        layout.addWidget(title_label)
        layout.addWidget(self.value)

    def set_value(self, value: str) -> None:
        self.value.setText(value)
