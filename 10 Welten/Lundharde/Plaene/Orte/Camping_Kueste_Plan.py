#!/usr/bin/env python3
"""Campingplatz an der Küste (Orte).

Maßstab: 0,62 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 400 m = 248 Einheiten), Blatt 1720 x 1360.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Camping_Kueste_Plan.py      schreibt Camping_Kueste_Plan.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 0.62  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "gruen": "#8fa87a",
    "grau_hell": "#f4f1ea",
    "gruen2": "#7a8a5e",
    "gruen3": "#5f8442",
    "gruen_dunkel": "#3f5c2c",
    "gruen4": "#bfd3a4",
    "grau_dunkel": "#2a2622",
    "gruen5": "#93ab7c",
    "creme": "#e8e4d6",
    "grau": "#7a7565",
    "braun": "#b5ad96",
    "sand": "#e3ddcc",
    "braun_dunkel": "#3a352c",
    "blau": "#2f6b9e",
    "braun2": "#8a8270",
    "braun_dunkel2": "#5a4c3a",
    "braun3": "#a8a294",
    "braun4": "#a89a78",
    "braun5": "#c6b9a0",
    "braun6": "#5a5346",
    "braun_dunkel3": "#4a443c",
    "gruen_hell": "#dfe7c8",
    "sand2": "#d8d2c0",
    "blau_dunkel": "#1e4f7a",
    "creme2": "#f0dfa8",
    "gruen6": "#a9c48b",
    "gruen7": "#6f8f4e",
    "gruen8": "#cfe0b4",
    "braun7": "#c9a86a",
    "sand3": "#cfcabc",
    "blau_hell": "#cfe0ee",
    "braun8": "#8a7a58",
    "grau2": "#6a625a",
}

p = Plan(__file__, '-260 -260 1720 1360', 1720, 1360, massstab=MASSSTAB)

p.zeichen('rect', width=1200, height=800, fill=P["gruen_hell"])
p.flaeche([(-48.0, -48.0), (1316.0, -48.0), (1316.0, 187.6), (1068.0, 156.6), (758.0, 125.6), (386.0, 150.4), (-48.0, 206.2)], fill=P["blau_dunkel"])

# 8 Linien, gleich gezeichnet
for punkte in (
        [(-48.0, 27.3), (-23.2, 25.7), (1.6, 24.1), (26.4, 22.8), (51.2, 21.9), (76.0, 21.5), (100.8, 21.6), (125.6, 22.2),
         (150.4, 23.3), (175.2, 24.8), (200.0, 26.4), (224.8, 28.0), (249.6, 29.5), (274.4, 30.6), (299.2, 31.2), (324.0, 31.3),
         (348.8, 30.9), (373.6, 30.0), (398.4, 28.7), (423.2, 27.1), (448.0, 25.5), (472.8, 23.9), (497.6, 22.6), (522.4, 21.8),
         (547.2, 21.4), (572.0, 21.6), (596.8, 22.4), (621.6, 23.5), (646.4, 25.0), (671.2, 26.6), (696.0, 28.3), (720.8, 29.7),
         (745.6, 30.7), (770.4, 31.3), (795.2, 31.3), (820.0, 30.8), (844.8, 29.8), (869.6, 28.4), (894.4, 26.9), (919.2, 25.2),
         (944.0, 23.7), (968.8, 22.5), (993.6, 21.7), (1018.4, 21.4), (1043.2, 21.7), (1068.0, 22.5), (1092.8, 23.7),
         (1117.6, 25.3), (1142.4, 26.9), (1167.2, 28.5), (1192.0, 29.8), (1216.8, 30.8), (1241.6, 31.3), (1266.4, 31.3),
         (1291.2, 30.7)],
        [(-48.0, 41.4), (-23.2, 40.5), (1.6, 40.1), (26.4, 40.2), (51.2, 40.8), (76.0, 41.9), (100.8, 43.4), (125.6, 45.0),
         (150.4, 46.6), (175.2, 48.1), (200.0, 49.2), (224.8, 49.8), (249.6, 49.9), (274.4, 49.5), (299.2, 48.6), (324.0, 47.3),
         (348.8, 45.7), (373.6, 44.1), (398.4, 42.5), (423.2, 41.2), (448.0, 40.4), (472.8, 40.0), (497.6, 40.2), (522.4, 41.0),
         (547.2, 42.1), (572.0, 43.6), (596.8, 45.2), (621.6, 46.9), (646.4, 48.3), (671.2, 49.3), (696.0, 49.9), (720.8, 49.9),
         (745.6, 49.4), (770.4, 48.4), (795.2, 47.0), (820.0, 45.5), (844.8, 43.8), (869.6, 42.3), (894.4, 41.1), (919.2, 40.3),
         (944.0, 40.0), (968.8, 40.3), (993.6, 41.1), (1018.4, 42.3), (1043.2, 43.9), (1068.0, 45.5), (1092.8, 47.1),
         (1117.6, 48.4), (1142.4, 49.4), (1167.2, 49.9), (1192.0, 49.9), (1216.8, 49.3), (1241.6, 48.2), (1266.4, 46.8),
         (1291.2, 45.2)],
        [(-48.0, 58.8), (-23.2, 59.4), (1.6, 60.5), (26.4, 62.0), (51.2, 63.6), (76.0, 65.2), (100.8, 66.7), (125.6, 67.8),
         (150.4, 68.4), (175.2, 68.5), (200.0, 68.1), (224.8, 67.2), (249.6, 65.9), (274.4, 64.3), (299.2, 62.7), (324.0, 61.1),
         (348.8, 59.8), (373.6, 59.0), (398.4, 58.6), (423.2, 58.8), (448.0, 59.6), (472.8, 60.7), (497.6, 62.2), (522.4, 63.8),
         (547.2, 65.5), (572.0, 66.9), (596.8, 67.9), (621.6, 68.5), (646.4, 68.5), (671.2, 68.0), (696.0, 67.0), (720.8, 65.6),
         (745.6, 64.1), (770.4, 62.4), (795.2, 60.9), (820.0, 59.7), (844.8, 58.9), (869.6, 58.6), (894.4, 58.9), (919.2, 59.7),
         (944.0, 60.9), (968.8, 62.5), (993.6, 64.1), (1018.4, 65.7), (1043.2, 67.0), (1068.0, 68.0), (1092.8, 68.5),
         (1117.6, 68.5), (1142.4, 67.9), (1167.2, 66.8), (1192.0, 65.4), (1216.8, 63.8), (1241.6, 62.2), (1266.4, 60.7),
         (1291.2, 59.5)],
        [(-48.0, 80.6), (-23.2, 82.2), (1.6, 83.8), (26.4, 85.3), (51.2, 86.4), (76.0, 87.0), (100.8, 87.1), (125.6, 86.7),
         (150.4, 85.8), (175.2, 84.5), (200.0, 82.9), (224.8, 81.3), (249.6, 79.7), (274.4, 78.4), (299.2, 77.6), (324.0, 77.2),
         (348.8, 77.4), (373.6, 78.2), (398.4, 79.3), (423.2, 80.8), (448.0, 82.4), (472.8, 84.1), (497.6, 85.5), (522.4, 86.5),
         (547.2, 87.1), (572.0, 87.1), (596.8, 86.6), (621.6, 85.6), (646.4, 84.2), (671.2, 82.7), (696.0, 81.0), (720.8, 79.5),
         (745.6, 78.3), (770.4, 77.5), (795.2, 77.2), (820.0, 77.5), (844.8, 78.3), (869.6, 79.5), (894.4, 81.1), (919.2, 82.7),
         (944.0, 84.3), (968.8, 85.6), (993.6, 86.6), (1018.4, 87.1), (1043.2, 87.1), (1068.0, 86.5), (1092.8, 85.4),
         (1117.6, 84.0), (1142.4, 82.4), (1167.2, 80.8), (1192.0, 79.3), (1216.8, 78.1), (1241.6, 77.4), (1266.4, 77.2),
         (1291.2, 77.6)],
        [(-48.0, 103.9), (-23.2, 105.0), (1.6, 105.6), (26.4, 105.7), (51.2, 105.3), (76.0, 104.4), (100.8, 103.1), (125.6, 101.5),
         (150.4, 99.9), (175.2, 98.3), (200.0, 97.0), (224.8, 96.2), (249.6, 95.8), (274.4, 96.0), (299.2, 96.8), (324.0, 97.9),
         (348.8, 99.4), (373.6, 101.0), (398.4, 102.7), (423.2, 104.1), (448.0, 105.1), (472.8, 105.7), (497.6, 105.7),
         (522.4, 105.2), (547.2, 104.2), (572.0, 102.8), (596.8, 101.3), (621.6, 99.6), (646.4, 98.1), (671.2, 96.9),
         (696.0, 96.1), (720.8, 95.8), (745.6, 96.1), (770.4, 96.9), (795.2, 98.1), (820.0, 99.7), (844.8, 101.3), (869.6, 102.9),
         (894.4, 104.2), (919.2, 105.2), (944.0, 105.7), (968.8, 105.7), (993.6, 105.1), (1018.4, 104.0), (1043.2, 102.6),
         (1068.0, 101.0), (1092.8, 99.4), (1117.6, 97.9), (1142.4, 96.7), (1167.2, 96.0), (1192.0, 95.8), (1216.8, 96.2),
         (1241.6, 97.1), (1266.4, 98.4), (1291.2, 99.9)],
        [(-48.0, 124.3), (-23.2, 123.9), (1.6, 123.0), (26.4, 121.7), (51.2, 120.1), (76.0, 118.5), (100.8, 116.9), (125.6, 115.6),
         (150.4, 114.8), (175.2, 114.4), (200.0, 114.6), (224.8, 115.4), (249.6, 116.5), (274.4, 118.0), (299.2, 119.6),
         (324.0, 121.3), (348.8, 122.7), (373.6, 123.7), (398.4, 124.3), (423.2, 124.3), (448.0, 123.8), (472.8, 122.8),
         (497.6, 121.4), (522.4, 119.9), (547.2, 118.2), (572.0, 116.7), (596.8, 115.5), (621.6, 114.7), (646.4, 114.4),
         (671.2, 114.7), (696.0, 115.5), (720.8, 116.7), (745.6, 118.3), (770.4, 119.9), (795.2, 121.5), (820.0, 122.8),
         (844.8, 123.8), (869.6, 124.3), (894.4, 124.3), (919.2, 123.7), (944.0, 122.6), (968.8, 121.2), (993.6, 119.6),
         (1018.4, 118.0), (1043.2, 116.5), (1068.0, 115.3), (1092.8, 114.6), (1117.6, 114.4), (1142.4, 114.8), (1167.2, 115.7),
         (1192.0, 117.0), (1216.8, 118.5), (1241.6, 120.1), (1266.4, 121.7), (1291.2, 123.0)],
        [(-48.0, 140.3), (-23.2, 138.7), (1.6, 137.1), (26.4, 135.5), (51.2, 134.2), (76.0, 133.4), (100.8, 133.0), (125.6, 133.2),
         (150.4, 134.0), (175.2, 135.1), (200.0, 136.6), (224.8, 138.2), (249.6, 139.9), (274.4, 141.3), (299.2, 142.3),
         (324.0, 142.9), (348.8, 142.9), (373.6, 142.4), (398.4, 141.4), (423.2, 140.0), (448.0, 138.5), (472.8, 136.8),
         (497.6, 135.3), (522.4, 134.1), (547.2, 133.3), (572.0, 133.0), (596.8, 133.3), (621.6, 134.1), (646.4, 135.3),
         (671.2, 136.9), (696.0, 138.5), (720.8, 140.1), (745.6, 141.4), (770.4, 142.4), (795.2, 142.9), (820.0, 142.9),
         (844.8, 142.3), (869.6, 141.2), (894.4, 139.8), (919.2, 138.2), (944.0, 136.6), (968.8, 135.1), (993.6, 133.9),
         (1018.4, 133.2), (1043.2, 133.0), (1068.0, 133.4), (1092.8, 134.3), (1117.6, 135.6), (1142.4, 137.1), (1167.2, 138.7),
         (1192.0, 140.3), (1216.8, 141.6), (1241.6, 142.5), (1266.4, 142.9), (1291.2, 142.8)],
        [(-48.0, 154.1), (-23.2, 152.8), (1.6, 152.0), (26.4, 151.6), (51.2, 151.8), (76.0, 152.6), (100.8, 153.7), (125.6, 155.2),
         (150.4, 156.8), (175.2, 158.5), (200.0, 159.9), (224.8, 160.9), (249.6, 161.5), (274.4, 161.5), (299.2, 161.0),
         (324.0, 160.0), (348.8, 158.6), (373.6, 157.1), (398.4, 155.4), (423.2, 153.9), (448.0, 152.7), (472.8, 151.9),
         (497.6, 151.6), (522.4, 151.9), (547.2, 152.7), (572.0, 153.9), (596.8, 155.5), (621.6, 157.1), (646.4, 158.7),
         (671.2, 160.0), (696.0, 161.0), (720.8, 161.5), (745.6, 161.5), (770.4, 160.9), (795.2, 159.8), (820.0, 158.4),
         (844.8, 156.8), (869.6, 155.2), (894.4, 153.7), (919.2, 152.5), (944.0, 151.8), (968.8, 151.6), (993.6, 152.0),
         (1018.4, 152.9), (1043.2, 154.2), (1068.0, 155.7), (1092.8, 157.3), (1117.6, 158.9), (1142.4, 160.2), (1167.2, 161.1),
         (1192.0, 161.5), (1216.8, 161.4), (1241.6, 160.7), (1266.4, 159.6), (1291.2, 158.2)],
):
    p.linienzug(punkte, fill='none', stroke=P["blau"], stroke_width=1.2, opacity=0.25)
p.flaeche([(-48.0, 253.3), (352.5, 281.8), (484.0, 240.9), (630.3, 240.9), (782.8, 208.7), (947.1, 200.0), (1012.2, 223.6),
            (1061.2, 290.5), (1316.0, 274.4), (1316.0, 187.6), (1068.0, 156.6), (758.0, 125.6), (386.0, 150.4), (-48.0, 206.2)], fill=P["creme2"])

# 15 Linien, gleich gezeichnet
for punkte in (
        [(-48.0, 138.0), (1316.0, 162.8)],
        [(-48.0, 181.4), (1316.0, 206.2)],
        [(-48.0, 224.8), (1316.0, 249.6)],
        [(-48.0, 268.2), (1316.0, 293.0)],
        [(-48.0, 311.6), (1316.0, 336.4)],
        [(-48.0, 355.0), (1316.0, 379.8)],
        [(-48.0, 398.4), (1316.0, 423.2)],
        [(-48.0, 441.8), (1316.0, 466.6)],
        [(-48.0, 485.2), (1316.0, 510.0)],
        [(-48.0, 528.6), (1316.0, 553.4)],
        [(-48.0, 572.0), (1316.0, 596.8)],
        [(-48.0, 615.4), (1316.0, 640.2)],
        [(-48.0, 658.8), (1316.0, 683.6)],
        [(-48.0, 702.2), (1316.0, 727.0)],
        [(-48.0, 745.6), (1316.0, 770.4)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen5"], stroke_width=1.2, opacity=0.5)
p.flaeche([(1061.1, 290.8), (1011.3, 223.4), (946.9, 200.0), (782.8, 208.8), (630.5, 241.0), (484.1, 241.0), (352.3, 282.0),
            (287.9, 323.0), (214.6, 410.9), (200.0, 574.9), (314.2, 703.8), (475.3, 703.8), (639.3, 662.8), (923.4, 548.5),
            (1052.3, 396.2)], fill=P["gruen6"], stroke=P["gruen2"], stroke_width=2.5)
p.linienzug([(1061.1, 290.8), (1011.3, 223.4), (946.9, 200.0), (782.8, 208.8), (630.5, 241.0), (484.1, 241.0), (352.3, 282.0),
              (287.9, 323.0), (214.6, 410.9), (200.0, 574.9), (314.2, 703.8), (475.3, 703.8), (639.3, 662.8), (923.4, 548.5),
              (1052.3, 396.2)], fill='none', stroke=P["gruen7"], stroke_width=5, stroke_dasharray='14 8')
p.flaeche([(370.5, 293.0), (488.3, 293.0), (488.3, 367.4), (370.5, 367.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(380.4, 296.7), (380.4, 363.7)],
        [(408.9, 296.7), (408.9, 363.7)],
        [(437.5, 296.7), (437.5, 363.7)],
        [(466.0, 296.7), (466.0, 363.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(503.8, 293.0), (621.6, 293.0), (621.6, 367.4), (503.8, 367.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(513.7, 296.7), (513.7, 363.7)],
        [(542.2, 296.7), (542.2, 363.7)],
        [(570.8, 296.7), (570.8, 363.7)],
        [(599.3, 296.7), (599.3, 363.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(637.1, 293.0), (754.9, 293.0), (754.9, 367.4), (637.1, 367.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(647.0, 296.7), (647.0, 363.7)],
        [(675.5, 296.7), (675.5, 363.7)],
        [(704.1, 296.7), (704.1, 363.7)],
        [(732.6, 296.7), (732.6, 363.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(770.4, 293.0), (888.2, 293.0), (888.2, 367.4), (770.4, 367.4)], fill=P["gruen8"], stroke=P["gruen2"], stroke_width=1.4, stroke_dasharray='10 6')

# 14 Flächen, gleich gezeichnet
for punkte in (
        [(820.1, 327.3), (825.7, 318.0), (831.3, 327.3)],
        [(788.3, 355.4), (793.9, 346.1), (799.5, 355.4)],
        [(775.4, 334.7), (781.0, 325.4), (786.5, 334.7)],
        [(862.7, 310.6), (868.3, 301.3), (873.9, 310.6)],
        [(829.0, 341.2), (834.6, 331.9), (840.2, 341.2)],
        [(778.7, 327.6), (784.3, 318.3), (789.9, 327.6)],
        [(843.7, 331.8), (849.2, 322.5), (854.8, 331.8)],
        [(845.8, 315.0), (851.3, 305.7), (856.9, 315.0)],
        [(798.1, 312.3), (803.6, 303.0), (809.2, 312.3)],
        [(824.3, 358.7), (829.9, 349.4), (835.5, 358.7)],
        [(832.6, 350.2), (838.2, 340.9), (843.7, 350.2)],
        [(812.3, 348.6), (817.9, 339.3), (823.5, 348.6)],
        [(784.7, 322.6), (790.3, 313.3), (795.9, 322.6)],
        [(840.8, 347.4), (846.4, 338.1), (851.9, 347.4)],
):
    p.flaeche(punkte, fill=P["creme"], stroke=P["grau"], stroke_width=1)
p.flaeche([(903.7, 293.0), (1021.5, 293.0), (1021.5, 367.4), (903.7, 367.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(913.6, 296.7), (913.6, 363.7)],
        [(942.1, 296.7), (942.1, 363.7)],
        [(970.7, 296.7), (970.7, 363.7)],
        [(999.2, 296.7), (999.2, 363.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(237.2, 386.0), (355.0, 386.0), (355.0, 460.4), (237.2, 460.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(247.1, 389.7), (247.1, 456.7)],
        [(275.6, 389.7), (275.6, 456.7)],
        [(304.2, 389.7), (304.2, 456.7)],
        [(332.7, 389.7), (332.7, 456.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(370.5, 386.0), (488.3, 386.0), (488.3, 460.4), (370.5, 460.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(380.4, 389.7), (380.4, 456.7)],
        [(408.9, 389.7), (408.9, 456.7)],
        [(437.5, 389.7), (437.5, 456.7)],
        [(466.0, 389.7), (466.0, 456.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(503.8, 386.0), (621.6, 386.0), (621.6, 460.4), (503.8, 460.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(513.7, 389.7), (513.7, 456.7)],
        [(542.2, 389.7), (542.2, 456.7)],
        [(570.8, 389.7), (570.8, 456.7)],
        [(599.3, 389.7), (599.3, 456.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(637.1, 386.0), (754.9, 386.0), (754.9, 460.4), (637.1, 460.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(647.0, 389.7), (647.0, 456.7)],
        [(675.5, 389.7), (675.5, 456.7)],
        [(704.1, 389.7), (704.1, 456.7)],
        [(732.6, 389.7), (732.6, 456.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(770.4, 386.0), (888.2, 386.0), (888.2, 460.4), (770.4, 460.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(780.3, 389.7), (780.3, 456.7)],
        [(808.8, 389.7), (808.8, 456.7)],
        [(837.4, 389.7), (837.4, 456.7)],
        [(865.9, 389.7), (865.9, 456.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(903.7, 386.0), (996.7, 386.0), (996.7, 454.2), (903.7, 454.2)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(913.6, 389.7), (913.6, 450.5)],
        [(942.1, 389.7), (942.1, 450.5)],
        [(970.7, 389.7), (970.7, 450.5)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(237.2, 479.0), (355.0, 479.0), (355.0, 553.4), (237.2, 553.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(247.1, 482.7), (247.1, 549.7)],
        [(275.6, 482.7), (275.6, 549.7)],
        [(304.2, 482.7), (304.2, 549.7)],
        [(332.7, 482.7), (332.7, 549.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(370.5, 479.0), (488.3, 479.0), (488.3, 553.4), (370.5, 553.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(380.4, 482.7), (380.4, 549.7)],
        [(408.9, 482.7), (408.9, 549.7)],
        [(437.5, 482.7), (437.5, 549.7)],
        [(466.0, 482.7), (466.0, 549.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(503.8, 479.0), (621.6, 479.0), (621.6, 553.4), (503.8, 553.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(513.7, 482.7), (513.7, 549.7)],
        [(542.2, 482.7), (542.2, 549.7)],
        [(570.8, 482.7), (570.8, 549.7)],
        [(599.3, 482.7), (599.3, 549.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(637.1, 479.0), (754.9, 479.0), (754.9, 553.4), (637.1, 553.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(647.0, 482.7), (647.0, 549.7)],
        [(675.5, 482.7), (675.5, 549.7)],
        [(704.1, 482.7), (704.1, 549.7)],
        [(732.6, 482.7), (732.6, 549.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(770.4, 479.0), (888.2, 479.0), (888.2, 553.4), (770.4, 553.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(780.3, 482.7), (780.3, 549.7)],
        [(808.8, 482.7), (808.8, 549.7)],
        [(837.4, 482.7), (837.4, 549.7)],
        [(865.9, 482.7), (865.9, 549.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(370.5, 572.0), (488.3, 572.0), (488.3, 646.4), (370.5, 646.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(380.4, 575.7), (380.4, 642.7)],
        [(408.9, 575.7), (408.9, 642.7)],
        [(437.5, 575.7), (437.5, 642.7)],
        [(466.0, 575.7), (466.0, 642.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(503.8, 572.0), (621.6, 572.0), (621.6, 646.4), (503.8, 646.4)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(513.7, 575.7), (513.7, 642.7)],
        [(542.2, 575.7), (542.2, 642.7)],
        [(570.8, 575.7), (570.8, 642.7)],
        [(599.3, 575.7), (599.3, 642.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.flaeche([(637.1, 572.0), (711.5, 572.0), (711.5, 627.8), (637.1, 627.8)], fill=P["gruen4"], stroke=P["gruen2"], stroke_width=1.4)
for punkte in (
        [(647.0, 575.7), (647.0, 624.1)],
        [(675.5, 575.7), (675.5, 624.1)],
):
    p.linienzug(punkte, fill='none', stroke=P["gruen"], stroke_width=1)
p.linienzug([(460.4, 634.0), (466.6, 572.0), (448.0, 497.6), (423.2, 423.2), (448.0, 361.2), (547.2, 324.0), (683.6, 311.6),
              (820.0, 336.4), (913.0, 386.0), (956.4, 448.0), (894.4, 510.0), (758.0, 565.8), (621.6, 621.6), (522.4, 652.6),
              (466.6, 634.0)], fill='none', stroke=P["braun4"], stroke_width=15, stroke_linejoin='round')
p.linienzug([(460.4, 634.0), (466.6, 572.0), (448.0, 497.6), (423.2, 423.2), (448.0, 361.2), (547.2, 324.0), (683.6, 311.6),
              (820.0, 336.4), (913.0, 386.0), (956.4, 448.0), (894.4, 510.0), (758.0, 565.8), (621.6, 621.6), (522.4, 652.6),
              (466.6, 634.0)], fill='none', stroke=P["sand2"], stroke_width=11, stroke_linejoin='round')
p.linienzug([(448.0, 497.6), (324.0, 466.6)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(448.0, 497.6), (324.0, 466.6)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(423.2, 423.2), (311.6, 386.0)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(423.2, 423.2), (311.6, 386.0)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(448.0, 361.2), (386.0, 305.4)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(448.0, 361.2), (386.0, 305.4)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(547.2, 324.0), (572.0, 268.2)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(547.2, 324.0), (572.0, 268.2)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(683.6, 311.6), (708.4, 255.8)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(683.6, 311.6), (708.4, 255.8)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(820.0, 336.4), (869.6, 293.0)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(820.0, 336.4), (869.6, 293.0)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(956.4, 448.0), (1024.6, 404.6)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(956.4, 448.0), (1024.6, 404.6)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(894.4, 510.0), (968.8, 491.4)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(894.4, 510.0), (968.8, 491.4)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(758.0, 565.8), (795.2, 627.8)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(758.0, 565.8), (795.2, 627.8)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(621.6, 621.6), (603.0, 683.6)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(621.6, 621.6), (603.0, 683.6)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
p.linienzug([(466.6, 572.0), (348.8, 603.0)], fill='none', stroke=P["braun"], stroke_width=9, stroke_linecap='round')
p.linienzug([(466.6, 572.0), (348.8, 603.0)], fill='none', stroke=P["sand"], stroke_width=6, stroke_linecap='round')
for punkte in (
        [(572.0, 268.2), (584.4, 224.8)],
        [(708.4, 255.8), (727.0, 212.4)],
        [(386.0, 305.4), (373.6, 268.2)],
        [(869.6, 293.0), (919.2, 255.8)],
        [(460.4, 634.0), (410.8, 671.2)],
        [(968.8, 491.4), (1024.6, 466.6)],
):
    p.linienzug(punkte, fill='none', stroke=P["braun2"], stroke_width=3.5, stroke_dasharray='9 6', stroke_linecap='round')
p.flaeche([(435.6, 596.8), (491.4, 596.8), (491.4, 627.8), (435.6, 627.8)], fill=P["braun7"], stroke=P["braun_dunkel2"], stroke_width=2)
for punkte in (
        [(386.0, 448.0), (423.2, 448.0), (423.2, 469.1), (386.0, 469.1)],
        [(696.0, 386.0), (733.2, 386.0), (733.2, 407.1), (696.0, 407.1)],
        [(311.6, 342.6), (348.8, 342.6), (348.8, 363.7), (311.6, 363.7)],
):
    p.flaeche(punkte, fill=P["braun5"], stroke=P["braun_dunkel2"], stroke_width=2)
p.flaeche([(336.4, 572.0), (417.0, 572.0), (417.0, 615.4), (336.4, 615.4)], fill=P["sand3"], stroke=P["braun2"], stroke_width=1.6)
for punkte in (
        [(341.4, 580.7), (412.0, 580.7)],
        [(341.4, 589.4), (412.0, 589.4)],
        [(341.4, 598.0), (412.0, 598.0)],
        [(341.4, 606.7), (412.0, 606.7)],
):
    p.linienzug(punkte, fill='none', stroke=P["braun3"], stroke_width=1.2)
p.flaeche([(572.0, 522.4), (640.2, 522.4), (640.2, 565.8), (572.0, 565.8)], fill=P["gruen_hell"], stroke=P["gruen2"], stroke_width=1.6)

# 21 Kreise, gleich gezeichnet
for x, y, r in (
        (726.0, 561.9, 5.1), (972.9, 226.1, 4.3), (955.3, 265.7, 4.3), (415.7, 468.6, 4.5), (843.8, 287.6, 5.1),
        (390.1, 675.3, 5.3), (451.0, 665.4, 4.4), (266.1, 354.4, 4.6), (215.2, 531.8, 3.9), (231.3, 565.7, 5.2),
        (227.3, 583.6, 4.0), (989.2, 374.7, 4.0), (301.5, 565.0, 5.1), (921.3, 229.7, 5.4), (287.6, 373.0, 4.6),
        (969.5, 372.6, 5.4), (903.8, 273.9, 4.9), (862.2, 262.6, 4.2), (335.5, 610.4, 3.8), (491.5, 254.4, 3.8),
        (759.9, 570.3, 4.0),
):
    p.kreis(x, y, r, fill=P["gruen3"], stroke=P["gruen_dunkel"], stroke_width=0.8)
p.linienzug([(386.0, 820.0), (423.2, 733.2), (454.2, 671.2), (463.5, 634.0)], fill='none', stroke=P["braun4"], stroke_width=14, stroke_linecap='round')
p.linienzug([(386.0, 820.0), (423.2, 733.2), (454.2, 671.2), (463.5, 634.0)], fill='none', stroke=P["sand2"], stroke_width=10, stroke_linecap='round')
p.text(-240, -210, 'Campingplatz an der Küste', font_family='Helvetica,Arial,sans-serif', font_size=28, font_weight='bold', fill=P["grau_dunkel"])
p.text(-240, -182, '1.390 × 810 m · an der Nordküste hinter dem Sandstrand, zwei Kilometer westlich von Norderhavn', font_family='Helvetica,Arial,sans-serif', font_size=14, fill=P["braun6"])
p.text(634.0, 69.8, 'Offene See', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(634.0, 69.8, 'Offene See', font_family='Helvetica,Arial,sans-serif', font_size=16, font_weight='bold', text_anchor='middle', fill=P["blau_hell"])
p.text(634.0, 162.8, 'Sandstrand', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='middle', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(634.0, 162.8, 'Sandstrand', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='middle', fill=P["braun8"])
p.linienzug([(463.5, 612.3), (539.2, 642.4)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(463.5, 612.3), (539.2, 642.4)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(547.2, 646.4, 'Eingangsgebäude mit Laden', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(547.2, 646.4, 'Eingangsgebäude mit Laden', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill=P["grau_dunkel"])
p.text(547.2, 663.4, 'Rezeption, Kiosk, Brötchen', font_family='Helvetica,Arial,sans-serif', font_size=11, font_weight='normal', text_anchor='start', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(547.2, 663.4, 'Rezeption, Kiosk, Brötchen', font_family='Helvetica,Arial,sans-serif', font_size=11, font_weight='normal', text_anchor='start', fill=P["braun6"])
p.linienzug([(376.7, 593.7), (282.4, 630.0)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(376.7, 593.7), (282.4, 630.0)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(274.4, 634.0, 'Parken vor der Schranke', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(274.4, 634.0, 'Parken vor der Schranke', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill=P["grau_dunkel"])
p.linienzug([(404.6, 458.5), (282.4, 456.4)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(404.6, 458.5), (282.4, 456.4)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(274.4, 460.4, 'Sanitärgebäude Mitte', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(274.4, 460.4, 'Sanitärgebäude Mitte', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill=P["grau_dunkel"])
p.linienzug([(714.6, 396.5), (812.0, 351.0)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(714.6, 396.5), (812.0, 351.0)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(820.0, 355.0, 'Sanitärgebäude Ost', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(820.0, 355.0, 'Sanitärgebäude Ost', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill=P["grau_dunkel"])
p.linienzug([(330.2, 353.1), (263.8, 326.2)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(330.2, 353.1), (263.8, 326.2)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(255.8, 330.2, 'Sanitärgebäude West', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(255.8, 330.2, 'Sanitärgebäude West', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill=P["grau_dunkel"])
p.linienzug([(606.1, 544.1), (700.4, 568.0)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(606.1, 544.1), (700.4, 568.0)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(708.4, 572.0, 'Spielplatz', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(708.4, 572.0, 'Spielplatz', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill=P["grau_dunkel"])
p.linienzug([(634.0, 311.6), (750.0, 233.2)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(634.0, 311.6), (750.0, 233.2)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(758.0, 237.2, 'Hauptweg — Rundschleife', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(758.0, 237.2, 'Hauptweg — Rundschleife', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill=P["grau_dunkel"])
p.linienzug([(324.0, 466.6), (245.2, 518.4)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(324.0, 466.6), (245.2, 518.4)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(237.2, 522.4, 'Nebenwege zu den Stellplatzfeldern', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(237.2, 522.4, 'Nebenwege zu den Stellplatzfeldern', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill=P["grau_dunkel"])
p.linienzug([(584.4, 224.8), (456.0, 171.2)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(584.4, 224.8), (456.0, 171.2)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(448.0, 175.2, 'Fußwege zum Strand', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(448.0, 175.2, 'Fußwege zum Strand', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill=P["grau_dunkel"])
p.linienzug([(829.3, 330.2), (973.2, 289.0)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(829.3, 330.2), (973.2, 289.0)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(981.2, 293.0, 'Zeltwiese', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(981.2, 293.0, 'Zeltwiese', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='start', fill=P["grau_dunkel"])
p.text(981.2, 310.0, 'ohne Parzellen, kurzer Weg zum Strand', font_family='Helvetica,Arial,sans-serif', font_size=11, font_weight='normal', text_anchor='start', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(981.2, 310.0, 'ohne Parzellen, kurzer Weg zum Strand', font_family='Helvetica,Arial,sans-serif', font_size=11, font_weight='normal', text_anchor='start', fill=P["braun6"])
p.linienzug([(423.2, 733.2), (332.0, 778.8)], stroke=P["grau_hell"], stroke_width=3.5, fill='none')
p.linienzug([(423.2, 733.2), (332.0, 778.8)], stroke=P["braun_dunkel"], stroke_width=1.4, fill='none')
p.text(324.0, 782.8, 'Zufahrt von der B 1', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill='none', stroke=P["grau_hell"], stroke_width=4)
p.text(324.0, 782.8, 'Zufahrt von der B 1', font_family='Helvetica,Arial,sans-serif', font_size=13, font_weight='bold', text_anchor='end', fill=P["grau_dunkel"])
with p.gruppe(transform='translate(1100,1000)'):
    p.rechteck(-20, -32, 252, 80, rx=6, fill=P["grau_hell"], fill_opacity=0.93, stroke=P["braun4"])
    p.text(0, -14, 'MASSSTAB', font_family='Helvetica,Arial,sans-serif', font_size=12, font_weight='bold', fill=P["grau2"], letter_spacing=1.2)
    p.rechteck(0, 0, 124.0, 9, fill=P["grau_dunkel"])
    p.rechteck(124.0, 0, 124.0, 9, fill=P["grau_hell"], stroke=P["grau_dunkel"])
    for x, y, t in (
            (0, 30, '0'), (112.0, 30, '200'), (224.0, 30, '400 m'),
    ):
        p.text(x, y, t, font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["braun_dunkel3"])
with p.gruppe(transform='translate(1380,-160)'):
    p.flaeche([(0, -34), (11, 10), (0, 2), (-11, 10)], fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=1.5)
    p.text(0, 32, 'N', font_family='Helvetica,Arial,sans-serif', font_size=15, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])

p.fertig()
