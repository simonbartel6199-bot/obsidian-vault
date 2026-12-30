#!/usr/bin/env python3
"""Kreisdesign der Dorfwehren — Fahrzeugdesign (Feuerwehr).

Nicht maßstäblich; Blatt 1200 x 580 Einheiten.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Kreisdesign_Dorfwehren.py      schreibt Kreisdesign_Dorfwehren.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "feuerrot_grundlackierung": "#c1121c",  # RAL 3000 Feuerrot, Grundlackierung
    "reflektierendes_weiss": "#ffffff",  # reflektierendes Weiß: Streifen oben und unten
    "grau": "#6a625a",
    "grau_dunkel": "#22262a",
    "grau2": "#9a9186",
    "rot": "#8f0b1d",
    "weiss": "#f7f9fb",
    "blau_dunkel": "#2b3138",
    "rollos_geraeteraeume": "#3a3f45",  # Rollos der Geräteräume, anthrazit, einheitlich
    "ocker": "#d8e600",
    "sand": "#c9c2b6",
    "tuer_gruppenkabine": "#1d2024",  # Tür der Gruppenkabine, schwarz
    "blau": "#4f7fe0",
    "grau_dunkel2": "#22252a",
    "grau3": "#8d949b",
    "blau2": "#1f5c9e",
    "gruen": "#3f7a3a",
    "grau4": "#8a8175",
    "grau_hell": "#f4f1ea",
    "grau_dunkel3": "#2a2622",
    "grau_dunkel4": "#0f1113",
    "grau5": "#7d848b",
    "blau3": "#1b3f8f",
    "grau_hell2": "#cfd3d6",
    "grau_hell3": "#e6e9ec",
    "braun_dunkel": "#4a443c",
    "grau6": "#a9b0b6",
    "ocker2": "#9aa300",
}

p = Plan(__file__, '0 0 1200 580', 1200, 580, massstab=None)

p.zeichen('rect', width=1200, height=580, fill=P["grau_hell"])
p.text(60, 52, 'Kreisdesign der Dorfwehren — Fahrzeugdesign', font_family='Helvetica,Arial,sans-serif', font_size=27, font_weight='bold', fill=P["grau_dunkel3"])
p.text(60, 78, 'RAL 3000 Feuerrot · Streifen oben und unten umlaufend weiß · Rollos anthrazit · schwarze Kabinentür · Ortsname statt Stadtwappen', font_family='Helvetica,Arial,sans-serif', font_size=14, fill=P["grau"])
p.text(60, 116, 'SEITE', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', fill=P["grau"], letter_spacing=1.5)
p.rechteck(60.0, 248.0, 880.0, 10.0, fill=P["sand"])

# RAL 3000 Feuerrot, Grundlackierung
p.rechteck(330.0, 128.0, 612.0, 122.0, fill=P["feuerrot_grundlackierung"])
p.flaeche([(60.0, 250.0), (60.0, 168.0), (96.0, 168.0), (128.0, 132.0), (330.0, 132.0), (330.0, 250.0)], fill=P["feuerrot_grundlackierung"])
p.flaeche([(112.0, 166.0), (134.0, 142.0), (214.0, 142.0), (214.0, 166.0)], fill=P["blau_dunkel"])
p.rechteck(226.0, 142.0, 86.0, 30.0, rx=3, fill=P["blau_dunkel"])

# Tür der Gruppenkabine, schwarz
p.rechteck(220.0, 136.0, 92.0, 110.0, fill=P["tuer_gruppenkabine"], stroke=P["grau_dunkel4"], stroke_width=2)
p.rechteck(228.0, 144.0, 76.0, 28.0, rx=3, fill=P["blau_dunkel"])
p.rechteck(288.0, 188.0, 12.0, 4.0, rx=2, fill=P["grau5"])
p.rechteck(140.0, 122.0, 150.0, 12.0, rx=4, fill=P["blau3"])
p.rechteck(150.0, 124.0, 26.0, 8.0, rx=3, fill=P["blau"])
p.rechteck(254.0, 124.0, 26.0, 8.0, rx=3, fill=P["blau"])

# Rollo-Geraeteraeume, anthrazit statt bunt
p.ebene('Rollo-Geraeteraeume, anthrazit statt bunt')

# Rollos der Geräteräume, anthrazit, einheitlich
p.rechteck(344.0, 146.0, 188.0, 92.0, fill=P["rollos_geraeteraeume"], stroke=P["grau_dunkel"], stroke_width=2)
p.linienzuege([[(344, 157.5), (532, 157.5)],
                [(344, 169), (532, 169)],
                [(344, 180.5), (532, 180.5)],
                [(344, 192), (532, 192)],
                [(344, 203.5), (532, 203.5)],
                [(344, 215), (532, 215)],
                [(344, 226.5), (532, 226.5)]], stroke=P["grau_dunkel"], stroke_width=1.1, opacity=0.6)
p.rechteck(540.0, 146.0, 188.0, 92.0, fill=P["rollos_geraeteraeume"], stroke=P["grau_dunkel"], stroke_width=2)
p.linienzuege([[(540, 157.5), (728, 157.5)],
                [(540, 169), (728, 169)],
                [(540, 180.5), (728, 180.5)],
                [(540, 192), (728, 192)],
                [(540, 203.5), (728, 203.5)],
                [(540, 215), (728, 215)],
                [(540, 226.5), (728, 226.5)]], stroke=P["grau_dunkel"], stroke_width=1.1, opacity=0.6)

# rechtes Feld: Ortsname statt Wappen
p.ebene('rechtes Feld: Ortsname statt Wappen')

# RAL 3000 Feuerrot, Grundlackierung
p.rechteck(736.0, 146.0, 188.0, 92.0, fill=P["feuerrot_grundlackierung"], stroke=P["rot"], stroke_width=2)
p.text(830, 198, 'Ortsname', font_family='Helvetica,Arial,sans-serif', font_size=22, font_weight='bold', text_anchor='middle', fill=P["reflektierendes_weiss"])
p.kreis(176.0, 254.0, 40.0, fill=P["grau_dunkel2"])
p.kreis(176.0, 254.0, 18.0, fill=P["grau3"])
p.kreis(700.0, 254.0, 40.0, fill=P["grau_dunkel2"])
p.kreis(700.0, 254.0, 18.0, fill=P["grau3"])

# weisse Streifen oben und unten, umlaufend
p.ebene('weisse Streifen oben und unten, umlaufend')
with p.gruppe(transform='translate(60,126)'):

    # reflektierendes Weiß: Streifen oben und unten (3)
    for x, y, b, h in (
            (0, 116, 882, 10), (270, 2, 612, 9), (0, 42, 270, 9),
    ):
        p.rechteck(x, y, b, h, fill=P["reflektierendes_weiss"])

# Kreiswappen, klein auf der Kabinentuer
p.ebene('Kreiswappen, klein auf der Kabinentuer')
with p.gruppe(transform='translate(255,192)'):
    p.pfad('M-24,-24 L24,-24 L24,4 C24,18 12,28 0,32 C-12,28 -24,18 -24,4 Z', fill=P["weiss"], stroke=P["grau_hell2"], stroke_width=2)
    p.pfad('M-24,-24 L0,-24 L0,32 C-12,28 -24,18 -24,4 Z', fill=P["blau2"])
    p.pfad('M0,-24 L24,-24 L24,4 C24,18 12,28 0,32 Z', fill=P["gruen"])
    p.pfad('M-10,-4 C-6,-11 4,-13 6,-5 M0,-5 C-1,3 -1,12 3,19 M-5,-4 L-9,-1 M8,-5 L12,-2', fill='none', stroke=P["weiss"], stroke_width=2, stroke_linecap='round')
with p.gruppe(font_family='Helvetica,Arial,sans-serif', font_size=12, fill=P["grau"]):
    p.linienzug([(950, 136), (1000, 136)], stroke=P["grau2"], stroke_width=1)
    p.text(1006, 140, 'Weiß, reflektierend')
    p.linienzug([(900, 164), (1000, 164)], stroke=P["grau2"], stroke_width=1)
    p.text(1006, 172, 'Ortsname statt Stadtwappen')
    p.linienzug([(540, 214), (1000, 214)], stroke=P["grau2"], stroke_width=1)
    p.text(1006, 218, 'Rollos: anthrazit, einheitlich')
    p.linienzug([(950, 252), (1000, 252)], stroke=P["grau2"], stroke_width=1)
    p.text(1006, 256, 'Weiß, reflektierend')
    p.linienzug([(255, 168), (255, 100), (360, 100)], stroke=P["grau2"], stroke_width=1, fill='none')
    p.text(366, 104, 'Tür der Gruppenkabine, schwarz · Kreiswappen klein')
p.text(60, 386, 'HECK', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', fill=P["grau"], letter_spacing=1.5)
p.rechteck(60, 518, 250, 10, fill=P["sand"])

# RAL 3000 Feuerrot, Grundlackierung
p.rechteck(66, 402, 238, 116, fill=P["feuerrot_grundlackierung"], stroke=P["rot"], stroke_width=2)

# reflektierendes Weiß: Streifen oben und unten (2)
p.rechteck(66, 402, 238, 9, fill=P["reflektierendes_weiss"])
p.rechteck(66, 509, 238, 9, fill=P["reflektierendes_weiss"])

# Kreiswappen zentral im Heckfeld
p.ebene('Kreiswappen zentral im Heckfeld')
with p.gruppe(transform='translate(185,460)'):
    p.pfad('M-30,-30 L30,-30 L30,4 C30,22 16,34 0,40 C-16,34 -30,22 -30,4 Z', fill=P["weiss"], stroke=P["grau_hell3"], stroke_width=2)
    p.pfad('M-30,-30 L0,-30 L0,40 C-16,34 -30,22 -30,4 Z', fill=P["blau2"])
    p.pfad('M0,-30 L30,-30 L30,4 C30,22 16,34 0,40 Z', fill=P["gruen"])
    p.pfad('M-13,-4 C-8,-15 5,-17 8,-6 M0,-6 C-2,4 -2,16 4,26 M-6,-4 L-11,-1 M10,-6 L15,-3', fill='none', stroke=P["weiss"], stroke_width=2.4, stroke_linecap='round')

# Heck-Reflektorstreifen neongelb-rot im Wechsel, seitlich
p.ebene('Heck-Reflektorstreifen neongelb-rot im Wechsel, seitlich')
p.rechteck(66, 411, 18, 98, fill=P["ocker"])

# RAL 3000 Feuerrot, Grundlackierung (2)
p.rechteck(66, 411, 18, 24.5, fill=P["feuerrot_grundlackierung"])
p.rechteck(66, 460, 18, 24.5, fill=P["feuerrot_grundlackierung"])
p.rechteck(286, 411, 18, 98, fill=P["ocker"])
p.rechteck(286, 435.5, 18, 24.5, fill=P["feuerrot_grundlackierung"])
p.rechteck(286, 484.5, 18, 24.5, fill=P["feuerrot_grundlackierung"])
with p.gruppe(transform='translate(400,400)', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["braun_dunkel"]):
    p.text(0, 0, 'FARBEN UND MERKMALE', font_size=13, font_weight='bold', fill=P["grau"], letter_spacing=1.2)

    # RAL 3000 Feuerrot, Grundlackierung
    p.rechteck(0, 16, 30, 20, fill=P["feuerrot_grundlackierung"], stroke=P["rot"])
    p.text(40, 31, 'RAL 3000 Feuerrot, Grundlackierung')

    # reflektierendes Weiß: Streifen oben und unten
    p.rechteck(0, 44, 30, 20, fill=P["reflektierendes_weiss"], stroke=P["grau6"])
    p.text(40, 59, 'reflektierendes Weiß: Streifen oben und unten')

    # Rollos der Geräteräume, anthrazit, einheitlich
    p.rechteck(0, 72, 30, 20, fill=P["rollos_geraeteraeume"], stroke=P["grau_dunkel"])
    p.text(40, 87, 'Rollos der Geräteräume, anthrazit, einheitlich')
    p.rechteck(0, 100, 15, 20, fill=P["ocker"], stroke=P["ocker2"])

    # RAL 3000 Feuerrot, Grundlackierung
    p.rechteck(15, 100, 15, 20, fill=P["feuerrot_grundlackierung"], stroke=P["rot"])
    p.text(40, 115, 'Heckflanken: Neongelb und Rot im Wechsel')

    # Tür der Gruppenkabine, schwarz
    p.rechteck(0, 128, 30, 20, fill=P["tuer_gruppenkabine"])
    p.text(40, 143, 'Tür der Gruppenkabine, schwarz')
    p.text(0, 171, 'Nur der Ortsname wechselt: Frederikskoog · Langby · Sandhörn ·', font_size=12, fill=P["grau4"])
    p.text(0, 187, 'Bakendorp · Holtum · Osterlund', font_size=12, fill=P["grau4"])

p.fertig()
