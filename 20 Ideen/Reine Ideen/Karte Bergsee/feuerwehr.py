"""Karte Bergsee: Wie schnell ist die Feuerwehr von ihren beiden Wachen an jeder Stelle der Stadt?

Frage (Simon, 01.01.2027): Kommt man von der Feuerwache, Stand jetzt, überall in 10 Minuten hin? Gerechnet wird ab Alarm: Ausrücken plus Fahrt auf dem kürzesten Weg.
Gezeichnete Viertel rechnen mit ihren Straßen und Gassen, Gässchen unter 3,5 m nur zu Fuß. In den Randvierteln kommen die Feldwege und Hofzufahrten dazu. In den anderen steht dafür noch ein langsames Ersatznetz mit Umweg. See, Fluss und Gleise sperren, außer wo eine Straße sie quert. Alle Tempi sind Annahmen von Claude.
"""
import numpy as np
from scipy import sparse as sp
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import verkehr as V

AUSRUECKEN, ZIEL = 1.5, 10.0      # Minuten ab Alarm
TEMPO = dict(land=50, fahr=45, boulevard=30, ufer=15, neben=20, feldweg=25, fuss=5)      # km/h bei einer Einsatzfahrt im Schnitt, mit Kreuzungen; Boulevards sind für die Feuerwehr frei
UMWEG, M = 1.3, 20      # künftige Nebenstraßen sind um so viel länger als die gerade Linie; Raster in m
STUFEN = [(0, 4, "#2f8f5b"), (4, 6, "#8cc27a"), (6, 8, "#e9d978"), (8, 10, "#eda65a"), (10, 99, "#c8432f")]


