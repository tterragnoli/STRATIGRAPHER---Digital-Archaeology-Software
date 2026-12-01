"""Application entry point for the STRATIGRAPHER graphical interface."""

from pathlib import Path

from PySide6.QtWidgets import QApplication

from stratigrapher.interface.gui.main_window import MainWindow


def run_app(db_path: Path) -> int:
    """Create and run the STRATIGRAPHER desktop application."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    window = MainWindow(db_path)
    window.show()
    return app.exec()
