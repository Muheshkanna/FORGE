from typing import Any

class AppContext:
    def __init__(self):
        self.config: Any = None
        self.window: Any = None
        # Add future services here (e.g., event_bus, execution_runner, error_explainer)
