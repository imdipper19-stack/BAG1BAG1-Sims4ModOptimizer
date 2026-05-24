from __future__ import annotations

import logging
import sys


def main() -> int:
    from s4mo.logging_setup import configure_logging

    log_path = configure_logging()
    logger = logging.getLogger(__name__)
    logger.info("Application starting")

    # Single instance check
    from s4mo.single_instance import SingleInstanceLock
    lock = SingleInstanceLock()
    if not lock.acquire():
        try:
            from PySide6.QtWidgets import QApplication, QMessageBox
            app = QApplication(sys.argv)
            QMessageBox.warning(
                None,
                "Sims 4 Mod Optimizer",
                "Приложение уже запущено.\nПроверьте панель задач.",
            )
        except Exception:
            pass
        return 1

    try:
        from PySide6.QtWidgets import QApplication
    except ModuleNotFoundError as exc:
        lock.release()
        raise SystemExit(
            "PySide6 is not installed. Run: python -m pip install -r requirements.txt"
        ) from exc

    from PySide6.QtGui import QIcon

    from s4mo.resources import asset_path
    from s4mo.ui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName("Sims 4 Mod Optimizer")
    app.setOrganizationName("S4MO")
    app.setProperty("s4mo_log_path", str(log_path))
    icon_path = asset_path("icon.ico")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    window = MainWindow()
    window.resize(900, 620)
    window.show()

    exit_code = app.exec()
    lock.release()
    logger.info("Application exited with code %s", exit_code)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
