#!/usr/bin/env python3
"""Grundriss Speicherufer 6, Neustadt: Dachgeschosswohnung, unmöbliert und möbliert.

Maßstab 1 : 50, 1 m = 30 px. Nullpunkt = Hausmitte, x nach Osten, y nach Süden zum Hof. Der Kanal liegt oben (Norden),
der Giebel ist wie im Stadtplan um 22 Grad nach Nordnordosten gedreht. Haus 6,5 x 13,5 m, Dach 52 Grad, Kniewand 1 m.
Die Treppe des Hauses läuft in beiden Geschossen an derselben Stelle und in dieselbe Richtung: Antritt hinten, Austritt vorn.

Aufruf:
  python3 Speicherufer_6_Grundrisse.py             beide Blätter (SVG neben dem Skript)
  python3 Speicherufer_6_Grundrisse.py --liste     alle Räume mit Grund- und Wohnfläche
  python3 Speicherufer_6_Grundrisse.py --pruefen   Möbel im Raum, Überschneidungen, Türaufschläge, Dachschräge, Fenster, freie Wege

Kein Zufall. Nur Python 3, keine weiteren Pakete."""
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", wand="#5c5442", raum="#fbf9f4", neben="#e4ded0",
         weg="#cbbfa2", rot="#8a1216", glas="#9fc3d9", gruen="#5f8a4a", gruen2="#8fa3bd")
AW, IW = 0.25, 0.1                     # Giebelwand Fachwerk, Innenwand
IX, IY = 2.95, 6.5                     # halbe lichte Innenmaße zwischen den Kniewänden und den Giebeln
NEIGUNG = math.tan(math.radians(52))
ZWEI = IX - 1.0 / NEIGUNG              # Abstand von der Mitte, in dem 2 m lichte Höhe erreicht sind
TREPPE = (1.1, 1.2, 0.9, 3.3)          # Lauf aus dem Obergeschoss, 16 Steigungen zu 18 cm, Auftritt 22 cm, Austritt vorn
G = "Dachgeschoss"

