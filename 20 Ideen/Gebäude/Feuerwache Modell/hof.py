"""Hof und Technik: Falttore, Mauern, Bedarfsampeln, zweite Ausfahrt, Tankstelle, Atemschutz-Übungshaus, Brandübungscontainer, Solarmodule, Müllplatz, Abscheider, Ladesäulen."""
import math

import raeume as r, schmuck
from bauteile import *
from einrichtung import laengs
from raeume import EG, HALLE_H, HINTEN, LINKS, RECHTS, UEBHAUS

K, Z = "kalkstein", "backstein"


def module():
    for b, h in r.TORFLUEGEL:               # eiserner Flügel eines Falttors
        with modul(f"Torflügel {b}"):
            k = b / 2 - .02; [kasten("eisen", s * k - .03, s * k + .03, .06, h, -.03, .03) for s in (-1, 1)]; [kasten("eisen", -k, k, y, y + .06, -.03, .03) for y in (.1, .95, h - .35, h - .06)]; m = round(2 * k / .14)
            for i in range(1, m): kasten("eisen", -k + i * 2 * k / m - .012, -k + i * 2 * k / m + .012, .1, h - .06, -.012, .012)
            for i in range(0, m, 2): dreh("gold", [(.035, h), (.045, h + .06), (.005, h + .2)], -k + (i + .5) * 2 * k / m, 0, 5)
            q = [(.24 * math.cos(a) * min(1, b / 1.4), .52 + .24 * math.sin(a), .0) for a in (2 * math.pi * i / 10 for i in range(10))]; [stab("gold", q[i], q[(i + 1) % 10], .03) for i in range(10)]
    with modul("Ampel"):                     # Bedarfsampel mit Rot und Gelb, ohne Alarm dunkel
        dreh("eisen", [(.17, 0), (.17, .25), (.08, .4), (.06, 3.9), (.1, 3.95), (.02, 4.15)], 0, 0, 9); kasten("schwarz", -.19, .19, 2.75, 3.65, .06, .3)
        for y in (3.42, 2.98): prisma("glas_dunkel", [(.12 * math.cos(a), y + .12 * math.sin(a)) for a in (2 * math.pi * i / 12 for i in range(12))], .3, .31); kasten("schwarz", -.15, .15, y + .13, y + .15, .3, .5)
        kasten("fahrzeug_weiss", -.3, .3, 2.1, 2.6, .07, .1); kasten("rot", -.26, .26, 2.14, 2.56, .1, .11)
    with modul("Ampel rot"): prisma("licht_rot", [(.125 * math.cos(a), 3.42 + .125 * math.sin(a)) for a in (2 * math.pi * i / 12 for i in range(12))], .31, .33)
    with modul("Schachtdeckel"): dreh("stahl_grau", [(.5, .0), (.5, .016)], 0, 0, 14); dreh("eisen", [(.4, .016), (.4, .02)], 0, 0, 14)
    with modul("Zapfsäule"):
        kasten("kalkstein", -.65, .65, 0, .12, -.4, .4); kasten("rot", -.5, .5, .12, 1.95, -.26, .26); kasten("gold", -.53, .53, 1.95, 2.03, -.3, .3); laengs("rot", [(2.03, -.25), (2.03, .25), (2.25, .12), (2.25, -.12)], -.4, .4)
        for s in (-1, 1): kasten("schirm", -.3, .3, 1.4, 1.75, s * .26, s * .275); kasten("licht_gruen", -.24, .0, 1.5, 1.66, s * .275, s * .28); [(stab("schwarz", (u, 1.15, s * .3), (u * 1.5, .35, s * .42), .05), stab("schwarz", (u * 1.5, .35, s * .42), (u * 1.05, .95, s * .36), .05), kasten("stahl", u - .05, u + .05, .95, 1.2, s * .26, s * .38)) for u in (-.36, .36)]
    with modul("Ladesäule"): kasten("fahrzeug_weiss", -.2, .2, 0, 1.55, -.13, .13); kasten("stoff_blau", -.2, .2, 1.3, 1.55, -.135, .135); [(kasten("licht_gruen", s * .1 - .04, s * .1 + .04, 1.15, 1.2, .13, .14), kasten("licht_gruen", s * .1 - .04, s * .1 + .04, 1.15, 1.2, -.14, -.13), stab("schwarz", (s * .2, 1.0, 0), (s * .34, .45, 0), .04), stab("schwarz", (s * .34, .45, 0), (s * .22, .8, 0), .04)) for s in (-1, 1)]
    for n, f in (("Müll grau", "stahl_grau"), ("Müll blau", "stoff_blau"), ("Müll gelb", "fahrzeug_gelb")):
        with modul(n): stumpf(f, (-.6, .6, -.42, .42), .14, (-.68, .68, -.53, .53), 1.2); laengs(f, [(1.2, -.55), (1.2, .55), (1.34, .35), (1.42, 0), (1.34, -.35)], -.69, .69); [dreh("schwarz", [(.09, 0), (.09, .16)], a, c, 7) for a in (-.5, .5) for c in (-.32, .32)]
    with modul("Mulde"): prisma("fahrzeug_rot", [(-1.1, .15), (1.1, .15), (1.9, 1.5), (-1.9, 1.5)], -.9, .9); prisma("wrack", [(-1.7, 1.5), (1.7, 1.5), (.7, 1.75), (-.9, 1.7)], -.8, .8)
    with modul("Gitterfeld"):                # ein Feld der Orientierungsstrecke, 1 × 1 m
        [kasten("stahl_grau", a, b, c, d, -.02, .02) for a, b, c, d in ((-.5, .5, 0, .04), (-.5, .5, .96, 1.0), (-.5, -.46, 0, 1), (.46, .5, 0, 1))]; [kasten("stahl", -.46, .46, y, y + .012, -.006, .006) for y in (.2, .4, .6, .8)]; [kasten("stahl", x, x + .012, .04, .96, -.006, .006) for x in (-.25, 0, .25)]
    with modul("Endlosleiter"): [kasten("fahrzeug_rot", s * .35 - .05, s * .35 + .05, 0, 2.7, -.12, .12) for s in (-1, 1)]; [stab("stahl", (-.33, .25 + .28 * i, .05), (.33, .25 + .28 * i, .05), .04) for i in range(9)]; kasten("schirm", -.2, .2, 2.4, 2.65, .12, .16)
    with modul("Ergometer"): kasten("stahl_grau", -.07, .07, .2, .3, -.5, .5); kasten("leder", -.13, .13, .95, 1.03, -.45, -.1); stab("stahl_grau", (0, .25, -.25), (0, .95, -.28), .07); stab("stahl_grau", (0, .25, .35), (0, 1.15, .42), .07); stab("schwarz", (-.25, 1.15, .4), (.25, 1.15, .4), .05); kasten("schirm", -.13, .13, 1.2, 1.4, .42, .45)
    with modul("Leitpult"): kasten("holz_dunkel", -1.6, 1.6, 0, .74, -.1, .3); kasten("holz", -1.65, 1.65, .74, .79, -.45, .35); [(kasten("schwarz", a - .35, a + .35, .95, 1.4, .14, .18), kasten("licht_blau", a - .32, a + .32, .98, 1.37, .13, .14)) for a in (-1.15, -.38, .38, 1.15)]
    with modul("Flamme"):
        for u, d, h, q in ((0, 0, 1.5, .34), (.38, .1, 1.05, .25), (-.36, -.08, 1.15, .26), (.1, .3, .8, .22)): dreh("flamme", [(q * .7, 0), (q, h * .25), (q * .55, h * .65), (.01, h)], u, d, 7); dreh("licht_gelb", [(q * .75, .02), (q * .6, h * .3), (.01, h * .6)], u, d + .12, 6)


