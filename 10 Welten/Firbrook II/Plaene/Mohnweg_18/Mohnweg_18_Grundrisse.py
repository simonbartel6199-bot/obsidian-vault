#!/usr/bin/env python3
"""Grundrisse Mohnweg 18, Kirchacker: Erdgeschoss mit Wintergarten, Obergeschoss, Schuppen; unmöbliert und möbliert.

Maßstab 1 : 50, 1 m = 30 px. Achsen wie im Lageplan: Nullpunkt = Hausmitte, x nach Südosten entlang des Mohnwegs,
y nach Südwesten in den Garten. Die Straße liegt oben (Nordosten), Norden ist um 33 Grad nach links gedreht.
Alle Geschosse haben denselben Nullpunkt; Treppe und Schornstein liegen übereinander.

Die Möbel stehen wie in Kapitel 4 des Hausbuchs beschrieben, Baum und Krippe wie im Advent.

Aufruf:
  python3 Mohnweg_18_Grundrisse.py             beide Blätter (SVG neben dem Skript)
  python3 Mohnweg_18_Grundrisse.py --liste     alle Räume mit Grund- und Wohnfläche
  python3 Mohnweg_18_Grundrisse.py --pruefen   Möbel im Raum, Überschneidungen, Türaufschläge, Dachschräge, Fenster, freie Wege

Kein Zufall. Nur Python 3, keine weiteren Pakete."""
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", wand="#5c5442", raum="#fbf9f4", neben="#e4ded0",
         weg="#cbbfa2", rot="#8a1216", glas="#9fc3d9", ziegel="#c07a52", gruen="#5f8a4a", gruen2="#8fa87a")
AW, IW = 0.2, 0.1                      # Außenwand (Holz, gedämmt), Innenwand
IX, IY = 3.95, 2.95                    # halbe lichte Innenmaße des Hauses (außen 8,3 x 6,3 m)
KNIE, STEIG = 1.4, 0.78                # Obergeschoss: lichte Höhe an der Traufwand, Dachneigung 38 Grad (tan)
Y2M = IY - (2.0 - KNIE) / STEIG        # ab hier zum Rand unter 2 m licht
SCHORNSTEIN = (-1.4, -0.9, 0.6, 0.9)   # zwei Züge, geht durch beide Geschosse
TREPPE = (-0.7, -2.95, 1.65, 1.9)      # halbgewendelt, 15 Steigungen zu 18,7 cm, Laufbreite 0,8 m, Antritt rechts, Austritt links

