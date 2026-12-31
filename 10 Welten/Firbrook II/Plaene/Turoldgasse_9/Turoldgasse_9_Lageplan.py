#!/usr/bin/env python3
"""Lageplan (1 : 200, 1 m = 10 px) und möblierter Garten (1 : 100, 1 m = 20 px) von Turoldgasse 9, Gassen, Neelville.
Hausachsen: Nullpunkt = Hausmitte im Stadtplan (13428,8 / 22364), x nach Nordosten entlang der Turoldgasse,
y nach Südosten zur Gasse. Die Gasse liegt unten, Norden zeigt nach rechts oben (53 Grad).
Haus und Stadel nach Lage und Größe wie im Stadtplan; Grenzen, Zufahrt, Stellplatz, Wege, Beete und Bäume neu.
Aufruf: python3 Turoldgasse_9_Lageplan.py            ->  Turoldgasse_9_Lageplan.svg und Turoldgasse_9_Garten.svg neben dem Skript
        python3 Turoldgasse_9_Lageplan.py --pruefen  ->  Überschneidungen, Grenzen, Kronen, Schleppkurve des Shelby, Gartenmöbel, Rennstrecke
Kein Zufall."""
import math, os, sys
# Palette (Leitfaden Pläne): Grün #5f8a4a · helles Grün #8fa87a · Kontur #2a2622 · Schrift #1a1a1a / #5a584f
# Papier #f4f1ea · Weg #cbbfa2 · Bau #5c5442 · Akzent Rot #8a1216 · Ziegel hell #c07a52 · Wasser #2f6b9e
P = dict(gruen="#5f8a4a", hgruen="#8fa87a", kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f",
         papier="#f4f1ea", rot="#8a1216", weg="#cbbfa2", bau="#5c5442", ziegel="#c07a52", wasser="#2f6b9e")
X0, X1, Y0, Y1 = -11.0, 11.0, -28.75, 11.25        # Grundstück 22 x 40 m = 880 m²
HB, HT = 10.3, 8.8                                  # Haus: Giebelseite, Tiefe
SX, SY, SB, ST = -1.1, -22.7, 6.4, 4.2              # Stadel, Tor in der südwestlichen Schmalseite
TOR = 3.0                                           # Breite des Tors
SPUR, RADIUS = -9.0, 4.4                            # Zufahrt: Mittellinie; Bogen der Hinterachse zum Tor
BAEUME = [("Apfel", 3.2, -11.0, 2.9), ("Zwetschge", 8.2, -14.6, 2.3), ("Birne", 8.2, -25.0, 2.4), ("Mirabelle", -3.4, -26.2, 1.9)]
TEILE = [("Haus", -HB / 2, -HT / 2, HB, HT), ("Stadel", SX, SY, SB, ST), ("Holzlege", 5.15, -3.0, .9, 4.5), ("Tonnen", 5.3, 2.0, .6, 2.0),
         ("Prius", 7.1, -.9, 1.78, 4.60), ("Bank", 1.3, 4.4, 1.8, .5), ("Terrasse", -1.8, -7.4, 6.6, 3.0)]