def mauer(a, b, fest, w):
    """Mauer mit Gitter; w = "x": läuft in x bei z = fest."""
    with (lage(0, fest, 0) if w == "x" else lage(fest, 0, -90)):
        kasten(Z, a, b, 0, 1.0, -.15, .15); kasten(K, a, b, 1.0, 1.15, -.22, .22); n = max(1, round((b - a) / 5)); [kasten(K, a + i * (b - a) / n - .28, a + i * (b - a) / n + .28, 0, 2.3, -.28, .28) for i in range(n + 1)]; m = round((b - a) / .25); [kasten("eisen", a + i * .25 - .015, a + i * .25 + .015, 1.15, 2.1, -.015, .015) for i in range(1, m)]; kasten("eisen", a, b, 1.95, 2.0, -.025, .025)


def falttor(m, breite, x, z, w, innen=-1):
    """Vierflügeliges Falttor um m auf der Linie; offen stehen je zwei Flügel gefaltet neben der Durchfahrt. innen: Richtung, in die es aufgeht."""
    f = breite / 4; n = f"Torflügel {f}"
    with lage(x, z, w):
        with gruppe("Tore"): [setze(n, m + (i - 1.5) * f, 0, 0) for i in range(4)]
        with gruppe("Tore offen"): [setze(n, m + s * (breite / 2 + q), 0, innen * (f / 2 + .12), 90) for s in (-1, 1) for q in (.07, .2)]


