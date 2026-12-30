#!/usr/bin/env python3
"""Grundrisse Haselweg 12, Unterstadt: Erdgeschoss, Obergeschoss, Dachgeschoss, Scheune unten und oben; unmöbliert und möbliert.

Maßstab 1 : 50, 1 m = 30 px. Achsen wie im Lageplan: Nullpunkt = Hausmitte, x nach Norden entlang des Haselwegs,
y nach Osten in den Hof. Die Straße liegt oben (Westen), Norden ist rechts, um 78 Grad gedreht wie im Lageplan.
Die Möbel stehen wie in Kapitel 4 des Hausbuchs beschrieben, der Baum wie im Advent.
Alle Geschosse haben denselben Nullpunkt; Treppen und Schornsteine liegen übereinander.

Aufruf:
  python3 Haselweg_12_Grundrisse.py             beide Blätter (SVG neben dem Skript)
  python3 Haselweg_12_Grundrisse.py --liste     alle Räume mit Grund- und Wohnfläche
  python3 Haselweg_12_Grundrisse.py --pruefen   Möbel im Raum, Überschneidungen, Türaufschläge, Dachschräge, Fenster, freie Wege

Kein Zufall. Nur Python 3, keine weiteren Pakete."""
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", wand="#5c5442", raum="#fbf9f4", neben="#e4ded0",
         weg="#cbbfa2", rot="#8a1216", glas="#9fc3d9", ziegel="#c07a52", gruen="#5f8a4a", gruen2="#8fa87a")
AW, IW, SW = 0.55, 0.1, 0.5            # Außenwand Bruchstein, Innenwand, Scheunenwand
IX, IY = 4.55, 2.6                     # halbe lichte Innenmaße des Hauses (außen 10,2 x 6,3 m)
DREMPEL = 1.65                         # Dachgeschoss: Kniewand bei 1 m lichter Höhe
KAMINE = [(-4.55, -0.6, 0.4, 1.2), (4.15, -0.6, 0.4, 1.2)]   # Schornsteine an beiden Giebeln, durch alle Geschosse
TREPPE = (-0.85, 0.7, 1.65, 1.9)       # halbgewendelt, je Geschoss 15 Steigungen zu 19 cm, Antritt rechts, Austritt links