# Räume: Geschoss, Name, Rechtecke (x, y, b, h), Nebenfläche?, Abzug der Grundfläche (Schornstein) in m²
RAEUME = [
    ("Erdgeschoss", "Wohnküche", [(-3.95, -1.05, 7.9, 4.0), (-3.95, -2.95, 3.15, 1.9)], False, 0.54),
    ("Erdgeschoss", "Diele", [(1.05, -2.95, 1.7, 1.9)], False, 0),
    ("Erdgeschoss", "Gäste-WC", [(2.85, -2.95, 1.1, 1.8)], False, 0),
    ("Erdgeschoss", "Kammer unter der Treppe", [(-0.7, -2.95, 0.75, 1.8)], True, 0),
    ("Obergeschoss", "Schlafzimmer", [(-3.95, -2.95, 3.15, 5.9)], False, 0.54),
    ("Obergeschoss", "Flur", [(-0.7, -1.05, 1.7, 4.0)], False, 0),
    ("Obergeschoss", "Bad", [(1.1, 0.05, 2.85, 2.9)], False, 0),
    ("Obergeschoss", "Kleines Zimmer", [(1.1, -2.95, 2.85, 2.9)], False, 0),
    ("Anbau", "Wintergarten", [(-9.5, -2.15, 5.35, 4.3)], True, 0),
    ("Schuppen", "Proberaum", [(-2.5, 17.7, 5.0, 3.1)], True, 0),
    ("Schuppen", "Lagerraum", [(-2.5, 20.9, 5.0, 1.1)], True, 0),
]
# Fenster: Geschoss, Rechteck in der Wand, Text, Brüstung
FENSTER = [
    ("Erdgeschoss", (-3.15, -3.15, 1.1, AW), "Straßenfenster der Wohnküche, Nordosten", 0.85),
    ("Erdgeschoss", (-0.65, -3.15, 0.5, AW), "schmales Fenster an der Treppe, Nordosten", 0.85),
    ("Erdgeschoss", (3.95, -2.2, AW, 1.0), "Fenster des Gäste-WC, Südosten", 0.85),
    ("Erdgeschoss", (3.95, 1.2, AW, 1.0), "Küchenfenster über der Spüle, Südosten", 0.85),
    ("Erdgeschoss", (2.1, 2.95, 1.2, AW), "Gartenfenster der Küche, Südwesten", 0.85),
    ("Erdgeschoss", (-3.5, 2.95, 1.0, AW), "Gartenfenster der Wohnseite, Südwesten", 0.85),
    ("Obergeschoss", (-4.15, -0.5, AW, 1.0), "Fenster des Schlafzimmers über dem Dach des Anbaus, Nordwesten", 1.2),
    ("Obergeschoss", (3.95, -1.3, AW, 0.9), "Fenster des Kleinen Zimmers, Südosten", 0.8),
    ("Obergeschoss", (3.95, 0.4, AW, 0.9), "Fenster des Bads, Südosten", 0.8),
]
# Türen: Geschoss, Band (x, y), Richtung des Blatts geschlossen (dx, dy), Richtung offen (ox, oy), Breite, Wandstärke, von, nach, außen?
TUEREN = [
    ("Erdgeschoss", (2.0, -2.95), (-1, 0), (0, 1), 1.0, AW, "Diele", "Veranda", True),
    ("Erdgeschoss", (2.75, -1.25), (0, -1), (-1, 0), 0.75, IW, "Diele", "Gäste-WC", False),
    ("Erdgeschoss", (0.0, -1.15), (-1, 0), (0, -1), 0.65, IW, "Kammer unter der Treppe", "Wohnküche", False),
    ("Erdgeschoss", (-0.85, 2.95), (1, 0), (0, -1), 0.85, AW, "Wohnküche", "Terrasse, linker Flügel", True),
    ("Erdgeschoss", (0.85, 2.95), (-1, 0), (0, -1), 0.85, AW, "Wohnküche", "Terrasse, rechter Flügel", True),
    ("Erdgeschoss", (-3.95, 2.05), (0, -1), (1, 0), 0.9, AW, "Wohnküche", "Wintergarten", False),
    ("Obergeschoss", (-0.8, 1.3), (0, -1), (-1, 0), 0.8, IW, "Schlafzimmer", "Flur", False),
    ("Obergeschoss", (1.1, 0.15), (0, 1), (1, 0), 0.8, IW, "Bad", "Flur", False),
    ("Obergeschoss", (1.1, -0.15), (0, -1), (1, 0), 0.8, IW, "Kleines Zimmer", "Flur", False),
    ("Schuppen", (0.6, 17.5), (-1, 0), (0, -1), 1.2, AW, "Proberaum", "Garten", True),
    ("Schuppen", (1.4, 22.2), (-1, 0), (0, 1), 0.9, AW, "Lagerraum", "Garten", True),
]
# Möbel: Raum, Beschriftung, x, y, b, h, Höhe, Art. "flach" = begehbar, "fest" = gemauert, "wand" = hängt an der Wand, "geraet" = steht auf der Arbeitsplatte, "kueche", "baum", sonst "platz"
# Fernseher 75 Zoll 1,668 x 0,968 x 0,075 m; Soundbar 1,222 x 0,095 x 0,17 m; Subwoofer 0,341 x 0,45 x 0,38 m; hintere Lautsprecher 0,111 x 0,16 x 0,118 m
MOEBEL = [
    ("Wohnküche", "Kamin", -1.55, -1.05, 0.15, 1.2, 1.2, "fest"),
    ("Wohnküche", "Holzofen", -0.72, -0.28, 0.5, 0.5, 1.0, "platz"),
    ("Wohnküche", "Steinplatte", -2.05, -1.05, 0.5, 1.2, 0, "flach"),
    ("Wohnküche", "Hundebett", -1.7, 0.3, 0.9, 0.7, 0.2, "platz"),
    ("Wohnküche", "Sofa", -3.95, -1.3, 0.9, 2.1, 0.85, "platz"),
    ("Wohnküche", "Tisch", -2.75, -0.95, 0.5, 1.0, 0.45, "platz"),
    ("Wohnküche", "Platten", -3.95, -2.95, 0.38, 0.8, 0.9, "platz"),
    ("Wohnküche", "Filme", -3.95, -2.12, 0.38, 0.8, 1.9, "platz"),
    ("Wohnküche", "Lowboard ", -1.2, -2.55, 0.4, 1.4, 0.45, "platz"),
    ("Wohnküche", "Subwoofer ", -1.18, -2.93, 0.38, 0.34, 0.45, "platz"),
    ("Wohnküche", "", -0.99, -2.51, 0.17, 1.22, 0.55, "wand"),
    ("Wohnküche", "", -0.875, -2.74, 0.075, 1.67, 1.65, "wand"),
    ("Wohnküche", "", -3.95, -1.2, 0.12, 0.11, 1.4, "wand"),
    ("Wohnküche", "", -3.95, 0.6, 0.12, 0.11, 1.4, "wand"),
    ("Wohnküche", "Truhe", -3.5, 2.55, 1.0, 0.4, 0.5, "platz"),
    ("Wohnküche", "Baum", -2.4, 2.02, 0.9, 0.9, 2.2, "baum"),
    ("Wohnküche", "Sessel", -2.9, -2.9, 0.8, 0.8, 0.8, "platz"),
    ("Wohnküche", "Kühl- schrank", 3.3, -1.05, 0.65, 0.6, 1.9, "kueche"),
    ("Wohnküche", "Herd", 3.3, 0.15, 0.65, 0.6, 0.9, "kueche"),
    ("Wohnküche", "", 3.3, -0.45, 0.65, 0.6, 0.9, "kueche"),
    ("Wohnküche", "Spüle", 3.3, 1.35, 0.65, 0.7, 0.9, "kueche"),
    ("Wohnküche", "", 3.3, 0.75, 0.65, 0.6, 0.9, "kueche"),
    ("Wohnküche", "Platte", 3.3, 2.05, 0.65, 0.9, 0.9, "kueche"),
    ("Wohnküche", "", 3.52, 2.64, 0.38, 0.29, 1.3, "geraet"),
    ("Wohnküche", "Küchentisch", 0.95, 0.75, 1.5, 0.85, 0.75, "platz"),
    ("Wohnküche", "Stuhl", 1.1, 0.3, 0.45, 0.45, 0.9, "platz"), ("Wohnküche", "Stuhl", 1.85, 0.3, 0.45, 0.45, 0.9, "platz"),
    ("Wohnküche", "Stuhl", 1.1, 1.6, 0.45, 0.45, 0.9, "platz"), ("Wohnküche", "Stuhl", 1.85, 1.6, 0.45, 0.45, 0.9, "platz"),
    ("Diele", "Garderobe", 2.4, -2.92, 0.35, 0.85, 1.9, "platz"),
    ("Gäste-WC", "WC", 3.2, -2.95, 0.4, 0.55, 0.8, "platz"),
    ("Gäste-WC", "", 3.65, -2.3, 0.3, 0.4, 0.85, "platz"),
    ("Schlafzimmer", "Bett 1,6 m", -3.95, 0.6, 2.0, 1.6, 0.5, "platz"),
    ("Schlafzimmer", "Schrank", -1.4, -2.1, 0.6, 1.2, 2.0, "platz"),
    ("Schlafzimmer", "Kommode", -3.3, -2.95, 1.2, 0.45, 0.9, "platz"),
    ("Bad", "Badewanne", 1.75, 2.2, 1.7, 0.75, 0.6, "platz"),
    ("Bad", "Dusche", 3.05, 1.3, 0.9, 0.85, 2.0, "platz"),
    ("Bad", "Waschtisch", 2.05, 0.05, 0.8, 0.5, 0.85, "platz"),
    ("Bad", "WC", 3.1, 0.05, 0.4, 0.6, 0.8, "platz"),
    ("Bad", "Wasch- masch.", 1.1, 1.05, 0.6, 0.6, 0.85, "platz"),
    ("Kleines Zimmer", "Schreibtisch", 3.2, -1.75, 0.75, 1.6, 0.75, "platz"),
    ("Kleines Zimmer", "Stuhl", 2.6, -1.2, 0.55, 0.55, 0.9, "platz"),
    ("Kleines Zimmer", "Regal", 1.1, -2.15, 0.35, 0.9, 1.9, "platz"),
    ("Kleines Zimmer", "Abstellen", 1.1, -2.95, 1.9, 0.6, 1.2, "platz"),
    ("Proberaum", "Schlagzeug", -2.4, 18.8, 2.1, 1.9, 1.5, "platz"),
    ("Proberaum", "Simulator", 1.3, 18.9, 1.1, 1.75, 1.3, "platz"),
    ("Proberaum", "Verstärker", 1.55, 17.75, 0.75, 0.4, 0.9, "platz"),
    ("Lagerraum", "Regal", -2.5, 20.95, 1.5, 0.7, 1.3, "platz"),
    ("Lagerraum", "Regal", 1.65, 20.95, 0.85, 0.4, 1.8, "platz"),
]
ANTRITT = {"Wohnküche": [(0.55, -0.6, "Treppe")], "Flur": [(-0.3, -0.6, "Treppe")]}
BETT = {"Schlafzimmer": [(-2.6, 0.2, "Bettseite zum Fenster"), (-2.6, 2.58, "Bettseite zur Schräge")]}
STUFEN_WG = (-4.99, 1.0, 0.84, 1.15)   # drei Stufen vom Haus hinunter in den Wintergarten

