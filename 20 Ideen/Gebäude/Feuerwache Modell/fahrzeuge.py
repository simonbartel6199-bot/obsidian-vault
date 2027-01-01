"""Der Fuhrpark: jedes Fahrzeug einzeln nach Foto und Datenblatt, dazu die zehn Abrollbehälter.

Fahrzeuge schauen nach +d, der Ursprung liegt in ihrer Mitte am Boden, rechts ist +u. Maße, Radstand und Überhang vorn stehen in raeume.FLOTTE.
"""
import math
from bauteile import kasten, prisma, dreh, stab, stumpf, modul, koerper, schrift, lage
from einrichtung import laengs, laengs_x, leiter
from raeume import FLOTTE, ABROLL

ROT, ORANGE, WEISS, GELB, NEON, ALU, DUNKEL, SCHWARZ = "fahrzeug_rot", "fahrzeug_orange", "fahrzeug_weiss", "fahrzeug_gelb", "warngelb", "alu", "alu_dunkel", "schwarz"
SEITEN = (-1, 1)


# ---------------------------------------------------------------- Teile
def kreis(y, d, r, n=14, von=0.0, bis=2 * math.pi): voll = bis - von > 6.28; m = n if voll else n + 1; return [(y + r * math.sin(von + (bis - von) * i / n), d + r * math.cos(von + (bis - von) * i / n)) for i in range(m)]


def flach(f, k, punkte, dick=.012, seiten=SEITEN):
    """Fläche auf beiden Seitenwänden; Punkte als (d, y), konvex, k = halbe Breite."""
    for s in seiten: a, b = sorted((s * (k - .005), s * (k + dick))); laengs(f, [(y, d) for d, y in punkte], a, b)


def band(f, k, d0, d1, y0, y1, dick=.012, seiten=SEITEN): flach(f, k, [(d0, y0), (d1, y0), (d1, y1), (d0, y1)], dick, seiten)


def wort(f, text, k, d, y, h, seiten=SEITEN):
    """Schrift auf den Seitenwänden, mittig um d."""
    for s in seiten:
        with lage(s * k, d, 90 * s): schrift(f, text, 0, y, h, .012, .28, .15)


def rad(k, d, r=.5, b=.3, felge="felge", kot=None, zwilling=False):
    """Räder links und rechts mit dunklem Radhaus; kot = Farbe des Radlaufs."""
    for s in SEITEN:
        for x0, x1, q, f in ((k - b * (1.9 if zwilling else 1), k + .03, r, "reifen"), (k, k + .045, r * .56, felge), (k, k + .06, r * .2, SCHWARZ)): a, e = sorted((s * x0, s * x1)); laengs(f, kreis(r, d, q), a, e)
        a, e = sorted((s * (k - .3), s * (k + .006))); laengs(SCHWARZ, kreis(r, d, r + .13, 12, 0, math.pi), a, e)
        if kot:
            for i in range(8):
                w = [math.pi * j / 8 for j in (i, i + 1)]; p = [(r + q * math.sin(t), d + q * math.cos(t)) for q, t in ((r + .11, w[0]), (r + .24, w[0]), (r + .24, w[1]), (r + .11, w[1]))]; a, e = sorted((s * (k - .1), s * (k + .04))); laengs(kot, p, a, e)


def rahmen(e, v, h=.85): kasten(SCHWARZ, -.45, .45, h - .32, h, e, v)
def balken(y, d, b, tief=.28, hoch=.16): kasten("blaulicht", -b, b, y, y + hoch, d - tief, d); kasten(SCHWARZ, -b * .35, b * .35, y, y + hoch + .005, d - tief - .01, d + .01)


def rundum(u, y, d, r=.11, h=.24): dreh("blaulicht", [(r, y), (r, y + h * .8), (r * .6, y + h)], u, d, 9)


def spiegel(k, y, d):
    for s in SEITEN: kasten(SCHWARZ, s * (k + .07), s * (k + .22), y - .38, y + .22, d - .1, d); kasten(SCHWARZ, s * (k - .01), s * (k + .1), y + .12, y + .17, d - .08, d - .03)


def winkerstreifen(e, k, y0, y1, a=ROT, b=NEON, n=5):
    """Warnschraffur am Heck: schräge Streifen, zur Mitte ansteigend."""
    kasten(a, -k, k, y0, y1, e - .012, e + .01); t = k / n; h = y1 - y0
    for s in SEITEN:
        for i in range(n):
            u = t * i; p = [(s * u, y1), (s * (u + t * .5), y1), (s * min(k, u + t * .5 + h * .6), y0), (s * min(k, u + h * .6), y0)]
            if u + h * .6 < k: prisma(b, p if s < 0 else p[::-1], e - .024, e - .01)


def rollo(k, a, b, y0, y1, f=ALU, rand=ALU, seiten=SEITEN):
    band(rand, k, a, b, y0, y1, .01, seiten); dunkel = {ALU: DUNKEL, WEISS: ALU, SCHWARZ: "stahl_grau"}.get(f, SCHWARZ); band(f, k, a + .05, b - .05, y0 + .05, y1 - .05, .016, seiten); n = max(3, round((y1 - y0) / .22))
    for i in range(1, n): y = y0 + (y1 - y0) * i / n; band(dunkel, k, a + .05, b - .05, y - .008, y + .008, .02, seiten)


def dachleiter(e, v, y, u=-.55): leiter(ALU, (y + .12, e), (y + .12, v), .45, max(6, round((v - e) / .45))) if u == 0 else [stab(ALU, (u + s * .22, y + .12, e), (u + s * .22, y + .12, v), .07, .1) for s in SEITEN] + [kasten(ALU, u - .22, u + .22, y + .1, y + .14, d - .02, d + .02) for d in (e + (v - e) * (i + .5) / 9 for i in range(9))]


def haspel(e, r=.42):
    """Schlauchhaspel am Heck; e = hinterster Punkt."""
    for s in SEITEN: laengs_x(ROT, .95, e + r, r, s * .5, s * .46, 14); laengs_x("reifen", .95, e + r, r * .55, s * .56, s * .5, 12); stab(ALU, (s * .42, .62, e + r), (s * .42, .62, e + r * 2 + .25), .06)
    laengs_x("schlauch", .95, e + r, r * .72, -.45, .45, 12)


def fahrerhaus(v, b, h, tief, lack=ROT, boden=.5, stoss=WEISS, grill=(.98, 1.5), grillf=SCHWARZ, mann=0.0, text=None, textf=WEISS, texty=None, kunst="man", dach=None, fenster=None):
    """Frontlenker. tief = Länge bis zur Rückwand, mann = Länge der Mannschaftskabine darin; kunst = Marke, bestimmt Front und Scheinwerfer."""
    k = b / 2 - .02; g = {"man": (1.62, .20), "scania": (1.68, .26), "atego": (1.5, .24), "arocs": (1.78, .20), "iveco": (1.55, .22)}[kunst]; u, neig = g; hinten = v - tief
    laengs(lack, [(boden + .38, v - .02), (u, v), (h - .28, v - neig), (h - .03, v - neig - .28), (h, v - neig - .6), (h, hinten), (boden + .38, hinten)], -k, k)
    if dach: laengs(dach, [(h - .26, v - neig + .012), (h - .02, v - neig - .27), (h + .012, v - neig - .6), (h + .012, v - 1.3), (h - .2, v - 1.3)], -k - .004, k + .004)
    kasten(stoss, -k - .01, k + .01, boden, boden + .4, v - .35, v + .05); laengs(stoss, [(boden, v - .35), (boden + .38, v - .35), (boden + .38, v - .78), (boden + .25, v - .78)], -k, k); kasten(SCHWARZ, -.35, .35, boden + .03, boden + .18, v, v + .06); kasten(WEISS, -.26, .26, boden + .22, boden + .33, v + .05, v + .065)
    kasten(grillf, -k * .68, k * .68, grill[0], grill[1], v - .05, v + .035)
    for i in range(3): y = grill[0] + (grill[1] - grill[0]) * (i + .6) / 3.4; kasten("stahl_grau" if kunst != "arocs" else ROT, -k * .62, k * .62, y, y + .025, v, v + .045)
    if kunst in ("atego", "arocs"): laengs_z_(ALU, 0, sum(grill) / 2, .15, v + .03, v + .06)
    yl = boden + .2 if kunst in ("man", "atego", "arocs") else boden + .46
    for s in SEITEN: kasten("scheibenlicht", s * (k - .5), s * (k - .1), yl, yl + .2, v, v + .062); kasten("fahrzeug_gelb", s * (k - .1), s * (k - .02), yl + .03, yl + .15, v, v + .058)
    o = h - .36; laengs("scheibe", [(u + .06, v + .012), (u + .06, v - .06), (o, v - neig - .04), (o, v - neig * .93 + .02)], -k + .1, k - .1); kasten(SCHWARZ, -k + .02, k - .02, h - .34, h - .24, v - neig - .1, v - neig + .05)
    for s in (-.45, .35): stab(SCHWARZ, (s, u + .1, v + .01), (s + .5, u + .2, v - .005), .025)
    tuer = tief - mann; unten = 1.55 if kunst != "atego" else 1.45; flach("scheibe", k, [(v - .36, unten), (v - .5 - neig * .4, o), (v - tuer + .28, o), (v - tuer + .28, unten)]); band(SCHWARZ, k, v - tuer + .12, v - tuer + .135, boden + .45, h - .2); band(SCHWARZ, k, v - tuer + .3, v - tuer + .5, 1.35, 1.4, .025)
    if mann:
        a, e_ = hinten + .12, v - tuer - .05; band(SCHWARZ, k, a - .015, a, boden + .45, h - .2); kasten(lack, -k, k, boden + .05, boden + .4, hinten, v - 2.1); m = (a + e_) / 2
        if fenster != "zu": band("scheibe", k, a + .1, m - .06, 1.5, h - .45); band("scheibe", k, m + .06, e_ - .05, 1.5, h - .45); band(SCHWARZ, k, m - .01, m + .01, boden + .45, h - .2)
    spiegel(k, 2.15 if h > 2.7 else 1.95, v - .12)
    if text: schrift(textf, text, 0, texty or grill[1] + .06, min(.15, 1.75 / len(text)), v + .015, .28, .16)


