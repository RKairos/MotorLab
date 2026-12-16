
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
    from PyQt6.QtCore import QSettings, QTimer
    from pathlib import Path

    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    windows_test = mode in ("--test-windows", "--test-stability", "--test-startup")
    testing = mode == "--test-ui"
    integrated = getattr(sys, "frozen", False) or (OPENMOTOR_ROOT / "app.py").is_file()
    if (windows_test or testing) and integrated:
        from tests.isolation import isolate_profile
        isolate_profile()
    if windows_test:
        from PyQt6.QtCore import qInstallMessageHandler

        folder = Path(tempfile.mkdtemp(prefix="MotorLab-Windows-"))
        log = (folder / "diagnostico.log").open("w", encoding="utf8")
        errors = []

        def log_exception(kind, value, trace):
            errors.append(value)
            traceback.print_exception(kind, value, trace, file=log)
            log.flush()

        qInstallMessageHandler(lambda kind, ctx, text: print(kind.name, text, file=log, flush=True))

    app = create_openmotor_application() if integrated else QApplication(sys.argv)
    app.setApplicationName("MotorLab")

    if windows_test:
        sys.excepthook = log_exception
    elif not testing:
        sys.excepthook = report_error
    # Incorpora a janela do OpenMotor na aba 2.
    settings = None
    if not windows_test and not testing:
        settings = QSettings(QSettings.Format.IniFormat, QSettings.Scope.UserScope,
                             "MotorLab", "interface")
    window = MainWindow(openmotor_window=getattr(app, "window", None), settings=settings)

    # Exibe apenas a janela principal do MotorLab.
    window.show()

    if windows_test:
        try:
            if mode == "--test-startup":
                def finish():
                    if (not window.isVisible() or window.openmotor_window is None
                            or window.centralWidget().count() != 3 or not window.close()):
                        errors.append("Falha ao abrir ou fechar")
                        app.exit(1)
                QTimer.singleShot(350, finish)
                QTimer.singleShot(10000, lambda: app.exit(2))
                code = app.exec()
                if code:
                    errors.append(code)
                print("Saída", code, errors, file=log)
            else:
                if mode == "--test-stability":
                    from tests.check_stability import run
                else:
                    from tests.check_windows import run
                run(window, folder, log)
        except Exception:
            log_exception(*sys.exc_info())
        print("FALHA" if errors else "OK", file=log, flush=True)
        qInstallMessageHandler(None)
        sys.exit(int(bool(errors)))
    if testing:
        from tests.test_ui import run_packaged
        sys.exit(run_packaged(window))
    sys.exit(app.exec())
