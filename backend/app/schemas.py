from pydantic import BaseModel, EmailStr, Field

class AnalyzeRequest(BaseModel):
    resume_text: str = Field(min_length=40, max_length=30000)

class MatchRequest(BaseModel):
    skills: list[str] = Field(default_factory=list)
    target_role: str = ""

class CoverLetterRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=160)
    company: str = Field(min_length=1, max_length=160)
    skills: list[str] = Field(default_factory=list)
    experience: str = Field(default="", max_length=2000)

class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=10, max_length=128)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class ResumeProfileRequest(BaseModel):
    resume_text: str = Field(max_length=30000)

class SavedJobRequest(BaseModel):
    job_id: str = Field(min_length=1, max_length=80)
    job_title: str = Field(min_length=1, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    location: str = Field(default="", max_length=200)

class ApplicationRequest(BaseModel):
    job_title: str = Field(min_length=1, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    status: str = Field(default="Interested", pattern="^(Interested|Applied|Interviewing|Offer|Rejected)$")
    notes: str = Field(default="", max_length=3000)
