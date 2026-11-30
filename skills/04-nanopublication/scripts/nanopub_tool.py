#!/usr/bin/env python3
"""Normalize and validate evidence-bound nanopublications."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path

def load(path):
    t=path.read_text(encoding="utf-8");d=json.loads(t) if t.lstrip().startswith(("[","{")) else [json.loads(x) for x in t.splitlines() if x.strip()]
    if isinstance(d,dict): d=d.get("nanopublications",[d])
    return d
def canonical(a): return json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(",",":"))
def main():
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--normalized",type=Path);p.add_argument("--report",type=Path,default=Path("/app/output/nanopub_qa.json"));a=p.parse_args()
    rows=load(a.input);errors=[];warnings=[];seen_ids=set();seen_assertions={};normalized=[]
    for i,np in enumerate(rows):
        owner=f"nanopublications[{i}]"
        if not isinstance(np,dict): errors.append(f"{owner}: not an object");continue
        assertion=np.get("assertion")
        if not isinstance(assertion,dict): errors.append(f"{owner}: assertion must be an object");continue
        for k in ("subject","predicate","object"):
            if assertion.get(k) in (None,""): errors.append(f"{owner}: assertion.{k} missing")
        key=canonical(assertion); np=dict(np); np.setdefault("id","np-"+hashlib.sha256(key.encode()).hexdigest()[:16])
        if np["id"] in seen_ids: errors.append(f"{owner}: duplicate id {np['id']}")
        seen_ids.add(np["id"])
        if key in seen_assertions: warnings.append(f"{owner}: duplicate assertion of {seen_assertions[key]}")
        seen_assertions[key]=np["id"]
        ev=np.get("evidence")
        if not isinstance(ev,list) or not ev: errors.append(f"{owner}: evidence must be non-empty")
        else:
            for j,e in enumerate(ev):
                if not isinstance(e,dict) or not e.get("locator") or not e.get("excerpt_or_value"): errors.append(f"{owner}.evidence[{j}]: locator and excerpt_or_value required")
                if isinstance(e,dict) and e.get("evidence_type") not in {"direct","indirect","conflicting"}: errors.append(f"{owner}.evidence[{j}]: invalid evidence_type")
        prov=np.get("provenance")
        if not isinstance(prov,dict) or not prov.get("source_id") or not prov.get("source_locator"): errors.append(f"{owner}: provenance source_id/source_locator required")
        pub=np.get("publication_info")
        if not isinstance(pub,dict) or not pub.get("created_at") or not pub.get("created_by"): errors.append(f"{owner}: publication_info created_at/created_by required")
        normalized.append(np)
    if not rows: errors.append("no nanopublications")
    if a.normalized:
        a.normalized.parent.mkdir(parents=True,exist_ok=True);a.normalized.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in normalized),encoding="utf-8")
    report={"valid":not errors,"count":len(rows),"errors":errors,"warnings":warnings}
    a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"valid":not errors,"report":str(a.report),"errors":len(errors)},ensure_ascii=False));raise SystemExit(0 if not errors else 2)
if __name__=="__main__": main()
