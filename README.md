# AI Resume Screener

An intelligent resume screening API that matches candidates to job descriptions using structured profile extraction, semantic embeddings, smart skill matching, and LLM-powered feedback.

Upload a PDF resume and a job description — get a scored match, skill gap analysis, hiring recommendation, and evidence-based AI feedback.

**Live demo:** [Hugging Face Space](https://huggingface.co/spaces/aliashrafabbasi/ai-resume-screener)  
**Frontend:** [ai-resume-screener-frontend](https://github.com/aliashrafabbasi/ai-resume-screener-frontend)

---

## Features

- **Smart PDF parsing** — PyMuPDF + pypdf with text cleaning and section reordering (Profile first)
- **Structured resume profiling** — Extracts experience, projects, skills, and education via Groq LLM
- **Job role analysis** — Detects role title and 6–12 specific required skills from the JD
- **Intelligent skill matching** — Fuzzy matching, alias map, resume text search, and semantic fallback
- **Semantic matching** — Compares focused resume profile against the JD using Sentence Transformers
- **Weighted scoring** — Semantic (60%) + skills (40%) with role-mismatch awareness
- **Hiring decisions** — Considers overall score, semantic fit, and skill coverage together
- **Evidence-based AI feedback** — Structured analysis tied to scores, projects, and matched/missing skills
- **Docker ready** — CPU-only PyTorch, pre-downloaded embedding model, health checks

---

## How it works

```mermaid
flowchart TD
    A[PDF Resume] --> B[Text Extraction & Cleanup]
    B --> C[Structured Resume Profile]
    D[Job Description] --> E[Role & Skills Analysis]

    C --> F[Resume Skills]
    E --> G[JD Skills 6-12 items]
    C --> H[Focused Embedding Text]
    D --> I[JD Embedding]

    F --> J[Skill Matcher]
    G --> J
    B --> J

    H --> K[Semantic Score]
    I --> K

    J --> L[Skills Score]
    K --> M[Overall Score]
    L --> M

    M --> N[Hiring Decision]
    C --> O[AI Feedback]
    D --> O
    N --> O
    J --> O
```

### Scoring

| Component | Weight | Description |
|-----------|--------|-------------|
| Semantic match | 60% | Role and experience alignment (embeddings) |
| Skills match | 40% | Matched JD skills / total required skills |

When fewer than 4 JD skills are detected, semantic weight increases to 75% to avoid inflated scores.

### Hiring decisions

Decisions factor in **overall score**, **semantic match**, and **skill coverage** — not skills alone.

| Condition | Result |
|-----------|--------|
| Overall ≥ 75, semantic ≥ 55, ≥ 70% skills matched | Highly Recommended |
| Overall ≥ 55, semantic ≥ 45, ≥ 50% skills matched | Recommended |
| Overall ≥ 40, ≥ 35% skills matched | Consider |
| Semantic < 45 with weak role fit | Not Recommended / Role Mismatch |

---

## Tech stack

| Layer | Technology |
|-------|------------|
| API | FastAPI, Uvicorn |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) |
| LLM | Groq (`llama-3.3-70b-versatile`) |
| ML / Math | scikit-learn, NumPy |
| PDF parsing | PyMuPDF, pypdf |
| Runtime | Python 3.12, Docker |
| Frontend | React, Vite, Tailwind CSS (separate repo) |

---

## Prerequisites

- [Python 3.12+](https://www.python.org/downloads/)
- [Docker](https://docs.docker.com/get-docker/) & Docker Compose (optional)
- A [Groq API key](https://console.groq.com/)

---

## Quick start

### 1. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 2. Run locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

| URL | Description |
|-----|-------------|
| http://localhost:8000 | API root |
| http://localhost:8000/docs | Swagger UI |
| http://localhost:8000/redoc | ReDoc |

### 3. Run with Docker

```bash
docker compose up --build
```

| URL | Description |
|-----|-------------|
| http://localhost:7860 | API root |
| http://localhost:7860/docs | Swagger UI |

**Plain Docker:**

```bash
docker build -t ai-resume-screener:latest .
docker run -p 7860:7860 --env-file .env ai-resume-screener:latest
```

### 4. Run with frontend

```bash
# Terminal 1 — Backend
uvicorn main:app --reload --port 8000

# Terminal 2 — Frontend
git clone https://github.com/aliashrafabbasi/ai-resume-screener-frontend.git
cd ai-resume-screener-frontend
cp .env.example .env          # VITE_API_URL=http://localhost:8000
npm install
npm run dev
```

Open http://localhost:5173

---

## API usage

### `POST /resume/upload`

Upload a resume PDF and job description as `multipart/form-data`.

| Field | Type | Description |
|-------|------|-------------|
| `file` | file | Resume PDF |
| `job_description` | string | Full job description text |

**cURL example:**

```bash
curl -X POST "http://localhost:8000/resume/upload" \
  -F "file=@/path/to/resume.pdf" \
  -F "job_description=Backend Developer with Python, FastAPI, PostgreSQL, Docker, and REST APIs."
```

**Example response:**

```json
{
  "filename": "resume.pdf",
  "detected_role": "backend developer",
  "required_skills": ["python", "fastapi", "postgresql", "docker", "rest apis"],
  "resume_skills": ["python", "fastapi", "docker", "postgresql", "mongodb", "langchain"],
  "resume_profile": {
    "candidate_title": "AI Backend Developer",
    "summary": "...",
    "experience": [{ "role": "...", "company": "...", "highlights": ["..."] }],
    "projects": [{ "name": "...", "technologies": ["..."], "description": "..." }],
    "skills": ["python", "fastapi"],
    "education": ["..."]
  },
  "score_breakdown": {
    "semantic_match": 67.41,
    "skills_match": 80.0,
    "overall_score": 71.45
  },
  "matched_skills": ["python", "fastapi", "docker", "postgresql"],
  "missing_skills": ["rest apis"],
  "match_evidence": {
    "python": "python",
    "fastapi": "fastapi",
    "docker": "docker",
    "postgresql": "postgresql"
  },
  "hiring_decision": {
    "recommendation": "Good Match",
    "decision": "Recommended"
  },
  "ai_feedback": "## Summary\n...",
  "resume_preview": "Profile:\nResults-driven AI Backend Developer...",
  "resume_text_length": 3459
}
```

### `GET /`

Returns a health-style status message.

---

## Project structure

```
ai-resume-screener/
├── main.py                          # FastAPI app + CORS
├── routes/
│   └── resume.py                    # Upload & screening endpoint
├── services/
│   ├── parser.py                    # PDF extraction & text cleanup
│   ├── resume_profile.py            # Structured profile extraction
│   ├── role_analyzer.py             # JD role & skills (Groq)
│   ├── skill_matcher.py             # Fuzzy + semantic skill matching
│   ├── embeddings.py                # Sentence embeddings
│   ├── scorer.py                    # Semantic & overall scoring
│   ├── feedback.py                  # Evidence-based AI feedback
│   ├── candidate_decision_engine.py # Hiring decision logic
│   └── json_cleaner.py              # LLM JSON response parser
├── utils/
│   └── config.py                    # Models & constants
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | API key for Groq LLM calls |

Never commit `.env`. Use `.env.example` as a template.

---

## Deploy to Hugging Face

This repo is configured for Hugging Face Spaces deployment:

```bash
git remote add origin git@hf.co:spaces/<username>/ai-resume-screener
git push origin main
```

Set `GROQ_API_KEY` as a **Space secret** in Hugging Face settings.

The Docker image uses CPU-only PyTorch and pre-downloads the embedding model at build time.

---

## Development notes

- Uploaded files are stored in `uploads/` (Docker volume in Compose).
- CORS is enabled for the React frontend on port `5173`.
- First local run downloads the `all-MiniLM-L6-v2` model (~90 MB).
- Analysis typically takes 5–15 seconds depending on resume size and Groq API latency.
- Scores are on a **0–100** scale.

---

## License

This project is open source. Add a license file if you plan to distribute it.
