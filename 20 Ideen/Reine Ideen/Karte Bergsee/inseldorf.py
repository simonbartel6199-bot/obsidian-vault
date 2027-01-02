"""Karte Bergsee: das Dorf auf der Insel mit Hafen, Straßen, Häusern, Bauplätzen, Reben, Gärten und Wald.

Vorgaben (Simon): „Auf einer soll ein Dorf für etwa 2500 Einwohner sein.“ (31.12.2026), „Die Insel soll von der Stadt und dem großen Dorf per Fähre erreichbar sein.“ (01.01.2027)
„Das alte Fischer und Winzerdorf wird das 6000 Einwohnerdorf am Ufer. Auf der Insel mischen wir das Seebad und das südliche inseldorf. Am Ufer und bis zu einem Drittel in das Dorf rein inseldorf, der Rest Seebad. Das Seebad bekommt die Seite zum anderen Dorf am Ufer“ (02.01.2027, 11:32)
Lesart: Vom Fährhafen im Süden bis zu einem Drittel der Tiefe und am Ostufer stehen bunte Putzhäuser dicht an dicht. Dahinter und am ganzen Westufer, das zum Dorf Westufer zeigt, liegt das Seebad der Belle Époque mit Promenade, Grandhotel und Villen in Gärten.
Ablauf: Die Gassen im flachen Süden sind von Hand gesetzt. Straßen am Hang sucht das Skript auf dem Weg mit der kleinsten Steigung. Zwischen Straßen und Bauplätzen entstehen die Blöcke, an deren Rändern die Häuser stehen. Der Rest der Insel wird nach Hang und Himmelsrichtung zu Reben, Obst, Gärten, Weiden und Wald.
Lage, Maße, Einwohner je Haus und Namen sind Vorschläge von Claude (Entwurf). 1 Einheit = 1 m, Norden oben.
"""
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import gelaende as G, landnutzung as N, verkehr as V, bloecke as BL, gassen as GA, haeuser as HA

M, START = 3, 20270103      # Rasterweite in m, nur zum Bauen
# Art: Breite in m, Farbe, Name in der Zeichenerklärung
ART = {"haupt": (7, "#fffdf6", "Dorfstraße und Inselstraße"), "gasse": (5, "#fffdf6", "Gassen und Wohnstraßen"), "weg": (3.5, "#f6ecd0", "Wirtschaftswege zu Reben, Gärten und Höfen"), "fuss": (2.5, "#f3dfa8", "Uferweg und Fußwege")}
# Von Hand gesetzte Gassen im flachen Süden und im Oberdorf: Name, Art, Punkte
FEST = [("Dorfstraße", "haupt", [(15972, 35628), (15962, 35560), (15950, 35490), (15957, 35430), (15990, 35372), (16060, 35322), (16150, 35282), (16240, 35240), (16330, 35212), (16420, 35196)]),
        ("Hafengasse", "gasse", [(15972, 35606), (16035, 35582), (16090, 35520), (16135, 35450), (16150, 35375), (16150, 35282)]),
        ("Seebadstraße", "gasse", [(15967, 35600), (15895, 35585), (15850, 35525), (15838, 35440), (15838, 35355), (15864, 35290), (15915, 35255), (15985, 35250), (16060, 35322)]),
        ("Fischergasse", "gasse", [(15850, 35525), (15900, 35505), (15950, 35490), (16020, 35495), (16090, 35520)]),
        ("Marktgasse", "gasse", [(15838, 35440), (15890, 35428), (15957, 35430), (16040, 35435), (16135, 35450)]),
        ("Kirchgasse", "gasse", [(15838, 35355), (15895, 35352), (15990, 35372), (16070, 35385), (16150, 35375)]),
        ("Kelterweg", "gasse", [(15915, 35255), (15925, 35195), (15990, 35170), (16080, 35188), (16160, 35205), (16240, 35240)]),
        ("Obere Gasse", "gasse", [(16240, 35240), (16262, 35170), (16330, 35130), (16420, 35122), (16480, 35150), (16420, 35196)]),
        ("Seeblickgasse", "gasse", [(16240, 35240), (16275, 35292), (16345, 35305), (16420, 35282), (16420, 35196)]),
        ("Netzgasse", "gasse", [(15902, 35586), (15898, 35545), (15900, 35505)]), ("Bootsgasse", "gasse", [(16035, 35582), (16022, 35540), (16020, 35495)]),
        ("Sonnengasse", "gasse", [(16150, 35398), (16205, 35372), (16270, 35345), (16345, 35305)]), ("Südgasse", "gasse", [(16205, 35372), (16200, 35420), (16142, 35432)]),
        ("Villengasse", "gasse", [(15864, 35290), (15925, 35303), (16000, 35296), (16078, 35313)]), ("Rebengasse", "gasse", [(15925, 35195), (15985, 35115), (16080, 35115), (16170, 35122), (16262, 35170)])]
# Straßen am Hang: Name, Art, Punkte, zwischen denen das Skript den flachsten Weg sucht
SUCHE = [("Inselstraße", "haupt", [(16420, 35122), (16430, 34590), (16160, 34450), (15890, 34450), (15840, 34110)]),
         ("Oststraße", "haupt", [(16420, 35122), (16690, 34790), (16690, 34690)]),
         ("Ostgasse", "gasse", [(16690, 34690), (16765, 34655), (16805, 34570), (16745, 34480), (16690, 34560), (16690, 34690)]),
         ("Höhengasse", "gasse", [(15890, 34450), (15842, 34540), (15880, 34640), (15970, 34630), (15995, 34530), (16030, 34445)]),
         ("Hofweg Nordost", "weg", [(16430, 34590), (16480, 34330), (16500, 34020)]),
         ("Rebweg", "weg", [(16080, 35188), (16190, 35020), (16430, 34590)]),
         ("Kapellenweg", "weg", [(16160, 34450), (16120, 34610), (16100, 34740)]),
         ("Gipfelweg", "fuss", [(16160, 34450), (16230, 34260), (16295, 34110), (16130, 33960), (15840, 34110)]),
         ("Höhenweg am Westufer", "fuss", [(15915, 35255), (15925, 35030), (15870, 34800), (15860, 34560), (15890, 34450)]),
         ("Weg nach Osten", "fuss", [(16480, 35150), (16600, 35060), (16690, 34900), (16690, 34790)])]
