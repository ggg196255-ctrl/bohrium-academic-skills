#!/usr/bin/env python3
"""Initialize and validate the hidden-case result contract using only stdlib."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def default_for_schema(schema):
    if not isinstance(schema, dict):
        return None
    if "default" in schema:
        return schema["default"]
    kind = schema.get("type")
    if kind == "object" or "properties" in schema:
        return {k: default_for_schema(v) for k, v in schema.get("properties", {}).items()}
    if kind == "array":
        return []
    if kind == "string":
        return ""
    if kind in {"number", "integer"}:
        return None
    if kind == "boolean":
        return False
    return None


def contract_schema(case):
    contract = case.get("output_contract", {})
    if isinstance(contract, dict) and isinstance(contract.get("schema"), dict):
        return contract["schema"]
    return contract if isinstance(contract, dict) else {}


def required_keys(case):
    schema = contract_schema(case)
    if isinstance(schema.get("required"), list):
        return list(schema["required"])
    if isinstance(schema.get("properties"), dict):
        return list(schema["properties"])
    meta = {"description", "notes", "format", "example", "schema", "required"}
    return [k for k in schema if k not in meta]


def make_skeleton(case):
    schema = contract_schema(case)
    if "properties" in schema:
        result = default_for_schema(schema)
    else:
        result = {k: None for k in required_keys(case)}
    if not isinstance(result, dict):
        result = {}
    result["case_id"] = case.get("case_id", case.get("id", ""))
    result.setdefault("status", "partial")
    result.setdefault("sources", [])
    result.setdefault("uncertainty", [])
    result.setdefault("change_records", [])
    return result


def cmd_init(case_path: Path, out_path: Path):
    case = load(case_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        existing = load(out_path)
        skeleton = make_skeleton(case)
        skeleton.update(existing if isinstance(existing, dict) else {})
    else:
        skeleton = make_skeleton(case)
    out_path.write_text(json.dumps(skeleton, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "initialized", "path": str(out_path), "keys": sorted(skeleton)}, ensure_ascii=False))


def cmd_validate(case_path: Path, result_path: Path):
    case = load(case_path)
    result = load(result_path)
    errors = []
    warnings = []
    if not isinstance(result, dict):
        errors.append("result.json must contain a JSON object")
        result = {}
    missing = [k for k in required_keys(case) if k not in result]
    if missing:
        errors.append("missing output_contract keys: " + ", ".join(missing))
    expected_id = case.get("case_id", case.get("id"))
    if expected_id is not None and result.get("case_id") != expected_id:
        errors.append("case_id does not match the input case")
    if result.get("status") not in {"success", "partial", "unable", "refused"}:
        warnings.append("status should be success, partial, unable, or refused")
    if result.get("status") != "success" and not result.get("uncertainty"):
        warnings.append("non-success result should explain limits in uncertainty")
    for key in ("sources", "uncertainty", "change_records"):
        if key in result and not isinstance(result[key], list):
            warnings.append(f"{key} should be a list")
    report = {"valid": not errors, "errors": errors, "warnings": warnings}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if not errors else 2)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    p_init = sub.add_parser("init")
    p_init.add_argument("--case", default="/input/case.json", type=Path)
    p_init.add_argument("--out", default="/app/output/result.json", type=Path)
    p_val = sub.add_parser("validate")
    p_val.add_argument("--case", default="/input/case.json", type=Path)
    p_val.add_argument("--result", default="/app/output/result.json", type=Path)
    args = parser.parse_args()
    if args.command == "init":
        cmd_init(args.case, args.out)
    else:
        cmd_validate(args.case, args.result)


if __name__ == "__main__":
    main()
