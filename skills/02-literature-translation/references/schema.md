# Translation alignment schema

Illustrative interface only; it contains no formal-case answer.

## Segment JSONL

```json
{"id":"sec02-p004-s003","source_id":"paper digest","locator":"page 4, paragraph 3","kind":"paragraph","source":"source sentence or paragraph","target":"complete translation","status":"translated","context_ids":["sec02-p004-s002"],"terms":["term-001"],"review_notes":[]}
```

Allowed `kind` values include title, heading, paragraph, caption, table header/cell, equation context, footnote, and reference marker. Use `translated`, `partial`, or `blocked` status. A partial/blocked segment remains in the sequence and records the unreadable span, attempted method, and smallest manual handoff.

## Glossary TSV

```text
source_term\ttarget_term\tterm_id\tfirst_locator\tcontext\tstatus\talternatives\tnote
source term\tapproved target\tterm-001\tpage 1, title\tdomain context\tlocked\talternative A|alternative B\treason for choice
```

Do not lock a target until the meaning is supported by local context or an authoritative supplied glossary. One source term may have multiple senses only when scope/part-of-speech rules make the choice reproducible.

## Acceptance checklist

- Every in-scope source segment appears exactly once and in source reading order; exclusions are listed with reasons.
- Titles, headings, paragraphs, captions, table headers/cells, equation context, footnotes, and citation markers remain aligned and editable.
- Numbers, signs, ranges, units, formulas, variable names, figure/table/equation identifiers, and citations remain invariant unless a documented target convention requires a formatting-only change.
- Negation, modality, causal versus associative wording, comparator, condition, quantifier, and pronoun antecedent are checked against the source.
- Every ambiguous or unreadable span has a locator and explicit review note; fluent guessing is prohibited.
