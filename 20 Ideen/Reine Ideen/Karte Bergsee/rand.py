"""Karte Bergsee: Wälder, Felder, Wiesen und Höfe in den drei Randvierteln Westhang, Südrand und Ostrand.

Vorgabe (Simon, 02.01.2027, 10:43): „Als Nächstes würde ich in den Randvierteln Wälder und Felder sowie Höfe setzen. Vor allem um die historischen Gebäude in den Randviertel sollen Wälder. Um die Burgruine zur Hälfte Wald, zur Hälfte Wiese. Um das Klärwerk Flur, und um die Kirchen und Ruinen Wiesen oder Wald, das darfst du entscheiden wo du was wie machst.“
Änderung (Simon, 02.01.2027, 11:15): „Am Ostrand machen wir den Wald bis zum Fluss und die Höfe auf die andere Seite. Im Westrand machen wir noch bisschen mehr Wald. Der Rest passt“. Das erledigt _mehr_wald() am fertigen Entwurf, damit alles andere bleibt, wie es war.
Ablauf: Erst stanzt das Skript Straßen, Gleise, Wasser und Bauplätze aus. Dann kommen die Wälder (um die historischen Orte, an steilen Hängen, als Auwald am Fluss), die festen Wiesen und die Höfe. Auf dem Rest wachsen Felder nach demselben Verfahren wie außerhalb der Stadt, nur kleiner. Feldwege laufen auf den Feldgrenzen zu jedem Feld, jedem Hof und jedem historischen Ort.
Lage, Größen und Früchte sind Vorschläge von Claude (Entwurf). 1 Einheit = 1 m.
"""
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import gelaende as G, landnutzung as N, verkehr as V, bloecke as BL, gassen as GA

M, START = 5, 20270102      # Rasterweite in m, nur zum Bauen
# Bauplatz: (Radius des Waldes, Radius der Lichtung); um die Burgruine nur die Bergseite, zur Stadt hin Wiese
WALD = {"Burgruine": (250, 0), "Hangkapelle": (165, 42), "Seekapelle": (150, 40), "Ruine der Siechenkapelle": (190, 36), "Römischer Gutshof": (190, 62)}
WIESE = {"Burgruine": 250, "Feldkapelle": 130}
BURG_SICHT = (.94, .34)      # Richtung von der Burgruine zur Stadt: dort liegt die Wiese, damit der Blick frei bleibt
FLUR = ("Klärwerk", 330)      # ringsum nur Äcker, ohne Gemüse
HOEFE = {"Westhang": 4, "Südrand": 3, "Ostrand": 7}
# Gebäude eines Hofs: Name, Mitte u, v, Länge, Breite, Traufhöhe. Ein Bauernhof mit vier Flügeln um den Hof, v > 0 zeigt zum Weg
BAUTEN = [("Bauernhaus", -14, 20, 25, 12, 6.5), ("Altenteil", 16, 21, 14, 10, 4.5), ("Stall", -27, -4, 12, 32, 5), ("Scheune", 0, -25, 34, 15, 7), ("Remise", 27, -4, 9, 28, 4), ("Backhaus", 31, 27, 6, 5, 3)]
HOF = (84, 78)      # Hoffläche in m
HAUS = {"Westhang": (16, "Landhaus", (17, 22), (12, 14), (6, 7)), "Südrand": (9, "Bauernhaus", (14, 19), (10, 12), (4, 5)), "Ostrand": (24, "Bauernhaus", (14, 19), (10, 12), (4, 5))}      # Anzahl, Art, Länge, Breite, Traufhöhe
FRUCHT = {"Westhang": [("obst", .36), ("heu", .24), ("kuh", .22), ("schaf", .10), ("wein", .08)], "Südrand": [("weizen", .24), ("gerste", .18), ("kartoffel", .14), ("raps", .12), ("klee", .16), ("gemuese", .08), ("heu", .08)], "Ostrand": [("weizen", .19), ("gerste", .13), ("kartoffel", .10), ("gemuese", .09), ("klee", .14), ("obst", .11), ("kuh", .15), ("heu", .09)]}
JE_HAUS, JE_HOF = 4, 8      # Einwohner
WALD_WEST = 82      # so viele Hektar Wald bekommt der Westhang
STRAND = 130      # so breit bleibt im Ostrand am See die Wiese hinter dem Badestrand


def _zu(p): p = np.asarray(p, float); return np.vstack([p, p[:1]])
def _weich(m, s=2.5): return nd.gaussian_filter(m.astype("f4"), s) > .5


