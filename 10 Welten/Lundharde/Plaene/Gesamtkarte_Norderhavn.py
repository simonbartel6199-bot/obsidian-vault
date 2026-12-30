#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 6: Norderhavn mit Hafengelände, Gewerbegebiet und Reetums Versorgungsanlagen, freigegeben am 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 bis 5 (Langby, Reetum, Nesborg, Frederikskoog, Sandhörn); diese bleiben unverändert und laufen zuerst.
Kaikante, Becken, Anleger, B 1, Tor, Gleise und Lage der Bereiche stammen aus Norderhavn_Hafenplan (Einheit x 2 + 19580 / 16393),
Küste und Marsch aus der Landschaftskarte (Einheit / 0,02117). Maße der Schiffe aus dem ÖPNV-Buch und dem Polizeibuch.
Eigener fester Zufallsstartwert (1893), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Norderhavn.py [Zielordner]
schreibt Gesamtkarte_Norderhavn.svg und ergänzt Strassenregister.json und Haltestellen.json um Norderhavn.
"""
import contextlib, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_NORDERHAVN"): import Gesamtkarte_Sandhoern                    # lädt alle vorigen Orte, schreibt in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, innen, abst, lage
out = K.out; out.clear()
rng = np.random.default_rng(1893)

# ======================================================== Grundlagen aus den Plänen ========================================================
VB = (18800, 16280, 3300, 2960); LEI = 230
O_, S_ = A(1, 0), A(0, 1)
Q = lambda *p: np.array(p, float)*2+A(19580, 16393)             # Hafenplan-Einheit -> Meter
L_ = lambda *p: np.array(p, float)/.02117                       # Landschaftskarte -> Meter
HAFEN = Q((864.5, 200), (786.5, 207), (576.4, 226), (300, 351.1), (321.2, 554.3), (385.1, 795.2), (366, 896), (366, 932), (448, 923), (562.1, 1078.6), (732.2, 1005.4), (968.4, 965.2), (994.4, 939.2), (883.4, 377.1), (883.4, 218.9))
KAI = Q((576.4, 226), (864.5, 200), (883.5, 219), (883.5, 377), (994.5, 939), (968.5, 965), (732, 1005.5))
BN, BS = Q((750, 275), (925, 275), (925, 360), (750, 360)), Q((775, 775), (1005, 775), (1005, 860), (775, 860))        # Nord- und Südbecken
KUESTE = np.vstack([L_((385.6, 356), (419.5, 345.5), (423.9, 342.4), (429.5, 335.2), (432, 335), (434.2, 336.6)), Q((576.4, 226))])
SUED = np.vstack([Q((732, 1005.5)), L_((447.4, 394.5), (450.3, 404.9), (448.6, 423.5))])
LAND = np.vstack([KUESTE, SUED, L_((385.6, 423.5))])
WB = Q((582, 214), (577, 236), (470, 285), (400, 316), (384, 282), (455, 246), (540, 205), (566, 196))                 # Werftbecken, in die Landzunge gebaggert
S = {}
B_ = ("Hafenstraße, Betonplatten", 4.2, 7.0); H_ = ("Hauptstraße im Hafen, Asphalt", 5.4, 8.0); W_ = ("Wohnstraße, Betonplatten", 4.0, 5.6); BU = ("Bundesstraße, Asphalt", 5.2, 7.5)
def st(name, art, *aeste, **k): S[name] = dict(name=name, art=art[0], hb=art[1], fb=art[2], ast=[np.array(a, float) for a in aeste], **k)
def weich(p, n=2):
    p = np.array(p, float)
    for _ in range(n): p = np.vstack([p[:1]]+[np.array([a*.8+b*.2, a*.2+b*.8]) for a, b in zip(p[:-1], p[1:])]+[p[-1:]])
    return p
TOR = Q((368, 913))[0]
st("Fährstraße", H_, np.vstack([TOR, weich(Q((372, 912), (550, 850), (700, 760), (840, 680), (935, 640)))]))
st("Reetumer Straße", BU, np.vstack([TOR, weich(np.vstack([Q((360, 915), (150, 910), (-59, 897)), L_((385, 397), (362, 412))]))]))
auf_ = lambda n, k, q: bei(S[n]["ast"][k], lage(S[n]["ast"][k], Q(q)[0]))[0]
FS, RS = (lambda x, y: auf_("Fährstraße", 0, (x, y))), (lambda x, y: auf_("Reetumer Straße", 0, (x, y)))
st("Lotsenweg", W_, np.vstack([FS(400, 902), weich(Q((403, 862), (404, 800), (414, 745), (432, 690), (436, 482)))]))
st("Zollstraße", B_, Q((436, 482), (752, 482)))
st("Werftstraße", B_, Q((436, 482), (440, 385), (602, 385)))
st("Am Kreuzfahrtkai", B_, Q((602, 385), (602, 266), (734, 266), (734, 385)))
st("Containerstraße", B_, Q((602, 385), (734, 385), (752, 396), (870, 396)))
st("Terminalstraße", B_, np.vstack([FS(753, 728), Q((753, 482), (752, 396))]))
st("Inselkai", B_, Q((753, 577), (888, 573), (906, 540)))
st("Silostraße", B_, np.vstack([FS(806, 700), Q((808, 742), (946, 742))]))
st("Löschbootkai", B_, np.vstack([FS(655, 787), Q((752, 812), (758, 884), (950, 884))]))
st("Heimstraße", W_, np.vstack([FS(452, 884), Q((482, 948), (758, 948), (900, 925))]), Q((758, 948), (758, 884)))
st("Zeilenring", W_, Q((508, 948), (560, 1040), (590, 1050), (728, 990), (728, 948)))
st("Gewerbering", B_, np.vstack([RS(262, 913), Q((262, 700), (40, 700)), RS(40, 903)]), np.vstack([RS(150, 910), Q((150, 700))]))
st("Am Wasserwerk", W_, np.vstack([RS(-95, 905), Q((-95, 770), (-330, 770))]))
# --- Bahn ---
HAUPT = np.vstack([weich(np.vstack([L_((384, 420)), Q((-250, 1350), (-50, 1180), (170, 1045), (271.5, 967.5), (460, 815), (640, 663), (720, 622), (950, 580))]), 3), A((21800, 17540), (22150, 17506), (22300, 17480))])
j0 = lage(HAUPT, Q((417, 850))[0]); gu = lambda s, q: bei(HAUPT, s)[0]+quer(bei(HAUPT, s)[1])*q
BSG = np.vstack([gu(j0-150, 0), gu(j0-90, 5)]+[gu(j0+x, 5) for x in range(-60, 241, 20)]+[gu(j0+290, 0)])                  # Bahnsteiggleis, südlich neben dem Streckengleis
bfu = bei(HAUPT, j0+95)[1]; BST = re_(gu(j0+95, 11.2), bfu, 170, 7)
HG = weich(np.vstack([gu(j0-10, 0), gu(j0+30, -2), Q((443, 802), (462, 762), (489, 729), (565, 639), (660, 549))]), 3)
YU = ein(Q((660, 549))[0]-Q((480, 734))[0]); lh = lang(HG); GL = [np.array([bei(HG, s_)[0]+quer(bei(HG, s_)[1])*x*(lambda t: t*t*(3-2*t))(min(1, (s_-lh+a_)/110)) for s_ in np.arange(lh-a_, lh+.1, 10.)]) for x, a_ in ((12, 480), (24, 480))]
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
def wer(p):
    p = tup(p); b = bb(p); g = set()
    for z in zellen(b): g.update(RAST.get(z, ()))
    for k in g:
        q, c, art = FL[k]
        if b[2] <= c[0] or c[2] <= b[0] or b[3] <= c[1] or c[3] <= b[1]: continue
        if not trennt(p, q): return art
    return None
def frei(p): return wer(p) is None
def imhafen(p, r=5): return all(innen(q, HAFEN) for q in p) and min(abst(q, np.vstack([HAFEN, HAFEN[:1]])) for q in p) > r
def band(p, b, art="strasse", zu=.6):
    for x, y in zip(p[:-1], p[1:]):
        L = np.hypot(*(y-x))
        if L > .5: belege(re_((x+y)/2, (y-x)/L, L+zu, b), art)
for n, v in S.items():
    for p in v["ast"]: band(p, 2*v["hb"]-.3, n)
for p, b in ((HAUPT, 9), (BSG, 6), (HG, 6), (GL[0], 6), (GL[1], 6)): band(p, b, "Gleis")
belege(BST, "Bahnsteig"); belege(BN, "Nordbecken"); belege(BS, "Südbecken"); belege(WB[[1, 2, 5, 6]], "Werftbecken")

# ======================================================== Gebäude ========================================================
HAEUSER, REIHE, MELD = [], {}, []
def bau(sn, ast, q, l, b, art, name=None, kn=None, u=None, **k):
    """Gebäude mit Mitte q (Hafenplan-Einheiten oder Meter), Länge l entlang der Straße bzw. entlang u, Tiefe b; Straßenseite und Lage ergeben sich."""
    c = Q(q)[0] if q[0] < 3000 else A(*q); p = S[sn]["ast"][ast]; s = lage(p, c); f, us = bei(p, s); u = us if u is None else ein(A(*u)); h = re_(c, u, l, b); a = wer(h)
    if a: MELD.append(f"{name or art} {sn}: stößt an {a}")
    seite = 1 if (c-f)@quer(us) > 0 else -1; n = quer(u); n = n if n@(c-f) > 0 else -n
    e = dict(str=sn, ast=ast, seite=seite, s=float(s), haus=h, mitte=c, art=art, u=u, n=n, **k)
    if name: e["name"] = name
    if kn: e["kn"] = kn
    HAEUSER.append(e); REIHE.setdefault((sn, ast, seite), []).append(e); belege(h, name or art); return e
X, Y = (1, 0), (0, 1)
# --- Fährstraße: Tor, Bahnhofsseite, Kühlhaus, Lagerhalle ---
PF = bau("Fährstraße", 0, (378, 921.5), 14, 7, "klinker", "Wache am Tor", u=ein(A(1, -.3)))
KU = bau("Fährstraße", 0, (790, 654), 110, 60, "halle", "Kühlhaus", u=X)
LA = bau("Fährstraße", 0, (692, 690), 130, 88, "halle", "Lagerhalle am Südbecken", u=X)
VB_ = bau("Fährstraße", 0, (584, 786), 52, 15, "klinker", "Verwaltung der Hafengesellschaft")
FT = bau("Fährstraße", 0, (900, 638), 24, 12, "klinker", "Abfertigung Fähranleger Sandhörn")
BA = bau("Lotsenweg", 0, (425, 787), 46, 14, "klinker", "Güterbahnhof mit Fahrdienstleiter", u=Y)
# --- Mitte: Zoll, Hafenmeisterei, Werkstätten, Betriebshof ---
HMB = bau("Zollstraße", 0, (478, 466), 44, 16, "klinker", "Hafenmeisterei"); ZO = bau("Zollstraße", 0, (512, 466), 38, 16, "klinker", "Zollamt")
WK = [bau("Zollstraße", 0, (x, 462), 40, 26, "halle", f"Hafenwerkstätten, Halle {i+1}") for i, x in enumerate((548, 576))]
KA = bau("Zollstraße", 0, (478, 499), 42, 22, "klinker", "Kantine"); BH = bau("Zollstraße", 0, (524, 502), 56, 30, "halle", "Betriebshof, Fahrzeughalle")
SIL_N = bau("Zollstraße", 0, (668, 465), 34, 14, "klinker", "Büro Containerumschlag")
# --- Containerhalle, Terminal Skandinavien, Bundespolizei ---
NH = bau("Containerstraße", 0, (695, 428), 160, 84, "halle", "Containerhalle"); BP = bau("Containerstraße", 0, (625, 402), 56, 16, "klinker", "Bundespolizei Norderhavn")
BPH = [bau("Containerstraße", 0, (626, y), 60, 14, "halle", f"Bundespolizei, Fahrzeughalle {i+1}", u=X) for i, y in enumerate((424, 442))]
TS = bau("Terminalstraße", 0, (824, 436), 120, 40, "glas", "Terminal Skandinavien", "K-19", u=X); LU = bau("Terminalstraße", 0, (775, 432), 40, 15, "klinker", "Reederei Lundlinie", u=Y)
IT = bau("Inselkai", 0, (842, 584), 26, 9, "klinker", "Wartehalle Fähranleger Bakendorp")
# --- Kreuzfahrt ---
KT = bau("Am Kreuzfahrtkai", 0, (662, 287), 170, 44, "glas", "Kreuzfahrtterminal", "K-20"); SM = bau("Am Kreuzfahrtkai", 0, (720, 287), 18, 12, "klinker", "Seemannsmission", u=X)
# --- Werft ---
W1 = bau("Werftstraße", 0, (545, 296), 150, 56, "werft", "Werft Norderhavn, Schiffbauhalle", "K-21", u=(1, -.455)); W2 = bau("Werftstraße", 0, (465, 334), 100, 40, "werft", "Werft, Maschinenbauhalle", "K-21", u=(1, -.455))
W3 = bau("Werftstraße", 0, (560, 366), 60, 18, "klinker", "Werft, Büros und Magazin"); W4 = bau("Werftstraße", 0, (500, 366), 44, 22, "werft", "Werft, Rohrschlosserei")
BK = bau("Werftstraße", 0, (345, 430), 24, 12, "backstein", "Der Bunker", "K-30", u=(.1, 1))
# --- Südteil: Silos, Löschboot ---
LB = bau("Löschbootkai", 0, (846, 877.6), 34, 7, "klinker", "Löschbootwache LB 40"); belege(re_(Q((900, 706))[0], O_, 100, 40), "Silofeld")
SIB = bau("Silostraße", 0, (846, 730), 22, 12, "klinker", "Siloanlage, Leitstand", "K-22")
# --- Unterkünfte ---
WH = []
for i, x in enumerate((516, 592, 668)):                        # drei Wohnheime, je ein Riegel mit zwei Flügeln
    e = bau("Heimstraße", 0, (x, 936), 104, 15, "heim", f"Wohnheim {i+1}"); WH.append(e)
    for v_ in (-1, 1): h = re_(e["mitte"]+O_*v_*44+A(0, -28), S_, 40, 15); e.setdefault("fluegel", []).append(h); a = wer(h); a and MELD.append(f"Flügel {i+1}: {a}"); belege(h, "Flügel")
for x, y in ((536, 962), (566, 962), (600, 962), (634, 962), (668, 962), (702, 962)): bau("Heimstraße", 0, (x, y), 52, 11, "zeile", stil="zeile")
for x, y in ((575, 984), (609, 984), (643, 984), (677, 984), (604, 1006), (638, 1006), (672, 1000)): bau("Zeilenring", 0, (x, y), 52, 11, "zeile", u=X, stil="zeile")
for x in (790, 826, 862): bau("Heimstraße", 0, (x, 963-(x-758)*.16-29), 56, 14, "heim", f"Möblierte Wohnungen, Haus {'ABC'[(x-790)//36]}")
for y in range(500, 735, 13):                                  # Häuser für Lotsen und Betriebsleitung, beide Seiten des Lotsenwegs
    for v_ in (-1, 1):
        f, us = bei(S["Lotsenweg"]["ast"][0], lage(S["Lotsenweg"]["ast"][0], Q((432, y))[0])); c = f+quer(us)*v_*-1*17
        if v_ > 0 and y > 690: continue
        if rng.random() < .16: continue
        h = re_(c, us, 11.5, 9.5)
        if frei(re_(c, us, 15, 11)) and imhafen(h, 8): bau("Lotsenweg", 0, tuple(c), 11.5, 9.5, "haus", u=tuple(us), stil="haus")
# --- Gewerbegebiet vor dem Tor ---
SUP = bau("Reetumer Straße", 0, (208, 866), 72, 46, "markt", "Supermarkt")
BM = bau("Reetumer Straße", 0, (92, 866), 84, 40, "gewerbe", "Baustoffhandel"); TK = bau("Reetumer Straße", 0, (175, 937), 30, 14, "gewerbe", "Tankstelle und Autohof")
for a, q, l, b, n in ((0, (232, 800), 84, 40, "Spedition Nordost"), (0, (232, 742), 76, 38, "Spedition, Umschlaghalle"), (0, (205, 677), 70, 34, "Lkw-Werkstatt"), (0, (120, 677), 60, 32, "Reifen- und Landmaschinenwerkstatt"), (0, (68, 742), 80, 36, "Spedition, Kühlgut"), (0, (68, 806), 64, 34, "Schiffsausrüster"),
                      (1, (172, 742), 60, 28, "Elektrobetrieb"), (1, (172, 800), 60, 28, "Metallbau"), (1, (128, 742), 60, 28, "Kfz-Werkstatt"), (1, (128, 800), 60, 28, "Schreinerei für Schiffsausbau")): bau("Gewerbering", a, q, l, b, "gewerbe", n if n != "Spedition Nordost" else "Spedition, Lager", **({} if a or q[1] < 700 else dict(u=Y)))
# --- Reetums Versorgungsanlagen (R-37) und Busdepot (R-60) ---
DE = bau("Reetumer Straße", 0, (-160, 872), 58, 22, "backstein", "Busdepot Reetum/Norderhavn", "R-60", u=X); DEW = bau("Reetumer Straße", 0, (-198, 872), 26, 16, "backstein", "Busdepot, Werkstatt", "R-60", u=X)
WW = bau("Am Wasserwerk", 0, (-140, 745), 58, 26, "klinker", "Wasserwerk, Filterhalle", "R-37"); KL = bau("Am Wasserwerk", 0, (-290, 795), 40, 16, "klinker", "Klärwerk, Betriebsgebäude", "R-37"); UW = bau("Am Wasserwerk", 0, (-235, 750), 34, 14, "klinker", "Umspannwerk", "R-37"); FW = bau("Am Wasserwerk", 0, (-160, 795), 46, 24, "klinker", "Fernwärme, Heizhaus", "R-37")
# ======================================================== Nummern ========================================================
for name in S:
    basis = 0
    for ast in range(len(S[name]["ast"])):
        hoch = basis
        for seite, z in ((1, 2), (-1, 1)):
            nr = basis+z
            for e in sorted(REIHE.get((name, ast, seite), []), key=lambda e: e["s"]): e["nr"] = str(nr); hoch = max(hoch, nr); nr += 2
        basis = hoch+hoch % 2
_l = sorted((e for e in HAEUSER if e["art"] == "haus"), key=lambda e: e["s"]); _l[len(_l)//2].update(name="Haus Brunner, Hafenmeister", lose=1); _l[len(_l)//2+3].update(name="Haus Toft, Lotsin", lose=1)

# ============================================================ Zeichnen ============================================================
KON = P["kontur"]
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+LEI}" font-family="Georgia, \'Times New Roman\', serif">')
w("<title>Gesamtkarte der Lundharde – Ausschnitt Norderhavn</title>"); w("<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt Norderhavn -->")
w(f'<defs><clipPath id="blatt"><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"/></clipPath><clipPath id="land"><path d="{K.d(LAND)}"/></clipPath></defs><g clip-path="url(#blatt)">')
w(f'<rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="#3d7fb0"/>')
def gruppe(attr): w(f"<g {attr}>")
def ende(): w("</g>")
def pf(p, zu=True): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
zug(KUESTE, "#6ea2c6", 90, "Flachwasser"); zug(SUED, "#6ea2c6", 90)
fl(LAND, "#d5e0b6", "Marsch und Landzunge, Küste nach der Landschaftskarte", "#17466c", 2)
gruppe('clip-path="url(#land)"'); rf = np.random.default_rng(1962)
mu = ein(A(1, .06)); ACK = ["#dcdcb0", "#d5e0b6", "#cbdaa6", "#d9dfae", "#d0dcae"]
for a in np.arange(-1500, 3400, 95.):                          # Marsch: schmale Fennen mit Gräben, wie im Hafenplan
    for b in np.arange(-300, 3000, 330.): fl(re_(A(18900, 16700)+mu*a+quer(mu)*(b+rf.uniform(-40, 40)), quer(mu), 330, 95), rf.choice(ACK), "", "#7fa6b4", 1.8)
DUE = np.vstack([KUESTE, Q((560, 250), (470, 285), (400, 316), (300, 351)), L_((419, 353), (400, 360), (385.6, 366))]); fl(DUE, "#c9d39a", "Dünen und Strandhafer auf der Landzunge", "#a9b57c", 1)
zug(KUESTE[:6], "#efe0a8", 76, "Sandstrand der Nordküste"); zug(KUESTE[5:], "#e6d7a4", 26, "Sandufer")
rd = np.random.default_rng(3)
sam([re_(q, ein(A(1, -.4)), rd.uniform(8, 22), rd.uniform(3, 6)) for q in (DUE.min(0)+rd.random(2)*np.ptp(DUE, axis=0) for _ in range(620)) if innen(q, DUE) and abst(q, KUESTE) > 48], 'fill="#e2d9ae" fill-opacity=".8"', "Dünenkämme")
zug(SUED, "#b7c790", 60, "Vorland am Westersund")
ende()
fl(HAFEN, "#c9c5ba", "Hafengelände Norderhavn 1.390 x 1.760 m, aufgeschütteter Grund, Betonplatten", "#8d8778", 2)
PLA = []
for x in np.arange(300, 1000, 30.):                            # Fugen der Betonplatten, grob
    for y in np.arange(200, 1080, 30.):
        q = Q((x, y))[0]
        if all(innen(q+A(*z), HAFEN) for z in ((15, 0), (-15, 0), (0, 15), (0, -15))): PLA += [[q-A(14, 0), q+A(14, 0)], [q-A(0, 14), q+A(0, 14)]]
sam(PLA, 'fill="none" stroke="#b7b2a4" stroke-width=".6"', "Fugen der Betonplatten", False)
GR = "#b9c99a"
for p, n in ((Q((335, 500), (424, 492), (428, 690), (405, 745), (392, 780), (372, 735), (338, 610)), "Gärten der Lotsenhäuser"), (Q((444, 520), (456, 520), (456, 690), (440, 706), (436, 700)), ""), (Q((508, 955), (722, 955), (722, 988), (590, 1044), (566, 1036)), "Rasen zwischen den Zeilen"), (Q((478, 905), (722, 892), (745, 900), (745, 942), (488, 942)), "Rasen an den Wohnheimen"), (Q((770, 905), (900, 894), (905, 918), (770, 940)), "Rasen an den möblierten Wohnungen"), (Q((330, 380), (425, 380), (425, 470), (332, 480)), "Brache am Nordwestrand")): fl(p, GR, n, "#94a676", .8)
# --- Flächen ---
SW = "#b3aea2"
def flaeche(p, n, f=SW): fl(p, f, n, P["grau2"], .8)
flaeche(Q((760, 484), (886, 484), (889, 568), (760, 571)), "Vorstaufläche Skandinavien, Asphalt", "#a5a197"); flaeche(Q((650, 494), (742, 494), (742, 560), (686, 560), (672, 540), (650, 540)), "Stapelfläche, Schwerlastpflaster")
flaeche(Q((750, 363.5), (882, 363.5), (882, 387), (750, 387)), "Kranfläche am Nordbecken, Schwerlastpflaster"); flaeche(Q((775, 749), (955, 749), (959, 771.5), (775, 771.5)), "Kranfläche am Südbecken, Schwerlastpflaster")
flaeche(Q((610, 227), (750, 214.5), (752, 257), (612, 257)), "Kreuzfahrtkai, Betonplatten", "#bdb6a4"); flaeche(Q((640, 800), (700, 800), (742, 818), (746, 872), (640, 872)), "Freilager", "#bfb69f")
flaeche(np.vstack([Q((612, 310), (724, 310), (724, 372), (612, 372))]), "Bus- und Parkplatz am Kreuzfahrtterminal", "#a5a197")
flaeche(Q((464, 512), (600, 520), (596, 548), (560, 560), (464, 560)), "Betriebshof", "#b9b4a8")
fl(Q((32, 660), (270, 660), (270, 912), (32, 902)), "#c6c1b2", "Gewerbegebiet", P["grau2"], 1); fl(Q((150, 920), (200, 921), (200, 948), (150, 946)), "#a5a197", "Tankstelle und Autohof", P["grau2"], .8)
for p, n in ((Q((180, 884), (246, 886), (250, 904), (180, 902)), "Parkplatz am Supermarkt"), (Q((184, 830), (252, 830), (252, 850), (184, 850)), ""), (Q((52, 884), (134, 886), (134, 900), (52, 896)), "Hof des Baustoffhandels")): flaeche(p, n, "#a5a197")
fl(Q((-335, 715), (-100, 715), (-100, 890), (-335, 880)), "#c4cba8", "R-37 gemeinsames Gelände: Wasserwerk, Klärwerk, Umspannwerk, Fernwärme, Busdepot", P["grau2"], 1.2); flaeche(Q((-225, 884), (-99, 884), (-99, 897), (-225, 893)), "R-60 Hof des Busdepots", "#b9b4a8")
# --- Becken und Kaimauern ---
def becken(p, n): fl(p, "#2f6b9e", n, KON, .8)
becken(BN, "Nordbecken 330 x 170 m, Containerumschlag"); becken(BS, "Südbecken 460 x 170 m, Fracht"); becken(WB, "K-21 Werftbecken")
KM = [np.vstack([KAI[:3], Q((883.5, 275), (750, 275), (750, 360), (883.5, 360), (883.5, 377)), Q((962.1, 775), (775, 775), (775, 860), (978.9, 860)), KAI[4:]]), WB[[1, 2, 3, 4, 5, 6]]]
for p in KM: zug(p, KON, 7, "Kaimauer"); zug(p, "#a9a596", 5.6)
fl(Q((886, 273), (928, 273), (928, 362), (886, 362)), "#3d7fb0"); fl(Q((965, 773), (1008, 773), (1008, 862), (982, 862)), "#3d7fb0")
SLP = Q((432, 286), (462, 272), (486, 312), (456, 326)); fl(re_(Q((437, 311))[0], ein(A(.45, 1)), 50, 24), "#a9a596", "K-21 Slipanlage", KON, .6); su = ein(A(.45, 1)); [zug([Q((437, 311))[0]-su*42+quer(su)*x, Q((437, 311))[0]+su*24+quer(su)*x], "#4c4a44", .8) for x in (-5, 5)]
# --- Anleger ---
PI = [Q((888, 415), (998, 407), (1002, 436), (891, 444)), Q((897, 460), (1007, 452), (1011, 481), (900, 489)), Q((905, 520), (1000, 500), (1007, 530), (912, 550)), Q((933, 630), (1025, 610), (1032, 640), (940, 660))]
for p, n in zip(PI, ("Fähranleger Skandinavien, Liegeplatz 1", "Fähranleger Skandinavien, Liegeplatz 2", "Fähranleger Bakendorp", "Fähranleger Sandhörn, Ende der B 1")): fl(p, "#b5b0a2", n, KON, 1.2)
for p in (Q((858, 420), (891, 417), (892, 435), (860, 438)), Q((867, 465), (900, 462), (901, 480), (869, 483))): fl(p, "#cfc7b4", "Klappenrampe", KON, .8); [zug([p[0]*(1-t)+p[1]*t, p[3]*(1-t)+p[2]*t], "#8d8778", .8) for t in (.25, .5, .75)]
# --- Straßen und Bahn ---
for p in (HAUPT, BSG, HG, *GL): zug(p, "#b5ada0", 6.4)
RANG = sorted(S.items(), key=lambda kv: kv[1]["hb"])
farbe = lambda v: "#f0b45a" if v["art"].startswith("Bundes") or v["name"] == "Fährstraße" else "#dcd6c6" if v["art"].startswith("Wohn") else "#d2cdbf"
for n, v in RANG:
    for p in v["ast"]: zug(p, KON, 2*v["hb"]+.4)
for n, v in RANG:
    for p in v["ast"]: zug(p, "#e2ddd0", 2*v["hb"]-.3, f"Gehwege {n}", ' stroke-linecap="round"')
for n, v in RANG:
    for p in v["ast"]: zug(p, farbe(v), v["fb"], f'{v["art"]} {v["fb"]} m, {n}'.replace(".", ","), ' stroke-linecap="round"')
k_ = lage(HAUPT, Q((950, 580))[0]); BRU = np.vstack([bei(HAUPT, s)[0] for s in np.arange(k_-6, lang(HAUPT), 10.)]); zug(BRU, KON, 10.5, "K-23 Sundbrücke, Stahlfachwerk"); zug(BRU, "#cfc7b4", 9)
sam([re_(c, quer(u), 16, 3.6) for c, u in (bei(BRU, x) for x in np.arange(170, lang(BRU)-10, 40.))]+[re_(bei(BRU, 24)[0], quer(bei(BRU, 24)[1]), 16, 3.6)], f'fill="#a89a78" stroke="{KON}" stroke-width=".5"', "K-23 Brückenpfeiler")
dc, du_ = bei(BRU, 80); kreis(dc, 11, "#a89a78", "K-23 drehbarer Mittelpfeiler", f' stroke="{KON}" stroke-width=".8"'); fl(re_(dc, du_, 90, 9.4), "#9fb0b4", "K-23 Drehteil 90 m", KON, .8)
sam([[dc+du_*(x-45)+quer(du_)*4.4*(-1)**i, dc+du_*(x-36)-quer(du_)*4.4*(-1)**i] for i, x in enumerate(range(0, 90, 9))], f'fill="none" stroke="{KON}" stroke-width=".5"', "K-23 Fachwerk", False)
for p, n in ((HAUPT, "Hauptstrecke Nordost"), (BSG, "Bahnsteiggleis"), (HG, "Hafengleis, Gütergleis 1"), (GL[0], "Gütergleis 2"), (GL[1], "Gütergleis 3")): zug(p, P["schwarz"], 2.4, n); zug(p, "#d8d2c2", 1.4)
for p in (HG, *GL): c, u = p[-1], ein(p[-1]-p[-2]); zug([c-quer(u)*3, c+quer(u)*3], P["rot"], 1.6, "Prellbock")
fl(BST, "#cfc7b4", "Bahnsteig 170 m, die einzige Fahrgastanlage des Hafens", KON, .5); bm = BST.mean(0); fl(re_(bm+bfu*20, bfu, 40, 3.4), "#7f8a86", "Bahnsteigdach", KON, .3)
BSZ = np.vstack([bei(S["Lotsenweg"]["ast"][0], 44)[0], bm-bfu*83]); zug(BSZ, KON, 3.4); zug(BSZ, "#e6e0d2", 2.6, "Zugang zum Bahnsteig")
UEB = []
for n in S:
    for p in S[n]["ast"]:
        for g in (HAUPT, HG):
            L = np.arange(0, lang(p), 1.); D = [abst(bei(p, x)[0], g) for x in L]; i = int(np.argmin(D))
            if D[i] < 1.2: UEB.append((n, bei(p, L[i])))
for n, (c, u) in UEB: [zug([c+u*k*8-quer(u)*4.5, c+u*k*8+quer(u)*4.5], P["rot"], .9, f"Bahnübergang {n}") for k in (-1, 1)]
# --- Zaun und Tor ---
[zug(z, "#4c4a44", 1.4, "Zaun des Hafengeländes", ' stroke-dasharray="6 2"') for z in (np.vstack([Q((398, 306)), HAFEN[3:7], TOR-A(0, 9)]), np.vstack([TOR+A(0, 9), HAFEN[7:11]]))]
for y in (-1, 1): fl(re_(TOR+A(0, y*7.6), O_, 5, 3), P["rot"], "Torpfeiler", KON, .3)
zug([TOR-A(0, 6), TOR+A(0, 6)], P["rot"], 1.6, "Tor, Schranke")
# --- Container, Lastzüge, Autos ---
BUNT = ["#b04a3a", "#2f6b9e", "#5f8a4a", "#d8a04a", "#8a8778"]; CO = [[] for _ in BUNT]; rc = np.random.default_rng(40)
STA = Q((650, 494), (742, 494), (742, 560), (686, 560), (672, 540), (650, 540))
for x in np.arange(1306, 1478, 13.4):
    for y in np.arange(996, 1112, 2.8):
        q = A(19580+x, 16393+y)
        if (y-996) % 22 > 15.5 or not innen(q+A(7, 1.5), STA) or not innen(q-A(6, 1), STA) or rc.random() < .1: continue
        r = re_(q, O_, 12.2, 2.44); wer(r) or CO[int(rc.integers(5))].append(r)
for x in np.arange(1290, 1478, 13.4):
    for y in np.arange(1604, 1738, 2.8):
        q = A(19580+x, 16393+y)
        if (y-1604) % 30 < 12 and rc.random() < .5 and innen(q+A(7, 0), Q((640, 800), (700, 800), (742, 818), (746, 872), (640, 872))) and frei(re_(q, O_, 12.4, 3)): CO[int(rc.integers(5))].append(re_(q, O_, 12.2, 2.44))
for f_, l_ in zip(BUNT, CO): sam(l_, f'fill="{f_}" stroke="{KON}" stroke-width=".25"', "Container 12,2 x 2,44 m")
SPUR, LKW, PKW = [], [], []
for i, y in enumerate(np.arange(490, 566, 3.6)):
    a, b = Q((764, y))[0], Q((884, y))[0]; SPUR.append([a+A(0, 3.6), b+A(0, 3.6)])
    for x in np.arange(6, 225, 19. if i < 9 else 6.4):
        if rc.random() < .62: (LKW if i < 9 else PKW).append(re_(a+A(x+4, 0), O_, 16.5 if i < 9 else 4.6, 2.5 if i < 9 else 1.9))
def park(p0, u, n, reihen, voll=.6, art=PKW, l=4.7, b=1.9, t=2.6, r=11.):
    u = ein(A(*u)); q0 = Q(p0)[0]
    for j in range(reihen):
        for i in range(n):
            if rc.random() < voll: h = re_(q0+u*i*t+quer(u)*j*r, quer(u), l, b); frei(h) and art.append(h)
park((184, 889), (1, .02), 48, 2, .7); park((186, 834), (1, 0), 48, 3, .5); park((616, 334), (1, 0), 78, 6, .5); BUS = []; park((618, 314), (1, 0), 32, 1, .5, BUS, 12, 2.6, 6.2); park((-222, 887.5), (1, 0), 22, 1, .6, BUS, 12, 2.6, 5.0)
park((196, 765), (1, 0), 12, 2, .6, LKW, 16.5, 2.5, 4.2, 30); park((84, 772), (1, 0), 12, 2, .5, LKW, 16.5, 2.5, 4.2, 30); park((470, 526), (1, 0), 20, 2, .6, LKW, 9, 2.5, 4.4, 20); park((495, 440), (1, 0), 30, 1, .6); park((604, 456), (1, 0), 0, 0); park((548, 806), (1, -.4), 24, 1, .6); park((770, 455), (1, 0), 40, 2, .5); park((488, 957), (.5, 1), 0, 0)
sam(SPUR, 'fill="none" stroke="#f4f1ea" stroke-width=".4"', "Fahrspuren der Vorstaufläche", False)
sam([re_(h.mean(0)-(h[0]-h[1])*.06, ein(h[0]-h[1]), np.hypot(*(h[0]-h[1]))*.82, 2.5) for h in LKW], f'fill="#e8e2cf" stroke="{KON}" stroke-width=".25"', "Lastzüge"); sam([re_(h.mean(0)+(h[0]-h[1])*.43, ein(h[0]-h[1]), 2.1, 2.4) for h in LKW], f'fill="{P["rot"]}" stroke="{KON}" stroke-width=".2"', "Zugmaschinen")
for i, f_ in enumerate(("#6f7a80", "#a8443a", "#d9d4c6", "#3f5f7a")): sam(PKW[i::4], f'fill="{f_}" stroke="{KON}" stroke-width=".15"', "Pkw")
sam(BUS, f'fill="#c98a2a" stroke="{KON}" stroke-width=".3"', "Busse")
# --- Gebäude ---
F = dict(klinker=("#a8664c", "#9c5d45", "#b07056"), halle=("#8f979a", "#868f93", "#99a0a2"), glas=("#b9cdd4",), werft=("#6f8794",), backstein=("#9c4f38",), heim=("#b58a5c",), zeile=("#c6a878", "#bd9f70"), haus=("#b9ab8f", "#ab9d82", "#a8664c"), gewerbe=("#a9a28f", "#9aa39c", "#b3a78c"), markt=("#c39a4a",))
AR = dict(zeile="Zeilenbau, 60er/70er Jahre", haus="Haus für Lotsen und Betriebsleitung")
gruppe(f'stroke="{KON}" stroke-width=".5"')
for i, e in enumerate(HAEUSER):
    nm = (f'{e["kn"]} ' if e.get("kn") else "")+AR.get(e["art"], "Gebäude")+(f', {e["name"]}' if "name" in e else ""); w(f'<!-- {nm}, {e["str"]} {e["nr"]} --><path d="{pf(e["haus"])}" fill="{F[e["art"]][i*7 % len(F[e["art"]])]}"/>')
    for h in e.get("fluegel", ()): w(f'<path d="{pf(h)}" fill="{F["heim"][0]}"/>')
ende()
def firste(e):
    l, b = np.hypot(*(e["haus"][0]-e["haus"][1])), np.hypot(*(e["haus"][0]-e["haus"][3])); u, m = e["u"], e["mitte"]
    if e["art"] in ("halle", "werft", "gewerbe", "markt"): return [[m+u*x-quer(u)*b/2, m+u*x+quer(u)*b/2] for x in np.arange(-l/2+8, l/2-3, 8.)]
    if e["art"] in ("glas", "heim"): return [[m-u*(l/2-3)+quer(u)*v*(b/2-3), m+u*(l/2-3)+quer(u)*v*(b/2-3)] for v in (-1, 1)]
    return [[m-u*l/2, m+u*l/2]]
sam([z for e in HAEUSER for z in firste(e)], 'fill="none" stroke="#3f3a34" stroke-opacity=".55" stroke-width=".4"', "Dachfirste, Hallenbinder und Attiken", False)
# --- Silos, Werk, Umspann ---
for i in range(8):
    for j in range(2): c = Q((866+i*8.6+j*1, 700+j*9.5))[0]; kreis(c, 7.4, "#d6d0bf", "K-22 Silo" if not i+j else "", f' stroke="{KON}" stroke-width=".7"'); kreis(c, 2.2, "#a9a596")
zug([Q((862, 715.5))[0], Q((938, 715.5))[0], Q((952, 716))[0]], "#7a766a", 3, "K-22 Förderband zum Schüttgutliegeplatz")
for q, r in (((-318, 835), 17), ((-292, 835), 17), ((-266, 835), 17), ((-318, 862), 12), ((-298, 862), 12)): c = Q(q)[0]; kreis(c, r, "#c9c5ba", "R-37 Rundbecken des Klärwerks", f' stroke="{KON}" stroke-width=".8"'); kreis(c, r-2, "#7f9a8c"); zug([c-A(r-2, 0), c+A(r-2, 0)], KON, .8)
kreis(Q((-115, 740))[0], 12, "#c9c5ba", "R-37 Hochbehälter", f' stroke="{KON}" stroke-width="1"'); fl(Q((-270, 722), (-212, 722), (-212, 742), (-270, 742)), "#d2cdbf", "R-37 Freiluftschaltanlage", KON, .8); [zug([Q((x, 723))[0], Q((x, 741))[0]], "#4c4a44", .8) for x in range(-266, -212, 7)]; [kreis(Q((x, y))[0], 1.6, "#4c4a44") for x in range(-266, -212, 7) for y in (727, 732, 737)]
# --- Kräne ---
def kran(c, r, spur, aus): n = quer(r); [zug([c+r*x-n*spur/2, c+r*x+n*spur/2], P["rot"], 1.8) for x in (-7, 7)]; [zug([c-r*7+n*y, c+r*7+n*y], P["rot"], 1.6) for y in (-spur/2, spur/2)]; zug([c+n*spur/2, c-n*aus], P["rot"], 3, "Kran")
for x in (785, 825, 862): kran(Q((x, 371))[0], O_, 24, 52)
for x in (800, 845, 900): kran(Q((x, 764.5))[0], -O_, 18, 44)
for y, x0, x1 in ((365, 752, 880), (377, 752, 880), (760, 778, 950), (769, 778, 950)): zug(Q((x0, y), (x1, y)), "#4c4a44", .7, "Kranbahn")
yk = Q((575, 639))[0]; ku = quer(YU); [zug([yk+YU*v-ku*16, yk+YU*v+ku*34], P["rot"], 1.8, "Portalkran am Güterbahnhof") for v in (-4, 4)]
wk = Q((520, 262))[0]; wu = ein(A(1, -.455)); [zug([wk+wu*v, wk+wu*v-quer(wu)*32], P["rot"], 2, "K-21 Kranbahn") for v in (-70, -8, 8)]; zug([wk-wu*105-quer(wu)*-4, wk+wu*70+quer(wu)*4], "#4c4a44", .9)
WAG = [re_(bei(g, s)[0], bei(g, s)[1], 13.6, 2.9) for g in (HG, *GL) for s in np.arange(lang(g)-330, lang(g)-12, 15.) if rc.random() < .7]; sam(WAG, f'fill="#7a5a44" stroke="{KON}" stroke-width=".3"', "Güterwagen")
TRI = [re_(bei(BSG, 150+i*27)[0], bei(BSG, 150+i*27)[1], 26, 2.9) for i in range(4)]; sam(TRI, f'fill="#c23b2c" stroke="{KON}" stroke-width=".4"', "RE 1 am Bahnsteig")
# --- Bolzplatz, Bäume ---
BZ = Q((715, 912))[0]; fl(re_(BZ, S_, 44, 26), "#8a8d88", "Bolzplatz, asphaltiert", P["papier"], .8); zug([BZ-A(13, 0), BZ+A(13, 0)], P["papier"], .5); [zug([BZ+A(-3, v), BZ+A(3, v)], KON, 1.2, "Tor aus Rohr") for v in (-21.5, 21.5)]
BAUM = []
for _ in range(900):
    q = Q((rf.uniform(330, 910), rf.uniform(380, 1048)))[0]; r = rf.uniform(2, 4.2)
    if any(innen(q, p) for p in (Q((340, 500), (424, 492), (428, 690), (405, 745), (338, 610)), Q((515, 958), (718, 958), (718, 984), (590, 1040), (566, 1030)), Q((484, 908), (700, 896), (700, 940), (490, 940)), Q((772, 906), (900, 896), (904, 916), (772, 938)))) and frei(re_(q, O_, r*2+1, r*2+1)): BAUM.append((q, r)); belege(re_(q, O_, 7, 7), "baum")
gruppe(f'fill="{P["gruen"]}" fill-opacity=".72"'); w("<!-- Bäume, nach 1962 gepflanzt -->"); [w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}"/>') for q, r in BAUM]; ende()
# --- Licht ---
MAST = []
for n, v in S.items():
    if n in ("Reetumer Straße",): continue
    for p in v["ast"]:
        for i, s in enumerate(np.arange(16, lang(p)-4, 42.)): c, u = bei(p, s); MAST.append(re_(c+quer(u)*(v["hb"]-.6)*(1 if i % 2 else -1), u, 1, 1))
sam(MAST, f'fill="{P["schwarz"]}"', "Mastaufsatzstrahler auf Stahlmasten")
for q in ((757, 390), (878, 390), (757, 570), (886, 482), (646, 492), (746, 562), (640, 798), (780, 747), (950, 747), (614, 262), (746, 262), (560, 565), (470, 700), (640, 540)): c = Q(q)[0]; kreis(c, 2.2, "#ffe07a", "Flutlichtmast", f' stroke="{KON}" stroke-width=".7"')
# --- Schiffe ---
def schiff(c, u, l, b, f, n, aufb=(.1, .55), stumpf=False):
    u = ein(A(*u)); m = quer(u); c = A(*c); h = np.array([c-u*l/2-m*b*.44, c+u*l*(.3 if not stumpf else .42)-m*b/2, c+u*l*.43-m*b*.28, c+u*l/2, c+u*l*.43+m*b*.28, c+u*l*(.3 if not stumpf else .42)+m*b/2, c-u*l/2+m*b*.44])
    fl(h, f, n, KON, .8); a, e = aufb; fl(re_(c+u*l*((a+e)/2-.5), u, l*(e-a), b*.72), P["papier"], "", KON, .5); [zug([c+u*l*(x-.5)-m*b*.3, c+u*l*(x-.5)+m*b*.3], "#8d8778", .5) for x in np.arange(a+.05, e, .06)]
kd = ein(Q((864.5, 200))[0]-Q((576.4, 226))[0]); schiff(Q((672, 217.4))[0]-quer(kd)*22, kd, 290, 34, "#f4f1ea", "Kreuzfahrtschiff am Liegeplatz, 290 m", (.06, .86)); schiff(Q((826, 203.5))[0]-quer(kd)*11, kd, 86, 13.4, "#2f5f8a", "Einsatzschiff BP 85 Itzehoe, 86 x 13,4 m", (.25, .7)); schiff(Q((864, 296))[0], (1, 0), 22.9, 5.2, "#2f5f8a", "Kontrollboot der Bundespolizei", (.3, .7))
pu = ein(Q((998, 407))[0]-Q((888, 415))[0]); schiff(Q((962, 409.6))[0]-quer(pu)*15, pu, 160.3, 27.1, "#2f6b9e", "Autofähre Kattegat, 160,33 x 27,1 m", (.12, .84))
schiff(Q((818, 353.5))[0], (-1, 0), 150, 23, "#7a3b30", "Containerfrachter im Nordbecken", (.04, .17)); schiff(Q((858, 782))[0], (-1, 0), 120, 17, "#4a5a4e", "Frachter im Südbecken", (.04, .2)); schiff(Q((852, 856))[0], (1, 0), 43.5, 9.8, P["rot"], "Löschboot LB 40, 43,5 x 9,8 m", (.3, .66)); LBP = Q((800, 861), (895, 861), (895, 873), (800, 873)); fl(LBP, "none", "Liegeplatz LB 40", P["rot"], 1.2)
ys = ein(Q((994.5, 939))[0]-Q((883.5, 377))[0]); schiff(Q((952.5, 715))[0]-quer(ys)*13, ys, 105, 16, "#6b6a5c", "Schüttgutfrachter am Silokai", (.04, .18))
bu = ein(Q((1000, 500))[0]-Q((905, 520))[0]); schiff(Q((968, 506.7))[0]-quer(bu)*5.5, bu, 35.5, 7, "#f4f1ea", "Personenfähre Bakenoog I, 35,5 x 7 m", (.2, .75))
schiff(Q((522, 234))[0], (1, -.455), 110, 16, "#8a6a4a", "Schiff in der Werft", (.05, .2)); zug([Q((470, 285))[0], Q((456, 262))[0]], KON, 5); zug([Q((470, 285))[0], Q((456, 262))[0]], "#a9a596", 4, "K-21 Werftsteg")
FAN = lambda p, t: zug(p, "#e6f0f7", 3, t, ' stroke-dasharray="22 16" stroke-opacity=".8"')
FAN(np.vstack([Q((1034, 622))[0], A((21800, 17640), (21960, 17200), (22200, 16600))]), "Autofähre nach Sandhörn"); FAN(np.vstack([Q((1006, 508))[0], A((21720, 17200), (21560, 16700), (21300, 16280))]), "Personenfähre nach Bakendorp"); FAN(np.vstack([Q((1016, 402))[0], A((21820, 16950), (21960, 16280))]), "Skandinavienfähren")
# --- Hausnummern ---
HNR = []; gruppe(f'font-size="6" text-anchor="middle" fill="{P["schwarz"]}"'); w("<!-- Hausnummern -->")
for e in HAEUSER:
    c = e["mitte"]; HNR.append([round(float(c[0])), round(float(c[1])), e["nr"], e["str"]]); g = 4 if e["art"] in ("haus", "zeile") else 6; t = abs((e["haus"]-c)@S_).max()
    q = c+A(0, 1.4) if e["art"] in ("haus", "zeile") or t < 10 else c+A(0, 9)
    w(f'<text x="{q[0]:.1f}" y="{q[1]:.1f}"'+(' font-size="4"' if g == 4 else "")+f'>{e["nr"]}</text>')
ende()
# ============================================================ Haltestellen ============================================================
REG = ["Regiobus Reetum–Bakendorp", "Regiobus Nesborg–Bakendorp"]
HALT = {"Gewerbegebiet": (RS(200, 912), "Reetumer Straße, vor dem Supermarkt", REG, []), "Güterbahnhof": (FS(440, 890), "Fährstraße, hinter dem Tor, am Zugang zum Bahnsteig", REG, ["RE 1"]), "Wohnheime": (FS(560, 845), "Fährstraße, am Weg zur Heimstraße", REG, []),
        "Fähranleger": (auf_("Inselkai", 0, (870, 573)), "Inselkai, vor dem Fähranleger Bakendorp", REG, ["Personenfähre nach Bakendorp", "Skandinavienfähren"]), "Fähranleger Sandhörn": (FS(915, 648), "Fährstraße, am Ende der B 1", REG, ["Autofähre nach Sandhörn"])}
for n, (q, l_, *_) in HALT.items(): kreis(q, 7, P["papier"], f"Haltestelle Norderhavn, {n}", f' stroke="{P["rot"]}" stroke-width="2.2"'); txt(q+A(0, 3), "H", 8.4, farbe=P["rot"], fett=True, halo=False)
# --- Beschriftung ---
wi = lambda u: (lambda a: a-180 if a > 90 else a+180 if a <= -90 else a)(float(np.degrees(np.arctan2(u[1], u[0]))))
for n, v in S.items():
    g = 12 if v["hb"] > 5 else 10
    for p in v["ast"]:
        L = lang(p); k = max(1, int(L//420))
        for j in range(k):
            if L < len(n)*g*.6: continue
            s = L*(j+.5)/k; q, u = bei(p, s)
            for ds in (0, 30, -30, 55, -55, 80, -80, 110, -110):
                if 10+len(n)*g*.27 < s+ds < L-10-len(n)*g*.27 and min(np.hypot(*(bei(p, s+ds)[0]-h[0])) for h in HALT.values()) > len(n)*g*.28+14 and abs(wi(bei(p, s+ds+20)[1])-wi(bei(p, s+ds-20)[1])) < 14: q, u = bei(p, s+ds); break
            if not (VB[0]+60 < q[0] < VB[0]+VB[2]-60 and VB[1]+30 < q[1] < VB[1]+VB[3]-30): continue
            a_ = wi(u); r_ = np.radians(a_); txt(q+A(-np.sin(r_), np.cos(r_))*g*.32, n, g, a_, kursiv=True)
txt(bei(S["Reetumer Straße"]["ast"][0], 900)[0]+A(0, -10), "B 1", 13, fett=True)
for n, (q, *_) in HALT.items(): txt(q+A(11, 16 if n in ("Güterbahnhof", "Wohnheime", "Gewerbegebiet") else -7), n, 10, farbe=P["rot"], fett=True, anker="start")
for e in HAEUSER:
    if "name" not in e: continue
    kurz = e["name"].replace("Löschbootwache LB 40", "Löschbootwache").replace(" Norderhavn", "").replace("Abfertigung Fähranleger Sandhörn", "Abfertigung").replace("Wartehalle Fähranleger Bakendorp", "Wartehalle").replace("Möblierte Wohnungen, ", "Möbl. Wohnungen, ").replace("Bundespolizei, ", "").replace("Reifen- und Landmaschinenwerkstatt", "Reifen, Landmaschinen").replace("Schreinerei für Schiffsausbau", "Schiffsausbau").replace("Hafenwerkstätten, Halle", "Werkstatt").replace(" des Löschboots", "").replace(" am Südbecken", "").replace(" der Hafengesellschaft", " Hafenges.").replace(", Hafenmeister", "").replace(", Lotsin", "").replace(" Reetum/", " Reetum/").replace("Betriebshof, ", "").replace("Busdepot, ", "")
    b_ = np.ptp(e["haus"], axis=0); g = 7 if e["art"] not in ("haus",) else 4.4; t = b_[1]/2; hoch = b_[1] > 24 and b_[0] > len(kurz)*g*.5
    txt(e["mitte"]+(A(0, 0) if hoch else A(0, -t-2.5)), kurz, g, fett=True)
for q, s, g in (((668, 246), "Kreuzfahrtkai", 14), ((820, 318), "Nordbecken", 26), ((880, 822), "Südbecken", 26), ((490, 236), "Werftbecken", 14), ((696, 530), "Stapelfläche", 13), ((824, 527), "Vorstaufläche Skandinavien", 13), ((903, 690), "Silos", 11), ((570, 612), "Güterbahnhof", 15), ((692, 846), "Freilager", 11), ((715, 931), "Bolzplatz", 6), ((575, 541), "Betriebshof", 10), ((150, 690), "", 12), ((848, 868), "Liegeplatz LB 40", 8), ((668, 345), "Busse und Pkw", 9)): s and txt(Q(q)[0], s, g, fett=True)
for q, s, g, a_ in (((950, 426), "Skandinavien 1", 12, -4), ((956, 474), "Skandinavien 2", 12, -4), ((957, 527), "Bakendorp", 12, -12), ((983, 637), "Sandhörn", 12, -12), ((1100, 566), "Sundbrücke, Bahn nach Sandhörn und Nesborg", 13, -4), ((40, 1132), "Hauptstrecke Nordost", 14, -32), ((455, 836), "Bahnsteig", 7, wi(bfu)), ((1130, 800), "Westersund", 60, 80), ((430, 100), "Dünen", 26, -30), ((60, 300), "Marsch", 40, 0), ((180, 1330), "Marsch", 40, 0), ((520, 740), "Drehteil", 0, 0)): g and txt(Q(q)[0], s, g, a_, "#e6f0f7" if s == "Westersund" else None, kursiv=True, halo=s != "Westersund")
txt(Q((150, 655))[0], "Gewerbegebiet", 30, fett=True); txt(Q((-215, 700))[0], "Versorgungsanlagen der Stadt Reetum", 17, fett=True); txt(Q((830, 975))[0], "Unterkünfte", 24, fett=True); txt(Q((378, 640))[0], "Lotsenhäuser", 15, 80, fett=True); txt(TOR+A(-14, 34), "Tor", 14, fett=True, anker="end")
txt(A(18850, 16380), "Norderhavn", 84, fett=True, anker="start", halo=True); txt(A(18855, 16430), "Hafen, kein Ort · 2.500 Menschen mit Wohnsitz · 1.390 × 1.760 m", 28, anker="start")
ende()
# --- Leiste ---
y0 = VB[1]+VB[3]; w(f'<rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="{LEI}" fill="{P["papier"]}" stroke="{KON}" stroke-width="3"/>')
for k, (f, t) in enumerate((("#a8664c", "Betriebsgebäude, Klinker"), ("#8f979a", "Halle"), ("#6f8794", "Werft"), ("#b9cdd4", "Terminal"), ("#b58a5c", "Wohnheim"), ("#c6a878", "Zeilenbau"), ("#a9a28f", "Gewerbe"), (SW, "Schwerlastpflaster"), ("#f0b45a", "Bundesstraße B 1"), ("#ffe07a", "Flutlichtmast"), (P["rot"], "Kran"), ("#b5ada0", "Bahn"))):
    x, y = VB[0]+40+(k//3)*470, y0+34+(k % 3)*60; w(f'<rect x="{x}" y="{y}" width="50" height="27" fill="{f}" stroke="{KON}" stroke-width="1.5"/>'); txt(A(x+62, y+22), t, 26, anker="start", halo=False)
x, y = VB[0]+2050, y0+105
for k in range(5): w(f'<rect x="{x+k*180}" y="{y}" width="180" height="18" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="1.5"/>')
txt(A(x, y-12), "0", 26, halo=False); txt(A(x+900, y-12), "900 m", 26, halo=False); x = VB[0]+3180
fl(A((x, y0+40), (x+25, y0+130), (x, y0+112), (x-25, y0+130)), P["schwarz"], "Nordpfeil"); txt(A(x, y0+176), "N", 40, fett=True, halo=False)
w("</svg>")

# ============================================================ Register ============================================================
ORTN = "Norderhavn"; S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}
RN2 = lambda n: f"{n} ({ORTN})" if n in S_ALT else n
ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
for n, v in S.items(): K.reg["strassen"][RN2(n)] = dict(ort=ORTN, quelle="skript", art=v["art"], breite=v["fb"], verlauf=[ru_(p) for p in v["ast"]])
K.reg["wege"] = K.reg.get("wege", [])+[ru_(BSZ)]
K.reg["hausnummern"] += [[x, y, n, RN2(s)] for x, y, n, s in HNR]
K.reg["oeffentlich"] += [dict(name=e["name"], nummer=e.get("kn", ""), adresse=f'{RN2(e["str"])} {e["nr"]}', x=round(float(e["mitte"][0])), y=round(float(e["mitte"][1])), ort=ORTN) for e in HAEUSER if "name" in e]
K.reg["beschriftungen"] += [[round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["name"]] for e in HAEUSER if "name" in e]
K.hal["haltestellen"] += [dict(ort=ORTN, name=n, lage=l_, x=round(float(q[0])), y=round(float(q[1])), linien=li, umstieg=um) for n, (q, l_, li, um) in HALT.items()]
K.hal["linienwege"].update({f"{ORTN}, Regiobusse": list(HALT)})
for n_, x in (("Gesamtkarte_Norderhavn.svg", "\n".join(out)), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    from collections import Counter
    print(len(HAEUSER), Counter(e["art"] for e in HAEUSER), "doppelte Straßennamen", [n for n in S if n in S_ALT]); print("\n".join(MELD)); print("Übergänge", [(n, c[0].round()) for n, c in UEB])
    for n, v in S.items(): print(f'  {n}: {sum(lang(p) for p in v["ast"]):.0f} m, {sum(1 for e in HAEUSER if e["str"] == n)} Gebäude')
    for e in HAEUSER:
        if "name" in e: print(f'  {e.get("kn", "")} {e["name"]}: {e["str"]} {e["nr"]}')
