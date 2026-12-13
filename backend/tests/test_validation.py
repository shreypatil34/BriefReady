"""Deterministic validation rule tests for BriefReady."""

import pytest

from app.schemas.request import Finding
from app.validators import (
    check_duplicate_findings,
    extract_vague_language,
    validate_exact_quote,
    validate_findings,
    validate_status_consistency,
)


def test_exact_quote_valid():
    request_text = "The deadline is June 1st"
    finding = Finding(
        category="deadline",
        status="confirmed",
        detail="Deadline is June 1st",
        evidence="The deadline is June 1st",
        rationale="Explicitly stated",
    )
    assert validate_exact_quote(finding, request_text) is True


def test_exact_quote_rejects_paraphrase():
    request_text = "The deadline is June 1st"
    finding = Finding(
        category="deadline",
        status="confirmed",
        detail="Deadline is June 2024",
        evidence="Deadline is June 2024",
        rationale="Paraphrased",
    )
    with pytest.raises(ValueError):
        validate_exact_quote(finding, request_text)


def test_confirmed_missing_evidence_rejected():
    request_text = "Build a website"
    confirmed = [
        Finding(
            category="feature",
            status="confirmed",
            detail="Has login",
            evidence="",
            rationale="No quote",
        )
    ]
    result = validate_findings(confirmed, [], [], request_text)
    assert result["valid"] is False
    assert len(result["confirmed"]) == 0


def test_confirmed_with_vague_phrase_downgraded_to_unclear():
    request_text = "Build it quickly"
    confirmed = [
        Finding(
            category="deadline",
            status="confirmed",
            detail="Build it quickly",
            evidence="Build it quickly",
            rationale="Claimed confirmed",
        )
    ]
    result = validate_findings(confirmed, [], [], request_text)
    assert len(result["confirmed"]) == 0
    assert len(result["unclear"]) == 1
    assert result["unclear"][0].status == "unclear"
    assert result["unclear"][0].evidence == "Build it quickly"


def test_missing_finding_clears_evidence():
    request_text = "Build a website"
    missing = [
        Finding(
            category="deadline",
            status="missing",
            detail="No deadline specified",
            evidence="Build a website",
            rationale="Not stated",
        ),
        Finding(
            category="responsibility",
            status="missing",
            detail="No content owner specified",
            evidence="",
            rationale="Not stated",
        ),
    ]
    result = validate_findings([], [], missing, request_text)
    assert len(result["missing"]) == 2
    assert all(f.evidence == "" for f in result["missing"])
    assert all(f.status == "missing" for f in result["missing"])


def test_duplicate_findings_removed_without_collapsing_missing():
    findings = [
        Finding(
            category="feature",
            status="confirmed",
            detail="Contact form A",
            evidence="Include a contact form",
            rationale="Stated",
        ),
        Finding(
            category="feature",
            status="confirmed",
            detail="Contact form B",
            evidence="Include a contact form",
            rationale="Duplicate",
        ),
    ]
    deduped = check_duplicate_findings(findings)
    assert len(deduped) == 1


def test_vague_language_extraction():
    text = "We need a Modern, simple, user-friendly and scalable app ASAP."
    vague = extract_vague_language(text)
    lowered = {v.lower() for v in vague}
    assert {"modern", "simple", "user-friendly", "scalable", "asap"}.issubset(lowered)


def test_status_consistency_downgrades_vague_confirmed():
    findings = [
        Finding(
            category="deliverable",
            status="confirmed",
            detail="Modern site",
            evidence="modern site",
            rationale="Stated",
        )
    ]
    consistent = validate_status_consistency(findings)
    assert consistent[0].status == "unclear"
