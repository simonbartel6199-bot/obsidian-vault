#!/usr/bin/env python3
"""Fußballstadion zwischen Beaux-Arts-Häusern und Wasser.

Dieses Skript ist die Quelle des Stadions. Es braucht nur Python 3, keine Pakete.
    python3 stadion.py            baut Fussballstadion.glb, die beiden Pläne und Fussballstadion_3D.html
    python3 stadion.py --pruefen  rechnet Plätze, Sichtlinien, Treppen, Blick aus den Türmen und Blick von der Straße nach

Einheit Meter. x = längs zum Spielfeld, y = Höhe, z = zur Straße hin; das Wasser liegt bei negativem z.
y = 0 ist der Rasen, die Straße liegt auf STRASSE. Geändert wird nur der Block MASSE.
"""
import base64, json, math, random, struct, sys
from pathlib import Path

HIER = Path(__file__).resolve().parent

# ---------------------------------------------------------------- MASSE
FELD = (105.0, 68.0)
STRASSE = 1.5                 # so tief liegt der Rasen unter der Straße; tiefer nicht, weil daneben Wasser ist
WASSER = -1.0                 # Wasserspiegel, 2,5 m unter der Uferkante
RAND = (7.5, 8.5)             # Seitenlinie und Torlinie bis zur ersten Reihe
REIHE = 0.80                  # Tiefe einer Reihe
SITZ = 0.50
UNTEN = (20, 0.90)            # Unterrang: Reihen, Höhe der ersten Reihe über dem Rasen
OBEN = (20, 10.6, 12.8, 0.57) # Oberrang: Reihen, Höhe der ersten Reihe, Vorderkante hinter der ersten Reihe, Stufe (mehr als 3 × 19 cm sind auf der Treppe nicht erlaubt)
C_ZIEL = 0.09                 # Sichtlinie im Unterrang: so weit sieht man über den Vordermann hinweg
GAENGE = {"lang": 7, "kurz": 5}   # Treppen je Tribüne
GANG, GANG_STEH = 1.20, 2.40      # Breite der Treppen, im Stehplatzbereich doppelt
MUNDLOCH = (4, 5, 1.80)       # Zugang im Oberrang: hinter Reihe 5, fünf Reihen tief, Breite neben der Treppe
STEHTRIBUENE = "West"         # Unterrang dieser Tribüne mit Stehplätzen; None = überall Sitze
ROLLI = 0.95                  # Breite eines Rollstuhlplatzes
HINTEN = 29.8                 # Rückseite der Tribünen, Abstand von der ersten Reihe
TREPPEN = (4, 2, 2.40)        # Treppenanlagen je Tribüne, Läufe je Anlage, Breite
HAUS_TIEFE = 12.0             # Häuserzeile vor der Straßentribüne
STRASSE_BREITE = 22.0
FLUSS = 340.0                 # bis zum anderen Ufer
UFERWEG = 9.0                 # Weg zwischen Tribüne und Wasser
GASSE = 12.0                  # Gassen an den Stirnseiten
STOCKWERKE = (5.0, 4.2, 3.8, 3.4, 3.0)   # Häuser: Erdgeschoss bis 4. Obergeschoss
MANSARDE = 5.0
TORE = (10, 2)                # Tordurchgänge: Häuser des Stadions, dazu je ein Nachbarhaus über den Gassen
UFER_AUS = 16.0               # Breite des Ufers links und rechts vom Stadion, zugleich Ausgang
TURM = [(54, -52), (56.5, -46.5), (65.5, -37.5), (71, -35), (90, -35), (90, -58), (80, -74), (62, -80), (54, -76)]   # Grundriss des rechten Turms
TURM_GLAS = (0, 1, 2, 5, 6)   # Seiten aus Glas: drei zum Spielfeld, zwei zum Wasser
TURM_BUNT = (4, 7)            # Seiten mit roten und orangen Platten
TURM_GESCHOSS = (6.0, 3.7, 6) # erstes Geschoss (y), Geschosshöhe, Zahl
TURM_DACH = (31.0, 28.6)      # Oberkante auf der Seite der Stirntribüne und am Wasser (y); schräg wie im Vorbild

LX, LZ = FELD[0] / 2, FELD[1] / 2
VX, VZ = LX + RAND[1], LZ + RAND[0]          # erste Reihe
KAI = -(VZ + HINTEN + UFERWEG)
FRONT = VZ + HINTEN + 1.0 + HAUS_TIEFE       # Bauflucht der Häuser
TRIB = {"Straße": ("lang", LX), "Wasser": ("lang", LX), "Ost": ("kurz", LZ), "West": ("kurz", LZ)}


def P(s, u, d):
    """Punkt der Tribüne s: u längs, d Meter hinter der ersten Reihe."""
    return {"Straße": (u, VZ + d), "Wasser": (u, -VZ - d), "Ost": (VX + d, u), "West": (-VX - d, u)}[s]


BLICK = {"Straße": math.pi, "Wasser": 0.0, "Ost": -math.pi / 2, "West": math.pi / 2}


def stufen():
    """Höhen der Reihen. Im Unterrang wächst die Stufe so, dass die Sichtlinie überall gleich gut ist."""
    y = [UNTEN[1]]
    for i in range(UNTEN[0] - 1):
        D, R = RAND[0] + i * REIHE + .3, y[-1] + 1.2
        y.append(y[-1] + math.ceil(((R + C_ZIEL) * (D + REIHE) / D - R) * 200) / 200)
    return y, [OBEN[1] + i * OBEN[3] for i in range(OBEN[0])]


HU, HO = stufen()
UMLAUF = [STRASSE, round(HU[-1], 3), round(HO[MUNDLOCH[0]], 3)]
OBERKANTE = HO[-1]


def gaenge(s):
    art, l = TRIB[s]; n = GAENGE[art]; a = 2 * l / n
    return [-l + a * (i + .5) for i in range(n)]


# ---------------------------------------------------------------- Bauteile
FARBEN = {
    "beton": (.66, .66, .65), "beton_dunkel": (.42, .43, .44), "stufe": (.56, .57, .58), "treppe": (.86, .84, .78), "umlauf": (.62, .60, .56), "schwarz": (.05, .055, .065),
    "stahl": (.80, .82, .84), "weiss": (.93, .93, .92), "glas": (.50, .68, .74, .22), "gelaender": (.72, .85, .90, .22), "rasen_a": (.24, .47, .17), "rasen_b": (.28, .53, .20), "rand": (.22, .42, .16), "linie": (.96, .97, .95),
    "stein": (.84, .79, .69), "stein_a": (.80, .74, .63), "stein_b": (.86, .81, .72), "stein_c": (.76, .71, .62), "stein_d": (.83, .76, .67), "schiefer": (.27, .30, .35), "schiefer_b": (.33, .34, .37), "kupfer": (.39, .58, .52), "zink": (.50, .54, .57), "kamin": (.58, .36, .27),
    "eisen": (.09, .10, .11), "fenster_an": (1.0, .83, .55), "fenster_aus": (.17, .22, .27), "laden": (.98, .88, .70), "tor": (.23, .14, .09),
    "platte_a": (.72, .13, .10), "platte_b": (.84, .24, .11), "platte_c": (.90, .43, .14), "platte_d": (.55, .09, .09), "licht": (1.0, .95, .84), "boden": (.70, .62, .52), "bild": (.04, .06, .10), "moebel": (.32, .22, .15),
    "asphalt": (.24, .25, .27), "gehweg": (.67, .65, .61), "pflaster": (.60, .56, .50), "markierung": (.92, .92, .88), "stamm": (.31, .23, .17), "laub": (.27, .43, .19), "laub_b": (.34, .49, .22), "ufer": (.35, .46, .27), "fern": (.63, .67, .69), "fern_b": (.57, .62, .65),
    "kiosk": (.24, .31, .30), "bande": (.12, .22, .35), "netz": (.95, .95, .95, .28), "boot": (.93, .92, .88), "boot_b": (.44, .20, .15), "auto_a": (.16, .20, .28), "auto_b": (.55, .57, .58), "auto_c": (.45, .12, .12), "bank": (.15, .28, .42),
}
TEILE, MODULE, KNOTEN = {}, {}, []       # feste Teile; wiederholte Bauteile; deren Standorte
MENSCHEN, SITZE, STEHER, ROLLIS = [], {}, {}, {}


def teil(gruppe, farbe):
    return TEILE.setdefault((gruppe, farbe), ([], []))


def viereck(t, a, b, c, d):
    p, f = t; n = len(p); p += [a, b, c, d]; f += [(n, n + 1, n + 2), (n, n + 2, n + 3)]


def kasten(t, x0, x1, y0, y1, z0, z1, ohne=""):
    """Kasten; ohne nennt weggelassene Seiten: u unten, o oben, h hinten (z0), v vorn (z1), l links, r rechts."""
    x0, x1 = sorted((x0, x1)); z0, z1 = sorted((z0, z1))
    e = [(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; p, f = t; n = len(p); p += e
    for s, (a, b, c, d) in dict(u=(0, 1, 2, 3), o=(4, 7, 6, 5), h=(0, 4, 5, 1), r=(1, 5, 6, 2), v=(2, 6, 7, 3), l=(3, 7, 4, 0)).items():
        if s not in ohne: f += [(n + a, n + b, n + c), (n + a, n + c, n + d)]


def quader(t, s, u0, u1, d0, d1, y0, y1, ohne=""):
    (a, b), (c, d) = P(s, u0, d0), P(s, u1, d1); kasten(t, a, c, y0, y1, b, d, ohne)


def platte(t, s, u0, u1, d0, y0, d1, y1):
    q = []
    for u, d, y in ((u0, d0, y0), (u1, d0, y0), (u1, d1, y1), (u0, d1, y1)):
        x, z = P(s, u, d); q.append((x, y, z))
    viereck(t, *q)


def stab(t, a, b, w):
    v = [b[i] - a[i] for i in range(3)]; l = math.hypot(*v) or 1; v = [q / l for q in v]; h = (0, 1, 0) if abs(v[1]) < .9 else (1, 0, 0)
    u = [v[1] * h[2] - v[2] * h[1], v[2] * h[0] - v[0] * h[2], v[0] * h[1] - v[1] * h[0]]; l = math.hypot(*u); u = [q / l for q in u]
    s = [v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0]]; p, f = t; n = len(p); k = w / 2
    for e in (a, b):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p.append(tuple(e[q] + (u[q] * i + s[q] * j) * k for q in range(3)))
    for i in range(4):
        j = (i + 1) % 4; f += [(n + i, n + j, n + 4 + j), (n + i, n + 4 + j, n + 4 + i)]


def vieleck(t, p, y):
    """Waagerechte oder schräge Fläche; y ist Zahl oder Funktion."""
    f = y if callable(y) else lambda x, z: y
    m = (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)); P_, F = t; n = len(P_); P_.append((m[0], f(*m), m[1])); P_ += [(x, f(x, z), z) for x, z in p]
    F += [(n, n + 1 + i, n + 1 + (i + 1) % len(p)) for i in range(len(p))]


