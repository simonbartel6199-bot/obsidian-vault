"""Werkzeug der Feuerwache: Grundkörper, Wände mit Bögen, Bauschmuck, Fenster, Dächer.

Jeder Körper ist geschlossen, damit er beim Aufschneiden in der 3D-Ansicht wie massiv aussieht.
Örtliche Koordinaten an einer Fassade: u nach rechts (von außen gesehen), y nach oben, d nach außen.
"""
import math

NETZE, MODULE, KNOTEN = {}, {}, []      # feste Teile je (Gruppe, Farbe); wiederholte Bauteile; deren Standorte
_z = dict(modul=None, dx=0.0, gruppe="Bau", lage=(0.0, 0.0, 0.0, 1.0, 0.0, 0.0))


class gruppe:
    def __init__(self, name): self.name = name
    def __enter__(self): self.alt = _z["gruppe"]; _z["gruppe"] = self.name
    def __exit__(self, *_): _z["gruppe"] = self.alt


class lage:
    """Örtliches Achsenkreuz: Ursprung und Drehung in Grad. 0 = Fassade zur Straße (+z), 90 = nach rechts (+x), 180 = −z, −90 = −x."""
    def __init__(self, x=0.0, z=0.0, w=0.0, y=0.0): self.neu = (x, y, z, math.cos(math.radians(w)), math.sin(math.radians(w)), w)
    def __enter__(self): self.alt = _z["lage"]; _z["lage"] = self.neu
    def __exit__(self, *_): _z["lage"] = self.alt


class modul:
    """Was im Block gebaut wird, ist ein wiederholbares Bauteil."""
    def __init__(self, name): self.name = name
    def __enter__(self): self.alt = dict(_z); MODULE[self.name] = {}; _z.update(modul=self.name, dx=0.0, lage=(0.0, 0.0, 0.0, 1.0, 0.0, 0.0))
    def __exit__(self, *_): _z.update(self.alt)


class verschoben:
    """Verschiebt alles im Block um dx nach rechts."""
    def __init__(self, dx): self.dx = dx
    def __enter__(self): self.alt = _z["dx"]; _z["dx"] = self.alt + self.dx
    def __exit__(self, *_): _z["dx"] = self.alt


def seite(rechteck, s):
    """Achsenkreuz einer Hausseite. u ist die Weltkoordinate: S x, N −x, O −z, W z."""
    x0, x1, z0, z1 = rechteck
    return {"S": lage(0, z1, 0), "N": lage(0, z0, 180), "O": lage(x1, 0, 90), "W": lage(x0, 0, -90)}[s]


def u_von(s, v): return -v if s in "NO" else v
def spanne(r, s): a, b = (r[0], r[1]) if s in "SN" else (r[2], r[3]); return tuple(sorted((u_von(s, a), u_von(s, b))))


def _netz(f): return (MODULE[_z["modul"]].setdefault(f, ([], [])) if _z["modul"] else NETZE.setdefault((_z["gruppe"], f), ([], [])))


def welt(u, y, d):
    ox, oy, oz, c, s, _ = _z["lage"]; return (ox + u * c + d * s + _z["dx"], oy + y, oz - u * s + d * c)


def koerper(f, punkte, flaechen):
    p, t = _netz(f); n = len(p); p += [welt(*q) for q in punkte]
    for g in flaechen: t += [(n + g[0], n + g[i], n + g[i + 1]) for i in range(1, len(g) - 1)]


def setze(name, u=0.0, y=0.0, d=0.0, w=0.0, sx=1.0):
    KNOTEN.append((_z["gruppe"], name, *welt(u, y, d), w + _z["lage"][5], sx))


