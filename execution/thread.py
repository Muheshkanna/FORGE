import sys
import subprocess
import tempfile
import os
from PySide6.QtCore import QThread, Signal

class ExecutionThread(QThread):
    stdout_emitted = Signal(str)
    stderr_emitted = Signal(str)
    execution_finished = Signal()

    def __init__(self, code: str, parent=None):
        super().__init__(parent)
        self.code = code
        self._is_running = False
        self._process = None

    def run(self):
        self._is_running = True
        
        # Write code to a temporary file
        fd, temp_path = tempfile.mkstemp(suffix=".py", text=True)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(self.code)
                
            # Execute the temporary file
            self._process = subprocess.Popen(
                [sys.executable, "-u", temp_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1, # Line buffered
                universal_newlines=True
            )
            
            # Read stdout character by character to avoid buffering issues with input()
            while True:
                char = self._process.stdout.read(1)
                if char == '' and self._process.poll() is not None:
                    break
                if char:
                    self.stdout_emitted.emit(char)
                    
            # Read any remaining stderr
            stderr_output = self._process.stderr.read()
            if stderr_output:
                self.stderr_emitted.emit(stderr_output)
                
        except Exception as e:
            self.stderr_emitted.emit(f"Execution Error: {str(e)}\n")
        finally:
            if self._process:
                self._process.stdout.close()
                self._process.stderr.close()
                
            # Clean up the temp file
            try:
                os.remove(temp_path)
            except OSError:
                pass
            
            self._is_running = False
            self.execution_finished.emit()

    def stop(self):
        if self._is_running and self._process:
            self._process.terminate()
            try:
                self._process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self._process.kill()

    def send_input(self, text: str):
        if self._is_running and self._process and self._process.stdin:
            try:
                self._process.stdin.write(text + '\n')
                self._process.stdin.flush()
            except Exception as e:
                self.stderr_emitted.emit(f"Input Error: {str(e)}\n")