def pfeiler(x, z, h=3.0):
    with lage(x, z): kasten("granit", -.45, .45, 0, .5, -.45, .45); kasten(K, -.38, .38, .5, h, -.38, .38); kasten(K, -.5, .5, h, h + .2, -.5, .5); setze("Vase", 0, h + .2, 0)


# ---------------------------------------------------------------- Tore, Ampeln, Seitenstraße
def tore():
    x0, x1, z0 = r.GRUND[:3]
    for x in r.TOR_HOF: falttor(x, r.DURCHFAHRT[0], 0, -2.12, 0)
    with gruppe("Umgebung"):
        # zweite Ausfahrt links hinten zur Seitenstraße
        z, b = r.TOR_SEITE; falttor(z, b, x0 + .2, 0, -90); [pfeiler(x0 + .2, z + s * (b / 2 + .75), 3.2) for s in (-1, 1)]; mauer(z0 + .2, z - b / 2 - 1.1, x0 + .2, "z"); mauer(x0 + .6, LINKS[0], -66.2, "x")
        kasten("pflaster", r.SEITENSTRASSE[1], x0, -.11, .014, z - b / 2 - .6, z + b / 2 + .6)
        # Alarmparkplatz: Mauer zur Straße, Falttor in der Fahrgasse, Pforte zum Alarmeingang
        m, b = r.TOR_PARK; zf, xf = 13.6, 75.3; falttor(m, b, 0, zf, 0); [pfeiler(m + s * (b / 2 + .75), zf, 2.6) for s in (-1, 1)]; mauer(xf, m - b / 2 - 1.1, zf, "x"); mauer(m + b / 2 + 1.1, x1 - .2, zf, "x"); mauer(1.6, zf, xf, "z"); mauer(RECHTS[1], xf, -1.3, "x")
        with lage(xf, .2, -90):
            with gruppe("Tore"): setze("Torflügel 2.0", 0, 0, 0)
        with gruppe("Tore offen"): setze("Torflügel 2.0", xf + 1.05, 0, -.85, 0)


def ampeln():
    a, b = r.SEITENSTRASSE
    for x, z, w in r.AMPELN:
        setze("Ampel", x, -.1, z, w)
        with gruppe("Einsatz"): setze("Ampel rot", x, -.1, z, w)
    for q in ((-58.2, -57.7, 23.7, 29.3), (62.7, 63.2, 17.7, 23.3), (a + .2, (a + b) / 2 - .1, -81.2, -80.7), ((a + b) / 2 + .1, b - .2, -61.3, -60.8)): kasten("linie", q[0], q[1], -.1, -.09, q[2], q[3])


def seitenstrasse():
    a, b = r.SEITENSTRASSE; x0, z0 = r.GRUND[0], r.GRUND[2] - 12
    kasten("asphalt", a, b, -.25, -.1, z0, 17.5); kasten("rasen", x0 - 40, a - 3, -.3, -.02, z0, 14); kasten("gehweg", x0 - 40, a, -.12, .01, 14, 17.5); kasten("gehweg", a - 3, a, -.12, .01, z0, 14); kasten("gehweg", b, x0, -.12, .01, z0, 17.5)
    for i in range(20): kasten("linie", (a + b) / 2 - .07, (a + b) / 2 + .07, -.1, -.09, z0 + 2 + i * 6, z0 + 5 + i * 6)


