# Structured research notes playbook

## Build the paper model

- Recover the paper's own outline and argument order before summarizing. Record section IDs, research question, study design, data/materials, methods, conditions, outcomes, and limitations.
- Distinguish authors' claims, reported observations, cited background, and reviewer/model inference.
- Create note IDs that remain stable across revisions and attach the narrowest sufficient locator to every key note.
- Run `source_digest.py` on the resolved source and use its stable `block_id` values. A filename, DOI, abstract page, or guessed page number is not a source block.
- Populate the `notes_tool.py` schema while reading instead of drafting prose first. A structured blank or explicit `not_reported` value is preferable to a plausible completion.

## Write useful notes

- Follow the paper's structure unless the case requests a card or comparison schema. Do not force every paper into an IMRaD template.
- Preserve conditions that make findings true: population, dataset split, parameter regime, comparator, uncertainty, effect size, and stated caveats.
- Normalize aliases and abbreviations without erasing the original wording. Link related concepts instead of duplicating contradictory notes.
- Include explicit entries for missing data, contradictions, and author-stated limitations.

## Verify and package

- Make a coverage matrix mapping requested fields and major paper sections to note IDs and evidence.
- Check that every conclusion in the summary is supported by at least one note/evidence record and that no result is stronger than the source.
- Provide compact human-readable notes plus structured JSON suitable for later comparison or search.
- Run `notes_tool.py validate` before rendering and again after any JSON edit. The validator is a floor, not proof of scientific correctness; visually or textually re-check every cited source span.
- The coverage table must include each requested output field and each major source section. Use `complete`, `partial`, `not_reported`, or `not_applicable`, with note/evidence IDs and a reason.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `block_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- For `direct` evidence, copy a short exact span from the indexed block. For calculated or synthesized evidence, cite all contributing block IDs and state the transformation instead of pretending the output is verbatim.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
- Run `evidence_link_check.py` after every substantive note edit. Do not set success while it reports unknown blocks or a direct excerpt that cannot be found in the indexed text.
