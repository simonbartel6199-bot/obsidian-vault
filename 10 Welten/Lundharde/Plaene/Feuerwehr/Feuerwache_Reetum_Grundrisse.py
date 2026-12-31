#!/usr/bin/env python3
"""Feuerwache Reetum — Grundrisse mit Flur und Türen (Feuerwehr).

Maßstab: 10 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 100 Einheiten), Blatt 900 x 970.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Feuerwache_Reetum_Grundrisse.py      schreibt Feuerwache_Reetum_Grundrisse.svg neben das Skript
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
    "weiss": "#ffffff",
    "grau2": "#9a9186",
    "braun_dunkel": "#4a443c",
    "grau_hell": "#eef1f3",
    "grau3": "#6a625a",
    "creme": "#f0ece0",
    "grau_hell2": "#f4f1ea",
    "sand": "#e4dfd3",
    "rot": "#8a1216",
    "sand2": "#f3ecdf",
    "grau_hell3": "#faf8f4",
    "sand3": "#f7f3ea",
    "sand4": "#c7c0b2",
    "grau_hell4": "#e7edf3",
    "sand5": "#c9c2b6",
}

p = Plan(__file__, '0 0 900 970', 900, 970, massstab=MASSSTAB)

p.zeichen('rect', width=900, height=940, fill=P["grau_hell3"])
p.text(30, 36, 'Feuerwache Reetum — Grundrisse mit Flur und Türen', font_family='Helvetica,Arial,sans-serif', font_size=22, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 58, '68 × 19 m, 17 Achsen zu je 4 m · Maßstab 1:100 (10 px = 1 m) · Flur hofseitig, 6 m tief', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["grau3"])
with p.gruppe(transform='translate(30,74)'):
    p.rechteck(0, 0, 100, 6, fill=P["grau_dunkel"])
    p.text(0, -6, '0', font_size=11, fill=P["grau3"])
    p.text(100, -6, '10 m', font_size=11, fill=P["grau3"])

# Tuersymbol als wiederverwendbare Definition: Luecke + Viertelkreis-Schwung
p.ebene('Tuersymbol als wiederverwendbare Definition: Luecke + Viertelkreis-Schwung')
with p.gruppe('defs'):
    with p.gruppe(id='doorH'):
        p.pfad('M0,0 A16,16 0 0,1 16,-16', fill='none', stroke=P["grau2"], stroke_width=1)

# ERDGESCHOSS
p.ebene('ERDGESCHOSS')
p.text(30, 120, 'Erdgeschoss', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 138, 'Am Wall (Fenster) oben — Hof (Tore) unten · Flur unterbrochen an Halle 1', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,150)'):
    p.rechteck(0, 0, 680, 190, fill=P["weiss"], stroke=P["grau_dunkel"], stroke_width=3)

    # Raumtrennwaende (vertikal)
    p.ebene('Raumtrennwaende (vertikal)')
    with p.gruppe(stroke=P["grau_dunkel"], stroke_width=1.6):
        for x1, y1, x2, y2 in (
                (160, 0, 160, 190), (360, 0, 360, 190), (440, 0, 440, 130), (520, 0, 520, 130), (600, 0, 600, 190),
        ):
            p.linie(x1, y1, x2, y2)

    # Flurwand (horizontal, y=130), unterbrochen ueber Halle 1 (x 160-360)
    p.ebene('Flurwand (horizontal, y=130), unterbrochen ueber Halle 1 (x 160-360)')
    p.linie(0, 130, 160, 130, stroke=P["grau_dunkel"], stroke_width=1.6)
    p.linie(360, 130, 680, 130, stroke=P["grau_dunkel"], stroke_width=1.6)

    # Fuellfarben
    p.ebene('Fuellfarben')
    p.rechteck(1, 1, 158, 128, fill=P["grau_hell"])
    p.rechteck(161, 1, 198, 188, fill=P["sand3"])
    p.rechteck(361, 1, 78, 128, fill=P["grau_hell"])
    p.rechteck(441, 1, 78, 128, fill=P["grau_hell"])
    p.rechteck(521, 1, 78, 188, fill=P["grau_hell2"])
    p.rechteck(601, 1, 78, 188, fill=P["sand"])

    # Flurflaeche
    p.ebene('Flurflaeche')
    p.rechteck(1, 131, 158, 58, fill=P["creme"])
    p.rechteck(361, 131, 238, 58, fill=P["creme"])
    p.text(80, 165, 'Flur', font_size=9.5, text_anchor='middle', fill=P["grau"])
    p.text(480, 165, 'Flur', font_size=9.5, text_anchor='middle', fill=P["grau"])

    # Raumbeschriftung
    p.ebene('Raumbeschriftung')
    p.text(80, 55, 'Umkleiden', font_size=11, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(80, 70, '121 Doppelspinde', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(80, 82, 'Schwarz → Dusche → Weiß', font_size=8.5, text_anchor='middle', fill=P["grau"])
    p.text(260, 16, 'Halle 1 — fünf Stellplätze', font_size=12, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    for x, y, t in (
            (400, 60, 'Atemschutz-'), (400, 73, 'werkstatt'), (480, 60, 'Schlauch-'), (480, 73, 'pflege'), (560, 98, 'Eingang'),
            (640, 90, 'Treppen-'), (640, 103, 'haus'),
    ):
        p.text(x, y, t, font_size=11, text_anchor='middle', fill=P["grau_dunkel"])
    p.linienzuege([[(615, 30), (665, 30)],
                    [(615, 45), (665, 45)],
                    [(615, 60), (665, 60)],
                    [(615, 75), (665, 75)],
                    [(615, 150), (665, 150)],
                    [(615, 165), (665, 165)],
                    [(615, 180), (665, 180)]], stroke=P["grau"], stroke_width=1)

    # Tore Halle 1 zum Hof
    p.ebene('Tore Halle 1 zum Hof')
    with p.gruppe(stroke=P["rot"], stroke_width=4):
        for x1, y1, x2, y2 in (
                (164, 190, 196, 190), (204, 190, 236, 190), (244, 190, 276, 190), (284, 190, 316, 190), (324, 190, 356, 190),
        ):
            p.linie(x1, y1, x2, y2)

    # Stellplaetze Halle 1
    p.ebene('Stellplaetze Halle 1')
    with p.gruppe(stroke=P["sand4"], stroke_width=1):
        for x1, y1, x2, y2 in (
                (200, 24, 200, 190), (240, 24, 240, 190), (280, 24, 280, 190), (320, 24, 320, 190),
        ):
            p.linie(x1, y1, x2, y2)
    with p.gruppe(font_size=8.6, text_anchor='middle', fill=P["braun_dunkel"]):
        for x, y, t in (
                (180, 34, '1'), (180, 47, 'ELW 1'), (220, 34, '2'), (220, 47, 'HLF 20'), (220, 57, 'XL'), (260, 34, '3'),
                (260, 47, 'DLA(K)'), (260, 57, '23/12'), (300, 34, '4'), (300, 47, 'PTLF'), (300, 57, '4000'), (340, 34, '5'),
                (340, 47, 'RW'),
        ):
            p.text(x, y, t)
    with p.gruppe(fill=P["grau_dunkel"]):

        # 10 Kreise, gleich gezeichnet
        for x, y, r in (
                (180, 90, 4), (220, 90, 4), (260, 90, 4), (300, 90, 4), (340, 90, 4), (180, 150, 4), (220, 150, 4), (260, 150, 4),
                (300, 150, 4), (340, 150, 4),
        ):
            p.kreis(x, y, r)
    with p.gruppe(font_size=8, text_anchor='middle', fill=P["grau3"]):
        for x, y, t in (
                (180, 112, 'GW-Taucher'), (180, 122, '„Diver"'), (220, 112, 'GW-L 2'), (260, 112, 'ELW 0/11-1'),
                (260, 122, '(Sierk)'), (300, 112, 'WAS 300'), (300, 122, 'KTW Typ B'), (340, 112, 'WAS 900'),
                (340, 122, 'MTW Dekon'),
        ):
            p.text(x, y, t)

    # TUEREN: Raum zu Flur (in der Flurwand bei y=130), als Wandluecke + Schwung
    p.ebene('TUEREN: Raum zu Flur (in der Flurwand bei y=130), als Wandluecke + Schwung')
    with p.gruppe(fill=P["weiss"]):
        for x, y, b, h in (
                (32, 128, 16, 4), (112, 128, 16, 4), (392, 128, 16, 4), (472, 128, 16, 4),
        ):
            p.rechteck(x, y, b, h)
    with p.gruppe(fill='none', stroke=P["grau2"], stroke_width=1):
        for d in (
                'M32,130 A16,16 0 0,0 48,146', 'M112,130 A16,16 0 0,0 128,146', 'M392,130 A16,16 0 0,0 408,146',
                'M472,130 A16,16 0 0,0 488,146',
        ):
            p.pfad(d)

    # TUEREN: Flur zu Halle 1 (in den Waenden x=160 und x=360), Uebergang offen
    p.ebene('TUEREN: Flur zu Halle 1 (in den Waenden x=160 und x=360), Uebergang offen')
    with p.gruppe(fill=P["weiss"]):
        p.rechteck(158, 150, 4, 20)
        p.rechteck(358, 150, 4, 20)
    with p.gruppe(fill='none', stroke=P["grau2"], stroke_width=1):
        p.pfad('M160,150 A16,16 0 0,1 176,166', transform='translate(0,0)')
        p.pfad('M360,170 A16,16 0 0,1 344,154')

    # TUEREN: Flur zu Eingang/Treppenhaus (x=520, x=600), Eingang-Flur bei y=130 schon offen (kein Flur dort, ganzer Raum)
    p.ebene('TUEREN: Flur zu Eingang/Treppenhaus (x=520, x=600), Eingang-Flur bei y=130 schon offen (kein Flur dort, ganzer Raum)')
    with p.gruppe(fill=P["weiss"]):
        p.rechteck(598, 150, 4, 20)
    p.pfad('M600,150 A16,16 0 0,1 616,166', fill='none', stroke=P["grau2"], stroke_width=1)

    # Eingangstuer von aussen (Am Wall) in Achse 14-15
    p.ebene('Eingangstuer von aussen (Am Wall) in Achse 14-15')
    with p.gruppe(fill=P["weiss"]):
        p.rechteck(552, -2, 20, 4)
    p.pfad('M552,0 A18,18 0 0,1 570,18', fill='none', stroke=P["grau2"], stroke_width=1)
    with p.gruppe(font_size=9, fill=P["grau"], text_anchor='middle'):
        for x, y, t in (
                (80, -6, '1–4'), (260, -6, '5–9 (Halle 1)'), (400, -6, '10–11'), (480, -6, '12–13'), (560, -6, '14–15'),
                (640, -6, '16–17'),
        ):
            p.text(x, y, t)

# 1. OBERGESCHOSS
p.ebene('1. OBERGESCHOSS')
p.text(30, 425, '1. Obergeschoss', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 443, 'Flur durchgehend, hofseitig', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,455)'):
    p.rechteck(0, 0, 680, 190, fill=P["weiss"], stroke=P["grau_dunkel"], stroke_width=3)
    with p.gruppe(stroke=P["grau_dunkel"], stroke_width=1.6):
        for x1, y1, x2, y2 in (
                (160, 0, 160, 130), (360, 0, 360, 130), (520, 0, 520, 130), (600, 0, 600, 130),
        ):
            p.linie(x1, y1, x2, y2)
    p.linie(0, 130, 680, 130, stroke=P["grau_dunkel"], stroke_width=1.6)
    p.rechteck(1, 1, 158, 128, fill=P["grau_hell4"])
    p.rechteck(161, 1, 198, 128, fill=P["sand2"])
    p.rechteck(361, 1, 158, 128, fill=P["grau_hell"])
    p.rechteck(521, 1, 78, 128, fill=P["grau_hell2"])
    p.rechteck(601, 1, 78, 188, fill=P["sand"])
    p.rechteck(1, 131, 678, 58, fill=P["creme"])
    p.text(340, 165, 'Flur, durchgehend', font_size=10, text_anchor='middle', fill=P["grau"])
    p.text(80, 60, 'Integrierte', font_size=12, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(80, 76, 'Leitstelle', font_size=12, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(80, 94, '+ Technikraum', font_size=10, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(260, 55, 'Ruheräume', font_size=12, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(260, 72, 'Tagdienst', font_size=12, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(260, 88, '+ Küche', font_size=10, text_anchor='middle', fill=P["braun_dunkel"])
    p.kreis(260, 108, 9, fill=P["sand5"], stroke=P["grau_dunkel"], stroke_width=1.6)
    p.text(260, 124, 'Rutschstange ↓', font_size=8.5, text_anchor='middle', fill=P["rot"])
    p.text(440, 60, 'Wachbüro', font_size=12, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(440, 78, 'Lagezentrum', font_size=10.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(440, 92, 'Führungsgruppe', font_size=10.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(560, 66, 'Sanitär', font_size=11, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(560, 82, 'WC, getrennt', font_size=9.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(640, 60, 'Treppen-', font_size=11, text_anchor='middle', fill=P["grau_dunkel"])
    p.text(640, 73, 'haus', font_size=11, text_anchor='middle', fill=P["grau_dunkel"])
    p.linienzuege([[(615, 90), (665, 90)],
                    [(615, 105), (665, 105)],
                    [(615, 120), (665, 120)],
                    [(615, 150), (665, 150)],
                    [(615, 165), (665, 165)],
                    [(615, 180), (665, 180)]], stroke=P["grau"], stroke_width=1)

    # Tueren Raum-Flur
    p.ebene('Tueren Raum-Flur')
    with p.gruppe(fill=P["weiss"]):
        for x, y, b, h in (
                (72, 128, 16, 4), (252, 128, 16, 4), (432, 128, 16, 4), (552, 128, 16, 4),
        ):
            p.rechteck(x, y, b, h)
    with p.gruppe(fill='none', stroke=P["grau2"], stroke_width=1):
        for d in (
                'M72,130 A16,16 0 0,0 88,146', 'M252,130 A16,16 0 0,0 268,146', 'M432,130 A16,16 0 0,0 448,146',
                'M552,130 A16,16 0 0,0 568,146',
        ):
            p.pfad(d)

    # Tuer Flur-Treppenhaus
    p.ebene('Tuer Flur-Treppenhaus')
    with p.gruppe(fill=P["weiss"]):
        p.rechteck(598, 150, 4, 20)
    p.pfad('M600,150 A16,16 0 0,1 616,166', fill='none', stroke=P["grau2"], stroke_width=1)
    with p.gruppe(font_size=9, fill=P["grau"], text_anchor='middle'):
        for x, y, t in (
                (80, -6, '1–4'), (260, -6, '5–9'), (440, -6, '10–13'), (560, -6, '14–15'), (640, -6, '16–17'),
        ):
            p.text(x, y, t)

# 2. OBERGESCHOSS
p.ebene('2. OBERGESCHOSS')
p.text(30, 695, '2. Obergeschoss', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 713, 'Flur durchgehend, hofseitig', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(transform='translate(30,725)'):
    p.rechteck(0, 0, 680, 190, fill=P["weiss"], stroke=P["grau_dunkel"], stroke_width=3)
    with p.gruppe(stroke=P["grau_dunkel"], stroke_width=1.6):
        for x1, y1, x2, y2 in (
                (240, 0, 240, 130), (440, 0, 440, 130), (600, 0, 600, 130),
        ):
            p.linie(x1, y1, x2, y2)
    p.linie(0, 130, 680, 130, stroke=P["grau_dunkel"], stroke_width=1.6)
    p.rechteck(1, 1, 238, 128, fill=P["grau_hell"])
    p.rechteck(241, 1, 198, 128, fill=P["grau_hell2"])
    p.rechteck(441, 1, 158, 128, fill=P["sand2"])
    p.rechteck(601, 1, 78, 188, fill=P["sand"])
    p.rechteck(1, 131, 678, 58, fill=P["creme"])
    p.text(300, 165, 'Flur, durchgehend', font_size=10, text_anchor='middle', fill=P["grau"])
    for x, y, t in (
            (120, 70, 'Schulungsräume'), (340, 70, 'Verwaltung'), (520, 62, 'Vereinsräume'),
    ):
        p.text(x, y, t, font_size=12, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(520, 80, 'Feuerwehrverein', font_size=10, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(640, 60, 'Treppen-', font_size=11, text_anchor='middle', fill=P["grau_dunkel"])
    p.text(640, 73, 'haus', font_size=11, text_anchor='middle', fill=P["grau_dunkel"])
    p.linienzuege([[(615, 90), (665, 90)],
                    [(615, 105), (665, 105)],
                    [(615, 120), (665, 120)],
                    [(615, 150), (665, 150)],
                    [(615, 165), (665, 165)],
                    [(615, 180), (665, 180)]], stroke=P["grau"], stroke_width=1)
    with p.gruppe(fill=P["weiss"]):
        for x, y, b, h in (
                (112, 128, 16, 4), (332, 128, 16, 4), (512, 128, 16, 4),
        ):
            p.rechteck(x, y, b, h)
    with p.gruppe(fill='none', stroke=P["grau2"], stroke_width=1):
        for d in (
                'M112,130 A16,16 0 0,0 128,146', 'M332,130 A16,16 0 0,0 348,146', 'M512,130 A16,16 0 0,0 528,146',
        ):
            p.pfad(d)
    with p.gruppe(fill=P["weiss"]):
        p.rechteck(598, 150, 4, 20)
    p.pfad('M600,150 A16,16 0 0,1 616,166', fill='none', stroke=P["grau2"], stroke_width=1)
    with p.gruppe(font_size=9, fill=P["grau"], text_anchor='middle'):
        for x, y, t in (
                (120, -6, '1–6'), (340, -6, '7–11'), (520, -6, '12–15'), (640, -6, '16–17'),
        ):
            p.text(x, y, t)
p.text(30, 936, 'Alle 18 hier beheimateten Fahrzeuge haben einen festen Platz — zehn in Halle 1', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
p.text(30, 952, '(fünf vorn, fünf hinten), vier in Halle 2, FwK und drei KdoW in der Wetterhalle.', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])

p.fertig()
