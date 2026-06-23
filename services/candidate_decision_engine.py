def generate_hiring_decision(
    overall_score: float,
    semantic_score: float,
    skill_score: float,
    matched_count: int,
    required_count: int
) -> dict:

    if required_count == 0:
        return {
            "recommendation": "Insufficient Data",
            "decision": "Needs Review"
        }

    match_ratio = matched_count / required_count

    if semantic_score < 45:
        if skill_score >= 70 and match_ratio >= 0.5:
            return {
                "recommendation":
                    "Partial Match",

                "decision":
                    "Consider — Role Mismatch"
            }

        return {
            "recommendation":
                "Poor Match",

            "decision":
                "Not Recommended"
        }

    if (
        overall_score >= 75
        and semantic_score >= 55
        and match_ratio >= 0.7
    ):
        return {
            "recommendation":
                "Excellent Match",

            "decision":
                "Highly Recommended"
        }

    if (
        overall_score >= 55
        and semantic_score >= 45
        and match_ratio >= 0.5
    ):
        return {
            "recommendation":
                "Good Match",

            "decision":
                "Recommended"
        }

    if overall_score >= 40 and match_ratio >= 0.35:
        return {
            "recommendation":
                "Average Match",

            "decision":
                "Consider"
        }

    return {
        "recommendation":
            "Poor Match",

        "decision":
            "Not Recommended"
    }