# Bauplätze: Name, Mitte, Länge, Breite, Drehung in Grad, Farbe, wofür
PLATZ = [("Fährhaus", (15920, 35618), 32, 14, 18, "#c98a5a", "Warteraum, Fahrkarten, Rettungsboot"),
         ("Marktplatz", (15912, 35463), 54, 42, 0, "#ecdcb0", "Wochenmarkt und Dorffest, hier treffen sich die beiden Dorfhälften"),
         ("Rathaus", (15988, 35466), 26, 18, 90, "#b5654a", "Ortsverwaltung, Auskunft, Bücherei"),
         ("Dorfladen und Post", (16000, 35402), 26, 18, 90, "#c98a5a", "Lebensmittel, Post, Bank"),
         ("Arzt und Apotheke", (16030, 35466), 24, 18, 0, "#c98a5a", "Praxis, Apotheke, Hebamme"),
         ("Dorfkirche", (16112, 35340), 54, 40, 0, "#e9c9a8", "Kirche mit Kirchhof, rund 15 m über dem See"),
         ("Friedhof", (16345, 35163), 70, 36, 0, "#b9cf9a", "am Hang über dem Dorf"),
         ("Grundschule und Kita", (15984, 35212), 74, 42, 0, "#e9c9a8", "rund 100 Schüler und 90 Kitaplätze"),
         ("Kelter", (16110, 35150), 44, 26, 8, "#c98a5a", "Winzergenossenschaft mit Keller und Ausschank"),
         ("Feuerwehr und Bauhof", (16352, 35256), 52, 38, 0, "#d98a7a", "Freiwillige Feuerwehr, zwei Fahrzeuge, Bauhof"),
         ("Grandhotel", (15797, 35393), 74, 20, 270, "#7a4f86", "das große Haus des Seebads, Blick nach Westen"),
         ("Kursaal", (15803, 35318), 30, 20, 105, "#8c5a7c", "Konzerte, Bälle, Dorffeste im Winter"),
         ("Mehrzweckhalle", (16505, 34745), 46, 30, 90, "#c98a5a", "Sport, Feste, Vereine"),
         ("Sportplatz", (16440, 34715), 105, 68, 90, "#a8d08a", "zugleich Landeplatz für den Rettungshubschrauber"),
         ("Wasserwerk", (16615, 34880), 34, 26, 60, "#9fb6c8", "Trinkwasser aus dem See"),
         ("Pumpwerk", (15826, 35525), 16, 12, 55, "#9fb6c8", "Abwasser durch eine Leitung im See zum Klärwerk der Stadt"),
         ("Fischerei", (16122, 35500), 32, 16, -57, "#c98a5a", "Netzhaus und Räucherei am Bootshafen"),
         ("Weinbergkapelle", (16100, 34765), 26, 22, 0, "#e9c9a8", "auf der Kuppe über den Reben, 80 m über dem See")]
HOF = (62, 54); HOEFE = [(16560, 34300), (16440, 34450), (15960, 34330), (15900, 34160)]      # vier Höfe, ungefähre Lage
# Ortsteile: Name, Stil, Umriss, Beschreibung. Die erste passende Fläche gilt
TEIL = [("Inseldorf am Hafen", "sued", [(15700, 35700), (15700, 35505), (15845, 35505), (15850, 35434), (15957, 35430), (16135, 35450), (16150, 35375), (16150, 35282), (16240, 35240), (16420, 35240), (16560, 35240), (16560, 35300), (16300, 35500), (16050, 35700)], "bunte Putzhäuser dicht an dicht am Hafen und am Ostufer"),
        ("Seebad", "bad", [(15700, 35505), (15700, 35200), (15890, 35200), (15890, 35120), (16000, 35095), (16240, 35105), (16330, 35060), (16440, 35060), (16540, 35120), (16560, 35240), (16240, 35240), (16150, 35282), (16150, 35375), (16135, 35450), (15957, 35430), (15850, 35434), (15845, 35505)], "Villen und Pensionen der Belle Époque in Gärten, am Westufer Promenade und Grandhotel"),
        ("Villen auf der Höhe", "bad", [(15800, 34690), (15800, 34440), (15870, 34385), (15960, 34390), (16050, 34410), (16055, 34690)], "Sommerhäuser mit Blick zum Dorf am Westufer"),
        ("Ostdorf", "sued", [(16640, 34840), (16650, 34620), (16680, 34440), (16790, 34430), (16870, 34600), (16760, 34800)], "kleiner Ortsteil am Ostufer, ebenfalls bunt")]
# Häuser: Breite, Tiefe, Geschosse, Anteil mit Lücke daneben, Abstand, Vorgarten, Quadratmeter Geschossfläche je Einwohner (im Seebad viele Gästezimmer)
HAUS = {"sued": ((6, 9.5), (9, 11.5), (2, 2, 3, 3), .2, 0, 0, 62), "bad": ((13, 18), (11, 14), (2, 2, 3), 1, 3, 4, 78)}
SUED = 25      # eigener Stil in der 3D-Ansicht
STILE = {SUED: ("Buntes Putzhaus mit flachem Ziegeldach", "#d98a52"), 16: ("Villa oder Haus der Belle Époque", "#c98792"), 17: ("Pension oder Hotel der Belle Époque", "#7a4f86")}
JE_HOF = 10
NAME = {q[0]: q[1] for q in N.LAND}


def _zu(p): p = np.asarray(p, float); return np.vstack([p, p[:1]])
def _steig(z, L): return np.abs(np.diff(nd.gaussian_filter1d(z, 2))) / np.maximum(np.diff(L), .1)


class Netz:
    """Wegesuche am Hang: 10-m-Raster mit 16 Richtungen, Steigungen über dem Sollwert werden schnell teuer."""
    def __init__(self, land, hoch, x, y):
        self.x, self.y, self.land = x, y, land; ny, nx = land.shape; nr = np.arange(land.size).reshape(ny, nx); A, B_, L, H = [], [], [], []
        for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)):
            a = (slice(0, ny - di), slice(max(0, -dj), nx - max(0, dj))); b = (slice(di, ny), slice(max(0, dj), nx - max(0, -dj))); ok = land[a] & land[b]; A.append(nr[a][ok]); B_.append(nr[b][ok]); l = np.hypot(di, dj) * (x[1] - x[0]); L.append(np.full(ok.sum(), l)); H.append(np.abs(hoch[a] - hoch[b])[ok] / l)
        self.a, self.b, self.l, self.h = map(np.concatenate, (A, B_, L, H)); gy, gx = np.gradient(hoch, x[1] - x[0]); self.quer = np.hypot(gx, gy); self.teuer = np.ones(land.shape)
    def weg(self, punkte, soll):
        k = self.teuer.ravel(); c = self.l * (1 + (self.h / soll) ** 3 + 2.5 * np.maximum(self.quer.ravel()[self.a] - .2, 0)) * (k[self.a] + k[self.b]) / 2; g = coo_matrix((c, (self.a, self.b)), shape=(self.land.size,) * 2).tocsr(); X, Y = np.meshgrid(self.x, self.y); aus = []
        nah = lambda p: int((np.hypot(X - p[0], Y - p[1]) + 1e6 * ~self.land).argmin())
        for p, q in zip(punkte, punkte[1:]):
            i, j = nah(p), nah(q); _, v = dijkstra(g, directed=False, indices=i, return_predecessors=True); w = [j]
            while w[-1] != i: w.append(int(v[w[-1]])); assert w[-1] >= 0, ("kein Weg", p, q)
            w = np.array(w[::-1]); aus.append(np.c_[X.ravel()[w], Y.ravel()[w]][1 if aus else 0:])
        p = np.vstack(aus); p[0], p[-1] = punkte[0], punkte[-1]; return p


def _glatt(p, m=8, s=2.): q = V.gleich(np.asarray(p, float), m); e = q[[0, -1]].copy(); q = np.c_[nd.gaussian_filter1d(q[:, 0], s, mode="nearest"), nd.gaussian_filter1d(q[:, 1], s, mode="nearest")]; q[0], q[-1] = e; return q


