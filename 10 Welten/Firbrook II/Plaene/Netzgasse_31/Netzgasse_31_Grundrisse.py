#!/usr/bin/env python3
"""Grundrisse Netzgasse 31, Altwiek, Fischerwiek: Erdgeschoss, Dachgeschoss und Netzschuppen; unmöbliert und möbliert.

Maßstab 1 : 50, 1 m = 30 px. Achsen wie im Lageplan: Nullpunkt = Hausmitte, x nach Osten entlang der Netzgasse,
y nach Süden zur Gasse. Norden (Garten) ist oben, die Gasse liegt unten.
Die Möbel folgen Kapitel 4 des Hausbuchs; der Baum in der Diele steht nur im Advent.
Der Netzschuppen liegt wie im Lageplan gut 10 m nördlich des Hauses.
Beide Geschosse haben denselben Nullpunkt; Treppe und Schornstein liegen übereinander.

Aufruf:
  python3 Netzgasse_31_Grundrisse.py             beide Blätter (SVG neben dem Skript)
  python3 Netzgasse_31_Grundrisse.py --liste     alle Räume mit Grund- und Wohnfläche
  python3 Netzgasse_31_Grundrisse.py --pruefen   Möbel im Raum, Überschneidungen, Türaufschläge, Dachschräge, Fenster, freie Wege

Kein Zufall. Nur Python 3, keine weiteren Pakete."""
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", wand="#5c5442", raum="#fbf9f4", neben="#e4ded0",
         weg="#cbbfa2", rot="#8a1216", glas="#9fc3d9", ziegel="#c07a52", gruen="#5f8a4a", gruen2="#8fa87a")
AW, IW = 0.4, 0.1                      # Außenwand Backstein, Innenwand
IX, IY = 6.1, 3.7                      # halbe lichte Innenmaße des Hauses (außen 13 x 8,2 m)
FIRST, NEIGUNG = 4.15, math.tan(math.radians(43))   # Dachgeschoss: lichte Höhe unter dem First, Dach 43 Grad
KNIE = 3.3                             # Kniewand bei 1,07 m lichter Höhe
ZWEI = (FIRST - 2) / NEIGUNG           # Abstand vom First, in dem 2 m lichte Höhe erreicht sind
KAMIN = (-0.4, -0.5, 0.8, 0.8)         # Schornstein in der Hausmitte, durch beide Geschosse
TREPPE = (1.1, 0.75, 0.8, 2.95)        # viertelgewendelt, 14 Steigungen zu 18 cm, Auftritt 22 cm; Antritt vorn von der Diele, Austritt hinten
SCHUPPEN = (-0.3, -17.3, 5.5, 3.5)     # Netzschuppen außen wie im Lageplan, Bretterwand 0,1 m
EG, DG, NS = "Erdgeschoss", "Dachgeschoss", "Schuppen"

