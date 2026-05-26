from groq import Groq
import os
from dotenv import load_dotenv

from services.json_cleaner import (
    clean_json_response
)

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def extract_skills_from_text(text):

    prompt = f"""
Extract all technical skills from this resume.

Resume:
{text}

Return ONLY valid JSON.

Format:
{{
    "skills": [
        "python",
        "react",
        "docker"
    ]
}}

Rules:
- No markdown
- No explanation
- No extra text
- Include frameworks, tools, databases, cloud, programming languages
"""

    response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ],
    temperature=0.2
)

    content = response.choices[0].message.content

    print("RAW SKILL EXTRACTOR RESPONSE:")
    print(content)

    cleaned = clean_json_response(content)

    return cleaned.get("skills", [])