# Reusable note schema and acceptance rules

This is an interface description, not a formal-case answer.

## Stable identity

- `source.id`: first 16 hexadecimal characters of the source SHA-256 from `source_report.json`.
- `block_id`: extractor-assigned address such as `u0003-b0002`; pair it with `source_id` when more than one source is present.
- `note.id`: stable, human-readable identifier such as `s1-method-003`; do not renumber unchanged notes on a repeat run.

## Evidence object

```json
{
  "source_id": "source digest identifier",
  "block_id": "u0003-b0002",
  "locator": "page 3, Methods",
  "excerpt_or_value": "short exact span or reported value",
  "supports": "the precise note field supported",
  "evidence_type": "direct",
  "confidence": 0.98
}
```

Use `direct` only when the excerpt occurs in the indexed block. Use `calculated`, `indirect`, `inference`, or `conflicting` for transformed or disputed content and explain the derivation or uncertainty beside the note.

## Coverage row

```json
{
  "field": "requested field or major source section",
  "status": "complete",
  "note_ids": ["s1-method-003"],
  "reason": ""
}
```

Allowed states are `complete`, `partial`, `not_reported`, and `not_applicable`. `partial` and `not_reported` require a reason. The matrix must cover every requested output field and every major source section; a fluent summary cannot substitute for a missing row.

## Acceptance checklist

- The outline follows the source's actual section order and distinguishes author claims from cited background.
- Research question, data/materials, method conditions, findings, and limitations are recorded or explicitly marked unavailable.
- Every key note resolves to an indexed source block; direct excerpts pass `evidence_link_check.py`.
- Reported numbers, units, comparators, uncertainty, population/data split, and experimental conditions remain attached to the finding they qualify.
- Conflicts, missing information, extraction failures, and model inference remain visible in `uncertainty` or dedicated note types.
- The exact `output_contract` and `case_id` are preserved in `result.json`; supporting notes do not replace the requested result fields.
