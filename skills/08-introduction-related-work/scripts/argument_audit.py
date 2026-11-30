#!/usr/bin/env python3
"""Audit evidence, argumentative closure, and prose coverage for scholarly introductions."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

GENERIC = ["has attracted widespread attention", "is of great significance", "in recent years",
           "近年来受到广泛关注", "具有重要意义"]
HIGH_RISK = [r"\b(first|novel|unprecedented|state[- ]of[- ]the[- ]art|outperform(?:s|ed)?)\b",
             r"首次|首创|前所未有|最先进|显著优于|全面优于"]
EVIDENCE_TYPES = {"quotation", "table", "figure", "metadata", "calculation", "inference"}


def normalized(text):
    return re.sub(r"\s+", " ", str(text)).strip().casefold()


def evidence_errors(items, owner, expected_support, manuscript=False):
    errors = []
    if not isinstance(items, list) or not items:
        return [f"{owner}: evidence required"]
    for i, item in enumerate(items):
        here = f"{owner}[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{here}: not an object")
            continue
        required = ["source_id", "locator", "excerpt_or_value", "supports", "evidence_type", "confidence"]
        if manuscript:
            required.append("manuscript_section")
        for field in required:
            if item.get(field) in (None, ""):
                errors.append(f"{here}: {field} required")
        if item.get("supports") != expected_support:
            errors.append(f"{here}: supports must equal {expected_support}")
        if item.get("evidence_type") not in EVIDENCE_TYPES:
            errors.append(f"{here}: evidence_type invalid")
        confidence = item.get("confidence")
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0 <= confidence <= 1:
            errors.append(f"{here}: confidence must be a number in [0,1]")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--draft", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("/app/output/argument_audit.json"))
    args = parser.parse_args()
    data = json.loads(args.matrix.read_text(encoding="utf-8"))
    draft_raw = args.draft.read_text(encoding="utf-8")
    draft = normalized(draft_raw)
    errors, warnings = [], []
    if not isinstance(data, dict):
        raise SystemExit("argument matrix root must be an object")
    works, claims = data.get("works", []), data.get("claims", [])
    gaps, contributions = data.get("gaps", []), data.get("contributions", [])
    for field, value in (("works", works), ("claims", claims), ("gaps", gaps), ("contributions", contributions)):
        if not isinstance(value, list):
            errors.append(f"{field}: list required")
    works = works if isinstance(works, list) else []
    claims = claims if isinstance(claims, list) else []
    gaps = gaps if isinstance(gaps, list) else []
    contributions = contributions if isinstance(contributions, list) else []

    work_ids, citation_keys, axes = set(), set(), {}
    for i, work in enumerate(works):
        owner = f"works[{i}]"
        if not isinstance(work, dict):
            errors.append(f"{owner}: not an object")
            continue
        work_id, citation_key = work.get("id"), work.get("citation_key")
        if not work_id or not citation_key or not work.get("method") or not work.get("limitation"):
            errors.append(f"{owner}: id/citation_key/method/limitation required")
        if work_id in work_ids:
            errors.append(f"{owner}: duplicate work id {work_id}")
        if citation_key in citation_keys:
            errors.append(f"{owner}: duplicate citation_key {citation_key}")
        work_ids.add(work_id)
        citation_keys.add(citation_key)
        comparison_axes = work.get("comparison_axes")
        if not isinstance(comparison_axes, list) or not comparison_axes:
            errors.append(f"{owner}: comparison_axes non-empty list required")
        else:
            for axis in comparison_axes:
                axes.setdefault(axis, set()).add(work_id)
        errors += evidence_errors(work.get("evidence"), f"{owner}.evidence", work_id)
        citation_token = work.get("draft_citation")
        if not citation_token:
            errors.append(f"{owner}: draft_citation required")
        elif normalized(citation_token) not in draft:
            errors.append(f"{owner}: draft_citation not found in draft")
    if works and not any(len(group) >= 2 for group in axes.values()):
        errors.append("works: no comparison axis shared by at least two works")

    claim_ids = set()
    for i, claim in enumerate(claims):
        owner = f"claims[{i}]"
        if not isinstance(claim, dict):
            errors.append(f"{owner}: not an object")
            continue
        claim_id, sources = claim.get("id"), claim.get("source_work_ids")
        if not claim_id or not claim.get("text") or not isinstance(sources, list) or not sources:
            errors.append(f"{owner}: id/text/source_work_ids required")
            continue
        if claim_id in claim_ids:
            errors.append(f"{owner}: duplicate id {claim_id}")
        claim_ids.add(claim_id)
        unknown = set(sources) - work_ids
        if unknown:
            errors.append(f"{owner}: unknown work ids {sorted(unknown)}")
        errors += evidence_errors(claim.get("evidence"), f"{owner}.evidence", claim_id)
        anchor = claim.get("draft_anchor")
        if not anchor or normalized(anchor) not in draft:
            errors.append(f"{owner}: draft_anchor missing from draft")

    gap_ids = set()
    for i, gap in enumerate(gaps):
        owner = f"gaps[{i}]"
        if not isinstance(gap, dict):
            errors.append(f"{owner}: not an object")
            continue
        gap_id, derived = gap.get("id"), gap.get("derived_from_claim_ids")
        if not gap_id or not gap.get("text") or not gap.get("scope") or not isinstance(derived, list) or not derived:
            errors.append(f"{owner}: id/text/scope/derived_from_claim_ids required")
            continue
        if gap_id in gap_ids:
            errors.append(f"{owner}: duplicate id {gap_id}")
        gap_ids.add(gap_id)
        unknown = set(derived) - claim_ids
        if unknown:
            errors.append(f"{owner}: unknown supporting claims {sorted(unknown)}")
        if not gap.get("derivation"):
            errors.append(f"{owner}: explicit derivation required")
        anchor = gap.get("draft_anchor")
        if not anchor or normalized(anchor) not in draft:
            errors.append(f"{owner}: draft_anchor missing from draft")

    contribution_ids, covered_gaps = set(), set()
    for i, contribution in enumerate(contributions):
        owner = f"contributions[{i}]"
        if not isinstance(contribution, dict):
            errors.append(f"{owner}: not an object")
            continue
        contribution_id, mapped_gaps = contribution.get("id"), contribution.get("gap_ids")
        if not contribution_id or not contribution.get("text") or not isinstance(mapped_gaps, list) or not mapped_gaps:
            errors.append(f"{owner}: id/text/gap_ids required")
            continue
        if contribution_id in contribution_ids:
            errors.append(f"{owner}: duplicate id {contribution_id}")
        contribution_ids.add(contribution_id)
        unknown = set(mapped_gaps) - gap_ids
        if unknown:
            errors.append(f"{owner}: unknown gap ids {sorted(unknown)}")
        covered_gaps.update(mapped_gaps)
        errors += evidence_errors(contribution.get("manuscript_evidence"), f"{owner}.manuscript_evidence", contribution_id, manuscript=True)
        anchor = contribution.get("draft_anchor")
        if not anchor or normalized(anchor) not in draft:
            errors.append(f"{owner}: draft_anchor missing from draft")
    for gap_id in gap_ids - covered_gaps:
        errors.append(f"gaps: {gap_id} is not addressed by any contribution")

    for phrase in GENERIC:
        if normalized(phrase) in draft:
            warnings.append(f"generic framing phrase requires concrete replacement: {phrase}")
    reviews = data.get("risk_reviews", [])
    reviewed_phrases = {normalized(x.get("phrase")) for x in reviews if isinstance(x, dict) and x.get("decision") and x.get("evidence_ids")}
    for pattern in HIGH_RISK:
        for match in re.finditer(pattern, draft_raw, flags=re.IGNORECASE):
            phrase = normalized(match.group(0))
            if phrase not in reviewed_phrases:
                errors.append(f"high-risk wording lacks risk_review: {match.group(0)}")
    if len(works) < 2:
        warnings.append("related-work comparison contains fewer than two works")
    if not gaps:
        errors.append("no evidence-derived research gap")
    if not contributions:
        errors.append("no grounded contributions")
    report = {"valid": not errors, "counts": {"works": len(works), "claims": len(claims), "gaps": len(gaps), "contributions": len(contributions)},
              "comparison_axes": {str(k): sorted(v) for k, v in axes.items()}, "errors": errors, "warnings": warnings}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"valid": not errors, "report": str(args.out)}, ensure_ascii=False))
    raise SystemExit(0 if not errors else 2)


if __name__ == "__main__":
    main()
