#!/usr/bin/env python3
"""6 · CHORUMGANG MIT KAPELLENKRANZ (Dom).

Maßstab: 15 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 150 Einheiten), Blatt 600 x 680.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Dom_Detail_6_Chorumgang.py      schreibt Dom_Detail_6_Chorumgang.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 15  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "braun_dunkel": "#3a352c",
    "grau": "#6a625a",
    "grau_dunkel": "#2a2622",
    "braun": "#c9a84c",
    "sand": "#efe9dc",
    "braun2": "#b9b0a0",
    "zwei_abgetretene": "#ddd6c6",  # zwei abgetretene Grabplatten
    "treppe_krypta": "#c9c2a8",  # Treppe zur Krypta
    "weiss": "#fdfcf8",
    "sand2": "#f2eee4",
    "grau_hell": "#f7f4ec",
    "braun3": "#8a6a2a",
}

p = Plan(__file__, '0 0 600.0 680.0', 600.0, 680.0, massstab=MASSSTAB, font_family='Helvetica,Arial,sans-serif')

p.rechteck(0, 0, 600.0, 680.0, fill=P["weiss"])
p.text(300, 30, '6 · CHORUMGANG MIT KAPELLENKRANZ', font_size=16, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
p.text(300, 50, 'Dom St. Petri · 8 m tief · sieben Kapellennischen um das runde Ostende', font_size=9.5, text_anchor='middle', fill=P["grau"])
p.rechteck(120.0, 265.0, 180.0, 210.0, fill=P["sand2"], stroke=P["braun2"], stroke_width=1.2)
p.text(210.0, 370.0, 'Chor', font_size=10, text_anchor='middle', fill=P["braun2"], font_weight='normal')
p.zeichen('polygon', points='300.0,265.0 308.2,265.3 316.4,266.3 324.5,267.9 332.4,270.1 340.2,273.0 347.7,276.4 354.9,280.5 361.7,285.1 368.2,290.2 374.2,295.8 379.8,301.8 384.9,308.3 389.5,315.1 393.6,322.3 397.0,329.8 399.9,337.6 402.1,345.5 403.7,353.6 404.7,361.8 405.0,370.0 404.7,378.2 403.7,386.4 402.1,394.5 399.9,402.4 397.0,410.2 393.6,417.7 389.5,424.9 384.9,431.7 379.8,438.2 374.2,444.2 368.2,449.8 361.7,454.9 354.9,459.5 347.7,463.6 340.2,467.0 332.4,469.9 324.5,472.1 316.4,473.7 308.2,474.7 300.0,475.0 300.0,535.0 312.9,534.5 325.8,533.0 338.5,530.4 351.0,526.9 363.1,522.4 374.9,517.0 386.2,510.7 397.0,503.5 407.2,495.5 416.7,486.7 425.5,477.2 433.5,467.0 440.7,456.2 447.0,444.9 452.4,433.1 456.9,421.0 460.4,408.5 463.0,395.8 464.5,382.9 465.0,370.0 464.5,357.1 463.0,344.2 460.4,331.5 456.9,319.0 452.4,306.9 447.0,295.1 440.7,283.8 433.5,273.0 425.5,262.8 416.7,253.3 407.2,244.5 397.0,236.5 386.2,229.3 374.9,223.0 363.1,217.6 351.0,213.1 338.5,209.6 325.8,207.0 312.9,205.5 300.0,205.0', fill=P["grau_hell"], stroke=P["braun_dunkel"], stroke_width=1.8)
p.text(371.5, 484.5, 'CHORUMGANG', font_size=9, text_anchor='middle', fill=P["grau_dunkel"], font_weight='bold')
p.zeichen('polyline', points='300.0,258.0 308.8,258.3 317.5,259.4 326.1,261.1 334.6,263.5 342.9,266.5 350.8,270.2 358.5,274.5 365.8,279.4 372.7,284.8 379.2,290.8 385.2,297.3 390.6,304.2 395.5,311.5 399.8,319.2 403.5,327.1 406.5,335.4 408.9,343.9 410.6,352.5 411.7,361.2 412.0,370.0 411.7,378.8 410.6,387.5 408.9,396.1 406.5,404.6 403.5,412.9 399.8,420.8 395.5,428.5 390.6,435.8 385.2,442.7 379.2,449.2 372.7,455.2 365.8,460.6 358.5,465.5 350.8,469.8 342.9,473.5 334.6,476.5 326.1,478.9 317.5,480.6 308.8,481.7 300.0,482.0', fill='none', stroke=P["braun"], stroke_width=2.6)
p.text(291.0, 247.0, 'umlaufendes Kerzenbord', font_size=7.5, text_anchor='end', fill=P["braun3"], font_weight='normal')
p.kreis(337.0, 195.9, 14.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.rechteck(330.0, 191.9, 14.0, 6.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.text(344.3, 164.7, 'Nische 1', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(409.6, 229.7, 14.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.rechteck(402.6, 225.7, 14.0, 6.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.text(431.1, 205.2, 'Nische 2', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(460.0, 292.0, 14.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.rechteck(453.0, 288.0, 14.0, 6.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.text(491.4, 279.6, 'Nische 3', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(478.0, 370.0, 14.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.rechteck(471.0, 366.0, 14.0, 6.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.text(513.0, 373.0, 'Nische 4', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(460.0, 448.0, 14.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.rechteck(453.0, 444.0, 14.0, 6.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.text(491.4, 466.4, 'Nische 5', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(409.6, 510.3, 14.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.rechteck(402.6, 506.3, 14.0, 6.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.text(431.1, 540.8, 'Nische 6', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')
p.kreis(337.0, 544.1, 14.0, fill=P["sand"], stroke=P["braun_dunkel"], stroke_width=1.4)
p.rechteck(330.0, 540.1, 14.0, 6.0, fill=P["braun"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.text(344.3, 581.3, 'Nische 7', font_size=7.5, text_anchor='middle', fill=P["grau"], font_weight='normal')

# zwei abgetretene Grabplatten (2)
p.rechteck(389.6, 269.7, 26.0, 16.0, fill=P["zwei_abgetretene"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.rechteck(415.0, 413.7, 26.0, 16.0, fill=P["zwei_abgetretene"], stroke=P["braun_dunkel"], stroke_width=0.9)
p.text(291.0, 499.0, 'zwei abgetretene Grabplatten', font_size=7.5, text_anchor='end', fill=P["grau"], font_weight='normal')

# Treppe zur Krypta (2)
p.rechteck(282.0, 283.0, 24.0, 24.0, fill=P["treppe_krypta"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.rechteck(282.0, 433.0, 24.0, 24.0, fill=P["treppe_krypta"], stroke=P["braun_dunkel"], stroke_width=1.2)
p.text(276.0, 271.0, 'Treppe zur Krypta', font_size=7.5, text_anchor='end', fill=P["grau"], font_weight='normal')
p.text(276.0, 472.0, 'Treppe zur Krypta', font_size=7.5, text_anchor='end', fill=P["grau"], font_weight='normal')
p.linie(550.0, 122, 550.0, 96, stroke=P["grau_dunkel"], stroke_width=1.4)
p.zeichen('polygon', points='550.0,90 545.0,102 555.0,102', fill=P["grau_dunkel"])
p.text(550.0, 136, 'N', font_size=9, text_anchor='middle', fill=P["grau_dunkel"])
p.linie(120, 638.0, 270.0, 638.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.linie(120.0, 633.0, 120.0, 643.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(120.0, 656.0, '0', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(195.0, 633.0, 195.0, 643.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(195.0, 656.0, '5', font_size=8.5, text_anchor='middle', fill=P["grau"])
p.linie(270.0, 633.0, 270.0, 643.0, stroke=P["grau_dunkel"], stroke_width=1.4)
p.text(270.0, 656.0, '10 m', font_size=8.5, text_anchor='middle', fill=P["grau"])

p.fertig()
