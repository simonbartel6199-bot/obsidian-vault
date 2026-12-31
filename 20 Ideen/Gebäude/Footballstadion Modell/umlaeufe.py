"""Umläufe bis zur Fassade, die Fassade selbst und alle Räume darin. Wird von stadion.py aufgerufen, das die Maße und Werkzeuge mitgibt.

Gezählt wird in Feldern zu 5 Grad wie bei den Aufgängen: Feld 0 = Mitte der Logenseite mit dem Hauptportal, 36 = Mitte der Videowand.
"""
import math, random

PI = math.pi
# ---------------------------------------------------------------- MASSE
FASSADE = 134.4                     # Radius der Fassade: der Rand der früheren grauen Fläche
LADEN = (128.4, 132.7, 4.4)         # Räume an der Fassade: Radius vorn, hinten, Höhe
TORE = (0, 9, 18, 27, 36, 45, 54, 63)     # Mitte jedes Tors, je drei Felder breit; 0 ist das Hauptportal
GEBAELK = (26.6, 28.9)              # Gebälk zwischen den beiden Steingeschossen
NISCHE = (8.3, 22.0)                # Hauptportal: Radius der Halbkuppel, Höhe des Ansatzes
LEISTE = 3.0                        # Höhe der LED-Leisten
ZACKEN = (20, 10, 10.2, 5.0)        # Muster: Grad steigend, Grad fallend, Hub, Abstand der drei Leisten
WC_INSEL = (27.6, 40.6)             # Toiletten unter der Tribüne: Tiefe von, bis
FARBEN = dict(stein=(.95, .91, .82), steindunkel=(.83, .78, .67), holz=(.74, .60, .43), licht=(1, .95, .84), leiste1=(.16, .89, .60), leiste2=(.96, .98, 1), leiste3=(1, .78, .20), moebel=(.42, .30, .21), polster=(.24, .45, .39), gruenpflanze=(.29, .47, .24), gold=(.86, .68, .26),
              r_essen=(.86, .50, .22), r_trinken=(.60, .20, .24), r_laden=(.20, .42, .66), r_fan=(.16, .44, .34), r_museum=(.50, .34, .60), r_sport=(.86, .72, .22), r_wc=(.36, .62, .66), r_dienst=(.55, .57, .60), r_kinder=(.90, .46, .56), r_sitz=(.70, .66, .52))
ART = dict(restaurant="essen", imbiss="essen", cafe="essen", bar="trinken", laden="laden", fanshop="fan", museum="museum", fitness="sport", wc="wc", dienst="dienst", kinder="kinder", sitz="sitz")
GRUPPEN = (("essen", "Restaurants, Cafés, Imbisse"), ("trinken", "Bars"), ("fan", "Fanshops"), ("laden", "Shops"), ("museum", "Museum"), ("sport", "Fitnessstudio"), ("kinder", "Kinderland"), ("wc", "Toiletten"), ("dienst", "Service"), ("sitz", "Sitzbereiche"))

# Unterer Umlauf: zwischen zwei Toren je sechs Felder
UNTEN = (("Football-Museum", "museum", 6),), (("Restaurant Endzone", "restaurant", 3), ("Café Anstoß", "cafe", 1), ("Stadionshop", "laden", 2)), (("Fitnessstudio", "fitness", 4), ("Sportgeschäft", "laden", 2)), \
    (("Burger", "imbiss", 1), ("Hot Dogs", "imbiss", 1), ("Sportsbar", "bar", 3), ("Erste Hilfe", "dienst", 1)), (("Brauhaus", "restaurant", 3), ("Barbecue", "imbiss", 1), ("Souvenirs", "laden", 1), ("Eisdiele", "cafe", 1)), \
    (("Kinderland", "kinder", 3), ("Familiencafé", "cafe", 1), ("Wickeln und Stillen", "dienst", 1), ("Spielwaren", "laden", 1)), (("Steakhaus", "restaurant", 2), ("Barbier", "laden", 1), ("Info und Fundbüro", "dienst", 1), ("Ordner und Polizei", "dienst", 1), ("Erste Hilfe", "dienst", 1)), \
    (("Großer Fanshop", "fanshop", 4), ("Trikotdruck", "fanshop", 1), ("Tickets", "dienst", 1))
SNACKS = ("Pizza", "Tacos", "Bratwurst", "Burger", "Pommes", "Hot Dogs", "Nudeln", "Brezeln", "Chicken Wings", "Barbecue", "Falafel", "Popcorn")
BARS = ("Bar Touchdown", "Weinbar", "Bierbar", "Cocktailbar", "Whiskeybar", "Saftbar", "Bar Fieldgoal"); SKYBARS = ("Skybar Nord", "Skybar Glas", "Skybar Licht", "Skybar Süd")
SHOPS = ("Fanshop", "Kappen und Schals", "Fanshop", "Kiosk", "Fanshop", "Geldautomaten", "Fanshop")
CAFES = ("Café Glas", "Kaffeebar", "Konditorei", "Teestube")


