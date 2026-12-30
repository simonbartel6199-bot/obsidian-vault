#!/usr/bin/env python3
"""Wappen von Ehrenfeld (Wappen).

Nicht maßstäblich; Blatt 520 x 780 Einheiten.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Wappen_von_Ehrenfeld.py      schreibt Wappen_von_Ehrenfeld.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "blau_dunkel": "#2a3238",
    "weiss": "#f7f9fb",
    "ocker": "#c9a227",
    "blau": "#1f5c9e",
    "grau_dunkel": "#1a1a1a",
    "grau_dunkel2": "#2f3439",
    "grau": "#c9c9cf",
    "grau2": "#8a8a92",
    "blau2": "#4a86c4",
}

p = Plan(__file__, '0 0 520 780', 520, 780, massstab=None)

with p.gruppe('defs'):
    with p.gruppe('clipPath', id='s'):
        p.pfad('M60,210 L460,210 L460,490 C460,630 370,700 260,740 C150,700 60,630 60,490 Z')

# Helmzier: wachsender Schwan zwischen zwei Büffelhörnern
p.ebene('Helmzier: wachsender Schwan zwischen zwei Büffelhörnern')
p.pfad('M232,150 C204,120 200,80 222,44 C226,50 228,56 228,64 C220,86 224,112 240,134 C238,140 235,146 232,150 Z', fill=P["blau"], stroke=P["blau_dunkel"], stroke_width=2.4, stroke_linejoin='round')
p.pfad('M288,150 C316,120 320,80 298,44 C294,50 292,56 292,64 C300,86 296,112 280,134 C282,140 285,146 288,150 Z', fill=P["ocker"], stroke=P["blau_dunkel"], stroke_width=2.4, stroke_linejoin='round')
p.pfad('M260,180 C240,180 226,164 226,144 C226,116 240,88 260,70 C280,88 294,116 294,144 C294,164 280,180 260,180 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.6, stroke_linejoin='round')
p.pfad('M260,70 C266,60 276,54 286,56 C282,64 272,72 262,74 Z', fill=P["grau_dunkel2"], stroke=P["blau_dunkel"], stroke_width=1.6, stroke_linejoin='round')
p.kreis(268, 62, 2.6, fill=P["grau_dunkel"])
p.pfad('M244,108 C230,102 220,90 220,78 C232,80 244,92 250,104 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=1.8, stroke_linejoin='round')
p.pfad('M276,108 C290,102 300,90 300,78 C288,80 276,92 270,104 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=1.8, stroke_linejoin='round')

# Helm
p.ebene('Helm')
p.pfad('M200,182 C200,155 320,155 320,182 L320,208 L200,208 Z', fill=P["grau"], stroke=P["blau_dunkel"], stroke_width=3, stroke_linejoin='round')
p.flaeche([(195, 206), (325, 206), (318, 222), (202, 222)], fill=P["grau2"], stroke=P["blau_dunkel"], stroke_width=2.4, stroke_linejoin='round')
p.rechteck(248, 162, 24, 26, fill=P["blau_dunkel"])
p.kreis(260, 174, 6, fill=P["grau_dunkel"])

# Helmdecke
p.ebene('Helmdecke')
p.pfad('M205,210 C160,228 130,278 150,328 C120,318 90,288 100,248 C80,288 90,338 130,368 L200,222 Z', fill=P["blau"], stroke=P["blau_dunkel"], stroke_width=2.2, stroke_linejoin='round')
p.pfad('M315,210 C360,228 390,278 370,328 C400,318 430,288 420,248 C440,288 430,338 390,368 L320,222 Z', fill=P["blau"], stroke=P["blau_dunkel"], stroke_width=2.2, stroke_linejoin='round')
p.pfad('M205,210 C170,222 148,258 158,296 C138,288 118,266 122,238 L200,222 Z', fill=P["ocker"], stroke=P["blau_dunkel"], stroke_width=1.6, stroke_linejoin='round')
p.pfad('M315,210 C350,222 372,258 362,296 C382,288 402,266 398,238 L320,222 Z', fill=P["ocker"], stroke=P["blau_dunkel"], stroke_width=1.6, stroke_linejoin='round')

# Schild
p.ebene('Schild')
with p.gruppe(clip_path='url(#s)'):
    p.rechteck(0, 160, 520, 620, fill=P["ocker"])

    # Wellenbalken
    p.ebene('Wellenbalken')
    p.pfad('M20,490 C60,460 100,460 140,490 C180,520 220,520 260,490 C300,460 340,460 380,490 C420,520 460,520 500,490 L500,580 C460,610 420,610 380,580 C340,550 300,550 260,580 C220,610 180,610 140,580 C100,550 60,550 20,580 Z', fill=P["blau"], stroke=P["blau_dunkel"], stroke_width=3, stroke_linejoin='round')
    p.pfad('M20,460 C60,430 100,430 140,460 C180,490 220,490 260,460 C300,430 340,430 380,460 C420,490 460,490 500,460 L500,490 C460,520 420,520 380,490 C340,460 300,460 260,490 C220,520 180,520 140,490 C100,460 60,460 20,490 Z', fill=P["blau2"], opacity=0.5)

    # Schwan, auf dem Wellenbalken sitzend
    p.ebene('Schwan, auf dem Wellenbalken sitzend')
    p.pfad('M260,310 C300,310 326,340 326,380 C326,416 306,442 274,450 L274,500 C274,512 264,520 252,520 L250,520 C238,520 228,512 228,500 L228,450 C200,442 184,416 184,384 C184,342 216,310 260,310 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.8, stroke_linejoin='round')

    # Hals, S-Kurve
    p.ebene('Hals, S-Kurve')
    p.pfad('M296,342 C316,320 322,290 306,262 C294,242 274,228 256,226 C264,246 268,268 260,286 C274,292 288,314 288,338 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.6, stroke_linejoin='round')

    # Kopf
    p.ebene('Kopf')
    p.pfad('M258,216 C250,204 250,190 260,180 C270,190 272,206 264,218 C262,220 260,220 258,216 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.2, stroke_linejoin='round')
    p.pfad('M262,182 C270,176 282,174 290,178 C284,184 274,188 264,188 Z', fill=P["grau_dunkel2"], stroke=P["blau_dunkel"], stroke_width=1.6, stroke_linejoin='round')
    p.kreis(270, 182, 2.6, fill=P["grau_dunkel"])

    # Flügel, erhoben
    p.ebene('Flügel, erhoben')
    p.pfad('M258,350 C230,320 200,308 168,312 C186,332 200,356 204,382 C214,364 232,352 254,350 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.4, stroke_linejoin='round')
    p.pfad('M258,350 C286,320 316,308 348,312 C330,332 316,356 312,382 C302,364 284,352 262,350 Z', fill=P["weiss"], stroke=P["blau_dunkel"], stroke_width=2.4, stroke_linejoin='round')
    p.pfad('M178,320 C194,336 204,356 208,376 M338,320 C322,336 312,356 308,376', fill='none', stroke=P["blau_dunkel"], stroke_width=1.6, stroke_linecap='round')
p.pfad('M60,210 L460,210 L460,490 C460,630 370,700 260,740 C150,700 60,630 60,490 Z', fill='none', stroke=P["grau_dunkel"], stroke_width=8, stroke_linejoin='round')
p.pfad('M60,210 L460,210 L460,490 C460,630 370,700 260,740 C150,700 60,630 60,490 Z', fill='none', stroke=P["ocker"], stroke_width=2.8, stroke_linejoin='round')

p.fertig()
