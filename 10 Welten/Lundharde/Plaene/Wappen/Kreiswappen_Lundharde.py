#!/usr/bin/env python3
"""Kreiswappen Lundharde (Wappen).

Nicht maßstäblich; Blatt 520 x 620 Einheiten.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Kreiswappen_Lundharde.py      schreibt Kreiswappen_Lundharde.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "blau_dunkel": "#2a3238",
    "weiss": "#f7f9fb",
    "grau_dunkel": "#1a1a1a",
    "blau": "#1f5c9e",
    "gruen": "#3f7a3a",
    "grau_dunkel2": "#2f3439",
    "rot": "#a83232",
    "ocker": "#c9a227",
}

p = Plan(__file__, '0 0 520 620', 520, 620, massstab=None)

with p.gruppe('defs'):
    with p.gruppe('clipPath', id='s'):
        p.pfad('M60,50 L460,50 L460,330 C460,470 370,540 260,580 C150,540 60,470 60,330 Z')
with p.gruppe(clip_path='url(#s)'):
    p.rechteck(0, 0, 260, 620, fill=P["blau"])
    p.rechteck(260, 0, 260, 620, fill=P["gruen"])
    for punkte in (
            [(260.0, 314.0), (298.0, 296.0), (340.0, 272.0), (378.0, 240.0), (408.0, 202.0), (428.0, 160.0), (438.0, 182.0),
             (430.0, 214.0), (414.0, 244.0), (440.0, 214.0), (452.0, 182.0), (458.0, 206.0), (448.0, 240.0), (430.0, 268.0),
             (452.0, 250.0), (462.0, 224.0), (464.0, 250.0), (450.0, 286.0), (426.0, 314.0), (392.0, 338.0), (348.0, 350.0),
             (302.0, 348.0), (260.0, 336.0)],
            [(260.0, 314.0), (222.0, 296.0), (180.0, 272.0), (142.0, 240.0), (112.0, 202.0), (92.0, 160.0), (82.0, 182.0),
             (90.0, 214.0), (106.0, 244.0), (80.0, 214.0), (68.0, 182.0), (62.0, 206.0), (72.0, 240.0), (90.0, 268.0),
             (68.0, 250.0), (58.0, 224.0), (56.0, 250.0), (70.0, 286.0), (94.0, 314.0), (128.0, 338.0), (172.0, 350.0),
             (218.0, 348.0), (260.0, 336.0)],
    ):
        p.flaeche(punkte, fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.4, stroke_linejoin='round')
    p.linienzuege([[(246, 432), (228, 548)],
                    [(274, 432), (292, 548)]], fill='none', stroke=P["blau_dunkel"], stroke_width=5.5, stroke_linecap='round')
    p.linienzuege([[(228, 548), (208, 556)],
                    [(228, 548), (220, 566)],
                    [(228, 548), (236, 564)],
                    [(292, 548), (312, 556)],
                    [(292, 548), (300, 566)],
                    [(292, 548), (284, 564)]], fill='none', stroke=P["blau_dunkel"], stroke_width=3.4, stroke_linecap='round')
    p.pfad('M232,398 C214,420 200,448 196,474 C214,466 232,452 244,436 M260,410 C258,440 258,468 262,492 C270,468 274,440 274,412 M288,398 C306,420 320,448 324,474 C306,466 288,452 276,436', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.4, stroke_linejoin='round')
    p.pfad('M260,300 C288,300 306,320 308,352 C310,388 296,424 260,436 C224,424 210,388 212,352 C214,320 232,300 260,300 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.6, stroke_linejoin='round')
    p.pfad('M244,306 C238,278 238,248 244,220 C248,200 254,186 260,178 C266,186 272,200 276,220 C282,248 282,278 276,306 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.4, stroke_linejoin='round')
    p.pfad('M260,178 C270,170 282,166 292,168 C300,170 302,178 296,184 C288,192 272,194 262,190 C256,187 256,182 260,178 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.2, stroke_linejoin='round')
    p.flaeche([(294, 172), (350, 164), (296, 184)], fill=P["grau_dunkel2"], stroke=P["blau_dunkel"], stroke_width=1.6, stroke_linejoin='round')
    p.pfad('M264,170 C258,162 256,154 258,148 C266,152 274,160 278,168 Z', fill=P["rot"], stroke=P["blau_dunkel"], stroke_width=1.6)
    p.kreis(280, 176, 3.4, fill=P["grau_dunkel"])
p.pfad('M60,50 L460,50 L460,330 C460,470 370,540 260,580 C150,540 60,470 60,330 Z', fill='none', stroke=P["grau_dunkel"], stroke_width=8, stroke_linejoin='round')
p.pfad('M60,50 L460,50 L460,330 C460,470 370,540 260,580 C150,540 60,470 60,330 Z', fill='none', stroke=P["ocker"], stroke_width=2.8, stroke_linejoin='round')

p.fertig()
