"""Bahnhof mit Vorplatz, Parkhaus unter dem Vorplatz und Haltestelle für Straßenbahn und Bus. Wird von park.py aufgerufen und nutzt dessen Bausteine.

Der Bahnhof ist ein Kopfbahnhof in der Verlängerung der Hauptachse (x > 0), die Haltestelle liegt gegenüber am Tor hinter der Videowand (x < 0).
Achsen: x nach außen, z quer dazu, wie im ganzen Modell; Höhen über dem Gelände G."""
import math

PI = math.pi
# ---------------------------------------------------------------- MASSE
HAUS = (512.0, 11.0, 52.0)                      # Empfangsgebäude: Mitte x, halbe Tiefe, halbe Breite
QUER = (523.0, 545.0); STEIG = (545.0, 765.0)   # Querbahnsteig und Bahnsteige
STEIGE = (-18.4, 0.0, 18.4); STEIGBREITE = 10.6; GLEIS = 6.95        # Mitten der drei Bahnsteige, Breite, Abstand der Gleisachse von der Mitte
HOCH = .76                                      # Bahnsteig über Schienenoberkante (EBO § 13)
HALLE = (523.0, 743.0, 30.0, 6.0, 17.0)         # von, bis, halbe Spannweite, Höhe der Seitenwand, Stich des Bogens
VORPLATZ = 70.0                                 # halbe Breite
PH = (430.0, 498.0, 72.0); DECKE, EBENEN = .9, (3.8, 7.1); LICHT = 2.9       # Parkhaus: x von, bis, halbe Länge; Boden der Ebenen unter dem Gelände
MODUL, STAND, GASSE = 16.0, 5.0, 6.0; PLATZB = 2.5
RAMPE = (437.0, 443.0, 28.0)                    # Einfahrten im Norden und Süden: x von, bis, Länge
INNEN = (491.5, 496.5, 28.0)                    # Rampen zwischen den Ebenen
KERN = (460.8, 467.2, 29.6, 38.6)               # Aufgänge: x von, bis, |z| von, bis
GANG = (9.0, 12.0)                              # zwei Treppen in die Bahnhofshalle: |z| von, bis
NOT = [(x, s * z) for x, z in ((431.9, 22.5), (431.9, 52.5), (450.5, 9.0), (480.0, 9.0), (464.0, 65.0), (482.5, 42.0), (496.4, 63.0)) for s in (-1, 1)]     # Nottreppen, oben Litfaßsäulen
STRASSE, SPUR, KANTE, STEIGB, STEIGL = -452.0, 3.5, .22, 4.6, 90.0   # Haltestelle: Mitte x, Fahrspur, Bordhöhe, Breite, Länge
ZUG = (8, 26.3, 1200); BAHN = (36.85, 2.3, 216); BUS = (18.0, 2.55, 100)       # Wagen je Zug, Länge, Fahrgäste; Straßenbahn; Gelenkbus
ANTEIL = dict(bahn=.72, stop=.25); STUNDEN = 2.0
FARBEN = dict(schotter=(.47, .44, .41), schiene=(.60, .60, .62), schwelle=(.40, .35, .30), bahnsteig=(.78, .75, .69), leitstreifen=(.95, .94, .90), zuggruen=(.12, .38, .30), zugcreme=(.94, .91, .82), tg_wand=(.90, .90, .86), tg_boden=(.52, .54, .55), tg_linie=(.95, .95, .92), tg_gruen=(.22, .50, .40), hallenglas=(.70, .86, .86), ziffer=(.96, .95, .90))
STELLEN = []; MASSE = {}


def welt(u, n, y): return (u, y, n)


def platte(farbe, x0, x1, z0, z1, y, loecher=()):
    """Waagerechte Fläche mit rechteckigen Öffnungen (x0, x1, z0, z1)."""
    xs = sorted({x0, x1, *(min(max(v, x0), x1) for l in loecher for v in l[:2])}); zs = sorted({z0, z1, *(min(max(v, z0), z1) for l in loecher for v in l[2:])})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            m, n = (a + b) / 2, (c + d) / 2
            if not any(l[0] < m < l[1] and l[2] < n < l[3] for l in loecher): V(farbe, (a, y, c), (b, y, c), (b, y, d), (a, y, d))


def uhr(o, u, n, y, r):
    """Uhr an einer Wand, zeigt fünf vor acht."""
    W = Q.walze; W("gold", o, u, y, r * 1.12, n, n + .1, 20); W("ziffer", o, u, y, r, n, n + .14, 20)
    for i in range(12): w = PI / 6 * i; T("schwarz", o(u + r * .8 * math.sin(w), n + .16, y + r * .8 * math.cos(w)), o(u + r * .93 * math.sin(w), n + .16, y + r * .93 * math.cos(w)), r * .07, .02)
    for w, l, b in ((math.radians(237.5), .5, .1), (math.radians(330), .75, .07)): T("schwarz", o(u, n + .17, y), o(u + r * l * math.sin(w), n + .17, y + r * l * math.cos(w)), r * b, .02)


def leute(x, z, b, y=0.0): A.U_LEUTE.append((x, z, b, 1.0, y))
def licht(art, x, z, h, y=0.0): A.setze(art, x, z, None, 1.0, y); A.LAMPEN.append((x, z, h + y))


