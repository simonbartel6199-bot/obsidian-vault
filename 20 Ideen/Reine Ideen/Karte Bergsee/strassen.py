"""Karte Bergsee: Landstraßen zwischen den Höfen, der Stadt, den Dörfern und der Autobahn, dazu Hofzufahrten, Feldwege und die beiden Register.

Vorgabe (Simon, 01.01.2027): Feldwege und Hofzufahrten, dazu Landstraßen, die die Höfe mit der Stadt, den Dörfern und der Autobahn verbinden; ein Hofregister und ein Straßenregister.
Die Linien sucht dieses Skript einmal (python3 strassen.py, einige Minuten) und legt sie in wegenetz.npz fest. Der normale Bau mit karte.py liest nur diese Datei.
Landstraßen: billigster Weg im Gelände auf einem 50-m-Raster mit 32 Fahrtrichtungen; Steigung, Felder, Bäche, Fluss, Gleise und Autobahn kosten, vorhandene Straßen sind billig.
Feldwege: kürzeste Wege vom Hof zu jedem seiner Felder auf einem 20-m-Raster, am liebsten auf den Grenzen zwischen zwei Feldern. Was schon ein Weg berührt, bekommt keinen zweiten.
"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import gelaende as G, landnutzung as N, hoefe as HO, verkehr as V

HIER = Path(__file__).parent; DATEI = HIER / "wegenetz.npz"
# Landstraßen: Nummer, Arbeitsname, Stationen. Zahl = Hof (die Straße führt an seiner Einfahrt vorbei), Paar = Punkt auf der Karte, Text = Ziel
LAND = [(4, "Talstraße West", ["stadt-west", 4, 7, 10, 18]), (5, "Talstraße Ost", ["nord", 12, 11, 19]), (6, "Querstraße Nord", ["nord", 7]), (7, "Querstraße Süd", [10, 11]),
        (8, "Weststraße", [7, 6, 3]), (9, "Dorfstraße West", [3, "west"]), (10, "Hügelstraße West", [6, 9, 16]), (11, "Südweststraße", [16, 17, 18]),
        (12, "Stadtstraße Ost", ["stadt-ost", 2, 5, 12]), (13, "Oststraße", [5, 8, 14]), (14, "Hügelstraße Ost", [14, 1, 2]), (15, "Südoststraße", [19, 20, 13, 15, 14])]
INNEN, RUCK = 3, 65      # Aufpreis mitten im Feld; so weit rückt eine Straße an die nächste Feldgrenze
ART = dict(land=("Landstraße, 2 × 1 Fahrstreifen", 9, .08, "#c9652b", 75), zufahrt=("Hofzufahrt, asphaltiert", 6.25, .10, "#7a4a86", 60), feldweg=("Feldweg", 4, .15, "#8f7a4f", 22))      # Name, Kronenbreite in m, größte Steigung, Farbe, Strich auf der Karte


def einfahrt(h, weit=0):
    """Ende des vorderen Hofwegs, bei Bedarf einige Meter davor."""
    q = [q for q in h["bau"] if q["art"] == "weg"][-1]; r = q["xy"] - h["mitte"]; u = np.array([np.cos(h["drehung"]), np.sin(h["drehung"])]); u = u * np.sign(r @ u); return q["xy"] + u * (q["l"] / 2 + weit)


def _dicht(p, m=10): return V.gleich(np.asarray(p, float), m)


def kostenraster(g, k, orte, baeche, M):
    """Grundkosten je Rasterzelle: 1 = gewöhnlich. Dazu die Lage von Wasser, Orten, Trassen und Höfen."""
    nx, ny = G.BREITE // M + 1, G.HOEHE // M + 1; x, y = np.arange(nx) * M, np.arange(ny) * M; X, Y = np.meshgrid(x, y); hol = lambda f, o=1: nd.map_coordinates(np.asarray(f, float), [Y / G.DX, X / G.DX], order=o, mode="nearest"); z = hol(np.where(g["wasser"], G.SEE, g["h"]))
    def nahe(p, d): t = np.c_[X.ravel(), Y.ravel()]; return (cKDTree(p).query(t, distance_upper_bound=d)[0] < d).reshape(X.shape)
    r = k["nutzung"]["raster"]; lk = r[np.minimum(Y // N.M, r.shape[0] - 1), np.minimum(X // N.M, r.shape[1] - 1)]; w = {q["id"]: q for q in k["verkehr"]["wege"]}
    return dict(M=M, x=x, y=y, X=X, Y=Y, z=z, land=lk, nahe=nahe, see=nahe(np.vstack([_dicht(k["see"])]), 40) | (lk == N.N["see"]), ort=hol(k["ort"], 0) > .5, bach=nahe(np.vstack([_dicht(p) for p in baeche]), max(25, M * .7)), fluss=nahe(_dicht(g["fluss"]), max(45, M * 1.7)), gleis=nahe(w["bahn4"]["p"], max(30, M * 1.7)), auto=nahe(w["autobahn"]["p"], max(34, M * 1.7)), w=w)


def suchweg(R, teuer, von, nach, steil=.05, rand=3500, drehen=1.05, richt=None):
    """Billigster Weg zwischen zwei Punkten; jeder Schritt darf die Richtung höchstens um 45 Grad ändern."""
    M = R["M"]; a, b = np.array(von, float), np.atleast_2d(np.array(nach, float)); alle, b = b, b[len(b) // 2]; x0, y0 = np.maximum((np.minimum(a, b) - rand) // M, 0).astype(int); x1 = int(min(len(R["x"]), (max(a[0], b[0]) + rand) // M)); y1 = int(min(len(R["y"]), (max(a[1], b[1]) + rand) // M)); Z = R.setdefault("glatt", nd.gaussian_filter(R["z"], 50 / M)); voll = np.pad(Z, 3, mode="edge"); teuer_ = np.pad(teuer, 3, mode="edge"); z, f = Z[y0:y1, x0:x1], teuer[y0:y1, x0:x1]; ny, nx = z.shape; nr = np.arange(z.size).reshape(z.shape); I, J, C = [], [], []
    S = sorted([(i, j) for i in range(-3, 4) for j in range(-3, 4) if np.gcd(i, j) == 1], key=lambda q: np.arctan2(*q)); n = len(S)
    for e, (i, j) in enumerate(S):
        q = (slice(max(0, -i), ny - max(0, i)), slice(max(0, -j), nx - max(0, j))); r = (slice(max(0, i), ny - max(0, -i)), slice(max(0, j), nx - max(0, -j))); l = np.hypot(i, j) * M; m = max(abs(i), abs(j)); h = [z[q]]; kost = [f[q] / 2, f[r] / 2]      # Steigung auch zwischen den Rasterpunkten, sonst springt der Weg über Täler und Rücken
        for u in range(1, m): a_, b_ = i * u / m, j * u / m; kost.append(teuer_[q[0].start + y0 + 3 + round(a_):q[0].start + y0 + 3 + round(a_) + h[0].shape[0], q[1].start + x0 + 3 + round(b_):q[1].start + x0 + 3 + round(b_) + h[0].shape[1]]); h.append(sum(wi * wj * voll[d[0] + y0 + 3 + ia:d[0] + y0 + 3 + ia + h[0].shape[0], d[1] + x0 + 3 + jb:d[1] + x0 + 3 + jb + h[0].shape[1]] for d in [(q[0].start, q[1].start)] for ia, wi in ((int(np.floor(a_)), 1 - a_ % 1), (int(np.ceil(a_)), a_ % 1)) for jb, wj in ((int(np.floor(b_)), 1 - b_ % 1), (int(np.ceil(b_)), b_ % 1))))
        h.append(z[r]); s = sum((np.abs(h1 - h0) / (l / m) / steil) ** 4 for h0, h1 in zip(h, h[1:])) / m; c = (l * (1 + s) * sum(kost) / m).ravel()
        for w, d in ((-4, drehen ** 4), (-1, drehen), (0, 1), (1, drehen), (4, drehen ** 4)): I.append(nr[q].ravel() * n + (e + w) % n); J.append(nr[r].ravel() * n + e); C.append(c * d)
    g = coo_matrix((np.concatenate(C), (np.concatenate(I), np.concatenate(J))), shape=(z.size * n,) * 2).tocsr(); zelle = lambda p: int(np.clip(round(p[1] / M) - y0, 0, ny - 1)) * nx + int(np.clip(round(p[0] / M) - x0, 0, nx - 1)); i = zelle(a); ziele = np.array([zelle(q) for q in alle[::4] if (q >= (x0 * M, y0 * M)).all() and (q < (x1 * M, y1 * M)).all()] or [zelle(b)])
    los = np.arange(n) if richt is None else np.array([e for e, q in enumerate(S) if (q[1] * richt[0] + q[0] * richt[1]) / np.hypot(*q) / np.hypot(*richt) > .7])      # nach einem Halt geht es ungefähr geradeaus weiter
    weit, vor, _ = dijkstra(g, indices=los + i * n, return_predecessors=True, min_only=True); j = int(ziele[weit.reshape(-1, n)[ziele].min(1).argmin()]); b = alle[np.hypot(*(alle - ((j % nx + x0) * M, (j // nx + y0) * M)).T).argmin()]; w = [j * n + int(weit[j * n:j * n + n].argmin())]
    while w[-1] // n != i: w.append(int(vor[w[-1]]))
    w = np.array(w[::-1]) // n; p = np.c_[(w % nx + x0) * M, (w // nx + y0) * M].astype(float); p[0], p[-1] = a, b; return p


def glatt(p, s=3.2):
    p = V.gleich(p); q = nd.gaussian_filter1d(p, s, axis=0, mode="nearest"); return V.gleich(np.vstack([p[:1], q[1:-1], p[-1:]]))


def vorbei(p, hoefe, rand=14):
    """Schiebt eine Straße, die eine Hoffläche streift, nach außen."""
    from karte import innen
    for h in [h for h in hoefe for _ in range(3)]:
        r = np.vstack([h["grund"], h["grund"][:1]]); q = _dicht(r, 4); d, i = cKDTree(q).query(p); drin = innen(r, p[:, 0], p[:, 1]); m = drin | (d < rand); m[0] = m[-1] = False
        if m.any(): v = np.zeros_like(p); w = q[i[m]] - p[m]; l = np.hypot(*w.T)[:, None] + 1e-6; v[m] = np.where(drin[m][:, None], w / l * (l + rand), -w / l * (rand - l)); p = p + np.where(m[:, None], v, nd.gaussian_filter1d(v, 2, axis=0))
    return V.gleich(p)


def ohne_schleife(p, nah=22, lang=900):
    """Schneidet kleine Schleifen heraus, in denen eine Straße gleich wieder zu sich selbst zurückkommt."""
    i, t = 0, V.strecke(p); aus = []
    while i < len(p):
        aus.append(i); j = np.flatnonzero((t > t[i] + 3 * nah) & (t < t[i] + lang) & (np.hypot(*(p - p[i]).T) < nah)); i = int(j[-1]) if len(j) else i + 1
    if len(aus) == len(p) or len(aus) < 20: return p
    q = V.gleich(p[aus]); return V.gleich(np.vstack([q[:1], nd.gaussian_filter1d(q, 1.5, axis=0, mode="nearest")[1:-1], q[-1:]]))


def landstrassen(g, k, orte, baeche):
    R = kostenraster(g, k, orte, baeche, 50); hoefe = k["hoefe"]; feld = np.isin(R["land"], N.FELD); rr = k["nutzung"]["raster"]
    gr = np.vstack([_dicht(np.vstack([r, r[:1]]), 6) for f in k["nutzung"]["felder"] if not f["alm"] for r in f["ringe"]]); hofrand = cKDTree(np.vstack([_dicht(np.vstack([h["grund"], h["grund"][:1]])) for h in hoefe])); stadtnah = nd.binary_dilation(R["ort"], iterations=2)
    gr = gr[(hofrand.query(gr, distance_upper_bound=60)[0] > 60) & ~stadtnah[np.round(gr[:, 1] / 50).astype(int), np.round(gr[:, 0] / 50).astype(int)]]; grenze = cKDTree(gr); rein = grenze.query(np.c_[R["X"].ravel(), R["Y"].ravel()], distance_upper_bound=200)[0].reshape(feld.shape).clip(0, 70)
    # lieber auf den Grenzen zwischen zwei Feldern als mittendurch
    teuer = 1 + feld * (.15 + INNEN * rein / 70) + 3 * R["bach"] + 25 * R["fluss"] + 30 * R["gleis"] + 25 * R["auto"] + 400 * R["see"] + 900 * R["ort"] + .8 * (R["land"] == N.N["moor"])
    for h in hoefe: teuer += 300 * R["nahe"](np.vstack([_dicht(h["mitte"] + (np.vstack([h["grund"], h["grund"][:1]]) - h["mitte"]) * f) for f in (0, .3, .6, 1)]), 45)
    bekannt = [R["w"][q]["p"] for q in ("uferstrasse", "bergstrasse", "zubringer")]; stadt, west = ({o[0]: o[4] for o in orte}[q] for q in ("stadt", "west")); ziel = {}
    # Haltepunkt je Hof: vor der Einfahrt, wo es günstig ist
    def halt(h):
        o, e = einfahrt(h, 130), einfahrt(h); d = np.hypot(R["X"] - o[0], R["Y"] - o[1]); i = np.where(d < 230, teuer + d / 200 + np.abs(R["z"] - R["z"].flat[np.hypot(R["X"] - e[0], R["Y"] - e[1]).argmin()]) / 6, 1e9).argmin(); return np.array([R["X"].flat[i], R["Y"].flat[i]], float)
    halte = {h["nr"]: halt(h) for h in hoefe}; au = R["w"]["autobahn"]["p"]; ziel["nord"] = au[-1];
    rand = lambda ring, p: (q := _dicht(np.vstack([ring, ring[:1]])))[np.hypot(*(q - p).T).argmin()]; ziel["stadt-west"] = rand(stadt, halte[4]); ziel["stadt-ost"] = rand(stadt, halte[2]); q = _dicht(np.vstack([west, west[:1]])); hz = nd.map_coordinates(R["z"], [q[:, 1] / 50, q[:, 0] / 50], order=1); ziel["west"] = q[(hz < 690) & ~nd.map_coordinates(R["see"].astype(float), [q[:, 1] / 50, q[:, 0] / 50], order=1).astype(bool)]
    aus = []; netz = list(bekannt)
    for nr, name, st in LAND:
        orte_ = [halte[q] if isinstance(q, int) else ziel[q] for q in st]; stueck = []
        for a, b in zip(orte_, orte_[1:]):
            t = teuer.copy(); t[R["nahe"](np.vstack([_dicht(p) for p in netz]), 36) & ~R["ort"]] *= .30
            stueck.append(suchweg(R, t, a, b, richt=stueck[-1][-1] - stueck[-1][max(-4, -len(stueck[-1]))] if stueck else None))
        p = np.vstack([stueck[0]] + [q[1:] for q in stueck[1:]]); p = glatt(p, 2)
        d, i = grenze.query(p, distance_upper_bound=RUCK); m = np.isfinite(d); m[:6] = m[-6:] = False; v = np.zeros_like(p); v[m] = grenze.data[i[m]] - p[m]; g1 = nd.gaussian_filter1d(m.astype(float), 2.5) + .15; p = p + nd.gaussian_filter1d(v, 2.5, axis=0) / g1[:, None]; p = glatt(p, 1.5)      # das letzte Stück an die Feldgrenze rücken
        # Stücke, die auf einer vorhandenen Straße laufen, gehören dieser
        d = cKDTree(np.vstack([_dicht(q) for q in netz])).query(p)[0]; neu = nd.binary_closing(np.pad(d > 42, 20, mode="edge"), iterations=12)[20:-20]; l, n = nd.label(neu); teile = []
        for e in range(1, n + 1):
            i = np.flatnonzero(l == e)
            if len(i) < 20: continue
            q = p[i]
            for ende in (0, -1):
                if (ende == 0 and i[0] > 0) or (ende == -1 and i[-1] < len(p) - 1) or d[i[ende]] < 260:
                    alle = np.vstack([_dicht(r) for r in netz]); z = alle[np.hypot(*(alle - q[ende]).T).argmin()]; q = np.vstack([z, q]) if ende == 0 else np.vstack([q, z])
            teile.append(ohne_schleife(vorbei(glatt(q, 1.3), hoefe)))
        print("L", nr, name, [round(V.strecke(q)[-1] / 1000, 1) for q in teile], flush=True); netz += teile; aus += [(nr, q) for q in teile]
    return aus, halte


def kappen(land, zuf):
    """Kürzt blinde Enden, die hinter der letzten Hofzufahrt noch ein Stück weiterlaufen."""
    for n, (nr, p) in enumerate(land):
        rest = np.vstack([q for m, (_, q) in enumerate(land) if m != n]); z = [int(np.hypot(*(p - q[-1]).T).argmin()) for *_, q in zuf if np.hypot(*(p - q[-1]).T).min() < 12]
        if z and np.hypot(*(rest - p[-1]).T).min() > 20 and 3 < len(p) - 1 - max(z) < 30 and np.hypot(*(rest[:, None] - p[None, max(z) + 1:]).T).min() > 20: land[n] = (nr, p[:max(z) + 1])
    return land


def zufahrten(g, k, orte, baeche, land):
    """Je Hof ein kurzer Weg von der Einfahrt zur nächsten Landstraße."""
    R = kostenraster(g, k, orte, baeche, 20); hof = np.zeros(R["X"].shape, bool)
    for h in k["hoefe"]: hof |= R["nahe"](np.vstack([h["mitte"][None] + (h["grund"] - h["mitte"]) * f for f in (.2, .5, .8)] + [_dicht(np.vstack([h["grund"], h["grund"][:1]]))]), 24)
    teuer = 1 + 6 * R["bach"] + 400 * (R["see"] | R["fluss"] | R["gleis"] | R["auto"]) + 40 * hof; alle = np.vstack([_dicht(q) for _, q in land]); nr = np.concatenate([np.full(len(_dicht(q)), n) for n, q in land]); aus = []
    for h in k["hoefe"]:
        a, b = einfahrt(h), einfahrt(h, 45); d = np.hypot(*(alle - einfahrt(h, 130)).T); nah = np.flatnonzero(d < max(260, d.min() + 90)); p = suchweg(R, teuer, b, alle[nah], .07, 500); i = np.hypot(*(alle - p[-1]).T).argmin(); p = V.gleich(np.vstack([a, p]), 10); p[1:-1] = nd.gaussian_filter1d(p, 2.5, axis=0, mode="nearest")[1:-1]; aus.append((h["nr"], int(nr[i]), p))
    print("Zufahrten", [round(V.strecke(p)[-1]) for *_, p in aus], flush=True); return aus, R, hof


def feldwege(k, land, zuf, R, hof):
    """Ein Wegebaum für alle Felder unterhalb der Almen. Rückgabe: Wege (Hof, Linie) und je Feld der Weg, an dem es liegt (-1: an einer Straße)."""
    F = k["nutzung"]["felder"]; tal = [i for i, f in enumerate(F) if not f["alm"]]; M = R["M"]; ny, nx = R["z"].shape; zelle = lambda p: np.clip(np.round(p[:, 1] / M), 0, ny - 1).astype(int) * nx + np.clip(np.round(p[:, 0] / M), 0, nx - 1).astype(int)
    rand = [_dicht(np.vstack([np.vstack([r, r[:1]]) for r in F[i]["ringe"]][0]), 6) for i in tal]; grenze = np.vstack(rand); baum = cKDTree(grenze); an = np.zeros(ny * nx, bool); an[zelle(grenze)] = True; an = an.reshape(ny, nx); feld = np.isin(R["land"], N.FELD)
    sperr = R["see"] | R["fluss"] | R["gleis"] | R["auto"]; f = np.where(an, 1., np.where(feld, 2.2, 1.35)) + 5 * R["bach"] + 300 * sperr + 200 * hof + 8 * R["ort"]; w = {q["id"]: q["p"] for q in k["verkehr"]["wege"]}; s = [q for _, q in land] + [p for *_, p in zuf] + [w["bergstrasse"], w["uferstrasse"]]; start = np.unique(zelle(np.vstack([_dicht(p, 8) for p in s]))); strasse = np.vstack([_dicht(p, 8) for p in s]); oben = int(27500 // M)
    start = start[start >= oben * nx] - oben * nx; f = f[oben:]; z = R["z"][oben:]; hoch = ny - oben; nr = np.arange(f.size).reshape(f.shape); punkt = lambda c: np.c_[c % nx * M, (c // nx + oben) * M].astype(float)
    def graph():
        I, J, C = [], [], []
        for i, j in ((0, 1), (1, 0), (1, 1), (1, -1)):
            q = (slice(0, hoch - i), slice(max(0, -j), nx - max(0, j))); r = (slice(i, hoch), slice(max(0, j), nx - max(0, -j))); l = np.hypot(i, j) * M; s = np.abs(z[q] - z[r]) / l; I.append(nr[q].ravel()); J.append(nr[r].ravel()); C.append((l * (1 + (s / .12) ** 3) * (f[q] + f[r]) / 2).ravel())
        return coo_matrix((np.concatenate(C), (np.concatenate(I), np.concatenate(J))), shape=(f.size,) * 2).tocsr()
    zr = [np.unique(zelle(r)) - oben * nx for r in rand]; zr = [q[(q >= 0) & (q < f.size)] for q in zr]; ist = np.full(f.size, -2); ist[start] = -1; wege = []; am = np.full(len(F), -2); offen = list(range(len(tal))); roh = {}
    def einrasten(c): p = punkt(np.atleast_1d(c)); d, i = baum.query(p, distance_upper_bound=17); m = np.isfinite(d); p[m] = grenze[i[m]]; return p
    def beruehrt(q):      # liegt das Feld schon an Weg oder Straße?
        c = np.unique((zr[q][:, None] + [0, 1, -1, nx, -nx]).ravel()); c = c[(c >= 0) & (c < f.size)]; v = ist[c]; v = v[v > -2]; return int(np.bincount(v + 1).argmax()) - 1 if len(v) else None
    for runde, teil in enumerate((.75, .5, .25, 0)):      # die entferntesten Felder zuerst: ihre Wege kommen an vielen anderen vorbei
        d, vor, _ = dijkstra(graph(), directed=False, indices=start, return_predecessors=True, min_only=True); nah = {q: int(zr[q][d[zr[q]].argmin()]) for q in offen}; folge = sorted(offen, key=lambda q: -d[nah[q]]); ab = np.quantile([d[nah[q]] for q in folge], teil); rest = []
        for q in folge:
            v = beruehrt(q)
            if v is not None: am[tal[q]] = v; continue
            if d[nah[q]] < ab: rest.append(q); continue
            l = [nah[q]]
            while ist[l[-1]] == -2: l.append(int(vor[l[-1]]))
            n = len(wege); wege.append(dict(hof=F[tal[q]]["hof"] + 1, von=int(ist[l[-1]]), zellen=l)); ist[l[:-1]] = n; f.ravel()[l[:-1]] = np.minimum(f.ravel()[l[:-1]], .3); am[tal[q]] = n
        offen = rest; print("Feldwege", runde, len(wege), "offen", len(offen), flush=True)
    st = cKDTree(strasse)
    for w in wege:
        p = einrasten(np.array(w["zellen"])[::-1]); e = strasse[st.query(punkt(np.array(w["zellen"][-1:])))[1][0]] if w["von"] < 0 else None
        if e is None: q = _dicht(wege[w["von"]]["p"], 3); e = q[np.hypot(*(q - p[0]).T).argmin()]
        p = np.vstack([e, p[1:]]); p = V.gleich(p, 12) if V.strecke(p)[-1] > 24 else p
        if len(p) > 4: p[1:-1] = nd.gaussian_filter1d(p, 1.3, axis=0, mode="nearest")[1:-1]
        w["p"] = p
    return wege, am


def suchen():
    """Sucht alle Linien neu und schreibt wegenetz.npz."""
    import karte as K, untergrund as U
    g = K.grundlage(); see, ins = K.uferlinien(); o = [(q[0], q[1], q[2], *K.grenze(q, g["h"], g["A"], g["wasser"], see, ins)) for q in K.ORTE]; b = [p for _, p in K.baeche(g, see)] + [g["fluss"]]; k = U.klassen(g, o); k["verkehr"] = V.netz(g, see, ins, o, b); k["nutzung"] = N.anlegen(g, k, o, b, k["zone"], k["verkehr"]["wege"]); k["hoefe"] = HO.anlegen(g, k, o, b); k["see"] = see; festlegen(g, k, o, b)


def festlegen(g, k, orte, baeche):
    from karte import duenn
    land, _ = landstrassen(g, k, orte, baeche); zuf, R, hof = zufahrten(g, k, orte, baeche, land); land = kappen(land, zuf); wege, am = feldwege(k, land, zuf, R, hof); lin = [p for _, p in land] + [p for *_, p in zuf] + [duenn(w["p"], .8) for w in wege]
    np.savez_compressed(DATEI, punkte=np.round(np.vstack(lin), 1).astype("f4"), laenge=np.array([len(p) for p in lin]), land=np.array([n for n, _ in land]), zufahrt=np.array([(a, b) for a, b, _ in zuf]), feldweg=np.array([(w["hof"], w["von"]) for w in wege]), feld=am)
    print("Feldwege", len(wege), f'{sum(V.strecke(w["p"])[-1] for w in wege) / 1000:.0f} km', "Felder ohne Weg", sum(am[i] == -2 for i, f in enumerate(k["nutzung"]["felder"]) if not f["alm"]), flush=True)


# ---- Bau: aus den festgelegten Linien werden Straßen mit Höhenplan ----
def _kreuzung(p, q, nah=20):
    """Stellen, an denen Linie p die Linie q quert (Index in p, Index in q)."""
    d, j = cKDTree(q).query(p); l, n = nd.label(d < nah); return [(i := np.flatnonzero(l == e))[d[i].argmin()] for e in range(1, n + 1)], j


def _plan(p, grund, steil, fest=(), ueber=()):
    """Höhenplan nah am Gelände; fest = (Index, Höhe) an den Enden, ueber = (Index, Mindesthöhe) an Kreuzungen."""
    t = V.strecke(p); z = V.hoehenplan(p, nd.gaussian_filter1d(grund, 4, mode="nearest") + .6, steil)
    for i, h in ueber: z = np.maximum(z, h - np.abs(t - t[i]) * steil * .7)
    for i, h in fest: z = z + (h - z[i]) * np.clip(1 - np.abs(t - t[i]) / max(60, abs(h - z[i]) / (steil * .25)), 0, 1)
    return z


def anlegen(g, k, baeche):
    """Liest wegenetz.npz und gibt alle Straßen mit Nummer, Höhe, Brücken und Anschlüssen zurück."""
    d = np.load(DATEI); P = [q.astype(float) for q in np.split(d["punkte"], np.cumsum(d["laenge"])[:-1])]; nl, nz = len(d["land"]), len(d["zufahrt"]); F = k["nutzung"]["felder"]
    if len(d["feld"]) != len(F): raise ValueError("Die Felder haben sich geändert: python3 strassen.py sucht die Wege neu")
    hol = lambda p: nd.map_coordinates(np.where(g["wasser"], G.SEE, g["h"]), [p[:, 1] / G.DX, p[:, 0] / G.DX], order=1, mode="nearest"); alt = {w["id"]: w for w in k["verkehr"]["wege"]}; nass = cKDTree(np.vstack([V.gleich(p, 10) for p in baeche])); fluss = cKDTree(V.gleich(g["fluss"], 10)); name = {n: a for n, a, _ in LAND}; aus = []; fertig = [(w["p"], w["z"]) for q, w in alt.items() if q in ("uferstrasse", "bergstrasse", "zubringer", "autobahn")]
    muend = [p[-1] for p in P[nl:nl + nz]]
    def bauen(nr, art, p, **mehr):
        _, br, steil, *_ = ART[art]; gr = hol(p); fest, ueber = [(int(i), float(gr[i]) + .6) for q in muend if art == "land" for w in [np.hypot(*(p - q).T)] for i in [w.argmin()] if w[i] < 15], []      # an den Einmündungen der Höfe liegt die Straße auf dem Gelände
        for e in (0, len(p) - 1):
            if art == "zufahrt" and e == 0: fest.append((0, float(gr[0]) + .2)); continue
            b = min(((np.hypot(*(q - p[e]).T).min(), i) for i, (q, _) in enumerate(fertig))); q, z = fertig[b[1]]
            if b[0] < 25: fest.append((e, float(z[np.hypot(*(q - p[e]).T).argmin()])))
        for w, hoch in (("bahn4", 8), ("autobahn", 6.5)):
            q = alt[w]
            for i in _kreuzung(p, q["p"])[0]:
                if min(i, len(p) - 1 - i) > 12: ueber.append((i, float(q["z"][np.hypot(*(q["p"] - p[i]).T).argmin()]) + hoch))
        fl, _ = fluss.query(p); ueber += [(int(i), float(gr[i]) + 4.5) for i in np.flatnonzero(fl < 30)]; z = _plan(p, gr, steil * .9, fest, ueber); wasser = (nass.query(p)[0] < br / 2 + 8) | (fl < 42); bruecke = nd.binary_dilation(wasser, iterations=1) | (z - gr > 10); tunnel = z - gr < -15
        for i, _ in ueber: bruecke[max(0, i - 2):i + 3] = True
        l, n = nd.label(tunnel); tunnel = (np.bincount(l.ravel(), minlength=n + 1) >= 5)[l] & (l > 0); w = dict(nr=nr, art=art, name=mehr.pop("name"), breite=br, p=p, z=z, grund=gr, bruecke=bruecke & ~tunnel, tunnel=tunnel, laenge=float(V.strecke(p)[-1]) / 1000, steigung=float(np.abs(np.diff(z) / np.maximum(np.hypot(*np.diff(p, axis=0).T), 1)).max()), **mehr); fertig.append((p, z)); aus.append(w); return w
    for n, p in zip(d["land"], P): bauen(f"L {n}", "land", p, name=name[n])
    # Anschlussstelle Süd: vier Auffahrten in Rautenform
    au, q = alt["autobahn"], next(w for w in aus if w["nr"] == "L 7"); i = _kreuzung(q["p"], au["p"])[0][0]; j = int(np.hypot(*(au["p"] - q["p"][i]).T).argmin()); va = au["p"][j + 2] - au["p"][j - 2]; va /= np.hypot(*va); n = np.array([-va[1], va[0]]); rampen = []
    for s in (-1, 1):
        r = q["p"][[np.argmin(np.abs((q["p"][max(0, i - 12):i + 13] - q["p"][i]) @ n - s * 70)) + max(0, i - 12)]][0]; zr = float(q["z"][np.hypot(*(q["p"] - r).T).argmin()])
        for w in (-1, 1): e = au["p"][j + w * 26]; ve = au["p"][j + w * 26 + 1] - au["p"][j + w * 26 - 1]; ne = np.array([-ve[1], ve[0]]) / np.hypot(*ve); e = e + ne * s * 18; c = e - ve / np.hypot(*ve) * w * 170 + ne * s * 32; u = np.linspace(0, 1, 30)[:, None]; p = V.gleich((1 - u) ** 2 * r + 2 * u * (1 - u) * c + u ** 2 * e, 12); rampen.append(dict(p=p, z=np.linspace(zr, float(au["z"][j + w * 26]), len(p))))
    for (h, l), p in zip(d["zufahrt"], P[nl:]): bauen(f"Z {h}", "zufahrt", p, name=f"Zufahrt Hof {h}", hof=int(h), an=f"L {l}")
    zaehl = {}; wege = []
    for (h, von), p in zip(d["feldweg"], P[nl + nz:]): zaehl[h] = zaehl.get(h, 0) + 1; wege.append(dict(nr=f"F {h}-{zaehl[h]:03d}", hof=int(h), von=int(von), p=p, laenge=float(V.strecke(p)[-1]) / 1000))
    nah = np.concatenate([np.full(len(w["p"]), i) for i, w in enumerate(aus)]); st = cKDTree(np.vstack([w["p"] for w in aus])); haupt = [("L 1", alt["uferstrasse"]["p"]), ("L 2", alt["bergstrasse"]["p"])]
    def strasse(p): p = np.atleast_2d(p); c = [(float(a.min()), aus[nah[b[a.argmin()]]]["nr"]) for a, b in [st.query(p)]] + [(float(cKDTree(q).query(p)[0].min()), n) for n, q in haupt]; return min(c)[1]
    for w in wege: w["an"] = wege[w["von"]]["nr"] if w["von"] >= 0 else strasse(w["p"][:1])
    zaehl = {}
    for f, w in zip(F, d["feld"]): h = f["hof"] + 1; zaehl[h] = zaehl.get(h, 0) + 1; f["schlag"] = f"{h}/{zaehl[h]:03d}"; f["weg"] = None if f["alm"] else wege[w]["nr"] if w >= 0 else strasse(np.vstack(f["ringe"]))
    return dict(strassen=aus, rampen=rampen, feldwege=wege, sued=q["p"][i], nord=au["p"][-1])


def entfernungen(k, orte):
    """Kilometer auf der Straße von jedem Hof zur Grenze der Orte und zur nächsten Anschlussstelle."""
    s = k["strassen"]; l = [(q["nr"], q["p"]) for q in s["strassen"]] + [(a, next(w["p"] for w in k["verkehr"]["wege"] if w["id"] == b)) for a, b in (("L 1", "uferstrasse"), ("L 2", "bergstrasse"), ("L 3", "zubringer"))] + [(w["nr"], w["p"]) for w in k["stadt"]["wege"] if w["art"] == "fahr"]; an = np.cumsum([0] + [len(p) for _, p in l]); alle = np.vstack([p for _, p in l]); I, J, C = [], [], []
    for (_, p), a in zip(l, an): I += range(a, a + len(p) - 1); J += range(a + 1, a + len(p)); C += np.hypot(*np.diff(p, axis=0).T).tolist()
    for e, (_, p) in enumerate(l):
        andere = np.r_[np.arange(0, an[e]), np.arange(an[e + 1], len(alle))]; b = cKDTree(alle[andere])
        for i in (an[e], an[e + 1] - 1):
            for q in b.query_ball_point(alle[i], 30): I.append(i); J.append(int(andere[q])); C.append(float(np.hypot(*(alle[andere[q]] - alle[i]))) + .1)
    from karte import innen
    ring = {o[0]: np.vstack([o[4], o[4][:1]]) for o in orte}
    g = coo_matrix((C, (I, J)), shape=(len(alle),) * 2).tocsr(); start = [int(an[[n for n, _ in l].index(f"Z {h['nr']}")]) for h in k["hoefe"]]; d = dijkstra(g, directed=False, indices=start); ziele = {q: np.flatnonzero(innen(ring[q], alle[:, 0], alle[:, 1]) | (cKDTree(V.gleich(ring[q], 10)).query(alle)[0] < 30)) for q in ("stadt", "west", "ost")}; ziele["autobahn"] = np.flatnonzero((np.hypot(*(alle - s["sued"]).T) < 30) | (np.hypot(*(alle - s["nord"]).T) < 30)); aus = []
    for i in range(len(start)): v = {q: float(d[i, z].min()) / 1000 for q, z in ziele.items()}; assert all(np.isfinite(list(v.values()))), (i + 1, v); aus.append(v)
    return aus


# ---- Karten ----
def ko(v, n=1): return f"{v:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
def _teile(w, m): return V._zuege(w, m)


def wahr(k):
    """Landstraßen, Auffahrten, Zufahrten und Feldwege in wahrer Breite."""
    from karte import pfad, duenn
    s = k["strassen"]; o = ['<g id="strassen-wahre-breite" fill="none" stroke-linejoin="round" stroke-linecap="round">\n<!-- Feldwege, 4 m breit, Nummern im Straßenregister -->']
    for h in range(1, HO.ANZAHL + 1): o.append(f'<path id="feldwege-hof-{h}" stroke="#a8946a" stroke-width="{ART["feldweg"][1]}" d="{"".join(pfad(w["p"]) for w in s["feldwege"] if w["hof"] == h)}"/>')
    for r in s["rampen"]: o.append(f'<!-- Auffahrt Anschlussstelle Süd --><path d="{pfad(duenn(r["p"], .3))}" stroke="#55585c" stroke-width="7.5"/>')
    for w in s["strassen"]:
        p = "".join(pfad(duenn(q, .3)) for q in _teile(w, ~w["tunnel"])); o.append(f'<!-- {w["nr"]}, {w["name"]}, {ko(w["breite"], 2 if w["art"] == "zufahrt" else 0)} m breit --><path d="{p}" stroke="#55585c" stroke-width="{w["breite"]}"/>' + (f'<path d="{p}" stroke="#fff" stroke-width=".3" stroke-dasharray="4 8"/>' if w["art"] == "land" else ""))
    return "\n".join(o + ["</g>"])


def zeichen(k, nummern=False, faktor=1.):
    """Landstraßen und Zufahrten als breite Kartenzeichen, auf Wunsch mit Nummernschildern."""
    from karte import pfad, duenn
    s = k["strassen"]; P = lambda p: pfad(duenn(p, 2)); o = ['<g id="landstrassen" fill="none" stroke-linejoin="round" stroke-linecap="round">']
    for w in s["strassen"]:
        _, _, _, farbe, bz = ART[w["art"]]; bz *= faktor; t, b, off = ("".join(P(q) for q in _teile(w, m)) for m in (w["tunnel"], w["bruecke"], ~w["tunnel"])); o.append(f'<!-- {w["nr"]} {w["name"]}: {ko(w["laenge"], 1 if w["art"] == "land" else 2)} km, Steigung bis {ko(w["steigung"] * 100)} %, {w["z"].min():.0f} bis {w["z"].max():.0f} m hoch (Entwurf) -->\n<path d="{off}" stroke="#fffdf6" stroke-width="{bz + 45 * faktor:.0f}"/>' + (f'<path d="{b}" stroke="#222" stroke-width="{bz + 65 * faktor:.0f}" stroke-linecap="butt"/><path d="{b}" stroke="#fffdf6" stroke-width="{bz + 30 * faktor:.0f}"/>' if b and w["art"] == "land" else "") + f'<path d="{off}" stroke="{farbe}" stroke-width="{bz:.0f}"/>' + (f'<path d="{t}" stroke="{farbe}" stroke-width="{bz * .8:.0f}" stroke-dasharray="110 90" stroke-linecap="butt"/>' if t else ""))
    o += [f'<path d="{P(r["p"])}" stroke="{ART["land"][3]}" stroke-width="{45 * faktor:.0f}"/>' for r in s["rampen"]]; o.append(f'</g>\n<!-- Anschlussstelle Süd --><circle cx="{s["sued"][0]:.0f}" cy="{s["sued"][1]:.0f}" r="150" fill="#fff" stroke="#1a1a1a" stroke-width="45"/>'); return "\n".join(o)


def schilder(k):
    s = k["strassen"]; o = ['<g id="strassennummern" font-weight="700" text-anchor="middle" font-size="330" fill="#fff" stroke-width="35">']; da = [h["mitte"] - (0, 560) for h in k["hoefe"]]; l = [(w["nr"], w["p"], ART["land"][3]) for w in s["strassen"] if w["art"] == "land" and w["laenge"] > 1.5]; l += [(a, next(w["p"] for w in k["verkehr"]["wege"] if w["id"] == b), f) for a, b, f in (("A 1", "autobahn", "#c8342b"), ("L 1", "uferstrasse", "#c98a10"), ("L 2", "bergstrasse", "#8a5a2b"), ("L 3", "zubringer", "#c98a10"))]
    for nr, p, f in l:
        for teil in ((.5,) if V.strecke(p)[-1] < 14000 else (.25, .75)):
            c = p[int(len(p) * max(.1, teil - .15)):int(len(p) * min(.9, teil + .15)) + 1]; n = np.min([np.hypot(*(c - q).T) for q in da], axis=0); x, y = c[np.minimum(n, 1500).argmax()]; da.append(np.array([x, y])); b = 380 + 190 * len(nr) - 190; o.append(f'<!-- {nr} --><rect x="{x - b / 2:.0f}" y="{y - 210:.0f}" width="{b}" height="420" rx="70" fill="{f}" stroke="#fff"/><text x="{x:.0f}" y="{y + 118:.0f}">{nr}</text>')
    return "\n".join(o + ["</g>"])


def karte(k, teile):
    """Karte Straßen: alle Straßen mit Nummern, Hofzufahrten und Feldwege."""
    import untergrund as U, stadt as T
    from karte import pfad, duenn
    a = k["nutzung"]; v = k["verkehr"]; GR = V.GRUND; nr = {q[0]: i for i, q in enumerate(GR)}; um = np.array([nr.get(q[0], nr["feld"]) for q in N.LAND]); fl = np.bincount(um, N.flaechen_km2(a), len(GR)); s = k["strassen"]; P = lambda p: pfad(duenn(p, 2))
    fein = ['<g id="feldgrenzen" fill="none" stroke="#c9d09a" stroke-width="10"><path d="' + "".join(pfad(duenn(r, 6), True) for f in a["felder"] for r in f["ringe"]) + f'"/></g>\n<path id="waldflaeche" fill="{GR[1][2]}" fill-rule="evenodd" d="{N.waldpfad(a)}"/>', '<!-- Feldwege, zum Lesen verbreitert --><g id="feldwege" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-width="%d" stroke="%s">' % (ART["feldweg"][4], ART["feldweg"][3])] + [f'<path d="{"".join(pfad(w["p"]) for w in s["feldwege"] if w["hof"] == h)}"/>' for h in range(1, HO.ANZAHL + 1)] + ["</g>"]
    o = [T.wahr(k), '<g id="uebrige-strassen" fill="none" stroke-linejoin="round">']
    for w in v["wege"]:
        _, _, _, farbe, bz = V.ART[w["art"]]; p = "".join(P(q) for q in _teile(w, ~w["tunnel"])); bahn = "gleis" in w["art"]; o.append(f'<!-- {w["name"]} --><path d="{p}" stroke="#fffdf6" stroke-width="{bz + 45}"/><path d="{p}" stroke="{farbe}" stroke-width="{bz}"/>' + (f'<path d="{p}" stroke="#fff" stroke-width="{bz * .5:.0f}" stroke-dasharray="220 220"/>' if bahn else ""))
    o += ["</g>", zeichen(k), T.zeichen(k), wahr(k), "\n".join(HO.bauzeichnung(h) for h in k["hoefe"]), schilder(k), '<g id="hofzeichen" font-weight="700" text-anchor="middle">']
    for h in k["hoefe"]: x, y = h["mitte"]; o.append(f'<!-- Hof {h["nr"]} --><path d="M{x:.0f},{y - 150:.0f}l-130,-170h-130v-460h520v460h-130z" fill="#fff" stroke="#8a1216" stroke-width="38"/><text x="{x:.0f}" y="{y - 420:.0f}" font-size="370" fill="#8a1216">{h["nr"]}</text>')
    o.append("</g>"); lin = lambda f, b, d="": f'<path d="M0,0h900" stroke="#fffdf6" stroke-width="{b + 70}"/><path d="M0,0h900" stroke="{f}" stroke-width="{b}"{d}/>'
    mu = [(lin("#c8342b", 240), "Autobahn (A 1)"), (lin("#e8a11c", 200), "Landstraße am See, Zubringer (L 1, L 3)"), (lin("#8a5a2b", 120), "Landstraße durch die Berge (L 2)"), (lin(ART["land"][3], 120), "Landstraße zu den Höfen (L 4 bis L 15)"), ('<path d="M0,0h900" stroke="#222" stroke-width="210"/><path d="M0,0h900" stroke="#fffdf6" stroke-width="160"/>' + f'<path d="M0,0h900" stroke="{ART["land"][3]}" stroke-width="120"/>', "schwarzer Rand: Brücke"), (lin(ART["zufahrt"][3], 100), "Hofzufahrt (Z 1 bis Z 20)"), (f'<path d="M0,0h900" stroke="{ART["feldweg"][3]}" stroke-width="45"/>', "Feldweg, Nummern im Register"), (lin("#b5475f", 90), "Boulevard ohne Autos, siehe Stadtplan"), ('<circle cx="450" r="170" fill="#fff" stroke="#1a1a1a" stroke-width="45"/>', "Anschlussstelle Süd"), ('<path d="M450,290l-120,-130h-130v-420h500v420h-130z" fill="#fff" stroke="#8a1216" stroke-width="45"/>', "Hof")]
    return U.themenkarte("Straßen", "Karte Bergsee, Entwurf. Linien zum Lesen verbreitert, darin die wahre Breite. Nummern wie im Straßenregister.", um[a["grob"]], GR, teile, "", mu, schummer=.5, detail="\n".join(fein), fl=fl, oben="\n".join(o))


# ---- Daten, Zahlen, Register ----
def daten(k):
    """Für die 3D-Ansicht, im selben Format wie verkehr.daten()."""
    f = lambda p, z, b, farbe: dict(art="berg", b=b, f=farbe, p=np.c_[p * 10, z * 10, np.zeros(len(p))].round().astype(int).ravel().tolist()); aus = []
    for w in k["strassen"]["strassen"]: q = f(w["p"], w["z"], w["breite"], ART[w["art"]][3]); q["p"][3::4] = (w["bruecke"] + 2 * w["tunnel"]).astype(int).tolist(); aus.append(q)
    return aus + [f(r["p"], r["z"], 7.5, ART["land"][3]) for r in k["strassen"]["rampen"]]


def nummern(k): return [[w["nr"], w["name"], *np.round(w["p"][len(w["p"]) * i // 4]).astype(int).tolist()] for w in k["strassen"]["strassen"] if w["art"] == "land" and w["laenge"] > 1 for i in ((2,) if w["laenge"] < 8 else (1, 3))]
def feldwegpfad(k):
    from karte import pfad, duenn
    return "".join(pfad(duenn(w["p"], 3)) for w in k["strassen"]["feldwege"])


def _stellen(m): return int(nd.label(m)[1])


def register(k, orte):
    """Straßenregister und Hofregister als Notiz und als Datendatei. Gibt die Zahlen für zahlen.json zurück."""
    import stadt as T, gassen as GA
    stadtwege = sorted(k["stadt"]["wege"], key=lambda w: (w["nr"][0], int(w["nr"][2:]))); s, v = k["strassen"], {w["id"]: w for w in k["verkehr"]["wege"]}; weit = entfernungen(k, orte); F = k["nutzung"]["felder"]; runde = lambda p, n=0: [[round(float(a), n) if n else int(round(float(a))), round(float(b), n) if n else int(round(float(b)))] for a, b in p]; lage = lambda p: f"x {ko(p[0], 0)} · y {ko(p[1], 0)}"; from karte import duenn
    fest = [("A 1", v["autobahn"], "Autobahn", "Südrand der Karte", "Anschlussstelle Nord vor der Stadt"), ("L 1", v["uferstrasse"], "Uferstraße", "Stadt, Ostseite", "Dorf Westufer"), ("L 2", v["bergstrasse"], "Bergstraße", "Stadt, Ostseite (L 1)", "Dorf Ostufer"), ("L 3", v["zubringer"], "Zubringer", "Anschlussstelle Nord", "L 1 in der Stadtmitte")]
    zl = [dict(nr=n, name=a, art=w["name"], km=w["laenge"], breite=w["breite"], von=x, nach=y, steigung=w["steigung"], bruecken=_stellen(w["bruecke"]), tunnel=_stellen(w["tunnel"]), hoehe=(w["z"].min(), w["z"].max()), p=w["p"]) for n, w, a, x, y in fest]; je = {}
    for w in s["strassen"]:
        if w["art"] == "land": je.setdefault(w["nr"], []).append(w)
    kette = {f"L {n}": st for n, _, st in LAND}; ort = {"stadt-west": "Stadtgrenze West", "stadt-ost": "Stadtgrenze Ost", "nord": "Anschlussstelle Nord", "west": "Dorf Westufer"}; wort = lambda q: f"Hof {q}" if isinstance(q, int) else ort[q]; an = {}
    for w in s["strassen"]:
        if w["art"] == "zufahrt": an.setdefault(w["an"], []).append(w["hof"])
    for n, l in je.items(): zl.append(dict(nr=n, name=l[0]["name"], art=ART["land"][0], km=sum(w["laenge"] for w in l), breite=9, von=wort(kette[n][0]), nach=wort(kette[n][-1]), steigung=max(w["steigung"] for w in l), bruecken=sum(_stellen(w["bruecke"]) for w in l), tunnel=sum(_stellen(w["tunnel"]) for w in l), hoehe=(min(w["z"].min() for w in l), max(w["z"].max() for w in l)), teile=[w["p"] for w in l]))
    zuf = [w for w in s["strassen"] if w["art"] == "zufahrt"]; fw = {h: [w for w in s["feldwege"] if w["hof"] == h] for h in range(1, HO.ANZAHL + 1)}; kopf = "---\ntyp: idee\ndokumentart: arbeit\nart: Landschaft\nstatus: entwurf\ntags: [idee]\n---\n"
    regel = lambda was: f"Erzeugt von `strassen.py`, nicht von Hand ändern. Maßgeblich ist die Karte. Form nach [[Leitfaden Register und Chroniken]]{was}"
    t = [kopf + "# Straßenregister Karte Bergsee\n", "*(Entwurf)* Gehört zu [[Idee Karte Bergsee]].\n", "**Zweck:** jede Straße und jeder Weg der Karte mit Nummer, Länge und Verlauf. Die Nummern stehen auf [[Karte Bergsee Straßen.svg]].\n", "**Aufnahme:** alles, worauf ein Fahrzeug fährt, außerhalb der Höfe. Gleise und Fähren stehen in [[Verkehr Karte Bergsee]]. In der Stadt stehen die Hauptstraßen; dazu die Gassen der fertigen Viertel. Die Straßen der Dörfer folgen, wenn es sie gibt.\n",
         "**Nummern:** A = Autobahn, L = Landstraße, S = Stadtstraße für Autos, B = Boulevard ohne Autos, G = Gasse der Altstadt, N = Straße in den anderen Vierteln, Z = Hofzufahrt (Nummer des Hofs), F = Feldweg (Nummer des Hofs, dann laufend). Die Namen sind Arbeitsnamen; richtige Namen kommen ganz zum Schluss.\n", regel(", Aufbau nach dem Straßenregister von Firbrook.") + "\n",
         "## Autobahn und Landstraßen\n", "| Nummer | Arbeitsname | Länge | Breite | Von | Nach | Höfe | Steigung bis | Höhe | Brücken | Tunnel |\n|---|---|---|---|---|---|---|---|---|---|---|"]
    t += ["\n".join(f"| **{q['nr']}** | {q['name']} | {ko(q['km'])} km | {ko(q['breite'], 0)} m | {q['von']} | {q['nach']} | {', '.join(map(str, sorted(an.get(q['nr'], [])))) or '—'} | {ko(q['steigung'] * 100)} % | {ko(q['hoehe'][0], 0)} bis {ko(q['hoehe'][1], 0)} m | {q['bruecken'] or '—'} | {q['tunnel'] or '—'} |" for q in zl) + "\n", "Spalte Höfe: Höfe, deren Zufahrt an dieser Straße liegt. L 2 ist nur für Wirtschaft und Anlieger frei, dazu zählen die Höfe.\n",
          "## Straßen der Stadt\n", "Lage und Viertel stehen auf [[Karte Bergsee Stadtplan.svg]].\n", "| Nummer | Arbeitsname | Art | Länge | Breite | Steigung bis | Brücken | Unter den Gleisen |\n|---|---|---|---|---|---|---|---|\n" + "\n".join(f"| **{w['nr']}** | {w['name']} | {T.ART[w['art']][0]} | {ko(w['laenge'])} km | {w['breite']} m | {ko(w['steigung'] * 100)} % | {_stellen(w['bruecke']) or '—'} | {len(w['unter']) or '—'} |" for w in stadtwege) + "\n",
          *[x for n, e in k["stadt"]["gassen"].items() for x in (f"## {GA.PLAN[n]['wort']}: {n}\n", f"Alle Nummern stehen auf [[Karte Bergsee {n}.svg]], jeder Verlauf in `Strassenregister.json`. Hier stehen die wichtigsten.\n", "| Nummer | Arbeitsname | Länge | Breite | Brücke |\n|---|---|---|---|---|\n" + "\n".join(f"| **{w['nr']}** | {w['name']} | {ko(w['laenge'], 0)} m | {ko(w['b'], 0)} m | {'ja' if w['bruecke'] else '—'} |" for w in e["wege"] if w["art"] == "haupt") + "\n", "| Art | Nummern | zusammen |\n|---|---|---|\n" + "\n".join(f"| {t_} | {len(l)} | {ko(sum(w['laenge'] for w in l) / 1000)} km |" for t_, l in ((GA.PLAN[n].get("art", GA.ART)[a][0], l) for a in GA.ART for l in [[w for w in e["wege"] if w["art"] == a]] if l)) + "\n")],
          "## Anschlussstellen\n", f"| Anschlussstelle | Lage | Verbindet |\n|---|---|---|\n| **Nord** | {lage(s['nord'])} | A 1, L 3, L 5, L 6 |\n| **Süd** | {lage(s['sued'])} | A 1, L 7 |\n",
          "## Hofzufahrten\n", "| Nummer | Hof | Länge | Mündet in | Lage der Einfahrt |\n|---|---|---|---|---|\n" + "\n".join(f"| **{w['nr']}** | Hof {w['hof']} | {ko(w['laenge'] * 1000, 0)} m | {w['an']} | {lage(w['p'][0])} |" for w in zuf) + "\n",
          "## Feldwege\n", "Jeder einzelne Feldweg steht mit Verlauf in `Strassenregister.json`.\n", "| Hof | Nummern | Wege | zusammen | längster |\n|---|---|---|---|---|\n" + "\n".join(f"| Hof {h} | F {h}-001 bis F {h}-{len(l):03d} | {len(l)} | {ko(sum(w['laenge'] for w in l))} km | {ko(max(w['laenge'] for w in l))} km |" for h, l in fw.items()) + f"\n| **zusammen** | | **{ko(len(s['feldwege']), 0)}** | **{ko(sum(w['laenge'] for w in s['feldwege']), 0)} km** | |\n",
          "## Abfragen\n", "```\npython3 register.py strasse \"L 8\"     Länge, Verlauf und Höfe einer Straße\npython3 register.py hof 7             alles zu einem Hof\npython3 register.py schlag 7/012      ein Feld mit Frucht, Größe und Weg\npython3 register.py punkt 15900 47700 was an einer Stelle der Karte liegt\n```\n"]
    (HIER / "Straßenregister Karte Bergsee.md").write_text("\n".join(t), encoding="utf-8")
    js = {q["nr"]: dict(name=q["name"], art=q["art"], km=round(float(q["km"]), 2), breite=q["breite"], von=q["von"], nach=q["nach"], verlauf=[runde(duenn(p, 2)) for p in q.get("teile", [q.get("p")])]) for q in zl}; js.update({w["nr"]: dict(name=w["name"], art=T.ART[w["art"]][0], km=round(w["laenge"], 2), breite=w["breite"], von="Stadt", nach="Stadt", verlauf=[runde(duenn(w["p"], 2))]) for w in stadtwege}); js.update({w["nr"]: dict(name=w["name"], art=w["artname"], km=round(w["laenge"] / 1000, 3), breite=w["b"], von=n, nach=n, verlauf=[runde(duenn(w["p"], .5))]) for n, e in k["stadt"]["gassen"].items() for w in e["wege"]}); js.update({w["nr"]: dict(name=w["name"], art=ART["zufahrt"][0], km=round(w["laenge"], 3), breite=6.25, von=f"Hof {w['hof']}", nach=w["an"], verlauf=[runde(w["p"][::2].tolist() + [w["p"][-1]])]) for w in zuf}); js.update({w["nr"]: dict(art="Feldweg", hof=w["hof"], km=round(w["laenge"], 3), breite=4, von=w["an"], verlauf=[runde(w["p"])]) for w in s["feldwege"]})
    (HIER / "Strassenregister.json").write_text(json.dumps(dict(hinweis="Entwurf, erzeugt von strassen.py; x und y in Metern wie auf der Karte", strassen=js), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # ---- Höfe ----
    H = k["hoefe"]; sl = {h["nr"]: [f for f in F if f["hof"] == h["nr"] - 1] for h in H}; fr = [(i, N.LAND[i][1]) for i in N.FELD]; kurz = {"Weizen und Dinkel": "Weizen, Dinkel", "Gerste, Hafer und Roggen": "Gerste, Hafer, Roggen"}; zahl = lambda x: ko(x, 0) if x >= .5 else "—"; z = {w["hof"]: w for w in zuf}; ha = lambda h, i: sum(f["km2"] * 100 for f in sl[h["nr"]] if f["art"] == i and not f["alm"])
    t = [kopf + "# Hofregister Karte Bergsee\n", "*(Entwurf)* Gehört zu [[Idee Karte Bergsee]].\n", "**Zweck:** jeder Hof mit Lage, Land, Anbau, Tieren und Anschluss auf einen Blick. Gebäude, Hofpläne und Bemessung stehen in [[Höfe Karte Bergsee]].\n", "**Aufnahme:** jeder Betrieb mit eigenem Land außerhalb der Orte.\n", "**Nummern:** Hof 1 bis 20 wie auf [[Karte Bergsee Höfe.svg]]. Ein Feld heißt Schlag und trägt die Nummer des Hofs, dann laufend, etwa 7/012. Namen kommen ganz zum Schluss.\n", regel(".") + "\n",
         "## Lage und Anschluss\n", "| Hof | Schwerpunkt | Lage | Höhe | Land | Schläge | Hoffläche | Zufahrt | Straße |\n|---|---|---|---|---|---|---|---|---|\n" + "\n".join(f"| **{h['nr']}** | {h['art']} | {lage(h['mitte'])} | {ko(h['hoehe'], 0)} m | {ko(sum(h['ha'].values()), 0)} ha | {len(sl[h['nr']])} | {ko(h['flaeche_ha'])} ha | {z[h['nr']]['nr']}, {ko(z[h['nr']]['laenge'] * 1000, 0)} m | {z[h['nr']]['an']} |" for h in H) + "\n",
         "## Wege in die Orte\n", "Kilometer auf der Straße bis zur Ortsgrenze und bis zur nächsten Anschlussstelle der Autobahn. Durch die Stadt zählen die Stadtstraßen S 1 bis S 4, die Uferstraße und der Zubringer.\n", "| Hof | Stadt | Dorf Westufer | Dorf Ostufer | Autobahn |\n|---|---|---|---|---|\n" + "\n".join(f"| **{h['nr']}** | {ko(w['stadt'])} | {ko(w['west'])} | {ko(w['ost'])} | {ko(w['autobahn'])} |" for h, w in zip(H, weit)) + "\n",
         "## Was auf den Feldern steht\n", "Hektar im Tal und Hügelland, ohne Almen. Die Karte zeigt ein Jahr, danach wechseln die Früchte.\n", "| Hof | " + " | ".join(kurz.get(n, n) for _, n in fr) + " | Alm |\n|---" * 1 + "|---" * (len(fr) + 1) + "|\n" + "\n".join(f"| **{h['nr']}** | " + " | ".join(zahl(ha(h, i)) for i, _ in fr) + f" | {zahl(h['ha']['alm'])} |" for h in H) + "\n",
         "## Tiere, Ernte und Arbeit\n", "| Hof | Kühe | Jungrinder | Mutterschafe | Ziegen | Getreide | Raps | Kartoffeln | Arbeitskräfte |\n|---|---|---|---|---|---|---|---|---|\n" + "\n".join(f"| **{h['nr']}** | " + (f"{ko(h['tiere']['Milchkühe'], 0)} Milchkühe" if "Milchkühe" in h["tiere"] else f"{ko(h['tiere'].get('Mutterkühe', 0), 0)} Mutterkühe") + " | " + " | ".join(zahl(h["tiere"].get(q, 0)) for q in ("Jungrinder", "Mutterschafe", "Ziegen")) + " | " + " | ".join(f"{ko(round(h['ernte'][q], -1), 0)} t" if h["ernte"][q] >= 5 else "—" for q in ("getreide", "raps", "kartoffel")) + f" | {h['ak']:.0f} |" for h in H) + "\n", "## Abfragen\n", "`python3 register.py hof 7` zeigt einen Hof, `python3 register.py schlag 7/012` ein einzelnes Feld. Alle Schläge stehen in `Hofregister.json`.\n"]
    (HIER / "Hofregister Karte Bergsee.md").write_text("\n".join(t), encoding="utf-8")
    js = {str(h["nr"]): dict(art=h["art"], x=int(h["mitte"][0]), y=int(h["mitte"][1]), hoehe=round(h["hoehe"]), ha={a: round(b) for a, b in h["ha"].items()}, hofflaeche_ha=round(h["flaeche_ha"], 1), tiere=h["tiere"], ernte_t={a: round(b) for a, b in h["ernte"].items()}, arbeitskraefte=round(h["ak"]), zufahrt=z[h["nr"]]["nr"], strasse=z[h["nr"]]["an"], km={a: round(b, 1) for a, b in w.items()}, schlaege={f["schlag"]: [N.LAND[f["art"]][1] + (", Alm" if f["alm"] else ""), round(f["km2"] * 100, 1), int(f["xy"][0]), int(f["xy"][1]), f["weg"]] for f in sl[h["nr"]]}) for h, w in zip(H, weit)}
    (HIER / "Hofregister.json").write_text(json.dumps(dict(hinweis="Entwurf, erzeugt von strassen.py; Schläge: Frucht, Hektar, x, y, Weg oder Straße", hoefe=js), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return dict(landstrassen={q["nr"]: dict(name=q["name"], km=round(float(q["km"]), 1), steigung_prozent=round(q["steigung"] * 100, 1), bruecken=q["bruecken"], tunnel=q["tunnel"]) for q in zl}, landstrassen_neu_km=round(sum(q["km"] for q in zl[4:]), 1), zufahrten_m=[round(w["laenge"] * 1000) for w in zuf], feldwege=len(s["feldwege"]), feldwege_km=round(sum(w["laenge"] for w in s["feldwege"])), entfernungen={str(h["nr"]): {a: round(b, 1) for a, b in w.items()} for h, w in zip(H, weit)})


if __name__ == "__main__": suchen()
