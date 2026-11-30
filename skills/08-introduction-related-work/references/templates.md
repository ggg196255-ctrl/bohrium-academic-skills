# Argument matrix templates

Illustrative interface only; never copy its content into a formal case.

```json
{
  "works": [{
    "id": "w1", "citation_key": "AuthorYear", "locator": "p. 3, Methods",
    "problem": "reported problem", "method": "reported method",
    "evaluation": "reported setting", "limitation": "author-stated or carefully attributed limitation",
    "comparison_axes": ["method route", "evaluation regime"],
    "evidence": [{"source_id":"paper-1","locator":"p. 3","excerpt_or_value":"short source span"}]
  }],
  "claims": [{"id":"c1","text":"bounded comparative claim","source_work_ids":["w1"],"evidence":[{"source_id":"paper-1","locator":"p. 3","excerpt_or_value":"short span"}]}],
  "gaps": [{"id":"g1","text":"narrow gap","scope":"specified setting","derived_from_claim_ids":["c1"],"derivation":"why the cited limitation supports this gap"}],
  "contributions": [{"id":"k1","text":"bounded contribution","gap_ids":["g1"],"manuscript_evidence":[{"source_id":"target-manuscript","locator":"Methods §2","excerpt_or_value":"implemented method"}]}]
}
```

Draft order: concrete context → grouped comparison → evidence-derived gap → contributions mapped to the target manuscript. Keep a citation map and author queries beside the editable draft. The audit reports missing prose coverage and risky novelty/superiority language for review; it must not fabricate citations to make the report green.
