#!/usr/bin/env python3
"""Grundrisse Turoldgasse 9, Gassen, Neelville: Erdgeschoss, Obergeschoss, Dachboden und Stadel; unmöbliert und möbliert.

Maßstab 1 : 50, 1 m = 30 px. Achsen wie im Lageplan: Nullpunkt = Hausmitte, x nach Nordosten entlang der Turoldgasse,
y nach Südosten zur Gasse. Der Garten (Nordwesten) ist oben, die Gasse liegt unten, Norden zeigt nach rechts oben (53 Grad).
Alle Geschosse haben denselben Nullpunkt; Treppen und Schornstein liegen übereinander, beide Läufe in derselben Richtung.
Die Möbel stehen wie in Kapitel 4 des Hausbuchs beschrieben; der Baum in der Stube steht nur im Advent.

Aufruf:
  python3 Turoldgasse_9_Grundrisse.py             beide Blätter (SVG neben dem Skript)
  python3 Turoldgasse_9_Grundrisse.py --liste     alle Räume mit Grund- und Wohnfläche
  python3 Turoldgasse_9_Grundrisse.py --pruefen   Möbel im Raum, Überschneidungen, Türaufschläge, Dachschräge, Fenster, freie Wege

Kein Zufall. Nur Python 3, keine weiteren Pakete."""
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", wand="#5c5442", raum="#fbf9f4", neben="#e4ded0",
         weg="#cbbfa2", rot="#8a1216", glas="#9fc3d9", ziegel="#c07a52", gruen="#5f8a4a", gruen2="#8fa87a", wasser="#2f6b9e")
AW, IW = 0.5, 0.1                      # Außenmauer im Erdgeschoss, Innenwand
HW = 0.2                               # Blockbau im Obergeschoss und Dach
FIRST, NEIGUNG = 3.4, math.tan(math.radians(27))    # Dachboden: lichte Höhe unter dem First, Dach 27 Grad, First entlang y
ZWEI = (FIRST - 2) / NEIGUNG           # Abstand vom First, in dem 2 m lichte Höhe erreicht sind
KAMIN = (0.8, -1.2, 0.55, 0.55)        # Schornstein, durch alle Geschosse
TREPPE = (-0.2, -1.4, 0.9, 4.0)        # gerade Läufe, 17 Steigungen zu 18,5 cm, Auftritt 25 cm; Antritt vorn, Austritt hinten
STADEL = (-1.1, -22.7, 6.4, 4.2)       # außen wie im Lageplan, Holzwand 0,2 m
SHELBY = (-0.4, -21.5, 4.74, 1.8)      # wie im Lageplan
EG, OG, DB, ST = "Erdgeschoss", "Obergeschoss", "Dachboden", "Stadel"

