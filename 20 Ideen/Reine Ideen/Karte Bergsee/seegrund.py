"""Karte Bergsee: der Seegrund. Ufer, Inseln und alles Land bleiben, wie sie festgelegt sind; nur die Tiefe unter dem Seespiegel wird hier geformt.

Vorgabe (Simon, 31.12.2026): in der Mitte relativ tief, sehr sauber und klar.
Vorbilder (größte / mittlere Tiefe): Thunersee 217 / 136 m, Walensee 151 / 105 m, Lago Maggiore 372 / 177 m.
Form wie bei Seen, die ein Gletscher ausgeschürft hat: ein Trog mit steilen Flanken im Norden, flacher Uferbank im Süden und fast ebenem Grund.
Eine Schwelle trennt das kleine Nordbecken ab; dort setzt sich der Gletscherschliff der Bäche ab, bevor das Wasser in den Hauptteil kommt.
"""
from functools import lru_cache
import numpy as np
from scipy import ndimage as nd
import gelaende as G

# Grund in der Seemitte, von Norden nach Süden: Lage in m vom Nordrand, Tiefe in m
SOHLE = [(18000, 40), (19300, 165), (21600, 190), (24300, 72), (26500, 200), (29000, 290), (32500, 305), (36500, 285), (38800, 185), (40700, 75), (42500, 12)]
FLANKE = [(18000, .75), (27000, .60), (32000, .36), (37000, .24), (41500, .11)]      # Gefälle der Unterwasserhänge
BANK = [(18000, 10), (27000, 30), (34000, 90), (41500, 190)]                       # Breite der flachen Uferbank in m
R = 25


@lru_cache
def _raster():
    x, y = np.meshgrid(np.arange(9000, 27001, float(R)), np.arange(13000, 47001, float(R))); nass, d = G.nur_see(G.ufer(x, y)); l, _ = nd.label(~nass); fest = l == np.bincount(l[~nass]).argmax(); insel = ~nass & ~fest
    ab = lambda m: np.maximum(nd.distance_transform_edt(~m) * R - R / 2, 0); tm, ti = ab(fest), ab(insel); w = lambda p: np.interp(y, *zip(*p))
    zz = np.random.default_rng(G.START + 40); wellig = 1 + .05 * G._feld(zz, 3000, x, y); s = w(FLANKE) * (1 + .12 * G._feld(zz, 1800, x, y)); b = w(BANK)
    for a, c, r in G.FAECHER: s *= 1 - .5 * np.exp(-(np.hypot(x - a, y - c) / (r * 1.25)) ** 4)      # vor den Schwemmfächern flacher
    hang = lambda t, bank, gef: .03 * np.minimum(t, bank) + gef * np.maximum(t - bank, 0) + .05
    a, i, so = hang(tm, b, s), hang(ti, 45, .34), nd.gaussian_filter(np.interp(y + 520 * G._feld(zz, 4200, x, y) + 240 * G._feld(zz, 1700, x, y), *zip(*SOHLE)) * wellig, 10); return x, y, nass, np.where(nass, (a ** -3. + i ** -3. + so ** -3.) ** (-1 / 3), 0)


def tiefe(x, y):
    """Wassertiefe in m an beliebigen Punkten, 0 an Land."""
    t = _raster()[3]; return nd.map_coordinates(t, [(np.asarray(y) - 13000) / R, (np.asarray(x) - 9000) / R], order=1, mode="constant")


def mit_grund(g):
    """Gelände mit geformtem Seegrund; an Land und in der Uferlinie Punkt für Punkt gleich."""
    x, y = np.meshgrid(np.arange(g["h"].shape[1]) * G.DX, np.arange(g["h"].shape[0]) * G.DX); return g | dict(h=np.where(g["wasser"], G.SEE - np.maximum(tiefe(x, y), .3), g["h"]))


def werte():
    x, y, n, t = _raster(); i = int(t.argmax()); f = R * R / 1e6; return dict(groesste=round(float(t.max())), wo=[int(x.flat[i]), int(y.flat[i])], mittlere=round(float(t[n].mean())), inhalt=round(float(t.sum()) * f / 1000, 1), nord=round(float(t[y < 24300].max())), schwelle=round(float(t[np.abs(y - 24300) < 13].max())),
        anteil={str(a): round(100 * float((t[n] > a).mean())) for a in (10, 50, 100, 200, 250)}, flach=round(float((n & (t < 10)).sum()) * f, 1))


FARBEN = [(0, "#d8efe6"), (5, "#b4e0dc"), (10, "#8fcfd6"), (20, "#69b7cb"), (50, "#4a9abd"), (100, "#3580ab"), (150, "#286795"), (200, "#1e4f7c"), (250, "#163a62")]


