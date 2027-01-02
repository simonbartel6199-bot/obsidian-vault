"""Das Innere des Kraftwerks: dicke Wände, Decken, Räume und Technik. Die Außenform kommt unverändert aus ewerk() in grossbauten.py.

Alle Innenmaße stehen nur hier. u läuft nach Norden, v vom Fluss weg, z nach oben (Meter). M ist die Mittelachse des Hauptbaus.
Alles ist Entwurf. Zahlen zur Technik stehen in zahlen(); gepruefen() rechnet sie nach.
"""
import numpy as np
from shapely import Polygon, box, unary_union
from shapely.affinity import translate
import schmuck
from bauteile import *

M = -37.
OG, WARTE, SAAL, UG = 4.9, 9.8, 14.4, -5.5       # Fußböden über dem Erdgeschoss, Untergeschoss
SCHILDER = []                                     # Raumnamen: (Ebene, Name, u, v, z)
ZG = "ziegel"


def name(ebene, text, u, v, z): SCHILDER.append((ebene, text, u, v, z))
def sym(x): return (M - x, M + x)


# ---------------------------------------------------------------- Kennzahlen
def zahlen():
    z = dict(einwohner=51900, bedarf_je_kopf=679 / 65, anteil=.35)          # MWh je Kopf und Jahr wie in Rosenheim
    z["waerme"] = z["einwohner"] * z["bedarf_je_kopf"] * z["anteil"] / 1000  # GWh Fernwärme im Jahr
    z["spitze"] = z["waerme"] * 1000 / 2300                                  # MW bei 2.300 Volllaststunden
    z |= dict(wp=50., cop=3., holz_feuer=12., holz_strom=12 * .23, holz_waerme=12 * .67, elektro=24., abkuehlung=2.5, mittel=38., winter=38 * 53 / 111, niedrig=38 * 28.9 / 111)
    z["aus_fluss"] = z["wp"] * (1 - 1 / z["cop"]); z["wasser"] = z["aus_fluss"] / 4.19 / z["abkuehlung"]
    z["kaelter_winter"], z["kaelter_niedrig"] = (z["aus_fluss"] / 4.19 / z[k] for k in ("winter", "niedrig"))
    z["rechen"] = z["wasser"] / (RECHEN[0] * RECHEN[1]); z["speicher_m3"] = 2 * np.pi * TANK["ri"] ** 2 * TANK["hw"]; z["speicher_mwh"] = z["speicher_m3"] * 1.163 * 45 / 1000
    z["erzeuger"] = z["wp"] + z["holz_waerme"] + z["elektro"]; z["holz_gwh"] = z["holz_feuer"] * 4.5; z["holz_t"] = z["holz_gwh"] / 2.86 * 1000; z["fahrten"] = z["holz_t"] / 21
    z["holz_m3_tag"] = z["holz_feuer"] * 24 / 2.86 * 3; z["bunker_m3"] = (BUNKER[1] - BUNKER[0]) * (BUNKER[3] - BUNKER[2]) * BUNKER[4]; z["bunker_tage"] = z["bunker_m3"] / z["holz_m3_tag"]
    z["holz_waerme_gwh"] = z["holz_gwh"] * .67; z["wp_gwh"] = z["waerme"] - z["holz_waerme_gwh"] - 8; z["wp_strom"] = z["wp_gwh"] / z["cop"]; return z

TANK = dict(r=7.5, ri=7.1, hw=24.5, u=(-65., -47.5), v=8.)
BUNKER = (-11.3, -2.3, 0., 16., 7.)               # u0, u1, v0, v1, Tiefe
RECHEN = (24., 1.8)                               # Einlauf am Kai: Breite, Höhe


# ---------------------------------------------------------------- Hülle
def tonne(f, innen, b, zt, h, mitte, laengs, d, stuecke, n=16, aus=None):
    """Tonnendach als dicke Schale. laengs: 'u' oder 'v'. stuecke: Bereiche entlang der Längsachse; aus(y, z) kürzt sie je Streifen."""
    R = (b * b / 4 + h * h) / (2 * h); a = np.arcsin(b / 2 / R); w = np.linspace(-a, a, n + 1); zm = zt + h - R
    for i in range(n):
        q = Polygon([(mitte + r * np.sin(t), zm + r * np.cos(t)) for r, t in ((R, w[i]), (R, w[i + 1]), (R - d, w[i + 1]), (R - d, w[i]))]); j = Polygon([(mitte + r * np.sin(t), zm + r * np.cos(t)) for r, t in ((R - d, w[i]), (R - d, w[i + 1]), (R - d - .05, w[i + 1]), (R - d - .05, w[i]))])
        y0, y1 = sorted((R * np.sin(w[i]), R * np.sin(w[i + 1]))); zz = zm + min(R * np.cos(w[i]), R * np.cos(w[i + 1]))
        for s in stuecke:
            for x0, x1 in (aus(y0, y1, zz, *s) if aus else [s]):
                nach = (lambda p, z, e: (e, p, z)) if laengs == "u" else (lambda p, z, e: (p, e, z)); zieh(f, q, nach, x0, x1); zieh(innen, j, nach, x0, x1)
    return lambda y: zm + np.sqrt(np.maximum(0, R * R - np.asarray(y, float) ** 2))


def binder(b, zt, h, mitte, laengs, orte, d=.35):
    """Stählerne Bogenbinder unter dem Tonnendach."""
    R = (b * b / 4 + h * h) / (2 * h); a = np.arcsin((b / 2 - .7) / (R - .35)); zm = zt + h - R; w = np.linspace(-a, a, 15); ring = Polygon([(mitte + (R - .35) * np.sin(t), zm + (R - .35) * np.cos(t)) for t in w] + [(mitte + (R - .35 - d) * np.sin(t), zm + (R - .35 - d) * np.cos(t)) for t in w[::-1]])
    for x in orte: zieh("stahl_gruen", ring, (lambda p, z, e: (e, p, z)) if laengs == "u" else (lambda p, z, e: (p, e, z)), x - .09, x + .09)


def bogenflaeche(a, e, z0, zt, h, n=20):
    """Wandfläche mit Bogengiebel: von z0 bis zur Traufe zt, darüber der Bogen mit Stich h."""
    b = e - a; R = (b * b / 4 + h * h) / (2 * h); t = np.linspace(-1, 1, n + 1) * np.arcsin(b / 2 / R); return Polygon([(a, z0), (e, z0)] + [((a + e) / 2 + R * np.sin(x), zt + h - R + R * np.cos(x)) for x in t[::-1]])


TUER = lambda m, z=0., b=1.1, h=2.2: box(m - b / 2, z, m + b / 2, z + h)
TOR = lambda m, b, h, z=0.: bogenform(m - b / 2, m + b / 2, z, z + h, "segment")