# ---------------------------------------------------------------- Grundkörper
def prisma(f, form, d0, d1):
    """Umriss (u, y) gegen den Uhrzeigersinn, von d0 nach d1 gezogen; muss konvex sein."""
    n = len(form); koerper(f, [(u, y, d0) for u, y in form] + [(u, y, d1) for u, y in form], [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def kasten(f, u0, u1, y0, y1, d0, d1):
    u0, u1 = sorted((u0, u1)); d0, d1 = sorted((d0, d1)); prisma(f, [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], d0, d1)


def saeulig(f, form, y0, y1):
    """Grundriss (u, d) senkrecht hochgezogen; Umlaufsinn egal, konvex."""
    a = sum(form[i][0] * form[(i + 1) % len(form)][1] - form[(i + 1) % len(form)][0] * form[i][1] for i in range(len(form)))
    if a < 0: form = form[::-1]
    n = len(form); koerper(f, [(u, y0, d) for u, d in form] + [(u, y1, d) for u, d in form], [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])


def dreh(f, profil, u=0.0, d=0.0, n=10, sd=1.0, winkel=0.0):
    """Drehkörper: Profil aus (Radius, y) von unten nach oben."""
    pr = [(max(r, .001), y) for r, y in profil]; w = [winkel + 2 * math.pi * i / n for i in range(n)]
    p = [(u + r * math.cos(a), y, d + r * math.sin(a) * sd) for r, y in pr for a in w]; g = [list(range(n)), list(range(len(p) - 1, len(p) - n - 1, -1))]
    for k in range(len(pr) - 1): g += [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for i in range(n)]
    koerper(f, p, g)


def stumpf(f, a, ya, b, yb):
    """Pyramidenstumpf zwischen zwei Rechtecken (u0, u1, d0, d1)."""
    e = lambda r, y: [(r[0], y, r[2]), (r[1], y, r[2]), (r[1], y, r[3]), (r[0], y, r[3])]
    koerper(f, e(a, ya) + e(b, yb), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])


def stab(f, a, b, w, h=None):
    """Vierkantstab von a nach b."""
    v = [b[i] - a[i] for i in range(3)]; l = math.hypot(*v) or 1; v = [q / l for q in v]; o = (0, 1, 0) if abs(v[1]) < .9 else (1, 0, 0); h = h or w
    k = lambda p, q: (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]); r = k(v, o); l = math.hypot(*r); r = [q / l for q in r]; s = k(r, v)
    p = [tuple(e[q] + r[q] * i * w / 2 + s[q] * j * h / 2 for q in range(3)) for e in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    koerper(f, p, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])


def ring(f, r, y0, y1, aus, ein=0.0, ohne=""):
    """Umlaufendes Gesims um ein Rechteck (x0, x1, z0, z1); steht aus Meter vor."""
    x0, x1, z0, z1 = r; A, E = aus, ein
    for s, q in dict(S=(x0 - A, x1 + A, z1 - E, z1 + A), N=(x0 - A, x1 + A, z0 - A, z0 + E), O=(x1 - E, x1 + A, z0 + E, z1 - E), W=(x0 - A, x0 + E, z0 + E, z1 - E)).items():
        if s not in ohne: kasten(f, q[0], q[1], y0, y1, q[2], q[3])


# ---------------------------------------------------------------- Wände und Bögen
# Öffnung: (Mitte u, Breite, Unterkante, Kämpferhöhe, Stich). Stich 0 = gerader Sturz, Stich = halbe Breite: Rundbogen
def bogen(o, n=10, mehr=0.0):
    m, b, _, k, st = o; r = b / 2
    if st <= 0: return [(m - r - mehr, k + mehr), (m + r + mehr, k + mehr)]
    R = (r * r + st * st) / (2 * st); mitte = k + st - R; w = math.asin(min(1, r / R)); w = math.pi - w if st > r else w
    return [(m + (R + mehr) * math.sin(a), mitte + (R + mehr) * math.cos(a)) for a in (-w + 2 * w * i / n for i in range(n + 1))]


def wand(f, u0, u1, y0, y1, oeffnungen=(), d0=-.45, d1=0.0, n=10):
    x = u0
    for o in sorted(oeffnungen):
        m, b, ya, k, st = o; l, r = m - b / 2, m + b / 2
        if l > x + 1e-6: kasten(f, x, l, y0, y1, d0, d1)
        if ya > y0 + 1e-6: kasten(f, l, r, y0, ya, d0, d1)
        q = bogen(o, n)
        for (a, c), (e, g) in zip(q, q[1:]): prisma(f, [(a, c), (e, g), (e, y1), (a, y1)], d0, d1)
        x = r
    if u1 > x + 1e-6: kasten(f, x, u1, y0, y1, d0, d1)


def scheibe(f, o, d0, d1, n=10, rand=0.0):
    m, b, ya, k, st = o; q = bogen(o, n); prisma(f, [(m - b / 2, ya), (m + b / 2, ya)] + q[::-1], d0, d1) if st > 0 else kasten(f, m - b / 2, m + b / 2, ya, k, d0, d1)


