#!/usr/bin/env python3
"""Feuerwache Reetum — Halle 2 und Wetterhalle (Feuerwehr).

Maßstab: 10 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 100 Einheiten), Blatt 900 x 480.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Feuerwache_Reetum_Halle2_Wetterhalle.py      schreibt Feuerwache_Reetum_Halle2_Wetterhalle.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 10  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau_dunkel": "#2a2622",
    "grau": "#8a8175",
    "grau2": "#6a625a",
    "sand": "#c7c0b2",
    "rot": "#8a1216",
    "sand2": "#e4dfd3",
    "sand3": "#f7f3ea",
    "braun_dunkel": "#4a443c",
    "grau_hell": "#faf8f4",
    "grau_hell2": "#eef1f3",
    "sand4": "#eee8da",
}

p = Plan(__file__, '0 0 900 480', 900, 480, massstab=MASSSTAB)

p.zeichen('rect', width=900, height=480, fill=P["grau_hell"])
p.text(30, 36, 'Feuerwache Reetum — Halle 2 und Wetterhalle', font_family='Helvetica,Arial,sans-serif', font_size=22, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 58, 'Beide im Hof, freistehend · Maßstab 1:100 (10 px = 1 m)', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["grau2"])
with p.gruppe(transform='translate(30,74)'):
    p.rechteck(0, 0, 100, 6, fill=P["grau_dunkel"])
    p.text(0, -6, '0', font_size=11, fill=P["grau2"])
    p.text(100, -6, '10 m', font_size=11, fill=P["grau2"])

# HALLE 2
p.ebene('HALLE 2')
p.text(30, 130, 'Halle 2 — Anbau 1974', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 148, '20 × 12 m, vier Stellplätze, Tore zur Hofmitte (unten)', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,164)'):
    p.rechteck(0, 0, 200, 120, fill=P["grau_hell2"], stroke=P["grau_dunkel"], stroke_width=3)

    # Stellplatztrennung
    p.ebene('Stellplatztrennung')
    with p.gruppe(stroke=P["sand"], stroke_width=1):
        for x1, y1, x2, y2 in (
                (50, 10, 50, 120), (100, 10, 100, 120), (150, 10, 150, 120),
        ):
            p.linie(x1, y1, x2, y2)

    # Tore
    p.ebene('Tore')
    with p.gruppe(stroke=P["rot"], stroke_width=4):
        for x1, y1, x2, y2 in (
                (6, 120, 44, 120), (56, 120, 94, 120), (106, 120, 144, 120), (156, 120, 194, 120),
        ):
            p.linie(x1, y1, x2, y2)
    with p.gruppe(font_size=9.5, text_anchor='middle', fill=P["grau_dunkel"]):
        p.text(25, 30, '1', font_weight='bold')
        p.text(25, 45, 'WLF-K')
        p.text(25, 57, '32/6900')
        p.text(75, 30, '2', font_weight='bold')
        p.text(75, 45, 'WLF')
        p.text(75, 57, '1/65-2')
        p.text(125, 30, '3', font_weight='bold')
        p.text(125, 45, 'Reserve-WLF')
        p.text(125, 57, '1/65-3')
        p.text(175, 30, '4', font_weight='bold')
        p.text(175, 45, 'ELW 1')
        p.text(175, 57, '1/11-2')

    # Regale mit Verbrauchsmaterial an Rueck- und beiden Seitenwaenden
    p.ebene('Regale mit Verbrauchsmaterial an Rueck- und beiden Seitenwaenden')
    for x, y, b, h in (
            (4, 4, 192, 8), (4, 4, 8, 116), (188, 4, 8, 116),
    ):
        p.rechteck(x, y, b, h, fill=P["sand2"], stroke=P["sand"], stroke_width=1)
    p.text(100, -4, 'Regale: Schaummittel, Bindemittel, Ersatzteile', font_size=8, text_anchor='middle', fill=P["grau"])

# WETTERHALLE
p.ebene('WETTERHALLE')
p.text(380, 130, 'Wetterhalle', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(380, 148, 'offene Halle, kein Tor — 16 Abrollbehälter in zwei Reihen zu acht, dazu FwK und drei KdoW', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(380,164)'):

    # Wetterhalle: offene Stuetzenkonstruktion, kein Wandumriss, nur Dachkontur gestrichelt
    p.ebene('Wetterhalle: offene Stuetzenkonstruktion, kein Wandumriss, nur Dachkontur gestrichelt')
    p.rechteck(0, 0, 440, 150, fill='none', stroke=P["grau"], stroke_width=1.6, stroke_dasharray='5 3')

    # 2 Reihen zu 8 Abrollbehaeltern, je ca 2,5m breit, 7m tief
    p.ebene('2 Reihen zu 8 Abrollbehaeltern, je ca 2,5m breit, 7m tief')
    with p.gruppe(fill=P["sand3"], stroke=P["grau_dunkel"], stroke_width=1.3):

        # Reihe 1
        p.ebene('Reihe 1')

        # 8 Rechtecke, gleich gezeichnet
        for x, y, b, h in (
                (6, 6, 24, 66), (34, 6, 24, 66), (62, 6, 24, 66), (90, 6, 24, 66), (118, 6, 24, 66), (146, 6, 24, 66),
                (174, 6, 24, 66), (202, 6, 24, 66),
        ):
            p.rechteck(x, y, b, h)

        # Reihe 2
        p.ebene('Reihe 2')

        # 8 Rechtecke, gleich gezeichnet
        for x, y, b, h in (
                (6, 78, 24, 66), (34, 78, 24, 66), (62, 78, 24, 66), (90, 78, 24, 66), (118, 78, 24, 66), (146, 78, 24, 66),
                (174, 78, 24, 66), (202, 78, 24, 66),
        ):
            p.rechteck(x, y, b, h)
    with p.gruppe(font_size=6.2, text_anchor='middle', fill=P["braun_dunkel"]):
        p.text(18, 42, '1/AB-01', transform='rotate(-90,18,42)')
        p.text(46, 42, '1/AB-02', transform='rotate(-90,46,42)')
        p.text(74, 42, '1/AB-03', transform='rotate(-90,74,42)')
        p.text(102, 42, '1/AB-04', transform='rotate(-90,102,42)')
        p.text(130, 42, '1/AB-05', transform='rotate(-90,130,42)')
        p.text(158, 42, '1/AB-06', transform='rotate(-90,158,42)')
        p.text(186, 42, '1/AB-07', transform='rotate(-90,186,42)')
        p.text(214, 42, '1/AB-08', transform='rotate(-90,214,42)')
        p.text(18, 114, '1/AB-09', transform='rotate(-90,18,114)')
        p.text(46, 114, '1/AB-10', transform='rotate(-90,46,114)')
        p.text(74, 114, '1/AB-11', transform='rotate(-90,74,114)')
        p.text(102, 114, '1/AB-12', transform='rotate(-90,102,114)')
        p.text(130, 114, '1/AB-13', transform='rotate(-90,130,114)')
        p.text(158, 114, '1/AB-14', transform='rotate(-90,158,114)')
        p.text(186, 114, '1/AB-15', transform='rotate(-90,186,114)')
        p.text(214, 114, '1/AB-16', transform='rotate(-90,214,114)')

    # Ladeseiten markiert: Reihe 1 oeffnet nach oben/aussen, Reihe 2 nach unten/aussen
    p.ebene('Ladeseiten markiert: Reihe 1 oeffnet nach oben/aussen, Reihe 2 nach unten/aussen')
    with p.gruppe(stroke=P["rot"], stroke_width=2):

        # 16 Linien, gleich gezeichnet
        for x1, y1, x2, y2 in (
                (6, 4, 30, 4), (34, 4, 58, 4), (62, 4, 86, 4), (90, 4, 114, 4), (118, 4, 142, 4), (146, 4, 170, 4),
                (174, 4, 198, 4), (202, 4, 226, 4), (6, 146, 30, 146), (34, 146, 58, 146), (62, 146, 86, 146), (90, 146, 114, 146),
                (118, 146, 142, 146), (146, 146, 170, 146), (174, 146, 198, 146), (202, 146, 226, 146),
        ):
            p.linie(x1, y1, x2, y2)
    p.text(115, -4, 'Ladeseite, WLF fährt von außen an', font_size=8, text_anchor='middle', fill=P["rot"])
    p.text(115, 79, 'Rücken an Rücken, Reihen berühren sich', font_size=8.5, text_anchor='middle', fill=P["grau"])
    p.text(115, 158, 'Ladeseite, WLF fährt von außen an', font_size=8, text_anchor='middle', fill=P["rot"])

    # Regale mit weiterem Material, neben den Behaeltern
    p.ebene('Regale mit weiterem Material, neben den Behaeltern')
    p.rechteck(252, 6, 14, 138, fill=P["sand4"], stroke=P["grau"], stroke_width=1)
    p.text(259, 76, 'Regale, weiteres Material', font_size=7.5, text_anchor='middle', fill=P["grau2"], transform='rotate(-90,259,76)')

    # FwK, umgezogen aus Halle 2
    p.ebene('FwK, umgezogen aus Halle 2')
    p.rechteck(284, 12, 134, 26, fill=P["sand3"], stroke=P["grau_dunkel"], stroke_width=1.3)
    p.text(351, 23, 'FwK 1/70-1', font_size=10, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(351, 34, 'Tadano AC 4.100L-1', font_size=8.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(351, 66, 'Freifläche für Abstützung und Auslegerdrehkreis', font_size=7.5, text_anchor='middle', fill=P["grau"])

    # Drei Kommandowagen, in wahrer Groesse
    p.ebene('Drei Kommandowagen, in wahrer Groesse')
    for x, b, h, t in (
            (290, 22, 49, '1/10-1'), (332, 18, 43, '1/10-2'), (370, 18, 43, '1/10-3'),
    ):
        p.rechteck(x, 144 - h, b, h, fill=P["sand3"], stroke=P["grau_dunkel"], stroke_width=1.3)
        mx, my = x + b / 2 + 2.5, 144 - h / 2
        p.text(mx, my, t, font_size=7.5, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"], transform=f'rotate(-90,{mx},{my})')
    p.text(404, 118, 'KdoW', font_size=8.5, fill=P["braun_dunkel"])
p.text(30, 400, 'HINWEIS', font_family='Helvetica,Arial,sans-serif', font_size=12, font_weight='bold', fill=P["grau2"])
p.text(30, 420, 'Container-Maße angenommen (rund 2,5 × 7 m je Abrollbehälter), im Kanon bisher nicht einzeln beziffert.', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
p.text(30, 438, 'Anordnung und genaue Lage von Halle 2 und Wetterhalle zueinander folgt dem Lageplan, hier nicht maßstäblich zueinander verortet.', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])

p.fertig()
