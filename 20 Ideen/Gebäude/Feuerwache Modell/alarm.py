"""Alarmierung: Bildschirme, Tafeln mit der Fahrzeugbesetzung, Lautsprecher, Alarmlampen und die Sirene im Schlauchturm. Standorte stehen in raeume.py."""
import math
import raeume as r
from bauteile import *
from raeume import EG

B, H = 1.9, 1.07                     # Bildschirm mit 86 Zoll


def zeile(f, text, links, y, h, d): b = h * .72; schrift(f, text, links + (len(text) * b + (len(text) - 1) * h * .3) / 2, y, h, d, .3, .15)


def module():
    with modul("Schirm"):                  # Ruhebild: Uhr und Wachname
        kasten("schwarz", -B / 2, B / 2, -H / 2, H / 2, 0, .035); kasten("schirm", -B / 2 + .02, B / 2 - .02, -H / 2 + .02, H / 2 - .02, .035, .04); schrift("licht_weiss", "14:32", 0, -.02, .3, .042); schrift("licht_blau", "FEUERWACHE", 0, -.3, .1, .042)
    with modul("Schirm Einsatz"), lage(0, .024):          # deckt das Ruhebild ab: Stichwort, Ort, Fahrzeuge, kleine Karte
        kasten("schirm", -B / 2 + .02, B / 2 - .02, -H / 2 + .02, H / 2 - .02, .046, .05); kasten("licht_rot", -B / 2 + .02, B / 2 - .02, .2, H / 2 - .02, .05, .054)
        schrift("licht_weiss", "WOHNUNGSBRAND", 0, .295, .122, .057); zeile("licht_weiss", "BOULEVARD B 7", -.87, .05, .088, .053); zeile("licht_gelb", "ELW 1  HLF 1", -.87, -.15, .088, .053); zeile("licht_gelb", "DLK 1  HLF 2", -.87, -.31, .088, .053); zeile("licht_weiss", "14:32", -.87, -.46, .07, .053)
        kasten("linie", .36, .88, -.46, .13, .05, .053)
        for a, b in (((.36, -.3), (.88, -.18)), ((.5, -.46), (.56, .13)), ((.36, .02), (.88, .05)), ((.74, -.46), (.72, .13))): stab("stahl_grau", (*a, .054), (*b, .054), .018)
        for a, b in (((.42, -.285), (.525, -.262)), ((.525, -.262), (.553, .03)), ((.553, .03), (.72, .04))): stab("licht_rot", (*a, .058), (*b, .058), .024)
    with modul("Tafel Besetzung"):         # je Fahrzeug die Sitze; gefüllt ist besetzt
        kasten("schwarz", -B / 2, B / 2, -H / 2, H / 2, 0, .035); kasten("schirm", -B / 2 + .02, B / 2 - .02, -H / 2 + .02, H / 2 - .02, .035, .04); kasten("licht_blau", -B / 2 + .02, B / 2 - .02, .33, H / 2 - .02, .04, .043); schrift("licht_weiss", "FAHRZEUGBESETZUNG", 0, .385, .085, .045)
        for i, (name, besetzt, sitze) in enumerate(r.BESETZUNG):
            y = .2 - i * .13; zeile("licht_weiss", name, -.87, y, .075, .043)
            for j in range(sitze): x = -.12 + j * .11; kasten("licht_gruen" if j < besetzt else "stahl_grau", x, x + .075, y, y + .075, .04, .046)
    with modul("Alarmgeber"):              # Lautsprecher mit Blitzleuchte darüber
        kasten("weiss", -.15, .15, -.1, .1, 0, .1); [kasten("stahl_grau", -.12, .12, -.07 + .035 * i, -.055 + .035 * i, .1, .104) for i in range(5)]; kasten("schwarz", -.06, .06, .1, .13, .02, .1); dreh("alarm_rot", [(.05, .13), (.05, .2), (.03, .235)], 0, .06, 9)
    with modul("Hornlautsprecher"): horn("stahl_grau", .0, .06, .05, .34, .17, .13); kasten("schwarz", -.05, .05, -.05, .05, -.02, .08)
    with modul("Hallenleuchte"): kasten("schwarz", -.12, .12, -.04, .0, 0, .24); dreh("alarm_rot", [(.1, 0), (.1, .16), (.06, .24)], 0, .12, 10)
    with modul("Sirene"):                  # acht Hörner in zwei Lagen, 0,82 × 0,82 × 1,6 m, auf einem Ständer
        dreh("bronze", [(.3, 0), (.3, .06), (.07, .1), (.07, 1.5)], n=10); dreh("bronze", [(.11, 1.45), (.11, 3.05), (.34, 3.08), (.3, 3.14), (.02, 3.2)], n=10)
        for y in (1.85, 2.65):
            for w in (0, 90, 180, 270):
                with lage(0, 0, w): horn("bronze", y, .06, .08, .41, .36, .34)


def horn(f, y, a, d0, d1, b, h):
    """Schalltrichter, öffnet sich von d0 nach d1."""
    e = lambda q, p, d: [(-q, y - p, d), (q, y - p, d), (q, y + p, d), (-q, y + p, d)]; koerper(f, e(a, a, d0) + e(b * .55, h * .55, d0 + .6 * (d1 - d0)) + e(b, h, d1), [(3, 2, 1, 0), (8, 9, 10, 11)] + [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for k in (0, 1) for i in range(4)])
    kasten("schwarz", -b * .82, b * .82, y - h * .82, y + h * .82, d1, d1 + .006)


def innen():
    for g, art, x, y, z, w, s, doppelt, oben in r.SCHIRME:
        y += EG * g + .02
        for dreh_ in ((0, 180) if doppelt else (0,)):
            setze("Tafel Besetzung" if art == "besetzung" else "Schirm", x, y, z, w + dreh_, s)
            if art == "einsatz":
                with gruppe("Einsatz"): setze("Schirm Einsatz", x, y, z, w + dreh_, s)
        if oben: [stab("stahl_grau", (x, y + H / 2 * s - .02, z + q * .5 * s), (x, EG * g + oben, z + q * .5 * s), .04) for q in (-1, 1)]
    for g, x, z, w in r.ALARMGEBER: setze("Alarmgeber", x, EG * g + 2.55, z, w)
    for x, y, z, w in r.HALLENGEBER: setze("Hornlautsprecher", x, y, z, w); setze("Hallenleuchte", x, y + .3, z, w)


def aussen():
    with gruppe("Bau"):
        for x, y, z, w in r.HOFLAUTSPRECHER: setze("Hornlautsprecher", x, y, z, w, 1.3)
        setze("Sirene", *r.SIRENE)
