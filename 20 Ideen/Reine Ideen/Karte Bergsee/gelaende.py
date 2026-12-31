"""Gelände der Karte Bergsee: Ufer, Inseln, Berge, Tal und Bäche. Alle Maße in Metern, Nullpunkt oben links (Nordwesten), x nach Osten, y nach Süden.

Die Berge entstehen wie in der Natur durch fließendes Wasser: Jeder Punkt bekommt einen Abfluss zum tiefsten Nachbarn, und das Gefälle nimmt mit der Größe des Einzugsgebiets ab.
So laufen alle Täler lückenlos zum See oder zum Fluss, und dazwischen bleiben Grate stehen. Fester Zufallsstartwert, jeder Lauf ergibt dasselbe Gelände.
"""
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.interpolate import PchipInterpolator, CubicSpline

BREITE, HOEHE = 36000, 60000      # Blatt
SEE = 620.0                       # Seespiegel über dem Meer
GIPFEL = 5000.0                   # höchster Berg
DX = 100                          # Maschenweite des Geländes
NORDTAL = -600                    # Längstal hinter dem Hauptkamm, knapp nördlich des Blatts; so liegen die höchsten Gipfel nicht am Rand
RAND = 7000                       # so weit wird außerhalb des Blatts mitgerechnet, damit am Blattrand nichts abbricht
START = 20261252
NX, NY = (BREITE + 2 * RAND) // DX + 1, (HOEHE + 2 * RAND) // DX + 1
X, Y = np.meshgrid(np.arange(NX) * DX - RAND, np.arange(NY) * DX - RAND)

# Mittellinie des Sees mit halber Breite: im Norden schmal zwischen den Bergen, im Süden weit (Vorbilder: Loch Lomond, Lago Maggiore, Thunersee)
MITTE = np.array([(16300, 18300, 750), (17500, 20600, 1150), (19300, 23600, 1350), (19500, 26600, 1450), (18000, 29600, 1900), (16700, 32800, 2650), (17000, 36200, 2750), (18200, 39300, 2350), (18700, 40600, 2150)], float)
# Inseln: x, y, halbe Länge, halbe Breite, Drehung in Grad, Höhe über dem See; die erste trägt das Dorf
INSELN = [(16100, 34000, 1420, 640, 12, 62), (18100, 32300, 760, 330, -14, 58), (17900, 36900, 560, 270, 24, 34), (15300, 31100, 330, 170, -20, 24), (18850, 34700, 300, 160, 8, 22),
          (16250, 37600, 230, 130, 30, 14), (19250, 35900, 150, 95, 0, 9), (17350, 30900, 140, 90, 40, 12), (19150, 25300, 260, 120, -8, 36), (17750, 21500, 120, 75, 20, 16)]
FLUSS = np.array([(18700, 42300), (18900, 43600), (18300, 45600), (18900, 48200), (17900, 51000), (18300, 54000), (17300, 57000), (17700, 60000), (17500, 63500), (17600, 67000)], float)
# Einzelne Hügel im Talboden: halbe Länge, halbe Breite, Höhe über dem Tal; die Lage wird ausgelost (siehe huegel)
HUEGEL = [(1150, 560, 230), (950, 480, 165), (820, 430, 200), (760, 380, 125), (700, 400, 150), (620, 330, 95), (560, 300, 115), (480, 270, 75), (420, 260, 85)]
# Hebung im Süden je Rechenrunde und Nachzug der Höhen, festgehalten aus der ersten Fassung, damit das Tal bleibt, wie es war
SUEDEN = [1.0, 1.1653, 1.2758, 1.3773, 1.442, 1.5091, 1.5766, 1.6469, 1.6797, 1.6933, 1.6782, 1.6475, 1.614, 1.6605, 1.7293, 1.7907, 1.8249, 1.824, 1.835, 1.835, 1.835, 1.835, 1.835, 1.835]
NACHZUG = 1.0231
# Schwemmfächer an den Dorfplätzen: x, y, Radius
FAECHER = [(13300, 34300, 1900), (21300, 27200, 1100)]


def rauschen(zz, welle, raster=DX, form=None):
    """Weiches Zufallsfeld mit Wellenlänge in Metern, Mittel 0, Streuung 1."""
    form = form or (NY, NX); k = max(4, int(round(welle / 2.2)))
    klein = zz.standard_normal((int(form[0] * raster / k) + 6, int(form[1] * raster / k) + 6))
    yy, xx = np.meshgrid(np.arange(form[0]) * raster / k + 2, np.arange(form[1]) * raster / k + 2, indexing="ij")
    f = nd.map_coordinates(klein, [yy, xx], order=3); return (f - f.mean()) / f.std()


