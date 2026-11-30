---
name: verified-latex-repair
description: Diagnose, edit, compile, and verify LaTeX projects when formulas, tables, references, templates, logs, and reproducible build instructions must remain correct.
---

# Verified LaTeX Writing and Repair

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
3. Read [references/playbook.md](references/playbook.md) and [references/build_contract.md](references/build_contract.md). Select only the modes required by the case and record the baseline before editing.
4. Produce the target artifact while maintaining an evidence/change ledger. Separate source statements, transformations, and model inference.
5. Perform the playbook's deterministic checks. Re-open generated files rather than trusting the generation step.
6. Fill all contract fields, set status honestly (`success`, `partial`, `unable`, or `refused`), list sources and uncertainties, and validate.

## Required executable pass

Run the build helper once on the untouched source to preserve a baseline report, edit only the working copy, and run it again on the repaired project:

`python /skills/weekly-skill/scripts/latex_build.py --project <edited-project> --work /app/work/latex_final --output /app/output [--main relative/main.tex] [--engine auto]`

Success requires an actual preview PDF and an editable project copy in `/app/output/project`. Review all logged undefined citations/references, missing glyphs, duplicate labels, overfull boxes, absent assets, and unresolved template requirements. Visually inspect every changed page and every page containing a changed equation/table/float; compilation exit code alone is insufficient.

## Output discipline

Default supporting artifacts are an editable project copy under `/app/output/project`, a real compiled PDF preview when compilation succeeds, `build_report.json`, and `change_records.jsonl`.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

The build helper uses Python 3 standard-library modules and invokes only TeX tools present in `PATH` or declared by `environment/resources.yaml`. Record exact executable paths and commands. Never download a package or substitute a TeX engine silently. Re-running an unchanged, converged project should not alter scientific content, labels, citation keys, or template-required fields.
