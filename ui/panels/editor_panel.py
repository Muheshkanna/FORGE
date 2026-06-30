from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QFileDialog, QMessageBox, QLabel
)
from PySide6.QtCore import Qt, Signal
from ui.editor.code_editor import CodeEditor

class EditorPanel(QWidget):
    selected_code_changed = Signal(str)
    run_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.current_file_path = None

        toolbar_layout = QHBoxLayout()
        toolbar_layout.setContentsMargins(5, 5, 5, 5)

        # Open Button
        self.open_button = QPushButton("📂 Open", self)
        self.open_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.open_button.setStyleSheet(self._secondary_btn_style())
        self.open_button.clicked.connect(self._on_open_clicked)

        # Save Button
        self.save_button = QPushButton("💾 Save", self)
        self.save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_button.setStyleSheet(self._secondary_btn_style())
        self.save_button.clicked.connect(self._on_save_clicked)

        # File Label
        self.file_label = QLabel("Untitled", self)
        self.file_label.setStyleSheet("color: #858585; font-style: italic; padding-left: 10px;")

        self.run_button = QPushButton("▶ Run Code", self)
        self.run_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.run_button.setStyleSheet("""
            QPushButton {
                background-color: #0E639C;
                color: white;
                border: none;
                padding: 5px 15px;
                border-radius: 3px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1177BB; }
            QPushButton:pressed { background-color: #094771; }
        """)
        self.run_button.clicked.connect(self._on_run_clicked)

        toolbar_layout.addWidget(self.open_button)
        toolbar_layout.addWidget(self.save_button)
        toolbar_layout.addWidget(self.file_label)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.run_button)

        layout.addLayout(toolbar_layout)

        # Editor
        self.editor = CodeEditor(self)
        # Connect selection changes to emit signal
        self.editor.selectionChanged.connect(self._emit_selected_code)
        layout.addWidget(self.editor)
        
        self.setStyleSheet("background-color: #1E1E1E; color: #D4D4D4; border: 1px solid #3C3C3C;")

    def _emit_selected_code(self):
        """Emit the currently selected code via the signal."""
        self.selected_code_changed.emit(self.get_selected_code())
    def _on_run_clicked(self):
        code = self.editor.toPlainText()
        self.run_requested.emit(code)
    def get_selected_code(self) -> str:
        """Return the currently selected code from the editor.
        If no selection, returns an empty string.
        """
        cursor = self.editor.textCursor()
        if not cursor.hasSelection():
            return ""
        # Qt uses U+2029 as line separator in selectedText()
        return cursor.selectedText().replace("\u2029", "\n")

    def _secondary_btn_style(self):
        return """
            QPushButton {
                background-color: #3C3C3C; color: #D4D4D4; border: none;
                padding: 5px 10px; border-radius: 3px; font-weight: bold;
            }
            QPushButton:hover { background-color: #555555; }
            QPushButton:pressed { background-color: #2D2D2D; }
        """

    def _on_open_clicked(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Python File", "", "Python Files (*.py);;All Files (*)")
        if path:
            self.load_file(path)

    def _on_save_clicked(self):
        if self.current_file_path:
            self._write_file(self.current_file_path)
        else:
            path, _ = QFileDialog.getSaveFileName(self, "Save Python File", "", "Python Files (*.py);;All Files (*)")
            if path:
                self.current_file_path = path
                self._write_file(path)

    def load_file(self, filepath: str):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.editor.setPlainText(content)
            self.current_file_path = filepath
            self.file_label.setText(filepath)
        except Exception as e:
            QMessageBox.critical(self, "Error Opening File", f"Could not open {filepath}:\n{str(e)}")

    def _write_file(self, filepath: str):
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(self.editor.toPlainText())
            self.file_label.setText(filepath)
            # Optional: show a small success indication
        except Exception as e:
            QMessageBox.critical(self, "Error Saving File", f"Could not save {filepath}:\n{str(e)}")
