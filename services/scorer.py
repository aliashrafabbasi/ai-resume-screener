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


def build_resume_embedding_text(
    resume_profile: dict,
    resume_text: str
) -> str:

    parts = []

    title = resume_profile.get(
        "candidate_title",
        ""
    )
    summary = resume_profile.get(
        "summary",
        ""
    )
    skills = resume_profile.get(
        "skills",
        []
    )

    if title:
        parts.append(title)

    if summary:
        parts.append(summary)

    if skills:
        parts.append(
            "Skills: "
            + ", ".join(skills)
        )

    for experience in resume_profile.get(
        "experience",
        []
    ):
        role = experience.get("role", "")
        company = experience.get(
            "company",
            ""
        )
        highlights = experience.get(
            "highlights",
            []
        )

        if role:
            parts.append(
                f"Experience: {role} at {company}"
            )

        for highlight in highlights[:3]:
            parts.append(highlight)

    for project in resume_profile.get(
        "projects",
        []
    )[:4]:
        name = project.get("name", "")
        description = project.get(
            "description",
            ""
        )
        technologies = project.get(
            "technologies",
            []
        )

        if name:
            parts.append(
                f"Project: {name}"
            )

        if description:
            parts.append(description)

        if technologies:
            parts.append(
                ", ".join(technologies)
            )

    focused_text = "\n".join(parts).strip()

    if len(focused_text) >= 200:
        return focused_text[:4000]

    return resume_text[:4000]


def calculate_overall_score(
    semantic_score: float,
    skill_score: float,
    required_skill_count: int
) -> float:

    if required_skill_count < 4:
        overall = (
            semantic_score * 0.75
            +
            skill_score * 0.25
        )
    else:
        overall = (
            semantic_score * 0.6
            +
            skill_score * 0.4
        )

    return round(overall, 2)
