from groq import Groq
import os
from dotenv import load_dotenv

from services.json_cleaner import (
    clean_json_response
)
from utils.config import GROQ_MODEL

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MIN_REQUIRED_SKILLS = 6

ROLE_SKILL_HINTS = {
    "devops": [
        "docker", "kubernetes", "linux",
        "ci/cd", "aws", "terraform",
        "monitoring", "networking"
    ],
    "backend": [
        "python", "fastapi", "postgresql",
        "docker", "rest apis", "sql"
    ],
    "frontend": [
        "javascript", "typescript", "react",
        "html", "css", "rest apis"
    ],
    "full stack": [
        "javascript", "react", "nodejs",
        "python", "postgresql", "docker"
    ],
    "data": [
        "python", "sql", "pandas",
        "machine learning", "postgresql"
    ],
    "ai": [
        "python", "machine learning",
        "langchain", "llms", "fastapi"
    ],
}


def _detect_role_family(role: str) -> str | None:

    role_lower = role.lower()

    for family in ROLE_SKILL_HINTS:
        if family in role_lower:
            return family

    return None


def _enrich_skills(
    skills: list[str],
    role: str,
    job_description: str
) -> list[str]:

    jd_lower = job_description.lower()
    merged = list(skills)

    family = _detect_role_family(role)

    if family:
        for hint in ROLE_SKILL_HINTS[family]:
            if (
                hint in jd_lower
                or hint.replace("/", " ") in jd_lower
            ):
                merged.append(hint)

    if len(merged) < MIN_REQUIRED_SKILLS and family:
        for hint in ROLE_SKILL_HINTS[family]:
            merged.append(hint)

    deduped = list(dict.fromkeys(
        skill.strip().lower()
        for skill in merged
        if skill and skill.strip()
    ))

    return deduped[:12]


def analyze_job_role(job_description):

    prompt = f"""
Analyze this job description for ATS screening.

Job Description:
{job_description}

Return ONLY valid JSON:
{{
    "role": "specific job title",
    "required_skills": ["skill1", "skill2"]
}}

Rules:
- required_skills must contain 6 to 12 items
- Use specific technology names: python, fastapi, docker, kubernetes, aws
- Include every skill explicitly mentioned in the job description
- Also include standard skills commonly required for the job title
- Never use vague categories like "Programming Languages" or "Database Management"
- Return every skill in lowercase
- No markdown, no explanation
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You extract complete job requirements. "
                    "Always return at least 6 specific skills."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.0
    )

    content = response.choices[0].message.content

    cleaned = clean_json_response(content)

    role = cleaned.get("role", "Unknown")

    skills = [
        skill.strip().lower()
        for skill in cleaned.get(
            "required_skills",
            []
        )
        if skill and skill.strip()
    ]

    skills = _enrich_skills(
        skills,
        role,
        job_description
    )

    return {
        "role": role,
        "required_skills": skills
    }