def gewaende(f, o, breite=.22, d=.12, n=10, fuge=False, von=None):
    """Steinrahmen um eine Öffnung, oben als Bogen aus Keilsteinen."""
    m, b, ya, k, st = o; ya = ya if von is None else von
    for s in (-1, 1): kasten(f, m + s * b / 2, m + s * (b / 2 + breite), ya, k, -.02, d)
    if st <= 0: kasten(f, m - b / 2 - breite, m + b / 2 + breite, k, k + breite, -.02, d); return
    i, a = bogen(o, n), bogen(o, n, breite); t = .012 if fuge else 0
    for j in range(n):
        g = (.0 if j % 2 else .05) if fuge else 0; prisma(f, [i[j], i[j + 1], a[j + 1], a[j]], -.02, d + g)


def schlussstein(f, u, y, h=.9, b=.5, d=.4, perlen=True):
    prisma(f, [(u - b * .36, y), (u + b * .36, y), (u + b * .5, y + h), (u - b * .5, y + h)], -.02, d * .7)
    if perlen: dreh(f, [(.12, y + h * .2), (.2, y + h * .32), (.12, y + h * .44)], u, d * .62, 8); dreh(f, [(.14, y + h * .66), (.24, y + h * .8), (.14, y + h * .94)], u, d * .62, 8)


def quaderung(f, u0, u1, y0, y1, oeffnungen=(), hoch=.55, d=.07, rand=.5):
    """Gebänderter Sandstein: Steinlagen mit offenen Fugen, an den Bögen zurückgeschnitten."""
    n = max(1, round((y1 - y0) / hoch)); h = (y1 - y0) / n
    for i in range(n):
        a, b = y0 + i * h, y0 + (i + 1) * h - .05; x = u0
        for m, br, ya, k, st in sorted(oeffnungen):
            if b <= ya or a >= k + st + (rand if st else 0): continue
            w = br / 2 + (rand if st or rand < .3 else 0) * (1 if b > k else 0)
            if a > k and st:                            # über dem Kämpfer: so breit wie der Bogen samt Keilsteinen
                q = [u for u, y in bogen((m, br, ya, k, st), 24, rand) if y >= a - .02]; w = max((abs(u - m) for u in q), default=0)
                if not w: continue
            if m - w > x + .05: kasten(f, x, m - w, a, b, -.01, d)
            x = m + w
        if u1 > x + .05: kasten(f, x, u1, a, b, -.01, d)


# ---------------------------------------------------------------- Bauschmuck
def pilaster(f, u, y0, y1, b=.62, d=.2):
    kasten(f, u - b / 2 - .08, u + b / 2 + .08, y0, y0 + .42, -.02, d + .08); kasten(f, u - b / 2, u + b / 2, y0 + .42, y1 - .62, -.02, d)
    for q in (-.3, 0, .3): kasten(f, u + q * b - .05, u + q * b + .05, y0 + .75, y1 - .95, d, d + .045)      # Kanneluren als Stege
    kasten(f, u - b / 2 - .05, u + b / 2 + .05, y1 - .72, y1 - .62, -.02, d + .05)
    for s in (-1, 1): prisma(f, [(u + s * b * .5 + .17 * math.cos(a), y1 - .36 + .17 * math.sin(a)) for a in (2 * math.pi * i / 10 for i in range(10))], -.02, d + .12)
    kasten(f, u - b / 2 - .1, u + b / 2 + .1, y1 - .2, y1, -.02, d + .14)
    for i in range(4): q = u + (i - 1.5) * b * .29; prisma(f, [(q - b * .1, y1 - 1.06), (q + b * .1, y1 - 1.06), (q + b * .15, y1 - .84), (q, y1 - .7), (q - b * .15, y1 - .84)], d - .02, d + .1)      # Akanthusblätter
    prisma("laub_stein", [(u - b * .16, y1 - .46), (u, y1 - .6), (u + b * .16, y1 - .46), (u, y1 - .24)], -.02, d + .17)


def saeule(f, u, d, y0, y1, r=.26):
    h = y1 - y0; kasten(f, u - r * 1.45, u + r * 1.45, y0, y0 + .16, d - r * 1.45, d + r * 1.45)
    dreh(f, [(r * 1.35, y0 + .16), (r * 1.35, y0 + .3), (r, y0 + .36), (r * 1.0, y0 + h * .35), (r * .86, y1 - .52), (r * 1.05, y1 - .48), (r * .9, y1 - .42), (r * 1.25, y1 - .2)], u, d, 14)
    for s in (-1, 1): dreh(f, [(.1, y1 - .44), (.17, y1 - .34), (.1, y1 - .22)], u + s * r * 1.15, d + r * .7, 8)
    kasten(f, u - r * 1.4, u + r * 1.4, y1 - .2, y1, d - r * 1.4, d + r * 1.4)


