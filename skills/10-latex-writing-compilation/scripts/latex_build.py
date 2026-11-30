#!/usr/bin/env python3
"""Copy, compile, and audit a LaTeX project without modifying the source."""
from __future__ import annotations
import argparse,json,re,shutil,subprocess,sys
from pathlib import Path

def find_main(root):
    candidates=[]
    for p in root.rglob("*.tex"):
        t=p.read_text(encoding="utf-8",errors="replace")
        if "\\documentclass" in t and "\\begin{document}" in t:candidates.append(p)
    if len(candidates)!=1:raise RuntimeError(f"expected one main TeX file; found {len(candidates)}: {[str(x) for x in candidates]}")
    return candidates[0]
def run(cmd,cwd,log):
    p=subprocess.run(cmd,cwd=cwd,text=True,encoding="utf-8",errors="replace",capture_output=True);log.write_text(p.stdout+"\n--- STDERR ---\n"+p.stderr,encoding="utf-8");return p.returncode
def main():
    pa=argparse.ArgumentParser();pa.add_argument("--project",type=Path,required=True);pa.add_argument("--work",type=Path,default=Path("/app/work/latex_project"));pa.add_argument("--output",type=Path,default=Path("/app/output"));pa.add_argument("--main");pa.add_argument("--engine",choices=["auto","latexmk","xelatex","lualatex","pdflatex","tectonic"],default="auto");a=pa.parse_args()
    src=a.project.resolve();work=a.work.resolve();errors=[];warnings=[];commands=[]
    if work==src or src in work.parents or work in src.parents: raise RuntimeError("work and source project directories must be distinct and non-nested")
    work.mkdir(parents=True,exist_ok=True);shutil.copytree(src,work,dirs_exist_ok=True)
    main=(work/a.main).resolve() if a.main else find_main(work);available={x:shutil.which(x) for x in ["latexmk","xelatex","lualatex","pdflatex","tectonic","bibtex","biber"]}
    engine=a.engine
    if engine=="auto":engine=next((x for x in ["latexmk","tectonic","xelatex","lualatex","pdflatex"] if available[x]),None)
    exit_code=None
    if not engine or not available.get(engine):errors.append("no requested LaTeX engine is available")
    else:
        rel=main.name;cwd=main.parent
        if engine=="latexmk": cmd=[available[engine],"-interaction=nonstopmode","-halt-on-error","-file-line-error","-pdf",rel];passes=1
        elif engine=="tectonic": cmd=[available[engine],"--keep-logs","--keep-intermediates",rel];passes=1
        else: cmd=[available[engine],"-interaction=nonstopmode","-halt-on-error","-file-line-error",rel];passes=3
        exit_code=run(cmd,cwd,work/"build-pass-1.log");commands.append({"command":cmd,"pass":1,"exit_code":exit_code})
        if exit_code==0 and engine not in {"latexmk","tectonic"}:
            bibliography=None
            if main.with_suffix(".bcf").exists() and available["biber"]: bibliography=[available["biber"],main.stem]
            elif main.with_suffix(".aux").exists() and "\\bibdata" in main.with_suffix(".aux").read_text(encoding="utf-8",errors="replace") and available["bibtex"]: bibliography=[available["bibtex"],main.stem]
            if bibliography:
                bib_exit=run(bibliography,cwd,work/"build-bibliography.log");commands.append({"command":bibliography,"stage":"bibliography","exit_code":bib_exit})
                if bib_exit!=0: exit_code=bib_exit
            for i in range(2,passes+1):
                if exit_code!=0: break
                exit_code=run(cmd,cwd,work/f"build-pass-{i}.log");commands.append({"command":cmd,"pass":i,"exit_code":exit_code})
    log_text="\n".join(p.read_text(encoding="utf-8",errors="replace") for p in work.glob("build-pass-*.log"))
    patterns={"undefined_references":r"undefined references?|Reference .* undefined","undefined_citations":r"Citation .* undefined|undefined citations?","overfull_boxes":r"Overfull \\[hv]box","missing_glyphs":r"Missing character","duplicate_labels":r"multiply defined"}
    issues={k:len(re.findall(v,log_text,re.I)) for k,v in patterns.items()}
    if exit_code not in (None,0):errors.append(f"compiler exited with {exit_code}")
    for k,n in issues.items():
        if n:warnings.append(f"{k}: {n}")
    pdf=main.with_suffix(".pdf")
    a.output.mkdir(parents=True,exist_ok=True)
    if pdf.exists():shutil.copy2(pdf,a.output/"preview.pdf")
    else:errors.append("no compiled PDF produced")
    project_out=a.output/"project"
    if project_out.resolve()!=work: shutil.copytree(work,project_out,dirs_exist_ok=True)
    report={"valid":not errors,"source":str(src),"work":str(work),"main":str(main),"engine":engine,"available_tools":available,"commands":commands,"issues":issues,"errors":errors,"warnings":warnings,"preview":str(a.output/"preview.pdf") if pdf.exists() else None,"editable_project":str(project_out)}
    (a.output/"build_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps({"valid":not errors,"report":str(a.output/"build_report.json")},ensure_ascii=False));raise SystemExit(0 if not errors else 2)
if __name__=="__main__":main()
