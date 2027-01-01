"""Karte Bergsee: das Verkehrsnetz. Autobahn, Uferstraße, Bergstraße, Gleise und Fähren als Achsen mit Höhenplan; Gelände, See und Ortsgrenzen bleiben unverändert.

Vorgabe (Simon, 01.01.2027): Autobahn rechts des Flusses bis kurz vor die Stadt; vierstreifige Landstraße am Seeufer durch Stadt und großes Dorf, mit Platz für Häuser, Hotels, Restaurants und Campingplatz;
schmale Landstraße durch die Berge zum kleinen Dorf, nur für Wirtschaft und Anlieger; Fähren von Stadt und großem Dorf zur Insel; links des Flusses vier Gleise bis zur Stadtgrenze, zwei Gleise von der Stadtgrenze zur Grenze des großen Dorfs,
so gelegt, dass sie sich später verbinden lassen. „Rechts“ und „links“ sind auf der Karte gelesen: Osten und Westen.
Autobahn und Gleise: gerade Strecken mit Kreisbögen, Eckpunkte und Radien stehen unten. Uferstraße: fester Abstand zum Ufer. Bergstraße: billigster Weg im Gelände, der Steigungen über 8 % meidet.
Höhenplan: so nah am Gelände, wie es die größte Steigung erlaubt. Tief im Hang wird daraus ein Tunnel, hoch darüber oder über Wasser eine Brücke.
"""
from functools import lru_cache
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import gelaende as G

S = 15      # Abstand der Achspunkte in m
# Art: Name, Breite in m, größte Steigung, Farbe auf der Karte, Strichbreite auf der Verkehrskarte
ART = dict(autobahn=("Autobahn, 2 × 2 Fahrstreifen", 31, .04, "#c8342b", 150), ufer=("Landstraße am See, 2 × 2 Fahrstreifen", 21, .055, "#e8a11c", 125), berg=("Landstraße durch die Berge, 2 × 1 Fahrstreifen, nur Wirtschaft und Anlieger", 9, .08, "#8a5a2b", 75), gleis4=("Bahn, 4 Gleise", 24, .0125, "#222222", 130), gleis2=("Bahn, 2 Gleise", 13, .0125, "#222222", 90))
AUTOBAHN = [(18210, 60150, 0), (17860, 58960, 3400), (17370, 57190, 2700), (18150, 55610, 3300), (18690, 54170, 2000), (18180, 51340, 1150), (18450, 50740, 2300), (19400, 48790, 1500), (19240, 47890, 3300), (18850, 46770, 2400), (18960, 45850, 0)]      # am Rand des Auwalds entlang, damit die Felder ganz bleiben
BAHN = [(16760, 60150, 0), (16700, 53200, 6000), (16930, 47500, 4000), (16930, 43700, 1500), (15880, 40700, 2500), (15120, 39600, 1500), (14150, 38270, 600), (14090, 37450, 600), (13420, 36400, 900), (13230, 35600, 1200), (12980, 34750, 0)]      # eine durchgehende Achse, damit später alles ohne Knick zusammenpasst
GRENZE_S, GRENZE_W, GRENZE_D = 44775, 40445, 36628          # hier schneidet die Bahnachse die Grenzen von Stadt und Dorf (y in m)
# Tunnel zum großen Dorf: zwei Röhren mit je einem Gleis, von der Stadt gleichmäßig fallend, damit Wasser und ein liegengebliebener Zug von selbst hinausrollen
TUNNEL = dict(von=40800, bis=35780, hoehe=640, gefaelle=.002, abstand=30, am_portal=15, roehre=8.5, querschlag=480)      # Suchstellen der Portale (y), Höhe am Stadtportal, Achsabstand der Röhren, lichte Weite, größter Abstand der Querschläge, alles in m


def strecke(p): return np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
def gleich(p, m=S):
    t = strecke(p); n = np.linspace(0, t[-1], max(2, int(round(t[-1] / m)) + 1)); return np.c_[np.interp(n, t, p[:, 0]), np.interp(n, t, p[:, 1])]


def ausrunden(ecken):
    """Eckpunkte mit Radien zu Geraden und Kreisbögen."""
    e = np.array([q[:2] for q in ecken], float); o = [e[0]]
    for i in range(1, len(e) - 1):
        a, b = e[i - 1] - e[i], e[i + 1] - e[i]; la, lb = np.hypot(*a), np.hypot(*b); a, b = a / la, b / lb; w = np.arccos(np.clip(a @ b, -1, 1)); r = ecken[i][2]; t = r / np.tan(w / 2)
        assert t < la * .62 and t < lb * .62, ("Bogen passt nicht", ecken[i], t, la, lb)
        m = e[i] + (a + b) / np.hypot(*(a + b)) * r / np.sin(w / 2); u, v = e[i] + a * t - m, e[i] + b * t - m; d = np.arctan2(u[0] * v[1] - u[1] * v[0], u @ v)
        for k in np.linspace(0, d, max(3, int(abs(d) * r / S))): o.append(m + [u[0] * np.cos(k) - u[1] * np.sin(k), u[0] * np.sin(k) + u[1] * np.cos(k)])
    return gleich(np.vstack(o + [e[-1]]))


def radien(p, n=3):
    a, b, c = p[:-2 * n], p[n:-n], p[2 * n:]; f = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]); return np.hypot(*(b - a).T) * np.hypot(*(c - b).T) * np.hypot(*(c - a).T) / np.maximum(2 * f, 1e-6)


