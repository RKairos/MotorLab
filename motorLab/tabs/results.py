from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QListWidget

class ResultsTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        self.heading = QLabel()
        self.heading.setWordWrap(True)
        self.heading.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.heading)
        layout.addWidget(QLabel("Arquivos associados (referências; conteúdo ainda não importado):"))
        self.files = QListWidget()
        layout.addWidget(self.files)
        layout.addWidget(QLabel("Gráficos e leitura de resultados serão implementados depois."))

    def showEvent(self, event):
        super().showEvent(event)
        if getattr(self, "_source", None) is not None:
            self.refresh(self._source, force=True)

    def refresh(self, project, force=False):
        self.heading.setText("Foguete  •  " + project["name"])
        if not force and getattr(self, "_source", None) is project and self._paths == project["files"]:
            return
        self._source = project
        self._paths = project["files"][:]
        self.files.clear()
        for path in project["files"]:
            self.files.addItem(path)
            try:
                exists = Path(path).is_file()
            except (OSError, ValueError):
                exists = False
            if not exists:
                item = self.files.item(self.files.count() - 1)
                item.setText(f"[Não encontrado] {path}")
                item.setToolTip("Remova a referência e associe o arquivo no novo local.")
