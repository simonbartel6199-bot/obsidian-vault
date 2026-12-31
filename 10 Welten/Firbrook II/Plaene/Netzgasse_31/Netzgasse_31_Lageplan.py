#!/usr/bin/env python3
"""Lageplan (1 : 200, 1 m = 10 px) von Netzgasse 31, Altwiek, Fischerwiek.
Hausachsen: Nullpunkt = Hausmitte im Stadtplan (10811,5 / 11629,3), x nach Osten entlang der Netzgasse, y nach Süden zur
Gasse. Norden ist oben, die Gasse liegt unten.
Haus und Netzschuppen nach Lage und Größe wie im Stadtplan; Grenzen, Stellplatz, Wege, Beete und Bäume neu.
Aufruf: python3 Netzgasse_31_Lageplan.py   ->  Netzgasse_31_Lageplan.svg neben dem Skript
Kein Zufall."""
import os
# Palette (Leitfaden Pläne): Grün #5f8a4a · helles Grün #8fa87a · Kontur #2a2622 · Schrift #1a1a1a / #5a584f
# Papier #f4f1ea · Weg #cbbfa2 · Bau #5c5442 · Akzent Rot #8a1216 · Ziegel hell #c07a52
P = dict(gruen="#5f8a4a", hgruen="#8fa87a", kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f",
         papier="#f4f1ea", rot="#8a1216", weg="#cbbfa2", bau="#5c5442", ziegel="#c07a52")
X0, X1, Y0, Y1 = -14.0, 13.0, -29.3, 8.7           # Grundstück 27 x 38 m = 1.026 m²
HB, HT = 13.0, 8.2                                  # Haus
SX, SY, SB, ST = -0.3, -17.3, 5.5, 3.5              # Netzschuppen
BX, BY, BB, BH = -19, -35, 38, 63                   # Blatt
BEETE = [(-12.5, y, 8.0, 1.2) for y in (-14.0, -12.2, -10.4, -8.6)]
def blatt():
    o = []; w = o.append
    def rect(x, y, b, h, fill, k, sw=0.12, extra=""):
        w(f'<rect x="{x:.2f}" y="{y:.2f}" width="{b:.2f}" height="{h:.2f}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
    def txt(x, y, s, gr=0.95, farbe=None, extra="", anker="middle"):
        w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="{anker}" {extra}>{s}</text>')
    def baum(x, y, r, k):
        w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{P["gruen"]}" fill-opacity="0.75" stroke="{P["kontur"]}" stroke-width="0.1"/><!-- {k} -->')
        w(f'<circle cx="{x}" cy="{y}" r="0.2" fill="{P["bau"]}"/>')
    def weg(d, b, k): w(f'<path d="{d}" fill="none" stroke="{P["weg"]}" stroke-width="{b}"/><!-- {k} -->')
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{BX} {BY} {BB} {BH}" width="{BB * 10}" height="{BH * 10}">')
    w('<!-- Lageplan Netzgasse 31, Maßstab 1 : 200, 1 m = 10 px -->')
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
    baum(-8, -22.5, 3.0, "Apfelbaum, Krone Ø 6 m"); baum(-1, -25.3, 2.6, "Birnbaum, Krone Ø 5,2 m"); baum(8, -22, 3.2, "Kirschbaum, Krone Ø 6,4 m")
    w(f'<path d="M{X0} {Y1} L-1.6 {Y1} M0 {Y1} L7.2 {Y1} M10.2 {Y1} L{X1} {Y1} L{X1} {Y0} L{X0} {Y0} L{X0} {Y1}" fill="none" stroke="{P["bau"]}" stroke-width="0.25" stroke-dasharray="0.5 0.25"/><!-- niedriger Lattenzaun, offen am Gartentor und am Stellplatz -->')
    txt(-10, Y1 + 5.6, "Netzgasse", 1.3, extra='font-style="italic"'); txt(0, Y1 + 9, "gegenüber die Grünfläche", 0.95, P["schrift2"], 'font-style="italic"')
    txt(0, -1.1, "Wohnhaus"); txt(0, 1.7, "13 × 8,2 m", 0.8); txt(-3, 5.55, "Bank", 0.75); txt(-9.3, 0, "Tonnen", 0.75, extra='transform="rotate(-90 -9.3 0)"')
    txt(8.95, 5.2, "Renault", 0.75, extra='transform="rotate(-90 8.95 5.2)"'); txt(11.6, 5.2, "Stellplatz", 0.75, extra='transform="rotate(-90 11.6 5.2)"')
    txt(2.45, -15.2, "Netzschuppen", 0.7, P["papier"]); txt(4.7, -11.2, "Vordach", 0.7, anker="middle"); txt(-8.5, -14.6, "Gemüse", 0.9)
    txt(7.85, -8.6, "Glockenblumen", 0.75); txt(2.45, -19.6, "Moos", 0.75); txt(-8, -18.6, "Apfel", 0.85); txt(-1, -21.9, "Birne", 0.85); txt(8, -17.9, "Kirsche", 0.85)
    txt(5, -27.6, "Wiese", 0.95, P["schrift2"], 'font-style="italic"')
    txt(-0.5, Y0 - 0.8, "27 m", 0.85, P["schrift2"]); txt(X0 - 0.6, -10, "38 m", 0.85, P["schrift2"], f'transform="rotate(-90 {X0 - 0.6} -10)"')
    w(f'<g transform="translate(16.2 -30)"><path d="M0 -1.9 L0.7 1 L0 0.5 L-0.7 1 Z" fill="{P["kontur"]}"/><text x="0" y="-2.2" font-family="Georgia, serif" font-size="1.1" text-anchor="middle" fill="{P["schrift"]}">N</text></g><!-- Nordpfeil -->')
    w(f'<rect x="{X0}" y="24" width="10" height="0.35" fill="{P["kontur"]}"/><!-- Maßstabsleiste 10 m -->'); txt(X0 + 5, 23.6, "10 m", 0.85)
    txt(-0.5, 27, "Netzgasse 31 · Lageplan", 1.4, extra='font-weight="bold"')
    w('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    n = "Netzgasse_31_Lageplan.svg"
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), "w", encoding="utf-8").write(blatt()); print(n)