# Räume: Geschoss, Name, Rechtecke (x, y, b, h), Nebenfläche?, Abzug der Grundfläche (Schornstein) in m²
RAEUME = [
    (EG, "Diele", [(-1.5, -0.4, 3.4, 1.15), (-1.5, 0.75, 2.6, 2.95)], False, 0.56),
    (EG, "Forrests Stube", [(-6.1, -0.4, 4.5, 4.1), (-6.1, -3.7, 1.9, 3.3)], False, 0),
    (EG, "Forrests Küche", [(-4.1, -3.7, 4.05, 3.2)], False, 0),
    (EG, "Levis Küche", [(0.05, -3.7, 1.95, 3.2), (2.0, -3.7, 4.1, 3.9)], False, 0),
    (EG, "Bad", [(3.4, 0.3, 2.7, 3.4)], False, 0),
    (EG, "Vorrat", [(2.0, 0.3, 1.3, 3.4)], True, 0),
    (DG, "Flur", [(-0.8, -1.4, 2.7, 2.15), (-0.8, 0.75, 1.8, 2.55)], False, 0.64),
    (DG, "Levis Kammer", [(2.0, -3.3, 4.1, 6.6)], False, 0),
    (DG, "WC", [(0.3, -3.3, 1.6, 1.8)], False, 0),
    (DG, "Speicher", [(-6.1, -3.3, 5.2, 6.6), (-0.9, -3.3, 1.1, 1.8)], True, 0),
    (NS, "Netzschuppen", [(-0.2, -17.2, 5.3, 3.3)], True, 0),
]
# Fenster: Geschoss, Rechteck in der Wand, Text, Brüstung
FENSTER = [
    (EG, (-5.45, 3.7, 0.9, AW), "Gassenfenster der Stube, Süden", 0.8),
    (EG, (-3.5, 3.7, 1.0, AW), "Fenster der Stube über der Bank, früher die zweite Haustür, Süden", 0.8),
    (EG, (2.2, 3.7, 0.9, AW), "Fenster des Vorrats, Süden", 0.8),
    (EG, (4.3, 3.7, 0.9, AW), "Badfenster, Süden", 0.8),
    (EG, (-5.6, -4.1, 0.9, AW), "Gartenfenster der Stube, Norden", 0.8),
    (EG, (-2.6, -4.1, 0.9, AW), "Gartenfenster Forrests Küche, Norden", 0.95),
    (EG, (3.6, -4.1, 0.9, AW), "Gartenfenster Levis Küche, Norden", 0.95),
    (EG, (-6.5, 1.2, AW, 0.9), "Giebelfenster der Stube, Westen", 0.8),
    (EG, (6.1, -1.7, AW, 0.9), "Giebelfenster Levis Küche, Osten", 0.8),
    (DG, (-6.5, -0.45, AW, 0.9), "Giebelfenster des Speichers, Westen", 0.7),
    (DG, (6.1, -0.45, AW, 0.9), "Giebelfenster Levis Kammer, Osten", 0.7),
]
# Türen: Geschoss, Band (x, y), Richtung des Blatts geschlossen (dx, dy), Richtung offen (ox, oy), Breite, Wandstärke, von, nach, außen?
TUEREN = [
    (EG, (-0.3, 3.7), (-1, 0), (0, -1), 1.0, AW, "Diele", "Vorgarten", True),
    (EG, (1.95, -3.7), (-1, 0), (0, 1), 0.9, AW, "Levis Küche", "Garten", True),
    (EG, (-1.6, 0.4), (0, 1), (-1, 0), 0.85, IW, "Forrests Stube", "Diele", False),
    (EG, (-1.4, -0.5), (1, 0), (0, -1), 0.75, IW, "Forrests Küche", "Diele", False),
    (EG, (1.4, -0.5), (-1, 0), (0, -1), 0.75, IW, "Levis Küche", "Diele", False),
    (EG, (-4.2, -0.75), (0, -1), (-1, 0), 0.8, IW, "Forrests Stube", "Forrests Küche", False),
    (EG, (4.4, 0.3), (-1, 0), (0, 1), 0.8, IW, "Bad", "Levis Küche", False),
    (EG, (2.2, 0.3), (1, 0), (0, 1), 0.75, IW, "Vorrat", "Levis Küche", False),
    (DG, (2.0, -0.2), (0, -1), (1, 0), 0.8, IW, "Levis Kammer", "Flur", False),
    (DG, (-0.9, -0.55), (0, -1), (-1, 0), 0.8, IW, "Speicher", "Flur", False),
    (NS, (1.45, -13.8), (1, 0), (0, 1), 1.0, 0.1, "Netzschuppen", "Vordach, linker Torflügel", True),
    (NS, (3.45, -13.8), (-1, 0), (0, 1), 1.0, 0.1, "Netzschuppen", "Vordach, rechter Torflügel", True),
    (DG, (0.65, -1.5), (1, 0), (0, -1), 0.7, IW, "WC", "Flur", False),
]
# Möbel: Raum, Beschriftung, x, y, b, h, Höhe, Art ("kueche", "baum", sonst "platz")
MOEBEL = [
    ("Diele", "Garde- robe", -0.25, 3.25, 0.85, 0.4, 1.8, "platz"),
    ("Diele", "Baum", -0.35, 0.35, 0.7, 0.7, 2.0, "baum"),
    ("Forrests Stube", "Feldbett", -6.1, -3.65, 1.9, 0.75, 0.45, "platz"),
    ("Forrests Stube", "Schrank", -6.1, -2.4, 0.55, 1.2, 1.9, "platz"),
    ("Forrests Stube", "Bücher", -6.1, -1.05, 0.35, 2.1, 2.0, "platz"),
    ("Forrests Stube", "Sessel", -5.9, 2.6, 0.85, 0.85, 0.8, "platz"), ("Forrests Stube", "Sessel", -3.9, 2.6, 0.85, 0.85, 0.8, "platz"),
    ("Forrests Stube", "Tisch", -4.85, 2.7, 0.7, 0.7, 0.5, "platz"),
    ("Forrests Stube", "Bücher", -3.9, -0.4, 1.8, 0.35, 2.0, "platz"),
    ("Forrests Stube", "Kartentisch", -2.4, 1.95, 0.8, 1.4, 0.75, "platz"),
    ("Forrests Küche", "Herd", -0.6, -1.2, 0.55, 0.6, 0.9, "kueche"),
    ("Forrests Küche", "Töpfe", -4.1, -3.65, 0.45, 1.2, 1.9, "platz"),
    ("Forrests Küche", "Zeile mit Spüle", -3.4, -3.7, 2.75, 0.6, 0.9, "kueche"),
    ("Forrests Küche", "Kühl- schrank", -0.65, -3.7, 0.6, 0.6, 1.8, "kueche"),
    ("Forrests Küche", "Tisch", -3.3, -1.3, 1.1, 0.75, 0.75, "platz"),
    ("Forrests Küche", "Stuhl", -3.25, -1.75, 0.42, 0.42, 0.9, "platz"), ("Forrests Küche", "Stuhl", -2.7, -1.75, 0.42, 0.42, 0.9, "platz"),
    ("Levis Küche", "Herd", 0.05, -1.2, 0.55, 0.6, 0.9, "kueche"),
    ("Levis Küche", "Küchenbuffet", 0.05, -3.4, 0.5, 1.5, 2.0, "platz"),
    ("Levis Küche", "Zeile mit Spüle", 2.5, -3.7, 3.0, 0.6, 0.9, "kueche"),
    ("Levis Küche", "Kühl- schrank", 5.5, -3.7, 0.6, 0.6, 1.8, "kueche"),
    ("Levis Küche", "Bank", 5.6, -1.85, 0.45, 1.4, 0.45, "platz"),
    ("Levis Küche", "Küchentisch", 4.75, -1.85, 0.8, 1.4, 0.75, "platz"),
    ("Levis Küche", "Stuhl", 4.3, -1.65, 0.42, 0.42, 0.9, "platz"), ("Levis Küche", "Stuhl", 4.3, -1.05, 0.42, 0.42, 0.9, "platz"),
    ("Bad", "Badewanne", 5.35, 0.35, 0.75, 1.7, 0.6, "platz"),
    ("Bad", "Dusche", 3.4, 2.75, 0.9, 0.9, 2.0, "platz"),
    ("Bad", "Wasch- tisch", 4.55, 3.2, 0.7, 0.5, 0.85, "platz"),
    ("Bad", "WC", 5.55, 2.6, 0.55, 0.4, 0.8, "platz"),
    ("Vorrat", "Regal", 3.0, 1.65, 0.3, 1.5, 2.0, "platz"),
    ("Vorrat", "Wasch- masch.", 2.05, 3.1, 0.6, 0.6, 0.85, "kueche"),
    ("Flur", "Truhe", -0.75, 2.6, 1.3, 0.45, 0.6, "platz"),
    ("Levis Kammer", "Bett 1,4 m", 4.1, 1.65, 2.0, 1.4, 0.5, "platz"),
    ("Levis Kammer", "Nacht- tisch", 5.65, 1.2, 0.42, 0.4, 0.5, "platz"),
    ("Levis Kammer", "Kleiderstange", 2.05, 0.6, 0.55, 1.6, 1.7, "platz"),
    ("Levis Kammer", "Glocken", 2.9, -3.2, 0.9, 0.5, 0.6, "platz"), ("Levis Kammer", "Morsen", 3.95, -3.2, 0.9, 0.5, 0.6, "platz"), ("Levis Kammer", "Knoten", 5.0, -3.2, 0.9, 0.5, 0.6, "platz"),
    ("Levis Kammer", "Moos", 2.9, -1.9, 0.9, 0.5, 0.6, "platz"), ("Levis Kammer", "Sauerteig", 3.95, -1.9, 0.9, 0.5, 0.6, "platz"), ("Levis Kammer", "leer", 5.0, -1.9, 0.9, 0.5, 0.6, "platz"),
    ("WC", "WC", 1.3, -2.75, 0.55, 0.4, 0.8, "platz"),
    ("WC", "Wasch- becken", 0.3, -2.75, 0.45, 0.5, 0.85, "platz"),
    ("Speicher", "Truhe", -5.6, -3.2, 1.2, 0.6, 0.6, "platz"), ("Speicher", "Truhe", -4.2, -3.2, 1.2, 0.6, 0.6, "platz"),
    ("Speicher", "Regal", -3.6, 1.0, 2.2, 0.5, 1.8, "platz"),
    ("Speicher", "Kisten", -5.6, 2.3, 3.0, 0.8, 0.9, "platz"),
    ("Netzschuppen", "Verstärker", -0.15, -16.6, 0.4, 0.8, 0.8, "platz"),
    ("Netzschuppen", "Gitarre", -0.15, -15.6, 0.4, 0.5, 1.1, "platz"),
    ("Netzschuppen", "Hocker", 0.75, -16.3, 0.4, 0.4, 0.5, "platz"),
    ("Netzschuppen", "Koffer", 0.55, -15.35, 1.05, 0.4, 0.15, "platz"),
    ("Netzschuppen", "Rüstung", 4.5, -17.15, 0.55, 0.55, 1.8, "platz"),
    ("Netzschuppen", "Andenken", 4.65, -16.4, 0.4, 2.0, 1.8, "platz"),
    ("Netzschuppen", "Truhe", 2.9, -17.15, 1.2, 0.5, 0.6, "platz"),
]
ANTRITT = {"Diele": [(0.65, 2.9, "Treppe")], "Flur": [(1.45, 0.3, "Treppe")]}
BETT = {"Levis Kammer": [(4.8, 1.2, "Bettseite")], "Forrests Stube": [(-5.0, -2.45, "Bettseite")], "Netzschuppen": [(2.4, -16.3, "Mitte")]}

