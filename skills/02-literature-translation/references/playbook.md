# Literature translation playbook

## Segment and lock terminology

- Recover correct reading order before translation. Assign stable IDs to title, abstract, headings, paragraphs, captions, notes, equations, and references.
- Build a glossary from repeated technical terms, abbreviations, named methods, materials, organisms, and variables. Record source term, approved target, first locator, context, and unresolved alternatives.
- Preserve symbols, equations, citations, figure/table numbers, units, ranges, signs, and significant qualifiers verbatim unless the target convention requires a documented format change.

## Translate

- Translate semantic units with enough neighboring context to resolve pronouns and ellipsis. Do not merge or split away the one-to-one trace unless the ledger records the mapping.
- Preserve modality and claim strength: association is not causation; “may”, “suggests”, negation, scope, comparison baselines, and conditional clauses must survive.
- Prefer established domain terminology evidenced by the supplied glossary/material. If uncertain, keep the source term or mark an explicit alternative rather than guessing.

## Verify

- Run a segment coverage check: every in-scope segment appears exactly once, excluding items explicitly marked out of scope.
- Compare all numbers, units, formulas, citations, figure/table references, negations, and terminology occurrences between source and target.
- Read the target independently for fluency, then re-check any fluency edit against the source. Report unresolved terms and ambiguous syntax with locators.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
