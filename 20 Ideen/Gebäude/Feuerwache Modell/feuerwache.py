#!/usr/bin/env python3
"""Feuerwache im Beaux-Arts-Stil nach New Yorker Vorbildern, mit Übungshof, Übungsturm und vier Gebäuden.

Dieses Skript ist die Quelle der Wache. Es braucht nur Python 3, keine Pakete.
    python3 feuerwache.py            baut Feuerwache.glb, die Pläne und Feuerwache_3D.html
    python3 feuerwache.py --pruefen  rechnet Stellplätze, Räume, Türen, Alarmwege, Fahrwege und Türme nach

raeume.py: Maße, Räume, Türen, Fahrzeuge. bauteile.py: Wände, Bögen, Dächer. schmuck.py: Girlanden, Löwen, Figuren. anbau.py: Alarmflügel, Übungsturm, Rutschstangen, Alarmparkplatz. hof.py: Falttore, Ampeln, Tankstelle, Übungshaus, Brandcontainer, Solar, Müllplatz. alarm.py: Bildschirme, Lautsprecher, Alarmlampen, Sirene. fahrzeuge.py: alle Einsatzfahrzeuge und Abrollbehälter. einrichtung.py: Möbel, Menschen, Bäume. plaene.py: Lageplan, Grundrisse, Schnitt. pruefung.py: Nachrechnen.
"""
import base64, gzip, json, math, random, struct, sys
from pathlib import Path

import alarm, anbau, einrichtung, fahrzeuge, hof, raeume as r, schmuck
from bauteile import *
from raeume import EG, TRAUFE, WAND, HAUPT, TURM, RECHTS, LINKS, HINTEN, HALLE_H, KOPF, HAUPT_TORE, HINTEN_TORE, AB_TORE, RECHTS_TORE, TOR, TOR_AB

HIER = Path(__file__).resolve().parent
K, Z = "kalkstein", "backstein"
zufall = random.Random(1898)          # Baujahr der Wache von Engine Company 33

FARBEN = dict(
    kalkstein=(.86, .81, .71), granit=(.55, .54, .53), backstein=(.60, .27, .20), schiefer=(.29, .32, .37), kupfer=(.40, .62, .55), kupfer_dach=(.43, .64, .57), laub_stein=(.80, .74, .62), eisen=(.08, .09, .10), gold=(.80, .62, .25), bronze=(.36, .25, .12), rot=(.62, .08, .07), rot_dunkel=(.47, .05, .05),
    weiss=(.94, .93, .90), glas=(.55, .70, .76, .30), glas_warm=(.33, .42, .48), glas_dunkel=(.12, .17, .21), glas_hell=(.75, .88, .92, .25), licht=(1.0, .93, .76), licht_rot=(.95, .22, .14), putz=(.90, .87, .80), innenwand=(.93, .91, .86), decke=(.88, .87, .83), stahl=(.74, .77, .79), stahl_grau=(.42, .45, .48),
    hallenboden=(.63, .65, .66), stein_boden=(.72, .68, .60), parkett=(.66, .48, .31), fliesen=(.80, .84, .85), gummi=(.24, .28, .31), linie=(.95, .95, .92), linie_gelb=(.93, .74, .15), pflaster=(.58, .55, .50), hof=(.52, .52, .50), asphalt=(.25, .26, .28), gehweg=(.69, .67, .62), uebung=(.45, .47, .47), rasen=(.36, .49, .26), wasser=(.25, .45, .55),
    fahrzeug_rot=(.78, .06, .05), fahrzeug_weiss=(.93, .93, .92), fahrzeug_gelb=(.95, .79, .12), fahrzeug_orange=(.90, .20, .08), warngelb=(.84, .90, .16), scheibe=(.10, .14, .18), scheibenlicht=(.95, .96, .92), blaulicht=(.10, .30, .95), alu=(.76, .78, .80), alu_dunkel=(.55, .57, .60), schwarz=(.09, .10, .11), reifen=(.07, .07, .08), felge=(.72, .73, .75),
    holz=(.62, .44, .27), holz_dunkel=(.30, .19, .12), stoff_weiss=(.93, .93, .91), stoff_blau=(.17, .30, .47), stoff_rot=(.60, .14, .12), leder=(.35, .17, .11), karton=(.72, .57, .38), keramik=(.95, .95, .94), spiegel=(.72, .82, .86), schlauch=(.90, .87, .76), grube=(.10, .10, .11), schirm=(.05, .08, .13), licht_weiss=(.95, .97, 1.0), licht_gelb=(1.0, .82, .25), licht_gruen=(.25, .82, .40), licht_blau=(.18, .42, .80), alarm_rot=(.80, .10, .08), container=(.52, .20, .13), solar=(.07, .11, .22), flamme=(1.0, .42, .08), wrack=(.45, .50, .48), fallschutz=(.62, .27, .20),
    einsatz=(.12, .14, .20), helm=(.90, .88, .62), hemd=(.16, .24, .40), hose=(.13, .15, .20), haut=(.80, .60, .46), stamm=(.33, .25, .18), laub=(.27, .42, .20), laub_hell=(.35, .50, .25), auto_a=(.18, .23, .32), auto_b=(.62, .64, .65), auto_c=(.35, .12, .12))


# ---------------------------------------------------------------- Haupthaus
def tor(u, d=0.0, y=0.0, modul_="Torbogen", nr=None):
    """Bogen mit Oberlicht, darunter das Tor. d: Lage der Wandfläche."""
    setze(modul_, u, y, d)
    with gruppe("Tore"): setze("Tor" if modul_ == "Torbogen" else "Tor schmal", u, y, d)
    if nr is not None:
        b = TOR[1] if modul_ == "Torbogen" else TOR_AB[1]; kasten("rot", u - .42, u + .42, y + b - .62, y + b - .04, d - .3, d - .2); schrift("gold", str(nr), u, y + b - .54, .42, d - .18)


def poller(u, d=.75): setze("Poller", u, 0, d)


def fluegel(seite_, x0, x1, tore, nr0=None, vorn=True):
    """Ein Flügel des Haupthauses, zwei Geschosse: unten Tore im Quadersockel, oben Backstein mit Fensterpaaren."""
    R_ = (x0, x1, HAUPT[2], HAUPT[3]); a, b = spanne(R_, seite_)
    with seite(R_, seite_):
        m = sorted(u_von(seite_, t) for t in tore); o = [(u, TOR[0], 0, TOR[1], .7) for u in m]
        wand(K, a, b, 0, EG, o, -WAND, 0, 11); quaderung(K, a, b, .5, EG - .55, o); grenzen = [a] + [q for u in m for q in (u - 2, u + 2)] + [b]
        for p, q in zip(grenzen[::2], grenzen[1::2]): kasten("granit", p, q, 0, .5, -.01, .12)
        for i, u in enumerate(m): tor(u, nr=(nr0 + i if nr0 else None)); [poller(u + s * 2.28, .5) for s in (-1, 1)]
        if vorn: [setze("Wandlaterne", u + 2.5, 3.0, .08) for u in m[:-1]]
        kasten(K, a, b, EG - .5, EG - .2, -.01, .2); kasten(K, a, b, EG - .2, EG, -.01, .34); schmuck.maeander(a, b, EG - .5, .2)
        for u in [u + 2.5 for u in m[:-1]]: setze("Zwickel", u, 5.35, .06)
        oe = [(u + s * 1.25, 1.15, EG + .75, EG + 3.6, 0) for u in m for s in (-1, 1)]; wand(Z, a, b, EG, TRAUFE, oe)
        for u in m: setze("Trophäe", u, EG + 2.25)
        for i, u in enumerate(m): setze("Fensterpaar" if i % 2 == 0 and vorn else "Fensterpaar rund" if vorn else "Fensterpaar schlicht", u, EG)
        for u in [a + .36] + [u + 2.5 for u in m[:-1]] + [b - .36]: pilaster(K, u, EG, TRAUFE)
        for u in [u + 2.5 for u in m[:-1]]: kasten(K, u - .5, u + .5, .5, .8, -.01, .12)


