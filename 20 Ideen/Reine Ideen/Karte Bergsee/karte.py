"""Karte Bergsee: baut aus einem einzigen Gelände die Vektorkarte im Maßstab 1:1, das 3D-Modell und die 3D-Ansicht.

Aufruf: python3 karte.py (braucht numpy, scipy, matplotlib). Das Gelände steht fest in grundlage.npz; gelaende.py hat es erzeugt.
  Karte Bergsee.svg      1 Einheit = 1 m, Norden oben, Nullpunkt oben links; jedes Element trägt einen Kommentar
  Karte Bergsee.glb      1 Einheit = 1 m, y ist die Höhe über dem Meer
  Karte Bergsee 3D.html  Ansicht zum Drehen aus ansicht_vorlage.html
  Gestein, Boden, Lebensräume, Schutzgebiete, Landnutzung, Verkehr, Höfe, Stadtplan und Längsschnitt kommen aus untergrund.py, der Seegrund aus seegrund.py; sie werden im selben Lauf gebaut

Vermessene Vorbilder. Uferentwicklung = Uferlänge geteilt durch den Umfang eines Kreises gleicher Fläche, Inseln nicht mitgezählt:
  Thunersee 1,8 · Loch Lomond 2,8 · Lago Maggiore 3,1 · Wakatipu 3,3 · Lago di Como 3,9 · Te Anau 4,5
Stadtgrenzen: Thun 44.163 Einw. auf 21,6 km², hufeisenförmig um das Seeende; Biel 57.462 auf 21,2 km². Dörfer: Ligerz 508 auf 1,8 km²; Spiez 13.332 auf 16,8 km²;
Inseln Lindau 2.858 auf 0,52 km² und Reichenau 3.570 auf 4,3 km².
"""
import base64, gzip, json, struct
from pathlib import Path
import numpy as np
from contourpy import contour_generator, FillType, LineType
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import gelaende as G

HIER = Path(__file__).parent; W, H, SEE, DX = G.BREITE, G.HOEHE, G.SEE, G.DX
# Orte: Kürzel, Name, Einwohner, Mittelpunkt am Ufer, Zielfläche in km², Winkel der beiden Uferpunkte (0 = Ost, 90 = Süd), Streckung (x, y)
ORTE = [("stadt", "Stadt", "ca. 50.000 Einwohner", (18700, 41300), 23.0, (-14, 196), (1.0, 1.0)), ("west", "Dorf Westufer", "ca. 6.000 Einwohner", (13700, 34300), 9.0, (100, 262), (1.0, .95)),
        ("ost", "Dorf Ostufer", "knapp 500 Einwohner", (21250, 27200), 1.9, (-88, 85), (1.1, .9)), ("insel", "Inseldorf", "ca. 2.500 Einwohner", (16100, 34000), 1.6, None, (1, 1))]


def grundlage():
    """Das festgelegte Gelände. Simon hat Karte, Höhenlinien und Struktur am 31.12.2026 festgelegt; alles Weitere baut darauf auf, gelaende.py wird dafür nicht mehr gerechnet."""
    with np.load(HIER / "grundlage.npz") as d: g = {k: d[k] for k in d.files}
    for k in ("h", "A", "d"): g[k] = g[k].astype(float)
    return g


def laenge(p): return float(np.hypot(*np.diff(p, axis=0).T).sum())
def flaeche(p): x, y = np.asarray(p, float).T; return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def duenn(p, tol):
    """Douglas-Peucker: lässt Punkte weg, die weniger als tol Meter von der Verbindung abweichen."""
    p = np.asarray(p, float); n = len(p)
    if n < 4: return p
    behalten = np.zeros(n, bool); behalten[[0, -1]] = True; zu = np.allclose(p[0], p[-1]); stapel = [(0, n - 1)]
    if zu: k = int(np.hypot(*(p - p[0]).T).argmax()); behalten[k] = True; stapel = [(0, k), (k, n - 1)]
    while stapel:
        a, b = stapel.pop()
        if b - a < 2: continue
        v = p[b] - p[a]; l = np.hypot(*v); q = p[a + 1:b] - p[a]; e = np.abs(q[:, 0] * v[1] - q[:, 1] * v[0]) / l if l > 0 else np.hypot(*q.T); k = int(e.argmax())
        if e[k] > tol: k += a + 1; behalten[k] = True; stapel += [(a, k), (k, b)]
    return p[behalten]


def innen(p, x, y):
    p = np.asarray(p); r = np.zeros(np.shape(x), bool); a, b = p[:, 0], p[:, 1]; j = len(p) - 1
    if np.size(x) < 9:      # wenige Punkte: alle Kanten auf einmal, gleiche Rechnung
        u, v, c, d = a, b, np.roll(a, 1), np.roll(b, 1); k = v != d; u, v, c, d = u[k], v[k], c[k], d[k]; X, Y = np.asarray(x)[..., None], np.asarray(y)[..., None]
        return np.logical_xor.reduce(((v > Y) != (d > Y)) & (X < (c - u) * (Y - v) / (d - v) + u), axis=-1)
    for i in range(len(p)):
        if b[i] != b[j]: r ^= ((b[i] > y) != (b[j] > y)) & (x < (a[j] - a[i]) * (y - b[i]) / (b[j] - b[i]) + a[i])
        j = i
    return r