def aussen():
    """Außenwände, Dächer und der Rest der Hülle."""
    H = huelle(); weg = set()
    def nimm(was, l=None, b=None, z0=None, n=None):
        for r in H.rufe:
            if r["tief"] == 0 and r["was"] == was and (l is None or (r["a"][1] == l and r["a"][2] == b)) and (z0 is None or r["a"][3] == z0): weg.add(id(r))
    for a in ((78, 34, 0), (70, 26, 30), (12.5, 12.5, 0), (11, 11, 33), (9.6, 9.6, 35.5), (92, 24, 0), (76, 5, 20.6), (92, 20, 0), (76, 4.5, 18), (72, 9, 0), (32, 30, 0), (24, 5, 25), (30, 1, 0), (8.4, 8.4, 0), (42, 17, 0), (32, 15, 0), (34, 15, 0), (46, 17, 0), (23, 4, 4.6)): nimm("quader", *a)
    for w in ("bogen", "sattel", "staffel"): nimm(w)
    nimm("zelt", 34, 15); nimm("zelt", 8.4, 8.4); kern = 0
    # Fenster, die außen verdeckt sind, fallen weg
    for w in H.fen:
        x, z = w["form"].centroid.coords[0]; a, o = w["achse"], w["ort"]
        if a == "v" and w["sg"] < 0 and abs(o + 33) < .5 and abs(x - M) < 15: w["weg"] = True
    # Kesselhaus: Wände 80 cm, zu beiden Maschinenhallen hohe Bögen
    innen_f = [TOR(M + x, 4, 5.4) for x in (-25, 25)] + [bogenform(M + x - 1.5, M + x + 1.5, OG, OG + 5.2, "rund") for x in (-28, -14, -7, 0, 7, 14, 28)]
    innen_h = [TOR(M + x, 4, 5.4) for x in (-4, 18)]
    K = lambda a, e: box(a, 0, e, 30)
    T = (-70.75, -3.25); wand(H, "v", -9, -1, K(*T), .8, ZG, oeff=innen_f); wand(H, "v", 25, 1, K(*T), .8, ZG, oeff=innen_h)
    wand(H, "u", 2, 1, K(-3.75, 19.75), .8, ZG, oeff=[TOR(4, 4.6, 5.4), TOR(12, 4.6, 5.4)]); wand(H, "u", -76, -1, K(-3.75, 19.75), .8, ZG, oeff=[TUER(8, 0, 2, 2.6)])
    with gruppe("Dach"):
        platte("teer", box(-76, -9, 2, 25).difference(box(-71.5, -4.5, -2.5, 20.5)), 29.7, 30); platte("teer", box(-72, -5, -2, 21).difference(box(-63, 5, -11, 11)), 33.7, 34)
        for a, o, s, r in (("v", -5, -1, (-72, -2)), ("v", 21, 1, (-72, -2)), ("u", -72, -1, (-5, 21)), ("u", -2, 1, (-5, 21))): wand(H, a, o, s, box(r[0], 30, r[1], 34), .5, ZG)
        for a, o, s, r in (("v", 4.5, -1, (-64, -10)), ("v", 11.5, 1, (-64, -10))): wand(H, a, o, s, box(r[0], 34, r[1], 36.3), .2, "stahl", None, oeff=[box(x, 34.4, x + 4.6, 35.9) for x in np.arange(-63.5, -12, 5.35)]); zieh("glas", unary_union([box(x, 34.4, x + 4.6, 35.9) for x in np.arange(-63.5, -12, 5.35)]), lambda a, z, e, o=o: (a, e, z), o - s * .1, None)
        for u in (-64, -10.2): kasten("stahl", u, u + .2, 4.5, 11.5, 34, 36.3)
        kasten("blech", -64.2, -9.8, 4.3, 11.7, 36.3, 36.5)
        for u in np.arange(-70, -3, 6.6): kasten("stahl_gruen", u - .15, u + .15, -4.5, 20.5, 32.7, 33.7)
    # Ecktürme: 60 cm, oben offen für die Schornsteine
    for i, tu in enumerate((-77., 3.)):
        for j, tv in enumerate((-10., 26.)):
            for l, z0, z1, f, d in ((12.5, 0, 33, ZG, .6), (11, 33, 35.5, ZG, .5), (9.6, 35.5, 38, "sandstein", .5)):
                for a, m, q in (("u", tu, tv), ("v", tv, tu)):
                    for s in (-1, 1):
                        o = []; hf = l / 2 - (0 if a == "v" else d)
                        if z0 == 0:
                            if a == "u" and tv < 0: o = [box(-11.7, OG, -10.3, OG + 2.4)] if (s > 0) == (i == 0) or i == 1 else []
                            if a == "v" and i == 0 and tv < 0 and s > 0: o = [TUER(tu + 3, OG)]
                            if a == "v" and tv < 0 and s < 0: o = [TUER(tu)]
                            if tv > 0 and a == "u" and ((s > 0) == (i == 0)): o = [TUER(30.5)]
                        wand(H, a, m + s * l / 2, s, box(q - hf, z0, q + hf, z1), d, f, oeff=o)
            with gruppe("Dach"): platte("sandstein", box(tu - 4.8, tv - 4.8, tu + 4.8, tv + 4.8).difference(Polygon([(tu + 2.9 * np.cos(w), tv + 2.9 * np.sin(w)) for w in np.linspace(0, 6.283, 17)[:-1]])), 37.7, 38)
    # Maschinenhalle am Fluss mit Schauseite; die Querhalle durchdringt die Längshalle
    Rq = (225 + 36) / 12; hq = lambda x: 19.5 + 6 - Rq + np.sqrt(Rq * Rq - x * x)
    wand(H, "v", -33, -1, unary_union([box(-83, 0, M - 15, 17), box(M + 15, 0, 9, 17)]), .7, ZG)
    for o, s in ((-83, -1), (9, 1)): wand(H, "u", o, s, bogenflaeche(-33, -9, 0, 17, 4.5).intersection(box(-33, 0, -16.25, 30)), .7, ZG, oeff=[TOR(-25, 4, 5)] if s > 0 else [])
    def gekuerzt(y0, y1, z, a, e):
        if min(y0, y1) >= 9 - 1e-6: return [(a, e)]
        x = 15 if z <= 19.5 else float(np.sqrt(max(0, Rq ** 2 - (z - 19.5 - 6 + Rq) ** 2))); aus = []
        for p, q in ((a, M - x), (M + x, e)):
            if abs(y0 + y1) < 5: aus += [(p, max(p, -75)), (max(p, -75), q)] if False else [(a, -75)] if p == a else [(1, e)]
            else: aus.append((p, q))
        return aus
    with gruppe("Dach"):
        hf = tonne("blech", "putz", 24, 17, 4.5, -21, "u", .2, [(-83, 9)], 20, gekuerzt); binder(24, 17, 4.5, -21, "u", [M + s * x for s in (-1, 1) for x in (16, 21, 26, 31, 36, 41)])
        def oberlicht(u0, u1, v0, v1, z0, z1):
            for a in ((u0, u1, v0, v0 + .1), (u0, u1, v1 - .1, v1), (u0, u0 + .1, v0, v1), (u1 - .1, u1, v0, v1)): kasten("stahl", *a, z0, z1)
            flach("glas_dach", u0, u1, v0, v1, z1); L, q = (u1 - u0, 0) if u1 - u0 > v1 - v0 else (v1 - v0, 1)
            for x in np.linspace(0, L, max(2, round(L / 1.6)) + 1): kasten("stahl", *((u0 + x - .05, u0 + x + .05, v0, v1) if q == 0 else (u0, u1, v0 + x - .05, v0 + x + .05)), z1 - .05, z1 + .05)
        oberlicht(-75, M - 11.5, -23.5, -18.5, 20.6, 22.4); oberlicht(M + 11.5, 1, -23.5, -18.5, 20.6, 22.4)
        tonne("blech", "putz", 30, 19.5, 6, M, "v", .2, [(-43.5, -12)], 24, lambda y0, y1, z, a, e: [(a, -40), (-16, e)] if abs(y0 + y1) < 5 else [(a, e)]); binder(30, 19.5, 6, M, "v", (-42.5, -38.5, -34.5, -30.5, -26.5, -22.5, -18.5, -14.5)); oberlicht(M - 2.5, M + 2.5, -40, -16, 25, 26.8)
        tonne("blech", "putz", 20, 15, 3.8, 35, "u", .2, [(-83, 9)], 16, lambda y0, y1, z, a, e: [(a, -75), (1, e)] if abs(y0 + y1) < 4 else [(a, e)]); binder(20, 15, 3.8, 35, "u", np.arange(-79, 8, 5.)); oberlicht(-75, 1, 32.75, 37.25, 18, 19.6)
        wand(H, "v", -12, 1, bogenflaeche(M - 15, M + 15, float(hf(9)) - .1, 19.5, 6), .5, ZG)
        y = np.linspace(-33, -12, 15); ueber = Polygon([(-33, 17)] + [(t, float(hf(t + 21)) - .05) for t in y] + [(-12, 19.5), (-33, 19.5)]).buffer(0).intersection(box(-33, 17, -12, 19.5))
        for s in (-1, 1): wand(H, "u", M + s * 15, s, ueber, .5, ZG)
    tuer = [TUER(-42, z, 1.4, 2.3) for z in (0, OG, WARTE, SAAL)]
    for s in (-1, 1): wand(H, "u", M + s * 15, s, box(-43.3, 0, -33, 19.5), .6, ZG, oeff=tuer)
    wand(H, "v", -44.1, -1, box(M - 15, 0, M + 15, 19.5), .8, ZG, oeff=[bogenform(M - 1.5, M + 1.5, 0, 4.6, "rund")], toleranz=1.2)
    zieh("sandstein", bogenform(M - 2, M + 2, 0, 5.1, "rund").difference(bogenform(M - 1.5, M + 1.5, 0, 4.6, "rund")), lambda a, z, e: (a, e, z), -44.45, -44.1)
    for s in (-1, 1): kasten("holz_dunkel", M + s * .1, M + s * 1.45, -43.75, -43.68, 0, 2.5)
    kasten("sandstein", M - 3.2, M + 3.2, -46.3, -44.5, -.02, .15)
    with gruppe("Dach"):
        giebel = bogenflaeche(M - 15, M + 15, 19.5, 19.5, 6.6); wand(H, "v", -44.7, -1, giebel, 1.2, ZG); R = (225 + 6.6 ** 2) / 13.2; w = np.linspace(-1, 1, 25) * np.arcsin(15 / R); zieh("sandstein", Polygon([(M + r * np.sin(t), 26.1 - R + r * np.cos(t)) for r, W in ((R + .18, w), (R, w[::-1])) for t in W]), lambda a, z, e: (a, e, z), -44.85, -43.4)
    # Die beiden Türme der Schauseite mit Treppen und Aufzug
    for s in (-1, 1):
        t = M + s * 19.2
        for a, o, q in (("u", t, -40.6), ("v", -40.6, t)):
            for k in (-1, 1): hb = 4.2 - (0 if a == "v" else .6); wand(H, a, o + k * 4.2, k, box(q - hb, 0, q + hb, 27.5), .6, ZG, oeff=(tuer if a == "u" and k == -s else []))
        with gruppe("Dach"):
            e = [(t - 4.8, -45.4), (t + 4.8, -45.4), (t + 4.8, -35.8), (t - 4.8, -35.8)]; koerper("kupfer", [(*p, 27.5) for p in e] + [(t, -40.6, 37)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 2, 1), (0, 3, 2)])
        kasten("stein", t - 3.6, t + 3.6, -44.2, -37, 20, 20.25)
    # Halle zur Stadt und Nebenräume
    wand(H, "v", 45, 1, box(-83, 0, 9, 15), .7, ZG, oeff=[TUER(u) for u in (-66, -53, -40, -26, -12, -4)] + [TOR(-78, 4, 4.6), TOR(5, 4, 4.6)])
    for o, s in ((-83, -1), (9, 1)): wand(H, "u", o, s, bogenflaeche(25, 45, 0, 15, 3.8).intersection(box(32.25, 0, 45, 30)), .7, ZG)
    wand(H, "v", 54, 1, box(-73, 0, -1, 10), .5, ZG, oeff=[TUER(-39, 0, 1.6, 2.4)])
    for o, s in ((-73, -1), (-1, 1)): wand(H, "u", o, s, box(45, 0, 53.5, 10), .5, ZG)
    with gruppe("Dach"): platte("teer", box(-73, 45, -1, 54), 9.7, 10)
    # Büros: Halle mit Staffelgiebeln, Zinnenbau, Walmdachbau
    st = unary_union([box(57 - 17 * (1 - i / 7) / 2 - .3, 11 + 11.5 * i / 7 - .01, 57 + 17 * (1 - i / 7) / 2 + .3, 11 + 11.5 * (i + 1) / 7 + .9) for i in range(7)] + [box(48.5, 0, 65.5, 11)])
    with gruppe("Dach"):
        for i in range(7):
            q = 8.5 * (1 - i / 7) + .3; p = 8.5 * (1 - (i + 1) / 7) + .3 if i < 6 else 0; zo = 11 + 11.5 * (i + 1) / 7 + .9
            for v in (-45, -3):
                for a, e in ((-q, -p), (p, q)) if i < 6 else ((-q, q),): kasten("putz_aussen", 57 + a, 57 + e, v - .45, v + .45, zo, zo + .08)
    wand(H, "v", -45.4, -1, st, .8, "ziegel_hell", oeff=[bogenform(55.9, 58.1, 0, 3.2, "spitz")]); wand(H, "v", -2.6, 1, st, .8, "ziegel_hell", oeff=[bogenform(55.9, 58.1, 0, 3.2, "spitz")])
    for w in H.fen:
        x = w["form"].centroid.x
        if w["achse"] == "u" and w["sg"] > 0 and abs(w["ort"] - 65.5) < .5 and -37 < x < -3: w["weg"] = True
        if w["achse"] == "u" and ((w["sg"] < 0 and abs(w["ort"] - 65.5) < .5) or (w["sg"] > 0 and abs(w["ort"] - 48.5) < .5)): w["weg"] = True
    wand(H, "u", 48.5, -1, box(-44.6, 0, -3.4, 11), .5, "ziegel_hell", oeff=[TUER(-30, 0, 2, 2.5), TUER(-12, OG, 1.6, 2.3)]); wand(H, "u", 65.5, 1, box(-44.6, 0, -3.4, 11), .5, "ziegel_hell", oeff=[TUER(-20.3, 0, 1.6, 2.4), TUER(-12, OG, 1.6, 2.3)])
    with gruppe("Dach"):
        for s in (-1, 1): zieh("dachziegel", Polygon([(57 + s * 9, 11 - .68), (57, 22.5), (57, 22.2), (57 + s * 9, 11 - .98)]), lambda a, z, e: (a, e, z), -44.6, -3.4); zieh("holz", Polygon([(57 + s * 8, 11.3), (57, 22.1), (57, 22.0), (57 + s * 8, 11.2)]), lambda a, z, e: (a, e, z), -44.6, -3.4)
        for v in np.arange(-41.5, -4, 5.2):
            for s in (-1, 1): walze("holz_dunkel", (57 + s * 8, v, 11.2), (57, v, 21.9), .16, n=4)
            walze("holz_dunkel", (49, v, 11.2), (65, v, 11.2), .14, n=4); walze("holz_dunkel", (57, v, 11.2), (57, v, 21.8), .1, n=4)
    for a, o, s, q, oe in (("v", -36, -1, (33.5, 48.5), []), ("v", -4, 1, (33.5, 48.5), [TUER(44)]), ("u", 33.5, -1, (-35.6, -4.4), [box(-13.4, OG, -10.6, OG + 2.4)])): wand(H, a, o, s, box(q[0], 0, q[1], 7.5), .4, "ziegel_hell", oeff=oe)
    for a, o, s, q, oe in (("v", -37, -1, (65.5, 80.5), []), ("v", -3, 1, (65.5, 80.5), [TUER(73, 0, 1.5, 2.3)]), ("u", 80.5, 1, (-36.6, -3.4), [])): wand(H, a, o, s, box(q[0], 0, q[1], 10.5), .4, "ziegel_hell", oeff=oe)
    with gruppe("Dach"):
        platte("teer", box(33.5, -36, 48.5, -4), 7.2, 7.5); e = [(65, -37.5), (81, -37.5), (81, -2.5), (65, -2.5)]; a, b = (73, -29.5), (73, -10.5); P = [(*p, 10.5) for p in e] + [(*a, 17.5), (*b, 17.5)]; koerper("dachziegel", P, [(0, 1, 4), (1, 2, 5), (1, 5, 4), (2, 3, 5), (3, 0, 4), (3, 4, 5), (0, 2, 1), (0, 3, 2)])
    for a, o, s, q in (("v", 21.5, -1, (39, 85)), ("v", 38.5, 1, (39, 85)), ("u", 39, -1, (21.9, 38.1)), ("u", 85, 1, (21.9, 38.1))): wand(H, a, o, s, box(q[0], 0, q[1], 8), .4, ZG, oeff=[TOR(50.5, 3.6, 4.4)] if (a, s) == ("v", -1) else [])
    with gruppe("Dach"): platte("teer", box(39, 21.5, 85, 38.5), 7.7, 8)
    # Glasgang zum Hauptbau
    kasten("stein", 9.25, 33.8, -14, -10, 4.6, OG); kasten("blech", 9.25, 33.8, -14.1, -9.9, 8, 8.2)
    for v in (-14, -10): zieh("glas", box(9.25, OG, 33.5, 8), lambda a, z, e, v=v: (a, v, z), 0, None); [kasten("sprossen", u - .05, u + .05, v - .05, v + .05, OG, 8) for u in np.arange(9.4, 33.6, 1.72)]
    # Alles Übrige der Außenform, Gesimse als Ring
    farbe = {G.ZIEGEL: ZG, "#96472f": "ziegel_dunkel", G.SAND: "sandstein", G.HELL: "putz_aussen", G.PUTZ: "putz_hell", G.KLINKER: "klinker", G.BLECH: "blech", G.KUPFER: "kupfer", G.STAHL: "stahl", G.ROT: "dachziegel", G.TEER: "teer", "#b0603f": "ziegel_hell", "#5f8f6c": "gruen", "#3d3a38": "russ", "#7c8b86": "trafo", "#8a5a3c": "isolator", "#7d3a2c": "kran_rot"}
    def oben(r): z = max(p[:, 2].max() for p, _ in r["fl"]); return z
    i = 0
    while i < len(H.rufe):
        r = H.rufe[i]; j = i + 1
        while j < len(H.rufe) and H.rufe[j]["tief"] > r["tief"]: j += 1
        if id(r) not in weg:
            a = r["a"]; c = oben(r) if r["fl"] else 0
            if r["was"] == "band":
                o, l, b, z0, z1, f = a[:6]; d = a[6] if len(a) > 6 else r["k"].get("d", .2); dr = o[2] % 180 == 90 if len(o) > 2 else False; l, b = (b, l) if dr else (l, b); innenr = box(o[0] - l / 2, o[1] - b / 2, o[0] + l / 2, o[1] + b / 2); ring = innenr.buffer(d, join_style=2).difference(innenr)
                if abs(o[1] + 21) < .1 and l == 92: ring = ring.difference(box(M - 15, -50, M + 15, -30))
                platte(farbe[f], ring, z0, z1)
            else:
                for q in H.rufe[i:j]:
                    if not q["fl"]: continue
                    nach = {}
                    for p, f in q["fl"]: nach.setdefault(f, []).append(p)
                    for f, ps in nach.items():
                        P, T = [], []
                        for p in ps: k = len(P); P += list(p); T += [(k, k + n, k + n + 1) for n in range(1, len(p) - 1)]
                        with gruppe("Dach" if c > 12 and r["was"] in ("zinnen",) else "Bau"): koerper(farbe[f], P, T)
        i = j
    for w in H.fen:
        if not w.get("weg") and w["rahmen"]: kern += 1
    return kern


