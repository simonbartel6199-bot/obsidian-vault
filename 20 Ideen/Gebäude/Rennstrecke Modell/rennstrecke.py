#!/usr/bin/env python3
"""Rennstrecke: 1,5-Meilen-Oval mit Infield-Kurs.

Dieses Skript ist die Quelle der Strecke. Es braucht nur Python 3, keine Pakete.
    python3 rennstrecke.py            baut Rennstrecke.glb, Lageplan.svg, Rennstrecke_3D.html
    python3 rennstrecke.py --pruefen  misst das fertige Rennstrecke.glb nach

Einheit Meter. x = Osten, y = Norden, z = Höhe. Start/Ziel liegt im Süden bei x = 0,
gefahren wird gegen den Uhrzeigersinn. Geändert wird nur der Block MASSE.
"""
import base64, json, math, struct, sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
MEILE, FUSS = 1609.344, 0.3048

# ---------------------------------------------------------------- MASSE
OVAL_LAENGE = 1.5 * MEILE      # Mittellinie der Fahrbahn
KURVENRADIUS = 750 * FUSS      # Mittellinie in den Kurven
BOGENRADIUS_ZIEL = 950.0       # flacher Bogen der Zielgeraden (D-Oval)
UEBERGANG = 70.0               # Übergangsbogen; hier wächst auch die Überhöhung
OVAL_BREITE = 58 * FUSS        # auf der Schräge gemessen
NEIGUNG_KURVE, NEIGUNG_GERADE = 20.0, 5.0   # Grad
APRON = 5.0
MAUER_HOEHE, MAUER_DICKE = 1.1, 0.6
BOX_BREITE = 15.0              # Boxengasse mit Standplätzen
BOX_ABSTAND = 32.0             # Mittellinie Oval bis Mittellinie Boxengasse
BOX_PLAETZE, BOX_PLATZ = 43, 9.0   # Länge eines Platzes, an der Boxenmauer gemessen
BOX_EIN, BOX_VON, BOX_BIS, BOX_AUS = -430.0, -285.0, 140.0, 240.0  # Meter ab Start/Ziel
STAND_TIEFE = 5.2              # Standplatz aus Beton an der Boxenmauer
BOXENMAUER_HOEHE, BOXENMAUER_DICKE = 0.9, 0.5   # auf der Infield-Seite
CREW_STREIFEN = 8.0            # Beton hinter der Mauer
HOF_WEST, HOF_OST, HOF_NORD = -326.0, 206.0, -62.0   # befestigter Hof hinter den Boxen
HOF_ZUSATZ = (60.0, 206.0, -62.0, -30.0)             # Hospitality-Dorf im Nordosten
# Bauten: Name, Mitte x, Mitte y, Länge Ost-West, Breite Nord-Süd, Höhe der Wand
BAUTEN = [
    ("Garage A", -128, -160, 85.0, 24.4, 5.0),
    ("Garage B", -128, -117, 85.0, 24.4, 5.0),
    ("Technische Abnahme", -52, -118, 18, 30, 6.0),
    ("Victory Lane", 0, -168, 26, 18, 0.0),
    ("Hospitality-Haus", 56, -165, 56, 18, 8.0),
    ("Medienzentrum", 90, -118, 35, 20, 7.5),
    ("Reifenservice", 50, -118, 17, 11, 4.5),
    ("Tankstelle", 12, -118, 20, 12, 5.0),
    ("Kantine", 115, -162, 26, 18, 4.5),
    ("Infield Care Center", 168, -152, 26, 15, 4.5),
    ("Hubschrauberlandeplatz", 172, -115, 26, 26, 0.0),
    ("Sanitärhaus Ost", 12, -84, 14, 7, 3.5),
    ("Sanitärhaus West", -212, -146, 7, 14, 3.5),
    ("Anzeigeturm", 172, -186, 3.2, 3.2, 32.0),
    ("Fahrersaal", -50, -158, 30, 18, 5.0),   # Fahrerbesprechung
    ("Videowand", 0, -46, 61.0, 4.0, 9.0),   # Mitte auf der verlängerten Start-Ziel-Linie (x = 0); Höhe = Unterkante
]
VIDEOWAND_BILD = 24.4         # Höhe der Bildfläche
GARAGEN_TORE = 20              # je Längsseite, also 40 Plätze je Halle
TRUCKS = 40                    # Stellplätze der Transporter nördlich der Garagen
# Fahrerlager der Rahmenserien: Reihen aus Transporter mit Zelt (erstes x, y der Mitte, Anzahl)
RAHMEN_REIHEN = [(-318, -76, 7), (-318, -106, 7), (-318, -136, 7)]
RAHMEN_PLATZ = (13.0, 20.0)    # Breite und Tiefe je Team
WOHNMOBILE = (44, -88, 20)     # erstes x, y der Mitte, Anzahl; je 8 m
HOSPITALITY_ZELTE = (74, -46, 6)   # erstes x der Mitte, y, Anzahl; je 20 x 15 m
INFIELD_BREITE = 12.0
INFIELD_AB = 262.0             # hier verlässt der Kurs die Zielgerade
INFIELD_ZURUECK_X = -190.0     # ab hier bleibt er auf dem Oval (nach der Schikane)
# Busstopp-Schikane am Ende der Gegengeraden: links, rechts, rechts, links
BUS_X = -90.0                  # Eckpunkt der ersten Kurve
BUS_TIEFE = 32.0               # Versatz nach innen, Mitte zu Mitte
BUS_LAENGE = 45.0              # Abstand der beiden inneren Eckpunkte
BUS_WINKEL, BUS_RADIUS = 65.0, 18
# Eckpunkte des Infield-Kurses: x, y, Kurvenradius. None = wird berechnet.
INFIELD = [
    (None, None, 24), (222, -62, 38), (392, -42, 32), (352, 98, 45),
    (110, 8, 90), (-90, -40, 120), (-345, -30, 26), (-318, 78, 26),
    (-120, 62, 110), (150, 118, 42), (150, None, 42),   # Kurve 11: auf die Gegengerade
]
# ----------------------------------------------------------------------
B2 = OVAL_BREITE / 2
# Platzlänge auf die Mittellinie des Ovals umgerechnet, weil die Mauer im Bogen innen liegt
PLATZ_S = BOX_PLATZ * BOGENRADIUS_ZIEL / (BOGENRADIUS_ZIEL - BOX_ABSTAND - BOX_BREITE / 2)
SCHRITT = 2.0


def kruemmung(s, a, c, b):
    """Halbe Runde ab Start/Ziel: Bogen a, Übergang, Kurve c, Übergang, Gerade b."""
    k0, k1, t = 1 / BOGENRADIUS_ZIEL, 1 / KURVENRADIUS, UEBERGANG
    if s < a: return k0
    s -= a
    if s < t: return k0 + (k1 - k0) * s / t
    s -= t
    if s < c: return k1
    s -= c
    if s < t: return k1 * (1 - s / t)
    return 0.0


def fahre(a, c, n=4000):
    """Fährt die halbe Runde ab; liefert Punkte und Endwinkel."""
    L = OVAL_LAENGE / 2
    b = L - a - c - 2 * UEBERGANG
    h, x, y, w, pts = L / n, 0.0, 0.0, 0.0, [(0.0, 0.0, 0.0)]
    for i in range(n):
        wm = w + kruemmung((i + .25) * h, a, c, b) * h / 2
        x += math.cos(wm) * h; y += math.sin(wm) * h
        w += kruemmung((i + .5) * h, a, c, b) * h
        pts.append((x, y, w))
    return pts, b


