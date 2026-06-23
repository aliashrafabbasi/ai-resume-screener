from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    HTTPException
)

import os

from services.feedback import (
    generate_feedback
)

from services.parser import (
    extract_text_from_pdf,
    get_resume_preview
)

from services.embeddings import (
    generate_embedding
)

from services.role_analyzer import (
    analyze_job_role
)

from services.resume_profile import (
    extract_resume_profile
)

from services.skill_matcher import (
    match_skills,
    calculate_skill_match_score
)

from services.scorer import (
    calculate_similarity,
    calculate_overall_score,
    build_resume_embedding_text
)

from services.candidate_decision_engine import (
    generate_hiring_decision
)

from utils.config import (
    RESUME_PREVIEW_LENGTH,
    SKILL_MATCH_THRESHOLD
)

router = APIRouter(
    prefix="/resume",
    tags=["Resume"]
)

UPLOAD_DIR = "uploads"

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


def _collect_resume_skills(
    resume_profile: dict
) -> list[str]:

    skills = list(
        resume_profile.get("skills", [])
    )

    for project in resume_profile.get(
        "projects",
        []
    ):
        for tech in project.get(
            "technologies",
            []
        ):
            if tech:
                skills.append(
                    tech.strip().lower()
                )

    return list(dict.fromkeys(skills))


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):

    try:

        if not file.filename.endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files allowed"
            )

        file_path = os.path.join(
            UPLOAD_DIR,
            file.filename
        )

        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        resume_text = extract_text_from_pdf(
            file_path
        )

        if not resume_text or len(
            resume_text.strip()
        ) < 100:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Could not extract enough text "
                    "from the PDF. Try a text-based "
                    "PDF instead of a scanned image."
                )
            )

        resume_profile = extract_resume_profile(
            resume_text
        )

        role_analysis = analyze_job_role(
            job_description
        )

        detected_role = role_analysis["role"]
        jd_skills = role_analysis["required_skills"]

        resume_skills = _collect_resume_skills(
            resume_profile
        )

        skills_analysis = match_skills(
            resume_skills,
            jd_skills,
            resume_text,
            SKILL_MATCH_THRESHOLD
        )

        semantic_score = calculate_similarity(
            generate_embedding(
                build_resume_embedding_text(
                    resume_profile,
                    resume_text
                )
            ),
            generate_embedding(job_description)
        )

        skill_score = calculate_skill_match_score(
            skills_analysis["matched_skills"],
            jd_skills
        )

        overall_score = calculate_overall_score(
            semantic_score,
            skill_score,
            len(jd_skills)
        )

        hiring_decision = generate_hiring_decision(
            overall_score,
            semantic_score,
            skill_score,
            len(skills_analysis["matched_skills"]),
            len(jd_skills)
        )

        ai_feedback = generate_feedback(
            resume_profile,
            job_description,
            detected_role,
            overall_score,
            semantic_score,
            skill_score,
            skills_analysis["matched_skills"],
            skills_analysis["missing_skills"],
            hiring_decision,
            skills_analysis.get("match_evidence")
        )

        return {

            "filename":
                file.filename,

            "detected_role":
                detected_role,

            "required_skills":
                jd_skills,

            "resume_skills":
                resume_skills,

            "resume_profile":
                resume_profile,

            "score_breakdown": {

                "semantic_match":
                    semantic_score,

                "skills_match":
                    skill_score,

                "overall_score":
                    overall_score
            },

            "matched_skills":
                skills_analysis["matched_skills"],

            "missing_skills":
                skills_analysis["missing_skills"],

            "match_evidence":
                skills_analysis.get(
                    "match_evidence",
                    {}
                ),

            "hiring_decision":
                hiring_decision,

            "ai_feedback":
                ai_feedback,

            "resume_preview":
                get_resume_preview(
                    resume_text,
                    RESUME_PREVIEW_LENGTH
                ),

            "resume_text_length":
                len(resume_text)
        }

    except HTTPException:
        raise

    except Exception as e:

        print("ERROR:", e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