def kartusche(u, y, g=1.0, d=.1, stein="kalkstein", schild="rot"):
    """Wappenschild mit Voluten, Girlanden und gekreuzten Äxten."""
    e = lambda rx, ry, n=16: [(u + rx * g * math.cos(a), y + ry * g * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))]
    prisma(stein, e(.95, 1.2), d - .12, d + .14); prisma(stein, e(.78, 1.02), d + .14, d + .26); prisma(schild, e(.6, .82), d + .2, d + .3)
    for s in (-1, 1): stab("gold", (u - s * .34 * g, y - .46 * g, d + .33), (u + s * .32 * g, y + .42 * g, d + .33), .07 * g); prisma("gold", [(u + s * .18 * g + q * s * g, y + r * g) for q, r in (((0, .3), (.3, .16), (.36, .46), (.16, .5)) if s > 0 else ((.16, .5), (.36, .46), (.3, .16), (0, .3)))], d + .3, d + .37)
    for s in (-1, 1):
        for x, q, r in ((.98, .82, .27), (.9, -.86, .24), (1.2, 0, .18)): dreh(stein, [(r * .5 * g, y + (q - r) * g), (r * g, y + (q - r * .3) * g), (r * g, y + (q + r * .3) * g), (r * .5 * g, y + (q + r) * g)], u + s * x * g, d + .1, 9)
        for i in range(5): dreh("laub_stein", [(.05 * g, y + (-.55 - .27 * i) * g), (.16 * g, y + (-.42 - .27 * i) * g), (.05 * g, y + (-.28 - .27 * i) * g)], u + s * (1.25 + .1 * math.sin(i)) * g, d + .1, 7)
    dreh(stein, [(.2 * g, y + 1.1 * g), (.42 * g, y + 1.25 * g), (.3 * g, y + 1.45 * g), (.1 * g, y + 1.75 * g)], u, d + .12, 9, .5)


def kranzgesims(r, y, stein="kalkstein", kupfer="kupfer", hoch=1.35, ohne="", fuss=True, frei=0):
    """Fries, Zahnschnitt, Konsolen und weit vorstehendes Kupfergesims rund um einen Baukörper. y ist die Unterkante, hoch die ganze Höhe."""
    ring(stein, r, y, y + .16, .16, .1, ohne); ring(stein, r, y + .16, y + hoch - .7, .08, .1, ohne); ring(stein, r, y + hoch - .7, y + hoch - .58, .2, .1, ohne)
    ring(kupfer, r, y + hoch - .26, y + hoch - .12, .92, .1, ohne); ring(kupfer, r, y + hoch - .12, y + hoch, 1.04, .1, ohne)
    for s in "SNOW":
        if s in ohne: continue
        a, b = spanne(r, s); l = b - a; n = round(l / .42); k = max(2, round(l / 1.25))
        with seite(r, s):
            for i in range(n): u = a + (i + .5) * l / n; kasten(stein, u - .11, u + .11, y + hoch - .58, y + hoch - .42, .05, .32)
            for i in range(k + 1): u = a + .2 + i * (l - .4) / k; prisma(kupfer, [(u - .13, y + hoch - .46), (u + .13, y + hoch - .46), (u + .15, y + hoch - .26), (u - .15, y + hoch - .26)], .05, .82)
            if fuss and hoch > 1: [schmuck.fries(p, q, y + .16, hoch - .86) for p, q in (((a + .1, -frei), (frei, b - .1)) if frei and s == "S" else ((a + .1, b - .1),))]
            for i in range(k + 1): u = a + .2 + i * (l - .4) / k; prisma(kupfer, [(u - .16, y + hoch), (u + .16, y + hoch), (u + .2, y + hoch + .2), (u, y + hoch + .42), (u - .2, y + hoch + .2)], .86, .98)


def balustrade(r, y, ein=.2, ohne="", stein="kalkstein", feld=2.5, vasen=2):
    for s in "SNOW":
        if s in ohne: continue
        a, b = spanne(r, s); a += ein; b -= ein; l = b - a; n = max(1, round(l / feld)); d = -ein
        with seite(r, s):
            kasten(stein, a, b, y, y + .16, d - .2, d + .2); kasten(stein, a, b, y + .84, y + .98, d - .2, d + .2)
            for i in range(n + 1): u = a + i * l / n; kasten(stein, u - .22, u + .22, y, y + 1.08, d - .24, d + .24); vasen and i % vasen == 0 and setze("Vase", u, y + 1.08, d)
            for i in range(n):
                m = max(1, round((l / n - .5) / .36))
                for k in range(m): setze("Baluster", a + i * l / n + .25 + (k + .5) * (l / n - .5) / m, y + .16, d)


