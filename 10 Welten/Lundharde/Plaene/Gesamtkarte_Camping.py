#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 11: die Campingplätze an der Küste und am See, freigegeben am 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 bis 10; diese bleiben unverändert und laufen zuerst.
Platz an der Küste: Camping_Kueste_Plan (Einheit / 0,62 + 16767,6 / 16508), 1.390 x 810 m. Platz am See: Camping_See_Plan (Einheit / 0,6 + 24020,7 / 28441), 650 x 1.100 m.
Beide decken sich mit der Landschaftskarte. Felder, Wege, Park- und Spielflächen nach den Plänen; Häuser, Steg, Schlaffässer und Tipis zeichnen die Pläne
als große Zeichen, hier stehen sie in glaubhafter Größe an derselben Stelle. Ufer und Marsch aus der Landschaftskarte, am Platz selbst nach den Plänen.
Stellplätze: 16 je Feld (4 x 4), davon fallen die am nächsten an Wegen und Anlagen liegenden weg, bis 244 und 149 bleiben (Campingbuch).
Eigener fester Zufallsstartwert (1955), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Camping.py [Zielordner]
schreibt Gesamtkarte_Camping_Kueste.svg und Gesamtkarte_Camping_See.svg, ergänzt Strassenregister.json und Haltestellen.json.
"""
import contextlib, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_CAMPING"): import Gesamtkarte_Lundseeinseln                     # lädt alle vorigen Orte, schreibt in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, innen, abst
out = K.out
rng = np.random.default_rng(1955)
KON, SEE = P["kontur"], "#7fa9c4"
def pf(p, zu=True): return "M"+" L".join(f"{x:.2f},{y:.2f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
def ri(g): t = np.radians(g); return A(np.cos(t), np.sin(t))
def blatt(vb, lei, name, titel):                                 # neues Blatt beginnen
    out.clear(); w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]+lei}" font-family="Georgia, \'Times New Roman\', serif">')
    w(f"<title>Gesamtkarte der Lundharde – Ausschnitt {name}</title>"); w(f"<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt {name} -->")
    w(f'<defs><clipPath id="blatt"><rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}"/></clipPath></defs><g clip-path="url(#blatt)"><!-- Wasser --><rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="{SEE}"/>')
def wellen(vb, n, l, sw, meide):
    W = []
    while len(W) < n:
        c = A(vb[0], vb[1])+rng.random(2)*A(vb[2], vb[3])
        if not meide(c): W.append(np.array([c+A(x*l, np.sin(x*6.28)*l*.05) for x in np.linspace(0, 1, 9)]))
    sam(W, f'fill="none" stroke="#a9c8da" stroke-width="{sw}" stroke-linecap="round"', "Wellen", False)
def leiste(vb, lei, felder, spalten, breite, teil, einheit, name):  # Zeichenerklärung, Maßstab, Nordpfeil; alles im Verhältnis zur Höhe
    y0 = vb[1]+vb[3]; g = lei*.17; w(f'<rect x="{vb[0]}" y="{y0}" width="{vb[2]}" height="{lei}" fill="{P["papier"]}" stroke="{KON}" stroke-width="{lei*.015}"/>')
    for k, (f, t) in enumerate(felder): x, y = vb[0]+lei*.2+(k//3)*breite, y0+lei*.12+(k % 3)*lei*.28; w(f'<rect x="{x:.1f}" y="{y:.1f}" width="{lei*.28:.1f}" height="{lei*.17:.1f}" fill="{f}" stroke="{KON}" stroke-width="{lei*.008:.2f}"/>'); txt(A(x+lei*.36, y+lei*.145), t, round(g*.95, 1), anker="start", halo=False)
    x, y = vb[0]+vb[2]-lei*.9-4*teil, y0+lei*.5
    for k in range(4): w(f'<rect x="{x+k*teil:.1f}" y="{y:.1f}" width="{teil}" height="{lei*.1:.1f}" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="{lei*.008:.2f}"/>')
    txt(A(x, y-lei*.07), "0", round(g, 1), halo=False); txt(A(x+4*teil, y-lei*.07), einheit, round(g, 1), halo=False); x = vb[0]+vb[2]-lei*.35
    fl(A((x, y0+lei*.12), (x+lei*.12, y0+lei*.58), (x, y0+lei*.48), (x-lei*.12, y0+lei*.58)), P["schwarz"], "Nordpfeil"); txt(A(x, y0+lei*.86), "N", round(lei*.22, 1), fett=True, halo=False); w("</svg>")
def baum(q, r, f=("#4d7038", "#5f8442", "#6f9450")):
    for k, (z, g) in enumerate(zip((1, .78, .45), f)): kreis(q-A(.12, .14)*r*k, r*z, g)
def boot(c, u, l, b, f, komm):
    n = quer(u); p = np.array([c+u*l/2, c+u*l*.22+n*b/2, c-u*l*.42+n*b/2, c-u*l/2+n*b*.38, c-u*l/2-n*b*.38, c-u*l*.42-n*b/2, c+u*l*.22-n*b/2])
    fl(p, P["papier"], komm, KON, .12); fl(re_(c-u*l*.08, u, l*.38, b*.6), f)

def weich(p, n=2):
    p = np.array(p, float)
    for _ in range(n): p = np.vstack([p[:1]]+[np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p[:-1], p[1:])]+[p[-1:]])
    return p
def rk(x0, y0, x1, y1): return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
GRAS, FELD, WEG_, WEGR = "#b9d292", "#a9c784", "#e2d8bd", "#a89a78"
def felder(F, wege, frei, ziel, dauer, rang):
    """16 Plätze je Feld; die wegnächsten fallen weg, bis ziel Plätze bleiben. Nummern: erst die Dauerstandplätze, dann die übrigen."""
    Z = []
    for k, p in enumerate(F):
        o, d = p.min(0), np.ptp(p, 0)/4
        for j in range(4):
            for i in range(4): c = o+d*(i+.5, j+.5); Z.append(dict(feld=k, c=c, d=d, i=i, j=j, zu=0. if any(innen(c, x) for x in frei) else min(abst(c, w_) for w_ in wege)))
    Z = sorted(Z, key=lambda z: z["zu"])[len(Z)-ziel:]
    Z.sort(key=lambda z: (rang.index(z["feld"]), z["j"], z["i"] if z["j"] % 2 == 0 else -z["i"]))
    for n, z in enumerate(Z, 1):
        z["nr"], z["dauer"] = n, n <= dauer; best = None
        for a in np.linspace(-.24, .24, 7):
            for b in np.linspace(-.2, .2, 5):
                q = z["c"]+z["d"]*(a, b); g = min([abst(q, w_) for w_ in wege]+[13+4*(1-abs(a)-abs(b))]+[0 if innen(q, x) else abst(q, x) for x in frei])
                if best is None or g > best[0]: best = (g, q)
        z["p"] = best[1]
    return Z
WAG = ("#f4f1ea", "#efe9da", "#e6ebee", "#f4f1ea"); VOR = ("#7f9fb5", "#c08a5a", "#8aa06a", "#b5695a", "#d2b45a")
def wagen(z, bew):
    c, l = z["p"], 1 if z["i"] % 2 == 0 else -1; u = ri(float(rng.uniform(-6, 6))+(90 if rng.random() < .3 else 0)); n = quer(u)*l
    if z["dauer"]:
        fl(re_(c+n*1.2, u, 13, 10.5), "#c3d69e", "", "#6f8f4e", .35); fl(re_(c+n*2.9, u, 8.4, 3.2), "#b08a5c", "", "#7d6a48", .12); fl(re_(c+n*.0, u, 7.2, 2.7), VOR[int(rng.integers(0, 5))], "", KON, .12); fl(re_(c-n*2.5, u, 7.4, 2.4), WAG[int(rng.integers(0, 4))], "", KON, .2)
        for _ in range(3): kreis(c+u*rng.uniform(-5.5, 5.5)+n*5.4, .42, ("#d889a8", "#d2b45a", "#c25b4a")[int(rng.integers(0, 3))])
        if rng.random() < .3: fl(re_(c+u*4.8-n*3.2, u, 2.4, 2.2), "#8a6a4a", "", KON, .12)
    elif rng.random() < bew:
        if rng.random() < .55: fl(re_(c, u, 6.9, 2.3), WAG[int(rng.integers(0, 4))], "", KON, .2); fl(re_(c+u*2.6, u, 1., 2.), "#7f97a5"); fl(re_(c+n*2.2, u, 4, 2.1), VOR[int(rng.integers(0, 5))], "", KON, .1)
        else: fl(re_(c, u, 6.2, 2.4), WAG[int(rng.integers(0, 4))], "", KON, .2); fl(re_(c+n*2.4, u, 4.6, 2.4), VOR[int(rng.integers(0, 5))], "", KON, .1); fl(re_(c+u*7.4+n*.6, u, 4.4, 1.8), ("#5b6f7f", "#8a2f2f", "#c9c4b8", "#3f4a45")[int(rng.integers(0, 4))], "", KON, .12)
def platz_zeichnen(F, Z, name):
    for k, p in enumerate(F):
        fl(p, GRAS, f"Stellplatzfeld {k+1}, {name}", "#6f8f4e", .9); o, d = p.min(0), np.ptp(p, 0)
        sam([[o+d*(t, 0), o+d*(t, 1)] for t in (.5,)]+[[o+d*(a, t), o+d*(b, t)] for t in (.25, .5, .75) for a, b in ((0, .19), (.31, .69), (.81, 1))], 'fill="none" stroke="#7f9f5c" stroke-width="1.1" stroke-dasharray="3.4 1.1"', "Hecken zwischen den Plätzen", False)
        sam([[o+d*(t, .01), o+d*(t, .99)] for t in (.25, .75)], 'fill="none" stroke="#cdd9ab" stroke-width="3"', "Fahrgasse auf Gras", False)
def gassen(F): return [np.array([p.min(0)+np.ptp(p, 0)*(t, a) for a in (0, 1)]) for p in F for t in (.25, .75)]
def nummern(Z):
    w("<!-- Stellplatznummern -->")
    for z in Z: txt(z["c"]+A((z["d"][0]/2-7)*(-1 if z["i"] % 2 == 0 else 1), z["d"][1]*.42), str(z["nr"]), 6.2, farbe="#3a352c", fett=z["dauer"], halo=False)
def wege_z(H, N, U):
    for p in U: zug(p, WEGR, 1.5, "Fußweg, unbefestigt", ' stroke-dasharray="4 2.4"')
    for p in N: zug(p, WEGR, 4.6, "", ' stroke-linecap="round"')
    for p in H: zug(p, WEGR, 7.2, "", ' stroke-linecap="round"')
    for p in N: zug(p, WEG_, 3.6, "Nebenweg, 3,6 m", ' stroke-linecap="round"')
    for p in H: zug(p, "#d8d2c0", 6, "Hauptweg, 6 m", ' stroke-linecap="round"')
def haus(c, u, l, b, f, komm):
    h = re_(c, u, l, b); fl(h, f, komm, KON, .5); m = min(l, b)/2; v = l/2-m*.8; sam([[c-u*v, c+u*v]]+[[c+u*v*s, c+u*l/2*s+quer(u)*b/2*t] for s in (1, -1) for t in (1, -1)], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".4"', "First und Grate", False); return h
def schild(c, s, g=15, **k): txt(c, s, g, **k)
def park(p, n_r, komm, wege):
    fl(p, "#cfcabc", komm, "#8a8270", .8); o, d = p.min(0), np.ptp(p, 0)
    for r in range(n_r):
        y = o[1]+d[1]*(r+.5)/n_r
        for x in np.arange(o[0]+5, o[0]+d[0]-4, 2.7):
            if rng.random() < .42 and min(abst(A(x, y), v) for v in wege) > 7: fl(re_(A(x, y+rng.uniform(-.3, .3)), A(0, 1), 4.4, 1.8), ("#5b6f7f", "#8a2f2f", "#e9e6dc", "#3f4a45", "#b9b6ab", "#6f8f86")[int(rng.integers(0, 6))], "", KON, .1)
def zelte(n, wo, meide, komm):
    w(f"<!-- {komm} -->"); T = []
    while len(T) < n:
        c = wo.min(0)+rng.random(2)*np.ptp(wo, 0)
        if min(abst(c, x) for x in meide) < 7 or any(np.hypot(*(c-t)) < 8 for t in T) or not innen(c, re_(wo.mean(0), A(1, 0), np.ptp(wo[:, 0])-9, np.ptp(wo[:, 1])-9)): continue
        T.append(c); u = ri(rng.uniform(0, 180)); g = rng.uniform(1.5, 2.4); f = ("#c25b3a", "#4f7f8f", "#7f9f4c", "#d2a23a", "#8a5f8f")[int(rng.integers(0, 5))]; fl(re_(c, u, g*2, g*1.4), f, "", KON, .15); zug(np.array([c-u*g, c+u*g]), P["papier"], .2)
def baeume(n, wo, meide_f, meide_w, r0=2.4, r1=5):
    B, vers = [], 0
    while len(B) < n and vers < n*40:
        vers += 1; c = wo.min(0)+rng.random(2)*np.ptp(wo, 0); r = rng.uniform(r0, r1)
        if not innen(c, wo) or any(innen(c, x) for x in meide_f) or min(abst(c, x) for x in meide_w) < r+3 or any(np.hypot(*(c-b)) < r+q for b, q in B): continue
        B.append((c, r))
    w("<!-- Bäume auf dem Platz -->"); [baum(c, r) for c, r in B]
def hecke(p, luecken):
    S_ = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        for t in np.arange(0, 1, 4.6/np.hypot(*(b-a))):
            c = a+(b-a)*t+rng.uniform(-.7, .7, 2)
            if min(abst(c, l) for l in luecken) > 6 and not any(len(l) == 4 and (innen(c, l) or abst(c, np.vstack([l, l[:1]])) < 14) for l in luecken): S_.append(c)
    w("<!-- Hecke am Platzrand -->"); [kreis(c, float(rng.uniform(2.1, 3.1)), ("#5f8442", "#6f9450")[int(rng.integers(0, 2))]) for c in S_]
def marsch(land, vb, linien, meide):
    w('<!-- Fennen und Entwässerungsgräben --><g fill="none" stroke="#7fa9c4">')
    for l, s in linien: w(f'<path d="{pf(l, False)}" stroke-width="{s}"/>')
    w("</g>"); B = []
    while len(B) < 170:
        c = A(vb[0], vb[1])+rng.random(2)*A(vb[2], vb[3])
        if innen(c, land) and not meide(c): B.append(np.array([c+A(-2.2, -2.4), c, c+A(2.2, -2.4)]))
    sam(B, 'fill="none" stroke="#8fa06a" stroke-width=".7"', "Grasbüschel", False)
def schranke(c, wege):
    q = min((bei(v, s) for v in wege for s in np.arange(1, lang(v)-1, 2)), key=lambda q: np.hypot(*(q[0]-c))); n = quer(q[1]); zug(np.array([q[0]-n*4.4, q[0]+n*4.4]), P["papier"], 1.7); zug(np.array([q[0]-n*4.4, q[0]+n*4.4]), P["rot"], 1.3, "Schranke, 8 m", ' stroke-dasharray="1.6 .8"')
def halt(c, s, s2): kreis(c, 9, P["papier"], f"Haltestelle {s}", f' stroke="{P["rot"]}" stroke-width="3"'); txt(c+A(0, 4.3), "H", 12, farbe=P["rot"], fett=True, halo=False); txt(c+A(14, 3), s, 16, farbe=P["rot"], fett=True, anker="start"); txt(c+A(14, 18), s2, 12, farbe=P["rot"], anker="start")
def nr_(c, n): kreis(c, 6, P["papier"], "", f' stroke="{KON}" stroke-width=".5"'); txt(c+A(0, 3), n, 8.6, fett=True, halo=False)

# ======================================================== Platz an der Küste ========================================================
k = lambda *p: np.array(p, float)/.62+A(16767.6, 16507.7); k1 = lambda x, y: k((x, y))[0]
VK, LK_ = (16560, 16440, 2440, 2380), 200
KU = weich([(15701, 17043), (16500, 16965), (16900, 16880), (17390, 16757), (17990, 16712), (18420, 16716), (18850, 16620), (19816, 16320)], 3)
DU = weich([(15701, 17170), (16690, 17030), (17150, 17010), (17336, 16963), (17900, 16860), (18400, 16880), (18700, 16850), (19816, 16455)], 3)
LANDK = np.vstack([KU, [(19816, 19200), (15701, 19200)]]); DLAND = np.vstack([DU, [(19816, 19200), (15701, 19200)]])
PK = k((1061.1, 290.8), (1011.3, 223.4), (946.9, 200.0), (782.8, 208.8), (630.5, 241.0), (484.1, 241.0), (352.3, 282.0), (287.9, 323.0), (214.6, 410.9), (200.0, 574.9), (314.2, 703.8), (475.3, 703.8), (639.3, 662.8), (923.4, 548.5), (1052.3, 396.2))
FK = [k(*rk(*r)) for r in ((370.5, 293, 488.3, 367.4), (503.8, 293, 621.6, 367.4), (637.1, 293, 754.9, 367.4), (903.7, 293, 1021.5, 367.4), (237.2, 386, 355, 460.4), (370.5, 386, 488.3, 460.4), (503.8, 386, 621.6, 460.4), (637.1, 386, 754.9, 460.4), (770.4, 386, 888.2, 460.4),
      (903.7, 386, 996.7, 454.2), (237.2, 479, 355, 553.4), (370.5, 479, 488.3, 553.4), (503.8, 479, 621.6, 553.4), (637.1, 479, 754.9, 553.4), (770.4, 479, 888.2, 553.4), (370.5, 572, 488.3, 646.4), (503.8, 572, 621.6, 646.4), (637.1, 572, 711.5, 627.8))]
HK = [weich(k((463.5, 634), (466.6, 572), (448, 497.6), (423.2, 423.2), (448, 361.2), (547.2, 324), (683.6, 311.6), (820, 336.4), (913, 386), (956.4, 448), (894.4, 510), (758, 565.8), (621.6, 621.6), (522.4, 652.6), (463.5, 634)), 2)]
NK = [k(*p) for p in (((448, 497.6), (324, 466.6)), ((423.2, 423.2), (311.6, 386)), ((448, 361.2), (386, 305.4)), ((547.2, 324), (572, 268.2)), ((683.6, 311.6), (708.4, 255.8)), ((820, 336.4), (869.6, 293)), ((956.4, 448), (1024.6, 404.6)), ((894.4, 510), (968.8, 491.4)), ((758, 565.8), (787, 614)), ((621.6, 621.6), (610, 660)), ((466.6, 572), (417, 585)))]
UK = [k(*p) for p in (((572, 268.2), (584.4, 224.8), (588, 196)), ((708.4, 255.8), (727, 212.4), (731, 176)), ((386, 305.4), (373.6, 268.2), (366, 232)), ((869.6, 293), (919.2, 255.8), (948, 180)), ((968.8, 491.4), (1024.6, 466.6)))]
ZUK = weich(np.vstack([[(18328, 18658), (18190, 18230), (17960, 18010), (17620, 17930)], k((392, 806), (423.2, 733.2), (454.2, 671.2), (463.5, 634))]), 2)
B1 = weich([(15900, 20900), (17100, 19462), (18186, 18753), (19462, 18186), (19877, 18214)], 0)
B1 = np.array([(17100, 19462), (18186, 18753), (18328, 18658), (19462, 18186)], float); B1[2] = B1[1]+(B1[3]-B1[1])*((18328-18186)/(19462-18186)); ZUK[0] = B1[2]
PAK, SPK, ZWK = k(*rk(336.4, 572, 417, 615.4)), k(*rk(572, 522.4, 640.2, 565.8)), k(*rk(770.4, 293, 888.2, 367.4))
EIN_K, ENTS = (k1(449, 612), A(0, 1), 30, 16), k1(486, 618)
SAK = [("West", k1(330.2, 353), 0), ("Mitte", k1(404.6, 458.5), 0), ("Ost", k1(714.6, 396.5), 0)]; KIO = k1(737, 196)
ZK = felder(FK, HK+NK, [PAK, SPK, re_(EIN_K[0], A(1, 0), 60, 60), re_(ENTS, A(1, 0), 40, 40)]+[re_(c, A(1, 0), 44, 36) for _, c, _ in SAK], 244, 90, [15, 16, 17, 10, 11, 4, 12, 13, 14, 5, 6, 7, 8, 9, 0, 1, 2, 3])
blatt(VK, LK_, "Campingplatz an der Küste", ""); wellen(VK, 90, 26, .7, lambda c: innen(c, LANDK) or abst(c, KU) < 60)
zug(KU, "#96bbd1", 80, "flaches Wasser vor dem Strand"); fl(LANDK, "#efe0a8", "Sandstrand der Nordküste", "#c9b98a", 1.2); fl(DLAND, "#d5e0b6", "Marsch hinter dem Strand")
DB = np.vstack([DU, DU[::-1]+A(4, 62)]); fl(DB, "#c9d39a", "Dünenkante mit Strandhafer"); DP = [DU[0]+(DU[-1]-DU[0])*t for t in ()]
sam([re_(bei(DU, s)[0]+A(rng.uniform(-8, 8), rng.uniform(5, 56)), ein(A(1, -.3)), rng.uniform(8, 22), rng.uniform(3, 6)) for s in np.arange(700, lang(DU)-500, 9)], 'fill="#e6dcae" fill-opacity=".85"', "Dünenkämme")
GRK = [(np.array([(x, 17075+abs(((x-17000) % 400)-200)*.06), (x+y*.04, 19200)], float), 2.2 if i % 4 else 4) for i, (x, y) in enumerate(((x, 2100) for x in np.arange(16000, 19700, 118)))]+[(np.array([(15800, 18080), (19700, 17420+40)], float), 5), (np.array([(15800, 18560), (17900, 18330), (19700, 17950)], float), 5)]
marsch(DLAND, VK, GRK, lambda c: innen(c, (PK-PK.mean(0))*1.06+PK.mean(0)) or abst(c, ZUK) < 20 or abst(c, B1) < 30 or c[1] < 17200)
zug(B1, "#b08a4a", 13, ""); zug(B1, "#f0c46a", 10.4, "Reetumer Straße, B 1"); zug(B1, P["papier"], .5, "Mittellinie", ' stroke-dasharray="6 4"')
fl(PK, FELD, "K-39 Campingplatz an der Küste, 1.390 x 810 m", "#6f8f4e", 1.4); platz_zeichnen(FK, ZK, "Platz an der Küste"); fl(ZWK, "#c6dca0", "Zeltwiese ohne Parzellen", "#7f9f5c", .8, )
park(PAK, 5, "Parkfläche vor der Schranke", HK+NK); wege_z(HK, NK, UK); zug(ZUK, WEGR, 8, ""); zug(ZUK, "#d8d2c0", 6.6, "Zum Campingplatz, Zufahrt von der B 1")
fl(SPK, "#d6e4b4", "Spielplatz", "#7f9f5c", .8); 
def spiel(p):
    o, d = p.min(0), np.ptp(p, 0); fl(re_(o+d*(.25, .5), A(1, 0), 20, 15), "#ead9a4", "Sandkasten", "#a89a78", .5); kreis(o+d*(.62, .35), 5, "#c25b4a", "Karussell", f' stroke="{KON}" stroke-width=".3"'); fl(re_(o+d*(.66, .72), A(1, .2)/np.hypot(1, .2), 16, 2), "#5b7f8c", "Rutsche", KON, .3); fl(re_(o+d*(.85, .4), A(0, 1), 14, 4), "#8a6a4a", "Schaukeln", KON, .3)
spiel(SPK); zelte(46, ZWK, HK+NK+UK, "Zelte auf der Zeltwiese"); w("<!-- Wagen auf den Stellplätzen -->"); [wagen(z, .86) for z in ZK]
GEBK = [haus(*EIN_K, "#c98a4a", "K-39 Eingangsgebäude mit Laden, Zum Campingplatz 1")]+[haus(c, A(1, 0), 22, 12, "#b0654a", f"K-39 Sanitärgebäude {n}") for n, c, _ in SAK]+[haus(SAK[1][1]+A(15, 0), A(0, 1), 9, 7, "#bd7355", "Waschküche")]
fl(re_(ENTS, A(1, 0), 18, 11), "#c9c4b8", "Entsorgungsstation", KON, .4); [kreis(ENTS+A(x, 0), 1.6, "#5b7f8c", "", f' stroke="{KON}" stroke-width=".3"') for x in (-5, 0, 5)]; schranke(k1(463, 560), HK); schranke(k1(530, 651), HK); haus(KIO, A(1, 0), 6, 4, "#d2a23a", "Kiosk am Strandaufgang, Juli und August")
hecke(PK, HK+NK+UK+[ZUK]); baeume(210, PK, FK+[PAK, SPK, ZWK]+[re_(h.mean(0), A(1, 0), 46, 40) for h in GEBK]+[re_(ENTS, A(1, 0), 30, 24)], HK+NK+UK+[ZUK]); nummern(ZK); nr_(EIN_K[0], "1")
for n, c, _ in SAK: schild(c+A(0, -14), f"Sanitärgebäude {n}", 12, fett=True)
schild(EIN_K[0]+A(-11, -2), "Eingang", 9, fett=True, anker="end"); schild(EIN_K[0]+A(-11, 8), "mit Laden", 9, fett=True, anker="end"); schild(ENTS+A(5, 22), "Entsorgungsstation", 8.5); schild(PAK.mean(0)+A(0, -40), "Parken vor der Schranke", 13, fett=True); schild(SPK.mean(0)+A(0, -26), "Spielplatz", 13, fett=True); schild(ZWK.mean(0)+A(0, -68), "Zeltwiese", 16, fett=True); schild(KIO+A(10, 3), "Kiosk", 11, anker="start")
for s, t, d_ in ((560, "Hauptweg", 0), (1250, "Hauptweg", 0)):
    q_, u_ = bei(HK[0], s); g = np.degrees(np.arctan2(u_[1], u_[0])); g = g-180 if g > 90 else g+180 if g < -90 else g; schild(q_+quer(u_)*0, t, 10, rot=g, kursiv=True)
q_, u_ = bei(ZUK, 900); schild(q_+A(0, -14), "Zum Campingplatz", 17, rot=np.degrees(np.arctan2(u_[1], u_[0]))+180 if u_[0] < 0 else np.degrees(np.arctan2(u_[1], u_[0])), fett=True)
schild(A(18560, 18572), "Reetumer Straße (B 1)", 20, rot=-24, fett=True); schild(A(18850, 18444), "nach Norderhavn", 17, rot=-24, kursiv=True)
schild(bei(KU, 1500)[0]+A(0, 78), "Sandstrand", 22, kursiv=True, rot=-10); schild(A(16760, 17950), "Marsch", 30, kursiv=True); schild(A(18720, 17600), "Marsch", 30, kursiv=True); schild(k1(296, 471), "Dauerstandplätze 1–90", 15, kursiv=True); schild(k1(695, 470), "Touristikplätze 91–244", 17, kursiv=True)
HKP = B1[2]+A(-30, 40); halt(HKP, "Campingplatz an der Küste", "Regiobus Reetum–Bakendorp")
txt(A(16600, 16520), "Campingplatz an der Küste", 62, fett=True, anker="start"); txt(A(16604, 16558), "1.390 × 810 m · 244 Stellplätze und die Zeltwiese · Familie Tammsen", 25, anker="start"); txt(A(18450, 16560), "Offene See", 46, 0, "#24506e", kursiv=True, halo=False)
LEG = (("#c98a4a", "Eingang, Laden"), ("#b0654a", "Sanitärgebäude"), ("#cfcabc", "Parkfläche"), (GRAS, "Stellplätze"), ("#c6dca0", "Zeltwiese"), ("#d6e4b4", "Spielplatz"), ("#d8d2c0", "Hauptweg"), (WEG_, "Nebenweg"), ("#efe0a8", "Strand"))
w("</g>"); leiste(VK, LK_, LEG, 3, 470, 100, "400 m", ""); SVG_K = "\n".join(out)

# ============================================================ Platz am See ============================================================
s_ = lambda *p: np.array(p, float)/.6+A(24020.7, 28441.3); s1 = lambda x, y: s_((x, y))[0]
VS, LS_ = (23900, 28420, 1760, 1960), 160
RAND = s_((493.8, 134.4), (439.9, 134.4), (360.6, 222.2), (315.3, 315.8), (275.6, 568.1), (244.4, 621.9), (244.4, 786.3), (320.9, 826.0), (377.6, 826.0), (559.0, 763.6), (621.4, 692.8), (666.7, 559.6), (666.7, 457.5), (629.9, 324.3), (550.5, 165.6))
PS = s_((478.2, 150.0), (455.5, 150.0), (376.2, 237.8), (330.9, 331.4), (291.2, 552.5), (260.0, 606.3), (260.0, 770.7), (336.5, 810.4), (393.2, 810.4), (543.4, 748.0), (605.8, 677.2), (651.1, 544.0), (651.1, 473.1), (614.3, 339.9), (534.9, 181.2))
LANDS = np.vstack([weich([(23300, 30330), (23769, 30241), (24058, 30189), (24402, 29901), (24440, 29720), (24600, 29500)], 2), weich([(25000, 29500), (25106, 29698), (25158, 30250), (25229, 30680)], 2), [(25229, 30900), (23300, 30900)]])
FS_ = [s_(*rk(*r)) for r in ((362, 338.4, 446, 393.6), (452, 338.4, 536, 393.6), (542, 338.4, 611, 387.6), (452, 405.6, 536, 460.8), (542, 405.6, 626, 460.8), (362, 472.8, 446, 528), (452, 472.8, 536, 528), (542, 472.8, 626, 528), (362, 540, 431, 589.2), (542, 540, 597.2, 579.6), (272, 674.4, 356, 729.6))]
HS = [weich(s_((401, 786), (398, 768), (404, 690), (398, 606), (404, 522), (410, 438), (428, 354), (452, 282), (476, 222), (494, 186), (524, 234), (542, 330), (560, 432), (560, 522), (536, 618), (500, 690), (452, 750), (398, 768)), 2)]
NS = [s_(*p) for p in (((404, 690), (326, 678)), ((398, 606), (314, 594)), ((410, 438), (332, 432)), ((428, 354), (368, 324)), ((542, 330), (608, 348)), ((560, 432), (632, 450)), ((560, 522), (626, 540)), ((536, 618), (596, 648)), ((500, 690), (542, 726)), ((404, 522), (326, 510)))]
US = [s_(*p) for p in (((494, 186), (476, 144)), ((332, 432), (296, 414)), ((632, 450), (658, 458)), ((326, 678), (284, 660)))]
ZUS = weich(np.vstack([[(24790, 30340), (24762, 30200)], s_((428, 960), (410, 858), (401, 786))]), 2); ZUS = np.vstack([[(24800, 30515)], ZUS])
PAS, SPS, ZWS, TIS, SPO = s_(*rk(452, 702, 518, 740.4)), s_(*rk(440, 570, 497, 607.2)), s_(*rk(452, 204, 536, 259.2)), s_(*rk(452, 271.2, 536, 326.4)), s_(*rk(362, 741.6, 431, 790.8))
EIN_S, WOH = (s1(386, 708), A(0, 1), 24, 13), (s1(366, 712), A(1, 0), 14, 10); GRI = s1(518, 588)
SAS = [("Süd", s1(349.4, 652)), ("Mitte", s1(367, 451)), ("Nord", s1(397.4, 280))]
ZS_ = felder(FS_, HS+NS, [PAS, re_(EIN_S[0], A(1, 0), 40, 40), re_(WOH[0], A(1, 0), 34, 34)]+[re_(c, A(1, 0), 40, 32) for _, c in SAS], 149, 45, [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0])
BADE = s_((262, 570), (296, 564), (305, 666), (262, 678)); ST0 = s1(247, 621); STU = ein(s1(188, 615)-s1(251, 626)); ST1 = ST0+STU*46
blatt(VS, LS_, "Campingplatz am See", ""); um = np.vstack([RAND]); wellen(VS, 150, 22, .6, lambda c: innen(c, LANDS) or innen(c, (RAND-RAND.mean(0))*1.15+RAND.mean(0)) or innen(c+A(22, 0), LANDS))
SL = weich([(23560, 27500), (24010, 28130), (24500, 28470), (25060, 28560), (25480, 28980), (25886, 29523), (25980, 30704)], 3); zug(SL, "#e6f0f7", 4, "Seelinie 3 Frederikskoog – Reetum, um die Nordspitze herum", ' stroke-dasharray="26 18" stroke-opacity=".75"')
zug(LANDS[:-2], "#96bbd1", 46, "flaches Wasser am Ufer"); fl(RAND, "#96bbd1", "", "#96bbd1", 44)
fl(LANDS, "#d5e0b6", "Landzunge, Ufer nach der Landschaftskarte", KON, 2.4); fl(RAND, "#e8dfc4", "Sandufer rings um den Platz", KON, 2.4); fl(LANDS, "#d5e0b6", "Landzunge"); fl(RAND, "#e8dfc4", "Sandufer")
GRS = [(np.array([(23300, y), (25400, y+84)], float), 2.2 if i % 3 else 3.6) for i, y in enumerate(np.arange(29860, 30900, 90))]
w('<clipPath id="lz"><path d="'+pf((LANDS-LANDS.mean(0))*.985+LANDS.mean(0))+'"/></clipPath><g clip-path="url(#lz)">'); marsch(LANDS, VS, GRS, lambda c: innen(c, RAND) or abst(c, ZUS) < 16); w("</g>"); fl(RAND, "#e8dfc4", "Sandufer")
fl(PS, FELD, "K-40 Campingplatz am See, 650 x 1.100 m", "#6f8f4e", 1.2); w('<clipPath id="ufer"><path d="'+pf(RAND)+'"/></clipPath><g clip-path="url(#ufer)">'); fl(BADE, "#efe0a8", "Badestelle mit flachem Einstieg", "#c9b07a", .8); w("</g>"); platz_zeichnen(FS_, ZS_, "Platz am See"); fl(ZWS, "#c6dca0", "Zeltwiese an der Nordspitze", "#7f9f5c", .8); fl(TIS, "#cfdfa8", "Feld für Schlaffässer und Tipis", "#7f9f5c", .8); fl(SPO, "#dfe6c0", "Feld für spontane Übernachtungen, immer freigehalten", "#7f9f5c", .8)
park(PAS, 4, "Parkfläche vor der Schranke", HS+NS); wege_z(HS, NS, US); zug(ZUS, WEGR, 7.6, ""); zug(ZUS, "#d8d2c0", 6.2, "Landzungenweg, endet am Platz"); fl(SPS, "#d6e4b4", "Spielplatz", "#7f9f5c", .8); spiel(SPS)
kreis(GRI, 15, "#e0d6bd", "Grillplatz für alle", ' stroke="#8a8270" stroke-width=".7"'); kreis(GRI, 2.6, "#6a625a", "Feuerstelle"); kreis(GRI, 1.5, "#c25b3a"); [fl(re_(GRI+ri(g)*8.5, quer(ri(g)), 5, 1.1), "#7a5a34", "Bank" if g == 0 else "", KON, .15) for g in range(0, 360, 45)]
zelte(24, ZWS, HS+NS+US, "Zelte auf der Zeltwiese"); T0, TD = TIS.min(0), np.ptp(TIS, 0); w("<!-- vier Schlaffässer -->")
for a, b in ((.2, .27), (.38, .27), (.2, .73), (.38, .73)): c = T0+TD*(a, b); fl(re_(c, A(1, 0), 5, 2.6), "#c9954f", "Schlaffass", KON, .3); sam([[c+A(x, -1.3), c+A(x, 1.3)] for x in (-1.6, 0, 1.6)], 'fill="none" stroke="#7a5a34" stroke-width=".25"', "Fassreifen", False)
for a, b in ((.6, .27), (.74, .27), (.6, .73), (.74, .73)): c = T0+TD*(a, b); kreis(c, 2.9, "#efe6cf", "Tipi", f' stroke="{KON}" stroke-width=".25"'); sam([[c, c+ri(g)*2.9] for g in range(0, 360, 45)], 'fill="none" stroke="#a08a63" stroke-width=".2"', "Stangen", False)
w("<!-- Wagen auf den Stellplätzen -->"); [wagen(z, .8) for z in ZS_]
c = SPO.min(0)+np.ptp(SPO, 0)*(.25, .4); fl(re_(c, A(1, 0), 6.9, 2.3), WAG[0], "Wohnmobil auf dem Feld für spontane Übernachtungen", KON, .2)
GEBS = [haus(*EIN_S, "#c98a4a", "K-40 Eingangsgebäude mit Laden, Landzungenweg 1"), haus(*WOH, "#a4583f", "K-40 Wohnhaus der Familie, Landzungenweg 3")]+[haus(c, A(1, 0), 20, 11, "#b0654a", f"K-40 Sanitärgebäude {n}") for n, c in SAS]
zug(np.array([ST0-STU*8, ST1]), KON, 3.2, ""); zug(np.array([ST0-STU*8, ST1]), "#b9a27a", 2.5, "Bootssteg für sechs Boote, 46 m"); [boot(ST0+STU*(14+13*i)+quer(STU)*s*4.6, quer(STU)*s, 6, 2.2, ("#5b7f8c", "#8a2f2f", "#6f8f4e")[i], "Boot eines Dauercampers") for i in range(3) for s in (1, -1)]
schranke(s1(404, 672), HS); schranke(s1(505, 682), HS); hecke(PS, HS+NS+US+[ZUS, BADE]); baeume(190, PS, FS_+[PAS, SPS, ZWS, TIS, SPO, BADE, re_(GRI, A(1, 0), 40, 40)]+[re_(h.mean(0), A(1, 0), 40, 36) for h in GEBS], HS+NS+US+[ZUS], 2.4, 5.4); nummern(ZS_); nr_(EIN_S[0], "1"); nr_(WOH[0], "3")
for n, c in SAS: schild(c+A(0, -12), f"Sanitärgebäude {n}", 11, fett=True)
schild(EIN_S[0]+A(34, -4), "Eingang", 10, fett=True, anker="start"); schild(EIN_S[0]+A(34, 7), "mit Laden", 10, fett=True, anker="start"); schild(WOH[0]+A(4, 18), "Wohnhaus", 8.5); schild(PAS.mean(0)+A(0, -38), "Parken vor der Schranke", 11, fett=True); schild(SPS.mean(0)+A(0, -36), "Spielplatz", 12, fett=True); schild(GRI+A(0, 27), "Grillplatz", 12, fett=True); schild(ZWS.mean(0)+A(-86, 0), "Zeltwiese", 14, fett=True, anker="end"); schild(TIS.mean(0)+A(0, 4), "Schlaffässer und Tipis", 11, fett=True)
schild(SPO.mean(0)+A(-64, 6), "Feld für spontane", 12, fett=True, anker="end"); schild(SPO.mean(0)+A(-64, 20), "Übernachtungen", 12, fett=True, anker="end"); schild(BADE.mean(0)+A(0, -20), "Badestelle", 13, fett=True); schild(ST1+A(-8, 18), "Bootssteg", 13, fett=True, anker="end"); schild(s1(466, 132)+A(0, -14), "Nordspitze", 18, kursiv=True)
schild(FS_[10].mean(0)+A(-2, 62), "Dauerstandplätze 1–45", 14, kursiv=True); schild(FS_[4].mean(0)+A(165, 0), "Touristikplätze 46–149", 15, kursiv=True, anker="start")
schild(A(24742, 30090), "Landzungenweg", 17, rot=80, fett=True); schild(A(24700, 30345), "nach Frederikskoog", 16, kursiv=True, anker="end"); schild(A(25560, 29190), "Seelinie 3", 18, rot=51, farbe="#24506e", kursiv=True, halo=False)
HSP = s1(420, 800)+A(6, 14); halt(HSP, "Campingplatz am See", "Endhalt des Busses aus Frederikskoog")
txt(A(23930, 28486), "Campingplatz am See", 52, fett=True, anker="start"); txt(A(23932, 28518), "650 × 1.100 m · 149 Stellplätze und drei Sonderflächen · Saskia Bruhnsen und Bram Visser", 20, anker="start"); txt(A(25330, 29900), "Lundsee", 44, 0, "#24506e", kursiv=True, halo=False)
w("</g>"); leiste(VS, LS_, LEG[:8]+(("#e8dfc4", "Sandufer"),), 3, 330, 50, "200 m", ""); SVG_S = "\n".join(out)

# ============================================================ Register ============================================================
S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}; ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
OK, OS = "Campingplatz an der Küste", "Campingplatz am See"
K.reg["strassen"]["Zum Campingplatz"] = dict(ort=OK, quelle="skript", art="Zufahrtstraße, asphaltiert", breite=6.6, verlauf=[ru_(ZUK)+ru_([k1(456, 612), EIN_K[0]+A(11, 0)])])
K.reg["strassen"]["Stellplatz Küste"] = dict(ort=OK, quelle="skript", art="Stellplätze an den Platzwegen", breite=6, verlauf=[ru_(p) for p in HK+NK+gassen(FK)])
K.reg["strassen"]["Stellplatz See"] = dict(ort=OS, quelle="skript", art="Stellplätze an den Platzwegen", breite=6, verlauf=[ru_(p) for p in HS+NS+gassen(FS_)])
if "Landzungenweg" in K.reg["strassen"]: v = K.reg["strassen"]["Landzungenweg"]["verlauf"][0]; K.reg["strassen"]["Landzungenweg"]["verlauf"] = [[p for p in v if p[1] > 30515]+ru_(ZUS)+ru_([HS[0][0], s1(401, 712), EIN_S[0]+A(9, 0), WOH[0]+A(8, 12)])]
GEB = [("1", "Zum Campingplatz", "Campingplatz an der Küste, Eingangsgebäude mit Laden", "K-39", EIN_K[0], OK), ("1", "Landzungenweg", "Campingplatz am See, Eingangsgebäude mit Laden", "K-40", EIN_S[0], OS), ("3", "Landzungenweg", "Wohnhaus am Campingplatz am See", "K-40", WOH[0], OS)]
K.reg["hausnummern"] += [[round(float(c[0])), round(float(c[1])), n, s] for n, s, _, _, c, _ in GEB]+[[round(float(z["p"][0])), round(float(z["p"][1])), str(z["nr"]), s] for Z, s in ((ZK, "Stellplatz Küste"), (ZS_, "Stellplatz See")) for z in Z]
K.reg["oeffentlich"] += [dict(name=na, nummer=kn, adresse=f"{s} {n}", x=round(float(c[0])), y=round(float(c[1])), ort=o) for n, s, na, kn, c, o in GEB]
K.reg["beschriftungen"] += [[round(float(c[0])), round(float(c[1])), na] for n, s, na, kn, c, _ in GEB]
K.hal["haltestellen"] += [dict(ort=OK, name=OK, lage="Reetumer Straße (B 1), Ecke Zum Campingplatz", x=round(float(HKP[0])), y=round(float(HKP[1])), linien=["Regiobus Reetum–Bakendorp"], umstieg=[]),
                          dict(ort=OS, name=OS, lage="Landzungenweg, vor der Schranke", x=round(float(HSP[0])), y=round(float(HSP[1])), linien=["Bus zum Campingplatz am See"], umstieg=[])]
for n_, v in K.hal["linienwege"].items():
    if n_.endswith("Bus zum Campingplatz am See"): v.append(OS)
for n_, x in (("Gesamtkarte_Camping_Kueste.svg", SVG_K), ("Gesamtkarte_Camping_See.svg", SVG_S), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    print("doppelte Namen", [n for n in ("Zum Campingplatz", "Stellplatz Küste", "Stellplatz See") if n in S_ALT])
    for n, Z, W_, PO in (("Küste", ZK, HK+NK, PK), ("See", ZS_, HS+NS, PS)):
        print(n, len(Z), "Plätze, Dauer", sum(z["dauer"] for z in Z), "Maße", np.ptp(PO, 0).round(), "kleinster Abstand Wagen-Weg", round(min(min(abst(z["p"], x) for x in W_) for z in Z), 1), "zuletzt gestrichen bei m", round(min(z["zu"] for z in Z), 1))
    print("Zufahrt Küste", round(lang(ZUK)), "m; Seelinie 3 zum Ufer", round(min(abst(x, SL) for x in RAND)), "m")