# ---------------------------------------------------------------- Tankstelle
def tankstelle():
    x0, x1, z0, z1 = r.TANKDACH; zm = (z0 + z1) / 2; xm = (x0 + x1) / 2; i0, i1, j0, j1 = r.TANKINSEL; H = 4.95
    with gruppe("Umgebung"):
        kasten("uebung", x0 + .6, x1 - .6, .0, .015, z0 + .6, z1 - .6); ring("stahl_grau", (x0 + .6, x1 - .6, z0 + .6, z1 - .6), .0, .02, .14, 0)      # dichte Abfüllfläche mit Rinne
        [setze("Schachtdeckel", x, 0, z) for x, z in r.DECKEL]; [dreh("stahl", [(.05, 0), (.05, 2.6), (.11, 2.65), (.11, 2.8)], x, r.TANKLAGER[1], 7) for x in (55.9, 56.3)]; kasten("stahl_grau", 55.2, 55.7, 0, 1.0, r.TANKLAGER[1] - .2, r.TANKLAGER[1] + .2)
    with gruppe("Bau"):
        kasten("granit", i0, i1, 0, .16, j0, j1); [dreh("fahrzeug_gelb", [(.09, 0), (.09, 1.0), (.03, 1.06)], x, z, 8) for x in (i0 + .2, i1 - .2) for z in (j0 + .25, j1 - .25)]
        for x in (37, 43): setze("Zapfsäule", x, .16, zm)
        kasten("stoff_blau", 39.75, 40.25, .16, 1.7, zm + .32, zm + .62); kasten("fahrzeug_weiss", 39.8, 40.2, 1.2, 1.6, zm + .62, zm + .63)                 # AdBlue
        for x in (34.8, 40, 45.2):
            dreh(K, [(.34, .16), (.34, .5), (.26, .62)], x, zm, 8); dreh("kupfer", [(.2, .62), (.15, .8), (.12, 3.3), (.24, 3.45), (.14, 3.6), (.14, H)], x, zm, 12)
            for s in (-1, 1):
                p = [(3.35, .1), (3.9, .35), (4.4, .9), (4.75, 1.9), (H, 3.6)]; [stab("kupfer", (x, a, zm + s * c), (x, e, zm + s * g), .09) for (a, c), (e, g) in zip(p, p[1:])]; q = [(4.35 + .2 * math.sin(w), .36 + .2 * math.cos(w)) for w in (2 * math.pi * k / 10 for k in range(10))]; [stab("gold", (x, a, zm + s * c), (x, e, zm + s * g), .035) for (a, c), (e, g) in zip(q, q[1:] + q[:1])]
            for s in (-1, 1): p = [(3.35, .1), (3.95, .4), (4.5, 1.1), (H, 2.2)]; [stab("kupfer", (x + s * c, a, zm), (x + s * g, e, zm), .08) for (a, c), (e, g) in zip(p, p[1:])]
    with gruppe("Dach"):
        kasten("decke", x0, x1, H, H + .15, z0, z1); ring("kupfer", (x0, x1, z0, z1), H - .05, H + .75, .06, .1); ring("kupfer", (x0, x1, z0, z1), H + .75, H + .9, .22, .1); [kasten("licht", a, a + 1.6, H - .03, H, zm + s * 3.1 - .15, zm + s * 3.1 + .15) for a in (34, 37.2, 41.2, 44.4) for s in (-1, 1)]
        stumpf("kupfer_dach", (x0 + .1, x1 - .1, z0 + .1, z1 - .1), H + .8, (x0 + 3.6, x1 - 3.6, zm - 1.6, zm + 1.6), H + 2.2); stumpf("glas_warm", (x0 + 3.6, x1 - 3.6, zm - 1.6, zm + 1.6), H + 2.2, (x0 + 5, x1 - 5, zm - .15, zm + .15), H + 3.0)
        for s in "SNOW":
            a, b = spanne(r.TANKDACH, s)
            with seite(r.TANKDACH, s): schrift("gold", "TANKSTELLE", (a + b) / 2, H + .14, .42, .08); [setze("Firstkamm", a + (k + .5) * (b - a) / round(b - a), H + .9, .1, sx=.9) for k in range(round(b - a))]


