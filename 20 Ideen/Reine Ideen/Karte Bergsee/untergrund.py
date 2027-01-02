"""Karte Bergsee: Gestein, Boden, Lebensräume und Schutzgebiete, abgeleitet aus dem festgelegten Gelände.

Aufruf: python3 untergrund.py (braucht numpy, scipy, matplotlib). Liest grundlage.npz und ändert Gelände, Höhenlinien, See und Grenzen nicht.
  Karte Bergsee Gestein.svg, Boden.svg, Lebensräume.svg, Schutzgebiete.svg   Themenkarten im Maßstab 1:1 auf demselben Blatt wie Karte Bergsee.svg
  Karte Bergsee Schnitt.svg   Längsschnitt von Nord nach Süd
  Karte Bergsee Tiefe.svg     Tiefenkarte des Sees aus seegrund.py
  Karte Bergsee Landnutzung.svg   Felder, Weiden und Wälder aus landnutzung.py
  Karte Bergsee Bahntunnel.svg    Längsschnitt und Querschnitt des Bahntunnels aus verkehr.py
  Karte Bergsee Verkehr.svg       Straßen, Gleise und Fähren aus verkehr.py
  zahlen.json                 alle Flächen, Höhen und Längen für Kapitel 4 des Natur- und Klimabands
karte.py ruft klassen() auf und legt dieselben Flächen auf die 3D-Ansicht.

Aufbau der Schichten nach dem Vorbild Alpen und Alpenvorland, hier von Norden (Kern des Gebirges) nach Süden (Vorland):
Granit und Gneis, darauf Kalk mit Mergelschiefer, überschoben auf Flysch, überschoben auf Molasse, die am Gebirgsrand steil steht und weiter südlich flach liegt.
Alle Lagen stehen in SCHICHT; eine Grenze mit Neigung wandert mit der Höhe, so wie eine schräge Schichtfläche das Gelände schneidet.
"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import gelaende as G, seegrund

HIER = Path(__file__).parent; DX, SEE, W, H = G.DX, G.SEE, G.BREITE, G.HOEHE; START = 20261231
# Schichtgrenze: Lage auf Seehöhe in m vom Nordrand, Verschiebung nach Süden je Höhenmeter (negativ = nach Norden)
SCHICHT = dict(kalk=(14500, -.9), flysch=(27500, 1.2), molasse=(32500, 1.2), flach=(42500, .6))
GRANIT = (7600, 3300)          # Mitte und halbe Breite des Granitkerns
VERSATZ = 650                  # die Störung im Seetal verschiebt die Westseite um 2 x VERSATZ nach Norden
FIRNLINIE = 2950               # Höhe, auf der im Jahr so viel Schnee fällt, wie schmilzt

# Klassen: Kürzel, Name, Farbe. Reihenfolge = Zeichenfolge
GESTEIN = [("granit", "Granit", "#d98c86"), ("gneis", "Gneis und Glimmerschiefer", "#c9a3ad"), ("kalk", "Kalk", "#9db6cf"), ("mergel", "Mergelschiefer", "#77707f"), ("flysch", "Flysch (Sandstein und Tonschiefer)", "#a9a277"),
           ("nagelfluh", "Nagelfluh", "#c07a52"), ("sandstein", "Sandstein und Mergel", "#dcb98d"), ("schutt", "Hangschutt", "#cbbfa2"), ("moraene", "Moräne", "#d8c38c"), ("schotter", "Talschotter", "#f1e7a6"),
           ("faecher", "Schwemmfächer der Bäche", "#e2b483"), ("aue", "Auenablagerungen", "#e6cf6e"), ("seeton", "Seeton", "#bcd2b4"), ("torf", "Torf", "#7d6a4a"), ("eis", "Gletscher und Firn", "#ffffff"), ("see", "See", "#2f6b9e")]
BODEN = [("roh", "Fels und Rohboden", "#cfcbc6"), ("ranker", "Ranker", "#a98f8f"), ("podsol", "Podsol", "#b56f5c"), ("rendzina", "Rendzina", "#93abc6"), ("pararendzina", "Pararendzina", "#c3cfa0"), ("braunerde", "Braunerde", "#b98a58"),
         ("parabraunerde", "Parabraunerde", "#d9b36c"), ("pseudogley", "Pseudogley", "#a7a36e"), ("gley", "Gley", "#8fb3a4"), ("aue", "Auenboden", "#e6cf6e"), ("moor", "Niedermoor", "#6f5b45"), ("eis", "Gletscher und Firn, ohne Boden", "#ffffff"), ("see", "See", "#2f6b9e")]
LEBEN = [("fels", "Fels und Geröll", "#b9b4ac"), ("matten", "Matten und Almen", "#b9c178"), ("nadel", "Nadelwald", "#40644c"), ("misch", "Bergmischwald", "#5f8a4a"), ("laub", "Buchen- und Laubwald", "#86aa5c"), ("offen", "Wiesen, Weiden und Felder", "#dbe0a6"),
         ("auwald", "Auwald und Auwiesen", "#5fa58a"), ("moor", "Moor und Nasswiesen", "#9a7f9f"), ("eis", "Gletscher und Firn", "#ffffff"), ("see", "See", "#2f6b9e")]
SCHUTZ = [("ohne", "ohne Schutz (Gemeindegebiete)", "#e9ddc9"), ("lsg", "Landschaftsschutzgebiet", "#c9d8a4"), ("nsg", "Naturschutzgebiet", "#e0a24f"), ("np", "Nationalpark", "#6f9a63")]
ZONEN = [("tal", "Tal"), ("see", "See mit Ufer und Inseln"), ("huegel", "Hügelland"), ("wald", "Gebirge, Waldstufe"), ("alm", "Gebirge, Almen"), ("hoch", "Gebirge, Fels und Eis")]
nr = lambda liste: {k: i for i, (k, *_) in enumerate(liste)}
Q, B, L, S = nr(GESTEIN), nr(BODEN), nr(LEBEN), nr(SCHUTZ)
X, Y = np.meshgrid(np.arange(W // DX + 1) * float(DX), np.arange(H // DX + 1) * float(DX))
GEWICHT = np.outer(np.r_[.5, np.ones(H // DX - 1), .5], np.r_[.5, np.ones(W // DX - 1), .5]) * DX * DX / 1e6      # km² je Rasterpunkt, am Blattrand halb


def putzen(k, klein=5, fest=()):
    """Flecken unter klein Rasterpunkten gehen in der Umgebung auf."""
    k = k.copy(); weg = np.zeros(k.shape, bool)
    for c in np.unique(k):
        if c in fest: continue
        l, n = nd.label(k == c); weg |= (np.bincount(l.ravel(), minlength=n + 1) < klein)[l] & (l > 0)
    q = np.where(np.isin(k, list(fest)) | weg, True, False); ij = nd.distance_transform_edt(q, return_distances=False, return_indices=True); k[weg] = k[tuple(ij)][weg]; return k


def stoerung_x(y): return np.interp(y, [0, 9000, *G.MITTE[:, 1], 50000, 60000], [14300, 15000, *G.MITTE[:, 0], 19300, 20100])


def gletscher(g):
    """Eis fließt vom Überschuss über der Firnlinie talab, bis es aufgezehrt ist."""
    h = g["h"]; r = G.RAND // DX; ny, nx = h.shape; ziel = g["ziel"]; fluss = np.clip((h - FIRNLINIE) / 600, -2.6, 1).ravel() * 1.0
    for k in np.argsort(-h, axis=None).tolist():
        if fluss[k] <= 0: continue
        i, j = divmod(k, nx); a, b = divmod(int(ziel[i + r, j + r]), G.NX); a -= r; b -= r
        if 0 <= a < ny and 0 <= b < nx and (a, b) != (i, j): fluss[a * nx + b] += fluss[k]
    f = fluss.reshape(h.shape); gy, gx = np.gradient(h, DX); s = np.hypot(gx, gy); eis = (f > 45) & (h > 2150)
    for _ in range(6):      # Zungen füllen den Talgrund, je mehr Eis, desto breiter
        n = nd.maximum_filter(np.where(eis, h + np.clip(f, 0, 600) * .22, 0), 3); eis |= (n > h) & (h > 2150)
    firn = (h > FIRNLINIE + 80) & (nd.gaussian_filter(s, 1) < .80 + .05 * (h > 3400)); k = nd.binary_opening(nd.gaussian_filter((eis | firn).astype(float), .8) > .5, iterations=1); l, n = nd.label(k)
    return (np.bincount(l.ravel(), minlength=n + 1) >= 12)[l] & (l > 0)


def klassen(g, orte):
    """Alle Themen als Klassenraster 100 m, dazu die Schichtgrenzen als Felder."""
    h, A, wasser = g["h"], g["A"], g["wasser"]; zz = np.random.default_rng(START); ra = lambda w: G.rauschen(zz, w, form=h.shape)
    n9, n3, n1, m2, m1, w1 = ra(9000), ra(3000), ra(1100), ra(2400), ra(900), ra(1500)
    gy, gx = np.gradient(np.where(wasser, SEE, h), DX); s = np.hypot(gx, gy); sg = nd.gaussian_filter(s, 1.5); hohl = nd.gaussian_laplace(np.where(wasser, SEE, h), 2.5); hohl = np.clip(hohl / np.percentile(np.abs(hohl), 90), -1.5, 1.5)      # positiv = Mulde
    hs = nd.gaussian_filter(np.where(wasser, SEE, h), 1.5); v = Y + 750 * n9 + 260 * n3 + np.where(X < stoerung_x(Y), VERSATZ, -VERSATZ); feld = {k: v - (a + (hs - SEE) * b) for k, (a, b) in SCHICHT.items()}
    # --- Festgestein ---
    fels = np.where(np.abs(v - GRANIT[0] + 300 * n1) < GRANIT[1], Q["granit"], Q["gneis"])
    falte = np.sin((v + 1.0 * hs) / 3300 * 2 * np.pi + .7 * n9) + .45 * hohl; fels = np.where(feld["kalk"] > 0, np.where(falte > .72, Q["mergel"], Q["kalk"]), fels)
    fels = np.where(feld["flysch"] > 0, Q["flysch"], fels); rippe = np.sin((v - .9 * hs) / 1700 * 2 * np.pi + .6 * n9) - .5 * hohl
    fels = np.where(feld["molasse"] > 0, np.where(rippe > .1, Q["nagelfluh"], Q["sandstein"]), fels); fels = np.where(feld["flach"] > 0, np.where(hs + 45 * n3 > 1010, Q["nagelfluh"], Q["sandstein"]), fels)
    # --- Talboden, Hügel, Lockergestein ---
    f = g["fluss"]; land = ~wasser; ufer = np.where(wasser, 0, nd.distance_transform_edt(land) * DX); fz = np.interp(Y, f[:, 1], SEE - .5 - np.r_[0, np.cumsum(np.hypot(*np.diff(f, axis=0).T))] * .0021); ueber = h - np.where(Y > 42300, fz, SEE)
    fi, fj = np.round(f[:, 1] / DX).astype(int), np.round(f[:, 0] / DX).astype(int); ok = (fi >= 0) & (fi < h.shape[0]); fl = np.zeros(h.shape, bool); fl[fi[ok], fj[ok]] = True; fl &= land; zumfluss = nd.distance_transform_edt(~fl) * DX
    inselland = land & g["insel"]; eben = land & ~inselland & (sg < .085) & (ueber < 75) & (Y > 24000); eben = nd.binary_closing(eben, iterations=2) & land & ~inselland; l, n = nd.label(eben); eben = (np.bincount(l.ravel(), minlength=n + 1) >= 40)[l] & (l > 0)
    liste = [(16013, 54317, 1150, 560, 230), (19599, 57343, 950, 480, 165), (20395, 53304, 820, 430, 200), (22172, 49321, 760, 380, 125), (17088, 52330, 700, 400, 150), (16268, 57182, 620, 330, 95), (20941, 55207, 560, 300, 115), (15813, 50404, 480, 270, 75), (18244, 47817, 420, 260, 85)]
    kuppe = np.zeros(h.shape)
    for a, b, lang, breit, hoch in liste: kuppe = np.maximum(kuppe, np.where(np.hypot(X - a, Y - b) < lang + 150, (h - np.median(h[eben & (np.hypot(X - a, Y - b) < 2200)])) / hoch, 0))
    k = fels.copy(); steil9 = nd.maximum_filter(sg, 7); schutt = land & (h > 850) & (hohl > .25) & (sg > .38) & (sg < .80) & (steil9 > sg + .05) & (m1 > -.7) & (Y < 34000); k[schutt] = Q["schutt"]
    mor = land & (sg < .235 + .03 * m2) & (h < 1150) & (Y > 24000) & (m2 + .7 * hohl > -.75); k[mor] = Q["moraene"]; k[inselland & (h < SEE + 26 + 8 * m1)] = Q["moraene"]
    k[eben] = Q["schotter"]; hu = kuppe > .10; k[hu] = Q["moraene"]; k[kuppe > .62] = Q["nagelfluh"]
    bach = land & (A > 5) & ~fl; mund = np.argwhere(bach & nd.binary_dilation(eben & (nd.distance_transform_edt(eben) > 1), iterations=1) & ~(eben & (nd.distance_transform_edt(eben) > 3)))
    fae = np.zeros(h.shape, bool)
    for i, j in mund: fae |= np.hypot(X - j * DX, Y - i * DX) < min(700, 170 * A[i, j] ** .45) * (1 + .18 * w1)
    for a, b, r in G.FAECHER: fae |= np.hypot(X - a, Y - b) < r * (1 + .10 * w1)
    k[fae & eben & (sg < .085) & ~hu] = Q["faecher"]
    tief = eben & ~hu; k[tief & (ufer < 430 + 170 * w1) & (h < SEE + 9) & (Y > 38500)] = Q["seeton"]
    aue = tief & (Y > 42000) & ((zumfluss < 420 + 130 * w1) & (ueber < 9)); k[aue] = Q["aue"]; nebenaue = tief & (nd.distance_transform_edt(~(bach & (A > 18))) * DX < 150) & (ueber < 25) & (k == Q["schotter"]); k[nebenaue] = Q["aue"]
    nass = tief & np.isin(k, [Q["schotter"], Q["seeton"]]) & (sg < .03) & (m2 > 1.4) & (zumfluss > 500); k[nass] = Q["torf"]
    eis = gletscher(g); k[eis & land] = Q["eis"]; k[wasser] = Q["see"]; k = putzen(k, 6, (Q["see"],))
    # --- Zonen ---
    berg = land & ~inselland & (nd.gaussian_filter(np.clip(feld["flysch"], -3000, 3000), 4) < 0); tal = eben & ~berg; tal |= hu; tal = nd.binary_fill_holes(tal | wasser) & ~berg; seezone = wasser | inselland | (land & ~berg & (ufer <= 300) & (h < SEE + 40))
    zone = np.full(h.shape, 2); zone[tal] = 0; zone[berg] = 3; zone[seezone & ~berg] = 1; zone[wasser | inselland] = 1; grenzealm = 1950 + 60 * m2; zone[berg & (h > grenzealm)] = 4; zone[berg & ((h > 2550 + 70 * m2) | eis)] = 5; zone = putzen(zone, 25, ())
    # --- Boden ---
    b = np.full(h.shape, B["braunerde"]); ist = lambda *n: np.isin(k, [Q[q] for q in n]); wand = (sg > .86 + .03 * m1) & (h > 1300) | (h > 2600 + 80 * m2); wand |= (sg > .90) & (hohl < -.4)
    b[ist("granit", "gneis")] = B["ranker"]; b[ist("granit", "gneis") & (h < 2150 + 60 * m1) & (sg < .80 + .04 * n1)] = B["podsol"]
    b[ist("kalk")] = B["rendzina"]; b[ist("kalk") & (sg < .52) & (h < 1500)] = B["braunerde"]; b[ist("mergel")] = B["pararendzina"]; b[ist("mergel") & (sg < .60)] = B["pseudogley"]
    b[ist("flysch")] = np.where(sg < .47 + .05 * n1, B["pseudogley"], B["braunerde"])[ist("flysch")]; b[ist("nagelfluh", "sandstein")] = np.select([sg > .37 + .04 * n1, (hohl > .75) & (sg < .30), sg < .15], [B["pararendzina"], B["pseudogley"], B["parabraunerde"]], B["braunerde"])[ist("nagelfluh", "sandstein")]
    b[ist("schutt")] = np.select([feld["flysch"] > 0, feld["kalk"] > 0], [B["braunerde"], B["rendzina"]], B["ranker"])[ist("schutt")]; b[ist("moraene")] = np.select([(hohl > .55) & (sg < .22), sg < .15], [B["pseudogley"], B["parabraunerde"]], B["braunerde"])[ist("moraene")]; b[ist("schotter")] = B["parabraunerde"]; b[ist("schotter") & (ueber < 6) & (hohl > .02)] = B["gley"]
    b[ist("faecher")] = B["pararendzina"]; b[ist("faecher") & (ufer > 700)] = B["braunerde"]; b[ist("aue")] = B["aue"]; b[ist("seeton")] = B["gley"]; b[wand & ~eis] = B["roh"]; b[ist("torf")] = B["moor"]; b[ist("eis")] = B["eis"]; b[ist("see")] = B["see"]; b = putzen(b, 6, (B["see"], B["eis"]))
    # --- Lebensräume (natürlicher und bäuerlicher Zustand; Orte sind erst als Grenze festgelegt) ---
    wald = (sg > .20 + .045 * m1) | (hohl > .9) & (sg > .12); e = np.full(h.shape, L["offen"]); e[land & wald] = L["laub"]; e[land & wald & (h > 850 + 50 * n1)] = L["misch"]; e[land & wald & (h > 1350 + 60 * n1)] = L["nadel"]; e[land & (kuppe > .22)] = L["laub"]; e[eben & (m1 + .5 * m2 > 1.75) & (kuppe < .1)] = L["laub"]
    lichtung = land & wald & (h < 1500) & (sg < .42) & (m1 > 1.15) & (Y > 26000); e[lichtung] = L["offen"]; e[inselland & (m1 > -.6)] = L["laub"]; e[land & (h > grenzealm)] = L["matten"]; e[land & ((b == B["roh"]) & (h > 1300) | (h > 2550 + 70 * m2))] = L["fels"]
    e[ist("aue")] = L["auwald"]; e[ist("torf")] = L["moor"]; e[ist("seeton") & (ufer < 180)] = L["moor"]; e[ist("eis")] = L["eis"]; e[wasser] = L["see"]; e = putzen(e, 6, (L["see"], L["eis"]))
    # --- Schutz ---
    from karte import innen
    ort = np.zeros(h.shape, bool)
    for o in orte: ort |= innen(o[4], X, Y)
    p = np.full(h.shape, S["lsg"]); p[berg | (wasser & (feld["flysch"] < 0))] = S["np"]; p[ist("aue", "torf")] = S["nsg"]; p[(e == L["moor"])] = S["nsg"]; p[inselland & ~ort] = S["nsg"]; p[land & ort] = S["ohne"]; p[ort & np.isin(e, [L["auwald"], L["moor"]])] = S["nsg"]; p = putzen(p, 6, ())
    # --- Quellen: wo Wasser aus dem Kalk auf Mergelschiefer oder Flysch trifft und austritt ---
    dicht = np.isin(fels, [Q["mergel"], Q["flysch"]]); oben = nd.maximum_filter(np.where(fels == Q["kalk"], h, 0), 3) > h; w = np.where(dicht & oben & land & ~eis & (h < 2300) & (h > 650), hohl + .4 * np.log10(A + .01), -9); quellen = []
    for n in np.argsort(-w, axis=None):
        i, j = divmod(int(n), h.shape[1])
        if w[i, j] < .2 or len(quellen) == 30: break
        if 5 < j < 355 and 5 < i and all(np.hypot(i - a, j - c) > 24 for a, c in quellen): quellen.append((i, j))
    return dict(quellen=[(j * DX, i * DX, float(h[i, j])) for i, j in sorted(quellen)], gestein=k, fels=fels, boden=b, leben=e, schutz=p, zone=zone, feld=feld, hang=s, ort=ort)


# ---- Karten ----
def ko(v, n=1): return f"{v:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
def km2(raster, n, wo=None): return np.bincount(raster.ravel(), (GEWICHT if wo is None else GEWICHT * wo).ravel(), n)


def schichtflaechen(k, x, y, namen, einheit, nah=.7, tol=8, klein=30000):
    """Klassenraster als Flächen ohne Lücken: jede Farbe liegt auf der vorigen, gemeinsame Ränder sind dieselbe Linie."""
    from contourpy import contour_generator, FillType
    from karte import flaechen
    aus = []
    for i, (kurz, name, f, *_) in enumerate(namen):
        m = k >= i
        if not (k == i).any(): continue
        if m.all(): d = f"M{x[0]:.0f},{y[0]:.0f}H{x[-1]:.0f}V{y[-1]:.0f}H{x[0]:.0f}z"
        else: d = flaechen(contour_generator(x, y, nd.gaussian_filter(m.astype(float), nah), fill_type=FillType.OuterOffset), .5, 9, tol, klein)
        aus.append(f'<!-- {name}{einheit(i)}; darüber liegen die folgenden Flächen -->\n<path id="{kurz}" fill="{f}" fill-rule="evenodd" d="{d}"/>')
    return "\n".join(aus)


def grundkarte():
    """Teile der festgelegten Karte unverändert übernehmen: Schummerung, Höhenlinien, Gewässer, Ortsgrenzen, Schrift."""
    s = (HIER / "Karte Bergsee.svg").read_text(encoding="utf-8"); t = {}
    for a, b in [("schummerung", "hoehenlinien"), ("hoehenlinien", "gewaesser"), ("gewaesser", "inselnamen"), ("ortsgrenzen", "schrift")]: t[a] = s[s.index(f'<g id="{a}"'):s.index(f'<g id="{b}"')]
    t["schrift"] = s[s.index('<g id="schrift"'):s.index("<!-- Blattrahmen")].rstrip().removesuffix("</g>"); return t


def themenkarte(titel, unter, k, namen, teile, linien="", muster=(), schummer=.75, detail="", fl=None, oben=""):
    import re
    fl = km2(k, len(namen)) if fl is None else fl; reihen = -(-(len(namen) + len(muster)) // 3); fuss = 4300 + 900 * reihen; o = []; w = o.append; x, y = X[0], Y[:, 0]
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H + fuss}" viewBox="0 0 {W} {H + fuss}" font-family="Helvetica,Arial,sans-serif">')
    w(f"""<!-- Karte Bergsee · {titel} (Entwurf)
