#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 4: Frederikskoog mit Kleinem Hafen und Yachthafen, freigegeben am 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 bis 3 (Langby, Reetum, Nesborg); diese bleiben unverändert und laufen zuerst.
Straßenachsen, Grachten, Ringstraße und Gleis stammen aus Frederikskoog_Ortsplan (Einheit / 0,2579 + 22149 / 30108), der Kleine Hafen aus
KleinerHafen_Plan (Einheit / 1,15 + 24828 / 30502,5), Ufer, B 1 und Yachthafen aus der Landschaftskarte (Einheit / 0,02117), Maße aus dem Gebäudeführer.
Eigener fester Zufallsstartwert (1687), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Frederikskoog.py [Zielordner]
schreibt Gesamtkarte_Frederikskoog.svg und ergänzt Strassenregister.json und Haltestellen.json um Frederikskoog.
"""
import contextlib, heapq, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_FREDERIKSKOOG"): import Gesamtkarte_Nesborg                 # lädt auch Reetum, schreibt in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, stueck, innen, abst, lage
out = K.out; out.clear()
rng = np.random.default_rng(1687)

# ======================================================== Grundlagen aus den Plänen ========================================================
VB = (22200, 30350, 4000, 4000); LEI = 330
O_, S_ = A(1, 0), A(0, 1)
RING = A((24132, 30821), (23860, 30799), (23698, 30919), (23495, 31278), (23365, 31971), (23192, 32104), (22824, 32165), (22703, 32322), (22739, 32583), (23001, 32923), (23133, 33246), (23410, 33467), (23693, 33531), (23966, 33687),
         (24537, 33759), (25114, 33647), (25354, 33427), (25469, 33160), (25414, 32216), (25213, 31585), (25181, 31537), (25016, 31364), (24453, 31315), (24417, 31276), (24132, 30821))
ORT = RING[:-1]
# Ufer der Lehne aus der Landschaftskarte; neben dem Ort 60 bis 110 m weiter östlich, weil die Ringstraße des Ortsplans sonst im Wasser läge
LAND = A((21900, 29800), (22447, 29872), (22659, 30014), (23769, 30241), (24058, 30189), (24402, 29901), (24560, 29700), (25105, 29700), (25160, 30250), (25195, 30600), (25230, 30680), (25120, 31250), (25200, 31345), (25290, 31440), (25340, 31600), (25385, 31748), (25430, 31940), (25480, 32160),
         (25515, 32330), (25545, 32700), (25560, 33160), (25500, 33420), (25425, 33700), (25378, 34000), (25380, 34600), (21900, 34600))
hp = lambda x, y: (x/1.15+24828, y/1.15+30502.5)              # Hafenplan
HP = lambda *p: A(*[hp(*q) for q in p])
HAFEN = HP((716.3, 150), (336, 226), (260, 856.2), (292.5, 981.1), (716.3, 915.9), (759.8, 872.5), (776.1, 448.8))
KAIM = HP((728, 207.5), (751, 322.5), (774, 495), (767.1, 667.5), (761.4, 840), (720, 886))
ug = ein(A(1161, 2505)); vg = ein(A(2265, -1050))             # Achsen des Rasters: nach Süden, nach Osten
M_ = ("Hauptstraße, Klinker im Fischgrät", 8.0, 9.0); H_ = ("Hauptstraße, Klinker im Fischgrät", 7.0, 7.0); GR = ("Gracht mit zwei Uferstraßen, Klinker im Fischgrät", 21.5, 6.0)
SZ = ("Straße am Sielzug, zwei Fahrbahnen, Klinker im Fischgrät", 9.0, 3.5); N_ = ("Nebenstraße, Klinker im Fischgrät", 5.0, 5.5); G_ = ("Gasse, Klinker im Fischgrät", 3.0, 3.8); R_ = ("Ringstraße, asphaltiert", 5.5, 6.5); L_ = ("Zufahrtstraße, asphaltiert", 4.5, 6.0)
S = {}
def st(name, art, *pts, **k): S[name] = dict(name=name, art=art[0], hb=art[1], fb=art[2], p=A(*pts), **k)
def ring_zu(p, weit=260):                                     # Straßenenden bis zur Ringstraße verlängern
    p = [np.array(q, float) for q in p]
    for vorn in (True, False):
        a, b = (p[0], p[1]) if vorn else (p[-1], p[-2]); u = ein(a-b); best = None
        for c, e in zip(RING[:-1], RING[1:]):
            M = np.array([u, c-e]).T
            if abs(np.linalg.det(M)) < 1e-9: continue
            t, s = np.linalg.solve(M, c-a)
            if -120 < t < weit and 0 <= s <= 1 and (best is None or abs(t) < abs(best)): best = t
        if best is not None:
            q = a+u*best
            if vorn: p[0] = q
            else: p[-1] = q
    return np.array(p)
st("Am Markt", M_, *ring_zu(A((23618, 31149), (24779, 33654))))
st("Prinzenstraße", M_, *ring_zu(A((23705, 31015), (24386, 32554), (24713, 33149)))[:2], (24733, 33186))
st("Westersielzug", SZ, (23208, 32625), (23240, 32685), (23291, 32752), (23405, 32824), (23610, 32894), (23796, 33005), (23981, 33048), (24178, 33139), (24469, 33205), (24733, 33186), zweit=ring_zu(A((23208, 32625), (23105, 32599), (22805, 32324)))[[0, 1, 2]])
st("Ostersielzug", SZ, (24125, 31983), (24090, 32068), (24006, 32175), (23786, 32377), (23652, 32469), (23603, 32493), (23208, 32625))
st("Am Binnenhafen", H_, *ring_zu(A((23956, 30867), (23963, 31056), (23981, 31136), (24122, 31518), (24173, 31613), (24256, 31721), (24512, 31755), (24806, 31705), (24861, 31701), (25185, 31718))))
st("Westergracht", GR, (25058, 31490), (22793, 32540)); st("Ostergracht", GR, (25376, 32471), (23406, 33384))
for n, a, b in (("Kooggasse", (22815, 32257), (23304, 33312)), ("Marschstraße", (22970, 32185), (23557, 33451)), ("Webergasse", (23144, 32155), (23777, 33520)), ("Mennonitenstraße", (23299, 32084), (24023, 33645)), ("Flüchtlingsgasse", (23421, 31941), (24223, 33672)),
                ("Tulpenstraße", (23478, 31659), (24417, 33685)), ("Hollandgasse", (23529, 31362), (24605, 33683)), ("Freiheitsstraße", (24050, 30864), (25250, 33453)), ("Fischergasse", (24472, 31369), (25359, 33282)), ("Kanalstraße", (24666, 31382), (25410, 32986)),
                ("Waagegasse", (24860, 31394), (25382, 32520)), ("Herzogstraße", (25119, 31548), (25204, 31731))): st(n, G_ if n.endswith("gasse") else N_, *ring_zu(A(a, b), 520))
st("Polderstraße", N_, (24898, 33241), (25000, 33208), (25453, 33200), neu=1)
st("Moppengasse", G_, (24898, 33241), (24942, 33339), (25134, 33530), (25215, 33553), neu=1); st("Klinkerweg", G_, (24852, 33698), (24862, 33650), *ring_zu(A((25215, 33486), (24862, 33650)), 130)[:1], neu=1)
_s = lage(RING, S["Am Markt"]["p"][-1]); _r = np.vstack([stueck(RING, _s, lang(RING)), stueck(RING, 0, _s)[1:]])
st("Ringstraße", R_, *_r)                                      # beginnt am Südende der Straße Am Markt, läuft gegen den Uhrzeigersinn
st("Zum Kleinen Hafen", L_, (24934, 31357), *HP((180, 919), (283, 897.5), (292.2, 771), (303.7, 633), (315.2, 495), (326.7, 357), (340.5, 265)), neu=1)
st("Am Yachthafen", L_, bei(RING, lage(RING, A(25330, 31950)))[0], (25378, 31935), (25425, 32130), (25470, 32300), neu=1)
CAMP = A(bei(RING, lage(RING, A(24700, 31336)))[0], (24760, 31100), (24800, 30515), (24752, 29665))
st("Landzungenweg", L_, *CAMP, neu=1)
BAUS = ("Ringstraße", "Zum Kleinen Hafen", "Am Yachthafen", "Landzungenweg")
MP0 = bei(S["Prinzenstraße"]["p"], lage(S["Prinzenstraße"]["p"], A(24279, 32313)))[0]  # Mitte der Marktkante an der Prinzenstraße
MB, MT = 110., 96.                                            # Marktplatz: Tiefe nach Osten, Länge entlang der Prinzenstraße
m = lambda x, y: MP0+vg*(8.6+x)+ug*(y-MT/2)                    # Marktkoordinaten ab der Nordwestecke
MKT = np.array([m(0, 0), m(MB, 0), m(MB, MT), m(0, MT)]); MM = m(MB/2, MT/2)
for n, v in S.items():
    p = v["p"]
    if n in BAUS: v["ast"] = [p]; continue
    if n in ("Polderstraße", "Moppengasse", "Klinkerweg"): v["ast"] = [p]; continue
    if n == "Westersielzug": v["ast"] = [p[::-1], v["zweit"]]; continue
    if n == "Ostersielzug": v["ast"] = [p]; continue
    s0 = lage(p, MM); v1, v2 = stueck(p, 0, s0)[::-1] if s0 > 30 else None, stueck(p, s0, lang(p)) if lang(p)-s0 > 30 else None
    if n.endswith("gracht"): v1, v2 = v2, v1                   # Grachten: zuerst nach Osten
    v["ast"] = [q for q in (v2, v1) if q is not None]
    if n == "Am Binnenhafen": v["ast"] = [p[:6][::-1], p[5:]]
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
def trocken(p, r=3): return all(innen(q, LAND) for q in p) and min(abst(q, LAND) for q in p) > r
for n, v in S.items():
    for p in v["ast"]:
        for a, b in zip(p[:-1], p[1:]):
            L = np.hypot(*(b-a))
            if L > .5: belege(re_((a+b)/2, (b-a)/L, L+1, 2*v["hb"]-.3), "strasse")
        for q, r in ((p[0], p[1]), (p[-1], p[-2])): belege(re_(q, ein(r-q), v["fb"]+2, 2*v["hb"]-1), "strasse")

AUSL = [A((25040, 31498), (25200, 31424), (25300, 31440)), A((25360, 32478), (25470, 32427), (25540, 32427))]       # Mündung der Grachten in die Lehne
SIA = [A((24125, 31983), (24098, 31935)), A((22805, 32324), (22790, 32400), (22830, 32524))]
for q in AUSL+SIA:
    for x, y in zip(q[:-1], q[1:]): belege(re_((x+y)/2, ein(y-x), np.hypot(*(y-x)), 22 if q[0][0] > 25000 else 8), "strasse")

# ======================================================== Häuser ========================================================
HAEUSER, FIRST, HOF, REIHE = [], [], [], {}
def setze(sn, ast, seite, s, h, art, first=None, **k):
    e = dict(str=sn, ast=ast, seite=seite, s=float(s), haus=h, mitte=h.mean(0), art=art, **k); HAEUSER.append(e); REIHE.setdefault((sn, ast, seite), []).append(e); belege(h, "haus")
    if first is not None: FIRST.append(first)
    return e
def grund(name, ast, seite, s, br, ti, vor):
    v = S[name]; c, u = bei(v["ast"][ast], s); n = quer(u)*seite; hc = c+n*(v["hb"]+vor+ti/2); return hc, u, n, re_(hc, u, br, ti)
def anker(sn, ast, seite, s, br, ti, vor, art, **k):          # festes Bauwerk, Nummer aus der Zählung
    hc, u, n, h = grund(sn, ast, seite, s, br, ti, vor); return setze(sn, ast, seite, s, h, art, (hc-n*ti/2, hc+n*ti/2) if art == "giebel" else None, fest=1, u=u, n=n, **k), hc, u, n
def auf(name, ast, q): return lage(S[name]["ast"][ast], A(*q))
#            Breite        Tiefe
STIL = dict(gracht=((6.6, 8.4), (15, 20)), haupt=((6.6, 8.6), (14, 19)), strasse=((6.4, 8.0), (12, 16)), gasse=((6.0, 7.4), (10, 13)))
def stil(name): hb = S[name]["hb"]; return "gracht" if hb > 20 else "haupt" if hb > 6.5 else "gasse" if hb < 4 else "strasse"
# --- Marktplatz: gezählt rechtsherum ab der Alten Waage ---
belege(MKT); MZ = [0]
def wand(x, richt, br, ti, art="giebel", **k):
    MZ[0] += 1; h = re_(m(x, -ti/2-.6 if richt == "N" else MT+ti/2+.6), vg, br, ti); n = -ug if richt == "N" else ug; c = h.mean(0)
    e = setze("Marktplatz", 0, 1, MZ[0], h, art, (c-n*ti/2, c+n*ti/2), u=vg, n=n, **k); e["nr"] = str(MZ[0]); HOF.append((c, vg, n, br, ti, "haupt", "Marktplatz")); return e
WAAGE = wand(6.2, "N", 11, 18, kn="K-14", name="Alte Waage")
for i in range(11): wand(16.2+i*8.8, "N", 8.5, 15+(i*7 % 4))
KIH = re_(m(MB+44, MT/2), vg, 80, 88); belege(KIH); KC = m(MB+40, MT/2)
MZ[0] += 1; KI = setze("Marktplatz", 0, 1, MZ[0], re_(KC, vg, 30, 12), "kirche", kn="K-15", name="Kirche Frederikskoog", u=vg, n=ug); KI["nr"] = str(MZ[0])
for i in range(12):
    if i == 6: RAT = wand(4.6+i*9.1, "S", 9, 20, kn="K-33", name="Rathaus Frederikskoog")
    else: wand(4.6+i*9.1, "S", 8.7, 15+(i*5 % 4))
# --- Bahnhof: zwei Bahnsteiggleise, Ladegleis; Achse nach dem Gleis im Ortsplan ---
TU = ein(A(310, -140)); TN = quer(TU); PB = A(23484, 32942.5); gl = lambda a, o: PB-TU*a+TN*o     # a = Meter vom Prellbock nach Westen, o = nach Süden
belege(re_(gl(60, 8), TU, 120, 46)); 
for a in range(140, 420, 40): belege(re_(gl(a+20, 4), TU, 41, 24))
VPL = re_(gl(58, -56), TU, 64, 50); belege(VPL); belege(re_(gl(58, -95), TU, 9, 36)); BF = setze("Westersielzug", 0, -1, auf("Westersielzug", 0, gl(58, -110)), re_(gl(58, -24), TU, 26, 11), "bahnhof", kn="K-16", name="Bahnhof Frederikskoog", fest=1)
# --- Mennonitenhaus, Friedhof, Koogblick ---
sm = auf("Prinzenstraße", 0, (24300, 32469)); ME, mc, mu, mn = anker("Prinzenstraße", 0, 1, sm, 13, 24, 0, "menno", kn="K-13", name="Mennonitenhaus"); FRM = re_(mc+mu*(6.5+21)-mn*1, mu, 40, 24); belege(FRM)
KO, koc, kou, kon = anker("Prinzenstraße", 0, -1, sm+150, 16, 46, 0, "heim", kn="K-32", name="Seniorenheim Koogblick"); KOG = re_(koc+kou*26, kou, 34, 44); belege(KOG)
# --- Feuerwache an der Ostergracht ---
fs = auf("Ostergracht", 1, (24192, 33020)); FW, fc, fu, fn = anker("Ostergracht", 1, -1, fs, 24, 16, 2, "wehr", kn="K-17", name="Feuerwache Frederikskoog"); FWH = re_(fc+fn*23, fu, 44, 30); belege(FWH)
# --- Schulen und Kindergarten ---
GS, gsc, gsu, gsn = anker("Freiheitsstraße", 0, 1, 62, 13, 26, 4, "schule", kn="K-34", name="Grundschule Frederikskoog"); GE, gec, geu, gen = anker("Freiheitsstraße", 0, 1, 96, 26, 34, 4, "schule", kn="K-35", name="Gemeinschaftsschule Frederikskoog")
SH = re_((gsc+gec)/2+gsn*44, gsu, 66, 44); belege(SH)
KG, kgc, kgu, kgn = anker("Tulpenstraße", 0, -1, 260, 22, 14, 4, "schule", name="Kindergarten"); KGG = re_(kgc+kgn*22, kgu, 34, 28); belege(KGG)
# --- Ringstraße: Supermarkt, Bauhof, Sportplatz ---
SM, smc, smu, smn = anker("Ringstraße", 0, 1, 190, 50, 30, 34, "markt", name="Supermarkt"); SMP = re_(smc-smn*31, smu, 64, 30); belege(SMP)
bs = auf("Ringstraße", 0, (23075, 33105)); BA, bac, bau_, ban = anker("Ringstraße", 0, 1, bs, 46, 14, 34, "werk", name="Bauhof Frederikskoog"); BAH = re_(bac-ban*21, bau_, 56, 28); belege(BAH)
ss = auf("Ringstraße", 0, (23560, 33500)); sc_, su_ = bei(S["Ringstraße"]["p"], ss); sn_ = quer(su_); SPL = re_(sc_+sn_*75, su_, 105, 68); belege(SPL); VH = setze("Ringstraße", 0, 1, ss-75, re_(sc_+sn_*30-su_*72, su_, 18, 9), "gross", name="Sportplatz, Vereinsheim SV Frederikskoog", fest=1, u=su_, n=sn_)
# --- Yachthafen ---
YHB = A((25385, 31800), (25412, 31885), (25446, 32010), (25480, 32140), (25786, 32140), (25760, 31800))
HMT = setze("Am Yachthafen", 0, -1, 40, re_(A(25404, 31925), O_, 8, 8), "hafen", name="Hafenmeisterei des Yachthafens", kn="K-42", fest=1); SAN = setze("Am Yachthafen", 0, 1, 60, re_(A(25374, 32000), ug, 16, 8), "hafen", name="Sanitärgebäude", kn="K-42", fest=1)
BVL = setze("Am Yachthafen", 0, -1, 250, re_(A(25466, 32195), ug, 14, 8), "hafen", name="Bootsverleih", fest=1); QUA = setze("Am Yachthafen", 0, 1, 225, re_(A(25412, 32160), ug, 6.1, 2.4), "hafen", name="Rettungsquad, Container", fest=1)
# --- Kleiner Hafen, Bauten nach dem Hafenplan ---
belege(HAFEN); hr = lambda x0, y0, x1, y1: HP((x1, y1), (x0, y1), (x0, y0), (x1, y0))
ZH = S["Zum Kleinen Hafen"]["ast"][0]
def hbau(x0, y0, x1, y1, art, name): h = hr(x0, y0, x1, y1); return setze("Zum Kleinen Hafen", 0, 1, lage(ZH, h.mean(0)), h, art, name=name, fest=1, kn="K-43")
FIH = hbau(467, 788.2, 593.5, 868.8, "halle", "Fischhalle mit Eismaschine"); L2 = hbau(490, 656, 662.5, 759.5, "halle", "Lagerhalle Stückgut 2"); L1 = hbau(490, 529.5, 662.5, 633, "halle", "Lagerhalle Stückgut 1"); WG = hbau(329, 495, 409.5, 541, "waage", "Fahrzeugwaage"); BUE = hbau(345, 288, 448.5, 357, "hafen", "Hafenbüro")
# --- alle übrigen Reihen: Gruppen von Giebelhäusern, dicht an Grachten und Markt, nach außen lockerer ---
FAK = float(os.environ.get("FAK", "1"))
def dichte(name, q):
    d_ = np.hypot(*(q-MM)); k = stil(name); a, b, r = dict(gracht=(.95, .30, 1000), haupt=(.85, .06, 900), strasse=(.52, .05, 900), gasse=(.40, .04, 900))[k]
    return FAK*(a+(b-a)*min(d_/r, 1))
def reihe(name, ast, seite, a, b):
    k = stil(name); B, T = STIL[k]; s = a; rest = 0
    while s < b-4:
        if rest <= 0:
            if rng.random() < dichte(name, bei(S[name]["ast"][ast], s)[0]): rest = int(rng.integers(5, 12))
            else: s += rng.uniform(26, 48); continue
        br = rng.uniform(*B); ti = rng.uniform(*T)
        if s+br > b+.3: break
        hc, u, n, h = grund(name, ast, seite, s+br/2, br-.2, ti, 0)
        if not (frei(h) and trocken(h) and all(innen(q, ORT) for q in h)): s += 2.; continue
        setze(name, ast, seite, s+br/2, h, "giebel", (hc-n*ti/2, hc+n*ti/2), u=u, n=n, stil=k); HOF.append((hc, u, n, br, ti, k, name)); s += br; rest -= 1
        if rest == 0: s += rng.uniform(8, 26)
for hb in (21.5, 8., 7., 9., 5., 3.):
    for name, v in S.items():
        if v["hb"] != hb or name in BAUS: continue
        for ast, p in enumerate(v["ast"]):
            for seite in (1, -1): reihe(name, ast, seite, 3., lang(p)-1)
# ======================================================== Nummern ========================================================
for name in S:
    basis = 0
    for ast in range(len(S[name]["ast"])):
        hoch = basis
        for seite, z in ((1, 2), (-1, 1)):
            nr = basis+z
            for e in sorted(REIHE.get((name, ast, seite), []), key=lambda e: e["s"]): e["nr"] = str(nr); hoch = max(hoch, nr); nr += 2
        basis = hoch+hoch % 2
def nahe(name, q): return min((e for e in HAEUSER if e["str"] == name and "name" not in e), key=lambda e: np.hypot(*(e["mitte"]-A(*q))))
LOSE = [("Prinzenstraße", (24250, 32200), "Bäckerei Hattendorf", ""), ("Prinzenstraße", (24180, 32020), "Metzgerei", ""), ("Prinzenstraße", (24330, 32440), "Apotheke", ""), ("Prinzenstraße", (24060, 31850), "Schuhmanufaktur Kuiper", ""), ("Prinzenstraße", (24440, 32700), "Bonbonkocherei", ""),
        ("Prinzenstraße", (24480, 32760), "Goldschmiede", ""), ("Prinzenstraße", (24020, 31760), "Schneiderei", ""), ("Prinzenstraße", (24560, 32900), "Buchbinderei", ""), ("Am Markt", (24190, 32400), "Hausarztpraxis Cornelsen", ""), ("Mennonitenstraße", (23600, 32750), "Hausarztpraxis Petersen", ""), ("Am Markt", (24040, 32050), "Zahnarztpraxis", ""),
        ("Westergracht", (24330, 31790), "Kaffeerösterei Postma", ""), ("Westergracht", (24700, 31640), "Seglerschneiderei van Dijk", ""), ("Ostergracht", (24560, 32870), "Töpferei", ""), ("Ostergracht", (24900, 32720), "Korbmacherei", ""), ("Westergracht", (23850, 32080), "Seifensiederei", ""), ("Westergracht", (23500, 32230), "Wohnung Lindqvist", "K-46")]
for s, q, nm, kn in LOSE: nahe(s, q).update(name=nm, lose=1, **({"kn": kn} if kn else {}))
if __name__ == "__main__":
    from collections import Counter
    print(len(HAEUSER), Counter(e["art"] for e in HAEUSER)); print(sorted(Counter(e["str"] for e in HAEUSER).items(), key=lambda t: -t[1]))
# ============================================================ Gärten ============================================================
GAERTEN, BEETE, OBST = [], [], []
rf = np.random.default_rng(1962)
for hc, u, n, br, ti, k, name in HOF:                         # hinter jedem Haus ein schmaler Garten
    for tg in (30, 20, 12, 7):
        h = re_(hc+n*(ti/2+.3+tg/2), u, br-.4, tg)
        if frei(h) and trocken(h) and all(innen(q, ORT) for q in h):
            belege(h, "hof"); GAERTEN.append(h)
            if rf.random() < .5: OBST.append((hc+n*(ti/2+rf.uniform(5, tg-2)), rf.uniform(1.8, 3.2)))
            break
for a in np.arange(-2250, 1750, 25.):                         # offene Flächen im Raster: Wiesen, Nutzgärten und Obstwiesen auf Koogland, ungleiche Parzellen
    for b in np.arange(-1750, 1750, 23.):
        q = MM+ug*a+vg*b+rf.uniform(-4, 4, 2)
        if not innen(q, ORT): continue
        t = rf.random(); l_, b_ = rf.uniform(30, 84), rf.uniform(24, 50)
        for f in (1, .62, .38):
            h = re_(q, ug, l_*f, b_*f)
            if all(innen(x, ORT) for x in h) and trocken(h) and frei(re_(q, ug, l_*f+3, b_*f+3)): break
        else: continue
        l_, b_ = l_*f, b_*f; belege(h, "hof")
        if t > .42 and min(l_, b_) > 12 and t < .62: BEETE.append((h, .9))
        elif t <= .24: BEETE.append((h, t)); OBST += [(q+ug*(i-l_/2)+vg*(j-b_/2)+rf.uniform(-1.2, 1.2, 2), rf.uniform(2.1, 3.3)) for i in np.arange(5, l_-3, 9.) for j in np.arange(5, b_-3, 9.) if rf.random() < .8]
        else:
            BEETE.append((h, .5))
            if rf.random() < .4: OBST.append((q+rf.uniform(-.4, .4)*l_*ug+rf.uniform(-.4, .4)*b_*vg, rf.uniform(2.5, 4.8)))

# ============================================================ Zeichnen ============================================================
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+LEI}" font-family="Georgia, \'Times New Roman\', serif">')
w("<title>Gesamtkarte der Lundharde – Ausschnitt Frederikskoog</title>")
w("<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt Frederikskoog -->")
w(f'<defs><clipPath id="blatt"><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"/></clipPath><clipPath id="land"><path d="{K.d(LAND)}"/></clipPath></defs><g clip-path="url(#blatt)">')
WASSER = "#3d7fb0"; w(f'<rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="{WASSER}"/>')
KON = P["kontur"]
def gruppe(attr): w(f"<g {attr}>")
def ende(): w("</g>")
def pf(p, zu=True): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
def baum(c, r): kreis(c, r, P["gruen"], "", ' fill-opacity=".85"')
B1 = A((21729, 33302), (23382, 33869), (25130, 34105), (27775, 33821)); STICH = np.array([[25130, 34105], bei(RING, lage(RING, A(25100, 33650)))[0]], float)
fl(LAND, "#d5e0b6", "Marsch am Südufer, Ufer nach der Landschaftskarte, am Ort nach dem Ortsplan", "#17466c", 3)
# --- Marsch mit Gräben, gleichlaufend zum Raster ---
gruppe('clip-path="url(#land)"')
for a in np.arange(-2600, 2900, 210.):
    for b in np.arange(-2600, 2600, 120.):
        q = MM+ug*a+vg*b
        if VB[0]-150 < q[0] < 25700 and VB[1]-150 < q[1] < VB[1]+VB[3]+150 and not innen(q, ORT): fl(re_(q, ug, 210, 120), rf.choice(["#d5e0b6", "#cbdaa6", "#dfe3b4", "#e2d9a2", "#d0dcae"], p=[.33, .27, .14, .1, .16]), "", "#7ea9c4", 1.6)
ende()
fl(ORT, "#cdd3a4", "Ortsfläche innerhalb der Ringstraße", "#a89a78", 1.2)
sam([h for h, t in BEETE if t < .45], 'fill="#b9cf94" stroke="#7f9a62" stroke-width=".5"', "Obstwiesen im Raster"); sam([h for h, t in BEETE if .45 <= t < .75], 'fill="#c8d6a0" stroke="#9db07a" stroke-width=".5"', "Wiesen im Raster"); sam([h for h, t in BEETE if t >= .75], 'fill="#cdbf8f" stroke="#8d8271" stroke-width=".5"', "Nutzgärten im Raster")
sam([[h.mean(0)+(h[0]-h[3])*k-(h[0]-h[1])*.46, h.mean(0)+(h[0]-h[3])*k+(h[0]-h[1])*.46] for h, t in BEETE if t >= .75 for k in (-.36, -.18, 0, .18, .36)], 'fill="none" stroke="#7fa35c" stroke-width="2.2"', "Beete", False)
sam(GAERTEN, 'fill="#b5cb90" stroke="#7f9a62" stroke-width=".4"', "Hausgärten")
# --- Fernstraße, Bahn ---
zug(B1, KON, 10); zug(B1, "#ffc36a", 8, "B 1, südlich am Ort vorbei"); zug(STICH, KON, 8.5); zug(STICH, "#ffe9a8", 6.5, "Landstraße von der B 1 zur Ringstraße")
nb = [x for x in np.arange(3500, lang(B1), 5.) if not innen(bei(B1, x)[0], LAND)]; qb = stueck(B1, min(nb)-20, lang(B1)-.1); zug(qb, KON, 16, "B 1, Brücke über die Lehne"); zug(qb, "#cfc7b4", 14); zug(qb, "#ffc36a", 8)
GLA = np.array([gl(330+a, 0) for a in (1500, 0)]+[gl(a, 0) for a in (300, 180, 0)]); BAHN = [np.array([gl(1600, 0), gl(190, 0), gl(150, -5), gl(0, -5)]), np.array([gl(190, 0), gl(150, 5), gl(0, 5)]), np.array([gl(240, 0), gl(190, 4), gl(155, 17), gl(8, 17)])]
zug(A((21729, 34199), (23382, 34577)), "#b5ada0", 9, "Bahndamm, Hauptstrecke Süd"); zug(A((21729, 34199), (23382, 34577)), P["schwarz"], 1.435, "Hauptstrecke Süd"); zug(BAHN[0], "#b5ada0", 9, "Bahndamm, Abzweig von der Südstrecke"); fl(re_(gl(66, 6), TU, 140, 36), "#b5ada0", "K-16 Gleisfeld")
# --- Kleiner Hafen, Grund ---
fl(HAFEN, "#bdb8a8", "K-43 Kleiner Hafen, 450 x 720 m, Betonplatte und Asphalt", KON, 1.5)
# --- Ringstraße und Straßen: Grund, Wasser, Fahrbahnen ---
GRA = [S["Westergracht"]["p"], S["Ostergracht"]["p"]]; SIE = [S["Westersielzug"]["p"], S["Westersielzug"]["zweit"], S["Ostersielzug"]["p"]]
RANG = sorted(S.items(), key=lambda kv: (0 if kv[0].endswith("gracht") else 1 if kv[0].endswith("sielzug") else 3 if kv[0] in BAUS else 2, kv[1]["hb"]))
KL = "#dcb796"                                                 # Klinker
for n, v in RANG:
    for p in v["ast"]: zug(p, KON, 2*v["hb"]+.4)
for n, v in RANG:
    for p in v["ast"]:
        g = n.endswith("gracht"); zug(p, "#cbb69a" if n not in BAUS else "#cfc6b0", 2*v["hb"]-.5, f"Gehwege {n}", ' stroke-linecap="round"')
        if g:
            for k in (-1, 1): q = np.array([bei(p, s)[0]+quer(bei(p, s)[1])*k*16.5 for s in np.linspace(0, lang(p)-.1, 40)]); zug(q, KL, 6, f"{n}, Uferstraße 6 m, Klinker")
gruppe('clip-path="url(#land)"')
for q in AUSL: zug(q, KON, 15.6); zug(q, "#4f93c4", 14, "Mündung der Gracht in die Lehne, 14 m")
ende()
for p, n in zip(GRA, ("Westergracht", "Ostergracht")): zug(p, KON, 24.6, f"{n}, Ufermauer"); zug(p, "#4f93c4", 23, f"{n}, Wasser 23 m breit")
for p in SIE: zug(p, KL, 15.5, "Sielzug, zwei Fahrbahnen"); zug(p, KON, 6); zug(p, "#4f93c4", 5, "Sielzug, offener Wasserlauf 5 m")
for q in SIA: zug(q, KON, 5); zug(q, "#4f93c4", 4, "Sielzug, Verbindung zur Gracht")
def punkte(p, d=1.): s = np.append(0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))); x = np.arange(0, s[-1], d); return x, np.array([np.interp(x, s, p[:, k]) for k in (0, 1)]).T
BRUE = []
for n, v in RANG:                                              # Brücken: jede Straße, die Gracht kreuzt
    if n.endswith("gracht"): continue
    for p in v["ast"]:
        PKT = {id(p): punkte(p)}
        for g, G in zip(GRA+AUSL, ("Westergracht", "Ostergracht", "Mündung Westergracht", "Mündung Ostergracht")):
            hw = 12.5 if "M" not in G else 7.5; xs, qs = PKT[id(p)]; ss_ = [x for x, q in zip(xs, qs) if abst(q, g) < hw]
            if len(ss_) > 6: BRUE.append((n, G, p, ss_[0], ss_[-1]))
for n, G, p, a, b in BRUE:
    q = stueck(p, max(a-2, 0), min(b+2, lang(p)-.1)); f_ = 2*S[n]["hb"]; zug(q, KON, f_+2.4, f"Steinbrücke {n} über die {G}"); zug(q, "#b9ae98", f_+1.2)
print("Brücken", len(BRUE), [(n, G) for n, G, *_ in BRUE])
for n, v in RANG:
    if n.endswith("gracht") or n.endswith("sielzug"): continue
    for p in v["ast"]: zug(p, "#efe8d4" if n in BAUS else KL, v["fb"], f'{v["art"]} {v["fb"]} m, {n}'.replace(".", ","), ' stroke-linecap="round"')
# --- Gleise über den Straßen ---
for p in BAHN: zug(p, P["schwarz"], 2.6, "Gleis"); zug(p, "#d8d2c2", 1.5)
fl(re_(gl(66, 0), TU, 105, 5), P["papier"], "K-16 Mittelbahnsteig 105 m", KON, .4)
for n in ("Marschstraße", "Kooggasse"):
    p = S[n]["ast"][0]; s_ = lage(p, BAHN[0][1] if n == "Marschstraße" else gl(300, 0)); j = min(np.arange(0, lang(p), 2.), key=lambda x: abst(bei(p, x)[0], BAHN[0])); c_, u_ = bei(p, j); [zug([c_+u_*k*8-quer(u_)*4, c_+u_*k*8+quer(u_)*4], P["rot"], .8, f"Bahnübergang {n}") for k in (-1, 1)]
fl(VPL, "#d9c3a5", "Bahnhofsvorplatz, Klinker", P["grau2"], .8); zug([VPL.mean(0)-TN*20, VPL.mean(0)-TN*98], KL, 8, "Zugang vom Westersielzug")
for k in (-24, -12, 0, 12, 24): baum(VPL.mean(0)+TU*k-TN*18, 3.2)
# --- Marktplatz ---
fl(np.array([m(0, 0), m(MB/2, 0), m(MB/2, MT), m(0, MT)]), KL, "Marktplatz, gepflasterte Hälfte, Klinker im Fischgrät", KON, .6); fl(np.array([m(MB/2, 0), m(MB, 0), m(MB, MT), m(MB/2, MT)]), "#a9c187", "Marktplatz, begrünte Hälfte", KON, .6)
for y in range(4, 94, 4): kreis(m(MB/2, y), .55, P["schwarz"], "Eisenstange aus der Zeit der Pferdemärkte")
for y in (10, 27, 44, 61, 78, 88): [baum(m(x, y), 3.6) for x in (MB-6, MB/2+8)]
kreis(m(36, 60), 2.2, "#5b9ac4", "Marktpumpe", f' stroke="{KON}" stroke-width=".8"')
fl(KIH, "#b2c592", "K-15 Kirchhof", P["grau2"], .6); [baum(m(MB+x, y), 3.6) for x in (10, 76) for y in (12, 30, 66, 84)]
fl(FRM, "#b2c592", "K-13 Friedhof der Mennonitengemeinde", P["grau2"], .6); sam([re_(FRM.mean(0)+mu*(i*4.2-16)+mn*(j*4.4-9), mn, 2.1, 1) for i in range(9) for j in range(5)], 'fill="#d9d2c0" stroke="#7a766a" stroke-width=".2"', "K-13 liegende Grabsteine")
for h, f_, k in ((KOG, "#a9c187", "K-32 Garten des Seniorenheims"), (FWH, "#c9c4b6", "K-17 Hof der Feuerwache"), (SH, "#d8c9a4", "K-34, K-35 gemeinsamer Schulhof"), (KGG, "#b5cb90", "Garten des Kindergartens"), (SMP, "#c9c4b6", "Parkplatz am Supermarkt"), (BAH, "#c9c4b6", "Hof des Bauhofs")): fl(h, f_, k, P["grau2"], .5)
for h, tx in ((SMP, smu), (BAH, bau_)): c = h.mean(0); fl(re_(c+(bei(RING, lage(RING, c))[0]-c)*.55, quer(tx), np.hypot(*(bei(RING, lage(RING, c))[0]-c))*.9, 6), "#efe8d4", "Zufahrt")
fl(SPL, "#86ab66", "Sportplatz 105 x 68 m", P["papier"], 1.2); zug([SPL.mean(0)-sn_*34, SPL.mean(0)+sn_*34], P["papier"], .8); kreis(SPL.mean(0), 9.15, "none", "", f' stroke="{P["papier"]}" stroke-width=".8"')
# --- Stege vor den Grachtenhäusern ---
STEG, KAHN = [], []
for e in HAEUSER:
    if e.get("stil") == "gracht" and rf.random() < .34:
        q = e["mitte"]-e["n"]*(abs((e["haus"]-e["mitte"])@e["n"]).max()+10.8)
        if all(abst(q, stueck(p, max(a-6, 0), b+6)) > 9 for n, G, p, a, b in BRUE): STEG.append(re_(q, e["n"], 3, 2)); rf.random() < .6 and KAHN.append(re_(q-e["n"]*2.6, e["u"], 5.4, 1.7))
sam(STEG, f'fill="#8d6b4a" stroke="{KON}" stroke-width=".25"', "K-18 Stege vor den Grachtenhäusern"); sam(KAHN, f'fill="{P["papier"]}" stroke="{KON}" stroke-width=".25"', "Boote auf den Grachten")
# --- Gebäude ---
F = dict(giebel=("#b9674a", "#c0714f", "#ad5d42", "#b35f45"), menno=("#a65f3e",), heim=("#b06a4c",), wehr=("#9c3126",), schule=("#a65f3e",), markt=("#b8a48c",), werk=("#8f5a44",), gross=("#a65f3e",), hafen=("#efe8d4",), halle=("#8d8271",), waage=("#cfc7b4",), bahnhof=("#a65f3e",), kirche=("#a08f6a",))
gruppe(f'stroke="{KON}" stroke-width=".35"')
for i, e in enumerate(HAEUSER):
    nm = (f'{e["kn"]} ' if e.get("kn") else "")+("Treppengiebelhaus" if e["art"] == "giebel" else "Gebäude")+(f', {e["name"]}' if "name" in e else "")
    if e["art"] != "kirche": w(f'<!-- {nm}, {e["str"]} {e["nr"]} --><path d="{pf(e["haus"])}" fill="{F[e["art"]][i*7 % len(F[e["art"]])]}"/>')
ende(); sam([np.array(x) for x in FIRST], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".35"', "Dachfirste", False)
sam([re_(e["mitte"]-e["n"]*(abs((e["haus"]-e["mitte"])@e["n"]).max()-.5), e["u"], abs((e["haus"]-e["mitte"])@e["u"]).max()*1.3, 1) for e in HAEUSER if e["art"] in ("giebel", "menno")], 'fill="#e2cfa0"', "Treppengiebel zur Straße")
fl(re_(KC-vg*2, vg, 26, 12), "#a08f6a", "K-15 Kirche Frederikskoog, Saal, 30 m mit Chor", KON, .6); fl(re_(KC+vg*13, vg, 5, 7.5), "#a08f6a", "K-15 Chor", KON, .6); zug([KC-vg*15, KC+vg*15], KON, .5); kreis(KC-vg*10, 1.8, "#5f8f86", "K-15 Dachreiter mit Glocke", f' stroke="{KON}" stroke-width=".5"')
for k in (-7, 0, 7): zug([fc+fn*8+fu*(k-2.4), fc+fn*8+fu*(k+2.4)], P["papier"], 1.4, "K-17 Tor zum Hof")
# --- Yachthafen und Fähranleger ---
fl(YHB, "#4f93c4", "K-42 Yachthafen, Becken"); 
for q, k in ((A((25386, 31800), (25600, 31800)), "Nordmole"), (A((25660, 31800), (25760, 31800), (25786, 32140), (25480, 32140)), "Ostmole")): zug(q, KON, 9); zug(q, "#b9ae98", 7.6, f"K-42 {k}")
kreis(A(25603, 31800), 3, "#f4f1ea", "K-42 Molenfeuer, Fest Grün", ' stroke="#1c7a4d" stroke-width="1.8"')
BOOT = []; sch = lambda c, r, l, b: np.array([c-r*l/2-quer(r)*b/2, c+r*l*.15-quer(r)*b/2, c+r*l/2, c+r*l*.15+quer(r)*b/2, c-r*l/2+quer(r)*b/2])
for y in (31925, 32050):
    a, b = A(25418 if y < 32000 else 25450, y), A(25730, y); zug([a, b], KON, 4.2); zug([a, b], "#e8e2cf", 3, "K-42 Steg")
    for j in range(23):
        for v_ in (-1, 1): L_b = rf.uniform(7.5, 12); BOOT.append((A(25468+j*11.4, y+v_*(2.5+L_b/2)), A(0, v_), L_b, L_b*.31))
sam([sch(*b) for b in BOOT[:90]], f'fill="{P["papier"]}" stroke="{KON}" stroke-width=".35"', "Boote im Yachthafen, 90 Liegeplätze")
FAE = A((25462, 32215), (25560, 32215), (25580, 32300), (25500, 32318)); fl(FAE, "#cfc7b4", "Fähranleger der Seelinien 2 und 3", KON, .8)
for k, (y, n_) in enumerate(((32222, "Seelinie 2 nach Nesborg"), (32278, "Seelinie 3 nach Bakenoog"))): fl(re_(A(25578, y+8), O_, 24, 9), "#b9ae98", "Fährrampe", KON, .5); fl(sch(A(25617, y+8), O_, 56, 12.7), P["papier"], n_, KON, .6)
for n_, z in (("2", A((25650, 32230), (25830, 32150), (25980, 31500), (26060, 30700), (26140, 30200))), ("3", A((25650, 32286), (25900, 32200), (26060, 31500), (26000, 30700), (25900, 30200)))): zug(z, "#e6f0f7", 3, f"Seelinie {n_}", ' stroke-dasharray="22 16" stroke-opacity=".75"')
# --- Kleiner Hafen, Ausstattung nach dem Hafenplan ---
for q in (((330, 276.5), (507, 276.5)), ((330, 443), (519, 443)), ((330, 581), (484, 581)), ((330, 708), (484, 708)), ((330, 828.5), (461, 828.5)), ((697, 230), (720, 495), (714, 690), (703, 863))): zug(HP(*q), "#d6d0c0", 8, "K-43 Fahrweg")
zug(ZH, "#efe8d4", 6, "Zum Kleinen Hafen", ' stroke-linecap="round"')
zug(KAIM, KON, 13, "K-43 Kaimauer, 570 m, Spundwand mit Betonholm"); zug(KAIM, "#8d8a80", 11); fl(hr(306, 644.5, 444, 748), "#cfc9b8", "K-43 Parkfläche", P["grau2"], .6)
for y in (663, 686, 709, 732): zug(HP((315, y), (435, y)), P["papier"], .8)
fl(hr(513, 219, 685.5, 345.5), "#cfc7b4", "K-43 Stapelfläche, rund 200 TEU", KON, .6)
rc = np.random.default_rng(2011)
for i in range(9):
    for j in range(13): 
        if rc.random() < .8: fl(re_(A(*hp(526, 229))+A(i*15.6, j*7.6), O_, 12.2, 2.4), ("#a63a32", "#3f6f9f", "#5f8a4a", "#c9a24a", "#8d8a80")[int(rc.integers(5))], "", KON, .2)
fl(hr(524.5, 380, 651, 506.5), "#a9a294", "K-43 Silogrund, Trichter und Förderband", KON, .5)
for x, y in ((556.7, 412.2), (556.7, 472), (616.5, 412.2), (616.5, 472)): c = A(*hp(x, y)); kreis(c, 24, "#c9c4b6", "K-43 Silo", f' stroke="{KON}" stroke-width=".9"'); kreis(c, 8, "#b5ada0", "", f' stroke="{KON}" stroke-width=".4"')
zug(HP((645, 442), (770, 432)), "#8a1216", 3, "K-43 Förderband")
for e in (FIH, L2, L1, WG, BUE): fl(e["haus"], F[e["art"]][0], f'K-43 {e["name"]}, Zum Kleinen Hafen {e["nr"]}', KON, .6)
for e in (FIH, L2, L1): h = e["haus"]; zug([(h[0]+h[3])/2, (h[1]+h[2])/2], P["fachwerk"], .8)
for (x0, x1, y), k in (((672, 775, 262), "Portalkran"), ((712, 800, 420), "Greiferkran")): zug(HP((x0, y), (x1, y)), P["rot"], 4, f"K-43 {k}"); [zug(HP((x, y-14), (x, y+14)), P["rot"], 2.4) for x in (x0+4, 742)]
LIEG = [("Container", (746, 219), (771.6, 345.5)), ("Schüttgut", (776, 368.5), (790, 495)), ("Stückgut 1", (789.6, 518), (785.6, 621.5)), ("Stückgut 2", (784.7, 644.5), (780.7, 748)), ("Fischerei", (779.6, 776.8), (776.3, 863))]
for i, (n_, a, b) in enumerate(LIEG):
    a, b = A(*hp(*a)), A(*hp(*b)); u = ein(b-a); a, b = a+quer(u)*3, b+quer(u)*3; zug([a, b], ("#3f6f9f", "#c9a24a", "#5f8a4a", "#5f8a4a", "#8a1216")[i], 3, f"K-43 Liegeplatz {n_}")
    if i in (0, 1, 2): c = (a+b)/2-quer(u)*9; fl(sch(c, -u, 85 if i != 2 else 80, 11), P["papier"], f"Binnenschiff am Liegeplatz {n_}", KON, .6); fl(re_(c+u*4, u, 52, 8), "#a08a62", "Laderaum", KON, .4)
kst = re_(A(*hp(806, 820)), O_, 40, 5); fl(kst, "#8d6b4a", "K-43 Kuttersteg", KON, .5)
for i in range(4): fl(sch(A(*hp(790+(i % 2)*24, 805+(i//2)*31)), O_, 15, 4.6), "#e8e2cf", "Kutter", KON, .4)
for x, y in ((700, 225), (700, 360), (700, 500), (700, 640), (700, 770), (480, 380), (480, 600), (450, 800)): kreis(A(*hp(x, y)), 1.6, "#f4e9a0", "K-43 Lichtmast", f' stroke="{KON}" stroke-width=".5"')
# --- Kandelaber, Bäume ---
LAMP = []
for n, v in S.items():
    if n in ("Zum Kleinen Hafen", "Landzungenweg"): continue
    for p in v["ast"]:
        for i, s in enumerate(np.arange(14, lang(p)-5, 34.)): c, u = bei(p, s); q = c+quer(u)*(v["hb"]-1)*(1 if i % 2 else -1); all(abst(q, g) > 13 for g in GRA) and LAMP.append(re_(q, u, .9, .9))
sam(LAMP, f'fill="{P["schwarz"]}"', "Dreiflammige Gusskandelaber, 3,35 m")
gruppe(f'fill="{P["gruen"]}" fill-opacity=".72"'); w("<!-- Obst- und Gartenbäume -->"); [w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}"/>') for q, r in OBST]; ende()
gruppe(f'fill="{P["gruen"]}" fill-opacity=".85"'); w("<!-- Linden an den Grachten -->")
for g in GRA:
    for s in np.arange(10, lang(g), 17.):
        c, u = bei(g, s)
        for k in (-1, 1):
            q = c+quer(u)*k*12.9
            if all(abst(q, p) > S[n]["hb"]+2 for n, v in S.items() if not n.endswith("gracht") for p in v["ast"]): w(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="2.6"/>')
ende()
# --- Hausnummern ---
HNR = []; gruppe(f'font-size="3.4" text-anchor="middle" fill="{P["papier"]}"'); w("<!-- Hausnummern -->")
for e in HAEUSER:
    c = e["mitte"]; HNR.append([round(float(c[0])), round(float(c[1])), e["nr"], e["str"]])
    if e["art"] == "giebel": vn = c-e["n"]*(abs((e["haus"]-c)@e["n"]).max()-4); w(f'<text x="{vn[0]:.1f}" y="{vn[1]+1.2:.1f}">{e["nr"]}</text>')
    else: w(f'<text x="{c[0]:.1f}" y="{c[1]+2:.1f}" font-size="6" fill="{P["schwarz"]}">{e["nr"]}</text>')
ende()
# ============================================================ Haltestellen ============================================================
an_ = lambda n, q: bei(S[n]["p"], lage(S[n]["p"], A(*q)))[0]
REG = ["Regiobus Reetum–Frederikskoog", "Regiobus Nesborg–Frederikskoog"]; CB = "Bus zum Campingplatz am See"
HALT = {"Bahnhof": (an_("Westersielzug", gl(58, -110)), "Westersielzug, am Bahnhofsvorplatz", REG+[CB], ["RE 1", "RB 1"]), "Markt": (an_("Am Markt", (24190, 32345)), "Am Markt, auf Höhe des Marktplatzes", REG+[CB], []),
        "Ringstraße Süd": (bei(S["Ringstraße"]["p"], 165)[0], "Ringstraße, am Supermarkt", REG, []), "Fähranleger": (A(25425, 32130), "Am Yachthafen, vor dem Fähranleger", [CB], ["Seelinien 2 und 3"]), "Kleiner Hafen": (an_("Ringstraße", (24900, 31354)), "Ringstraße, Ecke Zum Kleinen Hafen", [CB], [])}
for n, (q, l_, *_) in HALT.items(): kreis(q, 6, P["papier"], f"Haltestelle Frederikskoog, {n}", f' stroke="{P["rot"]}" stroke-width="2"'); txt(q+A(0, 2.6), "H", 7.4, farbe=P["rot"], fett=True, halo=False)
# --- Beschriftung ---
wi = lambda u: (lambda a: a-180 if a > 90 else a+180 if a <= -90 else a)(float(np.degrees(np.arctan2(u[1], u[0]))))
for n, v in S.items():
    g = 17 if v["hb"] > 20 else 14 if v["hb"] >= 7 else 10 if v["hb"] >= 4.5 else 6.4
    for p in v["ast"]:
        L = lang(p); k = max(1, int(L//(360 if g > 7 else 230)))
        for j in range(k):
            s = L*(j+.5)/k
            if L < len(n)*g*.5: continue
            q, u = bei(p, s)
            for ds in (0, 40, -40, 70, -70, 100, -100):
                q2 = bei(p, s+ds)[0]
                if 10 < s+ds < L-10 and min(np.hypot(*(q2-h[0])) for h in HALT.values()) > len(n)*g*.28+22 and min([abst(q2, x["p"]) for m_, x in S.items() if m_ != n]) > len(n)*g*.27: q, u = bei(p, s+ds); break
            a_ = wi(u); r_ = np.radians(a_); gr_ = n.endswith("gracht"); txt(q+A(-np.sin(r_), np.cos(r_))*g*.32, n, g, a_, "#e6f0f7" if gr_ else None, kursiv=True, halo=not gr_)
for n, (q, *_) in HALT.items(): txt(q+A(9, -6), n, 9, farbe=P["rot"], fett=True, anker="start")
for e in HAEUSER:
    if "name" not in e or e["art"] == "kirche": continue
    kurz = e["name"].split(",")[0].replace(" Frederikskoog", "")
    if e["art"] == "giebel": b_ = abs((e["haus"]-e["mitte"])@e["n"]).max(); a_ = wi(e["n"]); r_ = A(np.cos(np.radians(a_)), np.sin(np.radians(a_))); txt(e["mitte"]+A(-r_[1], r_[0])*1.2, kurz, min(5.2, 2*b_/len(kurz)*1.75), a_, fett=True)
    else: txt(e["mitte"]+A(0, 13), kurz, 10 if e["art"] == "halle" else 8, fett=True)
for q, s, g in ((m(28, 34), "Marktplatz", 9), (KC+A(0, 18), "Kirche", 9), (m(36, 67), "Marktpumpe", 5), (FRM.mean(0)+A(0, 3), "Mennonitenfriedhof", 4.5), (SH.mean(0), "Schulhof", 7), (SPL.mean(0)+A(0, 4), "Sportplatz", 12), (A(25600, 31992), "Yachthafen", 24), (A(25530, 32272), "Fähranleger", 10), (VPL.mean(0), "Bahnhofsvorplatz", 6), (A(*hp(599, 212)), "Stapelfläche", 10), (A(*hp(587, 447)), "Silos", 12), (A(*hp(375, 698)), "Parkfläche", 9)): txt(q, s, g, fett=True)
for n_, a, b in LIEG: txt((A(*hp(*a))+A(*hp(*b)))/2+A(34 if n_ != "Fischerei" else 62, 3), f"Liegeplatz {n_}", 11, anker="start", farbe="#e6f0f7", kursiv=True, halo=False)
for q, s, g, a_ in ((A(25790, 31560), "Lehne", 90, 84), (A(24300, 33960), "B 1", 26, 8), (A(22700, 33225), "Abzweig von der Südstrecke", 14, -24), (A(24690, 30480), "zum Campingplatz am See", 14, 84), (A(25680, 34005), "B 1 nach Nesborg", 16, -6)): txt(q, s, g, a_, "#e6f0f7" if s == "Lehne" else None, kursiv=True, halo=s != "Lehne")
txt(A(*hp(500, 175)), "Kleiner Hafen", 30, fett=True)
txt(A(22270, 30490), "Frederikskoog", 110, fett=True, anker="start", halo=True); txt(A(22275, 30550), "6.600 Einwohner · 5,31 km²", 34, anker="start")
ende()
# --- Leiste ---
y0 = VB[1]+VB[3]; w(f'<rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="{LEI}" fill="{P["papier"]}" stroke="{KON}" stroke-width="3"/>')
for k, (f, t) in enumerate((("#b9674a", "Treppengiebelhaus"), ("#b5cb90", "Hausgarten"), ("#b9cf94", "Obstwiese"), ("#cdbf8f", "Nutzgarten"), (KL, "Straße, Klinker"), ("#efe8d4", "Asphaltstraße"), ("#4f93c4", "Gracht, Sielzug"), ("#b9ae98", "Brücke, Mole"), ("#ffc36a", "Bundesstraße"), ("#b5ada0", "Bahn"), ("#bdb8a8", "Hafengelände"), ("#8d8271", "Lagerhalle"))):
    x, y = VB[0]+60+(k//3)*600, y0+50+(k % 3)*86; w(f'<rect x="{x}" y="{y}" width="70" height="38" fill="{f}" stroke="{KON}" stroke-width="2"/>'); txt(A(x+88, y+31), t, 36, anker="start", halo=False)
x, y = VB[0]+2650, y0+150
for k in range(5): w(f'<rect x="{x+k*180}" y="{y}" width="180" height="24" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="2"/>')
txt(A(x, y-16), "0", 34, halo=False); txt(A(x+900, y-16), "900 m", 34, halo=False)
fl(A((VB[0]+3880, y0+60), (VB[0]+3914, y0+180), (VB[0]+3880, y0+156), (VB[0]+3846, y0+180)), P["schwarz"], "Nordpfeil"); txt(A(VB[0]+3880, y0+240), "N", 54, fett=True, halo=False)
w("</svg>")

# ============================================================ Register ============================================================
ORTN = "Frederikskoog"; S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}
RN2 = lambda n: f"{n} ({ORTN})" if n in S_ALT else n
ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
for n, v in S.items(): K.reg["strassen"][RN2(n)] = dict(ort=ORTN, quelle="skript", art=v["art"], breite=v["fb"], verlauf=[ru_(p) for p in v["ast"]])
K.reg["strassen"][RN2("Marktplatz")] = dict(ort=ORTN, quelle="skript", art="Platz, zur Hälfte Klinker, zur Hälfte Rasen", breite=MB, verlauf=[ru_(np.vstack([MKT, MKT[:1]]))])
K.reg["wege"] = K.reg.get("wege", [])+[ru_(STICH), ru_([VPL.mean(0), HALT["Bahnhof"][0]])]
K.reg["hausnummern"] += [[x, y, n, RN2(s)] for x, y, n, s in HNR]
K.reg["oeffentlich"] += [dict(name=e["name"], nummer=e.get("kn", ""), adresse=f'{RN2(e["str"])} {e["nr"]}', x=round(float(e["mitte"][0])), y=round(float(e["mitte"][1])), ort=ORTN) for e in HAEUSER if "name" in e]
K.reg["beschriftungen"] += [[round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["name"]] for e in HAEUSER if "name" in e]
K.hal["haltestellen"] += [dict(ort=ORTN, name=n, lage=l_, x=round(float(q[0])), y=round(float(q[1])), linien=li, umstieg=um) for n, (q, l_, li, um) in HALT.items()]
K.hal["linienwege"].update({f"{ORTN}, Regiobusse": ["Bahnhof", "Markt", "Ringstraße Süd"], f"{ORTN}, {CB}": ["Bahnhof", "Markt", "Fähranleger", "Kleiner Hafen"]})
for n_, x in (("Gesamtkarte_Frederikskoog.svg", "\n".join(out)), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    print("Doppelte Straßennamen", [n for n in S if n in S_ALT], "Lampen", len(LAMP), "Stege", len(STEG))
    for n, v in S.items(): print(f'  {n}: {sum(lang(p) for p in v["ast"]):.0f} m, {sum(1 for e in HAEUSER if e["str"] == n)} Häuser')
    for e in HAEUSER:
        if "name" in e: print(f'  {e.get("kn", "")} {e["name"]}: {e["str"]} {e["nr"]}')
