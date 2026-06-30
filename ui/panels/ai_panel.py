from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QTextEdit, QPushButton, QLineEdit, QFrame,
    QApplication
)
from PySide6.QtCore import Qt, Signal, QThread, QObject
from PySide6.QtGui import QFont

import ai.ai_client as ai_client
from ai.context_manager import AIContext
from ai import prompt_builder
from ai.response_formatter import format_response
import re


class _AIWorker(QObject):
    """Runs an AI request in a background thread to avoid blocking the UI."""
    finished = Signal(str)
    error    = Signal(str)

    def __init__(self, prompt: str):
        super().__init__()
        self.prompt = prompt

    def run(self):
        try:
            raw      = ai_client.ask(self.prompt)
            result   = format_response(raw)
            self.finished.emit(result)
        except RuntimeError as exc:
            self.error.emit(str(exc))


class _Bubble(QFrame):
    """A single chat message bubble."""
    def __init__(self, text: str, is_user: bool, parent=None):
        super().__init__(parent)
        align  = Qt.AlignmentFlag.AlignRight if is_user else Qt.AlignmentFlag.AlignLeft
        bg     = "#0E639C" if is_user else "#2D2D2D"
        color  = "#FFFFFF"  if is_user else "#D4D4D4"

        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border-radius: 8px;
                padding: 6px 10px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)

        label = QLabel(text, self)
        label.setWordWrap(True)
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        font = QFont("Consolas", 9)
        label.setFont(font)
        label.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        layout.addWidget(label)

        if not is_user:
            # Extract code blocks formatted by response_formatter.py
            # They look like: [PYTHON CODE]\n    line1\n    line2
            code_blocks = re.findall(r"\[.*?CODE\]\n((?:    .*\n?)+)", text)
            if code_blocks:
                clean_blocks = []
                for block in code_blocks:
                    # Remove the 4-space indentation added by formatter
                    clean_lines = [line[4:] if line.startswith("    ") else line for line in block.splitlines()]
                    clean_blocks.append("\n".join(clean_lines))
                
                btn_layout = QHBoxLayout()
                btn_layout.setContentsMargins(0, 4, 0, 0)
                btn_layout.addStretch()
                copy_btn = QPushButton("Copy Code", self)
                copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                copy_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #3C3C3C;
                        color: #D4D4D4;
                        border: none;
                        padding: 3px 8px;
                        border-radius: 3px;
                        font-size: 8pt;
                    }
                    QPushButton:hover { background-color: #555555; }
                """)
                code_text = "\n\n".join(clean_blocks).strip()
                copy_btn.clicked.connect(lambda _, ct=code_text: QApplication.clipboard().setText(ct))
                btn_layout.addWidget(copy_btn)
                layout.addLayout(btn_layout)

        # Outer wrapper to handle alignment
        self._align = align

    def alignment(self):
        return self._align


class AIPanel(QWidget):
    """Full chat-style AI assistant panel."""

    def __init__(self, context: AIContext, parent=None):
        super().__init__(parent)
        self.context   = context
        self._thread   = None
        self._worker   = None

        self.setStyleSheet("background-color: #1E1E1E;")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Offline / No-key banner ────────────────────────────────────────
        self.banner = QLabel("", self)
        self.banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.banner.setStyleSheet(
            "background-color: #5A1D1D; color: #F48771; font-size: 8pt; padding: 4px;"
        )
        self.banner.hide()
        root.addWidget(self.banner)

        # ── Header ────────────────────────────────────────────────────────
        header = QLabel("  🤖  Forge AI Assistant", self)
        header.setStyleSheet(
            "background-color: #252526; color: #D4D4D4; font-weight: bold;"
            " font-size: 10pt; padding: 6px;"
        )
        root.addWidget(header)

        # ── Quick action buttons ───────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(6, 4, 6, 4)
        btn_row.setSpacing(4)

        self.btn_explain  = self._make_action_btn("Explain Code",     "#569CD6")
        self.btn_debug    = self._make_action_btn("Debug Error",      "#F44747")
        self.btn_improve  = self._make_action_btn("Improve Code",     "#4EC9B0")

        self.btn_explain.clicked.connect(self._on_explain)
        self.btn_debug.clicked.connect(self._on_debug)
        self.btn_improve.clicked.connect(self._on_improve)

        btn_row.addWidget(self.btn_explain)
        btn_row.addWidget(self.btn_debug)
        btn_row.addWidget(self.btn_improve)
        root.addLayout(btn_row)

        # ── Divider ────────────────────────────────────────────────────────
        line = QFrame(self)
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #3C3C3C;")
        root.addWidget(line)

        # ── Chat scroll area ───────────────────────────────────────────────
        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: #1E1E1E; }")

        self.chat_container = QWidget()
        self.chat_container.setStyleSheet("background-color: #1E1E1E;")
        self.chat_layout = QVBoxLayout(self.chat_container)
        self.chat_layout.setContentsMargins(8, 8, 8, 8)
        self.chat_layout.setSpacing(8)
        self.chat_layout.addStretch()

        self.scroll.setWidget(self.chat_container)
        root.addWidget(self.scroll, 1)

        # ── Input row ──────────────────────────────────────────────────────
        input_frame = QFrame(self)
        input_frame.setStyleSheet("background-color: #252526; border-top: 1px solid #3C3C3C;")
        input_layout = QHBoxLayout(input_frame)
        input_layout.setContentsMargins(6, 6, 6, 6)
        input_layout.setSpacing(6)

        self.input_field = QLineEdit(self)
        self.input_field.setPlaceholderText("Ask the AI anything about your code…")
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: #1E1E1E;
                color: #D4D4D4;
                border: 1px solid #3C3C3C;
                border-radius: 4px;
                padding: 5px 8px;
                font-size: 9pt;
            }
        """)
        self.input_field.returnPressed.connect(self._on_send)

        self.send_btn = QPushButton("Send", self)
        self.send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: #0E639C;
                color: white;
                border: none;
                padding: 5px 12px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1177BB; }
            QPushButton:disabled { background-color: #3C3C3C; color: #555; }
        """)
        self.send_btn.clicked.connect(self._on_send)

        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.send_btn)
        root.addWidget(input_frame)

        # ── Status label ───────────────────────────────────────────────────
        self.status_label = QLabel("", self)
        self.status_label.setStyleSheet("color: #858585; font-size: 8pt; padding: 2px 8px;")
        root.addWidget(self.status_label)

        # Initial connectivity check
        self._check_availability()

    # ── Public API ───────────────────────────────────────────────────────────

    def update_context(self, context: AIContext):
        self.context = context

    # ── Quick actions ────────────────────────────────────────────────────────

    def _on_explain(self):
        prompt = prompt_builder.build_explain_prompt(self.context)
        self._dispatch("Explain selected code", prompt)

    def _on_debug(self):
        prompt = prompt_builder.build_debug_prompt(self.context)
        self._dispatch("Debug last error", prompt)

    def _on_improve(self):
        prompt = prompt_builder.build_improve_prompt(self.context)
        self._dispatch("Suggest code improvements", prompt)

    def _on_send(self):
        text = self.input_field.text().strip()
        if not text:
            return
        self.input_field.clear()
        prompt = prompt_builder.build_snippet_prompt(text, self.context)
        self._dispatch(text, prompt)

    # ── Core dispatch ────────────────────────────────────────────────────────

    def _dispatch(self, user_label: str, prompt: str):
        if not self._check_availability():
            return
        self._add_bubble(user_label, is_user=True)
        self._set_loading(True)

        self._worker = _AIWorker(prompt)
        self._thread = QThread()
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.finished.connect(self._on_ai_response)
        self._worker.error.connect(self._on_ai_error)
        self._worker.finished.connect(self._thread.quit)
        self._worker.error.connect(self._thread.quit)
        self._thread.start()

    def _on_ai_response(self, text: str):
        self._set_loading(False)
        self._add_bubble(text, is_user=False)

    def _on_ai_error(self, error: str):
        self._set_loading(False)
        self._add_bubble(f"⚠ {error}", is_user=False)

    # ── UI helpers ────────────────────────────────────────────────────────────

    def _add_bubble(self, text: str, is_user: bool):
        bubble  = _Bubble(text, is_user, self.chat_container)
        wrapper = QHBoxLayout()
        wrapper.setContentsMargins(0, 0, 0, 0)
        if is_user:
            wrapper.addStretch()
            wrapper.addWidget(bubble, 0)
        else:
            wrapper.addWidget(bubble, 0)
            wrapper.addStretch()

        # Insert before the trailing stretch
        idx = self.chat_layout.count() - 1
        self.chat_layout.insertLayout(idx, wrapper)

        # Scroll to bottom
        self.scroll.verticalScrollBar().setValue(
            self.scroll.verticalScrollBar().maximum()
        )

    def _set_loading(self, loading: bool):
        self.send_btn.setEnabled(not loading)
        self.btn_explain.setEnabled(not loading)
        self.btn_debug.setEnabled(not loading)
        self.btn_improve.setEnabled(not loading)
        self.status_label.setText("Thinking…" if loading else "")

    def _check_availability(self) -> bool:
        if not ai_client.is_configured():
            self._show_banner(
                "⚠  No API key configured. Add GEMINI_API_KEY to your .env file."
            )
            return False
        if not ai_client.is_online():
            self._show_banner("⚠  AI unavailable — no internet connection.")
            return False
        self.banner.hide()
        return True

    def _show_banner(self, msg: str):
        self.banner.setText(msg)
        self.banner.show()

    def _make_action_btn(self, label: str, color: str) -> QPushButton:
        btn = QPushButton(label, self)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {color};
                border: 1px solid {color};
                padding: 3px 8px;
                border-radius: 3px;
                font-size: 8pt;
            }}
            QPushButton:hover {{ background-color: {color}22; }}
            QPushButton:disabled {{ color: #555; border-color: #555; }}
        """)
        return btn
