"""Werkzeug für das Innere des Kraftwerks: Körper, Wände mit echten Fensteröffnungen und die Übernahme der Außenform.

Achsen wie in grossbauten.py: u längs nach Norden (flussaufwärts), v vom Fluss weg nach Osten, z nach oben, alles in Metern.
Jeder Körper ist geschlossen, damit er sich in der 3D-Ansicht und für die Pläne sauber aufschneiden lässt.
"""
import sys
from pathlib import Path
import mapbox_earcut, numpy as np
from shapely import Polygon, MultiPolygon, box, unary_union
from shapely.geometry.polygon import orient

HIER = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
sys.path.insert(0, str(HIER.parent.parent / "Reine Ideen" / "Karte Bergsee"))
import grossbauten as G

KOERPER = []; _g = ["Bau"]      # alle Körper: Gruppe, Farbe, Ecken, Dreiecke
OEFFNUNGEN = []      # Türen und Tore in den Außenwänden, damit der Bauschmuck sie frei lässt


class gruppe:
    def __init__(self, n): self.n = n
    def __enter__(self): _g.append(self.n)
    def __exit__(self, *_): _g.pop()


def koerper(f, P, T): KOERPER.append(dict(g=_g[-1], f=f, P=np.asarray(P, float), T=np.asarray(T, int).reshape(-1, 3)))
def teile(p): return [q for q in (p.geoms if hasattr(p, "geoms") else [p]) if isinstance(q, Polygon) and q.area > 1e-4]


def zieh(f, form, nach, e0, e1):
    """Zieht eine Fläche (shapely, auch mit Löchern) von Tiefe e0 bis e1; nach(a, b, e) gibt den Punkt im Raum. e1 = None: nur die Fläche."""
    for p in teile(form):
        p = orient(p); ringe = [np.array(r.coords)[:-1] for r in (p.exterior, *p.interiors)]; A = np.concatenate(ringe); n = len(A); D = mapbox_earcut.triangulate_float64(A, np.cumsum([len(r) for r in ringe])).reshape(-1, 3).astype(int)
        if e1 is None: koerper(f, [nach(a, b, e0) for a, b in A], D); continue
        T = [D, D[:, ::-1] + n]; k = 0
        for r in ringe: i = np.arange(len(r)); j = (i + 1) % len(r); T += [np.c_[k + i, k + n + i, k + j], np.c_[k + j, k + n + i, k + n + j]]; k += len(r)
        P = np.array([nach(a, b, e0) for a, b in A] + [nach(a, b, e1) for a, b in A]); T = np.concatenate(T)
        if np.einsum("ij,ij->i", P[T[:, 0]], np.cross(P[T[:, 1]], P[T[:, 2]])).sum() < 0: T = T[:, ::-1]
        koerper(f, P, T)


def kasten(f, u0, u1, v0, v1, z0, z1): platte(f, box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1)), z0, z1)
def platte(f, form, z0, z1=None): zieh(f, form, lambda a, b, e: (a, b, e), z0, z1)
def flach(f, u0, u1, v0, v1, z): platte(f, box(u0, v0, u1, v1), z)


def walze(f, a, e, r, r1=None, n=14):
    """Zylinder oder Kegelstumpf zwischen zwei Punkten, geschlossen."""
    a, e = np.array(a, float), np.array(e, float); d = e - a; d /= np.linalg.norm(d); x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); w = 2 * np.pi * np.arange(n) / n; K = np.cos(w)[:, None] * x + np.sin(w)[:, None] * y; i = np.arange(n); j = (i + 1) % n
    koerper(f, np.r_[a + r * K, e + (r if r1 is None else r1) * K, [a], [e]], np.r_[np.c_[i, j, n + i], np.c_[j, n + j, n + i], np.c_[j, i, 0 * i + 2 * n], np.c_[n + i, n + j, 0 * i + 2 * n + 1]])


