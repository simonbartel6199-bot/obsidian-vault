"""Parkanlage rund um das Stadion: Wege mit Laternen, Bäume, Bänke, Orangerie, Palmenhaus, Pavillons, Gastronomie und Spielplätze. Wird von stadion.py aufgerufen.

Alles, was sich oft wiederholt (Bäume, Laternen, Bänke, Tische, Hecken, Zaun), ist ein Muster in MUSTER und steht mit seinen Orten in ORTE;
die 3D-Ansicht setzt es ein. Gebäude, Wege und Wasser liegen im Modell und tragen dort den Zusatz p_. Ein Ort ist (Grad, Radius) um die Feldmitte."""
import base64, math, random, struct

import bahnhof, form

PI = math.pi
# ---------------------------------------------------------------- MASSE
PLATZ, INNEN, AUSSEN, ZAUN = 176.0, 190.0, 350.0, 408.0      # Vorplatz, innerer und äußerer Rundweg, Zaun: Radien
RUNDWEG, ALLEE, PFAD = 8.0, 16.0, 3.6                        # Breiten
ACHSE = (8.0, 22.0)                                          # Hauptachse: zwei Bahnen von 14 m, dazwischen Beete
TORE = (0, 45, 90, 135, 180, 225, 270, 315)                  # Alleen führen von den Stadiontoren nach außen
SERVICE = 205.0                                              # Straße zur Rampe
ORANGERIE = (275.0, -92.0, 96.0, 14.0)                       # Mitte x, z, Länge, Tiefe; Front nach Süden (z+)
PALMENHAUS = (278.0, 92.0, 28.0, 25.0)                       # Mitte x, z, Breite und Höhe des Mittelbaus
TEICH = (112.5, 284.0, 58.0, 33.0)                           # Mitte, Halbachsen quer und längs zum Radius
SPIEL = (67.5, 280.0, 29.0); WIESE = (157.5, 286.0, 40.0); ROSEN = (247.5, 275.0, 31.0); MARKT = (292.5, 268.0, 28.0); WALD = (190.5, 296.0, 17.0); LABYRINTH = (322.5, 250.0, 21.0); STAUDEN = (37.5, 250.0, 17.0)
FARBEN = dict(weg=(.80, .74, .62), wegrand=(.62, .59, .52), platte=(.80, .77, .70), zebra=(.95, .95, .92), strasse=(.36, .37, .38), rasen2=(.42, .58, .30), teich=(.20, .42, .46), ufer=(.60, .56, .42), sand=(.88, .80, .60), rinde=(.52, .36, .24), kunst=(.62, .30, .24),
              putz1=(.95, .88, .70), putz2=(.80, .87, .80), putz3=(.93, .80, .72), kupfer=(.40, .62, .54), schiefer=(.30, .33, .38), scheibe=(.30, .42, .48), gewaechs=(.66, .84, .82), eisen=(.86, .90, .84), eisengruen=(.15, .30, .25), sprosse=(.94, .93, .88), erde=(.36, .27, .19), hecke=(.20, .38, .18),
              laub1=(.33, .52, .22), laub2=(.42, .60, .26), laub3=(.27, .45, .20), blut=(.44, .20, .20), birke=(.56, .69, .33), nadel=(.16, .34, .22), eibe=(.17, .33, .17), bluete=(.95, .72, .78), palme=(.30, .52, .24), stamm=(.36, .28, .21), weiss=(.93, .92, .88), schwarz=(.12, .13, .14),
              rot=(.78, .20, .18), gelb=(.95, .76, .22), blau=(.24, .42, .66), lila=(.50, .34, .62), rosa=(.92, .52, .62), orange=(.93, .54, .18), **bahnhof.FARBEN, terra=(.70, .40, .26), strahl=(.86, .94, .97), schirm1=(.95, .92, .82), schirm2=(.18, .37, .31))
MUSTER, ORTE = {}, {}; TEILE = {}; WEGE, BAUTEN, LAMPEN, KONFLIKTE = [], [], [], []
N = 460; RASTER = bytearray((2 * N) ** 2)                    # ein Feld je Quadratmeter
RASEN, WEG, BAU, WASSER, SPIELT, BEET, FREI, BAUM = range(8)
ZUF = random.Random(31)


def pp(grad, r): t = math.radians(grad); return r * math.cos(t), r * math.sin(t)
def ort(x, z, blick): t = math.radians(blick); return S.rahmen_ort((x, z), (-math.sin(t), math.cos(t)), (math.cos(t), math.sin(t)))
def zelle(x, z): i, j = int(x + N), int(z + N); return i + 2 * N * j if 0 <= i < 2 * N and 0 <= j < 2 * N else None
def bei(x, z): k = zelle(x, z); return RASTER[k] if k is not None else FREI


def frei(x, z, r, sperr=(WEG, BAU, WASSER, SPIELT, BEET, FREI)):
    """Ist im Umkreis r nur Rasen? Geprüft auf Ringen, das reicht bei Feldern von einem Meter."""
    if bei(x, z) in sperr: return False
    for q in range(1, math.ceil(r) + 1):
        q = min(q, r); m = max(6, int(6 * q))
        if any(bei(x + q * math.cos(2 * PI * i / m), z + q * math.sin(2 * PI * i / m)) in sperr for i in range(m)): return False
    return True


def marke(x, z, art, name=""):
    k = zelle(x, z)
    if k is None: return
    alt = RASTER[k]
    if art in (BAU, WASSER, SPIELT) and alt in (WEG, BAU, WASSER, SPIELT) and alt != art and name: KONFLIKTE.append((name, alt, round(x), round(z)))
    if art == WEG or alt in (RASEN, FREI) or art == BAU: RASTER[k] = art


def marke_kreis(x, z, r, art, name=""):
    n = math.ceil(r)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if i * i + j * j <= r * r: marke(x + i, z + j, art, name)


def marke_recht(o, u0, u1, n0, n1, art, name=""):
    a, b = math.ceil((u1 - u0) / .6), math.ceil((n1 - n0) / .6); s = set()
    for i in range(a + 1):
        for j in range(b + 1): x, _, z = o(u0 + (u1 - u0) * i / a, n0 + (n1 - n0) * j / b, 0); s.add((math.floor(x) + .5, math.floor(z) + .5))
    for x, z in s: marke(x, z, art, name)


def setze(art, x, z, blick=None, s=1.0, y=0.0):
    """Ein Muster aufstellen; blick in Grad ist die Richtung der Vorderseite."""
    ORTE.setdefault(art, []).append((x, z, y, math.radians(ZUF.uniform(0, 360) if blick is None else blick), s))


# ---------------------------------------------------------------- Formen
def fladen(farbe, pts, y):
    """Ebene Fläche um ihren Mittelpunkt."""
    m = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts); n = len(pts)
    for i in range(0, n, 2): a, b, c = pts[i], pts[(i + 1) % n], pts[(i + 2) % n]; viereck(farbe, (m[0], y, m[1]), (a[0], y, a[1]), (b[0], y, b[1]), (c[0], y, c[1]))


def kreis(x, z, r, n=32): return [(x + r * math.cos(2 * PI * i / n), z + r * math.sin(2 * PI * i / n)) for i in range(n)]


def ringband(farbe, x, z, r0, r1, y0, y1, n=36, von=0, bis=360):
    for i in range(n):
        a, b = (math.radians(von + (bis - von) * j / n) for j in (i, i + 1)); p = lambda t, r, y: (x + r * math.cos(t), y, z + r * math.sin(t)); viereck(farbe, p(a, r0, y0), p(b, r0, y0), p(b, r1, y1), p(a, r1, y1))


def glatt(p, schritt=3.0):
    """Weiche Kurve durch alle Punkte (Catmull-Rom)."""
    q = [p[0], *p, p[-1]]; l = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(1, round(math.dist(b, c) / schritt))
        for i in range(n): t = i / n; l.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return l + [p[-1]]


def linie(p, w=0.0):
    """Punkte einer Linie, um w nach rechts versetzt, mit Richtung."""
    r = []
    for i, (x, z) in enumerate(p):
        a, b = p[max(0, i - 1)], p[min(len(p) - 1, i + 1)]; l = math.dist(a, b) or 1; q = (b[0] - a[0]) / l, (b[1] - a[1]) / l; r.append((x - q[1] * w, z + q[0] * w, *q))
    return r


def weg(p, breite, lampe="laterne", abstand=26.0, baenke=True, kurve=True, name="Pfad"):
    p = glatt(p) if kurve else p; h = breite / 2
    for farbe, b, y in (("wegrand", h + .28, G - .105), ("weg", h, G - .09)):
        l, r = linie(p, -b), linie(p, b)
        for i in range(len(p) - 1): viereck(farbe, (l[i][0], y, l[i][1]), (l[i + 1][0], y, l[i + 1][1]), (r[i + 1][0], y, r[i + 1][1]), (r[i][0], y, r[i][1]))
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]; n = max(1, math.ceil(math.dist(a, b) / .7)); m = math.ceil(breite / .7); l = math.dist(a, b) or 1; q = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        for j in range(n + 1):
            for k in range(m + 1): t, w = j / n, (h - .15) * (2 * k / m - 1); marke(a[0] + (b[0] - a[0]) * t - q[1] * w, a[1] + (b[1] - a[1]) * t + q[0] * w, WEG)
    WEGE.append(dict(p=p, breite=breite, lampe=lampe, abstand=abstand, baenke=baenke, name=name, laenge=sum(math.dist(a, b) for a, b in zip(p, p[1:]))))


def entlang(p, abstand, start, versatz):
    """Orte alle `abstand` Meter an der Linie, seitlich versetzt; dazu die Blickrichtung zum Weg hin."""
    s, ziel = 0.0, start; l = linie(p)
    for a, b in zip(l, l[1:]):
        d = math.dist(a[:2], b[:2])
        while ziel <= s + d and d > 0:
            t = (ziel - s) / d; q = b[2:]; x, z = a[0] + (b[0] - a[0]) * t - q[1] * versatz, a[1] + (b[1] - a[1]) * t + q[0] * versatz; s_ = 1 if versatz > 0 else -1; yield x, z, math.degrees(math.atan2(-q[0] * s_, q[1] * s_)); ziel += abstand
        s += d


# ---------------------------------------------------------------- Muster
def muster(name, nah, fern=None):
    """Baut eine Form im eigenen Achsenkreuz (u quer, n nach vorn) und legt sie als nahe und ferne Fassung ab."""
    m = []
    for f in (nah, fern or nah): S.TEILE = {}; f(lambda u, n, y: (u, y, n)); m.append(S.TEILE)
    MUSTER[name] = m


T_ = (1 + 5 ** .5) / 2
ECKEN = [(a, b * T_, 0) for a in (-1, 1) for b in (-1, 1)] + [(0, a, b * T_) for a in (-1, 1) for b in (-1, 1)] + [(b * T_, 0, a) for a in (-1, 1) for b in (-1, 1)]
FLAECHEN = [(i, j, k) for i in range(12) for j in range(i) for k in range(j) if all(abs(math.dist(ECKEN[a], ECKEN[b]) - 2) < .01 for a, b in ((i, j), (j, k), (i, k)))]


def ballen(farbe, o, u, n, y, r, hoch=1.0, z=None, rau=.16):
    """Unregelmäßiger Laubballen aus 20 Dreiecken."""
    z = z or ZUF; p = [tuple(c / 1.902 * (1 + z.uniform(-rau, rau)) for c in e) for e in ECKEN]
    for i, j, k in FLAECHEN: a, b, c = (o(u + r * p[t][0], n + r * p[t][2], y + r * hoch * p[t][1]) for t in (i, j, k)); viereck(farbe, a, b, c, c)


def rohr(farbe, o, pts, r, seg=5):
    for (u0, n0, y0, r0), (u1, n1, y1, r1) in zip([(*p, q) for p, q in zip(pts, r)], [(*p, q) for p, q in zip(pts[1:], r[1:])]):
        for i in range(seg): a, b = 2 * PI * i / seg, 2 * PI * (i + 1) / seg; viereck(farbe, *(o(u + q * math.cos(t), n + q * math.sin(t), y) for u, n, y, q, t in ((u0, n0, y0, r0, a), (u0, n0, y0, r0, b), (u1, n1, y1, r1, b), (u1, n1, y1, r1, a))))


def baum(h, r, farben, ballenzahl, hoch=1.0, stamm="stamm", d=.24, ansatz=.3, saat=1):
    """Laubbaum: Stamm, zwei Äste und mehrere Laubballen."""
    def nah(o):
        z = random.Random(saat); m = h * (ansatz + 1) / 2; rohr(stamm, o, [(0, 0, 0), (.05, 0, h * ansatz), (0, .1, h * .7)], (d * 1.25, d * .85, d * .3)); H_ = h * (1 - ansatz) / 2
        for w in (z.uniform(0, 2), z.uniform(3, 5)): rohr(stamm, o, [(0, 0, h * ansatz * .9), (r * .5 * math.cos(w), r * .5 * math.sin(w), h * .55)], (d * .5, d * .2), 4)
        ballen(farben[0], o, 0, 0, m + H_ * .25, r * .74, H_ * .78 / (r * .74) * hoch, z)
        for i in range(ballenzahl): w = 2 * PI * i / ballenzahl + z.uniform(-.3, .3); q = r * z.uniform(.45, .62); y = m + H_ * z.uniform(-.55, .3); ballen(farben[(i + 1) % len(farben)], o, q * math.cos(w), q * math.sin(w), y, r * z.uniform(.42, .54), H_ * .5 / (r * .5) * hoch, z)
    def fern(o): z = random.Random(saat); m = h * (ansatz + 1) / 2; H_ = h * (1 - ansatz) / 2; rohr(stamm, o, [(0, 0, 0), (0, 0, h * .5)], (d, d * .6), 3); ballen(farben[0], o, 0, 0, m, r * .95, H_ / r, z, .2)
    return nah, fern


def zirkel(o, farbe, r0, y0, r1, y1, n=6, u=0, v=0): U.schmuck.drehform(farbe, o, u, v, [(r0, y0), (r1, y1)], n, 0, False)


def tannenbaum(o, stufen=4, seg=7):
    rohr("stamm", o, [(0, 0, 0), (0, 0, 3)], (.24, .2))
    for i in range(stufen): a = 1.6 + i * 9.6 / stufen; r = 3.1 * (1 - i / stufen) + .5; zirkel(o, "nadel", r, a, .05, a + 13.4 / stufen * 1.25, seg); zirkel(o, "nadel", r, a, r * .3, a + .25, seg)


