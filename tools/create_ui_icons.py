from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPainterPath, QPen


ROOT = Path(__file__).resolve().parents[1]
ICON_DIR = ROOT / "s4mo" / "assets" / "ui_icons"


def _setup_app() -> QGuiApplication:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    return QGuiApplication.instance() or QGuiApplication([])


def _save_icon(name: str, drawer, color: str = "#1264f5") -> None:
    image = QImage(64, 64, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)

    base = QColor(color)
    shadow = QColor("#0f172a")
    shadow.setAlpha(22)
    painter.setPen(Qt.NoPen)
    painter.setBrush(shadow)
    painter.drawRoundedRect(QRectF(8, 9, 50, 50), 16, 16)

    bg = QLinearGradient(QPointF(8, 7), QPointF(56, 56))
    pale = QColor(base)
    pale.setAlpha(32)
    rich = QColor(base)
    rich.setAlpha(58)
    bg.setColorAt(0, pale)
    bg.setColorAt(1, rich)
    painter.setBrush(bg)
    painter.drawRoundedRect(QRectF(6, 5, 52, 52), 16, 16)

    ring = QColor(base)
    ring.setAlpha(42)
    painter.setPen(QPen(ring, 1.5))
    painter.setBrush(Qt.NoBrush)
    painter.drawRoundedRect(QRectF(6.75, 5.75, 50.5, 50.5), 15, 15)

    pen = QPen(base, 4.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.NoBrush)
    drawer(painter)
    painter.end()

    ICON_DIR.mkdir(parents=True, exist_ok=True)
    image.save(str(ICON_DIR / f"{name}.png"))


def _overview(p: QPainter) -> None:
    for x, y in ((18, 18), (36, 18), (18, 36), (36, 36)):
        p.drawRoundedRect(QRectF(x, y, 10, 10), 3, 3)


def _folder(p: QPainter) -> None:
    p.drawRoundedRect(QRectF(16, 22, 32, 24), 6, 6)
    p.drawLine(QPointF(19, 22), QPointF(25, 16))
    p.drawLine(QPointF(25, 16), QPointF(36, 16))
    p.drawLine(QPointF(36, 16), QPointF(42, 22))


def _mods(p: QPainter) -> None:
    p.drawRoundedRect(QRectF(17, 17, 30, 30), 7, 7)
    p.drawLine(QPointF(24, 27), QPointF(40, 27))
    p.drawLine(QPointF(24, 36), QPointF(40, 36))
    p.drawLine(QPointF(32, 22), QPointF(32, 42))


def _drive(p: QPainter) -> None:
    p.drawRoundedRect(QRectF(18, 16, 28, 32), 7, 7)
    p.drawLine(QPointF(24, 38), QPointF(40, 38))
    p.drawPoint(QPointF(39, 24))


def _duplicates(p: QPainter) -> None:
    p.drawRoundedRect(QRectF(25, 14, 18, 26), 5, 5)
    p.drawRoundedRect(QRectF(18, 24, 18, 26), 5, 5)


def _conflicts(p: QPainter) -> None:
    path = QPainterPath()
    path.moveTo(32, 14)
    path.lineTo(50, 48)
    path.lineTo(14, 48)
    path.closeSubpath()
    p.drawPath(path)
    p.drawLine(QPointF(32, 25), QPointF(32, 37))
    p.drawPoint(QPointF(32, 43))


def _profiles(p: QPainter) -> None:
    p.drawEllipse(QPointF(32, 24), 8, 8)
    p.drawArc(QRectF(18, 33, 28, 22), 20 * 16, 140 * 16)
    p.drawRoundedRect(QRectF(40, 14, 8, 28), 3, 3)


def _fifty(p: QPainter) -> None:
    p.drawLine(QPointF(17, 22), QPointF(47, 22))
    p.drawLine(QPointF(17, 42), QPointF(47, 42))
    p.drawLine(QPointF(32, 17), QPointF(32, 47))
    p.drawEllipse(QPointF(22, 22), 4, 4)
    p.drawEllipse(QPointF(42, 42), 4, 4)


def _crash(p: QPainter) -> None:
    p.drawPath(_bolt_path())
    p.drawRoundedRect(QRectF(16, 43, 32, 6), 3, 3)


