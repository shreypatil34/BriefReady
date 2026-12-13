"""Backend entry point for BriefReady."""

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes.api import router as api_router
from .schemas.request import HealthResponse
from .services.ai_service import ai_service

load_dotenv()

app = FastAPI(
    title="BriefReady API",
    description="AI-powered project requirement clarification system",
    version="1.0.0",
)

# CORS - restrict to configured frontend origins
cors_origins = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in cors_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)


@app.get("/")
async def root():
    """Root endpoint returning basic status."""
    return {
        "message": "Welcome to BriefReady API",
        "status": "running",
    }


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Health check endpoint at root path."""
    return await ai_service.health_check()
