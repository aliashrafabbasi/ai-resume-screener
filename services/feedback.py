import os

from groq import Groq
from dotenv import load_dotenv

from utils.config import (
    GROQ_MODEL
)

load_dotenv()

client = Groq(
    api_key=os.getenv(
        "GROQ_API_KEY"
    )
)


def generate_feedback(

    resume_text,

    job_description
):

    prompt = f"""
    You are an AI recruiter.

    Analyze this candidate
    against the job requirement.

    Give:

    1. Strengths
    2. Missing skills
    3. Improvement suggestions

    JOB DESCRIPTION:
    {job_description}

    RESUME:
    {resume_text[:4000]}
    """

    response = (
        client.chat.completions.create(

            model=GROQ_MODEL,

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
    )

    return (
        response
        .choices[0]
        .message
        .content
    )