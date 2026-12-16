"""Regressões de infraestrutura com documentos e preferências descartáveis."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox
from motorLab.project import load_project, new_project, save_project
from motorLab.window import MainWindow

APP = QApplication.instance() or QApplication([])


class FileChecks(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.w = MainWindow()
        self.a = self.root / "A" / "ação.json"
        self.b = self.root / "B" / "ação.json"
        for p in (self.a, self.b):
            p.parent.mkdir()
            doc = new_project()
            doc["name"] = p.parent.name
            doc["files"] = ["nota.txt"]
            (p.parent / "nota.txt").write_text(doc["name"], encoding="utf8")
            save_project(p, doc)

    def tearDown(self):
        self.w.dirty = False
        self.w.close()
        self.w.deleteLater()
        APP.processEvents()

    def open(self, path):
        with patch.object(QFileDialog, "getOpenFileName", return_value=(str(path), "")):
            self.w.open()

    def test_relative_absolute_and_isolation(self):
        w = self.w
        before = self.a.read_bytes()
        self.open(self.a)
        ref = self.a.parent / "nota.txt"
        self.assertEqual(w.pages[2].files.item(0).text(), str(ref))
        w.pages[0].add_circle()
        copy = self.root / "cópia.json"
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(copy), "")):
            self.assertTrue(w.save_as())
        self.assertEqual(load_project(copy)["files"], [str(ref)])
        self.open(self.b)
        self.assertFalse(w.pages[0].items)
        self.assertEqual(w.project["name"], "B")
        self.assertEqual(w.project["files"], [str(self.b.parent / "nota.txt")])
        self.open(copy)
        self.assertEqual(len(w.pages[0].items), 1)
        self.assertEqual(self.a.read_bytes(), before)
        self.assertEqual(ref.read_text(encoding="utf8"), "A")

    def test_cancel_and_errors(self):
        w = self.w
        self.open(self.a)
        w.name.setText("Pendente")
        initial = w.project.copy()
        before = self.a.read_bytes()
        self.open("")
        with patch.object(QFileDialog, "getSaveFileName", return_value=("", "")):
            self.assertFalse(w.save_as())
        with patch.object(QMessageBox, "warning") as warning:
            self.open(self.root / "ausente.json")
            self.b.write_text("{", encoding="utf8")
            self.open(self.b)
            with patch("motorLab.project.os.replace", side_effect=PermissionError("teste")):
                self.assertFalse(w.save())
            self.assertEqual(warning.call_count, 3)
        self.assertEqual(w.project, initial)
        self.assertEqual(w.path, self.a)
        self.assertTrue(w.dirty)
        self.assertEqual(before, self.a.read_bytes())
        self.assertFalse(list(self.a.parent.glob(".motorlab-*.tmp")))

    def test_ui_preferences(self):
        path = str(self.root / "ui.ini")
        def make():
            return MainWindow(settings=QSettings(path, QSettings.Format.IniFormat))
        w = make()
        w.show()
        w.dock.hide()
        grain = w.pages[0]
        grain.step.setValue(2.75)
        grain.grid.setChecked(False)
        grain.snap.setChecked(False)
        w.name.setText("Privado")
        with patch.object(w, "may_discard", return_value=False):
            self.assertFalse(w.close())
        self.assertFalse(Path(path).exists())
        w.dirty = False
        self.assertTrue(w.close())
        self.assertNotIn("Privado", Path(path).read_text(encoding="utf8"))
        other = make()
        other.show()
        APP.processEvents()
        self.assertFalse(other.dock.isVisible())
        canvas = other.pages[0].canvas
        self.assertFalse(canvas.show_grid or canvas.snap)
        self.assertEqual(canvas.grid_step, 2.75)
        other.close()
        w.deleteLater()
        other.deleteLater()