def _bolt_path() -> QPainterPath:
    path = QPainterPath()
    path.moveTo(35, 12)
    path.lineTo(22, 33)
    path.lineTo(33, 33)
    path.lineTo(28, 52)
    path.lineTo(43, 28)
    path.lineTo(32, 28)
    path.closeSubpath()
    return path


def _journal(p: QPainter) -> None:
    p.drawRoundedRect(QRectF(18, 14, 28, 36), 5, 5)
    p.drawLine(QPointF(25, 24), QPointF(39, 24))
    p.drawLine(QPointF(25, 32), QPointF(39, 32))
    p.drawLine(QPointF(25, 40), QPointF(35, 40))


def _settings(p: QPainter) -> None:
    p.drawEllipse(QPointF(32, 32), 12, 12)
    p.drawEllipse(QPointF(32, 32), 4, 4)
    for x1, y1, x2, y2 in ((32, 12, 32, 18), (32, 46, 32, 52), (12, 32, 18, 32), (46, 32, 52, 32)):
        p.drawLine(QPointF(x1, y1), QPointF(x2, y2))


def _arrow_right(p: QPainter) -> None:
    p.drawLine(QPointF(23, 20), QPointF(38, 32))
    p.drawLine(QPointF(38, 32), QPointF(23, 44))


def _backup(p: QPainter) -> None:
    p.drawArc(QRectF(18, 18, 28, 28), 35 * 16, 280 * 16)
    p.drawLine(QPointF(21, 20), QPointF(18, 31))
    p.drawLine(QPointF(21, 20), QPointF(32, 19))
    p.drawLine(QPointF(32, 25), QPointF(32, 39))
    p.drawLine(QPointF(25, 32), QPointF(32, 39))
    p.drawLine(QPointF(39, 32), QPointF(32, 39))


def _cache(p: QPainter) -> None:
    p.drawLine(QPointF(20, 24), QPointF(44, 24))
    p.drawLine(QPointF(20, 32), QPointF(44, 32))
    p.drawLine(QPointF(20, 40), QPointF(44, 40))
    p.drawEllipse(QPointF(25, 24), 3, 3)
    p.drawEllipse(QPointF(39, 32), 3, 3)
    p.drawEllipse(QPointF(31, 40), 3, 3)


def _report(p: QPainter) -> None:
    p.drawRoundedRect(QRectF(19, 14, 26, 36), 5, 5)
    p.drawLine(QPointF(27, 25), QPointF(38, 25))
    p.drawLine(QPointF(27, 33), QPointF(38, 33))
    p.drawLine(QPointF(27, 41), QPointF(34, 41))


def _restore(p: QPainter) -> None:
    p.drawArc(QRectF(18, 18, 28, 28), 40 * 16, 290 * 16)
    p.drawLine(QPointF(22, 20), QPointF(18, 31))
    p.drawLine(QPointF(22, 20), QPointF(32, 18))


def main() -> int:
    _setup_app()
    icons = {
        "overview": (_overview, "#1264f5"),
        "mods": (_mods, "#1264f5"),
        "folder": (_folder, "#1264f5"),
        "drive": (_drive, "#2da44e"),
        "duplicates": (_duplicates, "#f59f00"),
        "duplicate": (_duplicates, "#f59f00"),
        "conflicts": (_conflicts, "#ef4444"),
        "warning": (_conflicts, "#ef4444"),
        "code": (_fifty, "#9b51e0"),
        "profiles": (_profiles, "#2da44e"),
        "fifty": (_fifty, "#1264f5"),
        "crash": (_crash, "#ef4444"),
        "journal": (_journal, "#1264f5"),
        "settings": (_settings, "#1264f5"),
        "backup": (_backup, "#9b51e0"),
        "cache": (_cache, "#06b6d4"),
        "report": (_report, "#f59f00"),
        "restore": (_restore, "#2da44e"),
        "arrow-right": (_arrow_right, "#1264f5"),
    }
    for name, (drawer, color) in icons.items():
        _save_icon(name, drawer, color)
    print(f"Built {len(icons)} UI icons in {ICON_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
