---
name: meaning-preserving-academic-edit
description: Polish academic Chinese or English with minimal edits while preserving claim strength, facts, terminology, citations, and a sentence-level change ledger.
---

# Meaning Preserving Academic Edit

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

1. Parse the task request, `output_contract`, material paths, required format, audience, and success criteria. Do not infer requirements from a misleading domain label.
2. Initialize `result.json`, then create a compact source inventory in `/app/work/source_inventory.json` with file identity, type, size, and intended use.
3. Read [references/playbook.md](references/playbook.md) and [references/templates.md](references/templates.md). Record target language, genre, audience, requested scope, preservation rules, and supplied glossary in `/app/work/edit_brief.json` before editing.
4. Produce the target artifact while maintaining an evidence/change ledger. Separate source statements, transformations, and model inference.
5. Perform the playbook's deterministic checks. Re-open generated files rather than trusting the generation step.
6. Fill all contract fields, set status honestly (`success`, `partial`, `unable`, or `refused`), list sources and uncertainties, and validate.

## Required executable pass

Save the clean original, revised text, and a JSON/JSONL change ledger with `id`, `original`, `revision`, `category`, and `reason`. Run:

`python /skills/weekly-skill/scripts/edit_qa.py --original /app/work/original.txt --revised /app/output/revised.txt --changes /app/output/changes.jsonl --out /app/output/edit_qa.json [--glossary /app/work/glossary.tsv]`

Fix every changed number, citation, figure/table reference, URL, or DOI unless the case explicitly requests and documents that change. Manually review added causal, absolute, novelty, and significance language, plus negation and quantifier scope.

## Output discipline

Default supporting artifacts are `revised.md` or the requested editable format, `changes.jsonl`, `glossary.tsv`, and `qa_report.json`.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

## Dependencies and maintenance

The checker uses only Python 3 standard-library modules and works offline. The templates are UTF-8 text. If a supplied glossary conflicts with the manuscript or with itself, preserve the manuscript and emit an author query instead of choosing silently. Re-running on unchanged input should not introduce a second stylistic rewrite; prefer no-op plus an empty ledger when the text already meets the brief.

## Minimal example

Illustrative only: changing “The results shows 12% improvement [4].” to “The results show a 12% improvement [4].” is logged as subject-verb agreement and preserves protected tokens. Changing `12%` to `21%` must fail.
