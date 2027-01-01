"""Karte Bergsee: 20 Höfe außerhalb der Ortsgrenzen; jedes Feld und jede Weide gehört zu genau einem Hof. Wird von untergrund.py nach landnutzung.py aufgerufen.

Vorgabe (Simon, 01.01.2027): um die 20 Höfe, alle Felder und Weiden zugeordnet, alle außerhalb der Stadtgrenzen; auf der Hoffläche Hallen, Häuser, Ställe und Lager passend zu Pflanzen und Tieren.
Zuordnung: Jedes Feld geht an den Hof mit dem kürzesten Weg. Steile Hänge zählen länger, der See und der Fluss sind Hindernisse (eine Brücke gibt es dort nicht). ANZAHL und SPIEL regeln, wie gleich groß die Höfe werden.
Almen: Jeder Hof übernimmt höchstens ALM_MAX km²; die Herden ziehen nur im Sommer hinauf.
Platzbedarf: Werte und Quellen stehen in BEDARF, in Klammern die Quelle; was dort „Annahme“ heißt, ist geschätzt.
"""
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import gelaende as G, landnutzung as N

DX, M = G.DX, N.M; ANZAHL, SPIEL, ALM_MAX = 20, .22, 3.0
STANDORTE = [(32070, 39630), (22990, 42410), (4810, 44110), (14390, 44690), (21950, 46550), (8170, 48990), (15990, 47830), (28310, 48850), (3630, 53490), (15730, 52870), (20030, 54130), (20690, 50810), (26170, 53650), (33490, 51190), (31650, 56330), (2490, 58010), (11670, 58230), (15310, 57890), (19950, 57870), (23990, 58090)]      # Hof 1 bis 20, von Norden nach Süden; gesucht mit suchen()
LAGE = [(34770, 40430, 100, 130), (22790, 42910, 27, 130), (2510, 45310, 54, 160), (15490, 45090, 41, 250), (22150, 47450, 108, 220), (8470, 49790, 55, 220), (15890, 47730, 22, 290), (27110, 50750, 109, 160), (530, 52490, 96, 130), (16030, 52870, 23, 290), (19830, 54230, 110, 130), (20390, 50910, 157, 250), (25370, 54650, 104, 220), (34290, 49790, 71, 160), (30650, 53330, 78, 130), (2090, 58910, 145, 220), (11370, 59230, 52, 130), (15510, 57990, 159, 220), (20150, 57670, 126, 250), (23890, 58690, 113, 160)]      # Mitte der Hoffläche, Drehung in Grad, nutzbare Breite; gesucht mit platz_suchen()
BEDARF = dict(
    gv_ha=.8,                  # Großvieh je ha Futterfläche im Tal (Annahme, niedrig wegen des klaren Sees; ab 3 GV je ha verlangt die Düngeverordnung größere Lager)
    schafe_ha=4, ziegen_ha=4,  # Mutterschafe und Ziegen je ha Weide im Tal (Annahme)
    kuh=10.5, jung=6.5,        # m² Stall je Tier mit Futtertisch (Annahme; vorgeschrieben im Öko-Landbau sind 6 und 4 bis 5 m² ohne Futtertisch)
    laufhof=4.5,               # m² Laufhof je Milchkuh (EU-Öko-Verordnung)
    schaf=3.2, ziege=3.2,      # m² Stall je Muttertier mit Lämmern und Futtergang (vorgeschrieben 1,85 bis 2,2 m² ohne Gang)
    auslauf=2.5,               # m² Auslauf je Schaf oder Ziege (EU-Öko-Verordnung)
    silo_kuh=21, silo_jung=11, # m³ Silage je Tier und Jahr (LAZBW Aulendorf)
    guelle_kuh=10.5, guelle_jung=4.65,   # m³ Gülle je Tier in 6 Monaten (Düngeverordnung, Anlage 9)
    heu_kuh=.5, heu_schaf=.35, stroh=.4, stroh_tief=1.0, # t Heu je Tier, t Stroh je Großvieh und Jahr, im Tiefstreustall mehr (Annahme)
    getreide=6.0, raps=3.5, kartoffel=38,      # t Ernte je ha (Annahme)
    obst=20, gemuese=45, wein=16,              # m² Lager, Kühlung und Verarbeitung je ha (Annahme)
    ak=1.7, ak_obst=8, ak_gemuese=8,           # Arbeitskräfte je 100 ha (BMEL, Betriebe um 1.000 ha), bei Obst, Wein und Gemüse mehr (Annahme)
    maschinen=(1.3, .5))       # m² Maschinenhalle je ha Acker und je ha Grünland (Annahme)