def laengs_z_(f, u, y, r, d0, d1, n=12): prisma(f, [(u + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], d0, d1)


def kastenwagen(v, b, h, bis, lack=ROT, stoss=WEISS, kunst="crafter", hoch=True, boden=.32):
    """Transporter: kurze Haube, schräge Scheibe; bis = Ende der Karosserie."""
    k = b / 2 - .02; nase = {"crafter": 1.12, "sprinter": 1.06, "daily": 1.14}[kunst]; y = nase; w = v - .78
    laengs(lack, [(boden + .1, v - .02), (y - .22, v - .03), (y, v - .2), (y + .2, w - .05), (boden + .1, w - .05)], -k + .04, k - .04)
    laengs(lack, [(boden + .1, w), (y + .2, w), (h - .32, w - .78), (h - .08, w - 1.12), (h, w - 1.6), (h, bis + .12), (h - .15, bis), (boden + .1, bis)], -k, k)
    kasten(stoss, -k + .02, k - .02, boden - .04, boden + .36, v - .5, v + .01); kasten(stoss, -k + .003, k - .003, boden, boden + .34, v - .62, v - .1)
    kasten(SCHWARZ, -.55, .55, y - .33, y - .16, v - .06, v + .0); kasten(SCHWARZ, -.5, .5, boden + .05, boden + .2, v - .05, v + .018); kasten(ALU, -.1, .1, y - .31, y - .18, v - .05, v + .012)
    for s in SEITEN: laengs("scheibenlicht", [(y - .3, v - .03), (y - .12, v - .12), (y - .1, v - .42), (y - .26, v - .4)], *sorted((s * (k - .36), s * (k - .03))))
    laengs("scheibe", [(y + .27, w - .03), (y + .25, w - .12), (h - .4, w - .8), (h - .36, w - .69)], -k + .09, k - .09)
    flach("scheibe", k, [(w - .3, y + .22), (w - .82, h - .62 if hoch else h - .42), (w - 1.32, h - .62 if hoch else h - .42), (w - 1.32, y + .22)]); band(SCHWARZ, k, w - 1.42, w - 1.405, boden + .1, h - .4)
    for s in SEITEN: kasten(SCHWARZ, s * (k + .03), s * (k + .2), y + .25, y + .55, w - .42, w - .3)
    return w - 1.45


def koffer(k, e, v, y0, y1, lack=ROT, rand=ALU):
    kasten(lack, -k, k, y0, y1, e, v)
    if rand:
        for s in SEITEN:
            for y in (y0, y1 - .05): kasten(rand, s * (k - .03), s * (k + .015), y, y + .05, e, v)
            for d in (e, v - .05): kasten(rand, s * (k - .03), s * (k + .015), y0, y1, d, d + .05)
            kasten(rand, s * (k - .05), s * (k + .0), y0, y1, e - .01, e + .02)


def geraetehaus(k, e, v, y0, y1, teile, lack=ROT, rollof=ALU, unten=None, leiter_=True, heck=True):
    """Aufbau mit Rollläden: teile = [(Länge vom vorderen Ende, Breite, Unterkante)]; unten = Farbe der Schürze."""
    kasten(lack, -k, k, y0, y1, e, v); kasten(ALU, -k + .05, k - .05, y1, y1 + .05, e + .05, v - .05)
    for s in SEITEN: kasten(ALU, s * (k - .1), s * (k - .04), y1 + .05, y1 + .12, e + .05, v - .05)
    for a, b, y in teile: rollo(k, v - a - b, v - a, y, y1 - .24, rollof)
    if unten: band(unten, k, e, v, y0, y0 + .12)
    if heck: kasten(ALU, -.62, .62, y0 + .15, y1 - .28, e - .015, e + .01); [kasten(DUNKEL, -.58, .58, y, y + .015, e - .02, e) for y in [y0 + .15 + .22 * i for i in range(1, int((y1 - y0 - .5) / .22) + 1)]]; [kasten(WEISS if i % 2 else ROT, s * .7, s * (k - .05), y0 + .15 + i * .3, y0 + .45 + i * .3, e - .015, e + .01) for s in SEITEN for i in range(4)]
    for s in SEITEN: kasten("blaulicht", s * (k - .32), s * (k - .1), y1 + .02, y1 + .15, e + .08, e + .22)


def unimog(v, e, h, doppel=False, lack=ROT, text=None, textf=WEISS):
    """Unimog U 5023: kurze Haube, große Räder, Luftansaugung am Dachpfosten."""
    k = 1.14; kasten(WEISS, -1.2, 1.2, .82, 1.12, v - .22, v); [kasten("scheibenlicht", s * .78, s * 1.08, .88, 1.06, v - .02, v + .012) for s in SEITEN]
    laengs(lack, [(1.1, v - .2), (1.55, v - .22), (1.82, v - .5), (1.95, v - 1.15), (1.1, v - 1.15)], -.98, .98); kasten(SCHWARZ, -.7, .7, 1.2, 1.5, v - .23, v - .185); [kasten(lack, -.66, .66, y, y + .05, v - .2, v - .17) for y in (1.28, 1.4)]; laengs_z_(ALU, 0, 1.36, .15, v - .2, v - .155); kasten(SCHWARZ, -.8, .8, .62, .82, v - .5, v - .15)
    hinten = v - (3.3 if doppel else 2.55); laengs(lack, [(1.0, v - 1.1), (1.95, v - 1.1), (h - .2, v - 1.5), (h, v - 1.75), (h, hinten), (1.0, hinten)], -k, k); laengs("scheibe", [(2.0, v - 1.1), (2.0, v - 1.2), (h - .24, v - 1.5), (h - .24, v - 1.43)], -k + .1, k - .1)
    flach("scheibe", k, [(v - 1.35, 1.85), (v - 1.62, h - .3), (v - 2.35, h - .3), (v - 2.35, 1.85)])
    if doppel: band("scheibe", k, hinten + .12, v - 2.52, 1.85, h - .3); band(SCHWARZ, k, v - 2.45, v - 2.43, 1.05, h - .15)
    stab(SCHWARZ, (k + .06, 1.75, v - 1.05), (k + .06, h + .05, v - 1.45), .13); kasten(SCHWARZ, k - .02, k + .15, h - .02, h + .16, v - 1.55, v - 1.32); spiegel(k, 2.25, v - 1.2)
    for s in SEITEN: rundum(s * .72, h, v - 1.85, .12, .28); kasten(SCHWARZ, s * .2, s * .5, h, h + .12, v - 1.8, v - 1.65)
    kasten(SCHWARZ, -.5, .5, .85, 1.12, e, hinten + .1)
    if text: schrift(textf, text, 0, 1.58, .13, v - .2, .28, .16)
    return hinten


def sitzgrenze(l): return l / 2, -l / 2
def kopf(name): l, b, h, q, vorn = FLOTTE[name][:5]; v = l / 2; return v, -v, b, h, v - vorn, v - vorn - q      # vorn, hinten, Breite, Höhe, Vorderachse, Hinterachse


# ---------------------------------------------------------------- Haupthalle
def elw_schaefer():
    v, e, b, h, a1, a2 = kopf("ELW 1 Schäfer"); k = b / 2 - .02; o = h - .17; kastenwagen(v, b, o, e); [rad(k - .02, d, .36, .24) for d in (a1, a2)]
    flach(WEISS, k, [(e + .05, .95), (v - 1.0, .95), (v - 1.0, 1.15), (e + .05, 1.15)]); flach(WEISS, k, [(e + .03, .98), (e + .35, .55), (e + .65, .55), (e + .33, .98)]); band("scheibe", k, e + .35, v - 2.35, 1.35, 2.1); band(WEISS, k, e + .3, v - 1.9, 2.18, 2.45, .01); wort(ROT, "FEUERWEHR", k + .004, e + 1.3, 2.23, .17); wort(WEISS, "112", k + .004, e + 1.25, .6, .2); band(WEISS, k, a2 + .5, a1 - .5, .38, .48)
    balken(o - .02, v - 1.95, .82); balken(o, e + .45, .7, .2, .13); winkerstreifen(e, k - .08, .45, 1.1); kasten("scheibe", -.75, .75, 1.35, 2.05, e - .01, e + .02); kasten(ALU, k - .2, k + .0, o - .06, o + .04, e + .3, v - 2.3)


def hlf_wiss():
    v, e, b, h, a1, a2 = kopf("HLF 20 WISS"); k = b / 2; o = h - .2; kab = 3.35; fahrerhaus(v, b, o - .1, kab, mann=1.45, kunst="man", text="FEUERWEHR"); ende = e + .92; rahmen(ende, v - 1); [rad(k - .06, a1, .5, .3, kot=WEISS), rad(k - .06, a2, .5, .3, zwilling=True, kot=WEISS)]
    geraetehaus(k, ende, v - kab - .03, .62, o, [(.06, 1.75, .98), (1.87, 1.32, .98), (3.25, 1.6, .98)], unten=None); m = v - kab + .35
    for p in ([(m + .5, 1.2), (m + .9, 1.35), (m + .6, 2.3), (m + .25, 2.1)], [(m + .05, .95), (m + .4, 1.0), (m + .55, 1.35), (m + .3, 1.45)], [(m + .2, 2.1), (m + .85, 2.25), (m + .7, 2.65), (m + .35, 2.6)], [(m + .55, 1.75), (m + 1.05, 1.95), (m + 1.0, 2.1), (m + .5, 1.95)]): flach(WEISS, k, p, .016)
    wort(WEISS, "112", k, 0.2, .72, .2); balken(o - .1, v - .55, 1.0); dachleiter(ende + .3, v - kab - .5, o); dachleiter(ende + .3, v - kab - .5, o, .5); haspel(e)


def ptlf():
    v, e, b, h, a1, a2 = kopf("PTLF 4000"); k = b / 2; o = h - .37; kab = 2.15; fahrerhaus(v, b, o + .02, kab, kunst="scania", stoss=SCHWARZ, grill=(1.02, 1.3)); schrift(ALU, "SCANIA", 0, 1.38, .13, v + .015, .28, .16); rahmen(e + .1, v - 1); rad(k - .06, a1, .52, .31, kot=SCHWARZ); rad(k - .06, a2, .52, .31, kot=WEISS, zwilling=True)
    geraetehaus(k, e, v - kab - .06, .6, o, [(.35, 1.75, 1.3), (4.35, 1.05, 1.3)]); wort(WEISS, "FEUERWEHR", k, v - kab - 3.2, 2.3, .22); wort(WEISS, "112", k, v - kab - 3.2, 1.95, .2); band(SCHWARZ, k, v - kab - 1.0, v - kab - .5, .75, 1.05); balken(o + .02, v - .6, 1.0); dachleiter(e + .5, v - kab - .6, o, .6)
    dreh(SCHWARZ, [(.2, o + .05), (.2, o + .2), (.1, o + .25)], 0, 1.0, 9); stab(ROT, (0, o + .22, .9), (0, o + .3, 1.75), .13); band(WEISS, k, e, v - kab - .06, 1.2, 1.25)


def korb(d0, d1, y, k, f=ALU, warn=False):
    kasten(f, -k, k, y, y + .07, d0, d1)
    for z in (d0, d1 - .05): [kasten(f, -k, k, y + q, y + q + .05, z, z + .05) for q in (.5, 1.0)]
    for s in SEITEN: [kasten(f, s * (k - .05), s * k, y + q, y + q + .05, d0, d1) for q in (.5, 1.0)]; [kasten(f, s * (k - .05), s * k, y, y + 1.05, z, z + .05) for z in (d0, d1 - .05)]
    if warn:
        for s in SEITEN:
            kasten(ROT, s * .12, s * k, y + .05, y + 1.0, d1, d1 + .03)
            for i in range(3): u = .15 + i * .28; p = [(s * u, y + .1 + .0), (s * min(k, u + .16), y + .1), (s * min(k, u + .45), y + .95), (s * min(k, u + .29), y + .95)]; prisma(NEON, p if s > 0 else p[::-1], d1 + .03, d1 + .045)


def drehleiter(name, scania):
    v, e, b, h, a1, a2 = kopf(name); k = b / 2; vf = a1 + (1.5 if scania else 1.3); hk = 2.55 if scania else 2.75; tief = 2.1 if scania else 2.6; leit = SCHWARZ if scania else ALU
    if scania: fahrerhaus(vf, b, hk, tief, kunst="scania", boden=.38, grill=(.85, 1.12), text="FEUERWEHR", textf=NEON, texty=1.3)
    else: fahrerhaus(vf, b, hk, tief, kunst="atego", grill=(.92, 1.3), mann=.75, text="FEUERWEHR")
    rahmen(e + .1, vf - 1); [rad(k - .06, d, .5, .3, kot=WEISS, zwilling=d == a2) for d in (a1, a2)]; kasten(ROT, -k, k, .55, 1.3, e + .06, vf - tief - .06); kasten(ALU, -k + .02, k - .02, 1.3, 1.35, e + .06, vf - tief - .06)
    for a, z in ((a2 + .8, a2 + 1.9), (a2 + 2.0, vf - tief - .7), (e + .2, a2 - .8)): rollo(k, a, z, .66, 1.24, SCHWARZ if scania else ALU)
    band(NEON if scania else WEISS, k, e + .06, vf - tief - .06, 1.27, 1.33); winkerstreifen(e + .06, k - .05, .6, 1.25)
    kasten(ROT, -k + .05, k - .05, 1.35, 2.35, vf - tief - .62, vf - tief - .1); flach(NEON if scania else WEISS, k - .05, [(vf - tief - .6, 1.4), (vf - tief - .45, 1.4), (vf - tief - .12, 2.3), (vf - tief - .27, 2.3)])
    dreh(ROT, [(1.0, 1.35), (1.0, 1.55), (.7, 1.7), (.7, 2.0)], 0, a2 + .35, 14); [prisma(ROT, [(s * .62 - .06, 1.6), (s * .62 + .06, 1.6), (s * .62 + .06, 2.75), (s * .62 - .06, 2.75)], a2 - .45, a2 + .6) for s in SEITEN]; stab(ALU, (.4, 1.7, a2 + .8), (.4, 2.5, a2 + 2.0), .12); stab(ALU, (-.4, 1.7, a2 + .8), (-.4, 2.5, a2 + 2.0), .12)
    kasten(SCHWARZ, -1.15, -.72, 1.75, 2.6, a2 - .2, a2 + .75); kasten("scheibe", -1.17, -.9, 2.1, 2.55, a2 + .1, a2 + .77)                         # Bedienstand
    vorn = v - 1.15 if scania else v - .95
    for i in range(4):
        w = .98 - .13 * i; y0, y1 = 2.3 + .09 * i, 2.72 + .05 * i; [leiter(leit, (y0, e + .15 + .25 * i), (y1, vorn), w, 20)]
        for s in SEITEN: stab(leit, (s * w / 2, y0 + .32, e + .3 + .25 * i), (s * w / 2, y1 + .2, vorn - .1), .05); [stab(leit, (s * w / 2, y0 + (y1 - y0) * t, e + .15 + (vorn - e) * t), (s * w / 2, y0 + .31 + (y1 + .2 - y0 - .32) * (t + .04), e + .25 + (vorn - e) * (t + .05)), .035) for t in [j / 8 for j in range(8)] if i == 0]
    for s in SEITEN: stab(NEON, (s * .53, 2.66, e + .4), (s * .53, 2.99, vorn - .3), .04, .1)
    wort(WEISS, "112", .53, a2 + 1.5, 2.42, .2); kasten(ROT, -.6, .6, 1.9, 2.5, e, e + .35)
    if scania: korb(v - 1.05, v - .05, 2.02, 1.05, SCHWARZ, True)
    else: korb(v - .9, v, 2.0, 1.0, ALU); kasten(WEISS, -.95, .95, 2.05, 2.5, v - .03, v + .0); kasten(ROT, -.95, .95, 2.2, 2.35, v - .01, v + .01)
    for s in SEITEN: rundum(s * .95, hk, vf - .8, .1, .2); kasten("blaulicht", s * (k - .25), s * (k - .08), 1.35, 1.5, e + .1, e + .25)


def elw_was():
    v, e, b, h, a1, a2 = kopf("ELW 1 WAS"); k = b / 2; kastenwagen(v, 2.02, 2.45, v - 2.35, kunst="sprinter"); [rad(.99, a1, .36, .24), rad(k - .05, a2, .36, .24, zwilling=True)]; o = h - .2; koffer(k, e, v - 2.3, .5, o, ROT); kasten(WEISS, -k, k, .5, .58, e, v - 2.3)
    laengs(ROT, [(2.3, v - 2.35), (o - .03, v - 2.35), (o - .03, v - 2.2), (2.4, v - 1.75), (2.3, v - 1.75)], -1.0, 1.0); kasten("blaulicht", -1.0, 1.0, o - .32, o - .06, v - 2.3, v - 2.14)
    band(GELB, k, e + .05, v - 2.35, 1.12, 1.35); flach(GELB, k, [(e + .05, 1.5), (e + .3, 1.5), (e + 1.05, 2.6), (e + .8, 2.6)]); flach(GELB, k, [(v - 3.3, .62), (v - 2.95, .62), (v - 2.45, 1.12), (v - 2.8, 1.12)]); band("scheibe", k, e + 1.3, e + 2.1, 1.65, 2.35); band("scheibe", k, v - 3.35, v - 2.75, 1.6, 2.5); band(ALU, k, v - 3.5, v - 3.47, .6, 2.6); band(ALU, k, v - 2.66, v - 2.63, .6, 2.6); band(GELB, 1.0, v - 2.3, v - .95, .92, 1.08); wort(WEISS, "FEUERWEHR", k, e + 2.6, 2.58, .15)
    winkerstreifen(e, k - .06, .62, 1.5, ROT, GELB); kasten("blaulicht", -k + .1, k - .1, o - .2, o - .06, e - .01, e + .03); stab(ALU, (.6, o, e + .8), (.6, h, e + .8), .07); rundum(-.6, o, e + .6, .1, .18); kasten(WEISS, k - .0, k + .1, o - .12, o, e + .4, v - 2.5)


def hlf_varus():
    v, e, b, h, a1, a2 = kopf("HLF 20 VARUS"); k = b / 2; o = h - .25; kab = 3.1; L = ORANGE; fahrerhaus(v, b, o - .18, kab, L, mann=1.35, kunst="atego", grill=(.95, 1.35), text="FEUERWEHR"); ende = e + .88; rahmen(ende, v - 1); [rad(k - .06, d, .48, .29, kot=WEISS, zwilling=d == a2) for d in (a1, a2)]
    geraetehaus(k, ende, v - kab - .03, .6, o, [(.06, 1.55, .8), (1.68, 1.35, 1.12), (3.1, 1.25, .95)], L); wort(WEISS, "112", k, v - 2.85, 1.2, .24); flach(WEISS, k, [(v - 2.95, .62), (v - 2.75, .62), (v - 2.3, .95), (v - 2.5, .95)]); flach(WEISS, k, [(v - 2.6, .62), (v - 2.4, .62), (v - 1.95, .95), (v - 2.15, .95)]); wort(WEISS, "FEUERWEHR", k, ende + 1.5, o - .2, .13)
    balken(o - .18, v - .5, .95); dachleiter(ende + .2, v - kab - .2, o); dachleiter(ende + .2, v - kab - .2, o, .5); haspel(e, .4)


def rw_kran():
    v, e, b, h, a1, a2 = kopf("RW-K"); k = b / 2; o = h - .28; kab = 2.2; fahrerhaus(v, b, o - .03, kab, kunst="man"); ende = e + 1.15; rahmen(e + .25, v - 1); rad(k - .06, a1, .53, .32, kot=WEISS); rad(k - .06, a2, .53, .32, kot=WEISS, zwilling=True)
    vb = v - kab - .5; geraetehaus(k, ende, vb, .6, o, [(.05, .62, 1.3), (.72, 1.0, .68), (1.74, 1.0, .68), (2.8, vb - ende - 2.86, 1.35)], rollof=WEISS, heck=False); kasten(WEISS, k - .25, k - .02, .6, 1.3, vb, vb + .46); kasten(WEISS, -k + .02, -k + .25, .6, 1.3, vb, vb + .46)
    for s in SEITEN:                       # Aufstiegsleiter zwischen Kabine und Aufbau
        for d in (vb + .06, vb + .4): stab(ALU, (s * (k - .06), 1.3, d), (s * (k - .06), o + .3, d), .04)
        for i in range(7): y = 1.4 + .26 * i; kasten(ALU, s * (k - .08), s * (k - .04), y, y + .03, vb + .06, vb + .4)
    kasten(ALU, -.9, .9, o + .05, o + .22, ende + .9, vb - .5); balken(o - .03, v - .6, 1.0)
    kasten(SCHWARZ, -.5, .5, .7, 1.25, e + .3, ende); kasten(SCHWARZ, -1.1, 1.1, .6, .72, e, e + .6); dreh(SCHWARZ, [(.32, 1.2), (.28, 1.7), (.22, o - .1)], 0, e + .7, 10); stab(ROT, (0, o - .1, e + .7), (.75, 1.9, e + .5), .28); stab(SCHWARZ, (.75, 1.9, e + .45), (.2, o + .1, e + .4), .2); stab(SCHWARZ, (.2, o + .1, e + .42), (-.75, 1.7, e + .4), .24, .3); stab(GELB, (-.3, 2.6, e + .28), (-.62, 1.9, e + .26), .1, .03); kasten(GELB, -.95, -.6, 1.25, 1.6, e + .2, e + .5); stab("stahl", (-.75, 1.7, e + .4), (-.75, 1.3, e + .4), .07)


def tlf_magirus():
    v, e, b, h, a1, a2 = kopf("TLF 20/40"); k = b / 2; o = h - .2; kab = 2.05; fahrerhaus(v, b, o - .28, kab, kunst="iveco", stoss=ALU, boden=.72, grill=(1.16, 1.34), text="FEUERWEHR", texty=1.38); rahmen(e + .1, v - .9, .95); [rad(k - .08, d, .6, .36, kot=WEISS) for d in (a1, a2)]
    vb = v - kab - .25; geraetehaus(k, e, vb, .85, o, [(.45, 1.9, 1.15), (4.2, vb - e - 4.3, 1.3)]); kasten(ROT, -k + .05, k - .05, 1.0, o - .05, vb, vb + .22); m = vb - 3.25
    for i in range(4): flach(WEISS, k, [(m - .6 + .22 * i, 1.35), (m - .5 + .22 * i, 1.35), (m - .25 + .22 * i, 1.95 + .1 * i), (m - .35 + .22 * i, 1.95 + .1 * i)], .016)
    band(WEISS, k, m - .1, m + .8, 1.75, 1.85, .016); wort(WEISS, "FEUERWEHR", k, m, o - .2, .15); wort(WEISS, "TLF 20/40", k - .05, vb + .1, 2.3, .07); band(WEISS, k, e, vb, 1.1, 1.14)
    for s in SEITEN: rundum(s * .8, o - .28, v - .75, .13, .3)
    kasten(SCHWARZ, k - .45, k - .3, 1.1, o - .05, vb + .22, vb + .3); winkerstreifen(e, k - .06, .88, 1.1)


def lf10():
    v, e, b, h, a1, a2 = kopf("LF 10 Ziegler"); k = b / 2; o = h - .25; kab = 2.95; L = ORANGE; fahrerhaus(v, b, o - .15, kab, L, mann=1.25, boden=.62, kunst="man", text="FEUERWEHR", grill=(1.0, 1.42), stoss=WEISS, dach=WEISS); rahmen(e + .1, v - 1, .9); [rad(k - .07, d, .55, .33) for d in (a1, a2)]
    geraetehaus(k, e, v - kab - .03, .72, o, [(.05, 1.5, 1.05), (1.6, 1.15, 1.25), (2.8, v - kab - 2.9 - e, 1.05)], L); band(SCHWARZ, k, v - kab + .1, v - 1.72, 1.45, o - .25, .01)
    flach(WEISS, k, [(v - 1.6, 1.15), (v - .1, 1.0), (v - .1, 1.15), (v - 1.6, 1.38)], .014); flach(WEISS, k, [(v - 1.6, 1.5), (v - .6, 1.42), (v - 1.0, 1.55), (v - 1.6, 1.68)], .014)
    for i in range(9): d = v - kab + .5 - i * .42; abs(d - a2) > .8 and d > e + .1 and flach(WEISS, k, [(d, .74), (d + .16, .74), (d + .32, 1.0), (d + .16, 1.0)], .02)
    wort(WEISS, "112", k, v - kab + .55, 1.12, .2); wort(SCHWARZ, "FEUERWEHR", k + .016, v - kab - 1.4, 2.35, .18); m = e + .72          # schwarzer Adler auf dem hinteren Rollladen
    flach(SCHWARZ, k + .016, [(m - .1, 1.45), (m + .1, 1.45), (m + .13, 2.2), (m - .13, 2.2)]); flach(SCHWARZ, k + .016, [(m + .02, 2.2), (m + .13, 2.2), (m + .25, 2.42), (m + .08, 2.48)])
    for s in SEITEN: [flach(SCHWARZ, k + .016, [(m + s * .1, 2.15 - .17 * i), (m + s * .1, 2.03 - .17 * i), (m + s * (.5 - .07 * i), 1.95 - .22 * i), (m + s * (.55 - .07 * i), 2.3 - .26 * i)]) for i in range(3)]; flach(SCHWARZ, k + .016, [(m + s * .05, 1.5), (m + s * .1, 1.5), (m + s * .35, 1.25), (m + s * .2, 1.22)])
    dachleiter(e + .2, v - kab, o); balken(o - .14, v - .5, .95); laengs_x("fahrzeug_gelb", o + .1, v - 1.2, .15, .3, .4, 12); kasten(ALU, .2, 1.0, o + .05, o + .2, e + .5, v - kab - .3)


def rw_lentner():
    v, e, b, h, a1, a2 = kopf("RW-L"); k = b / 2; o = h - .3; kab = 3.3; fahrerhaus(v, b, o - .1, kab, kunst="scania", mann=1.35, boden=.6, grill=(1.05, 1.32), text="FEUERWEHR", textf=GELB, texty=1.42, fenster="zu"); rahmen(e + .1, v - 1, .9); [rad(k - .07, d, .53, .33, kot=WEISS) for d in (a1, a2)]
    band("scheibe", k, v - 2.95, v - 2.5, .95, o - .35); band("scheibe", k, v - 2.3, v - 2.0, 1.6, o - .4); geraetehaus(k, e, v - kab - .03, .68, o, [(.06, 1.7, 1.15), (1.85, 1.6, 1.3), (3.5, v - kab - 3.6 - e, 1.15)])
    band(GELB, k, e, v - 1.75, 1.72, 1.84, .018); band(GELB, k, e, v - 1.75, 1.95, 2.0, .018); band(GELB, k, e, v - kab, o - .2, o - .12, .018)
    for x in (0, .28): flach(GELB, k, [(v - 3.75 - x, .72), (v - 3.58 - x, .72), (v - 3.28 - x, o - .25), (v - 3.45 - x, o - .25)], .022)
    balken(o - .1, v - .55, 1.05, .35, .2); [kasten("scheibenlicht", s * .2, s * .42, o - .08, o + .1, v - .5, v - .38) for s in SEITEN]; kasten(ROT, -.28, .28, .48, .72, v + .0, v + .02); dachleiter(e + .3, v - kab - .4, o); winkerstreifen(e, k - .06, .7, .95, ROT, GELB)


def lf_kats():
    v, e, b, h, a1, a2 = kopf("LF 20 KatS"); k = b / 2; o = h - .3; kab = 3.05; fahrerhaus(v, b, o - .12, kab, mann=1.2, boden=.62, kunst="man", text="FEUERWEHR"); ende = e + 1.2; rahmen(ende, v - 1, .9); [rad(k - .07, d, .55, .33, kot=WEISS) for d in (a1, a2)]
    vb = v - kab - .05; geraetehaus(k, ende, vb, .72, o, [(.35, 1.3, 1.0), (1.7, 1.25, 1.3), (3.0, vb - ende - 3.05, 1.0)]); band(WEISS, k, ende, vb, .74, .95); wort(WEISS, "FEUERWEHR", k, ende + 2.3, o - .2, .15); dachleiter(ende + .2, v - kab, o); dachleiter(ende + .2, v - kab, o, .5)
    for s in SEITEN: rundum(s * .85, o - .12, v - .6, .12, .3)
    haspel(e, .5)


# ---------------------------------------------------------------- Hintere Halle, erste Reihe
def gwl_ziegler():
    v, e, b, h, a1, a2 = kopf("GW-L2 Ziegler"); k = b / 2; o = h - .1; kab = 2.9; fahrerhaus(v, b, o - .15, kab, mann=1.15, kunst="man", boden=.58, dach=SCHWARZ); rahmen(e + .1, v - 1, .9); rad(k - .07, a1, .53, .33, kot=WEISS); rad(k - .07, a2, .53, .33, zwilling=True, kot=WEISS); vb = v - kab - .3
    koffer(k, e, vb, .75, o, ROT, None); flach(SCHWARZ, k, [(e + .05, o - .28), (vb - .15, 2.0), (vb - .15, o - .05), (e + .05, o - .05)]); flach(WEISS, k, [(e + .05, o - .4), (vb - .6, 2.05), (vb - .5, 2.13), (e + .05, o - .28)], .016); flach(WEISS, k, [(vb - .62, 2.08), (vb - .15, 1.15), (vb - .02, 1.15), (vb - .48, 2.14)], .016); rollo(k, vb - 1.75, vb - .75, .95, 1.95, ROT, SCHWARZ); kasten(ROT, -k + .05, k - .05, .9, o, vb, vb + .22); band(WEISS, k, v - 2.95, v - 1.95, .6, 1.25, .01)
    kasten("blaulicht", -.95, .95, o - .15, o - .05, v - .8, v - .5); [kasten("scheibenlicht", s * .3, s * .5, o - .15, o + .02, v - .46, v - .38) for s in SEITEN]; winkerstreifen(e, k - .05, .8, 2.0, ROT, NEON); wort(WEISS, "112", k, e + 1.1, 1.35, .3)


def gw_taucher():
    v, e, b, h, a1, a2 = kopf("GW-Taucher"); k = b / 2; o = h - .35; kab = 3.2; fahrerhaus(v, b, o - .08, kab, mann=1.25, kunst="scania", boden=.62, grill=(1.06, 1.34)); schrift(SCHWARZ, "SCANIA", 0, 1.45, .14, v + .015, .28, .16); rahmen(e + .1, v - 1, .95); rad(k - .07, a1, .55, .33, kot=WEISS); rad(k - .07, a2, .55, .33, zwilling=True, kot=WEISS); vb = v - kab - .08
    koffer(k, e, vb, .7, o + .05, ROT, ALU); band(ALU, k, e, vb, 1.2, 1.24); [flach(WEISS, k, [(v - 3.2 + .18 * i, 1.3), (v - 3.1 + .18 * i, 1.3), (v - 2.75 + .18 * i, 2.05), (v - 2.85 + .18 * i, 2.05)], .016) for i in range(4)]; wort(WEISS, "FEUERWEHR", k, e + 1.9, 2.5, .17); wort(WEISS, "TAUCHER", k, e + 1.9, 2.24, .17)
    m = e + 3.2; flach(WEISS, k, [(m - .12, 1.6), (m + .1, 1.55), (m + .16, 2.0), (m - .05, 2.1)], .016); flach(WEISS, k, [(m + .0, 2.0), (m + .12, 2.0), (m + .35, 2.45), (m + .22, 2.5)], .016); flach(WEISS, k, [(m - .12, 1.95), (m + .0, 2.0), (m - .1, 2.5), (m - .25, 2.5)], .016)
    for s in SEITEN: rundum(s * .85, o - .08, v - .7, .13, .32); stab(SCHWARZ, (s * 1.0, o + .12, v - .4), (s * 1.0, o + .12, v - 1.5), .03)
    stab(SCHWARZ, (-1.0, o + .25, v - .4), (1.0, o + .25, v - .4), .03); stab(SCHWARZ, (-1.0, o + .25, v - 1.5), (1.0, o + .25, v - 1.5), .03)


def elw2():
    v, e, b, h, a1, a2 = kopf("ELW 2"); k = b / 2; o = h - .15; fahrerhaus(v, 2.35, 2.85, 1.9, kunst="man", text="KATASTROPHENSCHUTZ", texty=1.5, grill=(1.08, 1.42)); rahmen(e + .1, v - 1); rad(1.1, a1, .45, .27, kot=WEISS); rad(k - .07, a2, .45, .27, zwilling=True); koffer(k, e, v - 1.98, .62, o, ROT, ROT); band(WEISS, k, e, v - 1.98, 1.12, 1.17)
    for a, z in ((v - 3.3, v - 2.6), (v - 5.6, v - 4.9), (v - 7.3, v - 6.6)): band(WEISS, k, a - .05, z + .05, 1.75, 2.6); band("scheibe", k, a, z, 1.8, 2.55, .02)
    band(SCHWARZ, k, v - 4.5, v - 4.48, .7, 2.85, .012, (1,)); band(SCHWARZ, k, v - 3.65, v - 3.63, .7, 2.85, .012, (1,)); [rundum(s * .8, 2.85, v - .75, .13, .3) for s in SEITEN]; stab(ALU, (.9, o, v - 2.4), (.9, h, v - 2.4), .09); stab(ALU, (-.6, o, e + .7), (-.6, h, e + .7), .05); kasten(WEISS, -.5, .5, o, o + .12, -1.2, -.2); wort(WEISS, "EINSATZLEITUNG", k, e + 2.0, 2.75, .17); winkerstreifen(e, k - .05, .7, 1.4)


def haken(e, vr, y=1.15):
    """Hakengerät: Rahmen, Schwenkarm mit Haken, Heckrollen."""
    for s in SEITEN: kasten(SCHWARZ, s * .33, s * .52, y - .28, y, e + .05, vr); laengs_x("stahl", y - .05, e + .2, .13, s * .52, s * .36, 9)
    stab(GELB, (0, y + .1, e + 1.9), (0, y + .12, vr - .35), .32, .22); stab(GELB, (0, y + .08, vr - .38), (0, y + 1.42, vr - .28), .26); stab(GELB, (0, y + 1.4, vr - .28), (0, y + 1.44, vr - .62), .2, .14); stab("stahl", (.28, y - .1, e + 2.6), (.28, y + .1, vr - 1.8), .12)


def wlf(name, art):
    v, e, b, h, a1, a2 = kopf(name); k = b / 2
    if art == "kran":
        o = h - .45; fahrerhaus(v, b, o, 2.2, kunst="arocs", boden=.6, grill=(1.05, 1.6), stoss=ALU, text="FEUERWEHR", textf=GELB, texty=1.68); achsen = (a1, a1 - 1.95, a2 + .675, a2 - .675); rahmen(e + .2, v - 1, 1.0); haken(e, v - 3.45); d = v - 2.8
        kasten(SCHWARZ, -.9, .9, .95, 1.35, d - .35, d + .4); dreh(SCHWARZ, [(.34, 1.3), (.3, 1.9), (.24, 3.1)], -.1, d, 10); stab(SCHWARZ, (-.1, 3.05, d), (.95, 1.8, d + .05), .3); stab("stahl_grau", (.95, 1.75, d + .1), (.5, h - .25, d + .1), .24); stab(SCHWARZ, (.5, h - .25, d - .1), (-1.0, 2.2, d - .15), .3, .34); stab(GELB, (.3, h - .32, d - .28), (-.5, 2.75, d - .3), .1, .03); kasten(SCHWARZ, -1.25, -.95, .7, 2.3, d - .3, d + .3); [kasten(ALU, s * (k - .35), s * k, .6, 1.05, a2 + 1.3, a1 - 2.6) for s in SEITEN]
        flach(GELB, k - .02, [(v - 1.95, 1.3), (v - 1.8, 1.3), (v - 1.8, 2.5), (v - 1.95, 2.5)]); band(GELB, k - .02, v - 1.95, v - 1.1, 1.28, 1.36); kasten(SCHWARZ, -k + .1, k - .1, o, o + .06, v - 1.0, v - .5)
    elif art == "man":
        o = h - .25; fahrerhaus(v, b, o, 2.1, kunst="man", boden=.5, text="FEUERWEHR", textf=GELB, grill=(1.0, 1.46)); achsen = (a1, a2 + .675, a2 - .675); rahmen(e + .2, v - 1, 1.0); haken(e, v - 2.3); [kasten(ALU, s * (k - .4), s * (k - .03), .55, 1.05, 0.3, 1.6) for s in SEITEN]; kasten(ROT, k - .35, k, .55, .95, -.6, .1); kasten(ROT, -k, -k + .35, .55, .95, -.6, .1)
        for i in range(2): flach(GELB, k - .02, [(v - 2.0 + .25 * i, 1.0), (v - 1.85 + .25 * i, 1.0), (v - 1.45 + .25 * i, 1.5), (v - 1.6 + .25 * i, 1.5)])
        kasten(SCHWARZ, -k + .15, k - .15, .35, .5, v - .2, v + .02)
    else:
        o = h - .25; fahrerhaus(v, b, o, 2.3, kunst="arocs", boden=.55, grill=(1.05, 1.6)); achsen = (a1, a2 + .7, a2 - .7); rahmen(e + .2, v - 1, 1.0); haken(e, v - 2.55); [kasten(ALU, s * (k - .4), s * (k - .03), .6, 1.1, .2, 1.4) for s in SEITEN]; kasten(NEON, -.75, .75, 1.68, 1.84, v - .03, v + .02); schrift(ROT, "KATASTROPHENSCHUTZ", 0, 1.71, .09, v + .02, .28, .16)
        for i in range(2): flach(NEON, k - .02, [(v - .75 + .2 * i, 1.35), (v - .62 + .2 * i, 1.35), (v - .42 + .2 * i, 1.72), (v - .55 + .2 * i, 1.72)])
        band(NEON, k - .02, v - 2.3, v - .8, 1.3, 1.36); [kasten(WEISS, s * (k - .5), s * k, 1.12, 1.18, a2 - 1.3, a2 + 1.3) for s in SEITEN]
    for d in achsen: rad(k - .07, d, .52, .32, kot=WEISS if d == a1 else None, zwilling=d < a1 - 2.5)
    balken(o, v - .55, 1.0); [kasten("rot", s * (k - .4), s * (k - .08), .75, .9, e, e + .05) for s in SEITEN]; kasten(ROT if art != "kran" else ALU, -k + .03, k - .03, .72, .95, e + .03, e + .12)


def atego_koffer(name):
    """GW-G, GW-Mess und GW-Höhenrettung: Atego mit Aufbau von Iturri."""
    v, e, b, h, a1, a2 = kopf(name); k = b / 2; o = h - .12; doppel = name == "GW-Höhenrettung"; kab = 2.95 if doppel else 2.1; hk = 2.65; fahrerhaus(v, min(b, 2.4), hk, kab, mann=1.15 if doppel else 0, kunst="atego", grill=(.95, 1.33), text="FEUERWEHR", textf=NEON if name == "GW-Mess" else WEISS)
    rahmen(e + .1, v - 1); [rad(k - .06, d, .47, .28, kot=WEISS, zwilling=d == a2) for d in (a1, a2)]; vb = v - kab - .06; koffer(k, e, vb, .62, o, ROT, ALU); l = vb - e; laengs(ROT, [(hk - .05, vb), (o - .03, vb), (o - .15, vb + .5), (hk - .05, vb + .6)], -k + .05, k - .05); kasten(ALU, k - .02, k + .06, o - .16, o - .02, e + .6, vb); kasten(ALU, -k - .06, -k + .02, o - .16, o - .02, e + .6, vb)
    if name == "GW-Mess":
        band(NEON, k, e + .05, e + 1.3, 1.45, 1.7); band(NEON, k, vb - .9, vb, 1.35, 1.55); wort(ROT, "112", k + .006, e + .5, 1.49, .17); rollo(k, e + 1.35, e + 2.95, .95, o - .25); band(WEISS, k, vb - 2.0, vb - 1.15, .75, o - .3); band("scheibe", k, vb - 1.8, vb - 1.35, 1.95, 2.5, .02); [band(NEON, k, e + .05 + i * .4, e + .25 + i * .4, o - .1, o - .05, .03) for i in range(int(l / .4))]; stab(ALU, (.4, o, vb - .6), (.4, h + .0, vb - .6), .1); rundum(.7, hk, v - .8, .12, .25); rundum(-.7, hk, v - .8, .12, .25); kasten("rot", -.4, .4, hk, hk + .16, v - .9, v - .6); winkerstreifen(e, k - .08, .7, 1.5)
    elif name == "GW-G":
        rollo(k, e + 1.25, e + 2.55, .95, o - .3); rollo(k, e + 2.62, e + 4.1, .7, o - .3); rollo(k, e + 4.17, vb - .12, .7, o - .3)
        for i, t in enumerate("ABC"): wort(WEISS, t, k, e + .35, 2.3 - .4 * i, .26); band(WEISS, k, e + .58, e + .95, 2.35 - .4 * i, 2.4 - .4 * i)
        balken(hk, v - .5, .9); schrift(NEON, "UMWELTSCHUTZ", 0, hk - .1, .1, v - .28, .28, .16); stab(ALU, (.3, o - .1, vb + .1), (.3, h, vb + .1), .12); winkerstreifen(e, k - .08, .7, 1.5)
    else:
        rollo(k, vb - 1.6, vb - .1, .75, o - .3); band(ALU, k, e + .1, e + .15, .7, o - .1); wort(WEISS, "HÖHENRETTUNG", k, e + 1.45, 2.35, .2); m = e + 1.4
        for a, c, d_, y in ((m - .9, m - .15, 1.95, 1.35), (m - .2, m + .9, 2.2, 1.35)): flach(WEISS, k, [(a, y), (c, y), ((a + c) / 2, d_)], .016)
        balken(hk, v - .5, .9); winkerstreifen(e, k - .08, .7, 1.9)


def daily(name):
    """MLF und GW-Hygiene von Ziegler auf Iveco Daily mit Staffelkabine."""
    v, e, b, h, a1, a2 = kopf(name); k = b / 2; bis = v - 3.35 if name == "MLF Ziegler" else v - 3.15; hk = 2.62; kastenwagen(v, 2.1, hk, v - 2.4, kunst="daily"); kasten(ROT, -1.06, 1.06, .45, hk - .02, bis, v - 2.3); band(SCHWARZ, 1.06, bis + .1, bis + .115, .5, hk - .2); band("scheibe", 1.06, bis + .2, bis + .85, 1.35, hk - .3); balken(hk - .06, v - 1.75, .85, .3, .14); [rad(1.03, a1, .39, .25, kot=WEISS), rad(k - .1, a2, .39, .25, zwilling=True)]; rahmen(e + .05, v - 1, .7)
    if name == "MLF Ziegler":
        o = h - .15; geraetehaus(k, e, bis, .75, o, [(.05, .95, .82), (1.05, bis - e - 1.1, 1.0)]); wort(WEISS, "FEUERWEHR", k, (e + bis) / 2, o - .19, .13); band(WEISS, k, e, bis, .77, .9); dachleiter(e + .2, bis - .1, o)
    else:
        o = h; koffer(k, e, bis - .0, .85, o - .05, ROT, ALU); rollo(k, bis - .95, bis - .1, .6, 2.45); wort(WEISS, "HYGIENE", k, e + 1.6, 2.25, .26); band(WEISS, k, e + .1, bis - 1.05, 1.15, 1.35); band(NEON, k, e + .1, bis - 1.05, 1.42, 1.5); winkerstreifen(e, k - .08, .9, 1.9)


def klef():
    v, e, b, h, a1, a2 = kopf("KLEF"); k = b / 2; L = ORANGE; kastenwagen(v, 2.04, 2.4, v - 2.3, L); [rad(1.0, a1, .36, .24), rad(k - .06, a2, .36, .24, zwilling=True, kot=WEISS)]; vb = v - 2.3; o = h - .05; koffer(k, e, vb, .55, o, L, ALU); laengs(L, [(2.3, vb), (o - .05, vb), (o - .12, vb + .3), (2.3, vb + .4)], -k + .03, k - .03); rollo(k, vb - 2.05, vb - .05, 1.15, o - .2)
    flach(WEISS, k, [(e + .05, o - .35), (vb - 2.15, o - .6), (vb - 2.15, o - .38), (e + .05, o - .13)], .014); wort(WEISS, "NOTRUF", k, (e + vb - 2.1) / 2, 2.0, .15); wort(WEISS, "112", k, (e + vb - 2.1) / 2, 1.45, .42); flach(WEISS, 1.0, [(v - 2.25, .75), (v - 1.9, .75), (v - 1.5, 1.2), (v - 2.25, 1.2)], .014); balken(2.38, v - 1.8, .75, .25, .13); winkerstreifen(e, k - .06, .6, 1.4, L, NEON)


def tlf_schmitz():
    v, e, b, h, a1, a2 = kopf("TLF 4000 Schmitz"); k = b / 2; o = h - .35; kab = 2.15; fahrerhaus(v, b, o - .02, kab, kunst="man", boden=.62, text="FEUERWEHR"); rahmen(e + .1, v - 1, .95); [rad(k - .07, d, .56, .34, kot=WEISS, zwilling=False) for d in (a1, a2)]; vb = v - kab - .08
    geraetehaus(k, e, vb, .75, o, [(.1, 1.2, 1.1), (vb - e - 1.35, 1.25, 1.1)]); band(WEISS, k, e, vb, 1.0, 1.06); wort(WEISS, "FEUERWEHR", k, (e + vb) / 2, 2.2, .24); wort(WEISS, "TLF 4000", k, (e + vb) / 2, 1.85, .18); balken(o - .02, v - .6, 1.0)
    dreh(SCHWARZ, [(.22, o + .05), (.22, o + .18), (.12, o + .24)], 0, .6, 9); stab(ROT, (0, o + .22, .4), (0, o + .28, 1.5), .15); dachleiter(e + .3, .2, o, -.7)


# ---------------------------------------------------------------- Hintere Halle, zweite Reihe
def tlf_unimog():
    v, e, b, h, a1, a2 = kopf("TLF 3000 Unimog"); k = b / 2; o = h - .25; z = unimog(v, e, o - .15); [rad(k - .1, d, .63, .38, SCHWARZ, kot=WEISS) for d in (a1, a2)]; vb = z - .12; kasten(ROT, -k, k, 1.3, o, e, vb); kasten(ALU, -k + .05, k - .05, o, o + .05, e + .05, vb - .05); kasten(ROT, -k, k, .95, 1.35, e, a2 - .85); rollo(k, e + .1, e + 1.45, 1.4, o - .2); [kasten(ALU, s * (k - .4), s * (k - .04), .8, 1.28, a2 + .95, a1 - 1.0) for s in SEITEN]
    for i in range(3): band(WEISS, k, e + 1.65, e + 2.4 + .3 * i, 2.05 - .2 * i, 2.15 - .2 * i); flach(WEISS, k, [(e + 1.7 + .32 * i, 1.35), (e + 1.85 + .32 * i, 1.35), (e + 1.65 + .32 * i, 1.6), (e + 1.5 + .32 * i, 1.6)], .016)
    for s in SEITEN: kasten("blaulicht", s * (k - .3), s * (k - .05), o, o + .16, e + .1, e + .3)
    stab(ALU, (-k + .12, 1.2, vb + .05), (-k + .12, h, vb + .05), .13); winkerstreifen(e, k - .05, 1.0, 1.3)


def cbrn():
    v, e, b, h, a1, a2 = kopf("CBRN-Erkunder"); k = b / 2 - .02; L = ORANGE; kastenwagen(v, b, h - .12, e, L, kunst="sprinter"); [rad(k - .02, d, .38, .25) for d in (a1, a2)]; band("scheibe", k, e + .3, v - 2.35, 1.4, 2.15); band(GELB, k, e + .05, v - 1.0, 1.2, 1.25); band(GELB, k, e + .05, v - 1.0, .62, .67)
    for f, r_, n in (("linie_gelb", .36, 16), (ORANGE, .33, 16), ("stoff_blau", .27, 3)):
        for s in SEITEN: m = e + 1.0; laengs(f, [(1.42 + r_ * math.cos(2 * math.pi * i / n), m + r_ * math.sin(2 * math.pi * i / n)) for i in range(n)], *sorted((s * (k + .005), s * (k + {16: .012, 3: .03}[n] + (.006 if r_ == .33 else 0)))))
    balken(h - .13, v - 1.95, .8, .25, .13); [kasten(WEISS, s * (k - .15), s * (k - .1), h - .12, h - .07, e + .2, v - 2.4) for s in SEITEN]; winkerstreifen(e, k - .1, .5, 1.1, L)


def plane(name):
    """GW-HFS: MAN mit Plane und Ladebordwand."""
    v, e, b, h, a1, a2 = kopf(name); k = b / 2; o = h - .02; kab = 2.1; fahrerhaus(v, b, 2.85, kab, kunst="man", boden=.58, text="FEUERWEHR"); rahmen(e + .1, v - 1, 1.0); rad(k - .07, a1, .53, .33, kot=WEISS); rad(k - .07, a2, .53, .33, zwilling=True, kot=WEISS); vb = v - kab - .15; kasten(ROT, -k, k, 1.1, o - .06, e + .12, vb); kasten(WEISS, -k - .005, k + .005, 1.1, 1.2, e + .12, vb); kasten(ALU, -k + .02, k - .02, o - .06, o, e + .12, vb)
    for i in range(1, 6): d = e + (vb - e) * i / 6; band(ROT, k, d - .03, d + .03, 1.25, o - .1, .03)
    wort(WEISS, "GW-HFS", k, e + 2.6, 2.45, .28); wort(WEISS, "KATASTROPHENSCHUTZ", k, e + 2.6, 2.15, .15); winkerstreifen(e + .12, k - .08, 1.25, 2.95, ROT, GELB, 6); kasten(SCHWARZ, -1.0, 1.0, .5, .75, e, e + .4); balken(2.85, v - .5, .95); [kasten(ALU, s * (k - .4), s * (k - .03), .6, 1.05, a2 + .9, a1 - .9) for s in SEITEN]


def gw_iuk():
    v, e, b, h, a1, a2 = kopf("GW-IuK"); k = b / 2; fahrerhaus(v, b, 3.05, 2.2, kunst="man", stoss=SCHWARZ, text="KATASTROPHENSCHUTZ"); rahmen(e + .1, v - 1, .95); rad(k - .07, a1, .5, .31, kot=SCHWARZ); [rad(k - .07, a2 + q, .5, .31, zwilling=q > 0) for q in (.675, -.675)]; vb = v - 2.3; koffer(k, e, vb, 1.1, h - .1, ROT, ALU); kasten(ROT, -k + .02, k - .02, .55, 1.1, a2 + 1.4, vb); kasten(ALU, k - .02, k + .008, 1.15, h - .2, vb - 2.3, vb - 2.27)
    for s in SEITEN: laengs("licht_gelb", kreis(2.75, vb - 3.3, .42, 16), *sorted((s * (k + .0), s * (k + .012)))); laengs("stoff_blau", kreis(2.68, vb - 3.3, .32, 3, -math.pi / 6, 2 * math.pi - math.pi / 6 - .001)[:3], *sorted((s * (k + .0), s * (k + .022))))
    wort(WEISS, "KATASTROPHENSCHUTZ", k, e + 2.3, 2.85, .2); band(WEISS, k, vb - 1.9, vb - 1.15, 2.1, 2.85); band("scheibe", k, vb - 1.85, vb - 1.2, 2.15, 2.8, .02); balken(3.05, v - .5, .95); kasten(WEISS, -.6, .6, h - .1, h, 1.0, 2.0); band(WEISS, k, e, vb, 1.14, 1.2); winkerstreifen(e, k - .06, 1.2, 2.2)


def gwl_unimog():
    v, e, b, h, a1, a2 = kopf("GW-L Unimog"); k = b / 2; z = unimog(v, e, h - .35, text="FEUERWEHR"); [rad(k - .1, d, .63, .38, SCHWARZ, kot=WEISS) for d in (a1, a2)]; vb = z - .2; kasten(ROT, -k, k, 1.35, h - .08, e, vb); kasten(ROT, -k + .02, k - .02, h - .08, h, e, vb); band(NEON, k, e, vb, 1.55, 1.6); kasten(ALU, -k - .003, k + .003, 1.35, 1.42, e, vb)
    for i in range(1, 9): d = e + (vb - e) * i / 9; band("rot", k, d - .012, d + .012, 1.62, h - .15, .02)
    wort(WEISS, "FEUERWEHR", k, (e + vb) / 2, 2.55, .24); wort(WEISS, "112", k, (e + vb) / 2, 2.15, .26); winkerstreifen(e, k - .05, 1.4, 2.1); [kasten(SCHWARZ, s * (k - .5), s * (k - .1), .8, 1.3, a2 + .9, a1 - 1.0) for s in SEITEN]


def gw_drohne():
    v, e, b, h, a1, a2 = kopf("GW-Drohne"); k = b / 2; kastenwagen(v, 2.02, 2.45, v - 2.35, kunst="sprinter", stoss=SCHWARZ); [rad(.99, a1, .36, .24), rad(k - .06, a2, .36, .24, zwilling=True)]; vb = v - 2.3; o = h - .05; koffer(k, e, vb, .5, o, ROT, ALU); kasten("blaulicht", -1.02, 1.02, o - .32, o - .05, vb, vb + .14); kasten(WEISS, -k, k, o - .05, o, e, vb)
    flach(NEON, k, [(e + 1.05, 2.3), (e + 1.5, 2.3), (e + 2.5, .7), (e + 2.05, .7)]); flach(NEON, k, [(e + .15, .65), (e + .6, .65), (e + .45, 1.0), (e + .15, 1.0)]); band(SCHWARZ, k, vb - 1.5, vb - .2, 1.7, 2.6); flach(NEON, k, [(vb - 1.4, 2.3), (vb - .9, 2.3), (vb - 1.1, 2.58), (vb - 1.45, 2.58)], .018); wort(ALU, "FEUERWEHR", k + .008, vb - .85, 1.95, .15); wort(NEON, "DROHNENEINHEIT", k, e + 1.05, 2.42, .11); band(NEON, 1.0, v - 2.3, v - 1.0, .8, 1.0); flach(NEON, 1.0, [(v - 2.3, .55), (v - 1.95, .55), (v - 1.95, .7), (v - 2.3, .7)]); kasten("blaulicht", -k + .05, k - .05, o - .2, o - .03, e - .01, e + .05); winkerstreifen(e, k - .06, .6, 1.5)


def gwt_unimog():
    v, e, b, h, a1, a2 = kopf("GW-T Unimog"); k = b / 2; z = unimog(v, e, h - .35, True, text="FEUERWEHR", textf=NEON); [rad(k - .1, d, .63, .38, SCHWARZ, kot=WEISS) for d in (a1, a2)]; vb = z - .2; koffer(k, e, vb, 1.25, h - .05, ROT, ALU); band(NEON, k, e + .05, vb - .05, 1.5, 1.62); band(NEON, 1.14, z + .05, v - 1.2, 1.42, 1.54); wort(NEON, "FEUERWEHR", k, (e + vb) / 2, 2.55, .2); wort(NEON, "112", k, (e + vb) / 2, 1.95, .26); winkerstreifen(e, k - .05, 1.3, 2.1)
    for s in SEITEN: [kasten(NEON, s * 1.14, s * 1.155, 1.7 + .22 * i, 1.82 + .22 * i, v - 2.48, v - 2.4) for i in range(5)]


# ---------------------------------------------------------------- draußen
def transporter(name):
    v, e, b, h, a1, a2 = kopf(name); k = b / 2 - .02; flachdach = name == "ELW 1 Gelände"; o = h - .18; kastenwagen(v, b, o, e, kunst="sprinter" if name == "ELW UG-ÖEL" else "crafter", hoch=not flachdach); [rad(k - .02, d, .4 if flachdach else .36, .25, SCHWARZ if flachdach else "felge") for d in (a1, a2)]
    band("scheibe", k, e + (.35 if name != "ELW UG-ÖEL" else 2.6), v - 2.35, 1.38, 2.0 if flachdach else 2.1); band(WEISS, k, a2 + .5, a1 - .5, .4, .62)
    if name == "MZF": band(NEON, k, e + .05, v - 1.0, 1.0, 1.1); band(WEISS, k, e + .05, v - 1.0, 1.14, 1.24); [flach(NEON, k, [(d, .8), (d + .12, .8), (d + .24, 1.0), (d + .12, 1.0)], .016) for d in (e + .2, e + .5, e + .8)]; wort(WEISS, "FEUERWEHR", k, e + 1.9, 2.2, .17); wort(NEON, "112", k + .01, e + .9, 1.6, .26)
    elif flachdach: band(GELB, k, e + .05, v - .95, 1.14, 1.2); band(WEISS, k, e + .05, v - .95, 1.22, 1.28); wort(GELB, "FEUERWEHR", k, v - 2.9, .75, .2); stab(SCHWARZ, (k + .03, 1.25, v - .95), (k + .0, o + .08, v - 1.75), .12); laengs("licht_blau", [(1.17, v - .25), (1.17, v - .2), (1.36, v - .8), (1.36, v - .86)], .35, .45)
    else: band(NEON, k, e + .05, v - 1.0, 1.0, 1.1); band(NEON, k, e + .05, v - 1.0, .72, .78); wort(WEISS, "EINSATZLEITUNG", k, e + 2.9, 2.25, .18); wort(NEON, "112", k, e + 1.6, 1.55, .36); band(WEISS, k, e + .75, e + .95, .8, 2.3)
    balken(o - .04, v - 1.95, .82, .28, .16); [kasten("scheibenlicht", -.5 + .25 * i, -.35 + .25 * i, o + .1, o + .18, v - 1.9, v - 1.86) for i in range(5)]; balken(o - .01, e + .45, .6, .18, .12); winkerstreifen(e, k - .08, .45, 1.1)


def pkw(name):
    """Kommandowagen: Seitenprofil je Modell."""
    v, e, b, h, a1, a2 = kopf(name); k = b / 2 - .03; f = .38 if name in ("KdoW Ranger", "KdoW Grenadier") else .34
    if name == "KdoW Ranger":
        o = h - .14; L = ROT; laengs(L, [(.48, v - .02), (1.02, v), (1.18, v - .3), (1.24, v - 1.35), (1.24, e + .03), (.55, e)], -k, k); laengs(L, [(1.22, v - 1.3), (o - .05, v - 2.0), (o, v - 2.3), (o, e + .35), (1.22, e + .1)], -k + .08, k - .08); laengs("scheibe", [(1.26, v - 1.27), (1.26, v - 1.36), (o - .08, v - 2.02), (o - .08, v - 1.95)], -k + .14, k - .14)
        flach("scheibe", k - .08, [(v - 1.75, 1.3), (v - 2.1, o - .1), (v - 3.5, o - .1), (v - 3.5, 1.3)]); flach("scheibe", k - .08, [(v - 3.65, 1.35), (v - 3.65, o - .1), (e + .5, o - .1), (e + .35, 1.35)]); kasten(ALU, -k + .05, k - .05, .42, .68, v - .1, v + .0); kasten(SCHWARZ, -.55, .55, .75, 1.02, v - .04, v + .0); band(NEON, k, e + .05, v - .9, 1.1, 1.18); flach(WEISS, k, [(e + .05, .62), (e + .4, .62), (e + .9, 1.08), (e + .55, 1.08)]); winkerstreifen(e, k - .1, .65, 1.15)
    elif name == "KdoW Grenadier":
        o = h - .1; L = WEISS; laengs(L, [(.5, v - .12), (1.15, v - .12), (1.2, v - 1.2), (1.2, e + .25), (.5, e + .25)], -k + .1, k - .1); laengs(L, [(1.18, v - 1.2), (o, v - 1.5), (o, e + .25), (1.18, e + .25)], -k + .12, k - .12); laengs("scheibe", [(1.24, v - 1.2), (1.24, v - 1.3), (o - .08, v - 1.52), (o - .08, v - 1.45)], -k + .2, k - .2); [band("scheibe", k - .12, e + x0, e + x1, 1.28, o - .12) for x0, x1 in ((.4, 1.1), (1.2, 2.05), (2.15, 2.95))]; kasten(SCHWARZ, -k + .05, k - .05, .45, .68, v - .15, v); kasten(SCHWARZ, -.4, .4, .78, 1.05, v - .13, v - .09); laengs_z_("reifen", -.3, 1.05, .38, e + .0, e + .25, 14); band(ORANGE, k - .1, e + .25, v - .15, .72, 1.12); flach(NEON, k - .1, [(v - 2.4, .72), (v - 2.1, .72), (v - 1.8, 1.12), (v - 2.1, 1.12)], .018); flach(NEON, k - .1, [(e + .5, .72), (e + .8, .72), (e + 1.1, 1.12), (e + .8, 1.12)], .018); [kasten(SCHWARZ, s * (k - .12), s * k, .42, .5, a2 + .5, a1 - .5) for s in SEITEN]
    elif name == "KdoW Explorer":
        o = h - .12; L = ORANGE; laengs(L, [(.3, v - .03), (.85, v), (1.02, v - .35), (1.1, v - 1.05), (1.1, e + .05), (.35, e)], -k, k); laengs(L, [(1.08, v - 1.0), (o - .05, v - 1.85), (o, v - 2.3), (o - .05, e + .7), (1.08, e + .15)], -k + .09, k - .09); laengs("scheibe", [(1.12, v - .98), (1.12, v - 1.08), (o - .08, v - 1.84), (o - .07, v - 1.76)], -k + .15, k - .15); flach("scheibe", k - .09, [(v - 1.45, 1.13), (v - 1.95, o - .09), (e + .95, o - .09), (e + .5, 1.13)]); kasten(SCHWARZ, -k + .1, k - .1, .28, .45, v - .06, v); band(SCHWARZ, k, a2 + .4, a1 - .4, .3, .42); band(NEON, k, e + .05, v - .6, .8, .88); band(WEISS, k, e + .4, v - .9, .9, .97); winkerstreifen(e, k - .15, .5, .9, L)
    else:
        o = h - .12; L = ORANGE; laengs(L, [(.25, v - .04), (.7, v), (.9, v - .3), (1.04, v - .85), (1.04, e + .05), (.3, e)], -k, k); laengs(L, [(1.02, v - .8), (o - .03, v - 1.75), (o, v - 2.2), (o - .06, e + .5), (1.02, e + .05)], -k + .09, k - .09); laengs("scheibe", [(1.06, v - .78), (1.06, v - .88), (o - .07, v - 1.74), (o - .05, v - 1.66)], -k + .15, k - .15); flach("scheibe", k - .09, [(v - 1.3, 1.07), (v - 1.85, o - .09), (e + .85, o - .09), (e + .4, 1.07)]); kasten(WEISS, -k + .02, k - .02, .25, .45, v - .2, v - .01); kasten(SCHWARZ, -.5, .5, .28, .4, v - .05, v); band(GELB, k, e + .05, v - .5, .84, .89); schrift(GELB, "FEUERWEHR", 0, .74, .09, v - .05, .28, .16); winkerstreifen(e, k - .15, .45, .85, L)
    for s in SEITEN: kasten("scheibenlicht", s * (k - .42), s * (k - .1), .72 if h < 1.8 else .85, .84 if h < 1.8 else 1.02, v - (.25 if name != "KdoW Grenadier" else .14), v - (.02 if name != "KdoW Grenadier" else .1)); kasten(SCHWARZ, s * (k - .04), s * (k + .1), 1.05 if h < 1.8 else 1.3, 1.2 if h < 1.8 else 1.5, v - 1.65, v - 1.55)
    [rad(k - .05, d, f, .24, SCHWARZ if f > .35 else "felge") for d in (a1, a2)]; m = (a1 + a2) / 2 + .1; kasten("blaulicht", -.5, .5, h - .13, h, m - .1, m + .12)


def notstrom():
    v, e, b, h, a1, a2 = kopf("FwA-Notstrom"); k = b / 2; vb = v - 1.3; kasten(SCHWARZ, -k + .15, k - .15, .5, .68, e, vb); kasten(ORANGE, -k + .08, k - .08, .68, 1.85, e + .05, vb); laengs(SCHWARZ, [(.68, e + .05), (1.85, e + .05), (1.85, e + .0), (.68, e + .0)], -k + .1, k - .1); [rad(k - .1, d, .33, .2, kot=SCHWARZ) for d in (a1, a2)]; stab("stahl", (0, .55, v), (0, .6, vb), .1); [stab("stahl", (s * .5, .6, vb), (0, .57, v - .35), .07) for s in SEITEN]; laengs_x("reifen", .15, v - .55, .13, -.18, -.1, 10)
    for i in range(5): flach(GELB, k - .08, [(e + .3 + .2 * i, .72), (e + .4 + .2 * i, .72), (e + .95 + .2 * i, 1.8), (e + .85 + .2 * i, 1.8)])
    wort(GELB, "FEUERWEHR", k - .08, vb - .75, .85, .16); stab("stahl", (0, .68, vb + .12), (0, h - .1, vb + .12), .12); [kasten("scheibenlicht", s * .12, s * .5, h - .3, h, vb + .05, vb + .2) for s in SEITEN]


# ---------------------------------------------------------------- Abrollbehälter
def abrollbehaelter():
    for name, (l, b, h, art) in ABROLL.items():
        with modul(name):
            k, v, e = b / 2, l / 2, -l / 2
            for s in SEITEN: kasten(SCHWARZ, s * .42, s * .56, .1, .36, e, v); laengs_x("stahl", .14, e + .25, .14, s * .68, s * .58, 9)
            stab(GELB, (0, .4, v + .02), (0, 1.57, v + .02), .12); stab(GELB, (-.22, 1.57, v + .03), (.22, 1.57, v + .03), .08); t = name[3:].upper(); g = min(.24, 2.0 / (len(t) * .95)); vw = v - .12
            if art == "mulde":
                kasten(ROT, -k, k, .36, .44, e, vw); [kasten(ROT, s * (k - .07), s * k, .44, h, e, vw) for s in SEITEN]; [kasten(ROT, -k + .07, k - .07, .44, h, *q) for q in ((e, e + .07), (vw - .07, vw))]; [kasten(ROT, s * k, s * (k + .04), .44, h, e + .3 + i * 1.2, e + .42 + i * 1.2) for i in range(6) for s in SEITEN]; laengs("wrack", [(.44, e + .5), (.44, vw - .6), (h - .35, vw - 2.0), (h - .25, e + 2.2)], -k + .1, k - .1); band(GELB, k + .03, e, vw, h - .16, h - .06)
            elif art == "tank":
                kasten(ROT, -k, k, .36, .52, e, vw); laengs(ROT, [(.52, e + .15), (h - .15, e + .15), (h, e + .45), (h, vw - 1.6), (h - .15, vw - 1.35), (.52, vw - 1.35)], -k + .06, k - .06); [kasten(ALU, -k + .04, k - .04, .55, h + .02, e + .7 + i * 1.15, e + .76 + i * 1.15) for i in range(4)]; kasten(ROT, -k, k, .52, h, vw - 1.3, vw); rollo(k, vw - 1.22, vw - .1, .65, h - .2); wort(WEISS, "10000 L", k - .06, e + 2.4, 1.3, .36); [dreh("stahl", [(.3, h), (.3, h + .06)], 0, d, 12) for d in (e + 1.5, e + 3.6)]
            elif art == "pritsche":               # Kran und Rüst: Pritsche mit Arbeitskorb, Greifer und Hebetraversen
                kasten("holz", -k, k, .36, .46, e, vw); [kasten(ALU, s * (k - .04), s * k, .46, .95, e, vw) for s in SEITEN]; kasten(ROT, -k, k, .46, h - .2, vw - 1.5, vw); rollo(k, vw - 1.42, vw - .1, .6, h - .4); korb(e + .3, e + 1.5, .46, .75, GELB); stab(GELB, (-.9, .7, e + 1.8), (-.9, .7, vw - 1.7), .2); stab("stahl", (-.55, .62, e + 1.8), (-.55, .62, vw - 1.7), .16)
                for s in SEITEN: stab(SCHWARZ, (.45 + s * .1, 1.5, 0), (.45 + s * .45, .9, 0), .12); stab(SCHWARZ, (.45 + s * .45, .9, 0), (.45 + s * .2, .5, 0), .1)
            else:
                y1 = h - .05; kasten(ROT, -k, k, .36, y1, e, vw); kasten(ALU, -k + .04, k - .04, y1, h, e + .04, vw - .04); [kasten(ALU, s * (k - .04), s * (k + .012), .36, .46, e, vw) for s in SEITEN]; n = {"koffer3": 3, "koffer4": 4, "zelt": 2, "luefter": 2, "dekon": 3}[art]; m = (vw - e - .3) / n
                for i in range(n): (rollo(k, e + .15 + i * m, e + .05 + (i + 1) * m, .55, y1 - .32) if not (art in ("zelt", "dekon") and i == 0) else (band(WEISS, k, e + .2, e + m, .6, y1 - .35), wort("rot" if art == "zelt" else "stoff_blau", "+" if art == "zelt" else "D", k + .01, e + .2 + m / 2, 1.1, .6)))
                band(GELB, k, e + .05, vw - .05, y1 - .24, y1 - .12)
                if art == "luefter": kasten(ALU, -.9, .9, .6, h - .3, e - .01, e + .03); laengs_z_(SCHWARZ, 0, 1.4, .62, e - .03, e + .05, 16)
                if art == "zelt": kasten(WEISS, -.35, .35, 1.65, 1.8, vw, vw + .015); kasten(WEISS, -.075, .075, 1.37, 2.07, vw, vw + .015)
            if art != "mulde": kasten(WEISS, -k + .1, k - .1, h - .46, h - .16, vw, vw + .012); schrift(ROT, t, 0, h - .31 - g / 2, g, vw + .014, .28, .16)
            else: wort(WEISS, t, k + .03, 0, .85, .36)


BAU = {"ELW 1 Schäfer": elw_schaefer, "HLF 20 WISS": hlf_wiss, "PTLF 4000": ptlf, "DLK 23/12 Scania": lambda: drehleiter("DLK 23/12 Scania", True), "ELW 1 WAS": elw_was, "HLF 20 VARUS": hlf_varus, "DLK 23/12 Atego": lambda: drehleiter("DLK 23/12 Atego", False), "RW-K": rw_kran, "TLF 20/40": tlf_magirus, "LF 10 Ziegler": lf10, "RW-L": rw_lentner, "LF 20 KatS": lf_kats,
       "GW-L2 Ziegler": gwl_ziegler, "GW-Taucher": gw_taucher, "ELW 2": elw2, "WLF-K": lambda: wlf("WLF-K", "kran"), "WLF Bad Orb": lambda: wlf("WLF Bad Orb", "man"), "GW-G": lambda: atego_koffer("GW-G"), "GW-Hygiene": lambda: daily("GW-Hygiene"), "MLF Ziegler": lambda: daily("MLF Ziegler"), "KLEF": klef, "TLF 4000 Schmitz": tlf_schmitz,
       "GW-HFS": lambda: plane("GW-HFS"), "GW-Höhenrettung": lambda: atego_koffer("GW-Höhenrettung"), "GW-IuK": gw_iuk, "GW-L Unimog": gwl_unimog, "WLF Arocs": lambda: wlf("WLF Arocs", "arocs"), "GW-Mess": lambda: atego_koffer("GW-Mess"), "CBRN-Erkunder": cbrn, "GW-Drohne": gw_drohne, "GW-T Unimog": gwt_unimog, "TLF 3000 Unimog": tlf_unimog,
       "MZF": lambda: transporter("MZF"), "ELW 1 Gelände": lambda: transporter("ELW 1 Gelände"), "ELW UG-ÖEL": lambda: transporter("ELW UG-ÖEL"), "FwA-Notstrom": notstrom} | {n: (lambda n=n: pkw(n)) for n in ("KdoW Ranger", "KdoW Grenadier", "KdoW Explorer", "KdoW ID.3")}


def module():
    for name, bau in BAU.items():
        with modul(name): bau()
    abrollbehaelter()