def mansarde(r, y, h, ein, kappe=.9, flach=.25, farbe="schiefer"):
    """Steiles Schieferdach, oben ein flaches Walmdach aus Kupfer."""
    x0, x1, z0, z1 = r; i = (x0 + ein, x1 - ein, z0 + ein, z1 - ein); t = min(i[1] - i[0], i[3] - i[2]) / 2 * (1 - flach)
    stumpf(farbe, r, y, i, y + h); ring("kupfer", i, y + h - .02, y + h + .2, .14, .1); stumpf("kupfer_dach", i, y + h, (i[0] + t, i[1] - t, i[2] + t, i[3] - t), y + h + kappe)
    for s in "SNOW":
        a, b = spanne(i, s); n = max(2, round(b - a))
        with seite(i, s): [setze("Firstkamm", a + (j + .5) * (b - a) / n, y + h + .2, .06, sx=min(1.0, (b - a) / n)) for j in range(n)]
    return i


def gitter(u0, u1, y, d, h=.95, teil=.16):
    """Schmiedeeisernes Gitter mit Ringen."""
    kasten("eisen", u0, u1, y + h - .05, y + h, d - .03, d + .03); kasten("eisen", u0, u1, y + .05, y + .09, d - .02, d + .02); kasten("eisen", u0, u1, y + h - .27, y + h - .24, d - .015, d + .015); n = max(2, round((u1 - u0) / teil))
    for i in range(n + 1): u = u0 + i * (u1 - u0) / n; kasten("eisen", u - .012, u + .012, y, y + h, d - .012, d + .012)
    for i in range(0, n - 1, 3):
        u = u0 + (i + 1.5) * (u1 - u0) / n; q = [(u + .11 * math.cos(a), y + .42 + .2 * math.sin(a), d + .02) for a in (2 * math.pi * k / 8 for k in range(8))]
        for k in range(8): stab("gold", q[k], q[(k + 1) % 8], .022)


# ---------------------------------------------------------------- Schrift aus Strichen, Feld 0…1 breit, 0…1 hoch
_o = [(.5 + .46 * math.cos(a), .5 + .5 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(15))]
BUCHSTABEN = dict(
    F=[[(.1, 0), (.1, 1), (.85, 1)], [(.1, .52), (.7, .52)]], E=[[(.9, 0), (.1, 0), (.1, 1), (.9, 1)], [(.1, .52), (.75, .52)]], U=[[(.08, 1), (.08, .32), (.22, .07), (.5, 0), (.78, .07), (.92, .32), (.92, 1)]],
    R=[[(.1, 0), (.1, 1), (.62, 1), (.86, .88), (.86, .62), (.62, .5), (.1, .5)], [(.55, .5), (.92, 0)]], W=[[(0, 1), (.25, 0), (.5, .8), (.75, 0), (1, 1)]], A=[[(.02, 0), (.5, 1), (.98, 0)], [(.2, .34), (.8, .34)]],
    C=[[(.92, .8), (.7, .97), (.45, 1), (.18, .85), (.06, .5), (.18, .15), (.45, 0), (.7, .03), (.92, .2)]], H=[[(.1, 0), (.1, 1)], [(.9, 0), (.9, 1)], [(.1, .52), (.9, .52)]], K=[[(.1, 0), (.1, 1)], [(.88, 1), (.1, .42)], [(.38, .62), (.92, 0)]],
    S=[[(.88, .84), (.66, 1), (.34, 1), (.12, .84), (.14, .62), (.5, .5), (.86, .38), (.9, .16), (.66, 0), (.34, 0), (.1, .16)]], T=[[(.02, 1), (.98, 1)], [(.5, 0), (.5, 1)]], G=[[(.92, .8), (.7, .97), (.45, 1), (.18, .85), (.06, .5), (.18, .15), (.45, 0), (.75, .05), (.92, .2), (.92, .46), (.6, .46)]],
    I=[[(.5, 0), (.5, 1)]], N=[[(.1, 0), (.1, 1), (.9, 0), (.9, 1)]], L=[[(.1, 1), (.1, 0), (.88, 0)]], O=[_o], P=[[(.1, 0), (.1, 1), (.65, 1), (.88, .88), (.88, .6), (.65, .48), (.1, .48)]], Z=[[(.08, 1), (.92, 1), (.08, 0), (.92, 0)]],
    M=[[(.05, 0), (.05, 1), (.5, .3), (.95, 1), (.95, 0)]], B=[[(.1, 0), (.1, 1), (.62, 1), (.84, .9), (.84, .64), (.62, .53), (.1, .53)], [(.62, .53), (.9, .4), (.9, .12), (.64, 0), (.1, 0)]], D=[[(.1, 0), (.1, 1), (.55, 1), (.88, .78), (.92, .5), (.88, .22), (.55, 0), (.1, 0)]])
