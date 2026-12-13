# Known Limitations & Future Roadmap

## Known Limitations (Current MVP)

1. **Deterministic Sample Mode Scope Coverage**
   - When running without an external NVIDIA API key (or during provider fallback), BriefReady uses deterministic clause splitting and pattern rules rather than deep semantic understanding. Complex multi-clause sentences outside common patterns may be flagged wholesale as `unclear` when they contain vague terms.
2. **Verbatim Substring Strictness**
   - `validate_exact_quote` requires exact character-for-character substring matching (`evidence in request_text`). If an LLM fixes minor punctuation or whitespace inside a quote, the validator intentionally rejects or downgrades that finding to protect against hallucination.
3. **English-Only Heuristics**
   - Vague-phrase detection (`modern`, `simple`, `quickly`, `asap`, `user-friendly`, `scalable`) and missing-requirement heuristics are currently tailored to English project requests.
4. **No Persistence or Export Files**
   - Sessions live in browser state (`New Analysis` resets state). There is no user login, saved project history, or PDF/DOCX export yet (clipboard copy is supported for every section).
5. **Local Verification Only**
   - Deployment manifests (`render.yaml` and `frontend/vercel.json`) are prepared, but the app has not yet been deployed to live Vercel/Render URLs.

## Future Roadmap

- **Phase A — Cloud Deployment & Live Nemotron Verification:** Deploy backend to Render and frontend to Vercel; run live evaluation benchmarks against NVIDIA Nemotron models.
- **Phase B — Multi-Turn Clarification Loop:** Allow pasting client answers to the generated questions and automatically promoting `To be confirmed` brief fields to `Confirmed` with answer quotes.
- **Phase C — Export & Workspace Integrations:** Export validated briefs to Markdown, PDF, Notion, Linear, or Jira.
- **Phase D — Domain Packs & Multilingual Support:** Add domain templates (SaaS, mobile apps, e-commerce, agency retainers) and localized vague-language dictionaries.
