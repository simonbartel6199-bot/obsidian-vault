#!/usr/bin/env python3
"""Feuerwache Reetum — Lageplan (Feuerwehr).

Maßstab: 5 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 50 Einheiten), Blatt 900 x 700.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Feuerwache_Reetum_Lageplan.py      schreibt Feuerwache_Reetum_Lageplan.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 5  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau": "#8a8175",
    "grau_dunkel": "#2a2622",
    "braun_dunkel": "#4a443c",
    "grau2": "#6a625a",
    "rot": "#8a1216",
    "sand": "#e4dfd3",
    "sand2": "#c7c0b2",
    "hofgrenze": "#f4f1ea",  # Hofgrenze
    "sand3": "#eee8da",
    "grau_hell": "#faf8f4",
    "sand4": "#ded7c8",
    "sand5": "#f7f3ea",
    "grau_hell2": "#eef1f3",
    "grau_hell3": "#e7edf3",
    "sand6": "#f3ecdf",
    "gruen_hell": "#dce6d5",
    "gruen": "#8a9a7e",
    "braun": "#c9a882",
    "braun2": "#6a4a30",
}

p = Plan(__file__, '0 0 900 700', 900, 700, massstab=MASSSTAB)

p.zeichen('rect', width=900, height=700, fill=P["grau_hell"])
p.text(30, 36, 'Feuerwache Reetum — Lageplan', font_family='Helvetica,Arial,sans-serif', font_size=22, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 58, 'Am Wall, Mühlenviertel · Maßstab 1:200 (5 px = 1 m)', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["grau2"])

# Nordpfeil
p.ebene('Nordpfeil')
with p.gruppe(transform='translate(830,60)'):
    p.flaeche([(0, -24), (8, 4), (0, -6), (-8, 4)], fill=P["grau_dunkel"])
    p.text(0, 18, 'N', font_size=12, text_anchor='middle', fill=P["grau_dunkel"])

# Massstabsleiste
p.ebene('Massstabsleiste')
with p.gruppe(transform='translate(30,74)'):
    p.rechteck(0, 0, 50, 6, fill=P["grau_dunkel"])
    p.text(0, -6, '0', font_size=11, fill=P["grau2"])
    p.text(50, -6, '10 m', font_size=11, fill=P["grau2"])

# Strasse Am Wall, oben
p.ebene('Strasse Am Wall, oben')
p.rechteck(0, 110, 900, 34, fill=P["sand"])
p.text(450, 131, 'Am Wall', font_size=13, text_anchor='middle', fill=P["grau2"])

# Zufahrt vom Wall zum Hof, grosszuegig und direkt seitlich am Gebaeude vorbei
p.ebene('Zufahrt vom Wall zum Hof, grosszuegig und direkt seitlich am Gebaeude vorbei')
p.rechteck(40, 110, 70, 250, fill=P["sand4"])
p.text(75, 230, 'Zufahrt zum Hof, großzügig', font_size=9, text_anchor='middle', fill=P["braun_dunkel"], transform='rotate(-90,75,230)')
with p.gruppe(transform='translate(110,144)'):

    # Hauptgebaeude, 68x19m = 340x95px an der Strasse
    p.ebene('Hauptgebaeude, 68x19m = 340x95px an der Strasse')
    p.rechteck(0, 0, 340, 95, fill=P["sand5"], stroke=P["grau_dunkel"], stroke_width=3)
    p.text(170, 30, 'Hauptgebäude', font_size=13, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(170, 46, 'ehem. Zeughaus, 1897 Umbau', font_size=11, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(170, 62, '68 × 19 m, drei Geschosse', font_size=10, text_anchor='middle', fill=P["grau"])

    # 17 Fensterachsen zur Strasse angedeutet
    p.ebene('17 Fensterachsen zur Strasse angedeutet')
    with p.gruppe(stroke=P["sand2"], stroke_width=1):

        # 16 Linien, gleich gezeichnet
        for x1, y1, x2, y2 in (
                (20, 0, 20, 14), (40, 0, 40, 14), (60, 0, 60, 14), (80, 0, 80, 14), (100, 0, 100, 14), (120, 0, 120, 14),
                (140, 0, 140, 14), (160, 0, 160, 14), (180, 0, 180, 14), (200, 0, 200, 14), (220, 0, 220, 14), (240, 0, 240, 14),
                (260, 0, 260, 14), (280, 0, 280, 14), (300, 0, 300, 14), (320, 0, 320, 14),
        ):
            p.linie(x1, y1, x2, y2)

    # 5 Tore zum Hof, unten an Halle 1 (Achsen 5-9, x=80-180)
    p.ebene('5 Tore zum Hof, unten an Halle 1 (Achsen 5-9, x=80-180)')
    with p.gruppe(stroke=P["rot"], stroke_width=3.4):
        for x1, y1, x2, y2 in (
                (82, 95, 98, 95), (102, 95, 118, 95), (122, 95, 138, 95), (142, 95, 158, 95), (162, 95, 178, 95),
        ):
            p.linie(x1, y1, x2, y2)

    # Schlauchturm, am Hauptgebaeude, hofseitig, bei Achse 16-17 (Treppenhausende)
    p.ebene('Schlauchturm, am Hauptgebaeude, hofseitig, bei Achse 16-17 (Treppenhausende)')
    p.rechteck(300, 95, 30, 30, fill=P["sand"], stroke=P["grau_dunkel"], stroke_width=2.4)
    p.text(315, 140, 'Schlauch-', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(315, 150, 'turm', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])

    # Hof
    p.ebene('Hof')

    # Hofgrenze
    p.rechteck(0, 95, 300, 230, fill=P["hofgrenze"], stroke=P["sand2"], stroke_width=1.6, stroke_dasharray='4 3')
    p.text(15, 115, 'Hof', font_size=10, fill=P["grau"])

    # Halle 2, Anbau 1974, quer im Hof, ca 20x12m = 100x60px
    p.ebene('Halle 2, Anbau 1974, quer im Hof, ca 20x12m = 100x60px')
    p.rechteck(60, 150, 100, 60, fill=P["grau_hell2"], stroke=P["grau_dunkel"], stroke_width=2.4)
    p.text(110, 174, 'Halle 2', font_size=11, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"])
    p.text(110, 188, 'Anbau 1974', font_size=9, text_anchor='middle', fill=P["braun_dunkel"])

    # 4 Tore an Halle 2, zur Hofmitte hin (unten)
    p.ebene('4 Tore an Halle 2, zur Hofmitte hin (unten)')
    with p.gruppe(stroke=P["rot"], stroke_width=3):
        for x1, y1, x2, y2 in (
                (64, 210, 82, 210), (86, 210, 104, 210), (108, 210, 126, 210), (130, 210, 148, 210),
        ):
            p.linie(x1, y1, x2, y2)
    with p.gruppe(font_size=7, text_anchor='middle', fill=P["braun_dunkel"]):
        for x, y, t in (
                (73, 222, 'WLF-K'), (93, 222, 'WLF'), (115, 222, 'Res.-WLF'), (137, 222, 'FwK'),
        ):
            p.text(x, y, t)

    # Wetterdach mit 16 Abrollbehaeltern, an der Hofmauer rechts
    p.ebene('Wetterdach mit 16 Abrollbehaeltern, an der Hofmauer rechts')
    p.rechteck(190, 150, 100, 40, fill='none', stroke=P["grau"], stroke_width=1.6, stroke_dasharray='3 2')
    p.text(240, 145, 'Wetterhalle', font_size=9.5, text_anchor='middle', fill=P["grau2"])
    with p.gruppe(fill=P["sand"], stroke=P["grau_dunkel"], stroke_width=1):
        for x, y, b, h in (
                (194, 154, 21, 32), (217, 154, 21, 32), (240, 154, 21, 32), (263, 154, 21, 32),
        ):
            p.rechteck(x, y, b, h)
    p.text(240, 198, '16 Abrollbehälter (in vier Reihen gestapelt/gereiht)', font_size=8.5, text_anchor='middle', fill=P["grau"])

    # Uebungsflaeche, restlicher Hof, jetzt gefuellt: alles an den Raendern, Mitte bleibt frei
    p.ebene('Uebungsflaeche, restlicher Hof, jetzt gefuellt: alles an den Raendern, Mitte bleibt frei')

    # Waschplatz, unten links, aus dem Einfahrtsweg raus
    p.ebene('Waschplatz, unten links, aus dem Einfahrtsweg raus')
    p.rechteck(4, 270, 45, 28, fill=P["grau_hell3"], stroke=P["grau"], stroke_width=1.2)
    p.text(26, 286, 'Wasch-', font_size=6.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(26, 294, 'platz', font_size=6.5, text_anchor='middle', fill=P["braun_dunkel"])

    # Fahrradstaender, direkt daneben, ebenfalls unten links
    p.ebene('Fahrradstaender, direkt daneben, ebenfalls unten links')
    p.rechteck(4, 302, 45, 12, fill='none', stroke=P["grau"], stroke_width=1)
    p.text(26, 310, 'Fahrräder', font_size=5.5, text_anchor='middle', fill=P["grau"])

    # Tankstelle, rechte Seite, unterhalb der Wetterhalle, fern von allen Toren
    p.ebene('Tankstelle, rechte Seite, unterhalb der Wetterhalle, fern von allen Toren')
    p.rechteck(255, 200, 18, 18, fill=P["sand6"], stroke=P["rot"], stroke_width=1.2)
    p.text(264, 228, 'Tankstelle', font_size=6.5, text_anchor='middle', fill=P["rot"])

    # Uebungsturm, rechts unten in die Ecke
    p.ebene('Uebungsturm, rechts unten in die Ecke')
    p.rechteck(248, 275, 44, 44, fill=P["sand3"], stroke=P["grau_dunkel"], stroke_width=1.8)
    p.text(270, 294, 'Übungs-', font_size=8, text_anchor='middle', fill=P["grau_dunkel"])
    p.text(270, 304, 'turm', font_size=8, text_anchor='middle', fill=P["grau_dunkel"])

    # Sitzbereich mit Baum, unten mittig
    p.ebene('Sitzbereich mit Baum, unten mittig')
    p.kreis(130, 292, 10, fill=P["gruen_hell"], stroke=P["gruen"], stroke_width=1)
    p.linie(120, 302, 125, 302, stroke=P["grau"], stroke_width=1.4)
    p.linie(135, 302, 140, 302, stroke=P["grau"], stroke_width=1.4)
    p.text(130, 318, 'Sitzbereich', font_size=6, text_anchor='middle', fill=P["grau"])

    # Grillhuette, direkt daneben, ebenfalls unten mittig
    p.ebene('Grillhuette, direkt daneben, ebenfalls unten mittig')
    p.rechteck(155, 280, 30, 24, fill='none', stroke=P["grau"], stroke_width=1.4, stroke_dasharray='2 2')
    p.rechteck(165, 288, 10, 8, fill=P["braun"], stroke=P["braun2"], stroke_width=0.8)
    p.text(170, 313, 'Grillhütte', font_size=6, text_anchor='middle', fill=P["grau"])

    # Materialschuppen, linker Rand, zwischen Halle 2 und Waschplatz
    p.ebene('Materialschuppen, linker Rand, zwischen Halle 2 und Waschplatz')
    p.rechteck(4, 220, 26, 20, fill=P["sand3"], stroke=P["grau"], stroke_width=1.2)
    p.text(17, 233, 'Material-', font_size=6, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(17, 240, 'schuppen', font_size=6, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(30, 255, 'Übungsfläche (Mitte frei)', font_size=9, fill=P["grau"])
p.text(30, 600, 'Alle 14 Fahrzeuge stehen jetzt unter Dach — zehn in Halle 1 (Erdgeschoss Hauptgebäude,', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
p.text(30, 616, 'nicht auf diesem Lageplan sichtbar), vier in Halle 2. Kein Fahrzeug mehr im Freien.', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["braun_dunkel"]):
    p.text(30, 650, 'LEGENDE', font_weight='bold', fill=P["grau2"])
    p.linie(30, 662, 50, 662, stroke=P["rot"], stroke_width=3.4)
    p.text(58, 666, 'Tor zum Hof')
    p.rechteck(180, 656, 16, 12, fill='none', stroke=P["grau"], stroke_width=1.6, stroke_dasharray='3 2')
    p.text(204, 666, 'Wetterdach')

    # Hofgrenze
    p.rechteck(330, 656, 16, 12, fill=P["hofgrenze"], stroke=P["sand2"], stroke_width=1.6, stroke_dasharray='4 3')
    p.text(354, 666, 'Hofgrenze')

p.fertig()