# ---------------------------------------------------------------- Empfangsgebäude
def empfang():
    x, t, b = HAUS; o = A.ort(x, 0, 180); K = U.kiste; D = Q.drehform; g = G + .02; h = 10.4; M, TB = 17.0, 3.6; oben = g + h; H = g + 18.5; P1 = "putz1"
    vorn = lambda u, n, y: o(u, t + n, y); hinten = lambda u, n, y: o(-u, -t - n, y)
    platte("platte", x - t - .5, x + t, -b - .4, b + .4, g, loecher_halle())
    for i in range(-17, 17):                # Boden der Halle im Schachbrett
        for j in range(-11, 11, 1):
            if (i + j) % 2 and not (GANG[0] - 1.1 < abs(i + .5) < GANG[1] + 1.1 and -1 < j < 9): V("steindunkel", *(o(i + p, j + q, g + .012) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))))
    for s in (-1, 1):
        a, c = sorted((s * (M + 2 * TB), s * (b - 7))); n = 5; m = [a + (c - a) * (i + .5) / n for i in range(n)]
        A.bogenwand(P1, vorn, a, c, g, oben, m, 1.35, g + 5.2, tuer=(2,), sockel=.7, sprossen=2); A.bogenwand(P1, hinten, -c, -a, g, oben, [-v for v in m[::-1]], 1.5, g + 5.0, tuer=range(n), glas=None)
        for i in range(n + 1): u = a + (c - a) * i / n; Q.saeule(vorn, u, 0, .38, g, oben - .1, "ionisch")
        for i, k in enumerate(m):           # Kränze und goldene Bänder über den Fenstern
            Q.kranz(vorn, k, oben - 1.5, .06, .55); [K("gold", vorn, k + e * .95 - .04, k + e * .95 + .04, 0, .07, oben - 2.6, oben - .7) for e in (-1.05, -.8, .8, 1.05)]
        K("stein", o, a, c, -t - .3, t + .75, oben, oben + .7); A.gelaender("stein", o, a, c, t + .45, oben + .7, oben + 1.7, .6)
        for i in range(n + 1): D("stein", o, a + (c - a) * i / n, t + .45, [(.22, oben + 1.7), (.13, oben + 1.85), (.42, oben + 2.3), (.32, oben + 2.6), (.44, oben + 2.7), (.01, oben + 2.75)], 8, 0, False)
        [V("kupfer", *q) for q in ((o(a, -t, oben + .7), o(c, -t, oben + .7), o(c, -3, oben + 3.6), o(a, -3, oben + 3.6)), (o(a, t - .6, oben + .7), o(c, t - .6, oben + .7), o(c, 3, oben + 3.6), o(a, 3, oben + 3.6)), (o(a, -3, oben + 3.6), o(c, -3, oben + 3.6), o(c, 3, oben + 3.6), o(a, 3, oben + 3.6)))]
        V("decke", *(o(u, n, oben - .05) for u, n in ((a, -t), (c, -t), (c, t), (a, t))))
        # Eckbau mit Säulenpaaren und Kuppeldach
        a, c = sorted((s * (b - 7), s * b)); e = (a + c) / 2; v = lambda u, n, y: o(u, t + 1.2 + n, y); E = oben + 1.6
        A.bogenwand(P1, v, a, c, g, E, [e], 1.7, g + 5.2, tuer=(0,)); A.bogenwand(P1, hinten, -c, -a, g, E, [-e], 1.5, g + 5.0, sockel=1); seite = lambda u, n, y, s=s: o(s * (b + n), -s * u, y); A.bogenwand(P1, seite, -t - 1.2, t, g, E, [-8, -2.8, 2.8, 8] if s < 0 else [-9.2, -4, 1.2, 6.6], 1.3, g + 5.2) if s > 0 else A.bogenwand(P1, lambda u, n, y: o(-b - n, u, y), -t, t + 1.2, g, E, [-6.6, -1.2, 4, 9.2], 1.3, g + 5.2)
        K(P1, o, s * (b - 7) - .02, s * (b - 7) + .02, -t, t + 1.2, g, E)
        for u in (a + .55, a + 1.45, c - 1.45, c - .55): Q.saeule(v, u, 0, .38, g, E - .6, "ionisch")
        K("stein", o, a - .3, c + .3, -t - .3, t + 2.0, E - .5, E + .2); Q.giebel(v, e, 3.9, E + .2, 1.7, -.6, .8, True); w = lambda u, n, y, e=e: o(e + u, n + .6, y)
        A.rechteck("kupfer", w, [(3.6, t + .6, E + .2), (3.0, t, E + 2.4), (2.2, t - .8, E + 3.8), (1.2, t - 1.8, E + 4.4)]); [D("gold", w, 0, q, [(.12, E + 4.4), (.3, E + 4.8), (.06, E + 5.2), (.0, E + 6.2)], 8, 0, False) for q in (-t + 2.2, t - 2.2)]
        # Uhrturm
        c0 = s * (M + TB); w = lambda u, n, y, c0=c0: o(c0 + u, t - TB + .8 + n, y); T0 = g + 24.0
        for k in range(4):
            f, hb = A.seite(w, TB, TB, k); A.bogenwand(P1, f, -TB, TB, g, g + 12, [0], 1.2, g + 5.2, tuer=(0,) if k == 0 else (), sockel=1.2) if k in (0,) else K(P1, f, -TB, TB, -.02, 0, g, g + 12); K(P1, f, -TB, TB, -.02, 0, g + 12, T0); [K("stein", f, q - .4, q + .4, 0, .2, g, T0) for q in (-TB + .4, TB - .4)]
            K("stein", f, -TB, TB, 0, .35, g + 12, g + 12.6); K("stein", f, -TB, TB, 0, .35, g + 17.6, g + 18.1); [K("gold", f, q - .06, q + .06, 0, .08, g + 13.2, g + 17.2) for q in (-1.9, -1.6, 1.6, 1.9)]; V("scheibe", *(f(p, .03, y) for p, y in ((-.8, g + 13.4), (.8, g + 13.4), (.8, g + 17), (-.8, g + 17)))); uhr(f, 0, .05, g + 20.9, 2.0)
        A.gesims(w, TB, TB, T0, .9, .6); D("kupfer", w, 0, 0, [(TB * 1.05, T0 + .9), (TB * 1.12, T0 + 1.6), (TB * .98, T0 + 3.0), (TB * .66, T0 + 4.5), (TB * .3, T0 + 5.3), (.9, T0 + 5.7)], 16, 0, False)
        for i in range(8): a_ = PI / 4 * i; T("eisen", w(.8 * math.sin(a_), .8 * math.cos(a_), T0 + 5.6), w(.8 * math.sin(a_), .8 * math.cos(a_), T0 + 7.4), .14, .14)
        D("lichtwarm", w, 0, 0, [(.45, T0 + 5.9), (.45, T0 + 7.1)], 8, 0, False); D("kupfer", w, 0, 0, [(1.15, T0 + 7.4), (.8, T0 + 8.1), (.12, T0 + 8.6)], 12, 0, False); D("gold", w, 0, 0, [(.1, T0 + 8.6), (.32, T0 + 9.0), (.07, T0 + 9.4), (.0, T0 + 11)], 8, 0, False)
    # Mittelbau: großer Bogen mit strahlenförmigen Sprossen, darunter fünf offene Türen, davor Säulen und Giebel
    v = lambda u, n, y: o(u, t + 1.6 + n, y); r = 10.6; ya = g + 5.6; seg = 24; f = lambda x_: ya + math.sqrt(max(0, r * r - x_ * x_)); xs = [-r * math.cos(PI * i / seg) for i in range(seg + 1)]
    for W_, glas in ((v, True), (hinten, True)):
        for a, c in ((-M, -r), (r, M)): V(P1, W_(a, 0, g), W_(c, 0, g), W_(c, 0, H), W_(a, 0, H))
        for a, c in zip(xs, xs[1:]): V(P1, W_(a, 0, f(a)), W_(c, 0, f(c)), W_(c, 0, H), W_(a, 0, H)); V("gewaechs", W_(a, -.5, ya), W_(c, -.5, ya), W_(c, -.5, f(c)), W_(a, -.5, f(a)))
        Q.bogen("stein", W_, ya, r, r + .8, -.5, .25, 24); Q.bogen("gold", W_, ya, r + .8, r + 1.0, -.56, .2, 24); K("stein", W_, -r, r, -.6, .1, ya - .9, ya)
        for i in range(1, 12): w = PI * i / 12; T("eisengruen", W_(2.6 * math.cos(w), -.45, ya + 2.6 * math.sin(w)), W_(r * math.cos(w), -.45, ya + r * math.sin(w)), .16, .16)
        for q in (2.6, 5.2, 7.9): [T("eisengruen", W_(q * math.cos(PI * i / 20), -.45, ya + q * math.sin(PI * i / 20)), W_(q * math.cos(PI * (i + 1) / 20), -.45, ya + q * math.sin(PI * (i + 1) / 20)), .14, .14) for i in range(20)]
        for i in range(6): u = -r + 2 * r * i / 5; K("stein", W_, u - .35, u + .35, -.7, .2, g, ya - .9)
    for s in (-1, 1):
        for u in (12.6, 15.4): Q.saeule(v, s * u, 1.0, .72, g, H - 1.0, "ionisch", 16, False)
        K("stein", v, *sorted((s * 11.6, s * 16.4)), 0, 2.0, g - .3, g + .9); K(P1, o, s * M - .05, s * M + .05, -t, t + 1.6, g, H)
        for i in range(6): p = o(s * (M + .3), 0, 0)
    K("stein", v, -M - .3, M + .3, -2 * t - 1.8, 2.1, H - 1.0, H + .4); Q.giebel(v, 0, M + .6, H + .4, 5.4, -3, 2.3); Q.kranz(v, 0, H + 2.9, 2.2, 1.0); [K("gold", v, s * 5 - 1.6, s * 5 + 1.6, 2.12, 2.2, H + 1.7 + .35 * i, H + 1.82 + .35 * i) for s in (-1, 1) for i in range(3)]
    [V("kupfer", v(0, 2.2, H + 5.9), v(0, -2 * t - 1.6, H + 5.9), v(s * (M + .5), -2 * t - 1.6, H + .5), v(s * (M + .5), 2.2, H + .5)) for s in (-1, 1)]; [V(P1, v(-M, -2 * t - 1.6, H + .4), v(M, -2 * t - 1.6, H + .4), v(0, -2 * t - 1.6, H + 5.8), v(0, -2 * t - 1.6, H + 5.8))]
    A.schild(v, 0, 2.14, H - .28, 180, "BAHNHOF", 12, 1.15)
    for s in (-1, 1): D("stein", v, s * (M - .6), 1.4, [(.7, H + .4), (.7, H + 1.2), (.3, H + 1.4), (.9, H + 2.3), (.6, H + 2.9), (.01, H + 3.0)], 10, 0, False)
    for i in range(12):                       # Glasvordach des Jugendstils über den Türen
        a, c = -r + 2 * r * i / 12, -r + 2 * r * (i + 1) / 12; q = lambda u: 5.2 - 1.5 * (u / r) ** 2; V("gewaechs", v(a, .3, ya - .2), v(c, .3, ya - .2), v(c, q(c), ya - .75), v(a, q(a), ya - .75)); T("eisengruen", v(a, .3, ya - .2), v(a, q(a), ya - .75), .09, .14); T("gold", v(a, q(a), ya - .75), v(c, q(c), ya - .75), .1, .22)
    # Halle innen: Tonnengewölbe mit goldenen Gurten, Leuchter, Bänke, Fahrkarten
    R = M - .3; yb = H - 1.2 - 5.2; bg = [(R * math.cos(PI * i / 18), yb + 5.0 * math.sin(PI * i / 18)) for i in range(19)]
    for (a, y), (c, y2) in zip(bg, bg[1:]):
        V("decke", o(a, -t, y), o(c, -t, y2), o(c, t + 1.6, y2), o(a, t + 1.6, y))
        for n in (-6, 0, 6): V("gold", o(a, n - .3, y - .06), o(c, n - .3, y2 - .06), o(c, n + .3, y2 - .06), o(a, n + .3, y - .06))
    for n in (-5.5, 5.5):
        for u in (-8, 8): D("lichtwarm", o, u, n, [(.1, g + 7.4), (.75, g + 7.9), (.6, g + 8.5), (.1, g + 8.7)], 10, 0, False); D("gold", o, u, n, [(1.2, g + 8.3), (1.25, g + 8.5), (.1, g + 9.0), (.04, g + 14)], 10, 0, False)
    for s in (-1, 1):
        f = (lambda u, n, y: o(M - n, -u, y)) if s > 0 else (lambda u, n, y: o(-M + n, u, y))
        for i, (u, name) in enumerate(((-6.5, "Fahrkarten"), (0, "Blumen"), (6.5, "Presse")) if s > 0 else ((-6.5, "Bäckerei"), (0, "Café"), (6.5, "Auskunft"))):
            K("holz", f, u - 2.6, u + 2.6, .1, .4, g, g + 1.05); V("scheibe", *(f(p, .12, y) for p, y in ((u - 2.5, g + 1.05), (u + 2.5, g + 1.05), (u + 2.5, g + 3.3), (u - 2.5, g + 3.3)))); K("holz", f, u - 2.7, u + 2.7, .05, .5, g + 3.3, g + 4.2); a_, y_, c_ = f(u, .54, g + 3.75); U.SCHILDER.append((a_, y_, c_, math.atan2(f(0, 1, 0)[2] - f(0, 0, 0)[2], f(0, 1, 0)[0] - f(0, 0, 0)[0]), 4.4, .7, name, 1))
        for q in (-3, 3): p = o(s * 6, q, 0); A.setze("bank", p[0], p[2], 180 if q > 0 else 0)
    A.BAUTEN.append(("Bahnhof", "Bahnhof", x, 0, 180, 2 * b, 2 * t))