# ------------------------------------------------------------------------------------------------ Flächen
GESCHOSS = {n: g for g, n, *_ in RAEUME}
RECHTE = {n: r for _, n, r, *_ in RAEUME}
def grund(r): return sum(b * h for _, _, b, h in r[2]) - r[4]
def wohn(r):
    if r[3]: return 0.0
    f = grund(r)
    if r[0] == "Obergeschoss":       # unter 2 m lichter Höhe zählt die Hälfte
        for x, y, b, h in r[2]:
            f -= b * (max(0, min(y + h, IY) - max(y, Y2M)) + max(0, min(y + h, -Y2M) - max(y, -IY))) / 2
    return f
def hoehe(y): return KNIE + STEIG * (IY - abs(y))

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
    if raum in ("Wohnküche", "Schlafzimmer"): h.append(("Schornstein", SCHORNSTEIN))
    return h
def pruefe():
    f = []
    for m in MOEBEL:
        raum, n, x, y, b, h, ho, art = m; g = GESCHOSS[raum]
        n = n.replace("- ", "") or "Unterschrank"
        if not all(drin(px, py, RECHTE[raum]) for px in (x, x + b) for py in (y, y + h)): f.append(f"{raum}: {n} ragt aus dem Raum")
        if g == "Obergeschoss" and min(hoehe(y), hoehe(y + h)) < ho: f.append(f"{raum}: {n} ({ho} m) steht unter {min(hoehe(y), hoehe(y + h)):.2f} m Schräge")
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
            if GESCHOSS[raum] != t[0] and not (raum == "Wintergarten" and t[0] == "Erdgeschoss"): continue
            for n, q in hindernisse(raum):
                if any(im_rechteck(px, py, q, -.01) for px, py in pts): f.append(f"{raum}: {n} im Aufschlag der Tür {t[6]} – {t[7]}")
    for i, a in enumerate(TUEREN):
        for b in TUEREN[i + 1:]:
            if a[0] == b[0] and "Flügel" not in b[7] and any(math.dist(p, q) < .04 for p in bogen(a) for q in bogen(b)): f.append(f"Aufschläge berühren sich: {a[6]} – {a[7]} / {b[6]} – {b[7]}")
    # freie Wege, 0,75 m breit: Wohnküche und Diele sind offen verbunden
    gruppen = [["Wohnküche", "Diele"]] + [[r] for r in RECHTE if r not in ("Wohnküche", "Diele", "Kammer unter der Treppe", "Lagerraum")]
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
        def frei(x, y, _c={}):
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
    if t[0] == "Schuppen": s = -1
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
        if art == "fest": o.append(re_((x, y, b, h), P["ziegel"], f"{raum}: {n}, gemauert"))
        elif art == "wand": o.append(re_((x, y, b, h), P["kontur"], f"{raum}: Fernseher, Soundbar oder Lautsprecher, {de(b, 2)} x {de(h, 2)} m", 0))
        elif art == "geraet": o.append(re_((x, y, b, h), P["papier"], f"{raum}: Küchenmaschine auf der Arbeitsplatte, {de(b, 2)} x {de(h, 2)} m", 0.02))
        elif art == "baum": o.append(f'<circle cx="{x + b / 2:.2f}" cy="{y + h / 2:.2f}" r="{b / 2:.2f}" fill="{P["gruen"]}" stroke="{P["kontur"]}" stroke-width="0.025"/><!-- {raum}: Christbaum im Advent, Durchmesser {de(b, 1)} m -->')
        else: o.append(re_((x, y, b, h), P["gruen2"] if art == "kueche" else P["papier"], f"{raum}: {n.replace('- ', '') or 'Unterschrank mit Arbeitsplatte'}, {de(b, 2)} x {de(h, 2)} m", 0.025))
        if n and not n.endswith(" "):  # Leerzeichen am Ende: Beschriftung steht daneben
            hochkant = h > b * 1.15 and len(n) > 4; l = h if hochkant else b
            gr = min(0.2, 0.92 * l / (0.52 * len(n)))
            if "- " in n:
                a, c = n.split("- "); gr = min(.17, .9 * b / (.52 * (max(len(a), len(c)) + 1))); o += [txt(x + b / 2, y + h / 2 - gr * .15, a + "-", gr), txt(x + b / 2, y + h / 2 + gr * .95, c, gr)]
            elif hochkant: o.append(txt(x + b / 2 + gr * .33, y + h / 2, n, gr, dreh=-90))
            else: o.append(txt(x + b / 2, y + h / 2 + gr * .33, n, gr))
    if g == "Erdgeschoss": o += [txt(-1.32, -1.85, "Fernseher, Lowboard", .16, dreh=-90), txt(-1.26, -2.71, "Subwoofer", .13, anker="end")]
    return o