# Räume: Geschoss, Name, Rechtecke (x, y, b, h), Nebenfläche?, Abzug der Grundfläche (Schornstein, Treppenloch) in m²
RAEUME = [
    (EG, "Flur", [(-2.0, -1.5, 1.8, 5.4), (-0.2, 2.6, 0.9, 1.3)], False, 0),
    (EG, "Stube", [(0.8, -0.8, 3.85, 4.7)], False, 0.08),
    (EG, "Küche", [(-4.65, -3.9, 9.3, 2.3), (0.8, -1.6, 3.85, 0.7)], False, 0.17),
    (EG, "Gäste-WC", [(-4.65, -1.5, 2.55, 1.1)], False, 0),
    (EG, "Kammer", [(-4.65, -0.3, 2.55, 1.5)], False, 0),
    (EG, "Vorrat", [(-4.65, 1.3, 2.55, 2.6)], True, 0),
    (OG, "Flur oben", [(-1.3, -2.6, 1.1, 6.8), (-0.2, -2.6, 0.9, 1.2), (-0.2, 2.6, 0.9, 1.6)], False, 0),
    (OG, "Schlafzimmer", [(0.8, -4.2, 4.15, 4.6), (-1.3, -4.2, 2.1, 1.5)], False, 0.30),
    (OG, "Bad", [(-4.95, -4.2, 3.55, 3.7)], False, 0),
    (OG, "Ankleidezimmer", [(0.8, 0.5, 4.15, 3.7)], False, 0),
    (OG, "Trainingszimmer", [(-4.95, -0.4, 3.55, 4.6)], False, 0),
    (DB, "Dachboden", [(-4.95, -4.2, 9.9, 8.4)], True, 3.90),
    (ST, "Stadel", [(-0.9, -22.5, 6.0, 3.8)], True, 0),
]
# Fenster: Geschoss, Rechteck in der Wand, Text, Brüstung
FENSTER = [
    (EG, (-1.65, 3.9, 0.8, AW), "Flurfenster links der Haustür, Südosten", 0.9),
    (EG, (1.3, 3.9, 0.9, AW), "Gassenfenster der Stube, Südosten", 0.9),
    (EG, (3.3, 3.9, 0.9, AW), "Gassenfenster der Stube, Südosten", 0.9),
    (EG, (4.65, 2.4, AW, 0.9), "Seitenfenster der Stube, Nordosten", 0.9),
    (EG, (4.65, -3.85, AW, 0.8), "Seitenfenster der Küche neben der Holzlege, Nordosten", 0.95),
    (EG, (2.1, -4.4, 1.2, AW), "Küchenfenster über der Spüle, Nordwesten", 0.95),
    (EG, (-3.8, -4.4, 1.0, AW), "Fenster am Esstisch, Nordwesten", 0.9),
    (EG, (-5.15, -3.2, AW, 0.9), "Fenster am Esstisch, Südwesten", 0.9),
    (EG, (-5.15, -1.2, AW, 0.5), "Fenster des Gäste-WC, Südwesten", 1.3),
    (EG, (-5.15, -0.25, AW, 0.8), "Fenster der Kammer, Südwesten", 0.9),
    (OG, (-0.7, 4.2, 0.8, HW), "Flurfenster zum Balkon, Südosten", 0.9),
    (OG, (3.3, 4.2, 0.9, HW), "Fenster des Ankleidezimmers zum Balkon, Südosten", 0.9),
    (OG, (4.95, 1.9, HW, 0.9), "Seitenfenster des Ankleidezimmers, Nordosten", 0.9),
    (OG, (-3.7, 4.2, 1.0, HW), "Fenster des Trainingszimmers zum Balkon, Südosten", 0.9),
    (OG, (-5.15, 1.3, HW, 0.9), "Seitenfenster des Trainingszimmers, Südwesten", 0.9),
    (OG, (-3.75, -4.4, 1.1, HW), "Fenster an der Wanne, Nordwesten", 0.8),
    (OG, (-5.15, -2.6, HW, 0.8), "Seitenfenster des Bads, Südwesten", 1.0),
    (OG, (1.4, -4.4, 1.1, HW), "Schlafzimmerfenster zur Ruine, Nordwesten", 0.8),
    (OG, (3.2, -4.4, 1.1, HW), "Schlafzimmerfenster zur Ruine, Nordwesten", 0.8),
    (OG, (4.95, -2.4, HW, 0.9), "Seitenfenster des Schlafzimmers, Nordosten", 0.9),
    (DB, (-0.45, -4.4, 0.9, HW), "Giebelfenster, Nordwesten", 0.9),
    (ST, (5.1, -21.05, HW, 0.9), "Fenster in der Rückwand des Stadels, Nordosten", 1.0),
]
# Türen: Geschoss, Band (x, y), Richtung des Blatts geschlossen (dx, dy), Richtung offen (ox, oy), Breite, Wandstärke, von, nach, außen?
TUEREN = [
    (EG, (-0.5, 3.9), (1, 0), (0, -1), 1.0, AW, "Flur", "Vorgarten", True),
    (EG, (-0.5, -3.9), (-1, 0), (0, 1), 0.9, AW, "Küche", "Terrasse", True),
    (EG, (0.8, 3.65), (0, -1), (1, 0), 0.85, IW, "Stube", "Flur", False),
    (EG, (-0.7, -1.6), (-1, 0), (0, -1), 0.8, IW, "Küche", "Flur", False),
    (EG, (2.4, -0.9), (1, 0), (0, -1), 0.75, IW, "Küche", "Stube, linker Flügel", False),
    (EG, (3.9, -0.9), (-1, 0), (0, -1), 0.75, IW, "Küche", "Stube, rechter Flügel", False),
    (EG, (-2.1, -1.3), (0, 1), (-1, 0), 0.7, IW, "Gäste-WC", "Flur", False),
    (EG, (-2.0, 1.1), (0, -1), (1, 0), 0.75, IW, "Flur", "Kammer", False),
    (EG, (-2.1, 1.9), (0, 1), (-1, 0), 0.75, IW, "Vorrat", "Flur", False),
    (OG, (0.65, -2.7), (-1, 0), (0, -1), 0.8, IW, "Schlafzimmer", "Flur oben", False),
    (OG, (-1.3, -3.95), (0, 1), (1, 0), 0.75, IW, "Schlafzimmer", "Bad", False),
    (OG, (-1.4, -1.9), (0, 1), (-1, 0), 0.8, IW, "Bad", "Flur oben", False),
    (OG, (4.85, 0.5), (-1, 0), (0, 1), 0.8, IW, "Ankleidezimmer", "Schlafzimmer", False),
    (OG, (0.8, 2.85), (0, 1), (1, 0), 0.8, IW, "Ankleidezimmer", "Flur oben", False),
    (OG, (-1.4, 3.8), (0, -1), (-1, 0), 0.8, IW, "Trainingszimmer", "Flur oben", False),
    (OG, (2.8, 4.2), (-1, 0), (0, -1), 0.9, HW, "Ankleidezimmer", "Balkon", True),
    (DB, (-0.4, 4.2), (1, 0), (0, -1), 0.8, HW, "Dachboden", "kleiner Balkon", True),
    (ST, (-1.1, -22.1), (0, 1), (-1, 0), 1.5, HW, "Stadel", "Zufahrt, linker Torflügel", True),
    (ST, (-1.1, -19.1), (0, -1), (-1, 0), 1.5, HW, "Stadel", "Zufahrt, rechter Torflügel", True),
]
# Möbel: Raum, Beschriftung, x, y, b, h, Höhe, Art ("kueche", "fest", "auto", "rund", "baum", "geraet" = steht auf der Arbeitsplatte, sonst "platz")
MOEBEL = [
    ("Flur", "Garderobe", -2.0, 2.95, 0.35, 0.9, 1.9, "platz"),
    ("Stube", "Kachelofen", 0.8, -0.8, 1.3, 1.0, 1.9, "fest"),
    ("Stube", "Ofenbank", 0.8, 0.2, 1.3, 0.4, 0.45, "platz"),
    ("Stube", "Regal", 0.8, 1.0, 0.35, 1.5, 1.9, "platz"),
    ("Stube", "Sofa", 3.7, 0.4, 0.95, 2.2, 0.8, "platz"),
    ("Stube", "Reifen", 2.7, 1.15, 0.68, 0.68, 0.4, "rund"),
    ("Stube", "Sessel", 3.75, 3.0, 0.8, 0.8, 0.8, "platz"),
    ("Stube", "Baum", 2.3, 3.0, 0.85, 0.85, 2.2, "baum"),
    ("Küche", "Ofentür", 1.35, -1.2, 0.75, 0.3, 1.2, "fest"),
    ("Küche", "Kühl- schrank", 0.3, -3.9, 0.6, 0.6, 1.8, "kueche"),
    ("Küche", "Zeile mit Herd und Spüle", 0.9, -3.9, 3.1, 0.6, 0.9, "kueche"),
    ("Küche", "Zeile", 4.0, -3.9, 0.65, 2.0, 0.9, "kueche"),
    ("Küche", "Sage", 4.28, -2.35, 0.351, 0.318, 1.3, "geraet"),
    ("Küche", "Geschirr", -0.55, -2.05, 1.2, 0.45, 1.9, "platz"),
    ("Küche", "Bank", -4.65, -3.6, 0.45, 1.8, 0.45, "platz"),
    ("Küche", "Esstisch", -4.1, -3.5, 0.85, 1.6, 0.75, "platz"),
    ("Küche", "Stuhl", -3.2, -3.35, 0.42, 0.42, 0.9, "platz"), ("Küche", "Stuhl", -3.2, -2.65, 0.42, 0.42, 0.9, "platz"),
    ("Gäste-WC", "WC", -4.65, -1.2, 0.55, 0.4, 0.8, "platz"),
    ("Gäste-WC", "Wasch- becken", -3.7, -0.7, 0.5, 0.3, 0.85, "platz"),
    ("Kammer", "Simulator", -4.2, 0.07, 1.6, 0.75, 1.0, "platz"),
    ("Kammer", "Bild- schirm", -4.65, -0.15, 0.42, 1.2, 0.95, "platz"),
    ("Vorrat", "Wasch- masch.", -4.65, 3.3, 0.6, 0.6, 0.85, "kueche"),
    ("Vorrat", "Regal", -3.9, 3.55, 1.7, 0.35, 2.0, "platz"),
    ("Vorrat", "Warm- wasser", -2.65, 1.3, 0.5, 0.5, 1.6, "platz"),
    ("Vorrat", "Truhe", -4.65, 1.5, 0.6, 1.1, 0.85, "platz"),
    ("Schlafzimmer", "Bett 2 m", 2.1, -1.7, 2.0, 2.1, 0.6, "platz"),
    ("Schlafzimmer", "Nacht- tisch", 1.64, -0.05, 0.42, 0.42, 0.55, "platz"),
    ("Schlafzimmer", "Kommode", 0.8, -2.55, 0.5, 1.2, 0.9, "platz"),
    ("Schlafzimmer", "Samtsessel", 4.05, -4.05, 0.8, 0.8, 0.8, "platz"),
    ("Schlafzimmer", "Spiegel", 4.7, -3.15, 0.2, 0.65, 1.8, "platz"),
    ("Bad", "Badewanne", -4.05, -3.8, 1.7, 0.75, 0.6, "platz"),
    ("Bad", "Dusche", -4.95, -1.5, 1.0, 1.0, 2.0, "platz"),
    ("Bad", "Waschtisch", -3.75, -1.0, 1.2, 0.5, 0.85, "platz"),
    ("Bad", "WC", -2.35, -1.05, 0.4, 0.55, 0.8, "platz"),
    ("Ankleidezimmer", "Kleiderstangen", 0.8, 0.55, 2.4, 0.6, 2.1, "platz"),
    ("Ankleidezimmer", "Dessousschrank", 0.8, 1.35, 0.5, 1.2, 1.5, "platz"),
    ("Ankleidezimmer", "Hocker", 2.6, 2.35, 0.55, 0.55, 0.45, "rund"),
    ("Ankleidezimmer", "Spiegel", 0.95, 4.02, 0.8, 0.15, 2.0, "platz"),
    ("Ankleidezimmer", "Rennanzüge", 4.45, 2.85, 0.5, 1.3, 1.9, "platz"),
    ("Trainingszimmer", "Matte", -4.1, 2.0, 0.8, 1.9, 0.02, "platz"),
    ("Trainingszimmer", "Bank", -4.85, -0.3, 0.6, 1.3, 0.5, "platz"),
    ("Trainingszimmer", "Gewichte", -3.6, -0.35, 1.4, 0.45, 0.9, "platz"),
    ("Dachboden", "Möbel", -3.3, -3.6, 1.6, 2.6, 1.6, "platz"), ("Dachboden", "Möbel", -3.3, 0.2, 1.6, 2.4, 1.6, "platz"),
    ("Dachboden", "Pokale", 2.2, -3.4, 0.4, 2.0, 1.8, "platz"), ("Dachboden", "Kisten", 2.2, 0.4, 1.2, 2.2, 1.2, "platz"),
    ("Stadel", "Shelby", *SHELBY, 1.31, "auto"),
    ("Stadel", "Werkbank", 0.6, -22.5, 2.6, 0.6, 0.9, "platz"),
    ("Stadel", "Möbel in Arbeit", 1.6, -19.3, 1.8, 0.6, 1.8, "platz"),
]
ANTRITT = {"Flur": [(0.25, 3.05, "Treppe")], "Flur oben": [(0.25, -1.85, "Treppe von unten"), (0.25, 3.05, "Treppe zum Dachboden")], "Dachboden": [(0.25, -1.85, "Treppe")]}
BETT = {"Schlafzimmer": [(1.73, -0.9, "Bettseite links"), (4.52, -0.9, "Bettseite rechts"), (2.7, -2.2, "Fußende")], "Bad": [(-3.2, -2.5, "Wanne")]}