BUCHSTABEN |= {"1": [[(.2, .76), (.55, 1), (.55, 0)]], "2": [[(.1, .78), (.3, 1), (.7, 1), (.9, .78), (.82, .55), (.08, 0), (.92, 0)]], "3": [[(.1, .86), (.4, 1), (.8, .9), (.84, .64), (.45, .53), (.88, .4), (.86, .12), (.45, 0), (.08, .12)]], "4": [[(.72, 0), (.72, 1), (.06, .3), (.95, .3)]],
    "5": [[(.85, 1), (.2, 1), (.14, .55), (.55, .62), (.88, .44), (.86, .15), (.5, 0), (.1, .1)]], "6": [[(.82, .95), (.45, .9), (.14, .5), (.12, .2), (.4, 0), (.75, .05), (.88, .3), (.7, .55), (.35, .55), (.13, .35)]], "7": [[(.08, 1), (.92, 1), (.38, 0)]],
    "8": [[(.5, .54), (.16, .7), (.24, .94), (.5, 1), (.76, .94), (.84, .7), (.5, .54), (.1, .32), (.2, .06), (.5, 0), (.8, .06), (.9, .32), (.5, .54)]], "9": [[(.18, .05), (.55, .1), (.86, .5), (.88, .8), (.6, 1), (.25, .95), (.12, .7), (.3, .45), (.65, .45), (.87, .65)]], "0": [_o]}


BUCHSTABEN |= {"V": [[(.02, 1), (.5, 0), (.98, 1)]], "J": [[(.8, 1), (.8, .25), (.6, 0), (.3, 0), (.12, .2)]], ":": [[(.5, .18), (.5, .3)], [(.5, .68), (.5, .8)]]}
BUCHSTABEN |= {"X": [[(.05, 1), (.95, 0)], [(.95, 1), (.05, 0)]], "Y": [[(.05, 1), (.5, .5), (.95, 1)], [(.5, .5), (.5, 0)]], "/": [[(.1, 0), (.9, 1)]], "-": [[(.15, .5), (.85, .5)]], "+": [[(.05, .5), (.95, .5)], [(.5, .05), (.5, .95)]]}
BUCHSTABEN["Ä"] = [[(x, y * .78) for x, y in l] for l in BUCHSTABEN["A"]] + [[(x - .09, .96), (x + .09, .96)] for x in (.24, .76)]
for _u, _o in ("OÖ", "UÜ"): BUCHSTABEN[_o] = [[(x, y * .78) for x, y in l] for l in BUCHSTABEN[_u]] + [[(x - .09, .96), (x + .09, .96)] for x in (.24, .76)]


def schrift(f, text, u, y, h, d, weit=.34, dick=.13):
    """Erhabene Buchstaben, mittig um u."""
    b = h * .72; s = len(text) * b + (len(text) - 1) * h * weit; x = u - s / 2
    for z in text:
        for l in BUCHSTABEN.get(z, ()):
            for (a, c), (e, g) in zip(l, l[1:]): stab(f, (x + a * b, y + c * h, d), (x + e * b, y + g * h, d), h * dick, .05 if abs(a - e) + abs(c - g) > 9 else h * dick)
        x += b + h * weit


def ecksteine(u, s, y0, y1, f="kalkstein"):
    """Eckquader, abwechselnd lang und kurz. s zeigt zur Wandmitte."""
    n = round((y1 - y0) / .48); h = (y1 - y0) / n
    for i in range(n): kasten(f, u, u + s * (.95 if i % 2 else .62), y0 + i * h, y0 + (i + 1) * h - .03, -.02, .09)


