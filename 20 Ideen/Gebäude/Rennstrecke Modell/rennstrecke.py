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
BOX_PLAETZE, BOX_PLATZ_LAENGE = 43, 9.0
BOX_EIN, BOX_VON, BOX_BIS, BOX_AUS = -430.0, -285.0, 140.0, 240.0  # Meter ab Start/Ziel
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


def baue():
    S = linie(0, OVAL_LAENGE)
    aus = lambda s: -innen(s)
    gx = gy = 3000
    TEILE.append(("Gelaende", (.36, .50, .27), [(-gx, -gy, -.3), (gx, -gy, -.3), (gx, gy, -.3), (-gx, gy, -.3)], [(0, 1, 2), (0, 2, 3)]))
    band("Oval", (.27, .28, .30), [quer(s, innen(s), 0) for s in S], [quer(s, aus(s), aussen_hoehe(s)) for s in S])
    band("Apron", (.40, .41, .43), [quer(s, innen(s) + APRON, 0) for s in S], [quer(s, innen(s), 0) for s in S])
    # Mauer: Innenseite, Krone, Rückseite, dann Böschung
    m0 = [quer(s, aus(s), aussen_hoehe(s)) for s in S]
    m1 = [quer(s, aus(s), aussen_hoehe(s) + MAUER_HOEHE) for s in S]
    m2 = [quer(s, aus(s) - MAUER_DICKE, aussen_hoehe(s) + MAUER_HOEHE) for s in S]
    m3 = [quer(s, aus(s) - MAUER_DICKE, aussen_hoehe(s)) for s in S]
    for n, a, b in (("Mauer innen", m0, m1), ("Mauer Krone", m1, m2), ("Mauer aussen", m2, m3)):
        band(n, (.93, .93, .91), a, b)
    band("Boeschung", (.42, .56, .31), m3, [quer(s, aus(s) - MAUER_DICKE - 2 * aussen_hoehe(s) - 1, -.3) for s in S])
    # Boxengasse
    P = linie(BOX_EIN, BOX_AUS)
    band("Boxengasse", (.55, .56, .58), [quer(s, box_d(s) + box_b(s) / 2, .03) for s in P], [quer(s, box_d(s) - box_b(s) / 2, .03) for s in P])
    W = linie(BOX_VON, BOX_BIS)
    wd = BOX_ABSTAND - BOX_BREITE / 2 - .5
    w0, w1 = [quer(s, wd, -.3) for s in W], [quer(s, wd, 1.0) for s in W]
    w2, w3 = [quer(s, wd - .4, 1.0) for s in W], [quer(s, wd - .4, -.3) for s in W]
    for a, b in ((w0, w1), (w1, w2), (w2, w3)): band("Boxenmauer", (.93, .93, .91), a, b)
    ps = box_start()
    d1 = BOX_ABSTAND + BOX_BREITE / 2; d0 = d1 - 4.5
    for i in range(BOX_PLAETZE + 1):
        s = ps + i * BOX_PLATZ_LAENGE
        band("Standplatzlinie", (1, .82, .1), [quer(s, d1, .08), quer(s + .2, d1, .08)], [quer(s, d0, .08), quer(s + .2, d0, .08)])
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
        band("Ziellinie", (1, 1, 1), [quer(s, innen(s), .06), quer(s + 1.2, innen(s), .06)],
             [quer(s, aus(s), aussen_hoehe(s) + .06), quer(s + 1.2, aus(s), aussen_hoehe(s) + .06)])


