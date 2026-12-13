# BriefReady API Contract

## Base URL
- Local development: `http://127.0.0.1:8000` (proxied by Vite dev server at `http://localhost:5173/api`)
- All provider secrets (`NVIDIA_API_KEY`) remain strictly on the server.

## Endpoints

### `POST /api/analyze`
Analyze a pasted project request and return an evidence-backed breakdown.

**Request Body (`application/json`)**:
```json
{
  "request_text": "Build a modern e-commerce website for my clothing brand. It should be ready quickly. I will provide the product images."
}
```
- `request_text`: string, required, max length `10000` characters.

**Response `200 OK`**:
```json
{
  "original_request": "Build a modern e-commerce website for my clothing brand. It should be ready quickly. I will provide the product images.",
  "confirmed_findings": [
    {
      "category": "deliverable",
      "status": "confirmed",
      "detail": "E-commerce website",
      "evidence": "e-commerce website",
      "rationale": "Explicit deliverable stated in the request."
    }
  ],
  "unclear_findings": [
    {
      "category": "deadline",
      "status": "unclear",
      "detail": "It should be ready quickly",
      "evidence": "It should be ready quickly.",
      "rationale": "Requires clarification: contains vague language (quickly)."
    }
  ],
  "missing_findings": [
    {
      "category": "feature",
      "status": "missing",
      "detail": "Payment methods and checkout gateway requirements are not specified.",
      "evidence": "",
      "rationale": "Not stated in the original request."
    }
  ],
  "vague_language": ["modern", "quickly"],
  "unresolved_decisions": ["Supported payment gateways and currencies"],
  "client_questions": [
    "Which payment methods and gateways (e.g., Stripe, PayPal, cards) must be supported?"
  ],
  "editable_brief": "PROJECT BRIEF (EVIDENCE-BACKED)\n...",
  "deliverables_checklist": ["E-commerce website"],
  "analysis_mode": "sample",
  "mode_notice": "Sample Mode: Running deterministic local rule engine (no external AI key configured).",
  "generated_at": "2026-12-13T17:52:50.464458Z"
}
```

**Error Responses**:
- `400 Bad Request` (empty or whitespace-only `request_text`):
  ```json
  { "detail": "Please enter a project request." }
  ```
- `422 Unprocessable Entity` (missing `request_text` field or length > `10000`).

---

### `GET /health` and `GET /api/health`
Check API availability and AI provider configuration status.

**Response `200 OK`**:
```json
{
  "status": "healthy | demo_mode | no_provider_key",
  "timestamp": "2026-12-13T17:52:50.464458Z"
}
```

---

### `GET /`
Basic API readiness message:
```json
{ "message": "Welcome to BriefReady API", "status": "running" }
```

## CORS Configuration
- Controlled by `CORS_ORIGINS` environment variable (comma-separated).
- Default: `http://localhost:5173,http://127.0.0.1:5173`.
