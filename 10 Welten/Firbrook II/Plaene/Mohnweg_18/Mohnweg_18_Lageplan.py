#!/usr/bin/env python3
"""Lageplan (1 : 200, 1 m = 10 px) und möblierter Garten (1 : 100, 1 m = 20 px) von Mohnweg 18, Kirchacker.
Hausachsen: Nullpunkt = Hausmitte im Stadtplan (13885 / 12093), x nach Südosten entlang des Mohnwegs, y nach Südwesten
in den Garten. Die Straße liegt oben, Norden ist um 33 Grad nach links gedreht (Nordpfeil).
Haus und Schuppen nach Lage und Größe wie im Stadtplan; Anbau, Stellplätze, Zäune und Grenzen neu.
Aufruf: python3 Mohnweg_18_Lageplan.py            ->  Mohnweg_18_Lageplan.svg und Mohnweg_18_Garten.svg neben dem Skript
        python3 Mohnweg_18_Lageplan.py --pruefen  ->  Möbel auf ihrer Fläche, Überschneidungen, freie Wege von 0,75 m
Kein Zufall."""
import math, os, sys
# Palette (Leitfaden Pläne): Grün #5f8a4a · helles Grün #8fa87a · Kontur #2a2622 · Schrift #1a1a1a / #5a584f
# Papier #f4f1ea · Weg #cbbfa2 · Bau #5c5442 · Ziegel hell #c07a52
P = dict(gruen="#5f8a4a", hgruen="#8fa87a", kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f",
         papier="#f4f1ea", rot="#8a1216", weg="#cbbfa2", bau="#5c5442", ziegel="#c07a52")
X0, X1, Y0, Y1 = -19.0, 17.0, -8.4, 31.6          # Grundstück 36 x 40 m = 1.440 m²
HB, HT = 8.3, 6.3                                  # Haus
AB, AT = 5.5, 4.6                                  # Anbau am nordwestlichen Giebel
BX, BY, BB, BH = -23, -17, 44, 58                  # Blatt
# Gartenmöbel: Fläche, Name, x, y, Breite, Tiefe
TERRASSE, GRILLPLATZ = (-3.0, 3.15, 6.0, 3.5), (-13.5, 8.5, 4.5, 4.5)
SCHALE = (-10.7, 10.1, 0.4)                        # Feuerschale 80 cm: Mitte, Radius
MOEBEL = [("Terrasse", "Lounge, Rücken zur Hauswand", -2.95, 3.2, 1.75, .75), ("Terrasse", "Lounge, kurze Seite", -2.95, 3.95, .75, .7),
          ("Terrasse", "Loungetisch", -1.95, 4.1, .6, .5),
          ("Terrasse", "Bank am Tisch, Hausseite", .6, 4.95, 2.3, .35), ("Terrasse", "Tisch 2,4 x 0,8 m", .55, 5.35, 2.4, .8), ("Terrasse", "Bank am Tisch, Gartenseite", .6, 6.2, 2.3, .35),
          ("Grillplatz", "gemauerter Grill, 1,90 m breit", -12.2, 12.1, 1.9, .8), ("Grillplatz", "Theke 2,0 x 0,5 m", -13.4, 10.9, .5, 2.0), ("Grillplatz", "Stehtisch, 70 cm", -9.95, 12.15, .7, .7),
          ("Rasen", "Liegestuhl", -2.8, 7.3, .6, 1.2), ("Rasen", "Liegestuhl", -1.9, 7.3, .6, 1.2), ("Rasen", "Hundehütte mit Flachdach 1,2 x 0,9 m", -4.9, 18.4, 1.2, .9)]
