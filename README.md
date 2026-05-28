# AI Resume Screener

An intelligent resume screening API that matches candidates to job descriptions using semantic embeddings, skill extraction, and LLM-powered feedback.

Upload a PDF resume and a job description — get a scored match, hiring recommendation, and actionable AI feedback in seconds.

---

## Features

- **PDF resume parsing** — Extracts text from uploaded resumes
- **Job role analysis** — Detects the target role and required skills from the job description (Groq LLM)
- **Semantic matching** — Compares resume and JD meaning with `sentence-transformers` embeddings
- **Skill gap analysis** — Highlights matched and missing skills
- **Weighted scoring** — Combines semantic (60%) and skill (40%) match into an overall score
- **Hiring recommendations** — Tiered decisions from *Highly Recommended* to *Not Recommended*
- **AI feedback** — Personalized improvement suggestions for the candidate

---

## How it works

```mermaid
flowchart LR
    A[PDF Resume] --> B[Text Extraction]
    C[Job Description] --> D[Role & Skills Analysis]
    B --> E[Embeddings]
    C --> E
    B --> F[Resume Skills]
    D --> G[JD Skills]
    E --> H[Semantic Score]
    F --> I[Skill Score]
    G --> I
    H --> J[Overall Score]
    I --> J
    J --> K[Hiring Decision]
    B --> L[AI Feedback]
    C --> L
```

| Score range | Recommendation      | Decision              |
|-------------|---------------------|-----------------------|
| ≥ 75        | Excellent Match     | Highly Recommended    |
| ≥ 55        | Good Match          | Recommended           |
| ≥ 40        | Average Match       | Consider              |
| < 40        | Poor Match          | Not Recommended       |

---

## Tech stack

| Layer        | Technology                          |
|--------------|-------------------------------------|
| API          | FastAPI, Uvicorn                    |
| Embeddings   | Sentence Transformers (`all-MiniLM-L6-v2`) |
| ML / Math    | scikit-learn, NumPy                 |
| LLM          | Groq (`llama-3.1-8b-instant`)       |
| PDF parsing  | pypdf                               |
| Runtime      | Python 3.12, Docker                 |

---

## Prerequisites

- [Python 3.12+](https://www.python.org/downloads/) (local development)
- [Docker](https://docs.docker.com/get-docker/) & Docker Compose (containerized run)
- A [Groq API key](https://console.groq.com/) for role analysis, skill extraction, and feedback

---

## Quick start

### 1. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and set your API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 2. Run with Docker (recommended)

```bash
docker compose up --build
```

The API loads `GROQ_API_KEY` from `.env` automatically — no need to export it in the terminal.

| URL | Description |
|-----|-------------|
| http://localhost:7860 | API root |
| http://localhost:7860/docs | Interactive Swagger UI |
| http://localhost:7860/redoc | ReDoc documentation |

**Plain Docker (without Compose):**

```bash
docker build -t ai-resume-screener:latest .
docker run -p 7860:7860 --env-file .env ai-resume-screener:latest
```

### 3. Run locally

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 7860
```

---

## API usage

### `POST /resume/upload`

Upload a resume PDF and job description as `multipart/form-data`.

| Field             | Type   | Description              |
|-------------------|--------|--------------------------|
| `file`            | file   | Resume PDF               |
| `job_description` | string | Full job description text |

**Example with cURL:**

```bash
curl -X POST "http://localhost:7860/resume/upload" \
  -F "file=@/path/to/resume.pdf" \
  -F "job_description=We are hiring a Python backend developer with FastAPI, Docker, and PostgreSQL experience."
```

**Example response:**

```json
{
  "filename": "resume.pdf",
  "detected_role": "Backend Developer",
  "required_skills": ["Python", "FastAPI", "Docker", "PostgreSQL"],
  "score_breakdown": {
    "semantic_match": 72.5,
    "skills_match": 75.0,
    "overall_score": 73.5
  },
  "matched_skills": ["python", "fastapi", "docker"],
  "missing_skills": ["postgresql"],
  "hiring_decision": {
    "recommendation": "Good Match",
    "decision": "Recommended"
  },
  "ai_feedback": "...",
  "resume_preview": "..."
}
```

### `GET /`

Health-style endpoint returning a simple status message.

---

## Project structure

```
ai-resume-screener/
├── main.py                 # FastAPI app entry point
├── routes/
│   └── resume.py           # Upload & screening endpoint
├── services/
│   ├── parser.py           # PDF text extraction
│   ├── embeddings.py       # Sentence embeddings
│   ├── role_analyzer.py    # JD role & skills (Groq)
│   ├── skill_extractor.py  # Resume skills (Groq)
│   ├── scorer.py           # Similarity & scoring
│   └── feedback.py         # AI feedback (Groq)
├── utils/
│   └── config.py           # Model names & constants
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## Environment variables

| Variable        | Required | Description                    |
|-----------------|----------|--------------------------------|
| `GROQ_API_KEY`  | Yes      | API key for Groq LLM calls     |

Never commit `.env` to version control. Use `.env.example` as a template.

---

## Development notes

- Uploaded files are stored in `uploads/` (persisted via Docker volume in Compose).
- The Docker image uses CPU-only PyTorch and pre-downloads the embedding model at build time for faster cold starts.
- First local run may download the `all-MiniLM-L6-v2` model (~90 MB).

---

## License

This project is open source. Add a license file if you plan to distribute it.
