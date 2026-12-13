# Technical Stack & External API Disclosure

## Application Stack

| Layer | Technology | Version / Notes |
|-------|------------|-----------------|
| Frontend UI | React + TypeScript | React `^19.3.1`, TypeScript `~7.0.2` |
| Build & Dev Server | Vite | Vite `^8.4.0` with `@vitejs/plugin-react` |
| Styling & Icons | Tailwind CSS v4 + Lucide | `tailwindcss ^4.3.5`, `@tailwindcss/postcss ^4.3.5`, `lucide-react ^1.91.0` |
| Frontend Linter | Oxlint | `oxlint ^1.94.0` |
| Backend Framework | Python + FastAPI | Python `3.15.2`, FastAPI `0.167.0`, Uvicorn `0.56.0` |
| Validation | Pydantic v2 + Deterministic Rules | Pydantic `2.14.4` + custom exact-quote validators |
| HTTP Client | HTTPX | `httpx 0.29.0` (async client for external LLM API calls) |
| Testing | Pytest + Playwright | `pytest 9.2.0`, `anyio 4.16.0`, `playwright 1.66.0` |

## External API Disclosure

- **Provider:** NVIDIA Nemotron / OpenAI-compatible Chat Completions API (configured via `NVIDIA_BASE_URL`, `NVIDIA_MODEL`, and `NVIDIA_API_KEY` environment variables).
- **Default Endpoint & Model in `.env.example`:** `https://api.nvidia.com/v1` and `meta/llama-3.1-8b-instruct` (replaceable with any Nemotron or OpenAI-compatible model ID via `NVIDIA_MODEL` without changing code).
- **Server-Side Isolation:** External API calls are executed exclusively by the FastAPI backend (`backend/app/services/ai_service.py`). The frontend never holds or transmits `NVIDIA_API_KEY`.
- **Fallback Behavior:** If `NVIDIA_API_KEY` is unset, `NVIDIA_DEMO_MODE=true`, or the external API times out / returns HTTP 429 or 5xx / returns invalid JSON, BriefReady transparently runs its local deterministic rule engine and sets `analysis_mode: "sample"` with an explicit `mode_notice`.
