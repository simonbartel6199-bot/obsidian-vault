#!/usr/bin/env python3
"""Namen vorschlagen und prüfen. Vorrat und Grundsätze stehen im Namensregister der Lundharde; dieses Werkzeug liest nur.
Anders als in Firbrook wird das Register nicht erzeugt: Simon führt es selbst, das Werkzeug zeigt Abweichungen.

  python3 namen.py pruefen "<Vorname Nachname>"     frei? wie oft vergeben? klingt es wie jemand anderes?
  python3 namen.py vorschlag [w|m] [Alter] [-n 8]   freie Kombinationen aus dem Vorrat, die seltensten Namen zuerst
  python3 namen.py zaehler                          Zähler des Registers gegen die Personen der Bände
"""
import collections, difflib, json, os, random, re, sys
from quellen import *

REG = "Namensregister_der_Lundharde"
P = json.load(open(os.path.join(HIER, "personen.json"), encoding="utf-8")) if os.path.exists(os.path.join(HIER, "personen.json")) else []
VOLL = {re.sub(r"^(Prof\. )?Dr\. ", "", p["name"]): p["alter"] for p in P}
TEIL = re.compile(r"^(\S+(?: [A-Z]\.)?) (.+)$")


def register():
    """[(Name, Zahl, Art w/m/nach, Überschrift)]"""
    out = []; art = kopf = None
    for l in lies(os.path.join(BAND, REG + ".md")).split("\n"):
        h = re.match(r"^(#{2,3}) (.+)", l)
        if h:
            kopf = h[2]
            if "weiblich" in kopf: art = "w"
            elif "männlich" in kopf: art = "m"
            elif re.search(r"Nachname|sen$|ens$|Ortsnamen|Übernamen|überregional|Bildungen", kopf): art = "nach"
            elif len(h[1]) == 2: art = None
            continue
        if art and " · " in l and not l.startswith(("*", "|", ">")):
            for x in l.split(" · "):
                m = re.match(r"^([^*(]+?)(?: \*\*\((\d+)\)\*\*)?$", x.strip())
                if m: out.append((m[1].strip(), int(m[2] or 0), art, kopf))
    return out


def ist():
    v, n = collections.Counter(), collections.Counter()
    for name in VOLL:
        m = TEIL.match(name)
        if m: v[m[1]] += 1; n[m[2]] += 1
    return v, n


def pruefen(name):
    v, n = ist(); m = TEIL.match(name)
    if not m: sys.exit("Vor- und Nachname angeben.")
    if name in VOLL: print(f"VERGEBEN: {name} ({VOLL[name]})")
    print(f"Vorname {m[1]}: {v[m[1]]}-mal vergeben · Nachname {m[2]}: {n[m[2]]}-mal vergeben" + (" · Grenze von fünf erreicht" if max(v[m[1]], n[m[2]]) >= 5 else ""))
    nah = [x for x in difflib.get_close_matches(name, VOLL, 5, 0.82) if x != name]
    if nah: print("klingt ähnlich wie: " + ", ".join(nah))
    im = {x[0] for x in register()}
    for t in (m[1], m[2]):
        if t not in im: print(f"{t} steht nicht im Register")


def vorschlag(art="w", alter=None, zahl=8):
    v, n = ist(); R = register(); jg = WELTJAHR - alter if alter else None
    def passt(k):
        z = [int(x) for x in re.findall(r"\b(?:19|20)\d\d\b", k)]
        if not jg or not z: return True
        return jg < z[0] if "vor" in k else jg >= z[0] if "nach" in k else z[0] <= jg <= z[-1]
    vor = sorted({x[0] for x in R if x[2] == art and passt(x[3])}, key=lambda x: (v[x], x)); nach = sorted({x[0] for x in R if x[2] == "nach"}, key=lambda x: (n[x], x))
    r = random.Random(); a, b = vor[:max(20, zahl * 3)], nach[:max(60, zahl * 6)]; out = set()
    while a and b and len(out) < zahl:
        x = f"{r.choice(a)} {r.choice(b)}"
        if x not in VOLL: out.add(x)
    print("\n".join(sorted(out)))


def zaehler():
    v, n = ist(); ab = []
    for name, z, art, kopf in register():
        da = (n if art == "nach" else v)[name]
        if da != z: ab.append((name, z, da, kopf))
    print(f"{len(ab)} Abweichungen (Register / Personen mit Alter in den Bänden). Wer im Kanon ohne Alter steht, fehlt in der zweiten Zahl.")
    for x in ab: print(f"  {x[0]}: {x[1]} / {x[2]} · {x[3]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "pruefen": pruefen(a[1])
    elif a[:1] == ["vorschlag"]:
        z = int(a[a.index("-n") + 1]) if "-n" in a else 8; r = a[1:a.index("-n")] if "-n" in a else a[1:]
        vorschlag(next((x for x in r if x in "wm"), "w"), next((int(x) for x in r if x.isdigit()), None), z)
    elif a[:1] == ["zaehler"]: zaehler()
    else: print(__doc__)
