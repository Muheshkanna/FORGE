import os
import socket
from dotenv import load_dotenv

load_dotenv()  # reads e:\FORGE\.env automatically

_MODEL_NAME = "gemini-2.5-flash"
_API_KEY     = os.getenv("GEMINI_API_KEY", "")

def is_online(host: str = "8.8.8.8", port: int = 53, timeout: float = 2.0) -> bool:
    """Quick TCP probe to check internet connectivity."""
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
        return True
    except OSError:
        return False

def is_configured() -> bool:
    """Returns True if an API key is present."""
    return bool(_API_KEY)

def ask(prompt: str) -> str:
    """
    Sends a prompt to Gemini and returns the text response.
    Raises RuntimeError with a user-friendly message on any failure.
    """
    if not is_configured():
        raise RuntimeError(
            "No GEMINI_API_KEY found.\n\n"
            "1. Get a free key at https://aistudio.google.com\n"
            "2. Create a file called .env in your Forge folder\n"
            "3. Add this line:  GEMINI_API_KEY=your_key_here"
        )
    if not is_online():
        raise RuntimeError("AI is unavailable offline. Please connect to the internet.")

    try:
        import google.generativeai as genai  # deferred import — avoids crash if not installed
        genai.configure(api_key=_API_KEY)
        model    = genai.GenerativeModel(_MODEL_NAME)
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as exc:
        raise RuntimeError(f"Gemini API error: {exc}") from exc
