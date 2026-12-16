"""Navegação entre páginas persistentes, sem conhecer as ferramentas."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QStackedWidget, QVBoxLayout, QWidget


class CategoryPanel(QWidget):
    def __init__(self, pages):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.setContentsMargins(8, 5, 8, 0)
        label = QLabel("Categoria")
        self.selector = QComboBox()
        label.setBuddy(self.selector)
        row.addWidget(label)
        row.addWidget(self.selector)
        row.addStretch()
        layout.addLayout(row)
        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)
        for name, page in pages:
            if page is None:
                page = QLabel(f"{name} — funcionalidade futura.")
                page.setAlignment(Qt.AlignmentFlag.AlignCenter)
                page.setWordWrap(True)
            self.stack.addWidget(page)
            self.selector.addItem(name)
        self.selector.currentIndexChanged.connect(self.stack.setCurrentIndex)
