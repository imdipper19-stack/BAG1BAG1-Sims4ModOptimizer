from __future__ import annotations

import struct
import sys
from pathlib import Path

from PySide6.QtCore import QPoint, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QPolygon


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "s4mo" / "assets"


def draw_plumbob(painter: QPainter, rect: QRectF) -> None:
    cx = rect.center().x()
    top = rect.top()
    middle = rect.top() + rect.height() * 0.48
    bottom = rect.bottom()

    left = QPolygon(
        [
            QPoint(round(cx), round(top)),
            QPoint(round(rect.left()), round(middle)),
            QPoint(round(cx), round(bottom)),
        ]
    )
    right = QPolygon(
        [
            QPoint(round(cx), round(top)),
            QPoint(round(rect.right()), round(middle)),
            QPoint(round(cx), round(bottom)),
        ]
    )
    highlight = QPolygon(
        [
            QPoint(round(cx), round(top)),
            QPoint(round(rect.left() + rect.width() * 0.31), round(middle)),
            QPoint(round(cx), round(rect.top() + rect.height() * 0.33)),
        ]
    )
    shadow = QPolygon(
        [
            QPoint(round(cx), round(bottom)),
            QPoint(round(rect.left() + rect.width() * 0.31), round(middle)),
            QPoint(round(cx), round(rect.top() + rect.height() * 0.68)),
        ]
    )

    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#8ee63f"))
    painter.drawPolygon(left)
    painter.setBrush(QColor("#25b84d"))
    painter.drawPolygon(right)
    painter.setBrush(QColor("#d7ff73"))
    painter.drawPolygon(highlight)
    painter.setBrush(QColor("#0a8f3f"))
    painter.drawPolygon(shadow)


def rounded_rect_path(rect: QRectF, radius: float) -> QPainterPath:
    path = QPainterPath()
    path.addRoundedRect(rect, radius, radius)
    return path


def create_icon_png(size: int) -> bytes:
    image = QImage(size, size, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)

    margin = size * 0.07
    bg_rect = QRectF(margin, margin, size - margin * 2, size - margin * 2)
    bg = QLinearGradient(bg_rect.topLeft(), bg_rect.bottomRight())
    bg.setColorAt(0, QColor("#f8fbff"))
    bg.setColorAt(1, QColor("#dce9ff"))
    painter.setPen(QPen(QColor("#bfd3f4"), max(1, int(size * 0.01))))
    painter.setBrush(bg)
    painter.drawPath(rounded_rect_path(bg_rect, size * 0.18))

    scan_rect = QRectF(size * 0.22, size * 0.62, size * 0.56, size * 0.16)
    painter.setPen(QPen(QColor("#1264f5"), max(2, int(size * 0.035)), Qt.SolidLine, Qt.RoundCap))
    painter.setBrush(Qt.NoBrush)
    painter.drawLine(scan_rect.left(), scan_rect.center().y(), scan_rect.right(), scan_rect.center().y())
    painter.drawLine(scan_rect.left(), scan_rect.center().y(), scan_rect.left() + size * 0.08, scan_rect.center().y() - size * 0.055)
    painter.drawLine(scan_rect.right(), scan_rect.center().y(), scan_rect.right() - size * 0.08, scan_rect.center().y() + size * 0.055)

    draw_plumbob(painter, QRectF(size * 0.34, size * 0.18, size * 0.32, size * 0.48))
    painter.end()

    from PySide6.QtCore import QBuffer, QByteArray, QIODevice

    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(data)


def write_ico(path: Path, png_entries: list[tuple[int, bytes]]) -> None:
    header = struct.pack("<HHH", 0, 1, len(png_entries))
    directory = bytearray()
    payload = bytearray()
    offset = 6 + 16 * len(png_entries)
    for size, png in png_entries:
        width_byte = 0 if size >= 256 else size
        height_byte = 0 if size >= 256 else size
        directory += struct.pack("<BBBBHHII", width_byte, height_byte, 0, 0, 1, 32, len(png), offset)
        payload += png
        offset += len(png)
    path.write_bytes(header + directory + payload)


