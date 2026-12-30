#!/usr/bin/env python3
"""4 · QUERSCHIFF UND VIERUNG (Dom).

Maßstab: 8,5 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 20 m = 170 Einheiten), Blatt 410.5 x 683.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_Detail_4_Querschiff_Vierung.py      schreibt Dom_Detail_4_Querschiff_Vierung.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 8.5  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau": "#6a625a",
    "braun_dunkel": "#3a352c",
    "grau_dunkel": "#2a2622",
    "braun": "#c9a84c",
    "portal": "#a8c4d8",  # Portal
    "weiss": "#fdfcf8",
    "grau_hell": "#f7f4ec",
    "sand": "#efe9dc",
    "sand2": "#e8dcc8",
    "braun2": "#8a5a2a",
    "standuhr": "#b08a5a",  # Standuhr
}

p = Plan(__file__, '0 0 410.5 683.0', 410.5, 683.0, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.rechteck(0, 0, 410.5, 683.0, fill=P["weiss"])
p.text(205, 30, '4 · QUERSCHIFF UND VIERUNG', font_size=16, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
p.text(205, 50, 'Dom St. Petri · Querschiff 58 m gesamt · Vierung 13 × 14 m', font_size=9.5, text_anchor='middle', fill=P["grau"])
p.rechteck(150.0, 100.0, 110.5, 493.0, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=2.0)
p.text(205.2, 202.0, 'QUERSCHIFF NORD', font_size=10, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(205.2, 465.5, 'QUERSCHIFF SÜD', font_size=10, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.rechteck(150.0, 287.0, 110.5, 119.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.8)
p.text(205.2, 321.0, 'VIERUNG', font_size=11, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(205.2, 336.3, 'darüber die Kuppel, 48 m', font_size=6.8, text_anchor='middle', fill=P["grau"], font_weight='normal')
for x, y, r in (
        (184.8, 346.5, 5.0), (225.7, 346.5, 5.0), (184.8, 387.3, 5.0), (225.7, 387.3, 5.0),
):
    p.kreis(x, y, r, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=1.1)
p.text(205.2, 397.5, 'Baldachin, 4 Bronzesäulen', font_size=6.3, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(205.2, 366.9, 9.0, fill='none', stroke=P["braun"], stroke_width=1.8)
p.kreis(205.2, 366.9, 4.0, fill=P["braun"], stroke=P["braun"], stroke_width=1.0)
p.text(267.2, 365.2, 'Messingrosette im Boden,', font_size=7.5, text_anchor='start', fill=P["grau"], font_weight='normal')
p.text(267.2, 376.2, 'genau unter der Kuppelspitze', font_size=7.5, text_anchor='start', fill=P["grau"], font_weight='normal')
p.kreis(205.2, 117.0, 13.0, fill='none', stroke=P["portal"], stroke_width=2.2)
p.text(205.2, 92.0, 'Rose Nord, 8 m', font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(205.2, 576.0, 13.0, fill='none', stroke=P["portal"], stroke_width=2.2)
p.text(205.2, 611.0, 'Rose Süd, 8 m', font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal')

# Portal (2)
p.rechteck(188.2, 95.0, 34.0, 5.0, fill=P["portal"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.rechteck(188.2, 593.0, 34.0, 5.0, fill=P["portal"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(138.0, 117.0, 'Portal', font_size=7.5, text_anchor='end', fill=P["grau"], font_weight='normal')
p.text(138.0, 576.0, 'Portal', font_size=7.5, text_anchor='end', fill=P["grau"], font_weight='normal')
p.kreis(175.5, 508.0, 10.0, fill=P["sand2"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.text(191.7, 502.9, 'Engelspfeiler,', font_size=7.5, text_anchor='start', fill=P["braun2"], font_weight='normal')
p.text(191.7, 514.8, '16 m, dreigeschossig', font_size=7, text_anchor='start', fill=P["grau"], font_weight='normal')

# Standuhr
p.rechteck(158.5, 176.5, 11.9, 22.1, fill=P["standuhr"], stroke=P["braun_dunkel"], stroke_width=1.1)
p.text(175.5, 188.4, 'Standuhr', font_size=7.5, text_anchor='start', fill=P["grau"], font_weight='normal')
p.rechteck(188.2, 137.4, 34.0, 11.9, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=1.1)
p.text(205.2, 168.0, 'Seitenaltar', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(188.2, 543.7, 34.0, 11.9, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=1.1)
p.text(205.2, 533.5, 'Seitenaltar', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.text(90.0, 346.5, 'Langhaus →', font_size=8.5, text_anchor='start', fill=P["grau"], font_weight='normal')
p.text(272.5, 346.5, '→ Chor', font_size=8.5, text_anchor='start', fill=P["grau"], font_weight='normal')
p.linie(360.5, 110, 360.5, 84, stroke=P["grau_dunkel"], stroke_width=1.4)
p.zeichen('polygon', points='360.5,78 355.5,90 365.5,90', fill=P["grau_dunkel"])
p.text(360.5, 124, 'N', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
p.linie(150, 641.0, 320.0, 641.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.linie(150.0, 636.0, 150.0, 646.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(150.0, 659.0, '0', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(235.0, 636.0, 235.0, 646.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(235.0, 659.0, '10', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(320.0, 636.0, 320.0, 646.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(320.0, 659.0, '20 m', font_size=8.5, text_anchor='middle', fill=P["grau"])

p.fertig()