def loese():
    """Sucht a und c so, dass sich das Oval schließt (Winkel 180 Grad, x = 0)."""
    k0, k1, t = 1 / BOGENRADIUS_ZIEL, 1 / KURVENRADIUS, UEBERGANG
    def c_aus(a): return (math.pi - a * k0 - t * (k0 + k1) / 2 - t * k1 / 2) / k1
    lo, hi = 10.0, 600.0
    f = lambda a: fahre(a, c_aus(a), 1500)[0][-1][0]
    flo = f(lo)
    if flo * f(hi) > 0: raise SystemExit("Oval schließt sich mit diesen MASSEN nicht.")
    for _ in range(45):
        m = (lo + hi) / 2
        if flo * f(m) > 0: lo = m
        else: hi = m
    return lo, c_aus(lo)


A, C = loese()
_halb, GEGEN_HALB = fahre(A, C)
YM = _halb[-1][1] / 2           # Mitte des Ovals auf y = 0
YG = _halb[-1][1] - YM          # y der Gegengeraden


def oval(s):
    """Punkt der Mittellinie: x, y, Richtung."""
    s %= OVAL_LAENGE
    L, spiegel = OVAL_LAENGE / 2, s > OVAL_LAENGE / 2
    t = OVAL_LAENGE - s if spiegel else s
    f = t / L * (len(_halb) - 1); i = min(int(f), len(_halb) - 2); f -= i
    x, y, w = (p + (q - p) * f for p, q in zip(_halb[i], _halb[i + 1]))
    return (-x, y - YM, 2 * math.pi - w) if spiegel else (x, y - YM, w)


def neigung(s):
    s %= OVAL_LAENGE
    s = min(s, OVAL_LAENGE - s)
    t = min(max((s - A) / UEBERGANG, 0), 1) * min(max((A + 2 * UEBERGANG + C - s) / UEBERGANG, 0), 1)
    t = t * t * (3 - 2 * t)
    return math.radians(NEIGUNG_GERADE + (NEIGUNG_KURVE - NEIGUNG_GERADE) * t)


def quer(s, d, z=0.0):
    """Punkt im waagrechten Abstand d links (innen) der Mittellinie."""
    x, y, w = oval(s)
    return (x - math.sin(w) * d, y + math.cos(w) * d, z)


def innen(s): return B2 * math.cos(neigung(s))
def aussen_hoehe(s): return OVAL_BREITE * math.sin(neigung(s))


def linie(von, bis, schritt=SCHRITT):
    n = max(1, round((bis - von) / schritt))
    return [von + (bis - von) * i / n for i in range(n + 1)]


def laenge(p): return sum(math.dist(a[:2], b[:2]) for a, b in zip(p, p[1:]))


