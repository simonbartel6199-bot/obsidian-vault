"""Alarmflügel der Freiwilligen Feuerwehr, Übungsturm im Hof, Alarmparkplatz, Rutschstangen und Abgasabsaugung."""
import math

import raeume as r, schmuck
from bauteile import *
from raeume import ALARM, EG, TRAUFE, UETURM, WAND

K, Z = "kalkstein", "backstein"


# ---------------------------------------------------------------- Alarmflügel
def alarmfluegel():
    x0, x1, z0, z1 = ALARM; m = (x0 + x1) / 2; R_ = ALARM
    def band(a, b): kasten(K, a, b, EG - .5, EG - .2, -.01, .2); kasten(K, a, b, EG - .2, EG, -.01, .34); schmuck.maeander(a, b, EG - .5, .2)
    with seite(R_, "S"):
        P = (m, 2.6, 0, 2.9, 1.3); o = [P] + [(m + q * 3.15, 1.4, 1.1, 3.7, .35) for q in (-1, 1)]; wand(K, x0, x1, 0, EG, o, n=14); quaderung(K, x0, x1, .5, EG - .55, o, rand=.3); [kasten("granit", *sorted((m + q * 1.3, m + q * 4.5)), 0, .5, -.01, .12) for q in (-1, 1)]; [setze("Fenster EG", m + q * 3.15) for q in (-1, 1)]
        gewaende(K, P, .38, .18, 15, True); schlussstein(K, m, 4.15, .7, .6, .42, False); setze("Löwe", m, 4.58, .3, sx=.85); fensterglas((m, 2.6, 2.3, 2.9, 1.3), 6, 1, -.3)
        for q in (-1, 1): kasten("rot", m + q * .02, m + q * 1.28, 0, 2.28, -.4, -.33); kasten("glas_warm", m + q * .2, m + q * 1.1, .9, 2.05, -.42, -.31); kasten("gold", m + q * .08, m + q * .12, .95, 1.35, -.33, -.27); setze("Wandlaterne", m + q * 2.0, 2.5, .08)
        kasten(K, m - 4.1, m + 4.1, 5.1, 5.85, -.01, .15); kasten(K, m - 4.2, m + 4.2, 5.85, 5.95, -.01, .22); schrift("bronze", "FREIWILLIGE FEUERWEHR", m, 5.3, .34, .17); band(x0, x1)
        oe = [(m + q * 1.25, 1.15, EG + .75, EG + 3.6, 0) for q in (-1, 1)]; wand(Z, x0, x1, EG, TRAUFE, oe); setze("Fensterpaar", m, EG); setze("Trophäe", m, EG + 2.25); [(setze("Trophäe", m + q * 3.0, EG + 2.3, sx=1.0), pilaster(K, m + q * 4.02, EG, TRAUFE)) for q in (-1, 1)]
    with seite(R_, "N"):
        M = -m; o = [(M + q * 2.4, 1.4, 1.1, 3.7, .35) for q in (-1, 1)]; wand(K, -x1, -x0, 0, EG, o); quaderung(K, -x1, -x0, .5, EG - .55, o, rand=.28); kasten("granit", -x1, -x0, 0, .5, -.01, .12); [setze("Fenster EG", u) for u, *_ in o]; band(-x1, -x0)
        oe = [(M + q * 1.25, 1.15, EG + .75, EG + 3.6, 0) for q in (-1, 1)]; wand(Z, -x1, -x0, EG, TRAUFE, oe); setze("Fensterpaar schlicht", M, EG); setze("Trophäe", M, EG + 2.25); [(setze("Trophäe", M + q * 3.0, EG + 2.3), pilaster(K, M + q * 4.02, EG, TRAUFE)) for q in (-1, 1)]
    with seite(R_, "O"):                     # vorn steht der Schlauchturm davor
        a, b = -z1 + WAND, -z0 - WAND; o = [(u, 1.4, 1.1, 3.7, .35) for u in (11.9, 15.9)]; wand(K, a, b, 0, EG, o); [setze("Fenster EG", u) for u, *_ in o]; quaderung(K, 9.7, b, .5, EG - .55, o, rand=.28); kasten("granit", 9.7, b, 0, .5, -.01, .12); band(9.7, b)
        oe = [(6.55, 1.4, EG, EG + 2.3, 0)] + [(13.9 + q * 1.25, 1.15, EG + .75, EG + 3.6, 0) for q in (-1, 1)]; wand(Z, a, b, EG, TRAUFE, oe); setze("Fensterpaar schlicht", 13.9, EG); setze("Trophäe", 13.9, EG + 2.25); pilaster(K, 17.6, EG, TRAUFE); pilaster(K, 10.3, EG, TRAUFE)
    kranzgesims(R_, TRAUFE, ohne="WO"); kranzgesims((x0, x1, z0, -9.6), TRAUFE, ohne="SNW")
    with gruppe("Dach"): kasten("decke", x0, x1, TRAUFE - .3, TRAUFE, z0 + .1, z1 - .1); balustrade(R_, TRAUFE + 1.35, .35, "WO", feld=2.1); mansarde((x0 + .3, x1 - .3, z0 + .9, z1 - .9), TRAUFE + 1.3, 3.0, 1.5, .8); [s_ for s_ in "SN" if gaube(s_, R_, m)]


