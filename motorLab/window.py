from pathlib import Path
from PyQt6.QtCore import Qt, QSettings, QByteArray
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QFormLayout,
    QLineEdit, QPlainTextEdit, QListWidget, QPushButton, QHBoxLayout, QDockWidget,
    QTabWidget, QFileDialog, QMessageBox, QLabel)
from .project import new_project, load_project, save_project
from .tabs.categories import CategoryPanel
from .tabs.grain import GrainTab
from .tabs.openmotor import OpenMotorTab
from .tabs.results import ResultsTab


class MainWindow(QMainWindow):
    def __init__(self, openmotor_window=None, settings=None):
        super().__init__()
        self.settings = settings
        self.openmotor_window = openmotor_window
        available = self.screen().availableGeometry()
        self.resize(min(1440, available.width()), min(860, available.height() - 50))
        self.project = new_project()
        self.path = None
        self.dirty = False
        self.loading = False
        tabs = QTabWidget()
        self.solid = OpenMotorTab(openmotor_window)
        self.motor = CategoryPanel([
            ("Sólido", self.solid),
            ("Híbrido", None),
            ("Líquido", None),
        ])
        self.pages = [GrainTab(), self.motor, ResultsTab()]
        for title, page in zip(("Grão", "Motor", "Foguete"), self.pages):
            tabs.addTab(page, title)
        self.pages[0].geometryChanged.connect(self.geometry_changed)
        self.setCentralWidget(tabs)
        # O botão "Quit" original do OpenMotor deve fechar
        # o MotorLab, respeitando os avisos de arquivos não salvos.
        if self.openmotor_window is not None:
            self.solid.bind_dialogs(self)
            quit_action = self.openmotor_window.ui.actionQuit
            quit_action.triggered.disconnect()
            quit_action.triggered.connect(self.close)
        self.statusBar().addPermanentWidget(QLabel("MotorLab 0.2.4"))
        self.build_project_panel()
        menu = self.menuBar().addMenu("&Arquivo")
        for title, shortcut, callback in (
            ("Novo", QKeySequence.StandardKey.New, self.new),
            ("Abrir…", QKeySequence.StandardKey.Open, self.open),
            ("Salvar", QKeySequence.StandardKey.Save, self.save),
            ("Salvar como…", QKeySequence.StandardKey.SaveAs, self.save_as),
            ("Sair", QKeySequence.StandardKey.Quit, self.close)):
            action = QAction(title, self)
            key = QKeySequence(shortcut)
            if key.isEmpty():
                key = QKeySequence({"Salvar como…": "Ctrl+Shift+S", "Sair": "Ctrl+Q"}.get(title, ""))
            action.setShortcut(key)
            if openmotor_window and not key.isEmpty():
                for other in openmotor_window.findChildren(QAction):
                    if key in other.shortcuts():
                        other.setShortcuts([s for s in other.shortcuts() if s != key])
            action.triggered.connect(lambda checked=False, fn=callback: fn())
            menu.addAction(action)
        view = self.menuBar().addMenu("Exibir")
        view.addAction(self.dock.toggleViewAction())
        self.populate()
        if self.settings is not None:
            self.restore_preferences()

    def restore_preferences(self):
        store = self.settings
        grain = self.pages[0]
        for key, control in (("grid", grain.grid), ("snap", grain.snap)):
            control.setChecked(store.value(key, True, type=bool))
        try:
            step = float(store.value("step", 10))
        except (TypeError, ValueError, OverflowError):
            step = 10
        if grain.step.minimum() <= step <= grain.step.maximum():
            grain.step.setValue(step)
        state = store.value("layout")
        if isinstance(state, QByteArray):
            self.restoreState(state, 1)

    def save_preferences(self):
        store = self.settings
        grain = self.pages[0]
        store.setValue("layout", self.saveState(1))
        store.setValue("grid", grain.grid.isChecked())
        store.setValue("snap", grain.snap.isChecked())
        store.setValue("step", grain.step.value())
        store.sync()
        if store.status() != QSettings.Status.NoError:
            QMessageBox.warning(self, "Preferências", "Não foi possível salvar as preferências da interface.")

    def build_project_panel(self):
        self.dock = QDockWidget("Projeto", self)
        self.dock.setObjectName("projectDock")
        content = QWidget()
        layout = QVBoxLayout(content)
        form = QFormLayout()
        self.name = QLineEdit()
        self.description = QPlainTextEdit()
        self.description.setPlaceholderText("Descrição e anotações do projeto")
        form.addRow("Nome", self.name)
        form.addRow("Descrição", self.description)
        layout.addLayout(form)
        layout.addWidget(QLabel("Arquivos associados"))
        self.files = QListWidget()
        layout.addWidget(self.files)
        buttons = QHBoxLayout()
        for title, fn in (("Adicionar…", self.add_files), ("Remover referência", self.remove_file)):
            button = QPushButton(title)
            button.clicked.connect(fn)
            buttons.addWidget(button)
            if fn == self.remove_file:
                button.setEnabled(False)
                self.files.currentRowChanged.connect(lambda row, target=button: target.setEnabled(row >= 0))
        layout.addLayout(buttons)
        note = QLabel("Os arquivos originais não são copiados nem apagados. As referências usam caminhos absolutos.")
        note.setWordWrap(True)
        layout.addWidget(note)
        self.dock.setWidget(content)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dock)
        self.name.textChanged.connect(self.edit_metadata)
        self.description.textChanged.connect(self.edit_metadata)

    def populate(self):
        self.loading = True
        self.name.setText(self.project["name"])
        self.description.setPlainText(self.project["description"])
        self.files.clear()
        self.files.addItems(self.project["files"])
        self.loading = False
        self.refresh()

    def refresh(self):
        for page in (self.pages[0], self.solid, self.pages[2]):
            page.refresh(self.project)
        marker = " *" if self.dirty else ""
        self.setWindowTitle(f"{self.project['name'] or 'Sem nome'}{marker} — MotorLab")
        location = str(self.path) if self.path else "Projeto ainda não salvo"
        self.statusBar().showMessage(location + (" | Alterações não salvas" if self.dirty else ""))

    def geometry_changed(self):
        self.dirty = True
        self.refresh()

    def edit_metadata(self):
        if self.loading:
            return
        self.project["name"] = self.name.text()
        self.project["description"] = self.description.toPlainText()
        self.dirty = True
        self.refresh()

    def add_files(self):
        paths, _ = QFileDialog.getOpenFileNames(self, "Associar arquivos")
        known = {Path(p) for p in self.project["files"]}
        added = []
        for path in paths:
            if Path(path) not in known:
                added.append(path)
                known.add(Path(path))
        if added:
            self.project["files"].extend(added)
            self.dirty = True
            self.populate()

    def remove_file(self):
        index = self.files.currentRow()
        if index >= 0:
            del self.project["files"][index]
            self.dirty = True
            self.populate()

    def ask_save(self, document):
        B = QMessageBox.StandardButton
        answer = QMessageBox(self)
        answer.setWindowTitle("Alterações não salvas")
        answer.setText(f"Deseja salvar as alterações em {document} antes de continuar?")
        answer.setIcon(QMessageBox.Icon.Question)
        answer.setStandardButtons(B.Save | B.Discard | B.Cancel)
        answer.button(B.Save).setText("Salvar")
        answer.button(B.Discard).setText("Descartar")
        answer.button(B.Cancel).setText("Cancelar")
        answer.setDefaultButton(B.Cancel)
        try:
            return answer.exec()
        finally:
            answer.deleteLater()

    def may_discard(self):
        if not self.dirty:
            return True
        B = QMessageBox.StandardButton
        result = self.ask_save("MotorLab")
        if result == B.Save:
            return self.save()
        return result == B.Discard

    def new(self):
        if self.may_discard():
            self.project = new_project()
            self.path = None
            self.dirty = False
            self.populate()

    def open(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Abrir projeto", "", "Projeto MotorLab (*.json)")
        if not filename:
            return
        try:
            candidate = load_project(filename)
        except (OSError, ValueError, RecursionError) as error:
            QMessageBox.warning(self, "Não foi possível abrir", str(error))
            return
        pending = self.dirty
        if self.may_discard():
            # Salvar (inclusive Salvar como) pode ter substituído o arquivo lido.
            if pending and self.path == Path(filename) and not self.dirty:
                try:
                    candidate = load_project(filename)
                except (OSError, ValueError, RecursionError) as error:
                    QMessageBox.warning(self, "Não foi possível reabrir", str(error))
                    return
            self.project = candidate
            self.path = Path(filename)
            self.dirty = False
            self.populate()

    def save(self):
        return self.write(self.path) if self.path else self.save_as()

    def save_as(self):
        initial = str(self.path) if self.path else "projeto.motorlab.json"
        filename, _ = QFileDialog.getSaveFileName(self, "Salvar projeto", initial, "Projeto MotorLab (*.json)")
        if not filename:
            return False
        if not filename.lower().endswith(".json"):
            filename += ".json"
            if Path(filename).exists():
                B = QMessageBox.StandardButton
                if QMessageBox.question(self, "Substituir arquivo?", filename, B.Yes | B.No, B.No) != B.Yes:
                    return False
        return self.write(Path(filename))

    def write(self, path):
        try:
            save_project(path, self.project)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Não foi possível salvar", str(error))
            return False
        self.path = path
        self.dirty = False
        self.refresh()
        return True

    def closeEvent(self, event):
        # Verifica alterações não salvas no OpenMotor.
        if self.openmotor_window is not None:
            file_manager = self.openmotor_window.app.fileManager

            if file_manager.savedVersion != file_manager.currentVersion:
                choice = self.ask_save("Motor")
                if choice == QMessageBox.StandardButton.Save:
                    file_manager.save()
                    if file_manager.savedVersion != file_manager.currentVersion:
                        event.ignore()
                        return
                elif choice != QMessageBox.StandardButton.Discard:
                    event.ignore()
                    return

        # Verifica alterações não salvas no MotorLab.
        if self.may_discard():
            if self.settings is not None:
                self.save_preferences()
            event.accept()
        else:
            event.ignore()
