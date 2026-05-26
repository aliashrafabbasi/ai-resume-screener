def generate_hiring_decision(
    overall_score
):

    if overall_score >= 80:

        return {
            "recommendation":
                "Strong Match",

            "decision":
                "Highly Recommended"
        }

    elif overall_score >= 60:

        return {
            "recommendation":
                "Moderate Match",

            "decision":
                "Recommended with Review"
        }

    elif overall_score >= 40:

        return {
            "recommendation":
                "Weak Match",

            "decision":
                "Consider Carefully"
        }

    else:

        return {
            "recommendation":
                "Poor Match",

            "decision":
                "Not Recommended"
        }