from PySide6.QtWidgets import QWidget, QVBoxLayout, QTreeView, QFileSystemModel
from PySide6.QtCore import Qt, Signal
import os

class SidebarPanel(QWidget):
    file_double_clicked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.model = QFileSystemModel()
        # Set root path to the workspace directory
        root_path = os.getcwd()
        self.model.setRootPath(root_path)

        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.setRootIndex(self.model.index(root_path))
        
        # Hide standard columns except for the name
        self.tree.setColumnHidden(1, True)
        self.tree.setColumnHidden(2, True)
        self.tree.setColumnHidden(3, True)
        self.tree.setHeaderHidden(True)

        self.tree.setStyleSheet("""
            QTreeView {
                background-color: #252526;
                color: #CCCCCC;
                border: none;
            }
            QTreeView::item:selected {
                background-color: #37373D;
            }
            QTreeView::item:hover {
                background-color: #2A2D2E;
            }
        """)

        self.tree.doubleClicked.connect(self._on_double_clicked)
        layout.addWidget(self.tree)

    def _on_double_clicked(self, index):
        if not self.model.isDir(index):
            file_path = self.model.filePath(index)
            self.file_double_clicked.emit(file_path)
