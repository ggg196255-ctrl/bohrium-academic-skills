#!/usr/bin/env python3
"""Audit evidence, argumentative closure, and draft coverage without over-constraining prose."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

GENERIC = ["has attracted widespread attention", "is of great significance", "in recent years",
           "近年来受到广泛关注", "具有重要意义"]
HIGH_RISK = re.compile(r"\b(first|novel|unprecedented|state[- ]of[- ]the[- ]art|outperform(?:s|ed)?)\b|首次|首创|前所未有|最先进|显著优于|全面优于", re.I)


def norm(value):
    return re.sub(r"\s+", " ", str(value)).strip().casefold()


def evidence_errors(items, owner):
    if not isinstance(items, list) or not items:
        return [f"{owner}: evidence required"]
    errors = []
    for index, item in enumerate(items):
        here = f"{owner}[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{here}: not an object")
            continue
        for field in ("source_id", "locator", "excerpt_or_value"):
            if item.get(field) in (None, ""):
                errors.append(f"{here}: {field} required")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--draft", type=Path)
    parser.add_argument("--out", type=Path, default=Path("/app/output/argument_audit.json"))
    args = parser.parse_args()
    data = json.loads(args.matrix.read_text(encoding="utf-8"))
    errors, warnings = [], []
    if not isinstance(data, dict):
        raise SystemExit("matrix root must be an object")
    works, claims = data.get("works", []), data.get("claims", [])
    gaps, contributions = data.get("gaps", []), data.get("contributions", [])
    for name, value in (("works", works), ("claims", claims), ("gaps", gaps), ("contributions", contributions)):
        if not isinstance(value, list):
            errors.append(f"{name}: list required")
    works = works if isinstance(works, list) else []
    claims = claims if isinstance(claims, list) else []
    gaps = gaps if isinstance(gaps, list) else []
    contributions = contributions if isinstance(contributions, list) else []

    work_ids, citation_keys, axes = set(), set(), {}
    for index, work in enumerate(works):
        owner = f"works[{index}]"
        if not isinstance(work, dict):
            errors.append(f"{owner}: not an object")
            continue
        work_id, citation_key = work.get("id"), work.get("citation_key")
        if not work_id or not citation_key or not work.get("locator") or not work.get("method") or not work.get("limitation"):
            errors.append(f"{owner}: id/citation_key/locator/method/limitation required")
            continue
        if work_id in work_ids:
            errors.append(f"{owner}: duplicate id {work_id}")
        if citation_key in citation_keys:
            errors.append(f"{owner}: duplicate citation_key {citation_key}")
        work_ids.add(work_id)
        citation_keys.add(citation_key)
        errors += evidence_errors(work.get("evidence"), f"{owner}.evidence")
        comparison_axes = work.get("comparison_axes", [])
        if not comparison_axes:
            warnings.append(f"{owner}: comparison_axes absent")
        for axis in comparison_axes if isinstance(comparison_axes, list) else []:
            axes.setdefault(str(axis), set()).add(work_id)
    if len(works) >= 2 and not any(len(group) >= 2 for group in axes.values()):
        warnings.append("no comparison axis currently groups at least two works")

    claim_ids = set()
    for index, claim in enumerate(claims):
        owner = f"claims[{index}]"
        if not isinstance(claim, dict) or not claim.get("id") or not claim.get("text") or not claim.get("source_work_ids"):
            errors.append(f"{owner}: id/text/source_work_ids required")
            continue
        claim_id = claim["id"]
        if claim_id in claim_ids:
            errors.append(f"{owner}: duplicate id {claim_id}")
        claim_ids.add(claim_id)
        unknown = set(claim["source_work_ids"]) - work_ids
        if unknown:
            errors.append(f"{owner}: unknown work ids {sorted(unknown)}")
        errors += evidence_errors(claim.get("evidence"), f"{owner}.evidence")

    gap_ids = set()
    for index, gap in enumerate(gaps):
        owner = f"gaps[{index}]"
        if not isinstance(gap, dict) or not gap.get("id") or not gap.get("text") or not gap.get("scope") or not gap.get("derived_from_claim_ids"):
            errors.append(f"{owner}: id/text/scope/derived_from_claim_ids required")
            continue
        gap_id = gap["id"]
        if gap_id in gap_ids:
            errors.append(f"{owner}: duplicate id {gap_id}")
        gap_ids.add(gap_id)
        unknown = set(gap["derived_from_claim_ids"]) - claim_ids
        if unknown:
            errors.append(f"{owner}: unknown supporting claims {sorted(unknown)}")
        if not gap.get("derivation"):
            warnings.append(f"{owner}: explicit derivation is absent")

    contribution_ids, covered_gaps = set(), set()
    for index, contribution in enumerate(contributions):
        owner = f"contributions[{index}]"
        if not isinstance(contribution, dict) or not contribution.get("id") or not contribution.get("text"):
            errors.append(f"{owner}: id/text required")
            continue
        contribution_id = contribution["id"]
        if contribution_id in contribution_ids:
            errors.append(f"{owner}: duplicate id {contribution_id}")
        contribution_ids.add(contribution_id)
        errors += evidence_errors(contribution.get("manuscript_evidence"), f"{owner}.manuscript_evidence")
        mapped = contribution.get("gap_ids", [])
        if not mapped:
            warnings.append(f"{owner}: gap_ids absent")
        unknown = set(mapped) - gap_ids
        if unknown:
            errors.append(f"{owner}: unknown gap ids {sorted(unknown)}")
        covered_gaps.update(mapped)
    for gap_id in gap_ids - covered_gaps:
        warnings.append(f"gap {gap_id} is not mapped to a contribution")

    if args.draft:
        draft = args.draft.read_text(encoding="utf-8")
        folded = norm(draft)
        for phrase in GENERIC:
            if norm(phrase) in folded:
                warnings.append(f"generic framing requires concrete replacement: {phrase}")
        for match in HIGH_RISK.finditer(draft):
            warnings.append(f"high-risk wording requires evidence review: {match.group(0)}")
        for citation_key in citation_keys:
            if norm(citation_key) not in folded:
                warnings.append(f"citation key not found in draft: {citation_key}")
        for collection_name, collection in (("claims", claims), ("gaps", gaps), ("contributions", contributions)):
            for index, item in enumerate(collection):
                if isinstance(item, dict) and item.get("draft_anchor") and norm(item["draft_anchor"]) not in folded:
                    warnings.append(f"{collection_name}[{index}]: draft_anchor not found")

    if len(works) < 2:
        warnings.append("fewer than two works are available for comparison")
    if not gaps:
        errors.append("no evidence-derived research gap")
    if not contributions:
        errors.append("no manuscript-grounded contribution")
    report = {"valid": not errors,
              "counts": {"works": len(works), "claims": len(claims), "gaps": len(gaps), "contributions": len(contributions)},
              "comparison_axes": {key: sorted(value) for key, value in axes.items()},
              "errors": errors, "warnings": warnings}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"valid": not errors, "report": str(args.out), "errors": len(errors), "warnings": len(warnings)}, ensure_ascii=False))
    raise SystemExit(0 if not errors else 2)


if __name__ == "__main__":
    main()