# Räume: Geschoss, Name, Rechtecke (x, y, b, h), Nebenfläche?, Abzug der Grundfläche (Schornstein, Treppe) in m²
RAEUME = [
    ("Erdgeschoss", "Stube", [(-4.55, -2.6, 3.6, 5.2), (-3.3, -3.65, 1.6, 1.05)], False, 0.48),
    ("Erdgeschoss", "Wohnküche", [(0.9, -2.6, 3.65, 5.2)], False, 0.48),
    ("Erdgeschoss", "Diele", [(-0.85, -2.6, 1.65, 3.3)], False, 0),
    ("Erdgeschoss", "Kammer unter der Treppe", [(-0.85, 0.8, 0.8, 1.8)], True, 0),
    ("Obergeschoss", "Josefines Zimmer", [(-4.55, -2.6, 3.6, 5.2)], False, 0.48),
    ("Obergeschoss", "Joëlles Zimmer", [(1.4, -2.6, 3.15, 2.25), (0.9, -0.35, 3.65, 2.95)], False, 0.48),
    ("Obergeschoss", "Bad", [(-0.85, -2.6, 2.15, 2.15)], False, 0),
    ("Obergeschoss", "Flur", [(-0.85, -0.35, 1.65, 1.05)], False, 0),
    ("Dachgeschoss", "Schlafplatz", [(-4.55, -1.65, 3.6, 3.3)], False, 0.48),
    ("Dachgeschoss", "Speicher", [(-0.85, -1.65, 5.4, 3.3)], True, 0.48 + 1.65 * 0.95),
    ("Scheune unten", "Scheune", [(-2.6, 15.2, 6.1, 3.1)], True, 0),
    ("Scheune oben", "Scheunenwohnung", [(-2.6, 15.2, 6.1, 3.1)], True, 0),
]
# Fenster: Geschoss, Rechteck in der Wand, Text, Brüstung
FENSTER = [
    ("Erdgeschoss", (-3.3, -3.75, 1.6, 0.1), "Erkerfenster der Stube, Westen", 0.5),
    ("Erdgeschoss", (2.0, -3.15, 1.2, AW), "Straßenfenster der Wohnküche, Westen", 0.85),
    ("Erdgeschoss", (-5.1, 1.1, AW, 0.9), "Giebelfenster der Stube, Süden", 0.85),
    ("Erdgeschoss", (-3.3, 2.6, 1.2, AW), "Hoffenster der Stube, Osten", 0.85),
    ("Erdgeschoss", (2.7, 2.6, 1.2, AW), "Hoffenster der Wohnküche, Osten", 0.85),
    ("Obergeschoss", (-3.3, -3.15, 1.2, AW), "Straßenfenster Josefines Zimmer, Westen", 0.8),
    ("Obergeschoss", (-0.4, -3.15, 1.0, AW), "Badfenster, Westen", 0.9),
    ("Obergeschoss", (2.2, -3.15, 1.2, AW), "Straßenfenster Joëlles Zimmer, Westen", 0.8),
    ("Obergeschoss", (-5.1, 1.1, AW, 0.9), "Giebelfenster Josefines Zimmer zum Rosengarten, Süden", 0.85),
    ("Obergeschoss", (4.55, 1.1, AW, 0.9), "Giebelfenster Joëlles Zimmer, Norden", 0.8),
    ("Obergeschoss", (-3.3, 2.6, 1.2, AW), "Hoffenster Josefines Zimmer, Osten", 0.8),
    ("Obergeschoss", (-0.6, 2.6, 1.1, AW), "Hoffenster an der Treppe, Osten", 0.8),
    ("Obergeschoss", (2.6, 2.6, 1.2, AW), "Hoffenster Joëlles Zimmer, Osten", 0.8),
    ("Dachgeschoss", (-5.1, 0.7, AW, 0.5), "kleines Giebelfenster des Schlafplatzes, Süden", 0.6),
    ("Dachgeschoss", (4.55, 0.7, AW, 0.5), "kleines Giebelfenster des Speichers, Norden", 0.6),
    ("Scheune oben", (-0.3, 14.7, 1.2, SW), "alte Heuluke, heute Fenster, Westen", 0.8),
]
# Türen: Geschoss, Band (x, y), Richtung des Blatts geschlossen (dx, dy), Richtung offen (ox, oy), Breite, Wandstärke, von, nach, außen?
TUEREN = [
    ("Erdgeschoss", (-0.5, -2.6), (1, 0), (0, 1), 1.0, AW, "Diele", "Vorgarten", True),
    ("Erdgeschoss", (1.15, 2.6), (1, 0), (0, -1), 0.95, AW, "Wohnküche", "Hof", True),
    ("Erdgeschoss", (-0.95, -0.1), (0, -1), (-1, 0), 0.8, IW, "Stube", "Diele", False),
    ("Erdgeschoss", (0.9, -0.1), (0, -1), (1, 0), 0.8, IW, "Wohnküche", "Diele", False),
    ("Erdgeschoss", (-0.8, 0.7), (1, 0), (0, -1), 0.65, IW, "Kammer unter der Treppe", "Diele", False),
    ("Obergeschoss", (-0.95, 0.55), (0, -1), (-1, 0), 0.8, IW, "Josefines Zimmer", "Flur", False),
    ("Obergeschoss", (0.9, 0.55), (0, -1), (1, 0), 0.8, IW, "Joëlles Zimmer", "Flur", False),
    ("Obergeschoss", (-0.4, -0.45), (1, 0), (0, -1), 0.75, IW, "Bad", "Flur", False),
    ("Dachgeschoss", (-0.95, 0.3), (0, -1), (-1, 0), 0.75, IW, "Schlafplatz", "Speicher", False),
    ("Scheune unten", (-1.0, 14.7), (1, 0), (0, -1), 1.3, SW, "Scheune", "Hof, linker Flügel", True),
    ("Scheune unten", (1.6, 14.7), (-1, 0), (0, -1), 1.3, SW, "Scheune", "Hof, rechter Flügel", True),
    ("Scheune oben", (3.5, 17.75), (0, -1), (-1, 0), 0.75, SW, "Scheunenwohnung", "Außentreppe", True),
]
# Möbel: Raum, Beschriftung, x, y, b, h, Höhe, Art ("kueche", "bank", "auto", "baum", sonst "platz"), wie in Kapitel 4 des Hausbuchs beschrieben
MOEBEL = [
    ("Stube", "Bank im Erker", -3.3, -3.65, 1.6, 0.6, 0.45, "bank"),
    ("Stube", "Ofen", -4.1, -0.3, 0.55, 0.6, 1.2, "platz"),
    ("Stube", "Sofa", -3.7, 1.65, 2.0, 0.9, 0.85, "platz"),
    ("Stube", "Tisch", -3.2, 0.75, 1.0, 0.5, 0.45, "platz"),
    ("Stube", "Sessel", -1.75, -2.55, 0.75, 0.8, 1.1, "platz"),
    ("Stube", "Baum", -4.5, -2.55, 1.0, 1.0, 2.2, "baum"),
    ("Stube", "Romane", -1.3, 0.3, 0.35, 1.6, 1.9, "platz"),
    ("Wohnküche", "Herd", 3.5, -0.45, 0.65, 0.9, 0.9, "kueche"),
    ("Wohnküche", "Kühl- schrank", 3.95, -1.25, 0.6, 0.6, 1.8, "kueche"),
    ("Wohnküche", "Platte", 3.95, -2.6, 0.6, 1.35, 0.9, "kueche"),
    ("Wohnküche", "Spüle", 3.95, 0.65, 0.6, 0.9, 0.9, "kueche"),
    ("Wohnküche", "Wasch- masch.", 3.95, 1.55, 0.6, 0.6, 0.9, "kueche"),
    ("Wohnküche", "", 3.95, 2.15, 0.6, 0.45, 0.9, "kueche"),
    ("Wohnküche", "Bank", 1.45, -2.6, 1.9, 0.45, 0.45, "platz"),
    ("Wohnküche", "Küchentisch", 1.5, -2.1, 1.8, 0.8, 0.75, "platz"),
    ("Wohnküche", "Stuhl", 1.85, -1.25, 0.42, 0.42, 0.9, "platz"), ("Wohnküche", "Stuhl", 2.65, -1.25, 0.42, 0.42, 0.9, "platz"),
    ("Diele", "Garderobe", 0.5, -2.5, 0.3, 1.3, 1.8, "platz"),
    ("Wohnküche", "Buffet", 0.9, 0.15, 0.42, 1.3, 1.9, "platz"),
    ("Josefines Zimmer", "Bett 1,6 m", -3.6, -2.6, 1.6, 2.0, 0.5, "platz"),
    ("Josefines Zimmer", "Kommode", -4.55, 0.75, 0.5, 1.3, 0.95, "platz"),
    ("Josefines Zimmer", "Kleiderstange", -1.45, 0.7, 0.5, 1.85, 1.7, "platz"),
    ("Josefines Zimmer", "Bücher", -4.55, -2.55, 0.3, 1.2, 1.2, "platz"),
    ("Josefines Zimmer", "Schminktisch", -3.25, 2.1, 1.1, 0.5, 0.75, "platz"),
    ("Joëlles Zimmer", "Bett 1,8 m", 2.0, -2.6, 1.8, 2.0, 0.5, "platz"),
    ("Joëlles Zimmer", "Spiegelschrank", 0.9, 0.7, 0.6, 1.8, 2.0, "platz"),
    ("Joëlles Zimmer", "", 3.85, -2.6, 0.4, 0.4, 0.5, "platz"),
    ("Joëlles Zimmer", "Kommode", 2.6, 2.1, 1.2, 0.5, 0.85, "platz"),
    ("Joëlles Zimmer", "Sessel", 3.7, 0.8, 0.8, 0.8, 0.85, "platz"),
    ("Bad", "Badewanne", -0.3, -2.5, 1.5, 0.7, 0.6, "platz"),
    ("Bad", "Wasch- tisch", -0.85, -1.85, 0.42, 0.6, 0.85, "platz"),
    ("Bad", "WC", 0.75, -1.25, 0.55, 0.4, 0.8, "platz"),
    ("Schlafplatz", "Bett 1,4 m", -4.1, -1.65, 2.0, 1.4, 0.5, "platz"),
    ("Schlafplatz", "Hocker", -2.05, -1.6, 0.45, 0.45, 0.5, "platz"),
    ("Schlafplatz", "Truhe", -3.6, 1.15, 1.1, 0.45, 0.5, "platz"),
    ("Speicher", "Truhe", 1.3, -1.6, 1.1, 0.55, 0.6, "platz"), ("Speicher", "Truhe", 2.6, -1.6, 1.1, 0.55, 0.6, "platz"),
    ("Speicher", "Kisten", 1.4, 1.0, 1.6, 0.6, 0.9, "platz"),
    ("Scheune", "Opel Rocks", 0.1, 15.55, 1.39, 2.41, 1.53, "auto"),
    ("Scheune", "Werkbank", -2.6, 15.6, 0.6, 1.8, 0.9, "platz"),
    ("Scheune", "Futter", 2.7, 17.5, 0.8, 0.7, 1.0, "platz"),
    ("Scheunenwohnung", "Nähtisch", -0.25, 15.25, 1.1, 0.5, 0.75, "platz"),
    ("Scheunenwohnung", "Campingregal", -2.55, 17.75, 1.8, 0.5, 1.3, "platz"),
    ("Scheunenwohnung", "Liege", -2.55, 15.25, 1.8, 0.8, 0.45, "platz"),
    ("Scheunenwohnung", "Stoffe", 1.1, 15.25, 1.2, 0.4, 1.2, "platz"),
    ("Scheunenwohnung", "Tisch", -1.3, 16.6, 0.8, 0.8, 0.75, "platz"),
]
ANTRITT = {"Diele": [(0.4, 0.3, "Treppe")], "Flur": [(-0.45, 0.3, "Treppe von unten"), (0.4, 0.3, "Treppe zum Dachgeschoss")], "Speicher": [(-0.45, 0.3, "Treppe")]}
BETT = {"Josefines Zimmer": [(-1.6, -1.2, "Bettseite zur Tür")], "Joëlles Zimmer": [(1.8, 0.0, "Fußende Bett")], "Schlafplatz": [(-3.0, 0.25, "Bettseite")]}

