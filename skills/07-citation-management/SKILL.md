---
name: citation-integrity-manager
description: Audit and repair scholarly citations and reference lists when placement, numbering, deduplication, metadata, claim support, and format synchronization matter.
---

# Citation Integrity Manager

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
3. Read [references/playbook.md](references/playbook.md) and instantiate [references/templates.md](references/templates.md). Select only the modes required by the case, but keep a complete bidirectional citation map for every format.
4. Produce the target artifact while maintaining an evidence/change ledger. Separate source statements, transformations, and model inference.
5. Perform the playbook's deterministic checks. Re-open generated files rather than trusting the generation step.
6. Fill all contract fields, set status honestly (`success`, `partial`, `unable`, or `refused`), list sources and uncertainties, and validate.

## Required executable pass

For every input format, build `/app/work/citation_map.json` and run the format-independent audit before and after edits:

`python /skills/weekly-skill/scripts/citation_map_audit.py --map /app/work/citation_map.json --out /app/output/citation_map_audit.json`

For LaTeX/BibTeX inputs, additionally run the native-key audit:

`python /skills/weekly-skill/scripts/citation_audit.py --manuscript /app/work/main.tex --bib /app/work/references.bib --out /app/output/citation_audit.json`

Resolve every cited-but-missing key. Review uncited entries, same-DOI/title duplicates, and missing metadata; document intentional exceptions. For Word/RIS/EndNote/CNKI inputs, apply the same bidirectional invariants with the available format parser and the normalized map rather than pretending the BibTeX checker covered them. Verify claim support separately against supplied or authoritative sources.

## Output discipline

Default supporting artifacts are the revised manuscript/reference file in its original editable format, `citation_map.json`, `merge_log.jsonl`, and `qa_report.json`.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

## Dependencies and maintenance

Both audit scripts use only Python 3 standard-library modules and work offline. External DOI or database lookup is optional and must be recorded as `verified`, `failed`, or `not_checked` with the queried identifier and observed response; absence of network access is not permission to invent metadata. Re-running on unchanged inputs must preserve record IDs and merge decisions.

## Minimal example

Illustrative only: `\cite{smith2024}` must resolve to exactly one bibliography entry; two entries sharing the same normalized DOI are reported as merge candidates, not silently deleted. The revised manuscript, bibliography, merge log, and audit report are all retained.
