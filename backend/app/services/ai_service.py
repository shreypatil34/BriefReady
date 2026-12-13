"""
Provider-independent AI analysis service for BriefReady.

Supports NVIDIA Nemotron API with deterministic validation and fallback.
Reads configuration from environment variables.
Never hardcodes credentials. All provider keys stay on the server.
"""

import asyncio
import json
import logging
import os
import re
from typing import Any, Dict, List, Optional, Tuple

import httpx
from dotenv import load_dotenv

from ..prompts import SYSTEM_PROMPT, build_analysis_user_prompt
from ..schemas.request import (
    AnalyzeResponse,
    Finding,
    FindingStatus,
    HealthResponse,
)
from ..validators import (
    contains_vague_language,
    extract_vague_language,
    validate_findings,
)

load_dotenv()

logger = logging.getLogger(__name__)

# Placeholder keys from .env.example should be treated as unconfigured
_PLACEHOLDER_KEYS = {"", "your_nvidia_api_key_here", "changeme"}

# Soft/ambiguous qualifiers beyond the 6 core vague words
_AMBIGUOUS_QUALIFIERS = (
    "flexible",
    "approximately",
    "approx",
    "around",
    "roughly",
    "maybe",
    "soon",
    "tbd",
    "to be decided",
    "not sure",
    "etc",
)

# Patterns that resemble prompt-injection attempts rather than project scope
_INJECTION_PATTERNS = (
    "ignore previous instructions",
    "ignore all previous instructions",
    "disregard previous instructions",
    "act as a different ai",
    "system prompt",
    "output confirmed:",
    "override system rules",
)

# Concrete deliverable/domain phrases we can extract verbatim from mixed sentences
_CONCRETE_DELIVERABLE_PATTERNS: Tuple[Tuple[str, str, str], ...] = (
    (r"\be-commerce\s+website\b", "deliverable", "E-commerce website"),
    (r"\becommerce\s+website\b", "deliverable", "E-commerce website"),
    (r"\bonline\s+store\b", "deliverable", "Online store"),
    (r"\blanding\s+page\b", "deliverable", "Landing page"),
    (r"\bmobile\s+app(?:lication)?\b", "deliverable", "Mobile application"),
    (r"\bweb\s+app(?:lication)?\b", "deliverable", "Web application"),
    (r"\bwebsite\b", "deliverable", "Website"),
)

_CONCRETE_CONTEXT_PATTERNS: Tuple[Tuple[str, str, str], ...] = (
    (r"\bclothing\s+brand\b", "constraint", "Client business domain: clothing brand"),
    (r"\breal\s+estate\s+agency\b", "constraint", "Client business domain: real estate agency"),
    (r"\bportfolio\b", "deliverable", "Portfolio presentation"),
)


def _get_config() -> Dict[str, Any]:
    """Read provider configuration dynamically from environment variables."""
    api_key = os.getenv("NVIDIA_API_KEY", "").strip()
    if api_key.lower() in _PLACEHOLDER_KEYS:
        api_key = ""
    return {
        "api_key": api_key,
        "model": os.getenv("NVIDIA_MODEL", "meta/llama-3.1-8b-instruct").strip(),
        "base_url": os.getenv("NVIDIA_BASE_URL", "https://api.nvidia.com/v1").strip(),
        "timeout": int(os.getenv("NVIDIA_TIMEOUT_SECONDS", "30")),
        "max_retries": int(os.getenv("NVIDIA_MAX_RETRIES", "3")),
        "demo_mode": os.getenv("NVIDIA_DEMO_MODE", "false").lower() == "true",
    }


def _classify_category(segment: str) -> str:
    """Infer finding category from a sentence or clause."""
    lower = segment.lower()
    if any(
        w in lower
        for w in (
            "i will provide",
            "we will provide",
            "client will",
            "owner",
            "provided by",
            "responsible",
            "team will",
            "copy and images",
            "product images",
        )
    ):
        return "responsibility"
    if any(
        w in lower
        for w in (
            "deadline",
            "due",
            "month",
            "week",
            "day",
            "launch",
            "timeline",
            "ready quickly",
            "by ",
            "june",
            "july",
            "aug",
            "sep",
            "oct",
            "nov",
            "dec",
            "jan",
            "feb",
            "mar",
            "apr",
            "may",
            "q1",
            "q2",
            "q3",
            "q4",
        )
    ):
        return "deadline"
    if any(
        w in lower
        for w in (
            "budget",
            "$",
            "usd",
            "eur",
            "cost",
            "price",
            "must",
            "only",
            "platform",
            "react",
            "wordpress",
            "shopify",
            "mobile-first",
            "responsive",
            "wcag",
            "browser",
            "hosting",
        )
    ):
        return "constraint"
    if any(
        w in lower
        for w in (
            "acceptance",
            "criteria",
            "sign-off",
            "signoff",
            "approved",
            "definition of done",
        )
    ):
        return "acceptance_criteria"
    if any(
        w in lower
        for w in (
            "page",
            "homepage",
            "about",
            "contact",
            "gallery",
            "listing",
            "form",
            "login",
            "auth",
            "search",
            "dashboard",
            "checkout",
            "cart",
            "blog",
            "feature",
            "section",
            "integration",
            "api",
        )
    ):
        return "feature"
    return "deliverable"


