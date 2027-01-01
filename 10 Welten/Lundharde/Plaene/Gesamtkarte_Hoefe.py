#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – Stufe 12: die zwanzig Höfe, freigegeben am 30.12.2026.

Maßstab 1 : 1, 1 Einheit = 1 Meter, gleiches Blatt wie Stufe 1 bis 11; diese bleiben unverändert und laufen zuerst.
Je Hof ein Ausschnitt, der bis zur Landstraße reicht (560 bis 700 m breit), beim Heidhus 1.240 x 930 m, weil dort die vier Ferienhäuser weit im Gelände stehen.
Lage der Höfe, Landstraßen, Höhenlinien, Marsch, Heide, Moor, Gräben und Ackerschläge nach der Landschaftskarte (GEL, Meter ab Hofmitte, y nach Süden).
Das Hofzeichen der Landschaftskarte ist rund 280 m breit; hier steht an derselben Stelle die Hofanlage in glaubhafter Größe nach dem Höfebuch.
Eigener fester Zufallsstartwert (1782), jeder Lauf zeichnet dasselbe. Nur numpy.

Aufruf:  python3 Gesamtkarte_Hoefe.py [Zielordner]
schreibt Gesamtkarte_Hof_<Name>.svg (20 Blätter), ergänzt Strassenregister.json und Haltestellen.json.
"""
import contextlib, io, json, os, re
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import Gesamtkarte_Skript as K
    if not os.environ.get("NUR_HOEFE"): import Gesamtkarte_Camping                     # lädt alle vorigen Orte, schreibt in dieselben Register
from Gesamtkarte_Skript import P, A, w, fl, zug, kreis, txt, quer, re_, lang, bei, innen
out = K.out
rng = np.random.default_rng(1782)
KON = P["kontur"]
GEL = {
 '1': [["acker",[[685,-283],[-1077,28],[-1016,364],[742,57]]],["acker",[[619,-652],[-1143,-340],[-1082,-5],[680,-312]]],["weg",[[293,-718],[803,-1582]]],["weg",[[-194,1167],[198,146],[293,-718]]]],
 '2': [["heide",[[800,800],[79,800],[165,709],[411,633],[666,633],[800,649]]],["acker",[[1186,-1540],[-477,-307],[-231,19],[1427,-1214]]],["acker",[[921,-1899],[-742,-661],[-496,-335],[1162,-1568]]],["hoehe",[[-912,-340],[-770,-335],[-628,-331],[-487,-331],[-345,-331],[-203,-331],[-61,-321],[33,-307],[175,-265],[269,-217],[335,-170],[411,-90],[458,-5],[505,113],[529,208],[553,316],[576,444],[600,557],[624,680]]],["weg",[[66,-1214],[231,-5],[142,987]]]],
 '3': [["moor",[[-800,800],[-800,-173],[-761,-156],[-293,496],[-161,800]]],["acker",[[1053,-1908],[463,-397],[860,-241],[1450,-1757]]],["weg",[[-515,-784],[444,-926]]],["weg",[[-1294,189],[-151,387],[737,879]]]],
 '4': [["sand",[[684,800],[800,752],[800,800]]],["marsch",[[-800,-800],[-800,-783],[-786,-800]]],["acker",[[1691,-628],[510,-316],[595,9],[1776,-307]]],["acker",[[1597,-983],[416,-666],[505,-340],[1682,-657]]],["acker",[[1502,-1332],[321,-1016],[411,-694],[1592,-1011]]],["weg",[[359,-1951],[-28,-836]]],["weg",[[-28,-836],[-1143,-1148]]],["weg",[[-392,1063],[151,184]]]],
 '5': [["marsch",[[-800,-800],[-800,800],[28,800],[-800,110],[-800,-800]]],["graben",[[-954,194],[-907,109],[-864,28]]],["graben",[[-104,997],[-66,912],[-24,827]]],["graben",[[-794,515],[-737,439],[-680,364],[-624,288],[-567,213]]],["graben",[[-883,463],[-803,420],[-718,378],[-633,331],[-553,288]]],["graben",[[-359,888],[-288,831],[-213,775],[-137,718],[-61,661]]],["graben",[[19,959],[85,893],[156,827]]],["acker",[[827,-1044],[-198,-477],[-14,-142],[1011,-713]]],["acker",[[624,-1408],[-402,-841],[-213,-505],[808,-1072]]],["weg",[[-2891,666],[-57,288],[3250,-90]]],["weg",[[416,288],[1360,-2074]]],["weg",[[-57,288],[38,1247]]]],
 '6': [["moor",[[800,800],[13,800],[137,416],[364,90],[590,-184],[800,-425]]],["hoehe",[[784,510],[817,416],[846,321],[883,189],[921,85]]],["weg",[[775,-567],[-179,-189],[-992,76]]]],
 '7': [["moor",[[-276,-800],[-128,-723],[-279,-335],[-553,-14],[-789,302],[-800,308],[-800,-800]]],["acker",[[709,-316],[1441,713],[1781,472],[1053,-557]]],["acker",[[340,-52],[1068,978],[1408,737],[680,-293]]],["acker",[[-33,208],[699,1238],[1039,997],[312,-33]]],["weg",[[-864,2820],[-392,-14],[80,-2470]]],["weg",[[-463,397],[543,902]]],["weg",[[-392,-14],[-1384,-76]]]],
 '8': [["acker",[[-307,491],[-1483,1082],[-1318,1408],[-142,817]]],["acker",[[-482,137],[-1658,727],[-1497,1053],[-321,463]]],["acker",[[-661,-217],[-1838,373],[-1672,699],[-496,109]]],["acker",[[-836,-572],[-2012,14],[-1852,345],[-675,-246]]],["weg",[[1526,-487],[61,316],[-1450,1450]]],["weg",[[449,104],[638,987]]]],
 '9': [["marsch",[[-800,-800],[-800,800],[800,800],[800,756],[268,800],[-800,800],[-800,-800]]],["moor",[[-30,-800],[-524,-723],[-736,-800]]],["graben",[[307,931],[307,836],[307,742]]],["graben",[[-123,945],[-142,850]]],["weg",[[-3425,-14],[-118,-298],[3188,-487]]],["weg",[[118,2253],[-118,-109]]]],
 '10': [["heide",[[1300,356],[1134,368],[912,279],[751,137],[633,-14],[538,-156],[453,-298],[383,-458],[227,-661],[255,-879],[444,-1034],[713,-1096],[968,-1082],[1171,-1044],[1300,-1023]]],["hoehe",[[1412,-505],[1427,-364],[1445,-222],[1455,-128],[1474,14],[1497,151]]],["weg",[[-161,1880],[-132,1072],[-335,90],[-217,-1001],[61,-1932]]],["weg",[[-335,90],[879,-28],[2012,-19]]]],
 '11': [["moor",[[-800,230],[-800,-517],[-638,-307]]],["moor",[[800,800],[800,800],[800,790],[775,690],[800,560]]],["acker",[[430,-1464],[-482,-893],[-283,-572],[628,-1143]]],["weg",[[548,-1058],[-326,-208],[-879,690]]]],
 '12': [["marsch",[[800,-800],[-800,-800],[-800,800],[-800,800],[-800,-800],[-476,-800],[800,-498]]],["graben",[[761,-590],[746,-496]]],["graben",[[-132,-949],[-161,-860],[-194,-770],[-227,-680]]],["graben",[[321,-874],[302,-784],[283,-690],[265,-595]]],["acker",[[-874,-85],[-1082,1063],[-657,1143],[-449,-9]]],["weg",[[-1110,572],[-24,326],[1016,293]]],["weg",[[-1110,572],[-680,-463],[-189,-1398]]],["weg",[[-24,326],[61,1247]]]],
 '13': [["heide",[[800,-800],[800,-294],[798,-293],[543,-255],[307,-260],[90,-269],[-128,-298],[-335,-373],[-600,-420],[-800,-524],[-800,-800]]],["graben",[[-123,1001],[-109,912]]],["acker",[[2130,-378],[727,9],[831,373],[2234,-14]]],["weg",[[151,-992],[222,14],[420,1167]]],["weg",[[222,14],[-614,364],[-1346,709]]]],
 '14': [["marsch",[[-800,-800],[-800,800],[-484,800],[-572,-727],[-559,-800]]],["graben",[[-572,-775],[-491,-727]]],["graben",[[-501,850],[-435,784]]],["graben",[[-855,359],[-761,359],[-666,359],[-572,359],[-477,359]]],["graben",[[-675,685],[-600,624],[-529,562],[-458,501],[-387,439]]],["graben",[[-949,-47],[-855,-66],[-761,-85],[-671,-104],[-576,-123],[-487,-137]]],["graben",[[-836,-416],[-770,-482],[-704,-548],[-638,-614],[-572,-680],[-505,-746],[-439,-812]]],["graben",[[-945,156],[-850,142],[-756,123],[-661,109],[-572,90],[-477,76],[-383,61]]],["graben",[[-727,-647],[-638,-628],[-543,-609]]],["weg",[[619,-968],[-283,-184],[-1016,350]]]],
 '15': [["marsch",[[-800,-800],[-800,800],[765,800],[765,208],[-800,459],[-800,-800]]],["graben",[[94,921],[80,831],[61,737],[43,642],[24,553],[5,458],[-14,364],[-33,274]]],["graben",[[-690,638],[-709,543],[-723,453]]],["graben",[[576,727],[576,633],[576,538],[576,444],[576,350],[576,255]]],["graben",[[-350,926],[-373,836],[-402,746],[-425,652],[-449,562],[-472,472],[-501,378]]],["graben",[[340,864],[326,770],[307,680],[293,586],[279,491],[260,402],[246,307],[227,213]]],["weg",[[-1209,246],[-104,298]]]],
 '16': [["marsch",[[-800,-800],[-800,-562],[800,100],[800,800],[800,800],[800,-800]]],["graben",[[-198,-983],[-217,-888],[-236,-798],[-255,-704],[-274,-614],[-293,-520],[-312,-425]]],["graben",[[250,-907],[189,-831],[128,-761],[66,-690],[9,-614],[-52,-543],[-113,-472],[-175,-397]]],["graben",[[860,-453],[831,-364],[803,-274],[775,-184],[746,-94],[718,-5]]],["graben",[[38,-935],[14,-846],[-14,-756],[-38,-666],[-66,-572],[-90,-482],[-118,-392]]],["graben",[[633,-756],[581,-680],[529,-600],[477,-520],[425,-439],[373,-364],[321,-283],[269,-203]]],["graben",[[283,-897],[250,-812],[213,-723],[179,-633],[146,-548],[113,-458],[80,-368],[43,-283]]],["weg",[[2400,1275],[-198,331],[-3033,-709]]],["weg",[[90,435],[-331,1493]]]],
 '17': [["acker",[[-113,-71],[1318,345],[1431,-43],[5,-463]]],["acker",[[-236,354],[1190,770],[1308,383],[-123,-38]]],["acker",[[-553,690],[-1956,1077],[-1852,1441],[-449,1053]]],["weg",[[2853,789],[19,-250],[-2815,-1195]]],["weg",[[19,-250],[99,-1233]]]],
 '18': [["marsch",[[800,-800],[-800,-800],[-800,-321],[800,-590]]],["moor",[[800,800],[71,800],[85,765],[590,501],[800,525]]],["graben",[[-425,-860],[-397,-770],[-368,-680],[-340,-590],[-312,-501],[-279,-411]]],["graben",[[-576,-742],[-586,-647],[-600,-553],[-609,-458],[-624,-364]]],["graben",[[19,-968],[19,-874],[19,-779],[19,-685],[19,-590],[19,-496]]],["graben",[[614,-756],[595,-666],[576,-572],[557,-477]]],["graben",[[496,-794],[515,-699],[534,-609],[548,-515]]],["weg",[[-1030,-510],[-265,222]]]],
 '19': [["moor",[[304,800],[-800,800],[-800,404],[-217,491],[307,784]]],["acker",[[-562,-1483],[-47,-515],[302,-704],[-213,-1672]]],["acker",[[-940,-1280],[-425,-316],[-76,-501],[-590,-1469]]],["hoehe",[[-1006,76],[-912,57],[-770,28],[-671,9],[-534,-14],[-392,-33],[-298,-43],[-156,-47],[-14,-43],[80,-38],[222,-24],[364,-14],[505,-5],[647,0]]],["weg",[[-298,-213],[-501,-1011]]],["weg",[[-1223,548],[-298,-213]]]],
 '20': [["marsch",[[-800,-800],[-800,800],[800,800],[800,720],[-800,688],[-800,-800]]],["heide",[[316,-800],[288,-690],[165,-524],[-47,-430],[-279,-397],[-491,-387],[-699,-383],[-800,-394],[-800,-800]]],["graben",[[378,874],[397,779],[416,685],[435,595]]],["graben",[[-170,921],[-170,827],[-170,732],[-170,638]]],["acker",[[690,-586],[1138,392],[1422,265],[973,-713]]],["weg",[[-3429,118],[-123,-260],[3184,-543]]],["weg",[[-123,-260],[-57,831],[231,1549]]]],
}
GEEST = "#e4e6c6"; WIESE = "#c6d8a0"; HOFG = "#c3d69e"
PFL, SCHO, ASPH, BET, ERDE, SAND = "#cfc6b4", "#d9cfb4", "#c2c0ba", "#d0cdc6", "#d6c6a0", "#e6d6a4"
WO, REET, ST_, HA, HO, NEU = "#a4583f", "#b89a62", "#b0654a", "#a9b0b2", "#94734f", "#bdb7a8"        # Wohnhaus, Reetdach, Stall, Halle, Holzbau, Neubau

def abst(q, p):                                                  # wie K.abst, verträgt doppelte Punkte
    a, v = p[:-1], p[1:]-p[:-1]; t = np.clip(((q-a)*v).sum(1)/np.maximum((v*v).sum(1), 1e-9), 0, 1); return float(np.min(np.hypot(*(a+v*t[:, None]-q).T)))
def pf(p, zu=True): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x, y in p)+("Z" if zu else "")
def sam(ps, attr, komm, zu=True):
    if len(ps): w(f"<!-- {komm} --><path d=\"{''.join(pf(p, zu) for p in ps)}\" {attr}/>")
def ri(g): t = np.radians(g); return A(np.cos(t), np.sin(t))
def weich(p, zu=False, n=2):
    p = np.array(p, float)
    for _ in range(n):
        if zu: q = np.roll(p, -1, 0); p = np.stack([p*.75+q*.25, p*.25+q*.75], 1).reshape(-1, 2)
        else: p = np.vstack([p[:1]]+[np.array([a*.75+b*.25, a*.25+b*.75]) for a, b in zip(p[:-1], p[1:])]+[p[-1:]])
    return p
def baum(q, r, f=("#4d7038", "#5f8442", "#6f9450")):
    for k, (z, g) in enumerate(zip((1, .78, .45), f)): kreis(q-A(.12, .14)*r*k, r*z, g)
def punktreihe(ps, r, ab, f, komm): sam(ps, f'fill="none" stroke="{f}" stroke-width="{2*r}" stroke-linecap="round" stroke-dasharray="0 {ab}"', komm, False)
def schraffur(q, ab):                                            # Linien längs in einem Viereck
    a, b, c, d_ = q
    if np.hypot(*(b-a)) < np.hypot(*(c-b)): a, b, c, d_ = b, c, d_, a
    n = max(2, int(np.hypot(*(d_-a))//ab)); return [np.array([a+(d_-a)*k/n, b+(c-b)*k/n]) for k in range(1, n)]
def dach(h, c, u, l, b, reet=False):
    if l < b: u, l, b = quer(u), b, l
    m = b/2; v = l/2-m*.8
    sam([[c-u*l/2, c+u*l/2]] if not reet else [[c-u*v, c+u*v]]+[[c+u*v*s, c+u*l/2*s+quer(u)*b/2*t] for s in (1, -1) for t in (1, -1)], f'fill="none" stroke="{P["fachwerk"]}" stroke-width=".35"', "First", False)

class Hof:
    """Ein Blatt. Alle Maße in Metern ab Hofmitte, x nach Osten, y nach Süden; dreh dreht die Hofanlage im Uhrzeigersinn."""
    def __init__(s, nr, name, x, y, dreh, mitte, groesse, unter):
        s.nr, s.name, s.m, s.g, s.unter = nr, name, A(x, y), dreh, unter; s.vb = groesse and (x+mitte[0]-groesse[0]/2, y+mitte[1]-groesse[1]/2, *groesse); s.H, s.adr, s.oef, s.weg, s.schrift, s.tab = [], [], [], [], [], []
        s.gel = {}
        for t, p in GEL[str(nr)]: s.gel.setdefault(t, []).append(np.array(p, float)+s.m)
        if groesse is None:                                       # Blatt bis zur nächsten Landstraße
            f = min((s.lot(s.m, p) for p in s.gel["weg"]), key=lambda q: np.hypot(*(q-s.m))); r = {7: 215, 8: 190, 16: 215}.get(nr, 118); lo, hi = np.minimum(s.m-r, f-40), np.maximum(s.m+r, f+40); b = max(560, *((hi-lo)*(1, 4/3))); c = (lo+hi)/2; s.vb = (*np.round(c-A(b/2, b*.375)), round(b), round(b*.75))
        s.datei = "Gesamtkarte_Hof_"+name.replace("ü", "ue").replace("ö", "oe")+".svg"; out.clear()
        w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{s.vb[0]:.0f} {s.vb[1]:.0f} {s.vb[2]} {s.vb[3]+s.vb[2]*.09:.0f}" font-family="Georgia, \'Times New Roman\', serif">')
        w(f"<title>Gesamtkarte der Lundharde – Ausschnitt Hof {nr}, {name}</title><!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, Hof {nr}, {name} -->")
        w(f'<defs><clipPath id="blatt"><rect x="{s.vb[0]:.0f}" y="{s.vb[1]:.0f}" width="{s.vb[2]}" height="{s.vb[3]}"/></clipPath></defs><g clip-path="url(#blatt)"><!-- offene Geest --><rect x="{s.vb[0]:.0f}" y="{s.vb[1]:.0f}" width="{s.vb[2]}" height="{s.vb[3]}" fill="{GEEST}"/>')
    def l(s, *p): t = np.radians(s.g); q = np.array(p, float).reshape(-1, 2); r = q@np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])+s.m; return r[0] if len(r) == 1 else r
    @staticmethod
    def lot(q, p): a, v = p[:-1], p[1:]-p[:-1]; t = np.clip(((q-a)*v).sum(1)/np.maximum((v*v).sum(1), 1e-9), 0, 1); f = a+v*t[:, None]; return f[np.argmin(np.hypot(*(f-q).T))]
    def sicht(s, q, r=0): return s.vb[0]-r < q[0] < s.vb[0]+s.vb[2]+r and s.vb[1]-r < q[1] < s.vb[1]+s.vb[3]+r
    def streu(s, n, in_, frei_):
        B, v = [], 0
        while len(B) < n and v < n*30:
            v += 1; c = A(s.vb[0], s.vb[1])+rng.random(2)*A(s.vb[2], s.vb[3])
            if in_(c) and frei_(c): B.append(c)
        return B
    def land(s, hofplatz, zufahrt, acker=None, garten=None):
        """Gelände, Landstraßen, Zufahrt und Hofgrundstück. zufahrt: Punkte ab Hoftor; das letzte Stück läuft zum nächsten Punkt der Landstraße."""
        G = s.gel; s.platz = s.l(*hofplatz); s.gart = s.l(*garten) if garten else None
        for p in G.get("wald", []): fl(p, "#cfdcb8", "Wald im Bergland")
        for p in G.get("marsch", []): fl(p, WIESE, "Marschgrünland", "#a9c07f", 1.2)
        for p in G.get("sand", []): fl(p, "#e9e3cd", "Uferstreifen")
        for p in G.get("moor", []): fl(weich(p, True, 1), "#c4b69d", "Moor", "#8f8068", 1.6)
        for p in G.get("heide", []): fl(weich(p, True, 1), "#d9c3cf", "Heide", "#a8879a", 1.6)
        def in_(t): return lambda c: any(innen(c, p) for p in G.get(t, []))
        nah = lambda c: min([abst(c, x) for x in G.get("weg", [])]+[np.hypot(*(c-s.m))-(200 if s.nr == 6 else 96)]) > 14
        for t, n, f, k in (("heide", 420, "#b98aa6", "Heidekraut"), ("moor", 260, "#8f8068", "Moorbülten")):
            if t in G:
                B = s.streu(n, in_(t), nah); sam([[c-A(1.8, 0), c, c+A(1.8, 0)] for c in B], f'fill="none" stroke="{f}" stroke-width="1.5" stroke-linecap="round"', k, False)
        B = s.streu(170, lambda c: not any(innen(c, p) for t in ("marsch", "heide", "moor", "acker", "sand") for p in G.get(t, [])), nah); sam([[c-A(1.8, 1.3), c, c+A(1.8, -1.3)] for c in B], 'fill="none" stroke="#c3c99a" stroke-width=".8"', "Grasbüschel", False)
        if "marsch" in G: B = s.streu(260, in_("marsch"), nah); sam([[c-A(2, 1.4), c, c+A(2, -1.4)] for c in B], 'fill="none" stroke="#9db873" stroke-width=".8"', "Grasbüschel", False)
        for p in G.get("graben", []): zug(p, "#7fa9c4", 3, "Entwässerungsgraben")
        for i, p in enumerate(G.get("acker", [])):
            art = (acker or {}).get(i, "acker")
            fl(p, {"acker": ("#e6dcae", "#dbe0ad")[i % 2], "apfel": "#cfdda4", "tanne": "#dfe2bb"}[art], {"acker": "Ackerschlag", "apfel": "Apfelplantage, Reihen quer zum Gefälle", "tanne": "Schonung, Nordmanntannen in Reihen"}[art], "#b3a874", 1.2)
            if art == "acker": sam(schraffur(p, 13), 'fill="none" stroke="#c9bf8a" stroke-width=".7"', "Drillreihen", False)
            elif art == "apfel": punktreihe([np.array([a+(b-a)*.02, b-(b-a)*.02]) for a, b in schraffur(p, 9)], 1.7, 5, "#7f9f4c", "Apfelbäume")
            else:
                R = schraffur(p, 7); n = len(R)
                for k in range(4): punktreihe([np.array([a+(b-a)*.02, b-(b-a)*.02]) for a, b in R[k*n//4+(1 if k else 0):(k+1)*n//4]], (.8, 1.3, 1.8, 2.3)[k], 6, ("#7fa26a", "#5f8a4a", "#4d7a45", "#3f6b3f")[k], f"Tannen, Abschnitt {k+1}")
        for p in G.get("hoehe", []): zug(weich(p), "#b08a5e", 1.4, "Höhenlinie")
        W = G.get("weg", []); s.tor = s.l(*zufahrt)
        if s.tor.ndim == 1: s.tor = s.tor[None]
        q = s.tor[-1]; e = min((s.lot(q, p) for p in W), key=lambda f: np.hypot(*(f-q))); r = s.lot(s.tor[0], np.vstack([s.platz, s.platz[:1]])); r = r+(s.platz.mean(0)-r)*.12
        s.zuf = weich(np.vstack(([] if innen(s.tor[0], s.platz) else [r[None]])+[s.tor, e[None]])); s.ein = e
        if garten: fl(s.gart, HOFG, "Hofgrundstück", "#7f9f5c", 1)
        for c, br in (("#8a7f62", 9), ("#efe3b8", 7)):
            for p in W: zug(p, c, br, "Landstraße, 7 m" if br == 7 else "", ' stroke-linecap="round"')
            if s.name == "Heidhof": zug(A((43930, 19839), (43930, 19650)), c, br, "L 6 weiter nach Norden, wie auf der Kreiskarte" if br == 7 else "", ' stroke-linecap="round"')
            zug(s.zuf, c, br-2.6, f"Hofzufahrt {s.name}" if br == 7 else "", ' stroke-linecap="round"')
        for p in W: zug(p, "#efe3b8", 7, "", ' stroke-linecap="round"')
        # Alleebäume an der Zufahrt (Ausstattung)
        L = lang(s.zuf)
        for d_ in np.arange(22, L-16, 21):
            c, u = bei(s.zuf, d_)
            for sg in (1, -1):
                if rng.random() < .7: s.baeume_spaeter = getattr(s, "baeume_spaeter", []); s.baeume_spaeter.append((c+quer(u)*sg*7.5, float(rng.uniform(2.4, 3.6))))
    def flaeche(s, p, f, komm, rand="#8a8270", sw=.5): p = s.l(*p); fl(p, f, komm, rand, sw); s.tab.append(p); return p
    def bau(s, name, x, y, l, b, f, g=0, nr=None, oef=None, schr=None, reet=False, offen=False, erg=""):
        c = s.l((x, y)); u = ri(s.g+g); h = re_(c, u, l, b); s.H.append(h)
        fl(h, f, f"Gebäude {name}, {l:g} x {b:g} m{erg}", KON, .6, ' stroke-dasharray="2.4 1.2"' if offen else ""); dach(h, c, u, l, b, reet)
        if nr: s.adr.append((nr, c, name, u, b))
        if oef or nr: s.oef.append((oef or name, nr or "1", c))
        if schr is not None: s.schrift.append((c+A(*schr[1:3]), schr[0], schr[3] if len(schr) > 3 else "middle"))
        return c
    def ruf(s, x, y, t, anker="middle"): s.schrift.append((s.l((x, y)), t, anker))
    def rund(s, x, y, r, f, komm, innen_=None):
        c = s.l((x, y)); kreis(c, r, f, komm, f' stroke="{KON}" stroke-width=".5"')
        if innen_: kreis(c, r*.72, innen_)
        s.H.append(re_(c, A(1, 0), 2*r, 2*r)); return c
    def ende(s, haus1, hecke=True, ring=None):
        s.adr.sort(key=lambda a: int(a[0])); c1 = haus1
        tabu = s.H+[s.platz]+s.tab+[re_(q+A({'start': .5, 'end': -.5}.get(an_, 0)*len(t)*3, -2), A(1, 0), len(t)*3+1, 7) for q, t, an_ in s.schrift]; W = s.gel.get("weg", [])+[s.zuf]+s.weg
        if s.gart is not None and hecke:
            B = []
            for a, b in zip(s.gart, np.roll(s.gart, -1, 0)):
                for t in np.arange(0, 1, 5/np.hypot(*(b-a))):
                    c = a+(b-a)*t+rng.uniform(-.8, .8, 2)
                    if min(abst(c, x) for x in W) > 6.5 and not any(innen(c, x) or abst(c, np.vstack([x, x[:1]])) < 4 for x in tabu): B.append(c)
            w("<!-- Knick um den Hof -->"); [kreis(c, float(rng.uniform(2.2, 3.4)), ("#5f8442", "#6f9450", "#55793c")[int(rng.integers(0, 3))]) for c in B]
        frei = lambda c, r: min(abst(c, x) for x in W) > r+4 and not any(innen(c, x) or abst(c, np.vstack([x, x[:1]])) < r+2 for x in tabu)
        w("<!-- Bäume -->")
        for c, r in getattr(s, "baeume_spaeter", []):
            if not any(innen(c, x) or abst(c, np.vstack([x, x[:1]])) < r+2 for x in tabu) and min(abst(c, x) for x in s.gel.get("weg", [])) > r+4: baum(c, r)
        if s.gart is not None:
            n = 0
            for _ in range(500):
                c = s.gart.min(0)+rng.random(2)*np.ptp(s.gart, 0); r = float(rng.uniform(2.6, 4.6))
                if n < 14 and innen(c, s.gart) and frei(c, r) and abst(c, np.vstack([s.gart, s.gart[:1]])) > r+2: baum(c, r); tabu.append(re_(c, A(1, 0), 2*r+3, 2*r+3)); n += 1
        offen = [p for t in ("acker", "marsch", "sand") for p in s.gel.get(t, [])]; M = [b for b in s.streu(16, lambda c: not any(innen(c, p) for p in offen), lambda c: frei(c, 7) and np.hypot(*(c-s.m)) > 110 and not (c[0]-s.vb[0] < s.vb[2]*.36 and c[1]-s.vb[1] < s.vb[3]*.13))]
        for c in M: baum(c, float(rng.uniform(3, 5.5)))
        for t, wort, f in (("marsch", "Marschwiesen", "#4f6b34"), ("heide", "Heide", "#7a4f69"), ("moor", "Moor", "#5f5340")):
            for p in s.gel.get(t, []):
                Q = [q for x in np.arange(s.vb[0]+60, s.vb[0]+s.vb[2]-55, 20) for y in np.arange(s.vb[1]+90, s.vb[1]+s.vb[3]-25, 20) for q in [A(x, y)] if innen(q, p)]
                if Q: Q = np.array(Q); R = np.vstack([p, p[:1]]); E_ = [min(abst(q, R), abst(q, s.zuf), *(abst(q, x) for x in W), np.hypot(*(q-s.m))-60, q[0]-s.vb[0]-20, s.vb[0]+s.vb[2]-20-q[0], q[1]-s.vb[1], s.vb[1]+s.vb[3]-q[1]) for q in Q]; i = int(np.argmax(E_)); E_[i] > 18 and txt(Q[i], wort, 15*s.vb[2]/700, farbe=f, kursiv=True)
        for q, t, an_ in s.schrift: txt(q, t, 15 if t.startswith("Ferienhaus ") or t == "Galloways" else 6, anker=an_)
        w("<!-- Hausnummern -->")
        for n, c, na, u, b in s.adr: g = 2.4 if na.startswith("Ferienhaus") else 1; c = c+A(0, 14 if g > 1 else 0); kreis(c, 3.1*g, P["papier"], "", f' stroke="{KON}" stroke-width=".4"'); txt(c+A(0, 1.7*g), n, 4.8*g, fett=True, halo=False)
        k = s.vb[2]/900; x, y = s.vb[0]+22*k, s.vb[1]+42*k
        txt(A(x, y), s.name, 34*k, fett=True, anker="start"); txt(A(x+1, y+20*k), f"Hof {s.nr} · {s.unter}", 13*k, anker="start"); s.leiste(k)
        s.svg = "\n".join(out); s.haus1 = c1
    def leiste(s, k):
        y0 = s.vb[1]+s.vb[3]; h = s.vb[2]*.09; x0 = s.vb[0]; w(f'</g><rect x="{x0:.0f}" y="{y0:.0f}" width="{s.vb[2]}" height="{h:.0f}" fill="{P["papier"]}" stroke="{KON}" stroke-width="{k:.1f}"/>')
        F = [(WO, "Wohnhaus"), (REET, "Wohnhaus, Reetdach"), (ST_, "Stall, gemauerter Bau"), (HA, "Halle"), (HO, "Holzbau, Schuppen"), ("#efe3b8", "Landstraße, Zufahrt")]
        F += [(f, n) for t, f, n in (("marsch", WIESE, "Marschgrünland"), ("moor", "#c4b69d", "Moor"), ("heide", "#d9c3cf", "Heide"), ("acker", "#e6dcae", "Ackerschlag")) if any(innen(A(px, py), p) for p in s.gel.get(t, []) for px in np.arange(s.vb[0]+4, s.vb[0]+s.vb[2], 14) for py in np.arange(s.vb[1]+4, s.vb[1]+s.vb[3], 14))]+[(GEEST, "offene Geest")]
        for i, (f, n) in enumerate(F[:12]): x, y = x0+(16+(i//3)*160)*k, y0+(12+(i % 3)*23)*k; w(f'<rect x="{x:.1f}" y="{y:.1f}" width="{22*k:.1f}" height="{14*k:.1f}" fill="{f}" stroke="{KON}" stroke-width="{.6*k:.2f}"/>'); txt(A(x+28*k, y+11*k), n, round(12*k, 1), anker="start", halo=False)
        x, y = x0+650*k, y0+44*k
        for i in range(4): w(f'<rect x="{x+i*25:.1f}" y="{y:.1f}" width="25" height="{7*k:.1f}" fill="{P["schwarz"] if i % 2 == 0 else P["papier"]}" stroke="{P["schwarz"]}" stroke-width="{.6*k:.2f}"/>')
        txt(A(x, y-5*k), "0", round(12*k, 1), halo=False); txt(A(x+100, y-5*k), "100 m", round(12*k, 1), halo=False); x = x0+s.vb[2]-38*k
        fl(A((x, y0+8*k), (x+10*k, y0+46*k), (x, y0+38*k), (x-10*k, y0+46*k)), P["schwarz"], "Nordpfeil"); txt(A(x, y0+68*k), "N", round(18*k, 1), fett=True, halo=False); w("</svg>")
def rk(x0, y0, x1, y1): return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
def fahrz(h, x, y, l, b, g, f, komm): fl(re_(h.l((x, y)), ri(h.g+g), l, b), f, komm, KON, .2)
def zaun(h, p, komm="Weidezaun"): sam([h.l(*p)], 'fill="none" stroke="#7a5a34" stroke-width=".5" stroke-dasharray="2 .8"', komm, False)
def tiere(h, wo, n, f, r, komm): q = h.l(*wo); P_ = [c for a, b in rng.random((n*3, 2)) for c in [q[0]+(q[1]-q[0])*a+(q[3]-q[0])*b] if not any(innen(c, x) for x in (h.H if n > 2 else []))][:n]; w(f"<!-- {komm} -->"); [kreis(c, r, f, "", ' stroke="#7a766a" stroke-width=".2"') for c in P_]
def weg_(h, p, komm, br=2.6, f="#d9c9a0", d_=""): q = weich(h.l(*p)); zug(q, f, br, komm, ' stroke-linecap="round"'+d_); h.weg.append(q); return q
HOEFE = []
def hof(nr, name, x, y, dreh, unter, mitte=(0, 0), groesse=None): h = Hof(nr, name, x, y, dreh, mitte, groesse, unter); HOEFE.append(h); return h

# ---- Hof 1: Vierseithof 1893, alles umgebaut
h = hof(1, "Seekante", 39650, 12012, -9, "Ferienhof", (70, 20))
h.land(rk(-22, -21, 22, 21), ((22, 14), (48, 14), (90, 20)), garten=rk(-62, -52, 74, 66)); weg_(h, ((-36, -52), (-38, -140), (-60, -420), (-90, -760)), "Weidezuweg in die Marsch", 3.2)
h.flaeche(rk(-24, -21, 24, 21), SCHO, "Innenhof, heute Spielplatz"); h.flaeche(rk(21, 9.5, 50, 19), SCHO, "Hofeinfahrt", None)
h.bau("Nordflügel mit fünf Ferienwohnungen", 0, -26, 56, 10, ST_, nr="2", oef="Ferienhof Seekante, fünf Ferienwohnungen", schr=("Ferienwohnungen", 0, -9))
c = h.bau("Ostflügel, Wohnhaus von 1893", 27, -5, 28, 10, WO, 90, nr="1", oef="Hof Seekante, Wohnhaus", schr=("Wohnhaus", 9, 2, "start"))
h.bau("Westflügel mit Streichelzoo", -27, 0, 40, 10, ST_, 90, schr=("Streichelzoo", -9, 2, "end")); h.bau("Südflügel, Aufenthaltsraum, Waschküche, Frühstücksraum", 0, 26, 56, 10, ST_, schr=("Aufenthalt und Frühstück", 0, 13))
h.flaeche(rk(-60, -18, -34, 20), HOFG, "Auslauf Streichelzoo", "#7a5a34"); tiere(h, rk(-58, -16, -36, 18), 12, "#f4f1ea", .7, "Tiere im Auslauf"); h.flaeche(rk(-12, -10, -4, -3), SAND, "Sandkasten"); [fahrz(h, 4+3*i, -8, 2.4, 1.4, 90, "#dcc070", "Strohballen" ) for i in range(4)]; fahrz(h, 8, 6, 4, 1.9, 20, "#8a2f2f", "alter Trecker zum Draufsitzen"); h.flaeche(rk(44, 24, 72, 42), SCHO, "Parkplatz der Gäste"); [fahrz(h, 48+4.4*i, 30, 4.4, 1.8, 90, "#5b6f7f", "Auto") for i in (0, 1, 3)]
h.ruf(-8, 4, "Sandkasten"); h.ruf(58, 50, "Parkplatz"); h.ende(c)

# ---- Hof 2: Weihnachtsbäume
h = hof(2, "Tannenkoppel", 3462, 27000, -4, "Weihnachtsbäume, 32 ha Nordmanntanne", (50, -30))
h.land(rk(-24, -10, 34, 26), ((34, 6), (70, 4), (120, -4)), acker={0: "tanne", 1: "tanne"}, garten=rk(-58, -44, 60, 48))
h.flaeche(rk(-26, -10, 38, 28), SCHO, "Hofplatz, geschottert"); c = h.bau("Wohnhaus von 1921", -40, 2, 22, 8, WO, 90, nr="1", oef="Hof Tannenkoppel, Wohnhaus", schr=("Wohnhaus", -7, 2, "end"))
h.bau("Maschinenhalle", -6, -20, 30, 16, HA, schr=("Maschinenhalle", 0, -11)); h.bau("offener Schuppen mit Netzmaschine und Paletten", 32, -18, 24, 10, HO, offen=True, schr=("Netzmaschine", 0, -9)); h.flaeche(rk(-18, 30, -12, 32.5), HOFG, "Stellfläche Containerbüro, nur November bis Januar")
[fahrz(h, 24+3*i, -10, 1.2, .9, 0, "#c9a15f", "Palette") for i in range(5)]; h.ruf(8, 12, "Hofplatz"); h.ruf(-14, 39, "Containerbüro (Nov.–Jan.)"); h.ende(c)

# ---- Hof 3: Ackerbau, Winkelhof
h = hof(3, "Grenzkamp", 46519, 14804, 8, "Ackerbau, 180 ha", (-60, 120))
h.land(rk(-26, -26, 30, 40), ((-10, 40), (-14, 70), (-40, 130)), garten=rk(-60, -56, 92, 56))
h.flaeche(rk(-27, -27, 80, 40), PFL, "offene Maschinenfläche"); c = h.bau("Wohnhaus von 1901, Backsteinfassade", -34, -10, 24, 12, WO, 90, nr="1", oef="Hof Grenzkamp, Wohnhaus", schr=("Wohnhaus", -9, 2, "end"))
h.bau("Wirtschaftsgebäude", -4, -34, 38, 12, ST_, schr=("Wirtschaftsgebäude", 0, -9)); h.bau("Maschinenhalle 1", 34, -6, 46, 20, HA, 90, schr=("Halle 1", 0, 2)); h.bau("Lagerhalle 2", 66, -6, 46, 20, HA, 90, schr=("Halle 2", 0, 2))
fahrz(h, 2, 6, 6, 2.6, 15, "#4f7a4a", "Schlepper"); fahrz(h, 4, 18, 9, 3, 15, "#c9a15f", "Anhänger"); h.ruf(-2, 30, "Maschinenfläche"); h.ende(c)

# ---- Hof 4: Ziegen, Käserei, Urkorn
h = hof(4, "Aumarsch", 36703, 32055, 14, "Ziegen, Käserei und Getreide", (60, 60))
h.land(rk(-30, -2, 34, 22), ((22, 22), (40, 44), (80, 90)), garten=rk(-64, -46, 66, 60))
h.flaeche(rk(-34, -8, 38, 22), ERDE, "Hofplatz, unbefestigt"); c = h.bau("Hallenhaus von 1856, Wohnteil", -36, -20, 16, 14, WO, nr="1", oef="Hof Aumarsch, Wohnhaus", schr=("Hallenhaus", -4, -10)); h.bau("Hallenhaus, Stallteil mit Hofladen", -17, -20, 22, 14, ST_, oef="Hofladen Aumarsch", schr=("Hofladen", 0, 11)); h.bau("Käserei, Anbau von 2009", 0.5, -21, 13, 9, NEU, oef="Käserei Aumarsch", schr=("Käserei", 4, -8))
h.bau("offener Ziegenstall", 34, -22, 32, 13, HO, offen=True, schr=("Ziegenstall", 0, -9)); h.bau("Getreidehalle mit Reinigung und Mühle", -16, 36, 40, 18, HA, schr=("Getreidehalle mit Mühle", 0, 15)); tiere(h, rk(8, -10, 36, 12), 18, "#f4f1ea", .65, "Ziegen auf dem Hofplatz"); h.ende(c)

# ---- Hof 5: Feldgemüse, Kühlhaus
h = hof(5, "Bargenhof", 37374, 20024, -6, "Feldgemüse, 95 ha", (15, 90))
h.land(rk(-40, -40, 44, 40), ((-20, 60), (-16, 90), (0, 150)), garten=rk(-84, -72, 94, 66))
h.flaeche(rk(-44, -44, 46, 62), ASPH, "Hofplatz, asphaltiert"); c = h.bau("Wohnhaus, lang, quer zum Hang", -8, -54, 36, 11, WO, nr="1", oef="Hof Bargenhof, Wohnhaus", schr=("Wohnhaus", 0, -9))
h.bau("gemauerte Halle von 1968", -54, -24, 32, 16, ST_, 90, schr=("Halle 1968", -10, 2, "end")); h.bau("Leichtbauhalle von 2004", -56, 22, 40, 20, HA, 90, schr=("Halle 2004", -12, 2, "end")); h.bau("Leichtbauhalle von 2019", 18, 44, 44, 22, HA, schr=("Halle 2019", 0, 17)); h.bau("Kühlhaus", 64, -12, 50, 32, NEU, 90, oef="Kühlhaus Bargenhof", schr=("Kühlhaus", 0, 35)); h.bau("Unterkunft der Erntehelfer, früher Stall", 40, -56, 26, 10, ST_, nr="2", oef="Unterkunft der Erntehelfer, Bargenhof", schr=("Unterkunft Erntehelfer", 0, -9))
for i in range(3): fahrz(h, 38, -26+13*i, 13, 2.6, 0, "#e9e6dc", "Lastwagen am Kühlhaus")
h.ruf(-8, 4, "Hofplatz, Wendefläche"); h.ende(c)

# ---- Hof 6: Forellenzucht, elf Teiche
h = hof(6, "Bekhof", 38276, 29107, 0, "Forellenzucht, elf Teiche", (-110, -40))
h.land(rk(0, -34, 32, 34), ((8, -44), (4, -80), (-20, -150)), garten=rk(-196, -64, 94, 78))
T = [(-30-38*i, -30+34*j) for j, n in ((0, 4), (1, 4), (2, 3)) for i in range(n)]; GR = [np.array([(-30-38*i, -30), (-30-38*i, 38)]) for i in range(3)]
BACH = [np.array([tuple(map(float, q.split(","))) for q in t.split()])/.02117 for t in re.findall(r'<path d="M([^"]+)"[^>]*stroke="#2f6fae"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Orte", "Landschaftskarte.svg"), encoding="utf-8").read())]
for b, n in zip(BACH, ("Bach aus den Hügeln beim Sünnenhang", "Bach zur Erlenbek")): zug(b, "#7fa9c4", 3, n, ' stroke-linecap="round"')
for y in (-49, 57): zug(h.l((-18, y), (-144, y)), "#7fa9c4", 2.6, "Verteilgraben zu den Teichen" if y > 0 else "Ablaufgraben der Teiche", ' stroke-linecap="round"'); h.weg.append(h.l((-18, y), (-190, y), (-420, y)))
for a, b in [((-30-38*i, -49), (-30-38*i, 4)) for i in range(4)]+[((-30-38*i, 4), (-30-38*i, 57)) for i in range(4)]: zug(h.l(a, b), "#7fa9c4", 1.6, "Überlauf")
for y in (-13, 21): h.weg.append(weg_(h, ((2, y), (-90, y), (-180, y)), "Kiesweg", 2.4, "#ddd2b8"))
for i, (x, y) in enumerate(T):
    q = weich(h.l(*rk(x-15, y-9.5, x+15, y+9.5)), True, 2); fl(q, "#6f9fbd", f"Erdteich {i+1}, rund 30 x 19 m"+(", Karpfen" if i == 10 else ", Forellen und Saiblinge"), "#7d8a5a", 1.4); h.H.append(re_(h.l((x, y)), A(1, 0), 30, 19)); h.ruf(x, y+2, str(i+1))
h.flaeche(rk(0, -40, 34, 40), SCHO, "Hofplatz, Kies"); c = h.bau("Wohnhaus von 1923", 12, -20, 17, 10, WO, 90, nr="1", oef="Hof Bekhof, Wohnhaus", schr=("Wohnhaus", 0, 15)); h.bau("Anbau am Wohnhaus", 21.2, -23, 8, 8, WO)
h.bau("Brutanlage", 42, -34, 16, 10, HO, 90, schr=("Brutanlage", 8, 2, "start")); h.bau("Aufzuchthalle", 43, -8, 28, 12, HA, 90, schr=("Aufzuchthalle", 9, 2, "start")); h.bau("Räucherei", 42, 16, 11, 9, ST_, 90, oef="Räucherei Bekhof", schr=("Räucherei", 8, 2, "start")); h.bau("Verkaufsraum", 42, 32, 9, 8, HO, 90, oef="Verkaufsraum Bekhof", schr=("Verkaufsraum", 8, 2, "start"))
for x, y in ((-49, 4), (-125, -30), (-87, 38), (-125, 4), (-49, -30)): baum(h.l((x, y)), 3.6, ("#6f8f5a", "#86a56c", "#9dba84"))
h.ruf(-200, -54, "Bach zur Erlenbek", "end"); h.ruf(100, 128, "Bach", "end"); h.ende(c, hecke=False)

# ---- Hof 7: Äpfel, Mosterei
h = hof(7, "Sünnenhang", 42527, 30246, 6, "Apfelanbau und Mosterei, 28 ha", (-60, 30))
h.land(rk(-34, 4, 30, 36), ((-34, 22), (-70, 20), (-130, 4)), acker={0: "apfel", 1: "apfel", 2: "apfel"}, garten=rk(-62, -56, 40, 46))
h.flaeche(rk(-36, -14, 38, 34), PFL, "Hof, gepflastert"); c = h.bau("Wohnhaus von 1908, zweigeschossig", -20, -8, 18, 12, WO, nr="1", oef="Hof Sünnenhang, Wohnhaus", schr=("Wohnhaus", 0, 12)); h.bau("Mosterei, umgebaute Scheune", -24, -36, 28, 13, ST_, oef="Mosterei Sünnenhang", schr=("Mosterei", 0, -9)); h.bau("Sortieranlage, Anbau von 2011", -3, -36, 14, 11, NEU, schr=("Sortierung", 0, 11))
h.bau("Kühlhalle 1", 22, -42, 24, 13, HA, schr=("Kühlhallen", 0, -9)); h.bau("Kühlhalle 2", 22, -24, 24, 13, HA); h.bau("Verkaufsraum mit Fenstern zum Hang", 24, 2, 12, 8, HO, 90, oef="Verkaufsraum Sünnenhang", schr=("Verkaufsraum", -2, 14))
k = h.l((-2, 20)); baum(k, 6.5, ("#4d7038", "#6b8f42", "#86a552")); h.schrift.append((k+A(0, 13), "alte Kastanie", "middle")); h.ende(c)

# ---- Hof 8: Baumschule, Urkorn mit Ochsen
h = hof(8, "Werderkamp", 14676, 28120, -12, "Baumschule und Urkorn mit Ochsengespann", (-20, 90))
h.land(rk(-20, -18, 26, 22), ((4, 24), (10, 60), (30, 140)), garten=rk(-52, -46, 56, 40))
h.flaeche(rk(-22, -18, 28, 26), PFL, "Hofplatz, gepflastert"); c = h.bau("Wohnhaus von 1874", -30, -10, 18, 11, WO, 90, nr="1", oef="Hof Werderkamp, Wohnhaus", schr=("Wohnhaus", -8, 2, "end")); h.bau("Stallteil am Wohnhaus", -30, 7, 16, 11, ST_, 90, schr=("Stallteil", -8, 2, "end"))
h.bau("Ochsenstall", 4, -26, 22, 11, ST_, schr=("Ochsenstall", 0, -8)); h.bau("offener Wagenschuppen", 35, -4, 28, 9, HO, 90, offen=True, schr=("Wagenschuppen", 7, 2, "start")); h.bau("Schuppen für die Sämereien", 34, 22, 12, 8, HO, 90, schr=("Sämereien", 7, 2, "start"))
fahrz(h, 6, 2, 4.5, 1.8, 10, "#a07a4a", "Ochsenkarren"); [fahrz(h, 1.5, 1.5+s_, 2.6, .9, 10, "#6a4a30", "Ochse") for s_ in (-1, 1)]
b = h.l(*rk(-160, -150, 40, 0-60+0)); fl(b, "#d3dcb0", "Baumschule, erster Teil", "#8a9a60", 1); sc = [h.l(*rk(-160, -150, 40, -60)), h.l(*rk(60, -150, 130, 21))]; fl(sc[1], "#d3dcb0", "Baumschule, zweiter Teil", "#8a9a60", 1); h.H += sc
for q, r0 in zip(sc, (1.2, 1.7)):
    R = schraffur(q, 5); n = len(R); [punktreihe([a+(b_-a)*A([.02], [.98]) for a, b_ in R[i*n//3+1:(i+1)*n//3]], r0*(.7+.3*i), 5, ("#7fa26a", "#5f8a4a", "#86a552")[i], ("heimische Gehölze", "Hecken- und Wallpflanzen", "Obstbaum-Hochstämme")[i]) for i in range(3)]
h.ruf(95, -155, "Baumschule, 3 ha"); h.ende(c)

# ---- Hof 9: Pferde
h = hof(9, "Heidhof", 44048, 19948, 3, "Pferdehof, achtzehn Boxen", (-40, -40))
h.land(rk(-50, -18, 4, 2), ((-50, -8), (-70, -8), (-84, -6)), garten=rk(-62, -50, 84, 58))
h.flaeche(rk(-52, -20, -6, 2), SCHO, "Hofplatz"); c = h.bau("Wohnhaus von 1912", -36, -30, 20, 11, WO, nr="1", oef="Hof Heidhof, Wohnhaus", schr=("Wohnhaus", 0, -9)); h.bau("Pferdestall mit achtzehn Boxen, Scheune, umgebaut 2008", -28, 9, 36, 12, ST_, oef="Pferdestall Heidhof", schr=("Pferdestall", 0, 12)); h.bau("Reithalle", 15, -20, 40, 20, HA, oef="Reithalle Heidhof", schr=("Reithalle 20 × 40 m", 0, -14))
h.H.append(h.flaeche(rk(-4, 22, 36, 42), SAND, "Reitplatz 20 x 40 m, Sand", "#7a5a34", .8)); h.ruf(16, 34, "Reitplatz"); q = h.rund(54, -22, 8, SAND, "Führanlage", HOFG); h.schrift.append((q+A(0, 14), "Führanlage", "middle"))
for i in range(4): p = h.flaeche(rk(44+(i % 2)*19, -2+(i//2)*26, 61+(i % 2)*19, 22+(i//2)*26), HOFG, "Paddock", "#7a5a34", .6); h.H.append(p); tiere(h, rk(47+(i % 2)*19, 2+(i//2)*26, 58+(i % 2)*19, 18+(i//2)*26), 2, "#6a4a30", .9, "Pferde")
h.ruf(62, 57, "Paddocks"); weg_(h, ((-50, 26), (-90, 40), (-200, 60), (-420, 40), (-640, 90)), "Reitweg zur Heide", 2.2, "#dccf9f", ' stroke-dasharray="6 3"'); h.ruf(-190, 72, "Reitweg zur Heide"); h.ende(c)

# ---- Hof 10: Beweidung und Ferien
h = hof(10, "Heidhus", 2754, 31020, 0, "Galloways, Ponys und vier Ferienhäuser", (420, -260), (1240, 930))
h.land(rk(-12, -8, 22, 10), ((6, 12), (6, 24), (6, 40)), garten=None)
h.flaeche(rk(-18, -12, 24, 14), ERDE, "Hofplatz"); c = h.bau("Wohnhaus von 1832", -8, -20, 22, 10, REET, nr="1", oef="Hof Heidhus, Wohnhaus", schr=("Wohnhaus", 0, -9), reet=True); h.bau("offener Unterstand für die Tiere", 34, -16, 16, 7, HO, 90, offen=True, schr=("Unterstand", 6, 2, "start")); h.bau("Geräteschuppen", -28, 4, 10, 6, HO, 90, schr=("Geräte", -5, 2, "end")); h.bau("Heulager", 30, 10, 15, 9, HO, schr=("Heulager", 10, 2, "start"))
FH = ((500, -400), (720, -230), (850, -520), (940, -75)); st = (22, -3)
for i, (p, v) in enumerate(zip(FH, (((160, -60), (330, -260)), ((300, -60), (500, -140)), ((610, -330), (720, -430)), ((840, -100),)))): weg_(h, (*((st, (54, -4)) if i in (0, 1) else ( (FH[i-2][0]-11, FH[i-2][1]+9),)), *v, (p[0]-11, p[1]+9)), f"Sandweg zum Ferienhaus {i+1}", 2.4, "#e0d2a6")
for i, (p, jahr) in enumerate(zip(FH, (2014, 2014, 2019, 2019))): h.bau(f"Ferienhaus {i+1}, Holzbau von {jahr}", *p, 10, 7, HO, (12, -20, 35, 5)[i], nr=str(i+2), oef=f"Ferienhaus {i+1}, Heidhus", schr=(f"Ferienhaus {i+1}", 0, -8))
tiere(h, rk(560, -160, 640, -110), 14, "#3a2c22", 1.3, "Galloways"); tiere(h, rk(600, -520, 660, -480), 6, "#8a5a34", 1.1, "Ponys"); h.ruf(600, -100, "Galloways"); h.ende(c)

# ---- Hof 11: Schafe am Hang
h = hof(11, "Höhenkate", 42702, 15002, 0, "Schafhaltung", (-110, -90))
h.land(rk(-26, -8, 26, 14), ((-26, 2), (-60, -8), (-120, -60)), garten=rk(-46, -42, 58, 42))
h.flaeche(rk(-28, -8, 30, 16), ERDE, "Platz, ungepflastert"); c = h.bau("Wohnhaus von 1782", -16, -18, 22, 11, REET, nr="1", oef="Hof Höhenkate, Wohnhaus mit Verkaufstisch", schr=("Wohnhaus", 0, -9), reet=True); h.bau("Schafstall aus den Sechzigern", 0, 25, 44, 12, ST_, schr=("Schafstall", 0, 13)); h.bau("Schuppen", 42, -14, 14, 9, HO, 90, schr=("Schuppen", 0, -11))
fahrz(h, -3.4, -14, 1.8, .9, 90, "#c9a15f", "Verkaufstisch neben der Haustür"); h.ruf(-1, -10, "Verkaufstisch", "start"); [zug(h.l(*[(x, 48+9*i+3*np.sin(x/30+i)) for x in range(-90, 95, 6)]), "#b0a070", .8, "Hangkante hinter dem Stall" if i == 0 else "", ' stroke-dasharray="5 2"') for i in range(4)]; tiere(h, rk(-60, 60, 70, 130), 40, "#f4f1ea", .8, "Schafe am Hang"); h.ende(c)

# ---- Hof 12: Rinder in der Marsch, Vierseithof 1847
h = hof(12, "Nordermarsch", 43127, 11814, 0, "Rinder in der Marsch", (0, 60))
h.land(rk(-20, -20, 20, 20), ((-24, 22), (-34, 40), (-30, 120)), garten=rk(-64, -56, 66, 60)); weg_(h, ((38, -36), (52, -80), (60, -300), (74, -700)), "Weidezuweg in die Marsch", 3.2)
h.flaeche(rk(-23, -21, 23, 21), PFL, "Innenhof, gepflastert"); h.flaeche(rk(-33, 14, -20, 34), PFL, "Hofeinfahrt", None); c = h.bau("Wohnhaus von 1847, Südflügel", 6, 27, 46, 12, WO, nr="1", oef="Hof Nordermarsch, Wohnhaus", schr=("Wohnhaus", 0, 14)); h.bau("große Stallung von 1962, Nordflügel", 0, -29, 62, 16, ST_, schr=("Stallung 1962", 0, -11)); h.bau("Westflügel, Scheune", -29, -3, 34, 11, ST_, 90, schr=("Scheune", -9, 2, "end")); h.bau("Ostflügel mit Altenteil", 29, 0, 40, 11, ST_, 90, nr="2", oef="Altenteil Nordermarsch", schr=("Altenteil", 9, 2, "start"))
k = h.l((0, 0)); baum(k, 6); h.schrift.append((k+A(0, 13), "Linde", "middle")); h.ende(c)

# ---- Hof 13: Imkerei
h = hof(13, "Heidkate", 3439, 18323, -6, "Imkerei", (70, 10))
h.land(rk(-24, -8, 26, 14), ((16, 16), (22, 40), (28, 66)), garten=rk(-70, -48, 46, 36))
h.flaeche(rk(-26, -12, 28, 18), SCHO, "Hofplatz"); c = h.bau("Wohnhaus von 1901", -20, -18, 17, 9, WO, nr="1", oef="Hof Heidkate, Wohnhaus", schr=("Wohnhaus", 0, -8)); h.bau("Wirtschaftsteil am Wohnhaus", -4, -18, 14.6, 9, ST_); h.bau("Schleuderei, Anbau von 1988", 13, -18, 19, 10, NEU, oef="Schleuderei Heidkate", schr=("Schleuderei", 12, 2, "start")); h.bau("offene Halle für Beuten", 2, -38, 26, 10, HO, offen=True, schr=("Halle für Beuten", 0, -8)); fahrz(h, 14, 4, 6, 2.2, 10, "#8a8270", "Anhänger mit Rampe")
w("<!-- dreißig Beuten im Hofgarten -->"); [fl(re_(h.l((-62+4.6*(i % 6), -14+6*(i//6))), ri(h.g), 1.2, 1), ("#d2a23a", "#5b7f8c", "#c25b3a")[i % 3], "Beute" if i == 0 else "", KON, .15) for i in range(30)]; h.H.append(h.l(*rk(-65, -17, -36, 13))); h.ruf(-50, 22, "30 Beuten"); h.ende(c)

# ---- Hof 14: Wasserbüffel
h = hof(14, "Nordauwisch", 35432, 17544, 0, "Wasserbüffel und Käserei", (-90, -60))
h.land(rk(-24, -8, 30, 24), ((-26, 4), (-70, -8), (-110, -60)), garten=None)
h.flaeche(rk(-26, -10, 32, 22), SCHO, "Hofplatz"); fl(re_(h.l((-14, -20)), A(1, 0), 25, 16), "#c9c0a6", "hoher Sockel aus Backstein", KON, .4); c = h.bau("Wohnhaus von 1902", -14, -20, 21, 12, WO, nr="1", oef="Hof Nordauwisch, Wohnhaus", schr=("Wohnhaus", 0, -11)); h.bau("Käserei, Anbau von 2016", 7, -20, 16, 10, NEU, oef="Käserei Nordauwisch", schr=("Käserei", 2, -8)); h.bau("offener Laufstall", 8, 32, 42, 18, HO, offen=True, schr=("Laufstall", 0, 16))
h.bau("Verkaufsraum am Weg", -141, -109, 7, 5, HO, -50, oef="Verkaufsraum Nordauwisch", schr=("Verkaufsraum", 7, 0, "start")); w("<!-- Ring aus Erlen -->")
for g in np.arange(0, 360, 7.5):
    q = h.l(ri(g)*A(66, 60)+A(0, 4))+rng.uniform(-1.6, 1.6, 2)
    if abst(q, h.zuf) > 8: baum(q, float(rng.uniform(3, 4)), ("#557a4a", "#6b9058", "#82a56c"))
q = weg_(h, ((-150, -92), (-140, -20), (-120, 60), (-150, 130)), "Trampelpfad zu den Büffeln", 1.4, "#cdbb8a", ' stroke-dasharray="3 2"'); [fahrz(h, x, y, 1.8, .6, g, "#7a5a34", "Bank") for x, y, g in ((-134, 20, 80), (-146, 124, 110))]; h.ruf(-112, 76, "Trampelpfad, zwei Bänke", "start"); tiere(h, rk(-250, 40, -170, 130), 22, "#3a3230", 1.3, "Wasserbüffel"); h.ende(c)

# ---- Hof 15: Schweinemast
h = hof(15, "Ostkoppel", 48314, 20340, 0, "Schweinemast, 2.400 Plätze", (-30, 60))
h.land(rk(-56, -44, -26, 34), ((-46, 36), (-54, 70), (-74, 150)), garten=rk(-88, -74, 94, 54))
h.flaeche(rk(-60, -54, -24, 38), BET, "Hofplatz, befestigt, für Sattelzüge"); h.flaeche(rk(-26, -58, 52, 26), "#d4d0c4", "Umfahrt der Ställe", None); c = h.bau("Wohnhaus von 1954", -72, -44, 14, 10, WO, 90, nr="1", oef="Hof Ostkoppel, Wohnhaus", schr=("Wohnhaus", 0, -10))
for i, j in enumerate((1996, 2007, 2014)): h.bau(f"Maststall von {j}", 12, -46+30*i, 72, 17, HA, schr=(f"Maststall {j}", 0, 2))
[h.rund(-32, y, 2.6, "#d9d9d2", "Futtersilo") for y in (-31, -1)]; h.ruf(-37, -30, "Futtersilo", "end"); h.bau("Verladerampe", -30, -16, 10, 5, BET, schr=("Verladerampe", -8, 2, "end")); q = h.rund(70, -16, 12, "#8a8270", "Güllebehälter, Ø 24 m", "#6a5f48"); h.schrift.append((q+A(0, 20), "Güllebehälter", "middle")); fahrz(h, -46, 20, 16.5, 2.6, 80, "#e9e6dc", "Sattelzug"); h.ende(c)

# ---- Hof 16: Legehennen
h = hof(16, "Wiesenkamp", 9173, 17714, 20, "Bio-Legehennen, 6.000 Tiere", (-30, 60))
h.land(rk(-50, 14, 24, 40), ((-24, 44), (-28, 70), (-40, 150)), garten=rk(-84, -188, 74, 56))
h.flaeche(rk(-56, 8, 26, 44), SCHO, "Hofplatz"); c = h.bau("Wohnhaus von 1934", -66, 24, 15, 11, WO, 90, nr="1", oef="Hof Wiesenkamp, Wohnhaus", schr=("Wohnhaus", 0, 18)); h.bau("Packstelle mit Sortiermaschine und Kühlraum", 12, 34, 24, 13, NEU, oef="Packstelle Wiesenkamp", schr=("Packstelle", 0, 16)); h.flaeche(rk(-5, 30, 0, 38), BET, "Verladerampe")
for i, (y, j) in enumerate(((-6, 2011), (-52, 2018))): h.bau(f"Hennenstall von {j}, 3.000 Plätze", 0, y, 66, 13, HA, schr=(f"Hennenstall {j}", 0, 2)); h.flaeche(rk(-33, y-12, 33, y-6.5), SAND, "Kaltscharrfläche, Wintergarten", KON, .4); h.H.append(h.l(*rk(-33, y-12, 33, y-6.5)))
for x, y in ((-60, -76), (-30, -100), (10, -84), (44, -104), (60, -70), (-62, -110), (-40, -150), (0, -140), (36, -158), (-66, -168)): h.H.append(h.flaeche(rk(x-3, y-2, x+3, y+2), HO, "Unterstand auf der Wiese")); baum(h.l((x+9, y+3)), 3.4)
tiere(h, rk(-74, -180, 66, -68), 240, "#b5673a", .4, "Hennen im Auslauf"); tiere(h, rk(-32, -38, 32, -22), 50, "#b5673a", .4, "Hennen im Auslauf"); zaun(h, ((-80, -20), (-80, -184), (70, -184), (70, -20)), "Elektrozaun"); fahrz(h, -32, 47, 1.4, 1, 0, "#d2b45a", "Eierautomat am Hoftor"); h.ruf(-35, 52, "Eierautomat", "end"); h.ende(c)

# ---- Hof 17: Getreide und Raps
h = hof(17, "Westerfeld", 6122, 17256, 16, "Ackerbau mit Getreidetrocknung", (10, -70))
h.land(rk(-40, -60, -18, 60), ((-29, -62), (-26, -90), (-20, -150)), garten=rk(-62, -72, 92, 74))
h.flaeche(rk(-42, -64, -14, 64), PFL, "Hofplatz"); h.flaeche(rk(-16, -18, 44, 62), SCHO, "befestigte Fläche an den Hallen", None); c = h.bau("Wohnhaus von 1878 mit Krüppelwalmdach", 4, -48, 24, 12, WO, nr="1", oef="Hof Westerfeld, Wohnhaus", schr=("Wohnhaus", 0, -10), reet=True); h.bau("alte Scheune, heute Werkstatt", 5, -24, 28, 13, ST_, schr=("Werkstatt", 0, 13)); h.bau("Maschinenhalle von 1994", 10, 6, 46, 20, HA, schr=("Halle 1994", 0, 2)); h.bau("Maschinenhalle von 2012", 10, 40, 48, 24, HA, schr=("Halle 2012", 0, 2))
[h.rund(48, y, 5, "#d9d9d2", "Getreidesilo", "#c4c8c4") for y in (-6, 7, 20)]; h.bau("Trocknungsanlage", 48, 32, 10, 7, HA, schr=("Trocknung", 8, 4, "start")); fahrz(h, -28, 14, 6, 2.6, 80, "#4f7a4a", "Schlepper"); h.ruf(56, 9, "drei Silos", "start"); h.ende(c)

# ---- Hof 18: Gänse und Enten auf der Warft
h = hof(18, "Aukoppel", 44950, 27468, 0, "Gänse und Enten in Freilandhaltung", (-80, 30))
h.land(rk(-10, -12, 10, 12), ((-34, 34), (-60, 54), (-110, 90)), garten=None)
W_ = np.array([ri(g)*A(62, 48) for g in range(0, 360, 10)]); [fl(h.l(*(W_*f)), c_, k, "#8a9a60", .8) for f, c_, k in ((1.1, "#aebf80", "Böschung der Warft"), (1, HOFG, "Warft, aufgeschüttet, 124 x 96 m"))]; sam([h.l(ri(g)*A(62, 48), ri(g)*A(68, 53)) for g in range(0, 360, 6)], 'fill="none" stroke="#7f8f58" stroke-width=".6"', "Böschungsschraffen", False); zug(h.zuf[:max(3, len(h.zuf)//2)], "#efe3b8", 4.4, "Auffahrt")
h.flaeche(rk(-38, -4, 14, 32), SCHO, "Hofplatz"); c = h.bau("Wohnhaus von 1889", -22, -16, 19, 10, WO, nr="1", oef="Hof Aukoppel, Wohnhaus", schr=("Wohnhaus", 0, -8)); [h.bau(f"offener Stall {i+1} mit Stroheinstreu", 30, -18+18*i, 32, 10, HO, offen=True, schr=("offene Ställe", 0, -8) if i == 0 else None) for i in range(2)]; h.bau("Schlachtraum mit Kühlzelle", -34, 12, 11, 8, NEU, 90, schr=("Schlachtraum", -2, 12)); h.bau("Scheune für Futter und Gerät", 24, 26, 24, 11, HO, schr=("Scheune", 0, 12))
tiere(h, rk(-180, -150, 120, -80), 260, "#f4f1ea", .7, "Gänse und Enten"); h.ruf(-30, -72, "Gänse und Enten"); h.ende(c)

# ---- Hof 19: Reet
h = hof(19, "Rohrkamp", 48432, 28616, 0, "Reetschnitt", (-90, -40))
h.land(rk(-34, -10, 30, 14), ((-34, 0), (-70, -14), (-140, -80)), garten=rk(-52, -56, 56, 44))
h.flaeche(rk(-38, -12, 44, 16), SCHO, "Hofplatz, geschottert"); c = h.bau("Wohnhaus von 1811, Reetdach", -26, -22, 22, 11, REET, nr="1", oef="Hof Rohrkamp, Wohnhaus", schr=("Wohnhaus", 0, -9), reet=True); [h.bau(f"offener Schuppen {i+1} für die Bunde", 20, -44+20*i, 42, 9, HO, offen=True, schr=("Trockenschuppen", 0, 2.5) ) for i in range(2)]; h.bau("Maschinenschuppen mit Schilfmäher", -18, 26, 20, 10, HO, schr=("Maschinenschuppen", -6, 12)); fahrz(h, 18, 6, 11, 2.5, 5, "#6a6258", "Tieflader"); h.ruf(18, 14, "Tieflader")
w("<!-- Reetbunde zum Trocknen -->"); [kreis(h.l((2+2.6*(i % 14), 24+3*(i//14))), 1.1, "#d6bf80", "", f' stroke="{KON}" stroke-width=".15"') for i in range(42)]; h.H.append(h.l(*rk(0, 22, 38, 32))); h.ruf(24, 38, "Reetbunde"); h.ende(c)

# ---- Hof 20: Milchvieh
h = hof(20, "Sietwisch", 40746, 20194, -3, "Milchvieh, 140 Kühe", (-40, -40))
h.land(rk(-50, -30, -38, 30), ((-52, -34), (-70, -34), (-84, -33)), garten=rk(-66, -84, 58, 66))
h.flaeche(rk(-54, -44, -2, 54), PFL, "Hofplatz"); h.flaeche(rk(-2, -30, 46, 52), SCHO, "Fahrfläche an den Silos", None); c = h.bau("Wohnhaus von 1936", -36, -58, 20, 11, WO, nr="1", oef="Hof Sietwisch, Wohnhaus", schr=("Wohnhaus", 0, -9)); h.bau("Altenteil", -6, -58, 12, 9, WO, nr="2", oef="Altenteil Sietwisch", schr=("Altenteil", 0, -8))
h.bau("Boxenlaufstall von 1998", -20, -8, 54, 26, HA, 90, schr=("Boxenlaufstall", 0, 2)); h.bau("Anbau von 2015 mit Melkstand", -20, 32.2, 26, 26, NEU, 90, schr=("Anbau mit", 0, 0)); h.ruf(-20, 40, "Melkstand"); h.bau("Milchtank, eigener Anbau", -37, 34, 8, 7, NEU, 90, schr=("Milchtank", -3, 11)); weg_(h, ((-42, 34), (-70, 34), (-101, 34)), "eigene Zufahrt für den Tankwagen", 4)
for i in range(2): h.bau(f"Fahrsilo {i+1}", 14+15*i, 6, 40, 10, BET, 90, schr=("Fahrsilos", 7, 28) if i == 0 else None)
q = h.rund(12, -30, 4, "#8fa5ad", "Hochsilo"); h.schrift.append((q+A(8, 2), "Hochsilo", "start")); q = h.rund(20, 46, 9, "#8a8270", "Grube", "#6a5f48"); h.schrift.append((q+A(12, 2), "Grube", "start")); fahrz(h, -61, -29, 1.6, 1.2, 0, "#d2b45a", "Milchautomat am Hoftor"); h.ruf(-64, -23, "Milchautomat", "end"); h.ende(c)

# ============================================================ Register ============================================================
OH = "Höfe"; ru_ = lambda p: [[round(float(a)), round(float(b))] for a, b in p]; S_ALT = {s.split(" (")[0] for s in K.reg["strassen"]}
def vor(h, c, z):                                                # Punkt vor der Hauswand, von der Hausmitte c Richtung z
    u = (z-c)/np.hypot(*(z-c)); return next(c+u*t for t in np.arange(4, 60, 1) if not any(innen(c+u*t, p) or abst(c+u*t, np.vstack([p, p[:1]])) < 5.5 for p in h.H))
for h in sorted(HOEFE, key=lambda h: h.nr):
    V = [ru_(np.vstack([vor(h, h.haus1, h.platz.mean(0))[None], h.zuf]))]
    for n, c, na, u, b in h.adr[1:]:
        W_ = [p for p in h.weg if h.nr == 10 and np.hypot(*(p[-1]-c)) < 20]; V.append(ru_(W_[0] if W_ else np.array([vor(h, h.haus1, h.platz.mean(0)), vor(h, c, h.platz.mean(0))])))
    if h.nr == 10: V.append(ru_(np.array([h.zuf[0], h.weg[0][0]])))                  # Sandwege beginnen am Hofplatz
    K.reg["strassen"][h.name] = dict(ort=OH, quelle="skript", art=f"Hof {h.nr}, Hofzufahrt", breite=4.4, verlauf=V)
    K.reg["hausnummern"] += [[round(float(c[0])), round(float(c[1])), n, h.name] for n, c, *_ in h.adr]
    K.reg["oeffentlich"] += [dict(name=na, nummer="", adresse=f"{h.name} {n}", x=round(float(c[0])), y=round(float(c[1])), ort=OH) for na, n, c in h.oef]
    K.reg["beschriftungen"].append([round(float(h.haus1[0])), round(float(h.haus1[1])), "Hof "+h.name])
for n_, x in [(h.datei, h.svg) for h in HOEFE]+[("Strassenregister.json", json.dumps(K.reg, ensure_ascii=False)), ("Haltestellen.json", json.dumps(K.hal, ensure_ascii=False, indent=1))]:
    open(os.path.join(K.ZIEL if n_.endswith(".svg") else K.WERK, n_), "w", encoding="utf-8").write(x+"\n")
if __name__ == "__main__":
    from Gesamtkarte_Skript import stoss
    print("Höfe", len(HOEFE), "Adressen", sum(len(h.adr) for h in HOEFE), "Einträge", sum(len(h.oef) for h in HOEFE), "doppelte Namen", [h.name for h in HOEFE if h.name in S_ALT])
    for h in HOEFE:
        zu = [i for i, p in enumerate(h.H) if min(abst(q, z) for q in p for z in h.gel["weg"]) < 8]
        print(h.nr, h.name, "Zufahrt", round(lang(h.zuf)), "m", "| nah an Landstraße:", len(zu))
