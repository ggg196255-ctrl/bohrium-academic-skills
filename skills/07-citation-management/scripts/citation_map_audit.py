#!/usr/bin/env python3
"""Validate a format-independent, claim-level citation and reference map."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SUPPORT = {"direct", "partial", "contextual", "contradictory", "unverifiable", "not_checked"}
STATES = {"complete", "partial", "not_reported", "not_applicable"}


def norm(value):
    return re.sub(r"[^a-z0-9]+", "", str(value).casefold())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--map", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("/app/output/citation_map_audit.json"))
    args = parser.parse_args()
    data = json.loads(args.map.read_text(encoding="utf-8"))
    errors, warnings = [], []
    records = data.get("records", [])
    points = data.get("citation_points", [])
    decisions = data.get("merge_decisions", [])
    coverage = data.get("coverage", [])
    for name, value in (("records", records), ("citation_points", points), ("merge_decisions", decisions), ("coverage", coverage)):
        if not isinstance(value, list):
            errors.append(f"{name}: list required")
    records = records if isinstance(records, list) else []
    points = points if isinstance(points, list) else []
    decisions = decisions if isinstance(decisions, list) else []
    coverage = coverage if isinstance(coverage, list) else []

    record_ids, doi_map, title_map = set(), {}, {}
    for index, record in enumerate(records):
        owner = f"records[{index}]"
        if not isinstance(record, dict) or not record.get("id") or not record.get("title"):
            errors.append(f"{owner}: id/title required")
            continue
        record_id = record["id"]
        if record_id in record_ids:
            errors.append(f"{owner}: duplicate id {record_id}")
        record_ids.add(record_id)
        if not record.get("authors") or not record.get("year"):
            warnings.append(f"{owner}: author/year incomplete")
        doi, title = norm(record.get("doi", "")), norm(record.get("title", ""))
        if doi:
            if doi in doi_map:
                warnings.append(f"duplicate DOI candidate: {doi_map[doi]}, {record_id}")
            doi_map[doi] = record_id
        if title:
            if title in title_map:
                warnings.append(f"duplicate title candidate: {title_map[title]}, {record_id}")
            title_map[title] = record_id
        if record.get("verification_status") not in {"verified", "failed", "not_checked"}:
            warnings.append(f"{owner}: verification_status missing or invalid")

    cited = set()
    for index, point in enumerate(points):
        owner = f"citation_points[{index}]"
        if not isinstance(point, dict) or not point.get("id") or not point.get("manuscript_locator") or not point.get("claim"):
            errors.append(f"{owner}: id/manuscript_locator/claim required")
            continue
        linked = point.get("record_ids")
        if not isinstance(linked, list) or not linked:
            errors.append(f"{owner}: record_ids must be non-empty")
            continue
        unknown = set(linked) - record_ids
        if unknown:
            errors.append(f"{owner}: unknown record ids {sorted(unknown)}")
        cited.update(linked)
        if point.get("support_status") not in SUPPORT:
            errors.append(f"{owner}: invalid support_status")
        if point.get("support_status") in {"direct", "partial", "contradictory"} and not point.get("evidence"):
            errors.append(f"{owner}: evidence required for support status {point.get('support_status')}")

    for index, decision in enumerate(decisions):
        owner = f"merge_decisions[{index}]"
        if not isinstance(decision, dict) or decision.get("decision") not in {"merge", "keep_separate", "version_link", "unresolved"}:
            errors.append(f"{owner}: valid decision required")
            continue
        involved = decision.get("record_ids", [])
        if not isinstance(involved, list) or len(involved) < 2 or set(involved) - record_ids:
            errors.append(f"{owner}: two or more known record_ids required")
        if not decision.get("basis"):
            errors.append(f"{owner}: basis required")

    if not coverage:
        errors.append("coverage matrix is empty")
    for index, row in enumerate(coverage):
        owner = f"coverage[{index}]"
        if not isinstance(row, dict) or not row.get("field") or row.get("status") not in STATES:
            errors.append(f"{owner}: field and valid status required")
        elif row["status"] in {"partial", "not_reported"} and not row.get("reason"):
            errors.append(f"{owner}: partial/not_reported requires reason")

    report = {
        "valid": not errors,
        "counts": {"records": len(records), "citation_points": len(points), "merge_decisions": len(decisions), "coverage": len(coverage)},
        "uncited_record_ids": sorted(record_ids - cited),
        "errors": errors,
        "warnings": warnings,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"valid": not errors, "report": str(args.out), "errors": len(errors), "warnings": len(warnings)}, ensure_ascii=False))
    raise SystemExit(0 if not errors else 2)


if __name__ == "__main__":
    main()
