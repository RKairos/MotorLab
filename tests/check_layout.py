"""Execute python -m tests.check_layout com as dependências da versão integrada."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def measure(folder):
    from PyQt6.QtCore import Qt, QPoint
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QPushButton
    from motorLab.openmotor_runtime import create_openmotor_application
    from motorLab.window import MainWindow

    from tests.isolation import isolate_profile
    isolate_profile()
    app = create_openmotor_application()
    window = MainWindow(app.window)
    window.show()
    scale = window.devicePixelRatioF()
    assert abs(scale - float(os.environ["MOTORLAB_DPR"])) < 0.01
    tabs = window.centralWidget()
    bar = tabs.tabBar()
    grain = window.pages[0]
    for width, height in [(1366, 768), (1920, 1080), (2560, 1440)]:
        logical = (round(width / scale), round(height / scale))
        window.resize(*logical)
        QTest.qWait(100)
        assert (window.width(), window.height()) == logical
        for index in (0, 1, 2, 0):
            QTest.mouseClick(bar, Qt.MouseButton.LeftButton, pos=bar.tabRect(index).center())
            QTest.qWait(90)
            page = tabs.currentWidget()
            assert page is window.pages[index]
            for button in window.findChildren(QPushButton):
                if not button.isVisible():
                    continue
                center = button.mapTo(window, button.rect().center())
                assert window.childAt(center) is button, (logical, button.text(), center)
                assert button.width() >= min(button.minimumSizeHint().width(), button.maximumWidth()), button.text()
            name = f"{width}x{height}-{scale:g}-{index}.png"
            assert window.grab().save(str(folder / name))
        QTest.mouseClick(grain.tools[grain.add_circle], Qt.MouseButton.LeftButton)
        assert len(grain.items) == 1
        assert grain.canvas.viewport().rect().contains(grain.canvas.mapFromScene(0, 0))
        QTest.mouseClick(grain.delete_button, Qt.MouseButton.LeftButton)
        assert not grain.items
        print(width, height, scale, "OK", flush=True)
    window.dirty = False
    window.close()


if __name__ == "__main__":
    if len(sys.argv) == 2:
        measure(Path(sys.argv[1]))
    else:
        folder = tempfile.mkdtemp(prefix="MotorLab-DPI-")
        print(folder, flush=True)
        from PyQt6.QtWidgets import QApplication
        app = QApplication([])
        native = app.primaryScreen().devicePixelRatio()
        for scale in ("1", "1.25", "1.5"):
            env = dict(os.environ, PYTHONUTF8="1", QT_QPA_PLATFORM="windows",
                       MOTORLAB_DPR=scale, QT_SCALE_FACTOR=str(float(scale) / native))
            subprocess.run([sys.executable, "-m", "tests.check_layout", folder],
                           env=env, check=True, timeout=100)