def uferlinien():
    """Seeufer und Inseln als geschlossene Linien aus demselben Feld wie das Gelände, auf 25 m genau."""
    x, y = np.meshgrid(np.arange(9000, 27001, 25.0), np.arange(13000, 47001, 25.0)); nass, d = G.nur_see(G.ufer(x, y)); see = np.where(nd.binary_dilation(nass, iterations=2), d, 5)
    ringe = sorted((duenn(r, 6) for r in contour_generator(x, y, see).lines(0) if len(r) > 6), key=flaeche)[::-1]
    return ringe[0], [r for r in ringe[1:] if flaeche(r) > 4000]


def grenze(ort, h, A, wasser, see, inseln):
    """Ortsgrenze wie bei gewachsenen Gemeinden: ein Weg im Bogen von Ufer zu Ufer, der gern Bächen und Graten folgt, mit geraden Stücken zwischen den Grenzpunkten."""
    kurz, _, _, (cx, cy), ziel, winkel, (kx, ky) = ort; zz = np.random.default_rng(G.START + len(kurz) * 11 + int(cx)); r0 = np.sqrt(ziel * 1e6 * .64); m = 25 if ziel < 3 else 50
    if kurz == "insel":
        ring = next(r for r in inseln if innen(r, np.array(cx), np.array(cy))); a, b = ring[:, 1].min(), ring[:, 1].max(); f = flaeche(ring) / 1e6
        # Süden der Insel gehört zum Dorf, der Nordzipfel bleibt frei: Querlinie so legen, dass die Fläche stimmt
        for _ in range(30):
            y0 = (a + b) / 2; stuecke = [(-900, 60), (-420, -35), (-150, 45), (160, -70), (520, 20), (900, -45)]; quer = np.array([(cx + u, y0 + v) for u, v in stuecke])
            x, y = np.meshgrid(np.arange(ring[:, 0].min(), ring[:, 0].max(), 12), np.arange(ring[:, 1].min(), ring[:, 1].max(), 12)); da = innen(ring, x, y) & (y > np.interp(x, quer[:, 0], quer[:, 1]))
            if da.sum() * 144e-6 > ziel: a = y0
            else: b = y0
        drin = ring[:-1, 1] > np.interp(ring[:-1, 0], quer[:, 0], quer[:, 1]); k = int(np.flatnonzero(drin & ~np.roll(drin, 1))[0]); q = np.roll(ring[:-1], -k, axis=0); n = int(np.argmin(np.roll(drin, -k))); uf = q[:n]
        mitte = quer[(quer[:, 0] > min(uf[0, 0], uf[-1, 0]) + 150) & (quer[:, 0] < max(uf[0, 0], uf[-1, 0]) - 150)]; mitte = mitte if uf[-1, 0] < uf[0, 0] else mitte[::-1]
        land = np.vstack([uf[-1:], mitte, uf[:1]]); return land, np.vstack([uf, mitte])
    x = np.arange(max(0, cx - 3.2 * r0), min(W, cx + 3.2 * r0), m); y = np.arange(max(0, cy - 3.2 * r0), min(H, cy + 3.2 * r0), m); xx, yy = np.meshgrid(x, y); form = xx.shape
    hoch = lambda f, o=1: nd.map_coordinates(f, [yy / DX, xx / DX], order=o, mode="nearest"); hh = hoch(h, 3); kante = np.abs(nd.gaussian_laplace(hh, 100 / m)) * (100 / m) ** 2
    merkmal = np.clip(kante / (np.percentile(kante, 90) + 1e-9), 0, 1) + (hoch(np.clip(A / 2, 0, 1)) > .5); nass = innen(see, xx, yy)
    zell = np.random.default_rng(5).random((60, 60)); parz = zell[(yy // 420).astype(int) % 60, (xx // 370).astype(int) % 60]; wackel = G._feld(zz, 2600 if ziel > 5 else 1100, xx, yy) * .09
    ziele, nr, faktor, unten, oben = None, np.arange(xx.size).reshape(form), 1.0, .5, 2.0; best = None
    kreis = np.hypot((xx - cx) / kx, (yy - cy) / ky)
    for _ in range(9):
        faktor = np.sqrt(unten * oben); r = r0 * faktor; ab = np.abs(kreis / r / (1 + wackel) - 1); kosten = (1 + (70 if kurz == 'stadt' else 26) * ab ** 1.6 + 1.1 * parz - .55 * np.clip(merkmal, 0, 1.2)) * np.where(nass, 1e4, 1); kosten = np.maximum(kosten, .15)
        ends = []
        for w in winkel:
            t = np.radians(w); px, py = cx + r * kx * np.cos(t), cy + r * ky * np.sin(t); q = see[np.hypot(see[:, 0] - px, see[:, 1] - py).argmin()]
            k = np.hypot(xx - q[0], yy - q[1]) + 1e6 * nass; ends.append(int(k.argmin()))
        a1, b1, c1 = [], [], []
        for di, dj in [(1, 0), (0, 1), (1, 1), (1, -1)]:
            s1 = (slice(0, form[0] - di), slice(max(0, -dj), form[1] - max(0, dj))); s2 = (slice(di, form[0]), slice(max(0, dj), form[1] - max(0, -dj)))
            a1.append(nr[s1].ravel()); b1.append(nr[s2].ravel()); c1.append(((kosten[s1] + kosten[s2]) / 2 * np.hypot(di, dj)).ravel())
        g = coo_matrix((np.concatenate(c1), (np.concatenate(a1), np.concatenate(b1))), shape=(xx.size,) * 2).tocsr(); _, vor = dijkstra(g, directed=False, indices=ends[0], return_predecessors=True)
        weg = [ends[1]]
        while weg[-1] != ends[0]: weg.append(int(vor[weg[-1]]))
        weg = np.array(weg); p = np.c_[xx.ravel()[weg], yy.ravel()[weg]]; land = duenn(p, 55 if ziel > 5 else 32)
        i, j = [int(np.hypot(*(see[:-1] - e).T).argmin()) for e in (land[0], land[-1])]; ring = see[:-1]; vorw = np.roll(ring, -j, axis=0)[:(i - j) % len(ring) + 1]; rueck = np.roll(ring[::-1], -(len(ring) - 1 - j), axis=0)[:(j - i) % len(ring) + 1]
        uf = min((vorw, rueck), key=len); poly = np.vstack([land[1:-1], uf]); land = np.vstack([uf[-1:], land[1:-1], uf[:1]]); f = flaeche(poly) / 1e6
        if best is None or abs(f - ziel) < abs(best[0] - ziel): best = f, land, poly
        if f > ziel: oben = faktor
        else: unten = faktor
    return best[1], best[2]


def baeche(g, see):
    """Bäche mit mehr als 5 km² Einzugsgebiet als Linienzüge, vom Ursprung bis zur Mündung."""
    r = G.RAND // DX; ny, nx = g["h"].shape; A = g["A"]; ziel = g["ziel"]; da = (A > 5) & ~g["wasser"]; fl = np.zeros_like(da); f = g["fluss"]; i, j = np.round(f[:, 1] / DX).astype(int), np.round(f[:, 0] / DX).astype(int); ok = (i >= 0) & (i < ny)
    fl[i[ok], j[ok]] = True; da &= ~fl; benutzt = np.zeros_like(da); zufluss = np.zeros_like(da)
    def weiter(i, j): a, b = divmod(int(ziel[i + r, j + r]), G.NX); return a - r, b - r
    for i, j in np.argwhere(da):
        a, b = weiter(i, j)
        if 0 <= a < ny and 0 <= b < nx: zufluss[a, b] = True
    linien = []
    for i, j in sorted(map(tuple, np.argwhere(da & ~zufluss)), key=lambda q: -A[q]):
        p = [(j * DX, i * DX)]; a, b = i, j; gr = 0
        while da[a, b] and not benutzt[a, b]:
            benutzt[a, b] = True; gr = max(gr, A[a, b]); c, d = weiter(a, b)
            if (c, d) == (a, b) or not (0 <= c < ny and 0 <= d < nx): break
            a, b = c, d; p.append((b * DX, a * DX))
        if len(p) > 13:
            p = np.array(p, float)
            for _ in range(14): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
            linien.append((float(gr), duenn(p, 7)))
    return linien


def gipfel(h, radius=1500, tief=140):
    """Gipfel: höchster Punkt im Umkreis und deutlich über der Umgebung."""
    k = int(radius / DX); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; kreis = xx ** 2 + yy ** 2 <= k * k; m = (h == nd.maximum_filter(h, footprint=kreis)) & (h - nd.percentile_filter(h, 15, size=2 * k + 1) > tief) & (h > SEE + 100)
    m[[0, 1, -1, -2]] = m[:, [0, 1, -1, -2]] = False; return sorted(((float(h[i, j]), int(j * DX), int(i * DX)) for i, j in np.argwhere(m)), reverse=True)


# ---- Vektorkarte ----
STUFEN = [(-999, "#d3dcb6"), (660, "#c5d3a8"), (760, "#b3c795"), (900, "#a1b985"), (1200, "#8fa87a"), (1600, "#9cab82"), (2000, "#b9b795"), (2400, "#b5ad99"), (2800, "#bdb8ac"), (3200, "#d3d3cd"), (3700, "#e9eff1"), (4300, "#ffffff")]
def za(v): return f"{v:,.0f}".replace(",", ".")
def ko(v, n=1): return f"{v:.{n}f}".replace(".", ",")


def pfad(p, zu=False):
    q = np.round(np.asarray(p)).astype(int); q = q[np.r_[True, (np.diff(q, axis=0) != 0).any(1)]]
    if zu and len(q) > 1 and (q[0] == q[-1]).all(): q = q[:-1]
    if len(q) < 2: return ""
    return f"M{q[0, 0]},{q[0, 1]}l" + " ".join(f"{a},{b}" for a, b in np.diff(q, axis=0)) + ("z" if zu else "")


def flaechen(gen, a, b, tol, klein):
    aus = []
    for pkt, ofs in zip(*gen.filled(a, b)):
        for i, (u, v) in enumerate(zip(ofs[:-1], ofs[1:])):
            r = pkt[u:v]
            if flaeche(r) < klein:
                if i == 0: break
                continue
            aus.append(pfad(duenn(r, tol), True))
    return "".join(aus)


def svg(h, see, inseln, orte, linien, fluss, spitzen, zahlen):
    x, y = np.arange(h.shape[1]) * DX, np.arange(h.shape[0]) * DX; o = []; w = o.append; fuss = 8200
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H + fuss}" viewBox="0 0 {W} {H + fuss}" font-family="Helvetica,Arial,sans-serif">')
    w(f"""<!-- Karte Bergsee · Gelände, See, Inseln und Ortsgrenzen (Entwurf)
Maßstab 1 : 1 — 1 Einheit = 1 m. Blatt {W // 1000} x {H // 1000} km, darunter Zeichenerklärung. Norden oben, Nullpunkt oben links.
Seespiegel {SEE:.0f} m, höchster Berg {h.max():.0f} m. Höhenlinien alle 100 m, dick alle 500 m.
Erzeugt von karte.py; das 3D-Modell entsteht im selben Lauf aus denselben Zahlen. -->""")
    w(f'<rect width="{W}" height="{H + fuss}" fill="#f4f1ea"/>\n<clipPath id="blatt"><rect width="{W}" height="{H}"/></clipPath>\n<g clip-path="url(#blatt)">')
    w('<g id="hoehenstufen">'); gen = contour_generator(x, y, h, fill_type=FillType.OuterOffset)
    for (a, f), nx in zip(STUFEN, STUFEN[1:] + [(None, None)]):
        if a < 0: w(f'<!-- Höhenstufe unter {nx[0]} m, Talboden -->\n<rect width="{W}" height="{H}" fill="{f}"/>'); continue
        w(f'<!-- Höhenstufe ab {a} m -->\n<path fill="{f}" fill-rule="evenodd" d="{flaechen(gen, a, 1e5, 7, 20000)}"/>')
    w('</g>\n<g id="schummerung">'); gl = nd.gaussian_filter(h, 1.2); gy, gx = np.gradient(gl, DX); n = np.sqrt(gx ** 2 + gy ** 2 + 1); licht = (.5 * gx + .5 * gy + .7071) / n; gs = contour_generator(x, y, licht, fill_type=FillType.OuterOffset)
    for t, a, b, f, s in [("Schatten", -9, .52, "#1f2a33", .13), ("Schatten, tief", -9, .30, "#1f2a33", .16), ("Schatten, am tiefsten", -9, .12, "#1f2a33", .16), ("Licht", .86, 9, "#fffbe8", .22), ("Licht, hell", .95, 9, "#fffbe8", .26)]:
        w(f'<!-- Schummerung, {t}, Licht aus Nordwest -->\n<path fill="{f}" fill-opacity="{s}" fill-rule="evenodd" d="{flaechen(gs, a, b, 12, 30000)}"/>')
    w('</g>\n<g id="hoehenlinien" fill="none" stroke="#7a5a3a">'); hg = np.where(h < SEE + 4, h, nd.gaussian_filter(h, .6)); gl = contour_generator(x, y, hg, line_type=LineType.Separate)
    for z in range(700, int(h.max()) + 1, 100):
        d = "".join(pfad(duenn(r, 6)) for r in gl.lines(z) if laenge(r) > 700); dick = z % 500 == 0
        if d: w(f'<!-- Höhenlinie {z} m -->\n<path stroke-width="{26 if dick else 10}" stroke-opacity="{.75 if dick else .45}" d="{d}"/>')
    w('</g>\n<g id="gewaesser">\n<g fill="none" stroke="#2f6b9e" stroke-linecap="round" stroke-linejoin="round">')
    for a, p in linien: w(f'<!-- Bach, {ko(laenge(p) / 1000)} km, Einzugsgebiet {ko(a, 0)} km² -->\n<path stroke-width="{min(70, 16 + 5 * np.sqrt(a)):.0f}" d="{pfad(p)}"/>')
    w(f'<!-- Fluss, Abfluss des Sees nach Süden, 60 m breit, {ko(laenge(fluss) / 1000)} km bis zum Blattrand -->\n<path stroke-width="60" d="{pfad(fluss)}"/>\n</g>')
    w(f'<!-- See {ko(zahlen["wasser"])} km² Wasserfläche, {ko(zahlen["lang"])} km lang, bis {ko(zahlen["breit"])} km breit, Spiegel {SEE:.0f} m -->\n<path id="see" fill="#2f6b9e" stroke="#1d4668" stroke-width="24" fill-rule="evenodd" d="{pfad(see, True)}{"".join(pfad(r, True) for r in inseln)}"/>\n</g>')
    w('<g id="inselnamen">')
    for i, r in enumerate(inseln): w(f'<!-- Insel {i + 1}, {ko(flaeche(r) / 1e6, 2) if flaeche(r) > 5e4 else ko(flaeche(r) / 1e6, 3)} km², Mitte {r[:, 0].mean():.0f},{r[:, 1].mean():.0f} -->')
    w('</g>\n<g id="ortsgrenzen" stroke-linejoin="round">')
    for k, name, ew, land, poly in orte:
        dick = 90 if k == "stadt" else 60 if k == "west" else 40
        w(f'<!-- Ortsgrenze {name}, {ew}, {ko(flaeche(poly) / 1e6)} km², Landgrenze {ko(laenge(land) / 1000)} km (Entwurf) -->\n<path id="grenze-{k}" fill="#8a1216" fill-opacity=".13" stroke="#8a1216" stroke-width="{dick * .45:.0f}" d="{pfad(poly, True)}"/>\n<!-- Landgrenze {name} -->\n<path fill="none" stroke="#8a1216" stroke-width="{dick}" stroke-dasharray="{dick * 5} {dick * 2} {dick} {dick * 2}" d="{pfad(land)}"/>')
        for q in land[1:-1]: w(f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="{dick * .75:.0f}" fill="#f4f1ea" stroke="#8a1216" stroke-width="{dick * .3:.0f}"/>')
    w('</g>\n<g id="schrift" paint-order="stroke" stroke="#f4f1ea" stroke-linejoin="round" fill="#1a1a1a">')
    def t(px, py, text, gr, anker="middle", mehr="", rand=.16): w(f'<text x="{px:.0f}" y="{py:.0f}" font-size="{gr}" text-anchor="{anker}" stroke-width="{gr * rand:.0f}" {mehr}>{text}</text>')
    for hoch, a, b in spitzen: w(f'<!-- Gipfel {hoch:.0f} m -->\n<path fill="#2a2622" stroke-width="40" d="M{a},{b - 130}l130,220h-260z"/>'); t(a, b + 430, za(hoch), 360)
    for k, name, ew, land, poly in orte:
        px, py = {"stadt": (18800, 43650), "west": (11150, 34000), "ost": (21900, 27050), "insel": (16150, 34350)}[k]
        w(f"<!-- Beschriftung {name} -->")
        if k == "stadt": t(px, py, name, 800, mehr='font-weight="700"'); t(px, py + 560, ew, 360)
        elif k == "west": t(px, py, name, 460, "end", 'font-weight="700"'); t(px, py + 470, ew, 340, "end")
        elif k == "ost": t(px + 900, py, name, 460, "start", 'font-weight="700"'); t(px + 900, py + 460, ew, 340, "start")
        else: t(18180, 34150, name, 380, "middle", 'font-weight="700" fill="#fff" stroke="#1d4668"'); t(18180, 34500, ew, 245, "middle", 'fill="#fff" stroke="#1d4668"')
    w("<!-- Beschriftung See -->"); t(18900, 39100, "See", 900, mehr='font-style="italic" fill="#fff" stroke="none"'); t(18900, 39800, f"{SEE:.0f} m", 480, mehr='font-style="italic" fill="#fff" stroke="none"')
    w(f'</g>\n</g>\n<!-- Blattrahmen -->\n<rect x="30" y="30" width="{W - 60}" height="{H - 60}" fill="none" stroke="#2a2622" stroke-width="60"/>\n<g id="zeichenerklaerung" fill="#1a1a1a">')
    def z(px, py, text, gr=520, mehr=""): w(f'<text x="{px}" y="{py}" font-size="{gr}" {mehr}>{text}</text>')
    y0 = H + 1500; z(1000, y0, "Karte Bergsee", 1150, 'font-weight="700"'); z(1000, y0 + 850, f"Blatt {W // 1000} × {H // 1000} km, 1 Einheit = 1 m, Norden oben")
    w("<!-- Maßstabsleiste 10 km -->"); w("".join(f'<rect x="{1000 + i * 2000}" y="{y0 + 1500}" width="2000" height="260" fill="{"#2a2622" if i % 2 == 0 else "#fff"}" stroke="#2a2622" stroke-width="30"/>' for i in range(5)))
    for i in (0, 5, 10): w(f'<text x="{1000 + i * 1000}" y="{y0 + 2350}" font-size="480" text-anchor="middle">{i}{" km" if i == 10 else ""}</text>')
    w("<!-- Höhenstufen -->"); br = 2750
    for i, (a, f) in enumerate(STUFEN): w(f'<rect x="{1000 + i * br}" y="{y0 + 3500}" width="{br}" height="620" fill="{f}" stroke="#2a2622" stroke-width="20"/>'); w(f'<text x="{1000 + i * br + (0 if i else 60)}" y="{y0 + 4680}" font-size="470" text-anchor="{"middle" if i else "start"}">{za(a) if i else ""}</text>')
    z(1000, y0 + 3280, "Höhe über dem Meer in Metern"); xl = 14500
    w(f'<!-- Muster Ortsgrenze -->\n<path d="M{xl},{y0 + 650}h1900" stroke="#8a1216" stroke-width="90" stroke-dasharray="450 180 90 180"/>'); z(xl + 2300, y0 + 830, "Ortsgrenze mit Grenzpunkten")
    w(f'<path d="M{xl},{y0 + 1450}h1900" stroke="#7a5a3a" stroke-width="26"/>'); z(xl + 2300, y0 + 1630, "Höhenlinie 500 m, dünn 100 m"); w(f'<path d="M{xl + 950},{y0 + 2080}l170,290h-340z" fill="#2a2622"/>'); z(xl + 2300, y0 + 2430, "Gipfel mit Höhe")
    w(f'<!-- Nordpfeil -->\n<path d="M33600,{y0 + 1700}l-520,350l520,-1900l520,1900z" fill="#2a2622"/>'); z(33400, y0 - 350, "N", 620, 'font-weight="700"'); w("</g>\n</svg>"); return "\n".join(o)


# ---- 3D ----
def farbe(h, wasser):
    gy, gx = np.gradient(h, DX); s = np.hypot(gx, gy); zz = np.random.default_rng(3); r = nd.gaussian_filter(zz.standard_normal(h.shape), 2) * 7; f = np.empty(h.shape + (3,)); f[:] = (142, 160, 98)
    f[(s > .16) & (h < 2000 + 120 * r)] = (72, 98, 62); f[(h >= 2000 + 120 * r)] = (142, 142, 104); f[(s > .82) | (h > 2550 + 120 * r)] = (132, 126, 118); f[(h > 2850 + 160 * r) & (s < .95)] = (238, 242, 246); f[wasser] = (92, 120, 118)
    return np.clip(nd.gaussian_filter(f, (.6, .6, 0)), 0, 255)


def glb(h, wasser, orte, wege=(), hoefe=None):
    ny, nx = h.shape; x, y = np.meshgrid(np.arange(nx) * DX - W / 2, np.arange(ny) * DX - H / 2); nr = np.arange(h.size).reshape(h.shape); a, b, c, d = nr[:-1, :-1].ravel(), nr[:-1, 1:].ravel(), nr[1:, :-1].ravel(), nr[1:, 1:].ravel()
    p = np.c_[x.ravel(), h.ravel(), y.ravel()].astype("<f4"); dr = np.c_[a, c, b, b, c, d].ravel().astype("<u4"); col = np.c_[farbe(h, wasser).reshape(-1, 3), np.full(h.size, 255)].astype("u1")
    lin = ((col / 255.) ** 2.2 * 255).round().astype("u1"); lin[:, 3] = 255; gy, gx = np.gradient(h, DX); n = np.stack([-gx, np.ones_like(h), -gy], -1); n = (n / np.linalg.norm(n, axis=-1, keepdims=True)).reshape(-1, 3).astype("<f4")
    zelle = wasser[:-1, :-1] | wasser[:-1, 1:] | wasser[1:, :-1] | wasser[1:, 1:]; z = zelle.ravel(); e = np.c_[a[z], c[z], b[z], b[z], c[z], d[z]].ravel(); u, inv = np.unique(e, return_inverse=True); wp = p[u].copy(); wp[:, 1] = SEE
    bin_, ansichten, zugriffe, netze = b"", [], [], []
    def dazu(arr, typ, komp, art, grenzen=False):
        nonlocal bin_; roh = arr.tobytes(); ansichten.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(roh), target=art)); q = dict(bufferView=len(ansichten) - 1, componentType=komp, count=arr.shape[0] if typ != "SCALAR" else arr.size, type=typ)
        if grenzen: q.update(min=arr.min(0).tolist(), max=arr.max(0).tolist())
        if komp == 5121: q["normalized"] = True
        bin_ += roh + b"\0" * (-len(roh) % 4); zugriffe.append(q); return len(zugriffe) - 1
    netze.append(dict(name="Gelände", primitives=[dict(attributes=dict(POSITION=dazu(p, "VEC3", 5126, 34962, True), NORMAL=dazu(n, "VEC3", 5126, 34962), COLOR_0=dazu(lin, "VEC4", 5121, 34962)), indices=dazu(dr, "SCALAR", 5125, 34963), material=0)]))
    netze.append(dict(name="See", primitives=[dict(attributes=dict(POSITION=dazu(wp, "VEC3", 5126, 34962, True)), indices=dazu(inv.astype("<u4"), "SCALAR", 5125, 34963), material=1)]))
    for k, name, _, land, poly in orte:
        q = auf_gelaende(np.vstack([poly, poly[:1]]), h); q = np.c_[q[:, 0] - W / 2, q[:, 2] + 8, q[:, 1] - H / 2].astype("<f4"); band = np.empty((2 * len(q), 3), "<f4"); band[::2] = q; band[1::2] = q + np.array([0, 90, 0], "f4"); i = np.arange(0, 2 * len(q) - 2, 2); dz = np.c_[i, i + 1, i + 2, i + 2, i + 1, i + 3].ravel().astype("<u4")
        netze.append(dict(name=f"Grenze {name}", primitives=[dict(attributes=dict(POSITION=dazu(band, "VEC3", 5126, 34962, True)), indices=dazu(dz, "SCALAR", 5125, 34963), material=2)]))
    for w in wege:      # Straßen und Gleise als Bänder in wahrer Breite, Tunnel bleiben offen
        v = np.gradient(w["p"], axis=0); v = np.c_[-v[:, 1], v[:, 0]] / np.hypot(*v.T)[:, None] * w["breite"] / 2; l, r = w["p"] - v, w["p"] + v; grund = np.maximum.reduce([nd.map_coordinates(np.maximum(h, SEE), [q[:, 1] / DX, q[:, 0] / DX], order=1, mode="nearest") for q in (l, r, w["p"])]); z = np.maximum(w["z"], grund + 1.5); band = np.empty((2 * len(z), 3), "<f4"); band[::2] = np.c_[l[:, 0] - W / 2, z, l[:, 1] - H / 2]; band[1::2] = np.c_[r[:, 0] - W / 2, z, r[:, 1] - H / 2]; i = np.flatnonzero(~(w["tunnel"][:-1] | w["tunnel"][1:])) * 2; dz = np.c_[i, i + 1, i + 2, i + 2, i + 1, i + 3].ravel().astype("<u4")
        netze.append(dict(name=w["name"], primitives=[dict(attributes=dict(POSITION=dazu(band, "VEC3", 5126, 34962, True)), indices=dazu(dz, "SCALAR", 5125, 34963), material=4 if "gleis" in w["art"] else 3)]))
    if hoefe is not None:      # Gebäude der 20 Höfe
        q, f = hoefe; q = q[:, [0, 2, 1]] - [W / 2, 0, H / 2]; f = np.c_[((f / 255.) ** 2.2 * 255).round(), np.full(len(f), 255)].astype("u1"); netze.append(dict(name="Höfe", primitives=[dict(attributes=dict(POSITION=dazu(q.astype("<f4"), "VEC3", 5126, 34962, True), COLOR_0=dazu(f, "VEC4", 5121, 34962)), material=5)]))
    mat = lambda n, f, r, **k: dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=f, metallicFactor=0, roughnessFactor=r), **k)
    kopf = json.dumps(dict(asset=dict(version="2.0", generator="karte.py"), scene=0, scenes=[dict(nodes=list(range(len(netze))))], nodes=[dict(mesh=i, name=m["name"]) for i, m in enumerate(netze)], meshes=netze, accessors=zugriffe, bufferViews=ansichten, buffers=[dict(byteLength=len(bin_))],
                           materials=[mat("Gelände", [1, 1, 1, 1], .95), mat("Wasser", [.028, .147, .342, 1], .15), mat("Grenze", [.5, .01, .01, 1], .8, doubleSided=True), mat("Straße", [.08, .085, .09, 1], .9, doubleSided=True), mat("Gleise", [.16, .13, .11, 1], .95, doubleSided=True), mat("Gebäude", [1, 1, 1, 1], .9, doubleSided=True)]), ensure_ascii=False).encode()
    kopf += b" " * (-len(kopf) % 4); return struct.pack("<4sII", b"glTF", 2, 28 + len(kopf) + len(bin_)) + struct.pack("<I4s", len(kopf), b"JSON") + kopf + struct.pack("<I4s", len(bin_), b"BIN\0") + bin_


