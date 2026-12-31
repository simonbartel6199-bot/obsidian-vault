#!/usr/bin/env python3
"""Grundriss Ghislainestraße 23, Gartenfeld: Dachgeschosswohnung an der Straßenecke, unmöbliert und möbliert.

Maßstab 1 : 50, 1 m = 45 px. Nullpunkt = nordwestliche Hausecke, x nach Osten zur Greenwoodstraße, y nach Süden. Die Ghislainestraße
liegt oben (Norden). Haus 15 x 14,5 m, Dach 45 Grad, Kniewand 0,9 m, Decke 2,7 m. Im Westen und Süden stehen die Nachbarhäuser.

Aufruf:
  python3 Ghislainestraße_23_Grundrisse.py             beide Blätter (SVG neben dem Skript)
  python3 Ghislainestraße_23_Grundrisse.py --liste     alle Räume mit Grund- und Wohnfläche
  python3 Ghislainestraße_23_Grundrisse.py --pruefen   Möbel im Raum, Überschneidungen, Türaufschläge, Dachschräge, freie Wege

Kein Zufall. Nur Python 3, keine weiteren Pakete."""
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", wand="#5c5442", raum="#fbf9f4", neben="#e4ded0",
         weg="#cbbfa2", rot="#8a1216", glas="#9fc3d9", gruen="#5f8a4a", gruen2="#8fa3bd")
IW = 0.1
NORD, OST = 0.4, 14.6                  # Innenseiten der Kniewände
TURM = (13.9, 1.1, 1.6, 1.9)           # Mitte, Innen- und Außenradius
GIEBEL = (6.9, 10.2)                    # Breite des Ziergiebels innen: hier steht die Wand senkrecht
G = "Dachgeschoss"

# Räume: Name, Rechtecke (x, y, b, h); das Turmrund gehört zu Éliannes Zimmer
RAEUME = [
    ("Flur", [(6.9, 3.9, 3.3, 1.0), (9.1, 4.9, 1.1, 3.5)]),
    ("Küche", [(6.9, 0.4, 3.3, 3.4)]),
    ("Éliannes Zimmer", [(10.3, 0.4, 4.3, 4.5)]),
    ("Mathys' Zimmer", [(4.5, 0.4, 2.3, 4.5)]),
    ("Wohnzimmer", [(10.3, 5.1, 4.3, 2.4)]),
    ("Bad", [(10.3, 7.6, 4.3, 1.6)]),
]
BALKON = (7.35, -1.1, 2.4, 1.1)
TREPPE = (5.0, 5.0, 4.0, 4.6)          # Treppenhaus mit Absatz im Norden, die letzten 18 Stufen laufen um den Schacht
SCHACHT = (6.4, 6.75, 1.2, 1.2)
# Fenster: Rechteck in der Wand, Text
FENSTER = [((9.4, 0.0, 0.55, 0.4), "Seitenfenster im Ziergiebel, Norden"), ((7.15, 0.0, 0.55, 0.4), "Seitenfenster im Ziergiebel, Norden"),
           ((8.05, 0.0, 1.0, 0.4), "Balkontür im Ziergiebel, Norden")]
# Gauben und Dachfenster: Rechteck im Grundriss, Text, Gaube?
DACH = [((5.0, 0.4, 1.3, 1.1), "Gaube, Norden", True), ((10.9, 0.4, 1.3, 1.1), "Gaube, Norden", True),
        ((13.5, 3.1, 1.1, 1.3), "Gaube, Osten", True), ((13.5, 5.7, 1.1, 1.3), "Gaube, Osten", True),
        ((13.55, 7.75, 0.8, 0.8), "Dachfenster über der Sitzwanne, Osten", False)]
