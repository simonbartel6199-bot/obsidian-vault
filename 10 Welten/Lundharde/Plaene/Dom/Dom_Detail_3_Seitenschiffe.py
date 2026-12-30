#!/usr/bin/env python3
"""3 · SEITENSCHIFFE UND KAPELLEN (Dom).

Maßstab: 9 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 20 m = 180 Einheiten), Blatt 717 x 496.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_Detail_3_Seitenschiffe.py      schreibt Dom_Detail_3_Seitenschiffe.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 9  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "braun_dunkel": "#3a352c",
    "grau_dunkel": "#2a2622",
    "sand": "#efe9dc",
    "braun": "#c9a84c",
    "braun2": "#8a6a3a",
    "grau": "#6a625a",
    "braun3": "#b9b0a0",
    "beichtstuhl": "#b08a5a",  # Beichtstuhl
    "grau_hell": "#f7f4ec",
    "weiss": "#fdfcf8",
    "grau_hell2": "#faf7f0",
    "sand2": "#f2eee4",
    "braun4": "#8a5a2a",
    "blau_hell": "#dcd8ea",
}

p = Plan(__file__, '0 0 717.0 496.0', 717.0, 496.0, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.rechteck(0, 0, 717.0, 496.0, fill=P["weiss"])
p.text(358, 30, '3 · SEITENSCHIFFE UND KAPELLEN', font_size=16, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
p.text(358, 50, 'Dom St. Petri · je Seitenschiff 63 × 7 m · je Joch eine Kapelle, 3 m tief', font_size=9.5, text_anchor='middle', fill=P["grau"])
p.rechteck(70.0, 100.0, 567.0, 306.0, fill=P["grau_hell2"], stroke=P["braun3"], stroke_width=1.0)
p.rechteck(70.0, 190.0, 567.0, 126.0, fill=P["sand2"], stroke=P["braun3"], stroke_width=1.0)
p.text(353.5, 257.5, 'Mittelschiff', font_size=9, text_anchor='middle', fill=P["braun3"], font_weight='normal')
p.rechteck(70.0, 127.0, 567.0, 63.0, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.rechteck(70.0, 316.0, 567.0, 63.0, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.text(75.4, 141.4, 'SEITENSCHIFF NORD — Altes Testament', font_size=8.5, text_anchor='start', fill=P["grau_dunkel"], font_weight='normal')
p.text(75.4, 328.6, 'SEITENSCHIFF SÜD — Neues Testament', font_size=8.5, text_anchor='start', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(75.4, 100.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(110.5, 112.6, 'Kapelle N1', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(101.5, 117.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(75.4, 379.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(110.5, 391.6, 'Kapelle S1', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(101.5, 396.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(156.4, 100.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(191.5, 112.6, 'Kapelle N2', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(182.5, 117.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(156.4, 379.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(191.5, 391.6, 'Kapelle S2', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(182.5, 396.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(237.4, 100.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(272.5, 112.6, 'Kapelle N3', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(263.5, 117.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(237.4, 379.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(272.5, 391.6, 'Kapelle S3', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(263.5, 396.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(318.4, 100.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(353.5, 112.6, 'Kapelle N4', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(344.5, 117.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(318.4, 379.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(353.5, 391.6, 'Kapelle S4', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(344.5, 396.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(399.4, 100.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(434.5, 112.6, 'Kapelle N5', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(425.5, 117.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(399.4, 379.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(434.5, 391.6, 'Kapelle S5', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(425.5, 396.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(480.4, 100.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(515.5, 112.6, 'Kapelle N6', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(506.5, 117.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(480.4, 379.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(515.5, 391.6, 'Kapelle S6', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(506.5, 396.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(561.4, 100.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(596.5, 112.6, 'Kapelle N7', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(587.5, 117.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.rechteck(561.4, 379.0, 70.2, 27.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(596.5, 391.6, 'Kapelle S7', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(587.5, 396.1, 18.0, 7.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.text(264.4, 184.6, 'Salzsieder-Kapelle', font_size=7, text_anchor='middle', fill=P["braun4"], font_weight='normal')
p.text(410.2, 373.6, 'schlichteste Kapelle: S7', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')

# Beichtstuhl
p.rechteck(418.3, 130.6, 14.4, 18.0, fill=P["beichtstuhl"], stroke=P["braun_dunkel"], stroke_width=1.1)
p.text(483.1, 177.4, 'Beichtstuhl', font_size=7, text_anchor='start', fill=P["grau"], font_weight='normal')
p.rechteck(523.6, 357.4, 14.4, 18.0, fill=P["beichtstuhl"], stroke=P["braun_dunkel"], stroke_width=1.1)
p.text(515.5, 346.6, 'Beichtstuhl', font_size=7, text_anchor='end', fill=P["grau"], font_weight='normal')
p.kreis(353.5, 136.0, 6.0, fill=P["blau_hell"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(353.5, 159.4, 'Marienfigur', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(588.4, 355.6, 12.6, 9.0, fill=P["beichtstuhl"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(588.4, 373.6, 'Schriftenpult', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')

# 14 Rechtecke, gleich gezeichnet
for x, y, b, h in (
        (106.0, 124.0, 14.4, 3.0), (106.0, 379.0, 14.4, 3.0), (187.0, 124.0, 14.4, 3.0), (187.0, 379.0, 14.4, 3.0),
        (268.0, 124.0, 14.4, 3.0), (268.0, 379.0, 14.4, 3.0), (349.0, 124.0, 14.4, 3.0), (349.0, 379.0, 14.4, 3.0),
        (430.0, 124.0, 14.4, 3.0), (430.0, 379.0, 14.4, 3.0), (511.0, 124.0, 14.4, 3.0), (511.0, 379.0, 14.4, 3.0),
        (592.0, 124.0, 14.4, 3.0), (592.0, 379.0, 14.4, 3.0),
):
    p.rechteck(x, y, b, h, fill=P["braun2"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(353.5, 422.2, 'vierzehn Kreuzwegstationen, zu gleichen Teilen auf beide Seiten verteilt', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.linie(667.0, 110, 667.0, 84, stroke=P["grau_dunkel"], stroke_width=1.4)
p.zeichen('polygon', points='667.0,78 662.0,90 672.0,90', fill=P["grau_dunkel"])
p.text(667.0, 124, 'N', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
p.linie(70, 456.0, 250.0, 456.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.linie(70.0, 451.0, 70.0, 461.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(70.0, 474.0, '0', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(160.0, 451.0, 160.0, 461.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(160.0, 474.0, '10', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(250.0, 451.0, 250.0, 461.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(250.0, 474.0, '20 m', font_size=8.5, text_anchor='middle', fill=P["grau"])

p.fertig()
