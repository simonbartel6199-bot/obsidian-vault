#!/usr/bin/env python3
"""7 · DIE KRYPTA (Dom).

Maßstab: 17 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 170 Einheiten), Blatt 498 x 458.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_Detail_7_Krypta.py      schreibt Dom_Detail_7_Krypta.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 17  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "braun_dunkel": "#3a352c",
    "grau_dunkel": "#2a2622",
    "grau": "#6a625a",
    "grau2": "#7a7264",
    "braun": "#a89888",
    "sand": "#ddd6c6",
    "creme": "#c9c2a8",
    "weiss": "#fdfcf8",
    "sand2": "#efe9dc",
    "sand3": "#c8b8a8",
    "braun2": "#8a5a2a",
}

p = Plan(__file__, '0 0 498.0 458.0', 498.0, 458.0, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.rechteck(0, 0, 498.0, 458.0, fill=P["weiss"])
p.text(249, 30, '7 · DIE KRYPTA', font_size=16, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
p.text(249, 50, 'Dom St. Petri · unter dem Chor · auf den Fundamenten der Lundburg, ab 1170', font_size=9.5, text_anchor='middle', fill=P["grau"])
p.rechteck(130.0, 105.0, 238.0, 238.0, fill=P["sand2"], stroke=P["braun_dunkel"], stroke_width=2.2)
for x, y, r in (
        (238.8, 156.0, 7.0), (238.8, 224.0, 7.0), (238.8, 292.0, 7.0), (296.6, 156.0, 7.0), (296.6, 224.0, 7.0),
        (296.6, 292.0, 7.0),
):
    p.kreis(x, y, r, fill=P["grau2"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(266.0, 132.2, 'Kreuzgratgewölbe, romanisch', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(150.4, 166.2, 57.8, 34.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(179.3, 186.6, 'Bischof 1', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(150.4, 224.0, 57.8, 34.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(179.3, 244.4, 'Bischof 2', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.rechteck(150.4, 281.8, 57.8, 34.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(179.3, 302.2, 'Bischof 3', font_size=7.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.text(179.3, 319.2, 'die drei Gründerbischöfe', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(337.4, 200.2, 23.8, 47.6, fill=P["creme"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.text(380.0, 224.0, 'Steinaltar,', font_size=8, text_anchor='start', fill=P["grau"], font_weight='normal')
p.text(380.0, 247.8, 'älter als der Hochaltar', font_size=8, text_anchor='start', fill=P["grau"], font_weight='normal')
p.rechteck(238.8, 315.8, 44.2, 23.8, fill=P["sand3"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(289.8, 332.8, 'Reste der Lundburg-Kapelle', font_size=7.5, text_anchor='start', fill=P["grau"], font_weight='normal')
for x, y, b, h in (
        (276.2, 100.0, 17.0, 5.0), (294.9, 100.0, 17.0, 5.0), (313.6, 100.0, 17.0, 5.0), (332.3, 100.0, 17.0, 5.0),
):
    p.rechteck(x, y, b, h, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.8)
p.text(310.2, 93.0, 'Burgquader in der Nordwand, auf Hüfthöhe', font_size=7.5, text_anchor='middle', fill=P["braun2"], font_weight='normal')
p.rechteck(124.0, 145.8, 6.0, 27.2, fill=P["creme"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.rechteck(124.0, 275.0, 6.0, 27.2, fill=P["creme"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(116.0, 159.4, 'Treppe', font_size=7.5, text_anchor='end', fill=P["grau"], font_weight='normal')
p.text(116.0, 288.6, 'Treppe', font_size=7.5, text_anchor='end', fill=P["grau"], font_weight='normal')
p.linie(448.0, 112, 448.0, 86, stroke=P["grau_dunkel"], stroke_width=1.4)
p.zeichen('polygon', points='448.0,80 443.0,92 453.0,92', fill=P["grau_dunkel"])
p.text(448.0, 126, 'N', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
p.linie(130, 414.0, 300.0, 414.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.linie(130.0, 409.0, 130.0, 419.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(130.0, 432.0, '0', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(215.0, 409.0, 215.0, 419.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(215.0, 432.0, '5', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(300.0, 409.0, 300.0, 419.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(300.0, 432.0, '10 m', font_size=8.5, text_anchor='middle', fill=P["grau"])

p.fertig()
