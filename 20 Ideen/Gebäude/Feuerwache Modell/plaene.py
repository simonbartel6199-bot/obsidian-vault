"""Zeichnet Lageplan, Grundrisse und Schnitte als SVG. Grundrisse und Schnitte sind aus dem 3D-Modell geschnitten, deshalb stimmen sie mit ihm überein."""
import math

import raeume as r
from bauteile import KNOTEN, MODULE, NETZE

DUNKEL, PAPIER, ROT = "#2b2724", "#f7f3ea", "#b3261e"
BODEN = dict(parkett="#ecdcc0", fliesen="#dbe7ea", stein_boden="#e9e4da", hallenboden="#e3e4e6", gummi="#cfd3d6")


def n(v): return f"{v:.2f}".rstrip("0").rstrip(".") if abs(v) > .004 else "0"
def rechteck(x0, x1, y0, y1, f, mehr=""): return f'<rect x="{n(x0)}" y="{n(y0)}" width="{n(x1 - x0)}" height="{n(y1 - y0)}" fill="{f}"{mehr}/>'
def linie(punkte, farbe, b, mehr=""): return f'<polyline points="{" ".join(f"{n(x)},{n(y)}" for x, y in punkte)}" fill="none" stroke="{farbe}" stroke-width="{b}"{mehr}/>'
def text(x, y, t, g=1.0, farbe=DUNKEL, anker="middle", fett=False, dreh=0, hof=False):
    m = f' transform="rotate({dreh} {n(x)} {n(y)})"' if dreh else ""
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{n(g)}" text-anchor="{anker}" fill="{farbe}"{" font-weight=\"700\"" if fett else ""}{f" stroke=\"#fff\" stroke-width=\"{n(g * .28)}\" stroke-linejoin=\"round\" paint-order=\"stroke\"" if hof else ""}{m}>{t}</text>'


def mass(x0, y0, x1, y1, t, g=1.0, seite=-1):
    """Maßlinie mit Querstrichen."""
    w = math.atan2(y1 - y0, x1 - x0); c, s = math.cos(w), math.sin(w); q = g * .5
    return linie([(x0, y0), (x1, y1)], "#5d554c", n(g * .07)) + "".join(linie([(x - s * q - c * q * .5, y + c * q - s * q * .5), (x + s * q + c * q * .5, y - c * q + s * q * .5)], "#5d554c", n(g * .09)) for x, y in ((x0, y0), (x1, y1))) + text((x0 + x1) / 2 - abs(s) * q * .8, (y0 + y1) / 2 - c * q * .8 if abs(c) > .5 else (y0 + y1) / 2, t, g, "#5d554c", dreh=0 if abs(c) > .5 else -90)


def blatt(x0, y0, b, h, titel, teile):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{n(x0)} {n(y0)} {n(b)} {n(h)}" font-family="Helvetica,Arial,sans-serif">\n<title>{titel}, 1 Einheit = 1 m</title>\n' + rechteck(x0, x0 + b, y0, y0 + h, PAPIER) + "\n" + "\n".join(teile) + "\n</svg>\n"


# ---------------------------------------------------------------- Schnitt durch das Modell
def schneide(p, d, hoehe, ebene):
    """Schneidet ein Netz; jeder geschlossene Körper gibt einen geschlossenen Umriss."""
    nach, ort = {}, {}
    for t in d:
        v = [hoehe(p[i]) for i in t]; o = [q >= 0 for q in v]
        if o[0] == o[1] == o[2]: continue
        a = b = None
        for i in range(3):
            j = (i + 1) % 3
            if o[i] != o[j]:
                k = (t[i], t[j]) if t[i] < t[j] else (t[j], t[i])
                if k not in ort: f = v[i] / (v[i] - v[j]); ort[k] = ebene([x + (y - x) * f for x, y in zip(p[t[i]], p[t[j]])])
                if o[i]: a = k
                else: b = k
        nach[a] = b
    wege = []
    while nach:
        s, k = nach.popitem(); w = [ort[s]]
        while k is not None and k != s: w.append(ort[k]); k = nach.pop(k, None)
        w = [q for i, q in enumerate(w) if math.dist(q, w[i - 1]) > .004]
        w = [q for i, q in enumerate(w) if abs((q[0] - w[i - 1][0]) * (w[(i + 1) % len(w)][1] - q[1]) - (q[1] - w[i - 1][1]) * (w[(i + 1) % len(w)][0] - q[0])) > 1e-5]
        if len(w) > 2: wege.append("M" + "L".join(f"{n(x)} {n(y)}" for x, y in w) + "Z")
    return wege


def pfad(wege, f): return f'<path d="{"".join(wege)}" fill="{f}"/>' if wege else ""


def knoten(g=None, name=None):
    for q in KNOTEN:
        if (g is None or q[0] in g) and (name is None or name(q[1])): yield q


def drehen(p, k): p = [tuple(c * k[6] for c in q) for q in p] if k[6] != 1 else p; w = math.radians(k[5]); c, s = math.cos(w), math.sin(w); return [(k[2] + x * c + z * s, k[3] + y, k[4] - x * s + z * c) for x, y, z in p]