# ------------------------------------------------------------------------------------------------ Flächen
GESCHOSS = {n: g for g, n, *_ in RAEUME}
RECHTE = {n: r for _, n, r, *_ in RAEUME}
def grund(r): return sum(b * h for _, _, b, h in r[2]) - r[4]
def wohn(r):
    if r[3]: return 0.0
    if r[0] != "Dachgeschoss": return grund(r)
    return grund(r) - sum(b * 2 * (DREMPEL - 0.65) for _, _, b, _ in r[2]) / 2   # unter 2 m lichter Höhe zählt die Hälfte
def hoehe(g, y): return 2.65 - abs(y) if g == "Dachgeschoss" else 2.95 - abs(y - 16.75) if g == "Scheune oben" else 2.5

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
    for k in KAMINE:
        if GESCHOSS[raum] in ("Erdgeschoss", "Obergeschoss", "Dachgeschoss") and any(im_rechteck(k[0] + .2, k[1] + .6, q) for q in RECHTE[raum]): h.append(("Schornstein", k))
    if raum == "Speicher": h.append(("Treppenloch", TREPPE))
    return h
def pruefe():
    f = []
    for m in MOEBEL:
        raum, n, x, y, b, h, ho, art = m; g = GESCHOSS[raum]
        n = n.replace("- ", "") or "Unterschrank"
        if not all(drin(px, py, RECHTE[raum]) for px in (x, x + b) for py in (y, y + h)): f.append(f"{raum}: {n} ragt aus dem Raum")
        if min(hoehe(g, y), hoehe(g, y + h)) < ho and not (n == "Nähtisch"): f.append(f"{raum}: {n} ({ho} m) steht unter {min(hoehe(g, y), hoehe(g, y + h)):.2f} m Schräge")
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
            if a[0] == b[0] and "Flügel" not in b[7] and any(math.dist(p, q) < .04 for p in bogen(a) for q in bogen(b)): f.append(f"Aufschläge berühren sich: {a[6]} – {a[7]} / {b[6]} – {b[7]}")
    # freie Wege, 0,75 m breit
    gruppen = [[r] for r in RECHTE if r != "Kammer unter der Treppe"]
    R, S = 0.37, 0.025
    for gr in gruppen:
        rs = [q for r in gr for q in RECHTE[r]]; h = [q for r in gr for _, q in hindernisse(r)]
        ziele = []
        for t in TUEREN:
            for r in gr:
                if r in (t[6], t[7]) and "rechter" not in t[7]:   # durch den rechten Torflügel fährt nur der Opel Rocks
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
    "Stube": ((-2.7, 0.1, .36), (-2.6, -0.9, .28)), "Wohnküche": ((2.6, -0.95, .34), (2.4, 0.75, .28)), "Diele": ((0, -0.95, .28), (0, -1.0, .24)),
    "Josefines Zimmer": ((-2.7, -0.9, .32), (-2.95, 0.5, .25)), "Joëlles Zimmer": ((2.9, -1.1, .32), (2.45, 0.95, .24)), "Bad": ((.25, -1.55, .3), (.2, -1.4, .2)),
    "Flur": ((-.02, -.02, .24), (-.02, -.02, .22)), "Schlafplatz": ((-2.7, 0.0, .3), (-2.6, 0.27, .25)), "Speicher": ((2.4, 0.0, .3), (2.4, 0.1, .26)),
    "Scheune": ((.4, 16.8, .32), (2.5, 16.6, .26)), "Scheunenwohnung": ((.4, 16.8, .32), (1.3, 16.7, .26))}