# ---------------------------------------------------------------- Infield
def infield():
    """Mittellinie aus Geraden und Kreisbögen; dazu Tabelle der Kurven."""
    x0, y0, w0 = oval(INFIELD_AB)
    v = [list(e) for e in INFIELD]
    v[0][:2] = x0 + 38 * math.cos(w0), y0 + 38 * math.sin(w0)
    v[-1][1] = YG
    q = BUS_TIEFE / math.tan(math.radians(BUS_WINKEL))
    v += [(BUS_X, YG, BUS_RADIUS), (BUS_X - q, YG - BUS_TIEFE, BUS_RADIUS),
          (BUS_X - q - BUS_LAENGE, YG - BUS_TIEFE, BUS_RADIUS), (BUS_X - 2 * q - BUS_LAENGE, YG, BUS_RADIUS)]
    ecken = [(x0, y0, 0)] + [tuple(e) for e in v] + [(INFIELD_ZURUECK_X, YG, 0)]
    pts, kurven, rest = [(x0, y0)], [], []
    ende_vorher = 0.0
    for i in range(1, len(ecken) - 1):
        (ax, ay, _), (bx, by, r), (cx, cy, _) = ecken[i - 1:i + 2]
        e, f = math.dist((ax, ay), (bx, by)), math.dist((bx, by), (cx, cy))
        u, w = ((bx - ax) / e, (by - ay) / e), ((cx - bx) / f, (cy - by) / f)
        dreh = math.atan2(u[0] * w[1] - u[1] * w[0], u[0] * w[0] + u[1] * w[1])
        t = r * math.tan(abs(dreh) / 2)
        rest.append(e - ende_vorher - t); ende_vorher = t
        sx, sy = bx - u[0] * t, by - u[1] * t
        q = 1 if dreh > 0 else -1
        mx, my = sx - u[1] * r * q, sy + u[0] * r * q
        n = max(4, math.ceil(abs(dreh) * r / 1.5))
        st = math.atan2(sy - my, sx - mx)
        px, py = pts[-1]; g = math.dist((px, py), (sx, sy)); m = max(1, round(g / 2))
        pts += [(px + (sx - px) * j / m, py + (sy - py) * j / m) for j in range(1, m + 1)]
        bogen = [(mx + r * math.cos(st + dreh * j / n), my + r * math.sin(st + dreh * j / n)) for j in range(1, n + 1)]
        kurven.append(dict(nr=i, richtung="links" if q > 0 else "rechts", radius=r,
                           winkel=abs(math.degrees(dreh)), scheitel=bogen[n // 2 - 1], mitte=(mx, my)))
        pts += bogen
    px, py = pts[-1]; g = px - INFIELD_ZURUECK_X; m = max(1, round(g / 2))
    rest.append(g)
    pts += [(px - g * j / m, py) for j in range(1, m + 1)]
    if min(rest) < 0: raise SystemExit(f"Infield-Kurven überschneiden sich: {[round(r) for r in rest]}")
    return pts, kurven


INF, KURVEN = infield()
UMFELD = None                   # Tribünen, Licht, Infield-Leben; gebaut in umfeld.py
S_ZURUECK = OVAL_LAENGE / 2 - INFIELD_ZURUECK_X
OVAL_ANTEIL = (OVAL_LAENGE - S_ZURUECK) + INFIELD_AB
_raster = [(s, *oval(s)) for s in linie(0, OVAL_LAENGE, 1.0)[:-1]]


def lage(x, y):
    """Nächster Ovalpunkt: s und Abstand nach innen."""
    s, a, b, w = min(_raster, key=lambda r: (r[1] - x) ** 2 + (r[2] - y) ** 2)
    return s, -(x - a) * math.sin(w) + (y - b) * math.cos(w)


def hoehe(x, y):
    """Höhe der Fahrbahn: auf dem Oval die Schräge, innen eben."""
    s, d = lage(x, y); i = innen(s)
    return max(0.0, (i - d) * math.tan(neigung(s)))


# ---------------------------------------------------------------- Modell
TEILE = []   # Name, Farbe, Punkte, Dreiecke


def band(name, farbe, links, rechts):
    p = [q for paar in zip(links, rechts) for q in paar]
    d = [t for i in range(0, len(p) - 2, 2) for t in ((i, i + 1, i + 2), (i + 1, i + 3, i + 2))]
    TEILE.append((name, farbe, p, d))


def box_d(s):
    """Abstand der Boxengasse von der Ovalmitte, mit weicher Ein- und Ausfahrt."""
    rand = B2 + APRON / 2
    t = min((s - BOX_EIN) / (BOX_VON - BOX_EIN), (BOX_AUS - s) / (BOX_AUS - BOX_BIS), 1)
    t = max(t, 0); return rand + (BOX_ABSTAND - rand) * t * t * (3 - 2 * t)


def box_b(s):
    t = max(0, min((s - BOX_EIN) / (BOX_VON - BOX_EIN), (BOX_AUS - s) / (BOX_AUS - BOX_BIS), 1))
    return APRON + (BOX_BREITE - APRON) * t


def sammle(name, farbe, p, d):
    """Hängt Flächen an ein vorhandenes Teil gleichen Namens und gleicher Farbe."""
    for n, f, q, e in TEILE:
        if n == name and f == farbe:
            o = len(q); q += p; e += [tuple(i + o for i in x) for x in d]; return
    TEILE.append((name, farbe, list(p), list(d)))


def quader(name, farbe, x0, x1, y0, y1, z0, z1):
    p = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    d = [(4, 5, 6), (4, 6, 7), (0, 2, 1), (0, 3, 2)]
    for i in range(4):
        k = (i + 1) % 4; d += [(i, k, k + 4), (i, k + 4, i + 4)]
    sammle(name, farbe, p, d)


def dach(name, farbe, x0, x1, y0, y1, z, first):
    """Flaches Satteldach, First in Ost-West-Richtung."""
    m = (y0 + y1) / 2
    p = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, m, z + first), (x1, m, z + first)]
    sammle(name, farbe, p, [(0, 1, 5), (0, 5, 4), (2, 3, 4), (2, 4, 5), (0, 4, 3), (1, 2, 5), (0, 2, 1), (0, 3, 2)])


WEISS, ROT, DUNKEL, GLAS = (.93, .93, .91), (.78, .20, .17), (.13, .14, .16), (.35, .50, .60)
BETON, HOF, BLECH, GELB = (.74, .73, .70), (.47, .48, .50), (.70, .73, .76), (1, .74, .15)


def mauer_d(): return BOX_ABSTAND + BOX_BREITE / 2


def hof_d(s): return box_d(s) + box_b(s) / 2 + BOXENMAUER_DICKE + CREW_STREIFEN


def hof_s():
    """Stationen, an denen die Südkante des Hofs zwischen HOF_WEST und HOF_OST liegt."""
    return [s for s in linie(-430, 300) if HOF_WEST <= quer(s, hof_d(s))[0] <= HOF_OST]


def zelt(name, farbe, x0, x1, y0, y1, hoch, first, wand=None):
    dach(name, farbe, x0, x1, y0, y1, hoch, first)
    for x in (x0 + .1, x1 - .1):
        for y in (y0 + .1, y1 - .1): quader(name, WEISS, x - .08, x + .08, y - .08, y + .08, 0, hoch)
    if wand: quader(name, wand, x0 + .3, x1 - .3, y0 + .3, y1 - .3, 0, hoch - .4)


def stellflaechen():
    b, tief = RAHMEN_PLATZ
    farben = (ROT, (.16, .27, .47), WEISS, GELB, (.20, .45, .33))
    for r, (x, y, n) in enumerate(RAHMEN_REIHEN):
        for i in range(n):
            a, f = x + i * b, farben[(i + 2 * r) % 5]
            quader("Rahmenserien", WEISS, a + .6, a + 3.2, y - 9, y + 5, .9, 4.0)
            quader("Rahmenserien", f, a + .7, a + 3.1, y + 5.4, y + 9, .5, 3.3)
            zelt("Rahmenserien", f, a + 3.6, a + 11.6, y - 9, y + 5, 3.0, 1.4)
        for i in range(n + 1): quader("Rahmenserien", WEISS, x + i * b - .08, x + i * b + .08, y - tief / 2, y + tief / 2, 0, .06)
    x, y, n = WOHNMOBILE
    for i in range(n):
        quader("Wohnmobile", (WEISS, BLECH, (.62, .56, .48))[i % 3], x + 8 * i + 1, x + 8 * i + 3.6, y - 6, y + 6, .5, 3.6)
        quader("Wohnmobile", DUNKEL, x + 8 * i + .97, x + 8 * i + 3.63, y - 5.5, y + 6.03, 1.9, 2.8)
        quader("Wohnmobile", ROT if i % 2 else (.16, .27, .47), x + 8 * i + 3.6, x + 8 * i + 6.4, y - 3, y + 3, 2.7, 2.8)
    x, y, n = HOSPITALITY_ZELTE
    for i in range(n): zelt("Hospitality-Zelte", WEISS, x + 24 * i - 10, x + 24 * i + 10, y - 7.5, y + 7.5, 3.6, 2.6, GLAS)


def bild_oval(name, cx, y, mitte, k):
    """Standbild auf der Videowand: das Oval mit dem Infield-Kurs."""
    def zug(p, dicke, farbe, y):
        li, re = raender(p, dicke)
        f = lambda q: (cx + q[0] * k, y, mitte + q[1] * k * .82)
        band(name, farbe, [f(q) for q in li], [f(q) for q in re])
    zug([oval(s)[:2] for s in linie(0, OVAL_LAENGE, 12)], 26, WEISS, y)
    zug(INF[::4], 16, ROT, y - .05)


def boxenanlage():
    s0 = box_start(); s1 = s0 + BOX_PLAETZE * PLATZ_S; W = linie(s0, s1)
    d1 = mauer_d(); d0 = d1 - STAND_TIEFE; d2 = d1 + BOXENMAUER_DICKE; d3 = d2 + CREW_STREIFEN
    band("Standplaetze", BETON, [quer(s, d1, .06) for s in W], [quer(s, d0, .06) for s in W])
    for i in range(BOX_PLAETZE + 1):
        s = s0 + i * PLATZ_S
        band("Standplatzlinie", (1, 1, 1), [quer(s, d1, .1), quer(s + .2, d1, .1)], [quer(s, d0, .1), quer(s + .2, d0, .1)])
    band("Standplatzlinie", (1, 1, 1), [quer(s, d0 + .1, .1) for s in W], [quer(s, d0 - .1, .1) for s in W])
    for s in (BOX_VON, BOX_BIS):       # Beginn und Ende der Geschwindigkeitszone
        band("Tempolinie", GELB, [quer(s, d1, .1), quer(s + .6, d1, .1)], [quer(s, d1 - BOX_BREITE, .1), quer(s + .6, d1 - BOX_BREITE, .1)])
    h = BOXENMAUER_HOEHE
    for a, b in (((d1, 0), (d1, h)), ((d1, h), (d2, h)), ((d2, h), (d2, 0))):
        band("Boxenmauer", WEISS, [quer(s, *a) for s in W], [quer(s, *b) for s in W])
    band("Crew-Streifen", BETON, [quer(s, d3, .05) for s in W], [quer(s, d2, .05) for s in W])
    H = hof_s()
    band("Hof", HOF, [(quer(s, hof_d(s))[0], HOF_NORD, 0) for s in H], [quer(s, hof_d(s), 0) for s in H])
    u0, u1, v0, v1 = HOF_ZUSATZ
    TEILE.append(("Hof", HOF, [(u0, v0, 0), (u1, v0, 0), (u1, v1, 0), (u0, v1, 0)], [(0, 1, 2), (0, 2, 3)]))
    stellflaechen()
    # Kommandostände hinter der Mauer, einer je Standplatz
    for i in range(BOX_PLAETZE):
        x, y, w = oval(s0 + (i + .5) * PLATZ_S)
        for farbe, z0, z1, b in ((ROT if i % 2 else (.16, .27, .47), .05, 1.9, 2.0), (WEISS, 3.7, 3.85, 2.6)):
            e = [(x + u * math.cos(w) - v * math.sin(w), y + u * math.sin(w) + v * math.cos(w)) for u, v in
                 ((-b, d2 + 1.2), (b, d2 + 1.2), (b, d2 + 3.6), (-b, d2 + 3.6))]
            q = [(*c, z) for z in (z0, z1) for c in e]
            f = [(4, 5, 6), (4, 6, 7)] + [k for j in range(4) for k in ((j, (j + 1) % 4, (j + 1) % 4 + 4), (j, (j + 1) % 4 + 4, j + 4))]
            sammle("Kommandostaende", farbe, q, f)
        a, b = [(x + u * math.cos(w) - (d2 + 2.4) * math.sin(w), y + u * math.sin(w) + (d2 + 2.4) * math.cos(w)) for u in (-1.8, 1.8)]
        for px, py in (a, b): quader("Kommandostaende", DUNKEL, px - .06, px + .06, py - .06, py + .06, 1.9, 3.7)
    for name, cx, cy, l, b, hoch in BAUTEN:
        x0, x1, y0, y1 = cx - l / 2, cx + l / 2, cy - b / 2, cy + b / 2
        if name.startswith("Garage"):
            quader(name, WEISS, x0, x1, y0, y1, 0, hoch)
            quader(name + " Band", ROT, x0 - .1, x1 + .1, y0 - .1, y1 + .1, hoch - .9, hoch - .2)
            dach(name + " Dach", BLECH, x0 - 1.5, x1 + 1.5, y0 - 1.5, y1 + 1.5, hoch, 1.6)
            w = l / GARAGEN_TORE
            for i in range(GARAGEN_TORE):
                a = x0 + (i + .5) * w - 1.75
                quader(name + " Tore", DUNKEL, a, a + 3.5, y0 - .06, y1 + .06, .02, 3.4)
        elif name == "Victory Lane":
            for i in range(13):
                for k in range(9):
                    quader(name, WEISS if (i + k) % 2 else DUNKEL, x0 + 2 * i, x0 + 2 * i + 2, y0 + 2 * k, y0 + 2 * k + 2, 0, .12)
            quader(name + " Buehne", ROT, x0 + 5, x1 - 5, y1 - 5, y1 - .6, .12, 1.1)
            quader(name + " Rueckwand", WEISS, x0 + 3, x1 - 3, y1 - .6, y1, .12, 6.5)
            quader(name + " Rueckwand", ROT, x0 + 3, x1 - 3, y1 - .75, y1 + .05, 5.0, 6.6)
        elif name == "Tankstelle":
            for px in (x0 + 2, cx, x1 - 2):
                for py in (y0 + 2.5, y1 - 2.5):
                    quader(name, BLECH, px - .2, px + .2, py - .2, py + .2, 0, hoch)
                quader(name, ROT, px - .5, px + .5, cy - 1.5, cy + 1.5, 0, 1.8)
            quader(name, WEISS, x0, x1, y0, y1, hoch, hoch + .7)
        elif name == "Hubschrauberlandeplatz":
            quader(name, BETON, x0, x1, y0, y1, 0, .08)
            for a in ((cx - 4, cx - 2.8, cy - 5, cy + 5), (cx + 2.8, cx + 4, cy - 5, cy + 5), (cx - 2.8, cx + 2.8, cy - .6, cy + .6)):
                quader(name, ROT, *a, .08, .12)
        elif name == "Videowand":
            ob = hoch + VIDEOWAND_BILD
            for i in range(6):
                px = x0 + 3 + i * (l - 6) / 5
                quader(name, BLECH, px - .6, px + .6, y0 + .6, y0 + 1.8, 0, hoch); quader(name, BLECH, px - .4, px + .4, y1 - 1.4, y1 - .6, 0, hoch)
            quader(name, DUNKEL, x0, x1, y0 + .3, y0 + 2.4, hoch, ob)
            quader(name + " Rahmen", WEISS, x0 - .8, x1 + .8, y0 + .1, y0 + 2.6, hoch - 1.2, hoch)
            quader(name + " Rahmen", ROT, x0 - .8, x1 + .8, y0 + .1, y0 + 2.6, ob, ob + 1.6)
            quader(name + " Bild", (.10, .22, .40), x0 + .6, x1 - .6, y0 + .2, y0 + .3, hoch + .5, ob - .5)
            bild_oval(name + " Bild", cx, y0 + .12, hoch + VIDEOWAND_BILD / 2, 46 / (max(q[0] for q in _halb) * 2))
        elif name == "Anzeigeturm":
            quader(name, DUNKEL, x0, x1, y0, y1, 0, hoch)
            quader(name, ROT, x0 - .3, x1 + .3, y0 - .3, y1 + .3, hoch, hoch + 1.6)
            for i in range(20):
                z = 5 + i * 1.32
                quader(name, GELB, x0 + .5, x1 - .5, y0 - .06, y1 + .06, z, z + .75)
                quader(name, GELB, x0 - .06, x1 + .06, y0 + .5, y1 - .5, z, z + .75)
        else:
            quader(name, WEISS, x0, x1, y0, y1, 0, hoch)
            quader(name + " Dach", BLECH, x0 - .8, x1 + .8, y0 - .8, y1 + .8, hoch, hoch + .5)
            if name == "Medienzentrum":
                for z in (.9, 4.4): quader(name + " Glas", GLAS, x0 + 1, x1 - 1, y0 - .06, y1 + .06, z, z + 2.2)
            elif name == "Technische Abnahme":
                for a in (x0 + 2, cx + 1.5): quader(name + " Tore", DUNKEL, a, a + 5.5, y0 - .06, y1 + .06, .02, 4.3)
            elif name == "Hospitality-Haus":
                for z in (.5, 4.3): quader(name + " Glas", GLAS, x0 + .8, x1 - .8, y0 - .06, y1 + .06, z, z + 2.9)
                quader(name + " Balkon", BLECH, x0, x1, y0 - 2.5, y0, 3.7, 3.9)
                quader(name + " Balkon", GLAS, x0, x1, y0 - 2.5, y0 - 2.4, 3.9, 4.9)
                for a in ((x0, x1, y0, y0 + .12), (x0, x1, y1 - .12, y1), (x0, x0 + .12, y0, y1), (x1 - .12, x1, y0, y1)):
                    quader(name + " Terrasse", GLAS, *a, hoch + .5, hoch + 1.6)
                for i in range(5): zelt(name + " Terrasse", ROT, x0 + 3 + 10.5 * i, x0 + 11 + 10.5 * i, y0 + 5, y1 - 5, hoch + 3.2, 1.2)
            elif name.startswith("Sanit"):
                quader(name + " Tueren", DUNKEL, *((x0 + 2, x1 - 2, y0 - .05, y1 + .05) if l > b else (x0 - .05, x1 + .05, y0 + 2, y1 - 2)), .1, 2.2)
            elif name == "Reifenservice":
                for i in range(3): quader(name + " Tore", DUNKEL, x0 + 1 + 5.2 * i, x0 + 5.4 + 5.2 * i, y0 - .06, y0, .02, 3.3)
            else:
                quader(name + " Glas", GLAS, x0 + 1, x1 - 1, y0 - .06, y1 + .06, 1, 2.6)
                if name == "Infield Care Center": quader(name + " Kreuz", ROT, cx - .4, cx + .4, y0 - .2, y0, 2.75, 4.35); quader(name + " Kreuz", ROT, cx - .8, cx + .8, y0 - .2, y0, 3.15, 3.95)
    # Transporter in einer Reihe nördlich der Garagen
    for i in range(TRUCKS):
        x = -210 + i * 4.4
        quader("Transporter", WEISS if i % 3 else (.16, .27, .47), x, x + 2.6, -90, -74, .9, 4.1)
        quader("Transporter", ROT if i % 2 else DUNKEL, x + .1, x + 2.5, -73.4, -69, .5, 3.4)
    # Stand des Starters über der Außenmauer an Start/Ziel
    y = quer(0, -innen(0))[1]; z = aussen_hoehe(0)
    quader("Starterstand", BLECH, -.3, .3, y - 1.6, y - .8, -.3, z + 4)
    quader("Starterstand", ROT, -2, 2, y - 1.8, y + .8, z + 4, z + 4.2)
    for a in ((-2, 2, y + .7, y + .8), (-2, 2, y - 1.8, y - 1.7), (-2, -1.9, y - 1.8, y + .8), (1.9, 2, y - 1.8, y + .8)):
        quader("Starterstand", WEISS, *a, z + 4.2, z + 5.3)


def baue():
    S = linie(0, OVAL_LAENGE)
    aus = lambda s: -innen(s)
    UMFELD.boden((.36, .50, .27))
    band("Oval", (.27, .28, .30), [quer(s, innen(s), 0) for s in S], [quer(s, aus(s), aussen_hoehe(s)) for s in S])
    band("Apron", (.40, .41, .43), [quer(s, innen(s) + APRON, 0) for s in S], [quer(s, innen(s), 0) for s in S])
    # Mauer: Innenseite, Krone, Rückseite, dann Böschung; hinter der Schutzwand rückt sie nach außen
    M = UMFELD.sicherheit; ab = lambda s: aus(s) - M.rueck(s)
    for T in M.mauerstuecke():
        m0 = [quer(s, ab(s), aussen_hoehe(s)) for s in T]
        m1 = [quer(s, ab(s), aussen_hoehe(s) + MAUER_HOEHE) for s in T]
        m2 = [quer(s, ab(s) - MAUER_DICKE, aussen_hoehe(s) + MAUER_HOEHE) for s in T]
        m3 = [quer(s, ab(s) - MAUER_DICKE, aussen_hoehe(s)) for s in T]
        for n, a, b in (("Mauer innen", m0, m1), ("Mauer Krone", m1, m2), ("Mauer aussen", m2, m3)): M.zug(n, (.93, .93, .91), a, b)
    band("Mauerfuss", (.55, .56, .57), [quer(s, aus(s), aussen_hoehe(s)) for s in S], [quer(s, ab(s) - MAUER_DICKE, aussen_hoehe(s)) for s in S])
    band("Boeschung", (.42, .56, .31), [quer(s, ab(s) - MAUER_DICKE, aussen_hoehe(s)) for s in S], [quer(s, ab(s) - MAUER_DICKE - 2 * aussen_hoehe(s) - 1, -.3) for s in S])
    # Boxengasse
    P = linie(BOX_EIN, BOX_AUS)
    band("Boxengasse", (.55, .56, .58), [quer(s, box_d(s) + box_b(s) / 2, .03) for s in P], [quer(s, box_d(s) - box_b(s) / 2, .03) for s in P])
    boxenanlage()
    UMFELD.baue()
    # Infield
    li, re = raender(INF, INFIELD_BREITE)
    h = lambda q, u: (q[0], q[1], hoehe(*q) + u)
    band("Infield-Kurs", (.33, .34, .37), [h(q, .06) for q in li], [h(q, .06) for q in re])
    for seite, breite in ((li, 1), (re, -1)):
        a, b = raender(INF, INFIELD_BREITE - .5)
        x = a if breite > 0 else b
        band("Randlinie Infield", (.95, .95, .95), [h(q, .10) for q in seite], [h(q, .10) for q in x])
    # Linien auf dem Oval
    for d in (.97, -.97):
        def q(s, k): return quer(s, innen(s) * k, (1 - k) / 2 * aussen_hoehe(s) + .05)
        band("Randlinie Oval", (.95, .95, .95) if d < 0 else (1, .82, .1), [q(s, d) for s in S], [q(s, d - .02) for s in S])
    for s in (0,):
        band("Ziellinie", (1, 1, 1), [quer(s - .6, innen(s), .06), quer(s + .6, innen(s), .06)],
             [quer(s - .6, aus(s), aussen_hoehe(s) + .06), quer(s + .6, aus(s), aussen_hoehe(s) + .06)])
    UMFELD.versorgung.baue()        # spät, damit alles Vorhandene als belegt gilt
    UMFELD.ergaenzung.baue()        # zuletzt, prüft auch gegen die Versorgung


def box_start():
    return (BOX_VON + BOX_BIS - BOX_PLAETZE * PLATZ_S) / 2


def box_daten():
    """Maße der Boxengasse für Boxenstopps und Pace Car in der Ansicht."""
    return dict(ein=BOX_EIN, von=BOX_VON, bis=BOX_BIS, aus=BOX_AUS, mitte=BOX_ABSTAND, rand=round(B2 + APRON / 2, 3), start=round(box_start(), 3),
                platz=round(PLATZ_S, 4), stand=round(mauer_d() - STAND_TIEFE / 2 - .1, 3), pace=BOX_BIS - 2)


def raender(p, breite):
    li, re = [], []
    for i, (x, y) in enumerate(p):
        a, b = p[max(i - 1, 0)], p[min(i + 1, len(p) - 1)]
        n = math.dist(a, b); nx, ny = -(b[1] - a[1]) / n, (b[0] - a[0]) / n
        li.append((x + nx * breite / 2, y + ny * breite / 2)); re.append((x - nx * breite / 2, y - ny * breite / 2))
    return li, re


def glb():
    bin_, views, accs, meshes, nodes, mats, farben = bytearray(), [], [], [], [], [], {}
    for name, farbe, p, d in TEILE:
        if farbe not in farben:
            farben[farbe] = len(mats)
            lin = [round(c ** 2.2, 4) for c in farbe]
            mats.append(dict(doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=lin[:3] + [farbe[3] if len(farbe) > 3 else 1], metallicFactor=0, roughnessFactor=.95), **(dict(alphaMode="BLEND") if len(farbe) > 3 else {})))
        g = [(x, z, -y) for x, y, z in p]            # glTF: y zeigt nach oben
        o = len(bin_); bin_ += b"".join(struct.pack("<3f", *q) for q in g)
        views.append(dict(buffer=0, byteOffset=o, byteLength=len(bin_) - o, target=34962))
        r = [struct.unpack("<3f", struct.pack("<3f", *q)) for q in g]
        accs.append(dict(bufferView=len(views) - 1, componentType=5126, count=len(p), type="VEC3",
                         min=[min(q[k] for q in r) for k in range(3)], max=[max(q[k] for q in r) for k in range(3)]))
        o = len(bin_); bin_ += b"".join(struct.pack("<3I", *t) for t in d)
        views.append(dict(buffer=0, byteOffset=o, byteLength=len(bin_) - o, target=34963))
        accs.append(dict(bufferView=len(views) - 1, componentType=5125, count=3 * len(d), type="SCALAR"))
        meshes.append(dict(name=name, primitives=[dict(attributes=dict(POSITION=len(accs) - 2), indices=len(accs) - 1, material=farben[farbe])]))
        nodes.append(dict(name=name, mesh=len(meshes) - 1))
    j = json.dumps(dict(asset=dict(version="2.0", generator="rennstrecke.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))],
                        nodes=nodes, meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))]),
                   separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_)


