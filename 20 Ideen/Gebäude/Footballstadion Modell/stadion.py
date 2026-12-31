#!/usr/bin/env python3
"""American-Football-Stadion: eine Schüssel ohne Dach, außen ein genauer Kreis, innen dicht am Feld.

Dieses Skript ist die Quelle des Stadions. Es braucht nur Python 3, keine Pakete.
    python3 stadion.py            baut Footballstadion.glb, die zwei Pläne und Footballstadion_3D.html
    python3 stadion.py --pruefen  rechnet Plätze, Abstände und Sichtlinien nach

Einheit Meter. x = längs zum Spielfeld, y = Höhe über dem Rasen, z = quer.
Ein Ort auf der Tribüne ist (f, d): f = Blickrichtung als Winkel um die Schüssel, d = Abstand von der ersten Reihe nach außen.
Die Reihen laufen parallel zur Innenkante, einem Zug aus Kreisbögen. Außen schneidet der Kreis sie ab: An den Längsseiten ist mehr Platz,
dort liegen deshalb mehr Reihen übereinander und der Rand steigt höher als hinter den Endzonen. Geändert wird nur der Block MASSE.
"""
import base64, json, math, pickle, struct, sys
from pathlib import Path
import form, umlaeufe, seitenlinie, untergeschoss, park

HIER = Path(__file__).resolve().parent

# ---------------------------------------------------------------- MASSE
FUSS = 0.3048
FELD = (360 * FUSS, 160 * FUSS)     # NFL-Regel 1: 360 × 160 Fuß mit beiden Endzonen
ABSTAND = (10.7, 12.0)              # Feldrand bis Brüstung: hinter der Mitte der Endzone, an der Mittellinie
RADIEN = (260.0, 60.0, 12.0)        # Bogen an der Längsseite, hinter der Endzone, in der Ecke
MINDEST = 15 * FUSS                 # weißer Rand 6 Fuß, Sperrlinie weitere 6 Fuß, dann 3 Fuß bis zur Wand
BANK = seitenlinie.BANK             # Mannschaftsbänke stehen mindestens 30 Fuß 4 Zoll hinter der Seitenlinie
KREIS = 119.4                       # Radius des Außenrands
REIHE, SITZ = 0.84, 0.50            # Tiefe einer Reihe (drei Auftritte zu 28 cm), Breite eines Sitzes
ERSTE = 0.90                        # Höhe der ersten Reihe über dem Rasen
STUFE_MAX = 0.685                   # drei Stufen zu 22,8 cm; so steil erlaubt es das US-Baurecht, wenn die Sicht es braucht
AUGE, C_ZIEL, C_MIN = 1.20, 0.10, 0.08   # Augenhöhe im Sitzen; so weit sieht man über den Vordermann hinweg (Ziel, Untergrenze)
BAND = (20, 46, 72, 88)             # Zugänge hinter Reihe 20, 46 und 72; die letzte Zahl ist die oberste Reihe. Sie bestimmt, wie stark der Rand schwingt;
                                    # dahinter liegt an den Längsseiten bis zum Kreis eine ebene Terrasse
WEICH = 1.6                         # so sanft geht der steigende Rand in den ebenen über
GANG = 1.20                         # Breite der Treppen
MUND = (2.40, 4)                    # Zugang: Breite, Reihen tief; liegt neben der Treppe
ROLLI = (0.95, 0.50)                # Rollstuhlplatz und Platz der Begleitung daneben
BLOECKE = {"seite": 9, "ecke": (2, 4, 4, 4), "ende": 6}   # Blöcke je Bogen, in der Ecke je Band
HALB = 14                           # Sitze höchstens, wenn eine Reihe nur an einer Seite eine Treppe hat
ROLLI_BAND = (1, 2, 2)              # Rollstuhlreihe am Ende des Bandes: in jedem wievielten Block
BINDER = 72                         # Betonrahmen rundherum
BRUESTUNG = 1.10
AUFGANG = (2.40, 17, 9.3)           # Treppenhaus zwischen zwei Binderachsen: Breite eines Laufs, Stufen je Lauf, Länge
STEIG, AUFTRITT = 0.178, 0.28       # Treppen vom Gelände: Stufe höchstens 7 Zoll, Auftritt 11 Zoll
# Felder zwischen den Binderachsen, 0 = Mitte der Logenseite, 18 und 54 = Mittellinie, 36 = Mitte der Videowand. In jedem ungeraden Feld liegt ein Treppenhaus.
ROLLTREPPEN = (16, 18, 20, 52, 54, 56)
AUFZUEGE = (8, 14, 22, 28, 32, 40, 44, 50, 58, 64)
LOGEN_LIFT, LOGEN_TREPPE = (2, 70), (0, 4, 6, 66, 68)
LOGE = (9.0, 3.65, 4)               # Tiefe des Logenbaus, Höhe eines Geschosses, Geschosse
FLUR = 2.0                          # Flur an der Rückseite der Logen
WAND = 1.8                          # Tiefe der Videowand mit Gerüst
SCHIRM = 2                          # LED-Schirm in der Mitte des Logenbaus: reicht auf jeder Seite bis zur zweiten Treppe neben der Mitte; er teilt die Logen in zwei Hälften
KABINE = (4, 1 / 5, 9.4, 1.0)       # Kommentatoren an der Längsseite z < 0: statt der obersten 4 Reihen, Anteil an der Länge der obersten Reihe, Tiefe, Boden über Reihe 85
TERRASSEN_LIFT = (18, 54)           # Glasaufzüge vom Gelände bis auf die Terrassen
STUETZEN = (32, 44, 56, 68, 80, 91)         # Stützen stehen unter diesen Reihen

# ---------------------------------------------------------------- Grundriss
FX, FZ = FELD[0] / 2, FELD[1] / 2
A, B = FX + ABSTAND[0], FZ + ABSTAND[1]


def bogen():
    """Mittelpunkte der drei Bögen im ersten Viertel und die Winkel, an denen sie ineinander übergehen."""
    rs, re, rc = RADIEN; s, e = (0, B - rs), (A - re, 0); a, b = rs - rc, re - rc
    dx, dz = e[0] - s[0], e[1] - s[1]; D = math.hypot(dx, dz); k = (a * a - b * b + D * D) / (2 * D); h = math.sqrt(a * a - k * k); ux, uz = dx / D, dz / D
    c = next(q for q in ((s[0] + ux * k - uz * h * v, s[1] + uz * k + ux * h * v) for v in (1, -1)) if q[0] > 0 and q[1] > 0)
    return s, e, c, math.atan2(c[1], c[0] - e[0]), math.atan2(c[1] - s[1], c[0])


MS, ME, MC, F1, F2 = bogen(); PI = math.pi
SEGMENTE = [("ende", -F1, F1), ("ecke", F1, F2), ("seite", F2, PI - F2), ("ecke", PI - F2, PI - F1), ("ende", PI - F1, PI + F1), ("ecke", PI + F1, PI + F2), ("seite", PI + F2, 2 * PI - F2), ("ecke", 2 * PI - F2, 2 * PI - F1)]


def teil_von(f):
    """Mittelpunkt und Radius des Bogens beim Winkel f."""
    c, s = math.cos(f), math.sin(f); g = math.atan2(abs(s), abs(c)); (x, z), r = (ME, RADIEN[1]) if g < F1 else (MC, RADIEN[2]) if g < F2 else (MS, RADIEN[0])
    return math.copysign(x, c), math.copysign(z, s) if z >= 0 else -math.copysign(-z, s), r


def P(f, d):
    x, z, r = teil_von(f); return x + (r + d) * math.cos(f), z + (r + d) * math.sin(f)


def radius(f, d): return teil_von(f)[2] + d


def feldabstand(x, z): return math.hypot(max(0, abs(x) - FX), max(0, abs(z) - FZ))


def tief(f, r=KREIS):
    """Tiefe der Tribüne beim Winkel f: von der ersten Reihe bis zum Kreis mit Radius r."""
    if form.OVAL: return form.weg(*P(f, 0), f, r)
    x, z, q = teil_von(f); m = x * math.cos(f) + z * math.sin(f); return -m + math.sqrt(r * r - x * x - z * z + m * m) - q


def bereiche(a, b, d, n=16):
    """Teile von a bis b, in denen die Tribüne mindestens d tief ist."""
    w = [a + (b - a) * i / n for i in range(n + 1)]; o = []; an = None
    def grenze(p, q):
        for _ in range(24):
            m = (p + q) / 2
            if (tief(m) >= d) == (tief(p) >= d): p = m
            else: q = m
        return m
    for i, f in enumerate(w):
        ja = tief(f) >= d
        if ja and an is None: an = f if i == 0 else grenze(w[i - 1], f)
        if not ja and an is not None: o.append((an, grenze(w[i - 1], f))); an = None
    return o + ([(an, b)] if an is not None else [])


def teilen(a, b, d, laenge=3.0):
    """Zwischenpunkte auf dem Bogen von a bis b, eng genug, dass er rund aussieht."""
    n = max(1, math.ceil((b - a) / .085), min(6, math.ceil((b - a) * radius((a + b) / 2, d) / 14))); return [a + (b - a) * i / n for i in range(n + 1)]


ENGSTE = min(feldabstand(*P(2 * PI * i / 7200, 0)) for i in range(7200))


def stufen():
    """Höhe jeder Reihe: Die Stufe wächst so, dass an der engsten Stelle rundherum die Zielsicht auf den Feldrand frei bleibt."""
    h = [ERSTE]
    for i in range(BAND[-1] - 1):
        e, d = h[-1] + AUGE, ENGSTE + .47 + i * REIHE; h.append(h[-1] + min(STUFE_MAX, math.ceil(((e + C_ZIEL) * (d + REIHE) / d - e) * 200) / 200))
    return h


H = stufen()
EBENE = tuple(H[b - 1] for b in BAND[:3])  # die drei Umläufe; der untere liegt auf Höhe des Geländes
GELAENDE = EBENE[0]
K_REIHE = BAND[-1] - KABINE[0]; K_BODEN = H[K_REIHE] + KABINE[3]; K_D = K_REIHE * REIHE + .1
_a, _b = bereiche(PI, 2 * PI, BAND[-1] * REIHE, 400)[0]; SEITENLAENGE = (_b - _a) * (RADIEN[0] + (BAND[-1] - .5) * REIHE)
K_HALB = (FELD[0] / (RADIEN[0] + (BAND[-1] - .5) * REIHE) if form.OVAL else _b - _a) * KABINE[1] / 2; K0, K1 = 1.5 * PI - K_HALB, 1.5 * PI + K_HALB


def ohne_kabine(l, i):
    """Teile einer Reihe ohne das Stück, das die Kommentatoren einnehmen."""
    if i < K_REIHE: return l
    o = []
    for p, q in l: o += [(u, v) for u, v in ((p, min(q, K0)), (max(p, K1), q)) if v - u > 1e-4] if p < K1 and q > K0 else [(p, q)]
    return o


def lauf(d):
    """Höhe der Trittkante in der Tiefe d, stufenlos."""
    i = min(max(d / REIHE, 0), BAND[-1] - 1.001); k = int(i); return H[k] + (H[k + 1] - H[k]) * (i - k)


# ---------------------------------------------------------------- Netze
FARBEN = dict(tritt=(.72, .71, .68), stoss=(.58, .57, .55), treppe=(.86, .84, .78), beton=(.66, .65, .62), rahmen=(.76, .74, .70), wand=(.50, .49, .47), bruestung=(.82, .81, .78), handlauf=(.25, .27, .29), platz=(.63, .62, .58), rolli=(.42, .50, .58),
              metall=(.36, .39, .42), stufen=(.16, .17, .19), glas=(.55, .72, .78), loge=(.62, .47, .33), decke=(.93, .91, .86), led=(.03, .04, .05), rampenlicht=(1, .95, .84), **umlaeufe.FARBEN, **seitenlinie.FARBEN, **untergeschoss.FARBEN, **park.FARBEN)