# ------------------------------------------------------------------------------------------------ Flächen
GESCHOSS = {n: g for g, n, *_ in RAEUME}
RECHTE = {n: r for _, n, r, *_ in RAEUME}
def grund(r): return sum(b * h for _, _, b, h in r[2]) - r[4]
def wohn(r):
    if r[3]: return 0.0
    if r[0] != DG: return grund(r)
    niedrig = sum(b * (max(0, y + h - ZWEI) + max(0, -ZWEI - y)) for _, y, b, h in r[2])
    return grund(r) - niedrig / 2          # unter 2 m lichter Höhe zählt die Hälfte
def hoehe(g, y): return FIRST - NEIGUNG * abs(y) if g == DG else 2.3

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
    if raum in ("Diele", "Flur"): h += [("Schornstein", KAMIN), ("Treppe", TREPPE)]
    return h
def pruefe():
    f = []
    for m in MOEBEL:
        raum, n, x, y, b, h, ho, art = m; g = GESCHOSS[raum]
        n = n.replace("- ", "") or "Unterschrank"
        if not all(drin(px, py, RECHTE[raum]) for px in (x, x + b) for py in (y, y + h)): f.append(f"{raum}: {n} ragt aus dem Raum")
        if min(hoehe(g, y), hoehe(g, y + h)) < ho: f.append(f"{raum}: {n} ({ho} m) steht unter {min(hoehe(g, y), hoehe(g, y + h)):.2f} m Schräge")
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
            if a[0] == b[0] and "Torflügel" not in a[7] and any(math.dist(p, q) < .04 for p in bogen(a) for q in bogen(b)): f.append(f"Aufschläge berühren sich: {a[6]} – {a[7]} / {b[6]} – {b[7]}")
    # freie Wege, 0,75 m breit
    gruppen = [[r] for r in RECHTE]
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
        if art == "baum": o += [f'<circle cx="{x + b / 2:.2f}" cy="{y + h / 2:.2f}" r="{b / 2:.2f}" fill="{P["gruen"]}" stroke="{P["kontur"]}" stroke-width="0.025"/><!-- {raum}: Christbaum im Advent, Durchmesser {de(b, 1)} m -->', txt(x + b / 2, y + h / 2 + .07, n, .2, "#fff")]; continue
        o.append(re_((x, y, b, h), P["gruen2"] if art == "kueche" else P["papier"], f"{raum}: {n.replace('- ', '') or 'Unterschrank'}, {de(b, 2)} x {de(h, 2)} m", 0.025))
        if not n: continue
        hochkant = h > b * 1.15 and len(n) > 3; l = h if hochkant else b
        gr = min(0.2, 0.92 * l / (0.52 * len(n)))
        if "- " in n:
            a, c = n.split("- "); gr = min(.17, .9 * b / (.52 * (max(len(a), len(c)) + 1))); o += [txt(x + b / 2, y + h / 2 - gr * .15, a + "-", gr), txt(x + b / 2, y + h / 2 + gr * .95, c, gr)]
        elif hochkant: o.append(txt(x + b / 2 + gr * .33, y + h / 2, n, gr, dreh=-90))
        else: o.append(txt(x + b / 2, y + h / 2 + gr * .33, n, gr))
    return o
