#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 8: Holtum, Streusiedlung im Großen Buchenwald, freigegeben am 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 bis 7 (Langby, Reetum, Nesborg, Frederikskoog, Sandhörn, Norderhavn, Bakenoog); diese bleiben unverändert und laufen zuerst.
Wege, Ortsgrenze, Hofstellen und Hausplätze stammen aus Holtum_Ortsplan (Einheit / 0,12215 + 7480 / 37409), Landstraßen und Höhenlinien aus der Landschaftskarte (Einheit / 0,02117).
Der Ortsplan zeichnet die Gebäude vergrößert; jeder Hausplatz ist hier eine kleine Gruppe auf einer Lichtung.
Eigener fester Zufallsstartwert (1937), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Holtum.py [Zielordner]
schreibt Gesamtkarte_Holtum.svg und ergänzt Strassenregister.json und Haltestellen.json um Holtum.
"""
import contextlib, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_HOLTUM"): import Gesamtkarte_Bakenoog                       # lädt alle vorigen Orte, schreibt in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, innen, abst, lage
out = K.out; out.clear()
rng = np.random.default_rng(1937)

# ======================================================== Grundlagen aus dem Ortsplan ========================================================
VB = (8800, 38050, 5600, 7650); LEI = 520
O_, S_ = A(1, 0), A(0, 1)
Q = lambda *p: np.array(p, float)/.12215+A(7480, 37409)         # Ortsplan-Einheit -> Meter
q1 = lambda x, y: Q((x, y))[0]
def weich(p, n=2, zu=False):                                    # Eckenschnitt, Lage bleibt
    p = np.array(p, float)
    for _ in range(n):
        if zu: p = np.vstack([np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p, np.roll(p, -1, 0))])
        else: p = np.vstack([p[:1]]+[np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p[:-1], p[1:])]+[p[-1:]])
    return p
GRENZE = Q((753.8, 127.3), (678.8, 138.8), (569.2, 265.8), (557.7, 421.5), (528.8, 461.9), (425, 473.5), (292.3, 456.2), (228.8, 473.5), (205.8, 502.3), (205.8, 542.7), (246.2, 583.1), (448.1, 623.5), (471.2, 646.5), (471.2, 715.8), (401.9, 848.5),
           (401.9, 883.1), (436.5, 929.2), (488.5, 940.8), (546.2, 900.4), (586.5, 894.6), (701.9, 992.7), (736.5, 986.9), (771.2, 935), (748.1, 692.7), (782.7, 617.7), (788.5, 548.5), (753.8, 456.2), (753.8, 392.7), (794.2, 179.2))
SW = weich(Q((701.9, 929.2), (705.7, 902.8), (708.6, 876.2), (714.5, 849.8), (716.6, 823.3), (720.6, 796.8), (726.1, 770.4), (729.3, 743.9), (714.2, 716.8), (721.2, 690.4), (732.3, 664.2), (718.1, 637.1), (708, 610.1), (699.9, 583.2), (696.9, 556.5),
           (702.1, 530.1), (713, 503.8), (691, 476.4), (707.2, 450.4), (702.7, 423.6), (721.1, 397.7), (709.7, 370.6), (704.3, 343.8), (708.1, 317.4), (724.1, 291.3), (724.3, 264.7), (722.4, 238), (724.3, 211.5), (727.9, 185)))
def auf_(p, x, y): return bei(p, lage(p, q1(x, y)))[0]            # Einmündung genau auf die Achse legen
MIT, NOR, SUD = auf_(SW, 727.2, 761.6), auf_(SW, 708.1, 317.4), auf_(SW, 704.4, 911.6); sM = lage(SW, MIT)
SN = np.vstack([[MIT], [p for i, p in enumerate(SW) if lage(SW, p) > sM+4]]); SS = np.vstack([[MIT], [p for p in SW[::-1] if lage(SW, p) < sM-4]])
S = {}
AS = ("Hauptweg, einspurig asphaltiert, mit Ausweichen", 2.0, 3.6); AW = ("Sandweg, 1978 befestigt", 1.7, 3.0); SA = ("Sandweg", 1.6, 2.8)
def st(name, art, *aeste): S[name] = dict(name=name, art=art[0], hb=art[1], fb=art[2], ast=[np.array(a, float) for a in aeste])
st("Sandweg", AS, SN, SS)
SUE = weich(np.vstack([[SUD], Q((678.8, 901.4), (652.4, 897.4), (627, 885.5), (599.9, 886.8), (573, 886.1), (543.4, 904.9), (517.3, 898.5), (466, 879))]))
st("Norderweg", SA, weich(np.vstack([[NOR], Q((689.7, 290), (651.4, 306.6), (631.5, 282.5))])))
st("Mittelweg", SA, weich(np.vstack([[MIT], Q((704.7, 747.1), (682.7, 731.6), (659.9, 717.8), (638.6, 700.8), (615.5, 687.7), (563.3, 675.9), (523, 703.3), (515.6, 653.5), (488.6, 649.6), (479.4, 648.8))])))
st("Koppelweg", SA, weich(np.vstack([[auf_(SW, 721.8, 809.2)], Q((688, 807.9), (658.3, 814.5), (653.6, 868.9), (615.8, 860)), [auf_(SUE, 598.5, 890.4)]])))
st("Köhlerweg", SA, weich(np.vstack([[auf_(SUE, 665.6, 899.4)], Q((638.8, 885.8), (612.2, 868.9), (584.7, 861.8), (554.3, 885.1)), [auf_(SUE, 546, 903)]])))
st("Süderweg", SA, SUE)
st("Westerweg", AW, weich(Q((466, 879), (453.1, 855.4), (437.6, 833.2), (430.8, 806.2), (426.2, 778), (412.1, 755), (404.6, 728.4), (363.8, 720.2), (349.6, 697.2), (336.5, 673.7), (334.6, 644), (312, 625.7), (300.1, 601.5), (291, 575.8), (280.5, 550.9), (271, 525.4))))
# zwei alte Waldwege neben dem Sandweg, im Ortsplan mehrfach gekreuzt; ohne Namen und ohne Häuser
ALTW = [weich(Q((719, 822.5), (724.6, 795.8), (728.9, 769), (724, 742.2), (713.3, 715.4), (728, 688.7), (716.7, 661.8), (699.5, 634.9), (714.4, 608.2), (674.8, 581.2), (705.3, 554.6), (687.8, 527.7), (683.6, 500.9), (686.3, 474.1), (709.2, 447.5), (692.4, 420.6), (706.3, 394), (715.1, 367.2), (705.5, 340.4), (710.4, 313.6))),
        weich(Q((724.1, 286.9), (710.2, 312.6), (698, 338.6), (698.6, 366.3), (714.3, 396.2), (716.5, 424.1), (701, 449.6), (717.8, 479.6), (703.1, 505.2), (690, 531.1)))]
LST = [A((12820, 36990), (13141, 37992), tuple(SW[-1])), A((11115, 38470), (11842, 38895), tuple(S["Norderweg"]["ast"][0][-1])), A((8814, 43699), (9230, 42778), tuple(S["Westerweg"]["ast"][0][-1]), (9542, 40576), (9499, 39712)),
       A((9806, 46240), (10453, 45347), tuple(SUE[-1])), A((8814, 43699), (9513, 44681), (10453, 45347)), A((9920, 46292+2600), tuple(SW[0]))]
LST[-1] = np.vstack([[SW[0]], [SW[0]+ein(A(11900, 46700)-SW[0])*2200]])
HOEHE = [A((8521, 37034), (8824, 37175), (9310, 37364), (9636, 37473), (10109, 37596), (10817, 37704), (11573, 37794), (12140, 37827), (13274, 37822), (13651, 37855), (14218, 37988), (14880, 38196), (15352, 38290)),
         A((8030, 38375), (8531, 39017), (8800, 39301), (9069, 39485), (9353, 39594), (10156, 39802), (11479, 40033), (11998, 40085), (13368, 40132), (13840, 40198), (14927, 40430), (15399, 40496)),
         A((8007, 39773), (8314, 40874), (8408, 41072), (8550, 41228), (8715, 41332), (9211, 41545), (10014, 41861), (10864, 42163), (11148, 42305), (11313, 42419), (11582, 42702), (12140, 43410), (12234, 43599), (12518, 44454), (12617, 44639), (12692, 44733), (12848, 44851), (13037, 44946), (13547, 45158), (13925, 45347), (14360, 45621), (14596, 45796))]
# Hausplätze und Hofstellen des Ortsplans
HAUSPL = Q((721.6, 895.6), (729.4, 851), (704.7, 694.4), (734, 635.2), (731, 308.5), (739.1, 282.6), (737.4, 239.1), (707.4, 236.9), (494.8, 906), (505.5, 878), (662.5, 914.2), (668.7, 884.8), (661.2, 318.6), (668.5, 282.8), (449, 818), (688.7, 754.3), (650, 690.8), (634.2, 716.3), (577.4, 694.4), (551.5, 665.8), (505.7, 688.9),
           (596.3, 849.3), (687.4, 635), (715.7, 543.1), (670.8, 515.7), (677.8, 461), (670.7, 845), (683.8, 360.7))
HOFPL = Q((268.4, 565.8), (649.9, 731.4), (607, 668.4), (597.7, 701), (584.5, 663.2), (728.7, 869.6), (744.4, 778.8), (667.9, 489.1), (679.3, 408.9), (728.4, 353.8), (639, 844))
# ---------------------------------------------------------------- Belegung ----------------------------------------------------------------
RAST, FL, Z = {}, [], 40.
def bb(p): x = [a for a, _ in p]; y = [b for _, b in p]; return min(x), min(y), max(x), max(y)
def zellen(b): return ((i, j) for i in range(int(b[0]//Z), int(b[2]//Z)+1) for j in range(int(b[1]//Z), int(b[3]//Z)+1))
def tup(p): return [(float(a), float(b)) for a, b in p]
def belege(p):
    p = tup(p); b = bb(p); FL.append((p, b)); k = len(FL)-1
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
    return all(b[2] <= FL[k][1][0] or FL[k][1][2] <= b[0] or b[3] <= FL[k][1][1] or FL[k][1][3] <= b[1] or trennt(p, FL[k][0]) for k in g)
def band(p, b):
    for x, y in zip(p[:-1], p[1:]):
        L = np.hypot(*(y-x))
        if L > .5: belege(re_((x+y)/2, (y-x)/L, L+.6, b))
for n, v in S.items():
    for p in v["ast"]: band(p, 2*v["hb"]+3)
for p in ALTW: band(p, 5)
for p in LST: band(p, 9)
WEND = SUD+A(-1, 0)*0                                           # Buswendeplatz an der Einmündung des Süderwegs
# ======================================================== Häuser ========================================================
HAEUSER, HOF, REIHE, NEBEN, LICHT, WEIDE, ZUF, HOFR = [], [], {}, [], [], [], [], []
ru = lambda c, r, k=.18, n=14: weich([c+A(np.cos(t), np.sin(t))*r*rng.uniform(1-k, 1+k) for t in np.linspace(0, 2*np.pi, n+1)[:-1]], 2, True)
def setze(sn, ast, seite, s, h, art, u, n, **k):
    e = dict(str=sn, ast=ast, seite=seite, s=float(s), haus=h, mitte=h.mean(0), art=art, u=u, n=n, **k); HAEUSER.append(e); REIHE.setdefault((sn, ast, seite), []).append(e); belege(h); return e
def platz(q, nur=None):                                          # nächster Weg: Name, Ast, Weglänge, Seite
    n, a = min(((n, i) for n, v in S.items() if nur in (None, n) for i in range(len(v["ast"]))), key=lambda t: abst(q, S[t[0]]["ast"][t[1]])); p = S[n]["ast"][a]; s = lage(p, q); c, u = bei(p, s); return n, a, s, (1 if (q-c)@quer(u) > 0 else -1)
def lage_haus(n, a, s, seite, vor, br, ti, dreh=0.):
    c, u = bei(S[n]["ast"][a], s); nn = quer(u)*seite; hc = c+nn*(S[n]["hb"]+vor+ti/2); t = np.radians(dreh); u_ = A(u[0]*np.cos(t)-u[1]*np.sin(t), u[0]*np.sin(t)+u[1]*np.cos(t)); return c, u_, quer(u_)*seite, hc, re_(hc, u_, br, ti)
def zufahrt(c, e): ZUF.append(np.array([c, (c+e["mitte"])/2+e["u"]*rng.uniform(-3, 3), e["mitte"]-e["n"]*4]))
def haus(n, a, s, seite, vor, art="haus", **k):
    br, ti = rng.uniform(13, 18), rng.uniform(8.2, 9.8); c, u, nn, hc, h = lage_haus(n, a, s, seite, vor, br, ti, rng.uniform(-14, 14))
    if not frei(re_(hc+nn*17, u, max(br+8, 30), ti+42)): return None
    e = setze(n, a, seite, s, h, art, u, nn, **k); zufahrt(c, e); LICHT.append(ru(hc+nn*16, rng.uniform(42, 56))); HOF.append(e); return e
def hof(n, a, s, seite, vor, weiden=2, **k):                     # Wohnhaus, Scheune und Stall im rechten Winkel um den Hofplatz
    c, u, nn, hc, h = lage_haus(n, a, s, seite, vor, 20, 10.5, rng.uniform(-8, 8)); k_ = rng.choice([-1, 1]); e = setze(n, a, seite, s, h, "hof", u, nn, **k); zufahrt(c, e)
    pc = hc+nn*21; HOFR.append(re_(pc, u, 40, 30)); sch = re_(hc+nn*24+u*k_*24, nn, 28, 13); stl = re_(hc+nn*44-u*k_*3, u, 24, 10); NEBEN.extend([(sch, "Scheune", n, e), (stl, "Stall", n, e)]); [belege(x) for x in (sch, stl, HOFR[-1])]
    LICHT.append(ru(hc+nn*30, 78)); HOF.append(e)
    if "Emcke" in k.get("name", ""): eh = re_(hc-u*26+nn*2, nn, 13, 7); NEBEN.append((eh, "Halle für das LHF 16/16", "", e)); belege(eh)
    for j in range(weiden):
        for vers in range(14):
            l_, b_ = rng.uniform(90, 150), rng.uniform(70, 110); q = hc+nn*(rng.uniform(70, 130) if j == 0 else rng.uniform(10, 90))+u*rng.uniform(-60, 60)+(u*rng.choice([-1, 1])*115 if j else 0); r = re_(q, u, l_, b_)
            if frei(re_(q, u, l_+6, b_+6)) and all(innen(x, GRENZE) for x in re_(q, u, l_+36, b_+36)): belege(r); WEIDE.append((r, e)); LICHT.append(weich(re_(q, u, l_+36, b_+36), 2, True)); break
    return e
# --- Sägewerk Ahsbahs am Sandweg ---
sn, sa, ss, _ = platz(q1(699.9, 583.2), "Sandweg"); cS, uS = bei(S[sn]["ast"][sa], ss); sS = 1 if quer(uS)@O_ > 0 else -1; nS = quer(uS)*sS; SW0 = cS+nS*92; SWH = re_(SW0, uS, 150, 124); LICHT.append(weich(re_(SW0, uS, 196, 168), 2, True)); belege(re_(SW0, uS, 156, 130))
AH = setze(sn, sa, sS, ss-52, re_(cS+nS*18-uS*96, uS, 19, 10.5), "haus", uS, nS, name="Haus Ahsbahs, ELW 1"); LICHT.append(ru(AH["mitte"]+nS*20, 58)); HOF.append(AH); zufahrt(cS-uS*96, AH)
SG = setze(sn, sa, sS, ss, re_(SW0-nS*22, uS, 52, 20), "halle", uS, nS, name="Sägewerk und Holzhandel Ahsbahs"); NEBEN += [(re_(SW0+nS*20-uS*42, uS, 34, 16), "Trockenkammer und Hobelhalle", "", None), (re_(SW0+nS*44+uS*30, uS, 60, 12), "Schnittholzlager, offen", "", None), (re_(SW0-nS*48-uS*48, uS, 14, 9), "Büro", "", None)]
POLTER = [re_(SW0+nS*(4+7.5*i)+uS*(26+30*j), uS, 26, 5) for i in range(4) for j in range(2)]
# --- Gerätehaus K-09 und Wendeplatz am Südende ---
aS = S["Sandweg"]["ast"][1]; sW = lage(aS, SUD)
cG, uG = bei(aS, sW+62); sG = 1 if quer(uG)@O_ > 0 else -1; nG = quer(uG)*sG; GH = setze("Sandweg", 1, sG, sW+62, re_(cG+nG*20, uG, 10, 13.5), "schuppen", uG, nG, name="Gerätehaus Holtum", kn="K-09"); GHP = re_(cG+nG*7.8, uG, 16, 11); belege(re_(cG+nG*20, uG, 34, 34)); LICHT.append(ru(cG+nG*22, 40))
cW, uW = bei(aS, sW+22); nW = quer(uW)*-sG; WPL = cW+nW*17; belege(re_(WPL, uW, 40, 34)); LICHT.append(ru(WPL, 38))
# --- Hofstellen des Ortsplans ---
HN_ = {0: "Hof Rohwer", 1: "Hof Michelsen", 5: "Hof Lohmann", 6: "Hof Emcke, LHF 16/16", 8: "Hof Fedders, KdoW", 9: "Hof Petersen-Asmussen", 10: "Reitstall Rohde"}
HOEFE = {}
for i in (6, 0, 1, 2, 3, 4, 5, 7, 8, 9, 10):
    n, a, s, se = platz(HOFPL[i], "Koppelweg" if i == 10 else None); d_ = abst(HOFPL[i], S[n]["ast"][a]); HOEFE[i] = hof(n, a, s, se, float(np.clip(d_*.45, 22, 60)), 3 if i in (5, 10) else 2, **({"name": HN_[i]} if i in HN_ else {}))
EM = HOEFE[6]
RO = HOEFE[0]; alt = re_(RO["mitte"]+RO["u"]*30+RO["n"]*2, RO["n"], 12, 8.4); NEBEN.append((alt, "Altenteil, gehört zum Hof", "", RO)); belege(alt)
# --- Häuser: je Hausplatz des Plans eine Gruppe, im Süden dichter ---
GR = []
for q, hofp in [(q, 0) for q in HAUSPL]+[(q, 1) for i, q in enumerate(HOFPL) if i]:
    n, a, s, se = platz(q); L = lang(S[n]["ast"][a]); d_ = abst(q, S[n]["ast"][a]); g = []
    if not hofp:
        for ds in (0, 12, -12, 24, -24, 40, -40):
            e = haus(n, a, float(np.clip(s+ds, 25, L-15)), se, float(np.clip(d_*.4, 14, 48)))
            if e: g.append(e); e["kern"] = 1; break
    ziel = (3 if hofp else 4)+int(rng.random() < .3)+int(q[1] > q1(0, 800)[1])
    for k in range(1, 9):
        if len(g) >= ziel: break
        for r_ in (1, -1):
            if len(g) >= ziel: break
            x = s+r_*(k*rng.uniform(38, 54)+(26 if hofp else 0))
            if not 22 < x < L-14: continue
            e = haus(n, a, x, se*(1 if rng.random() < .55 else -1), rng.uniform(9, 40))
            if e: g.append(e)
    GR.append(len(g))
MELD = [("Hausgruppen", GR)]
def nahe(name, q): return min((e for e in HAEUSER if e["str"] == name and e["art"] == "haus" and "name" not in e), key=lambda e: np.hypot(*(e["mitte"]-q)))
for s, q, nm in (("Sandweg", (737, 239), "Haus Warnke"), ("Sandweg", (721.6, 895.6), "Kfz-Werkstatt Brodthagen"), ("Norderweg", (661, 318), "Schreinerei Ohl"), ("Sandweg", (687, 635), "Bauunternehmen Wiechmann"), ("Mittelweg", (551.5, 665.8), "Haus Quedens"), ("Mittelweg", (505.7, 688.9), "Haus Lienau")): e = nahe(s, q1(*q)); e["name"] = nm; MELD.append((nm, round(float(np.hypot(*(e["mitte"]-q1(*q)))))))
for e in HAEUSER:
    if e.get("name", "-").split()[0] in ("Kfz-Werkstatt", "Schreinerei", "Bauunternehmen"):
        for x in (1, -1):
            h = re_(e["mitte"]+e["u"]*x*21+e["n"]*7, e["n"], 17, 10)
            if frei(h) or x < 0: belege(h); NEBEN.append((h, "Werkstatt" if "Bau" not in e["name"] else "Lagerhalle", "", e)); break
# ======================================================== Nummern ========================================================
for name in S:
    basis = 0
    for ast in range(len(S[name]["ast"])):
        hoch = basis
        for seite, z in ((1, 2), (-1, 1)):
            nr = basis+z
            for e in sorted(REIHE.get((name, ast, seite), []), key=lambda e: e["s"]): e["nr"] = str(nr); hoch = max(hoch, nr); nr += 2
        basis = hoch+hoch % 2
# ============================================================ Gärten ============================================================
GAERTEN, BAUM, BEET = [], [], []; rf = np.random.default_rng(1961)
for e in HOF:
    if e["art"] == "hof":
        for x in (1, -1):
            h = re_(e["mitte"]+e["u"]*x*28-e["n"]*1, e["u"], 28, 22)
            if frei(h): belege(h); GAERTEN.append(h); BAUM += [(h.mean(0)+rf.uniform(-9, 9, 2), rf.uniform(3, 5)) for _ in range(3)]; break
        continue
    for f in (1, .85, .7, .55, .4):
        br, t_ = rf.uniform(30, 42)*f, rf.uniform(34, 50)*f; vorn = abs((e["haus"]-e["mitte"])@e["n"]).max(); h = re_(e["mitte"]+e["n"]*(vorn+.6+t_/2), quer(e["n"]), br, t_)
        if frei(h):
            belege(h); GAERTEN.append(h); BAUM += [(h.mean(0)+e["u"]*rf.uniform(-.42, .42)*br+e["n"]*rf.uniform(-.3, .42)*t_, rf.uniform(2.6, 5.2)) for _ in range(int(rf.integers(3, 7)))]
            if f > .5: BEET.append(re_(h.mean(0)-e["n"]*t_*.28+e["u"]*br*.2, e["u"], br*.4, t_*.26))
            break

# ============================================================ Zeichnen ============================================================
KON = P["kontur"]
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+LEI}" font-family="Georgia, \'Times New Roman\', serif">')
w("<title>Gesamtkarte der Lundharde – Ausschnitt Holtum</title>"); w("<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt Holtum -->")
def gruppe(attr): w(f"<g {attr}>")
def ende(): w("</g>")
def pf(p, zu=True): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
# Kronendach als Kachel von 460 x 460 m, nahtlos wiederholt
rk = np.random.default_rng(77); KA_ = 460; kr = []
for i in range(17):
    for j in range(17):
        c = A(i+.5+(j % 2)*.5, j+.5)*KA_/17+rk.uniform(-8, 8, 2); r = rk.uniform(8, 14.5); f = ("#7fa066", "#76985d", "#88a870", "#6e9156")[int(rk.integers(0, 4))]
        for dx in (-KA_, 0, KA_):
            for dy in (-KA_, 0, KA_):
                q = c+A(dx, dy)
                if -16 < q[0] < KA_+16 and -16 < q[1] < KA_+16: kr.append(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}" fill="{f}"/>')
w(f'<defs><clipPath id="blatt"><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"/></clipPath><pattern id="buchen" width="{KA_}" height="{KA_}" patternUnits="userSpaceOnUse"><rect width="{KA_}" height="{KA_}" fill="#93b17a"/>{"".join(kr)}</pattern></defs><g clip-path="url(#blatt)">')
w(f'<!-- Großer Buchenwald, Rotbuche in Reinbestand --><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="url(#buchen)"/>')
for h in HOEHE: zug(weich(h, 2), "#8a6a42", 3.5, "Höhenlinie der Landschaftskarte", ' stroke-opacity=".5"')
fl(GRENZE, "#ffffff", "Gemeinde Holtum, 16,5 km², Grenze nur gedacht", None, 0, ' fill-opacity=".13"'); w(f'<!-- Ortsgrenze, gestrichelt --><path d="{pf(GRENZE)}" fill="none" stroke="{P["fachwerk"]}" stroke-width="10" stroke-dasharray="70 44" stroke-linejoin="round" stroke-opacity=".75"/>')
# --- Lichtungen, Schneisen ---
for p in LST: zug(p, "#b9cd97", 26, "Schneise der Landstraße")
for v in S.values():
    for p in v["ast"]: zug(p, "#b9cd97", 15, "Wegrand", ' stroke-linecap="round"')
sam(LICHT, 'fill="#b9cd97" stroke="#5d7f48" stroke-width="7" stroke-linejoin="round"', "Waldrand der Lichtungen"); [w(f'<path d="{pf(l)}" fill="#c6d8a2"/>') for l in LICHT]
sam([h for h, _ in WEIDE], 'fill="#bcd394" stroke="#8d6b4a" stroke-width="1" stroke-dasharray="4 1.6"', "Weiden, eingezäunt"); sam(GAERTEN, 'fill="#aecb84" stroke="#5f8a4a" stroke-width="1"', "große Gärten"); sam(BEET, 'fill="#cdbf8f" stroke="#8d8271" stroke-width=".4"', "Gemüsebeete")
# --- Wege ---
SAND, ASP = "#e4d3a0", "#b9b4a8"; RANG = sorted(S.items(), key=lambda kv: kv[1]["hb"]); farbe = lambda v: ASP if "asphalt" in v["art"] or "befestigt" in v["art"] else SAND
for p in ALTW: zug(p, "#cdbb88", 2.2, "alter Waldweg, 2,2 m, ohne Namen", ' stroke-dasharray="14 5"')
for z in ZUF: zug(weich(z, 1), "#d9c795", 2.6, "")
WEITER = [A((10949, 37548), (11115, 38470))]                         # K 118 weiter nach Norden, wie auf der Kreiskarte
for p in LST+WEITER: zug(p, KON, 7.4, "", ' stroke-linecap="round"'); zug(p, "#e8dcae", 6, "Landstraße, Verlauf nach der Landschaftskarte", ' stroke-linecap="round"')
for c_, b_, t_ in ((KON, 4.7, ""), ("#e0d3a8", 3.5, "Wirtschaftsweg Buchenberg, 3,5 m")): zug(A((12300, 45716), (13222, 44993)), c_, b_, t_, ' stroke-linecap="round"')
for n, v in RANG:
    for p in v["ast"]: zug(p, KON, 2*v["hb"]+.7, "", ' stroke-linecap="round"')
for n, v in RANG:
    for p in v["ast"]: zug(p, farbe(v), 2*v["hb"], f'{v["art"]} {v["fb"]} m, {n}'.replace(".", ","), ' stroke-linecap="round"')
kreis(WPL, 15, ASP, "Wendeplatz des Regiobusses", f' stroke="{KON}" stroke-width=".5"'); fl(re_((cW+WPL)/2, nW, 14, 12), ASP); kreis(WPL, 6, "#aecb84", "Grüninsel"); fl(GHP, "#c9c4b6", "K-09 Ausfahrt", P["grau2"], .4)
fl(SWH, "#d8cfb4", "Sägewerk, Holzplatz", P["grau2"], .8); fl(re_(cS+nS*17, nS, 32, 8), "#d8cfb4", "Sägewerk, Zufahrt")
sam(POLTER, f'fill="#b98f58" stroke="{KON}" stroke-width=".4"', "Rundholzpolter"); sam([[h[1]+(h[0]-h[1])*f, h[2]+(h[3]-h[2])*f] for h in POLTER for f in np.linspace(.08, .92, 9)], 'fill="none" stroke="#7a5a34" stroke-width=".3"', "Stämme", False)
sam(HOFR, 'fill="#ddd2b2" stroke="#a89a78" stroke-width=".5"', "Hofplätze")
# --- Gebäude ---
F = dict(haus="#a8664c", hof="#9c5a42", halle="#a99b80", schuppen="#8d8271")
gruppe(f'stroke="{KON}" stroke-width=".4"')
for h, t, n, e in NEBEN: w(f'<!-- {t}{", "+e["str"]+" "+e["nr"] if e else ""} --><path d="{pf(h)}" fill="{"#8f7a58" if t in ("Scheune", "Stall") else "#a8664c" if t.startswith("Altenteil") else "#a99b80"}"/>')
for e in HAEUSER:
    nm = (f'{e["kn"]} ' if e.get("kn") else "K-10 " if e["art"] == "haus" else "")+dict(haus="Wohnhaus mit Reetdach", hof="Hofstelle, Wohnhaus mit Reetdach", halle="Halle", schuppen="Schuppen, Holz auf Feldsteinsockel, Wellblechdach")[e["art"]]+(f', {e["name"]}' if "name" in e else ""); w(f'<!-- {nm}, {e["str"]} {e["nr"]} --><path d="{pf(e["haus"])}" fill="{F[e["art"]]}"/>')
ende()
def dach(h, x=2.2): l, b = np.hypot(*(h[0]-h[1])), np.hypot(*(h[1]-h[2])); return re_(h.mean(0), ein(h[0]-h[1]), l-x, b-x)
REET = [dach(e["haus"]) for e in HAEUSER if e["art"] in ("haus", "hof")]+[dach(alt)]; SDA = [dach(h, 1.4) for h, t, *_ in NEBEN if t in ("Scheune", "Stall")]
sam(REET, 'fill="#94815e" stroke="#6b5a3a" stroke-width=".25"', "Reetdächer"); sam(SDA, 'fill="#a8946e" stroke="#6b5a3a" stroke-width=".25"', "Scheunendächer")
sam([[(h[0]+h[3])/2, (h[1]+h[2])/2] for h in REET+SDA+[dach(h) for h in (SG["haus"], GH["haus"])]], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".4"', "Dachfirste", False)
zug([GH["mitte"]-nG*6.8-uG*2, GH["mitte"]-nG*6.8+uG*2], P["papier"], 1.2, "K-09 Tor")
# --- Bäume, Laternen, Sirenen ---
gruppe('fill="#557d42" fill-opacity=".8"'); w("<!-- alte Bäume in den Gärten -->"); [w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}"/>') for q, r in BAUM]; ende()
KREUZ = [MIT, NOR, SUD, S["Koppelweg"]["ast"][0][0], S["Koppelweg"]["ast"][0][-1], S["Köhlerweg"]["ast"][0][0], S["Köhlerweg"]["ast"][0][-1], SUE[-1]]
for q in KREUZ: kreis(q+A(4, -4), 1.3, P["schwarz"], "Laterne an der Wegkreuzung", ' stroke="#f1d98a" stroke-width=".8"')
SIR = [("Gerätehaus", GH["mitte"]+uG*9), ("Hof Emcke", EM["mitte"]+EM["u"]*16-EM["n"]*8), ("Norderweg", NOR+A(9, 7))]
for n, q in SIR: kreis(q, 1.8, P["rot"], f"Sirene {n}", f' stroke="{P["papier"]}" stroke-width=".7"')
# --- Hausnummern ---
HNR = []; gruppe(f'font-size="5" text-anchor="middle" fill="{P["papier"]}"'); w("<!-- Hausnummern -->")
for e in HAEUSER: c = e["mitte"]; HNR.append([round(float(c[0])), round(float(c[1])), e["nr"], e["str"]]); w(f'<text x="{c[0]:.1f}" y="{c[1]+1.7:.1f}">{e["nr"]}</text>')
ende()
# ============================================================ Haltestellen ============================================================
RL = ["Regiobus Reetum–Holtum", "Regiobus Nesborg–Holtum"]
HALT = {"Holtum Nord": (NOR+A(12, -6), "Sandweg, an der Einmündung des Norderwegs", RL, []), "Holtum Mitte": (MIT+A(12, -6), "Sandweg, an der Einmündung des Mittelwegs", RL, []), "Holtum Süd": (WPL-uW*19, "Sandweg, Wendeplatz am Süderweg", RL, [])}
for n, (q, *_) in HALT.items(): kreis(q, 6, P["papier"], f"Haltestelle {n}", f' stroke="{P["rot"]}" stroke-width="2"'); txt(q+A(0, 2.7), "H", 7.6, farbe=P["rot"], fett=True, halo=False); txt(q+A(10, 4), n, 12, farbe=P["rot"], fett=True, anker="start")
# --- Beschriftung ---
wi = lambda u: (lambda a: a-180 if a > 90 else a+180 if a <= -90 else a)(float(np.degrees(np.arctan2(u[1], u[0]))))
for n, v in S.items():
    g = 36 if n in ("Sandweg", "Westerweg") else 32
    for p in v["ast"]:
        L = lang(p); k = max(1, int(L//620))
        for j in range(k):                                     # Schild auf die Seite und Stelle ohne Häuser
            def ort(ds, h): q, u = bei(p, float(np.clip(L*(j+.5)/k+ds, 90, L-60))); r_ = np.radians(wi(u)); return q+A(-np.sin(r_), np.cos(r_))*h, u
            def last(t): q, u = ort(*t); m = q+quer(ein(u))*0; return sum(np.hypot(*(e["mitte"]-m)) < len(n)*g*.27+9 for e in HAEUSER)*100+abs(t[0])*.1+(t[1] > 0)
            q, u = ort(*min(((ds, h) for ds in (0, 40, -40, 80, -80, 120, -120, 170, -170) for h in (-9, 9+g*.55)), key=last)); txt(q, n, g, wi(u), kursiv=True)
for e in HAEUSER:
    if "name" in e: t = abs((e["haus"]-e["mitte"])@S_).max(); txt(e["mitte"]+A(0, -t-4), e["name"].split(",")[0].replace(" und Holzhandel", ""), 11, fett=True)
for q, s, g, a_ in ((A(10900, 40900), "Großer Buchenwald", 150, 0), (A(10000, 38900), "Lehner Bergland", 120, 0), (A(14020, 42700), "Großer Buchenwald", 110, 90), (LST[0][1]+A(150, 420), "nach Reetum und Frederikskoog", 54, 72.5)): txt(q, s, g, a_, None if g < 60 else "#3f5f30", kursiv=True, halo=g < 60)
for p, s in ((LST[1], 1500), (LST[2], 1700), (LST[2], 3700), (LST[4], 1700), (LST[3], 1500), (LST[5], 500)): q, u = bei(p, s); r_ = np.radians(wi(u)); txt(q+A(-np.sin(r_), np.cos(r_))*-16, "Landstraße", 48, wi(u), kursiv=True)
txt(A(8950, 38330), "Holtum", 230, fett=True, anker="start"); txt(A(8960, 38470), "500 Einwohner auf 16,5 km² · Streusiedlung ohne Ortskern", 84, anker="start")
ende()
# --- Leiste ---
y0 = VB[1]+VB[3]; w(f'<rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="{LEI}" fill="{P["papier"]}" stroke="{KON}" stroke-width="6"/>')
for k, (f, t) in enumerate((("#94815e", "Wohnhaus, Reetdach"), ("#a8946e", "Scheune, Stall"), ("#a99b80", "Halle, Werkstatt"), ("#aecb84", "großer Garten"), ("#bcd394", "Weide"), ("#c6d8a2", "Lichtung"), ("url(#buchen)", "Buchenwald"), (ASP, "befestigter Weg"), (SAND, "Sandweg"))):
    x, y = VB[0]+90+(k//3)*960, y0+60+(k % 3)*140; w(f'<rect x="{x}" y="{y}" width="110" height="68" fill="{f}" stroke="{KON}" stroke-width="3"/>'); txt(A(x+140, y+56), t, 66, anker="start", halo=False)
x, y = VB[0]+3060, y0+270
for k in range(4): w(f'<rect x="{x+k*500}" y="{y}" width="500" height="42" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="3"/>')
txt(A(x, y-28), "0", 66, halo=False); txt(A(x+2000, y-28), "2.000 m", 66, halo=False); x = VB[0]+5400
fl(A((x, y0+80), (x+55, y0+290), (x, y0+250), (x-55, y0+290)), P["schwarz"], "Nordpfeil"); txt(A(x, y0+410), "N", 95, fett=True, halo=False)
w("</svg>")

# ============================================================ Register ============================================================
ORTN = "Holtum"; S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}
RN2 = lambda n: f"{n} ({ORTN})" if n in S_ALT else n
ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
for n, v in S.items(): K.reg["strassen"][RN2(n)] = dict(ort=ORTN, quelle="skript", art=v["art"], breite=v["fb"], verlauf=[ru_(p) for p in v["ast"]])
K.reg["wege"] = K.reg.get("wege", [])+[ru_(p) for p in ALTW]
K.reg["hausnummern"] += [[x, y, n, RN2(s)] for x, y, n, s in HNR]
K.reg["oeffentlich"] += [dict(name=e["name"], nummer=e.get("kn", ""), adresse=f'{RN2(e["str"])} {e["nr"]}', x=round(float(e["mitte"][0])), y=round(float(e["mitte"][1])), ort=ORTN) for e in HAEUSER if "name" in e]
K.reg["beschriftungen"] += [[round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["name"]] for e in HAEUSER if "name" in e]
K.hal["haltestellen"] += [dict(ort=ORTN, name=n, lage=l_, x=round(float(q[0])), y=round(float(q[1])), linien=li, umstieg=um) for n, (q, l_, li, um) in HALT.items()]
for n_, x in (("Gesamtkarte_Holtum.svg", "\n".join(out)), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    from collections import Counter
    print(len(HAEUSER), Counter(e["art"] for e in HAEUSER), "doppelte Straßennamen", [n for n in S if n in S_ALT]); print(MELD)
    for n, v in S.items(): print(f'  {n}: {sum(lang(p) for p in v["ast"]):.0f} m, {sum(1 for e in HAEUSER if e["str"] == n)} Gebäude')
    for e in HAEUSER:
        if "name" in e: print(f'  {e.get("kn", "")} {e["name"]}: {e["str"]} {e["nr"]}')
