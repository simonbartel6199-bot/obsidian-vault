#!/usr/bin/env python3
"""Feuerwehr Reetum — Fahrzeugdesign (Feuerwehr).

Nicht maßstäblich; Blatt 1200 x 580 Einheiten.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Fahrzeugdesign_Reetum.py      schreibt Fahrzeugdesign_Reetum.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "leuchtrot_tagesleuchtfarbe": "#e8112d",  # RAL 3024 Leuchtrot, Tagesleuchtfarbe
    "reflektierendes_neongelb": "#d8e600",  # reflektierendes Neongelb: Streifen oben und unten
    "rot": "#b60d24",
    "reflektierendes_silber": "#e6e9ec",  # reflektierendes Silber: Wappen, St. Florian
    "grau_hell": "#cfd3d6",
    "grau": "#6a625a",
    "grau2": "#9a9186",
    "blau_dunkel": "#2b3138",
    "sand": "#c9c2b6",
    "tuer_gruppenkabine": "#1d2024",  # Tür der Gruppenkabine, schwarz
    "blau": "#4f7fe0",
    "grau_dunkel": "#22252a",
    "grau3": "#8d949b",
    "rot2": "#8f0b1d",
    "ocker": "#9aa300",
    "grau_hell2": "#f4f1ea",
    "grau_dunkel2": "#2a2622",
    "grau_dunkel3": "#0f1113",
    "grau4": "#7d848b",
    "blau2": "#1b3f8f",
    "blau3": "#b9c3ca",
    "braun_dunkel": "#4a443c",
    "grau5": "#a9b0b6",
}

p = Plan(__file__, '0 0 1200 580', 1200, 580, massstab=None)

p.zeichen('rect', width=1200, height=580, fill=P["grau_hell2"])
p.text(60, 52, 'Feuerwehr Reetum — Fahrzeugdesign', font_family='Helvetica,Arial,sans-serif', font_size=27, font_weight='bold', fill=P["grau_dunkel2"])
p.text(60, 78, 'RAL 3024 Leuchtrot · Rollo-Paneele neongelb und rot im Wechsel · Streifen oben und unten reflektierend neongelb · schwarze Kabinentür', font_family='Helvetica,Arial,sans-serif', font_size=14, fill=P["grau"])
p.text(60, 116, 'SEITE', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', fill=P["grau"], letter_spacing=1.5)
p.rechteck(60.0, 248.0, 880.0, 10.0, fill=P["sand"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(330.0, 128.0, 612.0, 122.0, fill=P["leuchtrot_tagesleuchtfarbe"])
p.flaeche([(60.0, 250.0), (60.0, 168.0), (96.0, 168.0), (128.0, 132.0), (330.0, 132.0), (330.0, 250.0)], fill=P["leuchtrot_tagesleuchtfarbe"])
p.flaeche([(112.0, 166.0), (134.0, 142.0), (214.0, 142.0), (214.0, 166.0)], fill=P["blau_dunkel"])
p.rechteck(226.0, 142.0, 86.0, 30.0, rx=3, fill=P["blau_dunkel"])

# Tür der Gruppenkabine, schwarz
p.rechteck(220.0, 136.0, 92.0, 110.0, fill=P["tuer_gruppenkabine"], stroke=P["grau_dunkel3"], stroke_width=2)
p.rechteck(228.0, 144.0, 76.0, 28.0, rx=3, fill=P["blau_dunkel"])
p.rechteck(288.0, 188.0, 12.0, 4.0, rx=2, fill=P["grau4"])
p.rechteck(140.0, 122.0, 150.0, 12.0, rx=4, fill=P["blau2"])
p.rechteck(150.0, 124.0, 26.0, 8.0, rx=3, fill=P["blau"])
p.rechteck(254.0, 124.0, 26.0, 8.0, rx=3, fill=P["blau"])

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(344.0, 146.0, 188.0, 11.5, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(344.0, 157.5, 188.0, 11.5, fill=P["leuchtrot_tagesleuchtfarbe"])

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(344.0, 169.0, 188.0, 11.5, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(344.0, 180.5, 188.0, 11.5, fill=P["leuchtrot_tagesleuchtfarbe"])

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(344.0, 192.0, 188.0, 11.5, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(344.0, 203.5, 188.0, 11.5, fill=P["leuchtrot_tagesleuchtfarbe"])

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(344.0, 215.0, 188.0, 11.5, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(344.0, 226.5, 188.0, 11.5, fill=P["leuchtrot_tagesleuchtfarbe"])
p.rechteck(344.0, 146.0, 188.0, 92.0, fill='none', stroke=P["rot"], stroke_width=2)

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(540.0, 146.0, 188.0, 11.5, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(540.0, 157.5, 188.0, 11.5, fill=P["leuchtrot_tagesleuchtfarbe"])

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(540.0, 169.0, 188.0, 11.5, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(540.0, 180.5, 188.0, 11.5, fill=P["leuchtrot_tagesleuchtfarbe"])

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(540.0, 192.0, 188.0, 11.5, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(540.0, 203.5, 188.0, 11.5, fill=P["leuchtrot_tagesleuchtfarbe"])

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(540.0, 215.0, 188.0, 11.5, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(540.0, 226.5, 188.0, 11.5, fill=P["leuchtrot_tagesleuchtfarbe"])
p.rechteck(540.0, 146.0, 188.0, 92.0, fill='none', stroke=P["rot"], stroke_width=2)
p.rechteck(736.0, 146.0, 188.0, 92.0, fill=P["leuchtrot_tagesleuchtfarbe"], stroke=P["rot"], stroke_width=2)
for punkte in (
        [(736.0, 157.5), (924.0, 157.5)],
        [(736.0, 169.0), (924.0, 169.0)],
        [(736.0, 180.5), (924.0, 180.5)],
        [(736.0, 192.0), (924.0, 192.0)],
        [(736.0, 203.5), (924.0, 203.5)],
        [(736.0, 215.0), (924.0, 215.0)],
        [(736.0, 226.5), (924.0, 226.5)],
):
    p.linienzug(punkte, stroke=P["rot"], stroke_width=1.1, opacity=0.5)
p.kreis(176.0, 254.0, 40.0, fill=P["grau_dunkel"])
p.kreis(176.0, 254.0, 18.0, fill=P["grau3"])
p.kreis(700.0, 254.0, 40.0, fill=P["grau_dunkel"])
p.kreis(700.0, 254.0, 18.0, fill=P["grau3"])
with p.gruppe(transform='translate(60,126)'):

    # reflektierendes Neongelb: Streifen oben und unten (3)
    for x, y, b, h in (
            (0, 116, 882, 10), (270, 2, 612, 9), (0, 42, 270, 9),
    ):
        p.rechteck(x, y, b, h, fill=P["reflektierendes_neongelb"])
p.flaeche([(804.8, 144.4), (869.9, 155.9), (862.2, 199.4), (861.4, 203.5), (860.3, 207.3), (859.1, 210.8), (857.6, 214.1),
            (855.8, 217.2), (853.9, 219.9), (851.8, 222.5), (849.4, 224.8), (846.8, 226.8), (844.0, 228.5), (841.0, 230.1),
            (837.7, 231.3), (834.3, 232.3), (830.6, 233.1), (826.7, 233.6), (822.6, 233.8), (818.8, 232.2), (815.4, 230.4),
            (812.2, 228.4), (809.3, 226.3), (806.7, 224.0), (804.3, 221.6), (802.3, 218.9), (800.6, 216.1), (799.1, 213.2),
            (798.0, 210.1), (797.1, 206.8), (796.5, 203.4), (796.3, 199.7), (796.3, 196.0), (796.6, 192.0), (797.2, 187.9)], fill='none', stroke=P["grau_hell"], stroke_width=3.4)
p.flaeche([(796.0, 194.6), (797.7, 193.9), (799.4, 193.2), (801.1, 192.6), (802.8, 192.1), (804.5, 191.8), (806.1, 191.7),
            (807.7, 191.9), (809.2, 192.3), (810.7, 192.9), (812.1, 193.7), (813.5, 194.7), (814.9, 195.9), (816.3, 197.1),
            (817.7, 198.5), (819.0, 199.8), (820.4, 201.0), (821.8, 202.2), (823.2, 203.2), (824.7, 204.0), (826.2, 204.6),
            (827.7, 205.0), (829.3, 205.2), (830.9, 205.1), (832.5, 204.8), (834.2, 204.4), (835.9, 203.7), (837.6, 203.0),
            (839.4, 202.3), (841.1, 201.5), (842.8, 200.8), (844.5, 200.2), (846.2, 199.7), (847.9, 199.5), (849.5, 199.4),
            (851.0, 199.5), (852.6, 199.9), (854.1, 200.6), (855.5, 201.4), (856.9, 202.4), (858.3, 203.5), (859.7, 204.8),
            (861.1, 206.1), (796.3, 196.0), (796.3, 199.7), (796.5, 203.4), (797.1, 206.8), (798.0, 210.1), (799.1, 213.2),
            (800.6, 216.1), (802.3, 218.9), (804.3, 221.6), (806.7, 224.0), (809.3, 226.3), (812.2, 228.4), (815.4, 230.4),
            (818.8, 232.2), (822.6, 233.8), (826.7, 233.6), (830.6, 233.1), (834.3, 232.3), (837.7, 231.3), (841.0, 230.1),
            (844.0, 228.5), (846.8, 226.8), (849.4, 224.8), (851.8, 222.5), (853.9, 219.9), (855.8, 217.2), (857.6, 214.1),
            (859.1, 210.8), (860.3, 207.3)], fill=P["blau3"], opacity=0.9)

# reflektierendes Silber: Wappen, St. Florian
p.flaeche([(832.0, 160.0), (851.1, 201.7), (825.5, 197.2)], fill=P["reflektierendes_silber"])
p.linienzug([(830.1, 157.3), (823.2, 196.8)], stroke=P["reflektierendes_silber"], stroke_width=3.8, fill='none')
p.linienzug([(801.1, 192.9), (804.0, 176.6)], stroke=P["grau_hell"], stroke_width=2.8, fill='none')
p.flaeche([(802.5, 164.4), (809.5, 165.6), (807.4, 177.2), (800.5, 176.0)], fill=P["grau_hell"])
p.linienzug([(809.2, 194.3), (813.1, 172.2)], stroke=P["grau_hell"], stroke_width=2.8, fill='none')
p.flaeche([(811.9, 158.9), (818.9, 160.1), (816.6, 172.9), (809.6, 171.6)], fill=P["grau_hell"])
p.linienzug([(817.4, 195.8), (819.6, 183.0)], stroke=P["grau_hell"], stroke_width=2.8, fill='none')
p.flaeche([(818.0, 171.9), (824.9, 173.1), (823.1, 183.6), (816.1, 182.4)], fill=P["grau_hell"])
with p.gruppe(font_family='Helvetica,Arial,sans-serif', font_size=12, fill=P["grau"]):
    p.linienzug([(950, 136), (1000, 136)], stroke=P["grau2"], stroke_width=1)
    p.text(1006, 140, 'Neongelb, reflektierend')
    p.linienzug([(900, 164), (1000, 164)], stroke=P["grau2"], stroke_width=1)
    p.text(1006, 172, 'Stadtwappen groß und gekippt, refl. Silber')
    p.linienzug([(540, 214), (1000, 214)], stroke=P["grau2"], stroke_width=1)
    p.text(1006, 218, 'Rollos: Paneele neongelb und rot')
    p.linienzug([(950, 252), (1000, 252)], stroke=P["grau2"], stroke_width=1)
    p.text(1006, 256, 'Neongelb, reflektierend')
    p.linienzug([(255, 140), (255, 100), (360, 100)], stroke=P["grau2"], stroke_width=1, fill='none')
    p.text(366, 104, 'Tür der Gruppenkabine, schwarz')
p.text(60, 386, 'HECK', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', fill=P["grau"], letter_spacing=1.5)
p.rechteck(60, 518, 250, 10, fill=P["sand"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe
p.rechteck(66, 402, 238, 116, fill=P["leuchtrot_tagesleuchtfarbe"], stroke=P["rot"], stroke_width=2)

# reflektierendes Neongelb: Streifen oben und unten (2)
p.rechteck(66, 402, 238, 9, fill=P["reflektierendes_neongelb"])
p.rechteck(66, 509, 238, 9, fill=P["reflektierendes_neongelb"])
with p.gruppe(transform='translate(185,458)'):
    p.kreis(0, -28, 9, fill='none', stroke=P["reflektierendes_silber"], stroke_width=2.6)
    p.flaeche([(-13, -16), (13, -16), (10, 24), (-10, 24)], fill='none', stroke=P["reflektierendes_silber"], stroke_width=2.6)
    for punkte in (
            [(-13, -16), (-25, 4)],
            [(13, -16), (25, 4)],
    ):
        p.linienzug(punkte, stroke=P["reflektierendes_silber"], stroke_width=2.6, fill='none')
    p.flaeche([(21, 4), (33, 4), (30, 18), (24, 18)], fill='none', stroke=P["reflektierendes_silber"], stroke_width=2.2)
    p.linienzug([(24, 18), (18, 25), (9, 28)], stroke=P["grau_hell"], stroke_width=2.2, fill='none')
    p.linienzug([(-25, 4), (-25, -38), (-6, -33), (-25, -28)], fill='none', stroke=P["reflektierendes_silber"], stroke_width=2.2)

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(66, 411, 18, 98, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe (2)
p.rechteck(66, 411, 18, 24.5, fill=P["leuchtrot_tagesleuchtfarbe"])
p.rechteck(66, 460, 18, 24.5, fill=P["leuchtrot_tagesleuchtfarbe"])

# reflektierendes Neongelb: Streifen oben und unten
p.rechteck(286, 411, 18, 98, fill=P["reflektierendes_neongelb"])

# RAL 3024 Leuchtrot, Tagesleuchtfarbe (2)
p.rechteck(286, 435.5, 18, 24.5, fill=P["leuchtrot_tagesleuchtfarbe"])
p.rechteck(286, 484.5, 18, 24.5, fill=P["leuchtrot_tagesleuchtfarbe"])
with p.gruppe(transform='translate(400,400)', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["braun_dunkel"]):
    p.text(0, 0, 'FARBEN UND MERKMALE', font_size=13, font_weight='bold', fill=P["grau"], letter_spacing=1.2)

    # RAL 3024 Leuchtrot, Tagesleuchtfarbe
    p.rechteck(0, 16, 30, 20, fill=P["leuchtrot_tagesleuchtfarbe"], stroke=P["rot2"])
    p.text(40, 31, 'RAL 3024 Leuchtrot, Tagesleuchtfarbe')

    # reflektierendes Neongelb: Streifen oben und unten
    p.rechteck(0, 44, 30, 20, fill=P["reflektierendes_neongelb"], stroke=P["ocker"])
    p.text(40, 59, 'reflektierendes Neongelb: Streifen oben und unten')
    p.rechteck(0, 72, 15, 20, fill=P["reflektierendes_neongelb"], stroke=P["ocker"])

    # RAL 3024 Leuchtrot, Tagesleuchtfarbe
    p.rechteck(15, 72, 15, 20, fill=P["leuchtrot_tagesleuchtfarbe"], stroke=P["rot2"])
    p.text(40, 87, 'Rollo-Paneele neongelb / Fahrzeugfarbe im Wechsel')

    # reflektierendes Silber: Wappen, St. Florian
    p.rechteck(0, 100, 30, 20, fill=P["reflektierendes_silber"], stroke=P["grau5"])
    p.text(40, 115, 'reflektierendes Silber: Wappen, St. Florian')

    # Tür der Gruppenkabine, schwarz
    p.rechteck(0, 128, 30, 20, fill=P["tuer_gruppenkabine"])
    p.text(40, 143, 'Tür der Gruppenkabine, schwarz')

p.fertig()