# Garten: gemähter Pfad in der Form des Glenhaven Ring (Mittellinie aus dem Stadtplan, 1 : 120, gedreht), Möbel, Zuber, Reifenstapel
RING = [(9.93, -14.03), (9.98, -13.62), (10.02, -13.21), (10.06, -12.79), (10.10, -12.38), (10.13, -11.96), (10.16, -11.55), (10.19, -11.13), (10.20, -10.71), (10.22, -10.30), (10.23, -9.88), (10.24, -9.46), (10.05, -9.10), (9.68, -8.93), (9.27, -8.97), (8.86, -9.02), (8.44, -9.08), (8.03, -9.12), (7.61, -9.16), (7.20, -9.19), (6.78, -9.22), (6.37, -9.22), (5.98, -9.08), (5.65, -8.82), (5.31, -8.58), (4.91, -8.47), (4.50, -8.51), (4.13, -8.69), (3.82, -8.97), (3.47, -9.19), (3.07, -9.29), (2.65, -9.27), (2.25, -9.15), (1.85, -9.06), (1.43, -9.04), (1.02, -9.07), (0.62, -9.18), (0.23, -9.34), (-0.13, -9.54), (-0.50, -9.73), (-0.88, -9.91), (-1.27, -10.06), (-1.67, -10.18), (-1.92, -10.47), (-2.13, -10.80), (-2.53, -10.90), (-2.94, -10.94), (-3.22, -10.65), (-3.63, -10.67), (-4.03, -10.77), (-4.42, -10.93), (-4.76, -11.16), (-5.06, -11.45), (-5.29, -11.80), (-5.45, -12.19), (-5.50, -12.60), (-5.42, -13.00), (-5.21, -13.36), (-4.90, -13.64), (-4.56, -13.88), (-4.25, -14.16), (-4.02, -14.50), (-3.90, -14.90), (-3.89, -15.31), (-4.00, -15.71), (-4.18, -16.09), (-4.35, -16.47), (-4.50, -16.86), (-4.64, -17.25), (-4.50, -17.60), (-4.16, -17.43), (-3.95, -17.08), (-3.74, -16.72), (-3.52, -16.36), (-3.31, -16.00), (-3.07, -15.66), (-2.83, -15.32), (-2.59, -14.98), (-2.35, -14.64), (-2.09, -14.31), (-1.82, -14.00), (-1.55, -13.68), (-1.29, -13.36), (-1.00, -13.06), (-0.62, -12.89), (-0.20, -12.88), (0.18, -13.03), (0.53, -13.26), (0.84, -13.52), (0.99, -13.90), (1.33, -14.14), (1.68, -14.37), (2.03, -14.60), (2.37, -14.83), (2.72, -15.06), (3.07, -15.29), (3.41, -15.52), (3.76, -15.75), (4.11, -15.98), (4.46, -16.20), (4.83, -16.39), (5.22, -16.55), (5.61, -16.70), (6.01, -16.82), (6.42, -16.88), (6.83, -16.89), (7.25, -16.84), (7.65, -16.75), (8.04, -16.60), (8.41, -16.40), (8.75, -16.16), (9.05, -15.88), (9.32, -15.56), (9.55, -15.21), (9.72, -14.83), (9.85, -14.44)]
START, PFAD = 76, 0.5                                # Punkt der Startlinie, Breite des gemähten Pfads
ZUBER, FEUER = (7.9, -20.6, .8), (-.1, -6.85, .3)    # x, y, Radius
THRON = [(-5.7, -8.4, .34), (-4.95, -8.4, .34)]     # zwei Stapel aus Slicks
MOEBEL = [("Liege", 1.1, -7.2, .7, 2.0), ("Liege", 2.7, -7.2, .7, 2.0), ("Tisch", 2.0, -6.4, .5, .5), ("Wärmepumpe", -4.6, -5.2, 1.1, .45)]

def shelby(s):
    """Ecken des Shelby (4,74 x 1,80 m, Radstand 2,74 m) nach s Metern ab Beginn des Bogens"""
    yg, q = SY + ST / 2, math.pi / 2 * RADIUS
    if s < 0: ax, ay, h = SPUR, yg + RADIUS - s, (0, -1)
    elif s < q: a = s / RADIUS; ax, ay, h = SPUR + RADIUS * (1 - math.cos(a)), yg + RADIUS * (1 - math.sin(a)), (math.sin(a), -math.cos(a))
    else: ax, ay, h = SPUR + RADIUS + s - q, yg, (1, 0)
    n = (-h[1], h[0])
    return [(ax + h[0] * t + n[0] * b, ay + h[1] * t + n[1] * b) for t, b in ((3.64, -.9), (3.64, .9), (-1.1, .9), (-1.1, -.9))]
ENDE = math.pi / 2 * RADIUS + (SX + .2 + .5 + 1.1) - (SPUR + RADIUS)      # steht mit dem Heck 0,5 m hinter dem Tor

