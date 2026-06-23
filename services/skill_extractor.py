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


def extract_skills_from_text(text):

    resume_excerpt = text[:MAX_RESUME_CHARS_FOR_LLM]

    prompt = f"""
Extract every technical skill from this resume.

Resume:
{resume_excerpt}

Return ONLY valid JSON in this exact format:
{{
    "skills": ["python", "fastapi", "docker"]
}}

Rules:
- Include programming languages, frameworks, databases, cloud tools, AI/ML tools, DevOps tools, and relevant platforms
- Use specific technology names, not generic categories
- Return each skill in lowercase
- Deduplicate similar entries
- Extract at least every skill mentioned in Technical Skills, Experience, and Projects sections
- No markdown, no explanation, no extra text
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1
    )

    content = response.choices[0].message.content

    cleaned = clean_json_response(content)

    skills = [
        skill.strip().lower()
        for skill in cleaned.get("skills", [])
        if skill and skill.strip()
    ]

    return list(dict.fromkeys(skills))