# Räume: Geschoss, Name, Rechtecke (x, y, b, h), Nebenfläche?, Abzug der Grundfläche in m²
RAEUME = [
    (G, "Wohnraum", [(-2.95, -6.5, 5.9, 7.0), (1.0, 0.5, 1.95, 0.6)], False, 0),
    (G, "Schlafplatz", [(-2.95, 0.5, 3.95, 2.7)], False, 0),
    (G, "Ankleide", [(-2.95, 3.3, 3.95, 1.3)], False, 0),
    (G, "Bad", [(-2.95, 4.7, 5.9, 1.8)], False, 0),
    (G, "Abseite", [(2.1, 1.2, 0.85, 3.4)], True, 0),
]
# Fenster: Geschoss, Rechteck in der Wand, Text, Brüstung
FENSTER = [
    (G, (-0.6, -6.75, 1.2, AW), "Ladeluke, Fenster bis zum Boden, Norden", 0.0),
    (G, (-1.85, -6.75, 0.65, AW), "kleines Giebelfenster links der Luke, Norden", 0.85),
    (G, (1.2, -6.75, 0.65, AW), "kleines Giebelfenster rechts der Luke, Norden", 0.85),
    (G, (-0.5, 6.5, 1.0, AW), "Badfenster im hinteren Giebel, Süden", 0.95),
]
# Dachfenster: Rechteck im Grundriss, Text (Unterkante 1,2 m über dem Boden)
DACHFENSTER = [
    ((-2.75, -3.5, 0.75, 0.9), "Dachfenster über der Küchenzeile, Westen"),
    ((-2.75, 1.55, 0.75, 0.9), "Dachfenster über dem Bett, Westen"),
    ((2.0, -2.35, 0.75, 0.9), "Dachfenster am Küchentisch, Osten"),
]
# Türen: Geschoss, Band (x, y), Richtung des Blatts geschlossen (dx, dy), Richtung offen (ox, oy), Breite, Wandstärke, von, nach, außen?
TUEREN = [
    (G, (1.15, 1.1), (1, 0), (0, -1), 0.8, IW, "Wohnraum", "Treppe, Wohnungstür", True),
    (G, (2.75, 1.1), (-1, 0), (0, -1), 0.6, IW, "Wohnraum", "Abseite", False),
    (G, (0.05, 4.7), (1, 0), (0, 1), 0.8, IW, "Bad", "Ankleide", False),
]
DURCHGANG = [((0.05, 3.2, 0.85, IW), "Durchgang ohne Tür zwischen Schlafplatz und Ankleide")]
# Möbel: Raum, Beschriftung, x, y, b, h, Höhe, Art ("kueche", "baum", "wand" = hängt oben oder an der Wand, sonst "platz"), wie in Kapitel 4 beschrieben
MOEBEL = [
    ("Wohnraum", "", -2.95, -3.75, 0.6, 1.1, 0.9, "kueche"),
    ("Wohnraum", "Spüle", -2.95, -2.65, 0.6, 0.8, 0.9, "kueche"),
    ("Wohnraum", "Platte", -2.95, -1.85, 0.6, 0.7, 0.9, "kueche"),
    ("Wohnraum", "Herd", -2.95, -1.15, 0.6, 0.9, 0.9, "kueche"),
    ("Wohnraum", "Kühl- schrank", -2.3, -0.15, 0.6, 0.6, 1.8, "kueche"),
    ("Wohnraum", "Küchentisch", 0.1, -2.6, 0.8, 1.6, 0.75, "platz"),
    ("Wohnraum", "Stuhl", -0.34, -2.35, 0.42, 0.42, 0.9, "platz"), ("Wohnraum", "Stuhl", -0.34, -1.65, 0.42, 0.42, 0.9, "platz"),
    ("Wohnraum", "Stuhl", 0.92, -2.35, 0.42, 0.42, 0.9, "platz"), ("Wohnraum", "Stuhl", 0.92, -1.65, 0.42, 0.42, 0.9, "platz"),
    ("Wohnraum", "Sofa", 1.35, -5.4, 0.9, 2.0, 0.85, "platz"),
    ("Wohnraum", "Koffer", 2.35, -5.1, 0.4, 1.2, 0.4, "platz"),
    ("Wohnraum", "Kiste", 0.25, -4.9, 0.5, 1.0, 0.45, "platz"),
    ("Wohnraum", "Sessel", -1.95, -5.5, 0.8, 0.8, 0.95, "platz"),
    ("Wohnraum", "Gitarre", 0.65, -6.47, 0.5, 0.35, 1.1, "platz"),
    ("Wohnraum", "Verstärker", 1.22, -6.47, 0.55, 0.3, 0.5, "platz"),
    ("Wohnraum", "Rennrad am Balken", -0.85, -6.3, 1.45, 0.45, 2.3, "wand"),
    ("Wohnraum", "Segeltuch für den Beamer", -2.1, -6.35, 0.06, 1.9, 2.0, "wand"),
    ("Wohnraum", "Baum", -1.5, -3.95, 1.4, 1.4, 2.0, "baum"),
    ("Wohnraum", "Garderobe", 2.5, -1.1, 0.4, 1.2, 1.0, "platz"),
    ("Schlafplatz", "Bücherregal", -2.1, 0.5, 2.0, 0.35, 2.0, "platz"),
    ("Schlafplatz", "Bett 1,6 m", -2.85, 1.2, 2.0, 1.6, 0.5, "platz"),
    ("Schlafplatz", "Bücher", -0.8, 0.85, 0.4, 0.3, 0.6, "platz"),
    ("Ankleide", "Kleiderstange", -2.1, 3.3, 1.9, 0.5, 1.8, "platz"),
    ("Ankleide", "Schub- laden", -2.95, 3.3, 0.5, 1.3, 0.9, "platz"),
    ("Ankleide", "Spiegel", 0.94, 3.6, 0.06, 0.7, 1.8, "wand"),
    ("Bad", "Dusche", 0.95, 5.3, 1.2, 1.2, 2.0, "platz"),
    ("Bad", "Wasch- tisch", -1.3, 4.7, 0.8, 0.5, 0.85, "platz"),
    ("Bad", "WC", -1.45, 5.95, 0.4, 0.55, 0.8, "platz"),
    ("Bad", "Wasch- masch.", -2.95, 5.0, 0.6, 0.6, 0.85, "platz"),
]
ANTRITT = {"Wohnraum": [(0.0, -6.0, "Ladeluke"), (-1.9, -2.0, "Küchenzeile"), (0.95, -5.9, "Gitarre"), (0.5, 0.1, "Weg zum Schlafplatz")],
           "Schlafplatz": [(0.5, 0.95, "Weg zum Wohnraum"), (0.47, 2.75, "Durchgang zur Ankleide")],
           "Ankleide": [(0.47, 3.75, "Durchgang zum Schlafplatz")], "Bad": [(-0.5, 6.0, "Badfenster"), (0.5, 5.8, "Dusche")]}
