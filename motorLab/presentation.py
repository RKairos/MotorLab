"""Adaptação de janelas Qt já construídas para uma página do MotorLab."""
from PyQt6.QtCore import Qt


def mount_content(source, layout):
    """Transfere a apresentação, sem aninhar uma janela nativa já exibida."""
    source.hide()
    bar = source.menuWidget()
    content = source.takeCentralWidget()
    if bar is not None:
        bar.setParent(layout.parentWidget())
        layout.addWidget(bar)
        bar.show()
    layout.addWidget(content, 1)
    content.show()
    return content


class DialogPresenter:
    """Mantém a instância original e a ativa no monitor da janela dona."""

    def __init__(self, owner, dialog, show):
        self.owner = owner
        self.dialog = dialog
        self.show = show
        dialog.setParent(owner, dialog.windowFlags() | Qt.WindowType.Dialog)
        dialog.setMinimumSize(0, 0)

    def open(self):
        dialog = self.dialog
        if not dialog.isVisible():
            self.show()
        if dialog.isMinimized():
            dialog.showNormal()
        if not dialog.isMaximized():
            area = self.owner.screen().availableGeometry()
            dialog.resize(dialog.size().boundedTo(area.size() * 0.95))
            frame = dialog.frameGeometry()
            if dialog.screen() != self.owner.screen() or not area.contains(frame):
                frame.moveCenter(self.owner.frameGeometry().center())
                frame.moveLeft(max(area.left(), min(frame.left(), area.right() - frame.width() + 1)))
                frame.moveTop(max(area.top(), min(frame.top(), area.bottom() - frame.height() + 1)))
                dialog.move(frame.topLeft())
        dialog.raise_()
        dialog.activateWindow()
