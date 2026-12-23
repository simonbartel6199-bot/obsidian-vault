#!/usr/bin/env python3
"""Straßenregister Firbrook – Abfrage (Arbeitswerkzeug für Claude, kein Kanon).

  python3 strassenregister.py adresse X Y        welche Straße und Hausnummern liegen an einem Punkt der Karte
  python3 strassenregister.py nummer NAME N      wo steht Hausnummer N an der Straße NAME
  python3 strassenregister.py strasse NAME       Nummernbereich, Seiten und Verlauf einer Straße
  python3 strassenregister.py suche TEIL         Straßennamen, die TEIL enthalten

Die Zuordnung der Nummern zu Straßen ist aus der Karte abgeleitet (Nummernketten n, n+2 je Seite,
benannt nach den Straßenverläufen des Kartenskripts). Sie ist ein Hinweis, kein Beweis: maßgeblich ist
die Lage auf der Karte. Darum nennt jede Abfrage auch die Nummern, die nur geometrisch passen.
"""
import json, math, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
# Aus der Weltdatenbank (Tabellen hausnummer, strassenverlauf, beschriftung; Simon, 23.12.2026: Punkt 3);
# die Datenbank lädt sie aus Strassenregister.json und baut sich neu, wenn die Datei neuer ist
sys.path.insert(0, HIER); import weltdb
_db = weltdb.verbindung()
_z = lambda v: int(v) if isinstance(v, float) and v.is_integer() else v
HN = [[_z(x), _z(y), n, s] for x, y, n, s in _db.execute("select x, y, nummer, strasse from hausnummer")]
ST = {}
for n, q, t, pk in _db.execute("select strasse, quelle, teil, punkte from strassenverlauf order by strasse, teil"):
    ST.setdefault(n, {"quelle": q, "verlauf": []})["verlauf"].append(json.loads(pk))
D = {"beschriftungen": [list(r) for r in _db.execute("select x, y, text from beschriftung")]}


def segd(px, py, poly):
    best = 1e18
    for (ax, ay), (bx, by) in zip(poly[:-1], poly[1:]):
        dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
        t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
        best = min(best, math.hypot(ax + dx * t - px, ay + dy * t - py))
    return best


def dist_strasse(px, py, name):
    return min(segd(px, py, p) for p in ST[name]["verlauf"])


def nz(n):
    m = re.match(r"\d+", n); return int(m.group()) if m else 0


def adresse(x, y, r=60):
    print(f"Punkt {x:.0f}, {y:.0f}")
    nahe = sorted((dist_strasse(x, y, n), n) for n in ST
                  if any(abs(px - x) < 800 and abs(py - y) < 800 for p in ST[n]["verlauf"] for px, py in p))
    nahe = [(d, n) for d, n in nahe if d <= r][:5]
    if not nahe:
        print("  keine benannte Straße im Umkreis von", r, "m")
    for d, n in nahe:
        nums = sorted(((math.hypot(hx - x, hy - y), num, hx, hy) for hx, hy, num, hn in HN if hn == n
                       and abs(hx - x) < 150 and abs(hy - y) < 150))[:6]
        print(f"  {n} ({ST[n]['quelle']}): {d:.0f} m  ·  nächste Nummern: " +
              ", ".join(f"{num} ({dd:.0f} m)" for dd, num, hx, hy in nums))
    ohne = sorted((math.hypot(hx - x, hy - y), num) for hx, hy, num, hn in HN if hn is None
                  and abs(hx - x) < 60 and abs(hy - y) < 60)[:6]
    if ohne:
        print("  Nummern ohne Straßenzuordnung in der Nähe:", ", ".join(f"{n} ({d:.0f} m)" for d, n in ohne))
    lab = sorted((math.hypot(lx - x, ly - y), s) for lx, ly, s in D["beschriftungen"])[:3]
    print("  nächste Beschriftungen:", ", ".join(f"{s} ({d:.0f} m)" for d, s in lab))


def nummer(name, n, r=60):
    if name not in ST:
        print("Straße nicht im Register:", name); suche(name.split("straße")[0][:5]); return
    reg = [(hx, hy) for hx, hy, num, hn in HN if hn == name and num == n]
    geo = sorted((dist_strasse(hx, hy, name), hx, hy, hn) for hx, hy, num, hn in HN if num == n)
    geo = [g for g in geo if g[0] <= r][:8]
    print(f"{name} {n}")
    for hx, hy in reg:
        print(f"  im Register: {hx}, {hy}")
    for d, hx, hy, hn in geo:
        if (hx, hy) in reg: continue
        eig = f", dorthin {dist_strasse(hx, hy, hn):.0f} m" if hn in ST else ""
        print(f"  geometrisch passend: {hx}, {hy}  ({d:.0f} m von der Straße; Kette zugeordnet: {hn or 'keiner'}{eig})")
    if not reg and not geo:
        print("  auf der Karte steht an dieser Straße keine Nummer", n)


def strasse(name):
    if name not in ST:
        print("Straße nicht im Register:", name); return
    nums = sorted({num for hx, hy, num, hn in HN if hn == name}, key=nz)
    ung = [n for n in nums if nz(n) % 2]; ger = [n for n in nums if nz(n) % 2 == 0]
    L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for p in ST[name]["verlauf"] for a, b in zip(p[:-1], p[1:]))
    print(f"{name} ({ST[name]['quelle']}), Verlauf ca. {L:.0f} m in {len(ST[name]['verlauf'])} Teilen")
    if ung: print(f"  ungerade: {ung[0]}–{ung[-1]} ({len(ung)} Nummern)")
    if ger: print(f"  gerade:   {ger[0]}–{ger[-1]} ({len(ger)} Nummern)")
    for p in ST[name]["verlauf"][:6]:
        print(f"  Teil von {p[0]} bis {p[-1]}")


def suche(teil):
    t = teil.lower()
    print(", ".join(n for n in ST if t in n.lower()) or "nichts gefunden")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    if a[0] == "adresse": adresse(float(a[1]), float(a[2]))
    elif a[0] == "nummer": nummer(" ".join(a[1:-1]), a[-1])
    elif a[0] == "strasse": strasse(" ".join(a[1:]))
    elif a[0] == "suche": suche(" ".join(a[1:]))
    else: print(__doc__)
