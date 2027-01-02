"""Karte Bergsee: Felder, Weiden und Wälder als einzelne Flächen, abgeleitet aus Boden, Hang, Höhe und Lage. Wird von untergrund.py aufgerufen; Gelände, See und Ortsgrenzen bleiben unverändert.

Vorgabe (Simon, 01.01.2027): Felder nicht rein geometrisch und rechteckig, nur eine Zone in dieser Form, sonst frei geformt; Weiden für Kühe, Ziegen und Schafe; Wälder noch ohne Baumarten.
Freie Felder: Jedes Feld wächst um einen eigenen Punkt, am Hang quer zum Gefälle gestreckt, bis es an den Nachbarn, den Wald oder einen Bach stößt. Nachbarn teilen sich dieselbe Grenzlinie.
Rechteckige Zone: Lage, Drehung und Feldmaße stehen in RECHTECK.
Grenzwerte: Acker bis 18 % Hang (Fruchtfolgeflächen der Schweiz); Kühe bis 40 %, Jungrinder auf den Almen bis 60 %, Schafe und Ziegen bis 80 % (Merkblatt Bodenerosion im Sömmerungsgebiet, AGRIDEA).
Innerhalb der Ortsgrenzen gibt es noch keine Felder; sie folgen mit Straßen und Häusern.
"""
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import gelaende as G

M = 20                         # Rasterweite in m, nur zum Bauen; gezeichnet werden geglättete Linien
START = 20270101
RECHTECK = dict(mitte=(20350, 48000), halb=(1250, 2650), drehung=6, laenge=(270, 400), breite=(110, 190), weg=14)      # Maße in m, Drehung in Grad
ACKER, KUH, JUNG = .18, .40, .60
# Kürzel, Name, Kartenfarbe, Farbe in der Landschaft
LAND = [("rain", "Raine, Hecken und Uferstreifen", "#c9d69a", None), ("ort", "Orte, Nutzung folgt", "#e6dfd3", None), ("weizen", "Weizen und Dinkel", "#ecc84a", "#d2b45e"), ("gerste", "Gerste, Hafer und Roggen", "#f4e08e", "#dccb85"), ("kartoffel", "Kartoffeln", "#b07a4a", "#5f7a3c"),
        ("raps", "Raps", "#f7e63c", "#d8c93a"), ("mais", "Mais", "#e08a2c", "#4c7434"), ("gemuese", "Gemüse", "#d3518d", "#6f8a48"), ("klee", "Kleegras", "#7fc97a", "#6d9b41"), ("obst", "Obstwiesen", "#e58f8a", "#78984a"), ("wein", "Wein", "#8c3f78", "#7f8b45"),
        ("heu", "Mähwiesen", "#cfe59b", "#9db255"), ("kuh", "Kuhweiden", "#9fcf6d", "#86a548"), ("schaf", "Schafweiden", "#8fb8a0", "#9aa35c"), ("ziege", "Ziegenweiden", "#b3a5cf", "#8d9358"), ("wald", "Wald", "#4f7d4c", "#26401f"),
        ("moor", "Moor, Schilf und Naturwiesen", "#9a7f9f", None), ("matten", "Matten ohne Vieh", "#dcd9a8", None), ("fels", "Fels und Geröll", "#b9b4ac", None), ("eis", "Gletscher und Firn", "#ffffff", None), ("see", "See", "#2f6b9e", None), ("hof", "Hofflächen", "#b9543c", None)]
N = {k: i for i, (k, *_) in enumerate(LAND)}; FELD = [N[k] for k in ("weizen", "gerste", "kartoffel", "raps", "mais", "gemuese", "klee", "obst", "wein", "heu", "kuh", "schaf", "ziege")]