def auf_gelaende(p, h, schritt=60):
    """Linie alle 60 m auf das Gelände gelegt; über Wasser auf den Seespiegel."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.unique(np.r_[s, np.arange(0, s[-1], schritt)]); x, y = np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1]); z = nd.map_coordinates(h, [y / DX, x / DX], order=1, mode="nearest"); return np.c_[x, y, z]


def packen(roh): return base64.b64encode(gzip.compress(roh, 9, mtime=0)).decode()


def ansicht(h, wasser, see, inseln, orte, linien, fluss, spitzen, zahlen, k):
    import untergrund as U, landnutzung as N, verkehr as V, hoefe as HO, strassen as ST, stadt as T, inseldorf as ID
    a = k["nutzung"]; q = np.round(h * 10).astype(int); d = np.diff(q, axis=1, prepend=0); d[:, 0] = np.diff(q[:, 0], prepend=0); u = (d.astype("<i2")).view("u1").reshape(-1, 2); ganz = lambda p: np.round(p).astype(int).ravel().tolist()
    daten = dict(nx=h.shape[1], ny=h.shape[0], dx=DX, see=SEE, h=packen(u[:, 0].tobytes() + u[:, 1].tobytes()), ufer=ganz(see), inseln=[ganz(r) for r in inseln], baeche=[[round(a), ganz(p)] for a, p in linien], fluss=ganz(fluss),
                 orte=[dict(id=k, name=n, ew=e, km2=round(flaeche(p) / 1e6, 1), land=ganz(l), poly=ganz(p)) for k, n, e, l, p in orte], gipfel=[[round(a), b, c] for a, b, c in spitzen], zahlen=zahlen,
                 themen=[dict(name=n, k=packen(k[q].astype("u1").tobytes()), kl=[[b, f, U.ko(a)] for (_, b, f, *_), a in zip(l, U.km2(k[q], len(l)))]) for n, q, l in (("Gestein", "gestein", U.GESTEIN), ("Boden", "boden", U.BODEN), ("Lebensräume", "leben", U.LEBEN), ("Schutzgebiete", "schutz", U.SCHUTZ))] + [dict(name="Landnutzung", k=packen(k["nutzung_karte"]["grob"].astype("u1").tobytes()), kl=[[b, f, U.ko(v)] for (_, b, f, _), v in zip(N.LAND, N.flaechen_km2(k["nutzung_karte"]))]), dict(name="Höfe", k=packen(HO.raster(k).tobytes()), kl=[[b, f, U.ko(v)] for (_, b, f), v in zip(HO.klassen(k), HO.flaechen(k))]), dict(name="Stadtviertel", k=packen(T.raster(k, wasser).tobytes()), kl=[["See", "#2f6b9e", U.ko(zahlen["wasser"])], ["außerhalb der Stadt", "#dfe5cd", za(W * H / 1e6 - zahlen["wasser"] - sum(v["ha"] for v in k["stadt"]["viertel"]) / 100)]] + [[f'{v["name"]}, ' + (f'{za(v["ew"])} Einw.' if v["ew"] else "Gewerbe"), v["farbe"], U.ko(v["ha"] / 100)] for v in k["stadt"]["viertel"]])],
                 stadt=packen(json.dumps(ID.ansicht(k, T.ansicht(k)), separators=(",", ":"), ensure_ascii=False).encode()),
                 hoefe=packen(json.dumps(HO.daten(k), separators=(",", ":"), ensure_ascii=False).encode()),
                 tunnel=V.portale(k["verkehr"]), strassen=ST.nummern(k) + T.nummern(k) + ID.nummern(k),
                 verkehr=packen(json.dumps(V.daten(k["verkehr"]) + ST.daten(k) + T.daten(k), separators=(",", ":"), ensure_ascii=False).encode()),
                 felder=packen(json.dumps(dict(y0=20000, farben=[q[3] for q in N.LAND], wald=N.waldpfad(a), wege=ST.feldwegpfad(k), hecken="".join(pfad(z) for z in a["hecken"]), felder=[[i, t, o, d] for (i, t, o), d in N.gruppen(a).items()])).encode()))
    return (HIER / "ansicht_vorlage.html").read_text(encoding="utf-8").replace("@@DATEN@@", json.dumps(daten, separators=(",", ":"), ensure_ascii=False))


if __name__ == "__main__":
    import seegrund
    g = grundlage(); h, wasser = g["h"], g["wasser"]; hs = seegrund.mit_grund(g)["h"]; see, inseln = uferlinien()
    orte = [(o[0], o[1], o[2], *grenze(o, h, g["A"], wasser, see, inseln)) for o in ORTE]; linien = baeche(g, see)
    f = g["fluss"]; f = f[(f[:, 1] <= H + 200) & (~innen(see, f[:, 0], f[:, 1]))]; xx = np.arange(0, W, 25); breit = max(innen(see, xx, np.full(xx.shape, y)).sum() * 25 for y in range(16000, 44000, 200)) / 1000
    A0 = flaeche(see); zahlen = dict(wasser=round((A0 - sum(map(flaeche, inseln))) / 1e6, 1), lang=round((see[:, 1].max() - see[:, 1].min()) / 1000, 1), breit=round(breit, 1), ufer=round(laenge(duenn(see, 100)) / 1000), inseln=len(inseln), gipfel=round(float(h.max())), see=SEE)
    alle = gipfel(h); nord = [q for q in alle if q[2] < 24000]; wahl = []
    for q in alle:      # auf die Karte kommen die höchsten, mit Abstand zueinander und zum Blattrand
        if 900 < q[1] < W - 900 and 700 < q[2] < H - 900 and all(np.hypot(q[1] - r[1], q[2] - r[2]) > (2300 if q[2] < 24000 else 4500) for r in wahl) and len(wahl) < 46: wahl.append(q)
    (HIER / "Karte Bergsee.svg").write_text(svg(h, see, inseln, orte, linien, f, wahl, zahlen), encoding="utf-8")
    import untergrund as U, hoefe as HO
    k, _ = U.bauen(g, orte, linien); (HIER / "Karte Bergsee.glb").write_bytes(glb(hs, wasser, orte, k["verkehr"]["wege"] + k["strassen"]["strassen"] + k["stadt"]["wege"] + k["stadt"]["gleise"], HO.koerper(k, h))); (HIER / "Karte Bergsee 3D.html").write_text(ansicht(hs, wasser, see, inseln, orte, linien, f, wahl, zahlen, k), encoding="utf-8")
    print("Zahlen", zahlen, f"Uferentwicklung {laenge(duenn(see, 100)) / (2 * np.sqrt(np.pi * A0)):.2f}"); print("Inseln km²", [round(flaeche(r) / 1e6, 3) for r in inseln])
    for k, n, e, l, p in orte: print(n, e, f"{flaeche(p) / 1e6:.2f} km², Landgrenze {laenge(l) / 1000:.1f} km, {len(l)} Punkte")
    print(f"Gipfel im Norden: {len(nord)}, von {nord[-1][0]:.0f} bis {nord[0][0]:.0f} m")
    for q in HIER.glob("Karte Bergsee*"): print(q.name, f"{q.stat().st_size / 1e6:.1f} MB")