def boden(t, x0, x1, z0, z1, y, loecher):
    xs = sorted({x0, x1} | {v for l in loecher for v in l[:2] if x0 < v < x1}); zs = sorted({z0, z1} | {v for l in loecher for v in l[2:] if z0 < v < z1})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(l[0] <= (a + b) / 2 <= l[1] and l[2] <= (c + d) / 2 <= l[3] for l in loecher): viereck(t, (a, y, c), (b, y, c), (b, y, d), (a, y, d))


# ---------------------------------------------------------------- Tribünen
def sitzreihe(s, u0, u1, d, y, ziel, breite=SITZ):
    n = int((u1 - u0 + 1e-6) / breite)
    for i in range(n):
        x, z = P(s, (u0 + u1) / 2 + (i - (n - 1) / 2) * breite, d + REIHE * .62); ziel.append((x, y, z, BLICK[s]))
    return n


REIHEN = {}       # größte Zahl Sitze zwischen zwei Treppen und in einer Sackgasse


def freie(s, r, i):
    """Abschnitte einer Reihe ohne Treppen und Zugänge."""
    l = TRIB[s][1]; w = (GANG_STEH if steht(s, r) else GANG) / 2; k = -l; o = []
    for a in gaenge(s):
        o.append((k, a - w)); k = a + w
        if r and MUNDLOCH[0] < i <= MUNDLOCH[0] + MUNDLOCH[1]: k += MUNDLOCH[2]
    return o + [(k, l)]


def steht(s, r):
    return r == 0 and s == STEHTRIBUENE


def tribuene(s):
    g = "Tribüne " + s; l = TRIB[s][1]; st, hell, bet, dk = teil(g, "stufe"), teil(g, "treppe"), teil(g, "beton"), teil(g, "beton_dunkel"); gl, sta = teil(g, "gelaender"), teil(g, "stahl")
    for r, (H, d0) in enumerate(((HU, 0.0), (HO, OBEN[2]))):
        SITZE[(s, r)], sit = [], None; sit = SITZE[(s, r)]; STEHER.setdefault((s, r), []); ROLLIS.setdefault((s, r), [])
        vor = H[0] - (.95 if r else H[0]); quader(bet, s, -l, l, d0 - .18, d0, vor, H[0] + (.25 if r else .35)); platte(gl, s, -l, l, d0 - .09, H[0] + (.25 if r else .35), d0 - .09, H[0] + 1.0); quader(sta, s, -l, l, d0 - .12, d0 - .06, H[0] + .98, H[0] + 1.03)
        for i, y in enumerate(H):
            d = d0 + i * REIHE; ab = H[i - 1] if i else y; loch = r and MUNDLOCH[0] < i <= MUNDLOCH[0] + MUNDLOCH[1]; nach = r and i == MUNDLOCH[0] + MUNDLOCH[1] + 1
            w = (GANG_STEH if steht(s, r) else GANG) / 2; stueck, k = [], -l
            for a in gaenge(s):
                if loch: stueck.append((k, a + w)); k = a + w + MUNDLOCH[2]
            stueck.append((k, l))
            for a, b in stueck: platte(st, s, a, b, d, y, d + REIHE, y)
            for a, b in stueck if loch else [(-l, l)]:
                if i: platte(st, s, a, b, d, ab, d, y)
            if nach:                                   # Sturz über dem Zugang
                for a in gaenge(s): platte(bet, s, a + w, a + w + MUNDLOCH[2], d, UMLAUF[2] + 2.45, d, y)
            for a in gaenge(s):                        # Treppen
                m = 0 if not i else round((y - ab) / .19 + .2)
                for q in range(m):                     # Zwischenstufen vor der Kante
                    yy = ab + (y - ab) * (q + 1) / m; dd = d - (m - 1 - q) * .27 - .0; quader(hell, s, a - w, a + w, dd, dd + .29, ab, yy + .012, "u")
                if not m: quader(hell, s, a - w, a + w, d, d + .3, y, y + .012, "u")
            ab_ = freie(s, r, i)
            if steht(s, r):
                for e, (a, b) in enumerate(ab_):
                    h = (H[i + 1] - y) / 2 if i + 1 < len(H) else 0
                    if h: quader(st, s, a, b, d + REIHE / 2, d + REIHE, y, y + h, "uh")
                    for hs in (0, 1):
                        n = int((b - a) * 2)
                        for q in range(n):
                            x, z = P(s, a + (b - a) * (q + .5) / n, d + REIHE * (.25 + .5 * hs)); STEHER[(s, r)].append((x, y + h * hs, z, BLICK[s]))
                    if i and i % 2 == 0:               # Wellenbrecher nach je vier halben Stufen, versetzt
                        L = b - a; v = [(.05, .45), (.60, .95)] if i % 4 == 0 else [(.27, .73)]
                        for p, q in v if L > 8 else [(.1, .9)]:
                            u0, u1 = a + L * p, a + L * q; quader(sta, s, u0, u1, d - .05, d + .03, y + 1.04, y + 1.12)
                            for f in range(4): m = u0 + (u1 - u0) * f / 3; quader(sta, s, m - .03, m + .03, d - .05, d + .03, y, y + 1.05, "uo")
            elif r == 0 and i == len(H) - 1 and s != STEHTRIBUENE:
                for a, b in ab_: sitzreihe(s, a, b, d, y, ROLLIS[(s, r)], ROLLI)
            else:
                for e, (a, b) in enumerate(ab_):
                    n = sitzreihe(s, a, b, d, y, sit); c = "Sackgasse" if e in (0, len(ab_) - 1) else "zwischen"; REIHEN[c] = max(REIHEN.get(c, 0), n)
        # Wangen an den Enden
        for e in (-l, l):
            o = 1 if e > 0 else -1
            for i, y in enumerate(H): quader(bet, s, e, e + o * .22, d0 + i * REIHE, d0 + (i + 1) * REIHE, (0 if r == 0 else y - 1.2), y + 1.0)
        if r:
            for a in gaenge(s):                        # Zugänge
                a0, a1 = a + GANG / 2, a + GANG / 2 + MUNDLOCH[2]; d1 = d0 + (MUNDLOCH[0] + 1) * REIHE; d2 = d1 + MUNDLOCH[1] * REIHE
                platte(teil(g, "umlauf"), s, a0, a1, d1, UMLAUF[2], d2 + .6, UMLAUF[2])
                for q in (a0, a1):
                    for i in range(MUNDLOCH[1]):
                        y = H[MUNDLOCH[0] + 1 + i]; quader(bet, s, q - .06, q + .06, d1 + i * REIHE, d1 + (i + 1) * REIHE, UMLAUF[2] - .2, y + (.95 if q == a1 else .95))
    # Umläufe
    um = teil(g, "umlauf"); hs = UNTEN[0] * REIHE; ho = OBEN[2] + (MUNDLOCH[0] + 1 + MUNDLOCH[1]) * REIHE
    loch = treppenloch(s)
    for y, d in ((UMLAUF[1], hs), (UMLAUF[2], ho)):
        us = sorted({-l, l} | {v for a in loch for v in a})
        for a, b in zip(us, us[1:]):
            tief = any(q[0] <= (a + b) / 2 <= q[1] for q in loch); quader(um, s, a, b, d, HINTEN - (5.2 if tief else 0), y - .30, y)
        quader(bet, s, -l, l, HINTEN - .25, HINTEN, y - .55, y + .12); platte(gl, s, -l, l, HINTEN - .1, y + .12, HINTEN - .1, y + 1.1); quader(sta, s, -l, l, HINTEN - .14, HINTEN - .06, y + 1.08, y + 1.14)
    platte(dk, s, -l, l, 4.4, STRASSE, 4.4, HU[5]); quader(bet, s, -l, l, HINTEN - .25, HINTEN, OBERKANTE - .6, OBERKANTE + 1.15)
    platte(st, s, -l, l, OBEN[2] + OBEN[0] * REIHE, OBERKANTE, HINTEN - .2, OBERKANTE)
    # Rahmen aus Beton; die hinterste Stütze reicht über den Rang hinaus und nimmt später das Dach auf
    n = round(2 * l / 7.5)
    for i in range(n + 1):
        u = max(-l + .3, min(l - .3, -l + 2 * l * i / n))
        for d, y in ((9.0, HU[11] - .3), (17.2, UMLAUF[2] - .3), (24.0, HO[13] - .4)): quader(bet, s, u - .25, u + .25, d - .3, d + .3, STRASSE - .1, y, "uo")
        quader(bet, s, u - .3, u + .3, HINTEN - .95, HINTEN - .25, STRASSE - .1, OBERKANTE + 1.9, "u"); quader(sta, s, u - .45, u + .45, HINTEN - 1.1, HINTEN - .1, OBERKANTE + 1.9, OBERKANTE + 2.0); DACHPUNKTE.append(P(s, u, HINTEN - .6))
        for H, d0, a in ((HU, 0, 5), (HO, OBEN[2], 0)):
            x0, x1 = d0 + a * REIHE, d0 + len(H) * REIHE; q = [P(s, u, x0), P(s, u, x1)]; stab(bet, (q[0][0], H[a] - .45, q[0][1]), (q[1][0], H[-1] - .15, q[1][1]), .5)
    # Buden auf Umlauf 2 und 3
    for a, b in zip(gaenge(s), gaenge(s)[1:]):
        for y in UMLAUF[1:]:
            m = (a + b) / 2 + .6
            if y == UMLAUF[2]: continue
            quader(teil(g, "kiosk"), s, m - 3.2, m + 3.2, 20.2, 22.8, y, y + 2.6); quader(teil(g, "licht"), s, m - 3.0, m + 3.0, 20.12, 20.2, y + 1.1, y + 2.1)
    treppenhaus(s)


