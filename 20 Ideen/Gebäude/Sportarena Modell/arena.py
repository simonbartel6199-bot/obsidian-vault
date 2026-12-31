#!/usr/bin/env python3
"""Sportarena für rund 10.000 Zuschauer, mitten in der Stadt.

Dieses Skript ist die Quelle der Arena. Es braucht nur Python 3, keine Pakete.
    python3 arena.py            baut Sportarena.glb, Schnitt.svg, Grundriss.svg, Sportarena_3D.html
    python3 arena.py --pruefen  rechnet Plätze, Sichtlinien, Neigung und Rettungswege nach

Einheit Meter. x = längs zum Spielfeld, y = Höhe, z = zur Straße hin.
y = 0 ist die Bodenplatte unter dem LED-Boden, die Straße liegt auf STRASSE. Geändert wird nur der Block MASSE.
"""
import base64, json, math, random, struct, sys
from pathlib import Path

HIER = Path(__file__).resolve().parent

# ---------------------------------------------------------------- MASSE
STRASSE = 6.0                       # so tief liegt das Spielfeld unter der Straße
EIS = (60.0, 30.0, 8.5)             # Länge, Breite, Eckradius (IIHF)
BANDE, GLAS_SEITE, GLAS_TOR = 1.07, 1.8, 2.4
ABSTAND = 1.5                       # Bande bis erste Reihe, zugleich Tiefe der Spielerbank
REIHE = 0.80                        # Tiefe einer Sitzreihe
SITZ, GANG = 0.50, 1.65             # Sitzbreite, Breite der Haupttreppen; sie liegen an den Türen, also an jeder zweiten Blockgrenze
ZWISCHEN = 1.20                     # schmale Zwischentreppe ohne Tür an den übrigen Blockgrenzen
REIHE_MAX = (20, 10)                # Sitze höchstens zwischen zwei Treppen und in einer Sackgasse; passt mehr hin, werden die Sitze etwas breiter
TUER = 2.40                         # lichte Breite der Türen zwischen Umlauf und Rang
BUDE = (14.6, 20.8, 24.7)           # Front der Imbissbuden je Umlauf, Abstand von der ersten Reihe
# Rang: Abstand der Vorderkante von der ersten Reihe, Höhe der ersten Reihe, Stufen zur nächsten Reihe
RAENGE = [
    (0.0, 1.20, [0.35 + 0.10 * i / 11 for i in range(12)]),   # 13 Reihen, endet auf Umlauf 1
    (9.6, 8.40, [0.54] * 6),                                  # 7 Reihen, endet auf Umlauf 2
    (17.6, 14.10, [0.56] * 5),                                # 6 Reihen, endet auf Umlauf 3; die oberste ist freier Gang
    (18.4, 18.10, [0.585] * 2),                               # 3 Reihen vor den Logen, steiler geht es mit Treppenstufen von 19 cm nicht
]
LOGE = (20.25, 22.3, 25.3, 2.45, 0.70)   # Fußboden, Glaswand zum Balkon, Rückwand (Abstand von der ersten Reihe), lichte Höhe, halbe Breite der Durchgänge
AUSSEN = 27.5                       # Außenwand, Abstand von der ersten Reihe
ROLLSTUHL = 100                     # Plätze in der obersten Reihe von Rang 1, stufenlos von Umlauf 1
LED_BAND = 0.90                     # Höhe der LED-Bänder an den Balustraden
TOR_BREITE, TOR_REIHEN = 6.0, 9     # Zufahrt für Eismaschine und Technik im Osten
DECKE = 22.8                        # Lichtdecke
SEIL_RAND, SEIL_UNTEN, SEIL_OBEN = 26.0, 24.0, 32.0   # Linse aus Seilen: Rand, tiefster und höchster Punkt
RING = 22.4                         # Innenkante des Druckrings
WUERFEL = (16.0, 7.5, 10.9)         # runder Videowürfel: Durchmesser, Höhe, Unterkante
WUERFEL_RING = (20.0, 2.4, 19.2)    # LED-Ring darüber: Durchmesser, Höhe, Unterkante
WUERFEL_UNTEN = (5.0, 3.5, 9.4, 4.4) # kleine Schirme darunter: Abstand von der Mitte oben und unten, Unterkante, Breite
FRONT = (45.0, 48.0, 4.5, 23.5)     # Glasfront: halbe Breite, z am Rand, Wölbung, Oberkante (y)
STREBEN, STREBEN_TIEFE = 3.2, 56.0  # Abstand auf Straßenhöhe; Strahlenpunkt so tief unter der Straße
MEDIEN_AB = 10.0                    # ab dieser Höhe (y) sind LEDs in den Scheiben
TUEREN = (24, 2.4)                  # Türen zur Straße, lichte Breite
TUEREN_SEITE = (16, 2.4)            # Türen zu den Gassen und nach hinten, zwei davon aus den Kopfbauten
LED_PLATTE = (2.0, 1.5)             # ASB LumiFlex, mobile Fassung
BODEN = {"Handball": (46.0, 24.0), "Fussball": (50.0, 30.0)}
BODEN_HOEHE = 0.36                  # Oberkante des fest eingebauten LED-Bodens (32 cm Aufbau, 4 cm Dämmung), er füllt die ganze Eisfläche
EIS_DICKE = 0.03                    # klares Eis über dem LED-Boden, gekühlt aus dem Unterbau unter dem Glas (Lösung der Arena in Firbrook)
KAELTE = (42.6, 54.4, 3.1, 15.5)    # Raum für Eis und Kälte neben der Zufahrt: von x, bis x, von z, bis z
FELD = 8.0                          # Kantenlänge der Folienkissen; alle Träger darunter liegen auf diesem Raster
HB_BANDE = (23.0, 12.0, 0.80)       # LED-Bande beim Handball: Abstand von der Mitte hinter dem Tor und an der Seite, Höhe
HB_FREI = 14.6                      # auf der Bankseite steht die Bande erst ab hier; Bänke und Zeitnehmertisch bleiben frei
KAEFIG = (23.0, 14.0, 1.0, 4.0)     # Fußballkäfig: halbe Länge, halbe Breite, Höhe der Bande, Oberkante des Netzes
KAEFIG_TUER = (2.2, 3.4)            # Tür je Mannschaft neben der Ersatzbank (Abstand von der Mittellinie)
TUNNEL = (10.75, 13.75, 5)          # Spielertunnel je Team auf der Bankseite: von x, bis x, Zahl der Reihen darüber, die wegfallen
KABINE = (1.0, 10.55, 11.0, 19.6)   # Umkleide neben dem Tunnel: von x, bis x, Abstand von der ersten Reihe vorn und hinten
SPIELERBANK = (2.0, 13.75)          # Eishockey: Spielerbank von x, bis x; die äußere Tür liegt genau vor dem Tunnel
STRAFBANK = (3.5, 7.7)              # Eishockey: Strafkabine von x, bis x; dazwischen sitzen die Zeitnehmer
BUEHNE = (-29.0, -15.0, 22.0, 1.6)  # von x, bis x, Breite, Höhe

# ---------------------------------------------------------------- Form der Ränge
HX, HZ, R0 = EIS[0] / 2 + ABSTAND, EIS[1] / 2 + ABSTAND, EIS[2] + ABSTAND
CX, CZ = HX - R0, HZ - R0


def bloecke():
    """28 Blöcke rund ums Feld, je von Treppe zu Treppe. Beginnt vorne links, Uhrzeigersinn von oben."""
    b = []
    def gerade(p, q, n, m):
        for i in range(m):
            b.append(("g", [p[k] + (q[k] - p[k]) * i / m for k in (0, 1)], [p[k] + (q[k] - p[k]) * (i + 1) / m for k in (0, 1)], n))
    def ecke(c, a0):
        for i in range(4):
            b.append(("e", c, a0 - i * 22.5, a0 - (i + 1) * 22.5))
    gerade((-CX, HZ), (CX, HZ), (0, 1), 4); ecke((CX, CZ), 90)
    gerade((HX, CZ), (HX, -CZ), (1, 0), 2); ecke((CX, -CZ), 0)
    gerade((CX, -HZ), (-CX, -HZ), (0, -1), 4); ecke((-CX, -CZ), -90)
    gerade((-HX, -CZ), (-HX, CZ), (-1, 0), 2); ecke((-CX, CZ), -180)
    return b


BL = bloecke()
VORNE = {0, 1, 2, 3, 4, 5, 26, 27}   # Blöcke hinter der Glasfront


def P(b, t, d):
    """Punkt im Block b bei t (0..1), d Meter hinter der ersten Reihe, dazu die Richtung nach außen."""
    if b[0] == "g":
        n = b[3]
        return b[1][0] + (b[2][0] - b[1][0]) * t + n[0] * d, b[1][1] + (b[2][1] - b[1][1]) * t + n[1] * d, n
    a = math.radians(b[2] + (b[3] - b[2]) * t); n = (math.cos(a), math.sin(a))
    return b[1][0] + n[0] * (R0 + d), b[1][1] + n[1] * (R0 + d), n


def laenge(b, d):
    return math.dist(b[1], b[2]) if b[0] == "g" else math.radians(22.5) * (R0 + d)


def teilung(b):
    return 1 if b[0] == "g" else 3


def ring(d, welche=None):
    """Punkte des Rings im Abstand d; geschlossen, wenn alle Blöcke dabei sind."""
    p = []
    for k, b in enumerate(BL):
        if welche is None or k in welche:
            m = teilung(b); p += [P(b, i / m, d)[:2] for i in range(m)]
    return p


def hoehen(r):
    y = [RAENGE[r][1]]
    for s in RAENGE[r][2]:
        y.append(y[-1] + s)
    return y


UMLAUF = [round(hoehen(r)[-1], 3) for r in range(3)]
HINTEN = [RAENGE[r][0] + REIHE * len(hoehen(r)) for r in range(4)]
WAND = (HINTEN[0] + 1.7, RAENGE[2][0] + .02, HINTEN[2] + .4)   # Wand zwischen Umlauf und Rang; bei Rang 2 unter der Vorderkante von Rang 3. Davor bleibt hinter jedem Rang ein freier Gang von mindestens 1,20 m
BAND_Y = (-.72, -.72, -.38, -.20)         # Unterkante der LED-Bänder gegen die erste Reihe; bei Rang 3 höher, damit die Türen darunter passen


def innen(x, z, d):
    """Liegt der Punkt innerhalb des Rings im Abstand d?"""
    ax, az = max(abs(x) - CX, 0), max(abs(z) - CZ, 0)
    return math.hypot(ax, az) <= R0 + d


def ring_z(x, d):
    ax = max(abs(x) - CX, 0)
    return CZ + math.sqrt(max((R0 + d) ** 2 - ax ** 2, 0))


# ---------------------------------------------------------------- Bauteile
FARBEN = {
    "beton": (.62, .63, .64), "beton_dunkel": (.30, .31, .33), "stufe": (.40, .42, .45), "treppe": (.78, .78, .76),
    "umlauf": (.70, .67, .62), "keller": (.45, .46, .48), "stahl": (.80, .82, .84), "seil": (.90, .92, .94),
    "schwarz": (.035, .040, .050), "schwarz_hell": (.09, .10, .12), "glas": (.55, .70, .78, .16), "glas_dunkel": (.10, .14, .18, .55),
    "folie": (.90, .95, 1.0, .62), "gelaender": (.75, .85, .9, .20), "bande": (.95, .95, .95), "leiste": (.95, .80, .15), "rot": (.80, .10, .12),
    "ziegel": (.46, .23, .17), "stein": (.72, .67, .58), "putz_a": (.80, .74, .62), "putz_b": (.63, .70, .72), "putz_c": (.74, .56, .47), "putz_d": (.84, .82, .78),
    "dach": (.27, .26, .27), "fenster_an": (1.0, .82, .52), "fenster_aus": (.16, .20, .25), "laden": (1.0, .90, .72), "strasse": (.20, .21, .23), "gehweg": (.56, .55, .53),
    "gleis": (.55, .57, .60), "markierung": (.90, .90, .88), "stamm": (.30, .22, .16), "laub": (.22, .40, .18), "laterne": (1.0, .88, .66),
    "tuer": (.62, .16, .14), "trikot_a": (1.0, .48, .10), "trikot_b": (.06, .37, .84), "team_a": (1.0, .48, .10), "team_b": (.12, .44, .88), "kiosk": (.13, .15, .18), "theke": (1.0, .78, .45), "gummi": (.10, .105, .115), "spind": (.42, .30, .20), "holz": (.55, .38, .24), "abdeckung": (.50, .52, .54), "buehne": (.06, .06, .07), "strahler": (1.0, 1.0, .96),
    "lkw": (.86, .87, .88), "wuerfel": (.05, .055, .065), "netz": (.95, .95, .95, .25), "fangnetz": (.92, .95, .97, .10), "tele": (.36, .38, .41), "vorhang": (.05, .05, .06),
}
TEILE = {}


def teil(gruppe, name, farbe):
    return TEILE.setdefault((gruppe, name, farbe), ([], []))


def viereck(t, a, b, c, d):
    p, f = t; n = len(p); p += [a, b, c, d]; f += [(n, n + 1, n + 2), (n, n + 2, n + 3)]


