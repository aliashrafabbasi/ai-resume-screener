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


def analyze_job_role(job_description):

    prompt = f"""
You are an expert ATS AI system.

Analyze this hiring requirement.

Job Description:
{job_description}

Return ONLY valid JSON.

Format:
{{
    "role": "job role name",
    "required_skills": [
        "skill1",
        "skill2"
    ]
}}

Rules:
- No explanation
- No markdown
- No extra text
- Skills should be technical + practical
- Detect role intelligently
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

    print("RAW ROLE ANALYZER RESPONSE:")
    print(content)

    cleaned = clean_json_response(content)

    return {
        "role":
            cleaned.get("role", "Unknown"),

        "required_skills":
            cleaned.get("required_skills", [])
    }