DACHPUNKTE = []


def treppenloch(s):
    l = TRIB[s][1]; n = TREPPEN[0]; return [(-l + 2 * l * (i + .5) / n - 6.6, -l + 2 * l * (i + .5) / n + 6.6) for i in range(n)]


def treppenhaus(s):
    """Je zwei Läufe nebeneinander, von Umlauf 3 bis zur Straße, unter dem Oberrang."""
    g = "Tribüne " + s; t = teil(g, "treppe"); gl = teil(g, "gelaender")
    for a, b in treppenloch(s):
        for k in range(TREPPEN[1]):
            d = HINTEN - 5.2 + k * (TREPPEN[2] + .1) + .1
            for j, (y0, y1) in enumerate(((UMLAUF[0], UMLAUF[1]), (UMLAUF[1], UMLAUF[2]))):
                n = 20; u0, u1 = (a, b) if (j + k) % 2 == 0 else (b, a); lauf = (b - a) - 1.4; r = 1 if u1 > u0 else -1
                for i in range(n):
                    y = y0 + (y1 - y0) * (i + 1) / n; p = u0 + r * lauf * i / n; quader(t, s, p, p + r * lauf / n, d, d + TREPPEN[2], y - (y1 - y0) / n - .12, y)
                quader(t, s, u0 + r * lauf, u1, d, d + TREPPEN[2], y1 - .3, y1)
                for e in (d, d + TREPPEN[2]):
                    q = [P(s, u0, e), P(s, u0 + r * lauf, e)]; viereck(gl, (q[0][0], y0, q[0][1]), (q[1][0], y1, q[1][1]), (q[1][0], y1 + 1, q[1][1]), (q[0][0], y0 + 1, q[0][1]))


# ---------------------------------------------------------------- Spielfeld
def spielfeld():
    a, b = teil("Feld", "rasen_a"), teil("Feld", "rasen_b"); n = 20
    for i in range(n):
        x = -LX + FELD[0] * i / n; viereck(a if i % 2 else b, (x, .01, -LZ), (x + FELD[0] / n, .01, -LZ), (x + FELD[0] / n, .01, LZ), (x, .01, LZ))
    boden(teil("Feld", "rand"), -LX - 5, LX + 5, -LZ - 4, LZ + 4, 0.0, [(-LX, LX, -LZ, LZ)]); boden(teil("Feld", "pflaster"), -VX, VX, -VZ, VZ, -.02, [(-LX - 5, LX + 5, -LZ - 4, LZ + 4)])
    t = teil("Feld", "linie"); w = .06; y0, y1 = .012, .03
    def linie(x0, x1, z0, z1): viereck(t, (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1))
    def rahmen(x0, x1, z0, z1):
        linie(x0 - w, x1 + w, z0 - w, z0 + w); linie(x0 - w, x1 + w, z1 - w, z1 + w); linie(x0 - w, x0 + w, z0, z1); linie(x1 - w, x1 + w, z0, z1)
    def bogen(cx, cz, r, a0, a1, m):
        for i in range(m):
            p = [math.radians(a0 + (a1 - a0) * k / m) for k in (i, i + 1)]; viereck(t, *[(cx + R * math.cos(q), y1, cz + R * math.sin(q)) for q, R in ((p[0], r - w), (p[1], r - w), (p[1], r + w), (p[0], r + w))])
    rahmen(-LX, LX, -LZ, LZ); linie(-w, w, -LZ, LZ); bogen(0, 0, 9.15, 0, 360, 48); bogen(0, 0, .12, 0, 360, 8)
    for s in (-1, 1):
        rahmen(*sorted((s * LX, s * (LX - 16.5))), -20.16, 20.16); rahmen(*sorted((s * LX, s * (LX - 5.5))), -9.16, 9.16); bogen(s * (LX - 11), 0, .12, 0, 360, 8)
        g = math.degrees(math.acos(5.5 / 9.15)); m = 180 if s > 0 else 0; bogen(s * (LX - 11), 0, 9.15, m - g, m + g, 16)
        for z in (-LZ, LZ):
            k = {(1, 1): 180, (1, -1): 90, (-1, 1): 270, (-1, -1): 0}[(s, 1 if z > 0 else -1)]; bogen(s * LX, z, 1, k, k + 90, 6); stab(teil("Feld", "weiss"), (s * LX, 0, z), (s * LX, 1.5, z), .05)
        p = teil("Feld", "weiss"); x = s * LX; h, b_ = 2.44, 3.66
        for z in (-b_, b_): stab(p, (x, 0, z), (x, h, z), .12)
        stab(p, (x, h, -b_ - .06), (x, h, b_ + .06), .12); nz = teil("Feld", "netz"); e = x + s * 2.0
        viereck(nz, (e, 0, -b_), (e, 0, b_), (x + s * .9, h, b_), (x + s * .9, h, -b_)); viereck(nz, (x, h, -b_), (x, h, b_), (x + s * .9, h, b_), (x + s * .9, h, -b_))
        for z in (-b_, b_): viereck(nz, (x, 0, z), (e, 0, z), (x + s * .9, h, z), (x, h, z))
    # Banden, Bänke vor der Straßentribüne
    t = teil("Feld", "bande"); kasten(t, -LX, LX, 0, .95, -LZ - 4.3, -LZ - 4.15)
    for x0, x1 in ((-LX, -20), (-4.5, 4.5), (20, LX)): kasten(t, x0, x1, 0, .95, LZ + 4.15, LZ + 4.3)
    for s in (-1, 1): kasten(t, s * (LX + 5.15), s * (LX + 5.3), 0, .95, -LZ, LZ)
    for s in (-1, 1):
        for i in range(12): kasten(teil("Feld", "bank"), s * (6.5 + i * .95), s * (7.25 + i * .95), .25, .95, LZ + 5.6, LZ + 6.2)
        kasten(teil("Feld", "gelaender"), s * 6, s * 18.2, 2.1, 2.2, LZ + 5.0, LZ + 6.9); kasten(teil("Feld", "gelaender"), s * 6, s * 18.2, 0, 2.2, LZ + 6.8, LZ + 6.9)


# ---------------------------------------------------------------- Türme
def turm_dach(x, z):
    a, b = TURM[3][1], TURM[7][1]; return TURM_DACH[0] + (TURM_DACH[1] - TURM_DACH[0]) * (z - a) / (b - a)


TURM_BODEN = [TURM_GESCHOSS[0] + i * TURM_GESCHOSS[1] for i in range(TURM_GESCHOSS[2])]


def einzug(p, q, m, a):
    """Punkt p q leicht zur Mitte m verschoben."""
    f = lambda e: tuple(e[k] + (m[k] - e[k]) * a for k in (0, 1)); return f(p), f(q)


