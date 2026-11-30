#!/usr/bin/env python3
"""Verify that note evidence resolves to extracted source blocks."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def norm(value: object) -> str:
    return re.sub(r"[^\w\d]+", " ", str(value).casefold(), flags=re.UNICODE).strip()


def load_index(path: Path) -> dict[str, dict]:
    rows = {}
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        row = json.loads(line)
        block_id = str(row.get("block_id", "")).strip()
        if not block_id:
            raise ValueError(f"source index line {line_no} lacks block_id")
        if block_id in rows:
            raise ValueError(f"duplicate source block_id: {block_id}")
        rows[block_id] = row
    if not rows:
        raise ValueError("source index is empty")
    return rows


def evidence_groups(notes: dict):
    question = notes.get("research_question")
    if isinstance(question, dict):
        yield "research_question", question.get("evidence", [])
    methods = notes.get("methods")
    if isinstance(methods, dict) and any(methods.get(key) for key in ("design", "data_or_materials", "procedure", "conditions")):
        yield "methods", methods.get("evidence", [])
    for field in ("findings", "limitations", "notes"):
        rows = notes.get(field, [])
        if not isinstance(rows, list):
            continue
        for index, row in enumerate(rows):
            if isinstance(row, dict) and row.get("type") != "inference":
                yield f"{field}[{index}]", row.get("evidence", [])


def check(notes_path: Path, index_path: Path) -> dict:
    notes = json.loads(notes_path.read_text(encoding="utf-8"))
    index = load_index(index_path)
    errors, warnings, checked = [], [], 0
    for owner, evidence in evidence_groups(notes):
        if not isinstance(evidence, list):
            errors.append(f"{owner}: evidence must be a list")
            continue
        for item_index, item in enumerate(evidence):
            label = f"{owner}.evidence[{item_index}]"
            if not isinstance(item, dict):
                errors.append(f"{label}: evidence must be an object")
                continue
            block_id = str(item.get("block_id", "")).strip()
            if not block_id:
                errors.append(f"{label}: missing block_id")
                continue
            block = index.get(block_id)
            if block is None:
                errors.append(f"{label}: unknown block_id {block_id}")
                continue
            checked += 1
            excerpt = norm(item.get("excerpt_or_value", ""))
            source_text = norm(block.get("text", ""))
            evidence_type = item.get("evidence_type")
            if evidence_type == "direct" and excerpt and excerpt not in source_text:
                errors.append(f"{label}: direct excerpt does not occur in {block_id}")
            elif evidence_type in {"calculated", "indirect", "inference", "conflicting"} and excerpt and excerpt not in source_text:
                warnings.append(f"{label}: derived evidence is not a verbatim span; explain the derivation")
            locator = str(item.get("locator", "")).strip()
            source_locator = str(block.get("locator", "")).strip()
            if locator and source_locator and norm(source_locator) not in norm(locator):
                warnings.append(f"{label}: locator '{locator}' does not mention indexed locator '{source_locator}'")
    report = {
        "valid": not errors,
        "evidence_links_checked": checked,
        "source_blocks": len(index),
        "errors": errors,
        "warnings": warnings,
    }
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--notes", type=Path, default=Path("/app/work/notes.json"))
    parser.add_argument("--source-index", type=Path, default=Path("/app/work/source_digest/source_index.jsonl"))
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = check(args.notes, args.source_index)
    if args.report:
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