def schnittbild(gruppen, hoehe, ebene, farbe, nah=lambda k: True, ohne=lambda g, f: False):
    """{Farbe: Pfade} aller Netze und Bauteile der Gruppen."""
    aus = {}
    for (g, f), (p, d) in NETZE.items():
        if g in gruppen and not ohne(g, f): aus.setdefault(farbe(g, f), []).extend(schneide(p, d, hoehe, ebene))
    for k in knoten(gruppen):
        if nah(k):
            for f, (p, d) in MODULE[k[1]].items():
                if not ohne(k[0], f): aus.setdefault(farbe(k[0], f), []).extend(schneide(drehen(p, k), d, hoehe, ebene))
    return aus


def kiste(name):
    p = [q for t, _ in MODULE[name].values() for q in t]; return [(min(q[i] for q in p), max(q[i] for q in p)) for i in range(3)]


def stellung(k, f, rand, mehr=""):
    """Bauteil von oben als Kasten."""
    a, _, b = kiste(k[1]); e = [(q[0], q[2]) for q in drehen([(a[0], 0, b[0]), (a[1], 0, b[0]), (a[1], 0, b[1]), (a[0], 0, b[1])], k)]
    return f'<polygon points="{" ".join(f"{n(x)},{n(y)}" for x, y in e)}" fill="{f}" stroke="{rand}" stroke-width=".05"{mehr}/>'


def fahrzeug(k, dicht=""):
    """Fahrzeug oder Behälter in seinen Maßen; Drehleitern mit Leiter, Wechsellader mit offenem Rahmen."""
    l, b = (r.TYP.get(k[1]) or r.ABROLL[k[1]])[:2]; w = math.radians(k[5]); c, s = math.cos(w), math.sin(w); o = lambda u, d: (k[2] + u * c + d * s, k[4] - u * s + d * c); e = lambda *q: " ".join(f"{n(x)},{n(y)}" for x, y in (o(*p) for p in q)); auto = k[1] in r.TYP
    viereck = lambda u, v, d0, d1, f, m="": f'<polygon points="{e((-u, d0), (v, d0), (v, d1), (-u, d1))}" fill="{f}"{m}/>'
    aus = viereck(b / 2, b / 2, -l / 2, l / 2, "#e8b9b2" if auto else "#d9c48f", f' stroke="{ROT if auto else "#7c6420"}" stroke-width=".09"{dicht}')
    if k[1].startswith("WLF"): aus += viereck(b / 2 - .2, b / 2 - .2, -l / 2 + .2, l / 2 - 3.6, "#f6efe6") + viereck(.5, .5, -l / 2 + .2, l / 2 - 3.6, "#b9a9a0")
    if k[1].startswith("DLK"): aus += "".join(linie([o(u, -l / 2 + .3), o(u, l / 2 - 1.1)], "#8d5a52", ".07") for u in (-.95, .95)) + "".join(linie([o(-.95, d), o(.95, d)], "#8d5a52", ".05") for d in (-l / 2 + .5 + .6 * i for i in range(int((l - 1.7) / .6) + 1)))
    if auto and k[1] != "FwA-Notstrom": aus += viereck(b / 2 - .2, b / 2 - .2, l / 2 - .8, l / 2 - .25, "#50606b")
    return aus


def fahrzeugnamen(g=.95, draussen=True):
    """Namen auf den Fahrzeugen und Behältern, quer zur Halle."""
    q = lambda t, l: min(g, l * .93 / (len(t) * .56)); aus = []
    for x, t in zip(r.HAUPT_TORE, r.VORN): aus.append(text(x + .35, -1.2 - r.TYP[t][0] / 2, t, q(t, r.TYP[t][0]), dreh=-90, fett=True, hof=True))
    for i, x in enumerate(r.HINTEN_TORE): aus += [text(x + .35, z - r.TYP[t][0] / 2, t, q(t, r.TYP[t][0]), dreh=-90, fett=True, hof=True) for t, z in ((r.HINTEN_VORN[i], -67.2), (r.HINTEN_REIHE2[i], -80.2))]
    aus += [text(x + .3, z, t, min(.8, q(t, r.TYP[t][0])), dreh=-90, fett=True, hof=True) for t, x, z in r.draussen()]
    return aus + [text(-58.35, z + .3, t, .85, fett=True, hof=True) for z, t in zip(r.AB_TORE, r.ABROLL)]


# ---------------------------------------------------------------- Grundrisse
def beschriftung(q):
    b, t = q["x1"] - q["x0"], q["z1"] - q["z0"]; x, z = (q["x0"] + q["x1"]) / 2, (q["z0"] + q["z1"]) / 2 + {"Fahrzeugwerkstatt": 2.85, "Waschhalle": 2.6, "Schlauchturm": 0}.get(q["name"], 0); quer = t > b * 1.35 and b < 3.2; lang, kurz = (t, b) if quer else (b, t); worte, z_ = q["name"].replace("waschen und trocknen", "waschen, trocknen").split(" "), []
    for g in (1.1, .95, .8, .68, .58, .5, .44, .38):
        z_ = [""]
        for w in worte: z_ = z_[:-1] + [(z_[-1] + " " + w).strip()] if not z_[-1] or len(z_[-1] + " " + w) * g * .54 < lang - .5 else z_ + [w]
        if max(map(len, z_)) * g * .54 < lang - .4 and (len(z_) + 1) * g * 1.15 < kurz - .3: break
    z_ = [(w, g) for w in z_] + [(f"{r.flaeche(q):.0f} m²", g * .85)]; h = len(z_) * g * 1.12
    return "".join(text(x if not quer else x - h / 2 + g * .85 + i * g * 1.12, z if quer else z - h / 2 + g * .85 + i * g * 1.12, w, gg, dreh=-90 if quer else 0, hof=True, fett=i < len(z_) - 1) for i, (w, gg) in enumerate(z_))