# ---------------------------------------------------------------- Decken, Trennwände, Treppen
def trenn(u0, v0, u1, v1, z0, z1, oeff=(), f="innenwand", d=.2):
    """Innenwand längs u oder v; oeff: Türmitten (Lage, Breite, Höhe) in Laufrichtung."""
    if abs(u1 - u0) > abs(v1 - v0): zieh(f, box(u0, z0, u1, z1).difference(unary_union([box(m - b / 2, z0, m + b / 2, z0 + h) for m, b, h in oeff])) if oeff else box(u0, z0, u1, z1), lambda a, z, e: (a, e, z), v0 - d / 2, v0 + d / 2)
    else: zieh(f, box(v0, z0, v1, z1).difference(unary_union([box(m - b / 2, z0, m + b / 2, z0 + h) for m, b, h in oeff])) if oeff else box(v0, z0, v1, z1), lambda a, z, e: (e, a, z), u0 - d / 2, u0 + d / 2)


GRUNDFLAECHE = unary_union([box(-82.9, -32.9, 8.9, -9), box(-76, -9, 2, 25), box(-82.9, 25, 8.9, 44.9), box(-73, 44.9, -1, 54), box(M - 15, -44, M + 15, -33), box(33.6, -36, 65.5, -4), box(48.5, -45, 65.5, -3), box(65.5, -37, 80.5, -3), box(39, 21.5, 85, 38.5)] + [box(M + s * 19.2 - 4, -44.6, M + s * 19.2 + 4, -36.6) for s in (-1, 1)])
SCHACHT = [box(M + s * 29 - 3.5, -22.2, M + s * 29 + 3.5, -18.6) for s in (-1, 1)]      # Blick ins Untergeschoss
GRUBE = box(M - 3.9, -22.1, M + 3.9, -19.9)
def boeden():
    halle = unary_union([box(-82.3, -32.3, 8.3, -9.05), box(M - 14.4, -43.3, M + 14.4, -32.2)]); ug = unary_union([box(-80, -32.3, 6, -9.6), box(M - 14.4, -43.3, M + 14.4, -32.2)])
    platte("fliesen", halle.difference(unary_union(SCHACHT + [GRUBE])), -.4, 0); b = BUNKER; platte("beton", box(-75.2, -8.95, 1.2, 24.95).difference(box(b[0], b[2], b[1], b[3])), -.4, 0); platte("beton", box(-82.3, 25.05, 8.3, 44.3), -.4, 0); platte("beton", box(-72.5, 44.3, -1.5, 53.5), -.4, 0)
    [platte("beton", box(tu - 5.65, tv - 5.65, tu + 5.65, tv + 5.65), -.4, 0) for tu in (-77, 3) for tv in (-10, 26)]; platte("parkett", box(49, -44.6, 65, -3.4), -.4, 0); platte("fliesen", box(33.9, -35.6, 48.5, -4.4), -.4, 0); platte("parkett", box(65.5, -36.6, 80.1, -3.4), -.4, 0); platte("beton", box(39.4, 21.9, 84.6, 38.1), -.4, 0)
    platte("stein", GRUNDFLAECHE.difference(unary_union(SCHACHT + [GRUBE, box(b[0], b[2], b[1], b[3])])), -.38, -.03)      # Sohle, zugleich Schwellen in den Türen
    for a in [(M + s * 14.3, M + s * 15.7, -42.8, -41.2, z) for s in (-1, 1) for z in (OG, WARTE, SAAL)] + [(48.4, 49.1, -12.9, -11.1, OG), (64.9, 65.6, -12.9, -11.1, OG)] + [(M + x - 1.55, M + x + 1.55, -10.05, -8.15, OG) for x in (-28, -14, -7, 0, 7, 14, 28)]: kasten("stein", *a[:4], a[4] - .2, a[4] - .005)
    for x in (0, 7, 14, 28): gelaender(M + x - 1.5, -8.25, M + x + 1.5, -8.25, OG)
    # Untergeschoss unter der Halle am Fluss, Gang zur Stadtseite, Holzbunker
    with gruppe("UG"):
        gang = box(-36, -9.9, -32, 27); alles = unary_union([ug, gang]); platte("beton", alles.buffer(.4, join_style=2), UG - .4, UG); platte("beton", alles.buffer(.4, join_style=2).difference(alles), UG, -.4)
        q = box(*[b[i] for i in (0, 2, 1, 3)]); platte("beton", q.buffer(.4, join_style=2), -b[4] - .4, -b[4]); platte("beton", q.buffer(.4, join_style=2).difference(q), -b[4], -.02)
        kan = box(-37 - 12, -59.6, -37 + 12, -43.3); platte("beton", kan, UG - .4, UG);  platte("beton", kan.buffer(.4, join_style=2).difference(unary_union([kan, box(-49, -62, -25, -59)])), UG, -2.7)
        platte("beton", GRUBE.buffer(.3, join_style=2).difference(GRUBE), -2.6, -.4); platte("beton", GRUBE.buffer(.3, join_style=2), -2.8, -2.6)
        platte("flusswasser", box(-49, -59.5, -25, -38), -3.35)
    with gruppe("Kanaldecke"): platte("beton", kan, -3.1, -2.7)
    with gruppe("Erde"):      # nur in den Schnitten zu sehen
        raus = unary_union([alles.buffer(.4, join_style=2), q.buffer(.4, join_style=2)]); platte("erde", box(-300, -59.6, 300, 200).difference(raus), -2.7, -.5); platte("erde", box(-300, -59.6, 300, 200).difference(unary_union([raus, kan.buffer(.4, join_style=2)])), -7.25, -2.7)
    # Schauseite: vier Geschosse hinter der Fassade
    for z, f in ((OG, "parkett"), (WARTE, "parkett"), (SAAL, "parkett")): platte(f, box(M - 14.4, -43.3, M + 14.4, -33.4), z - .3, z)
    for s in (-1, 1):
        t = M + s * 19.2; treppe(t - 3.5, t + 3.5, -39.6 if s > 0 else -40.2, -37.1, (0, OG, WARTE, SAAL, 20.2)); platte("stein", box(t - 3.6, -44.2, t + 3.6, -37), -.4, 0)
        for z in (OG, WARTE, SAAL): platte("stein", box(t - 3.6, -44.2, t + 3.6, -39.7 if s > 0 else -40.3).difference(box(t + 1.2, -43.9, t + 3.4, -41.5) if s > 0 else Polygon()), z - .2, z)
    t = M + 19.2; [kasten("glas_hell", *a, 0, 19.5) for a in ((t + 1.1, t + 1.2, -44, -41.4), (t + 1.2, t + 3.5, -41.4, -41.3))]; kasten("stahl", t + 1.35, t + 3.35, -43.8, -41.6, .1, 2.4)
    # Nebenräume zur Stadt
    platte("linoleum", box(-72.5, 45, -1.5, 53.5), OG - .3, OG)
    # Büros: Obergeschosse auf einer Höhe mit dem Glasgang
    platte("parkett", box(49, -17, 65, -3.4), OG - .3, OG); platte("parkett", unary_union([box(49, -44.6, 51.6, -17), box(62.4, -44.6, 65, -17)]), OG - .3, OG); platte("parkett", box(65.5, -36.6, 80.1, -3.4).difference(box(66, -24.9, 71.9, -21.9)), OG - .3, OG); platte("putz", box(65.9, -36.6, 80.1, -3.4), 9.9, 10.1)
    platte("parkett", box(33.9, -14.4, 48.5, -9.6), OG - .3, OG); gelaender(33.9, -14.4, 48.4, -14.4, OG); gelaender(38, -9.6, 48.4, -9.6, OG); treppe_gerade("stein", 34.1, 37.6, -9.6, -4.6, OG)
    # Galerie in der Maschinenhalle, Brücken von der Schauseite
    for s in (-1, 1):
        a, e = sorted((M + s * 12.3, M + s * 14.3)); platte("stahlrost", box(a, -33.4, e, -10), OG - .2, OG); [gelaender(x, -33.3, x, -12.4, OG) for x in (a, e)]; [kasten("stahl_gruen", (a + e) / 2 - .15, (a + e) / 2 + .15, v - .15, v + .15, 0, OG - .2) for v in (-29, -23.5, -18, -12.3)]
    platte("stahlrost", box(M - 33.6, -12.4, M + 33.6, -10), OG - .2, OG); [gelaender(M + a, -12.4, M + e, -12.4, OG) for a, e in ((-33.6, -14.3), (-12.3, 12.3), (14.3, 33.6))]; [kasten("stahl_gruen", M + x - .15, M + x + .15, -12.5, -12.2, 0, OG - .2) for x in (-32, -26, -20, 20, 26, 32, -6, 0, 6)]
    platte("stein", box(-3.5, -12.4, 9.3, -9.6), OG - .3, OG); platte("stein", box(-82.6, -12.4, -70.5, -4.4).difference(box(-78.7, -11.7, -75.3, -8.3)), OG - .3, OG)
    # Steg im Kesselhaus von der Galerie zum Aussichtsaufzug
    platte("stahlrost", box(-71, -8.2, -38, -5.9), OG - .2, OG); gelaender(-70.7, -5.9, -38, -5.9, OG); platte("stahlrost", box(-75.2, -3.7, -70.7, -2), OG - .2, OG); platte("stahlrost", box(-72.5, -5.9, -70.7, -2), OG - .2, OG)


