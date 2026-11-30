---
name: evidence-linked-research-notes
description: Summarize scientific papers into reusable structured notes when research questions, methods, results, limitations, and source locators must remain aligned.
---

# Evidence Linked Research Notes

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

1. Parse the case request, `output_contract`, source paths, requested note form, audience, and success criteria. Do not infer content from a topic label.
2. Initialize both the contract result and the structured note workspace immediately:
   `python /skills/weekly-skill/scripts/result_guard.py init`
   `python /skills/weekly-skill/scripts/notes_tool.py init --case /input/case.json --out /app/work/notes.json`
3. Extract each actual source into stable evidence blocks before summarizing:
   `python /skills/weekly-skill/scripts/source_digest.py --input <resolved-source> --work /app/work/source_digest`
   Treat an empty extraction as a blocker, not permission to infer from metadata. For multiple sources, use a separate work subdirectory for each and retain its `source_id`.
4. Read [references/playbook.md](references/playbook.md) and the reusable [references/schema.md](references/schema.md). Reconstruct the source's real outline and populate `/app/work/notes.json` with research question, methods/data, evidence-qualified findings, limitations, atomic notes, and coverage rows. Every evidence object must cite a `block_id` from the corresponding `source_index.jsonl` as well as a human-readable locator and excerpt/value. For multiple sources, keep one digest directory per source and use globally unique source-prefixed note IDs.
5. Validate both the note schema and its links back to extracted source text before prose generation:
   `python /skills/weekly-skill/scripts/notes_tool.py validate --notes /app/work/notes.json`
   `python /skills/weekly-skill/scripts/evidence_link_check.py --notes /app/work/notes.json --source-index /app/work/source_digest/source_index.jsonl --report /app/output/evidence_link_report.json`
   Fix missing evidence, unknown block IDs, non-verbatim direct excerpts, duplicate note IDs, unsupported findings, and incomplete coverage. Do not hide gaps behind a fluent summary.
6. Render human-readable notes with `notes_tool.py render`, then re-open both JSON and Markdown and check that wording does not exceed the evidence.
7. Map the validated structure into every original `output_contract` field, set status honestly, and run `result_guard.py validate`.

## Output discipline

Default supporting artifacts are `notes.md`, `notes.json`, `evidence.jsonl`, and `coverage_report.json`. Notes must remain editable and searchable.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

The scripts use Python 3 standard-library modules except PDF extraction, which uses the runtime-provided `pypdf` package. DOCX extraction uses only the standard library. If PDF extraction is empty, implausibly short, or visibly out of reading order, report `partial`, preserve the diagnostic report, and use only an alternative parser declared in `environment/resources.yaml`; never silently OCR or reorder text. Re-running on unchanged source bytes must retain the same `source_id` and block IDs.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

## Minimal example

Illustrative only; it is not a formal case answer:

```bash
python /skills/weekly-skill/scripts/notes_tool.py init \
  --case /input/case.json --out /app/work/notes.json
python /skills/weekly-skill/scripts/source_digest.py \
  --input /input/paper.pdf --work /app/work/source_digest
# Fill notes.json from the actual source. Each evidence object includes block_id,
# locator, excerpt_or_value, evidence_type, source_id, supports, and confidence.
python /skills/weekly-skill/scripts/notes_tool.py validate --notes /app/work/notes.json
python /skills/weekly-skill/scripts/evidence_link_check.py \
  --notes /app/work/notes.json \
  --source-index /app/work/source_digest/source_index.jsonl
python /skills/weekly-skill/scripts/notes_tool.py render \
  --notes /app/work/notes.json --out /app/output/notes.md
```

The example output is a source-ordered Markdown note set plus validated JSON with stable note IDs, evidence locators, limitations, and a requested-field coverage matrix.