TURMFENSTER = (-90, -45, 0)            # Richtung in Grad, 0 = Osten
# Türen: Angel (x, y), Blatt geschlossen (dx, dy), offen (ox, oy), Breite, Wandstärke, von, nach, außen?
TUEREN = [
    ((9.1, 5.2), (0, 1), (1, 0), 0.9, IW, "Flur", "Treppenhaus, Wohnungstür", True),
    ((8.1, 3.8), (1, 0), (0, -1), 0.8, IW, "Küche", "Flur", False),
    ((10.3, 4.8), (0, -1), (1, 0), 0.8, IW, "Éliannes Zimmer", "Flur", False),
    ((6.8, 4.8), (0, -1), (-1, 0), 0.8, IW, "Mathys' Zimmer", "Flur", False),
    ((10.3, 6.4), (0, 1), (1, 0), 0.8, IW, "Wohnzimmer", "Flur", False),
    ((10.3, 7.65), (0, 1), (1, 0), 0.7, IW, "Bad", "Flur", False),
    ((5.0, 5.2), (0, 1), (-1, 0), 0.9, IW, "zweite Wohnung", "Treppenhaus", True),
]
# Möbel: Raum, Beschriftung, x, y, b, h, Höhe, Art ("kueche", "platz", "baum"; "wand" = hängt an der Wand und verstellt keinen Weg)
MOEBEL = [
    ("Flur", "Schuhe", 9.1, 6.4, 0.2, 1.2, 1.1, "platz"),
    ("Küche", "Büfett", 6.9, 0.55, 0.55, 1.0, 1.9, "kueche"), ("Küche", "Spüle", 6.9, 1.55, 0.6, 1.0, 0.9, "kueche"), ("Küche", "Herd", 6.9, 2.55, 0.6, 0.6, 0.9, "kueche"),
    ("Küche", "Kühl- schrank", 6.9, 3.15, 0.65, 0.65, 1.5, "kueche"),
    ("Küche", "Küchentisch", 9.4, 1.1, 0.8, 1.3, 0.75, "platz"),
    ("Küche", "Hocker", 8.95, 1.2, 0.4, 0.4, 0.8, "platz"), ("Küche", "Stuhl", 8.95, 1.85, 0.4, 0.4, 0.9, "platz"),
    ("Küche", "Stuhl", 9.6, 0.62, 0.42, 0.42, 0.9, "platz"), ("Küche", "Schemel", 9.65, 2.45, 0.35, 0.35, 0.3, "platz"),
    ("Éliannes Zimmer", "Stange, Punkte", 10.3, 1.25, 0.55, 1.8, 1.7, "platz"),
    ("Éliannes Zimmer", "Schrank", 10.3, 3.1, 0.6, 0.85, 1.9, "platz"),
    ("Éliannes Zimmer", "Stange, Schwarz", 11.7, 4.35, 1.8, 0.55, 1.7, "platz"),
    ("Éliannes Zimmer", "Bett 1,6 m", 12.5, 1.95, 2.0, 1.6, 0.5, "platz"),
    ("Éliannes Zimmer", "Nachttisch", 14.1, 3.6, 0.45, 0.4, 0.5, "platz"),
    ("Éliannes Zimmer", "Lampe", 10.95, 0.5, 0.35, 0.35, 1.7, "platz"),
    ("Éliannes Zimmer", "Sessel", 11.35, 0.5, 0.7, 0.7, 0.8, "platz"),
    ("Éliannes Zimmer", "Tisch", 12.1, 0.5, 0.65, 0.4, 0.45, "platz"),
    ("Éliannes Zimmer", "Mikrofon", 12.97, -0.08, 0.38, 0.3, 0.3, "platz"),
    ("Éliannes Zimmer", "Frisier- kommode", 13.4, -0.15, 1.0, 0.45, 0.75, "platz"),
    ("Éliannes Zimmer", "Baum", 14.3, 0.75, 1.0, 1.0, 2.3, "baum"),
    ("Mathys' Zimmer", "Bett 0,9 m", 4.5, 1.1, 0.9, 2.0, 0.5, "platz"),
    ("Mathys' Zimmer", "Bass", 4.5, 3.15, 0.4, 0.3, 1.2, "platz"),
    ("Mathys' Zimmer", "Schreibtisch", 5.5, 0.45, 1.2, 0.6, 0.75, "platz"),
    ("Mathys' Zimmer", "Schrank", 6.3, 2.3, 0.5, 1.0, 1.9, "platz"),
    ("Wohnzimmer", "Samtsofa", 11.3, 6.5, 2.6, 1.0, 0.85, "platz"),
    ("Wohnzimmer", "Plattenwand", 10.4, 5.1, 2.2, 0.35, 2.0, "platz"),
    ("Wohnzimmer", "Verstärker", 12.7, 5.1, 0.6, 0.35, 0.6, "platz"),
    ("Wohnzimmer", "Mikrofon", 13.5, 5.15, 0.4, 0.4, 1.5, "platz"),
    ("Wohnzimmer", "Teppiche", 11.3, 7.44, 2.0, 0.06, 1.6, "wand"), ("Wohnzimmer", "Teppich", 10.3, 5.5, 0.06, 0.8, 1.6, "wand"),
    ("Bad", "Waschtisch", 11.4, 8.7, 0.8, 0.5, 0.85, "platz"),
    ("Bad", "WC", 12.6, 8.65, 0.4, 0.55, 0.8, "platz"),
    ("Bad", "Sitzwanne", 13.45, 7.65, 1.05, 0.7, 0.65, "platz"),
]
BALKONMOEBEL = [("Stuhl", 7.5, -0.85, 0.42, 0.42), ("Tisch", 8.05, -0.95, 0.4, 0.4), ("Stuhl", 9.15, -0.85, 0.42, 0.42)]
# Stellen, an die man mit 0,75 m Breite kommen muss
ANTRITT = {"Flur": [(9.7, 7.9, "Ende des Flurs")], "Küche": [(8.5, 0.85, "Balkontür"), (7.95, 2.2, "Küchenzeile")], "Éliannes Zimmer": [(13.5, 0.95, "Turm"), (12.0, 2.8, "Bett"), (11.3, 2.2, "Kleiderstange"), (12.6, 3.95, "Kleiderstange Süd")],
           "Mathys' Zimmer": [(5.8, 1.5, "Schreibtisch"), (5.8, 2.8, "Bett")], "Wohnzimmer": [(12.6, 6.05, "Sofa"), (13.2, 6.0, "Mikrofon")], "Bad": [(11.8, 8.25, "Waschtisch"), (12.9, 8.1, "Wanne")]}

