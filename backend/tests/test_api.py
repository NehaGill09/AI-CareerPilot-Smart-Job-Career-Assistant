from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.json()["status"] == "ok"
    assert "ai_enabled" in response.json()

def test_analyze_resume():
    response = client.post("/api/analyze", json={"resume_text": "Email me at test@example.com. Experience building Python APIs with FastAPI and SQL. Education: Bachelor degree. Projects include a React dashboard."})
    assert response.status_code == 200
    data = response.json()
    assert "python" in data["skills_found"]
    assert data["score"] > 0
    assert data["analysis_mode"] in {"keyword-based", "ai-assisted"}

def test_match_jobs_sorted():
    response = client.post("/api/match", json={"skills": ["react", "typescript", "css"]})
    assert response.status_code == 200
    matches = response.json()["matches"]
    assert matches[0]["match_score"] >= matches[-1]["match_score"]

def test_cover_letter():
    response = client.post("/api/cover-letter", json={"full_name": "Alex Doe", "role": "Developer", "company": "Example Co", "skills": ["Python"]})
    assert response.status_code == 200
    assert "Example Co" in response.json()["draft"]

def test_account_profile_saved_job_and_application():
    email = f"test-{uuid4().hex}@example.com"
    registered = client.post("/api/auth/register", json={"email": email, "full_name": "Test User", "password": "a-secure-test-password"})
    assert registered.status_code == 201
    token = registered.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/auth/me", headers=headers).json()["user"]["email"] == email

    profile = client.put("/api/profile", headers=headers, json={"resume_text": "My resume profile"})
    assert profile.status_code == 200
    assert client.get("/api/profile", headers=headers).json()["resume_text"] == "My resume profile"

    saved = client.post("/api/saved-jobs", headers=headers, json={"job_id": "test-role", "job_title": "Developer", "company": "Example"})
    assert saved.status_code == 201
    assert len(client.get("/api/saved-jobs", headers=headers).json()["saved_jobs"]) == 1

    application = client.post("/api/applications", headers=headers, json={"job_title": "Developer", "company": "Example"})
    assert application.status_code == 201
    assert len(client.get("/api/applications", headers=headers).json()["applications"]) == 1
    assert client.patch(f"/api/applications/{application.json()['id']}", headers=headers, json={"job_title": "Developer", "company": "Example", "status": "Interviewing", "notes": ""}).status_code == 200

def test_private_endpoints_require_auth():
    assert client.get("/api/profile").status_code == 401
    assert client.get("/api/saved-jobs").status_code == 401