# ---------------------------------------------------------------- Gleise, Bahnsteige und Bahnsteighalle
def schiene_y(x): return G - HOCH + (max(0, min(x, 1000) - 780) / 170) * 1.1
def gleise():
    """Sechs Gleise am Bahnsteig, draußen vier: (Lage am Bahnsteig, Lage auf der Strecke)."""
    return [(m + s * GLEIS, math.copysign(2.25 if abs(m + s * GLEIS) < 9 else 6.75, m + s * GLEIS)) for m in STEIGE for s in (-1, 1)]
def gleis_z(a, b, x): t = min(1, max(0, (x - 775) / (930 - 775))); return a + (b - a) * t * t * (3 - 2 * t)


def bett(x): t = min(1, max(0, (x - 775) / 155)); return 29.6 + (9.6 - 29.6) * t * t * (3 - 2 * t)


def bahn():
    K = U.kiste; ENDE = 1500; xs = [QUER[1] - .1, 660, 775, *range(785, 931, 12), 930, 960, 1000, 1150, ENDE]; xs = sorted(set(xs))
    for a, b in zip(xs, xs[1:]):
        ya, yb = schiene_y(a) - .2, schiene_y(b) - .2; V("schotter", (a, ya, -bett(a)), (b, yb, -bett(b)), (b, yb, bett(b)), (a, ya, bett(a)))
        for s in (-1, 1): V("schotter" if a > 700 else "beton", (a, ya, s * bett(a)), (b, yb, s * bett(b)), (b, G - .1, s * (bett(b) + 1.9)), (a, G - .1, s * (bett(a) + 1.9)))
    for i, (m, ziel) in enumerate(gleise()):
        px = [QUER[1] + 1, 775, *range(785, 930, 10), 930, 1000, ENDE]
        if m != max((q for q in gleise() if q[1] == ziel), key=lambda q: abs(q[0]))[0]: px = [p for p in px if p <= 930]
        for a, b in zip(px, px[1:]):
            for s in (-.75, .75): T("schiene", (a, schiene_y(a) - .07, gleis_z(m, ziel, a) + s), (b, schiene_y(b) - .07, gleis_z(m, ziel, b) + s), .08, .15)
        for k in range(int((min(px[-1], 960) - 548) / 1.3)): x = 548 + 1.3 * k; z = gleis_z(m, ziel, x); y = schiene_y(x) - .16; V("schwelle", (x, y, z - 1.3), (x + .28, y, z - 1.3), (x + .28, y, z + 1.3), (x, y, z + 1.3))
        for s in (-.75, .75): T("rot", (QUER[1] + 1.6, G - HOCH, m + s), (QUER[1] + 1.6, G + .5, m + s), .25, .25)
        T("rot", (QUER[1] + 1.6, G + .3, m - 1.3), (QUER[1] + 1.6, G + .3, m + 1.3), .3, .4); wire = [548, 660, 775, 850, 930, ENDE]
        for a, b in zip(wire, wire[1:]): T("metall", (a, schiene_y(a) + 5.5, gleis_z(m, ziel, a)), (b, schiene_y(b) + 5.5, gleis_z(m, ziel, b)), .04, .04)
    for x in range(790, 1500, 60):                 # Masten der Oberleitung
        w = bett(x) + .5; y = schiene_y(x); [T("eisengruen", (x, y - .4, s * w), (x, y + 7.6, s * w), .3, .3) for s in (-1, 1)]; T("eisengruen", (x, y + 7.3, -w), (x, y + 7.3, w), .25, .45); [T("eisengruen", (x, y + 7.2, z), (x, y + 5.5, z), .06, .06) for z in sorted({round(gleis_z(a, b, x), 2) for a, b in gleise()})]
    platte("platte", QUER[0], QUER[1], -29.8, 29.8, G + .012); V("bahnsteig", *((QUER[1], y, z) for y, z in ((G - 1, -29.8), (G - 1, 29.8), (G + .012, 29.8), (G + .012, -29.8))))
    h = STEIGBREITE / 2
    for m in STEIGE:
        K("bahnsteig", welt, STEIG[0] - .2, STEIG[1], m - h, m + h, G - 1, G + .012); platte("bahnsteig", STEIG[0], STEIG[1], m - h, m + h, G + .014)
        for s in (-1, 1): platte("leitstreifen", STEIG[0], STEIG[1], *sorted((m + s * (h - .12), m + s * h)), G + .024); platte("leitstreifen", STEIG[0], STEIG[1], *sorted((m + s * (h - 1.5), m + s * (h - 1.2))), G + .022)
        n = STEIGE.index(m); x = STEIG[0] + 2.2
        for s in (-1, 1): T("eisengruen", (x, G, m + s * 3.2), (x, G + 4.2, m + s * 3.2), .16, .16); T("gold", (x, G + 4.2, m + s * 3.2), (x, G + 4.5, m + s * 3.2), .24, .24)
        K("eisengruen", welt, x - .14, x + .14, m - 3.2, m + 3.2, G + 3.1, G + 4.1)
        for f, d in ((180, -.17), (0, .17)): U.SCHILDER.append((x + d, G + 3.6, m, math.radians(f), 6.2, .8, f"Gleis {2 * n + 1} und {2 * n + 2}", 1))
        for k in range(9):
            x = 562 + 22 * k; A.setze("bank", x, m + .5, 90); A.setze("bank", x, m - .5, 270); A.setze("korb", x + 3, m)
            if x > HALLE[1] + 2: licht("laterne", x - 6, m, 3.35)
        q = lambda u, n_, y, m=m: (572 + u, y, m + n_); T("eisengruen", (572, G + 3.4, m), (572, G + 5.4, m), .1, .1); [uhr((lambda u, n_, y, s=s, m=m: (572 + s * n_, y, m - s * u)), 0, .02, G + 3.0, .55) for s in (-1, 1)]
        for x in range(550, 742, 9):
            for _ in range(3): leute(x + Z.uniform(0, 8), m + Z.uniform(-3.4, 3.4), Z.choice((0, 180, 90, 270)) + Z.uniform(-30, 30))
    for _ in range(90): leute(Z.uniform(503, 543), Z.uniform(-8, 8) if Z.random() < .7 else Z.choice((-1, 1)) * Z.uniform(13, 27), Z.choice((0, 180)) + Z.uniform(-40, 40))


def halle():
    a, b, w, hw, st = HALLE; K = U.kiste; n = round((b - a) / 10); p = lambda t, q=0: ((w + q) * math.cos(t), G + hw + (st + q) * math.sin(t)); S_ = 20; pt = [PI * i / S_ for i in range(S_ + 1)]
    for i in range(n + 1):
        x = a + (b - a) * i / n
        for t0, t1 in zip(pt, pt[1:]):
            (z0, y0), (z1, y1), (z2, y2), (z3, y3) = p(t0), p(t1), p(t0, -1.1), p(t1, -1.1); T("eisen", (x, y0, z0), (x, y1, z1), .4, .18); T("eisen", (x, y2, z2), (x, y3, z3), .3, .14); T("eisen", (x, y0, z0), (x, y3, z3), .1, .1)
        for s in (-1, 1): K("stein", welt, x - .7, x + .7, *sorted((s * (w - .7), s * (w + .7))), G - 1.2, G + hw + .3); K("gold", welt, x - .75, x + .75, *sorted((s * (w - .75), s * (w + .75))), G + hw - .5, G + hw - .3)
        if i % 2 and i < n: [(T("eisen", (x, p(PI / 2)[1] - 1, m), (x, G + 8.9, m), .05, .05), Q.drehform("lichtwarm", lambda u, k, y, m=m: (x + u, y, m + k), 0, 0, [(.1, G + 7.6), (.6, G + 8.1), (.45, G + 8.7), (.1, G + 8.9)], 8, 0, False)) for m in STEIGE]
    for i, (t0, t1) in enumerate(zip(pt, pt[1:])):
        (z0, y0), (z1, y1) = p(t0, .15), p(t1, .15); f = "kupfer" if i < 3 or i >= S_ - 3 else "hallenglas"; V(f, (a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)); T("eisen", (a, y0, z0), (b, y0, z0), .12, .12)
        if f == "hallenglas": [T("eisen", (a + 2.5 * k, y0, z0), (a + 2.5 * k, y1, z1), .05, .05) for k in range(1, round((b - a) / 2.5)) if k % 4]
    for i in range(n):
        x = a + (b - a) * (i + .5) / n
        for s in (-1, 1): f = (lambda u, k, y, s=s: (x + u, y, s * w + s * k)); A.bogenwand("putz1", f, -4.3, 4.3, G - 1.2, G + hw, [0], 3.2, G + 2.1, sockel=2.2, glas="gewaechs", sprossen=3)
    K("kupfer", welt, a, b, -4, 4, p(PI / 2)[1] + .2, p(PI / 2)[1] + 1.3); K("hallenglas", welt, a, b, -3, 3, p(PI / 2)[1] + 1.3, p(PI / 2)[1] + 2.0); K("kupfer", welt, a, b, -3.6, 3.6, p(PI / 2)[1] + 2.0, p(PI / 2)[1] + 2.2)
    for x, u0 in ((a + .3, 14.0), (b, 8.0)):        # Glasschürzen an beiden Enden
        for t0, t1 in zip(pt, pt[1:]):
            (z0, y0), (z1, y1) = p(t0), p(t1); c = G + u0
            if max(y0, y1) > c: q0, q1 = max(y0, c), max(y1, c); V("hallenglas", (x, c, z0), (x, c, z1), (x, q1, z1), (x, q0, z0)); T("eisen", (x, c, z0), (x, q0, z0), .14, .2) if q0 > c else None
        e = w * math.sqrt(max(0, 1 - ((u0 - hw) / st) ** 2)) if u0 > hw else w; T("eisen", (x, G + u0, -e), (x, G + u0, e), .3, .5); T("gold", (x, G + u0 - .32, -e), (x, G + u0 - .32, e), .34, .1)


