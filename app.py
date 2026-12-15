
"""Ponto de entrada do MotorLab."""

import sys
import traceback
import tempfile
from PyQt6.QtWidgets import QApplication, QMessageBox
from motorLab.openmotor_runtime import OPENMOTOR_ROOT, create_openmotor_application
from motorLab.window import MainWindow


def report_error(kind, value, trace):
    # Slots do Qt não propagam exceções até o chamador do evento.
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", prefix="MotorLab-erro-",
                                         suffix=".log", delete=False) as report:
            traceback.print_exception(kind, value, trace, file=report)
            details = f"Detalhes em {report.name}"
    except OSError as error:
        details = f"{kind.__name__}: {value}\nFalha ao registrar o erro: {error}"
    QMessageBox.critical(QApplication.activeWindow(), "Erro na interface",
                         f"A ação falhou. Confira o projeto antes de salvar.\n{details}")


if __name__ == "__main__":
    integrated = getattr(sys, "frozen", False) or (OPENMOTOR_ROOT / "app.py").is_file()
    app = create_openmotor_application() if integrated else QApplication(sys.argv)
    app.setApplicationName("MotorLab")

    testing = sys.argv[1:] == ["--test-ui"]
    if not testing:
        sys.excepthook = report_error
    # Incorpora a janela do OpenMotor na aba 2.
    window = MainWindow(openmotor_window=getattr(app, "window", None))

    # Exibe apenas a janela principal do MotorLab.
    window.show()

    if testing:
        from tests.test_ui import run_packaged
        sys.exit(run_packaged(window))
    sys.exit(app.exec())
