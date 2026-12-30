#!/usr/bin/env python3
"""8 · KREUZGANG UND KRÄUTERGARTEN (Dom).

Maßstab: 11 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 110 Einheiten), Blatt 610 x 520.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_Detail_8_Kreuzgang.py      schreibt Dom_Detail_8_Kreuzgang.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 11  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "braun_dunkel": "#3a352c",
    "grau_dunkel": "#2a2622",
    "grau": "#6a625a",
    "sand": "#ddd6c6",
    "gruen": "#6a7a4a",
    "gruen_dunkel": "#2a3a1a",
    "weiss": "#fdfcf8",
    "grau2": "#5a5a4a",
    "grau_hell": "#f7f4ec",
    "gruen_hell": "#e8f0e0",
    "gruen2": "#9ab87a",
    "gruen3": "#8aa86a",
    "gruen4": "#a8c48a",
    "creme": "#d8d4c4",
    "blau": "#a8c4d8",
    "braun": "#8a5a2a",
}

p = Plan(__file__, '0 0 610.0 520.0', 610.0, 520.0, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.rechteck(0, 0, 610.0, 520.0, fill=P["weiss"])
p.text(305, 30, '8 · KREUZGANG UND KRÄUTERGARTEN', font_size=16, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
p.text(305, 50, 'Dom St. Petri · südlich am Langhaus · vier Flügel um den Hof', font_size=9.5, text_anchor='middle', fill=P["grau"])
p.rechteck(120.0, 105.0, 330.0, 330.0, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=2.0)
p.rechteck(180.5, 165.5, 209.0, 209.0, fill=P["gruen_hell"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.rechteck(197.0, 182.0, 71.5, 71.5, fill=P["gruen2"], stroke=P["gruen"], stroke_width=1.2)
p.text(232.8, 217.8, 'Heilkräuter', font_size=8.5, text_anchor='middle', fill=P["gruen_dunkel"], font_weight='normal')
p.rechteck(301.5, 182.0, 71.5, 71.5, fill=P["gruen3"], stroke=P["gruen"], stroke_width=1.2)
p.text(337.2, 217.8, 'Küchenkräuter', font_size=8.5, text_anchor='middle', fill=P["gruen_dunkel"], font_weight='normal')
p.rechteck(301.5, 286.5, 71.5, 71.5, fill=P["gruen4"], stroke=P["gruen"], stroke_width=1.2)
p.text(337.2, 322.2, 'Duftpflanzen', font_size=8.5, text_anchor='middle', fill=P["gruen_dunkel"], font_weight='normal')
p.rechteck(197.0, 286.5, 71.5, 71.5, fill=P["creme"], stroke=P["gruen"], stroke_width=1.2)
p.text(232.8, 322.2, 'leer', font_size=8.5, text_anchor='middle', fill=P["gruen_dunkel"], font_weight='normal')
p.text(232.8, 334.4, 'als Zeichen gegen', font_size=6.8, text_anchor='middle', fill=P["grau2"], font_weight='normal')
p.text(232.8, 344.2, 'das Artensterben', font_size=6.8, text_anchor='middle', fill=P["grau2"], font_weight='normal')
p.kreis(285.0, 270.0, 13.0, fill=P["blau"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.text(285.0, 296.0, 'Brunnen', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')

# 36 Linien, gleich gezeichnet
for x1, y1, x2, y2 in (
        (180.5, 165.5, 180.5, 158.5), (180.5, 374.5, 180.5, 381.5), (180.5, 165.5, 173.5, 165.5), (389.5, 165.5, 396.5, 165.5),
        (206.6, 165.5, 206.6, 158.5), (206.6, 374.5, 206.6, 381.5), (180.5, 191.6, 173.5, 191.6), (389.5, 191.6, 396.5, 191.6),
        (232.8, 165.5, 232.8, 158.5), (232.8, 374.5, 232.8, 381.5), (180.5, 217.8, 173.5, 217.8), (389.5, 217.8, 396.5, 217.8),
        (258.9, 165.5, 258.9, 158.5), (258.9, 374.5, 258.9, 381.5), (180.5, 243.9, 173.5, 243.9), (389.5, 243.9, 396.5, 243.9),
        (285.0, 165.5, 285.0, 158.5), (285.0, 374.5, 285.0, 381.5), (180.5, 270.0, 173.5, 270.0), (389.5, 270.0, 396.5, 270.0),
        (311.1, 165.5, 311.1, 158.5), (311.1, 374.5, 311.1, 381.5), (180.5, 296.1, 173.5, 296.1), (389.5, 296.1, 396.5, 296.1),
        (337.2, 165.5, 337.2, 158.5), (337.2, 374.5, 337.2, 381.5), (180.5, 322.2, 173.5, 322.2), (389.5, 322.2, 396.5, 322.2),
        (363.4, 165.5, 363.4, 158.5), (363.4, 374.5, 363.4, 381.5), (180.5, 348.4, 173.5, 348.4), (389.5, 348.4, 396.5, 348.4),
        (389.5, 165.5, 389.5, 158.5), (389.5, 374.5, 389.5, 381.5), (180.5, 374.5, 173.5, 374.5), (389.5, 374.5, 396.5, 374.5),
):
    p.linie(x1, y1, x2, y2, stroke=P["braun_dunkel"], stroke_width=1.1)
p.text(285.0, 138.0, 'Maßwerkfenster ohne Glas — offene Arkaden', font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal')
for x, y, b, h in (
        (142.0, 395.4, 35.2, 19.8), (188.2, 395.4, 35.2, 19.8), (234.4, 395.4, 35.2, 19.8), (280.6, 395.4, 35.2, 19.8),
        (326.8, 395.4, 35.2, 19.8), (373.0, 395.4, 35.2, 19.8),
):
    p.rechteck(x, y, b, h, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.text(285.0, 425.1, 'abgetretene Grabplatten von Domherren im Boden', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(186.0, 100.0, 33.0, 5.0, fill=P["weiss"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(202.5, 93.0, 'unbeschilderte Tür aus dem südlichen Seitenschiff', font_size=7.5, text_anchor='middle', fill=P["braun"], font_weight='normal')
p.linie(560.0, 112, 560.0, 86, stroke=P["grau_dunkel"], stroke_width=1.4)
p.zeichen('polygon', points='560.0,80 555.0,92 565.0,92', fill=P["grau_dunkel"])
p.text(560.0, 126, 'N', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
p.linie(120, 478.0, 230.0, 478.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.linie(120.0, 473.0, 120.0, 483.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(120.0, 496.0, '0', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(175.0, 473.0, 175.0, 483.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(175.0, 496.0, '5', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(230.0, 473.0, 230.0, 483.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(230.0, 496.0, '10 m', font_size=8.5, text_anchor='middle', fill=P["grau"])

p.fertig()
