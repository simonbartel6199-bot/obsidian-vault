#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 13: Straßen zwischen den Orten, Bahn, Fähren, Buslinien und Kreisregister, freigegeben am 30.12.2026.

Gleiches Blatt wie Stufe 1 bis 12 (1 Einheit = 1 Meter); diese bleiben unverändert und laufen zuerst.
Grundlage: Orte/Landschaftskarte.svg (Einheit / 0,02117 = Meter). Wo eine Ortskarte die Strecke genauer zeigt, gilt die Ortskarte.
Straßen und Bahn sind auf den Kreisblättern als Zeichen breiter als in Wirklichkeit (sonst unsichtbar); die Knotenblätter zeigen echte Breiten.
Zufall kommt nicht vor, jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Verkehr.py [Zielordner]      NUR_VERKEHR=1 nur für Probeläufe
schreibt Gesamtkarte_Kreis_Strassen.svg, Gesamtkarte_Kreis_Linien.svg, Gesamtkarte_Knoten_*.svg, Gesamtkarte_THW_Unterkunft.svg, ergänzt Strassenregister.json und Haltestellen.json.
"""
import contextlib, heapq, io, json, os, re
import numpy as np
NUR, HIER = os.environ.get("NUR_VERKEHR"), os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not NUR: import Gesamtkarte_Hoefe                                                       # lädt alle vorigen Orte, schreibt in dieselben Register
if NUR:
    for n_, z_ in (("Strassenregister.json", K.reg), ("Haltestellen.json", K.hal)): z_.clear(); z_.update(json.load(open(os.path.join(HIER, "..", "Werkzeuge", n_), encoding="utf-8")))
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, ein, quer, re_, lang, bei, innen, abst, lage
out, KON, LK = K.out, P["kontur"], .02117

# ============================================================ Grundlage: Landschaftskarte ============================================================
SVG = open(os.path.join(HIER, "Orte", "Landschaftskarte.svg"), encoding="utf-8").read()
def pfade(fill, stroke=None, sw=None):                           # Linien und Flächen einer Farbe, in Metern
    r = []
    for a in re.findall(r"<path\b([^>]*)>", SVG):
        g = {k: v for k, v in re.findall(r'([\w-]+)="([^"]*)"', a)}
        if g.get("fill") == fill and stroke in (None, g.get("stroke")) and sw in (None, g.get("stroke-width")):
            r += [A(*[tuple(map(float, q)) for q in re.findall(r"(-?[\d.]+),(-?[\d.]+)", t)])/LK for t in g["d"].split("M") if t.strip()]
    return r
WASSER, INSEL, STRAND, BERG, MARSCH, ORTE_ = pfade("#14509b"), pfade("#7fcf88"), pfade("#ffd400"), pfade("#cfdcb8"), pfade("#dfe6c4"), pfade("none", "#d20000")
BACH = pfade("none", "#2f6fae")
STUECK, WIRT = pfade("none", "#ffe9a8", "1.3"), pfade("none", "#7a5326")                     # 177 Landstraßenstücke, 4 Wirtschaftswege
lk = lambda *p: A(*p)/LK

# ============================================================ Straßen ============================================================
B1 = np.vstack([A((17100, 19462)), lk((350, 428), (343, 444), (340, 460)), A((15850, 22000), (15700, 22500), (15600, 22980), (15560, 23334), (15400, 24200), (15290, 25300), (15290, 26500), (15400, 27120), (15850, 27420), (16400, 27490), (16620, 27900)),
     lk((357, 616), (359, 640), (366, 658), (392, 672), (425, 688)), A((21729, 33302), (23382, 33869), (25130, 34105), (27775, 33821)), lk((615, 698), (632, 674), (642, 650), (650, 626), (658, 602), (664, 576), (673, 562), (688, 551.5), (694, 546), (703, 514)), A((33200, 23610), (32498, 23526), (32125, 23479), (31618, 23443))])
A32 = np.vstack([lk((40, 509), (100, 508), (160, 506), (220, 504), (280, 500)), A((15000, 23410), (15560, 23334))])
A34 = np.vstack([lk((1036, 387), (970, 389), (900, 391), (830, 395), (770, 398), (730, 403), (708, 412)), A((33200, 19585), (32687, 19983), (32356, 20409), (32304, 20666), (32262, 20918))])
def kette(s):                                                    # "0:0:6 -14" = Stück 0, Punkte 0 bis 5, dann Stück 14 rückwärts; Punktlisten gehen direkt hinein
    r = []
    for t in s if isinstance(s, (list, tuple)) else [s]:
        if not isinstance(t, str): r.append(np.array(t, float)); continue
        for e in t.split():
            v = e.lstrip("-").split(":"); z = STUECK[int(v[0])]; z = z[int(v[1]):int(v[2]) if v[2] else None] if len(v) > 1 else z; r.append(z[::-1] if e[0] == "-" else z)
    z = np.vstack(r); return z[np.r_[True, np.hypot(*np.diff(z, axis=0).T) > 40]]               # doppelte Stoßpunkte weg
HAUPT = {  # Name: (Verlauf, Beschreibung)
 "L 1": ([A((16891, 26787), (16429, 27443), (16400, 27490)), "0:0:6 53 52:0:2 125 155"], "Reetum – Holtum"),
 "L 2": (["2 3"], "Holtum – Wolfsberg – L 1"),
 "L 3": (["1"], "L 1 – Tannenkoppel – Kreisgrenze West"),
 "L 4": ([lk((344.7, 440)), "15"], "B 1 – Langby – Westerfeld"),
 "L 5": (["7:0:4", lk((707.1, 812)), "9"], "B 1 bei Frederikskoog – Lehner Bergland – östliche Geest"),
 "L 6": ([A((32524, 21999), (32470, 21500), (32470, 21130), (32800, 21020), (33200, 21050)), "12:1:5 -14 -10"], "Nesborg – Heidhof – Sünnenhang – L 5"),
 "L 7": (["11"], "L 5 – südliches Bergland"),
 "L 8": (["8"], "Heiligenberg – Kreisgrenze Süd"),
 "L 9": (["13"], "L 6 – A 34 – Nordküste"),
 "L 10": ([A((24229, 15255), (24262, 15190), (24330, 15165), (24520, 15260), (24900, 15430), (25300, 15560)), lk((545, 326.5), (568, 323.5), (600, 319.5), (630, 321.5), (654, 332), (672, 349), (683, 361)), "-143 -144 -77:0:4"], "Sandhörn – Nordauwisch – L 9"),
 "L 11": ([lk((728.6, 378.8), (730, 403), (731.5, 437.8))], "L 10 – L 6, über die A 34"),
 "L 12": (["43:0:3 42 41"], "L 7 – Osterlund")}
KREIS = {"K 101": "4", "K 102": "-34 -35 -36", "K 103": "139 163 162", "K 104": "5", "K 105": "6", "K 106": "93", "K 107": "-141 -142", "K 108": "55 54",
         "K 109": "109", "K 110": "84 83", "K 111": "-61 -62", "K 112": "-165 -166", "K 113": "0b", "K 114": "18", "K 115": "121", "K 116": "27",
         "K 117": "122", "K 118": "-51 -52b", "K 119": "164", "K 120": "118", "K 121": "117", "K 122": "127", "K 123": "46", "K 124": "95",
         "K 125": "154", "K 126": "124", "K 127": "50", "K 128": "113", "K 129": "23", "K 130": "145", "K 131": "108", "K 132": "37",
         "K 133": "170", "K 134": "171", "K 135": "78", "K 201": "56", "K 202": "92", "K 203": "20", "K 204": "16", "K 205": "116",
         "K 206": "89", "K 207": "47", "K 208": "69", "K 209": "114", "K 210": "91", "K 211": "104", "K 212": "19", "K 213": "119",
         "K 301": "-105 -106 -107", "K 302": "-172 -173", "K 303": "134", "K 304": "-130 -131", "K 305": "-98 -99", "K 306": "-76 -77b", "K 307": "-147 159", "K 308": "153",
         "K 309": "64", "K 310": "12b", "K 311": "169", "K 312": "45", "K 313": "132", "K 314": "48", "K 315": "97", "K 316": "94",
         "K 317": "146", "K 318": "74", "K 319": "126", "K 320": "88", "K 321": "123", "K 322": "133", "K 323": "157",
         "K 324": "67", "K 325": "167", "K 326": "75", "K 327": "44", "K 401": "-58 -59 87 86 138", "K 402": "-28 -29 -30 63", "K 403": "-24 -25 -26", "K 404": "-49 65",
         "K 405": "7b", "K 406": "-158 111", "K 407": "-81 -82", "K 408": "40", "K 409": "90", "K 410": "60", "K 411": "101", "K 412": "110",
         "K 413": "33", "K 414": "85", "K 415": "120", "K 416": "39", "K 417": "148", "K 418": "38", "K 419": "103", "K 420": "96",
         "K 421": "156", "K 422": "70", "K 423": "140", "K 424": "43b", "K 425": "152", "K 426": "17", "K 427": "149", "K 428": "57",
         "K 501": "-73 80", "K 502": "-72 100", "K 503": "21", "K 504": "-135 150", "K 505": "-136 -137", "K 506": "-31 -32", "K 507": "22", "K 508": "68",
         "K 509": "79", "K 510": "129", "K 511": "160", "K 512": "161", "K 513": "115", "K 514": "71", "K 515": "128", "K 516": "168",
         "K 517": "112", "K 518": "151", "K 519": "102"}
REST = {"52b": "52:1:", "0b": "0:5:", "12b": "12:4:", "77b": "77:3:", "43b": "43:2:", "7b": "7:3:"}  # Reste der Stücke, die in den L-Straßen aufgehen
STR = {}                                                         # Name: dict(art, breite, verlauf, zweck)
STR["A 32"] = dict(art="Autobahn", breite=21, p=A32, zweck="Kreisgrenze West – Reetum"); STR["A 34"] = dict(art="Autobahn", breite=21, p=A34, zweck="Kreisgrenze Ost – Nesborg")
STR["B 1"] = dict(art="Bundesstraße", breite=8, p=B1, zweck="Norderhavn – Reetum – Frederikskoog – Nesborg")
for n, (z, t) in HAUPT.items(): STR[n] = dict(art="Landstraße (L)", breite=6.5, p=kette(z), zweck=t)
for n, z in KREIS.items(): STR[n] = dict(art="Landstraße (K)", breite=5.5, p=kette(" ".join("-"*(t[0] == "-")+REST.get(t.lstrip("-"), t.lstrip("-")) for t in z.split())), zweck="")
STR["K 405"]["p"][0] = lk((707.1, 812))[0]
for n, a, b in (("K 104", 0, lk((445.8, 698.1))), ("K 310", None, None), ("K 417", -1, lk((912.8, 866)))):          # Lücken unter 1 km bis zur nächsten Straße schließen
    if a is not None: z = STR[n]["p"]; STR[n]["p"] = np.vstack([b, z]) if a == 0 else np.vstack([z, b])
STR["K 205"]["p"] = A((11223, 20161), (12120, 20790), (12230, 20816)); STR["K 214"] = dict(art="Landstraße (K)", breite=5.5, p=A((13790, 19876), (13774, 20259)), zweck="")   # Langby: wie auf der Ortskarte
for n, z, t in (("K 215", A((16556, 25421), (16400, 25230), (16080, 24560), (15800, 23900), (15560, 23334)), "Reetum, Bardautor – B 1"),              # alte Straße Reetum – Langby, die B 1 führt sie an der Furt über die Bardau
                ("K 216", A((16069, 21680), (15640, 21470), (15260, 21270), (14860, 21060), (14394, 20922)), "B 1 – Langby, Lange Straße")): STR[n] = dict(art="Landstraße (K)", breite=5.5, p=z, zweck=t)
STR["K 319"]["p"] = np.vstack([A((32500, 22290), (32470, 22500), (32342, 22999), (32700, 23110), (33200, 23240)), STR["K 319"]["p"][1:]])                                     # Nesborg: wie auf der Ortskarte
ZUF = [A((15560, 23334), (16712, 23402)), A((15290, 26120), (16399, 26014)), A((25130, 34105), (25100, 33650))]                   # Reetum: Zufahrten von der B 1 zur Mühlenstraße und zum Hospital, Frederikskoog: Stich zur Ringstraße
for k, n in enumerate(("Wolfsberg", "Steinberg", "Heiligenberg", "Buchenberg")): STR[f"Wirtschaftsweg {n}"] = dict(art="Wirtschaftsweg", breite=3.5, p=WIRT[k], zweck=f"Forstweg um den {n}, für den Verkehr gesperrt")

STR["Wirtschaftsweg Steinberg"]["p"] = np.vstack([STR["Wirtschaftsweg Steinberg"]["p"], STR["K 104"]["p"][-1:]])   # schließt an die K 104 an, 21 m

# ============================================================ Bahn ============================================================
BAHN = {
 "Hauptstrecke Süd": np.vstack([lk((510, 1125), (508, 1080), (510, 1040), (502, 1015), (508, 990), (514, 960), (516, 920), (518, 880), (520, 840), (522, 800), (524, 760), (518, 740), (495, 732), (460, 724), (430, 710), (402, 694), (380, 682), (362, 664), (350, 646), (345, 620)), A((16202, 27964), (15800, 27650), (15560, 27300), (15501, 27000), (15501, 26653))]),
 "Hauptstrecke Nordost": np.vstack([A((15501, 26653), (15520, 25500), (15640, 24400), (15800, 23700), (15980, 23000), (16249, 22484), (16532, 22390), (17099, 21445)), lk((370, 436), (384, 420), (404, 404), (426, 388), (434, 381.5), (441.6, 375.1), (445, 373.4), (454.7, 371.6), (461.5, 371.3), (472.1, 370.1), (480.6, 368.3), (486.9, 366.7), (501.7, 360.5), (518.7, 350.6), (536, 340), (568, 332), (600, 328), (628, 330), (650, 340), (662, 358), (668, 378)), A((31838, 18600), (31880, 19060), (31925, 19300), (31880, 19485), (31532, 19722))]),
 "Abzweig Frederikskoog": np.vstack([lk((438, 713.8)), A((22026, 33601), (23311, 33021), (23482, 32938))]),
 "Abzweig Langby": A((16249, 22484), (15871, 21917), (15300, 21650), (14900, 21668), (14587, 21597), (14329, 21468), (13942, 21242), (13749, 21113)),
 "Abzweig Sandhörn": np.vstack([A((22640, 17409), (22790, 17374), (22906, 17303), (22969, 17196), (23074, 16775), (23113, 16614)), lk((490.1, 347.2), (493, 335.8)), A((23326, 15752))]),
 "Hafengleis Norderhavn": np.vstack([lk((432.3, 382.9)), A((20569, 17838), (20694, 17709), (20908, 17500))])}

# ============================================================ Netz ============================================================
def schnitte(p, q):                                              # Kreuzungspunkte zweier Linien: (Punkt, Weglänge auf p, Weglänge auf q)
    a, v, c, u = p[:-1], np.diff(p, axis=0), q[:-1], np.diff(q, axis=0); D = v[:, None, 0]*u[None, :, 1]-v[:, None, 1]*u[None, :, 0]; D = np.where(abs(D) < 1e-9, np.nan, D); e = c[None]-a[:, None]
    with np.errstate(invalid="ignore"): t = (e[..., 0]*u[None, :, 1]-e[..., 1]*u[None, :, 0])/D; s = (e[..., 0]*v[:, None, 1]-e[..., 1]*v[:, None, 0])/D; T = (t >= 0) & (t <= 1) & (s >= 0) & (s <= 1)
    lp, lq = np.r_[0, np.cumsum(np.hypot(*v.T))], np.r_[0, np.cumsum(np.hypot(*u.T))]
    return [(a[i]+v[i]*t[i, j], lp[i]+t[i, j]*(lp[i+1]-lp[i]), lq[j]+s[i, j]*(lq[j+1]-lq[j])) for i, j in zip(*np.nonzero(T))]
sauber = lambda z: (lambda p: p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .5]])(np.array(z, float))
LINIE = [(n, s["p"]) for n, s in STR.items()]+[("Zufahrt", z) for z in ZUF]+[(n, sauber(z)) for n, s in K.reg["strassen"].items() if s["ort"] != "Höfe" for z in s["verlauf"] if len(z) > 1 and lang(sauber(z)) > 1]
KAS = [(p.min(0)-20, p.max(0)+20) for _, p in LINIE]; MARK = [[0., lang(p)] for _, p in LINIE]; KNOTEN, QUER = [], []
def knoten(q):
    for i, k in enumerate(KNOTEN):
        if abs(k[0]-q[0]) < 14 and abs(k[1]-q[1]) < 14 and np.hypot(*(k-q)) < 14: return i
    KNOTEN.append(np.array(q)); return len(KNOTEN)-1
KM = [{} for _ in LINIE]                                          # je Linie: Weglänge -> Knoten
def setz(i, s, q): KM[i][round(float(s), 1)] = knoten(q)
AUF = {("L 9", "A 34")}                                           # Kreuzungen der Autobahn mit Anschlussstelle, alle anderen sind Brücken
for i, (n, p) in enumerate(LINIE):
    for e, s in ((0, 0.), (-1, lang(p))): setz(i, s, p[e])
for i, (n, p) in enumerate(LINIE):
    for j, (m, q) in enumerate(LINIE):
        if i == j or (KAS[i][0] > KAS[j][1]).any() or (KAS[j][0] > KAS[i][1]).any(): continue
        for e, s in ((0, 0.), (-1, lang(p))):                     # Einmündung: Ende von p liegt an q
            if abst(p[e], q) < 12: g = lage(q, p[e]); setz(j, g, p[e]); setz(i, s, p[e])
        if i < j:
            for x, a, b in schnitte(p, q):
                if n[:2] == "A " or m[:2] == "A ":
                    if min(a, lang(p)-a, b, lang(q)-b) > 30: QUER.append((m, n, x)); 
                    if min(a, lang(p)-a, b, lang(q)-b) > 30 and (m, n) not in AUF: continue
                setz(i, a, x); setz(j, b, x)
KANTE = {}
for i_, ((n, p), k) in enumerate(zip(LINIE, KM)):
    z = sorted(k.items())
    for (a, i), (b, j) in zip(z, z[1:]):
        if i != j: [KANTE.setdefault(u, []).append((v, b-a, n, i_, x, y)) for u, v, x, y in ((i, j, a, b), (j, i, b, a))]
def auf(q):                                                       # Punkt ins Netz hängen: nächste Straße
    c = [(abst(q, p), i) for i, (n, p) in enumerate(LINIE) if not n.startswith(("A ", "Wirt")) and (KAS[i][0]-300 < q).all() and (KAS[i][1]+300 > q).all()]; e, i = min(c); n, p = LINIE[i]; s = lage(p, q); x = bei(p, s)[0]; k = len(KNOTEN); KNOTEN.append(x)
    z = sorted(KM[i].items()); v = max((t for t in z if t[0] <= s), default=z[0]); h = min((t for t in z if t[0] >= s), default=z[-1])
    for t, j in {v, h}:
        if j != k: [KANTE.setdefault(u, []).append((o, abs(t-s), n, i, x_, y_)) for u, o, x_, y_ in ((k, j, s, t), (j, k, t, s))]
    KM[i][round(float(s), 1)] = k; return k
def weg(a, b, zu=()):                                             # kürzester Weg ohne Autobahn und Forstwege
    D, V, Q = {a: 0}, {}, [(0, a)]
    while Q:
        d_, i = heapq.heappop(Q)
        if i == b: break
        if d_ > D[i]: continue
        for j, l, n, *g in KANTE.get(i, ()):
            if n.startswith(("A ", "Wirt")) or n in zu: continue
            if d_+l < D.get(j, 1e18): D[j] = d_+l; V[j] = (i, (n, *g)); heapq.heappush(Q, (d_+l, j))
    if b not in V: return None
    r, i = [], b
    while i != a: j, n = V[i]; r.append(n); i = j
    return D[b], r[::-1]                                          # Länge, Kanten (Straße, Linie, von, bis)
for n, s in STR.items():                                         # örtliche Straßen: Anschluss und nächster Hof statt eines Ziels
    if s["art"] == "Landstraße (K)":
        i = [l[0] for l in LINIE].index(n); k = set(KM[i].values()); an = [m for j, (m, _) in enumerate(LINIE) if j != i and m in STR and not m.startswith("Wirt") and k & set(KM[j].values())]
        ho = [h["name"].split(",")[0] for h in K.reg["oeffentlich"] if h.get("ort") == "Höfe" and h["name"].endswith("Wohnhaus") and abst(A(h["x"], h["y"]), s["p"]) < 420]
        s["zweck"] = "; ".join((["an "+", ".join(sorted(an, key=lambda x: (x[0] != "B", x[0] == "K", int(x[2:]))))] if an else ["nur über Forstwege erreichbar"])+([", ".join(ho)] if ho else []))
for n in ("K 105", "K 111"): STR[n]["zweck"] += "; Zubringer für die Forstwirtschaft zum Forstweg um den Steinberg"   # Simon, 1.1.2027: so gewollt
H_ = {(h["ort"], h["name"]): A(h["x"], h["y"]) for h in K.hal["haltestellen"]}

def fluesse(p):                                                  # Stücke einer Linie über Wasser: (Mitte, Länge)
    z = sorted([0., lang(p)]+[a for f in WASSER+INSEL for x, a, _ in schnitte(p, np.vstack([f, f[:1]]))]); r = []
    for a, b in zip(z, z[1:]):
        if b-a < 3: continue
        m = bei(p, (a+b)/2)[0]
        if sum(innen(m, f) for f in WASSER) % 2 and not any(innen(m, f) for f in INSEL):
            if r and a-r[-1][1] < 3: r[-1][1] = b
            else: r.append([a, b])
    return [(bei(p, (a+b)/2)[0], b-a) for a, b in r]

# ============================================================ Haltestellen und Linien ============================================================
HP = "Außerorts"                                                 # Halte zwischen den Orten: (Name, Straße, Punkt in der Nähe, Schulfahrt)
NEU = [("Abzweig Werderkamp", "L 1", (14676, 28120)), ("Abzweig Nordauwisch", "L 10", (34417, 17893)), ("Abzweig Bargenhof", "L 6", (37374, 20024)), ("Abzweig Sietwisch", "L 6", (40746, 20194)),
       ("Abzweig Heidhof", "L 6", (44048, 19948)), ("Abzweig Sünnenhang", "L 6", (42527, 30246)), ("Abzweig Heidhus", "K 102", (2754, 31020))]
for n, s, q in NEU: p = STR[s]["p"]; H_[(HP, n)] = bei(p, lage(p, A(*q)))[0]
KN = {k: auf(q) for k, q in H_.items()}
AF, a_, b_ = "Autofähre Norderhavn–Sandhörn", KN[("Norderhavn", "Fähranleger Sandhörn")], KN[("Sandhörn", "Fähranleger")]
[KANTE.setdefault(u, []).append((v, 3000, AF, -1, 0, 0)) for u, v in ((a_, b_), (b_, a_))]
R_, N_ = [("Reetum", "Bahnhof / ZOB")], [("Nesborg", "Bahnhof")]
o_ = lambda ort, *n: [(ort, x) for x in n]
FK, LA, HO, OS = o_("Frederikskoog", "Ringstraße Süd", "Markt", "Bahnhof"), o_("Langby", "Schifferkirche", "Schifferschule", "Bahnhof"), o_("Holtum", "Holtum Nord", "Holtum Mitte", "Holtum Süd"), o_("Osterlund", "Dorfplatz")
SA, NO, CK, H = o_("Sandhörn", "Bahnhofssteg", "Anger", "Fähranleger"), o_("Norderhavn", "Gewerbegebiet", "Güterbahnhof", "Wohnheime", "Fähranleger", "Fähranleger Sandhörn"), [("Campingplatz an der Küste",)*2], lambda n: [(HP, "Abzweig "+n)]
BUS = {  # Linie: (Halte, gemiedene Straßen, Farbe)
 "Regiobus Reetum–Frederikskoog": (R_+FK, (), "#1b7a5a"), "Regiobus Reetum–Langby": (R_+LA, (), "#b5651d"), "Regiobus Reetum–Sandhörn": (R_+NO[-1:]+SA[::-1], ("K 215",), "#7a3f98"),
 "Regiobus Reetum–Bakendorp": (R_+CK+NO, ("K 215",), "#d1495b"), "Regiobus Reetum–Holtum": (R_+H("Werderkamp")+HO, ("K 118",), "#2e5fa3"), "Regiobus Reetum–Osterlund": (R_+OS, (), "#b08900"),
 "Regiobus Nesborg–Frederikskoog": (N_+FK, (), "#1b7a5a"), "Regiobus Nesborg–Langby": (N_+LA, (AF, "K 215"), "#b5651d"), "Regiobus Nesborg–Sandhörn": (N_+H("Nordauwisch")+SA, (), "#7a3f98"),
 "Regiobus Nesborg–Bakendorp": (N_+H("Nordauwisch")+NO[::-1], (), "#d1495b"), "Regiobus Nesborg–Holtum": (N_+HO, ("K 118",), "#2e5fa3"),
 "Regiobus Nesborg–Osterlund": (N_+OS, (), "#b08900"),
 "Bus zum Campingplatz am See": (o_("Frederikskoog", "Bahnhof", "Markt", "Fähranleger", "Kleiner Hafen")+[("Campingplatz am See",)*2], (), "#00707a"),
 "Schulfahrt östliche Geest–Nesborg": (H("Heidhof")+H("Sietwisch")+H("Bargenhof")+[("Nesborg", "St. Laurentius")], (), "#5a584f"),
 "Schulfahrt Sünnenhang–Osterlund": (H("Sünnenhang")+OS, (), "#5a584f"),
 "Schulfahrt Heidhus–Reetum": (H("Heidhus")+H("Werderkamp")+[("Reetum", "Nordertor")], (), "#5a584f")}
WEGE = {}
for n, (hs, zu, f) in BUS.items():
    g, E = 0, []
    for a, b in zip(hs, hs[1:]): r = weg(KN[a], KN[b], zu); g += r[0]; E += r[1]
    WEGE[n] = (g, E, [x for x, y in zip([e[0] for e in E], [None]+[e[0] for e in E]) if x != y])
def bahnweg(*st):                                                # (Strecke, von, bis) mit Punkten auf der Strecke
    r = []
    for b, p, q in st: z = BAHN[b]; s, t = lage(z, A(*p)), lage(z, A(*q)); m = [z[0]]+[x for x in z[1:-1]]; c = np.r_[0, np.cumsum(np.hypot(*np.diff(z, axis=0).T))]; i = [k for k in range(len(z)) if min(s, t) < c[k] < max(s, t)]; x = np.vstack([bei(z, min(s, t))[0]]+[z[k] for k in i]+[bei(z, max(s, t))[0]]); r.append(x if s < t else x[::-1])
    return np.vstack(r)
JF, JL, JS, BR, BN, BF, BL, BS, BG = BAHN["Abzweig Frederikskoog"][0], (16249, 22484), (22640, 17409), (15501, 26653), (31532, 19722), (23482, 32938), (13749, 21113), (23326, 15752), (20569, 17838)
S_, O_ = "Hauptstrecke Süd", "Hauptstrecke Nordost"
ZUG = {"RE 1": (np.vstack([bahnweg(("Abzweig Frederikskoog", BF, JF), (S_, JF, BR), (O_, BR, JS), ("Abzweig Sandhörn", JS, BS), ("Abzweig Sandhörn", BS, JS), (O_, JS, BN))]), o_("Frederikskoog", "Bahnhof")+R_+o_("Norderhavn", "Güterbahnhof")+SA[:1]+N_, "#8a1216"),
       "RB 1": (np.vstack([bahnweg(("Abzweig Frederikskoog", BF, JF), (S_, JF, BR), (O_, BR, JL), ("Abzweig Langby", JL, BL))]), o_("Frederikskoog", "Bahnhof")+R_+o_("Langby", "Bahnhof"), "#d9743b")}
SCHIFF = {  # Fährlinien: Verlauf an den Anlegern nach den Ortskarten, dazwischen nach der Landschaftskarte
 AF: (A((21410, 17690), (21700, 17300), (22150, 16300), (22610, 15690)), "nach der Tide", ("Norderhavn, Fähranleger Sandhörn", "Sandhörn, Fähranleger")),
 "Personenfähre Norderhavn–Bakendorp": (np.vstack([A((21320, 17540)), lk((452, 352), (448, 336), (435, 322), (420, 312)), A((19286, 14499))]), "3 x täglich nach der Tide", ("Norderhavn, Fähranleger", "Bakendorp, Fähranleger")),
 "Seelinie 1": (np.vstack([A((17900, 23340), (18300, 22985)), lk((420, 482), (480, 472), (540, 452)), A((28100, 20300), (29500, 19640), (30150, 19560))]), "", ("Nesborg, Fähranleger", "Reetum, Nordertor")),
 "Seelinie 2": (np.vstack([A((25650, 32230), (25830, 32150), (25980, 31500), (26060, 30700)), lk((568, 605), (600, 562), (618, 511.7)), A((29000, 22200), (28800, 21600), (28840, 20900), (29080, 20480), (29700, 20150), (30150, 19590))]), "", ("Nesborg, Fähranleger", "Frederikskoog, Fähranleger")),
 "Seelinie 3": (np.vstack([A((25650, 32286), (25900, 32200), (26060, 31500), (26000, 30700)), A((25886, 29523), (25480, 28980), (25060, 28560), (24500, 28470), (24010, 28130), (23720, 27620), (23380, 27330), (22750, 27230), (21900, 26760), (20784, 25743), (19560, 24120), (18700, 23330), (17900, 23340))]), "", ("Frederikskoog, Fähranleger", "Reetum, Nordertor"))}
# ============================================================ Kreisblätter ============================================================
VB, LEI = (1889, 1889, 47237, 51252), 5400
F_ = dict(land="#f4eedb", berg="#d6e0bf", marsch="#e6ebcf", wasser="#8fb4cf", strand="#ecd9a0", insel="#dfe6c8", ort="#d9a08a")
LFB = {"Autobahn": ("#1f4f8f", "#7fa3cc", 330), "Bundesstraße": ("#8a5a10", "#ffc36a", 270), "Landstraße (L)": ("#7d6a45", "#ffe07a", 200), "Landstraße (K)": ("#8d7f5f", "#fff6d2", 120)}
def linie(p, f, b, komm, extra=""): zug(p, f, b, komm, ' stroke-linecap="round"'+extra)
def sam(ps, attr, komm, zu=True): w(f"<!-- {komm} --><path d=\"{' '.join(K.d(p, zu) for p in ps)}\" {attr}/>")
KASTEN = []                                                      # belegte Flächen der Beschriftung
def trifft(x0, y0, x1, y1): return sum(max(0, min(x1, b[2])-max(x0, b[0]))*max(0, min(y1, b[3])-max(y0, b[1])) for b in KASTEN)
def belegt(c, b, h): KASTEN.append((c[0]-b/2, c[1]-h/2, c[0]+b/2, c[1]+h/2))
def schrift(q, s, g, farbe=None, fett=False, kursiv=False, weit=(0, 1.2, 2.2, 3.4), aus=None, komm=None):  # Name neben einem Punkt, an der freiesten Stelle
    b = len(s)*g*.56; best = None
    for r in weit:
        for i, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, -1), (0, 1), (.8, -.9), (-.8, -.9), (.8, .9), (-.8, .9))):
            c = A(q[0]+dx*(b/2+g*(.7+r)), q[1]+dy*g*(1.1+r)); e = trifft(c[0]-b/2, c[1]-g*.6, c[0]+b/2, c[1]+g*.6)+r*g*g*.25+i
            if not (VB[0]+100 < c[0]-b/2 and c[0]+b/2 < VB[0]+VB[2]-100): e += 1e9
            if best is None or e < best[0]: best = (e, c)
    c = best[1]; belegt(c, b, g*1.15); txt((c[0], c[1]+g*.35), s, g, farbe=farbe, fett=fett, kursiv=kursiv); return best[0]
def schild(p, s, f, rand, t, g, n=1):                            # Straßennummer im Kästchen auf der Linie
    b, h, L = len(s)*g*.62+g*.5, g*1.35, lang(p)
    for k in range(n):
        m = min(np.linspace(L*(k+.12)/n, L*(k+.88)/n, 25), key=lambda x: (trifft(bei(p, x)[0][0]-b/2, bei(p, x)[0][1]-h/2, bei(p, x)[0][0]+b/2, bei(p, x)[0][1]+h/2), abs(x-L*(k+.5)/n))); c = bei(p, m)[0]; belegt(c, b, h)
        w(f'<!-- Schild {s} --><rect x="{c[0]-b/2:.0f}" y="{c[1]-h/2:.0f}" width="{b:.0f}" height="{h:.0f}" rx="{g*.2:.0f}" fill="{f}" stroke="{rand}" stroke-width="{g*.09:.0f}"/>'); txt((c[0], c[1]+g*.36), s, g, farbe=t, fett=True, halo=False)
def kopf(name, titel):
    out.clear(); KASTEN.clear(); w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]+LEI}" font-family="Georgia, \'Times New Roman\', serif">')
    w(f"<title>Gesamtkarte der Lundharde – {titel}</title>"); w(f"<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, ganzer Kreis: {titel}. Linien breiter als in Wirklichkeit, Lage maßstäblich -->")
    w(f"<!-- Palette: Land {F_['land']}, Bergland {F_['berg']}, Marsch {F_['marsch']}, Wasser {F_['wasser']}, Strand {F_['strand']}, Orte {F_['ort']}, Schrift {KON}, Papier {P['papier']} -->")
    w(f'<defs><clipPath id="blatt"><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}"/></clipPath></defs><g clip-path="url(#blatt)"><!-- Land --><rect x="{VB[0]}" y="{VB[1]}" width="{VB[2]}" height="{VB[3]}" fill="{F_["land"]}"/>')
    sam(BERG, f'fill="{F_["berg"]}"', "Bergland mit Wald"); sam(MARSCH, f'fill="{F_["marsch"]}"', "Marsch"); sam(WASSER, f'fill="{F_["wasser"]}" fill-rule="evenodd" stroke="#5f8fb0" stroke-width="30"', "Ostsee, Lundsee und Flüsse"); sam(BACH, 'fill="none" stroke="#5f8fb0" stroke-width="35"', "Bach am Bekhof", False)
    sam(STRAND, f'fill="{F_["strand"]}"', "Strand"); sam(INSEL, f'fill="{F_["insel"]}" stroke="#5f8fb0" stroke-width="30"', "Inseln"); sam(ORTE_, f'fill="{F_["ort"]}" fill-opacity=".8" stroke="#a86a52" stroke-width="40"', "Städte und Dörfer, Ortsgrenzen")
    sam([A((h["x"]-120, h["y"]-120), (h["x"]+120, h["y"]-120), (h["x"]+120, h["y"]+120), (h["x"]-120, h["y"]+120)) for h in K.reg["oeffentlich"] if h.get("ort") == "Höfe" and h["name"].endswith("Wohnhaus")], f'fill="{P["fachwerk"]}"', "Einzelne Höfe")
def bahn_(b=150):
    for n, p in BAHN.items(): zug(p, P["schwarz"], b, f"Bahn, {n}"); zug(p, P["papier"], b*.5, "", ' stroke-dasharray="320 320"')
GEW = [("Ostsee", (10500, 6500), 0, 900), ("Lundsee", (24300, 23300), 0, 1000), ("Westersund", (20300, 16250), -52, 330), ("Bardau", (10300, 22750), 12, 430), ("Steenbek", (8300, 30200), 42, 380), ("Krumme Au", (18200, 30700), 48, 380), ("Lehne", (25600, 39600), 80, 430), ("Osterau", (40600, 24300), 0, 480), ("Erlenbek", (32700, 28000), 0, 380), ("Nordau", (33900, 21600), 50, 360)]
ORTN = [("Reetum", (17300, 25000), 1), ("Nesborg", (30700, 21600), 1), ("Frederikskoog", (24300, 35000), 0), ("Langby", (12000, 19750), 0), ("Sandhörn", (25500, 17350), 0), ("Norderhavn", (17900, 17700), 0), ("Bakendorp", (18900, 14000), 0), ("Holtum", (11700, 41800), 0), ("Osterlund", (41600, 42100), 0)]
def gewaesser(ohne=()):
    for n, c, r, g in [x for x in GEW if x[0] not in ohne]: txt(c, n, g, r, "#2f5f86", kursiv=True, halo=False); belegt(c, len(n)*g*.5, g)
def leiste(felder, spalte):
    y0 = VB[1]+VB[3]; w("</g>"); w(f'<!-- Zeichenerklärung --><rect x="{VB[0]}" y="{y0}" width="{VB[2]}" height="{LEI}" fill="{P["papier"]}" stroke="{KON}" stroke-width="60"/>'); g = 520
    for k, (z, t) in enumerate(felder): x, y = VB[0]+700+(k//5)*spalte, y0+850+(k % 5)*920; z(x, y); txt((x+1700, y+180), t, g, anker="start", halo=False)
    x, y = VB[0]+VB[2]-12600, y0+2500
    for k in range(5): w(f'<rect x="{x+k*2000}" y="{y}" width="2000" height="330" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="30"/>')
    for k in (0, 2, 5): txt((x+k*2000, y-250), f"{k*2}"+(" km" if k == 5 else ""), g, halo=False)
    txt((x+5000, y+1250), "Lage maßstäblich, Linien verbreitert", 430, halo=False); x += 11600
    fl(A((x, y0+900), (x+480, y0+2900), (x, y0+2500), (x-480, y0+2900)), P["schwarz"], "Nordpfeil"); txt((x, y0+3900), "N", 900, fett=True, halo=False); w("</svg>")
def ablegen(n): t = "\n".join(out); t = re.sub(r"(\d)\.0(?=[ ,\"LMZ])", r"\1", t); open(os.path.join(K.ZIEL, n), "w", encoding="utf-8").write(t+"\n"); print(n, len(t)//1000, "kB")

# ---- Blatt 1: Straßen und Bahn
kopf("Strassen", "Straßen und Bahn"); gewaesser()
for k in ("Wirtschaftsweg",): [zug(s["p"], "#8a6a45", 60, n+", Forstweg", ' stroke-dasharray="180 120"') for n, s in STR.items() if s["art"] == k]
art_ = list(LFB)[::-1]
for k in art_: [linie(s["p"], LFB[k][0], LFB[k][2], f"{n}, {s['zweck'] or s['art']}, {lang(s['p'])/1000:.1f} km") for n, s in STR.items() if s["art"] == k]
[zug(z, LFB["Bundesstraße"][0], 150, "Zufahrt von der B 1 in den Ort") for z in ZUF]
for k in art_: [linie(s["p"], LFB[k][1], LFB[k][2]*.62, "") for n, s in STR.items() if s["art"] == k]
OD = {}
for g, E, _ in WEGE.values():
    for n, i, x, y in E:
        if i >= 0 and n not in STR: OD[(i, min(x, y), max(x, y))] = n
def teil(i, x, y): p = LINIE[i][1]; a, b = min(x, y), max(x, y); c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; z = np.vstack([bei(p, a)[0]]+[p[k] for k in range(len(p)) if a+.5 < c[k] < b-.5]+[bei(p, b)[0]]); return z if x <= y else z[::-1]
def durch(): sam([teil(*k) for k in OD], f'fill="none" stroke="#fff6d2" stroke-width="80" stroke-linecap="round"', "Ortsdurchfahrten der Regiobusse, Straßen in den Orten", False)
durch(); bahn_()
BRUE = [(n, m, l) for n, p in [(n, s["p"]) for n, s in STR.items() if s["art"] != "Wirtschaftsweg"]+list(BAHN.items()) for m, l in fluesse(p)]
for n, m, l in BRUE:
    p = STR[n]["p"] if n in STR else BAHN[n]; s = lage(p, m); a, b = bei(p, max(0, s-l/2))[0], bei(p, min(lang(p), s+l/2))[0]; q = np.vstack([a, [x for x in p if s-l/2 < lage(p, x) < s+l/2], b]) if any(s-l/2 < lage(p, x) < s+l/2 for x in p) else np.vstack([a, b]); u = quer(ein(b-a)); bb = (LFB[STR[n]["art"]][2] if n in STR else 150)*.5+70
    [zug(q+u*k*bb, KON, 45, f"Brücke {n}, {l:.0f} m über Wasser" if k == 1 else "") for k in (1, -1)]
AS = next(x for a, b, x in QUER if (a, b) == ("L 9", "A 34")); kreis(AS, 330, P["papier"], "Anschlussstelle Nesborg-Ost, A 34 und L 9", f' stroke="{LFB["Autobahn"][0]}" stroke-width="110"')
BHF_ = [("Reetum", (16318, 26536)), ("Nesborg", BN), ("Frederikskoog", BF), ("Langby", BL), ("Sandhörn", BS), ("Norderhavn Güterbahnhof", BG)]
for n, c in BHF_: w(f'<!-- Bahnhof {n} --><rect x="{c[0]-210}" y="{c[1]-210}" width="420" height="420" fill="{P["papier"]}" stroke="{P["schwarz"]}" stroke-width="110"/>'); belegt(c, 420, 420)
for n, c, st in ORTN: g = 1000 if st else 720; txt((c[0], c[1]+g*.35), n, g, farbe=P["rot"], fett=True); belegt(c, len(n)*g*.55, g)
for n, s in STR.items():
    k = s["art"]
    if k == "Autobahn": schild(s["p"], n, "#1f4f8f", "#ffffff", "#ffffff", 520, 2)
    elif k == "Bundesstraße": schild(s["p"], n, "#ffc36a", KON, KON, 480, 6)
    elif k == "Landstraße (L)": schild(s["p"], n, "#ffe07a", KON, KON, 400, max(1, round(lang(s["p"])/11000)))
schrift(AS, "Anschlussstelle Nesborg-Ost", 400, farbe="#1f4f8f", fett=True)
for h in K.reg["oeffentlich"]:
    if h.get("ort") == "Höfe" and h["name"].endswith("Wohnhaus"): belegt((h["x"], h["y"]), 260, 260)
for n, s in STR.items():
    if s["art"] == "Landstraße (K)": schild(s["p"], n, "#fffdf4", "#8d7f5f", KON, 255)
for h in K.reg["oeffentlich"]:
    if h.get("ort") == "Höfe" and h["name"].endswith("Wohnhaus"): schrift((h["x"], h["y"]), h["name"].split(",")[0].replace("Hof ", ""), 330, farbe=P["fachwerk"], kursiv=True)
w('<!-- THW-Unterkunft --><rect x="15560" y="27990" width="240" height="240" fill="#1f4f8f"/>'); belegt((15680, 28110), 260, 260); txt((15700, 28560), "THW", 330, farbe="#1f4f8f", kursiv=True); belegt((15700, 28450), 700, 330)
def prob(k): return lambda x, y: (zug(A((x, y), (x+1400, y)), LFB[k][0], LFB[k][2]), zug(A((x, y), (x+1400, y)), LFB[k][1], LFB[k][2]*.62))
leiste([(prob("Autobahn"), "Autobahn"), (prob("Bundesstraße"), "Bundesstraße"), (prob("Landstraße (L)"), "Landstraße, durchgehend (L)"), (prob("Landstraße (K)"), "Landstraße, örtlich (K)"), (lambda x, y: zug(A((x, y), (x+1400, y)), "#8a6a45", 60, "", ' stroke-dasharray="180 120"'), "Forstweg, für Verkehr gesperrt"),
        (lambda x, y: (zug(A((x, y), (x+1400, y)), P["schwarz"], 150), zug(A((x, y), (x+1400, y)), P["papier"], 75, "", ' stroke-dasharray="320 320"')), "Bahn"), (lambda x, y: w(f'<rect x="{x+490}" y="{y-210}" width="420" height="420" fill="{P["papier"]}" stroke="{P["schwarz"]}" stroke-width="110"/>'), "Bahnhof"),
        (lambda x, y: kreis((x+700, y), 280, P["papier"], "", ' stroke="#1f4f8f" stroke-width="110"'), "Anschlussstelle"), (lambda x, y: [zug(A((x, y+k*150), (x+1400, y+k*150)), KON, 45) for k in (1, -1)], "Brücke über Wasser"), (lambda x, y: w(f'<rect x="{x+580}" y="{y-120}" width="240" height="240" fill="{P["fachwerk"]}"/>'), "Hof")], 12300)
ablegen("Gesamtkarte_Kreis_Strassen.svg")

# ---- Blatt 2: Bahn, Bus und Schiff
kopf("Linien", "Bahn, Bus und Schiff"); gewaesser(("Westersund",))
for k in art_: sam([s["p"] for s in STR.values() if s["art"] == k], f'fill="none" stroke="#c9bd9c" stroke-width="{LFB[k][2]*.45:.0f}"', "Straßen: "+k, False)
NUTZ = {}                                                        # Straßenstück -> Linien, die darauf fahren
FAHR = [n for n in BUS if not n.startswith("Schul")]; SPUR = 120
for n in FAHR:
    for s, i, x, y in WEGE[n][1]:
        if i >= 0: NUTZ.setdefault((i, min(x, y), max(x, y)), set()).add(n)
VOR = {n: 1 for n in STR}; VOR.update({"L 1": -1, "L 5": 1, "L 7": 1, "L 12": 1, "L 4": -1, "L 6": -1, "L 11": -1, "L 10": -1})  # Seite der Spuren, damit sie beim Abbiegen nicht springen
def versetzt(p, d_):                                             # Linie parallel verschieben, Ecken auf Gehrung
    u = np.diff(p, axis=0); u = u/np.hypot(*u.T)[:, None]; n = np.c_[-u[:, 1], u[:, 0]]; m = np.vstack([n[:1], n[:-1]+n[1:], n[-1:]]); m /= np.hypot(*m.T)[:, None]; c = np.r_[1, np.clip((m[1:-1]*n[:-1]).sum(1), .5, 1), 1]; return p+m*(d_/c)[:, None]
for n in FAHR:
    Z, letzt = [], None
    for s, i, x, y in WEGE[n][1]:
        if i < 0 or abs(x-y) < 1: continue
        l = sorted(NUTZ[(i, min(x, y), max(x, y))], key=FAHR.index); k = (l.index(n)-(len(l)-1)/2)*SPUR; q = teil(i, x, y); vz = (1 if x < y else -1)*VOR.get(s, 1); g = (i, k, x < y)
        if letzt == g: Z[-1][0] = np.vstack([Z[-1][0], q[1:]])
        else: Z.append([q, k*vz])
        letzt = g
    Z = [z for z in Z if lang(z[0]) > 1]; T = [[]]
    for a in Z:                                                  # auf der Autofähre bricht die Buslinie ab
        if T[-1] and np.hypot(*(T[-1][-1][0][-1]-a[0][0])) > 900: T.append([])
        T[-1].append(a)
    for Z in T: p = np.vstack([versetzt(q[np.r_[True, np.hypot(*np.diff(q, axis=0).T) > .5]], k) for q, k in Z]); zug(p, BUS[n][2], SPUR*.86, f"{n}, {WEGE[n][0]/1000:.1f} km", ' stroke-linecap="round"'); "Nesborg–" in n and zug(p, P["papier"], SPUR*.26, "")
for n in BUS:
    if n.startswith("Schul"): [zug(teil(i, x, y), BUS[n][2], 90, n, ' stroke-dasharray="260 170"') for _, i, x, y in WEGE[n][1] if i >= 0 and abs(x-y) > 1]
for n, d_ in (("RE 1", -75), ("RB 1", 75)): z = ZUG[n][0]; z = z[np.r_[True, np.hypot(*np.diff(z, axis=0).T) > .5]]; zug(versetzt(z, d_) if n == "RB 1" else z, ZUG[n][2], 210 if n == "RE 1" else 150, f"{n}, {lang(ZUG[n][0])/1000:.1f} km")
zug(BAHN["Hauptstrecke Süd"], "#5a584f", 110, "Fernverkehr nach Reetum", ' stroke-dasharray="500 220"')
for n, (z, t, _) in SCHIFF.items(): zug(z, "#1d4e7a", 110, f"{n} {t}, {lang(z)/1000:.1f} km", ' stroke-dasharray="330 210"')
for z in (lk((451, 352), (463, 250), (458, 150), (458, 42)),): zug(np.vstack([A((21000, 17100)), z]), "#1d4e7a", 80, "Skandinavienfähren der Lundlinie", ' stroke-dasharray="120 160"'); txt((21200, 4600), "nach Dänemark, Schweden, Norwegen", 420, farbe="#2f5f86", kursiv=True, halo=False, anker="end")
for n, c, st in ORTN: g = 1000 if st else 720; txt((c[0], c[1]+g*.35), n, g, farbe=P["rot"], fett=True); belegt(c, len(n)*g*.55, g)
[belegt(bei(z, s)[0], 260, 260) for z, _, _ in SCHIFF.values() for s in np.arange(0, lang(z), 300)]; [belegt(bei(BAHN[b], s)[0], 260, 260) for b in BAHN for s in np.arange(0, lang(BAHN[b]), 300)]
[belegt(bei(LINIE[i][1], s)[0], len(l)*SPUR, len(l)*SPUR) for (i, x, y), l in NUTZ.items() for s in np.arange(x, y, 300)]
for (o, n), q in H_.items():
    bus = any((o, n) in BUS[b][0] for b in BUS); schiff = "nleger" in n or (o, n) == ("Reetum", "Nordertor") or "werder" in o
    if o in ("Reetum", "Nesborg") and n not in ("Bahnhof / ZOB", "Bahnhof", "Fähranleger", "Nordertor") or not (bus or schiff) or o == "Fischerwerder": continue
    kreis(q, 170, P["papier"], f"Halt {o}, {n}", f' stroke="{KON}" stroke-width="70"'); belegt(q, 340, 340)
for n, c in BHF_: w(f'<!-- Bahnhof {n} --><rect x="{c[0]-210}" y="{c[1]-210}" width="420" height="420" fill="{P["papier"]}" stroke="{P["schwarz"]}" stroke-width="110"/>'); belegt(c, 420, 420)
for (o, n), q in H_.items():
    if o == HP or o.startswith("Camping"): schrift(q, n if o == HP else o.replace("Campingplatz", "Camping"), 400, weit=(0, 1, 2, 4, 6))
schrift(H_[("Schloßwerder", "Schloßwerder")], "Schloßwerder", 400, kursiv=True)
for n, (z, t, _) in SCHIFF.items():
    if n.startswith("See"): schrift(bei(z, lang(z)*(.62 if n[-1] == "3" else .5))[0], n, 420, farbe="#1d4e7a", kursiv=True)
for n, c, q in (("Personenfähre", (18700, 15750), (20750, 15150)), ("Autofähre", (19500, 16560), (21950, 16700))): zug(A((c[0]+1350 if n[0] == "P" else c[0]+950, c[1]), q), "#1d4e7a", 25, "Hinweislinie"); txt((c[0], c[1]+140), n, 420, farbe="#1d4e7a", kursiv=True)
def pb(n, dazu=False): return lambda x, y: (zug(A((x, y), (x+1400, y)), BUS[n][2], 230), dazu and zug(A((x, y), (x+1400, y)), P["papier"], 70))
ZIELE = ("Frederikskoog", "Langby", "Sandhörn", "Bakendorp", "Holtum", "Osterlund")
def paar(o): return lambda x, y: (zug(A((x-200, y), (x+650, y)), BUS["Regiobus Reetum–"+o][2], 230), zug(A((x+750, y), (x+1600, y)), BUS["Regiobus Reetum–"+o][2], 230), zug(A((x+750, y), (x+1600, y)), P["papier"], 70))
lz = lambda f, b, e="": lambda x, y: zug(A((x, y), (x+1400, y)), f, b, "", e)
leiste([(paar(o), o) for o in ZIELE[:5]]+[(paar("Osterlund"), "Osterlund"), (lambda x, y: (pb("Regiobus Reetum–Holtum")(x-0, y)) and None, "voll: Regiobus von Reetum"), (lambda x, y: pb("Regiobus Reetum–Holtum", True)(x, y) and None, "hell gefüllt: von Nesborg"), (lz("#5a584f", 90, ' stroke-dasharray="260 170"'), "nur Schulfahrten"), (lambda x, y: kreis((x+700, y), 170, P["papier"], "", f' stroke="{KON}" stroke-width="70"'), "Haltestelle, Anleger")]
       +[(lz(ZUG["RE 1"][2], 210), "RE 1"), (lz(ZUG["RB 1"][2], 150), "RB 1"), (lz("#5a584f", 110, ' stroke-dasharray="500 220"'), "Fernverkehr"), (lz("#1d4e7a", 110, ' stroke-dasharray="330 210"'), "Fähre, Seelinie"), (lz("#1d4e7a", 80, ' stroke-dasharray="120 160"'), "Skandinavienfähren")], 9900)
ablegen("Gesamtkarte_Kreis_Linien.svg")

# ============================================================ Knotenblätter, echte Breiten ============================================================
AB, BB, LB = ("#7d766a", "#7fa3cc"), ("#7d766a", "#ffc36a"), ("#7d766a", "#ffe9a8")
def fahrbahn(p, b, f, komm, mitte=True): zug(p, f[0], b+1.6, "", ' stroke-linecap="butt"'); zug(p, f[1], b, komm); mitte and zug(p, P["papier"], .3, "", ' stroke-dasharray="6 6"')
def gleis(p, komm): zug(p, "#b5ada0", 9, komm+", Bahndamm"); zug(p, P["schwarz"], 3.2, komm); zug(p, "#d8d2c2", 1.9, "", ' stroke-dasharray="3 2"')
def knopf(vb, lei, name):
    out.clear(); KASTEN.clear(); w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]+lei}" font-family="Georgia, \'Times New Roman\', serif">')
    w(f"<title>Gesamtkarte der Lundharde – {name}</title>"); w(f"<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Ausschnitt {name}, echte Breiten -->"); w(f"<!-- Palette: Grünland #dce5bd, Feld #e6dcae, Wasser {F_['wasser']}, Autobahn {AB[1]}, Bundesstraße {BB[1]}, Landstraße {LB[1]}, Bahndamm #b5ada0, Papier {P['papier']} -->")
    w(f'<defs><clipPath id="blatt"><rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}"/></clipPath></defs><g clip-path="url(#blatt)"><!-- Grünland --><rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="#dce5bd"/>')
def feldflur(vb, a, l, b, meide, r):                             # Parzellen im Raster, gedreht um a; Abstand zu allen Verkehrswegen
    u = A(np.cos(a), np.sin(a)); n = quer(u); c = A(vb[0]+vb[2]/2, vb[1]+vb[3]/2); k = int(np.hypot(vb[2], vb[3])/2/min(l, b))+1; F = ([], [], [])
    for i in range(-k, k+1):
        for j in range(-k, k+1):
            q = re_(c+u*i*l+n*j*b, u, l-7, b-7)
            if min(abst(x, m) for x in np.vstack([q, (q+np.roll(q, 1, 0))/2, q.mean(0)[None]]) for m in meide) > r: F[(i*3+j*5+i*j) % 3].append(q)
    for g, f in zip(F, ("#e6dcae", "#cfdca6", "#ddd9a4")): sam(g, f'fill="{f}" stroke="#b9ba8c" stroke-width="1"', "Felder und Wiesen")
def fuss(vb, lei, felder, teil_, einheit, sp): 
    y0 = vb[1]+vb[3]; g = lei*.17; w("</g>"); w(f'<!-- Zeichenerklärung --><rect x="{vb[0]}" y="{y0}" width="{vb[2]}" height="{lei}" fill="{P["papier"]}" stroke="{KON}" stroke-width="{lei*.012:.1f}"/>')
    for k, (f, t) in enumerate(felder): x, y = vb[0]+lei*.2+(k//3)*sp, y0+lei*.14+(k % 3)*lei*.27; w(f'<rect x="{x:.1f}" y="{y:.1f}" width="{lei*.28:.1f}" height="{lei*.17:.1f}" fill="{f}" stroke="{KON}" stroke-width="{lei*.008:.2f}"/>'); txt((x+lei*.38, y+lei*.145), t, round(g*.92, 1), anker="start", halo=False)
    x, y = vb[0]+vb[2]-lei*.75-4*teil_, y0+lei*.5
    for k in range(4): w(f'<rect x="{x+k*teil_:.1f}" y="{y:.1f}" width="{teil_}" height="{lei*.1:.1f}" fill="{P["schwarz"] if k % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="{lei*.008:.2f}"/>')
    txt((x, y-lei*.07), "0", round(g, 1), halo=False); txt((x+4*teil_, y-lei*.07), einheit, round(g, 1), halo=False); x = vb[0]+vb[2]-lei*.3
    fl(A((x, y0+lei*.12), (x+lei*.12, y0+lei*.58), (x, y0+lei*.48), (x-lei*.12, y0+lei*.58)), P["schwarz"], "Nordpfeil"); txt((x, y0+lei*.86), "N", round(lei*.22, 1), fett=True, halo=False); w("</svg>")
def bogen(*p, n=30):                                             # Bézierkurve
    t = np.linspace(0, 1, n)[:, None]; a, b, c, d = (np.array(x, float) for x in p); return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d

def rund(p, r):                                                  # Ecken ausrunden, r = Länge der Ausrundung je Seite
    z = [p[:1]]
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]): k = min(r, np.hypot(*(b-a))*.45, np.hypot(*(c-b))*.45); x, y = b-ein(b-a)*k, b+ein(c-b)*k; t = np.linspace(0, 1, 15)[:, None]; z.append((1-t)**2*x+2*(1-t)*t*b+t*t*y)
    return np.vstack(z+[p[-1:]])

# ---- Knoten 1: Anschlussstelle Nesborg-Ost (Raute): Rampen auf beiden Seiten, die L 9 geht über die Autobahn
x0, a_s, l_s = next((x, a, b) for x, a, b in schnitte(A34, STR["L 9"]["p"])); vb = (round(x0[0]-800), round(x0[1]-520), 1600, 1040); L9 = STR["L 9"]["p"]
knopf(vb, 150, "Anschlussstelle Nesborg-Ost"); ua, ul = bei(A34, a_s)[1], bei(L9, l_s)[1]; ua = ua if ua[0] > 0 else -ua; ul = ul if ul[1] < 0 else -ul   # nach Osten, nach Norden
G = lambda s, q: x0+ua*s+quer(ua)*q                              # Autobahnlage: s nach Osten, q nach Süden
RAMP = []
for so in (-1, 1):                                               # so = 1 Süd (Fahrtrichtung Osten), -1 Nord (Fahrtrichtung Westen)
    z = x0-ul*so*105                                             # Rampenkopf an der L 9
    for ri_ in (-1, 1):                                          # Ausfahrt vor der Brücke, Einfahrt dahinter
        s = G(ri_*330, so*12.2); RAMP.append((np.vstack([G(ri_*600, so*7.5)[None], G(ri_*560, so*12.2)[None], bogen(s, G(ri_*210, so*12.2), z+ua*ri_*120, z)]), ("Ausfahrt" if ri_*so < 0 else "Einfahrt")+(" Richtung Osten" if so > 0 else " Richtung Westen")))
feldflur(vb, np.arctan2(ua[1], ua[0]), 260, 120, [A34, L9]+[r for r, _ in RAMP], 24)
for r, t in RAMP: zug(r, AB[0], 7.6)
for r, t in RAMP: zug(r, AB[1], 6, f"{t}, Rampe mit Verzögerungs- oder Beschleunigungsstreifen 250 m")
zug(A34, AB[0], 23); zug(A34, AB[1], 21, "Autobahn A 34, 21 m"); zug(A34, "#8fa87a", 3, "Mittelstreifen"); [zug(np.array([G(s, q) for s in (-1000, 1000)]), P["papier"], .3, "", ' stroke-dasharray="6 12"') for q in (-6.2, 6.2)]
p = np.array([x0-ul*70, x0+ul*70]); fl(np.vstack([[x0-ul*165-quer(ul)*6, x0-ul*30-quer(ul)*13, x0-ul*30+quer(ul)*13, x0-ul*165+quer(ul)*6]]), "#a9bd86", "Damm der L 9"); fl(np.vstack([[x0+ul*165-quer(ul)*6, x0+ul*30-quer(ul)*13, x0+ul*30+quer(ul)*13, x0+ul*165+quer(ul)*6]]), "#a9bd86", "Damm der L 9")
zug(np.array([x0-ul*22, x0+ul*22]), KON, 11.5, "Brücke der L 9 über die A 34, 44 m, Stahlverbund"); fahrbahn(L9, 6.5, LB, "L 9, 6,5 m")
for so in (-1, 1): zug(np.array([x0-ul*so*105-quer(ul)*4, x0-ul*so*105+quer(ul)*4]), P["papier"], .5, "Haltlinie der Rampen")
an_ = np.degrees(np.arctan2(ua[1], ua[0])); txt(G(-470, -24), "A 34 nach Nesborg", 24, an_, farbe="#1f4f8f", fett=True); txt(G(480, -24), "A 34 zur Kreisgrenze Ost", 24, an_, farbe="#1f4f8f", fett=True)
txt(x0+ul*420+A(70, 0), "L 9 zur Nordküste", 22, fett=True, anker="start"); txt(x0-ul*420+A(40, 0), "L 9 zur L 6", 22, fett=True, anker="start")
fuss(vb, 150, [(AB[1], "Autobahn und Rampen"), (LB[1], "Landstraße"), ("#a9bd86", "Straßendamm"), ("#e6dcae", "Felder"), ("#dce5bd", "Grünland")], 100, "400 m", 330); ablegen("Gesamtkarte_Knoten_Nesborg_Ost.svg")

# ---- Knoten 2: Osteraubrücke der B 1 südlich von Nesborg
vb = (31400, 23200, 3300, 3300); B1r = rund(B1, 170); knopf(vb, 330, "B 1 über die Osterau"); feldflur(vb, -.2, 330, 170, [B1]+[np.vstack([f, f[:1]]) for f in WASSER], 60)
sam(WASSER, f'fill="{F_["wasser"]}" fill-rule="evenodd" stroke="#8a7c5c" stroke-width="14"', "Osterau und Nordau mit Uferböschung"); fahrbahn(STR["K 319"]["p"], 5.5, ("#7d766a", "#fff6d2"), "K 319, 5,5 m", False); m, l = next((m, l) for n, m, l in BRUE if n == "B 1" and m[0] > 32500 and m[1] < 25500); s = lage(B1r, m)
q = np.vstack([[bei(B1r, x)[0] for x in np.arange(s-l/2-40, s+l/2+41, 20)]]); fahrbahn(B1r, 8, BB, "B 1, 8 m")
zug(q, "#4d6f8a", 15, "Schatten der Brücke", ' transform="translate(9 12)" stroke-opacity=".55"'); zug(q, KON, 13, f"Osteraubrücke der B 1, {l:.0f} m über Wasser, Stahlfachwerk auf Steinpfeilern"); zug(q, BB[1], 8, "Fahrbahn der B 1")
[zug(np.array([bei(B1r, x)[0]-quer(bei(B1r, x)[1])*9, bei(B1r, x)[0]+quer(bei(B1r, x)[1])*9]), "#7a766a", 5, "Pfeiler") for x in np.arange(s-l/2+30, s+l/2-10, 60)]
txt(m+A(90, 0), "B 1, Brücke über die Osterau", 62, fett=True, anker="start"); txt(m+A(90, 75), f"rund {round(l, -1):.0f} m".replace("rund 1", "rund 1."), 52, anker="start"); txt((31900, 25250), "Lundsee", 95, 0, "#2f5f86", kursiv=True, halo=False); txt((33950, 24850), "Osterau", 80, -12, "#2f5f86", kursiv=True, halo=False); txt((32000, 23380), "nach Nesborg", 58, kursiv=True); txt((32560, 26380), "nach Frederikskoog", 58, kursiv=True, anker="start")
fuss(vb, 330, [(BB[1], "Bundesstraße"), (F_["wasser"], "Wasser"), ("#7a766a", "Brückenpfeiler"), ("#e6dcae", "Felder"), ("#dce5bd", "Grünland")], 250, "1 km", 720); ablegen("Gesamtkarte_Knoten_Osteraubruecke.svg")

# ---- Knoten 3: Abzweig Frederikskoog mit der K 104
vb = (20150, 32700, 1500, 1500); knopf(vb, 170, "Bahnabzweig Frederikskoog"); K4 = rund(STR["K 104"]["p"], 60); HS_, FZ = rund(BAHN["Hauptstrecke Süd"], 250), BAHN["Abzweig Frederikskoog"]
ju, uj = FZ[0], bei(HS_, lage(HS_, FZ[0]))[1]; uj = uj if uj[0] > 0 else -uj; uf = ein(FZ[1]-FZ[0]); FZ_ = np.vstack([bogen(ju-uj*120, ju-uj*10, ju+uf*120, ju+uf*290), rund(np.vstack([ju+uf*290, FZ[1:]]), 250)[1:]])   # Weiche und Bogen
feldflur(vb, .45, 210, 100, [HS_, FZ_, K4, B1], 22); fahrbahn(B1, 8, BB, "B 1, 8 m"); fahrbahn(K4, 5.5, ("#7d766a", "#fff6d2"), "K 104, 5,5 m", False); gleis(FZ_, "Abzweig Frederikskoog, RE 1 und RB 1"); gleis(HS_, "Hauptstrecke Süd")
for z, na in ((HS_, "Hauptstrecke Süd"), (FZ_, "Abzweig Frederikskoog")):
    x, a, _ = schnitte(K4, z)[0]; u = bei(K4, a)[1]; fl(re_(x, u, 14, 6.5), "#cfc7b2", f"Bahnübergang K 104, {na}", P["rot"], .8); [zug(np.array([x+u*k*9-quer(u)*4.5, x+u*k*9+quer(u)*4.5]), P["rot"], 1.2, "Schranke") for k in (-1, 1)]
txt((20330, 33390), "nach Reetum", 26, 24, kursiv=True); txt((21330, 34110), "Hauptstrecke Süd", 26, 22, fett=True); txt((21420, 33700), "nach Frederikskoog", 26, -9, kursiv=True); txt((21390, 33080), "B 1", 34, 24, fett=True); txt((20890, 34120), "K 104", 28, fett=True, anker="start"); txt((20620, 33850), "Bahnübergänge", 26, farbe=P["rot"], anker="end")
fuss(vb, 170, [(BB[1], "Bundesstraße"), ("#fff6d2", "Landstraße K 104"), ("#b5ada0", "Bahndamm mit Gleis"), ("#cfc7b2", "Bahnübergang"), ("#e6dcae", "Felder"), ("#dce5bd", "Grünland")], 100, "400 m", 380); ablegen("Gesamtkarte_Knoten_Abzweig_Frederikskoog.svg")

# ---- THW-Unterkunft an der L 1, freigegeben am 1.1.2027. Lage und Nutzung nach dem Katastrophenschutzbuch, Kapitel 4; die Maße gelten nur für die Karte
TW = A(15660, 28056); L1_ = STR["L 1"]["p"]; TO, TU = bei(L1_, lage(L1_, TW)); TU = TU if TU[0] > 0 else -TU; TN = quer(TU); tp = lambda x, y: TO+TU*x+TN*y; tk = lambda x0, y0, x1, y1: np.array([tp(x0, y0), tp(x1, y0), tp(x1, y1), tp(x0, y1)])
vb = (*np.round(tp(0, 62)-A(260, 195)), 520, 390); knopf(vb, 62, "THW-Unterkunft"); feldflur(vb, np.arctan2(TU[1], TU[0]), 110, 60, [L1_, tp(0, 0)+np.outer([0, 75, 150], TN)], 24)
fl(tk(-84, 14, 84, 156), "#d3dcb0", "Gelände der THW-Unterkunft", "#8a9a60", 1); fl(tk(-62, 30, 74, 62), "#c9c5bb", "Hof, befestigt", "#8a857a", .5); fl(tk(62, 62, 74, 124), "#c9c5bb", "Weg zum Übungsgelände"); fl(tk(-70, 112, 74, 118), "#c9c5bb", "Weg zum Übungsgelände")
T_EIN = np.array([tp(-8, 3.6), tp(-8, 34)]); fahrbahn(L1_, 6.5, ("#7d6a45", "#ffe07a"), "L 1, hier Holtumer Straße, 6,5 m"); zug(T_EIN, "#7d766a", 8.6, "", ' stroke-linecap="butt"'); zug(T_EIN, "#c9c5bb", 7.4, "Zufahrt THW-Unterkunft")
for (x0, y0, x1, y1), f, k in (((-20, 62, 44, 84), "#a9b0b2", "große Halle für Fahrzeuge und Anhänger"), ((44, 62, 60, 84), "#b7b2a6", "Werkstatt"), ((-20, 84, 60, 98), "#b7b2a6", "Lager der Fachgruppen"), ((-62, 62, -20, 78), "#bf9a7c", "Schulungsräume und Stabsraum")): fl(tk(x0, y0, x1, y1), f, "THW-Unterkunft, "+k, KON, .6)
[fl(tk(x, 61.4, x+4.4, 62.6), P["papier"], "Hallentor", KON, .3) for x in np.arange(-17, 41, 6)]
fl(tk(-70, 121, -18, 145), "#c9bda6", "Trümmerfeld", "#7a6f5c", .8); tz = np.random.default_rng(1950)
for _ in range(46): fl(re_(tp(float(tz.uniform(-66, -22)), float(tz.uniform(124, 142))), A(np.cos(a_ := tz.uniform(0, 3.1)), np.sin(a_)), float(tz.uniform(2, 6)), float(tz.uniform(1, 2.6))), ("#a79d8c", "#b88a70", "#8f887b")[int(tz.integers(3))], "", KON, .2)
fl(tk(8, 124, 44, 146), F_["wasser"], "Wasserbecken für das Mehrzweckarbeitsboot", "#5f8fb0", 1.2); fl(tk(44, 130, 60, 139), "#aaa598", "Rampe", KON, .4); [zug(np.array([tp(x, 130), tp(x, 139)]), "#8a857a", .5) for x in (47, 50, 53, 56)]
for x, y in [(x, y) for x in np.arange(-80, 84, 13) for y in (152,) ]+[(s_*80, y) for s_ in (-1, 1) for y in np.arange(22, 150, 13)]: kreis(tp(x, y), 4.2, "#6f9450", "", ' stroke="#4d7038" stroke-width=".4"')
for (x, y), t, a_ in (((12, 75), "Große Halle", "middle"), ((52, 75), "Werkstatt", "middle"), ((20, 93), "Lager", "middle"), ((-44, 83), "Schulung und Stab", "middle"), ((6, 50), "Hof", "middle"), ((-44, 138), "Trümmerfeld", "middle"), ((26, 137), "Wasserbecken", "middle"), ((62, 136.5), "Rampe", "start")): txt(tp(x, y), t, 6.4, anker=a_)
T1 = tp(-54, 69); kreis(T1, 4, P["papier"], "Hausnummer", f' stroke="{KON}" stroke-width=".5"'); txt(T1+A(0, 2.2), "1", 6, fett=True, halo=False)
ta = float(np.degrees(np.arctan2(TU[1], TU[0]))); txt(tp(95, -7), "Holtumer Straße (L 1)", 9, ta, kursiv=True); txt(tp(-170, -7), "nach Holtum", 9, ta, kursiv=True); txt(tp(190, -7), "zur B 1 und nach Reetum", 9, ta, kursiv=True)
txt((vb[0]+16, vb[1]+30), "THW-Unterkunft", 22, fett=True, anker="start"); txt((vb[0]+17, vb[1]+44), "Holtumer Straße 1", 9.5, anker="start")
fuss(vb, 62, [("#ffe07a", "Landstraße"), ("#a9b0b2", "Fahrzeughalle"), ("#bf9a7c", "Schulung und Stab"), ("#c9c5bb", "befestigter Hof"), ("#e6dcae", "Felder")], 25, "100 m", 115); ablegen("Gesamtkarte_THW_Unterkunft.svg")

# ============================================================ Register ============================================================
OL = "Landkreis"; ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]
for n, s in STR.items(): K.reg["strassen"][n] = dict(ort=OL, quelle="skript", art=s["art"], breite=s["breite"], zweck=s["zweck"], verlauf=[ru_(s["p"])])
t_a, t_b = lage(L1_, schnitte(B1, L1_)[0][0]), lage(L1_, TO); t_s = [bei(L1_, x)[0] for x in np.linspace(t_a, t_b, 12)]   # Holtumer Straße: L 1 von der B 1 bis zur Unterkunft
K.reg["strassen"]["Holtumer Straße"] = dict(ort="Reetum", quelle="skript", art="Landstraße, Stück der L 1", breite=6.5, verlauf=[ru_(t_s), ru_([TO, tp(-8, 0), tp(-8, 56)])])
K.reg["hausnummern"].append([*ru_([T1])[0], "1", "Holtumer Straße"]); K.reg["oeffentlich"].append(dict(name="THW-Unterkunft", nummer="", adresse="Holtumer Straße 1", x=ru_([T1])[0][0], y=ru_([T1])[0][1], ort="Reetum")); K.reg["beschriftungen"].append([*ru_([tp(12, 75)])[0], "THW-Unterkunft"])
K.reg["wege"] = [z for z in K.reg.get("wege", [])]+[ru_(z) for z in ZUF]
def an_strasse(m, eig=None): return min((abst(m, s["p"]), n) for n, s in STR.items() if n != eig)[1]
FL = {"A 32": ["Bardau"], "A 34": ["Nordau"], "L 1": ["Steenbek"], "L 3": ["Steenbek"], "L 5": ["Erlenbek"], "L 6": ["Nordau", "Osterau"], "B 1": ["Bardau", "Krumme Au", "Lehne", "Erlenbek", "Osterau"], "Hauptstrecke Süd": ["Lehne", "Krumme Au"], "Hauptstrecke Nordost": ["Bardau", "Westersund", "Nordau", "Nordau"], "Abzweig Langby": ["Bardau"]}
Z_ = {}; BAU = []
for n, m, l in BRUE:
    if n in FL: k = Z_.setdefault(n, 0); Z_[n] += 1; BAU.append(dict(art="Brücke", name=f"{n} über {'den' if FL[n][k] == 'Westersund' else 'die'} {FL[n][k]}", laenge=int(round(l, -1)), x=round(float(m[0])), y=round(float(m[1]))))
assert all(Z_[n] == len(v) for n, v in FL.items()), Z_
for n, a, x in {(m, a): (m, a, x) for m, a, x in QUER}.values(): BAU.append(dict(art="Anschlussstelle" if (n, a) in AUF else "Brücke", name="Anschlussstelle Nesborg-Ost, "+f"{a} / {n}" if (n, a) in AUF else f"{n} über die {a}", laenge=None, x=round(float(x[0])), y=round(float(x[1]))))
for n, s in STR.items():
    for b, q in BAHN.items():
        for x, *_ in schnitte(s["p"], q): BAU.append(dict(art="Bahnübergang" if n[0] == "K" else "Brücke", name=f"{n} und {b}", laenge=None, x=round(float(x[0])), y=round(float(x[1]))))
K.reg["bauwerke"] = BAU
K.reg["bahn"] = {n: dict(verlauf=ru_(p), laenge=round(lang(p))) for n, p in BAHN.items()}
for n, s, q in NEU:
    c = H_[(HP, n)]; li = [b for b in BUS if (HP, n) in BUS[b][0]]; K.hal["haltestellen"].append(dict(ort=OL, name=n, lage=f"{s}, Zufahrt {n[8:]}" if n != "Abzweig Nordauwisch" else "L 10, Ecke L 11", x=round(float(c[0])), y=round(float(c[1])), linien=li, umstieg=[]))
TAKT = {"RE 1": "4–6 stündlich, 6–20 halbstündlich, 20–23 stündlich", "RB 1": "stündlich 5:30–22:30"}
HN_ = lambda h: h[1] if h[1].startswith((h[0], "Abzweig")) else f"{h[0]}, {h[1]}"
K.hal["linien"] = {}
[h["linien"].append("Schulfahrten der Regiobusse") for h in K.hal["haltestellen"] if (h["ort"], h["name"]) == ("Nesborg", "St. Laurentius") and "Schulfahrten der Regiobusse" not in h["linien"]]
for n, (h, _, _) in BUS.items(): K.hal["linien"][n] = dict(art="Bus", takt="Schulzeiten" if n[0] == "S" else "stündlich", km=round(WEGE[n][0]/1000, 1), halte=[HN_(x) for x in h], strassen=list(dict.fromkeys(x for x in WEGE[n][2] if x in STR or x == AF)))
for n, (z, h, _) in ZUG.items(): K.hal["linien"][n] = dict(art="Bahn", takt=TAKT[n], km=round(lang(z)/1000, 1), halte=[HN_(x) for x in h], strassen=[])
for n, (z, t, h) in SCHIFF.items(): K.hal["linien"][n] = dict(art="Schiff", takt=t, km=round(lang(z)/1000, 1), halte=list(h), strassen=[])
for n_, x in (("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))): open(os.path.join(K.ZIEL if NUR else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    S_u = lambda a: sum(lang(s["p"]) for s in STR.values() if s["art"].startswith(a))/1000
    for a, z in (("Autobahn", 31.3), ("Bundes", 39.2), ("Landstraße", 573.5), ("Wirt", 123.4)): print(a, round(S_u(a), 1), "km, Zahlenregister", z)
    print("Bahn", {n: round(lang(p)/1000, 1) for n, p in BAHN.items()}); print(len(BAU), "Bauwerke")
    for b in BAU: print(" ", b["art"], b["name"], b["laenge"] or "")
    for n, l in K.hal["linien"].items(): print(n, l["km"], "|", " – ".join(l["halte"]), "|", ", ".join(l["strassen"]))
