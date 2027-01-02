"""Bauschmuck außen am Kraftwerk. Er sitzt auf den fertigen Wänden; Baukörper und Maße bleiben, wie sie sind.

Vorbilder je Bauteil: Battersea (Rillen, Stufen, gerillte Schornsteine), Charlottenburg (Schauseite), Cottbus (grün glasierte Ziegel, Maßwerk, Blendnischen).
Gruppen: Schmuck an den Wänden, Schmuckdach auf den Dächern. Auf einer Wand zählt a entlang der Wand, z nach oben, d nach außen.
"""
import numpy as np
from shapely import LineString, Point, Polygon, box, unary_union
from shapely.affinity import rotate, scale, translate
from bauteile import KOERPER, OEFFNUNGEN, bogenform, gruppe, huelle, kasten, koerper, walze, zieh

M = -37.; S, GO, BR, GR, KL, ZD, ZH = "sandstein", "gold", "bronze", "gruen", "klinker", "ziegel_dunkel", "ziegel_hell"
W = lambda achse, ort, sg: dict(achse=achse, ort=ort, sg=sg, nach=(lambda a, z, d: (ort + sg * d, a, z)) if achse == "u" else (lambda a, z, d: (a, ort + sg * d, z)))
kreis = lambda a, z, r, n=12: Polygon([(a + r * np.cos(w), z + r * np.sin(w)) for w in 2 * np.pi * (np.arange(n) + .5) / n])


# ---------------------------------------------------------------- Grundformen
def auf(w, f, form, d0, d1): zieh(f, form, w["nach"], d0, d1)
def stein(w, f, a, b, z0, z1, d1, d0=-.02): auf(w, f, box(a - b / 2, z0, a + b / 2, z1), d0, d1)


def stumpf(f, u, v, z0, z1, b0, b1, l0=None, l1=None):
    """Viereckiger Pfeiler, der sich von b0 auf b1 verjüngt; b1 = 0 gibt eine Spitze."""
    e = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; l0, l1 = l0 or b0, b1 if l1 is None else l1; P = [(u + x * b0 / 2, v + y * l0 / 2, z0) for x, y in e] + ([(u + x * b1 / 2, v + y * l1 / 2, z1) for x, y in e] if b1 else [(u, v, z1)])
    koerper(f, P, [(0, 2, 1), (0, 3, 2)] + ([(4, 5, 6), (4, 6, 7)] + [t for i in range(4) for t in ((i, (i + 1) % 4, 4 + (i + 1) % 4), (i, 4 + (i + 1) % 4, 4 + i))] if b1 else [(i, (i + 1) % 4, 4) for i in range(4)]))


def dreh(f, u, v, profil, n=8):
    """Gedrechseltes Stück aus (Radius, Höhe)."""
    w = 2 * np.pi * (np.arange(n) + .5) / n; i = np.arange(n); j = (i + 1) % n; m = len(profil); P = [(u + r * np.cos(a), v + r * np.sin(a), z) for r, z in profil for a in w] + [(u, v, profil[0][1]), (u, v, profil[-1][1])]; T = [np.c_[j, i, 0 * i + m * n], np.c_[(m - 1) * n + i, (m - 1) * n + j, 0 * i + m * n + 1]]
    for k in range(m - 1): T += [np.c_[k * n + i, k * n + j, k * n + n + j], np.c_[k * n + i, k * n + n + j, k * n + n + i]]
    koerper(f, P, np.concatenate(T))


def kugel(f, u, v, z, r, n=8): dreh(f, u, v, [(r * np.sin(t), z - r * np.cos(t)) for t in np.linspace(.25, np.pi - .25, 5)], n)
def fiale(u, v, z, h, b, f=S, spitze=None, knauf=GO): stumpf(f, u, v, z, z + h * .45, b, b * .9); stumpf(spitze or f, u, v, z + h * .45, z + h * .52, b * 1.3, b * 1.3); stumpf(spitze or f, u, v, z + h * .52, z + h, b * .95, .05); kugel(knauf, u, v, z + h, b * .2, 6)


def kamm(f, a, e, z, h=.7, teil=1.2):
    """Kamm aus Palmetten auf einer Dachkante von a nach e."""
    a, e = np.array(a, float), np.array(e, float); L = np.linalg.norm(e - a); r = (e - a) / L; q = np.array((-r[1], r[0])); n = max(1, round(L / teil)); nach = lambda x, y, d: (*(a + r * x + q * d), z + y); zieh(f, box(0, 0, L, .1), nach, -.05, .05)
    for i in range(n): x = L * (i + .5) / n; b = L / n * .46; zieh(f, Polygon([(x - .08, .05), (x - b, h * .5), (x - b * .45, h * .55), (x, h), (x + b * .45, h * .55), (x + b, h * .5), (x + .08, .05)]), nach, -.03, .03)


# ---------------------------------------------------------------- Zeichen
def blitz(a, z, r): return Polygon([(a + x * r, z + y * r) for x, y in ((.1, .95), (-.5, -.1), (-.08, -.05), (-.3, -.95), (.5, .2), (.08, .15), (.42, .95))])
def zahnrad(a, z, r, n=12): return unary_union([kreis(a, z, r * .84, 24)] + [rotate(box(a + r * .7, z - r * .1, a + r, z + r * .1), 360 * i / n, (a, z)) for i in range(n)]).difference(kreis(a, z, r * .6, 20))
def welle(a, z, r): return unary_union([LineString([(a + x * r, z + r * (o + .16 * np.sin(x * 7.5))) for x in np.linspace(-.72, .72, 13)]).buffer(r * .085, cap_style=2, quad_segs=1) for o in (-.34, 0, .34)])
def flamme(a, z, r): return Polygon([(a + x * r, z + y * r) for x, y in ((0, -.8), (.5, -.45), (.52, .05), (.25, .4), (.22, .1), (.05, .9), (-.35, .35), (-.3, .05), (-.55, .1), (-.5, -.45))])
def vierpass(a, z, r): return unary_union([kreis(a + x * r * .48, z + y * r * .48, r * .52, 8) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))])


