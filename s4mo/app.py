from __future__ import annotations

import sys


def main() -> int:
    try:
        from PySide6.QtWidgets import QApplication
    except ModuleNotFoundError as exc:
        raise SystemExit(
            "PySide6 is not installed. Run: python -m pip install -r requirements.txt"
        ) from exc

    from s4mo.ui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName("Sims 4 Mod Optimizer")
    app.setOrganizationName("S4MO")

    window = MainWindow()
    window.resize(1420, 980)
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
