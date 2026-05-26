from sklearn.metrics.pairwise import (
    cosine_similarity
)

from services.embeddings import (
    generate_embedding
)


def semantic_skill_matching(

    resume_skills,

    required_skills,

    threshold=0.60
):

    matched_skills = []

    missing_skills = []

    for required_skill in required_skills:

        required_embedding = (
            generate_embedding(
                required_skill
            )
        )

        found_match = False

        for resume_skill in resume_skills:

            resume_embedding = (
                generate_embedding(
                    resume_skill
                )
            )

            similarity = cosine_similarity(

                [required_embedding],

                [resume_embedding]

            )[0][0]

            print(
                f"{resume_skill} <-> "
                f"{required_skill} = "
                f"{similarity}"
            )

            if similarity >= threshold:

                matched_skills.append(
                    required_skill
                )

                found_match = True

                break

        if not found_match:

            missing_skills.append(
                required_skill
            )

    return {

        "matched_skills":
            list(set(matched_skills)),

        "missing_skills":
            list(set(missing_skills))
    }


def calculate_skill_match_score(

    matched_skills,

    required_skills
):

    if len(required_skills) == 0:

        return 0

    score = (

        len(matched_skills)

        /

        len(required_skills)

    ) * 100

    return round(score, 2)