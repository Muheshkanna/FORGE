from ml.feature_extractor import extract_features
from ml.recommendation_engine import generate_recommendations, get_next_learning_area

class MLEngine:
    """
    Orchestrates feature extraction and recommendation generation.
    Reads only from tracker stats — no direct UI interaction.
    """

    def analyse(self, stats: dict) -> dict:
        """
        Takes raw stats from LearningTracker.get_stats() and returns
        a structured ML result dict.

        Returns:
            {
                "weak_topics": [ { topic, confidence, suggestion, error_count }, ... ],
                "next_area":   str,
                "features":    dict,  # raw extracted features (for debugging)
            }
        """
        features        = extract_features(stats)
        recommendations = generate_recommendations(features)
        next_area       = get_next_learning_area(recommendations)

        return {
            "weak_topics": recommendations,
            "next_area":   next_area,
            "features":    features,
        }