def anlegen(k, g, ring, grenze):
    """ring = Uferlinie der Insel, grenze = (Landgrenze, Fläche) des Dorfs."""
    zz = np.random.default_rng(START); h = np.where(g["wasser"], G.SEE, g["h"]); hoehe = lambda p: nd.map_coordinates(h, [np.atleast_2d(p)[:, 1] / G.DX, np.atleast_2d(p)[:, 0] / G.DX], order=1, mode="nearest"); ring = ring[:-1] if np.allclose(ring[0], ring[-1]) else ring; land_, poly = grenze
    B = GA.Bild((*np.floor(poly.min(0)) - 30, *np.ceil(poly.max(0)) + 30), M); form = B.X.shape; dorf = B.flaeche(poly) & B.flaeche(ring); leer = lambda: np.zeros(form, bool); hh = hoehe(np.c_[B.X.ravel(), B.Y.ravel()]).reshape(form); gy, gx = np.gradient(nd.gaussian_filter(hh, 9), M); hang = np.hypot(gx, gy); sued = gy / np.maximum(hang, 1e-6)      # 1 = fällt nach Süden
    sued = -sued; ufer = cKDTree(V.gleich(_zu(ring), 4)); du = ufer.query(np.c_[B.X.ravel(), B.Y.ravel()])[0].reshape(form)
    # --- Straßen und Wege ---
    x, y = np.arange(B.r[0], B.r[2], 10.), np.arange(B.r[1], B.r[3], 10.); X, Y = np.meshgrid(x, y); from karte import innen; q = np.c_[X.ravel(), Y.ravel()]; netz = Netz((innen(poly, X, Y) & (ufer.query(q)[0].reshape(X.shape) > 14)), hoehe(q).reshape(X.shape), x, y); plaetze = []
    for n, m, l, b, w, f, t in PLATZ: plaetze.append(dict(name=n, m=np.array(m, float), l=l, b=b, w=w, farbe=f, text=t, p=GA._rechteck(*m, l, b, w)))
    for q in plaetze: netz.teuer[innen(_zu(GA._rechteck(*q["m"], q["l"] + 16, q["b"] + 16, q["w"])), X, Y)] = 40
    wege = [dict(name=n, art=a, p=_glatt(p, 6, 1.6)) for n, a, p in FEST]
    for n, a, p in SUCHE:
        q = netz.weg([np.array(q, float) for q in p], dict(haupt=.06, gasse=.075, weg=.08, fuss=.13)[a]); wege.append(dict(name=n, art=a, p=_glatt(q, 8, 1.7)))
        if a != "fuss": netz.teuer[(cKDTree(V.gleich(q, 5)).query(np.c_[X.ravel(), Y.ravel()])[0] < 9).reshape(X.shape) & (netz.teuer < 2)] = .35
    # Uferweg 10 m hinter dem Wasser, von der Kelter um die Südspitze bis unter das Oberdorf
    u = V.gleich(_zu(ring), 6); i0, i1 = (int(np.hypot(*(u - q).T).argmin()) for q in ((15850, 35200), (16500, 35270))); v = np.roll(u[:-1], -min(i0, i1), 0)[:abs(i1 - i0) + 1]; v = v if v[:, 1].max() > 35600 else np.roll(u[:-1], -max(i0, i1), 0)[:len(u) - 1 - abs(i1 - i0)]; t = np.gradient(nd.gaussian_filter1d(v, 4, axis=0), axis=0); nrm = np.c_[-t[:, 1], t[:, 0]] / np.hypot(*t.T)[:, None]; nrm *= np.sign(((np.array([16000, 35400]) - v) * nrm).sum(1).mean()); ufw = _glatt(v + nrm * 11, 6, 3)
    wege.append(dict(name="Uferweg", art="fuss", p=ufw)); ends = [(ufw[0], "Weg zum Uferweg West"), (ufw[-1], "Weg zum Uferweg Ost")]; fahr = np.vstack([w["p"] for w in wege[:len(FEST)]])
    for e, n in ends: wege.append(dict(name=n, art="fuss", p=_glatt([e, fahr[np.hypot(*(fahr - e).T).argmin()]], 6, .5)))
    # --- Höfe: in der Nähe der Vorgabe der flachste freie Platz mit Weg ---
    netzt = cKDTree(np.vstack([V.gleich(w["p"], 3) for w in wege])); hoefe = []
    for i, m in enumerate(HOEFE):
        kand = [(m[0] + a, m[1] + b) for a in range(-120, 121, 12) for b in range(-120, 121, 12)]; best = None
        for c in kand:
            c = np.array(c, float); d, j = netzt.query(c)
            if not 38 < d < 110: continue
            zu = netzt.data[j]; w = np.degrees(np.arctan2(*(zu - c)[::-1])) + 90; p = GA._rechteck(*c, *HOF, w); rz = V.gleich(_zu(p), 4); z = hoehe(rz)
            if netzt.query(rz)[0].min() < 6 or not innen(poly, *rz.T).all() or ufer.query(rz)[0].min() < 25 or any(np.hypot(*(c - o["m"]).T) < 150 for o in hoefe) or any(np.hypot(*(c - q["m"]).T) < 40 + q["l"] / 2 + 20 for q in plaetze): continue
            wert = np.ptp(z) + .02 * np.hypot(*(c - m)) + .01 * d
            if best is None or wert < best[0]: best = (wert, c, zu, w, p, np.ptp(z))
        assert best, ("kein Platz für den Hof", m); _, c, zu, w, p, dz = best; hoefe.append(dict(nr=i + 1, m=c, w=w, p=p, dz=float(dz))); wege.append(dict(name=f"Zufahrt Hof I {i + 1}", art="weg", p=V.gleich(np.array([zu, c + (zu - c) / np.hypot(*(zu - c)) * HOF[1] / 2]), 4)))
    for w in wege: w["b"] = ART[w["art"]][0]; z = hoehe(w["p"]); L = V.strecke(w["p"]); w["km"] = float(L[-1]) / 1000; w["z"] = z; i = max(1, int(round(60 / max(L[1], .1)))); w["steig"] = float((np.abs(z[i:] - z[:-i]) / (L[i:] - L[:-i])).max()) if len(z) > i + 1 else 0.
    for i, w in enumerate(w for w in wege if not w["name"].startswith(("Zufahrt", "Weg zum"))): w["nr"] = f"D {i + 1}"
    # --- Hafen: zwei Stege für die Fähren, Bootshafen auf der windgeschützten Ostseite ---
    spitze = ring[ring[:, 1].argmax()]; st = lambda p, q, b: BL._eck(BL._rahmen((np.array(p, float) + q) / 2, (np.array(q, float) - p) / np.hypot(*(np.array(q, float) - p))), 0, 0, float(np.hypot(*(np.array(q, float) - p))), b)
    a, b = np.array([16092, 35592.]), np.array([16208, 35462.]); r = (b - a) / np.hypot(*(b - a)); n = np.array([-r[1], r[0]]); n *= np.sign(n @ (1, 1)); mole = [np.array([a - r * 4, a + n * 62 + r * 6, a + n * 78 + r * 78]), np.array([b + r * 2, b + n * 52 - r * 4, b + n * 62 - r * 26])]; innen_ = [st(a + r * s_ + n * 2, a + r * s_ + n * 46, 2.4) for s_ in (44, 72, 100, 128)]
    hafen = dict(platz=np.array([(15938, 35640), (15972, 35656), (16018, 35640), (16012, 35616), (15972, 35608), (15942, 35618)], float), stege=[st(spitze + (-9, -6), spitze + (-16, 74), 6), st(spitze + (14, -6), spitze + (30, 74), 6)], molen=[V.gleich(m, 6) for m in mole], boote=innen_)
    bad = dict(strand=np.array([(15741, 35410), (15757, 35462), (15782, 35505), (15790, 35500), (15767, 35458), (15753, 35408)], float), wiese=np.array([(15757, 35342), (15782, 35342), (15782, 35440), (15768, 35440), (15757, 35400)], float), steg=st((15744, 35408), (15708, 35418), 3), haus=GA._rechteck(15696, 35421, 26, 42, -15))
    # --- Bauland: Ortsteil ohne Straßen, Plätze, Steilhang und Uferstreifen ---
    weg_, hart, pl = leer(), leer(), leer()
    for w in wege: B.linie(hart if w["art"] in ("haupt", "gasse") else weg_, w["p"], w["b"] / 2 + (1.5 if w["art"] != "fuss" else 1))
    for q in plaetze: pl |= B.flaeche(GA._rechteck(*q["m"], q["l"] + 4, q["b"] + 4, q["w"]))
    for o in hoefe: pl |= B.flaeche(GA._rechteck(*o["m"], HOF[0] + 6, HOF[1] + 6, o["w"]))
    for p in (hafen["platz"], bad["wiese"]): pl |= B.flaeche(p)
    belegt = weg_ | hart | pl; teile = []; bl = leer(); orts = leer(); haeuser = []; strasse = cKDTree(np.vstack([V.gleich(w["p"], 1) for w in wege if w["art"] in ("haupt", "gasse")])); prom = cKDTree(ufw); sperre = [HA._merk(GA._rechteck(*q["m"], q["l"] + 5, q["b"] + 5, q["w"])) for q in plaetze]
    for nt, (n, stil, p, t) in enumerate(TEIL):
        m = B.flaeche(np.array(p, float)) & dorf & ~orts; orts |= m; m2 = nd.binary_opening(m & ~belegt & (du > 19) & (hang < .30), iterations=2); l, c = nd.label(m2); gr = np.bincount(l.ravel(), minlength=c + 1) * M * M; H = []; ringe = []; (b0, b1), (t0, t1), ge, hofa, luft, vor, jeew = HAUS[stil]; bloecke = 0
        for i in range(1, c + 1):
            if gr[i] < 260: continue
            r_ = max(B.ringe(l == i, .5), key=len); r_ = V.gleich(r_, 2)[:-1]; dreh = 1 if (r_[:, 0] * np.roll(r_[:, 1], -1) - r_[:, 1] * np.roll(r_[:, 0], -1)).sum() > 0 else -1; schmal = GA._kasten(r_)[3]; da = list(sperre); im = lambda x: BL._in(r_, x).all(); neu = []
            for q in HA._seiten(r_):
                L = (len(q) - 1) / 2; t_ = 0.
                while t_ < L - b0 * .7:
                    f = q[min(len(q) - 1, int((t_ + b0 / 2) * 2))]; ds = strasse.query(f)[0]; dp = prom.query(f)[0]
                    if ds > 9 and dp > 16: t_ += 2; continue
                    gross = stil == "bad" and (dp < 30 or ds < 9 and zz.random() < .14) and L - t_ > 24; br = float(zz.uniform(20, 25) if gross else zz.uniform(b0, b1)); ti = float(zz.uniform(13, 15) if gross else zz.uniform(t0, t1)); h_ = HA._haus(q, t_, br, min(ti, max(7., schmal * .44)), dreh, im, da, luft, vor)
                    if h_ is None and br > b0: br = b0; gross = False; h_ = HA._haus(q, t_, br, min(t0, max(7., schmal * .44)), dreh, im, da, luft, vor)
                    if h_ is None: t_ += 1; continue
                    h_["gross"] = gross; t_ += round(br * 2) / 2; da.append(HA._merk(h_["p"])); neu.append(h_)
                    if zz.random() < hofa: t_ += float(zz.uniform(6, 12)) if luft else 2.5
            for h_ in neu:
                g_ = 3 if h_["gross"] else int(zz.choice(ge)); st_ = SUED if stil == "sued" else 17 if h_["gross"] else 16; giebel = stil == "sued" and zz.random() < .3; x_ = h_["s"] if giebel else h_["r"] * dreh; l_, b_ = (h_["tief"], h_["breit"]) if giebel else (h_["breit"], h_["tief"])
                H.append(dict(m=h_["m"], p=h_["p"], l=l_, b=b_, w=float(np.arctan2(x_[1], x_[0])), h=round(g_ * (2.8 if stil == "sued" else 3.1) + .5, 1), g=g_, stil=st_, giebel=bool(giebel), teil=nt, ew=0. if h_["gross"] else h_["breit"] * h_["tief"] * g_ / jeew))
            if neu: bl |= l == i; ringe.append(r_); bloecke += 1
        haeuser += H; teile.append(dict(name=n, stil=stil, text=t, ha=float((bl & m).sum() * M * M / 1e4), ew=int(round(sum(h_["ew"] for h_ in H) / 10) * 10), haeuser=len(H), ringe=ringe, bloecke=bloecke, umriss=np.array(p, float)))
    teile.append(dict(name="Höfe", stil=None, text="vier Höfe auf der Höhe", ha=len(hoefe) * HOF[0] * HOF[1] / 1e4, ew=len(hoefe) * JE_HOF, haeuser=0, ringe=[], bloecke=0))
    # --- Reben, Obst, Gärten, Weiden, Wald ---
    frei = dorf & ~bl & ~belegt & (du > 9); ra = lambda w: G.rauschen(zz, w, raster=M, form=form); r1, r2 = ra(260), ra(90); ueber = hh - G.SEE; imort = nd.binary_dilation(orts, iterations=2)
    wald = (hang > .27 + .02 * r2) | ((du < 34 + 8 * r2) & (hang > .17)) | ((ueber > 84 + 2 * r1) & (B.Y < 34300)) | (B.Y < np.interp(B.X, *land_[np.argsort(land_[:, 0])].T) + 70 + 25 * r1); wald &= ~(imort & (hang < .24))
    rebe = ~wald & (sued > .45 + .05 * r2) & (hang > .11) & (ueber > 22) & (B.Y > 34780) & ~imort; rest = frei & ~wald & ~rebe
    def sauber(m, klein): m = nd.binary_opening(frei & m, iterations=2); l, c = nd.label(m); return (np.bincount(l.ravel(), minlength=c + 1) * M * M > klein)[l] & (l > 0)
    wald, rebe = sauber(wald, 2500), sauber(rebe, 1500); rest = frei & ~wald & ~rebe; nr = np.zeros(form, int); arten = {}; off = 0; welle = (5 * ra(90), 5 * ra(90), ra(400))
    for m, ab, was in ((rebe, 62., "wein"), (rest, 80., None)):
        q = N.klein_weg(N.stuecke(N.wachsen(m, hang, hh, np.full(form, ab), zz, welle, M)), 45) if m.any() else np.zeros(form, int); nr = np.where(q > 0, q + off, nr)
        for i in range(off + 1, off + q.max() + 1): arten[i] = was
        off += q.max()
    l, c = nd.label(wald); nr = np.where(l > 0, l + off, nr); arten.update({i: "wald" for i in range(off + 1, off + c + 1)}); ringe, _ = N.linien(nr, M); u0 = np.array([B.r[0], B.r[1]]); za = np.bincount(nr.ravel()); mi = lambda a_: np.bincount(nr.ravel(), np.asarray(a_, float).ravel()) / np.maximum(za, 1); mx, my, mh, mo, md = mi(B.X), mi(B.Y), mi(hang), mi(orts), mi(du); flaechen = []; pt = cKDTree(np.vstack([V.gleich(w["p"], 4) for w in wege if w["art"] != "fuss"]))
    for i, a_ in arten.items():
        if i >= len(za) or not za[i] or i not in ringe: continue
        if a_ is None: p_ = [("garten", 3.)] if mo[i] > .5 else [("gemuese", 1.5 * (mh[i] < .12) + .1), ("obst", 1.3), ("heu", .8), ("kuh", .5), ("schaf", .7 * (mh[i] > .1))]; w_ = np.array([q[1] for q in p_]); a_ = p_[zz.choice(len(p_), p=w_ / w_.sum())][0]
        flaechen.append(dict(art=a_, ringe=[r_ + u0 for r_ in ringe[i] if len(r_) > 3], ha=float(za[i] * M * M / 1e4), m=np.array([mx[i], my[i]]), nr=i))
    # Rebzeilen laufen quer zum Hang, also auf Höhenlinien
    from contourpy import contour_generator; hg = contour_generator(B.x, B.y, nd.gaussian_filter(hh, 4)); wein = np.isin(nr, [f["nr"] for f in flaechen if f["art"] == "wein"]); zeilen = [r_ for z_ in np.arange(G.SEE + 20, G.SEE + 100, .9) for r_ in hg.lines(z_) if len(r_) > 2]; reben = []
    for r_ in zeilen:
        i_ = np.clip(((r_ - u0) // M).astype(int), 0, (form[1] - 1, form[0] - 1)); l, c = nd.label(nd.binary_erosion(wein, iterations=1)[i_[:, 1], i_[:, 0]]); reben += [r_[l == j] for j in range(1, c + 1) if (l == j).sum() > 3]
    # --- Bäume ---
    gx_, gy_ = np.meshgrid(np.arange(B.r[0], B.r[2], 12.5), np.arange(B.r[1], B.r[3], 12.5)); q = np.c_[gx_.ravel(), gy_.ravel()] + zz.uniform(-4, 4, (gx_.size, 2)); iw = lambda p: (np.clip(((p[:, 1] - B.r[1]) // M).astype(int), 0, form[0] - 1), np.clip(((p[:, 0] - B.r[0]) // M).astype(int), 0, form[1] - 1)); waldb = q[nd.binary_erosion(np.isin(nr, [f["nr"] for f in flaechen if f["art"] == "wald"]), iterations=1)[iw(q)]]
    gx_, gy_ = np.meshgrid(np.arange(B.r[0], B.r[2], 11.), np.arange(B.r[1], B.r[3], 11.)); q = np.c_[gx_.ravel(), gy_.ravel()]; obst = q[nd.binary_erosion(np.isin(nr, [f["nr"] for f in flaechen if f["art"] == "obst"]), iterations=2)[iw(q)]]; allee = V.gleich(ufw, 16); t = np.gradient(allee, axis=0); allee = allee + np.c_[-t[:, 1], t[:, 0]] / np.hypot(*t.T)[:, None] * 5 * np.sign(((np.array([16000, 35400]) - allee) * np.c_[-t[:, 1], t[:, 0]]).sum(1).mean()); ok = ~nd.binary_dilation(hart | pl, iterations=1)[iw(allee)] & (np.hypot(*(allee - spitze).T) > 70); einzel = allee[ok]
    s_ = {a_: sum(f["ha"] for f in flaechen if f["art"] == a_) for a_ in {f["art"] for f in flaechen}}; return dict(ring=ring, poly=poly, land=land_, wege=wege, plaetze=plaetze, hoefe=hoefe, hafen=hafen, bad=bad, teile=teile, haeuser=haeuser, flaechen=flaechen, wald=waldb, obst=obst, einzel=einzel, reben=reben, ha=s_, ew=sum(t["ew"] for t in teile), r=B.r, hoehe=hoehe, _hh=(B.x, B.y, np.where(B.flaeche(ring), hh, np.nan)))


def pruefen(e):
    """Einwohner, Steigungen, Überschneidungen und Wege zu jedem Bauplatz."""
    from karte import innen
    f = []; fahr = [w for w in e["wege"] if w["art"] != "fuss"]; hart = [w for w in e["wege"]]; u = cKDTree(V.gleich(_zu(e["ring"]), 3))
    if abs(e["ew"] - 2500) > 75: f.append(("Einwohner", e["ew"], [(t["name"], round(t["ha"], 1), t["ew"]) for t in e["teile"]]))
    for w in e["wege"]:
        if w["steig"] > dict(haupt=.12, gasse=.15, weg=.18, fuss=.30)[w["art"]] + 1e-9: f.append(("zu steil", w["name"], round(w["steig"], 3)))
        if not innen(_zu(e["ring"]), *w["p"].T).all(): f.append(("Weg im Wasser", w["name"]))
    P = [(q["name"], q["p"]) for q in e["plaetze"]] + [(f"Hof I {o['nr']}", o["p"]) for o in e["hoefe"]]
    for i, (n, p) in enumerate(P):
        r = V.gleich(_zu(p), 1); z = e["hoehe"](r)
        if not innen(_zu(e["ring"]), *r.T).all(): f.append(("Platz im Wasser", n))
        if np.ptp(z) > 9: f.append(("Platz zu schräg", n, round(float(np.ptp(z)), 1)))
        for w in e["wege"]:
            if w["name"] == "Zufahrt " + n: continue
            d = cKDTree(V.gleich(w["p"], 1)).query(r)[0].min()
            if d < w["b"] / 2 or innen(_zu(p), *V.gleich(w["p"], 2).T).any(): f.append(("Platz auf dem Weg", n, w["name"], round(float(d), 1)))
        if cKDTree(np.vstack([V.gleich(w["p"], 2) for w in e["wege"]])).query(r)[0].min() > 30: f.append(("Platz ohne Weg", n))
        for m, q in P[i + 1:]:
            if innen(_zu(q), *r.T).any() or innen(_zu(p), *V.gleich(_zu(q), 1).T).any(): f.append(("Plätze überschneiden sich", n, m))
    t = cKDTree([h["m"] for h in e["haeuser"]])
    for i, j in t.query_pairs(28):
        if not HA._frei(e["haeuser"][i]["p"], e["haeuser"][j]["p"]): f.append(("Häuser überlappen", e["haeuser"][i]["m"].round().tolist()))
    wk = [(cKDTree(V.gleich(w["p"], 1)), w["b"] / 2, w["name"]) for w in e["wege"]]
    for h in e["haeuser"]:
        r = V.gleich(_zu(h["p"]), 2); f += [("Haus auf dem Weg", n, h["m"].round().tolist()) for b, d, n in wk if b.query(r)[0].min() < d]
    return f


# ---- Zeichnen ----
FARBE = {**{q[0]: q[2] for q in N.LAND}, "garten": "#dfe9a8"}; NAME["garten"] = "Hausgärten"
def _misch(f, g="#f1eedb", t=.42): return "#" + "".join(f"{round(int(f[i:i + 2], 16) * (1 - t) + int(g[i:i + 2], 16) * t):02x}" for i in (1, 3, 5))
KARTE = {a: _misch(f, t=.12 if a == "wald" else .42) for a, f in FARBE.items()}
HOFGRUEN = {"sued": "#d9cfa4", "bad": "#cfdca0"}      # Höfe und kleine Gärten, Villengärten
HOFBAU = [(0, 17, 22, 11, 6), (-22, -2, 11, 30, 5), (2, -17, 26, 12, 6)]      # Wohnhaus, Stall, Scheune


def _hofbauten(o): r = np.radians(o["w"]); r = np.array([np.cos(r), np.sin(r)]); f = BL._rahmen(o["m"], r); q = np.array([-r[1], r[0]]); return [dict(m=f(u, v), l=max(l, b), b=min(l, b), w=float(np.arctan2(*(r if l >= b else q)[::-1])), h=h, p=BL._eck(f, u, v, l, b)) for u, v, l, b, h in HOFBAU]


def blatt(k):
    """Das ganze Inseldorf auf einem Blatt, 1 Einheit = 1 m."""
    from stadt import ko, _pf
    from contourpy import contour_generator
    e = k["insel"]; x0, y0, x1, y1 = np.round(e["r"]).astype(int); y1 += 110; x0 -= 150; x1 += 60; b, h = x1 - x0, y1 - y0; fuss = 560; o = []; w = o.append; z_ = lambda p: _pf(p, True, .2)
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {b} {h + fuss}" width="{b}" height="{h + fuss}" font-family="Helvetica,Arial,sans-serif" fill="#1a1a1a">\n<!-- Karte Bergsee · Inseldorf (Entwurf). 1 Einheit = 1 m, Norden oben, gleiche Koordinaten wie auf den anderen Karten. Erzeugt von inseldorf.py. -->\n<clipPath id="blatt"><rect x="{x0}" y="{y0}" width="{b}" height="{h}"/></clipPath><rect x="{x0}" y="{y0}" width="{b}" height="{h + fuss}" fill="#f4f1ea"/><g clip-path="url(#blatt)" stroke-linejoin="round" fill-rule="evenodd"><!-- See --><rect x="{x0}" y="{y0}" width="{b}" height="{h}" fill="#6fa6cf"/><!-- Insel --><path fill="#dbe3b6" stroke="#1d4668" stroke-width="3" d="{z_(e["ring"])}"/>')
    w(f'<!-- Nordzipfel, Naturschutzgebiet, gehört nicht zum Dorf --><clipPath id="insel"><path d="{z_(e["ring"])}"/></clipPath><path clip-path="url(#insel)" fill="#7f9f6c" d="{z_(np.vstack([e["land"] if e["land"][0, 0] < e["land"][-1, 0] else e["land"][::-1], [(x1, e["land"][-1, 1]), (x1, y0), (x0, y0), (x0, e["land"][0, 1])]]))}"/>')
    for f in sorted(e["flaechen"], key=lambda f: f["art"] == "wald"): w(f'<!-- {NAME[f["art"]]}, {ko(f["ha"])} ha (Entwurf) --><path fill="{KARTE[f["art"]]}" stroke="#f7f4df" stroke-width="{0 if f["art"] == "wald" else 1.6}" d="{"".join(z_(r) for r in f["ringe"])}"/>')
    pt = lambda p: "".join(f"M{x:.0f},{y:.0f}h.1" for x, y in p); w(f'<!-- Rebzeilen quer zum Hang --><path fill="none" stroke="#6d3a63" stroke-width="1.1" stroke-opacity=".7" d="{"".join(_pf(r, tol=.4) for r in e["reben"])}"/><!-- {len(e["wald"])} Waldbäume --><path fill="none" stroke="#3f6b3c" stroke-width="8" stroke-linecap="round" d="{pt(e["wald"])}"/><!-- {len(e["obst"])} Obstbäume --><path fill="none" stroke="#7c9c4a" stroke-width="5" stroke-linecap="round" d="{pt(e["obst"])}"/>')
    x, y, hh = e["_hh"]; cg = contour_generator(x, y, np.ma.masked_invalid(hh))
    for z in range(625, 720, 5): w(f'<!-- Höhenlinie {z} m --><path fill="none" stroke="#7a5a3a" stroke-opacity=".5" stroke-width="{1.6 if z % 25 == 0 else .7}" d="{"".join(_pf(r, tol=.5) for r in cg.lines(z) if len(r) > 5)}"/>')
    w(f'<!-- Ortsgrenze --><path fill="none" stroke="#8a1216" stroke-width="6" stroke-dasharray="40 14 8 14" d="{_pf(e["land"])}"/>')
    for t in e["teile"]:
        if t["ringe"]: w(f'<!-- {t["name"]}: {t["bloecke"]} Blöcke, {ko(t["ha"])} ha, {t["haeuser"]} Häuser, rund {t["ew"]} Einwohner (Entwurf) --><path fill="{HOFGRUEN[t["stil"]]}" d="{"".join(z_(r) for r in t["ringe"])}"/>')
    for a in ("fuss", "weg", "gasse", "haupt"):
        l = [q for q in e["wege"] if q["art"] == a]; d = "".join(_pf(q["p"], tol=.15) for q in l); br, f, n = ART[a]; w(f'<!-- {n}, {ko(sum(q["km"] for q in l))} km, {ko(br)} m breit --><path fill="none" stroke="#8a7f6c" stroke-width="{br + 1.2}" d="{d}"/><path fill="none" stroke="{f}" stroke-width="{br}" d="{d}"/>')
    ha, bad = e["hafen"], e["bad"]; w(f'<!-- Hafenplatz --><path fill="#ecdcb0" stroke="#8a7f6c" stroke-width=".8" d="{z_(ha["platz"])}"/><!-- zwei Stege für die Fähren, 80 m --><path fill="#8d8374" stroke="#3a3a3a" stroke-width=".8" d="{"".join(z_(p) for p in ha["stege"])}"/><!-- Molen des Bootshafens --><path fill="none" stroke="#8d8374" stroke-width="7" d="{"".join(_pf(p) for p in ha["molen"])}"/><!-- Bootsstege --><path fill="#a98a5c" d="{"".join(z_(p) for p in ha["boote"])}"/><!-- Badestrand --><path fill="#f0dfa4" d="{z_(bad["strand"])}"/><!-- Kurgarten --><path fill="#a9cf82" d="{z_(bad["wiese"])}"/><!-- Badehaus auf Pfählen im See mit Steg --><path fill="#a98a5c" d="{z_(bad["steg"])}"/><path fill="#c98792" stroke="#3a211a" stroke-width=".8" d="{z_(bad["haus"])}"/>')
    for q in e["plaetze"]: w(f'<!-- Bauplatz {q["name"]}, {q["l"]} × {q["b"]} m: {q["text"]} (Entwurf) --><path fill="{q["farbe"]}" stroke="#3a211a" stroke-width=".8" d="{z_(q["p"])}"/>')
    for q in e["hoefe"]: w(f'<!-- Hof I {q["nr"]}, {HOF[0]} × {HOF[1]} m (Entwurf) --><path fill="#d8c8a4" stroke="#8a7f6c" stroke-width=".8" d="{z_(q["p"])}"/><path fill="#a5523c" stroke="#3a211a" stroke-width=".5" d="{"".join(z_(g["p"]) for g in _hofbauten(q))}"/>')
    for i, (n, f) in STILE.items(): l = [q for q in e["haeuser"] if q["stil"] == i]; w(f'<!-- {len(l)} Häuser: {n} (Entwurf) --><path fill="{f}" stroke="#3a211a" stroke-width=".45" d="{"".join(_pf(q["p"], True, .05) for q in l)}"/>')
    w(f'<!-- Bäume am Uferweg --><path fill="none" stroke="#4f7d3f" stroke-width="6" stroke-linecap="round" d="{pt(e["einzel"])}"/><g id="schrift" text-anchor="middle" paint-order="stroke" stroke="#fffdf6" stroke-linejoin="round">')
    for q in e["wege"]:
        if "nr" not in q or q["art"] == "fuss" and q["name"] not in ("Uferweg", "Gipfelweg", "Höhenweg am Westufer"): continue
        p = q["p"]; L = V.strecke(p); haupt = q["art"] == "haupt"; gr = 13 if haupt else 8.5 if q["art"] == "gasse" else 11
        for f in {"Dorfstraße": (.6,), "Inselstraße": (.2, .72), "Uferweg": (.2, .78), "Fischergasse": (.68,), "Hafengasse": (.5,), "Badgasse": (.4,)}.get(q["name"], (.5,)): a, c, m = ([float(np.interp(L[-1] * f + d, L, p[:, i])) for i in (0, 1)] for d in (-15, 15, 0)); g = (np.degrees(np.arctan2(c[1] - a[1], c[0] - a[0])) + 90) % 180 - 90; w(f'<text transform="translate({m[0]:.1f} {m[1]:.1f}) rotate({g:.0f})" y="{gr * .34:.1f}" font-size="{gr}" stroke-width="{gr * .26:.1f}"{" font-weight=" + chr(34) + "700" + chr(34) if haupt else ""}>{q["name"]}</text>')
    for q in e["plaetze"]:
        teile = q["name"].replace(" und ", " und|").split("|") if len(q["name"]) > 14 else [q["name"]]
        for i, t in enumerate(teile): w(f'<text x="{q["m"][0]:.0f}" y="{q["m"][1] + 4 + (i - (len(teile) - 1) / 2) * 12:.0f}" font-size="11" stroke-width="3" font-weight="700" fill="#3a2a22">{t}</text>')
    for q in e["hoefe"]: w(f'<text x="{q["m"][0]:.0f}" y="{q["m"][1] + 46:.0f}" font-size="17" stroke-width="4" font-weight="700" fill="#3a2a22">Hof I {q["nr"]}</text>')
    for x, y, t, gr in ((15972, 35755, "Fähren zur Stadt und zum Dorf am Westufer", 16), (16215, 35560, "Bootshafen", 16), (15690, 35462, "Badehaus", 13), (15972, 35637, "Hafenplatz", 11), (16290, 34180, "Gipfel 717 m", 18), (15930, 33790, "Nordzipfel, Naturschutzgebiet", 22), (16270, 34930, "Weinberge", 24)): w(f'<text x="{x}" y="{y}" font-size="{gr}" stroke-width="{gr * .25:.1f}" font-weight="700">{t}</text>')
    for t, (x, y) in zip(e["teile"], ((16250, 35460), (15780, 35240), (15870, 34660), (16850, 34720))): w(f'<text x="{x}" y="{y}" font-size="24" stroke-width="6" font-weight="700" fill="#8f2f45">{t["name"]}</text>')
    X, y = x0 + 50, y0 + h; S_ = lambda a: sum(t["haeuser"] for t in e["teile"] if t["stil"] == a); w(f'</g></g><rect x="{x0 + 3}" y="{y0 + 3}" width="{b - 6}" height="{h - 6}" fill="none" stroke="#2a2622" stroke-width="6"/><g id="zeichenerklaerung"><text x="{X}" y="{y + 70}" font-size="58" font-weight="700">Inseldorf</text><text x="{X}" y="{y + 112}" font-size="26">Karte Bergsee, Entwurf. {len(e["haeuser"])} Häuser, rund {ko(round(e["ew"], -2), 0)} Einwohner. Alle Namen sind Arbeitsnamen.</text>')
    leg = [(STILE[SUED][1], STILE[SUED][0]), (STILE[16][1], STILE[16][0]), (STILE[17][1], STILE[17][0]), (HOFGRUEN["sued"], "Höfe und kleine Gärten"), (HOFGRUEN["bad"], "Gärten im Seebad")] + [(KARTE[a], NAME[a]) for a in ("wein", "obst", "gemuese", "garten", "heu", "kuh", "schaf", "wald")] + [("#7f9f6c", "Nordzipfel, Naturschutzgebiet"), ("#f0dfa4", "Badestrand"), ("#8d8374", "Fähranleger und Molen")]
    for i, (f, t) in enumerate(leg): w(f'<g transform="translate({X + i % 2 * 720} {y + 145 + i // 2 * 42})"><rect width="70" height="26" fill="{f}" stroke="#2a2622" stroke-width="1"/><text x="88" y="21" font-size="25">{t}</text></g>')
    w("".join(f'<rect x="{x1 - 480 + i * 100}" y="{y + 28}" width="100" height="14" fill="{"#2a2622" if i % 2 == 0 else "#fff"}" stroke="#2a2622" stroke-width="2"/>' for i in range(3)) + "".join(f'<text x="{x1 - 480 + i * 100}" y="{y + 70}" font-size="26" text-anchor="middle">{i * 100}{" m" if i == 3 else ""}</text>' for i in (0, 3)) + f'<path d="M{x1 - 80},{y + 110}l-22,14l22,-80l22,80z" fill="#2a2622"/><text x="{x1 - 80}" y="{y + 36}" font-size="32" font-weight="700" text-anchor="middle">N</text></g>\n</svg>'); return "\n".join(o)


def ansicht(k, st):
    """Ergänzt die Daten der Stadt für die 3D-Ansicht: feines Bild der Insel, Häuser, Bäume, Hafen."""
    from stadt import _pf
    e = k["insel"]; F = {**{q[0]: q[3] for q in N.LAND}, "garten": "#a9b86a", "wein": "#8d9a4c", "wald": "#2f4a25"}; z = lambda p: _pf(p, True, .3); rund = lambda p: np.round(p).astype(int).ravel().tolist(); r2 = lambda *q: [round(float(x), 2) for x in q]; sam = {}
    for f in e["flaechen"]: sam.setdefault(f["art"], []).extend(z(r) for r in f["ringe"])
    fl = [["#8fa04e", z(e["ring"])]] + [[F[a], "".join(d)] for a, d in sorted(sam.items(), key=lambda q: q[0] == "wald")] + [[{"sued": "#b9ab7e", "bad": "#9dbb6c"}[t["stil"]], "".join(z(r) for r in t["ringe"])] for t in e["teile"] if t["ringe"]]
    li = [["#6a6f3a", 2.2, "".join(_pf(r, tol=.5) for r in e["reben"])]] + [[f, b, "".join(_pf(q["p"]) for q in e["wege"] if q["art"] == a)] for a, f, b in (("fuss", "#e3d3a2", 3), ("weg", "#d6c291", 4), ("gasse", "#cbbfa6", 5.5), ("haupt", "#b9b2a6", 7.5))]; h = e["hafen"]; bad = e["bad"]
    pl = [["#e6d8b8", z(h["platz"])], ["#ecdfae", z(bad["strand"])], ["#86b35f", z(bad["wiese"])]] + [[{"Marktplatz": "#e6d8b8", "Sportplatz": "#6fa650", "Friedhof": "#8fae6a"}.get(q["name"], "#cfc6b0"), z(q["p"])] for q in e["plaetze"]] + [["#c9bb9c", z(q["p"])] for q in e["hoefe"]]
    nah = cKDTree([q["m"] for q in e["haeuser"]])
    for q in e["haeuser"]:
        r = np.array([np.cos(q["w"]), np.sin(q["w"])]); s, l = (np.array([-r[1], r[0]]), q["b"]) if q["giebel"] else (r, q["l"]); frei = [not any(BL._in(e["haeuser"][j]["p"], q["m"] + a * s * (l / 2 + 2))[0] for j in nah.query_ball_point(q["m"] + a * s * (l / 2 + 2), 20)) for a in (-1, 1)]; st["bauten"] += [*r2(q["m"][0], q["m"][1], q["l"], q["b"], q["w"]), q["h"], q["g"], q["stil"] + 100 * q["giebel"] + 200 * frei[0] + 400 * frei[1]]
    P = {q["name"]: q for q in e["plaetze"]}; w_ = lambda q: float(np.radians(q["w"])); kasten = []; SEE = G.SEE; grund = lambda m: float(e["hoehe"](m)[0])
    q = P["Grandhotel"]; st["bauten"] += [*r2(*q["m"], q["l"], q["b"], w_(q)), 13, 4, 17 + 600]; q = P["Kursaal"]; st["bauten"] += [*r2(*q["m"], q["l"] - 4, q["b"] - 4, w_(q)), 7, 1, 22 + 600]
    def k_(m, l, b, w, z0, z1, dach, wand, ziegel): kasten.append([*r2(m[0], m[1], l, b, w, z0, z1, dach), wand, ziegel])      # Mitte, Länge, Breite, Drehung, unten, Traufe, Dachhöhe, Farben
    rot, schiefer, holz, hell = "#a5523a", "#5c6068", "#8a6f4c", "#efe6d2"
    for n, hoch, dach in (("Fährhaus", 5, 4), ("Rathaus", 8, 5), ("Dorfladen und Post", 6, 4), ("Arzt und Apotheke", 6, 4), ("Fischerei", 5, 4), ("Mehrzweckhalle", 7, 3), ("Wasserwerk", 4, 2), ("Pumpwerk", 3.5, 2)): q = P[n]; g = grund(q["m"]); k_(q["m"], q["l"] - 4, q["b"] - 4, w_(q), g - 3, g + hoch, dach, "#e8c48a" if n in ("Fährhaus", "Fischerei") else hell, rot)
    q = P["Kelter"]; g = grund(q["m"]); k_(q["m"], 34, 15, w_(q), g - 3, g + 6, 5, "#d9c7a0", rot); q = P["Grundschule und Kita"]; g = grund(q["m"])
    for u, v, l, b in ((0, -8, 54, 13), (-20, 7, 12, 17), (20, 7, 12, 17)): k_(q["m"] + (u, v), max(l, b), min(l, b), 0 if l > b else np.pi / 2, g - 4, g + 7, 4, "#f0dcb4", rot)
    q = P["Feuerwehr und Bauhof"]; g = grund(q["m"]); k_(q["m"] + (-10, 8), 26, 14, 0, g - 3, g + 5.5, 3.5, hell, rot); k_(q["m"] + (14, -6), 18, 12, 0, g - 3, g + 5, 3, hell, rot); k_(q["m"] + (-20, -4), 5, 5, 0, g - 3, g + 13, 3, hell, rot)
    q = P["Dorfkirche"]; g = grund(q["m"]); k_(q["m"] + (3, 0), 28, 12, 0, g - 3, g + 9, 7, "#f4ecd8", rot); k_(q["m"] + (19, 0), 8, 8, 0, g - 3, g + 7, 4, "#f4ecd8", rot); k_(q["m"] + (-14, 0), 7, 7, 0, g - 3, g + 22, 11, "#f4ecd8", "#4f7f74")
    q = P["Weinbergkapelle"]; g = grund(q["m"]); k_(q["m"] + (1, 0), 11, 7, 0, g - 2, g + 5, 4, "#f4ecd8", rot); k_(q["m"] + (-5, 0), 3, 3, 0, g - 2, g + 9, 4, "#f4ecd8", "#4f7f74")
    def brett(p, z0, z1, f): c = p.mean(0); d = p[1] - p[0]; k_(c, float(np.hypot(*d)), float(np.hypot(*(p[2] - p[1]))), float(np.arctan2(d[1], d[0])), z0, z1, 0, f, f)
    for p in h["stege"] + h["boote"] + [bad["steg"]]: brett(p, SEE - 4, SEE + 1.4, holz if len(h["stege"]) else holz)
    for p in h["molen"]:
        for a, b in zip(V.gleich(p, 20), V.gleich(p, 20)[1:]): d = b - a; k_((a + b) / 2, float(np.hypot(*d)) + 2, 7, float(np.arctan2(d[1], d[0])), SEE - 12, SEE + 2, 0, "#9a948a", "#aaa498")
    brett(bad["haus"], SEE - 1, SEE + 1.5, holz); c = bad["haus"].mean(0); w = np.radians(-15); u, v = np.array([np.cos(w), np.sin(w)]), np.array([-np.sin(w), np.cos(w)])
    for a, b, l, t, dr, hoch, dach in ((0, -17, 24, 7, 0, 5.5, 3), (0, 17, 24, 7, 0, 5.5, 3), (9, 0, 28, 7, np.pi / 2, 5.5, 3), (9, 0, 9, 9, 0, 9, 6)): k_(c + u * a + v * b, l, t, w + dr, SEE + 1.5, SEE + 1.5 + hoch, dach, "#f6efe0", "#5f8f86")
    boote = [[*r2(*(p[0] + (p[1] - p[0]) * t + np.array([-(p[1] - p[0])[1], (p[1] - p[0])[0]]) / np.hypot(*(p[1] - p[0])) * 6 * s), 7, 2.4, np.arctan2(*(p[1] - p[0])[::-1]) + np.pi / 2, SEE - .5, SEE + 1, 0), f_, "#d9c9a4"] for i, p in enumerate(h["boote"]) for t in (.25, .5, .75) for s, f_ in ((-1, "#f2f2ee"), (1, ("#3f6f9c", "#b5483a", "#e9e4d4", "#3f7f6a")[i % 4]))]
    for o in e["hoefe"]:
        for q in _hofbauten(o): st["haus"] += r2(*q["m"], q["l"], q["b"], q["w"], q["h"])
    st["rand"]["wald"] += rund(e["wald"]); st["rand"]["obst"] += rund(e["obst"]); st["baeume"] += rund(e["einzel"]); mi = lambda n, t=None, w=1500: [t or n, round(float(P[n]["m"][0])), round(float(P[n]["m"][1])), w]
    st["orte"] += [mi(n) for n in P if n not in ("Pumpwerk", "Wasserwerk")] + [["Badehaus", *map(int, e["bad"]["haus"].mean(0)), 1800], ["Bootshafen", 16190, 35560, 2500], ["Seebad", 15830, 35250, 5000], ["Inseldorf am Hafen", 16030, 35560, 5000], ["Ostdorf", 16750, 34580, 4000]] + [[f'Hof I {o["nr"]}', *map(int, o["m"]), 1500] for o in e["hoefe"]]
    r = e["r"]; st["insel"] = dict(r=[int(r[0]), int(r[1]), int(r[2] - r[0]), int(r[3] - r[1])], flaechen=fl, linien=li, plaetze=pl, kasten=kasten + boote); return st


def nummern(k): return [[w["nr"], w["name"], *np.round(w["p"][int(len(w["p"]) * .55)]).astype(int).tolist()] for w in k["insel"]["wege"] if "nr" in w]


def werte(k):
    e = k["insel"]; r = lambda x, n=1: round(float(x), n); return dict(einwohner=e["ew"], haeuser=len(e["haeuser"]), ortsteile={t["name"]: dict(haeuser=t["haeuser"], einwohner=t["ew"], ha=r(t["ha"])) for t in e["teile"]}, stile={n: sum(q["stil"] == i for q in e["haeuser"]) for i, (n, _) in STILE.items()}, flaechen_ha={NAME[a]: r(h) for a, h in sorted(e["ha"].items(), key=lambda q: -q[1])}, wege_km={ART[a][2]: r(sum(w["km"] for w in e["wege"] if w["art"] == a)) for a in ART}, steigung_prozent={w["name"]: r(w["steig"] * 100) for w in e["wege"] if w["art"] == "haupt"}, hoehe={q["name"]: round(float(e["hoehe"](q["m"])[0]) - G.SEE) for q in e["plaetze"]})