LAGE = {  # Raumname und Fläche: unmöbliert, möbliert (x, y, Größe)
    "Diele": ((-0.25, 1.7, .3), (-0.25, 1.7, .28)), "Forrests Stube": ((-3.9, 1.6, .36), (-3.7, 1.0, .3)), "Forrests Küche": ((-2.1, -2.3, .34), (-1.8, -2.35, .28)),
    "Levis Küche": ((3.8, -1.7, .36), (3.2, -1.6, .28)), "Bad": ((4.75, 2.1, .32), (4.55, 2.35, .26)), "Vorrat": ((2.65, 2.2, .27), (2.65, 1.35, .22)),
    "Flur": ((0.1, 1.3, .3), (0.1, 1.3, .28)), "Levis Kammer": ((4.2, 0.1, .36), (4.4, 0.1, .3)), "WC": ((1.1, -2.9, .24), (0.98, -3.02, .2)), "Speicher": ((-3.6, 0.1, .36), (-3.6, 0.1, .32)), "Netzschuppen": ((2.45, -15.6, .34), (2.95, -15.7, .28))}
def namen(g, moebliert):
    o = []
    for r in RAEUME:
        if r[0] != g: continue
        x, y, gr = LAGE[r[1]][moebliert]
        o += [txt(x, y, r[1], gr, fett=True), txt(x, y + gr * 1.1, de(grund(r)) + " m²", gr * .85, P["schrift2"])]
    return o
