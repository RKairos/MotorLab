"""Interações Qt reproduzíveis no código e no pacote Windows."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6.QtCore import Qt, QPoint, QPointF, QTimer
from PyQt6.QtGui import QWheelEvent, QAction
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import (QApplication, QPushButton, QFileDialog, QMessageBox,
                             QPlainTextEdit, QDialogButtonBox)
from motorLab.window import MainWindow
from motorLab.project import load_project
from motorLab.geometry import number

APP = QApplication.instance() or QApplication([])
LEFT = Qt.MouseButton.LeftButton
CTRL = Qt.KeyboardModifier.ControlModifier
KEY = Qt.Key
B = QMessageBox.StandardButton


def click(widget, pos=None):
    QTest.mouseClick(widget, LEFT, pos=pos or widget.rect().center())
    APP.processEvents()


def enter(field, value):
    field.setFocus()
    field.selectAll()
    QTest.keyClicks(field, str(value))
    QTest.keyClick(field, KEY.Key_Tab)


def choose(button):
    def respond():
        box = APP.activeModalWidget()
        click(box.button(button))
    QTimer.singleShot(30, respond)


class Interface(unittest.TestCase):
    host = None

    def setUp(self):
        self.w = self.host or MainWindow()
        w = self.w
        w.show()
        w.dock.show()
        w.centralWidget().setCurrentIndex(0)
        w.activateWindow()
        w.new()
        w.resize(1150, 750)
        QTest.qWait(80)
        self.g = w.pages[0]
        self.c = self.g.canvas
        self.v = self.c.viewport()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "ação.json"

    def tearDown(self):
        self.w.dirty = False
        self.w.close()
        APP.processEvents()

    def button(self, parent, name):
        return next(b for b in parent.findChildren(QPushButton) if b.text() == name)

    def menu(self, index, text):
        bar = self.w.menuBar()
        top = bar.actions()[index]
        menu = top.menu()
        action = next(a for a in menu.actions() if a.text() == text)
        click(bar, bar.actionGeometry(top).center())
        self.assertTrue(menu.isVisible())
        click(menu, menu.actionGeometry(action).center())

    def test_files(self):
        w, p = self.w, self.path
        enter(w.name, "Teste")
        QTest.keyClicks(w.description, "notas")
        f = p.with_suffix(".txt")
        f.touch()
        remove = self.button(w.dock, "Remover referência")
        self.assertFalse(remove.isEnabled())
        with patch.object(QFileDialog, "getOpenFileNames", return_value=([str(f)] * 2, "")):
            click(self.button(w.dock, "Adicionar…"))
        self.assertEqual(w.files.count(), 1)
        click(self.g.tools[self.g.add_circle])
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(p.with_suffix("")), "")):
            self.menu(0, "Salvar como…")
        self.assertEqual(w.path, p)
        self.assertEqual(load_project(p), w.project)
        self.assertEqual(w.project["description"], "notas")
        enter(w.name, "Atualizado")
        with patch.object(QFileDialog, "getOpenFileName", return_value=(str(p), "")):
            choose(B.Save)
            QTest.keyClick(w, KEY.Key_O, CTRL)
        self.assertEqual(w.name.text(), "Atualizado")
        self.assertEqual(w.project, load_project(p))
        self.assertFalse(w.dirty)
        f.rename(f.with_suffix(".bak"))
        self.menu(0, "Novo")
        self.assertEqual(self.g.shapes(), [])
        with patch.object(QFileDialog, "getOpenFileName", return_value=(str(p), "")):
            self.menu(0, "Abrir…")
        self.assertIn("Não encontrado", w.pages[2].files.item(0).text())
        self.assertEqual(len(self.g.items), 1)
        click(w.files.viewport(), w.files.visualItemRect(w.files.item(0)).center())
        self.assertTrue(remove.isEnabled())
        click(remove)
        self.assertEqual(w.pages[2].files.count(), 0)
        self.assertTrue(f.with_suffix(".bak").exists())
        self.menu(0, "Salvar")
        self.assertFalse(w.dirty)
        self.assertTrue(w.close())
        w.show()
        w.activateWindow()
        QTest.qWait(80)
        QTest.keyClick(w, KEY.Key_N, CTRL)
        self.assertIsNone(w.path)
        with patch.object(QFileDialog, "getOpenFileName", return_value=(str(p), "")):
            QTest.keyClick(w, KEY.Key_O, CTRL)
        self.assertEqual(w.project, load_project(p))
        enter(w.name, "Final")
        QTest.keyClick(w, KEY.Key_S, CTRL)
        self.assertEqual(load_project(p)["name"], "Final")
        with patch.object(QFileDialog, "getSaveFileName", return_value=("", "")) as save:
            QTest.keyClick(w, KEY.Key_S, CTRL | Qt.KeyboardModifier.ShiftModifier)
            save.assert_called_once()
        self.menu(0, "Sair")
        self.assertFalse(w.isVisible())

    def test_cancel_discard(self):
        w = self.w
        enter(w.name, "Manter")
        choose(B.Cancel)
        QTest.keyClick(w, KEY.Key_N, CTRL)
        self.assertEqual(w.name.text(), "Manter")
        with patch.object(QFileDialog, "getSaveFileName", return_value=("", "")):
            choose(B.Save)
            self.assertFalse(w.close())
        w.activateWindow()
        QTest.qWait(60)
        choose(B.Discard)
        QTest.keyClick(w, KEY.Key_N, CTRL)
        self.assertFalse(w.dirty)
        w.activateWindow()
        QTest.qWait(60)
        QTest.keyClick(w, KEY.Key_Q, CTRL)
        self.assertFalse(w.isVisible())

    def test_close_both_documents(self):
        w = self.w
        external = Mock()
        manager = external.app.fileManager
        manager.currentVersion, manager.savedVersion = 1, 0
        enter(w.name, "Alterado")
        with patch.object(w, "openmotor_window", external):
            choose(B.Save)
            self.assertFalse(w.close())
            manager.save.assert_called_once()
            self.assertTrue(w.dirty)
            with patch.object(w, "ask_save", side_effect=[B.Discard, B.Cancel]):
                self.assertFalse(w.close())
            with patch.object(w, "ask_save", side_effect=[B.Discard, B.Discard]):
                self.assertTrue(w.close())

    def test_invalid_project(self):
        w, p = self.w, self.path
        click(self.g.tools[self.g.add_circle])
        self.assertTrue(w.write(p))
        import json
        data = load_project(p)
        data["geometry"]["shapes"][0]["x"] = 10**400
        p.write_text(json.dumps(data), encoding="utf8")
        with patch.object(QFileDialog, "getOpenFileName", return_value=(str(p), "")), \
                patch.object(QMessageBox, "warning") as warning:
            self.menu(0, "Abrir…")
            warning.assert_called_once()
        self.assertEqual(self.g.shapes()[0]["x"], 0)
        self.assertFalse(w.dirty)

    def test_geometry(self):
        g, c, v = self.g, self.c, self.v
        self.assertFalse(g.apply_button.isEnabled())
        click(g.tools[g.add_circle])
        self.assertFalse(g.vertices_button.isEnabled())
        for field, value in [(g.shape_name, "A"), (g.x, 2), (g.y, 3), (g.diameter, 26)]:
            enter(field, value)
        click(g.apply_button)
        s = g.selected()
        self.assertEqual([s[k] for k in ("name", "x", "y", "radius")], ["A", 2, 3, 13])
        click(g.tools[g.fit_shapes])
        start = c.mapFromScene(QPointF(2, -3))
        end = c.mapFromScene(QPointF(8, -9))
        QTest.mousePress(v, LEFT, pos=start)
        QTest.mouseMove(v, end, 25)
        QTest.mouseRelease(v, LEFT, pos=end)
        self.assertEqual((s["x"], s["y"]), (10, 10))
        click(v, QPoint(5, 5))
        self.assertIsNone(g.selected())
        click(g.shape_list.viewport(), g.shape_list.visualItemRect(g.shape_list.item(0)).center())
        self.assertEqual(g.selected(), s)
        click(g.delete_button)
        self.assertFalse(g.shapes())
        click(g.tools[g.fit_shapes])
        self.assertEqual(c.transform().m11(), 4)
        finish = g.tools[g.finish_polygon]
        cancel = g.tools[g.cancel_polygon]
        self.assertFalse(finish.isEnabled() or cancel.isEnabled())
        click(g.tools[g.start_polygon])
        self.assertFalse(g.tools[g.add_circle].isEnabled())
        click(cancel)
        self.assertFalse(c.drawing)
        click(g.tools[g.start_polygon])
        for x, y in [(0, 0), (30, 0), (0, 40)]:
            click(v, c.mapFromScene(QPointF(x, -y)))
        self.assertTrue(finish.isEnabled())
        QTest.keyClick(c, KEY.Key_Backspace)
        self.assertFalse(finish.isEnabled())
        click(v, c.mapFromScene(QPointF(0, -40)))
        click(finish)
        self.assertEqual(g.selected()["type"], "polygon")
        enter(g.width, 90)
        enter(g.height, 80)
        click(g.apply_button)
        self.assertEqual(g.selected()["points"][1], [45, -40])
        def invalid_vertices():
            dialog = APP.activeModalWidget()
            field = dialog.findChild(QPlainTextEdit)
            field.setPlainText("abc;1")
            buttons = dialog.findChild(QDialogButtonBox)
            click(buttons.button(QDialogButtonBox.StandardButton.Ok))
            click(buttons.button(QDialogButtonBox.StandardButton.Cancel))

        with patch.object(QMessageBox, "warning") as message:
            QTimer.singleShot(30, invalid_vertices)
            click(g.vertices_button)
            self.assertIn("X;Y", message.call_args.args[2])
        for apply in (False, True):
            def edit():
                dialog = APP.activeModalWidget()
                field = dialog.findChild(QPlainTextEdit)
                field.selectAll()
                for line in ("0;0", "10;0", "0;10"):
                    QTest.keyClicks(field, line)
                    QTest.keyClick(field, KEY.Key_Return)
                buttons = dialog.findChild(QDialogButtonBox)
                kind = QDialogButtonBox.StandardButton
                click(buttons.button(kind.Ok if apply else kind.Cancel))
            QTimer.singleShot(30, edit)
            click(g.vertices_button)
            self.assertEqual(g.selected()["points"][1], [10, 0] if apply else [45, -40])
        QTest.keyClick(c, KEY.Key_Delete)
        self.assertEqual(g.shapes(), [])

    def test_view(self):
        w, g, c, v = self.w, self.g, self.c, self.v
        for width, height in [(900, 540), (1366, 720), (1150, 750)]:
            w.resize(width, height)
            APP.processEvents()
            self.assertLessEqual(w.height(), height)
            self.assertGreater(v.width(), 100)
            for b in g.tools.values():
                self.assertGreaterEqual(b.width(), b.minimumSizeHint().width())
        self.menu(1, "Projeto")
        self.assertFalse(w.dock.isVisible())
        self.menu(1, "Projeto")
        self.assertTrue(w.dock.isVisible())
        bar = w.centralWidget().tabBar()
        for i in (1, 2, 0):
            click(bar, bar.tabRect(i).center())
            self.assertTrue(w.pages[i].isVisible())
            if i == 1 and w.openmotor_window:
                self.assertTrue(w.openmotor_window.isVisible())
        for seq in ("Ctrl+O", "Ctrl+N", "Ctrl+S", "Ctrl+Shift+S", "Ctrl+Q"):
            self.assertEqual(sum(a.shortcut().toString() == seq for a in w.findChildren(QAction)), 1, seq)
        for checkbox, attr in [(g.grid, "show_grid"), (g.snap, "snap")]:
            for enabled in (False, True):
                click(checkbox, QPoint(8, checkbox.height() // 2))
                self.assertEqual(getattr(c, attr), enabled)
        enter(g.step, 5)
        self.assertEqual(c.grid_step, 5)
        self.assertEqual(c.point(c.mapFromScene(QPointF(6, -9))), [5, 10])
        g.step.setValue(10)
        pos = v.rect().center()
        scale = c.transform().m11()
        for delta in (120, -120):
            wheel = QWheelEvent(QPointF(pos), QPointF(v.mapToGlobal(pos)), QPoint(),
                                QPoint(0, delta), Qt.MouseButton.NoButton,
                                Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
            APP.sendEvent(v, wheel)
            self.assertAlmostEqual(c.transform().m11(), scale * (1.2 if delta > 0 else 1))
        origin = c.mapToScene(pos)
        middle = Qt.MouseButton.MiddleButton
        QTest.mousePress(v, middle, pos=pos)
        QTest.mouseMove(v, pos + QPoint(40, 20), 20)
        QTest.mouseRelease(v, middle, pos=pos + QPoint(40, 20))
        self.assertNotEqual(origin, c.mapToScene(pos))
        click(g.tools[g.fit_shapes])
        self.assertLess(c.mapToScene(pos).manhattanLength(), 2)
        self.assertFalse(number(10**400))


def run_packaged(window):
    APP.setQuitOnLastWindowClosed(False)
    Interface.host = window
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Interface)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", prefix="MotorLab-",
                                     suffix=".log", delete=False) as log:
        result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1