def namen(g, moebliert):
    o = []
    for r in RAEUME:
        if r[0] != g: continue
        if r[1].startswith("Kammer"):
            o += [txt(-1.0, 4.0, "Kammer unter der Treppe", .22), txt(-1.0, 4.27, de(grund(r)) + " m²", .19, P["schrift2"]), f'<path d="M-.5 3.78 V2.0" stroke="{P["rot"]}" stroke-width="0.02"/><!-- Hinweislinie zur Kammer -->']; continue
        x, y, gr = LAGE[r[1]][moebliert]
        o += [txt(x, y, r[1], gr, fett=True), txt(x, y + gr * 1.1, de(grund(r)) + " m²", gr * .85, P["schrift2"])]
    return o
def treppe(g):
    x, y, b, h = TREPPE; o = [re_(TREPPE, P["neben"] if g == "Dachgeschoss" else P["raum"], "Treppenloch" if g == "Dachgeschoss" else "Treppe, halbgewendelt, 15 Steigungen", 0.03)]
    cx, cy = x + b / 2, y + 1.0
    for i in range(5): o.append(f'<path d="M{x} {cy - i * .25:.2f} H{cx - .03:.2f} M{cx + .03:.2f} {cy - i * .25:.2f} H{x + b}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
    for w in (30, 60, 90, 120, 150):
        dx, dy = math.cos(math.radians(w)), math.sin(math.radians(w)); t = min((b / 2) / abs(dx) if abs(dx) > .01 else 9, .9 / dy)
        o.append(f'<path d="M{cx:.2f} {cy:.2f} L{cx + dx * t:.2f} {cy + dy * t:.2f}" stroke="{P["kontur"]}" stroke-width="0.02"/><!-- Wendelstufe -->')
    if g != "Dachgeschoss": o.append(f'<path d="M{cx + .41:.2f} {y:.2f} V{cy:.2f} A.41 .41 0 0 1 {cx - .41:.2f} {cy:.2f} V{y + .12:.2f} m-.09 .14 l.09 -.16 l.09 .16" fill="none" stroke="{P["rot"]}" stroke-width="0.035"/><!-- Lauflinie aufwärts -->')
    return o
def grundkoerper(g):
    o = []
    if g.startswith("Scheune"):
        o.append(re_((-3.1, 14.7, 7.1, 4.1), P["wand"], "Scheune 7,1 x 4,1 m, Bruchstein 0,5 m", 0))
        o.append(re_((4.0, 14.2, 1.0, 3.8), P["weg"], "steinerne Außentreppe, 13 Stufen, oben Podest"))
        for i in range(1, 13): o.append(f'<path d="M4 {14.2 + i * 2.8 / 12:.2f} H5" stroke="{P["kontur"]}" stroke-width="0.02"/>')
        return o
    if g == "Erdgeschoss":
        o.append(re_((-0.7, -3.95, 1.4, .8), P["weg"], "steinernes Vordach über der Haustür")); o.append(txt(0, -4.1, "Haustür", .22, P["schrift2"]))
        o.append(re_((-3.4, -3.75, 1.8, .6), P["papier"], "Erker 1,8 x 0,6 m, Holz")); o.append(txt(-2.5, -3.95, "Erker", .22, P["schrift2"]))
        o.append(re_((.9, 3.15, 1.45, .35), P["weg"], "Schwelle zum Hof")); o.append(txt(1.62, 3.8, "zum Hof", .22, P["schrift2"]))
    o.append(re_((-5.1, -3.15, 10.2, 6.3), P["wand"], "Wohnhaus 10,2 x 6,3 m, Bruchstein 0,55 m", 0))
    return o
def geschoss(g, moebliert):
    o = grundkoerper(g)
    if g == "Dachgeschoss": o.append(re_((-4.55, -2.6, 9.1, 5.2), P["neben"], "niedrige Abseiten hinter den Kniewänden", 0))
    for r in RAEUME:
        if r[0] != g: continue
        for q in r[2]: o.append(re_(q, P["neben"] if r[3] else P["raum"], f"{r[1]}, {de(grund(r))} m²", 0))
    if g == "Dachgeschoss":
        for s in (-1, 1):
            o.append(f'<path d="M-4.55 {s * (DREMPEL + .05)} H4.55" stroke="{P["wand"]}" stroke-width="0.1"/><!-- Kniewand, 1 m hoch -->')
        o.append(re_((-.95, -1.7, .1, 3.4), P["wand"], "Holzwand zwischen Schlafplatz und Speicher", 0))
    if g in ("Erdgeschoss", "Obergeschoss", "Dachgeschoss"):
        o += treppe(g)
        if g == "Erdgeschoss": o.append(f'<path d="M-.85 .75 H-.05 V2.6" fill="none" stroke="{P["wand"]}" stroke-width="0.1"/><!-- Wand der Kammer -->')
    if g == "Dachgeschoss":
        for s in (-1, 1): o.append(f'<path d="M-4.55 {s * .65} H{-.95 if s > 0 else 4.55}" stroke="{P["schrift2"]}" stroke-width="0.03" stroke-dasharray="0.18 0.12"/><!-- 2,0 m lichte Höhe -->')
    if g == "Scheune oben":
        for s in (-1, 1): o.append(f'<path d="M-2.6 {16.75 + s * .95} H3.5" stroke="{P["schrift2"]}" stroke-width="0.03" stroke-dasharray="0.18 0.12"/><!-- 2,0 m lichte Höhe -->')
    for g2, q, t, _ in FENSTER:
        if g2 == g: o.append(re_(q, P["glas"], t))
    for t in TUEREN:
        if t[0] == g: o += tuer(t)
    if moebliert: o += moebel(g)
    if not g.startswith("Scheune"):
        for k in KAMINE: o.append(re_(k, P["ziegel"], "Schornstein am Giebel, in allen Geschossen an derselben Stelle"))
    return o + namen(g, moebliert)
def blatt(moebliert):
    X, Y, B, H = -6, -6.2, 23.4, 26.4
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X} {Y} {B} {H}" width="{B * 30:.0f}" height="{H * 30:.0f}">',
         '<!-- Grundrisse Haselweg 12, Maßstab 1 : 50, 1 m = 30 px -->', f'<rect x="{X}" y="{Y}" width="{B}" height="{H}" fill="{P["papier"]}"/>']
    for g, dx, dy, tx, ty, s in (("Erdgeschoss", 0, 0, 0, -4.9, "Erdgeschoss"), ("Obergeschoss", 11.4, 0, 0, -3.6, "Obergeschoss"), ("Dachgeschoss", 0, 9.4, 0, -3.6, "Dachgeschoss"),
                                 ("Scheune unten", 10.9, -7.4, .45, 13.0, "Scheune, unten"), ("Scheune oben", 10.9, -.6, .45, 13.8, "Scheune, oben")):
        o.append(f'<g transform="translate({dx} {dy})"><!-- {s} -->'); o.append(txt(tx, ty, s, .45, fett=True)); o += geschoss(g, moebliert); o.append('</g>')
    leg = [(P["wand"], "Wand"), (P["glas"], "Fenster"), (P["ziegel"], "Schornstein"), (P["weg"], "Außentür, Vordach, Außentreppe"), (P["neben"], "Nebenfläche")]
    if moebliert: leg += [(P["papier"], "Möbel"), (P["gruen2"], "Küchenzeile"), (P["gruen"], "Baum im Advent")]
    o.append(txt(-5.1, 14.3, "Legende", .35, fett=True, anker="start"))
    for i, (c, s) in enumerate(leg):
        x, y = -5.1 + 5.6 * (i // 4), 14.7 + .6 * (i % 4)
        o.append(f'<rect x="{x}" y="{y:.2f}" width="0.55" height="0.36" fill="{c}" stroke="{P["kontur"]}" stroke-width="0.03"/>'); o.append(txt(x + .75, y + .29, s, .27, anker="start"))
    o.append(txt(-5.1, 17.4, "Gestrichelt: 2 m lichte Höhe unter der Dachschräge", .25, P["schrift2"], anker="start"))
    o.append(f'<rect x="-5.1" y="18.3" width="5" height="0.12" fill="{P["kontur"]}"/><!-- Maßstabsleiste 5 m -->'); o.append(txt(-2.6, 18.15, "5 m", .27))
    o.append(f'<g transform="translate(2.6 18.2) rotate(78)"><path d="M0 -.8 L.3 .4 L0 .2 L-.3 .4 Z" fill="{P["kontur"]}"/></g>' + txt(3.75, 18.1, "N", .4) + '<!-- Nordpfeil -->')
    o.append(txt(5.7, 19.7, f'Haselweg 12 · Grundrisse ({"möbliert" if moebliert else "unmöbliert"})', .55, fett=True)); o.append('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    if "--liste" in sys.argv:
        for r in RAEUME: print(f'{r[0]:<13} {r[1]:<25}{grund(r):6.1f} m²   Wohnfläche {wohn(r):5.1f} m²{"  (Nebenfläche)" if r[3] else ""}')
        print(f"Wohnfläche gesamt: {sum(wohn(r) for r in RAEUME):.1f} m²")
    elif "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for m, n in ((False, "Haselweg_12_Grundrisse.svg"), (True, "Haselweg_12_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, n), "w", encoding="utf-8").write(blatt(m)); print(n)
