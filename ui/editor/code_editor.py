# pyrefly: ignore [missing-import]
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget
# pyrefly: ignore [missing-import]
from PySide6.QtGui import QFont, QColor, QPainter, QTextFormat
# pyrefly: ignore [missing-import]
from PySide6.QtCore import Qt, QRect, QSize

# pyrefly: ignore [unknown-name]
class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.code_editor = editor

    def sizeHint(self):
        return QSize(self.code_editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self.code_editor.line_number_area_paint_event(event)

class CodeEditor(QPlainTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.line_number_area = LineNumberArea(self)

        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)

        self.update_line_number_area_width(0)
        self.highlight_current_line()
        
        self._setup_editor()

    def _setup_editor(self):
        # Font setup
        font = QFont("Consolas", 10)
        font.setFixedPitch(True)
        # Fallbacks for other platforms if Consolas is not available
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.setFont(font)

        # Tab stop (4 spaces)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 4)

        # Dark theme
        self.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1E1E1E;
                color: #D4D4D4;
                border: none;
                selection-background-color: #264F78;
            }
        """)

    def line_number_area_width(self):
        digits = 1
        max_value = max(1, self.blockCount())
        while max_value >= 10:
            max_value /= 10
            digits += 1
        
        # Add a little padding
        space = 5 + self.fontMetrics().horizontalAdvance('9') * digits
        return space

    def update_line_number_area_width(self, _):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_line_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())

        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))

    def highlight_current_line(self):
        extra_selections = []

        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()
            line_color = QColor("#2A2D2E")
            selection.format.setBackground(line_color)
            selection.format.setProperty(QTextFormat.FullWidthSelection, True)
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            extra_selections.append(selection)

        self.setExtraSelections(extra_selections)

    def line_number_area_paint_event(self, event):
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor("#1E1E1E"))

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                painter.setPen(QColor("#858585"))
                # Draw right-aligned with some padding
                painter.drawText(0, top, self.line_number_area.width() - 5, self.fontMetrics().height(),
                                 Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, number)
            
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            block_number += 1

    def keyPressEvent(self, event):
        # Handle Tab (replace with 4 spaces)
        if event.key() == Qt.Key.Key_Tab:
            self.textCursor().insertText("    ")
            return
        
        # Handle Return for Auto-indent
        elif event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            # Get current line indentation
            cursor = self.textCursor()
            current_line = cursor.block().text()
            
            indentation = ""
            for char in current_line:
                if char in (' ', '\t'):
                    indentation += char
                else:
                    break
            
            # Insert standard return then the indent
            super().keyPressEvent(event)
            self.textCursor().insertText(indentation)
            return

        super().keyPressEvent(event)