# ---------------------------------------------------------------- Lageplan
def svg():
    f = lambda p: " ".join(f"{x:.1f},{-y:.1f}" for x, y, *_ in p)
    S = linie(0, OVAL_LAENGE, 4)
    ring = lambda d: [quer(s, d(s)) for s in S]
    P = linie(BOX_EIN, BOX_AUS, 4)
    box = [quer(s, box_d(s) + box_b(s) / 2) for s in P] + [quer(s, box_d(s) - box_b(s) / 2) for s in reversed(P)]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-600 -345 1200 790" font-family="Helvetica,Arial,sans-serif">',
         '<title>Lageplan Rennstrecke, 1 Einheit = 1 m</title><rect x="-600" y="-345" width="1200" height="790" fill="#e9f0e2"/>',
         f'<polygon points="{f(ring(lambda s: -innen(s) - MAUER_DICKE))}" fill="#222"/>',
         f'<polygon points="{f(ring(lambda s: -innen(s)))}" fill="#55585e"/>',
         f'<polygon points="{f(ring(innen))}" fill="#9a9da3"/>',
         f'<polygon points="{f(ring(lambda s: innen(s) + APRON))}" fill="#cfe0bf"/>',
         f'<polygon points="{f(box)}" fill="#b9bcc2" stroke="#777" stroke-width=".6"/>',
         *bauten_svg(f), *UMFELD.svg(f),
         f'<polyline points="{f(INF)}" fill="none" stroke="#fff" stroke-width="{INFIELD_BREITE + 1.6}"/>',
         f'<polyline points="{f(INF)}" fill="none" stroke="#c8372d" stroke-width="{INFIELD_BREITE}"/>']
    o += UMFELD.bruecken_svg() + UMFELD.sicherheit.svg_oben(f) + UMFELD.versorgung.svg_lage()
    a, b = quer(0, innen(0) + APRON), quer(0, -innen(0) - 8)
    o.append(f'<line x1="{a[0]:.1f}" y1="{-a[1]:.1f}" x2="{b[0]:.1f}" y2="{-b[1]:.1f}" stroke="#fff" stroke-width="3"/>')
    def text(x, y, t, g=15, farbe="#1d2126", fett=""):
        o.append(f'<text x="{x:.0f}" y="{-y:.0f}" font-size="{g}" fill="{farbe}" text-anchor="middle" {fett}>{t}</text>')
    b = 'font-weight="700"'
    s1, s2 = A + UEBERGANG, A + UEBERGANG + C
    for n, s in ((1, s1 + C * .22), (2, s1 + C * .78), (3, -s1 - C * .78), (4, -s1 - C * .22)):
        x, y, _ = quer(s, -34); text(x, y - 6, f"T{n}", 20, fett=b)
    text(0, quer(0, -30)[1] - 24, "Haupttribüne", 17, "#fff", b); text(0, quer(0, -30)[1] - 66, "Start/Ziel in der Mitte, Fahrtrichtung →", 15, fett=b)
    text(190, YG + 34, "← Gegengerade", 15, fett=b); text(0, YG + 35, "Tribüne", 13, "#fff", b); text(-20, 184, "Fanbereich", 13, fett=b)
    x, y, _ = UMFELD.p(UMFELD.s_t3, 60, 0); text(x - 25, y + 14, "Terrasse", 15, fett=b); x, y, _ = UMFELD.tunnel_achse[0]; text(x - 14, y - 22, "Tunnel", 15, fett=b)
    text(-411, 84, "Betriebshof", 13, fett=b)
    for k in KURVEN:
        (sx, sy), (mx, my) = k["scheitel"], k["mitte"]
        r = math.dist((sx, sy), (mx, my)); q = 21 / r
        x, y = sx + (sx - mx) * q, sy + (sy - my) * q
        if k["nr"] == 1: x, y = sx - 23, sy + 6
        if k["nr"] == len(INFIELD): x, y = sx - 26, sy - 20
        if k["nr"] in (len(INFIELD) + 1, len(INFIELD) + 4): y = YG + 24
        text(x, y - 5, str(k["nr"]), 15, "#a3231a", b)
    text(0, -368, "Rot: Infield-Kurs mit Kurvennummern, rote Balken: Videowände. Gelbe Punkte: Lichtmasten. Braun: Wohnmobile. Norden ist oben.", 14)
    text(60, -390, "Beige: Kiesbetten. Schwarze Linien: Leitplanken. Orange: Marshallposten. Grüne Punkte: Lichttafeln am Fangzaun. Grün: Schutzwand. Gelbe Kästen: Rettungstore.", 14)
    text(60, -412, "Violett: Kameratürme (Quadrate) und Kamerakräne (Dreiecke).", 14)
    o.append('<path d="M-580 406v8h100v-8" fill="none" stroke="#1d2126" stroke-width="2"/>'); text(-530, -402, "100 m", 14)
    return "\n".join(o + ["</svg>\n"])


