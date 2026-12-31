#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 3: Nesborg (freigegeben 30.12.2026).

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 (Langby) und 2 (Reetum); beide bleiben unverändert und laufen zuerst.
Ufer, Straßenachsen, Brücken und Bahn stammen aus Nesborg_Stadtplan (Einheit / 0,19055 + 27717 / 18661), Maße der Bauwerke aus dem Gebäudeführer.
Eigener fester Zufallsstartwert (1683), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Nesborg.py [Zielordner]
schreibt Gesamtkarte_Nesborg.svg und ergänzt Strassenregister.json und Haltestellen.json um Nesborg.
"""
import contextlib, heapq, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_NESBORG"): import Gesamtkarte_Reetum                       # schreibt Reetum in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, stueck, innen, abst, lage
out = K.out; out.clear()
rng = np.random.default_rng(1683)

# ======================================================== Grundlagen aus dem Stadtplan ========================================================
LAND = A((31265, 24533), (31175, 24213), (31123, 24087), (31070, 23967), (31002, 23872), (30924, 23704), (30887, 23641), (30819, 23542), (30677, 23232), (30624, 23143), (30546, 23022), (30467, 22917), (30346, 22796),
         (30231, 22649), (30236, 22623), (30346, 22723), (30346, 22534), (30268, 22424), (30294, 22041), (30357, 21841), (30357, 21259), (30210, 20734), (30226, 20592), (30320, 20540), (30320, 20246), (30304, 20183), (30283, 20356),
         (30194, 20382), (30178, 20220), (30163, 20214), (30152, 20046), (30189, 19905), (30241, 19784), (30309, 19679), (30362, 19621), (30399, 19558), (30425, 19495), (30467, 19464), (30493, 19427), (30530, 19343), (30572, 19296),
         (30687, 19039), (30761, 18971), (30813, 18944), (30866, 18929), (30992, 18955), (31060, 18997), (31112, 19023), (31475, 19191), (31517, 19233), (31595, 19286), (31700, 19375), (31737, 19385), (31989, 19637), (32026, 19648),
         (32136, 19768), (32277, 19900), (32451, 20057), (32566, 20151), (32634, 20230), (32739, 20361), (32776, 20435), (32871, 20535), (32923, 20597), (32960, 20660), (33300, 21090), (33300, 24533))
LANDNO = A((31700, 18500), (31774, 18661), (31894, 18724), (31999, 18803), (32225, 19028), (32262, 19039), (32514, 19291), (32645, 19406), (32682, 19417), (32818, 19564), (32954, 19679), (33300, 20020), (33300, 18500))
# Kanal 31 m breit (28 bis 34 m im Gebäudeführer): Ostufer der Halbinsel gleichlaufend zum Ufer des Landteils; Halbinsel dafür 560 m nach Osten gerückt
HALB = A((30212, 20474), (30195, 20588), (30179, 20736), (30326, 21263), (30326, 21800), (30300, 21872), (29390, 21742), (29006, 21500), (28912, 21243), (28912, 21196), (29064, 20792), (29395, 20603))
ORT = A((30588, 19522), (30341, 19721), (30320, 20246), (30320, 20540), (30226, 20592), (30210, 20734), (30357, 21259), (30357, 21841), (30294, 22041), (30268, 22424), (30677, 23022), (31102, 23584), (31333, 23673), (31663, 23484), (31847, 23075), (31711, 22403), (31333, 21689), (31380, 21227), (31574, 20991), (32120, 20986), (32319, 20802), (32277, 19915), (32194, 19858), (31475, 19522))
eu = ein(A(1970, 121)); ev = quer(eu)                        # Achsen des Barockrasters: nach Osten, nach Süden
O_, S_ = A(1, 0), A(0, 1)
H_, R_, N_, D_, G_ = ("Hauptstraße, asphaltiert", 8.0, 9.0), ("Verbindungsstraße auf dem Wall, asphaltiert", 8.0, 8.5), ("Nebenstraße, Großpflaster", 5.5, 6.0), ("Straße, Granitkleinpflaster", 4.5, 5.0), ("Gasse, Pflaster", 3.0, 3.8)
S = {}
def st(name, art, *pts, **k): S[name] = dict(name=name, art=art[0], hb=art[1], fb=art[2], p=A(*pts), **k)
# Hauptstraßen und Ring
st("Große Bäckerstraße", H_, (30458, 21190), (30619, 21154), (30722, 21136), (30869, 21126), (31015, 21121), (31099, 21113), (31471, 21046), (31705, 21049), (31915, 21007), (32115, 20986), (32262, 20918))
st("Westwall", H_, (30350, 20630), (30458, 21190))
st("Herrenstraße", H_, (30458, 21190), (30455, 21631), (30444, 22178))
st("Am Sande", H_, (30353, 22176), (30605, 22188), (30668, 22197), (31255, 22145), (31316, 22163), (31560, 22207))
st("Ostwall", R_, (31556, 21047), (31520, 20995), (31324, 21204), (31274, 21701), (31300, 21750), (31560, 22207)); S["Ostwall"]["p"] = A((31545, 21047), (31470, 21090), (31324, 21230), (31274, 21701), (31300, 21750), (31560, 22207))
st("Wallstraße", R_, (31560, 22207), (31656, 22422), (31787, 23068), (31618, 23443), (31328, 23609), (31138, 23536), (30719, 22983), (30262, 22570))
# Marktviertel, von West nach Ost
for n, a, b in (("Sülzstraße", (30614, 19512), (30513, 21178)), ("Dünenstraße", (30825, 19512), (30723, 21136)), ("Wattstraße", (31036, 19512), (30933, 21124)), ("Deichstraße", (31246, 19512), (31146, 21104)), ("Kalkbergstraße", (31456, 19512), (31357, 21066)),
                ("Geeststraße", (31655, 19700), (31572, 21047)), ("Wiesenweg", (31864, 19708), (31782, 21034)), ("Kramerstraße", (32069, 19805), (31997, 20998)), ("Feldstraße", (32263, 20059), (32212, 20941))): st(n, N_, a, b)
st("Bahnhofsgasse", G_, (30495, 19750), (32181, 19854)); st("Marktgasse", G_, (30345, 20183), (32301, 20303)); st("Laurentiusgasse", G_, (30350, 20625), (32300, 20744))
st("Promenade", ("Uferstraße am Kurpark, Kleinpflaster", 5.5, 6.0), (30440, 19640), (30519, 19595), (30590, 19525), (30640, 19510), (31462, 19510), neu=1)
# Sandviertel
st("Laurentiusstraße", N_, (30717, 21137), (30652, 22192)); st("Lindenweg", N_, (30928, 21124), (30864, 22158)); st("Ahornweg", N_, (31138, 21106), (31075, 22139))
st("Gartengasse", G_, (30458, 21281), (31312, 21333)); st("Lindengasse", G_, (30452, 21723), (31300, 21775)); st("Sandgasse", G_, (31304, 21757), (31285, 22152), neu=1)
# Sülzviertel; die Sülzstraße hat hier ihren zweiten Teil
SUELZ2 = A((30552, 22186), (30515, 22800))
st("Rosenstraße", N_, (30763, 22191), (30714, 22978)); st("Gerberstraße", N_, (30973, 22170), (30908, 23232)); st("Malerstraße", N_, (31186, 22151), (31104, 23491)); st("Bootsbauerstraße", N_, (31395, 22177), (31307, 23600)); st("Papenstraße", N_, (31598, 22292), (31523, 23497))
st("Siedergasse", G_, (30330, 22611), (31711, 22697), neu=1); st("Pfannengasse", G_, (30793, 23081), (31762, 23142), neu=1)
# Domhalbinsel: Ring rechtsherum ab der Lundburgbrücke, 20 m vom Ufer
st("Stintmarkt", D_, (30194, 20865), (30306, 21266), (30306, 21797), (30281, 21851), (29398, 21723), (29022, 21486), (28934, 21242), (28934, 21200), (29081, 20805), (29405, 20624), (30190, 20499), (30175, 20590), (30159, 20738), (30194, 20865))
st("Bischofsgang", D_, (30162, 20715), (29370, 20643)); st("Kapitelstraße", D_, (30212, 20930), (29068, 20816)); st("Propsteistraße", D_, (29453, 21066), (29001, 21020)); st("Kreuzgangstraße", D_, (29847, 21105), (30272, 21147))
st("Beginenweg", D_, (30306, 21362), (29728, 21304), zweit=A((29402, 21271), (28934, 21225))); st("Küsterweg", D_, (30306, 21573), (29002, 21442)); st("Pfaffenweg", D_, (30306, 21784), (29330, 21686))
st("Lundburggasse", G_, (29356, 20652), (29301, 21195), (29259, 21625)); st("Stiftsgasse", G_, (29737, 21264), (29686, 21766), zweit=A((29766, 20974), (29809, 20560))); st("Grüner Weg", G_, (30193, 21139), (30123, 21831), neu=1)
# Brücken und Landstraße
BL = A((30194, 20865), (30399, 20865)); BH = A((30306, 21631), (30455, 21631))
st("Landstraße", ("Landstraße, asphaltiert", 9.0, 6.5), (31656, 22422), (32090, 22208), (32524, 21999), tausch=1)
AUSSEN = ("Landstraße",)
SUED = {"Rosenstraße", "Gerberstraße", "Malerstraße", "Bootsbauerstraße", "Papenstraße", "Siedergasse", "Pfannengasse", "Wallstraße"}
DOMH = {"Stintmarkt", "Bischofsgang", "Kapitelstraße", "Propsteistraße", "Kreuzgangstraße", "Beginenweg", "Küsterweg", "Pfaffenweg", "Lundburggasse", "Stiftsgasse", "Grüner Weg"}
# Zählbeginn: Ort, von dem an gezählt wird, und erste Richtung (+1 = wie gezeichnet). Ohne Angabe: Ende, das dem Markt näher liegt.
def beginn(n, q, dir): S[n].update(s0=lage(S[n]["p"], A(*q)), dir=dir)
mg = lambda x: (x, 20183+(x-30345)*.06135)                    # Punkt auf der Marktgasse
MW = 31019.                                                   # Westkante des Marktes
for n, x in (("Sülzstraße", 30572), ("Dünenstraße", 30782), ("Wattstraße", 30991), ("Deichstraße", 31201), ("Kalkbergstraße", 31411), ("Geeststraße", 31619), ("Wiesenweg", 31829), ("Kramerstraße", 32041), ("Feldstraße", 32249)): beginn(n, mg(x), 1)
beginn("Marktgasse", mg(MW), 1); beginn("Bahnhofsgasse", (31439, 19808), 1); beginn("Laurentiusgasse", (30962, 20662), 1); beginn("Promenade", (31036, 19510), 1); beginn("Große Bäckerstraße", (31146, 21104), 1)
beginn("Laurentiusstraße", (30680, 21737), -1); beginn("Malerstraße", (31154, 22662), 1); beginn("Am Sande", (31079, 22160), 1)
MM = A(31094, 20285)
for n, v in S.items():                                        # Äste: Nr. 0 wird zuerst gezählt, der zweite zählt weiter
    p = v["p"]
    if "s0" in v: v1, v2 = stueck(p, 0, v["s0"])[::-1], stueck(p, v["s0"], lang(p)); v["ast"] = [v2, v1] if v["dir"] > 0 else [v1, v2]
    else:
        if np.hypot(*(p[-1]-MM)) < np.hypot(*(p[0]-MM)) and n not in DOMH: p = p[::-1]
        v["ast"] = [p]+([v["zweit"]] if "zweit" in v else [])
S["Sülzstraße"]["ast"].append(SUELZ2); S["Sülzstraße"]["zweit"] = SUELZ2

# ======================================================== Belegung (Raster, schnelle Überschneidungsprüfung) ========================================================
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
def frei(p, ohne=()):
    p = tup(p); b = bb(p); g = set()
    for z in zellen(b): g.update(RAST.get(z, ()))
    for k in g:
        q, c, art = FL[k]
        if art in ohne or b[2] <= c[0] or c[2] <= b[0] or b[3] <= c[1] or c[3] <= b[1]: continue
        if not trennt(p, q): return False
    return True
def trocken(p, r=6):                                          # an Land, mit Abstand zum Ufer
    c = np.mean(p, 0); L = HALB if innen(c, HALB) else LAND
    return all(innen(q, L) for q in p) and min(abst(q, np.vstack([L, L[:1]])) for q in p) > r
for n, v in list(S.items())+[("", dict(ast=[BL], hb=7.5, fb=8)), ("", dict(ast=[BH], hb=7.5, fb=8))]:
    for p in v["ast"]:
        for a, b in zip(p[:-1], p[1:]):
            L = np.hypot(*(b-a))
            if L > .5: belege(re_((a+b)/2, (b-a)/L, L+1, 2*v["hb"]-.3), "strasse")
        for q, r in ((p[0], p[1]), (p[-1], p[-2])): belege(re_(q, ein(r-q), v["fb"]+2, v["fb"]+2), "strasse")

# ======================================================== Häuser ========================================================
HAEUSER, FIRST, HOF, REIHE = [], [], [], {}
def setze(sn, ast, seite, s, h, art, first=None, **k):
    e = dict(str=sn, ast=ast, seite=seite, s=float(s), haus=h, mitte=h.mean(0), art=art, **k); HAEUSER.append(e); REIHE.setdefault((sn, ast, seite), []).append(e); belege(h, "haus")
    if first is not None: FIRST.append(first)
    return e
#            Breite        Tiefe       Vorstand  Lücke    Giebel
STIL = dict(giebel=((7.4, 9.8), (14.5, 20), (0, 0), (0, 0), 1.), gasse=((7.4, 9.4), (10.5, 13), (0, 0), (0, 0), 1.), barock=((13.5, 18), (8.8, 10.5), (.8, 2.2), (6, 13), 0.))
SAND = re_(A(30961.5, 22171), ein(A(587, -52)), 590, 190); SU = ein(A(587, -52))       # N-11 Am Sande 590 x 190 m
def hbf(name, ast, s):                                        # halbe Breite; Am Sande weitet sich auf 190 m
    if name == "Am Sande" and innen(bei(S[name]["ast"][ast], s)[0], SAND): return 95.
    return S[name]["hb"]
def grund(name, ast, seite, s, br, ti, vor):
    v = S[name]; c, u = bei(v["ast"][ast], s); hb = hbf(name, ast, s)
    if hb > 50: q = A(30961.5, 22171); c = q+SU*((c-q)@SU); u = SU if u[0] > 0 else -SU; hb = 95.2
    n = quer(u)*seite; hc = c+n*(hb+vor+ti/2); return hc, u, n, re_(hc, u, br, ti)
def haus(name, ast, seite, s, hc, u, n, h, br, ti, gi, art, **k):
    g = rng.random() < gi; e = setze(name, ast, seite, s, h, art, (hc-n*ti/2, hc+n*ti/2) if g else (hc-u*br/2, hc+u*br/2), u=u, n=n, **k)
    HOF.append((hc, u, n, br, ti, art, name)); return e
def art_von(name): return "barock" if name in DOMH else "gasse" if S[name]["hb"] < 4 else "giebel"
def reihe(name, ast, seite, a, b, anzahl=None):
    """Häuser zwischen den Weglängen a und b; mit anzahl genau so viele, gleichmäßig verteilt."""
    art = art_von(name); B, T, V, LK, gi = STIL[art]
    if anzahl is not None:
        t = (b-a)/max(anzahl, 1)
        for i in range(anzahl):
            sm = a+t*(i+.5); br = min(t-.25, B[1]) if art != "barock" else min(t-3, B[1])
            for ti in (rng.uniform(*T), 12, 9):
                hc, u, n, h = grund(name, ast, seite, sm, br, ti, V[0])
                if frei(h): break
            else: raise SystemExit(f"kein Platz: {name} Ast {ast} Seite {seite} bei {sm:.0f}")
            haus(name, ast, seite, sm, hc, u, n, h, br, ti, gi, art)
        return
    s = a
    while s < b-4:
        br = rng.uniform(*B); ti = rng.uniform(*T); vor = rng.uniform(*V); ok = False
        if s+br > b+.3: break
        for ti2 in ((ti, ti*.75) if art != "barock" else (ti,)):
            hc, u, n, h = grund(name, ast, seite, s+br/2, br-.25, ti2, vor)
            if frei(h) and trocken(h): ok = True; break
        if not ok: s += 2.; continue
        haus(name, ast, seite, s+br/2, hc, u, n, h, br-.25, ti2, gi, art); s += br+rng.uniform(*LK)
def anker(sn, ast, seite, s, br, ti, vor, nr, art, **k):      # festes Bauwerk mit Hausnummer
    hc, u, n, h = grund(sn, ast, seite, s, br, ti, vor); e = setze(sn, ast, seite, s, h, art, soll=nr, u=u, n=n, **k); return e, hc, u, n
def auf(name, ast, q): return lage(S[name]["ast"][ast], A(*q))

belege(SAND); belege(re_(A(31094, 19270), O_, 1300, 460))     # Am Sande; Kurpark
# --- Der Markt und seine Platzwände ---
M0 = A(*mg(MW))+ev*3.2; m = lambda x, y: M0+eu*x+ev*y          # Marktkoordinaten: Meter ab der Nordwestecke
MKT = np.array([m(0, 0), m(150, 0), m(150, 110), m(0, 110)]); belege(MKT)
MS_ = [0.]
def wand(x, y, br, ti, nr, richt, art="giebel", **k):         # Haus an der Platzwand; zählt fortlaufend auf der Südseite der Marktgasse
    MS_[0] += .1; h = re_(m(x, y), eu, br, ti) if richt == "S" else re_(m(x, y), eu, ti, br); n = {"S": ev, "W": -eu, "O": eu}[richt]; c = h.mean(0)
    e = setze("Marktgasse", 0, 1, MS_[0], h, art, (c-n*ti/2, c+n*ti/2) if art == "giebel" else None, soll=nr, u=quer(n), n=n, **k)
    if art == "giebel": HOF.append((c, quer(n), n, br, ti, art, "Markt"))
    return e
for y, b_ in ((7.3, 14.3), (22, 14.5), (95.3, 9.4), (105, 9.6)):  # Eckhäuser der Westseite, Eingang an der Wattstraße
    c = m(-12.2, y); s = lage(S["Wattstraße"]["ast"][0], c); e = setze("Wattstraße", 0, -1, s, re_(c, eu, 24, b_), "giebel", (c-eu*12, c+eu*12), u=ev, n=eu)
for i in range(6): wand(-12.2, 35+i*9.9, 9.7, 24, 2+2*i, "W")
for i in range(2): wand(5.6+i*11, 120.5, 10.8, 21, 14+2*i, "S")
RH = wand(42, 121, 38, 22, 18, "S", "rathaus", kn="N-06", name="Rathaus")
for i in range(9): wand(66.5+i*9.9, 120+(i % 3)*.6, 9.7, 20+(i % 3)*1.2, 20+2*i, "S")
for i in range(11): wand(161.4, 105-i*9.9, 9.7, 22.4, 38+2*i, "O")
# --- St. Marien, Lage nach dem Stadtplan zwischen Deich- und Kalkbergstraße, nördlich der Marktgasse ---
ma = A(31307, 20196); MAH = re_(ma-ev*1, eu, 92, 78); belege(MAH)
MA = dict(schiff=re_(ma-eu*7, eu, 38, 12), quer=re_(ma+eu*7, ev, 27, 9), chor=re_(ma+eu*18.5, eu, 15, 11)); GEM = re_(ma-ev*28-eu*8, eu, 34, 9)
setze("Marktgasse", 0, -1, auf("Marktgasse", 0, ma), re_(ma, eu, 52, 12), "kirche", kn="N-08", name="St. Marien")
# --- Bahnhof ---
TU = ein(A(398, -245)); BE = A(31532, 19722); TN = quer(TU)   # Richtung der Gleise vom Prellbock nach Nordosten
BHF = BE-TU*13; VPL = A((31450, 19716), (31446, 19804), (31520, 19808.5), (31528, 19760), (31507, 19722), (31478, 19690)); belege(VPL); belege(re_(BE+TU*85, TU, 175, 44)); GLT = re_(BE+TU*260, TU, 200, 16); belege(GLT)
setze("Bahnhofsgasse", 0, -1, 60., re_(BHF, TN, 28, 13), "bahnhof", soll=3, kn="N-09", name="Bahnhof Nesborg")
c = A(31474, 19668); setze("Bahnhofsgasse", 0, -1, 20., re_(c, TU, 15, 34), "hotel", soll=1, kn="N-31", name="Hotel am Bahnhofsvorplatz")
# --- Promenade: Hotels und Haus am Kurpark ---
anker("Promenade", 0, 1, 60, 46, 15, 2, None, "hotel", kn="N-31", name="Hotel am Kurpark"); anker("Promenade", 0, 1, 290, 34, 15, 2, None, "hotel", kn="N-31", name="Hotel an der Kurparkkante")
anker("Promenade", 1, -1, 70, 34, 15, 3, None, "gross", kn="N-36", name="Haus am Kurpark")
# --- Wiesenweg: MVZ aus drei Giebelhäusern ---
reihe("Wiesenweg", 0, 1, 6, 24, 2); anker("Wiesenweg", 0, 1, 24+13.2, 26, 18, 0, 6, "mvz", kn="N-34", name="MVZ Nesborg")
# --- Herrenstraße: Wasserseite ---
hf = S["Herrenstraße"]["ast"][0]; fw = auf("Herrenstraße", 0, (30455, 21572))
FC, fwu = bei(hf, fw); fwn = quer(fwu); X = lambda t, q: FC+fwn*t+fwu*q                 # t = Tiefe zum Wasser, q = entlang der Straße
FWF = dict(strasse=re_(X(8+7.5, 0), fwu, 95, 15), gegen=re_(X(8+15+60+7.5, 0), fwu, 95, 15), links=re_(X(8+45, 37.5), fwu, 20, 60), rechts=re_(X(8+45, -40), fwu, 15, 60)); FWH = re_(X(8+45, -2.5), fwu, 60, 60)
belege(re_(X(8+45, 0), fwu, 95, 90)); setze("Herrenstraße", 0, 1, fw, FWF["strasse"], "wehr", soll=2, kn="N-13", name="Feuerwache Nesborg", u=fwu, n=fwn)
ew = auf("Herrenstraße", 0, (30455, 21672)); EW, ewc, ewu, ewn = anker("Herrenstraße", 0, 1, ew, 36, 20, 60, 4, "werk", kn="N-25", name="Altes E-Werk")
RC, rcc, rcu, rcn = anker("Herrenstraße", 0, 1, auf("Herrenstraße", 0, (30452, 21765)), 22, 16, 62, 6, "werk", kn="N-41", name="Ruderclub Nesborg, Bootshaus")
KAI = A((30357, 21420), (30458-8, 21420), (30446, 21840), (30357, 21840)); 
# --- Laurentiusstraße: Kirche und Sandschule, gezählt ab der Lindengasse nach Norden ---
reihe("Laurentiusstraße", 0, 1, 14, 65, 6); lk = S["Laurentiusstraße"]["ast"][0]; lc, lu = bei(lk, 87); ln = quer(lu); lh = lc+ln*(5.5+7+31); belege(re_(lc+ln*(5.5+45), lu, 44, 90)); LAH = re_(lc+ln*(5.5+45), lu, 44, 90)
LA = dict(tuerme=[re_(lh-ln*26.5+lu*k*9, lu, 9, 9) for k in (-1, 1)], schiff=re_(lh-ln*2, ln, 42, 28)); LACH = lh+ln*19
setze("Laurentiusstraße", 0, 1, 87, re_(lh, ln, 62, 28), "kirche", soll=14, kn="N-12", name="St. Laurentius")
reihe("Laurentiusstraße", 0, 1, 110, 127.6, 2); SS, ssc, ssu, ssn = anker("Laurentiusstraße", 0, 1, 152, 46, 14, 3, 20, "schule", kn="N-32", name="Sandschule"); SSH = re_(ssc+ssn*25, ssu, 46, 34); belege(SSH); SST = re_(ssc+ssn*52, ssu, 26, 15); belege(SST, "haus")
# --- Am Sande: Museum ---
asd = S["Am Sande"]["ast"][0]; reihe("Am Sande", 0, -1, 17, 26, 1); FM, fmc, fmu, fmn = anker("Am Sande", 0, -1, 33.6, 14.6, 38, 0, 3, "museum", kn="N-14", name="Brand- und Feuerwehrmuseum")
# --- Sülzviertel ---
reihe("Malerstraße", 0, -1, 6, 40, 4); mp = S["Malerstraße"]["ast"][0]; kc, ku = bei(mp, 62); kn_ = -quer(ku); kh = kc+kn_*(5.5+6+22); KAH = re_(kc+kn_*(5.5+33), ku, 42, 66); belege(KAH)
KA = dict(turm=re_(kh-kn_*16.5, kn_, 11, 11), schiff=re_(kh+kn_*5.5, kn_, 33, 22)); setze("Malerstraße", 0, -1, 62, re_(kh, kn_, 44, 22), "kirche", soll=9, kn="N-15", name="St. Katharinen")
reihe("Malerstraße", 0, 1, 6, 32, 3); BS, bsc, bsu, bsn = anker("Malerstraße", 0, 1, 54, 40, 14, 0, 8, "schule", kn="N-38", name="Berufsbildende Schule Lundharde"); BSW = [re_(bsc+bsn*(38+k*0)+bsu*(k*21), bsn, 56, 18) for k in (-1, 1)]; [belege(h, "haus") for h in BSW]; belege(re_(bsc+bsn*38, bsu, 24, 56))
reihe("Bootsbauerstraße", 0, 1, 12, 56, 5); GS, gsc, gsu, gsn = anker("Bootsbauerstraße", 0, 1, 80, 46, 16, 0, 12, "schule", kn="N-37", name="Gemeinschaftsschule Nesborg"); GSA = re_(gsc+gsn*22, gsn, 28, 16); belege(GSA, "haus"); GSH = [re_(gsc+gsn*24+gsu*k*16, gsn, 32, 14) for k in (-1, 1)]; [belege(h) for h in GSH]
FK, fkc, fku, fkn = anker("Gerberstraße", 0, 1, 330, 24, 42, 3, None, "werk", kn="N-40", name="Freikirche Nesborg")
GSL = anker("Rosenstraße", 0, -1, 300, 12, 22, 0, None, "museum", kn="N-43", name="Gemeindesaal Sülzviertel")[0]
# --- Domhalbinsel ---
DBL = A((29353, 21166), (29727, 20932), (29877, 21173), (29503, 21407)); belege(DBL)
DO = A(29615, 21168)                                          # Dom 118 x 34 m, Querschiff 58 m; Westfassade bei x = 29556
DPL = re_(A(29516, 21168), O_, 80, 96)                        # N-02 Domplatz, 80 m tief
setze("Domplatz", 0, 1, 1, re_(DO, O_, 118, 34), "dom", soll=1, kn="N-01", name="Dom St. Petri")
def dh(sn, nr, x, y, br, ti, art="barock", u=None, **k):      # Haus im Domblock
    u = ein(A(374, -234)) if u is None else u; h = re_(A(x, y), u, br, ti); belege(h, "haus"); c = h.mean(0); return setze(sn, 0, 1, nr, h, art, (c-u*br/2, c+u*br/2), soll=nr, u=u, n=quer(u), **k)
du = ein(A(374, -234)); dv = quer(du)
DPH = [(29453, 21112), (29472.5, 21099.8), (29492, 21087.6), (29511.5, 21075.4)]
for i, (x, y) in enumerate(DPH): dh("Domplatz", 2+i, x, y, 18, 10, **({1: dict(name="Café am Domplatz")}.get(i, {})))
for i, (x, y) in enumerate([(29440, 21276), (29450.5, 21293), (29461, 21310)]): dh("Domplatz", 6+i, x, y, 16.5, 10, u=dv)
dh("Domhof", 1, 29738, 21085, 34, 13, "stift", kn="N-04", name="Dompropstei"); dh("Domhof", 2, 29784, 21066, 30, 13, "stift", u=dv, kn="N-04", name="Domsingschule"); dh("Domhof", 3, 29806, 21140, 40, 14, "stift", u=dv, kn="N-04", name="Bistumsverwaltung")
KRG = re_(A(29612, 21212), O_, 52, 50)                        # N-03 Kreuzgang, südlich am Langhaus
reihe("Stiftsgasse", 0, 1, 14, 34, 1); DS = anker("Stiftsgasse", 0, 1, 56, 26, 12, 1.5, 4, "schule", kn="N-33", name="Domschule")[0]; DSH = re_(DS["mitte"]+DS["n"]*20, DS["u"], 26, 24); belege(DSH)
wa = lage(S["Stintmarkt"]["p"], A(30306, 21420)); AN = anker("Stintmarkt", 0, -1, wa, 24, 11, .5, 1, "werk", name="Bootswerft Andresen")[0]
# --- Landstraße: hier liegt die Nr. 1 (Friedhof) rechts, deshalb sind die Seiten getauscht ---
ls = S["Landstraße"]["ast"][0]; lsu = bei(ls, 300)[1]; lsn = quer(lsu)                 # lsn zeigt nach Süden
for i in range(16):
    s = 62+(i//2)*50; e = anker("Landstraße", 0, -1, s+(i % 2)*.5, 30, 12, 7+(i % 2)*34, 2+2*i, "neubau", name="")[0]; e.pop("name")
BD = anker("Landstraße", 0, -1, lage(ls, A(32215, 22120)), 100, 46, 12, 34, "werk", kn="N-44", name="Busdepot Nesborg")[0]; PW = anker("Landstraße", 0, -1, lage(ls, A(32345, 22085)), 42, 22, 10, 36, "wehr", kn="N-39", name="Polizeiwache Nesborg")[0]
FRC = bei(ls, lage(ls, A(32330, 22092)))[0]+lsn*(16+80); FR = re_(FRC, lsu, 230, 160); belege(FR); fk_ = FRC-lsn*52; setze("Landstraße", 0, 1, lage(ls, FRC), re_(fk_, lsn, 20, 11), "kapelle", soll=1, kn="N-30", name="Friedhof Nesborg")
SPC = bei(ls, 905)[0]+lsn*0; FPL = re_(A(32606, 22098), lsu, 105, 68); ARE = A(32690, 22225); TEN = [re_(A(32560, 22240)+lsu*k*21, lsn, 24, 11) for k in range(4)]
ZUF = A((32524, 21999), (32545, 22045), (32510, 22130), (32530, 22300), (32700, 22290))
setze("Landstraße", 0, 1, 910., re_(A(32562, 22068)-lsn*8, lsu, 26, 9), "gross", soll=3, kn="N-29", name="Fußballplatz, Vereinsheim"); setze("Landstraße", 0, 1, 940., re_(ARE, lsu, 104, 74), "arena", soll=5, kn="N-28", name="Nesborg-Arena"); setze("Landstraße", 0, 1, 960., re_(A(32535, 22268), lsu, 18, 9), "gross", soll=7, name="Tennisclub Nesborg")

# --- alle übrigen Reihen: erst Hauptstraßen, dann Nebenstraßen, dann Gassen ---
AUS = {"Westwall": {(0, 1): 0, (0, -1): 0}}
for hb in (8., 5.5, 4.5, 3.):
    for name, v in S.items():
        if v["hb"] != hb or name in AUSSEN: continue
        for ast, p in enumerate(v["ast"]):
            for seite in (1, -1):
                q, u = bei(p, lang(p)/2); q = q+quer(u)*seite*20
                if name in ("Westwall", "Herrenstraße") and q[0] < bei(p, lang(p)/2)[0][0]: continue        # Wasserseite
                if name in ("Ostwall", "Wallstraße") and not innen(A(*(bei(p, lang(p)*.4)[0]+quer(bei(p, lang(p)*.4)[1])*seite*75)), ORT): continue  # Außenseite des Walls
                if name == "Stintmarkt" and seite == -1: continue                              # Kaikante
                if name == "Promenade" and q[1] < 19510: continue                              # Kurpark
                vorh = [e for e in REIHE.get((name, ast, seite), []) if e.get("soll")]; a = 5. if hb > 4 else 3.
                if name == "Marktgasse" and (ast, seite) == (0, 1): a = 150.
                elif name == "Bahnhofsgasse" and (ast, seite) == (0, -1): a = 90.
                elif vorh: e = max(vorh, key=lambda e: e["s"]); a = e["s"]+abs((e["haus"]-e["mitte"])@bei(p, min(e["s"], lang(p)-.1))[1]).max()+.3
                if name == "Laurentiusstraße" and (ast, seite) == (0, 1): a = 176.
                reihe(name, ast, seite, a, lang(p)-1)

# ======================================================== Nummern ========================================================
ohne = 0
for name in list(S)+["Domplatz", "Domhof"]:
    if name in ("Domplatz", "Domhof"):
        for e in REIHE.get((name, 0, 1), []): e["nr"] = str(e["soll"])
        continue
    basis = 0; tausch = S[name].get("tausch")
    for ast in range(len(S[name]["ast"])):
        hoch = basis
        for seite, z in (((1, 1), (-1, 2)) if tausch else ((1, 2), (-1, 1))):
            nr = basis+z
            for e in sorted(REIHE.get((name, ast, seite), []), key=lambda e: e["s"]):
                e["nr"] = str(nr); hoch = max(hoch, nr)
                if e.get("soll") and e["soll"] != nr: print(f"!! {e.get('name', '?')}: soll {name} {e['soll']}, gezählt {nr}")
                nr += 2
        basis = hoch+hoch % 2
def nahe(name, q): return min((e for e in HAEUSER if e["str"] == name and "name" not in e), key=lambda e: np.hypot(*(e["mitte"]-A(*q))))
LOSE = [("Marktgasse", (31060, 20215), "Bäckerei Grothmann", ""), ("Marktgasse", (31040, 20215), "Café Yildiz", ""), ("Marktgasse", (31130, 20370), "Buchhandlung Andresen", ""), ("Große Bäckerstraße", (31060, 21100), "Kneipe „Zum Anker“", ""), ("Große Bäckerstraße", (31250, 21070), "Physiotherapie Osman", ""), ("Kalkbergstraße", (31440, 19620), "Andenkenladen Schierhorn", ""),
        ("Deichstraße", (31170, 20900), "Seniorenresidenz Domblick", "N-35"), ("Am Sande", (30900, 22080), "Restaurant „Chez Colette“", ""), ("Papenstraße", (31600, 22380), "Bäckereifiliale", ""), ("Wallstraße", (31300, 23590), "Kneipe Ubben", ""), ("Rosenstraße", (30750, 22420), "Metzgerei Focken", ""), ("Bootsbauerstraße", (31370, 22850), "Tischlerei Steenbock", ""), ("Malerstraße", (31130, 22950), "Malerbetrieb Schuback", ""),
        ("Gerberstraße", (30940, 22900), "Schlosserei Nickelsen", ""), ("Stiftsgasse", (29720, 21450), "Laden Sörensen", ""), ("Grüner Weg", (30160, 21450), "Gasthaus Brar", ""), ("Grüner Weg", (30150, 21620), "Werkstatt Vollrath, Chorfenster", "")]
WESTW = dict(LOSE=LOSE); LOSE[6] = ("Westwall", (30420, 20900), "Seniorenresidenz Domblick", "N-35")                      # nahe der Domhalbinsel
for s, q, nm, kn in LOSE: nahe(s, q).update(name=nm, lose=1, **({"kn": kn} if kn else {}))
if __name__ == "__main__":
    from collections import Counter
    print(len(HAEUSER), Counter(e["art"] for e in HAEUSER)); print(sorted(Counter(e["str"] for e in HAEUSER).items(), key=lambda t: -t[1]))
# ============================================================ Höfe, Gärten, Werkstatthallen ============================================================
GAERTEN, HINTER, HALLEN, OBST, HOFG = [], [], [], [], []
STRP = [(n, p) for n, v in S.items() for p in v["ast"]]
def rasterecke(q): d_ = q-M0; return float(d_@eu), float(d_@ev)
for hc, u, n, br, ti, art, name in HOF:                       # Domhalbinsel: jedes Haus mit Hinterhof; Sülzviertel: Werkstatthalle hinter dem Haus
    if art == "barock":
        for tg in (24, 17, 11):
            h = re_(hc+n*(ti/2+.4+tg/2), u, br+4, tg)
            if frei(h) and trocken(h, 3): belege(h, "hof"); HOFG.append(h); OBST += [(hc+n*(ti/2+rng.uniform(5, tg-2))+u*rng.uniform(-br/2, br/2), rng.uniform(1.9, 3.6)) for _ in range(int(rng.integers(1, 4)))]; break
    elif name in SUED or (name == "Sülzstraße" and hc[1] > 22100):
        if rng.random() < .16:
            b_, t_ = rng.uniform(13, 22), rng.uniform(20, 34); h = re_(hc+n*(ti/2+3+t_/2), u, b_, t_)
            if frei(re_(hc+n*(ti/2+3+t_/2), u, b_+2, t_+2)) and trocken(h): belege(h, "hof"); HALLEN.append((h, n))
for x in np.arange(-900, 1450, 25.):                          # Blockinnenhöfe des Barockrasters
    for y in np.arange(-760, 3350, 23.):
        q = M0+eu*(x+rng.uniform(-4, 4))+ev*(y+rng.uniform(-4, 4))
        if not innen(q, ORT): continue
        sued = q[1] > 22180; t = rng.random(); gr = (rng.uniform(7, 10), rng.uniform(9, 14)) if t < .34 else (rng.uniform(15, 22), rng.uniform(14, 20)); h = re_(q, eu, *gr)
        if not trocken(h) or not frei(re_(q, eu, gr[0]+2, gr[1]+2)): continue
        belege(h, "hof")
        if t < .34: HINTER.append((h, (q-ev*gr[1]/2, q+ev*gr[1]/2)))
        else: GAERTEN.append((h, sued)); OBST += [(q+A(*rng.uniform(-6, 6, 2)), rng.uniform(1.8, 3.6)) for _ in range(int(rng.integers(0, 2 if sued else 3)))]
for x in np.arange(28960, 30280, 30.):                        # Gärten zwischen den Zeilen der Halbinsel
    for y in np.arange(20500, 21860, 30.):
        q = A(x+rng.uniform(-8, 8), y+rng.uniform(-8, 8)); h = re_(q, ein(A(1, .1)), rng.uniform(16, 26), rng.uniform(14, 24))
        if innen(q, HALB) and trocken(h, 3) and frei(h): belege(h, "hof"); HOFG.append(h); OBST += [(q+A(*rng.uniform(-9, 9, 2)), rng.uniform(2.2, 4.6)) for _ in range(int(rng.integers(2, 5)))]

# ============================================================ Zeichnen ============================================================
VB = (28500, 18720, 4600, 5450); LEI = 330
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+LEI}" font-family="Georgia, \'Times New Roman\', serif">')
w("<title>Gesamtkarte der Lundharde – Ausschnitt Nesborg</title>")
w("<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt Nesborg -->")
w(f'<defs><clipPath id="blatt"><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"/></clipPath><clipPath id="land"><path d="{K.d(LAND)}"/></clipPath></defs><g clip-path="url(#blatt)">')
w(f'<rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="#3d7fb0"/>')
def gruppe(attr): w(f"<g {attr}>")
def ende(): w("</g>")
def pf(p, zu=True): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
rf = np.random.default_rng(1684)
def baum(c, r): kreis(c, r, P["gruen"], "", ' fill-opacity=".85"')
# --- Land, Marsch mit Gräben ---
fl(LAND, "#d5e0b6", "Landteil, Ufer nach dem Stadtplan", "#17466c", 3); fl(LANDNO, "#dfe7c8", "Nordufer der Nordau", "#17466c", 3)
gruppe('clip-path="url(#land)"')
for a in np.arange(18900, 24500, 260.):
    for x in np.arange(31200, 33200, 150.):
        f = rf.choice(["#d5e0b6", "#cbdaa6", "#dbe5bf", "#d0dcae"], p=[.35, .3, .2, .15]); k = lambda x_, y_: (x_+(y_-21500)*-.06, y_+(x_-32000)*.06)
        if not innen(A(x+75, a+130), ORT): fl([k(x, a), k(x+150, a), k(x+150, a+260), k(x, a+260)], f, "", "#7ea9c4", 1.6)
ende()
fl(HALB, "#c6d3a2", "Domhalbinsel, 1,44 km² im Text", "#17466c", 3); fl(ORT, "#cfc6a6", "Ortsfläche auf dem Landteil", "#a89a78", 1.5)
WAL = np.vstack([S["Ostwall"]["p"][3:], S["Wallstraße"]["p"][1:]])                          # Wallgrün auf der Außenseite des Rings
wn = np.array([quer(bei(WAL, s)[1]) for s in np.append(0, np.cumsum(np.hypot(*np.diff(WAL, axis=0).T)))-np.r_[np.zeros(len(WAL)-1), .1]]); aus = -1
for s in np.arange(10, lang(WAL)-120, 19.):
    c, u = bei(WAL, s)
    for r_ in (14, 27, 40):
        q = c-quer(u)*(r_+rf.uniform(-3, 3))
        if rf.random() < .75 and frei(re_(q, u, 5, 5)) and innen(q, LAND): baum(q, rf.uniform(3, 5.5))
sam([h for h, s_ in GAERTEN if not s_], 'fill="#a9c187" stroke="#7f9a62" stroke-width=".5"', "Begrünte Innenhöfe im Barockraster")
sam([h for h, s_ in GAERTEN if s_], 'fill="#c8bd9c" stroke="#8d8271" stroke-width=".5"', "Werkhöfe im Sülzviertel")
sam(HOFG, 'fill="#b5cb90" stroke="#7f9a62" stroke-width=".7"', "Hinterhöfe und Gärten der Domhalbinsel")
fl(KAI, "#d6d0bf", "Kai am Kanal, gemauerte Böschung", P["grau2"], .8)
# --- Fernstraßen und Bahn ---
FERN = [(A((33200, 19585), (32687, 19983), (32356, 20409), (32304, 20666), (32262, 20918)), 21, "#7fa3cc", "Autobahn A 34, Ende an der Großen Bäckerstraße"), (A((33200, 23610), (32498, 23526), (32125, 23479), (31618, 23443)), 8, "#ffc36a", "B 1 nach Frederikskoog, mündet auf den Ring"),
        (S["Landstraße"]["p"], 6.5, "#ffe9a8", "Landstraße, mündet auf den Ring"), (A((33200, 21050), (32800, 21020), (32470, 21130), (32470, 21500), (32524, 21999), (32527, 22120), (32519, 22200), (32500, 22290), (32470, 22500), (32342, 22999), (32700, 23110), (33200, 23240)), 6.5, "#ffe9a8", "Landstraßen in die Geest"),
        (A((32500, 22290), (32640, 22300)), 6, "#f3ecd8", "Zufahrt zu Sportanlage und Arena"), (A((32660, 23545), (32700, 23600)), 6, "#f3ecd8", "Zufahrt zur Müllverbrennung"), (A(bei(ls, lage(ls, FRC))[0], fk_), 4, "#eadfbf", "Friedhofszufahrt")]
TR = np.vstack([A((31838, 18600), (31838, 18705), (31880, 19060), (31925, 19300), (31915, 19400), (31880, 19485)), [BE+TU*(385-k) for k in range(0, 200, 40)], [BE+TU*150]])
zug(TR, "#b5ada0", 10, "Bahndamm der Hauptstrecke Nordost")
for p, br, f, k in FERN: zug(p, P["kontur"], br+2)
for p, br, f, k in FERN: zug(p, f, br, k)
zug(FERN[0][0], P["papier"], 1.5, "Mittelstreifen A 34")
def nass(q): return not innen(q, LAND) and not innen(q, LANDNO)
def bruecke(p, br, f, k):
    s = [x for x in np.arange(0, lang(p), 4.) if nass(bei(p, x)[0])]
    if s: q = stueck(p, max(min(s)-14, 0), min(max(s)+14, lang(p)-.1)); zug(q, P["kontur"], br+7, k); zug(q, "#cfc7b4", br+5); zug(q, f, br)
bruecke(FERN[0][0], 21, "#7fa3cc", "Autobahnbrücke der A 34 über die Nordau"); zug(FERN[0][0], P["papier"], 1.5); bruecke(TR, 7, "#b5ada0", "Eisenbahnbrücke über die Nordau")
zug(TR, P["schwarz"], 5.4); zug(TR, "#d8d2c2", 3.6); zug(TR, "#b5ada0", 2.6)
fl(re_(BE+TU*85, TU, 175, 44), "#b5ada0", "N-09 Gleisfeld")
for o in (-14, 0, 14): q = np.array([BE+TU*3+TN*o, BE+TU*110+TN*o, BE+TU*190+TN*np.sign(o)*1.4]); zug(q, P["schwarz"], 1.6, "N-09 Kopfgleis"); zug(q, "#d8d2c2", 1)
for o in (-7, 7, 20): fl(re_(BE+TU*62+TN*o, TU, 118, 6), P["papier"], "N-09 Bahnsteig", P["kontur"], .4); fl(re_(BE+TU*50+TN*o, TU, 84, 7.4), "#cfe0ea", "N-09 offene Überdachung auf Stahlstützen", P["kontur"], .4, ' fill-opacity=".6"')
fl(VPL, "#d8d2c2", "Bahnhofsvorplatz, Pflaster", P["grau2"], .8)
for q in ((31462, 19728), (31460, 19746), (31459, 19764), (31500, 19797), (31515, 19799)): baum(A(*q), 3.6)
# --- Kurpark N-18 ---
KP_ = A((30474, 19528), (30500, 19500), (30545, 19420), (30590, 19325), (30705, 19068), (30775, 18992), (30866, 18950), (30985, 18975), (31105, 19045), (31465, 19212), (31580, 19300), (31690, 19398), (31740, 19425), (31840, 19522), (31700, 19510), (31640, 19540), (31560, 19512), (31462, 19502), (30636, 19502), (30580, 19518), (30520, 19575))
fl(KP_, "#a9c48a", "N-18 Kurpark, rund 0,43 km²", P["gruen"], 1.6)
WEG = [A((30483, 19512), (30690, 19452), (30897, 19400), (31181, 19400), (31454, 19452), (31758, 19512)), A((31036, 19508), (31010, 19240), (30985, 18985))]
NW_ = [A((30690, 19452), (30640, 19390), (30690, 19290), (30800, 19235), (30990, 19160), (31100, 19150), (31190, 19190), (31300, 19260), (31420, 19330), (31454, 19452)), A((30800, 19235), (30790, 19120), (30870, 19030), (30990, 19040), (31090, 19090), (31190, 19190)), A((31454, 19452), (31560, 19400), (31500, 19280), (31300, 19260))]
glatt = lambda p: (lambda s: np.array([np.interp(np.linspace(0, s[-1], 60), s, p[:, k]) for k in (0, 1)]).T)(np.append(0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))))
def rund(p):
    q = glatt(p)
    for _ in range(8): q[1:-1] = (q[:-2]+2*q[1:-1]+q[2:])/4
    return q
for p in NW_: zug(rund(p), "#eadfbf", 3.2, "N-18 geschwungener Nebenweg")
for p in WEG: zug(p, "#eadfbf", 5.5, "N-18 Wandelweg")
for p in WEG:
    for s in np.arange(8, lang(p), 15.):
        c, u = bei(p, s)
        for k in (-1, 1): baum(c+quer(u)*k*7.5, 3.8)
KUH = re_(A(30966, 19292), ein(A(293, -20)), 56, 20); WAH = re_(A(30903, 19296), ein(A(293, -20)), 68, 10); TEI = np.array([A(31130, 19300)+A(np.cos(t)*62, np.sin(t)*17+np.cos(t)*10) for t in np.linspace(0, 2*np.pi, 40)[:-1]])
THB = re_(A(31422, 19392), ein(A(210, -14)), 72, 24); THS = [re_(A(31422, 19392)+ein(A(210, -14))*k*44+A(0, -8), ein(A(210, -14)), 16, 34) for k in (-1, 1)]; GRB = re_(A(30715, 19390), ein(A(199, -13)), 180, 12); BRC = A(31191, 19186)
fl(TEI, "#5b9ac4", "N-18 Zierteich mit Trauerweiden", P["kontur"], .8)
KBAU = [KUH, WAH, THB, GRB, TEI]+THS
for q in ((31070, 19285), (31100, 19322), (31160, 19328), (31195, 19310), (31090, 19280)): baum(A(*q), 5)
_z = 0
while _z < 620:
    q = A(rf.uniform(30480, 31840), rf.uniform(18950, 19545)); cl = np.sin(q[0]*.021)+np.cos(q[1]*.027+q[0]*.006)
    if cl < -.15 or not innen(q, KP_) or min(abst(q, p) for p in WEG+[rund(p) for p in NW_]) < 8 or any(innen(q, h) or abst(q, np.vstack([h, h[:1]])) < 9 for h in KBAU) or np.hypot(*(q-BRC)) < 20: _z += .2; continue
    baum(q, rf.uniform(3.2, 6.2)); _z += 1
fl(KUH, "#e4d8bb", "N-21 Kurhaus, 56 m, fünfzehn Achsen", P["kontur"], .6); fl(re_(KUH.mean(0)+A(0, 11), ein(A(293, -20)), 16, 5), "#d9cba6", "N-21 Säulenportikus und Freitreppe", P["kontur"], .4); fl(WAH, "#cfe0ea", "N-21 Wandelhalle 68 m, verglast", P["kontur"], .5); fl(re_(KUH.mean(0)+A(4, 24), ein(A(293, -20)), 48, 18), "#ddd2b4", "N-21 Terrasse", P["grau2"], .5)
fl(THB, "#b9cfd9", "N-20 Thermalbad, Badehalle", P["kontur"], .6); [fl(h, "#d9cba6", "N-20 Seitenflügel", P["kontur"], .5) for h in THS]; fl(GRB, "#8d6b4a", "N-26 Gradierbau 180 x 12 m", P["kontur"], .6); zug([GRB[1:3].mean(0), GRB[[0, 3]].mean(0)], "#4d3826", 2.4)
OK8 = np.array([BRC+9*A(np.cos(t), np.sin(t)) for t in np.arange(8)*np.pi/4+np.pi/8]); fl(OK8, "#d9cba6", "N-19 Brunnenhaus, achteckig", P["kontur"], .6); kreis(BRC, 2.6, "#5f8f86", "N-19 Laterne", f' stroke="{P["kontur"]}" stroke-width=".4"')
MUP = A(31045, 19340); kreis(MUP, 5.5, "#5f8f86", "N-18 Musikpavillon, Kupferdach", f' stroke="{P["kontur"]}" stroke-width=".5"'); fl(re_(A(31240, 19165), ein(A(1, -.1)), 16, 10), "#7fa35c", "N-18 Kräutergarten des Soleclubs", P["grau2"], .5)
# --- Yachthafen, Fähranleger ---
YH = A((29942, 19367), (30261, 19263), (30354, 19310), (30425, 19530), (30036, 19656)); fl(YH, "#4f93c4", "N-27 Yachthafen, eigenes Becken", P["kontur"], 1); mole = np.vstack([YH, YH[:1]]); zug(mole, "#b9ae98", 11, "N-27 Molen"); zug(mole, "#d8d2c0", 7.4)
hy = ein(A(94, 289)); fl(re_(A(29970, 19453), hy, 40, 14), "#4f93c4", "N-27 Hafeneinfahrt 40 m"); kreis(A(29962, 19428), 3, "#f4f1ea", "N-27 Molenfeuer, Fest Rot, auf der Nordmole", f' stroke="{P["rot"]}" stroke-width="1.6"')
BOOT = []
for a, b in (((30330, 19306), (30050, 19397)), ((30348, 19362), (30060, 19456)), ((30366, 19416), (30070, 19512)), ((30384, 19471), (30080, 19570))):
    a, b = A(*a), A(*b); u = ein(b-a); zug([a, b], P["bau"], 4.2); zug([a, b], "#e8e2cf", 3, "N-27 Steg")
    for j in range(19):
        for v_ in (-1, 1): L_ = rf.uniform(7, 11); BOOT.append((a+u*(16+j*14.2)+quer(u)*v_*(2.5+L_/2), quer(u), L_, L_*.31))
sch = lambda c, r, l, b: np.array([c-r*l/2-quer(r)*b/2, c+r*l*.15-quer(r)*b/2, c+r*l/2, c+r*l*.15+quer(r)*b/2, c-r*l/2+quer(r)*b/2])
BOOT = BOOT[:150]; sam([sch(*b) for b in BOOT], f'fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width=".35"', "Boote im Yachthafen, 150 Liegeplätze")
FA = A((30434, 19698), (30255, 19611), (30306, 19507), (30485, 19595)); fl(FA, "#cfc7b4", "Fähranleger, Vorstauflächen", P["kontur"], .8); fu = ein(A(-179, -87)); fq = quer(fu); FM_ = FA.mean(0)
for k in range(5): zug([FM_+fu*-60+fq*(k*11-10), FM_+fu*70+fq*(k*11-10)], P["papier"], .8)
for k, (L_, B_, n_) in enumerate(((59, 13.4, "Linie 1 nach Reetum"), (56, 12.7, "Linie 2 nach Frederikskoog"))): c = A(30262, 19640)+fu*18+A(-51, 104)*0+quer(fu)*(-k*34+2)*1; fl(re_(c+fu*-14, fu, 30, 9), "#b9ae98", "Fährrampe", P["kontur"], .5); fl(sch(c+fu*(16+L_/2-14), fu, L_, B_), P["papier"], f"Fähre {n_}, {L_} x {B_} m".replace(".", ","), P["kontur"], .6)
for n_, z in (("1", A((30150, 19560), (29500, 19640), (28100, 20300))), ("2", A((30150, 19590), (29700, 20150), (29080, 20480), (28840, 20900), (28800, 21600), (29000, 22200), (29192, 24170)))): zug(z, "#e6f0f7", 3, f"Seelinie {n_}", ' stroke-dasharray="22 16" stroke-opacity=".75"')
AG = re_(FM_+fq*38+fu*-58, fu, 26, 12); fl(AG, "#a65f3e", "Abfertigung am Fähranleger", P["kontur"], .5); HM = re_(A(30503, 19468), ein(A(94, 289)), 18, 10); fl(HM, "#efe8d4", "N-27 Hafenmeisterei", P["kontur"], .5); zug(A((30418, 19508), (30482, 19488)), P["kontur"], 7); zug(A((30418, 19508), (30484, 19488)), "#e8e2cf", 5.4, "N-27 Zugang zum Yachthafen"); fl(re_(A(30520, 19425), ein(A(94, 289)), 16, 8), "#efe8d4", "N-27 Sanitärgebäude", P["kontur"], .5); fl(re_(A(30402, 19458), hy, 7, 7), P["rot"], "N-27 Kran", P["kontur"], .5)
# --- Umland ---
fl(re_(A(32702, 23622), O_, 157, 104), "#cfc9b8", "Müllverbrennung und Recyclinghof", P["grau2"], 1.2); fl(re_(A(32675, 23612), O_, 62, 34), "#8d8271", "Müllverbrennung, Kesselhaus", P["kontur"], .7); kreis(A(32718, 23600), 4.5, "#c9c4b6", "Schornstein", f' stroke="{P["kontur"]}" stroke-width=".8"')
for k in range(6): fl(re_(A(32732+(k % 3)*15, 23636+(k//3)*16), O_, 11, 7), ("#a65f3e", "#6f7f5c", "#5b7f9a")[k % 3], "Recyclinghof, Behälter", P["kontur"], .3)
fl(re_(BD["mitte"]-lsn*4, lsu, 128, 72), "#cfc9b8", "N-44 Busdepot, Hof", P["grau2"], .8); fl(re_(PW["mitte"]-lsn*3, lsu, 62, 40), "#cfc9b8", "N-39 Polizeiwache, Hof", P["grau2"], .6)
fl(FR, "#a9c48a", "N-30 Friedhof Nesborg", P["gruen"], 1.5)
for k in (-70, 0, 70): zug([FRC+lsu*k-lsn*72, FRC+lsu*k+lsn*72], "#eadfbf", 4, "N-30 Allee aus Ahorn und Linde")
for k in (-36, 34): zug([FRC-lsu*108+lsn*k, FRC+lsu*108+lsn*k], "#eadfbf", 4, "N-30 Friedhofsweg")
for k in (-70, 0, 70):
    for j in np.arange(-70, 74, 13.):
        for v_ in (-6, 6):
            q = FRC+lsu*(k+v_)+lsn*j
            if np.hypot(*(q-fk_)) > 15: baum(q, 3.4)
for k in (-94, -36, 34, 92):
    for j in (-54, 0, 54): sam([re_(FRC+lsu*(k+a)+lsn*(j+b), lsn, 2.4, 1.2) for a in (-12, -4, 4, 12) for b in (-9, -3, 3, 9)], 'fill="#d9d2c0" stroke="#7a766a" stroke-width=".2"', "Gräberfeld")
fl(FPL, "#86ab66", "N-29 Fußballplatz 105 x 68 m", P["papier"], 1.2); zug([FPL.mean(0)-lsn*34, FPL.mean(0)+lsn*34], P["papier"], .8); kreis(FPL.mean(0), 9.15, "none", "", f' stroke="{P["papier"]}" stroke-width=".8"'); fl(re_(FPL.mean(0)-lsn*40, lsu, 40, 7), "#8d8271", "N-29 überdachte Tribüne", P["kontur"], .5)
for h in TEN: fl(h, "#c07a52", "Tennisplatz", P["papier"], .8)
fl(re_(ARE-lsu*4, lsu, 170, 116), "#cfc9b8", "N-28 Arena, Vorplatz und Parkplätze", P["grau2"], .8); aro = np.array([ARE+lsu*52*np.cos(t)+lsn*37*np.sin(t) for t in np.linspace(0, 2*np.pi, 60)[:-1]])
for v_ in S.values():                                          # Straßenenden im Wasser am Ufer abschneiden
    for i, p_ in enumerate(v_["ast"]):
        s_ = 0
        while s_ < 150 and nass(bei(p_, s_)[0]) and not innen(bei(p_, s_)[0], HALB): s_ += 2
        if 0 < s_ < 150: v_["ast"][i] = p_ = stueck(p_, s_+4, lang(p_)-.1)
        L_ = lang(p_)-.1; s_ = 0
        while s_ < 250 and nass(bei(p_, L_-s_)[0]) and not innen(bei(p_, L_-s_)[0], HALB): s_ += 2
        if 0 < s_ < 250: v_["ast"][i] = stueck(p_, 0, L_-s_-4)
# --- Straßen ---
LS2 = A((32524, 21999), (32527, 22120), (32519, 22200), (32500, 22290)); S["Landstraße"]["ast"] = list(S["Landstraße"]["ast"])+[LS2]     # Landstraße nach Süden, an Sportplatz und Arena vorbei
RANG = [(n, v) for n, v in sorted(S.items(), key=lambda kv: kv[1]["hb"]) if n not in AUSSEN]
BRK = [(BL, 9, "N-23 Lundburgbrücke"), (BH, 12, "N-24 Herrenbrücke")]
for ufer in (A((30195, 20588), (30179, 20736), (30326, 21263), (30326, 21800)), A((30226, 20592), (30210, 20734), (30357, 21259), (30357, 21841))): zug(ufer, P["kontur"], 4.4); zug(ufer, "#a89a88", 3, "N-22 Kanal, gemauerte Böschung")
for p, br, k in BRK:
    zug(p, P["kontur"], br+3); zug(p, "#cfc6b0", br+1.6, f"Brückenzufahrt {k[5:]}", ' stroke-linecap="round"')
    s_ = [x for x in np.arange(0, lang(p), 1.) if nass(bei(p, x)[0]) and not innen(bei(p, x)[0], HALB)]; q = stueck(p, s_[0]-4, s_[-1]+5); f_ = "#a65f3e" if "23" in k else "#cfc7b4"
    for a_ in (1/3, 2/3): c, u = bei(p, s_[0]+(s_[-1]-s_[0])*a_); fl(re_(c, quer(u), br+13, 4), "#8d8271", f"{k}, Pfeiler", P["kontur"], .4)
    zug(q, P["kontur"], br+5, "", ' stroke-linecap="butt"'); zug(q, f_, br+3.8, f"{k}, drei Öffnungen", ' stroke-linecap="butt"'); zug(p, "#efe8d4", br-1.5)
    print(k, "über Wasser", len(s_), "m")
for n, v in RANG:
    for p in v["ast"]: zug(p, P["kontur"], 2*v["hb"]+.4)
for n, v in RANG:
    for p in v["ast"]: zug(p, "#cfc6b0", 2*v["hb"]-.5, f"Gehwege {n}", ' stroke-linecap="round"')
for n, v in RANG:
    for p in v["ast"]: zug(p, P["papier"] if v["hb"] > 6 else "#e6dcc2" if n in DOMH else "#efe8d4" if v["hb"] > 3.2 else "#e3d8bc", v["fb"], f'{v["art"]} {v["fb"]} m, {n}'.replace(".", ","), ' stroke-linecap="round"')
# --- Plätze ---
fl(SAND, "#cdbf95", "N-11 Am Sande 590 x 190 m", P["kontur"], .8); sc0 = A(30961.5, 22171); sq = quer(SU)
for o, b_ in ((-72, 20), (-40, 24), (40, 24), (72, 20)): fl(re_(sc0+sq*o, SU, 566, b_), "#a9c187", "N-11 Rasenbahn", "#7f9a62", .7)
zug([sc0-SU*300, sc0+SU*300], P["kontur"], 11); zug([sc0-SU*300, sc0+SU*300], P["papier"], 9, "Hauptstraße Am Sande, führt durch den Platz")
QUERW = [(np.array([S["Lindenweg"]["p"][-1], sc0+SU*float((S["Lindenweg"]["p"][-1]-sc0)@SU)]), 5.5), (np.array([S["Malerstraße"]["p"][0], sc0+SU*float((S["Malerstraße"]["p"][0]-sc0)@SU)]), 5.5)]
for p, b_ in QUERW: zug(p, P["kontur"], b_+1.6); zug(p, "#efe8d4", b_, "N-11 Querfahrbahn über den Platz")
for o in (-86, -56, 56, 86):
    for k in np.arange(-280, 285, 13.):
        if min(abst(sc0+SU*k+sq*o, p) for p, _ in QUERW) > 8: baum(sc0+SU*k+sq*o, 4.2)
fl(re_(sc0+SU*120+sq*40, SU, 40, 18), "#d8c9a4", "N-11 Spielplatz", P["grau2"], .5); fl(re_(sc0-SU*215-sq*40, SU, 34, 14), "#e0d3ae", "N-11 Boulebahnen", P["grau2"], .5)
fl(MKT, "#c9c1ad", "N-07 Markt 150 x 110 m, Granit in geraden Bahnen", P["kontur"], .7)
for y in range(10, 110, 10): zug([m(1, y), m(149, y)], "#8a6b5a", .7)
for k in range(12): [baum(m(8+k*12.2, y), 3.1) for y in (7, 103)]
for k in range(6): [baum(m(x, 24+k*12.4), 3.1) for x in (8, 142)]
kreis(m(75, 55), 5.2, "#5b9ac4", "N-07 Marktbrunnen", f' stroke="{P["kontur"]}" stroke-width="1.2"'); kreis(m(75, 55), 1.6, "#d9cfb6", "", f' stroke="{P["kontur"]}" stroke-width=".4"')
fl(DBL, "#bccf98", "Domblock", "#8a7f5f", 1.2); DWEG = [A((29453, 21064), (29453, 21089), (29463, 21106), (29478, 21124)), A((29402, 21270), (29482, 21214)), A((29766, 20970), (29705, 21060), (29688, 21122)), A((29848, 21106), (29765, 21106), (29696, 21150)), A((29735, 21262), (29685, 21225), (29664, 21245)), A((29554, 21124), (29688, 21122), (29698, 21168), (29685, 21212), (29664, 21245), (29570, 21245), (29554, 21212))]
for p in DWEG: zug(p, "#d8cdb0", 4.5, "Domblock, gepflasterter Weg")
fl(DPL, "#a9c187", "N-02 Domplatz, 80 m tief", P["grau2"], .8)
for y in (-46, 0, 46): zug([(29476, 21168+y), (29556, 21168+y)], "#d8cdb0", 12 if y == 0 else 5, "N-02 gepflasterter Weg")
for x in (29480, 29516, 29552): zug([(x, 21122), (x, 21214)], "#d8cdb0", 5)
for k in range(7): [baum(A(29482+k*11.4, y), 3.8) for y in (21130, 21206)]
fl(MAH, "#b2c592", "N-08 Kirchhof St. Marien", P["grau2"], .6); fl(LAH, "#b2c592", "N-12 Kirchhof St. Laurentius", P["grau2"], .6); fl(KAH, "#b2c592", "N-15 Kirchhof St. Katharinen", P["grau2"], .6)
for q in [ma+eu*x+ev*y for x in (-40, -28, 34, 42) for y in (-10, 6, 24)]+[lc+ln*t+lu*k for t in (78, 88) for k in (-17, -6, 6, 17)]+[kc+kn_*62+ku*k for k in (-16, -5, 6, 16)]: baum(q, 3.6)
fl(FWH, "#c9c4b6", "N-13 Innenhof der Feuerwache 60 x 60 m", P["grau2"], .5); fl(SSH, "#d8c9a4", "N-32 Schulhof", P["grau2"], .5); fl(DSH, "#d8c9a4", "N-33 Schulhof", P["grau2"], .5)
for h in GSH: fl(h, "#d8c9a4", "N-37 Schulhof", P["grau2"], .5)
# --- Gebäude ---
sam([h for h, _ in HINTER], f'fill="#9a8a70" stroke="{P["kontur"]}" stroke-width=".3"', "Hofgebäude ohne eigene Nummer"); sam([h for h, _ in HALLEN], f'fill="#8d7a66" stroke="{P["kontur"]}" stroke-width=".4"', "Werkstatthalle im Hof, Sheddach")
sam([np.array([h.mean(0)+(h[0]-h[3])*k/2.05+(h[0]-h[1])*o, h.mean(0)-(h[0]-h[3])*k/2.05+(h[0]-h[1])*o]) for h, n in HALLEN for k in (1,) for o in (-.3, -.1, .1, .3)], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".35"', "Sheds", False)
F = dict(giebel=("#b9674a", "#c0714f", "#ad5d42", "#b9674a"), gasse=("#b9674a", "#ad5d42"), barock=("#c98a5e", "#c28256", "#d09468"), neubau=("#b8a48c",), stift=("#b0674a",), rathaus=("#c9a56a",), bahnhof=("#a65f3e",), hotel=("#b06a4c",), gross=("#a65f3e",), mvz=("#b9674a",), wehr=("#9c3126",), werk=("#8f5a44",), schule=("#a65f3e",), museum=("#b0674a",))
ART = dict(giebel="Giebelhaus", gasse="Giebelhaus", barock="Barocke Backsteinzeile, Haus", neubau="Wohnhaus, 25 Wohnungen", hotel="Hotel")
gruppe(f'stroke="{P["kontur"]}" stroke-width=".35"')
for i, e in enumerate(HAEUSER):
    if e["art"] in ("kirche", "dom", "arena", "kapelle"): continue
    nm = (f'{e["kn"]} ' if e.get("kn") else "")+ART.get(e["art"], "Gebäude")+(f', {e["name"]}' if "name" in e else "")
    w(f'<!-- {nm}, {e["str"]} {e["nr"]} --><path d="{pf(e["haus"])}" fill="{F[e["art"]][i*7 % len(F[e["art"]])]}"/>')
ende(); sam([np.array(x) for x in FIRST]+[np.array(x) for _, x in HINTER], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".35"', "Dachfirste", False)
for k, c in (("gegen", "Gegenüberflügel"), ("links", "Linker Flügel"), ("rechts", "Rechter Flügel")): fl(FWF[k], "#9c3126", f"N-13 Feuerwache, {c}", P["kontur"], .5)
for k in range(5): zug([X(8, -30+k*15-7), X(23, -30+k*15-7)], P["kontur"], .4)
fl(SST, "#a65f3e", "N-32 Turnhalle", P["kontur"], .5); fl(GSA, "#a65f3e", "N-37 Aula", P["kontur"], .5); [fl(h, "#8d7a66", "N-38 Werkhalle mit Sheddach", P["kontur"], .5) for h in BSW]
fl(GEM, "#b0674a", "N-08 Rest des Wirtschaftshofs, Gemeindehaus", P["kontur"], .5)
kc_, ku_ = "#a08f6a", "#5f8f86"
def bau(h, f, k, s_=.7): fl(h, f, k, P["kontur"], s_)
def turm(h, k): bau(h, ku_, k); zug([h[0], h[2]], P["kontur"], .4); zug([h[1], h[3]], P["kontur"], .4)
for k in ("quer", "chor", "schiff"): bau(MA[k], kc_, f"N-08 St. Marien, 52 m, {k}")
zug([ma-eu*26, ma+eu*26], P["kontur"], .5); zug([ma+eu*7-ev*13, ma+eu*7+ev*13], P["kontur"], .5); kreis(ma+eu*7, 2, ku_, "N-08 Dachreiter 26 m", f' stroke="{P["kontur"]}" stroke-width=".5"')
kreis(LACH, 12.4, kc_, "N-12 Chorumgang mit Kapellenkranz", f' stroke="{P["kontur"]}" stroke-width=".7"'); bau(LA["schiff"], kc_, "N-12 St. Laurentius 62 x 28 m, Laurentiusstraße 14"); zug([lh-ln*23, lh+ln*26], P["kontur"], .5); turm(LA["tuerme"][0], "N-12 Westturm mit spitzem Helm"); bau(LA["tuerme"][1], kc_, "N-12 Westturm"); kreis(LA["tuerme"][1].mean(0), 4, ku_, "N-12 Zwiebelhaube", f' stroke="{P["kontur"]}" stroke-width=".5"')
bau(KA["schiff"], kc_, "N-15 St. Katharinen 44 x 22 m, Malerstraße 9"); zug([kh-kn_*11, kh+kn_*22], P["kontur"], .5); turm(KA["turm"], "N-15 Westturm 68 m")
# Dom: Westbau, Langhaus mit Kapellen, Querschiff, Chor mit Umgang
bau(re_(A(29596, 21168), O_, 66, 34), "#b98a6a", "N-01 Dom St. Petri, Langhaus, sieben Joche"); bau(re_(A(29635, 21168), O_, 16, 58), "#b98a6a", "N-01 Querschiff 58 m"); chor = np.array([(29643, 21151)]+[(29657+17*np.cos(t), 21168+17*np.sin(t)) for t in np.linspace(-np.pi/2, np.pi/2, 15)]+[(29643, 21185)]); bau(chor, "#b98a6a", "N-01 Chor mit Umgang und Kapellenkranz")
for k in range(8): [zug([(29567+k*8.6, 21168+v_*17), (29567+k*8.6, 21168+v_*20.5)], P["kontur"], 1.1) for v_ in (-1, 1)]
zug([(29563, 21168), (29667, 21168)], P["kontur"], .5); zug([(29635, 21140), (29635, 21196)], P["kontur"], .5); bau(re_(A(29560.5, 21168), O_, 9, 34), "#f1ece0", "N-01 Westfassade aus weißem Kalkstein"); turm(re_(A(29562, 21168), O_, 11, 11), "N-01 Mittelturm 142 m")
for v_ in (-1, 1): kreis(A(29561.5, 21168+v_*13), 5, ku_, "N-01 Flankenturm 116 m", f' stroke="{P["kontur"]}" stroke-width=".6"')
kreis(A(29635, 21168), 7, "#6fa39a", "N-01 Vierungskuppel, Kupfer", f' stroke="{P["kontur"]}" stroke-width=".7"'); kreis(A(29635, 21168), 1.8, P["papier"], "N-01 Laterne")
bau(re_(A(29654, 21190), O_, 10, 6), "#b98a6a", "N-01 Sakristei"); bau(KRG, "#b0674a", "N-03 Kreuzgang, vier Flügel"); fl(re_(A(29612, 21212), O_, 40, 38), "#a9c187", "N-03 Kräutergarten", P["kontur"], .4)
for a in (-1, 1): [fl(re_(A(29612+a*9.5, 21212+b*9), O_, 14, 13), "#7fa35c" if (a, b) != (-1, 1) else "#cdbf95", "N-03 Beet", "#4f7a3c", .7) for b in (-1, 1)]
kreis(A(29612, 21212), 2, "#5b9ac4", "N-03 Brunnen", f' stroke="{P["kontur"]}" stroke-width=".4"')
fl(aro, "#a7b0b5", "N-28 Nesborg-Arena, 4.000 Plätze", P["kontur"], 1); fl(re_(ARE, lsu, 40, 20), "#d9b98a", "N-28 Spielfeld 40 x 20 m", P["papier"], .6)
fl(re_(fk_, lsn, 20, 11), "#a65f3e", "N-30 Friedhofskapelle", P["kontur"], .6); kreis(m(42, 118), 4.2, ku_, "N-06 Rathausturm 34 m, welsche Haube", f' stroke="{P["kontur"]}" stroke-width=".6"'); fl(re_(m(42, 108.6), eu, 12, 3), "#e4d3a4", "N-06 doppelläufige Freitreppe", P["kontur"], .4)
# --- Bäume ---
_n = 0; gruppe(f'fill="{P["gruen"]}" fill-opacity=".72"'); w("<!-- Garten- und Hofbäume -->")
for q, r in OBST:
    if frei(re_(q, O_, 1.4*r, 1.4*r), ("hof",)): w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}"/>'); _n += 1
for _ in range(60):                                           # Bäume im Domblock
    t = rng.random(4); t /= t.sum(); q = (DBL*t[:, None]).sum(0)*.35+DBL[rng.integers(4)]*.65
    if min(abst(q, p) for p in DWEG) > 7 and not any(innen(q, h) or abst(q, np.vstack([h, h[:1]])) < 6 for h in [DPL, KRG, re_(DO, O_, 126, 62)]+[e["haus"] for e in HAEUSER if e["str"] in ("Domplatz", "Domhof")]): w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="4.2"/>')
ende()
# --- Hausnummern ---
HNR = []; gruppe(f'font-size="3.6" text-anchor="middle" fill="{P["papier"]}"'); w("<!-- Hausnummern -->")
for e in HAEUSER:
    c = e["mitte"]; HNR.append([round(float(c[0])), round(float(c[1])), e["nr"], e["str"]])
    if e["art"] in ("giebel", "gasse", "barock"): vn = c-e["n"]*(abs((e["haus"]-c)@e["n"]).max()-3.6); w(f'<text x="{vn[0]:.1f}" y="{vn[1]+1.3:.1f}">{e["nr"]}</text>')
    else: w(f'<text x="{c[0]:.1f}" y="{c[1]+2:.1f}" font-size="6" fill="{P["schwarz"]}">{e["nr"]}</text>')
ende()

# ============================================================ Busnetz und Haltestellen ============================================================
KP, KE = [], {}
def kante(i, j): e = float(np.hypot(*(KP[i]-KP[j]))); KE.setdefault(i, []).append((j, e)); KE.setdefault(j, []).append((i, e))
for p in [v["p"] for n, v in S.items() if v["hb"] >= 4.5]+[SUELZ2, S["Beginenweg"]["zweit"], BL, BH, LS2]:
    vor = None
    for s in np.append(np.arange(0, lang(p), 8.), lang(p)): KP.append(bei(p, s)[0]); vor is not None and kante(vor, len(KP)-1); vor = len(KP)-1
KA_ = np.array(KP)
for i in range(len(KP)):
    dd = np.hypot(*(KA_-KA_[i]).T)
    for j in np.where((dd < 9) & (np.arange(len(KP)) > i+1))[0]: kante(i, int(j))
for i in [i for i in range(len(KP)) if len(KE.get(i, [])) == 1]:
    dd = np.hypot(*(KA_-KA_[i]).T); dd[max(0, i-6):i+7] = 1e9; j = int(np.argmin(dd))
    if dd[j] < 60: kante(i, j)
def bahnweg(a, b):
    i, z = (int(np.argmin(np.hypot(*(KA_-q).T))) for q in (a, b)); D, V, Q = {i: 0}, {}, [(0, i)]
    while Q:
        dd, x = heapq.heappop(Q)
        if x == z: break
        for y, e in KE.get(x, []):
            if dd+e < D.get(y, 1e18): D[y] = dd+e; V[y] = x; heapq.heappush(Q, (dd+e, y))
    r = [z]
    while r[-1] != i: r.append(V[r[-1]])
    return KA_[r[::-1]], D[z]
an_ = lambda n, q: bei(S[n]["p"], lage(S[n]["p"], A(*q)))[0]
HALT = {"Fähranleger": (an_("Promenade", (30470, 19620)), "Promenade, am Fähranleger"), "Kurpark": (an_("Promenade", (31036, 19510)), "Promenade, Ecke Wattstraße, am Wandelweg"), "Bahnhof": (an_("Kalkbergstraße", (31443, 19760)), "Kalkbergstraße, am Bahnhofsvorplatz"),
        "St. Marien": (an_("Kalkbergstraße", (31412, 20215)), "Kalkbergstraße, Ecke Marktgasse"), "Markt": (an_("Deichstraße", (31198, 20295)), "Deichstraße, an der Ostseite des Marktes"), "Große Bäckerstraße": (an_("Große Bäckerstraße", (31260, 21084)), "Große Bäckerstraße, zwischen Deich- und Kalkbergstraße"),
        "Feldstraße": (an_("Große Bäckerstraße", (32190, 20955)), "Große Bäckerstraße, Ecke Feldstraße"), "Westwall": (an_("Westwall", (30430, 21050)), "Westwall, südlich der Lundburgbrücke"), "Kapitelstraße": (an_("Kapitelstraße", (29775, 20887)), "Kapitelstraße, Ecke Stiftsgasse, Zugang zum Dom"), "Stintmarkt": (an_("Stintmarkt", (28934, 21222)), "Stintmarkt, Ecke Beginenweg"),
        "Pfaffenweg": (an_("Stintmarkt", (29660, 21763)), "Stintmarkt, Ecke Stiftsgasse, unterhalb des Pfaffenwegs"), "Herrenbrücke": (an_("Herrenstraße", (30455, 21645)), "Herrenstraße, an der Feuerwache"), "St. Laurentius": (an_("Lindenweg", (30897, 21640)), "Lindenweg, hinter dem Kirchhof"), "Am Sande": (sc0+SU*-90, "Am Sande, Platzmitte"),
        "Ostwall": (an_("Wallstraße", (31562, 22212)), "Ecke Ostwall, Wallstraße und Am Sande"), "Friedhof": (bei(ls, lage(ls, FRC))[0], "Landstraße, vor dem Friedhof"), "Arena": (A(32519, 22200), "Landstraße, zwischen Fußballplatz und Arena"), "St. Katharinen": (an_("Malerstraße", (31150, 22725)), "Malerstraße, vor der Kirche"), "Wallstraße": (an_("Wallstraße", (31110, 23499)), "Wallstraße, Ecke Malerstraße"), "Papenstraße": (an_("Wallstraße", (31785, 23060)), "Wallstraße, östlich der Papenstraße")}
LINIEN = {"1": ("#8a4fa0", "Domhalbinsel", ["Bahnhof", "Kurpark", "Markt", "Große Bäckerstraße", "Westwall", "Kapitelstraße", "Stintmarkt", "Pfaffenweg", "Herrenbrücke", "Am Sande"]), "2": ("#c9781a", "Marktviertel", ["Fähranleger", "Kurpark", "Bahnhof", "St. Marien", "Große Bäckerstraße", "Feldstraße"]),
          "3": ("#1c7a4d", "Sandviertel", ["Fähranleger", "Kurpark", "Markt", "Große Bäckerstraße", "St. Laurentius", "Am Sande", "Ostwall", "Friedhof", "Arena"]), "4": ("#1f5fa8", "Sülzviertel", ["Bahnhof", "St. Marien", "Große Bäckerstraße", "Herrenbrücke", "Am Sande", "St. Katharinen", "Wallstraße", "Papenstraße", "Ostwall"])}
LL = {}
for i, (n, (col, vt, hs)) in enumerate(LINIEN.items()):
    g = 0; teile = []
    for a, b in zip(hs, hs[1:]): p, l_ = bahnweg(HALT[a][0], HALT[b][0]); g += l_; teile.append(p)
    LL[n] = g; p = np.vstack(teile); q = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .2]]; o = (i-1.5)*1.25
    zug(q+A(o, o*.6), col, 1.1, f"Stadtbuslinie {n} {vt}, {g/1000:.1f} km".replace(".", ","), ' stroke-opacity=".9"')
for n, (q, l_) in HALT.items(): kreis(q, 6, P["papier"], f"Haltestelle Nesborg, {n}", f' stroke="{P["rot"]}" stroke-width="2"'); txt(q+A(0, 2.6), "H", 7.4, farbe=P["rot"], fett=True, halo=False)
# --- Beschriftung ---
wi = lambda u: (lambda a: a-180 if a > 90 else a+180 if a <= -90 else a)(float(np.degrees(np.arctan2(u[1], u[0]))))
for n, v in S.items():
    g = 15 if v["hb"] >= 8 else 10 if v["hb"] >= 4.5 else 6.4
    for p in v["ast"]:
        L = lang(p); k = max(1, int(L//(330 if g > 7 else 230)))
        for j in range(k):
            s = L*(j+.5)/k
            if L < len(n)*g*.5: continue
            q, u = bei(p, s)
            for ds in (0, 40, -40, 70, -70, 100, -100):
                if 10 < s+ds < L-10 and min(np.hypot(*(bei(p, s+ds)[0]-h[0])) for h in HALT.values()) > len(n)*g*.28+10+g*2: q, u = bei(p, s+ds); break
            a_ = wi(u); r_ = np.radians(a_); txt(q+A(-np.sin(r_), np.cos(r_))*g*.32, n, g, a_, kursiv=True)
for n, (q, l_) in HALT.items(): txt(q+A(9, -5), n, 9, farbe=P["rot"], fett=True, anker="start")
for e in HAEUSER:
    if "name" not in e or e["art"] in ("kirche", "dom", "arena", "kapelle"): continue
    kurz = e["name"].split(",")[0]; eng = e["art"] in ("giebel", "gasse", "barock")
    if eng: b_ = abs((e["haus"]-e["mitte"])@e["n"]).max() if e["art"] != "barock" else abs((e["haus"]-e["mitte"])@e["u"]).max(); a_ = wi(e["n"] if e["art"] != "barock" else e["u"]); r_ = A(np.cos(np.radians(a_)), np.sin(np.radians(a_))); txt(e["mitte"]+A(-r_[1], r_[0])*1.2, kurz, min(5.2, 2*b_/len(kurz)*1.75), a_, fett=True)
    else: txt(e["mitte"]+A(0, 13), kurz, 8, fett=True)
for q, s, g in ((m(75, 34), "Markt", 14), (ma+ev*17, "St. Marien", 9), (lh+lu*21, "St. Laurentius", 9), (kh+ku*17, "St. Katharinen", 9), (A(29615, 21134), "Dom St. Petri", 11), (A(29516, 21150), "Domplatz", 10), (A(29612, 21245), "Kreuzgang", 7), (A(29770, 21190), "Domhof", 10), (A(30850, 19150), "Kurpark", 40), (KUH.mean(0)+A(0, -15), "Kurhaus", 11), (WAH.mean(0)+A(-6, -9), "Wandelhalle", 8), (THB.mean(0)+A(0, -29), "Thermalbad", 11), (GRB.mean(0)+A(0, -11), "Gradierbau", 11), (BRC+A(0, -14), "Brunnenhaus", 9), (MUP+A(0, 14), "Musikpavillon", 7),
                (A(30130, 19245), "Yachthafen", 26), (A(30330, 19720), "Fähranleger", 13), (AG.mean(0)+A(0, 13), "Abfertigung", 6), (HM.mean(0)+A(0, -9), "Hafenmeisterei", 7), (FRC+lsn*92, "Friedhof Nesborg", 14), (FPL.mean(0)+A(0, 4), "Fußballplatz", 10), (ARE+A(0, 4), "Nesborg-Arena", 12), (A(32595, 22268), "Tennisplätze", 7), (A(32702, 23692), "Müllverbrennung und Recyclinghof", 13), (sc0-sq*62, "Am Sande", 24), (sc0+SU*120+sq*43, "Spielplatz", 6)): txt(q, s, g, fett=True)
for q, s in ((A(31650, 20480), "MARKTVIERTEL"), (A(30880, 21500), "SANDVIERTEL"), (A(31130, 22930), "SÜLZVIERTEL"), (A(29610, 21460), "DOMHALBINSEL")): w(f'<text x="{q[0]}" y="{q[1]}" font-size="78" letter-spacing="10" text-anchor="middle" fill="{P["fachwerk"]}" fill-opacity=".34" font-weight="bold">{s}</text>')
for q, s, g, a_ in ((A(29200, 22700), "Lundsee", 130, 0), (A(30347, 21520), "Kanal", 17, -90), (A(32330, 19010+280), "Nordau", 50, 44), (A(32600, 20060), "A 34", 28, -50), (A(32700, 23520), "B 1 nach Frederikskoog", 18, 7), (A(32000, 22238), "Landstraße", 16, -26), (A(30290, 20855), "Lundburgbrücke", 9, 0), (A(30400, 21645), "Herrenbrücke", 8, 0), (A(31852, 19000), "nach Norderhavn und Reetum", 14, 80)):
    see = s in ("Lundsee", "Kanal", "Nordau"); txt(q, s, g, a_, "#e6f0f7" if see else None, kursiv=True, halo=not see)
txt(A(28560, 18850), "Nesborg", 120, fett=True, anker="start", farbe=P["papier"], halo=False); txt(A(28565, 18908), "30.000 Einwohner · 7,50 km²", 34, anker="start", farbe=P["papier"], halo=False)
ende()
# --- Leiste ---
y0 = VB[1]+VB[3]; w(f'<rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="{LEI}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="3"/>')
for k, (f, t) in enumerate((("#b9674a", "Giebelhaus im Barockraster"), ("#c98a5e", "Backsteinzeile der Halbinsel"), ("#8d7a66", "Werkstatthalle"), ("#9a8a70", "Hofgebäude"), ("#a9c187", "Innenhof, Rasen"), ("#c8bd9c", "Werkhof"), (P["papier"], "Haupt-, Ringstraße"), ("#efe8d4", "Nebenstraße"), ("#e3d8bc", "Gasse"), ("#7fa3cc", "Autobahn"), ("#ffc36a", "Bundesstraße"), ("#b5ada0", "Bahn"))):
    x, y = VB[0]+60+(k//3)*560, y0+50+(k % 3)*86; w(f'<rect x="{x}" y="{y}" width="70" height="38" fill="{f}" stroke="{P["kontur"]}" stroke-width="2"/>'); txt(A(x+88, y+31), t, 36, anker="start", halo=False)
for k, (n, (col, vt, _)) in enumerate(LINIEN.items()): x, y = VB[0]+2330+(k//2)*560, y0+69+(k % 2)*86; zug(A((x, y), (x+70, y)), col, 9); txt(A(x+88, y+12), f"Linie {n} {vt}", 36, anker="start", halo=False)
x, y = VB[0]+3480, y0+150
for k in range(5): w(f'<rect x="{x+k*180}" y="{y}" width="{180}" height="24" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="2"/>')
txt(A(x, y-16), "0", 34, halo=False); txt(A(x+900, y-16), "900 m", 34, halo=False)
fl(A((VB[0]+4500, y0+60), (VB[0]+4534, y0+180), (VB[0]+4500, y0+156), (VB[0]+4466, y0+180)), P["schwarz"], "Nordpfeil"); txt(A(VB[0]+4500, y0+240), "N", 54, fett=True, halo=False)
w("</svg>")

# ============================================================ Register ============================================================
S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}
RN2 = lambda n: f"{n} (Nesborg)" if n in S_ALT else n
ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
for n, v in S.items(): K.reg["strassen"][RN2(n)] = dict(ort="Nesborg", quelle="skript", art=v["art"], breite=v["fb"], verlauf=[ru_(p) for p in v["ast"]])
K.reg["strassen"][RN2("Marktgasse")]["verlauf"].append(ru_(np.vstack([MKT, MKT[:1]])))       # die Marktgasse zählt um den Markt herum
K.reg["strassen"][RN2("Am Sande")]["verlauf"].append(ru_(np.vstack([SAND, SAND[:1]])))
K.reg["wege"] = K.reg.get("wege", [])+[ru_(p) for p in [BL, BH]+DWEG+[p for p, _ in QUERW]]+[ru_([sc0-SU*300, sc0+SU*300]), ru_([bei(ls, lage(ls, FRC))[0], fk_]), ru_([VPL.mean(0), BE]), ru_([VPL.mean(0), HALT["Bahnhof"][0]])]     # Brücken und Wege ohne eigene Nummern
for n, h, b_ in (("Domplatz", DPL, 80), ("Domhof", re_(A(29765, 21110), du, 90, 80), 20)): K.reg["strassen"][RN2(n)] = dict(ort="Nesborg", quelle="skript", art="Platz", breite=b_, verlauf=[ru_(np.vstack([h, h[:1]]))])
K.reg["hausnummern"] += [[x, y, n, RN2(s)] for x, y, n, s in HNR]
K.reg["oeffentlich"] += [dict(name=e["name"], nummer=e.get("kn", ""), adresse=f'{RN2(e["str"])} {e["nr"]}', x=round(float(e["mitte"][0])), y=round(float(e["mitte"][1])), ort="Nesborg") for e in HAEUSER if "name" in e]
K.reg["beschriftungen"] += [[round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["name"]] for e in HAEUSER if "name" in e]
REGIO = [f"Regiobus Nesborg–{o}" for o in ("Frederikskoog", "Langby", "Sandhörn", "Bakendorp", "Holtum", "Osterlund")]
K.hal["haltestellen"] += [dict(ort="Nesborg", name=n, lage=l_, x=round(float(q[0])), y=round(float(q[1])), linien=[f"Stadtlinie {k}" for k, v in LINIEN.items() if n in v[2]]+(REGIO if n == "Bahnhof" else []), umstieg=["RE 1"] if n == "Bahnhof" else ["Seelinien 1 und 2"] if n == "Fähranleger" else []) for n, (q, l_) in HALT.items()]
K.hal["linienwege"].update({f"Nesborg, Stadtlinie {n}": v[2] for n, v in LINIEN.items()})
for n_, x in (("Gesamtkarte_Nesborg.svg", "\n".join(out)), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    print("Linienlängen km", {k: round(v/1000, 1) for k, v in LL.items()}, "Bäume", _n, "Höfe", len(GAERTEN)+len(HOFG), "Hallen", len(HALLEN), "Hofgebäude", len(HINTER)); print("Doppelte Straßennamen", [n for n in S if n in S_ALT])
    for e in HAEUSER:
        if "name" in e: print(f'  {e.get("kn", "")} {e["name"]}: {e["str"]} {e["nr"]}')