def punkte(maske, abstand, zz, M=M):
    """Zufällige Punkte in der Maske, mindestens abstand (Feld in m) auseinander."""
    i, j = np.nonzero(maske); w = zz.permutation(len(i))[:160000]; zelle = {}; aus = []; g = 120
    for a, b in zip(i[w].tolist(), j[w].tolist()):
        r = abstand[a, b]; y, x = a * M, b * M; q = int(r // g) + 1; u, v = y // g, x // g
        if any((y - c) ** 2 + (x - d) ** 2 < r * r for m in range(u - q, u + q + 1) for n in range(v - q, v + q + 1) for c, d in zelle.get((m, n), ())): continue
        zelle.setdefault((u, v), []).append((y, x)); aus.append((y, x))
    return np.array(aus, float)


def stuecke(nr):
    """Zusammenhängende Stücke gleicher Nummer neu durchzählen, 0 bleibt 0."""
    n = np.arange(nr.size).reshape(nr.shape); paare = [(n[:, :-1][q], n[:, 1:][q]) for q in [(nr[:, :-1] == nr[:, 1:]) & (nr[:, 1:] > 0)]] + [(n[:-1][q], n[1:][q]) for q in [(nr[:-1] == nr[1:]) & (nr[1:] > 0)]]
    a, b = (np.concatenate(q) for q in zip(*paare)); da = np.flatnonzero(nr); um = np.zeros(nr.size, int); um[da] = np.arange(len(da)); _, c = connected_components(coo_matrix((np.ones(len(a), bool), (um[a], um[b])), shape=(len(da),) * 2), directed=False); aus = np.zeros(nr.size, int); aus[da] = c + 1; return aus.reshape(nr.shape)


def klein_weg(nr, klein):
    """Stücke unter klein Zellen gehen im Nachbarn mit der längsten gemeinsamen Grenze auf; ohne Nachbarn werden sie Rain."""
    for _ in range(3):
        nr = stuecke(nr); n = np.bincount(nr.ravel()); k = n < klein; k[0] = False; u, v = [], []
        for a, b in ((nr[:, :-1], nr[:, 1:]), (nr[:-1], nr[1:])):
            q = (a != b) & (a > 0) & (b > 0); u += [a[q], b[q]]; v += [b[q], a[q]]
        u, v = np.concatenate(u), np.concatenate(v); q = k[u] & ~k[v]; c, m = np.unique(u[q] * (len(n) + 1) + v[q], return_counts=True); ziel = np.arange(len(n)); ziel[k] = 0
        for w in np.argsort(m): ziel[c[w] // (len(n) + 1)] = c[w] % (len(n) + 1)
        nr = ziel[nr]
    return stuecke(nr)


def wachsen(maske, s, hoch, abstand, zz, welle, M=M):
    """Freie Felder: jede Zelle gehört zum nächsten Punkt, gemessen in dessen eigener Streckung und Richtung."""
    p = punkte(maske, abstand, zz, M); i, j = np.nonzero(maske); q = np.c_[i * M, j * M] + np.c_[welle[0][i, j], welle[1][i, j]]; a, b = np.round(p / M).astype(int).T; gy, gx = np.gradient(nd.gaussian_filter(hoch, 6)); steil = s[a, b]
    ri = np.where(steil > .06, np.arctan2(gx[a, b], -gy[a, b]) + zz.normal(0, .25, len(p)), 1.6 * welle[2][a, b] + zz.normal(0, .22, len(p)) + np.pi / 2 * (zz.random(len(p)) < .3)); st = zz.uniform(1.1, 3.3, len(p)); gr = zz.lognormal(0, .24, len(p)) * abstand[a, b]
    _, n = cKDTree(p).query(q, k=16, workers=-1); d = q[:, None] - p[n]; c, e = np.cos(ri)[n], np.sin(ri)[n]; lang, quer = d[..., 0] * e + d[..., 1] * c, d[..., 0] * c - d[..., 1] * e
    w = np.hypot(lang / np.sqrt(st[n]), quer * np.sqrt(st[n])) / gr[n]; nr = np.zeros(maske.shape, int); nr[i, j] = n[np.arange(len(n)), w.argmin(1)] + 1; return nr


def verschmelzen(nr, zz, anteil, hoechstens):
    """Ein Teil der Nachbarn wird zusammengelegt: So entstehen Felder mit Ecken und Buchten und sehr verschiedene Größen."""
    n = nr.max() + 1; gr = np.bincount(nr.ravel(), minlength=n); a = np.concatenate([nr[:, :-1].ravel(), nr[:-1].ravel()]); b = np.concatenate([nr[:, 1:].ravel(), nr[1:].ravel()]); q = (a != b) & (a > 0) & (b > 0); a, b = np.minimum(a[q], b[q]), np.maximum(a[q], b[q]); c, m = np.unique(a * n + b, return_counts=True); c = c[m > 5]
    ziel = np.arange(n); weg = np.zeros(n, bool)
    for e in zz.permutation(c)[:int(len(c) * anteil * 3)]:
        u, v = divmod(int(e), n)
        if not weg[u] and not weg[v] and gr[u] + gr[v] < hoechstens and zz.random() < anteil: ziel[v] = u; weg[u] = weg[v] = True
    return ziel[nr]


def rechtecke(frei, zz):
    """Die eine geometrische Zone: gerade Reihen, rechte Winkel, unterschiedlich breite Felder. Nur Rechtecke, die ganz auf freiem Land liegen."""
    (cx, cy), (hx, hy), t = RECHTECK["mitte"], RECHTECK["halb"], np.radians(RECHTECK["drehung"]); weg = RECHTECK["weg"]; aus = []; maske = np.zeros(frei.shape, bool); y = -hy
    while y < hy - 150:
        l = zz.uniform(*RECHTECK["laenge"]); x = -hx
        while x < hx - 60:
            b = zz.uniform(*RECHTECK["breite"]); u, v = np.meshgrid(np.r_[np.arange(x, x + b, 8), x + b], np.r_[np.arange(y, y + l, 8), y + l]); px, py = cx + u * np.cos(t) - v * np.sin(t), cy + u * np.sin(t) + v * np.cos(t); i, j = (py // M).astype(int), (px // M).astype(int)
            if frei[i, j].all(): maske[i, j] = True; e = np.array([(x + weg / 2, y + weg / 2), (x + b - weg / 2, y + weg / 2), (x + b - weg / 2, y + l - weg / 2), (x + weg / 2, y + l - weg / 2)]); aus.append((np.c_[cx + e[:, 0] * np.cos(t) - e[:, 1] * np.sin(t), cy + e[:, 0] * np.sin(t) + e[:, 1] * np.cos(t)], (i, j)))
            x += b
        y += l
    return aus, maske


def linien(nr, M=M):
    """Grenzlinien zwischen Nummern als Bögen von Knoten zu Knoten, geglättet; daraus je Feld geschlossene Ringe. Nachbarn haben so genau dieselbe Linie."""
    from karte import duenn
    p = np.pad(nr, 1); ny, nx = p.shape; B = nx + 1; nach = {}
    # gerichtete Kanten: das Feld liegt rechts der Laufrichtung
    a, b = p[:, :-1], p[:, 1:]; i, j = np.nonzero(a != b); senk = list(zip((i * B + j + 1).tolist(), ((i + 1) * B + j + 1).tolist(), b[i, j].tolist(), a[i, j].tolist())); a, b = p[:-1], p[1:]; i, j = np.nonzero(a != b); waag = list(zip(((i + 1) * B + j).tolist(), ((i + 1) * B + j + 1).tolist(), a[i, j].tolist(), b[i, j].tolist()))
    for k, (u, v, l, r) in enumerate(senk + waag): nach.setdefault(u, []).append((v, l, r, k)); nach.setdefault(v, []).append((u, r, l, k))
    knoten = {k for k, v in nach.items() if len(v) != 2}; fertig = np.zeros(len(senk) + len(waag), bool); boegen = []
    def lauf(u, e):
        v, l, r, k = e; weg = [u]; fertig[k] = True
        while v not in knoten and v != u: weg.append(v); q = [x for x in nach[v] if not fertig[x[3]]][0]; fertig[q[3]] = True; v = q[0]
        weg.append(v); w = np.array(weg); z = np.c_[(w % B - 1) * M, (w // B - 1) * M].astype(float)
        if weg[0] == weg[-1]:
            c = z[:-1]
            for _ in range(8): c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
            z = np.vstack([c, c[:1]])
        else:
            for _ in range(8): z[1:-1] = (z[:-2] + 2 * z[1:-1] + z[2:]) / 4
        boegen.append((weg[0], weg[-1], l, r, duenn(z, M / 5)))
    for u in knoten:
        for e in nach[u]:
            if not fertig[e[3]]: lauf(u, e)
    for u, v in nach.items():
        if u not in knoten and not fertig[v[0][3]]: lauf(u, v[0])
    je = {}
    for a, b, l, r, z in boegen:
        if l: je.setdefault(l, []).append((a, b, z))
        if r: je.setdefault(r, []).append((b, a, z[::-1]))
    ringe = {}
    for f, st in je.items():
        ab = {}
        for s in st: ab.setdefault(s[0], []).append(s)
        aus = []
        while ab:
            a = next(iter(ab)); q = []; k = a
            while k in ab: s = ab[k].pop(); (ab.pop(k) if not ab[k] else 0); q.append(s[2][:-1]); k = s[1]
            aus.append(np.vstack(q))
        ringe[f] = aus
    return ringe, [(l, r, z) for _, _, l, r, z in boegen]


def schneiden(e, p, v, rand):
    """Rechteck e auf der eigenen Seite der Trasse (Punkt p, Richtung v) lassen, rand Meter vor der Achse enden."""
    n = np.array([-v[1], v[0]]) / np.hypot(*v); n = n if (e.mean(0) - p) @ n > 0 else -n; d = (e - p) @ n - rand; o = []
    for i in range(len(e)):
        j = (i + 1) % len(e)
        if d[i] >= 0: o.append(e[i])
        if d[i] * d[j] < 0: o.append(e[i] + (e[j] - e[i]) * d[i] / (d[i] - d[j]))
    return np.array(o)


def anlegen(g, k, orte, baeche, zonen, trassen=None):
    import untergrund as U
    zz = np.random.default_rng(START); ny, nx = G.HOEHE // M, G.BREITE // M; yy, xx = (np.arange(ny) + .5) * M / G.DX, (np.arange(nx) + .5) * M / G.DX; ij = np.meshgrid(yy, xx, indexing="ij"); fein = lambda f, o=1: nd.map_coordinates(np.asarray(f, float), ij, order=o, mode="nearest"); nah = lambda f: np.asarray(f)[np.ix_(np.round(yy).astype(int), np.round(xx).astype(int))]
    ra = lambda w: G.rauschen(zz, w, form=g["h"].shape); L, B = U.L, U.B; le = k["leben"]; h = fein(g["h"]); s = fein(nd.gaussian_filter(k["hang"], .7)); wasser = fein(nd.gaussian_filter(g["wasser"].astype(float), .4)) > .5; ort = nah(k["ort"]) & ~wasser
    # --- Wald: dieselben Wälder wie in den Lebensräumen, Rand auf 20 m geformt ---
    w100 = np.isin(le, [L[q] for q in ("nadel", "misch", "laub", "auwald")]).astype(float); rand = fein(ra(420)) * .10 + fein(ra(230)) * .05; wf = nd.gaussian_filter(fein(nd.gaussian_filter(w100, .55)), 1) + rand; wald = (wf > .5) & ~wasser
    andere = nah(le); land = np.full(h.shape, N["rain"], "u1")
    for a, b in (("moor", "moor"), ("matten", "matten"), ("fels", "fels"), ("eis", "eis"), ("see", "see")): land[andere == L[a]] = N[b]
    # --- freies Land für Felder ---
    pk = np.vstack([np.c_[np.interp(t := np.arange(0, (c := np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))])[-1], 15), c, p[:, 0]), np.interp(t, c, p[:, 1])] for p in baeche]); bm = np.ones(h.shape, bool); a, b = (pk[:, 1] // M).astype(int), (pk[:, 0] // M).astype(int); q = (a >= 0) & (a < ny) & (b >= 0) & (b < nx); bm[a[q], b[q]] = False; bach = nd.distance_transform_edt(bm) * M
    zumsee = nd.distance_transform_edt(~wasser) * M; frei = (andere == L["offen"]) | (wald != (nah(w100) > .5)) & np.isin(andere, [L[q] for q in ("nadel", "misch", "laub")]); frei &= ~wald & ~wasser & ~ort & (bach > 30) & (zumsee > 60) & (nah(k["schutz"]) == U.S["lsg"]); natur = (andere == L["offen"]) & ~ort & ~wald & (nah(k["schutz"]) != U.S["lsg"]); land[natur] = N["moor"]
    eck, zone = rechtecke(frei & (s < .06), zz); zone = nd.binary_closing(np.pad(zone, 3), iterations=2)[3:-3, 3:-3]; offen = frei & ~nd.binary_dilation(zone, iterations=1); offen &= ~nd.binary_dilation(zone, iterations=8) | nd.binary_opening(offen, iterations=3)
    # --- Almen: flachere Matten im Gebirge, große Koppeln ---
    ma = (andere == L["matten"]) & ~wald; sanft = nd.gaussian_filter(s, 4); alm = ma & (sanft < .64) & (h < 2480) & (bach > 30); alm = nd.binary_opening(alm, iterations=2); l, n = nd.label(alm); alm = (np.bincount(l.ravel(), minlength=n + 1) * M * M > 12e4)[l] & (l > 0)
    ab = np.where(s < .07, 195, np.where(s < .18, 200, 250)) * (1 + .13 * fein(ra(2600))); ab = np.where(alm, 430, ab); ab *= .88; welle = (45 * fein(ra(600)), 45 * fein(ra(600)), fein(ra(2600))); hoch = np.where(wasser, G.SEE, h)
    nr = wachsen(offen, s, hoch, ab, zz, welle); na = wachsen(alm, s, hoch, ab, zz, welle); nr = np.where(na > 0, na + nr.max(), nr); nr = klein_weg(nr, 20); nr = klein_weg(verschmelzen(nr, zz, .42, 420), 20)
    # --- was auf jedem Feld wächst ---
    n = nr.max() + 1; za = np.bincount(nr.ravel(), minlength=n); mi = lambda f: np.bincount(nr.ravel(), np.asarray(f, float).ravel(), n) / np.maximum(za, 1); gy, gx = np.gradient(nd.gaussian_filter(hoch, 3), M); sued = mi((-gy * .92 - gx * .38) / (np.hypot(gx, gy) + 1e-3))      # 1 = Hang nach Süden bis Südwest: das Land fällt nach Süden
    F = dict(s=mi(s), h=mi(h), see=mi(zumsee), sued=sued, alm=mi(alm) > .5, x=mi(np.broadcast_to((np.arange(nx) + .5) * M, h.shape)), y=mi(np.broadcast_to(((np.arange(ny) + .5) * M)[:, None], h.shape)), wald=mi(nd.binary_dilation(wald, iterations=4)), warm=mi(fein(ra(1700))), art=mi(fein(ra(2300))), para=mi(nah(k["boden"]) == B["pararendzina"]), nass=mi(np.isin(nah(k["boden"]), [B["gley"], B["pseudogley"], B["aue"]])))
    stadt = cKDTree(np.vstack([o[4] for o in orte])); F["ort"] = stadt.query(np.c_[F["x"], F["y"]])[0]; wurf, wurf2 = zz.random(n), zz.random(n); art = np.zeros(n, int); tal = nah(zonen == 0); F["tal"] = mi(tal) > .5
    def ziehen(w, liste):
        t = 0
        for name, a in liste:
            t += a
            if w < t: return N[name]
        return N[liste[-1][0]]
    for f in range(1, n):
        q = {a: b[f] for a, b in F.items()}; w = wurf[f]
        if q["alm"]: art[f] = N["kuh"] if q["s"] <= KUH or q["s"] <= JUNG and q["warm"] > -.2 else N["ziege"] if q["art"] > .5 else N["schaf"]; continue
        if q["s"] > .37: art[f] = N["ziege"] if q["art"] > -.1 or q["wald"] > .75 else N["schaf"]; continue
        if q["h"] < 780 and .05 < q["s"] and q["sued"] > .1 and min(q["ort"], q["see"]) < 2600 and w < .55 or q["h"] < 780 and q["ort"] < 900 and w < .22: art[f] = N["obst"]; continue
        gut = q["s"] <= ACKER * .92 and q["h"] < 1000 and q["nass"] < .4; gut &= wurf2[f] < (.80 if q["tal"] else .62 if q["h"] < 800 else .42) and q["see"] > 250
        if gut:
            flach = q["s"] < .06; nahsee = q["see"] < 1200
            if q["tal"] and q["ort"] < 2600 and w < .13: art[f] = N["gemuese"]
            elif q["tal"] and flach: art[f] = ziehen(wurf2[f] / .80, [("weizen", .27), ("kartoffel", .13), ("raps", .10), ("mais", 0 if nahsee else .11), ("gerste", .14), ("klee", .3)])
            else: art[f] = ziehen(zz.random(), [("weizen", .24), ("gerste", .29), ("kartoffel", .10 if flach or q["s"] < .09 else 0), ("klee", .4)])
        elif q["art"] > .95 and q["s"] > .08: art[f] = N["schaf"]
        elif q["warm"] + 1.2 * (w - .5) > -.05 and q["nass"] < .8: art[f] = N["kuh"]
        else: art[f] = N["heu"]
    # Wein: die wärmsten Hänge am See, wenige Hektar wie am Thunersee
    punkt = np.where((F["h"] < 720) & (F["s"] > .10) & (F["s"] < .42) & (F["see"] < 1800) & ~F["alm"] & (za > 0), F["sued"] - F["see"] / 4000 + .4 * F["para"], -9); punkt[0] = -9; fl = 0
    for f in np.argsort(-punkt):
        if punkt[f] < -.3 or fl > .55: break
        art[f] = N["wein"]; fl += za[f] * M * M / 1e6
    # --- Straßen und Gleise freischneiden; was ein Feld war, behält auf beiden Seiten seine Frucht ---
    ringe, boegen = linien(nr)
    if trassen is not None:
        tp = np.vstack([w["p"][~w["tunnel"]] for w in trassen]); tr = np.concatenate([np.full((~w["tunnel"]).sum(), max(w["breite"] / 2 + 8, 14)) for w in trassen]); tv = np.vstack([np.gradient(w["p"], axis=0)[~w["tunnel"]] for w in trassen]); baum = cKDTree(tp); mx, my = np.meshgrid((np.arange(nx) + .5) * M, (np.arange(ny) + .5) * M); d, w = baum.query(np.c_[mx.ravel(), my.ravel()], distance_upper_bound=60); w[w == len(tp)] = 0; korr = (d < tr[w]).reshape(h.shape)
        alt = nr; nr = np.where(korr, 0, alt); neu = n
        for f in np.unique(alt[korr & (alt > 0)]):
            i, j = np.nonzero(alt == f); q = (slice(i.min(), i.max() + 1), slice(j.min(), j.max() + 1)); t, c = nd.label(nr[q] == f); teil = nr[q]; stark = np.bincount(t.ravel(), minlength=c + 1)[1:]
            for e, zahl in enumerate(stark, 1):
                if zahl < 15: teil[t == e] = 0
                elif e != stark.argmax() + 1: teil[t == e] = neu; neu += 1; art = np.r_[art, art[f]]; F = {a: np.r_[b, b[f]] for a, b in F.items()}
        # schmale Reste (unter 1,6 ha) an der Trasse gehen im Nachbarfeld auf derselben Seite auf
        nah_dran = np.unique(nr[nd.binary_dilation(korr, iterations=3)]); za = np.bincount(nr.ravel(), minlength=neu)
        for f in nah_dran[(nah_dran > 0) & (za[nah_dran] < 40)]:
            m = nr == f; i, j = np.nonzero(m); q = (slice(max(0, i.min() - 2), i.max() + 3), slice(max(0, j.min() - 2), j.max() + 3)); um = nr[q][nd.binary_dilation(m[q]) & ~m[q]]; um = um[um > 0]
            if len(um): nr[m] = np.bincount(um).argmax()
        za = np.bincount(nr.ravel(), minlength=neu); ringe, _ = linien(nr); wf = np.where(korr & ~wasser, np.minimum(wf, .25), wf); wald &= ~korr
    # --- Zeichnen ---
    felder = [dict(art=int(art[f]), ringe=r, km2=float(za[f] * M * M / 1e6), hoehe=float(F["h"][f]), hang=float(F["s"][f]), form="frei", alm=bool(F["alm"][f]), xy=(float(F["x"][f]), float(F["y"][f]))) for f, r in sorted(ringe.items())]
    land[nr > 0] = art[nr[nr > 0]]
    for e, (i, j) in eck:
        a = ziehen(zz.random(), [("weizen", .25), ("kartoffel", .15), ("raps", .10), ("mais", .10), ("gerste", .13), ("gemuese", .05), ("klee", .22)]); ok = np.ones(len(i), bool) if i.ndim == 1 else np.ones(i.shape, bool)
        if trassen is not None and (korr[i, j].any() or baum.query(e)[0].min() < 40):
            q = baum.query(e.mean(0))[1]; e = schneiden(e, tp[q], tv[q], tr[q] + 4); ok = ~korr[i, j]
        gr = float(abs(np.dot(e[:, 0], np.roll(e[:, 1], -1)) - np.dot(e[:, 1], np.roll(e[:, 0], -1))) / 2e6) if len(e) > 2 else 0
        if gr < .006: continue
        land[i[ok], j[ok]] = a; felder.append(dict(art=a, ringe=[e], km2=gr, hoehe=float(h[i, j].mean()), hang=float(s[i, j].mean()), form="rechteckig", alm=False, xy=tuple(e.mean(0))))
    hecken = [z for l, r, z in boegen if zz.random() < .24 and 120 < float(np.hypot(*np.diff(z, axis=0).T).sum()) < 900 and (h[int(np.clip(z[0, 1] // M, 0, ny - 1)), int(np.clip(z[0, 0] // M, 0, nx - 1))] < 1400)]
    if trassen is not None: hecken = [z for z in hecken if baum.query(z)[0].min() > 45]
    land[wald] = N["wald"]; land[ort & ~wald & (land != N["moor"])] = N["ort"]; land[wasser] = N["see"]
    return dict(raster=land, felder=felder, hecken=hecken, wald=np.where(wasser & (wf < .5), 0, wf), zone=nah(zonen), grob=land[np.ix_(np.clip((np.arange(G.HOEHE // G.DX + 1) * G.DX) // M, 0, ny - 1), np.clip((np.arange(G.BREITE // G.DX + 1) * G.DX) // M, 0, nx - 1))])


def waldpfad(a):
    from contourpy import contour_generator, FillType
    from karte import flaechen
    f = a["wald"]; ny, nx = f.shape; x, y = np.r_[0, (np.arange(nx) + .5) * M, G.BREITE], np.r_[0, (np.arange(ny) + .5) * M, G.HOEHE]; return flaechen(contour_generator(x, y, np.pad(f, 1, mode="edge"), fill_type=FillType.OuterOffset), .5, 99, 7, 6000)


def gruppen(a):
    """Felder je Art und Hof in drei Helligkeiten, damit Nachbarn mit derselben Frucht unterscheidbar bleiben."""
    from karte import pfad
    aus = {}
    for i, f in enumerate(a["felder"]): aus.setdefault((f["art"], i * 7 % 3, f.get("hof", -1)), []).append("".join(pfad(r, True) for r in f["ringe"]))
    return {k: "".join(v) for k, v in sorted(aus.items())}


def zeichnung(a):
    """Felder, Hecken und Wald für die Vektorkarte."""
    from karte import pfad, flaeche
    o = ['<g id="felder" stroke="#f3f0d8" stroke-width="12" stroke-linejoin="round" fill-rule="evenodd">']; ha = lambda v: f"{v * 100:.1f}".replace(".", ",")
    for i in FELD:
        l = [f for f in a["felder"] if f["art"] == i]; o.append(f'<g id="{LAND[i][0]}" fill="{LAND[i][2]}">')
        for f in l: o.append(f'<!-- {LAND[i][1]}, {ha(f["km2"])} ha, {f["hoehe"]:.0f} m, {"rechteckig" if f["form"] != "frei" else "Alm" if f["alm"] else "frei"} --><path d="{"".join(pfad(r, True) for r in f["ringe"])}"/>')
        o.append("</g>")
    o.append('</g>\n<!-- Hecken auf Feldgrenzen, 10 m breit -->\n<path id="hecken" fill="none" stroke="#3f6b3c" stroke-width="14" stroke-linecap="round" d="' + "".join(pfad(z) for z in a["hecken"]) + '"/>')
    o.append(f'<!-- Wald, Rand auf 20 m geformt, noch ohne Baumarten -->\n<path id="waldflaeche" fill="{LAND[N["wald"]][2]}" fill-rule="evenodd" d="{waldpfad(a)}"/>'); return "\n".join(o)


def flaechen_km2(a, wo=None): return np.bincount(a["raster"].ravel(), None if wo is None else (a["zone"] == wo).ravel(), len(LAND)) * M * M / 1e6


def messen(a, zonen):
    spalten = [flaechen_km2(a, i) for i in range(zonen)]; alle = flaechen_km2(a); z = dict(zonen={LAND[i][1]: [round(float(v[i]), 1) for v in (*spalten, alle)] for i in range(len(LAND))}, felder={})
    for i in FELD:
        l = [f for f in a["felder"] if f["art"] == i]; gr = np.array([f["km2"] * 100 for f in l]); z["felder"][LAND[i][1]] = dict(anzahl=len(l), median_ha=round(float(np.median(gr)), 1), hoehe=[round(float(np.percentile([f["hoehe"] for f in l], q))) for q in (0, 50, 100)], hang_max=round(100 * max(f["hang"] for f in l)), hang=round(100 * float(np.median([f["hang"] for f in l]))))
    r = [f for f in a["felder"] if f["form"] != "frei"]; al = [f for f in a["felder"] if f["alm"]]; z["rechteckig"] = dict(anzahl=len(r), km2=round(sum(f["km2"] for f in r), 1)); z["almen"] = {LAND[i][1]: round(sum(f["km2"] for f in al if f["art"] == i), 1) for i in FELD if any(f["art"] == i for f in al)}
    gr = np.array([f["km2"] * 100 for f in a["felder"]]); z["anzahl"] = len(gr); z["groesse_ha"] = [round(float(np.percentile(gr, q)), 1) for q in (5, 50, 95)]; z["hecken_km"] = round(sum(float(np.hypot(*np.diff(p, axis=0).T).sum()) for p in a["hecken"]) / 1000); return z