# ------------------------------------------------------------------------------------------------ Flächen
RECHTE = dict(RAEUME)
def im_turm(x, y, r=TURM[2]): return math.hypot(x - TURM[0], y - TURM[1]) <= r + 1e-6
def drin(x, y, raum): return any(a - 1e-6 <= x <= a + b + 1e-6 and c - 1e-6 <= y <= c + h + 1e-6 for a, c, b, h in RECHTE[raum]) or (raum == "Éliannes Zimmer" and im_turm(x, y))
def hoehe(x, y):
    if im_turm(x, y) or (GIEBEL[0] - .01 <= x <= GIEBEL[1] + .01 and y < 3.9): return 2.7
    return min(2.7, 0.9 + max(0, min(y - NORD, OST - x)))
def raster(raum, s=0.02):
    q = RECHTE[raum]; x0, x1 = min(a for a, *_ in q), max(max(a + b for a, _, b, _ in q), TURM[0] + TURM[2] if raum == "Éliannes Zimmer" else 0)
    y0, y1 = min(c for _, c, _, _ in q) - (1 if raum == "Éliannes Zimmer" else 0), max(c + h for _, c, _, h in q)
    for i in range(round((x1 - x0) / s)):
        for j in range(round((y1 - y0) / s)):
            p = x0 + (i + .5) * s, y0 + (j + .5) * s
            if drin(*p, raum): yield p
_F = {}
def flaechen(raum):
    if raum not in _F:
        g = w = 0
        for p in raster(raum): h = hoehe(*p); g += 1; w += 1 if h >= 2 else .5 if h >= 1 else 0
        _F[raum] = (g * 4e-4, w * 4e-4)
    return _F[raum]

