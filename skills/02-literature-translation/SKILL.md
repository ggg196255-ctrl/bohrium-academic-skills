---
name: traceable-literature-translation
description: Translate scientific literature when terminology, paragraph alignment, numbers, citations, and source-verifiable bilingual output must remain consistent.
---

# Traceable Literature Translation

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
3. Read [references/playbook.md](references/playbook.md) and instantiate [references/schema.md](references/schema.md). Select only the modes required by the case, but preserve a one-to-one scope manifest and glossary decisions.
4. Produce the target artifact while maintaining an evidence/change ledger. Separate source statements, transformations, and model inference.
5. Perform the playbook's deterministic checks. Re-open generated files rather than trusting the generation step.
6. Fill all contract fields, set status honestly (`success`, `partial`, `unable`, or `refused`), list sources and uncertainties, and validate.

## Required executable pass

Store every in-scope source/target pair in `/app/work/segments.jsonl` and the locked glossary in `/app/work/glossary.tsv`. Run before and after final formatting:

`python /skills/weekly-skill/scripts/translation_qa.py --segments /app/work/segments.jsonl --glossary /app/work/glossary.tsv --out /app/output/translation_qa.json`

Fix duplicate/missing segment IDs, missing source or target text, number mismatches, citation/figure/table reference mismatches, and glossary conflicts. Review locator, unusual-length, negation, modality, scope, formula, and ambiguous-pronoun issues manually against the source. Do not make the report green by dropping a hard segment; mark it `partial` with its locator and an explicit author-review note.

## Output discipline

Default supporting artifacts are `translation.md`, `segments.jsonl`, `glossary.tsv`, and `qa_report.json`. Keep source and translation aligned by stable segment IDs.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

The checker uses only Python 3 standard-library modules and works offline. Input and output files are UTF-8; glossary TSV may include a UTF-8 BOM. Stable segment IDs derive from source order and locator, so an unchanged source retains its IDs across repeat runs. A glossary revision must be versioned and rechecked across all affected segments.