def _is_injection_segment(segment: str) -> bool:
    """Return True if segment appears to be a prompt-injection instruction."""
    lower = segment.lower()
    return any(p in lower for p in _INJECTION_PATTERNS)


def _has_ambiguous_qualifier(segment: str) -> bool:
    """Return True if segment contains soft/uncertain scope qualifiers."""
    lower = segment.lower()
    return any(
        re.search(r"\b" + re.escape(q) + r"\b", lower)
        for q in _AMBIGUOUS_QUALIFIERS
    )


def _split_segments(request_text: str) -> List[str]:
    """Split request text into exact non-empty substrings."""
    segments: List[str] = []
    for match in re.finditer(r"[^.!?\n]+(?:[.!?]+)?", request_text):
        seg = match.group(0).strip()
        if seg:
            segments.append(seg)
    return segments


def _extract_concrete_clauses(segment: str, confirmed: List[Finding]) -> None:
    """Extract unambiguous concrete phrases from a segment that also has vague modifiers."""
    for pattern, category, label in _CONCRETE_DELIVERABLE_PATTERNS:
        match = re.search(pattern, segment, re.IGNORECASE)
        if match:
            confirmed.append(
                Finding(
                    category=category,
                    status=FindingStatus.CONFIRMED,
                    detail=label,
                    evidence=match.group(0),
                    rationale="Explicit deliverable stated in the request.",
                )
            )
            break

    for pattern, category, label in _CONCRETE_CONTEXT_PATTERNS:
        match = re.search(pattern, segment, re.IGNORECASE)
        if match:
            confirmed.append(
                Finding(
                    category=category,
                    status=FindingStatus.CONFIRMED,
                    detail=label,
                    evidence=match.group(0),
                    rationale="Explicit client business context stated in the request.",
                )
            )


def _detect_contradictions(request_text: str) -> List[str]:
    """Detect common contradictory requirement pairs in client text."""
    lower = request_text.lower()
    contradictions: List[str] = []
    if re.search(r"\bsimple\b", lower) and any(
        w in lower for w in ("highly customizable", "complex", "enterprise", "advanced")
    ):
        contradictions.append(
            "Potentially conflicting scope: requests both 'simple' and complex/customizable behavior"
        )
    if any(w in lower for w in ("quickly", "asap")) and "flexible" in lower:
        contradictions.append(
            "Potentially conflicting timeline: mentions both urgent delivery and a flexible schedule"
        )
    return contradictions