def box_start():
    return (BOX_VON + BOX_BIS - BOX_PLAETZE * BOX_PLATZ_LAENGE) / 2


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
            mats.append(dict(doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=lin + [1], metallicFactor=0, roughnessFactor=.95)))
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
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-560 -360 1120 720" font-family="Helvetica,Arial,sans-serif">',
         '<title>Lageplan Rennstrecke, 1 Einheit = 1 m</title><rect x="-560" y="-360" width="1120" height="720" fill="#e9f0e2"/>',
         f'<polygon points="{f(ring(lambda s: -innen(s) - MAUER_DICKE))}" fill="#222"/>',
         f'<polygon points="{f(ring(lambda s: -innen(s)))}" fill="#55585e"/>',
         f'<polygon points="{f(ring(innen))}" fill="#9a9da3"/>',
         f'<polygon points="{f(ring(lambda s: innen(s) + APRON))}" fill="#cfe0bf"/>',
         f'<polygon points="{f(box)}" fill="#b9bcc2" stroke="#777" stroke-width=".6"/>',
         f'<polyline points="{f(INF)}" fill="none" stroke="#fff" stroke-width="{INFIELD_BREITE + 1.6}"/>',
         f'<polyline points="{f(INF)}" fill="none" stroke="#c8372d" stroke-width="{INFIELD_BREITE}"/>']
    a, b = quer(0, innen(0) + APRON), quer(0, -innen(0) - 8)
    o.append(f'<line x1="{a[0]:.1f}" y1="{-a[1]:.1f}" x2="{b[0]:.1f}" y2="{-b[1]:.1f}" stroke="#fff" stroke-width="3"/>')
    def text(x, y, t, g=15, farbe="#1d2126", fett=""):
        o.append(f'<text x="{x:.0f}" y="{-y:.0f}" font-size="{g}" fill="{farbe}" text-anchor="middle" {fett}>{t}</text>')
    b = 'font-weight="700"'
    s1, s2 = A + UEBERGANG, A + UEBERGANG + C
    for n, s in ((1, s1 + C * .22), (2, s1 + C * .78), (3, -s1 - C * .78), (4, -s1 - C * .22)):
        x, y, _ = quer(s, -34); text(x, y - 6, f"T{n}", 20, fett=b)
    text(0, quer(0, -30)[1] - 8, "Start/Ziel, Fahrtrichtung →", 15, fett=b)
    text(0, YG + 22, "← Gegengerade", 15, fett=b)
    x, y, _ = quer(-75, BOX_ABSTAND + 22); text(x, y, f"Boxengasse, {BOX_PLAETZE} Plätze", 14)
    for k in KURVEN:
        (sx, sy), (mx, my) = k["scheitel"], k["mitte"]
        r = math.dist((sx, sy), (mx, my)); q = 21 / r
        x, y = sx + (sx - mx) * q, sy + (sy - my) * q
        if k["nr"] == 1: x, y = sx - 23, sy + 6
        if k["nr"] == len(INFIELD): x, y = sx - 26, sy - 20
        if k["nr"] in (len(INFIELD) + 1, len(INFIELD) + 4): y = YG + 24
        text(x, y - 5, str(k["nr"]), 15, "#a3231a", b)
    text(0, -332, "Rot: Infield-Kurs mit Kurvennummern. Norden ist oben.", 14)
    o.append('<path d="M-540 330v8h100v-8" fill="none" stroke="#1d2126" stroke-width="2"/>'); text(-490, -326, "100 m", 14)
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
        ("Schikane liegt zu dicht am Apron", m["Grünstreifen Schikane zum Apron (m)"] >= 10),
        ("Infield-Kurs liegt zu dicht an der Boxengasse", m["Freiraum Infield zur Boxengasse (m)"] >= 10)) if not ok]
    print("FEHLER: " + "; ".join(fehler) if fehler else "Alle Prüfungen bestanden.")
    return not fehler


def main():
    if "--pruefen" not in sys.argv:
        baue(); g = glb()
        (HIER / "Rennstrecke.glb").write_bytes(g)
        (HIER / "Lageplan.svg").write_text(svg(), encoding="utf-8")
        v = HIER / "ansicht_vorlage.html"
        if v.exists():
            (HIER / "Rennstrecke_3D.html").write_text(v.read_text(encoding="utf-8").replace("@@GLB@@", base64.b64encode(g).decode()), encoding="utf-8")
    sys.exit(0 if pruefen() else 1)


if __name__ == "__main__":
    main()
