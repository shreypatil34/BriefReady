"""Pydantic request and response schemas for BriefReady API."""

from datetime import datetime, timezone
from typing import List

from pydantic import BaseModel, Field


def _utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format with trailing Z."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


class AnalyzeRequest(BaseModel):
    """Request model for analyzing a project request."""

    request_text: str = Field(
        ...,
        description="The raw project request text pasted by the user.",
        max_length=10000,
    )


class FindingStatus:
    """Status constants for findings."""

    CONFIRMED = "confirmed"
    UNCLEAR = "unclear"
    MISSING = "missing"


class Finding(BaseModel):
    """A single finding extracted from the project request."""

    category: str = Field(
        ...,
        description="deliverable, feature, constraint, deadline, responsibility, or acceptance_criteria",
    )
    status: str = Field(..., description="confirmed, unclear, or missing")
    detail: str = Field(..., description="The finding detail")
    evidence: str = Field(
        ...,
        description="Exact source substring from the original request, or empty string for missing items.",
    )
    rationale: str = Field(
        ...,
        description="Brief explanation of how this finding was derived.",
    )


class AnalyzeResponse(BaseModel):
    """Response model for the analysis endpoint."""

    original_request: str = Field(
        ..., description="The exact request text preserved as-is."
    )
    confirmed_findings: List[Finding] = Field(
        default_factory=list,
        description="Findings classified as confirmed with verbatim evidence.",
    )
    unclear_findings: List[Finding] = Field(
        default_factory=list,
        description="Findings classified as unclear with ambiguous source phrases.",
    )
    missing_findings: List[Finding] = Field(
        default_factory=list,
        description="Findings that were not stated in the original request.",
    )
    vague_language: List[str] = Field(
        default_factory=list,
        description="Detected vague language phrases from the request.",
    )
    unresolved_decisions: List[str] = Field(
        default_factory=list,
        description="Identified unresolved decisions or choices.",
    )
    client_questions: List[str] = Field(
        default_factory=list,
        description="Prioritized, actionable questions for the client.",
    )
    editable_brief: str = Field(
        ...,
        description="Generated editable brief using confirmed details only; unresolved values marked 'To be confirmed'.",
    )
    deliverables_checklist: List[str] = Field(
        default_factory=list,
        description="Checklist of deliverables derived from confirmed findings.",
    )
    analysis_mode: str = Field(
        default="sample",
        description="'ai' when returned from live NVIDIA provider, 'sample' when deterministic local engine is used.",
    )
    mode_notice: str = Field(
        default="",
        description="Notice explaining sample mode or provider fallback status.",
    )
    generated_at: str = Field(
        default_factory=_utc_now_iso,
        description="ISO 8601 timestamp of when the analysis was generated.",
    )


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str = Field(..., description="Service health status.")
    timestamp: str = Field(
        default_factory=_utc_now_iso,
        description="ISO 8601 timestamp.",
    )
