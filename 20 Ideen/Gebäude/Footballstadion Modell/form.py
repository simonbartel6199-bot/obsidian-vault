"""Grundform des Stadions: genauer Kreis oder Oval, mit oder ohne Dach. Alle anderen Dateien fragen hier nach.

Aufruf: stadion.py [--oval] [--ohne-dach]. Ohne Zusatz entsteht das runde Stadion mit Dach.

Ein Ort rund ums Stadion ist (t, r): t zählt von 0 bis 2 PI in 72 gleich breiten Feldern an der Fassade, r ist der Radius im runden Stadion. Im Oval wird aus r
der Abstand zu einer Leitkurve aus vier Bögen: r = 119,4 ist der Rand der Tribüne, r = 134,4 die Fassade. Alles dazwischen und darunter läuft parallel mit.
"""
import math, sys

PI = math.pi
OVAL, DACH = "--oval" in sys.argv, "--ohne-dach" not in sys.argv
FASSUNG = ("oval" if OVAL else "rund") + (" mit Dach" if DACH else " ohne Dach"); NAME = "Footballstadion " + FASSUNG
# ---------------------------------------------------------------- MASSE des Ovals
FASSADE = (147.5, 128.6, 98.0)     # halbe Länge, halbe Breite, Radius der Bögen an den Schmalseiten
R_T, R_F = 119.4, 134.4             # Rand der Tribüne und Fassade im runden Stadion
SENKE = 119.4                       # hinter den Endzonen enden die Reihen auf diesem Kreis wie im runden Stadion; dort stehen Logenbau und Videowand


def kurve(a, b, re):
    """Mittelpunkte und Radien der beiden Bögen im ersten Viertel und der Winkel, bei dem sie glatt ineinander übergehen."""
    e, h = a - re, b - re; s = (e * e - h * h) / (2 * h); return e, -s, re, b + s, math.atan2(s, e)


F = kurve(*FASSADE) if OVAL else (0, 0, R_F, R_F, .8)
VIERTEL = F[2] * F[4] + F[3] * (PI / 2 - F[4]); MASSSTAB = VIERTEL / (PI / 2 * R_F)       # Umfang der Fassade gegenüber dem Kreis


def phi(t):
    """Richtung der Fassade (Blick nach außen) am Ort t: Im Oval liegen gleich breite Felder verschieden dicht auf dem Winkel."""
    if not OVAL: return t
    q = math.floor(t / (PI / 2)); u = t - q * PI / 2; gerade = q % 2 == 0; u = u if gerade else PI / 2 - u; l = u / (PI / 2) * VIERTEL; k = F[2] * F[4]
    p = l / F[2] if l < k else F[4] + (l - k) / F[3]; return q * PI / 2 + (p if gerade else PI / 2 - p)


def t_von(p):
    """Umkehrung von phi."""
    q = math.floor(p / (PI / 2)); u = p - q * PI / 2; gerade = q % 2 == 0; u = u if gerade else PI / 2 - u
    l = F[2] * u if u < F[4] else F[2] * F[4] + F[3] * (u - F[4]); u = l / VIERTEL * PI / 2; return q * PI / 2 + (u if gerade else PI / 2 - u)


def ort(t, r):
    if not OVAL: return r * math.cos(t), r * math.sin(t)
    p = phi(t); c, s = math.cos(p), math.sin(p); g = math.atan2(abs(s), abs(c)); x, z, q = (F[0], 0, F[2]) if g < F[4] else (0, F[1], F[3]); q += r - R_F
    return math.copysign(x, c) + q * c, (z if s >= 0 else -z) + q * s


def pol(t, r, y): x, z = ort(t, r); return x, y, z


def lage(x, z):
    """(t, r) eines Punkts."""
    if not OVAL: return math.atan2(z, x), math.hypot(x, z)
    a, b = abs(x), abs(z); g = math.atan2(b, a - F[0])
    if g < F[4]: d = math.hypot(a - F[0], b) - F[2]
    else: g = math.atan2(b - F[1], a); d = math.hypot(a, b - F[1]) - F[3]
    return t_von(math.atan2(math.copysign(math.sin(g), z), math.copysign(math.cos(g), x))), d + R_F


richtung = lambda x, z: lage(x, z)[0]
radius = lambda x, z: lage(x, z)[1]


def mass(t, r):
    """Meter je Einheit von t beim Radius r; im Kreis genau r."""
    return math.dist(ort(t - 1e-4, r), ort(t + 1e-4, r)) / 2e-4 if OVAL else r


def achse(t):
    """Eigenes Achsenkreuz am Ort t: u quer, n der Radius, y die Höhe. An der Fassade wird u um den Maßstab gestreckt, damit die Felder lückenlos aneinander stoßen."""
    p = phi(t); c, s = math.cos(p), math.sin(p); a, b = ort(t, 0)
    if not OVAL: return lambda u, n, y: (-s * u + c * n, y, c * u + s * n)

    def f(u, n, y): u *= MASSSTAB if n > 126.5 else 1; return a - s * u + c * n, y, b + c * u + s * n
    return f


def weg(x, z, f, r):
    """Weg vom Punkt auf der Innenkante in Richtung f bis zur Linie mit dem Radius r. Bis zum Rand der Tribüne begrenzt ihn hinter den Endzonen auch die Senke."""
    x, z, c, s = abs(x), abs(z), abs(math.cos(f)), abs(math.sin(f))
    for mx, mz, q, ende in ((F[0], 0, F[2] + r - R_F, True), (0, F[1], F[3] + r - R_F, False)):
        a, b = x - mx, z - mz; m = a * c + b * s; w = -m + math.sqrt(max(0, q * q - a * a - b * b + m * m))
        if not ende or math.atan2(b + w * s, a + w * c) < F[4]: break
    if r > R_T: return w
    q = SENKE + r - R_T; m = x * c + z * s; v = -m + math.sqrt(q * q - x * x - z * z + m * m); return min(v, w) - .5 * math.log(1 + math.exp(-abs(v - w) / .5))


def flaeche(r):
    """Fläche innerhalb der Linie mit dem Radius r."""
    if not OVAL: return PI * r * r
    p = [ort(2 * PI * i / 720, r) for i in range(720)]; return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2


def linie(r, n=180): return [[round(v, 2) for v in ort(2 * PI * i / n, r)] for i in range(n)]


def spanne(r): return [2 * ort(0, r)[0], 2 * ort(PI / 2, r)[1]]     # Länge und Breite
