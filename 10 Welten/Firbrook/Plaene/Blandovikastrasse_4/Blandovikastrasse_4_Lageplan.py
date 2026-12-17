#!/usr/bin/env python3
"""Lageplan und Garten Blandovikastraße 4 in Glenhaven (Justine Charbonneau). (Entwurf)

1 Einheit = 1 m, Norden oben. Grundstück 27 x 40 m, die Straße im Norden (y < 0).
Haus 9 x 7,5 m mit Veranda 9 x 2,5 m davor (zusammen 9 x 10 m, wie im Stadtplan), Lage nach dem Stadtplan:
Bauernhof Blandovikastraße 2 im Westen, Nr. 6 im Osten. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung. Nur Python 3.

Aufruf:  python3 Blandovikastrasse_4_Lageplan.py      schreibt Blandovikastrasse_4_Lageplan.svg neben das Skript
"""
import os

HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", rasen="#cfdcb4", wiese="#d9dca0",
         kies="#ddd2b8", platten="#cbbfa2", holz="#c9a77c", haus="#b98d5f", veranda="#cbbfa2", rot="#d98aa0",
         beet="#a7b97a", rose="#d98aa0", strasse="#e8e4da", baum="#7f9a62")
o = []
def w(s): o.append(s)
def rect(x, y, b, h, f, k, sw=0.05, extra=""):
    w(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{f}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
def kreis(x, y, r, f, k, sw=0.05):
    w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{P["kontur"]}" stroke-width="{sw}"/><!-- {k} -->')
def txt(x, y, t, g=0.7, f=None, kursiv=False, fett=False):
    w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{g}" text-anchor="middle" fill="{f or P["schrift"]}"'
      f'{" font-style=\"italic\"" if kursiv else ""}{" font-weight=\"bold\"" if fett else ""}>{t}</text>')

GB, GT = 27.0, 40.0
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -9 35 54" width="1050" height="1620">')
w(f'<rect x="-4" y="-9" width="35" height="54" fill="{P["papier"]}"/>')
rect(-4, -6, 35, 6, P["strasse"], "Blandovikastraße mit Gehweg", sw=0)
txt(6.0, -3.6, "Blandovikastraße", 0.9, P["schrift2"], kursiv=True)
rect(13.6, -2.6, 5.7, 2.3, "none", "Camper Ahorn Camp CV 560 am Straßenrand vor dem Haus, 5,7 x 2,3 m", sw=0.08, extra='stroke-dasharray="0.3 0.2"')
txt(16.45, -1.2, "Camper", 0.5, P["schrift2"])
rect(0, 0, GB, GT, P["rasen"], "Grundstück 27 x 40 m, rund 1.080 m²", sw=0.12)
txt(-2.0, 20, "Bauernhof Nr. 2", 0.55, P["schrift2"], kursiv=True)
txt(29.0, 20, "Nr. 6", 0.55, P["schrift2"], kursiv=True)
# Vorgarten, Haus, Veranda
rect(15.9, 0, 1.2, 3.0, P["platten"], "Weg aus Feldsteinplatten zu den Verandastufen")
rect(12.0, 3.0, 9.0, 2.5, P["veranda"], "Veranda über die ganze Front, 9 x 2,5 m, zwei Stühle")
rect(12.0, 5.5, 9.0, 7.5, P["haus"], "Holzcottage 9 x 7,5 m, Naturholz, rosa Haustür", sw=0.15)
txt(16.5, 9.6, "Haus", 0.9, fett=True)
kreis(13.2, 2.4, 0.45, P["baum"], "Beleuchtete Tanne links der Stufen (nur im Advent)")
kreis(19.8, 2.4, 0.45, P["baum"], "Beleuchtete Tanne rechts der Stufen (nur im Advent)")
# Einfahrt, Carport
rect(22.0, 0, 3.5, 5.0, P["kies"], "Einfahrt aus Kies")
rect(22.0, 5.0, 3.5, 6.0, P["kies"], "Carport 3,5 x 6 m für den Citroën Typ H; davor nachts der Škoda Enyaq", sw=0.1, extra='stroke-dasharray="0.4 0.25"')
txt(23.75, 8.3, "Carport", 0.55)
rect(25.3, 5.1, 0.25, 0.35, P["kontur"], "Wallbox am Carportpfosten")
# Garten hinter dem Haus
rect(17.5, 13.0, 4.0, 3.0, P["platten"], "Kleine Terrasse aus Feldsteinplatten an der Hintertür, 4 x 3 m")
kreis(19.5, 14.5, 0.35, P["holz"], "Grüner Bistrotisch aus Metall mit zwei Stühlen")
rect(18.0, 16.0, 1.0, 11.0, P["platten"], "Weg aus Trittplatten von der Terrasse zur Wiese")
rect(17.7, 24.5, 1.6, 0.4, P["rose"], "Rosenbogen über dem Weg, Kletterrosen")
rect(20.0, 17.5, 6.0, 5.0, P["beet"], "Kräuter- und Gemüsebeet, 6 x 5 m")
txt(23.0, 20.3, "Beet", 0.55)
rect(4.5, 22.0, 5.0, 3.5, P["holz"], "Schuppen aus Holz, 5 x 3,5 m (Stadtplan), Brennholz an der Wand gestapelt", sw=0.1)
rect(4.5, 25.5, 5.0, 0.8, "#8a6a48", "Brennholzstapel an der Südwand des Schuppens")
txt(7.0, 24.0, "Schuppen", 0.55)
rect(0, 27.0, GB, 13.0, P["wiese"], "Wiese mit Wildblumen bis an die Südgrenze, wenig gemäht", sw=0)
txt(13.5, 34.0, "Wildblumenwiese", 0.8, P["schrift2"], kursiv=True)
for i, x in enumerate((3.0, 8.0, 21.0)):
    kreis(x, 38.5, 1.3, P["baum"], "Fichte an der Südgrenze")
# Maßstab, Norden, Titel
w(f'<rect x="20" y="42" width="5" height="0.2" fill="{P["kontur"]}"/>'); txt(22.5, 41.7, "5 m", 0.5)
w(f'<path d="M28.5 -8.4 l-0.5 1.3 l1 0 z" fill="{P["kontur"]}"/>'); txt(28.5, -6.4, "N", 0.55)
txt(13.5, 44.0, "Blandovikastraße 4 · Lageplan und Garten", 1.1, fett=True)
w("</svg>")
ziel = os.path.join(HIER, "Blandovikastrasse_4_Lageplan.svg")
open(ziel, "w", encoding="utf-8").write("\n".join(o))
print(ziel)
