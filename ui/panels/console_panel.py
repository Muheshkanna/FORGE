from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QLabel, QComboBox, QLineEdit
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QTextCharFormat, QColor

class ConsolePanel(QWidget):
    learn_mode_toggled = Signal(bool)
    input_submitted = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Toolbar
        toolbar_layout = QHBoxLayout()
        toolbar_layout.setContentsMargins(5, 2, 5, 2)
        
        mode_label = QLabel("Output Mode:", self)
        mode_label.setStyleSheet("color: #858585; font-weight: bold;")
        toolbar_layout.addWidget(mode_label)

        self.mode_selector = QComboBox(self)
        self.mode_selector.addItems(["Learn Mode", "Professional Mode"])
        self.mode_selector.setStyleSheet("""
            QComboBox {
                background-color: #2D2D2D;
                color: #D4D4D4;
                border: 1px solid #3C3C3C;
                padding: 2px 5px;
            }
        """)
        self.mode_selector.currentTextChanged.connect(self._on_mode_changed)
        
        toolbar_layout.addWidget(self.mode_selector)
        toolbar_layout.addStretch()
        layout.addLayout(toolbar_layout)

        # Output text area
        self.text_edit = QPlainTextEdit(self)
        self.text_edit.setReadOnly(True)
        self.text_edit.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1E1E1E;
                color: #D4D4D4;
                border: 1px solid #3C3C3C;
                font-family: Consolas, monospace;
                font-size: 10pt;
            }
        """)
        layout.addWidget(self.text_edit)

        # Input area
        input_layout = QHBoxLayout()
        input_layout.setContentsMargins(5, 5, 5, 5)
        
        prompt_label = QLabel("Input:", self)
        prompt_label.setStyleSheet("color: #858585; font-weight: bold;")
        
        self.input_field = QLineEdit(self)
        self.input_field.setPlaceholderText("Type input and press Enter...")
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: #2D2D2D;
                color: #D4D4D4;
                border: 1px solid #3C3C3C;
                padding: 3px 6px;
                border-radius: 2px;
                font-family: Consolas, monospace;
            }
            QLineEdit:focus {
                border: 1px solid #094771;
            }
        """)
        self.input_field.returnPressed.connect(self._on_input_submitted)
        
        input_layout.addWidget(prompt_label)
        input_layout.addWidget(self.input_field)
        layout.addLayout(input_layout)

    def _on_mode_changed(self, text):
        self.learn_mode_toggled.emit(text == "Learn Mode")

    def clear_output(self):
        self.text_edit.clear()

    def append_stdout(self, text: str):
        self.text_edit.moveCursor(self.text_edit.textCursor().MoveOperation.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor("#D4D4D4"))
        cursor = self.text_edit.textCursor()
        cursor.setCharFormat(fmt)
        cursor.insertText(text)
        self.text_edit.ensureCursorVisible()

    def append_stderr(self, text: str):
        self.text_edit.moveCursor(self.text_edit.textCursor().MoveOperation.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor("#F44747"))
        cursor = self.text_edit.textCursor()
        cursor.setCharFormat(fmt)
        cursor.insertText(text)
        cursor.setCharFormat(QTextCharFormat())
        self.text_edit.ensureCursorVisible()

    def _on_input_submitted(self):
        text = self.input_field.text()
        if text:
            # Echo input in green
            self.text_edit.moveCursor(self.text_edit.textCursor().MoveOperation.End)
            fmt = QTextCharFormat()
            fmt.setForeground(QColor("#4CAF50"))
            cursor = self.text_edit.textCursor()
            cursor.setCharFormat(fmt)
            cursor.insertText(f"{text}\n")
            cursor.setCharFormat(QTextCharFormat())
            self.text_edit.ensureCursorVisible()
            
            self.input_submitted.emit(text)
            self.input_field.clear()