ZEICHEN = [blitz, zahnrad, welle, flamme]
def medaillon(w, a, z, r, i, grund=GR):
    """Runder Schild mit Blitz, Zahnrad, Welle oder Flamme."""
    k = kreis(a, z, r, 20); auf(w, S, k.difference(kreis(a, z, r * .8, 20)), -.02, .16); auf(w, grund, kreis(a, z, r * .82, 20), -.02, .07); auf(w, GO, ZEICHEN[i % 4](a, z, r * .72), .05, .15)


def rose(w, a, z, r):
    """Große Rosette: Zahnrad mit Speichen, darin der Blitz."""
    auf(w, S, kreis(a, z, r, 32).difference(kreis(a, z, r * .86, 32)), -.02, .28); auf(w, GR, kreis(a, z, r * .88, 32), -.02, .08); auf(w, S, zahnrad(a, z, r * .84, 16), .06, .2)
    for i in range(8): auf(w, S, rotate(box(a + r * .3, z - r * .035, a + r * .54, z + r * .035), 45 * i + 22.5, (a, z)), .06, .16)
    auf(w, S, kreis(a, z, r * .34, 16), .06, .18); auf(w, GO, blitz(a, z, r * .44), .16, .3)


ABC = {"E": [[(1, 0), (0, 0), (0, 2), (1, 2)], [(0, 1), (.8, 1)]], "L": [[(0, 2), (0, 0), (1, 0)]], "K": [[(0, 0), (0, 2)], [(1, 2), (.05, .9)], [(.3, 1.15), (1, 0)]], "T": [[(0, 2), (1, 2)], [(.5, 2), (.5, 0)]], "R": [[(0, 0), (0, 2), (.8, 2), (1, 1.8), (1, 1.2), (.8, 1), (0, 1)], [(.5, 1), (1, 0)]], "I": [[(.5, 0), (.5, 2)]], "Z": [[(0, 2), (1, 2), (0, 0), (1, 0)]], "A": [[(0, 0), (.5, 2), (1, 0)], [(.2, .65), (.8, .65)]], "S": [[(1, 1.75), (.8, 2), (.2, 2), (0, 1.75), (0, 1.3), (.2, 1.05), (.8, .95), (1, .7), (1, .25), (.8, 0), (.2, 0), (0, .25)]], "W": [[(0, 2), (.25, 0), (.5, 1.3), (.75, 0), (1, 2)]]}
ABC["Ä"] = ABC["A"] + [[(.1, 2.2), (.1, 2.5)], [(.9, 2.2), (.9, 2.5)]]
def schrift(w, f, t, m, z, h, d0, d1, breite):
    """Erhabene Buchstaben, mittig um m, vom Fluss aus lesbar."""
    br = [.16 if c == "I" else 1 for c in t]; s = breite / (sum(br) + (len(t) - 1) * .42); x = -breite / 2
    for c, b in zip(t, br): auf(w, f, unary_union([LineString([(m - x - (p - .5 * (b < 1) + .08 * (b < 1)) * s, z + q * h / 2) for p, q in l]).buffer(h * .075, cap_style=3, join_style=2) for l in ABC[c]]), d0, d1); x += (b + .42) * s


# ---------------------------------------------------------------- Öffnungen
ALLE = []      # Fenster und Türen: Achse, Ort, Seite, Fläche mit Rand
def frei(w, form, r=.06):
    """Nimmt aus einem Streifen alles heraus, was vor einem Fenster oder einer Tür läge."""
    g = [o["form"].buffer(r, join_style=2) for o in ALLE if o["achse"] == w["achse"] and o["sg"] == w["sg"] and abs(o["ort"] - w["ort"]) < 1 and o["form"].intersects(form)]; return form.difference(unary_union(g)) if g else form


def bogenfries(w, a0, a1, z0, z1, teil=.9, f=S, d=.14):
    """Rundbogenfries unter einem Gesims."""
    n = max(1, round((a1 - a0) / teil)); t = (a1 - a0) / n; r = t * .36; k = z0 + .12; loch = unary_union([bogenform(a0 + (i + .5) * t - r, a0 + (i + .5) * t + r, z0 - .1, min(z1 - .1, k + r + .18), "rund").simplify(.03) for i in range(n)]); auf(w, f, frei(w, box(a0, z0, a1, z1).difference(loch)), -.02, d)


def zahnfries(w, a0, a1, z0, z1, teil=.6, f=S, d=.2):
    n = max(1, round((a1 - a0) / teil)); t = (a1 - a0) / n
    for i in range(n): auf(w, f, frei(w, box(a0 + (i + .27) * t, z0, a0 + (i + .73) * t, z1)), -.02, d)


def sockel(w, a0, a1):
    """Gerilltes Band über dem Boden, rings um den Bau wie in Battersea."""
    for z in (.45, .7, .95): auf(w, "beton", frei(w, box(a0, z, a1, z + .17), .25), -.02, .13)


def keile(w, form, art, rb, dick, f, n, d=.1, jeder=2):
    """Bogensteine rings um den Bogen, jeder zweite in der Farbe f."""
    x0, z0, x1, z1 = form.bounds; m, r = (x0 + x1) / 2, (x1 - x0) / 2; zs = z1 - r * dict(spitz=1.7, rund=1, segment=.4)[art]; ring = form.buffer(rb + dick, join_style=2).difference(form.buffer(rb, join_style=2)); c = zs if art != "segment" else zs - r; g = np.linspace(0, np.pi, n + 1) if art != "segment" else np.linspace(.27 * np.pi, .73 * np.pi, n + 1)
    for i in range(0, n, jeder): auf(w, f, ring.intersection(Polygon([(m, c)] + [(m + 9 * np.cos(t), c + 9 * np.sin(t)) for t in (g[i] + .02, g[i + 1] - .02)])).intersection(box(-999, zs, 999, 999)), -.02, d)


