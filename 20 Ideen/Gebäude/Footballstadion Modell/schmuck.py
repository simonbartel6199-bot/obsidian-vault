"""Bauschmuck der unteren Fassadenhälfte: unten dorische Ordnung, darüber ionische, am Hauptportal korinthische. Wird von umlaeufe.py aufgerufen."""
import math

PI = math.pi
# ---------------------------------------------------------------- MASSE
SAEULE = (.78, 12, 1.6)             # untere Säulen: Radius, Kanten der Rundung, Höhe des Sockels
OBERE = (.50, .28)                  # oberes Geschoss: Radius der Säulen in der Achse und zwischen den Fenstern
KOLOSSAL = 1.0                      # Säulen am Hauptportal: Radius
TRIGLYPHEN = 8                      # je Feld im Fries
BALUSTER = 14                       # je Feld in der Balustrade
WANDLICHT = 5.4                     # Wandkandelaber an den unteren Säulen: Höhe der Mitte über dem Gelände
KANDELABER = 5.6                    # Höhe der freistehenden Kandelaber, vorgesehen für die Umgebung
STREIFEN = .24                      # Breite der warmweißen Lichtstreifen in den Bögen
KRANZ = .74                         # Medaillons in den Bogenzwickeln: Radius
S, D = "stein", "steindunkel"


def drehform(farbe, o, u, n, profil, seg=12, rille=0, halb=True):
    """Runder Körper aus einem Profil (Radius, Höhe); halb = nur die Vorderseite, rille = Tiefe der Kanneluren."""
    a0, a1 = (-PI / 2, PI / 2) if halb else (-PI, PI); w = [a0 + (a1 - a0) * i / seg for i in range(seg + 1)]
    pt = lambda i, r, y: o(u + (q := r * (1 - rille * (i % 2))) * math.sin(w[i]), n + q * math.cos(w[i]), y)
    for (r, y), (s, z) in zip(profil, profil[1:]):
        for i in range(seg): viereck(farbe, pt(i, r, y), pt(i + 1, r, y), pt(i + 1, s, z), pt(i, s, z))


def saeule(o, u, n, r, y0, y1, art, seg=12, halb=True):
    """Säule mit Basis, leicht geschwelltem Schaft mit Kanneluren und Kapitell."""
    k = {"dorisch": .9, "ionisch": 1.05, "korinthisch": 2.3}[art] * r; a = y0 + .75 * r; b = y1 - k; p = 1.32 * r
    quader(S, o, u - p, u + p, n - (0 if halb else p), n + p, y0, y0 + .25 * r)
    drehform(S, o, u, n, [(1.25 * r, y0 + .25 * r), (1.25 * r, y0 + .45 * r), (1.08 * r, y0 + .55 * r), (1.12 * r, a)], 8 if seg < 12 else 10, 0, halb)
    drehform(S, o, u, n, [(r, a), (.985 * r, a + (b - a) * .4), (.84 * r, b)], seg, .13, halb)
    if art == "dorisch":
        drehform(S, o, u, n, [(.95 * r, b), (.95 * r, b + .12 * r), (.86 * r, b + .15 * r), (1.22 * r, y1 - .35 * r)], 8, 0, halb); quader(S, o, u - 1.28 * r, u + 1.28 * r, n - (0 if halb else 1.28 * r), n + 1.28 * r, y1 - .35 * r, y1)
    elif art == "ionisch":
        drehform(S, o, u, n, [(.86 * r, b), (1.1 * r, b + .35 * r)], 8, 0, halb); quader(S, o, u - 1.25 * r, u + 1.25 * r, n - (0 if halb else r), n + 1.12 * r, y1 - .3 * r, y1)
        for s in (-1, 1): walze(S, o, u + s * 1.12 * r, y1 - .62 * r, .44 * r, n, n + 1.2 * r); walze(D, o, u + s * 1.12 * r, y1 - .62 * r, .2 * r, n + 1.2 * r, n + 1.27 * r)
    else:
        drehform(D, o, u, n, [(.84 * r, b), (.86 * r, b + 1.3 * r), (1.15 * r, y1 - .3 * r)], 8, 0, halb); quader(S, o, u - 1.35 * r, u + 1.35 * r, n, n + 1.3 * r, y1 - .3 * r, y1)
        for reihe, (h0, h1, aus) in enumerate(((0, .95, 1.22), (.55, 1.65, 1.36))):      # zwei Kränze aus Akanthusblättern
            for i in range(5 - reihe):
                w = -PI / 2 + PI * (i + .5) / (5 - reihe); P = lambda q, v, h: o(u + q * r * math.sin(w) + v * r * math.cos(w), n + q * r * math.cos(w) - v * r * math.sin(w), b + h * r)
                viereck(S, P(.9, -.24, h0), P(.9, .24, h0), P(1.06, .28, h1 * .8), P(1.06, -.28, h1 * .8)); viereck(S, P(1.06, -.28, h1 * .8), P(1.06, .28, h1 * .8), P(aus, .1, h1), P(aus, -.1, h1)); viereck(S, P(aus, -.1, h1), P(aus, .1, h1), P(aus + .06, .08, h1 - .22), P(aus + .06, -.08, h1 - .22))
        for s in (-1, 1): walze(S, o, u + s * 1.08 * r, y1 - .55 * r, .27 * r, n + .7 * r, n + 1.28 * r)


