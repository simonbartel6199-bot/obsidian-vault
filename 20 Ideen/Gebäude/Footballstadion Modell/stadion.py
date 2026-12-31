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
import base64, json, math, struct, sys
from pathlib import Path

HIER = Path(__file__).resolve().parent

# ---------------------------------------------------------------- MASSE
FUSS = 0.3048
FELD = (360 * FUSS, 160 * FUSS)     # NFL-Regel 1: 360 × 160 Fuß mit beiden Endzonen
ABSTAND = (10.7, 12.0)              # Feldrand bis Brüstung: hinter der Mitte der Endzone, an der Mittellinie
RADIEN = (260.0, 60.0, 12.0)        # Bogen an der Längsseite, hinter der Endzone, in der Ecke
MINDEST = 15 * FUSS                 # weißer Rand 6 Fuß, Sperrlinie weitere 6 Fuß, dann 3 Fuß bis zur Wand
BANK = 30 * FUSS                    # Mannschaftsbänke stehen mindestens 30 Fuß hinter der Seitenlinie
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


def lauf(d):
    """Höhe der Trittkante in der Tiefe d, stufenlos."""
    i = min(max(d / REIHE, 0), BAND[-1] - 1.001); k = int(i); return H[k] + (H[k + 1] - H[k]) * (i - k)


# ---------------------------------------------------------------- Netze
FARBEN = dict(tritt=(.72, .71, .68), stoss=(.58, .57, .55), treppe=(.86, .84, .78), beton=(.66, .65, .62), rahmen=(.76, .74, .70), wand=(.50, .49, .47), bruestung=(.82, .81, .78), handlauf=(.25, .27, .29), platz=(.63, .62, .58), rolli=(.42, .50, .58))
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


# ---------------------------------------------------------------- Tribüne
SITZE, ROLLIS, BLOCKLISTE, MUENDER, HALBE = [], [], [], [], []     # Sitze je Block: (x, y, z, Blickwinkel, Reihe)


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
                for p, q in bereiche(fs, fb, d + .02):
                    w = teilen(p, q, d)
                    if not (platz and i == bis - 1): streifen("stoss", w, (d, vor), (d, yy))
                    streifen("rolli" if platz else "tritt", w, (d, yy), lambda f: (hinten(f), yy))
                # Treppe: die Stufe der Reihe und zwei Zwischenstufen
                for q0, q1 in ((a, fa), (fb, b)):
                    if tief((q0 + q1) / 2) < d + .05: continue
                    s = (y - vor) / 3; streifen("treppe", (q0, q1), (d, y), lambda f: (hinten(f), y)); streifen("stoss", (q0, q1), (d, vor), (d, y))
                    if i == 0: continue
                    for t in (1, 2): streifen("treppe", (q0, q1), (d - t * .28, y - t * s), (d - (t - 1) * .28, y - t * s)); streifen("stoss", (q0, q1), (d - t * .28, y - (t + 1) * s), (d - t * .28, y - t * s))
                if platz:
                    if i == bis - 1: continue
                    vorne = fa + (MUND[0] + .3) / r; breite = sum(ROLLI); n = int((fb - vorne) * r / breite)      # vor dem Zugang bleibt Platz
                    for q in range(n):
                        f = vorne + (fb - vorne) / 2 + (q - (n - 1) / 2) * breite / r
                        x, z = P(f - ROLLI[1] / 2 / r, d + .75); ROLLIS.append((x, yy, z, f)); x, z = P(f + ROLLI[0] / 2 / r, d + .75); sitze.append((x, yy, z, f, i))
                    continue
                for p, q in bereiche(fs, fb, d + REIHE + .15):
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
                if tief(a) < (i + 4) * REIHE: break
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