def risalit():
    """Mittelbau mit dem großen Bogen nach dem Vorbild von Engine Company 33."""
    x0, x1, v = -10.0, 10.0, .9; H = 17.2; R_ = (x0, x1, HAUPT[2], HAUPT[3] + v); m = [t for t in HAUPT_TORE if abs(t) < 10]
    with seite(R_, "S"):
        o = [(u, TOR[0], 0, TOR[1], .7) for u in m]; wand(K, x0, x1, 0, EG, o, -WAND - v, 0, 11); quaderung(K, x0, x1, .5, EG - .55, o); g = [x0] + [q for u in m for q in (u - 2, u + 2)] + [x1]
        for p, q in zip(g[::2], g[1::2]): kasten("granit", p, q, 0, .5, -.01, .12)
        for i, u in enumerate(m): tor(u, nr=5 + i); [poller(u + s * 2.28, .5) for s in (-1, 1)]
        for u in (-5, 0, 5): setze("Wandlaterne", u, 3.0, .08)
        kasten(K, x0, x1, EG - .5, EG - .2, -.01, .2); kasten(K, x0, x1, EG - .2, EG, -.01, .34)
        B = (0, 14.0, EG + .3, 10.3, 4.9)
        wand(Z, x0, x1, EG, H, [B], -WAND - v, 0, 26); gewaende(K, B, .75, .22, 26, True); gewaende(K, (0, 14.0, EG + .3, 10.3, 4.9), .28, .38, 26)
        # Kehle im Bogen, Glaswand mit vier Achsen, Brüstungsband und Giebel
        i, a = bogen((0, 13.3, 0, 10.3, 4.6), 26), bogen((0, 14.02, 0, 10.3, 4.9), 26)
        for j in range(26): prisma(K, [i[j], i[j + 1], a[j + 1], a[j]], -.55, -.3)
        for s in (-1, 1): kasten(K, s * 6.65, s * 7.01, EG + .3, 10.3, -.55, -.3)
        G = (0, 13.3, EG + .3, 10.3, 4.6); fensterglas(G, 8, 1, -.85, "glas"); kasten(K, -6.65, 6.65, EG, EG + .3, -1.0, .0)
        for y, h in ((10.1, .75), (EG + .3, .18)): kasten("weiss", -6.65, 6.65, y, y + h, -.95, -.7)
        for u in (-3.33, 0, 3.33): kasten(K, u - .17, u + .17, EG + .3, 10.1, -.95, -.5); kasten(K, u - .25, u + .25, 9.8, 10.1, -.95, -.45)
        for u in (-4.98, -1.67, 1.67, 4.98):
            kasten("weiss", u - 1.45, u + 1.45, 9.1, 9.2, -.93, -.72); prisma("gold", [(u + .28 * math.cos(q), 10.48 + .22 * math.sin(q)) for q in (2 * math.pi * k / 12 for k in range(12))], -.72, -.66)
        prisma(K, [(-3.5, 10.85), (3.5, 10.85), (0, 12.1)], -.9, -.6); [stab(K, (s * 3.6, 10.88, -.55), (0, 12.18, -.55), .2, .4) for s in (-1, 1)]; kartusche(0, 11.35, .32, -.55)
        for h in (11.6, 12.9, 14.1): w = math.sqrt(max(0, ((6.65 ** 2 + 4.6 ** 2) / 9.2) ** 2 - (h - (10.3 + 4.6 - (6.65 ** 2 + 4.6 ** 2) / 9.2)) ** 2)); kasten("weiss", -w, w, h - .04, h + .04, -.93, -.75)
        # Schmuck am großen Bogen: Perlstab außen, Rosetten in der Kehle, Trophäen in den Zwickeln, Zwickelschilder zwischen den Toren
        q = bogen((0, 14.0, EG + .3, 10.3, 4.9), 44, .87); [schmuck.scheibe_("laub_stein", u, y, .13, .0, .16, 7) for u, y in q]; q = bogen((0, 13.66, 0, 10.3, 4.75), 18); [setze("Rosette", u, y, -.3, sx=.85) for u, y in q[1:-1]]
        for s in (-1, 1):
            setze("Trophäe", s * 8.32, 12.2, .0, sx=1.05); setze("Trophäe", s * 8.3, 8.9, .0, sx=.9); ranke = schmuck.ranke; ranke(s * 6.9, 15.75, 1.0, s, .0); setze("Löwe", s * 9.3, EG - 1.0, .07, sx=.9)
            for h in (7.4, 8.4, 9.4): setze("Rosette", s * 6.83, h, -.3, sx=.7)
        for u in (-5, 0, 5): setze("Zwickel", u, 5.35, .06)
        schmuck.maeander(x0, x1, EG - .5, .2)
        # Balkon auf Konsolen
        kasten(K, -7.6, 7.6, EG, EG + .22, 0, 1.15); gitter(-7.5, 7.5, EG + .22, 1.05, 1.0)
        for s in (-1, 1): kasten("eisen", s * 7.5 - .03, s * 7.5 + .03, EG + 1.17, EG + 1.22, .1, 1.08); [kasten("eisen", s * 7.5 - .012, s * 7.5 + .012, EG + .22, EG + 1.2, d, d + .024) for d in (.2, .4, .6, .8)]
        for u in (-7.1, -5, -2.5, 0, 2.5, 5, 7.1): laengs(K, [(EG - 1.0, .0), (EG - .75, .28), (EG - .35, .55), (EG, 1.0), (EG, 0)], u - .19, u + .19)
        kartusche(0, 15.9, 1.02, .42); schlussstein(K, 0, 15.1, .5, 1.1, .6)
        for s in (-1, 1): kartusche(s * 8.35, 15.15, .48, .1, schild=K); pilaster(K, s * 9.3, EG, H, 1.05, .26)
        kasten(K, -9.9, 9.9, H + 1.5, H + 3.0, -.7, -.3)
        wand(K, -9.9, 9.9, H + .2, H + 1.05, (), -.3, .1); schrift("bronze", "FEUERWACHE", 0, H + .22, .54, .13)
    R2 = (x0, x1, HAUPT[2], HAUPT[3] + v)
    for s in "WO":                           # Seiten über den Flügeldächern
        a, b = spanne(R2, s)
        with seite(R2, s): wand(Z, a + WAND, b - WAND - v, EG + 4.6, H, (), -WAND, 0); u = u_von(s, v / 2); kasten(K, *(u - v / 2, u + v / 2), 0, EG + 5.9, -WAND, 0)
    with seite((x0, x1, HAUPT[2], HAUPT[3]), "N"):
        o = [(u, TOR[0], 0, TOR[1], .7) for u in m]; wand(K, x0, x1, 0, EG, o, -WAND, 0, 11); quaderung(K, x0, x1, .5, EG - .55, o); g = [x0] + [q for u in m for q in (u - 2, u + 2)] + [x1]
        for p, q in zip(g[::2], g[1::2]): kasten("granit", p, q, 0, .5, -.01, .12)
        for u in m: tor(u); [poller(u + s * 2.28, .5) for s in (-1, 1)]
        kasten(K, x0, x1, EG - .5, EG - .2, -.01, .2); kasten(K, x0, x1, EG - .2, EG, -.01, .34)
        oe = [(u + s * 1.25, 1.15, EG + .75, EG + 3.6, 0) for u in m for s in (-1, 1)]; wand(Z, x0, x1, EG, TRAUFE + 1.2, oe); wand(Z, x0, x1, TRAUFE + 1.2, H, [(u, 1.6, 13.9, 14.7, .8) for u in m])
        for u in m: setze("Fensterpaar schlicht", u, EG); o = (u, 1.6, 13.9, 14.7, .8); gewaende(K, o, .3, .14, 11, True); fensterglas(o, 2, 1); kasten(K, u - 1.15, u + 1.15, 13.7, 13.9, -.02, .2)
        for u in (-9.4, -5, 0, 5, 9.4): pilaster(K, u, EG, H)
        for u in m: setze("Trophäe", u, EG + 2.25); setze("Girlande", u, 13.3, 0, sx=1.1)
        for u in (-5, 0, 5): setze("Zwickel", u, 5.35, .06)
        schmuck.maeander(x0, x1, EG - .5, .2)
        kasten(K, x0, x1, TRAUFE + .75, TRAUFE + 1.0, -.01, .2)
    kranzgesims(R2, H, hoch=1.5, frei=5.4)
    with gruppe("Dach"):
        kasten("decke", x0 + .1, x1 - .1, H - .3, H, HAUPT[2] + .1, HAUPT[3] + .4); balustrade(R2, H + 1.5, .5, ohne="N")
        with seite(R2, "S"): wand(K, -4.6, 4.6, H + 1.5, H + 2.9, (), -.9, -.15); prisma(K, [(-4.9, H + 2.9), (4.9, H + 2.9), (0, H + 4.5)], -.9, -.1); [stab(K, (s * 5.0, H + 2.95, -.4), (0, H + 4.6, -.4), .26, 1.1) for s in (-1, 1)]; kartusche(0, H + 2.65, .85, -.1); [schmuck.ranke(s * u, H + 1.62, g_, s, -.15) for u, g_ in ((1.05, 1.2), (2.7, .95)) for s in (-1, 1)]; setze("Adler", 0, H + 4.55, -.5)
        for s in (-1, 1): kasten(K, s * 7.9 - .55, s * 7.9 + .55, H + 1.5, H + 2.9, -1.0, .0); kasten(K, s * 7.9 - .65, s * 7.9 + .65, H + 2.78, H + 2.95, -1.1, .1); setze("Löwe", s * 7.9, H + 2.2, 0, sx=.9); setze("Figur", s * 7.9, H + 2.95, -.5, s * 8)
        for s in (-1, 1):
            with lage(s * 4.9, HAUPT[3] + .4, 0, H + 2.9): dreh("kupfer", [(.3, 0), (.14, .2), (.42, .7), (.38, .95), (.12, 1.15), (.2, 1.3), (.03, 1.9)], n=10)
        i = mansarde((x0 + .4, x1 - .4, HAUPT[2] + .3, HAUPT[3] - .4), H + 1.45, 3.9, 1.7, 1.2)
        with lage(0, (HAUPT[2] + HAUPT[3]) / 2, 0, H + 6.4): dreh("eisen", [(.11, 0), (.05, 8.5)], n=8); dreh("gold", [(.05, 8.45), (.17, 8.6), (.17, 8.75), (.04, 8.9)], n=9); setze("Fahne", 0, 6.6, 0)


