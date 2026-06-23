import os

from groq import Groq
from dotenv import load_dotenv

from services.json_cleaner import (
    clean_json_response
)
from utils.config import GROQ_MODEL

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def _format_analysis_markdown(
    analysis: dict,
    hiring_decision: dict
) -> str:

    strengths = analysis.get("strengths", [])
    gaps = analysis.get("gaps", [])
    strengths_text = "\n".join(
        f"- {item}" for item in strengths
    ) or "- None identified"
    gaps_text = "\n".join(
        f"- {item}" for item in gaps
    ) or "- None identified"

    recommendation = (
        analysis.get("recommendation")
        or hiring_decision.get("decision", "")
    )

    return (
        f"## Summary\n{analysis.get('summary', '').strip()}\n\n"
        f"## Strengths\n{strengths_text}\n\n"
        f"## Gaps\n{gaps_text}\n\n"
        f"## Recommendation\n{recommendation.strip()}"
    )


def generate_feedback(
    resume_profile: dict,
    job_description: str,
    detected_role: str,
    overall_score: float,
    semantic_score: float,
    skill_score: float,
    matched_skills: list[str],
    missing_skills: list[str],
    hiring_decision: dict,
    match_evidence: dict | None = None
) -> str:

    match_evidence = match_evidence or {}

    prompt = f"""
You are a senior technical recruiter.

Write a job-specific hiring analysis that is fully consistent with the scores below.

Job role: {detected_role}
Overall score: {overall_score}/100
Semantic match: {semantic_score}/100
Skills match: {skill_score}/100
Matched JD skills ({len(matched_skills)}): {matched_skills}
Missing JD skills ({len(missing_skills)}): {missing_skills}
Hiring decision: {hiring_decision.get('decision')}
Recommendation tier: {hiring_decision.get('recommendation')}
Match evidence: {match_evidence}

Job Description:
{job_description}

Candidate Profile:
{resume_profile}

Return ONLY valid JSON:
{{
    "summary": "2-3 sentences. Explain fit using the scores and role alignment.",
    "strengths": ["Evidence-based strength tied to a project or role"],
    "gaps": ["Only real missing JD requirements"],
    "recommendation": "Must align with hiring decision: {hiring_decision.get('decision')}"
}}

Rules:
- The summary must explain WHY the overall score is {overall_score}/100
- If semantic match is below 50, mention role or experience mismatch clearly
- If skills match is high but semantic match is low, explain partial fit honestly
- Do not say the candidate is a strong fit when semantic match is below 50
- Every strength must cite evidence from the candidate profile
- Gaps must only cover missing JD skills: {missing_skills}
- Do not mention skills not required by the job description
- Return valid JSON only
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You produce accurate, score-consistent hiring analysis. "
                    "Never contradict the provided scores or hiring decision."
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
    analysis = clean_json_response(content)

    if not analysis:
        return content

    return _format_analysis_markdown(
        analysis,
        hiring_decision
    )