SITZE = [(a, l) for a, l in ((190, .4), (225, 1.2), (270, 1.2), (315, 1.2), (350, .4))]   # um die Feuerschale: Winkel, Länge (0,4 = Baumstamm)
def pruefe():
    f = []; fl = {"Terrasse": TERRASSE, "Grillplatz": GRILLPLATZ}
    for i, (k, n, x, y, b, h) in enumerate(MOEBEL):
        q = fl.get(k)
        if q and not (q[0] <= x and q[1] <= y and x + b <= q[0] + q[2] + 1e-6 and y + h <= q[1] + q[3] + 1e-6): f.append(f"{n} steht über {k} hinaus")
        for _, n2, x2, y2, b2, h2 in MOEBEL[i + 1:]:
            if x < x2 + b2 - .01 and x2 < x + b - .01 and y < y2 + h2 - .01 and y2 < y + h - .01: f.append(f"{n} / {n2} überschneiden sich")
    # Wege über Terrasse und Grillplatz, 0,75 m breit: (Name, Punkte)
    hind = [m[2:] for m in MOEBEL]
    sitz = [(SCHALE[0] + 1.45 * math.cos(math.radians(a)), SCHALE[1] + 1.45 * math.sin(math.radians(a)), l) for a, l in SITZE]
    for n, pts in (("Terrassentür – Schuppen", [(0, 4.1), (0, 9)]), ("Terrassentür – Seitenweg", [(0, 4.35), (4, 4.35)]), ("Terrassentür – Grillplatz", [(-.3, 4.35), (-.9, 5.3), (-3.4, 5.4)]), ("Eingang Grillplatz – Grill", [(-8.8, 11.4), (-11.5, 11.65)])):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for t in range(41):
                px, py = x0 + (x1 - x0) * t / 40, y0 + (y1 - y0) * t / 40
                eng = [m for m in hind if math.hypot(max(m[0] - px, 0, px - m[0] - m[2]), max(m[1] - py, 0, py - m[1] - m[3])) < .37]
                if eng or math.hypot(px - SCHALE[0], py - SCHALE[1]) < SCHALE[2] + .37 or any(math.hypot(px - a, py - b) < .2 + .37 for a, b, _ in sitz):
                    f.append(f"Weg {n} verstellt bei {px:.1f}, {py:.1f}"); break
    return f
