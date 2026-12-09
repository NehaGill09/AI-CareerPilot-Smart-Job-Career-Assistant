# AI CareerPilot

A full-stack career companion for CV analysis, skill-based job matching, cover-letter drafting, and interview preparation.

## Stack
- Frontend: Next.js App Router, React, TypeScript
- API: Python, FastAPI, Pydantic
- Persistence: SQLite for local development (SQLAlchemy)
- Authentication: JWT-ready API foundation; add production identity provider before public deployment

## Run locally

### API
    cd backend
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env
    uvicorn app.main:app --reload --port 8000

### Web
    cd frontend
    npm install
    cp .env.example .env.local
    npm run dev

Open http://localhost:3000. API docs are at http://localhost:8000/docs.

## Current features
- Paste CV text and receive skill coverage, strengths, improvement suggestions, and an estimated profile score.
- Match a candidate profile against curated sample roles with explainable matched/missing skills.
- Generate an editable cover-letter draft from candidate and job details.
- Interview question practice based on a target role.
- Responsive dashboard with sample job data and API connectivity.

## Configuration
- NEXT_PUBLIC_API_URL: API base URL (default http://localhost:8000)
- CORS_ORIGINS: comma-separated allowed browser origins
- SECRET_KEY: replace with a long random secret outside local development

## Important
The analyzer is an assistive heuristic, not an ATS guarantee or hiring decision. Do not upload sensitive personal data to an untrusted deployment. Before production, add real user accounts, consent and retention controls, rate limiting, audit logging, database migrations, monitoring, and an AI provider with server-side secret storage. Job data in the starter is illustrative, not live vacancies.
