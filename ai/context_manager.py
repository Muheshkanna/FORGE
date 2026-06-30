from dataclasses import dataclass
from typing import List, Optional

@dataclass
class AIContext:
    """Container for data required by the AI assistant.

    MainLayout updates this object before each AI request, then passes it
    to the AIPanel. The fields are deliberately lightweight – everything is
    stored as plain strings or simple structures so the AI can be called
    synchronously from a background thread.
    """

    selected_code: str = ""
    last_error: str = ""
    is_learn_mode: bool = True
    weak_topics: List[str] = None  # Filled by the ML engine (topic names)
    # Future extensions could add `stats: dict` for raw tracker data.

    def update(
        self,
        selected_code: Optional[str] = None,
        last_error: Optional[str] = None,
        is_learn_mode: Optional[bool] = None,
        weak_topics: Optional[List[str]] = None,
    ) -> None:
        """Update only the supplied fields – unchanged ones stay as‑is."""
        if selected_code is not None:
            self.selected_code = selected_code
        if last_error is not None:
            self.last_error = last_error
        if is_learn_mode is not None:
            self.is_learn_mode = is_learn_mode
        if weak_topics is not None:
            self.weak_topics = weak_topics

    def mode_label(self) -> str:
        return "Learn Mode" if self.is_learn_mode else "Professional Mode"
