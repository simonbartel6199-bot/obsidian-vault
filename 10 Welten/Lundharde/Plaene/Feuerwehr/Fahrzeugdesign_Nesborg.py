#!/usr/bin/env python3
"""Feuerwehr Nesborg — Fahrzeugdesign (Feuerwehr).

Nicht maßstäblich; Blatt 1200 x 580 Einheiten.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Fahrzeugdesign_Nesborg.py      schreibt Fahrzeugdesign_Nesborg.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau_dunkel": "#2b2e33",
    "ocker": "#d8e600",
    "heckflanken_neongelb": "#dfe3e6",  # Heckflanken: Neongelb und Silber im Wechsel
    "reinrot_grundlackierung": "#c8102e",  # RAL 3028 Reinrot, Grundlackierung
    "weisser_reflektierender": "#f2f0e8",  # weißer reflektierender Streifen, ganz unten
    "grau": "#9a9186",
    "grau2": "#6a625a",
    "rollos_geraeteraeume": "#3a3d42",  # Rollos der Geräteräume, anthrazit
    "gold_streifen": "#d4a92a",  # Gold: Streifen oben, Domsilhouette
    "grau_hell": "#e6e9ec",
    "sand": "#c9c2b6",
    "blau_dunkel": "#2b3138",
    "tuer_gruppenkabine": "#1d2024",  # Tür der Gruppenkabine, schwarz
    "blau": "#4f7fe0",
    "grau_dunkel2": "#22252a",
    "grau3": "#8d949b",
    "blau2": "#1b4f9c",
    "rot": "#8f0b1d",
    "grau_hell2": "#f4f1ea",
    "grau_dunkel3": "#2a2622",
    "grau_dunkel4": "#0f1113",
    "grau4": "#7d848b",
    "blau3": "#1b3f8f",
    "braun_dunkel": "#4a443c",
    "braun": "#a8801c",
    "ocker2": "#9aa300",
    "grau5": "#a9b0b6",
}

p = Plan(__file__, '0 0 1200 580', 1200, 580, massstab=None)

p.zeichen('rect', width=1200, height=580, fill=P["grau_hell2"])
p.text(60, 52, 'Feuerwehr Nesborg — Fahrzeugdesign', font_family='Helvetica,Arial,sans-serif', font_size=27, font_weight='bold', fill=P["grau_dunkel3"])
p.text(60, 78, 'RAL 3028 Reinrot · weißer Streifen unten, goldener oben · Domsilhouette in Gold mit weißem Rand · anthrazitfarbene Rollos · schwarze Kabinentür', font_family='Helvetica,Arial,sans-serif', font_size=14, fill=P["grau2"])
p.text(60, 116, 'SEITE', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', fill=P["grau2"], letter_spacing=1.5)
p.rechteck(60.0, 248.0, 880.0, 10.0, fill=P["sand"])

# RAL 3028 Reinrot, Grundlackierung
p.rechteck(330.0, 128.0, 612.0, 122.0, fill=P["reinrot_grundlackierung"])
p.flaeche([(60.0, 250.0), (60.0, 168.0), (96.0, 168.0), (128.0, 132.0), (330.0, 132.0), (330.0, 250.0)], fill=P["reinrot_grundlackierung"])
p.flaeche([(112.0, 166.0), (134.0, 142.0), (214.0, 142.0), (214.0, 166.0)], fill=P["blau_dunkel"])
p.rechteck(226.0, 142.0, 86.0, 30.0, rx=3, fill=P["blau_dunkel"])

# Tür der Gruppenkabine, schwarz
p.rechteck(220.0, 136.0, 92.0, 110.0, fill=P["tuer_gruppenkabine"], stroke=P["grau_dunkel4"], stroke_width=2)
p.rechteck(228.0, 144.0, 76.0, 28.0, rx=3, fill=P["blau_dunkel"])
p.rechteck(288.0, 188.0, 12.0, 4.0, rx=2, fill=P["grau4"])
p.rechteck(140.0, 122.0, 150.0, 12.0, rx=4, fill=P["blau3"])
p.rechteck(150.0, 124.0, 26.0, 8.0, rx=3, fill=P["blau"])
p.rechteck(254.0, 124.0, 26.0, 8.0, rx=3, fill=P["blau"])

# Rollos der Geräteräume, anthrazit
p.rechteck(344.0, 146.0, 188.0, 92.0, fill=P["rollos_geraeteraeume"], stroke=P["grau_dunkel"], stroke_width=2)
for punkte in (
        [(344.0, 157.5), (532.0, 157.5)],
        [(344.0, 169.0), (532.0, 169.0)],
        [(344.0, 180.5), (532.0, 180.5)],
        [(344.0, 192.0), (532.0, 192.0)],
        [(344.0, 203.5), (532.0, 203.5)],
        [(344.0, 215.0), (532.0, 215.0)],
        [(344.0, 226.5), (532.0, 226.5)],
):
    p.linienzug(punkte, stroke=P["grau_dunkel"], stroke_width=1.1, opacity=0.5)
p.rechteck(540.0, 146.0, 188.0, 92.0, fill=P["rollos_geraeteraeume"], stroke=P["grau_dunkel"], stroke_width=2)
for punkte in (
        [(540.0, 157.5), (728.0, 157.5)],
        [(540.0, 169.0), (728.0, 169.0)],
        [(540.0, 180.5), (728.0, 180.5)],
        [(540.0, 192.0), (728.0, 192.0)],
        [(540.0, 203.5), (728.0, 203.5)],
        [(540.0, 215.0), (728.0, 215.0)],
        [(540.0, 226.5), (728.0, 226.5)],
):
    p.linienzug(punkte, stroke=P["grau_dunkel"], stroke_width=1.1, opacity=0.5)
p.rechteck(736.0, 146.0, 188.0, 92.0, fill=P["rollos_geraeteraeume"], stroke=P["grau_dunkel"], stroke_width=2)
for punkte in (
        [(736.0, 157.5), (924.0, 157.5)],
        [(736.0, 169.0), (924.0, 169.0)],
        [(736.0, 180.5), (924.0, 180.5)],
        [(736.0, 192.0), (924.0, 192.0)],
        [(736.0, 203.5), (924.0, 203.5)],
        [(736.0, 215.0), (924.0, 215.0)],
        [(736.0, 226.5), (924.0, 226.5)],
):
    p.linienzug(punkte, stroke=P["grau_dunkel"], stroke_width=1.1, opacity=0.5)
p.kreis(176.0, 254.0, 40.0, fill=P["grau_dunkel2"])
p.kreis(176.0, 254.0, 18.0, fill=P["grau3"])
p.kreis(700.0, 254.0, 40.0, fill=P["grau_dunkel2"])
p.kreis(700.0, 254.0, 18.0, fill=P["grau3"])
with p.gruppe(transform='translate(60,126)'):

    # weißer reflektierender Streifen, ganz unten
    p.rechteck(0, 116, 882, 10, fill=P["weisser_reflektierender"])

    # Gold: Streifen oben, Domsilhouette (2)
    p.rechteck(270, 2, 612, 9, fill=P["gold_streifen"])
    p.rechteck(0, 42, 270, 9, fill=P["gold_streifen"])
with p.gruppe(transform='translate(352,234)'):
    p.flaeche([(0.0, 0.0), (8.6, -52.8), (17.2, -59.2), (25.8, -62.4), (34.4, -59.2), (43.0, -52.8), (43.0, -40.0), (55.9, -40.0),
                (55.9, -70.4), (64.5, -75.2), (71.0, -80.0), (77.4, -75.2), (86.0, -70.4), (86.0, -40.0), (98.9, -40.0),
                (98.9, -52.8), (107.5, -59.2), (116.1, -62.4), (124.7, -59.2), (133.3, -52.8), (133.3, -32.0), (172.0, -32.0),
                (172.0, -20.8), (202.1, -20.8), (202.1, -32.0), (227.9, -32.0), (227.9, -20.8), (258.0, -20.8), (258.0, -32.0),
                (275.2, -32.0), (283.8, -44.8), (296.7, -51.2), (309.6, -52.8), (322.5, -51.2), (335.4, -44.8), (344.0, -32.0),
                (378.4, -32.0), (399.9, -27.2), (417.1, -19.2), (430.0, -8.0), (430.0, 0.0)], fill='none', stroke=P["weisser_reflektierender"], stroke_width=5, stroke_linejoin='round')

    # Gold: Streifen oben, Domsilhouette
    p.flaeche([(0.0, 0.0), (8.6, -52.8), (17.2, -59.2), (25.8, -62.4), (34.4, -59.2), (43.0, -52.8), (43.0, -40.0), (55.9, -40.0),
                (55.9, -70.4), (64.5, -75.2), (71.0, -80.0), (77.4, -75.2), (86.0, -70.4), (86.0, -40.0), (98.9, -40.0),
                (98.9, -52.8), (107.5, -59.2), (116.1, -62.4), (124.7, -59.2), (133.3, -52.8), (133.3, -32.0), (172.0, -32.0),
                (172.0, -20.8), (202.1, -20.8), (202.1, -32.0), (227.9, -32.0), (227.9, -20.8), (258.0, -20.8), (258.0, -32.0),
                (275.2, -32.0), (283.8, -44.8), (296.7, -51.2), (309.6, -52.8), (322.5, -51.2), (335.4, -44.8), (344.0, -32.0),
                (378.4, -32.0), (399.9, -27.2), (417.1, -19.2), (430.0, -8.0), (430.0, 0.0)], fill=P["gold_streifen"])
with p.gruppe(transform='translate(880,192)'):

    # weißer reflektierender Streifen, ganz unten
    p.flaeche([(-30.8, -39.6), (30.8, -39.6), (30.8, 1.6), (30.7, 5.4), (30.3, 9.1), (29.7, 12.6), (28.9, 15.8), (27.8, 18.9),
                (26.5, 21.8), (24.9, 24.5), (23.1, 26.9), (21.1, 29.2), (18.8, 31.3), (16.2, 33.2), (13.5, 34.8), (10.5, 36.3),
                (7.2, 37.6), (3.7, 38.7), (0.0, 39.6), (-3.7, 38.7), (-7.2, 37.6), (-10.5, 36.3), (-13.5, 34.8), (-16.2, 33.2),
                (-18.8, 31.3), (-21.1, 29.2), (-23.1, 26.9), (-24.9, 24.5), (-26.5, 21.8), (-27.8, 18.9), (-28.9, 15.8),
                (-29.7, 12.6), (-30.3, 9.1), (-30.7, 5.4), (-30.8, 1.6)], fill=P["weisser_reflektierender"], stroke=P["grau_hell"], stroke_width=4.5)
    p.flaeche([(-30.8, 7.9), (-29.3, 6.9), (-27.9, 6.0), (-26.4, 5.2), (-24.9, 4.5), (-23.5, 4.0), (-22.0, 3.6), (-20.5, 3.5),
                (-19.1, 3.6), (-17.6, 4.0), (-16.1, 4.5), (-14.7, 5.2), (-13.2, 6.0), (-11.7, 6.9), (-10.3, 7.9), (-8.8, 8.9),
                (-7.3, 9.8), (-5.9, 10.7), (-4.4, 11.4), (-2.9, 11.9), (-1.5, 12.2), (0.0, 12.3), (1.5, 12.2), (2.9, 11.9),
                (4.4, 11.4), (5.9, 10.7), (7.3, 9.8), (8.8, 8.9), (10.3, 7.9), (11.7, 6.9), (13.2, 6.0), (14.7, 5.2), (16.1, 4.5),
                (17.6, 4.0), (19.1, 3.6), (20.5, 3.5), (22.0, 3.6), (23.5, 4.0), (24.9, 4.5), (26.4, 5.2), (27.9, 6.0),
                (29.3, 6.9), (30.8, 7.9), (-30.3, 9.1), (-29.7, 12.6), (-28.9, 15.8), (-27.8, 18.9), (-26.5, 21.8), (-24.9, 24.5),
                (-23.1, 26.9), (-21.1, 29.2), (-18.8, 31.3), (-16.2, 33.2), (-13.5, 34.8), (-10.5, 36.3), (-7.2, 37.6),
                (-3.7, 38.7), (0.0, 39.6), (3.7, 38.7), (7.2, 37.6), (10.5, 36.3), (13.5, 34.8), (16.2, 33.2), (18.8, 31.3),
                (21.1, 29.2), (23.1, 26.9), (24.9, 24.5), (26.5, 21.8), (27.8, 18.9), (28.9, 15.8), (29.7, 12.6), (30.3, 9.1)], fill=P["blau2"])

    # RAL 3028 Reinrot, Grundlackierung
    p.flaeche([(-27.5, 14.3), (-26.4, -3.9), (-25.3, -6.1), (-24.2, -7.2), (-23.1, -6.1), (-22.0, -3.9), (-22.0, 0.6),
                (-20.4, 0.6), (-20.4, -9.9), (-19.2, -11.6), (-18.4, -13.2), (-17.6, -11.6), (-16.5, -9.9), (-16.5, 0.6),
                (-14.9, 0.6), (-14.9, -3.9), (-13.8, -6.1), (-12.7, -7.2), (-11.6, -6.1), (-10.5, -3.9), (-10.5, 3.3), (-5.5, 3.3),
                (-5.5, 7.2), (-1.7, 7.2), (-1.7, 3.3), (1.7, 3.3), (1.7, 7.2), (5.5, 7.2), (5.5, 3.3), (7.7, 3.3), (8.8, -1.1),
                (10.5, -3.3), (12.1, -3.9), (13.8, -3.3), (15.4, -1.1), (16.5, 3.3), (20.9, 3.3), (23.7, 5.0), (25.9, 7.7),
                (27.5, 11.6), (27.5, 14.3)], fill=P["reinrot_grundlackierung"])
    p.flaeche([(-30.8, -39.6), (30.8, -39.6), (30.8, 1.6), (30.7, 5.4), (30.3, 9.1), (29.7, 12.6), (28.9, 15.8), (27.8, 18.9),
                (26.5, 21.8), (24.9, 24.5), (23.1, 26.9), (21.1, 29.2), (18.8, 31.3), (16.2, 33.2), (13.5, 34.8), (10.5, 36.3),
                (7.2, 37.6), (3.7, 38.7), (0.0, 39.6), (-3.7, 38.7), (-7.2, 37.6), (-10.5, 36.3), (-13.5, 34.8), (-16.2, 33.2),
                (-18.8, 31.3), (-21.1, 29.2), (-23.1, 26.9), (-24.9, 24.5), (-26.5, 21.8), (-27.8, 18.9), (-28.9, 15.8),
                (-29.7, 12.6), (-30.3, 9.1), (-30.7, 5.4), (-30.8, 1.6)], fill='none', stroke=P["grau_hell"], stroke_width=3)
with p.gruppe(font_family='Helvetica,Arial,sans-serif', font_size=12, fill=P["grau2"]):
    p.linienzug([(950, 136), (1000, 136)], stroke=P["grau"], stroke_width=1)
    p.text(1006, 140, 'goldener Streifen oben')
    p.linienzug([(950, 248), (1000, 248)], stroke=P["grau"], stroke_width=1)
    p.text(1006, 252, 'weißer Streifen unten')
    p.linienzug([(920, 168), (1000, 168)], stroke=P["grau"], stroke_width=1)
    p.text(1006, 172, 'Stadtwappen farbig, refl. Rahmen')
    p.linienzug([(600, 224), (1000, 224)], stroke=P["grau"], stroke_width=1)
    p.text(1006, 228, 'Domsilhouette, Gold mit weißem Rand')
    p.linienzug([(255, 140), (255, 100), (360, 100)], stroke=P["grau"], stroke_width=1, fill='none')
    p.text(366, 104, 'Tür der Gruppenkabine, schwarz')
    p.linienzug([(312, 450), (360, 450)], stroke=P["grau"], stroke_width=1)
    p.text(366, 454, 'Reflexstreifen neongelb / silber')
p.text(60, 386, 'HECK', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', fill=P["grau2"], letter_spacing=1.5)
p.rechteck(60, 518, 250, 10, fill=P["sand"])

# RAL 3028 Reinrot, Grundlackierung
p.rechteck(66, 402, 238, 116, fill=P["reinrot_grundlackierung"], stroke=P["rot"], stroke_width=2)

# Rollos der Geräteräume, anthrazit
p.rechteck(96, 420, 178, 80, fill=P["rollos_geraeteraeume"], stroke=P["grau_dunkel"], stroke_width=2)
p.rechteck(66, 411.0, 18, 17, fill=P["ocker"])

# Heckflanken: Neongelb und Silber im Wechsel
p.rechteck(66, 428.0, 18, 17, fill=P["heckflanken_neongelb"])
p.rechteck(66, 445.0, 18, 17, fill=P["ocker"])
p.rechteck(66, 462.0, 18, 17, fill=P["heckflanken_neongelb"])
p.rechteck(66, 479.0, 18, 17, fill=P["ocker"])
p.rechteck(66, 496.0, 18, 17, fill=P["heckflanken_neongelb"])
p.rechteck(286, 411.0, 18, 17, fill=P["heckflanken_neongelb"])
p.rechteck(286, 428.0, 18, 17, fill=P["ocker"])
p.rechteck(286, 445.0, 18, 17, fill=P["heckflanken_neongelb"])
p.rechteck(286, 462.0, 18, 17, fill=P["ocker"])
p.rechteck(286, 479.0, 18, 17, fill=P["heckflanken_neongelb"])
p.rechteck(286, 496.0, 18, 17, fill=P["ocker"])

# weißer reflektierender Streifen, ganz unten
p.rechteck(66, 506, 238, 10, fill=P["weisser_reflektierender"])

# Gold: Streifen oben, Domsilhouette
p.rechteck(66, 404, 238, 9, fill=P["gold_streifen"])
with p.gruppe(transform='translate(185,460)'):

    # weißer reflektierender Streifen, ganz unten
    p.flaeche([(-28.0, -36.0), (28.0, -36.0), (28.0, 1.4), (27.9, 4.9), (27.6, 8.3), (27.0, 11.4), (26.2, 14.4), (25.3, 17.2),
                (24.1, 19.8), (22.6, 22.2), (21.0, 24.5), (19.1, 26.5), (17.1, 28.4), (14.8, 30.1), (12.2, 31.7), (9.5, 33.0),
                (6.6, 34.2), (3.4, 35.2), (0.0, 36.0), (-3.4, 35.2), (-6.6, 34.2), (-9.5, 33.0), (-12.2, 31.7), (-14.8, 30.1),
                (-17.1, 28.4), (-19.1, 26.5), (-21.0, 24.5), (-22.6, 22.2), (-24.1, 19.8), (-25.3, 17.2), (-26.2, 14.4),
                (-27.0, 11.4), (-27.6, 8.3), (-27.9, 4.9), (-28.0, 1.4)], fill=P["weisser_reflektierender"], stroke=P["grau_hell"], stroke_width=5)
    p.flaeche([(-28.0, 7.2), (-26.7, 6.3), (-25.3, 5.5), (-24.0, 4.7), (-22.7, 4.1), (-21.3, 3.6), (-20.0, 3.3), (-18.7, 3.2),
                (-17.3, 3.3), (-16.0, 3.6), (-14.7, 4.1), (-13.3, 4.7), (-12.0, 5.5), (-10.7, 6.3), (-9.3, 7.2), (-8.0, 8.1),
                (-6.7, 8.9), (-5.3, 9.7), (-4.0, 10.3), (-2.7, 10.8), (-1.3, 11.1), (0.0, 11.2), (1.3, 11.1), (2.7, 10.8),
                (4.0, 10.3), (5.3, 9.7), (6.7, 8.9), (8.0, 8.1), (9.3, 7.2), (10.7, 6.3), (12.0, 5.5), (13.3, 4.7), (14.7, 4.1),
                (16.0, 3.6), (17.3, 3.3), (18.7, 3.2), (20.0, 3.3), (21.3, 3.6), (22.7, 4.1), (24.0, 4.7), (25.3, 5.5),
                (26.7, 6.3), (28.0, 7.2), (-27.6, 8.3), (-27.0, 11.4), (-26.2, 14.4), (-25.3, 17.2), (-24.1, 19.8), (-22.6, 22.2),
                (-21.0, 24.5), (-19.1, 26.5), (-17.1, 28.4), (-14.8, 30.1), (-12.2, 31.7), (-9.5, 33.0), (-6.6, 34.2),
                (-3.4, 35.2), (0.0, 36.0), (3.4, 35.2), (6.6, 34.2), (9.5, 33.0), (12.2, 31.7), (14.8, 30.1), (17.1, 28.4),
                (19.1, 26.5), (21.0, 24.5), (22.6, 22.2), (24.1, 19.8), (25.3, 17.2), (26.2, 14.4), (27.0, 11.4), (27.6, 8.3)], fill=P["blau2"])

    # RAL 3028 Reinrot, Grundlackierung
    p.flaeche([(-25.0, 13.0), (-24.0, -3.5), (-23.0, -5.5), (-22.0, -6.5), (-21.0, -5.5), (-20.0, -3.5), (-20.0, 0.5),
                (-18.5, 0.5), (-18.5, -9.0), (-17.5, -10.5), (-16.8, -12.0), (-16.0, -10.5), (-15.0, -9.0), (-15.0, 0.5),
                (-13.5, 0.5), (-13.5, -3.5), (-12.5, -5.5), (-11.5, -6.5), (-10.5, -5.5), (-9.5, -3.5), (-9.5, 3.0), (-5.0, 3.0),
                (-5.0, 6.5), (-1.5, 6.5), (-1.5, 3.0), (1.5, 3.0), (1.5, 6.5), (5.0, 6.5), (5.0, 3.0), (7.0, 3.0), (8.0, -1.0),
                (9.5, -3.0), (11.0, -3.5), (12.5, -3.0), (14.0, -1.0), (15.0, 3.0), (19.0, 3.0), (21.5, 4.5), (23.5, 7.0),
                (25.0, 10.5), (25.0, 13.0)], fill=P["reinrot_grundlackierung"])
    p.flaeche([(-28.0, -36.0), (28.0, -36.0), (28.0, 1.4), (27.9, 4.9), (27.6, 8.3), (27.0, 11.4), (26.2, 14.4), (25.3, 17.2),
                (24.1, 19.8), (22.6, 22.2), (21.0, 24.5), (19.1, 26.5), (17.1, 28.4), (14.8, 30.1), (12.2, 31.7), (9.5, 33.0),
                (6.6, 34.2), (3.4, 35.2), (0.0, 36.0), (-3.4, 35.2), (-6.6, 34.2), (-9.5, 33.0), (-12.2, 31.7), (-14.8, 30.1),
                (-17.1, 28.4), (-19.1, 26.5), (-21.0, 24.5), (-22.6, 22.2), (-24.1, 19.8), (-25.3, 17.2), (-26.2, 14.4),
                (-27.0, 11.4), (-27.6, 8.3), (-27.9, 4.9), (-28.0, 1.4)], fill='none', stroke=P["grau_hell"], stroke_width=3.4)
with p.gruppe(transform='translate(400,400)', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["braun_dunkel"]):
    p.text(0, 0, 'FARBEN UND MERKMALE', font_size=13, font_weight='bold', fill=P["grau2"], letter_spacing=1.2)

    # RAL 3028 Reinrot, Grundlackierung
    p.rechteck(0, 16, 30, 20, fill=P["reinrot_grundlackierung"], stroke=P["rot"])
    p.text(40, 31, 'RAL 3028 Reinrot, Grundlackierung')

    # weißer reflektierender Streifen, ganz unten
    p.rechteck(0, 44, 30, 20, fill=P["weisser_reflektierender"], stroke=P["sand"])
    p.text(40, 59, 'weißer reflektierender Streifen, ganz unten')

    # Gold: Streifen oben, Domsilhouette
    p.rechteck(0, 72, 30, 20, fill=P["gold_streifen"], stroke=P["braun"])
    p.text(40, 87, 'Gold: Streifen oben, Domsilhouette')

    # Rollos der Geräteräume, anthrazit
    p.rechteck(0, 100, 30, 20, fill=P["rollos_geraeteraeume"])
    p.text(40, 115, 'Rollos der Geräteräume, anthrazit')

    # Tür der Gruppenkabine, schwarz
    p.rechteck(0, 128, 30, 20, fill=P["tuer_gruppenkabine"])
    p.text(40, 143, 'Tür der Gruppenkabine, schwarz')
    p.rechteck(0, 156, 15, 20, fill=P["ocker"], stroke=P["ocker2"])

    # Heckflanken: Neongelb und Silber im Wechsel
    p.rechteck(15, 156, 15, 20, fill=P["heckflanken_neongelb"], stroke=P["grau5"])
    p.text(40, 171, 'Heckflanken: Neongelb und Silber im Wechsel')

p.fertig()