def stellplaetze():
    """Linien des Alarmparkplatzes, der vorderen Reihe und des barrierefreien Stellplatzes."""
    a, b, c, d = r.ALARMPLATZ; n_ = round((d - c) / 2.5); aus = [linie([(x, c + i * 2.5), (x + 5.5, c + i * 2.5)], "#fff", ".14") for x in (a, b - 5.5) for i in range(n_ + 1)]; a, b, c, d = r.ALARM_VORN; aus += [linie([(a + i * 2.5, c), (a + i * 2.5, d)], "#fff", ".14") for i in range(round((b - a) / 2.5) + 1)]
    a, b, c, d = r.BARRIEREFREI; return aus + [rechteck(a, b, c, d, "#4a6f9c", ' stroke="#fff" stroke-width=".14"'), text((a + b) / 2, (c + d) / 2 + .4, "barrierefrei", .55, "#fff")]


def turm_grundriss():
    """Übungsturm auf Höhe der ersten Ebene: Podest links, Treppe rechts."""
    x0, x1, z0, z1 = r.UETURM; return rechteck(x0 - 3.2, x0, z0 - .8, z1 + .8, "#c08a72") + rechteck(x0, 37.3, z1, z1 + 2.2, "#c08a72") + rechteck(x0, x1, z0, z1, DUNKEL) + rechteck(x0 + .4, x1 - .4, z0 + .4, z1 - .4, "#f5f1e8") + "".join(linie([(37.45, z0 + 1.9 + i * .29), (39.98, z0 + 1.9 + i * .29)], "#8d8171", ".06") for i in range(10)) + linie([(38.72, z0 + 1.9), (38.72, z0 + 4.5)], "#8d8171", ".1") + text(35.35, -44.8, "Übungs-", .8, fett=True) + text(35.35, -43.9, "turm", .8, fett=True)


