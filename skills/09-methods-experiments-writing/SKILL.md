---
name: reproducible-methods-writer
description: Create evidence-backed methods and experiment sections from code, configs, logs, and notes while preserving parameters, data splits, baselines, commands, and missingness.
---

# Reproducible Methods and Experiments Writer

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
3. Read [references/playbook.md](references/playbook.md) and instantiate the reusable [references/templates.md](references/templates.md) schema. Select only the sections required by the case, but keep all coverage rows so missingness remains explicit.
4. Produce the target artifact while maintaining an evidence/change ledger. Separate source statements, transformations, and model inference.
5. Perform the playbook's deterministic checks. Re-open generated files rather than trusting the generation step.
6. Fill all contract fields, set status honestly (`success`, `partial`, `unable`, or `refused`), list sources and uncertainties, and validate.

## Required executable pass

Before drafting prose, build `/app/work/methods_evidence.json` from the actual code, configs, logs, metadata, and notes. It must contain source inventory, parameters, datasets/splits, procedures, environment, baselines, metrics, run policy, limitations, and coverage. Audit it before and after drafting:

`python /skills/weekly-skill/scripts/methods_audit.py --evidence /app/work/methods_evidence.json --draft /app/output/methods.md --out /app/output/methods_audit.json`

Fix dangling sources, missing locators, unresolved parameter conflicts, incomplete procedures, inconsistent split totals, missing versions/seeds/commands, undefined metric aggregation, and ungrounded numeric statements. Do not mark success while a required coverage row is partial or not reported; expose it as an author query and explain its reproducibility impact.

## Output discipline

Default supporting artifacts are `methods.md`, `parameter_table.json`, `reproducibility_checklist.md`, `source_map.json`, and `author_queries.md`.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

## Dependencies and repeatability

The audit uses only Python 3 standard-library modules and works offline. Treat source locators as data: config keys, file/line ranges, log run IDs, table cells, and code symbols are preferable to filenames alone. Re-running on unchanged materials must preserve source IDs and parameter precedence; do not convert an unresolved conflict into a reported value merely to pass validation.

## Minimal example

Illustrative only: a learning rate entry records value `0.001`, unit `dimensionless`, scope `training`, and exact config key; a dataset records version, preprocessing, and train/validation/test splits; a metric records definition and aggregation. If the prose says `0.01`, omits the random seed policy, or describes a baseline without version and budget parity, the audit must flag it.