def zug(x, z, muster=0):
    """Doppelstockzug aus acht Wagen, Kopf an Kopf mit dem Prellbock."""
    n, L, _ = ZUG; y = G - HOCH; K = U.kiste; b = 1.4
    for i in range(n):
        a, c = x + L * i + .25, x + L * (i + 1) - .25; k0, k1 = (1.6 if i == 0 else 0), (1.6 if i == n - 1 else 0); K("schwarz", welt, a + 1, c - 1, z - 1.1, z + 1.1, y + .15, y + .75)
        pr = [(b, .55), (b, 4.0), (b * .82, 4.5), (0, 4.62)]
        for (w0, h0), (w1, h1) in zip(pr, pr[1:]):
            q = lambda h, e: e * max(0, h - 1.2) / 3.4
            for s in (-1, 1): V("zugcreme" if h0 < 4 else "zuggruen", (a + q(h0, k0), y + h0, z + s * w0), (c - q(h0, k1), y + h0, z + s * w0), (c - q(h1, k1), y + h1, z + s * w1), (a + q(h1, k0), y + h1, z + s * w1))
        for e, k, r in ((a, k0, 1), (c, k1, -1)):
            f = lambda h: e + r * k * max(0, h - 1.2) / 3.4; V("zugcreme", (f(.55), y + .55, z - b), (f(.55), y + .55, z + b), (f(1.8), y + 1.8, z + b), (f(1.8), y + 1.8, z - b)); V("scheibe" if k else "zugcreme", (f(1.8), y + 1.8, z - b), (f(1.8), y + 1.8, z + b), (f(3.4), y + 3.4, z + b), (f(3.4), y + 3.4, z - b)); V("zuggruen", (f(3.4), y + 3.4, z - b), (f(3.4), y + 3.4, z + b), (f(4.6), y + 4.6, z + b * .5), (f(4.6), y + 4.6, z - b * .5))
            if k: [U.kiste("lichtwarm", welt, *sorted((e - .06 * r, e + .1 * r)), z + s * 1.0 - .18, z + s * 1.0 + .18, y + .95, y + 1.2) for s in (-1, 1)]
        for s in (-1, 1):
            zz = z + s * (b + .015); r = lambda f, a_, c_, h0, h1, d=0: V(f, (a_, y + h0, zz + s * d), (c_, y + h0, zz + s * d), (c_, y + h1, zz + s * d), (a_, y + h1, zz + s * d)); r("zuggruen", a + .1, c - .1, .6, 1.15); r("gold", a + .1, c - .1, 1.17, 1.25)
            for m in range(8): f0 = a + 5.2 + m * 2.0; r("scheibe", f0, f0 + 1.6, 1.45, 2.3); r("scheibe", f0, f0 + 1.6, 2.95, 3.75)
            for d in (a + 2.6, c - 4.0): r("zuggruen", d, d + 1.4, .7, 2.9, .01); r("scheibe", d + .15, d + .62, 1.4, 2.6, .02); r("scheibe", d + .78, d + 1.25, 1.4, 2.6, .02)


# ---------------------------------------------------------------- Vorplatz
def loecher_halle(): return [(503.6, 510.4, *sorted((s * GANG[0], s * GANG[1]))) for s in (-1, 1)]
def loecher_oben(): return [(461.4, 464.4, *sorted((s * 30.4, s * 37.6))) for s in (-1, 1)]


def vorplatz():
    K = U.kiste; n = 28; zs = [-VORPLATZ + 2 * VORPLATZ * i / n for i in range(n + 1)]; r = lambda z: math.sqrt((A.ZAUN + 16) ** 2 - z * z)
    for a, b in zip(zs, zs[1:]): V("platte", (r(a), G - .06, a), (430, G - .06, a), (430, G - .06, b), (r(b), G - .06, b))
    platte("platte", 430, 501, -VORPLATZ, VORPLATZ, G - .06, loecher_oben())
    for z in range(-66, 67, 12):                    # Bänder im Pflaster
        if not 28 < abs(z) < 40: platte("wegrand", 430, 500, z - .2, z + .2, G - .045)
    for x in (430, 446, 478, 494): platte("wegrand", x - .2, x + .2, -VORPLATZ, VORPLATZ, G - .045)
    for z in range(-20, 21): platte("zebra", A.ZAUN + 7.4, A.ZAUN + 15.2, z - .27, z + .27, G - .04) if z % 2 == 0 else None
    A.brunnen(464, 0, 7.5)
    for s in (-1, 1):
        for x0, x1, z0, z1, k in ((436, 452, 15, 21, ("rose", "lavendel")), (476, 492, 15, 21, ("tulpe", "margerite")), (436, 452, 47, 53, ("lavendel", "margerite")), (476, 492, 47, 53, ("rose", "tulpe"))):
            A.beet(welt, x0, x1, *sorted((s * z0, s * z1)), k, dichte=1.4); [A.setze("kugel", x, s * (z0 + z1) / 2, None, 1.1) for x in (x0 - 1.3, x1 + 1.3)]
            for x in (x0 + 4, x1 - 4): A.setze("bank", x, s * (z0 - 1.3), 90 if s < 0 else 270); A.setze("bank", x, s * (z1 + 1.3), 270 if s < 0 else 90)
        for x in (432, 455.5, 473, 496): [licht("kandelaber", x, s * z, 5.1) for z in ((11, 27, 43, 61) if x != 496 else (24, 43, 61))]
        for x in range(432, 500, 9): A.setze("linde", x, s * (VORPLATZ + 6), None, .95) if not 432 < x < 448 else None
        for i in range(6): A.setze("orange", 497, s * (19.5 + 5.2 * i), 180)
    for i in range(20):                              # Bäume entlang der Halle
        for s in (-1, 1): x = 530 + 12 * i; A.setze(("linde", "ahorn", "birke", "eiche")[(i + (s > 0)) % 4], x, s * (40 + Z.uniform(-2, 2)), None, Z.uniform(.85, 1.1)); A.setze("busch", x + 6, s * (36 + Z.uniform(-1, 1)), None, Z.uniform(.8, 1.2)); (A.setze(("ahorn", "linde", "fichte", "buche")[(i + 2 * (s > 0)) % 4], x + 5, s * (52 + Z.uniform(-3, 3)), None, Z.uniform(.8, 1.1)) if i % 3 else None)
    for _ in range(210):
        x, z = Z.uniform(412, 499), Z.gauss(0, 20)
        if all(math.dist((x, z), q) > 2 for q in NOT) and abs(z) < 62 and math.hypot(x - 464, z) > 9.5 and not (abs(abs(z) - 18) < 4.4 or abs(abs(z) - 50) < 4.4 or abs(abs(z) - 34) < 6.5 and 458 < x < 470) and math.dist((x, z), (430, 6)) > 9: leute(x, z, Z.choice((0, 180)) + Z.uniform(-35, 35))


# ---------------------------------------------------------------- Parkhaus
def einfahrt(s):
    """Straße vom Ring zur Rampe und weiter nach außen, neben der Bahn entlang."""
    x = (RAMPE[0] + RAMPE[1]) / 2; e = PH[2] + RAMPE[2]; r = A.ZAUN + 11.5; w = 6.0
    for p in ([(math.sqrt(r * r - 136 ** 2), s * 136), (420, s * 136), (433, s * 132), (x, s * 120), (x, s * (e - .1))], [(x, s * 121), (x + 5, s * 131), (458, s * 136), (490, s * 136), (1400, s * 136)]):
        q = [*A.glatt(p[:-1], 2.5), p[-1]]; l, m = A.linie(q, -w / 2), A.linie(q, w / 2)
        for i in range(len(q) - 1): V("strasse", (l[i][0], G - .05, l[i][1]), (l[i + 1][0], G - .05, l[i + 1][1]), (m[i + 1][0], G - .05, m[i + 1][1]), (m[i][0], G - .05, m[i][1]))
    x0, x1, L = RAMPE; K = U.kiste; F1 = G - EBENEN[0]
    V("strasse", (x0, G - .05, s * e), (x1, G - .05, s * e), (x1, F1, s * PH[2]), (x0, F1, s * PH[2])); V("tg_linie", *((x + d, G - .02 if z == e else F1 + .03, s * z) for d, z in ((-.07, e), (.07, e), (.07, PH[2]), (-.07, PH[2]))))
    for a in (x0, x1): V("stein", (a, G - .1, s * e), (a, F1, s * PH[2]), (a, G + .1, s * PH[2]), (a, G + .1, s * e)); A.gelaender("stein", lambda u, n, y, a=a: (a + n, y, u), *sorted((s * PH[2], s * e)), .15 if a == x1 else -.15, G - .1, G + 1.0, .6)
    f = (lambda u, n, y: ((x0 + x1) / 2 + s * -u, y, s * (PH[2] + n))); K("stein", f, -3.6, 3.6, -.5, 0, G - DECKE, G + 1.6); A.gelaender("stein", f, -3.6, 3.6, -.25, G + 1.6, G + 2.5, .6); Q.kranz(f, 0, G + .55, .02, .6)
    for u in (-3.6, 3.6): K("stein", f, u - .45, u + .45, -.6, .5, G - .2, G + 2.9); Q.kugel(f, u, 0, G + 3.7, .4); A.LAMPEN.append((f(u, 0, 0)[0], f(u, 0, 0)[2], 3.7))
    K("eisengruen", f, -2.6, 2.6, L + .2, L + .4, G + 3.6, G + 4.6); [T("eisengruen", f(u, L + .3, G - .1), f(u, L + .3, G + 4.7), .16, .16) for u in (-3.2, 3.2)]; T("eisengruen", f(-3.2, L + .3, G + 4.1), f(3.2, L + .3, G + 4.1), .12, .12); a, y, c = f(0, L + .43, G + 4.1); U.SCHILDER.append((a, y, c, s * PI / 2, 5.0, .85, "Parkhaus", 1))


