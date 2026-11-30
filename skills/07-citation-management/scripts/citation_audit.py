#!/usr/bin/env python3
"""Audit LaTeX/BibTeX citation-reference integrity and duplicate identifiers."""
from __future__ import annotations
import argparse,json,re
from pathlib import Path

ENTRY=re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,(.*?)(?=\n@\w+\s*\{|\Z)",re.S|re.I)
FIELD=re.compile(r"\b(\w+)\s*=\s*[\{\"](.*?)[\}\"]\s*,?\s*$",re.M|re.S)
CITE=re.compile(r"\\cite\w*\s*\{([^}]+)\}")
DOI=re.compile(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+",re.I)
def norm(s):return re.sub(r"[^a-z0-9]+","",s.casefold())
def main():
    p=argparse.ArgumentParser();p.add_argument("--manuscript",type=Path,required=True);p.add_argument("--bib",type=Path,required=True);p.add_argument("--out",type=Path,default=Path("/app/output/citation_audit.json"));a=p.parse_args();m=a.manuscript.read_text(encoding="utf-8");b=a.bib.read_text(encoding="utf-8");errors=[];warnings=[]
    entries={};dupes=[];doi_map={};title_map={}
    for key,body in ENTRY.findall(b):
        if key in entries:errors.append(f"duplicate BibTeX key: {key}");continue
        fields={k.lower():v.strip().replace("\n"," ") for k,v in FIELD.findall(body)};entries[key]=fields
        doi=(fields.get("doi") or "").lower().replace("https://doi.org/","").strip()
        title=norm(fields.get("title", ""))
        if doi:
            if doi in doi_map:dupes.append({"reason":"same DOI","keys":[doi_map[doi],key]})
            doi_map[doi]=key
        if title:
            if title in title_map:dupes.append({"reason":"same normalized title","keys":[title_map[title],key]})
            title_map[title]=key
        if not fields.get("title") or not fields.get("author") or not fields.get("year"):warnings.append(f"{key}: missing title/author/year")
    cited=[]
    for group in CITE.findall(m):cited += [x.strip() for x in group.split(",") if x.strip()]
    unresolved=sorted(set(cited)-set(entries));uncited=sorted(set(entries)-set(cited))
    if unresolved:errors.append("unresolved citation keys: "+", ".join(unresolved))
    if not cited:warnings.append("no LaTeX citation commands found; use a format-specific parser and document this limitation")
    report={"valid":not errors,"counts":{"entries":len(entries),"citation_occurrences":len(cited)},"unresolved":unresolved,"uncited":uncited,"duplicates":dupes,"errors":errors,"warnings":warnings,"manuscript_dois":sorted(set(DOI.findall(m)))}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps({"valid":not errors,"report":str(a.out),"unresolved":len(unresolved),"duplicates":len(dupes)},ensure_ascii=False));raise SystemExit(0 if not errors else 2)
if __name__=="__main__":main()
