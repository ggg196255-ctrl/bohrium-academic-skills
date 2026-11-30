# Citation and reference management playbook

## Inventory and normalize

- Parse every in-text citation, footnote citation, figure/table citation, and bibliography entry. Preserve original IDs and locations.
- Normalize titles, authors, years, DOI/identifiers, venue, volume/issue/pages, and document type without overwriting the original metadata.
- Deduplicate only with evidence such as DOI, strong title/author/year agreement, or explicit preprint-to-version relation. Record reversible merge decisions and conflicts.

## Repair synchronization

- Map each citation marker to entries and each entry back to citation locations. Detect uncited entries, missing entries, unresolved keys, duplicate numbering, and style drift.
- Apply the requested citation system and style consistently. After insertion/deletion/reordering, regenerate or update markers, bibliography order, cross-references, notes, and appendices together.
- Place citations immediately after the supported claim unless the requested style or source structure requires otherwise.

## Verify support

- Check whether the cited source actually exists and supports the nearby claim using supplied sources or available authoritative lookup tools. Never invent metadata or assert verification when access is unavailable.
- Classify claim support as direct, partial, contextual, contradictory, unverifiable, or not checked, with evidence.
- Parse the final BibTeX/RIS/JSON or reopen the edited manuscript, then run bidirectional citation-reference reconciliation.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
