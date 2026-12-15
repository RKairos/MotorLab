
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
            layout.addWidget(QLabel("Motor indisponível. Verifique a instalação do aplicativo."))
            layout.addStretch()
            return

        # Remove o cabeçalho do MotorLab para preservar
        # o máximo de espaço para a interface original.
        self.heading.hide()

        # Reaproveita os widgets e as conexões da janela incorporada.
        ui = openmotor_window.ui
        openmotor_window.hide()
        openmotor_window.setWindowFlags(Qt.WindowType.Widget)
        openmotor_window.setMinimumSize(0, 0)
        ui.centralwidget.setMinimumWidth(0)

        # Somente os campos e a prévia rolam. Ações e lista ficam na coluna.
        editor = ui.motorEditor
        editor.setMinimumHeight(0)
        column = ui.verticalLayoutMotorEditor
        column.removeWidget(editor)
        self.editor_scroll = self.scrollable(editor)
        column.insertWidget(0, self.editor_scroll, 1)
        editor.layout().removeItem(editor.buttons)
        column.insertLayout(1, editor.buttons)
        ui.tableWidgetGrainList.setMaximumHeight(110)
        self.editor_scroll.setMinimumHeight(90)
        self.editor_scroll.setMinimumWidth(260)

        # A largura mínima dos gráficos não deve deslocar os controles.
        ui.horizontalLayout.removeItem(ui.verticalLayoutResults)
        charts = QWidget()
        charts.setLayout(ui.verticalLayoutResults)
        ui.resultsWidget.setMinimumWidth(470)
        self.chart_scroll = self.scrollable(charts)
        ui.horizontalLayout.addWidget(self.chart_scroll, 1)
        layout.addWidget(openmotor_window)
        openmotor_window.show()

        # Diálogos sem dono eram abertos em relação à tela ou atrás da janela.
        for dialog in (openmotor_window.app.propellantManager.propMenu,
                       openmotor_window.app.preferencesManager.menu,
                       openmotor_window.aboutDialog):
            dialog.setParent(self, dialog.windowFlags())
            dialog.setMinimumSize(0, 0)
            dialog.resize(dialog.size().boundedTo(self.screen().availableGeometry().size() * 0.9))

    @staticmethod
    def scrollable(widget):
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QScrollArea.Shape.NoFrame)
        area.setWidget(widget)
        return area

    def refresh(self, project):
        self.heading.setText("Projeto: " + project["name"])