def bauten_svg(f):
    s0 = box_start(); W = linie(s0, s0 + BOX_PLAETZE * PLATZ_S); H = hof_s(); m = mauer_d()
    flaeche = lambda a, b, farbe: f'<polygon points="{f(a + b[::-1])}" fill="{farbe}"/>'
    d3 = m + BOXENMAUER_DICKE + CREW_STREIFEN
    u0, u1, v0, v1 = HOF_ZUSATZ
    o = [flaeche([(quer(s, hof_d(s))[0], HOF_NORD) for s in H], [quer(s, hof_d(s)) for s in H], "#d5d6d8"),
         f'<rect x="{u0}" y="{-v1}" width="{u1 - u0}" height="{v1 - v0 + .5}" fill="#d5d6d8"/>',
         flaeche([quer(s, m) for s in W], [quer(s, d3) for s in W], "#e9e6dd"),
         flaeche([quer(s, m - STAND_TIEFE) for s in W], [quer(s, m) for s in W], "#f3f1ea")]
    for i in range(BOX_PLAETZE + 1):
        a, b = quer(s0 + i * PLATZ_S, m - STAND_TIEFE), quer(s0 + i * PLATZ_S, m)
        o.append(f'<path d="M{a[0]:.1f} {-a[1]:.1f}L{b[0]:.1f} {-b[1]:.1f}" stroke="#666" stroke-width=".35"/>')
    o.append(f'<polyline points="{f([quer(s, m + BOXENMAUER_DICKE / 2) for s in W])}" fill="none" stroke="#1d2126" stroke-width="1"/>')
    o.append(f'<rect x="-210" y="69" width="{TRUCKS * 4.4 - 1.8:.1f}" height="21" fill="#a9adb3"/>')
    for x, y, n in RAHMEN_REIHEN:
        for i in range(n):
            a = x + i * RAHMEN_PLATZ[0]
            o.append(f'<path d="M{a + .6:.1f} {-y - 9}h2.6v18h-2.6z" fill="#a9adb3"/><path d="M{a + 3.6:.1f} {-y - 5}h8v14h-8z" fill="#e2a93b"/>')
    x, y, n = WOHNMOBILE
    o += [f'<path d="M{x + 8 * i + 1} {-y - 6}h2.6v12h-2.6z" fill="#8a7d6b"/>' for i in range(n)]
    x, y, n = HOSPITALITY_ZELTE
    o += [f'<path d="M{x + 24 * i - 10} {-y - 7.5}h20v15h-20z" fill="#e2a93b"/>' for i in range(n)]
    for name, cx, cy, l, b, _ in BAUTEN:
        farbe = "#c8372d" if name in ("Victory Lane", "Anzeigeturm", "Videowand") else "#f3f1ea" if name.startswith("Hub") else "#3c5a78"
        o.append(f'<rect x="{cx - l / 2:.1f}" y="{-cy - b / 2:.1f}" width="{l}" height="{b}" fill="{farbe}"/>')
    return o