def palmbaum(h, topf):
    def f(o):
        z = random.Random(5); y = 0
        if topf: zirkel(o, "terra", .42, 0, .55, .7, 8); zirkel(o, "erde", .5, .66, .02, .67, 8); y = .6
        rohr("stamm", o, [(0, 0, y), (.1, .05, y + h * .5), (.05, .15, y + h)], (.17, .13, .11))
        for i in range(9):
            w = 2 * PI * i / 9; c, s = math.cos(w), math.sin(w); L = h * .28 + 1.0; q = [(0, y + h, .05), (L * .45, y + h + .55 * L * .45, .34), (L * .85, y + h + .1, .28), (L, y + h - .5 * L * .5, .03)]
            for (a, b, e), (a2, b2, e2) in zip(q, q[1:]): viereck("palme", o(a * c - e * s, a * s + e * c, b), o(a * c + e * s, a * s - e * c, b), o(a2 * c + e2 * s, a2 * s - e2 * c, b2), o(a2 * c - e2 * s, a2 * s + e2 * c, b2))
    return f


def blumen(farben, h=.42):
    def f(o):
        z = random.Random(len(farben) * 7 + len(farben[0]))
        for i in range(14): u, n = z.uniform(-.5, .5), z.uniform(-.5, .5); y = h * z.uniform(.7, 1.1); viereck("laub3", o(u - .12, n, 0), o(u + .12, n, 0), o(u + .05, n + .04, y), o(u - .05, n + .04, y)); r = .075; viereck(farben[i % len(farben)], o(u - r, n, y), o(u, n + r, y + .03), o(u + r, n, y), o(u, n - r, y + .05))
    return f


def bank(o):
    K = U.kiste
    for s in (-.72, .72): K("eisengruen", o, s - .03, s + .03, -.22, .26, 0, .05); U.stab_("eisengruen", o(s, .2, 0), o(s, .16, .42), .05, .05); U.stab_("eisengruen", o(s, -.2, 0), o(s, -.27, .92), .05, .05); U.stab_("eisengruen", o(s, -.2, .62), o(s, .24, .62), .05, .04); U.stab_("eisengruen", o(s, .24, .62), o(s, .18, .42), .05, .04)
    for i in range(4): K("holz", o, -.9, .9, -.17 + i * .11, -.08 + i * .11, .42, .46)
    for i in range(3): K("holz", o, -.9, .9, -.27 - i * .02, -.23 - i * .02, .54 + i * .13, .64 + i * .13)


def bank_fern(o): U.kiste("holz", o, -.9, .9, -.17, .25, .38, .46); viereck("holz", o(-.9, -.25, .52), o(.9, -.25, .52), o(.9, -.29, .9), o(-.9, -.29, .9))


def laterne(o):
    """Parklaterne für die schmalen Wege: gusseiserner Mast mit sechseckigem Glas und geschwungenem Haken in der Linie des Jugendstils."""
    D = U.schmuck.drehform; D("eisengruen", o, 0, 0, [(.2, 0), (.2, .12), (.12, .3), (.14, .6), (.06, .8), (.045, 3.0), (.09, 3.06), (.05, 3.14)], 6, 0, False); D("gold", o, 0, 0, [(.07, 2.2), (.1, 2.25), (.07, 2.3)], 6, 0, False)
    U.stab_("eisengruen", o(-.32, 0, 2.86), o(.32, 0, 2.86), .04, .04); D("lichtwarm", o, 0, 0, [(.13, 3.16), (.24, 3.62)], 6, 0, False); D("eisengruen", o, 0, 0, [(.31, 3.62), (.2, 3.8), (.05, 3.98), (.05, 4.08), (.0, 4.14)], 6, 0, False)


def laterne_fern(o): U.kiste("eisengruen", o, -.06, .06, -.06, .06, 0, 3.15); U.kiste("lichtwarm", o, -.18, .18, -.18, .18, 3.16, 3.62); U.kiste("eisengruen", o, -.24, .24, -.24, .24, 3.62, 3.85)


def kandelaber(o): U.schmuck.kandelaber(o, 0, 0)
def kandelaber_fern(o):
    h = U.schmuck.KANDELABER; U.kiste("stein", o, -.45, .45, -.45, .45, 0, .95); U.kiste("bronze", o, -.12, .12, -.12, .12, .95, h - .5); U.stab_("bronze", o(-.6, -.6, h - 1.5), o(.6, .6, h - 1.5), .07, .07); U.stab_("bronze", o(.6, -.6, h - 1.5), o(-.6, .6, h - 1.5), .07, .07)
    for u, n, y, r in ((0, 0, h - .5, .26), (.58, .58, h - 1.1, .22), (-.58, .58, h - 1.1, .22), (.58, -.58, h - 1.1, .22), (-.58, -.58, h - 1.1, .22)): U.kiste("lichtwarm", o, u - r, u + r, n - r, n + r, y, y + 2 * r)


def tisch(schirm):
    def f(o):
        zirkel(o, "sprosse", .42, .72, .01, .74, 8); U.kiste("eisengruen", o, -.03, .03, -.03, .03, 0, 2.5 if schirm else .72)
        for a, b in ((-.75, 0), (.75, 0), (0, -.75), (0, .75)): U.kiste("eisengruen", o, a - .19, a + .19, b - .19, b + .19, .4, .45); q = 1.25; U.kiste("eisengruen", o, a * q - .19 * (b != 0) - .02, a * q + .19 * (b != 0) + .02, b * q - .19 * (a != 0) - .02, b * q + .19 * (a != 0) + .02, 0, .88)
        if schirm:
            for i in range(8): a, b = PI / 4 * i, PI / 4 * (i + 1); viereck(("schirm1", schirm)[i % 2], o(1.6 * math.cos(a), 1.6 * math.sin(a), 2.25), o(1.6 * math.cos(b), 1.6 * math.sin(b), 2.25), o(0, 0, 2.8), o(0, 0, 2.8)); viereck(("schirm1", schirm)[i % 2], o(1.6 * math.cos(a), 1.6 * math.sin(a), 2.25), o(1.6 * math.cos(b), 1.6 * math.sin(b), 2.25), o(1.6 * math.cos(b), 1.6 * math.sin(b), 2.08), o(1.6 * math.cos(a), 1.6 * math.sin(a), 2.08))
    return f


def zaun(o):
    """Ein Feld Zaun, 3 m: Pfosten mit Spitze, zwei Riegel, Stäbe."""
    K = U.kiste; K("eisengruen", o, -1.56, -1.44, -.06, .06, 0, 2.2); zirkel(o, "gold", .08, 2.2, .0, 2.45, 4, -1.5)
    for y in (.25, 1.75): K("eisengruen", o, -1.5, 1.5, -.025, .025, y, y + .05)
    for i in range(1, 16): u = -1.5 + i * .1875; viereck("eisengruen", o(u - .014, 0, .1), o(u + .014, 0, .1), o(u + .014, 0, 1.98), o(u - .014, 0, 1.98))
def zaun_fern(o):
    U.kiste("eisengruen", o, -1.56, -1.44, -.06, .06, 0, 2.2)
    for y in (.25, 1.75): viereck("eisengruen", o(-1.5, 0, y), o(1.5, 0, y), o(1.5, 0, y + .06), o(-1.5, 0, y + .06))
    for i in range(1, 8): u = -1.5 + i * .375; viereck("eisengruen", o(u - .02, 0, .1), o(u + .02, 0, .1), o(u + .02, 0, 1.98), o(u - .02, 0, 1.98))


def alle_muster():
    global viereck
    muster("linde", *baum(13.5, 4.3, ("laub1", "laub2", "laub3"), 6, saat=3)); muster("eiche", *baum(14.5, 6.6, ("laub3", "laub1"), 8, d=.42, ansatz=.24, saat=4)); muster("ahorn", *baum(12.5, 4.8, ("laub2", "laub1"), 6, saat=6)); muster("buche", *baum(14, 5.6, ("blut",), 7, d=.36, ansatz=.22, saat=8))
    muster("birke", *baum(11.5, 2.9, ("birke",), 5, 1.1, "weiss", .15, .28, 9)); muster("kirsche", *baum(6.2, 3.3, ("bluete",), 6, stamm="stamm", d=.17, ansatz=.3, saat=11)); muster("weide", *weide()); muster("fichte", tannenbaum, lambda o: tannenbaum(o, 2, 5))
    muster("busch", lambda o: [ballen(f, o, u, n, y, r, .8) for f, u, n, y, r in (("laub3", 0, 0, .8, 1.1), ("laub1", .8, .3, .6, .8), ("laub3", -.7, .4, .6, .85))], lambda o: ballen("laub3", o, 0, 0, .7, 1.35, .7))
    muster("kegel", lambda o: (U.kiste("eibe", o, -.55, .55, -.55, .55, 0, .3), zirkel(o, "eibe", .72, .3, .04, 3.1, 8))); muster("kugel", lambda o: (rohr("stamm", o, [(0, 0, 0), (0, 0, 1.5)], (.07, .06)), ballen("eibe", o, 0, 0, 1.95, .72, 1, None, .03)))
    muster("orange", lambda o: (U.kiste("sprosse", o, -.45, .45, -.45, .45, .06, .85), U.kiste("eisengruen", o, -.48, .48, -.48, .48, .7, .78), rohr("stamm", o, [(0, 0, .8), (0, 0, 1.9)], (.06, .05)), ballen("laub3", o, 0, 0, 2.5, .85, 1, None, .06), [ballen("orange", o, .84 * math.cos(w), .84 * math.sin(w), 2.5 + .35 * math.sin(3 * w), .09) for w in (0, 1.1, 2.3, 3.4, 4.6, 5.5)]))
    muster("palme", palmbaum(7.5, False)); muster("palme2", palmbaum(3.0, True)); muster("farn", palmbaum(.5, False))
    muster("rose", blumen(("rot", "rosa", "rot"), .6)); muster("tulpe", blumen(("gelb", "orange"))); muster("lavendel", blumen(("lila", "lila", "blau"), .5)); muster("margerite", blumen(("weiss", "gelb", "weiss"))); muster("schilf", lambda o: [viereck("laub2", o(u, n, 0), o(u + .07, n, 0), o(u + .12, n + .1, h), o(u + .1, n + .1, h)) for u, n, h in ((ZUF.uniform(-.6, .6), ZUF.uniform(-.6, .6), ZUF.uniform(.9, 1.9)) for _ in range(12))])
    muster("bank", bank, bank_fern); muster("laterne", laterne, laterne_fern); muster("kandelaber", kandelaber, kandelaber_fern); muster("tisch", tisch(None)); muster("schirmtisch", tisch("schirm2")); muster("schirmtisch2", tisch("rot")); muster("zaun", zaun, zaun_fern)
    muster("korb", lambda o: (zirkel(o, "eisengruen", .22, .1, .27, .85, 8), zirkel(o, "gold", .29, .85, .29, .92, 8)))
    muster("biertisch", lambda o: (U.kiste("holz", o, -1.1, 1.1, -.25, .25, .72, .76), [U.kiste("holz", o, -1.1, 1.1, a - .13, a + .13, .42, .46) for a in (-.6, .6)], [U.kiste("eisengruen", o, s - .03, s + .03, -.6, .6, 0, .42) for s in (-.8, .8)], [U.kiste("eisengruen", o, s - .03, s + .03, -.2, .2, .42, .72) for s in (-.8, .8)]))
    muster("rad", lambda o: [U.stab_("metall", o(u, -.4, 0), o(u, -.4, .8), .05, .05) or U.stab_("metall", o(u, -.4, .8), o(u, .4, .8), .05, .05) or U.stab_("metall", o(u, .4, .8), o(u, .4, 0), .05, .05) for u in (-1.6, -.8, 0, .8, 1.6)])


def weide():
    nah0, _ = baum(9.5, 4.6, ("birke", "laub2"), 5, .8, d=.4, ansatz=.36, saat=12)
    def nah(o):
        nah0(o); z = random.Random(2)
        for i in range(26): w = 2 * PI * i / 26; r = z.uniform(3.2, 4.9); a, b = w - .11, w + .11; y = z.uniform(5.6, 6.8); viereck("birke", o(r * math.cos(a), r * math.sin(a), y), o(r * math.cos(b), r * math.sin(b), y), o(1.08 * r * math.cos(w + .04), 1.08 * r * math.sin(w + .04), z.uniform(.7, 1.9)), o(1.08 * r * math.cos(w - .04), 1.08 * r * math.sin(w - .04), z.uniform(.7, 1.9)))
    return nah, lambda o: (rohr("stamm", o, [(0, 0, 0), (0, 0, 5)], (.4, .3), 3), ballen("birke", o, 0, 0, 5.4, 4.8, .82))


# ---------------------------------------------------------------- Bausteine für Gebäude
def seite(o, b, t, k):
    """Achsenkreuz einer Hausseite: 0 vorn, 1 links, 2 hinten, 3 rechts; dazu halbe Breite. Die Wand liegt dort bei n = 0."""
    return ((lambda u, n, y: o(u, t + n, y)), b) if k == 0 else ((lambda u, n, y: o(-b - n, u, y)), t) if k == 1 else ((lambda u, n, y: o(-u, -t - n, y)), b) if k == 2 else ((lambda u, n, y: o(b + n, -u, y)), t)


def bogenwand(farbe, o, u0, u1, y0, y1, mitten, hb, ys, tuer=(), sockel=.8, glas="scheibe", rund=True, tief=.35, sprossen=2):
    """Wand mit hohen Fenstern oder Türen, oben rund oder gerade; ys = Höhe, in der der Bogen beginnt."""
    kanten = [u0] + [x for m in mitten for x in (m - hb, m + hb)] + [u1]; q = lambda c, a, b, y, z, n=0: viereck(c, o(a, n, y), o(b, n, y), o(b, n, z), o(a, n, z))
    for a, b in zip(kanten[::2], kanten[1::2]):
        if b - a > .01: q(farbe, a, b, y0, y1)
    for i, m in enumerate(mitten):
        unten = y0 if i in tuer else y0 + sockel; seg = 8 if rund else 1; f = lambda x: ys + (math.sqrt(max(0, hb * hb - x * x)) if rund else 0); x = [-hb * math.cos(PI * j / seg) for j in range(seg + 1)]
        if unten > y0: q(farbe, m - hb, m + hb, y0, unten); viereck("stein", o(m - hb - .1, .12, unten), o(m + hb + .1, .12, unten), o(m + hb + .1, -tief, unten), o(m - hb - .1, -tief, unten)); q("stein", m - hb - .1, m + hb + .1, unten - .16, unten, .12)
        for a, b in zip(x, x[1:]): viereck(farbe, o(m + a, 0, f(a)), o(m + b, 0, f(b)), o(m + b, 0, y1), o(m + a, 0, y1)); viereck("stein", o(m + a, 0, f(a)), o(m + b, 0, f(b)), o(m + b, -tief, f(b)), o(m + a, -tief, f(a))); glas and viereck(glas, o(m + a, -tief, unten), o(m + b, -tief, unten), o(m + b, -tief, f(b)), o(m + a, -tief, f(a)))
        for s in (-hb, hb): viereck("stein", o(m + s, 0, unten), o(m + s, -tief, unten), o(m + s, -tief, ys), o(m + s, 0, ys))
        for j in range(1, sprossen + 1 if glas else 0): x_ = -hb + 2 * hb * j / (sprossen + 1); q("sprosse", m + x_ - .04, m + x_ + .04, unten, f(x_), -tief + .04)
        for y in (ys, (unten + ys) / 2) if glas else (): q("sprosse", m - hb, m + hb, y - .04, y + .04, -tief + .045)
        if rund: U.schmuck.bogen("stein", lambda u, n, y, m=m: o(m + u, n, y), ys, hb, hb + .22, 0, .08, 8); U.schmuck.kiste("stein", o, m - .16, m + .16, 0, .16, ys + hb - .05, ys + hb + .45)