# ------------------------------------------------------------------------------------------------ Flächen
GESCHOSS = {n: g for g, n, *_ in RAEUME}
RECHTE = {n: r for _, n, r, *_ in RAEUME}
def grund(r): return sum(b * h for _, _, b, h in r[2]) - r[4]
def wohn(r):
    if r[3]: return 0.0
    return grund(r)
def hoehe(g, x): return FIRST - NEIGUNG * abs(x) if g == DB else 2.6

# ------------------------------------------------------------------------------------------------ Prüfung
def drin(x, y, rs): return any(a - 1e-6 <= x <= a + b + 1e-6 and c - 1e-6 <= y <= c + h + 1e-6 for a, c, b, h in rs)
def im_rechteck(x, y, q, t=0): return q[0] - t < x < q[0] + q[2] + t and q[1] - t < y < q[1] + q[3] + t
def abstand(x, y, q): return math.hypot(max(q[0] - x, 0, x - q[0] - q[2]), max(q[1] - y, 0, y - q[1] - q[3]))
def bogen(t):
    (hx, hy), (dx, dy), (ox, oy), w = t[1:5]
    return [(hx + r * (dx * math.cos(a) + ox * math.sin(a)), hy + r * (dy * math.cos(a) + oy * math.sin(a)))
            for r in [w * i / 12 for i in range(1, 13)] for a in [math.pi / 2 * j / 12 for j in range(13)]]
