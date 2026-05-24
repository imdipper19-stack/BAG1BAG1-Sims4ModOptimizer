from __future__ import annotations

from PySide6.QtCore import QPoint, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPixmap, QPolygon
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTreeWidget,
    QVBoxLayout,
    QWidget,
)

from s4mo.resources import asset_path


def clear_layout(layout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        child_layout = item.layout()
        if widget is not None:
            widget.setParent(None)
            widget.deleteLater()
        elif child_layout is not None:
            clear_layout(child_layout)


class Card(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self.setFrameShape(QFrame.NoFrame)


class MetricCard(Card):
    def __init__(
        self,
        label: str,
        value: str = "0",
        hint: str = "",
        accent: str = "#1264f5",
        icon: str = "folder",
    ) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(13, 12, 13, 12)
        layout.setSpacing(4)

        layout.addWidget(PngIcon(icon, accent))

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


class PngIcon(QLabel):
    def __init__(self, icon: str, fallback_color: str = "#1264f5") -> None:
        super().__init__()
        self.setFixedSize(36, 36)
        icon_path = asset_path(f"ui_icons/{icon}.png")
        if icon_path.exists():
            self.setPixmap(QPixmap(str(icon_path)).scaled(36, 36, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            return
        self.setObjectName("MetricIconFallback")
        self.setStyleSheet(f"#MetricIconFallback {{ background: {fallback_color}; border-radius: 9px; }}")


class MacTitleBar(QWidget):
    def __init__(self, title: str = "Sims 4 Mod Optimizer") -> None:
        super().__init__()
        self.setObjectName("MacTitleBar")
        self.setFixedHeight(42)
        self._drag_offset: QPoint | None = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 0, 18, 0)
        layout.setSpacing(8)

        self.close_button = self._dot("#ff5f57")
        self.minimize_button = self._dot("#ffbd2e")
        self.maximize_button = self._dot("#28c840")
        layout.addWidget(self.close_button)
        layout.addWidget(self.minimize_button)
        layout.addWidget(self.maximize_button)
        layout.addStretch()

        label = QLabel(title)
        label.setObjectName("MacTitle")
        layout.addWidget(label)
        layout.addStretch()

    def _dot(self, color: str) -> QPushButton:
        button = QPushButton()
        button.setObjectName("MacDot")
        button.setFixedSize(14, 14)
        button.setStyleSheet(f"#MacDot {{ background: {color}; border-radius: 7px; border: 1px solid {color}; }}")
        button.setCursor(Qt.PointingHandCursor)
        return button

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event) -> None:
        if self._drag_offset is not None and event.buttons() & Qt.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event) -> None:
        self._drag_offset = None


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
    def __init__(self, title: str, subtitle: str, button_text: str = "", icon: str | None = None) -> None:
        super().__init__()
        self.setMinimumHeight(56)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        if icon:
            layout.addWidget(PngIcon(icon))

        text_box = QVBoxLayout()
        text_box.setContentsMargins(0, 0, 0, 0)
        text_box.setSpacing(2)
        title_label = QLabel(title)
        title_label.setObjectName("ActionRowTitle")
        title_label.setWordWrap(True)
        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("ActionRowSubtitle")
        subtitle_label.setWordWrap(True)
        text_box.addWidget(title_label)
        text_box.addWidget(subtitle_label)

        button = QPushButton(button_text)
        button.setObjectName("IconButton")
        button.setFixedSize(38, 32)
        if not button_text:
            icon_path = asset_path("ui_icons/arrow-right.png")
            if icon_path.exists():
                button.setIcon(QIcon(str(icon_path)))
                button.setIconSize(QSize(18, 18))
            else:
                button.setText(">")

        layout.addLayout(text_box)
        layout.addStretch()
        layout.addWidget(button)
        self.button = button


class PlumbobLogo(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(46, 58)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        center_x = self.width() // 2
        top = 4
        middle = 29
        bottom = 55

        left = QPolygon([QPoint(center_x, top), QPoint(7, middle), QPoint(center_x, bottom)])
        right = QPolygon([QPoint(center_x, top), QPoint(39, middle), QPoint(center_x, bottom)])
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#8ee63f"))
        painter.drawPolygon(left)
        painter.setBrush(QColor("#32b845"))
        painter.drawPolygon(right)
        painter.setBrush(QColor("#d4ff70"))
        painter.drawPolygon(QPolygon([QPoint(center_x, top), QPoint(17, middle), QPoint(center_x, 21)]))
        painter.setBrush(QColor("#0c8f39"))
        painter.drawPolygon(QPolygon([QPoint(center_x, bottom), QPoint(17, middle), QPoint(center_x, 37)]))


class AppLogo(QLabel):
    def __init__(self, size: int = 58, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignCenter)
        icon_path = asset_path("icon.png")
        if icon_path.exists():
            self.setPixmap(QPixmap(str(icon_path)).scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation))


class SectionTitle(QLabel):
    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.setObjectName("SectionTitle")


def make_button(text: str, primary: bool = False, danger: bool = False) -> QPushButton:
    button = QPushButton(text)
    if danger:
        button.setObjectName("DangerButton")
    else:
        button.setObjectName("PrimaryButton" if primary else "SecondaryButton")
    button.setCursor(Qt.PointingHandCursor)
    return button


def rounded_pixmap(source: QPixmap, size: QSize, radius: int) -> QPixmap:
    scaled = source.scaled(size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    x = max(0, (scaled.width() - size.width()) // 2)
    y = max(0, (scaled.height() - size.height()) // 2)
    cropped = scaled.copy(x, y, size.width(), size.height())

    result = QPixmap(size)
    result.fill(Qt.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(QRectF(0, 0, size.width(), size.height()), radius, radius)
    painter.setClipPath(path)
    painter.drawPixmap(0, 0, cropped)
    painter.end()
    return result


def configure_data_table(table: QTableWidget | QTreeWidget) -> None:
    table.setAlternatingRowColors(True)
    table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    table.setWordWrap(False)
    table.setTextElideMode(Qt.ElideRight)
    table.setUniformRowHeights(True) if isinstance(table, QTreeWidget) else None
    table.verticalScrollBar().setSingleStep(24)
    if isinstance(table, QTableWidget):
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(44)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
    header = table.header() if isinstance(table, QTreeWidget) else table.horizontalHeader()
    header.setStretchLastSection(True)
    header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    for column in range(header.count()):
        header.setSectionResizeMode(column, QHeaderView.Stretch)


def horizontal_spacer() -> QWidget:
    spacer = QWidget()
    spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    return spacer
