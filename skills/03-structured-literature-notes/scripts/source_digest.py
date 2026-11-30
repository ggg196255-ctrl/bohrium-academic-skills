#!/usr/bin/env python3
"""Extract supplied sources into stable, evidence-addressable text blocks."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


TEXT_SUFFIXES = {".txt", ".md", ".rst", ".csv", ".tsv", ".json", ".jsonl", ".xml", ".html", ".htm"}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def paragraphs(text: str) -> list[str]:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    chunks = re.split(r"\n\s*\n|(?<=\.)\s*\n(?=[A-Z0-9])", text)
    return [normalize(chunk) for chunk in chunks if normalize(chunk)]


def read_pdf(path: Path) -> list[tuple[str, str]]:
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError as exc:
        raise RuntimeError("PDF extraction requires the available pypdf package; record a handoff if unavailable") from exc
    pages = []
    for index, page in enumerate(PdfReader(str(path)).pages, start=1):
        pages.append((f"page {index}", page.extract_text() or ""))
    return pages


def read_docx(path: Path) -> list[tuple[str, str]]:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    root = ET.fromstring(xml)
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    rows = []
    for index, para in enumerate(root.iter(ns + "p"), start=1):
        text = normalize("".join(node.text or "" for node in para.iter(ns + "t")))
        if text:
            rows.append((f"paragraph {index}", text))
    return rows


def read_source(path: Path) -> list[tuple[str, str]]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return read_pdf(path)
    if suffix == ".docx":
        return read_docx(path)
    if suffix in TEXT_SUFFIXES:
        return [("document", path.read_text(encoding="utf-8", errors="replace"))]
    raise RuntimeError(f"unsupported source type: {suffix or '<none>'}")


def heading_candidate(text: str) -> bool:
    return len(text) <= 140 and len(text.split()) <= 18 and not text.rstrip().endswith((".", "?", "!", ";"))


def digest(path: Path, work: Path) -> dict:
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    raw_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    units = read_source(path)
    records = []
    for unit_index, (unit, text) in enumerate(units, start=1):
        chunks = [normalize(text)] if unit.startswith("paragraph ") else paragraphs(text)
        for block_index, block in enumerate(chunks, start=1):
            if not block:
                continue
            block_id = f"u{unit_index:04d}-b{block_index:04d}"
            records.append({
                "block_id": block_id,
                "source_id": raw_hash[:16],
                "source_path": str(path),
                "locator": unit,
                "heading_candidate": heading_candidate(block),
                "text": block,
            })
    if not records:
        raise RuntimeError("source extraction produced no readable text blocks")
    work.mkdir(parents=True, exist_ok=True)
    index_path = work / "source_index.jsonl"
    index_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records), encoding="utf-8")
    report = {
        "status": "extracted",
        "source_path": str(path),
        "source_sha256": raw_hash,
        "source_id": raw_hash[:16],
        "source_type": path.suffix.lower(),
        "units": len(units),
        "blocks": len(records),
        "characters": sum(len(row["text"]) for row in records),
        "index": str(index_path),
    }
    (work / "source_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--work", type=Path, default=Path("/app/work/source_digest"))
    args = parser.parse_args()
    print(json.dumps(digest(args.input, args.work), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