def rechteck(farbe, o, profil, kappe=True, rippe=None, abstand=2.0, kante=None):
    """Umlaufende Flächen durch Rechtecke (halbe Breite, halbe Tiefe, Höhe): Gesimse, Mansarddächer, Gewächshauskuppeln. rippe = Farbe der Sprossen."""
    ecke = lambda p: [o(-p[0], -p[1], p[2]), o(p[0], -p[1], p[2]), o(p[0], p[1], p[2]), o(-p[0], p[1], p[2])]; mitte = lambda a, b, t: tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
    for p, q in zip(profil, profil[1:]):
        a, b = ecke(p), ecke(q)
        for i in range(4):
            j = (i + 1) % 4; viereck(farbe, a[i], a[j], b[j], b[i])
            if rippe:
                n = max(2, round(2 * profil[0][i % 2] / abstand))
                for k in range(n): U.stab_(rippe, mitte(a[i], a[j], k / n), mitte(b[i], b[j], k / n), .16 if k == 0 else .07, .16 if k == 0 else .07)
        if rippe:
            for i in range(4): U.stab_(rippe, b[i], b[(i + 1) % 4], .1, .1)
    if kappe: viereck(farbe, *ecke(profil[-1]))


def gesims(o, b, t, y, h=.5, vor=.35, farbe="stein"): rechteck(farbe, o, [(b, t, y), (b + vor * .4, t + vor * .4, y + .1), (b + vor * .4, t + vor * .4, y + h * .5), (b + vor, t + vor, y + h * .7), (b + vor, t + vor, y + h)])


def gelaender(farbe, o, u0, u1, n, y0, y1, schritt=.5):
    U.kiste(farbe, o, u0, u1, n - .12, n + .12, y1 - .14, y1); m = max(2, round((u1 - u0) / schritt))
    for i in range(m + 1): u = u0 + (u1 - u0) * i / m; U.kiste(farbe, o, u - .07, u + .07, n - .07, n + .07, y0, y1 - .14)


def schild(o, u, n, y, blick, text, w=4.0, h=.55): U.SCHILDER.append((*o(u, n, y), math.radians(blick), w, h, text, 1))