def turm(sx):
    g = "Turm " + ("rechts" if sx > 0 else "links"); zuf = random.Random(5); T = [(sx * x, z) for x, z in TURM]; n = len(T); mi = (sum(p[0] for p in T) / n, sum(p[1] for p in T) / n)
    bet, ws, gl, sw = teil(g, "beton"), teil(g, "weiss"), teil(g, "glas"), teil(g, "schwarz"); y0 = TURM_BODEN[0]
    def flaeche(t, p, q, a, b, c, d, aus=0.0):
        """Streifen der Wand p-q; Anteile a..b der Länge, Höhe c..d (d Zahl oder None = Dachkante)."""
        L = math.dist(p, q); nx, nz = (q[1] - p[1]) / L, -(q[0] - p[0]) / L
        if nx * (p[0] - mi[0]) + nz * (p[1] - mi[1]) < 0: nx, nz = -nx, -nz
        e = [(p[0] + (q[0] - p[0]) * k + nx * aus, p[1] + (q[1] - p[1]) * k + nz * aus) for k in (a, b)]; o = lambda f: d if d is not None else turm_dach(*f)
        viereck(t, (e[0][0], c, e[0][1]), (e[1][0], c, e[1][1]), (e[1][0], o(e[1]), e[1][1]), (e[0][0], o(e[0]), e[0][1]))
    for i in range(n):
        p, q = T[i], T[(i + 1) % n]; L = math.dist(p, q)
        if i in TURM_GLAS:
            flaeche(gl, p, q, 0, 1, y0, None); m = max(2, round(L / 1.9))
            for k in range(m + 1): x, z = p[0] + (q[0] - p[0]) * k / m, p[1] + (q[1] - p[1]) * k / m; stab(ws, (x, y0 - .4, z), (x, turm_dach(x, z), z), .2 if k in (0, m) else .1)
            for y in TURM_BODEN: flaeche(ws, p, q, 0, 1, y - .42, y + .06, .06); flaeche(ws, p, q, 0, 1, y + .95, y + 1.02, .05); flaeche(ws, p, q, 0, 1, y + 2.85, y + 2.93, .05)
        else:
            flaeche(bet, p, q, 0, 1, y0 - .4 if i == 7 else STRASSE, None)
        if i in TURM_BUNT:          # Platten in Rot und Orange, kleine quadratische Fenster, daneben Fensterbänder
            m = round(L / 1.5); hz = 1.85
            for k in range(m):
                y, reihe = y0 - .4, 0
                while y < 31:
                    a, b = k / m, (k + 1) / m; xm = p[0] + (q[0] - p[0]) * (a + b) / 2, p[1] + (q[1] - p[1]) * (a + b) / 2; o = turm_dach(*xm); o1 = min(y + hz, o)
                    if o1 - y > .3:
                        band = i == 4 and k >= m * .5 and reihe % 2 == 1 and y < 26
                        if band: flaeche(teil(g, "fenster_an" if zuf.random() < .4 else "fenster_aus"), p, q, a + .004, b - .004, y + .03, o1, .09)
                        else:
                            flaeche(teil(g, zuf.choice(("platte_a", "platte_a", "platte_b", "platte_c", "platte_d"))), p, q, a + .003, b - .003, y + .03, o1 - .03, .06)
                            if zuf.random() < .2 and o1 - y > 1.7: flaeche(teil(g, "weiss"), p, q, a + .27 / m, b - .27 / m, y + .42, y + 1.36, .09); flaeche(teil(g, "fenster_an" if zuf.random() < .5 else "fenster_aus"), p, q, a + .32 / m, b - .32 / m, y + .5, y + 1.28, .11)
                    y += hz; reihe += 1
    # Dach mit Rand in Rot wie im Vorbild
    vieleck(teil(g, "zink"), T, turm_dach)
    for i in range(n):
        p, q = T[i], T[(i + 1) % n]; a, b = turm_dach(*p), turm_dach(*q); stab(teil(g, "platte_a"), (p[0], a, p[1]), (q[0], b, q[1]), .55)
    # Böden, Kern, Licht, Möbel, Menschen an beiden Fensterseiten
    innen = [einzug(p, p, mi, .012)[0] for p in T]; kern = [(sx * x, z) for x, z in ((68, -52), (80, -52), (80, -61), (68, -61))]
    for y in TURM_BODEN:
        vieleck(teil(g, "boden"), innen, y); vieleck(teil(g, "weiss"), innen, y - .38)
        for i in range(n):
            if i not in TURM_GLAS: continue
            p, q = einzug(T[i], T[(i + 1) % n], mi, .14); stab(teil(g, "licht"), (p[0], y + 3.25, p[1]), (q[0], y + 3.25, q[1]), .16)
            L = math.dist(p, q)
            for k in range(int(L / 4)):
                a = (k + .5) / int(L / 4); x, z = p[0] + (q[0] - p[0]) * a, p[1] + (q[1] - p[1]) * a; kasten(teil(g, "moebel"), x - .6, x + .6, y, y + .75, z - .6, z + .6)
            p, q = einzug(T[i], T[(i + 1) % n], mi, .06)
            for k in range(int(L / 2.2)):
                if zuf.random() < .5: a = zuf.random(); MENSCHEN.append((p[0] + (q[0] - p[0]) * a, y, p[1] + (q[1] - p[1]) * a, math.atan2(p[0] - mi[0], p[1] - mi[1])))
    kasten(bet, kern[0][0], kern[1][0], STRASSE, TURM_DACH[1] - .5, kern[0][1], kern[2][1])
    # Erdgeschoss: zum Feld eine dunkle Wand mit Videowand, zum Wasser offen auf Stützen, der Uferweg läuft darunter durch
    for i in (0, 1, 2): flaeche(sw, T[i], T[i + 1], 0, 1, STRASSE, y0 - .4)
    flaeche(teil(g, "bild"), T[1], T[2], .08, .92, 1.9, 5.3, .25); u = -(VZ + HINTEN)
    vieleck(sw, [(sx * x, z) for x, z in TURM[:5]] + [(sx * 90, u), (sx * 54, u)], y0 - .43)
    kasten(teil(g, "glas"), sx * 56, sx * 88, STRASSE, y0 - .4, u, u + .2); vieleck(teil(g, "weiss"), innen, y0 - .41)
    for x, z in ((62.6, -79.2), (70.6, -76.4), (79.4, -73.4), (55, -75.4), (84.6, -65.4)): stab(bet, (sx * x, STRASSE, z), (sx * x, y0 - .4, z), .8)


# ---------------------------------------------------------------- Häuser im Beaux-Arts-Stil
def mteil(name, farbe):
    return MODULE.setdefault(name, {}).setdefault(farbe, ([], []))


def bogenfeld(t, w, y, r, z0, z1, n=8, breite=.28, f=1.0):
    """Steinbogen aus n Stücken; f staucht die Höhe."""
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n; q = [(R * math.cos(k), y + R * math.sin(k) * f) for k, R in ((a, r), (b, r), (b, r + breite), (a, r + breite))]
        viereck(t, *[(x, h, z1) for x, h in q]); viereck(t, (q[0][0], q[0][1], z0), (q[1][0], q[1][1], z0), (q[1][0], q[1][1], z1), (q[0][0], q[0][1], z1)); viereck(t, (q[3][0], q[3][1], z0), (q[2][0], q[2][1], z0), (q[2][0], q[2][1], z1), (q[3][0], q[3][1], z1))


def bauteile():
    """Wiederholte Teile, eine Fensterachse von 3 m breit, Wand bei z = 0."""
    A = 1.5; s = lambda n: mteil(n, "stein"); K = lambda n, *a: kasten(s(n), *a, "h")
    e = STOCKWERKE[0]
    for n, inh in (("EG Laden", "laden"), ("EG Tor", None)):       # gebänderter Quaderstein mit Rundbogen
        r = 1.05 if inh else 1.3; k = 3.0 if inh else 3.1
        for i in range(8):
            y = .35 + i * .56
            for q in (-1, 1): kasten(s(n), q * A, q * (r + (.28 if y + .5 > k else 0)), y, y + .50, 0, .16, "h")
        for q in (-1, 1): kasten(s(n), q * A, q * r, 0, .33, 0, .22, "h")
        bogenfeld(s(n), 0, k, r, 0, .2); kasten(s(n), -.2, .2, k + r - .05, k + r + .55, 0, .34, "h")
        if inh:
            t = mteil(n, inh); viereck(t, (-r, .6, .03), (r, .6, .03), (r, k, .03), (-r, k, .03))
            for i in range(6): a, b = math.pi * i / 6, math.pi * (i + 1) / 6; viereck(t, (0, k, .03), (r * math.cos(a), k + r * math.sin(a), .03), (r * math.cos(b), k + r * math.sin(b), .03), (0, k, .03))
            t = mteil(n, "eisen"); kasten(t, -r, r, k - .06, k + .06, .03, .1, "h"); kasten(t, -r, r, 0, .6, 0, .08, "h")
            for x in (-.35, .35): kasten(t, x - .03, x + .03, .6, k, .03, .09, "h")
        else:                                  # durchbrochener Bogen: Zwickel schließen, damit der Durchgang rund ist
            for i in range(8):
                a, b = math.pi * i / 8, math.pi * (i + 1) / 8; viereck(s(n), (r * math.cos(a), k + r * math.sin(a), .02), (r * math.cos(b), k + r * math.sin(b), .02), (r * math.cos(b), e, .02), (r * math.cos(a), e, .02))
    K("Gurt", -A, A, -.18, .12, 0, .32); K("Gurt", -A, A, -.34, -.18, 0, .2)
    # Fenster: 1. OG mit Giebel und Balkon, 2. OG mit Segmentbogen, 3. OG gerade, 4. OG klein
    def rahmen(n, w, y0, y1, b=.16):
        for q in (-1, 1): kasten(s(n), q * w, q * (w + b), y0, y1, 0, .14, "hu")
    rahmen("Fenster 1", .72, .15, 3.05); K("Fenster 1", -1.0, 1.0, 3.05, 3.22, 0, .30); t = s("Fenster 1")
    viereck(t, (-1.05, 3.22, .3), (1.05, 3.22, .3), (0, 3.72, .3), (0, 3.72, .3))
    for q in (-1, 1): viereck(t, (q * 1.05, 3.22, 0), (q * 1.05, 3.22, .34), (0, 3.76, .34), (0, 3.76, 0))
    K("Balkon", -A, A, -.02, .14, 0, .85)
    for x in (-1.0, 1.0): K("Balkon", x - .13, x + .13, -.42, -.02, 0, .6)
    t = mteil("Balkon", "eisen"); kasten(t, -A, A, 1.02, 1.09, .76, .82); kasten(t, -A, A, .22, .27, .77, .81)
    for i in range(12): x = -A + .125 + i * .25; kasten(t, x - .018, x + .018, .14, 1.02, .775, .81, "uoh")
    rahmen("Fenster 2", .66, .35, 2.75); bogenfeld(s("Fenster 2"), 0, 2.75, .70, 0, .2, 6, .17, .45); K("Fenster 2", -.17, .17, 2.98, 3.38, 0, .3); K("Fenster 2", -.92, .92, .18, .35, 0, .26)
    rahmen("Fenster 3", .62, .45, 2.6); K("Fenster 3", -.9, .9, 2.6, 2.8, 0, .24); K("Fenster 3", -.86, .86, .3, .45, 0, .2)
    rahmen("Fenster 4", .55, .5, 2.15); K("Fenster 4", -.72, .72, 2.15, 2.28, 0, .15); K("Fenster 4", -.72, .72, .38, .5, 0, .16)
    for i, (w, y0, y1) in enumerate(((.72, .15, 3.05), (.66, .35, 2.85), (.62, .45, 2.6), (.55, .5, 2.15)), 1):
        for z, mat in (("an", "fenster_an"), ("aus", "fenster_aus")):
            n = f"Scheibe {i} {z}"; viereck(mteil(n, mat), (-w, y0, .02), (w, y0, .02), (w, y1, .02), (-w, y1, .02)); t = mteil(n, "weiss"); kasten(t, -.04, .04, y0, y1, .02, .06, "huo"); y = y0 + (y1 - y0) * .72; kasten(t, -w, w, y - .035, y + .035, .02, .06, "hlr")
    # Pilaster über zwei Geschosse, Kranzgesims mit Konsolen, Balustrade
    h = STOCKWERKE[1] + STOCKWERKE[2]; K("Pilaster", -.24, .24, .5, h - .55, 0, .16); K("Pilaster", -.32, .32, .1, .5, 0, .22); K("Pilaster", -.34, .34, h - .55, h - .32, 0, .26); K("Pilaster", -.28, .28, h - .32, h - .1, 0, .2)
    K("Gesims", -A, A, -.65, -.42, 0, .25); K("Gesims", -A, A, -.12, .10, 0, .95); K("Gesims", -A, A, .10, .24, 0, 1.08)
    for i in range(5): x = -A + .3 + i * .6; K("Gesims", x - .12, x + .12, -.42, -.12, 0, .78)
    K("Balustrade", -A, A, .24, .38, .55, .85); K("Balustrade", -A, A, .98, 1.1, .55, .85); K("Balustrade", A - .16, A + .16, .24, 1.2, .5, .9)
    for i in range(7): x = -A + .35 + i * .38; kasten(s("Balustrade"), x - .07, x + .07, .38, .98, .63, .77, "uo")
    # Gaube mit rundem Kopf
    for z, mat in (("an", "fenster_an"), ("aus", "fenster_aus")):
        n = "Gaube " + z; t = s(n)
        for q in (-1, 1): kasten(t, q * .55, q * .82, .9, 2.55, -1.6, .12, "uh")
        K(n, -.95, .95, .72, .9, -.5, .2); bogenfeld(t, 0, 2.55, .55, -1.6, .12, 6, .27, .8); viereck(mteil(n, mat), (-.55, .9, 0), (.55, .9, 0), (.55, 2.55, 0), (-.55, 2.55, 0))
        for i in range(6): a, b = math.pi * i / 6, math.pi * (i + 1) / 6; viereck(mteil(n, mat), (0, 2.55, 0), (.55 * math.cos(a), 2.55 + .44 * math.sin(a), 0), (.55 * math.cos(b), 2.55 + .44 * math.sin(b), 0), (0, 2.55, 0))
        kasten(mteil(n, "weiss"), -.035, .035, .9, 2.95, 0, .05, "huo")
    # Straße: Baum, Laterne, Auto
    for i, (dy, r) in enumerate(((2.8, 1.5), (3.9, 2.0), (5.3, 1.45))):
        for w, f in ((0, "laub"), (.78, "laub_b")):
            c, q = math.cos(w), math.sin(w); t = mteil("Baum", f); p, d = t; k = len(p); rr = r * (.92 if w else 1)
            p += [(x * c - z * q, y, x * q + z * c) for y, s_ in ((dy, .7), (dy + .75, 1), (dy + 1.6, .62)) for x, z in ((-rr * s_, -rr * s_), (rr * s_, -rr * s_), (rr * s_, rr * s_), (-rr * s_, rr * s_))]
            for ring in (0, 4):
                for j in range(4): a, b = k + ring + j, k + ring + (j + 1) % 4; d += [(a, b, b + 4), (a, b + 4, a + 4)]
            d += [(k + 8, k + 9, k + 10), (k + 8, k + 10, k + 11), (k, k + 1, k + 2), (k, k + 2, k + 3)]
    kasten(mteil("Baum", "stamm"), -.16, .16, 0, 3.4, -.16, .16, "uo")
    t = mteil("Laterne", "eisen"); kasten(t, -.16, .16, 0, .7, -.16, .16, "u"); kasten(t, -.05, .05, .7, 4.2, -.05, .05, "uo"); kasten(t, -.7, .7, 3.75, 3.83, -.04, .04)
    for x in (-.65, .65): kasten(mteil("Laterne", "licht"), x - .16, x + .16, 3.85, 4.25, -.16, .16); kasten(t, x - .2, x + .2, 4.25, 4.33, -.2, .2)
    for f in "abc": t = mteil("Auto " + f, "auto_" + f); kasten(t, -2.1, 2.1, .3, .85, -.88, .88); kasten(mteil("Auto " + f, "fenster_aus"), -1.1, 1.2, .85, 1.42, -.76, .76); kasten(t, -.95, 1.05, 1.42, 1.47, -.72, .72); [kasten(mteil("Auto " + f, "schwarz"), x - .32, x + .32, 0, .62, -.9, .9) for x in (-1.35, 1.35)]