# Bauart: Name, Kartenfarbe, Traufhöhe, Firsthöhe in m, Form (sattel, pult, rund, flach, offen), Wandfarbe und Dachfarbe in 3D
BAU = dict(wohn=("Wohnhaus", "#b5533c", 6, 11, "sattel", "#e9dfcb", "#8a4a38"), leute=("Haus für Mitarbeitende", "#c97a5c", 6, 10, "sattel", "#e2d6bd", "#8a4a38"), laden=("Hofladen und Büro", "#d9a05b", 4, 8, "sattel", "#c9a47a", "#7d4636"),
           kuh=("Kuhstall", "#7fa35a", 5, 11, "sattel", "#9c8664", "#6c757a"), jung=("Jungviehstall", "#a3bd7c", 4.5, 9, "sattel", "#9c8664", "#6c757a"), melk=("Melkhaus", "#5f8fa8", 4.5, 8, "sattel", "#dfe3e2", "#6c757a"), schaf=("Schafstall", "#8fb8a0", 4, 8, "sattel", "#a48d6b", "#7b6f62"), ziege=("Ziegenstall", "#b3a5cf", 4, 8, "sattel", "#a48d6b", "#7b6f62"),
           masch=("Maschinenhalle", "#8b9299", 6, 9.5, "sattel", "#7f9182", "#59646a"), werk=("Werkstatt", "#6f777e", 5, 8, "sattel", "#8d979b", "#59646a"), heu=("Heu- und Strohhalle", "#d9c05a", 7, 11, "sattel", "#a98f63", "#6a5f52"), korn=("Getreidesilo", "#e3b53c", 13, 15, "rund", "#c5cacc", "#aab1b4"), trock=("Getreidetrocknung", "#c49a2f", 9, 12, "sattel", "#b7bcbe", "#7c868b"),
           kart=("Kartoffellager", "#b07a4a", 6, 9, "sattel", "#c8cdc6", "#68747a"), kuehl=("Kühl- und Packhalle", "#d3518d", 6.5, 9, "sattel", "#dfe4e4", "#7c868b"), obst=("Obstlager", "#e58f8a", 7, 9.5, "sattel", "#d8ddd6", "#6f7a68"), kelter=("Kelterhaus", "#8c3f78", 5, 10, "sattel", "#d9cdb4", "#7d4636"),
           silo=("Fahrsilo", "#9aa58f", 3, 3, "offen", "#a7a69f", "#3c4a3a"), guelle=("Güllebehälter mit Zeltdach", "#77706a", 5, 9, "rund", "#8f8f88", "#b9bdb5"), mist=("Mistplatte", "#8a6a48", 1.2, 1.2, "offen", "#a7a69f", "#5d4630"), hof=("Laufhof und Auslauf", "#d8cdb6", 0, 0, "flach", None, "#b9ae98"), wasser=("Lösch- und Regenteich", "#5b9bc8", 0, 0, "flach", None, "#3f6f8c"), garten=("Garten", "#a9cf86", 0, 0, "flach", None, "#6f9a45"), weg=("Hofweg", "#b9b4ab", 0, 0, "flach", None, "#8b8a86"))


# ---- Wege und Zuordnung ----
def wegenetz(g, k, baeche):
    """Alle Landpunkte im 100-m-Raster, verbunden mit Kosten in Metern; Steigung verlängert den Weg."""
    h, nass = g["h"], g["wasser"].copy(); ny, nx = h.shape; nr = np.arange(h.size).reshape(h.shape); f = np.zeros(h.shape, bool); p = g["fluss"]; t = np.linspace(0, len(p) - 1, 6000); i, j = (np.round(np.interp(t, np.arange(len(p)), p[:, q]) / DX).astype(int) for q in (1, 0)); q = (i >= 0) & (i < ny) & (j >= 0) & (j < nx); f[i[q], j[q]] = True
    f = nd.binary_dilation(f, np.ones((2, 2))); last = 1 + 1.5 * k["ort"] + 400 * f + 1e5 * nass; a, b, c = [], [], []
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
        s1 = (slice(0, ny - di), slice(max(0, -dj), nx - max(0, dj))); s2 = (slice(di, ny), slice(max(0, dj), nx - max(0, -dj))); l = DX * np.hypot(di, dj); st = np.abs(h[s1] - h[s2]) / l; a.append(nr[s1].ravel()); b.append(nr[s2].ravel()); c.append((l * (1 + (st / .10) ** 2 / (1 + st / .6)) * (last[s1] + last[s2]) / 2).ravel())
    return coo_matrix((np.concatenate(c), (np.concatenate(a), np.concatenate(b))), shape=(h.size,) * 2).tocsr()


def knoten(p): p = np.atleast_2d(p); return np.clip(np.round(p[:, 1] / DX), 0, G.HOEHE // DX).astype(int) * (G.BREITE // DX + 1) + np.clip(np.round(p[:, 0] / DX), 0, G.BREITE // DX).astype(int)


def standorte(g, k, orte, baeche, wege):
    """Wo ein Hof stehen kann: flach, trocken, auf Feldland, 300 m vor jeder Ortsgrenze, 600 m vom See, abseits von Bächen und Trassen."""
    a = k["nutzung"]; r = a["raster"]; feld = np.isin(r, N.FELD) & (r != N.N["wein"]); ny, nx = r.shape; yy, xx = (np.arange(ny) + .5) * M, (np.arange(nx) + .5) * M; X, Y = np.meshgrid(xx, yy)
    fein = nd.zoom(g["h"], 1); hh = nd.map_coordinates(fein, np.meshgrid(yy / DX, xx / DX, indexing="ij"), order=1, mode="nearest"); gy, gx = np.gradient(nd.gaussian_filter(hh, 3), M); s = np.hypot(gx, gy)
    ab = lambda p, d: (cKDTree(p).query(np.c_[X.ravel(), Y.ravel()], distance_upper_bound=d)[0] >= d).reshape(r.shape); dicht = lambda p, s=20: np.vstack([np.c_[np.interp(t := np.arange(0, (c := np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))])[-1], s), c, q[:, 0]), np.interp(t, c, q[:, 1])] for q in p if len(q) > 1])
    ort = nd.zoom(k["ort"], 1)[np.ix_(np.round(yy / DX).astype(int), np.round(xx / DX).astype(int))]; frei = feld & ~ort & ab(dicht(baeche), 60) & ab(dicht([w["p"][~w["tunnel"]] for w in wege]), 90) & ab(dicht([np.vstack([o[4], o[4][:1]]) for o in orte]), 300) & (nd.distance_transform_edt(r != N.N["see"]) * M > 600)
    (cx, cy), (hx, hy), _ = (N.RECHTECK[q] for q in ("mitte", "halb", "drehung")); frei &= ~((np.abs(X - cx) < hx + 250) & (np.abs(Y - cy) < hy + 60)); return frei, s, hh


def ausgleichen(d, w, zu):
    """Jedes Feld geht zum billigsten Hof; zu große Höfe bekommen so lange einen Aufschlag, bis alle im Rahmen SPIEL liegen."""
    soll = w.sum() / len(d)
    for schritt in range(160):
        e = (d + zu[:, None]).argmin(0); gr = np.bincount(e, w, len(d)); ab = gr / soll - 1
        if (np.abs(ab) < SPIEL).all(): break
        zu += np.where(np.abs(ab) > SPIEL * .8, np.clip(ab, -1, 1) * 900 * .97 ** schritt, 0)
    return e, gr