# ------------------------------------------------------------------------------------------------ Prüfung
def abstand(x, y, q): return math.hypot(max(q[0] - x, 0, x - q[0] - q[2]), max(q[1] - y, 0, y - q[1] - q[3]))
def bogen(t):
    (hx, hy), (dx, dy), (ox, oy), w = t[:4]
    return [(hx + r * (dx * math.cos(a) + ox * math.sin(a)), hy + r * (dy * math.cos(a) + oy * math.sin(a)))
            for r in [w * i / 12 for i in range(1, 13)] for a in [math.pi / 2 * j / 12 for j in range(13)]]
def moeb(raum): return [(m[1], tuple(m[2:6])) for m in MOEBEL if m[0] == raum and m[7] != "wand"]
def pruefe():
    f = []
    for raum, n, x, y, b, h, ho, art in MOEBEL:
        ecken = [(px, py) for px in (x, x + b) for py in (y, y + h)]
        if not all(drin(*e, raum) for e in ecken): f.append(f"{raum}: {n} ragt aus dem Raum")
        gaube = any(q[0] - .01 <= px <= q[0] + q[2] + .01 and q[1] - .01 <= py <= q[1] + q[3] + .01 for q, _, g in DACH if g for px, py in ecken)
        if not gaube and min(hoehe(*e) for e in ecken) < ho: f.append(f"{raum}: {n} ({ho} m) steht unter {min(hoehe(*e) for e in ecken):.2f} m Schräge")
    for raum in RECHTE:
        h = moeb(raum)
        for i in range(len(h)):
            for j in range(i + 1, len(h)):
                a, b = h[i][1], h[j][1]
                if a[0] < b[0] + b[2] - .01 and b[0] < a[0] + a[2] - .01 and a[1] < b[1] + b[3] - .01 and b[1] < a[1] + a[3] - .01: f.append(f"{raum}: {h[i][0]} / {h[j][0]} überschneiden sich")
        for t in TUEREN:
            for n, q in h:
                if any(abstand(px, py, q) == 0 for px, py in bogen(t)): f.append(f"{raum}: {n} im Aufschlag der Tür {t[5]} – {t[6]}")
    for i, a in enumerate(TUEREN):
        for b in TUEREN[i + 1:]:
            if any(math.dist(p, q) < .04 for p in bogen(a) for q in bogen(b)): f.append(f"Aufschläge berühren sich: {a[5]} – {a[6]} / {b[5]} – {b[6]}")
    R, S = 0.37, 0.05
    kreis = [(R * math.cos(k * math.pi / 8), R * math.sin(k * math.pi / 8)) for k in range(16)]
    for raum in RECHTE:
        h = [q for _, q in moeb(raum)]; ziele = []
        for t in TUEREN:
            if raum in (t[5], t[6]):
                mx, my = t[0][0] + t[1][0] * t[3] / 2, t[0][1] + t[1][1] * t[3] / 2
                for s in (1, -1):
                    p = mx + s * t[2][0] * (R + .1 + (t[4] if s < 0 else 0)), my + s * t[2][1] * (R + .1 + (t[4] if s < 0 else 0))
                    if drin(*p, raum): ziele.append((*p, f"Tür {t[5]} – {t[6]}"))
        ziele += ANTRITT.get(raum, [])
        c = {}
        def frei(i, j):
            if (i, j) not in c:
                x, y = i * S, j * S
                c[i, j] = all(drin(x + a, y + b, raum) for a, b in kreis) and all(abstand(x, y, q) >= R for q in h) and hoehe(x, y) >= 1.6
            return c[i, j]
        start = []
        for zx, zy, n in ziele:
            k = [(i, j) for i in range(round(zx / S) - 4, round(zx / S) + 5) for j in range(round(zy / S) - 4, round(zy / S) + 5) if frei(i, j)]
            if not k: f.append(f"{raum}: kein freier Platz vor: {n}")
            else: start.append((k, n))
        if len(start) < 2: continue
        st = [start[0][0][0]]; seen = set(st)
        while st:
            i, j = st.pop()
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q not in seen and frei(*q): seen.add(q); st.append(q)
        f += [f"{raum}: kein Weg von 0,75 m zwischen {start[0][1]} und {n}" for k, n in start[1:] if not any(p in seen for p in k)]
    return f