def treppe(g):
    x, y, b, h = TREPPE; m = y + 2.07; o = [re_(TREPPE, P["neben"] if g == DG else P["raum"], "Treppenloch" if g == DG else "Treppe, viertelgewendelt, 14 Steigungen", 0.05)]
    for i in range(10): o.append(f'<path d="M{x} {y + i * .23:.2f} H{x + b}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
    for w in (22.5, 45, 67.5):               # Wendelstufen um die innere Ecke (x, m)
        dx, dy = math.cos(math.radians(w)), math.sin(math.radians(w)); t = min(b / dx, (y + h - m) / dy)
        o.append(f'<path d="M{x:.2f} {m:.2f} L{x + dx * t:.2f} {m + dy * t:.2f}" stroke="{P["kontur"]}" stroke-width="0.02"/><!-- Wendelstufe -->')
    o.append(f'<path d="M{x + (.05 if g == DG else -.1):.2f} {m + .45:.2f} H{x + .15:.2f} Q{x + .4:.2f} {m + .45:.2f} {x + .4:.2f} {m:.2f} V{y + .1:.2f} m-.09 .16 l.09 -.16 l.09 .16" fill="none" stroke="{P["rot"]}" stroke-width="0.035"/><!-- Lauflinie aufwärts -->')
    return o
def grundkoerper(g):
    o = []
    if g == NS:
        x, y, b, h = SCHUPPEN
        o.append(re_((x, y + h, b, 1.6), P["weg"], "Vordach 1,6 m tief"))
        for px in (x, x + b / 2 - .06, x + b - .12): o.append(re_((px, y + h + 1.45, .12, .12), P["wand"], "Holzpfosten"))
        o += [re_(SCHUPPEN, P["wand"], "Netzschuppen 5,5 x 3,5 m, Holz", 0), txt(x + b - .2, y + h + 1.3, "Vordach", .24, P["schrift2"], anker="end")]
        return o
    if g == EG:
        o.append(re_((-1.4, 4.1, 1.2, .35), P["weg"], "Stufe aus Granit vor der Haustür")); o.append(txt(-0.8, 4.75, "Haustür", .24, P["schrift2"]))
        o.append(re_((-3.9, 4.15, 1.8, .5), P["wand"], "Bank vor dem Haus")); o.append(txt(-3.0, 4.95, "Bank", .24, P["schrift2"]))
        o.append(re_((1.0, -4.4, 1.0, .3), P["weg"], "Schwelle zum Garten")); o.append(txt(1.5, -4.55, "zum Garten", .24, P["schrift2"]))
    o.append(re_((-6.5, -4.1, 13.0, 8.2), P["wand"], "Wohnhaus 13 x 8,2 m, Backstein 0,4 m", 0))
    return o
def geschoss(g, moebliert):
    o = grundkoerper(g)
    if g == DG: o.append(re_((-6.1, -3.7, 12.2, 7.4), P["neben"], "niedrige Abseiten hinter den Kniewänden", 0))
    if g == DG: o.append(re_((-6.2, -3.4, 12.4, 6.8), P["wand"], "Kniewände und Innenwände", 0))
    for r in RAEUME:
        if r[0] != g: continue
        for q in r[2]: o.append(re_(q, P["neben"] if r[3] else P["raum"], f"{r[1]}, {de(grund(r))} m²", 0))
    if g != NS: o += treppe(g)
    if g == DG:
        for s in (-1, 1): o.append(f'<path d="M-6.1 {s * ZWEI:.2f} H6.1" stroke="{P["schrift2"]}" stroke-width="0.03" stroke-dasharray="0.18 0.12"/><!-- 2,0 m lichte Höhe -->')
    for g2, q, t, _ in FENSTER:
        if g2 == g: o.append(re_(q, P["glas"], t))
    for t in TUEREN:
        if t[0] == g: o += tuer(t)
    if moebliert: o += moebel(g)
    if g != NS: o.append(re_(KAMIN, P["ziegel"], "Schornstein in der Hausmitte, in beiden Geschossen an derselben Stelle"))
    return o + namen(g, moebliert)
def blatt(moebliert):
    X, Y, B, H = -7.5, -6, 15, 33
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X} {Y} {B} {H}" width="{B * 30:.0f}" height="{H * 30:.0f}">',
         '<!-- Grundrisse Netzgasse 31, Maßstab 1 : 50, 1 m = 30 px -->', f'<rect x="{X}" y="{Y}" width="{B}" height="{H}" fill="{P["papier"]}"/>']
    for g, dy in ((EG, 0), (DG, 10.4)):
        o.append(f'<g transform="translate(0 {dy})"><!-- {g} -->'); o.append(txt(-6.5, -4.5, g, .45, fett=True, anker="start")); o += geschoss(g, moebliert); o.append('</g>')
    x, y, *_ = SCHUPPEN
    o.append(f'<g transform="translate({-6.5 - x} {16.5 - y})"><!-- Netzschuppen -->'); o.append(txt(x, y - .4, "Netzschuppen im Garten", .45, fett=True, anker="start")); o += geschoss(NS, moebliert); o.append('</g>')
    leg = [(P["wand"], "Wand"), (P["glas"], "Fenster"), (P["ziegel"], "Schornstein"), (P["weg"], "Außentür, Stufe"), (P["neben"], "Nebenfläche")]
    if moebliert: leg += [(P["papier"], "Möbel"), (P["gruen"], "Christbaum im Advent"), (P["gruen2"], "Küche, Waschmaschine")]
    for i, (c, s) in enumerate(leg):
        x, y = -6.5 + 4.4 * (i // 3), 22.4 + .6 * (i % 3)
        o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="0.55" height="0.36" fill="{c}" stroke="{P["kontur"]}" stroke-width="0.03"/>'); o.append(txt(x + .75, y + .29, s, .27, anker="start"))
    o.append(txt(-6.5, 24.6, "Gestrichelt: 2 m lichte Höhe unter der Dachschräge", .25, P["schrift2"], anker="start"))
    o.append(f'<rect x="-6.5" y="25.4" width="5" height="0.12" fill="{P["kontur"]}"/><!-- Maßstabsleiste 5 m -->'); o.append(txt(-4.0, 25.25, "5 m", .27))
    o.append(f'<g transform="translate(5.6 20)"><path d="M0 -.8 L.3 .4 L0 .2 L-.3 .4 Z" fill="{P["kontur"]}"/></g>' + txt(5.6, 19.05, "N", .4) + '<!-- Nordpfeil -->')
    o.append(txt(0, 26.5, f'Netzgasse 31 · Grundrisse ({"möbliert" if moebliert else "unmöbliert"})', .5, fett=True)); o.append('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    if "--liste" in sys.argv:
        for r in RAEUME: print(f'{r[0]:<13} {r[1]:<25}{grund(r):6.1f} m²   Wohnfläche {wohn(r):5.1f} m²{"  (Nebenfläche)" if r[3] else ""}')
        print(f"Wohnfläche gesamt: {sum(wohn(r) for r in RAEUME):.1f} m²")
    elif "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for m, n in ((False, "Netzgasse_31_Grundrisse.svg"), (True, "Netzgasse_31_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, n), "w", encoding="utf-8").write(blatt(m)); print(n)
