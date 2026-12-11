"""Punct de intrare pentru aplicatia desktop TextDinVideo."""

from __future__ import annotations

import os
import sys

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

from PySide6.QtWidgets import QApplication

from src.cuda_utils import configure_cuda_dll_paths
from src.ui.main_window import MainWindow


def main() -> int:
    configure_cuda_dll_paths()
    app = QApplication(sys.argv)
    app.setApplicationName("TextDinVideo")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