def setze(modul, x, y, z, w=0.0, sx=1.0):
    KNOTEN.append((modul, x, y, z, w, sx))


HAEUSER = []


def haus(mx, mz, w, breite, zuf, gruppe="Häuser", tiefe=HAUS_TIEFE, tor=False, voll=True, hinten=False):
    """Haus mit Fassade durch (mx, mz); w: 0 = zur Straße (+z), 180 = −z, 90 = +x, -90 = −x."""
    c, s = round(math.cos(math.radians(w))), round(math.sin(math.radians(w))); W = lambda x, z: (mx + x * c + z * s, mz - x * s + z * c); S = STRASSE; ry = math.radians(w)
    n = round(breite / 3.0); a = breite / n; h = sum(STOCKWERKE); wand = teil(gruppe, zuf.choice(("stein_a", "stein_b", "stein_c", "stein_d"))); mitte = n // 2
    def K(t, x0, x1, y0, y1, z0, z1, ohne=""): (p, q), (r, u) = W(x0, z0), W(x1, z1); kasten(t, p, r, S + y0, S + y1, q, u, ohne)
    def M(m, x, y, z=0.0, f=a / 3.0): p, q = W(x, z); setze(m, p, S + y, q, ry, f)
    b = breite / 2; e = STOCKWERKE[0]
    if tor:                       # Durchgang ins Stadion durch das ganze Haus
        k = -b + (mitte + .5) * a; r = 1.3 * a / 3
        K(wand, -b, k - r, 0, e, -tiefe, 0, "ou"); K(wand, k + r, b, 0, e, -tiefe, 0, "ou"); K(wand, -b, b, e, h, -tiefe, 0); K(teil(gruppe, "licht"), k - .3, k + .3, e - .08, e - .03, -tiefe + 1, -1); K(teil(gruppe, "tor"), k - r - .02, k - r + .08, 0, 3.0, -1.6, -.2); K(teil(gruppe, "tor"), k + r - .08, k + r + .02, 0, 3.0, -1.6, -.2)
    else: K(wand, -b, b, 0, h, -tiefe, 0, "u")
    # Mansarddach
    dach = teil(gruppe, zuf.choice(("schiefer", "schiefer", "schiefer_b", "zink", "kupfer"))); y0, y1 = S + h + .2, S + h + MANSARDE - 1.0; y2 = S + h + MANSARDE; I = 1.9
    q = [W(-b, .3), W(b, .3), W(b, -I), W(-b, -I), W(-b, -tiefe + I), W(b, -tiefe + I), W(b, -tiefe - .2), W(-b, -tiefe - .2), W(-b, -tiefe / 2), W(b, -tiefe / 2)]; V = lambda i, y: (q[i][0], y, q[i][1])
    viereck(dach, V(0, y0), V(1, y0), V(2, y1), V(3, y1)); viereck(dach, V(7, y0), V(6, y0), V(5, y1), V(4, y1)); viereck(dach, V(3, y1), V(2, y1), V(9, y2), V(8, y2)); viereck(dach, V(4, y1), V(5, y1), V(9, y2), V(8, y2))
    for i, j, k, l, m in ((0, 3, 8, 4, 7), (1, 2, 9, 5, 6)):
        p, f = wand; o = len(p); p += [V(i, y0), V(j, y1), V(k, y2), V(l, y1), V(m, y0)]; f += [(o, o + 1, o + 2), (o, o + 2, o + 4), (o + 2, o + 3, o + 4)]
    for x in (-b + .1, b - 1.0): K(teil(gruppe, "kamin"), x, x + .9, h + 2.5, h + MANSARDE + 1.3, -tiefe / 2 - .9, -tiefe / 2 + .9)
    HAEUSER.append(S + h + MANSARDE)
    if not voll:                  # ferne Häuser: nur Fenster und Gesims
        for i in range(n):
            x = -b + (i + .5) * a; y = e; M("EG Laden", x, 0)
            for g in range(1, 5): M(f"Scheibe {g} {'an' if zuf.random() < .35 else 'aus'}", x, y); y += STOCKWERKE[g]
            M("Gesims", x, h); M("Gaube " + ("an" if zuf.random() < .35 else "aus"), x, h + .2, -.35)
        return
    risalit = n >= 5
    for i in range(n):
        x = -b + (i + .5) * a; y = e; M("EG Tor" if tor and i == mitte else "EG Laden", x, 0); M("Gurt", x, e)
        for g in range(1, 5):
            M(f"Fenster {g}", x, y); M(f"Scheibe {g} {'an' if zuf.random() < .4 else 'aus'}", x, y)
            if g == 1 or (g == 3 and risalit and abs(i - (n - 1) / 2) < 1.1): M("Balkon", x, y)
            y += STOCKWERKE[g]
        M("Gurt", x, e + STOCKWERKE[1] + STOCKWERKE[2]); M("Gesims", x, h); M("Balustrade", x, h); M("Gaube " + ("an" if zuf.random() < .35 else "aus"), x, h + .2, -.35)
    for i in range(n + 1):
        if zuf.random() < 2 or i in (0, n): M("Pilaster", max(-b + .3, min(b - .3, -b + i * a)), e, 0, 1)
    if hinten:                    # Rückseite zum Stadion: schlicht
        for i in range(n):
            y = e
            for g in range(1, 5): p, q = W(-b + (i + .5) * a, -tiefe); setze(f"Scheibe {g} {'an' if zuf.random() < .3 else 'aus'}", p, S + y, q, ry + math.pi, a / 3); y += STOCKWERKE[g]


def zeile(von, bis, zuf):
    """Teilt eine Strecke in Häuser von 15 bis 21 m."""
    o = []
    while bis - von > 1:
        r = bis - von; b = r if r <= 21 else zuf.choice([q for q in (15, 18, 18, 21) if r - q >= 15 or r - q == 0] or [r / 2]); o.append((von, von + b)); von += b
    return o


