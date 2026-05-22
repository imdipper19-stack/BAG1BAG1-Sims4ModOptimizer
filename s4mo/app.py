from __future__ import annotations

import logging
import sys


def main() -> int:
    from s4mo.logging_setup import configure_logging

    log_path = configure_logging()
    logger = logging.getLogger(__name__)
    logger.info("Application starting")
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
    app.setProperty("s4mo_log_path", str(log_path))

    window = MainWindow()
    window.resize(900, 620)
    window.show()

    exit_code = app.exec()
    logger.info("Application exited with code %s", exit_code)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