def schuessel():
    w = []
    for name, a, b in SEGMENTE: n = math.ceil((b - a) * radius((a + b) / 2, 50) / 4); w += [a + (b - a) * i / n for i in range(n)]
    w.append(w[0] + 2 * PI)
    # Brüstung vorn, massiv, und Wand bis zum Rasen
    for d, u, o in ((-.12, 0, ERSTE + .75), (.02, ERSTE, ERSTE + .75)): streifen("bruestung", w, (d, u), (d, o))
    streifen("bruestung", w, (-.12, ERSTE + .75), (.02, ERSTE + .75))
    # Krone auf dem Kreis
    aussen = lambda f: tief(f, KREIS + .4)
    streifen("bruestung", w, lambda f: (tief(f), oben(f) - 2.4), lambda f: (tief(f), oben(f))); streifen("bruestung", w, lambda f: (tief(f), oben(f)), lambda f: (aussen(f), oben(f)))
    streifen("bruestung", w, lambda f: (aussen(f), oben(f) - 3.2), lambda f: (aussen(f), oben(f))); streifen("handlauf", w, lambda f: (tief(f, KREIS + .2), oben(f) + .1), lambda f: (tief(f, KREIS + .2), oben(f) + .18))
    # Unterseite der Ränge
    hu = lambda d: lauf(d) - .65
    for i in range(BAND[0] + MUND[1], BAND[-1], 5): u, o = ((lambda f, j=j: (min(j * REIHE, tief(f)), hu(min(j * REIHE, tief(f))))) for j in (i, i + 5)); streifen("wand", w, u, o)
    # Terrasse hinter der obersten Reihe
    e = BAND[-1] * REIHE
    for a, b in ((0, PI), (PI, 2 * PI)):
        for p, q in bereiche(a, b, e + .05, 200):
            t = [p, *(f for f in w if p < f < q), q]; streifen("platz", t, (e, H[-1]), lambda f: (max(e, tief(f)), H[-1])); streifen("wand", t, (e, H[-1] - .65), lambda f: (max(e, tief(f)), H[-1] - .65))
    # Umläufe: Decke, Unterseite, Kante; dazu die Rückwand mit den Öffnungen der Zugänge
    for k, y in enumerate(EBENE):
        i = BAND[k] + MUND[1]; g = i * REIHE
        if k:
            teile = [[]]
            for f in w: teile[-1].append(f) if tief(f) >= g + 2 * REIHE else teile.append([])
            aus = lambda f: tief(f, KREIS + 2.6)
            for t in teile:
                if len(t) > 1: streifen("platz", t, (g, y), lambda f: (aus(f), y)); streifen("wand", t, (g, y - .5), lambda f: (aus(f), y - .5)); streifen("rahmen", t, lambda f: (aus(f), y - .5), lambda f: (aus(f), y + 1.1))
        auf = [(p, q) for p, q, h in MUENDER if abs(h - y) < .01]
        for (p, q), (p2, _) in zip(auf, auf[1:] + [(auf[0][0] + 2 * PI, 0)]):
            for u, o in bereiche(q, p2, g + 2 * REIHE, 40): streifen("wand", teilen(u, o, g), (g, y), (g, hu(g)))
    # Betonrahmen: gleichmäßig auf dem Kreis verteilt
    ort = [math.atan2(*P(f, tief(f))[::-1]) for f in w]
    for i in range(1, len(ort)):
        while ort[i] < ort[i - 1] - 1e-9: ort[i] += 2 * PI
    for k in range(BINDER):
        s = ort[0] + 2 * PI * (k + .5) / BINDER; j = max(i for i, l in enumerate(ort) if l <= s); j = min(j, len(w) - 2); f = w[j] + (w[j + 1] - w[j]) * (s - ort[j]) / (ort[j + 1] - ort[j]); t = tief(f)
        o = lambda d, y: (P(f, d)[0], y, P(f, d)[1])
        e = [i * REIHE for i in range(BAND[0] + MUND[1], BAND[-1], 10) if i * REIHE < t - 2] + ([BAND[-1] * REIHE] if t > BAND[-1] * REIHE + 2 else []) + [t]
        for c, d in zip(e, e[1:]): stab("rahmen", o(c, hu(c) - .7), o(d, hu(d) - .7), .7, 1.4)
        for i in STUETZEN:
            if i * REIHE < t - 5: stab("rahmen", o(i * REIHE, GELAENDE), o(i * REIHE, hu(i * REIHE) - 1.2), .9, .9)
        stab("rahmen", o(t + 2.0, GELAENDE), o(t + .3, oben(f) - 2.6), .9, 1.6)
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
    return dict(sitze=[pack(s) for s in SITZE], rolli=pack(ROLLIS), feld=[FX, FZ], innen=rand(-.05), kreis=KREIS, grube=rand(BAND[0] * REIHE + .1), gelaende=round(GELAENDE, 3), hoehen=[round(h, 3) for h in H], tiefe=tief(PI / 2), reihe=REIHE, b=[A, B], band=BAND, bank=BANK,
        ort=dict(vorn=platz_bei(q, 0), endzone=platz_bei(.05, 0), ecke=platz_bei((F1 + F2) / 2, 45), mitte=platz_bei(q, 36), oben=platz_bei(q, None), terrasse=z(q, tief(q) - 2.5, H[-1] + 1.7), endeoben=platz_bei(.05, None), zugang=z(f, (BAND[0] + MUND[1]) * REIHE + 2.5, EBENE[0] + 1.7), zugangziel=z(f, 0, EBENE[0] - 1.5), rolli=[ROLLIS[(n := min(range(len(ROLLIS)), key=lambda k: (ROLLIS[k][1] > EBENE[0] + .1, abs(ROLLIS[k][3] - PI / 2 - .02))))][0], ROLLIS[n][1] + 1.2, ROLLIS[n][2]]))