def hoehenplan(p, gelaende, g, tief=False):
    """tief: die höchste Linie unter dem Gelände, am steilen Seeufer also lieber Galerie und Tunnel als hohe Brücken. Sonst die Mitte zwischen der höchsten Linie unter und der tiefsten über dem Gelände, deren Steigung g nirgends übersteigt."""
    t = strecke(p); d = np.abs(t[:, None] - t[None]) * g; u = (gelaende + d).min(1); return nd.gaussian_filter1d(u if tief else (u + (gelaende - d).max(1)) / 2, 2)


def uferweg(see, von, nach, abstand, land):
    """Achse im gewünschten Abstand zum Ufer, in Kurven geglättet. abstand ist eine Funktion des Uferpunkts."""
    r = see[:-1]; i, j = [int(np.hypot(*(r - q).T).argmin()) for q in (von, nach)]; a = np.roll(r, -i, 0)[:(j - i) % len(r) + 1]; b = np.roll(r[::-1], -(len(r) - 1 - i), 0)[:(i - j) % len(r) + 1]; u = gleich(min((a, b), key=lambda q: strecke(q)[-1]), 20)
    baum = cKDTree(gleich(see, 10)); p = np.c_[nd.gaussian_filter1d(u[:, 0], 9, mode="nearest"), nd.gaussian_filter1d(u[:, 1], 9, mode="nearest")]; soll = nd.gaussian_filter1d(np.array([abstand(*q) for q in u]), 8, mode="nearest"); soll0, t0 = soll, np.linspace(0, 1, len(u))
    for k in range(160):
        v = np.gradient(p, axis=0); n = np.c_[-v[:, 1], v[:, 0]] / np.maximum(np.hypot(*v.T), 1e-6)[:, None]
        if k == 0: q = p + n * 60; n0 = 1 if land(q[:, 0], q[:, 1]).mean() > .5 else -1
        n = n * n0; d, _ = baum.query(p); d = np.where(land(p[:, 0], p[:, 1]), d, -d); p = p + n * np.clip(np.interp(np.linspace(0, 1, len(p)), t0, soll0) - d, -25, 25)[:, None] * .6; p[1:-1] = nd.gaussian_filter1d(p, 2.2 if k < 150 else 4.5, axis=0, mode="nearest")[1:-1]; p = gleich(p, 20)
    return gleich(p)


def bergweg(von, nach, h, see_d, m=40):
    """Billigster Weg auf einem 40-m-Raster mit 16 Fahrtrichtungen. Jeder Schritt darf die Richtung nur um eine Stufe ändern, das hält die Kurven fahrbar. Steigungen über 6,5 % kosten schnell mehr, Ufernähe und große Höhe auch. Zwischen y = 29200 und 36600 hält der Weg 500 m Abstand vom See: dort schlängelt er sich durch die Berge."""
    x = np.arange(19000, 27001, m); y = np.arange(25500, 41501, m); xx, yy = np.meshgrid(x, y); hole = lambda f: nd.map_coordinates(f, [yy / G.DX, xx / G.DX], order=1); z = hole(nd.gaussian_filter(h, .6)); d = hole(see_d); faktor = 1 + 2 * np.exp(-np.maximum(d, 0) / 300) + 300 * (d < 500) * (yy > 29200) * (yy < 36600) + 400 * (d < 40) + .006 * np.maximum(z - 900, 0); nr = np.arange(z.size).reshape(z.shape); I, J, C = [], [], []
    R = sorted([(a, b) for a in range(-2, 3) for b in range(-2, 3) if abs(a) + abs(b) == 3 or (abs(a) + abs(b) in (1, 2) and max(abs(a), abs(b)) == 1)], key=lambda r: np.arctan2(*r)); n = len(R)
    for k, (a, b) in enumerate(R):
        q = (slice(max(0, -a), len(y) - max(0, a)), slice(max(0, -b), len(x) - max(0, b))); r = (slice(max(0, a), len(y) - max(0, -a)), slice(max(0, b), len(x) - max(0, -b))); l = np.hypot(a, b) * m; s = np.abs(z[q] - z[r]) / l; c = (l * (1 + (s / .065) ** 4) * (faktor[q] + faktor[r]) / 2).ravel()
        for w, f in ((-1, 1.03), (0, 1), (1, 1.03)): I.append(nr[q].ravel() * n + (k + w) % n); J.append(nr[r].ravel() * n + k); C.append(c * f)
    g = coo_matrix((np.concatenate(C), (np.concatenate(I), np.concatenate(J))), shape=(z.size * n,) * 2).tocsr(); i, j = [int(np.hypot(xx - a, yy - b).argmin()) for a, b in (von, nach)]; weit, vor, _ = dijkstra(g, indices=np.arange(n) + i * n, return_predecessors=True, min_only=True); w = [j * n + int(weit[j * n:j * n + n].argmin())]
    while w[-1] // n != i: w.append(int(vor[w[-1]]))
    w = np.array(w) // n; p = gleich(np.c_[xx.ravel()[w], yy.ravel()[w]][::-1]); p[0], p[-1] = von, nach; q = nd.gaussian_filter1d(p, 3, axis=0, mode="nearest"); return gleich(np.vstack([p[:1], q[1:-1], p[-1:]]))