def haus(name, x, z, blick, b, t, h, stil, putz, achsen, dach, terrasse=11.0, art="Café"):
    """Freistehendes Haus mit hohen Fenstern ringsum, Mansarddach und Terrasse davor. stil: jugend (runder Giebel, Glasvordach) oder historie (Dreiecksgiebel, Ecktürme)."""
    o = ort(x, z, blick); D = U.schmuck.drehform; g = G + .16; B2, T2 = b / 2, t / 2; oben = g + h
    U.kiste("platte", o, -B2 - .5, B2 + .5, -T2 - .5, T2 + .5, G - .15, g); marke_recht(o, -B2, B2, -T2, T2, BAU, name)
    if terrasse: U.kiste("platte", o, -B2, B2, T2 + .5, T2 + terrasse, G - .15, G - .02); marke_recht(o, -B2, B2, T2 + 1, T2 + terrasse, WEG)
    for k in range(4):
        w, hb = seite(o, B2, T2, k); n = achsen if k % 2 == 0 else max(1, round(achsen * t / b)); m = [-hb + 2 * hb * (i + .5) / n for i in range(n)]; f = min(1.25, hb / n * .66); bogenwand(putz, w, -hb, hb, g, oben, m, f, oben - f - .95, tuer=(n // 2,) if k in (0, 2) else ())
        for u in (-hb, hb): U.kiste("stein", w, u - .28, u + .28, 0, .14, g, oben)
        if stil == "jugend":       # goldene Bänder zwischen den Fenstern, wie an Wiener Häusern der Jahrhundertwende
            for i in range(n + 1): u = -hb + 2 * hb * i / n; s = min(1, max(-1, u / hb)) * .45; walze = U.schmuck.walze; walze("gold", w, u - s, oben - .75, .22, 0, .1, 10); [U.kiste("gold", w, u - s + v - .025, u - s + v + .025, 0, .05, oben - 2.6 - .5 * (v == 0), oben - .95) for v in (-.12, 0, .12)]
    viereck("holz", o(-B2, -T2, g + .01), o(B2, -T2, g + .01), o(B2, T2, g + .01), o(-B2, T2, g + .01)); gesims(o, B2, T2, oben, .55, .5); y = oben + .55; dh = min(T2 * .8, 4.2)
    rechteck(dach, o, [(B2 + .3, T2 + .3, y), (B2 - .5, T2 - .5, y + dh * .45), (B2 - 1.0, T2 - 1.0, y + dh * .8), (B2 - 1.5, T2 - 1.5, y + dh)]); gelaender("eisengruen", o, -B2 + 1.6, B2 - 1.6, T2 - 1.6, y + dh, y + dh + .5, 1.0); gelaender("eisengruen", o, -B2 + 1.6, B2 - 1.6, -T2 + 1.6, y + dh, y + dh + .5, 1.0)
    gb = min(3.6, B2 * .5); U.kiste(putz, o, -gb, gb, T2 - 1.4, T2 + .16, oben, oben + 1.9); U.schmuck.giebel(o, 0, gb + .3, oben + 1.9, 1.7 if stil == "jugend" else 1.5, T2 - 1.4, T2 + .5, stil == "jugend"); schild(o, 0, T2 + .2, oben + 1.05, blick, name, gb * 1.9, .85)
    if stil == "jugend":           # Glasvordach auf geschwungenen Armen
        for i in range(8): a, c = -gb + gb / 4 * i, -gb + gb / 4 * (i + 1); q = lambda u: T2 + 2.6 - .9 * (u / gb) ** 2; viereck("gewaechs", o(a, T2, g + 3.35), o(c, T2, g + 3.35), o(c, q(c), g + 3.05), o(a, q(a), g + 3.05)); U.stab_("eisengruen", o(a, T2, g + 3.35), o(a, q(a), g + 3.05), .05, .05); U.stab_("eisengruen", o(a, q(a), g + 3.05), o(c, q(c), g + 3.05), .06, .1)
    else:
        for s in (-1, 1): D(putz, o, s * B2, T2, [(1.7, g), (1.7, oben + 1.4)], 10, 0, False); D("stein", o, s * B2, T2, [(1.7, oben + 1.2), (2.0, oben + 1.5), (2.0, oben + 1.7)], 10, 0, False); D(dach, o, s * B2, T2, [(2.05, oben + 1.7), (1.75, oben + 2.6), (.75, oben + 4.3), (.12, oben + 6.2)], 10, 0, False); D("gold", o, s * B2, T2, [(.05, oben + 6.2), (.2, oben + 6.4), (.05, oben + 6.65), (.0, oben + 7.3)], 6, 0, False); [viereck("scheibe", *(o(s * B2 + 1.72 * math.sin(w + d), T2 + 1.72 * math.cos(w + d), y) for d, y in ((-.2, yy), (.2, yy), (.2, yy + 1.9), (-.2, yy + 1.9)))) for w in (0, s * PI / 2) for yy in (g + 1.3, oben - 1.2)]
    if terrasse:
        n = int((b - 3) / 4); [setze("schirmtisch", *o(-b / 2 + 2 + (b - 4) * (i + .5) / n, T2 + 4.4 + 3.9 * j, 0)[::2]) for i in range(n) for j in range(int((terrasse - 4) / 3.5)) if abs(-b / 2 + 2 + (b - 4) * (i + .5) / n) > 1.7]
        for s in (-1, 1):
            for j in range(2): setze("orange", *o(s * (B2 - .8), T2 + 3 + j * (terrasse - 4.2), 0)[::2])
    BAUTEN.append((name, art, x, z, blick, b, t)); return o


def rundtempel(x, z, r, h, blick, saeulen=8, y=None):
    """Monopteros: Stufen, ionische Säulen, Gebälk, Kuppel."""
    o = ort(x, z, blick); g = G if y is None else y; D = U.schmuck.drehform
    for i in range(3): D("stein", o, 0, 0, [(r + 1.5 - .45 * i, g - .2), (r + 1.5 - .45 * i, g + .16 * (i + 1)), (.01, g + .16 * (i + 1) + .001)], 24, 0, False)
    g += .48
    for i in range(saeulen): w = 2 * PI * (i + .5) / saeulen; q = ort(*o(r * math.sin(w), r * math.cos(w), 0)[::2], blick - math.degrees(w)); U.schmuck.saeule(q, 0, 0, .32, g, g + h, "ionisch", 12, False)
    D("stein", o, 0, 0, [(r - .4, g + h), (r + .4, g + h), (r + .4, g + h + .5), (r + .8, g + h + .7), (r + .8, g + h + .95), (r + .1, g + h + 1.0)], 24, 0, False); D("kupfer", o, 0, 0, [((r + .1) * math.cos(a), g + h + 1 + (r * .85) * math.sin(a)) for a in (PI / 2 * i / 6 for i in range(7))], 24, 0, False); D("gold", o, 0, 0, [(.1, g + h + 1 + r * .85), (.3, g + h + 1.3 + r * .85), (.0, g + h + 2 + r * .85)], 8, 0, False); D("stein", o, 0, 0, [(r - .4, g + h), (.01, g + h + .4)], 24, 0, False)
    return o


def eisenpavillon(x, z, r, h, blick, ecken=8, dach="kupfer", name=None, buehne=0.0, gitter=False):
    """Pavillon des Jugendstils: schlanke Eisenstützen mit geschwungenen Streben und ein Glockendach; gitter = nur Rippen für Kletterrosen."""
    o = ort(x, z, blick); D = U.schmuck.drehform; g = G - .05 + buehne; v = PI / ecken; ry = lambda q, y: [o(q * math.sin(2 * PI * i / ecken + v), q * math.cos(2 * PI * i / ecken + v), y) for i in range(ecken)]
    a, b = ry(r + .5, G - .2), ry(r + .5, g + .05); fl = ry(r + .5, g + .05)
    for i in range(ecken): j = (i + 1) % ecken; viereck("stein", a[i], a[j], b[j], b[i]); viereck("platte", o(0, 0, g + .05), fl[i], fl[j], fl[j])
    s = ry(r, g + .05); k = ry(r, g + h); innen = ry(r - .9, g + h)
    for i in range(ecken):
        j = (i + 1) % ecken; U.stab_("eisen", s[i], k[i], .14, .14); U.stab_("eisen", k[i], k[j], .12, .3); m = lambda t, y: tuple(k[i][c] + (k[j][c] - k[i][c]) * t for c in (0, 2)); P_ = lambda t, d: (m(t, 0)[0], g + h - d, m(t, 0)[1])
        for q in ([(0, 1.6), (.1, .8), (.26, .35), (.5, .18)], [(1, 1.6), (.9, .8), (.74, .35), (.5, .18)]):
            for (t0, d0), (t1, d1) in zip(q, q[1:]): U.stab_("gold" if d0 < .5 else "eisen", P_(t0, d0), P_(t1, d1), .06, .08)
        if buehne > .3 and i: [U.stab_("eisen", tuple(s[i][c] + (c == 1) * y for c in range(3)), tuple(s[j][c] + (c == 1) * y for c in range(3)), .05, .06) for y in (.5, 1.0)]
    prof = [(r + .75, g + h + .1), (r * .82, g + h + .75), (r * .52, g + h + r * .42), (r * .3, g + h + r * .72), (.35, g + h + r * .9), (.3, g + h + r * 1.0)]
    for (q0, y0), (q1, y1) in zip(prof, prof[1:]):
        a, b = ry(q0, y0), ry(q1, y1)
        for i in range(ecken):
            j = (i + 1) % ecken; U.stab_("eisen", a[i], b[i], .09, .09)
            if gitter: U.stab_("eisen", b[i], b[j], .06, .06); U.stab_("eisen", tuple((a[i][c] + a[j][c]) / 2 for c in range(3)), tuple((b[i][c] + b[j][c]) / 2 for c in range(3)), .05, .05)
            else: viereck(dach, a[i], a[j], b[j], b[i])
    y = prof[-1][1]; D("gold", o, 0, 0, [(.35, y - .05), (.35, y + .1), (.12, y + .3), (.26, y + .6), (.05, y + .85), (.0, y + 1.7)], 8, 0, False); marke_kreis(x, z, r + .5, BAU)
    if name: BAUTEN.append((name, "Pavillon", x, z, blick, 2 * r, 2 * r))
    return o


def bude(x, z, blick, name, dach=0):
    """Achteckige Bude mit Zwiebeldach, Tresen und Vordach."""
    o = ort(x, z, blick); D = U.schmuck.drehform; g = G - .05; f = ("kupfer", "schiefer", "rot")[dach % 3]; p = ("putz1", "putz2", "putz3")[dach % 3]; r = 1.65; q = lambda a, y, k=1.0: o(r * k * math.sin(a), r * k * math.cos(a), y); d = PI / 8
    for i in range(8):
        a = i * PI / 4; e = [(a - d), (a + d)]; offen = i in (0, 1, 7); viereck(p, q(e[0], g), q(e[1], g), q(e[1], g + (1.0 if offen else 2.7)), q(e[0], g + (1.0 if offen else 2.7))); U.stab_("gold", q(e[0], g), q(e[0], g + 2.7), .1, .1)
        if offen: viereck("holz", q(e[0], g + 1.0), q(e[1], g + 1.0), q(e[1], g + 1.0, 1.22), q(e[0], g + 1.0, 1.22)); [viereck(("schirm1", "rot" if dach % 2 else "schirm2")[j % 2], q(e[0] + (e[1] - e[0]) * j / 4, g + 2.65), q(e[0] + (e[1] - e[0]) * (j + 1) / 4, g + 2.65), q(e[0] + (e[1] - e[0]) * (j + 1) / 4, g + 2.3, 1.62), q(e[0] + (e[1] - e[0]) * j / 4, g + 2.3, 1.62)) for j in range(4)]
    D("sprosse", o, 0, 0, [(1.05, g), (1.05, g + 1.0)], 8, 0, False); D("lichtwarm", o, 0, 0, [(.7, g + 2.55), (.01, g + 2.5)], 8, 0, False); D("stein", o, 0, 0, [(1.7, g + 2.7), (1.95, g + 2.85), (1.95, g + 3.0)], 8, 0, False); D(f, o, 0, 0, [(1.98, g + 3.0), (1.5, g + 3.5), (1.55, g + 3.9), (1.2, g + 4.4), (.35, g + 4.9), (.12, g + 5.5)], 8, 0, False); D("gold", o, 0, 0, [(.05, g + 5.5), (.18, g + 5.65), (.0, g + 6.1)], 6, 0, False)
    U.kiste("eisengruen", o, -1.35, 1.35, r + .28, r + .34, g + 2.86, g + 3.34); schild(o, 0, r + .36, g + 3.1, blick, name, 2.6, .42); marke_kreis(x, z, 2.0, BAU); BAUTEN.append((name, "Bude", x, z, blick, 3.6, 3.6)); U_LEUTE.append((*o(0, .4, 0)[::2], blick)); [U_LEUTE.append((*o(ZUF.uniform(-1.2, 1.2), 3.1 + j * .9, 0)[::2], blick + 180)) for j in range(ZUF.randint(0, 3))]


U_LEUTE = []          # Menschen im Park: x, z, Blick


# ---------------------------------------------------------------- Orangerie: Neoklassizismus
def orangerie():
    x, z, L, t = ORANGERIE; o = ort(x, z, 90); h = 7.6; g = G + .45; b, T2 = L / 2, t / 2; oben = g + h; name = "Orangerie"; M, E = 9.0, 6.0      # halbe Breite Mittelbau, Breite der Endbauten
    marke_recht(o, -b, b, -T2, T2 + 4, BAU, name); viereck("platte", o(-b, -T2, g + .01), o(b, -T2, g + .01), o(b, T2 + 1.5, g + .01), o(-b, T2 + 1.5, g + .01))
    for i in range(3): U.kiste("stein", o, -b - .4, b + .4, -T2 - .4, T2 + 4.0 - .35 * i, G - .15, G + .15 * (i + 1))
    fr, _ = seite(o, b, T2, 0); ru, _ = seite(o, b, T2, 2)
    for s in (-1, 1):
        a, c = sorted((s * M, s * (b - 2 * E))); n = 6; m = [a + (c - a) * (i + .5) / n for i in range(n)]; bogenwand("putz1", fr, a, c, g, oben, m, 1.65, g + 4.3, tuer=(1, 4), sockel=.5, glas="gewaechs", sprossen=3); bogenwand("putz1", ru, -c, -a, g, oben, [-q for q in m[::-1]], 1.1, g + 4.3, sockel=2.2)
        for i in range(n + 1): u = a + (c - a) * i / n; U.kiste("stein", fr, u - .3, u + .3, 0, .18, g, oben - .5); U.kiste("stein", fr, u - .38, u + .38, 0, .26, oben - .55, oben)
        a, c = sorted((s * (b - 2 * E), s * b)); v = lambda u, n, y: o(u, T2 + 1.5 + n, y); mi = (a + c) / 2; bogenwand("putz1", v, a, c, g, oben + 1.2, [mi], 2.3, g + 4.2, tuer=(0,), glas="gewaechs", sprossen=3)
        for u in (a, c): U.kiste("putz1", o, u - .01, u + .01, -T2, T2 + 1.5, g, oben + 1.2)
        for u in (a + .7, a + 2.0, c - 2.0, c - .7): U.schmuck.saeule(v, u, 0, .42, g, oben + .7, "ionisch")
        U.kiste("stein", v, a - .3, c + .3, 0, .75, oben + .7, oben + 1.2); U.schmuck.giebel(v, mi, E + .5, oben + 1.2, 2.3, -T2 - T2 - 1.5, .8); [viereck("schiefer", o(mi, -T2, oben + 3.7), o(mi, T2 + 1.5, oben + 3.7), o(mi + q * (E + .4), T2 + 1.5, oben + 1.36), o(mi + q * (E + .4), -T2, oben + 1.36)) for q in (-1, 1)]; viereck("putz1", o(a, -T2, g), o(c, -T2, g), o(c, -T2, oben + 1.2), o(a, -T2, oben + 1.2))
        a, c = sorted((s * M, s * (b - 2 * E))); U.kiste("stein", o, a, c, -T2 - .3, T2 + .5, oben, oben + .55); gelaender("stein", o, a, c, T2 + .1, oben + .55, oben + 1.5, .55); [U.schmuck.drehform("stein", o, a + (c - a) * i / 6, T2 + .1, [(.2, oben + 1.5), (.12, oben + 1.65), (.38, oben + 2.05), (.3, oben + 2.35), (.4, oben + 2.45), (.01, oben + 2.5)], 8, 0, False) for i in range(1, 6)]
        viereck("gewaechs", o(a, -T2, oben + .6), o(c, -T2, oben + .6), o(c, 0, oben + 2.6), o(a, 0, oben + 2.6)); viereck("gewaechs", o(a, T2 - .4, oben + .6), o(c, T2 - .4, oben + .6), o(c, 0, oben + 2.6), o(a, 0, oben + 2.6)); [U.stab_("eisen", o(a + (c - a) * i / 12, q, oben + .6), o(a + (c - a) * i / 12, 0, oben + 2.6), .08, .08) for i in range(13) for q in (-T2, T2 - .4)]
    # Mittelbau: sechs ionische Säulen, Giebel, dahinter eine flache Kuppel
    v = lambda u, n, y: o(u, T2 + 1.2 + n, y); H2 = oben + 2.2; bogenwand("putz1", v, -M, M, g, H2, [-6, -2, 2, 6] if False else [-5.2, 0, 5.2], 1.8, g + 5.0, tuer=(0, 1, 2), glas="gewaechs", sprossen=3); viereck("putz1", o(-M, -T2, g), o(M, -T2, g), o(M, -T2, H2), o(-M, -T2, H2))
    for s in (-1, 1): U.kiste("putz1", o, s * M - .01, s * M + .01, -T2, T2 + 1.2, g, H2)
    for i in range(6): u = -7.8 + 15.6 * i / 5; U.schmuck.saeule(v, u, 1.9, .55, g, H2 - .6, "ionisch", 14, False)
    U.kiste("stein", o, -M - .2, M + .2, -T2 - .2, T2 + 4.0, H2 - .6, H2 + .3); U.schmuck.giebel(v, 0, M + .4, H2 + .3, 3.0, -4, 2.9); [viereck("schiefer", o(0, T2 + 4.0, H2 + 3.45), o(0, T2 - 2, H2 + 3.45), o(q * (M + .3), T2 - 2, H2 + .45), o(q * (M + .3), T2 + 4.0, H2 + .45)) for q in (-1, 1)]
    D = U.schmuck.drehform; D("stein", o, 0, -1.5, [(5.2, H2 + .3), (5.2, H2 + 2.6), (5.6, H2 + 2.8), (5.6, H2 + 3.1)], 20, 0, False); D("kupfer", o, 0, -1.5, [(5.4 * math.cos(a), H2 + 3.1 + 4.4 * math.sin(a)) for a in (PI / 2 * i / 6 for i in range(7))], 20, 0, False); D("gold", o, 0, -1.5, [(.3, H2 + 7.4), (.45, H2 + 7.8), (.0, H2 + 9)], 8, 0, False)
    [viereck("scheibe", *(o(5.23 * math.sin(w + d), -1.5 + 5.23 * math.cos(w + d), y) for d, y in ((-.13, H2 + .8), (.13, H2 + .8), (.13, H2 + 2.2), (-.13, H2 + 2.2)))) for w in (PI / 5 * i for i in range(10))]
    schild(o, 0, T2 + 4.04, H2 - .16, 90, "ORANGERIE", 9, .72)
    # innen: Zitrusbäume in Kübeln, Palmen, im Mittelbau ein Café
    for s in (-1, 1):
        for i in range(8):
            for n in (-4.6, 1.0): p = o(s * (12 + i * 3.1), n, 0); setze("orange", p[0], p[2], 0, 1.0, .46)
        for i in range(4): p = o(s * (13.6 + i * 6.2), -1.8, 0); setze("palme2", p[0], p[2], None, 1.0, .46)
        for u, n in ((3, -4), (6.4, -2.5), (3, .5), (6.4, 3)): p = o(s * u, n, 0); setze("tisch", p[0], p[2], None, 1, .46)
        for i in range(9): p = o(s * (12 + i * 3.6), T2 + 6.2, 0); setze("orange", p[0], p[2], 0)
    BAUTEN.append((name, "Gewächshaus", x, z, 90, L, t))


# ---------------------------------------------------------------- Palmenhaus: Eisen und Glas, Historismus mit Schwung des Jugendstils
def palmenhaus():
    x, z, B, H = PALMENHAUS; o = ort(x, z, -90); g = G + .3; b = B / 2; name = "Palmenhaus"; c, s15 = math.cos, math.sin
    def glashaus(q, w, t, h1, kuppel, oberlicht=0):
        """Sockel, senkrechte Glaswand, gewölbtes Dach; bei oberlicht > 0 folgt darüber ein zweiter, kleinerer Glasbau."""
        [U.kiste("stein", q, a, a2, d, e, G - .2, g + .9) for a, a2, d, e in ((-w - .15, w + .15, -t - .15, -t + .2), (-w - .15, w + .15, t - .2, t + .15), (-w - .15, -w + .2, -t, t), (w - .2, w + .15, -t, t))]; p = [(w, t, g + .9), (w, t, g + h1)]; e = kuppel
        p += [(w - e * (1 - c(a)), t - e * (1 - c(a)), g + h1 + e * .85 * s15(a)) for a in (PI / 2 * i / 4 for i in range(1, 5 if oberlicht else 4))]
        if oberlicht: w2, t2, y = p[-1]; p += [(w2, t2, y + oberlicht)]; f = min(w2, t2) * .8; p += [(w2 - f * (1 - c(a)), t2 - f * (1 - c(a)), y + oberlicht + f * .72 * s15(a)) for a in (PI / 2 * i / 4 for i in range(1, 4))]
        rechteck("gewaechs", q, p, True, "eisen", 2.0); w3, t3, y = p[-1]; U.kiste("eisen", q, -w3 - .2, w3 + .2, -t3 - .2, t3 + .2, y, y + .25); U.kiste("gewaechs", q, -w3 * .7, w3 * .7, -t3 * .7, t3 * .7, y + .25, y + 1.1); U.kiste("kupfer", q, -w3 * .8, w3 * .8, -t3 * .8, t3 * .8, y + 1.1, y + 1.35)
        for a in (-w3 * .6, w3 * .6): U.schmuck.drehform("gold", q, a, 0, [(.1, y + 1.35), (.22, y + 1.6), (.0, y + 2.6)], 6, 0, False)
        rechteck("eisen", q, [(w, t, g + h1 - .2), (w + .25, t + .25, g + h1), (w + .25, t + .25, g + h1 + .15), (w, t, g + h1 + .2)], False); marke_recht(q, -w - .5, w + .5, -t - .5, t + .5, BAU, name); return y + 1.35 - G
    hoch = glashaus(o, b, b, 8.0, 5.0, 3.0); seiten = 38.0
    for s in (-1, 1): q = lambda u, n, y, s=s: o(s * seiten + u, n, y); glashaus(q, 10, 10, 6.0, 7.5); q = lambda u, n, y, s=s: o(s * 21 + u, n, y); glashaus(q, 7, 6, 4.4, 5.2)
    viereck("platte", o(-48, -14, g), o(48, -14, g), o(48, 14, g), o(-48, 14, g)); [viereck("erde", o(a, n0, g + .05), o(e, n0, g + .05), o(e, n1, g + .05), o(a, n1, g + .05)) for a, e, n0, n1 in ((-11.5, -2.2, 2.2, 11.5), (2.2, 11.5, 2.2, 11.5), (-11.5, -2.2, -11.5, -2.2), (2.2, 11.5, -11.5, -2.2), (-46, -31, 2, 8), (31, 46, 2, 8), (-46, -31, -8, -2), (31, 46, -8, -2))]
    # Portal: Jugendstilbogen mit goldenem Blattwerk
    v = lambda u, n, y: o(u, b + n, y); U.kiste("stein", v, -4.2, -2.6, -1.2, 1.6, G - .1, g + 6.0); U.kiste("stein", v, 2.6, 4.2, -1.2, 1.6, G - .1, g + 6.0); U.schmuck.bogen("eisen", v, g + 4.4, 2.6, 3.5, -.8, 1.7, 16); U.schmuck.bogen("gold", v, g + 4.4, 3.5, 3.75, 1.2, 1.8, 16); U.schmuck.giebel(v, 0, 4.6, g + 7.7, 1.5, -.8, 1.7, True); schild(v, 0, 1.78, g + 7.35, -90, "PALMENHAUS", 6.4, .75); U.kiste("stein", v, -4.2, 4.2, -1.2, 1.66, g + 6.9, g + 7.75)
    for i in range(9): w = PI * (i + .5) / 9; U.schmuck.walze("gold", v, 3.05 * c(w), g + 4.4 + 3.05 * s15(w), .28, 1.7, 1.82, 8)
    for s in (-1, 1): U.schmuck.drehform("lichtwarm", v, s * 3.4, 1.9, [(.1, g + 3.0), (.34, g + 3.35), (.1, g + 3.75)], 8, 0, False); viereck("scheibe", v(0, .25, g), v(s * 2.6, .25, g), v(s * 2.6, .25, g + 4.4), v(0, .25, g + 4.4)); [U.kiste("stein", v, -4.2, 4.2, 1.6, 2.6 - .4 * i, G - .1, G + .15 * (i + 1)) for i in range(2) if s > 0]
    z_ = random.Random(3)
    for u, n in [(a * p, e * q) for a in (-1, 1) for e in (-1, 1) for p, q in ((4.5, 4.5), (9.4, 4.0), (4.0, 9.4), (8.6, 8.6))]: p = o(u, n, 0); setze("palme", p[0], p[2], None, z_.uniform(.95, 1.7), .35)
    for s in (-1, 1):
        for u in range(33, 46, 4):
            for n in (-5, 5): p = o(s * u, n, 0); setze("palme" if s < 0 else "kirsche", p[0], p[2], None, .95 if s < 0 else .9, .35)
    for _ in range(150):
        u, n = z_.uniform(-46, 46), z_.uniform(-11, 11)
        if 2.6 < abs(u) < 11.2 and 2.6 < abs(n) or 31.5 < abs(u) < 45.5 and 2.3 < abs(n) < 7.7: p = o(u, n, 0); setze(z_.choice(("farn", "farn", "farn", "lavendel", "tulpe")), p[0], p[2], None, z_.uniform(.8, 1.5), .35)
    BAUTEN.append((name, "Gewächshaus", x, z, -90, 96.0, B)); return hoch


# ---------------------------------------------------------------- Wasser, Beete, Spielplätze
def strahl(x, z, y0, h, r=.25, seg=6): o = ort(x, z, 0); U.schmuck.drehform("strahl", o, 0, 0, [(r * .4, y0), (r * .5, y0 + h * .7), (r * 1.5, y0 + h), (r * 2.6, y0 + h * .82), (r * 3.4, y0 + h * .3), (r * 3.8, y0)], seg, 0, False)


def brunnen(x, z, r, schalen=2):
    o = ort(x, z, 0); D = U.schmuck.drehform; g = G - .08; D("stein", o, 0, 0, [(r + .25, g), (r + .1, g + .5), (r + .35, g + .55), (r + .35, g + .72), (r - .2, g + .72), (r - .2, g + .3)], 32, 0, False); fladen("teich", kreis(x, z, r - .2), g + .52); y = g + .3; q = r * .42
    for i in range(schalen): D("stein", o, 0, 0, [(q * .3, y), (q * .16, y + .6), (q * .2, y + 1.5), (q * .7, y + 1.75), (q, y + 2.1), (q * .92, y + 2.1)], 16, 0, False); fladen("teich", kreis(x, z, q * .92, 16), y + 2.05); y += 2.0; q *= .52
    strahl(x, z, y, 2.6, .2); marke_kreis(x, z, r + .5, WASSER)
    if r > 5: [strahl(x + r * .72 * math.cos(w), z + r * .72 * math.sin(w), g + .5, 2.2, .16) for w in (PI / 6 * i for i in range(12))]


POLSTER = dict(rose=("rot", "rosa"), tulpe=("gelb", "orange"), lavendel=("lila", "blau"), margerite=("weiss", "gelb"))


def beet(o, u0, u1, n0, n1, art, rand=True, dichte=1.0):
    """Beet mit niedriger Hecke außen herum und Blumen darin."""
    if rand: [U.kiste("hecke", o, a, b, c, d, G - .15, G + .42) for a, b, c, d in ((u0, u1, n0, n0 + .4), (u0, u1, n1 - .4, n1), (u0, u0 + .4, n0, n1), (u1 - .4, u1, n0, n1))]
    viereck("erde", *(o(u, n, G - .03) for u, n in ((u0, n0), (u1, n0), (u1, n1), (u0, n1)))); marke_recht(o, u0, u1, n0, n1, BEET); a, b = max(1, round((u1 - u0 - 1) / dichte)), max(1, round((n1 - n0 - 1) / dichte))
    for j in range(b):               # dichtes Blütenpolster unter den einzelnen Blumen, damit das Beet auch von weitem farbig ist
        for i in range(a): k = art if isinstance(art, str) else art[(j if b > 2 else i // 4) % len(art)]; du, dn = (u1 - u0 - 1) / a, (n1 - n0 - 1) / b; viereck(POLSTER[k][(i + j) % 2], *(o(u0 + .5 + du * (i + c), n0 + .5 + dn * (j + d), G + h) for c, d, h in ((.04, .06, .12), (.96, .06, .2), (.96, .94, .12), (.04, .94, .2))))
    for i in range(a):
        for j in range(b): p = o(u0 + .5 + (u1 - u0 - 1) * (i + .5) / a, n0 + .5 + (n1 - n0 - 1) * (j + .5) / b, 0); setze(art if isinstance(art, str) else art[(j if b > 2 else i // 4) % len(art)], p[0], p[2], None, 1.25)


def schaukel(o, u, n):
    for s in (-2.6, 2.6): [U.stab_("rot", o(u + s, n + q, G), o(u + s, n, G + 2.6), .1, .1) for q in (-1.1, 1.1)]
    U.stab_("rot", o(u - 2.6, n, G + 2.6), o(u + 2.6, n, G + 2.6), .11, .11)
    for a, k in ((-1.4, .5), (0, -.2), (1.4, -.6)): U.kiste("holz", o, u + a - .24, u + a + .24, n + k - .1, n + k + .1, G + .5, G + .55); [U.stab_("schwarz", o(u + a + e, n, G + 2.55), o(u + a + e, n + k, G + .55), .025, .025) for e in (-.22, .22)]


def rutsche(o, u, n, h, lang, farbe="gelb"):
    p = [(0, h), (.5, h), (lang * .8, .55), (lang, .35)]
    for (a, y), (b, c) in zip(p, p[1:]): viereck(farbe, o(u - .3, n + a, G + y), o(u + .3, n + a, G + y), o(u + .3, n + b, G + c), o(u - .3, n + b, G + c)); [viereck(farbe, o(u + e, n + a, G + y), o(u + e, n + b, G + c), o(u + e, n + b, G + c + .25), o(u + e, n + a, G + y + .25)) for e in (-.3, .3)]


def spielturm(o, u, n, h, dach, w=1.2):
    for a in (-w, w): [U.kiste("holz", o, u + a - .09, u + a + .09, n + b - .09, n + b + .09, G - .1, G + h + 2.1) for b in (-w, w)]
    U.kiste("holz", o, u - w, u + w, n - w, n + w, G + h - .1, G + h); [U.kiste("holz", o, u - w, u + w, n + b - .04, n + b + .04, G + h + .2, G + h + .9) for b in (-w,)]; [U.kiste("holz", o, u + a - .04, u + a + .04, n - w, n + w, G + h + .2, G + h + .9) for a in (-w, w)]
    q = lambda k, y: [o(u + a * k, n + b * k, G + y) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; a, b = q(w + .3, h + 2.1), q(.05, h + 4.0); [viereck(dach, a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]) for i in range(4)]; U.schmuck.drehform("gold", o, u, n, [(.04, G + h + 4), (.16, G + h + 4.15), (0, G + h + 4.6)], 6, 0, False)
    for i in range(round(h / .3)): U.stab_("holz", o(u - .35, n - w - .5 + .5 * i * .3 / h, G + .25 + i * .3), o(u + .35, n - w - .5 + .5 * i * .3 / h, G + .25 + i * .3), .05, .05)


def kuppelnetz(o, u, n, r):
    p = lambda a, b: o(u + r * math.cos(b) * math.cos(a), n + r * math.cos(b) * math.sin(a), G + r * math.sin(b))
    for j in range(4):
        for i in range(10): a, b = 2 * PI * (i + j * .5) / 10, PI / 2 * j / 4; U.stab_("blau", p(a, b), p(a + PI / 5, b), .06, .06); U.stab_("rot", p(a, b), p(a + PI / 10, b + PI / 8), .06, .06); U.stab_("rot", p(a + PI / 5, b), p(a + PI / 10, b + PI / 8), .06, .06)


def karussell(o, u, n):
    D = U.schmuck.drehform; g = G; D("holz", o, u, n, [(3.4, g), (3.4, g + .3), (.01, g + .31)], 16, 0, False); D("sprosse", o, u, n, [(.6, g + .3), (.5, g + 3.2)], 10, 0, False)
    for i in range(16): a, b = PI / 8 * i, PI / 8 * (i + 1); viereck(("rot", "schirm1")[i % 2], o(u + 3.7 * math.cos(a), n + 3.7 * math.sin(a), g + 3.2), o(u + 3.7 * math.cos(b), n + 3.7 * math.sin(b), g + 3.2), o(u, n, g + 5), o(u, n, g + 5)); viereck("gold", *(o(u + 3.72 * math.cos(w), n + 3.72 * math.sin(w), y) for w, y in ((a, g + 2.85), (b, g + 2.85), (b, g + 3.25), (a, g + 3.25))))
    for i in range(10):
        w = 2 * PI * i / 10; q = ort(*o(u + 2.5 * math.cos(w), n + 2.5 * math.sin(w), 0)[::2], math.degrees(w) * -1 + i); y = g + .75 + .25 * (i % 2); U.stab_("gold", q(0, 0, g + .3), q(0, 0, g + 3.6), .05, .05); f = ("weiss", "terra", "schwarz")[i % 3]; U.kiste(f, q, -.17, .17, -.5, .5, y, y + .42); U.stab_(f, q(0, .45, y + .3), q(0, .75, y + .9), .2, .26); U.stab_(f, q(0, .72, y + .85), q(0, 1.0, y + .7), .17, .2); [U.kiste(f, q, a - .05, a + .05, b - .05, b + .05, y - .4, y) for a in (-.1, .1) for b in (-.4, .4)]


def spielplatz(grad, r, R, gross):
    x, z = pp(grad, r); fladen("sand" if gross else "rinde", kreis(x, z, R), G - .06); ringband("stein", x, z, R - .1, R + .25, G + .1, G + .1); ringband("stein", x, z, R - .1, R - .1, G - .1, G + .1); marke_kreis(x, z, R + .3, SPIELT, "Spielplatz"); o = ort(x, z, grad); return o, x, z


def spielplaetze():
    o, x, z = spielplatz(*SPIEL, True)              # großer Spielplatz mit Burg, Football-Feld für Kinder und Karussell
    for u, n, h, d in ((-5, -4, 2.6, "rot"), (5, -4, 2.6, "blau"), (0, 4, 3.8, "kupfer"), (-9, 5, 1.8, "gelb")): spielturm(o, u, n, h, d)
    for (a, b, y), (c, d, y2) in (((-3.8, -4, 2.6), (3.8, -4, 2.6)), ((-4.4, -2.8, 2.6), (-.9, 2.8, 3.8)), ((4.4, -2.8, 2.6), (.9, 2.8, 3.8)), ((-7.8, 4.6, 1.8), (-1.2, 4, 3.8))):
        [U.stab_("holz", o(a, b, G + y - .06 + q), o(c, d, G + y2 - .06 + q), w, .07) for q, w in ((0, .9), (.9, .06))]
    rutsche(o, 0, 5.2, 3.8, 6.5); rutsche(o, -5, -5.0 + 1.3 + 0, 0.01, .02) if False else None; rutsche(lambda u, n, y: o(5 + 1.2 + n, -4 + u, y), 0, 0, 2.6, 4.6, "rot"); rutsche(lambda u, n, y: o(-9 - 1.2 - n, 5 + u, y), 0, 0, 1.8, 3.4, "blau")
    schaukel(o, -17, -8); schaukel(o, -18, 2); kuppelnetz(o, 17, -9, 3.6); karussell(o, 17, 6); fladen("kunst", [o(u, n, 0)[::2] for u, n in ((-10, 12), (10, 12), (10, 22), (-10, 22))], G - .045); [viereck("weiss", *(o(u + a, n, G - .035) for a, n in ((-.05, 12.2), (.05, 12.2), (.05, 21.8), (-.05, 21.8)))) for u in range(-9, 10, 3)]
    for s in (-1, 1): U.stab_("gelb", o(s * 9.6, 17, G), o(s * 9.6, 17, G + 1.6), .1, .1); U.stab_("gelb", o(s * 9.6, 15.4, G + 1.6), o(s * 9.6, 18.6, G + 1.6), .09, .09); [U.stab_("gelb", o(s * 9.6, q, G + 1.6), o(s * 9.6, q, G + 3.6), .08, .08) for q in (15.4, 18.6)]
    for u, n in ((-3, -14), (4, -15)): U.stab_("holz", o(u - 1.6, n, G + .35), o(u + 1.6, n, G + .75), .22, .08); U.kiste("eisengruen", o, u - .1, u + .1, n - .1, n + .1, G - .1, G + .5)
    [U.schmuck.drehform(f, o, u, n, [(.01, G + .2), (.45, G + .25), (.5, G + .55), (.01, G + .95)], 8, 0, False) for f, u, n in (("rot", -10, -14), ("gelb", -11.5, -13), ("blau", -11, -15.4))]
    o, x, z = spielplatz(*WALD, False)              # Waldspielplatz: Baumhaus, Seile, Balancieren
    spielturm(o, 0, 0, 3.4, "schiefer", 1.7); spielturm(o, 8, 5, 2.4, "schiefer"); [U.stab_("holz", o(1.9, .9, G + 3.3 + q), o(6.8, 4.2, G + 2.4 + q), w, .06) for q, w in ((0, .7), (.9, .05))]; rutsche(o, 0, 1.7, 3.4, 5.8, "kupfer"); schaukel(o, -9, 3); kuppelnetz(o, 8, -7, 2.6)
    p = [(-12, -4), (-9, -7), (-5, -8), (-1, -9.5), (3, -9)]; [U.stab_("stamm", o(*a, G + .4), o(*b, G + .4), .3, .3) for a, b in zip(p, p[1:])]; [U.kiste("stamm", o, a - .15, a + .15, b - .15, b + .15, G - .1, G + .4) for a, b in p]
    for grad, r, R, n in (SPIEL + (24,), WALD + (8,)):
        x, z = pp(grad, r); [U_LEUTE.append((x + q * math.cos(w), z + q * math.sin(w), ZUF.uniform(0, 360), .68)) for q, w in ((ZUF.uniform(3, R - 2), ZUF.uniform(0, 2 * PI)) for _ in range(n))]


def teich():
    grad, r, a, b = TEICH; x, z = pp(grad, r); o = ort(x, z, grad); rr = lambda w: (1 + .07 * math.sin(3 * w + 1) + .05 * math.sin(5 * w)); form = lambda k: [o(a * k * rr(w) * math.cos(w), b * k * rr(w) * math.sin(w) - 0, 0)[::2] for w in (2 * PI * i / 64 for i in range(64))]
    U_ = form(1.0); fladen("ufer", [o(*[q * (1 + 1.4 / math.hypot(u, n)) for q in (u, n)], 0)[::2] for u, n in ((a * rr(w) * math.cos(w), b * rr(w) * math.sin(w)) for w in (2 * PI * i / 64 for i in range(64)))], G - .10); fladen("teich", U_, G - .07)
    for i in range(-int(a * 1.2), int(a * 1.2)):
        for j in range(-int(b * 1.2), int(b * 1.2)):
            if math.hypot(i / a, j / b) <= rr(math.atan2(j / b, i / a)): p = o(i, j, 0); marke(p[0], p[2], WASSER, "Teich")
    iu, inn = 20, 4; m = o(iu, inn, 0); D = U.schmuck.drehform; D("ufer", o, iu, inn, [(11.4, G - .2), (10.2, G + .25)], 24, 0, False); D("rasen2", o, iu, inn, [(10.2, G + .25), (7.4, G + .5), (.01, G + .52)], 24, 0, False); rundtempel(m[0], m[2], 4.2, 4.8, grad, 8, G + .5); BAUTEN.append(("Monopteros", "Pavillon", m[0], m[2], grad, 9, 9))
    # Bogenbrücke vom äußeren Ufer zur Insel
    f = lambda t: (iu, inn + 9.3 + t * 23.4, G + .22 + 1.9 * math.sin(PI * t) - .3 * t); q = [f(i / 12) for i in range(13)]
    for p0, p1 in zip(q, q[1:]):
        viereck("holz", o(iu - 1.5, p0[1], p0[2]), o(iu + 1.5, p0[1], p0[2]), o(iu + 1.5, p1[1], p1[2]), o(iu - 1.5, p1[1], p1[2]))
        for s in (-1.5, 1.5): viereck("eisen", o(iu + s, p0[1], p0[2] - .45), o(iu + s, p1[1], p1[2] - .45), o(iu + s, p1[1], p1[2] + .05), o(iu + s, p0[1], p0[2] + .05)); U.stab_("eisen", o(iu + s, p0[1], p0[2] + 1.05), o(iu + s, p1[1], p1[2] + 1.05), .08, .08); U.stab_("eisen", o(iu + s, p0[1], p0[2]), o(iu + s, p0[1], p0[2] + 1.05), .08, .08); U.stab_("eisen", o(iu + s, p0[1], p0[2] + .1), o(iu + s, p1[1], p1[2] + .95), .04, .04); U.stab_("eisen", o(iu + s, p0[1], p0[2] + .95), o(iu + s, p1[1], p1[2] + .1), .04, .04)
    [strahl(*o(u, n, 0)[::2], G - .1, h, .4) for u, n, h in ((-22, 0, 9), (-28, 4, 4.5), (-28, -4, 4.5), (-16, 4, 4.5), (-16, -4, 4.5))]
    for i in range(210):
        w = ZUF.uniform(0, 2 * PI)
        if math.sin(4 * w + 1) > .1 and abs(a * math.cos(w) - iu) > 5 and not (math.sin(w) < 0 and abs(math.cos(w)) < .55): k = ZUF.uniform(.95, 1.0) * rr(w); p = o(a * k * math.cos(w), b * k * math.sin(w), 0); setze("schilf", p[0], p[2], None, ZUF.uniform(.8, 1.2))
    for u, n in ((-34, 8), (-32, 9.5), (40, -9)): q_ = ort(*o(u, n, 0)[::2], ZUF.uniform(0, 360)); U.kiste("holz", q_, -.6, .6, -1.6, 1.6, G - .1, G + .25); U.kiste("rot", q_, -.62, .62, -1.62, 1.62, G + .18, G + .3)
    for w in (.55, 1.05, 2.1, 2.7, 3.6, 5.75): k = rr(w); p = o(a * k * math.cos(w) + 5.2 * math.cos(w), b * k * math.sin(w) + 5.2 * math.sin(w), 0); setze("weide", p[0], p[2], None, ZUF.uniform(.85, 1.1)) if frei(p[0], p[2], 1.4) else None


def rosengarten():
    grad, r, R = ROSEN; x, z = pp(grad, r); fladen("weg", kreis(x, z, R, 48), G - .085); marke_kreis(x, z, R, WEG); eisenpavillon(x, z, 5.0, 3.6, grad, 8, gitter=True, name="Rosenpavillon")
    for k, (r0, r1, n, art) in enumerate(((9.5, 14.0, 8, "rose"), (17.5, 21.5, 12, ("rose", "lavendel")), (25.0, 28.6, 16, "rose"))):
        for i in range(n):
            a, b = 360 * (i + .14) / n, 360 * (i + .86) / n; ringband("erde", x, z, r0, r1, G - .02, G - .02, 5, a, b); [ringband(POLSTER[art if isinstance(art, str) else art[i % 2]][q % 2], x, z, r0 + .5 + (r1 - r0 - 1) * q / 4, r0 + .5 + (r1 - r0 - 1) * (q + .85) / 4, G + .14, G + .2, 5, a + .8, b - .8) for q in range(4)]; [ringband("hecke", x, z, q, q, G - .1, G + .4, 5, a, b) or ringband("hecke", x, z, q, q + .35, G + .4, G + .4, 5, a, b) or ringband("hecke", x, z, q + .35, q + .35, G - .1, G + .4, 5, a, b) for q in (r0, r1 - .35)]
            for w in (a, b): t = math.radians(w); U.stab_("hecke", (x + r0 * math.cos(t), G + .16, z + r0 * math.sin(t)), (x + r1 * math.cos(t), G + .16, z + r1 * math.sin(t)), .35, .5)
            f = art if isinstance(art, str) else art[i % 2]; m = round((r1 - r0 - 1) / 1.0)
            for j in range(m):
                q = r0 + .8 + (r1 - r0 - 1.6) * j / max(1, m - 1); s = max(1, int(math.radians(b - a) * q / 1.15)); [setze(f, *(x + q * math.cos(t), z + q * math.sin(t)), None, 1.3) for t in (math.radians(a + (b - a) * (e + .5) / s) for e in range(s))]
            if k == 2 and i % 2 == 0: t = math.radians((a + b) / 2); setze("kugel", x + 23.3 * math.cos(t), z + 23.3 * math.sin(t))
            if k == 0: t = math.radians(360 * i / n); [setze("bank", x + 15.6 * math.cos(t), z + 15.6 * math.sin(t), math.degrees(t) + 180)]
    for i in range(4):               # vier Rosenbögen an den Eingängen
        q = ort(x, z, grad + 90 * i); K = 1.7
        for n in (29.4, 30.2, 31.0):
            for j in range(8): a, b = PI * j / 8, PI * (j + 1) / 8; U.stab_("eisen", q(K * math.cos(a), n, G + 1.7 + K * math.sin(a)), q(K * math.cos(b), n, G + 1.7 + K * math.sin(b)), .06, .06)
            for s in (-K, K): U.stab_("eisen", q(s, n, G - .1), q(s, n, G + 1.7), .06, .06)
        for j in range(9): a = PI * j / 8; ballen("laub3" if j % 2 else "rosa", q, K * math.cos(a), 30.2, G + 1.5 + K * math.sin(a), .48, 1, None, .25)


def labyrinth():
    grad, r, R = LABYRINTH; x, z = pp(grad, r); fladen("weg", kreis(x, z, R, 48), G - .085); marke_kreis(x, z, R, SPIELT, "Labyrinth"); L = [(20.4, (90, 270) if False else (142,)), (17.4, (20,)), (14.4, (200, 330)), (11.4, (80,)), (8.4, (260,)), (5.4, (120,))]; H_ = 2.1
    for q, tore in L:
        halb = math.degrees(1.0 / q); kanten = sorted((t % 360) for t in tore)
        for i, t in enumerate(kanten):
            a, b = t + halb, (kanten[i + 1] if i + 1 < len(kanten) else kanten[0] + 360) - halb; n = max(3, round((b - a) / 9))
            for c, d, y0, y1 in ((-.4, -.4, 0, H_), (.4, .4, 0, H_), (-.4, .4, H_, H_)): ringband("hecke", x, z, q + c, q + d, G - .1 + y0, G - .1 + y1, n, a, b)
            for w in (a, b): p = math.radians(w); viereck("hecke", *((x + (q + c) * math.cos(p), G + y, z + (q + c) * math.sin(p)) for c, y in ((-.4, -.1), (.4, -.1), (.4, H_ - .1), (-.4, H_ - .1))))
    for q, w in ((15.9, 265), (15.9, 90), (12.9, 20), (12.9, 150), (9.9, 310), (6.9, 200), (18.9, 75)): t = math.radians(w); U.stab_("hecke", (x + (q - 1.2) * math.cos(t), G + 1.0, z + (q - 1.2) * math.sin(t)), (x + (q + 1.2) * math.cos(t), G + 1.0, z + (q + 1.2) * math.sin(t)), .8, 2.1)
    eisenpavillon(x, z, 2.4, 2.9, grad, 6); BAUTEN.append(("Heckenlabyrinth", "Spiel", x, z, grad, 2 * R, 2 * R))


# ---------------------------------------------------------------- Der Park
def strahlen(grad, r, R, richtungen, bis):
    """Geschwungene Pfade von einem Rundweg um den Ort zu den großen Wegen."""
    x, z = pp(grad, r); weg([(x + (R + 3.3) * math.cos(2 * PI * i / 40), z + (R + 3.3) * math.sin(2 * PI * i / 40)) for i in range(41)], PFAD, kurve=False, abstand=21)
    for w, (g2, r2), bauch in zip(richtungen, bis, (7, -7, 6, -6, 7)):
        t = math.radians(grad + w); a = x + (R + 3.3) * math.cos(t), z + (R + 3.3) * math.sin(t); b = pp(g2, r2); l = math.dist(a, b); q = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; weg([a, *((a[0] + (b[0] - a[0]) * s + q[0] * bauch * f, a[1] + (b[1] - a[1]) * s + q[1] * bauch * f) for s, f in ((.3, .8), (.65, -.6))), b], PFAD)


def rund(r, von, bis): n = max(8, round((bis - von) / 1.5)); return [pp(von + (bis - von) * i / n, r) for i in range(n + 1)]


def globals_():
    import sys; return sys.modules[__name__]


def bauen(S_):
    global S, U, G, viereck
    S, U, G = S_, S_.umlaeufe, S_.GELAENDE; viereck = S.viereck; U.stab_ = S.stab; alt = S.TEILE; alle_muster(); bahnhof.A, bahnhof.V, bahnhof.U = globals_(), viereck, U; bahnhof.muster(); S.TEILE = TEILE; stadion_schilder = len(U.SCHILDER)
    # 1. Flächen, auf denen nichts wachsen darf: Vorplatz, Rampe mit Straße, alles außerhalb des Zauns
    for i in range(-N, N):
        for j in range(-N, N):
            q = math.hypot(i + .5, j + .5)
            if q < PLATZ: RASTER[i + N + 2 * N * (j + N)] = WEG
            elif q > ZAUN - 3: RASTER[i + N + 2 * N * (j + N)] = FREI
    o = S.untergeschoss.rampenort()[1]; r2 = S.untergeschoss.PLAN["rampe"][1]; marke_recht(o, -5.2, 5.2, S.untergeschoss.PLAN["rampe"][0] - 1, r2, BAU); marke_recht(o, -4.4, 4.4, r2, ZAUN + 6, WEG)
    viereck("strasse", *(o(a, q, G - .035) for a, q in ((-3.75, r2 + 59), (3.75, r2 + 59), (3.75, ZAUN + 12), (-3.75, ZAUN + 12)))); [viereck("zebra", *(o(-3.4 + 1.0 * i + a, q, G + .03) for a, q in ((0, AUSSEN - 3), (.5, AUSSEN - 3), (.5, AUSSEN + 3), (0, AUSSEN + 3)))) for i in range(7)]
    # 2. Wege: Alleen von den Toren, Hauptachse mit zwei Bahnen, zwei Rundwege, geschwungene Pfade
    for t in TORE[1:]: weg([pp(t, PLATZ - 1), pp(t, ZAUN + 3)], ALLEE, "kandelaber", 24.0, True, False, "Allee")
    m = sum(ACHSE) / 2; b = ACHSE[1] - ACHSE[0]
    for s in (-1, 1): weg([(PLATZ - 2, s * m), (ZAUN + 3, s * m)], b, "kandelaber", 24.0, True, False, "Hauptachse")
    weg(rund(INNEN, 0, 360), RUNDWEG, "kandelaber", 25.0, True, False, "Innerer Rundweg"); weg(rund(AUSSEN, 0, 360), RUNDWEG, "kandelaber", 27.0, True, False, "Äußerer Rundweg")
    fladen("weg", kreis(292, 0, 25, 48), G - .088); marke_kreis(292, 0, 25, WEG); [weg([pp(t, AUSSEN), pp(t, AUSSEN)], 1) for t in ()]
    strahlen(*SPIEL, (182, 88, -80, 4), ((66, INNEN), (90, 300), (45, 292), (69, AUSSEN))); strahlen(*WIESE, (195, 85, -88, -8), ((152.5, INNEN), (180, 300), (135, 268), (156, AUSSEN))); strahlen(*WALD, (170, -85, 12), ((188, INNEN), (180, 268), (193, AUSSEN))); strahlen(*ROSEN, (170, 86, -90, 8), ((249, INNEN), (270, 292), (225, 262), (249, AUSSEN)))
    strahlen(*MARKT, (178, 90, -88, 6), ((292, INNEN), (315, 296), (270, 262), (294, AUSSEN))); strahlen(*LABYRINTH, (175, -115, 60), ((321, INNEN), (315, 240), (331, AUSSEN))); strahlen(*STAUDEN, (178, 70, -50), ((38, INNEN), (45, 262), (28, AUSSEN)))
    grad, r, a, b = TEICH; x, z = pp(grad, r); o = ort(x, z, grad); rr = lambda w: (1 + .07 * math.sin(3 * w + 1) + .05 * math.sin(5 * w)); q = [((a * rr(w)) * math.cos(w), (b * rr(w)) * math.sin(w)) for w in (2 * PI * i / 60 for i in range(61))]; uf = lambda u, n, d: o(u * (1 + d / math.hypot(u, n)), n * (1 + d / math.hypot(u, n)), 0)[::2]
    weg([uf(*p, 8.5) for p in q], PFAD, kurve=False, abstand=22); [weg([uf(*q[i], 8.5), pp(*mi), pp(*e)], PFAD) for i, mi, e in ((37, (102, 216), (101, INNEN)), (53, (126, 222), (125, INNEN)), (4, (133, 292), (135, 304)), (29, (92, 268), (90, 262)), (19, (107, 337), (106, AUSSEN)))]; weg([o(20, 36.5, 0)[::2], o(20, 44, 0)[::2]], 3.2, None, 99, False)
    for a, b in ((3.0, 198.6), (212.6, 357.0)): weg([pp(t, 380 + 9 * math.sin(math.radians(t * 9))) for t in (a + (b - a) * i / 90 for i in range(91))], PFAD, abstand=30)
    for t in (20, 64, 112, 157, 198, 212, 250, 296, 340): weg([pp(t, AUSSEN), pp(t + .6, 366), pp(t, 380 + 9 * math.sin(math.radians(t * 9)))], PFAD, 'laterne', 18, False)
    # 3. Gebäude und Gärten
    hoehe = palmenhaus(); orangerie()
    for zz, bb in ((-60, 1), (60, -1)): weg([(PLATZ + 16, zz * .5), (222, zz), (334, zz), (346, zz * .55)], 4.6, "laterne", 22)
    for x in (238, 316): [weg([(x, s * 22), (x, s * 60)], 4.6, "laterne", 18) for s in (-1, 1)]
    for s in (-1, 1): weg([(PALMENHAUS[0], s * 24), (PALMENHAUS[0], s * 70)], 7, 'laterne', 16, False, False)
    haus("Seerestaurant", *pp(112.5, 214), 112.5, 34, 13, 6.2, "jugend", "putz2", 9, "kupfer", 17, "Restaurant"); haus("Parkrestaurant", *pp(278.5, 213), 98.5, 30, 14, 7.2, "historie", "putz3", 7, "schiefer", 12.5, "Restaurant"); haus("Biergarten", *pp(143.6, 212), -36.4, 24, 11, 5.6, "historie", "putz1", 7, "schiefer", 10, "Restaurant")
    haus("Café Kastanie", *pp(79, 211), 259, 18, 9, 5.0, "jugend", "putz1", 5, "kupfer", 11); haus("Musikcafé", *pp(168.5, 211), -11.5, 18, 9, 5.0, "jugend", "putz3", 5, "kupfer", 11); haus("Rosencafé", *pp(260, 211), 80, 18, 9, 5.0, "jugend", "putz2", 5, "kupfer", 11); haus("Teehaus", *pp(236, 211), 56, 12, 9, 4.6, "historie", "putz1", 3, "schiefer", 11)
    for n, (g_, r_) in enumerate(((56, 209), (127.5, 369), (217, 209), (303, 209))): haus("Toiletten", *pp(g_, r_), g_ + 180, 11, 6, 3.7, "jugend", "putz2", 3, "schiefer", 0, "Toiletten")
    teich(); spielplaetze(); rosengarten(); labyrinth()
    grad, r, R = WIESE; x, z = pp(grad, r); fladen("rasen2", kreis(x, z, R, 48), G - .10); marke_kreis(x, z, R, FREI); eisenpavillon(*pp(grad, r - 27), 5.6, 4.2, grad, 8, name="Musikpavillon", buehne=1.0); o = ort(*pp(grad, r - 27), grad); [setze("bank", *o(q * math.sin(w), q * math.cos(w), 0)[::2], grad + 180 - math.degrees(w)) for q in (12, 14.5, 17) for w in (math.radians(e) for e in range(-48, 49, 12))]
    grad, r, R = STAUDEN; x, z = pp(grad, r); marke_kreis(x, z, 0, WEG); eisenpavillon(x, z, 4.0, 3.2, grad, 6, name="Teepavillon"); [ringband("erde", x, z, q0, q1, G - .05, G - .05, 10, a, a + 70) for a in (10, 100, 190, 280) for q0, q1 in ((7, 15.5),)]; [ringband(POLSTER[("lavendel", "margerite", "tulpe", "rose")[(i + j) % 4]][j % 2], x, z, 7.4 + 2 * j, 9.1 + 2 * j, G + .1, G + .16, 5, a + 18 * i + 1, a + 18 * i + 16) for a in (10, 100, 190, 280) for i in range(4) for j in range(4)]; marke_kreis(x, z, 16, BEET)
    for i in range(420):
        q, w = 7.3 + 8 * ZUF.random(), ZUF.uniform(0, 360)
        if 12 < (w - 0) % 90 - 0 < 78 + 0: t = math.radians(w); setze(("lavendel", "margerite", "tulpe", "rose", "lavendel")[int(w // 31 + q // 3) % 5], x + q * math.cos(t), z + q * math.sin(t), None, ZUF.uniform(1.1, 1.8))
    # Buden: Markt im Westen der Orangerie, kleine Gruppen auf dem Vorplatz und am Biergarten
    grad, r, R = MARKT; x, z = pp(grad, r); fladen("platte", kreis(x, z, R, 48), G - .084); marke_kreis(x, z, R, WEG); brunnen(x, z, 4.2); ware = ("Crêpes", "Waffeln", "Gebrannte Mandeln", "Limonade", "Blumen", "Bücher", "Eis", "Kaffee", "Käse", "Obst", "Honig", "Suppen")
    for i, n in enumerate(ware): w = 360 * (i + .5) / 12; t = math.radians(w); bude(x + 20.5 * math.cos(t), z + 20.5 * math.sin(t), w + 180, n, i)
    for i in range(10): t = 2 * PI * i / 10; setze("schirmtisch2", x + 11 * math.cos(t), z + 11 * math.sin(t))
    def licht(art, x, z, h): setze(art, x, z); LAMPEN.append((x, z, h))
    for i in range(6): t = PI / 3 * i + .78; licht("kandelaber", x + 15.4 * math.cos(t), z + 15.4 * math.sin(t), 5.1)
    a, b = pp(*ROSEN[:2])
    for i in range(8): t = math.radians(45 * i + 22.5); licht("laterne", a + 23.3 * math.cos(t), b + 23.3 * math.sin(t), 3.35)
    for i, t in enumerate(TORE):
        for s in (-1, 1): bude(*pp(t + s * (9.6 if t == 0 else 6.4), 171), t + 180 + s * 0, ("Fanschals", "Bratwurst", "Brezeln", "Eis", "Getränke", "Kappen", "Hot Dogs", "Programme")[(2 * i + (s > 0)) % 8], i + (s > 0))
    x, z = pp(148.6, 229); [setze("biertisch", *ort(*pp(143.6, 205.5), -36.4)(-9 + 4.5 * i, 3.6 + 2.4 * j, 0)[::2], 0) for i in range(0) for j in range(2)]; o = ort(*pp(143.6, 233), 143.6); fladen("rinde", [o(u, n, 0)[::2] for u, n in ((-15, -11), (15, -11), (15, 8), (-15, 8))], G - .085); marke_recht(o, -15, 15, -11, 8, BEET); [setze("biertisch", *o(-12 + 4.8 * i, -8 + 3.6 * j, 0)[::2], 143.6) for i in range(6) for j in range(5) if (i + j) % 5]; [setze("linde", *o(-9.6 + 9.6 * i, -6.2 + 7.2 * j, 0)[::2], None, .85) for i in range(3) for j in range(2)]
    # 4. Hauptachse und Parterre: Beete, Brunnen, Kegel, Hecken
    e = ort(0, 0, 90); quer = lambda x0, x1, z0, z1, art, **k: beet(lambda u, n, y: (u, y, n), x0, x1, z0, z1, art, **k); brunnen(292, 0, 8.6)
    for x0, x1 in ((200, 220), (226, 246), (320, 340), (362, 378), (384, 400)): quer(x0, x1, -4.2, 4.2, ("tulpe", "rose", "margerite", "rose", "tulpe")); [setze("kegel", x, s * 6.2) for x in (x0, (x0 + x1) / 2, x1) for s in (-1, 1)]
    for s in (-1, 1):
        for x0, x1 in ((243, 271), (285, 311)):
            for z0, z1 in ((30, 40), (44, 55)): quer(x0, x1, *sorted((s * z0, s * z1)), ("lavendel", "margerite", "rose", "tulpe") if z0 == 30 else ("rose", "lavendel"), dichte=1.35); [setze("kugel", x, s * (z0 + z1) / 2, None, 1.1) for x in (x0 - 1.2, x1 + 1.2) if frei(x, s * (z0 + z1) / 2, .6)]
    # 5. Laternen, Bänke, Körbe, Alleebäume an allen Wegen
    dicht = {}
    def nah(x, z, d, art): return any(math.dist((x, z), q) < d for i in (-1, 0, 1) for j in (-1, 0, 1) for q in dicht.get((art, int(x // 20) + i, int(z // 20) + j), ()))
    def merke(x, z, art): dicht.setdefault((art, int(x // 20), int(z // 20)), []).append((x, z))
    ZW = (WEG, BAU, WASSER, SPIELT, BEET)
    for w in WEGE:
        h = w["breite"] / 2
        if w["lampe"]:
            for s in (-1, 1):
                if w["breite"] < 5 and s > 0: continue
                for x, z, bl in entlang(w["p"], w["abstand"], w["abstand"] * (.5 if s < 0 else (1.0 if w["breite"] < 13 else .5)), s * (h + 1.25)):
                    if frei(x, z, .4, ZW) and not nah(x, z, 12, "l") and math.hypot(x, z) < ZAUN - 2: setze(w["lampe"], x, z, bl); merke(x, z, "l"); LAMPEN.append((x, z, 5.1 if w["lampe"] == "kandelaber" else 3.35))
    for w in WEGE:                   # Lücken schließen: nirgends mehr als 17 m bis zur nächsten Laterne
        if w["breite"] > 1:
            for s in (-1, 1):
                for x, z, bl in entlang(w["p"], 4, 2, s * (w["breite"] / 2 + 1.25)):
                    if frei(x, z, .4, ZW) and not nah(x, z, 17, "l") and math.hypot(x, z) < ZAUN - 2: a = w["lampe"] or "laterne"; setze(a, x, z, bl); merke(x, z, "l"); LAMPEN.append((x, z, 5.1 if a == "kandelaber" else 3.35))
    for i in range(48):
        t = i * 7.5 + 3.75
        if 5 < t < 355: x, z = pp(t, 161); setze("kandelaber", x, z, t + 180); merke(x, z, "l"); LAMPEN.append((x, z, 5.1)); [setze("bank", *pp(t + d, 161), t + d + c) for d, c in ((.75, 0), (-.75, 180))]
    for w in WEGE:
        h = w["breite"] / 2
        if w["baenke"]:
            for s in (-1, 1):
                for k, (x, z, bl) in enumerate(entlang(w["p"], w["abstand"] * (1 if h > 3 else 1.4), w["abstand"] * (.25 if s < 0 else .72), s * (h + 1.4))):
                    if frei(x, z, .5, ZW) and not nah(x, z, 3, "l") and not nah(x, z, 6, "b") and math.hypot(x, z) < ZAUN - 4: setze("bank", x, z, bl); merke(x, z, "b"); t = math.radians(bl); (setze("korb", x - 1.5 * math.sin(t), z + 1.5 * math.cos(t)) if k % 3 == 0 and frei(x - 1.5 * math.sin(t), z + 1.5 * math.cos(t), .3, ZW) else None); (U_LEUTE.append((x + .1 * math.cos(t), z + .1 * math.sin(t), bl, 1)) if False else None)
    def pflanze(art, x, z, s=1.0, d=6.0): setze(art, x, z, None, s); merke(x, z, "t"); RASTER[zelle(x, z)] = BAUM
    augen = [q[0] for q in blicke().values()]; sicht = lambda x, z, d: all(math.dist((x, z), (a[0], a[2])) > d for a in augen)
    for w in WEGE:
        if w["name"] in ("Allee", "Hauptachse", "Äußerer Rundweg", "Innerer Rundweg"):
            reihen = ((3.4, 9.0, 4.5), (11.4, 9.0, 0)) if w["name"] == "Allee" else ((3.6, 9.5, 5),)
            for s in (-1, 1):
                for d, ab, st in reihen:
                    if w["name"] == "Hauptachse" and s * w["p"][0][1] < 0 or w["name"] == "Innerer Rundweg" and s < 0: continue
                    for x, z, _ in entlang(w["p"], ab, st, s * (w["breite"] / 2 + d)):
                        if frei(x, z, 2.2, ZW) and not nah(x, z, 2.6, "l") and not nah(x, z, 7.6, "t") and sicht(x, z, 5.5) and frei(x, z, 5.5, (BAU,)) and math.hypot(x, z) < ZAUN - 4: pflanze("linde" if w["name"] != "Innerer Rundweg" else "kirsche", x, z, ZUF.uniform(.86, 1.08))
    # 6. Gehölze: Haine und Lichtungen aus einem weichen Rauschen, im Sektor der Rampe dichter Wald
    z_ = random.Random(77); g_ = {(i, j): z_.random() for i in range(-14, 15) for j in range(-14, 15)}
    def rausch(x, z): i, j = math.floor(x / 34), math.floor(z / 34); a, b = x / 34 - i, z / 34 - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); v = lambda p, q: g_.get((i + p, j + q), .5); return (v(0, 0) * (1 - a) + v(1, 0) * a) * (1 - b) + (v(0, 1) * (1 - a) + v(1, 1) * a) * b
    rampe_ = [pp(SERVICE + 4.5, r2 + 22), pp(SERVICE, 200)]; schneise = lambda x, z: min(math.dist((x, z), tuple(rampe_[0][k] + (rampe_[1][k] - rampe_[0][k]) * i / 12 for k in (0, 1))) for i in range(-2, 13)) < 11      # freie Sicht auf die Rampe
    haine = ("eiche", "ahorn", "linde", "birke", "buche", "fichte", "ahorn", "eiche")
    for _ in range(26000):
        t, r = z_.uniform(0, 360), math.sqrt(z_.uniform(PLATZ ** 2, (ZAUN - 5) ** 2)); x, z = pp(t, r); wald = 184 < t < 221 and r > 200; v = rausch(x, z) + (.4 if wald else 0) + (.12 if r > 362 else 0)
        if schneise(x, z) or x > 185 and abs(z) < 72 or 215 < x < 342 and abs(z) < 84 or v < .47: continue
        art = haine[int(rausch(z + 900 % 300, x) * 7.99)] if z_.random() < .7 else z_.choice(haine); d = {"eiche": 8.8, "buche": 8.4, "birke": 5.0, "fichte": 5.2}.get(art, 7.0) * (.85 if wald else 1)
        if frei(x, z, 2.4) and frei(x, z, 5.5, (BAU, WASSER)) and not nah(x, z, d, "t") and not nah(x, z, 2.8, "l") and not nah(x, z, 2.2, "b") and sicht(x, z, 13): pflanze(art, x, z, z_.uniform(.75, 1.15))
    for _ in range(5200):
        t, r = z_.uniform(0, 360), math.sqrt(z_.uniform(PLATZ ** 2, (ZAUN - 4) ** 2)); x, z = pp(t, r)
        if (x < 185 or abs(z) > 84) and rausch(x, z) > .5 and frei(x, z, 1.7) and not nah(x, z, 2.4, "t") and not nah(x, z, 2.4, "b") and not nah(x, z, 2.2, "l") and not nah(x, z, 1.8, "s") and sicht(x, z, 5): setze("busch", x, z, None, z_.uniform(.7, 1.3)); merke(x, z, "s")
    # 7. Zaun mit Torpfeilern
    n = round(2 * PI * ZAUN / 3); offen = [math.degrees(math.atan2(ACHSE[1] + 1, ZAUN))] + [math.degrees(math.atan2(ALLEE / 2 + 1, ZAUN))] * 7
    for i in range(n):
        t = 360 * (i + .5) / n
        if all(abs((t - q + 180) % 360 - 180) > h + .25 for q, h in zip(TORE, offen)) and abs(t - SERVICE) > .95: setze("zaun", *pp(t, ZAUN), t, 1.0, -.1)
    for q, h in [*zip(TORE, offen), (SERVICE, .75)]:
        for s in (-1, 1):
            o = ort(*pp(q + s * h, ZAUN), q); U.kiste("stein", o, -.9, .9, -.9, .9, G - .2, G + .5); U.kiste("stein", o, -.7, .7, -.7, .7, G + .5, G + 4.2); gesims(lambda u, n, y, o=o: o(u, n, y), .7, .7, G + 4.2, .4, .3); U.schmuck.kranz(o, 0, G + 3.0, .7, .5); (U.schmuck.kugel(o, 0, 0, G + 5.3, .5), LAMPEN.append((*pp(q + s * h, ZAUN), 5.3)))
    ringband("strasse", 0, 0, ZAUN + 7, ZAUN + 16, G - .07, G - .07, 180); ringband("platte", 0, 0, ZAUN + 2.5, ZAUN + 7, G - .06, G - .06, 180)
    for i in range(180): t = 2 * i + .5; ringband("zebra", 0, 0, ZAUN + 11.4, ZAUN + 11.6, G - .055, G - .055, 1, t, t + .8)
    # 8. Menschen; vor den Blickpunkten bleibt die Sicht frei
    paare = [*blicke().values(), ((172, 0, 14), (132, 0, -1)), ((math.cos(.62) * 158, 0, math.sin(.62) * 158), (math.cos(.8) * 130, 0, math.sin(.8) * 130))]
    def sicht(x, z, d):
        for a, b in paare:
            q = math.dist((x, z), (a[0], a[2]))
            if q < d or q < 17 and abs(math.remainder(math.atan2(z - a[2], x - a[0]) - math.atan2(b[2] - a[2], b[0] - a[0]), 2 * PI)) < .3: return False
        return True
    for w in WEGE:
        for x, z, bl in entlang(w["p"], 9 if w["breite"] > 5 else 14, z_.uniform(2, 8), .01): d = z_.uniform(-.42, .42) * w["breite"]; t = math.radians(bl); x, z = x + d * math.cos(t), z + d * math.sin(t); (U_LEUTE.append((x, z, bl + 90 + 180 * (z_.random() < .5) + z_.uniform(-25, 25))) if bei(x, z) == WEG and sicht(x, z, 4) and math.hypot(x, z) < ZAUN + 2 else None)
    for _ in range(260): x, z = pp(z_.uniform(0, 360), z_.uniform(139, 174)); (U_LEUTE.append((x, z, z_.uniform(0, 360))) if bei(x, z) == WEG and sicht(x, z, 4) else None)
    bahnhof.bauen(globals_()); S.TEILE = alt; ZAHL.update(zaehlen(hoehe), bahn=bahnhof.zahlen(), schilder=len(U.SCHILDER) - stadion_schilder)
    for k, v in TEILE.items(): alt["p_" + k] = v; S.FARBEN["p_" + k] = S.FARBEN[k]


ZAHL = {}
def zaehlen(hoehe):
    b = {a: sum(math.hypot(*q[:2]) < ZAUN + 5 for k in l for q in ORTE.get(k, ())) for a, l in dict(baeume=("linde", "eiche", "ahorn", "buche", "birke", "kirsche", "fichte", "weide"), kandelaber=("kandelaber",), laternen=("laterne",), baenke=("bank",), buesche=("busch",), tische=("tisch", "schirmtisch", "schirmtisch2", "biertisch")).items()}
    a = [0] * 8
    for j in range(-N, N):
        for i in range(-N, N):
            if PLATZ ** 2 < i * i + j * j < ZAUN ** 2: a[RASTER[i + N + 2 * N * (j + N)]] += 1
    breit = sum(w["breite"] for w in WEGE if w["name"] in ("Allee", "Hauptachse"))
    return dict(b, hektar=PI * (ZAUN ** 2 - PLATZ ** 2) / 1e4, durchmesser=2 * ZAUN, wege=sum(w["laenge"] for w in WEGE) / 1000, gruen=(a[RASEN] + a[FREI] + a[BAUM] + a[BEET]) / sum(a), wasser=a[WASSER], breit=breit, buden=sum(q[1] == "Bude" for q in BAUTEN), essen=sum(q[1] in ("Café", "Restaurant") for q in BAUTEN) + 1, pavillons=sum(q[1] == "Pavillon" for q in BAUTEN), palmenhaus=[96, PALMENHAUS[2], round(hoehe, 1)], orangerie=[ORANGERIE[2], ORANGERIE[3]])


def blicke():
    """Auge und Ziel der Blickpunkte im Park."""
    p = lambda g, r, h=1.7: [round(q, 2) for q in (pp(g, r)[0], G + h, pp(g, r)[1])]; e = lambda x, z, h=1.7: [round(x, 2), round(G + h, 2), round(z, 2)]; gr, r, *_ = TEICH; o = ort(*pp(gr, r), gr); w = lambda u, n, h: e(*o(u, n, 0)[::2], h)
    return dict(achse=[e(392, 12), e(200, -2, 12)], orangerie=[e(306, -58), e(268, -86, 6)], orangerieinnen=[e(ORANGERIE[0] + 32, ORANGERIE[1] - 2, 2.2), e(ORANGERIE[0] + 14, ORANGERIE[1] + 1, 2.3)], palmenhaus=[e(250, 60), e(283, 92, 8)], palmeninnen=[e(PALMENHAUS[0] + 12.5, PALMENHAUS[1], 2.1), e(PALMENHAUS[0], PALMENHAUS[1] + .5, 6)], teich=[w(-40, 38.6, 1.7), w(8, 2, 3.0)], see=[w(-14, -39, 1.7), w(4, -72, 5)], spiel=[p(63.2, 262), p(67.8, 281, 2.4)], rosen=[e(*[q + d for q, d in zip(pp(*ROSEN[:2]), (17, -15))]), e(*pp(*ROSEN[:2]), 2)], musik=[p(161.5, 281), p(156.8, 259, 3.2)],
                markt=[p(296.0, 270), p(290.6, 266, 1.9)], allee=[p(135.9, 340), p(134.6, 190, 8)], labyrinth=[p(329.0, 277, 16), p(322.5, 250, 0)], wald=[p(188, 310.5), p(190.6, 296, 2.5)], pfad=[p(230.5, 262), p(238, 268, 2.2)], tor=[e(424, 0), e(300, 0, 8)])


def packe(l, s=100): return base64.b64encode(struct.pack(f"<{len(l)}h", *(round(v * s) for v in l))).decode()


def daten():
    m = {}
    for n, f in MUSTER.items():
        m[n] = [[[k, [round(c, 3) for c in S.FARBEN[k]], base64.b64encode(struct.pack(f"<{9 * len(d)}h", *(round(v * 1000) for t in d for i in t for v in p[i]))).decode()] for k, (p, d) in teile.items()] for teile in f]
    orte = {n: base64.b64encode(b"".join(struct.pack("<5h", round(x * 40), round(z * 40), round(y * 100), round(w % (2 * PI) * 5000), round(s * 1000)) for x, z, y, w, s in l)).decode() for n, l in ORTE.items()}
    return dict(muster=m, orte=orte, leute=base64.b64encode(b"".join(struct.pack("<5h", round(q[0] * 40), round(q[1] * 40), round((q[4] if len(q) > 4 else -.05) * 100), round(math.radians(q[2]) % (2 * PI) * 5000), round((q[3] if len(q) > 3 else 1) * 1000)) for q in U_LEUTE)).decode(), lampen=[[round(a, 1), round(b, 1), h] for a, b, h in LAMPEN], blick={**blicke(), **bahnhof.blicke()}, loecher=bahnhof.loecher(), zaun=ZAUN)


def pruefen(ok, z):
    r = []; q = ZAHL; p = z["summe"]; namen = {0: "Rasen", 1: "Weg", 2: "Bau", 3: "Wasser", 4: "Spielplatz"}; k = {}
    for n, a, x, zz in KONFLIKTE: k.setdefault((n, namen[a]), []).append((x, zz))
    for (n, a), l in k.items(): print("       Überschneidung", n, a, len(l), l[:3])
    r.append(ok(not k, f"Park: {len(BAUTEN)} Bauten, Teich, Spielplätze und Wege überschneiden sich nicht"))
    r.append(ok(q["breit"] >= p / 600 * 1.2, f"Alleen zusammen {q['breit']:.0f} m breit für {p} Plätze (nötig {p / 500:.0f} m)"))
    r.append(ok(q["baeume"] > 1500, f"{q['baeume']} Bäume, {q['kandelaber']} Kandelaber, {q['laternen']} Laternen, {q['baenke']} Bänke, {q['wege']:.1f} km Wege, {q['gruen']:.0%} der {q['hektar']:.1f} ha grün"))
    dunkel = [0, 0]; g = {}
    for x, zz, _ in LAMPEN: g.setdefault((int(x // 30), int(zz // 30)), []).append((x, zz))
    for w in WEGE:
        for x, zz, _ in entlang(w["p"], 5, 2, .01):
            if PLATZ < math.hypot(x, zz) < ZAUN: d = min((math.dist((x, zz), a) for i in (-1, 0, 1) for j in (-1, 0, 1) for a in g.get((int(x // 30) + i, int(zz // 30) + j), ())), default=99); dunkel[0] += d > 22; dunkel[1] += 1
    r.append(ok(dunkel[0] / dunkel[1] < .02, f"Licht: {1 - dunkel[0] / dunkel[1]:.1%} der Wege liegen höchstens 22 m von einer Laterne"))
    vor = lambda x, zz: form.radius(x, zz) - S.umlaeufe.FASSADE; platz = 160 - form.pol(0, S.umlaeufe.FASSADE, 0)[0]; frei_ = min(vor(x, zz) for n, l in ORTE.items() if n not in ("kandelaber", "bank") for x, zz, *_ in l); bud = min(vor(x, zz) for _, _, x, zz, *_ in BAUTEN) - 2; r.append(ok(min(frei_, bud, platz) >= 12, f"vor der Fassade bleiben ringsum mindestens {platz:.0f} m frei für Besucher und Feuerwehr"))
    r.append(bahnhof.pruefen(ok)); return all(r)


def svg():
    """Plan des Parks."""
    X = 440; hexe = lambda c: "#%02x%02x%02x" % tuple(round(v * 255) for v in S.FARBEN[c]); o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-480 {-X} 1320 {2 * X}" font-family="Helvetica,Arial,sans-serif"><title>Parkanlage</title><rect x="-480" y="{-X}" width="1320" height="{2 * X}" fill="#e3e8d6"/><circle r="{ZAUN + 11}" fill="none" stroke="#8b8d8e" stroke-width="9"/><circle r="{ZAUN}" fill="#bcd3a0" stroke="#26483c" stroke-width="1.6"/>']
    BO, BT = bahnhof.svg(None); o[-1] = o[-1].replace('<circle r="' + str(ZAUN + 11), "".join(BO) + '<circle r="' + str(ZAUN + 11), 1); pl = lambda p: " ".join(f"{a:.1f},{b:.1f}" for a, b in p)
    for g, r, R, f in ((*WIESE, "#cfe2ae"), (*SPIEL, hexe("sand")), (*WALD, hexe("rinde")), (*ROSEN, "#e8b9bd"), (*MARKT, hexe("platte")), (*STAUDEN, "#c9b4d6"), (*LABYRINTH, "#5f8a4e")): x, z = pp(g, r); o.append(f'<circle cx="{x:.1f}" cy="{z:.1f}" r="{R}" fill="{f}"/>')
    for w in WEGE: o.append(f'<polyline points="{pl(w["p"])}" fill="none" stroke="#f3ead3" stroke-width="{w["breite"]}"/>')
    q = ort(0, 0, SERVICE); a, b = q(0, 199, 0), q(0, ZAUN + 8, 0); o.append(f'<path d="M{a[0]:.1f} {a[2]:.1f}L{b[0]:.1f} {b[2]:.1f}" stroke="#77797b" stroke-width="7.5"/><circle r="{PLATZ}" fill="#e6dfce"/><circle cx="292" r="25" fill="#f3ead3"/><circle cx="292" r="8.6" fill="{hexe("teich")}"/>')
    g, r, a, b = TEICH; t = ort(*pp(g, r), g); rr = lambda w: (1 + .07 * math.sin(3 * w + 1) + .05 * math.sin(5 * w)); o.append(f'<polygon points="{pl(t(a * rr(w) * math.cos(w), b * rr(w) * math.sin(w), 0)[::2] for w in (PI / 32 * i for i in range(64)))}" fill="{hexe("teich")}"/>'); i = t(20, 4, 0); o.append(f'<circle cx="{i[0]:.1f}" cy="{i[2]:.1f}" r="10" fill="#bcd3a0"/>')
    for n, f, rad in (("linde", "#4f8a3a", 3.6), ("ahorn", "#5f9a42", 3.8), ("eiche", "#3f7532", 4.6), ("buche", "#7a3b3a", 4.4), ("birke", "#8fb356", 2.6), ("fichte", "#2b5a3a", 2.6), ("kirsche", "#e9a9b8", 2.8), ("weide", "#9dbb5e", 4)): o.append(f'<path d="{"".join(f"M{x:.0f} {z:.0f}h0" for x, z, *_ in ORTE.get(n, ()))}" stroke="{f}" stroke-width="{2 * rad:.1f}" stroke-linecap="round" opacity=".8"/>')
    o.append(f'<path d="{"".join(f"M{x:.0f} {z:.0f}h0" for x, z, _ in LAMPEN)}" stroke="#e08a00" stroke-width="2.4" stroke-linecap="round"/>')
    for n, art, x, z, bl, b, t_ in BAUTEN:
        if n == "Heckenlabyrinth" or art in ("Bahnhof", "Haltestelle"): continue
        q = ort(x, z, bl); f = {"Bude": "#c4552d", "Pavillon": "#7d5aa6", "Gewächshaus": "#2c7f8c", "Toiletten": "#666"}.get(art, "#a8432f"); o.append(f'<polygon points="{pl(q(u, v, 0)[::2] for u, v in ((-b / 2, -t_ / 2), (b / 2, -t_ / 2), (b / 2, t_ / 2), (-b / 2, t_ / 2)))}" fill="{f}" stroke="#fff" stroke-width=".8"/>')
    o.append(f'<polygon points="{" ".join(f"{x},{y}" for x, y in form.linie(S.umlaeufe.FASSADE))}" fill="#8d9793" stroke="#444" stroke-width="1.5"/><circle r="63" fill="#5d9a4b"/>'); T = lambda x, y, s, g=9: o.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{g}" font-weight="700" text-anchor="middle" fill="#16201c" stroke="#fff" stroke-width="2.4" paint-order="stroke">{s}</text>')
    T(0, 96, "Stadion", 15); T(155, 3, "Portal"); T(-150, 3, "Videowand", 7)
    for n, art, x, z, *_ in BAUTEN:
        if art not in ("Bude", "Toiletten", "Bahnhof", "Haltestelle"): T(x, z + (22 if art == "Gewächshaus" else 12), n)
    for g, r, s in ((*SPIEL[:2], "Großer Spielplatz"), (*WALD[:2], "Waldspielplatz"), (WIESE[0], WIESE[1] + 30, "Festwiese"), (ROSEN[0], ROSEN[1] + 20, "Rosengarten"), (*MARKT[:2], "Markt mit Buden"), (TEICH[0] + 6, TEICH[1], "Teich")): x, z = pp(g, r); T(x, z + 3, s)
    [T(*q) for q in BT]; x, z = pp(SERVICE, 300); T(x, z, "Zufahrt Rampe", 7); o.append(f'<path d="M{-X + 14} {X - 16}h100" stroke="#222" stroke-width="3"/>'); T(-X + 64, X - 22, "100 m"); o.append(f'<circle cx="{X - 130}" cy="{X - 20}" r="2.4" fill="#e08a00"/>'); T(X - 78, X - 17, "Laterne, Kandelaber", 8); return "\n".join(o + ["</svg>"])
