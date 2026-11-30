# Methods and experiments writing playbook

## Extract before drafting

- Inventory code revision, configuration files, logs, datasets/versions, preprocessing, hardware/software, random seeds, repeats, commands, metrics, baselines, and statistical procedures.
- Build a source map for every parameter: name, value, unit, scope, source file plus key/line, precedence, and conflicts. Prefer executed config/log evidence over comments or stale prose.
- Separate training, validation, testing, ablation, and inference conditions. Never carry a value across conditions without evidence.
- Materialize this evidence in `/app/work/methods_evidence.json` and run `methods_audit.py` before writing prose. Treat the audit schema as a provenance ledger, not as a substitute for reading the actual sources.

## Write for reproduction

- Describe each method step with input, operation, output, and decision condition. Preserve algorithmic order and dependencies.
- State dataset identity, version, size, preprocessing, split method/proportions, leakage controls, and role of each subset.
- State baselines and versions, budget parity, metrics, aggregation, uncertainty/statistics, repeat count, and seed policy.
- Provide environment and command information sufficient to reproduce, using placeholders only when the source truly lacks a value and marking them as author queries.

## Verify

- Cross-check every numeric statement against the source map and every table against the prose.
- Run available commands only when safe and within budget; report observed results, not expected success.
- Complete a reproducibility checklist and list concrete missing items, conflicts, and affected conclusions. Do not fill gaps with conventional defaults.
- Run `methods_audit.py` again on the final draft. Investigate every numeric token not grounded in the evidence ledger, including counts, proportions, thresholds, seeds, epochs, confidence levels, and hardware quantities.
- A complete methods section must distinguish observed run state from intended configuration. When logs disagree with configs, report both, apply the documented precedence rule, and preserve the conflict record.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
