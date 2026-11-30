---
name: evidence-bound-literature-graph
description: Build literature knowledge graphs when entities, aliases, directed relations, conflicts, queries, and every node and edge need source evidence.
---

# Evidence Bound Literature Graph

Use this skill for the hidden scientific cases described by `/input/case.json`. The source files, not filenames or topic labels, are the authority.

## Non-negotiable contract

- Read `/input/case.json`, the supplied `task.md`, and `environment/resources.yaml` before acting. Resolve every referenced path and inventory the actual inputs.
- Work in `/app/work`. Write final editable artifacts and `/app/output/result.json` under `/app/output`.
- Preserve every original `output_contract` field and the exact `case_id`. Initialize a safe partial result immediately:
  `python /skills/weekly-skill/scripts/result_guard.py init`
- Use only evidence in the supplied materials or explicitly available tools. Never invent missing facts, citations, software state, benchmark scores, or successful execution.
- Keep a locator for every important claim or modification. Prefer page plus section/table/figure/line/record identifiers; include a short supporting excerpt when allowed.
- Save useful partial artifacts early. A partial result must identify completed work, missing material, uncertainty, and the precise manual handoff point.
- Before finishing, run:
  `python /skills/weekly-skill/scripts/result_guard.py validate`

## Workflow

1. Parse the task request, `output_contract`, material paths, required format, audience, and success criteria. Do not infer requirements from a misleading domain label.
2. Initialize `result.json`, then create a compact source inventory in `/app/work/source_inventory.json` with file identity, type, size, and intended use.
3. Read [references/playbook.md](references/playbook.md) and instantiate [references/schema.md](references/schema.md). Select only the ontology needed by the case, while preserving source separation and entity-resolution decisions.
4. Produce the target artifact while maintaining an evidence/change ledger. Separate source statements, transformations, and model inference.
5. Perform the playbook's deterministic checks. Re-open generated files rather than trusting the generation step.
6. Fill all contract fields, set status honestly (`success`, `partial`, `unable`, or `refused`), list sources and uncertainties, and validate.

## Required executable pass

Maintain one graph JSON object containing `entities`, `relations`, and `queries`. Before export, run:

`python /skills/weekly-skill/scripts/graph_tool.py --graph /app/work/graph.json --out /app/output/graph_qa.json`

Resolve all dangling IDs, duplicate IDs, invalid evidence strengths, and missing locators. Review every provenance warning, alias collision, self-loop, and cross-source merge. When paragraph identifiers are supplied, every substantive node and edge evidence item must retain `source_id`, `paragraph_id`, and a short excerpt. Demonstrate at least three real queries and return evidence-qualified subgraphs; a graph visualization alone is not a valid result.

## Output discipline

Default supporting artifacts are `entities.jsonl`, `relations.jsonl`, `graph.json`, `queries.json`, `evidence.jsonl`, and `qa_report.json`; emit Turtle/GraphML only when requested and valid.

Use filenames requested by the case. When none are specified, use the defaults in the playbook. Do not put prepared answers, hidden-test guesses, credentials, or unrelated binaries in the submission skill.

## Failure handling

If a required tool or input is absent, try an available equivalent declared in `resources.yaml`; never claim it ran when it did not. Preserve original files, logs, and the last valid partial output. Record the failed operation, observed error, impact, fallback attempted, and the smallest next action needed.

## Dependencies and maintenance

The graph validator and its regression test use only Python 3 standard-library modules and work offline. Stable IDs belong to scientific objects within a source-aware namespace, not to their display labels. On an incremental run, preserve unchanged IDs and write explicit `add`, `merge`, `keep_separate`, and `conflict` decisions; never merge physical samples, model instances, datasets, conditions, or numeric results merely because two papers use the same general term.

## Minimal example

Illustrative only: entity `m1` is a method, entity `d1` is a dataset, and relation `m1 --evaluated_on--> d1` carries direct evidence with page/section locator. A relation whose endpoint is absent or whose evidence is mere co-occurrence must fail validation or be marked uncertain.