def parkhaus():
    K = U.kiste; x0, x1, L = PH; kern = [(KERN[0], KERN[1], *sorted((s * KERN[2], s * KERN[3]))) for s in (-1, 1)]; innen = [(INNEN[0], INNEN[1], *sorted((s * 8, s * (8 + INNEN[2])))) for s in (-1, 1)]; treppe = loecher_oben()
    gassen = [x0 + 2 + STAND + MODUL * i for i in range(4)]; quer = L - GASSE
    for e, tief in enumerate(EBENEN):
        y = G - tief; oben = y + LICHT; platte("tg_boden", x0, x1, -L, L, y, [*innen, *treppe] if e == 0 else ()); platte("tg_wand", x0, x1, -L, L, oben, treppe if e == 0 else [*innen, *treppe])
        for s in (-1, 1):
            if e: V("tg_wand", (x0, y, s * L), (x1, y, s * L), (x1, oben, s * L), (x0, oben, s * L))
            else:
                for a, b in ((x0, RAMPE[0]), (RAMPE[1], x1)): V("tg_wand", (a, y, s * L), (b, y, s * L), (b, oben, s * L), (a, oben, s * L))
        for x in (x0, x1):
            for a, b in ((-L, L),) if x == x0 else ((-L, -GANG[1]), (-GANG[0], GANG[0]), (GANG[1], L)): V("tg_wand", (x, y, a), (x, y, b), (x, oben, b), (x, oben, a)); K("tg_gruen", welt, *((x, x + .03) if x == x0 else (x - .03, x)), a, b, y + 1.0, y + 1.5)
        n = int(2 * quer / PLATZB); start = -n * PLATZB / 2
        for i, g in enumerate(gassen):
            for seite, a in ((-1, g - STAND), (1, g + GASSE)):
                lang = [k for k in range(n)]
                for k in lang:
                    z0 = start + k * PLATZB; z1 = z0 + PLATZB; mitte = (a + STAND / 2, (z0 + z1) / 2)
                    if any(a < q[1] + .3 and a + STAND > q[0] - .3 and z0 < q[3] + 1.6 and z1 > q[2] - 1.6 for q in kern): continue
                    if any(a < q[1] and a + STAND > q[0] and z0 < q[3] + 6.5 and z1 > q[2] - 6.5 for q in innen): continue
                    if any(abs(mitte[0] - q) < STAND / 2 + 1.5 and abs(mitte[1] - w) < PLATZB / 2 + 1.5 for q, w in NOT) or a + STAND > x1 - 2.5 and GANG[0] - 2 < abs(mitte[1]) < GANG[1] + 2: continue
                    STELLEN.append((e, *mitte, seite)); [platte("tg_linie", a, a + STAND, z - .05, z + .05, y + .012) for z in (z0, z1)]
                    if Z.random() < .66: A.setze(Z.choice(("auto1", "auto2", "auto3", "auto4", "auto5")), mitte[0] - seite * .1, mitte[1] + Z.uniform(-.08, .08), 0 if (seite > 0) == (Z.random() < .75) else 180, 1.0, -tief)
            for z in range(-60, 61, 12): V("tg_linie", *((g + GASSE / 2 + d, y + .012, z + q) for d, q in ((-.09, -1), (.09, -1), (.09, 1), (-.09, 1))))
        for i in range(5):                            # Stützen zwischen den Stellplatzreihen und Lichtbänder über den Gassen
            for k in range(-5, 6):
                x, z = x0 + 2 + MODUL * i, k * 12.5
                if 0 < i < 4 and not any(q[0] - .5 < x < q[1] + .5 and q[2] - .5 < z < q[3] + .5 for q in kern): K("tg_wand", welt, x - .25, x + .25, z - .35, z + .35, y, oben); K("tg_gruen", welt, x - .26, x + .26, z - .36, z + .36, y + .9, y + 1.5)
        for g in gassen: [K("lichtwarm", welt, g + GASSE / 2 - .1, g + GASSE / 2 + .1, z - 2.2, z + 2.2, oben - .14, oben - .06) for z in range(-63, 64, 9)]
        for g in gassen[1:]:
            for z, f in ((-44, PI / 2), (-44, -PI / 2), (44, PI / 2), (44, -PI / 2), (0, PI / 2), (0, -PI / 2)): K("eisengruen", welt, g + 1.0, g + 5.0, z - .05, z + .05, oben - .62, oben - .16); U.SCHILDER.append((g + 3, oben - .39, z + (.07 if f > 0 else -.07), f, 3.8, .4, "Ausgang Bahnhof", 1))
        a, c = x0 + .05, 0; U.SCHILDER.append((a, y + 1.95, c, 0, 5, .75, f"Ebene {e + 1}", 1)); U.SCHILDER.append((x1 - .05, y + 1.95, c, PI, 5, .75, f"Ebene {e + 1}", 1))
    y1, y2 = (G - t for t in EBENEN)
    for q, s in zip(innen, (-1, 1)):                    # Rampen zwischen den Ebenen, eine hinunter und eine hinauf
        a, b = q[2:]; V("strasse", (q[0], y1, a), (q[1], y1, a), (q[1], y2, b), (q[0], y2, b))
        for x in q[:2]: V("tg_wand", (x, y1 + .01, a), (x, y2, b), (x, y1 + 1.0, b), (x, y1 + 1.0, a))
        V("tg_wand", (q[0], y1 - .4, b), (q[1], y1 - .4, b), (q[1], y1 + 1, b), (q[0], y1 + 1, b))
    for s, q in zip((-1, 1), kern):                     # Treppen und Aufzug, oben ein kleiner Pavillon aus Eisen und Glas
        zz = lambda v: s * v
        for oben, unten in ((G - .06, y1), (y1, y2)):
            n = 22 if oben > y1 else 19; l = 7.0 / n
            for i in range(n): h0 = oben - (oben - unten) * (i + 1) / n; K("stein", welt, 461.5, 464.3, *sorted((zz(30.5 + l * i), zz(30.5 + l * (i + 1)))), h0 - .2, h0)
            for x in (461.5, 464.3): T("eisengruen", (x, oben + .95, zz(30.5)), (x, unten + .95, zz(37.5)), .06, .06)
        for y in (y1, y2):
            V("tg_gruen", *((q[0], y + h, z) for h, z in ((0, q[2]), (0, q[3]), (LICHT, q[3]), (LICHT, q[2])))); V("tg_gruen", *((q[1], y + h, z) for h, z in ((0, q[2]), (0, q[3]), (LICHT, q[3]), (LICHT, q[2])))); V("tg_gruen", *((x, y + h, zz(30.0)) for h, x in ((0, q[0]), (0, q[1]), (LICHT, q[1]), (LICHT, q[0]))))
        for a, b, c, d in ((465.0, 466.8, 31.0, 31.0), (465.0, 466.8, 33.0, 33.0), (466.8, 466.8, 31.0, 33.0)): V("gewaechs", (a, y2, zz(c)), (b, y2, zz(d)), (b, G + 2.7, zz(d)), (a, G + 2.7, zz(c)))
        for a in (465, 466.8): [T("eisengruen", (a, y2, zz(c)), (a, G + 2.8, zz(c)), .1, .1) for c in (31, 33)]
        K("metall", welt, 465.1, 466.7, *sorted((zz(31.1), zz(32.9))), G - .04, G + 2.3)
        a, b, c, d = q[0] + .1, q[1] - .1, 29.8, 38.4; g = G - .06; B = (b - a) / 2; m = (a + b) / 2; S_ = 8; bo = [(m - B * math.cos(PI * i / S_), g + 3.0 + 1.5 * math.sin(PI * i / S_)) for i in range(S_ + 1)]
        for (u0, h0), (u1, h1) in zip(bo, bo[1:]):
            V("kupfer", (u0, h0, zz(c - .5)), (u1, h1, zz(c - .5)), (u1, h1, zz(d + .3)), (u0, h0, zz(d + .3)))
            for z in (c - .5, d + .3): T("gold", (u0, h0, zz(z)), (u1, h1, zz(z)), .12, .2)
            V("gewaechs", (u0, g + 3, zz(d)), (u1, g + 3, zz(d)), (u1, h1, zz(d)), (u0, h0, zz(d)))
        for x in (a, b):
            V("gewaechs", (x, g, zz(c)), (x, g, zz(d)), (x, g + 3, zz(d)), (x, g + 3, zz(c))); T("eisen", (x, g + 3, zz(c)), (x, g + 3, zz(d)), .12, .2); T("eisen", (x, g + 1.0, zz(c)), (x, g + 1.0, zz(d)), .08, .1); [T("eisen", (x, g, zz(c + (d - c) * i / 5)), (x, g + 3, zz(c + (d - c) * i / 5)), .1, .1) for i in range(6)]
        V("gewaechs", (a, g, zz(d)), (b, g, zz(d)), (b, g + 3, zz(d)), (a, g + 3, zz(d))); K("eisengruen", welt, m - 1.6, m + 1.6, *sorted((zz(c - .62), zz(c - .52))), g + 2.75, g + 3.35); U.SCHILDER.append((m, g + 3.05, zz(c - .65), -s * PI / 2, 3.0, .5, "Parkhaus", 1)); K("lichtwarm", welt, m - .15, m + .15, *sorted((zz(31), zz(37))), g + 4.1, g + 4.2); A.LAMPEN.append((m, zz(c), 3.0))
    zugaenge(y1, y2)
    for s in (-1, 1): einfahrt(s)
    for _ in range(26): q = Z.choice(STELLEN); leute(q[1] - q[3] * Z.uniform(3.6, 5.0), q[2], Z.choice((90, 270)), -EBENEN[q[0]])