def walze(farbe, o, u, y, r, n0, n1, seg=8):
    """Liegende Walze nach vorn, mit geschlossener Stirn: Voluten und Scheiben."""
    p = [(u + r * math.cos(2 * PI * i / seg), y + r * math.sin(2 * PI * i / seg)) for i in range(seg)]
    for i in range(seg): a, b = p[i], p[(i + 1) % seg]; viereck(farbe, o(a[0], n0, a[1]), o(b[0], n0, b[1]), o(b[0], n1, b[1]), o(a[0], n1, a[1]))
    for i in range(0, seg - 2, 2): viereck(farbe, *(o(p[j % seg][0], n1, p[j % seg][1]) for j in (0, i + 1, i + 2, i + 3)))


def bogen(farbe, o, y, r0, r1, n0, n1, seg=14):
    """Profilleiste über einem Rundbogen: Vorderseite, Außen- und Innenkante."""
    p = lambda i, r, n: o(r * math.cos(PI * i / seg), n, y + r * math.sin(PI * i / seg))
    for i in range(seg): viereck(farbe, p(i, r0, n1), p(i + 1, r0, n1), p(i + 1, r1, n1), p(i, r1, n1)); viereck(farbe, p(i, r1, n0), p(i + 1, r1, n0), p(i + 1, r1, n1), p(i, r1, n1)); viereck(farbe, p(i, r0, n0), p(i + 1, r0, n0), p(i + 1, r0, n1), p(i, r0, n1))


