"""Schreibt aus personen.json je Person eine Stichwortnotiz (Lundharde; Aufbau wie in Firbrook).
Aufruf im Ordner Werkzeuge: python3 personen_notizen.py
Notizen mit dem Tag `handgepflegt` bleiben, wie sie sind."""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quellen import *
from personen_ids import Register

P = json.load(open(os.path.join(HIER, "personen.json"), encoding="utf-8"))
OUT = os.path.join(STICH, "Personen", "Heute"); os.makedirs(OUT, exist_ok=True)
TXT = {b: t.split("\n") for b, t in baende().items()}
REG = Register(); RANG = {"prosa": 0, "tabelle": 1, "text": 2, "zelle": 3}


def saetze(t):
    links = []
    t = re.sub(r"\[\[[^\]]*\]\]", lambda m: (links.append(m[0]) or f"\x00{len(links) - 1}\x00"), t.strip())
    t = re.split(r"(?<=[a-zäöüß\d][.!?])\s+(?=[A-ZÄÖÜ„*])", t) if " · " not in t else t.split(" · ")
    return [re.sub(r"\x00(\d+)\x00", lambda m: links[int(m[1])], x.strip().rstrip(".")) for x in t if x.strip(" -—·")]


def gebiet(p):
    """Wohnviertel oder Ort: Buch der Menschen und Dorfbuch („Menschen“) sagen, wo jemand zu Hause ist."""
    kap = [sauber(h) for h in p["kopf"]]
    if p["band"] in MENSCHEN and len(kap) > 1:
        v = "Kurpark und Landzunge" if kap[1].startswith("Kurpark") else kap[1]
        return viertel(MENSCHEN[p["band"]], v) if v in STAEDTE[MENSCHEN[p["band"]]] else MENSCHEN[p["band"]]
    if p["band"] in DOERFER.values() and any("Mensch" in h for h in kap): return next(o for o, b in DOERFER.items() if b == p["band"])
    return None


verb = collections.defaultdict(set)   # „Leise Verbindungen“: wer dort im selben Satz steht
for band in MENSCHEN:
    sekt = {}; kap = None; leise = False; namen = collections.defaultdict(set)
    for p in P:
        if p["band"] == band and len(p["kopf"]) > 1: namen[p["kopf"][1]].add(p["name"])
    for l in TXT[band]:
        if l.startswith("## "): kap = l[3:].strip(); leise = False
        elif l.startswith("###"): leise = "Leise Verbindungen" in l
        elif leise and l.strip():
            nach = collections.defaultdict(list)
            for n in namen[kap]: nach[n.split()[-1]].append(n)
            for s in re.split(r"(?<=[.!?])\s+", l):
                da = {ns[0] for w, ns in nach.items() if len(ns) == 1 and re.search(r"\b" + re.escape(w) + r"\b", s)}
                for a in da: verb[a] |= da - {a}

by = collections.OrderedDict()
for p in P: by.setdefault(p["name"], []).append(p)
n = 0
for name, ps in by.items():
    ps = sorted(ps, key=lambda p: RANG[p["art"]])
    alter = sorted({p["alter"] for p in ps})
    ort = list(dict.fromkeys(g for p in ps for g in [gebiet(p)] if g))
    org = list(dict.fromkeys(o for p in ps if p["art"] in ("prosa", "tabelle", "text") for o in organisation_von(p["band"], p["kopf"])
                             if p["band"] not in ("Kreisbuch_der_Lundharde",) or p["art"] == "prosa"))
    rollen = list(dict.fromkeys(p["rolle"] for p in ps if p["rolle"] and p["art"] in ("prosa", "tabelle", "text")))[:4] or [p["rolle"] for p in ps if p["rolle"]][:1]
    alias = [re.sub(r"^(Prof\. )?Dr\. ", "", name)] if "Dr. " in name else []
    ziel = os.path.join(OUT, eindeutig(name) + ".md")
    pid = REG.id_fuer(name, ziel, geburtsjahr=WELTJAHR - alter[0] if len(alter) == 1 else None, rolle="; ".join(rollen))
    if os.path.exists(ziel) and "handgepflegt" in lies(ziel).split("---")[1]: continue
    J = lambda x: json.dumps(x, ensure_ascii=False)
    fm = ["---", "typ: person", "dokumentart: abgeleitet", f"id: {pid}", 'welt: "[[Lundharde]]"', "aliases: " + J(alias + [pid]),
          f"alter: {alter[0] if len(alter) == 1 else J(alter)}", "viertel: " + J([f"[[{o}]]" for o in ort]),
          "organisation: " + J([f"[[{o}]]" for o in org]), "quelle: " + J(list(dict.fromkeys(p["band"] for p in ps))),
          "tags: [lundharde, stichwort, person, entwurf]", "---"]
    z = [f"# {name}", "", "*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*", ""]
    if len(alter) > 1:
        z += ["> [!warning] Verschiedenes Alter *(offen)*", "> In den Bänden stehen verschiedene Alter: " + ", ".join(f"{p['alter']} im {p['band']}" for p in ps) + ".", ""]
    z += ["## Kurz", " · ".join([f"{'/'.join(map(str, alter))} Jahre"] + rollen + ort + org), "", "## Stichworte"]
    schon = set()
    for p in ps:
        for s in saetze(p["text"]):
            k = re.sub(r"\W", "", s)
            if len(k) > 3 and k not in schon and (p["art"] != "zelle" or len(s.split()) > 3): schon.add(k); z.append("- " + s)
    v = [x for x in ort + org + [eindeutig(y) for y in sorted(verb[name])] if x != name]
    z += ["", "## Verbunden mit", "- " + " · ".join(f"[[{x}]]" for x in v) if v else "- ", "", "## Fundstellen"]
    z += list(dict.fromkeys(f"- [[{p['band']}#{sauber(p['abschnitt'])}]]" if p["abschnitt"] else f"- [[{p['band']}]]" for p in ps))
    with open(ziel, "w", encoding="utf-8") as f: f.write("\n".join(fm + z) + "\n")
    n += 1
REG.speichern()
print(n, "Notizen")
