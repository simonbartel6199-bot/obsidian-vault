"""Grundrisse und Schnitte als SVG, aus dem 3D-Modell geschnitten: dunkel ist, was der Schnitt trifft, farbig, was darunter oder dahinter liegt."""
import numpy as np, shapely
from shapely import Polygon, box
from shapely.ops import polygonize, unary_union
from bauteile import HIER, KOERPER
from innen import M, OG, WARTE, SAAL, SCHILDER

DUNKEL, EIGEN = "#2b2724", ("maschine", "kalt", "warm", "wasser_kalt", "fern_", "kessel", "filter", "elektro", "schrank", "eisen", "messing", "holz", "edelstahl", "stahl", "kiste", "hackschnitzel", "trafo", "rauchrohr", "dampf", "kran", "isolator", "polster", "schirm", "wt_blau", "lkw", "aufleger", "leuchte")
rund = lambda v: f"{v:.2f}".rstrip("0").rstrip(".").replace("-0", "-0") or "0"


def text(x, y, t, g=1.5, a="middle", fett=False, farbe=DUNKEL, d=0): return f'<text x="{rund(x)}" y="{rund(y)}" font-size="{g}" text-anchor="{a}" fill="{farbe}"{" font-weight=\"700\"" if fett else ""} stroke="#fff" stroke-width="{g * .28:.2f}" stroke-linejoin="round" paint-order="stroke"{f" transform=\"rotate({d} {rund(x)} {rund(y)})\"" if d else ""}>{t}</text>'
def mass(a, e, y, t): return f'<path d="M{rund(a)} {rund(y)}H{rund(e)}M{rund(a)} {rund(y - .8)}v1.6M{rund(e)} {rund(y - .8)}v1.6" stroke="#5d554c" stroke-width=".14" fill="none"/>' + text((a + e) / 2, y - .6, t)
def hoehe(x, z, t, j=1): return f'<path d="M{rund(x)} {rund(-z)}h{2.5 * j}" stroke="#5d554c" stroke-width=".14"/>' + text(x + 3 * j, -z + .5, t, 1.5, "start" if j > 0 else "end")


def pfad(g):
    aus = []
    for p in (g.geoms if hasattr(g, "geoms") else [g]):
        if isinstance(p, Polygon) and p.area > .004:
            for r in (p.exterior, *p.interiors): aus.append("M" + "L".join(f"{rund(x)} {rund(y)}" for x, y in np.round(r.coords[:-1], 2)) + "Z")
    return "".join(aus)


def schnittflaeche(P, T, h):
    """Umriss eines geschlossenen Körpers in der Ebene h = 0; h: Abstand der Ecken, die ersten zwei Spalten von P sind die Bildachsen."""
    d = h[T]; o = d >= 0; treffer = o.any(1) & ~o.all(1)
    if not treffer.any(): return None
    L = []
    for t, q in zip(T[treffer], d[treffer]):
        p = [tuple((P[t[i], :2] + (P[t[j], :2] - P[t[i], :2]) * q[i] / (q[i] - q[j])).round(4)) for i, j in ((0, 1), (1, 2), (2, 0)) if (q[i] >= 0) != (q[j] >= 0)]
        if len(p) == 2 and p[0] != p[1]: L.append(p)
    if not L: return None
    S = np.array(L); a, e = S[:, 0], S[:, 1]
    def drin(q): y = (a[:, 1] > q.y) != (e[:, 1] > q.y); i, j = a[y], e[y]; return (i[:, 0] + (j[:, 0] - i[:, 0]) * (q.y - i[:, 1]) / (j[:, 1] - i[:, 1]) > q.x).sum() % 2 == 1      # Löcher bleiben frei
    f = [q for q in polygonize(unary_union([shapely.LineString(p) for p in L])) if drin(q.representative_point())]; return unary_union(f) if f else None


