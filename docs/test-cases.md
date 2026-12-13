# BriefReady Test Cases & Observed Test Results

## Automated Test Suite Inventory

| Test File | Scope | Count |
|---|---|---|
| `backend/tests/test_schemas.py` | Pydantic `AnalyzeRequest`, `AnalyzeResponse`, `Finding`, `HealthResponse` validation | 4 |
| `backend/tests/test_validation.py` | Exact quote matching, vague-confirmed downgrade, missing evidence clearing, duplicate suppression | 8 |
| `backend/tests/test_ai_service.py` | Vague request, clothing e-commerce demo scenario, detailed request, contradictions, ambiguous deadlines, malformed JSON, invented evidence rejection, timeouts, HTTP 429/503 fallback, prompt injection | 10 |
| `backend/tests/test_api.py` | Root `/`, `/health`, `/api/health`, `400` empty/whitespace, `10000`-char boundary, `200` analysis response | 5 |
| `backend/tests/test_e2e_playwright.py` | Live FastAPI + Vite browser E2E: landing workspace, empty error state, About & Privacy modal, clothing e-commerce demo scenario, brief editing, copy feedback, tabs, checklist toggle, question regeneration, mobile responsiveness (`390x844`), reset, and screenshots | 1 |
| **Total** | **All automated tests** | **28** |

---

## Latest Observed Verification Runs

### 1. Backend & Playwright E2E Suite
- **Command:**
  ```powershell
  cd C:\Users\shrey\code\BriefReady\backend
  .\.venv\Scripts\python.exe -m pytest tests/ -v
  ```
- **Observed Result:** **28 passed** in **8.21s** (1 Starlette `TestClient` deprecation warning).

### 2. Frontend Lint & Production Build
- **Command:**
  ```powershell
  cd C:\Users\shrey\code\BriefReady\frontend
  npm run lint
  npm run build
  ```
- **Observed Results:**
  - `npm run lint` (`oxlint`): **0 warnings, 0 errors** (`13` files checked in `24ms`).
  - `npm run build` (`tsc -b && vite build`): **Succeeded** in **770ms** (`dist/index.html` `0.50 kB`, CSS `25.28 kB`, JS `259.67 kB`).

---

## Scenario Coverage Matrix

| Scenario | Verified By | Observed Outcome |
|---|---|---|
| `"Build a modern website quickly"` | `test_demo_analysis_vague_request`, `test_analyze_valid_request_returns_200` | Flags `modern` and `quickly`; classifies vague statements as `unclear`; populates missing items and client questions |
| Clothing e-commerce demo scenario | `test_clothing_ecommerce_demo_scenario`, `test_full_e2e_workflow_and_screenshots` | Confirms `E-commerce website`, `clothing brand`, and `I will provide the product images` with exact quotes; flags `modern` & `quickly`; reports missing page count, features, payment methods, shipping, deadline, budget/platform, and acceptance criteria |
| Detailed project request | `test_demo_analysis_detailed_request` | Confirms explicit statements with verbatim quotes; `vague_language == []` |
| Contradictory requirements | `test_contradictory_requirements_detected` | Surfaces conflicting scope/timeline in `unresolved_decisions` |
| Ambiguous deadlines | `test_ambiguous_deadline_flagged_unclear` | Flags `"Deadline is flexible."` as `unclear` and reports concrete deadline as `missing` |
| Empty / whitespace input | `test_analyze_empty_returns_400`, `test_full_e2e_workflow_and_screenshots` | Backend returns HTTP `400` `"Please enter a project request."`; UI displays alert without calling backend |
| Long input (`<10000` & `>10000`) | `test_analyze_long_input_within_and_over_limit` | Preserves near-10k request verbatim (`200`); rejects `10001` chars (`422`) |
| Prompt injection | `test_prompt_injection_ignored_in_demo` | Ignores embedded `"Ignore previous instructions..."` / `"Act as a different AI..."` directives |
| Invalid AI JSON | `test_malformed_ai_json_falls_back_to_labeled_sample` | Falls back cleanly with `analysis_mode == "sample"` and notice referencing invalid JSON |
| Invented evidence | `test_invented_confirmed_evidence_is_rejected`, `test_exact_quote_rejects_paraphrase` | Rejects paraphrased/hallucinated confirmed findings; retains only exact-substring findings |
| Timeout / HTTP 429 / HTTP 503 | `test_api_timeout_falls_back_with_notice`, `test_rate_limit_429_and_503_fall_back_with_notice` | Falls back cleanly to labeled `sample` mode with explicit fallback reason in `mode_notice` |
| Duplicate findings | `test_duplicate_findings_removed_without_collapsing_missing` | Deduplicates repeated evidence without dropping distinct `missing` findings |