def anlegen(s, k):
    zz = np.random.default_rng(START); R = {v["name"]: v for v in s["viertel"] if v["art"] == "rand"}; a = np.vstack([r for v in R.values() for r in v["ringe"]]); B = GA.Bild((*np.floor(a.min(0)) - 20, *np.ceil(a.max(0)) + 20), M); form = B.X.shape; leer = lambda: np.zeros(form, bool); zone = np.zeros(form, int); namen = list(R)
    for i, n in enumerate(namen):
        m = leer()
        for r in R[n]["ringe"]: m ^= B.flaeche(r)
        zone[m] = i + 1
    im = zone > 0; platz = {q["name"]: q for q in s["bau"]["plaetze"] if q["viertel"] in R}; alt = {w["id"]: w for w in k["verkehr"]["wege"]}; ab = lambda q: np.hypot(B.X - q[0], B.Y - q[1]); ra = lambda w: G.rauschen(zz, w, raster=M, form=form)
    h = s["hoehe"](np.c_[B.X.ravel(), B.Y.ravel()]).reshape(form); gy, gx = np.gradient(nd.gaussian_filter(h, 8), M); hang = np.hypot(gx, gy)
    # --- was schon da ist ---
    strassen = [(w["p"], w["breite"] / 2) for w in s["wege"] if w["art"] == "fahr"] + [(w["p"], w["breite"] / 2 + 2) for w in k["strassen"]["strassen"] if w["art"] != "feldweg"] + [(z, alt[i]["breite"] / 2 + 3) for i in ("zubringer", "uferstrasse", "bergstrasse", "autobahn") for z in V._zuege(alt[i], ~alt[i]["tunnel"])]; fest, sperr = leer(), leer()
    for p, d in strassen: B.linie(fest, p, d + 5)
    gleise = [(w["p"], w["breite"] / 2 + 9) for w in s["gleise"]] + [(z, 14) for i in ("bahn4", "bahn2") for z in V._zuege(alt[i], ~alt[i]["tunnel"])]; baeche = [p for p in s["baeche"][:-1] if ((p[:, 0] > B.r[0] - 900) & (p[:, 0] < B.r[2] + 900) & (p[:, 1] > B.r[1] - 900) & (p[:, 1] < B.r[3] + 900)).any()]
    for p, d in gleise + [(p, 13) for p in baeche] + [(s["fluss"], 46), (s["see"], 62)]: B.linie(sperr, p, d)
    bau = leer()
    for q in platz.values(): bau |= B.flaeche(q["grund"])
    fest |= sperr | nd.binary_dilation(bau, iterations=2) | ~nd.binary_erosion(im | ~B.flaeche(s["ring"]), iterations=1) | B.flaeche(s["see"]); offen = im & ~fest
    # --- Wald ---
    form_ = 24 * ra(210) + 9 * ra(70); wald, wiese = leer(), leer()
    for n, (r, licht) in WALD.items():
        q = platz[n]["mitte"]; d = ab(q); m = (d + form_ < r) & (d + form_ * .25 > licht)
        if n == "Burgruine": stadt = (B.X - q[0]) * BURG_SICHT[0] + (B.Y - q[1]) * BURG_SICHT[1] + form_ * .35 > 0; wiese |= (d + form_ < WIESE[n]) & stadt; m &= ~stadt
        else: wiese |= d + form_ * .25 <= licht
        wald |= m
    q = platz["Feldkapelle"]["mitte"]; wiese |= ab(q) + form_ < WIESE["Feldkapelle"]; klaer = ab(platz[FLUR[0]]["mitte"]) + form_ < FLUR[1]; f = platz["Hauptfriedhof"]; df = nd.distance_transform_edt(~B.flaeche(f["grund"])) * M; aussen = (B.X - f["mitte"][0]) * .75 + (B.Y - f["mitte"][1]) * .66 > 60; wald |= (df + form_ < 85) & aussen      # hinter dem Friedhof ein Waldstreifen
    tief = cKDTree(V.gleich(s["fluss"], 10)).query(np.c_[B.X.ravel(), B.Y.ravel()])[0].reshape(form); wald |= (tief + form_ * .8 < 92) & ~klaer & im; wald |= (hang + .018 * ra(420) > .15) & (ab(platz["Burgruine"]["mitte"]) > 300); wald |= (ra(560) + 9 * (hang - .07) > 1.0) & (ab(platz["Burgruine"]["mitte"]) > 320); gew = np.min([ab(q["mitte"]) for q in platz.values() if q["art"] == "gewerbe"], axis=0) < 105; wald &= ~wiese & ~klaer & ~gew & offen; wald = _weich(wald) & offen & ~wiese
    l, n = nd.label(wald); wald = (np.bincount(l.ravel(), minlength=n + 1) * M * M > 9000)[l] & (l > 0); l, n = nd.label(offen & ~wald & ~wiese); klein = (np.bincount(l.ravel(), minlength=n + 1) * M * M < 5000)[l] & (l > 0); wald |= klein & nd.binary_dilation(wald, iterations=3); wiese &= offen & ~wald
    # --- Höfe ---
    pt = np.vstack([V.gleich(p, 10) for p, _ in strassen]); rt = np.vstack([np.gradient(V.gleich(p, 10), axis=0) for p, _ in strassen]); tr = cKDTree(pt); ds, wo = tr.query(np.c_[B.X.ravel(), B.Y.ravel()]); ds, wo = ds.reshape(form), wo.reshape(form); frei = offen & ~wald & ~wiese; platzda = nd.distance_transform_edt(np.pad(frei, 1))[1:-1, 1:-1] * M > 62; hoefe = []
    for z, name in enumerate(namen, 1):
        kand = platzda & (zone == z) & (hang < .10) & (ds > 75) & (ds < 420) & (ab(platz[FLUR[0]]["mitte"]) > 260)
        for _ in range(HOEFE[name]):
            i, j = np.nonzero(kand)
            if not len(i): break
            p = np.c_[B.x[j], B.y[i]]; d = np.min([np.hypot(*(p - o["m"]).T) for o in hoefe], axis=0) if hoefe else np.full(len(p), 900.); grenze = np.minimum(nd.distance_transform_edt(zone == z)[i, j] * M, 300); wert = np.minimum(d, 1100) + .8 * grenze - .35 * np.abs(ds[i, j] - 150) - 1500 * hang[i, j]; c = p[wert.argmax()]; q = pt[wo[i[wert.argmax()], j[wert.argmax()]]] - c; v = q / np.hypot(*q)
            hoefe.append(dict(m=c, v=v, viertel=name)); kand &= ab(c) > 380
    for o in hoefe:
        r = np.array([o["v"][1], -o["v"][0]]); f_ = lambda u, v, o=o, r=r: o["m"] + r * u + o["v"] * v; o["f"] = f_; o["grund"] = BL._eck(f_, 0, 0, *HOF); o["bauten"] = [dict(name=n, m=f_(u, v), l=max(l, b), b=min(l, b), w=float(np.arctan2(*(r if l >= b else o["v"])[::-1])), h=t, p=BL._eck(f_, u, v, l, b)) for n, u, v, l, b, t in BAUTEN]
    hofm = leer()
    for o in hoefe: hofm |= B.flaeche(o["grund"])
    frei &= ~nd.binary_dilation(hofm, iterations=1)
    # --- Felder ---
    rein = nd.binary_opening(frei, iterations=4); frei = rein | (nd.binary_dilation(rein, iterations=3) & frei); abst = np.select([zone == 1, klaer], [118., 190.], 142.) * (1 + .16 * ra(900)); welle = (14 * ra(160), 14 * ra(160), ra(900)); nr = N.wachsen(frei, hang, h, abst, zz, welle, M); nr = N.klein_weg(nr, 140); nr = N.klein_weg(N.verschmelzen(nr, zz, .25, 1500), 140); feld = nr.max()
    for m in (wiese, wald): l, n = nd.label(m); gr = np.bincount(l.ravel(), minlength=n + 1); l[(gr * M * M < 1500)[l]] = 0; nr = np.where((l > 0) & (nr == 0), l + nr.max(), nr); grenze_ = nr.max() if m is wiese else None; wies = grenze_ or wies
    _, neu = np.unique(nr, return_inverse=True); alt_ = np.unique(nr); nr = neu.reshape(form); ringe, boegen = N.linien(nr, M); u0 = np.array([B.r[0], B.r[1]]); ringe = {f: [r + u0 for r in rr if len(r) > 3] for f, rr in ringe.items()}; boegen = [(l, r, p + u0) for l, r, p in boegen]
    n = nr.max() + 1; za = np.bincount(nr.ravel(), minlength=n); mi = lambda a: np.bincount(nr.ravel(), np.asarray(a, float).ravel(), n) / np.maximum(za, 1); mx, my, mh, mk = mi(B.X), mi(B.Y), mi(hang), mi(klaer); zo = np.r_[0, np.array([mi(zone == z) for z in range(1, len(namen) + 1)]).argmax(0)[1:] + 1]; flaechen = []; hm = np.array([o["m"] for o in hoefe]); bach = cKDTree(np.vstack([V.gleich(p, 10) for p in baeche]))
    for f in range(1, n):
        o = alt_[f]
        if o > wies: art = "wald"
        elif o > feld: art = "heu"
        else:
            l = FRUCHT[namen[zo[f] - 1]] if mk[f] < .5 else [("weizen", .32), ("gerste", .24), ("raps", .2), ("mais", .24)]; l = [(a_, w_ * (0 if a_ in ("weizen", "gerste", "kartoffel", "raps", "gemuese", "mais") and mh[f] > .12 else 0 if a_ == "wein" and not (mh[f] > .08) else 2.5 if a_ in ("kuh", "heu") and bach.query((mx[f], my[f]))[0] < 130 else 1)) for a_, w_ in l]; w_ = np.array([x for _, x in l]); nach = [q["art"] for q in flaechen if q["art"] != "wald" and np.hypot(q["m"][0] - mx[f], q["m"][1] - my[f]) < 210]; w_ = w_ * np.array([.45 ** nach.count(a_) for a_, _ in l]); art = l[int(zz.choice(len(l), p=w_ / w_.sum()))][0]
        flaechen.append(dict(art=art, ringe=ringe[f], ha=float(za[f] * M * M / 1e4), m=np.array([mx[f], my[f]]), viertel=namen[zo[f] - 1], hof=int(np.hypot(*(hm - (mx[f], my[f])).T).argmin()) if art != "wald" else -1, nr=f, fest=bool(o > feld)))
    # --- Wege auf den Feldgrenzen ---
    P, E = [], []; key = {}
    def punkt(p):
        q = (round(p[0]), round(p[1]))
        if q not in key: key[q] = len(P); P.append(p)
        return key[q]
    for l, r, p in boegen: i = [punkt(x) for x in V.gleich(p, 8)] if len(p) > 1 and V.strecke(p)[-1] > 1 else []; E += list(zip(i, i[1:]))
    P = np.array(P); E = np.array([e for e in E if e[0] != e[1]]); db, ib = bach.query(P); bp = bach.data; nahb = np.flatnonzero(db < 30); q = cKDTree(P[nahb]).query_pairs(44, output_type="ndarray"); a_, b_ = nahb[q[:, 0]], nahb[q[:, 1]]; ms = P[a_] + P[b_]; drueben = ((P[a_] - bp[ib[a_]]) * (P[b_] - bp[ib[b_]])).sum(1) < -.8 * db[a_] * db[b_]; steg = np.c_[a_, b_][drueben & (bach.query(ms / 2)[0] < 9)]; feste = len(E); E = np.vstack([E, steg])      # kleine Brücken über die Bäche, sie zählen wie 260 m Umweg
    gr = s["hoehe"](P); L = np.hypot(*(P[E[:, 0]] - P[E[:, 1]]).T); st = np.abs(gr[E[:, 0]] - gr[E[:, 1]]) / np.maximum(L, 1); kosten = L * (1 + (st / .12) ** 2) + 260. * (np.arange(len(E)) >= feste); dt, it = tr.query(P); breit = np.concatenate([np.full(len(V.gleich(p, 10)), d) for p, d in strassen]); am = dt < breit[it] + 17; gesperrt = lambda a, b: (lambda q: any(B.drin(sperr | bau | (hofm & ~_nah), x) for x in q))(a + (b - a) * np.linspace(0, 1, 2 + int(np.hypot(*(b - a)) // 4))[:, None]); _nah = leer(); fertig = np.zeros(len(E), bool); netz = []; zk = len(P)
    nummern = [[] for _ in range(n)]; z_ = ((P - u0) // M).astype(int)
    for i, (a_, b_) in enumerate(z_): [nummern[q].append(i) for q in np.unique(nr[max(0, b_ - 1):b_ + 1, max(0, a_ - 1):a_ + 1]) if q]
    def baum():
        I = np.r_[E[:, 0], np.flatnonzero(am)]; J = np.r_[E[:, 1], np.full(am.sum(), zk)]; C = np.r_[np.where(fertig, .25, 1) * kosten, dt[am] + 1]; d, v = dijkstra(coo_matrix((C, (I, J)), shape=(zk + 1,) * 2).tocsr(), directed=False, indices=zk, return_predecessors=True); return d[:-1], v
    kante = {(min(a_, b_), max(a_, b_)): i for i, (a_, b_) in enumerate(E.tolist())}; belegt = set(); wege, bruecken = [], []
    def lege(i, vor, art, kopf=None):
        p = [] if kopf is None else [np.asarray(kopf)]; c = i
        while True:
            p.append(P[c]); schon = c in belegt and art == "feldweg" or c in zufahrt_ and art == "zufahrt"; belegt.add(c); art == "zufahrt" and zufahrt_.add(c)
            if schon: break
            v = int(vor[c])
            if v == zk or v < 0: p.append(pt[it[c]]); break
            i_ = kante[(min(c, v), max(c, v))]; fertig[i_] = True; i_ >= feste and bruecken.append(P[[c, v]]); c = v
        if len(p) > 1: q = V.gleich(np.array(p[::-1]), 6); q[1:-1] = nd.gaussian_filter1d(q, 1.6, axis=0, mode="nearest")[1:-1]; wege.append(dict(art=art, p=q))
    zufahrt_ = set(); d, vor = baum()
    for o in hoefe:      # Zufahrt: vom Hoftor zum günstigsten Punkt an Feldgrenze oder gleich zur Straße
        tor = o["f"](6, HOF[1] / 2); _nah = B.flaeche(o["grund"]); dd = np.hypot(*(P - tor).T); kand = np.argsort(dd * 1.6 + d)[:400]; direkt = float(tr.query(tor)[0]); gut = next((i for i in kand if np.isfinite(d[i]) and not gesperrt(tor, P[i])), None); _, j = tr.query(tor)
        if not gesperrt(tor, pt[j]) and (gut is None or direkt < 230 or direkt < dd[gut] + .9 * d[gut]): wege.append(dict(art="zufahrt", p=V.gleich(np.array([tor, pt[j]])[::-1], 6)))
        else: assert gut is not None, ("Hof ohne Zufahrt", o["m"], [(P[i].round(), d[i], dd[i]) for i in kand[:3]]); lege(int(gut), vor, "zufahrt", tor)
        d, vor = baum()
    _nah = leer(); ziele = []
    for n_ in (*WALD, "Feldkapelle"):      # Weg zu jedem historischen Ort
        q = platz[n_]; mitten = [(q["grund"][i] + q["grund"][(i + 1) % 4]) / 2 for i in range(4)]; best = None
        for m in mitten:
            dd = np.hypot(*(P - m).T); kand = [i for i in np.argsort(dd * 1.3 + d)[:250] if np.isfinite(d[i])]; g_ = next((i for i in kand if not gesperrt(m + (P[i] - m) * .0 + (m - q["mitte"]) * .08, P[i])), None)
            if g_ is not None and (best is None or dd[g_] * 1.3 + d[g_] < best[0]): best = (dd[g_] * 1.3 + d[g_], g_, m)
            j = tr.query(m)[1]
            if np.hypot(*(pt[j] - m)) < 160 and not gesperrt(m + (m - q["mitte"]) * .08, pt[j]) and (best is None or np.hypot(*(pt[j] - m)) < best[0]): best = (np.hypot(*(pt[j] - m)), None, m, pt[j])
        if best is None: ziele.append(n_); continue
        if best[1] is None: wege.append(dict(art="feldweg", p=V.gleich(np.array([best[3], best[2]]), 6)))
        else: lege(int(best[1]), vor, "feldweg", best[2])
        d, vor = baum()
    feldn = [q for q in flaechen if q["art"] != "wald"]; ohne = []
    for runde in range(3):
        d, vor = baum()
        for q in sorted(feldn, key=lambda q: -min((d[i] for i in nummern[q["nr"]]), default=0)):
            i = nummern[q["nr"]]
            if not i or any(am[c] or c in belegt for c in i) or q.get("weg"): q["weg"] = True; continue
            c = min(i, key=lambda c: d[c])
            if np.isfinite(d[c]) and (runde == 2 or d[c] > (500, 220)[runde]): lege(c, vor, "feldweg"); q["weg"] = True
            elif runde == 2 and not q["fest"]: ohne.append(q["m"].round().tolist())
    # --- einzelne Häuser an den Wegen ---
    haeuser = []; hp = leer(); nein = ~offen | wald | wiese | hofm | klaer; wegk = cKDTree(np.vstack([V.gleich(w["p"], 2) for w in wege]))
    zonen = {z: zone == z for z in range(1, len(namen) + 1)}
    for z, name in enumerate(namen, 1):
        zahl, art, LL, BB, HH = HAUS[name]; kand = []
        for w in wege:
            if w["art"] == "zufahrt" or name == "Westhang":
                g_ = np.gradient(w["p"], axis=0); g_ /= np.maximum(np.hypot(*g_.T)[:, None], 1e-6); kand += [(w["p"][i], g_[i] , 1.6, j) for i in range(4, len(w["p"]) - 3, 3) for j in (-1, 1)]
        for p, b_ in strassen:
            p = V.gleich(p, 20); g_ = np.gradient(p, axis=0); g_ /= np.maximum(np.hypot(*g_.T)[:, None], 1e-6); kand += [(p[i], g_[i], b_, j) for i in range(len(p)) for j in (-1, 1) if b_ < 9 and B.drin(zonen[z], p[i] + 60 * j * np.array([-g_[i][1], g_[i][0]]))]
        for i in zz.permutation(len(kand)):
            if sum(q["viertel"] == name for q in haeuser) >= zahl: break
            p, r, b_, j = kand[i]; nq = j * np.array([-r[1], r[0]]); l, t, hh = (float(zz.uniform(*q)) for q in (LL, BB, HH)); gl, gt = (48, 56) if name == "Westhang" else (34, 40); c = p + nq * (b_ + 7 + gt / 2); f_ = BL._rahmen(c, r); grund = BL._eck(f_, 0, 0, gl, gt); zi = 0 <= c[0] - u0[0] < M * form[1] and 0 <= c[1] - u0[1] < M * form[0] and zone[int((c[1] - u0[1]) // M), int((c[0] - u0[0]) // M)] == z
            if not zi or min([np.hypot(*(q["m"] - c)) for q in haeuser] or [1e9]) < (75 if name == "Westhang" else 48): continue
            m = B.flaeche(grund)
            if not zi or m.sum() < .9 * gl * gt / 25 or (nein[m] | hp[m]).any() or hang[m].mean() > .16: continue
            if wegk.query(V.gleich(_zu(grund), 2))[0].min() < 3.2: continue
            hp |= nd.binary_dilation(m, iterations=1); e = lambda v: BL._eck(f_, 0, v, l, t); vv = -j * (gt / 2 - 8 - t / 2); haeuser.append(dict(art=art, viertel=name, m=f_(0, vv), c=c, l=l, b=t, w=float(np.arctan2(r[1], r[0])), h=round(hh * 2) / 2, p=e(vv), grund=grund, baum=[f_(u, v) for u, v in ((-gl * .36, vv * -.3), (gl * .34, vv * -.9), (-gl * .1, -vv * 1.1), (gl * .1, -vv * .6))]))
    alt_flaechen = flaechen; flaechen, hoefe, haeuser, wege, nr, hofm, hp = _mehr_wald(s, B, dict(flaechen=flaechen, hoefe=hoefe, haeuser=haeuser, wege=wege, bruecken=bruecken, nr=nr, hofm=hofm, offen=offen, zonen=zonen, namen=namen, hang=hang, platz=platz, baeche=baeche, strassen=strassen, sperr=sperr, bau=bau, u0=u0)); feldn = [q for q in flaechen if q["art"] != "wald"]
    # --- Bäume ---
    wegt = cKDTree(np.vstack([w["p"] for w in wege])); gx_, gy_ = np.meshgrid(np.arange(B.r[0], B.r[2], 14.5), np.arange(B.r[1], B.r[3], 14.5)); g_ = np.c_[gx_.ravel(), gy_.ravel()] + zz.uniform(-5, 5, (gx_.size, 2)); wk = nd.binary_erosion(nr > 0, iterations=1) & np.isin(nr, [q["nr"] for q in flaechen if q["art"] == "wald"]); ij = np.clip(((g_ - u0) // M).astype(int), 0, (form[1] - 1, form[0] - 1)); wb = g_[wk[ij[:, 1], ij[:, 0]]]; wb = wb[wegt.query(wb)[0] > 5]; obst = []
    for q in flaechen:
        if q["art"] != "obst": continue
        c, r, l, b_ = GA._kasten(np.vstack(q["ringe"])); f_ = BL._rahmen(c, r); u, v = np.meshgrid(np.arange(-l / 2, l / 2, 12), np.arange(-b_ / 2, b_ / 2, 12)); x = np.array([f_(a_, e_) for a_, e_ in zip(u.ravel(), v.ravel())]); i = np.clip(((x - u0) // M).astype(int), 0, (form[1] - 1, form[0] - 1)); ok = nd.binary_erosion(nr == q["nr"], iterations=1)[i[:, 1], i[:, 0]] & ~hp[i[:, 1], i[:, 0]]; obst.append(x[ok])
    hecken = [p for l, r, p in boegen if l and r and zz.random() < .3 and 60 < V.strecke(p)[-1] < 420 and wegt.query(p)[0].min() > 9 and not any(alt_flaechen[x - 1]["art"] == "wald" for x in (l, r)) and not B.drin(hofm | hp, p[len(p) // 2])]; einzel = [x for q in haeuser for x in q["baum"]] + [o["f"](u, v) for o in hoefe for u, v in ((-36, 33), (-37, -33), (36, -33), (37, 8), (2, 0), (-36, 14))]
    for p in baeche: q = V.gleich(p, 13); g_ = np.gradient(q, axis=0); g_ /= np.hypot(*g_.T)[:, None]; einzel += [x for j in (-1, 1) for x in q + np.c_[-g_[:, 1], g_[:, 0]] * j * 10 + zz.uniform(-2, 2, q.shape) if B.drin(im & ~bau, x) and tr.query(x)[0] > 14 and wegt.query(x)[0] > 5]
    gew = {n_: sum(q["ha"] for q in flaechen if q["viertel"] == n_) for n_ in namen}; raster = np.where(hofm, N.N["hof"], np.r_[0, [N.N[q["art"]] for q in flaechen]][nr]); raster = np.where(im & ~hofm & (nr == 0), N.N["rain"], raster)
    for o in hoefe: del o["f"]      # eine Funktion, die nur zum Bauen gebraucht wird
    for i, o in enumerate(hoefe): o["felder"] = [q for q in feldn if q["hof"] == i]; o["ha"] = sum(q["ha"] for q in o["felder"]); o["nr"] = i + 1
    o = sorted(range(len(hoefe)), key=lambda i: (namen.index(hoefe[i]["viertel"]), hoefe[i]["m"][1]));
    for n_, i in enumerate(o): hoefe[i]["nr"] = n_ + 1
    for q in flaechen: q["hof"] = hoefe[q["hof"]]["nr"] if q["hof"] >= 0 else 0
    return dict(bruecken=bruecken, flaechen=flaechen, hoefe=[hoefe[i] for i in o], wege=wege, haeuser=haeuser, wald=wb, obst=np.vstack(obst) if obst else np.zeros((0, 2)), einzel=np.array(einzel), hecken=hecken, raster=raster, im=im, r=B.r, ohne=ohne, ziele=ziele, ew={n_: sum(q["viertel"] == n_ for q in haeuser) * JE_HAUS + sum(q["viertel"] == n_ for q in hoefe) * JE_HOF for n_ in namen}, umkreis=_umkreis(B, platz, raster))



def _mehr_wald(s, B, e):
    """Ostrand: Wald vom Hang bis zum Bach, die Höfe ans andere Ufer. Westhang: mehr Wald. Es werden immer ganze Felder zu Wald, der Rest bleibt unverändert."""
    F, nr, hoefe, wege, zonen, namen = e["flaechen"], e["nr"].copy(), e["hoefe"], e["wege"], e["zonen"], e["namen"]; zo = zonen[namen.index("Ostrand") + 1]; bach = min(e["baeche"], key=lambda p: np.hypot(*(p - (21800, 41601)).T).min()); bach = bach[np.argsort(bach[:, 0])]
    nord = lambda p: np.asarray(p)[..., 1] < np.interp(np.asarray(p)[..., 0], bach[:, 0], bach[:, 1]); drueben = lambda p: B.drin(zo, p) and bool(nord(p)); ufer = cKDTree(V.gleich(s["see"], 10))
    # Ostrand
    for q in F:
        if q["viertel"] == "Ostrand" and not q["fest"] and nord(q["m"]): q["art"] = "heu" if ufer.query(q["m"])[0] < STRAND else "wald"
    weg = [o for o in hoefe if drueben(o["m"])]; hoefe = [o for o in hoefe if not any(o is q for q in weg)]; haeuser = [q for q in e["haeuser"] if not drueben(q["c"])]; hofm = np.zeros_like(e["offen"])
    for o in hoefe: hofm |= B.flaeche(o["grund"])
    # Feldwege, die jetzt im Wald liegen: nur die langen bleiben als Waldwege
    enden = [np.vstack([V.gleich(_zu(e["platz"][n]["grund"]), 4)]) for n in WALD]; halt = []
    for w in wege[::-1]:
        m = w["p"][len(w["p"]) // 2]
        if drueben(m):
            zum = any(np.hypot(*(x - w["p"][-1]).T).min() < 8 for x in enden); trag = any(np.hypot(*(w["p"] - h["p"][0]).T).min() < 7 for h in halt)
            if w["art"] == "zufahrt" and not trag or not (zum or trag or V.strecke(w["p"])[-1] > 330): continue
            w = {**w, "art": "feldweg"}
        halt.append(w)
    wege = halt[::-1]
    # Westhang: erst die Felder, die an Wald grenzen und steil sind
    hp = np.zeros_like(hofm)
    for q in haeuser: hp |= B.flaeche(q["grund"])
    hp = nd.binary_dilation(hp, iterations=1); besetzt = {f for f in np.unique(nr[hp | nd.binary_dilation(hofm, iterations=14)])}; burg = e["platz"]["Burgruine"]["mitte"]; ha = sum(q["ha"] for q in F if q["viertel"] == "Westhang" and q["art"] == "wald")
    steil = {q["nr"]: float(e["hang"][nr == q["nr"]].mean()) for q in F if q["viertel"] == "Westhang"}
    while ha < WALD_WEST:
        w = np.isin(nr, [q["nr"] for q in F if q["art"] == "wald"]); rand_ = np.bincount(nr[nd.binary_dilation(w, iterations=2) & ~w], minlength=nr.max() + 1); kand = [q for q in F if q["viertel"] == "Westhang" and q["art"] != "wald" and not q["fest"] and q["nr"] not in besetzt and np.hypot(*(q["m"] - burg)) > 330]
        if not kand: break
        q = max(kand, key=lambda q: rand_[q["nr"]] / np.sqrt(q["ha"] * 1e4) * 5 + 12 * steil[q["nr"]]); q["art"] = "wald"; ha += q["ha"]
    # neue Hofstellen am anderen Ufer, zwischen den Wegen
    hm = lambda: np.array([o["m"] for o in hoefe]); frei = e["offen"] & np.isin(nr, [q["nr"] for q in F if q["art"] != "wald" and not q["fest"]]) & ~hp; netz = np.vstack([V.gleich(p, 4) for p, _ in e["strassen"]] + [V.gleich(w["p"], 4) for w in wege]); breit = np.concatenate([np.full(len(V.gleich(p, 4)), d) for p, d in e["strassen"]] + [np.full(len(V.gleich(w["p"], 4)), 1.5) for w in wege]); tr = cKDTree(netz); X = np.c_[B.X.ravel(), B.Y.ravel()]; dw = tr.query(X)[0].reshape(nr.shape); nahe = cKDTree(V.gleich(bach, 10)).query(X)[0].reshape(nr.shape) < 520; innen = nd.distance_transform_edt(np.pad(frei, 1))[1:-1, 1:-1] * M; neu = []
    for _ in weg:
        d = np.min([np.hypot(B.X - m[0], B.Y - m[1]) for m in hm()], axis=0); k = zo & nahe & frei & (dw > 50) & (innen > 30) & (e["hang"] < .11) & ~nord(np.stack([B.X, B.Y], -1)) & (d > 260); w = np.where(k, np.minimum(d, 700) + 3 * np.minimum(innen, 55) - 1.5 * dw - 1200 * e["hang"], -1e9); best = None
        for i in np.argsort(-w.ravel())[:4000:5]:
            if w.ravel()[i] < -1e8: break
            c = X[i]; j = tr.query(c)[1]; v = (netz[j] - c) / np.hypot(*(netz[j] - c)); r = np.array([v[1], -v[0]]); f_ = lambda u, t, c=c, r=r, v=v: c + r * u + v * t; grund = BL._eck(f_, 0, 0, *HOF); m = nd.binary_dilation(B.flaeche(grund), iterations=1)
            if (~e["offen"][m] | hp[m] | hofm[m] | np.isin(nr[m], [q["nr"] for q in F if q["art"] == "wald"])).any() or tr.query(V.gleich(_zu(grund), 3))[0].min() < 4: continue
            best = (c, v, r, f_, grund, netz[j]); break
        assert best, "kein Platz für den Hof am anderen Ufer"
        c, v, r, f_, grund, ziel = best; hoefe.append(dict(m=c, v=v, viertel="Ostrand", f=f_, grund=grund, bauten=[dict(name=n, m=f_(u, t), l=max(l, b), b=min(l, b), w=float(np.arctan2(*(r if l >= b else v)[::-1])), h=h, p=BL._eck(f_, u, t, l, b)) for n, u, t, l, b, h in BAUTEN])); hofm |= B.flaeche(grund); neu.append(dict(art="zufahrt", p=V.gleich(np.array([ziel, f_(0, HOF[1] / 2)]), 3)))
    wege += neu
    # Flächen neu schneiden
    wald = np.isin(nr, [q["nr"] for q in F if q["art"] == "wald"])
    for o in weg: wald |= nd.binary_dilation(B.flaeche(o["grund"]), iterations=2) & e["offen"]
    nr[nd.binary_dilation(hofm, iterations=1)] = 0; wald &= ~nd.binary_dilation(hofm, iterations=1); nr[wald] = 0
    for f in np.unique(nr[nd.binary_dilation(hofm, iterations=8)]):      # Reste der Felder neben den neuen Höfen gehen an das Nachbarfeld
        l, n = nd.label(nr == f) if f else (None, 0)
        for i in range(1, n + 1):
            m = l == i
            if m.sum() < 140: z = np.bincount(nr[nd.binary_dilation(m, iterations=2) & ~m], minlength=2); z[[0, f]] = 0; nr[m] = z.argmax() if z.any() else 0
    l, n = nd.label(wald); art = {q["nr"]: q for q in F}; o_ = nr.max(); nr = np.where(wald, l + o_, nr); werte_, neu_ = np.unique(nr, return_inverse=True); nr = neu_.reshape(nr.shape); ringe, _ = N.linien(nr, M); za = np.bincount(nr.ravel()); mx, my = (np.bincount(nr.ravel(), a.ravel()) / za for a in (B.X, B.Y)); aus = []; h_ = hm()
    for f, a in enumerate(werte_):
        if a == 0: continue
        m = np.array([mx[f], my[f]]); gr = float(za[f] * M * M / 1e4); rr = [r + e["u0"] for r in ringe[f] if len(r) > 3]
        if a > o_: z = np.argmax([(nr[zonen[i + 1]] == f).sum() for i in range(len(namen))]); aus.append(dict(art="wald", ringe=rr, ha=gr, m=m, viertel=namen[z], hof=-1, nr=f, fest=True))
        else: q = art[a]; aus.append({**q, "ringe": rr, "ha": gr, "m": m, "nr": f, "hof": int(np.hypot(*(h_ - m).T).argmin())})
    return aus, hoefe, haeuser, wege, nr, hofm, hp


def _umkreis(B, platz, raster):
    """Anteil von Wald, Wiesen und Äckern im Umkreis der historischen Orte und des Klärwerks."""
    acker = [N.N[q] for q in ("weizen", "gerste", "kartoffel", "raps", "mais", "gemuese", "klee")]; gruen = [N.N[q] for q in ("heu", "kuh", "schaf", "ziege", "obst", "wein")]; aus = {}
    for n in (*WALD, "Feldkapelle", FLUR[0]): d = np.hypot(B.X - platz[n]["mitte"][0], B.Y - platz[n]["mitte"][1]) < (WALD[n][0] if n in WALD else 130 if n != FLUR[0] else 250); m = d & ((raster == N.N["wald"]) | np.isin(raster, acker + gruen)); aus[n] = {q: round(100 * float(np.isin(raster[m], i).mean())) for q, i in (("wald", [N.N["wald"]]), ("wiese", gruen), ("acker", acker))}
    return aus


def pruefen(s, e):
    """Jedes Feld und jeder Ort hat einen Weg, kein Gebäude steht im Weg oder auf einem Bauplatz, die Vorgaben zu Wald, Wiese und Flur stimmen."""
    f = [("Feld ohne Weg", q) for q in e["ohne"]] + [("Ort ohne Weg", q) for q in e["ziele"]]; B = GA.Bild(e["r"], 2); wg = cKDTree(np.vstack([V.gleich(w["p"], 2) for w in e["wege"]])); H = [(q["art"], q["p"]) for q in e["haeuser"]] + [(b["name"], b["p"]) for o in e["hoefe"] for b in o["bauten"]]
    for n, p in H:
        if wg.query(V.gleich(_zu(p), 1))[0].min() < 2.4: f.append(("Gebäude auf dem Weg", n, p.mean(0).round().tolist()))
    for n, z in HOEFE.items():
        if sum(o["viertel"] == n for o in e["hoefe"]) != z: f.append(("Höfe fehlen", n))
    for n, z in HAUS.items():
        if sum(q["viertel"] == n for q in e["haeuser"]) < z[0] * (.4 if n == "Ostrand" else 1): f.append(("Häuser fehlen", n, sum(q["viertel"] == n for q in e["haeuser"])))
    u = e["umkreis"]
    if abs(u["Burgruine"]["wald"] - 50) > 6: f.append(("Burgruine nicht halb Wald, halb Wiese", u["Burgruine"]))
    f += [("zu wenig Wald", n, u[n]) for n in WALD if n != "Burgruine" and u[n]["wald"] < 55]
    if u["Klärwerk"]["acker"] < 90: f.append(("Klärwerk ohne Flur", u["Klärwerk"]))
    return f


# ---- Zeichnen ----
NAME = {q[0]: q[1] for q in N.LAND}
def _misch(f, g="#f1eedb", t=.42): return "#" + "".join(f"{round(int(f[i:i + 2], 16) * (1 - t) + int(g[i:i + 2], 16) * t):02x}" for i in (1, 3, 5))
KARTE = {q[0]: _misch(q[2], t=.12 if q[0] == "wald" else .42) for q in N.LAND}      # dieselben Farben wie auf der Karte Landnutzung, nur blasser
WEG = dict(zufahrt=(4.5, "#fffdf6", "#8a7f6c"), feldweg=(3, "#f6ecd0", "#a89468"))      # Breite, Farbe, Rand


def wahr(s, _pf):
    """Die Randviertel in wahrer Größe."""
    from stadt import ko
    e = s["rand"]; o = ['<g id="stadtrand" stroke-linejoin="round" fill-rule="evenodd">']; w = o.append
    for v in s["viertel"]:
        if v["art"] == "rand": w(f'<!-- {v["name"]}: Raine, Böschungen und Uferstreifen --><path fill="#dbe3b6" d="{"".join(_pf(r, True, 2) for r in v["ringe"])}"/>')
    for q in e["flaechen"]:
        if q["art"] != "wald": w(f'<!-- {NAME[q["art"]]}, {ko(q["ha"])} ha, {q["viertel"]}, Hof R {q["hof"]} (Entwurf) --><path fill="{KARTE[q["art"]]}" stroke="#f7f4df" stroke-width="2.5" d="{"".join(_pf(r, True) for r in q["ringe"])}"/>')
    for q in e["flaechen"]:
        if q["art"] == "wald": w(f'<!-- Wald, {ko(q["ha"])} ha, {q["viertel"]} (Entwurf) --><path fill="{KARTE["wald"]}" d="{"".join(_pf(r, True) for r in q["ringe"])}"/>')
    pt = lambda p: "".join(f"M{x:.0f},{y:.0f}h.1" for x, y in p)
    w(f'<!-- {ko(len(e["wald"]), 0)} Waldbäume --><path fill="none" stroke="#3f6b3c" stroke-width="9" stroke-linecap="round" d="{pt(e["wald"])}"/><!-- {ko(len(e["obst"]), 0)} Obstbäume --><path fill="none" stroke="#7c9c4a" stroke-width="5" stroke-linecap="round" d="{pt(e["obst"])}"/><!-- Hecken --><path fill="none" stroke="#5c8550" stroke-width="5" stroke-linecap="round" d="{"".join(_pf(p) for p in e["hecken"])}"/><!-- Bäume an Bächen, Höfen und in Gärten --><path fill="none" stroke="#4f7a3a" stroke-width="7" stroke-linecap="round" d="{pt(e["einzel"])}"/>')
    for art in ("feldweg", "zufahrt"):
        b, f, r = WEG[art]; l = [q["p"] for q in e["wege"] if q["art"] == art]; d = "".join(_pf(p, tol=.2) for p in l); w(f'<!-- {len(l)} {"Feldwege" if art == "feldweg" else "Hofzufahrten"}, {ko(sum(V.strecke(p)[-1] for p in l) / 1000)} km, {ko(b)} m breit (Entwurf) --><path fill="none" stroke="{r}" stroke-width="{b + 1.6}" d="{d}"/><path fill="none" stroke="{f}" stroke-width="{b}" d="{d}"/>')
    w(f'<!-- {len(e["bruecken"])} kleine Brücken über Bäche (Entwurf) --><path fill="none" stroke="#3a3a3a" stroke-width="6.5" d="{"".join(_pf(p) for p in e["bruecken"])}"/><path fill="none" stroke="#f6ecd0" stroke-width="3.5" d="{"".join(_pf(p) for p in e["bruecken"])}"/>')
    w(f'<!-- Gärten der einzelnen Häuser --><path fill="#cfdcae" stroke="#7c9160" stroke-width="1" d="{"".join(_pf(q["grund"], True) for q in e["haeuser"])}"/>')
    for q in e["hoefe"]: w(f'<!-- Hof R {q["nr"]}, {q["viertel"]}, {ko(q["ha"], 0)} ha Felder und Weiden: {", ".join(b["name"] for b in q["bauten"])} (Entwurf) --><path fill="#d8cdb6" stroke="#6b5a44" stroke-width="1.4" d="{_pf(q["grund"], True)}"/><path fill="#a8543c" stroke="#3a211a" stroke-width=".6" d="{"".join(_pf(b["p"], True, .05) for b in q["bauten"])}"/>')
    w(f'<!-- {len(e["haeuser"])} einzelne Häuser: alte Bauernhäuser, am Westhang Landhäuser (Entwurf) --><path fill="#a8543c" stroke="#3a211a" stroke-width=".6" d="{"".join(_pf(q["p"], True, .05) for q in e["haeuser"])}"/></g>'); return "\n".join(o)


def schrift(s):
    """Nummern der Höfe auf dem Stadtplan."""
    return "".join(f'<!-- Hof R {q["nr"]} --><text x="{q["m"][0]:.0f}" y="{q["m"][1] - 52:.0f}" font-size="46" stroke-width="9" font-weight="700" fill="#5a3a1a">Hof R {q["nr"]}</text>' for q in s["rand"]["hoefe"])


def ansicht(s, _pf):
    """Für die 3D-Ansicht: Flächen, Wege, Häuser und Bäume."""
    e = s["rand"]; F = {q[0]: q[3] for q in N.LAND}; sam = {}
    for q in e["flaechen"]: sam.setdefault(q["art"], []).extend(_pf(r, True, 1) for r in q["ringe"])
    fl = [["#8fa04e", "".join(_pf(r, True, 2) for v in s["viertel"] if v["art"] == "rand" for r in v["ringe"])]] + [[F[a] if a != "wald" else "#2f4a25", "".join(d)] for a, d in sorted(sam.items(), key=lambda q: q[0] == "wald")] + [["#a6bd7c", "".join(_pf(q["grund"], True) for q in e["haeuser"])], ["#c9bb9c", "".join(_pf(q["grund"], True) for q in e["hoefe"])]]
    rund = lambda p: np.round(p).astype(int).ravel().tolist(); haus = [round(float(x), 2) for q in e["haeuser"] + [b for o in e["hoefe"] for b in o["bauten"]] for x in (*q["m"], q["l"], q["b"], q["w"], q["h"])]
    return dict(flaechen=fl, raine="".join(_pf(r, True, 1) for q in e["flaechen"] if q["art"] != "wald" for r in q["ringe"]), wege=[["#d6c291" if a == "feldweg" else "#b9b4ab", 4 if a == "feldweg" else 5, "".join(_pf(q["p"]) for q in e["wege"] if q["art"] == a)] for a in ("feldweg", "zufahrt")], hecken="".join(_pf(p) for p in e["hecken"]), haus=haus, wald=rund(e["wald"]), obst=rund(e["obst"]), einzel=rund(e["einzel"]), hoefe=[[f'Hof R {q["nr"]}', round(float(q["m"][0])), round(float(q["m"][1]))] for q in e["hoefe"]])


def landnutzung(a, e):
    """Kopie der Landnutzung mit den Flächen im Stadtrand, für die Karte Landnutzung und die Statistik. Die Höfe außerhalb rechnen weiter mit dem Original."""
    m = N.M // M; r = a["raster"].copy(); B = GA.Bild(e["r"], M); i, j = np.nonzero(e["im"]); y, x = B.y[i], B.x[j]; c = (y // N.M).astype(int) * r.shape[1] + (x // N.M).astype(int); zahl = np.zeros((len(N.LAND), r.size), "i4")
    np.add.at(zahl, (e["raster"][i, j], c), 1); voll = zahl.sum(0).reshape(r.shape) >= m * m / 2; neu = zahl.argmax(0).reshape(r.shape); t = voll & (r == N.N["ort"]); r[t] = neu[t]; ny, nx = r.shape
    return {**a, "raster": r, "grob": r[np.ix_(np.clip((np.arange(G.HOEHE // G.DX + 1) * G.DX) // N.M, 0, ny - 1), np.clip((np.arange(G.BREITE // G.DX + 1) * G.DX) // N.M, 0, nx - 1))]}


def werte(e):
    z = {}
    for q in e["flaechen"]: d = z.setdefault(q["viertel"], {}); d[NAME[q["art"]]] = d.get(NAME[q["art"]], 0) + q["ha"]
    km = lambda a: round(float(sum(V.strecke(q["p"])[-1] for q in e["wege"] if q["art"] == a)) / 1000, 1); gr = [q["ha"] for q in e["flaechen"] if q["art"] != "wald"]
    return dict(flaechen_ha={n: {a: round(h, 1) for a, h in sorted(d.items())} for n, d in z.items()}, felder=len(gr), feld_ha=[round(float(np.percentile(gr, p)), 1) for p in (5, 50, 95)], hoefe={f'R {q["nr"]}': dict(viertel=q["viertel"], ha=round(q["ha"]), x=round(float(q["m"][0])), y=round(float(q["m"][1])), felder=len(q["felder"])) for q in e["hoefe"]}, haeuser={n: sum(q["viertel"] == n for q in e["haeuser"]) for n in HAUS}, zufahrten_km=km("zufahrt"), feldwege_km=km("feldweg"), bruecken=len(e["bruecken"]), umkreis=e["umkreis"], einwohner=e["ew"], waldbaeume=len(e["wald"]), obstbaeume=len(e["obst"]))
