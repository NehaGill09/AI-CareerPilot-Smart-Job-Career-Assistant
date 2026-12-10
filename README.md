# AI CareerPilot

A full-stack career companion for resume feedback, curated job matching, cover-letter drafting, interview preparation, and personal application tracking.

## Stack
- Frontend: Next.js 14 App Router, React, TypeScript
- API: Python, FastAPI, Pydantic
- Persistence: SQLAlchemy with SQLite by default (configure PostgreSQL through DATABASE_URL)
- Authentication: signed JWT access tokens and scrypt password hashing
- Optional AI: OpenAI-compatible Chat Completions API; provider key stays on the backend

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

Open http://localhost:3000. Account creation and the personal workspace are at http://localhost:3000/account. API docs are at http://localhost:8000/docs.

## Features
- Create an account and sign in with a signed bearer token.
- Store a resume profile, saved jobs, and an application tracker in the configured database.
- Update application status across Interested, Applied, Interviewing, Offer, and Rejected.
- Analyze resume sections and skill keywords, with optional AI coaching feedback.
- Match skills against curated sample roles with explainable matched/missing skills.
- Generate cover letters and interview questions with an optional AI provider and deterministic template fallbacks.
- Responsive dashboard and account workspace.

## Configuration
- NEXT_PUBLIC_API_URL: API base URL (default http://localhost:8000)
- DATABASE_URL: SQLAlchemy database URL (default SQLite file)
- SECRET_KEY: long, random secret used to sign JWTs; replace before running outside local development
- ACCESS_TOKEN_HOURS: access token lifetime (default 24)
- CORS_ORIGINS: comma-separated allowed browser origins
- AI_API_KEY: optional provider key; never put this in a NEXT_PUBLIC variable
- AI_BASE_URL: provider API base URL (default https://api.openai.com/v1)
- AI_MODEL: model name supported by your provider (default gpt-4o-mini)

## Notes and production checklist
- Without AI_API_KEY, the app uses keyword-based resume analysis and template-based writing/interview fallbacks. With a compatible provider configured, it adds AI-generated coaching and writing.
- The bundled job catalogue is illustrative sample data, not live vacancies.
- Resume scoring is a coaching aid, not an ATS guarantee or hiring decision.
- Before public production use, add database migrations, email verification, password reset, rate limiting, CSRF protections appropriate to the deployment, audit logging, monitoring, backups, and a documented privacy/retention policy. Use HTTPS and a strong secret key. Review applicable privacy requirements before storing resumes.
