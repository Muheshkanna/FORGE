from PySide6.QtCore import QObject, Signal
from learning.error_parser import parse_traceback
from learning.explanation_engine import get_learn_explanation, get_pro_explanation

class LearnModeController(QObject):
    explanation_ready = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_learn_mode_active = True

    def set_mode(self, is_learn_mode: bool):
        self.is_learn_mode_active = is_learn_mode

    def process_stderr(self, raw_stderr: str):
        if not raw_stderr or not raw_stderr.strip():
            return
            
        error_type, message = parse_traceback(raw_stderr)
        
        # If we couldn't parse it, just pass the raw error through
        if not error_type:
            self.explanation_ready.emit(raw_stderr)
            return

        # Always print the raw traceback first for context
        output = raw_stderr
        
        if self.is_learn_mode_active:
            output += get_learn_explanation(error_type, message)
        else:
            output += get_pro_explanation(error_type, message)
            
        self.explanation_ready.emit(output)
