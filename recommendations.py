"""Supportive, non-punitive recommendations for reported concerns."""


FACTOR_RECOMMENDATIONS = {
    "Emotional exhaustion": [
        "Arrange a confidential wellbeing discussion.",
        "Discuss suitable recovery time and workload adjustments.",
        "Share available employee wellbeing support options.",
    ],
    "Mental fatigue": [
        "Encourage appropriate breaks during demanding periods.",
        "Review workload patterns and meeting schedules.",
        "Discuss recovery-friendly work scheduling.",
    ],
    "High workload": [
        "Review workload and deadlines together.",
        "Redistribute tasks where appropriate.",
        "Discuss realistic, agreed work expectations.",
    ],
    "Poor recovery": [
        "Review recovery opportunities after demanding work.",
        "Discuss reasonable breaks and time away from work.",
        "Encourage sustainable daily workload limits.",
    ],
    "Poor work-life balance": [
        "Discuss flexible scheduling where operationally possible.",
        "Review after-hours work expectations.",
        "Encourage clear and healthy work boundaries.",
    ],
    "Low motivation": [
        "Discuss current role fit and meaningful work.",
        "Agree on achievable short-term goals.",
        "Identify learning or development opportunities.",
    ],
    "Disengagement": [
        "Schedule a supportive manager check-in.",
        "Invite participation in team decisions.",
        "Review responsibilities that may need clarification.",
    ],
    "Low job satisfaction": [
        "Discuss strengths, concerns and role expectations.",
        "Identify constructive improvements within the role.",
        "Agree on specific and manageable follow-up goals.",
    ],
    "Low workplace support": [
        "Arrange a supportive manager check-in.",
        "Clarify communication and escalation channels.",
        "Identify team or peer support resources.",
    ],
    "Responsibility difficulty": [
        "Review priorities and responsibility boundaries.",
        "Offer practical role clarification or training.",
        "Check whether additional support is needed.",
    ],
}


def get_recommendations(contributing_factors):
    recommendations = []
    for factor in contributing_factors:
        recommendations.extend(FACTOR_RECOMMENDATIONS.get(factor, []))
    return list(dict.fromkeys(recommendations))
