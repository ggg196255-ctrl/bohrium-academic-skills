---
name: provenance-nanopublication-builder
description: Convert scientific claims into atomic nanopublications with minimal evidence, provenance, publication metadata, and machine-readable serialization.
---

# Provenance Nanopublication Builder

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
3. Read [references/playbook.md](references/playbook.md) and instantiate [references/schema.md](references/schema.md). Select only the modes required by the case, while keeping assertion, provenance, and publication information separate.
4. Produce the target artifact while maintaining an evidence/change ledger. Separate source statements, transformations, and model inference.
5. Perform the playbook's deterministic checks. Re-open generated files rather than trusting the generation step.
6. Fill all contract fields, set status honestly (`success`, `partial`, `unable`, or `refused`), list sources and uncertainties, and validate.

## Required executable pass

Write the extracted units to `/app/work/nanopublications.jsonl`, then normalize and validate them before any RDF export:

`python /skills/weekly-skill/scripts/nanopub_tool.py --input /app/work/nanopublications.jsonl --normalized /app/output/nanopublications.jsonl --report /app/output/nanopub_qa.json`

Fix compound or incomplete assertions, invalid evidence types, missing provenance, duplicate IDs, and publication metadata errors. Review duplicate-assertion and evidence-field warnings; never delete a repeated assertion when it has different conditions, source versions, or conflicting evidence. Parse the requested RDF serialization with an available declared parser and record the observed result.

## Output discipline

Default supporting artifacts are `nanopublications.jsonl`, a requested RDF serialization such as `nanopublications.trig`, `evidence.jsonl`, and `qa_report.json`.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

The normalization/validation script uses only Python 3 standard-library modules and works offline. Stable IDs include normalized assertion content plus source identity and locator, so equal wording from two source versions remains independently traceable. Re-running on unchanged inputs must preserve IDs and serialization order.