def suchen(g, k, frei, s, netz):
    """Findet die Standorte: abwechselnd Felder dem nächsten Hof geben und den Hof in die Mitte seiner Felder rücken. Läuft nicht bei jedem Bau, das Ergebnis steht in STANDORTE."""
    F = k["nutzung"]["felder"]; xy = np.array([f["xy"] for f in F]); w = np.array([f["km2"] for f in F]); alm = np.array([f["alm"] for f in F]); kn = knoten(xy); tal = np.flatnonzero(~alm); zz = np.random.default_rng(N.START + 7)
    gut = nd.binary_erosion(frei, iterations=5) & (nd.uniform_filter(s, 13) < .16); i, j = np.nonzero(gut); kand = (np.c_[j, i] + .5) * M; baum = cKDTree(kand); wt = w[tal] * .999; soll = wt.sum() / ANZAHL
    from scipy.cluster.vq import kmeans2
    probe = tal[zz.choice(len(tal), 4000, p=wt / wt.sum())]; c, _ = kmeans2(xy[probe], ANZAHL, minit="++", seed=5, iter=40); c = kand[baum.query(c)[1]]; zu = np.zeros(ANZAHL); best = None
    for runde in range(14):
        d = dijkstra(netz, directed=False, indices=knoten(c))[:, kn[tal]]
        e, gr = ausgleichen(d, wt, zu); ab = gr / soll - 1
        guete = (d[e, np.arange(len(tal))] * wt).sum() / wt.sum() + 20000 * np.maximum(np.abs(ab) - SPIEL, 0).sum()
        if best is None or guete < best[0]: best = guete, c.copy(), e.copy(), d.copy()
        neu = []
        for q in range(ANZAHL):
            m = e == q
            if not m.any(): neu.append(xy[tal][e == gr.argmax()][zz.integers((e == gr.argmax()).sum())]); zu[q] = 0; continue
            p = xy[tal][m]; g_ = wt[m]; z = np.average(p, axis=0, weights=g_)
            for _ in range(12): l = g_ / np.maximum(np.hypot(*(p - z).T), 50); z = (p * l[:, None]).sum(0) / l.sum()
            for v in neu:
                if np.hypot(*(v - z)) < 1500: z = z + 1500
            neu.append(z)
        alt = c; c = kand[baum.query(np.array(neu))[1]]
        if np.hypot(*(c - alt).T).max() < 60: break
    c = best[1]; return c[np.lexsort((c[:, 0], np.round(c[:, 1] / 3500)))]


def zuordnen(k, netz):
    """Gibt für jedes Feld den Hof zurück (0 bis 19)."""
    F = k["nutzung"]["felder"]; xy = np.array([f["xy"] for f in F]); w = np.array([f["km2"] for f in F]); alm = np.array([f["alm"] for f in F]); kn = knoten(xy); tal = np.flatnonzero(~alm); weg = dijkstra(netz, directed=False, indices=knoten(np.array(STANDORTE, float)))
    hof = np.full(len(F), -1); hof[tal], _ = ausgleichen(weg[:, kn[tal]], w[tal], np.zeros(ANZAHL))
    # Almen: der kürzeste Weg zählt, aber kein Hof bekommt mehr als ALM_MAX km²
    al = np.flatnonzero(alm); d = weg[:, kn[al]]; rest = np.full(ANZAHL, ALM_MAX); v = np.sort(d, axis=0)
    for q in al[np.argsort(-(v[1] - v[0]))]:
        n = int(np.flatnonzero(al == q)[0]); o = [h for h in np.argsort(d[:, n]) if rest[h] >= w[q]]; h = o[0]; hof[q] = h; rest[h] -= w[q]
    return hof