def gaube(s, R_, m):
    with seite(R_, s): setze("Gaube", u_von(s, m), TRAUFE + 1.5, -1.45)


# ---------------------------------------------------------------- Übungsturm
def uebungsturm():
    """Treppenturm zum Hochlaufen und Anleitern: acht Ebenen, Brüstungen auf 3,5, 7 und 12 m nach DIN 14092-3, oben 22,6 m für die Drehleiter."""
    x0, x1, z0, z1 = UETURM; I = .4; L = [0.0] + r.UT_EBENEN; oben = 25.3; px = (x0 + I + 37.3) / 2
    for s in "SNWO":
        a, b = spanne(UETURM, s); l, e = (a, b) if s in "SN" else (a + I, b - I)
        with seite(UETURM, s):
            for i, y in enumerate(L):
                y1 = (L + [oben])[i + 1]; hoch = y1 - y > 3; k, st = (y + 2.35, .5) if hoch else (y + 1.95, .2); br = y + (1.1 if y > 11.5 else r.UT_BRUESTUNG)
                lage_ = {"W": (-46.5, -43.5), "S": (px,), "N": (px,), "O": (-45.0,)}[s]
                if i == 0: o = [(u_von(s, px), 1.5, 0, 2.1, 0)] if s == "S" else []
                elif i == len(L) - 1: w = 1.9 if s in "WO" else 2.0; o = [(u_von(s, v), w, br, 23.7, w / 2 * .8) for v in ((-46.35, -43.65) if s in "WO" else (px, 38.5))]
                else: o = [(u_von(s, v), 1.3 if s != "O" else .9, br, k, st) for v in lage_]
                wand(K if i in (0, 7) else Z, l, e, y, y1, o, -I, 0, 9)
                for q in o:
                    gewaende(K, q, .2, .1, 8, True)
                    if i: kasten(K, q[0] - q[1] / 2 - .22, q[0] + q[1] / 2 + .22, q[2] - .2, q[2] - .06, -.01, .14); kasten("holz", q[0] - q[1] / 2, q[0] + q[1] / 2, q[2] - .06, q[2] + .03, -.42, .12)   # gerundete Holzbohle, hier liegen Leiter und Leine auf
                if i == 0: quaderung(K, a, b, .5, 2.4, o, rand=.28); g = [a] + [v for q in o for v in (q[0] - q[1] / 2, q[0] + q[1] / 2)] + [b]; [kasten("granit", p, q, 0, .5, -.01, .12) for p, q in zip(g[::2], g[1::2])]
            ecksteine(a, 1, 2.9, 21.0); ecksteine(b, -1, 2.9, 21.0)
            m = (a + b) / 2; setze("Trophäe", m, 16.9, 0, sx=1.1) if s == "W" else None; [setze("Girlande", m + q * 1.8, 21.2, .05) for q in (-1, 1)]; s == "W" and setze("Löwe", m, 21.0, .05, sx=.9); s == "W" and setze("Zwickel", m, 9.75, 0, sx=1.2)
            if s == "W":
                for y, t in ((7, "7"), (12, "12")): [(kasten("rot", v - .33, v + .33, y - .85, y - .3, 0, .07), schrift("gold", t, v, y - .77, .38, .09)) for v in (-46.5, -43.5)]
                for y in (7, 12):                # zwei Anschlagpunkte je Übungsebene
                    for v in (-45.35, -44.65): kasten("stahl", v - .09, v + .09, y + 1.05, y + 1.23, 0, .05); stab("fahrzeug_gelb", (v, y + 1.1, .1), (v, y + 1.2, .1), .1)
    for y, h, d in ((2.5, .3, .22), (10.6, .35, .3), (21.0, .45, .35)): ring(K, UETURM, y, y + h, d, .05)
    kranzgesims(UETURM, oben, hoch=1.05)
    with gruppe("Dach"): i = mansarde((x0 + .2, x1 - .2, z0 + .2, z1 - .2), oben + 1.0, 2.1, 1.1, .8)
    with gruppe("Dach"):
        for x in (x0 + .25, x1 - .25):
            for z in (z0 + .25, z1 - .25):
                with lage(x, z): setze("Vase", 0, oben + 1.05, 0)
    with gruppe("Innen"):
        xi, zi0, zi1 = x0 + I, z0 + I, z1 - I; xs, zp = 37.35, zi1 - 1.55; f = "stahl_grau"; g = .29
        for i, (y, y1) in enumerate(zip(L, L[1:])):
            n = round((y1 - y) / .1775 / 2); h = (y1 - y) / (2 * n); ze = zp - (n - 1) * g; ym = y + n * h
            kasten("decke", xi, xs, y1 - .18, y1, zi0, zi1); kasten("decke", xs, x1 - I, y1 - .18, y1, zp, zi1); kasten("decke", xs, x1 - I, ym - .15, ym, zi0, ze)      # Ebene, Austritt, Zwischenpodest
            for k in range(n - 1): kasten(f, 38.75, 39.98, y + (k + 1) * h - .05, y + (k + 1) * h, zp - k * g - g, zp - k * g); kasten(f, 37.45, 38.68, ym + (k + 1) * h - .05, ym + (k + 1) * h, ze + k * g, ze + k * g + g)
            for u, ya, yb, za, zb in ((38.72, y, ym, zp, ze), (38.71, ym, y1, ze, zp)):
                stab("fahrzeug_gelb", (u, ya + 1.0, za), (u, yb + 1.0, zb), .05); stab(f, (u, ya + .1, za), (u, yb + .1, zb), .05, .22); [stab(f, (u, ya + (yb - ya) * t, za + (zb - za) * t), (u, ya + (yb - ya) * t + 1.0, za + (zb - za) * t), .035) for t in (0, .5, 1)]
            stab("fahrzeug_gelb", (xs, y1 + 1.0, zi0), (xs, y1 + 1.0, zp), .05); stab(f, (xs, y1 + .5, zi0), (xs, y1 + .5, zp), .035); [stab(f, (xs, y1, z), (xs, y1 + 1.0, z), .04) for z in (zi0 + .1, (zi0 + zp) / 2, zp)]
    with gruppe("Bau"):                       # zwei Träger für die Abseilübung
        for z in (-46.35, -43.65): kasten("stahl_grau", x0 - 1.1, x0 + 2.5, 24.75, 24.95, z - .08, z + .08); dreh("fahrzeug_gelb", [(.08, 24.5), (.14, 24.6), (.08, 24.74)], x0 - .9, z, 8)
    with gruppe("Umgebung"):
        kasten("fallschutz", x0 - 3.2, x0, .012, .03, z0 - .8, z1 + .8); kasten("fallschutz", x0, px + 2, .0, .03, z1, z1 + 2.2); stab("schlauch", (x0 - .9, 24.5, -43.65), (x0 - .9, 6.2, -43.65), .035)
    with gruppe("Leute"):
        steigleiter(x0 - .05, -46.5, 7, 8.05); steigleiter(x0 - .05, -43.5, 12, 13.0, 2)
        for x, y, z, w in ((31.9, 4.0, -46.5, 90), (34.6, 6.02, -46.5, -90), (34.5, 11.02, -43.5, -90), (34.7, 21.52, -44.4, -90), (34.9, 21.52, -46.2, -90), (30.0, .03, -47.3, 90), (28.4, .03, -42.6, 90), (35.2, .03, -40.4, 180), (36.3, .03, -39.6, 180)): setze("Mensch einsatz", x, y, z, w)
        setze("Mensch einsatz", 39.3, 8.5 + .9, -45.0, 180)