def schlussstein(w, a, z, h=.75, b=.42, f=S, d=.24): auf(w, f, Polygon([(a - b * .36, z), (a + b * .36, z), (a + b * .62, z + h), (a - b * .62, z + h)]), -.02, d)


def masswerk(w, form, art, bahnen=2):
    """Steinernes Maßwerk: schlanke Bahnen, darüber ein Kreis."""
    x0, z0, x1, z1 = form.bounds; m, r = (x0 + x1) / 2, (x1 - x0) / 2; h = r * dict(spitz=1.7, rund=1)[art]; zs = z1 - h; rand = .1 * min(1.3, r); s = (x1 - x0 - 2 * rand - (bahnen - 1) * rand) / bahnen; loch = [bogenform(x0 + rand + i * (s + rand), x0 + rand + i * (s + rand) + s, z0 + .1, zs + h * (.28 if art == "spitz" else .12) + (.3 * r if 0 < i < bahnen - 1 else 0), art) for i in range(bahnen)]
    rk = r * (.3 if art == "spitz" else .36) * (.72 if bahnen > 2 else 1); loch.append((vierpass if r > 1.2 else kreis)(m, zs + h * (.6 if art == "spitz" else .6) + (.12 * h if bahnen > 2 else 0), rk)); auf(w, S, frei_tuer(w, form.difference(unary_union(loch).intersection(form.buffer(-rand * .8))).simplify(.01)), -.16, .17)
def frei_tuer(w, form): g = [o["form"] for o in ALLE if o["tuer"] and o["achse"] == w["achse"] and o["sg"] == w["sg"] and abs(o["ort"] - w["ort"]) < 1 and o["form"].intersects(form)]; return form.difference(unary_union(g)) if g else form


def fenster(H):
    """Sohlbank, Bogensteine, Schlussstein und Maßwerk an jedem Fenster, das man von außen sieht."""
    for o in H.fen:
        F = o["form"]; x0, z0, x1, z1 = F.bounds; w = W(o["achse"], o["ort"] + (.25 * o["sg"] if o["achse"] == "u" and o["ort"] in (-83, 9) and (-16.25 < (x0 + x1) / 2 < -3.75 or 19.75 < (x0 + x1) / 2 < 32.25) else 0), o["sg"]); m, b = (x0 + x1) / 2, x1 - x0; buero = o["ort"] in (48.5, 65.5, 80.5, 33.5) or (o["achse"] == "v" and m > 33 and o["ort"] < 0); rb = .28 if o["rahmen"] else 0
        art = "recht" if not o["rahmen"] and b < 2 else "spitz" if buero and abs(o["ort"] - 48.5) > .1 else None
        if art is None: zs = z0 + .6 * (z1 - z0); k = [q for q in F.exterior.coords if q[1] > zs]; art = "segment" if b * .5 - .05 > z1 - min(q[1] for q in k) else "rund"
        tuer = any(t["tuer"] and t["achse"] == o["achse"] and t["sg"] == o["sg"] and abs(t["ort"] - o["ort"]) < 1.3 and t["form"].intersects(F) for t in ALLE)
        if not tuer and z0 > .8: stein(w, S, m, b + 2 * rb + .3, z0 - rb - .2, z0 - rb + .02, .24)
        if art == "recht":
            if b > 1.6: stein(w, ZD, m, b + .7, z1 + .05, z1 + .3, .12); stein(w, S, m, .5, z1 + .05, z1 + .55, .2)
            continue
        giebel = z1 > 20 and o["achse"] == "v" and abs(m - M) < 12; front = abs(o["ort"] + 44.1) < .3; turm = o["rahmen"] != H.fen[-1]["rahmen"]
        if giebel or b < 1.3: continue
        if front: [stein(w, KL, m + s * (b / 2 + .32), .14, z0 - .1, z1 - .5, .1) for s in (-1, 1)]; schlussstein(w, m, z1 - .1, .55, .4); continue
        if art == "segment": keile(w, F, art, rb, .3, S, 7, .1, 3)
        else: keile(w, F, art, rb, .36 if b > 2.5 else .26, GR if buero else S, 11 if b > 2.5 else 7, .1)
        if art != "spitz": schlussstein(w, m, z1 + rb * .4, .8 if b > 2.5 else .58, .6 if b > 2.5 else .42)
        if art == "spitz" or (art == "rund" and b > 2.5): masswerk(w, F, art, 3 if b > 2.5 else 2)


# ---------------------------------------------------------------- Battersea: Kesselhaus, Ecktürme, Schornsteine
def lisenen(l, br, n): return [-l / 2 + br / 2 + (l - br) * i / n for i in range(n + 1)]


def kesselhaus():
    for w, m, l, br, n, zu in ((W("v", -9, -1), M, 78, 1.5, 15, 19), (W("v", 25, 1), M, 78, 1.5, 15, 17), (W("u", -76, -1), 8, 34, 1.3, 6, 3), (W("u", 2, 1), 8, 34, 1.3, 6, 3)):
        for t in lisenen(l, br, n):
            if abs(t) > l / 2 - 5: continue
            a = m + t
            for j, (x, z) in enumerate(((-.42, 27), (0, 28.3), (.42, 27))): stein(w, ZH, a + x, .2, zu + (0 if j == 1 else 1.2), z, .5, .3)
            stein(w, S, a, br + .25, 28.5, 28.95, .5); stein(w, S, a, br * .72, 28.95, 29.4, .62); stein(w, S, a, br * .4, 29.4, 31.25, .5); stein(w, GO, a, br * .2, 29.7, 30.9, .56, .4)
        L = l / 2 - 5.5; N = round(2 * L / .75); [stein(w, ZD, m - L + 2 * L * (i + .5) / N, .36, 29.15, 29.9, .16) for i in range(N)]
    with gruppe("Schmuckdach"):
        for w, m, l in ((W("v", -5, -1), M, 70), (W("v", 21, 1), M, 70), (W("u", -72, -1), 8, 26), (W("u", -2, 1), 8, 26)):
            N = round(l / 1.1); [stein(w, ZH if i % 2 else S, m - l / 2 + l * (i + .5) / N, .4, 31.2, 34.6 if i % 2 else 35.15, .16) for i in range(N)]