def stadt():
    zuf = random.Random(19); S = STRASSE; X = VX + HINTEN + .2
    # Häuserzeile des Stadions, zehn Häuser mit je einem Tor
    n = TORE[0]; b = 2 * X / n
    for i in range(n): haus(-X + (i + .5) * b, FRONT, 0, b, zuf, "Häuser des Stadions", tor=True, hinten=True)
    for sx in (-1, 1):
        for a, c in zeile(X, X + 90, zuf):         # Nachbarn schließen ohne Lücke an; das erste Haus hat ein Tor zur Gasse
            haus(sx * (a + c) / 2, FRONT, 0, c - a, zuf, tor=a == X)
        for a, c in zeile(-60, 66, zuf): haus(sx * (X + GASSE), (a + c) / 2, -90 * sx, c - a, zuf, "Häuser seitlich", voll=False)
        for a, c in zeile(X + GASSE + HAUS_TIEFE + 4, X + 90, zuf): haus(sx * (a + c) / 2, KAI + UFER_AUS, 180, c - a, zuf, "Häuser seitlich", voll=False)
    for a, c in zeile(-X - 90, X + 90, zuf): haus((a + c) / 2, FRONT + STRASSE_BREITE, 180, c - a, zuf, "Gegenüber", voll=abs(a + c) < 150)
    # Boden
    W = X + 190; h0, h1 = VX + 2.4, VZ + 2.4; rampe = (VX, VX + 16, 35.6, 39.8); boden(teil("Stadt", "pflaster"), -X - GASSE, X + GASSE, KAI, FRONT, S, [(-h0, h0, -h1, h1), rampe])
    for a, c, d, e in ((LX, h0, VZ, h1), (VX, h0, LZ, VZ)):
        for sx in (-1, 1):
            for sz in (-1, 1):
                q = (*sorted((sx * a, sx * c)), *sorted((sz * d, sz * e))); boden(teil("Stadt", "pflaster"), *q, S, [rampe])
    t = teil("Stadt", "beton")
    for sx in (-1, 1):
        for sz in (-1, 1):
            kasten(t, sx * LX, sx * VX, 0, S + 1.0, sz * VZ, sz * (VZ + .2))
            if (sx, sz) == (1, 1): kasten(t, VX, VX + .2, 0, S + 1, LZ, rampe[2]); kasten(t, VX, VX + .2, 0, S + 1, rampe[3], VZ)
            else: kasten(t, sx * VX, sx * (VX + .2), 0, S + 1.0, sz * LZ, sz * VZ)
    x0, x1, z0, z1 = rampe; viereck(teil("Stadt", "asphalt"), (x0, 0, z0), (x1, S, z0), (x1, S, z1), (x0, 0, z1))
    for z in (z0, z1): kasten(t, x0, x1, 0, S + .9, z - .1, z + .1)
    g = teil("Stadt", "gehweg"); boden(g, -W, W, KAI, FRONT, S - .01, [(-X - GASSE, X + GASSE, KAI, FRONT)]); st = teil("Stadt", "asphalt"); f0, f1 = FRONT + 5, FRONT + STRASSE_BREITE - 5
    boden(g, -W, W, FRONT, f0, S + .12, []); boden(st, -W, W, f0, f1, S, []); boden(g, -W, W, f1, FRONT + STRASSE_BREITE + 40, S + .12, [])
    for z in (f0, f1): kasten(teil("Stadt", "beton"), -W, W, S - .1, S + .13, z - .12, z + .12)
    for x in range(int(-W), int(W), 7): viereck(teil("Stadt", "markierung"), (x, S + .02, (f0 + f1) / 2 - .07), (x + 3, S + .02, (f0 + f1) / 2 - .07), (x + 3, S + .02, (f0 + f1) / 2 + .07), (x, S + .02, (f0 + f1) / 2 + .07))
    for i in range(-14, 15):
        x = i * 13.0
        for z in (f0 - 1.2, f1 + 1.2):
            if i % 3: setze("Baum", x, S + .1, z, zuf.uniform(0, 1.5), 1)
            else: setze("Laterne", x, S + .1, z)
        if zuf.random() < .7: setze("Auto " + zuf.choice("abc"), x + 5, S, zuf.choice((f0 + 1.2, f1 - 1.2)))
    # Eckhöfe zur Straße: Bäume zwischen den geraden Tribünen
    for sx in (-1, 1):
        for x, z in ((58, 48), (66, 56), (76, 48), (84, 58), (60, 64), (74, 65)): setze("Baum", sx * x, S, z, zuf.uniform(0, 1.5))
        for x, z in ((60, 53), (83, 66)): setze("Laterne", sx * x, S, z)
        kasten(teil("Stadt", "kiosk"), sx * 80, sx * 86, S, S + 3, 42, 45); kasten(teil("Stadt", "licht"), sx * 80.3, sx * 85.7, S + 1.1, S + 2.3, 45, 45.06)
    # Bogengang im Stil der Häuser an Uferweg und Gassen
    for s, l in (("Wasser", LX), ("Ost", LZ), ("West", LZ)):
        n = round(2 * l / 3); a = 2 * l / n; w = {"Wasser": math.pi, "Ost": math.pi / 2, "West": -math.pi / 2}[s]
        for i in range(n):
            x, z = P(s, -l + (i + .5) * a, HINTEN); setze("EG Tor", x, S, z, w, a / 3); setze("Gurt", x, S + STOCKWERKE[0], z, w, a / 3)
        quader(teil("Tribüne " + s, "stein_b"), s, -l, l, HINTEN - .4, HINTEN, S + STOCKWERKE[0], S + STOCKWERKE[0] + .15)
    # Ufer
    t = teil("Stadt", "stein_c"); kasten(t, -W, W, WASSER - 2, S + .02, KAI - .5, KAI); kasten(t, -W, W, S, S + .2, KAI - .55, KAI + .1); e = teil("Stadt", "eisen")
    for y in (.65, 1.1): kasten(e, -W, W, S + y - .025, S + y + .025, KAI - .2, KAI - .15)
    for i in range(int(2 * W / 3)): x = -W + i * 3; kasten(e, x - .04, x + .04, S + .2, S + 1.1, KAI - .22, KAI - .14, "uo")
    for i in range(-4, 5): setze("Laterne", i * 12.0, S, KAI + 1.3)
    for sx in (-1, 1):
        for i in range(9): setze("Baum", sx * (X + 10 + i * 11), S, KAI + 4, i)
    # Steg, Boote, gegenüberliegendes Ufer
    t = teil("Stadt", "moebel"); kasten(t, -16, 16, WASSER + .3, WASSER + .5, KAI - 8, KAI - 5)
    for i in range(14): kasten(t, -16 - i * .3, -15.7 - i * .3, S - i * .15 - .1, S - i * .15, KAI - 6.6, KAI - 5)
    kasten(t, -20.2, -17, S - .15, S, KAI - 6.6, KAI)
    for x, z, l in ((-6, -12, 16), (40, -42, 26), (-70, -60, 22), (108, -20, 12)):
        z += KAI; p = [(x - l / 2, z - 2), (x + l / 2 - 3, z - 2), (x + l / 2, z), (x + l / 2 - 3, z + 2), (x - l / 2, z + 2)]; t = teil("Boote", "boot_b" if l > 20 else "boot")
        for i in range(5): a, b_ = p[i], p[(i + 1) % 5]; viereck(t, (a[0], WASSER - .3, a[1]), (b_[0], WASSER - .3, b_[1]), (b_[0], WASSER + 1.3, b_[1]), (a[0], WASSER + 1.3, a[1]))
        vieleck(teil("Boote", "boden"), p, WASSER + 1.2); kasten(teil("Boote", "boot"), x - l * .35, x + l * .18, WASSER + 1.2, WASSER + 3.6, z - 1.4, z + 1.4); kasten(teil("Boote", "fenster_an"), x - l * .33, x + l * .16, WASSER + 2.1, WASSER + 3.0, z - 1.43, z + 1.43)
    u = KAI - FLUSS; kasten(teil("Fern", "ufer"), -560, 560, WASSER - 1, S, u - 60, u)
    for x in range(-540, 540, 17):
        h = zuf.uniform(9, 24); kasten(teil("Fern", zuf.choice(("fern", "fern_b"))), x, x + zuf.uniform(11, 17), S, S + h, u - 40, u - 22, "uh")
        if zuf.random() < .8: kasten(teil("Fern", "laub"), x, x + zuf.uniform(6, 15), S, S + zuf.uniform(4, 7), u - 12, u - 6, "uh")
    # Menschen auf Straße, Uferweg und in den Höfen
    for _ in range(170):
        r = zuf.random(); x = zuf.uniform(-88, 88); z = zuf.uniform(FRONT + .8, f0 - 2) if r < .5 else zuf.uniform(KAI + 1, KAI + 6)
        if r > .85: x, z = zuf.choice((-1, 1)) * zuf.uniform(65, 88), zuf.uniform(46, 68)
        MENSCHEN.append((x, S + (.12 if r < .5 else 0), z, zuf.uniform(-3, 3)))
    for s in TRIB:
        for y in UMLAUF[1:]:
            for _ in range(8): x, z = P(s, zuf.uniform(-.9, .9) * TRIB[s][1], HINTEN - .6 if zuf.random() < .6 else 23.6); MENSCHEN.append((x, y, z, BLICK[s] + math.pi))


