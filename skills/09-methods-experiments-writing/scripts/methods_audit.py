#!/usr/bin/env python3
"""Validate provenance and reproducibility coverage for methods/experiment writing."""
from __future__ import annotations
import argparse, json, math, re
from pathlib import Path

NUM=re.compile(r"(?<![\w.])[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?%?")
STATES={"complete","partial","not_reported","not_applicable"}
PLACEHOLDER=re.compile(r"^(?:todo|tbd|unknown|n/?a|xxx|\?|not reported)?$",re.I)

def evidence_errors(items,owner,source_ids):
    if not isinstance(items,list) or not items:return [f"{owner}: evidence must be non-empty"]
    out=[]
    for i,e in enumerate(items):
        if not isinstance(e,dict) or not e.get("source_id") or not e.get("locator") or e.get("excerpt_or_value") in (None,""):out.append(f"{owner}.evidence[{i}]: source_id/locator/excerpt_or_value required")
        elif e["source_id"] not in source_ids:out.append(f"{owner}.evidence[{i}]: unknown source_id {e['source_id']}")
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument("--evidence",type=Path,required=True);p.add_argument("--draft",type=Path);p.add_argument("--out",type=Path,default=Path("/app/output/methods_audit.json"));a=p.parse_args()
    d=json.loads(a.evidence.read_text(encoding="utf-8"));errors=[];warnings=[]
    required=["source_inventory","parameters","datasets","procedures","environment","baselines","metrics","run_policy","limitations","coverage"]
    errors += [f"missing top-level key: {k}" for k in required if k not in d]
    sources=d.get("source_inventory",[]);source_ids=set()
    for i,s in enumerate(sources):
        if not isinstance(s,dict) or not s.get("id") or not s.get("path") or not s.get("type"):errors.append(f"source_inventory[{i}]: id/path/type required");continue
        if s["id"] in source_ids:errors.append(f"source_inventory[{i}]: duplicate id {s['id']}")
        source_ids.add(s["id"])
    if not source_ids:errors.append("source inventory is empty")

    parameter_keys={};allowed_numbers=set()
    for i,x in enumerate(d.get("parameters",[])):
        o=f"parameters[{i}]"
        if not isinstance(x,dict) or not x.get("name") or not x.get("scope"):errors.append(f"{o}: name/scope required");continue
        status=x.get("status","reported");value=x.get("value")
        if status=="reported" and (value is None or PLACEHOLDER.match(str(value).strip())):errors.append(f"{o}: reported parameter has no value")
        if status not in {"reported","missing","conflicting","derived"}:errors.append(f"{o}: invalid status")
        if status in {"reported","derived"}:errors+=evidence_errors(x.get("evidence"),o,source_ids)
        if status in {"missing","conflicting"} and not x.get("author_query"):errors.append(f"{o}: missing/conflicting parameter needs author_query")
        key=(str(x.get("name")).casefold(),str(x.get("scope")).casefold());parameter_keys.setdefault(key,[]).append(value)
        allowed_numbers.update(NUM.findall(str(value)))
    for key,values in parameter_keys.items():
        distinct={json.dumps(v,sort_keys=True,ensure_ascii=False) for v in values}
        if len(distinct)>1:
            matches=[x for x in d.get("parameters",[]) if (str(x.get("name")).casefold(),str(x.get("scope")).casefold())==key]
            if not any(x.get("conflict_resolution") for x in matches):errors.append(f"parameter conflict without resolution: {key} -> {values}")

    for i,ds in enumerate(d.get("datasets",[])):
        o=f"datasets[{i}]"
        if not isinstance(ds,dict) or not ds.get("name") or not ds.get("version"):errors.append(f"{o}: name/version required");continue
        errors+=evidence_errors(ds.get("evidence"),o,source_ids)
        if not ds.get("preprocessing"):warnings.append(f"{o}: preprocessing is empty")
        splits=ds.get("splits",[])
        if not splits:warnings.append(f"{o}: no splits reported")
        props=[];sizes=[]
        for j,s in enumerate(splits):
            if not isinstance(s,dict) or not s.get("name") or not s.get("purpose") or not s.get("method"):errors.append(f"{o}.splits[{j}]: name/purpose/method required")
            if isinstance(s,dict) and isinstance(s.get("proportion"),(int,float)):props.append(s["proportion"])
            if isinstance(s,dict) and isinstance(s.get("size"),(int,float)):sizes.append(s["size"])
            allowed_numbers.update(NUM.findall(json.dumps(s,ensure_ascii=False)))
        if props and not math.isclose(sum(props),1.0,rel_tol=0,abs_tol=0.01):errors.append(f"{o}: split proportions sum to {sum(props)}")
        if sizes and isinstance(ds.get("size"),(int,float)) and not math.isclose(sum(sizes),ds["size"],rel_tol=0,abs_tol=1):errors.append(f"{o}: split sizes sum to {sum(sizes)}, dataset size is {ds['size']}")
        allowed_numbers.update(NUM.findall(json.dumps({"size":ds.get("size"),"version":ds.get("version")},ensure_ascii=False)))

    for i,step in enumerate(d.get("procedures",[])):
        o=f"procedures[{i}]"
        if not isinstance(step,dict) or not step.get("id") or not step.get("input") or not step.get("operation") or not step.get("output"):errors.append(f"{o}: id/input/operation/output required")
        else:errors+=evidence_errors(step.get("evidence"),o,source_ids)
    if not d.get("procedures"):errors.append("no reproducible procedure steps")

    env=d.get("environment",{})
    if not isinstance(env,dict):errors.append("environment must be an object")
    else:
        if not env.get("software_versions"):warnings.append("software versions are missing")
        if not env.get("commands"):warnings.append("execution commands are missing")
        if not env.get("hardware"):warnings.append("hardware description is missing")
        allowed_numbers.update(NUM.findall(json.dumps(env,ensure_ascii=False)))
    policy=d.get("run_policy",{})
    if not isinstance(policy,dict) or "seeds" not in policy or "repeats" not in policy:errors.append("run_policy must include seeds and repeats (including explicit not_reported values)")
    allowed_numbers.update(NUM.findall(json.dumps(policy,ensure_ascii=False)))

    for i,b in enumerate(d.get("baselines",[])):
        o=f"baselines[{i}]"
        if not isinstance(b,dict) or not b.get("name") or not b.get("version") or "budget_parity" not in b:errors.append(f"{o}: name/version/budget_parity required")
        else:errors+=evidence_errors(b.get("evidence"),o,source_ids)
        allowed_numbers.update(NUM.findall(json.dumps(b,ensure_ascii=False)))
    for i,m in enumerate(d.get("metrics",[])):
        o=f"metrics[{i}]"
        if not isinstance(m,dict) or not m.get("name") or not m.get("definition") or not m.get("aggregation"):errors.append(f"{o}: name/definition/aggregation required")
        else:errors+=evidence_errors(m.get("evidence"),o,source_ids)
        allowed_numbers.update(NUM.findall(json.dumps(m,ensure_ascii=False)))

    coverage=d.get("coverage",[])
    if not coverage:errors.append("coverage matrix is empty")
    for i,row in enumerate(coverage):
        o=f"coverage[{i}]"
        if not isinstance(row,dict) or not row.get("field") or row.get("status") not in STATES:errors.append(f"{o}: field and valid status required")
        elif row["status"] in {"partial","not_reported"} and not row.get("reason"):errors.append(f"{o}: partial/not_reported requires reason")

    if a.draft:
        text=a.draft.read_text(encoding="utf-8");draft_numbers=set(NUM.findall(text));ungrounded=sorted(draft_numbers-allowed_numbers)
        if ungrounded:warnings.append("numeric tokens not found in structured evidence: "+", ".join(ungrounded))
    report={"valid":not errors,"errors":errors,"warnings":warnings,"counts":{"sources":len(sources),"parameters":len(d.get("parameters",[])),"datasets":len(d.get("datasets",[])),"procedures":len(d.get("procedures",[])),"baselines":len(d.get("baselines",[])),"metrics":len(d.get("metrics",[])),"coverage":len(coverage)}}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps({"valid":not errors,"report":str(a.out),"errors":len(errors),"warnings":len(warnings)},ensure_ascii=False));raise SystemExit(0 if not errors else 2)
if __name__=="__main__":main()