def zahlen():
    s = [sum(len(q) for q, (b, *_) in zip(SITZE, BLOCKLISTE) if b == k) for k in range(4)]; g = 2 * PI; n = 7200
    ab = [feldabstand(*P(g * i / n, 0)) for i in range(n)]; gew = [radius(g * i / n, 0) for i in range(n)]
    return dict(band=s, sitz=sum(s), rolli=len(ROLLIS), summe=sum(s) + len(ROLLIS), reihen=[REIHEN(PI / 2), REIHEN(0)], hoehe=[max(s[1] for q in SITZE for s in q), H[REIHEN(0) - 1]], rand=[oben(PI / 2), min(oben(g * i / n) for i in range(n))], gelaende=GELAENDE, engste=min(ab), mittel=sum(a * b for a, b in zip(ab, gew)) / sum(gew), seite=ABSTAND[1], ende=ABSTAND[0], durchmesser=2 * KREIS + .8, bloecke=len(SITZE), zugaenge=len(MUENDER))


def sicht():
    """C-Wert jeder Reihe rundherum: Sicht auf den nächsten Punkt des Feldrands."""
    c = []
    for n in range(720):
        f = 2 * PI * n / 720; d0 = feldabstand(*P(f, 0)) + .47
        for i in range(1, min(BAND[-1], int(tief(f) / REIHE))): e, d = H[i] + AUGE, d0 + i * REIHE; c.append((e - e / d * REIHE - H[i - 1] - AUGE, i, f))
    return c


def pruefen():
    z = zahlen(); c = sicht(); w = [x[0] for x in c]; ok = lambda b, t: print("ok    " if b else "FEHLER", t) or b; r = []
    je = max(sum(1 for s in q if s[4] == i) for q in SITZE for i in {s[4] for s in q})
    r.append(ok(67000 <= z["summe"] <= 70500, f"Plätze {z['summe']}: Bänder {z['band']}, Rollstuhl {z['rolli']}"))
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
    r.append(ok(all(math.hypot(x, zz) < KREIS for x, y, zz, *_ in alle), "alle Plätze innerhalb des Kreises")); r.append(ok(z["rand"][1] - H[REIHEN(0) - 1] > 1.1 and min(oben(k / 500) - lauf(tief(k / 500)) for k in range(785)) >= 1.1, f"Rand schwingt um {z['rand'][0] - z['rand'][1]:.1f} m, Brüstung überall mindestens 1,1 m; Terrasse bis {tief(PI / 2) - BAND[-1] * REIHE:.1f} m tief; {min(tief(k / 500) for k in range(785)) / REIHE:.1f} an der schmalsten Stelle, {tief(0) / REIHE:.1f} hinter der Endzone"))
    kopf = H[BAND[0] + MUND[1]] - .45 - EBENE[0], H[BAND[1] + MUND[1]] - .45 - EBENE[1]; r.append(ok(min(kopf) >= 2.1, f"Durchgangshöhe der Zugänge {kopf[0]:.2f} und {kopf[1]:.2f} m"))
    return all(r)