# ---- Was auf jedem Hof steht ----
def betrieb(felder):
    """Flächen, Tiere, Ernte und daraus die Gebäude eines Hofs als Liste (Art, Länge, Tiefe) in Metern."""
    B = BEDARF; ha = {k: 0. for k, *_ in N.LAND}; alm = dict(kuh=0., schaf=0., ziege=0.)
    for f in felder: (alm if f["alm"] else ha)[N.LAND[f["art"]][0]] += f["km2"] * 100
    acker = sum(ha[q] for q in ("weizen", "gerste", "kartoffel", "raps", "mais", "gemuese", "klee")); gruen = sum(ha[q] for q in ("heu", "kuh", "schaf", "ziege")); dauer = ha["obst"] + ha["wein"]; gesamt = acker + gruen + dauer
    schafe, ziegen = (int(round(ha[q] * B[q + e], -1)) for q, e in (("schaf", "e_ha"), ("ziege", "n_ha"))); gv = max(0, ha["kuh"] + ha["klee"] + ha["mais"] + ha["heu"] - (schafe + ziegen) * B["heu_schaf"] / 4) * B["gv_ha"]; milch = acker < .55 * gesamt; kuehe = int(round(gv / (1.48 if milch else 1.6), -1)); jung = int(round(kuehe * (.8 if milch else 1.0), -1)); ziegen = ziegen if ziegen >= 60 else 0
    t = dict(getreide=(ha["weizen"] + ha["gerste"]) * B["getreide"], raps=ha["raps"] * B["raps"], kartoffel=ha["kartoffel"] * B["kartoffel"]); ak = gesamt * B["ak"] / 100 + dauer * B["ak_obst"] / 100 + ha["gemuese"] * B["ak_gemuese"] / 100
    def hallen(art, m2, tief, laengstens, klein=12): n = max(1, int(np.ceil(m2 / tief / laengstens))); return [(art, float(max(klein, np.ceil(m2 / tief / n))), float(tief))] * n
    wohnen = [("wohn", 22., 13.), ("garten", 26., 20.), ("wohn", 15., 11.)] + [("leute", 30., 12.)] * int(np.ceil(ak * .4 / 8)) + [("laden", 22., 12.)]
    hoch = [("werk", 30., 18.)] + hallen("masch", acker * B["maschinen"][0] + (gruen + dauer) * B["maschinen"][1], 24, 70); silos = int(np.ceil((t["getreide"] / .75 + t["raps"] / .65) / 1000))
    if silos > 1: hoch.append(("trock", 18., 14.))
    hoch += [("korn", 10.5, 10.5)] * max(1, silos)
    if ha["kartoffel"] > 10: hoch += hallen("kart", t["kartoffel"] / .65 / 4, 30, 80)
    if ha["gemuese"] > 10: hoch += hallen("kuehl", ha["gemuese"] * B["gemuese"], 30, 80)
    if ha["obst"] > 20: hoch += hallen("obst", ha["obst"] * B["obst"], 32, 80)
    if ha["wein"] > 5: hoch += hallen("kelter", ha["wein"] * B["wein"], 18, 50)
    klein = hallen("heu", ((kuehe + .5 * jung) * B["heu_kuh"] + (schafe + ziegen) * B["heu_schaf"]) / .15 / 6 + (gv * (B["stroh"] if milch else B["stroh_tief"]) + (schafe + ziegen) * .1) / .14 / 6, 25, 70)
    for art, n in (("schaf", schafe), ("ziege", ziegen)):
        if n: l = hallen(art, n * B[art], 22, 75); klein += [(a, b, c, max(6., np.ceil(n / len(l) * B["auslauf"] / b))) for a, b, c in l]
    rinder = [(a, b, c, np.ceil(kuehe * B["laufhof"] / len(l) / b)) for l in [hallen("kuh", kuehe * B["kuh"], 34, 100)] for a, b, c in l] if kuehe else []
    if milch and kuehe: rinder.insert(0, ("melk", 42., 22.))
    rinder += [(a, b, c, np.ceil(jung * 3.0 / len(l) / b)) for l in [hallen("jung", jung * B["jung"], 26, 90)] for a, b, c in l] if jung else []
    siloraum = kuehe * B["silo_kuh"] * (1 if milch else .5) + jung * B["silo_jung"]; guelle = (kuehe * B["guelle_kuh"] + jung * B["guelle_jung"]) * 1.1 if milch else 0; lager = [("silo", 60., 15.)] * int(np.ceil(siloraum / 3400)) + [("guelle", 30., 30.)] * int(np.ceil(guelle / 4200)) + [("mist", float(np.ceil(max(200, (0 if milch else gv) + (schafe + ziegen) * .15) / 20)) , 20.)] + [("wasser", 32., 20.)]
    teile = [("Milchkühe" if milch else "Mutterkühe", kuehe, kuehe > 0), ("Jungrinder", jung, jung > 0), ("Mutterschafe", schafe, schafe > 0), ("Ziegen", ziegen, ziegen > 0)]; anteil = dict(Obst=ha["obst"] * 4, Gemüse=ha["gemuese"] * 6, Ackerbau=acker, Milchvieh=(ha["kuh"] + ha["heu"]) * .9 if milch else 0, Schafe=ha["schaf"] * 2.2, Ziegen=ha["ziege"] * 2.2, Wein=ha["wein"] * 8); rang = sorted(anteil, key=anteil.get)[::-1]; art = rang[0] + (" und " + rang[1] if anteil[rang[1]] > .45 * anteil[rang[0]] else "")
    return dict(art=art, ha=dict(acker=acker, gruen=gruen, obst=ha["obst"], wein=ha["wein"], alm=sum(alm.values())), frucht=ha, almen=alm, tiere={a: b for a, b, c in teile if c}, ak=ak, ernte=t, zeilen=[wohnen, hoch, klein + rinder, lager])


def aufstellen(zeilen, breit, spiegeln=False):
    """Stellt die Gebäude in Reihen an Hofwege: vorn die Häuser, dann Hallen und Lager, dahinter die Ställe mit Laufhöfen, hinten Silos und Gülle. Rückgabe: Teile (Art, x, y, Länge, Tiefe) um den Mittelpunkt und die Maße der Hoffläche."""
    reihen = []; luecke = lambda q: 5 if q[0] in ("korn", "silo") else 11
    for z, liste in enumerate(zeilen):
        faecher = []; tiefe = lambda q: q[2] + (q[3] if len(q) > 3 else 0)
        for q in liste if z == 0 else sorted(liste, key=lambda q: -tiefe(q)):      # jedes Gebäude in die erste Reihe, in der noch Platz ist
            f = next((f for f in faecher if f[0] + q[1] <= breit), None)
            if f is None: f = [0., []]; faecher.append(f)
            f[1].append(q); f[0] += q[1] + luecke(q)
        for n, (x, l) in enumerate(faecher): l = sorted(l, key=lambda q: list(BAU).index(q[0])) if z else l; reihen.append((max(map(tiefe, l)), sum(q[1] for q in l), l, z, n == len(faecher) - 1))
    b = max(l + sum(luecke(q) for q in r[:-1]) for _, l, r, *_ in reihen); aus = []; y = 0.; STR = 7.
    for i, (tief, lang, l, z, letzte) in enumerate(reihen):
        frei = b - lang; fest = sum(luecke(q) for q in l[:-1]); mehr = min((frei - fest) / max(1, len(l) - 1), 16) if len(l) > 1 else 0; x = -b / 2 + (0 if z else min(10, (frei - fest) / 2))
        for q in l:
            art, m, d = q[:3]; aus.append((art, x + m / 2, y + d / 2, m, d))
            if len(q) > 3: aus.append(("hof", x + m / 2, y + d + q[3] / 2, m, float(q[3])))
            x += m + luecke(q) + mehr
        y += tief
        if i < len(reihen) - 1: luft = 18 if z == 0 and letzte else 15 if z < 3 else 11; aus.append(("weg", 6., y + luft / 2, b + 12, STR if luft < 18 else 10.)); y += luft
    wege = [q for q in aus if q[0] == "weg"]; aus.append(("weg", b / 2 + 9, (wege[0][2] + wege[-1][2]) / 2, 8., wege[-1][2] - wege[0][2] + STR)); aus.append(("weg", b / 2 + 18, wege[0][2], 26., 7.)); links, rechts = -b / 2 - 15, b / 2 + 31; aus = [(a, x - (links + rechts) / 2, v - y / 2, l, d) for a, x, v, l, d in aus]
    if spiegeln: aus = [(a, -x, y, l, d) for a, x, y, l, d in aus]
    return aus, rechts - links, y + 30