def rohr(f, r, *p, n=10):
    """Rohrleitung durch die Punkte; an den Knicken sitzt eine kurze Muffe."""
    p = [np.array(q, float) for q in p]
    for i, (a, b) in enumerate(zip(p, p[1:])): d = (b - a) / np.linalg.norm(b - a); walze(f, a - d * r * (i > 0), b + d * r * (i < len(p) - 2), r, n=n)


def gelaender(u0, v0, u1, v1, z, h=1.05, f="stahl"):
    L = np.hypot(u1 - u0, v1 - v0); n = max(1, round(L / 2.4)); s = .025
    for q in (h, h * .55): walze(f, (u0, v0, z + q), (u1, v1, z + q), .03, n=4)
    for i in range(n + 1): u, v = u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n; kasten(f, u - s, u + s, v - s, v + s, z, z + h)


def treppe(u0, u1, v0, v1, zs, f="stein"):
    """Zweiläufige Treppe in einem Schacht, Läufe längs u; zs sind die Höhen der Geschosse."""
    b = (v1 - v0) / 2 - .1; p = min(1.5, (u1 - u0) * .25)
    for z0, z1 in zip(zs, zs[1:]):
        zm = (z0 + z1) / 2; l0, l1 = u0 + p, u1 - p; kasten(f, l1, u1, v0, v1, zm - .2, zm); kasten(f, u0, l0, v0, v1, z1 - .2, z1)
        for (a, e), (c, d), za, ze in (((l0, l1), (v0, v0 + b), z0, zm), ((l1, l0), (v1 - b, v1), zm, z1)):
            n = max(3, round((ze - za) / .18)); o = [(a, za - .02)]
            for i in range(n): x = a + (e - a) * i / n; o += [(x, za + (ze - za) * (i + 1) / n), (a + (e - a) * (i + 1) / n, za + (ze - za) * (i + 1) / n)]
            o += [(e, ze - .3), (a + (e - a) * .1, za - .02)]; zieh(f, Polygon(o).buffer(0), lambda x, y, t: (x, t, y), c, d)


# ---------------------------------------------------------------- Außenform aus grossbauten.py
def bogenform(a, e, z0, z1, art):
    """Öffnung von a bis e, z1 ist der Scheitel."""
    m, r = (a + e) / 2, (e - a) / 2
    if art == "recht": return box(a, z0, e, z1)
    if art == "spitz": h = r * 1.7; k = [(r * (1 - x ** 1.8), z1 - h + h * x) for x in (0, .25, .5, .75)] + [(0, z1)] + [(-r * (1 - x ** 1.8), z1 - h + h * x) for x in (.75, .5, .25, 0)]
    else: h = r if art == "rund" else r * .4; k = [(r * np.cos(w), z1 - h + h * np.sin(w)) for w in np.linspace(0, np.pi, 11)]
    return Polygon([(a, z0), (e, z0)] + [(m + x, z) for x, z in k])


class Huelle(G.Bau):
    """Zeichnet den Bau aus ewerk() nach und merkt sich zu jeder Fläche den Aufruf, dazu alle Fenster als Öffnungen in Weltkoordinaten."""
    def __init__(s): super().__init__(); s.rufe, s.fen, s.felder, s._t = [], [], [], 0
    def fl(s, p, farbe, aussen=None): n = len(s.f); super().fl(p, farbe, aussen); s.rufe[-1]["fl"].append(s.f[n])
    def _wandachse(s, o, l, b, w):
        q, _, n = s.wand(o, l, b, w); a, e = np.array(q(0, 0, 0)), np.array(q(1, 0, 0)); i = 0 if abs(n[0]) > .5 else 1; j = 1 - i; return dict(achse="uv"[i], ort=float(a[i]), sg=int(round(n[i])), lage=lambda p: Polygon([(a[j] + (e - a)[j] * x, y) for x, y in np.array(p.exterior.coords)[:-1]]))
    def fenster(s, o, l, b, w, n, br, z0, z1, art="recht", rahmen=G.HELL, a=None, e=None, glas=G.GLAS, rb=.28):
        k = s._wandachse(o, l, b, w); L = (b if w % 2 else l) / 2; a, e = -L if a is None else a, L if e is None else e
        for i in range(n): m = a + (e - a) * (i + .5) / n; s.fen.append(dict(k, form=k["lage"](bogenform(m - br / 2, m + br / 2, z0, z1, art)), rand=k["lage"](bogenform(m - br / 2 - rb, m + br / 2 + rb, z0 - rb, z1 + rb, art)) if rahmen else None, rahmen=rahmen, glas=glas))
    def feld(s, o, l, b, w, t0, t1, z0, z1, farbe, d=.06): k = s._wandachse(o, l, b, w); s.felder.append(dict(k, form=k["lage"](box(t0, z0, t1, z1)), farbe=farbe, d=d))


