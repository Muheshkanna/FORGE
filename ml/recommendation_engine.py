from ml.feature_extractor import TOPIC_DIFFICULTY

# What to suggest when a topic is identified as weak
TOPIC_SUGGESTIONS = {
    "Variables & Naming":           "Practice declaring and naming variables clearly. Try small exercises on assignment statements.",
    "Code Structure & Syntax":      "Review Python syntax rules. Focus on colons, parentheses, and proper indentation.",
    "Data Types & Conversions":     "Study Python's built-in types (str, int, float, list). Practice casting with str(), int(), float().",
    "Arithmetic & Logic":           "Work on arithmetic operators and logical conditions. Always check denominators before dividing.",
    "Lists & Sequences":            "Study list indexing and slicing. Remember Python lists are zero-indexed.",
    "Dictionaries & Data Structures": "Practice accessing dict keys safely. Use dict.get() to avoid KeyErrors.",
    "Object-Oriented Programming":  "Review classes, objects, and attributes. Practice defining __init__ methods.",
    "Modules & Imports":            "Ensure required packages are installed. Check module names for typos.",
    "Program Flow & Logic":         "Trace through your code step by step. Use print() to debug program state.",
    "Loops & Iteration":            "Review for and while loop syntax. Be careful of infinite loops and off-by-one errors.",
    "Functions & Recursion":        "Study function definitions, parameters, and return values. Add a base case to recursive functions.",
    "File Handling":                "Check file paths carefully. Use context managers (with open(...)) for safe file access.",
    "General Programming":          "Review the fundamentals: variables, conditions, loops, and functions.",
}

def _clamp(value: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, value))

def generate_recommendations(features: dict) -> list[dict]:
    """
    Analyses extracted features and returns a ranked list of weak topic recommendations.
    Each item: { topic, confidence, suggestion, error_count }
    """
    topic_difficulty_scores = features.get("topic_difficulty_scores", {})
    topic_counts            = features.get("topic_counts", {})
    error_ratio             = features.get("error_ratio", 0.0)
    repetition_score        = features.get("repetition_score", 0.0)
    total_errors            = features.get("total_errors", 0)

    if not topic_difficulty_scores or total_errors == 0:
        return []

    max_score = max(topic_difficulty_scores.values(), default=1)
    recommendations = []

    for topic, raw_score in topic_difficulty_scores.items():
        count = topic_counts.get(topic, 0)

        # Normalise to 0–70 base confidence
        base_confidence = (raw_score / max_score) * 70.0

        # Boost if user repeatedly makes the same mistake
        repetition_boost = repetition_score * 15.0

        # Boost proportional to how error-heavy overall sessions are
        ratio_boost = error_ratio * 15.0

        confidence = _clamp(base_confidence + repetition_boost + ratio_boost)

        recommendations.append({
            "topic":       topic,
            "confidence":  round(confidence, 1),
            "suggestion":  TOPIC_SUGGESTIONS.get(topic, "Practice more exercises in this area."),
            "error_count": count,
        })

    # Sort by confidence descending, then by error_count as a tiebreaker
    recommendations.sort(key=lambda r: (r["confidence"], r["error_count"]), reverse=True)
    return recommendations


def get_next_learning_area(recommendations: list[dict]) -> str:
    """Returns the single highest-priority topic the user should study next."""
    if not recommendations:
        return "Keep coding! Not enough data yet to make a recommendation."
    top = recommendations[0]
    return f"{top['topic']} (confidence: {top['confidence']}%)"