def pruefe():
    f = []
    for i, (n, x, y, b, h) in enumerate(TEILE):
        if not (X0 <= x and x + b <= X1 and Y0 <= y and y + h <= Y1): f.append(f"{n} ragt über das Grundstück")
        for n2, x2, y2, b2, h2 in TEILE[i + 1:]:
            if x < x2 + b2 - .01 and x2 < x + b - .01 and y < y2 + h2 - .01 and y2 < y + h - .01: f.append(f"{n} / {n2} überschneiden sich")
    for i, (n, x, y, r) in enumerate(BAEUME):
        if not (X0 < x - r + .5 and x + r - .5 < X1 and Y0 < y - r + .7): f.append(f"Krone über der Grenze: {n}")
        for n2, x2, y2, r2 in BAEUME[i + 1:]:
            if math.dist((x, y), (x2, y2)) < r + r2: f.append(f"Kronen {n} / {n2}")
        for n2, a, b, c, d in TEILE:
            if math.hypot(max(a - x, 0, x - a - c), max(b - y, 0, y - b - d)) < r - .01: f.append(f"Krone {n} über {n2}")
    alle = TEILE + MOEBEL
    ab = lambda p, q: math.hypot(max(q[1] - p[0], 0, p[0] - q[1] - q[3]), max(q[2] - p[1], 0, p[1] - q[2] - q[4]))
    for i, a in enumerate(MOEBEL):
        for b in MOEBEL[i + 1:] + [t for t in TEILE if t[0] != "Terrasse"]:
            if a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]: f.append(f"{a[0]} / {b[0]} überschneiden sich")
    for p in RING:
        for q in alle:
            if ab(p, q) < PFAD / 2 + .2: f.append(f"Rennstrecke zu nah an {q[0]}")
        for n, x, y, r in [(b[0] + "stamm", b[1], b[2], .2) for b in BAEUME] + [("Zuber", *ZUBER)] + [("Thron", *t) for t in THRON]:
            if math.dist(p, (x, y)) < r + PFAD / 2 + .2: f.append(f"Rennstrecke zu nah an {n}")
        if not (SPUR + 1.8 < p[0] < X1 - .4): f.append("Rennstrecke am Zaun oder in der Zufahrt")
    for n, x, y, r in [("Zuber", *ZUBER)] + [("Thron", *t) for t in THRON]:
        for q in alle:
            if ab((x, y), q) < r + .3: f.append(f"{n} zu nah an {q[0]}")
    if min(math.dist(FEUER[:2], b[1:3]) - b[3] for b in BAEUME) < 1.5: f.append("Feuerschale zu nah an einer Krone")
    if -FEUER[1] - HT / 2 - 1.5 < .6: f.append("Feuerschale unter dem Dach")
    if not 5 <= math.dist(BAEUME[0][1:3], BAEUME[1][1:3]) <= 6.5: f.append("Hängematte: Abstand der Bäume passt nicht")
    print(f"Rennstrecke im Gras: {sum(math.dist(a, b) for a, b in zip(RING, RING[1:] + RING[:1])):.1f} m")
    luft = 9
    for k in range(2001):
        e = shelby(-25 + (25 + ENDE) * k / 2000)
        for (ax, ay), (bx, by) in zip(e, e[1:] + e[:1]):
            for t in range(41):
                x, y = ax + (bx - ax) * t / 40, ay + (by - ay) * t / 40
                if x < X0 + .3: f.append(f"Shelby am Zaun bei {y:.1f}")
                if -HT / 2 < y < HT / 2 and x > -HB / 2 - .5: f.append("Shelby zu nah am Haus")
                if SX <= x <= SX + .2: luft = min(luft, TOR / 2 - abs(y - SY - ST / 2))
                if x > SX + SB - .2: f.append("Shelby in der Rückwand")
                if any(math.dist((x, y), b[1:3]) < .5 for b in BAEUME): f.append("Shelby am Baumstamm")
    print(f"Shelby am Torpfosten: {luft:.2f} m Luft, im Stadel hinten 0,50 m, vorn {SX + SB - .2 - max(p[0] for p in shelby(ENDE)):.2f} m")
    if luft < .3: f.append("Tor zu eng")
    return sorted(set(f))

