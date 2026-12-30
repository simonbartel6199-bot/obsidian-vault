#!/usr/bin/env python3
"""Stichwortnotizen der Bauwerke aus dem Gebäudeführer der Lundharde (Kennungen R-, N-, K-).

Name wie im Gebäudeführer, mit dem Ort in Klammern, außer der Ort steht schon im Namen. Kurz ist die Kopfzeile des Eintrags
(Baujahr, Stil, Standort, Adresse), die Stichworte sind die Zwischenüberschriften mit ihrem ersten Satz, wörtlich.
Schreibt bauwerke.json (Nummer → Notizname). Aufruf: python3 bauwerke_notizen.py
"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quellen import *

ZIEL = os.path.join(STICH, "Bauwerke"); GF = "Gebaeudefuehrer_der_Lundharde"
KOPF = re.compile(r"^### ([RNK]-\d+[a-z]?) · (.+?) · \*\*(.+?)\*\*")
ABK = re.compile(r"(?:\b(?:ca|Nr|St|Dr|bzw|Jh|Kap|u|a|z|B|d|h)|\d)\.$")


def erster_satz(t):
    t = t.strip()
    for m in re.finditer(r"[.!?](?=[*“\"]*\s+[A-ZÄÖÜ„*]|[*“\"]*$)", t):
        if m[0] == "." and ABK.search(t[:m.end()]): continue
        t = t[:m.end()]; break
    t = t.replace("**", "").replace("*", "").rstrip(".")
    return t if len(t) <= 260 else t[:t.rfind(" ", 0, 250)] + " …"


def eintraege():
    teil = kap = None; cur = None; out = []
    for z in lies(os.path.join(BAND, GF + ".md")).split("\n"):
        m = KOPF.match(z)
        if m: cur = dict(nr=m[1], name=sauber(m[2]), stufe=m[3], kopf=sauber(z[4:]), teil=teil, kap=kap, zeilen=[]); out.append(cur); continue
        if z.startswith("# Teil "): teil = z[7]
        if z.startswith("## "): kap = sauber(z[3:]).split("·")[-1].strip()
        if re.match(r"^#{1,3} ", z): cur = None
        if cur is not None: cur["zeilen"].append(z)
    return out


def ort_von(e):
    if e["teil"] in ("A", "B"):
        s = "Reetum" if e["teil"] == "A" else "Nesborg"
        v = "Kurpark und Landzunge" if e["kap"] == "Kurpark" else e["kap"]
        return s, (viertel(s, v) if v in STAEDTE[s] else s)
    kopf = next((l for l in e["zeilen"] if l.startswith("*")), "")
    for t in (e["name"], kopf, " ".join(e["zeilen"][:12])):
        da = sorted((t.find(o), o) for o in ORTE if re.search(r"(?<!\w)" + o + r"(?!\w)", t))
        if da: return da[0][1], da[0][1]
    return "Lundharde", "Lundharde"


def main():
    E = eintraege(); T = baende(); os.makedirs(ZIEL, exist_ok=True)
    tab = {}; pers = collections.defaultdict(set)
    for p in json.load(open(os.path.join(HIER, "personen.json"), encoding="utf-8")): pers[p["name"]].add(p["band"])
    for e in E:
        o, g = ort_von(e); e["ort"], e["gebiet"] = o, g
        tab[e["nr"]] = e["name"] if o in e["name"] else f"{e['name']} ({o})"
    tab = {k: eindeutig((f"{v} ({k})" if v in ORTE else v).replace("/", "-")) for k, v in tab.items()}
    dopp = [n for n, c in collections.Counter(tab.values()).items() if c > 1]
    for e in E:
        if tab[e["nr"]] in dopp: tab[e["nr"]] += f" {e['nr']}"
    json.dump(tab, open(os.path.join(HIER, "bauwerke.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for e in E:
        name = tab[e["nr"]]; pfad = os.path.join(ZIEL, name.replace("/", "-") + ".md")
        if os.path.exists(pfad) and "handgepflegt" in lies(pfad).split("---")[1]: continue
        roh = "\n".join(e["zeilen"]); text = roh.replace("**", "")
        kurz = next((l.strip("*").strip() for l in e["zeilen"] if re.match(r"^\*[^*].*\*$", l.strip())), "")
        zeit = re.search(r"Baujahre?: ([^·]+)", kurz); adr = re.search(r"Adresse: ([^·*]+)", kurz); stil = re.search(r"Stil: ([^·]+)", kurz)
        stw = []; label = None
        for l in e["zeilen"]:
            if l.startswith("####"): label = sauber(l.lstrip("# ")); continue
            if not l.strip() or l.startswith(("|", "---", "![", ">")) or l.strip("*").strip() == kurz: continue
            s = erster_satz(re.sub(r"^[-\d.]+ ", "", l))
            if s and (label or not stw): stw.append(f"{label}: {s}" if label else s); label = None
        verb = [e["gebiet"]] + [o for o in ORGANISATIONEN if o == e["name"]]
        verb += [eindeutig(n) for n in sorted(pers) if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", text)]
        verb += [tab[x] for x in dict.fromkeys(re.findall(r"\b([RNK]-\d+)\b", text)) if x in tab and x != e["nr"]]
        rx = re.compile(r"\b" + re.escape(e["nr"]) + r"\b"); fund = [f"- [[{GF}#{e['kopf']}]]"]
        for b, t in T.items():
            if b == GF or b.startswith(("Namensregister", "Ausnahmen")): continue
            h = None; hs = []
            for z in t.split("\n"):
                if re.match(r"^#{2,3} ", z): h = sauber(z.lstrip("# "))
                elif h and rx.search(z) and h not in hs: hs.append(h)
            fund += [f"- [[{b}#{x}]]" for x in hs[:6]]
        J = lambda x: json.dumps(x, ensure_ascii=False)
        fm = ["---", "typ: bauwerk", "dokumentart: abgeleitet", 'welt: "[[Lundharde]]"', "aliases: " + J([e["nr"]] + [a for a in dict.fromkeys([e["name"], re.sub(r"^(?:Der|Die|Das) (?=[A-ZÄÖÜ])", "", e["name"])]) if a != name and eindeutig(a) == a]), f'liegt_in: "[[{e["gebiet"]}]]"',
              f"nummer: {e['nr']}", f'stufe: "{e["stufe"]}"', *([f'zeit: "{zeit[1].strip()}"'] if zeit else []), *([f'stil: "{stil[1].strip()}"'] if stil else []),
              *([f'adresse: "{adr[1].strip()}"'] if adr else []), "quelle: " + J([GF]), "tags: [lundharde, stichwort, bauwerk, entwurf]", "---"]
        z = [f"# {name}", "", "*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*", "", "## Kurz",
             kurz or e["name"], "", "## Stichworte"] + ["- " + s for s in stw[:14]]
        z += ["", "## Verbunden mit", "- " + " · ".join(f"[[{v}]]" for v in dict.fromkeys(verb) if v != name), "", "## Fundstellen"] + fund
        with open(pfad, "w", encoding="utf-8") as f: f.write("\n".join(fm + z) + "\n")
    print(len(E), "Bauwerke")


if __name__ == "__main__": main()
