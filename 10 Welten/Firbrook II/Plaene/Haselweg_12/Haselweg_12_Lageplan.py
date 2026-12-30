#!/usr/bin/env python3
"""Lageplan (1 : 200, 1 m = 10 px) und möblierter Garten (1 : 100, 1 m = 20 px) von Haselweg 12, Unterstadt.
Hausachsen: Nullpunkt = Hausmitte im Stadtplan (14332 / 10559), x nach Norden entlang des Haselwegs, y nach Osten in den
Garten. Die Straße liegt oben, Norden ist um 78 Grad nach rechts gedreht (Nordpfeil).
Haus und Scheune nach Lage und Größe wie im Stadtplan; Grenzen, Zufahrt, Hof, Sauna, Hühnerstall und Garten neu.
Aufruf: python3 Haselweg_12_Lageplan.py            ->  Haselweg_12_Lageplan.svg und Haselweg_12_Garten.svg neben dem Skript
        python3 Haselweg_12_Lageplan.py --pruefen  ->  Möbel auf ihrer Fläche, Überschneidungen, freie Wege
Kein Zufall."""
import math, os, sys
# Palette (Leitfaden Pläne): Grün #5f8a4a · helles Grün #8fa87a · Kontur #2a2622 · Schrift #1a1a1a / #5a584f
# Papier #f4f1ea · Weg #cbbfa2 · Bau #5c5442 · Akzent Rot #8a1216
P = dict(gruen="#5f8a4a", hgruen="#8fa87a", kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f",
         papier="#f4f1ea", rot="#8a1216", weg="#cbbfa2", bau="#5c5442")
X0, X1, Y0, Y1 = -15.0, 23.0, -11.5, 43.5         # Grundstück 38 x 55 m = 2.090 m²
HB, HT = 10.2, 6.3                                 # Haus
WEIDE = 28.5                                       # Mauer zwischen Garten und Schafweide
APFEL, BIRNE, ZWETSCHGE = (-10, 23.5, 2.8), (-4.8, 24.2, 2.6), (15, 24.8, 2.2)     # Mitte und Kronenradius
HOF, SAUNAPLATZ, AUSLAUF = (-4, 3.15, 16, 11.55), (-9, 15, 4, 4), (13.5, 15, 6, 6)
FEUER = (2.2, 23.6, 0.5)                           # Feuerstelle: Mitte, Radius
# Gartenmöbel: Fläche, Name, x, y, Breite, Tiefe
MOEBEL = [("Hof", "Holztisch 2,6 x 0,9 m", -3.2, 5.2, 2.6, .9)] + [("Hof", "Stuhl", x, y, .45, .45) for y in (4.7, 6.15) for x in (-3.0, -2.12, -1.25)] + [
          ("Hof", "Stuhl", -3.7, 5.42, .45, .45), ("Hof", "Stuhl", -.55, 5.42, .45, .45), ("Hof", "Campervan", 8.6, 5.5, 2.08, 5.68),
          ("Garten", "Gartenbank", -10.95, 1.05, 1.3, .5), ("Garten", "Brennholz", -3.75, 15.2, .6, 3.0),
          ("Saunaplatz", "Außendusche", -5.95, 15.1, .85, .85), ("Saunaplatz", "Holzzuber mit kaltem Wasser, Ø 1,1 m", -6.3, 17.6, 1.1, 1.1),
          ("Saunaplatz", "Liege", -8.75, 17.0, .65, 1.9), ("Saunaplatz", "Liege", -7.75, 17.0, .65, 1.9),
          ("Auslauf", "Hühnerstall", 17.2, 15.4, 1.9, 1.5), ("Auslauf", "Tränke", 14.2, 19.6, .4, .4)]
