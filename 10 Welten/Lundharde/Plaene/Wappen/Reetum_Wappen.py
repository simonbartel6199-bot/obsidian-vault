#!/usr/bin/env python3
"""Reetum Wappen (Wappen).

Nicht maßstäblich; Blatt 520 x 620 Einheiten.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Reetum_Wappen.py      schreibt Reetum_Wappen.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "gruen": "#3f7a3a",
    "blau_dunkel": "#2a3238",
    "braun_dunkel": "#5a3a22",
    "weiss": "#f7f9fb",
    "blau": "#1f5c9e",
    "blau2": "#5a92c4",
    "braun": "#e8842a",
    "braun2": "#c96b1c",
    "grau_dunkel": "#1a1a1a",
    "ocker": "#c9a227",
}

p = Plan(__file__, '0 0 520 620', 520, 620, massstab=None)

with p.gruppe('defs'):
    with p.gruppe('clipPath', id='s'):
        p.pfad('M60,50 L460,50 L460,330 C460,470 370,540 260,580 C150,540 60,470 60,330 Z')
with p.gruppe(clip_path='url(#s)'):
    p.rechteck(0, 0, 520, 620, fill=P["weiss"])

    # Wellenschildfuss: blauer Wellenbalken unten, Lundsee und Bardau
    p.ebene('Wellenschildfuss: blauer Wellenbalken unten, Lundsee und Bardau')
    p.pfad('M0,470 C40,450 80,490 120,470 C160,450 200,490 240,470 C280,450 320,490 360,470 C400,450 440,490 480,470 C500,462 510,466 520,470 L520,620 L0,620 Z', fill=P["blau"], stroke=P["blau_dunkel"], stroke_width=2.4)
    p.pfad('M0,470 C40,450 80,490 120,470 C160,450 200,490 240,470 C280,450 320,490 360,470 C400,450 440,490 480,470 C500,462 510,466 520,470', fill='none', stroke=P["blau_dunkel"], stroke_width=2.4)

    # zweite, tiefere Wellenlinie
    p.ebene('zweite, tiefere Wellenlinie')
    p.pfad('M0,510 C40,494 80,526 120,510 C160,494 200,526 240,510 C280,494 320,526 360,510 C400,494 440,526 480,510 C500,504 510,506 520,510', fill='none', stroke=P["blau2"], stroke_width=3, opacity=0.7)

    # Das orange Segel, ueber dem Wellenschildfuss
    p.ebene('Das orange Segel, ueber dem Wellenschildfuss')
    p.pfad('M260,120 C220,130 190,170 176,230 C164,282 168,340 186,392 C210,420 240,436 260,440 C280,436 310,420 334,392 C352,340 356,282 344,230 C330,170 300,130 260,120 Z', fill=P["braun"], stroke=P["blau_dunkel"], stroke_width=3, stroke_linejoin='round')

    # Segeltuch-Naehte: leichte vertikale Linien im Segel
    p.ebene('Segeltuch-Naehte: leichte vertikale Linien im Segel')
    p.pfad('M260,140 L260,428 M232,158 C220,220 218,320 236,404 M288,158 C300,220 302,320 284,404', fill='none', stroke=P["braun2"], stroke_width=2, opacity=0.55)

    # Mast (schwarz) hinter dem Segel angedeutet
    p.ebene('Mast (schwarz) hinter dem Segel angedeutet')
    p.linienzug([(260, 110), (260, 448)], stroke=P["blau_dunkel"], stroke_width=4, stroke_linecap='round')

    # Drei gruene Rohrkolben, mittig auf dem Segel
    p.ebene('Drei gruene Rohrkolben, mittig auf dem Segel')
    with p.gruppe(stroke=P["blau_dunkel"], stroke_width=1.8, stroke_linejoin='round'):

        # linker Rohrkolben
        p.ebene('linker Rohrkolben')
        p.pfad('M214,410 C210,360 212,300 220,254', fill='none', stroke=P["gruen"], stroke_width=4, stroke_linecap='round')
        p.zeichen('ellipse', cx=222, cy=238, rx=9, ry=26, fill=P["braun_dunkel"])
        p.linienzug([(222, 208), (222, 214)], stroke=P["gruen"], stroke_width=3, stroke_linecap='round')
        p.pfad('M214,222 C210,214 208,206 210,198 M230,222 C234,214 236,206 234,198', fill='none', stroke=P["gruen"], stroke_width=3, stroke_linecap='round')

        # mittlerer, groesserer Rohrkolben
        p.ebene('mittlerer, groesserer Rohrkolben')
        p.pfad('M260,424 C256,360 258,290 260,236', fill='none', stroke=P["gruen"], stroke_width=4.4, stroke_linecap='round')
        p.zeichen('ellipse', cx=260, cy=216, rx=10.5, ry=30, fill=P["braun_dunkel"])
        p.linienzug([(260, 184), (260, 190)], stroke=P["gruen"], stroke_width=3.2, stroke_linecap='round')
        p.pfad('M250,198 C246,188 244,178 246,168 M270,198 C274,188 276,178 274,168', fill='none', stroke=P["gruen"], stroke_width=3.2, stroke_linecap='round')

        # rechter Rohrkolben
        p.ebene('rechter Rohrkolben')
        p.pfad('M306,410 C310,360 308,300 300,254', fill='none', stroke=P["gruen"], stroke_width=4, stroke_linecap='round')
        p.zeichen('ellipse', cx=298, cy=238, rx=9, ry=26, fill=P["braun_dunkel"])
        p.linienzug([(298, 208), (298, 214)], stroke=P["gruen"], stroke_width=3, stroke_linecap='round')
        p.pfad('M290,222 C286,214 284,206 286,198 M306,222 C310,214 312,206 310,198', fill='none', stroke=P["gruen"], stroke_width=3, stroke_linecap='round')
p.pfad('M60,50 L460,50 L460,330 C460,470 370,540 260,580 C150,540 60,470 60,330 Z', fill='none', stroke=P["grau_dunkel"], stroke_width=8, stroke_linejoin='round')
p.pfad('M60,50 L460,50 L460,330 C460,470 370,540 260,580 C150,540 60,470 60,330 Z', fill='none', stroke=P["ocker"], stroke_width=2.8, stroke_linejoin='round')

p.fertig()
