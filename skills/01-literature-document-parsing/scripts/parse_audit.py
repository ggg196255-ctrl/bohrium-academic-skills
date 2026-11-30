#!/usr/bin/env python3
"""Audit a reconstructed PDF structure, evidence ledger, and field coverage."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


ID_PATTERN = re.compile(r"^p\d{3,}-[a-z]+\d+(?:-[a-z]+\d+)*$", re.IGNORECASE)


def normalized(value: object) -> str:
    return re.sub(r"[^\w\d]+", " ", str(value).casefold(), flags=re.UNICODE).strip()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f"{path.name}:{line_no} must contain an object")
        rows.append(row)
    return rows


def elements_from_page(page: dict) -> list[dict]:
    result = []
    stack = list(page.get("elements", []))
    while stack:
        item = stack.pop(0)
        if not isinstance(item, dict):
            continue
        result.append(item)
        for key in ("children", "rows", "cells"):
            children = item.get(key, [])
            if isinstance(children, list):
                stack.extend(child for child in children if isinstance(child, dict))
    return result


def audit(pages_path: Path, structure_path: Path, evidence_path: Path, coverage_path: Path) -> dict:
    probe_rows = load_jsonl(pages_path)
    structure = load_json(structure_path)
    evidence = load_jsonl(evidence_path)
    coverage_data = load_json(coverage_path)
    coverage = coverage_data.get("rows", []) if isinstance(coverage_data, dict) else coverage_data
    errors, warnings = [], []

    probe_by_page = {int(row["page"]): row for row in probe_rows}
    expected_pages = set(probe_by_page)
    if len(expected_pages) != len(probe_rows):
        errors.append("pages.jsonl contains duplicate page numbers")

    structure_pages = structure.get("pages", []) if isinstance(structure, dict) else []
    if not isinstance(structure_pages, list) or not structure_pages:
        errors.append("structure.pages must be a non-empty list")
        structure_pages = []
    actual_pages, elements = set(), {}
    for index, page in enumerate(structure_pages):
        if not isinstance(page, dict):
            errors.append(f"structure.pages[{index}] must be an object")
            continue
        try:
            number = int(page.get("page"))
        except (TypeError, ValueError):
            errors.append(f"structure.pages[{index}] has an invalid page number")
            continue
        if number in actual_pages:
            errors.append(f"duplicate reconstructed page: {number}")
        actual_pages.add(number)
        if page.get("route") not in {"text", "ocr", "mixed"}:
            errors.append(f"page {number}: route must be text, ocr, or mixed")
        probe_route = probe_by_page.get(number, {}).get("route")
        if probe_route and page.get("route") != probe_route:
            errors.append(f"page {number}: reconstructed route {page.get('route')} disagrees with probe route {probe_route}")
        if page.get("verified") is not True:
            errors.append(f"page {number}: verified must be true before success")
        probe_warnings = probe_by_page.get(number, {}).get("warnings", [])
        if probe_warnings and page.get("verified") is True and not str(page.get("verification_note", "")).strip():
            errors.append(f"page {number}: risky page requires a verification_note describing the visual/manual check")
        for element in elements_from_page(page):
            element_id = str(element.get("id", "")).strip()
            if not ID_PATTERN.match(element_id):
                errors.append(f"page {number}: invalid stable element id '{element_id}'")
                continue
            if element_id in elements:
                errors.append(f"duplicate element id: {element_id}")
            elements[element_id] = {"page": number, "element": element}
            kind = str(element.get("type", "")).lower()
            if kind == "table" and not (element.get("cells") or element.get("html") or element.get("rows")):
                errors.append(f"{element_id}: table lacks cell/row structure")
            if kind in {"figure", "table"} and not str(element.get("caption", "")).strip():
                warnings.append(f"{element_id}: {kind} has no caption")

    missing_pages = sorted(expected_pages - actual_pages)
    extra_pages = sorted(actual_pages - expected_pages)
    if missing_pages:
        errors.append(f"structure is missing pages: {missing_pages}")
    if extra_pages:
        errors.append(f"structure has unknown pages: {extra_pages}")

    evidence_ids = set()
    for index, item in enumerate(evidence):
        label = f"evidence[{index}]"
        evidence_id = str(item.get("id", item.get("evidence_id", ""))).strip()
        if not evidence_id:
            errors.append(f"{label}: missing id")
        elif evidence_id in evidence_ids:
            errors.append(f"{label}: duplicate id {evidence_id}")
        evidence_ids.add(evidence_id)
        locator = item.get("locator")
        element_id = str(locator.get("element_id", "") if isinstance(locator, dict) else locator or "").strip()
        if element_id not in elements:
            errors.append(f"{label}: locator does not resolve to a known element: {element_id}")
            continue
        excerpt = normalized(item.get("excerpt_or_value", ""))
        if not excerpt:
            errors.append(f"{label}: missing excerpt_or_value")
        if item.get("evidence_type") == "direct" and excerpt:
            page_text = normalized(probe_by_page[elements[element_id]["page"]].get("text", ""))
            element_text = normalized(elements[element_id]["element"].get("text", ""))
            if excerpt not in page_text and excerpt not in element_text:
                errors.append(f"{label}: direct excerpt is absent from its source page/element")

    if not isinstance(coverage, list) or not coverage:
        errors.append("coverage report must contain at least one row")
        coverage = []
    for index, row in enumerate(coverage):
        label = f"coverage[{index}]"
        if not isinstance(row, dict) or not str(row.get("field", "")).strip():
            errors.append(f"{label}: missing field")
            continue
        if row.get("status") not in {"complete", "partial", "not_reported", "not_applicable"}:
            errors.append(f"{label}: invalid status")
        cited = row.get("evidence_ids", [])
        if row.get("status") == "complete" and not cited:
            errors.append(f"{label}: complete row must cite evidence")
        for evidence_id in cited:
            if evidence_id not in evidence_ids:
                errors.append(f"{label}: unknown evidence id {evidence_id}")
        if row.get("status") in {"partial", "not_reported"} and not str(row.get("gap_reason", "")).strip():
            errors.append(f"{label}: partial/not_reported requires gap_reason")

    risky_pages = [row["page"] for row in probe_rows if row.get("warnings") or row.get("route") in {"ocr", "mixed"}]
    report = {
        "valid": not errors,
        "counts": {"pages": len(expected_pages), "elements": len(elements), "evidence": len(evidence), "coverage": len(coverage)},
        "risky_pages": risky_pages,
        "errors": errors,
        "warnings": warnings,
    }
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=Path, default=Path("/app/work/pdf_probe/pages.jsonl"))
    parser.add_argument("--structure", type=Path, default=Path("/app/output/structure.json"))
    parser.add_argument("--evidence", type=Path, default=Path("/app/output/evidence.jsonl"))
    parser.add_argument("--coverage", type=Path, default=Path("/app/output/coverage_report.json"))
    parser.add_argument("--report", type=Path, default=Path("/app/output/parse_audit.json"))
    args = parser.parse_args()
    report = audit(args.pages, args.structure, args.evidence, args.coverage)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["valid"] else 2)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
