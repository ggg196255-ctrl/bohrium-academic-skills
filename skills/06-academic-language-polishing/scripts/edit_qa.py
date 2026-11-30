#!/usr/bin/env python3
"""Check semantic invariants and the change ledger for academic editing."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path

NUM=re.compile(r"(?<![\w.])[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?%?")
REF=re.compile(r"\[[0-9,;\-–\s]+\]|(?:Fig(?:ure)?|Table|Eq(?:uation)?)\.?\s*\d+[A-Za-z]?",re.I)
URL=re.compile(r"https?://\S+|10\.\d{4,9}/[-._;()/:A-Z0-9]+",re.I)
UNIT=re.compile(r"(?<!\w)(?:mg|g|kg|µg|ug|mL|L|µL|uL|mm|cm|m|km|s|min|h|Hz|kHz|MHz|°C|K|Pa|kPa|MPa)(?!\w)",re.I)
RISK=re.compile(r"\b(prove[sd]?|always|never|unprecedented|breakthrough|significantly|causes?|may|might|could|must)\b|证明|始终|从不|首次|突破|显著|导致|可能|必须",re.I)
def load_changes(path):
    t=path.read_text(encoding="utf-8");d=json.loads(t) if t.lstrip().startswith(("[","{")) else [json.loads(x) for x in t.splitlines() if x.strip()]
    return d.get("changes",[]) if isinstance(d,dict) and isinstance(d.get("changes"),list) else ([d] if isinstance(d,dict) else d)
def main():
    p=argparse.ArgumentParser();p.add_argument("--original",type=Path,required=True);p.add_argument("--revised",type=Path,required=True);p.add_argument("--changes",type=Path,required=True);p.add_argument("--glossary",type=Path);p.add_argument("--out",type=Path,default=Path("/app/output/edit_qa.json"));a=p.parse_args()
    old=a.original.read_text(encoding="utf-8");new=a.revised.read_text(encoding="utf-8");changes=load_changes(a.changes);errors=[];warnings=[]
    for label,rx in (("numbers",NUM),("units",UNIT),("citations/figure references",REF),("URLs/DOIs",URL)):
        x=rx.findall(old);y=rx.findall(new)
        if x!=y:errors.append(f"protected {label} changed: {x} != {y}")
    if old!=new and not changes:errors.append("text changed but change ledger is empty")
    for i,c in enumerate(changes):
        if not isinstance(c,dict) or not c.get("id") or not c.get("original") or not c.get("revision") or not c.get("category") or not c.get("reason"):errors.append(f"changes[{i}]: id/original/revision/category/reason required")
        elif c["original"] not in old:warnings.append(f"changes[{i}]: original span not found verbatim")
        elif c["revision"] not in new:warnings.append(f"changes[{i}]: revision span not found verbatim")
    added_risk=sorted(set(x.lower() for x in RISK.findall(new))-set(x.lower() for x in RISK.findall(old)))
    if added_risk:warnings.append("new claim-strength words require source check: "+", ".join(added_risk))
    if a.glossary and a.glossary.exists():
        for row_no,line in enumerate(a.glossary.read_text(encoding="utf-8").splitlines()[1:],start=2):
            cells=line.split("\t")
            if len(cells)<2 or not cells[1].strip():warnings.append(f"glossary row {row_no}: preferred term missing");continue
            preferred=cells[1].strip()
            if preferred.casefold() in old.casefold() and preferred.casefold() not in new.casefold():warnings.append(f"glossary preferred term disappeared: {preferred}")
    report={"valid":not errors,"errors":errors,"warnings":warnings,"counts":{"changes":len(changes),"original_chars":len(old),"revised_chars":len(new)}}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps({"valid":not errors,"report":str(a.out)},ensure_ascii=False));raise SystemExit(0 if not errors else 2)
if __name__=="__main__":main()
