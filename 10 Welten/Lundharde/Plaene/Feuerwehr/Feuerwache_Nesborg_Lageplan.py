#!/usr/bin/env python3
"""Feuerwache Nesborg — Lageplan (Feuerwehr).

Maßstab: 5 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 50 Einheiten), Blatt 900 x 760.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich.
Am 31.12.2026 nach der Gesamtkarte ausgerichtet: Herrenstraße im Osten (unten), Kanal im Westen (oben), Herrenbrücke im Süden (links). Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Feuerwache_Nesborg_Lageplan.py      schreibt Feuerwache_Nesborg_Lageplan.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 5  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau_dunkel": "#2a2622",
    "braun_dunkel": "#4a443c",
    "grau": "#8a8175",
    "rot": "#8a1216",
    "sand": "#c7c0b2",
    "grau2": "#6a625a",
    "kanal": "#bcd4e6",  # Kanal
    "sand2": "#f7f3ea",
    "grau_hell": "#eef1f3",
    "sand3": "#f3ecdf",
    "innenhof": "#f4f1ea",  # Innenhof
    "grau_hell2": "#faf8f4",
    "sand4": "#e4dfd3",
    "blau": "#3a6d94",
    "sand5": "#eee8da",
    "gruen_hell": "#dce6d5",
    "gruen": "#8a9a7e",
    "gruen2": "#5a6a4e",
    "braun": "#c9a882",
    "braun2": "#6a4a30",
}

p = Plan(__file__, '0 0 900 760', 900, 760, massstab=MASSSTAB)

p.zeichen('rect', width=900, height=760, fill=P["grau_hell2"])
p.text(30, 36, 'Feuerwache Nesborg — Lageplan', font_family='Helvetica,Arial,sans-serif', font_size=22, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 58, 'Herrenstraße, Sandviertel · quadratischer Bau um einen Innenhof, errichtet 1911 · Westen oben · Maßstab 1:200 (5 px = 1 m)', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["grau2"])
with p.gruppe(transform='translate(830,60) rotate(90)'):
    p.flaeche([(0, -24), (8, 4), (0, -6), (-8, 4)], fill=P["grau_dunkel"])
p.text(868, 64, 'N', font_size=12, text_anchor='middle', fill=P["grau_dunkel"])
with p.gruppe(transform='translate(30,74)'):
    p.rechteck(0, 0, 50, 6, fill=P["grau_dunkel"])
    p.text(0, -6, '0', font_size=11, fill=P["grau2"])
    p.text(50, -6, '10 m', font_size=11, fill=P["grau2"])

# Herrenstrasse, unten (Osten)
p.ebene('Herrenstrasse, unten (Osten)')
p.rechteck(0, 620, 900, 28, fill=P["sand4"])
p.text(450, 638, 'Herrenstraße', font_size=13, text_anchor='middle', fill=P["grau2"])

# Kanal, oben (Westen, Wasserseite)
p.ebene('Kanal, oben (Westen, Wasserseite)')
p.rechteck(0, 100, 900, 40, fill=P["kanal"])
p.text(450, 124, 'Kanal', font_size=11, text_anchor='middle', fill=P["blau"])

# Herrenbruecke, links (Sueden)
p.ebene('Herrenbruecke, links (Sueden)')
p.rechteck(25, 95, 65, 526, fill=P["sand4"])
p.text(57, 400, 'Herrenbrücke', font_size=11, text_anchor='middle', fill=P["grau2"], transform='rotate(-90,57,400)')
with p.gruppe(transform='translate(150,170)'):

    # Aussenumriss: O-W 90 m (15+60+15), N-S 95 m (20+60+15), bei 5 Einheiten je Meter
    # Innenhof, 60 x 60 m
    p.ebene('Innenhof, 60x60m')
    p.rechteck(75, 75, 300, 300, fill=P["innenhof"], stroke=P["sand"], stroke_width=1.6, stroke_dasharray='4 3')

    # Gegenueberfluegel, oben, 60x15m, Tore nur zum Hof
    p.ebene('Gegenueberfluegel, oben, 60x15m, Tore nur zum Hof')
    p.rechteck(75, 0, 300, 75, fill=P["sand3"], stroke=P["grau_dunkel"], stroke_width=3)
    for x in (120, 123, 168):
        p.linie(x, 0, x, 75, stroke=P["grau_dunkel"], stroke_width=1)
    p.text(97, 40, 'WLF-K', font_size=7.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(145, 40, 'WLF', font_size=7.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.rechteck(180, 5, 166, 32, fill='none', stroke=P["sand"], stroke_width=1, stroke_dasharray='3 2')
    p.text(263, 17, 'Lagerbereich', font_size=7, text_anchor='middle', fill=P["grau"])
    p.text(263, 31, 'zwölf Abrollbehälter, einzeln anfahrbar', font_size=7.5, text_anchor='middle', fill=P["braun_dunkel"])
    for i in range(12):
        p.rechteck(180 + i * 14, 41, 12, 33, fill=P["sand2"], stroke=P["grau_dunkel"], stroke_width=0.8)
    p.rechteck(349, 2, 24, 71, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1)
    p.text(361, 34, 'ELW 1', font_size=6.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(361, 43, '2/11-2', font_size=6.5, text_anchor='middle', fill=P["braun_dunkel"])

    # Strassenfluegel, unten, 60x15m, Spuren zu Hof und Strasse, Durchfahrt 6 m
    p.ebene('Strassenfluegel, unten, 60x15m, Spuren zu Hof und Strasse')
    p.rechteck(75, 375, 300, 75, fill=P["sand2"], stroke=P["grau_dunkel"], stroke_width=3)
    for x in (105, 150, 202.5):
        p.linie(x, 375, x, 450, stroke=P["sand"], stroke_width=0.8)
    for x in (242.5, 302.5, 332.5):
        p.linie(x, 375, x, 450, stroke=P["grau_dunkel"], stroke_width=1.2)
    for x, n, t in (
            (90, 'Platz 1', 'ELW 1'), (127.5, 'Platz 2', 'LF 20 KatS'), (176, 'Platz 3', 'DLA(K) 23/12'),
            (222.5, 'Platz 4', 'TLF 4000'), (272.5, 'Platz 5', 'TMF 60'),
    ):
        p.text(x, 409, n, font_size=7, text_anchor='middle', fill=P["braun_dunkel"])
        p.text(x, 420, t, font_size=6.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(319, 412, 'Durchfahrt', font_size=7, text_anchor='middle', fill=P["rot"], transform='rotate(-90,319,412)')
    p.text(354, 409, 'PSA-', font_size=7, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(354, 419, 'Spinde', font_size=7, text_anchor='middle', fill=P["braun_dunkel"])

    # Linker Fluegel (Sueden), 60x20m: FW-Block neben dem Strassenfluegel, Rettungswache, Reserve
    p.ebene('Linker Fluegel (Sueden), 60x20m')
    p.rechteck(-25, 75, 100, 300, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=3)
    p.linie(-25, 312, 75, 312, stroke=P["grau_dunkel"], stroke_width=1.2)
    p.linie(-25, 197, 75, 197, stroke=P["sand"], stroke_width=1, stroke_dasharray='3 2')
    for y, t in ((335, 'Block der Feuerwehr:'), (346, 'ELW 2, GW-Wasserrettung,'), (357, 'GW-Höhenrettung, GW-L')):
        p.text(25, y, t, font_size=7.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(25, 252, 'Rettungswache,', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(25, 263, 'sieben Spuren', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(25, 138, 'Reservefläche', font_size=8, text_anchor='middle', fill=P["grau"])

    # Rechter Fluegel (Norden), 60x15m
    p.ebene('Rechter Fluegel (Norden), 60x15m')
    p.rechteck(375, 75, 75, 300, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=3)
    p.text(405, 225, 'Rechter Flügel', font_size=11, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"], transform='rotate(90,405,225)')
    p.text(425, 225, 'Werkstätten, Schulung, Büros, Umkleiden', font_size=8, text_anchor='middle', fill=P["braun_dunkel"], transform='rotate(90,425,225)')

    # Tore
    p.ebene('Tore')
    with p.gruppe(stroke=P["rot"], stroke_width=3):
        for x1, x2 in ((82, 112), (130, 160), (181, 345), (351, 371)):
            p.linie(x1, 75, x2, 75)
        for y in (375, 450):
            for x1, x2 in ((79, 101), (108, 147), (153, 199), (206, 239), (247, 298), (307, 328)):
                p.linie(x1, y, x2, y)
        p.linie(75, 320, 75, 368)
        p.linie(75, 208, 75, 307)

    # Innenhof: Uebungsturm in der Mitte, Tankstelle, Fahrraeder, Wiese
    p.ebene('Innenhof: Uebungsturm in der Mitte, Tankstelle, Fahrraeder, Wiese')
    p.rechteck(201, 201, 48, 48, fill=P["sand5"], stroke=P["grau_dunkel"], stroke_width=1.8)
    p.text(225, 222, 'Übungs-', font_size=8, text_anchor='middle', fill=P["grau_dunkel"])
    p.text(225, 232, 'turm', font_size=8, text_anchor='middle', fill=P["grau_dunkel"])
    p.rechteck(345, 335, 20, 20, fill=P["sand3"], stroke=P["rot"], stroke_width=1.2)
    p.text(355, 330, 'Tankstelle', font_size=7, text_anchor='middle', fill=P["rot"])
    p.rechteck(320, 286, 50, 14, fill='none', stroke=P["grau"], stroke_width=1)
    p.text(345, 296, 'Fahrräder', font_size=6, text_anchor='middle', fill=P["grau"])
    p.rechteck(332, 175, 36, 36, fill=P["gruen_hell"], stroke=P["gruen"], stroke_width=1, stroke_dasharray='2 2')
    p.text(350, 185, 'Wiese', font_size=6, text_anchor='middle', fill=P["gruen2"])
    p.rechteck(337, 189, 14, 11, fill='none', stroke=P["grau"], stroke_width=1.2)
    p.rechteck(341, 193, 6, 4, fill=P["braun"], stroke=P["braun2"], stroke_width=0.6)
    p.kreis(358, 200, 5, fill='none', stroke=P["grau"], stroke_width=0.8)
    p.text(340, 221, 'Grill- und Sitzbereich', font_size=6, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(165, 125, 'Innenhof, 60 × 60 m', font_size=12, text_anchor='middle', fill=P["grau"])
    p.text(165, 141, 'Übungshof, vor allen Toren frei', font_size=9, text_anchor='middle', fill=P["grau"])
p.text(30, 670, 'Innenhof: größtes umbautes Geviert der Stadt nach dem Domblock. FLB liegt separat im', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
p.text(30, 686, 'Yachthafen, 3 km nördlich. Brand- und Feuerwehrmuseum (N-14) an Am Sande, eigenes Gebäude.', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["braun_dunkel"]):
    p.text(30, 720, 'LEGENDE', font_weight='bold', fill=P["grau2"])
    p.linie(30, 732, 50, 732, stroke=P["rot"], stroke_width=3.4)
    p.text(58, 736, 'Tor')

    # Kanal
    p.rechteck(150, 726, 16, 12, fill=P["kanal"])
    p.text(174, 736, 'Kanal')

    # Innenhof
    p.rechteck(280, 726, 16, 12, fill=P["innenhof"], stroke=P["sand"], stroke_width=1.6, stroke_dasharray='4 3')
    p.text(304, 736, 'Innenhof')

p.fertig()