# ---------------------------------------------------------------- Ausgabe
def glb():
    bin_, views, accs, meshes, nodes, mats, nr = bytearray(), [], [], [], [], [], {}
    def prim(farbe, p, d):
        if farbe not in nr:
            nr[farbe] = len(mats); f = FARBEN[farbe]; mats.append(dict(name=farbe, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[round(c ** 2.2, 4) for c in f[:3]] + [f[3] if len(f) > 3 else 1], metallicFactor=0, roughnessFactor=.9), **(dict(alphaMode="BLEND") if len(f) > 3 else {})))
        gross = len(p) > 65535; o = len(bin_); bin_.extend(b"".join(struct.pack("<3f", *q) for q in p)); views.append(dict(buffer=0, byteOffset=o, byteLength=len(bin_) - o, target=34962)); r = [struct.unpack("<3f", struct.pack("<3f", *q)) for q in p]
        accs.append(dict(bufferView=len(views) - 1, componentType=5126, count=len(p), type="VEC3", min=[min(q[k] for q in r) for k in range(3)], max=[max(q[k] for q in r) for k in range(3)]))
        o = len(bin_); bin_.extend(b"".join(struct.pack("<3I" if gross else "<3H", *t) for t in d)); bin_.extend(b"\0" * (-len(bin_) % 4)); views.append(dict(buffer=0, byteOffset=o, byteLength=3 * len(d) * (4 if gross else 2), target=34963)); accs.append(dict(bufferView=len(views) - 1, componentType=5125 if gross else 5123, count=3 * len(d), type="SCALAR"))
        return dict(attributes=dict(POSITION=len(accs) - 2), indices=len(accs) - 1, material=nr[farbe])
    for (g, farbe), (p, d) in TEILE.items():
        if d: meshes.append(dict(name=g, primitives=[prim(farbe, p, d)])); nodes.append(dict(name=f"{g}|{farbe}", mesh=len(meshes) - 1))
    nummer = {}
    for n, teile in MODULE.items():
        nummer[n] = len(meshes); meshes.append(dict(name=n, primitives=[prim(f, p, d) for f, (p, d) in teile.items() if d]))
    for m, x, y, z, w, s in KNOTEN:
        q = dict(mesh=nummer[m], translation=[round(x, 3), round(y, 3), round(z, 3)])
        if w: q["rotation"] = [0, round(math.sin(w / 2), 5), 0, round(math.cos(w / 2), 5)]
        if abs(s - 1) > 1e-4: q["scale"] = [round(s, 4), 1, 1]
        nodes.append(q)
    j = json.dumps(dict(asset=dict(version="2.0", generator="stadion.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))]), separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * (-len(j) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_)


def pack(l):
    return base64.b64encode(b"".join(struct.pack("<4h", *(round(v * 250) for v in s[:3]), round(s[3] * 1000)) for s in l)).decode()


def daten():
    return dict(breite=FLUSS, strasse=STRASSE, wasser=WASSER, kai=KAI, front=FRONT, umlauf=UMLAUF, stock=TURM_BODEN, sitze=[pack(v) for v in SITZE.values()], steher=[pack(v) for v in STEHER.values() if v], rolli=[pack(v) for v in ROLLIS.values() if v], menschen=pack(MENSCHEN), bild=[[TURM[1][0], TURM[1][1]], [TURM[2][0], TURM[2][1]]])


def zahlen():
    z = dict(tribuenen={s: dict(sitz=[len(SITZE[(s, r)]) for r in (0, 1)], steh=len(STEHER[(s, 0)]), rolli=len(ROLLIS[(s, 0)])) for s in TRIB}); z["sitz"] = sum(sum(v["sitz"]) for v in z["tribuenen"].values()); z["steh"] = sum(v["steh"] for v in z["tribuenen"].values()); z["rolli"] = sum(v["rolli"] for v in z["tribuenen"].values()); z["summe"] = z["sitz"] + z["steh"] + z["rolli"]
    return z


# ---------------------------------------------------------------- Prüfung
def sicht():
    o = {}
    for art, r0 in (("Längsseiten", RAND[0]), ("Stirnseiten", RAND[1])):
        for n, H, d0 in (("unten", HU, 0), ("oben", HO, OBEN[2])):
            c = []
            for i in range(len(H) - 1): D = r0 + d0 + i * REIHE + .3; R = H[i] + 1.2; N = H[i + 1] - H[i]; c.append(1000 * (D * (N + R) / (D + REIHE) - R))
            o[f"{art} {n}"] = (round(min(c)), round(max(c)))
    return o


def turmblick():
    """Anteil des Spielfelds, den man aus jedem Turmgeschoss am Glas sieht (Tribünen mit stehenden Zuschauern als Hindernis)."""
    def hoehe(x, z):
        for s in TRIB:
            u, d = {"Straße": (x, z - VZ), "Wasser": (x, -z - VZ), "Ost": (z, x - VX), "West": (z, -x - VX)}[s]
            if abs(u) <= TRIB[s][1] and 0 <= d < OBEN[2]: return HU[min(int(d / REIHE), UNTEN[0] - 1)] + 1.8
            if abs(u) <= TRIB[s][1] and OBEN[2] <= d < HINTEN: return HO[min(int((d - OBEN[2]) / REIHE), OBEN[0] - 1)] + 1.8
        return 0
    o = []
    for y in TURM_BODEN:
        best = []
        for x, z in ((57.2, -47), (61.5, -42.6), (65.6, -38.6)):
            n = k = 0
            for i in range(22):
                for j in range(15):
                    fx, fz = -LX + FELD[0] * i / 21, -LZ + FELD[1] * j / 14; n += 1
                    k += all(y + 1.6 - (y + 1.6) * t / 60 >= hoehe(x + (fx - x) * t / 60, z + (fz - z) * t / 60) - 1e-9 for t in range(1, 60))
            best.append(round(100 * k / n))
        o.append(best)
    return o


def strassenblick():
    """Höchster Punkt (y), der über der Hinterkante der Straßentribüne liegen darf, ohne von der anderen Straßenseite sichtbar zu sein."""
    ay, az = STRASSE + 1.7, FRONT + STRASSE_BREITE - .5; fy, fz = STRASSE + sum(STOCKWERKE) + MANSARDE - 1, FRONT - 1.9; f2 = (STRASSE + sum(STOCKWERKE) + MANSARDE, FRONT - HAUS_TIEFE / 2)
    m = max((fy - ay) / (az - fz), (f2[0] - ay) / (az - f2[1])); return round(ay + m * (az - VZ - HINTEN), 1)


def pruefen():
    z = zahlen(); print(json.dumps(z, ensure_ascii=False)); print("Unterrang: Stufen", [round(b - a, 3) for a, b in zip(HU, HU[1:])], "Umläufe", UMLAUF, "Oberkante", round(OBERKANTE, 2)); print("Sichtlinie C in mm (min, max):", sicht()); print("Neigung in Grad: unten bis", round(math.degrees(math.atan((HU[-1] - HU[-2]) / REIHE)), 1), "oben", round(math.degrees(math.atan(OBEN[3] / REIHE)), 1)); print("Sitze je Reihe höchstens:", REIHEN)
    for s, v in z["tribuenen"].items():
        n = GAENGE[TRIB[s][0]]; u, o = v["sitz"][0] + v["steh"] + v["rolli"], v["sitz"][1]; w = GANG_STEH if steht(s, 0) else GANG
        print(f"{s}: unten {u}, oben {o}; je Treppe unten rund {u / n:.0f} (fasst {w / 1.2 * 600:.0f}), oben {o / n:.0f} (fasst {GANG / 1.2 * 600:.0f}); Treppenläufe nötig {(u + o) / 600 * 1.2:.1f} m, vorhanden {TREPPEN[0] * TREPPEN[1] * TREPPEN[2]:.1f} m")
    a = z["summe"] / 600 * 1.2; b = 2 * (VX + HINTEN + .2) / TORE[0]; t = sum(TORE) * 2.6 * b / round(b / 3) / 3; print(f"Ausgänge nötig {a:.1f} m, vorhanden {t:.1f} m Tore zur Straße und {2 * UFER_AUS:.0f} m am Ufer")
    print("Blick aus dem Turm, % des Feldes je Geschoss (drei Standorte):", turmblick()); print("Von der Straße unsichtbar bis y =", strassenblick(), "| Tribüne", round(OBERKANTE + 2, 1), "| Hausfirst", STRASSE + sum(STOCKWERKE) + MANSARDE)
    print("Maße gesamt:", 2 * (VX + HINTEN), "x", FRONT - KAI, "Dachpunkte", len(DACHPUNKTE))


# ---------------------------------------------------------------- Pläne
def svg_schnitt():
    z0, z1 = KAI - 22, FRONT + STRASSE_BREITE + 12; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{z0} -42 {z1 - z0} 52" font-family="Helvetica,Arial,sans-serif">', f'<title>Querschnitt durch das Stadion, 1 Einheit = 1 m</title><rect x="{z0}" y="-42" width="{z1 - z0}" height="52" fill="#eef3f6"/>']
    L = lambda p, f="none", c="#222", w=.15, x="": o.append(f'<polyline points="{" ".join(f"{a:.2f},{-b:.2f}" for a, b in p)}" fill="{f}" stroke="{c}" stroke-width="{w}" {x}/>')
    T = lambda x, y, t, a="middle", g=2, c="#222": o.append(f'<text x="{x:.1f}" y="{-y:.1f}" font-size="{g}" text-anchor="{a}" fill="{c}">{t}</text>')
    L([(z0, WASSER), (KAI - .5, WASSER), (KAI - .5, -10), (z0, -10)], "#8fbdd0", "none"); S = STRASSE
    L([(KAI - .5, -10), (KAI - .5, S), (-VZ - 2.4, S), (-VZ - 2.4, 0), (VZ + 2.4, 0), (VZ + 2.4, S), (z1, S), (z1, -10)], "#cdbd9f", "#7d6d50"); L([(-LZ, 0), (LZ, 0)], c="#3f8a2c", w=.7)
    t = [(z, turm_dach(0, z)) for z in (-37.5, -80)]; L([(t[0][0], TURM_BODEN[0]), t[0], t[1], (-80, TURM_BODEN[0]), (t[0][0], TURM_BODEN[0])], "#c8453a", "#7d1c16", .2, 'fill-opacity=".22" stroke-dasharray="1 .7"')
    for y in TURM_BODEN[1:]: L([(-80, y), (-37.5, y)], c="#7d1c16", w=.1, x='stroke-dasharray="1 .7"')
    for s in (-1, 1):
        for H, d0 in ((HU, 0), (HO, OBEN[2])):
            p = [(s * (VZ + d0), H[0] - .9)]
            for i, y in enumerate(H): p += [(s * (VZ + d0 + i * REIHE), y), (s * (VZ + d0 + (i + 1) * REIHE), y)]
            p += [(s * (VZ + d0 + len(H) * REIHE), H[-1] - .7), (s * (VZ + d0 + 1.5), H[0] - .9)]; L(p, "#8d9298", "#333")
            for i, y in enumerate(H): o.append(f'<circle cx="{s * (VZ + d0 + i * REIHE + .45):.2f}" cy="{-(y + 1.1):.2f}" r=".2" fill="#8d2a26"/>')
        for y, d in ((UMLAUF[1], UNTEN[0] * REIHE), (UMLAUF[2], OBEN[2] + 8)): L([(s * (VZ + d), y - .15), (s * (VZ + HINTEN), y - .15)], c="#555", w=.35)
        for d, y in ((9, HU[11]), (17.2, UMLAUF[2]), (24, HO[13])): L([(s * (VZ + d), S), (s * (VZ + d), y - .4)], c="#777", w=.4)
        L([(s * (VZ + HINTEN - .5), S), (s * (VZ + HINTEN - .5), OBERKANTE + 2)], c="#555", w=.6)
        o.append(f'<circle cx="{s * (VZ + HINTEN - .5)}" cy="{-(OBERKANTE + 2.4)}" r=".55" fill="none" stroke="#222" stroke-width=".2"/>')
    h = S + sum(STOCKWERKE)
    for a, d in ((FRONT, -1), (FRONT + STRASSE_BREITE, 1)):
        b = a + d * HAUS_TIEFE; L([(a, S), (a, h), (a - d * .9, h), (a - d * .3, h + .2), (a + d * 1.9, h + MANSARDE - 1), ((a + b) / 2, h + MANSARDE), (b - d * 1.9, h + MANSARDE - 1), (b, h + .2), (b, S)], "#dccbaa", "#6b5a3a"); y = S
        for g in STOCKWERKE: y += g; L([(a, y), (b, y)], c="#6b5a3a", w=.12)
    y = strassenblick(); az = FRONT + STRASSE_BREITE - .5; L([(az, S + 1.7), (VZ + HINTEN, y)], c="#b3261e", w=.14, x='stroke-dasharray=".8 .6"'); o.append(f'<circle cx="{az}" cy="{-(S + 1.7)}" r=".35" fill="#b3261e"/>'); T(VZ + HINTEN - 1, y + .8, "Darunter bleibt alles von der Straße aus unsichtbar, auch ein Dach", "end", 1.7, "#b3261e")
    T(0, 1.2, "Spielfeld, 1,5 m unter der Straße"); T(FRONT - 6, 13, "Stadion", g=1.9); T(FRONT - 6, 10.6, "im Haus", g=1.9); T(FRONT + STRASSE_BREITE / 2, 3, "Straße"); T(z0 + 10, -4.5, "Wasser", c="#17475a"); T(-58, 33, "Turm (dahinter)", c="#7d1c16"); T(-VZ - HINTEN - 4.4, 3.4, "Ufer", g=1.6); T(-46, 13.6, "Wassertribüne", "start"); T(46, 13.6, "Straßentribüne", "end")
    L([(z0 + 3, -8.4), (z0 + 23, -8.4)], w=.3); T(z0 + 13, -7.6, "20 m", g=1.6); return "\n".join(o + ["</svg>"])


def svg_grundriss():
    X = VX + HINTEN; x0, x1, z0, z1 = -X - 26, X + 26, KAI - 20, FRONT + STRASSE_BREITE + 10
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {z0:.1f} {x1 - x0:.1f} {z1 - z0:.1f}" font-family="Helvetica,Arial,sans-serif">', f'<title>Grundriss des Stadions, 1 Einheit = 1 m</title><rect x="{x0:.1f}" y="{z0:.1f}" width="{x1 - x0:.1f}" height="{z1 - z0:.1f}" fill="#e6e0d5"/>']
    R = lambda a, b, c, d, f, s="none", w=.2: o.append(f'<rect x="{min(a, b):.2f}" y="{min(c, d):.2f}" width="{abs(b - a):.2f}" height="{abs(d - c):.2f}" fill="{f}" stroke="{s}" stroke-width="{w}"/>')
    T = lambda x, z, t, g=3, c="#222", w=0: o.append(f'<text x="{x:.1f}" y="{z:.1f}" font-size="{g}" text-anchor="middle" fill="{c}"' + (f' transform="rotate({w} {x} {z})"' if w else "") + f'>{t}</text>')
    R(x0, x1, z0, KAI, "#8fbdd0"); T(0, KAI - 9, "Wasser", 4, "#17475a"); R(x0, x1, FRONT + 5, FRONT + STRASSE_BREITE - 5, "#5a5d62"); T(0, FRONT + 12, "Straße", 3.4, "#fff")
    for sx in (-1, 1): R(sx * (X + GASSE), sx * (X + 26), -60, 66, "#cbb98f", "#8a7850")
    b = 2 * (X + .2) / TORE[0]
    for i in range(-2, TORE[0] + 2):
        a = -X - .2 + i * b; R(a, a + b, FRONT - HAUS_TIEFE, FRONT, "#dcc48c" if 0 <= i < TORE[0] else "#cbb98f", "#8a7850")
        if 0 <= i < TORE[0]: n = round(b / 3); m = a + (n // 2 + .5) * b / n; R(m - 1.3, m + 1.3, FRONT - HAUS_TIEFE, FRONT, "#fff")
        R(a, a + b, FRONT + STRASSE_BREITE, z1, "#cbb98f", "#8a7850")
    T(0, FRONT - 7.6, "Häuserzeile des Stadions, je Haus ein Tor", 2.6)
    for s in TRIB:
        l = TRIB[s][1]
        for d0, d1, f in ((0, OBEN[2], "#b9696a" if not steht(s, 0) else "#d79a3c"), (OBEN[2], OBEN[2] + OBEN[0] * REIHE, "#8f3b3d"), (OBEN[2] + OBEN[0] * REIHE, HINTEN, "#9a9a98")): (a, c), (e, g) = P(s, -l, d0), P(s, l, d1); R(a, e, c, g, f)
        for u in gaenge(s):
            for d0, d1, w in ((0, OBEN[2], GANG_STEH if steht(s, 0) else GANG), (OBEN[2], OBEN[2] + OBEN[0] * REIHE, GANG)): (a, c), (e, g) = P(s, u - w / 2, d0), P(s, u + w / 2, d1); R(a, e, c, g, "#f4ead2")
            (a, c), (e, g) = P(s, u + .6, OBEN[2] + 4), P(s, u + 2.4, OBEN[2] + 8); R(a, e, c, g, "#2c2c2e")
    for sx in (-1, 1): o.append(f'<polygon points="{" ".join(f"{sx * x},{z}" for x, z in TURM)}" fill="#c8453a" stroke="#7d1c16" stroke-width=".5"/>'); [o.append(f'<line x1="{sx * TURM[i][0]}" y1="{TURM[i][1]}" x2="{sx * TURM[i + 1][0]}" y2="{TURM[i + 1][1]}" stroke="#bfe6f2" stroke-width="1.1"/>') for i in TURM_GLAS]; T(sx * 74, -56, "Turm", 3.4, "#fff"); T(sx * 74, 56, "Eckhof", 3)
    R(-LX, LX, -LZ, LZ, "#4f9a3a", "#fff", .4); o.append('<path d="M0 -34V34M-52.5 -20.16h16.5v40.32h-16.5M52.5 -20.16h-16.5v40.32h16.5" fill="none" stroke="#fff" stroke-width=".4"/><circle r="9.15" fill="none" stroke="#fff" stroke-width=".4"/>')
    m = VZ + 20.6; T(0, m, "Straßentribüne", 3.2, "#fff"); T(0, -m + 2, "Wassertribüne", 3.2, "#fff"); T(VX + 21, 0, "Osttribüne", 3.2, "#fff", 90); T(-VX - 21, 0, "Westtribüne", 3.2, "#fff", -90); T(-VX - 6, 0, "Stehplätze", 2.8, "#222", -90); T(0, KAI + 5.6, "Uferweg", 2.6)
    o.append(f'<line x1="{x0 + 4}" y1="{z0 + 6}" x2="{x0 + 24}" y2="{z0 + 6}" stroke="#222" stroke-width=".5"/>'); T(x0 + 14, z0 + 4.8, "20 m", 2.6); return "\n".join(o + ["</svg>"])


if __name__ == "__main__":
    for s in TRIB: tribuene(s)
    spielfeld(); turm(1); turm(-1); bauteile(); stadt()
    if "--pruefen" in sys.argv: pruefen(); sys.exit()
    g = glb(); (HIER / "Fussballstadion.glb").write_bytes(g); (HIER / "Fussballstadion Schnitt.svg").write_text(svg_schnitt(), encoding="utf-8"); (HIER / "Fussballstadion Grundriss.svg").write_text(svg_grundriss(), encoding="utf-8")
    v = HIER / "ansicht_vorlage.html"
    if v.exists(): (HIER / "Fussballstadion_3D.html").write_text(v.read_text(encoding="utf-8").replace("@@GLB@@", base64.b64encode(g).decode()).replace("@@DATEN@@", json.dumps(daten(), separators=(",", ":"))).replace("@@ZAHLEN@@", json.dumps(zahlen())), encoding="utf-8")
    je = {n: sum(len(d) for _, d in t.values()) for n, t in MODULE.items()}; print("Dreiecke fest:", sum(len(d) for _, d in TEILE.values()), "wiederholt:", sum(je[k[0]] for k in KNOTEN), "Standorte:", len(KNOTEN), f"{len(g) / 1e6:.1f} MB", "Plätze:", zahlen()["summe"])
