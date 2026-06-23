import re

from sklearn.metrics.pairwise import cosine_similarity

from services.embeddings import generate_embedding


SKILL_ALIASES = {
    "rest apis": ["restful apis", "rest api"],
    "rest api": ["restful apis", "rest apis"],
    "nodejs": ["node.js", "node js"],
    "node.js": ["nodejs", "node js"],
    "postgresql": ["postgres", "psql"],
    "postgres": ["postgresql"],
    "mongodb": ["mongo"],
    "javascript": ["js"],
    "typescript": ["ts"],
    "amazon web services": ["aws"],
    "aws": ["amazon web services", "aws s3", "aws textract"],
    "llm": ["llms", "large language models"],
    "llms": ["llm", "large language models"],
    "ai": ["artificial intelligence", "generative ai"],
    "machine learning": ["ml"],
    "ml": ["machine learning"],
    "fastapi": ["fast api"],
    "react": ["react.js", "reactjs"],
    "docker": ["containerization", "containers"],
    "git": ["github", "bitbucket"],
    "github": ["git"],
}

# Prevent substring false positives like java -> javascript
CONFUSABLE_SKILLS = {
    "java": ["javascript", "typescript"],
    "go": ["django", "google", "langchain"],
    "r": ["react", "rest", "rpa", "docker", "groq"],
    "c": ["css", "css3"],
    "express": ["expression"],
}


def normalize_skill(skill: str) -> str:
    return re.sub(
        r"[^a-z0-9+#.\s-]",
        "",
        skill.lower()
    ).strip()


def _aliases(skill: str) -> list[str]:
    normalized = normalize_skill(skill)
    aliases = {normalized}

    for alias in SKILL_ALIASES.get(normalized, []):
        aliases.add(normalize_skill(alias))

    return list(aliases)


def _is_confusable_match(
    jd_skill: str,
    candidate: str
) -> bool:

    jd = normalize_skill(jd_skill)
    value = normalize_skill(candidate)

    blocked = CONFUSABLE_SKILLS.get(jd, [])

    for blocked_term in blocked:
        if (
            value == blocked_term
            or blocked_term in value.split()
        ):
            return True

    return False


def _contains_skill_token(
    text: str,
    skill: str
) -> bool:

    normalized = normalize_skill(skill)

    if len(normalized) < 2:
        return False

    for alias in _aliases(normalized):
        pattern = (
            rf"(?<![a-z0-9+#.])"
            rf"{re.escape(alias)}"
            rf"(?![a-z0-9+#.])"
        )

        if re.search(
            pattern,
            text,
            re.IGNORECASE
        ):
            return True

    return False


def _word_overlap(a: str, b: str) -> float:
    a_words = set(a.split())
    b_words = set(b.split())

    if not a_words or not b_words:
        return 0.0

    return len(a_words & b_words) / max(
        len(a_words),
        len(b_words)
    )


def fuzzy_skill_match(
    jd_skill: str,
    resume_skill: str
) -> bool:

    jd_aliases = _aliases(jd_skill)
    resume_aliases = _aliases(resume_skill)

    for jd in jd_aliases:
        for resume in resume_aliases:
            if _is_confusable_match(jd, resume):
                continue

            if jd == resume:
                return True

            if len(jd) >= 4 and len(resume) >= 4:
                if jd in resume or resume in jd:
                    return True

            if _word_overlap(jd, resume) >= 0.67:
                return True

    return False


def skill_appears_in_text(
    skill: str,
    resume_text: str
) -> bool:

    text = resume_text.lower()

    for alias in _aliases(skill):
        if _is_confusable_match(skill, alias):
            continue

        if _contains_skill_token(text, alias):
            return True

    return False


def _semantic_match(
    jd_skill: str,
    resume_skills: list[str],
    resume_text: str,
    threshold: float
) -> bool:

    if not resume_skills:
        return False

    jd_embedding = generate_embedding(jd_skill)
    best_skill = None
    best_score = 0.0

    for resume_skill in resume_skills:
        if _is_confusable_match(
            jd_skill,
            resume_skill
        ):
            continue

        resume_embedding = generate_embedding(
            resume_skill
        )

        similarity = cosine_similarity(
            [jd_embedding],
            [resume_embedding]
        )[0][0]

        if similarity > best_score:
            best_score = similarity
            best_skill = resume_skill

    if best_score < threshold:
        return False

    if skill_appears_in_text(jd_skill, resume_text):
        return True

    if best_skill and fuzzy_skill_match(
        jd_skill,
        best_skill
    ):
        return True

    return best_score >= max(threshold, 0.72)


GENERIC_SKILL_RESOLUTION = {
    "programming languages": [
        "python", "javascript", "typescript", "java",
        "c++", "golang", "php", "ruby"
    ],
    "database management": [
        "postgresql", "mongodb", "mysql", "sqlite",
        "dynamodb", "database", "sqlalchemy"
    ],
    "api design": [
        "rest apis", "restful apis", "fastapi",
        "api", "pydantic", "graphql"
    ],
    "server-side development": [
        "backend", "fastapi", "server",
        "rest apis", "microservices"
    ],
    "cloud deployment": [
        "aws", "docker", "kubernetes", "azure", "gcp",
        "cloud", "deployment"
    ],
    "ai/llm integration": [
        "langchain", "llm", "llms", "generative ai",
        "openai", "groq", "prompt engineering"
    ],
}


def _matches_generic_jd_skill(
    jd_skill: str,
    resume_skills: list[str],
    resume_text: str
) -> bool:

    hints = GENERIC_SKILL_RESOLUTION.get(
        normalize_skill(jd_skill),
        []
    )

    if not hints:
        return False

    for hint in hints:
        for resume_skill in resume_skills:
            if fuzzy_skill_match(hint, resume_skill):
                return True

        if skill_appears_in_text(hint, resume_text):
            return True

    return False


def match_skills(
    resume_skills: list[str],
    jd_skills: list[str],
    resume_text: str = "",
    semantic_threshold: float = 0.58
) -> dict:

    matched = []
    missing = []
    match_evidence = {}

    for jd_skill in jd_skills:
        found = False
        evidence = None

        for resume_skill in resume_skills:
            if fuzzy_skill_match(
                jd_skill,
                resume_skill
            ):
                matched.append(jd_skill)
                evidence = resume_skill
                found = True
                break

        if not found and skill_appears_in_text(
            jd_skill,
            resume_text
        ):
            matched.append(jd_skill)
            evidence = "found in resume text"
            found = True

        if not found and _matches_generic_jd_skill(
            jd_skill,
            resume_skills,
            resume_text
        ):
            matched.append(jd_skill)
            evidence = "related experience in resume"
            found = True

        if not found and _semantic_match(
            jd_skill,
            resume_skills,
            resume_text,
            semantic_threshold
        ):
            matched.append(jd_skill)
            evidence = "semantic match"
            found = True

        if found:
            match_evidence[jd_skill] = evidence
        else:
            missing.append(jd_skill)

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "match_evidence": match_evidence
    }


def calculate_skill_match_score(
    matched_skills: list[str],
    jd_skills: list[str]
) -> float:

    if not jd_skills:
        return 0.0

    score = (
        len(matched_skills)
        / len(jd_skills)
    ) * 100

    return round(score, 2)
