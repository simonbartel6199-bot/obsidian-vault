#!/usr/bin/env python3
"""Nesborg Wappen (Wappen).

Nicht maßstäblich; Blatt 520 x 620 Einheiten.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Nesborg_Wappen.py      schreibt Nesborg_Wappen.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "blau_dunkel": "#2a3238",
    "ocker": "#c9a227",
    "weiss": "#f7f9fb",
    "blau": "#1f5c9e",
    "blau2": "#5a92c4",
    "rot": "#a83232",
    "grau_dunkel": "#1a1a1a",
}

p = Plan(__file__, '0 0 520 620', 520, 620, massstab=None)

with p.gruppe('defs'):
    with p.gruppe('clipPath', id='s'):
        p.pfad('M60,50 L460,50 L460,330 C460,470 370,540 260,580 C150,540 60,470 60,330 Z')
with p.gruppe(clip_path='url(#s)'):
    p.rechteck(0, 0, 520, 620, fill=P["weiss"])

    # Wellenschildfuss: Lundsee und Kanal
    p.ebene('Wellenschildfuss: Lundsee und Kanal')
    p.pfad('M0,470 C40,450 80,490 120,470 C160,450 200,490 240,470 C280,450 320,490 360,470 C400,450 440,490 480,470 C500,462 510,466 520,470 L520,620 L0,620 Z', fill=P["blau"], stroke=P["blau_dunkel"], stroke_width=2.4)
    p.pfad('M0,470 C40,450 80,490 120,470 C160,450 200,490 240,470 C280,450 320,490 360,470 C400,450 440,490 480,470 C500,462 510,466 520,470', fill='none', stroke=P["blau_dunkel"], stroke_width=2.4)
    p.pfad('M0,510 C40,494 80,526 120,510 C160,494 200,526 240,510 C280,494 320,526 360,510 C400,494 440,526 480,510 C500,504 510,506 520,510', fill='none', stroke=P["blau2"], stroke_width=3, opacity=0.7)

    # Der rote Dom mit drei Tuermen, ueber dem Wellenschildfuss
    p.ebene('Der rote Dom mit drei Tuermen, ueber dem Wellenschildfuss')
    with p.gruppe(fill=P["rot"], stroke=P["blau_dunkel"], stroke_width=2.6, stroke_linejoin='round'):

        # Langhaus / Sockelbau, verbindet die drei Tuerme
        p.ebene('Langhaus / Sockelbau, verbindet die drei Tuerme')
        p.flaeche([(180, 440), (180, 380), (340, 380), (340, 440)])

        # linker Rundturm, welsche Haube
        p.ebene('linker Rundturm, welsche Haube')
        p.pfad('M178,440 L178,220 C178,196 194,180 214,180 C234,180 250,196 250,220 L250,440 Z')
        p.pfad('M214,180 C198,180 186,164 186,146 C186,128 198,112 214,96 C230,112 242,128 242,146 C242,164 230,180 214,180 Z')
        p.kreis(214, 90, 6, fill=P["ocker"], stroke=P["blau_dunkel"], stroke_width=1.6)

        # rechter Rundturm, welsche Haube (Spiegelbild)
        p.ebene('rechter Rundturm, welsche Haube (Spiegelbild)')
        p.pfad('M270,440 L270,220 C270,196 286,180 306,180 C326,180 342,196 342,220 L342,440 Z')
        p.pfad('M306,180 C290,180 278,164 278,146 C278,128 290,112 306,96 C322,112 334,128 334,146 C334,164 322,180 306,180 Z')
        p.kreis(306, 90, 6, fill=P["ocker"], stroke=P["blau_dunkel"], stroke_width=1.6)

        # Mittelturm, hoeher, mit steilem Helm, zugleich Portal
        p.ebene('Mittelturm, hoeher, mit steilem Helm, zugleich Portal')
        for punkte in (
                [(232, 440), (232, 200), (288, 200), (288, 440)],
                [(232, 200), (260, 110), (288, 200)],
        ):
            p.flaeche(punkte)
        p.kreis(260, 102, 7, fill=P["ocker"], stroke=P["blau_dunkel"], stroke_width=1.8)

        # Portal im Mittelturm-Sockel
        p.ebene('Portal im Mittelturm-Sockel')
        p.pfad('M250,440 L250,404 C250,392 254,384 260,384 C266,384 270,392 270,404 L270,440 Z', fill=P["weiss"])

        # Fensteroeffnungen, angedeutet, in Rundtuermen
        p.ebene('Fensteroeffnungen, angedeutet, in Rundtuermen')
        p.linienzuege([[(214, 260), (214, 300)],
                        [(306, 260), (306, 300)]], stroke=P["weiss"], stroke_width=6, stroke_linecap='round')
p.pfad('M60,50 L460,50 L460,330 C460,470 370,540 260,580 C150,540 60,470 60,330 Z', fill='none', stroke=P["grau_dunkel"], stroke_width=8, stroke_linejoin='round')
p.pfad('M60,50 L460,50 L460,330 C460,470 370,540 260,580 C150,540 60,470 60,330 Z', fill='none', stroke=P["ocker"], stroke_width=2.8, stroke_linejoin='round')

p.fertig()
