"""Transparent, survey-based experimental burnout risk scoring."""

from collections import OrderedDict


RISK_THRESHOLDS = {"low_max": 39, "moderate_max": 69}

SURVEY_QUESTIONS = OrderedDict(
    [
        ("q1", ("Emotional exhaustion after work", "Emotional exhaustion", False)),
        ("q2", ("Mental fatigue during working hours", "Mental fatigue", False)),
        ("q3", ("Feeling overwhelmed by workload", "High workload", False)),
        ("q4", ("Difficulty recovering after work", "Poor recovery", False)),
        ("q5", ("Work interfering with personal life", "Poor work-life balance", False)),
        ("q6", ("Loss of motivation towards work", "Low motivation", False)),
        ("q7", ("Disengagement from workplace activities", "Disengagement", False)),
        ("q8", ("Overall job satisfaction", "Low job satisfaction", True)),
        ("q9", ("Feeling supported at work", "Low workplace support", True)),
        ("q10", ("Ability to manage responsibilities", "Responsibility difficulty", True)),
    ]
)

FACTOR_WEIGHTS = {
    "q1": 1.20,
    "q2": 1.10,
    "q3": 1.25,
    "q4": 1.15,
    "q5": 1.20,
    "q6": 1.10,
    "q7": 1.00,
    "q8": 1.05,
    "q9": 1.15,
    "q10": 1.00,
}


def reverse_score(value: int) -> int:
    """Reverse a 1-5 scale answer for a positively worded question."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError("Survey answers must be numeric.")
    if value < 1 or value > 5:
        raise ValueError("Survey answers must be between 1 and 5.")
    return 6 - int(value)


def normalize_response(value: int) -> float:
    """Convert a 1-5 concern score to a 0-1 scale."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError("Survey answers must be numeric.")
    if value < 1 or value > 5:
        raise ValueError("Survey answers must be between 1 and 5.")
    return (float(value) - 1.0) / 4.0


def validate_responses(responses):
    if not isinstance(responses, dict):
        raise ValueError("Survey responses must be a dictionary.")
    missing = [key for key in SURVEY_QUESTIONS if key not in responses]
    if missing:
        raise ValueError(f"Missing survey answers: {', '.join(missing)}")
    for key, value in responses.items():
        if key in SURVEY_QUESTIONS:
            if value is None:
                raise ValueError(f"No response was provided for {key}.")
            if int(value) != float(value) or int(value) not in range(1, 6):
                raise ValueError(f"Answer for {key} must be a whole number from 1 to 5.")


def calculate_burnout_score(responses):
    """Calculate an explainable 0-100 experimental score."""
    validate_responses(responses)
    concern_scores = {}
    weighted_total = 0.0
    total_weight = 0.0

    for key, (_, factor_name, positively_worded) in SURVEY_QUESTIONS.items():
        answer = int(responses[key])
        concern_answer = reverse_score(answer) if positively_worded else answer
        concern_scores[factor_name] = float(concern_answer)
        weight = FACTOR_WEIGHTS[key]
        weighted_total += normalize_response(concern_answer) * weight
        total_weight += weight

    score = round((weighted_total / total_weight) * 100)
    score = max(0, min(100, score))
    return score, concern_scores


def classify_risk(score: int) -> str:
    if score <= RISK_THRESHOLDS["low_max"]:
        return "Low"
    if score <= RISK_THRESHOLDS["moderate_max"]:
        return "Moderate"
    return "High"


def identify_contributing_factors(concern_scores, limit=3):
    ranked = sorted(concern_scores.items(), key=lambda item: item[1], reverse=True)
    return [name for name, score in ranked[:limit] if score >= 3]


def assess_burnout(responses):
    score, concern_scores = calculate_burnout_score(responses)
    factors = identify_contributing_factors(concern_scores)
    category = classify_risk(score)
    explanation = (
        f"The response pattern produced an experimental score of {score}/100, "
        f"which falls in the {category.lower()} risk category."
    )
    return {
        "score": score,
        "risk_category": category,
        "contributing_factors": factors,
        "concern_scores": concern_scores,
        "explanation": explanation,
    }
