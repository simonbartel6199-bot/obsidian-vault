#!/usr/bin/env python3
"""Independent, read-only Firbrook mechanical audit; Python standard library."""
import argparse, ast, collections, datetime as dt, hashlib, json, re, subprocess, sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path("10 Welten/Firbrook")
OUT = ROOT / "Werkzeuge/ChatGPT"
NAMES = ["Simon_Bartel","Esme_Bartel","Justine_Charbonneau","Maelle_Thibodeau","Tristan_Gallant","Rhiannon_MacPherson","Cilian_MacPherson"]
EXCLUDED = re.compile(r"natur.und.klima|geologie|kartografie|stadtplan|lageplan|strassenregister|haltestellenregister|ortsnamensregister|hoehen|höhen|fauna|flora", re.I)
def git(*args):
    return subprocess.check_output(["git", *args], text=True, encoding="utf-8").strip()
def scope(p):
    rel=p.relative_to(ROOT)
    if EXCLUDED.search(str(rel)) or rel.parts[0] in ("Plaene","Pläne","Stichworte"):
        return False
    if rel.parts[0] in ("Bände","Erzählgrundlagen"):
        return p.suffix.lower()==".md" and not re.search("Vorbild",p.name,re.I)
    return str(rel) in ("Werkzeuge/personen_ids.json","Werkzeuge/personen.json","Werkzeuge/geschichte_notizen.py","Werkzeuge/ChatGPT/persoenliche_terminkalender.py")