def ufer(x, y):
    """Abstand zum Ufer in etwa Metern, negativ im Wasser. Gleiches Feld für Gelände (100 m) und Uferlinie der Karte (25 m)."""
    s = np.linspace(0, 1, 260); t = np.linspace(0, 1, len(MITTE)); m = [CubicSpline(t, MITTE[:, i])(s) for i in (0, 1)] + [PchipInterpolator(t, MITTE[:, 2])(s)]
    form = x.shape; r = x[0, 1] - x[0, 0]; zz = np.random.default_rng(START); grund = lambda w: _feld(zz, w, x, y)
    d = np.full(form, 1e9)
    for a, b, w in zip(*m): np.minimum(d, np.hypot(x - a, y - b) - w, out=d)
    d += 300 * grund(5200) + 165 * grund(2300) + 75 * grund(1000) + 22 * grund(420)
    for i, (a, b, lang, breit, dreh, _) in enumerate(INSELN):
        w = np.radians(dreh); u, v = (y - b) * np.cos(w) + (x - a) * np.sin(w), (x - a) * np.cos(w) - (y - b) * np.sin(w)
        q = np.hypot(u / lang, v / breit); k = breit * (1 - q) + min(1, breit / 420) * (75 * grund(900) + 38 * grund(380))
        np.maximum(d, np.where(q < 1.9, k, -1e9), out=d)
    return d


def _feld(zz, welle, x, y):
    k = welle / 2.2; n = zz.standard_normal((int((HOEHE + 2 * RAND) / k) + 8, int((BREITE + 2 * RAND) / k) + 8))
    return nd.map_coordinates(n, [(y + RAND) / k + 3, (x + RAND) / k + 3], order=3) * 1.45


def nur_see(d):
    """Behält das große Wasser; kleine Tümpel daneben werden Land."""
    l, _ = nd.label(d < 0); g = np.bincount(l.ravel()); g[0] = 0; w = l == g.argmax(); return w, np.where((d < 0) & ~w, 5.0, d)


def flusslinie(n=700):
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(FLUSS, axis=0).T))]; s = np.linspace(0, t[-1], n); return np.c_[CubicSpline(t, FLUSS[:, 0])(s), CubicSpline(t, FLUSS[:, 1])(s)], s


NACHBARN = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]


def abfluss(h, fest):
    """Zeiger jedes Punkts auf den Nachbarn mit dem steilsten Gefälle."""
    p = np.pad(h, 1, constant_values=1e9); best = np.zeros(h.shape); ziel = np.arange(h.size).reshape(h.shape).copy(); lang = np.full(h.shape, float(DX)); nr = np.pad(ziel, 1)
    for a, b in NACHBARN:
        l = DX * np.hypot(a, b); q = p[1 + a:p.shape[0] - 1 + a, 1 + b:p.shape[1] - 1 + b]; g = (h - q) / l; m = (g > best) & ~fest
        best[m] = g[m]; ziel[m] = nr[1 + a:nr.shape[0] - 1 + a, 1 + b:nr.shape[1] - 1 + b][m]; lang[m] = l
    return ziel.ravel(), lang.ravel()


def boeschung(h, grenze, fest, mal):
    """Zu steile Wände rutschen ab: kein Punkt liegt höher, als es der Böschungswinkel über dem Nachbarn erlaubt."""
    for _ in range(mal):
        p = np.pad(h, 1, constant_values=1e9); m = h
        for a, b in NACHBARN: m = np.minimum(m, p[1 + a:p.shape[0] - 1 + a, 1 + b:p.shape[1] - 1 + b] + grenze * DX * np.hypot(a, b))
        h = np.where(fest, h, m)
    return h


def huegel(ebene, A, fl):
    """Vereinzelte Hügel im flachen Talboden, vom Eis in Talrichtung gestreckt, mit Abstand zu Fluss, Bächen, Stadt und zueinander."""
    zz = np.random.default_rng(START + 77); frei = nd.distance_transform_edt(~((A > 5) | fl)) * DX; auf = np.zeros(X.shape); liste = []
    for lang, breit, hoch in HUEGEL:
        for _ in range(4000):
            a, b = zz.uniform(13500, 22500), zz.uniform(46600, 58900); i, j = int(round((b + RAND) / DX)), int(round((a + RAND) / DX))
            if ebene[i, j] > .8 and frei[i, j] > breit + 60 and all(np.hypot(a - p, (b - q) * .8) > 1150 + breit for p, q, *_ in liste): break
        else: continue
        w = np.radians(zz.uniform(-28, 28)); u, v = (Y - b) * np.cos(w) + (X - a) * np.sin(w), (X - a) * np.cos(w) - (Y - b) * np.sin(w)
        q = np.hypot(u / lang, v / breit) * (1 + .10 * np.sin(2 * np.arctan2(v, u) + zz.uniform(0, 6)) + .07 * np.sin(3 * np.arctan2(v, u) + zz.uniform(0, 6)))
        auf += hoch * np.clip(1 - q ** 2, 0, 1) ** 1.25; liste.append((a, b, lang, breit, hoch))
    print('Hügel im Tal:', [(round(a), round(b), hoch) for a, b, _, _, hoch in liste]); return auf, liste


