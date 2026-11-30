# Reusable parse schema

This interface is illustrative and contains no formal-case content.

## Structure

```json
{
  "source_sha256":"...",
  "pages":[{
    "page":1,"route":"text","verified":true,
    "verification_note":"compared column transitions and caption against page render",
    "elements":[
      {"id":"p001-heading1","type":"heading","level":1,"text":"source heading","bbox":[0,0,0,0]},
      {"id":"p001-block1","type":"paragraph","text":"source paragraph","bbox":[0,0,0,0]}
    ]
  }]
}
```

Stable IDs use the page plus element kind and local ordinal. Nested table cells, rows, captions, formulas, and footnotes may add suffixes. Coordinates use the extraction tool's documented page coordinate system; do not mix pixel and PDF-point coordinates silently.

## Evidence JSONL

```json
{"id":"ev-001","source_id":"PDF SHA-256 or stable digest","locator":{"page":1,"element_id":"p001-block1"},"excerpt_or_value":"short exact span","supports":"requested output field","evidence_type":"direct","confidence":0.99}
```

For OCR or ambiguous formula content, retain alternatives and use less than perfect confidence. A `direct` excerpt must occur in the indexed page or reconstructed element.

## Coverage report

```json
{"rows":[{"field":"title and authors","status":"complete","evidence_ids":["ev-001"],"gap_reason":""},{"field":"table 2 structure","status":"partial","evidence_ids":[],"gap_reason":"merged-cell boundary cannot be resolved from the supplied scan"}]}
```

Cover requested fields plus title/authors/affiliations, abstract, numbered sections, figures/captions, tables/continuations, displayed equations, footnotes, acknowledgements, and references when present. `partial` and `not_reported` require a concrete gap reason and manual handoff point.
