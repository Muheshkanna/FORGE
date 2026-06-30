from PySide6.QtCore import QObject, Signal
from execution.thread import ExecutionThread

class PythonExecutionEngine(QObject):
    stdout_emitted = Signal(str)
    stderr_emitted = Signal(str)
    execution_started = Signal()
    execution_finished = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_thread = None

    def run_code(self, code: str):
        if self.current_thread and self.current_thread.isRunning():
            self.stop_execution()

        self.execution_started.emit()
        
        self.current_thread = ExecutionThread(code, self)
        self.current_thread.stdout_emitted.connect(self.stdout_emitted)
        self.current_thread.stderr_emitted.connect(self.stderr_emitted)
        self.current_thread.execution_finished.connect(self._on_execution_finished)
        
        self.current_thread.start()

    def stop_execution(self):
        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.stop()
            self.current_thread.wait()

    def _on_execution_finished(self):
        self.execution_finished.emit()
        if self.current_thread:
            self.current_thread.deleteLater()
            self.current_thread = None

    def send_input(self, text: str):
        if self.current_thread:
            self.current_thread.send_input(text)