# ------------------------------------------------------------------------------------------------ Zeichnung
def de(z, n=1): return f"{z:.{n}f}".replace(".", ",")
def txt(x, y, s, gr=0.3, farbe=None, fett=False, dreh=0, anker="middle"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="Georgia, serif" font-size="{gr:.2f}" text-anchor="{anker}" fill="{farbe or P["schrift"]}"'
            + (' font-weight="bold"' if fett else "") + (f' transform="rotate({dreh} {x:.2f} {y:.2f})"' if dreh else "") + f'>{s}</text>')
def re_(q, fill, k, sw=0.03, extra=""):
    return f'<rect x="{q[0]:.2f}" y="{q[1]:.2f}" width="{q[2]:.2f}" height="{q[3]:.2f}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->'
def tuer(t):
    (hx, hy), (dx, dy), (ox, oy), w, d = t[:5]
    ax, ay = min(hx, hx + dx * w), min(hy, hy + dy * w)
    q = (ax, hy - d if oy > 0 else hy, w, d) if dx else (hx - d if ox > 0 else hx, ay, d, w)
    return [re_(q, P["weg"] if t[7] else P["raum"], f"Türöffnung {t[5]} – {t[6]}, {de(w, 2)} m", 0),
            f'<path d="M{hx:.2f} {hy:.2f} L{hx + ox * w:.2f} {hy + oy * w:.2f} A{w} {w} 0 0 {1 if dx * oy - dy * ox < 0 else 0} {hx + dx * w:.2f} {hy + dy * w:.2f}" fill="none" stroke="{P["rot"] if t[7] else P["kontur"]}" stroke-width="0.035"/><!-- Tür {t[5]} – {t[6]} mit Aufschlag -->']
def treppenhaus():
    x, y, b, h = TREPPE; o = [re_(TREPPE, P["weg"], "Treppenhaus mit Absatz")]
    A, ab = 1.0, 1.3                   # Laufbreite, Tiefe des Absatzes
    k = f'stroke="{P["kontur"]}" stroke-width="0.02"'
    for i in range(7): yy = y + ab + i * .383; o += [f'<path d="M{x} {yy:.2f} h{A}" {k}/>', f'<path d="M{x + b - A} {yy:.2f} h{A}" {k}/>']
    for i in range(5): o.append(f'<path d="M{x + A + i * .5:.2f} {y + h - A} v{A}" {k}/>')
    o.append(re_((x + A, y + ab, b - 2 * A, h - A - ab), P["neben"], "Treppenauge unter dem Glasdach"))
    o += [re_(SCHACHT, P["papier"], "Schacht des Gitteraufzugs, endet im dritten Obergeschoss", 0.04, 'stroke-dasharray="0.08 0.05"'), txt(7.0, 7.32, "Aufzug", .22), txt(7.0, 7.58, "bis 3. OG", .19, P["schrift2"])]
    o.append(f'<path d="M{x + A / 2} {y + ab + .1} V{y + h - A / 2} H{x + b - A / 2} V{y + ab + .1} m-.12 .22 l.12 -.22 l.12 .22" fill="none" stroke="{P["rot"]}" stroke-width="0.04"/><!-- Lauflinie aufwärts -->')
    return o + [txt(7.0, 5.8, "Treppenabsatz", .26)]
