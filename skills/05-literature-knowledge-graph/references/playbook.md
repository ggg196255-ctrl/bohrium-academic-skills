# Literature knowledge graph playbook

## Schema and extraction

- Derive a small case-relevant ontology before extraction. Define entity classes and directed relation semantics; do not create catch-all edges from mere co-occurrence.
- For each entity keep a stable ID, canonical label, original mention, type, aliases, source locator, attribution, and confidence.
- For each edge keep subject, predicate, object, direction, conditions, evidence, evidence strength, source/version, and whether it is author-reported, cited, or inferred.

## Entity resolution and conflicts

- Normalize case, punctuation, abbreviations, and full names, but merge only with positive evidence. Record merge rationale and reversible alias mappings.
- Keep homonyms separate. Preserve preprint/formal-version distinctions until identifiers or metadata justify a merge.
- Represent contradictory findings as separate evidence-qualified edges or explicit conflict records; do not average them away.

## Query and quality checks

- Support at least the queries requested by the case; when none are specified, demonstrate three useful queries spanning entities, paths, and evidence.
- Validate referential integrity, allowed types/relations, duplicate IDs, dangling edges, relation direction, locator presence, and serialization parsing.
- Return answer subgraphs with supporting evidence and explicitly list relations that cannot be determined.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
