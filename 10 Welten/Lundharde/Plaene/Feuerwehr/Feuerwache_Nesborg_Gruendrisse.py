#!/usr/bin/env python3
"""Feuerwache Nesborg — Grundrisse der vier Flügel (Feuerwehr).

Maßstab: 10 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 100 Einheiten), Blatt 900 x 1780.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Feuerwache_Nesborg_Gruendrisse.py      schreibt Feuerwache_Nesborg_Gruendrisse.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 10  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau_dunkel": "#2a2622",
    "braun_dunkel": "#4a443c",
    "grau": "#8a8175",
    "rot": "#8a1216",
    "weiss": "#ffffff",
    "grau_hell": "#eef1f3",
    "sand": "#c7c0b2",
    "grau2": "#9a9186",
    "sand2": "#f3ecdf",
    "grau_hell2": "#f4f1ea",
    "grau3": "#6a625a",
    "sand3": "#e4dfd3",
    "creme": "#f0ece0",
    "grau_hell3": "#e7edf3",
    "sand4": "#eee8da",
    "sand5": "#f7f3ea",
    "grau_hell4": "#faf8f4",
    "sand6": "#c9c2b6",
}

p = Plan(__file__, '0 0 900 1780', 900, 1780, massstab=MASSSTAB)

p.zeichen('rect', width=900, height=1200, fill=P["grau_hell4"])
p.text(30, 36, 'Feuerwache Nesborg — Grundrisse der vier Flügel', font_family='Helvetica,Arial,sans-serif', font_size=22, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 58, 'Maßstab 1:100 (10 px = 1 m) · Stellplätze eingezeichnet, noch ohne Fahrzeugzuordnung', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["grau3"])
with p.gruppe(transform='translate(30,74)'):
    p.rechteck(0, 0, 100, 6, fill=P["grau_dunkel"])
    p.text(0, -6, '0', font_size=11, fill=P["grau3"])
    p.text(100, -6, '10 m', font_size=11, fill=P["grau3"])

# STRASSENFLUEGEL
p.ebene('STRASSENFLUEGEL')
p.text(30, 120, 'Straßenflügel (60 × 15 m)', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 138, 'echt durchfahrbar: Tore zu Straße (oben) UND Hof (unten), pro Spur', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,150)'):
    p.rechteck(0, 0, 600, 150, fill=P["weiss"], stroke=P["grau_dunkel"], stroke_width=3)
    with p.gruppe(stroke=P["sand"], stroke_width=1):
        for x1, y1, x2, y2 in (
                (60, 0, 60, 150), (150, 0, 150, 150), (255, 0, 255, 150), (335, 0, 335, 150),
        ):
            p.linie(x1, y1, x2, y2)
    with p.gruppe(font_size=8, text_anchor='middle', fill=P["braun_dunkel"]):
        for x, y, t in (
                (30, 34, 'Platz 1'), (30, 47, 'ELW 1'), (105, 34, 'Platz 2'), (105, 47, 'LF 20 KatS'), (200, 34, 'Platz 3'),
                (200, 47, 'DLA(K) 23/12'), (295, 34, 'Platz 4'), (295, 47, 'TLF 4000'),
        ):
            p.text(x, y, t)
    p.text(167, -6, 'durchgehende Spuren, Straße zu Hof', font_size=9, text_anchor='middle', fill=P["grau"])
    p.rechteck(335, 0, 120, 150, fill=P["sand2"], stroke=P["grau_dunkel"], stroke_width=1.6)
    p.text(395, 80, 'Platz 5', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(395, 94, 'TMF 60, eigene Spur', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(395, -6, 'eigenes Tor, unabhängig von Platz 1–4', font_size=9, text_anchor='middle', fill=P["rot"])

    # Durchfahrt: eigener Weg zwischen Hof und Strasse, unabhaengig von den Fahrzeugspuren
    p.ebene('Durchfahrt: eigener Weg zwischen Hof und Strasse, unabhaengig von den Fahrzeugspuren')
    p.rechteck(455, 0, 60, 150, fill=P["sand4"], stroke=P["grau_dunkel"], stroke_width=1.6)
    p.text(485, 70, 'Durchfahrt — einzige Straßenverbindung für Hof, RD und alle anderen Flügel', font_size=8, text_anchor='middle', fill=P["braun_dunkel"], transform='rotate(-90,485,70)')
    p.linienzuege([[(475, 0), (475, 150)],
                    [(495, 0), (495, 150)]], stroke=P["sand"], stroke_width=0.8, stroke_dasharray='3 2')
    p.rechteck(515, 0, 85, 150, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1.6)
    with p.gruppe(fill=P["sand5"], stroke=P["grau"], stroke_width=0.8):
        for x, y, b, h in (
                (521, 10, 16, 60), (540, 10, 16, 60), (559, 10, 16, 60), (578, 10, 16, 60),
        ):
            p.rechteck(x, y, b, h)
    for x, y, t in (
            (557, 88, 'PSA-Spinde,'), (557, 99, '20 Hauptamt +'), (557, 110, 'Reservegarnitur'),
    ):
        p.text(x, y, t, font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.rechteck(530, 118, 55, 20, fill=P["sand3"], stroke=P["rot"], stroke_width=1)
    p.text(557, 131, 'Kiste, kontaminiert', font_size=7, text_anchor='middle', fill=P["rot"])
    with p.gruppe(stroke=P["rot"], stroke_width=4):
        for x1, y1, x2, y2 in (
                (20, 0, 55, 0), (65, 0, 145, 0), (155, 0, 250, 0), (260, 0, 330, 0), (345, 0, 445, 0),
        ):
            p.linie(x1, y1, x2, y2)

    # Durchfahrt-Tor Strasse
    p.ebene('Durchfahrt-Tor Strasse')
    p.linie(465, 0, 505, 0, stroke=P["rot"], stroke_width=3)
    with p.gruppe(stroke=P["rot"], stroke_width=4):
        for x1, y1, x2, y2 in (
                (20, 150, 55, 150), (65, 150, 145, 150), (155, 150, 250, 150), (260, 150, 330, 150), (345, 150, 445, 150),
        ):
            p.linie(x1, y1, x2, y2)

        # Durchfahrt-Tor Hof
        p.ebene('Durchfahrt-Tor Hof')
        p.linie(465, 150, 505, 150, stroke=P["rot"], stroke_width=3)

# GEGENUEBERFLUEGEL
p.ebene('GEGENUEBERFLUEGEL')
p.text(30, 360, 'Gegenüberflügel (60 × 15 m)', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 378, 'nur Hof-Zugang — Straßenseite grenzt ans Sandviertel, keine durchgehende Straße', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,390)'):
    p.rechteck(0, 0, 600, 150, fill=P["weiss"], stroke=P["grau_dunkel"], stroke_width=3)
    p.rechteck(0, 0, 90, 150, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1.6)
    p.text(45, 70, 'Platz 1', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(45, 84, 'WLF-K', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.rechteck(96, 0, 90, 150, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1.6)
    p.text(141, 70, 'Platz 2', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(141, 84, 'WLF', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(93, -6, 'WLF-K/WLF am Tor, volle Spur bis zum Hof', font_size=9, text_anchor='middle', fill=P["rot"])

    # 12 Abrollbehaelter, EINE Reihe nebeneinander, Ladeseite zum Hof (unten)
    p.ebene('12 Abrollbehaelter, EINE Reihe nebeneinander, Ladeseite zum Hof (unten)')
    with p.gruppe(fill=P["sand5"], stroke=P["grau_dunkel"], stroke_width=1.2):

        # 12 Rechtecke, gleich gezeichnet
        for x, y, b, h in (
                (210, 80, 24, 66), (238, 80, 24, 66), (266, 80, 24, 66), (294, 80, 24, 66), (322, 80, 24, 66), (350, 80, 24, 66),
                (378, 80, 24, 66), (406, 80, 24, 66), (434, 80, 24, 66), (462, 80, 24, 66), (490, 80, 24, 66), (518, 80, 24, 66),
        ):
            p.rechteck(x, y, b, h)
    with p.gruppe(font_size=6.5, text_anchor='middle', fill=P["braun_dunkel"]):
        p.text(222, 116, 'AB 1', transform='rotate(-90,222,116)')
        p.text(250, 116, 'AB 2', transform='rotate(-90,250,116)')
        p.text(278, 116, 'AB 3', transform='rotate(-90,278,116)')
        p.text(306, 116, 'AB 4', transform='rotate(-90,306,116)')
        p.text(334, 116, 'AB 5', transform='rotate(-90,334,116)')
        p.text(362, 116, 'AB 6', transform='rotate(-90,362,116)')
        p.text(390, 116, 'AB 7', transform='rotate(-90,390,116)')
        p.text(418, 116, 'AB 8', transform='rotate(-90,418,116)')
        p.text(446, 116, 'AB 9', transform='rotate(-90,446,116)')
        p.text(474, 116, 'AB 10', transform='rotate(-90,474,116)')
        p.text(502, 116, 'AB 11', transform='rotate(-90,502,116)')
        p.text(530, 116, 'AB 12', transform='rotate(-90,530,116)')
    p.text(376, -6, 'eine Reihe nebeneinander, jeder Behälter einzeln vom Hof aus anfahrbar', font_size=9, text_anchor='middle', fill=P["grau"])

    # Lagerbereich, hinter den Behaeltern (Strassenseite)
    p.ebene('Lagerbereich, hinter den Behaeltern (Strassenseite)')
    p.rechteck(210, 0, 332, 74, fill='none', stroke=P["sand"], stroke_width=1.2, stroke_dasharray='4 3')
    with p.gruppe(fill=P["sand4"], stroke=P["grau"], stroke_width=1):

        # 12 Rechtecke, gleich gezeichnet
        for x, y, b, h in (
                (216, 6, 60, 16), (282, 6, 60, 16), (348, 6, 60, 16), (414, 6, 60, 16), (216, 26, 60, 16), (282, 26, 60, 16),
                (348, 26, 60, 16), (414, 26, 60, 16), (216, 46, 60, 16), (282, 46, 60, 16), (348, 46, 60, 16), (414, 46, 60, 16),
        ):
            p.rechteck(x, y, b, h)
    p.text(376, 68, 'Lagerbereich für die Behälter', font_size=7.5, text_anchor='middle', fill=P["grau"])

    # ELW 1, geländegängig (KatS), auf der freien Fläche rechts außen
    p.ebene('ELW 1, geländegängig (KatS), auf der freien Fläche rechts außen')
    p.rechteck(548, 4, 46, 142, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1.6)
    p.text(571, 66, 'ELW 1', font_size=9.5, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(571, 80, 'gel. (KatS)', font_size=8.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(571, 93, '2/11-2', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    with p.gruppe(stroke=P["rot"], stroke_width=4):
        for x1, y1, x2, y2 in (
                (15, 150, 75, 150), (111, 150, 171, 150), (212, 150, 540, 150), (552, 150, 590, 150),
        ):
            p.linie(x1, y1, x2, y2)
    p.linie(544, 0, 544, 150, stroke=P["sand"], stroke_width=1.2)

# LINKER FLUEGEL
p.ebene('LINKER FLUEGEL')
p.text(30, 590, 'Linker Flügel (60 × 20 m) — der engste', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 608, 'Feuerwehr-Block und Rettungswache mit getrennten Toren, blockieren einander nie', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,620)'):
    p.rechteck(0, 0, 600, 200, fill=P["weiss"], stroke=P["grau_dunkel"], stroke_width=3)

    # FW-Block: 4 Stellplaetze nebeneinander, eigenes Tor, ca 12m breit
    p.ebene('FW-Block: 4 Stellplaetze nebeneinander, eigenes Tor, ca 12m breit')
    p.rechteck(0, 0, 120, 90, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1.6)
    with p.gruppe(stroke=P["sand"], stroke_width=1):
        for x1, y1, x2, y2 in (
                (30, 0, 30, 90), (60, 0, 60, 90), (90, 0, 90, 90),
        ):
            p.linie(x1, y1, x2, y2)
    with p.gruppe(font_size=7.5, text_anchor='middle', fill=P["braun_dunkel"]):
        for x, y, t in (
                (15, 45, 'ELW 2'), (45, 45, 'GW-Wa.'), (75, 45, 'GW-Hö.'), (105, 45, 'GW-L'),
        ):
            p.text(x, y, t)
    p.text(60, -6, 'Feuerwehr-Block, eigenes Tor', font_size=9, text_anchor='middle', fill=P["grau"])

    # RD-Block: 7 Spuren, je max 2 hintereinander, eigenes Tor, ca 21m breit
    p.ebene('RD-Block: 7 Spuren, je max 2 hintereinander, eigenes Tor, ca 21m breit')
    p.rechteck(130, 0, 210, 144, fill=P["grau_hell2"], stroke=P["grau_dunkel"], stroke_width=1.6)
    with p.gruppe(stroke=P["sand"], stroke_width=1):
        for x1, y1, x2, y2 in (
                (150, 0, 150, 144), (180, 0, 180, 144), (210, 0, 210, 144), (240, 0, 240, 144), (270, 0, 270, 144),
                (300, 0, 300, 144),
        ):
            p.linie(x1, y1, x2, y2)
    with p.gruppe(stroke=P["sand"], stroke_width=0.8, stroke_dasharray='2 2'):
        p.linie(130, 72, 340, 72)
    with p.gruppe(font_size=6.2, text_anchor='middle', fill=P["braun_dunkel"]):
        for x, y, t in (
                (140, 30, 'RTW 1'), (140, 102, 'RTW 2'), (165, 30, 'RTW 3'), (165, 102, 'RTW T4'), (195, 30, 'RTW T5'),
                (195, 102, 'GW San'), (225, 30, 'KTW 1'), (225, 102, 'KTW 2'), (255, 30, 'KTW 3'), (255, 102, 'KTW 4'),
                (285, 30, 'NKTW'), (285, 102, '4-Trg.'), (315, 30, 'NEF'),
        ):
            p.text(x, y, t)
    p.text(235, -6, 'Rettungswache, sieben Spuren, eigenes Tor', font_size=9, text_anchor='middle', fill=P["rot"])

    # Reservefläche
    p.ebene('Reservefläche')
    p.rechteck(356, 0, 244, 200, fill='none', stroke=P["sand"], stroke_width=1.2, stroke_dasharray='4 3')
    p.text(478, 100, 'Reservefläche', font_size=10, text_anchor='middle', fill=P["grau"])
    with p.gruppe(stroke=P["rot"], stroke_width=4):
        p.linie(10, 0, 110, 0)
    with p.gruppe(stroke=P["rot"], stroke_width=3):
        for x1, y1, x2, y2 in (
                (135, 0, 165, 0), (167, 0, 197, 0), (199, 0, 229, 0), (231, 0, 261, 0), (263, 0, 293, 0), (295, 0, 335, 0),
        ):
            p.linie(x1, y1, x2, y2)

# RECHTER FLUEGEL
p.ebene('RECHTER FLUEGEL')
p.text(30, 860, 'Rechter Flügel (60 × 15 m)', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 878, 'keine Fahrzeuge — Flur auf der Hofseite, sonst müsste man durch die Räume', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,890)'):
    p.rechteck(0, 0, 600, 150, fill=P["weiss"], stroke=P["grau_dunkel"], stroke_width=3)

    # Raumtrennwaende (Raeume unten)
    p.ebene('Raumtrennwaende (Raeume unten)')
    with p.gruppe(stroke=P["grau_dunkel"], stroke_width=1.6):
        for x1, y1, x2, y2 in (
                (180, 30, 180, 150), (360, 30, 360, 150), (480, 30, 480, 150),
        ):
            p.linie(x1, y1, x2, y2)

    # Flurwand
    p.ebene('Flurwand')
    p.linie(0, 30, 600, 30, stroke=P["grau_dunkel"], stroke_width=1.6)
    p.rechteck(1, 1, 598, 28, fill=P["creme"])
    p.text(300, 19, 'Flur (Hofseite)', font_size=9, text_anchor='middle', fill=P["grau"])
    p.rechteck(1, 31, 178, 118, fill=P["grau_hell"])
    p.rechteck(181, 31, 178, 118, fill=P["grau_hell2"])
    p.rechteck(361, 31, 118, 118, fill=P["sand2"])
    p.rechteck(481, 31, 118, 118, fill=P["grau_hell3"])
    for x, y, t in (
            (90, 115, 'Werkstätten'), (270, 115, 'Schulungsräume'), (420, 107, 'Büros'), (540, 107, 'Umkleiden'),
    ):
        p.text(x, y, t, font_size=11, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(540, 123, '75 Freiwillige, ehem. Hauptwart', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])

    # Tueren Raum-Flur
    p.ebene('Tueren Raum-Flur')
    with p.gruppe(fill=P["weiss"]):
        for x, y, b, h in (
                (83, 28, 14, 4), (263, 28, 14, 4), (413, 28, 14, 4), (533, 28, 14, 4),
        ):
            p.rechteck(x, y, b, h)
    with p.gruppe(fill='none', stroke=P["grau2"], stroke_width=1):
        for d in (
                'M83,30 A14,14 0 0,0 97,44', 'M263,30 A14,14 0 0,0 277,44', 'M413,30 A14,14 0 0,0 427,44',
                'M533,30 A14,14 0 0,0 547,44',
        ):
            p.pfad(d)

# 2. OG UEBER STRASSENFLUEGEL (FW)
p.ebene('2. OG UEBER STRASSENFLUEGEL (FW)')
p.text(30, 1090, '2. OG über dem Straßenflügel (Feuerwehr)', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 1108, '60 × 15 m — Flur auf der hofabgewandten (Straßen-)Seite, Treppenhaus am Ende', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,1120)'):
    p.rechteck(0, 0, 600, 150, fill=P["weiss"], stroke=P["grau_dunkel"], stroke_width=3)

    # Raumtrennwaende
    p.ebene('Raumtrennwaende')
    with p.gruppe(stroke=P["grau_dunkel"], stroke_width=1.6):
        for x1, y1, x2, y2 in (
                (100, 30, 100, 150), (240, 30, 240, 150), (340, 30, 340, 150), (420, 30, 420, 150), (540, 0, 540, 150),
        ):
            p.linie(x1, y1, x2, y2)

    # Flurwand
    p.ebene('Flurwand')
    p.linie(0, 30, 540, 30, stroke=P["grau_dunkel"], stroke_width=1.6)

    # Fuellfarben: Flur oben (strassenseitig), Raeume unten (hofseitig)
    p.ebene('Fuellfarben: Flur oben (strassenseitig), Raeume unten (hofseitig)')
    p.rechteck(1, 1, 539, 28, fill=P["creme"])
    p.text(270, 19, 'Flur (Straßenseite, hofabgewandt)', font_size=9, text_anchor='middle', fill=P["grau"])
    p.rechteck(1, 31, 98, 118, fill=P["grau_hell"])
    p.rechteck(101, 31, 138, 118, fill=P["grau_hell2"])
    p.rechteck(241, 31, 98, 118, fill=P["sand2"])
    p.rechteck(341, 31, 78, 118, fill=P["grau_hell"])
    p.rechteck(421, 31, 118, 118, fill=P["grau_hell3"])
    p.rechteck(541, 1, 58, 148, fill=P["sand3"])
    p.text(50, 115, 'Wachbüro', font_size=10, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(170, 110, 'Aufenthalt', font_size=10, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(170, 125, '+ Küche', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])
    p.kreis(170, 140, 7, fill=P["sand6"], stroke=P["grau_dunkel"], stroke_width=1.4)
    p.text(235, 140, 'Rutschstange ↓', font_size=7, text_anchor='middle', fill=P["rot"])
    for x, y, t in (
            (290, 115, 'Lage-'), (290, 129, 'zentrum'), (380, 115, 'Sanitär'), (480, 110, 'Umkleide'),
    ):
        p.text(x, y, t, font_size=10, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(480, 125, 'Hauptamt,', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(480, 137, '20 Doppelspinde', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(570, 70, 'Treppen-', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
    p.text(570, 83, 'haus', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
    p.linienzuege([[(550, 20), (590, 20)],
                    [(550, 35), (590, 35)],
                    [(550, 100), (590, 100)],
                    [(550, 115), (590, 115)],
                    [(550, 130), (590, 130)]], stroke=P["grau"], stroke_width=0.8)

    # Tueren Raum-Flur
    p.ebene('Tueren Raum-Flur')
    with p.gruppe(fill=P["weiss"]):
        for x, y, b, h in (
                (42, 28, 14, 4), (162, 28, 14, 4), (282, 28, 14, 4), (372, 28, 14, 4), (472, 28, 14, 4),
        ):
            p.rechteck(x, y, b, h)
    with p.gruppe(fill='none', stroke=P["grau2"], stroke_width=1):
        for d in (
                'M42,30 A14,14 0 0,0 56,44', 'M162,30 A14,14 0 0,0 176,44', 'M282,30 A14,14 0 0,0 296,44',
                'M372,30 A14,14 0 0,0 386,44', 'M472,30 A14,14 0 0,0 486,44',
        ):
            p.pfad(d)

    # Tuer Flur-Treppenhaus
    p.ebene('Tuer Flur-Treppenhaus')
    with p.gruppe(fill=P["weiss"]):
        p.rechteck(538, 8, 4, 14)
    p.pfad('M538,8 A14,14 0 0,0 524,22', fill='none', stroke=P["grau2"], stroke_width=1)

# 2. OG UEBER LINKER FLUEGEL (RD)
p.ebene('2. OG UEBER LINKER FLUEGEL (RD)')
p.text(30, 1310, '2. OG über dem linken Flügel (Rettungsdienst)', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 1328, '60 × 20 m — Flur auf der hofabgewandten Seite (außen), Treppenhaus am Ende', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,1340)'):
    p.rechteck(0, 0, 600, 200, fill=P["weiss"], stroke=P["grau_dunkel"], stroke_width=3)

    # Raumtrennwaende (Raeume oben, hofseitig)
    p.ebene('Raumtrennwaende (Raeume oben, hofseitig)')
    with p.gruppe(stroke=P["grau_dunkel"], stroke_width=1.6):
        for x1, y1, x2, y2 in (
                (180, 0, 180, 170), (340, 0, 340, 170), (420, 0, 420, 170), (540, 0, 540, 200),
        ):
            p.linie(x1, y1, x2, y2)

    # Flurwand
    p.ebene('Flurwand')
    p.linie(0, 170, 540, 170, stroke=P["grau_dunkel"], stroke_width=1.6)
    p.rechteck(1, 1, 178, 168, fill=P["sand2"])
    p.rechteck(181, 1, 158, 168, fill=P["grau_hell"])
    p.rechteck(341, 1, 78, 168, fill=P["grau_hell2"])
    p.rechteck(421, 1, 118, 168, fill=P["grau_hell3"])
    p.rechteck(541, 1, 58, 198, fill=P["sand3"])
    p.rechteck(1, 171, 539, 28, fill=P["creme"])
    p.text(270, 189, 'Flur (hofabgewandte Außenseite)', font_size=9, text_anchor='middle', fill=P["grau"])
    p.text(90, 70, 'Schlafräume', font_size=11, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    for x, y, t in (
            (90, 88, 'rund 14 Plätze —'), (90, 102, 'realistisch gleichzeitig'), (90, 116, 'im Dienst, nicht alle 60'),
    ):
        p.text(x, y, t, font_size=9, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(260, 75, 'Aufenthalt', font_size=10, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(260, 90, '+ Küche, RD-eigen', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(380, 75, 'Sanitär', font_size=10, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(380, 90, 'RD-eigen', font_size=8.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(480, 65, 'Umkleide', font_size=10, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(480, 80, 'RD-eigen,', font_size=8.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(480, 92, 'getrennt von FW', font_size=8.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(570, 105, 'Treppen-', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
    p.text(570, 118, 'haus', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
    p.linienzuege([[(550, 20), (590, 20)],
                    [(550, 35), (590, 35)],
                    [(550, 50), (590, 50)],
                    [(550, 150), (590, 150)],
                    [(550, 165), (590, 165)],
                    [(550, 180), (590, 180)]], stroke=P["grau"], stroke_width=0.8)

    # Tueren Raum-Flur
    p.ebene('Tueren Raum-Flur')
    with p.gruppe(fill=P["weiss"]):
        for x, y, b, h in (
                (82, 168, 14, 4), (252, 168, 14, 4), (372, 168, 14, 4), (472, 168, 14, 4),
        ):
            p.rechteck(x, y, b, h)
    with p.gruppe(fill='none', stroke=P["grau2"], stroke_width=1):
        for d in (
                'M82,170 A14,14 0 0,1 96,184', 'M252,170 A14,14 0 0,1 266,184', 'M372,170 A14,14 0 0,1 386,184',
                'M472,170 A14,14 0 0,1 486,184',
        ):
            p.pfad(d)

    # Tuer Flur-Treppenhaus
    p.ebene('Tuer Flur-Treppenhaus')
    with p.gruppe(fill=P["weiss"]):
        p.rechteck(538, 178, 4, 14)
    p.pfad('M538,178 A14,14 0 0,1 524,192', fill='none', stroke=P["grau2"], stroke_width=1)
for x, y, t in (
        (30, 1580, 'FLB liegt separat im Yachthafen, 3 km nördlich. Innenhof (60×60 m) als Übungshof,'),
        (30, 1596, 'Waschplatz und Schlauchpflege ist im Lageplan erfasst, hier nicht separat gezeichnet.'),
        (30, 1618, 'Rechter Flügel bleibt eingeschossig. Zwei neue Obergeschosse: Feuerwehr über dem'),
        (30, 1634, 'Straßenflügel, Rettungsdienst vollständig eigenständig über dem linken Flügel.'),
):
    p.text(x, y, t, font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])

p.fertig()
