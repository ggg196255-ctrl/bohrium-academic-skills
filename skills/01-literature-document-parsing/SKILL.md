---
name: evidence-first-pdf-reader
description: Parse scientific PDFs, including multi-column, scanned, table-heavy, and formula-heavy documents, when results must preserve reading order and page-level evidence.
---

# Evidence First PDF Reader

Use this skill for the hidden scientific cases described by `/input/case.json`. The source files, not filenames or topic labels, are the authority.

## Non-negotiable contract

- Read `/input/case.json`, the supplied `task.md`, and `environment/resources.yaml` before acting. Resolve every referenced path and inventory the actual inputs.
- Work in `/app/work`. Write final editable artifacts and `/app/output/result.json` under `/app/output`.
- Preserve every original `output_contract` field and the exact `case_id`. Initialize a safe partial result immediately:
  `python /skills/weekly-skill/scripts/result_guard.py init`
- Use only evidence in the supplied materials or explicitly available tools. Never invent missing facts, citations, software state, benchmark scores, or successful execution.
- Keep a locator for every important claim or modification. Prefer page plus section/table/figure/line/record identifiers; include a short supporting excerpt when allowed.
- Save useful partial artifacts early. A partial result must identify completed work, missing material, uncertainty, and the precise manual handoff point.
- Before finishing, run:
  `python /skills/weekly-skill/scripts/result_guard.py validate`

## Workflow

1. Parse the task request, `output_contract`, material paths, required format, and success criteria. Resolve the actual PDF path; do not infer content from its filename or domain label.
2. Initialize `result.json`. In the first two minutes, run the deterministic probe on the PDF:
   `python /skills/weekly-skill/scripts/pdf_probe.py --input <PDF> --work /app/work/pdf_probe`
   This creates page text, bounding-box extraction when available, rendered pages, OCR fallbacks, and a machine-readable probe report. If a declared tool uses a nonstandard path, read `environment/resources.yaml` and pass the executable through the corresponding option.
3. Read [references/playbook.md](references/playbook.md) and [references/schema.md](references/schema.md). Use `probe_report.json` to choose born-digital, OCR, or mixed page handling; never apply one extraction path blindly to the whole document.
4. Reconstruct the requested structures and answer the case. Maintain stable page/block/table/figure/equation IDs and an evidence ledger; separate direct source content, normalization, calculation, and inference.
5. Visually compare every cited page and every low-confidence/OCR/table/formula page against its render. Build `structure.json`, `evidence.jsonl`, and `coverage_report.json`, then run:
   `python /skills/weekly-skill/scripts/parse_audit.py --pages /app/work/pdf_probe/pages.jsonl --structure /app/output/structure.json --evidence /app/output/evidence.jsonl --coverage /app/output/coverage_report.json --report /app/output/parse_audit.json`
   Fix every dangling locator, missing/risky page verification note, invalid stable ID, unsupported direct excerpt, and incomplete coverage row before success. Re-open every generated JSON/Markdown file.
6. Fill all original contract fields, set status honestly (`success`, `partial`, `unable`, or `refused`), list sources and uncertainties, and run `result_guard.py validate`.

## Output discipline

Default supporting artifacts are `document.md`, `structure.json`, `evidence.jsonl`, and `qa_report.json`. Preserve the original PDF; rendered pages are runtime evidence, not submission resources.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

The probe and audit use Python 3 plus only tools declared by `environment/resources.yaml` (typically Poppler, Tesseract, or runtime `pypdf`). They work offline. Record the actual tool path and exit code in the probe report. Re-running against identical PDF bytes and settings should preserve stable element IDs; never rename unchanged blocks merely because extraction is repeated.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

## Minimal example

Illustrative only; it is not a formal case answer:

```bash
python /skills/weekly-skill/scripts/result_guard.py init --case /input/case.json
python /skills/weekly-skill/scripts/pdf_probe.py \
  --input /input/example.pdf --work /app/work/pdf_probe
```

Example probe output: `/app/work/pdf_probe/probe_report.json` identifies page count, text density, extraction tools, OCR-routed pages, and warnings; `/app/work/pdf_probe/pages.jsonl` stores one traceable record per page. The agent then writes the case-specific result and runs `result_guard.py validate`.
