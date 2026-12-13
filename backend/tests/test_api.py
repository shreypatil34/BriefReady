"""FastAPI endpoint integration tests for BriefReady."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def _force_sample_mode_for_unit_api_tests(monkeypatch):
    monkeypatch.setenv("NVIDIA_DEMO_MODE", "true")


def test_root_endpoint():
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "running"


def test_health_endpoints():
    r1 = client.get("/health")
    assert r1.status_code == 200
    assert r1.json()["status"] in {"healthy", "demo_mode", "no_provider_key"}

    r2 = client.get("/api/health")
    assert r2.status_code == 200
    assert r2.json()["status"] in {"healthy", "demo_mode", "no_provider_key"}


def test_analyze_empty_returns_400():
    resp = client.post("/api/analyze", json={"request_text": ""})
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Please enter a project request."

    resp_ws = client.post("/api/analyze", json={"request_text": "   \n\t  "})
    assert resp_ws.status_code == 400
    assert resp_ws.json()["detail"] == "Please enter a project request."


def test_analyze_long_input_within_and_over_limit():
    near_limit = "Build a website with 5 pages. " + ("Detail item. " * 700)
    assert len(near_limit) < 10000
    resp_ok = client.post("/api/analyze", json={"request_text": near_limit})
    assert resp_ok.status_code == 200
    assert resp_ok.json()["original_request"] == near_limit

    over_limit = "a" * 10001
    resp_err = client.post("/api/analyze", json={"request_text": over_limit})
    assert resp_err.status_code == 422


def test_analyze_valid_request_returns_200():
    text = "Build a modern website quickly"
    resp = client.post("/api/analyze", json={"request_text": text})
    assert resp.status_code == 200
    data = resp.json()
    assert data["original_request"] == text
    assert data["analysis_mode"] in {"ai", "sample"}
    assert "modern" in [v.lower() for v in data["vague_language"]]
    assert "quickly" in [v.lower() for v in data["vague_language"]]
    assert len(data["missing_findings"]) > 0
    assert len(data["client_questions"]) > 0
    assert isinstance(data["editable_brief"], str)
    assert len(data["deliverables_checklist"]) > 0