# ---------------------------------------------------------------- Atemschutz-Übungshaus
def uebungshaus():
    from feuerwache import hallenseite, hallendach, giebelfront
    R_ = UEBHAUS; hallenseite(R_, "W", (), (-87.6, -78.9), (r.UH_TUER,)); hallenseite(R_, "S", (), (69.1, 73, 78.4), (85.5,)); hallenseite(R_, "N", (), (69.1, 74.4, 78.2)); hallenseite(R_, "O", (), (), (-86.5,)); hallendach(R_, oberlicht=False); giebelfront(R_, "W", "ATEMSCHUTZ", breit=11)
    with gruppe("Dach"): [dreh("kupfer", [(.35, 0), (.35, 1.0), (.55, 1.05), (.55, 1.3), (.1, 1.45)], x, (R_[2] + R_[3]) / 2, 12) if 0 else _hut(x, (R_[2] + R_[3]) / 2) for x in (82.5, 85, 87.5)]       # Entrauchung des Übungsraums


def _hut(x, z):
    with lage(x, z, 0, HALLE_H + 4.3): dreh("kupfer", [(.35, 0), (.35, .9), (.55, .95), (.55, 1.2), (.1, 1.4)], n=12)


def uebungshaus_innen():
    S = setze; y = .02; x0, x1, z0, z1 = r.STRECKE; q = lambda n: next(a for a in r.R if a["name"] == n)
    # Orientierungsstrecke: zwei Ebenen, je vier Bahnen von sieben Metern
    for e in range(r.STRECKE_EBENEN):
        h = y + e * 1.0
        for i in range(x1 - x0 + 1):
            for j in range(z1 - z0):
                if 0 < i < x1 - x0 and j == (z1 - z0 - 1 if i % 2 else 0): continue        # Durchschlupf zur nächsten Bahn
                S("Gitterfeld", x0 + i, h, z0 + j + .5, 90)
        for i in range(x1 - x0): (e, i) != (0, 0) and S("Gitterfeld", x0 + i + .5, h, z0); (e, i) != (1, 3) and S("Gitterfeld", x0 + i + .5, h, z1)
        luke = (x1 - 1, x1, z0, z0 + 1) if e == 0 else None
        if e + 1 < r.STRECKE_EBENEN:
            for i in range(x1 - x0):
                for j in range(z1 - z0): (i, j) != (x1 - x0 - 1, 0) and kasten("holz", x0 + i + .02, x0 + i + .98, h + .97, h + 1.0, z0 + j + .02, z0 + j + .98)
    for i in range(x1 - x0 + 1):
        for j in range(z1 - z0 + 1): kasten("stahl_grau", x0 + i - .03, x0 + i + .03, y, y + r.STRECKE_EBENEN, z0 + j - .03, z0 + j + .03)
    for xr, zr, h in ((x0 + .5, z0 + 3.5, 0), (x0 + 2.5, z0 + 2.5, 1)):        # Kriechrohre, 60 cm weit, zwei Meter lang
        n = 12; c = [(.36 * math.cos(2 * math.pi * k / n), .36 * math.sin(2 * math.pi * k / n)) for k in range(n)]
        for (a, b), (c_, d) in zip(c, c[1:] + c[:1]): stab("fahrzeug_gelb", (xr + (a + c_) / 2, y + h + .42 + (b + d) / 2, zr - 1), (xr + (a + c_) / 2, y + h + .42 + (b + d) / 2, zr + 1), .2 if abs(b - d) < abs(a - c_) else .03, .03 if abs(b - d) < abs(a - c_) else .2)
    laengs("holz", [(y, z0 + 1.2), (y + .55, z0 + 2.4), (y, z0 + 3.6)], x0 + 1.06, x0 + 1.94); kasten("rot", x0 + 3.05, x0 + 3.95, y, y + .45, z0 + 4, z0 + 4.08); kasten("rot", x0 + 1.05, x0 + 1.95, y + 1.5, y + 2, z0 + 3, z0 + 3.08); stab("fahrzeug_gelb", (x1 + .1, y, z0 - .3), (x1 + .1, y + 2.1, z0 - .3), .05)
    [S("Mensch einsatz", *p) for p in ((x0 + .5, y, z1 + .6, 180), (x0 - .6, y, z1 - 2, 90))]
    # Konditionsraum
    S("Endlosleiter", 76.3, y, -89.6); S("Endlosleiter", 77.5, y, -89.6); [S("Ergometer", x, y, -87.3, 0) for x in (76.4, 77.8)]; S("Laufband", 79.1, y, -88.6, 180); kasten("schwarz", 78.9, 79.4, y + 1.4, y + 2.2, -84.75, -84.6); S("Mensch einsatz", 77.5, y, -89.1, 180)
    # Leitstand mit Scheiben zum Übungs- und zum Konditionsraum
    S("Leitpult", 80.95, y, -83.15, 90); [S("Stuhl", 80.1, y, z, 90) for z in (-82.5, -83.8)]; S("Serverschrank", 78.1, y, -82.5, 90); S("Mensch hemd", 79.3, y, -83.9, 90)
    [kasten("glas_warm", *q) for q in ((81.82, 82.18, 1.0, 2.2, -84.0, -82.3), (77.9, 79.7, 1.0, 2.2, -84.58, -84.22))]
    # Vorbereitung und Nachbereitung
    [S("Werkbank", x, y, -77.4, 180) for x in (76.7, 78.9)]; S("Flaschenregal", 81.5, y, -77.8, -90) if 0 else S("Flaschenregal", 80.9, y, -77.35, 180); S("Bank", 78.6, y, -79.6, 0); S("Wäschewagen", 76.1, y, -81.3); S("Mensch einsatz", 77.5, y, -78.4, 180)
    # Zielraum: Rohrleitung mit Schiebern, Tank, Türrahmen zum Öffnen
    dreh("stahl", [(.7, .1), (.75, .3), (.75, 1.9), (.4, 2.2)], 83.3, -78.1, 14); [stab("fahrzeug_gelb", (84, y + h, -77.5), (88, y + h, -77.5), .14) for h in (.7, 1.5)]; [dreh("rot", [(.16, y + .7), (.16, y + .76)], x, -77.3, 10) for x in (85, 86.5, 87.6)]; [kasten("rot", 86.5 + a, 86.5 + b, y + c, y + d, -79.9, -79.8) for a, b, c, d in ((-.6, -.5, 0, 2.2), (.5, .6, 0, 2.2), (-.6, .6, 2.1, 2.2), (-.5, .5, 0, 1.05))]
    # Umkleiden, Duschen, Erste Hilfe, Technik
    reihe = lambda n, a, b, z, k, w: [S(n, a + (i + .5) * (b - a) / k, y, z, w) for i in range(k)]
    reihe("Spind", 67.2, 70.9, -77.3, 9, 180); reihe("Spind", 67.2, 70.9, -89.7, 9, 0); [S("Bank", 69, y, z) for z in (-78.5, -88.5)]
    for z, w in ((-77.5, 180), (-89.5, 0)): reihe("Dusche", 71.4, 73.3, z, 2, w)
    for z, w in ((-80.2, 90), (-86.2, 90)): S("Waschbecken", 71.5, y, z, w); S("WC", 73.0, y, z - .1, -90)
    S("Bett", 74.1, y, -88.8); S("Waschbecken", 75.1, y, -85.6, -90); S("Schrank", 75.1, y, -87.6, -90); [S("Serverschrank", x, y, -77.6, 180) for x in (74, 74.9)]; kasten("stahl", 73.7, 75.2, y, 2.0, -80.6, -79.2)