def baumreihe(teile, b, t, zz):
    """Bäume am Rand der Hoffläche und zwischen den Häusern, nicht auf Wegen und an Gebäuden."""
    p = np.vstack([np.c_[np.arange(-b / 2 + 5, b / 2 - 4, 13), np.full(len(np.arange(-b / 2 + 5, b / 2 - 4, 13)), s * (t / 2 - 6))] for s in (-1, 1)] + [np.c_[np.full(len(np.arange(-t / 2 + 18, t / 2 - 10, 13)), s * (b / 2 - 6)), np.arange(-t / 2 + 18, t / 2 - 10, 13)] for s in (-1, 1)]); p = p + zz.normal(0, 1.6, p.shape); p = p[zz.random(len(p)) < .8]; h = [q for q in teile if q[0] in ("wohn", "leute", "garten")]; p = np.vstack([p, [(x + zz.uniform(-.5, .5) * l, y + s * (d / 2 + zz.uniform(3, 7))) for _, x, y, l, d in h for s in (-1, 1)]])
    gut = np.ones(len(p), bool)
    for a, x, y, l, d in teile: gut &= (np.abs(p[:, 0] - x) > l / 2 + 2.5) | (np.abs(p[:, 1] - y) > d / 2 + 2.5)
    return p[gut], zz.uniform(3, 5.2, gut.sum())


def drehen(p, w, m): c, s = np.cos(w), np.sin(w); p = np.atleast_2d(p); return np.c_[m[0] + p[:, 0] * c - p[:, 1] * s, m[1] + p[:, 0] * s + p[:, 1] * c]
def eck(x, y, l, d): return np.array([(x - l / 2, y - d / 2), (x + l / 2, y - d / 2), (x + l / 2, y + d / 2), (x - l / 2, y + d / 2)])