def blatt(garten):
    o = []; w = o.append
    def rect(x, y, b, h, fill, k, sw=0.12, extra=""):
        w(f'<rect x="{x:.2f}" y="{y:.2f}" width="{b:.2f}" height="{h:.2f}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
    def txt(x, y, s, gr=0.95, farbe=None, extra="", anker="middle"):
        w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="{anker}" {extra}>{s}</text>')
    def baum(x, y, r, k):
        w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{P["gruen"]}" fill-opacity="0.75" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- {k} -->')
        w(f'<circle cx="{x}" cy="{y}" r="0.2" fill="{P["bau"]}"/>')
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{BX} {BY} {BB} {BH}" width="{BB * (20 if garten else 10)}" height="{BH * (20 if garten else 10)}">')
    w('<!-- Garten Mohnweg 18, möbliert, Maßstab 1 : 100, 1 m = 20 px -->' if garten else '<!-- Lageplan Mohnweg 18, Maßstab 1 : 200, 1 m = 10 px -->')
    rect(BX, BY, BB, BH, P["hgruen"], "Wiese ringsum", 0)
    rect(BX, Y0 - 6, BB, 6, P["papier"], "Mohnweg, Wohnstraße 6 m, Asphalt mit Grasrändern")
    rect(X0, Y0, X1 - X0, Y1 - Y0, P["gruen"], "Grundstück 36 x 40 m, 1.440 m²", 0, 'fill-opacity="0.35"')
    rect(6, Y0, 6, 6.5, P["weg"], "Kiesfläche 6 x 6,5 m, zwei Stellplätze nebeneinander")
    rect(6.5, Y0 + 0.7, 1.91, 5.10, P["papier"], "Dodge Charger 5,10 x 1,91 m, Schnauze zur Straße")
    rect(9.45, Y0 + 0.8, 1.98, 4.93, P["papier"], "Toyota Land Cruiser 4,93 x 1,98 m, Schnauze zur Straße")
    w(f'<path d="M1.5 {Y0} L1.5 -5.65" stroke="{P["weg"]}" stroke-width="1.4"/><!-- Weg vom Gartentor zur Veranda, 1,4 m -->')
    w(f'<path d="M1.5 -6.5 L6 -6.5" stroke="{P["weg"]}" stroke-width="1.2"/><!-- Weg vom Stellplatz zur Veranda -->')
    w(f'<path d="M5.2 -6.5 L5.2 4.35 L3 4.35" fill="none" stroke="{P["weg"]}" stroke-width="1.0"/><!-- Weg am südöstlichen Giebel entlang in den Garten, mit Gartentür -->')
    rect(-HB / 2 - AB, -AT / 2, AB, AT, P["ziegel"], "Anbau 5,5 x 4,6 m, früherer Ziegenstall", 0.25, 'fill-opacity="0.75"')
    rect(-HB / 2, -HT / 2, HB, HT, P["ziegel"], "Wohnhaus 8,3 x 6,3 m, Holzhaus der 1920er-Jahre", 0.3)
    w(f'<path d="M{-HB / 2} 0 L{HB / 2} 0" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- First -->')
    rect(-0.2, -HT / 2 - 1.6, 3.4, 1.6, P["papier"], "Veranda 3,4 x 1,6 m, überdacht")
    rect(0.8, -HT / 2 - 2.5, 1.4, 0.9, P["weg"], "drei Stufen zur Veranda")
    rect(-3, HT / 2, 6, 3.5, P["weg"], "Terrasse 6 x 3,5 m")
    w(f'<path d="M-3 5.4 L-9 11.4" stroke="{P["weg"]}" stroke-width="1.0"/><!-- Weg von der Terrasse zum Grillplatz -->')
    rect(-13.5, 8.5, 4.5, 4.5, P["weg"], "Grillplatz 4,5 x 4,5 m, gepflastert")
    rect(-12.2, 12.1, 1.9, 0.8, P["ziegel"] if garten else P["bau"], "gemauerter Grill, 1,90 m breit")
    w(f'<circle cx="{SCHALE[0]}" cy="{SCHALE[1]}" r="{SCHALE[2]}" fill="{P["bau"]}"/><!-- Feuerschale 80 cm -->')
    w(f'<path d="M0 6.6 L0 17.5" stroke="{P["weg"]}" stroke-width="1.0"/><!-- Weg zum Schuppen -->')
    rect(-2.7, 17.5, 5.4, 4.7, P["bau"], "Schuppen 5,4 x 4,7 m, Holz", 0.25, 'fill-opacity="0.75"')
    rect(7, 9, 6, 5, P["bau"], "Beet mit Rhabarber und Johannisbeeren 6 x 5 m", 0.1, 'fill-opacity="0.35"')
    baum(-12.5, 25, 3.5, "Birke, Krone Ø 7 m"); baum(11, 25, 3, "Apfelbaum, Krone Ø 6 m"); baum(-14, -5, 2.2, "Eberesche im Vorgarten, Krone Ø 4,4 m")
    # Wildblumen am Zaun, 1,2 m breit: Streifen und Mohnblüten in festem Raster
    rect(15.7, 1, 1.2, 30.5, P["hgruen"], "Wildblumenstreifen mit Mohn, 1,2 x 30,5 m", 0.05)
    for i in range(38): w(f'<circle cx="{16.05 + .5 * (i % 2)}" cy="{1.5 + .8 * i:.1f}" r="0.15" fill="{P["rot"]}"/><!-- Mohn -->')
    w(f'<ellipse cx="-10.6" cy="22.9" rx="0.8" ry="0.6" fill="{P["bau"]}" fill-opacity="0.8"/><!-- Gojiras Kuhle unter der Birke -->')
    if garten:
        for _, n, x, y, b, h in MOEBEL:
            if "Grill," in n: continue
            if "Stehtisch" in n: w(f'<circle cx="{x + b / 2:.2f}" cy="{y + h / 2:.2f}" r="{b / 2}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- {n} -->')
            else: rect(x, y, b, h, P["papier"], n, 0.05)
        for a, l in SITZE:
            x, y = SCHALE[0] + 1.45 * math.cos(math.radians(a)), SCHALE[1] + 1.45 * math.sin(math.radians(a))
            if l < .5: w(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="0.2" fill="{P["bau"]}"/><!-- Baumstamm als Hocker -->')
            else: w(f'<rect x="{-l / 2}" y="-0.18" width="{l}" height="0.36" transform="translate({x:.2f} {y:.2f}) rotate({a + 90})" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="0.05"/><!-- alte Holzbank -->')
        rect(-3.15, 17.7, 0.4, 3.2, P["bau"], "Brennholzstapel unter dem Dachüberstand", 0.05)
        for x, y, t, an in ((-3.2, 4.5, "Loungeecke", "end"), (3.2, 5.9, "langer Tisch", "start"), (-2.0, 9.2, "Liegestühle", "middle"), (-14, 12.2, "Theke", "end"), (-8.8, 12.7, "Stehtisch", "start"), (-10.7, 8.1, "Bänke, Feuerschale", "middle"), (-4.3, 20.1, "Hütte", "middle"), (-8.8, 23.1, "Gojiras Kuhle", "start"), (15.3, 17, "Wildblumen", "end"), (-3.4, 21.3, "Holz", "end")):
            txt(x, y, t, 0.65, anker=an)
    # Zäune
    w(f'<path d="M{X0} {Y0} L0.6 {Y0} M2.4 {Y0} L6 {Y0} M12 {Y0} L{X1} {Y0}" stroke="{P["bau"]}" stroke-width="0.25" stroke-dasharray="0.5 0.25"/><!-- Lattenzaun zur Straße, offen am Gartentor und an den Stellplätzen -->')
    w(f'<path d="M{-HB / 2 - AB} 0 L{X0} 0 L{X0} {Y1} L{X1} {Y1} L{X1} 0 L5.7 0 M4.7 0 L{HB / 2} 0" fill="none" stroke="{P["kontur"]}" stroke-width="0.25"/><!-- Gartenzaun 1,80 m rund um den hinteren Garten, Gartentür am südöstlichen Giebel -->')
    w(f'<path d="M{X0} 0 L{X0} {Y0} M{X1} 0 L{X1} {Y0}" stroke="{P["bau"]}" stroke-width="0.25" stroke-dasharray="0.5 0.25"/><!-- Lattenzaun an den Seiten des Vorgartens -->')
    txt(-1, Y0 - 2.7, "Mohnweg", 1.3, extra='font-style="italic"'); txt(-1, Y0 - 6.9, "gegenüber die Ziegenweide", 0.95, P["schrift2"], 'font-style="italic"')
    txt(0, -1.1, "Wohnhaus"); txt(0, 1.6, "8,3 × 6,3 m", 0.8); txt(-6.9, 0.1, "Anbau"); txt(-6.9, 1.3, "5,5 × 4,6 m", 0.8)
    txt(1.5, -3.65, "Veranda", 0.75); txt(*((-6.1, 3.5, "Terrasse", 0.9) if garten else (0, 5.2, "Terrasse", 0.9))); txt(9, -0.9, "Stellplätze", 0.9)
    txt(7.45, -5, "Charger", 0.75, extra='transform="rotate(-90 7.45 -5)"'); txt(10.5, -5, "Land Cruiser", 0.75, extra='transform="rotate(-90 10.5 -5)"')
    txt(-11.2, 14.2, "Grillplatz", 0.9); txt(0, 20.1, "Schuppen", 0.9, P["papier"]); txt(10, 15.1, "Beet", 0.9)
    txt(-12.5, 29.4, "Birke", 0.9); txt(11, 28.9, "Apfelbaum", 0.9); txt(-14, -2, "Eberesche", 0.9); txt(0, 28, "Rasen", 0.95, P["schrift2"], 'font-style="italic"')
    # Maße, Nordpfeil, Maßstab, Titel
    txt(-1, Y1 + 1.2, "36 m", 0.85, P["schrift2"]); txt(X0 - 0.6, 12, "40 m", 0.85, P["schrift2"], f'transform="rotate(-90 {X0 - 0.6} 12)"')
    w(f'<g transform="translate(18.6 -10) rotate(-33)"><path d="M0 -1.9 L0.7 1 L0 0.5 L-0.7 1 Z" fill="{P["kontur"]}"/><text x="0" y="-2.2" font-family="Georgia, serif" font-size="1.1" text-anchor="middle" fill="{P["schrift"]}">N</text></g><!-- Nordpfeil -->')
    w(f'<rect x="{X0}" y="{Y1 + 4}" width="10" height="0.35" fill="{P["kontur"]}"/><!-- Maßstabsleiste 10 m -->'); txt(X0 + 5, Y1 + 3.6, "10 m", 0.85)
    txt(-1, Y1 + 7.5, "Mohnweg 18 · " + ("Garten" if garten else "Lageplan"), 1.4, extra='font-weight="bold"')
    w('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    if "--pruefen" in sys.argv:
        b = pruefe(); print("\n".join(b)); print(f"{len(b)} Befunde")
    else:
        for g, n in ((False, "Mohnweg_18_Lageplan.svg"), (True, "Mohnweg_18_Garten.svg")):
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), "w", encoding="utf-8").write(blatt(g)); print(n)
