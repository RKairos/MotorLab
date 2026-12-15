
"""Aba que hospeda a janela original do OpenMotor."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QScrollArea,
)


class OpenMotorTab(QWidget):
    def __init__(self, openmotor_window=None):
        super().__init__()

        self.openmotor_window = openmotor_window

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.heading = QLabel()
        layout.addWidget(self.heading)

        if openmotor_window is None:
            layout.addWidget(QLabel("OpenMotor não carregado."))
            layout.addStretch()
            return

        # Remove o cabeçalho do MotorLab para preservar
        # o máximo de espaço para a interface original.
        self.heading.hide()

        # Permite visualizar toda a interface, mesmo quando
        # ela for maior do que a área disponível na aba.
        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)

        # Transforma a janela original em um widget incorporado.
        openmotor_window.hide()
        openmotor_window.setWindowFlags(Qt.WindowType.Widget)

        self.scroll.setWidget(openmotor_window)
        layout.addWidget(self.scroll)

        openmotor_window.show()

    def refresh(self, project):
        self.heading.setText("Projeto: " + project["name"])