def kopfbau(x0, x1, s):
    """Kopfbauten: Portal mit Säulen, darüber ein großes Bogenfenster, eigenes hohes Dach. s = −1 links, 1 rechts."""
    v = .5; R_ = (x0, x1, HAUPT[2] - .3, HAUPT[3] + v); m = (x0 + x1) / 2; H = TRAUFE + .9
    portal = s < 0
    with seite(R_, "S"):
        o = [(m, 1.9, 0, 3.0, .95)] + [(m + q * 3.5, 1.4, 1.1, 3.7, .35) for q in (-1, 1)] if portal else [(m + q * 3.4, 1.4, 1.1, 3.7, .35) for q in (-1, 0, 1)]
        wand(K, x0, x1, 0, EG, o, -WAND - v, 0); quaderung(K, x0, x1, .5, EG - .55, o, rand=.28); g = [x0, m - .95, m + .95, x1] if portal else [x0, x1]
        for p, q in zip(g[::2], g[1::2]): kasten("granit", p, q, 0, .5, -.01, .12)
        for q in (-1, 1) if portal else (-1, 0, 1): setze("Fenster EG", m + q * (3.5 if portal else 3.4))
        if portal:
            gewaende(K, o[0], .3, .16, 11, True); schlussstein(K, m, 3.92, .6, .4, .3)
            kasten("holz_dunkel", m - .93, m + .93, 0, 2.5, -.5, -.42); kasten("gold", m - .01, m + .01, .1, 2.4, -.42, -.4); fensterglas((m, 1.9, 2.5, 3.0, .95), 4, 1, -.42, "glas_warm"); [dreh("gold", [(.04, 1.0), (.04, 1.35)], m + q * .12, -.38, 7) for q in (-1, 1)]
            for q in (-1, 1): saeule(K, m + q * 1.62, .55, .5, 4.55, .24); kasten("granit", m + q * 1.62 - .42, m + q * 1.62 + .42, 0, .5, .05, 1.0)
            kasten(K, m - 2.15, m + 2.15, 4.55, 4.95, 0, .95); kasten(K, m - 2.3, m + 2.3, 4.95, 5.12, 0, 1.12); schrift("bronze", "WACHE", m, 4.63, .25, .97); [setze("Wandlaterne", m + q * 2.45, 2.6, .07) for q in (-1, 1)]; kasten("granit", m - 1.9, m + 1.9, 0, .02, .05, 1.6)
        kasten(K, x0, x1, EG - .5, EG - .2, -.01, .2); kasten(K, x0, x1, EG - .2, EG, -.01, .34)
        B = (m, 4.4, EG + .75, EG + 2.9, 2.2); wand(Z, x0, x1, EG, H, [B], -WAND - v, 0, 18); gewaende(K, B, .5, .16, 17, True); fensterglas(B, 4, 2, -.35); schlussstein(K, m, EG + 5.0, .85, .6, .42)
        for q in (-.55, .55): kasten(K, m + q * 2 - .11, m + q * 2 + .11, EG + .75, EG + 2.9, -.5, -.15)
        kasten(K, m - 2.3, m + 2.3, EG + 2.8, EG + 3.0, -.45, -.1); kasten(K, m - 3.0, m + 3.0, EG, EG + .2, 0, .95); gitter(m - 2.9, m + 2.9, EG + .2, .85, .95); [laengs(K, [(EG - .8, 0), (EG - .5, .3), (EG, .8), (EG, 0)], m + q - .15, m + q + .15) for q in (-2.6, -.9, .9, 2.6)]
        kartusche(m, EG + 6.1, .42, .2, schild=K); [(setze("Trophäe", m + q * 3.13, EG + 1.95, 0, sx=.88), schmuck.ranke(m + q * 2.0, EG + 5.2, 1.0, q, 0), setze("Löwe", m + q * 5.0, EG - 1.0, .07, sx=.8)) for q in (-1, 1)]; schmuck.maeander(x0, x1, EG - .5, .2)
        for q in (-1, 1): ecksteine(m + q * (x1 - x0) / 2, -q, EG, H); pilaster(K, m + q * 3.9, EG, H, .7)
    with seite(R_, "N"):
        M = u_von("N", m); o = [(M + q * 3.4, 1.4, 1.1, 3.7, .35) for q in (-1, 0, 1)]; wand(K, -x1, -x0, 0, EG, o, -WAND - .3, 0); quaderung(K, -x1, -x0, .5, EG - .55, o, rand=.28); kasten("granit", -x1, -x0, 0, .5, -.01, .12); [setze("Fenster EG", M + q * 3.4) for q in (-1, 0, 1)]
        kasten(K, -x1, -x0, EG - .5, EG - .2, -.01, .2); kasten(K, -x1, -x0, EG - .2, EG, -.01, .34); oe = [(M + q * 2.5 + p * 1.25, 1.15, EG + .75, EG + 3.6, 0) for q in (-1, 1) for p in (-1, 1)]; wand(Z, -x1, -x0, EG, H, oe, -WAND - .3, 0); [setze("Fensterpaar schlicht", M + q * 2.5, EG) for q in (-1, 1)]; [ecksteine(M + q * (x1 - x0) / 2, -q, EG, H) for q in (-1, 1)]; pilaster(K, M, EG, H); [setze("Trophäe", M + p * 2.5, EG + 2.25) for p in (-1, 1)]; schmuck.maeander(-x1, -x0, EG - .5, .2)
    q = "W" if s < 0 else "O"; a, b = spanne(R_, q); a += WAND + (.3 if s > 0 else .3); b -= WAND + v
    with seite(R_, q):
        if s < 0:
            o = [(u, 1.4, 1.1, 3.7, .35) for u in (-15.8, -4)]; wand(K, a, b, 0, EG, o); quaderung(K, a, b, .5, EG - .55, o, rand=.28); kasten("granit", a, b, 0, .5, -.01, .12); [setze("Fenster EG", u) for u in (-15.8, -4)]; oe = [(u + p * 1.25, 1.15, EG + .75, EG + 3.6, 0) for u in (-15.9, -10, -4.1) for p in (-1, 1)]; wand(Z, a, b, EG, H, oe); [setze("Fensterpaar", u, EG) for u in (-15.9, -10, -4.1)]; [pilaster(K, u, EG, H) for u in (-13, -7)]
            kasten(K, a, b, EG - .5, EG - .2, -.01, .2); kasten(K, a, b, EG - .2, EG, -.01, .34); schmuck.maeander(a, b, EG - .5, .2); [ecksteine(e, p, EG, H) for e, p in ((a - WAND - .3, 1), (b + WAND + v, -1))]; [setze("Trophäe", u, EG + 2.25) for u in (-15.9, -10, -4.1)]
        else:                                 # hier schließt der Alarmflügel an: nur Türen
            wand(Z, a, b, 0, EG, [(-z, br, 0, 2.3, 0) for g, x, z, w, br in r.T if g == 0 and x == 41]); wand(Z, a, b, EG, H, [(-z, br, EG, EG + 2.3, 0) for g, x, z, w, br in r.T if g == 1 and x == 41]); ecksteine(a - WAND - .3, 1, EG, H); ecksteine(b + WAND + v, -1, EG, H)
    p = "O" if s < 0 else "W"; a, b = spanne(R_, p)
    with seite(R_, p): wand(Z, a + WAND + .3, b - WAND - .3, EG + 4.4, H, (), -WAND, 0)       # über dem Flügel
    kranzgesims(R_, H, hoch=1.35)
    with gruppe("Dach"):
        kasten("decke", x0 + .1, x1 - .1, H - .3, H, R_[2] + .1, R_[3] - .1); i = mansarde((x0 + .25, x1 - .25, R_[2] + .25, R_[3] - .25), H + 1.3, 5.0, 2.0, 1.3)
        for q, l in (("S", (m,)), ("N", (u_von("N", m),)), ("W" if s < 0 else "O", (-14.5, -9.6, -4.7) if s < 0 else (14.5, 9.6, 4.7))):
            with seite(R_, q): [setze("Gaube", u, H + 1.5, -.75) for u in l]
        for x in (i[0] + .2, i[1] - .2):
            for z in (i[2] + .2, i[3] - .2):
                with lage(x, z, 0, H + 6.4): dreh("kupfer", [(.2, 0), (.1, .15), (.26, .45), (.1, .8), (.02, 1.4)], n=8)


def haupthaus():
    fluegel("S", -30, -10, [t for t in HAUPT_TORE if t < -10], 1); fluegel("S", 10, 30, [t for t in HAUPT_TORE if t > 10], 9)
    fluegel("N", -30, -10, [t for t in HAUPT_TORE if t < -10], vorn=False); fluegel("N", 10, 30, [t for t in HAUPT_TORE if t > 10], vorn=False)
    risalit(); kopfbau(HAUPT[0], -30.0, -1); kopfbau(30.0, HAUPT[1], 1)
    for x0, x1 in ((-30, -10), (10, 30)):
        R_ = (x0, x1, HAUPT[2], HAUPT[3]); kranzgesims(R_, TRAUFE, ohne="WO")
        with gruppe("Dach"):
            kasten("decke", x0, x1, TRAUFE - .3, TRAUFE, HAUPT[2] + .1, HAUPT[3] - .1); balustrade(R_, TRAUFE + 1.35, .35, "WO"); mansarde((x0 - .5, x1 + .5, HAUPT[2] + .9, HAUPT[3] - .9), TRAUFE + 1.3, 3.2, 1.5, 1.0)
            for s in "SN":
                with seite(R_, s): [setze("Gaube", u_von(s, (x0 + x1) / 2 + q), TRAUFE + 1.5, -1.45) for q in (-7.5, -2.5, 2.5, 7.5)]
            for x in ((x0 + x1) / 2 - 5, (x0 + x1) / 2 + 5): kasten(Z, x - .5, x + .5, TRAUFE + 4, TRAUFE + 7.2, -12.4, -11); kasten(K, x - .62, x + .62, TRAUFE + 7.2, TRAUFE + 7.45, -12.52, -10.88)