LAGE = {  # Raumname und Fläche: unmöbliert, möbliert (x, y, Größe)
    "Wohnküche": ((1.6, 1.0, .34), (-0.05, 2.0 - .32, .24)), "Diele": ((1.52, -1.45, .24), (1.52, -1.5, .22)), "Gäste-WC": ((3.4, -2.35, .2), (3.36, -1.7, .18)),
    "Kammer unter der Treppe": ((-.32, -2.45, .17), None), "Schlafzimmer": ((-2.7, -1.2, .32), (-2.55, -1.35, .26)), "Flur": ((.15, 1.4, .3), (.15, 1.5, .24)),
    "Bad": ((2.6, 1.75, .3), (2.35, 1.35, .24)), "Kleines Zimmer": ((2.6, -1.75, .28), (2.3, -1.95, .22)),
    "Wintergarten": ((-7.2, 0, .34), (-7.3, -.35, .26)), "Proberaum": ((.2, 19.5, .3), (.5, 19.9, .24)), "Lagerraum": ((0, 21.45, .26), (.2, 21.45, .22))}
def namen(g, moebliert):
    o = []
    for r in RAEUME:
        if r[0] != g: continue
        l = LAGE[r[1]][moebliert]
        if not l: continue
        x, y, gr = l
        if r[1].startswith("Kammer"):
            o += [txt(-1.6, -2.35, "Kammer unter", .2), txt(-1.6, -2.12, "der Treppe", .2), txt(-1.6, -1.87, de(grund(r)) + " m²", .18, P["schrift2"]), f'<path d="M-1 -2.1 L-.45 -1.35" stroke="{P["schrift2"]}" stroke-width="0.02"/><!-- Hinweislinie zur Kammer -->']; continue
        o += [txt(x, y, r[1], gr, fett=True), txt(x, y + gr * 1.15, de(grund(r)) + " m²", gr * .85, P["schrift2"])]
    return o
