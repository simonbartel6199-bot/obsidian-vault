#!/usr/bin/env python3
"""1 · WESTBAU MIT VORHALLE (Dom).

Maßstab: 13 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 130 Einheiten), Blatt 448 x 632.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_Detail_1_Westbau.py      schreibt Dom_Detail_1_Westbau.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 13  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau": "#6a625a",
    "braun_dunkel": "#3a352c",
    "grau_dunkel": "#2a2622",
    "weiss": "#fdfcf8",
    "sand": "#efe9dc",
    "grau_hell": "#f7f4ec",
    "blau": "#a8c4d8",
    "braun": "#b08a5a",
    "braun2": "#c9a84c",
}

p = Plan(__file__, '0 0 448.0 632.0', 448.0, 632.0, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.rechteck(0, 0, 448.0, 632.0, fill=P["weiss"])
p.text(224, 30, '1 · WESTBAU MIT VORHALLE', font_size=16, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
p.text(224, 50, 'Dom St. Petri · 16 × 34 m · Mittelturm über dem Hauptportal', font_size=9.5, text_anchor='middle', fill=P["grau"])
p.rechteck(90.0, 90.0, 208.0, 442.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=2.2)
p.rechteck(90.0, 90.0, 208.0, 130.0, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.text(194.0, 161.5, 'Nordturm', font_size=9.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.text(194.0, 181.0, 'Wendeltreppe zum Dachstuhl', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(90.0, 402.0, 208.0, 130.0, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.text(194.0, 467.0, 'Südturm', font_size=9.5, text_anchor='middle', fill=P["grau_dunkel"], font_weight='normal')
p.text(194.0, 486.5, 'Domschatz, eigener Zugang', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(90.0, 220.0, 208.0, 182.0, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.text(194.0, 285.0, 'VORHALLE', font_size=11, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(194.0, 308.4, 'im Sockel des Mittelturms', font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.text(194.0, 326.6, 'Tonnengewölbe, 6 m hoch', font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(85.0, 272.0, 5.0, 78.0, fill=P["blau"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(76.0, 311.0, 'Hauptportal', font_size=8, text_anchor='middle', fill=P["grau"], font_weight='normal', transform='rotate(-90,76.0,311.0)')
p.rechteck(85.0, 155.0, 5.0, 39.0, fill=P["blau"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.rechteck(85.0, 428.0, 5.0, 39.0, fill=P["blau"], stroke=P["braun_dunkel"], stroke_width=1.0)
for x, y, b, h in (
        (295.0, 129.0, 6.0, 41.6), (295.0, 259.0, 6.0, 41.6), (295.0, 454.0, 6.0, 41.6),
):
    p.rechteck(x, y, b, h, fill=P["weiss"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(338.0, 285.0, '→ Langhaus', font_size=8.5, text_anchor='start', fill=P["grau"], font_weight='normal')
p.kreis(274.6, 253.8, 7.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.kreis(274.6, 368.2, 7.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(257.7, 257.7, 'Weihwasser', font_size=7, text_anchor='end', fill=P["grau"], font_weight='normal')
p.text(257.7, 372.1, 'Weihwasser', font_size=7, text_anchor='end', fill=P["grau"], font_weight='normal')
p.rechteck(134.2, 223.9, 44.2, 11.7, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(156.3, 248.6, 'Flyer-Regal', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(199.2, 223.9, 31.2, 11.7, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(214.8, 248.6, 'Bank', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(142.0, 386.4, 15.6, 15.6, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.text(149.8, 378.6, 'Opferstock', font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.rechteck(201.8, 386.4, 15.6, 15.6, fill=P["braun2"], stroke=P["braun_dunkel"], stroke_width=1.0)
for x, y, t in (
        (209.6, 378.6, 'Votivkerzen'), (174.5, 344.8, 'Aushang Gottesdienstzeiten'), (174.5, 360.4, 'Schild Handyverbot'),
):
    p.text(x, y, t, font_size=7, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.linie(393.0, 100, 393.0, 74, stroke=P["grau_dunkel"], stroke_width=1.4)
p.zeichen('polygon', points='393.0,68 388.0,80 398.0,80', fill=P["grau_dunkel"])
p.text(393.0, 114, 'N', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
p.linie(90, 587.0, 220.0, 587.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.linie(90.0, 582.0, 90.0, 592.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(90.0, 605.0, '0', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(155.0, 582.0, 155.0, 592.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(155.0, 605.0, '5', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(220.0, 582.0, 220.0, 592.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(220.0, 605.0, '10 m', font_size=8.5, text_anchor='middle', fill=P["grau"])

p.fertig()
