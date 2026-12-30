#!/usr/bin/env python3
"""Dom St. Petri · Grundriss (Dom).

Maßstab: 6,4 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 40 m = 256 Einheiten), Blatt 1000 x 1180.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_St_Petri_Grundriss.py      schreibt Dom_St_Petri_Grundriss.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 6.4  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "braun_dunkel": "#3a352c",
    "grau_hell": "#f7f4ec",
    "braun": "#5a5346",
    "grau": "#7d8a92",
    "fenster_rose": "#cfe0ee",  # Fenster / Rose
    "sand": "#c9c2b4",
    "grau_dunkel": "#2a2622",
    "braun2": "#8a6a45",
    "braun3": "#b9b0a0",
    "braun4": "#8a8270",
    "begehbarer_gang": "#d8cdb4",  # begehbarer Gang / Empore
    "sand2": "#e6ddc9",
    "gruen": "#7a8a5e",
    "dachflaeche": "#e8e2d2",  # Dachfläche
    "gruen2": "#bfd3a4",
    "braun5": "#6f5a3a",
    "braun_dunkel2": "#4a443c",
    "grau_hell2": "#faf8f2",
    "luftraum": "#ffffff",  # Luftraum
    "braun6": "#a09786",
    "sand3": "#efe9dc",
    "braun7": "#b08d3e",
    "gruen_hell": "#e3e8d6",
    "gruen3": "#cfd9b8",
    "blau": "#2f6b9e",
    "gruen_dunkel": "#3f4a2e",
    "sand4": "#f4f0e6",
}

p = Plan(__file__, '0 0 1000 1180', 1000, 1180, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.zeichen('rect', width=1000, height=1180, fill=P["grau_hell2"])
p.text(40, 46, 'Dom St. Petri · Grundriss', font_size=24, font_weight='bold', fill=P["grau_dunkel"])
p.text(40, 70, 'Nesborg, Domhalbinsel · 118 × 34 m, am Querschiff 58 m · Maßstab 1:160', font_size=13, fill=P["braun"])
p.text(40, 96, 'ERDGESCHOSS', font_size=14, font_weight='bold', fill=P["braun"])
p.flaeche([(120.0, 120.0), (625.6, 120.0), (625.6, 43.2), (708.8, 43.2), (708.8, 120.0), (824.0, 120.0), (825.7, 117.6),
            (827.8, 112.0), (831.3, 107.1), (836.0, 103.2), (841.4, 100.7), (847.3, 99.7), (853.3, 100.3), (859.0, 102.4),
            (863.9, 105.8), (867.7, 110.5), (870.2, 115.9), (871.2, 121.9), (870.7, 127.9), (871.2, 130.8), (873.8, 129.4),
            (878.2, 125.2), (883.4, 122.3), (889.3, 120.8), (895.3, 121.0), (901.0, 122.6), (906.2, 125.7), (910.4, 130.1),
            (913.3, 135.3), (914.7, 141.2), (914.6, 147.2), (913.0, 153.0), (909.8, 158.1), (909.1, 161.0), (912.0, 160.8),
            (917.7, 159.0), (923.7, 158.6), (929.6, 159.8), (935.0, 162.6), (939.5, 166.6), (942.8, 171.6), (944.7, 177.3),
            (945.0, 183.3), (943.8, 189.2), (941.1, 194.6), (937.1, 199.1), (932.0, 202.4), (930.1, 204.6), (932.8, 205.8),
            (938.8, 206.5), (944.3, 208.8), (949.1, 212.5), (952.8, 217.3), (955.1, 222.8), (955.8, 228.8), (955.1, 234.8),
            (952.8, 240.3), (949.1, 245.1), (944.3, 248.8), (938.8, 251.1), (932.8, 251.8), (930.1, 253.0), (932.0, 255.2),
            (937.1, 258.5), (941.1, 263.0), (943.8, 268.4), (945.0, 274.3), (944.7, 280.3), (942.8, 286.0), (939.5, 291.0),
            (935.0, 295.0), (929.6, 297.8), (923.7, 299.0), (917.7, 298.6), (912.0, 296.8), (909.1, 296.6), (909.8, 299.5),
            (913.0, 304.6), (914.6, 310.4), (914.7, 316.4), (913.3, 322.3), (910.4, 327.5), (906.2, 331.9), (901.0, 335.0),
            (895.3, 336.6), (889.3, 336.8), (883.4, 335.3), (878.2, 332.4), (873.8, 328.2), (871.2, 326.8), (870.7, 329.7),
            (871.2, 335.7), (870.2, 341.7), (867.7, 347.1), (863.9, 351.8), (859.0, 355.2), (853.3, 357.3), (847.3, 357.9),
            (841.4, 356.9), (836.0, 354.4), (831.3, 350.5), (827.8, 345.6), (825.7, 340.0), (824.0, 337.6), (708.8, 337.6),
            (708.8, 414.4), (625.6, 414.4), (625.6, 337.6), (120.0, 337.6)], fill=P["sand3"], stroke=P["braun_dunkel"], stroke_width=2.6, stroke_linejoin='round')

# 8 Flächen, gleich gezeichnet
for punkte in (
        [(222.4, 187.2), (625.6, 187.2), (625.6, 270.4), (222.4, 270.4)],
        [(222.4, 142.4), (625.6, 142.4), (625.6, 187.2), (222.4, 187.2)],
        [(222.4, 270.4), (625.6, 270.4), (625.6, 315.2), (222.4, 315.2)],
        [(625.6, 187.2), (708.8, 187.2), (708.8, 270.4), (625.6, 270.4)],
        [(625.6, 54.7), (708.8, 54.7), (708.8, 187.2), (625.6, 187.2)],
        [(625.6, 270.4), (708.8, 270.4), (708.8, 402.9), (625.6, 402.9)],
        [(708.8, 187.2), (824.0, 187.2), (824.0, 270.4), (708.8, 270.4)],
        [(824.0, 131.5), (831.6, 131.8), (839.2, 132.7), (846.7, 134.2), (854.1, 136.3), (861.2, 138.9), (868.2, 142.1),
         (874.8, 145.9), (881.2, 150.1), (887.2, 154.8), (892.8, 160.0), (898.0, 165.6), (902.7, 171.6), (906.9, 178.0),
         (910.7, 184.6), (913.9, 191.6), (916.5, 198.7), (918.6, 206.1), (920.1, 213.6), (921.0, 221.2), (921.3, 228.8),
         (921.0, 236.4), (920.1, 244.0), (918.6, 251.5), (916.5, 258.9), (913.9, 266.0), (910.7, 273.0), (906.9, 279.6),
         (902.7, 286.0), (898.0, 292.0), (892.8, 297.6), (887.2, 302.8), (881.2, 307.5), (874.8, 311.7), (868.2, 315.5),
         (861.2, 318.7), (854.1, 321.3), (846.7, 323.4), (839.2, 324.9), (831.6, 325.8), (824.0, 326.1), (824.0, 270.4),
         (827.3, 270.3), (830.5, 269.9), (833.7, 269.3), (836.9, 268.4), (839.9, 267.2), (842.9, 265.9), (845.7, 264.3),
         (848.5, 262.5), (851.0, 260.4), (853.4, 258.2), (855.6, 255.8), (857.7, 253.3), (859.5, 250.5), (861.1, 247.7),
         (862.4, 244.7), (863.6, 241.7), (864.5, 238.5), (865.1, 235.3), (865.5, 232.1), (865.6, 228.8), (865.5, 225.5),
         (865.1, 222.3), (864.5, 219.1), (863.6, 215.9), (862.4, 212.9), (861.1, 209.9), (859.5, 207.1), (857.7, 204.3),
         (855.6, 201.8), (853.4, 199.4), (851.0, 197.2), (848.5, 195.1), (845.7, 193.3), (842.9, 191.7), (839.9, 190.4),
         (836.9, 189.2), (833.7, 188.3), (830.5, 187.7), (827.3, 187.3), (824.0, 187.2)],
):
    p.flaeche(punkte, fill=P["grau_hell"])
for punkte in (
        [(222.4, 187.2), (625.6, 187.2)],
        [(222.4, 270.4), (625.6, 270.4)],
        [(222.4, 142.4), (625.6, 142.4)],
        [(222.4, 315.2), (625.6, 315.2)],
):
    p.linienzug(punkte, stroke=P["braun_dunkel"], stroke_width=1.6, fill='none')
for punkte in (
        [(280.0, 187.2), (280.0, 270.4)],
        [(337.6, 187.2), (337.6, 270.4)],
        [(395.2, 187.2), (395.2, 270.4)],
        [(452.8, 187.2), (452.8, 270.4)],
        [(510.4, 187.2), (510.4, 270.4)],
        [(568.0, 187.2), (568.0, 270.4)],
):
    p.linienzug(punkte, stroke=P["braun3"], stroke_width=0.9, fill='none')

# 16 Kreise, gleich gezeichnet
for x, y, r in (
        (222.4, 187.2, 7.4), (222.4, 270.4, 7.4), (280.0, 187.2, 7.4), (280.0, 270.4, 7.4), (337.6, 187.2, 7.4),
        (337.6, 270.4, 7.4), (395.2, 187.2, 7.4), (395.2, 270.4, 7.4), (452.8, 187.2, 7.4), (452.8, 270.4, 7.4),
        (510.4, 187.2, 7.4), (510.4, 270.4, 7.4), (568.0, 187.2, 7.4), (568.0, 270.4, 7.4), (625.6, 187.2, 7.4),
        (625.6, 270.4, 7.4),
):
    p.kreis(x, y, r, fill=P["braun"])

# 14 Flächen, gleich gezeichnet
for punkte in (
        [(228.2, 120.0), (274.2, 120.0), (274.2, 139.2), (228.2, 139.2)],
        [(228.2, 318.4), (274.2, 318.4), (274.2, 337.6), (228.2, 337.6)],
        [(285.8, 120.0), (331.8, 120.0), (331.8, 139.2), (285.8, 139.2)],
        [(285.8, 318.4), (331.8, 318.4), (331.8, 337.6), (285.8, 337.6)],
        [(343.4, 120.0), (389.4, 120.0), (389.4, 139.2), (343.4, 139.2)],
        [(343.4, 318.4), (389.4, 318.4), (389.4, 337.6), (343.4, 337.6)],
        [(401.0, 120.0), (447.0, 120.0), (447.0, 139.2), (401.0, 139.2)],
        [(401.0, 318.4), (447.0, 318.4), (447.0, 337.6), (401.0, 337.6)],
        [(458.6, 120.0), (504.6, 120.0), (504.6, 139.2), (458.6, 139.2)],
        [(458.6, 318.4), (504.6, 318.4), (504.6, 337.6), (458.6, 337.6)],
        [(516.2, 120.0), (562.2, 120.0), (562.2, 139.2), (516.2, 139.2)],
        [(516.2, 318.4), (562.2, 318.4), (562.2, 337.6), (516.2, 337.6)],
        [(573.8, 120.0), (619.8, 120.0), (619.8, 139.2), (573.8, 139.2)],
        [(573.8, 318.4), (619.8, 318.4), (619.8, 337.6), (573.8, 337.6)],
):
    p.flaeche(punkte, fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=1.1)

# 15 Kreise, gleich gezeichnet
for x, y, r in (
        (625.6, 187.2, 10.2), (625.6, 270.4, 10.2), (708.8, 187.2, 10.2), (708.8, 270.4, 10.2), (747.2, 187.2, 7.4),
        (747.2, 270.4, 7.4), (785.6, 187.2, 7.4), (785.6, 270.4, 7.4), (834.8, 188.6, 6.4), (850.7, 196.9, 6.4),
        (861.7, 211.2, 6.4), (865.6, 228.8, 6.4), (861.7, 246.4, 6.4), (850.7, 260.7, 6.4), (834.8, 269.0, 6.4),
):
    p.kreis(x, y, r, fill=P["braun"])
p.flaeche([(120.0, 187.2), (222.4, 187.2), (222.4, 270.4), (120.0, 270.4)], fill=P["sand2"], stroke=P["braun_dunkel"], stroke_width=1.8)
p.kreis(171.2, 164.8, 38.4, fill=P["sand2"], stroke=P["braun_dunkel"], stroke_width=1.8)
p.kreis(171.2, 292.8, 38.4, fill=P["sand2"], stroke=P["braun_dunkel"], stroke_width=1.8)
p.flaeche([(785.6, 206.4), (804.8, 206.4), (804.8, 251.2), (785.6, 251.2)], fill=P["braun7"], stroke=P["braun_dunkel"], stroke_width=1.2)
for punkte in (
        [(715.2, 192.3), (811.2, 192.3), (811.2, 203.8), (715.2, 203.8)],
        [(715.2, 253.8), (811.2, 253.8), (811.2, 265.3), (715.2, 265.3)],
):
    p.flaeche(punkte, fill=P["braun2"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.kreis(395.2, 184.6, 12.2, fill=P["braun2"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.kreis(254.4, 228.8, 9.6, fill=P["grau"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.flaeche([(753.6, 248.6), (769.0, 248.6), (769.0, 264.0), (753.6, 264.0)], fill=P["braun2"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.flaeche([(225.6, 196.8), (242.2, 196.8), (242.2, 260.8), (225.6, 260.8)], fill=P["braun5"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.flaeche([(718.4, 207.7), (731.2, 207.7), (731.2, 233.3), (718.4, 233.3)], fill=P["braun5"], stroke=P["braun_dunkel"], stroke_width=1.0)
p.flaeche([(721.6, 200.0), (811.2, 200.0), (811.2, 257.6), (721.6, 257.6)], fill='none', stroke=P["braun4"], stroke_width=1.6, stroke_dasharray='6 4')
p.flaeche([(312.0, 337.6), (568.0, 337.6), (568.0, 529.6), (312.0, 529.6)], fill=P["gruen_hell"], stroke=P["braun_dunkel"], stroke_width=1.6)
p.flaeche([(344.0, 369.6), (536.0, 369.6), (536.0, 497.6), (344.0, 497.6)], fill=P["gruen3"], stroke=P["gruen"], stroke_width=1.2)
p.kreis(440.0, 433.6, 10.2, fill=P["blau"], stroke=P["braun_dunkel"], stroke_width=1.0)
for punkte in (
        [(363.2, 388.8), (433.6, 388.8), (433.6, 420.8), (363.2, 420.8)],
        [(459.2, 388.8), (529.6, 388.8), (529.6, 420.8), (459.2, 420.8)],
        [(363.2, 452.8), (433.6, 452.8), (433.6, 484.8), (363.2, 484.8)],
        [(459.2, 452.8), (529.6, 452.8), (529.6, 484.8), (459.2, 484.8)],
):
    p.flaeche(punkte, fill=P["gruen2"], stroke=P["gruen"], stroke_width=0.8)
p.text(171.2, 228.8, 'Mittelturm', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(171.2, 228.8, 'Mittelturm', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(171.2, 164.8, 'N', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(171.2, 164.8, 'N', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(171.2, 292.8, 'S', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(171.2, 292.8, 'S', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(420.8, 228.8, 'Mittelschiff', font_family='Helvetica,Arial,sans-serif', font_size=11, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(420.8, 228.8, 'Mittelschiff', font_family='Helvetica,Arial,sans-serif', font_size=11, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(420.8, 164.8, 'Seitenschiff Nord', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(420.8, 164.8, 'Seitenschiff Nord', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.text(420.8, 292.8, 'Seitenschiff Süd', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(420.8, 292.8, 'Seitenschiff Süd', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.text(667.2, 228.8, 'Vierung', font_family='Helvetica,Arial,sans-serif', font_size=9, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(667.2, 228.8, 'Vierung', font_family='Helvetica,Arial,sans-serif', font_size=9, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(667.2, 88.0, 'Querschiff Nord', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(667.2, 88.0, 'Querschiff Nord', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.text(667.2, 376.0, 'Querschiff Süd', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(667.2, 376.0, 'Querschiff Süd', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.text(760.0, 228.8, 'Chor', font_family='Helvetica,Arial,sans-serif', font_size=9, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(760.0, 228.8, 'Chor', font_family='Helvetica,Arial,sans-serif', font_size=9, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.text(900.8, 228.8, 'Chorumgang', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='start', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(900.8, 228.8, 'Chorumgang', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='start', fill=P["braun"], font_weight='bold')
p.text(440.0, 433.6, 'Kreuzgang', font_family='Helvetica,Arial,sans-serif', font_size=9, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(440.0, 433.6, 'Kreuzgang', font_family='Helvetica,Arial,sans-serif', font_size=9, text_anchor='middle', fill=P["gruen_dunkel"], font_weight='bold')
p.text(235.2, 280.0, 'Orgel', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(235.2, 280.0, 'Orgel', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.text(254.4, 208.3, 'Taufbecken', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(254.4, 208.3, 'Taufbecken', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.text(795.2, 193.6, 'Hochaltar', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(795.2, 193.6, 'Hochaltar', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.text(766.4, 273.6, 'Krypta darunter', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(766.4, 273.6, 'Krypta darunter', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun4"], font_weight='bold')
p.text(40, 643, 'OBERGESCHOSS · TRIFORIUM UND GÄNGE', font_family='Helvetica,Arial,sans-serif', font_size=14, font_weight='bold', fill=P["braun"])
p.flaeche([(120.0, 720.0), (625.6, 720.0), (625.6, 643.2), (708.8, 643.2), (708.8, 720.0), (824.0, 720.0), (825.7, 717.6),
            (827.8, 712.0), (831.3, 707.1), (836.0, 703.2), (841.4, 700.7), (847.3, 699.7), (853.3, 700.3), (859.0, 702.4),
            (863.9, 705.8), (867.7, 710.5), (870.2, 715.9), (871.2, 721.9), (870.7, 727.9), (871.2, 730.8), (873.8, 729.4),
            (878.2, 725.2), (883.4, 722.3), (889.3, 720.8), (895.3, 721.0), (901.0, 722.6), (906.2, 725.7), (910.4, 730.1),
            (913.3, 735.3), (914.7, 741.2), (914.6, 747.2), (913.0, 753.0), (909.8, 758.1), (909.1, 761.0), (912.0, 760.8),
            (917.7, 759.0), (923.7, 758.6), (929.6, 759.8), (935.0, 762.6), (939.5, 766.6), (942.8, 771.6), (944.7, 777.3),
            (945.0, 783.3), (943.8, 789.2), (941.1, 794.6), (937.1, 799.1), (932.0, 802.4), (930.1, 804.6), (932.8, 805.8),
            (938.8, 806.5), (944.3, 808.8), (949.1, 812.5), (952.8, 817.3), (955.1, 822.8), (955.8, 828.8), (955.1, 834.8),
            (952.8, 840.3), (949.1, 845.1), (944.3, 848.8), (938.8, 851.1), (932.8, 851.8), (930.1, 853.0), (932.0, 855.2),
            (937.1, 858.5), (941.1, 863.0), (943.8, 868.4), (945.0, 874.3), (944.7, 880.3), (942.8, 886.0), (939.5, 891.0),
            (935.0, 895.0), (929.6, 897.8), (923.7, 899.0), (917.7, 898.6), (912.0, 896.8), (909.1, 896.6), (909.8, 899.5),
            (913.0, 904.6), (914.6, 910.4), (914.7, 916.4), (913.3, 922.3), (910.4, 927.5), (906.2, 931.9), (901.0, 935.0),
            (895.3, 936.6), (889.3, 936.8), (883.4, 935.3), (878.2, 932.4), (873.8, 928.2), (871.2, 926.8), (870.7, 929.7),
            (871.2, 935.7), (870.2, 941.7), (867.7, 947.1), (863.9, 951.8), (859.0, 955.2), (853.3, 957.3), (847.3, 957.9),
            (841.4, 956.9), (836.0, 954.4), (831.3, 950.5), (827.8, 945.6), (825.7, 940.0), (824.0, 937.6), (708.8, 937.6),
            (708.8, 1014.4), (625.6, 1014.4), (625.6, 937.6), (120.0, 937.6)], fill=P["sand4"], stroke=P["sand"], stroke_width=1.6, stroke_linejoin='round')

# Luftraum
p.flaeche([(222.4, 787.2), (625.6, 787.2), (625.6, 870.4), (222.4, 870.4)], fill=P["luftraum"], stroke=P["sand"], stroke_width=1.2)
p.text(420.8, 803.2, 'Luftraum Mittelschiff', font_family='Helvetica,Arial,sans-serif', font_size=9, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(420.8, 803.2, 'Luftraum Mittelschiff', font_family='Helvetica,Arial,sans-serif', font_size=9, text_anchor='middle', fill=P["braun4"], font_weight='bold')

# begehbarer Gang / Empore (2)
for punkte in (
        [(222.4, 778.2), (625.6, 778.2), (625.6, 787.2), (222.4, 787.2)],
        [(222.4, 870.4), (625.6, 870.4), (625.6, 879.4), (222.4, 879.4)],
):
    p.flaeche(punkte, fill=P["begehbarer_gang"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.text(420.8, 765.4, 'Triforium Nord', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(420.8, 765.4, 'Triforium Nord', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.text(420.8, 894.7, 'Triforium Süd', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(420.8, 894.7, 'Triforium Süd', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["braun"], font_weight='bold')

# Dachfläche
p.flaeche([(222.4, 742.4), (625.6, 742.4), (625.6, 778.2), (222.4, 778.2)], fill=P["dachflaeche"], stroke=P["sand"], stroke_width=1.0)

# 8 Linien, gleich gezeichnet
for punkte in (
        [(222.4, 742.4), (222.4, 778.2)],
        [(280.0, 742.4), (280.0, 778.2)],
        [(337.6, 742.4), (337.6, 778.2)],
        [(395.2, 742.4), (395.2, 778.2)],
        [(452.8, 742.4), (452.8, 778.2)],
        [(510.4, 742.4), (510.4, 778.2)],
        [(568.0, 742.4), (568.0, 778.2)],
        [(625.6, 742.4), (625.6, 778.2)],
):
    p.linienzug(punkte, stroke=P["sand"], stroke_width=0.8)

# Dachfläche
p.flaeche([(222.4, 879.4), (625.6, 879.4), (625.6, 915.2), (222.4, 915.2)], fill=P["dachflaeche"], stroke=P["sand"], stroke_width=1.0)

# 8 Linien, gleich gezeichnet
for punkte in (
        [(222.4, 879.4), (222.4, 915.2)],
        [(280.0, 879.4), (280.0, 915.2)],
        [(337.6, 879.4), (337.6, 915.2)],
        [(395.2, 879.4), (395.2, 915.2)],
        [(452.8, 879.4), (452.8, 915.2)],
        [(510.4, 879.4), (510.4, 915.2)],
        [(568.0, 879.4), (568.0, 915.2)],
        [(625.6, 879.4), (625.6, 915.2)],
):
    p.linienzug(punkte, stroke=P["sand"], stroke_width=0.8)
p.text(420.8, 757.8, 'Pultdach Seitenschiff', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(420.8, 757.8, 'Pultdach Seitenschiff', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun6"], font_weight='bold')
p.text(420.8, 908.8, 'Pultdach Seitenschiff', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(420.8, 908.8, 'Pultdach Seitenschiff', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun6"], font_weight='bold')

# Fenster / Rose (14)
for punkte in (
        [(234.6, 775.0), (267.8, 775.0), (267.8, 780.2), (234.6, 780.2)],
        [(234.6, 877.4), (267.8, 877.4), (267.8, 882.6), (234.6, 882.6)],
        [(292.2, 775.0), (325.4, 775.0), (325.4, 780.2), (292.2, 780.2)],
        [(292.2, 877.4), (325.4, 877.4), (325.4, 882.6), (292.2, 882.6)],
        [(349.8, 775.0), (383.0, 775.0), (383.0, 780.2), (349.8, 780.2)],
        [(349.8, 877.4), (383.0, 877.4), (383.0, 882.6), (349.8, 882.6)],
        [(407.4, 775.0), (440.6, 775.0), (440.6, 780.2), (407.4, 780.2)],
        [(407.4, 877.4), (440.6, 877.4), (440.6, 882.6), (407.4, 882.6)],
        [(465.0, 775.0), (498.2, 775.0), (498.2, 780.2), (465.0, 780.2)],
        [(465.0, 877.4), (498.2, 877.4), (498.2, 882.6), (465.0, 882.6)],
        [(522.6, 775.0), (555.8, 775.0), (555.8, 780.2), (522.6, 780.2)],
        [(522.6, 877.4), (555.8, 877.4), (555.8, 882.6), (522.6, 882.6)],
        [(580.2, 775.0), (613.4, 775.0), (613.4, 780.2), (580.2, 780.2)],
        [(580.2, 877.4), (613.4, 877.4), (613.4, 882.6), (580.2, 882.6)],
):
    p.flaeche(punkte, fill=P["fenster_rose"], stroke=P["grau"], stroke_width=0.9)

# begehbarer Gang / Empore
p.flaeche([(190.4, 787.2), (222.4, 787.2), (222.4, 870.4), (190.4, 870.4)], fill=P["begehbarer_gang"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.flaeche([(200.0, 796.8), (216.6, 796.8), (216.6, 860.8), (200.0, 860.8)], fill=P["braun5"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(206.4, 883.2, 'Westempore mit Orgel', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(206.4, 883.2, 'Westempore mit Orgel', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.kreis(171.2, 764.8, 38.4, fill=P["sand2"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.kreis(171.2, 764.8, 14.1, fill=P["braun3"], stroke=P["braun_dunkel"], stroke_width=1.0)

# 10 Linien, gleich gezeichnet
for punkte in (
        [(171.2, 764.8), (185.3, 764.8)],
        [(171.2, 764.8), (182.6, 773.1)],
        [(171.2, 764.8), (175.6, 778.2)],
        [(171.2, 764.8), (166.8, 778.2)],
        [(171.2, 764.8), (159.8, 773.1)],
        [(171.2, 764.8), (157.1, 764.8)],
        [(171.2, 764.8), (159.8, 756.5)],
        [(171.2, 764.8), (166.8, 751.4)],
        [(171.2, 764.8), (175.6, 751.4)],
        [(171.2, 764.8), (182.6, 756.5)],
):
    p.linienzug(punkte, stroke=P["braun_dunkel"], stroke_width=0.8)
p.text(171.2, 716.8, 'Wendeltreppe', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(171.2, 716.8, 'Wendeltreppe', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.text(171.2, 940.8, 'Südturm', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(171.2, 940.8, 'Südturm', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.kreis(171.2, 892.8, 38.4, fill=P["sand2"], stroke=P["braun_dunkel"], stroke_width=1.4)

# begehbarer Gang / Empore (2)
for punkte in (
        [(625.6, 654.7), (708.8, 654.7), (708.8, 673.9), (625.6, 673.9)],
        [(625.6, 983.7), (708.8, 983.7), (708.8, 1002.9), (625.6, 1002.9)],
):
    p.flaeche(punkte, fill=P["begehbarer_gang"], stroke=P["braun_dunkel"], stroke_width=1.2)

# Fenster / Rose (2)
for punkte in (
        [(641.6, 647.0), (692.8, 647.0), (692.8, 652.2), (641.6, 652.2)],
        [(641.6, 1005.4), (692.8, 1005.4), (692.8, 1010.6), (641.6, 1010.6)],
):
    p.flaeche(punkte, fill=P["fenster_rose"], stroke=P["grau"], stroke_width=1.0)
p.kreis(667.2, 828.8, 57.6, fill='none', stroke=P["braun2"], stroke_width=2.2)
p.kreis(667.2, 828.8, 46.1, fill='none', stroke=P["braun2"], stroke_width=1.4)
p.text(667.2, 752.0, 'Kuppel: Treppengang', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(667.2, 752.0, 'Kuppel: Treppengang', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun2"], font_weight='bold')
p.text(667.2, 828.8, 'Laterne', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(667.2, 828.8, 'Laterne', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun2"], font_weight='bold')

# Dachfläche (2)
for punkte in (
        [(708.8, 768.0), (824.0, 768.0), (824.0, 787.2), (708.8, 787.2)],
        [(708.8, 870.4), (824.0, 870.4), (824.0, 889.6), (708.8, 889.6)],
):
    p.flaeche(punkte, fill=P["dachflaeche"], stroke=P["sand"], stroke_width=1.0)

# Fenster / Rose (6)
for punkte in (
        [(721.6, 782.1), (747.2, 782.1), (747.2, 787.2), (721.6, 787.2)],
        [(721.6, 870.4), (747.2, 870.4), (747.2, 875.5), (721.6, 875.5)],
        [(760.0, 782.1), (785.6, 782.1), (785.6, 787.2), (760.0, 787.2)],
        [(760.0, 870.4), (785.6, 870.4), (785.6, 875.5), (760.0, 875.5)],
        [(798.4, 782.1), (824.0, 782.1), (824.0, 787.2), (798.4, 787.2)],
        [(798.4, 870.4), (824.0, 870.4), (824.0, 875.5), (798.4, 875.5)],
):
    p.flaeche(punkte, fill=P["fenster_rose"], stroke=P["grau"], stroke_width=0.9)
p.text(766.4, 828.8, 'Chorobergaden', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(766.4, 828.8, 'Chorobergaden', font_family='Helvetica,Arial,sans-serif', font_size=8, text_anchor='middle', fill=P["braun"], font_weight='bold')
p.flaeche([(122.6, 777.6), (130.2, 777.6), (130.2, 880.0), (122.6, 880.0)], fill=P["fenster_rose"], stroke=P["grau"], stroke_width=1.2)
p.text(145.6, 905.6, 'Westrose', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=3, font_weight='bold')
p.text(145.6, 905.6, 'Westrose', font_family='Helvetica,Arial,sans-serif', font_size=7, text_anchor='middle', fill=P["braun"], font_weight='bold')
with p.gruppe(transform='translate(700,730)'):
    p.rechteck(0, 0, 250, 86, rx=5, fill=P["grau_hell"], fill_opacity=0.95, stroke=P["sand"])

    # begehbarer Gang / Empore
    p.rechteck(12, 12, 18, 11, fill=P["begehbarer_gang"], stroke=P["braun4"])
    p.text(38, 21, 'begehbarer Gang / Empore', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["braun_dunkel"])

    # Dachfläche
    p.rechteck(12, 30, 18, 11, fill=P["dachflaeche"], stroke=P["braun4"])
    p.text(38, 39, 'Dachfläche', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["braun_dunkel"])

    # Fenster / Rose
    p.rechteck(12, 48, 18, 11, fill=P["fenster_rose"], stroke=P["braun4"])
    p.text(38, 57, 'Fenster / Rose', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["braun_dunkel"])

    # Luftraum
    p.rechteck(12, 66, 18, 11, fill=P["luftraum"], stroke=P["braun4"])
    p.text(38, 75, 'Luftraum', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["braun_dunkel"])
with p.gruppe(transform='translate(830,140)'):
    p.flaeche([(0, -30), (10, 8), (0, 1), (-10, 8)], fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1.4)
    p.text(0, 28, 'N', font_size=14, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
with p.gruppe(transform='translate(760,1140)'):
    p.rechteck(0, 0, 128.0, 8, fill=P["grau_dunkel"])
    p.rechteck(128.0, 0, 128.0, 8, fill=P["grau_hell2"], stroke=P["grau_dunkel"])
    for x, y, t in (
            (0, 26, '0'), (120.0, 26, '20'), (238.0, 26, '40 m'),
    ):
        p.text(x, y, t, font_size=11, fill=P["braun_dunkel2"])

p.fertig()