def treppe(oben):
    x, y, b, h = TREPPE; o = [re_(TREPPE, P["raum"] if not oben else P["neben"], "Treppe, halbgewendelt, 15 Steigungen" if not oben else "Treppenloch", 0.03)]
    cx, cy = x + b / 2, y + 0.9
    for i in range(5):
        yy = cy + i * 0.25
        o.append(f'<path d="M{x} {yy:.2f} H{cx - .03:.2f} M{cx + .03:.2f} {yy:.2f} H{x + b}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
    for w in (30, 60, 90, 120, 150):
        dx, dy = -math.cos(math.radians(w)), -math.sin(math.radians(w)); t = min((b / 2) / abs(dx) if abs(dx) > .01 else 9, .9 / abs(dy))
        o.append(f'<path d="M{cx:.2f} {cy:.2f} L{cx + dx * t:.2f} {cy + dy * t:.2f}" stroke="{P["kontur"]}" stroke-width="0.02"/><!-- Wendelstufe -->')
    o.append(f'<path d="M{cx + .41:.2f} {y + h:.2f} V{cy:.2f} A.41 .41 0 0 0 {cx - .41:.2f} {cy:.2f} V{y + h - .12:.2f} m-.09 -.14 l.09 .16 l.09 -.16" fill="none" stroke="{P["rot"]}" stroke-width="0.035"/><!-- Lauflinie aufwärts -->')
    return o
def grundkoerper(g):
    o = []
    if g == "Erdgeschoss":
        o.append(re_((-3, 3.15, 6, 1.5), P["weg"], "Terrasse 6 x 3,5 m, Anfang", 0)); o.append(txt(0, 4.35, "Terrasse", .24, P["schrift2"]))
        o.append(re_((-1.1, 3.15, 2.2, 0.6), P["papier"], "zwei Stufen zur Terrasse")); o.append(f'<path d="M-1.1 3.45 H1.1" stroke="{P["kontur"]}" stroke-width="0.02"/>')
        o.append(re_((-0.2, -4.75, 3.4, 1.6), P["neben"], "Veranda 3,4 x 1,6 m")); o.append(txt(1.35, -3.9, "Veranda", .24, P["schrift2"]))
        for i in range(3): o.append(re_((.8, -4.75 - .3 * (i + 1), 1.4, .3), P["weg"], "Stufe zur Veranda", 0.02))
        o.append(re_((-9.65, -2.3, 5.5, 4.6), P["wand"], "Anbau 5,5 x 4,6 m, Außenwände", 0)); o.append(re_(RECHTE["Wintergarten"][0], P["neben"], "Wintergarten", 0.03))
        for i in range(5):
            x = -4.23 - 1.068 * (i + 1); fertig = i < 2
            o.append(re_((x + .08, 2.15, .908, .15), P["glas"] if fertig else P["papier"], f"Feld {i + 1} vom Haus aus, {'verglast' if fertig else 'noch nicht verglast'}", 0.03, "" if fertig else 'stroke-dasharray="0.1 0.07"'))
        o.append(re_((-8.25, -2.3, 2.1, .15), P["weg"], "altes Stalltor, zweiflügelig, quer geteilt")); 
        for s, hx in ((1, -8.25), (-1, -6.15)): o.append(f'<path d="M{hx} -2.3 V-3.35 A1.05 1.05 0 0 {1 if s > 0 else 0} -7.2 -2.3" fill="none" stroke="{P["rot"]}" stroke-width="0.035"/><!-- Torflügel nach außen -->')
        o.append(txt(-7.2, -1.85, "altes Stalltor", .2, P["schrift2"]))
        x, y, b, h = STUFEN_WG
        o.append(re_(STUFEN_WG, P["raum"], "drei Stufen vom Haus in den Wintergarten"))
        for i in (1, 2): o.append(f'<path d="M{x + .28 * i:.2f} {y} v{h}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
    if g == "Schuppen": o.append(re_((-2.7, 17.5, 5.4, 4.7), P["wand"], "Schuppen 5,4 x 4,7 m, gedämmte Wände", 0))
    else: o.append(re_((-4.15, -3.15, 8.3, 6.3), P["wand"], "Wohnhaus 8,3 x 6,3 m, Außenwände Holz 0,2 m", 0))
    return o
def geschoss(g, moebliert):
    o = grundkoerper(g)
    for r in RAEUME:
        if r[0] != g: continue
        for q in r[2]: o.append(re_(q, P["neben"] if r[3] else P["raum"], f"{r[1]}, {de(grund(r))} m²", 0))
    if g == "Erdgeschoss":
        o += [f'<rect x="-3.93" y="-1.1" width="3.1" height="0.1" fill="{P["raum"]}"/>', f'<rect x="1.07" y="-1.1" width="1.66" height="0.1" fill="{P["raum"]}"/><!-- offener Durchgang Diele – Wohnküche -->']
        o += treppe(False); o.append(re_((.95, -2.95, .1, 1.9), P["wand"], "Wand zwischen Treppe und Diele", 0))
        o.append(f'<path d="M-.7 -1.1 H.05" stroke="{P["wand"]}" stroke-width="0.1"/><!-- Wand der Kammer -->')
    if g == "Obergeschoss":
        o += treppe(True)
        for s in (-1, 1): o.append(f'<path d="M{-IX} {s * Y2M:.2f} H{IX}" stroke="{P["schrift2"]}" stroke-width="0.03" stroke-dasharray="0.18 0.12"/><!-- 2,0 m lichte Höhe, an der Traufwand 1,4 m -->')
        o.append(txt(-3.9, -Y2M + .2, "2 m licht", .15, P["schrift2"], anker="start"))
    for g2, q, t, _ in FENSTER:
        if g2 == g: o.append(re_(q, P["glas"], t))
    for t in TUEREN:
        if t[0] == g: o += tuer(t)
    if moebliert: o += moebel("Anbau") if g == "Erdgeschoss" else []; o += moebel(g)
    if g in ("Erdgeschoss", "Obergeschoss"): o.append(re_(SCHORNSTEIN, P["ziegel"], "Schornstein mit zwei Zügen, in beiden Geschossen an derselben Stelle"))
    if g == "Erdgeschoss" and not moebliert: o.append(re_((-1.55, -1.05, .15, 1.2), P["ziegel"], "Kamin zur Wohnseite"))
    return o + namen(g, moebliert) + (namen("Anbau", moebliert) if g == "Erdgeschoss" else [])
def blatt(moebliert):
    X, Y, B, H = -10.6, -7.6, 27.2, 22.2
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X} {Y} {B} {H}" width="{B * 30:.0f}" height="{H * 30:.0f}">',
         '<!-- Grundrisse Mohnweg 18, Maßstab 1 : 50, 1 m = 30 px -->', f'<rect x="{X}" y="{Y}" width="{B}" height="{H}" fill="{P["papier"]}"/>']
    for g, dx, dy, tx, ty, s in (("Erdgeschoss", 0, 0, -3, -6.1, "Erdgeschoss mit Wintergarten"), ("Obergeschoss", 11, 0, 0, -3.6, "Obergeschoss"), ("Schuppen", -6.7, -10.6, 0, 17.0, "Schuppen im Garten")):
        o.append(f'<g transform="translate({dx} {dy})"><!-- {s} -->'); o.append(txt(tx, ty if g != "Schuppen" else 16.1, s, .45, fett=True)); o += geschoss(g, moebliert); o.append('</g>')
    leg = [(P["wand"], "Wand"), (P["glas"], "Fenster, Glas"), (P["ziegel"], "Schornstein, Kamin"), (P["weg"], "Außentür, Stufen, Terrasse"), (P["neben"], "Nebenfläche")]
    if moebliert: leg += [(P["papier"], "Möbel"), (P["gruen2"], "Küchenzeile"), (P["gruen"], "Baum im Advent"), (P["kontur"], "Fernseher, Lautsprecher")]
    o.append(txt(1, 6.4, "Legende", .35, fett=True, anker="start"))
    for i, (c, s) in enumerate(leg):
        x, y = 1 + 5.4 * (i // 4), 6.9 + .6 * (i % 4)
        o.append(f'<rect x="{x}" y="{y}" width="0.55" height="0.36" fill="{c}" stroke="{P["kontur"]}" stroke-width="0.03"/>'); o.append(txt(x + .75, y + .29, s, .27, anker="start"))
    o.append(txt(1, 9.9, "Gestrichelte Linie im Obergeschoss: 2 m lichte Höhe unter der Dachschräge", .25, P["schrift2"], anker="start"))
    o.append(f'<rect x="1" y="11.3" width="5" height="0.12" fill="{P["kontur"]}"/><!-- Maßstabsleiste 5 m -->'); o.append(txt(3.5, 11.15, "5 m", .27))
    o.append(f'<g transform="translate(8.5 12) rotate(-33)"><path d="M0 -.8 L.3 .4 L0 .2 L-.3 .4 Z" fill="{P["kontur"]}"/><text x="0" y="-.95" font-family="Georgia, serif" font-size=".4" text-anchor="middle" fill="{P["schrift"]}">N</text></g><!-- Nordpfeil -->')
    o.append(txt(3, 13.9, f'Mohnweg 18 · Grundrisse ({"möbliert" if moebliert else "unmöbliert"})', .55, fett=True)); o.append('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    if "--liste" in sys.argv:
        for r in RAEUME: print(f'{r[0]:<13} {r[1]:<25}{grund(r):6.1f} m²   Wohnfläche {wohn(r):5.1f} m²{"  (Nebenfläche)" if r[3] else ""}')
        print(f"Wohnfläche gesamt: {sum(wohn(r) for r in RAEUME):.1f} m²")
    elif "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for m, n in ((False, "Mohnweg_18_Grundrisse.svg"), (True, "Mohnweg_18_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, n), "w", encoding="utf-8").write(blatt(m)); print(n)