# ---------------------------------------------------------------- Schlauchturm
def turm():
    x0, x1, z0, z1 = TURM; mx, mz = (x0 + x1) / 2, (z0 + z1) / 2; H1, H2 = 12.4, 24.6
    for s in "SNOW":
        a, b = spanne(TURM, s); m = (a + b) / 2; l, e = (a, b) if s in "SN" else (a + WAND, b - WAND)
        with seite(TURM, s):
            tuer = {"S": [(m, 1.9, 0, 3.0, .95)], "N": [(m, 2.4, 0, 3.0, .5)], "W": [], "O": [(u_von(s, -5), 1.6, 0, 2.3, 0)]}[s]; ob = [(u_von(s, -6.55), 1.4, EG, EG + 2.3, 0)] if s == "W" else [(m, 1.6, EG + 1.2, EG + 3.4, .8)] if s in "SN" else []
            wand(K, l, e, 0, EG, tuer); wand(K, l, e, EG, H1, ob)
            if s in "SN":
                o = tuer[0]; quaderung(K, a, b, .5, EG - .5, tuer, rand=.3); [kasten("granit", *q, 0, .5, -.01, .12) for q in ((a, m - o[1] / 2), (m + o[1] / 2, b))]; gewaende(K, o, .34, .16, 11, True); schlussstein(K, m, o[3] + o[4] - .03, .65, .42, .3); kasten("holz_dunkel", m - o[1] / 2, m + o[1] / 2, 0, 2.6, -.4, -.33); fensterglas((m, o[1], 2.6, 3.0, o[4]), 4, 1, -.33)
                quaderung(K, a, b, EG + .3, H1 - .4, ob, rand=.34); gewaende(K, ob[0], .34, .16, 11, True); fensterglas(ob[0], 2, 3); kasten(K, m - 1.3, m + 1.3, EG + 1.0, EG + 1.2, -.02, .25)
                kartusche(m, 5.15, .5, .12) if s == "S" else None
            else: quaderung(K, a, b, EG + .3, H1 - .4, (), rand=.34)
            # Schaft: Backstein in Ecklisenen aus Kalkstein, hohe Schlitzfenster im Blendbogen
            sch = [(m + q * 1.75, .8, 14.2, 19.2, .4) for q in (-1, 0, 1)]; wand(Z, l, e, H1, H2, sch)
            for q in sch: gewaende(K, q, .2, .12, 9); kasten("eisen", q[0] - .4, q[0] + .4, 14.2, 19.3, -.36, -.33); [kasten("weiss", q[0] - .4, q[0] + .4, 14.3 + i * .35, 14.36 + i * .35, -.33, -.2) for i in range(14)]; kasten(K, q[0] - .65, q[0] + .65, 14.0, 14.2, -.02, .22)
            ecksteine(a, 1, H1 + .5, H2 - .6); ecksteine(b, -1, H1 + .5, H2 - .6)
            for q in (-1, 1): pilaster(K, m + q * 3.05, H1 + .5, H2 - .5, .62, .22)
            B = (m, 5.0, H1 + 1.2, 21.1, 2.4); i, g = bogen(B, 16), bogen(B, 16, .3)
            for j in range(16): prisma(K, [i[j], i[j + 1], g[j + 1], g[j]], -.02, .15)
            schlussstein(K, m, 23.25, .8, .5, .35); setze("Uhr", m, 21.55, 0); [(setze("Girlande", m + q * 2.2, H1 - .75, .07, sx=1.15), setze("Löwe", m + q * 3.75, H1 - 1.0, .07, sx=.95), setze("Girlande", m + q * 3.05, 23.1, .0, sx=.6) if 0 else None, setze("Rosette", m + q * 2.35, 13.1, 0, sx=1.4)) for q in (-1, 1)]; setze("Girlande", m, H1 - .75, .07, sx=1.15); setze("Girlande", m, 13.45, 0, sx=1.2)
            if s in "SN": [setze("Trophäe", m + q * 2.75, EG + 2.5, .07, sx=1.25) for q in (-1, 1)]; schmuck.maeander(a, b, EG - .5, .2)
            # Obergeschoss des Turms: offene Bogenhalle mit Säulen
            ob3 = [(m + q * 2.0, 1.4, 26.6, 28.8, .7) for q in (-1, 0, 1)]; wand(K, l + .3, e - .3, 25.5, 30.6, ob3, -WAND - .3, -.3)
        with seite((x0 + .3, x1 - .3, z0 + .3, z1 - .3), s):
            for q in ob3: gewaende(K, (q[0] , *q[1:]), .2, .12, 11, True); schlussstein(K, q[0], 29.45, .5, .3, .25)
            for q in (-3, -1, 1, 3): saeule(K, m + q, .22, 26.6, 30.1, .17)
            kasten(K, a + .3, b - .3, 30.1, 30.6, -.01, .45)
    with gruppe("Bau"):
        ring(K, TURM, H1 - .4, H1, .22, .1); ring(K, TURM, H1, H1 + .2, .4, .1); ring(K, TURM, EG - .5, EG - .2, .2, .1); ring(K, TURM, EG - .2, EG, .34, .1)
        kranzgesims(TURM, H2, hoch=1.1); balustrade(TURM, H2 + 1.1, -.35, feld=2.0)
        kasten("decke", x0 + .3, x1 - .3, H2 + .6, H2 + .9, z0 + .3, z1 - .3)
        i = (x0 + .3, x1 - .3, z0 + .3, z1 - .3); kranzgesims(i, 30.6, hoch=1.2)
        # Kuppel aus Kupfer, Laterne, Kugel und Wetterfahne
        for x in (i[0] + .1, i[1] - .1):
            for z in (i[2] + .1, i[3] - .1):
                with lage(x, z, 0, 31.8): dreh(K, [(.35, 0), (.35, .5), (.2, .6), (.45, 1.1), (.42, 1.45), (.1, 1.7), (.2, 1.95), (.02, 2.5)], n=10)
        with lage(mx, mz, 0, 31.8):
            dreh(K, [(4.0, 0), (4.0, .8), (3.75, .8)], n=8, winkel=math.pi / 8); dreh("kupfer_dach", [(3.9, .8), (3.8, 1.5), (3.45, 2.5), (2.8, 3.5), (1.9, 4.3), (1.15, 4.75)], n=8, winkel=math.pi / 8)
            for k in range(8):
                w = math.pi / 8 + k * math.pi / 4; q = [(3.95, .8), (3.85, 1.5), (3.5, 2.5), (2.85, 3.5), (1.95, 4.3), (1.15, 4.78)]; [stab("kupfer", (a * math.cos(w), b, a * math.sin(w)), (c * math.cos(w), e, c * math.sin(w)), .2) for (a, b), (c, e) in zip(q, q[1:])]
            dreh(K, [(1.3, 4.7), (1.3, 4.95), (1.1, 4.95)], n=8, winkel=math.pi / 8); [dreh(K, [(.13, 4.95), (.11, 6.6)], .95 * math.cos(w), .95 * math.sin(w), 7) for w in (math.pi / 8 + k * math.pi / 4 for k in range(8))]; dreh("licht", [(.45, 4.95), (.5, 5.7), (.3, 6.5)], n=8)
            dreh("kupfer", [(1.3, 6.6), (1.3, 6.8), (1.0, 7.2), (.5, 7.7), (.14, 8.1), (.06, 8.3)], n=8, winkel=math.pi / 8); dreh("gold", [(.05, 8.2), (.24, 8.45), (.24, 8.65), (.05, 8.9), (.04, 10.6)], n=10); stab("gold", (-.7, 9.7, 0), (.7, 9.7, 0), .06); prisma("gold", [(.55, 9.5), (1.1, 9.7), (.55, 9.9)], -.02, .02)
    # Innen: Podeste mit Treppe an der linken Seite, Schacht mit hängenden Schläuchen
    with gruppe("Innen"):
        for y in (EG, 12.4, 18.2): kasten("stahl_grau", x0 + WAND, x0 + 4.0, y - .12, y, z0 + WAND, z1 - WAND); [stab("stahl_grau", (x0 + 4.0, y + h, -8.9), (x0 + 4.0, y + h, -1.3), .05) for h in (.55, 1.1)]; [stab("stahl_grau", (x0 + 4.0, y, z), (x0 + 4.0, y + 1.1, z), .05) for z in (-8.9, -7, -5, -3, -1.3)]
        for y, h in ((0, EG), (EG, 5.8), (12.4, 5.8)):
            n = 18
            for i in range(n): kasten("stahl_grau", x0 + 2.6, x0 + 3.7, y + (i + 1) * h / n - .05, y + (i + 1) * h / n, -2.3 - i * .29, -2.3 - i * .29 - .3)
        for z in (-7.9, -6.4, -4.9, -3.4, -1.9): stab("stahl", (x0 + 4.3, r.TURM_ROLLE, z), (x0 + 8.4, r.TURM_ROLLE, z), .14)
        for i in range(8):
            for z in (-7.9, -6.4, -4.9, -3.4, -1.9):
                x = x0 + 4.9 + i * .45
                if (i * 3 + int(-z)) % 7 == 0: continue
                dreh("stahl", [(.08, r.TURM_ROLLE - .1), (.08, r.TURM_ROLLE + .12)], x, z, 6); kasten("schlauch", x - .055, x + .055, r.TURM_ROLLE - .3 - r.SCHLAUCH, r.TURM_ROLLE - .1, z - .02, z + .02); kasten("kupfer", x - .07, x + .07, r.TURM_ROLLE - .45 - r.SCHLAUCH, r.TURM_ROLLE - .3 - r.SCHLAUCH, z - .05, z + .05)
    # Zum Hof: Balkone für die Ausbildung auf Höhe der Steck- und der Schiebleiter
    with seite(TURM, "N"):
        m = -mx
        for y in (EG, 12.4): kasten(K, m - 2.2, m + 2.2, y - .05, y + .18, 0, 1.5); gitter(m - 2.15, m + 2.15, y + .18, 1.42, 1.0); [kasten("eisen", m + q * 2.15 - .03, m + q * 2.15 + .03, y + 1.1, y + 1.18, .1, 1.45) for q in (-1, 1)]; [laengs(K, [(y - .7, 0), (y - .4, .4), (y - .05, 1.2), (y - .05, 0)], m + q - .16, m + q + .16) for q in (-1.7, 0, 1.7)]


# ---------------------------------------------------------------- Hallen
def hallenseite(R_, s, tore=(), fenster=(), tueren=(), schmal=False, H=HALLE_H, nr=None, turmwand=False, offen=None):
    """Eine Seite einer Halle: Tore (Weltkoordinate), Fenster, Türen; dazwischen Backstein über Quadersockel."""
    a, b = spanne(R_, s); l, e = (a, b) if s in "SN" else (a + WAND, b - WAND); T = sorted(u_von(s, t) for t in tore); F = sorted(u_von(s, t) for t in fenster); D = sorted(u_von(s, t) for t in tueren)
    br, ho, st = (*TOR_AB, .6) if schmal else (*TOR, .7)
    with seite(R_, s):
        o = [(u, br, 0, ho, st) for u in T] + [(u, 2.2, 1.4, 3.9, 1.1) for u in F] + [(u, 1.3, 0, 2.5, .5) for u in D]; wand(Z, l, e, 0, H, o, -WAND, 0, 11)
        o2 = [(u, br, 0, ho, st) for u in T] + [(u, 2.2, 1.4, 3.9, 1.1) for u in F] + [(u, 1.3, 0, 2.5, .5) for u in D]
        quaderung(K, a, b, .5, 2.7 if not tore else ho + .1, o2, rand=.34 if not tore else .5); g = sorted([a, b] + [q for u in T for q in (u - br / 2, u + br / 2)] + [q for u in D for q in (u - .65, u + .65)])
        for p, q in zip(g[::2], g[1::2]): kasten("granit", p, q, 0, .5, -.01, .12)
        for i, u in enumerate(T):
            n = None if nr is None else nr + (i if s not in "NO" else len(T) - 1 - i); tor(u, modul_="Torbogen schmal" if schmal else "Torbogen", nr=n); [poller(u + q * (br / 2 + .28), .5) for q in (-1, 1)]
        for u in F: setze("Hallenfenster", u)
        for u in D: gewaende(K, (u, 1.3, 0, 2.5, .5), .25, .13, 9, True); kasten("holz_dunkel", u - .65, u + .65, 0, 2.3, -.35, -.28); fensterglas((u, 1.3, 2.3, 2.5, .5), 2, 1, -.28)
        kasten(K, a, b, H - 1.15, H - .95, -.01, .16); ecksteine(a, 1, 2.8 if not tore else ho + .15, H); ecksteine(b, -1, 2.8 if not tore else ho + .15, H)
        m = sorted(T + F + D); schmuck.maeander(a, b, H - 1.15, .16) if H - 1.15 > 6 else None
        for p, q in zip(T, T[1:]): q - p < 7 and setze("Zwickel", (p + q) / 2, ho + .75, .02, sx=.95)
        for p, q in zip(m, m[1:]):
            if q - p > 3.9: pilaster(K, (p + q) / 2, (ho + .15) if tore else 2.8, H - 1.15, .6, .16) if H - 1.15 - ((ho + .15) if tore else 2.8) > 1.6 else kasten(K, (p + q) / 2 - .35, (p + q) / 2 + .35, ho + .1, H - 1.15, -.01, .14)