def treppe_gerade(f, u0, u1, v0, v1, h):
    n = round(h / .18); [kasten(f, u0 + .3, u1 - .9, v1 + (v0 - v1) * i / n, v1 + (v0 - v1) * (i + 1) / n, max(0, h * (i + 1) / n - .35), h * (i + 1) / n) for i in range(n)]


# ---------------------------------------------------------------- Technik
def waermepumpe(s):
    """Eine CO2-Großwärmepumpe mit 25 MW. s = -1 steht im Südflügel, 1 im Nordflügel."""
    U = lambda x: M + s * x; w = lambda f, a, e, r, r1=None, n=16: walze(f, (U(a[0]), a[1], a[2]), (U(e[0]), e[1], e[2]), r, r1, n); R = lambda f, r, *p: rohr(f, r, *[(U(a), b, c) for a, b, c in p]); K = lambda f, a, e, *q: kasten(f, U(a), U(e), *q)
    # Verdampfer, 17 m lang, am Fluss unter den Fenstern
    w("kalt", (19, -29.5, 2.5), (36, -29.5, 2.5), 1.45, n=20); [w("stahl", (x, -29.5, 2.5), (x + .15, -29.5, 2.5), 1.6, n=20) for x in (19.9, 24, 28, 32, 35)]; w("kalt", (36, -29.5, 2.5), (36.8, -29.5, 2.5), 1.45, .8, 20); w("kalt", (19, -29.5, 2.5), (18.2, -29.5, 2.5), 1.45, .8, 20); [K("beton", x - .3, x + .3, -30.7, -28.3, 0, 1.3) for x in (21.5, 27.5, 33.5)]
    # Gaskühler: geben die Wärme an das Fernwärmewasser ab
    for v, z in ((-25.6, 1.3), (-25.6, 3.3), (-24, 1.3), (-24, 3.3)): w("warm", (20, v, z), (31.5, v, z), .72); [w("stahl", (x, v, z), (x + .12, v, z), .85) for x in (20.4, 31)]
    [K("stahl_gruen", x - .1, x + .1, -26.6, -23, 0, 4.2) for x in (22.5, 29)]
    # Verdichter mit Motor und Expander auf dem Maschinentisch
    K("beton", 34.3, 43.6, -26.4, -21, 0, 1.2); w("maschine", (35, -23.7, 2.9), (38.6, -23.7, 2.9), 1.15, n=20); w("maschine", (38.9, -23.7, 2.9), (41.2, -23.7, 2.9), 1.5, n=20); w("maschine", (41.2, -23.7, 2.9), (42.6, -23.7, 2.9), 1.5, .8, 20); w("stahl", (38.6, -23.7, 2.9), (38.9, -23.7, 2.9), 1.3, n=20); [K("stahl", x, x + .5, -24.6, -22.8, 1.2, 2) for x in (35.6, 37.8, 39.8)]
    w("kalt", (41.4, -30, .3), (41.4, -30, 7.2), 1.1); w("kalt", (41.4, -30, 7.2), (41.4, -30, 7.8), 1.1, .3)                          # CO2-Behälter
    R("kalt", .32, (30, -29.5, 3.9), (30, -29.5, 6.2), (40, -29.5, 6.2), (40, -23.7, 6.2), (40, -23.7, 4.2)); R("warm", .28, (38.9, -25, 3), (33, -25, 3), (33, -24.8, 2.3), (31.4, -24.8, 2.3)); R("kalt", .25, (20.6, -25, 4), (20.6, -25, 5.4), (20.6, -29.5, 5.4), (20.6, -29.5, 3.9))
    # Anschlüsse ins Untergeschoss: Flusswasserkreis blau, Fernwärme rot
    R("wasser_kalt", .5, (18.2, -29.5, 2.5), (17, -29.5, 2.5), (17, -29.5, UG + 2)); R("wasser_kalt", .5, (36.8, -29.5, 2.5), (38.2, -29.5, 2.5), (38.2, -29.5, UG + 2)); R("fern_rot", .38, (20, -24.8, 1.3), (18.3, -24.8, 1.3), (18.3, -24.8, UG + 3.2)); R("fern_blau", .38, (31.5, -24, 1.3), (32.6, -24, 1.3), (32.6, -24, UG + 3.2))
    for i in range(7): K("schrank", 19 + 1.1 * i, 20 + 1.1 * i, -15.2, -14.4, 0, 2.2)
    b = SCHACHT[0 if s < 0 else 1].bounds; gelaender(b[0], b[1], b[2], b[1], 0); gelaender(b[0], b[3], b[2], b[3], 0); gelaender(b[0], b[1], b[0], b[3], 0); gelaender(b[2], b[1], b[2], b[3], 0)


def kran(u, v0, v1, z, f="kran_gelb"):
    """Laufkran quer zur Halle bei u."""
    for d in (-1.1, 1.1): kasten(f, u + d - .25, u + d + .25, v0, v1, z, z + 1); 
    for v in (v0, v1 - .6): kasten(f, u - 1.9, u + 1.9, v, v + .6, z - .3, z + .2)
    m = (v0 + v1) / 2; kasten("stahl", u - 1.2, u + 1.2, m - 1, m + 1, z + 1, z + 1.8); walze("stahl", (u, m, z + 1), (u, m, z - 2.6), .05, n=4); kasten("stahl", u - .25, u + .25, m - .15, m + .15, z - 3.2, z - 2.6)