# ---------------------------------------------------------------- Pläne
def svg_schnitt():
    kom = lambda v, n=1: f"{v:.{n}f}".replace(".", ","); X = KREIS + 14; hoch = 86
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-X:.1f} -74 {2 * X:.1f} {2 * hoch}" font-family="Helvetica,Arial,sans-serif"><title>Querschnitt und Längsschnitt, 1 Einheit = 1 m</title><rect x="{-X:.1f}" y="-74" width="{2 * X:.1f}" height="{2 * hoch}" fill="#eef3f6"/>']
    for nr, (f, start, feld, name, wo) in enumerate(((PI / 2, B, FZ, "Quer durchs Feld: die Längsseiten", ABSTAND[1]), (0, A, FX, "Längs durchs Feld: hinter den Endzonen", ABSTAND[0]))):
        v = nr * hoch; t = tief(f); N = REIHEN(f)
        L = lambda p, fl="none", c="#222", w=.15, x="": o.append(f'<polyline points="{" ".join(f"{a:.2f},{v - b:.2f}" for a, b in p)}" fill="{fl}" stroke="{c}" stroke-width="{w}" {x}/>')
        T = lambda x, y, s, g=2.6, c="#222", an="middle": o.append(f'<text x="{x:.1f}" y="{v - y:.1f}" font-size="{g}" text-anchor="{an}" fill="{c}">{s}</text>')
        k = start + BAND[0] * REIHE; L([(-X, -10), (-X, GELAENDE), (-k, GELAENDE), (-start, 0), (start, 0), (k, GELAENDE), (X, GELAENDE), (X, -10)], "#cdbd9f", "#7d6d50"); L([(-feld, .1), (feld, .1)], c="#3f8a2c", w=.9)
        for s in (-1, 1):
            p = [(s * start, 0)]
            for i in range(N): p += [(s * (start + i * REIHE), H[i]), (s * (start + (i + 1) * REIHE), H[i])]
            e = start + t; p += [(s * e, H[N - 1]), (s * e, oben(f)), (s * (e + .4), oben(f)), (s * (e + .4), oben(f) - 3)] + [(s * (start + i * REIHE), H[i] - .9) for i in range(N - 1, 0, -6)] + [(s * start, 0)]; L(p, "#8d9298", "#333")
            o.extend(f'<circle cx="{s * (start + i * REIHE + .5):.2f}" cy="{v - H[i] - 1.1:.2f}" r=".24" fill="#2f5d50"/>' for i in range(N))
            for i in STUETZEN:
                if i * REIHE < t - 5: L([(s * (start + i * REIHE), GELAENDE), (s * (start + i * REIHE), lauf(i * REIHE) - 1)], c="#777", w=.6)
            L([(s * (e + 2), GELAENDE), (s * (e + .3), oben(f) - 2)], c="#777", w=.9)
            for q, y in enumerate(EBENE):
                g = (BAND[q] + MUND[1]) * REIHE
                if q and t > g + 2 * REIHE: L([(s * (start + g), y - .2), (s * (e + 2.6), y - .2), (s * (e + 2.6), y + 1.1)], c="#444", w=.4)
        L([(start + (N - 1) * REIHE + .5, H[N - 1] + AUGE), (feld, 0)], c="#b3261e", w=.14, x='stroke-dasharray=".9 .7"')
        L([(-start, 3.4), (-feld, 3.4)], c="#b3261e", w=.2); T(-(start + feld) / 2, 4.4, f"{kom(wo)} m", 2, "#b3261e"); T(0, 60, name, 3.6); T(0, 54.5, f"{N} Reihen, oberste {kom(H[N - 1], 0)} m über dem Rasen", 2.8); T(0, 2, "Spielfeld", 2.4)
    L([(-10, -7), (10, -7)], w=.3); T(0, -6.2, "20 m", 2); return "\n".join(o + ["</svg>"])


