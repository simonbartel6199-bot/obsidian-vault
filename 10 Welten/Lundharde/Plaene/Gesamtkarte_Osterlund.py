#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 9: Osterlund, Rundling mit vierzehn Höfen im östlichen Bergland, freigegeben am 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 bis 8; diese bleiben unverändert und laufen zuerst.
Ortsgrenze, Wege und Mitte des Platzes stammen aus Osterlund_Ortsplan (Einheit / 0,2475 + 38910 / 38810), Landstraßen und Höhenlinie aus der Landschaftskarte (Einheit / 0,02117).
Der Ortsplan zeichnet das Dorf selbst (Platz, Hallenhäuser, Scheunen) vierfach vergrößert: ein Hallenhaus wäre sonst 210 m lang. Hier steht der Ring im Maßstab, um dieselbe Mitte und in denselben Richtungen.
Die Hofparzellen laufen als Keile vom Platz bis zu der Entfernung, in der sie im Ortsplan enden (614 m).
Eigener fester Zufallsstartwert (1746), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Osterlund.py [Zielordner]
schreibt Gesamtkarte_Osterlund.svg und ergänzt Strassenregister.json und Haltestellen.json um Osterlund.
"""
import contextlib, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_OSTERLUND"): import Gesamtkarte_Holtum                      # lädt alle vorigen Orte, schreibt in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, innen, abst
out = K.out; out.clear()
rng = np.random.default_rng(1746)

# ======================================================== Grundlagen aus dem Ortsplan ========================================================
VB = (38650, 38720, 4500, 4450); LEI = 330
Q = lambda *p: np.array(p, float)/.2475+A(38910, 38810)         # Ortsplan-Einheit -> Meter
q1 = lambda x, y: Q((x, y))[0]
M = q1(477.5, 556.4)                                            # Mitte des Dorfplatzes
def weich(p, n=2, zu=False):                                    # Eckenschnitt, Lage bleibt
    p = np.array(p, float)
    for _ in range(n):
        if zu: p = np.vstack([np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p, np.roll(p, -1, 0))])
        else: p = np.vstack([p[:1]]+[np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p[:-1], p[1:])]+[p[-1:]])
    return p
GRENZE = Q((295.5, 145.1), (260.4, 180.1), (272.1, 390.5), (237, 530.8), (108.4, 671), (108.4, 741.2), (155.2, 776.2), (377.3, 776.2), (482.5, 939.9), (576, 974.9), (634.4, 881.4), (634.4, 706.1), (692.9, 659.4), (844.8, 647.7), (891.6, 589.2), (879.9, 519.1), (809.7, 472.3), (564.3, 425.6), (447.4, 320.4), (400.6, 191.8), (353.9, 145.1))
VIER = 4.0; RP = 78/.2475/VIER                                   # Halbmesser des Platzes: 78,8 m
SCHRITT = 360/15; W0 = 177.4                                    # 15 gleiche Ausschnitte: die Zufahrt und vierzehn Höfe; Hof 1 (Feuerwehr) liegt bei 177,4°
def ri(g): t = np.radians(g); return A(np.cos(t), np.sin(t))     # Richtung, 0° = Osten, im Uhrzeigersinn
def wk(g, r): return M+ri(g)*r
WI = [W0+SCHRITT*i for i in range(14)]                          # Höfe rechtsherum ab der Zufahrt
def keil(g, r0, r1, b=SCHRITT/2-.35, n=5, luft=0.): return np.array([wk(g+x, r0) for x in np.linspace(-b, b, n)]+[wk(g+x, r1) for x in np.linspace(b, -b, n)])
# ---- Wege: Zufahrt von der Landstraße, drei Feldwege in den Lücken zwischen zwei Höfen
ZUF_ = np.vstack([Q((170.4, 703.8), (218.8, 680.5), (291.5, 645.7), (364.1, 610.8)), [wk(W0-SCHRITT, RP+60)], [wk(W0-SCHRITT, RP-4)]])
def feldweg(aussen, mitte):
    luecke = min((WI[i]+SCHRITT/2 for i in range(13)), key=lambda g: np.hypot(*(wk(g, 560)-q1(*mitte)))); return weich(np.vstack([[wk(luecke, RP-4)], [wk(luecke, 330)], [wk(luecke, 600)], Q(aussen)[:]]), 2), luecke
FN, gN = feldweg((304.8, 196.5), (410.8, 417.5)); FO, gO = feldweg((850.6, 567), (631.4, 560.8)); FS, gS = feldweg((564.3, 914.2), (513.8, 706))
FELD = [("nach Norden", FN), ("nach Osten", FO), ("nach Süden", FS)]
NK, SK, OK_, WK_ = q1(304.8, 196.5), q1(564.3, 914.2), q1(850.6, 567), q1(170.4, 703.8)
LST = [np.vstack([[WK_], A((39731, 40742)), [NK], A((39787, 38895), (39645, 38190))]), np.vstack([[SK], A((41271, 43363), (41422, 44417))]), np.vstack([[SK], A((42239, 42329), (43368, 41941))]), np.vstack([[OK_], A((43453, 40831), (44412, 40666))])]
HOEHE = [A((38356, 38961), (38592, 38909), (38829, 38871), (39112, 38833), (39490, 38810), (40057, 38800), (40765, 38791), (41427, 38777), (42135, 38767), (42844, 38772), (43410, 38781), (43977, 38772))]
# ---------------------------------------------------------------- Belegung ----------------------------------------------------------------
RAST, FL, Z = {}, [], 60.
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
# ======================================================== Der Ring: vierzehn Höfe ========================================================
NAME = {1: "Feuerwehr Osterlund", 2: "Hof Grotkopp", 3: "Hof Meins, Schmiede", 4: "Grundschule Osterlund", 5: "Hof Harms", 6: "Hof Kolbe", 7: "Hof Kramp", 8: "Osterlunder Apotheke",
        9: "Hof Timmen, KdoW", 10: "Hof Sievers, Käserei", 11: "Kirche Osterlund", 12: "Hof Hachmann", 13: "Hof Ehmke", 14: "Haus Vollertsen"}
EINR = {1: "#8a1216", 4: "#2f6b9e", 8: "#3f7a4a", 11: "#5a3521"}
HAEUSER, NEBEN, HOFR, KEILE, FLUR, OBST, BEETE, BAUM = [], [], [], [], [], [], [], []
ART = ["Acker", "Weide", "Acker", "Streuobst", "Weide", "Acker", "Acker", "Weide", "Streuobst", "Acker", "Weide", "Acker", "Streuobst", "Weide"]
for i, g in enumerate(WI):
    u = ri(g); q = quer(u); nr = i+1; k_ = 1 if i % 2 else -1
    l_, b_ = rng.uniform(49, 53), rng.uniform(19.5, 21); hc = wk(g, RP+4.5+l_/2); h = re_(hc, u, l_, b_)
    e = dict(nr=str(nr), str="Dorfplatz", haus=h, mitte=hc, u=u, q=q, name=NAME[nr], dach="Reet" if rng.random() < .6 else "Ziegel", l=l_, b=b_, g=g); HAEUSER.append(e); belege(h)
    sch = re_(wk(g, 171)+q*k_*4, q, 30, 13.5); stl = re_(wk(g, 150)-q*k_*20, u, 22, 9.5); HOFR.append(re_(wk(g, 149)+q*k_*2, u, 26, 30)); NEBEN += [(sch, "Scheune", e), (stl, "Stall", e)]; belege(sch); belege(stl)
    KEILE.append(keil(g, RP+1.5, 196))
    grenzen = [198, 300, 440, 614]                               # drei Schläge je Hof, innen kleiner
    for j, (a, c) in enumerate(zip(grenzen[:-1], grenzen[1:])):
        weg = [(g_, s) for g_ in (gN, gO, gS) for s in (1, -1) if abs((g_-g+180) % 360-180-s*SCHRITT/2) < .1]
        t = "Streuobst" if j == 0 else ART[(i*3+j) % 14]; FLUR.append((keil(g, a+1.5, c-1.5, SCHRITT/2-(.55 if a > 250 else .8)), t, e, g, a, c))
        if t == "Streuobst":
            for r in np.arange(a+12, c-6, 13):
                n = int((r*np.radians(SCHRITT-3))//12)
                for x in np.linspace(-1, 1, max(2, n)): OBST.append((wk(g+x*(SCHRITT/2-2.2), r)+rng.uniform(-1.2, 1.2, 2), rng.uniform(2.4, 3.6)))
    for s in (1, -1):                                           # schmale Gärten neben dem Haus, hinter dem Giebel
        for r in rng.uniform(100, 128, 2): BAUM.append((wk(g, r)+q*s*(b_/2+rng.uniform(2.6, 4)), rng.uniform(1.6, 2.4)))
    BEETE.append(re_(wk(g, 184)-q*k_*24, q, 20, 14))
for v in (ZUF_, FN, FO, FS): band(v, 9)
for v in LST: band(v, 14)
belege(np.array([wk(x, 625) for x in np.arange(0, 360, 12)]))    # der Ring mit seinen Keilen
# --- Schläge in den vier Ausläufern der Feldflur, längs der Wege ---
ACH = [ZUF_[::-1], FN, FO, FS]; SCHL = []
for p in ACH:
    L = lang(p)
    for se in (1, -1):
        for ab in range(4):
            s = 632.
            while s < L+60:                                      # Schlag an Schlag, so groß wie Platz ist
                for f in (1., .8, .6, .42):
                    l_, b_ = rng.uniform(190, 260)*f, 136*(f if f < .7 else 1); c, u = bei(p, min(s+l_/2, L-1)); c = c+u*max(0., s+l_/2-L+1); n = quer(u)*se; r = re_(c+n*(11+b_/2+ab*142), u, l_, b_)
                    if frei(re_(r.mean(0), u, l_+5, b_+4)) and all(innen(x, GRENZE) for x in re_(r.mean(0), u, l_+30, b_+30)): belege(r); SCHL.append((r, ("Acker", "Weide", "Acker", "Weide", "Streuobst", "Weide", "Acker")[len(SCHL) % 7], u)); s += l_+6; break
                else: s += 14
for r, t, u in SCHL:
    if t == "Streuobst":
        a, b = r[1]-r[0], r[2]-r[1]
        for x in np.arange(9, np.hypot(*a)-5, 13):
            for y in np.arange(9, np.hypot(*b)-5, 13): OBST.append((r[0]+ein(a)*x+ein(b)*y+rng.uniform(-1.2, 1.2, 2), rng.uniform(2.4, 3.6)))

# ============================================================ Zeichnen ============================================================
KON = P["kontur"]
w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+LEI}" font-family="Georgia, \'Times New Roman\', serif">')
w("<title>Gesamtkarte der Lundharde – Ausschnitt Osterlund</title>"); w("<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt Osterlund -->")
def pf(p, zu=True): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
rk = np.random.default_rng(77); KA_ = 460; kr = []               # Kronendach als Kachel wie in Holtum
for i in range(17):
    for j in range(17):
        c = A(i+.5+(j % 2)*.5, j+.5)*KA_/17+rk.uniform(-8, 8, 2); r = rk.uniform(8, 14.5); f = ("#7fa066", "#76985d", "#88a870", "#6e9156")[int(rk.integers(0, 4))]
        for dx in (-KA_, 0, KA_):
            for dy in (-KA_, 0, KA_):
                q = c+A(dx, dy)
                if -16 < q[0] < KA_+16 and -16 < q[1] < KA_+16: kr.append(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}" fill="{f}"/>')
def furchen(i, f, s): return f'<pattern id="{i}" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="{f}"/><path d="M0,3H6" stroke="{s}" stroke-width=".7"/></pattern>'
w(f'<defs><clipPath id="blatt"><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"/></clipPath><pattern id="buchen" width="{KA_}" height="{KA_}" patternUnits="userSpaceOnUse"><rect width="{KA_}" height="{KA_}" fill="#93b17a"/>{"".join(kr)}</pattern></defs><g clip-path="url(#blatt)">')
w(f'<!-- Großer Buchenwald im östlichen Bergland --><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="url(#buchen)"/>')
for h in HOEHE: zug(weich(h, 2), "#8a6a42", 3.5, "Höhenlinie der Landschaftskarte", ' stroke-opacity=".5"')
for p in LST: zug(p, "#b9cd97", 28, "Schneise der Landstraße")
G_ = weich(GRENZE, 1, True); fl(GRENZE, "#c6d8a2", "Feldflur von Osterlund, 4,75 km²"); w(f'<!-- Waldrand und Ortsgrenze --><path d="{pf(GRENZE)}" fill="none" stroke="#5d7f48" stroke-width="12" stroke-linejoin="round"/><path d="{pf(GRENZE)}" fill="none" stroke="{P["fachwerk"]}" stroke-width="5" stroke-dasharray="46 26" stroke-linejoin="round"/>')
FARB = {"Acker": "#ddd0a0", "Weide": "#bcd394", "Streuobst": "#b4cf8c"}
for t in FARB: sam([r for r, x, *_ in SCHL if x == t]+[r for r, x, *_ in FLUR if x == t], f'fill="{FARB[t]}" stroke="#7f9a5c" stroke-width="1.6"', {"Acker": "Äcker mit alten Getreidesorten", "Weide": "Weiden", "Streuobst": "Streuobstwiesen"}[t])
RIL = []
for r, t, *x in FLUR:
    if t == "Acker": _, g, a, c = x; RIL += [np.array([wk(g+z, a+5), wk(g+z, c-5)]) for z in np.linspace(-SCHRITT/2+1.4, SCHRITT/2-1.4, int((a+c)/2*np.radians(SCHRITT)/9))]
for r, t, u in SCHL:
    if t == "Acker": a, b = r[1]-r[0], r[2]-r[1]; RIL += [np.array([r[0]+b*f+a*.02, r[0]+b*f+a*.98]) for f in np.linspace(.05, .95, max(3, int(np.hypot(*b)/9)))]
sam(RIL, 'fill="none" stroke="#c4b47c" stroke-width=".9"', "Ackerfurchen", False)
w('<!-- Streuobst, alte Sorten --><g fill="#6f9450" fill-opacity=".85">'); [w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{r:.1f}"/>') for q, r in OBST]; w("</g>")
sam(KEILE, 'fill="#e3dcc0" stroke="#b6ac8a" stroke-width=".8"', "Hofparzellen, keilförmig zum Platz")
sam(BEETE, 'fill="#aecb84" stroke="#5f8a4a" stroke-width=".5"', "Bauerngärten"); sam(HOFR, 'fill="#d3c6a2" stroke="#a89a78" stroke-width=".4"', "Hofplätze")
# --- Wege ---
SAND, ASP, PFL = "#e4d3a0", "#b9b4a8", "#c2b8a6"
WEITER = [A((43368, 41941), (43118, 40907))]                         # K 417 weiter nach Norden, wie auf der Kreiskarte
for p in LST+WEITER: zug(p, KON, 7.4, "", ' stroke-linecap="round"'); zug(p, "#e8dcae", 6, "Landstraße, Verlauf nach der Landschaftskarte", ' stroke-linecap="round"')
for n, p in FELD: zug(p, KON, 3.8, ""); zug(p, SAND, 3.2, f"Feldweg {n} zur Landstraße, 3,2 m, ohne Namen")
zug(ZUF_, KON, 5.6, "", ' stroke-linecap="round"'); zug(ZUF_, ASP, 5, "Zufahrt, 5 m, asphaltiert, Regiobus", ' stroke-linecap="round"')
# --- Dorfplatz ---
kreis(M, RP+1.5, PFL, "Rundling, gepflastert", f' stroke="{KON}" stroke-width=".5"'); STEIN = [np.array([wk(x, RP-7.6), wk(x, RP+1.2)]) for x in np.arange(0, 360, 1.6)]
sam(STEIN, 'fill="none" stroke="#9d9382" stroke-width=".28"', "Pflaster", False); [kreis(M, r, "none", "", ' stroke="#9d9382" stroke-width=".28"') for r in (RP-5.4, RP-3.2, RP-1)]
kreis(M, RP-7.6, "#b9d190", "K-12 Dorfplatz, Wiese", ' stroke="#5f8a4a" stroke-width=".6"')
LI = q1(484.3, 553.1); LI = M+(LI-M)/VIER
for x in range(0, 360, 45): c = LI+ri(x+20)*16.5; fl(re_(c, quer(ri(x+20)), 2.4, .8), "#7a5a34", "Bank" if x == 0 else "", KON, .15)
for r, f in ((12.5, "#4d7038"), (10, "#5f8442"), (6.4, "#6f9450")): kreis(LI+(A(-1.2, -1.4) if r < 12 else 0), r, f, "K-12 Dorflinde, jahrhundertealt" if r > 12 else "")
kreis(LI, .9, "#5a4a2c", "Stamm der Dorflinde")
for i, e in enumerate(HAEUSER): v = e["mitte"]-e["u"]*(e["l"]/2); fl(re_(v-e["u"]*2.4, e["u"], 5.4, 5), PFL, "Einfahrt vor dem Dielentor" if i == 0 else "")
# --- Gebäude ---
w(f'<g stroke="{KON}" stroke-width=".4">')
for h, t, e in NEBEN: w(f'<!-- {t}, {e["str"]} {e["nr"]} --><path d="{pf(h)}" fill="#a8946e"/>')
for e in HAEUSER: w(f'<!-- K-11 Hallenhaus, Backstein, {e["dach"]}, {e["name"]}, {e["str"]} {e["nr"]} --><path d="{pf(e["haus"])}" fill="#a8664c"/>')
w("</g>")
def dach(h, x): l, b = np.hypot(*(h[0]-h[1])), np.hypot(*(h[1]-h[2])); return re_(h.mean(0), ein(h[0]-h[1]), l-x, b-x)
for d_, f, s in (("Reet", "#94815e", "#6b5a3a"), ("Ziegel", "#b8694a", "#7d3f2a")): sam([dach(e["haus"], 1.6) for e in HAEUSER if e["dach"] == d_], f'fill="{f}" stroke="{s}" stroke-width=".3"', f"Dächer in {d_}")
sam([[(h[0]+h[3])/2, (h[1]+h[2])/2] for h in [e["haus"] for e in HAEUSER]+[h for h, *_ in NEBEN]], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".45"', "Dachfirste", False)
sam([[e["mitte"]-e["u"]*(e["l"]/2)-e["q"]*2.1, e["mitte"]-e["u"]*(e["l"]/2)+e["q"]*2.1] for e in HAEUSER], f'fill="none" stroke="{P["papier"]}" stroke-width="1.1"', "Dielentore zum Platz", False)
for n, f in EINR.items(): e = HAEUSER[n-1]; fl(re_(e["mitte"]-e["u"]*(e["l"]/2-3.2), e["u"], 3.4, 9), f, f"Kennfarbe {e['name']}")
# --- Einrichtungen ---
AP, SU, FW, KI = HAEUSER[7], HAEUSER[3], HAEUSER[0], HAEUSER[10]
RPX = AP["mitte"]-AP["u"]*(AP["l"]/2+1.2)-AP["q"]*13.2; fl(re_(RPX, AP["u"], 9, 3.4), "#ffffff", "Stellplatz der Rollenden Praxis", P["rot"], .4)
sp = wk(SU["g"], 149); kreis(sp+SU["q"]*2, 6.5, "#e8d9a4", "Schulhof, Sandspielplatz", f' stroke="{KON}" stroke-width=".3"'); kreis(sp+SU["q"]*2, 1.3, P["rot"], "Klettergerüst")
w('<!-- Obstbäume am Haus --><g fill="#557d42" fill-opacity=".85">'); [w(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{r:.1f}"/>') for q, r in BAUM]; w("</g>")
for i, e in enumerate(HAEUSER): kreis(e["mitte"]-e["u"]*(e["l"]/2+.5)+e["q"]*3.4, .75, "#f1d98a", "Lampe am Hoftor, von den Höfen selbst geschaltet" if i == 0 else "", f' stroke="{P["schwarz"]}" stroke-width=".3"')
# --- Hausnummern ---
HNR = []; w(f'<g font-size="7.5" text-anchor="middle" fill="{P["papier"]}"><!-- Hausnummern -->')
for e in HAEUSER: c = e["mitte"]-e["u"]*(e["l"]/2-11); HNR.append([round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["nr"], e["str"]]); w(f'<text x="{c[0]:.1f}" y="{c[1]+2.6:.1f}">{e["nr"]}</text>')
w("</g>")
# ============================================================ Haltestelle ============================================================
RL = ["Regiobus Reetum–Osterlund", "Regiobus Nesborg–Osterlund"]; hq = wk(W0-SCHRITT+4.5, RP-11)
HALT = {"Dorfplatz": (hq, "Dorfplatz, an der Zufahrt", RL, [])}
for n, (q, *_) in HALT.items(): kreis(q, 3.6, P["papier"], f"Haltestelle {n}", f' stroke="{P["rot"]}" stroke-width="1.2"'); txt(q+A(0, 1.7), "H", 4.8, farbe=P["rot"], fett=True, halo=False); txt(q+A(6, 2.4), "Dorfplatz", 7, farbe=P["rot"], fett=True, anker="start")
# --- Beschriftung ---
wi = lambda u: (lambda a: a-180 if a > 90 else a+180 if a <= -90 else a)(float(np.degrees(np.arctan2(u[1], u[0]))))
for e in HAEUSER: c = wk(e["g"], 212); a = "start" if c[0] > M[0]+40 else "end" if c[0] < M[0]-40 else "middle"; txt(wk(e["g"], 205)+A(0, 4+(6 if e["u"][1] > .5 else -4 if e["u"][1] < -.5 else 0)), e["name"].replace(" Osterlund", "").replace("Osterlunder ", "").replace(", KdoW", ""), 13, fett=True, anker=a)
txt(M+A(0, 42), "Dorfplatz", 11, kursiv=True); txt(LI+A(0, 25), "Dorflinde", 7, fett=True)
def schild(p, s, t, g, ab=-14): q, u = bei(p, s); r_ = np.radians(wi(u)); txt(q+A(-np.sin(r_), np.cos(r_))*ab, t, g, wi(u), kursiv=True)
schild(ZUF_, 560, "Zufahrt", 40); [schild(p, 1000 if n != "nach Osten" else 1050, "Feldweg", 34) for n, p in FELD]
for p, s in ((LST[0], 900), (LST[0], 2300), (LST[1], 420), (LST[2], 900), (LST[3], 420)): schild(p, s, "Landstraße", 44, -16)
for q, s, g, a_ in ((A(42200, 39700), "Großer Buchenwald", 130, 0), (A(39250, 42750), "Lehner Bergland", 100, 0)): txt(q, s, g, a_, "#3f5f30", kursiv=True, halo=False)
txt(A(38780, 38975), "Osterlund", 190, fett=True, anker="start"); txt(A(38790, 39080), "180 Einwohner auf 4,75 km² · Rundling mit vierzehn Höfen", 62, anker="start")
w("</g>")
# --- Leiste ---
y0 = VB[1]+VB[3]; w(f'<rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="{LEI}" fill="{P["papier"]}" stroke="{KON}" stroke-width="5"/>')
for k, (f, t) in enumerate((("#94815e", "Hallenhaus, Reetdach"), ("#b8694a", "Hallenhaus, Ziegeldach"), ("#a8946e", "Scheune, Stall"), ("#e3dcc0", "Hofparzelle"), ("#ddd0a0", "Acker"), ("#bcd394", "Weide"), ("#6f9450", "Streuobst"), ("url(#buchen)", "Buchenwald"), (PFL, "Pflaster"))):
    x, y = VB[0]+70+(k//3)*800, y0+40+(k % 3)*92; w(f'<rect x="{x}" y="{y}" width="80" height="50" fill="{f}" stroke="{KON}" stroke-width="2.4"/>'); txt(A(x+102, y+42), t, 50, anker="start", halo=False)
x, y = VB[0]+2720, y0+170
for k in range(4): w(f'<rect x="{x+k*250}" y="{y}" width="250" height="32" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="2.4"/>')
txt(A(x, y-22), "0", 50, halo=False); txt(A(x+1000, y-22), "1.000 m", 50, halo=False); x = VB[0]+4250
fl(A((x, y0+45), (x+40, y0+190), (x, y0+162), (x-40, y0+190)), P["schwarz"], "Nordpfeil"); txt(A(x, y0+275), "N", 72, fett=True, halo=False)
w("</svg>")

# ============================================================ Register ============================================================
ORTN = "Osterlund"; S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}
RN2 = lambda n: f"{n} ({ORTN})" if n in S_ALT else n
ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
RING = np.array([wk(x, RP-3) for x in np.arange(W0-SCHRITT, W0-SCHRITT+361, 10)])
S = {"Dorfplatz": ("Rundling, gepflastert", 9.0, [RING]), "Zufahrt": ("Zufahrt, asphaltiert", 5.0, [ZUF_])}
for n, (a, b, v) in S.items(): K.reg["strassen"][RN2(n)] = dict(ort=ORTN, quelle="skript", art=a, breite=b, verlauf=[ru_(p) for p in v])
K.reg["wege"] = K.reg.get("wege", [])+[ru_(p) for _, p in FELD]
K.reg["hausnummern"] += [[x, y, n, RN2(s)] for x, y, n, s in HNR]
KN = lambda e: "K-11"
K.reg["oeffentlich"] += [dict(name=e["name"], nummer=KN(e), adresse=f'{RN2(e["str"])} {e["nr"]}', x=round(float(e["mitte"][0])), y=round(float(e["mitte"][1])), ort=ORTN) for e in HAEUSER]
K.reg["beschriftungen"] += [[round(float(e["mitte"][0])), round(float(e["mitte"][1])), e["name"]] for e in HAEUSER]
K.hal["haltestellen"] += [dict(ort=ORTN, name=n, lage=l_, x=round(float(q[0])), y=round(float(q[1])), linien=li, umstieg=um) for n, (q, l_, li, um) in HALT.items()]
for n_, x in (("Gesamtkarte_Osterlund.svg", "\n".join(out)), ("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))):
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    print(len(HAEUSER), "Höfe,", len(SCHL), "Schläge außen; Platz", round(2*RP), "m; doppelte Straßennamen", [n for n in S if n in S_ALT], "Lücken", gN, gO, gS)
    for n, (_, _, v) in S.items(): print(f"  {n}: {sum(lang(p) for p in v):.0f} m")
    for n, p in FELD: print(f"  Feldweg {n}: {lang(p):.0f} m")
    for e in HAEUSER: print(f'  {e["name"]}: {RN2(e["str"])} {e["nr"]}')