def belegung():
    """Räume je Umlauf: Name, Art, erstes Feld, Anzahl Felder."""
    u = [[], [], []]
    for t, block in zip(TORE, UNTEN):
        k = t + 2
        for n, a, z in block: u[0].append((n, a, k, z)); k += z
    k, i = 2, 0
    while k <= 70:
        for n, a, z in (("Toiletten", "wc", 1), (SNACKS[2 * i % 12], "imbiss", 1), ("", "sitz", 1), (BARS[i % 7], "bar", 2), ("Toiletten", "wc", 1), (SNACKS[(2 * i + 1) % 12], "imbiss", 1), (SHOPS[i % 7], "dienst" if "Geld" in SHOPS[i % 7] else "laden" if SHOPS[i % 7] == "Kiosk" else "fanshop", 1), ("", "sitz", 2)):
            z = min(z, 71 - k)
            if z > 0: u[1].append((n, a, k, z)); k += z
        i += 1
    u[2].append(("Panoramarestaurant", "restaurant", -2, 5)); k, i = 3, 0
    while k <= 69:
        for n, a, z in (("Toiletten", "wc", 1), (SNACKS[(i * 3 + 2) % 12], "imbiss", 1), ("", "sitz", 2), (SKYBARS[i % 4], "bar", 2), (CAFES[i % 4], "cafe", 1), ("", "sitz", 1), ("Toiletten", "wc", 1) if i % 2 else ("Fanshop", "fanshop", 1)):
            z = min(z, 70 - k)
            if z > 0: u[2].append((n, a, k, z)); k += z
        i += 1
    return u


RAEUME = belegung(); INSELRADIUS = {}; BODEN = dict(essen="holz", trinken="holz", laden="holz", fan="holz", museum="platz", sport="metall", dienst="platz", sitz="platz"); SCHILDER, LEUTE, WC = [], [], {"inseln": [], "becken": [0, 0, 0]}


def bauen(S):
    global viereck, streifen, stab, quader, am_kreis, feld, G, EBENE, TOP
    viereck, streifen, stab, quader, am_kreis, feld, G, EBENE, TOP = S.viereck, S.streifen, S.stab, S.quader, S.am_kreis, S.feld, S.GELAENDE, S.EBENE, S.TOP
    fassade_unten(); portal(); fassade_oben(); tragwerk(S); inseln(S)
    for e, l in enumerate(RAEUME):
        for r in l: raum(e, *r)
    besucher(S)


pol = lambda t, r, y: (r * math.cos(t), y, r * math.sin(t))


def ring(farbe, a, b, schritt=2.5, von=0, bis=360):
    """Umlaufendes Band zwischen zwei Punkten (Radius, Höhe) des Querschnitts."""
    n = round((bis - von) / schritt)
    for i in range(n): p, q = (math.radians(von + (bis - von) * j / n) for j in (i, i + 1)); viereck(farbe, pol(p, *a), pol(q, *a), pol(q, *b), pol(p, *b))


def gesims(y0, y1, vor, farbe="stein", **w): r = FASSADE; ring(farbe, (r, y0), (r + vor, y0 + .25 * (y1 - y0)), **w); ring(farbe, (r + vor, y0 + .25 * (y1 - y0)), (r + vor, y1), **w); ring(farbe, (r + vor, y1), (r - 1.3, y1), **w)


def kiste(farbe, o, u0, u1, n0, n1, y0, y1):
    """Quader ohne Boden."""
    a, b = ([o(u0, n0, y), o(u1, n0, y), o(u1, n1, y), o(u0, n1, y)] for y in (y0, y1)); viereck(farbe, *b)
    for i in range(4): j = (i + 1) % 4; viereck(farbe, a[i], a[j], b[j], b[i])


# ---------------------------------------------------------------- Fassade
HALB = FASSADE * math.sin(PI / 72); VORN = FASSADE * math.cos(PI / 72); OFFEN = HALB - 1.1     # halbe Feldbreite, Ebene des Felds, halbe Öffnung
PORTAL = (-1, 0, 1)
tor = lambda k: min(TORE, key=lambda t: abs(math.remainder(k - t, 72))) if any(abs(math.remainder(k - t, 72)) <= 1 for t in TORE) else None


def fassade_unten():
    """Zwei Pfeilergeschosse aus hellem Stein: unten Rundbögen, darüber eine Reihe schlanker Pfeiler."""
    y0, y1 = GEBAELK; kaempfer = y0 - 1.2 - OFFEN; halb = (G + TOP) / 2; t = 1.3
    for k in range(72):
        o = am_kreis(k); mitte = ((k + 1) % 72) <= 2
        if not mitte:
            for s in (-1, 1): u = sorted((s * OFFEN, s * HALB)); kiste("stein", o, *u, VORN - t, VORN, G, kaempfer); kiste("steindunkel", o, u[0] - .15 * (s > 0), u[1] + .15 * (s < 0), VORN - t, VORN + .15, kaempfer - .5, kaempfer)
            n = 14; b = [(OFFEN * math.cos(PI * i / n), kaempfer + OFFEN * math.sin(PI * i / n)) for i in range(n + 1)]
            for (u, y), (v, z) in zip(b, b[1:]):
                for q in (VORN, VORN - t): viereck("stein", o(u, q, y), o(v, q, z), o(v, q, y0), o(u, q, y0))
                viereck("steindunkel", o(u, VORN, y), o(v, VORN, z), o(v, VORN - t, z), o(u, VORN - t, y))
            for s in (-1, 1):
                for q in (VORN, VORN - t): viereck("stein", o(s * OFFEN, q, kaempfer), o(s * HALB, q, kaempfer), o(s * HALB, q, y0), o(s * OFFEN, q, y0))
            kiste("stein", o, -.45, .45, VORN - .1, VORN + .32, kaempfer + OFFEN - .15, y0)
            unten = G + 5.2 if tor(k) is not None else G; g = VORN - t - .05; viereck("glas", o(-OFFEN, g, unten), o(OFFEN, g, unten), o(OFFEN, g, y0 - .4), o(-OFFEN, g, y0 - .4))
            for u in (-2.4, 0, 2.4): viereck("metall", *(o(u + a, g + .05, y) for a, y in ((-.08, unten), (.08, unten), (.08, y0 - .4), (-.08, y0 - .4))))
            for y in (G + 5.2, G + 9.3): viereck("metall", o(-OFFEN, g + .05, y - .1), o(OFFEN, g + .05, y - .1), o(OFFEN, g + .05, y + .1), o(-OFFEN, g + .05, y + .1))
            if (n_ := tor(k)) is not None and abs(math.remainder(k - n_, 72)) < .5:
                name = f"TOR {TORE.index(n_) + 1}"; quader("steindunkel", o, -2.3, 2.3, VORN - .55, VORN - .3, G + 5.3, G + 6.9); SCHILDER.append((*o(0, VORN - .27, G + 6.1), feld(k), 4.4, 1.5, name, 1)); SCHILDER.append((*o(0, VORN - 1.5, G + 6.1), feld(k), 4.4, 1.5, name, -1))
        # oberes Pfeilergeschoss
        for u in (-OFFEN + .1, -1.95, 1.25, OFFEN - .8): kiste("stein", o, u, u + .7, VORN - 1.1, VORN - .1, y1, halb - 1.5)
        viereck("glas", o(-HALB, VORN - .9, y1), o(HALB, VORN - .9, y1), o(HALB, VORN - .9, halb - 1.5), o(-HALB, VORN - .9, halb - 1.5)); kiste("stein", o, -HALB, HALB, VORN - .7, VORN - .15, y1, y1 + .5)
        # Wandpfeiler vor der Achse, durch beide Geschosse
        a = am_kreis(k + .5); r = FASSADE
        if k not in (71, 0):
            for b, v, p, q in ((1.05, .55, G, G + 1.3), (.8, .32, G + 1.3, y0 - .9), (1.05, .5, y0 - .9, y0)): kiste("stein", a, -b, b, r - .3, r + v, p, q)
        kiste("stein", a, -.9, .9, r - 1.1, r + .2, y1, halb - 1.5)
    ausser = dict(von=7.5, bis=352.5); ring("stein", (FASSADE, y0), (FASSADE, y1 - .5), **ausser); gesims(y0 + .5, y0 + .75, .12, "steindunkel", **ausser); gesims(y1 - .7, y1, .75, **ausser); ring("stein", (FASSADE - 1.3, y0), (FASSADE - 1.3, y1), **ausser); ring("steindunkel", (FASSADE, y0), (FASSADE - 1.3, y0), **ausser)
    ring("stein", (FASSADE, halb - 1.5), (FASSADE, halb - .6)); ring("stein", (FASSADE - 1.1, halb - 1.5), (FASSADE - 1.1, halb)); ring("steindunkel", (FASSADE, halb - 1.5), (FASSADE - 1.1, halb - 1.5)); gesims(halb - .7, halb, .9)
    for i in range(360): o = am_kreis(i / 5); kiste("steindunkel", o, -.35, .35, FASSADE - .1, FASSADE + .5, halb - 1.0, halb - .62)


def portal():
    """Hauptportal nach dem Vorbild der Rotunde von Ohio: eine Nische mit Halbkuppel und Kassetten, nach innen gesetzt, damit der Kreis bleibt."""
    r, y0 = NISCHE; o = am_kreis(0); n0 = FASSADE - .2; oben = GEBAELK[1]; w = math.radians(7.5); m = 60; u = lambda t: FASSADE * math.sin(t)
    unten = lambda x: y0 + math.sqrt(max(0, r * r - x * x)) if abs(x) < r else G
    rand = sorted({*(w * (2 * i / m - 1) for i in range(m + 1)), *(s * math.asin((r + e) / FASSADE) for s in (-1, 1) for e in (-1e-6, 1e-6))})
    for a, b in zip(rand, rand[1:]):
        pa, pb = unten(u(a)), unten(u(b)); oa, ob = max(oben, pa + .9), max(oben, pb + .9); viereck("stein", pol(a, FASSADE, pa), pol(b, FASSADE, pb), pol(b, FASSADE, ob), pol(a, FASSADE, oa)); viereck("stein", pol(a, FASSADE - 1.3, pa), pol(b, FASSADE - 1.3, pb), pol(b, FASSADE - 1.3, ob), pol(a, FASSADE - 1.3, oa))
        if abs(u(a)) <= r and abs(u(b)) <= r and min(pa, pb) > G + 1:       # Bogenrahmen, leicht vorgesetzt
            k = lambda t, p: pol(t * (r + .9) / r, FASSADE + .3, y0 + (p - y0) * (r + .9) / r); viereck("steindunkel", pol(a, FASSADE + .3, pa), pol(b, FASSADE + .3, pb), k(b, pb), k(a, pa))
    # Nische: halber Zylinder mit fünf Türen, darüber die Viertelkugel
    q = lambda phi, h, k=1: o(r * k * math.cos(phi), n0 - r * k * math.sin(phi), h); n = 20
    for i in range(n):
        a, b = PI * i / n, PI * (i + 1) / n; tuer = i % 4 in (1, 2); h = G + 4.6 if tuer else G; viereck("stein", q(a, h), q(b, h), q(b, y0), q(a, y0)); viereck("steindunkel", q(a, y0 - .5, .97), q(b, y0 - .5, .97), q(b, y0, .97), q(a, y0, .97))
        for j in range(8):
            c, d = PI / 2 * j / 8, PI / 2 * (j + 1) / 8; f = lambda phi, th, k=1: q(phi, y0 + r * k * math.sin(th), k * math.cos(th)); viereck("steindunkel" if (i // 2 + j) % 2 and j < 7 else "stein", f(a, c), f(b, c), f(b, d), f(a, d))
    for x in (-15.2, -10.6, 10.6, 15.2):                    # Kolossalpfeiler neben dem Bogen
        t = math.asin(x / FASSADE); a = am_kreis(t / feld(1))
        for b, v, p, h in ((1.3, .7, G, G + 1.4), (1.0, .5, G + 1.4, oben - 1.4), (1.35, .7, oben - 1.4, oben - .2)): kiste("stein", a, -b, b, FASSADE - .2, FASSADE + v, p, h)
    for x in (-12.9, 12.9): t = math.asin(x / FASSADE); a = am_kreis(t / feld(1)); quader("metall", a, -1.15, 1.15, FASSADE - .1, FASSADE + .06, G, G + 4.4); quader("steindunkel", a, -1.5, 1.5, FASSADE - .1, FASSADE + .3, G + 4.4, G + 4.9)
    for a, b in ((-7.5, -4.1), (4.1, 7.5)): gesims(oben - .7, oben, .75, von=a, bis=b, schritt=1)
    # im mittleren Umlauf ragt die Kuppel durch den Boden: Boden bis an die Kuppel
    y = EBENE[1]; h = math.sqrt(r * r - (y - y0) ** 2); L = 6.4
    for i in range(n):
        p = [PI * i / n, PI * (i + 1) / n]; aussen = [(L / max(abs(math.cos(a)), math.sin(a)) * math.cos(a), L / max(abs(math.cos(a)), math.sin(a)) * math.sin(a)) for a in p]; viereck("platz", *(o(h * math.cos(a), n0 - h * math.sin(a), y) for a in p), *(o(x, n0 - z, y) for x, z in aussen[::-1]))
    quader("steindunkel", o, -4.3, 4.3, n0 - r + 1.25, n0 - r + 1.5, G + 6.4, G + 8.0); SCHILDER.append((*o(0, n0 - r + 1.54, G + 7.2), 0.0, 8.2, 1.3, "HAUPTPORTAL", 1))


def leisten(nr, t):
    """Mitte einer LED-Leiste beim Winkel t in Grad: steigt lang, fällt kurz."""
    auf, ab, hub, abstand = ZACKEN; x = (t + 10) % (auf + ab); m = ((G + TOP) / 2 + TOP) / 2; return m + (nr - 1) * abstand + hub * ((x / auf if x < auf else 1 - (x - auf) / ab) - .5)


def fassade_oben():
    """Obere Hälfte ganz aus Glas, davor drei breite LED-Leisten im Zickzack rund um das Stadion."""
    y0, y1, r = (G + TOP) / 2, TOP - .5, FASSADE - .2; ring("glas", (r, y0), (r, y1))
    for i in range(288): t = math.radians(i * 1.25); viereck("metall", pol(t, r, y0), pol(t, r + .22, y0), pol(t, r + .22, y1), pol(t, r, y1))
    for y in (40.4, 50.3, 54.6): ring("metall", (r + .03, y - .07), (r + .03, y + .07))
    ring("metall", (r + .02, EBENE[2] - .6), (r + .02, EBENE[2])); ring("stein", (FASSADE + .3, y1), (FASSADE + .3, TOP)); ring("stein", (FASSADE + .3, TOP), (FASSADE - 1, TOP)); ring("stein", (FASSADE + .3, y1), (r, y1))
    ring("glas", (S_KREIS + .4, TOP - .06), (FASSADE - 1, TOP - .06))
    for i in range(144): t = math.radians(2.5 * i + 1.25); viereck("metall", *(pol(t + s * .0007, q, TOP - .04) for s, q in ((-1, S_KREIS + .4), (1, S_KREIS + .4), (1, FASSADE - 1), (-1, FASSADE - 1))))
    lo, hi = y0 + .15, y1 - .1
    for nr in range(3):
        for i in range(720):
            a, b = i / 2, (i + 1) / 2; p = [(t, min(hi, max(lo, leisten(nr, t) + s * LEISTE / 2))) for t, s in ((a, -1), (b, -1), (b, 1), (a, 1))]
            if p[3][1] - p[0][1] + p[2][1] - p[1][1] > .02: viereck(f"leiste{nr + 1}", *(pol(math.radians(t), FASSADE + .22, y) for t, y in p))


S_KREIS = 119.4


def tragwerk(S):
    """Träger und Stützen zwischen Tribüne und Fassade, dazu Lichtbänder unter den Decken."""
    for k in range(72):
        t = feld(k + .5); mitte = k in (71, 0)
        for y in EBENE[1:]: stab("rahmen", pol(t, S_KREIS + .6, y - .9), pol(t, 127.6 if mitte and y < 30 else FASSADE - 1.2, y - .9), .6, .8)
        if not mitte: stab("rahmen", pol(t, LADEN[0] - .3, G), pol(t, LADEN[0] - .3, TOP - .3), .7, .7)
        stab("rahmen", pol(t, S_KREIS + .5, TOP - .45), pol(t, FASSADE - .6, TOP - .45), .4, .6)
    for y in EBENE[1:]: ring("licht", (125.9, y - .52), (126.6, y - .52), von=4 if y < 30 else 0, bis=356 if y < 30 else 360, schritt=2)


# ---------------------------------------------------------------- Räume
def moebel_tisch(o, u, n, y):
    kiste("moebel", o, u - .4, u + .4, n - .4, n + .4, y + .68, y + .74); kiste("metall", o, u - .06, u + .06, n - .06, n + .06, y, y + .68)
    for a, b in ((-.75, 0), (.75, 0), (0, -.75), (0, .75)): kiste("polster", o, u + a - .2, u + a + .2, n + b - .2, n + b + .2, y, y + .46)


def raum(e, name, art, k0, n):
    y, (v, h, hoch), farbe = EBENE[e] + .02, LADEN, "r_" + ART[art]; hoch = 9 if art == "museum" else hoch; grund = BODEN.get(ART[art], farbe); zu = art in ("wc", "dienst"); becken = 0
    for i in range(n):
        o = am_kreis(k0 + i); b = 5.45; q = lambda c, u0, n0, u1, n1, p, r: viereck(c, o(u0, n0, p), o(u1, n1, p), o(u1, n1, r), o(u0, n0, r)); K = lambda c, *a: kiste(c, o, *a[:4], y + a[4], y + a[5])
        viereck(grund, o(-b, v, y), o(b, v, y), o(b, h, y), o(-b, h, y))
        if art == "sitz":
            for u in (-3.6, 0, 3.6): moebel_tisch(o, u, 131.4, y)
            for u in (-2.6, 2.6): K("polster", u - 1.5, u + 1.5, 129.0, 129.7, 0, .45); K("moebel", u - 1.5, u + 1.5, 129.7, 129.85, 0, .85)
            for u in (-4.9, 4.9): K("stein", u - .45, u + .45, 129, 129.9, 0, .6); K("gruenpflanze", u - .38, u + .38, 129.05, 129.85, .6, 1.8)
            continue
        # Hülle: Ladenfront mit Tür, Schildband, Decke, Trennwände an den Enden
        if zu: q("decke", -b, v, -1, v, y, y + hoch); q("decke", 1, v, b, v, y, y + hoch); q("decke", -b, h, b, h, y, y + hoch)
        elif art != "imbiss": q("glas", -b, v, -1.1, v, y, y + hoch - 1); q("glas", 1.1, v, b, v, y, y + hoch - 1)
        q(farbe, -b, v - .05, b, v - .05, y + hoch - 1, y + hoch); viereck("decke", o(-b, v, y + hoch), o(b, v, y + hoch), o(b, h, y + hoch), o(-b, h, y + hoch))
        if i == 0: q("decke", -b, v, -b, h, y, y + hoch)
        if i == n - 1: q("decke", b, v, b, h, y, y + hoch)
        else: q("decke", b, h, b + .8, h, y + hoch - .3, y + hoch); q(farbe, b, v - .05, am := b + .55, v - .05, y + hoch - 1, y + hoch); viereck("decke", o(b, v, y + hoch), o(am, v, y + hoch), o(am, h, y + hoch), o(b, h, y + hoch)); viereck(grund, o(b, v, y), o(am, v, y), o(am, h, y), o(b, h, y))
        if art in ("restaurant", "cafe"):
            theke = i == 0
            for u in ((-.6, 2, 4.4) if theke else (-4.4, -2, .6, 3.2)):
                for m in (129.7, 131.7): moebel_tisch(o, u, m, y)
            if theke: K("moebel", -5, -4.4, 129, 132.2, 0, 1.1); K("metall", -3.4, -2.9, 129.4, 132, 0, 1.0)
        elif art == "bar":
            K("moebel", -4.4, 4.4, 131, 131.6, 0, 1.12); K("metall", -4.4, 4.4, 132.2, 132.6, 0, 1.0)
            for j in range(9): u = -4 + j; K("polster", u - .18, u + .18, 130.4, 130.75, 0, .78)
            for u in (-3.6, 3.6): K("moebel", u - .35, u + .35, 129.1, 129.8, 1.0, 1.08); K("metall", u - .05, u + .05, 129.4, 129.5, 0, 1.0)
        elif art == "imbiss":
            K("moebel", -4.9, 4.9, 128.6, 129.3, 0, 1.1); K("metall", -4.9, 4.9, 131.7, 132.5, 0, .95)
            for u in (-3, 0, 3): K("metall", u - .8, u + .8, 131.6, 132.5, 2.0, 2.7); K("licht", u - 1.2, u + 1.2, 129.6, 129.65, 2.2, 3.1)
        elif art in ("laden", "fanshop"):
            for u in (-3.6, -1.3, 1.3, 3.6): K("moebel", u - .3, u + .3, 130.1, 131.8, 0, 1.4); K("leiste1" if art == "fanshop" and u in (-1.3, 3.6) else "r_essen" if u in (-3.6, 1.3) else "polster", u - .34, u + .34, 130.2, 131.7, .5, 1.25)
            K("moebel", 2.6, 4.6, 129, 129.5, 0, 1.0)
        elif art == "museum":
            for u in (-3.8, 0, 3.8): K("stein", u - .7, u + .7, 130.2, 131.4, 0, .9); kiste("gold", o, u - .22, u + .22, 130.6, 131, y + .9, y + 1.6 + .4 * (u == 0)); kiste("glas", o, u - .65, u + .65, 130.25, 131.35, y + .9, y + 2.6)
            K("polster", -2.6, -1.4, 129.1, 129.6, 0, .45); viereck("platz", o(-b, 129.2, y + 4.6), o(b, 129.2, y + 4.6), o(b, h, y + 4.6), o(-b, h, y + 4.6)); q("glas", -b, 129.2, b, 129.2, y + 4.6, y + 5.7)
        elif art == "fitness":
            for j in range(5): u = -4 + 2 * j; K("metall", u - .4, u + .4, 130.8, 132.4, 0, .22); K("metall", u - .4, u + .4, 132.3, 132.4, .22, 1.35)
            for u in (-3.5, 3.5): K("polster", u - .25, u + .25, 129, 130.2, 0, .5); K("metall", u - .9, u + .9, 129.05, 129.12, 1.1, 1.18)
        elif art == "kinder":
            for j, c in enumerate(("r_sport", "r_laden", "leiste1", "r_trinken", "r_essen")): u = -4 + 2 * j; K(c, u - .6, u + .6, 129.8 + j % 2, 131 + j % 2, 0, .6 + .5 * (j % 3))
        elif art == "wc":
            for m0, m1 in ((131.3, 132.7), (129.0, 129.05)):
                for j in range(12 if m0 > 130 else 0): u = -5.4 + .97 * j; q("metall", u, m0, u, m1, y + .1, y + 2.1)
            K("metall", 1.5, 5.3, 128.6, 129.1, .75, .9); K("metall", -5.3, -1.5, 128.6, 129.1, .75, .9); becken += 11
        elif art == "dienst": K("moebel", -2.5, 2.5, 130.2, 130.9, 0, 1.0); K("polster", -4.8, -3.6, 129.2, 131.8, 0, .45); K("moebel", 3.4, 5, 131.9, 132.5, 0, 2)
    if art == "wc": verteilen(becken)
    if name: m = k0 + (n - 1) / 2; SCHILDER.append((*am_kreis(m)(0, v - .12, y + hoch - .5), feld(m), min(10.5, .62 * len(name) + 1), .95, name, -1))


def verteilen(n):
    """Becken auf Damen, Herren und Urinale, im Verhältnis der Vorschrift."""
    WC["n"] = z = WC.get("n", 0) + n; d, h = round(z * .358), round(z * .23); WC["becken"] = [d, h, z - d - h]


def inseln(S):
    """Toiletten im unteren Umlauf: freistehende Blöcke unter der Tribüne, zwischen den Stützen."""
    d0, d1 = WC_INSEL; y = G + .02
    for k in range(0, 72):
        if k in range(15, 22) or k in range(51, 58): continue
        f = S.winkel(feld(k)); a, b = S.winkel(feld(k - .5)), S.winkel(feld(k + .5)); br = (b - a) * S.radius(f, d0) - 1.3
        if br < 5.8 or S.tief(f) < d1 + 9: continue
        o = S.rahmen_ort(S.P(f, 0), (-math.sin(f), math.cos(f)), (math.cos(f), math.sin(f))); u = br / 2; q = lambda c, u0, n0, u1, n1, p, r: viereck(c, o(u0, n0, p), o(u1, n1, p), o(u1, n1, r), o(u0, n0, r))
        for s in (-1, 1): q("decke", s * u, d0, s * u, d1, y, y + 3.1)
        for d in (d0, d1): q("decke", -u, d, -.9, d, y, y + 3.1); q("decke", .9, d, u, d, y, y + 3.1); q("r_wc", -u, d + (.05 if d == d1 else -.05), u, d + (.05 if d == d1 else -.05), y + 2.3, y + 3.1)
        viereck("decke", o(-u, d0, y + 3.1), o(u, d0, y + 3.1), o(u, d1, y + 3.1), o(-u, d1, y + 3.1)); viereck("r_wc", o(-u, d0, y), o(u, d0, y), o(u, d1, y), o(-u, d1, y))
        n = int((u - .9) / .95); zahl = 0                   # Kabinen links und rechts des Mittelgangs, sechs Reihen tief
        for s in (-1, 1):
            for r in range(6):
                p = d0 + .4 + r * 2.1; p1 = p + 1.4
                m, w = (int((u - .9) / .65), .65) if s > 0 and r > 1 else (n, .95); zahl += m        # rechts hinten Urinale, sonst Kabinen
                for j in range(m + 1): v = s * (u - w * j); q("metall", v, p, v, p + .5 if w < .9 else p1, y + (.6 if w < .9 else .1), y + (1.4 if w < .9 else 2.1))
        INSELRADIUS[k] = (math.hypot(*S.P(f, d0)), math.hypot(*S.P(f, d1))); verteilen(zahl); WC["inseln"].append((k, f, u)); x, h, z = o(0, d1 + .12, y + 2.7); SCHILDER.append((x, h, z, f, 5.6, .75, "Toiletten", 1)); x, h, z = o(0, d0 - .12, y + 2.7); SCHILDER.append((x, h, z, f, 5.6, .75, "Toiletten", -1))


def besucher(S):
    """Besucher auf den Umläufen, nur für das Bild; vor den Blickpunkten bleibt es frei."""
    z = random.Random(4); augen = [a[0] for a in blicke().values()]
    for y in EBENE:
        for _ in range(330):
            t = z.uniform(0, 2 * PI); r = z.uniform(125.4, 128.0)
            if abs(math.remainder(t, 2 * PI)) < .06 and y < 30: continue
            if z.random() < .35 and min(abs(math.remainder(math.degrees(t) - 5 * k, 360)) for k in range(0, 72, 2)) < 1.2 and y < 40: r = z.uniform(123.2, 125)
            if any(abs(a[1] - y) < 3 and math.dist((a[0], a[2]), pol(t, r, 0)[::2]) < 4 for a in augen): continue
            LEUTE.append((*pol(t, r, y + .02), z.uniform(0, 2 * PI)))


# ---------------------------------------------------------------- Zahlen, Daten, Prüfung, Plan
def zahlen():
    felder = {g: sum(n for l in RAEUME for _, a, _, n in l if ART[a] == g) for g, _ in GRUPPEN}; anzahl = {g: sum(1 for l in RAEUME for _, a, _, n in l if ART[a] == g) for g, _ in GRUPPEN}
    flaeche = PI * ((FASSADE - 1.3) ** 2 - (S_KREIS + .4) ** 2)
    return dict(felder=felder, anzahl=anzahl, becken=WC["becken"], inseln=len(WC["inseln"]), ring=flaeche, durchmesser=2 * FASSADE, tiefer=FASSADE - S_KREIS - 2.6, tore=len(TORE), leistenlaenge=sum(math.hypot(math.radians(.5) * FASSADE, leisten(1, i / 2 + .5) - leisten(1, i / 2)) for i in range(720)))


def blicke():
    """Auge und Ziel der Blickpunkte in den Umläufen."""
    e = lambda nr, k, r, h=1.65: [round(v, 2) for v in pol(feld(k), r, EBENE[nr] + h)]
    return dict(unten=[e(0, 9.9, 125.9), e(0, 13.0, 128.4, 3)], mitte=[e(1, 23.3, 126.6), e(1, 26.5, 128.2, 2.4)], oben=[e(2, 3.4, 126.6), e(2, 7.2, 128.6, 2.6)], museum=[e(0, 2.0, 129.0), e(0, 4.6, 131.2, 1.6)], fanshop=[e(0, 64.75, 129.0), e(0, 67, 131.2, 1.1)], fitness=[e(0, 19.75, 129.0), e(0, 22.5, 131.8, 1.0)], bar=[e(0, 30.75, 129.2), e(0, 33, 131.4, 1.0)],
                sitz=[e(2, 5.7, 129.0), e(2, 7.0, 134.0, .6)], treppe=[e(0, 10.2, 132.0), e(0, 8.9, 122.0, 9)])


def daten(S):
    """Blickpunkte und Schilder für die 3D-Ansicht."""
    namen = sorted({s[6] for s in SCHILDER}); return dict(schilder=[[round(v, 3) for v in s[:6]] + [namen.index(s[6]), s[7]] for s in SCHILDER], namen=namen, leute=S.pack(LEUTE), fassade=FASSADE, blick=blicke())


def pruefen(S, ok, z):
    r = []; p = z["summe"]; nt = (len(TORE) - 1) * 3 * 2 * OFFEN + 5 * 4 * NISCHE[0] * math.sin(PI / 40); r.append(ok(nt >= p / 500, f"Ausgänge: {nt:.0f} m breite Tore für {p} Plätze (nötig {p / 500:.0f} m)"))
    stufe = lambda a, b, c: math.ceil(10 * a + 190 * b + (p - 20000) / 100 * c); soll = [stufe(1.2, .8, .4), stufe(.8, .4, .3), stufe(1.2, .6, .6)]; ist = WC["becken"]; r.append(ok(sum(ist) >= sum(soll) and all(a >= b for a, b in zip(ist, soll)), f"Toiletten: Damen {ist[0]}, Herren {ist[1]}, Urinale {ist[2]}; nötig {soll}; {len(WC['inseln'])} Blöcke unter der Tribüne"))
    r1 = S.TREPPE_R; r.append(ok(LADEN[0] - .65 - r1 >= 2.4, f"Umlauf zwischen Treppen und Läden {LADEN[0] - .65 - r1:.2f} m, sonst {LADEN[0] - .65 - S_KREIS - .4:.2f} m; Umläufe insgesamt {FASSADE - S_KREIS - 2.6:.1f} m tiefer"))
    for nr, l in enumerate(RAEUME):
        f = [k % 72 for _, _, a, n in l for k in range(a, a + n)]; r.append(ok(len(f) == len(set(f)) and not (nr == 0 and any(tor(k) is not None for k in f)), f"Umlauf {nr + 1}: {len(l)} Räume auf {len(f)} von 72 Feldern, keine Überschneidung"))
    y = (G + TOP) / 2; r.append(ok(NISCHE[0] + NISCHE[1] + .9 < y - 1.5, f"Stein bis {y - G:.1f} m, Glas darüber {TOP - y:.1f} m; Portalbogen {2 * NISCHE[0]:.1f} m breit, {NISCHE[0] + NISCHE[1] - G:.1f} m hoch"))
    return all(r)


def svg():
    """Die drei Umläufe als Pläne untereinander, Räume nach Art gefärbt."""
    R = FASSADE; H = 2 * R + 84; W = 2 * R + 96; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-W / 2:.0f} {-R - 48:.0f} {W:.0f} {3 * H + 12:.0f}" font-family="Helvetica,Arial,sans-serif"><title>Die drei Umläufe</title><rect x="{-W / 2:.0f}" y="{-R - 48:.0f}" width="{W:.0f}" height="{3 * H + 12:.0f}" fill="#f4f1ea"/>']
    hexe = lambda c: "#%02x%02x%02x" % tuple(round(v * 255) for v in FARBEN[c])
    for nr, (l, titel) in enumerate(zip(RAEUME, ("Unterer Umlauf, ebenerdig", "Mittlerer Umlauf, 17 m höher", "Oberer Umlauf, 34 m höher"))):
        c = nr * H; pt = lambda k, r: f"{r * math.cos(feld(k)):.1f},{c + r * math.sin(feld(k)):.1f}"; bogen = lambda a, b, r0, r1: " ".join([pt(a + (b - a) * i / 8, r1) for i in range(9)] + [pt(b - (b - a) * i / 8, r0) for i in range(9)])
        o.append(f'<circle cy="{c:.1f}" r="{R}" fill="#e2ddd0" stroke="#555" stroke-width="1"/><circle cy="{c:.1f}" r="{S_KREIS}" fill="#cfd8d2" stroke="#888" stroke-width=".5"/><text y="{c - 6:.1f}" font-size="11" font-weight="700" text-anchor="middle" fill="#222">{titel}</text>')
        for k in range(1, 72, 2): o.append(f'<polygon points="{bogen(k - .42, k + .42, 119.9, 124.9)}" fill="#c4552d"/>')
        for name, a, k, n in l:
            o.append(f'<polygon points="{bogen(k - .49, k + n - .51, 126.8, R)}" fill="{hexe("r_" + ART[a])}" stroke="#fff" stroke-width=".4"/>')
            if name and a != "wc": m = k + (n - 1) / 2; g = math.degrees(feld(m)) % 360; u = 90 < g < 270; o.append(f'<text transform="translate({pt(m, R + 2.5)}) rotate({g + 180 * u:.1f})" y="1.3" font-size="4" text-anchor="{"end" if u else "start"}" fill="#222">{name}</text>')
        if nr == 0:
            for t in TORE: o.append(f'<text x="{(R - 5) * math.cos(feld(t)):.1f}" y="{c + (R - 5) * math.sin(feld(t)) + 1.5:.1f}" font-size="4.6" font-weight="700" text-anchor="middle" fill="#222">{"Portal" if t == 0 else f"Tor {TORE.index(t) + 1}"}</text>')
            for k, f, u in WC["inseln"]: o.append(f'<polygon points="{bogen(k - .32, k + .32, INSELRADIUS[k][0], INSELRADIUS[k][1])}" fill="{hexe("r_wc")}"/>')
        for i, (g, n) in enumerate((*GRUPPEN, ("treppe", "Treppen"))): x, y = -72 + 82 * (i % 2), c + 6 + 9 * (i // 2); o.append(f'<rect x="{x}" y="{y:.1f}" width="5" height="5" fill="{"#c4552d" if g == "treppe" else hexe("r_" + g)}"/><text x="{x + 7}" y="{y + 4.4:.1f}" font-size="4.6" fill="#222">{n}</text>')
    return "\n".join(o + ["</svg>"])