def dampfmaschine():
    """Die alte Dampfmaschine von 1900 mit Schwungrad und Generator, als Denkmal in der Vierung."""
    c = (M, 1.3)
    def rad(r0, r1, v0, v1, f): zieh(f, Polygon([(c[0] + r1 * np.cos(w), c[1] + r1 * np.sin(w)) for w in np.linspace(0, 2 * np.pi, 37)[:-1]]).difference(Polygon([(c[0] + r0 * np.cos(w), c[1] + r0 * np.sin(w)) for w in np.linspace(0, 2 * np.pi, 37)[:-1]])), lambda a, z, e: (a, e, z), v0, v1)
    rad(3.0, 3.4, -21.4, -20.6, "eisen_rot"); rad(.05, .5, -21.5, -20.5, "eisen_rot"); [walze("eisen_rot", (c[0] + .4 * np.cos(w), -21, c[1] + .4 * np.sin(w)), (c[0] + 3.1 * np.cos(w), -21, c[1] + 3.1 * np.sin(w)), .12, n=6) for w in np.arange(8) * np.pi / 4]
    walze("stahl", (M, -26.4, 1.3), (M, -16, 1.3), .22); rad(1.5, 2.3, -24.2, -22.6, "eisen_gruen"); rad(.2, 1.4, -24, -22.8, "messing")                    # Welle, Generator
    for v in (-25.7, -17.2):
        kasten("eisen_gruen", M - 11.5, M + 1, v - .7, v + .7, 0, .75); walze("eisen_gruen", (M - 11, v, 1.5), (M - 7.6, v, 1.5), .85, n=18); walze("messing", (M - 11.1, v, 1.5), (M - 11, v, 1.5), .95, n=18); walze("messing", (M - 7.6, v, 1.5), (M - 7.5, v, 1.5), .95, n=18); walze("stahl", (M - 7.5, v, 1.5), (M - 4.6, v, 1.5), .11); kasten("eisen_gruen", M - 5, M - 4, v - .4, v + .4, .75, 1.9); walze("stahl", (M - 4.2, v, 1.5), (M - .1, v, 1.6), .13); walze("eisen_gruen", (M - 9.3, v, 2.3), (M - 9.3, v, 3.1), .3); rohr("messing", .16, (M - 9.3, v, 3.1), (M - 9.3, v, 3.9), (M - 9.3, -21.4, 3.9)) 
    g = GRUBE.bounds; [gelaender(*a, 0, f="messing") for a in ((M - 12.1, -27.2, M + 4.6, -27.2), (M - 12.1, -15.6, M + 4.6, -15.6), (M - 12.1, -27.2, M - 12.1, -15.6), (M + 4.6, -27.2, M + 4.6, -15.6))]
    # Turbogenerator von 1931, zweite Generation
    kasten("fliesen", M + 6.2, M + 11.6, -26, -16.4, 0, .5); walze("eisen_gruen", (M + 8.9, -25.4, 1.9), (M + 8.9, -22.4, 1.9), 1.2, 1.35, 18); walze("messing", (M + 8.9, -22.4, 1.9), (M + 8.9, -22.1, 1.9), 1.0, n=18); walze("eisen_gruen", (M + 8.9, -22.1, 1.9), (M + 8.9, -18, 1.9), 1.25, n=18); walze("eisen_gruen", (M + 8.9, -18, 1.9), (M + 8.9, -17, 1.9), .7, n=14); kasten("eisen_gruen", M + 7.8, M + 10, -25.2, -17.4, .5, 1)


