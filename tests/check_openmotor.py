"""Verifica se o OpenMotor pode ser importado no ambiente atual."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPENMOTOR = ROOT / "external" / "openMotor"

if not OPENMOTOR.is_dir():
    raise SystemExit("OpenMotor não encontrado em external/openMotor")

sys.path.insert(0, str(OPENMOTOR))

print("Python:", sys.version)
print("OpenMotor:", OPENMOTOR)

modules = [
    "PyQt6",
    "numpy",
    "scipy",
    "matplotlib",
    "skimage",
    "skfmm",
    "motorlib",
    "uilib.widgets.mainWindow",
]

failed = []

for module in modules:
    try:
        __import__(module)
        print(f"[OK] {module}")
    except Exception as exc:
        print(f"[ERRO] {module}: {type(exc).__name__}: {exc}")
        failed.append(module)

if failed:
    print("\nImportações com problemas:", ", ".join(failed))
    sys.exit(1)

print("\nImportações básicas concluídas.")