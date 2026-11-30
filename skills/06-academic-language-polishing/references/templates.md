# Reusable edit templates

These are illustrative interfaces, not formal case answers.

## Edit brief

```json
{
  "language": "English",
  "genre": "journal article",
  "audience": "domain specialists",
  "scope": ["grammar", "terminology", "academic tone"],
  "preserve": ["claim strength", "numbers", "units", "citations", "equation and figure references"],
  "style_source": "case request or not_reported"
}
```

## Glossary TSV

```text
concept\tpreferred\tforbidden_variants\tscope\tsource
example concept\tpreferred term\tvariant A|variant B\twhole manuscript\tcase glossary
```

## Change ledger JSONL

```json
{"id":"chg-001","location":"paragraph 1, sentence 1","original":"The results shows 12% improvement [4].","revision":"The results show a 12% improvement [4].","category":"subject-verb agreement","reason":"Plural subject requires plural verb; protected tokens are unchanged.","confidence":0.99,"needs_author_review":false}
```

## Acceptance checklist

- Deliver the complete revised text, not only advice.
- Every changed sentence has an original/revision pair, category, and reason.
- Numbers, units, citations, URLs/DOIs, equations, and figure/table references are unchanged unless the request explicitly authorizes a documented correction.
- Terminology is consistent with the supplied glossary; conflicts become author queries.
- Added causal, significance, novelty, absolute, negation, modal, or quantifier wording is reviewed against the source.
- A second run on the revised text is stable: remaining changes are substantive corrections, not stylistic churn.
