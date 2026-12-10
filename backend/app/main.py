from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
import jwt

from .ai import generate_text
from .analyzer import analyze_resume
from .catalog import JOBS
from .config import settings
from .db import Base, engine, get_db
from .models import Application, SavedJob, User
from .schemas import (AnalyzeRequest, ApplicationRequest, CoverLetterRequest,
                     LoginRequest, MatchRequest, RegisterRequest,
                     ResumeProfileRequest, SavedJobRequest)
from .security import create_access_token, hash_password, verify_password

Base.metadata.create_all(bind=engine)
app = FastAPI(title="AI CareerPilot API", version="0.2.0", description="Career companion API")
origins = [item.strip() for item in settings.cors_origins.split(",") if item.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
bearer = HTTPBearer(auto_error=False)
VALID_STATUSES = {"Interested", "Applied", "Interviewing", "Offer", "Rejected"}

def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)) -> User:
    if not credentials:
        raise HTTPException(status_code=401, detail="Sign in to access your career workspace.")
    try:
        payload = jwt.decode(credentials.credentials, settings.secret_key, algorithms=["HS256"])
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Your session is invalid or expired.")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Account not found.")
    return user

def user_payload(user: User):
    return {"id": user.id, "email": user.email, "full_name": user.full_name}

def auth_payload(user: User):
    return {"access_token": create_access_token(user.id), "token_type": "bearer", "user": user_payload(user)}

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "careerpilot-api", "ai_enabled": bool(settings.ai_api_key)}

@app.post("/api/auth/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = User(email=email, full_name=payload.full_name.strip(), password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return auth_payload(user)

@app.post("/api/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")
    return auth_payload(user)

@app.get("/api/auth/me")
def me(user: User = Depends(current_user)):
    return {"user": user_payload(user)}

@app.get("/api/profile")
def get_profile(user: User = Depends(current_user)):
    return {"resume_text": user.resume_text}

@app.put("/api/profile")
def save_profile(payload: ResumeProfileRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    user.resume_text = payload.resume_text
    db.commit()
    return {"saved": True}

@app.get("/api/jobs")
def list_jobs():
    return {"jobs": JOBS}

@app.post("/api/analyze")
async def analyze(payload: AnalyzeRequest):
    result = analyze_resume(payload.resume_text)
    ai_review = await generate_text(
        "You are a careful career coach. Give practical, evidence-based resume feedback. Do not infer facts absent from the resume.",
        "Review this resume and return 3 concise strengths and 3 prioritized improvements. Do not assign a hiring score.\n\n" + payload.resume_text[:18000],
    )
    result["ai_review"] = ai_review
    result["analysis_mode"] = "ai-assisted" if ai_review else "keyword-based"
    return result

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
async def cover_letter(payload: CoverLetterRequest):
    skills = ", ".join(payload.skills[:8]) or "my relevant skills and experience"
    experience = payload.experience.strip() or "I am eager to contribute, learn quickly, and deliver thoughtful work."
    fallback = (f"Dear Hiring Team at {payload.company},\n\n"
                f"I am excited to apply for the {payload.role} position. My background includes {skills}. "
                f"{experience}\n\n"
                f"I would welcome the opportunity to discuss how I can contribute to your team. "
                f"Thank you for your time and consideration.\n\nSincerely,\n{payload.full_name}")
    draft = await generate_text(
        "Write a truthful, specific, professional cover letter. Never invent qualifications, employers, metrics, or achievements. Use only supplied facts.",
        f"Candidate: {payload.full_name}\nRole: {payload.role}\nCompany: {payload.company}\nSkills: {skills}\nExperience: {experience}\nWrite a concise cover letter.",
    )
    return {"draft": draft or fallback, "generation_mode": "ai" if draft else "template"}

@app.get("/api/interview/{role}")
async def interview_questions(role: str):
    clean = role.strip()[:100] or "your target role"
    generated = await generate_text(
        "You are an interview coach. Return exactly five concise interview questions as a numbered list.",
        f"Create five useful interview practice questions for this role: {clean}",
    )
    questions = [line.strip().lstrip("0123456789. -") for line in (generated or "").splitlines() if line.strip()] if generated else []
    if len(questions) < 3:
        questions = [
            f"What interests you about working as a {clean}?",
            "Tell me about a project where you solved a difficult problem.",
            "How do you prioritize work when deadlines compete?",
            "Describe a time you received feedback and how you used it.",
            "What would you like to learn in your first 90 days?",
        ]
    return {"role": clean, "questions": questions[:5], "generation_mode": "ai" if generated else "template"}

@app.get("/api/saved-jobs")
def list_saved_jobs(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(SavedJob).where(SavedJob.user_id == user.id).order_by(SavedJob.created_at.desc())).all()
    return {"saved_jobs": [{"id": x.id, "job_id": x.job_id, "title": x.job_title, "company": x.company, "location": x.location} for x in rows]}

@app.post("/api/saved-jobs", status_code=201)
def save_job(payload: SavedJobRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    row = SavedJob(user_id=user.id, job_id=payload.job_id, job_title=payload.job_title, company=payload.company, location=payload.location)
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This job is already saved.")
    db.refresh(row)
    return {"id": row.id, "saved": True}

@app.delete("/api/saved-jobs/{saved_id}", status_code=204)
def remove_saved_job(saved_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    row = db.scalar(select(SavedJob).where(SavedJob.id == saved_id, SavedJob.user_id == user.id))
    if not row:
        raise HTTPException(status_code=404, detail="Saved job not found.")
    db.delete(row)
    db.commit()

@app.get("/api/applications")
def list_applications(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Application).where(Application.user_id == user.id).order_by(Application.applied_on.desc())).all()
    return {"applications": [{"id": x.id, "job_title": x.job_title, "company": x.company, "status": x.status, "notes": x.notes, "applied_on": x.applied_on.isoformat()} for x in rows]}

@app.post("/api/applications", status_code=201)
def create_application(payload: ApplicationRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    row = Application(user_id=user.id, job_title=payload.job_title, company=payload.company, status=payload.status, notes=payload.notes)
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "created": True}

@app.patch("/api/applications/{application_id}")
def update_application(application_id: int, payload: ApplicationRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    row = db.scalar(select(Application).where(Application.id == application_id, Application.user_id == user.id))
    if not row:
        raise HTTPException(status_code=404, detail="Application not found.")
    row.job_title, row.company, row.status, row.notes = payload.job_title, payload.company, payload.status, payload.notes
    db.commit()
    return {"updated": True}

@app.delete("/api/applications/{application_id}", status_code=204)
def delete_application(application_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    row = db.scalar(select(Application).where(Application.id == application_id, Application.user_id == user.id))
    if not row:
        raise HTTPException(status_code=404, detail="Application not found.")
    db.delete(row)
    db.commit()
