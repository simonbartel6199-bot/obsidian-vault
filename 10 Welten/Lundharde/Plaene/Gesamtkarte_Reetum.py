#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 2: Reetum, freigegeben 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 (Langby); deren Skript bleibt unverändert und läuft zuerst.
Straßenachsen, Mauer, Ufer und Becken stammen aus Reetum_Stadtplan (Einheit / 0,17195 + 14852 / 21375),
Bahn und Fernstraßen aus der Landschaftskarte, vor der Mauer an den Stadtplan angepasst.
Eigener fester Zufallsstartwert (1187), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Reetum.py [Zielordner]
schreibt Gesamtkarte_Reetum.svg und ergänzt Strassenregister.json und Haltestellen.json um Reetum.
Wer nur Gesamtkarte_Skript.py laufen lässt, schreibt die Register ohne Reetum; danach dieses Skript starten.
"""
import io, json, os, contextlib
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import Gesamtkarte_Skript as K
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, stueck, innen, abst, lage, d
out = K.out; out.clear()
rng = np.random.default_rng(1187)

# ======================================================== Grundlagen aus dem Stadtplan ========================================================
UMRISS = A((16794, 22300), (16620, 22422), (16556, 22602), (16603, 22811), (16824, 22980), (16858, 23044), (16707, 23283), (16777, 24422), (16696, 24597), (16370, 24923), (16376, 25085),
           (16562, 25399), (16399, 25795), (16399, 26051), (16492, 26359), (16800, 26760), (17469, 26952), (17539, 26958), (17934, 26801), (18324, 26359), (18714, 25673), (19057, 25237),
           (19144, 24800), (19063, 24463), (18836, 24167), (18144, 23730), (17771, 23387), (17298, 23145), (16998, 22992), (17010, 22934), (17126, 22747), (17143, 22550), (17010, 22346))
MAUER_W = A((16707, 22361), (16620, 22422), (16556, 22602), (16603, 22811), (16824, 22980), (16858, 23044), (16707, 23283), (16777, 24422), (16696, 24597), (16370, 24923), (16376, 25085), (16562, 25399),
            (16399, 25795), (16399, 26051), (16492, 26359), (16800, 26760), (17452, 26948), (17521, 26957), (17539, 26958), (17819, 26847))
MAUER_O = A((17298, 23145), (16998, 22992), (17010, 22934), (17126, 22747), (17143, 22550), (17092, 22471))
MKT = A((17902, 25855), (18025, 25855), (18021, 25945), (17904, 25945))                                      # Markt 123 / 117 x 90 m
MM = MKT.mean(0)
# Straßen: Name -> (Art, halbe Breite Haus zu Haus, Fahrbahn, Verlauf)
H_, N_, G_ = ("Hauptstraße, gepflastert", 8.0, 9.0), ("Nebenstraße, gepflastert", 5.0, 5.5), ("Gasse, Katzenkopfpflaster", 2.6, 3.8)
S = {}
def st(name, art, *pts, **k): S[name] = dict(name=name, art=art[0], hb=art[1], fb=art[2], p=A(*pts), **k)
st("Breite Straße", H_, (17316, 25250), (17364, 25724), (17374, 25864), (17370, 25980), (17335, 26490), (17339, 26606), (17360, 26861), (17375, 26915))
st("Am Wall", H_, (17316, 25250), (17360, 24370))
st("Mühlenstraße", H_, (17360, 24370), (17321, 24042), (17306, 23927), (17295, 23882), (17273, 23815), (17243, 23752), (17085, 23441), (17047, 23383), (17009, 23355), (16964, 23342), (16941, 23342), (16896, 23351), (16851, 23366), (16768, 23405), (16712, 23402))
st("Fischergrube", H_, (17316, 25250), (17570, 25279), (17685, 25296), (18377, 25327), (18490, 25287))
st("Königstraße", H_, (18490, 25287), (18003, 24200))
st("Bardauer Straße", H_, (17360, 24370), (17451, 24382), (17497, 24377), (17564, 24359), (18003, 24200), (18395, 23975), vor=((16798, 24478), (17360, 24370)))
st("Große Burgstraße", H_, (17316, 25250), (16968, 25316), (16855, 25343), (16790, 25368), (16603, 25424), (16556, 25421))
st("Hafenstraße", ("Hauptstraße und Promenade, gepflastert", 9.0, 8.0), (17910, 26711), (18272, 26286), (18643, 25614), (18960, 25213), (19048, 24803), (18970, 24463), (18752, 24191), (18071, 23788), (17731, 23471), (17640, 23395))
S["Königstraße"]["zweit"] = A((18490, 25287), (18643, 25622))
# Marktviertel
st("Kleine Burgstraße", N_, (17666, 25297), (17412, 25928), (17374, 26020))
st("Schmiedestraße", N_, (17908, 25308), (17374, 26640), (17345, 26700))
st("Krämerstraße", N_, (18158, 25318), (17499, 26940))
st("Marienstraße", N_, (18400, 25318), (17787, 26850))
st("Uferstraße", N_, (18600, 25480), (18576, 25534), (18169, 26537), (18120, 26465))
st("Boysengasse", G_, (18604, 25621), (17925, 25345), (17893, 25330))
st("Amtsgasse", G_, (17374, 25649), (18474, 26096))
st("Apothekergasse", G_, (17360, 26170), (18193, 26509))
st("Gildegasse", G_, (17350, 26694), (17772, 26865))
# Kaiviertel
st("Salzstraße", N_, (18180, 24070), (18188, 24062), (18740, 25580)); S["Salzstraße"]["p"] = A((18230, 24075), (18695, 25520))
st("Böttcherstraße", N_, (18355, 23965), (18383, 23990), (18924, 25262))
st("Schifferstraße", N_, (18689, 24160), (18950, 24880), (18992, 25060))
st("An der Kaipforte", G_, (19032, 24881), (18401, 25112))
st("Ladegasse", G_, (18972, 24470), (18995, 24375), (18230, 24654)); S["Ladegasse"]["p"] = A((18968, 24470), (18920, 24402), (18196, 24666))
st("Kaischauergasse", G_, (18576, 24090), (18076, 24271)); 
st("Am Kai", ("Kaistraße, Granitpflaster", 5.0, 6.0), (18985, 24530), (19040, 24478), (19030, 24400), (18925, 24262), (18800, 24140), (18690, 24060), (18560, 23975), (18430, 23995))
# Speicherviertel
st("Kornstraße", N_, (17345, 24646), (17867, 25297))
st("Hopfenstraße", N_, (17425, 24380), (18180, 25311))
st("Holzstraße", N_, (17655, 24327), (17684, 24350), (18385, 25190), (18430, 25155))
S["Holzstraße"]["p"] = A((17655, 24327), (18400, 25225), (18452, 25202))
st("Nesborger Gang", G_, (17750, 25297), (18280, 24846), (18298, 24860)); S["Nesborger Gang"]["p"] = A((17736, 25297), (18285, 24830))
st("Kaufmannsgasse", G_, (17340, 24985), (18066, 24388), (18078, 24370))
# Mühlenviertel, Zuordnung nach dem Stadtplan: Speicherstraße im Süden, Seilerstraße im Norden
st("Müllerstraße", N_, (16592, 25436), (16553, 25700), (16636, 26552))  # Nordende innerhalb der Mauer geführt
st("Speicherstraße", N_, (16752, 25380), (16758, 25395), (16891, 26787))
st("Sackstraße", N_, (16984, 25313), (17133, 26856))
st("Radmacherstraße", N_, (17209, 25270), (17302, 26184), (17353, 26220))
st("Fuhrmannstraße", N_, (17010, 24437), (16985, 24470), (16377, 24949)); S["Fuhrmannstraße"]["p"] = A((17024, 24435), (16390, 24940))
st("Seilerstraße", N_, (17352, 24478), (16444, 25195))
st("Stallstraße", N_, (17337, 24785), (16600, 25367), (16585, 25424))
st("Weißdorngasse", G_, (16444, 24891), (16790, 25368), neu=1)
st("Zeughausgasse", G_, (16790, 24605), (17285, 25235), neu=1)
st("Hühnergasse", G_, (17329, 25433), (16578, 25506), neu=1)
st("Nissengasse", G_, (17371, 25920), (16397, 26014), neu=1)
st("Obstgasse", G_, (17340, 26413), (16630, 26483), neu=1)
# Nordhörn
st("Schulstraße", N_, (18180, 24098), (17559, 23280), zweit=A((17116, 22694), (16821, 22307)))
st("Reihenstraße", N_, (17965, 24214), (17130, 23110), (17035, 23066), (16950, 23010), (16945, 22965), (17000, 22915), (16622, 22429))
st("Zeilenweg", N_, (17760, 24288), (17224, 23607), (17195, 23656)); S["Zeilenweg"]["p"] = A((17760, 24288), (17211, 23594), (17170, 23608))
st("Gertrudstraße", N_, (17042, 24428), (16861, 23368))
st("Gartenstraße", N_, (17278, 24386), (17149, 23660), (17135, 23540))
st("Hofgasse", G_, (17222, 23694), (16744, 23779))
st("Kindergartenweg", G_, (17336, 24170), (16771, 24269))
st("Torgasse", G_, (17190, 23661), (17636, 23323))
st("Gertrudgasse", G_, (17156, 23082), (17060, 23150), (16831, 23321), (16826, 23376))
st("Neubaugasse", G_, (17331, 24168), (18033, 23635), (17985, 23710)); S["Neubaugasse"]["p"] = A((17331, 24168), (17976, 23679))
st("Wallgasse", G_, (17110, 22496), (16620, 22868)); S["Wallgasse"]["p"] = A((17100, 22504), (16672, 22827))
# vor der Mauer
st("Am Hospital", ("Straße, 6 m", 5.0, 6.0), (16399, 26014), (16079, 26062), (15640, 26090), (15290, 26120), neu=1)
st("Bahnhofsvorplatz", ("Platz und Zufahrt", 6.0, 6.5), (16636, 26552), (16470, 26552), (16440, 26520))
S["Bardauer Straße"]["zweit"] = A((17360, 24370), (16798, 24478))
# Zählbeginn: Ort, von dem an gezählt wird, und erste Richtung (+1 = wie gezeichnet). Ohne Angabe: Ende, das dem Markt näher liegt.
S["Krämerstraße"].update(s0=lage(S["Krämerstraße"]["p"], A(17969, 25790)), dir=1)
S["Marienstraße"].update(s0=lage(S["Marienstraße"]["p"], A(18142, 25962)), dir=-1)
S["Amtsgasse"].update(s0=lage(S["Amtsgasse"]["p"], A(17904, 25865)), dir=-1)
S["Böttcherstraße"].update(s0=lage(S["Böttcherstraße"]["p"], A(18655, 24640)), dir=1)
S["Hafenstraße"].update(s0=lage(S["Hafenstraße"]["p"], A(18400, 26060)), dir=-1)
for n in ("Schmiedestraße", "Uferstraße", "Boysengasse", "Apothekergasse", "Gildegasse", "Kleine Burgstraße"):
    s = lage(S[n]["p"], MM); L = lang(S[n]["p"])
    if 60 < s < L-60: S[n].update(s0=s, dir=1 if L-s > s else -1)
for n, v in S.items():                                      # Äste: Nr. 0 wird zuerst gezählt, der zweite zählt weiter
    p = v["p"]
    if "s0" in v:
        v1, v2 = stueck(p, 0, v["s0"])[::-1], stueck(p, v["s0"], lang(p)); v["ast"] = [v2, v1] if v["dir"] > 0 else [v1, v2]
    else:
        if np.hypot(*(p[-1]-MM)) < np.hypot(*(p[0]-MM)) and n not in ("Am Kai", "Bahnhofsvorplatz", "Müllerstraße", "Speicherstraße", "Sackstraße", "Radmacherstraße"): p = p[::-1]
        v["ast"] = [p]+([v["zweit"]] if "zweit" in v else [])

# ======================================================== Belegung (Raster, schnelle Überschneidungsprüfung) ========================================================
RAST, FL, Z = {}, [], 40.
def bb(p): x = [a for a, _ in p]; y = [b for _, b in p]; return min(x), min(y), max(x), max(y)
def zellen(b): return ((i, j) for i in range(int(b[0]//Z), int(b[2]//Z)+1) for j in range(int(b[1]//Z), int(b[3]//Z)+1))
def tup(p): return [(float(a), float(b)) for a, b in p]
def belege(p, art="frei"):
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
MS = [np.vstack([MAUER_W]), MAUER_O]
def stadt(p, rand=9):                                       # innerhalb der Stadtfläche, Abstand zur Mauer
    return all(innen(q, UMRISS) for q in p) and min(abst(q, m) for q in p for m in MS) > rand
for n, v in S.items():
    for p in v["ast"]:
        for a, b in zip(p[:-1], p[1:]):
            L = np.hypot(*(b-a))
            if L > .5: belege(re_((a+b)/2, (b-a)/L, L+1, 2*v["hb"]-.3), "strasse")
        for q, r in ((p[0], p[1]), (p[-1], p[-2])): belege(re_(q, ein(r-q), v["fb"]+2, v["fb"]+2), "strasse")

# ======================================================== Häuser ========================================================
HAEUSER, NEBEN, BAEUME, FIRST, HOF, REIHE = [], [], [], [], [], {}
def setze(sn, ast, seite, s, h, art, first=None, **k):
    e = dict(str=sn, ast=ast, seite=seite, s=float(s), haus=h, mitte=h.mean(0), art=art, **k); HAEUSER.append(e); REIHE.setdefault((sn, ast, seite), []).append(e); belege(h, "haus")
    if first is not None: FIRST.append(first)
    return e
KOE = S["Königstraße"]["p"]; BAR = np.vstack([A((16798, 24478)), S["Bardauer Straße"]["p"]])
def viertel(q):
    x, y = q
    if y < np.interp(x, BAR[:, 0], BAR[:, 1]) and x < 18395: return "N"
    if y < 25287 and x > np.interp(y, KOE[::-1, 1], KOE[::-1, 0]): return "K"
    if y >= 25287 and x > 18490 and x > np.interp(y, (25287, 25622), (18490, 18643)) and y < 25622: return "K"
    if y < 25250: return "S" if x > np.interp(y, (24370, 25250), (17360, 17316)) else "M"
    return "R" if x > np.interp(y, S["Breite Straße"]["p"][:, 1], S["Breite Straße"]["p"][:, 0]) else "M"
#                 Breite          Tiefe        Vorstand    Lücke        Giebel  Art
STIL = dict(R=((7.8, 10.8), (19, 27), (0, 0), (0, 0), .8, "kaufmann"), S=((12.5, 14.5), (19, 25), (0, 0), (0, 0), 1., "speicher"), K=((8, 16), (13, 23), (0, 0), (0, 0), .85, "kai"),
            N=((14.4, 14.4), (11.5, 11.5), (1.5, 1.5), (0, 0), 0., "zeile"), M=((9, 12.5), (8, 10), (3, 7), (6, 10), .3, "garten"))
def grund(name, ast, seite, s, br, ti, vor):
    v = S[name]; c, u = bei(v["ast"][ast], s); n = quer(u)*seite; hc = c+n*(v["hb"]+vor+ti/2); return hc, u, n, re_(hc, u, br, ti)
def reihe(name, ast, seite, a, b, anzahl=None, vier=None):
    """Häuser zwischen den Weglängen a und b; mit anzahl genau so viele, gleichmäßig verteilt."""
    s, k = a, 0; zeile = 0
    if anzahl is not None:
        if anzahl == 0: return
        t = (b-a)/anzahl
        for i in range(anzahl):
            sm = a+t*(i+.5); q = bei(S[name]["ast"][ast], sm)[0]; v = vier or viertel(q+quer(bei(S[name]["ast"][ast], sm)[1])*seite*(S[name]["hb"]+6)); B, T, V, LK, gi, art = STIL[v]
            br = min(t-.25, B[1]+(1.5 if art != "garten" else 3)) if art != "garten" else min(t-3, rng.uniform(*B)+2); ti = rng.uniform(*T)
            for ti2 in (ti, ti*.75, ti*.55, 7):
                hc, u, n, h = grund(name, ast, seite, sm, br, ti2, V[0])
                if frei(h): break
            else: raise SystemExit(f"kein Platz: {name} Ast {ast} Seite {seite} bei {sm:.0f}")
            haus(name, ast, seite, sm, hc, u, n, h, br, ti2, gi, art)
        return
    L = b
    while s < L-4:
        c, u = bei(S[name]["ast"][ast], s+4); v = vier or viertel(c+quer(u)*seite*(S[name]["hb"]+6)); B, T, V, LK, gi, art = STIL[v]
        br = rng.uniform(*B); ti = rng.uniform(*T); vor = rng.uniform(*V)
        if art == "kai" and k % 5 == 4: br, ti = rng.uniform(7, 9), rng.uniform(9, 11)          # niedriges Schifferhaus
        if art == "kaufmann" and S[name]["hb"] < 3: ti = rng.uniform(13, 18)
        if s+br > L+.3: break
        ok = False
        for ti2 in ((ti, ti*.72, ti*.5) if art != "garten" else (ti,)):
            if ti2 < 6.5: continue
            hc, u, n, h = grund(name, ast, seite, s+br/2, br-.25, ti2, vor)
            if frei(h) and stadt(h): ok = True; break
        if not ok: s += 2.; zeile = 0; continue
        haus(name, ast, seite, s+br/2, hc, u, n, h, br-.25, ti2, gi, art); k += 1; s += br+rng.uniform(*LK); zeile += 1
        if art == "zeile" and zeile == 5: s += 9; zeile = 0                                      # Durchgang zu den Hinterhofgärten
def haus(name, ast, seite, s, hc, u, n, h, br, ti, gi, art, **k):
    g = rng.random() < gi; e = setze(name, ast, seite, s, h, art, (hc-n*ti/2, hc+n*ti/2) if g else (hc-u*br/2, hc+u*br/2), u=u, n=n, **k)
    HOF.append((hc, u, n, br, ti, art)); return e
def anker(sn, ast, seite, s, br, ti, vor, nr, art, **k):      # festes Bauwerk mit Hausnummer
    hc, u, n, h = grund(sn, ast, seite, s, br, ti, vor); e = setze(sn, ast, seite, s, h, art, soll=nr, u=u, n=n, **k); return e, hc, u, n

# --- Der Markt und seine Platzwände (Marktviertel) ---
belege(MKT, "platz"); BW = {}
O_, S_ = A(1, 0), A(0, 1)
def platz(sn, x, y, br, ti, nr, art, first=None, **k):      # Haus achsparallel, x/y = Mitte
    h = re_(A(x, y), O_, br, ti); s = 0
    e = setze(sn, k.pop("ast", 0), k.pop("seite", 1), k.pop("s", 0), h, art, first, soll=nr, u=O_, n=S_, **k); return e
fg = lambda x, y, t: (A(x, y-t/2), A(x, y+t/2))
KR = S["Krämerstraße"]["ast"][0]; ks = lambda y: lage(KR, A(np.interp(y, (25318, 26940), (18158, 17499)), y))
platz("Krämerstraße", 17917, 25842.5, 14.5, 25, 8, "kaufmann", fg(17917, 25842.5, 25), seite=1, s=ks(25846), kn="R-08", name="Bürgerhaus am Markt")
platz("Krämerstraße", 17964.5, 25841, 12, 28, 13, "kaufmann", fg(17964.5, 25841, 28), seite=-1, s=ks(25846))
NF = [(17975.6, 9.5, 28), (17985.6, 10, 26), (17995.6, 9.4, 25), (18005.3, 9.6, 27), (18015.3, 10, 24)]        # Nordfront Am Markt 1 bis 5
for i, (x, br, ti) in enumerate(NF, 1): platz("Am Markt", x, 25855-ti/2, br, ti, i, "kaufmann", fg(x, 25855-ti/2, ti), s=i, **({1: dict(kn="R-06", name="Boysenhaus"), 3: dict(kn="R-07", name="Ratsapotheke")}.get(i, {})))
platz("Krämerstraße", 17890.5, 25876, 23, 15, 10, "kaufmann", (A(17879, 25876), A(17902, 25876)), seite=1, s=ks(25876), kn="")
platz("Amtsgasse", 17892, 25906.2, 21, 44, 1, "amt", None, seite=-1, s=14, kn="R-05", name="Landratsamt"); LRF = re_(A(17873, 25919), O_, 17, 18); belege(LRF, "haus")
platz("Krämerstraße", 17888, 25936.6, 18, 15.6, 12, "kaufmann", (A(17879, 25936.6), A(17897, 25936.6)), seite=1, s=ks(25937), kn="")
RH = platz("Krämerstraße", 17930.5, 25958, 31, 21, 15, "rathaus", None, seite=-1, s=ks(25958), kn="R-02", name="Rathaus"); RHS = re_(A(17926, 25981), O_, 13, 25); belege(RHS, "haus"); belege(re_(A(17941, 25981), O_, 17, 25), "platz")
for i, x in enumerate(np.linspace(17951.8, 18015.2, 7), 6): t = [24, 21, 26, 23, 25, 22, 24][i-6]; platz("Am Markt", x, 25946+t/2, 10.2, t, i, "kaufmann", fg(x, 25946+t/2, t), s=i)
KIH = A((18026, 25848), (18188, 25848), (18150, 25945), (18132, 25950), (18026, 25906)); belege(re_(A(18102, 25876), O_, 150, 56), "platz"); belege(re_(A(18085, 25905), O_, 116, 24), "platz")  # Kirchhof der Marienkirche
MK = dict(turm=re_(A(18046, 25875), O_, 14, 14), schiff=re_(A(18080, 25875), O_, 54, 28), chor=[A(18107, 25869), A(18112, 25868), A(18118, 25872), A(18118, 25878), A(18112, 25882), A(18107, 25881)])
setze("Marienstraße", 0, -1, lage(S["Marienstraße"]["ast"][0], A(18180, 25875)), re_(A(18080, 25875), O_, 72, 28), "kirche", soll=1, kn="R-04", name="Marienkirche")

# --- Bauwerke an den Straßen ---
anker("Am Wall", 0, -1, 62, 46, 16, 6, 1, "gross", kn="R-47", name="Seniorenzentrum Am Wall")
WA, wac, wau, wan = anker("Am Wall", 0, -1, 158, 68, 19, 3, 3, "wehr", kn="R-20", name="Feuerwache am Wall mit Leitstelle"); WAH = re_(wac+wan*30, wau, 62, 38); belege(WAH, "platz"); SCHL = re_(wac+wan*42+wau*26, wau, 6, 6)
WT, wtc, wtu, wtn = anker("Am Wall", 0, -1, 222, 23.7, 23.7, 5, 5, "turm", kn="R-21", name="Wasserturm")
anker("Königstraße", 0, -1, 38, 15.5, 21, 0, 3, "speicher", kn="R-15", name="Stadtmuseum")
MU, muc, muu, mun = anker("Müllerstraße", 0, 1, 137, 24, 9, 6, 10, "gross", kn="R-23", name="Mühlenmuseum"); MU2 = re_(muc+mun*22-muu*4, muu, 23, 9); belege(MU2, "haus"); belege(re_(muc+mun*11, muu, 24, 14), "platz")
JM, jmc, jmu, jmn = anker("Müllerstraße", 0, 1, 178, 9.5, 9.5, 24, 12, "muehle", kn="R-22", name="Jürgensmühle"); belege(re_(jmc, jmu, 26, 26), "platz")
HH, hhc, hhu, hhn = anker("Sackstraße", 0, -1, 157, 17, 10, 2, 5, "garten", kn="R-24", name="Hühnerhof")
HHB = [re_(hhc+hhn*30, hhu, 24, 8), re_(hhc+hhn*17+hhu*13, hhn, 18, 8)]; [belege(h, "haus") for h in HHB]; HHF = re_(hhc+hhn*62, hhu, 44, 50); belege(HHF, "platz"); belege(re_(hhc+hhn*17-hhu*4, hhu, 24, 18), "platz")
GE = lage(S["Torgasse"]["ast"][0], A(17190, 23661)); tg = S["Torgasse"]["ast"][0]; tc, tu = bei(tg, 118); tn = -quer(tu); tkc = tc+tn*(2.6+12+13)
KG = dict(turm=[re_(tkc-tu*24+tn*k*8, tu, 10, 10) for k in (-1, 1)], schiff=re_(tkc-tu*1, tu, 36, 26), chor=re_(tkc+tu*23, tu, 12, 14)); belege(re_(tkc, tu, 84, 48), "platz")
setze("Torgasse", 0, -1, 118, re_(tkc, tu, 58, 26), "kirche", soll=1, kn="R-26", name="St. Gertrud")
bg, bgu = bei(S["Böttcherstraße"]["ast"][0], 34); bgn = -quer(bgu); nk = bg+bgn*(5+5+24)                                # Nikolaikirche: Turm zur Straße, Chor zum Kai
KN = dict(turm=re_(nk-bgn*19, bgn, 10, 10), schiff=re_(nk+bgn*5, bgn, 38, 24)); belege(re_(nk, bgn, 62, 46), "platz"); setze("Böttcherstraße", 0, -1, 34, re_(nk, bgn, 48, 24), "kirche", soll=1, kn="R-12", name="Nikolaikirche")
sp, spu = bei(S["Speicherstraße"]["ast"][0], 676); spn = -quer(spu); sj = sp+spn*(5+9+20.5); KJ = dict(turm=re_(sj-spn*16, spn, 9, 9), schiff=re_(sj+spn*.5, spn, 24, 16), chor=re_(sj+spn*16, spn, 9, 11)); belege(re_(sj+spn*6, spn, 74, 64), "platz"); KJH = re_(sj+spn*6, spn, 74, 64)
setze("Speicherstraße", 0, -1, 676, re_(sj, spn, 41, 16), "kirche", kn="R-18", name="St. Jürgen")
GS, gsc, gsu, gsn = anker("Schulstraße", 0, -1, 76, 58, 14, 5, 5, "schule", kn="R-27", name="Gertrudenschule"); GSH = re_(gsc+gsn*24, gsu, 56, 32); belege(GSH, "platz"); GST = re_(gsc+gsn*49, gsu, 24, 13); belege(GST, "haus")
GM, gmc, gmu, gmn = anker("Schulstraße", 0, 1, 190, 57, 15, 5, 20, "schule", kn="R-28", name="Gesamtschule Reetum")
GMR = [re_(gmc+gmn*37.5+gmu*21, gmn, 57, 15), re_(gmc+gmn*37.5-gmu*21, gmn, 57, 15)]; [belege(h, "haus") for h in GMR]; belege(re_(gmc+gmn*36, gmu, 27, 56), "platz"); GMP = re_(gmc+gmn*36, gmu, 27, 56)
GMH = re_(gmc+gmn*17+gmu*60, gmu, 45, 27); belege(GMH, "haus"); GMS = re_(gmc+gmn*20+gmu*130, gmu, 80, 44); belege(GMS, "platz")
# Hafenstraße, Wasserseite südlich des Yachthafens
anker("Hafenstraße", 0, -1, 22, 11, 9, 22, 1, "hafen", name="Hafenmeisterei"); RV = anker("Hafenstraße", 0, -1, 92, 24, 13, 26, 3, "hafen", kn="R-57", name="Ruderverein Reetum, Bootshaus")[0]
# Am Kai: Westseite zwischen Hafenstraße und Kai
anker("Am Kai", 0, -1, 196, 44, 17, 1, 5, "amt", kn="R-13", name="WSA-Dienststelle"); anker("Am Kai", 0, -1, 225, 9, 11, 0, 7, "kai", kn="R-59", name="Galerie am Kai")
MO, moc, mou, mon = anker("Am Kai", 0, -1, 257, 46, 22, 2, 9, "amt", kn="R-09", name="Ozeanografisches Museum")
HO, hoc, hou, hon = anker("Am Kai", 0, -1, 345, 18, 26, 2, 11, "speicher", kn="R-10", name="Hochschule für Ozeanografie"); HO2 = re_(hoc+hou*31, hou, 18, 26); HOZ = re_(hoc+hou*15.5, hou, 13, 14); belege(HO2, "haus"); belege(HOZ, "haus")
# --- Reihen mit fester Hausanzahl vor einer bekannten Adresse ---
kw = lambda y: ks(y)
reihe("Krämerstraße", 0, 1, 1, ks(25829)-4, 3); reihe("Krämerstraße", 0, -1, 1, ks(25826)-4, 6)
reihe("Krämerstraße", 0, 1, ks(25946)+5, ks(25946)+58, 4); SK = anker("Krämerstraße", 0, 1, ks(25946)+63.5, 9.4, 24, 0, 22, "kaufmann", kn="R-44", name="Kreissparkasse Lundharde")[0]
reihe("Amtsgasse", 0, 1, 27, 58, 0); anker("Amtsgasse", 0, 1, 46, 26, 15, 0, 2, "amt", kn="R-43", name="Amtsgericht")
reihe("Am Wall", 0, 1, 12, 96, 6); reihe("Müllerstraße", 0, 1, 14, 116, 4); reihe("Sackstraße", 0, -1, 14, 100, 2); reihe("Schulstraße", 0, -1, 14, 44, 2)
reihe("Schulstraße", 0, 1, 30, 157, 9); reihe("Am Kai", 0, -1, 92, 124, 2); reihe("Königstraße", 0, -1, 12, 28, 1)
# Große Burgstraße: große Hofstellen auf der Nordseite, das Bardautor am Ende ist die 30
gb = S["Große Burgstraße"]["ast"][0]
STIL["M"], _alt = ((14, 18), (10, 12), (2, 2), (0, 0), .2, "garten"), STIL["M"]
frei_a = [(14, 700, 14)]
gbs, k = np.linspace(38, lang(gb)-88, 14), 0
for sm in gbs:
    for ds in (0, 4, -4, 8, -8, 12, -12, 16, -16):
        hc, u, n, h = grund("Große Burgstraße", 0, 1, sm+ds, 15, 10.5, 2)
        if frei(h): haus("Große Burgstraße", 0, 1, sm+ds, hc, u, n, h, 15, 10.5, .1, "garten"); hb_ = re_(hc+n*20-u*4, n, 18, 8); frei(hb_) and (NEBEN.append(hb_), belege(hb_, "haus")); k += 1; break
    else: raise SystemExit(f"Große Burgstraße: kein Platz bei {sm:.0f}")
STIL["M"] = _alt
BT_ = A(16562, 25421); BTU = ein(A(-47, -3)); setze("Große Burgstraße", 0, 1, lang(gb), re_(BT_, BTU, 9, 17), "tor", soll=30, kn="R-19", name="Bardautor"); belege(re_(BT_, BTU, 30, 30), "platz")
RE_, rec_, reu, ren = anker("Große Burgstraße", 0, -1, lang(gb)-62, 30, 9, 3, None, "garten", kn="R-25", name="Fahrradverleih der Stadt")
belege(re_(A(16470, 25652), O_, 50, 50), "platz")
# --- alle übrigen Reihen: erst Hauptstraßen, dann Nebenstraßen, dann Gassen ---
for hb in (9., 8., 5., 2.6):
    for name, v in S.items():
        if v["hb"] != hb or name in ("Am Hospital", "Bahnhofsvorplatz"): continue
        for ast, p in enumerate(v["ast"]):
            for seite in (1, -1):
                if name == "Hafenstraße" and (ast, seite) in ((0, -1), (1, 1)): continue              # Wasserseite bleibt frei
                if name == "Am Kai" and seite == 1: continue
                vorh = [e for e in REIHE.get((name, ast, seite), []) if e.get("soll")]; a = 6.
                if vorh: a = max(e["s"] for e in vorh); a += max((abs((e["haus"]-e["mitte"])@bei(p, min(e["s"], lang(p)-.1))[1]).max() for e in vorh if e["s"] == a), default=0)+(0 if name != "Große Burgstraße" else 999)
                if name == "Königstraße" and (ast, seite) == (0, -1): a = 46.5
                if name == "Am Wall" and (ast, seite) == (0, 1): a = 96.
                if name == "Große Burgstraße" and seite == 1: continue
                if name == "Am Kai": continue
                reihe(name, ast, seite, a, lang(p)-1)
# Vor der Mauer: Klinikum, Bahnhof, Friedhof, Stadion werden unten gezeichnet; Nummern hier
def aussen(sn, c, u, br, ti, nr, art, **k): h = re_(c, u, br, ti); belege(h, "haus"); return setze(sn, 0, 1, float(nr), h, art, soll=nr, u=u, n=quer(u), **k)
hu = ein(A(-320, 48)); ho = quer(hu)
KLK = A(15992, 26020); aussen("Am Hospital", KLK, ein(A(320, -48)), 52, 46, 4, "hospital", kn="R-31", name="Klinikum Reetum")
aussen("Am Hospital", A(16105, 26018), ein(A(320, -48)), 34, 13, 2, "gross", kn="R-46", name="Haus St. Jürgen")
RW = aussen("Am Hospital", A(16030, 26112), ein(A(320, -48)), 66, 18, 1, "wehr", name="Rettungswache Reetum")
bh = ein(A(.796, -.605)); bn = quer(bh); BHF = A(16318, 26536)
aussen("Bahnhofsvorplatz", BHF, bn, 62, 15, 1, "bahnhof", kn="R-29", name="Bahnhof Reetum")

# ======================================================== Nummern ========================================================
NACH = {}
for name in list(S)+["Am Markt"]:
    if name in ("Am Markt", "Am Hospital", "Bahnhofsvorplatz"):
        for e in REIHE.get((name, 0, 1), []): e["nr"] = str(e["soll"])
        continue
    basis = 0
    for ast in range(len(S[name]["ast"])):
        hoch = basis
        for seite, z in ((1, 2), (-1, 1)):
            nr = basis+z
            for e in sorted(REIHE.get((name, ast, seite), []), key=lambda e: e["s"]):
                e["nr"] = str(nr); hoch = max(hoch, nr)
                if e.get("soll") and e["soll"] != nr: print(f"!! {e['name'] if 'name' in e else '?'}: soll {name} {e['soll']}, gezählt {nr}")
                nr += 2
        basis = hoch+hoch % 2
def adr(name, nr): return next(e for e in HAEUSER if e["str"] == name and e["nr"] == str(nr))
def nahe(name, q, art=None):
    return min((e for e in HAEUSER if e["str"] == name and "name" not in e and (art is None or e["art"] == art)), key=lambda e: np.hypot(*(e["mitte"]-q)))
FESTE = {("Krämerstraße", 11): ("R-50", "Lundharder Bote, Redaktion"), ("Krämerstraße", 17): ("R-53", "Welle Lundharde, Studio"), ("Amtsgasse", 5): ("R-45", "Wohnungsbaugesellschaft Lundharde"), ("Kaufmannsgasse", 1): ("R-16", "Handelsmuseum"),
         ("Kaufmannsgasse", 4): ("R-58", "Galerie Speicherlicht"), ("Nesborger Gang", 1): ("R-17", "Museum 1683"), ("Königstraße", 9): ("R-54", "Lundharde TV, Studio"), ("Böttcherstraße", 6): ("R-52", "Handwerkskammer Lundharde"),
         ("Sackstraße", 3): ("R-48", "Bestattungsinstitut Friedhof"), ("Radmacherstraße", 4): ("R-49", "Tierarztpraxis Conda"), ("Am Wall", 14): ("R-51", "Polizeidirektion Reetum")}
for (s, n), (kn, nm) in FESTE.items(): adr(s, n).update(kn=kn, name=nm)
LOSE = [("Hopfenstraße", A(17800, 24850), "Stadtbibliothek", "R-14"), ("Hafenstraße", A(18985, 25150), "Speicher auf dem Mauerrest", "R-11"), ("Hafenstraße", A(18700, 25500), "Eismanufaktur Voss", ""), ("Hafenstraße", A(18760, 25440), "Wirtshaus Lorenzen", ""), ("Hafenstraße", A(18830, 25360), "Souvenirladen Ohlsen", ""),
        ("Hafenstraße", A(18650, 25560), "Bäckerei am Hafen", ""), ("Hopfenstraße", A(17950, 25040), "Gasthaus „Zur Speicherwaage“", ""), ("Hopfenstraße", A(17900, 24960), "Bar „Windenbalken“", ""), ("Holzstraße", A(18050, 24800), "Restaurant „Ladehof“", ""), ("Kornstraße", A(17600, 24960), "Weinstube „Zum Kran“", ""),
        ("Speicherstraße", A(16800, 25700), "Elektro Kahl", ""), ("Sackstraße", A(17060, 26000), "Laden Sierk", ""), ("Mühlenstraße", A(17200, 23680), "Bäckerei Nordhörn", ""), ("Mühlenstraße", A(17290, 23850), "Salon Terzi", "")]
for s, q, nm, kn in LOSE: nahe(s, q).update(name=nm, lose=1, **({"kn": kn} if kn else {}))
if __name__ == "__main__":
    from collections import Counter
    print(len(HAEUSER), Counter(e["art"] for e in HAEUSER)); V = Counter(viertel(e["mitte"]) for e in HAEUSER); print(V)
# ============================================================ Innenhöfe, Gärten, Hinterhäuser ============================================================
WASSER = A((14852, 21712), (14852, 22387), (14968, 22399), (14974, 22416), (15166, 22451), (15172, 22468), (15637, 22439), (15753, 22416), (15759, 22399), (15876, 22364), (15922, 22364), (15928, 22346), (16149, 22311), (16155, 22294), (16306, 22259), (16347, 22230), (16515, 22207), (16521, 22189), (16696, 22189), (16701, 22207), (16841, 22218), (16934, 22242), (16975, 22271), (17103, 22294), (17108, 22311), (17219, 22346), (17306, 22457), (17329, 22730), (17347, 22736), (17382, 22939), (17399, 22945), (17411, 23015), (17452, 23073), (17475, 23149), (17504, 23166), (17539, 23242), (17789, 23451), (17812, 23451), (18027, 23597), (18097, 23620), (18120, 23649), (18190, 23672), (18208, 23701), (18400, 23788), (18557, 23893), (18574, 23922), (18597, 23922), (18626, 23963), (18690, 23986), (18719, 24027), (18795, 24068), (18836, 24120), (18958, 24213), (18958, 24236), (19022, 24294), (19074, 24393), (19103, 24411), (19167, 24585), (19190, 24725), (19179, 25033), (19156, 25126), (19138, 25132), (19138, 25167), (19115, 25196), (19103, 25271), (19086, 25277), (19063, 25353), (19045, 25359), (19022, 25429), (18993, 25446), (18958, 25533), (18888, 25603), (18865, 25667), (18836, 25684), (18801, 25772), (18772, 25789), (18696, 25929), (18574, 26062), (18574, 26086), (18522, 26132), (18487, 26202), (18458, 26219), (18341, 26388), (18155, 26574), (18080, 26725), (18051, 26743), (18027, 26818), (17998, 26836), (17975, 26911), (17958, 26917), (17923, 27039), (17894, 27074), (17870, 27214), (17853, 27220), (17830, 27388), (17830, 27761), (17853, 27883), (20662, 27883), (20662, 21375), (17934, 21375), (17853, 21422), (17603, 21701), (17516, 21736), (17510, 21753), (17306, 21765), (17091, 21672), (16946, 21648), (16783, 21648), (16661, 21683), (16620, 21724), (16597, 21724), (16527, 21805), (16504, 21805), (16422, 21869), (16318, 21910), (16184, 21933), (15998, 21933), (15876, 21910), (15637, 21794), (15602, 21794), (15596, 21776), (15498, 21753), (15492, 21736), (15335, 21701), (15236, 21701), (15230, 21683))
GAERTEN, HINTER, OBST = [], [], []
STRP = [(n, p, v["hb"]) for n, v in S.items() for p in v["ast"]]
def naechste(q):
    best = (1e9, None)
    for n, p, hb in STRP:
        e = abst(q, p)
        if e < best[0]: best = (e, p)
    return best[1]
for gx in np.arange(16400, 19150, 27.):
    for gy in np.arange(22330, 26950, 27.):
        q = A(gx+rng.uniform(-7, 7), gy+rng.uniform(-7, 7))
        if not innen(q, UMRISS): continue
        v = viertel(q); p = naechste(q); u = bei(p, lage(p, q))[1]
        gr = ((rng.uniform(8, 11), rng.uniform(12, 17)) if rng.random() < (.5 if v == "R" else .42) else (rng.uniform(14, 22), rng.uniform(14, 20))) if v in "RSK" else (rng.uniform(15, 23), rng.uniform(16, 23))
        h = re_(q, u, *gr); haus_ = v in "RSK" and gr[0] < 11.5
        if not stadt(h, 8) or not frei(re_(q, u, gr[0]+2, gr[1]+2)): continue
        if x_ := (q[0] > 18700 and abst(q, S["Hafenstraße"]["p"]) < 200 and q[0] > np.interp(q[1], (24191, 24463, 24803, 25213, 25614), (18752, 18970, 19048, 18960, 18643))): continue
        belege(h, "hof")
        if haus_: HINTER.append((h, (q-u*gr[0]/2, q+u*gr[0]/2)))
        else:
            GAERTEN.append((h, v)); OBST += [(q+A(*rng.uniform(-6, 6, 2)), rng.uniform(1.8, 3.4)) for _ in range(1 if v in "RSK" else int(rng.integers(1, 4)))]
            if v == "M" and rng.random() < .5: c = q+u*rng.uniform(-4, 4); HINTER.append((re_(c, u, 5.5, 4), None))
HOFFL = []
for hc, u, n, br, ti, art in HOF:                             # Seitenflügel hinter den Kaufmannshäusern, Gartenbäume im Mühlenviertel
    if art in ("kaufmann", "speicher", "kai") and rng.random() < .45:
        h = re_(hc+n*(ti/2+4.6)+u*(br/2-2.4), u, 4.4, 9)
        if frei(h) and stadt(h, 8): belege(h, "hof"); HINTER.append((h, (hc+n*(ti/2+.1)+u*(br/2-2.4), hc+n*(ti/2+9.1)+u*(br/2-2.4))))
    elif art == "garten": OBST += [(hc+u*(br/2+rng.uniform(3, 5))+n*rng.uniform(-3, 12), rng.uniform(1.8, 3.2))]

# ============================================================ Zeichnen ============================================================
VB = (15080, 22060, 4560, 5560); LEI = 330
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+LEI}" font-family="Georgia, \'Times New Roman\', serif">')
w("<title>Gesamtkarte der Lundharde – Ausschnitt Reetum</title>")
w("<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt Reetum -->")
w(f'<defs><clipPath id="blatt"><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"/></clipPath></defs><g clip-path="url(#blatt)">')
w(f'<rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="#dfe7c8"/>')
def gruppe(attr): w(f"<g {attr}>")
def ende(): w("</g>")
def pf(p, zu=True): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):                             # viele gleichartige Flächen oder Linien in einem Pfad
    if ps: w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
rf = np.random.default_rng(1188)
for a in np.arange(22000, 27700, 430.):
    for x in np.arange(15000, 19000, 120.):
        f = rf.choice(["#dfe7c8", "#d3dfb6", "#dbe3bf", "#e6e0bd"], p=[.35, .3, .2, .15]); k = lambda x_, y_: (x_+(y_-24800)*.09, y_)
        fl([k(x, a), k(x+120, a), k(x+120, a+430), k(x, a+430)], f, "", "#a9bd90", 1.4)
# --- Wallgrünzug vom Nissentor zum Boysentor, rund 1,4 km ---
WG = stueck(MAUER_W, lage(MAUER_W, A(16399, 25990)), lage(MAUER_W, A(17360, 26922)))
nor = np.array([quer(bei(WG, s)[1]) for s in np.linspace(0, lang(WG)-.1, len(WG))]); aus = 1 if not innen(WG[5]+nor[5]*20, UMRISS) else -1
fl(np.vstack([WG, (WG+nor*aus*66)[::-1]]), "#b7cc97", f"R-34 Wallgrünzug, {lang(WG)/1000:.1f} km, 66 m breit", "#8fa87a", 1)
zug(WG+nor*aus*33, "#eadfbf", 4, "R-34 Weg auf dem Wallgrünzug")
for s in np.arange(12, lang(WG), 21.): c, u = bei(WG, s); kreis(c+quer(u)*aus*rf.uniform(8, 60), rf.uniform(3, 5.5), P["gruen"], "", ' fill-opacity=".8"')
# --- Wasser ---
fl(WASSER, "#3d7fb0", "Lundsee und Bardau, Ufer nach dem Stadtplan", "#17466c", 3, ' fill-rule="evenodd"')
# --- Stadtfläche und Viertel ---
fl(UMRISS, "#cbd6a6", "Ortsfläche Reetum innerhalb der Mauer, 7,58 km²", "#8a7f63", 1.5)
BRE, FIS = S["Breite Straße"]["p"], S["Fischergrube"]["p"]
fl(np.vstack([BAR[1:2], S["Bardauer Straße"]["p"][:5], KOE[::-1], FIS[::-1], [(17360, 24370)]]), "#ddd0b0", "Speicherviertel, Grundfläche")
fl(np.vstack([[(18003, 24200), (18395, 23975), (18500, 23950)], UMRISS[17:11:-1][1:] if False else A((18836, 24167), (19063, 24463), (19144, 24800), (19057, 25237), (18714, 25673)), [(18643, 25622)], KOE[:1], KOE[1:]]), "#dfd3b6", "Kaiviertel, Grundfläche")
fl(np.vstack([BRE, [(17539, 26950), (17934, 26801), (18324, 26359), (18700, 25690), (18643, 25622)], FIS[::-1]]), "#e2d3ae", "Marktviertel, Grundfläche")
sam([h for h, v in GAERTEN if v in "RSK"], 'fill="#a9c187" stroke="#7f9a62" stroke-width=".5"', "Begrünte Innenhöfe und Ladehöfe")
sam([h for h, v in GAERTEN if v == "N"], 'fill="#b5cb90" stroke="#7f9a62" stroke-width=".7"', "Hinterhofgärten in Nordhörn")
sam([h for h, v in GAERTEN if v == "M"], 'fill="#bfd096" stroke="#7f9a62" stroke-width=".7"', "Gärten im Mühlenviertel")
_k = S["Am Kai"]["p"]; _a, _b = sorted((lage(_k, A(18790, 24130)), lage(_k, A(19045, 24478)))); _k = stueck(_k, _a, _b); _k = _k if _k[0][1] < _k[-1][1] else _k[::-1]
fl(np.vstack([_k, [(19092, 24550), (19140, 24500), (19106, 24391), (18837, 24055)]]), "#d6d0bf", "Kaifläche am Wissenschaftshafen, Granitplatten", P["grau2"], .8)
fl(A((18600, 25705), (18660, 25600), (18714, 25673), (18820, 25500), (18947, 25556), (18689, 26025), (18560, 25960), (18480, 25905)), "#d6d0bf", "Kaifläche am Yachthafen", P["grau2"], .8)
fl(A((15640, 25950), (16010, 25925), (16025, 26060), (15640, 26084)), "#bcd09a", "Gelände des Klinikums", "#8fa87a", 1)
fl(A((15655, 26015), (15740, 26010), (15744, 26058), (15658, 26064)), "#cfc9b8", "Parkplatz des Klinikums", P["grau2"], .6)
fl(np.vstack([A((18643, 25614), (18960, 25213), (19048, 24803), (18970, 24463)), A((19040, 24470), (19090, 24560), (19128, 24800), (19040, 25220), (18725, 25640))]), "#d6d0bf", "Promenade und Kai an der Hafenstraße, Granitplatten", P["grau2"], .8)
# --- Fernstraßen, Bahn ---
FERN = [(A((15000, 23410), (15560, 23334)), 21, "#7fa3cc", "Autobahn A 32, Ende bei Reetum"), (A((15560, 23334), (16712, 23402)), 8, "#ffc36a", "Zufahrt der B 540 zur Mühlenstraße"),
        (A((15560, 23334), (15600, 22980), (15700, 22500), (15850, 22000)), 8, "#ffc36a", "B 540 nach Norderhavn"), (A((15560, 23334), (15400, 24200), (15290, 25300), (15290, 26500), (15400, 27120), (15850, 27420), (16400, 27490), (16620, 27900)), 8, "#ffc36a", "Bundesstraße nach Süden, Lage an den Stadtplan angepasst"),
        (A((16891, 26787), (16429, 27443), (16400, 27490), (16202, 27640), (15900, 27800)), 6.5, "#ffe9a8", "Landstraße, mündet in die Speicherstraße"), (S["Am Hospital"]["p"], 6, "#f3ecd8", "Am Hospital 6 m"),
        (np.vstack([S["Bahnhofsvorplatz"]["p"][:2], [(16420, 26520)]]), 6.5, "#f3ecd8", "Bahnhofszufahrt, mündet in die Müllerstraße"), (A((16430, 26530), (16480, 26640), (16680, 26880), (16800, 26915)), 6.5, "#f3ecd8", "Verbindung Bahnhofsvorplatz – Landstraße"),
        (A((15600, 22960), (15400, 22935)), 6, "#f3ecd8", "Zufahrt Versorgungsbetrieb"), (A((17590, 23322), (17500, 23232), (17385, 23140), (17310, 23000), (17256, 22928)), 5, "#f3ecd8", "Weg vom Nordertor zum Friedhof"),
        (A((16556, 25421), (16400, 25230), (16080, 24560), (15800, 23900), (15560, 23334)), 5.5, "#ffe9a8", "K 215 vom Bardautor zur B 1, Straße nach Langby")]
def bogen(p0, p1, p2, p3, n=24): t = np.linspace(0, 1, n)[:, None]; return (1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3
TR = np.vstack([A((17099, 21445), (16532, 22390), (16249, 22484), (15980, 23000), (15800, 23700), (15640, 24400), (15520, 25500), (15501, 26653), (15501, 27000), (15560, 27300), (15800, 27650), (16202, 27964))])
PE = BHF-bh*500; mi = PE+A(bh[1], -bh[0])*250; w0 = np.arctan2(*(PE-mi)[::-1]); NK = np.array([mi+250*A(np.cos(t), np.sin(t)) for t in np.linspace(np.pi, w0 if w0 > 0 else w0+2*np.pi, 30)][::1])
if not (NK[len(NK)//2][1] > mi[1]): NK = np.array([mi+250*A(np.cos(t), np.sin(t)) for t in np.linspace(np.pi, w0 if w0 < np.pi else w0-2*np.pi, 30)])
SK_ = bogen(A(15697, 27500), A(15589, 27343), PE-bh*330, PE)
NK = np.vstack([bogen(A(15510.5, 26080), A(15507.4, 26280), NK[0]-A(0, 200), NK[0])[:-1], NK]) if NK[0][1] < NK[-1][1] else NK
zug(TR, "#b5ada0", 11, "Bahntrasse, Umgehungsgleis westlich der Stadt"); zug(NK, "#b5ada0", 10, "Bahn, Kurve von Norden in den Kopfbahnhof"); zug(SK_, "#b5ada0", 10, "Bahn, Kurve von Süden in den Kopfbahnhof")
zug(A((16249, 22484), (15871, 21917)), "#b5ada0", 6, "Bahnstrecke nach Langby, eingleisig")
for p, br, f, k in FERN: zug(p, P["kontur"], br+2, "", ' stroke-linecap="round"')
for p, br, f, k in FERN: zug(p, f, br, k, ' stroke-linecap="round"')
zug(A((15000, 23410), (15560, 23334)), P["papier"], 1.5, "Mittelstreifen A 32")
def bruecke(p, br, f, k):                                    # Abschnitte über dem Wasser als Brücke
    s = [x for x in np.arange(0, lang(p), 4.) if innen(bei(p, x)[0], WASSER)]
    if s: q = stueck(p, min(s)-14, max(s)+14); zug(q, P["kontur"], br+7, k); zug(q, "#cfc7b4", br+5); zug(q, f, br)
bruecke(FERN[2][0], 8, "#ffc36a", "Straßenbrücke der B 540"); bruecke(TR, 6, "#b5ada0", "Eisenbahnbrücke nach Nesborg"); bruecke(A((16249, 22484), (15871, 21917)), 5, "#b5ada0", "Eisenbahnbrücke nach Langby")
for p in (TR, NK, SK_): zug(p, P["schwarz"], 5.4); zug(p, "#d8d2c2", 3.6); zug(p, "#b5ada0", 2.6)
zug(A((16249, 22484), (15871, 21917)), P["schwarz"], 1.6)
# Kopfbahnhof: sechs Gleise, drei Mittelbahnsteige, Halle 140 m
halle = BHF-bh*(7.5+70); fl(re_(BHF-bh*160, bh, 300, 66), "#b5ada0", "R-29 Gleisfeld"); belege(re_(BHF-bh*160, bh, 300, 66), "platz")
for o in (-26, -14, -6, 6, 14, 26): q = [BHF-bh*13+bn*o, BHF-bh*250+bn*o, BHF-bh*400+bn*o*.35, PE+bn*np.sign(o)*2.2]; zug(np.array(q), P["schwarz"], 1.6, "R-29 Bahnhofsgleis"); zug(np.array(q), "#d8d2c2", 1)
for o in (-20, 0, 20): fl(re_(BHF-bh*128+bn*o, bh, 230, 8), P["papier"], "R-29 Mittelbahnsteig 230 x 8 m", P["kontur"], .5)
fl(re_(halle, bh, 140, 64), "#cfe0ea", "R-29 Bahnsteighalle 140 m, drei Schiffe, Glasdach", P["kontur"], .8, ' fill-opacity=".55"')
for o in (-16, 16): zug([halle-bh*70+bn*o, halle+bh*70+bn*o], P["kontur"], .5)
GSP = re_(BHF-bh*230+bn*52, bh, 48, 14); fl(GSP, "#a65f3e", "R-41 Güterschuppen 48 x 14 m", P["kontur"], .5); fl(re_(BHF-bh*230+bn*43, bh, 48, 3), "#9a9384", "R-41 Laderampe")
ds = BHF-bh*300-bn*78; kreis(ds, 11, "#8d8271", "R-42 Drehscheibe 22 m", f' stroke="{P["kontur"]}" stroke-width=".8"'); zug([ds-bh*11, ds+bh*11], P["schwarz"], 1.6); zug([ds-bh*11, BHF-bh*390-bn*12], P["schwarz"], 1.6, "Gleis zum Lokschuppen")
for i in range(5):
    t0, t1 = [np.radians(-126+(i+k)*21-37+90) for k in (0, 1)]; pl = lambda t, r: ds+r*A(np.cos(t), np.sin(t)); fl([pl(t0, 24), pl(t1, 24), pl(t1, 47), pl(t0, 47)], "#a65f3e", f"R-42 Lokschuppen, Stand {i+1}", P["kontur"], .5)
VPL = re_(BHF+bh*(7.5+42), bh, 84, 96); fl(VPL, "#d8d2c2", "R-30 Bahnhofsvorplatz 84 x 96 m, ZOB", P["grau2"], .8)
for k in range(5): fl(re_(BHF+bh*(24+k*11)+bn*18, bn, 34, 3.2), P["papier"], "R-30 Bussteig ZOB", P["kontur"], .4)
for k in range(8): kreis(BHF+bh*(14+k*10.5)-bn*42, 4, P["gruen"], "R-30 Linde", ' fill-opacity=".85"')
fl(re_(BHF+bh*30-bn*22, bh, 6, 5), "#a65f3e", "R-30 Kiosk Petsch", P["kontur"], .4)
HOT = [re_(BHF+bh*(24+k*27)-bn*59, bh, 24, 17) for k in range(3)]
# --- Umland-Anlagen ---
q = A(15277, 22934); fl(re_(q, O_, 250, 170), "#cfc9b8", "R-37 und R-60 Versorgungsbetrieb und Busdepot", P["grau2"], 1.2)
for x, y, b_, t_, k in ((-80, -45, 60, 28, "Wasserwerk, Filterhalle"), (70, 45, 70, 30, "R-60 Busdepot"), (75, -50, 40, 24, "Fernwärme")): fl(re_(q+A(x, y), O_, b_, t_), "#8d8271", f"R-37 {k}", P["kontur"], .6)
for x in (-90, -50): kreis(q+A(x, 35), 16, "#6f9fc0", "R-37 Klärwerk, Rundbecken", f' stroke="{P["kontur"]}" stroke-width="1"')
fl(re_(q+A(0, 40), O_, 34, 40), "#b9b3a2", "R-37 Umspannwerk", P["kontur"], .6)
FR = A((17185, 22520), (17275, 22500), (17303, 22740), (17345, 22935), (17200, 22935), (17060, 22915), (17165, 22760)); fl(FR, "#a9c48a", "R-36 Friedhof, Parkfriedhof von 1834", P["gruen"], 1.5)
zug(A((17230, 22520), (17255, 22925)), "#eadfbf", 4, "R-36 Lindenallee"); zug(A((17170, 22765), (17300, 22745)), "#eadfbf", 4, "R-36 Lindenallee")
for y in np.arange(22535, 22920, 17.):
    for v_ in (-6, 6): kreis(A(17230+(y-22520)*.062+v_, y), 3.4, P["gruen"], "", ' fill-opacity=".85"')
fl(re_(A(17243, 22753), O_, 12, 18), "#d9d2c0", "R-36 Friedhofskapelle von 1834", P["kontur"], .6)
for y in (22600, 22650, 22820, 22870): txt(A(17203 if y > 22700 else 17212, y), "†", 12, halo=False); txt(A(17285, y+6), "†", 12, halo=False)
stu = ein(A(-.277, .961)); stc = A(17085, 27070)           # Wallstadion
sl = lambda L_, B_: np.array([stc+stu*(np.sign(np.sin(t))*(L_/2-B_/2)+B_/2*np.sin(t))+quer(stu)*B_/2*np.cos(t) for t in np.linspace(.001, 2*np.pi+.001, 61)[:-1]])
fl(sl(208, 128), "#c9bf9f", "R-32 Wallstadion, Erdwälle mit Stufen", P["grau2"], 1); fl(sl(176, 92), "#c07a52", "R-32 Laufbahn, sechs Bahnen", P["kontur"], .5); fl(sl(158, 73), "#86ab66", "R-32 Rasen"); fl(re_(stc, stu, 105, 68), "#86ab66", "R-32 Spielfeld 105 x 68 m", P["papier"], 1)
zug([stc-quer(stu)*34, stc+quer(stu)*34], P["papier"], .8); kreis(stc, 9.15, "none", "", f' stroke="{P["papier"]}" stroke-width=".8"')
wq = quer(stu); fl(re_(stc+wq*56, stu, 104, 20), "#8d8271", "R-32 Haupttribüne an der Westseite, 2.500 Sitzplätze", P["kontur"], .8); fl(re_(stc+wq*54+stu*78, stu, 40, 22), "#a65f3e", "R-55 Halle der Turnerschaft", P["kontur"], .6)
kg0 = A(16268, 26192)                                       # Kleingärten: 80 Parzellen an drei Wegen
fl(re_(kg0, O_, 134, 212), "#c6d6a0", "R-35 Kleingartenanlage Am Wall", "#7f9a62", 1.2); KGP = []
for k in range(3):
    x = kg0[0]+(k-1)*44; zug(A((x, kg0[1]-103), (x, kg0[1]+103)), "#eadfbf", 2.5, f"R-35 Gartenweg {k+1}")
    for v_ in (-1, 1):
        for j in range(14):
            if len(KGP) < 80: KGP.append(re_(A(x+v_*11.3, kg0[1]-95.5+j*14.7), O_, 20, 14.5))
sam(KGP, 'fill="#b4cb84" stroke="#5f8a4a" stroke-width=".9"', "R-35 Parzelle rund 300 m², Hecke"); sam([re_(p.mean(0)+A(5 if i//14 % 2 else -5, 3), O_, 5, 4.4) for i, p in enumerate(KGP)], f'fill="#8d6b4a" stroke="{P["kontur"]}" stroke-width=".3"', "R-35 Laube")
fl(re_(kg0+A(48, 92), O_, 14, 9), "#8d6b4a", "R-35 Vereinshaus", P["kontur"], .5)
# --- Stadtmauer ---
for m in MS: zug(m, P["kontur"], 5, "", ' stroke-linecap="round"'); zug(m, "#a5694a", 3.4, "R-33 Stadtmauer, 8 m hoch, Feldsteinsockel und Backstein", ' stroke-linecap="round"')
GATES = [A(16712, 23402), A(16562, 25421), A(16399, 26014), A(16636, 26552), A(16893, 26788), A(17375, 26920)]
for g in GATES: kreis(g, 7, "#e6dcc0", "Durchlass in der Stadtmauer")
TUERME = []
for m in MS:
    for s in np.arange(60, lang(m)-20, 118.):
        c, u = bei(m, s)
        if min(np.hypot(*(c-g)) for g in GATES) > 22: TUERME.append(c); kreis(c, 5, "#8a5138", "R-33 Mauerturm", f' stroke="{P["kontur"]}" stroke-width=".8"')
# --- Straßen ---
RANG = sorted(S.items(), key=lambda kv: kv[1]["hb"])
RANG = [(n, v) for n, v in RANG if n not in ("Am Hospital", "Bahnhofsvorplatz")]
for n, v in RANG:
    for p in v["ast"]: zug(p, P["kontur"], 2*v["hb"]+.4, "", ' stroke-linecap="butt"')
for n, v in RANG:
    for p in v["ast"]: zug(p, "#cfc6b0", 2*v["hb"]-.5, f"Gehwege {n}", ' stroke-linecap="round"')
for n, v in RANG:
    for i, p in enumerate(v["ast"]): zug(p, P["papier"] if v["hb"] > 6 else "#efe8d4" if v["hb"] > 3 else "#e3d8bc", v["fb"], f'{v["art"]} {v["fb"]} m, {n}', ' stroke-linecap="round"')
# Übergang im Hals und Kai
# --- Hafenbecken ---
YH = A((18689, 26025), (18947, 25556), (19324, 25763), (19065, 26232)); fl(YH, "#4f93c4", "Yachthafen, Becken 535 x 430 m", P["kontur"], 1); zug(np.vstack([YH[1:], YH[:1]]), "#b9ae98", 12, "Molen des Yachthafens"); zug(np.vstack([YH[1:], YH[:1]]), "#d8d2c0", 8)
kreis(A(19190, 26002), 9, "#4f93c4", "Hafeneinfahrt Yachthafen"); fl(re_(A(19194, 26000), ein(A(-259, 469)), 36, 14), "#4f93c4", "Hafeneinfahrt Yachthafen 36 m")
BOOT = []
for a, b in (((18705, 25994), (19011, 26162)), ((18761, 25892), (19067, 26060)), ((18818, 25790), (19124, 25958)), ((18874, 25688), (19179, 25857)), ((18930, 25586), (19235, 25755))):
    a, b = A(*a), A(*b); u = ein(b-a); zug([a, b], P["bau"], 4.2); zug([a, b], "#e8e2cf", 3, "Steg im Yachthafen")
    for j in range(22):
        for v_ in (-1, 1): L_ = rf.uniform(7, 11); BOOT.append((a+u*(20+j*14.6)+quer(u)*v_*(2.5+L_/2), quer(u), L_, L_*.31))
sam([np.array([c-r*l/2-quer(r)*b/2, c+r*l*.15-quer(r)*b/2, c+r*l/2, c+r*l*.15+quer(r)*b/2, c-r*l/2+quer(r)*b/2]) for c, r, l, b in BOOT], f'fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width=".35"', "Boote im Yachthafen, 220 Liegeplätze")
kreis(A(19324, 25763), 3, "#f4f1ea", "R-40 Leuchtfeuermast 19 m", f' stroke="{P["gruen"]}" stroke-width="1.6"')
WH = A((18837, 24055), (19128, 23823), (19397, 24158), (19106, 24391)); fl(WH, "#4f93c4", "Wissenschaftshafen, Becken 430 x 372 m", P["kontur"], 1); zug(np.vstack([WH, WH[:1]]), "#b9ae98", 12, "Kaimauern des Wissenschaftshafens"); zug(np.vstack([WH, WH[:1]]), "#d8d2c0", 8)
fl(re_(A(19262, 23990), ein(A(269, 335)), 46, 14), "#4f93c4", "Hafeneinfahrt Wissenschaftshafen 46 m"); zug([A(18990, 24209), A(19190, 24049)], "#cfc7b4", 9, "Pier im Wissenschaftshafen")
hk = ein(A(269, 336)); sc_ = lambda c, r, l, b: np.array([c-r*l/2-quer(r)*b/2, c+r*l*.3-quer(r)*b/2, c+r*l/2, c+r*l*.3+quer(r)*b/2, c-r*l/2+quer(r)*b/2])
kn_ = quer(hk)*-1; fl(sc_(A(19050, 24322)+kn_*12, -hk, 43.12, 10.65), "#1d3b52", "Tonnenleger Heimdall 43,12 x 10,65 m", P["kontur"], .5); fl(re_(A(19050, 24322)+kn_*12+hk*4, hk, 12, 7), P["papier"], "Heimdall, Aufbauten", P["kontur"], .3); fl(sc_(A(18925, 24165)+kn_*9, -hk, 20, 5.5), "#c0392b", "Hilfeleistungslöschboot, Liegeplatz", P["kontur"], .4)
FA = A(17822, 23434); fa = ein(A(60, -78)); [zug(np.vstack([[FA+fa*66], z]), "#e6f0f7", 3, f"Seelinie {n_}", ' stroke-dasharray="22 16" stroke-opacity=".75"') for n_, z in (("1", A((18300, 22985), (19839, 22768))), ("3", A((18700, 23330), (19560, 24120), (20784, 25743))))]; fl(re_(FA+fa*26, fa, 64, 14), "#cfc7b4", "Fähranleger der Seelinien 1 und 3", P["kontur"], .8); fl(sc_(FA+fa*30+quer(fa)*16, fa, 59, 13.4), P["papier"], "Fähre Linie 1, 59 x 13,4 m", P["kontur"], .5)
for x, y, nm, kn in ((18668, 25800, "Segelclub Reetum, Bootsschuppen", "R-56"), (18742, 25668, "DRK-Wasserrettung", "")):
    h = re_(A(x, y)+A(20, 5), ein(A(258, -469)), 26, 12); fl(h, "#efe8d4", f"{kn} {nm}".strip(), P["kontur"], .6); txt(h.mean(0)+A(12, 3), nm.split(",")[0], 7, fett=True, anker="start")
FM = re_(A(18900, 25385), ein(A(317, -401)), 58, 22); fl(FM, "#e7dcc0", "Fischmarkt an der Hafenstraße, Lage gesetzt", P["kontur"], .6)
for k in range(6): fl(re_(FM.mean(0)+ein(A(317, -401))*(k*9-22), ein(A(317, -401)), 5, 4), P["rot"] if k % 2 else P["papier"], "Marktstand", P["kontur"], .3)
for s in np.arange(1290, 2500, 17.):                        # Bäume und Bänke der Promenade
    c, u = bei(S["Hafenstraße"]["p"], s); kreis(c+quer(u)*17, 3.2, P["gruen"], "Promenadenbaum", ' fill-opacity=".85"')
# --- Plätze und Höfe der Bauwerke ---
fl(MKT, "#d9c9a2", "R-01 Der Markt 123/117 x 90 m, Kopfsteinpflaster", P["kontur"], .6)
for r in range(6, 44, 5): kreis(MM, r, "none", "", f' stroke="{"#b8a67c" if r % 2 else "#efe4c4"}" stroke-width="1.6"')
kreis(MM, 2.6, P["wasser"], "R-01 Reetbrunnen 5,2 m", f' stroke="{P["grau"]}" stroke-width=".9"')
fl(KIH, "#b2c592", "Kirchhof der Marienkirche", P["grau2"], .6); fl(KJH, "#a9c187", "Alter Kirchhof St. Jürgen", P["grau2"], .8); fl(re_(tkc, tu, 84, 48), "#b7c99a", "Kirchplatz St. Gertrud", P["grau2"], .6); fl(re_(nk, bgn, 62, 46), "#cfc7ab", "Kirchplatz Nikolaikirche", P["grau2"], .6)
fl(WAH, "#c9c4b6", "R-20 Hof der Feuerwache mit acht Toren", P["grau2"], .5); fl(SCHL, "#9c3126", "R-20 Schlauchturm", P["kontur"], .5)
fl(GSH, "#d8c9a4", "R-27 Pausenhof mit Kastanien", P["grau2"], .5); fl(GST, "#a65f3e", "R-27 Turnhalle", P["kontur"], .5); fl(GMP, "#d8c9a4", "R-28 Pausenhof", P["grau2"], .5); fl(GMS, "#86ab66", "R-28 Sportplatz 80 x 44 m", P["papier"], .8)
for h in GMR: fl(h, "#a65f3e", "R-28 Gesamtschule, Riegel 57 x 15 m", P["kontur"], .5)
fl(GMH, "#8d8271", "R-28 Sporthalle, Dreifachfeld", P["kontur"], .5); fl(HHF, "#b7cc8c", "R-24 Freilauf zwischen Obstbäumen", "#7f9a62", .9)
for h in HHB: fl(h, "#7a6f5c", "R-24 Stall und Scheune", P["kontur"], .4)
fl(re_(jmc, jmu, 26, 26), "#c9c79a", "R-22 Mühlenhof", P["grau2"], .4); fl(MU2, "#a65f3e", "R-23 Mühlenmuseum, zweiter Bau", P["kontur"], .4)
fl(LRF, "#d9cfb6", "R-05 Landratsamt, Südflügel im Hof", P["kontur"], .4); fl(RHS, "#a65f3e", "R-02 Rathaus, Südflügel von 1712", P["kontur"], .4); fl(HO2, "#b0674a", "R-10 Hochschule, Speicher Ost", P["kontur"], .5); fl(HOZ, "#bcd3df", "R-10 Gläserner Zwischenbau", P["kontur"], .4)
# --- Gebäude ---
sam([h for h, _ in HINTER], f'fill="#9a8a70" stroke="{P["kontur"]}" stroke-width=".3"', "Hofgebäude und Hinterhäuser ohne eigene Nummer")
F = dict(kaufmann=("#b5593f", "#c0694c", "#a84f3a", "#c98a5e"), speicher=("#a4553d", "#a4553d", "#9a4d37", "#a4553d"), kai=("#a85c42", "#b87455", "#9f5238", "#c28a66"), zeile=("#bb7553",), garten=("#c07a52", "#c88a62", "#b9724c"),
         amt=("#d9cfb6",), gross=("#a65f3e",), wehr=("#9c3126",), schule=("#a65f3e",), hafen=("#efe8d4",), rathaus=("#a65f3e",), hospital=("#c98a5e",), bahnhof=("#a65f3e",))
gruppe(f'stroke="{P["kontur"]}" stroke-width=".35"')
ART = dict(kaufmann="Kaufmannshaus", speicher="Speicherhaus", kai="Haus am Kai", zeile="Reihenhaus", garten="Haus mit Garten")
for i, e in enumerate(HAEUSER):
    if e["art"] in ("kirche", "tor", "turm", "muehle", "hospital"): continue
    nm = (f'{e["kn"]} ' if e.get("kn") else "")+(ART.get(e["art"], "Gebäude"))+(f', {e["name"]}' if "name" in e else "")
    w(f'<!-- {nm}, {e["str"]} {e["nr"]} --><path d="{pf(e["haus"])}" fill="{F[e["art"]][i*7 % len(F[e["art"]])]}"/>')
ende(); sam([np.array(x) for x in FIRST]+[np.array(x) for _, x in HINTER if x is not None], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".35"', "Dachfirste", False)
for i, h in enumerate(HOT, 2): fl(h, "#b06a4c", f"Gebäude, Hotel am Bahnhofsvorplatz, Bahnhofsvorplatz {i}", P["kontur"], .5); e = dict(str="Bahnhofsvorplatz", nr=str(i), mitte=h.mean(0), haus=h, art="gross", name="Hotel, Name offen"); HAEUSER.append(e)
kc_ = "#a08f6a"
for K_, nm in ((MK, "R-04 Marienkirche 72 x 28 m, Turm 108 m, Marienstraße 1"), (KG, "R-26 St. Gertrud 58 x 26 m, Türme 99 m, Torgasse 1"), (KN, "R-12 Nikolaikirche 48 x 24 m, Turm 82 m, Böttcherstraße 1"), (KJ, "R-18 St. Jürgen 41 x 16 m, Turm 94 m")):
    if "chor" in K_: fl(K_["chor"], kc_, nm.split(" ")[0]+" Chor", P["kontur"], .6)
    fl(K_["schiff"], kc_, nm, P["kontur"], .8); c = np.array(K_["schiff"]); zug([(c[0]+c[3])/2, (c[1]+c[2])/2], P["kontur"], .5)
    for t in (K_["turm"] if isinstance(K_["turm"], list) else [K_["turm"]]): fl(t, "#5f8f86", nm.split(" ")[0]+" Turm mit Kupferhelm", P["kontur"], .8); zug([t[0], t[2]], P["kontur"], .4); zug([t[1], t[3]], P["kontur"], .4)
kreis(A(17940, 25950.5), 4.2, "#5f8f86", "R-02 Rathausturm 52 m, achteckig", f' stroke="{P["kontur"]}" stroke-width=".6"'); fl(re_(A(17930.5, 25945.6), O_, 13, 4), "#e4d3a4", "R-02 Renaissance-Laube von 1578", P["kontur"], .4)
kreis(wtc, 11.85, "#a65f3e", "R-21 Wasserturm 23,7 m, 30 m hoch, Am Wall 5", f' stroke="{P["kontur"]}" stroke-width=".8"'); kreis(wtc, 5, "#d9cfb6", "R-21 Laterne", f' stroke="{P["kontur"]}" stroke-width=".5"')
kreis(jmc, 4.75, "#6b4a32", "R-22 Jürgensmühle, Sockel 9,5 m, Müllerstraße 12", f' stroke="{P["kontur"]}" stroke-width=".6"')
for t in (.5, .5+np.pi/2): v_ = A(np.cos(t), np.sin(t))*11; zug([jmc-v_, jmc+v_], P["papier"], 1.4, "R-22 Mühlenflügel, Spannweite 22 m")
fl(re_(BT_, BTU, 9, 17), "#8a5138", "R-19 Bardautor 17 x 9 m, Große Burgstraße 30", P["kontur"], .8); [kreis(BT_+quer(BTU)*k*8.5-BTU*-3, 4, "#8a5138", "R-19 Torturm 26 m", f' stroke="{P["kontur"]}" stroke-width=".7"') for k in (-1, 1)]; fl(re_(BT_, BTU, 9, 4.2), P["papier"], "R-19 Durchfahrt 4,2 m")
for g, n_ in ((A(16399, 25990), "Nissentor"), (A(17375, 26922), "Boysentor"), (A(17645, 23323), "Nordertor"), (A(19067, 25185), "Kaipforte")): fl(re_(g, O_, 18, 14), "none", f"{n_}, abgegangen", P["kontur"], 1.4, ' stroke-dasharray="4 3"')
ku = ein(A(320, -48)); kv = quer(ku)                         # Klinikum: Hospitalkern um einen Hof, drei Bettenhäuser
for x, y, b_, t_ in ((0, 17, 52, 12), (-20, -6, 12, 34), (20, -6, 12, 34)): fl(re_(KLK+ku*x+kv*y, ku, b_, t_), "#c98a5e", "R-31 Klinikum, Altes Hospital, Am Hospital 4", P["kontur"], .6)
for k, n_ in enumerate(("West", "Mitte", "Ost")): h = re_(KLK-ku*(150-k*42)-kv*20, kv, 88, 17); fl(h, "#cfc3ac", f"R-31 Bettenhaus {n_}, fünf Geschosse", P["kontur"], .6); k == 1 and (kreis(h.mean(0), 8, "#e9e3d2", "R-31 Hubschrauberlandeplatz", f' stroke="{P["rot"]}" stroke-width="1"'), txt(h.mean(0)+A(0, 4), "H", 11, farbe=P["rot"], fett=True, halo=False))
fl(re_(KLK-ku*85-kv*8, ku, 118, 4), "#bcd3df", "R-31 Verbindungsgang", P["kontur"], .4)
# --- Bäume ---
_n = 0
gruppe(f'fill="{P["gruen"]}" fill-opacity=".72"'); w("<!-- Garten- und Hofbäume -->")
for q, r in OBST:
    if frei(re_(q, O_, 1.4*r, 1.4*r), ("hof",)) and innen(q, UMRISS): w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}"/>'); _n += 1
for h, k in ((HHF, 14), (KJH, 16), (KIH, 9), (GSH, 6)):
    for _ in range(k):
        t = rng.random(len(h)); t /= t.sum(); q = (np.array(h)*t[:, None]).sum(0)*.55+np.array(h)[rng.integers(len(h))]*.45
        if not any(innen(q, g) or abst(q, np.vstack([g, g[:1]])) < 4 for g in ([KJ["schiff"], KJ["turm"], KJ["chor"], MK["schiff"], MK["turm"], np.array(MK["chor"])])): w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="3.6"/>')
ende()
# --- Hausnummern ---
HNR = []
gruppe(f'font-size="3.6" text-anchor="middle" fill="{P["papier"]}"'); w("<!-- Hausnummern -->")
for e in HAEUSER:
    c = e["mitte"]; HNR.append([round(float(c[0])), round(float(c[1])), e["nr"], e["str"]])
    if e["art"] in ("kaufmann", "speicher", "kai", "zeile", "garten"): vn = c-e["n"]*(abs((e["haus"]-c)@e["n"]).max()-4) if "n" in e else c; w(f'<text x="{vn[0]:.1f}" y="{vn[1]+1.3:.1f}">{e["nr"]}</text>')
    else: w(f'<text x="{c[0]:.1f}" y="{c[1]+2:.1f}" font-size="6" fill="{P["schwarz"]}">{e["nr"]}</text>')
ende()

# ============================================================ Busnetz und Haltestellen ============================================================
KP, KE = [], {}
def kante(i, j): e = float(np.hypot(*(KP[i]-KP[j]))); KE.setdefault(i, []).append((j, e)); KE.setdefault(j, []).append((i, e))
BUSS = [n for n, v in S.items() if v["hb"] >= 5 and n not in ("Am Kai", "Am Hospital")]
for n in BUSS:
    zs = [S[n]["p"]] if "zweit" not in S[n] else S[n]["ast"]
    for p in zs+([FERN[7][0]] if n == "Bahnhofsvorplatz" else []):
        vor = None
        for s in np.append(np.arange(0, lang(p), 8.), lang(p)): KP.append(bei(p, s)[0]); vor is not None and kante(vor, len(KP)-1); vor = len(KP)-1
KA_ = np.array(KP)
for i in range(len(KP)):
    dd = np.hypot(*(KA_-KA_[i]).T)
    for j in np.where((dd < 9) & (np.arange(len(KP)) > i+1))[0]: kante(i, int(j))
ENDEN = [i for i in range(len(KP)) if len(KE.get(i, [])) == 1]
for i in ENDEN:                                               # Straßenenden an die nächste andere Straße anschließen
    dd = np.hypot(*(KA_-KA_[i]).T); dd[max(0, i-6):i+7] = 1e9; j = int(np.argmin(dd))
    if dd[j] < 60: kante(i, j)
import heapq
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
HALT = {"Markt": (an_("Krämerstraße", (17950, 25850)), "Krämerstraße, Nordseite des Marktes", 0), "Speicherviertel": (an_("Hopfenstraße", (17800, 24850)), "Hopfenstraße, vor der Stadtbibliothek", 0), "Wissenschaftshafen": (an_("Hafenstraße", (18640, 24130)), "Hafenstraße, an der Hochschule", 0),
        "Yachthafen": (an_("Hafenstraße", (18680, 25570)), "Hafenstraße, Ecke Königstraße", 0), "Kaipforte": (an_("Hafenstraße", (19015, 24960)), "Hafenstraße, unterhalb der Gasse An der Kaipforte", 0), "Am Wall": (an_("Am Wall", (17325, 25090)), "Am Wall, vor der Feuerwache", 0),
        "Bardautor": (an_("Große Burgstraße", (16600, 25424)), "Große Burgstraße, vor dem Tor", 0), "Nissentor": (an_("Müllerstraße", (16582, 25997)), "Müllerstraße, Ecke Nissengasse", 0), "Boysentor": (an_("Breite Straße", (17360, 26850)), "Breite Straße, am Südende", 0), "Nordertor": (an_("Hafenstraße", (17700, 23445)), "Hafenstraße, am Nordende", 0),
        "Bahnhof / ZOB": (BHF+bh*46+bn*10, "Bahnhofsvorplatz", 1), "Fischergrube": (an_("Fischergrube", (18060, 25312)), "Fischergrube, Ecke Krämerstraße", 1), "Königstraße": (an_("Königstraße", (18230, 24706)), "Königstraße, Ecke Ladegasse", 1), "Bardauer Straße": (an_("Bardauer Straße", (17470, 24380)), "Bardauer Straße, Ecke Hopfenstraße", 1),
        "Große Burgstraße": (an_("Große Burgstraße", (16960, 25318)), "Große Burgstraße, Ecke Sackstraße", 1), "Apothekergasse": (an_("Breite Straße", (17355, 26200)), "Breite Straße, Ecke Apothekergasse", 1), "Amtsgasse": (an_("Breite Straße", (17357, 25660)), "Breite Straße, Ecke Amtsgasse", 1),
        "Ladegasse": (an_("Hafenstraße", (18968, 24470)), "Hafenstraße, Ecke Ladegasse", 1), "Neubaugasse": (an_("Hafenstraße", (17990, 23712)), "Hafenstraße, Ecke Neubaugasse", 1), "Schulen": (an_("Reihenstraße", (17790, 23975)), "Reihenstraße, hinter der Gertrudenschule", 1), "St. Gertrud": (an_("Reihenstraße", (17400, 23467)), "Reihenstraße, an der Kirche", 1),
        "Nordhörn": (an_("Reihenstraße", (16810, 22671)), "Reihenstraße, Ecke Wallgasse", 1), "Uferstraße": (an_("Hafenstraße", (18272, 26286)), "Hafenstraße, unterhalb der Uferstraße", 1), "Hafenstraße Süd": (an_("Hafenstraße", (17935, 26680)), "Hafenstraße, am Südende", 1)}
LINIEN = {"1": ("#b3261e", "Mühlenviertel", ["Boysentor", "Apothekergasse", "Amtsgasse", "Fischergrube", "Markt", "Fischergrube", "Am Wall", "Bardautor", "Nissentor", "Bahnhof / ZOB"]), "2": ("#1f5fa8", "Speicherviertel", ["Yachthafen", "Fischergrube", "Markt", "Speicherviertel", "Bardauer Straße"]),
          "3": ("#1c7a4d", "Kaiviertel", ["Nordertor", "Neubaugasse", "Wissenschaftshafen", "Ladegasse", "Kaipforte", "Yachthafen", "Fischergrube", "Markt"]), "4": ("#8a4fa0", "Nordhörn", ["Nordhörn", "St. Gertrud", "Schulen", "Königstraße", "Fischergrube", "Markt", "Fischergrube", "Yachthafen"]),
          "5": ("#c9781a", "Marktviertel", ["Bahnhof / ZOB", "Nissentor", "Bardautor", "Große Burgstraße", "Fischergrube", "Markt", "Fischergrube", "Yachthafen", "Uferstraße", "Hafenstraße Süd"])}
LL = {}
for i, (n, (col, vt, hs)) in enumerate(LINIEN.items()):
    g = 0; teile = []
    for a, b in zip(hs, hs[1:]): p, l_ = bahnweg(HALT[a][0], HALT[b][0]); g += l_; teile.append(p)
    LL[n] = g; p = np.vstack(teile); q = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .2]]; o = (i-2)*1.25
    zug(q+A(o, o*.6), col, 1.1, f"Stadtbuslinie {n} {vt}, {g/1000:.1f} km", ' stroke-opacity=".9"')
for n, (q, l_, neu) in HALT.items():
    kreis(q, 6, P["papier"], f"Haltestelle Reetum, {n}", f' stroke="{P["rot"]}" stroke-width="2"'); txt(q+A(0, 2.6), "H", 7.4, farbe=P["rot"], fett=True, halo=False)
# --- Beschriftung ---
wi = lambda u: (lambda a: a-180 if a > 90 else a+180 if a <= -90 else a)(float(np.degrees(np.arctan2(u[1], u[0]))))
for n, v in S.items():
    g = 15 if v["hb"] >= 8 else 10 if v["hb"] >= 5 else 6.2
    for p in v["ast"]:
        L = lang(p); k = max(1, int(L//(330 if g > 7 else 230)))
        for j in range(k):
            s = L*(j+.5)/k
            if L < len(n)*g*.5: continue
            q, u = bei(p, s); 
            if min(np.hypot(*(q-h[0])) for h in HALT.values()) < len(n)*g*.28+8: s += len(n)*g*.3+12; q, u = bei(p, min(s, L-10))
            a_ = wi(u); r_ = np.radians(a_); txt(q+A(-np.sin(r_), np.cos(r_))*g*.32, n, g, a_, kursiv=True)
for n, (q, l_, neu) in HALT.items(): txt(q+(A(-9, -5) if n == "Markt" else A(9, -5)), n, 9, farbe=P["rot"], fett=True, anker="end" if n == "Markt" else "start")
for e in HAEUSER:
    if "name" not in e or e.get("art") == "kirche" or e["name"].startswith("Hotel"): continue
    kurz = e["name"].split(",")[0].replace(" mit Leitstelle", ""); eng = e["art"] in ("kaufmann", "speicher", "kai", "garten", "zeile")
    if eng and "n" in e: b_ = abs((e["haus"]-e["mitte"])@e["n"]).max(); a_ = wi(e["n"]); r_ = A(np.cos(np.radians(a_)), np.sin(np.radians(a_))); txt(e["mitte"]+A(-r_[1], r_[0])*1.2, kurz, min(5.2, 2*b_/len(kurz)*1.75), a_, fett=True)
    else: txt(e["mitte"]+A(0, 12 if e["art"] not in ("turm", "muehle") else 20), kurz, 9 if e["art"] in ("wehr", "schule", "amt", "gross", "hafen", "bahnhof", "hospital", "tor") else 8, fett=True)
for q, s, g in ((MM+A(24, -20), "Markt", 13), (A(18079, 25903), "Marienkirche", 10), (tkc+tn*21, "St. Gertrud", 10), (nk+A(0, 26), "Nikolaikirche", 9), (sj+A(6, 24), "St. Jürgen", 10), (A(19010, 25890), "Yachthafen", 30), (A(19120, 24120), "Wissenschaftshafen", 22), (A(16268, 26312), "Kleingärten Am Wall", 12), (stc+A(-6, 125), "Wallstadion", 18), (A(17240, 22965), "Friedhof", 14), (q-A(0, 0), "", 1), (A(15277, 23040), "Versorgungsbetrieb und Busdepot", 15),
                (A(15735, 25985), "Klinikum Reetum", 15), (FM.mean(0)+A(46, 6), "Fischmarkt", 9), (ds+A(-30, -56), "Lokschuppen", 11), (GSP.mean(0)+A(8, 24), "Güterschuppen", 10), (A(16399, 25972), "Nissentor", 11), (A(17405, 26950), "Boysentor", 11), (A(17600, 23312), "Nordertor", 11), (A(19075, 25172), "Kaipforte (abgegangen)", 8), (HHF.mean(0), "Hühnerhof", 8), (GMS.mean(0), "Sportplatz", 8), (A(17925, 23410), "Fähranleger", 11), (A(18915, 24290), "Hochschule für Ozeanografie", 9)):
    if s: txt(q, s, g, fett=True)
for q, s in ((A(17330, 23900), "NORDHÖRN"), (A(16960, 25830), "MÜHLENVIERTEL"), (A(17830, 26180), "MARKTVIERTEL"), (A(17790, 24640), "SPEICHERVIERTEL"), (A(18640, 24880), "KAIVIERTEL")): w(f'<text x="{q[0]}" y="{q[1]}" font-size="78" letter-spacing="10" text-anchor="middle" fill="{P["fachwerk"]}" fill-opacity=".34" font-weight="bold">{s}</text>')
for q, s, g, a_ in ((A(19000, 23200), "Lundsee", 120, 0), (A(15280, 23368), "A 32", 26, -8), (A(16205, 24780), "K 215 nach Langby", 16, 64), (A(16150, 23352), "B 540", 22, 3), (A(15655, 22700), "B 540 nach Norderhavn", 16, -80), (A(15278, 25700), "nach Süden", 16, -90), (A(16650, 27100), "Landstraße", 16, -55), (A(15620, 24480), "Umgehungsgleis", 15, -78), (A(16130, 22330), "nach Langby", 14, 56), (A(16640, 22260), "nach Nesborg", 14, -59), (A(17850, 27300), "Lundsee", 60, -60)):
    txt(q, s, g, a_, "#e6f0f7" if s == "Lundsee" else None, kursiv=True, halo=s != "Lundsee")
txt(A(15130, 22190), "Reetum", 120, fett=True, anker="start"); txt(A(15135, 22245), "40.000 Einwohner · 7,58 km²", 34, anker="start")
ende()
# --- Leiste ---
y0 = VB[1]+VB[3]; w(f'<rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="{LEI}" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="3"/>')
for k, (f, t) in enumerate((("#b5593f", "Kaufmannshaus"), ("#a4553d", "Speicher"), ("#bb7553", "Reihen- und Mehrfamilienhaus"), ("#c07a52", "Haus mit Garten"), ("#9a8a70", "Hofgebäude"), ("#a9c187", "Innenhof, Garten"), (P["papier"], "Hauptstraße"), ("#efe8d4", "Nebenstraße"), ("#e3d8bc", "Gasse"), ("#a5694a", "Stadtmauer"), ("#ffc36a", "Bundesstraße"), ("#b5ada0", "Bahn"))):
    x, y = VB[0]+60+(k//3)*560, y0+50+(k % 3)*86; w(f'<rect x="{x}" y="{y}" width="70" height="38" fill="{f}" stroke="{P["kontur"]}" stroke-width="2"/>'); txt(A(x+88, y+31), t, 36, anker="start", halo=False)
for k, (n, (col, vt, _)) in enumerate(LINIEN.items()): x, y = VB[0]+2320+(k//3)*560, y0+69+(k % 3)*86; zug(A((x, y), (x+70, y)), col, 9); txt(A(x+88, y+12), f"Linie {n} {vt}", 36, anker="start", halo=False)
x, y = VB[0]+3440, y0+150
for k in range(5): w(f'<rect x="{x+k*180}" y="{y}" width="{180}" height="24" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="2"/>')
txt(A(x, y-16), "0", 34, halo=False); txt(A(x+900, y-16), "900 m", 34, halo=False)
fl(A((VB[0]+4470, y0+60), (VB[0]+4504, y0+180), (VB[0]+4470, y0+156), (VB[0]+4436, y0+180)), P["schwarz"], "Nordpfeil"); txt(A(VB[0]+4470, y0+240), "N", 54, fett=True, halo=False)
w("</svg>")

# ============================================================ Register ============================================================
rn = {n for n in S if n in K.STR or n in ("Uferstraße", "Schmiedestraße")}
RN2 = lambda n: f"{n} (Reetum)" if n in rn else n
ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
hinw = K.reg["strassen"]
for n, v in S.items(): hinw[RN2(n)] = dict(ort="Reetum", quelle="skript", art=v["art"], breite=v["fb"], verlauf=[ru_(p) for p in v["ast"]])
_bv = hinw["Bahnhofsvorplatz"]["verlauf"]; _bp = _bv[0]; _bv.append(ru_([BHF+bh*20, BHF+bh*46, min((_bp[0], _bp[-1]), key=lambda q: np.hypot(*(A(*q)-BHF)))]))
hinw["Am Markt"] = dict(ort="Reetum", quelle="skript", art="Platz", breite=90, verlauf=[ru_(np.vstack([MKT, MKT[:1]]))])
K.reg["hausnummern"] += [[x, y, n, RN2(s)] for x, y, n, s in HNR]
K.reg["oeffentlich"] += [dict(name=e["name"], nummer=e.get("kn", ""), adresse=f'{RN2(e["str"])} {e["nr"]}', x=round(float(e["mitte"][0])), y=round(float(e["mitte"][1])), ort="Reetum") for e in HAEUSER if "name" in e]
K.reg["beschriftungen"] += [[round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["name"]] for e in HAEUSER if "name" in e]
REGIO = [f"Regiobus Reetum–{o}" for o in ("Frederikskoog", "Langby", "Sandhörn", "Bakendorp", "Holtum", "Osterlund")]
K.hal["haltestellen"] += [dict(ort="Reetum", name=n, lage=l_, x=round(float(q[0])), y=round(float(q[1])), linien=[f"Stadtlinie {k}" for k, v in LINIEN.items() if n in v[2]]+(REGIO if n.startswith("Bahnhof") else ["Schulfahrten der Regiobusse"] if n == "Nordertor" else []), umstieg=["RE 1", "RB 1", "Fernverkehr"] if n.startswith("Bahnhof") else ["Seelinien 1 und 3"] if n == "Nordertor" else []) for n, (q, l_, neu) in HALT.items()]
K.hal["linienwege"].update({f"Reetum, Stadtlinie {n}": v[2] for n, v in LINIEN.items()})
for n_, x in (("Gesamtkarte_Reetum.svg", "\n".join(out)), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    print("Linienlängen km", {k: round(v/1000, 1) for k, v in LL.items()}, "Bäume", _n, "Höfe", len(GAERTEN), "Hinterhäuser", len(HINTER), "Türme", len(TUERME))
    for e in HAEUSER:
        if "name" in e: print(f'  {e.get("kn", "")} {e["name"]}: {e["str"]} {e["nr"]}')