def moebel():
    o = []
    for raum, n, x, y, b, h, ho, art in MOEBEL + [("Balkon", *m, 0.9, "platz") for m in BALKONMOEBEL]:
        k = f"{raum}: {n.replace('- ', '')}, {de(b, 2)} x {de(h, 2)} m"
        if art == "wand": o.append(re_((x, y, b, h), P["rot"], k + ", an der Wand", 0)); continue
        if art == "baum": o.append(f'<circle cx="{x + b / 2:.2f}" cy="{y + h / 2:.2f}" r="{b / 2:.2f}" fill="{P["gruen"]}" fill-opacity="0.55" stroke="{P["kontur"]}" stroke-width="0.025"/><!-- {k}, im Advent -->')
        else: o.append(re_((x, y, b, h), P["gruen2"] if art == "kueche" else P["papier"], k, 0.025))
        zeilen = [z + ("-" if i < n.count("- ") else "") for i, z in enumerate(n.split("- "))]; lang = max(map(len, zeilen))
        hoch = h > b * 1.15 and len(n) > 3; gr = min(0.2, 0.9 * (h if hoch else b) / (0.52 * lang))
        for i, z in enumerate(zeilen):
            v = (i - (len(zeilen) - 1) / 2) * gr * 1.1 + gr * .33
            o.append(txt(x + b / 2 + v, y + h / 2, z, gr, dreh=-90) if hoch else txt(x + b / 2, y + h / 2 + v, z, gr))
    return o
LAGE = {"Flur": ((8.35, 4.42, .28), (8.35, 4.42, .25)), "Küche": ((8.55, 2.0, .36), (8.2, 2.65, .27)), "Éliannes Zimmer": ((12.1, 2.6, .34), (11.68, 1.72, .18)),
        "Mathys' Zimmer": ((5.65, 2.6, .23), (5.65, 3.75, .21)), "Wohnzimmer": ((12.1, 6.2, .32), (12.0, 5.95, .26)), "Bad": ((12.1, 8.35, .36), (12.3, 8.1, .26))}
def geschoss(m):
    X, Y, RI, RA = TURM
    o = [re_((0, 0, 15, 14.5), P["wand"], "Haus 15 x 14,5 m, Dachgeschoss", 0), f'<circle cx="{X}" cy="{Y}" r="{RA}" fill="{P["wand"]}"/><!-- Eckturm, Außenwand -->',
         re_(BALKON, P["neben"], "Balkon auf dem Erker, 2,4 x 1,1 m"),
         f'<path d="M0.3 0.4 H4.4 V5 H4.9 V9.7 H9.1 V8.5 H10.2 V9.3 H14.6 V14.2 H0.3 Z" fill="{P["neben"]}"/><!-- zweite Dachwohnung, nicht Teil dieses Plans -->']
    for n, rs in RAEUME: o += [re_(q, P["raum"], f"{n}, {de(flaechen(n)[0])} m²", 0) for q in rs]
    o.append(f'<circle cx="{X}" cy="{Y}" r="{RI}" fill="{P["raum"]}"/><!-- Turmrund, Teil von Éliannes Zimmer -->')
    o += treppenhaus()
    o += [re_(q, P["glas"], t) for q, t in FENSTER]
    for g in TURMFENSTER:
        a, r = math.radians(g), (RI + RA) / 2; c, s = X + r * math.cos(a), Y + r * math.sin(a)
        o.append(f'<rect x="{c - .15:.3f}" y="{s - .4:.3f}" width="0.3" height="0.8" transform="rotate({g} {c:.3f} {s:.3f})" fill="{P["glas"]}" stroke="{P["kontur"]}" stroke-width="0.03"/><!-- Turmfenster -->')
    for t in TUEREN: o += tuer(t)
    if m: o += moebel()
    for q, t, g in DACH: o.append(f'<rect x="{q[0]}" y="{q[1]}" width="{q[2]}" height="{q[3]}" fill="{P["glas"]}" fill-opacity="{.15 if m else .4}" stroke="{P["kontur"]}" stroke-width="0.03" stroke-dasharray="0.12 0.08"/><!-- {t} -->')
    for d in ("M4.5 1.5 H6.8", "M10.3 1.5 H12.35", "M13.5 2.7 V4.9", "M13.5 5.1 V7.5", "M13.5 7.6 V9.2"): o.append(f'<path d="{d}" stroke="{P["schrift2"]}" stroke-width="0.03" stroke-dasharray="0.18 0.12" fill="none"/><!-- 2,0 m lichte Höhe -->')
    o += [*([txt(8.55, -1.25, f"Balkon {de(BALKON[2] * BALKON[3])} m²", .24)] if m else [txt(8.55, -.62, "Balkon", .26), txt(8.55, -.3, f"{de(BALKON[2] * BALKON[3])} m²", .22, P["schrift2"])]), txt(3.0, -.55, "Ghislainestraße", .34, P["schrift2"]), txt(16.0, 7.2, "Greenwoodstraße", .34, P["schrift2"], dreh=90),
          txt(5.6, 12.1, "zweite Dachwohnung", .36, P["schrift2"]), txt(7.5, 14.95, "Nachbarhaus", .28, P["schrift2"]), txt(-.35, 7.2, "Nachbarhaus", .28, P["schrift2"], dreh=-90), txt(14.75, -1.05, "Turm", .26, P["schrift2"], anker="start")]
    for n, _ in RAEUME:
        x, y, gr = LAGE[n][m]; f = de(flaechen(n)[0]) + " m²"
        o += [txt(x, y + .08, f"{n} {f}", gr, fett=True)] if n == "Flur" else [txt(x, y, n, gr, fett=True), txt(x, y + gr * 1.1, f, gr * .85, P["schrift2"])]
    return o