def hindernisse(raum):
    h = [(m[1] or "Unterschrank", tuple(m[2:6])) for m in MOEBEL if m[0] == raum and m[7] not in ("flach", "wand", "geraet")]
    if raum in ("Schlafzimmer", "Küche", "Dachboden"): h.append(("Schornstein", KAMIN))
    if raum in ("Flur", "Flur oben", "Dachboden"): h.append(("Treppe", TREPPE))
    return h
def pruefe():
    f = []
    for m in MOEBEL:
        raum, n, x, y, b, h, ho, art = m; g = GESCHOSS[raum]
        n = n.replace("- ", "") or "Unterschrank"
        if not all(drin(px, py, RECHTE[raum]) for px in (x, x + b) for py in (y, y + h)): f.append(f"{raum}: {n} ragt aus dem Raum")
        if min(hoehe(g, x), hoehe(g, x + b)) < ho: f.append(f"{raum}: {n} ({ho} m) steht unter {min(hoehe(g, x), hoehe(g, x + b)):.2f} m Schräge")
        for g2, q, t, br in FENSTER:
            if g2 == g and ho > br + 0.1 and x < q[0] + q[2] - .02 and x + b > q[0] + .02 and (abs(y + h - q[1]) < .3 or abs(y - q[1] - q[3]) < .3): f.append(f"{raum}: {n} verstellt {t}")
            if g2 == g and ho > br + 0.1 and y < q[1] + q[3] - .02 and y + h > q[1] + .02 and (abs(x + b - q[0]) < .3 or abs(x - q[0] - q[2]) < .3): f.append(f"{raum}: {n} verstellt {t}")
    for raum in RECHTE:
        h = hindernisse(raum)
        for i in range(len(h)):
            for j in range(i + 1, len(h)):
                a, b = h[i][1], h[j][1]
                if a[0] < b[0] + b[2] - .01 and b[0] < a[0] + a[2] - .01 and a[1] < b[1] + b[3] - .01 and b[1] < a[1] + a[3] - .01: f.append(f"{raum}: {h[i][0]} / {h[j][0]} überschneiden sich")
    for t in TUEREN:
        pts = bogen(t)
        for raum in RECHTE:
            if GESCHOSS[raum] != t[0] : continue
            for n, q in hindernisse(raum):
                if any(im_rechteck(px, py, q, -.01) for px, py in pts): f.append(f"{raum}: {n} im Aufschlag der Tür {t[6]} – {t[7]}")
    for i, a in enumerate(TUEREN):
        for b in TUEREN[i + 1:]:
            if a[0] == b[0] and "lügel" not in a[7] and any(math.dist(p, q) < .04 for p in bogen(a) for q in bogen(b)): f.append(f"Aufschläge berühren sich: {a[6]} – {a[7]} / {b[6]} – {b[7]}")
    # freie Wege, 0,75 m breit
    gruppen = [[r] for r in RECHTE if r not in ("Kammer", "Stadel")]     # beide sind so eng, wie das Buch es sagt; eigene Prüfung unten
    R, S = 0.37, 0.025
    for gr in gruppen:
        rs = [q for r in gr for q in RECHTE[r]]; h = [q for r in gr for _, q in hindernisse(r)]
        ziele = []
        for t in TUEREN:
            for r in gr:
                if r in (t[6], t[7]):
                    mx, my = t[1][0] + t[2][0] * t[4] / 2, t[1][1] + t[2][1] * t[4] / 2
                    for s in (1, -1):
                        px, py = mx + s * t[3][0] * (R + .12 + t[5]), my + s * t[3][1] * (R + .12 + t[5])
                        if drin(px, py, RECHTE[r]): ziele.append((px, py, f"Tür {t[6]} – {t[7]}"))
        for r in gr: ziele += ANTRITT.get(r, []) + BETT.get(r, [])
        kreis = [(R * math.cos(k * math.pi / 8), R * math.sin(k * math.pi / 8)) for k in range(16)]
        def frei(x, y, _c={}, rs=rs, h=h):
            k = (round(x / S), round(y / S), id(rs))
            if k not in _c: _c[k] = all(drin(x + a, y + b, rs) for a, b in kreis) and all(abstand(x, y, q) >= R for q in h)
            return _c[k]
        start = []
        for zx, zy, n in ziele:
            c = [(i, j) for i in range(round(zx / S) - 8, round(zx / S) + 9) for j in range(round(zy / S) - 8, round(zy / S) + 9) if frei(i * S, j * S)]
            if not c: f.append(f"{gr[0]}: kein freier Platz vor: {n}")
            start.append((c, n))
        gut = [s for s in start if s[0]]
        if len(gut) < 2: continue
        seen = {gut[0][0][0]}; st = [gut[0][0][0]]
        while st:
            i, j = st.pop()
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q not in seen and frei(q[0] * S, q[1] * S): seen.add(q); st.append(q)
        for c, n in gut[1:]:
            if not any(p in seen for p in c): f.append(f"{gr[0]}: kein Weg von 0,75 m zwischen {gut[0][1]} und {n}")
    for n, q in hindernisse("Stadel")[1:]:           # neben dem Shelby bleiben mindestens 0,35 m
        if max(SHELBY[1] - q[1] - q[3], q[1] - SHELBY[1] - SHELBY[3]) < .35: f.append(f"Stadel: {n} zu nah am Shelby")
    return f

