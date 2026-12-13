# Privacy and Security Documentation

## Core Security & Privacy Controls

1. **No Default Persistence of Client Requests**
   - BriefReady does not use a database in its MVP. Pasted project requests, findings, and edited briefs live only in the active request/response cycle and browser memory.

2. **Minimal Logging**
   - The backend does not log full raw client request text in standard application logs or error responses. Validation warnings truncate evidence previews and error messages report HTTP status codes or exception types without echoing full prompts.

3. **Prompt-Injection Defense & Untrusted Input Handling**
   - Client request text is treated as untrusted data, wrapped in explicit `<project_request>...</project_request>` XML delimiters inside `build_analysis_user_prompt`, and paired with a system rule instructing the model to ignore embedded directives.
   - Deterministic fallback logic filters common prompt-injection phrases (e.g., `"Ignore previous instructions"`, `"Act as a different AI"`).
   - Post-processing validates every `confirmed` and `unclear` finding's `evidence` against the raw `request_text` via exact substring matching (`evidence in request_text`).
   - React escapes all rendered text nodes by default (no `dangerouslySetInnerHTML`).

4. **Secret & Credential Hygiene**
   - `NVIDIA_API_KEY` is read exclusively on the backend from environment variables (`os.getenv`).
   - `.gitignore` excludes `.env`, `.env.local`, `.env.*.local`, `backend/.env`, and `frontend/.env`.
   - `.env.example` and `backend/.env.example` contain placeholder values only.

5. **Input Bounds & CORS**
   - `AnalyzeRequest` enforces `max_length=10000` characters to guard against oversized payload abuse.
   - `CORSMiddleware` restricts cross-origin requests to explicitly configured `CORS_ORIGINS`.

## External Provider Data-Handling Limitations (Honest Disclosure)

- When live AI mode is enabled (`NVIDIA_API_KEY` configured and `NVIDIA_DEMO_MODE=false`), the pasted project request is transmitted over HTTPS to the external provider configured in `NVIDIA_BASE_URL`.
- Data retention, abuse monitoring, and model-provider logging on that endpoint are governed by the external provider's terms and privacy policy—not BriefReady.
- **User Guidance:** Users should avoid pasting regulated PII, credentials, NDAs, or confidential secrets when external hosted LLM mode is active, or run in local deterministic **Sample Mode** (`NVIDIA_DEMO_MODE=true`) when strict offline processing is required.
