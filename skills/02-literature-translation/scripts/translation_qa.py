#!/usr/bin/env python3
"""Validate aligned scientific translation segments and terminology invariants."""
from __future__ import annotations
import argparse, csv, json, re, sys
from pathlib import Path

NUM = re.compile(r"(?<![\w.])[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?%?")
CITE = re.compile(r"\[[0-9,;\-–\s]+\]|(?:Fig(?:ure)?|Table|Eq(?:uation)?)\.?\s*\d+[A-Za-z]?", re.I)

def load_rows(path: Path):
    text=path.read_text(encoding="utf-8")
    data=json.loads(text) if text.lstrip().startswith(("[","{")) else [json.loads(x) for x in text.splitlines() if x.strip()]
    if isinstance(data,dict): data=data.get("segments",[]) if isinstance(data.get("segments"),list) else [data]
    return data

def glossary(path: Path|None):
    if not path: return []
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.reader(f,delimiter="\t"))
    if rows and rows[0] and rows[0][0].lower() in {"source","term","source_term"}: rows=rows[1:]
    return [(r[0].strip(),r[1].strip()) for r in rows if len(r)>=2 and r[0].strip() and r[1].strip()]

def main():
    p=argparse.ArgumentParser();p.add_argument("--segments",type=Path,required=True);p.add_argument("--glossary",type=Path);p.add_argument("--out",type=Path,default=Path("/app/output/translation_qa.json"));a=p.parse_args()
    rows=load_rows(a.segments); terms=glossary(a.glossary); errors=[]; warnings=[]; ids=set(); checks=[]
    term_targets={}
    for source_term,target_term in terms:
        key=source_term.casefold();term_targets.setdefault(key,set()).add(target_term.casefold())
    for source_term,targets in term_targets.items():
        if len(targets)>1: errors.append(f"glossary conflict for {source_term!r}: {sorted(targets)}")
    for i,row in enumerate(rows):
        owner=f"segments[{i}]"
        if not isinstance(row,dict): errors.append(f"{owner}: not an object"); continue
        sid=str(row.get("id","")).strip(); src=str(row.get("source","")).strip(); tgt=str(row.get("target","")).strip()
        if not sid: errors.append(f"{owner}: missing id")
        elif sid in ids: errors.append(f"{owner}: duplicate id {sid}")
        ids.add(sid)
        if not src or not tgt: errors.append(f"{owner}: source/target must be non-empty"); continue
        if not row.get("source_id") or not row.get("locator"): warnings.append(f"{sid}: source_id/locator absent")
        if row.get("status") not in {"translated","partial","blocked"}: warnings.append(f"{sid}: status absent or invalid")
        if row.get("status") in {"partial","blocked"} and not row.get("review_notes"): errors.append(f"{sid}: partial/blocked segment requires review_notes")
        src_nums,tgt_nums=NUM.findall(src),NUM.findall(tgt); src_cites,tgt_cites=CITE.findall(src),CITE.findall(tgt)
        if src_nums!=tgt_nums: errors.append(f"{sid}: numeric invariant mismatch {src_nums} != {tgt_nums}")
        if [x.lower() for x in src_cites]!=[x.lower() for x in tgt_cites]: errors.append(f"{sid}: citation/figure/table invariant mismatch")
        ratio=len(tgt)/max(1,len(src))
        if ratio<0.25 or ratio>4: warnings.append(f"{sid}: unusual target/source length ratio {ratio:.2f}")
        for source_term,target_term in terms:
            if re.search(re.escape(source_term),src,re.I) and not re.search(re.escape(target_term),tgt,re.I):
                errors.append(f"{sid}: glossary target missing for {source_term!r} -> {target_term!r}")
        checks.append({"id":sid,"numbers":src_nums,"references":src_cites,"length_ratio":round(ratio,3)})
    if not rows: errors.append("no translation segments")
    report={"valid":not errors,"segments":len(rows),"errors":errors,"warnings":warnings,"checks":checks}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"valid":not errors,"report":str(a.out),"errors":len(errors),"warnings":len(warnings)},ensure_ascii=False));raise SystemExit(0 if not errors else 2)
if __name__=="__main__": main()
