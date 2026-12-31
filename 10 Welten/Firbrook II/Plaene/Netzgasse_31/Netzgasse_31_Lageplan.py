#!/usr/bin/env python3
"""Lageplan (1 : 200, 1 m = 10 px) und möblierter Garten (1 : 100, 1 m = 20 px) von Netzgasse 31, Altwiek, Fischerwiek.
Hausachsen: Nullpunkt = Hausmitte im Stadtplan (10811,5 / 11629,3), x nach Osten entlang der Netzgasse, y nach Süden zur
Gasse. Norden ist oben, die Gasse liegt unten.
Haus und Netzschuppen nach Lage und Größe wie im Stadtplan; Grenzen, Stellplatz, Wege, Beete und Bäume neu.
Aufruf: python3 Netzgasse_31_Lageplan.py            ->  Netzgasse_31_Lageplan.svg und Netzgasse_31_Garten.svg neben dem Skript
        python3 Netzgasse_31_Lageplan.py --pruefen  ->  Gartenmöbel, Überschneidungen, Abstände, freie Wege
Kein Zufall."""
import math, os, sys
# Palette (Leitfaden Pläne): Grün #5f8a4a · helles Grün #8fa87a · Kontur #2a2622 · Schrift #1a1a1a / #5a584f
# Papier #f4f1ea · Weg #cbbfa2 · Bau #5c5442 · Akzent Rot #8a1216 · Ziegel hell #c07a52
P = dict(gruen="#5f8a4a", hgruen="#8fa87a", kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f",
         papier="#f4f1ea", rot="#8a1216", weg="#cbbfa2", bau="#5c5442", ziegel="#c07a52")
X0, X1, Y0, Y1 = -14.0, 13.0, -29.3, 8.7           # Grundstück 27 x 38 m = 1.026 m²
HB, HT = 13.0, 8.2                                  # Haus
SX, SY, SB, ST = -0.3, -17.3, 5.5, 3.5              # Netzschuppen
BEETE = [(-12.5, y, 8.0, 1.2) for y in (-14.0, -12.2, -10.4, -8.6)]
APFEL, BIRNE, KIRSCHE = (-8, -22.5, 3.0), (-3.2, -24.0, 2.6), (8, -22, 3.2)     # Mitte und Kronenradius
FEUER = (3.0, -26.3, 0.5)                          # Feuerstelle: Mitte, Radius
STAEMME = [(FEUER[0] + 1.6 * math.cos(math.radians(a)), FEUER[1] + 1.6 * math.sin(math.radians(a)), a) for a in (-90, -30, 30, 150, 210)]
GRABEN = [(6.9, -16.6), (8.5, -16.6), (9.4, -14.4), (11.8, -14.4)]     # „Gartenteich“: Achse, 1 m breit
VOGELHAEUSER = [(-12.9, -17.2), (-5.4, -17.0), (-12.6, -27.3), (11.8, -26.8), (5.9, -18.6)]
# Gartenmöbel: Name, x, y, Breite, Tiefe
MOEBEL = [("Brennholz", -1.5, -4.6, 2.1, .45), ("Wärmepumpe", 4.9, -4.65, 1.1, .45), ("Regentonne", -6.4, -4.75, .6, .6),
          ("Stuhl", 3.9, -13.3, .55, .55), ("Stuhl", 4.6, -13.3, .55, .55)]