def _mitschrift(name):
    alt = getattr(G.Bau, name)
    def neu(s, *a, **k):
        s.rufe.append(dict(was=name, a=a, k=k, fl=[], tief=s._t)); s._t += 1; alt(s, *a, **k); s._t -= 1
    setattr(Huelle, name, neu)
for _n in ("quader", "brust", "zinnen", "sattel", "staffel", "bogen", "zelt", "rund", "lisenen", "band"): _mitschrift(_n)


def huelle():
    alt = G.Bau; G.Bau = Huelle
    try: H = G.ewerk.__wrapped__() if hasattr(G.ewerk, "__wrapped__") else G.ewerk()
    finally: G.Bau = alt
    return H


def wand(H, achse, ort, sg, form, d, f, innen="putz", oeff=(), schicht=.1, sprossen=True, glas="glas", toleranz=.75):
    """Dicke Wand mit Außenseite bei ort. Fenster der Außenform werden zu echten Öffnungen mit Glas und Sprossen; oeff sind weitere Öffnungen (Türen, Tore)."""
    nach = (lambda a, z, e: (ort - sg * e, a, z)) if achse == "u" else (lambda a, z, e: (a, ort - sg * e, z)); fen = []
    for w in H.fen:
        if w["achse"] == achse and w["sg"] == sg and abs(w["ort"] - ort) < toleranz and not w.get("weg") and form.contains(w["form"].centroid): w["weg"] = True; fen.append(w)
    OEFFNUNGEN.extend(dict(achse=achse, ort=ort, sg=sg, form=o) for o in oeff)
    auf = unary_union([w["form"] for w in fen] + list(oeff)) if fen or oeff else Polygon(); rein = form.difference(auf)
    zieh(f, rein, nach, 0, d - schicht if innen else d)
    if innen:      # an den Wandenden geht das Mauerwerk durch, sonst sähe man den Putz außen als Streifen
        x0, y0, x1, y1 = form.bounds; k = box(x0 + .12, y0 - 1, x1 - .12, y1 + 1); zieh(innen, rein.intersection(k), nach, d - schicht, d); zieh(f, rein.difference(k), nach, d - schicht, d)
    for w in fen:
        F = w["form"].difference(unary_union(list(oeff))) if oeff else w["form"]
        if w["rand"] is not None: zieh(w["rahmen"], w["rand"].difference(unary_union([w["form"], *oeff])), nach, -.07, None)
        if F.area < .05: continue
        zieh(glas, F, nach, d * .5, None)
        if sprossen:
            x0, y0, x1, y1 = F.bounds; n, m = max(1, round((x1 - x0) / .85)), max(2, round((y1 - y0) / 1.15)); t = .045; st = [box(x0 + (x1 - x0) * i / n - t, y0, x0 + (x1 - x0) * i / n + t, y1) for i in range(1, n)] + [box(x0, y0 + (y1 - y0) * i / m - t, x1, y0 + (y1 - y0) * i / m + t) for i in range(1, m)]
            if st: zieh("sprossen", unary_union(st).intersection(F), nach, d * .5 - .04, None)
    for p in H.felder:
        if p["achse"] == achse and p["sg"] == sg and abs(p["ort"] - ort) < toleranz and not p.get("weg") and form.intersects(p["form"]): p["weg"] = True; zieh(p["farbe"], p["form"].difference(auf), nach, -p["d"], None)