BETT = {"Schlafplatz": [(-0.4, 2.0, "Fußende Bett")]}

# ------------------------------------------------------------------------------------------------ Flächen
GESCHOSS = {n: g for g, n, *_ in RAEUME}
RECHTE = {n: r for _, n, r, *_ in RAEUME}
def hoehe(x): return 1.0 + (IX - abs(x)) * NEIGUNG
def grund(r): return sum(b * h for _, _, b, h in r[2]) - r[4]
def niedrig(q):   # Fläche unter 2 m lichter Höhe
    x, _, b, h = q
    return (max(0, min(x + b, -ZWEI) - x) + max(0, x + b - max(x, ZWEI))) * h
def wohn(r): return 0.0 if r[3] else grund(r) - sum(niedrig(q) for q in r[2]) / 2   # unter 2 m zählt die Hälfte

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
    return h
def pruefe():
    f = []
    for m in MOEBEL:
        raum, n, x, y, b, h, ho, art = m; g = GESCHOSS[raum]
        n = n.replace("- ", "") or "Unterschrank"
        if not all(drin(px, py, RECHTE[raum]) for px in (x, x + b) for py in (y, y + h)): f.append(f"{raum}: {n} ragt aus dem Raum")
        if min(hoehe(x), hoehe(x + b)) < ho: f.append(f"{raum}: {n} ({ho} m) steht unter {min(hoehe(x), hoehe(x + b)):.2f} m Schräge")
        if art == "wand": continue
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
            if a[0] == b[0] and any(math.dist(p, q) < .04 for p in bogen(a) for q in bogen(b)): f.append(f"Aufschläge berühren sich: {a[6]} – {a[7]} / {b[6]} – {b[7]}")
    # freie Wege, 0,75 m breit
    gruppen = [[r] for r in RECHTE if r != "Abseite"]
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
        if art == "baum": o += [f'<circle cx="{x + b / 2:.2f}" cy="{y + h / 2:.2f}" r="{b / 2:.2f}" fill="{P["gruen"]}" stroke="{P["kontur"]}" stroke-width="0.025"/><!-- {raum}: Christbaum an Weihnachten, 3,4 m hoch, Durchmesser {de(b, 1)} m -->', txt(x + b / 2, y + h / 2 + .07, n, .24, "#fff")]; continue
        if art == "wand":
            o.append(re_((x, y, b, h), "none" if b > .1 else P["rot"], f"{raum}: {n}", 0.025, 'stroke-dasharray="0.1 0.06"' if b > .1 else ""))
            if b > .1: o.append(txt(x + b / 2, y + h / 2 + .05, n, .15))
            continue
        o.append(re_((x, y, b, h), P["gruen2"] if art == "kueche" else P["papier"], f"{raum}: {n.replace('- ', '') or 'Unterschrank'}, {de(b, 2)} x {de(h, 2)} m", 0.025))
        if not n: continue
        hochkant = h > b * 1.15 and len(n) > 3; l = h if hochkant else b
        gr = min(0.2, 0.92 * l / (0.52 * len(n)))
        if "- " in n:
            a, c = n.split("- "); gr = min(.17, .9 * b / (.52 * (max(len(a), len(c)) + 1))); o += [txt(x + b / 2, y + h / 2 - gr * .15, a + "-", gr), txt(x + b / 2, y + h / 2 + gr * .95, c, gr)]
        elif hochkant: o.append(txt(x + b / 2 + gr * .33, y + h / 2, n, gr, dreh=-90))
        else: o.append(txt(x + b * (.72 if n.startswith("Bett") else .5), y + h / 2 + gr * .33, n, gr))   # Schrift neben dem Dachfenster
    return o