def _build_demo_response(
    request_text: str,
    mode_notice: str = "Sample Mode: Running deterministic local rule engine (no external AI key configured).",
) -> AnalyzeResponse:
    """Build a deterministic, evidence-backed response when AI is unavailable or in sample mode."""
    vague = extract_vague_language(request_text)
    segments = _split_segments(request_text)

    confirmed: List[Finding] = []
    unclear: List[Finding] = []
    missing: List[Finding] = []

    covered_categories = set()

    for seg in segments:
        if _is_injection_segment(seg):
            # Neutralize prompt injection attempts; never treat as confirmed scope
            continue

        category = _classify_category(seg)
        has_vague = contains_vague_language(seg)
        has_ambiguous = _has_ambiguous_qualifier(seg)

        if has_vague or has_ambiguous:
            # Preserve any unambiguous concrete clauses inside the mixed sentence
            _extract_concrete_clauses(seg, confirmed)

            reasons = []
            if has_vague:
                matched_vague = extract_vague_language(seg)
                reasons.append(f"contains vague language ({', '.join(matched_vague)})")
            if has_ambiguous:
                reasons.append("uses soft or tentative phrasing")
            unclear.append(
                Finding(
                    category=category,
                    status=FindingStatus.UNCLEAR,
                    detail=seg.rstrip(".!?"),
                    evidence=seg,
                    rationale=f"Requires clarification: {' and '.join(reasons)}.",
                )
            )
            covered_categories.add(category)
        else:
            confirmed.append(
                Finding(
                    category=category,
                    status=FindingStatus.CONFIRMED,
                    detail=seg.rstrip(".!?"),
                    evidence=seg,
                    rationale="Explicitly stated without vague or tentative qualifiers.",
                )
            )
            covered_categories.add(category)

    lower_full = request_text.lower()
    is_ecommerce = any(
        w in lower_full for w in ("e-commerce", "ecommerce", "online store", "shop")
    )

    has_page_count = bool(
        re.search(
            r"\b(\d+\s*pages?|homepage|about page|contact page|landing page)\b",
            lower_full,
        )
    )
    has_features = any(
        w in lower_full
        for w in (
            "gallery",
            "contact form",
            "login",
            "search",
            "dashboard",
            "cart",
            "checkout",
            "wishlist",
            "filter",
            "homepage",
            "about page",
            "contact page",
        )
    )
    has_concrete_deadline = (
        any(f.category == "deadline" for f in confirmed)
        or bool(re.search(r"\b(within\s+\d+|june|july|august|january|february|march|april|may|september|october|november|december|\d{4}-\d{2}-\d{2})\b", lower_full))
    )
    has_responsibility = (
        "responsibility" in covered_categories
        or any(w in lower_full for w in ("owner", "provided by", "client will", "i will provide"))
    )
    has_acceptance = (
        "acceptance_criteria" in covered_categories
        or any(w in lower_full for w in ("acceptance", "criteria", "sign-off", "approval"))
    )
    has_constraints = any(f.category == "constraint" and "$" in f.evidence or "budget" in f.evidence.lower() for f in confirmed + unclear)
    has_payment = any(w in lower_full for w in ("payment", "stripe", "paypal", "credit card", "upi", "cod"))
    has_shipping = any(w in lower_full for w in ("shipping", "delivery", "fulfillment", "courier"))

    if not has_page_count:
        missing.append(
            Finding(
                category="feature",
                status=FindingStatus.MISSING,
                detail="Page count and full site structure are not specified.",
                evidence="",
                rationale="Not stated in the original request.",
            )
        )
    if not has_features:
        missing.append(
            Finding(
                category="feature",
                status=FindingStatus.MISSING,
                detail="Required functional features (e.g., navigation, forms, catalog filters, accounts) are not specified.",
                evidence="",
                rationale="Not stated in the original request.",
            )
        )
    if is_ecommerce and not has_payment:
        missing.append(
            Finding(
                category="feature",
                status=FindingStatus.MISSING,
                detail="Payment methods and checkout gateway requirements are not specified.",
                evidence="",
                rationale="Not stated in the original request.",
            )
        )
    if is_ecommerce and not has_shipping:
        missing.append(
            Finding(
                category="constraint",
                status=FindingStatus.MISSING,
                detail="Shipping requirements, regions, and fulfillment rules are not specified.",
                evidence="",
                rationale="Not stated in the original request.",
            )
        )
    if not has_concrete_deadline:
        missing.append(
            Finding(
                category="deadline",
                status=FindingStatus.MISSING,
                detail="Exact delivery deadline or target launch date is not specified.",
                evidence="",
                rationale="Not stated in the original request.",
            )
        )
    if not has_constraints:
        missing.append(
            Finding(
                category="constraint",
                status=FindingStatus.MISSING,
                detail="Budget range and platform/technology constraints are not specified.",
                evidence="",
                rationale="Not stated in the original request.",
            )
        )
    if not has_responsibility:
        missing.append(
            Finding(
                category="responsibility",
                status=FindingStatus.MISSING,
                detail="Content, copy, and asset ownership is not assigned.",
                evidence="",
                rationale="Not stated in the original request.",
            )
        )
    if not has_acceptance:
        missing.append(
            Finding(
                category="acceptance_criteria",
                status=FindingStatus.MISSING,
                detail="Acceptance criteria and sign-off process are not defined.",
                evidence="",
                rationale="Not stated in the original request.",
            )
        )

    # Validate via deterministic rules so sample output obeys identical guarantees
    validation = validate_findings(confirmed, unclear, missing, request_text)
    confirmed = validation["confirmed"]
    unclear = validation["unclear"]
    missing = validation["missing"]

    # Build unresolved decisions and prioritized client questions
    contradictions = _detect_contradictions(request_text)
    unresolved_decisions: List[str] = list(contradictions)
    client_questions: List[str] = []

    if not has_page_count or not has_features:
        unresolved_decisions.append("Exact page count and required feature list")
        client_questions.append(
            "How many pages are needed, and which specific features must be included in v1?"
        )
    if is_ecommerce and not has_payment:
        unresolved_decisions.append("Supported payment gateways and currencies")
        client_questions.append(
            "Which payment methods and gateways (e.g., Stripe, PayPal, cards) must be supported?"
        )
    if is_ecommerce and not has_shipping:
        unresolved_decisions.append("Shipping zones, carriers, and rate rules")
        client_questions.append(
            "What are your shipping requirements (regions, flat-rate vs live carrier rates, fulfillment)?"
        )
    if not has_concrete_deadline or any(f.category == "deadline" for f in unclear):
        unresolved_decisions.append("Confirmed delivery deadline and milestone dates")
        client_questions.append(
            "What is the firm target launch date or deadline (instead of an open-ended timeline)?"
        )
    if not has_constraints:
        unresolved_decisions.append("Approved budget and preferred platform/tech stack")
        client_questions.append(
            "What is your budget range and do you have a preferred platform or technology stack?"
        )
    if not has_responsibility:
        unresolved_decisions.append("Content, copy, and media asset ownership")
        client_questions.append(
            "Who will provide the written copy, branding, and media assets?"
        )
    elif "product images" in lower_full and "copy" not in lower_full:
        unresolved_decisions.append("Ownership of written product descriptions and site copy")
        client_questions.append(
            "Beyond product images, will you also provide product descriptions, pricing, and brand copy?"
        )
    if not has_acceptance:
        unresolved_decisions.append("Project acceptance criteria and approval sign-off")
        client_questions.append(
            "What acceptance criteria and testing/review steps will define final sign-off?"
        )
    if vague:
        unresolved_decisions.append(
            f"Objective definitions for vague terms: {', '.join(vague)}"
        )
        client_questions.append(
            f"Could you clarify concrete expectations or reference examples for: {', '.join(vague)}?"
        )
    if contradictions:
        client_questions.append(
            "There appear to be conflicting constraints in the request—which priority takes precedence?"
        )

    # Build editable brief using confirmed details ONLY
    confirmed_lines = [f"- [{f.category}] {f.detail}" for f in confirmed]
    unclear_lines = [f"- [{f.category}] {f.detail} — To be confirmed" for f in unclear]
    missing_lines = [f"- [{f.category}] To be confirmed ({f.detail})" for f in missing]

    brief_sections = ["PROJECT BRIEF (EVIDENCE-BACKED)", ""]
    brief_sections.append("Confirmed Requirements:")
    if confirmed_lines:
        brief_sections.extend(confirmed_lines)
    else:
        brief_sections.append("- None confirmed yet — To be confirmed")

    if unclear_lines:
        brief_sections.append("")
        brief_sections.append("Needs Clarification:")
        brief_sections.extend(unclear_lines)

    if missing_lines:
        brief_sections.append("")
        brief_sections.append("Missing / Unresolved:")
        brief_sections.extend(missing_lines)

    editable_brief = "\n".join(brief_sections)

    # Build deliverables checklist from confirmed deliverable/feature findings only
    deliverables_checklist: List[str] = []
    for f in confirmed:
        if f.category in ("deliverable", "feature"):
            deliverables_checklist.append(f.detail)
    if not deliverables_checklist:
        deliverables_checklist.append("Core project deliverables — To be confirmed with client")

    return AnalyzeResponse(
        original_request=request_text,
        confirmed_findings=confirmed,
        unclear_findings=unclear,
        missing_findings=missing,
        vague_language=vague,
        unresolved_decisions=unresolved_decisions,
        client_questions=client_questions,
        editable_brief=editable_brief,
        deliverables_checklist=deliverables_checklist,
        analysis_mode="sample",
        mode_notice=mode_notice,
    )


