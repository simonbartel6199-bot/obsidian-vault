#!/usr/bin/env python3
"""5 · DER CHOR (Dom).

Maßstab: 22 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 220 Einheiten), Blatt 696 x 538.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_Detail_5_Chor.py      schreibt Dom_Detail_5_Chor.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 22  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau": "#6a625a",
    "braun_dunkel": "#3a352c",
    "grau_dunkel": "#2a2622",
    "braun": "#b9b0a0",
    "braun2": "#b08a5a",
    "sand": "#ddd6c6",
    "weiss": "#fdfcf8",
    "braun_dunkel2": "#2a1a0a",
    "braun3": "#c9a84c",
    "grau_hell": "#f7f4ec",
    "rot": "#a8344c",
    "blau_hell": "#c8d8e8",
    "blau": "#8a8ab0",
    "braun4": "#8a6a3a",
}

p = Plan(__file__, '0 0 696.0 538.0', 696.0, 538.0, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.rechteck(0, 0, 696.0, 538.0, fill=P["weiss"])
p.text(348, 30, '5 · DER CHOR', font_size=16, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
p.text(348, 50, 'Dom St. Petri · 18 × 14 m · drei Joche à 6 m · um fünf Stufen erhöht', font_size=9.5, text_anchor='middle', fill=P["grau"])
p.rechteck(130.0, 120.0, 396.0, 308.0, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=2.2)
p.linie(262.0, 120.0, 262.0, 428.0, stroke=P["braun"], stroke_width=0.9)
p.linie(394.0, 120.0, 394.0, 428.0, stroke=P["braun"], stroke_width=0.9)
for x, y, t in (
        (196.0, 112.0, 'Joch 1'), (328.0, 112.0, 'Joch 2'), (460.0, 112.0, 'Joch 3'),
):
    p.text(x, y, t, font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal')
for x1, y1, x2, y2 in (
        (130.0, 120.0, 130.0, 428.0), (134.0, 120.0, 134.0, 428.0), (138.0, 120.0, 138.0, 428.0), (142.0, 120.0, 142.0, 428.0),
        (146.0, 120.0, 146.0, 428.0),
):
    p.linie(x1, y1, x2, y2, stroke=P["braun"], stroke_width=1.2)
p.text(118.0, 414.8, 'fünf Stufen', font_size=7.5, text_anchor='end', fill=P["grau"], font_weight='normal')
p.text(118.0, 274.0, 'Vierung →', font_size=8.5, text_anchor='end', fill=P["grau"], font_weight='normal')
p.rechteck(196.0, 199.2, 198.0, 154.0, fill='none', stroke=P["grau"], stroke_width=1.1, stroke_dasharray='6,4')
p.text(303.8, 225.6, 'Krypta darunter', font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(160.8, 135.4, 198.0, 39.6, fill=P["braun2"], stroke=P["braun_dunkel"], stroke_width=1.3)
p.rechteck(160.8, 373.0, 198.0, 39.6, fill=P["braun2"], stroke=P["braun_dunkel"], stroke_width=1.3)
p.text(259.8, 161.8, 'Chorgestühl mit Misericordien', font_size=8, text_anchor='middle', fill=P["braun_dunkel2"], font_weight='normal')
p.text(259.8, 399.4, 'Chorgestühl mit Misericordien', font_size=8, text_anchor='middle', fill=P["braun_dunkel2"], font_weight='normal')
p.rechteck(424.8, 221.2, 70.4, 105.6, fill=P["braun3"], stroke=P["braun_dunkel"], stroke_width=2.0)
p.text(460.0, 269.6, 'HOCH-', font_size=9, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(460.0, 300.4, 'ALTAR', font_size=9, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.rechteck(385.2, 186.0, 30.8, 30.8, fill=P["braun3"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(400.6, 172.8, 'Tabernakel', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(385.2, 331.2, 30.8, 30.8, fill=P["rot"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(400.6, 322.4, 'Kathedra', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(240.0, 331.2, 44.0, 19.8, fill=P["blau_hell"], stroke=P["braun_dunkel"], stroke_width=1.3)
p.text(262.0, 322.4, 'Reliquienschrein', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(165.2, 186.0, 35.2, 57.2, fill=P["blau"], stroke=P["braun_dunkel"], stroke_width=1.3)
p.text(182.8, 260.8, 'Chororgel', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
for x, y, b, h in (
        (226.8, 258.6, 39.6, 30.8), (279.6, 258.6, 39.6, 30.8), (332.4, 258.6, 39.6, 30.8),
):
    p.rechteck(x, y, b, h, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(295.0, 318.0, 'Bischofsgrabmäler, liegende Figuren', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(501.8, 331.2, 19.8, 30.8, fill=P["braun2"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(538.0, 348.8, 'Kredenztisch', font_size=7.5, text_anchor='start', fill=P["grau"], font_weight='normal')
p.rechteck(501.8, 375.2, 15.4, 26.4, fill=P["braun4"], stroke=P["braun_dunkel"], stroke_width=1.1)
p.text(538.0, 392.8, 'Vortragekreuz', font_size=7.5, text_anchor='start', fill=P["grau"], font_weight='normal')
p.rechteck(522.0, 370.8, 8.0, 44.0, fill=P["weiss"], stroke=P["braun_dunkel"], stroke_width=1.3)
p.text(538.0, 428.0, '→ Sakristei', font_size=8, text_anchor='start', fill=P["grau"], font_weight='normal')
p.linie(641.0, 128, 641.0, 102, stroke=P["grau_dunkel"], stroke_width=1.4)
p.zeichen('polygon', points='641.0,96 636.0,108 646.0,108', fill=P["grau_dunkel"])
p.text(641.0, 142, 'N', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
p.linie(130, 488.0, 350.0, 488.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.linie(130.0, 483.0, 130.0, 493.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(130.0, 506.0, '0', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(240.0, 483.0, 240.0, 493.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(240.0, 506.0, '5', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(350.0, 483.0, 350.0, 493.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(350.0, 506.0, '10 m', font_size=8.5, text_anchor='middle', fill=P["grau"])

p.fertig()
