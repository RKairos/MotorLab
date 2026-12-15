
"""Ponto de entrada do MotorLab."""

import sys

from motorLab.openmotor_runtime import create_openmotor_application
from motorLab.window import MainWindow


if __name__ == "__main__":
    # Utiliza a aplicação Qt original do OpenMotor.
    app = create_openmotor_application()
    app.setApplicationName("MotorLab")

    # Incorpora a janela do OpenMotor na aba 2.
    window = MainWindow(openmotor_window=app.window)

    # Exibe apenas a janela principal do MotorLab.
    window.show()

    sys.exit(app.exec())
