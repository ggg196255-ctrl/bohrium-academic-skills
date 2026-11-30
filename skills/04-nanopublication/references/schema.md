# Nanopublication field dictionary

Illustrative interface only; it is not a formal-case answer.

```json
{
  "id":"np-deterministic-id",
  "assertion":{
    "subject":"source-grounded entity or variable",
    "predicate":"controlled relation",
    "object":"entity, value, or bounded finding",
    "qualifiers":{"condition":"reported condition","population_or_system":"reported scope","comparator":"reported comparator","uncertainty":"reported uncertainty"},
    "attribution":"author_reported"
  },
  "evidence":[{
    "source_id":"paper digest","locator":"page/section/table/paragraph identifier",
    "excerpt_or_value":"minimal sufficient exact span","supports":"assertion",
    "evidence_type":"direct","confidence":0.98
  }],
  "provenance":{
    "source_id":"paper digest","source_locator":"same resolvable source location",
    "work":{"title":"reported title","authors":["reported author"],"year":"reported year","version":"reported version","identifiers":{}},
    "transformation":"atomic split without factual expansion"
  },
  "publication_info":{"created_at":"ISO-8601 timestamp","created_by":"agent/workflow identifier","schema_version":"1.0"}
}
```

An assertion is atomic when one evidence-supported proposition can be accepted or rejected without accepting another independent proposition. Preserve units, polarity, direction, population/system, conditions, comparator, uncertainty, and author versus cited-background attribution. Use `indirect` or `conflicting` rather than promoting synthesis to direct evidence. Missing metadata remains missing; never fabricate DOI, ORCID, version, or access time.