def zugaenge(y1, y2):
    """Zwei Gänge mit Treppen hinauf in die Bahnhofshalle und die Nottreppen, die oben in Litfaßsäulen enden."""
    K = U.kiste
    for s in (-1, 1):
        a, b = sorted((s * GANG[0], s * GANG[1])); c0, c1, c2 = PH[1], 503.6, 510.4
        for oben, unten in ((G + .02, y1), (y1, y2)):
            n = 22
            for i in range(n): h = unten + (oben - unten) * (i + 1) / n; q = (c2 - c1) / n; K("stein", welt, c1 + q * i, c1 + q * (i + 1), a + .04, b - .04, h - .2, h)
            for z, d in ((a, .1), (b, -.1)): V("tg_wand", (c0, unten, z), (c2, unten, z), (c2, oben - .03, z), (c0, oben - .03, z)); T("gold", (c1, unten + 1, z + d), (c2, oben + 1, z + d), .06, .06)
            platte("tg_boden", c0, c1, a, b, unten); V("tg_wand", (c2, unten, a), (c2, unten, b), (c2, oben, b), (c2, oben, a)); platte("tg_wand", c0, c1, a, b, unten + LICHT); K("lichtwarm", welt, c0 + .5, c1 - .5, (a + b) / 2 - .1, (a + b) / 2 + .1, unten + LICHT - .12, unten + LICHT - .04)
            K("eisengruen", welt, c0 - .12, c0 - .04, a - .1, b + .1, unten + LICHT - .62, unten + LICHT - .14); U.SCHILDER.append((c0 - .15, unten + LICHT - .38, (a + b) / 2, PI, 2.9, .42, "Zum Bahnhof", 1))
        for z in (a, b): A.gelaender("stein", lambda u, n_, y, z=z: (u, y, z + n_), c1, c2, 0, G + .02, G + 1.05, .6)
        A.gelaender("stein", lambda u, n_, y: (c1 + n_, y, u), a, b, 0, G + .02, G + 1.05, .6); K("eisengruen", welt, c2 - .06, c2 + .06, a, b, G + 2.6, G + 3.2); [T("eisengruen", (c2, G, z), (c2, G + 3.3, z), .12, .12) for z in (a, b)]; U.SCHILDER.append((c2 + .1, G + 2.9, (a + b) / 2, 0, 2.6, .45, "Parkhaus", 1))
    for i, (x, z) in enumerate(NOT):
        o = lambda u, n, y, x=x, z=z: (x + u, y, z + n); D = Q.drehform; g = G - .06
        for y in (y1, y2):
            D("tg_gruen", o, 0, 0, [(1.3, y), (1.3, y + LICHT)], 12, 0, False)
            for f, dx, dz in ((0, 1, 0), (PI, -1, 0), (PI / 2, 0, 1), (-PI / 2, 0, -1)):
                if PH[0] < x + 2 * dx < PH[1]: U.SCHILDER.append((x + 1.34 * dx, y + 2.3, z + 1.34 * dz, f, 1.5, .32, "Notausgang", 1))
        D("stein", o, 0, 0, [(1.45, g), (1.45, g + .4), (1.25, g + .5)], 16, 0, False); D("zugcreme", o, 0, 0, [(1.25, g + .5), (1.25, g + 3.3)], 16, 0, False); D("eisengruen", o, 0, 0, [(1.3, g + 3.3), (1.5, g + 3.45), (1.5, g + 3.7), (1.2, g + 3.8)], 16, 0, False); D("kupfer", o, 0, 0, [(1.35, g + 3.75), (1.1, g + 4.3), (.45, g + 4.75), (.12, g + 5.1)], 16, 0, False); D("gold", o, 0, 0, [(.05, g + 5.1), (.18, g + 5.25), (.0, g + 5.7)], 8, 0, False)
        for k in range(6): w = PI / 3 * k + .3; f = ("rot", "gelb", "blau", "zuggruen", "rosa", "orange")[(k + i) % 6]; q = lambda a, y: o(1.27 * math.sin(a), 1.27 * math.cos(a), y); [V(f, q(w + d, g + 1.0), q(w + d + .19, g + 1.0), q(w + d + .19, g + 2.8 - .3 * (k % 2)), q(w + d, g + 2.8 - .3 * (k % 2))) for d in (-.38, -.19, 0, .19)]


def auto(farbe):
    def f(o):
        K = U.kiste; pr = [(-2.15, .35), (-2.2, .75), (-1.95, .95), (-1.35, 1.0), (-.75, 1.45), (.75, 1.47), (1.45, 1.05), (2.1, .92), (2.2, .6), (2.15, .3)]
        for (n0, y0), (n1, y1) in zip(pr, pr[1:]):
            dach = min(y0, y1) >= .99 and abs(y1 - y0) > .2; w0, w1 = (.88 if y0 < 1.2 else .68), (.88 if y1 < 1.2 else .68); V("scheibe" if dach else farbe, o(-w0, n0, y0), o(w0, n0, y0), o(w1, n1, y1), o(-w1, n1, y1))
        for s in (-1, 1):
            V(farbe, o(s * .88, -2.17, .3), o(s * .88, 2.17, .3), o(s * .88, 2.1, .92), o(s * .88, -2.0, .92)); V("scheibe", o(s * .88, -1.35, 1.0), o(s * .88, 1.45, 1.0), o(s * .68, .75, 1.45), o(s * .68, -.75, 1.45)); V(farbe, o(s * .88, -2.0, .9), o(s * .88, 2.1, .9), o(s * .88, 1.45, 1.03), o(s * .88, -1.35, 1.03))
            for n in (-1.35, 1.35): p = [(n + .33 * math.cos(PI / 4 * i), .33 + .33 * math.sin(PI / 4 * i)) for i in range(8)]; [V("schwarz", *(o(s * .9, *p[i]) for i in q)) for q in ((0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7))]
            K("weiss", o, s * .62 - .16, s * .62 + .16, 2.12, 2.22, .6, .74); K("rot", o, s * .66 - .14, s * .66 + .14, -2.24, -2.14, .68, .82)
    return f, lambda o: (U.kiste(farbe, o, -.88, .88, -2.15, 2.15, .3, .95), U.kiste("scheibe", o, -.72, .72, -1.1, 1.1, .95, 1.45))