def bahntunnel(bahn, grund, ufer):
    """Portale dort, wo die Gleise den Hang auf Geländehöhe erreichen; dazwischen zwei Röhren, Querschläge und an jedem Portal ein Rettungsplatz mit Zufahrt zur Uferstraße."""
    T = TUNNEL; t = strecke(bahn); i0 = int(np.abs(bahn[:, 1] - T["von"]).argmin()); zz = T["hoehe"] - (t - t[i0]) * T["gefaelle"]; frei = grund < zz + 2.5; a = i0 + 20
    while not frei[a]: a -= 1
    b = int(np.abs(bahn[:, 1] - T["bis"]).argmin()) - 20
    while not frei[b]: b += 1
    p = bahn[a:b + 1]; z = zz[a:b + 1]; l = strecke(p); ab = np.interp(np.minimum(l, l[-1] - l), [0, 300], [T["am_portal"], T["abstand"]]) / 2; n = int(np.ceil(l[-1] / T["querschlag"])); q = np.linspace(0, l[-1], n + 1)[1:-1]; roe = [_neben(p, ab), _neben(p, -ab)]; an = lambda w, s: np.array([np.interp(s, l, w[:, 0]), np.interp(s, l, w[:, 1])]); portale = []
    for name, k, v in (("Stadt", 0, p[0] - p[3]), ("Dorf Westufer", -1, p[-1] - p[-4])):
        v = v / np.hypot(*v); s = np.array([-v[1], v[0]]); o = ufer[np.hypot(*(ufer - p[k]).T).argmin()]; s = s * np.sign((o - p[k]) @ s); m = p[k] + v * 38 + s * 42; x = ufer[np.hypot(*(ufer - m).T).argmin()]; portale.append(dict(name=name, xy=p[k], richtung=v, hoehe=float(z[k]), platz=np.array([m + v * c * 30 + s * d * 15 for c, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), zufahrt=np.array([m, *([(16000, 40720), (16106, 40670)] if name == "Stadt" else [x])], float)))      # am Stadtportal knickt die Zufahrt ab, damit sie neben dem Campingplatz bleibt
    return dict(p=p, z=z, grund=grund[a:b + 1], lage=l, roehren=roe, quer=[dict(p=np.array([an(roe[0], s), an(roe[1], s)]), s=float(s)) for s in q], portale=portale, km=float(l[-1]) / 1000, hoehe=lambda w: np.interp(w[:, 1], bahn[::-1, 1], zz[::-1]))


def netz(g, see, inseln, orte, baeche, leben=None):
    from karte import innen
    h = np.where(g["wasser"], G.SEE, g["h"]); hole = lambda p, f=h: nd.map_coordinates(f, [p[:, 1] / G.DX, p[:, 0] / G.DX], order=1, mode="nearest"); land = lambda x, y: ~innen(see, np.asarray(x), np.asarray(y)); see_d = nd.distance_transform_edt(~g["wasser"]) * G.DX; ort = {o[0]: o[4] for o in orte}
    drin = {k: (lambda x, y, p=p: bool(innen(np.vstack([p, p[:1]]), np.array(x), np.array(y)))) for k, p in ort.items()}
    def abstand(x, y):      # Uferpunkt -> Abstand der Straße in m
        if x > 15900: return 200                         # Stadt: Häuser, Hotels, Restaurants, Promenade; am Westrand der Uferpark
        if y < 35850: return 170                         # Dorf: Häuser, Hotels, Restaurants
        return 18                                        # Steilufer, nichts davor: direkt am Wasser
    ufer = uferweg(see, (20850, 41150), (13600, 33200), abstand, land)
    ziel = ufer[np.hypot(*(ufer - (19340, 42930)).T).argmin()]; zub = ausrunden([(*AUTOBAHN[-1][:2], 0), (19080, 45100, 900), (19340, 44000, 900), (*ziel, 0)])
    bahn = ausrunden(BAHN)
    roh = [("autobahn", "autobahn", ausrunden(AUTOBAHN)), ("zubringer", "ufer", zub), ("uferstrasse", "ufer", ufer), ("bergstrasse", "berg", bergweg(tuple(ufer[0]), (21900, 27650), h, see_d)), ("bahn4", "gleis4", bahn[bahn[:, 1] >= GRENZE_S]), ("bahn2", "gleis2", bahn[(bahn[:, 1] <= GRENZE_W) & (bahn[:, 1] >= GRENZE_D)])]
    wasser = cKDTree(np.vstack([gleich(p, 10) for p in baeche])); aus = []
    for k, art, p in roh:
        name, br, st, *_ = ART[art]; name = "Zubringer von der Autobahn zum See, 2 × 2 Fahrstreifen" if k == "zubringer" else name; z0 = hole(p); nass = (wasser.query(p)[0] < br / 2 + 18) | ~land(p[:, 0], p[:, 1]); soll = nd.gaussian_filter1d(z0, 6) + 1.5; z = hoehenplan(p, np.maximum(soll, np.where(nass | (hole(p, see_d) < 300), np.where(p[:, 1] < 42500, G.SEE + 3, z0 + 4), 0)), st, k == "uferstrasse"); d = z - z0; tunnel = d < (-14 if art != "berg" else -16); bruecke = (d > 9) | nass; l = lambda m, n: (lambda q, c: (np.bincount(q.ravel(), minlength=c + 1) >= n)[q] & (q > 0))(*nd.label(m))
        tunnel = l(nd.binary_closing(tunnel, iterations=4), 6); bruecke = l(nd.binary_dilation(bruecke, iterations=2), 3) & ~tunnel; aus.append(dict(id=k, art=art, name=name, breite=br, p=p, z=z, grund=z0, tunnel=tunnel, bruecke=bruecke, laenge=float(strecke(p)[-1]) / 1000, steigung=float(np.abs(np.gradient(z) / S).max()), radius=float(radien(p).min())))
    tu = bahntunnel(bahn, hole(bahn), ufer); w = next(w for w in aus if w["id"] == "bahn2"); w["z"] = tu["hoehe"](w["p"]); w["tunnel"][:] = True; w["bruecke"][:] = False; w["steigung"] = TUNNEL["gefaelle"]; del tu["hoehe"]
    # Fähren: ein Hafen am Südende der Insel für beide Linien
    ring = max(inseln, key=lambda r: np.ptp(r[:, 1])); hafen = ring[ring[:, 1].argmax()]; anl = lambda x, y: see[np.hypot(see[:, 0] - x, see[:, 1] - y).argmin()]; st, do = anl(17650, 41600), anl(13450, 35000); kur = lambda q: gleich(np.array(nd.gaussian_filter1d(gleich(np.array(q, float), 40), 8, axis=0, mode="nearest")), 40)
    faehren = [dict(id="faehre-stadt", name="Fähre Stadt und Inseldorf", p=np.vstack([st, kur([st, (17150, 39600), (16750, 37500), hafen + [60, 260], hafen]), hafen])), dict(id="faehre-west", name="Fähre Dorf Westufer und Inseldorf", p=np.vstack([do, kur([do, (14600, 35500), hafen + [-60, 200], hafen]), hafen]))]
    for f in faehren: f["laenge"] = float(strecke(f["p"])[-1]) / 1000; f["min"] = np.ceil(f["laenge"] / 15 * 60 + 3)      # 15 km/h, dazu 3 Minuten für An- und Ablegen
    # Bauplätze zwischen Uferstraße und See
    plaetze = []; t = strecke(ufer); us = gleich(see, 20); baum = cKDTree(us)
    for name, farbe, wo in [("Uferpark", "#b8dc7a", lambda x, y: 15950 < x < 16420 and y < 41000), ("Platz für Häuser, Hotels und Restaurants", "#f0b6a0", lambda x, y: x >= 17360 and not 17520 < x < 19340), ("Platz für Häuser, Hotels und Restaurants", "#f0b6a0", lambda x, y: y < 35800)]:
        m = np.array([wo(*q) for q in ufer]); i = np.flatnonzero(m); v = np.gradient(ufer, axis=0); n = np.c_[-v[:, 1], v[:, 0]] / np.hypot(*v.T)[:, None]; d, w = baum.query(ufer); zum = us[w] - ufer; n *= np.sign((n * zum).sum(1))[:, None]; innenr = ufer + n * 16; auss = ufer + n * np.maximum(d - 28, 17)[:, None]; auss = nd.gaussian_filter1d(auss, 2, axis=0, mode="nearest"); fluss = np.hypot(*(ufer - g["fluss"][np.hypot(*(ufer[:, None] - g["fluss"][None, :40]).transpose(2, 0, 1)).argmin(1)]).T) < 140
        q, c = nd.label(m & ~fluss)
        for e in range(1, c + 1):
            i = np.flatnonzero(q == e)
            if len(i) > 6: plaetze.append(dict(name=name, farbe=farbe, p=(r := np.vstack([innenr[i], auss[i][::-1]])), ha=float(abs(np.dot(r[:, 0], np.roll(r[:, 1], -1)) - np.dot(r[:, 1], np.roll(r[:, 0], -1))) / 2e4)))
    return dict(wege=aus, tunnel=tu, faehren=faehren, plaetze=plaetze, achsen=[bahn[(bahn[:, 1] <= GRENZE_S + S) & (bahn[:, 1] >= GRENZE_W - S)], bahn[bahn[:, 1] <= GRENZE_D + S]], anleger=dict(stadt=st, west=do, insel=hafen))


KNOTEN = [("Autobahnende mit Anschlussstelle", "autobahn", -1), ("Zubringer trifft Uferstraße", "zubringer", -1), ("Uferstraße geht in die Bergstraße über", "uferstrasse", 0)]
GRUND = [("feld", "Felder, Weiden und Matten", "#e6ebc6"), ("wald", "Wald", "#b9cfae"), ("ort", "Orte", "#ece2d2"), ("moor", "Moor und Schilf", "#cfc3d2"), ("fels", "Fels und Geröll", "#d3cfc8"), ("eis", "Gletscher und Firn", "#ffffff"), ("see", "See", "#2f6b9e")]


def _zuege(w, feld):
    """Zusammenhängende Stücke der Achse, für die feld gilt, je einen Punkt verlängert, damit keine Lücke bleibt."""
    q, c = nd.label(feld); return [w["p"][max(0, i[0] - 1):i[-1] + 2] for i in (np.flatnonzero(q == e) for e in range(1, c + 1))]


def _neben(p, a):
    v = np.gradient(p, axis=0); return p + np.c_[-v[:, 1], v[:, 0]] / np.maximum(np.hypot(*v.T), 1e-6)[:, None] * np.reshape(a, (-1, 1))


def massstab(v):
    """Straßen und Gleise in wahrer Breite, mit Streifen und einzelnen Gleisen. Sichtbar beim Hineinzoomen."""
    from karte import pfad, duenn
    o = ['<g id="verkehr-wahre-breite" fill="none" stroke-linejoin="round">']
    for w in v["wege"]:
        offen = [duenn(q, .3) for q in _zuege(w, ~w["tunnel"])]; zug = lambda a: "".join(pfad(duenn(_neben(gleich(q), a), .3)) for q in offen); b = w["breite"]; o.append(f'<!-- {w["name"]}, {b} m breit -->\n<g id="wahr-{w["id"]}"><path d="{zug(0)}" stroke="{"#6b665f" if "gleis" in w["art"] else "#55585c"}" stroke-width="{b}"/>')
        if "gleis" in w["art"]:
            n = 4 if w["art"] == "gleis4" else 2; ab = 4.5      # Gleisabstand in m
            for i in range(n): o.append(f'<path d="{zug((i - (n - 1) / 2) * ab)}" stroke="#d8d4cc" stroke-width="1.5"/>')
        elif w["art"] == "berg": o.append(f'<path d="{zug(0)}" stroke="#fff" stroke-width=".3" stroke-dasharray="4 8"/>')
        else:
            m = 2 if w["art"] == "ufer" else 4; o.append(f'<path d="{zug(0)}" stroke="#7f9a5a" stroke-width="{m}"/>'); f = 3.25 if w["art"] == "ufer" else 3.75
            o += [f'<path d="{zug(z * (m / 2 + .75 + f))}" stroke="#fff" stroke-width=".3" stroke-dasharray="6 12"/><path d="{zug(z * (m / 2 + .75 + 2 * f))}" stroke="#fff" stroke-width=".3"/>' for z in (-1, 1)]
        o.append("</g>")
    u = v["tunnel"]; o.append(f'<!-- Bahntunnel, zwei Röhren mit je einem Gleis, {u["km"]:.1f} km -->\n<g id="bahntunnel"><path d="{"".join(pfad(duenn(q, .3)) for q in u["roehren"])}" stroke="#3a3a3a" stroke-width="{TUNNEL["roehre"]}" stroke-dasharray="24 10"/><path d="{"".join(pfad(duenn(q, .3)) for q in u["roehren"])}" stroke="#d8d4cc" stroke-width="1.5"/>')
    o += [f'<!-- Querschlag {i}, {q["s"]:.0f} m ab Stadtportal --><path d="{pfad(q["p"])}" stroke="#2e7d4f" stroke-width="5"/>' for i, q in enumerate(u["quer"], 1)]
    for q in u["portale"]: o.append(f'<!-- Portal {q["name"]}, Gleis auf {q["hoehe"]:.0f} m; Rettungsplatz 60 x 30 m mit Zufahrt --><path d="{pfad(q["zufahrt"])}" stroke="#55585c" stroke-width="6"/><path d="{pfad(q["platz"], True)}" fill="#8d8f92" stroke="#fff" stroke-width="1"/>' + "".join(f'<path d="{pfad(np.array([c[e] + np.array([-d[1], d[0]]) * k for k in (-6, 6)]))}" stroke="#1a1a1a" stroke-width="4"/>' for e in (0 if q is u["portale"][0] else -1,) for d in (q["richtung"],) for c in u["roehren"]))
    o.append("</g>")
    return "\n".join(o + ["</g>"])


def karte(k, v, teile):
    """Verkehrskarte: breite Kartenzeichen zum Lesen des ganzen Blatts, darin die wahre Breite."""
    import landnutzung as N, untergrund as U, strassen as ST, stadt as T
    from karte import pfad, duenn
    a = k["nutzung"]; nr = {q[0]: i for i, q in enumerate(GRUND)}; um = np.array([nr.get(q[0], nr["feld"]) for q in N.LAND]); fl = np.bincount(um, N.flaechen_km2(a), len(GRUND)); ko = lambda x, s=1: f"{x:.{s}f}".replace(".", ","); P = lambda p: pfad(duenn(p, 2)); o = ['<g id="bauplaetze" stroke="#7a5a48" stroke-width="10">']
    for q in v["plaetze"]: o.append(f'<!-- {q["name"]}, {ko(q["ha"])} ha (Entwurf) -->\n<path fill="{q["farbe"]}" d="{pfad(q["p"], True)}"/>')
    platz = "\n".join(o + ["</g>"]); o = [T.wahr(k), ST.wahr(k), ST.zeichen(k), T.zeichen(k)]; o.append('<g id="verkehr" fill="none" stroke-linejoin="round">\n<!-- Achse, die im Dorf für die Bahn frei bleibt -->'); o += [f'<path d="{P(q)}" stroke="#222" stroke-width="55" stroke-dasharray="60 130" stroke-linecap="round"/>' for q in v["achsen"][1:]]
    for w in sorted(v["wege"], key=lambda w: ["berg", "ufer", "autobahn", "gleis2", "gleis4"].index(w["art"])):
        _, br, st, farbe, bz = ART[w["art"]]; t, b, off = ("".join(P(q) for q in _zuege(w, m)) for m in (w["tunnel"], w["bruecke"], ~w["tunnel"])); z = lambda x, r=0: f"{x:.{r}f}".replace(".", ","); ganz = P(w["p"])
        o.append(f'<!-- {w["name"]}: {ko(w["laenge"])} km, Steigung bis {ko(w["steigung"] * 100)} %, engste Kurve {w["radius"]:.0f} m, {w["z"].min():.0f} bis {w["z"].max():.0f} m hoch (Entwurf) -->\n<g id="{w["id"]}"><path d="{off}" stroke="#fffdf6" stroke-width="{bz + 60}"/>' + (f'<path d="{b}" stroke="#222" stroke-width="{bz + 90}"/><path d="{b}" stroke="#fffdf6" stroke-width="{bz + 40}"/>' if b else "") + f'<path d="{off}" stroke="{farbe}" stroke-width="{bz}"/>' + (f'<path d="{t}" stroke="{farbe}" stroke-width="{bz * .8:.0f}" stroke-dasharray="110 70"/>' if t else "") + (f'<path d="{off}" stroke="#fff" stroke-width="{bz * .5:.0f}" stroke-dasharray="220 220"/>' if "gleis" in w["art"] else "") + "</g>")
    u = v["tunnel"]; o.append(f'<!-- Bahntunnel von Portal zu Portal: {ko(u["km"])} km (Entwurf); die Gleise enden an den Ortsgrenzen --><path d="{P(u["p"])}" stroke="#fffdf6" stroke-width="130"/><path d="{P(u["p"])}" stroke="#222" stroke-width="72" stroke-dasharray="110 70"/>')
    for q in u["portale"]: quer = np.array([-q["richtung"][1], q["richtung"][0]]); x = q["xy"]; o.append(f'<!-- Tunnelportal {q["name"]} --><path d="{pfad(np.array([x - quer * 150 + q["richtung"] * 90, x - quer * 90, x + quer * 90, x + quer * 150 + q["richtung"] * 90]))}" stroke="#222" stroke-width="55"/>')
    for f in v["faehren"]: o.append(f'<!-- {f["name"]}: {ko(f["laenge"])} km, {f["min"]:.0f} Minuten (Entwurf) --><path id="{f["id"]}" d="{P(f["p"])}" stroke="#fff" stroke-width="80" stroke-dasharray="230 150"/>')
    o.append("</g>"); o.append(massstab(v)); o.append('<g id="knoten" stroke="#1a1a1a" stroke-width="45" fill="#fff">'); w = {q["id"]: q for q in v["wege"]}
    for n, i, j in KNOTEN: x, y = w[i]["p"][j]; o.append(f'<!-- {n} --><circle cx="{x:.0f}" cy="{y:.0f}" r="150"/>')
    for n, (x, y) in v["anleger"].items(): o.append(f'<!-- Fähranleger {n} --><circle cx="{x:.0f}" cy="{y:.0f}" r="170" fill="#123f66" stroke="#fff"/>')
    o.append("</g>"); lin = lambda art: f'<path d="M0,0h900" stroke="#fffdf6" stroke-width="{ART[art][4] * 1.6 + 70}"/><path d="M0,0h900" stroke="{ART[art][3]}" stroke-width="{ART[art][4] * 1.6}"/>'; gl = lambda b: f'<path d="M0,0h900" stroke="#222" stroke-width="{b}"/><path d="M0,0h900" stroke="#fff" stroke-width="{b / 2}" stroke-dasharray="180 180"/>'
    mu = [(lin("autobahn"), "Autobahn, zwei Streifen je Richtung"), (lin("ufer"), "Landstraße, zwei Streifen je Richtung"), (lin("berg"), "Landstraße, nur Wirtschaft und Anlieger"), (lin("berg").replace(ART["berg"][3], ST.ART["land"][3]), "Landstraße zu den Höfen"), (gl(210), "Bahn, vier Gleise"), (gl(140), "Bahn, zwei Gleise"), ('<path d="M0,0h900" stroke="#222" stroke-width="80" stroke-dasharray="70 130" stroke-linecap="round"/>', "Bahnachse, im Dorf freihalten"), (lin("berg").replace(ART["berg"][3], "#b5475f"), "Boulevard ohne Autos, siehe Stadtplan"),
          ('<path d="M0,0h900" stroke="#222" stroke-width="110" stroke-dasharray="110 70"/>', "gestrichelt: Tunnel"), ('<path d="M0,-130l90,70h720l90,-70" stroke="#222" stroke-width="60" fill="none"/>', "Tunnelportal der Bahn"), ('<path d="M0,0h900" stroke="#222" stroke-width="260"/><path d="M0,0h900" stroke="#fffdf6" stroke-width="200"/><path d="M0,0h900" stroke="#e8a11c" stroke-width="140"/>', "schwarzer Rand: Brücke"), ('<rect y="-280" width="900" height="560" fill="#2f6b9e"/><path d="M0,0h900" stroke="#fff" stroke-width="90" stroke-dasharray="230 105"/>', "Fähre mit Anlegern"),
          ('<rect y="-280" width="900" height="560" fill="#f0b6a0"/>', "Platz für Häuser, Hotels, Restaurants"), ('<rect y="-280" width="900" height="560" fill="#b8dc7a"/>', "Uferpark"), ('<circle cx="450" r="170" fill="#fff" stroke="#1a1a1a" stroke-width="45"/>', "Knoten")]
    return U.themenkarte("Verkehr", "Karte Bergsee, Entwurf. Linien zum Lesen verbreitert, darin die wahre Breite.", um[a["grob"]], GRUND, teile, "", mu, schummer=.55, detail=platz, fl=fl, oben="\n".join(o))


def werte(v):
    r = lambda x, s=1: round(float(x), s); stk = lambda m: int(nd.label(m)[1]); aus = {w["id"]: dict(name=w["name"], km=r(w["laenge"]), breite=w["breite"], steigung_prozent=r(w["steigung"] * 100, 2), engste_kurve=int(w["radius"]), hoehe=[int(w["z"].min()), int(w["z"].max())], tunnel_m=int(w["tunnel"].sum() * S), tunnel=stk(w["tunnel"]), bruecken_m=int(w["bruecke"].sum() * S), bruecken=stk(w["bruecke"])) for w in v["wege"]}
    aus["faehren"] = {f["id"]: dict(name=f["name"], km=r(f["laenge"]), minuten=int(f["min"])) for f in v["faehren"]}; u = v["tunnel"]; aus["bahntunnel"] = dict(km=r(u["km"], 2), roehren=2, abstand=TUNNEL["abstand"], gefaelle_promille=r(TUNNEL["gefaelle"] * 1000), querschlaege=len(u["quer"]), querschlag_abstand=int(round(u["quer"][0]["s"])), portale={q["name"]: dict(hoehe=r(q["hoehe"]), x=int(q["xy"][0]), y=int(q["xy"][1]), zufahrt_m=int(np.hypot(*np.diff(q["zufahrt"], axis=0).T).sum())) for q in u["portale"]}, ueberdeckung=[r((u["grund"] - u["z"])[20:-20].min()), r((u["grund"] - u["z"]).max())]); aus["plaetze"] = [dict(name=q["name"], ha=r(q["ha"])) for q in v["plaetze"]]; aus["bahnachse_km"] = [r(strecke(q)[-1] / 1000) for q in v["achsen"]]; return aus


def daten(v):
    """Für die 3D-Ansicht: je Weg x, y, Höhe in Dezimetern und Zustand (0 Gelände, 1 Brücke, 2 Tunnel)."""
    l = []
    for w in v["wege"]:
        if w["id"] != "bahn2": l.append(dict(art=w["art"], b=w["breite"], f=ART[w["art"]][3], p=np.c_[w["p"] * 10, w["z"] * 10, w["bruecke"] + 2 * w["tunnel"]].round().astype(int).ravel().tolist()))
    for q in v["tunnel"]["roehren"]: l.append(dict(art="gleis2", b=9, f="#222222", p=np.c_[q * 10, v["tunnel"]["z"] * 10, np.full(len(q), 2)].round().astype(int).ravel().tolist()))
    for f in v["faehren"]: p = gleich(f["p"], 60); l.append(dict(art="faehre", b=8, f="#ffffff", p=np.c_[p * 10, np.full(len(p), G.SEE * 10 + 15), np.zeros(len(p))].round().astype(int).ravel().tolist()))
    return l


def portale(v):
    """Für die 3D-Ansicht: Portale mit Röhrenmündungen, Rettungsplatz und Zufahrt, dazu die Querschläge."""
    u = v["tunnel"]; f = lambda p: np.round(p, 1).ravel().tolist(); return dict(portale=[dict(name=q["name"], xy=f(q["xy"]), r=np.round(q["richtung"], 4).tolist(), h=round(q["hoehe"], 1), platz=f(q["platz"]), zufahrt=f(gleich(q["zufahrt"], 15))) for q in u["portale"]], quer=[f(gleich(q["p"], 5)) for q in u["quer"]], abstand=TUNNEL["am_portal"])


def laengsschnitt(v):
    """Der Bahntunnel von der Seite, Höhen fünffach, darunter der Querschnitt der beiden Röhren."""
    u = v["tunnel"]; l, g, z = u["lage"], u["grund"], u["z"]; U5 = 5; L = l[-1]; X0 = 420; oben = np.ceil(g.max() / 50) * 50; Y = lambda h: 420 + (oben - h) * U5; ko = lambda x, s=1: f"{x:.{s}f}".replace(".", ","); W = L + 840; yb = Y(600); H = yb + 1400; o = []; w = o.append; zug = lambda a, b: "".join(f'{"ML"[k > 0]}{c + X0:.1f},{Y(d):.1f}' for k, (c, d) in enumerate(zip(a, b)))
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" font-family="Helvetica,Arial,sans-serif" fill="#1a1a1a">\n<!-- Karte Bergsee · Bahntunnel (Entwurf). Längen 1 Einheit = 1 m, Höhen fünffach überhöht. Erzeugt von verkehr.py. -->\n<rect width="100%" height="100%" fill="#f4f1ea"/>')
    w(f'<text x="{X0}" y="150" font-size="120" font-weight="700">Bahntunnel zum großen Dorf</text><text x="{X0}" y="250" font-size="66">Längsschnitt, {ko(u["km"])} km von Portal zu Portal, Höhen fünffach überhöht (Entwurf)</text>')
    for h in range(600, int(oben) + 1, 50): w(f'<path d="M{X0},{Y(h):.0f}H{X0 + L:.0f}" stroke="#b9b2a5" stroke-width="3"/><text x="{X0 - 30}" y="{Y(h) + 20:.0f}" font-size="58" text-anchor="end">{h} m</text>')
    w(f'<!-- Gelände über der Achse --><path d="{zug(l, g)}V{yb:.0f}H{X0}z" fill="#c9bfa8" stroke="#5a4a32" stroke-width="10"/><!-- Röhre, 8,5 m hoch --><path d="{zug(np.r_[l, l[::-1]], np.r_[z, z[::-1] + 8.5])}z" fill="#3a3a3a"/><!-- Gleis --><path d="{zug(l, z)}" fill="none" stroke="#fff" stroke-width="5"/>')
    for i, q in enumerate(u["quer"], 1): h = np.interp(q["s"], l, z); w(f'<!-- Querschlag {i} --><rect x="{X0 + q["s"] - 14:.0f}" y="{Y(h + 7):.0f}" width="28" height="{6 * U5}" fill="#58c482"/>')
    bw = next(q["p"] for q in v["wege"] if q["id"] == "bahn2"); m = (u["p"][:, 1] <= bw[:, 1].max() + 1) & (u["p"][:, 1] >= bw[:, 1].min() - 1); e = l[m]
    for x, t, an, dx in ((e[0], "Stadtgrenze", "start", 20), (e[-1], "Dorfgrenze", "end", -20)): w(f'<path d="M{X0 + x:.0f},{yb:.0f}V330" stroke="#8a1216" stroke-width="10" stroke-dasharray="40 22"/><text x="{X0 + x + dx:.0f}" y="375" font-size="62" fill="#8a1216" text-anchor="{an}">{t}</text>')
    for x, q, an in ((0, u["portale"][0], "start"), (L, u["portale"][1], "end")): w(f'<text x="{X0 + x:.0f}" y="{yb + 90:.0f}" font-size="62" font-weight="700" text-anchor="{an}">Portal {q["name"]}, {q["hoehe"]:.0f} m</text>')
    w(f'<text x="{X0 + L / 2:.0f}" y="{yb + 90:.0f}" font-size="62" text-anchor="middle">{ko(TUNNEL["gefaelle"] * 1000, 0)} m Gefälle je km · grün: {len(u["quer"])} Querschläge</text>')
    c, k, a = X0 + L / 2, yb + 850, TUNNEL["abstand"]; F = 74; R = TUNNEL["roehre"] / 2; w(f'<text x="{X0}" y="{yb + 330:.0f}" font-size="90" font-weight="700">Querschnitt an einem Querschlag</text>')
    w(f'<!-- Querschlag --><rect x="{c - a / 2 * F:.0f}" y="{k - .2 * F:.0f}" width="{a * F}" height="{2.6 * F:.0f}" fill="#d9eedf" stroke="#2e7d4f" stroke-width="12"/><text x="{c:.0f}" y="{k + 1.4 * F:.0f}" font-size="62" text-anchor="middle">Querschlag mit Türen</text>')
    for s in (-1, 1):
        x = c + s * a / 2 * F; f = k + 2.4 * F
        w(f'<!-- Röhre --><circle cx="{x:.0f}" cy="{k:.0f}" r="{(R + .5) * F:.0f}" fill="#8f8b84"/><circle cx="{x:.0f}" cy="{k:.0f}" r="{R * F:.0f}" fill="#fff"/><path d="M{x - np.sqrt(R * R - 2.4 ** 2) * F:.0f},{f:.0f}A{R * F:.0f},{R * F:.0f} 0 0 0 {x + np.sqrt(R * R - 2.4 ** 2) * F:.0f},{f:.0f}z" fill="#a8a39a"/>')
        gx = x + s * .7 * F; w(f'<!-- Zug, 2,8 m breit und 4 m hoch --><rect x="{gx - 1.4 * F:.0f}" y="{f - 4.3 * F:.0f}" width="{2.8 * F:.0f}" height="{4 * F:.0f}" rx="{.6 * F:.0f}" fill="#d7dde2" stroke="#55606a" stroke-width="8"/><path d="M{gx - .75 * F:.0f},{f:.0f}v{-.3 * F:.0f}M{gx + .75 * F:.0f},{f:.0f}v{-.3 * F:.0f}" stroke="#222" stroke-width="14"/>')
        w(f'<!-- Fluchtweg, 1,2 m breit, zur anderen Röhre hin --><rect x="{x - s * 2.25 * F - .6 * F:.0f}" y="{f - .35 * F:.0f}" width="{1.2 * F:.0f}" height="{.35 * F:.0f}" fill="#58c482"/>')
    w(f'<path d="M{c - a / 2 * F:.0f},{k + 400:.0f}H{c + a / 2 * F:.0f}" stroke="#1a1a1a" stroke-width="8"/><text x="{c:.0f}" y="{k + 490:.0f}" font-size="62" text-anchor="middle">{a} m zwischen den Röhren, je Röhre {ko(TUNNEL["roehre"])} m weit, grün: Fluchtweg</text>'); w("</svg>"); return "\n".join(o)


if __name__ == "__main__":
    import karte as K, pickle, sys
    g = K.grundlage(); see, ins = K.uferlinien(); o = pickle.load(open("/tmp/a/orte.pkl", "rb")); b = [p for _, p in K.baeche(g, see)] + [g["fluss"]]; v = netz(g, see, ins, o, b); pickle.dump(v, open("/tmp/a/v.pkl", "wb"))
    for w in v["wege"]: print(w["id"], f'{w["laenge"]:.1f} km, Steigung {w["steigung"]:.3f}, Radius {w["radius"]:.0f}, Höhe {w["z"].min():.0f}-{w["z"].max():.0f}, Tunnel {w["tunnel"].sum() * S} m in {nd.label(w["tunnel"])[1]}, Brücken {w["bruecke"].sum() * S} m in {nd.label(w["bruecke"])[1]}, Abweichung {np.percentile(w["z"] - w["grund"], [0, 5, 95, 100]).round()}')
    for f in v["faehren"]: print(f["id"], round(f["laenge"], 2))