def rechnen(s, k, wachen=("Feuerwache", "Feuerwache West"), dazu=()):
    """Minuten ab Alarm auf einem Raster über der Stadt. dazu: weitere Wachen als Punkte."""
    from karte import innen
    from stadt import FENSTER
    x0, y0, b, h = FENSTER; x, y = np.arange(x0, x0 + b, M) + M / 2, np.arange(y0, y0 + h, M) + M / 2; X, Y = np.meshgrid(x, y); ny, nx = X.shape; zu = lambda r: np.vstack([r, r[:1]]); pz = np.c_[X.ravel(), Y.ravel()]
    frei = innen(zu(s["ring"]), X, Y) & ~innen(zu(s["see"]), X, Y); stadt = frei.copy(); alt = {w["id"]: w for w in k["verkehr"]["wege"]}
    for p, d in [(s["fluss"], 34), *[(w["p"], 15) for w in s["gleise"]], *[(z, 15) for z in V._zuege(alt["bahn2"], ~alt["bahn2"]["tunnel"])]]: frei &= (cKDTree(V.gleich(p, 5)).query(pz)[0] > d).reshape(ny, nx)
    frei &= ~innen(zu(s["bahnhof"]["gelaende"]), X, Y); fertig = np.zeros(X.shape, bool)
    for r in (r for v in s["viertel"] if v["name"] in s["gassen"] for r in v["ringe"]): fertig ^= innen(r, X, Y)
    netz = [(w["p"], w["z"], TEMPO[w["art"]]) for w in s["wege"]] + [(alt[i]["p"], alt[i]["z"], TEMPO["land"]) for i in ("uferstrasse", "zubringer", "bergstrasse")]
    for w in k["strassen"]["strassen"]:
        if np.hypot(*(w["p"] - (18700, 42800)).T).min() < 5000 and w["breite"] > 5: netz.append((w["p"], None, TEMPO["land"]))
    fest = len(netz); netz += [(V.gleich(w["netz"], 5), None, w["tempo"]) for e in s["gassen"].values() for w in e["wege"] if w["tempo"]]; netz += [(V.gleich(s["bau"]["einkauf"], 5), None, 20)]; netz += [(w["p"], None, TEMPO["feldweg"]) for w in s["rand"]["wege"]]
    A, B, T = [], [], []; n = nx * ny; pu, hz, off = [], [], n; kmh = lambda v: 60 / 1000 / v      # Minuten je Meter
    for p, z, v in netz:
        gr = s["hoehe"](p); z = gr if z is None else z; i = np.arange(len(p)) + off; A.append(i[:-1]); B.append(i[1:]); T.append(np.hypot(*np.diff(p, axis=0).T) * kmh(v)); pu.append(p); hz.append(np.c_[z, z - gr]); off += len(p)
    pu, hz = np.vstack(pu), np.vstack(hz); e = cKDTree(pu).query_pairs(30, output_type="ndarray"); wer = np.repeat(np.arange(len(netz)), [len(q[0]) for q in netz]); eng = (wer[e] >= fest).any(1); e = e[(~eng | (np.hypot(*(pu[e[:, 0]] - pu[e[:, 1]]).T) < 9)) & (wer[e[:, 0]] != wer[e[:, 1]]) & (np.abs(hz[e[:, 0], 0] - hz[e[:, 1], 0]) < 4)]      # Kreuzungen verschiedener Straßen auf gleicher Höhe
    A.append(e[:, 0] + n); B.append(e[:, 1] + n); T.append(np.hypot(*(pu[e[:, 0]] - pu[e[:, 1]]).T) * kmh(30))
    c, r = ((pu - (x0, y0)) // M).astype(int).T; ok = (c >= 0) & (r >= 0) & (c < nx) & (r < ny) & (np.abs(hz[:, 1]) < 3); j = np.flatnonzero(ok); j = j[frei[r[j], c[j]]]; A.append(j + n); B.append(r[j] * nx + c[j]); T.append(np.full(len(j), .05))      # Abbiegen ins Nebennetz: 3 Sekunden
    nr = np.arange(n).reshape(ny, nx); je = np.where(fertig, kmh(TEMPO["fuss"]), kmh(TEMPO["neben"])) * UMWEG
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = (slice(0, ny - dy), slice(max(0, -dx), nx - max(0, dx))); q = (slice(dy, ny), slice(max(0, dx), nx - max(0, -dx))); m = frei[a] & frei[q]; A.append(nr[a][m]); B.append(nr[q][m]); T.append((np.hypot(dx, dy) * M * (je[a] + je[q]) / 2)[m])
    g = sp.coo_matrix((np.concatenate(T), (np.concatenate(A), np.concatenate(B))), shape=(off, off)).tocsr(); f = [q["mitte"] for q in s["bau"]["plaetze"] if q["name"] in wachen]; breit = wer < fest; start = [int(np.where(breit, np.hypot(*(pu - q).T), 1e9).argmin()) + n for q in (*f, *dazu)]
    z = dijkstra(g, directed=False, indices=start).min(0)[:n].reshape(ny, nx) + AUSRUECKEN; z = np.where(np.isfinite(z), z, np.nan)
    from scipy import ndimage as nd
    i = nd.distance_transform_edt(np.isnan(z), return_distances=False, return_indices=True); voll = z[tuple(i)]      # gesperrte Zellen bekommen den Wert der Nachbarn
    aus = dict(z=np.where(stadt, voll, np.nan), x=x, y=y, wachen=[*f, *dazu]); viertel = {}; gesamt = 0
    for v in s["viertel"]:
        m = np.zeros(X.shape, bool)
        for r_ in v["ringe"]: m ^= innen(r_, X, Y)
        t = voll[m & stadt]; viertel[v["name"]] = dict(mittel=round(float(t.mean()), 1), laengste=round(float(t.max()), 1), anteil=round(float((t <= ZIEL).mean() * 100), 1), streng=round(float((t <= ZIEL - 1.5).mean() * 100), 1), ew=v["ew"])
    q = lambda p: float(voll[int((p[1] - y0) // M), int((p[0] - x0) // M)]); ew = sum(v["ew"] for v in viertel.values()); t = voll[stadt]
    return dict(aus, viertel=viertel, bauten={b_["name"]: round(q(b_["mitte"]), 1) for b_ in s["bau"]["plaetze"]}, flaeche=round(float((t <= ZIEL).mean() * 100), 1), flaeche_streng=round(float((t <= ZIEL - 1.5).mean() * 100), 1), einwohner=round(sum(v["ew"] * v["anteil"] for v in viertel.values()) / ew, 1), einwohner_streng=round(sum(v["ew"] * v["streng"] for v in viertel.values()) / ew, 1), laengste=round(float(t.max()), 1))


def karte(k, e):
    """Blatt Feuerwehr: Minuten ab Alarm in Stufen, in den Koordinaten des Stadtplans."""
    from contourpy import contour_generator
    from stadt import FENSTER, ko, _pf
    from karte import innen
    s = k["stadt"]; x0, y0, b, h = FENSTER; fuss = 1150; o = []; w = o.append; alt = {q["id"]: q for q in k["verkehr"]["wege"]}; X = x0 + 200; y = y0 + h + 260; zu = lambda r: np.vstack([r, r[:1]])
    w(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {b} {h + fuss}" width="{b}" height="{h + fuss}" font-family="Helvetica,Arial,sans-serif" fill="#1a1a1a">\n<!-- Karte Bergsee · Feuerwehr (Entwurf). 1 Einheit = 1 m, Norden oben, gleiche Koordinaten wie auf dem Stadtplan. Erzeugt von feuerwehr.py. -->\n<rect x="{x0}" y="{y0}" width="{b}" height="{h + fuss}" fill="#f4f1ea"/>')
    w(f'<clipPath id="blatt"><rect x="{x0}" y="{y0}" width="{b}" height="{h}"/></clipPath><clipPath id="stadt"><path d="{_pf(s["ring"], True, 1)}"/></clipPath>\n<g clip-path="url(#blatt)"><rect x="{x0}" y="{y0}" width="{b}" height="{h}" fill="#dfe5cd"/>')
    z = e["z"].copy()
    from scipy import ndimage as nd
    z = z[tuple(nd.distance_transform_edt(np.isnan(z), return_distances=False, return_indices=True))]; gen = contour_generator(e["x"], e["y"], nd.gaussian_filter(z, .8), fill_type="OuterOffset"); w('<g clip-path="url(#stadt)" fill-rule="evenodd" stroke="none">')
    for a, c, f in STUFEN:
        d = "".join(_pf(p[i:j], True, 2) for p, off in zip(*gen.filled(a, c)) for i, j in zip(off[:-1], off[1:])); w(f'<!-- {a} bis {c} Minuten ab Alarm --><path fill="{f}" d="{d}"/>')
    w(f'</g><!-- See --><path fill="#6fa6cf" stroke="#1d4668" stroke-width="5" d="{_pf(s["see"], True, 1)}"/><path fill="none" stroke="#2f6b9e" stroke-width="60" d="{_pf(s["fluss"][s["fluss"][:, 1] < 45600], tol=2)}"/>\n<g id="strassen" fill="none" stroke-linejoin="round">')
    for q in k["strassen"]["strassen"]:
        if np.hypot(*(q["p"] - (18700, 42800)).T).min() < 5200: w(f'<!-- {q["nr"]} --><path d="{_pf(q["p"])}" stroke="#55585c" stroke-width="14"/>')
    for q in s["gleise"]: w(f'<!-- {q["name"]} --><path d="{_pf(q["p"])}" stroke="#6b665f" stroke-width="22"/>')
    for q in s["wege"]: w(f'<!-- {q["nr"]} {q["name"]} --><path d="{_pf(q["p"])}" stroke="{"#fffdf6" if q["art"] != "fahr" else "#3a3a3a"}" stroke-width="{dict(boulevard=30, fahr=22, ufer=10)[q["art"]]}"/>')
    for i in ("zubringer", "uferstrasse", "bergstrasse", "autobahn"): q = alt[i]; w(f'<!-- {q["name"]} --><path d="{"".join(_pf(p) for p in V._zuege(q, ~q["tunnel"]))}" stroke="#3a3a3a" stroke-width="30"/><path d="{"".join(_pf(p) for p in V._zuege(q, q["tunnel"]))}" stroke="#3a3a3a" stroke-width="22" stroke-dasharray="40 26"/>')
    w(f'</g><!-- Landgrenze der Stadt --><path fill="none" stroke="#8a1216" stroke-width="18" stroke-dasharray="110 45 18 45" d="{_pf(zu(s["ring"]))}"/>\n<g id="schrift" paint-order="stroke" stroke="#fffdf6" stroke-linejoin="round" text-anchor="middle">')
    ort = {"Hafenviertel": (17300, 41640), "Theaterviertel": (17130, 43740), "Barockviertel": (17860, 43560), "Südviertel": (18560, 44060), "Südrand": (18100, 44700), "Altstadt": (18400, 42950), "Mühlenviertel": (19900, 44110), "Westviertel": (16450, 43600)}
    for v in s["viertel"]: a, c = ort.get(v["name"], v["mitte"]); q = e["viertel"][v["name"]]; w(f'<text x="{a:.0f}" y="{c:.0f}" font-size="96" stroke-width="20" font-weight="700">{v["name"]}</text><text x="{a:.0f}" y="{c + 80:.0f}" font-size="66" stroke-width="14">{ko(q["mittel"])} min, längstens {ko(q["laengste"])}</text>')
    w("</g>" + "".join(f'<!-- Feuerwache --><circle cx="{a:.0f}" cy="{c:.0f}" r="75" fill="#b3121b" stroke="#fff" stroke-width="14"/><text x="{a:.0f}" y="{c + 36:.0f}" font-size="100" font-weight="700" fill="#fff" text-anchor="middle">F</text>' for a, c in e["wachen"]) + f'</g><rect x="{x0 + 8}" y="{y0 + 8}" width="{b - 16}" height="{h - 16}" fill="none" stroke="#2a2622" stroke-width="16"/>')
    w(f'<g id="zeichenerklaerung"><text x="{X}" y="{y}" font-size="230" font-weight="700">Feuerwehr</text><text x="{X}" y="{y + 140}" font-size="96">Karte Bergsee, Entwurf. Minuten ab Alarm von der näheren Wache F, mit {ko(AUSRUECKEN)} Minuten Ausrücken. Wo Straßen fehlen, sind sie geschätzt.</text>')
    for i, (a, c, f) in enumerate(STUFEN): w(f'<rect x="{X + i * 1650}" y="{y + 280}" width="260" height="130" fill="{f}" stroke="#2a2622" stroke-width="5"/><text x="{X + 300 + i * 1650}" y="{y + 380}" font-size="98">{f"{a} bis {c} min" if c < 99 else f"über {a} min"}</text>')
    w(f'<text x="{X}" y="{y + 620}" font-size="98">In 10 Minuten erreichbar: {ko(e["flaeche"], 0)} % der Stadtfläche, dort wohnen {ko(e["einwohner"])} % der Einwohner.</text>'); w("".join(f'<rect x="{b + x0 - 1750 + i * 250}" y="{y - 60}" width="250" height="40" fill="{"#2a2622" if i % 2 == 0 else "#fff"}" stroke="#2a2622" stroke-width="5"/>' for i in range(4)) + "".join(f'<text x="{b + x0 - 1750 + i * 500}" y="{y + 70}" font-size="86" text-anchor="middle">{i * 500 if i else 0}{" m" if i == 2 else ""}</text>' for i in range(3)) + "</g>\n</svg>"); return "\n".join(o)


def werte(e): return {q: e[q] for q in ("flaeche", "flaeche_streng", "einwohner", "einwohner_streng", "laengste", "viertel", "bauten")}