def bild(farben, achsen, tiefe, ort, sg, weite, gruppen_weg, feld):
    """achsen: (Index, Vorzeichen) für rechts und unten; gezeigt wird alles mit sg * (Koordinate - ort) <= 0 bis zur Tiefe weite."""
    hinten, dunkel, eigen = [], [], {}; F = box(*feld)
    for k in KOERPER:
        if k["g"] in gruppen_weg: continue
        h = sg * (k["P"][:, tiefe] - ort)
        if h.min() >= 0 or h.max() < -weite: continue
        B = np.c_[k["P"][:, achsen[0][0]] * achsen[0][1], k["P"][:, achsen[1][0]] * achsen[1][1]]
        if B[:, 0].max() < feld[0] or B[:, 0].min() > feld[2] or B[:, 1].max() < feld[1] or B[:, 1].min() > feld[3]: continue
        T = k["T"]; u = T[(h[T] < 0).any(1)]; ganz = u[(h[u] <= 0).all(1)]; form = [Polygon(B[t]) for t in ganz]
        for t in u[(h[u] > 0).any(1)]:
            p = []
            for i in range(3):
                a, e = t[i], t[(i + 1) % 3]
                if h[a] <= 0: p.append(B[a])
                if (h[a] <= 0) != (h[e] <= 0): p.append(B[a] + (B[e] - B[a]) * h[a] / (h[a] - h[e]))
            if len(p) > 2: form.append(Polygon(p))
        form = [p for p in form if p.area > 1e-4]
        if form and k["g"] != "Erde":
            s = unary_union([p.buffer(.002, join_style=2) for p in form]).simplify(.02).intersection(F)
            if s.area > .01: hinten.append((min(h.max(), 0), k["f"], s))
        if h.max() > 0 and not k["f"].startswith(("glas", "fluss", "sprossen")):
            c = schnittflaeche(B, T, h)
            if c is not None: c = c.intersection(F); (eigen.setdefault(k["f"], []) if k["f"].startswith(EIGEN) or k["f"] in ("speicher", "erde", "umland", "rasen", "pflaster", "kies") else dunkel).append(c)
    hinten.sort(key=lambda a: a[0]); aus = ['<g stroke="#3a332d" stroke-width=".05" stroke-linejoin="round">']; lauf, farbe = [], None
    for _, f, s in hinten + [(0, None, None)]:
        if f != farbe:
            if lauf: c, a = farben(farbe); aus.append(f'<path fill="{c}"{f" fill-opacity=\"{a}\"" if a < 1 else ""} d="{"".join(lauf)}"/>')
            lauf, farbe = [], f
        if s is not None: lauf.append(pfad(s))
    aus.append("</g>")
    for f, c in eigen.items(): q = unary_union(c); aus.append(f'<path fill="{"url(#wasser)" if f == "speicher" else "#8a7458" if f in ("erde", "umland", "rasen", "pflaster", "kies") else farben(f)[0]}" stroke="{DUNKEL}" stroke-width=".1" d="{pfad(q)}"/>')
    q = unary_union(dunkel); aus.append(f'<path fill="{DUNKEL}" d="{pfad(q)}"/>'); return aus