def hallendach(R_, H=HALLE_H, oberlicht=True, h=2.4):
    kranzgesims(R_, H, hoch=1.15)
    with gruppe("Dach"):
        x0, x1, z0, z1 = R_; kasten("decke", x0 + .1, x1 - .1, H - .25, H, z0 + .1, z1 - .1); i = mansarde((x0 + .25, x1 - .25, z0 + .25, z1 - .25), H + 1.1, h, 1.5, 1.0, .55)
        if oberlicht:
            b = min(i[1] - i[0], i[3] - i[2]); q = (i[0] + b * .36, i[1] - b * .36, i[2] + b * .36, i[3] - b * .36); y = H + 1.1 + h + .55; stumpf("glas_warm", q, y, (q[0] + .3, q[1] - .3, q[2] + .3, q[3] - .3), y + 1.2); ring("kupfer", q, y + 1.1, y + 1.3, .1, .4); t = min(q[1] - q[0], q[3] - q[2]) / 2 * .9; stumpf("glas_warm", q, y + 1.3, (q[0] + t, q[1] - t, q[2] + t, q[3] - t), y + 2.5)
            for s in "SNOW":
                a, e = spanne(q, s); n = max(2, round((e - a) / 1.3))
                with seite(q, s): [kasten("kupfer", a + k * (e - a) / n - .05, a + k * (e - a) / n + .05, y, y + 1.2, -.32, .04) for k in range(n + 1)]


def giebelfront(R_, s, text, mitte=None, H=HALLE_H, breit=9.0):
    """Aufsatz mit Bogengiebel und Schriftband über dem Gesims."""
    a, b = spanne(R_, s); m = (a + b) / 2 if mitte is None else u_von(s, mitte); w = breit / 2
    with gruppe("Dach"), seite(R_, s):
        wand(K, m - w, m + w, H + 1.15, H + 2.5, (), -.8, .05); [schmuck.ranke(m + q_ * .75, H + 2.68, .85 if breit > 8.5 else .6, q_, .0) for q_ in (-1, 1)]; schrift("bronze", text, m, H + 1.55, .6, .09); o = (m, breit - .8, 0, H + 2.5, 1.5); q = bogen(o, 14); prisma(K, q[::-1], -.8, 0); [stab(K, (*c, -.3), (*d, -.3), .26, 1.1) for c, d in zip(q, q[1:])]; kartusche(m, H + 3.15, .55, .02)
        kasten(K, m - w - .15, m + w + .15, H + 2.4, H + 2.6, -.9, .22); [dreh(K, [(.32, H + 2.6), (.14, H + 2.8), (.4, H + 3.2), (.34, H + 3.45), (.08, H + 3.7), (.02, H + 4.2)], m + q_ * (w - .2), -.35, 9) for q_ in (-1, 1)]


def hintere_halle():
    R_ = HINTEN; hallenseite(R_, "S", HINTEN_TORE, nr=21); hallenseite(R_, "N", (), [t for t in HINTEN_TORE]); hallenseite(R_, "W", (), (-69.5, -75, -80.5, -86, -91.5)); hallenseite(R_, "O", (), (-69.5, -75, -80.5, -86, -91.5)); hallendach(R_, h=2.9); giebelfront(R_, "S", "FEUERWEHR", 0, breit=12)


def rechtes_gebaeude():
    R_ = RECHTS; hallenseite(R_, "S", (), (63, 70), (66.5,)); hallenseite(R_, "W", [t for _, t in RECHTS_TORE], (-12.2, -17.2), (-58.8, -63.6)); hallenseite(R_, "O", (), [-5 - 5.6 * i for i in range(11)]); hallenseite(R_, "N", (), (63, 70)); hallendach(R_); giebelfront(R_, "W", "WERKSTATT", -48.2, breit=11); giebelfront(R_, "S", "GERÄTE", breit=8)


def linke_halle():
    R_ = LINKS; hallenseite(R_, "O", AB_TORE, (-5.5, -15.5), (-10.0,), True); hallenseite(R_, "W", (), [-5 - 5.6 * i for i in range(11)]); hallenseite(R_, "S", (), (-58.5 - 2.6, -58.5 + 2.6)); hallenseite(R_, "N", (), (-58.5 - 2.6, -58.5 + 2.6)); hallendach(R_); giebelfront(R_, "O", "ABROLLBEHÄLTER", -42.85, breit=14); giebelfront(R_, "S", "TECHNIK", breit=7)


def unterstand():
    """Offene Halle für die Fahrzeuge, die nicht in die hintere Halle passen: vier Bögen zum Hof, niedriger als die anderen Hallen."""
    R_ = r.UNTERSTAND; H = r.US_H; b, k, st = r.US_BOGEN; x0, x1, z0, z1 = R_
    for s in "SNWO":
        with seite(R_, s):
            a, e = spanne(R_, s); l, m = (a, e) if s in "SN" else (a + WAND, e - WAND); o = [(u, b, 0, k, st) for u in r.US_JOCHE] if s == "S" else [(u, 1.7, 1.5, 3.0, .5) for u in ([-x for x in r.US_JOCHE][::-1] if s == "N" else [a + (e - a) * q for q in (.3, .7)])]
            wand(Z, l, m, 0, H, o, -WAND, 0, 14); quaderung(K, a, e, .5, (k + .1) if s == "S" else 1.5, o if s == "S" else [], rand=.4); kasten(K, a, e, H - .3, H, -.01, .12)
            if s == "S":
                [(gewaende(K, q, .3, .12, 14, True), schlussstein(K, q[0], k + st - .05, .62, .5, .34, False)) for q in o]; g = [a] + [v for q in o for v in (q[0] - b / 2, q[0] + b / 2)] + [e]; [kasten("granit", p, q, 0, .5, -.01, .14) for p, q in zip(g[::2], g[1::2])]
                [schmuck.rosette((p[0] + q[0]) / 2, k + .62, .24, .05) for p, q in zip(o, o[1:])]; [poller(q[0] + v * (b / 2 + .15), .45) for q in o for v in (-1, 1)]
            else:
                kasten("granit", a, e, 0, .5, -.01, .12); kasten(K, a, e, 1.5, 1.66, -.01, .1)
                for q in o: gewaende(K, q, .2, .1, 9); fensterglas(q, 2, 3)
                ecksteine(a, 1, 1.7, H - .3); ecksteine(e, -1, 1.7, H - .3)
    with gruppe("Umgebung"):
        for p, q in zip(r.US_JOCHE, r.US_JOCHE[1:]): kasten("linie", (p + q) / 2 - .05, (p + q) / 2 + .05, 0, .01, z0 + WAND + .2, z1 - WAND)
        for p in r.US_JOCHE: kasten("linie", p - .05, p + .05, 0, .01, z0 + 1.2, z1 - WAND)
    with gruppe("Innen"): [kasten("licht", p - .9, p + .9, H - .32, H - .27, z - .1, z + .1) for p in r.US_JOCHE for z in (z0 + 2.6, z1 - 2.4)]
    hallendach(R_, H, False, 1.1); giebelfront(R_, "S", "EINSATZLEITUNG", H=H, breit=10)


def hofportal():
    """Torbau zwischen Haupthaus und linker Halle: zwei Durchfahrten für die Fahrzeuge aus dem Hof."""
    x0, x1 = LINKS[1], HAUPT[0]; z = -.9; R_ = (x0, x1, z - 1.1, z); b, h = r.DURCHFAHRT; H = HALLE_H
    for s in "SN":
        with seite(R_, s):
            m = sorted(u_von(s, x) for x in r.TOR_HOF); a, e = spanne(R_, s); o = [(u, b, 0, h, 1.1) for u in m]
            if s == "S": wand(K, a, e, 0, H, o, -1.1, 0, 14)
            quaderung(K, a, e, .5, H - 1.3, o); [(gewaende(K, q, .5, .1, 14, True), schlussstein(K, q[0], h + 1.02, .95, .62, .42, False)) for q in o]; kasten(K, a, e, H - 1.15, H - .95, -.01, .16); mm = sum(m) / 2; kartusche(mm, 4.6, .5, .1); schmuck.maeander(a, e, H - 1.15, .16); [setze("Löwe", u, h + 1.5, .5, sx=.95) for u in m]
            g = [a] + [q for u in m for q in (u - b / 2, u + b / 2)] + [e]; [kasten("granit", p, q, 0, .5, -.01, .12) for p, q in zip(g[::2], g[1::2])]; [poller(u + q * (b / 2 + .25), .5) for u in m for q in (-1, 1)]
    kranzgesims(R_, H, hoch=1.15, ohne="WO"); balustrade((x0, x1, z - 1.1, z), H + 1.15, .3, ohne="WO")


# ---------------------------------------------------------------- Innenausbau
def platte(f, q, y0, y1, loecher=()):
    """Waagerechte Platte mit rechteckigen Löchern (x0, x1, z0, z1)."""
    xs = sorted({*q[:2]} | {v for l in loecher for v in l[:2]}); zs = sorted({*q[2:]} | {v for l in loecher for v in l[2:]})
    for a, b in zip(xs, xs[1:]):
        frei = [(c, d) for c, d in zip(zs, zs[1:]) if not any(l[0] <= (a + b) / 2 <= l[1] and l[2] <= (c + d) / 2 <= l[3] for l in loecher)]; v = []
        for c, d in frei:
            if v and abs(v[-1][1] - c) < 1e-9: v[-1][1] = d
            else: v.append([c, d])
        for c, d in v: kasten(f, a, b, y0, y1, c, d)


def innen():
    with gruppe("Innen"):
        for g, y in ((0, 0.0), (1, EG)):
            for q in r.R:
                if q["g"] == g and not (g and q["name"] in ("Treppe West", "Treppe Ost", "Aufzug")):
                    st = [(x - .55, x + .55, z - .55, z + .55) for x, z in r.STANGEN if g and q["x0"] < x < q["x1"] and q["z0"] < z < q["z1"]]; platte(q["boden"], (q["x0"], q["x1"], q["z0"], q["z1"]), y - (.3 if g else .1), y + .02, st)
            for w, c, a, b, t in r.innenwaende(g):
                brand = g == 0 and abs(c) in (30,); d = .15 if brand or g == 0 else .07; h = {0: EG - .35 if c >= -40 and c <= 49 and w == "z" or (w == "x" and a > -41 and b < 50) else HALLE_H - .3, 1: 4.6}[g]
                with (lage(0, c, 0) if w == "x" else lage(c, 0, -90)): wand("innenwand", a, b, y, y + h, [(u, br, y, y + 2.3, 0) for u, br in t], -d, d)
        # Decke über dem Erdgeschoss, mit Löchern für die Rutschstangen nur im Modell angedeutet
        platte("decke", (r.ax0, r.ax1, r.az0, r.az1), EG - .55, EG - .3)
        platte("decke", (r.hx0, r.hx1, r.hz0, r.hz1), EG - .55, EG - .3, [(q["x0"], q["x1"], q["z0"], q["z1"]) for q in r.R if q["g"] == 1 and q["name"] in ("Treppe West", "Treppe Ost", "Aufzug")] + [(x - .55, x + .55, z - .55, z + .55) for x, z in r.STANGEN])
        for x in [-30 + 5 * i for i in range(13)]: kasten("putz", x - .2, x + .2, EG - 1.1, EG - .55, r.hz0, r.hz1)
        moeblieren(); hallen_innen(); hof.uebungshaus_innen(); alarm.innen()
    with gruppe("Fahrzeuge"): fuhrpark()