Maßstab 1 : 1 — 1 Einheit = 1 m. Blatt {W // 1000} x {H // 1000} km, darunter Zeichenerklärung. Norden oben, Nullpunkt oben links.
Themenkarte auf Karte Bergsee.svg; Höhenlinien, See, Bäche und Ortsgrenzen sind von dort übernommen. Raster 100 m, Flecken unter 6 ha gehen in der Umgebung auf.
Erzeugt von untergrund.py. -->""")
    w(f'<rect width="{W}" height="{H + fuss}" fill="#f4f1ea"/>\n<clipPath id="blatt"><rect width="{W}" height="{H}"/></clipPath>\n<g clip-path="url(#blatt)">\n<g id="{titel.split()[0].lower()}">')
    w(schichtflaechen(k, x, y, namen, lambda i: f", {ko(fl[i])} km²") + ("\n" + detail if detail else "")); w(f'</g>\n<g opacity="{schummer}">{teile["schummerung"]}</g>\n{teile["hoehenlinien"].replace("""stroke-opacity=".45""", """stroke-opacity=".3""")}\n{linien}\n{teile["gewaesser"]}\n' + re.sub(r'fill-opacity="\.13"', 'fill-opacity="0"', teile["ortsgrenzen"]) + oben + teile["schrift"])
    w(f'</g>\n<!-- Blattrahmen -->\n<rect x="30" y="30" width="{W - 60}" height="{H - 60}" fill="none" stroke="#2a2622" stroke-width="60"/>\n<g id="zeichenerklaerung" fill="#1a1a1a">')
    y0 = H + 1500; w(f'<text x="1000" y="{y0}" font-size="1150" font-weight="700">{titel}</text><text x="1000" y="{y0 + 850}" font-size="520">{unter}</text>')
    for i, (_, name, f, *_) in enumerate(namen):
        a, b = 1000 + (i % 3) * 11400, y0 + 1650 + (i // 3) * 900; w(f'<rect x="{a}" y="{b}" width="900" height="560" fill="{f}" stroke="#2a2622" stroke-width="24"/><text x="{a + 1100}" y="{b + 450}" font-size="470">{name}, {ko(fl[i])} km²</text>')
    for i, (zeichen, name) in enumerate(muster, len(namen)):
        a, b = 1000 + (i % 3) * 11400, y0 + 1650 + (i // 3) * 900; w(f'<g transform="translate({a} {b + 280})">{zeichen}</g><text x="{a + 1100}" y="{b + 450}" font-size="470">{name}</text>')
    yl = y0 + 1950 + reihen * 900; w("<!-- Maßstabsleiste 10 km -->" + "".join(f'<rect x="{1000 + i * 2000}" y="{yl}" width="2000" height="220" fill="{"#2a2622" if i % 2 == 0 else "#fff"}" stroke="#2a2622" stroke-width="30"/>' for i in range(5)) + f'<text x="11300" y="{yl + 230}" font-size="470">10 km</text>')
    w(f'<!-- Nordpfeil -->\n<path d="M33600,{y0 + 700}l-420,280l420,-1500l420,1500z" fill="#2a2622"/><text x="34200" y="{y0 - 100}" font-size="620" font-weight="700">N</text></g>\n</svg>'); return "\n".join(o)


STRICH = dict(ueber='fill="none" stroke="#4a1f5c" stroke-width="80"', quer='fill="none" stroke="#1a1a1a" stroke-width="70" stroke-dasharray="520 260"')
NAME_GRENZE = dict(flysch="Überschiebung, Kalk auf Flysch", molasse="Überschiebung, Flysch auf Molasse", flach="Überschiebung, steile auf flache Molasse")


def stoerungen(k, see):
    """Überschiebungen als Linien mit Zacken auf der überschobenen Seite (Norden), die Seitenverschiebung im Seetal gestrichelt."""
    from contourpy import contour_generator, LineType
    from karte import duenn, laenge, pfad
    frei = nd.binary_dilation(np.isin(k["gestein"], [Q["schotter"], Q["aue"], Q["see"], Q["seeton"], Q["torf"]]), iterations=1); o = []; lang = {}
    for q, name in NAME_GRENZE.items():
        l = [duenn(r, 25) for r in contour_generator(X[0], Y[:, 0], np.where(frei, np.nan, nd.gaussian_filter(k["feld"][q], 1.5)), line_type=LineType.Separate).lines(0) if laenge(r) > 1800]; lang[q] = sum(map(laenge, l)) / 1000; d = "".join(map(pfad, l)); z = ""
        for r in l:
            t = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]
            for m in np.arange(700, t[-1] - 300, 1500):
                a, b = [np.array([np.interp(m + e, t, r[:, 0]), np.interp(m + e, t, r[:, 1])]) for e in (-150, 150)]; n = np.array([-(b - a)[1], (b - a)[0]]); n = n if n[1] < 0 else -n; n = n / (np.hypot(*n) + 1e-9) * 260; c = (a + b) / 2 + n; z += f"M{a[0]:.0f},{a[1]:.0f}L{c[0]:.0f},{c[1]:.0f}L{b[0]:.0f},{b[1]:.0f}z"
        o.append(f'<!-- {name}, {ko(lang[q])} km an der Oberfläche, Zacken auf der überschobenen Seite -->\n<path {STRICH["ueber"]} d="{d}"/><path fill="#4a1f5c" d="{z}"/>')
    y = np.arange(0, H + 1, 300.); p = duenn(np.c_[stoerung_x(y), y], 20); lang["quer"] = laenge(p) / 1000
    o.append(f'<!-- Seitenverschiebung im Seetal, Westseite {2 * VERSATZ / 1000:.1f} km nach Norden versetzt, unter See und Talboden verdeckt -->\n<path {STRICH["quer"]} d="{pfad(p)}"/>'); return '<g id="stoerungen">' + "\n".join(o) + "</g>", lang


# ---- Längsschnitt ----
def schnittlinie(g, y):
    """Vom Nordrand über den höchsten Berg, durch die tiefsten Stellen des Sees, dann neben dem Fluss durch Stadt und Tal."""
    f = g["fluss"]; zy = [0, 9500, 14000]; zx = [21600, 21600, 17600]
    for j in range(180, 412, 3): zx.append(float((np.where(g["wasser"][j], g["h"][j], 1e4) + .03 * np.abs(X[0] - zx[-1])).argmin() * DX)); zy.append(j * DX)
    for b in range(43000, H + 1, 1000): zy.append(b); zx.append(float(np.interp(b, f[:, 1], f[:, 0])) + 250)
    return nd.gaussian_filter1d(np.interp(y, zy, zx), 5)


FUELLUNG = ([16800, 19500, 24000, 30000, 36000, 40000, 44000, 52000, 60000], [0, 60, 160, 150, 180, 260, 240, 170, 110])      # Mächtigkeit des Lockergesteins unter Seegrund und Talboden


def schnitt(g, k):
    from karte import pfad, duenn
    y = np.arange(0, H + 1, 50.); x = schnittlinie(g, y); hol = lambda f, o=1: nd.map_coordinates(f, [y / DX, x / DX], order=o, mode="nearest"); hh = hol(g["h"], 1); nass = nd.binary_closing(hol(g["wasser"].astype(float)) > .5, iterations=5); tal = hol(np.isin(k["gestein"], [Q[q] for q in ("schotter", "aue", "seeton", "torf", "faecher", "see")]).astype(float)) > .5; hh = np.where(nass, np.minimum(nd.gaussian_filter1d(hh, 4), SEE), hh)
    vv = hol(k["feld"]["kalk"]) + SCHICHT["kalk"][0] + (hol(nd.gaussian_filter(np.where(g["wasser"], SEE, g["h"]), 1.5)) - SEE) * SCHICHT["kalk"][1]; vv = nd.gaussian_filter1d(vv, 12)
    def raster(z):
        yy, zz = np.meshgrid(y, z); v = np.broadcast_to(vv, yy.shape); fe = {q: v - (a + (zz - SEE) * b) for q, (a, b) in SCHICHT.items()}; c = np.where(np.abs(v - GRANIT[0]) < GRANIT[1] + (SEE - zz) * .35, Q["granit"], Q["gneis"])
        c = np.where(fe["kalk"] > 0, np.where(np.sin((v + zz) / 3300 * 2 * np.pi) > .72, Q["mergel"], Q["kalk"]), c); c = np.where(fe["flysch"] > 0, Q["flysch"], c); c = np.where(fe["molasse"] > 0, np.where(np.sin((v - .9 * zz) / 1700 * 2 * np.pi) > .1, Q["nagelfluh"], Q["sandstein"]), c); c = np.where(fe["flach"] > 0, Q["sandstein"], c)
        m = np.where(nass | tal, np.interp(y, *FUELLUNG), 0); m = nd.gaussian_filter1d(m, 6); t = hh - zz; c = np.where((t < m), Q["seeton"], c); c = np.where((t < m) & (t > m - np.minimum(25, m * .3)), Q["moraene"], c); c = np.where((t < m) & (t < 35) & ~nass & (y > 41000), Q["schotter"], c); return c
    o = []; w = o.append; BR, HO = 64000, 27400; ox = 3000
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{BR}" height="{HO}" viewBox="0 0 {BR} {HO}" font-family="Helvetica,Arial,sans-serif">\n<!-- Karte Bergsee · Längsschnitt von Norden nach Süden (Entwurf). Oben Maßstab 1 : 1, 1 Einheit = 1 m, nicht überhöht; unten das Seebecken, Höhen sechsfach. Erzeugt von untergrund.py. -->\n<rect width="{BR}" height="{HO}" fill="#f4f1ea"/>')
    w(f'<text x="{ox}" y="1500" font-size="1150" font-weight="700">Längsschnitt</text><text x="{ox}" y="2350" font-size="560">Vom Nordrand über den höchsten Berg, durch See und Stadt bis zum Südrand. Höhen und Längen im selben Maßstab.</text>'); oben = 8000
    def feld(name, y0, y1, z0, z1, dz, fak, dx, dy):
        z = np.arange(z0, z1 + 1, dz); c = raster(z); i = (y >= y0) & (y <= y1); py = dy - z * fak; w(f'<!-- {name} -->\n<clipPath id="{name}"><path d="{pfad(np.vstack([np.c_[dx + y[i] - y0, dy - hh[i] * fak], [[dx + y1 - y0, dy - z0 * fak], [dx, dy - z0 * fak]]]), True)}"/></clipPath>\n<g clip-path="url(#{name})">')
        w(schichtflaechen(c[::-1][:, i], dx + y[i] - y0, py[::-1], GESTEIN, lambda i: "", nah=.6, tol=6, klein=4000)); w("</g>")
        s = np.flatnonzero(nass & i); w(f'<!-- See, Spiegel {SEE:.0f} m, im Schnitt bis {SEE - hh[s].min():.0f} m tief -->\n<path fill="#2f6b9e" d="{pfad(np.vstack([np.c_[dx + y[s] - y0, dy - hh[s] * fak], [[dx + y[s[-1]] - y0, dy - SEE * fak], [dx + y[s[0]] - y0, dy - SEE * fak]]]), True)}"/><path fill="none" stroke="#2a2622" stroke-width="40" d="{pfad(np.c_[dx + y[i] - y0, dy - np.minimum(hh[i], z1) * fak])}"/>')
        for zz in range(int(np.ceil(z0 / (1000 if fak == 1 else 200))) * (1000 if fak == 1 else 200), z1 + 1, 1000 if fak == 1 else 200): w(f'<path d="M{dx - 200},{dy - zz * fak:.0f}h200" stroke="#2a2622" stroke-width="30"/><text x="{dx - 300}" y="{dy - zz * fak + 160:.0f}" font-size="450" text-anchor="end">{ko(zz, 0)}</text>')
    feld("schnitt", 0, H, -2000, 5000, 50, 1, ox, oben + 200); feld("becken", 17000, H, 0, 1000, 10, 6, ox, 20500)
    t = lambda a, b, s, an="middle", gr=520, m="": w(f'<text x="{a:.0f}" y="{b:.0f}" font-size="{gr}" text-anchor="{an}" {m}>{s}</text>'); i0 = int(hh.argmax()); t(ox + y[i0], oben + 200 - hh[i0] - 250, f"{ko(hh[i0], 0)} m"); t(ox + 29500, 7000, "See"); t(ox + 44300, 7000, "Stadt"); t(ox + 54000, 7000, "Tal"); t(ox + 200, 5400, "Norden", "start"); t(ox + H, 7000 - 700, "Süden", "end")
    t(ox, 13000, "Seebecken und Tal, Höhen sechsfach überhöht", "start", 700, 'font-weight="700"'); t(ox + 12500, 20500 - 6 * 700, "See"); t(ox + 27300, 20500 - 6 * 700, "Stadt"); t(ox + 37000, 20500 - 6 * 700, "Tal")
    da = [q for q in GESTEIN if q[0] in ("granit", "gneis", "kalk", "mergel", "flysch", "nagelfluh", "sandstein", "moraene", "schotter", "seeton", "see")]
    for i, (_, n, f) in enumerate(da): a, b = ox + (i % 4) * 14500, 21700 + (i // 4) * 900; w(f'<rect x="{a}" y="{b}" width="900" height="560" fill="{f}" stroke="#2a2622" stroke-width="24"/>'); t(a + 1100, b + 450, n, "start", 500)
    w(f'<!-- Maßstabsleiste 10 km -->' + "".join(f'<rect x="{ox + i * 2000}" y="25000" width="2000" height="220" fill="{"#2a2622" if i % 2 == 0 else "#fff"}" stroke="#2a2622" stroke-width="30"/>' for i in range(5))); t(ox + 10300, 25230, "10 km. Zahlen am Rand: Höhe über dem Meer in Metern.", "start", 500); w("</svg>"); return "\n".join(o)


# ---- Zahlen ----
STATIONEN = dict(hoehe=[577, 1321, 1980, 3580], jahr=[9.3, 6.0, 2.3, -6.7], januar=[0, -1.2, -4.5, -12.5], juli=[18.6, 14.5, 10.2, .4])      # Mittel 1991 bis 2020: Interlaken, Adelboden (Jahr aus Tageshöchst- und Tiefstwerten geschätzt), Grimsel Hospiz, Jungfraujoch
REGEN = ([577, 1321, 1980, 3000], [1178, 1303, 1834, 2300])


def messen(g, k, lang):
    h = g["h"]; z = {}; zo = k["zone"]; land = ~g["wasser"]; q = lambda m, p: [round(float(v)) for v in np.percentile(h[m], p)]
    z["zonen"] = {n: dict(km2=round(float(GEWICHT[zo == i].sum()), 1), hoehe=q((zo == i) & land, [0, 50, 100]), hang=round(float(np.median(k["hang"][(zo == i) & land])) * 100), steil=round(100 * float((k["hang"][(zo == i) & land] > .3).mean()), 1)) for i, (_, n) in enumerate(ZONEN)}
    for thema, liste in (("gestein", GESTEIN), ("boden", BODEN), ("leben", LEBEN), ("schutz", SCHUTZ)): z[thema] = {n: [round(float(v), 1) for v in (*[km2(k[thema], len(liste), zo == j)[i] for j in range(len(ZONEN))], km2(k[thema], len(liste))[i])] for i, (_, n, *_) in enumerate(liste)}
    z["fels_unter_eis"] = {GESTEIN[i][1]: round(float(v), 1) for i, v in enumerate(km2(k["fels"], len(GESTEIN), k["gestein"] == Q["eis"])) if v > .05}; z["hoehenlage"] = {n: q(k["leben"] == i, [5, 50, 95]) for i, (_, n, *_) in enumerate(LEBEN) if i != L["see"]}
    z["klima"] = {n: {a: round(float(np.interp(v["hoehe"][1], STATIONEN["hoehe"], STATIONEN[a])), 1) for a in ("jahr", "januar", "juli")} | dict(regen=round(float(np.interp(v["hoehe"][1], *REGEN)) / 50) * 50) for n, v in z["zonen"].items()}
    f = g["fluss"]; f = f[(f[:, 1] <= H) & (f[:, 1] > 42000)]; z["quellen"] = k["quellen"]; z["stoerungen"] = {a: round(b, 1) for a, b in lang.items()}; z["see"] = seegrund.werte(); eis, n = nd.label(k["gestein"] == Q["eis"]); z["eisfelder"] = [round(float(v), 1) for v in sorted(np.bincount(eis.ravel(), GEWICHT.ravel())[1:])[::-1][:8]] + [n]; z["schutz_ort"] = round(float(GEWICHT[k["ort"] & land].sum()), 1); return z


def bauen(g, orte, baeche=None):
    import karte as K, landnutzung as N, verkehr as V, hoefe as HO, strassen as ST, stadt as T, feuerwehr as FW, rand as RA, inseldorf as ID
    if baeche is None: baeche = K.baeche(g, K.uferlinien()[0])
    k = klassen(g, orte); v = k["verkehr"] = V.netz(g, *K.uferlinien(), orte, [p for _, p in baeche] + [g["fluss"]]); a = k["nutzung"] = N.anlegen(g, k, orte, [p for _, p in baeche] + [g["fluss"]], k["zone"], v["wege"]); k["hoefe"] = HO.anlegen(g, k, orte, [p for _, p in baeche] + [g["fluss"]]); k["strassen"] = ST.anlegen(g, k, [p for _, p in baeche] + [g["fluss"]]); k["stadt"] = T.anlegen(g, k, orte, [p for _, p in baeche] + [g["fluss"]], K.uferlinien()[0]); o_ = next(o for o in orte if o[0] == "insel"); k["insel"] = ID.anlegen(k, g, max(K.uferlinien()[1], key=K.flaeche), (o_[3], o_[4])); fehler = ID.pruefen(k["insel"]); assert not fehler, ("Inseldorf", fehler); a = k["nutzung_karte"] = RA.landnutzung(a, k["stadt"]["rand"]); fw = FW.rechnen(k["stadt"], k); teile = grundkarte(); st, lang = stoerungen(k, None); qu = "".join(f'<!-- Quelle auf {h:.0f} m -->\n<circle cx="{x}" cy="{y}" r="170" fill="#7fc4ee" stroke="#1d4668" stroke-width="60"/>' for x, y, h in k["quellen"])
    mu = [(f'<path {STRICH["ueber"]} d="M0,0h900"/><path fill="#4a1f5c" d="M300,0l150,-260l150,260z"/>', "Überschiebung"), (f'<path {STRICH["quer"].replace("520 260", "260 110")} d="M0,0h900"/>', "Seitenverschiebung"), ('<circle cx="450" cy="0" r="170" fill="#7fc4ee" stroke="#1d4668" stroke-width="60"/>', "Quelle")]
    s = schnitt(seegrund.mit_grund(g), k); karten = {"Tiefe": seegrund.karte(teile), "Gestein": themenkarte("Gestein", "Karte Bergsee, Entwurf. Was unter dem Boden liegt: Festgestein und Lockergestein.", k["gestein"], GESTEIN, teile, st + f'<g id="quellen">{qu}</g>', mu),
              "Boden": themenkarte("Boden", "Karte Bergsee, Entwurf. Böden, abgeleitet aus Gestein, Hang, Höhe und Nässe.", k["boden"], BODEN, teile), "Lebensräume": themenkarte("Lebensräume", "Karte Bergsee, Entwurf. Was wächst, noch ohne Straßen und Häuser.", k["leben"], LEBEN, teile),
              "Schutzgebiete": themenkarte("Schutzgebiete", "Karte Bergsee, Entwurf.", k["schutz"], SCHUTZ, teile), "Schnitt": s,
              "Landnutzung": themenkarte("Landnutzung", "Karte Bergsee, Entwurf. Felder, Weiden und Wälder; Bäume noch ohne Arten.", a["grob"], [q[:3] for q in N.LAND], teile, schummer=.5, detail=N.zeichnung(a) + "\n" + "\n".join(map(HO.bauzeichnung, k["hoefe"])) + "\n" + V.massstab(v) + "\n" + ST.wahr(k) + "\n" + T.wahr(k), fl=N.flaechen_km2(a)), "Verkehr": V.karte(k, v, teile), "Bahntunnel": V.laengsschnitt(v), "Straßen": ST.karte(k, teile), "Stadtplan": T.plan(g, k, orte), "Feuerwehr": FW.karte(k, fw), "Inseldorf": ID.blatt(k), **{n: __import__("gassen").blatt(k, n) for n in k["stadt"]["gassen"]}, "Höfe": HO.karte(k, teile), "Hofpläne": HO.hofplaene(k)}
    for n, t in karten.items(): (HIER / f"Karte Bergsee {n}.svg").write_text(t, encoding="utf-8")
    z = messen(g, k, lang); z["landnutzung"] = N.messen(a, len(ZONEN)); z["verkehr"] = V.werte(v); z["hoefe"] = HO.werte(k); z["strassen"] = ST.register(k, orte); z["stadt"] = T.werte(k); z["feuerwehr"] = FW.werte(fw); z["inseldorf"] = ID.werte(k); (HIER / "zahlen.json").write_text(json.dumps(z, ensure_ascii=False, indent=1), encoding="utf-8"); return k, z


if __name__ == "__main__":
    import karte as K
    g = K.grundlage(); see, inseln = K.uferlinien(); bauen(g, [(o[0], o[1], o[2], *K.grenze(o, g["h"], g["A"], g["wasser"], see, inseln)) for o in K.ORTE])