# ---------------------------------------------------------------- Brandübungscontainer
def brandcontainer():
    x0, x1, z0, z1 = r.BRAND; H = 2.6; oben = ((x0 + x1) / 2, x1, z0, z1)
    def box(R_, y, oe):
        for s in "SNWO":
            a, b = spanne(R_, s); l, e = (a, b) if s in "SN" else (a + .08, b - .08); o = [(u_von(s, v), br, y + ya, y + yb, 0) for v, br, ya, yb in oe.get(s, ())]
            with seite(R_, s):
                wand("container", l, e, y + .12, y + H, o, -.08, 0); n = round((b - a) / .3)
                for i in range(n):
                    u = a + (i + .5) * (b - a) / n
                    if not any(abs(u - q[0]) < q[1] / 2 + .1 for q in o): kasten("container", u - .07, u + .07, y + .22, y + H - .15, 0, .035)
                for q in o: kasten("schwarz", q[0] - q[1] / 2 - .1, q[0] + q[1] / 2 + .1, q[3], q[3] + .28, .0, .037); [kasten("stahl_grau", c, d, q[2], q[3], 0, .05) for c, d in ((q[0] - q[1] / 2 - .06, q[0] - q[1] / 2), (q[0] + q[1] / 2, q[0] + q[1] / 2 + .06))]
        for u in R_[:2]:
            for v in R_[2:]: kasten("stahl_grau", u - .07, u + .07, y, y + H, v - .07, v + .07)
        kasten("stahl_grau", R_[0], R_[1], y, y + .12, R_[2], R_[3]); kasten("stahl_grau", R_[0], R_[1], y + H - .06, y + H, R_[2], R_[3])
    box(r.BRAND, .02, dict(W=[((z0 + z1) / 2, .95, .12, 2.1)], O=[((z0 + z1) / 2, .95, .12, 2.1)], S=[(x0 + 9.3, 1.2, .95, 2.0)], N=[(x0 + 3.2, 1.2, .95, 2.0), (x0 + 9, .95, .12, 2.1)]))
    box(oben, .02 + H, dict(W=[((z0 + z1) / 2, .95, .12, 2.1)], S=[(oben[0] + 1.5, 1.2, .95, 2.0), (oben[0] + 4.4, 1.2, .95, 2.0)], N=[(oben[0] + 3, 1.2, .95, 2.0)]))
    for x, y in ((x0 + 9.3, .6), (x0 + 3.4, .14), (oben[0] + 1.5, H + .6)): kasten("stahl_grau", x - .7, x + .7, y if y > .2 else .14, y + .05, z0 + .7, z0 + 1.5); setze("Flamme", x, y + .05, (z0 + z1) / 2 + (.35 if y > .2 else 0))
    # Treppe und Umwehrung auf dem unteren Container
    n = 13; a, e = x0 + 1.0, x0 + 1.0 + 13 * .27; t = (.02 + H) / n
    for i in range(n): kasten("stahl_grau", a + i * .27, a + (i + 1) * .27, (i + 1) * t - .05, (i + 1) * t, z1 + .08, z1 + 1.0)
    for d in (.1, .98): stab("stahl_grau", (a, .1, z1 + d), (e, H, z1 + d), .06, .2)
    stab("fahrzeug_gelb", (a, 1.1, z1 + .98), (e, H + 1.02, z1 + .98), .05); kasten("stahl_grau", e, e + 1.1, H - .04, H + .02, z1, z1 + 1.0); stab("stahl_grau", (e + 1.05, 0, z1 + .95), (e + 1.05, H, z1 + .95), .08)
    y = H + .02; L = [((e, z1 + 1.0), (e + 1.1, z1 + 1.0)), ((e + 1.1, z1 + 1.0), (e + 1.1, z1)), ((e + 1.1, z1), (oben[0], z1)), ((x0, z1), (e, z1)), ((x0, z0), (x0, z1)), ((x0, z0), (oben[0], z0))]
    for (p, q), (u, v) in L: [stab("fahrzeug_gelb", (p, y + h, q), (u, y + h, v), .045) for h in (.55, 1.05)]; [stab("fahrzeug_gelb", (c, y, d), (c, y + 1.05, d), .05) for c, d in ((p, q), (u, v))]
    kasten("fahrzeug_gelb", x1 - 2.4, x1 - 1.6, 0, 1.5, z1 + .15, z1 + .55); kasten("schwarz", x1 - 2.25, x1 - 1.75, 1.0, 1.3, z1 + .55, z1 + .56); kasten("stahl_grau", x0 - .2, x1 + .2, .0, .02, z0 - .35, z0 - .15)       # Gasschrank mit Not-Aus, Rinne für das Löschwasser
    setze("Mensch hemd", x1 - 2.0, .02, z1 + 1.3, 180); [setze("Mensch einsatz", x0 - q, .02, (z0 + z1) / 2 + d, 90) for q, d in ((1.0, .1), (1.9, -.3))]; setze("Mensch einsatz", x0 + 5.2, H + .02, (z0 + z1) / 2, 90); stab("schlauch", (x0 - 1, 1.0, (z0 + z1) / 2), (x0 - 3.2, .06, z1 + 1.5), .07)