STAEMME = [(FEUER[0] + 1.6 * math.cos(math.radians(a)), FEUER[1] + 1.6 * math.sin(math.radians(a)), a) for a in (0, 60, 120, 180, 240)]
def pruefe():
    f = []; fl = {"Hof": HOF, "Saunaplatz": SAUNAPLATZ, "Auslauf": AUSLAUF}
    for i, (k, n, x, y, b, h) in enumerate(MOEBEL):
        q = fl.get(k)
        if q and not (q[0] <= x and q[1] <= y and x + b <= q[0] + q[2] + 1e-6 and y + h <= q[1] + q[3] + 1e-6): f.append(f"{n} steht über {k} hinaus")
        for _, n2, x2, y2, b2, h2 in MOEBEL[i + 1:]:
            if x < x2 + b2 - .01 and x2 < x + b - .01 and y < y2 + h2 - .01 and y2 < y + h - .01: f.append(f"{n} / {n2} überschneiden sich")
    abst = math.dist(APFEL[:2], BIRNE[:2])
    if not 4 <= abst <= 5.5: f.append(f"Hängematte: Bäume {abst:.1f} m auseinander")
    for n, b in (("Birne", BIRNE), ("Apfel", APFEL), ("Zwetschge", ZWETSCHGE)):
        if math.dist(FEUER[:2], b[:2]) < b[2] + 3: f.append(f"Feuerstelle zu nah an der Krone: {n}")
    # Wege: Name, halbe Breite, Punkte
    for n, r, pts in (("Küchentür – Scheune", .37, [(1.6, 3.6), (1.6, 10), (-.4, 14.2)]), ("Opel Rocks: Zufahrt – Tor", .85, [(7.4, 3.6), (7.4, 9.5), (.8, 12.5), (.8, 14.2)]),
                      ("Hof – Sauna", .37, [(-3.6, 11.5), (-8, 11.5), (-8, 16.1), (-8.6, 16.1)]), ("Sauna – Dusche – Zuber", .37, [(-8.4, 16.1), (-6.5, 16.5), (-6.5, 17.1)]),
                      ("Schafe: Zufahrt – Gatter", .6, [(7.4, 3.6), (7.4, 28.4)]), ("Rosenweg", .37, [(-10.3, 10.5), (-10.3, 2.1)]), ("Hof – Feuerstelle", .37, [(7.5, 21), (4.6, 23), (3.3, 22.7)])):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for t in range(41):
                px, py = x0 + (x1 - x0) * t / 40, y0 + (y1 - y0) * t / 40
                eng = [m[1] for m in MOEBEL if math.hypot(max(m[2] - px, 0, px - m[2] - m[4]), max(m[3] - py, 0, py - m[3] - m[5])) < r]
                if any(math.hypot(px - a, py - b) < .25 + r for a, b, _ in STAEMME): eng.append("Baumstamm")
                if eng: f.append(f"Weg {n} verstellt bei {px:.1f}, {py:.1f}: {eng[0]}"); break
    return f

