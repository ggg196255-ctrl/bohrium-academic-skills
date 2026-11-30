# Academic language editing playbook

## Establish invariants

- Identify target language, genre, venue/audience, style constraints, protected terms, and formatting. Extract all numbers, units, equations, citations, figure/table references, negations, hedges, and causal language as invariants.
- Build a terminology sheet including abbreviation first-use rules, capitalization, hyphenation, and preferred variants.

## Edit minimally

- Correct grammar, syntax, articles/prepositions, agreement, tense/voice, punctuation, dangling modifiers, ambiguity, and genuinely obstructive sentence length.
- Match the requested academic register without adding promotional language or erasing the author's voice.
- Preserve epistemic strength and scope. Never change correlation to causation, a subset to a universal claim, or an uncertain result to certainty.
- Record each material change with sentence ID, original, revision, category, reason, and risk. Separate formatting-only changes.

## Verify

- Compare protected tokens and references before/after. Investigate every changed number, sign, unit, equation token, citation, and named entity.
- Back-check high-risk revisions involving negation, quantifiers, conditionals, comparisons, and pronoun antecedents.
- Deliver clean text plus a change ledger and unresolved-author-queries list; do not insert hidden comments into the clean copy.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