def digest(t): return hashlib.sha256(t.encode()).hexdigest()
def number(s): return int(s.replace(".","").replace(" ",""))
def age(b,y): return y-b
def weekends(y,m,d): return dt.date(y,m,d).weekday()==5
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--selftest",action="store_true")
    parser.add_argument("--output",type=Path,default=OUT/"Technische_Pruefung")
    args=parser.parse_args()
    if args.selftest:
        assert age(1999,2026)==27
        assert weekends(2027,7,3)
        assert not weekends(2027,7,4)
        assert number("1.760")==1760
        assert not scope(ROOT/"Plaene/Stadtplan.svg")
        assert not scope(ROOT/"Bände/Natur-und-Klimaband.md")
        assert scope(ROOT/"Bände/Vollprofil_Simon_Bartel.md")
        print("7 selftests passed"); return
    if not ROOT.is_dir(): raise SystemExit("Firbrook directory missing")
    commit=git("rev-parse","HEAD")
    if git("status","--porcelain","--untracked-files=no"): raise SystemExit("Tracked working tree must be clean")
    files=[Path(p) for p in git("ls-files",str(ROOT)).splitlines()]
    # Git quotes non-ASCII paths by default; use null-delimited listing instead.
    files=[Path(p) for p in subprocess.check_output(["git","ls-files","-z",str(ROOT)]).decode().split("\0") if p]
    selected=[p for p in files if scope(p)]
    index=collections.defaultdict(list)
    for p in files:
        if p.suffix==".md": index[p.stem].append(str(p))
    texts={}; errors=[]; ledger=[]; findings=[]
    def finding(rule,p,line,evidence,status="candidate"):
        # Stable across line shifts, not across semantic changes.
        key=digest(rule+"\0"+str(p)+"\0"+evidence)[:16]
        findings.append(dict(id="FB-MECH-"+key,rule=rule,path=str(p),line=line,evidence=evidence,status=status))
    def record(rule,p,state,count=0,reason=None):
        ledger.append(dict(rule=rule,path=str(p),status=state,checks=count,reason=reason))
    for p in selected:
        try: texts[p]=p.read_text(encoding="utf-8")
        except Exception as e: errors.append(dict(path=str(p),error=str(e))); record("read",p,"failed",reason=str(e)); continue
        record("read",p,"passed",1)
    def get(rel): return texts.get(ROOT/rel)
    required=["Bände/Rahmenfestlegung.md","Bände/Ausnahmenregister.md","Werkzeuge/personen_ids.json","Erzählgrundlagen/Persoenliche_Terminkalender.md"]+["Bände/Vollprofil_"+n+".md" for n in NAMES]
    for rel in required:
        if get(rel) is None: errors.append(dict(path=rel,error="required input missing"))
    frame=get(required[0]) or ""
    m=re.search(r"Weltjahr\s+(\d{4})",frame); year=int(m.group(1)) if m else None
    if year is None: errors.append(dict(path=required[0],error="world year not parsed"))
    for p,t in texts.items():
        if p.suffix==".json":
            try: json.loads(t); record("json",p,"passed",1)
            except ValueError as e: record("json",p,"failed",reason=str(e)); errors.append(dict(path=str(p),error=str(e)))
        if p.suffix==".py":
            try: ast.parse(t); record("python_syntax",p,"passed",1)
            except SyntaxError as e: record("python_syntax",p,"failed",reason=str(e)); errors.append(dict(path=str(p),error=str(e)))
        if p.suffix==".md":
            n=0
            for i,line in enumerate(t.splitlines(),1):
                for match in re.finditer(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]",line):
                    target=match.group(1).strip()
                    if EXCLUDED.search(target) or "/" in target: continue
                    n+=1
                    if target not in index: finding("wikilink_target",p,i,target)
            record("wikilink_target",p,"passed",n,"Basename only; aliases and external-world links may yield candidates; anchors not checked.")
        if p.name.startswith("Vollprofil_") and p.stem.removeprefix("Vollprofil_") in NAMES:
            row=next(((i,l) for i,l in enumerate(t.splitlines(),1) if "Geburtsdatum" in l),None)
            match=re.search(r"(\d{4})\s*(?:[·(]\s*)(\d{1,2})",row[1]) if row else None
            if match and year:
                b,a=map(int,match.groups())
                if age(b,year)!=a: finding("world_year_age",p,row[0],row[1])
                record("world_year_age",p,"passed",1)
            else:
                record("world_year_age",p,"failed",reason="birth year/age format not parsed"); errors.append(dict(path=str(p),error="birth year/age not parsed"))
    ids=get("Werkzeuge/personen_ids.json")
    if ids:
        p=ROOT/"Werkzeuge/personen_ids.json"
        try:
            rows=json.loads(ids)["personen"]
            keys=[x["id"] for x in rows]
            for k,n in collections.Counter(keys).items():
                if n>1: finding("duplicate_person_id",p,None,f"{k}: {n} entries","confirmed")
            record("person_id_uniqueness",p,"passed",len(keys))
        except (ValueError,TypeError,KeyError) as e:
            errors.append(dict(path=str(p),error=str(e))); record("person_id_uniqueness",p,"failed",reason=str(e))
    cal=get("Erzählgrundlagen/Persoenliche_Terminkalender.md")
    if cal:
        p=ROOT/"Erzählgrundlagen/Persoenliche_Terminkalender.md"; count=0
        for i,l in enumerate(cal.splitlines(),1):
            for m in re.finditer(r"Sa/So\s+(\d{2})\./(\d{2})\.(\d{2})\.(\d{4})",l):
                d,e,month,y=map(int,m.groups()); count+=1
                try:
                    a,b=dt.date(y,month,d),dt.date(y,month,e)
                    if a.weekday()!=5 or b-a!=dt.timedelta(days=1): finding("calendar_weekend",p,i,m.group())
                except ValueError: finding("calendar_weekend",p,i,m.group())
        record("calendar_weekend",p,"passed",count,"Only explicit same-month dates with year; no overlap checks.")
    for p,t in texts.items():
        if p.name.startswith("Fuhrparkdokument_"):
            count=0
            for i,l in enumerate(t.splitlines(),1):
                m=re.search(r"([\d.]+)\s*kg leer,\s*Nutzlast\s*([\d.]+)\s*kg,\s*zulässige Gesamtmasse\s*([\d.]+)\s*kg",l)
                if m:
                    count+=1; a,b,c=map(number,m.groups())
                    if a+b!=c: finding("mass_balance",p,i,f"{a}+{b}={a+b}; stated {c}; difference {c-a-b} kg")
            record("mass_balance",p,"passed",count,"Candidate only: technical payload may be limited independently.")
    # Git-based change inventory, not semantic review; never advance the human audit cursor.
    previous=args.output/"latest.json"
    baseline=None
    if previous.exists():
        try: baseline=json.loads(previous.read_text(encoding="utf-8"))["source_commit"]
        except (ValueError,KeyError): pass
    changes=[]
    if baseline:
        try: changes=git("diff","--name-status",baseline,commit,"--",str(ROOT)).splitlines()
        except subprocess.CalledProcessError: errors.append(dict(path="git",error="baseline comparison failed"))
    result=dict(schema=1,source_commit=commit,previous_technical_commit=baseline,created_at=dt.datetime.now(dt.timezone.utc).isoformat(),
        status="partial" if errors else "implemented_rules_completed",
        inventory=dict(tracked=len(files),selected=len(selected),read=len(texts),excluded=len(files)-len(selected)),
        input_hashes={str(p):digest(t) for p,t in texts.items()},changes=changes,coverage=ledger,errors=errors,findings=findings,
        limitations=["No semantic full audit; no geography, maps, ecology or overlap checking.",
        "Mixed documents read for narrowly defined rules only. No individual review of secondary characters.",
        "No relationship graph, anchor validation, institution semantics or exhaustive arithmetic yet.",
        "Exception register input recorded; candidates require human/AI exception review.",
        "Claude results not used as input; independent comparison occurs in ChatGPT."])
    args.output.mkdir(parents=True,exist_ok=True)
    data=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    stamp=dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (args.output/f"{stamp}-{commit[:12]}.json").write_text(data,encoding="utf-8")
    previous.write_text(data,encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("source_commit","status","inventory","errors")},ensure_ascii=False))
    if errors: sys.exit(2)
if __name__=="__main__": main()