def reihe(name, x0, x1, z, n, w=0, y=0.0):
    for i in range(n): setze(name, x0 + (i + .5) * (x1 - x0) / n, y, z, w)


def treppe(x0, z0, y, h):
    """Vier Läufe zu elf Stufen, 1,35 m breit, mit Zwischenpodesten."""
    n = 11; st = h / (4 * n); a = .3
    for l in range(4):
        x = x0 + (l % 2) * 1.5; b = y + l * n * st
        for i in range(n): z = z0 + 1.4 + (i if l % 2 == 0 else n - 2 - i) * a; (i < n - 1) and kasten("stein_boden", x, x + 1.35, b + (i + 1) * st - .16, b + (i + 1) * st, z, z + a)
        if l < 3: kasten("stein_boden", x0, x0 + 2.85, b + n * st - .18, b + n * st, *((z0 + 1.4 + 10 * a, z0 + 2.75 + 10 * a) if l % 2 == 0 else (z0 + .05, z0 + 1.4)))
        za, zb = (z0 + 1.4, z0 + 1.4 + 10 * a) if l % 2 == 0 else (z0 + 1.4 + 10 * a, z0 + 1.4); stab("gold", (x0 + 1.42, b + 1.0, za), (x0 + 1.42, b + n * st + 1.0, zb), .05)


def moeblieren():
    S = setze; y = EG + .02
    for x0, z0 in ((-40.5, -13.4), (36.0, -13.4)): treppe(x0 if x0 < 0 else 37.6, z0, .02, EG)
    for x in (-33.4,): kasten("stahl", x - 1.0, x + 1.0, .02, 2.5, -9.5, -7.7)
    # Erdgeschoss links
    S("Schreibtisch", -31.4, .02, -1.4, 0); S("Schreibtisch", -31.4, .02, -3.9, 90); S("Stuhl", -31.4, .02, -2.3, 180); S("Regal", -31.5, .02, -6.9); S("Bett", -39.9, .02, -5.0); S("Waschbecken", -38.5, .02, -7.1); S("Schrank", -38.8, .02, -3.6, 180)
    S("WC", -40.0, .02, -.9, 180); S("Waschbecken", -40.3, .02, -2.4, 90)
    [S("Sofa", -37.3, .02, z, 90) for z in (-2.4, -5.2)]; reihe("WC", -40.3, -36.6, -18.2, 4); reihe("Waschbecken", -40.3, -37.8, -14.0, 3, 180)
    S("Tisch lang", -33.2, .02, -16.6, 90); [S("Stuhl", -33.2 + s * .8, .02, z, 90 * s) for s in (-1, 1) for z in (-17.2, -16.0)]
    # Umkleide Herren: Doppelspinde in sechs Reihen, Eingang vorn, Ausgang hinten links zur Halle
    def spinde(x, z0, z1, w):
        n = int((z1 - z0) / .8 + .01); [S("Doppelspind", x, .02, z1 - .4 - .8 * i, w) for i in range(n)]
    for x, w in ((41.3, 90), (43.75, -90), (44.27, 90), (46.55, -90), (47.07, 90), (49.27, -90)): spinde(x, -13.4, -6.2, w)
    spinde(49.27, -16.2, -13.6, -90); reihe("Doppelspind", 42.6, 49.0, -17.85, 8, 0, .02); [S("Bank", x, .02, z, 90) for x in (45.4, 48.2, 42.6) for z in (-8.5, -11.4)]
    # Umkleide Damen
    reihe("Doppelspind", 30.4, 39.9, -3.72, 11, 180, .02); reihe("Doppelspind", 34.5, 40.1, -7.15, 7, 0, .02); [S("Bank", x, .02, -5.45, 0) for x in (33, 37)]
    # Schwarzbereiche: Stiefelwäsche, Handwaschrinne, Abwurf für belastete Kleidung, gelbe Linie an der Grenze
    S("Stiefelwäsche", 33.5, .02, -18.25); S("Waschrinne", 33.5, .02, -15.95, 180); [S("Wäschewagen", 32.4 + .9 * i, .02, -17.15) for i in range(2)]; S("Waschrinne", 31.4, .02, -13.2, 0) if 0 else S("Stiefelwäsche", 31.7, .02, -13.2); S("Wäschewagen", 32.15, .02, -11.4)
    for q in ((34.85, 34.99, -18.7, -15.7), (30.1, 32.5, -11.05, -10.95)): kasten("linie_gelb", q[0], q[1], .02, .03, q[2], q[3])
    reihe("Dusche", 35.3, 38.9, -18.25, 4, 0, .02); reihe("WC", 39.0, 40.5, -18.35, 2, 0, .02); reihe("Waschbecken", 35.5, 38.7, -15.9, 4, 180, .02)
    reihe("Dusche", 30.2, 32.0, -8.0 - 2.35, 2, 0, .02); S("WC", 32.2, .02, -8.9, -90); S("Waschbecken", 30.35, .02, -8.4, 90)
    # Kleiderkammer und Alarmeingang
    reihe("Regal", 32.6, 40.1, -.95, 3, 180, .02); S("Schreibtisch", 34, .02, -2.7, 180); [S("Bank", x, .02, -4.9, 0) for x in (43.0, 48.3)]; S("Schrank", 49.2, .02, -3.0, -90)
    for n, x0, x1, z0, z1 in r.AUFZUG:          # Lastenaufzüge vom Erdgeschoss zum Atemschutz im Obergeschoss
        for g in (.02, y): kasten("schwarz" if n == "schwarz" else "stahl", x0, x1, g, g + 2.5, z0, z1); kasten("linie_gelb" if n == "schwarz" else "fahrzeug_weiss", x1, x1 + .04, g + .05, g + 2.2, z0 + .2, z1 - .2)
    # Obergeschoss: Schulung
    for x0, x1, n in ((-39.6, -29.6, 7), (-27, -17, 7)):
        for z in (-5.6, -4.2, -2.8): reihe("Schultisch", x0, x1, z, 6, 0, y); reihe("Stuhl", x0, x1, z + .55, 12, 0, y)
        kasten("spiegel", (x0 + x1) / 2 - 2, (x0 + x1) / 2 + 2, y + .9, y + 2.4, -7.35, -7.3)
    [S("Tisch lang", -36.5 + 2.2 * i, y, -16.1) for i in range(3)]; kasten("schwarz", -40.5, -40.45, y + 1.0, y + 2.3, -17.6, -14.6); S("Schreibtisch", -39.4, y, -18.2); reihe("Stuhl", -37.4, -31.2, -15.4, 7, 0, y); reihe("Stuhl", -37.4, -31.2, -16.8, 7, 180, y); reihe("Regal", -29.9, -25.1, -18.2, 2, 0, y); S("Regal", -25.5, y, -15.8, 90); S("Mensch einsatz", -29.2, y, -16)
    [S("Sofa", x, y, -8.1, 180) for x in (-28.2, -22)]; S("Tisch lang", -25, y, -8.2); reihe("WC", -19.8, -16, -8.0, 4, 180, y); reihe("Waschbecken", -16.6, -15.1, -11.4, 2, 0, y)
    # Wachabteilung
    S("Kochinsel", -12.5, y, -4.6); S("Küchenzeile", -12.6, y, -1.0, 180); S("Küchenzeile", -14.6, y, -4, 90); reihe("Regal", -14.9, -10.1, -7.9, 1, 180, y); S("Regal", -11.3, y, -11.2)
    for x in (-7.2, -4.0, -.8):
        for z in (-2.6, -5.0): S("Tisch lang", x, y, z); [S("Stuhl", x + q, y, z + p * .75, 0 if p > 0 else 180) for q in (-.7, 0, .7) for p in (-1, 1)]
    [S("Sofa", *q) for q in ((6.2, y, -2.0, 180), (6.2, y, -5.6, 0), (3.6, y, -3.8, 90))]; kasten("holz_dunkel", 5.5, 6.9, y, y + .4, -4.2, -3.4); kasten("schwarz", 9.8, 9.86, y + .9, y + 2.0, -4.8, -2.8)
    for a in (-8, -2): reihe("Dusche", a + .15, a + 4.0, -11.2, 4, 0, y); reihe("Waschbecken", a + .3, a + 3.3, -7.8, 4, 180, y); reihe("WC", a + 4.2, a + 5.9, -7.95, 2, 180, y)
    for z in (-7.8, -9.4, -9.9): reihe("Spind", 4.3, 9.8, z, 13, 180 if z in (-7.8, -9.9) else 0, y)
    for q in r.R:
        if q["name"].startswith("Ruheraum"): a = q["x0"]; S("Bett", a + 1.8, y, -17.4, 0); S("Schrank", a + .55, y, -18.4, 0); S("Stuhl", a + .5, y, -16.2, 180)
        if q["name"].startswith("Büro"): m = (q["x0"] + q["x1"]) / 2; [(S("Schreibtisch", m + p * 1.3, y, -17.4, 0), S("Stuhl", m + p * 1.3, y, -16.6, 0)) for p in (-1, 1)]; S("Schrank", q["x0"] + .45, y, -15.4, 90); S("Regal", q["x1"] - 1.4, y, -14.0, 180) if 0 else None
    for m in (12.5, 17.5): S("Schreibtisch", m, y, -3.6, 180); S("Stuhl", m, y, -4.5, 180); S("Regal", m - .9, y, -.9, 180); S("Tisch lang", m + 1.1, y, -1.7)
    # Jugendfeuerwehr, Gespräche, Bereitschaft, Feldbetten
    [S("Tisch lang", x, y, -16.4) for x in (-20.6, -18.2)]; reihe("Stuhl", -21.6, -17.2, -15.6, 6, 0, y); reihe("Stuhl", -21.6, -17.2, -17.2, 6, 180, y); S("Schrank", -15.5, y, -17.5, -90); reihe("Spind", -22.3, -20.3, -18.4, 5, 0, y)
    S("Sofa", 3.75, y, -18.1, 180); S("Sofa", 3.75, y, -15.5, 0) if 0 else S("Stuhl", 3.4, y, -16.2, 0); [S("Sofa", x, y, -18.0, 180) for x in (19, 21.6)]; S("Tisch lang", 22.3, y, -15.3); reihe("Stuhl", 21.2, 23.4, -16.1, 3, 180, y); S("Küchenzeile", 24.5, y, -16.4, -90); [S("Regal", 28.75, y, z) for z in (-18.2, -16.6)]
    anbau.rutschstangen()
    for x in (21.3, 22.8, 24.3): S("Laufband", x, y, -1.8, 0)
    S("Hantelbank", 27.5, y, -2, 0); [S("Rudergerät", x, y, -4.3, 90) for x in (22.2, 26)]
    # Werkstätten
    [S("Waschmaschine", 14.6 + .85 * i, y, -7.95, 180) for i in range(4)]; S("Schrank", 11, y, -7.9, 180); S("Schrank", 13, y, -7.9, 180); S("Kompressor", 19.6, y, -8.2, 0)
    reihe("Flaschenregal", 23.1, 24.9 + 3.9, -9.6, 2, 0, y); S("Flaschenregal", 28, y, -7.95, 180); S("Flaschenregal", 23.6, y, -7.95, 180)
    S("Waschmaschine", 29.6, y, -7.95, 180); S("Waschmaschine", 30.4, y, -7.95, 180); [S("Waschbecken", 33 + .6 * i, y, -7.8, 180) for i in range(2)]; S("Schrank", 34.0, y, -9.6, -90)
    [S("Werkbank", 33.4 + 2.1 * i, y, -.95, 180) for i in range(4)]; [S("Werkbank", 36 + 2.1 * i, y, -3.6, 0) for i in range(2)]; S("Flaschenregal", 39.9, y, -3.2, -90)
    S("Waschrinne", 32.8, y, -18.1); [S("Wäschewagen", 30.6 + .9 * i, y, -14.3) for i in range(2)]; [S("Werkbank", 35 + 2.1 * i, y, -18.2, 0) for i in range(3)]; S("Werkbank", 37.5, y, -15.8, 180); S("Regal", 40, y, -16, -90)
    # Alarmflügel oben
    for x in (43.3, 45.5, 47.7): S("Tisch lang", x, y, -3.0); reihe("Stuhl", x - 1, x + 1, -2.2, 3, 0, y); reihe("Stuhl", x - 1, x + 1, -3.8, 3, 180, y)
    [S("Werkbank", 44.3 + 2.1 * i, y, -8.0, 180) for i in range(3)]; S("Werkbank", 46.4, y, -10.3); S("Regal", 49, y, -11, -90); [S("Tisch lang", 45.2 + 2.6 * i, y, -15.6) for i in range(2)]; [reihe("Stuhl", 44.2, 48.9, z, 6, w, y) for z, w in ((-14.8, 0), (-16.4, 180))]; S("Küchenzeile", 46, y, -17.75); S("Schrank", 43.4, y, -13.3, 180)
    for x, z, f in ((-5.5, -3.3, "hemd"), (-2.4, -4.3, "hemd"), (5.0, -3.2, "hemd"), (-12.2, -3.4, "hemd"), (34, -2.0, "hemd"), (36.8, -17.2, "hemd"), (22.8, -3.2, "hemd"), (-34.6, -6.9, "hemd"), (-9, -12.6, "hemd"), (12, -6.5, "hemd"), (-5, -16.1, "hemd"), (18, -15.2, "einsatz"), (31.9, -15.6, "einsatz")): S("Mensch " + f, x, y, z, zufall.choice((0, 90, 180, -90)))


