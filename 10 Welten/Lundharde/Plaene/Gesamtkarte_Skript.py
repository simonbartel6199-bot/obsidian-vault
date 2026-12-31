#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 1: Langby (freigegeben, Simon, 30.12.2026).

Maßstab 1 : 1, 1 Einheit = 1 Meter. Nullpunkt oben links = Nullpunkt der Landschaftskarte, Norden oben;
ganzes Blatt 47.240 x 51.250. Jeder Ort ist ein Ausschnitt dieses Blatts.
Straßenachsen, Ortsumriss, Fluss und Bahn stammen aus Langby_Ortsplan (Einheit / 0,3105 + 11688 / 19020),
die Landstraßen aus der Landschaftskarte (Einheit / 0,02117).
Kein ungebundener Zufall: eigener fester Startwert je Ort, jeder Lauf zeichnet dasselbe.

Aufruf:  python3 Gesamtkarte_Skript.py [Zielordner]
schreibt Gesamtkarte_Langby.svg neben das Skript und Strassenregister.json, Haltestellen.json nach ../Werkzeuge
(mit Zielordner alles dorthin, zum Probieren); danach: python3 ../Werkzeuge/strassenregister.py pruefen und schreiben
"""
import json, os, sys
import numpy as np

ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
WERK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ZIEL, "..", "Werkzeuge")
STAND = "2026-12-30"
P = dict(gruen="#5f8a4a", hellgruen="#8fa87a", fachwerk="#5a3521", ziegel="#c07a52", wasser="#2f6b9e", kontur="#2a2622",
         schwarz="#1a1a1a", grau="#5a584f", grau2="#7a766a", papier="#f4f1ea", weg="#cbbfa2", bau="#5c5442", rot="#8a1216")
out, HN, STR, OEFF = [], [], {}, []
A = lambda *p: np.array(p, float)
def w(s): out.append(s)
def d(p, zu=True): return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in p) + (" Z" if zu else "")
def fl(p, fill, komm="", rand=None, sw=0.4, extra=""):
    w((f"<!-- {komm} -->" if komm else "") + f'<path d="{d(p)}" fill="{fill}"' +
      (f' stroke="{rand}" stroke-width="{sw}"' if rand else "") + f"{extra}/>")
def zug(p, col, sw, komm="", extra=""):
    w((f"<!-- {komm} -->" if komm else "") + f'<path d="{d(p, False)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round"{extra}/>')
def kreis(c, r, fill, komm="", extra=""):
    w((f"<!-- {komm} -->" if komm else "") + f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r:.1f}" fill="{fill}"{extra}/>')
def txt(c, s, g, rot=0, farbe=None, fett=False, kursiv=False, halo=True, anker="middle"):
    t = f' transform="rotate({rot:.1f} {c[0]:.1f} {c[1]:.1f})"' if abs(rot) > .05 else ""
    h = f' stroke="{P["papier"]}" stroke-width="{g*.22:.2f}" paint-order="stroke" stroke-linejoin="round"' if halo else ""
    w(f'<text x="{c[0]:.1f}" y="{c[1]:.1f}" font-size="{g}" text-anchor="{anker}" fill="{farbe or P["kontur"]}"{h}'
      f'{" font-weight=\"bold\"" if fett else ""}{" font-style=\"italic\"" if kursiv else ""}{t}>{s}</text>')
def ein(v): return v / np.hypot(*v)
def quer(u): return A(-u[1], u[0])                       # rechts der Laufrichtung (y nach unten)
def re_(c, u, l, b): n = quer(u); return np.array([c+u*l/2+n*b/2, c-u*l/2+n*b/2, c-u*l/2-n*b/2, c+u*l/2-n*b/2])
def lang(p): return float(np.sum(np.hypot(*np.diff(p, axis=0).T)))
def bei(p, s):
    for a, b in zip(p[:-1], p[1:]):
        L = np.hypot(*(b-a))
        if s <= L: return a+(b-a)*s/L, (b-a)/L
        s -= L
    return b, (b-a)/L
def stueck(p, s0, s1): return np.array([bei(p, s)[0] for s in np.arange(s0, s1, 8)] + [bei(p, s1)[0]])
def innen(q, poly):
    x, y = q; r = False
    for (x1, y1), (x2, y2) in zip(poly, np.roll(poly, -1, 0)):
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: r = not r
    return r
def abst(q, p):
    a, b = p[:-1], p[1:]; v = b-a; t = np.clip(((q-a)*v).sum(1)/(v*v).sum(1), 0, 1); return float(np.min(np.hypot(*(a+v*t[:, None]-q).T)))
def lage(p, q):                                          # Weglänge des Punktes auf p, der q am nächsten liegt
    a, b = p[:-1], p[1:]; v = b-a; L = np.hypot(*v.T); t = np.clip(((q-a)*v).sum(1)/(L*L), 0, 1); k = int(np.argmin(np.hypot(*(a+v*t[:, None]-q).T)))
    return float(L[:k].sum()+t[k]*L[k])
_MR = {}
def _mr(p):
    k = id(p)
    if k not in _MR: x, y = p.T; cx, cy = (x.min()+x.max())/2, (y.min()+y.max())/2; _MR[k] = (cx, cy, float(np.hypot(x-cx, y-cy).max()), p)
    return _MR[k]
def stoss(p, q):                                         # überschneiden sich zwei konvexe Flächen?
    a, b = _mr(p), _mr(q)
    if (a[0]-b[0])**2+(a[1]-b[1])**2 >= (a[2]+b[2])**2: return False
    for r in (p, q):
        for a, b in zip(r, np.roll(r, -1, 0)):
            n = quer(b-a); x, y = p@n, q@n
            if x.max() <= y.min() or y.max() <= x.min(): return False
    return True

# ======================================================== Stufe 1 (freigegeben 30.12.2026): Langby ========================================================
rng = np.random.default_rng(1322)
UMRISS = A((14377.2, 20636.7), (14241.9, 20459.6), (13768.5, 20118.2), (13446.5, 20018.4), (13114.7, 20053.8), (12509.3, 20340.5), (12229.1, 20675.4),
           (12167.9, 21039.3), (12241.9, 21277.6), (12419.1, 21441.9), (12760.5, 21538.5), (13997.2, 21625.5), (14219.4, 21425.8), (14419.1, 20962.0), (14425.5, 20910.5))
KERN, KA, KB = A(13314, 20869), 386.0, 290.0            # Innendorf, Ellipse aus dem Ortsplan
kern = lambda q: ((q[0]-KERN[0])/KA)**2+((q[1]-KERN[1])/KB)**2 < 1
LS = A((12229.7, 20815.5), (12384.3, 20819.4), (12538.9, 20825.2), (12693.5, 20831.9), (12848.1, 20840.3), (13002.7, 20849.3), (13157.2, 20859.0),
       (13311.8, 20869.0), (13466.4, 20878.9), (13621.0, 20888.6), (13775.3, 20897.6), (13929.9, 20905.7), (14084.5, 20912.8), (14239.0, 20918.2), (14393.6, 20922.4))
G_ = [((12346.3, 20799.1), (12352.4, 20567.2), (12345.3, 20837.7), (12331.8, 21330.1)), ((12462.2, 20802.9), (12475.8, 20416.5), (12460.9, 20841.3), (12441.0, 21420.6)),
      ((12578.5, 20807.4), (12598.5, 20324.7), (12576.9, 20846.1), (12551.4, 21454.1)), ((12694.4, 20812.6), (12720.5, 20272.2), (12692.5, 20851.2), (12662.9, 21469.0)),
      ((12810.4, 20818.7), (12842.9, 20211.0), (12808.5, 20857.4), (12775.3, 21474.8)), ((12926.3, 20825.2), (12962.4, 20208.1), (12924.4, 20863.8), (12888.3, 21481.2)),
      ((13042.6, 20832.2), (13080.3, 20215.2), (13040.0, 20870.9), (13002.0, 21488.0)), ((13158.5, 20839.6), (13197.8, 20222.6), (13156.0, 20878.3), (13116.7, 21495.4)),
      ((13274.5, 20847.1), (13314.4, 20230.0), (13271.9, 20885.7), (13231.6, 21502.8)), ((13390.4, 20854.8), (13430.4, 20237.7), (13387.8, 20893.1), (13347.6, 21510.2)),
      ((13506.0, 20862.2), (13545.6, 20245.1), (13503.8, 20900.8), (13464.5, 21517.9)), ((13622.0, 20869.3), (13660.0, 20252.2), (13619.7, 20907.9), (13581.7, 21525.0)),
      ((13737.9, 20876.4), (13773.7, 20259.0), (13735.7, 20914.7), (13699.9, 21532.1)), ((13853.9, 20882.5), (13886.7, 20265.1), (13851.6, 20921.1), (13818.4, 21538.5)),
      ((13969.5, 20888.3), (13996.9, 20318.9), (13967.5, 20926.9), (13937.9, 21544.6)), ((14085.4, 20893.4), (14106.4, 20391.7), (14083.8, 20932.1), (14058.7, 21530.5)),
      ((14201.0, 20897.9), (14215.9, 20472.8), (14199.8, 20936.3), (14183.0, 21419.4)), ((14317.0, 20901.2), (14324.7, 20611.6), (14316.0, 20939.8), (14310.2, 21152.4))]
RN = lambda s: "Bahnhofsgasse (Langby)" if s == "Bahnhofsgasse" else s   # im Register mit Ort, Nesborg hat auch eine
gname = lambda i: "Bahnhofsgasse" if i == 13 else f"{i}. Gasse"
BARDAU = A((11430.4, 21854.1), (12203.3, 21744.6), (13040.7, 21615.8), (13942.4, 21654.5), (14844.2, 21718.9), (15295.1, 21699.5))
for _ in range(2):                                       # Fluss weich gezogen (Eckenschnitt), Lage bleibt
    BARDAU = np.vstack([BARDAU[:1]] + [np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(BARDAU[:-1], BARDAU[1:])] + [BARDAU[-1:]])
GAS = {}                                                 # Nummer -> (Nordast, Südast), jeweils von der Langen Straße nach außen
for i, (a, b, c, e) in enumerate(G_, 1):
    mitte = (A(*a)+A(*c))/2
    GAS[i] = [np.array([mitte, b]), np.array([mitte, e])]
bardau_y = lambda x: float(np.interp(x, BARDAU[:, 0], BARDAU[:, 1]))
# Ufer der breiten Bardau (Simon, 31.12.2026: breit wie auf der Landschaftskarte): Nordufer am Haus Rickmers, Südufer nach der Landschaftskarte
def weich(p, n=2):
    for _ in range(n): p = np.vstack([p[:1]] + [np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p[:-1], p[1:])] + [p[-1:]])
    return p
NORDUFER = np.vstack([weich(A((11400, 21440), (11950, 21575), (12180, 21600), (12330, bardau_y(12330)-13), (12400, bardau_y(12400)-13))), BARDAU[BARDAU[:, 0] > 12400]-A(0, 13)])
SUEDUFER = weich(A((15300, 22446), (14535, 22338), (14218, 22230), (13590, 22220), (13222, 22140), (12844, 22163), (12357, 22362), (11507, 22102), (11400, 22104)))
FLUSS = np.vstack([NORDUFER, SUEDUFER])
GAS[2][1] = np.vstack([GAS[2][1], [12430.0, bardau_y(12430)-46]])     # Stichweg zur Bardau wegen K-45 Haus Rickmers
LAND = A((16060, 20690), (13935, 19934), (11653, 19022))             # Landstraße Reetum – Westen (Landschaftskarte)
t_ = (13790-11653)/(13935-11653); ANSCHL = A(13790, 19022+(19934-19022)*t_)
ZUF = np.array([GAS[13][0][-1], ANSCHL])                              # Anschluss an die Landstraße (Landschaftskarte: Stich in den Ort)
OST = A((14394, 20922), (14860, 21060))                               # K 216 zur B 1 und nach Reetum
WEST = A((12229.7, 20815.5), (12120, 20790), (11223, 20161+0))        # Straße nach Westen
BAHN = A((13749.2, 21113.4), (13942.4, 21242.2), (14328.9, 21467.7), (14586.6, 21596.5), (14900, 21668), (15300, 21650))
EINW = 2200

REIHE = {}                                               # (Straße, Ast, Seite) -> [(s, Mitte des Hauses, Angaben)]
FEST, HAEUSER, NEBEN, BAEUME, GRUND = [], [], [], [], []
def setze(str_, ast, seite, s, haus, **k):
    e = dict(s=s, haus=haus, mitte=haus.mean(0), **k); REIHE.setdefault((str_, ast, seite), []).append(e); HAEUSER.append(e); FEST.append(haus); return e
def frei(p, gleis=16, weg=3.5):
    c = np.vstack([p, p.mean(0)])
    for q in c:
        if abst(q, BAHN) < gleis: return False
        for i in GAS:
            if abs(q[0]-GAS[i][0][0][0]) < 70 and any(abst(q, g) < weg for g in GAS[i]): return False
    return not any(stoss(p, f) for f in FEST)
def nahe(p, seite_l, ast, laenge):                       # Punkt und Richtungen an einer Straße
    c, u = bei(p, ast); return c, u, quer(u)*seite_l

# --- Lange Straße: Zählung ab 9. Gasse (Ortskern, an der Kirche), Westast und Ostast ---
s9 = lage(LS, GAS[9][0][0])
LW, LO = stueck(LS, 0, s9)[::-1], stueck(LS, s9, lang(LS))
HALB = 5.5                                               # halbe Breite der Langen Straße: 6,5 m Pflaster, je 2,25 m Gehweg

# Schifferkirche K-07: 28 x 11 m, Westturm; nördlich der Langen Straße, Nr. 12 westlich der 9. Gasse
skir = 68.0; c0, u0 = bei(LW, skir); nn = quer(u0)        # nach Westen gehend liegt rechts = Norden
uo = -u0                                                  # nach Osten
KH = re_(c0+nn*(HALB+20.5), uo, 42, 39)                   # Kirchhof 42 x 39 m
kc = c0+nn*(HALB+17)
SCHIFF, CHOR, TURM = re_(kc+uo*.5, uo, 15, 11), re_(kc+uo*11, uo, 6, 7.4), re_(kc-uo*10.5, uo, 7, 7)
setze("Lange Straße", 0, 1, skir, SCHIFF, art="kirche", kn="K-07", name="Schifferkirche"); FEST.append(KH)
ANGER = re_(c0+nn*(HALB+42+45), uo, 62, 88); FEST.append(ANGER)       # Anger 62 x 88 m

def traufe(c, u, n, br, ti, giebel): return dict(first=(c-n*ti/2, c+n*ti/2) if giebel else (c-u*br/2, c+u*br/2))
def dicht(p, ast, seite, s0, s1, name):                  # Fachwerkreihe, Haus an Haus, Giebel und Traufe im Wechsel
    s, k = s0, 0
    while s < s1-6:
        br = float(rng.choice([7.8, 8.2, 8.6, 9.0, 9.6])); ti = float(rng.uniform(11.5, 14.5))
        if s+br > s1+.5: break
        c, u = bei(p, s+br/2); n = quer(u)*seite; hc = c+n*(HALB+1.6+ti/2); h = re_(hc, u, br-.35, ti)
        if any(stoss(h, f) for f in FEST) : s += 2; continue
        g = k % 2 == 0
        e = setze(name, ast, seite, s+br/2, h, art="fachwerk", **traufe(hc, u, n, br, ti, g))
        e["utlucht"] = re_(c+n*(HALB+1.1), u, 2.6, 1.1); e["bank"] = re_(c+n*(HALB+.45)+u*2.9, u, 1.5, .4) if k % 3 == 0 else None
        nb = re_(hc+n*(ti/2+9+rng.uniform(0, 5)), u, 5, 4)
        if k % 2 and not any(stoss(nb, f) for f in FEST): NEBEN.append(nb); FEST.append(nb)
        s += br; k += 1
def villa(p, ast, seite, s, name, br=None, ti=None, vor=None):       # Backsteinhaus im Garten
    c, u = bei(p, s); n = quer(u)*seite
    br = br or rng.uniform(10.5, 13.5); ti = ti or rng.uniform(9, 11.5); vor = vor or rng.uniform(8, 15)
    dreh = np.radians(rng.uniform(-4, 4)); u2 = A(u[0]*np.cos(dreh)-u[1]*np.sin(dreh), u[0]*np.sin(dreh)+u[1]*np.cos(dreh))
    hc = c+n*(vor+ti/2+2); h = re_(hc, u2, br, ti)
    if not innen(hc, UMRISS) or not frei(h): return False
    setze(name, ast, seite, s, h, art="backstein", **traufe(hc, u2, quer(u2), br, ti, rng.random() < .3))
    nb = re_(hc+u*rng.choice([-1, 1])*(br/2+6)+n*rng.uniform(3, 14), u2, 6.5, 4.5)
    if frei(nb) and innen(nb.mean(0), UMRISS): NEBEN.append(nb); FEST.append(nb)
    for _ in range(int(rng.integers(2, 5))): BAEUME.append((hc+n*rng.uniform(9, 30)+u*rng.uniform(-22, 22), rng.uniform(2, 4)))
    return True

# feste Häuser an den Gassen -----------------------------------------------------------------------------------------
def an(i, ast, seite, s, br, ti, vor, **k):
    p = GAS[i][ast]; c, u = bei(p, s); n = quer(u)*seite; hc = c+n*(vor+ti/2); h = re_(hc, u, br, ti); return setze(gname(i), ast, seite, s, h, u=u, n=n, c=c, **k), hc, u, n
# K-37 Gerätehaus, 15. Gasse Nordast, Ostseite (nach Norden gehend rechts); Lage wie Ortsplan
GH, gc, gu, gn = an(15, 0, 1, 160, 21, 15, 15, art="wehr", kn="K-37", name="Gerätehaus")
GHA = re_(gc+gu*15.5+gn*1.5, gu, 10, 12); GHV = re_(gc-gn*15, gu, 30, 12.5); FEST += [GHA, GHV]
RA, rc, ru, rn = an(15, 0, 1, 118, 22, 13, 14, art="betrieb", name="Landmaschinen Rathje")      # 20 m Wand zu Wand vom Gerätehaus
FEST.append(re_(rc+rn*20, ru, 24, 24)); RAH = FEST[-1]; FEST.append(re_((gc+rc)/2, gu, 20, 14))      # Streifen zwischen Werkstatt und Gerätehaus bleibt frei
# K-36 Schifferschule, Bahnhofsgasse Südast, Westseite (nach Süden gehend rechts)
SC, sc, su, sn = an(13, 1, 1, 112, 30, 13, 9, art="schule", kn="K-36", name="Schifferschule")
SCH = re_(sc+sn*24, su, 40, 32); FEST.append(SCH)
# Bahnhof: Empfangsgebäude 24 x 9 m am Kopf der Gleise
bu = ein(BAHN[1]-BAHN[0]); bn = quer(bu)
bfc = BAHN[0]+bu*16-bn*16; BF = re_(bfc, bu, 24, 9)
setze(gname(13), 1, -1, 207, BF, art="bahnhof", name="Bahnhof"); BST = re_(BAHN[0]+bu*51.5, bu, 95, 6)
FEST += [re_(BAHN[0]+bu*50, bu, 118, 24), re_(BAHN[0]-bu*4-bn*14, bu, 16, 24)]
# K-45 Haus Rickmers an der Bardau, Ende der 2. Gasse
RI, ric, riu, rin = an(2, 1, -1, lang(GAS[2][1])-16, 12, 10, 9, art="backstein", kn="K-45", name="Haus Rickmers")
RIG = re_(ric-riu*13, riu, 7, 6.5); FEST.append(RIG); RI["first"] = (ric-riu*6, ric+riu*6)
NACHBAR = an(2, 1, -1, lang(GAS[2][1])-62, 12, 10, 9, art="backstein")[0]; NACHBAR["first"] = (NACHBAR["mitte"]-riu*6, NACHBAR["mitte"]+riu*6)
STEG = np.array([[ric[0]+4, bardau_y(ric[0])-14], [ric[0]+4, bardau_y(ric[0])-4]])
# Kfz-Werkstatt Bruhn am Westende der Langen Straße (Ortsrand)
cb, ub = bei(LW, lang(LW)-24); nb_ = quer(ub); BRc = cb+nb_*24; BR = setze("Lange Straße", 0, 1, lang(LW)-24, re_(BRc, ub, 20, 13), art="betrieb", name="Kfz-Werkstatt Bruhn"); FEST.append(re_(cb+nb_*12, ub, 24, 10))
# Sportplatz des Langbyer SV am Nordrand, 100 x 64 m, Zugang vom Nordende der 11. Gasse
SPu = ein(A(1, .06)); SPc = A(13440, 20138); SP = re_(SPc, SPu, 100, 64); SPA = re_(SPc, SPu, 112, 76); FEST.append(SPA)
SPH = re_(SPc+A(74, 34), SPu, 16, 9); setze(gname(11), 0, -1, 640, SPH, art="verein", name="Vereinsheim Langbyer SV")

# --- Reihen: Lange Straße ---
def schnitte(p):                                          # Lage der Gasseneinmündungen
    r = []
    for i in GAS:
        s = lage(p, GAS[i][0][0])
        if np.hypot(*(bei(p, s)[0]-GAS[i][0][0])) < 4: r.append((float(s), i))
    return sorted(r)
for ast, p in ((0, LW), (1, LO)):
    sch = [s for s, _ in schnitte(p)]
    if not sch or sch[0] > 3: sch = [0.]+sch
    gr = list(zip(sch, sch[1:]+[lang(p)]))
    for a, b in gr:
        for seite in (1, -1):
            if kern(bei(p, (a+b)/2)[0]):
                if ast == 0 and a == gr[0][0] and seite == 1: # zwischen 9. Gasse und Kirche genau fünf Häuser (2 bis 10)
                    x = skir-21-.3; br = (x-(a+5))/5
                    for k in range(5):
                        c, u = bei(p, a+5+br*(k+.5)); n = quer(u); ti = 12.5; hc = c+n*(HALB+1.6+ti/2)
                        e = setze("Lange Straße", ast, 1, a+5+br*(k+.5), re_(hc, u, br-.35, ti), art="fachwerk", **traufe(hc, u, n, br, ti, k % 2 == 0)); e["utlucht"] = re_(c+n*(HALB+1.1), u, 2.6, 1.1); e["bank"] = None
                    dicht(p, ast, seite, skir+21.5, b-5, "Lange Straße")
                else: dicht(p, ast, seite, a+5, b-5, "Lange Straße")
            else:
                n_ = 3 if b-a > 90 else max(1, int((b-a)//36))
                for k in range(n_): villa(p, ast, seite, a+(b-a)*(k+.5)/n_, "Lange Straße", vor=rng.uniform(9, 13))
# --- Reihen: Gassen ---
for i in GAS:
    for ast in (0, 1):
        p = GAS[i][ast]
        for seite in (1, -1):
            s = 46. if kern(bei(p, 10)[0]) else 62.
            while s < lang(p)-6:
                q = bei(p, s)[0]; k = kern(q)
                if k:                                      # Innendorf: dicht an der Gasse, Fachwerk
                    c, u = bei(p, s); n = quer(u)*seite; br, ti = rng.uniform(9.5, 12), rng.uniform(9, 11); hc = c+n*(3.4+ti/2); h = re_(hc, u, br, ti)
                    if frei(h, weg=2.6) and not stoss(re_(hc, u, br+3, ti), ANGER): setze(gname(i), ast, seite, s, h, art="fachwerk", **traufe(hc, u, n, br, ti, rng.random() < .4)); BAEUME.append((hc+n*rng.uniform(11, 22), rng.uniform(1.8, 3)))
                    s += rng.uniform(21, 27)
                else:
                    if i == 2 and ast == 1 and s > lang(p)-95: break
                    if not villa(p, ast, seite, s, gname(i)): s += 6; continue
                    s += rng.uniform(56, 68)

# --- Nummern: Rechts gerade, links ungerade, von der Langen Straße (bzw. der 9. Gasse) nach außen; der zweite Ast zählt weiter ---
for name in ["Lange Straße"]+[gname(i) for i in GAS]:
    basis = 0
    for ast in (0, 1):
        hoch = basis
        for seite, z in ((1, 2), (-1, 1)):
            nr = basis+z
            for e in sorted(REIHE.get((name, ast, seite), []), key=lambda e: e["s"]):
                e["nr"], e["str"] = str(nr), name; hoch = max(hoch, nr); nr += 2
        basis = hoch+hoch % 2
LADEN = {}
def finde(name, ast, seite, s): return min((e for e in REIHE[(name, ast, seite)] if e.get("art") == "fachwerk" and "name" not in e), key=lambda e: abs(e["s"]-s))
for nm, ast, seite, s in (("Laden Matzen", 0, -1, skir), ("Laden Jarchow", 0, 1, skir+26), ("Bäckerei Rine", 1, 1, 40), ("Kreissparkasse", 1, -1, 30), ("Hausarztpraxis Dr. Wilkens", 1, 1, 75), ("Dorfverein", 0, -1, 130), ("Haus Gosch", 0, -1, 30)):
    e = finde("Lange Straße", ast, seite, s); e["name"] = nm
    if e.get("bank") is None and nm == "Haus Gosch": c, u = bei(LW, e["s"]); e["bank"] = re_(c-quer(u)*(HALB+.45)+u*2.9, u, 1.5, .4)

# ============================================================ Zeichnen ============================================================
VB = (11950, 19780, 2700, 2720)
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+170}" font-family="Georgia, \'Times New Roman\', serif">')
w("<title>Gesamtkarte der Lundharde – Ausschnitt Langby</title>")
w("<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt Langby -->")
w(f'<rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]+170}" fill="#dfe7c8"/>')
rf = np.random.default_rng(1323); xs = np.arange(11700, 14900, 96.); ys = [19500, 19990, 20430, 20870, 21330, 21800, 22300, 22800]
for a, b in zip(ys[:-1], ys[1:]):                         # Flur: Marschgrünland und Äcker, durch Gräben getrennt
    for x in xs:
        f = rf.choice(["#dfe7c8", "#d3dfb6", "#dbe3bf", "#e6e0bd"], p=[.35, .3, .2, .15]); k = lambda x_, y_: (x_-(y_-20800)*.062, y_)
        fl([k(x, a), k(x+96, a), k(x+96, b), k(x, b)], f, "Feldstück 96 m breit mit Graben", "#93ab7c", 1.6)
fl(UMRISS, "#d9dcb6", "Ortsfläche Langby 2,78 km²", "#8fa87a", 2)
th = np.linspace(0, 2*np.pi, 73)[:-1]; fl(np.c_[KERN[0]+KA*np.cos(th), KERN[1]+KB*np.sin(th)], "#e2d6b8", "Innendorf 772 x 580 m, 0,35 km²")
fl(FLUSS, "#3d7fb0", "Fluss Bardau, rund 550 bis 700 m breit, 2 bis 3 m tief", P["hellgruen"], 12); fl(FLUSS, "#3d7fb0", "Ufer der Bardau", "#17466c", 1.5)
fl(KH, "#a9bb88", "Kirchhof 42 x 39 m", P["grau2"], .8); fl(ANGER, "#a4bd86", "Anger 62 x 88 m", P["gruen"], .5)
fl(SCH, "#d8c9a4", "K-36 Schulhof 40 x 32 m", P["grau2"], .5); fl(GHV, "#c9c4b6", "K-37 Aufstellfläche vor den Toren 30 x 12,5 m"); fl(RAH, "#cdc3a8", "Betriebshof Rathje 24 x 24 m", P["grau2"], .4)
fl(SPA, "#9db97c", "Sportplatz Langbyer SV, Anlage 112 x 76 m", P["gruen"], .8); fl(SP, "#86ab66", "Spielfeld 100 x 64 m", P["papier"], .7)
zug([SPc-quer(SPu)*32, SPc+quer(SPu)*32], P["papier"], .5); kreis(SPc, 9.15, "none", "", f' stroke="{P["papier"]}" stroke-width=".5"')
# Grundstücke im Außendorf: Hecken zwischen den Gärten
for (name, ast, seite), l in REIHE.items():
    if name == "Lange Straße": continue
    p = next(GAS[i][ast] for i in GAS if gname(i) == name); l = sorted((e for e in l if e["art"] in ("backstein", "wehr", "betrieb", "schule") and e["s"] < lang(p)-4), key=lambda e: e["s"])
    for a, b in zip([None]+l, l+[None]):
        s = (a["s"]+b["s"])/2 if a and b else b["s"]-28 if b else min(a["s"]+30, lang(p)-1)
        if a and b and b["s"]-a["s"] > 90: continue
        if s < 40: continue
        c, u = bei(p, s); n = quer(u)*seite; h = np.array([c+n*4, c+n*56])
        if not innen(h[1], UMRISS) or min(abst(q, BAHN) for q in (h[0], h.mean(0), h[1])) < 14 or any(stoss(re_(h.mean(0), n, 52, .8), f) for f in (KH, ANGER, SCH, RAH, GHV, GHA, SPA)+tuple(FEST[-0:0])): continue
        zug(h, "#7f9a62", .9, "Hecke zwischen zwei Gärten")
GR = np.array([ric-rin*13+riu*34, ric+rin*42+riu*20, ric+rin*42-riu*28, ric-rin*13-riu*28]); fl(GR, "#c9d6a0", "K-45 Garten Haus Rickmers bis ans Ufer", "#7f9a62", .9)
zug([ric+riu*5, STEG[0]], "#eadfbf", 1.4, "K-45 Gartenweg zum Steg")
# Straßen
def strasse(p, br, fuell, komm, rand=P["kontur"], r=.8): zug(p, rand, br+2*r, "", ' stroke-linecap="round"'); STRF.append((p, br, fuell, komm))
STRF = []
strasse(LAND, 6.5, "#ffe9a8", "Landstraße Reetum – Westen 6,5 m"); strasse(WEST, 6, "#ffe9a8", "Landstraße nach Westen 6 m"); strasse(ZUF, 5.5, "#ffe9a8", "Zufahrt von der Landstraße 5,5 m"); strasse(OST, 5.5, "#ffe9a8", "Straße nach Reetum, K 216, 5,5 m")
for i in GAS:
    for ast, p in enumerate(GAS[i]):
        zug(p, "#a9bb7c", 6.4, "", ' stroke-linecap="round"'); STRF.append((p, 4, "#eadfbf", f"Gasse 4 m, {gname(i)} {'Nordast' if ast == 0 else 'Südast'}, Sand mit Grasrand"))
strasse(np.array([SPH.mean(0), GAS[11][0][-1]]), 2.5, "#eadfbf", "Weg zum Sportplatz 2,5 m", "#a9bb7c")
zug(LS, P["kontur"], 12.2, "", ' stroke-linecap="round"'); zug(LS, "#d8d2c2", 11, "Gehwege der Langen Straße, je 2,25 m", ' stroke-linecap="round"')
for p, br, f, k in STRF: zug(p, f, br, k, ' stroke-linecap="round"')
zug(LS, P["papier"], 6.5, "Hauptstraße 6,5 m, Lange Straße, gepflastert", ' stroke-linecap="round"')
# Bahn
zug(BAHN, "#b5ada0", 5.5, "Bahnstrecke Reetum – Langby, eingleisig, elektrifiziert")
G2 = [BAHN[0]-bn*5.2, BAHN[0]+bu*108-bn*5.2, BAHN[0]+bu*165]; G1 = [BAHN[0]+bn*5.2, BAHN[0]+bu*108+bn*5.2, BAHN[0]+bu*165]
for g, n_ in ((G1, 1), (G2, 2)): zug(np.array(g), "#b5ada0", 4.6); zug(np.array(g), P["schwarz"], 1.435, f"Gleis {n_} im Bahnhof Langby"); zug(np.array(g), "#d8d2c2", .9)
rest = np.vstack([[BAHN[0]+bu*165], BAHN[1:]]) ; zug(rest, P["schwarz"], 1.435, "Streckengleis 1.435 mm"); zug(rest, "#d8d2c2", .9)
for s in np.arange(0, lang(BAHN), 55): q, u = bei(BAHN, s); kreis(q+quer(u)*(9.5 if s < 170 else 4), .5, P["schwarz"], "Fahrleitungsmast")
fl(BST, P["papier"], "Mittelbahnsteig 95 x 6 m", P["kontur"], .4)
for i in (14, 15, 16, 17):                                # Bahnübergänge
    g = GAS[i][1]; s = min(np.arange(0, lang(g), 1.), key=lambda s: abst(bei(g, s)[0], BAHN)); q, u = bei(g, s)
    fl(re_(q, u, 16, 5), "#cfc7b2", f"Bahnübergang {gname(i)}", P["rot"], .6)
# Gebäude
F = dict(fachwerk="#b9855c", backstein=P["ziegel"], betrieb="#8d8271", schule="#a65f3e", bahnhof="#a65f3e", wehr="#9c3126", verein="#8d8271")
for n_ in NEBEN: fl(n_, "#7a6f5c", "Nebengebäude", P["kontur"], .3)
for e in HAEUSER:
    a = e["art"]; ad = f'{e["str"]} {e["nr"]}'
    if a == "kirche": continue
    nm = f', {e["name"]}' if "name" in e else ""; kn = e.get("kn", ""); k = "Fachwerkhaus" if a == "fachwerk" else "Backsteinhaus" if a == "backstein" else "Gebäude"
    fl(e["haus"], F[a], f"{kn+' ' if kn else ''}{k}{nm}, {ad}", P["kontur"], .45 if a != "fachwerk" else .35)
    if "first" in e: zug(np.array(e["first"]), P["fachwerk"], .3)
    if e.get("utlucht") is not None: fl(e["utlucht"], "#e9d9bd", "Utlucht 2,6 x 1,1 m", P["kontur"], .2)
    if e.get("bank") is not None: fl(e["bank"], P["bau"], "Klönbank")
fl(GHA, "#b0574a", "K-37 Anbau Umkleide und Schulungsraum 10 x 12 m", P["kontur"], .4)
for k in (-1, 0, 1): fl(re_(gc-gn*7.3+gu*k*6.2, gu, 4.2, .9), P["papier"], "K-37 Tor", P["kontur"], .2)
fl(RIG, "#7a6f5c", "K-45 Garage, Proberaum 7 x 6,5 m", P["kontur"], .3); zug(STEG, P["bau"], 1.6, "K-45 Bootssteg 10 m")
q = STEG[-1]+A(5, 1.5); w(f'<!-- K-45 Boot Waarschip 725, 7,25 m --><ellipse cx="{q[0]:.1f}" cy="{q[1]:.1f}" rx="3.6" ry="1.25" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width=".3"/>')
fl(CHOR, "#a08f6a", "K-07 Chor, eingezogen", P["kontur"], .5); fl(SCHIFF, "#a08f6a", "K-07 Schifferkirche, gesamt 28 x 11 m, Reetdach, Lange Straße 12", P["kontur"], .6); fl(TURM, "#6f6a5c", "K-07 Westturm 7 x 7 m, 22 m hoch", P["kontur"], .6)
# Bäume, Linden, Laternen
_baumfrei = lambda b: not any(stoss(b, f) for f in FEST)
for q, r in BAEUME:
    if innen(q, UMRISS) and abst(q, BAHN) > 9 and _baumfrei(re_(q, A(1, 0), 1.2*r, 1.2*r)) and min((abst(q, g) for i in GAS if abs(q[0]-GAS[i][0][0][0]) < 70 for g in GAS[i]), default=99) > r+2.5: kreis(q, r, P["gruen"], "Gartenbaum", ' fill-opacity=".75"')
for x in np.linspace(-26, 26, 6):
    for y in (-40, 40): kreis(ANGER.mean(0)+uo*x+nn*y, 3.4, P["gruen"], "Baum am Anger", ' fill-opacity=".85"')
ms = [lage(LS, GAS[i][0][0]) for i in GAS]
for j, s in enumerate(np.arange(9, lang(LS)-4, 15.)):
    if min(abs(s-m) for m in ms) < 6: continue
    q, u = bei(LS, s)
    for v in (-1, 1): kreis(q+quer(u)*v*4.1, 1.25, P["gruen"], "Kopflinde", f' stroke="{P["kontur"]}" stroke-width=".25"')
for s in np.arange(16.5, lang(LS), 45.):
    q, u = bei(LS, s); kreis(q+quer(u)*(3.7 if int(s/45) % 2 else -3.7), .45, "#e0b93a", "Laterne", f' stroke="{P["kontur"]}" stroke-width=".2"')
for i, m in zip(GAS, ms):
    q, u = bei(LS, m)
    for v in (-1, 1): kreis(q+quer(u)*v*7.2+u*3.2, .45, "#e0b93a", "Laterne an der Einmündung", f' stroke="{P["kontur"]}" stroke-width=".2"')
# Hausnummern
for e in HAEUSER:
    c = e["mitte"]; eng = e["art"] == "fachwerk"
    txt(c+A(0, 1.2 if eng else 1.5), e["nr"], 3.4 if eng else 4.4, farbe=P["papier"] if e["art"] in ("wehr", "betrieb", "verein", "schule", "bahnhof") else P["schwarz"], halo=False)
    HN.append([round(float(c[0])), round(float(c[1])), e["nr"], RN(e["str"])])
# Haltestellen
qk, uk = bei(LW, 40); HALT = [("Schifferkirche", qk, "Lange Straße, an der 9. Gasse"), ("Schifferschule", bei(GAS[13][1], 85)[0], "Bahnhofsgasse, vor der Schule"), ("Bahnhof", bei(GAS[13][1], 186)[0], "Bahnhofsgasse, am Bahnhof")]
for n_, q, l in HALT:
    kreis(q, 4.6, P["papier"], f"Haltestelle Langby, {n_}", f' stroke="{P["rot"]}" stroke-width="1.6"'); txt(q+A(0, 1.9), "H", 5.4, farbe=P["rot"], fett=True, halo=False)
# Namen
def wi(u): a = np.degrees(np.arctan2(u[1], u[0])); return a-180 if a > 90 else a+180 if a <= -90 else a
for s in (150, 480, 860, 1290, 1700, 2060): q, u = bei(LS, s+58 if min(abs(s-m) for m in ms) < 40 else s); txt(q+A(0, 3), "Lange Straße", 9.5, wi(u), kursiv=True)
for i in GAS:
    for ast, p in enumerate(GAS[i]):
        for s in ([150, 420] if lang(p) > 480 else [150]):
            if s < lang(p)-30: q, u = bei(p, s); txt(q+A(2.6, 0), gname(i), 8.5, wi(u) if wi(u) < 0 else wi(u)-180, kursiv=True)
for q, s, g in ((KH.mean(0)-nn*-12, "Schifferkirche", 6.5), (ANGER.mean(0), "Anger", 9), (gc+gn*13+A(9, 0), "Gerätehaus", 7), (RAH.mean(0)+A(5, 2), "Rathje", 5.5), (SCH.mean(0), "Schifferschule", 5.2), (bfc-bn*13+bu*17, "Bahnhof", 8), (SPc-A(0, 14), "Sportplatz Langbyer SV", 9), (RIG.mean(0)+A(20, -6), "Haus Rickmers", 6), (BRc+nb_*13, "Kfz Bruhn", 7)): txt(q, s, g, fett=True)
for e in HAEUSER:
    if e["art"] == "fachwerk" and "name" in e: c = e["mitte"]; n_ = nn if e["mitte"][1] < bei(LS, min(np.arange(0, lang(LS), 4.), key=lambda s: abs(bei(LS, s)[0][0]-c[0])))[0][1] else -nn; txt(c+n_*9+A(1.4, 0), e["name"], 4.2, wi(n_), fett=True, anker="start" if n_[1] < 0 else "end")
for i in GAS: txt(GAS[i][0][-1]+A(-2, -14 if i != 13 else 8), f"{i}.", 24, fett=True, farbe=P["fachwerk"])
txt(A(13300, 21930), "Bardau", 80, 0, "#cfe0ee", kursiv=True, halo=False)
txt(A(13960, 19925), "nach Reetum", 12, 19.6, kursiv=True); txt(A(14530, 20945), "K 216 nach Reetum", 11, 16.5, kursiv=True); txt(A(12098, 20762), "nach Westen", 10, 35, kursiv=True); txt(A(14470, 21555), "nach Reetum", 11, 26, kursiv=True)
txt(A(12330, 19990), "Langby", 92, fett=True); txt(A(12330, 20040), "2.200 Einwohner · 2,78 km²", 22)
# Leiste: Legende, Maßstab, Nordpfeil
y0 = VB[1]+VB[3]; w(f'<rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="170" fill="{P["papier"]}" stroke="{P["kontur"]}" stroke-width="2"/>')
for k, (f, t) in enumerate([(F["fachwerk"], "Fachwerkhaus, Innendorf"), (F["backstein"], "Backsteinhaus, Außendorf"), ("#7a6f5c", "Nebengebäude"), (P["papier"], "Lange Straße, gepflastert"), ("#eadfbf", "Gasse, Sand mit Grasrand"), ("#ffe9a8", "Landstraße"), (P["schwarz"], "Bahn"), ("#3d7fb0", "Fluss")]):
    x, y = VB[0]+50+(k//2)*430, y0+42+(k % 2)*58; w(f'<rect x="{x}" y="{y}" width="46" height="24" fill="{f}" stroke="{P["kontur"]}" stroke-width="1.5"/>'); txt(A(x+60, y+20), t, 24, anker="start", halo=False)
x, y = VB[0]+1880, y0+70
for k in range(5): w(f'<rect x="{x+k*100}" y="{y}" width="100" height="14" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="1.5"/>')
txt(A(x, y-10), "0", 22, halo=False); txt(A(x+500, y-10), "500 m", 22, halo=False)
fl(A((14560, y0+30), (14580, y0+95), (14560, y0+82), (14540, y0+95)), P["schwarz"], "Nordpfeil"); txt(A(14560, y0+128), "N", 30, fett=True, halo=False)
w("</svg>")

# ============================================================ Register ============================================================
ru_ = lambda p: [[round(float(x)), round(float(y))] for x, y in p]
STR["Lange Straße"] = dict(ort="Langby", quelle="skript", art="Hauptstraße, gepflastert", breite=6.5, verlauf=[ru_(LS)])
for i in GAS: STR[RN(gname(i))] = dict(ort="Langby", quelle="skript", art="Gasse, Sand mit Grasrand", breite=4, verlauf=[ru_(g) for g in GAS[i]])
reg = dict(stand=STAND, hinweis="Arbeitsregister, erzeugt von Plaene/Gesamtkarte_Skript.py. Koordinaten in Metern im Blatt der Gesamtkarte.", hausnummern=HN, strassen=STR,
           beschriftungen=[[round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["name"]] for e in HAEUSER if "name" in e],
           oeffentlich=[dict(name=e["name"], nummer=e.get("kn", ""), adresse=f'{e["str"]} {e["nr"]}', x=round(float(e["mitte"][0])), y=round(float(e["mitte"][1]))) for e in HAEUSER if "name" in e])
hal = dict(stand=STAND, haltestellen=[dict(ort="Langby", name=n_, lage=l, x=round(float(q[0])), y=round(float(q[1])), linien=["Regiobus Reetum–Langby", "Regiobus Nesborg–Langby"], umstieg=["RB 1"] if n_ == "Bahnhof" else []) for n_, q, l in HALT],
           linienwege={"Regiobus nach Langby": ["Landstraße", "Bahnhofsgasse", "Lange Straße", "Bahnhofsgasse", "Bahnhof"]})
for n_, x in (("Gesamtkarte_Langby.svg", "\n".join(out)), ("Strassenregister.json", json.dumps(reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(hal, ensure_ascii=False, indent=1))):
    open(os.path.join(ZIEL if n_.endswith(".svg") else WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    from collections import Counter
    print(len(HAEUSER), "Hausnummern", Counter(e["art"] for e in HAEUSER), "Einwohner je Haus", round(EINW/len(HAEUSER), 2))
    for e in HAEUSER:
        if "name" in e: print(f'  {e["name"]}: {e["str"]} {e["nr"]}')
