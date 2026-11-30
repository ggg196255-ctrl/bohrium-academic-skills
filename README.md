# Bohrium Academic Skills — Period 1

Ten reusable, evidence-oriented Agent Skills for the first period of the Bohrium AI Product Challenge (Beijing University of Chemical Technology track). The repository contains only public Skill source and synthetic interface examples—no credentials, native traces, submission bundles, hidden cases, or prepared answers.

## Skills

| No. | Challenge | Public Skill |
|---:|---|---|
| 01 | Literature document parsing | [`skills/01-literature-document-parsing`](skills/01-literature-document-parsing) |
| 02 | Literature translation | [`skills/02-literature-translation`](skills/02-literature-translation) |
| 03 | Structured literature notes | [`skills/03-structured-literature-notes`](skills/03-structured-literature-notes) |
| 04 | Nanopublication | [`skills/04-nanopublication`](skills/04-nanopublication) |
| 05 | Literature knowledge graph | [`skills/05-literature-knowledge-graph`](skills/05-literature-knowledge-graph) |
| 06 | Academic language polishing | [`skills/06-academic-language-polishing`](skills/06-academic-language-polishing) |
| 07 | Citation management | [`skills/07-citation-management`](skills/07-citation-management) |
| 08 | Introduction and related work | [`skills/08-introduction-related-work`](skills/08-introduction-related-work) |
| 09 | Methods and experiments writing | [`skills/09-methods-experiments-writing`](skills/09-methods-experiments-writing) |
| 10 | LaTeX writing and compilation | [`skills/10-latex-writing-compilation`](skills/10-latex-writing-compilation) |

## Design principles

- Read the actual case and source materials; labels and filenames are never evidence.
- Keep claims linked to source locators and distinguish direct evidence, transformation, inference, conflict, and missing information.
- Preserve the case's exact output contract and produce honest partial results before refinement.
- Run deterministic checks before model judgment; hard failures are reserved for contract or evidence-integrity violations.
- Prefer Python standard-library tooling and graceful degradation in offline evaluation environments.

Each directory is a standalone Skill with a `SKILL.md`, task-specific playbook, deterministic helper scripts, and a direct `GITHUB_URL.txt` used by the competition submission.

## Deterministic validation map

| Skill | Main executable check |
|---|---|
| 01 | PDF probe plus page/element/evidence/coverage audit |
| 02 | Segment coverage, protected-number/reference, and glossary audit |
| 03 | Structured-note schema and source-block evidence-link audit |
| 04 | Atomic assertion, provenance, and publication-info normalization |
| 05 | Graph referential-integrity, provenance, resolution, and query audit |
| 06 | Protected fact, unit, terminology, and change-ledger audit |
| 07 | Format-independent claim/citation map plus BibTeX key audit |
| 08 | Prior-work, claim, gap, contribution, and draft-risk audit |
| 09 | Methods evidence, parameter, split, procedure, and reproducibility audit |
| 10 | Safe project copy, bounded TeX/bibliography build, log audit, and editable handoff |

The scripts are deliberately local and deterministic. They catch schema, referential-integrity, provenance, and preservation failures; they do not replace source reading or claim-level scientific review. Each Skill explains which findings are hard failures and which remain review warnings.

## Scope

The examples are illustrative and synthetic. This repository does not contain official test inputs, benchmark whiteboards, hidden answers, tokens, account information, local paths, or private evaluation logs.

## License

MIT. See [`LICENSE`](LICENSE).