def platz_suchen(n, zeilen, frei, hh, eigen):
    """Dreht und verschiebt die Hoffläche im Umkreis von 6 km, bis sie möglichst eben, nah am Standort und ganz auf eigenem Feldland liegt."""
    o = np.stack(np.meshgrid(np.arange(-6000, 6001, 100), np.arange(-6000, 6001, 100)), -1).reshape(-1, 2).astype(float); o = o[np.hypot(*o.T) <= 6000] + STANDORTE[n]; o = o[(o.min(1) > 400) & (o[:, 0] < G.BREITE - 400) & (o[:, 1] < G.HOEHE - 400)]; o = o[eigen(o) == n]; i, j = (o[:, 1] // M).astype(int), (o[:, 0] // M).astype(int); o = o[frei[i, j]]; best = None
    for breit in (130, 160, 190, 220, 250, 290):
        teile, b, t = aufstellen(zeilen, breit, n % 2 == 1); u, v = np.meshgrid(np.linspace(-b / 2, b / 2, int(b // 30) + 2), np.linspace(-t / 2, t / 2, int(t // 30) + 2)); p = np.c_[u.ravel(), v.ravel()]
        for w in np.radians(np.arange(0, 360, 20) + n * 7 % 20):
            q = drehen(p, w, (0, 0)); j, i = ((o[:, None] + q[None]) // M).astype(int).transpose(2, 0, 1); f = frei[i, j].mean(1); z = hh[i, j]; note = np.ptp(z, 1) + np.maximum(z.mean(1) - 900, 0) / 15 + np.hypot(*(o - STANDORTE[n]).T) / 300 + b * t / 12000 + 1.5 * abs(np.log(b / t)) + np.where(f < .97, 1e6, 150 * (1 - f)); e = int(note.argmin())
            if best is None or note[e] < best[0]: best = note[e], teile, b, t, w, o[e], float(np.ptp(z[e]))
    return best


def anlegen(g, k, orte, baeche):
    """Ordnet alle Felder zu, plant die Hofflächen und schneidet sie aus den Feldern. Ändert k["nutzung"]."""
    from karte import innen
    a = k["nutzung"]; F = a["felder"]; hof = zuordnen(k, wegenetz(g, k, baeche)); xy = np.array([f["xy"] for f in F]); aus = []; r = a["raster"]
    for f, h in zip(F, hof): f["hof"] = int(h)
    for n in range(ANZAHL):
        b = betrieb([f for f in F if f["hof"] == n]); (x, y, w, breit), m = LAGE[n], np.array(LAGE[n][:2], float); w = np.radians(w); teile, br, ti = aufstellen(b["zeilen"], breit, n % 2 == 1); relief = float(np.ptp(nd.map_coordinates(g["h"], drehen(eck(0, 0, br, ti), w, m).T[::-1] / DX, order=1))); grund = drehen(eck(0, 0, br, ti), w, m); bau = []
        for art, x, y, l, d in teile: p = drehen((x, y), w, m)[0]; bau.append(dict(art=art, xy=p, l=l, d=d, w=w, p=drehen(eck(x, y, l, d), w, m)))
        # Hoffläche aus den Feldern nehmen
        j0, i0 = (grund.min(0) // M - 1).astype(int); j1, i1 = (grund.max(0) // M + 2).astype(int); X, Y = np.meshgrid((np.arange(j0, j1) + .5) * M, (np.arange(i0, i1) + .5) * M); r[i0:i1, j0:j1][innen(grund, X, Y)] = N.N["hof"]; X, Y = np.meshgrid(np.arange(j0 * M, j1 * M, 5) + 2.5, np.arange(i0 * M, i1 * M, 5) + 2.5); d = innen(grund, X, Y); X, Y = X[d], Y[d]
        for i in np.flatnonzero(np.hypot(*(xy - m).T) < 1200):
            weg = np.zeros(X.shape, bool)
            for q in F[i]["ringe"]: weg ^= innen(q, X, Y)
            F[i]["km2"] -= weg.sum() * 25e-6
        a["hecken"] = [q for q in a["hecken"] if not innen(drehen(eck(0, 0, br + 20, ti + 20), w, m), q[:, 0], q[:, 1]).any()]
        bx, bd = baumreihe(teile, br, ti, np.random.default_rng(N.START + n)); b.update(baeume=np.c_[drehen(bx, w, m), bd], nr=n + 1, mitte=m, drehung=w, breite=br, tiefe=ti, grund=grund, bau=bau, flaeche_ha=br * ti / 1e4, hoehe=float(nd.map_coordinates(g["h"], [[m[1] / DX], [m[0] / DX]], order=1)[0]), relief=relief, felder=int((hof == n).sum())); aus.append(b)
    a["felder"] = [f for f in F if f["km2"] > .0005]; ny, nx = r.shape; a["grob"] = r[np.ix_(np.clip((np.arange(G.HOEHE // G.DX + 1) * G.DX) // M, 0, ny - 1), np.clip((np.arange(G.BREITE // G.DX + 1) * G.DX) // M, 0, nx - 1))]
    if (weg := [f for f in a["felder"] if f["hof"] < 0]): raise ValueError(f"{len(weg)} Felder ohne Hof")
    return aus


# ---- Karten ----
FARBEN = ["#e4a24c", "#7fb0d6", "#d98a86", "#8cc07a", "#b79ad0", "#e6d05a", "#6fbcae", "#d7a07a", "#9fb35c", "#e59ec0", "#8f9fd8", "#cfc08a", "#c7785a", "#79c4d4", "#a9d08e", "#c98fb4", "#f0b98a", "#86a98c", "#d6d96c", "#a8a6c4"]
GRUND = [("boden", "Raine, Matten, Moor und Fels", "#eef0e0"), ("wald", "Wald", "#c3d2b9"), ("ort", "Orte", "#e9e1d4"), ("see", "See", "#2f6b9e")]


def ko(v, n=1): return f"{v:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
def heller(f, t=.42): return "#" + "".join(f"{round(int(f[i:i + 2], 16) * (1 - t) + 255 * t):02x}" for i in (1, 3, 5))
def tiertext(h): return ", ".join(f"{ko(v, 0)} {n}" for n, v in h["tiere"].items()) or "keine Tiere"


def bauzeichnung(h, schrift=False):
    """Ein Hof in wahrer Größe: Hoffläche, Gehölzstreifen, Gebäude mit First."""
    from karte import pfad
    o = [f'<!-- Hof {h["nr"]}, {h["art"]}: {ko(h["flaeche_ha"])} ha Hoffläche auf {h["hoehe"]:.0f} m, {ko(sum(h["ha"].values()), 0)} ha Land, {tiertext(h)} (Entwurf) -->\n<g id="hof-{h["nr"]}" stroke-linejoin="round"><path d="{pfad(h["grund"], True)}" fill="#cbd7ac" stroke="#5f8a4e" stroke-width="2.5"/>']
    for q in sorted(h["bau"], key=lambda q: (BAU[q["art"]][2], q["art"] != "weg")):
        name, farbe, trauf, first, form, *_ = BAU[q["art"]]; x, y = q["xy"]; o.append(f'<!-- {name}, {q["l"]:.0f} x {q["d"]:.0f} m{f", {first:.0f} m hoch" if first > 2 else ""} -->')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{q["l"] / 2:.1f}" fill="{farbe}" stroke="#2a2622" stroke-width=".8"/>' if form == "rund" else f'<path d="M{"L".join(f"{a:.1f},{b:.1f}" for a, b in q["p"])}z" fill="{farbe}" stroke="{"none" if q["art"] == "weg" else "#8f8674" if form == "flach" else "#2a2622"}" stroke-width=".8"/>')
        if form == "sattel": a, b = drehen([(-q["l"] / 2, 0), (q["l"] / 2, 0)], q["w"], q["xy"]); o.append(f'<path d="M{a[0]:.1f},{a[1]:.1f}L{b[0]:.1f},{b[1]:.1f}" stroke="#2a2622" stroke-opacity=".5" stroke-width=".6"/>')
    o.append('<!-- Bäume --><g fill="#4f7d4c" fill-opacity=".85">' + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{q:.1f}"/>' for x, y, q in h["baeume"]) + "</g>"); return "\n".join(o + ["</g>"])


def raster(k):
    """Klassen für Karte und 3D-Ansicht: Grund, dann Hof 1 bis 20."""
    a = k["nutzung"]; g = a["grob"]; aus = np.zeros(g.shape, "u1")
    for i, q in ((1, "wald"), (2, "ort"), (3, "see")): aus[g == N.N[q]] = i
    m = np.isin(g, N.FELD + [N.N["hof"]]); i, j = np.nonzero(m); F = a["felder"]; _, n = cKDTree([f["xy"] for f in F]).query(np.c_[j, i] * DX, k=1); aus[i, j] = len(GRUND) + np.array([f["hof"] for f in F])[n]; return aus


def flaechen(k):
    """km² je Klasse; die Höfe aus den Feldflächen gerechnet, dazu die Hoffläche."""
    v = N.flaechen_km2(k["nutzung"]); hof = [sum(f["km2"] for f in k["nutzung"]["felder"] if f["hof"] == h["nr"] - 1) + h["flaeche_ha"] / 100 for h in k["hoefe"]]; w = [v[N.N[q]] for q in ("wald", "ort", "see")]; return np.array([v.sum() - sum(w) - sum(hof), *w, *hof])


def klassen(k): return GRUND + [(f"land-{h['nr']}", f"Hof {h['nr']}: {h['art']}", FARBEN[h["nr"] - 1]) for h in k["hoefe"]]


def karte(k, teile):
    """Karte Höfe: jedes Feld in der Farbe seines Hofs, Grünland heller als Acker."""
    import untergrund as U
    from karte import pfad
    a = k["nutzung"]; gr = [N.N[q] for q in ("heu", "kuh", "schaf", "ziege")]; o = ['<g id="felder-nach-hof" stroke="#fbfaf0" stroke-width="12" stroke-linejoin="round" fill-rule="evenodd">']
    for h in k["hoefe"]:
        o.append(f'<g id="felder-hof-{h["nr"]}">')
        for f in a["felder"]:
            if f["hof"] == h["nr"] - 1: o.append(f'<!-- Hof {h["nr"]}, {N.LAND[f["art"]][1]}{", Alm" if f["alm"] else ""}, {ko(f["km2"] * 100)} ha --><path fill="{heller(FARBEN[h["nr"] - 1]) if f["art"] in gr else FARBEN[h["nr"] - 1]}" d="{"".join(pfad(r, True) for r in f["ringe"])}"/>')
        o.append("</g>")
    o.append(f'</g>\n<path id="waldflaeche" fill="{GRUND[1][2]}" fill-rule="evenodd" d="{N.waldpfad(a)}"/>'); oben = [bauzeichnung(h) for h in k["hoefe"]]; oben.append('<g id="hofzeichen" font-weight="700" text-anchor="middle">')
    for h in k["hoefe"]: x, y = h["mitte"]; oben.append(f'<!-- Zeichen Hof {h["nr"]} --><path d="M{x:.0f},{y - 210:.0f}l-190,-230h-180v-620h740v620h-180z" fill="#fff" stroke="#8a1216" stroke-width="50"/><text x="{x:.0f}" y="{y - 560:.0f}" font-size="500" fill="#8a1216">{h["nr"]}</text>')
    oben.append("</g>"); mu = [('<path d="M450,290l-120,-130h-130v-420h500v420h-130z" fill="#fff" stroke="#8a1216" stroke-width="45"/>', "Lage des Hofs; Hoffläche in wahrer Größe"), (f'<rect y="-280" width="450" height="560" fill="{FARBEN[0]}"/><rect x="450" y="-280" width="450" height="560" fill="{heller(FARBEN[0])}"/>', "kräftig: Acker und Obst, hell: Grünland")]
    return U.themenkarte("Höfe", "Karte Bergsee, Entwurf. Jedes Feld und jede Weide in der Farbe ihres Hofs; die Almen im Norden gehören dazu.", raster(k), klassen(k), teile, "", mu, schummer=.4, detail="\n".join(o), fl=flaechen(k), oben="\n".join(oben))


def hofplaene(k):
    """Alle Höfe einzeln, Maßstab 1:1, jeder so gedreht, dass die Wohnhäuser oben liegen."""
    B = 450; hoch = [max(h["tiefe"] for h in k["hoefe"][i:i + 5]) + 125 for i in range(0, ANZAHL, 5)]; oben = np.r_[0, np.cumsum(hoch)]; W, H = 5 * B + 80, int(oben[-1]) + 330; o = []; w = o.append
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica,Arial,sans-serif" fill="#1a1a1a">\n<!-- Karte Bergsee · Hofpläne (Entwurf). Maßstab 1 : 1, 1 Einheit = 1 m. Jeder Hof ist gedreht, die Wohnhäuser liegen oben; der Pfeil zeigt nach Norden. Erzeugt von hoefe.py. -->\n<rect width="{W}" height="{H}" fill="#f4f1ea"/><text x="40" y="58" font-size="40" font-weight="700">Die 20 Höfe</text><text x="40" y="86" font-size="17">Karte Bergsee, Entwurf. 1 Einheit = 1 m, alle im selben Maßstab. Häuser oben, der Pfeil zeigt nach Norden.</text>')
    for h in k["hoefe"]:
        i = h["nr"] - 1; cx, y0 = 40 + (i % 5 + .5) * B, 120 + oben[i // 5]; cy = y0 + 92 + h["tiefe"] / 2; ha = h["ha"]; w(f'<g id="plan-hof-{h["nr"]}"><text x="{cx - B / 2 + 12:.0f}" y="{y0 + 22}" font-size="22" font-weight="700">Hof {h["nr"]}: {h["art"]}</text><text x="{cx - B / 2 + 12:.0f}" y="{y0 + 44}" font-size="14">{ko(ha["acker"], 0)} ha Acker, {ko(ha["gruen"], 0)} ha Grünland' + (f', {ko(ha["obst"] + ha["wein"], 0)} ha Obst{" und Wein" if ha["wein"] > 1 else ""}' if ha["obst"] + ha["wein"] > 5 else "") + (f', {ko(ha["alm"], 0)} ha Alm' if ha["alm"] > 1 else "") + f'</text><text x="{cx - B / 2 + 12:.0f}" y="{y0 + 63}" font-size="14">{tiertext(h)}</text>')
        q = dict(h, grund=drehen(eck(0, 0, h["breite"], h["tiefe"]), 0, (cx, cy)), bau=[]); z = drehen([b["xy"] - h["mitte"] for b in h["bau"]], -h["drehung"], (cx, cy)); q["bau"] = [dict(b, xy=p, w=0, p=eck(*p, b["l"], b["d"])) for b, p in zip(h["bau"], z)]; q["baeume"] = np.c_[drehen(h["baeume"][:, :2] - h["mitte"], -h["drehung"], (cx, cy)), h["baeume"][:, 2]]; w(bauzeichnung(q).replace(f'id="hof-{h["nr"]}"', f'id="bau-hof-{h["nr"]}"'))
        n = drehen((0, -1), -h["drehung"], (0, 0))[0]; x, y = cx + B / 2 - 30, y0 + 100; s = np.array([-n[1], n[0]]); p = np.array([n * 20, -n * 14 + s * 9, -n * 8, -n * 14 - s * 9]) + (x, y); w(f'<path d="M{"L".join(f"{a:.1f},{b:.1f}" for a, b in p)}z"/></g>')
    da = [q for q in BAU if any(b["art"] == q for h in k["hoefe"] for b in h["bau"])]
    for i, q in enumerate(da): x, y = 40 + (i % 8) * 282, H - 150 + (i // 8) * 34; w(f'<rect x="{x}" y="{y}" width="26" height="20" fill="{BAU[q][1]}" stroke="#2a2622" stroke-width="1"/><text x="{x + 34}" y="{y + 16}" font-size="16">{BAU[q][0]}</text>')
    w(f'<!-- Maßstabsleiste 100 m --><path d="M40,{H - 24}h100" stroke="#1a1a1a" stroke-width="5"/><text x="150" y="{H - 18}" font-size="17">100 m</text></svg>'); return "\n".join(o)


# ---- Zahlen und 3D ----
def werte(k):
    r = lambda v, s=0: round(float(v), s) if s else int(round(float(v))); aus = []
    for h in k["hoefe"]: aus.append(dict(nr=h["nr"], art=h["art"], x=r(h["mitte"][0]), y=r(h["mitte"][1]), hoehe=r(h["hoehe"]), relief=r(h["relief"]), hofflaeche_ha=r(h["flaeche_ha"], 1), felder=h["felder"], ha={q: r(v) for q, v in h["ha"].items()}, tiere=h["tiere"], arbeitskraefte=r(h["ak"]), gebaeude={BAU[q][0]: sum(b["art"] == q for b in h["bau"]) for q in BAU if any(b["art"] == q for b in h["bau"])}))
    return aus


def daten(k):
    """Für die 3D-Ansicht: je Hof Lage, Hoffläche und Gebäude (Bauart, x, y, Länge, Tiefe) in Dezimetern."""
    arten = list(BAU); return dict(bau=[[BAU[q][0], *BAU[q][2:]] for q in arten], hoefe=[dict(nr=h["nr"], art=h["art"], text=f"{ko(sum(h['ha'].values()), 0)} ha Land, {tiertext(h)}", m=[round(float(v), 1) for v in h["mitte"]], w=round(float(h["drehung"]), 4), b=round(h["breite"], 1), t=round(h["tiefe"], 1), baeume=np.round(h["baeume"]).astype(int).ravel().tolist(), teile=[[arten.index(q["art"]), *np.round(np.r_[q["xy"], q["l"], q["d"]] * 10).astype(int).tolist()] for q in h["bau"]]) for h in k["hoefe"]])


def koerper(k, h):
    """Gebäude als Dreiecke für das 3D-Modell: Punkte (x, y, Höhe) und Farben."""
    P, C = [], []
    def dreieck(a, b, c, f): P.extend((a, b, c)); C.extend([[int(f[i:i + 2], 16) for i in (1, 3, 5)]] * 3)
    def viereck(a, b, c, d, f): dreieck(a, b, c, f); dreieck(a, c, d, f)
    boden = lambda p: nd.map_coordinates(h, np.atleast_2d(p).T[::-1] / DX, order=1, mode="nearest")
    for hof in k["hoefe"]:
        for q in hof["bau"]:
            _, _, trauf, first, form, wand, dach = BAU[q["art"]]; z = boden(q["p"]); u, o = z.min() - 1, max(z.max(), float(boden(q["xy"])[0])); l, d = q["l"] / 2, q["d"] / 2
            if form == "flach": continue
            if form == "rund":
                e = [drehen((l * np.cos(w), l * np.sin(w)), 0, q["xy"])[0] for w in np.linspace(0, 2 * np.pi, 17)]
                for a, b in zip(e, e[1:]): viereck((*a, u), (*b, u), (*b, o + trauf), (*a, o + trauf), wand); dreieck((*a, o + trauf), (*b, o + trauf), (*q["xy"], o + first), dach)
                continue
            e = list(q["p"]); oben = o + trauf
            for a, b in zip(e, e[1:] + e[:1]): viereck((*a, u), (*b, u), (*b, oben), (*a, oben), wand)
            if form == "offen": viereck(*[(*a, oben) for a in e], dach); continue
            a, b = drehen([(-l, 0), (l, 0)], q["w"], q["xy"]); f = o + first; viereck((*e[0], oben), (*e[1], oben), (*b, f), (*a, f), dach); viereck((*e[2], oben), (*e[3], oben), (*a, f), (*b, f), dach); dreieck((*e[3], oben), (*e[0], oben), (*a, f), wand); dreieck((*e[1], oben), (*e[2], oben), (*b, f), wand)
    return np.array(P), np.array(C, "u1")


if __name__ == "__main__":      # Standorte und Lage neu suchen, rund eine Minute
    import karte as K, untergrund as U, verkehr as V
    g = K.grundlage(); see, ins = K.uferlinien(); o = [(q[0], q[1], q[2], *K.grenze(q, g["h"], g["A"], g["wasser"], see, ins)) for q in K.ORTE]; b = [p for _, p in K.baeche(g, see)] + [g["fluss"]]; k = U.klassen(g, o); k["verkehr"] = V.netz(g, see, ins, o, b); k["nutzung"] = N.anlegen(g, k, o, b, k["zone"], k["verkehr"]["wege"])
    frei, s, hh = standorte(g, k, o, b, k["verkehr"]["wege"]); netz = wegenetz(g, k, b); print("STANDORTE", suchen(g, k, frei, s, netz).astype(int).tolist()); hof = zuordnen(k, netz); F = k["nutzung"]["felder"]; t = [i for i, f in enumerate(F) if not f["alm"]]; baum = cKDTree([F[i]["xy"] for i in t]); eigen = lambda p: hof[t][baum.query(p)[1]]
    for n in range(ANZAHL): _, _, br, ti, w, m, relief = platz_suchen(n, betrieb([f for f, h in zip(F, hof) if h == n])["zeilen"], frei, hh, eigen); print("LAGE", n + 1, m, round(np.degrees(w)), f"{br:.0f} x {ti:.0f} m, {relief:.0f} m Höhenunterschied")