def blatt(name, feld, teile, m=6):
    x0, y0, x1, y1 = feld; (HIER / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" width="{(x1 - x0) * m}" height="{(y1 - y0) * m}" font-family="Helvetica,Arial,sans-serif">\n<title>{name}, 1 Einheit = 1 m</title>\n<defs><linearGradient id="wasser" x1="0" y1="0" x2="0" y2="1"><stop offset=".2" stop-color="#cf4a2e"/><stop offset=".9" stop-color="#4373b8"/></linearGradient></defs>\n<path fill="#f7f3ea" d="M{x0} {y0}H{x1}V{y1}H{x0}Z"/>\n' + "\n".join(teile) + "\n</svg>\n", encoding="utf-8")


def umbruch(t, n=14):
    if t == "Erste Hilfe": return t.split()
    z = [""]
    for w in t.split(): z = z[:-1] + [(z[-1] + " " + w).strip()] if len(z[-1] + w) < n else z + [w]
    return z


def namen(ebene, g=1.5, feld=None): return [text(u, v + (i - (len(z) - 1) / 2) * g * 1.15 + g * .35, w, g, fett=True) for e, t, u, v, _ in SCHILDER if e == ebene and (feld is None or feld[0] < u < feld[2] and feld[1] < v < feld[3]) for z in [umbruch(t)] for i, w in enumerate(z)]


def schreiben():
    import modell
    farben = lambda f: modell.DURCH[f] if f in modell.DURCH else (modell.F.get(f, f), 1); weg = {"Baeume", "Erde", "Ausgefahren", "Schmuck", "Schmuckdach"}
    def grundriss(name, titel, ebene, z, weite, feld, g=1.5, mehr=(), ohne=()):
        x, y = feld[0] + 2, feld[1] + 4; nord = f'<path d="M{feld[2] - 14} {y - .8}h9l-2 -1.1m2 1.1l-2 1.1" stroke="{DUNKEL}" stroke-width=".3" fill="none"/>' + text(feld[2] - 9.5, y + 1.8, "Norden", 1.5) + f'<path d="M{feld[2] - 15} {feld[3] - 2}h10m-10 -.7v1.4m10 -1.4v1.4" stroke="{DUNKEL}" stroke-width=".25"/>' + text(feld[2] - 10, feld[3] - 2.8, "10 m", 1.5)
        blatt(name, feld, bild(farben, ((0, 1), (1, 1)), 2, z, 1, weite, weg | set(ohne), feld) + namen(ebene, g, feld) + [text(x, y, titel, 2.6 if feld[2] - feld[0] > 90 else 1.3, "start", True), nord, *mehr], 9 if feld[2] - feld[0] > 90 else 18)
    grundriss("Kraftwerk Grundriss Erdgeschoss", "Kraftwerk, Erdgeschoss (Entwurf)", "eg", 4.1, 11, (-92, -66, 92, 62), 1.35, [text(0, -62.5, "Fluss", 2.6), mass(-83, 9, 57.5, "92 m"), mass(33.5, 80.5, 42, "47 m")])
    grundriss("Kraftwerk Grundriss Erster Stock", "Kraftwerk, erster Stock auf 4,90 m (Entwurf)", "og", 9.1, 16, (-92, -52, 92, 62), 1.35)
    grundriss("Kraftwerk Grundriss Leitwarte", "Zweiter Stock auf 9,80 m: Leitwarte (Entwurf)", "warte", 13.5, 13.9, (-63, -52, -11, -24), 1)
    grundriss("Kraftwerk Grundriss Saal", "Dritter Stock auf 14,40 m: Saal (Entwurf)", "saal", 19.2, 19.6, (-63, -52, -11, -24), 1)
    grundriss("Kraftwerk Grundriss Untergeschoss", "Kraftwerk, Untergeschoss auf −5,50 m (Entwurf)", "ug", -.6, 9, (-92, -66, 12, 32), 1.3, ohne=("Kanaldecke",))
    lager = lambda feld, titel: text(feld[0] + 2, feld[1] + 4, titel, 2.6, "start", True); weg = {"Baeume", "Ausgefahren"}
    f = (-72, -66, 64, 12); blatt("Kraftwerk Schnitt quer", f, [f'<path fill="#e6eef3" d="M{f[0]} {f[1]}H{f[2]}V0H{f[0]}Z"/><path fill="#8a7458" d="M{max(f[0], -60) if f[0] < -60 else f[0]} .1H{f[2]}V7.25H{max(f[0], -60) if f[0] < -60 else f[0]}Z"/><path fill="#5f9cc0" d="M{f[0]} 2.6H-60.5V7H{f[0]}Z"/>'] + bild(farben, ((1, 1), (2, -1)), 0, -44, -1, 140, weg, f) + [lager(f, "Kraftwerk, Querschnitt mit Blick nach Norden (Entwurf)")] + [text(v, -z, t, 1.4, fett=True) for v, z, t in ((-38.5, 1.2, "Foyer"), (-38.5, 6.2, "Ausstellung"), (-38.5, 12.6, "Leitwarte"), (-38.5, 17, "Saal"), (-20, 9, "Maschinenhalle"), (8, 13, "Wärmespeicher"), (35, 9, "Halle zur Stadt"), (49.5, 2, "Schaltraum"), (49.5, 7, "Labor"), (-54, -4.4, "Einlauf"), (-22, -2.5, "Wärmetauscher"), (-66, -5.3, "Fluss"))] + [hoehe(56, z, t) for z, t in ((15, "15,0 m"), (30, "30,0 m"), (34, "34,0 m"), (61, "61,0 m"), (-5.5, "−5,5 m"))], 9)
    f = (-22, -66, 96, 12); blatt("Kraftwerk Schnitt Kesselhaus", f, [f'<path fill="#e6eef3" d="M{f[0]} {f[1]}H{f[2]}V0H{f[0]}Z"/><path fill="#8a7458" d="M{max(f[0], -60) if f[0] < -60 else f[0]} .1H{f[2]}V7.25H{max(f[0], -60) if f[0] < -60 else f[0]}Z"/>'] + bild(farben, ((0, -1), (2, -1)), 1, 8, -1, 60, weg, f) + [lager(f, "Kraftwerk, Schnitt durch das Kesselhaus vom Fluss aus (Entwurf)")] + [text(-u, -z, t, 1.4, fett=True) for u, z, t in ((-65, 14, "Wärmespeicher 1"), (-47.5, 14, "Wärmespeicher 2"), (-33.2, 13.3, "Alter Kessel"), (-21, 12, "Holzkessel"), (-7, 9.5, "Holzbunker"), (-22, 27.2, "Rauchrohr zum Schornstein"))] + [hoehe(86, z, t) for z, t in ((25.4, "25,4 m"), (30, "30,0 m"), (34, "34,0 m"), (61, "61,0 m"), (-7, "−7,0 m"))], 9)
    f = (-22, -44, 96, 12); blatt("Kraftwerk Schnitt Maschinenhalle", f, [f'<path fill="#e6eef3" d="M{f[0]} {f[1]}H{f[2]}V0H{f[0]}Z"/><path fill="#8a7458" d="M{max(f[0], -60) if f[0] < -60 else f[0]} .1H{f[2]}V7.25H{max(f[0], -60) if f[0] < -60 else f[0]}Z"/>'] + bild(farben, ((0, -1), (2, -1)), 1, -31.6, -1, 60, weg, f) + [lager(f, "Kraftwerk, Schnitt durch die Maschinenhalle vom Fluss aus (Entwurf)")] + [text(-u, -z, t, 1.4, fett=True) for u, z, t in ((M - 28, 6.8, "Wärmepumpe Süd"), (M + 28, 6.8, "Wärmepumpe Nord"), (M - 6, 5.6, "Alte Dampfmaschine"), (M + 10, 3.9, "Turbine von 1931"), (M - 27, -4.9, "Wärmetauscher"), (M + 27, -4.9, "Wärmetauscher"))] + [hoehe(86, z, t) for z, t in ((17, "17,0 m"), (21.5, "21,5 m"), (-5.5, "−5,5 m"))], 9)
