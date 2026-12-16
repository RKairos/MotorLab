"""Diagnóstico em janelas próprias, sem capturar a área de trabalho."""
import ctypes
import json
import os
import sys
from ctypes import wintypes

from PyQt6.QtCore import QPoint, Qt, QRect, qVersion, PYQT_VERSION_STR
from PyQt6.QtGui import QPainter, QPixmap
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import (QApplication, QComboBox, QDialog, QLabel, QMainWindow, QMenuBar,
                             QPushButton, QVBoxLayout, QWidget)
from motorLab.presentation import DialogPresenter, mount_content
from motorLab.window import MainWindow


def check(condition, detail):
    if not condition:
        raise AssertionError(detail)


def click(widget, point=None):
    QTest.mouseClick(widget, Qt.MouseButton.LeftButton, pos=point or widget.rect().center())
    QTest.qWait(140)


def capture(root, overlay, path):
    # Popups são janelas separadas. Compor apenas os dois widgets, em suas
    # posições globais reais, sem gravar outros aplicativos do monitor.
    base = QRect(root.mapToGlobal(QPoint()), root.size())
    top = QRect(overlay.mapToGlobal(QPoint()), overlay.size())
    bounds = base.united(top)
    check(bounds.width() * bounds.height() < 24000000, bounds)
    image = QPixmap(bounds.size())
    image.fill(Qt.GlobalColor.darkGray)
    with QPainter(image) as painter:
        for widget, rect in ((root, base), (overlay, top)):
            painter.drawPixmap(rect.translated(-bounds.topLeft()), widget.grab())
    check(image.save(str(path)), str(path))


def popup(root, control, action, path, log, strict=True):
    target = control.actionGeometry(action) if action else control.rect()
    point = target.center() if action else QPoint(target.right() - 9, target.center().y())
    anchor = control.mapTo(root, target.topLeft())
    expected = root.mapToGlobal(anchor)
    click(control, point)
    for _ in range(20):
        if QApplication.activePopupWidget() is not None:
            break
        QTest.qWait(30)
    panel = QApplication.activePopupWidget()
    check(panel is not None and panel.isVisible(), f"Popup ausente: {path.name}")
    try:
        bounds = panel.frameGeometry()
        gap = min(abs(bounds.top() - expected.y() - target.height()),
                  abs(bounds.bottom() + 1 - expected.y()))
        dx = bounds.x() - expected.x()
        record = dict(case=path.stem, x=expected.x(), y=expected.y(),
                      popup_x=bounds.x(), popup_y=bounds.y(), dx=dx, gap=gap)
        if sys.platform == "win32":
            # Conferência independente em pixels físicos com a API do Windows.
            user = ctypes.windll.user32
            scale = root.windowHandle().devicePixelRatio()
            pos = wintypes.POINT(round(anchor.x() * scale), round(anchor.y() * scale))
            rect = wintypes.RECT()
            check(user.ClientToScreen(int(root.winId()), ctypes.byref(pos)), "ClientToScreen")
            check(user.GetWindowRect(int(panel.winId()), ctypes.byref(rect)), "GetWindowRect")
            record["native_dx"] = rect.left - pos.x
        print(json.dumps(record), file=log, flush=True)
        if strict:
            check(abs(dx) <= 2 and gap <= 4 and abs(record.get("native_dx", 0)) <= 3, record)
            check(root.screen() == panel.screen(), record)
        capture(root, panel, path)
    finally:
        QTest.keyClick(panel, Qt.Key.Key_Escape)
        panel.hide()
        QTest.qWait(50)


def fixture(window, legacy=False):
    # Mesma sequência de criação da biblioteca: exibição antes da incorporação.
    source = QMainWindow()
    menu = source.menuBar().addMenu("Opções")
    menu.addAction("Exemplo")
    center = QWidget()
    layout = QVBoxLayout(center)
    combo = QComboBox()
    combo.setFixedWidth(220)
    combo.addItems(["Alfa", "Beta", "Gama"])
    button = QPushButton("Abrir diálogo")
    layout.addWidget(combo)
    layout.addWidget(button)
    layout.addStretch()
    source.setCentralWidget(center)
    source.show()
    QTest.qWait(80)
    page = window.solid
    host = page.layout()
    for child in page.findChildren(QLabel):
        child.hide()
    host.takeAt(host.count() - 1)  # espaçador da aba sem integração
    if legacy:
        source.hide()
        source.setWindowFlags(Qt.WindowType.Widget)
        host.addWidget(source)
        source.show()
    else:
        mount_content(source, host)
    dialog = QDialog()
    dialog.setWindowTitle("Diálogo de teste")
    QVBoxLayout(dialog).addWidget(QLabel("Dados de exemplo"))
    dialog.resize(320, 150)
    presenter = DialogPresenter(window, dialog, dialog.show)
    button.clicked.connect(presenter.open)
    return source, center, combo, button, presenter, menu.menuAction()


