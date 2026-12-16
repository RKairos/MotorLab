"""Auditoria Windows de navegação e renderização com dados inertes."""
import ctypes
import gc
import json
import unittest
from PyQt6.QtCore import QEvent, QPoint, Qt
from PyQt6.QtWidgets import (QApplication, QComboBox, QDialog, QLabel, QMenuBar, QMessageBox,
                             QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from PyQt6.QtTest import QTest
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from motorLab.presentation import DialogPresenter
from tests.check_windows import click, check, capture
from tests.test_files import FileChecks


def snapshot(cycle):
    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    gc.collect()
    # PROCESS_MEMORY_COUNTERS contém dois DWORD seguidos de oito SIZE_T.
    class Memory(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_uint32), ("faults", ctypes.c_uint32),
                    ("peak", ctypes.c_size_t), ("working", ctypes.c_size_t),
                    ("extra", ctypes.c_size_t * 6)]
    data = Memory()
    data.cb = ctypes.sizeof(data)
    process = ctypes.c_void_p(-1)
    check(ctypes.windll.psapi.GetProcessMemoryInfo(process, ctypes.byref(data), data.cb), "memória")
    widgets = QApplication.allWidgets()
    return dict(cycle=cycle, working_bytes=data.working, peak_bytes=data.peak,
                widgets=len(widgets), dialogs=sum(isinstance(w, QDialog) for w in widgets))


def panel(window, folder):
    widget = QWidget(window, Qt.WindowType.Window)
    widget.setWindowTitle("Validação de interface")
    layout = QVBoxLayout(widget)
    bar = QMenuBar()
    layout.setMenuBar(bar)
    menu = bar.addMenu("Exibir")
    sub = menu.addMenu("Amostras")
    action = sub.addAction("Série B")
    combo = QComboBox()
    combo.addItems(["Série A", "Série B"])
    action.triggered.connect(lambda: combo.setCurrentIndex(1))
    layout.addWidget(combo)
    table = QTableWidget(4, 2)
    table.setHorizontalHeaderLabels(["Índice", "Valor sintético"])
    table.setMaximumHeight(160)
    table.horizontalHeader().setStretchLastSection(True)
    layout.addWidget(table)
    canvas = FigureCanvasQTAgg(Figure(figsize=(5, 2.5), tight_layout=True))
    axis = canvas.figure.subplots()
    layout.addWidget(canvas)
    data = [[1, 4, 2, 5], [2, 1, 6, 3]]
    def update(index):
        axis.clear()
        axis.plot(range(4), data[index], marker="o", color="#007a91")
        axis.set_title("Amostras sintéticas")
        for row, value in enumerate(data[index]):
            for col, number in enumerate((row, value)):
                table.setItem(row, col, QTableWidgetItem(str(number)))
        canvas.draw()
    combo.currentIndexChanged.connect(update)
    update(0)
    button = QPushButton("Abrir janela de teste")
    layout.addWidget(button)
    dialog = QDialog()
    dialog.setWindowTitle("Auditoria")
    box = QVBoxLayout(dialog)
    box.addWidget(QLabel("Amostra inerte"))
    close = QPushButton("Fechar")
    close.clicked.connect(dialog.reject)
    box.addWidget(close)
    presenter = DialogPresenter(widget, dialog, dialog.show)
    button.clicked.connect(presenter.open)
    widget.resize(580, 570)
    widget.show()
    widget.activateWindow()
    check(QTest.qWaitForWindowActive(widget, 3000), "foco inicial")
    before = canvas.grab().toImage()
    click(bar, bar.actionGeometry(menu.menuAction()).center())
    check(menu.isVisible(), "menu")
    click(menu, menu.actionGeometry(sub.menuAction()).center())
    QTest.qWait(300)
    check(sub.isVisible(), "submenu")
    check(abs(sub.frameGeometry().left() - menu.frameGeometry().right()) < 15 or
          abs(menu.frameGeometry().left() - sub.frameGeometry().right()) < 15, "posição do submenu")
    click(sub, sub.actionGeometry(action).center())
    check(combo.currentIndex() == 1 and not sub.isVisible(), "ação do submenu")
    check([int(table.item(i, 1).text()) for i in range(4)] == data[1], "tabela")
    check(list(axis.lines[0].get_ydata()) == data[1] and before != canvas.grab().toImage(), "gráfico")
    click(table.viewport(), table.visualItemRect(table.item(2, 1)).center())
    check(table.currentRow() == 2, "seleção da linha")
    check(widget.grab().save(str(folder / "amostras.png")), "captura")
    for icon, title in [(QMessageBox.Icon.Information, "Mensagem"), (QMessageBox.Icon.Warning, "Alerta")]:
        msg = QMessageBox(icon, title, "Dados de teste. Nenhuma operação será executada.",
                          QMessageBox.StandardButton.Ok, widget)
        msg.show()
        QTest.qWait(180)
        check(msg.isVisible() and msg.icon() == icon and msg.windowTitle() == title, title)
        capture(widget, msg, folder / (title + ".png"))
        click(msg.button(QMessageBox.StandardButton.Ok))
        check(not msg.isVisible(), "mensagem aberta")
        msg.deleteLater()
    return widget, combo, button, presenter, close


