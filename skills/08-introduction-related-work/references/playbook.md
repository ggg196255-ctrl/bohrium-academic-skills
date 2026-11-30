# Introduction and related work playbook

## Build an evidence matrix first

- Extract the target paper's actual problem, method, experiments, findings, scope, and contribution evidence from supplied materials.
- For prior work, record problem setting, method family, data/evaluation, claimed result, conditions, limitation, source locator, and citation metadata.
- Mark author judgment separately from sourced facts. Do not create missing citations or rely on generic field lore.

## Draft the argument

- Introduce the concrete research context, problem, and constraint without empty importance claims.
- Organize related work by meaningful comparison axes such as problem formulation, method route, supervision/data, or evaluation regime. Compare within each axis instead of writing a paper-by-paper catalog.
- Derive the gap from documented limitations, untested settings, or conflicting evidence. State the gap at the narrowest defensible scope.
- Write contributions only after mapping each one to an actual method, artifact, experiment, or result in the manuscript materials.

## Verify

- Attach citations at claim level and ensure each citation supports the wording and strength used.
- Check that the gap logically follows from the review and that each contribution answers part of the gap.
- Remove unsupported novelty, priority, universality, and performance claims; turn unresolved items into explicit author queries.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
