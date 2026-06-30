# Mapping from Python error types to programming topic areas
ERROR_TO_TOPIC = {
    "NameError":        "Variables & Naming",
    "SyntaxError":      "Code Structure & Syntax",
    "IndentationError": "Code Structure & Syntax",
    "TypeError":        "Data Types & Conversions",
    "ZeroDivisionError":"Arithmetic & Logic",
    "IndexError":       "Lists & Sequences",
    "KeyError":         "Dictionaries & Data Structures",
    "AttributeError":   "Object-Oriented Programming",
    "ImportError":      "Modules & Imports",
    "ModuleNotFoundError": "Modules & Imports",
    "ValueError":       "Data Types & Conversions",
    "RecursionError":   "Functions & Recursion",
    "OverflowError":    "Arithmetic & Logic",
    "RuntimeError":     "Program Flow & Logic",
    "StopIteration":    "Loops & Iteration",
    "FileNotFoundError":"File Handling",
    "PermissionError":  "File Handling",
    "OSError":          "File Handling",
    "UnknownError":     "General Programming",
}

# How difficult it is to understand each topic (1=easy, 5=hard)
TOPIC_DIFFICULTY = {
    "Variables & Naming":           1,
    "Code Structure & Syntax":      2,
    "Data Types & Conversions":     2,
    "Arithmetic & Logic":           2,
    "Lists & Sequences":            3,
    "Dictionaries & Data Structures": 3,
    "Object-Oriented Programming":  5,
    "Modules & Imports":            2,
    "Program Flow & Logic":         3,
    "Loops & Iteration":            3,
    "Functions & Recursion":        4,
    "File Handling":                3,
    "General Programming":          1,
}

def extract_features(stats: dict) -> dict:
    """
    Converts raw tracker stats into a structured feature set for the ML engine.
    """
    total_runs   = max(stats.get("total_runs", 0), 1)  # avoid division by zero
    total_errors = stats.get("total_errors", 0)
    error_types  = stats.get("error_types", {})

    # --- Core ratios ---
    error_ratio = round(total_errors / total_runs, 3)

    # --- Topic aggregation ---
    # Group error counts by topic area
    topic_counts: dict[str, int] = {}
    for error_type, count in error_types.items():
        topic = ERROR_TO_TOPIC.get(error_type, "General Programming")
        topic_counts[topic] = topic_counts.get(topic, 0) + count

    # --- Repetition score (0–1) ---
    # High score = user is repeatedly making the same mistake
    max_repeat   = max(error_types.values(), default=0)
    repetition_score = round(max_repeat / total_errors, 3) if total_errors > 0 else 0.0

    # --- Difficulty score per topic (weighted by error count & topic difficulty) ---
    topic_difficulty_scores: dict[str, float] = {}
    for topic, count in topic_counts.items():
        difficulty = TOPIC_DIFFICULTY.get(topic, 2)
        topic_difficulty_scores[topic] = round(count * difficulty, 2)

    return {
        "total_runs":           total_runs,
        "total_errors":         total_errors,
        "error_ratio":          error_ratio,
        "error_types":          error_types,
        "topic_counts":         topic_counts,
        "repetition_score":     repetition_score,
        "topic_difficulty_scores": topic_difficulty_scores,
    }
