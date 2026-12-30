#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 7: Bakenoog mit Bakendorp, Inselhafen und Bakenplate, freigegeben am 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 bis 6 (Langby, Reetum, Nesborg, Frederikskoog, Sandhörn, Norderhavn); diese bleiben unverändert und laufen zuerst.
Küste, Strand, Salzwiesen, Deich, Wege, Kirche, Hafen und Leuchtturm stammen aus Ostseeinsel_Inselplan (Einheit / 0,1156 + 10940 / 9832).
Maße von Kirche, Kreuzer und Fähre aus Gebäudeführer, Buch der Kreiswehren und ÖPNV-Buch.
Eigener fester Zufallsstartwert (1770), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Bakenoog.py [Zielordner]
schreibt Gesamtkarte_Bakenoog.svg und ergänzt Strassenregister.json und Haltestellen.json um Bakendorp.
"""
import contextlib, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_BAKENOOG"): import Gesamtkarte_Norderhavn                    # lädt alle vorigen Orte, schreibt in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, innen, abst, lage
out = K.out; out.clear()
rng = np.random.default_rng(1770)

# ======================================================== Grundlagen aus dem Inselplan ========================================================
VB = (11650, 11600, 9000, 3750); LEI = 470
O_, S_ = A(1, 0), A(0, 1)
Q = lambda *p: np.array(p, float)/.1156+A(10940, 9832)          # Inselplan-Einheit -> Meter
q1 = lambda x, y: Q((x, y))[0]
def weich(p, n=2, zu=False):                                    # Eckenschnitt, Lage bleibt
    p = np.array(p, float)
    for _ in range(n):
        if zu: p = np.vstack([np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p, np.roll(p, -1, 0))])
        else: p = np.vstack([p[:1]]+[np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p[:-1], p[1:])]+[p[-1:]])
    return p
KW, KO = q1(925.5, 557.5), q1(971.2, 532.7); ku = ein(KO-KW); kn = quer(ku)*-1        # Kaikante von West nach Ost; kn zeigt landeinwärts
KL = lang(np.array([KW, KO])); kai = lambda s, t: KW+ku*s+kn*t   # Punkt s Meter ab Westende, t Meter hinter der Kaikante
K1 = Q((991, 523), (1014, 523), (1029, 513), (1051, 488), (1083, 427), (1085, 367), (1076, 329), (1065, 310), (1032, 283), (1002, 282), (953, 300), (887, 390), (783, 431), (711, 435), (566, 398), (493, 388), (303, 386), (165, 376), (132, 395),
       (117, 428), (114, 452), (129, 483), (186, 543), (243, 572), (345, 594), (412, 594), (443, 584), (591, 587), (744, 572), (791, 573), (855, 574), (912, 567.5))
KUESTE = weich(np.vstack([[KO], K1, [KW]]), 3); LAND = KUESTE    # geschlossen über die Kaikante
j0 = int(np.argmin(np.hypot(*(KUESTE-q1(1026, 514)).T))); j1 = int(np.argmin(np.hypot(*(KUESTE-q1(796, 573)).T)))
IN = weich(Q((796, 565), (788, 559), (732, 557), (714, 547), (657, 563), (554, 566), (513, 557), (449, 554), (341, 560), (272, 546), (205, 518), (179, 500), (147, 453), (141, 415), (158, 395), (173, 395), (190, 407), (218, 401), (298, 407), (380, 403),
             (422, 417), (480, 415), (590, 437), (646, 439), (683, 451), (763, 456), (792, 448), (837, 423), (903, 406), (935, 380), (938, 363), (953, 348), (962, 324), (974, 308), (1002, 298), (1018, 304), (1036, 320), (1058, 356), (1064, 379), (1048, 447), (1026, 490)), 2)
STRAND = np.vstack([KUESTE[j0:j1], IN])
SALZ = [weich(Q(*p), 2, True) for p in (((162, 424), (164, 440), (192, 482), (214, 499), (283, 529), (346, 542), (464, 538), (591, 549), (642, 547), (698, 531), (729, 531), (747, 541), (803, 543), (818, 539), (807, 512), (807, 465), (778, 472), (677, 468), (631, 455), (575, 453), (470, 432), (407, 433), (371, 421), (283, 423), (223, 419), (207, 423), (165, 420)),
        ((993, 321), (978, 339), (971, 363), (992, 363), (1014, 374), (1029, 404), (1029, 421), (1035, 421), (1043, 388), (1042, 371), (1020, 335), (1003, 320)),
        ((799, 545), (812, 571), (855, 572), (912, 565.5), (921, 554), (905, 563), (834, 562)), ((331, 585), (391, 587), (407, 579), (439, 580), (439, 584), (412, 592), (345, 592)))]
ORT = weich(Q((1005, 386), (982, 374), (953, 376), (915, 401), (836, 427), (818, 457), (818, 502), (827, 527), (852, 542), (896, 545), (948, 526), (985, 512), (1003, 500), (1018, 454), (1018, 414)), 1, True)
# Deich nach dem Inselplan; am Hafen rund 80 m landeinwärts gerückt, damit der Kai davor frei bleibt
DEICH = weich(np.vstack([Q((1023, 368), (1000, 356), (935, 358), (883, 392), (812, 419), (800, 439), (800, 520), (809, 545), (834, 560), (900, 561)), [kai(-55, 84), kai(KL+30, 80)], Q((992, 518), (1019, 512), (1036, 472), (1036, 396))]), 2, True)
DEICH = np.vstack([DEICH, DEICH[:1]]); DB = 34.                  # Deichfuß 34 m breit
PLATE = weich(Q((1048, 225), (1036, 235), (1034, 255), (1041, 268), (1052, 271), (1065, 259), (1067, 239), (1058, 227)), 2, True); LT = q1(1050.5, 246)
S = {}
D_ = ("Hauptweg, Betonstein, autofrei", 3.0, 4.6); H_ = ("Gasse, Betonstein, autofrei", 2.4, 3.8); G_ = ("Gasse, sandgeschlämmt, autofrei", 2.2, 3.4); W_ = ("Querweg, sandgeschlämmt, autofrei", 1.9, 3.0); N_ = ("Naturweg, Sand", 1.3, 2.2)
def st(name, art, *aeste, **k): S[name] = dict(name=name, art=art[0], hb=art[1], fb=art[2], ast=[np.array(a, float) for a in aeste], **k)
MI, DN, DS = q1(911.9, 468.6), q1(1012.1, 418.6), q1(833.1, 507.9); du = ein(DN-DS); dn = quer(du)      # dn zeigt nach Südost zum Hafen
def schnitt(a, b, c, d): return a+(b-a)*np.linalg.solve(np.array([b-a, c-d]).T, c-a)[0]
st("Deichweg", D_, [MI, DN], [MI, DS])
QW = dict(zip(("Möwenweg", "Krabbenweg", "Bernsteinweg", "Wattweg"), (((905.1, 535.7), (855.1, 435.4)), ((927, 528.1), (877.1, 427.9)), ((972.2, 515.6), (918.7, 408.2)), ((991.5, 502.7), (937.9, 395.3)))))
KGA, KGB, HGA, HGB = q1(988.9, 385.5), q1(831.4, 464), q1(1008.5, 465.1), q1(865.3, 536.5)
K0 = schnitt(KGA, KGB, *Q(*QW["Bernsteinweg"]))                 # Zählbeginn der Kirchgasse: Bernsteinweg, gleich neben der Kirche
st("Kirchgasse", G_, [K0, KGB], [K0, KGA])
KS = 25.                                                         # Achse der Hafengasse auf dem Kai, 25 m hinter der Kante
HB = weich(np.vstack([[kai(KL-34, KS), kai(KL-6, KS+16), kai(KL+8, KS+58)], Q((980.5, 511.5), (991.5, 502.7), (1003, 487)), [HGA]]), 2)
ms = lage(np.array([kai(0, KS), kai(KL, KS)]), q1(948.4, 545.1)); MK = kai(ms, KS)
st("Hafengasse", H_, np.vstack([[MK], HB, [HGB]]), [MK, kai(14, KS)])
st("Muschelweg", H_, [MI, MK])
for n in ("Möwenweg", "Krabbenweg", "Bernsteinweg", "Wattweg"):
    so, nw = Q(*QW[n]); c = schnitt(nw, so, DS, DN); st(n, W_, [c, nw], [c, so])
STRW = weich(Q((833.1, 507.9), (815, 517), (803, 541), (793, 545), (769, 543.8), (737.2, 540.7), (705.5, 537.4), (681.7, 540.1), (650.3, 545.9), (610.4, 547.6), (570.4, 548.6), (538.5, 546.4), (498.8, 541.9), (450.9, 539), (410.9, 539.3), (363.1, 543.1), (331.2, 541.4), (299.8, 535.6), (261.1, 525.7), (224.4, 509.8),
        (191.5, 487.6), (172.3, 462.2), (161.6, 432.9), (165.5, 420), (178.3, 415.7), (210, 417.6), (266, 418.9), (313.9, 421.3), (369.9, 420.1), (416.9, 428.7), (464.7, 430.8), (504.3, 435.9), (551.5, 444.8), (598.9, 452.4), (638.7, 455.4), (677.9, 463.2), (717.6, 467), (749.6, 466.9), (767.8, 457.9), (782, 452), (806, 462), (831.4, 464)), 2)
SALW = weich(Q((988.9, 385.5), (985, 368), (972, 352), (975, 336), (990, 317), (1004, 314), (1024, 333), (1047, 368), (1048, 390), (1040, 424), (1026, 424), (1012.1, 418.6)), 2)
st("Strandweg", N_, STRW); st("Salzwiesenweg", N_, SALW); BAUS = ("Strandweg", "Salzwiesenweg"); QU = ["Möwenweg", "Krabbenweg", "Bernsteinweg", "Wattweg"]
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
    for p in v["ast"]: band(p, 2*v["hb"]+.4)
band(DEICH, DB+4)
drin = lambda p: all(innen(q, ORT) for q in p)
# ======================================================== Häuser ========================================================
HAEUSER, HOF, REIHE = [], [], {}
def setze(sn, ast, seite, s, h, art, u, n, **k):
    e = dict(str=sn, ast=ast, seite=seite, s=float(s), haus=h, mitte=h.mean(0), art=art, u=u, n=n, **k); HAEUSER.append(e); REIHE.setdefault((sn, ast, seite), []).append(e); belege(h); return e
def grund(name, ast, seite, s, br, ti, vor):
    v = S[name]; c, u = bei(v["ast"][ast], s); n = quer(u)*seite; hc = c+n*(v["hb"]+vor+ti/2); return hc, u, n, re_(hc, u, br, ti)
def anker(sn, ast, seite, s, br, ti, vor, art, **k): hc, u, n, h = grund(sn, ast, seite, s, br, ti, vor); return setze(sn, ast, seite, s, h, art, u, n, fest=1, **k)
def auf(name, ast, q): return lage(S[name]["ast"][ast], A(*q))
# --- Kai: Hummerbuden, Station, Eingangsgebäude, Fährcafé ---
BUDEN = []; hs = lambda s: s-ms                                  # Weg auf der Hafengasse zu Kaimeter s
b0 = 262.
for i, (f, t) in enumerate((("#e3b51e", "Gelb, Fischbrötchen"), ("#2f6fae", "Blau, Eis"), ("#2f8a5a", "Grün, Räucherfisch und Kaffee"), ("#b8322a", "Rot, Hafenmeister"), ("#7d4a9c", "Lila, Touristeninformation"))): BUDEN.append((re_(kai(b0+i*8.5, KS+2.4+1.5+3.5), ku, 5, 7), f, t))
HU = setze("Hafengasse", 0, -1, hs(b0), BUDEN[0][0], "bude", ku, kn, name="Hummerbuden, fünf Holzbuden", kn="K-25")
for h, *_ in BUDEN[1:]: belege(h)
DG = anker("Hafengasse", 0, -1, hs(345), 26, 13, 3, "station", name="DGzRS-Station Bakendorp", kn="K-26")
EG = setze("Hafengasse", 0, 1, hs(KL-62), re_(kai(KL-62, 13), ku, 17, 9), "backstein", ku, -kn, name="Eingangsgebäude am Fähranleger", kn="K-03")
FC = anker("Hafengasse", 0, -1, hs(384), 14, 10, 3, "haus", name="Fährcafé", farb=1)
# --- Kirche: geostet, 22 x 11 m, Kirchhof an der Kirchgasse ---
sk = 78.; cK, uK = bei(S["Kirchgasse"]["ast"][0], sk); nK = -quer(uK); KIH = re_(cK+nK*(S["Kirchgasse"]["hb"]+58), uK, 124, 114)
KC = cK+nK*62; KI = setze("Kirchgasse", 0, -1, sk, re_(KC, O_, 22, 11), "kirche", O_, S_, name="Kirche Bakendorp", kn="K-27"); belege(KIH)
# --- Deichweg: Feuerwehrhaus 3, Schule 8, Kaufmannsladen gegenüber ---
FE = anker("Deichweg", 0, -1, 84, 22, 13, 9, "wehr", name="Feuerwehrhaus Bakendorp", kn="K-29"); D1 = anker("Deichweg", 0, -1, 40, 16, 9, 4, "haus", farb=2)
KA = anker("Deichweg", 0, 1, 84, 17, 10, 4, "haus", name="Kaufmannsladen", farb=0); D2 = anker("Deichweg", 0, 1, 40, 17, 9.5, 4, "haus", name="Gasthaus am Deichweg", farb=3); D6 = anker("Deichweg", 0, 1, 120, 15, 9, 5, "haus", farb=1)
SU = anker("Deichweg", 0, 1, 172, 26, 11, 8, "schule", name="Grundschule Bakendorp", kn="K-28"); SUG = re_(SU["mitte"]+SU["n"]*27, SU["u"], 46, 38); belege(SUG); FEH = re_(FE["mitte"]+FE["n"]*18, FE["u"], 30, 20); belege(FEH); belege(re_(FE["mitte"]-FE["n"]*11, FE["u"], 22, 9))
# --- Bauhof der Inselverwaltung mit Rettungsdienst, freie Fläche für den Hubschrauber ---
BH = anker("Kirchgasse", 0, 1, 330, 30, 13, 8, "hof", name="Inselverwaltung mit Bauhof"); RD = anker("Kirchgasse", 0, 1, 368, 18, 12, 9, "hof", name="Rettungsdienst, KTW und NEF"); BHH = re_((BH["mitte"]+RD["mitte"])/2+BH["n"]*22, BH["u"], 74, 27)
SCH = [re_(BHH.mean(0)+BH["u"]*x+BH["n"]*8, BH["u"], 20, 8) for x in (-24, 0, 24)]; belege(BHH)
cL, uL = bei(S["Kirchgasse"]["ast"][0], 520); LPL = re_(cL-quer(uL)*(S["Kirchgasse"]["hb"]+42), uL, 90, 76); belege(LPL)
RQ = setze("Kirchgasse", 0, 1, 392, re_(RD["mitte"]+RD["u"]*17, RD["u"], 6.1, 2.4), "container", RD["u"], RD["n"], name="Wasserrettung, Rettungsquad")
# --- Wohnhäuser: um Kirche und Hafenweg dicht, nach außen lockerer; vor 1962 schiefer zur Gasse ---
ZEN = (MI, q1(935, 500), KI["mitte"])
def reihe(name, ast, seite, a, b):
    s = a
    while s < b-9:
        c0 = bei(S[name]["ast"][ast], s)[0]; r = min(np.hypot(*(c0-z)) for z in ZEN); dicht = float(np.interp(r, [150, 380, 700, 1000], [.8, .5, .27, .17])); alt = min(np.hypot(*(c0-KI["mitte"])), np.hypot(*(c0-q1(940, 512)))) < 230
        pb = rng.uniform(19, 26) if r < 420 else rng.uniform(24, 36)
        if rng.random() > dicht: s += pb; continue
        br, ti, vor = rng.uniform(12, 17), rng.uniform(7.8, 9.4), rng.uniform(1.5, 7) if alt else 5.; c = s+pb/2
        if c+br/2 > b: break
        hc, u, n, h = grund(name, ast, seite, c, br, ti, vor)
        if alt: t = np.radians(rng.uniform(-8, 8)); u_ = A(u[0]*np.cos(t)-u[1]*np.sin(t), u[0]*np.sin(t)+u[1]*np.cos(t)); hc = hc+n*1.4; h = re_(hc, u_, br, ti)
        else: u_ = u
        if not (frei(re_(hc+n, u_, br+3.4, ti+3)) and drin(h)): s += 3.; continue
        e = setze(name, ast, seite, c, h, "haus", u_, n, alt=alt); HOF.append((e, pb, rng.uniform(18, 34))); s += pb
for n in ("Deichweg", "Kirchgasse", "Hafengasse", "Muschelweg", *QU):
    for ast in range(len(S[n]["ast"])):
        if n == "Hafengasse" and ast: continue
        for seite in (1, -1):
            a = 8. if n not in ("Hafengasse",) else KL-ms+90; a = 196. if (n, ast, seite) == ("Deichweg", 0, 1) else 104. if (n, ast, seite) == ("Deichweg", 0, -1) else a
            reihe(n, ast, seite, a, lang(S[n]["ast"][ast])-3)
# ======================================================== Nummern ========================================================
for name in S:
    basis = 0
    for ast in range(len(S[name]["ast"])):
        hoch = basis
        for seite, z in ((1, 2), (-1, 1)):
            nr = basis+z
            for e in sorted(REIHE.get((name, ast, seite), []), key=lambda e: e["s"]): e["nr"] = str(nr); hoch = max(hoch, nr); nr += 2
        basis = hoch+hoch % 2
MELD = []
def nahe(name, q): return min((e for e in HAEUSER if e["str"] == name and "name" not in e), key=lambda e: np.hypot(*(e["mitte"]-q)))
for s, q, nm in (("Deichweg", MI+du*-60, "Arztpraxis Dr. Momsen"), ("Deichweg", MI+du*-110+dn*12, "Apotheke, Filiale der Ratsapotheke"), ("Deichweg", MI+du*40-dn*10, "Laden von Frauke Ohlsen"), ("Muschelweg", kai(ms, 330), "Gasthaus am Muschelweg"), ("Muschelweg", kai(ms, 200), "Haus Wollesen"),
                 ("Bernsteinweg", MI+du*230-dn*150, "Pension Jepsen"), ("Krabbenweg", MI-du*180+dn*140, "Pension Rickert"), ("Wattweg", MI+du*500+dn*130, "Pension Duwe")): e = nahe(s, q); e.update(name=nm, lose=1); MELD.append((nm, round(float(np.hypot(*(e["mitte"]-q))))))
# ============================================================ Gärten und Flächen ============================================================
GAERTEN, BEETE, BAUM = [], [], []; rf = np.random.default_rng(1962)
for e, pb, tg in HOF:
    for f in (1, .8, .6, .4):
        t_ = tg*f; br = min(pb-1, 27); vorn = abs((e["haus"]-e["mitte"])@e["n"]).max(); h = re_(e["mitte"]+e["n"]*(vorn+.4+t_/2), quer(e["n"]), br, t_)
        if frei(h) and drin(h): belege(h); GAERTEN.append((h, e)); [BAUM.append((h.mean(0)+e["u"]*rf.uniform(-.42, .42)*br+e["n"]*rf.uniform(-.4, .4)*t_, rf.uniform(1.4, 2.6))) for _ in range(int(rf.integers(0, 3)))]; break
for a in np.arange(-1150, 1150, 26.):
    for b in np.arange(-1000, 1000, 26.):
        q = MI+du*a+dn*b+rf.uniform(-4, 4, 2)
        im = innen(q, ORT)
        if not im and not innen(q, DEICH): continue
        t = rf.random() if im else 0; l_, b_ = (rf.uniform(40, 105), rf.uniform(32, 66)) if im else (rf.uniform(90, 170), rf.uniform(60, 110))
        for f in (1, .62, .38):
            h = re_(q, du, l_*f, b_*f)
            if (drin(h) if im else all(innen(x, DEICH) and not innen(x, ORT) for x in h)) and frei(re_(q, du, l_*f+3, b_*f+3)): break
        else: continue
        belege(h); BEETE.append((h, t))
        if rf.random() < .25: BAUM.append((q+rf.uniform(-.4, .4)*l_*f*du+rf.uniform(-.4, .4)*b_*f*dn, rf.uniform(1.8, 3.4)))

# ============================================================ Zeichnen ============================================================
KON = P["kontur"]
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+LEI}" font-family="Georgia, \'Times New Roman\', serif">')
w("<title>Gesamtkarte der Lundharde – Ausschnitt Bakenoog</title>"); w("<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt Bakenoog -->")
w(f'<defs><clipPath id="blatt"><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"/></clipPath><clipPath id="land"><path d="{K.d(LAND)}"/></clipPath></defs><g clip-path="url(#blatt)">')
w(f'<rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="#3d7fb0"/>')
def gruppe(attr): w(f"<g {attr}>")
def ende(): w("</g>")
def pf(p, zu=True): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
def baum(c, r): kreis(c, r, P["gruen"], "", ' fill-opacity=".85"')
kz = np.vstack([KUESTE, KUESTE[:1]]); zug(kz, "#6ea2c6", 210, "Flachwasser"); zug(kz, "#8fb9d2", 90, "Sandwatt")
fl(weich([kai(-25, 20), kai(-30, -120), kai(40, -215), kai(250, -230), kai(420, -260), kai(KL+110, -230), kai(KL+60, -60), kai(KL+5, 20)], 3, True), "#3d7fb0", "Hafenbecken und Fahrrinne")
fl(LAND, "#cfd9ad", "Insel Bakenoog, 8,4 x 2,7 km, Ufer nach dem Inselplan", "#17466c", 3)
gruppe('clip-path="url(#land)"')
fl(np.vstack([IN, Q((900, 560))]), "#e0d2a0", "Dünen"); fl(STRAND, "#f1e2a6", "Sandstrand bis an die Wasserkante", "#cdb676", 1.2); zug(KUESTE[j0:j1], "#e4d093", 34, "Spülsaum, nasser Sand")
rd = np.random.default_rng(88); HU_, VO = [], []
def buckel(c, r): u = ein(A(1, rd.uniform(-.5, .5))); return np.array([c+u*np.cos(t)*r+quer(u)*np.sin(t)*r*.45 for t in np.linspace(0, 2*np.pi, 13)[:-1]])
for x in np.arange(11900, 20350, 62.):
    for y in np.arange(12250, 15000, 52.):
        q = A(x, y)+rd.uniform(-24, 24, 2)
        if not innen(q, LAND) or innen(q, DEICH) or any(innen(q, s) for s in SALZ): continue
        if innen(q, STRAND): rd.random() < .13 and abst(q, KUESTE) > 45 and VO.append(buckel(q, rd.uniform(12, 24)))
        elif innen(q, IN): HU_.append(buckel(q, rd.uniform(16, 34)))
sam(HU_, 'fill="#bfc48a" fill-opacity=".75" stroke="#a89a62" stroke-width="1"', "Dünenkuppen mit Strandhafer"); sam(VO, 'fill="#d9cf94" stroke="#b9a76a" stroke-width=".8"', "Vordünen auf dem Strand")
for s in SALZ: fl(s, "#a9c48b", "Salzwiese", "#7f9f66", 1.4)
HALM = []; rp = np.random.default_rng(7)
for s in SALZ:
    b = bb(tup(s))
    for _ in range(int((b[2]-b[0])*(b[3]-b[1])/2200)):
        q = A(rp.uniform(b[0], b[2]), rp.uniform(b[1], b[3]))
        if innen(q, s): HALM.append([q-A(9, 0), q+A(9, 0)])
sam(HALM, 'fill="none" stroke="#7f9f66" stroke-width="1.6"', "Andel, Queller, Strandaster", False)
ende()
# --- Dorf im Deich ---
fl(DEICH[:-1], "#c6d49c", "eingedeichte Fläche"); fl(ORT, "#d3d6a6", "Bakendorp, Ortsfläche 1,9 km² nach dem Inselplan", "#a89a78", 1.2)
sam([h for h, t in BEETE if t < .5], 'fill="#c8d6a0" stroke="#9db07a" stroke-width=".5"', "Wiesen"); sam([h for h, t in BEETE if .5 <= t < .85], 'fill="#b9cf94" stroke="#8d6b4a" stroke-width=".9" stroke-dasharray="3 1.2"', "Pferdekoppeln für die Fuhrwerke"); sam([h for h, t in BEETE if t >= .85], 'fill="#cdbf8f" stroke="#8d8271" stroke-width=".5"', "Nutzgärten")
sam([h for h, _ in GAERTEN], 'fill="#aecb84" stroke="#6f8f55" stroke-width=".6"', "Hausgärten")
zug(DEICH, "#7f9a62", DB+2, "Deichfuß 34 m"); zug(DEICH, "#9dbb74", DB); zug(DEICH, "#b4cd8a", 14); zug(DEICH, "#e2d6b4", 3, "Weg auf der Deichkrone")
sam([[c-quer(u)*x, c-quer(u)*y] for s in np.arange(0, lang(DEICH), 14.) for c, u in (bei(DEICH, s),) for x, y in ((8, 16), (-8, -16))], 'fill="none" stroke="#7f9a62" stroke-width=".8"', "Böschung", False)
# --- Kai, Molen ---
KFL = np.array([kai(0, 0), kai(KL, 0), kai(KL+4, 40), kai(KL-20, 58), kai(-6, 58), kai(-10, 20)]); fl(KFL, "#c9bfa6", "K-03 Kai, Betonstein", P["grau2"], .8)
WM = np.array([kai(3, 0), kai(0, -128), kai(60, -168), kai(250, -165)]); PIER = np.array([kai(KL-60, 0), kai(KL-62, -150)]); PIER = np.array([q1(964.3, 538.7)+kn*28, q1(972.9, 554.5)])
zug(weich(WM, 2), KON, 13, "K-03 Westmole"); zug(weich(WM, 2), "#b9ae98", 11); kreis(WM[-1], 4, "#f4f1ea", "K-03 Molenfeuer", f' stroke="{P["rot"]}" stroke-width="2"')
zug([kai(0, 0), kai(KL, 0)], KON, 5, "K-03 Kaikante, 450 m"); zug([kai(0, 0), kai(KL, 0)], "#b9ae98", 3.6); zug(PIER, KON, 11, "K-03 Fähranleger"); zug(PIER, "#d8d2c0", 9.4)
fl(np.array([kai(24, 18), kai(40, 18), kai(40, -26), kai(24, -26)]), "#b9ae98", "K-03 Slipanlage für kleinere Boote", KON, .8); [zug([kai(x, 17), kai(x, -25)], KON, .5) for x in (29, 35)]
# --- Straßen ---
BET, SAND = "#cfc9ba", "#e4d3a0"; RANG = sorted(S.items(), key=lambda kv: kv[1]["hb"]); farbe = lambda v: BET if "Betonstein" in v["art"] else SAND
KREUZ = []
for n, v in S.items():                                          # Deichscharten im Osten am Hafen, sonst Überwege
    for p in v["ast"]:
        vor = -99.
        for s in np.arange(0, lang(p), 2.):
            if (n not in BAUS or s < 900 or s > lang(p)-900) and abst(bei(p, s)[0], DEICH) < 1.6:
                if s-vor > 60: c, u = bei(p, s); KREUZ.append((n, c, u))
                vor = s
for n, c, u in KREUZ:
    if n in ("Muschelweg", "Hafengasse"): fl(re_(c, u, DB+3, 9), "#a99f8c", f"Deichscharte {n}", KON, .8)
    else: fl(re_(c, u, DB+3, 7), "#c9bf97", f"Überweg über den Deich, {n}", "#7f9a62", .6)
for n, v in RANG:
    for p in v["ast"]: zug(p, KON, 2*v["hb"]+.3, "", ' stroke-linecap="round"')
for n, v in RANG:
    for p in v["ast"]: zug(p, "#e3dcc8" if v["hb"] > 1.5 else SAND, 2*v["hb"]-.3, "", ' stroke-linecap="round"')
for n, v in RANG:
    for p in v["ast"]: zug(p, farbe(v), v["fb"], f'{v["art"]} {v["fb"]} m, {n}'.replace(".", ","), ' stroke-linecap="round"')
for n, c, u in KREUZ:
    if n in ("Muschelweg", "Hafengasse"): [zug([c+quer(u)*k*4.6-u*6, c+quer(u)*k*4.6+u*6], KON, 1.6, "Torpfosten der Deichscharte") for k in (-1, 1)]
# --- Kirchhof, Schule, Wehr, Bauhof, Landeplatz ---
fl(KIH, "#b2c592", "K-27 Kirchhof mit Friedhof", P["grau2"], .8); kw = lambda x, y: KIH.mean(0)+uK*x+nK*y
zug([cK+nK*2, KC-nK*4], "#e2d6b4", 2.4, "K-27 Weg zur Kirche"); rg = np.random.default_rng(11)
sam([re_(kw(x, y), nK, 1.1, .6) for x in np.arange(-52, 53, 5.) for y in np.arange(20, 52, 7.) if rg.random() < .78 and np.hypot(*(kw(x, y)-KC)) > 17], 'fill="#d9d2c0" stroke="#7a766a" stroke-width=".25"', "Grabsteine")
for x in (-56, -36, 36, 56): baum(kw(x, -50), 3.4); baum(kw(x, 52), 3)
fl(SUG, "#aecb84", "K-28 Schulhof und Spielwiese", P["grau2"], .5); fl(re_(SU["mitte"]+SU["n"]*14, SU["u"], 40, 14), "#cfc9ba", "K-28 Pausenhof"); fl(FEH, "#c9c4b6", "K-29 Hof des Feuerwehrhauses", P["grau2"], .5); fl(re_(FE["mitte"]-FE["n"]*11, FE["u"], 20, 8.6), "#c9c4b6", "K-29 Ausfahrt")
fl(BHH, "#c9c4b6", "Bauhof, Lagerhof", P["grau2"], .5); sam(SCH, f'fill="#8d6b4a" stroke="{KON}" stroke-width=".4"', "Bauhof, Remisen")
fl(LPL, "#bcd394", "freie Fläche, Landeplatz für den Hubschrauber", P["grau2"], .8); zug(np.vstack([LPL.mean(0)+11*A(np.cos(t), np.sin(t)) for t in np.linspace(0, 2*np.pi, 33)]), P["papier"], 1.2); txt(LPL.mean(0)+A(0, 4.6), "H", 13, farbe=P["papier"], fett=True, halo=False)
# --- Gebäude ---
BUNT = [("#b8493a", "Rot"), ("#d09a35", "Ocker"), ("#4f7fa8", "Blau"), ("#6f9a5c", "Grün")]; alle = [e for e in HAEUSER if e["art"] == "haus"]; rc = np.random.default_rng(4)
for i, e in enumerate(alle):                                     # Nachbarn haben nie dieselbe Farbe
    if "farb" not in e: nb = sorted((f for f in alle if f is not e and "farb" in f), key=lambda f: np.hypot(*(f["mitte"]-e["mitte"])))[:2]; e["farb"] = int(rc.choice([k for k in range(4) if k not in {f["farb"] for f in nb}]))
F = dict(station="#a8553f", backstein="#a8664c", kirche="#a5523c", schule="#a8664c", wehr="#9c3126", hof="#a99b80", container="#c9a24a", bude="#e3b51e")
gruppe(f'stroke="{KON}" stroke-width=".4"')
for e in HAEUSER:
    nm = (f'{e["kn"]} ' if e.get("kn") else "")+(f'Haus mit Reetdach, {BUNT[e["farb"]][1]}' if e["art"] == "haus" else "Gebäude")+(f', {e["name"]}' if "name" in e else ""); w(f'<!-- {nm}, {e["str"]} {e["nr"]} --><path d="{pf(e["haus"])}" fill="{BUNT[e["farb"]][0] if e["art"] == "haus" else F[e["art"]]}"/>')
for h, f, t in BUDEN: w(f'<!-- K-25 Hummerbude {t} --><path d="{pf(h)}" fill="{f}"/>')
ende()
REET = [re_(e["mitte"], e["u"] if e["art"] != "kirche" else O_, *(np.array([np.hypot(*(e["haus"][0]-e["haus"][1])), np.hypot(*(e["haus"][1]-e["haus"][2]))])-(2.6, 2.6))) for e in HAEUSER if e["art"] in ("haus", "kirche", "schule", "wehr")]
sam(REET, 'fill="#8f7d5c" stroke="#6b5a3a" stroke-width=".25"', "Reetdächer"); sam([[h[0:2].mean(0)*0+(h[0]+h[3])/2, (h[1]+h[2])/2] for h in REET], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".4"', "Dachfirste", False)
fl(re_(KC, O_, 3.4, 3.4), "#5f8f86", "K-27 Dachreiter, Kupfer", KON, .4)
for k in (-6.5, 0, 6.5): zug([FE["mitte"]-FE["n"]*6.5+FE["u"]*(k-2), FE["mitte"]-FE["n"]*6.5+FE["u"]*(k+2)], P["papier"], 1.3, "K-29 Tor zum Deichweg")
# --- Schiffe ---
sch = lambda c, r, l, b: np.array([c-r*l/2-quer(r)*b/2, c+r*l*.2-quer(r)*b/2, c+r*l/2, c+r*l*.2+quer(r)*b/2, c-r*l/2+quer(r)*b/2])
kr = kai(338, -5.4); fl(sch(kr, ku, 23.1, 6), "#f4f1ea", "K-26 Seenotrettungskreuzer, 23,1 x 6,0 m", P["rot"], .9); fl(re_(kr+ku*1.5, ku, 8, 4.2), P["rot"], "Deckshaus"); fl(sch(kr-ku*7.6, ku, 7, 2.4), "#e0562f", "Tochterboot, 7 m", KON, .3)
rk = np.random.default_rng(12); KUT = [(kai(58+i*16.8, -4.6), ku*rk.choice([-1, 1]), rk.uniform(11, 15), 4.4) for i in range(13)]
sam([sch(*b) for b in KUT], f'fill="#d8a04a" stroke="{KON}" stroke-width=".4"', "Fischkutter, gut ein Dutzend"); sam([re_(c-r*l*.16, r, l*.2, b*.6) for c, r, l, b in KUT], f'fill="{P["papier"]}" stroke="{KON}" stroke-width=".25"', "Ruderhäuser")
pu = ein(PIER[1]-PIER[0]); pq = quer(pu); FQ = PIER[1]-pu*40; fs = 1 if (pq@ku) < 0 else -1; FF = FQ+pq*fs*(5.5+3.8); fl(sch(FF, pu, 35.5, 7), "#f4f1ea", "Personenfähre Bakenoog I, 35,5 x 7 m", KON, .7); fl(re_(FF-pu*2, pu, 17, 5), "#d8d2c0", "Aufbau", KON, .4); fl(re_(FQ-pu*28, pu, 3, 3), P["rot"], "Kran für die Gepäckcontainer", KON, .3)
zug(np.vstack([FF+pu*30, PIER[1]+pu*30+pq*fs*8, A((19480, 14760), (19900, 15010), (20650, 15480))]), "#e6f0f7", 5, "Personenfähre nach Norderhavn", ' stroke-dasharray="34 24" stroke-opacity=".85"')
zug(weich([PIER[1]+pu*20, A(19620, 14640), A(20150, 14050), A(20420, 13100), A(20380, 12250), A(20230, 11800), A(19950, 11700), A(19720, 11850), A(19740, 12120), A(19880, 12205), A(20120, 12215), A(20352, 12193)], 2), "#e6f0f7", 2.6, "Kutterrundfahrt um die Bakenplate, nur im Sommer", ' stroke-dasharray="10 14" stroke-opacity=".7"')
# --- Bakenplate ---
fl(PLATE, "#cdbf8f", "Bakenplate, bei jeder Flut überspült", "#b8a878", 3, ' stroke-dasharray="26 16" fill-opacity=".7"')
for r, f, n in ((14, "#8f8b80", "K-01 Senkkasten-Fundament"), (6.4, "#2a2622", "K-01 schwarzer Fuß"), (5.4, P["papier"], "K-01 Turm"), (4, P["rot"], ""), (2.4, P["papier"], ""), (1.4, "#5f8f86", "K-01 Laterne, Kupfer")): kreis(LT, r, f, n, f' stroke="{KON}" stroke-width=".5"')
# --- Strandkörbe, Bänke, Laternen, Bäume ---
rs = np.random.default_rng(21); KO_ = [re_(q, ein(A(1, -.8)), 2, 1.6) for q in (q1(934, 342)+rs.uniform(-1, 1, 2)*A(190, 190) for _ in range(420)) if innen(q, STRAND) and abst(q, KUESTE) > 25 and abst(q, IN) > 8 and not innen(q, DEICH) and abst(q, DEICH) > 24]
sam(KO_, f'fill="{P["papier"]}" stroke="{P["fachwerk"]}" stroke-width=".4"', "Strandkörbe")
LAMP = [re_(c+quer(u)*(v["hb"]-.4)*(1 if i % 2 else -1), u, .8, .8) for n, v in S.items() if n not in BAUS for p in v["ast"] for i, s in enumerate(np.arange(12, lang(p)-4, 36.)) for c, u in (bei(p, s),)]
sam(LAMP, f'fill="{P["schwarz"]}"', "Laternen der 1970er Jahre")
gruppe(f'fill="{P["gruen"]}" fill-opacity=".72"'); w("<!-- Bäume und Sträucher -->"); [w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}"/>') for q, r in BAUM]; ende()
# --- Hausnummern ---
HNR = []; gruppe(f'font-size="4.4" text-anchor="middle" fill="{P["papier"]}"'); w("<!-- Hausnummern -->")
for e in HAEUSER:
    c = e["mitte"]; HNR.append([round(float(c[0])), round(float(c[1])), e["nr"], e["str"]]); q = c+(A(0, 4.6) if e["art"] == "kirche" else A(0, 1.5)); w(f'<text x="{q[0]:.1f}" y="{q[1]:.1f}"'+(' font-size="2.6"' if e["art"] in ("bude", "container") else "")+f'>{e["nr"]}</text>')
ende()
# ============================================================ Haltestellen ============================================================
HALT = {"Fähranleger": (PIER[0]+pu*36, "Hafengasse, auf dem Fähranleger am Eingangsgebäude", ["Personenfähre Norderhavn–Bakendorp"], [])}
for n, (q, l_, *_) in HALT.items(): kreis(q, 7, P["papier"], f"Haltestelle Bakendorp, {n}", f' stroke="{P["rot"]}" stroke-width="2.2"'); txt(q+A(0, 3), "H", 8.4, farbe=P["rot"], fett=True, halo=False)
# --- Beschriftung ---
wi = lambda u: (lambda a: a-180 if a > 90 else a+180 if a <= -90 else a)(float(np.degrees(np.arctan2(u[1], u[0]))))
for n, v in S.items():
    g = 11 if n == "Deichweg" else 34 if n == "Strandweg" else 14 if n in BAUS else 8.6
    for p in v["ast"]:
        L = lang(p); k = max(1, int(L//(1500 if n == "Strandweg" else 420 if g > 9 else 340)))
        for j in range(k):
            if L < len(n)*g*.6: continue
            s = L*(j+.5)/k; q, u = bei(p, s); r_ = np.radians(wi(u)); ab = g*.32 if n not in BAUS else g*1.0; txt(q+A(-np.sin(r_), np.cos(r_))*ab, n, g, wi(u), kursiv=True)
for n, (q, *_) in HALT.items(): txt(q+A(12, 6), n, 11, farbe=P["rot"], fett=True, anker="start")
for e in HAEUSER:
    if "name" not in e: continue
    kurz = e["name"].split(",")[0].replace(" Bakendorp", "").replace(" am Fähranleger", "").replace(" Dr. Momsen", "").replace("Wasserrettung", "Rettungsquad"); t = abs((e["haus"]-e["mitte"])@S_).max(); r_ = kurz in ("Hummerbuden", "Eingangsgebäude")
    if e.get("lose") or kurz == "Eingangsgebäude": q = e["mitte"]+(e["n"]*16 if e.get("lose") else ku*12); re = (e["n"] if e.get("lose") else ku)[0] > 0; txt(q+A(0, 2.2), kurz, 6.6, fett=True, anker="start" if re else "end"); continue
    txt((BUDEN[2][0].mean(0) if kurz == "Hummerbuden" else e["mitte"])+(A(0, t+8) if kurz in ("Rettungsquad", "Eingangsgebäude") else A(0, -t-2.6-(9 if kurz == "Hummerbuden" else 0))), kurz, 4 if kurz == "Rettungsquad" else 6.6, fett=True)
for q, s, g in ((kai(180, -80), "Inselhafen", 26), (LT+A(0, 74), "Leuchtturm Bakenplate", 36), (LT+A(0, 112), "bei jeder Flut überspült", 26), (KIH.mean(0)+nK*38, "Friedhof", 9), (LPL.mean(0)+A(0, 26), "freie Fläche, Landeplatz", 8), (kr-kn*13, "Seenotrettungskreuzer", 6.6), (FF+pq*fs*24, "Bakenoog I", 7), (q1(942, 326), "Badestrand", 22)): txt(q, s, g, fett=True)
for q, s, g, a_, f in ((q1(480, 487), "Salzwiesen", 120, 3, None), (q1(1018, 362), "Salzwiesen", 24, 62, None), (q1(865, 568), "Salzwiesen", 22, -3, None), (q1(250, 408), "Dünen", 60, 2, None), (q1(560, 558), "Dünen", 60, 0, None), (q1(1046, 340), "Dünen", 36, 60, None), (q1(420, 575), "Sandstrand", 60, 0, None), (q1(420, 396), "Sandstrand", 60, 4, None), (q1(1034, 296), "Sandstrand", 36, 42, None), (bei(DEICH, 250)[0], "Deich", 17, wi(bei(DEICH, 250)[1]), None),
                       (A(14600, 12500), "offene See", 190, 0, "#e6f0f7"), (A(14300, 15170), "Lundsee", 150, 0, "#e6f0f7"), (A(20160, 15130), "Personenfähre nach Norderhavn", 34, 32, "#e6f0f7")): txt(q, s, g, a_, f, kursiv=True, halo=f is None)
txt(A(18330, 13385), "Bakendorp", 64, -24, fett=True)
txt(A(11800, 11850), "Bakenoog", 220, fett=True, anker="start", halo=True); txt(A(11810, 11965), "700 Einwohner, alle in Bakendorp · autofrei", 78, anker="start")
ende()
# --- Leiste ---
y0 = VB[1]+VB[3]; w(f'<rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="{LEI}" fill="{P["papier"]}" stroke="{KON}" stroke-width="6"/>')
for k, (f, t) in enumerate((("#b8493a", "Wohnhaus, bunt mit Reetdach"), ("#a8664c", "Backstein, öffentlich"), ("#aecb84", "Garten"), ("#b9cf94", "Pferdekoppel"), (BET, "Betonstein"), (SAND, "Sandweg"), ("#9dbb74", "Deich"), ("#a9c48b", "Salzwiese"), ("#e0d2a0", "Dünen"), ("#f1e2a6", "Sandstrand"), ("#cdbf8f", "Bakenplate"), ("#c9bfa6", "Kai"))):
    x, y = VB[0]+110+(k//3)*1180, y0+60+(k % 3)*125; w(f'<rect x="{x}" y="{y}" width="110" height="62" fill="{f}" stroke="{KON}" stroke-width="3"/>'); txt(A(x+140, y+50), t, 60, anker="start", halo=False)
x, y = VB[0]+5400, y0+230
for k in range(5): w(f'<rect x="{x+k*500}" y="{y}" width="500" height="42" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="3"/>')
txt(A(x, y-28), "0", 60, halo=False); txt(A(x+2500, y-28), "2.500 m", 60, halo=False); x = VB[0]+8600
fl(A((x, y0+70), (x+55, y0+270), (x, y0+230), (x-55, y0+270)), P["schwarz"], "Nordpfeil"); txt(A(x, y0+380), "N", 90, fett=True, halo=False)
w("</svg>")

# ============================================================ Register ============================================================
ORTN = "Bakendorp"; S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}
RN2 = lambda n: f"{n} ({ORTN})" if n in S_ALT else n
ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
for n, v in S.items(): K.reg["strassen"][RN2(n)] = dict(ort=ORTN, quelle="skript", art=v["art"], breite=v["fb"], verlauf=[ru_(p) for p in v["ast"]])
K.reg["wege"] = K.reg.get("wege", [])+[ru_(PIER)]
K.reg["hausnummern"] += [[x, y, n, RN2(s)] for x, y, n, s in HNR]
K.reg["oeffentlich"] += [dict(name=e["name"], nummer=e.get("kn", ""), adresse=f'{RN2(e["str"])} {e["nr"]}', x=round(float(e["mitte"][0])), y=round(float(e["mitte"][1])), ort=ORTN) for e in HAEUSER if "name" in e]
K.reg["beschriftungen"] += [[round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["name"]] for e in HAEUSER if "name" in e]+[[round(float(LT[0])), round(float(LT[1])), "Leuchtturm Bakenplate"]]
K.hal["haltestellen"] += [dict(ort=ORTN, name=n, lage=l_, x=round(float(q[0])), y=round(float(q[1])), linien=li, umstieg=um) for n, (q, l_, li, um) in HALT.items()]
for n_, x in (("Gesamtkarte_Bakenoog.svg", "\n".join(out)), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    from collections import Counter
    print(len(HAEUSER), Counter(e["art"] for e in HAEUSER), "doppelte Straßennamen", [n for n in S if n in S_ALT]); print(MELD); print("Deichquerungen", [(n, c.round()) for n, c, _ in KREUZ])
    for n, v in S.items(): print(f'  {n}: {sum(lang(p) for p in v["ast"]):.0f} m, {sum(1 for e in HAEUSER if e["str"] == n)} Gebäude')
    for e in HAEUSER:
        if "name" in e: print(f'  {e.get("kn", "")} {e["name"]}: {e["str"]} {e["nr"]}')