def blatt(garten):
    BX, BY, BB, BH, PX = (-20, -22, 50, 76, 10) if not garten else (-17.5, -14.5, 43.5, 49, 20)
    o = []; w = o.append
    def rect(x, y, b, h, fill, k, sw=0.12, extra=""):
        w(f'<rect x="{x:.2f}" y="{y:.2f}" width="{b:.2f}" height="{h:.2f}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
    def txt(x, y, s, gr=0.95, farbe=None, extra="", anker="middle"):
        w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="{anker}" {extra}>{s}</text>')
    def baum(x, y, r, k):
        w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{P["gruen"]}" fill-opacity="0.75" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- {k} -->')
        w(f'<circle cx="{x}" cy="{y}" r="0.2" fill="{P["bau"]}"/>')
    def mauer(d, k):
        w(f'<path d="{d}" fill="none" stroke="{P["bau"]}" stroke-width="0.5"/><!-- {k} -->')
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{BX} {BY} {BB} {BH}" width="{BB * PX:.0f}" height="{BH * PX:.0f}">')
    w('<!-- Garten Haselweg 12, Maßstab 1 : 100, 1 m = 20 px -->' if garten else '<!-- Lageplan Haselweg 12, Maßstab 1 : 200, 1 m = 10 px -->')
    rect(BX, BY, BB, BH, P["hgruen"], "Wiesen und Gärten ringsum", 0)
    rect(BX, Y0 - 6, BB, 6, P["papier"], "Haselweg, Wohnstraße 6 m")
    rect(X0, Y0, X1 - X0, Y1 - Y0, P["gruen"], "Grundstück 38 x 55 m, 2.090 m²", 0, 'fill-opacity="0.35"')
    rect(X0, WEIDE, X1 - X0, Y1 - WEIDE, P["hgruen"], "Schafweide 38 x 15 m, 570 m²", 0)
    rect(6.3, Y0, 3.5, 14.65, P["weg"], "Zufahrt 3,5 m breit, Kies")
    rect(-4, HT / 2, 16, 11.55, P["weg"], "Hof 16 x 11,5 m, Kalksteinpflaster")
    rect(-0.7, Y0, 1.4, Y0 * -1 - HT / 2, P["weg"], "Weg von der Gartenpforte zur Haustür, 1,4 m")
    rect(-HB / 2, -HT / 2, HB, HT, P["bau"], "Wohnhaus 10,2 x 6,3 m, Steinhaus um 1680", 0.3, 'fill-opacity="0.75"')
    w(f'<path d="M{-HB / 2} 0 L{HB / 2} 0" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- First -->')
    rect(-3.4, -3.75, 1.8, 0.6, P["papier"], "Erker 1,8 x 0,6 m, Holz")
    rect(-0.7, -3.95, 1.4, 0.8, P["bau"], "steinernes Vordach über der Haustür 1,4 x 0,8 m")
    rect(-3.1, 14.7, 7.1, 4.1, P["bau"], "Scheune 7,1 x 4,1 m, Stein", 0.3, 'fill-opacity="0.75"')
    rect(4.0, 14.2, 1.0, 3.8, P["papier"], "steinerne Außentreppe zur Scheunenwohnung, 13 Stufen, oben Podest")
    for i in range(1, 13): w(f'<path d="M4 {14.2 + i * 2.8 / 12:.2f} L5 {14.2 + i * 2.8 / 12:.2f}" stroke="{P["kontur"]}" stroke-width="0.05"/>')
    rect(-1.0, 14.6, 2.6, 0.2, P["rot"], "Scheunentor nach Westen zum Hof", 0.05)
    rect(8.6, 5.5, 2.08, 5.68, P["papier"], "Campervan 5,68 x 2,08 m")
    w(f'<path d="M-4 11.5 L-8 11.5 L-8 16.1 L-9 16.1" fill="none" stroke="{P["weg"]}" stroke-width="1.0"/><!-- Weg vom Hof zur Sauna -->')
    rect(-12, 15, 3.0, 2.2, P["bau"], "Saunafass 3,0 x 2,2 m, Holz, Tür nach Norden", 0.25, 'fill-opacity="0.75"')
    w(f'<path d="M7.5 14.7 L7.5 {WEIDE}" stroke="{P["weg"]}" stroke-width="1.2"/><!-- Weg zum Holzgatter der Weide -->')
    rect(13.5, 15, 6, 6, P["weg"], "Auslauf der Hühner 6 x 6 m", 0.1, 'fill-opacity="0.45" stroke-dasharray="0.4 0.2"')
    rect(17.2, 15.4, 1.9, 1.5, P["bau"], "Hühnerstall 1,9 x 1,5 m, Holz", 0.2, 'fill-opacity="0.75"')
    # Bernadettes Garten
    for x, y, b, h in ((-14, 1, 3, 9), (-9.6, 1, 3, 9)):
        rect(x, y, b, h, P["bau"], "Blumenbeet 3 x 9 m", 0.1, 'fill-opacity="0.35"')
        for i in range(8): w(f'<circle cx="{x + .8 + 1.4 * (i % 2)}" cy="{y + .9 + i * 1.03:.2f}" r="0.28" fill="{P["rot"]}"/><!-- Rosenstock -->')
    rect(-5.7, -2.6, 0.5, 5.2, P["gruen"], "Kletterrosen am südlichen Giebel", 0.05)
    baum(*APFEL, "Apfelbaum, Krone Ø 5,6 m"); baum(*BIRNE, "Birnbaum, Krone Ø 5,2 m"); baum(*ZWETSCHGE, "Zwetschgenbaum, Krone Ø 4,4 m")
    if garten: gartenmoebel(rect, txt, w)
    rect(21.6, Y0 + 1, 1.2, WEIDE - Y0 - 1.6, P["gruen"], "Haselhecke an der Nordgrenze", 0.08)
    # Mauern
    mauer(f"M{X0} {Y0} L-0.7 {Y0} M0.7 {Y0} L6.3 {Y0} M9.8 {Y0} L{X1} {Y0}", "Trockenmauer zur Straße, offen an Gartenpforte und Zufahrt")
    mauer(f"M{X0} {Y0} L{X0} {Y1} L{X1} {Y1} L{X1} {Y0}", "Trockenmauer ringsum")
    mauer(f"M{X0} {WEIDE} L6.2 {WEIDE} M8.8 {WEIDE} L{X1} {WEIDE}", "Trockenmauer vor der Schafweide, mit Holzgatter 2,6 m")
    w(f'<path d="M6.2 {WEIDE} L8.8 {WEIDE}" stroke="{P["rot"]}" stroke-width="0.2"/><!-- Holzgatter -->')
    # Beschriftung
    txt(4, Y0 - (1.1 if garten else 2.6), "Haselweg", 1.3, extra='font-style="italic"'); txt(4, Y0 - 7, "gegenüber Nr. 15 und 17, dahinter die Streuobstwiese", 0.95, P["schrift2"], 'font-style="italic"')
    txt(0, -0.9, "Wohnhaus", 0.95, P["papier"]); txt(0, 1.5, "10,2 × 6,3 m", 0.8, P["papier"])
    txt(0.45, 16.7, "Scheune", 0.95, P["papier"]); txt(0.45, 18, "7,1 × 4,1 m", 0.8, P["papier"]); txt(5.3, 19.7, "Treppe", 0.75)
    txt(3.4, 9.3, "Hof", 1.0); txt(9.64, 8.35, "Campervan", 0.8, extra='transform="rotate(-90 9.64 8.35) translate(0 0.28)"')
    txt(8.05, -4, "Zufahrt", 0.85, extra='transform="rotate(-90 8.05 -4) translate(0 0.28)"')
    txt(-10.6, 18.4, "Sauna", 0.9); txt(16.5, 22, "Hühner", 0.9); txt(-10.3, 0.2, "Bernadettes Garten", 0.9)
    txt(-10, 27.3, "Apfel", 0.85); txt(-4.8, 27.7, "Birne", 0.85); txt(15, 27.75, "Zwetschge", 0.85)
    txt(4, 36.5, "Schafweide", 1.1); txt(5.9, 27.7, "Gatter", 0.75, anker="end")
    txt(20.9, 2, "Haselhecke", 0.85, extra='transform="rotate(-90 20.9 2)"'); txt(-8, -6.5, "Vorgarten", 0.9)
    if garten:   # Hängematte und Feuerstelle über den Bäumen, Fuß des Blatts
        (ax, ay, _), (bx, by, _) = APFEL, BIRNE
        w(f'<path d="M{ax} {ay} Q{(ax + bx) / 2} {(ay + by) / 2 - .75} {bx} {by} Q{(ax + bx) / 2} {(ay + by) / 2 + .75} {ax} {ay} Z" fill="#e3b7b9" stroke="{P["kontur"]}" stroke-width="0.06"/><!-- Hängematte zwischen Apfel und Birne -->')
        txt((ax + bx) / 2, (ay + by) / 2 + .18, "Hängematte", .52)
        w(f'<g transform="translate(24.6 -8) rotate(78)"><path d="M0 -1 L0.4 .6 L0 0.3 L-0.4 .6 Z" fill="{P["kontur"]}"/></g><!-- Nordpfeil -->'); txt(24.6, -6.3, "N", .9)
        rect(BX, 29.2, BB, BY + BH - 29.2, P["papier"], "Fuß des Blatts", 0)
        w(f'<rect x="{X0}" y="31.6" width="5" height="0.2" fill="{P["kontur"]}"/><!-- Maßstabsleiste 5 m -->'); txt(X0 + 2.5, 31.3, "5 m", .7)
        txt(X1, 31.8, "dahinter: Schafweide, 38 × 15 m", .75, P["schrift2"], anker="end")
        txt(4, 33.6, "Haselweg 12 · Hof und Garten (möbliert)", 1.3, extra='font-weight="bold"'); w('</svg>')
        return "\n".join(o)
    # Maße, Nordpfeil, Maßstab, Titel
    txt(4, Y1 + 1.4, "38 m", 0.85, P["schrift2"]); txt(X0 - 0.7, 16, "55 m", 0.85, P["schrift2"], f'transform="rotate(-90 {X0 - 0.7} 16)"')
    w(f'<g transform="translate(26 -8) rotate(78)"><path d="M0 -1.9 L0.7 1 L0 0.5 L-0.7 1 Z" fill="{P["kontur"]}"/></g><!-- Nordpfeil -->'); txt(28.7, -8.2, "N", 1.1)
    w(f'<rect x="{X0}" y="{Y1 + 4}" width="10" height="0.35" fill="{P["kontur"]}"/><!-- Maßstabsleiste 10 m -->'); txt(X0 + 5, Y1 + 3.6, "10 m", 0.85)
    txt(4, Y1 + 7.8, "Haselweg 12 · Lageplan", 1.4, extra='font-weight="bold"')
    w('</svg>')
    return "\n".join(o)

def gartenmoebel(rect, txt, w):
    rect(*SAUNAPLATZ, P["weg"], "Platz vor der Sauna 4 x 4 m, Kalksteinplatten", 0.08)
    rect(-11, 1.6, 1.4, 9.0, P["weg"], "Weg zwischen den Rosenbeeten", 0)
    for x in (-1.2, .8): rect(x, -11, .4, 6.8, "#8d7fb0", "Lavendel am Weg zur Haustür", 0.04)
    for x, y in ((14.6, 16.4), (15.6, 18.3), (16.6, 17.8), (17.9, 19.4), (15.2, 20.2)): w(f'<ellipse cx="{x}" cy="{y}" rx="0.22" ry="0.15" fill="{P["bau"]}"/><!-- Henne -->')
    for k, n, x, y, b, h in MOEBEL:
        if n in ("Campervan", "Hühnerstall"): continue
        if n.startswith("Holzzuber"): w(f'<circle cx="{x + b / 2}" cy="{y + h / 2}" r="{b / 2}" fill="#9fc3d9" stroke="{P["bau"]}" stroke-width="0.14"/><!-- {n} -->')
        else: rect(x, y, b, h, P["bau"] if n == "Brennholz" else P["papier"], f"{k}: {n}", 0.05)
    txt(-1.9, 5.8, "Holztisch", .5); txt(-10.3, 1.42, "Bank", .4); txt(-5.52, 15.65, "Dusche", .26); txt(-5.75, 18.25, "Zuber", .36)
    for x in (-8.42, -7.42): txt(x, 17.95, "Liege", .42, extra=f'transform="rotate(-90 {x} 17.95) translate(0 .14)"')
    txt(-3.45, 16.7, "Holz", .42, P["papier"], f'transform="rotate(-90 -3.45 16.7) translate(0 .14)"')
    txt(-2.0, -7.6, "Lavendel", .6, extra='transform="rotate(-90 -2.0 -7.6)"')
    for a, b, c, d in ((-4, 3.15, -2.6, 14.7), (-.2, 3.15, -2.6, 14.7), (-.2, 3.15, 3.4, 14.7)):
        w(f'<path d="M{a} {b} L{c} {d}" stroke="#e0b23c" stroke-width="0.09" stroke-dasharray="0.12 0.32" stroke-linecap="round"/><!-- Lichterkette vom Haus zur Scheune -->')
    w(f'<circle cx="{FEUER[0]}" cy="{FEUER[1]}" r="1.15" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><circle cx="{FEUER[0]}" cy="{FEUER[1]}" r="{FEUER[2]}" fill="{P["rot"]}" stroke="{P["kontur"]}" stroke-width="0.12"/><!-- Feuerstelle Ø 1 m, mit Steinen eingefasst -->')
    for x, y, a in STAEMME: w(f'<rect x="{x - .2:.2f}" y="{y - .5:.2f}" width="0.4" height="1.0" rx="0.15" fill="{P["bau"]}" transform="rotate({a} {x:.2f} {y:.2f})"/><!-- Baumstamm als Sitz -->')
    txt(2.2, 26.4, "Feuerstelle", .7)

if __name__ == "__main__":
    if "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for g, n in ((False, "Haselweg_12_Lageplan.svg"), (True, "Haselweg_12_Garten.svg")):
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), "w", encoding="utf-8").write(blatt(g)); print(n)