# ---------------------------------------------------------------- Haltestelle für Straßenbahn und Bus
def haltestelle():
    X = STRASSE; K = U.kiste; E = 900; w = SPUR; r = A.ZAUN + 16; g = G - .05; s0 = STEIGL / 2
    platte("strasse", X - w, X + w, -E, E, g + .01); n = 24; zs = [-60 + 120 * i / n for i in range(n + 1)]
    for a, b in zip(zs, zs[1:]): V("platte", (-math.sqrt(r * r - a * a), g, a), (X + w + STEIGB, g, a), (X + w + STEIGB, g, b), (-math.sqrt(r * r - b * b), g, b))
    platte("platte", X - w - STEIGB - 6, X - w - STEIGB, -60, 60, g); [platte("platte", *sorted((X + s * w, X + s * (w + STEIGB))), *sorted((t * s0, t * 60)), g) for s in (-1, 1) for t in (-1, 1)]
    for s in (-1, 1):
        for q in (-.72, .72): platte("schiene", X + s * w / 2 + q - .06, X + s * w / 2 + q + .06, -E, E, g + .03)
    for z in (-52, 52): [platte("zebra", X - w + .35 + i, X - w + .85 + i, z - 2.5, z + 2.5, g + .035) for i in range(7)]
    for z in range(-12, 13, 2): platte("zebra", -A.ZAUN - 15.2, -A.ZAUN - 7.4, z - .5, z + .5, G - .04) if z % 2 == 0 else None
    for i in range(-14, 15):                             # Masten in der Mitte neben der Fahrbahn und Fahrdraht
        z = 31 * i + 15.5
        if abs(z) > s0 + 6: x = X - w - .9; T("eisengruen", (x, G - .1, z), (x, G + 6.6, z), .2, .2); T("eisengruen", (x, G + 6.2, z), (X + w / 2 + .3, G + 6.2, z), .1, .12); T("gold", (x, G + 6.6, z), (x, G + 6.9, z), .3, .3)
    for s in (-1, 1): T("metall", (X + s * w / 2, G + 5.8, -E), (X + s * w / 2, G + 5.8, E), .03, .03)
    for s in (-1, 1):
        a, b = sorted((X + s * w, X + s * (w + STEIGB))); y = g + KANTE; K("stein", welt, a, b, -s0, s0, g - .1, y); platte("bahnsteig", a, b, -s0, s0, y + .006); e = X + s * w; platte("leitstreifen", *sorted((e + s * .02, e + s * .16)), -s0, s0, y + .014); platte("leitstreifen", *sorted((e + s * .75, e + s * 1.05)), -s0, s0, y + .012)
        for t in (-1, 1): V("stein", (a, y, t * s0), (b, y, t * s0), (b, g, t * (s0 + 3.7)), (a, g, t * (s0 + 3.7)))
        x = X + s * (w + 3.1); dach = lambda u, h: (X + s * (w + 3.1 + u), y + h)       # Dach auf einer Reihe Stützen, geschwungen
        kur = [(-2.7, 3.35), (-1.9, 3.15), (-.9, 3.1), (0, 3.2), (.8, 3.45), (1.4, 3.9)]
        for t in (-1, 1):
            z0, z1 = sorted((t * 5, t * 41)); m = 9
            for (u0, h0), (u1, h1) in zip(kur, kur[1:]): (p0, q0), (p1, q1) = dach(u0, h0), dach(u1, h1); V("hallenglas", (p0, q0, z0), (p0, q0, z1), (p1, q1, z1), (p1, q1, z0)); [T("eisengruen", (p0, q0, z0 + (z1 - z0) * i / 18), (p1, q1, z0 + (z1 - z0) * i / 18), .06 if i % 2 else .1, .09 if i % 2 else .16) for i in range(19)]
            for u, h, f, d in ((-2.7, 3.35, "gold", .22), (0, 3.2, "eisengruen", .22), (1.4, 3.9, "kupfer", .3)): p0, q0 = dach(u, h); T(f, (p0, q0, z0), (p0, q0, z1), .12, d)
            for i in range(m + 1):
                z = z0 + (z1 - z0) * i / m; o = lambda u, k, h, z=z: (x + u, y + h, z + k); Q.drehform("eisengruen", o, 0, 0, [(.2, 0), (.18, .4), (.09, .6), (.07, 2.4), (.16, 2.55), (.07, 2.7), (.07, 3.2)], 8, 0, False); Q.drehform("gold", o, 0, 0, [(.1, 2.3), (.15, 2.36), (.1, 2.42)], 8, 0, False)
                for u, h in ((-1.5, 3.12), (1.0, 3.55)): u = u * 1; T("eisengruen", (x, y + 2.5, z), (x + s * u * .6, y + 2.85, z), .07, .07); T("eisengruen", (x + s * u * .6, y + 2.85, z), (x + s * u, y + h, z), .06, .06)
            for i in range(m):
                z = z0 + (z1 - z0) * (i + .5) / m; Q.drehform("lichtwarm", (lambda u, k, h, z=z: (x - s * .9 + u, y + h, z + k)), 0, 0, [(.05, 2.62), (.2, 2.76), (.2, 2.92), (.05, 3.06)], 8, 0, False); A.LAMPEN.append((x, z, 3.0)) if i % 2 == 0 else None
                if i % 2 == 0: A.setze("bank", x + s * .75, z, 180 if s > 0 else 0, 1.0, KANTE - .05)
                elif i % 4 == 1: V("gewaechs", *((x + s * 1.35, y + h, z + k) for h, k in ((.3, -1.8), (.3, 1.8), (2.4, 1.8), (2.4, -1.8)))); K("eisengruen", welt, x + s * 1.35 - .04, x + s * 1.35 + .04, z - 1.8, z + 1.8, y + 2.4, y + 2.5)
        for t in (-1, 1):                                # Schild und Anzeige
            z = t * 43.2; T("eisengruen", (x, y, z), (x, y + 3.6, z), .12, .12); Q.kugel(lambda u, k, h, z=z: (x + u, h, z + k), 0, 0, y + 3.95, .28); K("eisengruen", welt, x - 1.75, x + 1.75, z - .05, z + .05, y + 2.6, y + 3.4)
            for f in (-1, 1): U.SCHILDER.append((x, y + 3.0, z + f * .07, f * PI / 2, 3.4, .7, "Stadionpark", 1))
        K("eisengruen", welt, x - 1.4, x + 1.4, -.12, .12, y + 2.5, y + 3.3); T("eisengruen", (x, y, 0), (x, y + 3.5, 0), .12, .12); uhr(lambda u, k, h: (x - s * k, h, s * u), 0, .1, y + 4.0, .5)
        for f in (-1, 1): U.SCHILDER.append((x, y + 2.9, f * .14, f * PI / 2, 2.6, .6, "Straßenbahn und Bus", 1))
        for _ in range(60): z = Z.uniform(-43, 43); leute(X + s * (w + Z.uniform(1.2, 4.2)), z, (180 if s > 0 else 0) + Z.uniform(-50, 50), KANTE - .04) if s < 0 or abs(z - 30) > 5 else None
        for t in range(-4, 5): licht("laterne", X + s * (w + STEIGB + 5.4 if s < 0 else w + STEIGB + 1.6), 13 * t + (3 if s > 0 else 0), 3.35) if abs(t) > 1 or s < 0 else None
        for i in range(-16, 17):
            if abs(i) > 4: A.setze("linde", X + s * 9, 13 * i, None, Z.uniform(.85, 1.05)) if math.hypot(X + s * 9, 13 * i) > r + 3 else None
    for s in (-1, 1):                                    # Lindenreihe, Beete und Bänke vor der Haltestelle
        A.beet(welt, -437, -433, *sorted((s * 16, s * 27)), ("rose", "lavendel", "margerite"), dichte=1.3); A.beet(welt, -437, -433, *sorted((s * 36, s * 47)), ("tulpe", "margerite", "rose"), dichte=1.3)
        for z in (14, 31.5, 51): A.setze("linde", -435, s * z, None, .85); A.setze("bank", -431.6, s * (z + 7.5), 0) if z < 50 else None
    for _ in range(60): x, z = Z.uniform(-442, -410), Z.gauss(0, 16); leute(x, z, Z.choice((0, 180)) + Z.uniform(-40, 40)) if x > X + w + STEIGB + 1 and abs(z) < 50 and not (-438 < x < -430.5 and abs(z) > 12) else None
    strassenbahn(X + w / 2, -41, 1); strassenbahn(X - w / 2, 3, -1); bus(X + w / 2, 3, 1); bus(X - w / 2, -24, -1); A.BAUTEN.append(("Haltestelle", "Haltestelle", X, 0, 0, STEIGL, 2 * (w + STEIGB)))


def wagen(x, a, c, b, y, h, farbe, k0=0.0, k1=0.0, fenster=(1.0, 2.35), tueren=()):
    """Kasten entlang z mit Fensterband; k0, k1 = Neigung der Stirn."""
    f = lambda z, k, r, q: z + r * k * max(0, q - .9) / (h - .9); pr = [(b, .25), (b, h - .35), (b * .8, h)]
    for (w0, h0), (w1, h1) in zip(pr, pr[1:]):
        for s in (-1, 1): V("zugcreme" if h0 < 1 else farbe, (x + s * w0, y + h0, f(a, k0, 1, h0)), (x + s * w0, y + h0, f(c, k1, -1, h0)), (x + s * w1, y + h1, f(c, k1, -1, h1)), (x + s * w1, y + h1, f(a, k0, 1, h1)))
    V(farbe, *((x + s * b * .8, y + h, z) for s, z in ((-1, a + k0), (1, a + k0), (1, c - k1), (-1, c - k1))))
    for e, k, r in ((a, k0, 1), (c, k1, -1)):
        for q0, q1, t in ((.25, 1.0, farbe), (1.0, h - .5, "scheibe" if k else farbe), (h - .5, h, farbe)): V(t, (x - b, y + q0, f(e, k, r, q0)), (x + b, y + q0, f(e, k, r, q0)), (x + b * (1 if q1 < h else .8), y + q1, f(e, k, r, q1)), (x - b * (1 if q1 < h else .8), y + q1, f(e, k, r, q1)))
        if k: [U.kiste("lichtwarm", welt, x + s * b * .7 - .14, x + s * b * .7 + .14, *sorted((e - .05 * r, e + .1 * r)), y + .6, y + .82) for s in (-1, 1)]
    for s in (-1, 1):
        r = lambda t, z0, z1, q0, q1, d=.012: V(t, *((x + s * (b + d), y + q, z) for q, z in ((q0, z0), (q0, z1), (q1, z1), (q1, z0)))); r("scheibe", a + k0 + .3, c - k1 - .3, *fenster); r(farbe, a + .1, c - .1, .28, .8); r("gold", a + .1, c - .1, .82, .88)
        for t in tueren: r(farbe, t - .7, t + .7, .3, fenster[1] + .1, .02); [r("scheibe", t + q - .28, t + q + .28, .6, fenster[1], .03) for q in (-.33, .33)]


def strassenbahn(x, z, r):
    """Niederflurbahn aus vier Teilen, 36,85 m lang."""
    y = G - .04; L = BAHN[0]; n = 4; l = L / n; b = BAHN[1] / 2
    for i in range(n): a, c = z + l * i + .15, z + l * (i + 1) - .15; wagen(x, a, c, b, y, 3.35, "zuggruen", 1.3 if i == 0 else 0, 1.3 if i == n - 1 else 0, tueren=((a + c) / 2 - 1.6, (a + c) / 2 + 1.9)); U.kiste("schwarz", welt, x - .85, x + .85, a + 1.2, c - 1.2, y, y + .3); (U.kiste("schwarz", welt, x - b * .85, x + b * .85, c, c + .3, y + .3, y + 3.1) if i < n - 1 else None)
    m = z + l * 1.5; [T("metall", (x - .5, y + 3.35, m + q), (x - .5, y + 4.6, m), .06, .06) or T("metall", (x + .5, y + 3.35, m + q), (x + .5, y + 4.6, m), .06, .06) for q in (-.8,)]; T("metall", (x, y + 4.6, m), (x, y + 5.7, m - .7), .07, .07); T("metall", (x - .8, y + 5.72, m - .7), (x + .8, y + 5.72, m - .7), .08, .06)


def bus(x, z, r):
    y = G - .04; b = BUS[1] / 2; vorn = [(z, z + 7.1), (z + 7.7, z + 18)]
    for i, (a, c) in enumerate(vorn): wagen(x, a, c, b, y, 3.05, "rot", .35 if i == 0 else 0, .35 if i else 0, tueren=((a + c) / 2,) if i == 0 else (a + 2.2, c - 1.6))
    U.kiste("schwarz", welt, x - b * .9, x + b * .9, z + 7.0, z + 7.8, y + .35, y + 2.9)
    for q in (z + 2.2, z + 10.0, z + 15.4):
        for s in (-1, 1): p = [(q + .48 * math.cos(PI / 5 * i), y + .48 + .48 * math.sin(PI / 5 * i)) for i in range(10)]; X_ = x + s * (b + .03); [V("schwarz", (X_, y + .48, q), (X_, p[i][1], p[i][0]), (X_, p[(i + 1) % 10][1], p[(i + 1) % 10][0]), (X_, y + .48, q)) for i in range(10)]