def kesselhaus():
    for u in TANK["u"]:
        v, r = TANK["v"], TANK["r"]; walze("speicher", (u, v, .46), (u, v, 25.4), r, n=40); walze("speicher", (u, v, 25.4), (u, v, 26.8), r, .6, 40); walze("beton", (u, v, 0), (u, v, .4), r + .3, n=40)
        for z in (5.2, 10.3, 15.4, 20.5, 25.2): walze("messing", (u, v, z), (u, v, z + .22), r + .06, n=40)
        for i in range(40): w = -1.9 + i * .12; a, e = (u + (r + .55) * np.cos(w), v + (r + .55) * np.sin(w)), (u + (r + .55) * np.cos(w + .12), v + (r + .55) * np.sin(w + .12)); z = .6 + 24.6 * i / 40; walze("stahl", (*a, z), (*e, z + .6), .45, n=4)
        rohr("fern_rot", .35, (u + 3, v + r - .6, 24), (u + 3, v + r + 1.1, 24), (u + 3, v + r + 1.1, 1), (u + 3, 26, 1)); rohr("fern_blau", .35, (u - 3, v + r - .8, 1), (u - 3, 26, 1))
    # Alter Kessel, Front aus Ziegeln mit eisernen Türen
    kasten("ziegel_dunkel", -37.5, -29, 15.5, 23.6, 0, 9); kasten("sandstein", -37.8, -28.7, 15.2, 23.9, 9, 9.5)
    for u in (-35.4, -31.1):
        walze("eisen_gruen", (u, 15.5, 6.2), (u, 15.1, 6.2), 1.15, n=20); walze("messing", (u, 15.1, 6.2), (u, 15, 6.2), .35); [kasten("eisen_gruen", u + x - .6, u + x + .6, 15.35, 15.5, z, z + 1) for x in (-.8, .8) for z in (1.1, 2.8)]
    walze("eisen_gruen", (-36.5, 19.5, 10.8), (-30, 19.5, 10.8), 1.2, n=18)
    # Holzkessel mit Bühnen, Filter und Rauchrohr zum Schornstein
    kasten("kessel", -26.5, -16, 1.5, 11, 2.2, 20.5); kasten("kessel", -25, -17.5, 2.5, 10, 20.5, 22.5); koerper("kessel", [(-26, 2, 2.2), (-16.5, 2, 2.2), (-16.5, 10.5, 2.2), (-26, 10.5, 2.2), (-23, 5, .6), (-19.5, 5, .6), (-19.5, 7.5, .6), (-23, 7.5, .6)], [(0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 6, 5), (2, 3, 6), (3, 7, 6), (3, 0, 7), (0, 4, 7), (4, 5, 6), (4, 6, 7), (0, 2, 1), (0, 3, 2)])
    [kasten("stahl_gruen", u - .25, u + .25, v - .25, v + .25, 0, 22.8) for u in (-27.2, -15.3) for v in (.8, 11.7)]
    for z in (5.2, 10.4, 15.6, 20.6):
        platte("stahlrost", box(-28.6, -.6, -14, 13).difference(box(-26.8, 1.2, -15.7, 11.3)), z - .12, z); [gelaender(*a, z) for a in ((-28.6, -.6, -14, -.6), (-28.6, 13, -14, 13), (-28.6, -.6, -28.6, 13))]
    for i in range(4): zieh("stahl", Polygon([(-.4, 5.2 * i), (-.1, 5.2 * i), (3.2 - .1, 5.2 * i + 5.2), (3.2 - .4, 5.2 * i + 5.2)]), (lambda a, z, e: (-27.9 + 1.15 * 0 + e, 1 + a * 2.6, z)), -.5, .3)
    kasten("eisen_gruen", -27, -26.5, 4.6, 7.8, 2.8, 4.8); walze("glut", (-27.05, 6.2, 3.8), (-26.98, 6.2, 3.8), .5)
    for i in range(3): koerper("filter", [(x, y, z) for z, d in ((4, .4), (7, 1.5)) for x, y in ((-25.5 + 3.4 * i - d, 19 - d), (-25.5 + 3.4 * i + d, 19 - d), (-25.5 + 3.4 * i + d, 19 + d), (-25.5 + 3.4 * i - d, 19 + d))], [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [t for k in range(4) for t in ((k, (k + 1) % 4, 4 + k), ((k + 1) % 4, 4 + (k + 1) % 4, 4 + k))])
    kasten("filter", -27.2, -17, 17.3, 20.7, 7, 15); [kasten("stahl_gruen", u - .15, u + .15, v - .15, v + .15, 0, 7) for u in (-27, -17.2) for v in (17.5, 20.5)]
    rohr("rauchrohr", .75, (-21, 9, 21.5), (-21, 19, 21.5), (-21, 19, 15)); rohr("rauchrohr", .75, (-17, 19, 13), (-13, 19, 13), (-13, 21.5, 13), (3, 21.5, 25) if False else (-13, 21.5, 25), (3, 21.5, 25), (3, 26, 25), (3, 26, 60.5))
    # Holzbunker mit Kran, zwei Tore für Lastwagen
    b = BUNKER; trenn(-12.2, -8.2, -12.2, 24.2, 0, 22, [(-5, 1.2, 2.2)], "putz", .3)
    g = lambda u, v: -b[4] + 4.2 + 1.5 * np.sin(u * .7 + 1) * np.cos(v * .45) + (b[1] - u) * -.05; U, V = np.linspace(b[0], b[1], 10), np.linspace(b[2], b[3], 14); P = [(u, v, g(u, v)) for u in U for v in V] + [(u, v, -b[4]) for u in U for v in V]; n, m, N = len(U), len(V), len(U) * len(V); T = []
    for i in range(n - 1):
        for j in range(m - 1): a = i * m + j; T += [(a, a + m, a + 1), (a + 1, a + m, a + m + 1), (N + a, N + a + 1, N + a + m), (N + a + 1, N + a + m + 1, N + a + m)]
    rand = [i * m for i in range(n)] + [(n - 1) * m + j for j in range(1, m)] + [i * m + m - 1 for i in range(n - 2, -1, -1)] + [j for j in range(m - 2, 0, -1)]
    for a, e in zip(rand, rand[1:] + rand[:1]): T += [(a, N + a, e), (e, N + a, N + e)]
    with gruppe("UG"): koerper("hackschnitzel", P, T)
    gelaender(b[0], b[2] - .1, b[1], b[2] - .1, 0); gelaender(b[0], b[3] + .1, b[1], b[3] + .1, 0)
    for v in (-2, 18): kasten("kran_gelb", -11.9, .9, v - .3, v + .3, 15.5, 16.2)
    for u in (-9, -5): kasten("kran_gelb", u - .3, u + .3, -2, 18, 16.2, 17)
    kasten("stahl", -8.6, -5.4, 6, 9, 17, 18); walze("stahl", (-7, 7.5, 17), (-7, 7.5, 4), .06, n=4); [walze("eisen_rot", (-7, 7.5, 4), (-7 + 1.3 * np.cos(w), 7.5 + 1.3 * np.sin(w), 1.6), .35, .12, 6) for w in np.arange(5) * 1.2566]
    rohr("kessel", .7, (-11.8, 6.2, 12), (-14.5, 6.2, 9), (-16, 6.2, 6.5)); kasten("stahl", -14, -11.9, 4.9, 7.5, 12, 14)
    for v in (4, 12): kasten("tor_gruen", 1.35, 1.5, v - 2.3, v + 2.3, 3.6, 5.3)
    # Aussichtsaufzug im Südwestturm
    with gruppe("Aufzug"):
        for x, y in ((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)): kasten("stahl", -77 + x - .1, -77 + x + .1, -10 + y - .1, -10 + y + .1, 0, 56)
        for z in np.arange(3, 56, 4.): platte("stahl", box(-78.6, -11.6, -75.4, -8.4).difference(box(-78.4, -11.4, -75.6, -8.6)), z, z + .15)
        walze("glas_hell", (-77, -10, 57.2), (-77, -10, 60.2), 1.9, n=20); walze("messing", (-77, -10, 56.9), (-77, -10, 57.2), 2, n=20); walze("messing", (-77, -10, 60.2), (-77, -10, 60.6), 2, 1.2, 20)
    with gruppe("Ausgefahren"): walze("stahl", (-77, -10, 57), (-77, -10, 61.9), .9, n=12); walze("messing", (-77, -10, 61.9), (-77, -10, 62.2), 2, n=24); walze("glas_hell", (-77, -10, 62.2), (-77, -10, 65.2), 1.9, n=24); walze("messing", (-77, -10, 65.2), (-77, -10, 65.7), 2, 1.1, 24); [walze("messing", (-77 + 1.88 * np.cos(w), -10 + 1.88 * np.sin(w), 62.2), (-77 + 1.88 * np.cos(w), -10 + 1.88 * np.sin(w), 65.2), .05, n=4) for w in np.arange(12) * np.pi / 6]; [walze(f, (-77 + x, -10 + y, 62.2), (-77 + x, -10 + y, 63.9), .22, .16, 6) for f, x, y in (("auto_rot", .8, -.9), ("auto_blau", -.2, -1.2), ("auto_grau", -1, .5))]


def halle_stadt():
    for u, t in ((-69.5, [(40, 1.2, 2.2)]), (-54.5, [(40, 2.4, 3)]), (-21, [(40, 2.4, 3)])): trenn(u, 25.1 if u > -69 else 32.4, u, 44.3, 0, 7, t)
    # Notstrom: zwei Dieselaggregate, Abgas in den Schornstein darüber
    for v in (35.5, 40.5): kasten("maschine", -81, -75.5, v - .9, v + .9, .4, 2.4); kasten("kessel", -75.3, -72.5, v - .7, v + .7, .4, 2); kasten("beton", -81.3, -72.2, v - 1.2, v + 1.2, 0, .4); rohr("rauchrohr", .25, (-79, v, 2.4), (-79, v, 5.5), (-79, 31, 5.5), (-77.5, 29, 5.5), (-77.5, 29, 34), (-77, 26, 38), (-77, 26, 60.5))
    # Werkstatt und Lager
    for i in range(3): kasten("holz", -67.5 + 4.2 * i, -64.5 + 4.2 * i, 26.3, 27.2, .8, .92); kasten("schrank", -67.3 + 4.2 * i, -64.7 + 4.2 * i, 26.4, 27.1, 0, .8)
    kasten("maschine", -66.5, -63, 31, 32.2, .0, 1.3); kasten("maschine", -60.5, -58.5, 31, 33, 0, 2.1)
    for i in range(3):
        v = 37.2 + 2.6 * i
        for z in (0, 1.4, 2.8): kasten("stahl", -68.5, -57, v - .45, v + .45, z + .1, z + .18); [kasten("kiste", -68.2 + 1.9 * k, -66.9 + 1.9 * k, v - .38, v + .38, z + .18, z + .18 + .6 + .25 * ((k * 7 + i * 3 + int(z)) % 3)) for k in range(6)]
        [kasten("kran_gelb", u - .05, u + .05, v - .45, v + .45, 0, 4.1) for u in (-68.5, -62.75, -57)]
    # Fernwärme: Sammler, fünf Netzpumpen, Druckhaltung
    for z, v, f in ((3.6, 28, "fern_rot"), (2.2, 29.4, "fern_blau")): walze(f, (-53, v, z), (-23, v, z), .55, n=16); [walze("stahl", (u, v, z), (u + .15, v, z), .68, n=16) for u in (-52, -44, -36, -28)]; [kasten("stahl_gruen", u - .1, u + .1, v - .1, v + .1, 0, z - .5) for u in (-50, -40, -30)]
    for i in range(5): u = -50 + 5.2 * i; kasten("beton", u - 1, u + 1, 32.5, 37, 0, .5); walze("maschine", (u, 34.6, 1.35), (u, 36.8, 1.35), .65); walze("fern_blau", (u, 33, 1.35), (u, 34.3, 1.35), .8); rohr("fern_blau", .3, (u, 29.4, 2.2), (u, 32, 2.2), (u, 33.2, 1.4)); rohr("fern_rot", .3, (u + .6, 33.6, 1.5), (u + .6, 33.6, 3.6), (u + .6, 28, 3.6))
    for i in range(3): walze("speicher", (-50 + 4.5 * i, 41.3, .3), (-50 + 4.5 * i, 41.3, 5), 1.4, n=20); walze("speicher", (-50 + 4.5 * i, 41.3, 5), (-50 + 4.5 * i, 41.3, 5.6), 1.4, .4, 20)
    rohr("fern_rot", .45, (-34.8, 28, 3.6), (-34.8, 26.2, 3.6), (-34.8, 26.2, UG + 3)); rohr("fern_blau", .45, (-33.2, 29.4, 2.2), (-33.2, 26.2, 2.2), (-33.2, 26.2, UG + 1.4))
    # Dampfturbine zum Holzkessel, Heizkondensator, zwei Elektrokessel
    kasten("beton", -19, -6.5, 31.5, 35.5, 0, 2.2); walze("maschine", (-18, 33.5, 3.5), (-14.8, 33.5, 3.5), .8, 1.15, 20); kasten("maschine", -14.5, -13, 32.6, 34.4, 2.2, 4.4); walze("kalt", (-12.6, 33.5, 3.6), (-8, 33.5, 3.6), 1.15, n=20); walze("warm", (-18.5, 37.7, 1.5), (-9, 37.7, 1.5), 1, n=18); rohr("dampf", .3, (-18, 11, 18), (-18, 23.3, 18), (-18, 26.5, 18 if False else 6.5), (-17, 33.5, 6.5), (-17, 33.5, 4.2))
    for v in (29 + 7, 41.3): walze("elektro", (-2, v, .3), (-2, v, 7), 1.6, n=24); walze("elektro", (-2, v, 7), (-2, v, 7.7), 1.6, .5, 24); [walze("isolator", (-2 + .6 * np.cos(w), v + .6 * np.sin(w), 7.3), (-2 + .6 * np.cos(w), v + .6 * np.sin(w), 8.9), .14, n=8) for w in (0, 2.1, 4.2)]; kasten("schrank", 2.2, 5.2, v - 1.5, v + 1.5, 0, 2.2)
    for v in (26.4, 43.6): kasten("kran_gelb" if False else "stahl_gruen", -70, -3.5, v - .25, v + .25, 11, 11.6)
    kran(-30, 26.2, 43.8, 11.9)


def nebenraeume():
    z = 0; W = [(-72.5, "Umkleide Frauen"), (-61, "Umkleide Männer"), (-46, "Erste Hilfe"), (-42, "Eingang"), (-36, "Schaltraum 20 kV"), (-21, "Niederspannung"), (-9, "Batterien"), (-1.5, "")]
    for (a, t), (e, _) in zip(W, W[1:]):
        if a > -72: trenn(a, 45.1, a, 53.5, 0, OG - .3)
        name("eg", t, (a + e) / 2, 49.5, 1.5)
    for a, e in ((-71, -62), (-60, -47)):
        for v in (47, 50.2): kasten("schrank", a, e - 3, v, v + 1, 0, 1.9)
        kasten("fliesen_hell", e - 2.4, e - .3, 49.3, 53.3, 0, 2.3)
    for v in (47.2, 51): [kasten("schrank", -35 + 1.3 * i, -33.8 + 1.3 * i, v, v + 1.4, 0, 2.3) for i in range(10)]
    [kasten("schrank", -20 + 1.05 * i, -19 + 1.05 * i, 50.8, 51.7, 0, 2.1) for i in range(10)]; [kasten("kiste", -8.2, -2.4, v, v + .8, .3, 1.6) for v in (46.8, 49.2, 51.6)]
    treppe(-41.6, -36.4, 50.6, 53.4, (0, OG)); treppe(-71.9, -67.5, 48, 50.6, (0, OG)) if False else None
    trenn(-72.5, 47.2, -1.5, 47.2, OG, 9.6, [(u, 1, 2.1) for u in (-66, -53, -46, -39, -31, -20, -7)]); R = [(-72.5, "Pausenraum mit Küche"), (-58, "Schulung"), (-49, "Meister"), (-42, "Treppe"), (-36, "Wasserlabor"), (-25, "Planung und Netze"), (-14, "Ruheraum"), (-1.5, "")]
    for (a, t), (e, _) in zip(R, R[1:]):
        if a > -72: trenn(a, 47.3, a, 53.5, OG, 9.6)
        name("og", t, (a + e) / 2, 50.5, OG + 1.5)
    [tisch(u, 50.6, OG, 1.8, .9, 4) for u in (-69, -65, -61)]; [tisch(u, 49.3 + 1.7 * k, OG, 1.4, .6, 2) for u in (-56, -53, -50.6) for k in range(2)]; kasten("putz_hell", -72.3, -60, 52.8, 53.4, OG, OG + .9); schreib(-46, 51, OG); schreib(-44.4, 49, OG)
    kasten("schrank", -35.5, -25.6, 52.6, 53.4, OG, OG + .9); kasten("schrank", -34, -27, 49.6, 50.8, OG, OG + .9); [schreib(u, v, OG) for u in (-23, -20, -17) for v in (49.2, 52)]; [kasten("polster", u, u + 2, 51.5, 52.5, OG, OG + .5) for u in (-12.5, -9, -5.5)]


# ---------------------------------------------------------------- Möbel
def stuhl(u, v, z, f="polster", lehne=None):
    kasten(f, u - .22, u + .22, v - .22, v + .22, z + .05 if lehne is None else z + .36, z + .48)
    if lehne: a, b = lehne; kasten(f, *((u + a * .22, u + a * .3, v - .22, v + .22) if a else (u - .22, u + .22, v + b * .22, v + b * .3)), z + .05, z + .95)
def tisch(u, v, z, l=1.6, b=.8, n=4, f="holz"):
    kasten(f, u - l / 2, u + l / 2, v - b / 2, v + b / 2, z + .68, z + .75); kasten("stahl", u - .06, u + .06, v - .06, v + .06, z, z + .68)
    for i in range(n): stuhl(u + (i // 2 - (max(1, n // 2) - 1) / 2) * .75, v + (b / 2 + .35) * (1 if i % 2 else -1), z)
def schreib(u, v, z): kasten("holz", u - .8, u + .8, v - .4, v + .4, z + .68, z + .74); kasten("schirm", u - .3, u + .3, v - .2, v - .15, z + .8, z + 1.2); stuhl(u, v + .75, z); kasten("stahl", u - .75, u - .7, v - .35, v + .35, z, z + .68); kasten("stahl", u + .7, u + .75, v - .35, v + .35, z, z + .68)


def schauseite():
    """Vier Geschosse hinter der Fassade: Foyer, Ausstellung, Leitwarte, Saal. Zur Maschinenhalle eine Glaswand."""
    for z, h in ((0, OG - .3), (OG, WARTE - .3), (WARTE, SAAL - .3), (SAAL, 19.3)):
        t = [box(M + s * 13.3 - .8, z, M + s * 13.3 + .8, z + 2.3) for s in (-1, 1)] if z < 9 else []; zieh("glas", box(M - 14.4, z, M + 14.4, h).difference(unary_union(t)) if t else box(M - 14.4, z, M + 14.4, h), lambda a, q, e: (a, -33.5, q), 0, None)
        for x in np.linspace(-14.4, 14.4, 17): kasten("stahl_gruen", M + x - .05, M + x + .05, -33.58, -33.42, z, h)
        kasten("stahl_gruen", M - 14.4, M + 14.4, -33.58, -33.42, z + 2.3, z + 2.4)
    for x in (-14, -4.8, 4.8, 14): kasten("stahl_gruen", M + x - .25, M + x + .25, -33, -32.5, 0, 13.4)
    # Foyer
    kasten("holz_dunkel", M - 12.5, M - 11.6, -42, -36, 0, 1.1); kasten("messing", M - 12.6, M - 11.5, -42.1, -35.9, 1.1, 1.16); kasten("holz", M - 2.2, M + 2.2, -38.4, -35.4, 0, .85); kasten("glas_hell", M - 2.2, M + 2.2, -38.4, -35.4, .86, 1.5)
    for x, l, b, h in ((-1.2, .9, 1, .5), (.2, 1.2, .6, .35), (1.3, .6, 1.1, .25)): kasten("ziegel", M + x - l / 2, M + x + l / 2, -36.9 - b / 2, -36.9 + b / 2, .86, .86 + h)
    [kasten("polster", M + x, M + x + 2.2, -42.3, -41.6, 0, .45) for x in (4, 8)]; [tisch(M + x, v, 0, .8, .8, 2) for x in (7, 10) for v in (-38.5, -36)]
    # Ausstellung
    for x in (-9, -4.5, 4.5, 9): kasten("holz_dunkel", M + x - .9, M + x + .9, -39.5, -37.5, OG, OG + .8); kasten("glas_hell", M + x - .9, M + x + .9, -39.5, -37.5, OG + .8, OG + 1.9); walze("messing", (M + x, -38.5, OG + .8), (M + x, -38.5, OG + 1.3), .35)
    for x in (-6.75, 0, 6.75): kasten("putz_hell", M + x - .08, M + x + .08, -42, -35.5, OG, OG + 2.6)
    # Leitwarte: Pultbogen mit Blick auf die Bildwand, dahinter die Halle
    r = lambda a, R: (M + R * np.sin(a), -43.6 + R * np.cos(a))
    for k, (R, n) in enumerate(((4.2, 7), (6.6, 9))):
        for i in range(n):
            a = (i - (n - 1) / 2) * .9 / R * 1.9; u, v = r(a, R)
            if v > -42.3: kasten("holz_dunkel", u - .8, u + .8, v - .35, v + .35, WARTE, WARTE + .75); [kasten("schirm", u + d - .3, u + d + .3, v + .1, v + .15, WARTE + .8, WARTE + 1.25) for d in (-.4, .4)]; stuhl(u, v - .8, WARTE, lehne=(0, -1))
    kasten("marmor", M - 14.35, M - 14.2, -41.1, -34, WARTE, WARTE + 3.6); kasten("marmor", M + 14.2, M + 14.35, -41.1, -34, WARTE, WARTE + 3.6); kasten("schirm_gross", M - 7, M + 7, -34.3, -34.15, WARTE + 2.5, WARTE + 4.1)
    t = lambda f, a, e, z0, z1: kasten(f, M + a, M + e, -34.36, -34.3, WARTE + z0, WARTE + z1)      # Schaubild: Fluss, Wärmepumpen, Speicher, Stadt
    for f, z in (("fern_rot", 3.75), ("fern_blau", 2.8)): t(f, -4.6, 6.2, z, z + .06)
    for a in (-4.9, -1.9): t("kalt", a, a + 1.1, 3.05, 3.55); t("leuchte", a + .3, a + .8, 2.62, 2.68)
    t("fern_rot", 1, 1.6, 3.3, 3.7); t("fern_blau", 1, 1.6, 2.9, 3.3); t("fluss_bild", -6.6, -5.6, 2.7, 3.9); [t("leuchte", 4 + .5 * i, 4.35 + .5 * i, 3, 3.3 + .12 * (i % 3)) for i in range(5)]
    for s in (-1, 1): trenn(M + s * 9.3, -43.3, M + s * 9.3, -33.7, WARTE, SAAL - .3, [(-36, 1.1, 2.2)], "glas_hell", .08); tisch(M + s * 11.9, -39, WARTE, 2.6, 1.1, 6)
    for x in np.arange(-7, 8, 2.8): kasten("messing", M + x - .07, M + x + .07, -43.2, -34.4, SAAL - .55, SAAL - .3); kasten("leuchte", M + x + .2, M + x + 2.5, -42.8, -34.8, SAAL - .36, SAAL - .31)
    # Saal unter dem Bogendach
    kasten("holz_dunkel", M + 9.5, M + 13.8, -42.6, -34.4, SAAL, SAAL + .5); [stuhl(M - 9 + 1.15 * i, -41.6 + .78 * k, SAAL, lehne=(-1, 0)) for i in range(14) for k in range(9) if k != 4]; kasten("holz_dunkel", M - 13.6, M - 12.7, -41, -36, SAAL, SAAL + 1.1)


def bueros():
    # Kundenhalle, zweigeschossig mit Galerie
    for u in (51.6, 62.4): gelaender(u, -44.4, u, -17, OG, f="messing"); [walze("stein", (u, v, 0), (u, v, OG - .3), .17, n=10) for v in np.arange(-42, -16, 5.2)]
    gelaender(51.6, -17, 62.4, -17, OG, f="messing")
    for v in (-36, -31, -26): kasten("holz_dunkel", 60.8, 61.6, v - 1.7, v + 1.7, 0, 1.05); [schreib(63.2, v + d, 0) for d in (-1, 1)]
    for v in (-35, -29): kasten("polster", 53.6, 54.4, v - 1.5, v + 1.5, 0, .45); kasten("polster", 55.2, 56, v - 1.5, v + 1.5, 0, .45)
    kasten("holz_dunkel", 55.5, 58.5, -22.4, -21, 0, 1.1); [schreib(50.3, v, OG) for v in np.arange(-42.5, -18, 3.4)]; [schreib(63.8, v, OG) for v in np.arange(-42.5, -18, 3.4)]
    trenn(49, -17, 65, -17, 0, OG - .3, [(57, 1.8, 2.4)]); trenn(57 - 2, -17, 55, -3.4, 0, OG - .3, [(-10, 1, 2.1)]); trenn(59, -17, 59, -3.4, 0, OG - .3, [(-10, 1, 2.1)]); [tisch(u, v, 0, 1.6, .9, 4) for u in (52, 62) for v in (-14, -6.5)]
    trenn(49, -14.2, 65, -14.2, OG, 10.9, [(57, 1.8, 2.4)]) if False else None; trenn(52, -9.4, 65, -9.4, OG, 10.9, [(57, 1.8, 2.4)]); tisch(58, -6.4, OG, 7, 1.6, 16, "holz_dunkel"); [schreib(u, -14.9, OG) for u in (54, 57, 60)]
    # Zinnenbau: Kantine und Küche
    trenn(33.9, -19, 48.5, -19, 0, OG - .3, [(36, 1.4, 2.2), (46.5, 1.2, 2.1)]); kasten("holz_dunkel", 38, 45, -20.6, -19.8, 0, 1.1); [tisch(u, v, 0, 1.8, .8, 4) for u in (36, 40.5, 45) for v in (-34, -30.6, -27.2, -23.8)]
    kasten("edelstahl", 40, 47, -17, -15.8, 0, .9); kasten("edelstahl", 40, 47, -12.8, -11.6, 0, .9); kasten("edelstahl", 47.2, 48.2, -18, -6, 0, .9); trenn(39, -18.9, 39, -4.4, 0, OG - .3, [(-15, 1.1, 2.1)])
    # Walmdachbau: Büros an einem Mittelgang
    for z in (0, OG):
        tuer = [(v, 1, 2.1) for v in (-33, -27.5, -18, -12, -6)]; trenn(72, -36.6, 72, -3.4, z, z + 4.5, tuer + ([(-23.4, 2, 2.2)])); trenn(74, -36.6, 74, -3.4, z, z + 4.5, tuer + [(-23, 1, 2.1)])
        for v in (-30.2, -25.1, -21.7, -15, -9): trenn(65.9, v, 71.9, v, z, z + 4.5); trenn(74.1, v, 80.1, v, z, z + 4.5)
        for v in (-33.4, -27.8, -18.2, -12, -6.2): [schreib(u, v + .2, z) for u in (68, 70.3, 76, 78.4)]
        tisch(77, -23.4, z, 3.4, 1.2, 8)
    treppe(66, 71.8, -24.9, -21.9, (0, OG))


def umspannwerk():
    trenn(62, 21.9, 62, 38.1, 0, 7.6, [(30, 1.6, 2.4)]); trenn(76, 21.9, 76, 38.1, 0, 7.6, [(30, 1.2, 2.2)])
    for i in range(5):       # gasisolierte Schaltanlage 110 kV
        u = 42.5 + 4 * i; kasten("schrank", u - .8, u + .8, 33, 34.4, 0, 2.6); walze("edelstahl", (u, 27, 1.5), (u, 33, 1.5), .45); [walze("edelstahl", (u, v, 1.5), (u, v, 3.6), .38) for v in (28.5, 31)]; 
    for v in (28.5, 31): walze("edelstahl", (41, v, 3.7), (60, v, 3.7), .42)
    for v in (25, 30.4, 34.6): [kasten("schrank", 63 + 1.1 * i, 64 + 1.1 * i, v, v + 1.5, 0, 2.3) for i in range(11)]
    for v in (24.5, 34): [kasten("schrank", 77.2 + 1.05 * i, 78.2 + 1.05 * i, v, v + .8, 0, 2.1) for i in range(6)]
    schreib(80, 29.5, 0)


def untergeschoss():
    with gruppe("UG"):
        # Einlauf: Feinrechen am Kai, zwei Siebbänder, vier Pumpen
        for x in np.arange(-12, 12.01, .5): kasten("stahl", M + x - .03, M + x + .03, -59.3, -59.2, UG + .05, -3.1)
        for x in (-6, 6): kasten("beton", M + x - .2, M + x + .2, -59, -44, UG, -3.1)
        for x in (-7, 7): kasten("edelstahl", M + x - 1.6, M + x + 1.6, -42.6, -41.4, UG, -1); [kasten("sieb", M + x - 1.4, M + x + 1.4, -42.7, -41.3, z, z + .25) for z in np.arange(UG + .4, -1.4, .6)]
        for x in (-10.5, -3.5, 3.5, 10.5): walze("maschine", (M + x, -37.5, UG + 1.9), (M + x, -37.5, UG + 3.6), .55); walze("wasser_kalt", (M + x, -37.5, UG + .3), (M + x, -37.5, UG + 1.9), .85); rohr("wasser_kalt", .4, (M + x, -37.5, UG + 1), (M + x, -34.5, UG + 1))
        walze("wasser_kalt", (M - 41, -34.5 + 5, UG + 2) if False else (M - 13.5, -34.5, UG + 1), (M + 13.5, -34.5, UG + 1), .6, n=14)
        for s in (-1, 1):
            U = lambda x: M + s * x
            rohr("wasser_kalt", .55, (U(12), -34.5, UG + 1), (U(12), -31, UG + 1), (U(40), -31, UG + 1))
            for i in range(4): u = U(20 + 5 * i); kasten("edelstahl", u - 1.5, u + 1.5, -26.6, -25.2, UG + .2, UG + 2.9); kasten("wt_blau", u - 1.7, u - 1.5, -26.9, -24.9, UG, UG + 3.1); kasten("wt_blau", u + 1.5, u + 1.7, -26.9, -24.9, UG, UG + 3.1); rohr("wasser_kalt", .25, (u - .5, -31, UG + 1), (u - .5, -26.6, UG + 1)); rohr("kalt", .25, (u + .5, -25.2, UG + 2.2), (u + .5, -23, UG + 2.2))
            walze("kalt", (U(17), -23, UG + 2.2), (U(38.2), -23, UG + 2.2), .5, n=14); rohr("kalt", .4, (U(17), -29.5, UG + 2.6), (U(17), -23, UG + 2.2)); rohr("kalt", .4, (U(38.2), -29.5, UG + 2.6), (U(38.2), -23, UG + 2.2))
            for v, f, z in ((-13.5, "fern_rot", 3.1), (-12.2, "fern_blau", 1.4)): rohr(f, .4, (U(18.3 if f == "fern_rot" else 32.6), -24.8 if f == "fern_rot" else -24, UG + 3.2), (U(18.3 if f == "fern_rot" else 32.6), v, UG + z), (M + (2.2 if f == "fern_rot" else 3.8), v, UG + z))
        rohr("fern_rot", .5, (M + 2.2, -13.5, UG + 3.1), (M + 2.2, 26.2, UG + 3.1)); rohr("fern_blau", .5, (M + 3.8, -12.2, UG + 1.4), (M + 3.8, 26.2, UG + 1.4))
        rohr("wasser_kalt", .7, (M - 40, -31, UG + 1), (M - 46, -31, UG + 1), (M - 46, -59.8, UG + 1))       # Rückgabe flussabwärts
        kasten("schrank", M - 4, M + 4, -16.6, -15.8, UG, UG + 2.2); treppe(M + 8.5, M + 13.5, -19.6, -17, (UG, -.01)) if False else None


# ---------------------------------------------------------------- Umgebung
def umgebung():
    with gruppe("Gelaende"):
        loch = GRUNDFLAECHE
        grund = box(-100, -60, 100, 60); wege = unary_union([box(-98, -59.5, 98, -52.5), box(-97, -52.5, -89.5, 60), box(-97, 55.5, 98, 60), box(10, -50, 32.5, 60), box(10, 11.5, 96, 18.5), box(89, 11.5, 96, 60), box(M - 4, -52.5, M + 4, -44.4), box(38, 7.5, 90, 13)]).difference(loch); hof = box(36, 39.5, 90, 55).difference(unary_union([loch, wege]))
        wiese = grund.difference(unary_union([loch, wege, hof])); platte("rasen", wiese, -.5, -.02); platte("pflaster", wege, -.5, .0); platte("kies", hof, -.5, -.01); platte("umland", unary_union([box(-800, -60, 800, 800)]).difference(grund), -.5, -.03); platte("umland", box(-800, -800, 800, -104), -7, -.3); platte("fluss", box(-800, -104, 800, -60), -2.6)
        kasten("kaimauer", -190, 190, -60.4, -59.6, -7, .25) if False else None; platte("kaimauer", box(-800, -60.5, 800, -59.6), -2.5, .3); zieh("kaimauer", box(-800, -7, 800, -2.5).difference(unary_union([box(-49, UG, -25, -3.1), box(M - 46.8, UG + .2, M - 45.2, UG + 1.8)])), lambda a, z, e: (a, e, z), -60.5, -59.6); platte("flussbett", box(-800, -104, 800, -60.5), -7.2, -7)
        platte("strasse", box(-800, 62, 800, 73), -.03, .03); [kasten("putz_hell", 35 + 2.7 * i - 1.25, 35 + 2.7 * i - 1.15, 8, 13, -.01, .02) for i in range(21)]
    with gruppe("Baeume"):
        for u, v in [(x, 57.6 + 3.2) for x in np.arange(-94, 96, 10.5)] + [(x, -49.3) for x in (-95, -84.5, -73, -66, -12, -2, 8, 21)] + [(28, v) for v in ()] + [(93, v) for v in (-44, -32, -20, -8, 4)]:
            h = 6.5 + 1.3 * np.sin(u * 1.7 + v); walze("rinde", (u, v, 0), (u, v, h * .5), .22, .15, 6); k = [(.95, .35), (1.55, .55), (1.35, .8), (.35, 1.02)]; [walze("laub", (u, v, h * a[1]), (u, v, h * b[1]), a[0] * h * .25, b[0] * h * .25, 8) for a, b in zip(k, k[1:])]
    # Ein Lastwagen mit Holz kippt am Bunker ab, ein zweiter wartet
    for v, kipp in ((4, True), (12, False)):
        x0 = 3 if kipp else 9; kasten("lkw", x0 + 13, x0 + 15.2, v - 1.2, v + 1.2, .6, 3.4); kasten("schirm", x0 + 15.2, x0 + 15.25, v - 1.1, v + 1.1, 1.9, 3.1); kasten("stahl", x0, x0 + 13, v - .9, v + .9, .8, 1.1); [walze("reifen", (x0 + x, v + s * 1.2, .5), (x0 + x, v + s * .8, .5), .5, n=12) for x in (1.6, 3, 4.4, 11.4, 14.3) for s in (-1, 1)]
        w = .5 if kipp else 0; c, s = np.cos(w), np.sin(w); zieh("aufleger", box(0, 0, 12, 2.7), lambda a, z, e: (x0 + a * c - z * s, e, 1.15 + a * s + z * c), v - 1.25, v + 1.25)
    for i, f in enumerate(("auto_rot", "auto_weiss", "auto_blau", "auto_grau", "auto_weiss", "auto_rot", "auto_grau")): u = 36.35 + 2.7 * (i * 3 % 20); kasten(f, u - .9, u + .9, 8.4, 12.6, .35, .95); kasten("schirm", u - .8, u + .8, 9.3, 11.9, .95, 1.5)


def namen():
    for e, t, u, v, z in (("eg", "Wärmepumpe Süd", M - 28, -27, 4), ("eg", "Wärmepumpe Nord", M + 28, -27, 4), ("eg", "Alte Dampfmaschine", M - 4, -21, 3), ("eg", "Turbine von 1931", M + 9, -21, 3), ("eg", "Foyer", M, -40, 2), ("eg", "Wärmespeicher 1", -65, 8, 4.1), ("eg", "Wärmespeicher 2", -47.5, 8, 4.1), ("eg", "Alter Kessel", -33, 19, 4), ("eg", "Holzkessel", -21, 6, 4), ("eg", "Rauchfilter", -22, 19, 4), ("eg", "Holzbunker", -7, 8, 0), ("eg", "Notstrom", -76, 38, 2), ("eg", "Werkstatt und Lager", -62, 35, 2), ("eg", "Fernwärmepumpen", -38, 33, 2), ("eg", "Dampfturbine", -13, 34, 4), ("eg", "Elektrokessel", -2, 39, 4),
        ("eg", "Kundenhalle", 57, -30, 1), ("eg", "Beratung", 52, -10, 1), ("eg", "Beratung", 62, -10, 1), ("eg", "Kantine", 41, -29, 1), ("eg", "Küche", 44, -11, 1), ("eg", "Büros", 73, -33, 1), ("eg", "Büros", 73, -8, 1), ("eg", "Schaltanlage 110 kV", 51, 30, 2), ("eg", "20 kV", 69, 30, 2), ("eg", "Schutz und Steuerung", 80.5, 30, 2), ("eg", "Aussichtsaufzug", -77, -10, 2), ("eg", "Treppe und Aufzug", M + 19.2, -40.6, 1), ("eg", "Treppe", M - 19.2, -40.6, 1),
        ("og", "Ausstellung", M, -39, OG + 1), ("og", "Galerie", M + 22, -11.2, OG + 1), ("og", "Galerie", M - 22, -11.2, OG + 1), ("og", "Steg zum Aufzug", -58, -7, OG + 1), ("og", "Glasgang", 21, -12, OG + 1), ("og", "Sitzungssaal", 58, -6.4, OG + 1), ("og", "Galerie mit Büros", 57, -19, OG + 1), ("og", "Büros", 73, -33, OG + 1), ("og", "Büros", 73, -8, OG + 1),
        ("warte", "Leitwarte", M, -39, WARTE + 1), ("warte", "Krisenraum", M - 11.9, -39, WARTE + 1), ("warte", "Besprechung", M + 11.9, -39, WARTE + 1),
        ("saal", "Saal mit 112 Plätzen", M, -38.5, SAAL + 1),
        ("ug", "Einlauf mit Feinrechen", M, -54, -3), ("ug", "Siebbänder", M, -42, -2), ("ug", "Flusswasserpumpen", M, -37, -2), ("ug", "Wärmetauscher Süd", M - 27, -26, -2), ("ug", "Wärmetauscher Nord", M + 27, -26, -2), ("ug", "Leitungsgang zur Stadt", -34, 10, -2), ("ug", "Holzbunker", -7, 8, -2), ("ug", "Rückgabe in den Fluss", M - 46, -50, -3)): name(e, t, u, v, z)


def baue():
    rest = aussen(); boeden(); schauseite()
    for s in (-1, 1): waermepumpe(s)
    dampfmaschine(); kesselhaus(); halle_stadt(); nebenraeume(); bueros(); umspannwerk(); untergeschoss(); umgebung(); namen()
    for v in (-32.1, -10.2): [kasten("stahl_gruen", M + a, M + e, v - .2, v + .2, 12.7, 13.4) for a, e in ((-33.2, 33.2),)]
    kran(M + 26, -32.3, -10, 13.7); schmuck.baue(); return rest


if __name__ == "__main__":
    print("nicht gezeichnete Fenster:", baue()); print(len(KOERPER), "Körper,", sum(len(k["T"]) for k in KOERPER), "Dreiecke"); [print(f"{k:16} {v:10.2f}") for k, v in zahlen().items()]
