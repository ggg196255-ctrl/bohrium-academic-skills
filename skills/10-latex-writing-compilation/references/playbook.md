# LaTeX writing and compilation playbook

## Baseline safely

- Copy the supplied project to `/app/work`; never modify the only source copy. Identify the main file from explicit instructions, build files, document class, and include graph rather than filename alone.
- Inventory TeX engine/distribution, template/class files, bibliography tool, fonts, shell-escape needs, and external assets from `resources.yaml` and the project.
- Run a baseline build with the project's declared tool when available. Preserve the full log, command, exit code, produced files, and first root-cause error.

## Repair minimally

- Classify errors into missing dependency, syntax/grouping, undefined command, include/path, encoding/font, math/alignment, float/table overflow, cross-reference/bibliography, template contract, or environment/permission.
- Fix the earliest root cause before downstream cascade messages. Keep a line-level change record and preserve formula semantics, data, labels, citation keys, and template-required fields.
- Avoid broad package additions or global formatting changes when a local correction suffices. Never replace editable source with only a rendered PDF.

## Compile to convergence and inspect

- Use the required engine and bibliography/index sequence; rerun until references stabilize or a bounded repeated warning/error shows non-convergence.
- Treat an exit code as necessary but not sufficient. Inspect logs for undefined references/citations, overfull/underfull boxes, missing glyphs, duplicate labels, and absent assets.
- Render and inspect the PDF for clipped equations/tables, broken fonts, missing figures, wrong numbering, and template violations. Record unresolved warnings with impact.
- Copy the verified editable project and actual preview to `/app/output`; include exact reproducible commands and tool versions.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