# ------------------------------------------------------------------------------------------------ Zeichnung
def de(z, n=1): return f"{z:.{n}f}".replace(".", ",")
def txt(x, y, s, gr=0.3, farbe=None, fett=False, dreh=0, anker="middle"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="Georgia, serif" font-size="{gr:.2f}" text-anchor="{anker}" fill="{farbe or P["schrift"]}"'
            + (' font-weight="bold"' if fett else "") + (f' transform="rotate({dreh} {x:.2f} {y:.2f})"' if dreh else "") + f'>{s}</text>')
def re_(q, fill, k, sw=0.03, extra=""):
    return f'<rect x="{q[0]:.2f}" y="{q[1]:.2f}" width="{q[2]:.2f}" height="{q[3]:.2f}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->'
def tuer(t):
    (hx, hy), (dx, dy), (ox, oy), w, d = t[1:6]
    o = []
    # Lücke in der Wand: auf der Seite, die nicht in Aufschlagrichtung liegt; Außenwand oder Innenwand
    s = -1
    ax, ay = min(hx, hx + dx * w), min(hy, hy + dy * w)
    if dx: q = (ax, hy + (s * d if oy > 0 else 0) , w, d) if oy else None
    else: q = (hx + (s * d if ox > 0 else 0), ay, d, w)
    o.append(re_(q, P["weg"] if t[8] else P["raum"], f"Türöffnung {t[6]} – {t[7]}, {de(w, 2)} m", 0))
    o.append(f'<path d="M{hx:.2f} {hy:.2f} L{hx + ox * w:.2f} {hy + oy * w:.2f} A{w} {w} 0 0 {1 if dx * oy - dy * ox < 0 else 0} {hx + dx * w:.2f} {hy + dy * w:.2f}" fill="none" stroke="{P["rot"] if t[8] else P["kontur"]}" stroke-width="0.035"/><!-- Tür {t[6]} – {t[7]} mit Aufschlag -->')
    return o