def hallen_innen():
    anbau.absaugung(); S = setze; b = r.STELLPLATZ[1]
    def platz(x, z0, z1, nr=None):            # Linien links und rechts eines Stellplatzes
        for s in (-1, 1): kasten("linie", x + s * 2.25 - .05, x + s * 2.25 + .05, .02, .03, z0, z1)
    for x in HAUPT_TORE: platz(x, -1.0 - b, -1.0)
    for x in HINTEN_TORE: platz(x, -67.0 - b, -67.0); platz(x, -67.5 - 2 * b, -67.5 - b)
    for z in AB_TORE: [kasten("stahl_grau", -62.6, -54.2, .02, .07, z + q - .09, z + q + .09) for q in (-.5, .5)]; [kasten("linie", -63.4, -54, .02, .03, z + q - .04, z + q + .04) for q in (-2.25, 2.25)]
    with verschoben(9):
        # Schlauchpflege
        S("Schlauchwäsche", 58.6, .02, -3.0); reihe("Schlauchregal", 51.5, 64, -8.9, 5); S("Werkbank", 62.8, .02, -5.8, 90); [S("Schlauchrolle", 51.6 + .6 * i, .02, -6.4, 90 * (i % 2)) for i in range(4)]
        # Lager: Regale außen, Rollcontainer in Reihen vor den Toren
        for i in range(7): S("Regal", 64.1, .02, -11.2 - 2.75 * i, -90)
        for z in (-10.2,): reihe("Regal", 56.5, 63.2, z, 2, 180)
        for i in range(6):
            for j in range(3): S("Rollcontainer", 57.9 + 1.45 * j, .02, -12.9 - 1.15 * i)
        for i in range(3): S("Rollcontainer", 58.0 + 1.45 * i, .02, -29.6)
        S("Regal", 51.1, .02, -14.7, 90)
        # Waschhalle und Werkstatt
        S("Waschportal", 58.5, .02, -35.2, 90); kasten("grube", 52, 63, .02, .026, -35.35, -35.05)
        z1, z2, z3 = (t for n, t in RECHTS_TORE if n == "Werkstatt")
        with lage(57.6, z2, 90, .02): S("Arbeitsgrube")
        with lage(57.6, z3, 90, .02): S("Hebebühne")
        for i in range(5): S("Werkbank", 64.0, .02, -41 - 3.3 * i, -90)
        for i in range(3): S("Regal", 64.1, .02, -58.8 - 2.5 * i, -90)
        for i in range(6): [laengs("reifen", [(.5 + .48 * math.cos(w), -64.6 + .48 * math.sin(w)) for w in (2 * math.pi * k / 12 for k in range(12))], 57.2 + .5 * i, 57.5 + .5 * i)]
        S("Schreibtisch", 54.6, .02, -60.6); S("Stuhl", 54.6, .02, -59.8); [S("Gefahrstoffschrank", 52.0 + 1.25 * i, .02, -65.2) for i in range(4)]; S("Schreibtisch", 51.3, .02, -59.8, 90); S("Schrank", 55.9, .02, -58.5, -90)
    S("Generator", -58.5, .02, -16, 0); S("Generator", -58.5, .02, -13.2, 0); [S("Kessel", x, .02, -6.4) for x in (-61.5, -59.3)]; S("Werkbank", -56, .02, -9.6, 0); S("Regal", -63, .02, -8, 90); reihe("Serverschrank", -62.6, -59.6, -2.6, 4, 0, .02); S("Schreibtisch", -55.2, .02, -2.6, 0); S("Serverschrank", -63.0, .02, -4.3, 90)
    for x, z, f in ((-2.2, -16, "einsatz"), (8.6, -16.3, "einsatz"), (68.8, -45.2, "hemd"), (64, -50.8, "hemd"), (65.3, -7.0, "hemd"), (65.2, -20.5, "hemd"), (63.5, -38, "hemd"), (-32.5, -2.4, "hemd")): S("Mensch " + f, x, .02, z, zufall.choice((0, 90, 180, -90)))


def fuhrpark():
    for x, n in zip(HAUPT_TORE, r.VORN): setze(n, x, .02, -1.0 - r.TYP[n][0] / 2)
    for i, x in enumerate(HINTEN_TORE):
        a, b = r.HINTEN_VORN[i], r.HINTEN_REIHE2[i]; setze(a, x, .02, -67.0 - r.TYP[a][0] / 2); setze(b, x, .02, -67.5 - r.STELLPLATZ[1] - r.TYP[b][0] / 2)
    for z, n in zip(AB_TORE, r.ABROLL): setze(n, -54.9 - r.ABROLL[n][0] / 2, .02, z, 90)
    for n, x, z in r.draussen(): setze(n, x, 0, z)


