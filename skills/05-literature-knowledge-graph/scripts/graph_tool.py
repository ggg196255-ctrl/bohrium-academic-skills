#!/usr/bin/env python3
"""Validate evidence-bound literature graph JSON."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def ev_errors(items,owner):
    if not isinstance(items,list) or not items:return [f"{owner}: evidence required"]
    return [f"{owner}.evidence[{i}]: locator/excerpt required" for i,x in enumerate(items) if not isinstance(x,dict) or not x.get("locator") or not x.get("excerpt_or_value")]
def ev_warnings(items,owner):
    out=[]
    if not isinstance(items,list):return out
    for i,x in enumerate(items):
        if not isinstance(x,dict):continue
        if not x.get("source_id"):out.append(f"{owner}.evidence[{i}]: source_id missing")
        if not x.get("paragraph_id"):out.append(f"{owner}.evidence[{i}]: paragraph_id missing; retain the supplied record identifier when available")
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("--graph",type=Path,required=True);p.add_argument("--out",type=Path,default=Path("/app/output/graph_qa.json"));a=p.parse_args();d=json.loads(a.graph.read_text(encoding="utf-8"));errors=[];warnings=[]
    entities=d.get("entities",[]);relations=d.get("relations",[]);queries=d.get("queries",[]);ids=set();labels={}
    for i,e in enumerate(entities):
        o=f"entities[{i}]";eid=str(e.get("id","")).strip() if isinstance(e,dict) else ""
        if not eid:errors.append(f"{o}: id missing");continue
        if eid in ids:errors.append(f"{o}: duplicate id {eid}")
        ids.add(eid)
        if not e.get("label") or not e.get("type"):errors.append(f"{o}: label/type required")
        errors+=ev_errors(e.get("evidence"),o);warnings+=ev_warnings(e.get("evidence"),o)
        norm=str(e.get("label","")).casefold().strip();labels.setdefault(norm,[]).append(eid)
    for label,group in labels.items():
        if label and len(group)>1:warnings.append(f"possible unresolved duplicate label {label!r}: {group}")
    edge_keys=set()
    for i,r in enumerate(relations):
        o=f"relations[{i}]"
        if not isinstance(r,dict):errors.append(f"{o}: not an object");continue
        s,pred,obj=r.get("subject"),r.get("predicate"),r.get("object")
        if s not in ids:errors.append(f"{o}: unknown subject {s}")
        if obj not in ids:errors.append(f"{o}: unknown object {obj}")
        if not pred:errors.append(f"{o}: predicate missing")
        if s==obj:warnings.append(f"{o}: self-loop requires review")
        key=(s,pred,obj,json.dumps(r.get("conditions",{}),sort_keys=True,ensure_ascii=False))
        if key in edge_keys:warnings.append(f"{o}: duplicate qualified edge")
        edge_keys.add(key);errors+=ev_errors(r.get("evidence"),o);warnings+=ev_warnings(r.get("evidence"),o)
        if r.get("evidence_strength") not in {"direct","indirect","conflicting"}:errors.append(f"{o}: evidence_strength invalid")
    if len(queries)<3:warnings.append("fewer than three demonstrated graph queries")
    for i,q in enumerate(queries):
        if not isinstance(q,dict) or not q.get("question"):errors.append(f"queries[{i}]: question required");continue
        entity_results=q.get("result_entity_ids",q.get("result_ids"))
        if not isinstance(entity_results,list):errors.append(f"queries[{i}]: result_entity_ids required");continue
        if any(x not in ids for x in entity_results):errors.append(f"queries[{i}]: unknown result entity id")
        relation_results=q.get("result_relation_ids")
        if not isinstance(relation_results,list):warnings.append(f"queries[{i}]: result_relation_ids absent; answer subgraph is incomplete")
        if not q.get("status") or "answer" not in q:warnings.append(f"queries[{i}]: status/answer absent; record the executed query outcome")
        if not q.get("evidence_relation_ids"):warnings.append(f"queries[{i}]: evidence_relation_ids absent")
    if not isinstance(d.get("resolution"),list):warnings.append("resolution log absent; record merge and keep-separate decisions")
    if not entities:errors.append("no entities")
    report={"valid":not errors,"counts":{"entities":len(entities),"relations":len(relations),"queries":len(queries)},"errors":errors,"warnings":warnings}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps({"valid":not errors,"report":str(a.out)},ensure_ascii=False));raise SystemExit(0 if not errors else 2)
if __name__=="__main__":main()