def write_bmp(path: Path, image: QImage) -> None:
    image = image.convertToFormat(QImage.Format_RGB32)
    width = image.width()
    height = image.height()
    row_size = ((width * 3 + 3) // 4) * 4
    pixel_data = bytearray()
    for y in range(height - 1, -1, -1):
        row = bytearray()
        for x in range(width):
            color = image.pixelColor(x, y)
            row += bytes((color.blue(), color.green(), color.red()))
        row += b"\x00" * (row_size - len(row))
        pixel_data += row

    file_size = 14 + 40 + len(pixel_data)
    file_header = b"BM" + struct.pack("<IHHI", file_size, 0, 0, 14 + 40)
    dib_header = struct.pack("<IIIHHIIIIII", 40, width, height, 1, 24, 0, len(pixel_data), 2835, 2835, 0, 0)
    path.write_bytes(file_header + dib_header + pixel_data)


def create_installer_images() -> None:
    banner = QImage(493, 58, QImage.Format_RGB32)
    banner.fill(QColor("#f8fbff"))
    painter = QPainter(banner)
    painter.setRenderHint(QPainter.Antialiasing)
    grad = QLinearGradient(0, 0, 493, 58)
    grad.setColorAt(0, QColor("#eef6ff"))
    grad.setColorAt(1, QColor("#ffffff"))
    painter.fillRect(banner.rect(), grad)
    draw_plumbob(painter, QRectF(24, 8, 28, 42))
    painter.setPen(QColor("#08236a"))
    font = QFont("Segoe UI", 13, QFont.Bold)
    painter.setFont(font)
    painter.drawText(QRect(68, 9, 360, 24), Qt.AlignLeft | Qt.AlignVCenter, "Sims 4 Mod Optimizer")
    painter.setPen(QColor("#667085"))
    painter.setFont(QFont("Segoe UI", 8))
    painter.drawText(QRect(68, 32, 360, 18), Qt.AlignLeft | Qt.AlignVCenter, "Safe Mods cleanup, duplicates and crash helper")
    painter.end()
    write_bmp(ASSETS / "installer_banner.bmp", banner)

    wizard = QImage(164, 314, QImage.Format_RGB32)
    wizard.fill(QColor("#0f2d66"))
    painter = QPainter(wizard)
    painter.setRenderHint(QPainter.Antialiasing)
    grad = QLinearGradient(0, 0, 164, 314)
    grad.setColorAt(0, QColor("#1264f5"))
    grad.setColorAt(1, QColor("#08236a"))
    painter.fillRect(wizard.rect(), grad)
    painter.setBrush(QColor(255, 255, 255, 28))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(QRectF(78, 188, 150, 150))
    draw_plumbob(painter, QRectF(55, 42, 54, 82))
    painter.setPen(QColor("#ffffff"))
    painter.setFont(QFont("Segoe UI", 12, QFont.Bold))
    painter.drawText(QRect(12, 136, 140, 82), Qt.AlignCenter | Qt.TextWordWrap, "Sims 4\nMod\nOptimizer")
    painter.setPen(QColor("#d9e9ff"))
    painter.setFont(QFont("Segoe UI", 8))
    painter.drawText(QRect(16, 232, 132, 42), Qt.AlignCenter | Qt.TextWordWrap, "Clean. Backup. Restore.")
    painter.end()
    write_bmp(ASSETS / "installer_wizard.bmp", wizard)


def main() -> None:
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    ASSETS.mkdir(parents=True, exist_ok=True)
    sizes = [16, 24, 32, 48, 64, 128, 256]
    png_entries = [(size, create_icon_png(size)) for size in sizes]
    write_ico(ASSETS / "icon.ico", png_entries)
    (ASSETS / "icon.png").write_bytes(create_icon_png(512))
    create_installer_images()
    app.quit()


if __name__ == "__main__":
    main()
