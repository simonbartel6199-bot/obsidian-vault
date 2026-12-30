#!/usr/bin/env python3
"""Feuerwache Nesborg — Lageplan (Feuerwehr).

Maßstab: 5 Zeichnungseinheiten = 1 m (aus der Maßstabsleiste: 10 m = 50 Einheiten), Blatt 900 x 760.
Aus der bisherigen SVG überführt (30.12.2026), Element für Element gleich. Kein Zufall: jeder Lauf erzeugt dieselbe Zeichnung.
Nur Python 3; die Zeichenbefehle stehen in ../planlib.py.

Aufruf:  python3 Feuerwache_Nesborg_Lageplan.py      schreibt Feuerwache_Nesborg_Lageplan.svg neben das Skript
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from planlib import Plan

MASSSTAB = 5  # Einheiten je Meter

# Farben; der Name kommt aus der Legende, sonst aus dem Farbton
P = {
    "grau_dunkel": "#2a2622",
    "braun_dunkel": "#4a443c",
    "grau": "#8a8175",
    "rot": "#8a1216",
    "sand": "#c7c0b2",
    "grau2": "#6a625a",
    "kanal": "#bcd4e6",  # Kanal
    "sand2": "#f7f3ea",
    "grau_hell": "#eef1f3",
    "sand3": "#f3ecdf",
    "innenhof": "#f4f1ea",  # Innenhof
    "grau_hell2": "#faf8f4",
    "sand4": "#e4dfd3",
    "blau": "#3a6d94",
    "sand5": "#eee8da",
    "gruen_hell": "#dce6d5",
    "gruen": "#8a9a7e",
    "gruen2": "#5a6a4e",
    "braun": "#c9a882",
    "braun2": "#6a4a30",
}

p = Plan(__file__, '0 0 900 760', 900, 760, massstab=MASSSTAB)

p.zeichen('rect', width=900, height=760, fill=P["grau_hell2"])
p.text(30, 36, 'Feuerwache Nesborg — Lageplan', font_family='Helvetica,Arial,sans-serif', font_size=22, font_weight='bold', fill=P["grau_dunkel"])
p.text(30, 58, 'Herrenstraße, Sandviertel · quadratischer Bau um einen Innenhof, errichtet 1911 · Maßstab 1:200 (5 px = 1 m)', font_family='Helvetica,Arial,sans-serif', font_size=13, fill=P["grau2"])
with p.gruppe(transform='translate(830,60)'):
    p.flaeche([(0, -24), (8, 4), (0, -6), (-8, 4)], fill=P["grau_dunkel"])
    p.text(0, 18, 'N', font_size=12, text_anchor='middle', fill=P["grau_dunkel"])
with p.gruppe(transform='translate(30,74)'):
    p.rechteck(0, 0, 50, 6, fill=P["grau_dunkel"])
    p.text(0, -6, '0', font_size=11, fill=P["grau2"])
    p.text(50, -6, '10 m', font_size=11, fill=P["grau2"])

# Herrenstrasse oben
p.ebene('Herrenstrasse oben')
p.rechteck(0, 110, 900, 30, fill=P["sand4"])
p.text(450, 129, 'Herrenstraße', font_size=13, text_anchor='middle', fill=P["grau2"])

# Kanal, rechts (Wasserseite)
p.ebene('Kanal, rechts (Wasserseite)')

# Kanal
p.rechteck(750, 140, 30, 500, fill=P["kanal"])
p.text(765, 400, 'Kanal', font_size=11, text_anchor='middle', fill=P["blau"], transform='rotate(-90,765,400)')
with p.gruppe(transform='translate(150,140)'):

    # Aussenumriss des Quadratbaus: N-S 90m (15+60+15), O-W 95m (20+60+15)
    p.ebene('Aussenumriss des Quadratbaus: N-S 90m (15+60+15), O-W 95m (20+60+15)')

    # bei 5px/m: 450 x 475 px
    p.ebene('bei 5px/m: 450 x 475 px')

    # Strassenfluegel, oben, 60x15m = 300x75px
    p.ebene('Strassenfluegel, oben, 60x15m = 300x75px')
    p.rechteck(75, 0, 300, 75, fill=P["sand2"], stroke=P["grau_dunkel"], stroke_width=3)

    # Platz 1-4, durchgehende Spuren
    p.ebene('Platz 1-4, durchgehende Spuren')
    with p.gruppe(stroke=P["sand"], stroke_width=0.8):
        for x1, y1, x2, y2 in (
                (119, 0, 119, 75), (163, 0, 163, 75), (207, 0, 207, 75),
        ):
            p.linie(x1, y1, x2, y2)
    p.text(162, 34, 'Platz 1–4', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(162, 46, 'ELW1, LF20KatS, DLA(K), TLF4000', font_size=7, text_anchor='middle', fill=P["braun_dunkel"])

    # TMF60 eigene Spur
    p.ebene('TMF60 eigene Spur')
    p.linie(250, 0, 250, 75, stroke=P["grau_dunkel"], stroke_width=1.2)
    p.text(280, 34, 'Platz 5', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(280, 46, 'TMF 60', font_size=7, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(280, 58, 'eigene Spur', font_size=6.5, text_anchor='middle', fill=P["rot"])

    # Tore zur Strasse (oben)
    p.ebene('Tore zur Strasse (oben)')
    with p.gruppe(stroke=P["rot"], stroke_width=3):
        for x1, y1, x2, y2 in (
                (80, 0, 115, 0), (123, 0, 159, 0), (167, 0, 203, 0), (211, 0, 246, 0), (254, 0, 306, 0),
        ):
            p.linie(x1, y1, x2, y2)

    # Tore zum Hof (unten)
    p.ebene('Tore zum Hof (unten)')
    with p.gruppe(stroke=P["rot"], stroke_width=3):
        for x1, y1, x2, y2 in (
                (80, 75, 115, 75), (123, 75, 159, 75), (167, 75, 203, 75), (211, 75, 246, 75), (254, 75, 306, 75),
        ):
            p.linie(x1, y1, x2, y2)
    p.text(225, 90, 'durchfahrbar: Straße UND Hof, je Spur einzeln', font_size=8, text_anchor='middle', fill=P["rot"])

    # Linker Fluegel (Westen), 60x20m = 300x100px: FW-Block und RD-Block getrennt
    p.ebene('Linker Fluegel (Westen), 60x20m = 300x100px: FW-Block und RD-Block getrennt')
    p.rechteck(0, 75, 100, 300, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=3)
    p.linie(0, 120, 100, 120, stroke=P["grau_dunkel"], stroke_width=1.2)
    p.text(50, 250, 'Rettungswache, sieben Spuren, eigenes Tor', font_size=8, text_anchor='middle', fill=P["braun_dunkel"], transform='rotate(-90,50,250)')

    # Tore Linker Fluegel, zum Hof (rechte Seite dieses Fluegels)
    p.ebene('Tore Linker Fluegel, zum Hof (rechte Seite dieses Fluegels)')
    with p.gruppe(stroke=P["rot"], stroke_width=3):
        p.linie(100, 80, 100, 115)
        p.linie(100, 125, 100, 365)

    # Rechter Fluegel (Osten), 60x15m = 300x75px
    p.ebene('Rechter Fluegel (Osten), 60x15m = 300x75px')
    p.rechteck(375, 75, 75, 300, fill=P["grau_hell"], stroke=P["grau_dunkel"], stroke_width=3)
    p.text(400, 225, 'Rechter Flügel', font_size=11, font_weight='bold', text_anchor='middle', fill=P["grau_dunkel"], transform='rotate(90,400,225)')
    p.text(428, 225, 'Werkstätten, Schulung, Büros, Umkleiden', font_size=8, text_anchor='middle', fill=P["braun_dunkel"], transform='rotate(90,428,225)')

    # Gegenueberfluegel, unten, 60x15m = 300x75px: Hof-Seite ist OBEN (y=375), Aussenseite UNTEN
    p.ebene('Gegenueberfluegel, unten, 60x15m = 300x75px: Hof-Seite ist OBEN (y=375), Aussenseite UNTEN')
    p.rechteck(75, 375, 300, 75, fill=P["sand3"], stroke=P["grau_dunkel"], stroke_width=3)

    # WLF-K/WLF am Hof-Tor (oben)
    p.ebene('WLF-K/WLF am Hof-Tor (oben)')
    p.linie(120, 375, 120, 450, stroke=P["grau_dunkel"], stroke_width=1.2)
    p.linie(165, 375, 165, 450, stroke=P["sand"], stroke_width=0.8)
    p.text(97, 415, 'WLF-K', font_size=7.5, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(142, 415, 'WLF', font_size=7.5, text_anchor='middle', fill=P["braun_dunkel"])

    # 11 Behaelter, eine Reihe, Ladeseite zum Hof (oben)
    p.ebene('11 Behaelter, eine Reihe, Ladeseite zum Hof (oben)')
    p.rechteck(180, 375, 150, 30, fill=P["sand2"], stroke=P["grau_dunkel"], stroke_width=1.2)
    with p.gruppe(stroke=P["sand"], stroke_width=0.6):

        # 10 Linien, gleich gezeichnet
        for x1, y1, x2, y2 in (
                (194, 375, 194, 405), (208, 375, 208, 405), (222, 375, 222, 405), (236, 375, 236, 405), (250, 375, 250, 405),
                (264, 375, 264, 405), (278, 375, 278, 405), (292, 375, 292, 405), (306, 375, 306, 405), (320, 375, 320, 405),
        ):
            p.linie(x1, y1, x2, y2)
    p.text(255, 418, 'elf Abrollbehälter, eine Reihe, einzeln anfahrbar', font_size=7.5, text_anchor='middle', fill=P["braun_dunkel"])

    # Reservefläche, unten/aussen
    p.ebene('Reservefläche, unten/aussen')
    p.rechteck(180, 410, 150, 35, fill='none', stroke=P["sand"], stroke_width=1, stroke_dasharray='3 2')
    p.text(255, 430, 'Reservefläche', font_size=7, text_anchor='middle', fill=P["grau"])

    # Tore nur zum Hof (oben), KEIN Zugang zur Aussenseite
    p.ebene('Tore nur zum Hof (oben), KEIN Zugang zur Aussenseite')
    with p.gruppe(stroke=P["rot"], stroke_width=3):
        for x1, y1, x2, y2 in (
                (80, 375, 115, 375), (125, 375, 160, 375), (185, 375, 325, 375),
        ):
            p.linie(x1, y1, x2, y2)
    p.text(255, 443, 'nur Hof-Zugang, keine Straßenseite', font_size=7, text_anchor='middle', fill=P["rot"])

    # Innenhof, 60x60m = 300x300px, mittig
    p.ebene('Innenhof, 60x60m = 300x300px, mittig')

    # Innenhof
    p.rechteck(75, 75, 300, 300, fill=P["innenhof"], stroke=P["sand"], stroke_width=1.6, stroke_dasharray='4 3')

    # Uebungsturm, exakt in der Mitte des Hofs
    p.ebene('Uebungsturm, exakt in der Mitte des Hofs')
    p.rechteck(201, 201, 48, 48, fill=P["sand5"], stroke=P["grau_dunkel"], stroke_width=1.8)
    p.text(225, 222, 'Übungs-', font_size=8, text_anchor='middle', fill=P["grau_dunkel"])
    p.text(225, 232, 'turm', font_size=8, text_anchor='middle', fill=P["grau_dunkel"])

    # Tankstelle, Ecke zwischen Rechter Fluegel und Strassenfluegel
    p.ebene('Tankstelle, Ecke zwischen Rechter Fluegel und Strassenfluegel')
    p.rechteck(340, 85, 20, 20, fill=P["sand3"], stroke=P["rot"], stroke_width=1.2)
    p.text(350, 115, 'Tankstelle', font_size=7, text_anchor='middle', fill=P["rot"])

    # Fahrradstaender, rechte Seite
    p.ebene('Fahrradstaender, rechte Seite')
    p.rechteck(320, 150, 50, 14, fill='none', stroke=P["grau"], stroke_width=1)
    p.text(345, 160, 'Fahrräder', font_size=6, text_anchor='middle', fill=P["grau"])

    # Grillbereich mit Sitzbereich und kleiner Wiese, Ecke zwischen Rechter Fluegel und Gegenueberfluegel, klar von AB-Toren (Ende bei x=325) entfernt
    p.ebene('Grillbereich mit Sitzbereich und kleiner Wiese, Ecke zwischen Rechter Fluegel und Gegenueberfluegel, klar von AB-Toren (Ende bei x=325) entfernt')
    p.rechteck(332, 322, 36, 36, fill=P["gruen_hell"], stroke=P["gruen"], stroke_width=1, stroke_dasharray='2 2')
    p.text(350, 332, 'Wiese', font_size=6, text_anchor='middle', fill=P["gruen2"])
    p.rechteck(337, 336, 14, 11, fill='none', stroke=P["grau"], stroke_width=1.2)
    p.rechteck(341, 340, 6, 4, fill=P["braun"], stroke=P["braun2"], stroke_width=0.6)
    p.kreis(358, 347, 5, fill='none', stroke=P["grau"], stroke_width=0.8)
    p.text(350, 365, 'Grill- und Sitzbereich', font_size=6, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(150, 115, 'Innenhof, 60 × 60 m', font_size=12, text_anchor='middle', fill=P["grau"])
    p.text(150, 131, 'Übungshof, Waschplatz,', font_size=9, text_anchor='middle', fill=P["grau"])
    p.text(150, 144, 'Schlauchpflege in einem', font_size=9, text_anchor='middle', fill=P["grau"])
    p.text(150, 163, 'Übungsfläche zu allen drei', font_size=8.5, text_anchor='middle', fill=P["grau"])
    p.text(150, 175, 'Torseiten hin frei', font_size=8.5, text_anchor='middle', fill=P["grau"])

    # FW-Block-Beschriftung, nach dem Innenhof gezeichnet, damit sie nicht ueberdeckt wird
    p.ebene('FW-Block-Beschriftung, nach dem Innenhof gezeichnet, damit sie nicht ueberdeckt wird')
    p.text(50, 98, 'FW-Block: ELW2, GW-Wasser.,', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(50, 109, 'GW-Höhenr., GW-L', font_size=8, text_anchor='middle', fill=P["braun_dunkel"])
    p.text(50, 122, 'eigenes Tor', font_size=7, text_anchor='middle', fill=P["rot"])
p.text(30, 670, 'Innenhof: größtes umbautes Geviert der Stadt nach dem Domblock. FLB liegt separat im', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
p.text(30, 686, 'Yachthafen, 3 km nördlich. Brand- und Feuerwehrmuseum (N-14) an Am Sande, eigenes Gebäude.', font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["grau"])
with p.gruppe(font_family='Helvetica,Arial,sans-serif', font_size=11, fill=P["braun_dunkel"]):
    p.text(30, 720, 'LEGENDE', font_weight='bold', fill=P["grau2"])
    p.linie(30, 732, 50, 732, stroke=P["rot"], stroke_width=3.4)
    p.text(58, 736, 'Tor')

    # Kanal
    p.rechteck(150, 726, 16, 12, fill=P["kanal"])
    p.text(174, 736, 'Kanal')

    # Innenhof
    p.rechteck(280, 726, 16, 12, fill=P["innenhof"], stroke=P["sand"], stroke_width=1.6, stroke_dasharray='4 3')
    p.text(304, 736, 'Innenhof')

p.fertig()