def svg_grundriss():
    X = KREIS + 12; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-X:.1f} {-X:.1f} {2 * X:.1f} {2 * X:.1f}" font-family="Helvetica,Arial,sans-serif"><title>Grundriss, 1 Einheit = 1 m</title><rect x="{-X:.1f}" y="{-X:.1f}" width="{2 * X:.1f}" height="{2 * X:.1f}" fill="#e4e0d4"/><circle r="{KREIS + 2.6}" fill="#c9c5ba" stroke="#777" stroke-width=".3"/>']
    R = lambda d, f, c="none", w=.3: o.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (" ".join("%.2f,%.2f" % P(k * PI / 180, min(d, tief(k * PI / 180))) for k in range(360)), f, c, w))
    T = lambda x, z, t, g=3.4, c="#fff": o.append(f'<text x="{x}" y="{z:.1f}" font-size="{g}" text-anchor="middle" fill="{c}">{t}</text>')
    R(999, "#d8d2c4", "#777", .3)
    for k, c in zip((3, 2, 1, 0), ("#1f463c", "#2f5d50", "#457566", "#5d8f80")): R(BAND[k] * REIHE, c, "#f1ede0", .4)
    R(0, "#cfc8b4", "#333", .4)
    for band in range(4):
        for f in blockgrenzen(band)[:-1]:
            d0, d1 = (0, *BAND)[band] * REIHE, min(BAND[band] * REIHE, tief(f))
            if d1 > d0: (a, b), (c, d) = P(f, d0), P(f, d1); o.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="#f1ede0" stroke-width="1.2"/>')
    for f0, f1, y in MUENDER: d = BAND[min(range(3), key=lambda k: abs(EBENE[k] - y))] * REIHE; o.append('<polygon points="%s" fill="#222"/>' % " ".join("%.2f,%.2f" % P(f, e) for f, e in ((f0, d), (f1, d), (f1, d + 4), (f0, d + 4))))
    v = 6 * FUSS; o.append(f'<rect x="{-FX - v:.2f}" y="{-FZ - v:.2f}" width="{2 * (FX + v):.2f}" height="{2 * (FZ + v):.2f}" fill="#fff"/><rect x="{-FX:.2f}" y="{-FZ:.2f}" width="{2 * FX:.2f}" height="{2 * FZ:.2f}" fill="#4f9a3a"/>')
    yd = 3 * FUSS; o.extend(f'<line x1="{x * yd:.2f}" y1="{-FZ:.2f}" x2="{x * yd:.2f}" y2="{FZ:.2f}" stroke="#fff" stroke-width="{.5 if abs(x) == 50 else .25}"/>' for x in range(-50, 51, 10))
    g = (0, *BAND[:3], REIHEN(PI / 2))
    for u, e in zip(g, g[1:]): m = (u + e) / 2 * REIHE; T(0, -(B + m + .6), "Reihe", 2.2); T(0, -(B + m - 2.4), f"{u + 1} bis {e}", 2.2)
    o.append(f'<path d="M{-X + 6:.1f} {X - 6:.1f}h20" stroke="#222" stroke-width=".6"/>'); T(round(-X + 16, 1), X - 8, "20 m", 3, "#222"); return "\n".join(o + ["</svg>"])


tribuene(); schuessel()
if __name__ == "__main__":
    if "--pruefen" in sys.argv: sys.exit(0 if pruefen() else 1)
    g = glb(); (HIER / "Footballstadion.glb").write_bytes(g); (HIER / "Footballstadion Schnitt.svg").write_text(svg_schnitt(), encoding="utf-8"); (HIER / "Footballstadion Grundriss.svg").write_text(svg_grundriss(), encoding="utf-8")
    v = HIER / "ansicht_vorlage.html"
    if v.exists(): (HIER / "Footballstadion_3D.html").write_text(v.read_text(encoding="utf-8").replace("@@GLB@@", base64.b64encode(g).decode()).replace("@@DATEN@@", json.dumps(daten(), separators=(",", ":"))).replace("@@ZAHLEN@@", json.dumps(zahlen())), encoding="utf-8")
    print("Dreiecke:", sum(len(d) for _, d in TEILE.values()), f"{len(g) / 1e6:.1f} MB", "Plätze:", zahlen()["summe"])