def moebel(g):
    o = []
    for raum, n, x, y, b, h, ho, art in MOEBEL:
        if GESCHOSS[raum] != g: continue
        o.append(re_((x, y, b, h), {"kueche": P["gruen2"], "fest": P["ziegel"], "auto": P["wasser"]}.get(art, P["papier"]), f"{raum}: {n.replace('- ', '')}, {de(b, 2)} x {de(h, 2)} m", 0.025))
        if art in ("rund", "baum"): o[-1] = f'<circle cx="{x + b / 2:.2f}" cy="{y + h / 2:.2f}" r="{b / 2:.2f}" fill="{P["gruen"] if art == "baum" else P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.025"/><!-- {raum}: {"Christbaum im Advent" if art == "baum" else n}, Durchmesser {de(b, 2)} m -->'
        hochkant = h > b * 1.15 and len(n) > 3; l = h if hochkant else b
        gr = min(0.2, 0.92 * l / (0.52 * len(n))); c1 = "#fff" if art in ("auto", "baum") else None
        if "- " in n:
            a, c = n.split("- "); gr = min(.17, .9 * b / (.52 * (max(len(a), len(c)) + 1))); o += [txt(x + b / 2, y + h / 2 - gr * .15, a + "-", gr), txt(x + b / 2, y + h / 2 + gr * .95, c, gr)]
        elif h < .2: o.append(txt(x + b / 2, y - .06, n, .16))
        elif hochkant: o.append(txt(x + b / 2 + gr * .33, y + h / 2, n, gr, c1, dreh=-90))
        else: o.append(txt(x + b / 2, y + h / 2 + gr * .33, n, gr, c1))
    return o
