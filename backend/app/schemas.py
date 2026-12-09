from pydantic import BaseModel, Field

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

