from __future__ import annotations

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QColor, QPainter, QPolygon
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


def clear_layout(layout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        child_layout = item.layout()
        if widget is not None:
            widget.deleteLater()
        elif child_layout is not None:
            clear_layout(child_layout)


class Card(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self.setFrameShape(QFrame.NoFrame)


class MetricCard(Card):
    def __init__(self, label: str, value: str = "0", hint: str = "", accent: str = "#1264f5") -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(7)

        chip = QLabel()
        chip.setFixedSize(38, 38)
        chip.setStyleSheet(f"background: {accent}22; border-radius: 8px;")
        layout.addWidget(chip)

        self.label = QLabel(label)
        self.label.setObjectName("MetricLabel")
        self.value = QLabel(value)
        self.value.setObjectName("MetricValue")
        self.hint = QLabel(hint)
        self.hint.setObjectName("MetricHint")

        layout.addWidget(self.label)
        layout.addWidget(self.value)
        layout.addWidget(self.hint)

    def set_value(self, value: str, hint: str | None = None) -> None:
        self.value.setText(value)
        if hint is not None:
            self.hint.setText(hint)


class Header(QWidget):
    def __init__(self, title: str, subtitle: str = "") -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        title_label = QLabel(title)
        title_label.setObjectName("PageTitle")
        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("PageSubtitle")
        subtitle_label.setWordWrap(True)
        layout.addWidget(title_label)
        if subtitle:
            layout.addWidget(subtitle_label)


class ActionRow(Card):
    def __init__(self, title: str, subtitle: str, button_text: str = "›") -> None:
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        text_box = QVBoxLayout()
        text_box.setSpacing(2)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-weight: 800; background: transparent;")
        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("color: #667085; font-size: 12px; background: transparent;")
        text_box.addWidget(title_label)
        text_box.addWidget(subtitle_label)

        button = QPushButton(button_text)
        button.setObjectName("IconButton")
        button.setFixedWidth(38)

        layout.addLayout(text_box)
        layout.addStretch()
        layout.addWidget(button)
        self.button = button


class PlumbobLogo(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(76, 96)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        center_x = self.width() // 2
        top = 5
        middle = 48
        bottom = 91

        left = QPolygon([QPoint(center_x, top), QPoint(12, middle), QPoint(center_x, bottom)])
        right = QPolygon([QPoint(center_x, top), QPoint(64, middle), QPoint(center_x, bottom)])
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#8ee63f"))
        painter.drawPolygon(left)
        painter.setBrush(QColor("#32b845"))
        painter.drawPolygon(right)
        painter.setBrush(QColor("#d4ff70"))
        painter.drawPolygon(QPolygon([QPoint(center_x, top), QPoint(28, middle), QPoint(center_x, 35)]))
        painter.setBrush(QColor("#0c8f39"))
        painter.drawPolygon(QPolygon([QPoint(center_x, bottom), QPoint(28, middle), QPoint(center_x, 61)]))


class SectionTitle(QLabel):
    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.setStyleSheet("font-size: 16px; font-weight: 800; background: transparent;")


def make_button(text: str, primary: bool = False, danger: bool = False) -> QPushButton:
    button = QPushButton(text)
    if danger:
        button.setObjectName("DangerButton")
    else:
        button.setObjectName("PrimaryButton" if primary else "SecondaryButton")
    button.setCursor(Qt.PointingHandCursor)
    return button


def horizontal_spacer() -> QWidget:
    spacer = QWidget()
    spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    return spacer
