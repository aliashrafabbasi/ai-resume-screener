from groq import Groq
import os
from dotenv import load_dotenv

from services.json_cleaner import (
    clean_json_response
)
from utils.config import (
    GROQ_MODEL,
    MAX_RESUME_CHARS_FOR_LLM
)

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def extract_resume_profile(text: str) -> dict:

    resume_excerpt = text[:MAX_RESUME_CHARS_FOR_LLM]

    prompt = f"""
Extract a structured profile from this resume.

Resume:
{resume_excerpt}

Return ONLY valid JSON:
{{
    "candidate_title": "current or target role",
    "summary": "2 sentence professional summary",
    "experience": [
        {{
            "role": "job title",
            "company": "company name",
            "duration": "time period if available",
            "highlights": ["concrete achievement or responsibility"]
        }}
    ],
    "projects": [
        {{
            "name": "project name",
            "technologies": ["tech1", "tech2"],
            "description": "one sentence about the project"
        }}
    ],
    "skills": ["python", "fastapi", "docker"],
    "education": ["degree or certification"]
}}

Rules:
- Use only facts present in the resume
- skills must be specific technologies, lowercase, deduplicated
- include every project and work experience mentioned
- no markdown, no explanation
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You extract resume data accurately. "
                    "Never invent experience, projects, or skills."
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

    skills = [
        skill.strip().lower()
        for skill in cleaned.get("skills", [])
        if skill and skill.strip()
    ]

    cleaned["skills"] = list(dict.fromkeys(skills))

    return cleaned
