# Format-independent citation map

Illustrative schema only; replace all values with the supplied manuscript and reference library.

```json
{
  "records": [{
    "id":"ref-001","original_id":"source library key","title":"reported title","authors":["reported author"],
    "year":"2024","doi":"10.xxxx/example","type":"article","verification_status":"not_checked",
    "source":{"source_id":"library-1","locator":"record 7","excerpt_or_value":"original metadata"}
  }],
  "citation_points": [{
    "id":"cite-001","manuscript_locator":"section 2, sentence 3","claim":"bounded nearby claim",
    "record_ids":["ref-001"],"support_status":"direct",
    "evidence":[{"source_id":"ref-001","locator":"abstract or supplied full text locator","excerpt_or_value":"short supporting span"}]
  }],
  "merge_decisions": [{
    "record_ids":["ref-001","ref-009"],"decision":"merge","canonical_id":"ref-001",
    "basis":["normalized DOI match"],"reversible":true
  }],
  "style":{"system":"author-year","specification":"case-provided style","version":"reported version"},
  "coverage":[{"field":"all manuscript citation points","status":"complete","reason":""}]
}
```

Allowed support states are `direct`, `partial`, `contextual`, `contradictory`, `unverifiable`, and `not_checked`. A citation point may reference multiple records, but each record must contribute identifiable support. Keep preprint and version-of-record entries separate unless positive identity evidence justifies a reversible merge. Preserve original metadata alongside normalized fields and never overwrite uncertainty.