def grundriss(g, titel, feld):
    y = (1.6, 8.15)[g]; aus = []; x0, y0, b, h = feld
    if not g:
        aus += [rechteck(x0, x0 + b, 17.5, 24, "#8b8d90"), rechteck(x0, x0 + b, 14, 17.5, "#d8d2c6"), rechteck(r.GRUND[0], r.RECHTS[1], r.HINTEN[2] - 3, 0, "#efece5"), rechteck(r.GRUND[0], r.GRUND[1], 0, 14, "#e4dccb"), rechteck(75.3, r.GRUND[1], r.ALARMPLATZ[2] - 1.5, 14, "#c9cccd"), text(0, 21.5, "Straße", 2, "#fff")]
        a, c, d, e = r.UEBUNG; aus.append(rechteck(a, c, d, e, "#dfe3e4", ' stroke="#b08a1c" stroke-width=".18"') + text((a + c) / 2, (d + e) / 2, "Übungshof", 2, fett=True) + text((a + c) / 2, (d + e) / 2 + 2, f"Übungsfeld {c - a:.0f} × {e - d:.0f} m", 1.2)); b_, m_, k_, i_ = r.BRAND, r.MUELL, r.TANKDACH, r.TANKINSEL; aus += [rechteck(*b_, "#c98d78", ' stroke="#5d2416" stroke-width=".15"'), text((b_[0] + b_[1]) / 2, -50, "Brandcontainer", 1.1, fett=True, hof=True), rechteck(*k_, "#d5e4dc", ' stroke="#3d6a57" stroke-width=".15" stroke-dasharray=".8 .5"'), rechteck(*i_, "#b9bcbb"), text(40, -65.2, "Tankstelle", 1.3, fett=True, hof=True), linie([(m_[0], m_[2]), (m_[1], m_[2]), (m_[1], m_[3]), (m_[0], m_[3])], "#7a4a3a", ".35"), text(67, -69.7, "Müllplatz", 1.2, fett=True, hof=True), text(-61.5, -70.6, "Zweite Ausfahrt", 1.1, fett=True, hof=True)]
        aus += stellplaetze() + [turm_grundriss(), text(84, -25, "Alarmparkplatz", 2, fett=True, hof=True, dreh=-90), text(86, -25, "54 Stellplätze, dazu 9 vorn", 1.2, hof=True, dreh=-90)]
    aus += [rechteck(q["x0"], q["x1"], q["z0"], q["z1"], BODEN[q["boden"]]) for q in r.R if q["g"] == g]
    if not g:
        for x in r.HAUPT_TORE: aus.append(rechteck(x - 2.25, x + 2.25, -13.05, -.55, "none", ' stroke="#8f9499" stroke-width=".07"'))
        for x in r.HINTEN_TORE: aus += [rechteck(x - 2.25, x + 2.25, -66.5 - 12.5 * (i + 1) - i * .5, -66.5 - 12.5 * i - i * .5, "none", ' stroke="#8f9499" stroke-width=".07"') for i in (0, 1)]
    boden = lambda k: (k[3] >= 5) == bool(g) and k[3] < 11
    innen = lambda x, z: any(q["g"] == g and q["x0"] <= x <= q["x1"] and q["z0"] <= z <= q["z1"] for q in r.R)
    aus += [stellung(k, "#fffdf8", "#8d8171") for k in knoten(("Innen",)) if boden(k) and innen(k[2], k[4]) and not k[1].startswith("Mensch") and kiste(k[1])[1][0] + k[3] < y and kiste(k[1])[0][1] - kiste(k[1])[0][0] < 14]
    if not g: aus += [fahrzeug(k) for k in knoten(("Fahrzeuge",))]
    bild = schnittbild(("Bau", "Innen"), lambda p: p[1] - y, lambda p: (p[0], p[2]), lambda g_, f: "#7fa6b8" if f.startswith("glas") or f == "scheibe" else "#6b4a34" if f.startswith("holz") else DUNKEL, lambda k: k[0] == "Bau" and k[3] < y + 1, lambda g_, f: g_ == "Innen" and f not in ("innenwand", "putz"))
    def drin(w): z = [tuple(map(float, q.split())) for q in w[1:-1].split("L")]; return (not r.UETURM[0] - 1.3 < min(x for x, _ in z) < r.UETURM[1] + .3 or max(y for _, y in z) > -38 or min(y for _, y in z) < -52) if not g else ((min(x for x, _ in z) < 58 or max(y for _, y in z) - min(y for _, y in z) > 1) and min(x for x, _ in z) < 59.1 and max(x for x, _ in z) > -42 and max(y for _, y in z) > -20.5)
    aus += [pfad([w for w in bild.get(f, []) if drin(w)], f) for f in ("#7fa6b8", "#6b4a34", DUNKEL)]
    for q in r.R:
        if q["g"] == g and q["name"].startswith("Treppe"):
            a, c, d, e = q["x0"], q["x1"], q["z0"], q["z1"]; aus += [linie([(a + 1.2 + i * .31, d + .1), (a + 1.2 + i * .31, e - .1)], "#8d8171", ".05") for i in range(13) if a + 1.2 + i * .31 < c - .9]
    for x, z in r.STANGEN: aus.append(f'<circle cx="{n(x)}" cy="{n(z)}" r=".5" fill="none" stroke="{ROT}" stroke-width=".1"/><circle cx="{n(x)}" cy="{n(z)}" r=".12" fill="{ROT}"/>' + ("" if g else text(x, z + 1.35, "Rutschstange", .55, ROT)))
    for q in r.R:
        if q["g"] != g: continue
        if q["name"] == "Fahrzeughalle": aus.append(text(0, -17.35, f"Fahrzeughalle, {r.flaeche(q):.0f} m²", 1.15, fett=True, hof=True))
        elif q["name"] == "Fahrzeughalle hinten": aus.append(text(0, -93.1, f"Hintere Halle, 20 Stellplätze, {r.flaeche(q):.0f} m²", 1.15, fett=True, hof=True))
        elif q["name"] == "Abrollbehälter": aus.append(text(-52.2, -66.9, f"Abrollbehälter, {r.flaeche(q):.0f} m²", 1.15, fett=True, hof=True, anker="end"))
        else: aus.append(beschriftung(q))
    if not g:
        aus += fahrzeugnamen() + [text(x, 1.6, str(1 + i), 1.2, fett=True) for i, x in enumerate(r.HAUPT_TORE)] + [text(x, -64.2, str(21 + i), 1.2, fett=True) for i, x in enumerate(r.HINTEN_TORE)]
        aus += [linie([(a + i * 2.5, z), (a + i * 2.5, z + 5.5)], "#8f9499", ".1") for a, k, z, _ in r.PKW_LINKS for i in range(k + 1)] + [text(-42.2, -73.9, f"Unterstand, {(r.UNTERSTAND[1] - r.UNTERSTAND[0] - .9) * (r.UNTERSTAND[3] - r.UNTERSTAND[2] - .9):.0f} m²", 1.15, fett=True, hof=True)]
        aus += [mass(r.LINKS[0], 29.6, r.RECHTS[1], 29.6, f"{r.RECHTS[1] - r.LINKS[0]:.0f} m", 1.5), mass(r.HAUPT[0], 26.6, r.HAUPT[1], 26.6, "Haupthaus 82 m", 1.3), mass(97, r.HAUPT[2], 97, 0, "19,2 m", 1.3), mass(97, r.HINTEN[3], 97, r.HAUPT[2], "Hof 46,8 m", 1.3), mass(97, r.HINTEN[2], 97, r.HINTEN[3], "28,9 m", 1.3), mass(r.ALARM[0], 26.6, r.ALARM[1], 26.6, "9 m", 1.1), text(-47, 3, "Ausfahrt", .9) .replace('x="-47"', 'x="-49.9"'), text(-44.1, 3, "Einfahrt", .9)]
    else: aus += [mass(r.HAUPT[0], 2.6, r.HAUPT[1], 2.6, "82 m", 1.2), mass(-42.4, r.HAUPT[2], -42.4, 0, "19,2 m", 1.2), text(0, 4.6, "Straßenseite", 1.1, "#5d554c"), text(0, -20.6, "Hofseite", 1.1, "#5d554c"), text(54.5, -5, "Schlauchturm", 1, fett=True), mass(r.ALARM[0], 2.6, r.ALARM[1], 2.6, "9 m", 1)] + [text(31.05, z, n_, .5, "#fff" if n_ == "schwarz" else DUNKEL, fett=True) for n_, _, _, za, zb in r.AUFZUG for z in ((za + zb) / 2 + .2,)]
    for gg, x, z, _ in r.ALARMGEBER: gg == g and aus.append(f'<circle cx="{n(x)}" cy="{n(z)}" r=".17" fill="{ROT}"/>')
    for x, y_, z, _ in r.HALLENGEBER: g or aus.append(f'<circle cx="{n(x)}" cy="{n(z)}" r=".3" fill="{ROT}"/>')
    for gg, art, x, _, z, w, s, *_ in r.SCHIRME:
        if gg == g: l = .95 * s; aus.append(linie([(x - l, z), (x + l, z)] if w == 0 else [(x, z - l), (x, z + l)], "#1f7a3d" if art == "besetzung" else "#1d5fa8", ".26"))
    lx, ly, ls = (-64, 3.6, 1.0) if not g else (-41, 5.4, .8)
    for i, (fa, t_) in enumerate((("#1d5fa8", "Bildschirm Einsatz"), ("#1f7a3d", "Tafel Fahrzeugbesetzung"), (ROT, "Lautsprecher mit Alarmlampe"))): xl, yl = (lx, ly + 2.4 + i * 1.9) if not g else (lx + i * 12 + (i == 2) * 2, ly); aus.append((linie([(xl, yl - .3), (xl + 1.4, yl - .3)], fa, ".3") if i < 2 else f'<circle cx="{n(xl + .7)}" cy="{n(yl - .3)}" r=".3" fill="{fa}"/>') + text(xl + 2, yl, t_, ls, anker="start"))
    aus.append(text(x0 + 1.5, y0 + (4 if not g else 2.6), titel, 3 if not g else 1.9, anker="start", fett=True))
    return blatt(*feld, f"Feuerwache, {titel}", aus)