# ---------------------------------------------------------------- Müllplatz, Abscheider, Ladesäulen, Solar
def muellplatz():
    x0, x1, z0, z1 = r.MUELL
    with gruppe("Umgebung"):
        for a, b, f, w in ((x0, x1, z0, "x"), (x0, x1, z1, "x"), (z0, z1, x1, "z")):
            with (lage(0, f, 0) if w == "x" else lage(f, 0, -90)): kasten(Z, a, b, 0, 1.9, -.12, .12); kasten(K, a - .12, b + .12, 1.9, 2.05, -.2, .2); n = round((b - a) / 3.4); [kasten(K, a + i * (b - a) / n - .2, a + i * (b - a) / n + .2, 0, 2.2, -.2, .2) for i in range(n + 1)]
        for i, f in enumerate(("grau", "grau", "blau", "blau")): setze("Müll " + f, x1 - 1.0, 0, z0 + .95 + i * 1.5, -90)
        for i in range(2): setze("Müll gelb", x0 + 7.4 + i * 1.6, 0, z0 + .8)       # dicht verschlossen, für belastetes Material
        setze("Mulde", x0 + 8.3, 0, z1 - 1.25)


def technik():
    muellplatz()
    with gruppe("Umgebung"):
        [setze("Schachtdeckel", x, 0, z) for x, z in r.ABSCHEIDER]; x = RECHTS[0] - .35
        for _, z in r.RECHTS_TORE[2:]: kasten("stahl_grau", x - .12, x + .12, 0, .012, z - 2.2, z + 2.2)
        for x, z in r.LADESAEULEN: setze("Ladesäule", x, 0, z); [kasten("licht_gruen", x + s * 1.25 - .35, x + s * 1.25 + .35, 0, .012, z + v - .07, z + v + .07) for s in (-1, 1) for v in (-1.5 if z == -76.1 else 1.5 if z < -90 else .3,)]
        kasten("gehweg", 74.5, r.GRUND[1] - .5, 0, .035, -60.4, -58.9); kasten("gehweg", 83.2, 84.8, 0, .035, -75.9, -60.4); kasten("gehweg", 64.6, 84.8, 0, .035, -76.1, -74.3); kasten("gehweg", 64.6, UEBHAUS[0] - .1, 0, .035, r.UH_TUER - 1.5, -74.3)      # Weg zum Übungshaus


def solar():
    """Module liegen auf den flachen Dachteilen hinter dem Schiefer, in der Neigung des Daches."""
    with gruppe("Dach"):
        for R_, s, h, reihen, n, a, b, t, _ in r.SOLARFELDER:
            i = (R_[0] + 1.75, R_[1] - 1.75, R_[2] + 1.75, R_[3] - 1.75); y = HALLE_H + 1.1 + h; l = math.hypot(t, 1)
            with seite(i, s):
                for k in range(reihen):
                    q = [.25 + k * 1.16, .25 + k * 1.16 + 1.13]; p = [(y + .1 + v / l, -v * t / l) for v in q]; prof = [p[0], p[1], (p[1][0] + .05, p[1][1]), (p[0][0] + .05, p[0][1])]
                    for j in range(n): u = a + (b - a - n * 1.78) / 2 + j * 1.78; laengs("solar", prof, u, u + 1.76); m = [(c + .052, d) for c, d in p]; stab("alu_dunkel", (u + .88, *m[0]), (u + .88, *m[1]), .02)