TEILE = {}


def viereck(farbe, *q):
    p, f = TEILE.setdefault(farbe, ([], [])); n = len(p); p += q; f += [(n, n + 1, n + 2), (n, n + 2, n + 3)]


def streifen(farbe, w, unten, oben):
    """Band entlang der Winkel w zwischen zwei Linien (d, y); eine Linie darf auch eine Funktion des Winkels sein."""
    p, f = TEILE.setdefault(farbe, ([], [])); n = len(p); leer = []
    for a in w:
        q = [l(a) if callable(l) else l for l in (unten, oben)]; leer.append(math.dist(*q) < .002)
        for d, y in q: x, z = P(a, d); p.append((x, y, z))
    for i in range(len(w) - 1):
        if not (leer[i] and leer[i + 1]): k = n + 2 * i; f += [(k, k + 1, k + 3), (k, k + 3, k + 2)]


def stab(farbe, a, b, w, h):
    """Balken von a nach b; w waagerecht, h senkrecht dazu."""
    v = [b[i] - a[i] for i in range(3)]; l = math.hypot(*v); v = [q / l for q in v]; q = (0, 1, 0) if abs(v[1]) < .95 else (1, 0, 0)
    s = [v[1] * q[2] - v[2] * q[1], v[2] * q[0] - v[0] * q[2], v[0] * q[1] - v[1] * q[0]]; m = math.hypot(*s); s = [t / m for t in s]; u = [s[1] * v[2] - s[2] * v[1], s[2] * v[0] - s[0] * v[2], s[0] * v[1] - s[1] * v[0]]
    e = [[tuple(k[t] + s[t] * w / 2 * i + u[t] * h / 2 * j for t in range(3)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k in (a, b)]
    for i in range(4): j = (i + 1) % 4; viereck(farbe, e[0][i], e[0][j], e[1][j], e[1][i])
    viereck(farbe, *e[0]); viereck(farbe, *e[1])


# ---------------------------------------------------------------- Felder zwischen den Binderachsen
def winkel(t):
    """Blickwinkel f, bei dem der Außenrand in Richtung t vom Mittelpunkt aus liegt."""
    a, b = t - 1.2, t + 1.2
    for _ in range(40):
        m = (a + b) / 2; x, z = P(m, tief(m, KREIS + .001))
        if math.remainder(form.richtung(x, z) - t, 2 * PI) < 0: a = m
        else: b = m
    return m


feld = lambda k: 2 * PI * k / BINDER
LOECHER = []            # Öffnungen in den Umläufen: Umlauf, Winkel von, bis, Tiefe innen, außen


def rahmen_ort(m, quer, laengs):
    """Eigenes Achsenkreuz: Ursprung m, u quer, n nach außen."""
    return lambda u, n, y: (m[0] + quer[0] * u + laengs[0] * n, y, m[1] + quer[1] * u + laengs[1] * n)


def am_kreis(k): return form.achse(feld(k))


def loch(ebene, k, r0, r1, halb):
    t = feld(k); q = halb / form.mass(t, r0); LOECHER.append((ebene, winkel(t - q), winkel(t + q), lambda f: tief(f, r0), lambda f: tief(f, r1)))


def quader(farbe, o, u0, u1, n0, n1, y0, y1):
    e = lambda y: [o(u0, n0, y), o(u1, n0, y), o(u1, n1, y), o(u0, n1, y)]; a, b = e(y0), e(y1); viereck(farbe, *a); viereck(farbe, *b)
    for i in range(4): j = (i + 1) % 4; viereck(farbe, a[i], a[j], b[j], b[i])


def treppenhaus(o, r1, breite, stufen, laenge, ziele, offen=lambda y: (1, 0), start=None):
    """Zweiläufige Treppe vom Gelände bis zu den Zielhöhen. Hinauf nach +u außen, zurück innen; offen sagt je Zielhöhe, ob man nach innen und nach außen aussteigt."""
    r0 = r1 - 2 * breite - .2; bahn = {1: (r1 - breite, r1), -1: (r0, r0 + breite)}; L = laenge / 2; y, s, masse = GELAENDE if start is None else start, 1, []
    def brust(n, a, b): viereck("bruestung", o(a[0], n, a[1] - .3), o(b[0], n, b[1] - .3), o(b[0], n, b[1] + 1), o(a[0], n, a[1] + 1))
    for nr, ziel in enumerate(ziele):
        n = math.ceil((ziel - y) / STEIG / stufen); alle = math.ceil((ziel - y) / STEIG); h = (ziel - y) / alle; rest = alle
        for i in range(n):
            m = math.ceil(rest / (n - i)); rest -= m; n0, n1 = bahn[s]; u = -s * (m - 1) * AUFTRITT / 2; start = u
            for j in range(m):
                viereck("stoss", o(u, n0, y), o(u, n1, y), o(u, n1, y + h), o(u, n0, y + h)); y += h
                if j < m - 1: viereck("treppe", o(u, n0, y), o(u, n1, y), o(u + s * AUFTRITT, n1, y), o(u + s * AUFTRITT, n0, y)); u += s * AUFTRITT
            a, b = (start, y - m * h), (u, y); viereck("wand", *(o(p, q, w - .3) for p, q, w in ((a[0], n0, a[1]), (a[0], n1, a[1]), (b[0], n1, b[1]), (b[0], n0, b[1]))))
            for q in (n0, n1): brust(q, a, b)
            aus = i == n - 1; masse.append((m, h, L - abs(u))); ende = aus and nr == len(ziele) - 1
            e = [o(u, r0, 0), o(s * L, r0, 0), o(s * L, r1, 0), o(u, r1, 0)]
            for d, c in ((0, "platz"), (-.3, "wand")): viereck(c, *((p[0], y + d, p[2]) for p in e))
            viereck("bruestung", o(s * L, r0, y - .3), o(s * L, r1, y - .3), o(s * L, r1, y + 1.1), o(s * L, r0, y + 1.1)); innen, aussen = offen(ziel) if aus else (0, 0)
            if not innen: brust(r0, (u, y), (s * L, y))
            if not aussen: brust(r1, (u, y), (s * L, y))
            if aus:                                 # Geländer am Umlauf neben dem Ausstieg; ganz oben auch zum freien Auge hin
                for q in (r0, r1): brust(q, (u, y), (-s * L, y))
                viereck("bruestung", o(-s * L, r0, y - .3), o(-s * L, r1, y - .3), o(-s * L, r1, y + 1.1), o(-s * L, r0, y + 1.1))
                if ende: viereck("bruestung", o(u, *(p := bahn[-s])[:1], y - .3), o(u, p[1], y - .3), o(u, p[1], y + 1.1), o(u, p[0], y + 1.1))
            s = -s
    return masse


def rolltreppe(f, d0, y0, y1, ebene):
    """Bank mit drei Rolltreppen quer zur Tribüne, 30 Grad steil, mit ebenem Ein- und Ausstieg. Gibt die Tiefe des Ausstiegs zurück."""
    o = rahmen_ort(P(f, 0), (-math.sin(f), math.cos(f)), (math.cos(f), math.sin(f))); d1, d2 = d0 + 1.4, d0 + 1.4 + (y1 - y0) / math.tan(PI / 6); d3 = d2 + 1.4
    zug = [(d0, y0), (d1, y0), (d2, y1), (d3, y1)]
    for q in (-1.9, 0, 1.9):
        for (a, ya), (b, yb) in zip(zug, zug[1:]):
            viereck("stufen", o(q - .5, a, ya + .02), o(q + .5, a, ya + .02), o(q + .5, b, yb + .02), o(q - .5, b, yb + .02))
            for w in (-.62, .62): viereck("metall", o(q + w, a, ya - .9 * (a >= d1)), o(q + w, b, yb - .9 * (b < d3)), o(q + w, b, yb + .95), o(q + w, a, ya + .95)); stab("handlauf", o(q + w, a, ya + 1), o(q + w, b, yb + 1), .1, .08)
            if a == d1: viereck("metall", o(q - .62, a, ya - .9), o(q + .62, a, ya - .9), o(q + .62, b, yb - .9), o(q - .62, b, yb - .9))
    # Öffnung im Umlauf mit Geländer, so lang, bis unter der Decke 2,3 m frei sind
    ein = d2 - 2.9 / math.tan(PI / 6); q = 2.9 / radius(f, d2); LOECHER.append((ebene, f - q, f + q, lambda _: ein, lambda _: d2 + .1))
    for u in (-2.9, 2.9): viereck("bruestung", o(u, ein, y1 - .5), o(u, d2, y1 - .5), o(u, d2, y1 + 1.1), o(u, ein, y1 + 1.1))
    viereck("bruestung", o(-2.9, ein, y1 - .5), o(2.9, ein, y1 - .5), o(2.9, ein, y1 + 1.1), o(-2.9, ein, y1 + 1.1)); return d3


ZWEI = lambda f: tief(f) >= (BAND[2] + MUND[1]) * REIHE + 7          # hier liegt auch der obere Umlauf
AUFGAENGE = []
TREPPE_R = KREIS + 5.5  # Außenkante der Treppenhäuser


def aufgaenge():
    """Alle Wege vom Gelände auf die Umläufe und in den Logenbau."""
    b, st, L = AUFGANG; r1 = KREIS + 2.4; z = EBENE[1:]
    for k in range(1, BINDER, 2):                       # hinter den Endzonen liegt innen vom oberen Umlauf die Rückwand der Logen und der Videowand
        breit = ZWEI(winkel(feld(k - .5))) and ZWEI(winkel(feld(k + .5))); m = treppenhaus(am_kreis(k), TREPPE_R, b, st, L, z, lambda y: (y < EBENE[2] - 1 or breit, 1)); AUFGAENGE.append(("treppe", k, 2, m))
        for e in (1, 2): loch(e, k, TREPPE_R - 2 * b - .2, TREPPE_R, L / 2)
    for k in AUFZUEGE: auf(am_kreis(k), (-1.35, 1.35), KREIS + .5, KREIS + 3.1, z[-1] + 3.4, z, z); AUFGAENGE.append(("lift", k, 2, 2))      # zwei Kabinen, Türen nach außen
    for k in ROLLTREPPEN:
        f = winkel(feld(k)); d = rolltreppe(f, 28, GELAENDE, EBENE[1], 1); e = rolltreppe(f, 42.6 if form.OVAL else 47, EBENE[1], EBENE[2], 2); AUFGAENGE.append(("rolltreppe", k, 2, (d, e, tief(f, KREIS + (5.4 if form.OVAL else 2.6)))))
    if form.OVAL: r = KREIS + 1.75; auf(am_kreis(54), (-1.35, 1.35), r, r + 2, TOP - .3, (*EBENE[1:], K_BODEN), EBENE[1:]); AUFGAENGE.append(("kabinenlift", 54, 3, 2))      # im Oval enden die Reihen am Rand; der Aufzug fährt direkt in den Riegel der Kommentatoren
    for k in () if form.OVAL else TERRASSEN_LIFT:       # Türen durch die Brüstung auf die Terrasse
        for u in (-1.35, 1.35): o = am_kreis(k); viereck("metall", *(o(u + a, KREIS - .05, H[-1] + h) for a, h in ((-.6, 0), (.6, 0), (.6, 2.1), (-.6, 2.1))))
        auf(am_kreis(k), (-1.35, 1.35), KREIS + .4, r1, TOP - .3, (*EBENE[1:], H[-1]), EBENE[1:]); AUFGAENGE.append(("terrassenlift", k, 3, 2))
    # Logenbau: Glasaufzüge und Treppen außen am Rand, noch unter der Kante des Umlaufs
    for k in LOGEN_LIFT: auf(am_kreis(k), (-2.7, 0, 2.7), KREIS + .4, r1, TOP - .3, (*EBENE[1:], *GESCHOSSE), EBENE[1:]); AUFGAENGE.append(("logenlift", k, 4, 3))
    for k in LOGEN_TREPPE:
        z = [y for i, y in enumerate(GESCHOSSE) if abs(math.remainder(feld(k), 2 * PI)) + .05 < LOGEN[i]["halb"]]; m = treppenhaus(am_kreis(k), KREIS + 2.5, .95, 25, 8.9, z); AUFGAENGE.append(("logentreppe", k, len(z), m))
        for e in (1, 2):
            loch(e, k, KREIS + .4, KREIS + 2.52, 4.45); o, y = am_kreis(k), EBENE[e]; viereck("bruestung", o(-4.45, KREIS + 2.52, y - .5), o(4.45, KREIS + 2.52, y - .5), o(4.45, KREIS + 2.52, y + 1.1), o(-4.45, KREIS + 2.52, y + 1.1))
            for u in (-4.45, 4.45): viereck("bruestung", o(u, KREIS + .4, y - .5), o(u, KREIS + 2.52, y - .5), o(u, KREIS + 2.52, y + 1.1), o(u, KREIS + .4, y + 1.1))
    LOECHER.append((1, winkel(-6.4 / 128), winkel(6.4 / 128), lambda f: tief(f, umlaeufe.FASSADE - 6.6), lambda f: tief(f, umlaeufe.FASSADE)))       # Kuppel des Hauptportals


def auf(o, plaetze, n0, n1, oben_, ziele, aussen=()):
    """Gläserne Aufzugschächte mit Kabinen; am Gelände und auf den Höhen in aussen gehen die Türen nach außen, sonst nach innen."""
    for i, u in enumerate(plaetze):
        for a in (-1.25, 1.25):
            for n in (n0 + .08, n1 - .08): stab("metall", o(u + a, n, GELAENDE), o(u + a, n, oben_), .14, .14)
            viereck("glas", o(u + a, n0, GELAENDE), o(u + a, n1, GELAENDE), o(u + a, n1, oben_), o(u + a, n0, oben_))
        viereck("glas", o(u - 1.25, n1, GELAENDE), o(u + 1.25, n1, GELAENDE), o(u + 1.25, n1, oben_), o(u - 1.25, n1, oben_)); quader("metall", o, u - 1.3, u + 1.3, n0, n1, oben_, oben_ + .25)
        y = (GELAENDE, *ziele)[(i * 2 + 1) % (len(ziele) + 1)]; quader("decke", o, u - 1.05, u + 1.05, n0 + .2, n1 - .2, y, y + 2.3)
        for y in (GELAENDE, *ziele): t = n1 + .02 if y == GELAENDE or y in aussen else n0 - .02; viereck("metall", o(u - .6, t, y), o(u + .6, t, y), o(u + .6, t, y + 2.15), o(u - .6, t, y + 2.15))


# ---------------------------------------------------------------- Logenbau und Videowand: zwei Sicheln, die den Rand auf eine Höhe bringen
def sichel_tiefe(f, t):
    """Tiefe der Sichel: volle Tiefe, wo Platz für ein Geschoss ist, an den Spitzen läuft sie aus."""
    return t * math.sin(PI / 2 * min(1, max(0, TOP - oben(f)) / 5))


def sichel(farbe, w, d, y0, y1):
    """Band zwischen zwei Höhen, unten vom geschwungenen Rand abgeschnitten."""
    streifen(farbe, w, lambda f: (d(f), min(TOP, max(y0, oben(f)))), lambda f: (d(f), min(TOP, max(y1, oben(f)))))


def sichelwinkel(mitte):
    n = 124; g = feld(BINDER) * (82 if form.OVAL else 72) / 360; return [winkel(mitte + g * (2 * i / n - 1)) for i in range(n + 1)]


def schirmkante():
    """Halber Öffnungswinkel des Schirms vom Mittelpunkt aus: Seine Kante liegt genau in der Flucht der Treppe darunter."""
    f = sorted(q for q in blockgrenzen(2) if 1e-6 < q < 1)[SCHIRM - 1]; x, z = P(f, tief(f, KREIS - LOGE[0])) if not form.OVAL else P(f, tief(f, KREIS + .001)); return form.richtung(x, z)


def logenort(t, r, y):
    """Ort im Logenbau: im Kreis nach dem Radius, im Oval gleich weit vom Rand der Reihen, der dort weiter innen liegt als die Außenwand."""
    if not form.OVAL: return form.pol(t, r, y)
    f = winkel(t); x, z = P(f, tief(f, r)); return x, y, z


def logenachse(t):
    if not form.OVAL: return form.achse(t)
    x, _, z = logenort(t, KREIS - LOGE[0], 0); (a, _, b), (c, _, d) = logenort(t - .01, KREIS - LOGE[0], 0), logenort(t + .01, KREIS - LOGE[0], 0); l = math.hypot(c - a, d - b); u = ((c - a) / l, (d - b) / l); n = (u[1], -u[0]); k = KREIS - LOGE[0]
    return rahmen_ort((x - n[0] * k, z - n[1] * k), u, n)


logenmass = lambda t, r: math.dist(logenort(t - 1e-3, r, 0), logenort(t + 1e-3, r, 0)) / 2e-3 if form.OVAL else r


def logenbau():
    w = sichelwinkel(0); vorn = lambda f: tief(f, KREIS - sichel_tiefe(f, LOGE[0])); hinten = lambda f: tief(f, KREIS + .4)
    if form.OVAL: streifen("bruestung", w, lambda f: (tief(f) - 2, oben(f) - 3.4), lambda f: (tief(f), oben(f) - 1.7)); streifen("bruestung", w, lambda f: (tief(f), oben(f) - 1.7), lambda f: (tief(f), oben(f)))        # schließt die Lücke hinter der letzten Reihe
    streifen("bruestung", w, lambda f: (vorn(f), TOP), lambda f: (hinten(f), TOP)); streifen("bruestung", w, lambda f: (vorn(f), oben(f)), lambda f: (tief(f), oben(f)))
    polar = logenort
    for nr, y in enumerate(GESCHOSSE):
        o_ = y + LOGE[1] - .45
        sichel("bruestung", w, vorn, y - .45, y + .05); sichel("glas", w, vorn, y + .05, o_); sichel("bruestung", w, hinten, y - .45, y + .9); sichel("glas", w, hinten, y + .9, o_ - .4); sichel("bruestung", w, hinten, o_ - .4, o_)
        halb = LOGEN[nr]["halb"]; n = max(2, round(2 * halb / .02)); ws = [winkel(-halb + 2 * halb * i / n) for i in range(n + 1)]
        streifen("platz", ws, lambda f: (vorn(f) + .05, y), lambda f: (hinten(f) - .05, y)); streifen("decke", ws, lambda f: (vorn(f) + .05, o_), lambda f: (hinten(f) - .05, o_))
        streifen("loge", ws, lambda f: (tief(f, KREIS - FLUR), y), lambda f: (tief(f, KREIS - FLUR), o_))
        for t in LOGEN[nr]["waende"]: r0, r1 = KREIS - LOGE[0] + .15, KREIS - FLUR; viereck("decke", polar(t, r0, y), polar(t, r1, y), polar(t, r1, o_), polar(t, r0, o_))
        for t in (-halb, halb): r0, r1 = KREIS - LOGE[0] + .15, KREIS + .35; viereck("decke", polar(t, r0, y), polar(t, r1, y), polar(t, r1, o_), polar(t, r0, o_))
        for art, a, b in LOGEN[nr]["raeume"]:
            m = (a + b) / 2; o = logenachse(m); breit = (b - a) * logenmass(m, KREIS - 8)
            if art == "neben": continue
            if art in ("loge", "club", "presse"):
                podest(o, breit, y)
                for reihe, (r_, h) in enumerate(((LOGE[0] - .9, 0), (LOGE[0] - 1.7, .85))):
                    k = int((breit - .5) / .58)
                    for i in range(k): t = m + (i - (k - 1) / 2) * .58 / logenmass(m, KREIS - r_); p = polar(t, KREIS - r_, y + h); LOGENSITZE.append((*p, math.atan2(o(0, 1, 0)[2] - o(0, 0, 0)[2], o(0, 1, 0)[0] - o(0, 0, 0)[0]), art))
                if art != "loge": tisch(o, breit, KREIS - LOGE[0] + .32, y + .74) if art == "presse" else None
                if art != "presse": quader("loge", o, -breit / 2 + .5, breit / 2 - .5, KREIS - FLUR - 1.5, KREIS - FLUR - .9, y, y + 1.05)
    # LED-Schirm in der Mitte, über die volle Höhe, mit Rahmen; dahinter liegen Räume ohne Fenster
    h = schirmkante(); ws = [winkel(h * (i / 10 - 1)) for i in range(21)]; v = lambda f: vorn(f) - .3
    streifen("led", ws, lambda f: (v(f) + .2, oben(f)), lambda f: (v(f) + .2, TOP)); streifen("bruestung", ws, lambda f: (v(f), TOP), lambda f: (vorn(f), TOP)); streifen("bruestung", ws, lambda f: (v(f), oben(f)), lambda f: (vorn(f), oben(f)))
    for t in (-h, h): stab("bruestung", polar(t, KREIS - LOGE[0] - .1, oben(winkel(t))), polar(t, KREIS - LOGE[0] - .1, TOP), .5, .5)
    for f in ws: x, z = P(f, v(f)); SCHIRMPUNKTE.append((x, z, oben(f)))
    rippen(0, hinten)


def kabinen():
    """Kommentatoren an der Längsseite: Der Riegel ersetzt die obersten vier Reihen und schließt oben genau mit dem Rand ab."""
    y, decke, d0, d1 = K_BODEN, TOP - .4, K_D, K_D + KABINE[2]; n = 12; w = [K0 + (K1 - K0) * i / n for i in range(n + 1)]; flur = d0 + 4.6; hinten = flur + 1.5
    band = lambda c, d, u, o: streifen(c, w, (d, u), (d, o)); boden = lambda c, a, b, h: streifen(c, w, (a, h), (b, h))
    band("bruestung", d0, H[K_REIHE - 1], y + .05); band("glas", d0, y + .05, decke); band("bruestung", d0, decke, TOP); boden("bruestung", d0, d1, TOP); boden("decke", d0, d1, decke); boden("platz", d0, d1, y); band("bruestung", d1, y, TOP); band("loge", flur, y, decke); band("loge", hinten, y, decke)
    wand = lambda c, f, a, b, u, o: viereck(c, *((P(f, d)[0], h, P(f, d)[1]) for d, h in ((a, u), (b, u), (b, o), (a, o))))
    for f in (K0, K1): wand("bruestung", f, d0, d1, H[K_REIHE - 1], TOP)
    for reihe, (a, b) in ((VORN, (d0 + .1, flur)), (HINTEN, (hinten, d1))):
        alle = sum(b_ for _, b_ in reihe); t = K0
        for art, breit in reihe:
            q = t + (K1 - K0) * breit / alle; m = (t + q) / 2; KABINEN.append((art, t, q)); t = q
            if q < K1 - 1e-6: wand("decke", q, a, b, y, decke)
            if reihe is HINTEN: continue
            R_ = radius(m, d0 + 1.4); l = (q - KABINEN[-1][1]) * R_; o = rahmen_ort(P(m, 0), (-math.sin(m), math.cos(m)), (math.cos(m), math.sin(m))); tisch(o, l, d0 + .15, y + .74); k = int((l - .5) / .85)
            for i in range(k): f = m + (i - (k - 1) / 2) * .85 / R_; x, z = P(f, d0 + 1.0); KABINENSITZE.append((x, y + .15, z, f, art))
    # Türen von der Terrasse, der Boden dahinter liegt gut einen Meter tiefer
    for s_ in () if form.OVAL else (-1, 1):
        o = rahmen_ort(P(1.5 * PI + s_ * K_HALB, 0), (s_, 0), (0, -1)); viereck("metall", *(o(.03, d, h) for d, h in ((d1 - 1.3, H[-1]), (d1 - .3, H[-1]), (d1 - .3, H[-1] + 2.1), (d1 - 1.3, H[-1] + 2.1))))


# Räume im Riegel: Art und Breite, vorn am Glas und hinten ohne Fenster
VORN = (("trainer", 3.4), ("radio", 3.6), ("tv", 8.0), ("radio", 3.6), ("trainer", 3.4))
HINTEN = (("technik", 2.6), ("regie", 5.8), ("lift", 5.6), ("spielleitung", 5.6), ("technik", 2.6)) if form.OVAL else (("technik", 4.5), ("regie", 6.5), ("spielleitung", 6.0), ("technik", 5.0))


def podest(o, breit, y): quader("loge", o, -breit / 2 + .1, breit / 2 - .1, KREIS - LOGE[0] + 1.3, KREIS - LOGE[0] + 2.3, y, y + .85)


def tisch(o, breit, r, y): quader("loge", o, -breit / 2 + .2, breit / 2 - .2, r, r + .45, y - .04, y)


def rippen(mitte, hinten):
    """Senkrechte Rippen in den Binderachsen: außen sehen beide Sicheln gleich aus und führen die Stützen darunter weiter."""
    for k in range(BINDER):
        t = feld(k + .5); f = winkel(t)
        if abs(math.remainder(t - mitte, 2 * PI)) < 1.05 and TOP - oben(f) > 1.2: x, z = P(f, hinten(f)); stab("rahmen", (x, oben(f) - 2.6, z), (x, TOP, z), .7, .5)


def videowand():
    w = sichelwinkel(PI); vorn = lambda f: tief(f, KREIS - sichel_tiefe(f, WAND)); hinten = lambda f: tief(f, KREIS + .4)
    if form.OVAL: streifen("bruestung", w, lambda f: (tief(f) - 2, oben(f) - 3.4), lambda f: (tief(f), oben(f) - 1.7)); streifen("bruestung", w, lambda f: (tief(f), oben(f) - 1.7), lambda f: (tief(f), oben(f)))        # schließt die Lücke hinter der letzten Reihe
    streifen("led", w, lambda f: (vorn(f) + .6, oben(f)), lambda f: (vorn(f) + .6, TOP)); streifen("bruestung", w, lambda f: (vorn(f), TOP), lambda f: (hinten(f), TOP)); streifen("bruestung", w, lambda f: (vorn(f), oben(f)), lambda f: (tief(f), oben(f)))
    for y in GESCHOSSE: o_ = y + LOGE[1] - .45; sichel("bruestung", w, hinten, y - .45, y + .9); sichel("metall", w, hinten, y + .9, o_ - .4); sichel("bruestung", w, hinten, o_ - .4, o_)
    rippen(PI, hinten)
    for f in w: x, z = P(f, vorn(f) - .03); WANDPUNKTE.append((x, z, oben(f)))


WANDPUNKTE, SCHIRMPUNKTE, LOGENSITZE, KABINENSITZE, KABINEN, LOGEN = [], [], [], [], [], []


def belegung():
    """Räume je Geschoss: Winkel von, bis. In der Mitte steht der Schirm, daneben liegen Presse und Club, sonst Logen."""
    for nr, y in enumerate(GESCHOSSE):
        a, b = 0, 1.2                               # so weit reicht das Geschoss: überall volle Tiefe und Rand unter dem Boden
        for _ in range(40): m = (a + b) / 2; f = winkel(m); a, b = (m, b) if oben(f) <= y - .1 and TOP - oben(f) >= 5 else (a, m)
        halb = a; h = schirmkante(); raeume = [("neben", -h, h)]; kern = h
        r = logenmass(h + .05, KREIS - 8)
        for art, breit in PLAN[nr]:
            for s in (-1, 1): raeume.append((art, *sorted((s * kern, s * (kern + breit / r)))))
            kern += breit / r
        k = int((halb - kern) * logenmass((halb + kern) / 2, KREIS - 8) / 5.2); q = (halb - kern) / k
        for s in (-1, 1): raeume += [("loge", *sorted((s * (kern + q * i), s * (kern + q * (i + 1))))) for i in range(k)]
        LOGEN.append(dict(halb=halb, raeume=raeume, waende=sorted({round(x, 5) for _, u, v in raeume for x in (u, v)} - {round(-halb, 5), round(halb, 5)})))


# unterstes Geschoss zuerst: Räume neben dem Schirm auf jeder Seite, Art und Breite; den Rest jedes Geschosses füllen Logen
PLAN = ((), (("presse", 21),), (), (("club", 18),))


# ---------------------------------------------------------------- Tribüne
SITZE, ROLLIS, BLOCKLISTE, MUENDER, HALBE, STUFENLICHT = [], [], [], [], [], []     # Sitze je Block: (x, y, z, Blickwinkel, Reihe)


def blockgrenzen(band):
    g = []
    for name, a, b in SEGMENTE:
        n = BLOECKE[name]; n = n[band] if isinstance(n, tuple) else n; g += [a + (b - a) * k / n for k in range(n)]
    return g + [g[0] + 2 * PI]


def tribuene():
    for band in range(4):
        von, bis = (0, *BAND)[band], BAND[band]; g = blockgrenzen(band)
        for k, (a, b) in enumerate(zip(g, g[1:])):
            sitze = []; m = (a + b) / 2; mund = band > 0 and tief(a) >= (von + MUND[1] + 3) * REIHE and tief(m) >= (von + MUND[1] + 3) * REIHE
            rolli = band < 3 and k % ROLLI_BAND[band] == 0 and all(tief(f) >= (bis + MUND[1] + 3) * REIHE for f in (a, m, b))
            for i in range(von, bis):
                d, y = i * REIHE, H[i]; vor = H[i - 1] if i else 0; r = radius(m, d + .5); fa, fb = a + GANG / 2 / r, b - GANG / 2 / r
                if max(tief(f) for f in (a, m, b)) < d + .05: break
                hinten = lambda f: min(d + REIHE, max(d, tief(f)))
                fs = fa + MUND[0] / r if mund and i < von + MUND[1] else fa
                platz = rolli and i >= bis - 2; yy = H[bis - 1] if platz else y
                for p, q in untergeschoss.ohne_tunnel(ICH, ohne_kabine(bereiche(fs, fb, d + .02), i), i):
                    w = teilen(p, q, d)
                    if not (platz and i == bis - 1): streifen("stoss", w, (d, vor), (d, yy))
                    streifen("rolli" if platz else "tritt", w, (d, yy), lambda f: (hinten(f), yy))
                # Treppe: die Stufe der Reihe und zwei Zwischenstufen
                for q0, q1 in ((a, fa), (fb, b)):
                    if tief((q0 + q1) / 2) < d + .05 or i >= K_REIHE and K0 < (q0 + q1) / 2 < K1: continue
                    s = (y - vor) / 3; streifen("treppe", (q0, q1), (d, y), lambda f: (hinten(f), y)); streifen("stoss", (q0, q1), (d, vor), (d, y))
                    if q0 == a: STUFENLICHT.extend((*(lambda p: (p[0], y - t * s, p[1]))(P(a, d - t * .28)), a) for t in range(3 if i else 1))      # Lichtleiste an jeder Stufenkante
                    if i == 0: continue
                    for t in (1, 2): streifen("treppe", (q0, q1), (d - t * .28, y - t * s), (d - (t - 1) * .28, y - t * s)); streifen("stoss", (q0, q1), (d - t * .28, y - (t + 1) * s), (d - t * .28, y - t * s))
                if platz:
                    if i == bis - 1: continue
                    vorne = fa + (MUND[0] + .3) / r; breite = sum(ROLLI); n = int((fb - vorne) * r / breite)      # vor dem Zugang bleibt Platz
                    for q in range(n):
                        f = vorne + (fb - vorne) / 2 + (q - (n - 1) / 2) * breite / r
                        x, z = P(f - ROLLI[1] / 2 / r, d + .75); ROLLIS.append((x, yy, z, f)); x, z = P(f + ROLLI[0] / 2 / r, d + .75); sitze.append((x, yy, z, f, i))
                    continue
                for p, q in untergeschoss.ohne_tunnel(ICH, ohne_kabine(bereiche(fs, fb, d + REIHE + .15), i), i):
                    links, rechts = p <= fs + 1e-9, q >= fb - 1e-9; n = int((q - p) * r / SITZ + 1e-6)
                    if links and rechts: n = min(n, 2 * HALB); start = (p + q) / 2 - (n - 1) / 2 * SITZ / r
                    elif links: n = min(n, HALB); start = p + SITZ / 2 / r
                    elif rechts: n = min(n, HALB); start = q - (n - .5) * SITZ / r
                    else: continue                      # ohne Treppe kein Platz
                    if n < 2: continue
                    if not (links and rechts): HALBE.append(n)
                    for t in range(n): f = start + t * SITZ / r; x, z = P(f, d + .5); sitze.append((x, y, z, f, i))
            if sitze: SITZE.append(sitze); BLOCKLISTE.append((band, k, m))
            if mund: zugang(a, von)
            # Handlauf in der Mitte der Treppe, alle vier Reihen eine Lücke
            for i in range(von + 1, bis - 3, 4):
                if tief(a) < (i + 4) * REIHE or i + 3 >= K_REIHE and K0 < a < K1: break
                o = lambda t, h: (P(a, t * REIHE + .3)[0], lauf(t * REIHE + .3) + h, P(a, t * REIHE + .3)[1]); stab("handlauf", o(i, .95), o(i + 2.7, .95), .06, .06)
                for t in (i, i + 2.7): stab("handlauf", o(t, -.3), o(t, .95), .05, .05)


def zugang(a, von):
    """Einschnitt neben der Treppe: stufenlos auf Höhe des Umlaufs, mit Wänden und Brüstung."""
    d0, d1, y = von * REIHE, (von + MUND[1]) * REIHE, H[von - 1]; r = radius(a + .001, d0 + 2); f0 = a + GANG / 2 / r; f1 = f0 + MUND[0] / r; MUENDER.append((f0, f1, y))
    streifen("platz", (f0, f1), (d0, y), (d1 + 5, y))
    for f in (f0, f1):
        for i in range(von, von + MUND[1]):
            q = [P(f, i * REIHE), P(f, (i + 1) * REIHE)]; o = H[i] + BRUESTUNG
            viereck("bruestung", (q[0][0], y, q[0][1]), (q[1][0], y, q[1][1]), (q[1][0], o, q[1][1]), (q[0][0], o, q[0][1]))
    i = von + MUND[1]; oben = H[i] + BRUESTUNG; unten = H[i] - .45; a_, b_ = P(f0, d1), P(f1, d1); viereck("bruestung", (a_[0], unten, a_[1]), (b_[0], unten, b_[1]), (b_[0], oben, b_[1]), (a_[0], oben, a_[1]))


def oben(f):
    """Oberkante der Brüstung am Außenrand: folgt den Reihen und läuft weich in die Höhe der Terrasse aus."""
    d = tief(f) - (BAND[-1] - 1) * REIHE; a = H[-1] + d / REIHE * STUFE_MAX if d > 0 else lauf(tief(f)); return H[-1] - WEICH * math.log(math.exp(min(60, (H[-1] - a) / WEICH)) + 1) + 1.3 + WEICH * math.log(2)


TOP = oben(PI / 2)      # Oberkante an den Längsseiten; höher wird nichts
GESCHOSSE = [TOP - .3 - LOGE[1] * (LOGE[2] - i) + .45 for i in range(LOGE[2])]


def platte(k, w, g, aus, y):
    """Umlauf mit Öffnungen für Treppen, Aufzüge und Rolltreppen."""
    l = [(a + v, b + v, i, o) for e, a, b, i, o in LOECHER if e == k for v in (-2 * PI, 0, 2 * PI) if b + v > w[0] and a + v < w[-1]]; c = sorted({*w, *(x for a, b, *_ in l for x in (a, b) if w[0] < x < w[-1])})
    for p, q in zip(c, c[1:]):
        if q - p < 1e-7: continue
        kante = g; teile = []
        for a, b, i, o in sorted((h for h in l if h[0] < (p + q) / 2 < h[1]), key=lambda h: h[2]((p + q) / 2)): teile.append((kante, i)); kante = o
        for i, o in teile + [(kante, aus)]:
            if o((p + q) / 2) - i((p + q) / 2) < .02: continue
            for d, farbe in ((0, "platz"), (-.5, "wand")): streifen(farbe, (p, q), lambda f: (i(f), y + d), lambda f: (o(f), y + d))


def schuessel():
    w = []
    for name, a, b in SEGMENTE: n = math.ceil((b - a) * radius((a + b) / 2, 50) / 4); w += [a + (b - a) * i / n for i in range(n)]
    w.append(w[0] + 2 * PI)
    # Brüstung vorn, massiv, und Wand bis zum Rasen
    tueren = sorted((l(0), r(0)) for l, r in untergeschoss.OEFFNUNG.values()); w0 = sorted([f for f in w if not any(a <= f <= b for a, b in tueren)] + [f for q in tueren for f in q])
    for i in range(len(tueren) + 1):                    # Lücken für die Tunnel
        a, b = tueren[i - 1][1] if i else w0[0], tueren[i][0] if i < len(tueren) else w0[-1]; t = [f for f in w0 if a <= f <= b]
        for d, u, o in ((-.12, 0, ERSTE + .75), (.02, ERSTE, ERSTE + .75)): streifen("bruestung", t, (d, u), (d, o))
        streifen("bruestung", t, (-.12, ERSTE + .75), (.02, ERSTE + .75))
    # Krone auf dem Kreis
    aussen = lambda f: tief(f, KREIS + .4)
    for w_ in ([f for f in w if f < K0] + [K0], [K1] + [f for f in w if f > K1]) if form.OVAL else (w,):
        streifen("bruestung", w_, lambda f: (tief(f), oben(f) - 2.4), lambda f: (tief(f), oben(f))); streifen("bruestung", w_, lambda f: (tief(f), oben(f)), lambda f: (aussen(f), oben(f)))
        streifen("bruestung", w_, lambda f: (aussen(f), oben(f) - 3.2), lambda f: (aussen(f), oben(f))); streifen("handlauf", w_, lambda f: (tief(f, KREIS + .2), oben(f) + .1), lambda f: (tief(f, KREIS + .2), oben(f) + .18))
    # Unterseite der Ränge
    hu = lambda d: lauf(d) - .65
    for i in range(BAND[0] + MUND[1], BAND[-1], 5): u, o = ((lambda f, j=j: (min(j * REIHE, tief(f)), hu(min(j * REIHE, tief(f))))) for j in (i, i + 5)); streifen("wand", w, u, o)
    # Terrasse hinter der obersten Reihe
    e = BAND[-1] * REIHE
    for a, b in ((0, PI), (PI, 2 * PI)):
        for p, q in bereiche(a, b, e + .05, 200):
            schnitte = [p, K0, K1, q] if p < K0 < q else [p, q]
            for u, v in zip(schnitte, schnitte[1:]):
                t = [u, *(f for f in w if u < f < v), v]; c = K_D + KABINE[2] if u == K0 else e
                streifen("platz", t, (c, H[-1]), lambda f: (max(c, tief(f)), H[-1])); streifen("wand", t, (e, H[-1] - .65 - 1.1 * (u == K0)), lambda f: (max(e, tief(f)), H[-1] - .65 - 1.1 * (u == K0)))
    # Umläufe: Decke, Unterseite, Kante; dazu die Rückwand mit den Öffnungen der Zugänge
    for k, y in enumerate(EBENE):
        i = BAND[k] + MUND[1]; g = i * REIHE
        if k:
            aus = lambda f: tief(f, umlaeufe.FASSADE - 1.1); voll = [min(tief(p), tief(q)) >= g + 2 * REIHE for p, q in zip(w, w[1:])]
            for i, (p, q) in enumerate(zip(w, w[1:])):       # wo die Tribüne zu niedrig ist, liegt der obere Umlauf nur zwischen Tribüne und Fassade
                platte(k, [p, q], (lambda f: g) if voll[i] else (lambda f: tief(f, KREIS + .42)), aus, y)
                if voll[i] != voll[i - 1]: a, b_ = P(p, g), P(p, tief(p)); viereck("bruestung", (a[0], y - .5, a[1]), (b_[0], y - .5, b_[1]), (b_[0], y + 1.1, b_[1]), (a[0], y + 1.1, a[1]))
        auf = [(p, q) for p, q, h in MUENDER if abs(h - y) < .01]
        for (p, q), (p2, _) in zip(auf, auf[1:] + [(auf[0][0] + 2 * PI, 0)]):
            for u, o in bereiche(q, p2, g + 2 * REIHE, 40): streifen("wand", teilen(u, o, g), (g, y), (g, hu(g)))
    # Betonrahmen: gleichmäßig auf dem Kreis verteilt
    for k in range(BINDER):
        f = winkel(feld(k + .5)); t = tief(f)
        o = lambda d, y: (P(f, d)[0], y, P(f, d)[1])
        e = [i * REIHE for i in range(BAND[0] + MUND[1], BAND[-1], 10) if i * REIHE < t - 2] + ([BAND[-1] * REIHE] if t > BAND[-1] * REIHE + 2 else []) + [t]
        for c, d in zip(e, e[1:]): stab("rahmen", o(c, hu(c) - .7), o(d, hu(d) - .7), .7, 1.4)
        for i in STUETZEN:
            if i * REIHE < t - 5: stab("rahmen", o(i * REIHE, GELAENDE), o(i * REIHE, hu(i * REIHE) - 1.2), .9, .9)
        stab("rahmen", o(t + 2.0, GELAENDE), o(t + .3, oben(f) - 2.6), .9, 1.6)
        if tief(f, KREIS + .4) > t + 4: a = tief(f, KREIS + .4); stab("rahmen", o(a + 1.6, GELAENDE), o(a - .1, oben(f) - 2.6), .9, 1.6)        # Oval: zweite Stützenreihe unter der Außenwand
        for q, y in enumerate(EBENE):
            g = (BAND[q] + MUND[1]) * REIHE
            if q and t >= g + 2 * REIHE: stab("rahmen", o(g + .3, y - .9), o(t + 2.4, y - .9), .6, .8)


# ---------------------------------------------------------------- Ausgabe
def glb():
    bin_, views, accs, meshes, nodes, mats = bytearray(), [], [], [], [], []
    for nr, (farbe, (p, d)) in enumerate(TEILE.items()):
        mats.append(dict(name=farbe, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[round(c ** 2.2, 4) for c in FARBEN[farbe]] + [1], metallicFactor=0, roughnessFactor=.9)))
        r = [tuple(round(v, 3) for v in q) for q in p]; r = [struct.unpack("<3f", struct.pack("<3f", *q)) for q in r]
        nummer, punkte, ecken = {}, [], []
        for t in d:
            for i in t:
                if r[i] not in nummer: nummer[r[i]] = len(punkte); punkte.append(r[i])
                ecken.append(nummer[r[i]])
        gross = len(punkte) > 65535; o = len(bin_); bin_.extend(b"".join(struct.pack("<3f", *q) for q in punkte)); views.append(dict(buffer=0, byteOffset=o, byteLength=len(bin_) - o, target=34962))
        accs.append(dict(bufferView=len(views) - 1, componentType=5126, count=len(punkte), type="VEC3", min=[min(q[k] for q in punkte) for k in range(3)], max=[max(q[k] for q in punkte) for k in range(3)]))
        o = len(bin_); bin_.extend(struct.pack(f"<{len(ecken)}{'I' if gross else 'H'}", *ecken)); l = len(bin_) - o; bin_.extend(b"\0" * (-len(bin_) % 4)); views.append(dict(buffer=0, byteOffset=o, byteLength=l, target=34963)); accs.append(dict(bufferView=len(views) - 1, componentType=5125 if gross else 5123, count=len(ecken), type="SCALAR"))
        meshes.append(dict(name=farbe, primitives=[dict(attributes=dict(POSITION=2 * nr), indices=2 * nr + 1, material=nr)])); nodes.append(dict(name=farbe, mesh=nr))
    j = json.dumps(dict(asset=dict(version="2.0", generator="stadion.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))]), separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * (-len(j) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_)


def pack(l): return base64.b64encode(b"".join(struct.pack("<4h", *(round(v * 200) for v in s[:3]), round((s[3] % (2 * PI)) * 5000)) for s in l)).decode()


def rand(d, n=180):
    return [[round(v, 2) for v in P(2 * PI * i / n, d)] for i in range(n)]


def platz_bei(f, i):
    """Auge auf dem Sitz in Reihe i, der dem Winkel f am nächsten liegt; ohne i in der obersten Reihe dort."""
    x, z = P(f, 20); w = lambda s: abs(math.remainder(s[3] - f, 2 * PI)); l = [s for q in SITZE for s in q if s[4] == i] if i is not None else [s for q in SITZE for s in q if w(s) < .06]
    s = min(l, key=w) if i is not None else max(l, key=lambda s: s[1]); return [round(s[0], 2), round(s[1] + AUGE, 2), round(s[2], 2)]


REIHEN = lambda f: max(s[4] for q in SITZE for s in q if abs(math.remainder(s[3] - f, 2 * PI)) < .15) + 1


def daten():
    m = MUENDER[8]; f = (m[0] + m[1]) / 2; z = lambda f, d, y: [round(P(f, d)[0], 2), round(y, 2), round(P(f, d)[1], 2)]; q = PI / 2 + .012
    return dict(sitze=[pack(s) for s in SITZE], rolli=pack(ROLLIS), feld=[FX, FZ], innen=rand(-.05), unten=untergeschoss.daten(), park=park.daten(), kreis=KREIS, form=[[*map(lambda v: round(v, 2), form.ort(math.radians(i), umlaeufe.FASSADE)), round(form.phi(math.radians(i)), 4)] for i in range(361)], grube=rand(BAND[0] * REIHE + .1), gelaende=round(GELAENDE, 3), hoehen=[round(h, 3) for h in H], tiefe=tief(PI / 2), reihe=REIHE, b=[A, B], band=BAND, bank=BANK, wand=[[round(v, 2) for v in p] for p in WANDPUNKTE], schirm=[[round(v, 2) for v in p] for p in SCHIRMPUNKTE], oben=round(TOP, 2), logen=pack(LOGENSITZE + KABINENSITZE), umlauf=umlaeufe.daten(sys.modules[__name__]), ring=umlaeufe.dach.daten(), seite=seitenlinie.daten(sys.modules[__name__]), stufen=pack(STUFENLICHT),
        ort=dict(vorn=platz_bei(q, 0), endzone=platz_bei(.05, 0), ecke=platz_bei((F1 + F2) / 2, 45), mitte=platz_bei(q, 36), oben=platz_bei(q, None), loge=raum(2, "loge", LOGE[0] - 1.7, 2.05), kabine=z(1.5 * PI, K_D + .5, K_BODEN + 1.4), schirmblick=platz_bei(PI, 45), riegel=z(1.5 * PI, K_D, K_BODEN), wandblick=platz_bei(0, 40), stiege=z(winkel(feld(18)) + .1, 25, GELAENDE + 1.7), stiegeziel=z(winkel(feld(18)), 48, GELAENDE + 12), terrasse=z(q, tief(q) - 2.5, H[-1] + 1.7), endeoben=platz_bei(.05, None), zugang=z(f, (BAND[0] + MUND[1]) * REIHE + 2.5, EBENE[0] + 1.7), zugangziel=z(f, 0, EBENE[0] - 1.5), rolli=[ROLLIS[(n := min(range(len(ROLLIS)), key=lambda k: (ROLLIS[k][1] > EBENE[0] + .1, abs(ROLLIS[k][3] - PI / 2 - .02))))][0], ROLLIS[n][1] + 1.2, ROLLIS[n][2]]))


def raum(nr, art, innen, h):
    """Standort in der Mitte eines Raums im Logenbau, innen = Abstand vom Außenrand."""
    a = min((q for q in LOGEN[nr]["raeume"] if q[0] == art), key=lambda q: abs(q[1] + q[2])); t = (a[1] + a[2]) / 2; return [round(v, 2) for v in logenort(t, KREIS - innen, GESCHOSSE[nr] + h)]


def wandzahlen(punkte):
    """Länge, größte Höhe und Fläche einer Wand."""
    l = f = 0
    for (x, z, y), (a, b, c) in zip(punkte, punkte[1:]):
        q = math.hypot(a - x, b - z); f += q * (2 * TOP - y - c) / 2
        if TOP - (y + c) / 2 > .5: l += q
    return [l, TOP - min(p[2] for p in punkte), f]


def wandsicht():
    """Anteil der Plätze, die mindestens die Hälfte der Videowand, des Schirms oder einer von beiden unter höchstens 70 Grad zur Senkrechten sehen, und freie Sicht unter dem Logenbau hindurch."""
    waende = [q for q in WANDPUNKTE if TOP - q[2] > 5][::6], SCHIRMPUNKTE[::4]; ja = [0, 0, 0]; n = 0; frei = 9
    for x, y, z, *_ in [s for q in SITZE for s in q][::11]:
        n += 1; gut = []
        for p in waende:
            g = 0
            for a_, b_, c in p: l = math.hypot(a_, b_); a, b, l = a_ / l, b_ / l, 1; v = (x - a_, y + AUGE - (c + TOP) / 2, z - b_); g += -(v[0] * a + v[2] * b) / l / math.hypot(*v) > math.cos(math.radians(70))
            gut.append(g >= len(p) / 2)
        ja = [u + v for u, v in zip(ja, (*gut, any(gut)))]
        t, r = form.lage(x, z); f = winkel(t) if x > 0 and r > KREIS - LOGE[0] else None
        if f is not None and (v := KREIS - sichel_tiefe(f, LOGE[0])) < r: h = y + AUGE; frei = min(frei, h + (oben(f) - h) - (h + (TOP - h) * (r - v) / (r + KREIS)))
    return [j / n for j in ja], frei


def logensicht():
    """Freie Höhe der Blicklinie vom Logenplatz zur Endlinie: über der Bodenkante und über den Köpfen auf der Tribüne davor."""
    kante = kopf = 9
    for x, y, z, t, art in LOGENSITZE:
        t = form.richtung(x, z); e, r = y + AUGE, form.radius(x, z); zx, zz = FX, max(-FZ, min(FZ, z)); l = math.hypot(x - zx, z - zz); boden = max(g for g in GESCHOSSE if g <= y + .01); kante = min(kante, e - e * (r - KREIS + LOGE[0]) / l * 1.0 - boden)
        for d in range(4, 52, 4):
            q = tief(winkel(t)) - d
            if q > 0: a, b = P(winkel(t), q); w = math.hypot(a - zx, b - zz); kopf = min(kopf, e * w / l - lauf(q) - 1.35)
    return kante, kopf


def kabinensicht():
    """Freie Höhe der Blicklinie aus den Kabinen zur nahen Seitenlinie: über stehenden Zuschauern (1,85 m) in den Reihen davor und über der Tischkante. Die Stühle stehen 15 cm höher."""
    e, d = K_BODEN + AUGE + .15, K_D + 1.0; return min(e * (i * REIHE + .4 + B - FZ) / (d + B - FZ) - H[i] - 1.85 for i in range(K_REIHE - 12, K_REIHE)), e - e * .85 / (d + B - FZ) - K_BODEN - .74


def zahlen():
    s = [sum(len(q) for q, (b, *_) in zip(SITZE, BLOCKLISTE) if b == k) for k in range(4)]; g = 2 * PI; n = 7200
    ab = [feldabstand(*P(g * i / n, 0)) for i in range(n)]; gew = [radius(g * i / n, 0) for i in range(n)]
    return dict(band=s, sitz=sum(s), rolli=len(ROLLIS), summe=sum(s) + len(ROLLIS), reihen=[REIHEN(PI / 2), REIHEN(0)], hoehe=[max(s[1] for q in SITZE for s in q), H[REIHEN(0) - 1]], rand=[oben(PI / 2), min(oben(g * i / n) for i in range(n))], gelaende=GELAENDE, engste=min(ab), mittel=sum(a * b for a, b in zip(ab, gew)) / sum(gew), seite=ABSTAND[1], ende=ABSTAND[0], durchmesser=2 * umlaeufe.FASSADE, schuessel=2 * KREIS + .8, bloecke=len(SITZE), zugaenge=len(MUENDER), oben=TOP, wand=wandzahlen(WANDPUNKTE), schirm=wandzahlen(SCHIRMPUNKTE), seitenlaenge=SEITENLAENGE, kabinenlaenge=(K1 - K0) * radius(1.5 * PI, K_D), wandsicht=wandsicht()[0], logenplaetze=sum(s[4] in ("loge", "club") for s in LOGENSITZE), presse=sum(s[4] == "presse" for s in LOGENSITZE), kabinen=len(KABINENSITZE),
        raeume={a: sum(q[0] == a for l in LOGEN for q in l["raeume"]) for a in ("loge", "club", "presse")}, kabinenraeume={a: sum(q[0] == a for q in KABINEN) for a in ("tv", "radio", "trainer", "regie", "spielleitung", "technik")}, dach=umlaeufe.dach.zahlen(sys.modules[__name__], alle_plaetze()), umlauf=umlaeufe.zahlen(), unten=untergeschoss.zahlen(), park=park.ZAHL, stufen=len(STUFENLICHT), aufgaenge={a: sum(q[0] == a for q in AUFGAENGE) for a in ("treppe", "lift", "rolltreppe", "logenlift", "logentreppe", "terrassenlift", "kabinenlift")}, oval=form.OVAL, mass=form.spanne(umlaeufe.FASSADE), rang=form.spanne(KREIS + .4), mitdach=form.DACH)


def sicht():
    """C-Wert jeder Reihe rundherum: Sicht auf den nächsten Punkt des Feldrands."""
    c = []
    for n in range(720):
        f = 2 * PI * n / 720; d0 = feldabstand(*P(f, 0)) + .47
        for i in range(1, min(BAND[-1], int(tief(f) / REIHE))): e, d = H[i] + AUGE, d0 + i * REIHE; c.append((e - e / d * REIHE - H[i - 1] - AUGE, i, f))
    return c


ROLLI_ZAHL = lambda k: sum(abs(s[1] - EBENE[k]) < .1 for s in ROLLIS)


alle_plaetze = lambda: [s for q in SITZE for s in q] + list(ROLLIS)


def pruefen():
    z = zahlen(); c = sicht(); w = [x[0] for x in c]; ok = lambda b, t: print("ok    " if b else "FEHLER", t) or b; r = []
    je = max(sum(1 for s in q if s[4] == i) for q in SITZE for i in {s[4] for s in q})
    r.append(ok(62000 <= z["summe"] <= 70500, f"Plätze {z['summe']}: Bänder {z['band']}, Rollstuhl {z['rolli']}"))
    r.append(ok(z["engste"] >= MINDEST, f"engste Stelle {z['engste']:.2f} m, nötig {MINDEST:.2f} m; Mittel {z['mittel']:.2f} m; Mittellinie {z['seite']} m, Endzone {z['ende']} m"))
    r.append(ok(ABSTAND[1] - BANK >= 2.5, f"hinter der Bank {ABSTAND[1] - BANK:.2f} m bis zur Wand"))
    r.append(ok(min(w) >= C_MIN - .001, f"C-Wert {min(w) * 1000:.0f} bis {max(w) * 1000:.0f} mm, Median {sorted(w)[len(w) // 2] * 1000:.0f} mm, ab 90 mm {sum(x >= .0899 for x in w) / len(w):.0%}"))
    s = [b - a for a, b in zip(H, H[1:z["reihen"][0]])]; r.append(ok(max(s) <= STUFE_MAX + 1e-6, f"Stufen {min(s):.3f} bis {max(s):.3f} m, Neigung bis {math.degrees(math.atan(max(s) / REIHE)):.1f}°, im Mittel {", ".join(f"{math.degrees(math.atan((H[n - 1] - H[0]) / REIHE / (n - 1))):.1f}°" for n in z["reihen"])} an Längsseite und Endzone"))
    r.append(ok(je <= 2 * HALB and max(HALBE) <= HALB, f"höchstens {je} Sitze zwischen zwei Treppen, {max(HALBE)} bei nur einer Treppe")); soll = 36 + math.ceil((z["summe"] - 5000) / 200); r.append(ok(z["rolli"] >= soll, f"Rollstuhlplätze {z['rolli']}, nach ADA nötig {soll}"))
    alle = [s for q in SITZE for s in q]; orte = {}; eng = 9
    for x, y, zz, *_ in alle: orte.setdefault((round(x), round(zz)), []).append((x, y, zz))
    for x, y, zz, *_ in alle[::7]: eng = min([eng] + [math.dist((x, y, zz), q) for i in (-1, 0, 1) for j in (-1, 0, 1) for q in orte.get((round(x) + i, round(zz) + j), []) if q != (x, y, zz)])
    r.append(ok(eng > .49, f"kleinster Sitzabstand {eng:.3f} m"))
    m = [math.hypot(x, y + AUGE, zz) for x, y, zz, *_ in alle]; print(f"       weitester Platz zur Feldmitte {max(m):.0f} m, im Mittel {sum(m) / len(m):.0f} m; zum Feldrand im Mittel {sum(feldabstand(s[0], s[2]) for s in alle) / len(alle):.0f} m"); print("      ", {k: v if not isinstance(v, float) else round(v, 2) for k, v in z.items()})
    r.append(ok(all(form.radius(x, zz) < KREIS for x, y, zz, *_ in alle), f"alle Plätze innerhalb des {'Ovals' if form.OVAL else 'Kreises'}")); r.append(ok(z["rand"][1] - H[REIHEN(0) - 1] > 1.1 and min(oben(k / 500) - lauf(tief(k / 500)) for k in range(785)) >= 1.1, f"Rand schwingt um {z['rand'][0] - z['rand'][1]:.1f} m, Brüstung überall mindestens 1,1 m; Terrasse bis {tief(PI / 2) - BAND[-1] * REIHE:.1f} m tief; {min(tief(k / 500) for k in range(785)) / REIHE:.1f} an der schmalsten Stelle, {tief(0) / REIHE:.1f} hinter der Endzone"))
    kopf = H[BAND[0] + MUND[1]] - .45 - EBENE[0], H[BAND[1] + MUND[1]] - .45 - EBENE[1]; r.append(ok(min(kopf) >= 2.1, f"Durchgangshöhe der Zugänge {kopf[0]:.2f} und {kopf[1]:.2f} m"))
    hoch = max(q[1] for n, (p, _) in TEILE.items() if not n.startswith("dach") for q in p if form.radius(q[0], q[2]) < KREIS + .5); r.append(ok(hoch <= TOP + .35, f"höchster Punkt der Tribünen {hoch:.2f} m, Oberkante der Längsseiten {TOP:.2f} m (dazu 18 cm Geländer); tiefste Stelle neben den Sicheln {max(TOP - oben(winkel(math.radians(q))) for q in range(82 if form.OVAL else 72, 99 if form.OVAL else 109)):.2f} m darunter"))
    weit = max(form.radius(q[0], q[2]) for n, (p, _) in TEILE.items() if not n.startswith(("rampe", "p_")) for q in p); r.append(ok(weit <= umlaeufe.FASSADE + 1.65, f"nichts ragt über das Gesims der Fassade hinaus, auch nicht die {len(umlaeufe.LAMPEN)} Wandkandelaber: {weit - umlaeufe.FASSADE:.2f} m vor der Fassade"))
    t = [q for q in AUFGAENGE if q[0] == "treppe"]; b2, b3 = z["band"][2] + ROLLI_ZAHL(1), z["band"][3] + ROLLI_ZAHL(2); w1, w3 = len(t) * AUFGANG[0], sum(q[2] == 2 for q in t) * AUFGANG[0]
    r.append(ok(w1 >= (b2 + b3) / 600 * 1.2 and w3 >= b3 / 600 * 1.2, f"Treppen: {w1:.1f} m Breite für {b2 + b3} Plätze (nötig {(b2 + b3) / 500:.1f}), nach ganz oben {w3:.1f} m für {b3} (nötig {b3 / 500:.1f}); USA nötig {(b2 + b3) * .002032:.1f} m"))
    m = [x for q in AUFGAENGE if q[0] in ("treppe", "logentreppe") for x in q[3]]; mt = [x for q in t for x in q[3]]; r.append(ok(max(x[1] for x in m) <= .1781 and min(x[2] for x in mt) >= AUFGANG[0], f"Stufen {min(x[1] for x in m) * 100:.1f} bis {max(x[1] for x in m) * 100:.1f} cm, höchstens {max(x[0] for x in m)} je Lauf, Podeste ab {min(x[2] for x in mt):.2f} m tief"))
    ro = [q[3] for q in AUFGAENGE if q[0] == "rolltreppe"]; r.append(ok(all(d < tief(0) + 99 and e + 2 < g for d, e, g in ro), f"Rolltreppen enden mindestens {min(g - e for d, e, g in ro):.1f} m vor der Außenkante"))
    ls = [q for q in AUFGAENGE if q[0] == "logentreppe"]; pers = len(LOGENSITZE); r.append(ok(len(ls) * .95 >= pers * .002032, f"Logenbau: {pers} Plätze, {len(ls)} Treppen zu 95 cm, nach US-Regel im Freien nötig {pers * .002032:.1f} m, in geschlossenen Räumen {pers * .00762:.1f} m"))
    ka, ko = logensicht(); r.append(ok(ka > 0 and ko > 0, f"Logenplätze sehen die Endlinie: {ka:.2f} m über der Bodenkante, {ko:.2f} m über den Köpfen davor"))
    an, fr = wandsicht(); r.append(ok(fr > 0, f"Videowand {z['wand'][0]:.0f} m lang, bis {z['wand'][1]:.1f} m hoch, {z['wand'][2]:.0f} m²; {an[0]:.0%} der Plätze sehen sie gut, {an[1]:.0%} den Schirm ({z['schirm'][0]:.0f} × {z['schirm'][1]:.1f} m), {an[2]:.1%} mindestens eines von beiden; unter dem Logenbau bleiben {fr:.2f} m Luft bis zur Sichtlinie auf ihre Oberkante"))
    r.append(umlaeufe.pruefen(sys.modules[__name__], ok, z)); r.append(umlaeufe.dach.pruefen(sys.modules[__name__], ok, z)); kp, kt = kabinensicht(); r.append(ok(kp > 0 and kt > 0 and K_BODEN + 3 < TOP, f"Kommentatoren: {z['kabinenlaenge']:.1f} m, {'ein Fünftel der Feldlänge' if form.OVAL else 'ein Fünftel der obersten Reihe'}, {len(KABINENSITZE)} Plätze am Glas, {TOP - .4 - K_BODEN:.2f} m Raumhöhe; nahe Seitenlinie {kp:.2f} m über stehenden Zuschauern, {kt:.2f} m über der Tischkante; Durchgang dahinter {min(tief(f) for f in (K0, K1)) - K_D - KABINE[2]:.2f} m"))
    r.append(seitenlinie.pruefen(sys.modules[__name__], ok)); n = len(STUFENLICHT); r.append(ok(n > 5000 and max(q[1] for q in STUFENLICHT) <= H[-1] + .01, f"beleuchtete Stufen: {n}, zusammen {n * GANG / 1000:.1f} km Lichtleiste"))
    r.append(untergeschoss.pruefen(ok, z)); r.append(park.pruefen(ok, z)); return all(r)


# ---------------------------------------------------------------- Pläne
def svg_schnitt():
    kom = lambda v, n=1: f"{v:.{n}f}".replace(".", ","); X = form.ort(0, KREIS)[0] + 24; hoch = 88; D_ = umlaeufe.dach
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-X:.1f} -78 {2 * X:.1f} {2 * hoch}" font-family="Helvetica,Arial,sans-serif"><title>Querschnitt und Längsschnitt, 1 Einheit = 1 m</title><rect x="{-X:.1f}" y="-78" width="{2 * X:.1f}" height="{2 * hoch}" fill="#eef3f6"/>']
    for nr, (f, start, feld, name, wo) in enumerate(((PI / 2, B, FZ, "Quer durchs Feld: die Längsseiten", ABSTAND[1]), (0, A, FX, "Längs durchs Feld: hinter den Endzonen", ABSTAND[0]))):
        Q = lambda r: abs(form.ort(f, r)[1 - nr]); v = nr * hoch; t = tief(f); N = REIHEN(f)
        L = lambda p, fl="none", c="#222", w=.15, x="": o.append(f'<polyline points="{" ".join(f"{a:.2f},{v - b:.2f}" for a, b in p)}" fill="{fl}" stroke="{c}" stroke-width="{w}" {x}/>')
        T = lambda x, y, s, g=2.6, c="#222", an="middle": o.append(f'<text x="{x:.1f}" y="{v - y:.1f}" font-size="{g}" text-anchor="{an}" fill="{c}">{s}</text>')
        k = start + BAND[0] * REIHE; L([(-X, -10), (-X, GELAENDE), (-k, GELAENDE), (-start, 0), (start, 0), (k, GELAENDE), (X, GELAENDE), (X, -10)], "#cdbd9f", "#7d6d50"); L([(-feld, .1), (feld, .1)], c="#3f8a2c", w=.9)
        for s in (-1, 1):                               # Untergeschoss: Ring A, Ring C, Straße und Ring D
            u = untergeschoss; ra, rc, st, hh, rd, li = start + u.RING_A[0], [Q(q) for q in u.RING_C], [Q(q) for q in u.STRASSE], u.HOCH, Q(u.RING_D), Q(u.LINSE); L([(s * q, y) for q, y in ((ra, 0), (rd, 0), (rd, GELAENDE), (k, GELAENDE), (ra, H[10] - 1), (ra, 0))], "#e9e2d0", "#555", .2)
            for a, b, y, c in [(ra, start + u.RING_A[1], hh["A"], "#a9cbb9"), *([(start + u.FLUR_A, li, hh["B"], "#a9cbb9")] if nr == 0 else []), (rc[0], rc[1], hh["C"], "#ebc78c"), (*st, hh["strasse"], "#8f9092"), (st[1], rd, hh["D"], "#b4bcc4")]: L([(s * a, 0), (s * b, 0), (s * b, y), (s * a, y), (s * a, 0)], c, "#555", .2)
            T(s * (rc[0] + rc[1]) / 2, 1.4, "Untergeschoss", 2)
        for s in (-1, 1):
            p = [(s * start, 0)]
            for i in range(N): p += [(s * (start + i * REIHE), H[i]), (s * (start + (i + 1) * REIHE), H[i])]
            e = start + t; p += [(s * e, H[N - 1]), (s * e, oben(f)), (s * (e + .4), oben(f)), (s * (e + .4), oben(f) - 3)] + [(s * (start + i * REIHE), H[i] - .9) for i in range(N - 1, 0, -6)] + [(s * start, 0)]; L(p, "#8d9298", "#333")
            o.extend(f'<circle cx="{s * (start + i * REIHE + .5):.2f}" cy="{v - H[i] - 1.1:.2f}" r=".24" fill="#2f5d50"/>' for i in range(N))
            for i in STUETZEN:
                if i * REIHE < t - 5: L([(s * (start + i * REIHE), GELAENDE), (s * (start + i * REIHE), lauf(i * REIHE) - 1)], c="#777", w=.6)
            L([(s * (e + 2), GELAENDE), (s * (e + .3), oben(f) - 2)], c="#777", w=.9); q, m = s * Q(umlaeufe.FASSADE), (GELAENDE + TOP) / 2; L([(q, GELAENDE), (q, m)], c="#b39b6d", w=1.3); L([(q, m), (q, umlaeufe.RAND)], c="#4aa3bf", w=.5);
            if form.DACH: w_ = [D_.AUGE + (umlaeufe.FASSADE - D_.AUGE) * i / 20 for i in range(21)]; L([(s * Q(r), D_.hoehe(r)) for r in w_] + [(s * Q(r), D_.unterkante(r)) for r in w_[::-1]] + [(s * Q(w_[0]), D_.hoehe(w_[0]))], "#dcd8ca", "#8a7648", .3); L([(s * Q(KREIS + .7), TOP), (s * Q(KREIS + .7), D_.unterkante(KREIS))], c="#8a7648", w=.4); L([(s * Q(D_.RING["radius"]), D_.R0), (s * Q(D_.RING["radius"]), D_.R1)], c="#1769c2", w=.8); L([(s * Q(D_.RING["radius"]), D_.R1), (s * Q(D_.AUGE), D_.RAND + 1.6)], c="#555", w=.2)
            else:
                y = TOP + D_.BAND["unten"]; q = s * (e - (LOGE[0] if nr and s > 0 else WAND if nr else max(0, t - BAND[-1] * REIHE - .5))); L([(q, y), (q, y + D_.BAND["hoch"])], c="#b8860b", w=1); L([(s * Q(KREIS + .4), TOP), (s * Q(umlaeufe.FASSADE - 1), TOP)], c="#4aa3bf", w=.4)
            for q, y in enumerate(EBENE):
                g = (BAND[q] + MUND[1]) * REIHE
                if q and t > g + 2 * REIHE: L([(s * (start + g), y - .2), (q_ := s * Q(umlaeufe.FASSADE - .6), y - .2), (q_, y - .2)], c="#444", w=.4)
                elif q: L([(s * Q(KREIS + .5), y - .2), (s * Q(umlaeufe.FASSADE - .6), y - .2)], c="#444", w=.4)
        if nr:
            e = start + t; ha = Q(KREIS + .4); v0, v1 = e - LOGE[0], -e + WAND; L([(v0, oben(f)), (v0, TOP), (ha, TOP), (ha, oben(f))], "#e9e2d0", "#333", .25)
            for y in GESCHOSSE: L([(v0, y), (ha, y)], c="#333", w=.35); L([(e - FLUR, y), (e - FLUR, y + LOGE[1] - .45)], c="#8a6a48", w=.3)
            L([(v1, oben(f)), (v1, TOP), (-ha, TOP), (-ha, oben(f))], "#565d63", "#333", .2); L([(v1, oben(f)), (v1, TOP)], c="#1769c2", w=.7); T(v0 - 2, TOP - 7, "LED-Schirm, daneben", 2.6, an="end"); T(v0 - 2, TOP - 10.4, "Logen und Presse", 2.6, an="end"); T(v1 + 2, TOP - 7, "Videowand", 2.6, an="start")
            L([(v0 - .3, oben(f)), (v0 - .3, TOP)], c="#1769c2", w=.7)
        else:
            q = -(start + K_D); L([(q, H[K_REIHE - 1]), (q, TOP), (q - KABINE[2], TOP), (q - KABINE[2], K_BODEN), (q, K_BODEN)], "#c98bb9", "#333", .25); T(q + 3, TOP - 3.4, "Kommentatoren", 2.6, an="start"); L([(-X, TOP), (X, TOP)], c="#777", w=.12, x='stroke-dasharray="1.5 1"')
        L([(start + (N - 1) * REIHE + .5, H[N - 1] + AUGE), (feld, 0)], c="#b3261e", w=.14, x='stroke-dasharray=".9 .7"')
        L([(-start, 3.4), (-feld, 3.4)], c="#b3261e", w=.2); T(-(start + feld) / 2, 4.4, f"{kom(wo)} m", 2, "#b3261e"); T(0, 60, name, 3.6); T(0, 54.5, f"{N} Reihen, oberste {kom(H[N - 1], 0)} m über dem Rasen", 2.8); T(0, 2, "Spielfeld", 2.4)
    L([(-10, -7), (10, -7)], w=.3); T(0, -6.2, "20 m", 2); return "\n".join(o + ["</svg>"])


def svg_grundriss():
    VW = 74 if form.OVAL else 78; X = form.ort(0, umlaeufe.FASSADE)[0] + 6; zug = lambda r: " ".join(f"{x},{y}" for x, y in form.linie(r)); o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-X:.1f} {-X:.1f} {2 * X:.1f} {2 * X:.1f}" font-family="Helvetica,Arial,sans-serif"><title>Grundriss, 1 Einheit = 1 m</title><rect x="{-X:.1f}" y="{-X:.1f}" width="{2 * X:.1f}" height="{2 * X:.1f}" fill="#e4e0d4"/><polygon points="{zug(umlaeufe.FASSADE)}" fill="#c9c5ba" stroke="#8a7648" stroke-width="1.3"/>']
    R = lambda d, f, c="none", w=.3: o.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (" ".join("%.2f,%.2f" % P(k * PI / 180, min(d, tief(k * PI / 180))) for k in range(360)), f, c, w))
    T = lambda x, z, t, g=3.4, c="#fff": o.append(f'<text x="{x}" y="{z:.1f}" font-size="{g}" text-anchor="middle" fill="{c}">{t}</text>')
    if form.OVAL: o.append(f'<polygon points="{zug(KREIS + .4)}" fill="#d8d2c4" stroke="#777" stroke-width=".3"/>')
    R(999, "#d8d2c4", "#777", .3)
    for k, c in zip((3, 2, 1, 0), ("#1f463c", "#2f5d50", "#457566", "#5d8f80")): R(BAND[k] * REIHE, c, "#f1ede0", .4)
    R(0, "#cfc8b4", "#333", .4)
    for band in range(4):
        for f in blockgrenzen(band)[:-1]:
            d0, d1 = (0, *BAND)[band] * REIHE, min(BAND[band] * REIHE, tief(f))
            if d1 > d0: (a, b), (c, d) = P(f, d0), P(f, d1); o.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="#f1ede0" stroke-width="1.2"/>')
    for f0, f1, y in MUENDER: d = BAND[min(range(3), key=lambda k: abs(EBENE[k] - y))] * REIHE; o.append('<polygon points="%s" fill="#222"/>' % " ".join("%.2f,%.2f" % P(f, e) for f, e in ((f0, d), (f1, d), (f1, d + 4), (f0, d + 4))))
    for n, (l, q) in untergeschoss.OEFFNUNG.items(): e = untergeschoss.SCHNITT_REIHEN[n] * REIHE; o.append('<polygon points="%s" fill="#8f9092" stroke="#fff" stroke-width=".3"/>' % " ".join("%.2f,%.2f" % P(f(d), d) for f, d in ((l, 0), (l, e), (q, e), (q, 0))))
    for art, k, *_ in AUFGAENGE:
        if art == "rolltreppe": f = winkel(feld(k)); q = [rahmen_ort(P(f, 0), (-math.sin(f), math.cos(f)), (math.cos(f), math.sin(f)))(u, n, 0) for u, n in ((-2.6, VW), (2.6, VW), (2.6, VW + 4), (-2.6, VW + 4))]
        else: h, i, a = {"treppe": (4.65, KREIS + .5, KREIS + 5.5), "lift": (2.6, KREIS + .5, KREIS + 3.1), "terrassenlift": (2.6, KREIS + .4, KREIS + 2.4), "kabinenlift": (2.6, KREIS + 1.75, KREIS + 3.75), "logenlift": (4, KREIS + .4, KREIS + 2.4), "logentreppe": (4.45, KREIS + .4, KREIS + 2.4)}[art]; q = [am_kreis(k)(u, n, 0) for u, n in ((-h, i), (h, i), (h, a), (-h, a))]
        o.append('<polygon points="%s" fill="%s" stroke="#fff" stroke-width=".2"/>' % (" ".join(f"{x:.2f},{b:.2f}" for x, _, b in q), {"treppe": "#c4552d", "lift": "#4b3f8f", "rolltreppe": "#111", "logenlift": "#4b3f8f", "terrassenlift": "#4b3f8f", "kabinenlift": "#4b3f8f", "logentreppe": "#c4552d"}[art]))
    for t, tiefe, c in ((0, LOGE[0], "#e9c46a"), (PI, WAND + 1, "#1769c2")):
        w = [f for f in sichelwinkel(t) if TOP - oben(f) > .5]; o.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width=".25"/>' % (" ".join("%.2f,%.2f" % P(f, d) for f, d in [(f, tief(f, KREIS - sichel_tiefe(f, tiefe))) for f in w] + [(f, tief(f, KREIS + .4)) for f in w[::-1]]), c))
    vieleck = lambda l, c: o.append('<polygon points="%s" fill="%s" stroke="#333" stroke-width=".25"/>' % (" ".join("%.2f,%.2f" % P(f, d) for f, d in l), c)); h = [winkel(schirmkante() * (i / 5 - 1)) for i in range(11)]
    vieleck([(f, tief(f, KREIS - LOGE[0] - .8)) for f in h] + [(f, tief(f, KREIS - LOGE[0] + 1.6)) for f in h[::-1]], "#1769c2"); vieleck([(K0, K_D), (K1, K_D), (K1, K_D + KABINE[2]), (K0, K_D + KABINE[2])], "#c98bb9")
    for i, (c, n) in enumerate((("#c98bb9", "Kommentatoren"), ("#c4552d", "Treppen"), ("#4b3f8f", "Aufzüge"), ("#111", "Rolltreppen"), ("#e9c46a", "Logenbau"), ("#1769c2", "LED-Wände"))): o.append(f'<rect x="{X - 38:.1f}" y="{X - 35 + i * 5:.1f}" width="3.4" height="3.4" fill="{c}"/><text x="{X - 33:.1f}" y="{X - 32 + i * 5:.1f}" font-size="3.4" fill="#222">{n}</text>')
    v = 6 * FUSS; o.append(f'<rect x="{-FX - v:.2f}" y="{-FZ - v:.2f}" width="{2 * (FX + v):.2f}" height="{2 * (FZ + v):.2f}" fill="#fff"/><rect x="{-FX:.2f}" y="{-FZ:.2f}" width="{2 * FX:.2f}" height="{2 * FZ:.2f}" fill="#4f9a3a"/>')
    for name, nr, u0, u1, d0, d1 in seitenlinie.DINGE: o.append(f'<rect x="{u0:.2f}" y="{(FZ + d0) if nr == 0 else -(FZ + d1):.2f}" width="{u1 - u0:.2f}" height="{d1 - d0:.2f}" fill="{"#222" if name == "Bank" else "#1f4f9e" if "zelt" in name else "#8a6a48"}"/>')
    T(0, FZ + 7, "Bänke Heim", 2.4, "#222"); T(0, -FZ - 5.6, "Bänke Gast", 2.4, "#222")
    yd = 3 * FUSS; o.extend(f'<line x1="{x * yd:.2f}" y1="{-FZ:.2f}" x2="{x * yd:.2f}" y2="{FZ:.2f}" stroke="#fff" stroke-width="{.5 if abs(x) == 50 else .25}"/>' for x in range(-50, 51, 10))
    g = (0, *BAND[:3], REIHEN(PI / 2))
    for u, e in zip(g, g[1:]): m = (u + e) / 2 * REIHE; T(0, -(B + m + .6), "Reihe", 2.2); T(0, -(B + m - 2.4), f"{u + 1} bis {e}", 2.2)
    o.append(f'<path d="M{-X + 6:.1f} {X - 6:.1f}h20" stroke="#222" stroke-width=".6"/>'); T(round(-X + 16, 1), X - 8, "20 m", 3, "#222"); 
    if form.DACH: a, l = (abs(form.ort(PI / 2, r)[1]) for r in (umlaeufe.dach.AUGE, umlaeufe.dach.RING["radius"])); o.append(f'<polygon points="{zug(umlaeufe.dach.AUGE)}" fill="none" stroke="#b3261e" stroke-width=".7" stroke-dasharray="3 2"/><polygon points="{zug(umlaeufe.dach.RING["radius"])}" fill="none" stroke="#1769c2" stroke-width=".8"/>'); T(0, a - 2, "Öffnung im Dach", 3.2, "#fff"); T(0, l - 5, "LED-Ring", 3.2, "#fff")
    return "\n".join(o + ["</svg>"])


ICH = sys.modules[__name__]; untergeschoss.vorbereiten(ICH); tribuene(); belegung(); aufgaenge(); schuessel(); logenbau(); videowand(); kabinen(); umlaeufe.bauen(sys.modules[__name__]); umlaeufe.dach.bauen(sys.modules[__name__], umlaeufe.FASSADE, umlaeufe.RAND); seitenlinie.bauen(sys.modules[__name__]); untergeschoss.bauen(ICH); park.bauen(ICH)
if __name__ == "__main__":
    if "--pruefen" in sys.argv: sys.exit(0 if pruefen() else 1)
    g = glb() if form.NAME == "Footballstadion" else b""; schreib = lambda n, t: (HIER / f"{form.NAME} {n}.svg").write_text(t, encoding="utf-8")
    schreib("Schnitt", svg_schnitt()); schreib("Grundriss", svg_grundriss())
    if form.DACH: schreib("Umläufe", umlaeufe.svg()); schreib("Untergeschoss", untergeschoss.svg())       # ohne Dach sind Räume und Park dieselben
    if g: (HIER / "Footballstadion.glb").write_bytes(g); schreib("Park", park.svg())
    if "--teil" in sys.argv: Path(sys.argv[sys.argv.index("--teil") + 1]).write_bytes(pickle.dumps(dict(teile=dict(TEILE), farben={f: [round(c ** 2.2, 4) for c in FARBEN[f]] for f in TEILE}, daten=daten(), zahlen=zahlen())))
    print(form.NAME, "Dreiecke:", sum(len(d) for _, d in TEILE.values()), "Plätze:", zahlen()["summe"])