def kasten(t, x0, x1, y0, y1, z0, z1, w=0.0, m=None):
    """Kasten; w dreht um die Hochachse durch m."""
    e = [(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    if w:
        c, s = math.cos(w), math.sin(w); mx, mz = m or ((x0 + x1) / 2, (z0 + z1) / 2)
        e = [(mx + (x - mx) * c - (z - mz) * s, y, mz + (x - mx) * s + (z - mz) * c) for x, y, z in e]
    p, f = t; n = len(p); p += e
    for a, b, c, d in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        f += [(n + a, n + b, n + c), (n + a, n + c, n + d)]


def stab(t, a, b, w):
    """Vierkantstab von a nach b, Kantenlänge w."""
    v = [b[i] - a[i] for i in range(3)]; l = math.hypot(*v) or 1; v = [q / l for q in v]
    h = (0, 1, 0) if abs(v[1]) < .9 else (1, 0, 0)
    u = [v[1] * h[2] - v[2] * h[1], v[2] * h[0] - v[0] * h[2], v[0] * h[1] - v[1] * h[0]]; l = math.hypot(*u); u = [q / l for q in u]
    s = [v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0]]
    p, f = t; n = len(p); k = w / 2
    for e in (a, b):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p.append(tuple(e[q] + (u[q] * i + s[q] * j) * k for q in range(3)))
    for i in range(4):
        j = (i + 1) % 4; f += [(n + i, n + j, n + 4 + j), (n + i, n + 4 + j, n + 4 + i)]


def band(t, unten, oben, zu=True):
    n = len(unten)
    for i in range(n if zu else n - 1):
        j = (i + 1) % n; viereck(t, unten[i], unten[j], oben[j], oben[i])


def streifen(t, d0, y0, d1, y1, welche=None):
    """Fläche zwischen zwei Ringen, blockweise."""
    for k, b in enumerate(BL):
        if welche is None or k in welche:
            m = teilung(b)
            for i in range(m):
                q = []
                for t_, d, y in ((i / m, d0, y0), ((i + 1) / m, d0, y0), ((i + 1) / m, d1, y1), (i / m, d1, y1)):
                    x, z, _ = P(b, t_, d); q.append((x, y, z))
                viereck(t, *q)


def feld(t, b, t0, t1, d0, y0, d1, y1):
    m = teilung(b)
    for i in range(m):
        a, c = t0 + (t1 - t0) * i / m, t0 + (t1 - t0) * (i + 1) / m
        q = [(P(b, s, d)[0], y, P(b, s, d)[1]) for s, d, y in ((a, d0, y0), (c, d0, y0), (c, d1, y1), (a, d1, y1))]
        viereck(t, *q)


# ---------------------------------------------------------------- Ränge
SITZE = [[], [], [], [], []]     # Rang 1 bis 4, zuletzt die Balkone der Logen
LOGEN = [0]
# SITZE je Platz:    # (x, y, z, Blickrichtung)
LAENGSTE = {}            # längste Reihe: zwischen zwei Treppen, in einer Sackgasse, größte Sitzbreite
ROLLI = []
ROLLI_BLOECKE = set()


def tor_schnitt(k, i, r):
    """Zufahrt im Osten: Blöcke 8 und 9 grenzen bei z = 0 aneinander."""
    if r == 0 and i < TOR_REIHEN and k in (8, 9):
        a = 1 - TOR_BREITE / 2 / CZ
        return (0, a) if k == 8 else (1 - a, 1)
    if r == 0 and i < TUNNEL[2] and k in (14, 17):
        a = (TUNNEL[1] - TUNNEL[0]) / (CX / 2)
        return (0, 1 - a) if k == 14 else (a, 1)
    return (0, 1)


def logen():
    """Rang 4: Logen mit Balkon, dazwischen je ein Durchgang mit Tür und Treppe zu den Sitzen; dahinter Umlauf 4."""
    Y, dg, dw, H, g = LOGE; d0 = HINTEN[3]; yr = hoehen(3)[-1]; o_ = Y + H; zuf = random.Random(11); U = lambda n, f: teil("Logen", n, f)
    bo, wa, gl, za, li, de, ho, tu, po, st = U("Boden", "holz"), U("Wände", "putz_d"), U("Glaswand", "glas"), U("Glaszaun", "gelaender"), U("Licht", "theke"), U("Decke", "beton_dunkel"), U("Möbel", "holz"), U("Türen", "tuer"), U("Polster", "schwarz_hell"), U("Treppen", "treppe")
    streifen(teil("Umlauf", "Umlauf 4", "umlauf"), dw, Y, AUSSEN, Y); deck(teil("Umlauf", "Decke unter Umlauf 4", "beton_dunkel"), 3, d0 + 1.3, Y - .4); streifen(teil("Umlauf", "Decke unter Umlauf 4", "beton_dunkel"), d0, yr - .35, d0 + 1.3, Y - .4)
    streifen(teil("Umlauf", "Kanten", "beton"), AUSSEN, Y - .4, AUSSEN, Y, VORNE); gelaender_vorn(3, Y)
    streifen(de, dg, o_, dw, o_)
    for k, b in enumerate(BL):
        o = g / laenge(b, d0)
        for t0, t1, w in ((0, o, o), (1 - o, 1, 1 - o)):        # Durchgang: Tür hinten, Treppe hinunter zur obersten Reihe
            feld(U("Durchgänge", "umlauf"), b, t0, t1, d0 + 1.3, Y, dw, Y)
            for i in range(5):
                y = yr + (Y - yr) * (i + 1) / 6; feld(st, b, t0, t1, d0 + i * .26, y - (Y - yr) / 6, d0 + i * .26, y); feld(st, b, t0, t1, d0 + i * .26, y, d0 + (i + 1) * .26, y)
            feld(st, b, t0, t1, d0 + 1.3, Y - (Y - yr) / 6, d0 + 1.3, Y); feld(wa, b, t0, t1, dw, Y + 2.1, dw, o_); quer(tu, b, w + (.06 if t0 == 0 else -.06) / laenge(b, dw), dw, dw + .65, Y, Y + 2.05)
            quer(wa, b, w, dg, dw, Y, o_); quer(za, b, w, d0, dg, Y - .2, Y + 1.05)
        n = 1 if laenge(b, 0) < 8 and b[0] == "g" else 2; kern = KERN.get(k) == 4
        if kern: feld(za, b, o, 1 - o, d0 + 1.3, Y, d0 + 1.3, Y + 1.1); feld(U("Balkonkante", "schwarz_hell"), b, o, 1 - o, d0 + 1.3, yr, d0 + 1.3, Y); feld(U("Durchgänge", "umlauf"), b, o, 1 - o, d0 + 1.3, Y, KERN_D[0], Y); feld(wa, b, o, 1 - o, dg, Y, dg, o_)
        for u, v in ((o, 1.45 / laenge(b, 24)), (1 - 1.45 / laenge(b, 24), 1 - o)) if kern else ():
            feld(U("Durchgänge", "umlauf"), b, u, v, KERN_D[0], Y, dw, Y); feld(wa, b, u, v, dw, Y + 2.1, dw, o_)
        if kern: feld(wa, b, 1.45 / laenge(b, 24), 1 - 1.45 / laenge(b, 24), dw, Y, dw, o_)
        for j in range(0 if kern else n):
            wc, regie = k in WC_OBEN and j == (k == 15), (k, j) == REGIE; LOGEN[0] += not (wc or regie)
            t0, t1 = o + (1 - 2 * o) * j / n, o + (1 - 2 * o) * (j + 1) / n; m = (t0 + t1) / 2; f = lambda e, d=24: e / laenge(b, d)
            if j: quer(wa, b, t0, dg, dw, Y, o_); quer(za, b, t0, d0, dg, Y, Y + 1.05)
            feld(bo, b, t0, t1, d0, Y, dw, Y); feld(U("Balkonkante", "schwarz_hell"), b, t0, t1, d0, yr, d0, Y); feld(za, b, t0, t1, d0 + .03, Y, d0 + .03, Y + .95); feld(U("Handlauf", "stahl"), b, t0, t1, d0 + .02, Y + .95, d0 + .02, Y + 1.02); feld(U("Handlauf", "stahl"), b, t0, t1, d0, Y + 1.02, d0 + .06, Y + 1.02)
            if regie or wc: feld(gl if regie else wa, b, m - f(.9), m + f(.9), dg, Y, dg, o_)
            for u, v in ((t0, m - f(.9)), (m + f(.9), t1)): feld(wa if wc else gl, b, u, v, dg, Y, dg, o_)        # Schiebetür in der Mitte offen
            feld(wa, b, t0, m - f(.5), dw, Y, dw, o_); feld(wa, b, m + f(.5), t1, dw, Y, dw, o_); feld(wa, b, m - f(.5), m + f(.5), dw, Y + 2.1, dw, o_); feld(ho, b, m - f(.5), m + f(.5), dw + .02, Y, dw + .02, Y + 2.1)
            feld(li, b, t0 + f(.5), t1 - f(.5), 23.7, o_ - .04, 23.85, o_ - .04)
            if wc or regie: schild(b, m - f(1.3), m + f(1.3), dw + .06, Y + 2.12, Y + 2.42, 14 if wc else 37)
            if wc:
                a_, c_ = P(b, t0, dg), P(b, t1, dw); wc_raum(lambda t, *q: kasten(t, *q), min(a_[0], c_[0]) + .1, max(a_[0], c_[0]) - .1, Y, min(a_[1], c_[1]) + .1, max(a_[1], c_[1]) - .1); continue
            if regie:       # Regie für Würfel, Bänder und Boden: zwei Pultreihen vor der Scheibe, Bildschirme
                for q, y in ((22.75, .74), (24.3, .92)):
                    feld(po, b, t0 + f(.3), t1 - f(.3), q, Y + y, q + .55, Y + y); feld(po, b, t0 + f(.3), t1 - f(.3), q, Y, q, Y + y)
                    for i in range(6):
                        c = t0 + (t1 - t0) * (i + .5) / 6; feld(U("Regiebildschirme", ("team_b", "leiste", "team_a")[(i + int(q)) % 3]), b, c - f(.27), c + f(.27), q + .13, Y + y + .1, q + .13, Y + y + .42); feld(po, b, c - f(.3), c + f(.3), q + .11, Y + y + .05, q + .11, Y + y + .46)
                for i in range(5): x, z, r = P(b, t0 + (t1 - t0) * (i + .5) / 5, 23.75 if i % 2 else 25.0); MENSCHEN.append((x, Y, z, math.atan2(-r[0], -r[1])))
                continue
            u, v = t0 + f(.25), m - f(.8); feld(ho, b, u, v, dw - .6, Y, dw - .6, Y + .95); feld(ho, b, u, v, dw - .62, Y + .95, dw - .1, Y + .95)      # Theke
            u, v = m + f(.8), t1 - f(.25); feld(po, b, u, v, dw - .9, Y, dw - .9, Y + .42); feld(po, b, u, v, dw - .9, Y + .42, dw - .2, Y + .42); feld(po, b, u, v, dw - .2, Y + .42, dw - .1, Y + .9)      # Sofa
            W = (t1 - t0) * laenge(b, d0 + .55); q = int((W - .4) / .6)
            for i in range(q):
                x, z, r = P(b, m + (i - (q - 1) / 2) * .6 / laenge(b, d0 + .55), d0 + .55); SITZE[4].append((x, Y, z, math.atan2(-r[0], -r[1])))
            for i in range(zuf.choice((1, 2, 2, 3))):
                x, z, r = P(b, zuf.uniform(t0 + f(.6), t1 - f(.6)), zuf.uniform(22.8, 24.1)); MENSCHEN.append((x, Y, z, zuf.uniform(-3.1, 3.1)))
    for _ in range(40):
        x, z, r = P(BL[zuf.randrange(28)], zuf.uniform(.1, .9), zuf.uniform(25.9, 26.9)); MENSCHEN.append((x, Y, z, zuf.uniform(-3.1, 3.1)))


def treppe(j, r, i):
    """Treppe an der Blockgrenze j in Reihe i: von, bis in Metern längs der Reihe, gemessen ab der Grenze. None, wo Tor oder Tunnel liegen."""
    j %= 28
    if r == 3: return -ZWISCHEN / 2, ZWISCHEN / 2             # jede Treppe hat ihre eigene Tür zwischen zwei Logen
    if j % 2 == 0: return -GANG / 2, GANG / 2
    if r == 0 and j == 9 and i < TOR_REIHEN: return None
    if r == 0 and j == 15: return .1, .1 + ZWISCHEN          # neben dem Spielertunnel
    if r == 0 and j == 17: return -.1 - ZWISCHEN, -.1
    return -ZWISCHEN / 2, ZWISCHEN / 2


def raenge():
    offen = ROLLSTUHL
    for r, (d0, _, _) in enumerate(RAENGE):
        stufe, gang = teil("Schale", f"Rang {r + 1}", "stufe"), teil("Schale", f"Treppen Rang {r + 1}", "treppe")
        Y = hoehen(r); u = .2 if r == 3 else .35; vor = Y[0] - (1.2 if r == 0 else u)
        for i, y in enumerate(Y):
            d = d0 + i * REIHE
            for k, b in enumerate(BL):
                t0, t1 = tor_schnitt(k, i, r)
                feld(stufe, b, t0, t1, d, vor, d, y); feld(stufe, b, t0, t1, d, y, d + REIHE, y)
                # Treppe am Blockanfang, halbe Stufen; schmale Zwischentreppen enden oben an der Wand
                tr = treppe(k, r, i)
                if i and tr and treppe(k, r, i - 1):
                    x, z, n = P(b, 0, d - .2); m = (tr[0] + tr[1]) / 2; B = (tr[1] - tr[0]) / 2
                    if b[0] == "g": q = laenge(b, 0); x += (b[2][0] - b[1][0]) / q * m; z += (b[2][1] - b[1][1]) / q * m
                    w = math.atan2(n[1], n[0]); h = (y + Y[i - 1]) / 2
                    kasten(gang, x - .2, x + .2, Y[i - 1], h, z - B, z + B, w)
                if r == 2 and i == len(Y) - 1: continue      # freier Gang hinter Rang 3
                # Sitze
                zu = (t0, t1) != (0, 1); e = treppe(k + 1, r, i)
                lo = .5 if t0 else max(0, tr[1]) + .03 if tr else .5; hi = .5 if t1 < 1 else max(0, -e[0]) + .03 if e else .5
                if r == 3 and i % 2: lo += SITZ / 2; hi += SITZ / 2      # auf Lücke, damit man zwischen den Köpfen hindurchsieht
                L = laenge(b, d + .5) * (t1 - t0) - lo - hi
                rolli = r == 0 and i == len(Y) - 1 and offen > 0 and not (k in (8, 9))
                pr = r == 1 and i in PRESSE_REIHEN and k in PRESSE_BLOECKE
                if pr and i > PRESSE_REIHEN[0]: lo, hi = (lo + 2.3, hi) if k == 2 else (lo, hi + 2.3)      # neben der Mitteltreppe stehen die Kameras
                L = laenge(b, d + .5) * (t1 - t0) - lo - hi
                w = 1.5 if rolli else 1.0 if pr else SITZ
                m = max(0, int(L / w + 1e-6)); voll = REIHE_MAX[1 if zu else 0]
                if m > voll and not rolli:
                    if zu:          # neben Tor und Tunnel bleibt der Rest der Reihe frei
                        if t0: lo += L - voll * w
                        else: hi += L - voll * w
                    else: w = L / voll
                    m = voll
                if not rolli: LAENGSTE[zu] = max(LAENGSTE.get(zu, 0), m); LAENGSTE["breite"] = max(LAENGSTE.get("breite", 0), 0 if pr else w)
                if rolli:
                    m = min(m, offen); offen -= m; ROLLI_BLOECKE.add(k)
                for s in range(m):
                    t = t0 + (t1 - t0) * .5 + ((lo - hi) / 2 + (s - (m - 1) / 2) * w) / laenge(b, d + .5)
                    x, z, n = P(b, t, d + .5)
                    (ROLLI if rolli else PRESSE if pr else SITZE[r]).append((x, y, z, math.atan2(-n[0], -n[1])))
                    if r < 2 and not rolli and k in HEIM + GAST_: KURVE[k in GAST_].add(SITZE[r][-1])
                g = 0 if k in HEIM else 1 if k in GAST_ else None
                if g is not None and r < 2 and not rolli:      # bei Eishockey und Handball: zwei Reihen Stehende auf halben Stufen
                    n_ = int(m * STEH_JE_SITZ); h = (Y[i + 1] - y) / 2 if i + 1 < len(Y) else .2
                    for s in range(n_):
                        q = s % 2; x, z, n = P(b, .5 * (t0 + t1) + ((lo - hi) / 2 + ((s + .5) / n_ - .5) * m * w) / laenge(b, d + .5), d + (.62 if q else .22)); STEHER[g].append((x, y + (h if q else 0), z, math.atan2(-n[0], -n[1]), r))
                if pr:
                    c = [t0 + (t1 - t0) * .5 + ((lo - hi) / 2 + v * m * w / 2) / laenge(b, d) for v in (-1, 1)]; ti = teil("Schale", "Pressetische", "holz")
                    feld(ti, b, *c, d + .02, y + .72, d + .36, y + .72); feld(ti, b, *c, d + .02, y + .4, d + .02, y + .74)
                    for s in range(m): c = P(b, .5 + ((lo - hi) / 2 + (s - (m - 1) / 2) * w) / laenge(b, d), d + .1); kasten(teil("Schale", "Pressebildschirme", "schwarz"), c[0] - .2, c[0] + .2, y + .74, y + .98, c[1] - .015, c[1] + .015)
            vor = y
        # Unterseite und Rückwand
        if r:
            streifen(teil("Schale", "Unterseiten", "beton_dunkel"), d0, Y[0] - u, HINTEN[r], Y[-1] - .35)
        else:
            streifen(teil("Schale", "Unterseiten", "beton_dunkel"), HINTEN[0], 0, HINTEN[0], Y[-1] - .4, set(range(28)) - {8, 9, 14, 17})
            for k in (14, 17): feld(teil("Schale", "Unterseiten", "beton_dunkel"), BL[k], *tor_schnitt(k, 0, 0), HINTEN[0], 0, HINTEN[0], Y[-1] - .4)
        # Glasbrüstung über dem LED-Band
        g = teil("Schale", "Brüstungen", "gelaender")
        streifen(g, d0 - .04, Y[0] + (.0 if r == 0 else .12), d0 - .04, Y[0] + .95, set(range(28)) - ({8, 9, 14, 17} if r == 0 else set()))
        for k in (14, 17) if r == 0 else (): feld(g, BL[k], *tor_schnitt(k, 0, 0), d0 - .04, Y[0], d0 - .04, Y[0] + .95)
    # Wand der Zufahrt
    w = teil("Schale", "Zufahrt", "beton"); h = hoehen(0)[TOR_REIHEN] - .3; x1 = HX + HINTEN[0] + 17.1
    for s in (-1, 1):
        kasten(w, HX, HX + HINTEN[0], 0, .02, s * 3 - .01, s * 3 + .01)
        for i, y in enumerate(hoehen(0)[:TOR_REIHEN]):
            kasten(w, HX + i * REIHE, HX + (i + 1) * REIHE, 0, y, s * 3 - .1, s * 3 + .1)
    kasten(w, HX + TOR_REIHEN * REIHE, x1, h - .25, h, -3.1, 3.1)
    kasten(w, HX + TOR_REIHEN * REIHE, HX + TOR_REIHEN * REIHE + .2, h, hoehen(0)[TOR_REIHEN], -3.1, 3.1)
    kabinen(); kaelte(); logen()


def kaelte():
    """Eis und Kälte neben der Zufahrt: Kälteanlage, zwei Eismaschinen, Schneegrube und das Lager der Banden."""
    x0, x1, z0, z1 = KAELTE; H = 3.2; U = lambda n, f: teil("Umlauf", n, f)
    w, st, ws, sw, bl, li = U("Raum für Eis und Kälte", "putz_d"), U("Kälteanlage", "stahl"), U("Eismaschinen", "bande"), U("Eismaschinen", "schwarz_hell"), U("Eismaschinen", "team_b"), U("Kabinenlicht", "strahler")
    kasten(w, x0 - .1, x0, 0, H, z0, z1); kasten(w, x1, x1 + .1, 0, H, z0, z1); kasten(w, x0 - .1, x1 + .1, 0, H, z1, z1 + .1); kasten(w, x0 - .1, x1 + .1, H, H + .1, z0, z1 + .1)
    kasten(w, x0, x0 + 1.2, 0, H, z0, z0 + .1); kasten(w, x1 - 1.6, x1, 0, H, z0, z0 + .1); kasten(w, x0 + 1.2, x1 - 1.6, 2.8, H, z0, z0 + .1)      # breites Tor zur Zufahrt
    for z in (6, 10, 13.6): kasten(li, x0 + 1, x1 - 1, H - .05, H, z - .06, z + .06)
    for x in (x1 - 6.8, x1 - 3.4):      # Eismaschinen, Bug zur Zufahrt
        kasten(sw, x - .95, x + .95, .12, .5, 5.2, 9.2); kasten(ws, x - 1.05, x + 1.05, .5, 1.25, 5.0, 9.3); kasten(bl, x - 1.06, x + 1.06, .8, .95, 4.99, 9.31)
        kasten(ws, x - 1.0, x + 1.0, 1.25, 2.1, 4.9, 7.7); kasten(sw, x - .35, x + .35, 1.25, 1.75, 8.3, 8.8); kasten(sw, x - .35, x + .35, 1.75, 2.2, 8.7, 8.8); kasten(sw, x - 1.15, x + 1.15, .02, .3, 9.3, 10.1)
        for a in (-1, 1):
            for z in (5.9, 8.4): kasten(sw, *sorted((x + a * .8, x + a * 1.08)), 0, .75, z - .37, z + .37)
    for i in range(3):                  # Verdichter mit Kessel, Leitungen zum Unterbau des LED-Bodens
        z = 6.4 + i * 2.9; kasten(sw, x0 + .4, x0 + 2.4, 0, .25, z - 1, z + 1); kasten(st, x0 + .6, x0 + 2.2, .25, 1.15, z - .9, z + .9); kasten(bl, x0 + .8, x0 + 1.6, 1.15, 1.75, z - .5, z + .3); stab(st, (x0 + 1.2, 1.7, z + .5), (x0 + 1.2, 2.6, z + .5), .14)
    for i, y in enumerate((2.6, 2.35)):
        q = U("Kälteleitungen", "stahl"); stab(q, (x0 + 1.2 - i * .4, y, 4.2), (x0 + 1.2 - i * .4, y, 13), .16); a = x0 - .35 - i * .3; b = 4.2 + i * .35
        stab(q, (x0 + 1.2 - i * .4, y, b), (a, y, b), .16); stab(q, (a, y, b), (a, .15, b), .16); stab(q, (a, .15, b), (HX - ABSTAND, .15, b), .16)
    kasten(sw, x1 - 3.6, x1 - .4, 0, .12, z1 - 3.4, z1 - .4); kasten(ws, x1 - 3.4, x1 - .6, .12, .4, z1 - 3.2, z1 - .6); kasten(ws, x1 - 2.8, x1 - 1.2, .4, .75, z1 - 2.6, z1 - 1.1)      # Schneegrube
    for i in range(9): kasten(U("Bandenlager", "bande"), x1 - 7.6, x1 - 4.6, .1, 1.2, z1 - 2.4 + i * .22, z1 - 2.28 + i * .22)


def kabinen():
    """Je Team ein Tunnel unter Rang 1 und daneben die Umkleide. Links Heim, rechts Gast."""
    a, b, n = TUNNEL; k0, k1, d0, d1 = KABINE; Y = hoehen(0); h = Y[n] - .3; H = 3.0; z = lambda d: -HZ - d
    w, g, m = teil("Schale", "Spielertunnel", "beton"), teil("Schale", "Tunnelgeländer", "gelaender"), teil("Umlauf", "Gummimatten", "gummi")
    li, ho, sp = teil("Umlauf", "Kabinenlicht", "strahler"), teil("Umlauf", "Kabinenbänke", "holz"), teil("Umlauf", "Spinde", "spind")
    for s in (-1, 1):
        q = lambda t, x0, x1, y0, y1, e0, e1: kasten(t, *sorted((s * x0, s * x1)), y0, y1, z(e1), z(e0))
        farbe = "team_a" if s < 0 else "team_b"; f = teil("Umlauf", "Teamfarben", farbe)
        for x in (a, b):
            for i in range(n):
                q(w, x - .08, x + .08, 0, Y[i], i * REIHE, (i + 1) * REIHE); q(g, x - .02, x + .02, Y[i], Y[i] + .95, i * REIHE, (i + 1) * REIHE)
            q(w, x - .08, x + .08, 0, h, n * REIHE, HINTEN[0]); q(f, x + (.09 if x == a else -.11), x + (.11 if x == a else -.09), 1.25, 1.45, .2, HINTEN[0])
        q(w, a - .08, b + .08, h, Y[n], n * REIHE, n * REIHE + .2); q(w, a - .08, b + .08, h, h + .2, n * REIHE, HINTEN[0]); q(g, a, b, Y[n], Y[n] + .95, n * REIHE - .02, n * REIHE + .02)
        q(li, (a + b) / 2 - .06, (a + b) / 2 + .06, h - .06, h, n * REIHE + .3, HINTEN[0])
        # Matte: vom Spielfeldrand über eine flache Rampe bis vor die Umkleide
        X0, X1 = s * (a + .3), s * (b - .3)
        viereck(m, (X0, BODEN_HOEHE, z(-ABSTAND + .2)), (X1, BODEN_HOEHE, z(-ABSTAND + .2)), (X1, BODEN_HOEHE, z(0)), (X0, BODEN_HOEHE, z(0)))
        viereck(m, (X0, BODEN_HOEHE, z(0)), (X1, BODEN_HOEHE, z(0)), (X1, .01, z(5.4)), (X0, .01, z(5.4))); viereck(m, (X0, .01, z(5.4)), (X1, .01, z(5.4)), (X1, .01, z(d1)), (X0, .01, z(d1)))
        r = teil("Umlauf", "Rampe im Tunnel", "keller"); viereck(r, (s * a, BODEN_HOEHE - .02, z(0)), (s * b, BODEN_HOEHE - .02, z(0)), (s * b, -.01, z(5.4)), (s * a, -.01, z(5.4)))
        # Gang und Umkleide
        c = teil("Umlauf", "Umkleiden", "putz_d"); t0, t1 = 14.0, 15.4
        q(c, b - .08, b + .08, 0, H, HINTEN[0], d1); q(c, k1, k1 + .2, 0, H, d0, t0); q(c, k1, k1 + .2, 0, H, t1, d1); q(c, k1, k1 + .2, 2.3, H, t0, t1)
        q(c, k0 - .1, k0, 0, H, d0, d1); q(c, k0 - .1, k1 + .2, 0, H, d0 - .1, d0); q(c, k0 - .1, k1 + .2, 0, H, d1, d1 + .1); q(c, k0 - .1, b + .08, H, H + .1, HINTEN[0], d1 + .1)
        q(f, k0, k1, 0, .015, d0, d1); q(m, k0 + 1.5, k1 - .01, .015, .025, d0 + 1.5, d1 - 1.5); q(f, b - .1, b - .08, 1.25, 1.45, HINTEN[0], d1)
        for e in (d0 + 2.4, d1 - 2.4): q(li, k0 + 1.5, k1 - 1.5, H - .05, H, e - .08, e + .08)
        q(li, (a + b) / 2 - .06, (a + b) / 2 + .06, H - .05, H, HINTEN[0] + .3, d1)
        # Plätze an drei Wänden: Bank, Spind, Trikot
        for e, v in ((d0, 1), (d1, -1)):
            q(ho, k0 + .1, k1 - .1, .42, .47, *sorted((e, e + v * .5))); i = 0
            while k0 + .1 + i * .85 < k1 - .1:
                x = k0 + .1 + i * .85; q(sp, x - .02, x + .02, .47, 2.1, *sorted((e, e + v * .45))); i += 1
                if x + .85 < k1: q(f, x + .2, x + .65, 1.05, 1.65, *sorted((e + v * .1, e + v * .16)))
            q(sp, k0 + .1, k1 - .1, 2.1, 2.14, *sorted((e, e + v * .5)))
        q(ho, k0, k0 + .5, .42, .47, d0 + .5, d1 - .5); q(sp, k0, k0 + .5, 2.1, 2.14, d0 + .5, d1 - .5)
        for i in range(10):
            e = d0 + .55 + i * .83; q(sp, k0, k0 + .45, .47, 2.1, e - .02, e + .02)
            if i < 9: q(f, k0 + .1, k0 + .16, 1.05, 1.65, e + .2, e + .63)
        # Schilder
        x = s * (k1 + .23); e = [z(t0 - .1), z(t1 + .1)] if s > 0 else [z(t1 + .1), z(t0 - .1)]; nr = 29 if s < 0 else 30
        SCHILDER.append([round(v, 2) for v in (x, e[0], x, e[1], 2.38, 2.58)] + [nr])
        l, r_ = sorted((s * (a + .3), s * (b - .3))); SCHILDER.append([round(v, 2) for v in (l, z(n * REIHE) + .03, r_, z(n * REIHE) + .03, h - .02, h + .28)] + [nr])
        SCHILDER.append([round(v, 2) for v in (r_ - .6, z(HINTEN[0]) - .05, l + .6, z(HINTEN[0]) - .05, h - .34, h - .1)] + [31])


# ---------------------------------------------------------------- Umläufe
MENSCHEN = []            # (x, y, z, Richtung) auf Umläufen und Straße


SCHILDER = []            # (x0, z0, x1, z1, y0, y1, Nummer im Schilderbild)
BUDEN = [0, 0, 0]        # Imbissbuden je Umlauf
FANSHOP = {1: ("Handball", "trikot_a", 12), 2: ("Eishockey", "trikot_b", 13)}   # Block: Sport, links und rechts der Mitteltür


def quer(t, b, s, d0, d1, y0, y1, y2=None):
    """Senkrechte Wand quer zum Umlauf."""
    p, q = P(b, s, d0), P(b, s, d1); viereck(t, (p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y2 or y1, q[1]), (p[0], y1, p[1]))


def schild(b, t0, t1, d, y0, y1, nr):
    p, q = P(b, t0, d), P(b, t1, d); SCHILDER.append([round(v, 2) for v in (p[0], p[1], q[0], q[1], y0, y1)] + [nr])


def wand_und_buden(r, y, zuf):
    """Wand zwischen Umlauf und Rang. Davor stehen die Buden ohne Lücke, unterbrochen nur von den Türen."""
    dw, kd = WAND[r], BUDE[r]; h, hb = (3.0, 2.9, 2.9)[r], (2.45, 2.08, 2.9)[r]      # Höhe vorn und an der Wand
    wa, ko, th = teil("Umlauf", f"Wand hinter Rang {r + 1}", "schwarz_hell"), teil("Umlauf", f"Imbissbuden Umlauf {r + 1}", "kiosk"), teil("Umlauf", f"Budenlicht Umlauf {r + 1}", "theke")
    br, tl = teil("Umlauf", f"Tresen Umlauf {r + 1}", "holz"), teil("Umlauf", f"Türflügel Umlauf {r + 1}", "tuer")
    if r == 0:      # bis unter die Schräge von Rang 2
        d1, Y = RAENGE[1][0], hoehen(1); oben = Y[0] - .35 + (Y[-1] - Y[0]) * (dw - d1) / (HINTEN[1] - d1)
    elif r == 1: oben = RAENGE[2][1] - .35      # Unterkante von Rang 3
    else: oben = LOGE[0] - .4      # Unterkante von Umlauf 4
    for k, b in enumerate(BL):
        L = laenge(b, dw); o = (TUER / 2) / L; a, c = (o, 1) if k % 2 == 0 else (0, 1 - o); auf = (0, o) if k % 2 == 0 else (1 - o, 1)
        feld(wa, b, a, c, dw, y, dw, oben); feld(wa, b, *auf, dw, y + 2.08, dw, oben)
        kante = a if k % 2 == 0 else c
        quer(ko, b, kante, dw, kd, y, y + hb, y + h); quer(tl, b, kante + (.06 if k % 2 else -.06) / L, dw, dw + 1.15, y, y + 2.05)
        if k % 2 == 0:      # Schild über der Tür, von Mitte zu beiden Seiten
            v = BL[k - 1]; ov = TUER / 2 / laenge(v, dw); p, q = P(v, 1 - ov, kd), P(b, o, kd)
            SCHILDER.append([round(w, 2) for w in (p[0], p[1], q[0], q[1], y + h - .55, y + h - .05)] + [15 + k // 2])
        if k in FANSHOP:
            sport, trikot, nr = FANSHOP[k]; li, tr = teil("Umlauf", f"Fanshop {sport} Umlauf {r + 1}", "laden"), teil("Umlauf", f"Trikots {sport} Umlauf {r + 1}", trikot)
            feld(li, b, a, c, dw + .1, y, dw + .1, y + hb - .05)
            m = int((c - a) * L / .75)
            for i in range(m):
                t = a + (c - a) * (i + .5) / m
                for y0 in (y + .35, y + 1.3):
                    f = lambda e: e / L
                    feld(tr, b, t - f(.19), t + f(.19), dw + .18, y0, dw + .18, y0 + .62); feld(tr, b, t - f(.31), t + f(.31), dw + .17, y0 + .4, dw + .17, y0 + .62)
            gl = teil("Umlauf", f"Fanshop Glas Umlauf {r + 1}", "gelaender"); mi = (a + c) / 2; w = 1.1 / L
            for u, v in ((a, mi - w), (mi + w, c)): feld(gl, b, u, v, kd, y, kd, y + h - .6)
            for u, v in ((a + 1.2 / L, mi - 1.6 / L), (mi + 1.6 / L, c - 1.2 / L)):      # Verkaufstische
                m2 = (dw + kd) / 2 + .3; feld(br, b, u, v, m2, y + .9, m2 + .5, y + .9); feld(br, b, u, v, m2 + .5, y, m2 + .5, y + .9)
            feld(ko, b, a, c, kd + .02, y + h - .6, kd + .02, y + h); schild(b, mi - 3.2 / L, mi + 3.2 / L, kd + .06, y + h - .57, y + h - .03, nr)
            quer(ko, b, 0 if k % 2 else 1, dw, kd, y, y + hb, y + h)
            for i in range(4):
                x, z, n = P(b, zuf.uniform(a + .1, c - .1), kd - .5); MENSCHEN.append((x, y, z, math.atan2(-n[0], -n[1])))
        elif r == 2 and k in KERN: continue           # hier steht das Treppenhaus
        elif r == 2 and k in WC_OBEN:
            M = lambda e: e / L; mi = (a + c) / 2; feld(ko, b, a, mi - M(.7), kd, y, kd, y + h); feld(ko, b, mi + M(.7), c, kd, y, kd, y + h); feld(ko, b, mi - M(.7), mi + M(.7), kd, y + 2.1, kd, y + h); quer(ko, b, 0 if k % 2 else 1, dw, kd, y, y + hb, y + h)
            schild(b, mi - M(1.7), mi + M(1.7), kd + .06, y + h - .55, y + h - .05, 14); p, q = P(b, a, dw), P(b, c, kd)
            wc_raum(lambda t, *w: kasten(t, *w), min(p[0], q[0]) + .1, max(p[0], q[0]) - .1, y, min(p[1], q[1]) + .1, max(p[1], q[1]) - .1)
        else:
            m = max(2, round((c - a) * L / 4.7)); BUDEN[r] += m
            for i in range(m):
                t0, t1 = a + (c - a) * i / m, a + (c - a) * (i + 1) / m; mi = (t0 + t1) / 2
                feld(ko, b, t0, t1, kd, y, kd, y + 1.05); feld(br, b, t0, t1, kd + .12, y + 1.06, kd - .5, y + 1.06)
                feld(th, b, t0, t1, kd - 1.5, y + 1.0, kd - 1.5, y + h - .6); feld(ko, b, t0, t1, kd + .02, y + h - .6, kd + .02, y + h)
                quer(ko, b, t0, dw, kd, y, y + hb, y + h); quer(ko, b, t1, dw, kd, y, y + hb, y + h)
                schild(b, mi - 1.7 / L, mi + 1.7 / L, kd + .06, y + h - .55, y + h - .05, (k * 5 + i * 7 + r * 3) % 12)
                x, z, n = P(b, mi + zuf.uniform(-.8, .8) / L, kd - .8); MENSCHEN.append((x, y, z, math.atan2(n[0], n[1])))
                for j in range(zuf.choice((0, 0, 1, 2, 3)) if r < 2 else zuf.choice((0, 0, 1))):
                    x, z, n = P(b, mi + zuf.uniform(-.3, .3) / L, kd + .65 + j * .75); MENSCHEN.append((x, y, z, math.atan2(-n[0], -n[1])))
        feld(ko, b, a, c, dw, y + hb, kd + .02, y + h)


def umlaeufe():
    zuf = random.Random(7)
    for r, y in enumerate(UMLAUF):
        d0 = HINTEN[r]
        deck(teil("Umlauf", f"Umlauf {r + 1}", "umlauf"), r, d0, y); deck(teil("Umlauf", f"Decke unter Umlauf {r + 1}", "beton_dunkel"), r, d0, y - .4)
        streifen(teil("Umlauf", "Kanten", "beton"), AUSSEN, y - .4, AUSSEN, y, VORNE)
        if r:
            gelaender_vorn(r, y)
        wand_und_buden(r, y, zuf)
        # Toiletten als Inseln auf den breiten Umläufen
        if r < 2:
            kd, kt = [(20.6, 3.2), (24.9, 2.4)][r]; ko = teil("Umlauf", f"Toiletten Umlauf {r + 1}", "kiosk"); kh = 2.7
            for k, b in enumerate(BL):
                if k in WC_INSEL:
                    e = .55 if k == 9 else .8       # neben dem Zaun des Gästeblocks kürzer
                    for d in (kd, kd + kt): feld(ko, b, .2, e, d, y, d, y + kh)
                    feld(ko, b, .2, e, kd, y + kh, kd + kt, y + kh)
                    for t in (.2, e): quer(ko, b, t, kd, kd + kt, y, y + kh)
                    schild(b, e - .1, .3, kd - .04, y + 2.0, y + 2.5, 14); schild(b, .3, e - .1, kd + kt + .04, y + 2.0, y + 2.5, 14)
        # Menschen
        for _ in range((190, 110, 70)[r]):
            b = BL[zuf.randrange(28)]; d = zuf.uniform(*[(16.2, 20.2), (21.6, 24.5), (25.6, 27.0)][r])
            t = zuf.random(); x, z, n = P(b, t, d)
            if not im_weg(b, t, d): MENSCHEN.append((x, y, z, zuf.uniform(-3.1, 3.1)))
    # Stützen
    st = teil("Umlauf", "Stützen", "beton")
    for k, b in enumerate(BL):
        for d, y1 in ((23.0, SEIL_RAND - 1), (AUSSEN - .6, DECKE)):
            if d < 25 and k in KERN: continue      # das Treppenhaus trägt selbst
            x, z, _ = P(b, .5 if d < 25 else 0, d); kasten(st, x - .3, x + .3, 0, y1, z - .3, z + .3)
    # Untergeschoss
    kasten(teil("Umlauf", "Sohle", "keller"), -HX - 27.6, HX + 27.6, -.7, -.3, -HZ - 27.6, HZ + 27.6)
    streifen(teil("Umlauf", "Boden Untergeschoss", "keller"), -ABSTAND, -.01, AUSSEN, -.01)
    streifen(teil("Umlauf", "Kellerwand", "keller"), AUSSEN, 0, AUSSEN, STRASSE - .4, set(range(28)) - {14, 15})
    kw = teil("Umlauf", "Kabinen", "beton")
    for k, b in enumerate(BL):
        if k in (0, 1, 2, 3, 7, 8, 9, 10) or 13 <= k <= 17:      # frei für die Räume im Untergeschoss
            continue
        x, z, _ = P(b, .5, 12.5); a, c = P(b, .5, 12.5), P(b, .5, 20)
        stab_ = [(a[0], 0, a[1]), (c[0], 0, c[1]), (c[0], 3.2, c[1]), (a[0], 3.2, a[1])]; viereck(kw, *stab_)
        feld(kw, b, 0, .4, 20, 0, 20, 3.2); feld(kw, b, .55, 1, 20, 0, 20, 3.2)



# ---------------------------------------------------------------- Treppenhäuser, Aufzüge, Räume
KOPF = (45.0, 59.5, 34.0, 48.3)     # Kopfbau: von x, bis x, von z, bis z (gespiegelt)
KOPF_LAUF = (34.3, 36.7, 41.1, 43.5)   # z-Anfang der vier geraden Treppen je Kopfbau, jede 2,40 m breit; dazwischen ein Flur
KERN = {6: 3, 10: 3, 12: 4, 19: 4, 21: 3, 25: 3}   # Treppenhäuser an den Ecken: Block, oberster Umlauf; je zwei gegenläufige Treppen von 1,20 m
KERN_D = (22.8, 24.0, 25.2)         # innen, Mitte, außen (Abstand von der ersten Reihe)
EBENE = UMLAUF + [LOGE[0]]
WC_OBEN = (15, 16)                  # Blöcke mit Toiletten auf Umlauf 3 und 4 an der Rückseite
WC_INSEL = (7, 9, 11, 13, 15, 16, 18, 20, 22, 24)
REGIE = (2, 0)                      # Block und Nummer der Loge, in der die Regie sitzt
PRESSE_REIHEN, PRESSE_BLOECKE = (4, 5, 6), (1, 2)      # Rang 2, Mitte der Längsseite
HEIM, GAST_ = (21, 22, 23, 24), (10, 11)            # Stehplätze in Rang 1 und 2
STEH_JE_SITZ = 1.5                  # die Vorschrift ließe 2 zu (zwei Besucher je Meter Stufenreihe, halbe Stufen); so passen die Türen
PRESSE, KURVE, STEHER = [], [set(), set()], [[], []]


def tafel(x0, z0, x1, z1, y0, y1, nr):
    """Schild; (x0, z0) liegt für den Leser links."""
    SCHILDER.append([round(v, 2) for v in (x0, z0, x1, z1, y0, y1)] + [nr])


def lauf(t, u, f, s0, s1, y0, y1, podest):
    """Treppe von s0 nach s1 mit einem Zwischenpodest; f(s, q) gibt den Punkt, q = 0 und 1 sind die Seiten."""
    n = math.ceil((y1 - y0) / .178); h = (y1 - y0) / n; v = 1 if s1 > s0 else -1; s = s0; m = n // 2
    p = lambda a, q, y: (f(a, q)[0], y, f(a, q)[1])
    unten = [(s0, y0)]
    for i in range(n):
        y = y0 + i * h; e = s + v * (.28 + (podest if i == m - 1 else 0))
        if i == n - 1: e = s1
        viereck(t, p(s, 0, y), p(s, 1, y), p(s, 1, y + h), p(s, 0, y + h))
        for j in range(k := max(1, round(abs(e - s) / 1.2))):
            a, b = s + (e - s) * j / k, s + (e - s) * (j + 1) / k; viereck(t, p(a, 0, y + h), p(a, 1, y + h), p(b, 1, y + h), p(b, 0, y + h))
        s = e
        if i % 4 == 3 or i in (m - 1, n - 1): unten.append((s, y + h))
    for (a, ya), (b, yb) in zip(unten, unten[1:]):
        d = .3; viereck(u, p(a, 0, ya - d), p(a, 1, ya - d), p(b, 1, yb - d), p(b, 0, yb - d))
        for q in (0, 1): viereck(u, p(a, q, ya - d), p(b, q, yb - d), p(b, q, yb), p(a, q, ya))


def loch(k, r):
    """Öffnung im Boden von Umlauf r + 1 im Block k: t von, t bis, Abstand von, bis."""
    if r and k in KERN and r < KERN[k]:
        L = laenge(BL[k], KERN_D[1]); return 1.45 / L, 1 - 1.45 / L, KERN_D[0], KERN_D[2]
    if r == 1 and k in (14, 17): return (.03, .985, 25.0, 27.4) if k == 14 else (.015, .97, 25.0, 27.4)


def deck(t, r, d0, y):
    """Boden eines Umlaufs mit den Öffnungen der Treppen."""
    for k, b in enumerate(BL):
        o = loch(k, r)
        if not o: feld(t, b, 0, 1, d0, y, AUSSEN, y); continue
        a, c, e, g = o
        if d0 < e: feld(t, b, 0, 1, d0, y, e, y)
        feld(t, b, 0, a, max(d0, e), y, g, y); feld(t, b, c, 1, max(d0, e), y, g, y); feld(t, b, 0, 1, g, y, AUSSEN, y)


LUECKEN = {1: [(17.6, 20.9), (4.9, 8.1), (34.6, 46)], 2: [(17, 20.2), (4.9, 8.1), (34.6, 46)], 3: [(13.7, 16.9), (24, 46)]}   # Öffnungen im Geländer zum Foyer, |x| von, bis
def gelaender_vorn(r, y):
    g = teil("Umlauf", "Geländer", "gelaender")
    for k in VORNE:
        for i in range(16):
            a, c = i / 16, (i + 1) / 16; x = P(BL[k], (a + c) / 2, AUSSEN)[0]
            if r == 1 and 21.5 < abs(x) < 23: continue
            if any(u < abs(x) < v for u, v in LUECKEN[r]) and not (r == 3 and x < 0 and abs(x) < 34.6 and abs(x) > 20): continue
            p, q = P(BL[k], a, AUSSEN - .1), P(BL[k], c, AUSSEN - .1); viereck(g, (p[0], y, p[1]), (q[0], y, q[1]), (q[0], y + 1.1, q[1]), (p[0], y + 1.1, p[1]))


def im_weg(b, t, d):
    """Steht hier ein Treppenhaus? Dann kommt niemand hin."""
    k = BL.index(b); return k in KERN and 22.2 < d < 25.8 or k in (14, 17) and d > 24.6 or k in WC_OBEN and d < 25.2


def treppenhaeuser():
    U = lambda n, f: teil("Umlauf", n, f)
    st, un, wa, po, gg, li, tu = U("Fluchttreppen", "treppe"), U("Fluchttreppen unten", "beton_dunkel"), U("Treppenhauswände", "putz_d"), U("Treppenpodeste", "umlauf"), U("Treppengeländer", "gelaender"), U("Kabinenlicht", "strahler"), U("Fluchttüren", "stahl")
    # Ecken: zwei gegenläufige Treppen nebeneinander, an beiden Enden offen zum Umlauf
    for k, top in KERN.items():
        b = BL[k]; L = laenge(b, KERN_D[1]); a, e = 1.45, L - 1.45; oben = EBENE[top - 1] + (2.9 if top == 3 else LOGE[3])
        for r in range(top - 1):
            for q in (0, 1):
                f = lambda s, w, q=q: P(b, s / L, KERN_D[q] + 1.2 * w)[:2]
                lauf(st, un, f, *((a, e) if q == 0 else (e, a)), EBENE[r], EBENE[r + 1], 1.2)
        for d in KERN_D: feld(wa, b, a / L, e / L, d, STRASSE, d, oben)
        feld(gg, b, a / L, e / L, KERN_D[1] - .02, oben, KERN_D[1] - .02, oben)
        for r in range(top):
            for s in (0, 1):
                t = (.2, a) if s == 0 else (e, L - .2); y = EBENE[r]
                feld(li, b, t[0] / L, t[1] / L, 23.9, y + 2.55, 24.1, y + 2.55)
                for d, dr in ((KERN_D[0] - .02, 1), (KERN_D[2] + .02, 0)):
                    feld(U("Schilderträger", "schwarz_hell"), b, t[0] / L, t[1] / L, d, y + 2.15, d, y + 2.6); u, v = (t[1], t[0]) if dr else t; p, q = P(b, u / L, d - .03 if dr else d + .03), P(b, v / L, d - .03 if dr else d + .03); tafel(*p[:2], *q[:2], y + 2.22, y + 2.53, 43)
    # Kopfbauten: je vier gerade Treppen von 2,40 m, zwei Podeste und ein Flur
    for s in (-1, 1):
        K = lambda t, x0, x1, y0, y1, z0, z1: kasten(t, *sorted((s * x0, s * x1)), y0, y1, z0, z1)
        a, e = KOPF[0] + 2.0, KOPF[1] - 2.0; z0, z1 = KOPF_LAUF[0], KOPF_LAUF[3] + 2.4; f0, f1 = KOPF_LAUF[1] + 2.4, KOPF_LAUF[2]
        K(po, KOPF[0], KOPF[1], STRASSE - .05, STRASSE, KOPF[2], KOPF[3])
        for r in range(4):
            y = EBENE[r]
            if r:
                K(po, KOPF[0], a, y - .3, y, z0 - .3, KOPF[3]); K(po, e, KOPF[1] - .1, y - .3, y, z0 - .3, KOPF[3]); K(po, a, e, y - .3, y, f0, f1); K(po, a, e, y - .3, y, z1, KOPF[3])
                for z in (f0 + .03, f1 - .03): K(gg, a, e, y, y + 1.1, z - .01, z + .01)
                # Steg vom Umlauf zum Kopfbau
                xs = [35 + 10 * i / 10 for i in range(11)]
                for u, v in zip(xs, xs[1:]):
                    viereck(po, (s * u, y, ring_z(u, AUSSEN) - .05), (s * v, y, ring_z(v, AUSSEN) - .05), (s * v, y, 43.6), (s * u, y, 43.6)); viereck(un, (s * u, y - .35, ring_z(u, AUSSEN) - .05), (s * v, y - .35, ring_z(v, AUSSEN) - .05), (s * v, y - .35, 43.6), (s * u, y - .35, 43.6))
                K(po, 35, 45, y - .35, y, 43.55, 43.62); viereck(po, *[(s * 35, yy, zz) for yy, zz in ((y - .35, ring_z(35, AUSSEN)), (y - .35, 43.6), (y, 43.6), (y, ring_z(35, AUSSEN)))])
                if not (s > 0 and r == 3):
                    K(gg, 35, 40.1, y, y + 1.1, 43.52, 43.55); K(gg, 34.98, 35.0, y, y + 1.1, ring_z(35, AUSSEN), 43.55)
                K(gg, 44.7, 45, y, y + 1.1, 43.52, 43.55)
            K(li, a, e, y + 2.7, y + 2.75, 39.95, 40.05); K(li, KOPF[0] + .9, KOPF[0] + 1.0, y + 2.7, y + 2.75, z0, z1)
            # Wand zum Foyer: offen zu Treppen und Flur, darüber Sturz mit Schildern
            y1 = EBENE[r + 1] - .3 if r < 3 else FRONT[3] + .8
            K(wa, KOPF[0] - .12, KOPF[0], y + 2.5, y1, KOPF[2], KOPF[3]); K(wa, KOPF[0] - .12, KOPF[0], y, y + 2.5, z1, KOPF[3]) if not (s > 0 and r == 3) else None
            for c in (z0 + 2.4, z1 - 2.4): K(wa, KOPF[0] - .12, KOPF[0] + .1, y, y + 2.5, c - .12, c + .12)
            q = s * (KOPF[0] - .16); u, v = (36.0, 39.6) if s > 0 else (39.6, 36.0); tafel(q, u, q, v, y + 2.6, y + 3.05, 43)
            u, v = (40.2, 43.2) if s > 0 else (43.2, 40.2); tafel(q, u, q, v, y + 2.6, y + 3.05, 14 if r > 1 else 43)
            if r == 3: continue
            for i, z in enumerate(KOPF_LAUF):
                f = lambda x, w, z=z: (s * x, z + 2.4 * w); hin = i in (0, 3)
                n = math.ceil((EBENE[r + 1] - y) / .178); lauf(st, un, f, *((a, e) if hin else (e, a)), y, EBENE[r + 1], 1.5)
        for c in (KOPF_LAUF[1], KOPF_LAUF[3]): K(wa, a, e, STRASSE, FRONT[3], c - .06, c + .06)
        K(wa, a, KOPF[1], STRASSE, FRONT[3], z1 + .02, z1 + .14) if s < 0 else K(wa, a, KOPF[1] - 1.7, STRASSE, FRONT[3], z1 + .02, z1 + .14)
        # Notausgang aus dem Flur in die Gasse
        kasten(teil("Fassade", "Notausgänge", "stahl"), *sorted((s * KOPF[1], s * (KOPF[1] + .1))), STRASSE, STRASSE + 2.5, 38.8, 41.2)
        # Toiletten auf Umlauf 3 und 4 in der Vorderkante
        for r in (2, 3): wc_raum(lambda t, x0, x1, y0, y1, z0, z1: K(t, x0, x1, y0, y1, z0, z1), 47.6, 57.0, EBENE[r], z1 + .2, KOPF[3] - .2)
        # Aufzüge: zwei gläserne Schächte im Foyer
        for x in (42.45, 40.1):
            for u in (x, x + 2.2):
                for z in (43.7, 46.0): K(tu, u - .06, u + .06, STRASSE, FRONT[3] - .3, z - .06, z + .06)
            K(gg, x, x + .02, STRASSE, FRONT[3] - .3, 43.7, 46.0); K(gg, x + 2.18, x + 2.2, STRASSE, FRONT[3] - .3, 43.7, 46.0); K(gg, x, x + 2.2, STRASSE, FRONT[3] - .3, 45.98, 46.0)
            r = 0 if x > 41 else 2; y = EBENE[r]; K(U("Aufzugkabinen", "bande"), x + .15, x + 2.05, y, y + .1, 43.8, 45.9); K(U("Aufzugkabinen", "bande"), x + .15, x + 2.05, y + 2.3, y + 2.4, 43.8, 45.9); K(U("Aufzugkabinen", "gelaender"), x + .15, x + 2.05, y, y + 2.3, 45.85, 45.87); K(li, x + .5, x + 1.7, y + 2.27, y + 2.3, 44.5, 45.2)
            for y in EBENE:
                K(tu, x, x + 2.2, y + 2.15, y + 2.6, 43.62, 43.72); K(tu, x + .06, x + .55, y, y + 2.15, 43.66, 43.7); K(tu, x + 1.65, x + 2.14, y, y + 2.15, 43.66, 43.7)
                u, v = sorted((s * (x + .1), s * (x + 2.1))); tafel(v, 43.6, u, 43.6, y + 2.18, y + 2.57, 44)
    # Zusätzliche Treppen nur von Umlauf 2 zur Straße
    z = ring_z(0, AUSSEN)
    lauf(st, un, lambda s, w: (s, z + .1 + 2.4 * w), -5.2, 5.0, EBENE[0], EBENE[1], 1.2)
    for w in (.08, 2.52): stab(U("Treppenhandlauf", "stahl"), (-5.2, EBENE[0] + 1, z + w), (5.0, EBENE[1] + 1, z + w), .07)
    for k, d, hin in ((4, 27.6, 1), (27, 27.6, 0), (14, 25.0, 1), (17, 25.0, 0)):
        b = BL[k]; L = laenge(b, d + 1.2); f = lambda s, w: P(b, s / L, d + 2.4 * w)[:2]
        a, e = (11.6, .7) if k == 4 else (L - 11.6, L - .7) if k == 27 else (.3, L - .2) if k == 14 else (L - .3, .2)
        lauf(st, un, f, a, e, EBENE[0], EBENE[1], 1.2)
        for w in (0, 1): 
            for i in range(6):
                u, v = a + (e - a) * i / 6, a + (e - a) * (i + 1) / 6; p, q = f(u, w), f(v, w); yy = lambda c: EBENE[0] + (EBENE[1] - EBENE[0]) * c; viereck(gg, (p[0], yy(i / 6), p[1]), (q[0], yy((i + 1) / 6), q[1]), (q[0], yy((i + 1) / 6) + 1.05, q[1]), (p[0], yy(i / 6) + 1.05, p[1]))
        if k in (14, 17): feld(gg, b, .02, .98, d - .02, EBENE[1], d - .02, EBENE[1] + 1.1)


def wc_raum(K, x0, x1, y, z0, z1):
    """Toiletten: Kabinen an der langen Wand, Waschbecken gegenüber."""
    U = lambda n, f: teil("Umlauf", n, f); n = int((x1 - x0) / 1.1); w = (x1 - x0) / n
    for i in range(n + 1): K(U("WC-Kabinen", "putz_b"), x0 + i * w - .02, x0 + i * w + .02, y + .1, y + 2.0, z1 - 1.3, z1)
    for i in range(n):
        K(U("WC-Kabinen", "putz_b"), x0 + i * w + .55, x0 + (i + 1) * w, y + .1, y + 2.0, z1 - 1.32, z1 - 1.28); K(U("WC", "bande"), x0 + (i + .5) * w - .19, x0 + (i + .5) * w + .19, y, y + .42, z1 - .6, z1 - .05)
    K(U("Waschtische", "bande"), x0 + 1, x1 - 1, y + .75, y + .9, z0, z0 + .45); K(U("Spiegel", "stahl"), x0 + 1, x1 - 1, y + 1.1, y + 1.9, z0, z0 + .03); K(U("Kabinenlicht", "strahler"), x0 + .5, x1 - .5, y + 2.6, y + 2.65, (z0 + z1) / 2 - .05, (z0 + z1) / 2 + .05)


def raum(name, x0, x1, z0, z1, tuer, nr, seite=1, H=3.0, boden="keller"):
    """Raum im Untergeschoss; Tür in der Wand z1 (seite 1) oder z0 (seite -1), außen ein Schild."""
    U = lambda n, f: teil("Umlauf", n, f); w = U("Räume im Untergeschoss", "putz_d"); d = .1
    za, zb = (z0, z1) if seite > 0 else (z1, z0)
    kasten(w, x0 - d, x0, 0, H, z0, z1); kasten(w, x1, x1 + d, 0, H, z0, z1); kasten(w, x0 - d, x1 + d, 0, H, *sorted((za, za - seite * d))); kasten(w, x0 - d, x1 + d, H, H + d, z0 - d, z1 + d)
    q = sorted((zb, zb + seite * d)); kasten(w, x0 - d, tuer - .6, 0, H, *q); kasten(w, tuer + .6, x1 + d, 0, H, *q); kasten(w, tuer - .6, tuer + .6, 2.1, H, *q)
    kasten(U(f"Boden {name}", boden), x0, x1, 0, .015, z0, z1)
    for i in (1, 2): z = z0 + (z1 - z0) * i / 3; kasten(U("Kabinenlicht", "strahler"), x0 + .8, x1 - .8, H - .05, H, z - .06, z + .06)
    v = zb + seite * (d + .03); a, b = (tuer - 1.6, tuer + 1.6) if seite > 0 else (tuer + 1.6, tuer - 1.6); tafel(max(min(a, x1), x0), v, max(min(b, x1), x0), v, 2.25, 2.65, nr)


def moebel(f, *k):
    """Kästen je Farbe: x0, x1, y0, y1, z0, z1."""
    for q in k: kasten(teil("Umlauf", "Einrichtung", f), *q)


def stuehle(f, liste, h=.45):
    """Stühle: x, z, Lehne nach (dx, dz)."""
    for x, z, a, b in liste:
        moebel(f, (x - .22, x + .22, h - .05, h, z - .22, z + .22), (x + (a * .2 if a else -.22) - .02 * abs(a), x + (a * .2 if a else .22) + .02 * abs(a), h, h + .45, z + (b * .2 if b else -.22) - .02 * abs(b), z + (b * .2 if b else .22) + .02 * abs(b)))
        moebel("schwarz_hell", (x - .03, x + .03, 0, h - .05, z - .03, z + .03))


def untergeschoss():
    h, v = -HZ - 19.6, -HZ - 11.0            # Rückseite: hinten, vorn
    # Schiedsrichter und Dopingkontrolle neben dem Tunnel der Gäste
    raum("Schiedsrichter", 14.4, 17.9, h, v, 16.2, 32, -1, boden="gummi"); raum("Dopingkontrolle", 18.1, 21.6, h, v, 19.9, 34, -1, boden="putz_b")
    moebel("holz", (14.45, 14.95, .42, .47, h + 1.3, v - 2.4), (17.35, 17.85, .42, .47, h + 1.3, v - 2.4)); moebel("spind", (14.45, 14.9, 2.05, 2.1, h + 1.3, v - 2.4), (17.4, 17.85, 2.05, 2.1, h + 1.3, v - 2.4))
    for i in range(7):
        z = h + 1.3 + i * (v - 2.4 - h - 1.3) / 6; moebel("spind", (14.45, 14.9, .47, 2.05, z - .02, z + .02), (17.4, 17.85, .47, 2.05, z - .02, z + .02))
        if i < 6: moebel("leiste", (14.52, 14.58, 1.0, 1.65, z + .2, z + .65), (17.72, 17.78, 1.0, 1.65, z + .2, z + .65))
    moebel("putz_b", (14.4, 16.0, 0, 2.1, v - 1.9, v - 1.86), (16.1, 16.14, 0, 2.1, v - 1.9, v)); moebel("stahl", (15.1, 15.2, 2.0, 2.1, v - .5, v), (16.9, 17.0, 2.0, 2.1, v - .5, v)); moebel("schwarz_hell", (16.7, 17.6, 1.2, 1.8, v - 1.95, v - 1.9))
    moebel("putz_b", (18.1, 19.4, 0, 2.6, v - 2.2, v - 2.15), (20.4, 21.6, 0, 2.6, v - 2.2, v - 2.15)); moebel("bande", (18.4, 18.9, 0, .42, v - .7, v - .1), (20.7, 21.5, .75, .9, v - .5, v), (21.0, 21.6, 0, 1.7, h + 1.2, h + 1.9)); moebel("holz", (18.2, 19.0, .72, .77, h + 2.4, h + 4.2)); stuehle("schwarz_hell", [(19.4, h + 2.9, 1, 0), (19.4, h + 3.7, 1, 0), (21.2, h + 3.4, 1, 0), (21.2, h + 4.1, 1, 0), (21.2, h + 4.8, 1, 0)])
    # Sanitätsraum neben dem Tunnel des Heimteams
    raum("Sanitätsraum", -21.6, -14.4, h, v, -16, 33, -1, boden="putz_b")
    for x in (-20.6, -18.2):
        moebel("stahl", (x - .35, x + .35, .3, .6, v - 2.6, v - .7)); moebel("bande", (x - .4, x + .4, .6, .75, v - 2.7, v - .5)); moebel("team_b", (x - .3, x + .3, .75, .84, v - 1.0, v - .6)); moebel("putz_b", (x + 1.1, x + 1.13, .2, 2.2, v - 2.8, v - .05))
    moebel("bande", (-15.0, -14.45, 0, 2.1, v - 4.5, v - 1.0), (-21.55, -21.0, 0, .9, h + 1, h + 4.5)); moebel("rot", (-14.99 - .03, -15.0, 1.25, 1.85, v - 2.85, v - 2.65), (-15.03, -15.0, 1.45, 1.65, v - 3.05, v - 2.45)); moebel("holz", (-19.4, -17.8, .72, .77, h + 1.6, h + 2.4)); stuehle("schwarz_hell", [(-18.6, h + 2.9, 0, 1), (-18.6, h + 1.1, 0, -1)])
    # Vorn: Künstler, Produktion, Presse
    a, b = HZ + 11.0, HZ + 19.6
    for i, (x0, x1) in enumerate(((-21.6, -15.2), (-15.0, -8.6))):
        raum(f"Künstler {i + 1}", x0, x1, a, b, x1 - 1.2, 35, 1, boden="holz")
        moebel("holz", (x0 + .05, x0 + .6, .72, .78, a + 1, b - 1.6)); moebel("glas_dunkel", (x0 + .02, x0 + .05, 1.0, 1.9, a + 1.2, b - 1.8)); stuehle("schwarz_hell", [(x0 + 1.0, a + 1.8 + j * 1.5, 1, 0) for j in range(4)])
        for j in range(9): moebel("strahler", (x0 + .03, x0 + .1, 1.95, 2.05, a + 1.3 + j * .68, a + 1.4 + j * .68))
        moebel("team_a" if i == 0 else "rot", (x1 - 3.4, x1 - .4, .0, .42, a + .1, a + 1.0), (x1 - 3.4, x1 - .4, .42, .85, a + .1, a + .3)); moebel("schwarz_hell", (x1 - 2.4, x1 - 1.4, .35, .4, a + 1.6, a + 2.2)); moebel("stahl", (x1 - .5, x1 - .45, 1.6, 1.65, a + 2.6, a + 5.2))
        for j in range(9): moebel(("trikot_b", "leiste", "rot", "putz_d")[j % 4], (x1 - .7, x1 - .25, .7, 1.6, a + 2.7 + j * .28, a + 2.78 + j * .28))
    raum("Produktion", -8.4, -1.2, a, b, -2.4, 35, 1); moebel("holz", (-7.4, -2.4, .72, .77, a + 2.6, a + 4.2)); stuehle("schwarz_hell", [(-6.8 + j * 1.3, a + 2.2, 0, -1) for j in range(4)] + [(-6.8 + j * 1.3, a + 4.6, 0, 1) for j in range(4)]); moebel("schwarz_hell", (-7.0, -3.0, 1.1, 2.2, a + .02, a + .08))
    raum("Pressekonferenz", -1.0, 12.6, a, b, 11.6, 36, 1, boden="gummi")
    moebel("kiosk", (-1.0, 1.4, 0, .25, a + .8, b - .8)); moebel("holz", (.5, 1.1, .25, 1.0, a + 2.2, b - 2.2)); moebel("trikot_b", (-.96, -.9, .5, 2.7, a + 1.2, b - 1.2))
    for i in range(6):
        for j in range(3): moebel(("bande", "leiste")[(i + j) % 2], (-.9, -.87, .8 + j * .65, 1.15 + j * .65, a + 1.6 + i * .95, a + 2.2 + i * .95))
    for i in range(3): stuehle("schwarz_hell", [(.0, a + 2.8 + i * 1.5, -1, 0)], .7); moebel("schwarz", (.78, .82, 1.0, 1.3, a + 2.78 + i * 1.5, a + 2.82 + i * 1.5))
    stuehle("team_b", [(4.0 + i * 1.0, a + 1.2 + j * .62 + (.5 if j > 4 else 0), 1, 0) for i in range(6) for j in range(10)])
    for z in (a + 2.5, b - 2.5): kamera(11.4, 0, z, -1, 0)
    raum("Medienraum", 12.8, 21.6, a, b, 13.9, 36, 1, boden="gummi")
    for i in range(3):
        z = a + 1.4 + i * 2.4; moebel("holz", (14.6, 20.8, .72, .77, z, z + .7)); stuehle("schwarz_hell", [(15.1 + j * 1.1, z + 1.1, 0, 1) for j in range(6)])
        for j in range(6): moebel("schwarz", (14.9 + j * 1.1, 15.3 + j * 1.1, .77, 1.05, z + .2, z + .23))
    # Lager für Bühne und Ausziehtribünen neben der Zufahrt
    x0, x1, z0, z1 = KAELTE; raum("Lager", x0, x1, -z1, -z0, x1 - 2.4, 38, 1, 3.2)
    for i in range(4):
        for j in range(5): moebel("buehne", (x0 + .5 + i * 1.5, x0 + 1.8 + i * 1.5, .1 + j * .25, .3 + j * .25, -z1 + .5, -z1 + 2.6))
    for i in range(3):                      # Traversen
        for j in range(3):
            y, z = .1 + j * .45, -z1 + 3.4 + i * .5
            for u, w in ((0, 0), (.35, 0), (0, .35), (.35, .35)): moebel("stahl", (x0 + .5, x0 + 6.5, y + u, y + u + .05, z + w, z + w + .05))
    for i in range(2):                      # zusammengeschobene Tribünen
        z = -z1 + 5.6 + i * 2.6
        for j in range(6): moebel("tele", (x0 + .6, x0 + 7.4, .1 + j * .38, .14 + j * .38, z + j * .12, z + 1.6)); moebel("team_b", (x0 + .6, x0 + 7.4, .14 + j * .38, .34 + j * .38, z + j * .12, z + .06 + j * .12))
    for i in range(3): moebel("kiosk", (x1 - 2.2, x1 - .4, 0, 1.2, -z1 + .6 + i * 1.6, -z1 + 1.9 + i * 1.6))


def kamera(x, y, z, dx, dz, mann=True):
    """Fernsehkamera auf Stativ, Blick nach (dx, dz)."""
    s = teil("Umlauf", "Kameras", "schwarz"); l = math.hypot(dx, dz); dx, dz = dx / l, dz / l
    for a in (0, 2.1, 4.2): stab(s, (x, y + 1.35, z), (x + .45 * math.cos(a), y, z + .45 * math.sin(a)), .05)
    stab(s, (x - dx * .35, y + 1.5, z - dz * .35), (x + dx * .35, y + 1.5, z + dz * .35), .3); stab(teil("Umlauf", "Objektive", "schwarz_hell"), (x + dx * .35, y + 1.5, z + dz * .35), (x + dx * .85, y + 1.5, z + dz * .85), .2); stab(teil("Umlauf", "Kameralicht", "rot"), (x, y + 1.66, z), (x, y + 1.72, z), .06)
    if mann: MENSCHEN.append((x - dx * .75, y, z - dz * .75, math.atan2(dx, dz)))


def presse():
    """Zwei Kameras in der Mitte der Längsseite, zwei am Spielfeldrand. Die Presseplätze entstehen in raenge()."""
    Y = hoehen(1); d = RAENGE[1][0] + PRESSE_REIHEN[1] * REIHE; y = Y[PRESSE_REIHEN[2]]; po = teil("Umlauf", "Kamerapodeste", "schwarz_hell")
    for s in (-1, 1):
        kasten(po, *sorted((s * .95, s * 3.0)), Y[PRESSE_REIHEN[1]] - .1, y, HZ + d, HZ + d + 2 * REIHE); kamera(s * 1.95, y, HZ + d + .55, -s * .1, -1)
        for k, dx in ((5, 1), (26, -1)):
            if dx == s: x, z, n = P(BL[k], .5, -.75); kamera(x, BODEN_HOEHE, z, -n[0], -n[1], False)


def stehplaetze():
    """Heimkurve hinter dem Westtor und Gästeblock an der Ecke: halbe Stufen, Wellenbrecher, Trennzäune. Nur bei Eishockey und Handball."""
    G = lambda n, f: teil("Stehplätze", n, f); st, wb, zn = G("Halbe Stufen", "abdeckung"), G("Wellenbrecher", "leiste"), G("Trennzäune", "gelaender")
    for g, bl in enumerate((HEIM, GAST_)):
        for r in (0, 1):
            d0, Y = RAENGE[r][0], hoehen(r)
            for k in bl:
                b = BL[k]
                for i, y in enumerate(Y):
                    if r == 0 and i == len(Y) - 1 and any(BL[k] is BL[q] for q in ROLLI_BLOECKE): continue
                    d = d0 + i * REIHE; L = laenge(b, d + .6); A, B = treppe(k, r, i), treppe(k + 1, r, i); lo = A[1] / L if A else .05; hi = 1 + B[0] / L if B else .95
                    h = (Y[i + 1] - y) / 2 if i + 1 < len(Y) else .2
                    feld(st, b, lo, hi, d + .42, y, d + .42, y + h); feld(st, b, lo, hi, d + .42, y + h, d + REIHE, y + h)
                    if i % 2 == 0 and i:                # nach je vier halben Stufen
                        W = (hi - lo) * L; m = max(1, round(W / 5.2)); v = (i // 2) % 2
                        for j in range(m):
                            a, c = lo + (hi - lo) * (j + (.02 if v else .10)) / m, lo + (hi - lo) * (j + (.90 if v else .98)) / m
                            for e in range(3):
                                p, q = P(b, a + (c - a) * e / 3, d + .04), P(b, a + (c - a) * (e + 1) / 3, d + .04); stab(wb, (p[0], y + 1.1, p[1]), (q[0], y + 1.1, q[1]), .06)
                                stab(wb, (p[0], y, p[1]), (p[0], y + 1.1, p[1]), .05)
                            p = P(b, c, d + .04); stab(wb, (p[0], y, p[1]), (p[0], y + 1.1, p[1]), .05)
                # vorderste Stufe: durchgehende Schranke 1,10 m
                for e in range(3):
                    p, q = P(b, e / 3, d0 + .02), P(b, (e + 1) / 3, d0 + .02); stab(wb, (p[0], Y[0] + 1.1, p[1]), (q[0], Y[0] + 1.1, q[1]), .06)
            # Zaun 2,20 m an beiden Seiten, jenseits der Treppe
            for k, t in ((bl[0] - 1, lambda L: 1 - (GANG / 2 + .1) / L), ((bl[-1] + 1) % 28, lambda L: (GANG / 2 + .1) / L)):
                for i, y in enumerate(Y):
                    if r == 0 and k in (8, 9) and i < TOR_REIHEN: continue
                    d = d0 + i * REIHE; b = BL[k]; quer(zn, b, t(laenge(b, d + .4)), d, d + REIHE, y, y + 2.2)
        if g:       # Faltzaun über Umlauf 1 und 2, dahinter Treppenhaus, Toiletten, Buden und der eigene Ausgang
            for r in (0, 1):
                y = UMLAUF[r]
                for k, t in ((9, 1 - 1.7 / laenge(BL[9], 20)), (12, 1.7 / laenge(BL[12], 20))):
                    p, q = P(BL[k], t, BUDE[r]), P(BL[k], t, AUSSEN - .05); viereck(zn, (p[0], y, p[1]), (q[0], y, q[1]), (q[0], y + 2.3, q[1]), (p[0], y + 2.3, p[1]))
                    for i in range(8):
                        u = [p[j] + (q[j] - p[j]) * i / 7 for j in (0, 1)]; stab(G("Zaunpfosten", "stahl"), (u[0], y, u[1]), (u[0], y + 2.35, u[1]), .07)
                    n = P(BL[k], t, 20)[2]; w = .06 if k == 9 else -.06; a, c = (p, q) if k == 12 else (q, p); o = (-n[1] * w, n[0] * w); u = [[a[j] + (c[j] - a[j]) * e + o[j] for j in (0, 1)] for e in (.41, .59)]
                    tafel(u[1][0], u[1][1], u[0][0], u[0][1], y + 1.6, y + 2.1, 39)
    # Schilder über den Türen der Heimkurve und am Gästeeingang, sie bleiben immer
    b = BL[10]; L = laenge(b, AUSSEN); feld(teil("Fassade", "Vordach", "schwarz"), b, .5 - 2.2 / L, .5 + 2.2 / L, AUSSEN + .1, STRASSE + 2.7, AUSSEN + 1.6, STRASSE + 2.7)
    p, q = P(b, .5 - 2.0 / L, AUSSEN + .16), P(b, .5 + 2.0 / L, AUSSEN + .16); tafel(*p[:2], *q[:2], STRASSE + 2.75, STRASSE + 3.4, 39)


def foyer():
    """VIP-Eingang und Lounge, Restaurant auf zwei Ebenen, Ruhmeshalle, Meisterbanner."""
    U = lambda n, f: teil("Umlauf", n, f); gg, li, ho, sw = U("Trennglas", "gelaender"), U("Kabinenlicht", "strahler"), U("Einrichtung", "holz"), U("Einrichtung", "schwarz_hell")
    gl = lambda x: front_z(x) - .7
    def boden(t, x0, x1, z0, y, dicke=.3, bis=gl):
        xs = [x0 + (x1 - x0) * i / 10 for i in range(11)]
        for a, b in zip(xs, xs[1:]):
            for yy in (y, y - dicke): viereck(t, (a, yy, z0(a)), (b, yy, z0(b)), (b, yy, bis(b)), (a, yy, bis(a)))
            viereck(t, (a, y - dicke, bis(a)), (b, y - dicke, bis(b)), (b, y, bis(b)), (a, y, bis(a)))
    # VIP-Eingang im rechten Kopfbau: Empfang an der Straße, eigener Aufzug hinauf zur Lounge
    S = STRASSE; x0, x1, z0, z1 = 45.2, 57.4, KOPF_LAUF[3] + 2.6, KOPF[3]
    t = teil("Fassade", "VIP-Eingang", "schwarz"); kasten(t, 50.6, 55.4, S + 2.75, S + 2.95, z1 + .05, z1 + 1.9); kasten(teil("Fassade", "VIP-Eingang", "stahl"), 51.6, 54.4, S, S + 2.6, z1 + .1, z1 + .2); kasten(teil("Fassade", "VIP-Eingang", "laden"), 51.8, 54.2, S + .05, S + 2.45, z1 + .19, z1 + .22); kasten(teil("Fassade", "VIP-Eingang", "schwarz"), 52.97, 53.03, S, S + 2.5, z1 + .2, z1 + .25)
    tafel(50.8, z1 + 1.93, 55.2, z1 + 1.93, S + 2.7, S + 3.3, 40)
    kasten(U("VIP-Teppich", "rot"), x0 + 2.4, x1, S, S + .02, z0 + .5, z1 - .3); kasten(ho, 55.4, 57.0, S, S + 1.05, z0 + .1, z0 + .8); kasten(li, 48, 57, S + 2.9, S + 2.95, 47.0, 47.1); kasten(U("VIP-Teppich", "leiste"), 48, 57, S + 1.6, S + 1.65, z0 + .02, z0 + .05)
    st = U("VIP-Aufzug", "stahl"); kasten(st, 47.3, 47.4, S, FRONT[3], z0, z0 + .3); kasten(st, 47.3, 47.4, S, FRONT[3], z1 - .5, z1 - .2); kasten(st, 47.3, 47.4, S + 2.2, FRONT[3], z0, z1 - .2); tafel(47.43, z1 - .3, 47.43, z0 + .1, S + 2.3, S + 2.7, 44)
    kasten(U("Aufzugkabinen", "bande"), 45.4, 47.2, S, S + .06, z0 + .1, z1 - .3); kasten(U("Aufzugkabinen", "bande"), 45.4, 47.2, S + 2.3, S + 2.4, z0 + .1, z1 - .3); kasten(li, 45.8, 46.8, S + 2.27, S + 2.3, 47, 47.4)
    # Lounge auf Umlauf 4 über dem Foyer
    Y = LOGE[0]; f = lambda x: max(ring_z(x, AUSSEN) - .05, 43.55 if x > 34.9 else 0) if x < 39.9 else 46.15; te = U("Boden VIP-Lounge", "holz")
    boden(te, 24, 39.9, f, Y); boden(te, 39.9, 45, lambda x: 46.15, Y)
    for a, b in ((24, 29.5), (32.5, 34.95)):
        for i in range(4):
            u, v = a + (b - a) * i / 4, a + (b - a) * (i + 1) / 4; viereck(U("Glaswand VIP-Lounge", "glas"), (u, Y, ring_z(u, AUSSEN)), (v, Y, ring_z(v, AUSSEN)), (v, Y + 2.5, ring_z(v, AUSSEN)), (u, Y + 2.5, ring_z(u, AUSSEN)))
    wg = U("Glaswand VIP-Lounge", "glas"); viereck(wg, (24, Y, ring_z(24, AUSSEN)), (24, Y, gl(24)), (24, Y + 2.5, gl(24)), (24, Y + 2.5, ring_z(24, AUSSEN))); viereck(wg, (35, Y, 43.6), (39.9, Y, 43.6), (39.9, Y + 2.5, 43.6), (35, Y + 2.5, 43.6))
    kasten(U("Wände VIP-Lounge", "schwarz_hell"), 39.9, 45, Y, Y + 2.6, 46.05, 46.15); kasten(U("Wände VIP-Lounge", "schwarz_hell"), 39.85, 39.95, Y, Y + 2.6, 43.6, 46.1)
    xs = [24 + 21 * i / 12 for i in range(13)]
    for a, b in zip(xs, xs[1:]): viereck(gg, (a, Y, gl(a)), (b, Y, gl(b)), (b, Y + 1.1, gl(b)), (a, Y + 1.1, gl(a)))
    p = [(29.5, ring_z(29.5, AUSSEN)), (32.5, ring_z(32.5, AUSSEN))]; tafel(p[1][0], p[1][1] - .08, p[0][0], p[0][1] - .08, Y + 2.1, Y + 2.55, 47)
    kasten(ho, 36.4, 39.2, Y, Y + 1.1, 44.6, 45.2); kasten(U("Einrichtung", "theke"), 36.2, 39.6, Y + 1.1, Y + 1.14, 44.5, 45.3); kasten(sw, 35.4, 39.8, Y, Y + 2.2, 43.65, 43.9)
    for i in range(8): kasten(U("Einrichtung", ("leiste", "glas_dunkel", "rot")[i % 3]), 35.7 + i * .5, 35.8 + i * .5, Y + 1.3, Y + 1.6, 43.92, 44.0)
    for x in (26.3, 30.6, 34.4):
        z = gl(x) - 1.5; kasten(U("Einrichtung", "trikot_b"), x - 1.5, x - .7, Y, Y + .42, z - .7, z + .7); kasten(U("Einrichtung", "trikot_b"), x - 1.6, x - 1.4, Y + .42, Y + .85, z - .7, z + .7); kasten(U("Einrichtung", "trikot_b"), x + .7, x + 1.5, Y, Y + .42, z - .7, z + .7); kasten(U("Einrichtung", "trikot_b"), x + 1.4, x + 1.6, Y + .42, Y + .85, z - .7, z + .7); kasten(sw, x - .35, x + .35, Y + .38, Y + .42, z - .4, z + .4); kasten(sw, x - .05, x + .05, Y, Y + .38, z - .05, z + .05)
        kasten(U("Einrichtung", "theke"), x - .12, x + .12, Y + 2.3, Y + 2.5, z - .12, z + .12)
    for x, z in ((28.4, 45.6), (32.7, 45.0), (35.6, 46.2), (28.9, 48.3), (32.4, 48.2)): MENSCHEN.append((x, Y, z, x * 1.7 % 6 - 3)); MENSCHEN.append((x + .8, Y, z + .2, x * 2.7 % 6 - 3))
    # Restaurant links: unten Bar und Küche, oben Tische mit Blick auf die Straße; eigene Tür, eigene Treppe
    x0, x1 = -40.0, -24.0; Y = UMLAUF[1]; b0 = 46.4
    wg = U("Glaswand Restaurant", "glas")
    for y, h in ((S, 3.0), (Y, 2.6)):
        for x in (x0, x1): viereck(wg, (x, y, b0), (x, y, gl(x) + .5), (x, y + h, gl(x) + .5), (x, y + h, b0))
        viereck(wg, (x0, y, b0), (x1 - 2, y, b0), (x1 - 2, y + h, b0), (x0, y + h, b0))
    te = U("Boden Restaurant", "holz"); boden(te, x0, x1, lambda x: b0 + 1.35, Y); boden(te, x0, -38.4, lambda x: b0, Y, bis=lambda x: b0 + 1.36); boden(te, -27.6, x1, lambda x: b0, Y, bis=lambda x: b0 + 1.36); boden(te, x0, x1, lambda x: b0, S + .02, .02)
    lauf(U("Treppe Restaurant", "treppe"), U("Fluchttreppen unten", "beton_dunkel"), lambda s, w: (s, b0 + .08 + 1.2 * w), -38.2, -27.6, S + .02, Y, 1.2)
    xs = [x0 + (x1 - x0) * i / 10 for i in range(11)]
    for a, b in zip(xs, xs[1:]): viereck(gg, (a, Y, gl(a)), (b, Y, gl(b)), (b, Y + 1.1, gl(b)), (a, Y + 1.1, gl(a)))
    kasten(gg, -38.2, -27.8, Y, Y + 1.1, b0 + 1.35, b0 + 1.38)
    boden(U("Treppenpodeste", "umlauf"), x0, -35, lambda x: 43.55, Y, bis=lambda x: b0)      # Zugang vom Steg auf Umlauf 2
    z = 48.0; kasten(ho, -37.2, -31.0, S, S + 1.1, z, z + .5); kasten(U("Einrichtung", "theke"), -37.3, -30.9, S + 1.1, S + 1.14, z - .05, z + .7)
    for i in range(8):
        x = -36.8 + i * .75; kasten(sw, x - .16, x + .16, S + .7, S + .75, z + .9, z + 1.2); kasten(sw, x - .03, x + .03, S, S + .7, z + 1.02, z + 1.08); kasten(U("Einrichtung", "theke"), x - .1, x + .1, S + 2.3, S + 2.45, z + .2, z + .4)
    sitz = []
    for i in range(6):
        x = -38.2 + i * 2.5; z = gl(x) - .9; sitz.append((x, Y, z))
        if x > -31 and i > 3: sitz.append((x, S, z - .3))
    for i in range(3): x = -33.2 + i * 3.4; sitz.append((x, Y, gl(x) - 2.3)) if gl(x) - 2.3 > b0 + 1.9 else None
    for x, y, z in sitz:
        kasten(ho, x - .4, x + .4, y + .72, y + .76, z - .4, z + .4); kasten(sw, x - .04, x + .04, y, y + .72, z - .04, z + .04); kasten(U("Einrichtung", "theke"), x - .04, x + .04, y + .76, y + .88, z - .04, z + .04)
        for d in (-1, 1):
            kasten(sw, x + d * .7 - .2, x + d * .7 + .2, y + .4, y + .45, z - .2, z + .2); kasten(sw, *sorted((x + d * .88, x + d * .92)), y + .1, y + .9, z - .2, z + .2)
    v = teil("Fassade", "Restaurant", "schwarz"); xd = -28.8; z = front_z(xd); kasten(v, xd - 2.6, xd + 2.6, S + 2.62, S + 3.15, z + .25, z + .4); tafel(xd - 2.4, z + .55, xd + 2.4, z + .32, S + 2.62, S + 3.15, 41)
    # Ruhmeshalle rechts: Vitrinen mit Pokalen, Trikots an der Rückwand
    wa = U("Ruhmeshalle Wand", "schwarz_hell"); x0, x1 = 24.5, 39.5; kasten(wa, x0, x1, S, S + 3.0, 46.4, 46.55); tafel(x0 + 4.6, 46.6, x0 + 10.4, 46.6, S + 2.45, S + 2.95, 42); kasten(U("Ruhmeshalle Boden", "holz"), x0, x1, S, S + .015, 46.55, 48.9)
    for i in range(12):
        x = x0 + .7 + i * 1.23; f = U("Ruhmeshalle Trikots", "trikot_a" if i % 2 else "trikot_b"); kasten(f, x - .22, x + .22, S + 1.05, S + 1.75, 46.6, 46.64); kasten(f, x - .36, x + .36, S + 1.5, S + 1.75, 46.6, 46.64); r = U("Ruhmeshalle Rahmen", "leiste")
        for a in (-.45, .43): kasten(r, x + a, x + a + .02, S + .9, S + 1.9, 46.56, 46.68)
        for y in (.9, 1.88): kasten(r, x - .45, x + .45, S + y, S + y + .02, 46.56, 46.68)
        kasten(li, x - .3, x + .3, S + 2.0, S + 2.03, 46.7, 46.76)
    for i in range(5):
        x = x0 + 1.6 + i * 2.95; z = 48.2; go = U("Pokale", "leiste"); kasten(wa, x - .5, x + .5, S, S + .9, z - .35, z + .35); kasten(gg, x - .5, x + .5, S + .9, S + 1.8, z - .35, z + .35); h = .35 + .08 * (i % 3)
        kasten(sw, x - .13, x + .13, S + .9, S + 1.0, z - .13, z + .13); stab(go, (x, S + 1.0, z), (x, S + 1.0 + h * .5, z), .05); stab(go, (x, S + 1.0 + h * .5, z), (x, S + 1.05 + h, z), .24); stab(go, (x - .2, S + 1.0 + h * .8, z), (x + .2, S + 1.0 + h * .8, z), .04); kasten(li, x - .3, x + .3, S + 1.78, S + 1.8, z - .03, z + .03)
    # Meisterbanner hoch unter der Lichtdecke, über allen Sichtlinien aufs Feld und auf den Würfel
    for s in (-1, 1):
        for i in range(7):
            z = (i - 3) * 2.6; x = s * 26; kasten(teil("Banner", "Meisterbanner", "team_a" if i % 2 else "team_b"), x - .02, x + .02, 21.4, 22.7, z - 1.0, z + 1.0)
            for e in (-1, 1): tafel(x + e * .05, z + e * .95, x + e * .05, z - e * .95, 21.85, 22.3, 45)


def fluchtwege(z):
    """Breite der Treppen, die von jedem Umlauf nach unten führen, gegen die Zahl der Menschen darüber (1,20 m je 200)."""
    st = z["steh"]; o4 = z["raenge"][3] + z["logen_sitze"]; o3 = o4 + z["raenge"][2]; o2 = o3 + z["raenge"][1] + len(PRESSE) + sum(st["zahl"][g][1] - st["sitze"][g][1] for g in (0, 1))
    k = 8 * 2.4; ist = [k + 2.4 * len(KERN) + 5 * 2.4, k + 2.4 * len(KERN), k + 2.4 * sum(v == 4 for v in KERN.values())]
    return [(f"Umlauf {i + 2}", n, round(n / 200 * 1.2, 1), round(b, 1)) for i, (n, b) in enumerate(zip((o2, o3, o4), ist))]


# ---------------------------------------------------------------- Glasfront
def front_z(x):
    return FRONT[1] + FRONT[2] * (1 - (x / FRONT[0]) ** 2)


def streben():
    """Strahlenförmige Streben: alle zeigen auf einen Punkt tief unter dem Eingang."""
    o = []
    for k in range(-20, 20):
        x0 = (k + .5) * STREBEN; pts = []
        for i in range(9):
            y = STRASSE + (FRONT[3] - STRASSE) * i / 8; x = x0 * (y - STRASSE + STREBEN_TIEFE) / STREBEN_TIEFE
            if abs(x) <= FRONT[0]:
                pts.append((round(x, 3), round(y, 3), round(front_z(x) + .12, 3)))
        if len(pts) > 1 and abs(x0) < FRONT[0]:
            o.append(pts)
    return o


def fassade():
    X, zr, _, oben = FRONT
    xs = [-X + 2 * X * i / 60 for i in range(61)]
    gl = teil("Fassade", "Glasfront", "glas")
    band(gl, [(x, STRASSE, front_z(x)) for x in xs], [(x, oben, front_z(x)) for x in xs], False)
    s = teil("Fassade", "Streben", "schwarz")
    for p in streben():
        for a, b in zip(p, p[1:]):
            stab(s, (a[0], a[1], a[2] - .3), (b[0], b[1], b[2] - .3), .34)
    for y in (STRASSE + 3.2, UMLAUF[1], UMLAUF[2], oben):
        for a, b in zip(xs, xs[1:]):
            stab(s, (a, y, front_z(a) - .2), (b, y, front_z(b) - .2), .5 if y == oben else .22)
    # Türen: Rahmen
    n, w = TUEREN; tr = teil("Fassade", "Türen", "stahl")
    for i in range(n):
        x = (i - (n - 1) / 2) * 3.2
        for q in (-w / 2, 0, w / 2):
            kasten(tr, x + q - .05, x + q + .05, STRASSE, STRASSE + 2.5, front_z(x) + .02, front_z(x) + .16)
        kasten(tr, x - w / 2, x + w / 2, STRASSE + 2.45, STRASSE + 2.6, front_z(x) + .02, front_z(x) + .16)
    # Vordach
    v = teil("Fassade", "Vordach", "schwarz")
    kasten(v, -20, 20, STRASSE + 3.3, STRASSE + 3.7, front_z(20) - .5, front_z(0) + 3.2)
    # Foyerboden bis zum Glas, Hallendach dazwischen
    f, d, tr = teil("Umlauf", "Foyer", "umlauf"), teil("Dach", "Foyerdach", "folie"), teil("Dach", "Foyerbögen", "stahl")
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        za, zb = ring_z(a, AUSSEN) - .3, ring_z(b, AUSSEN) - .3
        viereck(f, (a, STRASSE - .01, za), (b, STRASSE - .01, zb), (b, STRASSE - .01, front_z(b)), (a, STRASSE - .01, front_z(a)))
        viereck(d, (a, oben + .6, za), (b, oben + .6, zb), (b, oben, front_z(b)), (a, oben, front_z(a)))
        if i % 3 == 0:
            m = (za + front_z(a)) / 2
            stab(tr, (a, oben + .4, za), (a, oben + .1, m), .3); stab(tr, (a, oben + .1, m), (a, oben - .2, front_z(a)), .3)
    # Kopfbauten aus Ziegel, Traufe wie die Nachbarn
    for sx in (-1, 1):
        x0, x1 = sorted((sx * X, sx * (HX + AUSSEN + .5)))
        haus("Fassade", "Kopfbau", "ziegel", x0, x1, 34.0, zr + .3, oben - STRASSE + .8, 5, 3, seiten="vs" + ("r" if sx > 0 else "l"), laden=True, offen=sx)
    # Außenwand hinten und an den Seiten: dunkel, mit Fensterbändern je Umlauf
    h = set(range(28)) - VORNE
    wa, fe = teil("Fassade", "Außenwand", "schwarz_hell"), teil("Fassade", "Fensterbänder", "fenster_an")
    streifen(wa, AUSSEN, STRASSE - .4, AUSSEN, DECKE, h)
    for y in UMLAUF:
        for k in h:
            feld(fe, BL[k], .12, .46, AUSSEN + .05, y + .9, AUSSEN + .05, y + 3.4); feld(fe, BL[k], .54, .88, AUSSEN + .05, y + .9, AUSSEN + .05, y + 3.4)
    # Notausgänge zu den Gassen und nach hinten
    t = teil("Fassade", "Notausgänge", "stahl"); m = [k for k in sorted(h) if k not in (14, 15)][:TUEREN_SEITE[0] - 2]
    for k in m:
        o = TUEREN_SEITE[1] / laenge(BL[k], AUSSEN) / 2
        feld(t, BL[k], .5 - o, .5 + o, AUSSEN + .1, STRASSE, AUSSEN + .1, STRASSE + 2.5)
    # Rolltreppen im Foyer
    ro, gg = teil("Umlauf", "Rolltreppen", "stahl"), teil("Umlauf", "Rolltreppen Glas", "gelaender")
    z = ring_z(0, AUSSEN)
    for sx in (-1, 1):
        for y0, y1, xa in ((UMLAUF[0], UMLAUF[1], 8.0), (UMLAUF[1], UMLAUF[2], 8.0), (UMLAUF[2], LOGE[0], 8.0)):
            lauf = (y1 - y0) / math.tan(math.radians(30)); xb = xa + lauf
            for q in (.8, 2.1):
                p = [(sx * xa, y0, z + q), (sx * xb, y1, z + q)]
                n = len(ro[0])
                for a, b in ((p[0], p[1]),):
                    viereck(ro, (a[0], a[1], a[2] - .5), (b[0], b[1], b[2] - .5), (b[0], b[1], b[2] + .5), (a[0], a[1], a[2] + .5))
                    viereck(ro, (a[0], a[1] - .5, a[2] - .5), (b[0], b[1] - .5, b[2] - .5), (b[0], b[1] - .5, b[2] + .5), (a[0], a[1] - .5, a[2] + .5))
                    for e in (-.5, .5):
                        viereck(ro, (a[0], a[1] - .5, a[2] + e), (b[0], b[1] - .5, b[2] + e), (b[0], b[1], b[2] + e), (a[0], a[1], a[2] + e))
                        viereck(gg, (a[0], a[1], a[2] + e), (b[0], b[1], b[2] + e), (b[0], b[1] + 1, b[2] + e), (a[0], a[1] + 1, a[2] + e))
            po = teil("Umlauf", "Rolltreppen Podeste", "umlauf"); xs_ = sorted((sx * xb, sx * (xb + 3)))
            kasten(po, *xs_, y1 - .3, y1, z - .1, z + 2.7)
            if y0 > STRASSE:
                kasten(po, *sorted((sx * (xa - 3), sx * xa)), y0 - .3, y0, z - .1, z + 2.7)


# ---------------------------------------------------------------- Dach
def linse(x, z, oben):
    """Höhe des oberen oder unteren Seilnetzes: Rand auf SEIL_RAND, Mitte am höchsten bzw. tiefsten."""
    ax, az = max(abs(x) - CX, 0), max(abs(z) - CZ, 0)
    a, b = HX + RING, HZ + RING
    q = max(0.0, (1 - (abs(x) / a) ** 2.4) * (1 - (abs(z) / b) ** 2.4))
    if math.hypot(ax, az) >= R0 + RING:
        q = 0
    return SEIL_RAND + ((SEIL_OBEN if oben else SEIL_UNTEN) - SEIL_RAND) * q


TRAEGER = []


def dach():
    a, b = HX + RING, HZ + RING
    netz, st = teil("Dachtragwerk", "Seile", "seil"), teil("Dachtragwerk", "Luftstützen", "stahl")
    Sx, Sz = [i * FELD for i in range(-6, 7)], [i * FELD for i in range(-4, 5)]
    def zug(oben, fest, laengs, flach=None):
        rand = a if laengs else b; n = 16; q = []
        for i in range(n + 1):
            s = -rand + 2 * rand * i / n; x, z = (s, fest) if laengs else (fest, s); q.append((x, z))
        q = [p for p in q if innen(p[0], p[1], RING)]
        # Enden genau auf den Ring legen
        g = (CX + math.sqrt(max((R0 + RING) ** 2 - max(abs(fest) - CZ, 0) ** 2, 0))) if laengs else ring_z(fest, RING)
        q = ([(-g, fest)] if laengs else [(fest, -g)]) + q + ([(g, fest)] if laengs else [(fest, g)])
        for p0, p1 in zip(q, q[1:]):
            if math.dist(p0, p1) > .05:
                if flach:       # Klemmleiste auf dem Rand der Kissen, flach und 0,6 m breit
                    u, v = (0, .3) if laengs else (.3, 0); y0, y1 = linse(*p0, True) + .3, linse(*p1, True) + .3
                    viereck(flach, (p0[0] - u, y0, p0[1] - v), (p0[0] + u, y0, p0[1] + v), (p1[0] + u, y1, p1[1] + v), (p1[0] - u, y1, p1[1] - v))
                else:
                    stab(netz, (p0[0], linse(*p0, oben), p0[1]), (p1[0], linse(*p1, oben), p1[1]), .16)
    for oben in (False, True):
        for z in Sz: zug(oben, z, True)
        for x in Sx: zug(oben, x, False)
    kl = teil("Dach", "Klemmleisten", "schwarz_hell")
    for z in Sz: zug(True, z, True, kl)
    for x in Sx: zug(True, x, False, kl)
    for x in Sx:
        for z in Sz:
            if innen(x, z, RING - 3):
                stab(st, (x, linse(x, z, False), z), (x, linse(x, z, True), z), .22)
    # Folienkissen: je Feld ein leicht gewölbtes Kissen
    f = teil("Dach", "Folienkissen", "folie"); m = 4
    for i in range(-7, 7):
        for j in range(-5, 5):
            for u in range(m):
                for v in range(m):
                    e = []
                    for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        s, t = (u + du) / m, (v + dv) / m; x, z = (i + s) * 8, (j + t) * 8
                        # auf den Ring ziehen, was darüber hinausragt
                        ax, az = max(abs(x) - CX, 0), max(abs(z) - CZ, 0); r = math.hypot(ax, az)
                        if r > R0 + RING:
                            k = (R0 + RING) / r; x = math.copysign(CX * (abs(x) > CX) + (abs(x) if abs(x) <= CX else ax * k), x); z = math.copysign(CZ * (abs(z) > CZ) + (abs(z) if abs(z) <= CZ else az * k), z)
                        e.append((x, linse(x, z, True) + .15 + .55 * 16 * s * (1 - s) * t * (1 - t), z))
                    if max(math.dist(e[0], e[2]), math.dist(e[1], e[3])) > .3:
                        viereck(f, *e)
    # Druckring: schwarze, nach außen geneigte Haut
    r = teil("Dachrand", "Druckring", "schwarz")
    for d0, y0, d1, y1 in ((AUSSEN, DECKE, AUSSEN + 2.2, 28.0), (AUSSEN + 2.2, 28.0, AUSSEN + .6, 28.9), (AUSSEN + .6, 28.9, RING, SEIL_RAND + .3)):
        streifen(r, d0, y0, d1, y1)
    streifen(teil("Dachrand", "Druckring unten", "beton_dunkel"), RING, SEIL_RAND + .3, RING, DECKE + .4); streifen(teil("Dachrand", "Druckring unten", "beton_dunkel"), RING, DECKE + .4, AUSSEN, DECKE)
    # Lichtträger nach dem Vorbild Detroit: Fachwerk genau unter den Kissenrändern, von oben von den Klemmleisten verdeckt
    tr, la = teil("Dachtragwerk", "Lichtträger", "stahl"), teil("Dachtragwerk", "Flutlicht", "strahler")
    for laengs, werte in ((True, Sz), (False, Sx)):
        for f in werte:
            g = (CX + math.sqrt(max((R0 + RING) ** 2 - max(abs(f) - CZ, 0) ** 2, 0))) if laengs else ring_z(f, RING)
            pt = lambda s, y: (s, y, f) if laengs else (f, y, s)
            TRAEGER.append([-round(g, 2), f, round(g, 2), f] if laengs else [f, -round(g, 2), f, round(g, 2)])
            stab(tr, pt(-g, DECKE), pt(g, DECKE), .22); stab(tr, pt(-g, DECKE + .9), pt(g, DECKE + .9), .14)
            n = max(2, round(2 * g / 4) // 2 * 2)
            for i in range(n):
                s0, s1 = -g + 2 * g * i / n, -g + 2 * g * (i + 1) / n; stab(tr, pt(s0, DECKE + .9 * (i % 2)), pt(s1, DECKE + .9 * (1 - i % 2)), .1)
    for x in Sx:
        for z in Sz:
            if innen(x, z, RING - 3): stab(tr, (x, DECKE + .9, z), (x, linse(x, z, False), z), .1)
    # Flutlicht unter den Trägern über den Längsseiten, dazu ein Rahmen um den Würfel
    for sz in (-1, 1):
        for i in range(24):
            x = -32.2 + i * 2.8; kasten(la, x - .45, x + .45, DECKE - .6, DECKE - .25, sz * 24 - .22, sz * 24 + .22)
    ra = teil("Dachtragwerk", "Rahmen um den Würfel", "schwarz_hell"); e = [(-16, -16), (16, -16), (16, 16), (-16, 16)]
    for (ax, az), (bx, bz) in zip(e, e[1:] + e[:1]):
        for y in (20.6, 21.3): stab(ra, (ax, y, az), (bx, y, bz), .14)
        stab(ra, (ax, 21.3, az), (ax, DECKE, az), .1); m = round(math.dist((ax, az), (bx, bz)) / 2)
        for i in range(m):
            p, q = [(ax + (bx - ax) * j / m, az + (bz - az) * j / m) for j in (i, i + 1)]; stab(ra, (p[0], 20.6 + .7 * (i % 2), p[1]), (q[0], 21.3 - .7 * (i % 2), q[1]), .07)
            if i % 2: kasten(la, p[0] - .22, p[0] + .22, 20.2, 20.5, p[1] - .22, p[1] + .22)


def raster():
    """Größter Abstand eines Bauteils unter dem Dach vom Kissenraster in m; unter 0,3 verdeckt es die Klemmleiste."""
    ab = lambda v: abs(v / FELD - round(v / FELD)) * FELD
    return max(min(ab(x), ab(z)) for (g, _, _), (p, _) in TEILE.items() if g == "Dachtragwerk" for x, _, z in p)


# ---------------------------------------------------------------- Stadt
def haus(gruppe, name, farbe, x0, x1, z0, z1, h, stock, achse=3.0, seiten="vhlr", laden=False, zuf=random.Random(3), y=STRASSE, offen=0):
    if not offen: kasten(teil(gruppe, name, farbe), x0, x1, y, y + h, z0, z1)
    else:       # nur die drei Außenseiten; innen liegen Treppen und Räume
        xa = x1 if offen > 0 else x0; t = teil(gruppe, name, farbe); kasten(t, x0, x1, y, y + h, z0, z0 + .1); kasten(t, x0, x1, y, y + h, z1 - .1, z1); kasten(t, *sorted((xa, xa - offen * .1)), y, y + h, z0, z1)
    kasten(teil(gruppe, name + " Dach", "dach"), x0 - .25, x1 + .25, y + h, y + h + .35, z0 - .25, z1 + .25)
    eg = 4.2; sh = (h - eg - .8) / max(1, stock - 1)
    def wand(a, b, fest, quer, aussen):
        n = max(1, int((b - a) / achse)); s = (b - a) / n
        for st in range(stock):
            for i in range(n):
                m = a + (i + .5) * s; w = min(1.4, s * .5) / 2
                if st == 0:
                    if not laden: continue
                    y0, y1, w, mat = y + .4, y + 3.3, s * .42, "laden"
                else:
                    y0 = y + eg + (st - 1) * sh + .8; y1 = y0 + min(1.9, sh - 1.2); mat = "fenster_an" if zuf.random() < .42 else "fenster_aus"
                t = teil(gruppe, name + " Fenster", mat); c = fest + aussen * .06
                viereck(t, *([(m - w, y0, c), (m + w, y0, c), (m + w, y1, c), (m - w, y1, c)] if quer else [(c, y0, m - w), (c, y0, m + w), (c, y1, m + w), (c, y1, m - w)]))
    if "v" in seiten: wand(x0, x1, z1, True, 1)
    if "h" in seiten: wand(x0, x1, z0, True, -1)
    if "l" in seiten: wand(z0, z1, x0, False, -1)
    if "r" in seiten: wand(z0, z1, x1, False, 1)


def stadt():
    zuf = random.Random(11); S = STRASSE
    b = HX + AUSSEN + .5; v, h0, h1 = FRONT[1], -(HZ + AUSSEN) - .5, -(HZ + AUSSEN) - 7
    # Boden mit Loch für Arena und Rampe
    g = teil("Stadt", "Gehweg", "gehweg"); W, Vz, Hz = 230, 150, -150
    for x0, x1, z0, z1 in ((-W, -b, Hz, v), (b, W, Hz, v), (-b, b, Hz, h1), (-W, W, v, Vz), (CX, b, h1, h0)):
        viereck(g, (x0, S - .03, z0), (x1, S - .03, z0), (x1, S - .03, z1), (x0, S - .03, z1))
    for k, q in enumerate(BL):      # Zwickel zwischen Rechteck und Außenwand
        for i in range(teilung(q)):
            t0, t1 = i / teilung(q), (i + 1) / teilung(q); e = []
            for t in (t0, t1):
                x, z, n = P(q, t, AUSSEN); e.append((x, z))
            for (x, z), _ in ((e[0], 0),):
                f = lambda p: (max(-b, min(b, p[0] * 1.6)) if abs(p[0]) > CX + 8 else p[0], max(h0, min(v, p[1] * 1.6)) if abs(p[1]) > CZ + 8 else p[1])
                o0, o1 = f(e[0]), f(e[1])
                if q[0] == "e":
                    viereck(g, (e[0][0], S - .04, e[0][1]), (e[1][0], S - .04, e[1][1]), (o1[0], S - .04, o1[1]), (o0[0], S - .04, o0[1]))
                    if (o0[0] != o1[0]) and (o0[1] != o1[1]):
                        ec = (math.copysign(b, o0[0]), v if o0[1] > 0 else h0)
                        viereck(g, (o0[0], S - .04, o0[1]), (ec[0], S - .04, ec[1]), (o1[0], S - .04, o1[1]), (o1[0], S - .04, o1[1]))
    # Rampe zum Untergeschoss
    r = teil("Stadt", "Rampe", "strasse"); w = teil("Stadt", "Rampenwände", "keller")
    viereck(r, (-b, S, h1), (-b, S, h0), (-8, 0, h0), (-8, 0, h1)); viereck(r, (-8, 0, h1), (-8, 0, h0), (CX, 0, h0), (CX, 0, h1))
    kasten(w, -b, CX, 0, S + 1, h1 - .3, h1); kasten(w, CX, CX + .3, 0, S + 1, h1, h0); kasten(w, -b, -9, 0, S + 1, h0 + .1, h0 + .4)
    for x in (-2.5, 6.5):
        lkw(x, 0, (h0 + h1) / 2)
    # Straße mit Straßenbahn
    s = teil("Stadt", "Fahrbahn", "strasse"); kasten(s, -W, W, S - .1, S + .0, 59, 72)
    kasten(s, -W, W, S - .1, S, h1 - 18, h1 - 10)
    for sx in (-1, 1):
        x = sorted((sx * (b + 1.5), sx * (b + 7.5))); kasten(s, *x, S - .1, S, h1 - 10, 59)
    gl = teil("Stadt", "Gleise", "gleis")
    for z in (63.2, 64.65, 66.4, 67.85):
        kasten(gl, -W, W, S, S + .03, z - .05, z + .05)
    mk = teil("Stadt", "Markierung", "markierung")
    for x in range(-W, W, 6):
        for z in (62.0, 69.0):
            kasten(mk, x, x + 3, S, S + .02, z - .06, z + .06)
    for x0 in (-30, 26):
        for i in range(9):
            kasten(mk, x0, x0 + 4, S, S + .025, 59.6 + i * 1.4, 60.2 + i * 1.4)
    # Nachbarn: gleiche Bauflucht, Gasse von 9 m
    F = ["putz_a", "putz_b", "putz_c", "putz_d", "stein", "ziegel"]
    def zeile(x, ende, z0, z1, richtung, vorne, gruppe="Stadt"):
        i = 0
        while (x < ende) if richtung > 0 else (x > ende):
            br = zuf.choice((13, 15, 18, 21)); h = zuf.uniform(15.5, 20.5); st = 5 if h > 17 else 4
            a, c = sorted((x, x + richtung * br))
            haus(gruppe, "Haus", zuf.choice(F), a, c, z0, z1, h, st, 3.0, vorne, laden=True, zuf=zuf); x += richtung * br; i += 1
    zeile(b + 9, 190, 32, v + .3, 1, "vhl"); zeile(-b - 9, -190, 32, v + .3, -1, "vhr")
    zeile(-190, 190, 77, 91, 1, "h", "Gegenüber")
    zeile(-190, 190, h1 - 36, h1 - 23, 1, "v")
    for sx in (-1, 1):
        for z0 in (-45, -22, 5):
            x = sorted((sx * (b + 9), sx * (b + 24))); haus("Stadt", "Haus", zuf.choice(F), *x, z0, z0 + 20, zuf.uniform(14, 19), 4, 3, "vh" + ("l" if sx > 0 else "r"), zuf=zuf)
    # Bäume, Laternen, Menschen, Straßenbahn
    st, la, ma, li = teil("Stadt", "Stämme", "stamm"), teil("Stadt", "Laub", "laub"), teil("Stadt", "Laternen", "schwarz_hell"), teil("Stadt", "Laternenlicht", "laterne")
    for x in list(range(-180, -50, 13)) + list(range(56, 185, 13)) + [-44, -33, 33, 44]:
        for z in (57.0, 74.2):
            if z > 70 or abs(x) > 30:
                kasten(st, x - .15, x + .15, S, S + 3.2, z - .15, z + .15)
                for dy, r in ((3.0, 1.5), (4.2, 1.9), (5.6, 1.3)):
                    kasten(la, x - r, x + r, S + dy, S + dy + 1.4, z - r, z + r, .5 + dy)
    for x in range(-176, 190, 22):
        for z, q in ((58.3, 1), (72.8, -1)):
            stab(ma, (x, S, z), (x, S + 7, z), .14); stab(ma, (x, S + 7, z), (x, S + 7.1, z + q * 1.8), .1); kasten(li, x - .2, x + .2, S + 6.92, S + 7.02, z + q * 1.0, z + q * 1.9)
    bahn(-62, 63.9)
    for _ in range(170):
        x = zuf.gauss(0, 26); z = zuf.uniform(54.5, 58.2) if zuf.random() < .8 else zuf.uniform(73.2, 76); MENSCHEN.append((x, S, z, zuf.uniform(-3, 3)))


def lkw(x, y, z):
    kasten(teil("Stadt", "Lastwagen", "lkw"), x - 3.2, x + 4, y + 1, y + 3.9, z - 1.25, z + 1.25); kasten(teil("Stadt", "Lastwagen Fahrerhaus", "rot"), x + 4.2, x + 6, y + .6, y + 3.4, z - 1.2, z + 1.2)
    for a in (-2.4, -1.2, 5): kasten(teil("Stadt", "Reifen", "schwarz"), x + a - .5, x + a + .5, y, y + 1, z - 1.2, z + 1.2)


def bahn(x, z):
    S = STRASSE
    for i in range(4):
        a = x + i * 8.6; kasten(teil("Stadt", "Straßenbahn", "bande"), a, a + 8.2, S + .35, S + 3.5, z - 1.2, z + 1.2); kasten(teil("Stadt", "Straßenbahn Band", "rot"), a, a + 8.2, S + .35, S + 1.0, z - 1.22, z + 1.22)
        for s in (-1, 1):
            kasten(teil("Stadt", "Straßenbahn Fenster", "laden"), a + .4, a + 7.8, S + 1.6, S + 2.9, z + s * 1.22 - .01, z + s * 1.22 + .01)


# ---------------------------------------------------------------- Belegungen
def rund(lx, lz, r, n=10):
    p = []
    for cx, cz, a in ((lx / 2 - r, lz / 2 - r, 0), (-lx / 2 + r, lz / 2 - r, 90), (-lx / 2 + r, -lz / 2 + r, 180), (lx / 2 - r, -lz / 2 + r, 270)):
        p += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cz + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return p


def flaeche(t, p, y):
    n = len(t[0]); t[0].append((0, y, 0)); t[0].extend((x, y, z) for x, z in p)
    t[1].extend((n, n + 1 + (i + 1) % len(p), n + 1 + i) for i in range(len(p)))


def tor(g, x, s, br, ho, tiefe, y):
    r, n = teil(g, "Tore", "rot"), teil(g, "Tornetze", "netz")
    for z in (-br / 2, br / 2):
        kasten(r, x - .04, x + .04, y, y + ho, z - .04, z + .04); viereck(n, (x, y, z), (x + s * tiefe, y, z), (x + s * tiefe * .6, y + ho, z), (x, y + ho, z))
    kasten(r, x - .04, x + .04, y + ho - .08, y + ho, -br / 2, br / 2)
    viereck(n, (x + s * tiefe, y, -br / 2), (x + s * tiefe, y, br / 2), (x + s * tiefe * .6, y + ho, br / 2), (x + s * tiefe * .6, y + ho, -br / 2))


TELE = []; STEH = []
BANK = {"Handball": [], "Eishockey": [], "Fussball": []}     # Teams und Offizielle: (x, z, wer, Drehung, steht, Höhe) mit 0 Heim, 1 Gast, 2 offiziell


def belegungen():
    """Alles auf dem Spielfeld, gerechnet ab Oberkante LED-Boden; heben() setzt es am Ende auf BODEN_HOEHE."""
    netto = spielfeld(); heben()
    return netto


def heben():
    for (g, _, _), (p, _) in TEILE.items():
        if g in ("Eishockey", "Handball", "Fussball", "Konzert", "Spielfeld"): p[:] = [(x, y + BODEN_HOEHE, z) for x, y, z in p]
    for l in (TELE, STEH): l[:] = [(x, y + BODEN_HOEHE, z, w) for x, y, z, w in l]
    streifen(teil("Umlauf", "Boden am Spielfeld", "keller"), -ABSTAND, BODEN_HOEHE - .02, 0, BODEN_HOEHE - .02)
    viereck(teil("Umlauf", "Rampe zum Spielfeld", "keller"), (HX, BODEN_HOEHE, -3), (HX, BODEN_HOEHE, 3), (HX + 6, 0, 3), (HX + 6, 0, -3))


def banden():
    """LED-Banden je Sportart: Linien von links nach rechts, vom Feld aus gesehen; dazu Unter- und Oberkante über dem LED-Boden."""
    x, z, h = HB_BANDE; kx, kz, kh, _ = KAEFIG; a, b = KAEFIG_TUER; f = HB_FREI
    p = [(u * .9992, v * .9985) for u, v in rund(*EIS)]
    if sum(q[0] * r[1] - r[0] * q[1] for q, r in zip(p, p[1:] + p[:1])) < 0: p.reverse()
    return {
        "Handball": dict(y0=.06, y1=h, linien=[[(20, z), (-20, z)], [(-20, -z), (-f, -z)], [(f, -z), (20, -z)], [(x, -10), (x, 10)], [(-x, 10), (-x, -10)]]),
        "Eishockey": dict(y0=.2, y1=BANDE - .03, linien=[p + p[:1]]),
        "Fussball": dict(y0=.06, y1=kh - .04, linien=[[(kx, kz), (-kx, kz)], [(-kx, -kz), (-b, -kz)], [(-a, -kz), (a, -kz)], [(b, -kz), (kx, -kz)], [(kx, -kz), (kx, -2.04)], [(kx, 2.04), (kx, kz)], [(-kx, kz), (-kx, 2.04)], [(-kx, -2.04), (-kx, -kz)]])}


def banden_bau():
    """Gehäuse hinter den LEDs; beim Fußball dazu Pfosten, Netz und Türen des Käfigs."""
    B = banden()
    for g in ("Handball", "Fussball"):
        t = teil(g, "Bandengehäuse", "schwarz_hell"); h = B[g]["y1"] + .04
        for (x0, z0), (x1, z1) in B[g]["linien"]:
            q = z0 == z1; n = math.copysign(1, z0 if q else x0); i, a = .02 * n, .14 * n
            if q: kasten(t, *sorted((x0, x1)), 0, h, *sorted((z0 + i, z0 + a)))
            else: kasten(t, *sorted((x0 + i, x0 + a)), 0, h, *sorted((z0, z1)))
    X, Z, h, o = KAEFIG; s, n = teil("Fussball", "Käfiggestell", "stahl"), teil("Fussball", "Ballfangnetz", "fangnetz"); r = .035; aus = .08
    for v in (-1, 1):
        z, x = v * (Z + aus), v * (X + aus)
        for i in range(17): kasten(s, -X + 2 * X * i / 16 - r, -X + 2 * X * i / 16 + r, 0, o, z - r, z + r)
        for i in range(11):
            c = -Z + 2 * Z * i / 10
            if abs(c) > 2.1: kasten(s, x - r, x + r, 0, o, c - r, c + r)
        for c in (-2.1, 2.1): kasten(s, x - r, x + r, 0, o, c - r, c + r)
        kasten(s, -X - aus, X + aus, o - 2 * r, o, z - r, z + r); kasten(s, x - r, x + r, o - 2 * r, o, -Z - aus, Z + aus)
        viereck(n, (-X, h, z), (X, h, z), (X, o, z), (-X, o, z))
        viereck(n, (x, 2, -2.1), (x, 2, 2.1), (x, o, 2.1), (x, o, -2.1)); kasten(s, x - r, x + r, 2, 2 + 2 * r, -2.1, 2.1)
        for w in (-1, 1): viereck(n, (x, h, w * 2.1), (x, h, w * Z), (x, o, w * Z), (x, o, w * 2.1))
        # Türen neben den Ersatzbänken, unten in gelbem Rahmen
        a, b = sorted(v * q for q in KAEFIG_TUER); d = teil("Fussball", "Käfigtüren", "leiste"); zt = -Z - .05
        for c in (a, b): kasten(d, c - .04, c + .04, 0, 2.2, zt - .04, zt + .04)
        for y in (0, h - .06, 2.14): kasten(d, a, b, y, y + .06, zt - .03, zt + .03)
        viereck(n, (a, 0, zt), (b, 0, zt), (b, h, zt), (a, h, zt))


def sicht_bande():
    """Wie viel vom Boden an der nahen Linie hinter der Bande verschwindet: je Belegung (erste Reihe, Reihe 6) in m, Handball auch für die Ausziehtribünen."""
    Y = hoehen(0); o = {}
    weg = lambda auge, d, h, linie: max(0, h * d / (auge - h) - linie)       # d: Auge bis Bande, linie: Bande bis Linie
    for n, (z, h, l) in dict(Handball=(HB_BANDE[1], HB_BANDE[2], HB_BANDE[1] - 10), Eishockey=(15, BANDE, 0), Fussball=(KAEFIG[1], KAEFIG[2], 0)).items():
        o[n] = [round(weg(Y[i] - BODEN_HOEHE + 1.2, HZ + i * REIHE + .3 - z, h, l), 1) for i in (0, 5)]
    o["Ausziehtribüne Tor"] = [round(weg(.2 + .16 * i + 1.2, 24.6 + REIHE * i + .5 - HB_BANDE[0], HB_BANDE[2], HB_BANDE[0] - 20), 1) for i in (0, 4)]
    o["Ausziehtribüne Straße"] = [round(weg(.2 + .22 * i + 1.2, 13 + REIHE * i + .5 - HB_BANDE[1], HB_BANDE[2], HB_BANDE[1] - 10), 1) for i in (0, 2)]
    return o


def eis_kabinen():
    """Eishockey: Spielerbänke, gegenüber die Strafkabinen, dazwischen der Platz der Zeitnehmer."""
    gl, po, ho, bo, li = (teil("Eishockey", n, f) for n, f in (("Schutzglas Bänke", "gelaender"), ("Glaspfosten", "stahl"), ("Spieler- und Strafbänke", "holz"), ("Boden der Bänke", "gummi"), ("Türrahmen in der Bande", "schwarz")))
    hi, ob = 16.42, 2.3
    def glas(p, q, y0=0):
        viereck(gl, (p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], ob, q[1]), (p[0], ob, p[1])); n = max(1, round(math.dist(p, q) / 2.1))
        for i in range(n + 1):
            x, z = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n; kasten(po, x - .025, x + .025, 0, ob, z - .025, z + .025)
        kasten(po, *sorted((p[0] - .02, q[0] + .02)), ob, ob + .04, *sorted((p[1] - .02, q[1] + .02)))
    def tuer(x0, x1, v):
        x0, x1 = sorted((x0, x1)); z = v * 14.95
        for x in (x0, x1): kasten(li, x - .02, x + .02, .02, BANDE + .01, z - .025, z + .025)
        kasten(po, x1 - .16, x1 - .08, BANDE - .02, BANDE + .05, z - .05, z + .2)
    a, b = SPIELERBANK; c, d = STRAFBANK; t = TUNNEL[0]
    for s in (-1, 1):
        w = int(s > 0); X = lambda u, v: sorted((s * u, s * v))
        # Spielerbank: Podest, damit die Spieler über die Bande sehen; außen ebenerdig zum Tunnel
        kasten(bo, *X(a, t), 0, .2, -hi, -15.16); kasten(ho, *X(a + 1.1, t - .3), .62, .69, -15.82, -15.46)
        for u in (a + 1.3, (a + t) / 2 + .4, t - .5): kasten(po, s * u - .03, s * u + .03, .2, .62, -15.7, -15.58)
        glas((s * a, -hi), (s * (t - .1), -hi)); glas((s * a, -15.15), (s * a, -hi)); glas((s * b, -15.15), (s * b, -hi))
        tuer(s * (a + .15), s * (a + 1), -1); tuer(s * (t + .7), s * (t + 1.7), -1)
        BANK["Eishockey"] += [(s * (a + 1.35 + i * .56), -15.64, w, 0, 0, .2) for i in range(13)] + [(s * u, -16.16, 2, 0, 1, .2) for u in (4.4, 6.6, 8.9)]
        # Strafkabine: eigene Tür, Glas nach hinten und zu den Seiten
        kasten(bo, *X(c, d), 0, .2, 15.16, hi); kasten(ho, *X(c + .3, d - 1.2), .62, .69, 15.75, 16.1)
        for u in (c + .5, d - 1.4): kasten(po, s * u - .03, s * u + .03, .2, .62, 15.9, 16.0)
        glas((s * c, hi), (s * d, hi)); glas((s * c, 15.15), (s * c, hi)); glas((s * d, 15.15), (s * d, hi)); tuer(s * (d - .2), s * (d - 1.05), 1)
        BANK["Eishockey"] += [(s * (d - .5), 16.1, 2, math.pi, 1, .2)] + [(s * (c + .7), 15.92, w, math.pi, 0, .2)] * (s > 0)
    # Zeitnehmer in der Mitte
    glas((-c, hi), (c, hi)); kasten(bo, -c, c, 0, .2, 15.16, hi); kasten(teil("Eishockey", "Zeitnehmertisch", "schwarz_hell"), -c + .4, c - .4, .92, .97, 15.18, 15.62)
    kasten(ho, -c + .5, c - .5, .62, .69, 15.85, 16.2); BANK["Eishockey"] += [(x, 16.02, 2, math.pi, 0, .2) for x in (-2.2, -1.1, 0, 1.1, 2.2)]


def spielfeld():
    banden_bau()
    # Eishockey: Bande, Leiste, Schutzglas, Spielerbänke
    p = rund(*EIS); a = rund(EIS[0] + .3, EIS[1] + .3, EIS[2] + .15)
    band(teil("Eishockey", "Bande", "bande"), [(x, 0, z) for x, z in p], [(x, BANDE, z) for x, z in p]); band(teil("Eishockey", "Bande", "bande"), [(x, 0, z) for x, z in a], [(x, BANDE, z) for x, z in a])
    band(teil("Eishockey", "Bande", "bande"), [(x, BANDE, z) for x, z in p], [(x, BANDE, z) for x, z in a])
    band(teil("Eishockey", "Trittleiste", "leiste"), [(x * .9995, 0.01, z * .999) for x, z in p], [(x * .9995, .2, z * .999) for x, z in p])
    gl = teil("Eishockey", "Schutzglas", "gelaender")
    for (x0, z0), (x1, z1) in zip(p, p[1:] + p[:1]):
        n = max(1, round(math.dist((x0, z0), (x1, z1)) / 2.4))
        for i in range(n):
            q = [(x0 + (x1 - x0) * s / n, z0 + (z1 - z0) * s / n) for s in (i, i + 1)]; mx, mz = (q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2
            if mz < 0 and 2 < abs(mx) < 14 and abs(mz) > 14.9: continue      # offen vor den Bänken
            h = BANDE + (GLAS_TOR if abs(mx) > 22 else GLAS_SEITE); viereck(gl, (q[0][0], BANDE, q[0][1]), (q[1][0], BANDE, q[1][1]), (q[1][0], h, q[1][1]), (q[0][0], h, q[0][1]))
    for s in (-1, 1):
        tor("Eishockey", s * 26, s, 1.83, 1.22, 1.1, EIS_DICKE)
    for s in (-1, 1):
        w = int(s > 0)
        BANK["Handball"] += [(s * 8 - 4.7 + 9.4 * i / 12, -11.75, w) for i in range(13)]
        BANK["Fussball"] += [(s * 6.6 - 2.4 + 4.8 * i / 8, -15.65, w) for i in range(9)]
    BANK["Handball"] += [(x, -12.35, 2) for x in (-1.35, -.45, .45, 1.35)]
    kasten(teil("Handball", "Wechselbänke", "holz"), -1.8, 1.8, .42, .5, -12.55, -12.15)
    eis_kabinen()
    # LED-Boden fest eingebaut; bei Konzerten liegt eine Abdeckung für das Publikum darauf
    flaeche(teil("Spielfeld", "LED-Boden Unterbau", "schwarz"), rund(*EIS), -.012)
    flaeche(teil("Konzert", "Abdeckung", "abdeckung"), rund(*EIS), .04)
    for s in (-1, 1):
        tor("Handball", s * 20, s, 3, 2, 1.0, 0); tor("Fussball", s * 23, s, 4, 2, 1.0, 0)
        kasten(teil("Handball", "Wechselbänke", "holz"), s * 8 - 5, s * 8 + 5, .42, .5, -11.9, -11.5)
        kasten(teil("Fussball", "Ersatzbänke", "holz"), s * 6.6 - 2.7, s * 6.6 + 2.7, .42, .5, -15.8, -15.4); kasten(teil("Fussball", "Ersatzbänke", "holz"), s * 6.6 - 2.7, s * 6.6 + 2.7, .6, .95, -15.84, -15.8)
        for x in (-2.6, 0, 2.6): kasten(teil("Fussball", "Bankgestell", "schwarz_hell"), s * 8 + x - .04, s * 8 + x + .04, 0, .95, -15.84, -15.76); kasten(teil("Fussball", "Bankgestell", "schwarz_hell"), s * 8 + x - .04, s * 8 + x + .04, 0, .42, -15.5, -15.42)
    kasten(teil("Handball", "Zeitnehmertisch", "schwarz_hell"), -2, 2, 0, .75, -11.9, -11.3)
    # Ausziehbare Tribünen beim Handball: Stirnseiten 5 Reihen, zur Straße 3 Reihen
    t = teil("Handball", "Ausziehtribünen", "tele")
    for s in (-1, 1):
        for i in range(5):
            y = .20 + .16 * i; x = s * (24.6 + REIHE * i); kasten(t, *sorted((x, x + s * REIHE)), 0, y, -11, 11)
            for b in (-1, 1):
                for q in range(19):
                    TELE.append((x + s * .5, y, b * (.65 + .25 + q * .5), math.atan2(-s, 0)))
    for i in range(3):
        y = .20 + .22 * i; z = 13.0 + REIHE * i; kasten(t, -20, 20, 0, y, z, z + REIHE)
        for b in range(4):
            for q in range(17):
                TELE.append((-20 + b * 10 + 1.0 + q * .5, y, z + .5, math.atan2(0, -1)))
    # Konzert: Bühne, Steg, Türme, Traversen, Mischpult
    x0, x1, br, h = BUEHNE; b = teil("Konzert", "Bühne", "buehne")
    kasten(b, x0, x1, 0, h, -br / 2, br / 2); kasten(b, x1, 3, 0, h - .3, -1.6, 1.6); flaeche_z(b, 6.5, 0, 4.2, 0, h - .3)
    kasten(teil("Konzert", "Vorhang", "vorhang"), x0 - .4, x0 - .2, 0, 17, -16, 16)
    tr = teil("Konzert", "Traversen", "stahl")
    for y in (15.6, 16.3):
        for z in (-12.5, 12.5): stab(tr, (x0, y, z), (x1 + 1, y, z), .12)
        for x in (x0, x0 + 7, x1 + 1): stab(tr, (x, y, -12.5), (x, y, 12.5), .12)
    for z in (-12.5, 12.5):
        for x in (x0, x1 + 1): stab(tr, (x, 0, z), (x, 16.3, z), .35)
        for i in range(12):
            w = math.radians(4 + i * 3); kasten(teil("Konzert", "Lautsprecher", "schwarz_hell"), x1 + .6 - i * .06 * i / 2, x1 + 1.7 - i * .06 * i / 2, 14.6 - i * .42, 15 - i * .42, z - .65, z + .65)
    kasten(teil("Konzert", "Mischpult", "schwarz_hell"), 21, 25, 0, 1.4, -3, 3)
    zuf = random.Random(5)
    # Stehplätze: 2 je m² auf der freien Fläche (§ 1 MVStättVO)
    netto = 0
    for i in range(-28, 60):
        for j in range(-29, 29):
            x, z = i * .5 + .25, j * .5 + .25
            ax, az = max(abs(x) - 21.5, 0), max(abs(z) - 6.5, 0)
            if math.hypot(ax, az) > 7.8 or x < x1 + 2 or (x < 4.5 and abs(z) < 3) or math.hypot(x - 6.5, z) < 5.6 or (20 < x < 26 and abs(z) < 4): continue
            netto += .25
            if zuf.random() < .5: STEH.append((x + zuf.uniform(-.2, .2), .04, z + zuf.uniform(-.2, .2), math.atan2(-1, 0) + zuf.uniform(-.3, .3)))
    return netto


def flaeche_z(t, x, z, r, y0, y1):
    p = [(x + r * math.cos(math.pi * i / 14), z + r * math.sin(math.pi * i / 14)) for i in range(28)]; n = len(t[0]); t[0].append((x, y1, z)); t[0].extend((a, y1, c) for a, c in p)
    t[1].extend((n, n + 1 + (i + 1) % 28, n + 1 + i) for i in range(28)); band(t, [(a, y0, c) for a, c in p], [(a, y1, c) for a, c in p])


def verdeckt():
    """Blicke von den Plätzen auf das Feld (60 × 30 m), die der Videowürfel verstellt; geprüft wird jeder siebte Platz."""
    ziele = [(x, z) for x in range(-30, 31, 10) for z in (-15, -7.5, 0, 7.5, 15) if abs(x) < 30 or abs(z) < 15]; n = alle = 0
    for x, y, z, _ in [s for r in SITZE for s in r][::7]:
        for a, b in ziele:
            alle += 1; dx, dz = a - x, b - z; q = dx * dx + dz * dz
            for r, unten in ((WUERFEL[0] / 2, WUERFEL[2]), (WUERFEL_UNTEN[0], WUERFEL_UNTEN[2])):
                p = (x * dx + z * dz) / q; w = p * p - (x * x + z * z - r * r) / q
                if w > 0 and 0 < -p - math.sqrt(w) < 1 and y + 1.2 + (BODEN_HOEHE - y - 1.2) * (-p - math.sqrt(w)) > unten: n += 1; break
    return n, alle


def wuerfel():
    D, h, y = WUERFEL; R = D / 2 - .08; w = teil("Würfel", "Gehäuse", "wuerfel"); g = teil("Würfel", "Gestell", "schwarz_hell"); s = teil("Würfel", "Kettenzüge", "stahl")
    kreis = lambda r, y, n=48: [(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    def scheibe(t, r, y):
        k = kreis(r, y); n = len(t[0]); t[0].append((0, y, 0)); t[0].extend(k); t[1].extend((n, n + 1 + i, n + 1 + (i + 1) % 48) for i in range(48))
    band(w, kreis(R, y), kreis(R, y + h)); band(w, kreis(R - .5, y), kreis(R - .5, y + h)); band(w, kreis(R - .5, y), kreis(R, y)); scheibe(w, R, y + h); scheibe(w, R - .5, y + 1.8)
    # offenes Gestell an der Unterseite, daran vier kleine Schirme für die unteren Reihen
    ro, ru, yu, b = WUERFEL_UNTEN; k0, k1 = kreis(R - .5, y + .1, 16), kreis(ro - .3, y + .1, 16)
    for i in range(16): stab(g, k0[i], k1[i], .1); stab(g, k1[i], k1[(i + 1) % 16], .1); stab(g, k0[i], (k1[(i + 1) % 16][0], y + 1.5, k1[(i + 1) % 16][2]), .07)
    for i in range(4):
        c, d = [(0, 1), (1, 0), (0, -1), (-1, 0)][i]; e = lambda r, q, v: (c * r + d * q, v, d * r - c * q)
        viereck(w, e(ro - .06, -b / 2 - .1, y + .1), e(ro - .06, b / 2 + .1, y + .1), e(ru - .06, b / 2 + .1, yu - .08), e(ru - .06, -b / 2 - .1, yu - .08))
        for q in (-b / 2, b / 2): stab(g, e(ro - .1, q, y + .1), e(ru - .1, q, yu), .08); stab(g, e(ru - .1, q, yu), e(1.5, q * .4, y + 1.6), .07)
    # Hängung auf dem Raster der Folienkissen, dazwischen das Schild der Arena
    for x, z in ((6, 0), (-6, 0), (0, 6), (0, -6)): stab(s, (x, y + h, z), (x, DECKE, z), .1)
    band(w, kreis(4.42, y + h + .1), kreis(4.42, y + h + 1.1)); scheibe(w, 4.42, y + h + 1.1)
    D, h, y = WUERFEL_RING; R = D / 2 - .06; r = teil("Ring", "Gehäuse Ring", "wuerfel"); s = teil("Ring", "Kettenzüge Ring", "stahl")
    band(r, kreis(R, y), kreis(R, y + h)); band(r, kreis(R - .35, y), kreis(R - .35, y + h))
    for v in (y, y + h): band(r, kreis(R - .35, v), kreis(R, v))
    q = math.sqrt((R - .17) ** 2 - 64)
    for x in (-8, 8):
        for z in (-q, q): stab(s, (x, y + h, z), (x, DECKE, z), .08)


# ---------------------------------------------------------------- Ausgabe
def hinter_buehne(s):
    """Beim Konzert gesperrt: Plätze neben und hinter der Bühne."""
    return s[0] < BUEHNE[1] - 1


def glb():
    bin_, views, accs, meshes, nodes, mats, nr = bytearray(), [], [], [], [], [], {}
    for (g, name, farbe), (p, d) in TEILE.items():
        if not d: continue
        if farbe not in nr:
            nr[farbe] = len(mats); f = FARBEN[farbe]; lin = [round(c ** 2.2, 4) for c in f[:3]]
            mats.append(dict(name=farbe, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=lin + [f[3] if len(f) > 3 else 1], metallicFactor=0, roughnessFactor=.9), **(dict(alphaMode="BLEND") if len(f) > 3 else {})))
        o = len(bin_); bin_ += b"".join(struct.pack("<3f", *q) for q in p); views.append(dict(buffer=0, byteOffset=o, byteLength=len(bin_) - o, target=34962))
        r = [struct.unpack("<3f", struct.pack("<3f", *q)) for q in p]
        accs.append(dict(bufferView=len(views) - 1, componentType=5126, count=len(p), type="VEC3", min=[min(q[k] for q in r) for k in range(3)], max=[max(q[k] for q in r) for k in range(3)]))
        gross = len(p) > 65535; o = len(bin_); bin_ += b"".join(struct.pack("<3I" if gross else "<3H", *t) for t in d); bin_ += b"\0" * (-len(bin_) % 4)
        views.append(dict(buffer=0, byteOffset=o, byteLength=3 * len(d) * (4 if gross else 2), target=34963)); accs.append(dict(bufferView=len(views) - 1, componentType=5125 if gross else 5123, count=3 * len(d), type="SCALAR"))
        meshes.append(dict(name=name, primitives=[dict(attributes=dict(POSITION=len(accs) - 2), indices=len(accs) - 1, material=nr[farbe])])); nodes.append(dict(name=f"{g}|{name}|{farbe}", mesh=len(meshes) - 1))
    j = json.dumps(dict(asset=dict(version="2.0", generator="arena.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))]), separators=(",", ":"), ensure_ascii=False).encode()
    j += b" " * (-len(j) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_)


def pack(liste):
    return base64.b64encode(b"".join(struct.pack("<4h", *(round(v * 250) for v in s[:3]), round(s[3] * 1000)) for s in liste)).decode()


def bildflaeche():
    ro, ru, yu, b = WUERFEL_UNTEN
    return math.pi * (WUERFEL[0] * WUERFEL[1] + WUERFEL_RING[0] * WUERFEL_RING[1]) + 4 * b * math.hypot(ro - ru, WUERFEL[2] - yu)


def daten():
    rr = lambda p: [[round(a, 2), round(b, 2)] for a, b in p]; rr3 = lambda p: [[round(a, 3), round(b, 3)] for a, b in p]
    return dict(tunnel=TUNNEL, banden={k: dict(v, linien=[rr3(l) for l in v["linien"]]) for k, v in banden().items()}, strasse=STRASSE, umlauf=UMLAUF + [LOGE[0]], decke=DECKE, eis=EIS, boden=BODEN, bodenHoehe=BODEN_HOEHE, wuerfel=WUERFEL, ring=WUERFEL_RING, unten=WUERFEL_UNTEN, bild=round(bildflaeche()), buehne=BUEHNE[:3] + (BUEHNE[3] + BODEN_HOEHE,), front=FRONT, medien=MEDIEN_AB, led=LED_BAND,
                schilder=SCHILDER, traeger=TRAEGER, eisDicke=EIS_DICKE, feld=FELD, form=dict(cx=CX, cz=CZ, r=R0, aussen=AUSSEN, ring=RING), streben=streben(),
                baender=[dict(p=rr(ring(d - .06)), y=round(RAENGE[i][1] + BAND_Y[i], 3)) for i, (d, _, _) in enumerate(RAENGE)], dachlinie=dict(p=rr(ring(AUSSEN + 2.24)), y=27.75),
                sitze=[pack([q for q in s if q not in KURVE[0] and q not in KURVE[1]]) for s in SITZE], kurve=[pack(sorted(k)) for k in KURVE], steher=[pack(s) for s in STEHER], presse=pack(PRESSE), rolli=pack(ROLLI), tele=pack(TELE), steh=pack(STEH), bank={k: [[round(q[0], 2), *q[1:]] for q in v] for k, v in BANK.items()}, menschen=pack(MENSCHEN))


def zahlen(netto):
    n = [len(s) for s in SITZE]; fest = sum(n) + len(ROLLI); offen = sum(not hinter_buehne(s) for r in SITZE for s in r) + sum(not hinter_buehne(s) for s in ROLLI)
    steh = int(netto * 2); rg = lambda l, r: sum((q[1] > UMLAUF[0] + 1) == r for q in l)
    st = dict(zahl=[[rg(STEHER[g], r) for r in (0, 1)] for g in (0, 1)], sitze=[[rg(KURVE[g], r) for r in (0, 1)] for g in (0, 1)]); st["summe"] = sum(map(sum, st["zahl"])); mehr = sum(map(sum, st["zahl"])) - sum(map(sum, st["sitze"]))
    return dict(raenge=n[:4], logen=LOGEN[0], logen_sitze=n[4], rolli=len(ROLLI), eishockey=fest + mehr, fussball=fest, handball=fest + mehr + len(TELE), konzert=offen + steh, presse=len(PRESSE), steh=st, konzert_sitz=offen, konzert_steh=steh, tele=len(TELE), buden=list(BUDEN), led=round(EIS[0] * EIS[1] - (4 - math.pi) * EIS[2] ** 2))


def sicht():
    """C-Werte in mm, Blick auf die nahe Seitenlinie beim Handball (Grundlinie an den Stirnseiten ist weiter weg)."""
    o = []
    for r, (d0, _, st) in enumerate(RAENGE):
        Y = hoehen(r); c = []
        for i, N in enumerate(st):
            D = HZ + d0 + i * REIHE + .3 - 10; R = Y[i] + 1.2 - BODEN_HOEHE; c.append(1000 * (D * (N + R) / (D + REIHE) - R))
        o.append((round(min(c)), round(max(c)), round(math.degrees(math.atan(max(st) / REIHE)), 1)))
    return o


# ---------------------------------------------------------------- Pläne
def svg_schnitt():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-58 -36 137 48" font-family="Helvetica,Arial,sans-serif">', '<title>Querschnitt der Arena, 1 Einheit = 1 m</title><rect x="-58" y="-36" width="137" height="48" fill="#eef2f5"/>']
    L = lambda p, s="none", c="#222", w=.12: o.append(f'<polyline points="{" ".join(f"{a:.2f},{-b:.2f}" for a, b in p)}" fill="{s}" stroke="{c}" stroke-width="{w}"/>')
    T = lambda x, y, t, a="middle", g=1.5, c="#222": o.append(f'<text x="{x}" y="{-y}" font-size="{g}" text-anchor="{a}" fill="{c}">{t}</text>')
    h1 = HZ + AUSSEN; v = front_z(0)
    L([(-58, 6), (-h1 - 7, 6), (-h1 - 7, 0), (-h1, 0), (-h1, -.7), (h1, -.7), (h1, 6), (79, 6), (79, -12), (-58, -12)], "#c9b79c", "#8a7a60")
    L([(-58, 6), (-h1 - 22, 6)], c="#555", w=.4)
    for z0, z1, h in ((77, 79, 18),): L([(z0, 6), (z0, 6 + h), (z1, 6 + h), (z1, 6)], "#cbb9a5")
    L([(59, 6), (72, 6)], c="#333", w=.5)
    for s in (-1, 1):
        for r, (d0, _, _) in enumerate(RAENGE):
            Y = hoehen(r); p = [(s * (HZ + d0), Y[0] - (1.2 if r == 0 else .35))]
            for i, y in enumerate(Y): p += [(s * (HZ + d0 + i * REIHE), y), (s * (HZ + d0 + (i + 1) * REIHE), y)]
            p.append((s * (HZ + HINTEN[r]), Y[-1] - .4)); L(p, "#8b9299", "#333")
            o.append(f'<rect x="{s * (HZ + d0) - .15:.2f}" y="{-(Y[0] + BAND_Y[r] + LED_BAND):.2f}" width=".3" height="{LED_BAND}" fill="#e0338a"/>')
            for i, y in enumerate(Y): o.append(f'<circle cx="{s * (HZ + d0 + i * REIHE + .5):.2f}" cy="{-(y + 1.1):.2f}" r=".17" fill="#14506b"/>')
            if r < 3: L([(s * (HZ + HINTEN[r]), Y[-1] - .2), (s * h1, Y[-1] - .2)], c="#5b6066", w=.4)
        L([(s * h1, -.5), (s * h1, DECKE)], c="#444", w=.18 if s > 0 else .35)
        L([(s * h1, DECKE), (s * (h1 + 2.2), 28), (s * (h1 + .6), 28.9), (s * (HZ + RING), SEIL_RAND + .3), (s * (HZ + RING), DECKE + .4)], "#1b1e22")
    zs = [-(HZ + RING) + 2 * (HZ + RING) * i / 40 for i in range(41)]
    for ob in (True, False): L([(z, linse(0, z, ob)) for z in zs], c="#2f7fa8" if ob else "#777", w=.35 if ob else .15)
    for i in range(-4, 5): L([(i * 8, linse(0, i * 8, False)), (i * 8, linse(0, i * 8, True))], c="#777", w=.12)
    L([(-HZ - RING, DECKE), (HZ + RING, DECKE)], c="#e0338a", w=.25); L([(-HZ - RING, DECKE + .9), (HZ + RING, DECKE + .9)], c="#777", w=.12)
    for s in (-1, 1):       # Wand und Buden
        L([(s * (HZ + HINTEN[3]), LOGE[0] - .2), (s * h1, LOGE[0] - .2)], c="#5b6066", w=.4); o.append(f'<rect x="{min(s * (HZ + LOGE[1]), s * (HZ + LOGE[2])):.2f}" y="{-(LOGE[0] + LOGE[3]):.2f}" width="{LOGE[2] - LOGE[1]:.2f}" height="{LOGE[3]}" fill="#d9a92b"/>'); o.append(f'<circle cx="{s * (HZ + HINTEN[3] + .55):.2f}" cy="{-(LOGE[0] + 1.1):.2f}" r=".17" fill="#14506b"/>')
        for r, y in enumerate(UMLAUF):
            o.append(f'<rect x="{min(s * (HZ + WAND[r]), s * (HZ + BUDE[r])):.2f}" y="{-(y + 2.3):.2f}" width="{BUDE[r] - WAND[r]:.2f}" height="2.3" fill="#d9702b"/>')
    ro, ru, yu, _ = WUERFEL_UNTEN; L([(-ro, WUERFEL[2]), (-ru, yu), (ru, yu), (ro, WUERFEL[2])], "#e0338a", "#222"); L([(-4.4, 18.4), (-4.4, 19.2), (4.4, 19.2), (4.4, 18.4)], "#222")
    for lz, h, y in (WUERFEL, WUERFEL_RING): L([(-lz / 2, y), (-lz / 2, y + h), (lz / 2, y + h), (lz / 2, y), (-lz / 2, y)], "#e0338a", "#222")
    L([(v, 6), (v, FRONT[3]), (h1, FRONT[3] + .6)], c="#2f7fa8", w=.35); L([(v + .3, MEDIEN_AB), (v + .3, FRONT[3])], c="#e0338a", w=.3)
    L([(-15, BODEN_HOEHE), (15, BODEN_HOEHE)], c="#2f7fa8", w=.5)
    T(0, 14.6, "Videowürfel", c="#fff", g=1.4); T(0, 33.0, "Seildach mit Folienkissen", g=1.4); T(0, 1.4, "LED-Boden mit Kühlung, 6 m unter der Straße", g=1.3)
    for r, y in enumerate(UMLAUF): T(HZ + 24.9, y + .8, f"Umlauf {r + 1}", g=1.0); T(-HZ - (4.6, 13.0, 16.2)[r], (7.0, 13.0, 15.6)[r], f"Rang {r + 1}", g=1.2)
    T(-HZ - 15.6, 19.6, "Rang 4", g=1.2); T(-HZ - 16.6, 21.6, "Logen", g=1.2)
    T(v + 1, 15.5, "Glasfront", "start", 1.3); T(v + 1, 13.7, "mit LEDs", "start", 1.3); T(66, 7, "Straße", g=1.3); T(-h1 - 3.4, 1, "Anlieferung", g=1.1)
    L([(-58 + 2, -9.5), (-58 + 22, -9.5)], w=.3); T(-46, -8.6, "20 m", g=1.3)
    return "\n".join(o + ["</svg>"])


def svg_grundriss():
    b = HX + AUSSEN
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-85 -62 170 140" font-family="Helvetica,Arial,sans-serif">', '<title>Grundriss der Arena auf Straßenhöhe mit allen Rängen, 1 Einheit = 1 m</title><rect x="-85" y="-62" width="170" height="140" fill="#dcdad5"/>']
    f = lambda p: " ".join(f"{x:.2f},{z:.2f}" for x, z in p)
    T = lambda x, z, t, g=2.2, c="#222", a="middle": o.append(f'<text x="{x}" y="{z}" font-size="{g}" text-anchor="{a}" fill="{c}">{t}</text>')
    o.append('<rect x="-85" y="59" width="170" height="13" fill="#55585e"/>'); T(0, 67, "Straße mit Straßenbahn", c="#fff")
    X = FRONT[0]; fr = [(-X + 2 * X * i / 40, front_z(-X + 2 * X * i / 40)) for i in range(41)]
    o.append(f'<polygon points="{f([(-X, 30)] + fr + [(X, 30)])}" fill="#f3ece0" stroke="#2f7fa8" stroke-width=".5"/>')
    for s in (-1, 1):
        o.append(f'<rect x="{min(s * X, s * (b + .5))}" y="34" width="{b + .5 - X}" height="14.3" fill="#9a5a46"/>'); o.append(f'<rect x="{58.5 + 9.5 + .5 if s > 0 else -85}" y="32" width="16.5" height="16.3" fill="#b9ad9b"/>')
    o.append(f'<polygon points="{f(ring(AUSSEN))}" fill="#f3ece0" stroke="#222" stroke-width=".7"/>')
    o.append(f'<polygon points="{f(ring(LOGE[2]))}" fill="#d9a92b"/><polygon points="{f(ring(HINTEN[3]))}" fill="#b9ccd6"/><polygon points="{f(ring(RAENGE[3][0]))}" fill="#8fa9b8" stroke="#e0338a" stroke-width=".5"/><polygon points="{f(ring(RAENGE[2][0]))}" fill="#e9e4da" stroke="#e0338a" stroke-width=".5"/>')
    for k, q in enumerate(BL):
        for t in ((0,) if laenge(q, 0) < 8 and q[0] == "g" else (0, .5)):
            a, e = P(q, t, RAENGE[3][0] if t == 0 else HINTEN[3]), P(q, t, LOGE[2]); o.append(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{e[0]:.2f}" y2="{e[1]:.2f}" stroke="{"#fff" if t == 0 else "#7a5c10"}" stroke-width="{1.2 if t == 0 else .25}"/>')
    for r, c in ((1, "#5f8aa1"), (0, "#2f6b88")):
        o.append(f'<polygon points="{f(ring(HINTEN[r]))}" fill="{c}"/><polygon points="{f(ring(RAENGE[r][0]))}" fill="#e9e4da" stroke="#e0338a" stroke-width=".5"/>')
        for k, q in enumerate(BL):
            tr = treppe(k, r, 99); t = (tr[0] + tr[1]) / 2 / laenge(q, 0) if q[0] == "g" else 0
            a, e = P(q, t, RAENGE[r][0] + (TOR_REIHEN * REIHE if r == 0 and k == 9 else 0)), P(q, t, HINTEN[r]); o.append(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{e[0]:.2f}" y2="{e[1]:.2f}" stroke="{"#fff" if k % 2 == 0 else "#ffd76a"}" stroke-width="{tr[1] - tr[0]:.2f}"/>')
    for d, c in ((BUDE[0], "#d9702b"),): o.append(f'<polygon points="{f(ring(d))}" fill="none" stroke="{c}" stroke-width=".5" stroke-dasharray="1.6 .8"/>')
    for s in (-1, 1):
        a, b, n = TUNNEL; k0, k1, d0, d1 = KABINE; R = lambda x0, x1, e0, e1, z: o.append(f'<rect x="{min(s * x0, s * x1):.2f}" y="{-HZ - e1:.2f}" width="{x1 - x0:.2f}" height="{e1 - e0:.2f}" {z}/>')
        R(a, b, 0, n * REIHE, 'fill="#e9e4da"'); R(a, b, n * REIHE, d1, 'fill="#fff" fill-opacity=".35" stroke="#222" stroke-width=".25" stroke-dasharray=".8 .5"')
        R(k0, k1, d0, d1, f'fill="{"#ff7a1a" if s < 0 else "#0f5fd6"}" fill-opacity=".75" stroke="#222" stroke-width=".25" stroke-dasharray=".8 .5"'); T(s * (k0 + k1) / 2, -HZ - 14.3, "Umkleide", 1.6, "#fff"); T(s * (k0 + k1) / 2, -HZ - 12.4, "Heim" if s < 0 else "Gast", 1.6, "#fff")
    R2 = lambda x0, x1, z0, z1, t, c, g=1.3: (o.append(f'<rect x="{x0}" y="{z0:.2f}" width="{x1 - x0:.2f}" height="{z1 - z0:.2f}" fill="{c}" fill-opacity=".9" stroke="#222" stroke-width=".25" stroke-dasharray=".8 .5"/>'), [T((x0 + x1) / 2, (z0 + z1) / 2 + .5 + (i - (len(t) - 1) / 2) * 1.8, w, g) for i, w in enumerate(t)])
    h, a = -HZ - 19.6, HZ + 11.0
    for q in ((14.4, 17.9, h, h + 8.6, ('Schiri',), '#ffe08a', 1.1), (18.1, 21.6, h, h + 8.6, ('Doping',), '#cfe3e6', 1.0), (-21.6, -14.4, h, h + 8.6, ('Sanität',), '#cfe3e6'), (-21.6, -15.2, a, a + 8.6, ('Künstler',), '#f2c6c0'), (-15, -8.6, a, a + 8.6, ('Künstler',), '#f2c6c0'), (-8.4, -1.2, a, a + 8.6, ('Produktion',), '#f2c6c0'), (-1, 12.6, a, a + 8.6, ('Pressekonferenz',), '#c9d6ef'), (12.8, 21.6, a, a + 8.6, ('Medienraum',), '#c9d6ef'), (KAELTE[0], KAELTE[1], -KAELTE[3], -KAELTE[2], ('Lager Bühne', 'und Tribünen'), '#ddd')): R2(*q)
    for k in KERN:
        L = laenge(BL[k], KERN_D[1]); p = [P(BL[k], (1.45 + (L - 2.9) * i / 8) / L, KERN_D[0])[:2] for i in range(9)] + [P(BL[k], (1.45 + (L - 2.9) * i / 8) / L, KERN_D[2])[:2] for i in range(8, -1, -1)]; o.append(f'<polygon points="{f(p)}" fill="#0b7a3a"/>')
    for s in (-1, 1):
        for z in KOPF_LAUF: o.append(f'<rect x="{min(s * 47, s * 57.5)}" y="{z}" width="10.5" height="2.3" fill="#0b7a3a"/>')
        for x in (42.45, 40.1): o.append(f'<rect x="{min(s * x, s * (x + 2.2))}" y="43.7" width="2.2" height="2.3" fill="#fff" stroke="#0b7a3a" stroke-width=".4"/>')
    R2(-40, -24, 46.4, 49.4, ('Restaurant',), '#e8b58a', 1.6); R2(24.5, 39.5, 46.4, 49.2, ('Ruhmeshalle',), '#e8c878', 1.6); T(52, 47.6, 'VIP-Eingang', 1.5, '#fff')
    g, n = ((HEIM, '#ff7a1a'), (GAST_, '#0f5fd6')), 0
    for bl, c in g:
        for r in (0, 1):
            p = [P(BL[k], i / 4, RAENGE[r][0] + .2)[:2] for k in bl for i in range(5)] + [P(BL[k], i / 4, HINTEN[r] - .2)[:2] for k in reversed(bl) for i in range(4, -1, -1)]; o.append(f'<polygon points="{f(p)}" fill="{c}" fill-opacity=".55"/>')
    x, z, _ = P(BL[22], 1, 5); T(x, z, 'Heimkurve', 1.7, '#fff'); x, z, _ = P(BL[10], 1, 5); T(x + 2, z, 'Gäste', 1.7, '#fff')
    x0, x1, z0, z1 = KAELTE; o.append(f'<rect x="{x0}" y="{z0}" width="{x1 - x0:.2f}" height="{z1 - z0:.2f}" fill="#bfe6f5" fill-opacity=".85" stroke="#222" stroke-width=".25" stroke-dasharray=".8 .5"/>'); T((x0 + x1) / 2, 8.8, "Eis und", 1.6); T((x0 + x1) / 2, 10.9, "Kälte", 1.6)
    o.append(f'<rect x="{HX}" y="-3" width="{TOR_REIHEN * REIHE}" height="6" fill="#e9e4da"/>')
    o.append(f'<polygon points="{f(rund(*EIS))}" fill="#fff" stroke="#444" stroke-width=".4"/><rect x="-23" y="-14" width="46" height="28" fill="none" stroke="#2f8f4e" stroke-width=".35"/><rect x="-23" y="-12" width="46" height="24" fill="#dff" stroke="#d9702b" stroke-width=".3"/><rect x="-20" y="-10" width="40" height="20" fill="none" stroke="#d9702b" stroke-width=".25"/>')
    for l in banden()["Handball"]["linien"]: o.append(f'<polyline points="{f(l)}" fill="none" stroke="#e0338a" stroke-width=".45"/>')
    o.append('<circle r="8" fill="#e0338a" fill-opacity=".25" stroke="#e0338a" stroke-width=".3"/><circle r="10" fill="none" stroke="#e0338a" stroke-width=".4"/>'); T(0, .8, "Videowürfel")
    T(0, 47.6, "Umlauf 1 und Foyer"); T(0, 57, "Glasfront"); T(-52, 40.7, "Treppen", 1.6, "#fff"); T(52, 40.7, "Treppen", 1.6, "#fff"); T(-20, -47, "Rampe zur Anlieferung", 2)
    o.append(f'<line x1="-80" y1="-57" x2="-60" y2="-57" stroke="#222" stroke-width=".5"/>'); T(-70, -58, "20 m", 2)
    return "\n".join(o + ["</svg>"])


def baue():
    raenge(); umlaeufe(); treppenhaeuser(); untergeschoss(); presse(); stehplaetze(); foyer(); fassade(); dach(); stadt(); netto = belegungen(); wuerfel()
    return netto


if __name__ == "__main__":
    netto = baue(); z = zahlen(netto); c = sicht()
    if "--pruefen" not in sys.argv:
        g = glb(); (HIER / "Sportarena.glb").write_bytes(g)
        (HIER / "Schnitt.svg").write_text(svg_schnitt(), encoding="utf-8"); (HIER / "Grundriss.svg").write_text(svg_grundriss(), encoding="utf-8")
        v = HIER / "ansicht_vorlage.html"
        if v.exists():
            (HIER / "Sportarena_3D.html").write_text(v.read_text(encoding="utf-8").replace("@@GLB@@", base64.b64encode(g).decode()).replace("@@DATEN@@", json.dumps(daten(), separators=(",", ":"))).replace("@@ZAHLEN@@", json.dumps(z)).replace("@@ARENA@@", (HIER / "arena.js").read_text(encoding="utf-8")), encoding="utf-8")
        print("Dreiecke im Modell:", sum(len(d) for _, d in TEILE.values()), " Teile:", len(TEILE), f" {len(g) / 1e6:.1f} MB")
    print("Plätze:", z); print("C-Werte min/max in mm, Neigung in Grad:", c); print("Hinter der Bande verdeckter Bodenstreifen in m (vorn, hinten):", sicht_bande())
    mehr = max(z["handball"], z["konzert"], z["eishockey"]); soll = math.ceil(mehr / 200 * 2) / 2 * 1.2; ist = (TUEREN[0] - 5) * TUEREN[1] + TUEREN_SEITE[0] * TUEREN_SEITE[1]
    print(f"Rettungswege: nötig {soll:.1f} m für {mehr} Personen, vorhanden {ist:.1f} m"); print("Umläufe:", UMLAUF, "Hülle:", 2 * (HX + AUSSEN), "x", HZ + AUSSEN + front_z(0), "Steg netto", netto)
    n, alle = verdeckt(); print(f"Vom Videowürfel verstellte Blicke aufs Feld: {n} von {alle}")
    print("Würfel m²:", round(bildflaeche()), " Medienfläche m²:", round(sum(math.dist((a, front_z(a)), (a + .5, front_z(a + .5))) for a in [-45 + .5 * i for i in range(180)]) * (FRONT[3] - MEDIEN_AB)), " LED-Boden m²:", z["led"])
    f = fluchtwege(z); print("Treppen nach unten (Personen darüber, nötig m, vorhanden m):", f); st = z["steh"]
    tueren = [(st["zahl"][g][r] + (len(ROLLI) * 0), (2 * TUER if g == 0 else TUER) / 1.2 * 200) for g in (0, 1) for r in (0, 1)]; print("Stehplätze Heim und Gast, je Rang 1 und 2:", st, "je Tür erlaubt:", tueren, " Presseplätze:", len(PRESSE)); assert all(q[2] <= q[3] for q in f) and all(a <= b for a, b in tueren), "Fluchtwege reichen nicht"
    voll = max(z["raenge"][0] + len(ROLLI), z["raenge"][1], z["raenge"][2]) / 14
    print(f"Treppen: je Rang 14, bis {voll:.0f} Personen, nötig {voll / 200 * 1.2:.2f} m, vorhanden {GANG:.2f} m; dazu je Rang 14 Zwischentreppen von {ZWISCHEN:.2f} m; längste Reihe zwischen zwei Treppen: {LAENGSTE[False]} Sitze, in einer Sackgasse: {LAENGSTE[True]}, Sitze bis {LAENGSTE['breite']:.2f} m breit")
    print(f"Rang 4: {z['raenge'][3]} Sitze, {z['logen']} Logen mit {z['logen_sitze']} Balkonplätzen; je Treppe {z['raenge'][3] / 28:.0f} Personen; Gang hinter den Rängen in m: {[round(WAND[r] - HINTEN[r] + (REIHE if r == 2 else 0) - (.5 if r == 0 else 0), 2) for r in range(3)]}")
    k4 = [HZ + RAENGE[3][0] + i * REIHE + .5 for i in (1, 2)]; print('Rang 4, verdeckter Streifen an der nahen Seitenlinie Handball in m, Reihe 2 und 3:', [round((hoehen(3)[i] + 1.2 - BODEN_HOEHE) / ((.585 - .06) / REIHE) - (a - 10), 1) for i, a in zip((1, 2), k4)])
    e, h = HZ + RAENGE[2][0] + 4 * REIHE + .5, hoehen(2)[4] + 1.2; u = RAENGE[3][1] + BAND_Y[3]; print(f"Rang 3, letzte Reihe: sieht am Würfel bis {h + (u - h) / (e - HZ - RAENGE[3][0]) * (e - WUERFEL_RING[0] / 2):.1f} m")
    print("Buden je Umlauf:", BUDEN, f" Abstand der Dachträger vom Kissenraster: {raster():.2f} m")
    assert LAENGSTE[False] <= REIHE_MAX[0] and LAENGSTE[True] <= REIHE_MAX[1] and n == 0 and raster() < .3 and voll / 200 * 1.2 <= GANG and ist >= soll and min(q[0] for q in c[:3]) >= 60 and max(q[2] for q in c[:3]) <= 35 and c[3][2] <= 36.3, "Prüfung nicht bestanden"
