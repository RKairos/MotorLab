
"""Inicialização do OpenMotor original dentro do MotorLab."""

import importlib.util
import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication


OPENMOTOR_ROOT = Path(__file__).resolve().parents[1] / "external" / "openMotor"


def create_openmotor_application():
    """Cria a aplicação Qt original do OpenMotor."""

    if QApplication.instance() is not None:
        raise RuntimeError("A aplicação Qt já foi inicializada.")

    if getattr(sys, "frozen", False):
        from external.openMotor import app as bundled
        return _start(bundled)

    source = OPENMOTOR_ROOT / "app.py"

    if not source.is_file():
        raise FileNotFoundError(
            f"OpenMotor não encontrado em: {OPENMOTOR_ROOT}"
        )

    # Permite importar motorlib, uilib e mathlib originais.
    if str(OPENMOTOR_ROOT) not in sys.path:
        sys.path.insert(0, str(OPENMOTOR_ROOT))

    # Carrega o app.py do OpenMotor sem confundi-lo
    # com o app.py do MotorLab.
    spec = importlib.util.spec_from_file_location(
        "_motorlab_openmotor_bootstrap",
        source,
    )

    if spec is None or spec.loader is None:
        raise ImportError("Não foi possível carregar o OpenMotor.")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return _start(module)


def _start(module):
    # O OpenMotor usa sys.argv[0] para localizar seu ícone.
    original_argv0 = sys.argv[0]
    openmotor_entry = str(OPENMOTOR_ROOT / "main.py")

    try:
        sys.argv[0] = openmotor_entry
        app = module.App([openmotor_entry])
    finally:
        sys.argv[0] = original_argv0

    return app