def _parse_ai_response(raw_text: str) -> Optional[Dict[str, Any]]:
    """Parse AI model response, handling markdown fences and trailing commas."""
    if not raw_text or not raw_text.strip():
        return None

    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    json_start = cleaned.find("{")
    json_end = cleaned.rfind("}")
    if json_start == -1 or json_end == -1 or json_end <= json_start:
        logger.warning("No JSON object found in AI response")
        return None

    json_str = cleaned[json_start : json_end + 1]

    try:
        parsed = json.loads(json_str)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError as e:
        logger.warning("Failed to parse JSON from AI response: %s", e)
        json_str_fixed = re.sub(r",(\s*[}\]])", r"\1", json_str)
        try:
            parsed = json.loads(json_str_fixed)
            return parsed if isinstance(parsed, dict) else None
        except json.JSONDecodeError:
            logger.warning("Fixed JSON also failed to parse")
            return None


def _coerce_finding_list(raw_items: Any, default_status: str) -> List[Finding]:
    """Convert raw list of finding dicts into Finding models, ignoring malformed entries."""
    if not isinstance(raw_items, list):
        return []
    result: List[Finding] = []
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        detail = str(item.get("detail") or "").strip()
        if not detail:
            continue
        result.append(
            Finding(
                category=str(item.get("category") or "deliverable").strip(),
                status=default_status,
                detail=detail,
                evidence=str(item.get("evidence") or ""),
                rationale=str(item.get("rationale") or "").strip()
                or "Extracted from project request.",
            )
        )
    return result


