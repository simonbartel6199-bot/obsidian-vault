#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 10: die Inseln Schloßwerder und Fischerwerder im Lundsee, freigegeben am 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 bis 9; diese bleiben unverändert und laufen zuerst.
Fischerwerder: Insel, Häuser, Stege, Pfade aus Fischerwerder_Inselplan (Einheit / 0,78 + 22712,7 / 27319,2); deckt sich mit der Landschaftskarte.
Schloßwerder: Schlosswerder_Inselplan (Einheit / 5,6), 122 x 111 m, gesetzt auf die Mitte der Insel der Landschaftskarte (20016,5 / 24903);
die Landschaftskarte zeichnet diese Insel vergrößert (590 x 1.049 m), maßgeblich sind die 122 x 111 m aus dem Häuserbuch.
Bei Widerspruch zwischen Häuserbuch und Inselplan gilt der Inselplan (Leitfaden Pläne): Lindenreihe, Hauptturm, Orangerie.
Auf Simons Wunsch (30.12.2026) folgen Bootsanleger und Bootshaus dem Häuserbuch: Steg 16 m nach Süden, Bootshaus innen 17 x 5 m mit Tor zum Wasser an der Ostseite.
Weitere Abweichung vom Inselplan: Ufer im Nordosten 3 bis 9 m weiter außen, sonst stünden Parterre und Orangerie im Wasser.
Eigener fester Zufallsstartwert (1553), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Lundseeinseln.py [Zielordner]
schreibt Gesamtkarte_Schlosswerder.svg und Gesamtkarte_Fischerwerder.svg, ergänzt Strassenregister.json und Haltestellen.json.
"""
import contextlib, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_INSELN"): import Gesamtkarte_Osterlund                     # lädt alle vorigen Orte, schreibt in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, innen, abst
out = K.out
rng = np.random.default_rng(1553)
KON, SEE = P["kontur"], "#7fa9c4"
def pf(p, zu=True): return "M"+" L".join(f"{x:.2f},{y:.2f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
def ri(g): t = np.radians(g); return A(np.cos(t), np.sin(t))
def blatt(vb, lei, name, titel):                                 # neues Blatt beginnen
    out.clear(); w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]+lei}" font-family="Georgia, \'Times New Roman\', serif">')
    w(f"<title>Gesamtkarte der Lundharde – Ausschnitt {name}</title>"); w(f"<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt {name} -->")
    w(f'<defs><clipPath id="blatt"><rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}"/></clipPath></defs><g clip-path="url(#blatt)"><!-- Lundsee --><rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="{SEE}"/>')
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
# Seelinie 3 Frederikskoog – Reetum: Landschaftskarte führt sie durch beide Inseln, hier geht sie östlich daran vorbei
SL3 = A((19560, 24120), (20784, 25743), (21900, 26760), (22750, 27230), (23380, 27330), (23720, 27620), (24010, 28130), (24563, 28578))
def weich(p, n=2):
    for _ in range(n): p = np.vstack([p[:1]]+[np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p[:-1], p[1:])]+[p[-1:]])
    return p
SL3 = weich(SL3, 3)

# ======================================================== Schloßwerder ========================================================
MS = A(20016.5, 24903.); q = lambda *p: (np.array(p, float)-A(516.4, 478.8))/5.6+MS; q1 = lambda x, y: q((x, y))[0]
VS, LS_ = (19895, 24812, 250, 178), 26
INS = q((174.8, 464.8), (219.6, 319.2), (331.6, 218.4), (477.2, 168.0), (622.8, 179.2), (796.0, 266.0), (839.0, 345.0), (858.0, 476.0), (813.2, 621.6), (701.2, 733.6), (555.6, 789.6), (398.8, 778.4), (264.4, 700.0), (191.6, 588.0))
FLA = q((186.0, 465.1), (229.5, 324.4), (338.1, 227.5), (478.5, 179.1), (510.8, 167.9), (510.8, 779.1), (402.7, 767.9), (272.7, 692.4), (202.1, 584.2))          # Außenkante der fünf Flügel
HOF = q((253.2, 465.2), (272.7, 375.9), (340.9, 294.7), (450.6, 240.3), (478.5, 226.9), (479.8, 719.5), (390.7, 701.8), (293.8, 628.7), (254.2, 541.7))          # Innenkante
GAR = q((510.8, 184.8), (622.8, 179.2), (796.0, 266.0), (839.0, 345.0), (858.0, 476.0), (813.2, 621.6), (701.2, 733.6), (555.6, 789.6), (510.8, 767.2))
RT = [q1(*c) for c in ((229.5, 324.4), (338.1, 227.5), (478.5, 179.1), (402.7, 767.9), (272.7, 692.4), (202.1, 584.2))]
TOR, HT = q((163.6, 436.8), (258.8, 436.8), (258.8, 504.0), (163.6, 504.0)), q1(204, 394.1)
BECK = q((286.8, 431.2), (320.4, 397.6), (365.2, 397.6), (365.2, 543.2), (320.4, 543.2), (286.8, 509.6))
PRU, KAP, WIR = q((383.7, 372.4), (478.9, 372.4), (478.9, 574.0), (383.7, 574.0)), q((368.6, 285.0), (419.0, 259.8), (444.2, 310.2), (393.8, 335.4)), q((257.7, 549.4), (290.2, 621.0), (341.1, 598.1), (309.2, 526.4))
MUS, TER = q((528, 198), (644, 198), (644, 257.6), (528, 257.6)), q((528, 257.6), (644, 257.6), (644, 272), (528, 272))
ORA = q((790.8, 341.6), (830.0, 341.6), (830.0, 532.0), (790.8, 532.0))
LAEN, QUER_ = np.array([q1(510.8, 453.6), q1(852, 453.6)]), np.array([q1(667.6, 233.5), q1(667.6, 742)])
PAR = [("Voluten", (544.4, 274.4), "#d9c3a0", "#b5694a"), ("Flechtband", (678.8, 274.4), "#d2d1ca", "#f0efe8"), ("Blüte aus vier Blättern", (544.4, 476.), "#cfab62", "#8d6b45"), ("freier Rankenwurf", (678.8, 476.), "#d9c8a4", "#8fa0ae")]
UFER = q1(667.6, 746.4); STEG = np.array([UFER-A(0, 1.2), UFER+A(0, 16)])
bu_ = ein(A(.3, 1)); BOOT = re_(q1(715, 694), bu_, 18, 6)                      # außen 18 x 6 m, innen 17 x 5 m
KAI = q((846.8, 425.6), (914.0, 425.6), (914.0, 492.8), (846.8, 492.8))

blatt(VS, LS_, "Schloßwerder", ""); wellen(VS, 150, 5, .12, lambda c: innen(c, (INS-MS)*1.12+MS))
zug(SL3, "#e6f0f7", .8, "Seelinie 3 Frederikskoog – Reetum, östlich an der Insel vorbei", ' stroke-dasharray="5 3.6" stroke-opacity=".9"')
fl((INS-MS)*1.015+MS, "#6a91ab", "Schattenkante im Wasser"); fl(INS, "#cfc7b4", "Schloßwerder, Mauer am Inselrand, 122 x 111 m", KON, .35)
# --- Barockgarten ---
fl(GAR, "#a9c784", "Barockgarten, Osthälfte der Insel, Museumsteil", "#5f8a4a", .2)
WEG = "#e2d8bd"; GR = "#5c7d3f"
for a, b in (QUER_, LAEN): zug([a, b], "#b6a988", 4.6 if a[0] == b[0] else 6.6, ""); zug([a, b], WEG, 4.2 if a[0] == b[0] else 6.2, "Querweg, 4 m" if a[0] == b[0] else "Mittelachse vom Ostflügel zum Besucheranleger, 6 m")
[zug(np.array([q1(a, y), q1(667.6, y)]), WEG, 1.6, k) for a, y, k in ((589.2, 238, "Weg zum Museum"), (702, 690, "Weg zum Bootshaus"))]
for i, (n, (x, y), f1, f2) in enumerate(PAR):
    o = q1(x, y); c = o+A(10, 12); fl(o+A((0, 0), (20, 0), (20, 24), (0, 24)), f1, f"Parterre, {n}, Buchsbaum und farbiger Split", GR, .7); R = []
    fl(o+A((1.4, 1.4), (18.6, 1.4), (18.6, 22.6), (1.4, 22.6)), f2, "", GR, .25)
    if i == 0: R = [c+A(sx*(3+5.0*np.cos(t)*(1-t/9)), sy*(6.6+3.2*np.sin(t)*(1-t/9))) for sx in (1, -1) for sy in (1, -1) for t in np.linspace(0, 8, 40)]; R = [np.array(R[k:k+40]) for k in range(0, 160, 40)]
    if i == 1: R = [np.array([c+A(x_, s*y_) for x_ in (0,)]+[c+A(0, 0)]) for s in ()]+[np.array([c+A(np.sin(t*.76+v)*6.6, t*1.5) for t in np.linspace(-6.2, 6.2, 90)]) for v in (0, 2.09, 4.19)]
    if i == 2: R = [np.array([c+ri(g+z)*(3.8+6.2*np.cos(np.radians(z)*2.)) for z in np.linspace(-45, 45, 24)]) for g in (45, 135, 225, 315)]+[np.array([c+ri(g+z)*(3.8+3.4*np.cos(np.radians(z)*2.)) for z in np.linspace(-45, 45, 24)]) for g in (45, 135, 225, 315)]
    if i == 3: R = [np.array([c+A(m*(5.4+2.*np.sin(5.2*t+.6)), -9.6+18.6*t) for t in np.linspace(0, 1, 50)]) for m in (1, -.92)]+[np.array([c+A(m*(4.6-1.5*np.cos(z)*(1-z/9)+(.6 if m > 0 else 0)), y+1.6*np.sin(z)*(1-z/9)) for z in np.linspace(0, 6.5, 26)]) for m, y in ((1, -7), (-1, -5.6), (1, 6.4), (-1, 7.4))]
    R = [np.array([np.clip(v, o+A(1.8, 1.8), o+A(18.2, 22.2)) for v in p]) for p in R]; sam(R, f'fill="none" stroke="{GR}" stroke-width=".55" stroke-linejoin="round"', "Broderie aus Buchsbaum", False)
    kreis(c, 3.2, f1, "rundes Mittelmotiv", f' stroke="{GR}" stroke-width=".8"')
    if i == 0: kreis(c, 1.3, "#4d7038", "Kugel")
    elif i == 1: kreis(c, 1.3, "#4d7038", "Kegel"); kreis(c, .35, "#8fb06a")
    elif i == 2: kreis(c, 1.3, "#4d7038", "Spirale"); zug(np.array([c+ri(t*57)*t*.1 for t in np.linspace(0, 12, 40)]), "#a9c784", .22)
    else: fl(re_(c, ri(45), 2.2, 2.2), "#4d7038", "Pyramide"); [zug([c, c+ri(g)*1.55], "#a9c784", .15) for g in (0, 90, 180, 270)]
B = q1(667.6, 453.6); kreis(B, 7.4, "#efe8d6", "Springbrunnen, Sockelring aus Marmor", f' stroke="{KON}" stroke-width=".2"'); kreis(B, 6, "#9dc0d8", "Springbrunnen, Becken", ' stroke="#c9a24a" stroke-width=".5"')
for k in range(8): kreis(B+ri(k*45)*5.9, .45, "#c9a24a", "Muschel am Beckenrand" if k == 0 else "")
for r, f in ((3, "#efe8d6"), (2.2, "#b9d3e3"), (1.4, "#efe8d6"), (.7, "#c9a24a")): kreis(B, r, f, "", ' stroke="#8f8877" stroke-width=".1"')
LI = [q1(x, 625) for x in (541, 574, 607, 640, 697, 728, 759)]            # Inselplan: y 677,6; 9,4 m nach Norden, Platz für das Bootshaus, sonst stünde eine Linde im Weg und eine im Wasser
w("<!-- Lindenreihe, sieben Linden, in Kastenform geschnitten -->"); [fl(re_(c, A(1, 0), 4.7, 4.4), "#5f8442", "", "#3f5c2c", .2) for c in LI]; [fl(re_(c-A(.3, .3), A(1, 0), 3.1, 2.8), "#6f9450") for c in LI]
[fl(re_(q1(x, 647), A(1, 0), 2, .6), "#b9b3a2", "Steinbank", KON, .1) for x in (574, 624)]
fl(ORA, "#cfe0dc", "Orangerie, Glasbau, 34 x 7 m", KON, .35); sam([[q1(790.8, y), q1(830, y)] for y in np.arange(353, 530, 11.75)]+[[q1(810.4, 341.6), q1(810.4, 532)]], 'fill="none" stroke="#7d8f84" stroke-width=".22"', "Glassprossen", False)
fl(q((790.8, 442), (836, 442), (836, 465), (790.8, 465)), "#ded3b4", "Weg über das Dach der Orangerie zum Besucheranleger"); sam([[q1(790.8, y), q1(836, y)] for y in (442, 465)], f'fill="none" stroke="{P["papier"]}" stroke-width=".45"', "Balustrade", False)
fl(TER, "#e2d9c2", "Caféterrasse mit Balustrade", KON, .2)
for x, y in ((543, 265), (560, 265), (577, 265), (594, 265), (611, 265), (628, 265)): kreis(q1(x, y), .85, "#efe6cf", "Sonnenschirm" if x == 543 else "", ' stroke="#a89a78" stroke-width=".15"')
# --- Hof des Schlosses ---
fl(FLA, "#c7bda6", "R-39 Wasserschloss, Mauerring der fünf Flügel", KON, .4); fl(HOF, "#9fbf78", "Schlosshof, Wiese", KON, .25)
BEET = []
for a, b in ((q1(280, 372), q1(338, 303)), (q1(284, 617), q1(262, 566)), (q1(302, 630), q1(385, 692))):
    u = ein(b-a); n = quer(u); n = n if ((HOF.mean(0)-a)@n) > 0 else -n; c = (a+b)/2+n*1.5; BEET.append(re_(c, u, np.hypot(*(b-a))-1, 1.7))
sam(BEET, 'fill="#86a862" stroke="#5f8a4a" stroke-width=".15"', "Staudenrabatten an den Flügelwänden")
for r in BEET:
    for _ in range(26): t = rng.random(2); kreis(r[1]+(r[0]-r[1])*(.04+.92*t[0])+(r[2]-r[1])*(.15+.7*t[1]), .2, ("#d889a8", "#7f8fd0", "#f4f1ea")[int(rng.integers(0, 3))])
KIES = "#ded3b4"
for v in (((383.7, 473.2), (365.2, 473.2)), ((404.4, 330.4), (387.6, 372.4)), ((324.9, 574.0), (350, 549)), ((372, 551), (400, 640), (396, 700)), ((372, 390), (352, 360), (330, 312)), ((365, 473), (374, 473), (374, 551)), ((374, 473), (374, 385), (396, 340))): zug(q(*v), "#b6a988", 1.5, ""); zug(q(*v), KIES, 1.2, "Schotterweg im Hof", ' stroke-linecap="round"')
fl((BECK-BECK.mean(0))*1.12+BECK.mean(0), "#b9b3a2", "gepflasterter Rand des Beckens, Naturstein", KON, .15); fl(BECK, "#6fa8c9", "Wasserbecken im Hof", "#4e7f9c", .3)
fl(q((255, 456.2), (290, 456.2), (290, 484.6), (255, 484.6)), "#6fa8c9", "Durchfahrt zum Hof"); sam([[q1(x, 462), q1(x, 482)] for x in (366.5, 368.3, 370.1, 371.9)], 'fill="none" stroke="#6a625a" stroke-width=".16"', "vier Stufen am Becken", False)
[kreis(q1(367.5, y), .35, P["schwarz"], "Poller") for y in (459, 485)]; boot(q1(357.5, 448), A(0, -1), 5.7, 2.45, "#5b7f8c", "„Ferdinand“, Jeanneau Merry Fisher 605, 5,7 m")
BAE = [((285, 395), 3.1), ((345, 327), 3.6), ((455, 285), 2.9), ((432, 352), 3.3), ((315, 585+22), 0), ((353, 600), 3.6), ((404, 622), 4.2), ((452, 640), 3.4), ((421, 672), 3.0), ((458, 690), 2.4), ((340, 640), 3.0)]
w("<!-- alte Linden und Kastanien im Hof -->"); [baum(q1(*c), r) for c, r in BAE if r]
fl(re_(q1(404, 600)+A(0, .4), A(1, 0), 1.8, .5), "#b9b3a2", "Steinbank unter der größten Kastanie", KON, .08)
for c in ((377, 520), (462, 335-32), (452, 616)): fl(re_(q1(*c), A(0, 1), 1.7, .5), "#7a5a34", "Gartenbank", KON, .08)
kreis(q1(300, 521-8+10), .55, "#5a5346", "runder Tisch mit vier Stühlen"); [kreis(q1(300, 523)+ri(g)*1.0, .25, "#5a5346") for g in (45, 135, 225, 315)]
# --- Dächer ---
ZI, ZI2 = "#b0654a", "#9c5640"
w(f'<!-- R-39 Fünf Flügel, drei Geschosse, Steildächer in Ziegel --><path fill-rule="evenodd" d="{pf((FLA-MS)*1+MS)}{pf(HOF)}" fill="{ZI}" stroke="{KON}" stroke-width=".35"/>')
MI = np.array([(FLA[i]+h)/2 for i, h in ((0, HOF[0]), (1, HOF[1]), (2, HOF[2]), (3, HOF[3]*.5+HOF[4]*.5))]+[q1(495, 197), q1(495, 749)]+[(FLA[i]+h)/2 for i, h in ((6, HOF[6]), (7, HOF[7]), (8, HOF[8]))])
RI = []
R_a, R_i = np.vstack([FLA, FLA[:1]]), np.vstack([HOF, HOF[:1]])
for p, s in ((R_a, 1), (R_i, -1)):
    for a, b in zip(p[:-1], p[1:]):
        u = ein(b-a); n = quer(u); n = n if innen((a+b)/2+n*s*.5, FLA) and not innen((a+b)/2+n*.8, HOF) else -n
        for t in np.arange(.8, np.hypot(*(b-a))-.4, 1.1): RI.append(np.array([a+u*t+n*.4, a+u*t+n*2.6]))
sam([r for r in RI if innen(r[1], FLA) and not innen(r[1], HOF)], f'fill="none" stroke="{ZI2}" stroke-width=".16"', "Dachziegel", False)
zug(np.vstack([MI, MI[:1]]), P["fachwerk"], .4, "Dachfirste der fünf Flügel"); sam([[FLA[i], h] for i, h in ((1, HOF[1]), (2, HOF[2]), (7, HOF[7]), (8, HOF[8]))]+[[q1(479, 227), q1(510.8, 168)], [q1(479.8, 719.5), q1(510.8, 779)]], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".22"', "Grate", False)
for h, n, qu in ((PRU, "Prunksaal über dem Gartensaal, 17 x 36 m", 0), (KAP, "Schlosskapelle", 0), (WIR, "Wirtschaftshof, Küche, Technik und Verwaltung", 1)):
    fl(h, "#bd7355", f"R-39 {n}", KON, .35); a, b, c, d_ = h; L1, L2 = np.hypot(*(b-a)), np.hypot(*(c-b)); p1, p2 = ((a+b)/2, (c+d_)/2) if L1 < L2 else ((b+c)/2, (d_+a)/2); u = ein(p2-p1); m = min(L1, L2)/2; s1, s2 = p1+u*m*.8, p2-u*m*.8
    e = [(a, s1), (b, s1), (c, s2), (d_, s2)] if L1 < L2 else [(b, s1), (c, s1), (d_, s2), (a, s2)]; sam([[s1, s2]]+[list(x) for x in e], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".28"', "First und Grate", False)
kreis(q1(406, 297), .5, "#c9a24a", "Dachreiter der Kapelle")
for h, n, f in ((MUS, "Museumsgebäude mit Café, 21 x 11 m", "#bd7355"), (BOOT, "Bootshaus, Backstein, innen 17 x 5 m", "#8f5a45")):
    fl(h, f, f"R-39 {n}", KON, .3); a, b, c, d_ = h; e = ((a+b)/2, (c+d_)/2) if np.hypot(*(b-a)) < np.hypot(*(c-b)) else ((b+c)/2, (d_+a)/2); zug(e, P["fachwerk"], .28)
OKT = lambda c, r: np.array([c+ri(22.5+45*k)*r for k in range(8)])
def haube(c, r, n, f=("#6f8f86", "#86a69c", "#a5bfb5")):
    kreis(c, r, "#c9bfa6", n, f' stroke="{KON}" stroke-width=".35"'); kreis(c, r*.86, f[0], "", f' stroke="#4d665f" stroke-width=".15"'); sam([[c+ri(g)*r*.3, c+ri(g)*r*.86] for g in range(0, 360, 45)], 'fill="none" stroke="#4d665f" stroke-width=".16"', "Grate der welschen Haube", False); kreis(c, r*.52, f[1]); kreis(c, r*.24, f[2], "Laterne", ' stroke="#4d665f" stroke-width=".15"'); kreis(c, .25, "#c9a24a")
for i, c in enumerate(RT): haube(c, 5, f"Rundturm {i+1} mit welscher Haube, 22 bis 26 m hoch")
fl(TOR, "#a4583f", "Torbau über dem Rundbogentor, eigenes Dach, 17 x 12 m", KON, .4); a, b, c, d_ = TOR; s1, s2 = (a+d_)/2+A(5, 0), (b+c)/2-A(5, 0); sam([[s1, s2], [a, s1], [d_, s1], [b, s2], [c, s2]], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".3"', "First und Grate", False)
fl(q((135, 452), (143, 452), (143, 478), (135, 478)), "#4a443c", "Rundbogentor, zweiflügeliges Holztor", KON, .2); [kreis(q1(141, y), 1.0, "#7f9f5c", "Kletterrosen und wilder Wein" if y == 449 else "") for y in (449, 443, 482, 488)]
fl(OKT(HT, 9), "#c9bfa6", "Hauptturm, achteckig, 62 m hoch", KON, .5); fl(OKT(HT, 7.6), "#6f8f86", "", "#4d665f", .2); sam([[HT, HT+ri(22.5+45*k)*7.6] for k in range(8)], 'fill="none" stroke="#4d665f" stroke-width=".25"', "Grate", False); fl(OKT(HT, 3.4), "#86a69c", "", "#4d665f", .2); fl(OKT(HT, 1.6), "#dbe8ee", "verglaste Laterne", "#4d665f", .2); kreis(HT, .35, "#c9a24a")
# --- Anleger ---
fl(KAI, "#cfc7b4", "Besucheranleger, Kaimauer aus Sandstein, 12 x 12 m", KON, .3); fl(q((836, 437), (850, 437), (850, 470), (836, 470)), "#e6dfca", "Freitreppe", KON, .15); sam([[q1(x, 437), q1(x, 470)] for x in (839, 841.8, 844.6, 847.4)], 'fill="none" stroke="#8f8877" stroke-width=".15"', "Stufen", False)
[kreis(q1(853, y), .5, "#c9a24a", "Kandelaber", f' stroke="{KON}" stroke-width=".1"') for y in (432, 475)]; fl(re_(q1(843, 482), A(1, 0), 2.4, 1.8), "#bd7355", "überdachte Wartenische", KON, .15); [kreis(q1(911, y), .28, "#c9a24a", "Ring zum Festmachen" if y == 435 else "") for y in (435, 459, 483)]
sam([re_(STEG[1]-A(0, 16)*t, A(1, 0), 2., .45) for t in (0, .25, .5, .75)], 'fill="#6b5a3a"', "Rammpfähle aus Eiche"); zug(STEG, KON, 1.3, ""); zug(STEG, "#b9a27a", 1.0, "Bootsanleger der Familie, Holzsteg, 16 m nach Süden")
fl(re_(STEG[1]-A(.1, 3.5), A(0, 1), 7, 1.2), "#b9a27a", "Steg am äußeren Ende auf 1,20 m verbreitert", KON, .12); sam([[UFER+A(-1.5, -y), UFER+A(1.5, -y)] for y in (.2, .55, .9, 1.25)], 'fill="none" stroke="#7d6a48" stroke-width=".18"', "Holztreppe, vier Stufen", False)
zug(np.array([(BOOT.mean(0)+bu_*9.05)+quer(bu_)*k*1.7 for k in (1, -1)]), "#4a443c", .6, "Tor des Bootshauses zum Wasser")
boot(UFER+A(2.7, 9.4), A(0, 1), 10.1, 3.61, "#2f6f73", "„Antonia“, ehemaliges Seenotrettungsboot, 10,1 m")
def segel(c, u, l, b): n = quer(u); p = np.array([c+u*l*(t-.5)+n*s*b/2*np.sin(np.pi*min(1, (1-t)*.5/.42) if t > .58 else np.pi*(.28+.22*t/.58)) for s, T in ((1, np.linspace(0, 1, 14)), (-1, np.linspace(1, 0, 14))) for t in T]); fl(p, "#8a5a34", "„Elisabeth“, Forban 5, Segelyacht", KON, .15); fl(re_(c-u*l*.05, u, l*.34, b*.5), "#e8e0c8", "", KON, .08); kreis(c+u*l*.12, .18, KON, "Mast"); zug(np.array([c+u*l*.12, c-u*l*.3]), P["papier"], .28)
segel(UFER+A(-2.1, 10.6), A(0, 1), 9., 2.4)                          # Länge der „Elisabeth“ in keinem Band belegt, 9 m angenommen
# --- Nummern und Beschriftung ---
SWH = [("1", "Wasserschloss Schloßwerder", q1(495, 640), HOF.mean(0)), ("2", "Museum mit Café", MUS.mean(0), None), ("3", "Orangerie", ORA.mean(0), None), ("4", "Bootshaus", BOOT.mean(0), None)]
w("<!-- Hausnummern -->")
for n, _, c, _ in SWH: c = {"1": q1(495, 660), "2": MUS.mean(0), "3": q1(810.4, 380), "4": BOOT.mean(0)}[n]; kreis(c, 1.75, P["papier"], "", f' stroke="{KON}" stroke-width=".15"'); txt(c+A(0, .9), n, 2.5, fett=True, halo=False)
T = lambda x, y, s, g=2.6, **k: txt(q1(x, y), s, g, **k)
T(431, 520, "Prunksaal", 2.6, fett=True); T(406, 317, "Kapelle", 2.4, fett=True); T(300, 580, "Wirtschafts-", 2, fett=True); T(300, 592, "hof", 2, fett=True); T(326, 476, "Becken", 2, kursiv=True); T(428, 652, "Schlosshof", 2.6, kursiv=True)
T(150, 382, "Hauptturm, 62 m", 3, fett=True, anker="end"); T(150, 524, "Torbau mit Rundbogentor", 3, fett=True, anker="end"); T(586, 213, "Museum mit Café", 2.4, fett=True); T(667.6, 401, "Springbrunnen", 2.2, kursiv=True)
T(724, 240, "Barockgarten", 3.2, kursiv=True); T(848, 372, "Orangerie", 2.8, fett=True, anker="start"); T(752, 742, "Bootshaus", 2.8, fett=True, anker="start"); T(699, 805, "„Antonia“", 2, kursiv=True, anker="start"); T(644, 810, "„Elisabeth“", 2, kursiv=True, anker="end"); T(668, 856, "Bootsanleger der Familie", 2.6); T(598, 668, "Lindenreihe", 2.2, kursiv=True)
for a, s, wi in ((q1(252, 262), "Nordwestflügel", -41), (q1(400, 184), "Nordflügel", -19), (q1(206, 650), "Südwestflügel", 57), (q1(330, 755), "Südwestflügel", 30)):
    if s != "Südwestflügel" or wi == 30: txt(a, s, 2.4, wi, kursiv=True)
txt(q1(498, 480), "Ostflügel", 2.4, -90, kursiv=True)
HS_ = q1(925, 459); kreis(HS_, 2.1, P["papier"], "Haltestelle Schloßwerder", f' stroke="{P["rot"]}" stroke-width=".7"'); txt(HS_+A(0, 1), "H", 2.8, farbe=P["rot"], fett=True, halo=False); txt(HS_+A(3.2, 1.1), "Schloßwerder", 3.2, farbe=P["rot"], fett=True, anker="start"); txt(HS_+A(3.2, 4.4), "Rundfahrtschiffe", 2.4, farbe=P["rot"], anker="start")
txt(A(19901, 24823), "Schloßwerder", 9, fett=True, anker="start"); txt(A(19901, 24828.5), "Insel im Lundsee vor Reetum, 122 × 111 m · Westen Wohnbereich, Osten Museum", 3.3, anker="start"); txt(A(19902, 24902), "← nach Reetum", 3.4, kursiv=True, anker="start"); txt(A(20108, 24862), "Seelinie 3", 3, 52.9, farbe="#24506e", kursiv=True, halo=False); txt(A(19925, 24975), "Lundsee", 8, 0, "#24506e", kursiv=True, halo=False)
w("</g>"); leiste(VS, LS_, ((ZI, "Schloss und Museum"), ("#6f8f86", "Turmhaube"), ("#8f5a45", "Bootshaus"), ("#a9c784", "Garten"), (GR, "Buchsbaum"), ("#5f8442", "Bäume"), (WEG, "Weg"), ("#cfc7b4", "Mauer, Kai"), (SEE, "Lundsee")), 3, 47, 10, "40 m", ""); SVG_S = "\n".join(out)

# ======================================================== Fischerwerder ========================================================
VF, LF = (22640, 27250, 1180, 1290), 105
f = lambda *p: np.array(p, float)/.78+A(22712.7, 27319.2); f1 = lambda x, y: f((x, y))[0]
ROH = f((540.5, 120.0), (253.2, 153.2), (150.0, 285.8), (150.0, 621.1), (212.6, 753.8), (293.7, 827.5), (385.8, 834.8), (518.5, 786.9), (599.5, 661.6), (610.6, 193.7)); GRN = f((522.5, 163.2), (267.4, 197.7), (181.9, 320.1), (192.9, 602.3), (239.2, 715.2), (305.3, 782.1), (383.6, 788.0), (495.6, 746.0), (559.5, 637.4), (583.1, 231.6))
NU = "FFDFHFDFFHDFFHDF"                                          # Ferienwohnung, Dauerbewohner, Fischerhütte; Reihenfolge des Inselplans
ACHS = [((541.7, 117.1), (549.6, 98.4)), ((417.8, 131.1), (420.2, 110.9)), ((293.6, 145.3), (289.5, 125.5)), ((200.1, 216.8), (190.2, 199.1)), ((147.7, 323.2), (132.6, 309.7)), ((147.0, 442.5), (128.0, 435.6)), ((147.0, 562.4), (127.0, 565.9)), ((174.4, 679.9), (158.5, 692.5)),
        ((260.1, 800.9), (252.5, 819.7)), ((386.0, 837.9), (386.9, 858.2)), ((500.8, 796.6), (509.5, 814.9)), ((578.8, 699.5), (594.2, 712.6)), ((604.4, 584.4), (624.0, 589.5)), ((607.2, 465.9), (626.9, 461.1)), ((609.4, 347.8), (625.7, 335.8)), ((611.6, 230.3), (624.4, 214.6))]
PFAD = [((539.3, 122.9), (532.7, 138.7), (531.5, 168.5), (524.3, 180.6)), ((417, 137.3), (415, 154.3), (420.2, 158), (386.6, 191.8), (374.4, 455.4)), ((294.9, 151.5), (298.3, 168.3), (298.6, 195.7), (325.7, 216.7)), ((203.1, 222.2), (211.5, 237.2), (217.5, 264.7), (244.4, 268.2)), ((152.3, 327.4), (165.1, 338.8), (196.6, 357), (248.6, 392.3), (345, 470)), ((152.9, 444.7), (169, 450.5), (193.3, 462.6), (206.2, 479.8)),
        ((153.1, 561.4), (170, 558.4), (206.8, 543), (248.7, 527.6)), ((179.3, 676), (192.8, 665.4), (203.5, 649.5), (223.7, 643.6), (350, 482.5)), ((262.4, 795.1), (268.8, 779.2), (265.4, 728), (322.5, 699.4)), ((385.7, 831.7), (384.9, 814.5), (386, 770.5), (359.5, 738.7)), ((498.2, 790.9), (490.8, 775.4), (474.6, 726.4), (433.8, 685.6)), ((574, 695.4), (560.9, 684.3), (516.5, 666.7), (485.3, 613.9), (372, 480)),
        ((598.3, 582.8), (581.7, 578.5), (572.5, 590.9), (530.6, 570.9)), ((601.1, 467.4), (584.4, 471.5), (542.7, 459.6), (498.6, 488)), ((604.4, 351.5), (590.6, 361.8), (563.4, 369.3), (551.9, 382.8), (385.6, 460)), ((607.7, 235.1), (596.8, 248.4), (587.4, 267.9), (550.4, 311.6))]
REIH = [13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 15, 14]   # rechtsherum ab dem Fähranleger
ART = {"F": ("Ferienwohnung", "#a8322a"), "D": ("dauerhaft bewohnt", "#8a4a2a"), "H": ("Fischerhütte", "#6f5638")}
RORBU = []
for nr, i in enumerate(REIH, 1):
    a, b = f(*ACHS[i]); u = ein(b-a); RORBU.append(dict(nr=str(nr), art=NU[i], u=u, mitte=a, haus=re_(a, u, 11, 8), steg=np.array([a+u*5.4, b]), pfad=weich(f(*PFAD[i]), 2)))
# Uferlinie: Verlauf des Inselplans, zwischen den Häusern leicht unregelmäßig, Ecken gerundet
def ufer(p, amp, sta, seed):
    r = np.random.default_rng(seed); q_ = []; ph = r.uniform(0, 6.28, 6)
    for a, b in zip(p, np.roll(p, -1, 0)):
        for t in np.arange(0, 1, 7/np.hypot(*(b-a))): q_.append(a+(b-a)*t)
    q_ = np.array(q_); n = len(q_); g = np.array([min([np.hypot(*(x-h["mitte"])) for h in RORBU]+[np.hypot(*(x-f1(605, 451.5)))]) for x in q_]); fr = np.clip((g-14)/35, 0, 1) if sta else np.ones(n)
    gl = q_.copy()
    for _ in range(14): gl = (np.roll(gl, 1, 0)+gl*2+np.roll(gl, -1, 0))/4
    q2 = q_+(gl-q_)*fr[:, None]; s = np.arange(n)/n*6.28; z = sum(np.sin(s*k+ph[j])*c for j, (k, c) in enumerate(((9, .8), (17, .7), (29, .6), (43, .5), (61, .35), (83, .25)))); m = p.mean(0)
    return np.array([x+ein(x-m)*zz*amp*ff for x, zz, ff in zip(q2, z, fr)])
UF = np.clip(ufer(ROH, 2.6, True, 11), ROH.min(0), ROH.max(0)); GR_ = ufer(GRN, 4.5, False, 12)
FANL, FWEG = re_(f1(616.45, 451.5), A(1, 0), 44, 10), weich(np.vstack([f((599.3, 451.5)), f((500, 456)), f((385.6, 463.5))]), 2)
GEM, SAU = f((345.0, 455.4), (385.6, 455.4), (385.6, 475.7), (345.0, 475.7)), f((351.2, 480.4), (368.4, 480.4), (368.4, 492.8), (351.2, 492.8))
FELS = [f((209.8, 252.0), (252.9, 270.2), (246.2, 286.0), (203.1, 267.8)), f((538.8, 365.1), (575.8, 344.9), (583.3, 358.5), (546.3, 378.7)), f((242.2, 720.8), (291.4, 705.6), (296.5, 722.0), (247.3, 737.2)), f((524.0, 656.2), (556.2, 678.2), (548.2, 689.8), (516.0, 667.8))]
WIESE = [(GEM.mean(0)+A(20, 70), 62), (f1(440, 300), 58), (f1(290, 610), 52), (f1(480, 550), 46), (f1(250, 330), 40), (f1(420, 720), 40)]
KIE = []
RA = {}
wege_ = [h["pfad"] for h in RORBU]+[FWEG]
while len(KIE) < 1500:
    c = GR_.min(0)+rng.random(2)*(GR_.max(0)-GR_.min(0)); r = rng.uniform(2.6, 5.2)
    if not innen(c, GR_) or any(np.hypot(*(c-m)) < R*rng.uniform(.8, 1.15) for m, R in WIESE) or any(innen(c, x) for x in FELS): RA["x"] = RA.get("x", 0)+1; continue
    if np.hypot(*(c-GEM.mean(0))) < 46 or any(abst(c, p) < r+.6 for p in wege_): continue
    k = (int(c[0]//11), int(c[1]//11)); nb = [x for i in (-1, 0, 1) for j in (-1, 0, 1) for x in RA.get((k[0]+i, k[1]+j), ())]
    RA["n"] = RA.get("n", 0)+1
    if RA["n"] > 60000: break
    if any(np.hypot(*(c-x[0])) < (r+x[1])*.72 for x in nb): continue
    KIE.append((c, r)); RA.setdefault(k, []).append((c, r))
blatt(VF, LF, "Fischerwerder", ""); wellen(VF, 420, 20, .45, lambda c: innen(c, (ROH-ROH.mean(0))*1.12+ROH.mean(0)) or innen(c+A(20, 0), (ROH-ROH.mean(0))*1.12+ROH.mean(0)))
zug(SL3, "#e6f0f7", 3, "Seelinie 3 Frederikskoog – Reetum, östlich an der Insel vorbei", ' stroke-dasharray="22 16" stroke-opacity=".75"')
fl((UF-ROH.mean(0))*1.035+ROH.mean(0), "#96bbd1", "flaches Wasser am Ufer"); fl(UF, "#dfd8bd", "R-38 Fischerwerder, 590 x 916 m, Ufer", KON, 1); fl(GR_, "#b3cf8d", "Wiese")
w('<!-- Kiefernbestand --><g fill="#5f8a4a" stroke="#3f5f30" stroke-width=".35">'); [w(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r:.1f}"/>') for c, r in KIE]; w('</g><g fill="#7da35f">'); [w(f'<circle cx="{c[0]-r*.2:.1f}" cy="{c[1]-r*.2:.1f}" r="{r*.45:.1f}"/>') for c, r in KIE]; w("</g>")
for r in FELS:                                                    # Felsrippen: gebrochene Platten statt eines Rechtecks
    a, u, v = r[0], r[1]-r[0], r[3]-r[0]; o_ = np.array([a+u*x+v*(y+z) for x, y, z in [(t, 0, rng.uniform(-.12, .22)) for t in np.linspace(0, 1, 9)]+[(t, 1, rng.uniform(-.22, .12)) for t in np.linspace(1, 0, 9)]])
    fl(o_, "#b9b3a2", "Felsrippe am Ufer", "#6a625a", .8); sam([[a+u*t+v*.1, a+u*(t+.05)+v*.85] for t in (.14, .3, .47, .63, .82)], 'fill="none" stroke="#8f8877" stroke-width=".9"', "Klüfte", False)
for h in RORBU: zug(h["pfad"], "#8f7f58", 1.7, ""); zug(h["pfad"], "#e0d3a8", 1.2, "Trampelpfad")
zug(FWEG, "#8f7f58", 2.4, ""); zug(FWEG, "#e0d3a8", 1.8, "Trampelpfad vom Fähranleger zum Gemeinschaftshaus")
fl(FANL, "#b9a27a", "Fähranleger an der Ostseite, 44 x 10 m", KON, .7); sam([[FANL[1]+(FANL[0]-FANL[1])*t, FANL[2]+(FANL[3]-FANL[2])*t] for t in np.linspace(.04, .96, 22)], 'fill="none" stroke="#7d6a48" stroke-width=".35"', "Bohlen", False)
def rorbu(h, l, b, fa, komm, sw=.35):
    c, u = h.mean(0), ein(h[0]-h[1]); fl(h, fa, komm, P["papier"], 1.1); fl(re_(c, u, l+1.1, b+1.1), "none", "", KON, sw); n = quer(u); sam([[c+n*b/2*s+u*l*t, c+u*l*t] for s in (1, -1) for t in np.linspace(-.42, .42, 9)], 'fill="none" stroke="#5a1a16" stroke-opacity=".45" stroke-width=".25"', "Dachbretter", False); zug(np.array([c-u*l/2, c+u*l/2]), P["papier"], .5, "First")
for h in RORBU:
    u, n = h["u"], quer(h["u"]); [kreis(h["mitte"]+u*x+n*s*3.6, .55, "#4a443c", "Pfahl" if x == 0 and s == 1 else "") for x in (0, 2.6, 5.6) for s in (1, -1)]
    zug(h["steg"], KON, 2.6, ""); zug(h["steg"], "#b9a27a", 2, "eigener Steg"); e = ART[h["art"]]; rorbu(h["haus"], 11, 8, e[1], f"R-38 Rorbu-Haus, {e[0]}, Fischerwerder {h['nr']}")
    if h["art"] != "F": boot(h["steg"][1]-u*5+n*2.9, u, 7.5 if h["art"] == "H" else 5, 2.5 if h["art"] == "H" else 1.9, "#8a1216" if h["art"] == "H" else "#5b7f8c", "Fischerboot" if h["art"] == "H" else "Boot der Bewohner")
rorbu(GEM, *[np.hypot(*(GEM[1]-GEM[0])), np.hypot(*(GEM[2]-GEM[1]))], "#8a6a4a", "R-38 Gemeinschaftshaus, Fischerwerder 17", .6); rorbu(SAU, *[np.hypot(*(SAU[1]-SAU[0])), np.hypot(*(SAU[2]-SAU[1]))], "#a8322a", "Sauna am Gemeinschaftshaus")
w("<!-- Hausnummern -->")
for h in RORBU: c = h["mitte"]-h["u"]*13; kreis(c, 6, P["papier"], "", f' stroke="{KON}" stroke-width=".5"'); txt(c+A(0, 3), h["nr"], 8.6, fett=True, halo=False)
c = GEM.mean(0); kreis(c, 6, P["papier"], "", f' stroke="{KON}" stroke-width=".5"'); txt(c+A(0, 3), "17", 8.6, fett=True, halo=False)
txt(GEM.mean(0)+A(0, -20), "Gemeinschaftshaus mit Sauna", 15, fett=True)
for r, dx, dy in zip(FELS, (0, 0, 0, 0), (28, -20, 26, 30)): txt(r.mean(0)+A(dx, dy), "Felsrippe", 11, kursiv=True)
for (m, _), s in zip(WIESE[1:4], ("Wiese",)*3): txt(m, s, 14, kursiv=True)
txt(f1(320, 260), "Kiefernbestand", 17, kursiv=True); txt(f1(460, 640), "Kiefernbestand", 17, kursiv=True); txt(bei(FWEG, 150)[0]+A(0, -6), "Trampelpfad", 11, -3, kursiv=True)
HF = f1(645, 451.5); kreis(HF, 9, P["papier"], "Haltestelle Fischerwerder", f' stroke="{P["rot"]}" stroke-width="3"'); txt(HF+A(0, 4.3), "H", 12, farbe=P["rot"], fett=True, halo=False); txt(HF+A(14, 5), "Fischerwerder", 15, farbe=P["rot"], fett=True, anker="start"); txt(HF+A(14, 20), "Fähranleger", 12, farbe=P["rot"], anker="start")
txt(A(22668, 27302), "Fischerwerder", 46, fett=True, anker="start"); txt(A(22670, 27326), "Insel im Süden des Lundsees, 590 × 916 m · sechzehn Rorbu-Häuser", 16, anker="start"); q_, u_ = bei(SL3, lage_ := 4150) if False else (A(23690, 27545), ein(A(330, 290))); txt(q_+A(12, -12), "Seelinie 3", 16, 45, "#24506e", kursiv=True, halo=False); txt(A(22745, 28440), "Lundsee", 44, 0, "#24506e", kursiv=True, halo=False)
w("</g>"); leiste(VF, LF, (("#a8322a", "Ferienwohnung"), ("#8a4a2a", "dauerhaft bewohnt"), ("#6f5638", "Fischerhütte"), ("#8a6a4a", "Gemeinschaftshaus"), ("#b9a27a", "Steg, Anleger"), ("#e0d3a8", "Trampelpfad"), ("#5f8a4a", "Kiefern"), ("#b3cf8d", "Wiese"), ("#b9b3a2", "Fels")), 3, 235, 50, "200 m", ""); SVG_F = "\n".join(out)

# ============================================================ Register ============================================================
S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}
ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
K.reg["strassen"]["Schloßwerder"] = dict(ort="Schloßwerder", quelle="skript", art="Insel, Gartenwege", breite=1.0, verlauf=[ru_(LAEN), ru_(QUER_)])
K.reg["strassen"]["Fischerwerder"] = dict(ort="Fischerwerder", quelle="skript", art="Insel ohne Straße, Trampelpfade", breite=1.2, verlauf=[ru_(h["pfad"]) for h in RORBU]+[ru_(FWEG)])
SWP = {"1": q1(495, 453.6), "2": MUS.mean(0), "3": ORA.mean(0), "4": BOOT.mean(0)}
GEB = [(n, "Schloßwerder", na, "R-39", SWP[n]) for n, na, *_ in SWH]+[(h["nr"], "Fischerwerder", None if h["art"] != "H" else "Fischerhütte", "R-38", h["mitte"]) for h in RORBU]+[("17", "Fischerwerder", "Gemeinschaftshaus mit Sauna", "R-38", GEM.mean(0))]
K.reg["hausnummern"] += [[round(float(c[0])), round(float(c[1])), n, s] for n, s, _, _, c in GEB]
K.reg["oeffentlich"] += [dict(name=na, nummer=kn, adresse=f"{s} {n}", x=round(float(c[0])), y=round(float(c[1])), ort=s) for n, s, na, kn, c in GEB if na]
K.reg["beschriftungen"] += [[round(float(c[0])), round(float(c[1])), na] for n, s, na, kn, c in GEB if na]
K.hal["haltestellen"] += [dict(ort="Schloßwerder", name="Schloßwerder", lage="Besucheranleger am Ostrand der Insel", x=round(float(KAI.mean(0)[0])), y=round(float(KAI.mean(0)[1])), linien=["Seerundfahrten der Weißen Flotte"], umstieg=[]),
                          dict(ort="Fischerwerder", name="Fischerwerder", lage="Fähranleger an der Ostseite der Insel", x=round(float(HF[0])), y=round(float(HF[1])), linien=[], umstieg=[])]
for n_, x in (("Gesamtkarte_Schlosswerder.svg", SVG_S), ("Gesamtkarte_Fischerwerder.svg", SVG_F), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    fla = lambda p: abs(np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]))/2
    print("doppelte Namen", [n for n in ("Schloßwerder", "Fischerwerder") if n in S_ALT], "Kiefern", len(KIE), "Linden", len(LI)); print("Fischerwerder ha roh/gezeichnet", round(fla(ROH)/1e4, 1), round(fla(UF)/1e4, 1), "Maße", np.ptp(UF, 0).round())
    print("Schloßwerder Maße", np.ptp(INS, 0).round(1), "Hof", np.ptp(HOF, 0).round(1)); print("Seelinie 3: Abstand Schloss-Kai", round(min(abst(x, SL3) for x in KAI)), "Fischerwerder", round(min(abst(x, SL3) for x in UF)), "Stege", round(min(abst(h["steg"][1], SL3) for h in RORBU)))
    for n, s, na, kn, c in GEB: print(" ", s, n, na or "", "" if s[0] == "S" or n == "17" else ART[RORBU[int(n)-1]["art"]][0])