def steigleiter(x, z, y, oben, teile=1):
    """Leiter in 70° an der Brüstung auf Höhe y, oben ragt sie einen Meter darüber."""
    c = 1 / math.tan(math.radians(70)); p = lambda h: x - (y - h) * c
    for s in (-1, 1): stab("alu", (p(.02), .02, z + s * .22), (p(oben), oben, z + s * .22), .07)
    if teile > 1: [stab("fahrzeug_rot", (p(.02) - .1, .02, z + s * .29), (p(y * .55) - .1, y * .55, z + s * .29), .07) for s in (-1, 1)]
    for i in range(int(oben / .28)): h = .25 + i * .28; h < oben and stab("alu", (p(h), h, z - .22), (p(h), h, z + .22), .035)


# ---------------------------------------------------------------- Rutschstangen
def rutschstangen():
    """Stange, Schacht mit Glaswänden und zwei Türen im Obergeschoss, gefederte Matte und Warnkreis in der Halle."""
    y = EG + .02
    for i, (x, z) in enumerate(r.STANGEN):
        dreh("gold", [(.045, .14), (.045, EG + 3.7)], x, z, 12); dreh("rot", [(.85, .02), (.85, .12), (.72, .2)], x, z, 20); dreh("gummi", [(.6, .19), (.6, .23), (.5, .24)], x, z, 18); dreh("rot", [(.66, EG - .62), (.58, EG - .36)], x, z, 16)
        for k in range(20): a, b = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20; prisma_(("linie_gelb", "schwarz")[k % 2], x, z, a, b, 1.0, 1.18)
        for k in range(8):                    # Achteck aus Glas; die Türen liegen zur Raumtür hin
            a, b = (math.pi / 8 + math.pi / 4 * k for k in (k, k + 1)); P, Q = (x + .82 * math.cos(a), z + .82 * math.sin(a)), (x + .82 * math.cos(b), z + .82 * math.sin(b)); tuer = k == 1
            stab("rot", (P[0], y, P[1]), (P[0], y + 2.5, P[1]), .07); stab("rot", (P[0], y + 2.5, P[1]), (Q[0], y + 2.5, Q[1]), .07)
            if not tuer: stab("glas_hell", ((P[0] + Q[0]) / 2, y + .05, (P[1] + Q[1]) / 2), ((P[0] + Q[0]) / 2, y + 2.45, (P[1] + Q[1]) / 2), .55 if abs(math.cos((a + b) / 2)) < .9 else .03, .03 if abs(math.cos((a + b) / 2)) < .9 else .55) if k % 2 else None; stab("rot", (P[0], y + 1.05, P[1]), (Q[0], y + 1.05, Q[1]), .05)
        if i == 1: setze("Mensch einsatz", x + .2, 2.9, z, -90)