def tuerme():
    for tu in (M - 40, M + 40):
        for tv in (-10., 26.):
            for achse, mi, q in (("u", tu, tv), ("v", tv, tu)):
                for s in (-1, 1):
                    w = W(achse, mi + s * 6.25, s)
                    for t in lisenen(12.5, 1, 4): [stein(w, ZH, q + t + x, .15, z0, z1, .44, .25) for x, z0, z1 in ((-.3, 17.5, 29.6), (0, 16, 30.9), (.3, 17.5, 29.6))]
                    for t in (-4.3, -1.44, 1.44, 4.3): stein(w, S, q + t, 1.5, 31.3, 31.55, .34); stein(w, ZD, q + t, 1.1, 31, 31.3, .22)
                    zahnfries(w, q - 6.2, q + 6.2, 31.6, 32, .62, S, .34); sockel(w, q - 6.25, q + 6.25)
                    with gruppe("Schmuckdach"):
                        v = W(achse, mi + s * 5.5, s); [stein(v, ZH, q - 5.2 + 10.4 * (i + .5) / 14, .34, 33, 35.2 - .1 * abs(i - 6.5), .16) for i in range(14) if abs(i - 6.5) > 2]; stein(v, S, q, 2.7, 33, 35.75, .2); stein(v, S, q, 1.7, 35.75, 36.1, .2); medaillon(dict(v, nach=W(achse, mi + s * 5.68, s)["nach"]), q, 34.35, 1.05, 0 if achse == "v" else 1)
                        v = W(achse, mi + s * 4.8, s); [stein(v, S, q - 4.6 + 9.2 * (i + .5) / 13, .3, 35.7, 37.9 - .12 * abs(i - 6), .15) for i in range(13)]
            with gruppe("Schmuckdach"):
                for x in (-1, 1):
                    for y in (-1, 1): stumpf(S, tu + x * 5.8, tv + y * 5.8, 33, 34.6, .9, .9); stumpf(S, tu + x * 5.8, tv + y * 5.8, 34.6, 35.5, .6, .6); stumpf(GO, tu + x * 5.8, tv + y * 5.8, 35.5, 36, .36, .2); stumpf(S, tu + x * 4.95, tv + y * 4.95, 35.5, 38.2, .62, .45)
                r = lambda z: 3.7 - .8 * (z - 38) / 23
                for i in range(16):      # Rillen der Schornsteine: Stege auf den Kanten, dazwischen liegen die Kehlen
                    w = np.pi / 8 * (i + .5); c, s = np.cos(w), np.sin(w); b = .2; P = [(tu + (r(z) + d) * c - q * s, tv + (r(z) + d) * s + q * c, z) for z in (39.5, 57.2) for d, q in ((-.25, -b), (.16, -b * .6), (.16, b * .6), (-.25, b))]; koerper("putz_hell", P, [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [t for k in range(4) for t in ((k, (k + 1) % 4, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, 4 + k))])
                ring = lambda f, z0, z1, d: dreh(f, tu, tv, [(r(z0) - .3, z0), (r(z0) + d, z0), (r(z1) + d, z1), (r(z1) - .3, z1)], 16); ring("putz_hell", 57.2, 57.75, .3); ring("putz_hell", 58.2, 58.6, .22); ring("putz_hell", 59.2, 59.6, .3)


# ---------------------------------------------------------------- Maschinenhallen, Nebenräume, Umspannwerk
def bogenkante(w, m, b, zt, h, f=S, d=.3, nur=box(-999, -9, 999, 99)):
    """Steinkante auf einem Bogengiebel; gibt die Höhe der Kante zurück."""
    R = (b * b / 4 + h * h) / (2 * h); t = np.linspace(-1, 1, 25) * np.arcsin(b / 2 / R); z = zt + h - R; auf(w, f, Polygon([(m + r * np.sin(x), z + r * np.cos(x)) for r, X in ((R + .28, t), (R - .15, t[::-1])) for x in X]).intersection(nur), -.25, d); return lambda a: z + np.sqrt(R * R - (a - m) ** 2)


def hallen():
    w = W("v", -33, -1)
    for a0, a1 in ((-83, M - 23.4), (M + 23.4, 9)):
        bogenfries(w, a0, a1, 15.35, 16.3, 1.1); zahnfries(W("v", -33.35, -1), a0, a1, 16.35, 16.62, .7, KL, .1); sockel(w, a0, a1)
    for a, e in ((-46, -23), (23, 46)): [medaillon(w, M + a + 4.6 * i, 14.3, .58, i) for i in range(1, 5)]
    for ort, s in ((-83, -1), (9, 1)):
        for mi, b, zt, h, z, r in ((-21, 24, 17, 4.5, 19.05, 1.35), (35, 20, 15, 3.8, 16.95, 1.15)):
            w = W("u", ort, s); a, e = (-33, -16.25) if mi < 0 else (32.25, 45); j = -1 if mi < 0 else 1; bogenkante(w, mi, b, zt, h, nur=box(a, 0, e, 40)); rose(w, mi, z, r); medaillon(w, mi + j * b * .23, zt + h * .3, .62, 2 + (s > 0)); bogenfries(w, a, e, zt - 1.65, zt - .7, 1.1); sockel(w, a, e); medaillon(w, mi + j * b / 6, 13.1, .55, s > 0)
            a, e = (-8.4, -4.4) if mi < 0 else (20.4, 24.4); v = W("u", ort + .25 * s, s)
            for x, f, d in ((0, ZD, .16), (.55, ZH, .1)): g = box(a + x, 1.9 + x, e - x, 14.6 - x); auf(v, f, frei(v, g.difference(g.buffer(-.38, join_style=2)), .3), -.02, d)
            medaillon(v, (a + e) / 2, 12, .8, 0 if s > 0 else 2)
            with gruppe("Schmuckdach"): fiale(ort - s * .4, mi, zt + h + .2, 2.6, .7, S, "kupfer")
    for u, v in ((-83, -33), (9, -33), (-83, 45), (9, 45)):      # Eckquader und Eckpfeiler mit Kugel
        x, y = 1 if u < 0 else -1, 1 if v < 0 else -1; zt = 16 if v < 0 else 14; quader(u, v, x, y, 1.2, zt - 1); kasten(S, u - x * .45, u + x * 1, v - y * .45, v + y * 1, zt + .9, zt + 1.3)
        with gruppe("Schmuckdach"): stumpf("ziegel", u + x * .3, v + y * .3, zt + 1.3, zt + 3.2, 1.1, 1); stumpf(S, u + x * .3, v + y * .3, zt + 3.2, zt + 3.5, 1.4, 1.4); stumpf(S, u + x * .3, v + y * .3, zt + 3.5, zt + 3.9, .8, .4); kugel("kupfer", u + x * .3, v + y * .3, zt + 4.3, .48)
    w = W("v", 45, 1); zahnfries(w, -83, 9, 13.98, 14.3, .7); sockel(w, -83, 9); [medaillon(w, -83 + 92 * i / 18, 12.5, .62, i) for i in range(1, 18)]
    w = W("v", 54, 1); bogenfries(w, -73, -1, 9.25, 10, .9); sockel(w, -73, -1); n = 72; [auf(w, KL, Polygon([(x - .42, 5.15), (x, 4.88), (x + .42, 5.15), (x, 5.42)]), -.02, .1) for x in -73 + 72 * (np.arange(n) + .5) / n]; quader(-73, 54, 1, -1, 1.2, 9.2); quader(-1, 54, -1, -1, 1.2, 9.2)
    for ort, s in ((-73, -1), (-1, 1)):
        w = W("u", ort, s); bogenfries(w, 45, 54, 9.25, 10, .9); sockel(w, 45, 54)
        for m in (47.1, 49.5, 51.9): F = bogenform(m - .8, m + .8, 1.9, 8.4, "rund"); auf(w, ZD, F, -.02, .02); auf(w, S, frei(w, F.buffer(.2, join_style=2).difference(F), 0), -.02, .12); medaillon(w, m, 7, .5, round(m))
    with gruppe("Schmuckdach"):
        for a, e in ((-75, M - 11.5), (M + 11.5, 1)): [kamm("kupfer", (a, v), (e, v), 22.42) for v in (-23.4, -18.6)]
        [kamm("kupfer", (-75, v), (1, v), 19.62) for v in (32.85, 37.15)]; [kamm("kupfer", (M + x, -40), (M + x, -16), 26.82) for x in (-2.4, 2.4)]


def quader(u, v, x, y, z0, z1, f=S):
    """Eckquader, abwechselnd lang und kurz; x und y zeigen ins Haus."""
    n = round((z1 - z0) / .55)
    for i in range(0, n): l, k = (1.15, .7) if i % 2 else (.7, 1.15); h = (z1 - z0) / n; kasten(f, u - x * .09, u + x * l, v - y * .09, v + y * k, z0 + i * h, z0 + (i + 1) * h - .07)


def umspannwerk():
    for w, a0, a1, n in ((W("v", 21.5, -1), 39, 85, 10), (W("v", 38.5, 1), 39, 85, 10), (W("u", 39, -1), 21.5, 38.5, 3), (W("u", 85, 1), 21.5, 38.5, 3)): bogenfries(w, a0, a1, 7.15, 7.98, .9); sockel(w, a0, a1); t = (a1 - a0) / n; [medaillon(w, a0 + i * t, 5.9, .62, 0 if i % 2 else 1) for i in range(1, n)]
    [quader(u, v, 1 if u < 50 else -1, 1 if v < 30 else -1, 1.2, 7.1) for u in (39, 85) for v in (21.5, 38.5)]


def zinnen(H):
    """Dachförmige Abdeckungen auf allen Zinnen: am Büro grün glasiert, am Umspannwerk aus Sandstein."""
    for r in H.rufe:
        if r["was"] == "quader" and r["tief"] and tuple(sorted(r["a"][1:3])) == (.5, 1.3) and r["fl"]:
            P = np.concatenate([p for p, _ in r["fl"]]); lo, hi = P.min(0), P.max(0); u, v = (lo + hi)[:2] / 2; l, b = (hi - lo)[:2]; f = GR if u < 49 and v < 0 else S
            with gruppe("Schmuckdach"): stumpf(f, u, v, hi[2], hi[2] + .1, l + .2, l + .2, b + .2, b + .2); stumpf(f, u, v, hi[2] + .1, hi[2] + .45, l + .1, max(.05, l - .5), b + .1, max(.05, b - .5))


# ---------------------------------------------------------------- Charlottenburg: Schauseite am Fluss
def figur(u, v, z, s, blitzarm):
    """Bronzefigur, rund 2,3 m: Kraft hält ein Zahnrad, Energie einen Blitz."""
    dreh(BR, u, v, [(.42, z), (.42, z + .18), (.34, z + .2)], 10)
    for x in (-.13, .13): dreh(BR, u + x, v, [(.1, z + .2), (.13, z + .55), (.15, z + 1.05)], 6)
    dreh(BR, u, v, [(.24, z + 1), (.2, z + 1.25), (.3, z + 1.62), (.26, z + 1.76), (.08, z + 1.84)], 8); kugel(BR, u, v, z + 2, .15); walze(BR, (u - .27 * s, v, z + 1.68), (u - .42 * s, v - .1, z + 1.15), .07, n=5); walze(BR, (u + .27 * s, v, z + 1.68), (u + .5 * s, v - .15, z + 2.1), .07, n=5); w = W("v", v - .1, -1); auf(w, GO, (blitz if blitzarm else zahnrad)(u + .55 * s, z + 2.35, .42), 0, .08)


def schauseite():
    w = W("v", -44.1, -1)
    for a in range(5):      # Kacheln zwischen den Geschossen
        for z in (5.22, 9.82, 14.42):
            if a == 2 and z < 6: continue
            m = M - 12 + 6 * a; stein(w, KL, m, 4, z - .25, z + .25, .1); [auf(w, S, vierpass(m + x, z, .21), .08, .16) for x in (-1.5, -.9, .9, 1.5)]; medaillon(dict(w, nach=W("v", -44.18, -1)["nach"]), m, z, .36, a + round(z))
    for t in lisenen(30, .9, 5):      # Säulen vor den Pfeilern, mit Sockel, Ringen und Kapitell
        a = M + t; stein(w, S, a, 1.15, 0, .9, .62); stein(w, S, a, 1, .9, 1.15, .54); walze(S, (a, -44.52, 1.1), (a, -44.52, 17.6), .22, n=10)
        for z in (5.22, 9.82, 14.42): stein(w, S, a, .74, z - .16, z + .16, .8, .3)
        stein(w, S, a, .8, 17.5, 17.75, .82); auf(w, S, Polygon([(a - .36, 17.75), (a + .36, 17.75), (a + .62, 18.6), (a - .62, 18.6)]), 0, .78); stein(w, S, a, 1.4, 18.6, 18.98, .9); auf(w, GO, blitz(a, 18.17, .36), .76, .84)
    auf(w, "beton", frei(w, box(M - 15, .2, M + 15, .45), 0), -.02, .1); zahnfries(W("v", -44.5, -1), M - 15, M + 15, 19.12, 19.5, .75, KL, .12)
    with gruppe("Schmuckdach"):
        g = W("v", -44.7, -1); hoch = bogenkante(g, M, 30, 19.5, 6.6, S, .32); auf(g, GR, box(M - 5.75, 24.2, M + 5.75, 25.02).intersection(Polygon([(M + x, hoch(M + x) - .1) for x in np.linspace(-5.8, 5.8, 13)] + [(M + 5.8, 20), (M - 5.8, 20)])), -.02, .08); schrift(g, GO, "ELEKTRIZITÄTSWERK", M, 24.32, .48, .06, .17, 10.3)
        [stein(g, S, M + 2 * i + x, .22, 20.3, 23.3, .16) for i in range(-5, 6, 2) for x in (0,)]; [rose(g, M + s * 11.6, 21.2, .72) for s in (-1, 1)]
        for x in np.r_[np.arange(-13.5, -1.6, 1.6), np.arange(2.3, 13.6, 1.6)]: z = hoch(M + x) + .2; zieh(S, Polygon([(M + x - .16, z - .15), (M + x - .42, z + .3), (M + x - .2, z + .32), (M + x, z + .72), (M + x + .2, z + .32), (M + x + .42, z + .3), (M + x + .16, z - .15)]), g["nach"], -.2, .2)
        # Bekrönung: geflügeltes Zahnrad mit Blitz
        kasten(S, M - 1.5, M + 1.5, -45.05, -43.9, 26, 26.75); kasten(S, M - 1, M + 1, -44.95, -44, 26.75, 27.2); auf(g, GO, zahnrad(M, 28.45, 1.25, 14), -.12, .12); auf(g, GO, blitz(M, 28.45, 1.7), -.06, .2)
        for s in (-1, 1): auf(g, BR, unary_union([Polygon([(M + s * 1.05, 27.9 + .32 * i), (M + s * (2.5 + .38 * i), 28.35 + .45 * i), (M + s * (2.3 + .38 * i), 28.62 + .45 * i), (M + s * .95, 28.3 + .3 * i)]) for i in range(4)]), -.08, .08)
    # Portal: Säulenpaare, Gebälk, Bronzetüren, zwei Figuren
    bogen = bogenform(M - 1.98, M + 1.98, -1, 5.08, "rund"); auf(w, S, box(M - 3.55, 4.1, M + 3.55, 5.35).difference(bogen), .3, .95); auf(w, S, box(M - 3.7, 5.35, M + 3.7, 5.62), 0, 1.15); zahnfries(W("v", -45.05, -1), M - 3.5, M + 3.5, 5.15, 5.34, .4, S, .1)
    for s in (-1, 1):
        for x in (2.35, 3.15): u = M + s * x; stumpf(S, u, -44.75, 0, .5, .62, .62); dreh("marmor", u, -44.75, [(.25, .5), (.25, .62), (.21, .7), (.18, 3.55)], 10); dreh(S, u, -44.75, [(.2, 3.5), (.24, 3.56), (.22, 3.7), (.36, 4.02)], 8); stumpf(S, u, -44.75, 4, 4.14, .72, .72)
        figur(M + s * 3, -44.75, 5.62, s, s > 0); medaillon(W("v", -45.02, -1), M + s * 2.95, 4.72, .32, 0 if s > 0 else 1)
        for z in (.12, .9, 1.68): auf(W("v", -43.75, -1), BR, box(*sorted((M + s * .16, M + s * .74))[:1], z, max(M + s * .16, M + s * .74), z + .7), 0, .05); auf(W("v", -43.75, -1), BR, box(min(M + s * .82, M + s * 1.4), z, max(M + s * .82, M + s * 1.4), z + .7), 0, .05); [auf(W("v", -43.8, -1), GO, (blitz if (x < 1) == (z == .9) else zahnrad)(M + s * x, z + .35, .24), 0, .03) for x in (.45, 1.11)]
    schlussstein(w, M, 4.55, 1.05, .8, S, 1.08); auf(w, GO, blitz(M, 5.12, .42), 1.06, 1.16)
    for s in (-1, 1): kandelaber(M + s * 5.2, -46.6)


def flusstuerme():
    for s in (-1, 1):
        t = M + s * 19.2
        for achse, mi, q in (("u", t, -40.6), ("v", -40.6, t)):
            for k in (-1, 1):
                w = W(achse, mi + k * 4.2, k); bogenfries(w, q - 4.2, q + 4.2, 18.15, 19, .84); zahnfries(w, q - 4.2, q + 4.2, 26.18, 26.6, .6, S, .28); sockel(w, q - 4.2, q + 4.2)
                for z in (5.3, 9.95, 14.55): stein(w, KL, q, 6, z - .18, z + .18, .09); [auf(w, S, vierpass(q + x, z, .2), .07, .15) for x in (-2.4, -1.6, -.8, 0, .8, 1.6, 2.4)]
                if (achse == "v" and k > 0) or (achse == "u" and k == -s): continue
                # Balkon vor der Bogenhalle
                [auf(w, S, Polygon([(q + x - .17, 19.68), (q + x + .17, 19.68), (q + x + .17, 18.9), (q + x - .17, 18.9)]), 0, .55) for x in (-2.6, -.9, .9, 2.6)]; stein(w, S, q, 6.4, 19.7, 19.92, 1.05); auf(w, S, box(q - 3.2, 20.62, q + 3.2, 20.78), .82, 1.04)
                for x in np.linspace(-3.05, 3.05, 15): p = w["nach"](q + x, 0, .93); (stumpf(S, p[0], p[1], 19.9, 20.95, .26, .26) if abs(x) > 3 or abs(x) < .1 else dreh(S, p[0], p[1], [(.05, 19.9), (.1, 20.12), (.045, 20.4), (.06, 20.64)], 6))
        for x in (-1, 1):
            for y in (-1, 1):
                u, v = t + x * 4.2, -40.6 + y * 4.2; quader(u, v, -x, -y, 1.2, 18.1)
                with gruppe("Schmuckdach"):      # Ecktürmchen
                    dreh(S, u, v, [(.1, 23.6), (.35, 24.2), (.72, 24.9), (.72, 25.1)], 8); dreh("ziegel", u, v, [(.66, 25.1), (.66, 29)], 8); [dreh(S, u, v, [(.5, z), (.78, z), (.78, z + .22), (.5, z + .22)], 8) for z in (27.3, 28.9)]; dreh("kupfer", u, v, [(.84, 29.12), (.5, 30), (.06, 32.3)], 8); kugel(GO, u, v, 32.4, .17, 6)
                    for i in range(1, 7): f = i / 7; stumpf("kupfer", t + x * 4.8 * (1 - f), -40.6 + y * 4.8 * (1 - f), 27.45 + 9.5 * f, 28.2 + 9.5 * f, .42, .05)      # Krabben auf den Graten
        with gruppe("Schmuckdach"): kugel(GO, t, -40.6, 37.1, .42); auf(W("v", -40.6, -1), GO, translate(blitz(t, 39.9, .8), 0, .6), -.04, .04)


# ---------------------------------------------------------------- Cottbus: Büros
def bueros():
    for ort, s in ((-45.4, -1), (-2.6, 1)):
        w = W("v", ort, s); zu, zo = 13.35, lambda i: 11 + 11.5 * (i + 1) / 7 + .9
        nische = [(j * x, b, z) for j in (-1, 1) for x, b, z in ((2.35, 1.0, 18.3), (3.95, 1.0, 16.7), (5.5, .95, 15.2))]; ring = [(57 + x, b, z) for x, b, z in nische]
        for x, b, z in ring: F = bogenform(x - b / 2, x + b / 2, zu, z, "spitz"); auf(w, "putz_hell", F, -.02, .03); auf(w, GR, F.buffer(.16, join_style=2).difference(F), -.02, .1); stein(w, S, x, b + .5, zu - .3, zu - .14, .2); auf(w, S, vierpass(x, z - 1.2, .3).difference(kreis(x, z - 1.2, .1, 8)), .02, .09)
        medaillon(w, 57, 20.5, .78, 1); [auf(w, GR, vierpass(57 + x, z, .3), -.02, .1) for x, z in ((-1.55, 20.1), (1.55, 20.1), (0, 22.3))]; sockel(w, 48.5, 65.5); stein(w, GR, 57, 17.2, 12.95, 13.1, .12)
        for m in (54.8, 59.2): medaillon(w, m, 11.6, .55, 0 if m < 57 else 3)
        T = bogenform(55.9, 58.1, 0, 3.2, "spitz"); auf(w, GR, T.buffer(.22, join_style=2).difference(T).intersection(box(50, 0, 64, 9)), -.1, .22); auf(w, S, T.buffer(.5, join_style=2).difference(T.buffer(.22, join_style=2)).intersection(box(50, 0, 64, 9)), -.1, .3)
        with gruppe("Schmuckdach"):
            v = ort - s * .4
            for i in range(6): [fiale(57 + j * (8.5 * (1 - i / 7) - .15), v, zo(i) + .08, 2.1, .5, "ziegel_hell", GR) for j in (-1, 1)]
            fiale(57, v, zo(6) + .08, 3.1, .8, "ziegel_hell", GR)
            for j in (-1, 1): u = 57 + j * 8.6; [stumpf(f, u, v0, z0, z1, 2.3, 2.3) for v0 in (-45 if s < 0 else -3,) for f, z0, z1 in ((GR, 12.2, 12.45), (S, 14.2, 14.62))]; kugel(GO, u, -45 if s < 0 else -3, 19.2, .2, 6)
    for w, a0, a1, z0, z1 in ((W("v", -36, -1), 33.5, 48.5, 6.6, 6.9), (W("v", -4, 1), 33.5, 48.5, 6.6, 6.9), (W("u", 33.5, -1), -36, -4, 6.6, 6.9), (W("v", -37, -1), 65.5, 80.5, 9.6, 9.9), (W("v", -3, 1), 65.5, 80.5, 9.6, 9.9), (W("u", 80.5, 1), -37, -3, 9.6, 9.9)):
        zahnfries(w, a0, a1, z0, z1, .55, GR, .17); sockel(w, a0, a1); l = a1 - a0; n = 4 if l < 16 else 8 if z1 < 8 else 9; t = l / n; [auf(w, GR, vierpass(a0 + i * t, z0 - 1.1, .38).difference(kreis(a0 + i * t, z0 - 1.1, .12, 8)), -.02, .1) for i in range(1, n)]
        if z1 > 8: auf(w, GR, frei(w, box(a0, 5.05, a1, 5.3), .2), -.02, .1)
    for u, v, z in ((33.5, -36, 6.5), (33.5, -4, 6.5), (80.5, -37, 9.4), (80.5, -3, 9.4)): quader(u, v, 1 if u < 50 else -1, 1 if v < -20 else -1, 1.2, z, GR)
    with gruppe("Schmuckdach"):
        kamm("kupfer", (73, -29.5), (73, -10.5), 17.5, .75); [fiale(73, v, 17.4, 2.2, .45, "kupfer", "kupfer") for v in (-29.7, -10.3)]; kamm("kupfer", (57, -43.5), (57, -4.5), 22.5, .6)
        for i in (-1, 1): kugel(GO, 73 + i * 7.5, -37, 19.1, .2, 6)
    for u, v, b, zs in ((48.4, -45, 1, ((2.4, 6.6), (7.4, 11.4))), (65.6, -45, 1, ((2.4, 6.6), (7.4, 11.4))), (48.4, -3, 1, ((7.4, 11.4),)), (65.6, -3, 1, ((7.4, 11.4),)), (80.5, -37, 1.3, ((1.6, 4.9), (6, 9.3))), (65.5, -37, 1.3, ((1.6, 4.9), (6, 9.3)))):
        for achse, mi, q in (("u", u, v), ("v", v, u)):
            for s in (-1, 1):
                w = W(achse, mi + s * b, s)
                for z0, z1 in zs: F = bogenform(q - .36 * b, q + .36 * b, z0, z1, "spitz"); auf(w, "putz_hell", F, -.02, .03); auf(w, GR, F.buffer(.14, join_style=2).difference(F), -.02, .1)
        if b > 1.2: [stumpf(f, u, v, z0, z1, 2 * b + .3, 2 * b + .3) for f, z0, z1 in ((GR, 10.1, 10.4), (S, 12.6, 13))]
    # Der kleine Schornstein: Blendnischen am Sockel, grüne Ringe am Schaft
    for achse, mi, q in (("u", 38., 1.), ("v", 1., 38.)):
        for s in (-1, 1):
            w = W(achse, mi + s * 2.1, s); bogenfries(w, q - 2.1, q + 2.1, 5.15, 5.9, .7, GR)
            for x in (-.95, .95): F = bogenform(q + x - .6, q + x + .6, 1, 4.6, "spitz"); auf(w, "putz_hell", F, -.02, .03); auf(w, GR, F.buffer(.14, join_style=2).difference(F), -.02, .1)
    r = lambda z: 1.7 - .6 * (z - 6) / 23; [dreh(f, 38, 1, [(r(z) - .2, z), (r(z) + d, z), (r(z + h) + d, z + h), (r(z + h) - .2, z + h)], 8) for z in (9, 13.5, 18, 22.5) for f, z, h, d in ((GR, z, .35, .1), (S, z + .5, .2, .14), (GR, z + .85, .35, .1))]


# ---------------------------------------------------------------- Ufer
def kandelaber(u, v):
    dreh("eisen_gruen", u, v, [(.45, 0), (.45, .3), (.2, .5), (.24, .9), (.1, 1.2), (.09, 3.6), (.16, 3.7)], 8); kugel("leuchte", u, v, 4.35, .28); dreh("eisen_gruen", u, v, [(.1, 3.6), (.12, 4.1)], 6)
    for s in (-1, 1): walze("eisen_gruen", (u, v, 3.3), (u + s * .75, v, 3.45), .05, n=5); dreh("eisen_gruen", u + s * .75, v, [(.05, 3.4), (.1, 3.62)], 6); kugel("leuchte", u + s * .75, v, 3.84, .23)


def ufer():
    for u in np.arange(-91, 95, 15.5):
        if abs(u + 79) > 7: dreh("eisen_gruen", u, -58.7, [(.28, 0), (.28, .25), (.1, .5), (.07, 3.6), (.2, 3.7)], 7); kugel("leuchte", u, -58.7, 3.95, .27); dreh("eisen_gruen", u, -58.7, [(.24, 4.2), (.03, 4.45)], 7)


# ---------------------------------------------------------------- Zusammenbau
def verdeckt(H):
    """Körper, die ganz in einem Baukörper stecken, sieht niemand: weg damit."""
    K = []
    for r in H.rufe:
        if r["was"] == "quader" and not r["tief"] and r["a"][5] is not None and min(r["a"][1:3]) > 3 and r["fl"] and r["a"][4] > 5: P = np.concatenate([p for p, _ in r["fl"]]); K.append((P.min(0) + (.12, .12, -9), P.max(0) - (.12, .12, .1)))
    return lambda k: any((k["P"] > a).all() and (k["P"] < b).all() for a, b in K)


def baue():
    vorher = len(KOERPER); H = huelle(); ALLE.clear(); ALLE.extend(dict(achse=o["achse"], ort=o["ort"], sg=o["sg"], form=o["rand"] if o["rand"] is not None else o["form"], tuer=False) for o in H.fen); ALLE.extend(dict(o, tuer=True) for o in OEFFNUNGEN)
    with gruppe("Schmuck"): H.fen = [o for o in H.fen if not (o["achse"] == "v" and o["ort"] in (-33.,) and abs(o["form"].centroid.x - M) < 23)]; fenster(H); kesselhaus(); tuerme(); hallen(); umspannwerk(); zinnen(H); schauseite(); flusstuerme(); bueros(); ufer()
    zu = verdeckt(H); neu = KOERPER[vorher:]; KOERPER[vorher:] = [k for k in neu if not zu(k) or (np.abs(k["P"][:, 0] - M).max() < 1.5 and k["P"][:, 2].max() < 3)]; return KOERPER[vorher:]
