#!/usr/bin/env python3
"""Namen vorschlagen und prüfen. Vorrat und Grundsätze stehen im Namensregister der Lundharde; geändert werden dort nur die Zähler.
Anders als in Firbrook steht der Vorrat im Register selbst und wird von Hand ergänzt; gerechnet werden die Zähler und die Zahlentabelle.

  python3 namen.py pruefen "<Vorname Nachname>"     frei? wie oft vergeben? klingt es wie jemand anderes?
  python3 namen.py vorschlag [w|m] [Alter] [-n 8]   freie Kombinationen aus dem Vorrat, die seltensten Namen zuerst
                                                    mit „koog“ aus dem Vorrat von Frederikskoog
  python3 namen.py zaehler [--schreiben]            Zähler des Registers gegen die Personen der Bände, auf Wunsch neu gesetzt
"""
import collections, difflib, json, os, random, re, sys
from quellen import *

REG = "Namensregister_der_Lundharde"
P = json.load(open(os.path.join(HIER, "personen.json"), encoding="utf-8")) if os.path.exists(os.path.join(HIER, "personen.json")) else []
VOLL = {re.sub(r"^(Prof\. )?Dr\. ", "", p["name"]): p["alter"] for p in P}
# Nachtrag: lebende Figuren, die in den Bänden ohne Alter stehen und deshalb keine Personennotiz haben
for _n in ("Eliana von Ehrenfeld", "Juli Seifert", "Katja Sanders"): VOLL.setdefault(_n, "ohne Alter")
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
            elif re.search(r"Nachname|sen$|ens$|Orts- und|Übernamen|Überregional|Bildungen|Adelsnamen|Ehenamen", kopf): art = "nach"
            elif kopf.endswith(", Vornamen"): art = "v"
            elif not kopf.startswith("Geboren"): art = None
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
        if m: v[re.sub(r" [A-Z]\.$", "", m[1])] += 1; n[m[2]] += 1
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


def vorschlag(art="w", alter=None, zahl=8, koog=False):
    v, n = ist(); R = [x for x in register() if x[3].startswith("Frederikskoog") == koog and not re.search(r"Doppelte|Ehenamen|Adel", x[3])]
    if koog and alter: R = [x for x in R if x[2] == "nach" or ("jüngere" if alter < 50 else "ältere") in x[3]]
    jg = WELTJAHR - alter if alter else None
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


def schreiben():
    """Setzt die Zähler im Register und die Tabelle in Kapitel 7 neu; am Vorrat ändert sich nichts."""
    v, n = ist(); datei = os.path.join(BAND, REG + ".md"); alt = lies(datei); art = None; zeilen = []; R = register()
    for l in alt.split("\n"):
        h = re.match(r"^#{2,3} (.+)", l)
        if h: art = next((a for _, _, a, k in R if k == h[1]), None)
        elif art and " · " in l and not l.startswith(("*", "|", ">")):
            z = n if art == "nach" else v
            namen = [re.sub(r" \*\*\(\d+\)\*\*$", "", x.strip()) for x in l.split(" · ")]
            l = " · ".join(f"{x} **({z[x]})**" if z[x] else x for x in namen)
        zeilen.append(l)
    neu = "\n".join(zeilen)
    for titel, a in (("Vornamen weiblich", "w"), ("Vornamen männlich", "m"), ("Nachnamen", "nach")):
        s = {x[0] for x in R if x[2] == a}; z = n if a == "nach" else v
        neu = re.sub(rf"^\| {titel} \| \d+ \| \d+ \|$", f"| {titel} | {len(s)} | {sum(1 for x in s if z[x])} |", neu, flags=re.M)
    neu = re.sub(r"^\*\*Personen im Kanon:\*\* [\d.]+", f"**Personen im Kanon:** {len(VOLL):,}".replace(",", "."), neu, flags=re.M)
    if neu != alt: open(datei, "w", encoding="utf-8").write(neu)
    im = {(x[0], x[2] == "nach") for x in R}
    fehlt = [x for z, nn in ((v, False), (n, True)) for x in sorted(z) if (x, nn) not in im]
    print("Namensregister:", "Zähler neu gesetzt" if neu != alt else "Zähler stimmen", "· noch nicht im Register: " + (", ".join(fehlt) or "keine"))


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
        vorschlag(next((x for x in r if x in ("w", "m")), "w"), next((int(x) for x in r if x.isdigit()), None), z, "koog" in r)
    elif a == ["zaehler", "--schreiben"]: schreiben()
    elif a[:1] == ["zaehler"]: zaehler()
    else: print(__doc__)