def gartenmoebel(rect, txt, w):
    d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in RING) + " Z"
    w(f'<path d="{d}" fill="none" stroke="{P["papier"]}" stroke-width="{PFAD + .12:.2f}" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="{P["hgruen"]}" stroke-width="{PFAD}" stroke-linejoin="round"/><!-- gemähter Pfad in der Form des Glenhaven Ring, 1 : 120, 0,5 m breit -->')
    (x, y), (x2, y2) = RING[START], RING[(START + 1) % len(RING)]; h = math.dist((x, y), (x2, y2)); nx, ny = -(y2 - y) / h, (x2 - x) / h
    w(f'<path d="M{x + nx * .4:.2f} {y + ny * .4:.2f} L{x - nx * .4:.2f} {y - ny * .4:.2f}" stroke="{P["rot"]}" stroke-width="0.16"/><!-- Start und Ziel -->')
    for n, x, y, b, h in MOEBEL: rect(x, y, b, h, P["bau"] if n == "Wärmepumpe" else P["ziegel"], n, .05)
    w(f'<circle cx="{FEUER[0]}" cy="{FEUER[1]}" r="{FEUER[2]}" fill="{P["rot"]}" stroke="{P["kontur"]}" stroke-width="0.08"/><!-- Feuerschale Ø 0,6 m -->')
    w(f'<circle cx="{ZUBER[0]}" cy="{ZUBER[1]}" r="{ZUBER[2]}" fill="#9fc3d9" stroke="{P["bau"]}" stroke-width="0.16"/><!-- Holzzuber Ø 1,6 m -->')
    for x, y, r in THRON: w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{P["kontur"]}"/><circle cx="{x}" cy="{y}" r="{r * .55:.2f}" fill="{P["rot"]}"/><!-- Reifenstapel mit Kissen -->')

def haengematte(txt, w):
    (_, ax, ay, _), (_, bx, by, _) = BAEUME[:2]
    w(f'<path d="M{ax} {ay} Q{(ax + bx) / 2 + .8} {(ay + by) / 2 + 1.1} {bx} {by} Q{(ax + bx) / 2 - .8} {(ay + by) / 2 - 1.1} {ax} {ay} Z" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.06"/><!-- Hängematte zwischen Apfel und Zwetschge -->')
    txt((ax + bx) / 2, (ay + by) / 2 + .15, "Hängematte", .5, extra=f'transform="rotate({math.degrees(math.atan2(by - ay, bx - ax)):.0f} {(ax + bx) / 2} {(ay + by) / 2})"')
    txt(2.4, -7.45, "2 Liegen", .45); txt(-.1, -7.45, "Feuerschale", .4); txt(-4.05, -5.4, "Wärmepumpe", .42)
    txt(-5.3, -7.75, "Thron", .5); txt(ZUBER[0], ZUBER[1] + .15, "Zuber", .5)
    txt(2.3, 8.0, "Rosen", .5); txt(4.3, 5.4, "Stockrosen", .42); txt(1.9, -17.55, "Rennstrecke im Gras", .5)
    for x, y in [(k * 1.2, y) for k in (-1, 1) for y in (7.3, 8.1, 8.9)]: w(f'<circle cx="{x}" cy="{y}" r="0.3" fill="{P["rot"]}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Rosenstock -->')
    for i in range(4): w(f'<circle cx="{3.55 + i * .45:.2f}" cy="4.72" r="0.18" fill="{P["ziegel"]}" stroke="{P["kontur"]}" stroke-width="0.04"/><!-- Stockrose an der Hauswand -->')

