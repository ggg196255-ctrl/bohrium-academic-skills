# Nanopublication playbook

## Create atomic assertions

- Split compound prose into claims that can each be evaluated true or false. Preserve subject, relation, object/value, conditions, population/system, comparator, direction, and uncertainty.
- Do not promote cited background or model inference to an author assertion. Record assertion type and attribution.
- Use stable, deterministic local identifiers derived from source identity plus locator plus normalized claim; never fabricate DOI, ORCID, or other global IDs.

## Bind evidence and provenance

- Attach the smallest sufficient verbatim evidence span and exact locator. Mark evidence as direct, indirect, or conflicting.
- Record source work, authors as reported, year/version, identifiers actually present, extraction time, transformation description, and responsible agent/process.
- Keep assertion, provenance, and publication-info graphs distinct when an RDF form is requested.

## Validate

- Check atomicity, evidence sufficiency, subject identity, relation direction, datatype/unit, qualifiers, provenance completeness, and duplicate/conflict handling.
- Parse the emitted JSON/RDF with an available parser. When no RDF parser exists, still verify syntax conservatively and report the limitation.
- Never silently merge claims with different conditions, versions, or evidence strength.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
