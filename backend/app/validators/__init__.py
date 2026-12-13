"""Deterministic validation rules for BriefReady findings."""

import re
from typing import Any, Dict, List, Set, Tuple

from ..prompts import VAGUE_PHRASES
from ..schemas.request import Finding, FindingStatus

VALID_CATEGORIES = {
    "deliverable",
    "feature",
    "constraint",
    "deadline",
    "responsibility",
    "acceptance_criteria",
}


def contains_vague_language(text: str) -> bool:
    """Return True if text contains any tracked vague language phrase (whole-word, case-insensitive)."""
    if not text:
        return False
    lower = text.lower()
    return any(
        re.search(r"\b" + re.escape(phrase) + r"\b", lower)
        for phrase in VAGUE_PHRASES
    )


def extract_vague_language(text: str) -> List[str]:
    """Extract all vague language phrases found in text, preserving first-seen casing."""
    found: List[str] = []
    seen_lower: Set[str] = set()
    for phrase in VAGUE_PHRASES:
        pattern = re.compile(r"\b" + re.escape(phrase) + r"\b", re.IGNORECASE)
        match = pattern.search(text)
        if match:
            matched_text = match.group(0)
            if matched_text.lower() not in seen_lower:
                seen_lower.add(matched_text.lower())
                found.append(matched_text)
    return found


def validate_exact_quote(finding: Finding, request_text: str) -> bool:
    """Validate that a Confirmed or Unclear finding's evidence is an exact substring of the request.

    Raises ValueError if evidence cannot be verified.
    """
    if finding.status == FindingStatus.MISSING:
        return True

    if not finding.evidence:
        raise ValueError(
            f"Finding status '{finding.status}' requires verbatim evidence, but none was provided."
        )

    if finding.evidence not in request_text:
        raise ValueError(
            f"Evidence not found in request text: '{finding.evidence[:80]}'"
        )

    return True


def validate_status_consistency(findings: List[Finding]) -> List[Finding]:
    """Ensure status consistency across a list of findings.

    - Missing findings must always have empty evidence.
    - Confirmed findings whose evidence contains vague language are downgraded to unclear.
    """
    validated: List[Finding] = []
    for f in findings:
        if f.status == FindingStatus.MISSING:
            validated.append(
                f.model_copy(update={"evidence": ""}) if f.evidence else f
            )
            continue

        if f.status == FindingStatus.CONFIRMED and contains_vague_language(f.evidence):
            rationale = f.rationale
            if "vague" not in rationale.lower():
                rationale = (
                    f"{rationale} (Downgraded to unclear due to vague language.)"
                    if rationale
                    else "Contains vague language; cannot confirm without specifics."
                )
            validated.append(
                f.model_copy(
                    update={"status": FindingStatus.UNCLEAR, "rationale": rationale}
                )
            )
            continue

        validated.append(f)
    return validated


def check_duplicate_findings(findings: List[Finding]) -> List[Finding]:
    """Remove duplicate findings.

    Findings with evidence are deduplicated by normalized evidence text;
    missing findings (which have empty evidence) are deduplicated by (category, detail).
    """
    seen_evidence: Set[str] = set()
    seen_missing: Set[Tuple[str, str]] = set()
    deduped: List[Finding] = []

    for f in findings:
        if f.evidence:
            ev_key = f.evidence.strip()[:150]
            if ev_key in seen_evidence:
                continue
            seen_evidence.add(ev_key)
        else:
            missing_key = (f.category.strip().lower(), f.detail.strip().lower())
            if missing_key in seen_missing:
                continue
            seen_missing.add(missing_key)
        deduped.append(f)

    return deduped


def validate_findings(
    confirmed: List[Finding],
    unclear: List[Finding],
    missing: List[Finding],
    request_text: str,
) -> Dict[str, Any]:
    """Run all deterministic validations on findings and enforce the Critical Evidence Rule.

    - Confirmed/Unclear findings without exact verbatim substring evidence are rejected.
    - Confirmed findings with vague language in their evidence are downgraded to Unclear.
    - Missing findings have any non-empty evidence cleared.
    - Duplicates are removed cleanly.
    """
    errors: List[str] = []
    valid_confirmed: List[Finding] = []
    valid_unclear: List[Finding] = []
    valid_missing: List[Finding] = []

    # Validate confirmed findings
    for f in confirmed:
        item = f.model_copy(update={"status": FindingStatus.CONFIRMED})
        try:
            validate_exact_quote(item, request_text)
        except ValueError as e:
            errors.append(f"Confirmed finding rejected: {e}")
            continue

        if contains_vague_language(item.evidence):
            rationale = (
                f"{item.rationale} (Downgraded from confirmed: contains vague language.)"
                if item.rationale
                else "Contains vague language; cannot confirm without specifics."
            )
            valid_unclear.append(
                item.model_copy(
                    update={"status": FindingStatus.UNCLEAR, "rationale": rationale}
                )
            )
        else:
            valid_confirmed.append(item)

    # Validate unclear findings
    for f in unclear:
        item = f.model_copy(update={"status": FindingStatus.UNCLEAR})
        try:
            validate_exact_quote(item, request_text)
        except ValueError as e:
            errors.append(f"Unclear finding rejected: {e}")
            continue
        valid_unclear.append(item)

    # Validate missing findings (clear any non-empty evidence per TC-14)
    for f in missing:
        if f.evidence:
            errors.append(
                f"Missing finding had non-empty evidence cleared: {f.detail[:50]}"
            )
        valid_missing.append(
            f.model_copy(update={"status": FindingStatus.MISSING, "evidence": ""})
        )

    # Deduplicate across each bucket (and avoid repeating same evidence in confirmed & unclear)
    valid_confirmed = check_duplicate_findings(valid_confirmed)
    confirmed_ev = {f.evidence.strip()[:150] for f in valid_confirmed if f.evidence}
    valid_unclear = check_duplicate_findings(
        [f for f in valid_unclear if f.evidence.strip()[:150] not in confirmed_ev]
    )
    valid_missing = check_duplicate_findings(valid_missing)

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "confirmed_count": len(valid_confirmed),
        "unclear_count": len(valid_unclear),
        "missing_count": len(valid_missing),
        "confirmed": valid_confirmed,
        "unclear": valid_unclear,
        "missing": valid_missing,
    }
