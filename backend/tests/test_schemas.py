"""Schema validation tests for BriefReady."""

import pytest
from pydantic import ValidationError

from app.schemas.request import AnalyzeRequest, AnalyzeResponse, Finding, HealthResponse


def test_analyze_request_accepts_valid_text():
    req = AnalyzeRequest(request_text="Build a website with 3 pages.")
    assert req.request_text == "Build a website with 3 pages."


def test_analyze_request_enforces_max_length():
    long_text = "a" * 9999
    req = AnalyzeRequest(request_text=long_text)
    assert len(req.request_text) == 9999

    with pytest.raises(ValidationError):
        AnalyzeRequest(request_text="a" * 10001)


def test_finding_and_response_defaults():
    finding = Finding(
        category="deadline",
        status="confirmed",
        detail="Launch on June 1st",
        evidence="The deadline is June 1st",
        rationale="Explicit date stated.",
    )
    resp = AnalyzeResponse(
        original_request="The deadline is June 1st",
        confirmed_findings=[finding],
        editable_brief="Brief: Deadline is June 1st.",
    )
    assert resp.generated_at.endswith("Z")
    assert len(resp.confirmed_findings) == 1
    assert resp.missing_findings == []


def test_health_response_has_timestamp():
    health = HealthResponse(status="demo_mode")
    assert health.status == "demo_mode"
    assert health.timestamp.endswith("Z")
