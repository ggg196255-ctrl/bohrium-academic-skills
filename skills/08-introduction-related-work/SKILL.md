---
name: grounded-introduction-writer
description: Draft or revise scholarly introductions and related-work sections from supplied evidence, with defensible gaps, grouped comparisons, grounded contributions, and citation mapping.
---

# Grounded Introduction and Related Work Writer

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
3. Read [references/playbook.md](references/playbook.md) and [references/templates.md](references/templates.md). Build an argument matrix before drafting; preserve unavailable fields as explicit author queries.
4. Produce the target artifact while maintaining an evidence/change ledger. Separate source statements, transformations, and model inference.
5. Perform the playbook's deterministic checks. Re-open generated files rather than trusting the generation step.
6. Fill all contract fields, set status honestly (`success`, `partial`, `unable`, or `refused`), list sources and uncertainties, and validate.

## Required executable pass

Create `/app/work/argument_matrix.json` with prior works, claim-level evidence, comparison axes, derived gaps, and manuscript-grounded contributions. Then run:

`python /skills/weekly-skill/scripts/argument_audit.py --matrix /app/work/argument_matrix.json --draft /app/output/introduction.md --out /app/output/argument_audit.json`

Fix duplicate/dangling IDs, claims without evidence, gaps without cited derivation, and contributions without manuscript evidence. Treat missing comparison axes, generic framing, incomplete draft coverage, and high-risk novelty/superiority wording as review warnings unless they create a factual or citation-integrity error.

## Output discipline

Default supporting artifacts are `introduction.md`, `evidence_matrix.json`, `citation_map.json`, and `author_queries.md`, or the requested editable manuscript format.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

## Minimal example

Illustrative only: two supplied works share comparison axis `evaluation regime`; claim `c1` records their reported settings and evidence; gap `g1` derives narrowly from `c1`; contribution `k1` answers `g1` and points to an actual method or experiment in the target manuscript. See the templates for the reusable schema. “Few studies exist” without this chain is an error.
