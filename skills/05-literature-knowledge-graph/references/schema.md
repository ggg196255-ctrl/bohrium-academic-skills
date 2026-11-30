# Source-aware graph schema

This is a reusable interface, not a formal-case answer.

```json
{
  "source_inventory": [{"source_id":"paper-1","doi":"reported DOI","title":"reported title","content_sha256":"..."}],
  "ontology": {
    "entity_types":["method","material","task","metric","finding"],
    "predicates":["uses","evaluated_on","reports","supports","contradicts"]
  },
  "entities": [{
    "id":"paper-1:method:001","label":"original label","canonical_label":"normalized label",
    "type":"method","aliases":[],
    "evidence":[{"source_id":"paper-1","paragraph_id":"p-12","locator":"JATS paragraph p-12","excerpt_or_value":"short exact span"}]
  }],
  "relations": [{
    "id":"edge-001","subject":"paper-1:method:001","predicate":"evaluated_on","object":"paper-1:task:002",
    "conditions":{},"evidence_strength":"direct","attribution":"author_reported",
    "evidence":[{"source_id":"paper-1","paragraph_id":"p-18","locator":"JATS paragraph p-18","excerpt_or_value":"short exact span"}]
  }],
  "resolution": [{
    "left_id":"paper-1:method:001","right_id":"paper-2:method:004","decision":"keep_separate",
    "rationale":"same general term does not establish the same implementation or instance","evidence":[]
  }],
  "queries": [{
    "question":"a concrete case question","status":"answered","answer":"bounded answer",
    "result_entity_ids":["paper-1:method:001","paper-1:task:002"],
    "result_relation_ids":["edge-001"],"evidence_relation_ids":["edge-001"]
  }]
}
```

Use the organizer-provided paragraph or record identifier as `paragraph_id`; do not invent PDF page numbers. Keep independently licensed papers as distinct sources even when another file aggregates them. Every merge must have positive identity evidence and a reversible decision record. For an empty query result, return `status: undetermined`, the bounded search performed, and the missing relation rather than fabricating a path.
