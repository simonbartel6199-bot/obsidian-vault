#!/usr/bin/env python3
"""Lageplan und Garten Blandovikastraße 3 in Glenhaven (Tristan Gallant).

1 Einheit = 1 m, Norden oben. Grundstück 20 x 40 m, die Straße im Süden (y > 40).
Haus 10 x 7,5 m mit Veranda 10 x 2,5 m davor (zusammen 10 x 10 m, wie im Stadtplan), Lage nach dem Stadtplan:
Nr. 1 im Westen, Nr. 5 im Osten, Schuppen 6 x 4 m hinter dem Haus. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung. Nur Python 3.

Aufruf:  python3 Blandovikastrasse_3_Lageplan.py      schreibt Blandovikastrasse_3_Lageplan.svg neben das Skript
"""
import os

HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", rasen="#cfdcb4",
         kies="#ddd2b8", platten="#cbbfa2", holz="#c9a77c", haus="#b98d5f", veranda="#cbbfa2", gruen="#2f5a3a",
         beere="#a7577a", strasse="#e8e4da", baum="#7f9a62", fichte="#4f6f45", technik="#9aa3a8", glas="#9fc3d9")
o = []
def w(s): o.append(s)
def rect(x, y, b, h, f, k, sw=0.05, extra=""):
    w(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{f}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
def kreis(x, y, r, f, k, sw=0.05):
    w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{P["kontur"]}" stroke-width="{sw}"/><!-- {k} -->')
def txt(x, y, t, g=0.7, f=None, kursiv=False, fett=False):
    w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{g}" text-anchor="middle" fill="{f or P["schrift"]}"'
      f'{" font-style=\"italic\"" if kursiv else ""}{" font-weight=\"bold\"" if fett else ""}>{t}</text>')