LAGE = {  # Raumname und Fläche: unmöbliert, möbliert (x, y, Größe)
    "Wohnraum": ((0, -3.0, .42), (-0.6, -0.6, .32)), "Schlafplatz": ((-0.9, 1.9, .34), (0.1, 1.75, .25)), "Ankleide": ((-1.1, 3.95, .28), (-1.3, 4.12, .22)),
    "Bad": ((-1.2, 5.55, .34), (-0.6, 5.55, .26))}
def namen(moebliert):
    o = []
    for r in RAEUME:
        if r[1] == "Abseite":
            o += [txt(2.6, 2.9, f"Abseite {de(grund(r))} m²", .22, P["schrift2"], dreh=-90)]; continue
        x, y, gr = LAGE[r[1]][moebliert]
        o += [txt(x, y, r[1], gr, fett=True), txt(x, y + gr * 1.1, de(grund(r)) + " m²", gr * .85, P["schrift2"])]
    return o
def treppe():
    x, y, b, h = TREPPE; o = [re_(TREPPE, P["weg"], "Treppe des Hauses aus dem Obergeschoss, 16 Steigungen", 0.03)]
    for i in range(1, 15): o.append(f'<path d="M{x} {y + i * h / 15:.2f} H{x + b:.2f}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
    cx = x + b / 2
    o.append(f'<path d="M{cx:.2f} {y + h - .1:.2f} V{y + .1:.2f} m-.12 .22 l.12 -.22 l.12 .22" fill="none" stroke="{P["rot"]}" stroke-width="0.04"/><!-- Lauflinie aufwärts -->')
    return o
def geschoss(moebliert):
    o = [re_((-0.09, -7.75, 0.18, 1.0), P["wand"], "Kranbalken über der Ladeluke"),
         re_((-3.25, -6.75, 6.5, 13.5), P["wand"], "Haus 6,5 x 13,5 m, Dachgeschoss mit Kniewänden", 0)]
    for r in RAEUME:
        for q in r[2]: o.append(re_(q, P["neben"] if r[3] else P["raum"], f"{r[1]}, {de(grund(r))} m²", 0))
    o += treppe()
    for q, t in DURCHGANG: o.append(re_(q, P["raum"], t, 0))
    for q, t in FENSTER_ALLE(): o.append(re_(q, P["glas"], t))
    for t in TUEREN: o += tuer(t)
    if moebliert: o += moebel(G)
    for q, t in DACHFENSTER: o.append(f'<rect x="{q[0]}" y="{q[1]}" width="{q[2]}" height="{q[3]}" fill="{P["glas"]}" fill-opacity="{0.15 if moebliert else 0.45}" stroke="{P["kontur"]}" stroke-width="0.03" stroke-dasharray="0.12 0.08"/><!-- {t} -->')
    for s, (a, e) in ((-1, (-6.5, 0.5)), (-1, (0.5, 3.2)), (-1, (3.3, 4.6)), (-1, (4.7, 6.5)), (1, (-6.5, 1.1)), (1, (4.7, 6.5))):
        o.append(f'<path d="M{s * ZWEI:.2f} {a} V{e}" stroke="{P["schrift2"]}" stroke-width="0.03" stroke-dasharray="0.18 0.12"/><!-- 2,0 m lichte Höhe -->')
    if not moebliert: o.append(f'<path d="M-2.95 0.5 H1" stroke="{P["schrift2"]}" stroke-width="0.03" stroke-dasharray="0.05 0.1"/><!-- offener Übergang zum Schlafplatz -->')
    o += [txt(0, -8.0, "Mühlkanal", .3, P["schrift2"]), txt(1.75, -7.0, "Ladeluke mit Kranbalken", .22, P["schrift2"]), txt(0, 7.15, "Hof", .3, P["schrift2"])]
    return o + namen(moebliert)
def FENSTER_ALLE(): return [(q, t) for _, q, t, _ in FENSTER]
def blatt(moebliert):
    X, Y, B, H = -4.3, -9.6, 13.0, 18.0
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X} {Y} {B} {H}" width="{B * 30:.0f}" height="{H * 30:.0f}">',
         '<!-- Grundriss Speicherufer 6, Dachgeschoss, Maßstab 1 : 50, 1 m = 30 px -->', f'<rect x="{X}" y="{Y}" width="{B}" height="{H}" fill="{P["papier"]}"/>',
         txt(-3.25, -8.8, "Speicherufer 6 · Dachgeschoss", .5, fett=True, anker="start")] + geschoss(moebliert)
    leg = [(P["wand"], "Wand"), (P["glas"], "Fenster, Dachfenster"), (P["weg"], "Treppe des Hauses"), (P["neben"], "Nebenfläche")]
    if moebliert: leg += [(P["papier"], "Möbel"), (P["gruen2"], "Küchenzeile"), (P["gruen"], "Baum an Weihnachten"), (P["rot"], "Segeltuch, Spiegel")]
    o.append(txt(4.1, -6.3, "Legende", .35, fett=True, anker="start"))
    for i, (c, s) in enumerate(leg):
        y = -5.9 + .6 * i
        o.append(f'<rect x="4.1" y="{y:.2f}" width="0.55" height="0.36" fill="{c}" stroke="{P["kontur"]}" stroke-width="0.03"/>'); o.append(txt(4.85, y + .29, s, .27, anker="start"))
    o += [txt(4.1, -0.6, "Gestrichelte Linie: 2 m Höhe", .25, P["schrift2"], anker="start"), txt(4.1, -0.25, "unter der Dachschräge", .25, P["schrift2"], anker="start")]
    o.append(f'<g transform="translate(5.0 2.0) rotate(-22)"><path d="M0 -.8 L.3 .4 L0 .2 L-.3 .4 Z" fill="{P["kontur"]}"/></g>' + txt(4.62, 0.95, "N", .4) + '<!-- Nordpfeil -->')
    for i in range(3): o.append(f'<rect x="{4.1 + i}" y="6.3" width="1" height="0.12" fill="{P["kontur"] if i % 2 == 0 else P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.02"/>')
    o += ['<!-- Maßstabsleiste 3 m -->', txt(5.6, 6.1, "3 m", .27), '</svg>']
    return "\n".join(o)

if __name__ == "__main__":
    if "--liste" in sys.argv:
        for r in RAEUME: print(f'{r[0]:<13} {r[1]:<25}{grund(r):6.1f} m²   Wohnfläche {wohn(r):5.1f} m²{"  (Nebenfläche)" if r[3] else ""}')
        print(f"Wohnfläche gesamt: {sum(wohn(r) for r in RAEUME):.1f} m²")
    elif "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for m, n in ((False, "Speicherufer_6_Grundrisse.svg"), (True, "Speicherufer_6_Grundrisse_moebliert.svg")):
            open(os.path.join(HIER, n), "w", encoding="utf-8").write(blatt(m)); print(n)
