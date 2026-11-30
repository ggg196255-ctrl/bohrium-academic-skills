# Reusable methods evidence template

This schema is illustrative and contains no formal-case answers. Replace every value with evidence from the supplied materials; retain `missing` or `conflicting` states when appropriate.

```json
{
  "source_inventory": [
    {"id":"cfg-1","path":"resolved/config.yaml","type":"configuration","sha256":"...","role":"executed settings"}
  ],
  "parameters": [
    {
      "name":"parameter name","value":"source value","unit":"dimensionless",
      "scope":"training","status":"reported","precedence":"executed log over config over prose",
      "evidence":[{"source_id":"cfg-1","locator":"key.path","excerpt_or_value":"key: value"}]
    }
  ],
  "datasets": [
    {
      "name":"dataset name","version":"reported version","size":null,
      "preprocessing":["reported step"],
      "splits":[{"name":"train","size":null,"proportion":null,"method":"reported split method","purpose":"model fitting"}],
      "evidence":[{"source_id":"cfg-1","locator":"data section","excerpt_or_value":"short source span"}]
    }
  ],
  "procedures": [
    {
      "id":"step-01","input":"specified input","operation":"ordered executable action",
      "output":"observable output","decision_condition":"reported stop or branch condition",
      "evidence":[{"source_id":"cfg-1","locator":"script:function or lines","excerpt_or_value":"short source span"}]
    }
  ],
  "environment": {"software_versions":[],"hardware":[],"commands":[]},
  "baselines": [
    {"name":"baseline","version":"reported version","budget_parity":"reported, false, or not_reported","evidence":[{"source_id":"cfg-1","locator":"comparison section","excerpt_or_value":"short source span"}]}
  ],
  "metrics": [
    {"name":"metric","definition":"reported definition","aggregation":"reported aggregation","evidence":[{"source_id":"cfg-1","locator":"metric config","excerpt_or_value":"short source span"}]}
  ],
  "run_policy": {"seeds":"reported list or not_reported","repeats":"reported count or not_reported","statistics":"reported procedure or not_reported"},
  "limitations": [{"scenario":"specific failure boundary","impact":"affected claim or use","evidence":[]}],
  "coverage": [
    {"field":"steps","status":"complete","reason":""},
    {"field":"experimental setting","status":"partial","reason":"hardware not reported"},
    {"field":"parameters","status":"complete","reason":""},
    {"field":"datasets and splits","status":"complete","reason":""},
    {"field":"baselines and metrics","status":"complete","reason":""},
    {"field":"reproducibility and limitations","status":"partial","reason":"seed policy not reported"}
  ]
}
```

For a missing or conflicting parameter, set `status` accordingly, preserve every competing evidence item, add `author_query`, and state the affected procedure or conclusion. Do not substitute a conventional default. A draft is complete only when its prose, parameter table, coverage matrix, and reproducibility checklist agree.