# ---------------------------------------------------------------- Lageplan
SCHIEFER, KUPFER, GLAS, STEIN = "#56606e", "#6fa48d", "#c5dde6", "#e6d8ba"


def dach(q, ein=2.0, glas=True, gaub=()):
    x0, x1, z0, z1 = q; a, b, c, d = x0 + ein, x1 - ein, z0 + ein, z1 - ein
    aus = rechteck(x0 - .7, x1 + .7, z0 - .7, z1 + .7, KUPFER, ' stroke="#3d6a57" stroke-width=".12"') + rechteck(x0 + .1, x1 - .1, z0 + .1, z1 - .1, SCHIEFER) + "".join(linie(p, "#39414c", ".14") for p in (((x0, z0), (a, c)), ((x1, z0), (b, c)), ((x0, z1), (a, d)), ((x1, z1), (b, d)))) + rechteck(a, b, c, d, KUPFER, ' stroke="#3d6a57" stroke-width=".12"')
    t = min(b - a, d - c) * .33
    return aus + (rechteck(a + t, b - t, c + t, d - t, GLAS, ' stroke="#3d6a57" stroke-width=".12"') if glas else "")


def lageplan():
    import pruefung
    x0, y0, b, h = -84, -116, 190, 154; aus = [rechteck(x0, x0 + b, y0, y0 + h, "#b9cfa0"), rechteck(r.GRUND[0], 75.3, r.HINTEN[2] - 3, 0, "#dcdad5"), rechteck(66, r.GRUND[1], r.HINTEN[2] - 3, -60, "#b9cfa0"), rechteck(59, 74.5, -76, -60, "#dcdad5"), rechteck(r.SEITENSTRASSE[0] - 3, r.GRUND[0], y0, 17.5, "#d8d2c6"), rechteck(*r.SEITENSTRASSE, y0, 20, "#77797d"), rechteck(r.SEITENSTRASSE[1], r.GRUND[0] + .3, -75.5, -66.5, "#dcdad5"), rechteck(r.GRUND[0], r.GRUND[1], 0, 14, "#e2d8c4"), rechteck(75.3, r.GRUND[1], r.ALARMPLATZ[2] - 1.5, 14, "#8b8d90"), rechteck(41.3, 75.3, -.9, 1.3, "#efe9dc"), rechteck(x0, x0 + b, 14, 17.5, "#d8d2c6"), rechteck(x0, x0 + b, 17.5, 29.5, "#77797d"), rechteck(x0, x0 + b, 29.5, 34, "#d8d2c6")]
    aus += [rechteck(x0 + i * 6, x0 + i * 6 + 3, 23.4, 23.6, "#fff") for i in range(32)] + [linie([(x + s * 2.25, 1), (x + s * 2.25, 12.6)], "#fff", ".14") for x in r.HAUPT_TORE for s in (-1, 1)] + [linie([(-30, 12.8), (30, 12.8)], "#d9a514", ".3")]
    for a, k, z, _ in ((32, 12, -94.5, 0), (32, 12, -82, 180), *r.PKW_LINKS): aus += [linie([(a + i * 2.5, z), (a + i * 2.5, z + 5.5)], "#fff", ".12") for i in range(k + 1)]
    X0, X1, Z0 = r.GRUND[0] + .2, r.GRUND[1] - .2, r.HINTEN[2] - 2.8; aus += [linie([(X0, -75), (X0, Z0), (-26, Z0)], "#7a4a3a", ".45"), linie([(81, 13.6), (75.3, 13.6), (75.3, 1.6)], "#7a4a3a", ".45"), linie([(87, 13.6), (X1, 13.6)], "#7a4a3a", ".45"), linie([(X1, 13.5), (X1, Z0), (26, Z0)], "#7a4a3a", ".45")]
    a, c, d, e = r.UEBUNG; aus += [rechteck(a, c, d, e, "#c9cccd", ' stroke="#d9a514" stroke-width=".35"'), rechteck(22, 29, -50, -46, "#6fa9c4", ' stroke="#8a8a86" stroke-width=".4"')] + stellplaetze(); u = r.UETURM; aus += [rechteck(u[0] - 3.2, u[0], u[2] - .8, u[3] + .8, "#b5705a"), dach(u, 1.3, False)]
    b_, m_, k_, w_ = r.BRAND, r.MUELL, r.TANKDACH, r.UEBHAUS; aus += [rechteck(*b_, "#8a3a25"), rechteck((b_[0] + b_[1]) / 2, *b_[1:], "#a8492f", ' stroke="#5d2416" stroke-width=".15"'), linie([(m_[0], m_[2]), (m_[1], m_[2]), (m_[1], m_[3]), (m_[0], m_[3])], "#7a4a3a", ".45"), rechteck(64.6, 84.8, -76.1, -74.3, "#d8d2c6"), rechteck(83.2, 84.8, -76.1, -60, "#d8d2c6"), rechteck(*k_, KUPFER, ' stroke="#3d6a57" stroke-width=".15"')]
    aus += [f'<circle cx="{n(x)}" cy="{n(z)}" r=".45" fill="#555"/>' for x, z in r.DECKEL + r.ABSCHEIDER] + [rechteck(x - .3, x + .3, z - .3, z + .3, "#2f72b8") for x, z in r.LADESAEULEN] + [f'<circle cx="{n(x)}" cy="{n(z)}" r=".8" fill="#222"/><circle cx="{n(x)}" cy="{n(z)}" r=".42" fill="#e0281c"/>' for x, z, _ in r.AMPELN]
    # Dächer
    H = r.HAUPT; aus += [dach(r.LINKS), dach(r.RECHTS), dach(r.HINTEN), dach(r.UNTERSTAND, 1.5, False), dach(w_, 1.7, False), rechteck(r.LINKS[1], H[0], -2, -.9, STEIN, ' stroke="#8c7d5c" stroke-width=".12"')]
    aus += [dach((-30, 30, H[2], H[3]), 2.2, False), dach((H[0], -30, H[2], H[3]), 2.8, False), dach((30, H[1], H[2], H[3]), 2.8, False), dach((-10, 10, H[2], H[3] + .6), 3.0, False), dach(r.ALARM, 2.2, False)]
    for R_, s, _, k, n_, a, e, t_, _ in r.SOLARFELDER:
        l = n_ * 1.78 / 2; c = (a + e) / 2 * (-1 if s in "NO" else 1); p = 1.75 + .25; q = p + k * 1.16
        aus.append(rechteck(c - l, c + l, *((R_[3] - q, R_[3] - p) if s == "S" else (R_[2] + p, R_[2] + q)), "#16264a") if s in "SN" else rechteck(*((R_[0] + p, R_[0] + q) if s == "W" else (R_[1] - q, R_[1] - p)), c - l, c + l, "#16264a"))
    t = r.TURM; m = ((t[0] + t[1]) / 2, (t[2] + t[3]) / 2); aus += [rechteck(t[0] - .6, t[1] + .6, t[2] - .6, t[3] + .6, STEIN, ' stroke="#8c7d5c" stroke-width=".15"'), rechteck(t[0] + .8, t[1] - .8, t[2] + .8, t[3] - .8, KUPFER, ' stroke="#3d6a57" stroke-width=".12"'), f'<circle cx="{n(m[0])}" cy="{n(m[1])}" r="3" fill="#86b9a2" stroke="#3d6a57" stroke-width=".15"/><circle cx="{n(m[0])}" cy="{n(m[1])}" r=".8" fill="{STEIN}"/>']
    aus += [f'<circle cx="{n(k[2])}" cy="{n(k[4])}" r="2.1" fill="#7ba05b" stroke="#577a3c" stroke-width=".15"/>' for k in knoten(("Bäume",)) if x0 + 2 < k[2] < x0 + b - 2] + [f'<circle cx="{n(x)}" cy="{n(z)}" r=".35" fill="#333"/>' for x, z in r.LEUCHTEN]
    aus += [stellung(k, "#aab4bd", "#5f6a73") for k in knoten(("Umgebung",)) if k[1].startswith("PKW") and x0 + 3 < k[2] < x0 + b - 3]
    # Fahrwege: geprüfte Linien aus pruefung.py
    farben = (("WLF-K aus Tor 27 zur Straße", "#b3261e"), ("DLK 23/12 Scania vom Hof in Tor 9", "#1f5fa8"), ("DLK 23/12 Scania in Werkstatt bei z -48.2", "#7a3f9d"), ("WLF Bad Orb mit AB-Wasser zur Straße", "#c56a00"), ("WLF Bad Orb aus Tor 26 durch die zweite Ausfahrt", "#1b7f4b"), ("HLF 20 VARUS tanken (vordere Spur) und zurück in Tor 7", "#0f8f9a")); W = {w[0]: w for w in pruefung.loesungen([w for w in pruefung.wege() + pruefung.wege_neu() if w[0] in dict(farben)])}; leg = ("Ausrücken aus der hinteren Halle", "Einrücken ins Haupthaus von hinten", "In die Werkstatt", "Abrollbehälter abholen", "Zweite Ausfahrt", "Tanken")
    for name, f in farben:
        l = [(x, z) for x, z, _ in pruefung.weg(W[name][2], pruefung.radius(W[name][1]))]; aus.append(linie(l, "#fff", "1.1", ' stroke-opacity=".7"') + linie(l, f, ".5", ' stroke-dasharray="1.8 .9"'))
        for j in (len(l) * 2 // 5, len(l) - 2): (ax, az), (bx, bz) = l[j], l[j + 1]; w = math.degrees(math.atan2(bz - az, bx - ax)); aus.append(f'<polygon points="1.3,0 -.9,-1 -.9,1" fill="{f}" transform="translate({n(ax)} {n(az)}) rotate({n(w)})"/>')
    aus += [f'<g opacity=".86">'] + [fahrzeug(k, ' stroke-dasharray=".5 .3"' if k[4] > -66 or abs(k[2]) < 27 or k[1] in r.DRAUSSEN.values() else "") for k in knoten(("Fahrzeuge",))] + ["</g>"] + fahrzeugnamen(1.0)
    T = lambda x, z, t, u="", dreh=0, g=2.3: aus.append(text(x, z, t, g, fett=True, hof=True, dreh=dreh) + (text(x if not dreh else x + g * .95, z + g * .95 if not dreh else z, u, g * .7, hof=True, dreh=dreh) if u else ""))
    T(0, -15.6, "Haupthaus", "12 Fahrzeuge, oben Büros, Schulung und Werkstätten", g=2.0); T(0, -97.6, "Hintere Halle", "20 Fahrzeuge, je zwei hintereinander", g=1.9); T(-66.3, -34, "Halle für 10 Abrollbehälter", "vorn Heizung und Notstrom", -90, 1.7); T(66, -34, "Werkstatt, Waschhalle, Lager", "vorn die Schlauchpflege", -90, 2.0); T(5, -44.5, "Übungshof"); T(56.6, 3.4, "Schlauchturm", "42 m hoch", g=1.5); T(44.6, 3.4, "Alarmflügel", "Freiwillige", g=1.5); T(36.7, -39.3, "Übungsturm", g=1.5); T(84, -24, "Alarmparkplatz", "63 Stellplätze mit der Reihe vorn", -90, 2.0); T(-47, 3.2, "Hofeinfahrt", "links hinaus, rechts hinein", g=1.5); T(0, 8, "Vorplatz", "14 m tief", g=1.8); T(0, 27.5, "Straße", g=1.8); T(40, -62.6, "Tankstelle", g=1.6); T(79, -83, "Übungshaus", "Atemschutz", g=1.8); T(14.3, -53.4, "Brandcontainer", g=1.3); T(67, -69.7, "Müllplatz", g=1.3); T(-57, -70.6, "Zweite Ausfahrt", g=1.5); T(-73.5, -34, "Seitenstraße", "", -90, 1.8); T(-42.2, -73.2, "Unterstand", g=1.5); T(-47, -93.4, "Parkplätze", g=1.6); T(47, -79, "Parkplätze", g=1.6)
    aus += [mass(r.LINKS[0], -103.5, r.RECHTS[1], -103.5, "138 m", 1.8), mass(r.GRUND[0], -107.5, r.GRUND[1], -107.5, "Grundstück 159,5 m", 1.8), mass(99, 0, 99, r.HAUPT[2], "19,2 m", 1.6), mass(99, r.HAUPT[2], 99, r.HINTEN[3], "46,8 m", 1.6), mass(99, r.HINTEN[3], 99, r.HINTEN[2], "28,9 m", 1.6)]
    aus.append(text(-64, y0 + 4, "Feuerwache, Lageplan", 3.4, anker="start", fett=True))
    for i, ((_, f), t) in enumerate(zip(farben, leg)): y = 36 - 0; x = x0 + 2 + i % 6 * 31.5; aus.append(linie([(x, y - .55), (x + 5, y - .55)], f, ".6", ' stroke-dasharray="1.8 .9"') + text(x + 6, y, t, 1.45, anker="start"))
    aus.append(linie([(95, -105), (105, -105)], DUNKEL, ".3") + "".join(linie([(x, -105.6), (x, -104.4)], DUNKEL, ".3") for x in (95, 100, 105)) + text(100, -106.4, "10 m", 1.6))
    return blatt(x0, y0, b, h, "Feuerwache, Lageplan", aus)


# ---------------------------------------------------------------- Schnitte
def schnitt():
    farbe = lambda g, f: ROT if g == "Fahrzeuge" else "#7fa6b8" if f.startswith("glas") else "#5f9c84" if f.startswith("kupfer") else "#56606e" if f == "schiefer" else "#c9a878" if f.startswith("holz") or f in ("parkett", "sofa") else "#d8cfa8" if f == "schlauch" else "#a0553f" if f.startswith("backstein") else DUNKEL
    def eins(x, dx, von, bis, gr, nur=None):
        b = schnittbild(gr, lambda p: p[0] - x, lambda p: (p[2] + dx, -p[1]), farbe, lambda k: abs(k[2] - x) < 14 and von - 8 < k[4] < bis + 8, lambda g, f: f == "licht" or (nur and f != nur)); return [pfad(w, f).replace("/>", ' stroke="#a8934e" stroke-width=".09"/>' if f == "#d8cfa8" else "/>") for f, w in sorted(b.items(), key=lambda q: q[0] == DUNKEL)]
    G = ("Bau", "Dach", "Innen", "Fahrzeuge"); dx = 58; x0, y0, b, h = -103, -49, 205, 60
    aus = [rechteck(x0, x0 + b, 0, 2.2, "#cdbfa6"), rechteck(-98, 14, -.02, .15, "#77797d"), rechteck(44, 66, -.02, .15, "#77797d"), rechteck(80, 100, -.02, .15, "#77797d")] + eins(7.6, 0, -100, 5, G) + eins(53.3, dx, -9.5, -.7, ("Innen",), "stahl_grau") + eins(55.8, dx, -12, 2, ("Bau", "Dach", "Innen")) + eins(38.1, 135.5, -49.5, -40, ("Bau", "Dach", "Innen"))
    t = lambda x, y, s, g=1.25, **k: aus.append(text(x, -y, s, g, hof=True, **k))
    t(-9.6, 24.2, "Haupthaus", 1.9, fett=True); t(-80.5, 16.6, "Hintere Halle", 1.9, fett=True); t(-42.6, 4.2, "Übungshof", 1.9, fett=True); t(-42.6, 2.3, "46,8 m zwischen den Häusern"); t(7, 1.2, "Vorplatz"); t(-95.5, 45.2, "Schnitt durch Haupthaus, Hof und hintere Halle", 2.4, fett=True, anker="start"); t(-95.5, 42.6, "Blick nach rechts, die Straße liegt rechts. Maße in Metern.", 1.5, anker="start"); t(dx - 5, 46.2, "Schlauchturm", 1.9, fett=True); t(90.5, 33, "Übungsturm", 1.9, fett=True)
    aus += [mass(82, 0, 82, -7, "7 m", 1.1), mass(79.6, 0, 79.6, -12, "12 m", 1.1), mass(98.6, 0, 98.6, -22.6, "22,6 m", 1.1), mass(-22.4, 0, -22.4, -r.EG, "6,6", 1.2), mass(-22.4, -r.EG, -22.4, -r.TRAUFE, "5,8", 1.2), mass(-98, 0, -98, -r.HALLE_H, "7,4", 1.2), mass(dx - 12.5, -3.6, dx - 12.5, -23.6, "20 m Schlauch", 1.2), mass(dx + 4, 0, dx + 4, -42, "42 m bis zur Spitze", 1.2), mass(-19.2, 3.6, 0, 3.6, "19,2", 1.2), mass(-66, 3.6, -19.2, 3.6, "46,8", 1.2), mass(-94.9, 3.6, -66, 3.6, "28,9", 1.2), mass(dx - 9.6, 3.6, dx - .6, 3.6, "9", 1.2)]
    for i, (f, s) in enumerate(((DUNKEL, "Mauerwerk, Decken"), ("#56606e", "Schiefer"), ("#5f9c84", "Kupfer"), ("#7fa6b8", "Glas"), (ROT, "Fahrzeuge"))): aus.append(rechteck(-95.5 + i * 24, -93.5 + i * 24, 6.6, 8.2, f) + text(-92.8 + i * 24, 7.9, s, 1.4, anker="start"))
    return blatt(x0, y0, b, h, "Feuerwache, Schnitte", aus)


def schreiben(ordner):
    for name, s in (("Lageplan", lageplan()), ("Grundriss Erdgeschoss", grundriss(0, "Erdgeschoss", (-68, -101, 170, 132))), ("Grundriss Obergeschoss", grundriss(1, "Obergeschoss des Haupthauses", (-46, -25.5, 107, 32.5))), ("Schnitte", schnitt())):
        (ordner / f"Feuerwache {name}.svg").write_text(s, encoding="utf-8"); print(f"Feuerwache {name}.svg: {len(s) / 1e3:.0f} kB")