def prisma_(f, x, z, a, b, r0, r1): saeulig(f, [(x + r0 * math.cos(a), z + r0 * math.sin(a)), (x + r1 * math.cos(a), z + r1 * math.sin(a)), (x + r1 * math.cos(b), z + r1 * math.sin(b)), (x + r0 * math.cos(b), z + r0 * math.sin(b))], .021, .035)


def absaugung():
    """Mitlaufende Abgasabsaugung: Schiene über jedem Stellplatz, Schlauch am Auspuff."""
    def platz(x, vorn, l, y, tief):
        kasten("alu", x + 1.36, x + 1.5, y, y + .16, vorn - tief, vorn - .4); z = vorn - l + .9; kasten("rot", x + 1.28, x + 1.58, y - .25, y, z - .2, z + .2); stab("fahrzeug_gelb", (x + 1.43, y - .2, z), (x + 1.43, .75, z - .25), .15); stab("fahrzeug_gelb", (x + 1.43, .78, z - .25), (x + .95, .5, z - .1), .17)
    for x, t in zip(r.HAUPT_TORE, r.VORN): platz(x, -1.0, r.TYP[t][0], 5.3, 13.2)
    for i, x in enumerate(r.HINTEN_TORE): platz(x, -67.0, r.TYP[r.HINTEN_VORN[i]][0], 6.3, 12.5); platz(x, -67.5 - 12.5, r.TYP[r.HINTEN_REIHE2[i]][0], 6.3, 12.5)