def karte(teile):
    """Tiefenkarte: derselbe Maßstab und dieselben Koordinaten wie Karte Bergsee.svg, Ausschnitt See."""
    from contourpy import contour_generator, FillType, LineType
    from karte import flaechen, duenn, laenge, pfad, uferlinien
    x, y, n, t = _raster(); x, y = x[0], y[:, 0]; see, inseln = uferlinien(); z = werte(); a0, b0, br, ho, fuss = 9000, 16500, 18000, 27500, 4600; o = []; w = o.append; feld = nd.gaussian_filter(t, 1.2)
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{br}" height="{ho + fuss}" viewBox="{a0} {b0} {br} {ho + fuss}" font-family="Helvetica,Arial,sans-serif">\n<!-- Karte Bergsee · Tiefenkarte (Entwurf). Maßstab 1 : 1, 1 Einheit = 1 m, dieselben Koordinaten wie Karte Bergsee.svg, Ausschnitt x {a0} bis {a0 + br}, y {b0} bis {b0 + ho}. Tiefenlinien alle 10 m, dick alle 50 m, bezogen auf den Seespiegel {G.SEE:.0f} m. Erzeugt von seegrund.py. -->\n<rect x="{a0}" y="{b0}" width="{br}" height="{ho + fuss}" fill="#f4f1ea"/>\n<clipPath id="blatt"><rect x="{a0}" y="{b0}" width="{br}" height="{ho}"/></clipPath>\n<g clip-path="url(#blatt)">\n<rect x="{a0}" y="{b0}" width="{br}" height="{ho}" fill="#e3e4d3"/>\n<g opacity=".6">{teile["schummerung"]}</g>')
    ring = pfad(see, True) + "".join(pfad(r, True) for r in inseln); w(f'<clipPath id="wasser"><path clip-rule="evenodd" d="{ring}"/></clipPath>\n<g id="tiefenstufen" clip-path="url(#wasser)">'); gen = contour_generator(x, y, feld, fill_type=FillType.OuterOffset)
    for a, f in FARBEN: w(f'<!-- Tiefe ab {a} m -->\n' + (f'<path fill="{f}" d="{ring}"/>' if a == 0 else f'<path fill="{f}" fill-rule="evenodd" d="{flaechen(gen, a, 1e4, 5, 4000)}"/>'))
    w('</g>\n<g id="tiefenlinien" fill="none" stroke="#0f2f4a">'); gl = contour_generator(x, y, feld, line_type=LineType.Separate); zahl = []
    for a in range(10, z["groesste"] + 1, 10):
        l = [duenn(r, 5) for r in gl.lines(a) if laenge(r) > 500]; d = a % 50 == 0
        if l: w(f'<!-- Tiefenlinie {a} m -->\n<path stroke-width="{22 if d else 8}" stroke-opacity="{.7 if d else .4}" d="{"".join(map(pfad, l))}"/>')
        if d:
            for r in l:
                m = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]
                for q in (.12, .62):
                    p = [float(np.interp(m[-1] * q, m, r[:, c])) for c in (0, 1)]
                    if m[-1] > 3500 and all(np.hypot(p[0] - u, p[1] - v) > 750 for u, v, _ in zahl): zahl.append((*p, a))
    w(f'</g>\n<!-- Seeufer und Inseln -->\n<path fill="none" stroke="#1d4668" stroke-width="28" d="{ring}"/>'); import re; w(re.sub(r'fill-opacity="\.13"', 'fill-opacity="0"', teile["ortsgrenzen"]))
    w('<g id="tiefenzahlen" font-size="270" text-anchor="middle" fill="#fff" stroke="#163a62" stroke-width="60" paint-order="stroke">' + "".join(f'<text x="{u:.0f}" y="{v + 95:.0f}">{a}</text>' for u, v, a in zahl)); p, q = z["wo"]
    w(f'<!-- Tiefste Stelle, {z["groesste"]} m, x {p}, y {q} -->\n<path fill="#fff" stroke="#163a62" stroke-width="40" d="M{p - 130},{q}l130,-130l130,130l-130,130z"/><text x="{p}" y="{q + 480}" font-size="400" font-weight="700">{z["groesste"]} m</text></g>\n<g font-size="400" font-weight="700" fill="#1a1a1a" stroke="#f4f1ea" stroke-width="70" paint-order="stroke"><text x="18800" y="43300" text-anchor="middle">Stadt</text><text x="11900" y="34100" text-anchor="end">Dorf Westufer</text><text x="22300" y="27200">Dorf Ostufer</text><text x="16150" y="34700" text-anchor="middle" font-size="300">Inseldorf</text></g>\n</g>')
    w(f'<rect x="{a0 + 15}" y="{b0 + 15}" width="{br - 30}" height="{ho - 30}" fill="none" stroke="#2a2622" stroke-width="30"/>\n<g id="zeichenerklaerung" fill="#1a1a1a">'); k = b0 + ho; w(f'<text x="{a0 + 500}" y="{k + 850}" font-size="650" font-weight="700">Tiefenkarte des Sees</text><text x="{a0 + 500}" y="{k + 1350}" font-size="300">Karte Bergsee, Entwurf. Tiefe unter dem Seespiegel ({G.SEE:.0f} m), Linien alle 10 m, dick alle 50 m.</text>')
    for i, (a, f) in enumerate(FARBEN): w(f'<rect x="{a0 + 500 + i * 1650}" y="{k + 1850}" width="1650" height="420" fill="{f}" stroke="#2a2622" stroke-width="12"/><text x="{a0 + 500 + i * 1650}" y="{k + 2620}" font-size="300" text-anchor="{"middle" if i else "start"}">{a}{" m" if not i else ""}</text>')
    w("".join(f'<rect x="{a0 + 500 + i * 1000}" y="{k + 3300}" width="1000" height="130" fill="{"#2a2622" if i % 2 == 0 else "#fff"}" stroke="#2a2622" stroke-width="16"/>' for i in range(5)) + f'<text x="{a0 + 5700}" y="{k + 3460}" font-size="300">5 km</text><!-- Nordpfeil -->\n<path d="M{a0 + 16800},{k + 1250}l-240,160l240,-850l240,850z" fill="#2a2622"/><text x="{a0 + 17150}" y="{k + 800}" font-size="360" font-weight="700">N</text></g>\n</svg>'); return "\n".join(o)
