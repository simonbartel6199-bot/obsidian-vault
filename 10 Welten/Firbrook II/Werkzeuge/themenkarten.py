#!/usr/bin/env python3
"""Themenkarten in der Weltdatenbank (Simon, 23.12.2026: Punkt 4, Teil 1).

Liest die Flächen der Gesteins-, Lawinen- und Schutzgebietskarte (`../Plaene/*.svg`, 1 Einheit = 1 m, Blatt wie der
Stadtplan) und ordnet jede Fläche über ihre Farbe der Klasse aus der Legende zu. `weltdb.py` lädt sie in die Tabelle
`zone` (Karte, Klasse, Ring, Punkte, Rahmen); gefragt wird mit `weltdb.py zonen "<Ding>"` oder `zonen X Y`.

Nur lesen, nichts schreiben. Die Karten bleiben maßgeblich; neu gezeichnet werden sie mit `Plaene/Stadtplan_Skript.py`.

  python3 themenkarten.py               Klassen und Ringe je Karte
  python3 themenkarten.py X Y           Klassen an einem Punkt (ohne Datenbank)
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
PLAENE = os.path.join(HIER, "..", "Plaene")
KARTEN = {"Gestein": "Gesteinskarte.svg", "Lawinen": "Lawinenkarte.svg", "Schutz": "Schutzgebietskarte.svg"}


def dateien():
    return [os.path.join(PLAENE, f) for f in KARTEN.values()]


def _legende(s):
    """Farbe → Klasse aus der Legende: auf jedes Legendenfeld (rect) folgt sein Text."""
    i = s.find('fill-opacity="0.92"')
    if i < 0: return {}
    els = re.findall(r'<(rect|text)\b([^>]*)>([^<]*)', s[max(0, i - 300):])
    leg, farbe, erst = {}, None, True
    for t, a, txt in els:
        if t == "rect":
            m = re.search(r'fill="([^"]+)"', a); farbe = m[1].lower() if m else None
        elif farbe:
            if erst: erst = False          # erstes Feld ist der Hintergrund der Legende, sein Text der Kartentitel
            else: leg.setdefault(farbe, txt.strip())
            farbe = None
    return leg


def lesen():
    """[(karte, klasse, farbe, ring, punkte)] – jede Teilfläche (M … Z) als Ring; Löcher über fill-rule evenodd."""
    out = []
    for karte, f in KARTEN.items():
        p = os.path.join(PLAENE, f)
        if not os.path.exists(p): continue
        s = open(p, encoding="utf-8").read()
        leg = _legende(s)
        for m in re.finditer(r'<path\b([^>]*)>', s):
            a = m[1]
            fm = re.search(r'fill="(#[0-9a-fA-F]{6})"', a); dm = re.search(r' d="([^"]+)"', a)
            if not fm or not dm or fm[1].lower() not in leg or "Z" not in dm[1]: continue
            for k, teil in enumerate(re.split(r"(?=M)", dm[1])):
                pts = [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+)[ ,](-?[\d.]+)", teil)]
                if len(pts) >= 3: out.append((karte, leg[fm[1].lower()], fm[1].lower(), k, pts))
    return out


def innen(x, y, ringe):
    """Gerade-ungerade-Regel über alle Ringe einer Klasse (Löcher zählen mit)."""
    drin = False
    for pts in ringe:
        n = len(pts); j = n - 1
        for i in range(n):
            xi, yi = pts[i]; xj, yj = pts[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi: drin = not drin
            j = i
    return drin


def klassen_an(x, y, zeilen):
    """zeilen: [(karte, klasse, punkte, xmin, ymin, xmax, ymax)] → [(karte, klasse)]"""
    je = {}
    for karte, klasse, pts, x0, y0, x1, y1 in zeilen:
        if x0 <= x <= x1 and y0 <= y <= y1: je.setdefault((karte, klasse), []).append(pts)
    return sorted(k for k, ringe in je.items() if innen(x, y, ringe))


if __name__ == "__main__":
    z = lesen()
    if len(sys.argv) == 3:
        zz = [(k, kl, p, min(a for a, b in p), min(b for a, b in p), max(a for a, b in p), max(b for a, b in p)) for k, kl, _, _, p in z]
        print(klassen_an(float(sys.argv[1]), float(sys.argv[2]), zz) or "keine Fläche")
    else:
        from collections import Counter
        for (k, kl), n in sorted(Counter((k, kl) for k, kl, *_ in z).items()): print(f"{k:8} {kl}: {n} Ringe")