# ---------------------------------------------------------------- Zusammenbau, Zahlen, Prüfung
def muster():
    for i, f in enumerate(("weiss", "schwarz", "metall", "blau", "rot")): A.muster(f"auto{i + 1}", *auto(f))


def bauen(P_):
    global A, S, U, Q, G, V, T, Z
    import random
    A, S, U, G = P_, P_.S, P_.U, P_.G; Q = U.schmuck; V, T, Z = S.viereck, S.stab, random.Random(53); welle = A.ZUF; A.ZUF = random.Random(54)
    empfang(); bahn(); halle(); [zug(QUER[1] + 2.4, z) for z in (STEIGE[0] + GLEIS, STEIGE[1] + GLEIS, STEIGE[2] + GLEIS)]; vorplatz(); parkhaus(); haltestelle(); A.ZUF = welle


def loecher():
    """Öffnungen im Gelände: Gleise, Rampen des Parkhauses, Treppen auf dem Vorplatz."""
    r = [[x, z] for x, z in ((QUER[1] - .1, -31.4), *((x, -bett(x) - 1.85) for x in (775, 800, 830, 860, 890, 926)), *((x, bett(x) + 1.85) for x in (926, 890, 860, 830, 800, 775)), (QUER[1] - .1, 31.4))]
    ramp = [[[RAMPE[0], a], [RAMPE[1], a], [RAMPE[1], b], [RAMPE[0], b]] for a, b in (sorted((s * PH[2], s * (PH[2] + RAMPE[2]))) for s in (-1, 1))]
    return [r, *ramp, *([[a, c], [b, c], [b, d], [a, d]] for a, b, c, d in loecher_oben() + loecher_halle())]


def blicke():
    e = lambda x, z, h: [round(x, 2), round(G + h, 2), round(z, 2)]
    return dict(vorplatz=[e(424, 0, 2.4), e(500, -1, 10.5)], empfang=[e(502.5, 7, 1.75), e(530, -5, 6.5)], halle=[e(541, 9, 2.0), e(640, -3, 8.0)], steig=[e(690, 18.4 - 2.4, 1.75), e(560, 15, 4.2)], strecke=[e(840, 62, 26), e(720, 0, 5)], haltestelle=[e(-441.5, 49, 2.0), e(-449, 0, 2.6)], haltevorne=[e(-428, -30, 1.75), e(-450, 8, 3.0)], parkhaus=[e(456, -58, -EBENEN[0] + 1.75), e(456, 30, -EBENEN[0] + 1.3)], rampe=[e(441, 113, 3.6), e(439.8, 80, -1.4)], aufgang=[e(455, 19, 1.7), e(465, 36, 2.0)])


def zahlen():
    p = S.zahlen()["summe"]; zuege = 6 * 60 / 12; bahnen, busse = 24, 12; je = lambda a: p * a
    return dict(stellplaetze=len(STELLEN), ebenen=len(EBENEN), gleise=6, steige=3, steiglaenge=STEIG[1] - STEIG[0], halle=[HALLE[1] - HALLE[0], 2 * HALLE[2], HALLE[3] + HALLE[4]], breit=2 * HAUS[2], turm=35, zuege=zuege, zugplaetze=ZUG[2], bahnstunde=zuege * ZUG[2], bahnzeit=je(ANTEIL["bahn"]) / (zuege * ZUG[2]), stopstunde=2 * (bahnen * BAHN[2] + busse * BUS[2]), stopzeit=je(ANTEIL["stop"]) / (2 * (bahnen * BAHN[2] + busse * BUS[2])), haltelaenge=STEIGL, bahnleute=je(ANTEIL["bahn"]), stopleute=je(ANTEIL["stop"]))


def pruefen(ok):
    z = zahlen(); r = []; f = lambda v: f"{v:,.0f}".replace(",", ".")
    r.append(ok(GLEIS - STEIGBREITE / 2 >= 1.6 and 3.2 + 3.0 < 6.96, f"Bahnsteige {STEIGBREITE} m breit, Kante {GLEIS - STEIGBREITE / 2:.2f} m neben der Gleisachse, {HOCH * 100:.0f} cm über der Schiene"))
    zs = sorted(a for a, _ in gleise()); n = [b - a for a, b in zip(zs, zs[1:])]; r.append(ok(min(n) >= 4.499 and max(zs) + 3.0 <= HALLE[2], f"Gleise mindestens {min(n):.1f} m auseinander, {HALLE[2] - max(zs):.1f} m bis zur Hallenwand"))
    r.append(ok(ZUG[0] * ZUG[1] <= STEIG[1] - STEIG[0] - 2.4, f"Züge {ZUG[0] * ZUG[1]:.0f} m lang an {STEIG[1] - STEIG[0]:.0f} m Bahnsteig")); r.append(ok(z["bahnzeit"] <= STUNDEN, f"Bahnhof: {z['zuege']:.0f} Züge in der Stunde, {f(z['bahnstunde'])} Fahrgäste; {f(z['bahnleute'])} Besucher in {z['bahnzeit']:.1f} Stunden"))
    r.append(ok(z["stopzeit"] <= STUNDEN, f"Haltestelle: {f(z['stopstunde'])} Fahrgäste in der Stunde; {f(z['stopleute'])} Besucher in {z['stopzeit']:.1f} Stunden")); r.append(ok(STEIGL / 2 >= BAHN[0] + 4 and STEIGB >= 2.5, f"Haltestelle: Steige {STEIGL:.0f} m lang und {STEIGB} m breit, Bord {KANTE * 100:.0f} cm"))
    st = (EBENEN[0] - .05) / RAMPE[2], (EBENEN[1] - EBENEN[0]) / INNEN[2]; r.append(ok(max(st) <= .15, f"Rampen des Parkhauses {st[0]:.1%} und {st[1]:.1%} steil (erlaubt 15 %)")); r.append(ok(LICHT - .62 >= 2.0 and PLATZB >= 2.5 and STAND >= 5 and GASSE >= 6, f"Parkhaus: {len(STELLEN)} Stellplätze zu {PLATZB} × {STAND} m, Gassen {GASSE} m, unter den Schildern {LICHT - .62:.2f} m frei"))
    aus = [(464, s * KERN[3]) for s in (-1, 1)] + [(PH[1], s * sum(GANG) / 2) for s in (-1, 1)] + NOT; weit = max(min(abs(q[1] - q[3] * 3 - a) + abs(q[2] - b) for a, b in aus) for q in STELLEN)
    r.append(ok(weit <= 30, f"Parkhaus: {len(aus)} Ausgänge je Ebene, höchstens {weit:.0f} m Weg bis zum nächsten (erlaubt 30 m)")); return all(r)


def svg(T_):
    """Teil des Parkplans: Bahnhof, Parkhaus (gestrichelt) und Haltestelle."""
    R = lambda x0, x1, z0, z1, f, x="": f'<rect x="{x0:.1f}" y="{z0:.1f}" width="{x1 - x0:.1f}" height="{z1 - z0:.1f}" fill="{f}" {x}/>'; o = [R(-440 - 12 - SPUR, -452 + SPUR, -440, 440, "#8b8d8e"), R(-452 - SPUR - STEIGB, -452 - SPUR, -45, 45, "#efe6cf", 'stroke="#555" stroke-width=".8"'), R(-452 + SPUR, -452 + SPUR + STEIGB, -45, 45, "#efe6cf", 'stroke="#555" stroke-width=".8"')]
    o += [f'<path d="M{-452 + s} -440V440" stroke="#444" stroke-width=".7"/>' for s in (-2.4, -1.1, 1.1, 2.4)]
    for s in (-1, 1): o.append(f'<path d="M396 {s * 136}H420Q440 {s * 134} 440 {s * 118}V{s * 100}M440 {s * 120}Q442 {s * 136} 462 {s * 136}H840" fill="none" stroke="#8b8d8e" stroke-width="6"/>' + R(437, 443, min(s * 72, s * 100), max(s * 72, s * 100), "#5c5f61"))
    o.append(R(421, 501, -70, 70, "#efe6cf")); o.append(R(545, 840, -29.6, 29.6, "#c9c2b8")); o += [R(545, 765, m - 5.3, m + 5.3, "#efe6cf") for m in STEIGE]
    for a, b in gleise(): o.append('<polyline points="' + " ".join(f"{x},{gleis_z(a, b, x):.1f}" for x in (547, 775, *range(790, 841, 10))) + '" fill="none" stroke="#444" stroke-width="1.2"/>')
    o.append(R(523, 743, -30, 30, "#9cc7c9", 'fill-opacity=".45" stroke="#2c7f8c" stroke-width="1.2"')); o.append(R(501, 523, -52, 52, "#a8432f", 'stroke="#fff" stroke-width=".8"')); o.append(R(430, 498, -72, 72, "none", 'stroke="#222" stroke-width="1.2" stroke-dasharray="5 3"')); o.append('<circle cx="464" cy="0" r="7.5" fill="#336b75"/>'); o += [R(KERN[0], KERN[1], min(s * 29.6, s * 38.6), max(s * 29.6, s * 38.6), "#7d5aa6") for s in (-1, 1)]
    return o, [(512, 64, "Bahnhof", 11), (640, 3, "Bahnsteighalle", 11), (464, -52, "Parkhaus", 9), (464, -43, "(unterirdisch)", 7), (464, 22, "Vorplatz", 8), (452, 112, "Einfahrt", 7), (452, -108, "Einfahrt", 7), (-448, 62, "Straßenbahn", 8), (-448, 71, "und Bus", 8)]
