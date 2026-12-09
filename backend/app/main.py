from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .schemas import AnalyzeRequest, MatchRequest, CoverLetterRequest
from .analyzer import analyze_resume
from .catalog import JOBS

app = FastAPI(title="AI CareerPilot API", version="0.1.0", description="Career companion API")
origins = [item.strip() for item in settings.cors_origins.split(",") if item.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "careerpilot-api"}

@app.get("/api/jobs")
def list_jobs():
    return {"jobs": JOBS}

@app.post("/api/analyze")
def analyze(payload: AnalyzeRequest):
    return analyze_resume(payload.resume_text)

@app.post("/api/match")
def match_jobs(payload: MatchRequest):
    candidate = {s.strip().lower() for s in payload.skills if s.strip()}
    results = []
    for job in JOBS:
        required = set(job["skills"])
        matched = sorted(candidate & required)
        missing = sorted(required - candidate)
        score = round(len(matched) / max(1, len(required)) * 100)
        results.append({**job, "match_score": score, "matched_skills": matched, "missing_skills": missing})
    return {"matches": sorted(results, key=lambda item: item["match_score"], reverse=True)}

@app.post("/api/cover-letter")
def cover_letter(payload: CoverLetterRequest):
    skills = ", ".join(payload.skills[:8]) or "my relevant skills and experience"
    experience = payload.experience.strip() or "I am eager to contribute, learn quickly, and deliver thoughtful work."
    text = (f"Dear Hiring Team at {payload.company},\n\n"
            f"I am excited to apply for the {payload.role} position. My background includes {skills}. "
            f"{experience}\n\n"
            f"I would welcome the opportunity to discuss how I can contribute to your team. "
            f"Thank you for your time and consideration.\n\nSincerely,\n{payload.full_name}")
    return {"draft": text}

@app.get("/api/interview/{role}")
def interview_questions(role: str):
    clean = role.strip()[:100] or "your target role"
    return {"role": clean, "questions": [
        f"What interests you about working as a {clean}?",
        "Tell me about a project where you solved a difficult problem.",
        "How do you prioritize work when deadlines compete?",
        "Describe a time you received feedback and how you used it.",
        "What would you like to learn in your first 90 days?"
    ]}