def grundmodule():
    """Bauteile, die hundertfach vorkommen. Wandfläche liegt bei d = 0."""
    K = "kalkstein"; schmuck.module()
    with modul("Baluster"): dreh(K, [(.09, 0), (.05, .08), (.1, .26), (.05, .5), (.08, .68)], n=7)
    with modul("Tor"):                        # Sektionaltor 4,0 × 4,5 m, rot, mit Fensterband
        for i in range(5): kasten("rot", -2, 2, i * .9 + .015, (i + 1) * .9 - .015, -.4, -.33)
        for i in range(5):
            for j in range(4):
                u = -1.5 + j; y = i * .9 + .45
                if i in (2, 3): kasten("weiss", u - .4, u + .4, y - .32, y + .32, -.34, -.31); kasten("glas_dunkel", u - .35, u + .35, y - .27, y + .27, -.34, -.3)
                else: kasten("rot_dunkel", u - .4, u + .4, y - .3, y + .3, -.34, -.305); kasten("rot", u - .32, u + .32, y - .22, y + .22, -.34, -.29)
    with modul("Tor schmal"):                 # 3,6 × 4,0 m
        for i in range(5): kasten("rot", -1.8, 1.8, i * .8 + .015, (i + 1) * .8 - .015, -.4, -.33)
        for i in range(5):
            for j in range(4):
                u = -1.35 + j * .9; y = i * .8 + .4
                if i == 3: kasten("weiss", u - .36, u + .36, y - .28, y + .28, -.34, -.31); kasten("glas_dunkel", u - .31, u + .31, y - .23, y + .23, -.34, -.3)
                else: kasten("rot_dunkel", u - .36, u + .36, y - .27, y + .27, -.34, -.305); kasten("rot", u - .28, u + .28, y - .19, y + .19, -.34, -.29)
    for name, b, k, st in (("Torbogen", 4.0, 4.5, .7), ("Torbogen schmal", 3.6, 4.0, .6)):      # Keilsteine, Schlussstein, Oberlicht
        o = (0, b, 0, k, st)
        with modul(name):
            gewaende(K, o, .5, .1, 11, True, von=k); schlussstein(K, 0, k + st - .08, .95, .62, .42, False); schmuck.loewe(0, k + st + .42, .9, .3); [schmuck.blatt("laub_stein", q * .28, k + st + .6, .75, .24, 90 - q * (78 + 14 * j), -.02, .17) for q in (-1, 1) for j in (0, 1)]
            kasten("weiss", -b / 2, b / 2, k - .02, k + .1, -.42, -.3); scheibe("glas", (0, b, k + .1, k + .1, st - .1), -.37, -.35)
            for i in range(1, 6): u = -b / 2 + i * b / 6; R = ((b / 2) ** 2 + st * st) / (2 * st); kasten("weiss", u - .025, u + .025, k + .1, k + st - R + math.sqrt(R * R - u * u), -.4, -.32)
    with modul("Poller"): dreh("granit", [(.3, 0), (.3, .3), (.22, .4), (.22, .95), (.25, 1.0), (.14, 1.18), (.02, 1.22)], n=10)
    with modul("Wandlaterne"):
        stab("eisen", (0, .3, 0), (0, .55, .42), .05); stab("eisen", (0, .9, 0), (0, .62, .4), .04); kasten("eisen", -.16, .16, -.02, .03, .28, .6); kasten("licht_rot", -.13, .13, .03, .42, .31, .57); stumpf("gold", (-.2, .2, .24, .64), .42, (-.04, .04, .4, .48), .66)
        for a in (-.13, .13):
            for c in (.31, .57): kasten("gold", a - .018, a + .018, .03, .42, c - .018, c + .018)
    # Fensterpaar für ein Feld von 5 m: zwei Öffnungen 1,15 × 2,85 m bei ±1,25 m, gemeinsamer Giebel
    for name, giebel in (("Fensterpaar", "dreieck"), ("Fensterpaar rund", "rund"), ("Fensterpaar schlicht", "")):
        with modul(name):
            for s in (-1, 1):
                o = (s * 1.25, 1.15, .75, 3.6, 0); gewaende(K, o, .2, .1); kasten(K, s * 1.25 - .85, s * 1.25 + .85, .6, .75, -.02, .24); fensterglas(o)
                for q in (-1, 1): prisma(K, [(s * 1.25 + q * .62 - .1, .28), (s * 1.25 + q * .62 + .1, .28), (s * 1.25 + q * .62 + .12, .6), (s * 1.25 + q * .62 - .12, .6)], -.02, .2)
                schmuck.girlande(s * 1.25, .5, .95, .2, .075, .05, n=6, zipfel=False); schlussstein(K, s * 1.25, 3.55, .5, .32, .22)
                if giebel: gitter(s * 1.25 - .6, s * 1.25 + .6, .75, .2, .85)
            kasten(K, -2.1, 2.1, 3.8, 4.06, -.02, .18); kasten(K, -2.2, 2.2, 4.06, 4.2, -.02, .34)
            if giebel == "dreieck": prisma(K, [(-2.1, 4.2), (2.1, 4.2), (0, 4.98)], -.02, .1); [stab(K, (s * 2.2, 4.22, .16), (0, 5.02, .16), .16, .36) for s in (-1, 1)]; prisma(K, [(.32 * math.cos(a), 4.52 + .26 * math.sin(a)) for a in (2 * math.pi * i / 12 for i in range(12))], .08, .2); schmuck.loewe(0, 4.52, .62, .1, False); [schmuck.ranke(q * .28, 4.24, .55, q, .09) for q in (-1, 1)]
            elif giebel: o = (0, 4.2, 4.2, 4.2, .72); scheibe(K, o, -.02, .1, 12); q = bogen(o, 12); [stab(K, (*a, .16), (*b, .16), .16, .36) for a, b in zip(q, q[1:])]; prisma(K, [(.34 * math.cos(a), 4.54 + .26 * math.sin(a)) for a in (2 * math.pi * i / 12 for i in range(12))], .08, .2); schmuck.rosette(0, 4.54, .25, .17); [schmuck.ranke(q * .3, 4.22, .52, q, .09) for q in (-1, 1)]
    with modul("Fenster EG"):                 # 1,4 × 2,7 m mit Segmentbogen im Sockelgeschoss
        o = (0, 1.4, 1.1, 3.7, .35); gewaende(K, o, .34, .12, 7, True); schlussstein(K, 0, 3.98, .7, .42, .3, False); kasten(K, -1.05, 1.05, .92, 1.1, -.02, .2); fensterglas(o, 2, 3); schmuck.loewe(0, 4.42, .7, .22, False); [schmuck.blatt("laub_stein", q * .25, 4.45, .7, .22, 90 - q * 82, -.02, .12) for q in (-1, 1)]
    with modul("Hallenfenster"):              # 2,2 × 3,6 m Rundbogen
        o = (0, 2.2, 1.4, 3.9, 1.1); gewaende(K, o, .34, .12, 11, True); schlussstein(K, 0, 4.95, .7, .42, .3, False); kasten(K, -1.5, 1.5, 1.2, 1.4, -.02, .22); fensterglas(o, 4, 4); schmuck.girlande(0, 1.1, 2.1, .3, .12, .06, n=9); schmuck.loewe(0, 5.34, .6, .22, False)
    with modul("Gaube"):                      # Ochsenauge in Kupfer, sitzt im Mansarddach
        prisma("kupfer", [(-.95, 0), (.95, 0), (.95, 1.1), (-.95, 1.1)], -1.5, .05); prisma("kupfer", [(.95 * math.cos(a), 1.1 + .95 * math.sin(a)) for a in (math.pi * i / 12 for i in range(13))], -1.9, .05)
        for i in range(16): a, b = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16; prisma("kalkstein", [(.6 * math.cos(a), 1.0 + .68 * math.sin(a)), (.8 * math.cos(a), 1.0 + .9 * math.sin(a)), (.8 * math.cos(b), 1.0 + .9 * math.sin(b)), (.6 * math.cos(b), 1.0 + .68 * math.sin(b))], .04, .2)
        prisma("glas_warm", [(.6 * math.cos(a), 1.0 + .68 * math.sin(a)) for a in (2 * math.pi * i / 16 for i in range(16))], .04, .08); kasten("weiss", -.025, .025, .34, 1.66, .07, .12); kasten("weiss", -.58, .58, .98, 1.03, .07, .12); dreh("kupfer", [(.12, 2.0), (.2, 2.15), (.05, 2.5)], 0, 0, 8)


def fensterglas(o, teile=2, hoehen=3, d=-.3, f="glas_warm"):
    m, b, ya, k, st = o; scheibe(f, o, d - .03, d); r = b / 2; w = "weiss"
    for s in (-1, 1): kasten(w, m + s * r, m + s * (r - .07), ya, k, d - .05, d + .05)
    kasten(w, m - r, m + r, ya, ya + .07, d - .05, d + .05); kasten(w, m - r, m + r, k - .05, k + .03, d - .05, d + .05)
    R = (r * r + st * st) / (2 * st) if st else 0
    for i in range(1, teile): u = -r + i * b / teile; kasten(w, m + u - .025, m + u + .025, ya, k + (st - R + math.sqrt(max(0, R * R - u * u)) if st else 0), d - .04, d + .04)
    for i in range(1, hoehen): y = ya + (k - ya) * i / hoehen; kasten(w, m - r, m + r, y - .02, y + .02, d - .035, d + .035)


def fenstergitter(o, teile, hoehen, d=-.3): fensterglas(o, teile, hoehen, d)


import schmuck  # steht unten, weil schmuck.py die Grundkörper von oben braucht