def blatt(m):
    X, Y, B, H = -1.0, -3.0, 22.6, 18.4
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X} {Y} {B} {H}" width="{B * 45:.0f}" height="{H * 45:.0f}">', '<!-- Grundriss Ghislainestraße 23, Dachgeschoss, Maßstab 1 : 50, 1 m = 45 px -->',
         f'<rect x="{X}" y="{Y}" width="{B}" height="{H}" fill="{P["papier"]}"/>', txt(0, -2.2, "Ghislainestraße 23 · Dachgeschoss", .55, fett=True, anker="start")] + geschoss(m)
    leg = [(P["wand"], "Wand"), (P["glas"], "Fenster, Gaube"), (P["weg"], "Treppenhaus"), (P["neben"], "zweite Wohnung, Balkon")] + ([(P["papier"], "Möbel"), (P["gruen2"], "Küche"), (P["rot"], "Wandteppich"), (P["gruen"], "Baum im Advent")] if m else [])
    o.append(txt(17.0, 1.0, "Legende", .38, fett=True, anker="start"))
    for i, (c, s) in enumerate(leg):
        y = 1.4 + .6 * i
        o += [f'<rect x="17.0" y="{y:.2f}" width="0.55" height="0.36" fill="{c}" stroke="{P["kontur"]}" stroke-width="0.03"/>', txt(17.75, y + .29, s, .28, anker="start")]
    o += [txt(17.0, 6.7, "Gestrichelte Linie: 2 m Höhe", .26, P["schrift2"], anker="start"), txt(17.0, 7.05, "unter der Dachschräge", .26, P["schrift2"], anker="start"),
          f'<path d="M18 8.4 l.3 1.2 l-.3 -.2 l-.3 .2 Z" fill="{P["kontur"]}"/><!-- Nordpfeil -->', txt(18, 8.2, "N", .4)]
    o += [f'<rect x="{17 + i}" y="11" width="1" height="0.12" fill="{P["kontur"] if i % 2 == 0 else P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.02"/>' for i in range(3)]
    return "\n".join(o + ['<!-- Maßstabsleiste 3 m -->', txt(18.5, 10.8, "3 m", .28), '</svg>'])

if __name__ == "__main__":
    if "--liste" in sys.argv:
        for n, _ in RAEUME: print(f"{G:<13} {n:<25}{flaechen(n)[0]:6.1f} m²   Wohnfläche {flaechen(n)[1]:5.1f} m²")
        print(f"{G:<13} {'Balkon':<25}{BALKON[2] * BALKON[3]:6.1f} m²   (Nebenfläche)")
        print(f"Wohnfläche gesamt: {sum(flaechen(n)[1] for n, _ in RAEUME):.1f} m²")
    elif "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for m, n in ((False, "Ghislainestraße_23_Grundrisse.svg"), (True, "Ghislainestraße_23_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, n), "w", encoding="utf-8").write(blatt(m)); print(n)
