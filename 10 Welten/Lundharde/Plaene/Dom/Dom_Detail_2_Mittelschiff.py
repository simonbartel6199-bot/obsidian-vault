#!/usr/bin/env python3
"""2 · MITTELSCHIFF (Dom).

Maßstab: 9 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 20 m = 180 Einheiten), Blatt 807 x 486.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_Detail_2_Mittelschiff.py      schreibt Dom_Detail_2_Mittelschiff.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 9  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "braun_dunkel": "#3a352c",
    "grau": "#6a625a",
    "braun": "#5a5346",
    "sand": "#e0d4bc",
    "braun2": "#b9b0a0",
    "grau_dunkel": "#2a2622",
    "braun3": "#c9a84c",
    "braun4": "#b08a5a",
    "weiss": "#fdfcf8",
    "grau_hell": "#faf7f0",
    "grau_hell2": "#f7f4ec",
    "braun5": "#8a6a3a",
}

p = Plan(__file__, '0 0 807.0 486.0', 807.0, 486.0, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.rechteck(0, 0, 807.0, 486.0, fill=P["weiss"])
p.text(404, 30, '2 · MITTELSCHIFF', font_size=16, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
p.text(404, 50, 'Dom St. Petri · 63 × 14 m · sieben Joche à 9 m · rund 500 Sitzplätze', font_size=9.5, text_anchor='middle', fill=P["grau"])
p.rechteck(70.0, 95.0, 567.0, 306.0, fill=P["grau_hell"], stroke=P["braun2"], stroke_width=1.0)
p.text(353.5, 140.0, 'Seitenschiff Nord', font_size=8.5, text_anchor='middle', fill=P["braun2"], font_weight='normal')
p.text(353.5, 374.0, 'Seitenschiff Süd', font_size=8.5, text_anchor='middle', fill=P["braun2"], font_weight='normal')
p.rechteck(70.0, 185.0, 567.0, 126.0, fill=P["grau_hell2"], stroke=P["braun_dunkel"], stroke_width=1.8)
p.kreis(70.0, 185.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.kreis(70.0, 311.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.linie(151.0, 185.0, 151.0, 311.0, stroke=P["braun2"], stroke_width=0.9)
p.kreis(151.0, 185.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.kreis(151.0, 311.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.linie(232.0, 185.0, 232.0, 311.0, stroke=P["braun2"], stroke_width=0.9)
p.kreis(232.0, 185.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.kreis(232.0, 311.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.linie(313.0, 185.0, 313.0, 311.0, stroke=P["braun2"], stroke_width=0.9)
p.kreis(313.0, 185.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.kreis(313.0, 311.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.linie(394.0, 185.0, 394.0, 311.0, stroke=P["braun2"], stroke_width=0.9)
p.kreis(394.0, 185.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.kreis(394.0, 311.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.linie(475.0, 185.0, 475.0, 311.0, stroke=P["braun2"], stroke_width=0.9)
p.kreis(475.0, 185.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.kreis(475.0, 311.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.linie(556.0, 185.0, 556.0, 311.0, stroke=P["braun2"], stroke_width=0.9)
p.kreis(556.0, 185.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.kreis(556.0, 311.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.linie(637.0, 185.0, 637.0, 311.0, stroke=P["braun2"], stroke_width=0.9)
p.kreis(637.0, 185.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.kreis(637.0, 311.0, 5.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
for x, y, t in (
        (110.5, 176.0, 'Joch 1'), (191.5, 176.0, 'Joch 2'), (272.5, 176.0, 'Joch 3'), (353.5, 176.0, 'Joch 4'),
        (434.5, 176.0, 'Joch 5'), (515.5, 176.0, 'Joch 6'), (596.5, 176.0, 'Joch 7'),
):
    p.text(x, y, t, font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')

# 14 Rechtecke, gleich gezeichnet
for x, y, b, h in (
        (77.2, 195.8, 66.6, 45.0), (77.2, 255.2, 66.6, 45.0), (158.2, 195.8, 66.6, 45.0), (158.2, 255.2, 66.6, 45.0),
        (239.2, 195.8, 66.6, 45.0), (239.2, 255.2, 66.6, 45.0), (320.2, 195.8, 66.6, 45.0), (320.2, 255.2, 66.6, 45.0),
        (401.2, 195.8, 66.6, 45.0), (401.2, 255.2, 66.6, 45.0), (482.2, 195.8, 66.6, 45.0), (482.2, 255.2, 66.6, 45.0),
        (563.2, 195.8, 66.6, 45.0), (563.2, 255.2, 66.6, 45.0),
):
    p.rechteck(x, y, b, h, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=0.7)
p.text(353.5, 250.7, 'Mittelgang', font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.text(353.5, 221.0, 'Eichenbänke · rund 500 Plätze', font_size=8.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(88.0, 248.0, 12.0, fill=P["braun3"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(88.0, 163.4, 'Taufbecken, vor 1170', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(305.0, 169.0, 16.0, 16.0, fill=P["braun4"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(313.0, 163.0, 'Kanzel', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(610.0, 248.0, 6.0, fill=P["braun3"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(592.0, 163.4, 'Osterleuchter', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(631.0, 230.0, 6.0, 36.0, fill=P["braun5"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(649.0, 248.0, 'Triumphkreuz', font_size=7.5, text_anchor='start', fill=P["grau"], font_weight='normal')
p.kreis(232.0, 248.0, 8.0, fill='none', stroke=P["braun3"], stroke_width=1.6)
p.kreis(475.0, 248.0, 8.0, fill='none', stroke=P["braun3"], stroke_width=1.6)
p.text(232.0, 325.4, 'Kronleuchter', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.text(475.0, 325.4, 'Kronleuchter', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(515.0, 315.0, 10.0, 10.0, fill=P["braun4"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(520.0, 341.6, 'Opferstock', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.text(52.0, 248.0, 'West', font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal', transform='rotate(-90,52.0,248.0)')
p.text(649.0, 149.0, 'Ost', font_size=8, text_anchor='start', fill=P["grau"], font_weight='normal')
p.linie(757.0, 105, 757.0, 79, stroke=P["grau_dunkel"], stroke_width=1.4)
p.zeichen('polygon', points='757.0,73 752.0,85 762.0,85', fill=P["grau_dunkel"])
p.text(757.0, 119, 'N', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
p.linie(70, 444.0, 250.0, 444.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.linie(70.0, 439.0, 70.0, 449.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(70.0, 462.0, '0', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(160.0, 439.0, 160.0, 449.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(160.0, 462.0, '10', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(250.0, 439.0, 250.0, 449.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(250.0, 462.0, '20 m', font_size=8.5, text_anchor='middle', fill=P["grau"])

p.fertig()
