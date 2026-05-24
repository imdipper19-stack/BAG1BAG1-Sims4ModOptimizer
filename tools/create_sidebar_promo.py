from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "s4mo" / "assets"
SOURCE = ASSETS / "sidebar_sims_group.png"
OUTPUT = ASSETS / "sidebar_promo_banner.png"


def main() -> int:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    QGuiApplication.instance() or QGuiApplication([])

    source = QPixmap(str(SOURCE))
    if source.isNull():
        raise SystemExit(f"Missing source image: {SOURCE}")

    size = QSize(360, 128)
    image = QImage(size, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)

    path = QPainterPath()
    path.addRoundedRect(QRectF(0, 0, size.width(), size.height()), 20, 20)
    painter.setClipPath(path)

    bg = QLinearGradient(0, 0, size.width(), size.height())
    bg.setColorAt(0, QColor("#bfe7ff"))
    bg.setColorAt(0.55, QColor("#d9f7e8"))
    bg.setColorAt(1, QColor("#f9f2c6"))
    painter.fillRect(QRectF(0, 0, size.width(), size.height()), bg)

    scaled = source.scaled(size.width() + 16, size.height(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
    x = (size.width() - scaled.width()) // 2
    y = size.height() - scaled.height() + 2
    painter.drawPixmap(x, y, scaled)

    painter.setClipping(False)
    painter.setPen(QPen(QColor(255, 255, 255, 130), 2))
    painter.setBrush(Qt.NoBrush)
    painter.drawRoundedRect(QRectF(1, 1, size.width() - 2, size.height() - 2), 19, 19)
    painter.end()

    image.save(str(OUTPUT))
    print(f"Built {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