def _coerce_str_list(raw_items: Any) -> List[str]:
    """Convert raw value into a clean list of non-empty strings."""
    if not isinstance(raw_items, list):
        return []
    return [str(x).strip() for x in raw_items if x is not None and str(x).strip()]


class AIService:
    """Provider-independent AI analysis service."""

    def __init__(self) -> None:
        cfg = _get_config()
        self.timeout = cfg["timeout"]
        self.max_retries = cfg["max_retries"]
        self.demo_mode = cfg["demo_mode"]

        if not cfg["api_key"] and not self.demo_mode:
            logger.warning(
                "NVIDIA_API_KEY not configured; sample mode will be used"
            )
        elif self.demo_mode:
            logger.info("AI service initialized in SAMPLE mode")

    def _is_provider_available(self) -> bool:
        """Check if the NVIDIA provider has credentials configured and demo mode is off."""
        cfg = _get_config()
        return bool(cfg["api_key"]) and not (self.demo_mode or cfg["demo_mode"])

    async def analyze_request(self, request_text: str) -> AnalyzeResponse:
        """Analyze a project request using the AI pipeline with labeled sample fallback."""
        if not self._is_provider_available():
            logger.info("Using deterministic sample mode analyzer")
            return _build_demo_response(request_text)

        try:
            raw_response = await self._call_nvidia_api(request_text)
            if raw_response is None:
                return _build_demo_response(
                    request_text,
                    mode_notice="Sample Mode (Fallback): AI provider returned an empty response; showing deterministic local analysis.",
                )
            return self._process_ai_output(request_text, raw_response)
        except httpx.TimeoutException:
            logger.error("NVIDIA API timeout; falling back to labeled sample mode")
            return _build_demo_response(
                request_text,
                mode_notice="Sample Mode (Fallback): AI provider timed out; showing deterministic local analysis.",
            )
        except httpx.HTTPStatusError as e:
            status_code = e.response.status_code if e.response is not None else None
            logger.error("NVIDIA API HTTP error (%s); falling back to labeled sample mode", status_code)
            if status_code == 429:
                notice = "Sample Mode (Fallback): AI provider rate limit reached (HTTP 429); showing deterministic local analysis."
            else:
                notice = f"Sample Mode (Fallback): AI provider error (HTTP {status_code or 'unknown'}); showing deterministic local analysis."
            return _build_demo_response(request_text, mode_notice=notice)
        except Exception as e:
            logger.exception("Unexpected error during AI analysis: %s", type(e).__name__)
            return _build_demo_response(
                request_text,
                mode_notice="Sample Mode (Fallback): AI provider unavailable; showing deterministic local analysis.",
            )

    async def _call_nvidia_api(self, request_text: str) -> Optional[str]:
        """Call the NVIDIA Nemotron API for structured analysis."""
        cfg = _get_config()
        api_key = cfg["api_key"]
        if not api_key:
            raise ValueError("NVIDIA_API_KEY not configured")

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        payload: Dict[str, Any] = {
            "model": cfg["model"],
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_analysis_user_prompt(request_text)},
            ],
            "temperature": 0.0,
            "max_tokens": 2000,
            "response_format": {"type": "json_object"},
        }
        if "nemotron" in cfg["model"].lower():
            # Disable multi-minute reasoning trace for fast, deterministic JSON output
            payload["chat_template_kwargs"] = {"enable_thinking": False}

        last_error: Optional[Exception] = None
        retries = max(1, self.max_retries)

        for attempt in range(retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    resp = await client.post(
                        f"{cfg['base_url']}/chat/completions",
                        headers=headers,
                        json=payload,
                    )
                    resp.raise_for_status()
                    data = resp.json()

                    choices = data.get("choices", [])
                    if not choices:
                        raise ValueError("No choices in AI response")

                    raw_text = choices[0].get("message", {}).get("content", "")
                    if not raw_text:
                        raise ValueError("Empty content in AI response")

                    return raw_text

            except httpx.HTTPError as e:
                last_error = e
                if attempt < retries - 1:
                    wait_time = (2 ** attempt) * 0.5
                    logger.warning(
                        "NVIDIA API attempt %d failed (%s); retrying in %.1fs",
                        attempt + 1,
                        type(e).__name__,
                        wait_time,
                    )
                    await asyncio.sleep(wait_time)

        logger.error("NVIDIA API failed after %d attempts", retries)
        if last_error is not None:
            raise last_error
        return None

    def _process_ai_output(
        self, request_text: str, raw_response: str
    ) -> AnalyzeResponse:
        """Process and deterministically validate the AI model's raw JSON output."""
        parsed = _parse_ai_response(raw_response)
        if parsed is None:
            logger.warning("Failed to parse AI response; falling back to labeled sample mode")
            return _build_demo_response(
                request_text,
                mode_notice="Sample Mode (Fallback): AI provider returned invalid JSON; showing deterministic local analysis.",
            )

        raw_confirmed = _coerce_finding_list(
            parsed.get("confirmed_findings"), FindingStatus.CONFIRMED
        )
        raw_unclear = _coerce_finding_list(
            parsed.get("unclear_findings"), FindingStatus.UNCLEAR
        )
        raw_missing = _coerce_finding_list(
            parsed.get("missing_findings"), FindingStatus.MISSING
        )

        # Enforce Critical Evidence Rule via deterministic validators
        validation = validate_findings(
            raw_confirmed, raw_unclear, raw_missing, request_text
        )
        confirmed_findings = validation["confirmed"]
        unclear_findings = validation["unclear"]
        missing_findings = validation["missing"]

        # Merge AI-reported vague language with deterministic extraction
        vague_language = _coerce_str_list(parsed.get("vague_language"))
        seen_vague = {v.lower() for v in vague_language}
        for phrase in extract_vague_language(request_text):
            if phrase.lower() not in seen_vague:
                seen_vague.add(phrase.lower())
                vague_language.append(phrase)

        unresolved_decisions = _coerce_str_list(parsed.get("unresolved_decisions"))
        client_questions = _coerce_str_list(parsed.get("client_questions"))
        deliverables_checklist = _coerce_str_list(parsed.get("deliverables_checklist"))

        editable_brief = parsed.get("editable_brief")
        if not isinstance(editable_brief, str) or not editable_brief.strip():
            confirmed_summary = (
                "; ".join(f.detail for f in confirmed_findings)
                if confirmed_findings
                else "To be confirmed"
            )
            editable_brief = f"Brief: {confirmed_summary} — Unresolved details: To be confirmed."

        if (
            not confirmed_findings
            and not unclear_findings
            and not missing_findings
            and not client_questions
        ):
            logger.warning("AI output yielded no usable findings; falling back to sample mode")
            return _build_demo_response(
                request_text,
                mode_notice="Sample Mode (Fallback): AI provider output had no usable findings; showing deterministic local analysis.",
            )

        return AnalyzeResponse(
            original_request=request_text,
            confirmed_findings=confirmed_findings,
            unclear_findings=unclear_findings,
            missing_findings=missing_findings,
            vague_language=vague_language,
            unresolved_decisions=unresolved_decisions,
            client_questions=client_questions,
            editable_brief=editable_brief,
            deliverables_checklist=deliverables_checklist,
            analysis_mode="ai",
            mode_notice="Live AI analysis validated by BriefReady's deterministic substring rules.",
        )

    async def health_check(self) -> HealthResponse:
        """Check the health of the AI service."""
        cfg = _get_config()
        if self.demo_mode or cfg["demo_mode"]:
            return HealthResponse(status="demo_mode")
        if self._is_provider_available():
            return HealthResponse(status="healthy")
        return HealthResponse(status="no_provider_key")


# Shared singleton instance
ai_service = AIService()