def strecke(p, a, b):
    (ax, ay), (bx, by) = a, b; t = max(0, min(1, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.dist(p, (ax + t * (bx - ax), ay + t * (by - ay)))
def pruefe():
    f = []
    fest = [("Haus", -HB / 2, -HT / 2, HB, HT), ("Netzschuppen", SX, SY, SB, ST), ("Glockenblumen", 6.6, -11.5, 2.5, 2.0), ("Moosbeet", .2, -19.2, 4.5, 1.5)] + [("Gemüsebeet", *b) for b in BEETE]
    alle = fest + MOEBEL
    for i, (n, x, y, b, h) in enumerate(alle):
        if not (X0 <= x and x + b <= X1 and Y0 <= y and y + h <= Y1): f.append(f"{n} ragt über das Grundstück")
        for n2, x2, y2, b2, h2 in alle[i + 1:]:
            if x < x2 + b2 - .01 and x2 < x + b - .01 and y < y2 + h2 - .01 and y2 < y + h - .01: f.append(f"{n} / {n2} überschneiden sich")
    ab = lambda p, q: math.hypot(max(q[1] - p[0], 0, p[0] - q[1] - q[3]), max(q[2] - p[1], 0, p[1] - q[2] - q[4]))
    if not 4 <= math.dist(APFEL[:2], BIRNE[:2]) <= 5.5: f.append("Hängematte: Abstand der Bäume passt nicht")
    for n, b in (("Apfel", APFEL), ("Birne", BIRNE), ("Kirsche", KIRSCHE)):
        if math.dist(FEUER[:2], b[:2]) < b[2] + 3: f.append(f"Feuerstelle zu nah an der Krone: {n}")
        if min(strecke(b[:2], *g) for g in zip(GRABEN, GRABEN[1:])) < b[2] + .5: f.append(f"Graben unter der Krone: {n}")
    for a, b in zip(GRABEN, GRABEN[1:]):
        for t in range(41):
            p = (a[0] + (b[0] - a[0]) * t / 40, a[1] + (b[1] - a[1]) * t / 40)
            for q in alle:
                if ab(p, q) < .5 + .75: f.append(f"Graben zu nah an {q[0]}"); break
            else: continue
            break
    for n, pts in (("Hintertür – Netzschuppen", [(1.5, -4.9), (1.5, -5.6), (2.5, -5.6), (2.5, -13.4)]), ("Beete", [(-3.8, -5.6), (-3.8, -19)]), ("Schuppen – Feuerstelle", [(-1.6, -12.8), (-1.6, -20.6), (3.0, -24.3)]),
                   ("Garten – Graben", [(5.9, -6), (5.9, -15), (6.0, -16.6)]), ("Westgiebel", [(-7.9, 6.2), (-7.9, -5.6), (1.5, -5.6)]), ("Ostgiebel", [(8.7, 1.4), (8.7, -5.6), (2.5, -5.6)])):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for t in range(81):
                p = (x0 + (x1 - x0) * t / 80, y0 + (y1 - y0) * t / 80)
                eng = [q[0] for q in alle if ab(p, q) < .3] + ["Baumstamm" for a, b, _ in STAEMME if math.dist(p, (a, b)) < .55] + ["Graben" for g in zip(GRABEN, GRABEN[1:]) if strecke(p, *g) < .8]
                if eng: f.append(f"Weg {n} verstellt bei {p[0]:.1f}, {p[1]:.1f}: {eng[0]}"); break
    return f

def graben(txt, w):
    d = "M" + " L".join(f"{x} {y}" for x, y in GRABEN)
    w(f'<path d="{d}" fill="none" stroke="{P["bau"]}" stroke-width="1.3"/><path d="{d}" fill="none" stroke="#9fc3d9" stroke-width="0.9"/><!-- Graben, genannt Gartenteich, 1 m breit, mit Flechtwerk aus Weide -->')
    for x, y in ((7.6, -16.6), (9.0, -15.4), (10.6, -14.4), (11.3, -14.5)): w(f'<circle cx="{x}" cy="{y}" r="0.2" fill="{P["gruen"]}"/><!-- Seerose -->')
    txt(9.9, -13.2, "„Gartenteich“", .6)

def gartenmoebel(rect, txt, w):
    for n, x, y, b, h in MOEBEL:
        if n == "Regentonne": w(f'<circle cx="{x + b / 2}" cy="{y + h / 2}" r="{b / 2}" fill="#9fc3d9" stroke="{P["bau"]}" stroke-width="0.1"/><!-- Regentonne -->')
        else: rect(x, y, b, h, P["bau"] if n == "Brennholz" else P["papier"], n, .05)
    txt(-.45, -4.27, "Holz", .36, P["papier"]); txt(5.45, -4.95, "Wärmepumpe", .42); txt(-6.1, -5.0, "Regentonne", .42); txt(3.05, -12.9, "2 Stühle", .4)
    for i, (n, (x, y, b, h)) in enumerate(zip(("Kürbis", "Kohl", "Bohnen", "Kartoffeln"), BEETE)): txt(x + b / 2, y + .8, n, .6)
    (ax, ay, _), (bx, by, _) = APFEL, BIRNE
    w(f'<path d="M{ax} {ay} Q{(ax + bx) / 2} {(ay + by) / 2 - .75} {bx} {by} Q{(ax + bx) / 2} {(ay + by) / 2 + .75} {ax} {ay} Z" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.06"/><!-- Hängematte zwischen Apfel und Birne -->'); txt((ax + bx) / 2, (ay + by) / 2 + .18, "Hängematte", .5)
    w(f'<circle cx="{FEUER[0]}" cy="{FEUER[1]}" r="1.15" fill="{P["weg"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><circle cx="{FEUER[0]}" cy="{FEUER[1]}" r="{FEUER[2]}" fill="{P["rot"]}" stroke="{P["kontur"]}" stroke-width="0.12"/><!-- Feuerstelle Ø 1 m, mit Flusssteinen eingefasst -->')
    for x, y, a in STAEMME: w(f'<rect x="{x - .2:.2f}" y="{y - .5:.2f}" width="0.4" height="1.0" rx="0.15" fill="{P["bau"]}" transform="rotate({a} {x:.2f} {y:.2f})"/><!-- Baumstamm als Sitz -->')
    txt(3, -23.8, "Feuerstelle", .7)
    for x, y in VOGELHAEUSER: w(f'<path d="M{x - .3} {y + .25} V{y - .05} L{x} {y - .35} L{x + .3} {y - .05} V{y + .25} Z" fill="{P["rot"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- Vogelhaus auf einem Pfosten -->')
    txt(-11.0, -16.75, "Vogelhaus", .5)

def blatt(garten):
    BX, BY, BB, BH, PX = (-19, -35, 38, 63, 10) if not garten else (-17, -32, 34, 48.5, 20)
    o = []; w = o.append
    def rect(x, y, b, h, fill, k, sw=0.12, extra=""):
        w(f'<rect x="{x:.2f}" y="{y:.2f}" width="{b:.2f}" height="{h:.2f}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
    def txt(x, y, s, gr=0.95, farbe=None, extra="", anker="middle"):
        w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="{anker}" {extra}>{s}</text>')
    def baum(x, y, r, k):
        w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{P["gruen"]}" fill-opacity="0.75" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- {k} -->')
        w(f'<circle cx="{x}" cy="{y}" r="0.2" fill="{P["bau"]}"/>')
    def weg(d, b, k): w(f'<path d="{d}" fill="none" stroke="{P["weg"]}" stroke-width="{b}"/><!-- {k} -->')
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{BX} {BY} {BB} {BH}" width="{BB * PX:.0f}" height="{BH * PX:.0f}">')
    w('<!-- Garten Netzgasse 31, Maßstab 1 : 100, 1 m = 20 px -->' if garten else '<!-- Lageplan Netzgasse 31, Maßstab 1 : 200, 1 m = 10 px -->')
    rect(BX, BY, BB, BH, P["hgruen"], "Nachbargärten und gegenüber die Grünfläche", 0)
    rect(BX, Y1, BB, 7, P["papier"], "Netzgasse, 7 m, Katzenkopfpflaster mit Rinne in der Mitte")
    w(f'<path d="M{BX} {Y1 + 3.5} L{BX + BB} {Y1 + 3.5}" stroke="{P["weg"]}" stroke-width="0.3"/><!-- Rinne -->')
    rect(X0, Y0, X1 - X0, Y1 - Y0, P["gruen"], "Grundstück 27 x 38 m, 1.026 m²", 0, 'fill-opacity="0.35"')
    rect(7.2, 1.5, 3.0, 7.2, P["weg"], "Stellplatz 3 x 7,2 m, Kies")
    rect(7.8, 3.2, 1.77, 3.92, P["papier"], "Renault 5, 3,92 x 1,77 m, Schnauze zum Garten")
    weg(f"M-0.8 {Y1} L-0.8 4.1", 1.4, "Weg vom Gartentor zur Haustür, 1,4 m")
    weg("M-0.8 6.2 L7.2 6.2", 1.0, "Weg vom Stellplatz zur Haustür")
    weg("M8.7 1.5 L8.7 -5.6 L2.5 -5.6", 1.0, "Weg am östlichen Giebel vorbei in den Garten")
    weg("M-0.8 6.2 L-7.9 6.2 L-7.9 -5.6 L2.5 -5.6", 1.0, "Weg an den Tonnen vorbei am westlichen Giebel in den Garten")
    weg("M1.5 -4.1 L1.5 -5.6 M2.5 -5.6 L2.5 -12.2", 1.0, "Weg von der Gartentür zum Netzschuppen")
    weg("M-3.8 -14.0 L-3.8 -5.6", 0.6, "Weg an den Beeten")
    rect(-HB / 2, -HT / 2, HB, HT, P["ziegel"], "Wohnhaus 13 x 8,2 m, Fischerhaus", 0.3)
    w(f'<path d="M{-HB / 2} 0 L{HB / 2} 0" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- First -->')
    rect(-3.9, 4.15, 1.8, 0.5, P["bau"], "Bank vor dem Haus, 1,8 m", 0.06)
    for i in range(4): rect(-7.15, -1.6 + 0.7 * i, 0.6, 0.6, P["bau"], "Mülltonne am westlichen Giebel", 0.06)
    rect(SX, SY, SB, ST, P["rot"], "Netzschuppen 5,5 x 3,5 m, Holz, schwedischrot", 0.25, 'fill-opacity="0.8"')
    rect(SX, SY + ST, SB, 1.6, P["weg"], "Vordach des Netzschuppens, 5,5 x 1,6 m", 0.12)
    for x, y, b, h in BEETE: rect(x, y, b, h, P["bau"], "Gemüsebeet 8 x 1,2 m", 0.1, 'fill-opacity="0.45"')
    rect(6.6, -11.5, 2.5, 2.0, P["bau"], "Beet mit Glockenblumen 2,5 x 2 m", 0.1, 'fill-opacity="0.3"')
    rect(0.2, -19.2, 4.5, 1.5, P["gruen"], "Moosbeet im Schatten des Schuppens 4,5 x 1,5 m", 0.1)
    baum(*APFEL, "Apfelbaum, Krone Ø 6 m"); baum(*BIRNE, "Birnbaum, Krone Ø 5,2 m"); baum(*KIRSCHE, "Kirschbaum, Krone Ø 6,4 m")
    graben(txt, w)
    if garten: gartenmoebel(rect, txt, w)
    w(f'<path d="M{X0} {Y1} L-1.6 {Y1} M0 {Y1} L7.2 {Y1} M10.2 {Y1} L{X1} {Y1} L{X1} {Y0} L{X0} {Y0} L{X0} {Y1}" fill="none" stroke="{P["bau"]}" stroke-width="0.25" stroke-dasharray="0.5 0.25"/><!-- niedriger Lattenzaun, offen am Gartentor und am Stellplatz -->')
    txt(-10, Y1 + (1.7 if garten else 5.6), "Netzgasse", 1.3, extra='font-style="italic"'); txt(0, Y1 + 9, "gegenüber die Grünfläche", 0.95, P["schrift2"], 'font-style="italic"')
    txt(0, -1.1, "Wohnhaus"); txt(0, 1.7, "13 × 8,2 m", 0.8); txt(-3, 5.55, "Bank", 0.75); txt(-9.3, 0, "Tonnen", 0.75, extra='transform="rotate(-90 -9.3 0)"')
    txt(8.95, 5.2, "Renault", 0.75, extra='transform="rotate(-90 8.95 5.2)"'); txt(11.6, 5.2, "Stellplatz", 0.75, extra='transform="rotate(-90 11.6 5.2)"')
    txt(2.45, -15.2, "Netzschuppen", 0.7, P["papier"]); txt(4.7, -11.2, "Vordach", 0.7, anker="middle"); txt(-8.5, -14.6, "Gemüse", 0.9)
    txt(7.85, -8.6, "Glockenblumen", 0.75); txt(2.45, -19.6, "Moos", 0.75); txt(-8, -18.6, "Apfel", 0.85); txt(-3.2, -20.7, "Birne", 0.85); txt(8, -17.9, "Kirsche", 0.85)
    txt(8.2, -27.3, "Wiese", 0.95, P["schrift2"], 'font-style="italic"')
    if garten:
        w(f'<g transform="translate(15 -29.5)"><path d="M0 -1 L0.4 .6 L0 0.3 L-0.4 .6 Z" fill="{P["kontur"]}"/></g><!-- Nordpfeil -->'); txt(15, -30.7, "N", .9)
        rect(BX, 11.2, BB, BY + BH - 11.2, P["papier"], "Fuß des Blatts", 0)
        w(f'<rect x="{X0}" y="13.1" width="5" height="0.2" fill="{P["kontur"]}"/><!-- Maßstabsleiste 5 m -->'); txt(X0 + 2.5, 12.8, "5 m", .7)
        txt(0, 15.4, "Netzgasse 31 · Garten (möbliert)", 1.3, extra='font-weight="bold"'); w('</svg>')
        return "\n".join(o)
    txt(-0.5, Y0 - 0.8, "27 m", 0.85, P["schrift2"]); txt(X0 - 0.6, -10, "38 m", 0.85, P["schrift2"], f'transform="rotate(-90 {X0 - 0.6} -10)"')
    w(f'<g transform="translate(16.2 -30)"><path d="M0 -1.9 L0.7 1 L0 0.5 L-0.7 1 Z" fill="{P["kontur"]}"/><text x="0" y="-2.2" font-family="Georgia, serif" font-size="1.1" text-anchor="middle" fill="{P["schrift"]}">N</text></g><!-- Nordpfeil -->')
    w(f'<rect x="{X0}" y="24" width="10" height="0.35" fill="{P["kontur"]}"/><!-- Maßstabsleiste 10 m -->'); txt(X0 + 5, 23.6, "10 m", 0.85)
    txt(-0.5, 27, "Netzgasse 31 · Lageplan", 1.4, extra='font-weight="bold"')
    w('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    if "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for g, n in ((False, "Netzgasse_31_Lageplan.svg"), (True, "Netzgasse_31_Garten.svg")):
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), "w", encoding="utf-8").write(blatt(g)); print(n)
