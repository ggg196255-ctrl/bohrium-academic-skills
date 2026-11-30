#!/usr/bin/env python3
"""Initialize, validate, and render evidence-linked scientific notes."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


NOTE_TYPES = {"background", "question", "method", "data", "finding", "limitation", "definition", "conflict", "inference"}
COVERAGE_STATES = {"complete", "partial", "not_reported", "not_applicable"}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def case_id(case: dict) -> str:
    return str(case.get("case_id", case.get("id", "")))


def init_notes(case_path: Path, out_path: Path) -> None:
    case = load(case_path)
    notes = {
        "case_id": case_id(case),
        "source": {"id": "", "title": "", "authors": [], "year": None, "identifiers": {}, "path": ""},
        "outline": [],
        "research_question": {"text": "", "evidence": []},
        "methods": {"design": "", "data_or_materials": [], "procedure": [], "conditions": [], "evidence": []},
        "findings": [],
        "limitations": [],
        "notes": [],
        "coverage": [],
        "uncertainty": [],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(notes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "initialized", "path": str(out_path)}, ensure_ascii=False))


def evidence_errors(evidence, owner: str) -> list[str]:
    errors = []
    if not isinstance(evidence, list) or not evidence:
        return [f"{owner}: evidence must be a non-empty list"]
    for index, item in enumerate(evidence):
        if not isinstance(item, dict):
            errors.append(f"{owner}.evidence[{index}]: must be an object")
            continue
        if not str(item.get("locator", "")).strip():
            errors.append(f"{owner}.evidence[{index}]: missing locator")
        if not str(item.get("excerpt_or_value", "")).strip():
            errors.append(f"{owner}.evidence[{index}]: missing excerpt_or_value")
        if item.get("evidence_type") not in {"direct", "indirect", "calculated", "inference", "conflicting"}:
            errors.append(f"{owner}.evidence[{index}]: invalid evidence_type")
    return errors


def validate_notes(path: Path) -> dict:
    data = load(path)
    errors, warnings = [], []
    required = ["case_id", "source", "outline", "research_question", "methods", "findings", "limitations", "notes", "coverage", "uncertainty"]
    errors.extend(f"missing top-level key: {key}" for key in required if key not in data)
    if errors:
        return {"valid": False, "errors": errors, "warnings": warnings}

    source = data["source"]
    if not isinstance(source, dict) or not (source.get("id") or source.get("path") or source.get("title")):
        errors.append("source must identify the actual material")
    if not isinstance(data["outline"], list) or not data["outline"]:
        errors.append("outline must preserve at least one source section")
    question = data["research_question"]
    if not isinstance(question, dict) or not str(question.get("text", "")).strip():
        errors.append("research_question.text is empty")
    else:
        errors.extend(evidence_errors(question.get("evidence"), "research_question"))

    methods = data["methods"]
    if not isinstance(methods, dict):
        errors.append("methods must be an object")
    elif any(methods.get(key) for key in ("design", "data_or_materials", "procedure", "conditions")):
        errors.extend(evidence_errors(methods.get("evidence"), "methods"))
    else:
        warnings.append("methods are empty; confirm the source truly does not report methods")

    for index, finding in enumerate(data["findings"] if isinstance(data["findings"], list) else []):
        owner = f"findings[{index}]"
        if not isinstance(finding, dict) or not str(finding.get("claim", "")).strip():
            errors.append(f"{owner}: missing claim")
        else:
            errors.extend(evidence_errors(finding.get("evidence"), owner))
            if "conditions" not in finding:
                warnings.append(f"{owner}: conditions field is absent")

    ids = set()
    for index, note in enumerate(data["notes"] if isinstance(data["notes"], list) else []):
        owner = f"notes[{index}]"
        if not isinstance(note, dict):
            errors.append(f"{owner}: must be an object")
            continue
        note_id = str(note.get("id", "")).strip()
        if not note_id:
            errors.append(f"{owner}: missing id")
        elif note_id in ids:
            errors.append(f"{owner}: duplicate id {note_id}")
        ids.add(note_id)
        if note.get("type") not in NOTE_TYPES:
            errors.append(f"{owner}: invalid type")
        if not str(note.get("text", "")).strip():
            errors.append(f"{owner}: empty text")
        if note.get("type") == "inference":
            if not note.get("uncertainty"):
                errors.append(f"{owner}: inference requires uncertainty")
        else:
            errors.extend(evidence_errors(note.get("evidence"), owner))

    if not data["notes"]:
        errors.append("notes is empty")
    if not data["findings"]:
        warnings.append("findings is empty; confirm the source has no reportable finding")

    coverage = data["coverage"] if isinstance(data["coverage"], list) else []
    if not coverage:
        errors.append("coverage matrix is empty")
    for index, row in enumerate(coverage):
        owner = f"coverage[{index}]"
        if not isinstance(row, dict) or not str(row.get("field", "")).strip():
            errors.append(f"{owner}: missing field")
            continue
        if row.get("status") not in COVERAGE_STATES:
            errors.append(f"{owner}: invalid status")
        if row.get("status") in {"partial", "not_reported"} and not str(row.get("reason", "")).strip():
            errors.append(f"{owner}: partial/not_reported requires a reason")
        for note_id in row.get("note_ids", []):
            if note_id not in ids:
                errors.append(f"{owner}: unknown note_id {note_id}")

    return {"valid": not errors, "errors": errors, "warnings": warnings, "counts": {"notes": len(data["notes"]), "findings": len(data["findings"]), "coverage": len(coverage)}}


def render_notes(notes_path: Path, out_path: Path) -> None:
    data = load(notes_path)
    report = validate_notes(notes_path)
    if not report["valid"]:
        raise ValueError("notes are invalid; run validate and fix errors before rendering")
    source = data["source"]
    lines = [f"# {source.get('title') or source.get('id') or 'Structured research notes'}", ""]
    lines += ["## Research question", "", data["research_question"]["text"], ""]
    lines += ["## Source outline", ""]
    for section in data["outline"]:
        if isinstance(section, dict):
            lines.append(f"- {section.get('id', '')} {section.get('title', '')}".strip())
        else:
            lines.append(f"- {section}")
    lines += ["", "## Methods and data", "", str(data["methods"].get("design", "")), ""]
    for item in data["methods"].get("procedure", []):
        lines.append(f"- {item}")
    lines += ["", "## Findings", ""]
    for finding in data["findings"]:
        locators = "; ".join(str(ev.get("locator", "")) for ev in finding.get("evidence", []))
        lines.append(f"- {finding['claim']}  ")
        lines.append(f"  Evidence: {locators}")
    lines += ["", "## Limitations", ""]
    for limitation in data["limitations"]:
        text = limitation.get("text", "") if isinstance(limitation, dict) else str(limitation)
        lines.append(f"- {text}")
    lines += ["", "## Atomic notes", ""]
    for note in data["notes"]:
        locators = "; ".join(str(ev.get("locator", "")) for ev in note.get("evidence", []))
        lines.append(f"- **{note['id']} · {note['type']}** — {note['text']}")
        if locators:
            lines.append(f"  - Evidence: {locators}")
    lines += ["", "## Coverage and unresolved items", ""]
    for row in data["coverage"]:
        reason = f" — {row.get('reason')}" if row.get("reason") else ""
        lines.append(f"- {row['field']}: {row['status']}{reason}")
    for item in data["uncertainty"]:
        lines.append(f"- Uncertainty: {item}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(json.dumps({"status": "rendered", "path": str(out_path)}, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    p_init = sub.add_parser("init")
    p_init.add_argument("--case", type=Path, default=Path("/input/case.json"))
    p_init.add_argument("--out", type=Path, default=Path("/app/work/notes.json"))
    p_validate = sub.add_parser("validate")
    p_validate.add_argument("--notes", type=Path, default=Path("/app/work/notes.json"))
    p_render = sub.add_parser("render")
    p_render.add_argument("--notes", type=Path, default=Path("/app/work/notes.json"))
    p_render.add_argument("--out", type=Path, default=Path("/app/output/notes.md"))
    args = parser.parse_args()
    if args.command == "init":
        init_notes(args.case, args.out)
    elif args.command == "validate":
        report = validate_notes(args.notes)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        raise SystemExit(0 if report["valid"] else 2)
    else:
        render_notes(args.notes, args.out)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
