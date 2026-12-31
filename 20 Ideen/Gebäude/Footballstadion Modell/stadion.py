#!/usr/bin/env python3
"""American-Football-Stadion: eine geschlossene, runde Schüssel ohne Dach.

Dieses Skript ist die Quelle des Stadions. Es braucht nur Python 3, keine Pakete.
    python3 stadion.py            baut Footballstadion.glb, die zwei Pläne und Footballstadion_3D.html
    python3 stadion.py --pruefen  rechnet Plätze, Abstände und Sichtlinien nach

Einheit Meter. x = längs zum Spielfeld, y = Höhe über dem Rasen, z = quer.
Ein Ort auf der Tribüne ist (f, d): f = Blickrichtung als Winkel um die Schüssel, d = Abstand von der ersten Reihe nach außen.
Der Grundriss besteht nur aus Kreisbögen mit gemeinsamen Tangenten, deshalb laufen alle Reihen exakt parallel. Geändert wird nur der Block MASSE.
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
REIHE, SITZ = 0.80, 0.50            # Tiefe einer Reihe, Breite eines Sitzes
ERSTE = 0.90                        # Höhe der ersten Reihe über dem Rasen
STUFE_MAX = 0.57                    # drei Stufen zu 19 cm
AUGE, C_MIN = 1.20, 0.06            # Augenhöhe im Sitzen; so weit sieht man mindestens über den Vordermann hinweg
BAND = (20, 48, 79)                 # Reihen: Unterteil bis 20, Mittelteil bis 48, Oberteil bis 79
GANG = 1.20                         # Breite der Treppen
MUND = (2.40, 5)                    # Zugang: Breite, Reihen tief; liegt neben der Treppe
ROLLI = (0.95, 0.50)                # Rollstuhlplatz und Platz der Begleitung daneben
BLOECKE = {"seite": (9, 9, 9), "ecke": (2, 4, 8), "ende": (4, 8, 8)}   # Blöcke je Bogen und Band
ROLLI_OBEN = 3                      # auf der oberen Ebene haben zwei von drei Blöcken eine Rollstuhlreihe
BINDER = 64                         # Betonrahmen rundherum
BRUESTUNG = 1.10
STUETZEN = (32, 43, 55, 67)         # Stützen stehen unter diesen Reihen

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


def teilen(a, b, d, laenge=3.0):
    """Zwischenpunkte auf dem Bogen von a bis b, eng genug, dass er rund aussieht."""
    n = max(1, math.ceil((b - a) / .085), min(6, math.ceil((b - a) * radius((a + b) / 2, d) / 14))); return [a + (b - a) * i / n for i in range(n + 1)]


ENGSTE = min(feldabstand(*P(2 * PI * i / 7200, 0)) for i in range(7200))


def stufen():
    """Höhe jeder Reihe: an der engsten Stelle rundherum bleibt die Sicht auf den Feldrand frei."""
    h = [ERSTE]
    for i in range(BAND[2] - 1):
        e, d = h[-1] + AUGE, ENGSTE + .45 + i * REIHE; h.append(h[-1] + min(STUFE_MAX, math.ceil(((e + C_MIN) * (d + REIHE) / d - e) * 200) / 200))
    return h


H = stufen(); TIEFE = BAND[2] * REIHE
EBENE = (H[BAND[0] - 1], H[BAND[1] - 1])   # die zwei Umläufe; der untere liegt auf Höhe des Geländes
GELAENDE = EBENE[0]

# ---------------------------------------------------------------- Netze
FARBEN = dict(tritt=(.72, .71, .68), stoss=(.58, .57, .55), treppe=(.86, .84, .78), beton=(.66, .65, .62), rahmen=(.76, .74, .70), wand=(.50, .49, .47), bruestung=(.82, .81, .78), handlauf=(.25, .27, .29), platz=(.63, .62, .58), rolli=(.42, .50, .58))
TEILE = {}


def viereck(farbe, *q):
    p, f = TEILE.setdefault(farbe, ([], [])); n = len(p); p += q; f += [(n, n + 1, n + 2), (n, n + 2, n + 3)]


def streifen(farbe, w, unten, oben):
    """Band entlang der Winkel w zwischen zwei Linien (d, y)."""
    p, f = TEILE.setdefault(farbe, ([], [])); n = len(p)
    for a in w:
        for d, y in (unten, oben): x, z = P(a, d); p.append((x, y, z))
    for i in range(len(w) - 1): k = n + 2 * i; f += [(k, k + 1, k + 3), (k, k + 3, k + 2)]


def stab(farbe, a, b, w, h):
    """Balken von a nach b; w waagerecht, h senkrecht dazu."""
    v = [b[i] - a[i] for i in range(3)]; l = math.hypot(*v); v = [q / l for q in v]; q = (0, 1, 0) if abs(v[1]) < .95 else (1, 0, 0)
    s = [v[1] * q[2] - v[2] * q[1], v[2] * q[0] - v[0] * q[2], v[0] * q[1] - v[1] * q[0]]; m = math.hypot(*s); s = [t / m for t in s]; u = [s[1] * v[2] - s[2] * v[1], s[2] * v[0] - s[0] * v[2], s[0] * v[1] - s[1] * v[0]]
    e = [[tuple(k[t] + s[t] * w / 2 * i + u[t] * h / 2 * j for t in range(3)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k in (a, b)]
    for i in range(4): j = (i + 1) % 4; viereck(farbe, e[0][i], e[0][j], e[1][j], e[1][i])
    viereck(farbe, *e[0]); viereck(farbe, *e[1])


def reihe_vorn(i): return i * REIHE


# ---------------------------------------------------------------- Tribüne
SITZE, ROLLIS, BLOCKLISTE, MUENDER = [], [], [], []     # Sitze je Block: (x, y, z, Blickwinkel)


def blockgrenzen(band):
    g = []
    for name, a, b in SEGMENTE:
        n = BLOECKE[name][band]; g += [a + (b - a) * k / n for k in range(n)]
    return g + [g[0] + 2 * PI]


def tribuene():
    for band in range(3):
        von, bis = (0, *BAND)[band], BAND[band]; g = blockgrenzen(band)
        for k, (a, b) in enumerate(zip(g, g[1:])):
            sitze = []; m = (a + b) / 2; rolli = band == 0 or (band == 1 and k % ROLLI_OBEN)
            for i in range(von, bis):
                r = radius(m, i * REIHE + .5); fa, fb = a + GANG / 2 / r, b - GANG / 2 / r; d, y = reihe_vorn(i), H[i]; vor = H[i - 1] if i else 0
                loch = band > 0 and i < von + MUND[1]; fs = fa + MUND[0] / r if loch else fa
                platz = rolli and i >= bis - 2
                yy = H[bis - 1] if platz else y; w = teilen(fs, fb, d)
                if not (platz and i == bis - 1): streifen("stoss", w, (d, vor), (d, yy))
                streifen("rolli" if platz else "tritt", w, (d, yy), (d + REIHE, yy))
                # Treppe: die Stufe der Reihe und zwei Zwischenstufen
                for n_, (q0, q1) in enumerate(((a, fa), (fb, b))):
                    s = (y - vor) / 3; e = REIHE / 3
                    if i == von and band: viereck("treppe", *[(P(f, d_)[0], y, P(f, d_)[1]) for f, d_ in ((q0, d), (q1, d), (q1, d + REIHE), (q0, d + REIHE))]); streifen("stoss", (q0, q1), (d, vor), (d, y)); continue
                    streifen("treppe", (q0, q1), (d, y), (d + REIHE, y)); streifen("stoss", (q0, q1), (d, vor), (d, y))
                    if i == 0: continue
                    for t in (1, 2): streifen("treppe", (q0, q1), (d - t * .27, y - t * s), (d - (t - 1) * .27, y - t * s)); streifen("stoss", (q0, q1), (d - t * .27, y - (t + 1) * s), (d - t * .27, y - t * s))
                if platz:
                    if i == bis - 1: continue
                    vorne = fa + (MUND[0] + .3) / r; breite = sum(ROLLI); n = int((fb - vorne) * r / breite)      # vor dem Zugang bleibt Platz
                    for q in range(n):
                        f = vorne + (fb - vorne) / 2 + (q - (n - 1) / 2) * breite / r
                        x, z = P(f - ROLLI[1] / 2 / r, d + .75); ROLLIS.append((x, yy, z, f)); x, z = P(f + ROLLI[0] / 2 / r, d + .75); sitze.append((x, yy, z, f, i))
                    continue
                n = int((fb - fs) * r / SITZ + 1e-6); mitte = (fs + fb) / 2
                for q in range(n): f = mitte + (q - (n - 1) / 2) * SITZ / r; x, z = P(f, d + .5); sitze.append((x, y, z, f, i))
            SITZE.append(sitze); BLOCKLISTE.append((band, k, m))
            if band: zugang(a, von, m)


def zugang(a, von, m):
    """Einschnitt neben der Treppe: stufenlos auf Höhe des Umlaufs, mit Wänden und Brüstung."""
    d0, d1, y = von * REIHE, (von + MUND[1]) * REIHE, H[von - 1]; r = radius(m, d0 + 2); f0 = a + GANG / 2 / r; f1 = f0 + MUND[0] / r; MUENDER.append((f0, f1, y))
    streifen("platz", (f0, f1), (d0, y), (d1 + 5, y))
    for f, s in ((f0, 1), (f1, -1)):
        for k in range(MUND[1]):
            i = von + k; q = [P(f, i * REIHE), P(f, (i + 1) * REIHE)]; o = H[i] + BRUESTUNG
            viereck("bruestung", (q[0][0], y, q[0][1]), (q[1][0], y, q[1][1]), (q[1][0], o, q[1][1]), (q[0][0], o, q[0][1]))
    i = von + MUND[1]; oben = H[i] + BRUESTUNG; unten = H[i] - .45; a_, b_ = P(f0, d1), P(f1, d1); viereck("bruestung", (a_[0], unten, a_[1]), (b_[0], unten, b_[1]), (b_[0], oben, b_[1]), (a_[0], oben, a_[1]))


def rundum(n=144): return [2 * PI * i / n + F1 * 0 for i in range(n + 1)]


def schuessel():
    w = sorted({round(f, 6) for s, a, b in SEGMENTE for f in teilen(a, b, 40)} | {round(SEGMENTE[-1][2], 6)})
    # Brüstung vorn, massiv, und Wand bis zum Rasen
    for d, u, o in ((-.12, 0, ERSTE + .75), (.02, ERSTE, ERSTE + .75)): streifen("bruestung", w, (d, u), (d, o))
    streifen("bruestung", w, (-.12, ERSTE + .75), (.02, ERSTE + .75))
    # Krone
    o = H[-1] + 1.5; streifen("bruestung", w, (TIEFE, H[-1]), (TIEFE, o)); streifen("bruestung", w, (TIEFE, o), (TIEFE + .3, o)); streifen("bruestung", w, (TIEFE + .3, H[-1] - 1.2), (TIEFE + .3, o))
    # Unterseite der Ränge und Decken der Umläufe
    e = [i for i in range(BAND[0] + MUND[1], BAND[2] + 1, 5)]
    if e[-1] != BAND[2]: e.append(BAND[2])
    hu = lambda i: H[min(i, BAND[2] - 1)] - .55
    for i, j in zip(e, e[1:]): streifen("wand", w, (i * REIHE, hu(i)), (j * REIHE, hu(j)))
    g2 = (BAND[1] + MUND[1]) * REIHE
    streifen("platz", w, (g2, EBENE[1]), (TIEFE + 2.5, EBENE[1])); streifen("wand", w, (g2, EBENE[1] - .5), (TIEFE + 2.5, EBENE[1] - .5)); streifen("rahmen", w, (TIEFE + 2.5, EBENE[1] - .5), (TIEFE + 2.5, EBENE[1] + 1.1))
    # Rückwände der Umläufe mit den Öffnungen der Zugänge
    for band in (0, 1):
        i = BAND[band] + MUND[1]; d = i * REIHE; y = EBENE[band]; auf = [(p, q) for p, q, h in MUENDER if abs(h - y) < .01]
        for (p, q), (p2, _) in zip(auf, auf[1:] + [(auf[0][0] + 2 * PI, 0)]): streifen("wand", teilen(q, p2, d), (d, y), (d, hu(i)))
    # Betonrahmen: Riegel unter den Rängen, Stützen, Köpfe an der Krone
    laenge = [0]
    for a, b in zip(w, w[1:]): laenge.append(laenge[-1] + math.dist(P(a, TIEFE), P(b, TIEFE)))
    for k in range(BINDER):
        s = laenge[-1] * (k + .5) / BINDER; j = max(i for i, l in enumerate(laenge) if l <= s); f = w[j] + (w[j + 1] - w[j]) * (s - laenge[j]) / (laenge[j + 1] - laenge[j])
        o = lambda d, y: (P(f, d)[0], y, P(f, d)[1])
        for i, j in zip(e, e[1:]): stab("rahmen", o(i * REIHE, hu(i) - .7), o(j * REIHE, hu(j) - .7), .7, 1.4)
        for i in STUETZEN: stab("rahmen", o(i * REIHE, GELAENDE), o(i * REIHE, hu(i) - 1.2), .8, .8)
        stab("rahmen", o(TIEFE + 1.6, GELAENDE), o(TIEFE + .1, H[-1] + .4), .9, 1.5)
        stab("rahmen", o(g2 + .3, EBENE[1] - .9), o(TIEFE + 2.3, EBENE[1] - .9), .6, .8)
    # Handläufe an der Krone und am oberen Umlauf
    for d, y in ((TIEFE + .15, H[-1] + 1.62), (TIEFE + 2.5, EBENE[1] + 1.2)): streifen("handlauf", w, (d, y), (d, y + .07))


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


def daten():
    m = MUENDER[8]; f = (m[0] + m[1]) / 2; o = lambda f, i, h=AUGE: [round(P(f, i * REIHE + .5)[0], 2), round(H[i] + h, 2), round(P(f, i * REIHE + .5)[1], 2)]
    z = lambda f, d, y: [round(P(f, d)[0], 2), round(y, 2), round(P(f, d)[1], 2)]
    return dict(sitze=[pack(s) for s in SITZE], rolli=pack(ROLLIS), feld=[FX, FZ], innen=rand(-.05), aussen=rand(TIEFE + 16), grube=rand(BAND[0] * REIHE + .1), gelaende=round(GELAENDE, 3), hoehen=[round(h, 3) for h in H], tiefe=TIEFE, reihe=REIHE, ebene=EBENE, b=[A, B], band=BAND, bank=BANK,
        ort=dict(vorn=o(PI / 2 + .012, 0), endzone=o(.05, 0), ecke=o((F1 + F2) / 2, 58), mitte=o(PI / 2 + .012, 36), oben=o(PI / 2 + .012, BAND[2] - 1), endeoben=o(.05, 68), zugang=z(f, (BAND[0] + MUND[1]) * REIHE + 2.5, EBENE[0] + 1.7), zugangziel=z(f, 0, EBENE[0] - 1.5), rolli=o(PI / 2 + .02, BAND[0] - 1, 1.2)))


def zahlen():
    s = [sum(len(q) for q, (b, *_) in zip(SITZE, BLOCKLISTE) if b == k) for k in range(3)]; g = 2 * PI
    u = lambda d: sum((b - a) * radius((a + b) / 2, d) for _, a, b in SEGMENTE); n = 7200
    ab = [feldabstand(*P(g * i / n, 0)) for i in range(n)]; gew = [radius(g * i / n, 0) for i in range(n)]
    return dict(band=s, sitz=sum(s), rolli=len(ROLLIS), summe=sum(s) + len(ROLLIS), reihen=BAND[2], hoehe=H[-1], gelaende=GELAENDE, engste=min(ab), mittel=sum(a * b for a, b in zip(ab, gew)) / sum(gew), seite=ABSTAND[1], ende=ABSTAND[0], umfang=u(0), aussen=[2 * (A + TIEFE + .3), 2 * (B + TIEFE + .3)], bloecke=len(SITZE), zugaenge=len(MUENDER))


def sicht():
    """C-Wert jeder Reihe rundherum: Sicht auf den nächsten Punkt des Feldrands."""
    c = []
    for n in range(720):
        f = 2 * PI * n / 720; d0 = feldabstand(*P(f, 0)) + .45
        for i in range(1, BAND[2]): e, d = H[i] + AUGE, d0 + i * REIHE; v = H[i - 1] + AUGE; c.append((v and e - (e) / d * REIHE - v, i, f))
    return c


def pruefen():
    z = zahlen(); c = sicht(); w = [x[0] for x in c]; ok = lambda b, t: print("ok    " if b else "FEHLER", t) or b; r = []
    je = max(sum(1 for s in q if s[4] == i) for q in SITZE for i in {s[4] for s in q})
    r.append(ok(69500 <= z["summe"] <= 70500, f"Plätze {z['summe']}: Bänder {z['band']}, Rollstuhl {z['rolli']}"))
    r.append(ok(z["engste"] >= MINDEST, f"engste Stelle {z['engste']:.2f} m, nötig {MINDEST:.2f} m; Mittel {z['mittel']:.2f} m; Mittellinie {z['seite']} m, Endzone {z['ende']} m"))
    r.append(ok(ABSTAND[1] - BANK >= 2.5, f"hinter der Bank {ABSTAND[1] - BANK:.2f} m bis zur Wand"))
    r.append(ok(min(w) >= C_MIN - .001, f"C-Wert {min(w) * 1000:.0f} bis {max(w) * 1000:.0f} mm, Median {sorted(w)[len(w) // 2] * 1000:.0f} mm, ab 90 mm {sum(x >= .09 for x in w) / len(w):.0%}"))
    s = [b - a for a, b in zip(H, H[1:])]; r.append(ok(max(s) <= STUFE_MAX + 1e-6, f"Stufen {min(s):.3f} bis {max(s):.3f} m, Neigung bis {math.degrees(math.atan(max(s) / REIHE)):.1f}°, im Mittel {math.degrees(math.atan((H[-1] - H[0]) / REIHE / (BAND[2] - 1))):.1f}°"))
    r.append(ok(je <= 28, f"höchstens {je} Sitze zwischen zwei Treppen")); soll = 36 + math.ceil((z["summe"] - 5000) / 200); r.append(ok(z["rolli"] >= soll, f"Rollstuhlplätze {z['rolli']}, nach ADA nötig {soll}"))
    alle = [s for q in SITZE for s in q]; orte = {}; eng = 9
    for x, y, zz, *_ in alle: orte.setdefault((round(x), round(zz)), []).append((x, y, zz))
    for x, y, zz, *_ in alle[::7]: eng = min([eng] + [math.dist((x, y, zz), q) for i in (-1, 0, 1) for j in (-1, 0, 1) for q in orte.get((round(x) + i, round(zz) + j), []) if q != (x, y, zz)])
    r.append(ok(eng > .49, f"kleinster Sitzabstand {eng:.3f} m"))
    m = [math.hypot(x, y + AUGE, zz) for x, y, zz, *_ in alle]; print(f"       weitester Platz zur Feldmitte {max(m):.0f} m, im Mittel {sum(m) / len(m):.0f} m; zum Feldrand im Mittel {sum(feldabstand(s[0], s[2]) for s in alle) / len(alle):.0f} m"); print("      ", {k: v if not isinstance(v, float) else round(v, 2) for k, v in z.items()})
    kopf = H[BAND[0] + MUND[1]] - .45 - EBENE[0], H[BAND[1] + MUND[1]] - .45 - EBENE[1]; r.append(ok(min(kopf) >= 2.1, f"Durchgangshöhe der Zugänge {kopf[0]:.2f} und {kopf[1]:.2f} m"))
    return all(r)


# ---------------------------------------------------------------- Pläne
def svg_schnitt():
    x1 = B + TIEFE + 18; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-x1:.1f} -56 {2 * x1:.1f} 72" font-family="Helvetica,Arial,sans-serif"><title>Querschnitt an der Mittellinie, 1 Einheit = 1 m</title><rect x="{-x1:.1f}" y="-56" width="{2 * x1:.1f}" height="72" fill="#eef3f6"/>']
    L = lambda p, f="none", c="#222", w=.15, x="": o.append(f'<polyline points="{" ".join(f"{a:.2f},{-b:.2f}" for a, b in p)}" fill="{f}" stroke="{c}" stroke-width="{w}" {x}/>')
    T = lambda x, y, t, g=2.4, a="middle", c="#222": o.append(f'<text x="{x:.1f}" y="{-y:.1f}" font-size="{g}" text-anchor="{a}" fill="{c}">{t}</text>')
    kom = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
    k = B + BAND[0] * REIHE; L([(-x1, -15), (-x1, GELAENDE), (-k, GELAENDE), (-B, 0), (B, 0), (k, GELAENDE), (x1, GELAENDE), (x1, -15)], "#cdbd9f", "#7d6d50"); L([(-FZ, .1), (FZ, .1)], c="#3f8a2c", w=.9)
    for s in (-1, 1):
        p = [(s * B, 0)]
        for i, y in enumerate(H): p += [(s * (B + i * REIHE), y), (s * (B + (i + 1) * REIHE), y)]
        e = B + TIEFE; p += [(s * (e + .3), H[-1] + 1.5), (s * (e + .3), H[-1] - 1)] + [(s * (B + i * REIHE), H[i] - .9) for i in range(BAND[2] - 1, 0, -6)] + [(s * B, 0)]; L(p, "#8d9298", "#333")
        o.extend(f'<circle cx="{s * (B + i * REIHE + .5):.2f}" cy="{-(y + 1.1):.2f}" r=".24" fill="#2f5d50"/>' for i, y in enumerate(H))
        for i in STUETZEN: L([(s * (B + i * REIHE), GELAENDE), (s * (B + i * REIHE), H[i] - 1)], c="#777", w=.6)
        L([(s * (e + 1.6), GELAENDE), (s * (e + .1), H[-1])], c="#777", w=.8); L([(s * (B + (BAND[1] + 1) * REIHE), EBENE[1] - .2), (s * (e + 2.5), EBENE[1] - .2), (s * (e + 2.5), EBENE[1] + 1.1)], c="#444", w=.4)
        T(s * (e - 9), GELAENDE + 2, "Umlauf 1", 1.9); T(s * (e - 5.5), EBENE[1] + 2, "Umlauf 2", 1.9)
    for i, c in ((0, "#b3261e"), (BAND[2] - 1, "#b3261e")): L([(B + i * REIHE + .5, H[i] + AUGE), (FZ, 0)], c=c, w=.14, x='stroke-dasharray=".9 .7"')
    L([(-B, 3.2), (-FZ, 3.2)], c="#b3261e", w=.2); T(-(B + FZ) / 2, 4.2, f"{kom(ABSTAND[1])} m", 1.9, c="#b3261e"); T(0, 2, "Spielfeld", 2.4)
    T(-B - 26, 40, f"{BAND[2]} Reihen in einem Zug,", 2.6); T(-B - 26, 36.6, f"oberste Reihe {kom(H[-1])} m über dem Rasen", 2.6); T(0, -9, f"Der Rasen liegt {kom(GELAENDE)} m unter dem Gelände", 2.4)
    L([(-10, -12.6), (10, -12.6)], w=.3); T(0, -12, "20 m", 1.8); return "\n".join(o + ["</svg>"])


def svg_grundriss():
    X, Z = A + TIEFE + 14, B + TIEFE + 14; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-X:.1f} {-Z:.1f} {2 * X:.1f} {2 * Z:.1f}" font-family="Helvetica,Arial,sans-serif"><title>Grundriss, 1 Einheit = 1 m</title><rect x="{-X:.1f}" y="{-Z:.1f}" width="{2 * X:.1f}" height="{2 * Z:.1f}" fill="#e4e0d4"/>']
    R = lambda d, f, c="none", w=.3: o.append(f'<polygon points="{" ".join(f"{x},{z}" for x, z in rand(d, 240))}" fill="{f}" stroke="{c}" stroke-width="{w}"/>')
    T = lambda x, z, t, g=3.4, c="#fff": o.append(f'<text x="{x}" y="{z}" font-size="{g}" text-anchor="middle" fill="{c}">{t}</text>')
    R(TIEFE + 2.5, "#c9c5ba", "#777"); farben = ("#5d8f80", "#457566", "#2f5d50")
    for k in (2, 1, 0): R(BAND[k] * REIHE, farben[k], "#f1ede0", .5)
    R(0, "#cfc8b4", "#333", .4)
    for band in range(3):
        for f in blockgrenzen(band)[:-1]: (a, b), (c, d) = P(f, (0, *BAND)[band] * REIHE), P(f, BAND[band] * REIHE); o.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="#f1ede0" stroke-width="1.2"/>')
    for f0, f1, y in MUENDER: d = (BAND[0] if y == EBENE[0] else BAND[1]) * REIHE; o.append('<polygon points="%s" fill="#222"/>' % " ".join("%.2f,%.2f" % P(f, e) for f, e in ((f0, d), (f1, d), (f1, d + 4), (f0, d + 4))))
    v = 6 * FUSS; o.append(f'<rect x="{-FX - v:.2f}" y="{-FZ - v:.2f}" width="{2 * (FX + v):.2f}" height="{2 * (FZ + v):.2f}" fill="#fff"/><rect x="{-FX:.2f}" y="{-FZ:.2f}" width="{2 * FX:.2f}" height="{2 * FZ:.2f}" fill="#4f9a3a"/>')
    yd = 3 * FUSS; o.extend(f'<line x1="{x * yd:.2f}" y1="{-FZ:.2f}" x2="{x * yd:.2f}" y2="{FZ:.2f}" stroke="#fff" stroke-width="{.5 if abs(x) == 50 else .25}"/>' for x in range(-50, 51, 10))
    for d, t in ((8, "1 bis 20"), (30, "21 bis 48"), (55, "49 bis 79")): T(0, -(B + d + 1), "Reihe", 2.2); T(0, -(B + d - 2), t, 2.2)
    o.append(f'<path d="M{-X + 6:.1f} {Z - 6:.1f}h20" stroke="#222" stroke-width=".6"/>'); T(round(-X + 16, 1), round(Z - 8, 1), "20 m", 3, "#222"); return "\n".join(o + ["</svg>"])


tribuene(); schuessel()
if __name__ == "__main__":
    if "--pruefen" in sys.argv: sys.exit(0 if pruefen() else 1)
    g = glb(); (HIER / "Footballstadion.glb").write_bytes(g); (HIER / "Footballstadion Schnitt.svg").write_text(svg_schnitt(), encoding="utf-8"); (HIER / "Footballstadion Grundriss.svg").write_text(svg_grundriss(), encoding="utf-8")
    v = HIER / "ansicht_vorlage.html"
    if v.exists(): (HIER / "Footballstadion_3D.html").write_text(v.read_text(encoding="utf-8").replace("@@GLB@@", base64.b64encode(g).decode()).replace("@@DATEN@@", json.dumps(daten(), separators=(",", ":"))).replace("@@ZAHLEN@@", json.dumps(zahlen())), encoding="utf-8")
    print("Dreiecke:", sum(len(d) for _, d in TEILE.values()), f"{len(g) / 1e6:.1f} MB", "Plätze:", zahlen()["summe"])
