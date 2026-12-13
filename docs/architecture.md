# BriefReady Architecture Documentation

## Overview
BriefReady is a full-stack application that turns vague client project requests into evidence-backed, editable project briefs. Its core invariant is **never presenting an AI assumption as a confirmed requirement**: every `confirmed` and `unclear` finding must carry a verbatim quote (`evidence`) that is an exact substring of the original request.

## System Components

### 1. Frontend (`frontend/`)
Built with **React 19 + TypeScript + Vite 8 + Tailwind CSS v4**:
- **`App.tsx`**: Top-level state orchestration, backend health status indicator (`AI Ready` vs `Sample Mode` vs `API Offline`), About & Privacy modal toggle, and New Analysis reset.
- **`pages/LandingPage.tsx`**: Request input workspace with `10,000`-character limit, live character counter, empty-input validation, Sample Mode disclosure banner, and one-click Demo Scenario examples.
- **`pages/AnalysisPage.tsx`**: Responsive results dashboard (side-by-side on desktop `lg:grid-cols-12`, stacked on mobile):
  - Sticky left panel: verbatim Original Request, Vague Language chips, Unresolved Decisions.
  - Right workspace: section filter tabs (`All Sections`, `Confirmed`, `Unclear`, `Missing`, `Questions`, `Brief`, `Checklist`), evidence cards (`FindingItem.tsx`, `StatusBadge.tsx`), Prioritized Client Questions with regeneration, inline Editable Brief (`Edit` / `Save` / `Cancel`), interactive Deliverables Checklist, and per-section + Full Report copy buttons (`useCopyToClipboard.ts`).
- **`components/AboutPrivacyModal.tsx`**: Transparent documentation of evidence validation, no default database storage, prompt-injection defense, and external API handling.
- **`services/api.ts`**: Typed fetch client calling `POST /api/analyze` and `GET /api/health` via Vite dev proxy (`/api` -> `http://127.0.0.1:8000`) or `VITE_API_BASE_URL` in production.

### 2. Backend (`backend/app/`)
Built with **Python 3.15 + FastAPI + Pydantic v2**:
- **`main.py`**: FastAPI app initialization, `.env` loading via `python-dotenv`, `CORSMiddleware` restricted by `CORS_ORIGINS`, root `/` and `/health` endpoints, and API router mount.
- **`routes/api.py`**:
  - `POST /api/analyze`: Rejects empty or whitespace-only `request_text` with HTTP `400` (`"Please enter a project request."`), delegates to `ai_service.analyze_request`, and preserves `original_request` verbatim.
  - `GET /api/health`: Reports `"healthy"`, `"demo_mode"`, or `"no_provider_key"`.
- **`schemas/request.py`**: Pydantic models `AnalyzeRequest`, `Finding`, `AnalyzeResponse` (including `analysis_mode` and `mode_notice`), and `HealthResponse`.
- **`prompts/__init__.py`**: System prompt, tracked `VAGUE_PHRASES` (`modern`, `simple`, `quickly`, `asap`, `user-friendly`, `scalable`), and `build_analysis_user_prompt` wrapping untrusted user text in `<project_request>` delimiters.
- **`services/ai_service.py`**: Provider-independent `AIService`:
  - Connects to the configured NVIDIA Nemotron endpoint (`NVIDIA_BASE_URL`, `NVIDIA_MODEL`, `NVIDIA_API_KEY`) using `httpx.AsyncClient` with timeout and exponential-backoff retries.
  - Handles malformed JSON, empty responses, timeouts, HTTP `429` rate limits, and `5xx` outages by falling back to deterministic local Sample Mode with explicit `analysis_mode="sample"` and `mode_notice`.
  - Clause-level deterministic analyzer extracts concrete deliverables/context (`e-commerce website`, `clothing brand`, client responsibilities) separately from vague modifiers, detects contradictions and domain-specific missing items, and constructs an editable brief marked `To be confirmed`.
- **`validators/__init__.py`**: Deterministic post-AI validation engine:
  - `validate_exact_quote`: Enforces `finding.evidence in request_text` for `confirmed` and `unclear` findings.
  - `validate_status_consistency`: Downgrades any `confirmed` finding containing vague language to `unclear`.
  - `check_duplicate_findings`: Deduplicates evidence-backed findings without collapsing distinct `missing` items.
  - `validate_findings`: Rejects unsupported `confirmed`/`unclear` findings and clears any `evidence` on `missing` items.

## Request Data Flow

1. User pastes a project request and clicks **Analyse Request**.
2. Frontend validates non-empty input and sends `POST /api/analyze`.
3. Backend validates payload size (`<= 10,000` chars) and non-whitespace content.
4. `AIService` calls NVIDIA Nemotron (if `NVIDIA_API_KEY` is configured and `NVIDIA_DEMO_MODE=false`) or runs the local deterministic Sample Mode engine.
5. Deterministic validators verify exact verbatim substrings, downgrade vague `confirmed` items to `unclear`, clear `missing` evidence, and remove duplicates.
6. Response returns with `analysis_mode` (`"ai"` or `"sample"`) and `mode_notice`, rendered in the frontend with zero fabricated AI assumptions.