# ---------------------------------------------------------------- Alarmparkplatz
def alarmplatz(zufall):
    a, b, c, d = r.ALARMPLATZ; n = round((d - c) / 2.5)
    kasten("asphalt", a - .2, r.GRUND[1] - .6, .0, .008, c - 1.5, 14.0); kasten("gehweg", r.RECHTS[1], a - .2, 0, .03, c, -.4); kasten("gehweg", 41.3, 75.3, 0, .03, -.9, 1.3)
    for z in range(-54, 0, 9): [kasten("linie", 83.95, 84.05, .008, .015, z, z + 1.6)]
    for x in (a, b - 5.5):
        for i in range(n + 1): kasten("linie", x, x + 5.5, .008, .016, c + i * 2.5 - .05, c + i * 2.5 + .05)
        for i in range(n): zufall.random() < .3 and setze("PKW " + zufall.choice("abc"), x + 2.75, .008, c + (i + .5) * 2.5, 90 if x > a else -90)
    a, b, c, d = r.ALARM_VORN; n = round((b - a) / 2.5)
    for i in range(n + 1): kasten("linie", a + i * 2.5 - .05, a + i * 2.5 + .05, .005, .014, c, d)
    for i in range(n): zufall.random() < .45 and setze("PKW " + zufall.choice("abc"), a + (i + .5) * 2.5, .0, (c + d) / 2, 180)
    a, b, c, d = r.BARRIEREFREI; [kasten("linie", *q) for q in ((a, a + .1, .005, .014, c, d), (b - .1, b, .005, .014, c, d), (a, b, .005, .014, c, c + .1))]; kasten("stoff_blau", a + .9, b - .9, .005, .012, c + 1.6, c + 3.3); kasten("linie", a + 1.5, b - 1.5, .012, .016, c + 2.0, c + 2.9)
    for i in range(7): x = 41.9 + i * .8 + (2.9 if i > 3 else 0); stab("stahl", (x, 0, 2.0), (x, .8, 2.0), .05); stab("stahl", (x, .8, 2.0), (x, .8, 2.8), .05); stab("stahl", (x, 0, 2.8), (x, .8, 2.8), .05)
