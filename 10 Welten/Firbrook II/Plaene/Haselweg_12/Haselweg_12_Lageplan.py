#!/usr/bin/env python3
"""Lageplan Haselweg 12, Unterstadt, Maßstab 1 : 200, 1 m = 10 px.
Hausachsen: Nullpunkt = Hausmitte im Stadtplan (14332 / 10559), x nach Norden entlang des Haselwegs, y nach Osten in den
Garten. Die Straße liegt oben, Norden ist um 78 Grad nach rechts gedreht (Nordpfeil).
Haus und Scheune nach Lage und Größe wie im Stadtplan; Grenzen, Zufahrt, Hof, Sauna, Hühnerstall und Garten neu.
Aufruf: python3 Haselweg_12_Lageplan.py  ->  Haselweg_12_Lageplan.svg neben dem Skript. Kein Zufall."""
import os
# Palette (Leitfaden Pläne): Grün #5f8a4a · helles Grün #8fa87a · Kontur #2a2622 · Schrift #1a1a1a / #5a584f
# Papier #f4f1ea · Weg #cbbfa2 · Bau #5c5442 · Akzent Rot #8a1216
P = dict(gruen="#5f8a4a", hgruen="#8fa87a", kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f",
         papier="#f4f1ea", rot="#8a1216", weg="#cbbfa2", bau="#5c5442")
X0, X1, Y0, Y1 = -15.0, 23.0, -11.5, 43.5         # Grundstück 38 x 55 m = 2.090 m²
HB, HT = 10.2, 6.3                                 # Haus
BX, BY, BB, BH = -20, -22, 50, 76                  # Blatt
WEIDE = 28.5                                       # Mauer zwischen Garten und Schafweide

def blatt():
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
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{BX} {BY} {BB} {BH}" width="{BB * 10}" height="{BH * 10}">')
    w('<!-- Lageplan Haselweg 12, Maßstab 1 : 200, 1 m = 10 px -->')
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
    rect(4.0, 14.9, 1.0, 3.7, P["papier"], "steinerne Außentreppe zur Scheunenwohnung, 13 Stufen, oben Podest")
    for i in range(1, 13): w(f'<path d="M4 {14.9 + i * 2.9 / 12:.2f} L5 {14.9 + i * 2.9 / 12:.2f}" stroke="{P["kontur"]}" stroke-width="0.05"/>')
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
    baum(-10, 23.5, 2.8, "Apfelbaum, Krone Ø 5,6 m"); baum(-1.5, 24, 2.6, "Birnbaum, Krone Ø 5,2 m"); baum(15, 24.8, 2.2, "Zwetschgenbaum, Krone Ø 4,4 m")
    rect(21.6, Y0 + 1, 1.2, WEIDE - Y0 - 1.6, P["gruen"], "Haselhecke an der Nordgrenze", 0.08)
    # Mauern
    mauer(f"M{X0} {Y0} L-0.7 {Y0} M0.7 {Y0} L6.3 {Y0} M9.8 {Y0} L{X1} {Y0}", "Trockenmauer zur Straße, offen an Gartenpforte und Zufahrt")
    mauer(f"M{X0} {Y0} L{X0} {Y1} L{X1} {Y1} L{X1} {Y0}", "Trockenmauer ringsum")
    mauer(f"M{X0} {WEIDE} L6.2 {WEIDE} M8.8 {WEIDE} L{X1} {WEIDE}", "Trockenmauer vor der Schafweide, mit Holzgatter 2,6 m")
    w(f'<path d="M6.2 {WEIDE} L8.8 {WEIDE}" stroke="{P["rot"]}" stroke-width="0.2"/><!-- Holzgatter -->')
    # Beschriftung
    txt(4, Y0 - 2.6, "Haselweg", 1.3, extra='font-style="italic"'); txt(4, Y0 - 7, "gegenüber Nr. 15 und 17, dahinter die Streuobstwiese", 0.95, P["schrift2"], 'font-style="italic"')
    txt(0, -0.9, "Wohnhaus", 0.95, P["papier"]); txt(0, 1.5, "10,2 × 6,3 m", 0.8, P["papier"])
    txt(0.45, 16.7, "Scheune", 0.95, P["papier"]); txt(0.45, 18, "7,1 × 4,1 m", 0.8, P["papier"]); txt(5.3, 19.7, "Treppe", 0.75)
    txt(2.2, 9.3, "Hof", 1.0); txt(9.64, 8.35, "Campervan", 0.8, extra='transform="rotate(-90 9.64 8.35) translate(0 0.28)"')
    txt(8.05, -4, "Zufahrt", 0.85, extra='transform="rotate(-90 8.05 -4) translate(0 0.28)"')
    txt(-10.5, 18.6, "Sauna", 0.9); txt(16.5, 22, "Hühner", 0.9); txt(-10.3, 0.2, "Bernadettes Garten", 0.9)
    txt(-10, 27.3, "Apfel", 0.85); txt(-1.5, 27.6, "Birne", 0.85); txt(15, 27.75, "Zwetschge", 0.85)
    txt(4, 36.5, "Schafweide", 1.1); txt(5.9, 27.7, "Gatter", 0.75, anker="end")
    txt(20.9, 2, "Haselhecke", 0.85, extra='transform="rotate(-90 20.9 2)"'); txt(-8, -6.5, "Vorgarten", 0.9)
    # Maße, Nordpfeil, Maßstab, Titel
    txt(4, Y1 + 1.4, "38 m", 0.85, P["schrift2"]); txt(X0 - 0.7, 16, "55 m", 0.85, P["schrift2"], f'transform="rotate(-90 {X0 - 0.7} 16)"')
    w(f'<g transform="translate(26 -8) rotate(78)"><path d="M0 -1.9 L0.7 1 L0 0.5 L-0.7 1 Z" fill="{P["kontur"]}"/></g><!-- Nordpfeil -->'); txt(28.7, -8.2, "N", 1.1)
    w(f'<rect x="{X0}" y="{Y1 + 4}" width="10" height="0.35" fill="{P["kontur"]}"/><!-- Maßstabsleiste 10 m -->'); txt(X0 + 5, Y1 + 3.6, "10 m", 0.85)
    txt(4, Y1 + 7.8, "Haselweg 12 · Lageplan", 1.4, extra='font-weight="bold"')
    w('</svg>')
    return "\n".join(o)

if __name__ == "__main__":
    n = "Haselweg_12_Lageplan.svg"
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), "w", encoding="utf-8").write(blatt()); print(n)
