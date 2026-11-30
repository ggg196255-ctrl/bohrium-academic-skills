# Reproducible LaTeX build contract

This is a reusable interface, not a formal-case answer.

## Change record JSONL

```json
{"id":"chg-001","file":"relative/path/main.tex","line_before":42,"category":"undefined control sequence","root_cause":"command name misspelled","before":"source fragment","after":"corrected fragment","preserved":["formula semantics","label","citation key"],"evidence":{"source_id":"build-baseline","locator":"main.tex:42 and build-pass-1.log","excerpt_or_value":"observed compiler diagnostic"}}
```

Use the earliest root-cause diagnostic, not cascade messages, as the repair basis. Every scientific-content change requires an explicit supplied source; otherwise confine the edit to syntax, structure, template compliance, or documented formatting.

## Build report acceptance

- Source project and working/output project paths are distinct; the supplied source remains unchanged.
- Main file and engine are selected from explicit instructions, build configuration, or document structure and recorded.
- Commands, pass order, exit codes, TeX/bibliography tool paths, and full logs are retained.
- Bibliography/index processing runs when the project requires it; subsequent TeX passes converge cross-references.
- `undefined_references`, `undefined_citations`, `missing_glyphs`, and `duplicate_labels` are zero or explicitly unresolved with impact and handoff.
- The real compiled PDF is copied to `/app/output/preview.pdf`, and the full editable project is copied to `/app/output/project`.
- Changed pages are visually inspected for clipping, font substitution, missing figures, wrong numbering, and template violations.