def measure(window, folder, log, *, dummy=False, legacy=False):
    if dummy:
        source, center, combo, button, presenter, action = fixture(window, legacy)
        bar = window.pages[1].findChild(QMenuBar)
        dialog = presenter.dialog
    else:
        ui = window.openmotor_window.ui
        bar = ui.menubar
        action = bar.actions()[0]
        combo = ui.comboBoxGrainGeometry
        button = ui.pushButtonPropEditor
        dialog = window.openmotor_window.app.propellantManager.propMenu
    folder.mkdir(exist_ok=True)
    window.show()
    window.activateWindow()
    tabs = window.centralWidget().tabBar()
    target = int(os.environ.get("MOTORLAB_QA_SCREEN", 0))
    screen = QApplication.screens()[target].availableGeometry()
    window.resize(min(1210, screen.width()-90), min(710, screen.height()-110))
    window.move(screen.topLeft() + QPoint(60, 45))
    QTest.qWait(300)
    for case in ("aberto", "fechado", "largo", "movido", "maximizado", "restaurado"):
        if case == "fechado":
            window.dock.hide()
        elif case == "largo":
            window.dock.show()
            window.resizeDocks([window.dock], [440], Qt.Orientation.Horizontal)
        elif case == "movido":
            window.move(screen.topLeft() + QPoint(165, 103))
        elif case == "maximizado":
            window.showMaximized()
        elif case == "restaurado":
            window.showNormal()
        window.activateWindow()
        QTest.qWait(350)
        for i in (2, 0, 1):
            click(tabs, tabs.tabRect(i).center())
            check(window.centralWidget().currentIndex() == i, case)
        QTest.qWait(120)
        if window.isMinimized() or not screen.contains(window.mapToGlobal(window.rect().center())):
            print("Janela fora da área durante teste, restaurando", file=log)
            if case == "maximizado":
                window.showMaximized()
            else:
                window.showNormal()
            window.activateWindow()
            QTest.qWait(450)
        check(screen.contains(window.mapToGlobal(window.rect().center())), window.frameGeometry())
        check(window.isMaximized() == (case == "maximizado"), case)
        print(case, window.frameGeometry(), window.dock.isVisible(), window.dock.width(),
              window.screen().name(), window.devicePixelRatioF(), file=log, flush=True)
        popup(window, window.motor.selector, None, folder / (case + "-categoria.png"), log)
        for index in (1, 2, 0):
            QTest.keyClick(window.motor.selector, Qt.Key.Key_Home)
            for _ in range(index):
                QTest.keyClick(window.motor.selector, Qt.Key.Key_Down)
            check(window.motor.stack.currentIndex() == index, (case, index))
        QTest.qWait(100)
        popup(window, bar, action, folder / (case + "-menu.png"), log, not legacy)
        popup(window, combo, None, folder / (case + "-lista.png"), log, not legacy)
        if legacy:
            continue
        if not dummy and case == "aberto":
            for index, item in enumerate(bar.actions()[1:], 1):
                if item.isVisible() and item.isEnabled() and item.menu():
                    popup(window, bar, item, folder / f"menu-{index}.png", log)
            popup(window, ui.comboBoxPropellant, None, folder / "lista-secundaria.png", log)
            for index, command in enumerate((ui.actionPreferences, ui.actionAboutOpenMotor), 1):
                command.trigger()
                QTest.qWait(250)
                tool = window.solid.presenters[command].dialog
                check(tool.isVisible() and tool.isActiveWindow(), command.text())
                check(tool.windowHandle().transientParent() == window.windowHandle(), command.text())
                capture(window, tool, folder / f"ferramenta-{index}.png")
                tool.hide()
                window.activateWindow()
        for mode in ("abrir", "minimizado", "fora"):
            if mode == "minimizado":
                dialog.showMinimized()
            elif mode == "fora":
                dialog.move(-5000, -5000)
            window.activateWindow()
            QTest.qWait(80)
            click(button)
            QTest.qWait(180)
            check(dialog.isVisible() and not dialog.isMinimized(), (case, mode))
            check(dialog.windowHandle().transientParent() == window.windowHandle(), "janela proprietária")
            check(dialog.screen() == window.screen() and
                  window.screen().availableGeometry().contains(dialog.frameGeometry().center()), "monitor")
            check(dialog.isActiveWindow() and QApplication.activeWindow() is dialog, "foco Qt")
            if sys.platform == "win32":
                check(ctypes.windll.user32.GetActiveWindow() == int(dialog.winId()), "janela ativa Win32")
            if mode == "fora":
                capture(window, dialog, folder / (case + "-dialogo.png"))
        dialog.hide()
        window.activateWindow()
        print(case, "dialogos OK", file=log, flush=True)
    window.hide()


def run(window, folder, log):
    print("Qt", qVersion(), "PyQt", PYQT_VERSION_STR, file=log)
    QApplication.setQuitOnLastWindowClosed(False)
    window.hide()
    fake = MainWindow()
    measure(fake, folder / "ficticio", log, dummy=True)
    if window.openmotor_window:
        measure(window, folder / "integrado", log)
