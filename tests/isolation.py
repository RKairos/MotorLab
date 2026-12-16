"""Somente em processos de diagnóstico. O perfil pessoal permanece intacto."""
import tempfile
from pathlib import Path
from unittest.mock import patch


def isolate_profile():
    folder = Path(tempfile.mkdtemp(prefix="MotorLab-test-profile-"))
    for name, subdir in (("user_data_dir", "config"), ("user_log_dir", "log")):
        path = folder / subdir
        path.mkdir()
        patch("platformdirs." + name, return_value=str(path)).start()
    return folder