def run(window, folder, log):
    app = QApplication.instance()
    app.setQuitOnLastWindowClosed(False)
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(FileChecks))
    check(result.wasSuccessful(), "arquivos")
    check(window.openmotor_window is not None, "teste requer integração")
    window.resize(1120, 680)
    window.activateWindow()
    QTest.qWait(250)
    tabs = window.centralWidget()
    bar = tabs.tabBar()
    widget, combo, button, presenter, close = panel(window, folder)
    history = []
    for n in range(1, 31):
        widget.hide()
        window.activateWindow()
        check(QTest.qWaitForWindowActive(window, 3000), f"foco da janela {n}")
        if n in (1, 11, 21):
            window.dock.setVisible(n != 11)
            window.resize(1080 + n * 10, 620 + n * 5)
        index = n % 3
        click(bar, bar.tabRect(index).center())
        check(tabs.currentIndex() == index and window.pages[index].isVisible(), n)
        check(window.dock.isVisible() == (n <= 10 or n > 20), "Projeto")
        widget.show()
        widget.raise_()
        widget.activateWindow()
        check(QTest.qWaitForWindowActive(widget, 3000), f"foco antes do clique {n}")
        click(button)
        dialog = presenter.dialog
        check(dialog.isVisible(), f"diálogo não exibido {n}")
        check(QTest.qWaitForWindowActive(dialog, 3000), f"diálogo sem foco {n}")
        check(widget.findChildren(QDialog) == [dialog], "diálogo duplicado")
        click(close)
        check(not dialog.isVisible(), "fechamento de diálogo")
        click(combo, QPoint(combo.width() - 9, combo.height() // 2))
        for _ in range(20):
            if app.activePopupWidget():
                break
            QTest.qWait(30)
        popup = app.activePopupWidget()
        check(popup is not None and popup is combo.view().window(), "lista")
        check(abs(popup.frameGeometry().x() - widget.mapToGlobal(combo.mapTo(widget, QPoint())).x()) <= 2,
              "alinhamento")
        QTest.keyClick(popup, Qt.Key.Key_Escape)
        QTest.qWait(70)
        check(not popup.isVisible() and not app.activePopupWidget(), "fechamento da lista")
        sample = snapshot(n)
        history.append(sample)
        print(json.dumps(sample), file=log, flush=True)
    for i in (0, 1, 2):
        samples = history[6+i::3]
        check(len({s["dialogs"] for s in samples}) == 1, "contagem de diálogos")
        check(samples[-1]["widgets"] <= samples[0]["widgets"] + 2, "crescimento de widgets")
    widget.close()
    check(window.close(), "encerramento")
