#!/usr/bin/env python3
"""Lageplan der Hofstelle des MacPherson-Hofs (bestätigt 15.12.2026).
1 Einheit = 1 m. Hofstelle 110 x 80 m, Norden oben, Nullpunkt oben links an der Nordwestecke der Hofstelle.
Aufruf: python3 MacPherson_Hof_Lageplan.py  ->  schreibt MacPherson_Hof_Lageplan.svg neben das Skript.
Keine Eingabedateien, kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Palette wie im Stadtplan (Plaene/Stadtplan_Skript.py)."""
import os, math

P = dict(gruen="#5f8a4a", hgruen="#8fa87a", wasser="#2f6b9e", kontur="#2a2622", schrift="#1a1a1a",
         schrift2="#5a584f", papier="#f4f1ea", weg="#cbbfa2", bau="#5c5442", acker="#d6cc9c",
         stein="#e8e4da", schiefer="#55595c", holz="#a8845a", rot="#8a1216")
RAND = 14                      # Rand um die Hofstelle in m
BW, BH = 110, 80               # Hofstelle in m
out = []
def w(s): out.append(s)
def rect(x, y, b, h, fill, kommentar, sw=0.4, extra=""):
    w(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {kommentar} -->')
def kreis(cx, cy, r, fill, kommentar):
    w(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{P["kontur"]}" stroke-width="0.4"/><!-- {kommentar} -->')
def txt(x, y, s, gr=2.2, farbe=None, kursiv=False, fett=False):
    w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{gr}" fill="{farbe or P["schrift"]}" text-anchor="middle"'
      f'{" font-style=\"italic\"" if kursiv else ""}{" font-weight=\"bold\"" if fett else ""}>{s}</text>')

w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-RAND} {-RAND} {BW + 2 * RAND} {BH + 2 * RAND + 10}" width="{(BW + 2 * RAND) * 10}" height="{(BH + 2 * RAND + 10) * 10}">')
w(f'<rect x="{-RAND}" y="{-RAND}" width="{BW + 2 * RAND}" height="{BH + 2 * RAND + 10}" fill="{P["hgruen"]}"/><!-- Weide und Wiese rund um die Hofstelle -->')
# Feldweg von Nordwesten (MacPherson-Hofweg, 4 m)
w(f'<path d="M{-RAND} {-RAND + 2} L-6 30 L0 39" fill="none" stroke="{P["weg"]}" stroke-width="4" stroke-linecap="round"/><!-- MacPherson-Hofweg, Feldweg 4 m, rund 1,8 km nach Nordwesten -->')
# Hofstelle
rect(0, 0, BW, BH, P["papier"], "Hofstelle 110 x 80 m, knapp 0,9 ha", sw=0.6, extra='stroke-dasharray="2 1"')
# Westteil an der Einfahrt: Wohnen, Laden, Obstgarten
rect(0, 0, 45, 33, P["gruen"], "Obstgarten mit Bauerngarten 45 x 33 m, hinter den beiden Wohnhäusern", sw=0.2, extra='fill-opacity="0.55"')
w(f'<path d="M0 36 L47 36 L47 42 L0 42 Z" fill="{P["weg"]}"/><!-- Hofeinfahrt von Westen, 6 m breit, gepflastert, mit Hoftor an der Grenze -->')
rect(25, 21, 16, 11, P["stein"], "Wohnhaus 16 x 11 m, Feldstein, weiß gekalkt, Schieferdach; Alison, Dónal, Cilian, Rhiannon", sw=0.6)
rect(5, 23, 10, 8, P["stein"], "Wohnhaus 2, 10 x 8 m, Feldstein, eingeschossig mit Dachkammer; Peadar und Nuala", sw=0.6)
w(f'<path d="M33 32 L33 36 M10 31 L10 36" stroke="{P["weg"]}" stroke-width="1.5"/><!-- Wege von der Einfahrt zu den Haustüren -->')
w(f'<rect x="17" y="24" width="2.5" height="1.25" fill="none" stroke="{P["kontur"]}" stroke-width="0.3" stroke-dasharray="0.6 0.4"/><!-- Flüssiggasbehälter, erdgedeckt, 1,2 t, 2,5 x 1,25 m, für die Gasherde beider Wohnhäuser (Entwurf) -->')
kreis(18.25, 24.6, 0.45, P["bau"], "Domschacht des Flüssiggasbehälters (Entwurf)")
rect(26, 45, 15, 11, P["stein"], "Hofladen mit Käserei und Reifekeller 15 x 11 m, Ladentür zum Parkplatz")
rect(3, 45, 20, 11, P["weg"], "Parkplatz für Besucher 20 x 11 m, sechs Stellplätze, Schotterrasen", sw=0.2)
for k in range(1, 6): w(f'<path d="M{3 + k * 20 / 6:.1f} 45 L{3 + k * 20 / 6:.1f} 51" stroke="{P["papier"]}" stroke-width="0.3"/>')
rect(0, 59, 45, 21, P["gruen"], "Wiese mit Linde und Bank vor dem Laden, Kräuter am Weg", sw=0.2, extra='fill-opacity="0.35"')
# Ostteil: Wirtschaft um den Hofplatz
rect(47, 25, 40, 30, P["weg"], "Hofplatz 40 x 30 m, Natursteinpflaster, Wendefläche für Lkw und Marktmobil", sw=0.2)
for x, y, b, h, k in ((47, 20, 61, 5, "Fahrweg vor Scheune und Maschinenhalle, 5 m, an die Tore"),
                      (87, 25, 9, 33, "Fahrweg an der Ostseite, 9 m, zum Schaf- und Ziegenstall, zum BHKW und zur Mistplatte"),
                      (47, 55, 50, 3, "Vorplatz am Laufstall, 3 m, an die Tore des Futtertischs"),
                      (96, 55, 3, 7, "Zufahrt zu Fermenter und Mistplatte")):
    w(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{P["weg"]}"/><!-- {k}, Natursteinpflaster -->')
rect(48, 3, 30, 18, P["stein"], "Scheune 30 x 18 m, Feldstein, Heuboden und Werkstattecke")
rect(80, 4, 28, 15, P["holz"], "Maschinenhalle 28 x 15 m, Holz auf Steinsockel, drei Tore zum Hof")
rect(97, 24, 11, 22, P["holz"], "Stall für Schafe und Ziegen 11 x 22 m, mit Auslauf nach Osten")
rect(47, 58, 40, 20, P["holz"], "Laufstall für die Rinder 40 x 20 m, Winterstall, Futtertisch in der Mitte")
rect(89, 62, 10, 15, P["bau"], "Mistplatte 10 x 15 m mit Mauer", extra='fill-opacity="0.55"')
kreis(104.5, 58, 5, P["acker"], "Fermenter der Biogasanlage, Ø 10 m")
kreis(104.5, 71.5, 5, P["acker"], "Gärrestlager, Ø 10 m, abgedeckt")
rect(89, 50, 8, 5, P["stein"], "BHKW-Häuschen der Biogasanlage 8 x 5 m, Nahwärme zu Käserei und beiden Wohnhäusern")
# Beschriftung
for x, y, s in ((63, 12.5, "Scheune"), (94, 12, "Maschinenhalle"), (33, 27, "Wohnhaus"), 
                (33.5, 50, "Hofladen"), (33.5, 53, "Käserei"), (13, 54, "Parkplatz"), (67, 68.5, "Laufstall Rinder"),
                (102.5, 34, "Schafe"), (102.5, 37, "Ziegen"), (94, 70, "Mist"), (67, 41, "Hofplatz"),
                (22, 10, "Obstgarten"), (18.25, 27.3, "Gas"), (22, 70, "Wiese mit Linde"), (93, 53.3, "BHKW"), (20, 39.8, "Einfahrt")):
    txt(x, y, s)
for x, y, s in ((104.5, 58.6, "Fermenter"), (104.5, 72.1, "Gärrest"), (10, 27.6, "Wohnhaus 2")):
    txt(x, y, s, 1.7)
txt(-9, 24, "Hofweg", 2.2, P["schrift2"], kursiv=True)
# Nordpfeil und Maßstab
w(f'<path d="M{BW + 8} {-10} l-2 5 l4 0 z" fill="{P["kontur"]}"/><!-- Nordpfeil -->'); txt(BW + 8, -2, "N", 2.4)
w(f'<rect x="0" y="{BH + RAND - 4}" width="20" height="1" fill="{P["kontur"]}"/><!-- Maßstab 20 m -->'); txt(10, BH + RAND - 5, "20 m", 2)
txt(BW / 2, BH + RAND + 4, "MacPherson-Hof · Lageplan der Hofstelle", 3, fett=True)
w('</svg>')
ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "MacPherson_Hof_Lageplan.svg")
open(ziel, "w", encoding="utf-8").write("\n".join(out))
print(ziel)