def baue(runden=24):
    zz = np.random.default_rng(START + 1); d = ufer(X, Y); wasser, d = nur_see(d); sued = np.clip(Y / HOEHE, -.12, 1.12)
    fluss, s = flusslinie(); fl = np.zeros(X.shape, bool); hoehe = np.full(X.shape, SEE)
    i, j = np.round((fluss[:, 1] + RAND) / DX).astype(int), np.round((fluss[:, 0] + RAND) / DX).astype(int); ok = (i < NY); i, j, sf = i[ok], j[ok], s[ok]
    neu = ~wasser[i, j]; fl[i[neu], j[neu]] = True; hoehe[i[neu], j[neu]] = SEE - .5 - sf[neu] * .0021
    aussen = np.zeros(X.shape, bool); aussen[[0, -1]] = aussen[:, [0, -1]] = True; aussen |= Y < NORDTAL
    hoehe[aussen & ~fl] = np.interp(sued, [-.12, .3, .7, 1.12], [1050, 1400, 860, 700])[aussen & ~fl]
    fest = wasser | fl | aussen
    # Steilheit: im Norden Hochgebirge, nach Süden sanfter; Talboden im Süden und Schwemmfächer fast eben
    steil = np.interp(sued, [-.12, .12, .30, .45, .60, .75, 1.12], [.17, .22, .25, .165, .085, .042, .030]) * np.exp(.30 * rauschen(zz, 9000) + .16 * rauschen(zz, 3000))
    steil *= 1 + 1.15 * np.exp(-((X - 18000) / 6500) ** 2 - ((Y - 9500) / 4000) ** 2) + .75 * np.exp(-((X - 17500) / 7000) ** 2 - ((Y - 19500) / 5500) ** 2)          # Hochgebirge nördlich des Sees
    grat = np.interp(sued, [-.12, .30, .5, .75, 1.12], [.86, .84, .66, .38, .29])
    achse = np.interp(Y[:, 0], fluss[:, 1], fluss[:, 0]); breite = np.interp(Y[:, 0], [33000, 38000, 43000, 48000, 60000], [0, 2600, 4300, 4100, 3300])
    tal = (np.abs(X - achse[:, None]) + 480 * rauschen(zz, 4200) + 170 * rauschen(zz, 1500)) - breite[:, None]
    ebene = np.where(Y > 33000, 1 / (1 + np.exp(np.clip(tal / 260, -30, 30))), 0)
    for a, b, r in FAECHER: ebene = np.maximum(ebene, .93 / (1 + np.exp(np.clip((np.hypot(X - a, Y - b) + 200 * rauschen(zz, 1500) - r) / 150, -30, 30))))
    insel = np.zeros(X.shape, bool); kuppe = np.zeros(X.shape)
    teil, _ = nd.label(~wasser); festland = teil == np.bincount(teil[~wasser]).argmax()
    for a, b, lang, breit, dreh, hh in INSELN:
        w = np.radians(dreh); q = np.hypot(((Y - b) * np.cos(w) + (X - a) * np.sin(w)) / lang, ((X - a) * np.cos(w) - (Y - b) * np.sin(w)) / breit); m = (q < 2.5) & ~wasser & ~festland
        insel |= m; kuppe[m] = np.maximum(kuppe[m], (hh * np.clip(1.25 - q ** 2, .03, 1.1))[m])
    # erster Abflussbaum: kürzeste Wege durch zufällig zähes Gestein
    zaeh = np.exp(.55 * rauschen(zz, 2600) + .45 * rauschen(zz, 700)); nr = np.arange(X.size).reshape(X.shape); q1, z1, w1 = [], [], []
    for a, b in NACHBARN[1::2]:
        sa, sb = (slice(max(0, -a), NY - max(0, a)), slice(max(0, -b), NX - max(0, b))), (slice(max(0, a), NY - max(0, -a)), slice(max(0, b), NX - max(0, -b)))
        q1.append(nr[sa].ravel()); z1.append(nr[sb].ravel()); w1.append(((zaeh[sa] + zaeh[sb]) / 2 * np.hypot(a, b)).ravel())
    for a, b in [(-1, 1)]:
        sa, sb = (slice(1, NY), slice(0, NX - 1)), (slice(0, NY - 1), slice(1, NX)); q1.append(nr[sa].ravel()); z1.append(nr[sb].ravel()); w1.append(((zaeh[sa] + zaeh[sb]) / 2 * 1.414).ravel())
    q1.append(np.full(fest.sum(), X.size)); z1.append(nr[fest]); w1.append(1 + np.maximum(0, hoehe[fest] - SEE) / 22)      # gemeinsamer Anfang, höhere Ränder starten später
    g = coo_matrix((np.concatenate(w1), (np.concatenate(q1), np.concatenate(z1))), shape=(X.size + 1,) * 2).tocsr()
    h0 = dijkstra(g, directed=False, indices=X.size)[:-1].reshape(X.shape)
    h = np.where(fest, hoehe, 2000 + h0); rauh = np.exp(.22 * rauschen(zz, 500)); gewinn = 1.0; innen = (X >= 0) & (X <= BREITE) & (Y >= 0) & (Y <= HOEHE)
    sued_anteil = np.clip((Y - 24000) / 8000, 0, 1); hebung = lambda g, i: g + (SUEDEN[min(i, len(SUEDEN) - 1)] - g) * sued_anteil      # die Berghöhe im Norden verändert das Tal im Süden nicht
    festl = fest.ravel(); boden = hoehe.ravel()
    for runde in range(runden):
        ziel, lang = abfluss(h, fest); folge = np.argsort(h.ravel(), kind="stable"); zl = ziel.tolist(); A = [DX * DX / 1e6] * h.size
        for k in folge[::-1].tolist():
            if zl[k] != k: A[zl[k]] += A[k]
        A = np.array(A); s0 = (hebung(gewinn, runde) * steil * rauh).ravel() * A ** -.45; sg = np.minimum(s0, grat.ravel() * rauh.ravel() ** .5)
        sg = sg * (1 - ebene.ravel()) + ebene.ravel() * np.minimum(.011 * A ** -.35, .035)
        stufe = (np.maximum(sg, 2e-4) * lang).tolist(); hl = boden.tolist(); fe = festl.tolist()
        for k in folge.tolist():
            if not fe[k]: hl[k] = hl[zl[k]] + stufe[k]
        h = boeschung(np.array(hl).reshape(X.shape), 1.12 * grat, fest, 40 if runde == runden - 1 else 8)
        if runde < runden - 6: gewinn *= np.clip(((GIPFEL - SEE) / (h[innen].max() - SEE)) ** .8, .7, 1.4)
    # Talsohlen der großen Gletschertäler verbreitern, Schutt in den Rinnen glätten
    A = A.reshape(X.shape); glatt = nd.gaussian_filter(h, 1.1); h = np.where(fest, h, .55 * h + .45 * glatt)
    h = np.where(insel, SEE + 1 + kuppe * (1 + .16 * rauschen(zz, 420)), h); land = ~wasser; oben = (h > SEE + 60) & ~insel
    f = (GIPFEL - SEE - 60) / (h[innen].max() - SEE - 60); h = np.where(oben & land, SEE + 60 + (h - SEE - 60) * (f + (NACHZUG - f) * sued_anteil), h)
    print(f'Höhen am Ende um Faktor {f:.4f} nachgezogen'); im_tal = Y > 41500; h = h + huegel(ebene, A, fl)[0]; h = np.where(land & ~fl & ~im_tal, np.maximum(h, SEE + 1.0), h)
    # Seegrund so, dass das Gelände genau an der Uferlinie durch den Seespiegel geht
    hang = np.where(land, np.clip((h - SEE) / np.maximum(d, 12), .02, .8), 0); w = land.astype(float); nah = nd.uniform_filter(hang * w, 5) / np.maximum(nd.uniform_filter(w, 5), 1e-6)
    h = np.where(wasser, SEE - np.minimum(-d * np.clip(nah, .03, .7), 60 + 170 * (1 - np.exp(d / 700))), h)
    r = RAND // DX; b = slice(r, NY - r), slice(r, NX - r)
    return dict(h=h[b], A=A[b], ziel=ziel.reshape(X.shape), wasser=wasser[b], insel=insel[b], d=d[b], fluss=fluss, gewinn=gewinn)
