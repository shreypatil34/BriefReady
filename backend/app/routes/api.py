"""
API routes for BriefReady.

Endpoints:
- POST /api/analyze - Analyze a project request
- GET /api/health - Health check
"""

from fastapi import APIRouter, HTTPException

from ..schemas.request import (
    AnalyzeRequest,
    AnalyzeResponse,
    HealthResponse,
)
from ..services.ai_service import ai_service

router = APIRouter(prefix="/api", tags=["briefready"])


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_request(payload: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze a pasted project request and return an evidence-backed breakdown."""
    if not payload.request_text or not payload.request_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a project request.",
        )

    return await ai_service.analyze_request(payload.request_text)


@router.get("/health", response_model=HealthResponse)
async def api_health() -> HealthResponse:
    """Check API and AI provider health status."""
    return await ai_service.health_check()
