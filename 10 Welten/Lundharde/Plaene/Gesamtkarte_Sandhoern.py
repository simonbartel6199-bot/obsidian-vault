#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 5: Sandhörn mit Hafenviertel, Dorfteil, Yachthafen und Leuchtturm, freigegeben am 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 bis 4 (Langby, Reetum, Nesborg, Frederikskoog); diese bleiben unverändert und laufen zuerst.
Straßenachsen, Ufer, Anger, Kirche, Feuerwache, Yachthafen und Leuchtturm stammen aus Sandhoern_Ortsplan (Einheit / 0,2699 + 21619 / 14399),
die Hauptstrecke aus der Landschaftskarte (Einheit / 0,02117), am Ort bis 330 m nach Süden gerückt. Maße aus dem Gebäudeführer.
Eigener fester Zufallsstartwert (1421), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Sandhoern.py [Zielordner]
schreibt Gesamtkarte_Sandhoern.svg und ergänzt Strassenregister.json und Haltestellen.json um Sandhörn.
"""
import contextlib, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_SANDHOERN"): import Gesamtkarte_Frederikskoog               # lädt auch Nesborg und Reetum, schreibt in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, stueck, innen, abst, lage
out = K.out; out.clear()
rng = np.random.default_rng(1421)

# ======================================================== Grundlagen aus den Plänen ========================================================
VB = (22150, 14850, 2750, 3250); LEI = 230
O_, S_ = A(1, 0), A(0, 1)
# Ufer aus dem Ortsplan, geglättet; im Osten offen (Umland)
WEST = [(23500, 18560), (23327, 18434), (23142, 18249), (23023, 18093), (22908, 17971), (22842, 17856), (22775, 17763), (22738, 17634), (22671, 17485), (22640, 17348), (22605, 17226), (22575, 17000), (22560, 16790)]
KAIK = [(22560, 16790), (22560, 16560), (22606, 16089), (22642, 15660)]                                             # Kaikante
NORD = [(22642, 15660), (22672, 15550), (22730, 15490), (22800, 15450), (22938, 15408), (23338, 15366), (23527, 15310), (23668, 15262), (23790, 15192), (23942, 15095), (24131, 14945), (24327, 14805), (24509, 14681), (24846, 14458)]
LAND = A(*WEST, *KAIK[1:], *NORD[1:], (25400, 14300), (25400, 17150), (25202, 17426), (25087, 17711), (24902, 18067), (24746, 18389), (24679, 18560))
ORT = A((24246, 15214), (24220, 15203), (23961, 15184), (23542, 15392), (22908, 15570), (22712, 15722), (22608, 16111), (22579, 16774), (22723, 17007), (22756, 17022), (23079, 17078), (23412, 16900), (23542, 16411), (24142, 15888), (24335, 15622), (24361, 15373))
S = {}
D_ = ("Dorfstraße, Kopfsteinpflaster", 5.5, 6.0); N_ = ("Nebenstraße, Kopfsteinpflaster", 4.2, 5.0); Q_ = ("Querstraße, Kopfsteinpflaster", 3.6, 4.2); T_ = ("steile Straße, Feldsteinpflaster", 4.6, 5.0)
KA_ = ("Kaistraße, Feldsteinpflaster", 5.0, 6.0); F_ = ("Gasse, Feldsteinpflaster, ohne Autoverkehr", 1.6, 2.4); G_ = ("Gasse, festgetretener Sand, ohne Autoverkehr", 1.6, 2.4); L_ = ("Weg, wassergebundene Decke", 2.6, 3.6)
def st(name, art, *aeste, **k): S[name] = dict(name=name, art=art[0], hb=art[1], fb=art[2], ast=[np.array(a, float) for a in aeste], **k)
DO, DU = A(24229, 15255), A(23042, 17046); du = ein(DU-DO); dn = quer(du)      # Dorfstraße von Nordost nach Südwest; dn zeigt nach Nordwest
dsch = lambda a, b: (lambda M: A(*a)+(A(*b)-A(*a))*np.linalg.solve(np.array([A(*b)-A(*a), -(DU-DO)]).T, DO-A(*a))[0])(0)      # Schnittpunkt mit der Dorfstraße
F0 = bei(np.array([DO, DU]), 925)[0]                            # Zählbeginn: Ende des Fußstegs vom Bahnhof, an der Feuerwache
KT = [(22652, 16304), tuple(dsch((22652, 16304), (23263, 16712)))]
st("Dorfstraße", D_, [F0, DU], [F0, DO]); st("Hinterweg", N_, [(23859, 16094), (24326, 15390)]); st("Hangweg", N_, [(23256, 16441), (24067, 15218)], neu=1)
for n, a, b in (("Espenweg", (23118, 16829), (23281, 16937)), ("Erlenweg", None, (23411, 16774)), ("Weidenweg", (23263, 16428), (23472, 16566)), ("Buchenweg", (23370, 16249), (23547, 16367)), ("Ulmenweg", (23469, 16066), (23708, 16225)),
                ("Eschenweg", (23584, 15893), (23869, 16083)), ("Pappelweg", (23698, 15720), (24007, 15925)), ("Kastanienweg", (23813, 15547), (24122, 15752)), ("Kiefernweg", (23928, 15375), (24236, 15579)), ("Fichtenweg", (24065, 15217), (24328, 15391))):
    if a is None: c = dsch((23164, 16611), b); st(n, Q_, [c, b])
    else: c = dsch(a, b); st(n, Q_, [c, a], [c, b])
st("Kaitreppe", T_, [KT[1], KT[0]])
st("Am Kai", KA_, [KT[0], (22664, 16108), (22761, 15748), (22752, 15660), (22716, 15585)], [KT[0], (22620, 16737), (22724, 16911)])
kai = lambda y: (float(np.interp(y, [15748, 16108, 16304, 16737, 16911], [22761, 22664, 22652, 22620, 22724])), y)
st("Netzgasse", F_, [kai(15760), (22804, 15771), (22832, 15789), (22862, 15804), (22889, 15823), (22910, 15849), (22927, 15878), (22944, 15907), (22951, 15939), (22951, 15973)], [(22910, 15849), (22937, 15829), (22963, 15808), (22984, 15782)], neu=1)
st("Schiefergasse", F_, [kai(15872), (22777, 15867), (22810, 15864), (22842, 15854), (22875, 15851), (22910, 15849)], neu=1)
st("Bohlengasse", F_, [kai(15985), (22745, 15987), (22772, 16006), (22794, 16031), (22822, 16048), (22845, 16073), (22874, 16089)], neu=1)
st("Räuchergasse", F_, [kai(16102), (22711, 16104), (22744, 16101), (22776, 16112), (22809, 16109), (22842, 16113), (22871, 16129)], [(22809, 16109), (22826, 16080), (22836, 16048), (22855, 16020), (22876, 15995)], neu=1)
st("Moosgasse", F_, [kai(16218), (22702, 16222), (22732, 16236), (22759, 16255), (22778, 16283), (22786, 16315), (22800, 16346)], [(22778, 16283), (22789, 16252), (22795, 16219), (22810, 16189)], neu=1)
st("Feldsteingasse", F_, [(22715, 16346), (22757, 16332), (22788, 16321), (22818, 16305), (22883, 16290), (22914, 16277), (22944, 16264)], neu=1)
st("Windengasse", G_, [kai(16480), (22683, 16478), (22716, 16474), (22749, 16482), (22776, 16501), (22805, 16517)], neu=1)
st("Segelgasse", F_, [kai(16610), (22673, 16608), (22705, 16598), (22738, 16595), (22771, 16588), (22804, 16584), (22832, 16566), (22852, 16539), (22865, 16508)], neu=1)
st("Bootsgasse", G_, [kai(16735), (22663, 16726), (22691, 16709), (22715, 16685), (22745, 16669), (22802, 16636)], neu=1)
st("Taugasse", G_, [kai(16832), (22725, 16825), (22757, 16815), (22784, 16795), (22814, 16782), (22847, 16776), (22880, 16780), (22912, 16771)], neu=1)
st("Am Yachthafen", KA_, [(22757, 15712), (22822, 15560), (22920, 15462), (23230, 15430)], neu=1)
st("Leuchtturmweg", L_, [DU, (23030, 17200), (23062, 17430), (23118, 17660), (23138, 17742)], neu=1)
BAUS = ("Am Yachthafen", "Leuchtturmweg"); GAS = [n for n, v in S.items() if v["hb"] < 2]; QU = ["Espenweg", "Erlenweg", "Weidenweg", "Buchenweg", "Ulmenweg", "Eschenweg", "Pappelweg", "Kastanienweg", "Kiefernweg", "Fichtenweg"]
HAUPT = A((21500, 17620), (22300, 17480), (22700, 17396), (23000, 17320), (23700, 17030), (24500, 16560), (25319, 16060))
def weich(p, n=3):
    for _ in range(n): p = np.vstack([p[:1]]+[np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p[:-1], p[1:])]+[p[-1:]])
    return p
HAUPT = weich(HAUPT); BF_ = A(23352, 15716)                    # Mitte des Empfangsgebäudes
BAHN = weich(A((22640, 17409), (22860, 17360), (22965, 17230), (23000, 17060), (23056, 16840), (23112, 16630), (23150, 16400), (23215, 16100), (23290, 15860), (23327, 15700), (23336, 15660)))
STEG = A((23326, 15752), (23352, 15771), tuple(F0))            # Fußsteg vom Bahnhof zur Dorfstraße
FAHR = A((23180, 15434), (23262, 15520), (23368, 15600), (23398, 15650), (23372, 15704))   # Fahrweg außen herum, endet vor dem Bahnhof
LSTR = A(tuple(DO), (24262, 15190), (24330, 15165), (24520, 15260), (24900, 15430), (25300, 15560))
# ---------------------------------------------------------------- Belegung ----------------------------------------------------------------
RAST, FL, Z = {}, [], 40.
def bb(p): x = [a for a, _ in p]; y = [b for _, b in p]; return min(x), min(y), max(x), max(y)
def zellen(b): return ((i, j) for i in range(int(b[0]//Z), int(b[2]//Z)+1) for j in range(int(b[1]//Z), int(b[3]//Z)+1))
def tup(p): return [(float(a), float(b)) for a, b in p]
def belege(p, art="platz"):
    p = tup(p); b = bb(p); FL.append((p, b, art)); k = len(FL)-1
    for z in zellen(b): RAST.setdefault(z, []).append(k)
def trennt(p, q):
    for r in (p, q):
        for i in range(len(r)):
            a, b = r[i-1], r[i]; nx, ny = a[1]-b[1], b[0]-a[0]
            x = [u*nx+v*ny for u, v in p]; y = [u*nx+v*ny for u, v in q]
            if max(x) <= min(y) or max(y) <= min(x): return True
    return False
def frei(p):
    p = tup(p); b = bb(p); g = set()
    for z in zellen(b): g.update(RAST.get(z, ()))
    for k in g:
        q, c, art = FL[k]
        if b[2] <= c[0] or c[2] <= b[0] or b[3] <= c[1] or c[3] <= b[1]: continue
        if not trennt(p, q): return False
    return True
def trocken(p, r=3): return all(innen(q, LAND) for q in p) and min(abst(q, LAND) for q in p) > r
def band(p, b, art="strasse", zu=.6):
    for x, y in zip(p[:-1], p[1:]):
        L = np.hypot(*(y-x))
        if L > .5: belege(re_((x+y)/2, (y-x)/L, L+zu, b), art)
for n, v in S.items():
    for p in v["ast"]: band(p, 2*v["hb"]-.3)
for p, b in ((HAUPT, 18), (BAHN, 14), (STEG, 4), (FAHR, 7), (LSTR, 10)): band(p, b)

# ======================================================== Häuser ========================================================
HAEUSER, HOF, REIHE = [], [], {}
def setze(sn, ast, seite, s, h, art, u, n, **k):
    e = dict(str=sn, ast=ast, seite=seite, s=float(s), haus=h, mitte=h.mean(0), art=art, u=u, n=n, **k); HAEUSER.append(e); REIHE.setdefault((sn, ast, seite), []).append(e); belege(h, "haus"); return e
def grund(name, ast, seite, s, br, ti, vor):
    v = S[name]; c, u = bei(v["ast"][ast], s); n = quer(u)*seite; hc = c+n*(v["hb"]+vor+ti/2); return hc, u, n, re_(hc, u, br, ti)
def anker(sn, ast, seite, s, br, ti, vor, art, **k): hc, u, n, h = grund(sn, ast, seite, s, br, ti, vor); return setze(sn, ast, seite, s, h, art, u, n, fest=1, **k)
def auf(name, ast, q): return lage(S[name]["ast"][ast], A(*q))
def lose(sn, ast, seite, s, h, art, u, **k): return setze(sn, ast, seite, s, h, art, u, quer(u), fest=1, **k)
# --- Bahnhof: Endgleis, ein Bahnsteig; Adresse an der Dorfstraße, weil nur der Fußsteg hinführt ---
bu = ein(A(23327, 15700)-A(23290, 15860)); bq = quer(bu); BF = lose("Dorfstraße", 0, 1, 1, re_(BF_, bu, 24, 10), "bahnhof", bu, name="Bahnhof Sandhörn", kn="K-05"); BST = re_(A(23327, 15700)+bq*5.5-bu*55, bu, 160, 6); belege(re_(A(23327, 15700)+bq*4-bu*50, bu, 176, 11))
# --- Dorfstraße: Feuerwache 2, Wohnhaus 4, Sundschule 6, Kirche 8 (vorhandene Adressen), dazwischen Gärten ---
sk = min(auf("Dorfstraße", 0, (23423, 16511)), auf("Dorfstraße", 0, S["Weidenweg"]["ast"][0][0])-31)   # Kirchhof endet vor dem Weidenweg
FW = anker("Dorfstraße", 0, -1, 62, 17, 13, 6, "wehr", name="Feuerwache Sandhörn", kn="K-24"); FWH = re_(FW["mitte"]+FW["n"]*17, FW["u"], 26, 19); belege(FWH)
H4 = anker("Dorfstraße", 0, -1, 262, 13, 10, 7, "stein", stil="dorf"); HOF.append((H4, 30, 40))
SU = anker("Dorfstraße", 0, -1, sk-54, 24, 11, 8, "schule", name="Sundschule Sandhörn", kn="K-38"); SUG = re_(SU["mitte"]+SU["n"]*25-SU["u"]*4, SU["u"], 40, 36); belege(SUG)
KIH = re_(bei(S["Dorfstraße"]["ast"][0], sk)[0]-dn*32, du, 52, 50); KC = KIH.mean(0)+dn*4
KI = lose("Dorfstraße", 0, -1, sk, re_(KC, du, 24, 9.5), "kirche", du, name="Kirche Sandhörn", kn="K-04"); belege(KIH)
for s0, s1 in ((76, 250), (278, sk-84)):                       # offene Gartenstücke zwischen den vier alten Adressen
    c = bei(S["Dorfstraße"]["ast"][0], (s0+s1)/2)[0]
WIES = []
# --- Anger ---
sa = auf("Dorfstraße", 0, (23214, 16786)); ANG = re_(bei(S["Dorfstraße"]["ast"][0], sa)[0]-dn*(5.8+57), du, 134, 112); belege(ANG)
# --- Hafen: Leuchtturm, Yachthafen, Kai ---
LT = A(23148, 17763); NBH = lose("Leuchtturmweg", 0, 1, lang(S["Leuchtturmweg"]["ast"][0])-12, re_(LT+A(-26, -14), ein(A(.25, 1)), 16, 9), "backstein", ein(A(.25, 1)), name="Nebenhaus des Leuchtturms", kn="K-02")
TUR = lose("Leuchtturmweg", 0, -1, lang(S["Leuchtturmweg"]["ast"][0])-1, np.array([LT+5.4*A(np.cos(a), np.sin(a)) for a in np.radians(np.arange(22.5, 360, 45))]), "turm", O_, name="Leuchtturm Sandhörn", kn="K-02"); belege(re_(LT+A(-14, 0), O_, 70, 56))
HM = anker("Am Yachthafen", 0, -1, 388, 9, 7, 2, "hafen", name="Hafenmeisterei des Yachthafens", kn="K-06"); SEG = anker("Am Yachthafen", 0, 1, 250, 14, 10, 1, "feld", name="Segelmacherei Brandt"); QUA = anker("Am Yachthafen", 0, -1, 470, 6.1, 2.4, 2, "container", name="Rettungsquad, Container")
# --- Kai: Gasthaus und Werkstätten auf der Landseite ---
GH = anker("Am Kai", 0, 1, 14, 16, 12, 0, "feld", name="Gasthaus am Kai"); BO = anker("Am Kai", 1, -1, 150, 14, 14, 0, "feld", name="Bootsbauerei Seeth"); BFR = anker("Am Kai", 1, -1, 540, 16, 15, 0, "feld", name="Bootsbauerei Freytag"); NE = anker("Am Kai", 0, 1, 300, 9, 11, 0, "feld", name="Netzmacherei Fall")
# --- Hafenviertel: Giebel an Giebel; Dorfteil: freistehend mit Garten ---
SPKASSE = []
def reihe_eng(name, ast, seite, a, b, dicht):
    s, rest = a, 0
    while s < b-4:
        if rest <= 0:
            if rng.random() < dicht: rest = int(rng.integers(3, 8))
            else: s += rng.uniform(9, 24); continue
        br, ti = rng.uniform(7, 9.8), rng.uniform(8, 11)
        if s+br > b+.3: break
        hc, u, n, h = grund(name, ast, seite, s+br/2, br-.15, ti, 0)
        if not (frei(h) and trocken(h)): s += 1.; continue
        setze(name, ast, seite, s+br/2, h, "feld", u, n, stil="hafen"); s += br; rest -= 1
        if rest == 0: s += rng.uniform(2.5, 9)
def reihe_weit(name, ast, seite, a, b, dicht):
    s = a
    while s < b-10:
        pb = rng.uniform(21, 31)
        if rng.random() > dicht: s += pb; continue
        br, ti, vor = rng.uniform(10.5, 13.5), rng.uniform(8.5, 10.5), rng.uniform(5, 8); c = s+pb/2
        if c+br/2 > b: break
        hc, u, n, h = grund(name, ast, seite, c, br, ti, vor); g = re_(hc+n*2, u, br+5, ti+5)
        if not (frei(g) and trocken(h)): s += 3.; continue
        HOF.append((setze(name, ast, seite, c, h, "stein", u, n, stil="dorf"), pb, rng.uniform(30, 42))); s += pb
def enden(name, ast): return 3., lang(S[name]["ast"][ast])-1
for n in ["Am Kai"]+GAS:
    for ast in range(len(S[n]["ast"])):
        for seite in ((1, -1) if n != "Am Kai" else ((1,) if ast == 0 else (-1,))):
            a, b = enden(n, ast); reihe_eng(n, ast, seite, a, b if n != "Am Kai" or ast else b-130, .52 if n != "Am Kai" else .5)
for seite in (1, -1): reihe_eng("Kaitreppe", 0, seite, lang(S["Kaitreppe"]["ast"][0])-150, lang(S["Kaitreppe"]["ast"][0])-6, .7); reihe_weit("Kaitreppe", 0, seite, 8, 560, .85)
reihe_weit("Dorfstraße", 0, 1, 26, lang(S["Dorfstraße"]["ast"][0])-4, .84); reihe_weit("Dorfstraße", 0, -1, sk+34, lang(S["Dorfstraße"]["ast"][0])-4, .84)
for seite in (1, -1): reihe_weit("Dorfstraße", 1, seite, 8, lang(S["Dorfstraße"]["ast"][1])-4, .8); reihe_weit("Hinterweg", 0, seite, 6, lang(S["Hinterweg"]["ast"][0])-3, .72); reihe_weit("Hangweg", 0, seite, 4, lang(S["Hangweg"]["ast"][0])-3, .68)
for n in QU:
    for ast in range(len(S[n]["ast"])):
        for seite in (1, -1): reihe_weit(n, ast, seite, 9, lang(S[n]["ast"][ast])-2, .8)
# ======================================================== Nummern ========================================================
for name in S:
    basis = 0
    for ast in range(len(S[name]["ast"])):
        hoch = basis
        for seite, z in ((1, 2), (-1, 1)):
            if name == "Dorfstraße" and ast == 0: z = 3-z       # vorhandene Adressen 2 und 8 liegen auf der Südostseite
            nr = basis+z
            for e in sorted(REIHE.get((name, ast, seite), []), key=lambda e: e["s"]): e["nr"] = str(nr); hoch = max(hoch, nr); nr += 2
        basis = hoch+hoch % 2
def nahe(name, q): return min((e for e in HAEUSER if e["str"] == name and "name" not in e), key=lambda e: np.hypot(*(e["mitte"]-A(*q))))
LOSE = [("Dorfstraße", (23560, 16250), "Kaufmannsladen Hinrichsen", ""), ("Dorfstraße", (23320, 16600), "Hausarztpraxis Wittbek", ""), ("Dorfstraße", (23500, 16340), "Kreissparkasse, Filiale", ""), ("Hinterweg", (24150, 15640), "Haus Seifert-Thoms", "K-44"),
        ("Räuchergasse", (22835, 16110), "Räucherei Prahl", ""), ("Windengasse", (22750, 16480), "Schlosserei Baasch", ""), ("Kaitreppe", (23160, 16650), "Dorfgenossenschaft", "")]
for s, q, nm, kn in LOSE: nahe(s, q).update(name=nm, lose=1, **({"kn": kn} if kn else {}))

# ============================================================ Gärten und Flächen ============================================================
GAERTEN, BEETE, OBST = [], [], []
rf = np.random.default_rng(1962)
for e, pb, tg in HOF:                                          # Grundstück um jedes Steinhaus
    for f in (1, .8, .6, .4):
        t_ = tg*f; br = min(pb-1, 30); vorn = abs((e["haus"]-e["mitte"])@e["n"]).max(); h = re_(e["mitte"]+e["n"]*(vorn+.4+t_/2), e["u"], br, t_)
        if frei(h) and trocken(h): belege(h, "hof"); GAERTEN.append((h, e)); [OBST.append((h.mean(0)+e["u"]*rf.uniform(-.42, .42)*br+e["n"]*rf.uniform(-.4, .4)*t_, rf.uniform(1.8, 3.6))) for _ in range(int(rf.integers(1, 5)))]; break
HAV = A((22650, 15700), (22760, 15690), (23010, 15760), (23005, 16150), (22985, 16330), (22900, 16500), (22940, 16790), (22730, 16930), (22600, 16760), (22600, 16560), (22640, 16100))
KFL = np.vstack([A(*KAIK), A((22690, 15690), (22757, 15748), (22660, 16108), (22648, 16304), (22616, 16737), (22640, 16790))]); HOEFE, SCHUPP = [], []
for a, b in zip(KFL[4:-1], KFL[5:]): belege(re_((a+b)/2-A(34, 0), ein(b-a), np.hypot(*(b-a))+10, 66), "platz")
for x in np.arange(22640, 23010, 15.):                         # Hinterhöfe im Hafenviertel: Pflaster, Schuppen, wenig Grün, keine Vorgärten
    for y in np.arange(15700, 16930, 15.):
        q = A(x, y)+rf.uniform(-4, 4, 2)
        if not innen(q, HAV): continue
        u = ein(A(1, rf.uniform(-.35, .35)))
        if min(np.hypot(*(e["mitte"]-q)) for e in HAEUSER if e["art"] == "feld") > 30: continue
        for l_, b_ in ((24, 17), (15, 11)):
            h = re_(q, u, l_, b_)
            if frei(re_(q, u, l_+2, b_+2)) and all(innen(z, HAV) for z in h):
                belege(h, "hof"); t = rf.random(); HOEFE.append((h, t))
                if t > .45: SCHUPP.append(re_(q+u*l_*.25-quer(u)*b_*.22, u, rf.uniform(3, 6), rf.uniform(2.5, 4)))
                if t < .3: OBST.append((q, rf.uniform(1.8, 3)))
                break
for a in np.arange(-150, 2200, 24.):                           # übrige Ortsfläche: Wiesen, Obst, Heckenstücke; ungleiche Parzellen
    for b in np.arange(-600, 1500, 24.):
        q = DO+du*a+dn*b+rf.uniform(-4, 4, 2)
        if not innen(q, ORT) or innen(q, HAV): continue
        t = rf.random(); l_, b_ = rf.uniform(34, 95), rf.uniform(28, 60)
        for f in (1, .62, .38):
            h = re_(q, du, l_*f, b_*f)
            if all(innen(x, ORT) for x in h) and trocken(h) and frei(re_(q, du, l_*f+3, b_*f+3)): break
        else: continue
        l_, b_ = l_*f, b_*f; belege(h, "hof"); BEETE.append((h, t))
        if t < .22: OBST += [(q+du*(i-l_/2)+dn*(j-b_/2)+rf.uniform(-1.2, 1.2, 2), rf.uniform(2.1, 3.3)) for i in np.arange(5, l_-3, 9.) for j in np.arange(5, b_-3, 9.) if rf.random() < .75]
        elif rf.random() < .3: OBST.append((q+rf.uniform(-.4, .4)*l_*du+rf.uniform(-.4, .4)*b_*dn, rf.uniform(2.5, 4.6)))

# ============================================================ Zeichnen ============================================================
KON = P["kontur"]; ACK = ["#dcdcb0", "#d5e0b6", "#cbdaa6", "#e2d9a2", "#d0dcae"]
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+LEI}" font-family="Georgia, \'Times New Roman\', serif">')
w("<title>Gesamtkarte der Lundharde – Ausschnitt Sandhörn</title>"); w("<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt Sandhörn -->")
w(f'<defs><clipPath id="blatt"><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"/></clipPath><clipPath id="land"><path d="{K.d(LAND)}"/></clipPath></defs><g clip-path="url(#blatt)">')
w(f'<rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="#3d7fb0"/>')
def gruppe(attr): w(f"<g {attr}>")
def ende(): w("</g>")
def pf(p, zu=True): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
def baum(c, r): kreis(c, r, P["gruen"], "", ' fill-opacity=".85"')
zug(np.vstack([LAND, LAND[:1]]), "#6ea2c6", 46, "Flachwasser"); fl(LAND, "#d5e0b6", "Halbinsel Sandhörn, Ufer nach dem Ortsplan", "#17466c", 3)
gruppe('clip-path="url(#land)"')
fu = ein(A(1, -.42))
for a in np.arange(-2200, 2800, 230.):
    for b in np.arange(-2300, 2300, 130.):
        q = A(23700, 16700)+fu*a+quer(fu)*b
        if VB[0]-200 < q[0] < VB[0]+VB[2]+200 and VB[1]-200 < q[1] < VB[1]+VB[3]+200: fl(re_(q, fu, 230, 130), rf.choice(ACK), "", "#9fb48a", 1.6)
ku = np.vstack([A(*WEST), A(*KAIK[1:]), A(*NORD[1:])])
zug(A(*WEST), "#c9d39a", 130, "Dünengras am Westufer"); zug(A(*WEST), "#e6d7a4", 44, "Sandufer"); zug(A(*NORD[5:]), "#c9d39a", 120, "Dünengras"); zug(A(*NORD[5:]), "#efe0a8", 76, "Sandstrand am Nordufer")
ende()
fl(ORT, "#d3d6a6", "Ortsfläche, 1,95 km² Gemeindegebiet reicht darüber hinaus", "#a89a78", 1.2)
fl(HAV, "#cfc9a8", "Hafenviertel, Grund")
sam([h for h, t in BEETE if t < .22], 'fill="#b9cf94" stroke="#7f9a62" stroke-width=".5"', "Obstwiesen"); sam([h for h, t in BEETE if .22 <= t < .85], 'fill="#c8d6a0" stroke="#9db07a" stroke-width=".5"', "Wiesen"); sam([h for h, t in BEETE if t >= .85], 'fill="#cdbf8f" stroke="#8d8271" stroke-width=".5"', "Nutzgärten")
sam([h for h, t in HOEFE if t >= .3], 'fill="#c6bd9f" stroke="#a89a78" stroke-width=".4"', "Hinterhöfe, Feldstein und Sand"); sam([h for h, t in HOEFE if t < .3], 'fill="#b9cf94" stroke="#7f9a62" stroke-width=".4"', "kleine Gärten hinter den Häusern"); sam(SCHUPP, f'fill="#8d6b4a" stroke="{KON}" stroke-width=".3"', "Schuppen")
sam([h for h, _ in GAERTEN], 'fill="#aecb84" stroke="#6f8f55" stroke-width=".6"', "Bauerngärten der Steinhäuser")
rb = np.random.default_rng(47); bl = [("#c8527a", []), ("#e0b13a", []), ("#b04a3a", []), ("#8a5aa0", [])]
for h, e in GAERTEN:
    if len(h):
        for _ in range(5): q = h.mean(0)+(h[0]-h[1])*rb.uniform(-.45, .45)+(h[0]-h[3])*rb.uniform(-.45, .45); bl[int(rb.integers(4))][1].append(re_(q, e["u"], rb.uniform(1.6, 4), 1.1))
for f_, l_ in bl: sam(l_, f'fill="{f_}" fill-opacity=".8"', "Stauden, Rosen, Dahlien")
# --- Kai ---
fl(KFL, "#c9bfa6", "Kai, Feldsteine unregelmäßig verlegt", P["grau2"], .8)
zug(A(*KAIK), KON, 7, "Kaimauer"); zug(A(*KAIK), "#b9ae98", 5.6)
MOL = A((22568, 16052), (22552, 16146), (22547, 16291), (22544, 16411), (22542, 16530)) - A(26, 0); zug(MOL, KON, 13, "Hafenmole vor dem Kai"); zug(MOL, "#b9ae98", 11)
fl(A((22938, 15408), (23070, 15395), (23074, 15440), (22930, 15455)), "#c9bfa6", "K-06 Vorplatz am Yachthafen, Feldstein", P["grau2"], .6)
fl(re_(A(23369, 15716), bu, 34, 16), "#cfc7b4", "K-05 Vorplatz, Ende des Fahrwegs", P["grau2"], .5)
# --- Bahn ---
for p, n in ((HAUPT, "Hauptstrecke Nordost"), (BAHN, "Abzweig nach Sandhörn")): zug(p, "#b5ada0", 8, f"Bahndamm, {n}")
# --- Landstraße, Wege, Straßen ---
zug(LSTR, KON, 8.4); zug(LSTR, "#ffe9a8", 6.5, "Landstraße nach Osten"); zug(FAHR, KON, 4.6); zug(FAHR, "#e2d6b4", 3.8, "Fahrweg zum Bahnhof, außen herum")
KOPF, FELD, SAND = "#cbbfa2", "#bdb398", "#e4d3a0"
RANG = sorted(S.items(), key=lambda kv: kv[1]["hb"]); farbe = lambda v: SAND if "Sand" in v["art"] else FELD if "Feldstein" in v["art"] else "#e2d6b4" if v["art"].startswith("Weg") else KOPF
for n, v in RANG:
    for p in v["ast"]: zug(p, KON, 2*v["hb"]+.3)
for n, v in RANG:
    for p in v["ast"]: zug(p, "#ddd3bd", 2*v["hb"]-.3, f"Gehwege {n}" if v["hb"] > 2 else "", ' stroke-linecap="round"')
for n, v in RANG:
    for p in v["ast"]: zug(p, farbe(v), v["fb"], f'{v["art"]} {v["fb"]} m, {n}'.replace(".", ","), ' stroke-linecap="round"')
TS = S["Kaitreppe"]["ast"][0]; sam([[c-quer(u)*2.3, c+quer(u)*2.3] for c, u in (bei(TS, s) for s in np.arange(6, lang(TS)-6, 6.))], 'fill="none" stroke="#8d8271" stroke-width=".5"', "Kaitreppe, Querrinnen im Pflaster", False)
BRU = A(*[bei(HAUPT, x)[0] for x in np.arange(0, lang(HAUPT), 10.) if not innen(bei(HAUPT, x)[0], LAND)]); zug(BRU, KON, 10.5, "Bahnbrücke über die Sundmündung"); zug(BRU, "#cfc7b4", 9); sam([re_(c, quer(u), 15, 3.4) for c, u in (bei(BRU, x) for x in np.arange(20, lang(BRU)-10, 40.))], f'fill="#a89a78" stroke="{KON}" stroke-width=".5"', "Brückenpfeiler")
for p in (HAUPT, BAHN): zug(p, P["schwarz"], 2.4, "Gleis"); zug(p, "#d8d2c2", 1.4)
for n_, p in (("Kaitreppe", TS), ("Leuchtturmweg", S["Leuchtturmweg"]["ast"][0])):
    g = BAHN if n_ == "Kaitreppe" else HAUPT; j = min(np.arange(0, lang(p), 1.), key=lambda x: abst(bei(p, x)[0], g)); c_, u_ = bei(p, j); [zug([c_+u_*k*7-quer(u_)*4, c_+u_*k*7+quer(u_)*4], P["rot"], .8, f"Bahnübergang {n_}") for k in (-1, 1)]
fl(BST, "#cfc7b4", "K-05 Bahnsteig 160 m", KON, .4); zug([A(23336, 15660)-bq*3, A(23336, 15660)+bq*3], P["rot"], 1.6, "K-05 Prellbock, Ende der Strecke")
zug(STEG, KON, 3.6, "K-05 Fußsteg vom Bahnhof zur Dorfstraße"); zug(STEG, "#e6e0d2", 2.8); sam([[c-quer(u)*1.4, c+quer(u)*1.4] for c, u in (bei(STEG, s) for s in np.arange(2, lang(STEG)-1, 3.))], 'fill="none" stroke="#8d6b4a" stroke-width=".35"', "Bohlen des Fußstegs", False)
# --- Anger, Kirchhof, Höfe ---
fl(ANG, "#b7cf90", "Anger, Festwiese", "#8a9470", 1.2)
for x, y in ((-60, -46), (-34, -50), (58, -44), (62, 20), (-62, 30), (40, 48), (-20, 50), (10, -8)): baum(ANG.mean(0)+du*x+dn*y, 4.6)
for k in (-40, -14, 12, 38): fl(re_(ANG.mean(0)+du*k+dn*52, du, 2.4, .7), "#8d6b4a", "Bank am Anger", KON, .2)
fl(KIH, "#b2c592", "K-04 Kirchhof", P["grau2"], .7); [baum(KIH.mean(0)+du*x-dn*y, 3.6) for x in (-22, 0, 22) for y in (20,)]
rg = np.random.default_rng(8); sam([re_(KIH.mean(0)+du*x-dn*y, dn, 1, .5) for x in np.arange(-20, 21, 4) for y in (7, 11, 15) if rg.random() < .8], 'fill="#d9d2c0" stroke="#7a766a" stroke-width=".2"', "K-04 Grabsteine")
fl(FWH, "#c9c4b6", "K-24 Hof der Feuerwache", P["grau2"], .5); fl(re_(FW["mitte"]-FW["n"]*9.4, FW["u"], 13, 6), "#c9c4b6", "K-24 Ausfahrt"); fl(SUG, "#aecb84", "K-38 Garten und Spielwiese der Sundschule", P["grau2"], .5)
# --- Leuchtturm ---
fl(re_(LT+A(-12, 0), O_, 66, 52), "#c8d6a0", "K-02 Grundstück am Leuchtturm", P["grau2"], .6); fl(re_(LT+A(-36, 12), ein(A(.25, 1)), 20, 14), "#d9c79a", "K-02 Kaffeegarten zur Seeseite", P["grau2"], .5)
for x, y in ((-40, 6), (-34, 10), (-38, 18), (-32, 18)): kreis(LT+A(x, y), 1, P["papier"], "", f' stroke="{KON}" stroke-width=".3"')
zug([NBH["mitte"]+A(5, 3), LT-A(4, 1)], KON, 3); zug([NBH["mitte"]+A(5, 3), LT-A(4, 1)], "#8d8271", 2.4, "K-02 überdachter Gang")
# --- Gebäude ---
F = dict(feld=("#8ea582", "#7f8a86", "#889a80", "#77837c", "#939c8c"), stein=("#b9ab8f", "#ab9d82", "#c2b59a", "#b1a48c"), bahnhof=("#a99b80",), wehr=("#9c3126",), schule=("#a99b80",), kirche=("#8d8271",), backstein=("#c39a4a",), turm=("#d2ae52",), hafen=("#efe8d4",), container=("#c9a24a",))
AR = dict(feld="Fischerhaus", stein="Steinhaus")
gruppe(f'stroke="{KON}" stroke-width=".35"')
for i, e in enumerate(HAEUSER):
    nm = (f'{e["kn"]} ' if e.get("kn") else "")+AR.get(e["art"], "Gebäude")+(f', {e["name"]}' if "name" in e else ""); w(f'<!-- {nm}, {e["str"]} {e["nr"]} --><path d="{pf(e["haus"])}" fill="{F[e["art"]][i*7 % len(F[e["art"]])]}"/>')
ende()
def first(e):
    a = e["n"] if e["art"] == "feld" else e["u"]; r = abs((e["haus"]-e["mitte"])@a).max(); return [e["mitte"]-a*r, e["mitte"]+a*r]
sam([first(e) for e in HAEUSER if e["art"] in ("feld", "stein", "bahnhof", "wehr", "schule", "kirche", "backstein")], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".35"', "Dachfirste", False)
fl(re_(KC+du*14, du, 6, 6), "#7a6f58", "K-04 Turm der Kirche", KON, .5); kreis(KC+du*14, 1.1, "#5f8f86", "", f' stroke="{KON}" stroke-width=".3"')
for k in (-4, 4): zug([FW["mitte"]-FW["n"]*6.5+FW["u"]*(k-2), FW["mitte"]-FW["n"]*6.5+FW["u"]*(k+2)], P["papier"], 1.4, "K-24 Tor zur Dorfstraße")
kreis(LT, 2.6, P["rot"], "K-02 rote Laterne", f' stroke="{KON}" stroke-width=".5"')
# --- Yachthafen, Fähranleger, Boote ---
sch = lambda c, r, l, b: np.array([c-r*l/2-quer(r)*b/2, c+r*l*.15-quer(r)*b/2, c+r*l/2, c+r*l*.15+quer(r)*b/2, c-r*l/2+quer(r)*b/2])
for q, k in ((A((22738, 15484), (22716, 15300), (22698, 15190)), "Westmole"), (A((22834, 15158), (23170, 15110), (23222, 15110), (23222, 15250), (23318, 15346), (23318, 15368)), "Nord- und Ostmole")): zug(q, KON, 9); zug(q, "#b9ae98", 7.6, f"K-06 {k}")
kreis(A(22698, 15190), 3, "#f4f1ea", "K-06 Molenfeuer, Fest Grün", ' stroke="#1c7a4d" stroke-width="1.8"')
SP = A((22985, 15405), (22985, 15360)); zug(SP, KON, 4.2); zug([A(22850, 15360), A(23170, 15360)], KON, 4.2); zug(SP, "#e8e2cf", 3, "K-06 Steg"); zug([A(22850, 15360), A(23170, 15360)], "#e8e2cf", 3); BOOT, KUT = [], []
rk = np.random.default_rng(66)
for x in (22857, 22983, 23109):
    a, b = A(x, 15360), A(x, 15228); zug([a, b], KON, 3.6); zug([a, b], "#e8e2cf", 2.6, "K-06 Ausleger des Stegs")
    for j in range(8):
        for v_ in (-1, 1):
            t = rk.random(); q = A(x+v_*9.5, 15344-j*14.5)
            if t < .46: KUT.append((q, A(v_, 0), rk.uniform(11, 15), 4.4))
            elif t < .56: BOOT.append((q-A(v_*2, 0), A(v_, 0), rk.uniform(8, 11), 3))
for y in np.arange(16110, 16500, 27.): x = float(np.interp(y, [16089, 16560], [22606, 22560])); rk.random() < .75 and KUT.append((A(x-7, y), ein(A(-.1, 1)), rk.uniform(12, 17), 4.8))
sam([sch(*b) for b in BOOT], f'fill="{P["papier"]}" stroke="{KON}" stroke-width=".35"', "Segelboote"); sam([sch(*b) for b in KUT], f'fill="#d8a04a" stroke="{KON}" stroke-width=".4"', "Fischerboote")
sam([re_(c-r*l*.16, r, l*.2, b*.6) for c, r, l, b in KUT], f'fill="{P["papier"]}" stroke="{KON}" stroke-width=".25"', "Ruderhäuser")
FAE = A((22642, 15668), (22700, 15640), (22735, 15560), (22700, 15530), (22660, 15560)); fl(FAE, "#cfc7b4", "Fähranleger der Autofähre", KON, .8); fu_ = ein(A(-1, -.25)); fl(re_(A(22650, 15588), fu_, 34, 14), "#b9ae98", "Fährrampe", KON, .6); fl(re_(A(22602, 15576), fu_, 62, 14), P["papier"], "Autofähre Westersund", KON, .8); fl(re_(A(22602, 15576), fu_, 14, 14), "#e8e2cf", "Brücke der Westersund", KON, .5)
zug(A((22560, 15565), (22420, 15640), (22280, 16200), (22150, 16700)), "#e6f0f7", 3, "Autofähre nach Norderhavn", ' stroke-dasharray="22 16" stroke-opacity=".8"')
for x, y in ((22612, 16200), (22596, 16360), (22585, 16480), (22590, 16600), (22628, 16000)): sam([[A(x+i*1.6, y-5), A(x+i*1.6, y+5)] for i in range(5)], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".3"', "Netze zum Trocknen am Kai", False)
# --- Kandelaber, Bäume ---
LAMP = []
for n, v in S.items():
    if n == "Leuchtturmweg": continue
    for p in v["ast"]:
        for i, s in enumerate(np.arange(12, lang(p)-4, 34. if v["hb"] > 2 else 28.)): c, u = bei(p, s); LAMP.append(re_(c+quer(u)*(v["hb"]-.5)*(1 if i % 2 else -1), u, .8, .8))
sam(LAMP, f'fill="{P["schwarz"]}"', "Dreiflammige Gusskandelaber, 3,35 m")
gruppe(f'fill="{P["gruen"]}" fill-opacity=".72"'); w("<!-- Obst- und Gartenbäume -->"); [w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}"/>') for q, r in OBST]; ende()
# --- Hausnummern ---
HNR = []; gruppe(f'font-size="3.2" text-anchor="middle" fill="{P["schwarz"]}"'); w("<!-- Hausnummern -->")
for e in HAEUSER:
    c = e["mitte"]; HNR.append([round(float(c[0])), round(float(c[1])), e["nr"], e["str"]]); q = c-e["n"]*(abs((e["haus"]-c)@e["n"]).max()-2.6) if e["art"] == "feld" else c+A(0, 3.6) if e["art"] == "stein" else c+A(0, 2)
    w(f'<text x="{q[0]:.1f}" y="{q[1]+1.1:.1f}"'+(' font-size="4.6"' if e["art"] != "feld" else "")+f'>{e["nr"]}</text>')
ende()
# ============================================================ Haltestellen ============================================================
an_ = lambda n, k, q: bei(S[n]["ast"][k], auf(n, k, q))[0]
REG = ["Regiobus Reetum–Sandhörn", "Regiobus Nesborg–Sandhörn"]
HALT = {"Bahnhofssteg": (bei(S["Dorfstraße"]["ast"][0], 8)[0], "Dorfstraße, am Fußsteg zum Bahnhof und an der Feuerwache", REG, ["RE 1"]), "Anger": (an_("Dorfstraße", 0, (23214, 16786)), "Dorfstraße, am Anger", REG, []), "Fähranleger": (an_("Am Kai", 0, (22752, 15655)), "Am Kai, vor dem Fähranleger", REG, ["Autofähre nach Norderhavn"])}
for n, (q, l_, *_) in HALT.items(): kreis(q, 6, P["papier"], f"Haltestelle Sandhörn, {n}", f' stroke="{P["rot"]}" stroke-width="2"'); txt(q+A(0, 2.6), "H", 7.4, farbe=P["rot"], fett=True, halo=False)
# --- Beschriftung ---
wi = lambda u: (lambda a: a-180 if a > 90 else a+180 if a <= -90 else a)(float(np.degrees(np.arctan2(u[1], u[0]))))
for n, v in S.items():
    g = 10 if v["hb"] > 5 else 8.6 if v["hb"] > 4 else 7.4 if v["hb"] > 2 else 3.6
    for p in v["ast"]:
        L = lang(p); k = max(1, int(L//(330 if g > 7 else 90)))
        for j in range(k):
            if L < len(n)*g*.55: continue
            s = L*(j+.5)/k; q, u = bei(p, s)
            for ds in (0, 25, -25, 45, -45, 70, -70):
                if 10 < s+ds < L-10 and min(np.hypot(*(bei(p, s+ds)[0]-h[0])) for h in HALT.values()) > len(n)*g*.28+14: q, u = bei(p, s+ds); break
            a_ = wi(u); r_ = np.radians(a_); txt(q+A(-np.sin(r_), np.cos(r_))*g*.32, n, g, a_, kursiv=True)
for n, (q, *_) in HALT.items(): txt(q+A(9, -6), n, 9, farbe=P["rot"], fett=True, anker="start")
for e in HAEUSER:
    if "name" not in e or e["art"] in ("turm",): continue
    kurz = e["name"].split(",")[0].replace(" Sandhörn", "").replace(" des Yachthafens", "").replace(" des Leuchtturms", "")
    if e["art"] == "feld" and e.get("stil") == "hafen": a_ = wi(e["n"]); txt(e["mitte"], kurz, 2.4, a_, fett=True)
    else: txt(e["mitte"]+A(0, -7 if e["art"] == "stein" else 12), kurz, 6, fett=True)
for q, s, g in ((ANG.mean(0), "Anger", 16), (LT+A(2, 40), "Leuchtturm Sandhörn", 9), (A(23000, 15270), "Yachthafen", 22), (A(22620, 15640), "Autofähre", 9)): s and txt(q, s, g, fett=True)
for q, s, g, a_ in ((A(22330, 15400), "Westersund", 60, 80), (A(24560, 15262), "Landstraße nach Osten", 13, 20), (A(24350, 16625), "Hauptstrecke Nordost", 16, -31), (A(22370, 17435), "Bahnbrücke nach Norderhavn", 15, -10), (A(24050, 15000), "Strand", 18, -38)): txt(q, s, g, a_, "#e6f0f7" if s == "Westersund" else None, kursiv=True, halo=s != "Westersund")
txt(A(22880, 16190), "Hafenviertel", 26, fett=True); txt(A(23760, 15990)-du*330+dn*330, "Dorfteil", 34, wi(du), fett=True)
txt(A(22200, 14960), "Sandhörn", 84, fett=True, anker="start", halo=True); txt(A(22205, 15010), "1.800 Einwohner · 1,95 km²", 28, anker="start")
ende()
# --- Leiste ---
y0 = VB[1]+VB[3]; w(f'<rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="{LEI}" fill="{P["papier"]}" stroke="{KON}" stroke-width="3"/>')
for k, (f, t) in enumerate((("#8ea582", "Fischerhaus"), ("#b9ab8f", "Steinhaus mit Garten"), ("#aecb84", "Garten"), ("#b7cf90", "Anger"), (KOPF, "Kopfsteinpflaster"), (FELD, "Feldsteinpflaster"), (SAND, "Gasse aus Sand"), ("#ffe9a8", "Landstraße"), ("#b5ada0", "Bahn"))):
    x, y = VB[0]+40+(k//3)*430, y0+34+(k % 3)*60; w(f'<rect x="{x}" y="{y}" width="50" height="27" fill="{f}" stroke="{KON}" stroke-width="1.5"/>'); txt(A(x+62, y+22), t, 26, anker="start", halo=False)
x, y = VB[0]+1500, y0+105
for k in range(5): w(f'<rect x="{x+k*180}" y="{y}" width="180" height="18" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="1.5"/>')
txt(A(x, y-12), "0", 26, halo=False); txt(A(x+900, y-12), "900 m", 26, halo=False)
fl(A((VB[0]+2630, y0+40), (VB[0]+2655, y0+130), (VB[0]+2630, y0+112), (VB[0]+2605, y0+130)), P["schwarz"], "Nordpfeil"); txt(A(VB[0]+2630, y0+176), "N", 40, fett=True, halo=False)
w("</svg>")

# ============================================================ Register ============================================================
ORTN = "Sandhörn"; S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}
RN2 = lambda n: f"{n} ({ORTN})" if n in S_ALT else n
ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
for n, v in S.items(): K.reg["strassen"][RN2(n)] = dict(ort=ORTN, quelle="skript", art=v["art"], breite=v["fb"], verlauf=[ru_(p) for p in v["ast"]])
K.reg["wege"] = K.reg.get("wege", [])+[ru_(STEG), ru_(FAHR)]
K.reg["hausnummern"] += [[x, y, n, RN2(s)] for x, y, n, s in HNR]
K.reg["oeffentlich"] += [dict(name=e["name"], nummer=e.get("kn", ""), adresse=f'{RN2(e["str"])} {e["nr"]}', x=round(float(e["mitte"][0])), y=round(float(e["mitte"][1])), ort=ORTN) for e in HAEUSER if "name" in e]
K.reg["beschriftungen"] += [[round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["name"]] for e in HAEUSER if "name" in e]
K.hal["haltestellen"] += [dict(ort=ORTN, name=n, lage=l_, x=round(float(q[0])), y=round(float(q[1])), linien=li, umstieg=um) for n, (q, l_, li, um) in HALT.items()]
K.hal["linienwege"].update({f"{ORTN}, Regiobusse": ["Bahnhofssteg", "Anger", "Fähranleger"]})
for n_, x in (("Gesamtkarte_Sandhoern.svg", "\n".join(out)), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    from collections import Counter
    print(len(HAEUSER), Counter(e["art"] for e in HAEUSER), "doppelte Straßennamen", [n for n in S if n in S_ALT])
    for n, v in S.items(): print(f'  {n}: {sum(lang(p) for p in v["ast"]):.0f} m, {sum(1 for e in HAEUSER if e["str"] == n)} Häuser')
    for e in HAEUSER:
        if "name" in e: print(f'  {e.get("kn", "")} {e["name"]}: {e["str"]} {e["nr"]}')