# ---------------------------------------------------------------- Gelände
def gelaende():
    with gruppe("Umgebung"):
        x0, x1, z0 = r.GRUND[:3]
        kasten("hof", x0, x1, -.12, 0, z0, 0); kasten("pflaster", x0, x1, -.12, .005, 0, 14.0); kasten("gehweg", x0, x1, -.12, .01, 14.0, 17.5); kasten("asphalt", x0 - 40, x1 + 40, -.25, -.1, 17.5, 29.5); kasten("gehweg", x0 - 40, x1 + 40, -.12, .01, 29.5, 34); kasten("rasen", x0 - 40, x1 + 40, -.3, -.02, 34, 60)
        kasten("rasen", x1, x1 + 40, -.3, -.02, z0 - 12, 14); kasten("gehweg", x1, x1 + 40, -.12, .01, 14, 17.5); hof.seitenstrasse(); hof.ampeln(); hof.technik(); hof.brandcontainer()
        kasten("rasen", x0, x1, -.3, -.02, z0 - 12, z0)
        for i in range(36): kasten("linie", x0 - 38 + i * 6, x0 - 35 + i * 6, -.1, -.09, 23.42, 23.58)
        for x in HAUPT_TORE: [kasten("linie", x + s * 2.25 - .05, x + s * 2.25 + .05, .005, .012, .8, 12.5) for s in (-1, 1)]
        kasten("linie_gelb", -30, 30, .005, .013, 12.6, 12.9)
        for x in HAUPT_TORE: [kasten("linie", x + s * 2.25 - .05, x + s * 2.25 + .05, 0, .01, -31.7, -19.9) for s in (-1, 1)]
        for x in HINTEN_TORE: [kasten("linie", x + s * 2.25 - .05, x + s * 2.25 + .05, 0, .01, -65.3, -59.5) for s in (-1, 1)]
        # Übungshof
        a, b, c, d = r.UEBUNG; kasten("uebung", a, b, 0, .012, c, d); [kasten("linie_gelb", *q) for q in ((a, b, .012, .02, c, c + .15), (a, b, .012, .02, d - .15, d), (a, a + .15, .012, .02, c, d), (b - .15, b, .012, .02, c, d))]
        for q in ((22, 29, -50, -46),): kasten("granit", q[0] - .4, q[1] + .4, 0, .55, q[2] - .4, q[2]); kasten("granit", q[0] - .4, q[1] + .4, 0, .55, q[3], q[3] + .4); kasten("granit", q[0] - .4, q[0], 0, .55, q[2], q[3]); kasten("granit", q[1], q[1] + .4, 0, .55, q[2], q[3]); kasten("wasser", q[0], q[1], .05, .4, q[2], q[3])
        setze("Autowrack", -14, .012, -45, 70); setze("Autowrack", -8, .012, -44, 20); setze("Hydrant", 12, .012, -41); setze("Hydrant", -20, .012, -39.5)
        for p, q in (((12.3, .1, -41), (9, .05, -43)), ((9, .05, -43), (6, .05, -43.2)), ((6, .05, -43.2), (2.5, 1.0, -45)), ((9, .05, -43), (8, .05, -46)), ((8, .05, -46), (4.5, 1.0, -48))): stab("schlauch", p, q, .1)
        # Übungsfeuer: Gitterkasten aus Stahl
        [kasten("stahl_grau", -3.2, -.2, y, y + .08, -48.5, -46) for y in (.1, .9)]; [kasten("stahl_grau", x, x + .08, 0, .95, z, z + .08) for x in (-3.2, -.28) for z in (-48.5, -46.08)]; kasten("holz", -2.9, -.5, .18, .85, -48.2, -46.3)
        # Fahrspuren: links hinaus, rechts hinein
        for x, s in zip(r.TOR_HOF, (1, -1)):
            for z in (-12, -27): kasten("linie", x - .1, x + .1, 0, .01, z - 1.6, z + 1.2); saeulig("linie", [(x - .5, z + s * .9), (x + .5, z + s * .9), (x, z + s * 2.2)], 0, .01)
        kasten("linie", -47.08, -46.92, 0, .01, -58, -4)
        # Parkplätze der Mannschaft links und rechts der hinteren Halle
        for a, n, z0_, w in ((32, 12, -94.5, 0), (32, 12, -82, 180), *r.PKW_LINKS):
            for i in range(n + 1): kasten("linie", a + i * 2.5 - .05, a + i * 2.5 + .05, 0, .01, z0_, z0_ + 5.5)
            for i in range(n): zufall.random() < .62 and setze("PKW " + zufall.choice("abc"), a + (i + .5) * 2.5, 0, z0_ + 2.75, w)
        # Einfriedung: Mauer mit Gitter
        for a, b, z, w in ((x0, -26, z0 + .2, "x"), (26, x1, z0 + .2, "x"), (z0 + .2, 13.5, x1 - .2, "z")): hof.mauer(a, b, z, w)
        kasten("rasen", 66, x1 - .5, 0, .02, z0 + .5, -91.6); kasten("rasen", 74.5, x1 - .5, 0, .02, -75.6, -60.2); anbau.alarmplatz(zufall)
        for x in (-63, -41.5, -30.5, 30.5, 41.5, 51, 74.2): setze("Kandelaber", x, 0, 13.2)
        for x, z in r.LEUCHTEN: setze("Kandelaber", x, 0, z)
        for i, x in enumerate((-95, 66.5, -61, 72.5, -84, 110)): setze("PKW " + "abcabc"[i], x, -.1, 20.3 if i % 2 else 26.7, 90 if i % 2 else -90)
    with gruppe("Bäume"):
        for x in range(-97, 130, 11):
            (x < -82 or x > 95) and setze("Baum", x, 0, 15.5, x * 7); (x < -68 or x > 95) and setze("Baum", x, 0, 31.5, x * 5)
        for x in (-34, 34): [setze("Baum", x + (6 if x > 0 else -6) * i, 0, z0 - 4, i * 40) for i in range(10 if x > 0 else 6)]
        for x, z in ((70, -94.6), (78, -94.8), (86, -94.6), (77.5, -70.5), (78.5, -64), (88.5, -64.5), (89.5, -72)): setze("Baum", x, 0, z, x * 3)
        for z in (-89,): setze("Baum", -64.3, 0, z, 9)
    with gruppe("Leute"):
        for x, z, w in ((2.2, -45, 250), (3.4, -44.4, 250), (4.2, -48, 270), (5.4, -47.6, 270), (11.4, -41.4, 90), (-12.3, -44, 200), (-15.3, -43.6, 120), (-9.8, -42.6, 30), (43.8, 3.2, 180), (47.2, 4.8, 180), (54, .4, -90), (62, .5, -90), (-5, 4, 0), (20, 3.5, 90), (30, -37, 0), (-27, -22, 0)): setze("Mensch einsatz", x, .02, z, w)
        for x, z, w in ((-35, 4, 180), (-34, 4.2, 180), (-20, 15.8, 90), (15, 16, -90), (39, 15.6, 90), (-48, 15.9, 90), (0, 31, 90), (-37, -73.6, 20)): setze("Mensch hemd", x, .02, z, w)


def bauen():
    grundmodule(); fahrzeuge.module(); einrichtung.moebel(); alarm.module(); hof.module()
    with modul("Fahne"):
        for i in range(8): a, b = i * .42, (i + 1) * .42; d = lambda t: .22 * math.sin(t * 2.2); [prisma(f, [(a + .05, y0), (b + .05, y0), (b + .05, y1), (a + .05, y1)], d((a + b) / 2) - .02, d((a + b) / 2) + .02) for f, y0, y1 in (("rot", 0, 1.8),)]
        prisma("gold", [(1.5 + .32 * math.cos(w), .9 + .42 * math.sin(w)) for w in (2 * math.pi * k / 12 for k in range(12))], -.2, .2)
    haupthaus(); anbau.alarmfluegel(); turm(); anbau.uebungsturm(); hintere_halle(); rechtes_gebaeude(); linke_halle(); unterstand(); hofportal(); innen(); hof.uebungshaus(); gelaende(); hof.tore(); hof.tankstelle(); hof.solar(); alarm.aussen()


laengs = einrichtung.laengs


# ---------------------------------------------------------------- Ausgabe
def glb():
    bin_, views, accs, meshes, nodes, mats, nr = bytearray(), [], [], [], [], [], {}
    def prim(farbe, p, d):
        if farbe not in nr:
            f = FARBEN[farbe]; nr[farbe] = len(mats); mats.append(dict(name=farbe, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[round(c ** 2.2, 4) for c in f[:3]] + [f[3] if len(f) > 3 else 1], metallicFactor=0, roughnessFactor=.85), **(dict(alphaMode="BLEND") if len(f) > 3 else {})))
        k, q = {}, []
        def ix(i):
            v = tuple(round(c, 3) for c in p[i])
            if v not in k: k[v] = len(q); q.append(v)
            return k[v]
        d = [t for t in (tuple(ix(i) for i in t) for t in d) if len(set(t)) == 3]; gross = len(q) > 65535
        o = len(bin_); bin_.extend(b"".join(struct.pack("<3f", *v) for v in q)); views.append(dict(buffer=0, byteOffset=o, byteLength=len(bin_) - o, target=34962)); w = [struct.unpack("<3f", struct.pack("<3f", *v)) for v in q]
        accs.append(dict(bufferView=len(views) - 1, componentType=5126, count=len(q), type="VEC3", min=[min(v[i] for v in w) for i in range(3)], max=[max(v[i] for v in w) for i in range(3)]))
        o = len(bin_); bin_.extend(b"".join(struct.pack("<3I" if gross else "<3H", *t) for t in d)); views.append(dict(buffer=0, byteOffset=o, byteLength=len(bin_) - o, target=34963)); bin_.extend(b"\0" * (-len(bin_) % 4)); accs.append(dict(bufferView=len(views) - 1, componentType=5125 if gross else 5123, count=3 * len(d), type="SCALAR"))
        return dict(attributes=dict(POSITION=len(accs) - 2), indices=len(accs) - 1, material=nr[farbe])
    for (g, f), (p, d) in NETZE.items(): meshes.append(dict(name=f"{g} {f}", primitives=[prim(f, p, d)])); nodes.append(dict(name=f"{g}|{f}", mesh=len(meshes) - 1))
    nummer = {}
    for n in dict.fromkeys(k[1] for k in KNOTEN): nummer[n] = len(meshes); meshes.append(dict(name=n, primitives=[prim(f, p, d) for f, (p, d) in MODULE[n].items() if d]))
    for g, n, x, y, z, w, s in KNOTEN:
        q = dict(name=f"{g}|{n}", mesh=nummer[n], translation=[round(x, 3), round(y, 3), round(z, 3)]); w = math.radians(w)
        if abs(s - 1) > 1e-6: q["scale"] = [round(s, 3)] * 3
        if abs(math.sin(w / 2)) > 1e-6: q["rotation"] = [0, round(math.sin(w / 2), 5), 0, round(math.cos(w / 2), 5)]
        nodes.append(q)
    j = json.dumps(dict(asset=dict(version="2.0", generator="feuerwache.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))]), separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * (-len(j) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_)


def main():
    import plaene, pruefung
    if "--pruefen" in sys.argv: sys.exit(pruefung.pruefen())
    bauen(); g = glb(); (HIER / "Feuerwache.glb").write_bytes(g)
    dreiecke = sum(len(d) for _, d in NETZE.values()) + sum(sum(len(d) for _, d in MODULE[k[1]].values()) for k in KNOTEN); print(f"Feuerwache.glb: {len(g) / 1e6:.1f} MB, {dreiecke:,} Dreiecke")
    plaene.schreiben(HIER)
    schilder = [dict(g=q["g"], n=q["name"], x=round((q["x0"] + q["x1"]) / 2, 2), z={"Fahrzeughalle": -17, "Fahrzeughalle hinten": -93.5}.get(q["name"], round((q["z0"] + q["z1"]) / 2, 2)), f=round(r.flaeche(q), 1)) for q in r.R] + [dict(g=0, n=n, x=round(x, 2), y=3.9, z=round(z, 2), f=90 if z > -66 else 60) for g, n, x, _, z, *_ in KNOTEN if g == "Fahrzeuge"] + [dict(g=0, n="Unterstand", x=-42.2, z=-83.6, f=237), dict(g=0, n="Tankstelle", x=40, z=-63, f=400), dict(g=0, n="Müllplatz", x=67, z=-70, f=80), dict(g=0, n="Brandcontainer", x=14, z=-50.4, f=90), dict(g=0, n="Zweite Ausfahrt", x=-60, z=-71, f=300), dict(g=0, n="Übungshof", x=5, z=-45, f=900), dict(g=0, n="Übungsturm", x=36.7, z=-45, f=300), dict(g=0, n="Alarmparkplatz", x=84, z=-25, f=900)]
    html = (HIER / "ansicht_vorlage.html").read_text(encoding="utf-8").replace("@@SCHILDER@@", json.dumps(schilder, ensure_ascii=False, separators=(",", ":"))).replace("@@GLB@@", base64.b64encode(gzip.compress(g, 9, mtime=0)).decode())
    (HIER / "Feuerwache_3D.html").write_text(html, encoding="utf-8"); print(f"Feuerwache_3D.html: {len(html) / 1e6:.1f} MB")


if __name__ == "__main__": main()
