#!/usr/bin/env python3
"""Rettungsdienst Lundharde — Fahrzeugdesign (Feuerwehr).

Nicht maßstäblich; Blatt 1200 x 580 Einheiten.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Fahrzeugdesign_Rettungsdienst.py      schreibt Fahrzeugdesign_Rettungsdienst.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "neongelb_duenne": "#e8e600",  # Neongelb: dünne Konturlinie, Streifen- und Türkontur, reflektierend
    "diagonalstreifen_eck": "#c1121c",  # Diagonalstreifen Eck zu Eck, reflektierend
    "grau": "#c7cbce",
    "grau2": "#6a625a",
    "tagesleuchtrot_streifen": "#ff2a2a",  # Tagesleuchtrot: Streifen oben und unten, umlaufend, reflektierend
    "blau": "#8fa6b8",
    "grau_dunkel": "#3a3f45",
    "grau3": "#9a9186",
    "grundfolierung_weiss": "#f7f7f6",  # Grundfolierung Weiß, nicht reflektierend
    "weiss": "#ffffff",
    "sand": "#c9c2b6",
    "grau_hell": "#f5f6f7",
    "blau_hell": "#bcd4e6",
    "grau4": "#7d848b",
    "grau_dunkel2": "#22252a",
    "grau5": "#8d949b",
    "braun_dunkel": "#4a443c",
    "grau6": "#8a8175",
    "grau_hell2": "#f4f1ea",
    "grau_dunkel3": "#2a2622",
    "grau_hell3": "#e8eaec",
    "grau_dunkel4": "#22262a",
    "grau_hell4": "#dfe3e6",
    "blau_dunkel": "#2b3138",
    "rot": "#8f0b1d",
}

p = Plan(__file__, '0 0 1200 580', 1200, 580, massstab=None)

p.zeichen('rect', width=1200, height=580, fill=P["grau_hell2"])
p.text(60, 52, 'Rettungsdienst Lundharde — Fahrzeugdesign', font_family='Helvetica,Arial,sans-serif', font_size=27, font_weight='bold', fill=P["grau_dunkel3"])
p.text(60, 78, 'RTW mit Kofferaufbau, Mercedes-Benz Sprinter · diagonaler Streifen Eck zu Eck mit DRK-Schriftzug · tagesleuchtrote Umlaufstreifen · neongelbe Konturlinie', font_family='Helvetica,Arial,sans-serif', font_size=14, fill=P["grau2"])
p.text(60, 116, 'SEITE', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', fill=P["grau2"], letter_spacing=1.5)
p.rechteck(60.0, 248.0, 700.0, 10.0, fill=P["sand"])
with p.gruppe('defs'):
    with p.gruppe('clipPath', id='box'):
        p.rechteck(430, 96, 330, 154)

# Sprinter-Fahrerkabine: laenger, flacher, wie im Referenzfoto
p.ebene('Sprinter-Fahrerkabine: laenger, flacher, wie im Referenzfoto')
p.pfad('M60,250 L60,206 C60,196 66,188 76,184 L150,166 C160,150 174,140 192,136 L300,136 L300,250 Z', fill=P["grau_hell"], stroke=P["grau"], stroke_width=2)

# Motorhaube
p.ebene('Motorhaube')
p.pfad('M60,206 C60,196 66,188 76,184 L150,166 C138,182 130,200 128,220 L60,220 Z', fill=P["grau_hell3"], stroke=P["grau"], stroke_width=1.6)

# Windschutzscheibe, stark geneigt wie Sprinter
p.ebene('Windschutzscheibe, stark geneigt wie Sprinter')
p.pfad('M156,160 C168,148 180,140 194,138 L296,138 L296,178 L172,178 Z', fill=P["blau_hell"], stroke=P["blau"], stroke_width=2)

# Seitenfenster Fahrer
p.ebene('Seitenfenster Fahrer')
p.rechteck(220, 142, 72, 34, fill=P["blau_hell"], stroke=P["blau"], stroke_width=1.6)

# Aussenspiegel
p.ebene('Aussenspiegel')
p.flaeche([(296, 150), (312, 146), (314, 156), (298, 160)], fill=P["grau_dunkel"], stroke=P["grau_dunkel4"], stroke_width=1.2)

# Scheinwerfer
p.ebene('Scheinwerfer')
p.zeichen('ellipse', cx=70, cy=212, rx=7, ry=10, fill=P["grau_hell4"], stroke=P["blau"], stroke_width=1.4)
p.rechteck(80, 220, 16, 10, rx=2, fill=P["blau_dunkel"])

# Tuer Fahrerkabine
p.ebene('Tuer Fahrerkabine')
p.linie(300, 178, 300, 250, stroke=P["grau"], stroke_width=1.6)
p.rechteck(270, 200, 10, 4, rx=2, fill=P["grau4"])

# Radlauf-Sicke vorne
p.ebene('Radlauf-Sicke vorne')
p.pfad('M96,250 C96,236 108,226 128,226 C148,226 160,236 160,250', fill='none', stroke=P["grau"], stroke_width=2)

# Uebergang Kabine zu hoeherem, quadratischerem Kofferaufbau
p.ebene('Uebergang Kabine zu hoeherem, quadratischerem Kofferaufbau')
p.flaeche([(300, 136), (300, 96), (430, 96), (430, 136)], fill=P["grau_hell"], stroke=P["grau"], stroke_width=2)

# Kofferaufbau: kompakt, annaehernd quadratisch wie im Referenzfoto
p.ebene('Kofferaufbau: kompakt, annaehernd quadratisch wie im Referenzfoto')

# Grundfolierung Weiß, nicht reflektierend
p.rechteck(430.0, 96.0, 330.0, 154.0, fill=P["grundfolierung_weiss"], stroke=P["grau"], stroke_width=2)

# diagonaler Streifen, exakt von unterem linkem Eck (430,250) zu oberem rechtem Eck (760,96)
p.ebene('diagonaler Streifen, exakt von unterem linkem Eck (430,250) zu oberem rechtem Eck (760,96)')
with p.gruppe(clip_path='url(#box)'):
    with p.gruppe(transform='translate(595,173) rotate(-25.05)'):

        # Gesamtlaenge der Diagonale: 364.2
        p.ebene('Gesamtlaenge der Diagonale: 364.2')

        # Diagonalstreifen Eck zu Eck, reflektierend (2)
        p.rechteck(-182.1, -16, 140, 32, fill=P["diagonalstreifen_eck"])
        p.rechteck(42.1, -16, 140, 32, fill=P["diagonalstreifen_eck"])
        p.linie(-182.1, -16, 182.1, -16, stroke=P["neongelb_duenne"], stroke_width=1.6)
        p.linie(-182.1, 16, 182.1, 16, stroke=P["neongelb_duenne"], stroke_width=1.6)

# DRK-Schriftzug in der Luecke, exakt auf der Mittellinie der Diagonale, gleicher Winkel
p.ebene('DRK-Schriftzug in der Luecke, exakt auf der Mittellinie der Diagonale, gleicher Winkel')
with p.gruppe(transform='translate(595,173) rotate(-25.05)', font_family='Helvetica,Arial,sans-serif', font_weight='bold'):
    p.text(0, 8, 'DRK', font_size=20, text_anchor='middle', fill=P["diagonalstreifen_eck"], stroke=P["weiss"], stroke_width=2.6, paint_order='stroke')

# Seitentuer im Kofferaufbau, mit Fenster, Kontur neongelb
p.ebene('Seitentuer im Kofferaufbau, mit Fenster, Kontur neongelb')
p.rechteck(452, 120, 120, 120, fill='none', stroke=P["neongelb_duenne"], stroke_width=1.8)
p.rechteck(466, 132, 60, 42, fill=P["grau_dunkel"], stroke=P["blau"], stroke_width=1.4)
p.rechteck(548, 210, 20, 10, rx=2, fill=P["grau4"])

# Rueckwand-Tuerkontur
p.ebene('Rueckwand-Tuerkontur')
p.linie(720, 96, 720, 250, stroke=P["neongelb_duenne"], stroke_width=1.6)
p.kreis(128.0, 254.0, 38.0, fill=P["grau_dunkel2"])
p.kreis(128.0, 254.0, 17.0, fill=P["grau5"])
p.kreis(620.0, 254.0, 38.0, fill=P["grau_dunkel2"])
p.kreis(620.0, 254.0, 17.0, fill=P["grau5"])

# tagesleuchtrote Umlaufstreifen oben und unten
p.ebene('tagesleuchtrote Umlaufstreifen oben und unten')

# Tagesleuchtrot: Streifen oben und unten, umlaufend, reflektierend (2)
p.rechteck(300, 102, 460, 8, fill=P["tagesleuchtrot_streifen"])
p.rechteck(60, 240, 700, 8, fill=P["tagesleuchtrot_streifen"])
with p.gruppe(font_family='Helvetica,Arial,sans-serif', font_size=12, fill=P["grau2"]):
    p.linienzug([(760, 90), (900, 90)], stroke=P["grau3"], stroke_width=1)
    p.text(906, 94, 'Tagesleuchtrot, umlaufend')
    p.linienzug([(700, 110), (900, 140)], stroke=P["grau3"], stroke_width=1)
    p.text(906, 144, 'Diagonalstreifen rot, Kontur neongelb dünn')
    p.linienzug([(595, 150), (900, 190)], stroke=P["grau3"], stroke_width=1)
    p.text(906, 194, 'DRK, rot mit weißer Kontur, in der Lücke')
    p.linienzug([(500, 160), (900, 246)], stroke=P["grau3"], stroke_width=1)
    p.text(906, 250, 'Kofferaufbau, Grundfolierung weiß, nicht reflektierend')
p.text(60, 386, 'HECK', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', fill=P["grau2"], letter_spacing=1.5)
p.rechteck(60, 518, 250, 10, fill=P["sand"])

# Grundfolierung Weiß, nicht reflektierend
p.rechteck(66, 402, 238, 116, fill=P["grundfolierung_weiss"], stroke=P["grau"], stroke_width=2)

# Tagesleuchtrot: Streifen oben und unten, umlaufend, reflektierend (2)
p.rechteck(66, 402, 238, 8, fill=P["tagesleuchtrot_streifen"])
p.rechteck(66, 510, 238, 8, fill=P["tagesleuchtrot_streifen"])

# Hecktueren mit Fenstern und DRK-Logo, Kontur neongelb duenn
p.ebene('Hecktueren mit Fenstern und DRK-Logo, Kontur neongelb duenn')
p.rechteck(96, 420, 88, 72, fill=P["grau_dunkel"], stroke=P["neongelb_duenne"], stroke_width=1.6)
p.rechteck(188, 420, 88, 72, fill=P["grau_dunkel"], stroke=P["neongelb_duenne"], stroke_width=1.6)
p.linie(185, 411, 185, 509, stroke=P["neongelb_duenne"], stroke_width=1.6)
with p.gruppe(transform='translate(185,456)'):
    p.zeichen('circle', r=34, fill=P["weiss"], stroke=P["diagonalstreifen_eck"], stroke_width=3)

    # Diagonalstreifen Eck zu Eck, reflektierend (2)
    p.rechteck(-6, -22, 12, 44, fill=P["diagonalstreifen_eck"])
    p.rechteck(-22, -6, 44, 12, fill=P["diagonalstreifen_eck"])
p.text(185, 503, 'DRK-Kreisverband Lundharde', font_family='Helvetica,Arial,sans-serif', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])
with p.gruppe():

    # Diagonalstreifen Eck zu Eck, reflektierend
    p.rechteck(66, 411, 10, 98, fill=P["diagonalstreifen_eck"])
    p.linie(66, 411, 66, 509, stroke=P["neongelb_duenne"], stroke_width=1.6)
    p.linie(76, 411, 76, 509, stroke=P["neongelb_duenne"], stroke_width=1.6)
    p.rechteck(294, 411, 10, 98, fill=P["diagonalstreifen_eck"])
    p.linie(294, 411, 294, 509, stroke=P["neongelb_duenne"], stroke_width=1.6)
    p.linie(304, 411, 304, 509, stroke=P["neongelb_duenne"], stroke_width=1.6)
with p.gruppe(transform='translate(400,400)', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["braun_dunkel"]):
    p.text(0, 0, 'FARBEN UND MERKMALE', font_size=13, font_weight='bold', fill=P["grau2"], letter_spacing=1.2)

    # Grundfolierung Weiß, nicht reflektierend
    p.rechteck(0, 16, 30, 20, fill=P["grundfolierung_weiss"], stroke=P["grau"])
    p.text(40, 31, 'Grundfolierung Weiß, nicht reflektierend')

    # Tagesleuchtrot: Streifen oben und unten, umlaufend, reflektierend
    p.rechteck(0, 44, 30, 20, fill=P["tagesleuchtrot_streifen"], stroke=P["diagonalstreifen_eck"])
    p.text(40, 59, 'Tagesleuchtrot: Streifen oben und unten, umlaufend, reflektierend')

    # Diagonalstreifen Eck zu Eck, reflektierend
    p.rechteck(0, 72, 30, 20, fill=P["diagonalstreifen_eck"], stroke=P["rot"])
    p.text(40, 87, 'Diagonalstreifen Eck zu Eck, reflektierend')

    # Neongelb: dünne Konturlinie, Streifen- und Türkontur, reflektierend
    p.rechteck(0, 100, 30, 4, fill=P["neongelb_duenne"])
    p.text(40, 106, 'Neongelb: dünne Konturlinie, Streifen- und Türkontur, reflektierend')
    p.kreis(15, 128, 10, fill=P["weiss"], stroke=P["diagonalstreifen_eck"], stroke_width=2.4)
    p.text(40, 133, 'DRK-Logo im Heckfenster, rotes Kreuz')
    p.text(0, 161, 'DRK-Schriftzug in der Lücke der Diagonale: D unten, K oben,', font_size=12, fill=P["grau6"])
    p.text(0, 177, 'rot mit weißer Kontur, im selben Winkel wie der Streifen', font_size=12, fill=P["grau6"])

p.fertig()
