import pytest
from fastapi.testclient import TestClient

from matcher.api.main import app

BODY = {
    "candidate_resume": "BSCS grad skilled in Python, SQL, FastAPI, Git.",
    "candidate_years_exp": 1.5,
    "job_title": "Junior AI Engineer",
    "required_skills": ["python", "fastapi", "sql", "docker"],
    "preferred_skills": ["pytest", "redis"],
}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    assert client.get("/healthz").json() == {"status": "ok", "model_version": "hybrid-v1.0"}


def test_valid_match(client):
    response = client.post("/api/v1/match", json=BODY)
    data = response.json()
    assert response.status_code == 200
    assert data["matched_required"] == ["fastapi", "python", "sql"]
    assert data["missing_required"] == ["docker"]
    assert 0 <= data["score"] <= 100
    assert data["request_id"].startswith("req_")


@pytest.mark.parametrize(
    "change",
    [
        {"candidate_years_exp": -1},
        {"required_skills": []},
        {"required_skills": ["  "]},
        {"required_skills": ["python"] * 101},
        {"preferred_skills": ["redis"] * 101},
        {"candidate_resume": "a" * 50_001},
        {"candidate_resume": ""},
        {"unexpected_field": 1},
    ],
)
def test_invalid_payloads(client, change):
    assert client.post("/api/v1/match", json={**BODY, **change}).status_code == 422


def test_missing_field(client):
    body = {k: v for k, v in BODY.items() if k != "job_title"}
    assert client.post("/api/v1/match", json=body).status_code == 422
