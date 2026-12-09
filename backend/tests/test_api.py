from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/api/health").json()["status"] == "ok"

def test_analyze_resume():
    response = client.post("/api/analyze", json={"resume_text": "Email me at test@example.com. Experience building Python APIs with FastAPI and SQL. Education: Bachelor degree. Projects include a React dashboard."})
    assert response.status_code == 200
    data = response.json()
    assert "python" in data["skills_found"]
    assert data["score"] > 0

def test_match_jobs_sorted():
    response = client.post("/api/match", json={"skills": ["react", "typescript", "css"]})
    assert response.status_code == 200
    matches = response.json()["matches"]
    assert matches[0]["match_score"] >= matches[-1]["match_score"]

def test_cover_letter():
    response = client.post("/api/cover-letter", json={"full_name": "Alex Doe", "role": "Developer", "company": "Example Co", "skills": ["Python"]})
    assert response.status_code == 200
    assert "Example Co" in response.json()["draft"]
