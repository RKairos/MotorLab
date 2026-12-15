
"""Ponto de entrada do MotorLab."""

import sys
from PyQt6.QtWidgets import QApplication
from motorLab.openmotor_runtime import OPENMOTOR_ROOT

from motorLab.openmotor_runtime import create_openmotor_application
from motorLab.window import MainWindow


if __name__ == "__main__":
    integrated = getattr(sys, "frozen", False) or (OPENMOTOR_ROOT / "app.py").is_file()
    app = create_openmotor_application() if integrated else QApplication(sys.argv)
    app.setApplicationName("MotorLab")

    # Incorpora a janela do OpenMotor na aba 2.
    window = MainWindow(openmotor_window=getattr(app, "window", None))

    # Exibe apenas a janela principal do MotorLab.
    window.show()

    if sys.argv[1:] == ["--test-ui"]:
        from tests.test_ui import run_packaged
        sys.exit(run_packaged(window))
    sys.exit(app.exec())