def ball(farbe, o, u, y, n, r, seg=6):
    """Football als Relief, spitz an beiden Enden, mit Naht."""
    q = lambda i, w: o(u + 1.0 * r * (-1, -.55, 0, .55, 1)[i], n + (h := r * (0, .44, .58, .44, 0)[i]) * math.sin(w), y + h * math.cos(w))
    for i in range(4):
        for j in range(seg // 2): a, b = PI * 2 * j / seg, PI * 2 * (j + 1) / seg; viereck(farbe, q(i, a), q(i, b), q(i + 1, b), q(i + 1, a))


def kranz(o, u, y, n, r, farbe=S, mitte=S):
    """Lorbeerkranz aus einzelnen Blättern um einen Football."""
    walze(D, o, u, y, 1.0 * r, n - .02, n + .06, 12); z = 12
    for i in range(z):
        s = 1 if i < z / 2 else -1; w = -PI / 2 + s * (i % (z // 2) + .1) * PI / (z / 2); v = w + s * .62; P = lambda q, a, t: o(u + q * r * math.cos(a), n + t, y + q * r * math.sin(a))
        viereck(farbe, P(.84, w, .1), P(1.06, (w + v) / 2, .1), P(.92, v, .24), P(.70, (w + v) / 2, .12))
    ball(mitte, o, u, y, n + .04, .56 * r)


def rosette(farbe, o, u, y, n, r, tief=.09):
    for i in range(4): a, b, c = (PI / 4 * j for j in (2 * i, 2 * i + 1, 2 * i + 2)); viereck(farbe, o(u, n + tief, y), o(u + r * math.cos(a), n, y + r * math.sin(a)), o(u + r * math.cos(b), n + .03, y + r * math.sin(b)), o(u + r * math.cos(c), n, y + r * math.sin(c)))


def giebel(o, u, b, y, h, n0, n1, rund=False):
    """Kleiner Giebel über einem Fenster oder einer Tür: Dreieck oder Segmentbogen, mit dunklem Feld und vorstehendem Rand."""
    quader(S, o, u - b, u + b, n0, n1, y, y + .16); m = 8 if rund else 2; p = [(u - b + 2 * b * i / m, y + .16 + h * (math.sin(PI * i / m) if rund else 1 - abs(2 * i / m - 1))) for i in range(m + 1)]
    for (x, a), (z, c) in zip(p, p[1:]):
        viereck(D, o(x, n1 - .18, y + .1), o(z, n1 - .18, y + .1), o(z, n1 - .18, c), o(x, n1 - .18, a))
        for q0, q1 in ((0, .15),): viereck(S, o(x, n1, a + q0), o(z, n1, c + q0), o(z, n1, c + q1), o(x, n1, a + q1)); viereck(S, o(x, n1, a + q1), o(z, n1, c + q1), o(z, n0, c + q1), o(x, n0, a + q1)); viereck(S, o(x, n1, a), o(z, n1, c), o(z, n1 - .2, c), o(x, n1 - .2, a))


def laterne(o, u, n, y, oben):
    """Für die Umgebung, noch nicht aufgestellt: hängende Laterne."""
    kiste("metall", o, u - .03, u + .03, n - .03, n + .03, y + 1.5, oben); drehform("licht", o, u, n, [(.24, y), (.38, y + 1.1)], 6, 0, False); drehform("metall", o, u, n, [(.46, y + 1.1), (.30, y + 1.35), (.04, y + 1.6)], 6, 0, False); drehform("metall", o, u, n, [(.02, y - .25), (.27, y)], 6, 0, False)


def lichtstreifen(o, y, r, n, seg):
    """Leuchtstreifen in der Mitte der Bogenlaibung, vom Kämpfer bis zum Kämpfer."""
    p = lambda i, q, s: o(q * math.cos(PI * i / seg), n + s * STREIFEN / 2, y + q * math.sin(PI * i / seg))
    for i in range(seg):
        viereck("lichtwarm", p(i, r - .07, -1), p(i + 1, r - .07, -1), p(i + 1, r - .07, 1), p(i, r - .07, 1))
        for s in (-1, 1): viereck("lichtwarm", p(i, r, s), p(i + 1, r, s), p(i + 1, r - .07, s), p(i, r - .07, s))


def kandelaber(o, n, y):
    """Für die Umgebung, noch nicht aufgestellt: freistehender Kandelaber aus Bronze auf einem Steinsockel: vier geschwungene Arme und eine Mitte, fünf Kugeln."""
    h = KANDELABER; b = "bronze"; quader(S, o, -.55, .55, n - .55, n + .55, y, y + .22); quader(S, o, -.42, .42, n - .42, n + .42, y + .22, y + .85); quader(S, o, -.5, .5, n - .5, n + .5, y + .85, y + .97)
    drehform(b, o, 0, n, [(.36, y + .97), (.36, y + 1.08), (.17, y + 1.3), (.25, y + 1.6), (.11, y + 1.85)], 8, 0, False); drehform(b, o, 0, n, [(.12, y + 1.85), (.08, y + h - 1.75)], 8, .2, False)
    drehform("gold", o, 0, n, [(.10, y + 2.5), (.17, y + 2.58), (.10, y + 2.66)], 6, 0, False); drehform("gold", o, 0, n, [(.09, y + h - 1.75), (.2, y + h - 1.6), (.12, y + h - 1.4)], 6, 0, False); drehform(b, o, 0, n, [(.09, y + h - 1.4), (.05, y + h - .56)], 6, 0, False)
    kugel(o, 0, n, y + h - .27, .27)
    for i in range(4):
        w = PI / 4 + PI / 2 * i; p = lambda q, z: o(q * math.cos(w), n + q * math.sin(w), y + h + z)
        for (q0, z0), (q1, z1) in (((.08, -1.55), (.45, -1.72)), ((.45, -1.72), (.78, -1.52)), ((.78, -1.52), (.82, -1.2))): stab(b, p(q0, z0), p(q1, z1), .07, .07)
        kugel(o, .82 * math.cos(w), n + .82 * math.sin(w), y + h - .92, .23)


def wandkandelaber(o, n, y):
    """Wandkandelaber aus Bronze an einer Säule mit der Vorderkante n: Wappenschild, fünf aufsteigende Arme im Fächer, fünf Kugeln."""
    b = "bronze"; quader(b, o, -.24, .24, n - .12, n + .05, y - .95, y + .75); quader("gold", o, -.17, .17, n + .05, n + .08, y - .5, y + .3); kiste(b, o, -.32, .32, n - .1, n + .09, y + .75, y + .87); drehform(b, o, 0, n, [(.03, y - 1.45), (.15, y - 1.15), (.24, y - .95)], 6, 0, True); drehform("gold", o, 0, n + .1, [(.02, y - .72), (.16, y - .56), (.02, y - .4)], 6, 0, False)
    for u, v, h, r in ((-1.0, .30, .35, .22), (-.55, .40, .85, .22), (0, .44, 1.35, .26), (.55, .40, .85, .22), (1.0, .30, .35, .22)):
        q = [(0, .05, -.55), (u * .55, v * .75, -.72 + .12 * h), (u * .95, v, -.35 + .3 * h), (u, v, h - .28)]
        for p0, p1 in zip(q, q[1:]): stab(b, o(p0[0], n + p0[1], y + p0[2]), o(p1[0], n + p1[1], y + p1[2]), .07, .07)
        kugel(o, u, n + v, y + h, r)


def kugel(o, u, n, y, r):
    drehform("bronze", o, u, n, [(.04, y - 1.25 * r), (.62 * r, y - .8 * r)], 6, 0, False); drehform("lichtwarm", o, u, n, [(.6 * r, y - .8 * r), (r, y), (.7 * r, y + .7 * r), (.01, y + r)], 8, 0, False)


def figur(o, u, n, y, s=1):
    """Footballspieler aus Stein auf einem Sockel, mit erhobenem Ball."""
    quader(S, o, u - .6, u + .6, n - .5, n + .5, y, y + .55); y += .55; p = lambda a, b, c: o(u + s * a, n + b, y + c)
    for a, b in ((-.24, -.1), (.30, .2)): stab(S, p(a, b, 0), p(a * .7, 0, .9), .26, .26); stab(S, p(a * .7, 0, .85), p(a * .55, 0, 1.7), .34, .34)
    drehform(S, o, u, n, [(.36, y + 1.6), (.33, y + 1.95), (.50, y + 2.6), (.30, y + 2.85)], 8, 0, False); quader(S, o, u - .66, u + .66, n - .24, n + .24, y + 2.45, y + 2.78)
    drehform(S, o, u, n, [(.14, y + 2.8), (.27, y + 3.0), (.29, y + 3.2), (.16, y + 3.42), (.01, y + 3.46)], 8, 0, False); stab(S, p(.6, 0, 2.6), p(.95, .1, 3.15), .22, .22); stab(S, p(.95, .1, 3.1), p(.72, .15, 3.75), .18, .18)
    stab(S, p(-.6, 0, 2.6), p(-.85, .1, 1.95), .22, .22); stab(S, p(-.85, .1, 1.98), p(-.45, .32, 1.65), .18, .18); ball("gold", o, u + s * .72, y + 3.9, n + .12, .38, 8)


# ---------------------------------------------------------------- Geschosse
def bauen(U, stab_):
    global viereck, quader, kiste, stab, R, HALB, VORN, OFFEN
    viereck, quader, kiste, stab, R, HALB, VORN, OFFEN = U.viereck, U.quader, U.kiste, stab_, U.FASSADE, U.HALB, U.VORN, U.OFFEN
    unten(U); gebaelk(U); oben(U); portal(U)


def unten(U):
    y0 = U.GEBAELK[0]; G = U.G; k0 = y0 - 1.2 - OFFEN; r, seg, sockel = SAEULE
    for k in range(72):
        if k not in (71, 0):                            # dorische Dreiviertelsäule auf einem Sockel vor jedem Pfeiler
            a = U.am_kreis(k + .5); n = R + .12; quader(S, a, -1.12, 1.12, R - .3, R + 1.2, G, G + .35); quader(S, a, -1.03, 1.03, R - .3, R + 1.1, G + .35, G + sockel - .2); quader(S, a, -1.12, 1.12, R - .3, R + 1.2, G + sockel - .2, G + sockel); quader(D, a, -.66, .66, R + 1.0, R + 1.13, G + .6, G + sockel - .42)
            saeule(a, 0, n, r, G + sockel, y0, "dorisch", seg); wandkandelaber(a, n + r * .97, G + WANDLICHT); U.LAMPEN.append(a(0, R + 1.5, G + WANDLICHT + .7))
        if (k + 1) % 72 <= 2: continue
        o = U.am_kreis(k); bogen(S, o, k0, OFFEN, OFFEN + .30, VORN - .05, VORN + .14); bogen(S, o, k0, OFFEN + .30, OFFEN + .60, VORN - .05, VORN + .27)
        for q0, q1, b0, b1, t in ((-.12, .62, .34, .44, .5), (.62, 1.2, .44, .54, .62)):      # Schlussstein als Konsole
            p = lambda u, y, n: o(u, n, k0 + OFFEN + y); f = [p(-b0, q0, VORN + t), p(b0, q0, VORN + t), p(b1, q1, VORN + t + .08), p(-b1, q1, VORN + t + .08)]; h = [p(-b0, q0, VORN), p(b0, q0, VORN), p(b1, q1, VORN), p(-b1, q1, VORN)]; viereck(S, *f)
            for i in range(4): j = (i + 1) % 4; viereck(S, f[i], f[j], h[j], h[i])
        rosette(D, o, 0, k0 + OFFEN + .28, VORN + .56, .24)
        for s in (-1, 1): kranz(o, s * 3.93, k0 + 5.02, VORN, KRANZ)
        lichtstreifen(o, k0, OFFEN, VORN - .65, 14)


def gebaelk(U):
    """Dorischer Fries: Triglyphen und Metopen mit Rosetten, darunter Tropfen, darüber Platten unter dem Gesims; über jeder Säule springt alles vor."""
    y0, y1 = U.GEBAELK; w = dict(von=7.5, bis=352.5); a0, f0, f1 = y0 + .52, y0 + .68, y1 - .72; T = TRIGLYPHEN; r1 = R + .95
    U.ring(D, (R + .02, f0), (R + .02, f1), **w); U.ring(S, (R, y0), (R + .06, y0), **w); U.ring(S, (R + .06, y0), (R + .06, y0 + .25), **w); U.ring(S, (R + .12, y0 + .25), (R + .12, a0), **w); U.ring(S, (R + .06, y0 + .25), (R + .12, y0 + .25), **w); U.ring(S, (R + .2, a0), (R + .2, f0), **w); U.ring(S, (R, a0), (R + .2, a0), **w); U.ring(S, (R + .2, f0), (R, f0), **w)
    for k in range(72):
        if k not in (71, 0): a = U.am_kreis(k + .5); quader(S, a, -.95, .95, R - .1, r1, y0, a0); quader(S, a, -1.0, 1.0, R - .1, r1 + .08, a0, f0); quader(D, a, -.9, .9, R - .1, r1 - .03, f0, f1); quader(S, a, -1.05, 1.05, R - .1, r1 + .12, f1, y1 - .5); quader(S, a, -1.25, 1.25, R - .1, r1 + .4, y1 - .5, y1)
    for i in range(72 * T):
        k = i / T
        if min(k, 72 - k) < 1.45: continue
        a = U.am_kreis(k); n = r1 if i % T == T // 2 else R + .05
        for u in (-.25, 0, .25): kiste(S, a, u - .085, u + .085, n - .05, n + .1, f0, f1)
        quader(S, a, -.36, .36, n - .05, n + .13, f1 - .1, f1); quader(S, a, -.3, .3, n, n + (.16 if n < r1 else .1), a0 - .16, a0)
        if n < r1: quader(S, a, -.36, .36, R, R + .62, y1 - .84, y1 - .7)
        b = U.am_kreis((i + .5) / T)
        if i % T not in (T // 2 - 1, T // 2) and min((i + .5) / T, 72 - (i + .5) / T) > 1.5: rosette(S, b, 0, (f0 + f1) / 2, R + .04, .32, .12)


def oben(U):
    """Ionisches Geschoss: Säulen, Balustrade, Fenster mit Giebeln, darüber Girlanden, Zahnschnitt, Konsolen und Palmetten."""
    y1 = U.GEBAELK[1]; h = (U.G + U.TOP) / 2; k1 = h - 1.5; r, r2 = OBERE; W = VORN - .9
    for k in range(72):
        a = U.am_kreis(k + .5)
        if k not in (71, 0): quader(S, a, -.78, .78, R - .1, R + .82, y1, y1 + 1.0); quader(S, a, -.86, .86, R - .1, R + .9, y1 + .85, y1 + 1.0); saeule(a, 0, R + .16, r, y1 + 1.0, k1, "ionisch", 10)
        o = U.am_kreis(k)
        if k:
            for u in (-1.6, 1.6): saeule(o, u, VORN - .42, r2, y1 + 1.0, k1, "ionisch", 8)
            for s in (-1, 1): quader(S, o, *sorted((s * 1.3, s * 1.9)), VORN - .75, VORN - .08, y1, y1 + 1.0)
            quader(S, o, -4.9, 4.9, VORN - .6, VORN - .1, y1 + .86, y1 + 1.0)
            b = [(.05, 0), (.13, .28), (.05, .8)]
            for i in range(BALUSTER):
                u = -4.55 + 9.1 * i / (BALUSTER - 1)
                if abs(abs(u) - 1.6) > .42: drehform(S, o, u, VORN - .34, [(q, y1 + .06 + v) for q, v in b], 4, 0, False)
            quader(S, o, -1.25, 1.25, W - .05, W + .22, k1 - 1.42, k1 - 1.2); giebel(o, 0, 1.3, k1 - 1.2, .72, W, W + .5, k % 2 == 1)
            for s in (-1, 1): u = s * 2.95; quader(S, o, u - .95, u + .95, W - .05, W + .3, k1 - .95, k1 - .72)
        # Girlanden im Fries, zwischen den Säulen
        for m in (-3.45, 0, 3.45):
            b = 1.35; p = [(m - b + 2 * b * i / 8, h - .82 - .42 * math.sin(PI * i / 8), .05 + .07 * math.sin(PI * i / 8)) for i in range(9)]
            for (x, y, d), (x2, y2, d2) in zip(p, p[1:]): viereck(S, o(x, R + .06, y + d), o(x2, R + .06, y2 + d2), o(x2, R + .26, y2), o(x, R + .26, y)); viereck(S, o(x, R + .26, y), o(x2, R + .26, y2), o(x2, R + .06, y2 - d2), o(x, R + .06, y - d))
        for u in (-4.95, -1.72, 1.72, 4.95): rosette(S, o, u, h - .9, R + .03, .24, .14)
    U.ring(D, (R + .02, h - 1.35), (R + .02, h - .62)); U.ring(S, (R + .08, k1), (R + .08, h - 1.35)); U.ring(S, (R, k1), (R + .08, k1)); U.ring(S, (R + .08, h - 1.35), (R, h - 1.35))
    for i in range(720):
        a = U.am_kreis(i / 10); kiste(S, a, -.17, .17, R, R + .3, h - .66, h - .48)
        if i % 2 == 0: quader(S, a, -.2, .2, R, R + 1.05, h - .46, h - .26)
        if i % 5 == 0:                                  # Palmetten als Dachrand vor dem Glas
            n = R + 1.0
            for w in (-1.0, -.5, 0, .5, 1.0): e = .62 * math.cos(w * .6); viereck(S, a(0, n, h), a(e * math.sin(w) - .09, n + .02, h + e * math.cos(w) * .7), a(e * math.sin(w) * 1.15, n + .05, h + e * math.cos(w) * 1.1), a(e * math.sin(w) + .09, n + .02, h + e * math.cos(w) * .7))
            quader(S, a, -.34, .34, n - .12, n + .06, h, h + .12)


def portal(U):
    """Hauptportal wie ein Triumphbogen: korinthische Kolossalsäulen mit Figuren darauf, Quaderung, Kränze und Rosetten in der Kuppel."""
    r, y0 = U.NISCHE; G = U.G; y1 = U.GEBAELK[1]; ok = y1 - 1.6; lok = lambda x: U.am_kreis(math.asin(x / R) / U.feld(1)); o = U.am_kreis(0); f = math.degrees
    for x in (-15.2, -10.6, 10.6, 15.2):
        a = lok(x); b = 1.2
        for e, p, q in ((.08, 0, .4), (0, .4, 1.9), (.08, 1.9, 2.2)): quader(S, a, -b - e, b + e, R - .2, R + 1.3 + e, G + p, G + q)
        quader(D, a, -.8, .8, R + 1.2, R + 1.33, G + .7, G + 1.65); saeule(a, 0, R + .1, KOLOSSAL, G + 2.2, ok, "korinthisch", 14)
        quader(S, a, -1.15, 1.15, R - .1, R + 1.2, ok, ok + .85); quader(S, a, -1.35, 1.35, R - .1, R + 1.42, ok + .85, y1); rosette(D, a, 0, ok + .44, R + 1.21, .34, .1); figur(a, 0, R + .6, y1, 1 if x > 0 else -1)
    for s in (-1, 1):
        a = lok(s * 12.9); quader(S, a, -3.4, 3.4, R - .1, R + .4, ok, ok + .85); giebel(a, 0, 1.65, G + 4.9, .8, R - .05, R + .55); kranz(a, 0, G + 10.3, R + .12, 1.2, S, "gold")
        for u in (-1.33, 1.33): quader(S, a, u - .18, u + .18, R - .1, R + .3, G, G + 4.9)
        for u in (-.85, 0, .85): quader(S, a, u - .28, u + .28, R, R + .42, ok + .2, ok + .62)
        for q in range(12):                             # Quaderung der Wandfelder
            y = G + 5.9 + .84 * q
            for j in range(3):
                u = -1.05 + 1.05 * j
                if abs(y + .38 - G - 10.3) > 1.5 or j != 1 and abs(y + .38 - G - 10.3) > .9: quader(S, a, u - .49, u + .49, R - .05, R + .09, y, y + .76)
    for r0, r1, n in ((r + .02, r + .34, .34), (r + .34, r + .66, .46), (r + .66, r + .95, .58)): bogen(S, o, y0, r0, r1, U.VORN - .1, R + n, 28)
    for i in range(27): w = PI * (i + .5) / 27; c, d = math.cos(w), math.sin(w); q = lambda e, t, n: o((r + e) * c - t * d, n, y0 + (r + e) * d + t * c); viereck(D, q(.4, -.2, R + .48), q(.4, .2, R + .48), q(.6, .2, R + .6), q(.6, -.2, R + .6))
    quader(S, o, -.75, .75, R - .1, R + 1.0, y0 + r - .35, y0 + r + 1.5); quader(S, o, -.95, .95, R - .1, R + 1.2, y0 + r + 1.5, y0 + r + 1.8); kranz(o, 0, y0 + r + .6, R + 1.0, .62, "gold", "gold")
    lichtstreifen(o, y0, math.sqrt(r * r - .16), R - .6, 28)
    n0 = R - .2                                         # in der Nische: Halbsäulen zwischen den Türen, Rosetten in den Kassetten
    for i in (4, 8, 12, 16):
        w = PI * i / 20; e = (r - .05) ; c = (e * math.cos(w), n0 - e * math.sin(w)); a = lambda u, n, y, c=c, w=w: o(c[0] - u * math.sin(w) - n * math.cos(w), c[1] - u * math.cos(w) + n * math.sin(w), y); saeule(a, 0, 0, .36, G + .02, y0 - .5, "korinthisch", 8)
    for i in range(20):
        for j in range(7):
            if (i // 2 + j) % 2 == 0 or i % 2: continue
            p, t = PI * (i + 1) / 20, PI / 2 * (j + .5) / 8; e = r - .06; m = lambda dp, dt, k=1: o(e * k * math.cos(t + dt) * math.cos(p + dp), n0 - e * k * math.cos(t + dt) * math.sin(p + dp), y0 + e * k * math.sin(t + dt)); g = .05 / max(.25, math.cos(t))
            for a, b in (((-g, 0), (0, .05)), ((0, .05), (g, 0)), ((g, 0), (0, -.05)), ((0, -.05), (-g, 0))): viereck("gold", m(*a), m(*b), m(0, 0, .965), m(0, 0, .965))
