# BriefReady

**Don't let AI guess your project scope.**

BriefReady converts vague client project requests into evidence-backed, editable project briefs. Every `Confirmed` and `Unclear` finding must cite an exact verbatim substring from the original request—unsupported AI assumptions are rejected or downgraded, and missing details remain labeled `To be confirmed`.

## Core Capabilities

- **Exact Word Preservation:** Preserves the client's pasted request verbatim.
- **Evidence-Backed Classification:** Classifies findings as **Confirmed**, **Unclear**, or **Missing** with server-side exact-substring validation (`evidence in request_text`).
- **Vague Language & Contradiction Detection:** Flags subjective terms (`modern`, `simple`, `quickly`, `asap`, `user-friendly`, `scalable`), tentative qualifiers, and conflicting requirements.
- **Prioritized Client Questions:** Generates actionable clarification questions tied directly to gaps.
- **Editable Brief & Deliverables Checklist:** Builds a brief from confirmed requirements only (`To be confirmed` for unresolved items), with inline editing, checklist toggles, and copy buttons for every output.
- **Sample Mode Transparency:** Clearly labels deterministic local Sample Mode whenever no NVIDIA API key is configured or when an external provider call fails.

## Tech Stack

- **Frontend:** React 19, Vite 8, TypeScript, Tailwind CSS v4, Lucide React
- **Backend:** Python 3.15, FastAPI, Pydantic v2, HTTPX, python-dotenv
- **AI Provider:** NVIDIA Nemotron API (provider-independent backend service)
- **Testing:** Pytest + Playwright

## Quick Start (Windows PowerShell)

### 1. Backend Setup & Run

```powershell
cd C:\Users\shrey\code\BriefReady\backend
Copy-Item .env.example .env
# Optional: edit backend\.env and add a real NVIDIA_API_KEY
# (Leave unset or set NVIDIA_DEMO_MODE=true to run in labeled Sample Mode)

.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 2. Frontend Setup & Run

```powershell
cd C:\Users\shrey\code\BriefReady\frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser (Vite proxies `/api` and `/health` to `http://127.0.0.1:8000`).

## Running Automated Tests

### Backend Unit & API Tests (Pytest)
```powershell
cd C:\Users\shrey\code\BriefReady\backend
.\.venv\Scripts\python.exe -m pytest tests/test_schemas.py tests/test_validation.py tests/test_ai_service.py tests/test_api.py -v
```

### End-to-End Browser Tests (Playwright)
```powershell
cd C:\Users\shrey\code\BriefReady\backend
.\.venv\Scripts\python.exe -m pytest tests/test_e2e_playwright.py -v
```

### Frontend Lint & Production Build
```powershell
cd C:\Users\shrey\code\BriefReady\frontend
npm run lint
npm run build
```

## Documentation & Round 2 Deliverables

- [Architecture Documentation](docs/architecture.md)
- [API Contract](docs/api-contract.md)
- [Technical Stack & External API Disclosure](docs/tech-stack-and-apis.md)
- [Testing Documentation & Actual Results](docs/test-cases.md)
- [Privacy & Security Documentation](docs/privacy-and-security.md)
- [Known Limitations & Future Roadmap](docs/limitations-and-roadmap.md)
- [Judge Demonstration Script](docs/judge-demo-script.md)
- [Deployment Guide (Vercel + Render)](docs/deployment.md)
- [Individual Contribution Statement](docs/contribution-statement.md)

## Screenshots

| Landing Workspace | About & Privacy |
|---|---|
| ![Landing Page](docs/screenshots/01-landing-page.png) | ![About and Privacy](docs/screenshots/02-about-privacy.png) |

| Analysis Results (Desktop) | Mobile Responsive |
|---|---|
| ![Analysis Desktop](docs/screenshots/03-analysis-desktop.png) | ![Analysis Mobile](docs/screenshots/04-analysis-mobile.png) |
