"""Karte Bergsee: das Gerüst der Stadt. Boulevards ohne Autos, Fahrstraßen außen herum, Durchgangsbahnhof, Seeufer mit Fähranleger, Viertel und die Bauplätze für Kathedrale und Kloster.

Vorgabe (Simon, 01.01.2027): historische Stadt, nichts nach dem Ersten Weltkrieg gebaut, aber nicht mittelalterlich: Barock, Neogotik, Beaux-Arts, Belle Époque; Altstadt etwas älter und am See, später mit engen Gassen; Hauptstraßen als Boulevards, nicht für Autos;
Platz für eine große gotische Kathedrale und eine große romanische Klosterkirche mit Klosterbauten, Garten und Park; Durchgangsbahnhof; außen später lose bebaut mit Feldern und Höfen; am Ende höchstens 50.000 Einwohner.
Lage und Maße sind Vorschläge von Claude (Entwurf). Die Linien stehen unten als Eckpunkte mit Radien, alles andere rechnet das Skript. Gelände, See, Stadtgrenze und die Linien von Uferstraße, Zubringer und Bahn bleiben, wie sie sind.
"""
import numpy as np
from contourpy import contour_generator
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import gelaende as G, verkehr as V, bauplaetze as BP, gassen as GA, bloecke as BL, haeuser as HA, rand as RA

ART = dict(boulevard=("Boulevard ohne Autos", 50, .05, "#b5475f", 60), fahr=("Stadtstraße für Autos", 16, .06, "#c9652b", 55), ufer=("Uferpromenade", 18, .05, "#b5475f", 30))      # Name, Breite in m, größte Steigung, Farbe, Strich auf der Übersicht
FENSTER = (14550, 39450, 8650, 6250)      # Ausschnitt des Stadtplans: x, y, Breite, Höhe in m
BAHNHOF, STERN, DOM, KLOSTER, OST = (np.array(q, float) for q in ((16693, 43022), (17420, 42880), (18170, 42755), (19990, 43340), (20850, 43150)))      # Bahnhof, Sternplatz und Dom liegen auf einer Geraden
# Nummer, Arbeitsname, Art, Breite in m, Eckpunkte (x, y, Radius). Radius 0 = Ecke, dort liegt ein Platz
WEGE = [
    ("B 2", "Wallring", "boulevard", 60, [(17868, 41720, 0), (17690, 42120, 500), (17760, 42660, 600), (18030, 43080, 500), (18480, 43200, 700), (18930, 43200, 0)]),
    ("B 1", "Bahnhofsboulevard", "boulevard", 50, [(16870, 42972, 0), (17420, 42880, 0), (17875, 42804, 0)]),
    ("B 3", "Hafenallee", "boulevard", 44, [(17420, 42880, 0), (17625, 41640, 0)]),
    ("B 4", "Seeallee", "boulevard", 44, [(17420, 42880, 0), (16905, 41015, 0)]),
    ("B 5", "Querboulevard", "boulevard", 50, [(17420, 42880, 0), (18850, 43640, 0), (20150, 43830, 0), (20850, 43150, 0)]),
    ("B 6", "Klosterboulevard", "boulevard", 50, [(18930, 43200, 0), (19690, 43285, 0)]),
    ("B 7", "Ostboulevard", "boulevard", 44, [(20430, 42480, 0), (20850, 43150, 0), (21190, 43690, 0)]),
    ("B 8", "Südboulevard", "boulevard", 44, [(18440, 43192, 0), (18090, 44380, 0)]),
    ("B 9", "Südallee", "boulevard", 44, [(17420, 42880, 0), (17390, 44393, 0)]),
    ("B 10", "Ostallee", "boulevard", 44, [(20850, 43150, 0), (21330, 42270, 0), (20984, 41560, 0)]),
    ("S 1", "Stadtring West", "fahr", 16, [(16001, 44204, 0), (16420, 44330, 300), (16930, 44400, 500), (18100, 44380, 700), (18500, 44480, 400), (19240, 44420, 0)]),
    ("S 2", "Stadtring Ost", "fahr", 16, [(19240, 44420, 0), (20150, 44190, 700), (21050, 43820, 600), (21850, 42920, 500), (22439, 42554, 0)]),
    ("S 3", "Weststraße in der Stadt", "fahr", 12, [(16170, 44256, 0), (16230, 43500, 400), (15930, 42600, 400), (16080, 41900, 200), (16480, 41720, 200), (16746, 41067, 0)]),
    ("S 4", "Oststraße in der Stadt", "fahr", 12, [(22050, 42795, 0), (21830, 42250, 300), (21560, 41700, 300), (21084, 41322, 0)]),
]
# Viertel: Name, Art (Farbe), Einwohner je Hektar, Punkte darin. Die Grenzen ergeben sich aus Boulevards, Fahrstraßen, Gleisen, Fluss und Ufer
VIERTEL = [
    ("Altstadt", "alt", 57.8, [(18170, 42755), (18000, 42120), (17745, 41740), (17600, 42500), (17860, 43000), (18700, 43400), (19150, 43100), (19150, 43400), (19100, 42840)], "älter als der Rest: Fachwerk in den engen Gassen, gotische Steinhäuser an Dom und Marktplatz, Renaissancegiebel an der Einkaufsstraße, hohe schmale Steinhäuser wie in Edinburgh am Klosterboulevard; Kathedrale, Rathaus, Kreisverwaltung, Landgericht"),
    ("Hafenviertel", "belle", 59.5, [(17370, 41900), (17100, 41220)], "Belle Époque: helle Häuser mit Mansarddach und Balkonen, Kaufhäuser und Cafés am Fähranleger und am Stadion"),
    ("Kurviertel", "villa", 16.5, [(16300, 41250), (16700, 40920)], "Villen und Häuser im antiken Historismus, Kurhaus, Kurparks, römisches Bad, Wellnessbad, am Westrand der Campingplatz"),
    ("Bahnhofsviertel", "bahn", 71.0, [(16950, 42500)], "Gründerzeit: Stuckfassaden mit Läden im Erdgeschoss, Passagen, Büros, an der Grenze zum Kurviertel das Kurhotel"),
    ("Theaterviertel", "beaux", 68.2, [(17200, 43500)], "Beaux-Arts: Theater, Museen, römisches Amphitheater, Häuser aus hellem Stein"),
    ("Barockviertel", "barock", 55.6, [(18000, 43600)], "barocke Stadterweiterung vor der Altstadt: Ämter, Bürgerhäuser, Stadtpark"),
    ("Südviertel", "wohn", 87.9, [(18550, 43830)], "Art déco: Häuser um Höfe, Art-déco-Hotel, Jugendstilbad, dazu die ältere Markthalle"),
    ("Klosterviertel", "barock2", 17.5, [(19600, 43500), (19600, 42870), (19600, 43100)], "romanische Steinhäuser dicht am Kloster, weiter außen Rundbogenstil; Klosterkirche, Klostergarten und Klosterpark mit römischer Tempelruine"),
    ("Mühlenviertel", "werk", 13, [(19100, 44000), (20000, 44050)], "Jugendstil-Landhäuser mit großen Gärten und Wohnhöfe, am Bach alte Mühlen, am Klosterboulevard die Brauerei aus Backstein, am Fluss das E-Werk"),
    ("Ostviertel", "neogotik", 22.6, [(21050, 42500), (20600, 42300), (21500, 42900)], "am See Neugotik in rotem Backstein, außen Gartenstadt um 1910 mit Einfamilienhäusern und Wohnhöfen; Krankenhaus, Schulen, Schwimmbad, Bowling und Klettern am Stadtring"),
    ("Westviertel", "werk", 0, [(16350, 43000)], "hinter den Gleisen, reines Gewerbegebiet ohne Wohnungen: Industrie, Güterbahnhof, locker verteilte Märkte in heutiger Bauweise"),
    ("Westhang", "rand", .35, [(15500, 42500)], "Wald, Wiesen und Obst am Hang, vier Höfe, einzelne Landhäuser, Burgruine und Hangkapelle"),
    ("Südrand", "rand", .4, [(17500, 44600), (18800, 45000), (16700, 44600)], "Felder, drei Höfe und alte Bauernhäuser, Auwald am Fluss, Klärwerk in der Flur"),
    ("Ostrand", "rand", .31, [(21700, 43400), (22300, 42000), (21100, 40800)], "Wald vom Hang bis ans Wasser, am anderen Ufer Felder, Weiden, sieben Höfe und alte Bauernhäuser; Hauptfriedhof, römischer Gutshof, Badestrand"),
]
FARBE = dict(alt="#d9986a", belle="#e9b7ae", bahn="#dfa9b8", villa="#d5dca8", beaux="#e6cf9a", barock="#ecd98c", wohn="#dcc4b0", barock2="#cfd9a0", werk="#c3bcc6", neogotik="#cdb7d3", rand="#e3e6c8")
GRENZE_EW = 55000      # Ziel sind rund 50.000, auch 55.000 sind in Ordnung (Simon, 01.01.2027, 22:53: „55.000 sind auch okay“)
TUNNEL_L1 = ((20600, 42445), (16808, 41106))      # hier liegt die Uferstraße wieder auf der alten Höhe, dazwischen Rampe, Tunnel, Rampe
TUNNEL_L3 = (19336, 43465)      # hier beginnt die Rampe des Zubringers
SEEUFER = [("Uferpark", "#9cc46a", 0, 16900), ("Promenade", "#e2cfa4", 16900, 17540), ("Hafen mit Fähranleger", "#c98f5a", 17540, 17860), ("Altstadtkai", "#cfc6b8", 17860, 19333), ("Promenade am Kloster und Ostufer", "#e2cfa4", 19333, 20975)]      # Abschnitte nach x; danach folgt der Badestrand


