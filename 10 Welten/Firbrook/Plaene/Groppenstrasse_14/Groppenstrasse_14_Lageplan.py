#!/usr/bin/env python3
"""Lageplan Groppenstraße 14 in der Bunten Reihe, Fischerwiek (Maëlle Thibodeau).

1 Einheit = 1 m, Norden oben. Grundstück 25 x 31 m, die Straße im Süden (y > 31).
Haus 14 x 8 m traufständig (Stadtplan 14,1 x 8,1 m), Vorgarten 4 m, Nr. 16 im Westen, Nr. 12 im Osten,
Nebenhaus 5 x 4 m rund 12 m hinter dem Haus. Garten nach Kapitel 5. Kein Zufall. Nur Python 3.

Aufruf:  python3 Groppenstrasse_14_Lageplan.py      schreibt Groppenstrasse_14_Lageplan.svg neben das Skript
"""
import os

HIER = os.path.dirname(os.path.abspath(__file__))
P = dict(kontur="#2a2622", schrift="#1a1a1a", schrift2="#5a584f", papier="#f4f1ea", rasen="#cfdcb4",
         platten="#e6dfcf", pflaster="#bdb5a6", haus="#e8b4b8", buchs="#3f6b3a", rose="#c0506a", strasse="#e8e4da")
o = []
def w(s): o.append(s)
def rect(x, y, b, h, f, k, sw=0.05, extra=""):
    w(f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="{f}" stroke="{P["kontur"]}" stroke-width="{sw}" {extra}/><!-- {k} -->')
def kreis(x, y, r, f, k, sw=0.05):
    w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{P["kontur"]}" stroke-width="{sw}"/><!-- {k} -->')
def txt(x, y, t, g=0.7, f=None, kursiv=False, fett=False):
    w(f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{g}" text-anchor="middle" fill="{f or P["schrift"]}"'
      f'{" font-style=\"italic\"" if kursiv else ""}{" font-weight=\"bold\"" if fett else ""}>{t}</text>')

GB, GT = 25.0, 31.0
w('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -3 33 43" width="990" height="1290">')
w(f'<rect x="-4" y="-3" width="33" height="43" fill="{P["papier"]}"/>')
rect(0, 0, GB, GT, P["rasen"], "Grundstück 25 x 31 m, rund 780 m²", sw=0.12)
rect(-4, 31, 33, 5, P["strasse"], "Groppenstraße, Wohnstraße 6 m", sw=0)
txt(12.5, 34.4, "Groppenstraße", 0.9, P["schrift2"], kursiv=True)
txt(-2.0, 15, "Nr. 16", 0.55, P["schrift2"], kursiv=True)
txt(27.0, 15, "Nr. 12", 0.55, P["schrift2"], kursiv=True)
# Buchshecke an der Straße mit Lücke für den Weg
rect(0.0, 30.4, 9.3, 0.6, P["buchs"], "niedrige Buchshecke, streng geschnitten")
rect(10.7, 30.4, 7.0, 0.6, P["buchs"], "niedrige Buchshecke, streng geschnitten")
rect(21.0, 30.4, 4.0, 0.6, P["buchs"], "niedrige Buchshecke, streng geschnitten")
# Haus
rect(3.0, 19.0, 14.0, 8.0, P["haus"], "Straßenhaus 14 x 8 m, rosa, Ecken und Fenster weiß, traufständig", sw=0.15)
txt(10.0, 23.3, "Haus", 0.9, fett=True)
rect(8.8, 27.0, 2.4, 0.8, "none", "kleines Vordach auf Konsolen über der Haustür", sw=0.06, extra='stroke-dasharray="0.3 0.2"')
rect(9.4, 27.0, 1.2, 4.0, P["platten"], "gerader Weg aus hellen Kalksteinplatten zur Haustür")
for x in (5.0, 7.0, 13.0, 15.0):
    kreis(x, 28.6, 0.5, P["rose"], "Rosen der Besitzerin im Vorgarten")
# Stellplatz mit Wallbox
rect(18.0, 25.0, 3.0, 6.0, P["pflaster"], "Stellplatz gepflastert 3 x 6 m östlich neben dem Haus")
rect(18.4, 25.5, 1.9, 4.8, "none", "Peugeot E-3008, 4,54 m", sw=0.06)
txt(19.35, 28.2, "E-3008", 0.45, P["schrift2"])
rect(17.0, 25.3, 0.25, 0.4, P["kontur"], "Wallbox am Ostgiebel")
rect(17.0, 19.0, 1.0, 6.0, P["platten"], "schmaler Weg am Giebel entlang in den Garten")
# Nebenhaus
rect(2.5, 3.0, 5.0, 4.0, P["haus"], "Nebenhaus 5 x 4 m, rosa: Laufschuhe, Fahrrad, Winterreifen, Rennkiste, Gartengeräte der Besitzerin", sw=0.1)
txt(5.0, 5.3, "Nebenhaus", 0.55)
# Garten (Kapitel 5)
for x0, y0, b0, h0 in ((0.2, 0.2, 1.0, 18.5), (0.2, 0.2, 24.6, 1.0), (23.8, 0.2, 1.0, 18.5)):
    rect(x0, y0, b0, h0, "#e6c3cc", "Rosenbeet der Besitzerin, alte Sorten in Rosa und Creme")
rect(8.1, 16.0, 5.0, 3.0, "#cfe0e6", "Glasveranda 5 x 3 m: Daybed, Laternen, Wolldecken; im Advent der Baum", sw=0.08)
rect(8.4, 16.4, 2.0, 1.2, "#efe6d2", "Daybed mit Fellen und Decken")
kreis(12.4, 16.6, 0.45, "#5f8a4a", "Platz für den Christbaum (Advent)")
rect(14.0, 18.3, 1.0, 0.7, "#9aa3a8", "Außengerät der Wärmepumpe an der Rückwand")
rect(7.9, 15.2, 2.3, 0.6, "#b9a7d9", "Lavendel vor der Glasveranda")
rect(11.0, 15.2, 2.3, 0.6, "#b9a7d9", "Lavendel vor der Glasveranda")
w('<path d="M10.6,15.2 L10.6,11 L5.0,7.4" fill="none" stroke="#ddd2b8" stroke-width="0.8"/><!-- Kiesweg von der Veranda zum Nebenhaus -->')
kreis(18.5, 8.0, 2.6, "#7f9a62", "Alter Apfelbaum")
rect(17.6, 9.8, 1.8, 0.5, "#ffffff", "Weiße Bank unter dem Apfelbaum")
txt(13.0, 4.0, "Rasen", 0.6, P["schrift2"], kursiv=True)
for y in (28.2, 29.8):
    kreis(10.0, y, 0.2, "#c8a24a", "Laterne mit Kerze am Weg (Advent)")
rect(8.8, 27.8, 2.4, 0.15, "#4f6f45", "Tannengirlande mit Goldband am Vordach (Advent)")
# Maßstab, Norden, Titel
w(f'<rect x="19" y="37" width="5" height="0.2" fill="{P["kontur"]}"/>'); txt(21.5, 36.7, "5 m", 0.5)
w(f'<path d="M27.5 -2.6 l-0.5 1.3 l1 0 z" fill="{P["kontur"]}"/>'); txt(27.5, -0.6, "N", 0.55)
txt(12.5, 38.8, "Groppenstraße 14 · Lageplan und Garten", 1.0, fett=True)
w("</svg>")
ziel = os.path.join(HIER, "Groppenstrasse_14_Lageplan.svg")
open(ziel, "w", encoding="utf-8").write("\n".join(o))
print(ziel)
