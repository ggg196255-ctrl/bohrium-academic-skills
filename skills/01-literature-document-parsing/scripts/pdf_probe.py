#!/usr/bin/env python3
"""Deterministic PDF probe using available Poppler/Tesseract command-line tools."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path


def executable(explicit: str | None, fallback: str) -> str | None:
    if explicit:
        path = Path(explicit)
        return str(path) if path.exists() else shutil.which(explicit)
    return shutil.which(fallback)


def run(command: list[str], log_dir: Path, name: str) -> dict:
    proc = subprocess.run(command, text=True, encoding="utf-8", errors="replace", capture_output=True)
    (log_dir / f"{name}.stdout.txt").write_text(proc.stdout, encoding="utf-8")
    (log_dir / f"{name}.stderr.txt").write_text(proc.stderr, encoding="utf-8")
    return {"command": command, "exit_code": proc.returncode}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_pdf(input_path: str | None) -> Path:
    if input_path:
        candidate = Path(input_path)
        if candidate.is_file():
            return candidate.resolve()
        raise FileNotFoundError(f"PDF not found: {candidate}")
    candidates = sorted(Path("/input").rglob("*.pdf"))
    if len(candidates) != 1:
        raise RuntimeError(f"Expected one PDF under /input; found {len(candidates)}. Pass --input explicitly.")
    return candidates[0].resolve()


def repeated_edges(page_texts: list[str]) -> dict:
    first, last = Counter(), Counter()
    for text in page_texts:
        lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines() if line.strip()]
        if lines:
            first[lines[0]] += 1
            last[lines[-1]] += 1
    threshold = max(2, len(page_texts) // 3)
    return {
        "possible_headers": [line for line, count in first.items() if count >= threshold],
        "possible_footers": [line for line, count in last.items() if count >= threshold],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input")
    parser.add_argument("--work", default="/app/work/pdf_probe")
    parser.add_argument("--dpi", type=int, default=144)
    parser.add_argument("--low-text-threshold", type=int, default=80)
    parser.add_argument("--pdfinfo")
    parser.add_argument("--pdftotext")
    parser.add_argument("--pdftoppm")
    parser.add_argument("--pdffonts")
    parser.add_argument("--tesseract")
    args = parser.parse_args()

    work = Path(args.work)
    logs, renders, ocr_dir = work / "logs", work / "renders", work / "ocr"
    for directory in (work, logs, renders, ocr_dir):
        directory.mkdir(parents=True, exist_ok=True)

    pdf = find_pdf(args.input)
    tools = {
        "pdfinfo": executable(args.pdfinfo, "pdfinfo"),
        "pdftotext": executable(args.pdftotext, "pdftotext"),
        "pdftoppm": executable(args.pdftoppm, "pdftoppm"),
        "pdffonts": executable(args.pdffonts, "pdffonts"),
        "tesseract": executable(args.tesseract, "tesseract"),
    }
    commands, warnings = [], []
    page_count = None

    if tools["pdfinfo"]:
        info = run([tools["pdfinfo"], str(pdf)], logs, "pdfinfo")
        commands.append(info)
        info_text = (logs / "pdfinfo.stdout.txt").read_text(encoding="utf-8")
        match = re.search(r"^Pages:\s+(\d+)", info_text, re.MULTILINE)
        page_count = int(match.group(1)) if match else None
        if re.search(r"^Encrypted:\s+yes", info_text, re.MULTILINE | re.IGNORECASE):
            warnings.append("PDF reports encryption; extraction may be incomplete")
    else:
        warnings.append("pdfinfo unavailable")

    layout_path, bbox_path = work / "layout.txt", work / "bbox.html"
    if tools["pdftotext"]:
        commands.append(run([tools["pdftotext"], "-enc", "UTF-8", "-layout", str(pdf), str(layout_path)], logs, "pdftotext_layout"))
        commands.append(run([tools["pdftotext"], "-enc", "UTF-8", "-bbox-layout", str(pdf), str(bbox_path)], logs, "pdftotext_bbox"))
    else:
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(pdf))
            if page_count is None:
                page_count = len(reader.pages)
            extracted = []
            for page in reader.pages:
                try:
                    extracted.append(page.extract_text(extraction_mode="layout") or "")
                except TypeError:
                    extracted.append(page.extract_text() or "")
            layout_path.write_text("\f".join(extracted) + "\f", encoding="utf-8")
            commands.append({"command": ["pypdf", "extract_text"], "exit_code": 0})
            warnings.append("pdftotext unavailable; used pypdf fallback without word bounding boxes")
        except Exception as exc:
            warnings.append(f"text-layer extraction unavailable: {exc}")

    if tools["pdffonts"]:
        commands.append(run([tools["pdffonts"], str(pdf)], logs, "pdffonts"))

    if tools["pdftoppm"]:
        commands.append(run([tools["pdftoppm"], "-png", "-r", str(args.dpi), str(pdf), str(renders / "page")], logs, "pdftoppm"))
    else:
        warnings.append("pdftoppm unavailable; visual/OCR verification is limited")

    page_texts = layout_path.read_text(encoding="utf-8", errors="replace").split("\f") if layout_path.exists() else []
    if page_texts and not page_texts[-1].strip():
        page_texts.pop()
    rendered = sorted(renders.glob("page-*.png"))
    total_pages = page_count or max(len(page_texts), len(rendered))
    records = []
    for index in range(total_pages):
        text = page_texts[index] if index < len(page_texts) else ""
        original_chars = len(text.strip())
        ocr_used = False
        ocr_text_path = None
        if original_chars < args.low_text_threshold and index < len(rendered) and tools["tesseract"]:
            base = ocr_dir / f"page-{index + 1:04d}"
            command = [tools["tesseract"], str(rendered[index]), str(base), "--psm", "6"]
            result = run(command, logs, f"tesseract_{index + 1:04d}")
            commands.append(result)
            candidate = base.with_suffix(".txt")
            if result["exit_code"] == 0 and candidate.exists():
                ocr_text = candidate.read_text(encoding="utf-8", errors="replace")
                if len(ocr_text.strip()) > original_chars:
                    text, ocr_used, ocr_text_path = ocr_text, True, str(candidate)
        page_warnings = []
        if len(text.strip()) < args.low_text_threshold:
            page_warnings.append("low_text")
        if "\ufffd" in text:
            page_warnings.append("replacement_character")
        record = {
            "page": index + 1,
            "route": "ocr" if ocr_used else "text",
            "char_count": len(text.strip()),
            "line_count": len(text.splitlines()),
            "replacement_characters": text.count("\ufffd"),
            "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "render": str(rendered[index]) if index < len(rendered) else None,
            "ocr_text": ocr_text_path,
            "warnings": page_warnings,
            "text": text,
        }
        records.append(record)

    pages_path = work / "pages.jsonl"
    pages_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records), encoding="utf-8")
    report = {
        "input": {"path": str(pdf), "bytes": pdf.stat().st_size, "sha256": sha256(pdf)},
        "tools": tools,
        "commands": commands,
        "page_count_reported": page_count,
        "page_records": len(records),
        "rendered_pages": len(rendered),
        "bbox_available": bbox_path.exists() and bbox_path.stat().st_size > 0,
        "ocr_pages": [row["page"] for row in records if row["route"] == "ocr"],
        "low_text_pages": [row["page"] for row in records if "low_text" in row["warnings"]],
        "repeated_edges": repeated_edges([row["text"] for row in records]),
        "warnings": warnings,
        "artifacts": {"pages_jsonl": str(pages_path), "layout_text": str(layout_path), "bbox_html": str(bbox_path), "renders": str(renders)},
    }
    (work / "probe_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "report": str(work / "probe_report.json"), "pages": len(records)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
