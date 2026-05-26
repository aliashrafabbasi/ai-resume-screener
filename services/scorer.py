from sklearn.metrics.pairwise import (
    cosine_similarity
)


def calculate_similarity(
    resume_embedding,
    jd_embedding
):

    similarity = cosine_similarity(
        [resume_embedding],
        [jd_embedding]
    )[0][0]

    return round(
        float(similarity * 100),
        2
    )


def calculate_skill_match_score(
    resume_skills,
    jd_skills
):

    if not jd_skills:
        return 0

    matched = set(
        skill.lower()
        for skill in resume_skills
    ).intersection(
        set(
            skill.lower()
            for skill in jd_skills
        )
    )

    score = (
        len(matched)
        / len(jd_skills)
    ) * 100

    return round(score, 2)


def get_missing_skills(
    resume_skills,
    jd_skills
):

    resume_set = set(
        skill.lower()
        for skill in resume_skills
    )

    jd_set = set(
        skill.lower()
        for skill in jd_skills
    )

    missing = list(jd_set - resume_set)

    matched = list(jd_set.intersection(
        resume_set
    ))

    return {
        "matched_skills": matched,
        "missing_skills": missing
    }


def calculate_overall_score(
    semantic_score,
    skill_score
):

    overall = (
        semantic_score * 0.6
        +
        skill_score * 0.4
    )

    return round(overall, 2)