def boxenplan():
    """Ausschnitt der Boxenanlage mit Nummern; 1 Einheit = 1 m."""
    voll = svg().split("\n")
    kopf = next(i for i, z in enumerate(voll) if z.startswith("<title>"))
    ende = next(i for i, z in enumerate(voll) if z.startswith("<text"))
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-345 10 570 316" font-family="Helvetica,Arial,sans-serif">',
         voll[kopf].replace("Lageplan Rennstrecke", "Boxenplan")] + voll[kopf + 1:ende]
    def text(x, y, t, g=7, farbe="#1d2126", mehr='text-anchor="middle"'):
        o.append(f'<text x="{x:.1f}" y="{-y:.1f}" font-size="{g}" fill="{farbe}" {mehr}>{t}</text>')
    for i, (name, cx, cy, l, b, _) in enumerate(BAUTEN, 1):
        if name == "Anzeigeturm": text(cx + 7, cy - 2.5, str(i), 8, mehr='text-anchor="middle" font-weight="700"')
        elif name == "Videowand": text(cx - l / 2 - 8, cy - 3, str(i), 8, mehr='text-anchor="middle" font-weight="700"')
        elif name.startswith("Sanit"): text(cx, cy - 2, str(i), 5.5, "#fff", 'text-anchor="middle" font-weight="700"')
        else: text(cx, cy - 3, str(i), 9, "#1d2126" if name.startswith("Hub") else "#fff", 'text-anchor="middle" font-weight="700"')
    text(-210 + TRUCKS * 2.2, -82, "Transporter", 7)
    text(-272, -63.5 - 28.3, "Fahrerlager der Rahmenserien", 6)
    text(WOHNMOBILE[0] + 80, WOHNMOBILE[1] + 9, "Wohnmobile der Fahrer", 6)
    text(134, -60, "Hospitality-Zelte", 6)
    x, y, w = oval(-150); g = math.degrees(-w)
    for d, t, farbe in ((BOX_ABSTAND - 4.5, "Boxengasse", "#1d2126"), (-2.5, "Zielgerade →", "#fff")):
        a, b, _ = quer(-150, d)
        o.append(f'<text transform="translate({a:.1f} {-b:.1f}) rotate({g:.1f})" font-size="7" fill="{farbe}" text-anchor="middle">{t}</text>')
    a = quer(0, -20); text(0, a[1], "Start/Ziel", 7)
    o.append(f'<path d="M0 {-quer(0, innen(0) + APRON)[1]:.1f}V46" stroke="#c8372d" stroke-width=".7" stroke-dasharray="4 3" fill="none"/>')
    o.append(f'<rect x="-345" y="272" width="570" height="54" fill="#fff"/>')
    for i, b in enumerate(BAUTEN):
        text(-337 + (i % 5) * 113, -(283 + i // 5 * 12), f"<tspan font-weight='700'>{i + 1}</tspan> {b[0]}", 7, mehr="")
    return "\n".join(o + ["</svg>\n"])


# ---------------------------------------------------------------- Messen
def lies_glb(pfad):
    d = pfad.read_bytes(); n = struct.unpack_from("<I", d, 12)[0]; j = json.loads(d[20:20 + n]); b0 = 28 + n
    teile = {}
    for m in j["meshes"]:
        a = j["accessors"][m["primitives"][0]["attributes"]["POSITION"]]; o = b0 + j["bufferViews"][a["bufferView"]]["byteOffset"]
        teile.setdefault(m["name"], [(x, -z, y) for x, y, z in struct.iter_unpack("<3f", d[o:o + 12 * a["count"]])])
    return teile


def messen():
    """Misst am fertigen 3D-Modell, nicht an den Eingaben."""
    t = lies_glb(HIER / "Rennstrecke.glb")
    mitte = lambda p: [tuple((a + b) / 2 for a, b in zip(p[i], p[i + 1])) for i in range(0, len(p), 2)]
    ov, inf = t["Oval"], mitte(t["Infield-Kurs"])
    mo = mitte(ov); L = laenge(mo)
    paare = [(ov[i], ov[i + 1]) for i in range(0, len(ov), 2)]
    grad = [math.degrees(math.atan2(b[2] - a[2], math.dist(a[:2], b[:2]))) for a, b in paare]
    breit = [math.dist(a, b) for a, b in paare]
    xs, ys = [p[0] for p in t["Mauer aussen"]], [p[1] for p in t["Mauer aussen"]]
    li = laenge(inf)
    # Abstände des Infield-Kurses, ohne Aus- und Einfahrt
    kum = [0.0]
    for a, b in zip(inf, inf[1:]): kum.append(kum[-1] + math.dist(a[:2], b[:2]))
    selbst = min(math.dist(inf[i][:2], inf[k][:2]) for i in range(0, len(inf), 2) for k in range(i, len(inf), 2) if kum[k] - kum[i] > 180) - INFIELD_BREITE
    k10 = KURVEN[len(INFIELD) - 2]["scheitel"]
    ende = min(range(len(inf)), key=lambda i: math.dist(inf[i][:2], k10))
    kern = [p for p, s in zip(inf[:ende], kum) if s > 70]
    tief = min(p[1] for p in inf[ende:] if BUS_X - 2 * BUS_LAENGE < p[0] < BUS_X)
    gruen = YG - tief - innen(OVAL_LAENGE / 2) - APRON - INFIELD_BREITE / 2
    apron = min(lage(*p[:2])[1] - innen(lage(*p[:2])[0]) for p in kern) - APRON - INFIELD_BREITE / 2
    bx = mitte(t["Boxengasse"])
    gasse = min(math.dist(p[:2], q[:2]) for p in kern for q in bx) - (INFIELD_BREITE + BOX_BREITE) / 2
    # Bauten: kleinster Abstand untereinander, zum Infield-Kurs und zum Crew-Streifen
    um = {n: (min(p[0] for p in t[n]), max(p[0] for p in t[n]), min(p[1] for p in t[n]), max(p[1] for p in t[n])) for n in [b[0] for b in BAUTEN] + ["Transporter", "Rahmenserien", "Wohnmobile", "Hospitality-Zelte"]}
    spalt = lambda a, b: math.hypot(max(a[0] - b[1], b[0] - a[1], 0), max(a[2] - b[3], b[2] - a[3], 0))
    u = list(um.values())
    bau = min(spalt(a, b) for i, a in enumerate(u) for b in u[i + 1:])
    punkt = lambda p, w: spalt((p[0], p[0], p[1], p[1]), w)
    kurs = min(punkt(p, w) for p in inf for w in u + [(HOF_WEST, HOF_OST, -150, HOF_NORD), HOF_ZUSATZ]) - INFIELD_BREITE / 2
    crew = min(punkt(p, w) for p in t["Crew-Streifen"][::2] for w in u)
    vw = t["Videowand"]; zl = t["Ziellinie"]; sf = min(q[0] for q in zl), max(q[0] for q in zl)
    vx = (min(q[0] for q in vw) + max(q[0] for q in vw)) / 2
    lager = min(math.dist(p[:2], q[:2]) for p in t["Rahmenserien"][::3] + t["Anzeigeturm"] for q in t["Boxengasse"][::2])
    return {
        "Oval, Mittellinie (m)": L, "Oval, Mittellinie (Meilen)": L / MEILE,
        "Lücke beim Schluss des Ovals (m)": math.dist(mo[0], mo[-1]),
        "Neigung größte (Grad)": max(grad), "Neigung kleinste (Grad)": min(grad),
        "Breite Oval kleinste (m)": min(breit), "Breite Oval größte (m)": max(breit),
        "Außenkante höchste Stelle (m)": max(b[2] for _, b in paare),
        "Ausdehnung Ost-West bis Mauer (m)": max(xs) - min(xs), "Ausdehnung Nord-Süd bis Mauer (m)": max(ys) - min(ys),
        "Infield-Abschnitt (m)": li, "Infield-Kurs ganze Runde (m)": li + OVAL_ANTEIL, "Infield-Kurs ganze Runde (Meilen)": (li + OVAL_ANTEIL) / MEILE,
        "Zielgerade, flacher Bogen (m)": 2 * A, "Gegengerade (m)": 2 * GEGEN_HALB, "Kurve T1/T2 mit Übergängen (m)": C + 2 * UEBERGANG,
        "Freiraum Infield zu sich selbst (m)": selbst, "Freiraum Infield zum Apron (m)": apron, "Freiraum Infield zur Boxengasse (m)": gasse,
        "Grünstreifen Schikane zum Apron (m)": gruen,
        "Standplätze, Länge der Reihe (m)": laenge(t["Standplaetze"][::2]),
        "Freiraum zwischen Bauten (m)": bau, "Freiraum Bauten zum Infield-Kurs (m)": kurs, "Freiraum Bauten zum Crew-Streifen (m)": crew,
        "Freiraum Rahmenserien/Turm zur Boxengasse (m)": lager,
        "Videowand, Mitte neben der Start-Ziel-Achse (m)": vx - sum(sf) / 2,
        **UMFELD.messen(t, inf, um),
    }


def pruefen():
    m = messen()
    for k, v in m.items(): print(f"{k:42} {v:10.3f}")
    print(f"{'Verlässt / erreicht das Oval bei s (m)':42} {INFIELD_AB:.0f} / {S_ZURUECK:.0f}")
    for k in KURVEN: print(f"  Kurve {k['nr']:2} {k['richtung']:6} R {k['radius']:3} m {k['winkel']:5.0f} Grad")
    fehler = [t for t, ok in (
        ("Oval ist nicht 1,5 Meilen lang", abs(m["Oval, Mittellinie (m)"] - OVAL_LAENGE) < .5),
        ("Oval schließt sich nicht", m["Lücke beim Schluss des Ovals (m)"] < .05),
        ("Neigung stimmt nicht", abs(m["Neigung größte (Grad)"] - NEIGUNG_KURVE) < .05 and abs(m["Neigung kleinste (Grad)"] - NEIGUNG_GERADE) < .05),
        ("Infield-Kurs liegt zu dicht an sich selbst", m["Freiraum Infield zu sich selbst (m)"] >= 20),
        ("Infield-Kurs liegt zu dicht am Oval", m["Freiraum Infield zum Apron (m)"] >= 10),
        ("Bauten stehen zu dicht", m["Freiraum zwischen Bauten (m)"] >= 8),
        ("Bauten oder Hof liegen zu dicht am Infield-Kurs", m["Freiraum Bauten zum Infield-Kurs (m)"] >= 10),
        ("Rahmenserien oder Turm stehen zu dicht an der Boxengasse", m["Freiraum Rahmenserien/Turm zur Boxengasse (m)"] >= 6),
        ("Videowand steht nicht mittig auf Start/Ziel", abs(m["Videowand, Mitte neben der Start-Ziel-Achse (m)"]) < .01),
        ("Zu wenige Zuschauerplätze", 58000 <= m["Zuschauerplätze"] <= 64000),
        ("Camping oder Fanbereich liegt zu dicht am Infield-Kurs", m["Freiraum Camping/Fanbereich zum Infield-Kurs (m)"] >= 10),
        ("Camping liegt zu dicht am Apron", m["Freiraum Camping/Fanbereich zum Apron (m)"] >= 7),
        ("Tribünen stehen zu dicht an der Mauer", m["Freiraum Mauer zu den Tribünen (m)"] >= 12),
        ("Neue Videowände stehen zu dicht", m["Freiraum neue Videowände (m)"] >= 8),
        ("Tunnel ist zu niedrig", m["Tunnel, lichte Höhe (m)"] >= 5),
        ("Brücke ist zu niedrig", m["Brücken, lichte Höhe über dem Kurs (m)"] >= 5),
        ("Zu wenige Parkplätze", m["Stellplätze außen"] >= m["Bedarf bei vollem Haus"]),
        ("Einfahrt dauert zu lange", m["Einfahrt, Stunden bis alle da sind"] <= 4),
        ("Parkplätze liegen zu dicht an der Strecke", m["Abstand Parkplätze zur Mauer (m)"] >= 60),
        ("Eingänge stoßen an die Stände", m["Abstand Eingänge zu den Ständen (m)"] >= 4),
        ("Bauten stehen zu dicht am Crew-Streifen", m["Freiraum Bauten zum Crew-Streifen (m)"] >= 5),
        ("Leitplanke steht zu dicht an der Fahrbahn", m["Leitplanke zur Fahrbahn, kleinster Abstand (m)"] >= 1.9),
        ("Leitplanke steht zu dicht am Apron", m["Leitplanke zum Apron, kleinster Abstand (m)"] >= 5),
        ("Kiesbett reicht zu nah an die Fahrbahn", m["Kiesbett zur Fahrbahn, kleinster Abstand (m)"] >= 1.9),
        ("Marshallposten stehen zu weit auseinander", m["Marshallposten, größter Abstand auf der Runde (m)"] <= 500), ("Marshallposten sehen einander nicht: " + str(UMFELD.sicherheit.verdeckt), not UMFELD.sicherheit.verdeckt), ("Lichttafel steht zu schief", m["Lichttafeln, größter Winkel zum Blick, 60 m davor (°)"] <= 30),
        ("Schutzwand liegt am Beton an", m["Schutzwand, Luft zwischen Stahl und Beton (m)"] >= .5),
        ("Betriebshof steht zu dicht", min(m["Betriebshof zum Apron (m)"], m["Betriebshof zum Infield-Kurs (m)"], m["Betriebshof zum Camping (m)"]) >= 5),
        ("Schikane liegt zu dicht am Apron", m["Grünstreifen Schikane zum Apron (m)"] >= 10),
        ("Infield-Kurs liegt zu dicht an der Boxengasse", m["Freiraum Infield zur Boxengasse (m)"] >= 10)) if not ok]
    fehler += UMFELD.versorgung.fehler() + UMFELD.ergaenzung.fehler()
    print("FEHLER: " + "; ".join(fehler) if fehler else "Alle Prüfungen bestanden.")
    return not fehler


def main():
    global UMFELD
    sys.dont_write_bytecode = True
    import umfeld
    UMFELD = umfeld.Umfeld(sys.modules[__name__])
    baue()                          # auch zum Nachmessen nötig; gemessen wird die gespeicherte Datei
    if "--pruefen" not in sys.argv:
        g = glb()
        (HIER / "Rennstrecke.glb").write_bytes(g)
        (HIER / "Lageplan.svg").write_text(svg(), encoding="utf-8")
        (HIER / "Umgebungsplan.svg").write_text(UMFELD.aussen.svg(), encoding="utf-8")
        (HIER / "Boxenplan.svg").write_text(boxenplan(), encoding="utf-8")
        v = HIER / "ansicht_vorlage.html"
        if v.exists():
            import runde
            f = runde.berechne(sys.modules[__name__]); runde.bericht(f)
            wagen = {n: dict(gaenge=w["gaenge"], auge=w["auge"], masse=w["masse"], kw=w["Infield"]["kw"], luft=w["Infield"]["luft"]) for n, w in runde.WAGEN.items()}
            daten = json.dumps(dict(wagen=wagen, wege={n: {k: x for k, x in a.items() if k[0] != "_"} for n, a in f.items()}, umfeld=UMFELD.daten(), box=box_daten() | dict(sperre=UMFELD.sicherheit.sperre(f["Infield"]["m"], len(f["Infield"]["x"])))), separators=(",", ":"))
            (HIER / "Rennstrecke_3D.html").write_text(v.read_text(encoding="utf-8").replace("@@GLB@@", base64.b64encode(g).decode()).replace("@@FAHRT@@", daten)
                .replace("@@WAGEN@@", "\n".join((HIER / d).read_text(encoding="utf-8") for d in ("schriften.js", "lackierungen.js", "wagen.js"))).replace("@@RENNEN@@", (HIER / "rennen.js").read_text(encoding="utf-8")).replace("@@BOX@@", (HIER / "box.js").read_text(encoding="utf-8")).replace("@@TON@@", (HIER / "ton.js").read_text(encoding="utf-8")).replace("@@SICHER@@", (HIER / "sicherheit.js").read_text(encoding="utf-8")).replace("@@VERSORGUNG@@", (HIER / "versorgung.js").read_text(encoding="utf-8")).replace("@@AUSSEN@@", (HIER / "aussen.js").read_text(encoding="utf-8")).replace("@@UMFELD@@", (HIER / "umfeld.js").read_text(encoding="utf-8")), encoding="utf-8")
    sys.exit(0 if pruefen() else 1)


if __name__ == "__main__":
    main()
