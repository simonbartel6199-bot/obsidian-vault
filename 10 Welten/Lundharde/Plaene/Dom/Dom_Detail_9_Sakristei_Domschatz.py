#!/usr/bin/env python3
"""9 · SAKRISTEI UND DOMSCHATZ (Dom).

Maßstab: 20 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 200 Einheiten), Blatt 730 x 490.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_Detail_9_Sakristei_Domschatz.py      schreibt Dom_Detail_9_Sakristei_Domschatz.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 20  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau": "#6a625a",
    "braun_dunkel": "#3a352c",
    "grau_dunkel": "#2a2622",
    "blau_hell": "#c8d8e8",
    "weiss": "#fdfcf8",
    "braun": "#b08a5a",
    "grau_hell": "#f7f4ec",
    "grau2": "#8a8a8a",
    "waschbecken": "#e8f0ee",  # Waschbecken
    "sand": "#efe9dc",
}

p = Plan(__file__, '0 0 730.0 490.0', 730.0, 490.0, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.rechteck(0, 0, 730.0, 490.0, fill=P["weiss"])
p.text(365, 30, '9 · SAKRISTEI UND DOMSCHATZ', font_size=16, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
p.text(365, 50, 'Dom St. Petri · Sakristei südlich am Chor · Schatzkammer im Südturm', font_size=9.5, text_anchor='middle', fill=P["grau"])
p.rechteck(100.0, 135.0, 200.0, 160.0, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=2.0)
p.text(200.0, 109.0, 'SAKRISTEI', font_size=10.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(200.0, 123.0, 'südlich am Chor, Zugang über die Sakristeitür', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(114.0, 163.0, 22.0, 104.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=1.3)
p.rechteck(142.0, 163.0, 22.0, 104.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=1.3)
p.text(114.0, 287.0, 'Paramentenschränke', font_size=7, text_anchor='start', fill=P["grau"], font_weight='normal')
p.rechteck(188.0, 163.0, 10.0, 44.0, fill=P["blau_hell"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(204.0, 191.0, 'Ankleidespiegel', font_size=7, text_anchor='start', fill=P["grau"], font_weight='normal')
p.rechteck(252.0, 163.0, 34.0, 34.0, fill=P["grau2"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.text(268.0, 215.0, 'Tresor', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')

# Waschbecken
p.rechteck(256.0, 247.0, 28.0, 18.0, fill=P["waschbecken"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(286.0, 287.0, 'Waschbecken', font_size=7, text_anchor='end', fill=P["grau"], font_weight='normal')
p.rechteck(95.0, 195.0, 5.0, 40.0, fill=P["weiss"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(86.0, 219.0, '← Chor', font_size=8.5, text_anchor='end', fill=P["grau"], font_weight='normal')
p.rechteck(380.0, 135.0, 200.0, 160.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=2.0)
p.text(480.0, 109.0, 'DOMSCHATZ', font_size=10.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(480.0, 123.0, 'Erdgeschoss des Südturms, Eintritt', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
for x, y, b, h in (
        (400.0, 167.0, 30.0, 68.0), (442.0, 167.0, 30.0, 68.0), (484.0, 167.0, 30.0, 68.0), (526.0, 167.0, 30.0, 68.0),
):
    p.rechteck(x, y, b, h, fill=P["blau_hell"], stroke=P["braun_dunkel"], stroke_width=1.3)
p.text(480.0, 263.0, 'Vitrinen: Kelche, Monstranzen,', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.text(480.0, 285.0, 'Gewänder, Bischofsstab', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(580.0, 195.0, 5.0, 40.0, fill=P["weiss"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(592.0, 219.0, 'eigener Zugang', font_size=8, text_anchor='start', fill=P["grau"], font_weight='normal')
p.text(592.0, 243.0, 'von außen', font_size=8, text_anchor='start', fill=P["grau"], font_weight='normal')
p.linie(670.0, 150, 670.0, 124, stroke=P["grau_dunkel"], stroke_width=1.4)
p.zeichen('polygon', points='670.0,118 665.0,130 675.0,130', fill=P["grau_dunkel"])
p.text(670.0, 164, 'N', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
p.linie(100, 435.0, 300.0, 435.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.linie(100.0, 430.0, 100.0, 440.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(100.0, 453.0, '0', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(200.0, 430.0, 200.0, 440.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(200.0, 453.0, '5', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(300.0, 430.0, 300.0, 440.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(300.0, 453.0, '10 m', font_size=8.5, text_anchor='middle', fill=P["grau"])

p.fertig()
