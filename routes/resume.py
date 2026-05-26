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
    extract_text_from_pdf
)

from services.embeddings import (
    generate_embedding
)

from services.role_analyzer import (
    analyze_job_role
)

from services.skill_extractor import (
    extract_skills_from_text
)

from services.scorer import (
    calculate_similarity,
    calculate_skill_match_score,
    get_missing_skills,
    calculate_overall_score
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


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):

    try:

        print("JOB DESCRIPTION:")
        print(job_description)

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

        print("RESUME TEXT:")
        print(resume_text[:500])

        role_analysis = analyze_job_role(
            job_description
        )

        detected_role = role_analysis["role"]

        jd_skills = role_analysis[
            "required_skills"
        ]

        resume_skills = (
            extract_skills_from_text(
                resume_text
            )
        )

        print("JD SKILLS:")
        print(jd_skills)

        print("RESUME SKILLS:")
        print(resume_skills)

        resume_embedding = generate_embedding(
            resume_text
        )

        jd_embedding = generate_embedding(
            job_description
        )

        semantic_score = (
            calculate_similarity(
                resume_embedding,
                jd_embedding
            )
        )

        skill_score = (
            calculate_skill_match_score(
                resume_skills,
                jd_skills
            )
        )

        overall_score = (
            calculate_overall_score(
                semantic_score,
                skill_score
            )
        )

        skills_analysis = get_missing_skills(
            resume_skills,
            jd_skills
        )

        if overall_score >= 75:
            recommendation = "Excellent Match"
            decision = "Highly Recommended"

        elif overall_score >= 55:
            recommendation = "Good Match"
            decision = "Recommended"

        elif overall_score >= 40:
            recommendation = "Average Match"
            decision = "Consider"

        else:
            recommendation = "Poor Match"
            decision = "Not Recommended"

        ai_feedback = generate_feedback(
            resume_text,
            job_description
        )

        return {

            "filename":
                file.filename,

            "detected_role":
                detected_role,

            "required_skills":
                jd_skills,

            "score_breakdown": {

                "semantic_match":
                    semantic_score,

                "skills_match":
                    skill_score,

                "overall_score":
                    overall_score
            },

            "matched_skills":
                skills_analysis[
                    "matched_skills"
                ],

            "missing_skills":
                skills_analysis[
                    "missing_skills"
                ],

            "hiring_decision": {

                "recommendation":
                    recommendation,

                "decision":
                    decision
            },

            "ai_feedback":
                ai_feedback,

            "resume_preview":
                resume_text[:500]
        }

    except Exception as e:

        print("ERROR:", e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )