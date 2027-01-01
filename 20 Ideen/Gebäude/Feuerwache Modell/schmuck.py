"""Bauschmuck der Feuerwache: Girlanden, Löwenköpfe, Rosetten, Feuerwehrtrophäen, Ranken, Vasen, Figuren, Uhr.

Alle Stücke sitzen mit dem Rücken auf der Wandfläche d = 0 und stehen nach außen vor. Was sich wiederholt, ist ein Modul und kostet in der Datei nur einmal Platz.
"""
import math

from bauteile import bogen, dreh, kasten, modul, prisma, schrift, setze, stab

K, L, G = "kalkstein", "laub_stein", "gold"
T = 2 * math.pi


def blatt(f, u, y, l, b, w, d0=-.02, d1=.06):
    """Spitzes Blatt von (u, y) aus, Länge l, Breite b, Richtung w in Grad (0 = nach rechts)."""
    c, s = math.cos(math.radians(w)), math.sin(math.radians(w)); prisma(f, [(u + a * c - q * s, y + a * s + q * c) for a, q in ((0, -b * .18), (l * .45, -b * .5), (l, 0), (l * .45, b * .5), (0, b * .18))], d0, d1)


def scheibe_(f, u, y, r, d0, d1, n=12, ry=None): prisma(f, [(u + r * math.cos(T * i / n), y + (ry or r) * math.sin(T * i / n)) for i in range(n)], d0, d1)


def perle(f, u, y, r, h, d=.05, n=6): dreh(f, [(r * .4, y - h), (r, y), (r * .4, y + h)], u, d, n)


def girlande(u, y, b, tief, dick=.11, d=.06, f=L, n=7, zipfel=True):
    """Durchhängendes Gebinde zwischen zwei Haken, in der Mitte am dicksten, dazu Schleifen und hängende Enden."""
    for i in range(n): t = (i + .5) / n * 2 - 1; r = max(dick * (1.05 - .55 * t * t), b / n * .5); perle(f, u + t * b / 2, y - tief * (1 - t * t), r, r * 1.05, d, 5)
    for s in (-1, 1):
        x = u + s * b / 2; scheibe_(K, x, y, dick * .55, -.02, d + .05, 6); [blatt(K, x, y, dick * 1.7, dick, w, -.02, d) for w in (35, 145)]
        if zipfel: [perle(f, x, y - dick * (1.4 + 1.5 * i), dick * (.55 - .1 * i), dick * .8, d * .8, 5) for i in range(3)]


def rosette(u, y, r, d=0.0, f=K, mitte=G):
    scheibe_(f, u, y, r, d - .02, d + .03, 9); [blatt(L, u, y, r * .95, r * .66, 72 * i + 18, d + .02, d + .07) for i in range(5)]; scheibe_(mitte, u, y, r * .26, d + .02, d + .1, 7)


def loewe(u, y, g=1.0, d=0.0, ring=True):
    """Löwenkopf mit Mähne, im Maul ein Ring."""
    scheibe_(L, u, y, .32 * g, d - .02, d + .1 * g, 12); [blatt(L if i % 2 else K, u, y, (.5 if i % 2 else .42) * g, .3 * g, 360 * i / 12 + 15, d - .02, d + (.1 if i % 2 else .16) * g) for i in range(12)]
    dreh(K, [(.1 * g, y - .2 * g), (.2 * g, y - .1 * g), (.23 * g, y + .06 * g), (.15 * g, y + .2 * g)], u, d + .1 * g, 9, .8); kasten(K, u - .1 * g, u + .1 * g, y - .17 * g, y - .01 * g, d + .1 * g, d + .33 * g); kasten(K, u - .035 * g, u + .035 * g, y - .03 * g, y + .12 * g, d + .1 * g, d + .31 * g); kasten("bronze", u - .05 * g, u + .05 * g, y - .05 * g, y - .01 * g, d + .3 * g, d + .345 * g)
    for s in (-1, 1): scheibe_("bronze", u + s * .09 * g, y + .06 * g, .025 * g, d + .2 * g, d + .29 * g, 6); scheibe_(K, u + s * .2 * g, y + .2 * g, .07 * g, d, d + .17 * g, 7)
    if ring: q = [(u + .13 * g * math.cos(T * i / 8), y - .25 * g + .13 * g * math.sin(T * i / 8), d + .3 * g) for i in range(8)]; [stab(G, q[i], q[(i + 1) % 8], .035 * g) for i in range(8)]


def kreuz(u, y, r, d, f="rot", rand=G):
    """Malteserkreuz der Feuerwehr."""
    for i in range(4):
        w = T * i / 4; c, s = math.cos(w), math.sin(w); q = lambda a, b: (u + a * c - b * s, y + a * s + b * c)
        prisma(rand, [q(.1 * r, -.12 * r), q(r, -.55 * r), q(r, .55 * r), q(.1 * r, .12 * r)], d, d + .04); prisma(f, [q(.2 * r, -.1 * r), q(.9 * r, -.43 * r), q(.9 * r, .43 * r), q(.2 * r, .1 * r)], d + .03, d + .07)
    scheibe_(rand, u, y, .3 * r, d + .02, d + .11, 10); scheibe_(f, u, y, .2 * r, d + .1, d + .13, 8)


def ranke(u, y, g=1.0, s=1, d=0.0, f=K):
    """Akanthusranke, rund 1,2 × 1 m: ein Stängel, der sich nach oben einrollt, außen Blätter, innen eine Blüte. s = 1 läuft nach rechts, −1 nach links."""
    w = [math.radians(205 - 500 * i / 20) for i in range(21)]; R = [.5 * (1 - i / 20) + .1 for i in range(21)]; p = [(u, y + .02 * g)] + [(u + s * g * (.66 + q * math.cos(a)), y + g * (.5 + q * math.sin(a))) for a, q in zip(w, R)]
    for i, (a, b) in enumerate(zip(p, p[1:])): stab(f, (*a, d + .04), (*b, d + .04), .11 * g * (1.1 - i / 32), .12)
    for i in range(0, 15, 2): x, z = p[i]; c = math.degrees(math.atan2(z - y - .5 * g, x - u - s * .66 * g)); blatt(L, x, z, .3 * g * (1.15 - i / 26), .2 * g, c - s * 35, d - .02, d + .08)
    rosette(u + s * .66 * g, y + .5 * g, .2 * g, d + .02)


def trophaee(u, y, g=1.0, d=0.0):
    """Gehänge aus Feuerwehrgerät: Schleife, Helm, gekreuzte Äxte, Schlauchrolle, Strahlrohr. Höhe rund 2,2 m, y ist die Mitte."""
    Y = lambda v: y + v * g; X = lambda v: u + v * g
    [blatt(K, X(0), Y(1.02), .34 * g, .2 * g, w, d - .02, d + .07) for w in (20, 160, 245, 295)]; scheibe_(K, X(0), Y(1.02), .07 * g, d, d + .1, 7); stab(K, (X(0), Y(1.0), d + .03), (X(0), Y(-1.05), d + .03), .05 * g)
    for s in (-1, 1): stab(L, (X(-s * .36), Y(-.2), d + .08), (X(s * .32), Y(.52), d + .08), .055 * g); prisma(K, [(X(s * a), Y(b)) for a, b in ([(.2, .42), (.34, .3), (.44, .56), (.26, .62)] if s > 0 else [(.26, .62), (.44, .56), (.34, .3), (.2, .42)])], d + .05, d + .14)
    dreh(K, [(.31 * g, Y(.5)), (.27 * g, Y(.55)), (.22 * g, Y(.72)), (.1 * g, Y(.84)), (.04 * g, Y(.92))], X(0), d + .06, 10, .8); prisma(G, [(X(-.09), Y(.54)), (X(.09), Y(.54)), (X(.07), Y(.76)), (X(-.07), Y(.76))], d + .2 * g, d + .29 * g)
    for i in range(12): a, b = T * i / 12, T * (i + 1) / 12; prisma(K, [(X(.16 * math.cos(a)), Y(-.12 + .16 * math.sin(a))), (X(.31 * math.cos(a)), Y(-.12 + .31 * math.sin(a))), (X(.31 * math.cos(b)), Y(-.12 + .31 * math.sin(b))), (X(.16 * math.cos(b)), Y(-.12 + .16 * math.sin(b)))], d + .02, d + .15)
    scheibe_(G, X(0), Y(-.12), .07 * g, d + .02, d + .12, 7)
    for i in range(4): r = .17 - .03 * i; perle(L, X(0), Y(-.58 - .17 * i), r * g, r * g * .8, d + .05, 6); [blatt(L, X(0), Y(-.55 - .17 * i), .25 * g * (1 - .18 * i), .13 * g, w, d - .02, d + .05) for w in (200, 340)]


def module():
    with modul("Friesgirlande"): girlande(0, .2, 1.35, .24, .085, .05, n=7, zipfel=False)
    with modul("Girlande"): girlande(0, 0, 1.5, .42, .13, .07, n=8)
    with modul("Rosette"): rosette(0, 0, .2)
    with modul("Löwe"): loewe(0, 0)
    with modul("Trophäe"): trophaee(0, 0)
    with modul("Mäander"):                     # Laufender Hund, 1 m lang, 0,3 m hoch
        for i in range(2): x = -.5 + .5 * i; kasten(L, x + .03, x + .09, .06, .24, 0, .03); kasten(L, x + .09, x + .43, .19, .24, 0, .03); kasten(L, x + .37, x + .43, .06, .19, 0, .03); kasten(L, x + .17, x + .37, .06, .11, 0, .03); kasten(L, x + .17, x + .22, .11, .15, 0, .03)
    with modul("Zwickel"):                     # Schild zwischen zwei Torbögen: Malteserkreuz im Steinring, darunter Blattwerk
        scheibe_(K, 0, 0, .46, -.02, .1, 16); scheibe_(L, 0, 0, .37, .09, .12, 16); kreuz(0, 0, .3, .12); [blatt(L, 0, -.42, .5, .2, w, -.02, .09) for w in (250, 270, 290)]; [blatt(L, s * .3, -.36, .4, .16, 270 + s * 12, -.02, .07) for s in (-1, 1)]; [blatt(K, 0, .42, .3, .16, w, -.02, .1) for w in (60, 90, 120)]
    with modul("Vase"): dreh(K, [(.17, 0), (.17, .1), (.07, .2), (.1, .28), (.27, .5), (.3, .72), (.2, .8), (.27, .92), (.27, .98)], n=10); dreh("kupfer", [(.18, .98), (.2, 1.1), (.07, 1.3), (.1, 1.4), (.01, 1.62)], n=8); [dreh(K, [(.03, .55), (.07, .66), (.03, .8)], s * .32, 0, 5) for s in (-1, 1)]
    with modul("Firstkamm"):                   # Palmetten aus Kupfer auf der Dachkante, 1 m
        kasten("kupfer", -.5, .5, 0, .08, -.03, .03); [blatt("kupfer", 0, .05, l, .15, w, -.025, .025) for l, w in ((.6, 90), (.46, 58), (.46, 122), (.3, 25), (.3, 155))]; stab("kupfer", (-.5, .05, 0), (-.5, .36, 0), .05); dreh(G, [(.02, .34), (.06, .41), (.02, .48)], -.5, 0, 6)
    with modul("Uhr"):
        scheibe_(K, 0, 0, 1.3, -.02, .12, 24); scheibe_(L, 0, 0, 1.12, .1, .2, 24); scheibe_("licht", 0, 0, .98, .18, .23, 24)
        for i in range(12): w = T * i / 12; c, s = math.cos(w), math.sin(w); stab("eisen", (.74 * c, .74 * s, .24), (.91 * c, .91 * s, .24), .09 if i % 3 == 0 else .05, .03)
        stab("eisen", (.06, -.12, .27), (-.28, .46, .27), .08, .03); stab("eisen", (-.1, -.1, .28), (.6, .56, .28), .055, .03); scheibe_(G, 0, 0, .09, .22, .32, 8)
        for i in range(16): w = T * i / 16; scheibe_(K, 1.21 * math.cos(w), 1.21 * math.sin(w), .06, .1, .19, 6)
        girlande(0, -1.28, 1.9, .3, .14, .1, n=9)
    with modul("Figur"):                       # Feuerwehrmann mit Strahlrohr, 2,5 m, aus Stein
        kasten(K, -.42, .42, 0, .18, -.36, .36)
        for s in (-1, 1): dreh(K, [(.15, .18), (.12, .5), (.16, 1.0)], s * .15, .02 + .06 * s, 8)
        dreh(K, [(.38, .78), (.3, 1.25), (.27, 1.4), (.35, 1.75), (.3, 1.98), (.1, 2.06)], 0, 0, 11, .72); dreh(G, [(.3, 1.3), (.3, 1.38)], 0, 0, 11, .76); dreh(K, [(.09, 2.02), (.15, 2.14), (.14, 2.32), (.05, 2.4)], 0, .03, 9); dreh(K, [(.24, 2.28), (.17, 2.33), (.15, 2.48), (.04, 2.6)], 0, .0, 10)
        stab(K, (.33, 1.9, .02), (.42, 1.45, .12), .15); stab(K, (.42, 1.45, .12), (.16, 1.38, .36), .13); stab(K, (-.33, 1.9, .02), (-.46, 1.45, .08), .15); stab(K, (-.46, 1.45, .08), (-.1, 1.34, .36), .13); stab(G, (-.42, 1.02, .4), (.34, 1.62, .4), .08); dreh(K, [(.22, .18), (.24, .3), (.22, .42)], -.3, .28, 10)
    with modul("Adler"):                       # breitet die Flügel über dem Giebel aus, 4 m
        dreh("bronze", [(.5, 0), (.5, .2), (.3, .3)], 0, 0, 10); dreh("bronze", [(.12, .25), (.3, .6), (.32, 1.0), (.17, 1.35), (.16, 1.5), (.14, 1.62), (.04, 1.72)], 0, 0, 10, .85); stab(G, (0, 1.55, .1), (0, 1.48, .32), .09)
        for s in (-1, 1):
            stab("bronze", (s * .15, 1.15, -.05), (s * 1.0, 1.62, -.1), .24, .18); stab("bronze", (s * .95, 1.62, -.1), (s * 1.95, 1.42, -.12), .18, .14)
            for i in range(9): x = .3 + i * .2; h = 1.25 + (.38 * min(1, x / 1.0) if x < 1.05 else .38 - .2 * (x - 1.0)); blatt("bronze", s * x, h, .85 + .035 * i, .24, 270 + s * (8 + 5 * i), -.14 + .01 * (i % 2), -.06 + .01 * (i % 2))


def fries(a, b, y, hoch, d=.08):
    """Gebinde und Rosetten im Wechsel auf dem Fries unter dem Gesims."""
    g = min(1.0, hoch / .49); n = max(1, round((b - a) / (1.85 * g))); t = (b - a) / n
    for i in range(n): setze("Friesgirlande", a + (i + .5) * t, y + hoch * .36, d, sx=g)
    for i in range(1, n): setze("Rosette", a + i * t, y + hoch * .5, d, sx=g * .8)


def maeander(a, b, y, d):
    n = max(1, round(b - a)); [setze("Mäander", a + (i + .5) * (b - a) / n, y, d, sx=min(1.0, (b - a) / n)) for i in range(n)]