GB, GT = 20.0, 40.0
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -3 28 52" width="840" height="1560">')
w(f'<rect x="-4" y="-3" width="28" height="52" fill="{P["papier"]}"/>')
rect(0, 0, GB, GT, P["rasen"], "Grundstück 20 x 40 m, rund 800 m², Rasen zum Toben für Nuka", sw=0.12)
rect(-4, 40, 28, 6, P["strasse"], "Blandovikastraße mit Gehweg", sw=0)
txt(10.0, 44.0, "Blandovikastraße", 0.9, P["schrift2"], kursiv=True)
txt(-2.0, 20, "Nr. 1", 0.55, P["schrift2"], kursiv=True)
txt(22.0, 20, "Nr. 5", 0.55, P["schrift2"], kursiv=True)
# Zaun aus Rundhölzern um den Garten (gestrichelt), niedriger Zaun an der Straße
w(f'<path d="M0,23 L0,0 L20,0 L20,40" fill="none" stroke="#8a6a48" stroke-width="0.15" stroke-dasharray="0.5 0.3"/><!-- Zaun aus Rundhölzern um den Garten -->')
w(f'<path d="M4.4,40 L9.0,40 M10.4,40 L20,40" fill="none" stroke="#8a6a48" stroke-width="0.12" stroke-dasharray="0.3 0.2"/><!-- niedriger Zaun aus Rundhölzern an der Straße -->')
# Einfahrt und Unterstand
rect(0.2, 23.0, 4.2, 17.0, P["kies"], "Einfahrt aus Kies von der Straße")
rect(0.3, 23.0, 4.0, 12.0, "none", "Unterstand aus Rundholz mit Schindeldach, 4 x 12 m", sw=0.12, extra='stroke-dasharray="0.4 0.25"')
rect(1.2, 24.0, 2.2, 6.0, "none", "Sunlight IBEX auf VW Crafter, 5,99 m, hinten unter dem Unterstand", sw=0.06)
txt(2.3, 27.3, "Camper", 0.5, P["schrift2"])
rect(1.3, 30.4, 1.9, 4.7, "none", "Renault Rafale, 4,71 m, vorn an der Wallbox", sw=0.06)
txt(2.25, 33.0, "Rafale", 0.5, P["schrift2"])
rect(4.0, 34.6, 0.25, 0.35, P["kontur"], "Wallbox am vorderen Pfosten des Unterstands")
rect(0.3, 22.7, 4.0, 0.3, "#8a6a48", "Tor von der Einfahrt in den Garten")
# Haus, Veranda, Vorgarten
rect(4.5, 25.0, 10.0, 7.5, P["haus"], "Blockhaus 10 x 7,5 m, Rundstämme, Läden tannengrün", sw=0.15)
txt(9.5, 29.0, "Haus", 0.9, fett=True)
rect(14.5, 28.2, 0.6, 1.6, "#8f8a80", "Kamin aus Feldstein außen am Ostgiebel")
rect(4.5, 32.5, 10.0, 2.5, P["veranda"], "Veranda über die ganze Front, 10 x 2,5 m")
txt(9.5, 34.3, "Veranda", 0.55, P["schrift2"], kursiv=True)
rect(4.65, 32.7, 0.9, 0.7, P["technik"], "Cozze Quattro 900 am offenen Westende der Veranda")
rect(5.9, 32.7, 0.8, 0.8, P["holz"], "Tisch für das Essen von der Quattro mit zwei Stühlen")
rect(11.2, 32.6, 1.8, 0.6, P["holz"], "Schaukelbank an Ketten unter dem Verandadach")
rect(13.3, 32.8, 0.9, 0.6, "#b9a7a0", "Nukas Matte")
rect(9.1, 35.0, 1.2, 5.0, P["platten"], "Weg aus Feldsteinplatten zu den Verandastufen; im Advent Laternen")
rect(12.0, 37.0, 1.0, 0.6, P["holz"], "Holzrentier im Vorgarten (Advent)")
# Hinter dem Haus
rect(7.3, 21.8, 4.0, 3.2, P["platten"], "Platz aus Feldsteinplatten an der Hintertür, 4 x 3,2 m")
rect(7.6, 22.2, 1.4, 0.8, P["technik"], "Cozze Pizzaofen 17 Zoll Gas auf dem Rolltisch")
kreis(10.2, 22.7, 0.4, "#2e5a2e", "Big Green Egg Small im Nest")
rect(10.5, 14.0, 6.0, 4.0, P["holz"], "Schuppen 6 x 4 m (Stadtplan); auf dem Südhang des Dachs zwei Sonnenkollektoren, rund 5 m²", sw=0.1)
rect(11.0, 16.6, 5.0, 1.2, P["glas"], "Sonnenkollektoren auf dem Südhang des Schuppendachs")
txt(13.5, 15.6, "Schuppen", 0.55)
rect(10.5, 18.0, 6.0, 1.4, "none", "Vordach an der Südwand des Schuppens", sw=0.06, extra='stroke-dasharray="0.3 0.2"')
rect(10.6, 18.1, 3.6, 1.0, "#8a6a48", "Brennholz unter dem Vordach")
rect(14.5, 18.1, 1.2, 1.0, P["holz"], "Nukas Hütte unter dem Vordach")
kreis(5.0, 9.0, 0.6, "#8a5a3a", "Moesta Bandit 2.0 FirePlace mit BBQ Disk")
for i, (x, y) in enumerate(((3.4, 8.2), (3.6, 10.2), (6.6, 10.2), (6.6, 7.9))):
    kreis(x, y, 0.3, P["holz"], "Baumstamm-Hocker am Feuerplatz")
kreis(4.0, 17.0, 2.2, P["baum"], "Alter Apfelbaum")
for y in (21.0, 23.5, 26.0, 28.5, 31.0):
    kreis(18.8, y, 0.7, P["beere"], "Beerensträucher am Ostzaun: Johannis- und Himbeeren")
kreis(3.0, 2.2, 1.6, P["fichte"], "Fichte an der Nordgrenze")
kreis(16.5, 2.2, 1.6, P["fichte"], "Fichte an der Nordgrenze")
# Maßstab, Norden, Titel
w(f'<rect x="14" y="47" width="5" height="0.2" fill="{P["kontur"]}"/>'); txt(16.5, 46.7, "5 m", 0.5)
w(f'<path d="M22.5 -2.6 l-0.5 1.3 l1 0 z" fill="{P["kontur"]}"/>'); txt(22.5, -0.6, "N", 0.55)
txt(10.0, 48.6, "Blandovikastraße 3 · Lageplan und Garten", 1.0, fett=True)
w("</svg>")
ziel = os.path.join(HIER, "Blandovikastrasse_3_Lageplan.svg")
open(ziel, "w", encoding="utf-8").write("\n".join(o))
print(ziel)
