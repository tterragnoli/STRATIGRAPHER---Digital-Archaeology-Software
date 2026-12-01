"""PySide6 graphical interface for STRATIGRAPHER."""

from stratigrapher.interface.gui.app import run_app
from stratigrapher.interface.gui.main_window import MainWindow

__all__ = [
    "MainWindow",
    "run_app",
]