LAGE = {  # Raumname und Fläche: unmöbliert, mit Platzhaltern (x, y, Größe)
    "Flur": ((-1.1, -.55, .3), (-1.1, -.55, .28)), "Stube": ((2.75, 1.7, .36), (1.85, 2.3, .3)), "Küche": ((-2.6, -2.7, .36), (2.3, -2.4, .3)),
    "Gäste-WC": ((-3.5, -1.0, .24), (-3.45, -1.15, .2)), "Kammer": ((-3.4, .7, .3), (-3.0, .98, .16)), "Vorrat": ((-3.5, 2.8, .3), (-3.5, 3.0, .24)),
    "Flur oben": ((-.3, 3.3, .28), (-.3, 3.3, .28)), "Schlafzimmer": ((2.9, -1.6, .36), (2.3, -2.7, .3)), "Bad": ((-3.2, -2.3, .36), (-3.3, -2.2, .3)),
    "Ankleidezimmer": ((2.9, 2.2, .32), (2.75, 1.65, .28)), "Trainingszimmer": ((-3.2, 1.8, .32), (-2.95, 1.35, .28)), "Dachboden": ((-1.3, 2.4, .32), (-1.2, -.45, .26)), "Stadel": ((2.1, -20.6, .34), (4.2, -22.0, .26))}
def namen(g, moebliert):
    o = []
    for r in RAEUME:
        if r[0] != g: continue
        x, y, gr = LAGE[r[1]][moebliert]
        o += [txt(x, y, r[1], gr, fett=True), txt(x, y + gr * 1.1, de(grund(r)) + " m²", gr * .85, P["schrift2"])]
    return o