def linie(e): return V.ausrunden(e) if any(q[2] for q in e) else V.gleich(np.vstack([V.gleich(np.array([a[:2], b[:2]], float))[:-1] for a, b in zip(e, e[1:])] + [np.array([e[-1][:2]], float)]))
def rechteck(m, l, b, r): r = np.asarray(r, float) / np.hypot(*r); s = np.array([-r[1], r[0]]); return np.array([m + r * l / 2 * i + s * b / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def kreis(m, r, n=48): w = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.asarray(m) + r * np.c_[np.cos(w), np.sin(w)]
def flaeche(p): x, y = np.asarray(p).T; return abs(x @ np.roll(y, -1) - y @ np.roll(x, -1)) / 2


def kirche(m, r, lang, breit, quer, quer_bei, chor=True):
    """Grundriss einer Basilika: Langhaus, Querhaus, runder Chor. r zeigt zum Chor."""
    r = np.asarray(r, float) / np.hypot(*r); s = np.array([-r[1], r[0]]); b = breit / 2; q = quer / 2; a = lang / 2; k = quer_bei; d = breit * .42
    p = [(-a, -b), (k - d, -b), (k - d, -q), (k + d, -q), (k + d, -b), (a - b, -b)] + [(a - b + b * np.cos(w), b * np.sin(w)) for w in np.linspace(-np.pi / 2, np.pi / 2, 9)[1:-1]] + [(a - b, b), (k + d, b), (k + d, q), (k - d, q), (k - d, b), (-a, b)]; return np.array([np.asarray(m) + r * i + s * j for i, j in p])


def absenken(w, hole, von, bis, decke=9.5, fluss=None, zende=None):
    """Legt eine Straße zwischen zwei Punkten so tief, dass oben ebenes Land bleibt, und führt sie mit 6 % wieder hoch. Ihre Linie bleibt."""
    p, z, gr = w["p"], w["z"].copy(), w["grund"]; t = V.strecke(p); bei = lambda q: int(np.hypot(*(p - q).T).argmin()); a, b = sorted((bei(von), bei(bis))); mitte = (t > t[a]) & ((t < t[b]) | (zende is not None)); st = .06; z[-1] = z[-1] if zende is None else zende
    soll = np.where(mitte, np.minimum(z, nd.minimum_filter1d(gr, 15) - decke), z); soll[-1] = z[-1]
    if fluss: c, e = sorted(map(bei, fluss)); soll[c:e + 1] = np.minimum(soll[c:e + 1], 609.5)
    d = np.abs(t[:, None] - t[None]) * st; fest = np.where(mitte, -1e9, z); fest[-1] = z[-1]; n = np.maximum((soll + d).min(1), (fest - d).max(1)); g = nd.gaussian_filter1d(n, 1.5); n = np.where(mitte, g, z); n[-1] = z[-1]; m = np.zeros(len(p), bool); i = np.flatnonzero((gr - n > 6.5) & mitte); m[i[0]:i[-1] + 1] = True
    w["z"] = n; w["bruecke"] = w["bruecke"] & ~mitte; w["tunnel"] = w["tunnel"] | m; w["steigung"] = float(np.abs(np.gradient(n) / V.S).max()); return i[0], i[-1], a, b, t


def altstadttunnel(alt, hole):
    """Die Uferstraße verschwindet kurz hinter dem Ostboulevard B 7 und kommt erst westlich der Seeallee B 4 wieder heraus (Simon, 01.01.2027). Der Zubringer L 3 taucht vor dem Klosterboulevard B 6 ab und trifft sie unter der Erde."""
    w = alt["uferstrasse"]; p = w["p"]; i, j, a, b, t = absenken(w, hole, *TUNNEL_L1, fluss=((18965, 42842), (18830, 42808))); q = alt["zubringer"]; x = int(np.hypot(*(p - q["p"][-1]).T).argmin()); i3, _, a3, _, t3 = absenken(q, hole, TUNNEL_L3, q["p"][-1], zende=float(w["z"][x]))
    return dict(p=p[i:j + 1], ast=np.vstack([q["p"][i3:], p[x:x + 1]]), laenge=float(t[j] - t[i]), ast_laenge=float(t3[-1] - t3[i3]), tiefste=float(w["z"].min()), west=p[j], ost=p[i], sued=q["p"][i3], knoten=p[x], knoten_z=float(w["z"][x]), rampen=[p[a:i + 1], p[j:b + 1], q["p"][a3:i3 + 1]])


def anlegen(g, k, orte, baeche, see):
    """Alles, was im Plan der Stadt steht, als Linien und Flächen mit Höhen."""
    import strassen as ST
    from karte import innen, duenn
    v = k["verkehr"]; alt = {w["id"]: w for w in v["wege"]}; ring = next(o[4] for o in orte if o[0] == "stadt"); rz = np.vstack([ring, ring[:1]]); h = np.where(g["wasser"], G.SEE, g["h"]); hole = lambda p: nd.map_coordinates(h, [p[:, 1] / G.DX, p[:, 0] / G.DX], order=1, mode="nearest"); tunnel = altstadttunnel(alt, hole)
    fluss = V.gleich(g["fluss"], 10); fluss = fluss[~innen(see, fluss[:, 0], fluss[:, 1])]; fb, bb = cKDTree(fluss), cKDTree(np.vstack([V.gleich(p, 10) for p in baeche]))
    # Gleise: die freigehaltene Achse, fast eben zwischen Südtor und Tunnelportal
    achse = v["achsen"][0]; t = V.strecke(achse); po = v["tunnel"]["portale"][0]; ip = int(np.hypot(*(achse - po["xy"]).T).argmin()); i0 = int(np.abs(achse[:, 1] - V.GRENZE_S).argmin()); z0 = float(alt["bahn4"]["z"][-1]); zb = np.interp(t, [t[i0], t[ip]], [z0, po["hoehe"]]); ib = int(np.hypot(*(achse - BAHNHOF).T).argmin()); gleise = []
    for i, a, b, art, nr in ((0, 0, ib - 14, "gleis4", 4), (1, ib + 14, ip, "gleis2", 2)):
        p, z, gr = achse[a:b + 1], zb[a:b + 1], hole(achse[a:b + 1]); gleise.append(dict(id=f"bahnstadt{nr}", art=art, name=f"Bahn in der Stadt, {nr} Gleise", breite=V.ART[art][1], p=p, z=z, grund=gr, bruecke=nd.binary_dilation((z - gr > 9) | (bb.query(p)[0] < 20), iterations=1), tunnel=np.zeros(len(p), bool), laenge=float(V.strecke(p)[-1]) / 1000, steigung=abs(po["hoehe"] - z0) / (t[ip] - t[i0])))
    r = achse[ib - 10] - achse[ib + 10]; r /= np.hypot(*r); q = np.array([r[1], -r[0]]); q *= np.sign(q @ (STERN - BAHNHOF)); m = achse[ib]; zs = float(zb[ib]); P = lambda a, b: m + r * a + q * b      # r nach Süden, q zur Stadt
    bahnhof = dict(mitte=m, hoehe=zs, r=r, q=q, gleise=[np.array([P(215, o * (.55 if abs(o) > 20 else 1)), P(150, o), P(-150, o), P(-215, o * (.2 if abs(o) > 20 else .3))]) for o in (-27.4, -12.6, -7.4, 7.4, 12.6, 27.4)], steige=[rechteck(P(0, o), 400, 9.5, r) for o in (-20, 0, 20)], halle=rechteck(P(0, 0), 190, 66, r), gebaeude=rechteck(P(0, 50), 150, 30, r), gelaende=rechteck(P(0, 0), 430, 72, r), platz=rechteck(P(0, 125), 190, 116, r))
    # Uferpromenade: 15 m hinter der Uferlinie, von Grenze zu Grenze
    u = V.gleich(see, 10); u = u[:-1]; i, j = [int(np.hypot(*(u - e).T).argmin()) for e in ((15900, 40180), (20920, 40560))]; a, b = (np.roll(u, -i, 0)[:(j - i) % len(u) + 1], np.roll(u[::-1], -(len(u) - 1 - i), 0)[:(i - j) % len(u) + 1]); u = min((a, b), key=len); u = np.c_[nd.gaussian_filter1d(u[:, 0], 5, mode="nearest"), nd.gaussian_filter1d(u[:, 1], 5, mode="nearest")]; e = np.gradient(u, axis=0); e = np.c_[-e[:, 1], e[:, 0]] / np.hypot(*e.T)[:, None]; e *= 1 if (~innen(see, *(u + e * 60).T)).mean() > .5 else -1; prom = V.gleich(u + e * 22); ufer = []
    strand = np.flatnonzero((prom[:, 0] > 20000) & (prom[:, 1] < 41330)); ende = strand[0]
    for name, farbe, x0, x1 in SEEUFER: s = np.flatnonzero((prom[:, 0] >= x0) & (prom[:, 0] < x1) & (np.arange(len(prom)) <= ende)); ufer.append(dict(name=name, farbe=farbe, p=prom[s[0]:s[-1] + 2]))
    ufer.append(dict(name="Badestrand und Naturufer", farbe="#eadfa0", p=prom[ende:]))
    an = v["anleger"]["stadt"]; f = next(f for f in v["faehren"] if f["id"] == "faehre-stadt")["p"]; d = f[3] - f[0]; d /= np.hypot(*d); s = np.array([-d[1], d[0]]); hafen = dict(platz=rechteck(an - d * 75, 90, 200, d), stege=[rechteck(an + d * 42 + s * o, 110, 9, d) for o in (-38, 38)], kai=rechteck(an - d * 8, 16, 130, d), haus=rechteck(an - d * 52, 22, 64, d))
    # Straßen und Boulevards mit Höhenplan
    wege = []
    for nr, name, art, br, e in [("B 11", "Uferpromenade", "ufer", 18, None)] + sorted(WEGE, key=lambda q: q[2] == "boulevard"):
        p = prom if e is None else linie(e)
        for en in (0, -1) if art == "boulevard" else ():      # Enden genau auf den Nachbarn setzen
            for w in wege:
                dd = np.hypot(*(w["p"] - p[en]).T)
                if 1 < dd.min() < 60: p = V.gleich(np.vstack([w["p"][dd.argmin()], p[1:]] if en == 0 else [p[:-1], w["p"][dd.argmin()]])); break
        gr = hole(p); steil = ART[art][2]; fest, ueber, unter = [], [], []
        if art == "fahr":
            for en in (0, len(p) - 1):
                for w in list(alt.values()) + k["strassen"]["strassen"] + [w for w in wege if w["art"] == "fahr"]:
                    dd = np.hypot(*(w["p"] - p[en]).T)
                    if dd.min() < 25: fest.append((en, float(w["z"][dd.argmin()]))); break
        for w in gleise:
            for i in ST._kreuzung(p, w["p"])[0]: unter.append((i, float(w["z"][np.hypot(*(w["p"] - p[i]).T).argmin()]) - 5.8))
        df, db = fb.query(p)[0], bb.query(p)[0]; ueber = [(int(i), G.SEE + (3.6 if art != "ufer" else 3)) for i in np.flatnonzero(df < 34)]; z = ST._plan(p, gr, steil * .9, fest, ueber); tt = V.strecke(p)
        for i, hh in unter: z = np.minimum(z, hh + np.maximum(np.abs(tt - tt[i]) - 22, 0) * steil)
        wege.append(dict(nr=nr, name=name, art=art, breite=br, p=p, z=z, grund=gr, bruecke=(df < 42) | (db < 12 + br / 8) | (z - gr > 7), tunnel=np.zeros(len(p), bool), unter=[p[i] for i, _ in unter], laenge=float(tt[-1]) / 1000, steigung=float(np.abs(np.diff(z) / np.hypot(*np.diff(p, axis=0).T)).max())))
    # Plätze und die großen Bauplätze
    nach = lambda a, b: np.asarray(b, float) - a; achs = nach(BAHNHOF, DOM); da = achs / np.hypot(*achs); dom = lambda u, v: DOM + da * u + np.array([-da[1], da[0]]) * v; kl = nach((18930, 43200), (19690, 43285))
    plaetze = [dict(name="Bahnhofsplatz", p=bahnhof["platz"]), dict(name="Sternplatz", p=kreis(STERN, 95)), dict(name="Ostplatz", p=kreis(OST, 75)), dict(name="Domplatz", p=rechteck(dom(-15, -5), 240, 170, achs)), dict(name="Klosterplatz", p=rechteck((19715, 43288), 110, 150, kl)), dict(name="Südplatz", p=kreis((18440, 43195), 60)), dict(name="Mühlenplatz", p=kreis((20150, 43830), 60)), dict(name="Hafenplatz", p=hafen["platz"])]
    e = kl / np.hypot(*kl); n = np.array([-e[1], e[0]]); Q = lambda a, b: np.array((19770, 43294)) + e * a + n * b
    kloster = dict(kirche=kirche(Q(75, 0), e, 118, 30, 52, 22), klausur=rechteck(Q(62, 62), 84, 84, e), kreuzgang=rechteck(Q(62, 62), 42, 42, e), hof=rechteck(Q(70, 170), 170, 110, e), garten=rechteck(Q(235, 95), 150, 190, e), park=V.gleich(np.array([Q(-20, -40), (19780, 43010), (20110, 42960), (20330, 42960), (20560, 43060), (20610, 43220), (20430, 43450), (20160, 43620), Q(150, 260), Q(-20, 240), Q(-20, -40)]), 15)); pk = kloster["park"]; kloster["park"] = np.c_[nd.gaussian_filter1d(pk[:-1, 0], 4, mode="wrap"), nd.gaussian_filter1d(pk[:-1, 1], 4, mode="wrap")]
    kathedrale = dict(grund=rechteck(dom(8, 0), 190, 130, achs), kirche=kirche(dom(8, 0), achs, 138, 44, 78, 18))
    aus = dict(wege=wege, gleise=gleise, bahnhof=bahnhof, tunnel=tunnel, ufer=ufer, hafen=hafen, plaetze=plaetze, kloster=kloster, kathedrale=kathedrale, ring=ring, fluss=fluss, see=see, baeche=baeche); aus["viertel"] = viertel(aus, alt); aus["hoehe"] = hole; aus["bau"] = BP.anlegen(aus); aus["bau"]["gruen"] = BP.gruenanlagen(aus); fehler = BP.pruefen(aus, k); assert not fehler, ("Bauplätze im Weg", fehler); aus["gassen"] = GA.anlegen(aus, k); fehler = [f for e in aus["gassen"].values() for f in GA.pruefen(aus, k, e)]; assert not fehler, ("Gassen", fehler); aus["rand"] = RA.anlegen(aus, k); fehler = RA.pruefen(aus, aus["rand"]); assert not fehler, ("Stadtrand", fehler); return aus


def viertel(s, alt, m=5):
    """Teilt die Stadtfläche an Straßen, Gleisen und Fluss in Stücke und gibt jedem Stück das Viertel seines Punkts."""
    from karte import innen, duenn
    x0, y0, b, h = FENSTER; x, y = np.arange(x0, x0 + b, m), np.arange(y0, y0 + h, m); X, Y = np.meshgrid(x, y); rz = np.vstack([s["ring"], s["ring"][:1]]); drin = innen(rz, X, Y) ; wand = np.zeros(X.shape, bool); su = V.gleich(s["see"], 10)
    enden = [np.array([e, su[i] + (su[i] - e) * .3]) for w in s["wege"] if w["art"] == "boulevard" for e in (w["p"][0], w["p"][-1]) for i in [np.hypot(*(su - e).T).argmin()] if np.hypot(*(su[i] - e)) < 260]      # Boulevards, die am See enden, trennen bis ins Wasser
    for p in [w["p"] for w in s["wege"] if w["art"] != "ufer"] + [w["p"] for w in s["gleise"]] + [s["bahnhof"]["mitte"] + s["bahnhof"]["r"] * np.linspace(-220, 220, 200)[:, None], np.array([s["bahnhof"]["mitte"], next(w["p"][0] for w in s["wege"] if w["nr"] == "B 1")]), alt["bahn2"]["p"], np.array([alt["bahn2"]["p"][0], s["gleise"][1]["p"][-1]]), s["fluss"], alt["uferstrasse"]["p"], alt["bergstrasse"]["p"], alt["zubringer"]["p"], np.array([alt["zubringer"]["p"][-1], su[np.hypot(*(su - alt["zubringer"]["p"][-1]).T).argmin()] - (0, 60)])] + enden: q = V.gleich(p, 3); i, j = np.round((q[:, 1] - y0) / m).astype(int), np.round((q[:, 0] - x0) / m).astype(int); ok = (i >= 0) & (j >= 0) & (i < len(y)) & (j < len(x)); wand[i[ok], j[ok]] = True
    l, n = nd.label(drin & ~wand); zu = np.full(n + 1, -1)
    for v, (*_, punkte, _) in enumerate(VIERTEL):
        for a, c in punkte: e = l[int((c - y0) / m), int((a - x0) / m)]; assert e, ("Punkt liegt auf einer Grenze", VIERTEL[v][0], a, c); assert zu[e] in (-1, v), ("Stück doppelt vergeben", VIERTEL[v][0], VIERTEL[zu[e]][0], a, c); zu[e] = v
    gr = np.bincount(l.ravel(), minlength=n + 1); offen = [(int(gr[e] * m * m / 1e4), *np.round(nd.center_of_mass(l == e)[::-1] * np.array(m) + (x0, y0)).astype(int)) for e in range(1, n + 1) if zu[e] < 0 and gr[e] * m * m > 2e4]; assert not offen, ("Stücke ohne Viertel", offen)
    kl = zu[l]; kl[0 == l] = -1; i = nd.distance_transform_edt((kl < 0), return_distances=False, return_indices=True); voll = np.where(drin, kl[tuple(i)], -1); aus = []
    for v, (name, art, dichte, _, text) in enumerate(VIERTEL):
        f = np.pad((voll == v).astype(float), 1); ringe = [duenn(r, 2.5) for r in contour_generator(np.arange(x0 - m, x0 + b + m, m)[:f.shape[1]], np.arange(y0 - m, y0 + h + m, m)[:f.shape[0]], nd.gaussian_filter(f, .8)).lines(.5)]; ha = float((voll == v).sum()) * m * m / 1e4; d = nd.distance_transform_edt(np.pad(nd.binary_fill_holes(voll == v), 1))[1:-1, 1:-1]; c = np.unravel_index(d.argmax(), d.shape); aus.append(dict(name=name, art=art, farbe=FARBE[art], text=text, ringe=[r for r in ringe if flaeche(r) > 400], ha=ha, ew=int(round(ha * dichte / 100) * 100), dichte=dichte, mitte=(float(x[c[1]]), float(y[c[0]]))))
    assert sum(v["ew"] for v in aus) <= GRENZE_EW, sum(v["ew"] for v in aus)
    return aus


# ---- Karten ----
def ko(v, n=1): return f"{v:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
def _pf(p, zu=False, tol=.3):
    """Pfad auf den Dezimeter genau."""
    from karte import duenn
    q = np.round(duenn(np.asarray(p, float), tol), 1); return "M" + "L".join(f"{a:g},{b:g}" for a, b in q) + ("z" if zu else "")


def _baeume(w, s):
    """Baumreihen eines Boulevards: Abstände von der Mitte. Auf Brücken, Plätzen und Kreuzungen stehen keine Bäume."""
    return [o * i for o in ((w["breite"] / 2 - 4.5, w["breite"] / 2 - 13) if w["art"] == "boulevard" else (5.5,)) for i in (-1, 1)]


def baumpunkte(k, schritt=12):
    """Alle Alleebäume als Punkte."""
    from karte import innen
    s = k["stadt"]; alt = {w["id"]: w for w in k["verkehr"]["wege"]}; aus = []; achsen = [(w["nr"], w["breite"], w["p"]) for w in s["wege"]] + [(q, alt[q]["breite"], z) for q in ("uferstrasse", "zubringer", "bergstrasse") for z in V._zuege(alt[q], ~alt[q]["tunnel"])] + [("gleise", 90, w["p"]) for w in s["gleise"]]; baum = [(n, b, cKDTree(V.gleich(p, 6))) for n, b, p in achsen] + [(e["name"], 2 * max(w["b"] for w in l), cKDTree(np.vstack([V.gleich(w["netz"], 3) for w in l]))) for e in s["gassen"].values() for l in ([w for w in e["wege"] if w["art"] == "haupt"], [w for w in e["wege"] if w["art"] != "haupt"])]
    for w in s["wege"]:
        if w["art"] == "fahr": continue
        q = V.gleich(w["p"], schritt); frei = np.interp(V.strecke(q), V.strecke(w["p"]), w["bruecke"].astype(float)) < .05
        for o in _baeume(w, s):
            p = V._neben(q, o); m = frei & np.r_[False, np.hypot(*np.diff(p, axis=0).T) > 5]
            for n, b, t in baum:
                if n != w["nr"]: m &= t.query(p)[0] > (b / 4 + 2 if n in s["gassen"] else b / 2 + 5)
            for c in s["plaetze"]: m &= ~innen(np.vstack([c["p"], c["p"][:1]]), p[:, 0], p[:, 1])
            for c in s["bau"]["plaetze"]: m &= ~innen(np.vstack([c["grund"], c["grund"][:1]]), p[:, 0], p[:, 1])
            aus.append(p[m])
    return np.vstack(aus + [s["bau"]["gruen"]["baum"]] + [e["gruen"]["baum"] for e in s["gassen"].values()])


def wahr(k, viertel=True, feld=None):
    """Die Stadt in wahrer Größe: Viertel, Plätze, Straßen, Gleise, Bahnhof, Ufer, Kathedrale und Kloster."""
    s = k["stadt"]; o = ['<g id="stadt" stroke-linejoin="round">']; w = o.append
    if viertel:
        w('<g id="stadtviertel" stroke="#fffdf6" stroke-width="10">')
        for v in s["viertel"]: w(f'<!-- {v["name"]}, {ko(v["ha"], 0)} ha, rund {ko(v["ew"], 0)} Einwohner geplant: {v["text"]} (Entwurf) --><path fill="{v["farbe"]}" fill-rule="evenodd" d="{"".join(_pf(r, True, 2) for r in v["ringe"])}"/>')
        w("</g>"); w(RA.wahr(s, _pf))
    w('<g id="stadtgewaesser" fill="none" stroke="#2f6b9e" stroke-linecap="round">'); w(f'<path stroke-width="60" d="{_pf(s["fluss"][(s["fluss"][:, 1] < 45600)], tol=2)}"/>')
    for p in s["baeche"][:-1]:
        if ((p[:, 0] > 14800) & (p[:, 0] < 23000) & (p[:, 1] > 40300) & (p[:, 1] < 45500)).any(): w(f'<path stroke-width="14" d="{_pf(p, tol=2)}"/>')
    w('</g>\n<g id="seeufer" fill="none">')
    for u in s["ufer"]: w(f'<!-- Seeufer: {u["name"]}, {ko(V.strecke(u["p"])[-1], 0)} m --><path d="{_pf(u["p"])}" stroke="{u["farbe"]}" stroke-width="44"/>')
    w("</g>"); c = s["kloster"]; w(f'<!-- Klosterpark, {ko(flaeche(c["park"]) / 1e4)} ha --><path id="klosterpark" fill="#8dbb6b" d="{_pf(c["park"], True)}"/><!-- Klostergarten, {ko(flaeche(c["garten"]) / 1e4)} ha --><path fill="#b9d58a" stroke="#6b5a44" stroke-width="3" d="{_pf(c["garten"], True)}"/>')
    n = lambda p, i, j, l=c["garten"]: l[0] + (l[1] - l[0]) * i + (l[3] - l[0]) * j
    w(f'<path stroke="#f3ead2" stroke-width="5" d="' + "".join(_pf(np.array([n(0, a, 0), n(0, a, 1)])) for a in (.25, .5, .75)) + "".join(_pf(np.array([n(0, 0, a), n(0, 1, a)])) for a in (.25, .5, .75)) + '"/>')
    w(GA.wahr(s, _pf)); w('<g id="boulevards" fill="none">')
    for q in sorted(s["wege"], key=lambda q: ["ufer", "fahr", "boulevard"].index(q["art"])):
        d = _pf(q["p"]); b = q["breite"]; kopf = f'<!-- {q["nr"]} {q["name"]}, {b} m breit, {ko(q["laenge"])} km, Steigung bis {ko(q["steigung"] * 100)} % (Entwurf) -->'; br = "".join(_pf(z) for z in V._zuege(q, q["bruecke"])); rand = f'<path d="{br}" stroke="#3a3a3a" stroke-width="{b + 5}"/>' if br else ""
        if q["art"] == "fahr": w(f'{kopf}{rand}<path d="{d}" stroke="#b9b2a6" stroke-width="{b}"/><path d="{d}" stroke="#55585c" stroke-width="7"/><path d="{d}" stroke="#fff" stroke-width=".3" stroke-dasharray="4 8"/>')
        elif q["art"] == "ufer": w(f'{kopf}{rand}<path d="{d}" stroke="#f3e6c8" stroke-width="{b}"/>')
        else: w(f'{kopf}{rand}<path d="{d}" stroke="#e9dcc0" stroke-width="{b}"/><path d="{d}" stroke="#a9c487" stroke-width="{b - 7}"/><path d="{d}" stroke="#f3e6c8" stroke-width="{b - 14}"/>')
    w("</g>"); w(BP.wahr(s, _pf))
    w('<g id="plaetze" fill="#f3e6c8" stroke="#a08a62" stroke-width="2">')
    for p in s["plaetze"]: w(f'<!-- {p["name"]}, {ko(flaeche(p["p"]) / 1e4)} ha --><path d="{_pf(p["p"], True)}"/>')
    w('</g>\n<g id="stadtbahn" fill="none">')
    for q in s["gleise"]:
        d = _pf(q["p"]); br = "".join(_pf(z) for z in V._zuege(q, q["bruecke"])); a = 4 if q["art"] == "gleis4" else 2; w(f'<!-- {q["name"]}, {ko(q["laenge"])} km, Brücken und Viadukt {ko(q["bruecke"].sum() * V.S / 1000)} km (Entwurf) --><path d="{br}" stroke="#3a3a3a" stroke-width="{q["breite"] + 6}"/><path d="{d}" stroke="#6b665f" stroke-width="{q["breite"]}"/>' + "".join(f'<path d="{_pf(V._neben(q["p"], (i - (a - 1) / 2) * 4.5))}" stroke="#f0ece4" stroke-width="1.5"/>' for i in range(a)))
    b = s["bahnhof"]; w(f'</g>\n<!-- Durchgangsbahnhof: 6 Gleise, 3 Inselbahnsteige von 400 m, Gleise auf {ko(b["hoehe"], 0)} m (Entwurf) -->\n<g id="bahnhof"><path fill="#6b665f" d="{_pf(b["gelaende"], True)}"/>' + "".join(f'<path d="{_pf(q)}" fill="none" stroke="#f0ece4" stroke-width="1.5"/>' for q in b["gleise"]) + "".join(f'<!-- Bahnsteig --><path fill="#d9cfb8" d="{_pf(q, True)}"/>' for q in b["steige"]) + f'<!-- Bahnsteighalle, 190 x 66 m --><path fill="#8fb0bd" fill-opacity=".55" stroke="#3a3a3a" stroke-width="3" d="{_pf(b["halle"], True)}"/><!-- Empfangsgebäude, Bauplatz 150 x 30 m --><path fill="#a8483f" stroke="#3a2a22" stroke-width="3" d="{_pf(b["gebaeude"], True)}"/></g>')
    h = s["hafen"]; w(f'<!-- Fähranleger: Kai, zwei Stege von 110 m, Platz für das Abfertigungshaus -->\n<g id="faehranleger"><path fill="#b9b2a6" d="{_pf(h["kai"], True)}"/>' + "".join(f'<path fill="#8a6b47" d="{_pf(q, True)}"/>' for q in h["stege"]) + f'<path fill="#a8483f" stroke="#3a2a22" stroke-width="3" d="{_pf(h["haus"], True)}"/></g>')
    d = s["kathedrale"]; w(f'<!-- Gotische Kathedrale: Bauplatz 190 x 130 m, möglicher Grundriss 138 x 78 m --><path id="bauplatz-kathedrale" fill="none" stroke="#7a1f2b" stroke-width="3" stroke-dasharray="14 8" d="{_pf(d["grund"], True)}"/><path fill="#7a1f2b" d="{_pf(d["kirche"], True, .05)}"/>')
    w(f'<!-- Romanische Klosterkirche, möglicher Grundriss 118 x 52 m --><path fill="#7a1f2b" d="{_pf(c["kirche"], True, .05)}"/><!-- Klausur mit Kreuzgang --><path fill="#b0705a" fill-rule="evenodd" stroke="#3a2a22" stroke-width="2" d="{_pf(c["klausur"], True)}{_pf(c["kreuzgang"], True)}"/><!-- Wirtschaftshof des Klosters --><path fill="#d8b690" stroke="#3a2a22" stroke-width="2" d="{_pf(c["hof"], True)}"/>')
    b = baumpunkte(k).round().astype(int); b = b if feld is None else b[(b > feld[:2]).all(1) & (b < feld[2:]).all(1)]; w(f'<!-- {ko(len(b), 0)} Bäume an Alleen und in Parks --><path id="alleebaeume" fill="none" stroke="#4f7a3a" stroke-width="7" stroke-linecap="round" d="{"".join(f"M{x},{y}h.1" for x, y in b)}"/>'); w("</g>"); return "\n".join(o)


def zeichen(k):
    """Die Straßen der Stadt als breite Zeichen für die Karten des ganzen Blatts."""
    from karte import pfad, duenn
    o = ['<g id="stadtstrassen" fill="none" stroke-linejoin="round" stroke-linecap="round">']
    for w in sorted(k["stadt"]["wege"], key=lambda w: w["art"] != "ufer"): _, _, _, f, b = ART[w["art"]]; d = pfad(duenn(w["p"], 2)); o.append(f'<!-- {w["nr"]} {w["name"]} --><path d="{d}" stroke="#fffdf6" stroke-width="{b + 30}"/><path d="{d}" stroke="{f}" stroke-width="{b}"/>')
    for w in k["stadt"]["gleise"]: d = pfad(duenn(w["p"], 2)); b = V.ART[w["art"]][4]; o.append(f'<!-- {w["name"]} --><path d="{d}" stroke="#fffdf6" stroke-width="{b + 45}" stroke-linecap="butt"/><path d="{d}" stroke="#222" stroke-width="{b}" stroke-linecap="butt"/><path d="{d}" stroke="#fff" stroke-width="{b * .5:.0f}" stroke-dasharray="220 220" stroke-linecap="butt"/>')
    x, y = k["stadt"]["bahnhof"]["mitte"]; o.append(f'</g>\n<!-- Durchgangsbahnhof --><rect x="{x - 210:.0f}" y="{y - 210:.0f}" width="420" height="420" rx="60" fill="#fff" stroke="#222" stroke-width="45"/><text x="{x:.0f}" y="{y + 115:.0f}" font-size="330" font-weight="700" text-anchor="middle">H</text>'); return "\n".join(o)


def plan(g, k, orte):
    """Stadtplan, 1 Einheit = 1 m, in den Koordinaten der großen Karte."""
    from contourpy import LineType
    from karte import duenn, pfad, flaeche as fl
    s = k["stadt"]; x0, y0, b, h = FENSTER; fuss = 1750 + 1800; o = []; w = o.append; alt = {q["id"]: q for q in k["verkehr"]["wege"]}
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {b} {h + fuss}" width="{b}" height="{h + fuss}" font-family="Helvetica,Arial,sans-serif" fill="#1a1a1a">\n<!-- Karte Bergsee · Stadtplan (Entwurf). 1 Einheit = 1 m, Norden oben, gleiche Koordinaten wie auf der großen Karte. Erzeugt von stadt.py. -->\n<rect x="{x0}" y="{y0}" width="{b}" height="{h + fuss}" fill="#f4f1ea"/>\n<clipPath id="blatt"><rect x="{x0}" y="{y0}" width="{b}" height="{h}"/></clipPath>\n<g clip-path="url(#blatt)"><rect x="{x0}" y="{y0}" width="{b}" height="{h}" fill="#dfe5cd"/>')
    w(f'<!-- See --><path fill="#6fa6cf" stroke="#1d4668" stroke-width="5" d="{_pf(s["see"], True, 1)}"/>'); teil = wahr(k); ende = teil.index('<g id="stadtgewaesser"'); w(teil[:ende] + "</g>"); gg = contour_generator(np.arange(g["h"].shape[1]) * G.DX, np.arange(g["h"].shape[0]) * G.DX, np.where(g["wasser"], G.SEE, nd.gaussian_filter(g["h"], .6)), line_type=LineType.Separate); w('<g id="hoehenlinien" fill="none" stroke="#7a5a3a">')
    for z in range(625, 1000, 5):
        d = "".join(pfad(duenn(r, 2)) for r in gg.lines(z) if (r[:, 0] > x0 - 300).any() and ((r[:, 0] > x0) & (r[:, 0] < x0 + b) & (r[:, 1] > y0) & (r[:, 1] < y0 + h)).any()); d and w(f'<!-- Höhenlinie {z} m --><path stroke-width="{4 if z % 25 == 0 else 1.6}" stroke-opacity=".4" d="{d}"/>')
    w('</g>\n<g id="strassen-von-aussen" fill="none" stroke-linejoin="round">')
    for q in k["strassen"]["strassen"]: 
        if np.hypot(*(q["p"] - (18700, 42800)).T).min() < 5200: w(f'<!-- {q["nr"]} {q["name"]} --><path d="{_pf(q["p"])}" stroke="#55585c" stroke-width="{q["breite"]}"/>')
    for i in ("autobahn", "zubringer", "bergstrasse", "uferstrasse", "bahn4"):
        q = alt[i]; n = "#6b665f" if i == "bahn4" else "#55585c"; w(f'<!-- {q["name"]} --><path d="{"".join(_pf(z) for z in V._zuege(q, ~q["tunnel"]))}" stroke="{n}" stroke-width="{q["breite"]}"/><path d="{"".join(_pf(z) for z in V._zuege(q, ~q["tunnel"]))}" stroke="#e8a11c" stroke-width="{3 if i != "bahn4" else 0}"/>')
    w("</g>"); w('<g stroke-linejoin="round">' + teil[ende:]); t = s["tunnel"]; w(f'<!-- Altstadttunnel der Uferstraße, {ko(t["laenge"] / 1000)} km, tiefste Stelle {ko(t["tiefste"], 0)} m (Entwurf) --><path id="altstadttunnel" fill="none" stroke="#3b4a63" stroke-width="21" stroke-opacity=".75" stroke-dasharray="40 26" d="{_pf(t["p"])}{_pf(t["ast"])}"/>' + "".join(f'<!-- Rampe, offen im Einschnitt --><path fill="none" stroke="#3b4a63" stroke-width="27" d="{_pf(r)}"/><path fill="none" stroke="#9aa3b0" stroke-width="17" d="{_pf(r)}"/>' for r in t["rampen"]))
    for r in k["verkehr"]["tunnel"]["roehren"]: w(f'<path fill="none" stroke="#3a3a3a" stroke-width="8" stroke-dasharray="24 14" d="{_pf(r)}"/>')
    f = next(f for f in k["verkehr"]["faehren"] if f["id"] == "faehre-stadt")["p"]; w(f'<!-- Fähre zur Insel --><path fill="none" stroke="#fff" stroke-width="14" stroke-dasharray="60 40" d="{_pf(f[3:])}"/>'); ring = np.vstack([orte[0][3]]); w(f'<!-- Landgrenze der Stadt --><path fill="none" stroke="#8a1216" stroke-width="18" stroke-dasharray="110 45 18 45" d="{_pf(ring)}"/>')
    w('<g id="schrift" paint-order="stroke" stroke="#fffdf6" stroke-linejoin="round" text-anchor="middle">'); T = lambda x, y, t, gr, mehr="": w(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{gr}" stroke-width="{gr * .2:.0f}" {mehr}>{t}</text>')
    ort = {"Altstadt": (18570, 43315), "Barockviertel": (17770, 43805), "Klosterviertel": (19780, 43640), "Hafenviertel": (17290, 41490), "Bahnhofsviertel": (16860, 42350), "Kurviertel": (15980, 41340), "Westviertel": (16450, 44025), "Mühlenviertel": (20250, 44000), "Ostviertel": (21590, 42310), "Theaterviertel": (17175, 44060), "Südviertel": (18400, 44270), "Südrand": (17900, 44810), "Westhang": (15560, 42100)}
    for v in s["viertel"]: x, y = ort.get(v["name"], v["mitte"]); T(x, y, v["name"], 112, 'font-weight="700"'); T(x, y + 84, f'{ko(v["ha"], 0)} ha · ' + (f'{ko(v["ew"], 0)} Einw.' if v["ew"] else "Gewerbe"), 66)
    for x, y, t, gr in ((18190, 42640, "Kathedrale", 62), (19960, 43235, "Kloster", 72), (20230, 43120, "Klosterpark", 62), (16590, 42840, "Bahnhof", 74), (17870, 41540, "Fähranleger", 66), (16060, 40420, "Uferpark", 60), (21090, 40690, "Badestrand", 60), (17420, 42898, "Sternplatz", 46)): T(x, y, t, gr, 'font-weight="700" fill="#5a1620"')
    for q in s["wege"]:
        if q["nr"] == "B 11": x, y = q["p"][int(len(q["p"]) * .74)]
        else: x, y = q["p"][int(len(q["p"]) * {"B 2": .42, "B 5": .5, "B 1": .25, "B 9": .6, "S 1": .42, "B 10": .3, "B 4": .38, "B 3": .45}.get(q["nr"], .5))]
        bb = 62 + 24 * len(q["nr"]); w(f'<!-- {q["nr"]} --><rect x="{x - bb / 2:.0f}" y="{y - 42:.0f}" width="{bb}" height="84" rx="14" fill="{ART[q["art"]][3]}" stroke="#fff" stroke-width="8"/><text x="{x:.0f}" y="{y + 23:.0f}" font-size="66" font-weight="700" fill="#fff" stroke="none">{q["nr"]}</text>')
    for n, x, y, f in (("L 1", 16560, 40975, "#c98a10"), ("L 1", 20800, 42095, "#c98a10"), ("L 2", 21470, 40640, "#8a5a2b"), ("L 3", 19190, 44640, "#c98a10"), ("L 4", 15560, 44370, "#c9652b"), ("L 12", 22500, 42900, "#c9652b"), ("A 1", 18950, 45640, "#c8342b")): bb = 62 + 24 * len(n); w(f'<!-- {n} --><rect x="{x - bb / 2:.0f}" y="{y - 42}" width="{bb}" height="84" rx="14" fill="{f}" stroke="#fff" stroke-width="8"/><text x="{x}" y="{y + 23}" font-size="66" font-weight="700" fill="#fff" stroke="none">{n}</text>')
    w(RA.schrift(s)); w(BP.nummern(s)); T(19350, 41000, "See", 260, 'font-style="italic" fill="#fff" style="stroke:none"'); w("</g></g>"); w(f'<rect x="{x0 + 8}" y="{y0 + 8}" width="{b - 16}" height="{h - 16}" fill="none" stroke="#2a2622" stroke-width="16"/>')
    y = y0 + h + 260; X = x0 + 200; ew = sum(v["ew"] for v in s["viertel"]); w(f'<g id="zeichenerklaerung"><text x="{X}" y="{y}" font-size="230" font-weight="700">Stadtplan</text><text x="{X}" y="{y + 140}" font-size="96">Karte Bergsee, Entwurf. Geplant sind rund {ko(ew, 0)} Einwohner. Namen sind Arbeitsnamen.</text>')
    w("".join(f'<rect x="{b + x0 - 1750 + i * 250}" y="{y - 60}" width="250" height="40" fill="{"#2a2622" if i % 2 == 0 else "#fff"}" stroke="#2a2622" stroke-width="5"/>' for i in range(4)) + "".join(f'<text x="{b + x0 - 1750 + i * 500}" y="{y + 70}" font-size="86" text-anchor="middle">{i * 500 if i else 0}{" m" if i == 2 else ""}</text>' for i in range(3)) + f'<path d="M{x0 + b - 330},{y + 60}l-80,50l80,-290l80,290z" fill="#2a2622"/><text x="{x0 + b - 330}" y="{y - 195}" font-size="110" font-weight="700" text-anchor="middle">N</text>')
    li = lambda *a: "".join(f'<path d="M0,0h260" stroke="{f}" stroke-width="{d}"{m}/>' for f, d, m in a); mu = [(li(("#e9dcc0", 50, ""), ("#a9c487", 43, ""), ("#f3e6c8", 36, "")) + "".join(f'<circle cx="{i}" cy="{j}" r="4" fill="#4f7a3a"/>' for i in range(10, 260, 24) for j in (-20, 20)), "Boulevard ohne Autos (B)"), (li(("#b9b2a6", 24, ""), ("#55585c", 12, "")), "Stadtstraße für Autos (S)"), (li(("#55585c", 24, ""), ("#e8a11c", 5, "")), "Landstraße, Zubringer (L)"), (li(("#3b4a63", 24, ' stroke-dasharray="40 26"')), "Altstadttunnel"), (li(("#6b665f", 26, ""), ("#f0ece4", 3, "")), "Bahn, schwarzer Rand: Viadukt"), (li((GA.BLOCK, 60, ""), (GA.STRASSE, 16, "")), "Straßen, Gassen, Blöcke"), (li(("#8dbb6b", 60, "")), "Park"), (li(("#f3e6c8", 60, "")), "Platz"), (li(("#7a1f2b", 60, "")), "Kathedrale, Klosterkirche"), (li(("#a8483f", 60, "")), "Bahnhof, Fährhaus")] + [(li((u["farbe"], 44, "")), u["name"]) for u in s["ufer"]] + [(li((RA.KARTE["wald"], 60, "")), "Wald im Stadtrand"), (li((RA.KARTE["weizen"], 60, ""), ("#a89468", 7, ""), ("#f6ecd0", 4, "")), "Äcker mit Feldweg"), (li((RA.KARTE["heu"], 60, "")), "Wiesen und Weiden"), (li((RA.KARTE["obst"], 60, "")), "Obstwiesen"), (li(("#d8cdb6", 60, ""), ("#a8543c", 24, "")), "Höfe R 1 bis R 14")]
    for i, (m, t) in enumerate(mu): a, c = X + i // 7 * 2850, y + 330 + i % 7 * 156; w(f'<g transform="translate({a} {c})">{m}</g><text x="{a + 330}" y="{c + 32}" font-size="98">{t}</text>')
    w(BP.liste(s, X, y + 1450)[0]); w("</g>\n</svg>"); return "\n".join(o)


# ---- Daten, Zahlen ----
def daten(k):
    """Straßen und Gleise der Stadt für die 3D-Ansicht, im selben Format wie verkehr.daten()."""
    s = k["stadt"]; f = lambda w, art, b, farbe: dict(art=art, b=b, f=farbe, p=np.c_[w["p"] * 10, w["z"] * 10, w["bruecke"] * 1].round().astype(int).ravel().tolist())
    from karte import innen
    def stuecke(w):      # Boulevards enden am Rand der Plätze, den Platz zeigt das Bild der Stadt
        if w["art"] != "boulevard": return [w]
        da = np.zeros(len(w["p"]), bool)
        for c in s["plaetze"]: da |= innen(np.vstack([c["p"], c["p"][:1]]), w["p"][:, 0], w["p"][:, 1])
        l, n = nd.label(~da); return [{**w, **{q: w[q][max(0, i[0] - 1):i[-1] + 2] for q in ("p", "z", "bruecke")}} for i in (np.flatnonzero(l == e) for e in range(1, n + 1)) if len(i) > 1]
    return [f(w, "boulevard" if w["art"] != "fahr" else "berg", 9 if w["art"] == "fahr" else w["breite"], ART[w["art"]][3]) for g in sorted(s["wege"], key=lambda w: w["art"] == "boulevard") for w in stuecke(g)] + [f(w, "boulevard", w["breite"], "#b5475f") for w in GA.bruecken(s)] + [f(w, w["art"], w["breite"], V.ART[w["art"]][3]) for w in s["gleise"]]


def ansicht(k):
    """Flächen der Stadt für die 3D-Ansicht: erst malen, dann als feines Bild auf das Gelände legen."""
    s = k["stadt"]; c, b, h, d = s["kloster"], s["bahnhof"], s["hafen"], s["kathedrale"]; z = lambda p: _pf(p, True, .5); gl = lambda p, f, r: [f, r, _pf(p)]; u = [[q["farbe"], 44, _pf(q["p"])] for q in s["ufer"]]; n = {q["nr"]: q for q in s["wege"]}
    linien = [gl(p, "#46799c", 14) for p in s["baeche"][:-1] if ((p[:, 0] > 14800) & (p[:, 0] < 23000) & (p[:, 1] > 40300) & (p[:, 1] < 45500)).any()] + [gl(s["fluss"][s["fluss"][:, 1] < 45800], "#3f7399", 60)] + u + [gl(q["p"], "#b9b2a6", q["breite"]) for q in s["wege"] if q["art"] == "fahr"] + [gl(q["p"], "#e9dcc0", q["breite"] + 4) for q in s["wege"] if q["art"] == "boulevard"]
    flaechen = [["#7fae5e", z(c["park"])], ["#b4d184", z(c["garten"])]] + [["#eadcbb", z(p["p"])] for p in s["plaetze"]] + [["#6b665f", z(b["gelaende"])]] + [["#d9cfb8", z(p)] for p in b["steige"]] + [["#9fb9c2", z(b["halle"])], ["#a8483f", z(b["gebaeude"])], ["#a8483f", z(h["haus"])], ["#d8b690", z(c["hof"])], ["#b0705a", z(c["klausur"])], ["#b4d184", z(c["kreuzgang"])], ["#7a1f2b", z(c["kirche"])], ["#7a1f2b", z(d["kirche"])]]
    bd = BP.daten(s); gf = s["bau"]["gruen"]; flaechen = [[{"platz": "#eadcbb", "gruen": "#7fae5e"}.get(q["art"], "#cfc6b0"), z(q["grund"])] for q in s["bau"]["plaetze"]] + flaechen + [["#6fa0c4", z(p)] for p in gf["wasser"]] + [["#c9788f", z(p)] for p in gf["beete"]] + [["#e3d6ae", z(p)] for p in gf["stell"]]; park = [gl(p, "#e6d8b6", b_) for b_, p in gf["wege"]]; linien.append(gl(s["bau"]["einkauf"], "#e3c48c", BP.EINKAUF_BREITE)); orte = [["Bahnhof", *b["mitte"]], ["Platz der Kathedrale", *DOM], ["Kloster", *c["klausur"].mean(0)], ["Fähranleger", *h["kai"].mean(0)], ["Sternplatz", *STERN]]
    bl = BL.ansicht(s, _pf); flaechen = bl["flaechen"] + flaechen; park = bl["wege"] + park; maerkte = [["Marktplatz", *q["p"].mean(0)] for n_, e in s["gassen"].items() for q in e["plaetze"] if "Marktplatz" in q["name"]]
    rd = RA.ansicht(s, _pf); return dict(rand={q: rd[q] for q in ("flaechen", "raine", "wege", "hecken", "wald", "obst")}, r=FENSTER, gassen=GA.ansicht(s, _pf), viertel=[dict(n=v["name"], f=v["farbe"], ew=v["ew"], t=v["text"], m=[round(x) for x in v["mitte"]], rand=v["art"] == "rand", d="".join(_pf(r, True, 2) for r in v["ringe"])) for v in s["viertel"]], linien=linien, flaechen=flaechen, baeume=baumpunkte(k).round().astype(int).ravel().tolist() + rd["einzel"], eigen=bd["eigen"], klotz=bd["klotz"] + BL.staende(s), haus=bl["haus"] + rd["haus"], stein=bl["stein"], bauten=HA.ansicht(s), park=park, orte=[[a, round(x), round(y), 3800] for a, x, y in orte] + [[a, round(x), round(y), 1500] for a, x, y in maerkte + rd["hoefe"]] + bd["orte"])


def raster(k, wasser):
    """Klassenraster für die Karte Stadtviertel: 0 See, 1 außerhalb, dann die Viertel."""
    from karte import innen
    y, x = np.mgrid[0:wasser.shape[0], 0:wasser.shape[1]] * G.DX; a = np.where(wasser, 0, 1).astype("u1"); i = (slice(390, 460), slice(145, 235))
    for n, v in enumerate(k["stadt"]["viertel"]):
        m = np.zeros(x[i].shape, bool)
        for r in v["ringe"]: m ^= innen(r, x[i].astype(float), y[i].astype(float))
        a[i] = np.where(m & (a[i] > 0), n + 2, a[i])
    return a


def nummern(k): return [[w["nr"], w["name"], *np.round(w["p"][len(w["p"]) * i // 8]).astype(int).tolist()] for w in k["stadt"]["wege"] for i in ((4,) if w["laenge"] < 3 else (2, 6))] + GA.nummern(k)


def werte(k):
    s = k["stadt"]; r = lambda x, n=1: round(float(x), n); return dict(einwohner=sum(v["ew"] for v in s["viertel"]), viertel={v["name"]: dict(ha=r(v["ha"], 0), einwohner=v["ew"]) for v in s["viertel"]}, wege={w["nr"]: dict(name=w["name"], km=r(w["laenge"], 2), breite=w["breite"], steigung_prozent=r(w["steigung"] * 100), bruecken=int(nd.label(w["bruecke"])[1]), unterfuehrungen=len(w["unter"])) for w in s["wege"]}, altstadttunnel=dict(m=round(s["tunnel"]["laenge"]), ast_l3_m=round(s["tunnel"]["ast_laenge"]), knoten_hoehe=r(s["tunnel"]["knoten_z"]), tiefste=r(s["tunnel"]["tiefste"])), gleise={w["id"]: dict(km=r(w["laenge"], 2), viadukt_m=int(w["bruecke"].sum() * V.S)) for w in s["gleise"]}, bahnhof=dict(x=int(s["bahnhof"]["mitte"][0]), y=int(s["bahnhof"]["mitte"][1]), hoehe=r(s["bahnhof"]["hoehe"])), ufer={u["name"]: round(V.strecke(u["p"])[-1]) for u in s["ufer"]}, plaetze_ha={p["name"]: r(flaeche(p["p"]) / 1e4, 2) for p in s["plaetze"]}, klosterpark_ha=r(flaeche(s["kloster"]["park"]) / 1e4), klostergarten_ha=r(flaeche(s["kloster"]["garten"]) / 1e4), baeume=len(baumpunkte(k)), gassen={n: GA.werte(s, e) for n, e in s["gassen"].items()}, rand=RA.werte(s["rand"]), bau=BP.werte(s, sum(v["ew"] for v in s["viertel"])))