def blatt(garten):
    BX, BY, BB, BH, PX = (-19, -35, 38, 65, 10) if not garten else (-17, -32, 34, 50.5, 20)
    o = []; w = o.append
    def rect(x, y, b, h, fill, k, sw=0.12, extra=""):
        w(f'<rect x="{x:.2f}" y="{y:.2f}" width="{b:.2f}" height="{h:.2f}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
    def txt(x, y, s, gr=0.95, farbe=None, extra="", anker="middle"):
        w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="{anker}" {extra}>{s}</text>')
    def weg(d, b, k): w(f'<path d="{d}" fill="none" stroke="{P["weg"]}" stroke-width="{b}"/><!-- {k} -->')
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{BX} {BY} {BB} {BH}" width="{BB * PX}" height="{BH * PX}">')
    w('<!-- Garten Turoldgasse 9, Maßstab 1 : 100, 1 m = 20 px -->' if garten else '<!-- Lageplan Turoldgasse 9, Maßstab 1 : 200, 1 m = 10 px -->')
    rect(BX, BY, BB, BH, P["hgruen"], "Nachbargärten, hinten die Wiese unter der Ruine", 0)
    rect(BX, Y1, BB, 5, P["weg"], "Turoldgasse, 5 m, gekiest")
    F = Y1 + (3 if garten else 5); rect(BX, F, BB, BY + BH - F, P["papier"], "Fuß des Blatts", 0)
    rect(X0, Y0, X1 - X0, Y1 - Y0, P["gruen"], "Grundstück 22 x 40 m, 880 m²", 0, 'fill-opacity="0.35"')
    weg(f"M{SPUR} {Y1} L{SPUR} -18 Q{SPUR} -20.6 -6 -20.6 L{SX} -20.6", 3.2, "Zufahrt zum Stadel, 3,2 m, Kies")
    rect(-8, -22.9, 6.9, 4.6, P["weg"], "Kiesfläche vor dem Tor", 0)
    rect(6.4, -1.5, 3.2, Y1 + 1.5, P["weg"], "Stellplatz 3,2 x 12,75 m, Kies", 0)
    rect(7.1, -.9, 1.78, 4.60, P["papier"], "Prius, 4,60 x 1,78 m")
    weg(f"M0 {Y1} L0 {HT / 2}", 1.4, "Weg vom Gartentor zur Haustür, 1,4 m")
    weg("M0 6.2 L6.4 6.2", 1.0, "Weg vom Stellplatz zur Haustür")
    weg("M-1.3 -6 L-2.6 -6 L-2.6 -18.3", 1.0, "Weg von der Terrasse zum Stadel")
    for x, b in ((-6.6, 5.4), (1.2, 2.2)): rect(x, 9.4, b, 1.3, P["bau"], "Blumenbeet am Zaun", 0.1, 'fill-opacity="0.35"')
    rect(-HB / 2, -HT / 2, HB, HT, P["ziegel"], "Wohnhaus 10,3 x 8,8 m, Giebel zur Gasse", 0.3)
    rect(-HB / 2 - 1.5, -HT / 2 - 1.5, HB + 3, HT + 3, "none", "Dachüberstand 1,5 m", 0.08, 'stroke-dasharray="0.5 0.3"')
    w(f'<path d="M0 {-HT / 2} L0 {HT / 2}" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- First -->')
    w(f'<path d="M-2.6 {HT / 2} L{-HB / 2} {HT / 2} L{-HB / 2} 0.6" fill="none" stroke="{P["rot"]}" stroke-width="0.45"/><!-- Wandmalerei um die Hausecke -->')
    rect(5.15, -3.0, .9, 4.5, P["bau"], "Holzlege 4,5 x 0,9 m, mit Steckdose", 0.08)
    for i in range(3): rect(5.3, 2.0 + .7 * i, .6, .6, P["bau"], "Mülltonne", 0.06)
    rect(1.3, 4.45, 1.8, .5, P["bau"], "Bank unter dem Balkon, 1,8 m", 0.06)
    rect(-1.8, -7.4, 6.6, 3.0, P["papier"], "Terrasse 6,6 x 3 m, Kalkstein")
    rect(SX, SY, SB, ST, P["bau"], "Stadel 6,4 x 4,2 m, Holz", 0.25)
    w(f'<path d="M{SX} {SY + ST / 2} L{SX + SB} {SY + ST / 2}" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- First -->')
    if garten: gartenmoebel(rect, txt, w)
    e = shelby(ENDE); w('<path d="M' + " L".join(f"{x:.2f} {y:.2f}" for x, y in e) + f' Z" fill="{P["wasser"]}" stroke="{P["kontur"]}" stroke-width="0.08"/><!-- Shelby 4,74 x 1,80 m im Stadel -->')
    w(f'<path d="M{SX} {SY + ST / 2 - TOR / 2} L{SX} {SY + ST / 2 + TOR / 2}" stroke="{P["papier"]}" stroke-width="0.35"/><!-- Tor, 3 m -->')
    for n, x, y, r in BAEUME:
        w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{P["gruen"]}" fill-opacity="{.35 if garten else .75}" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- {n}baum, Krone Ø {2 * r:.1f} m -->')
        w(f'<circle cx="{x}" cy="{y}" r="0.2" fill="{P["bau"]}"/>'); txt(x - (1 if garten and n == "Apfel" else 0), y + (-.9 if garten and n in ("Apfel", "Zwetschge") else 1.1), n, .7)
    w(f'<path d="M{SPUR - 1.6} {Y1} L{X0} {Y1} L{X0} {Y0} L{X1} {Y0} L{X1} {Y1} L9.6 {Y1} M6.4 {Y1} L.8 {Y1} M-.8 {Y1} L{SPUR + 1.6} {Y1}" fill="none" stroke="{P["bau"]}" stroke-width="0.25" stroke-dasharray="0.5 0.25"/><!-- Lattenzaun, offen an Zufahrt, Gartentor und Stellplatz -->')
    if garten: haengematte(txt, w)
    txt(-13.5, Y1 + (1.9 if garten else 3), "Turoldgasse", 1.3, extra='font-style="italic"')
    txt(0, -1.6, "Wohnhaus"); txt(0, 1.9, "10,3 × 8,8 m", 0.8); txt(2.2, 5.75, "Bank", .7)
    txt(-7.35, 2.3, "Wandmalerei", .75, P["rot"], 'transform="rotate(-90 -7.35 2.3)"')
    txt(SPUR + .25, -9, "Zufahrt zum Stadel", .85, extra=f'transform="rotate(-90 {SPUR + .25} -9)"')
    txt(8.25, 1.6, "Prius", .75, extra='transform="rotate(-90 8.25 1.6)"'); txt(8.25, 8, "Stellplatz", .75, extra='transform="rotate(-90 8.25 8)"')
    txt(7.9, -2.1, "Holzlege", .7); txt(3.95 if garten else 1.5, -4.7 if garten else -5.6, "Terrasse", .4 if garten else .8); txt(2.1, -23.3, "Stadel, 6,4 × 4,2 m", .75); txt(2.0, -20.35, "Shelby", .75, P["papier"])
    txt(-3.9, 8.9, "Blumen", .7); txt(*((8.0, -10.6) if garten else (.6, -15.9)), "Obstwiese", .7 if garten else .95, P["schrift2"], 'font-style="italic"')
    txt(0, Y0 - .7, "22 m", .85, P["schrift2"]); txt(X0 - .6, -9, "40 m", .85, P["schrift2"], f'transform="rotate(-90 {X0 - .6} -9)"')
    txt(-14.6, 6, "Nr. 7", .85, P["schrift2"]); txt(14.6, 6, "Nr. 11", .85, P["schrift2"])
    txt(0 if garten else 4, -30.6 if garten else -32.4, "Caisteal Nèill, 15 m hinter dem Zaun", .85, P["schrift2"], 'font-style="italic"')
    if garten:
        w(f'<g transform="translate(14.4 -28.6) rotate(53)"><path d="M0 -1.4 L0.5 .7 L0 0.4 L-0.5 .7 Z" fill="{P["kontur"]}"/></g><!-- Nordpfeil, 53 Grad -->'); txt(15.9, -29.4, "N", .9)
        w(f'<rect x="{X0}" y="15.6" width="5" height="0.2" fill="{P["kontur"]}"/><!-- Maßstabsleiste 5 m -->'); txt(X0 + 2.5, 15.3, "5 m", .7)
        w(f'<path d="M{X0 + 8} 15.7 h1.2" stroke="{P["papier"]}" stroke-width="{PFAD + .12:.2f}"/><path d="M{X0 + 8} 15.7 h1.2" stroke="{P["hgruen"]}" stroke-width="{PFAD}"/><path d="M{X0 + 15} 15.4 v.6" stroke="{P["rot"]}" stroke-width="0.16"/><!-- Legende -->'); txt(X0 + 9.5, 15.9, "gemähter Pfad", .55, anker="start"); txt(X0 + 15.4, 15.9, "Start und Ziel", .55, anker="start")
        txt(0, 17.7, "Turoldgasse 9 · Garten (möbliert)", 1.2, extra='font-weight="bold"'); w('</svg>')
        return "\n".join(o)
    w(f'<g transform="translate(15.6 -31.5) rotate(53)"><path d="M0 -1.9 L0.7 1 L0 0.5 L-0.7 1 Z" fill="{P["kontur"]}"/></g><!-- Nordpfeil, 53 Grad -->'); txt(17.7, -32.7, "N", 1.1)
    w(f'<rect x="{X0}" y="21" width="10" height="0.35" fill="{P["kontur"]}"/><!-- Maßstabsleiste 10 m -->'); txt(X0 + 5, 20.6, "10 m", .85)
    txt(0, 26.5, "Turoldgasse 9 · Lageplan", 1.4, extra='font-weight="bold"'); w('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    if "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for g, n in ((False, "Turoldgasse_9_Lageplan.svg"), (True, "Turoldgasse_9_Garten.svg")):
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), "w", encoding="utf-8").write(blatt(g)); print(n)