def treppe(g):
    x, y, b, h = TREPPE; o = [re_(TREPPE, P["neben"] if g == DB else P["raum"], "Treppenloch" if g == DB else "Treppe, gerader Lauf, 17 Steigungen", 0.05)]
    for i in range(1, 16): o.append(f'<path d="M{x} {y + i * .25:.2f} H{x + b}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
    o.append(f'<path d="M{x + b / 2:.2f} {y + h - .1:.2f} V{y + .1:.2f} m-.09 .16 l.09 -.16 l.09 .16" fill="none" stroke="{P["rot"]}" stroke-width="0.035"/><!-- Lauflinie aufwärts -->')
    return o
def grundkoerper(g):
    if g == ST: return [re_(STADEL, P["wand"], "Stadel 6,4 x 4,2 m, Holz", 0)]
    o = []
    if g == EG:
        o += [re_((-1.8, -7.4, 6.6, 3.0), P["weg"], "Terrasse 6,6 x 3 m, Kalkstein"), txt(1.5, -5.7, "Terrasse", .3, P["schrift2"])]
        o += [re_((-.8, 4.4, 1.6, .35), P["weg"], "Stufe vor der Haustür"), re_((-.8, 4.75, 1.6, .35), P["weg"], "Stufe vor der Haustür"), txt(0, 5.4, "Haustür", .24, P["schrift2"])]
        o += [re_((1.3, 4.45, 1.8, .5), P["wand"], "Bank vor dem Haus"), txt(2.2, 5.25, "Bank", .24, P["schrift2"])]
        o += [re_((5.15, -3.0, .9, 4.5), P["neben"], "Holzlege 4,5 x 0,9 m"), txt(5.68, -.7, "Holzlege", .24, P["schrift2"], dreh=-90)]
    if g == OG: o += [re_((-5.15, 4.4, 10.3, 1.2), P["neben"], "Balkon 10,3 x 1,2 m"), txt(-1.5, 5.1, "Balkon", .28, P["schrift2"])]
    if g == DB: o += [re_((-1.1, 4.4, 2.2, .9), P["neben"], "kleiner Balkon 2,2 x 0,9 m"), txt(0, 5.0, "kleiner Balkon", .22, P["schrift2"])]
    o.append(re_((-5.15, -4.4, 10.3, 8.8), P["wand"], "Wohnhaus 10,3 x 8,8 m, " + ("Mauer 0,5 m" if g == EG else "Blockbau 0,2 m"), 0))
    return o
def geschoss(g, moebliert):
    o = grundkoerper(g)
    for r in RAEUME:
        if r[0] != g: continue
        for q in r[2]: o.append(re_(q, P["neben"] if r[3] else P["raum"], f"{r[1]}, {de(grund(r))} m²", 0))
    if g != ST: o += treppe(g)
    if g == DB:
        for s in (-1, 1): o.append(f'<path d="M{s * ZWEI:.2f} -4.2 V4.2" stroke="{P["schrift2"]}" stroke-width="0.03" stroke-dasharray="0.18 0.12"/><!-- 2,0 m lichte Höhe -->')
    for g2, q, t, _ in FENSTER:
        if g2 == g: o.append(re_(q, P["glas"], t))
    for t in TUEREN:
        if t[0] == g: o += tuer(t)
    if moebliert: o += moebel(g)
    elif g == EG: o.append(re_((.8, -.8, 1.3, 1.0), P["ziegel"], "Kachelofen, von der Küche aus beheizt")); o.append(txt(1.45, -.17, "Kachelofen", .2))
    if g != ST: o.append(re_(KAMIN, P["ziegel"], "Schornstein, in allen Geschossen an derselben Stelle"))
    return o + namen(g, moebliert)
def blatt(moebliert):
    X, Y, B, H = -6.7, -8.9, 26.2, 28.4
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X} {Y} {B} {H}" width="{B * 30:.0f}" height="{H * 30:.0f}">',
         '<!-- Grundrisse Turoldgasse 9, Maßstab 1 : 50, 1 m = 30 px -->', f'<rect x="{X}" y="{Y}" width="{B}" height="{H}" fill="{P["papier"]}"/>']
    for g, dx, dy in ((EG, 0, 0), (OG, 13, 0), (DB, 0, 11.6)):
        o.append(f'<g transform="translate({dx} {dy})"><!-- {g} -->'); o.append(txt(-5.15, -7.9 if g == EG else -4.8, g, .45, fett=True, anker="start")); o += geschoss(g, moebliert); o.append('</g>')
    x, y, *_ = STADEL
    o.append(f'<g transform="translate({9.9 - x} {8.4 - y})"><!-- Stadel -->'); o.append(txt(x, y - .35, "Stadel hinter dem Haus", .45, fett=True, anker="start")); o += geschoss(ST, moebliert); o.append('</g>')
    leg = [(P["wand"], "Wand"), (P["glas"], "Fenster"), (P["ziegel"], "Schornstein, Kachelofen"), (P["weg"], "Außentür, Stufen, Terrasse"), (P["neben"], "Nebenfläche, Balkon")]
    if moebliert: leg += [(P["papier"], "Möbel"), (P["gruen2"], "Küche, Waschmaschine"), (P["wasser"], "Shelby"), (P["gruen"], "Christbaum im Advent")]
    for i, (c, s) in enumerate(leg):
        x, y = 7.8 + 5.6 * (i // 5), 13.6 + .6 * (i % 5)
        o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="0.55" height="0.36" fill="{c}" stroke="{P["kontur"]}" stroke-width="0.03"/>'); o.append(txt(x + .75, y + .29, s, .27, anker="start"))
    o.append(txt(7.8, 16.8, "Gestrichelt: 2 m lichte Höhe unter der Dachschräge", .25, P["schrift2"], anker="start"))
    o.append(f'<rect x="7.8" y="17.7" width="5" height="0.12" fill="{P["kontur"]}"/><!-- Maßstabsleiste 5 m -->'); o.append(txt(10.3, 17.55, "5 m", .27))
    o.append(f'<g transform="translate(17.8 17.4) rotate(53)"><path d="M0 -.8 L.3 .4 L0 .2 L-.3 .4 Z" fill="{P["kontur"]}"/></g>' + txt(18.75, 16.9, "N", .4) + '<!-- Nordpfeil, 53 Grad -->')
    o.append(txt(6.4, 19.1, f'Turoldgasse 9 · Grundrisse ({"möbliert" if moebliert else "unmöbliert"})', .55, fett=True)); o.append('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    if "--liste" in sys.argv:
        for r in RAEUME: print(f'{r[0]:<13} {r[1]:<25}{grund(r):6.1f} m²   Wohnfläche {wohn(r):5.1f} m²{"  (Nebenfläche)" if r[3] else ""}')
        print(f"Wohnfläche gesamt: {sum(wohn(r) for r in RAEUME):.1f} m²")
    elif "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for m, n in ((False, "Turoldgasse_9_Grundrisse.svg"), (True, "Turoldgasse_9_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, n), "w", encoding="utf-8").write(blatt(m)); print(n)
