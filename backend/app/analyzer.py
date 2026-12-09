import re

SKILLS = [
    "python", "javascript", "typescript", "react", "next.js", "fastapi", "django",
    "sql", "postgresql", "mysql", "mongodb", "docker", "git", "aws", "azure",
    "html", "css", "figma", "excel", "power bi", "machine learning", "communication",
    "leadership", "project management", "data analysis", "api", "testing"
]

def analyze_resume(text: str) -> dict:
    normalized = re.sub(r"\s+", " ", text.lower())
    found = [skill for skill in SKILLS if re.search(r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])", normalized)]
    sections = {
        "contact": bool(re.search(r"@|\+?\d[\d ()-]{7,}", text)),
        "experience": any(x in normalized for x in ["experience", "employment", "worked at"]),
        "education": any(x in normalized for x in ["education", "bachelor", "master", "university", "degree"]),
        "projects": "project" in normalized,
        "skills": "skill" in normalized or len(found) > 0,
    }
    score = min(100, round((len(found) / 12) * 60 + sum(sections.values()) * 8))
    suggestions = []
    if not sections["contact"]: suggestions.append("Add clear contact details, including a professional email.")
    if not sections["experience"]: suggestions.append("Add an experience section with outcomes and measurable impact.")
    if not sections["projects"]: suggestions.append("Include 2–3 relevant projects and describe your contribution.")
    if not sections["education"]: suggestions.append("Include your education, certifications, or relevant training.")
    if len(found) < 5: suggestions.append("Add role-relevant technical and transferable skills where you can demonstrate them.")
    return {"score": score, "skills_found": found, "sections": sections, "suggestions": suggestions,
            "summary": f"Detected {len(found)} skills and {sum(sections.values())} of 5 common CV sections."}
