import re

def parse_traceback(stderr_text: str):
    """
    Parses a Python traceback to extract the error type and message.
    Returns (error_type, error_message) or (None, None) if parsing fails.
    """
    if not stderr_text or not stderr_text.strip():
        return None, None
        
    lines = stderr_text.strip().split('\n')
    last_line = lines[-1].strip()
    
    # Typical Python error format: "ErrorType: Error message"
    match = re.match(r"^([A-Za-z0-9_]+Error|[A-Za-z0-9_]+Exception):\s*(.*)$", last_line)
    if match:
        return match.group(1), match.group(2)
        
    # If no match, fallback to just returning the last line as message
    return "UnknownError", last_line
