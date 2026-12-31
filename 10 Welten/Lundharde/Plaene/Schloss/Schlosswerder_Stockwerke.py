#!/usr/bin/env python3
"""Schlosswerder Stockwerke (Schloss).

Nicht maßstäblich; Blatt 1220 x 700 Einheiten.
Räume mit Nummern und Liste je Geschoss (31.12.2026). Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Schlosswerder_Stockwerke.py      schreibt Schlosswerder_Stockwerke.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau_dunkel": "#2a2622",
    "grau_hell": "#f4f1ea",
    "braun_dunkel": "#4a3d2e",
    "braun_dunkel2": "#5a4c3a",
    "blau_hell": "#dcd8ea",
    "grau_dunkel2": "#1a1a1a",
    "blau": "#4a86c4",
    "blau_dunkel": "#1a3a5a",
    "braun": "#c6b9a0",
    "braun2": "#bfae8c",
    "creme": "#e8e0c8",
    "gruen": "#93b06a",
    "braun3": "#6d5f4c",
    "braun4": "#bfb49a",
    "braun5": "#c9bfa6",
    "gruen2": "#c9dbb0",
    "sand": "#e8dcc8",
    "creme2": "#e6e2d4",
    "blau_hell2": "#dce4ec",
    "creme3": "#d8d4c4",
}

p = Plan(__file__, '0 0 1220 700', 1220, 700, massstab=None)

with p.gruppe('defs'):
    with p.gruppe(id='wing-outer'):
        p.flaeche([(186.0, 465.1), (229.5, 324.4), (338.1, 227.5), (478.5, 179.1), (510.8, 167.9), (510.8, 779.1), (402.7, 767.9),
                    (272.7, 692.4), (202.1, 584.2)], fill=P["creme"], stroke=P["braun_dunkel2"], stroke_width=3)
    with p.gruppe(id='wing-inner'):
        p.flaeche([(253.2, 465.2), (272.7, 375.9), (340.9, 294.7), (450.6, 240.3), (478.5, 226.9), (479.8, 719.5), (390.7, 701.8),
                    (293.8, 628.7), (254.2, 541.7)], fill=P["gruen"], stroke=P["braun3"], stroke_width=1.6)
    with p.gruppe(id='hauptturm'):
        p.flaeche([(250.6, 413.4), (223.3, 440.6), (184.7, 440.6), (157.4, 413.4), (157.4, 374.8), (184.7, 347.5), (223.3, 347.5),
                    (250.6, 374.8)], fill=P["braun4"], stroke=P["braun_dunkel"], stroke_width=3)
        p.flaeche([(230.9, 405.2), (215.1, 421.0), (192.9, 421.0), (177.1, 405.2), (177.1, 382.9), (192.9, 367.2), (215.1, 367.2),
                    (230.9, 382.9)], fill='none', stroke=P["braun_dunkel"], stroke_width=1.6)
    with p.gruppe(id='torbau'):
        p.flaeche([(163.6, 436.8), (258.8, 436.8), (258.8, 504.0), (163.6, 504.0)], fill=P["braun4"], stroke=P["braun_dunkel"], stroke_width=2.5)
    with p.gruppe(id='rundturm'):
        p.zeichen('circle', r=16.5, fill=P["braun5"], stroke=P["braun_dunkel2"], stroke_width=2.5)
p.zeichen('style', '\n.panel-bg{fill:#1e4f7a}\n.wave{fill:none;stroke:#2f6b9e;stroke-width:1.2;opacity:0.28}\n.panel-title{font-family:Helvetica,Arial,sans-serif;font-size:19px;font-weight:bold;fill:#f4f1ea;text-anchor:middle}\n.panel-sub{font-family:Helvetica,Arial,sans-serif;font-size:11px;fill:#cfe0ee;text-anchor:middle}\n.lbl{font-family:Helvetica,Arial,sans-serif;font-size:11px;font-weight:bold;fill:#2a2622;text-anchor:middle}\n.lbl-sm{font-family:Helvetica,Arial,sans-serif;font-size:9px;fill:#3a352c;text-anchor:middle}\n.liste{font-family:Helvetica,Arial,sans-serif;font-size:13px;fill:#f4f1ea;text-anchor:start}\n.offen{font-family:Helvetica,Arial,sans-serif;font-size:11px;font-style:italic;fill:#6a625a;text-anchor:middle}\n')

# 4 PANELE, JE 590x340, SKALA 0.47x DES ORIGINALS
p.ebene('4 PANELE, JE 590x340, SKALA 0.47x DES ORIGINALS')

# Panel EG: translate(10,10)
p.ebene('Panel EG: translate(10,10)')

# Panel 1.OG: translate(620,10)
p.ebene('Panel 1.OG: translate(620,10)')

# Panel 2.OG: translate(10,360)
p.ebene('Panel 2.OG: translate(10,360)')

# Panel DG: translate(620,360)
p.ebene('Panel DG: translate(620,360)')

# PANEL: ERDGESCHOSS
p.ebene('PANEL: ERDGESCHOSS')
with p.gruppe(transform='translate(10,10)'):
    p.zeichen('rect', width=590, height=340, class_='panel-bg')
    with p.gruppe('clipPath', id='clipEG'):
        p.zeichen('rect', width=590, height=340)
    with p.gruppe(clip_path='url(#clipEG)'):
        for d in (
                'M-50,80 Q40,60 130,80 T310,80 T490,80 T670,80', 'M-50,140 Q40,120 130,140 T310,140 T490,140 T670,140',
                'M-50,200 Q40,180 130,200 T310,200 T490,200 T670,200', 'M-50,260 Q40,240 130,260 T310,260 T490,260 T670,260',
        ):
            p.pfad(d, class_='wave')
    with p.gruppe(transform='translate(30,-40) scale(0.47)'):
        p.zeichen('use', href='#wing-outer')
        p.zeichen('use', href='#wing-inner', fill=P["gruen2"])

        # Gate water channel
        p.ebene('Gate water channel')
        p.rechteck(6.8, 450.2, 156.8, 40.4, fill=P["blau"], fill_opacity=0.55, stroke=P["blau_dunkel"], stroke_width=1.5)
        p.rechteck(258.8, 450.2, 33.6, 40.4, fill=P["blau"], fill_opacity=0.65, stroke=P["blau_dunkel"], stroke_width=1.5)
        p.zeichen('use', href='#hauptturm')
        p.zeichen('use', href='#torbau')
        p.rechteck(163.6, 450.2, 95.2, 40.4, fill=P["blau"], fill_opacity=0.65)
        p.zeichen('use', href='#rundturm', x=229.5, y=324.4)
        p.zeichen('use', href='#rundturm', x=338.1, y=227.5)
        p.zeichen('use', href='#rundturm', x=478.5, y=179.1)
        p.zeichen('use', href='#rundturm', x=402.7, y=767.9)
        p.zeichen('use', href='#rundturm', x=272.7, y=692.4)
        p.zeichen('use', href='#rundturm', x=202.1, y=584.2)

        # Gartensaal
        p.ebene('Gartensaal')
        p.rechteck(383.7, 372.4, 95.2, 201.6, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=2.5)

        # Wirtschaftshof
        p.ebene('Wirtschaftshof')
        p.zeichen('polygon', points='257.7,549.4 290.2,621.0 341.1,598.1 309.2,526.4', fill=P["braun"], stroke=P["braun_dunkel2"], stroke_width=2)

        # Kapellenzugang
        p.ebene('Kapellenzugang')
        p.zeichen('polygon', points='368.6,285.0 419.0,259.8 444.2,310.2 393.8,335.4', fill=P["blau_hell"], stroke=P["braun_dunkel2"], stroke_width=2, stroke_dasharray='6,5')
    p.text(440, 60, 'ERDGESCHOSS', class_='panel-title')
    p.text(440, 78, 'Wirtschaft, Zugänge, Durchfahrt', class_='panel-sub')
    for n, x, y, t in (
            (1, 134.3, 213.8, 'Pförtnerraum'),
            (2, 171.0, 101.0, 'Sakristei'),
            (3, 232.1, 64.3, 'Küche'),
            (4, 262.6, 260.8, 'Anrichte und Serviceküche'),
            (5, 232.6, 182.3, 'Gartensaal hinter offener Arkade'),
            (6, 185.1, 286.2, 'Vorratskammern und Waschküche'),
            (7, 170.5, 229.8, 'Wirtschaftshof'),
            (8, 220.8, 99.6, 'Zugang zur Schlosskapelle'),
            (9, 157.8, 180.9, 'Rundbogentor, Durchfahrt, Becken'),
    ):
        p.kreis(x, y, 8, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1)
        p.text(x, y + 3.5, str(n), class_='lbl', fill=P["grau_dunkel"])
        p.kreis(318, 96 + 22 * n, 8, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1)
        p.text(318, 99.5 + 22 * n, str(n), class_='lbl', fill=P["grau_dunkel"])
        p.text(334, 100 + 22 * n, t, class_='liste')
    p.text(126, 144, 'Haupt-', class_='lbl-sm')
    p.text(126, 154, 'turm', class_='lbl-sm')


# PANEL: 1. OBERGESCHOSS
p.ebene('PANEL: 1. OBERGESCHOSS')
with p.gruppe(transform='translate(620,10)'):
    p.zeichen('rect', width=590, height=340, class_='panel-bg')
    with p.gruppe('clipPath', id='clip1OG'):
        p.zeichen('rect', width=590, height=340)
    with p.gruppe(clip_path='url(#clip1OG)'):
        for d in (
                'M-50,80 Q40,60 130,80 T310,80 T490,80 T670,80', 'M-50,140 Q40,120 130,140 T310,140 T490,140 T670,140',
                'M-50,200 Q40,180 130,200 T310,200 T490,200 T670,200', 'M-50,260 Q40,240 130,260 T310,260 T490,260 T670,260',
        ):
            p.pfad(d, class_='wave')
    with p.gruppe(transform='translate(30,-40) scale(0.47)'):
        p.zeichen('use', href='#wing-outer')
        p.zeichen('use', href='#wing-inner', fill=P["creme2"])
        p.zeichen('use', href='#hauptturm')
        p.zeichen('use', href='#torbau')
        p.zeichen('use', href='#rundturm', x=229.5, y=324.4)
        p.zeichen('use', href='#rundturm', x=338.1, y=227.5)
        p.zeichen('use', href='#rundturm', x=478.5, y=179.1)
        p.zeichen('use', href='#rundturm', x=402.7, y=767.9)
        p.zeichen('use', href='#rundturm', x=272.7, y=692.4)
        p.zeichen('use', href='#rundturm', x=202.1, y=584.2)

        # Prunksaal
        p.ebene('Prunksaal')
        p.rechteck(383.7, 372.4, 95.2, 201.6, fill=P["braun2"], stroke=P["braun_dunkel"], stroke_width=2.5)

        # Kapelle Hauptraum
        p.ebene('Kapelle Hauptraum')
        p.zeichen('polygon', points='368.6,285.0 419.0,259.8 444.2,310.2 393.8,335.4', fill=P["blau_hell"], stroke=P["braun_dunkel"], stroke_width=2.5)

        # Wirtschaftshof Obergeschoss = Verwaltung
        p.ebene('Wirtschaftshof Obergeschoss = Verwaltung')
        p.zeichen('polygon', points='257.7,549.4 290.2,621.0 341.1,598.1 309.2,526.4', fill=P["braun"], stroke=P["braun_dunkel2"], stroke_width=2, stroke_dasharray='6,5')
    p.text(440, 60, '1. OBERGESCHOSS', class_='panel-title')
    p.text(440, 78, 'die repräsentativen Räume', class_='panel-sub')
    for n, x, y, t in (
            (1, 134.3, 213.8, 'Empfangssalon'),
            (2, 232.1, 64.3, 'Ahnengalerie'),
            (3, 232.6, 182.3, 'Prunksaal, 17 × 36 m'),
            (4, 185.1, 286.2, 'Speisesaal'),
            (5, 170.5, 229.8, 'Technik und Verwaltung des Museums'),
            (6, 220.8, 99.6, 'Schlosskapelle'),
    ):
        p.kreis(x, y, 8, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1)
        p.text(x, y + 3.5, str(n), class_='lbl', fill=P["grau_dunkel"])
        p.kreis(318, 96 + 22 * n, 8, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1)
        p.text(318, 99.5 + 22 * n, str(n), class_='lbl', fill=P["grau_dunkel"])
        p.text(334, 100 + 22 * n, t, class_='liste')
    p.text(126, 144, 'Haupt-', class_='lbl-sm')
    p.text(126, 154, 'turm', class_='lbl-sm')


# PANEL: 2. OBERGESCHOSS
p.ebene('PANEL: 2. OBERGESCHOSS')
with p.gruppe(transform='translate(10,360)'):
    p.zeichen('rect', width=590, height=340, class_='panel-bg')
    with p.gruppe('clipPath', id='clip2OG'):
        p.zeichen('rect', width=590, height=340)
    with p.gruppe(clip_path='url(#clip2OG)'):
        for d in (
                'M-50,80 Q40,60 130,80 T310,80 T490,80 T670,80', 'M-50,140 Q40,120 130,140 T310,140 T490,140 T670,140',
                'M-50,200 Q40,180 130,200 T310,200 T490,200 T670,200', 'M-50,260 Q40,240 130,260 T310,260 T490,260 T670,260',
        ):
            p.pfad(d, class_='wave')
    with p.gruppe(transform='translate(30,-40) scale(0.47)'):
        p.zeichen('use', href='#wing-outer')
        p.zeichen('use', href='#wing-inner', fill=P["blau_hell2"])
        p.zeichen('use', href='#hauptturm')
        p.zeichen('use', href='#torbau')
        p.zeichen('use', href='#rundturm', x=229.5, y=324.4)
        p.zeichen('use', href='#rundturm', x=338.1, y=227.5)
        p.zeichen('use', href='#rundturm', x=478.5, y=179.1)
        p.zeichen('use', href='#rundturm', x=402.7, y=767.9)
        p.zeichen('use', href='#rundturm', x=272.7, y=692.4)
        p.zeichen('use', href='#rundturm', x=202.1, y=584.2)

        # Prunksaal oberer Teil
        p.ebene('Prunksaal oberer Teil')
        p.rechteck(383.7, 372.4, 95.2, 201.6, fill=P["braun2"], fill_opacity=0.6, stroke=P["braun_dunkel"], stroke_width=2.5)

        # Kapellenempore
        p.ebene('Kapellenempore')
        p.zeichen('polygon', points='368.6,285.0 419.0,259.8 444.2,310.2 393.8,335.4', fill=P["blau_hell"], fill_opacity=0.6, stroke=P["braun_dunkel"], stroke_width=2.5)
    p.text(440, 60, '2. OBERGESCHOSS', class_='panel-title')
    p.text(440, 78, 'Wohngeschoss, acht Bewohner', class_='panel-sub')
    for n, x, y, t in (
            (1, 134.3, 213.8, 'Wilhelm und Elisabeth'),
            (2, 232.1, 64.3, 'Konstantin und Isabelle'),
            (3, 232.6, 182.3, 'Prunksaal, oberer Teil'),
            (4, 185.1, 286.2, 'Antonia, Ferdinand, Eliana, Leopold'),
            (5, 220.8, 99.6, 'Empore der Schlosskapelle'),
    ):
        p.kreis(x, y, 8, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1)
        p.text(x, y + 3.5, str(n), class_='lbl', fill=P["grau_dunkel"])
        p.kreis(318, 96 + 22 * n, 8, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1)
        p.text(318, 99.5 + 22 * n, str(n), class_='lbl', fill=P["grau_dunkel"])
        p.text(334, 100 + 22 * n, t, class_='liste')
    p.text(126, 144, 'Haupt-', class_='lbl-sm')
    p.text(126, 154, 'turm', class_='lbl-sm')


# PANEL: DACHGESCHOSS
p.ebene('PANEL: DACHGESCHOSS')
with p.gruppe(transform='translate(620,360)'):
    p.zeichen('rect', width=590, height=340, class_='panel-bg')
    with p.gruppe('clipPath', id='clipDG'):
        p.zeichen('rect', width=590, height=340)
    with p.gruppe(clip_path='url(#clipDG)'):
        for d in (
                'M-50,80 Q40,60 130,80 T310,80 T490,80 T670,80', 'M-50,140 Q40,120 130,140 T310,140 T490,140 T670,140',
                'M-50,200 Q40,180 130,200 T310,200 T490,200 T670,200', 'M-50,260 Q40,240 130,260 T310,260 T490,260 T670,260',
        ):
            p.pfad(d, class_='wave')
    with p.gruppe(transform='translate(30,-40) scale(0.47)'):
        p.zeichen('use', href='#wing-outer')
        p.zeichen('use', href='#wing-inner', fill=P["creme3"])
        p.zeichen('use', href='#hauptturm')
        p.zeichen('use', href='#torbau')
        p.zeichen('use', href='#rundturm', x=229.5, y=324.4)
        p.zeichen('use', href='#rundturm', x=338.1, y=227.5)
        p.zeichen('use', href='#rundturm', x=478.5, y=179.1)
        p.zeichen('use', href='#rundturm', x=402.7, y=767.9)
        p.zeichen('use', href='#rundturm', x=272.7, y=692.4)
        p.zeichen('use', href='#rundturm', x=202.1, y=584.2)
    p.text(440, 60, 'DACHGESCHOSS', class_='panel-title')
    p.text(440, 78, 'vier Speicher und das Gästezimmer', class_='panel-sub')
    for n, x, y, t in (
            (1, 134.3, 213.8, 'Gästezimmer'),
            (2, 171.0, 101.0, 'Speicher, Gewänder und Möbel'),
            (3, 232.1, 64.3, 'Speicher, Archiv des Anwesens'),
            (4, 262.6, 260.8, 'Speicher, Stühle und Dekoration'),
            (5, 185.1, 286.2, 'Speicher, Spielzeug und Schulhefte'),
    ):
        p.kreis(x, y, 8, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1)
        p.text(x, y + 3.5, str(n), class_='lbl', fill=P["grau_dunkel"])
        p.kreis(318, 96 + 22 * n, 8, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1)
        p.text(318, 99.5 + 22 * n, str(n), class_='lbl', fill=P["grau_dunkel"])
        p.text(334, 100 + 22 * n, t, class_='liste')
    p.text(126, 144, 'Haupt-', class_='lbl-sm')
    p.text(126, 154, 'turm', class_='lbl-sm')


# Fußzeile
p.ebene('Fußzeile')
p.rechteck(0, 0, 1220, 700, fill='none', stroke=P["grau_dunkel2"], stroke_width=2)
p.linie(610, 0, 610, 700, stroke=P["grau_dunkel2"], stroke_width=2)
p.linie(0, 350, 1220, 350, stroke=P["grau_dunkel2"], stroke_width=2)

p.fertig()
