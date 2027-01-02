"""Karte Bergsee: ausgearbeitete große Gebäude. E-Werk der Stadtwerke und Brauerei entstehen hier, Arena und Fußballstadion kommen aus ihren fertigen Modellen.

Vorgabe (Simon, 02.01.2027, 09:25): „Das E-Werk der Stadt wird eine Mischung aus Battersea und Charlottenburg, das alte aus Cottbus dient als Anbau in dem die Büros sitzen. Den Gebäudekomplex rücken wir ans Flussufer, damit er parallel zum Fluss dort liegt. Die Brauerei hat als Vorbild die Kammgarn in Kaiserslautern (war keine Brauerei aber der Baustil und Gebäudestruktur) und die heutige Kulturbrauerei in Berlin.“ Dazu Arena und Stadion.
Alle Maße sind Entwurf. Jeder Bau liegt in den Koordinaten seines Bauplatzes: u längs, v quer, z Höhe über dem Gelände, alles in Metern.
"""
import base64, json, struct
from pathlib import Path
import numpy as np
import contourpy

MODELLE = Path(__file__).resolve().parent.parent.parent / "Gebäude"
ZIEGEL, KLINKER, SAND, PUTZ, GLAS, BLECH, KUPFER, TEER, SCHIEFER, ROT, HELL, STAHL = "#a5523c", "#c99a55", "#d3bd93", "#efe6d2", "#37424d", "#8b9499", "#6f9c8a", "#6d6a66", "#565b66", "#a34a34", "#ece4d3", "#5d676e"


class Bau:
    """Sammelt Flächen als Vielecke: (Punkte, Farbe). Körper liegen mit ihrer Mitte bei (u, v) und sind um w Grad gedreht; x läuft längs, y quer."""
    def __init__(self): self.f = []
    def fl(self, p, farbe, aussen=None):
        p = np.asarray(p, float)
        if aussen is not None and np.dot(np.cross(p[1] - p[0], p[2] - p[0]), aussen) < 0: p = p[::-1]
        self.f.append((p, farbe))
    def t(self, o, x, y, z): w = np.radians(o[2] if len(o) > 2 else 0); return (o[0] + x * np.cos(w) - y * np.sin(w), o[1] + x * np.sin(w) + y * np.cos(w), z)
    def r(self, o, x, y, z=0): w = np.radians(o[2] if len(o) > 2 else 0); return np.array((x * np.cos(w) - y * np.sin(w), x * np.sin(w) + y * np.cos(w), z))
    def quader(self, o, l, b, z0, z1, wand, dach=TEER):
        e = [(-l / 2, -b / 2), (l / 2, -b / 2), (l / 2, b / 2), (-l / 2, b / 2)]; n = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        for i in range(4): a, c = e[i], e[(i + 1) % 4]; self.fl([self.t(o, *a, z0), self.t(o, *c, z0), self.t(o, *c, z1), self.t(o, *a, z1)], wand, self.r(o, *n[i]))
        if dach: self.fl([self.t(o, *q, z1) for q in e], dach, (0, 0, 1))
    def im(self, o, x, y, w=0): a = self.t(o, x, y, 0); return (a[0], a[1], (o[2] if len(o) > 2 else 0) + w)
    def brust(self, o, l, b, z, h, farbe, d=.5):
        for i in (-1, 1): self.quader(self.im(o, 0, i * (b / 2 - d / 2)), l, d, z, z + h, farbe, farbe); self.quader(self.im(o, i * (l / 2 - d / 2), 0), d, b - 2 * d, z, z + h, farbe, farbe)
    def zinnen(self, o, l, b, z, farbe, a=2.6, h=1.3):
        self.brust(o, l, b, z, .9, farbe)
        for L, q, x in ((l, b, 1), (b, l, 0)):
            n = max(2, round(L / a))
            for i in range(n + (x == 1)):
                t = -L / 2 + .7 + (L - 1.4) * (i + (x == 0) * .5) / n
                for j in (-1, 1): self.quader(self.im(o, *((t, j * (q / 2 - .25)) if x else (j * (q / 2 - .25), t))), *((1.3, .5) if x else (.5, 1.3)), z + .9, z + .9 + h, farbe, farbe)
    def sattel(self, o, l, b, z, h, dach, giebel, ue=.5):
        k = h / (b / 2)
        for j in (-1, 1):
            self.fl([self.t(o, -l / 2 - ue, j * (b / 2 + ue), z - ue * k), self.t(o, l / 2 + ue, j * (b / 2 + ue), z - ue * k), self.t(o, l / 2 + ue, 0, z + h), self.t(o, -l / 2 - ue, 0, z + h)], dach, (0, 0, 1))
            self.fl([self.t(o, j * l / 2, -b / 2, z), self.t(o, j * l / 2, b / 2, z), self.t(o, j * l / 2, 0, z + h)], giebel, self.r(o, j, 0))
    def staffel(self, o, x, b, z, h, farbe, n=5, d=.8, j=1):
        """Staffelgiebel an der Stirnseite bei x."""
        for i in range(n): self.quader(self.im(o, x, 0), d, b * (1 - i / n) + .6, z + h * i / n, z + h * (i + 1) / n + .9, farbe, HELL)
    def bogen(self, o, l, b, z, h, dach, giebel, n=10):
        """Tonnendach mit Kreisabschnitt, First längs."""
        R = (b * b / 4 + h * h) / (2 * h); a = np.arcsin(b / 2 / R); w = np.linspace(-a, a, n + 1); y, k = R * np.sin(w), z + h - R + R * np.cos(w)
        for i in range(n): self.fl([self.t(o, -l / 2, y[i], k[i]), self.t(o, l / 2, y[i], k[i]), self.t(o, l / 2, y[i + 1], k[i + 1]), self.t(o, -l / 2, y[i + 1], k[i + 1])], dach, (0, 0, 1))
        for j in (-1, 1): self.fl([self.t(o, j * l / 2, c, e) for c, e in zip(y, k)], giebel, self.r(o, j, 0))
    def zelt(self, o, l, b, z, h, farbe, first=0, ue=.4):
        e = [(-l / 2 - ue, -b / 2 - ue), (l / 2 + ue, -b / 2 - ue), (l / 2 + ue, b / 2 + ue), (-l / 2 - ue, b / 2 + ue)]; s = [(-first / 2, 0), (first / 2, 0), (first / 2, 0), (-first / 2, 0)]
        for i in range(4):
            k = (i + 1) % 4; p = [self.t(o, *e[i], z), self.t(o, *e[k], z), self.t(o, *s[k], z + h)] + ([self.t(o, *s[i], z + h)] if s[i] != s[k] else []); self.fl(p, farbe, (0, 0, 1))
    def rund(self, o, r0, r1, z0, z1, farbe, n=12, deckel=None):
        w = np.linspace(0, 2 * np.pi, n + 1) + np.pi / n
        for i in range(n): A, E = w[i], w[i + 1]; M = (A + E) / 2; self.fl([self.t(o, r0 * np.cos(A), r0 * np.sin(A), z0), self.t(o, r0 * np.cos(E), r0 * np.sin(E), z0)] + ([self.t(o, r1 * np.cos(E), r1 * np.sin(E), z1), self.t(o, r1 * np.cos(A), r1 * np.sin(A), z1)] if r1 > .05 else [self.t(o, 0, 0, z1)]), farbe, self.r(o, np.cos(M), np.sin(M), .01))
        if deckel: self.fl([self.t(o, r1 * np.cos(a), r1 * np.sin(a), z1) for a in w[:-1]], deckel, (0, 0, 1))
    def wand(self, o, l, b, s):
        """Punkt auf Wand s (0 = -y, 1 = +x, 2 = +y, 3 = -x): (t, z, Abstand) und halbe Wandlänge."""
        if s % 2: j = 1 if s == 1 else -1; return (lambda t, z, d=.08: self.t(o, j * (l / 2 + d), t, z)), b / 2, self.r(o, j, 0)
        j = 1 if s == 2 else -1; return (lambda t, z, d=.08: self.t(o, t, j * (b / 2 + d), z)), l / 2, self.r(o, 0, j)
    def feld(self, o, l, b, s, t0, t1, z0, z1, farbe, d=.06): q, _, n = self.wand(o, l, b, s); self.fl([q(t0, z0, d), q(t1, z0, d), q(t1, z1, d), q(t0, z1, d)], farbe, n)
    def fenster(self, o, l, b, s, n, br, z0, z1, art="recht", rahmen=HELL, a=None, e=None, glas=GLAS, rb=.28):
        """n Fenster von a bis e auf Wand s; z1 ist der Scheitel. art: recht, rund, spitz, segment."""
        q, L, nn = self.wand(o, l, b, s); a, e = -L if a is None else a, L if e is None else e
        for i in range(n):
            m = a + (e - a) * (i + .5) / n
            for r, f, d in (((br / 2 + rb, rahmen, .07),) if rahmen else ()) + ((br / 2, glas, .14),):
                zb = z0 - (rb if f != glas else 0); zo = z1 + (rb if f != glas else 0)
                if art == "recht": k = [(r, zo), (-r, zo)]
                elif art == "spitz": h = r * 1.7; k = [(r * (1 - x ** 1.8), zo - h + h * x) for x in (0, .4, .75)] + [(0, zo)] + [(-r * (1 - x ** 1.8), zo - h + h * x) for x in (.75, .4, 0)]
                else: h = r if art == "rund" else r * .4; k = [(r * np.cos(w), zo - h + h * np.sin(w)) for w in np.linspace(0, np.pi, 7)]
                self.fl([q(m - r, zb, d), q(m + r, zb, d)] + [q(m + x, z, d) for x, z in k], f, nn)
    def lisenen(self, o, l, b, s, n, br, z0, z1, farbe, d=.35):
        L = (b if s % 2 else l) / 2
        for i in range(n + 1):
            t = -L + br / 2 + (2 * L - br) * i / n; x, y = ((1 if s == 1 else -1) * (l / 2 + d / 2), t) if s % 2 else (t, (1 if s == 2 else -1) * (b / 2 + d / 2)); self.quader(self.im(o, x, y), *((d, br) if s % 2 else (br, d)), z0, z1, farbe, farbe)
    def band(self, o, l, b, z0, z1, farbe, d=.2): self.quader(o, l + 2 * d, b + 2 * d, z0, z1, farbe, farbe)


def ewerk():
    """E-Werk der Stadtwerke. u läuft flussaufwärts (Norden), v vom Fluss weg; der Fluss liegt bei v < -60."""
    B = Bau(); M = -37.
    # Kesselhaus nach Battersea: hoher Block, vier Ecktürme mit hellen Schornsteinen
    K = (M, 8); B.quader(K, 78, 34, 0, 30, ZIEGEL); B.quader(K, 70, 26, 30, 34, ZIEGEL); B.brust(K, 78, 34, 30, 1, SAND); B.brust(K, 70, 26, 34, .9, SAND); B.quader((M, 8), 54, 7, 34, 36.5, STAHL, BLECH)
    for s in (0, 2): B.lisenen(K, 78, 34, s, 15, 1.5, 15, 29, "#96472f"); B.fenster(K, 78, 34, s, 15, 1.7, 21.5, 28, "recht", None)
    for s in (1, 3): B.lisenen(K, 78, 34, s, 6, 1.3, 2, 29, "#96472f"); B.fenster(K, 78, 34, s, 6, 1.5, 6, 28, "recht", None, a=-10.5, e=10.5)
    for i in (-1, 1):
        for j in (-1, 1):
            T = (M + i * 40, 8 + j * 18); B.quader(T, 12.5, 12.5, 0, 33, ZIEGEL); B.band(T, 12.5, 12.5, 32, 33, SAND); B.quader(T, 11, 11, 33, 35.5, ZIEGEL); B.quader(T, 9.6, 9.6, 35.5, 38, SAND)
            for s in range(4): B.lisenen(T, 12.5, 12.5, s, 4, 1, 16, 32, "#96472f", .3); B.fenster(T, 12.5, 12.5, s, 2, .8, 18, 31, "recht", None, a=-2.8, e=2.8)
            B.rund(T, 3.7, 2.9, 38, 61, HELL, 16); B.rund(T, 4, 4, 38, 39.5, PUTZ, 16, PUTZ); B.rund(T, 3.3, 3.3, 59.6, 60.6, PUTZ, 16); B.rund(T, 2.9, 2.9, 61, 61.1, "#3d3a38", 16, "#3d3a38")
    # Turbinenhallen an beiden Langseiten, am Fluss mit hohen Rundbogenfenstern
    F = (M, -21); B.quader(F, 92, 24, 0, 17, ZIEGEL, None); B.bogen(F, 92, 24, 17, 4.5, BLECH, ZIEGEL); B.quader(F, 76, 5, 20.6, 22.4, GLAS, "#a9bcc4"); B.band(F, 92, 24, 16.3, 17, SAND, .35)
    H = (M, 35); B.quader(H, 92, 20, 0, 15, ZIEGEL, None); B.bogen(H, 92, 20, 15, 3.8, BLECH, ZIEGEL); B.quader(H, 76, 4.5, 18, 19.6, GLAS, "#a9bcc4"); B.band(H, 92, 20, 14.3, 15, SAND, .35)
    for a, e in ((-46, -23), (23, 46)): B.fenster(F, 92, 24, 0, 5, 3.1, 2.4, 14.4, "rund", PUTZ, a=a, e=e)
    for q, b in ((F, 24), (H, 20)):
        for s in (1, 3): B.fenster(q, 92, b, s, 3, 3.1, 2.4, 13.6, "rund", PUTZ)
    S = (M, 49.5); B.quader(S, 72, 9, 0, 10, ZIEGEL); B.brust(S, 72, 9, 10, .8, SAND); B.fenster(S, 72, 9, 2, 18, 1.6, 1.5, 4.3, "segment", PUTZ); B.fenster(S, 72, 9, 2, 18, 1.6, 6, 8.8, "segment", PUTZ); B.fenster(H, 92, 20, 2, 18, 2, 11, 13.6, "segment", PUTZ)
    # Schauseite am Fluss nach Charlottenburg: fünf Achsen, vier Geschosse, Segmentgiebel zwischen zwei Türmen, dahinter die quer liegende Maschinenhalle mit Bogendach
    Q = (M, -28, 90); B.quader(Q, 32, 30, 0, 19.5, ZIEGEL, None); B.bogen(Q, 32, 30, 19.5, 6, BLECH, ZIEGEL); B.quader(Q, 24, 5, 25, 26.8, GLAS, "#a9bcc4"); V = (M, -43.6); B.quader(V, 30, 1, 0, 19.5, ZIEGEL, SAND); G = (M, -44.1, 90); B.bogen(G, 1.2, 30, 19.5, 6.6, SAND, ZIEGEL); B.band((M, -44), 30, .6, 19, 19.7, SAND, .2)
    for e, art, z0, z1 in ((0, "rund", 1, 4.6), (1, "segment", 6, 9.2), (2, "segment", 10.6, 13.8), (3, "rund", 15.2, 18.4)):
        for a in range(5): m = -12 + 6 * a; B.feld(V, 30, 1, 0, m - 2, m + 2, z0 - .5, z1 + .35, PUTZ, .05)
        B.fenster(V, 30, 1, 0, 5, 2.1, z0, z1, art, KLINKER, rb=.3)
    B.lisenen(V, 30, 1, 0, 5, .9, 0, 19, ZIEGEL, .4); q = (M, -44.7); B.fenster(q, 30, 0, 0, 5, 1.6, 20.6, 23.8, "rund", PUTZ, a=-10, e=10)
    for i in (-1, 1):
        T = (M + i * 19.2, -40.6); B.quader(T, 8.4, 8.4, 0, 27.5, ZIEGEL); B.band(T, 8.4, 8.4, 19, 19.7, SAND); B.band(T, 8.4, 8.4, 26.6, 27.5, SAND, .35); B.zelt(T, 8.4, 8.4, 27.5, 9.5, KUPFER, ue=.6); B.rund(T, .25, .02, 36.5, 40, STAHL, 6)
        for s in (0, 1, 3): B.feld(T, 8.4, 8.4, s, -2.6, 2.6, 20.6, 26, PUTZ, .05); B.fenster(T, 8.4, 8.4, s, 3, 1, 21, 25.4, "rund", KLINKER, a=-2.7, e=2.7, rb=.2); [B.fenster(T, 8.4, 8.4, s, 1, 1.5, z, z + 3.2, "segment", PUTZ) for z in (1.2, 6, 10.6, 15.2)]
    # Büro-Anbau nach dem alten E-Werk in Cottbus: drei parallele Körper, die Stirnseiten zum Fluss
    A = 57.; O = "#b0603f"; GR = "#5f8f6c"; m = (A, -24, -90); B.quader(m, 42, 17, 0, 11, O, None); B.sattel(m, 42, 17, 11, 11.5, ROT, O); B.band(m, 42, 17, 10.4, 11, GR, .15)
    for j, s in ((1, 1), (-1, 3)):
        B.staffel(m, j * 21, 17, 11, 11.5, O, 7); e = (*B.im(m, 0, 0)[:2], -90); B.fenster(e, 42.8, 17, s, 3, 2.9, 1.6, 12.4, "spitz", PUTZ, a=-6.6, e=6.6); B.fenster(e, 42.8, 17, s, 1, 1.9, 14.3, 18.6, "spitz", PUTZ)
        for i in (-1, 1): T = B.im(m, j * 21, i * 8.6); B.quader(T, 2, 2, 0, 14.6, O); B.zelt(T, 2, 2, 14.6, 4.5, GR, ue=.15)
    for s in (0, 2): B.fenster(m, 42, 17, s, 7, 2.3, 8.3 if s == 0 else 2, 10.2 if s == 0 else 9.4, "segment" if s == 0 else "spitz", PUTZ)
    c = (A - 16, -20, -90); B.quader(c, 32, 15, 0, 7.5, O); B.zinnen(c, 32, 15, 7.5, O); B.band(c, 32, 15, 6.9, 7.4, GR, .15); [B.fenster(c, 32, 15, s, n, 2, 1.4, 6, "spitz", PUTZ) for s, n in ((1, 4), (2, 8), (0, 8), (3, 4))]
    B.quader((A - 19, 1), 4.2, 4.2, 0, 6, O, SAND); B.rund((A - 19, 1), 1.7, 1.1, 6, 29, O, 8); B.rund((A - 19, 1), 1.5, 1.5, 27.6, 28.6, GR, 8); B.rund((A - 19, 1), 1.1, 1.1, 29, 29.1, "#3d3a38", 8, "#3d3a38")
    d = (A + 16, -20, -90); B.quader(d, 34, 15, 0, 10.5, O); B.zelt(d, 34, 15, 10.5, 7, ROT, first=19); B.band(d, 34, 15, 9.9, 10.5, GR, .15)
    for s, n in ((1, 4), (0, 9), (2, 9), (3, 4)): B.fenster(d, 34, 15, s, n, 1.5, 1.3, 4.2, "spitz", PUTZ); B.fenster(d, 34, 15, s, n, 1.5, 6, 9, "spitz", PUTZ)
    for i in (-1, 1): T = B.im(d, 17, i * 7.5); B.quader(T, 2.6, 2.6, 0, 13, O); B.zelt(T, 2.6, 2.6, 13, 6, GR, ue=.2)
    v = (A - 34.7, -12); B.quader(v, 23, 4, 4.6, 8.2, GLAS, BLECH); [B.quader((A - 34.7 + x, -12), .8, 3, 0, 4.6, O) for x in (-6, 6)]      # verglaster Gang zum Hauptbau
    # Umspannwerk und Werkstatt auf der Stadtseite
    U = (62, 30); B.quader(U, 46, 17, 0, 8, ZIEGEL); B.zinnen(U, 46, 17, 8, ZIEGEL, 3.2, 1); [B.fenster(U, 46, 17, s, n, 2.2, 1.5, 6.4, "rund", PUTZ) for s, n in ((0, 10), (2, 10), (1, 3), (3, 3))]
    for i in range(4): x = 44 + 12 * i; B.quader((x, 48), 5, 3.6, 0, 3.4, "#7c8b86", "#7c8b86"); [B.rund((x + a, 48), .25, .2, 3.4, 5, "#8a5a3c", 6) for a in (-1.5, 0, 1.5)]
    for i in range(5): x = 38 + 12 * i; B.quader((x, 48), .4, .4, 0, 8.5, STAHL); B.quader((x, 54), .4, .4, 0, 8.5, STAHL); B.quader((x, 51), .5, 7, 8.5, 9, STAHL, STAHL)
    # Kai: alter Portalkran der Kohlekähne
    k = (M - 42, -53); [B.quader((k[0] + a, k[1] + b), .6, .6, 0, 9, STAHL) for a in (-4, 4) for b in (-3, 3)]; B.quader(k, 9.4, 7.4, 9, 10, STAHL, STAHL); B.quader((k[0], k[1] + 1), 4, 4, 10, 13.5, "#7d3a2c", BLECH); B.fl([(k[0] - .5, k[1] - 1, 12.5), (k[0] + .5, k[1] - 1, 12.5), (k[0] + .3, k[1] - 17, 21), (k[0] - .3, k[1] - 17, 21)], STAHL, (0, 0, 1)); return B


def brauerei():
    """Brauerei an der Brauereistraße. v < 0 ist Norden mit dem Klosterboulevard, u < 0 Westen mit der Brauereistraße."""
    B = Bau(); N, Y = ZIEGEL, KLINKER
    def geschosse(o, l, b, waende, zs, br, art="rund", rahmen=Y):
        for s, n in waende:
            for z0, z1 in zs: B.fenster(o, l, b, s, n, br, z0, z1, art, rahmen)
    # Sudhaus mit Eckturm nach der Kulturbrauerei: gelbe Bänder, Zinnen, kupferne Haube
    s = (-63, -52, 90); B.quader(s, 34, 17, 0, 20, N); B.zinnen(s, 34, 17, 20, Y); [B.band(s, 34, 17, z, z + .5, Y, .12) for z in (4.6, 9, 13.2, 17.4)]; geschosse(s, 34, 17, ((0, 8), (2, 8), (1, 4)), ((1, 4.2), (5.6, 8.6), (9.9, 12.8), (14.1, 17)), 1.7); B.zelt((-63, -48), 7, 7, 20, 4.5, KUPFER); B.rund((-63, -48), 1, 1, 24, 26, KUPFER, 8, KUPFER)
    T = (-66, -70); B.quader(T, 10, 10, 0, 30, N); [B.band(T, 10, 10, z, z + .6, Y, .15) for z in (6, 13, 20, 28.6)]; B.zinnen(T, 10, 10, 30, Y, 2.2, 1.5); B.zelt(T, 6.5, 6.5, 30, 8.5, KUPFER)
    for i in (-1, 1):
        for j in (-1, 1): q = (T[0] + i * 4.8, T[1] + j * 4.8); B.rund(q, .4, 1.5, 24, 26.5, Y, 8); B.rund(q, 1.5, 1.5, 26.5, 33.5, N, 8); B.rund(q, 1.8, .03, 33.5, 38, KUPFER, 8)
    for w in range(4): B.fenster(T, 10, 10, w, 2, 1.3, 21.5, 27.4, "rund", Y, a=-3, e=3); B.fenster(T, 10, 10, w, 1, 2, 8, 12, "rund", Y); B.fenster(T, 10, 10, w, 1, 2, 15, 19, "rund", Y)
    # Langer Vorderbau nach der Kammgarn: Sandstein, Rundbogenfenster, Mittelbau mit Durchfahrt; im Erdgeschoss der Ausschank
    f = (16, -68); B.quader(f, 109, 14, 0, 11, SAND, None); B.sattel(f, 109, 14, 11, 3.6, SCHIEFER, SAND); [B.band(f, 109, 14, z, z + .4, HELL, .2) for z in (5.2, 10.6)]
    for a, e in ((-54.5, -11), (11, 54.5)):
        for w in (0, 2): B.fenster(f, 109, 14, w, 11, 2, 1, 4.6, "rund", HELL, a=a, e=e); B.fenster(f, 109, 14, w, 11, 2, 6.3, 9.8, "rund", HELL, a=a, e=e)
    for w in (1, 3): B.fenster(f, 109, 14, w, 3, 2, 6.3, 9.8, "rund", HELL); B.fenster(f, 109, 14, w, 3, 2, 1, 4.6, "rund", HELL)
    r = (16, -68); B.quader(r, 22, 18, 0, 15, SAND, None); q = (16, -68, 90); B.sattel(q, 18, 22, 15, 6, SCHIEFER, SAND); [B.staffel(q, j * 9, 22, 15, 6, SAND, 5) for j in (-1, 1)]; B.band(r, 22, 18, 14.4, 15, HELL, .25); B.band(r, 22, 18, 5.6, 6, HELL, .2)
    for w in (0, 2): B.fenster(r, 22, 18, w, 1, 5, 0, 5.2, "rund", HELL, glas="#2b2724"); B.fenster(r, 22, 18, w, 4, 1.6, 1, 4.6, "rund", HELL, a=-10.5, e=10.5) if 0 else None; B.fenster(r, 22, 18, w, 2, 1.8, 1, 4.6, "rund", HELL, a=-14, e=14); B.fenster(r, 22, 18, w, 5, 1.9, 7, 13.4, "rund", HELL); B.fenster(r, 22.9, 18.9, w, 1, 2.6, 16.2, 19.4, "rund", HELL)
    g = (-46, -67.5); B.quader(g, 15, 5, 0, 7.5, N); B.zinnen(g, 15, 5, 7.5, Y); [B.fenster(g, 15, 5, w, 1, 5, 0, 5.6, "rund", Y, glas="#2b2724") for w in (0, 2)]      # Tor zum ersten Hof
    # Kesselhaus nach der Kammgarn: ein hohes Geschoss, Staffelgiebel, große Rundbogenfenster; daneben der Schornstein
    k = (-12, -20); B.quader(k, 32, 20, 0, 10, SAND, None); B.sattel(k, 32, 20, 10, 7, SCHIEFER, SAND); B.band(k, 32, 20, 9.4, 10, HELL, .2)
    for j, w in ((1, 1), (-1, 3)): B.staffel(k, j * 16, 20, 10, 7, SAND, 6); B.fenster(k, 32.9, 20, w, 3, 4, .8, 8.6, "rund", HELL); B.fenster(k, 32.9, 20, w, 1, 2.6, 11.2, 14.4, "rund", HELL)
    for w in (0, 2): B.fenster(k, 32, 20, w, 6, 3.4, 1.6, 8.4, "rund", HELL)
    c = (11, -20); B.quader(c, 6, 6, 0, 8, N, SAND); B.quader(c, 5.2, 5.2, 8, 9.5, Y, Y); B.rund(c, 2.5, 1.6, 9.5, 54, N, 12); [B.rund(c, a, a, z, z + .8, Y, 12) for a, z in ((2.15, 30), (2.2, 51), (2, 52.6))]; B.rund(c, 1.6, 1.6, 54, 54.1, "#3d3a38", 12, "#3d3a38")
    m = (-10, 3); B.quader(m, 40, 15, 0, 9, N, None); B.sattel(m, 40, 15, 9, 4.6, ROT, N); B.band(m, 40, 15, 8.4, 9, Y, .15); geschosse(m, 40, 15, ((0, 9), (2, 9), (1, 3), (3, 3)), ((1.2, 7.6),), 2.3); B.quader(m, 26, 2.6, 12.6, 14.2, GLAS, "#a9bcc4")      # Maschinenhaus
    # Gär- und Lagerhaus: wenige kleine Fenster, Blendbögen, Zinnen, zwei Treppentürme
    g = (62, -14, 90); B.quader(g, 82, 21, 0, 16, N); B.zinnen(g, 82, 21, 16, Y, 3); [B.band(g, 82, 21, z, z + .45, Y, .12) for z in (4.4, 14.4)]
    for w, n in ((0, 18), (2, 18), (1, 5), (3, 5)): B.fenster(g, 82, 21, w, n, 3, 5.4, 13.6, "rund", Y, glas="#b8674b"); B.fenster(g, 82.2, 21.2, w, n, .9, 7, 8.6, "recht", None); B.fenster(g, 82.2, 21.2, w, n, .9, 10.2, 11.8, "recht", None); B.fenster(g, 82, 21, w, n, 1.5, 1, 3.6, "segment", Y)
    for j in (-1, 1): T = (52, -14 + j * 26); B.quader(T, 8, 8, 0, 20.5, N); B.zinnen(T, 8, 8, 20.5, Y, 2.2, 1.2); B.zelt(T, 5.5, 5.5, 20.5, 5, KUPFER); [B.fenster(T, 8, 8, w, 1, 1.4, z, z + 3, "rund", Y) for w in (0, 2, 3) for z in (2, 7, 12, 16.6)]
    # Pferdeställe und Böttcherei an der Brauereistraße
    p = (-65, 8, 90); B.quader(p, 72, 14, 0, 8, N, None); B.sattel(p, 72, 14, 8, 5, ROT, N); B.band(p, 72, 14, 4, 4.4, Y, .12); geschosse(p, 72, 14, ((0, 16), (2, 16)), ((.4, 3.4), (5, 7.2)), 1.9, "segment"); q = (-65, 8); B.quader(q, 16, 12, 0, 12, N, None); B.sattel(q, 16, 12, 12, 4.5, ROT, N); [B.staffel(q, j * 8, 12, 12, 4.5, Y, 5) for j in (-1, 1)]; [B.fenster(q, 16, 12, w, 1, 3.4, 0, 4.6, "rund", Y, glas="#4a3526") for w in (1, 3)]; [B.fenster(q, 16, 12, w, 2, 1.8, 6.5, 10.5, "rund", Y) for w in (1, 3)]
    # Flaschenabfüllung: Hallen mit Sheddach wie in der Kammgarn
    h = (21, 52); l, b, n = 76, 44, 9; B.quader(h, l, b, 0, 6.5, N, None); [B.fenster(h, l, b, w, a, 2.4, 1.2, 5.4, "segment", Y) for w, a in ((0, 18), (2, 18), (1, 9), (3, 9))]
    for i in range(n):
        x0, x1 = (-l / 2 + l * i / n, -l / 2 + l * (i + 1) / n); z0, z1 = 6.5, 10; P = lambda x, y, z: B.t(h, x, y, z); B.fl([P(x0, -b / 2, z1), P(x1, -b / 2, z0), P(x1, b / 2, z0), P(x0, b / 2, z1)], "#8f5a47", (0, 0, 1)); B.fl([P(x0 - .02, -b / 2, z0), P(x0 - .02, b / 2, z0), P(x0 - .02, b / 2, z1), P(x0 - .02, -b / 2, z1)], "#b9ccd2", (-1, 0, 0)); [B.fl([P(x0, j * b / 2, z0), P(x1, j * b / 2, z0), P(x0, j * b / 2, z1)], N, (0, j, 0)) for j in (-1, 1)]
    # Verwaltung mit Türmchen und Brücke zur Abfüllung
    v = (-46, 66); B.quader(v, 40, 15, 0, 11.5, SAND); B.zelt(v, 40, 15, 11.5, 5, SCHIEFER, first=25); [B.band(v, 40, 15, z, z + .4, HELL, .15) for z in (4, 7.7, 11)]; geschosse(v, 40, 15, ((0, 10), (2, 10), (1, 3), (3, 3)), ((1, 3.5), (4.9, 7.2), (8.4, 10.6)), 1.5, "segment", HELL); T = (-64, 60); B.quader(T, 6, 6, 0, 17, SAND); B.band(T, 6, 6, 16.4, 17, HELL); B.zelt(T, 6, 6, 17, 7, KUPFER); [B.fenster(T, 6, 6, w, 2, 1, 12.5, 15.8, "rund", HELL, a=-2, e=2) for w in range(4)]
    B.quader((-21.5, 64), 10, 3.4, 5, 8.2, STAHL, SCHIEFER); [B.fenster((-21.5, 64), 10, 3.4, w, 4, 1.5, 5.8, 7.6, "recht", HELL) for w in (0, 2)]; return B


def _glb(datei, teile, dz):
    """Liest ausgewählte Teile eines fertigen Modells und rundet ihre Ecken auf ein Raster. teile: (Anfang des Namens, Raster waagrecht, Raster senkrecht, Farbe oder None)."""
    d = (MODELLE / datei).read_bytes(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20 + n]); bin_ = d[28 + n:]; typ = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}; zahl = {"SCALAR": 1, "VEC3": 3}; aus = {}
    def lesen(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = zahl[a["type"]]; return np.frombuffer(bin_, np.dtype(typ[a["componentType"]]), a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    for e in j["nodes"]:
        name = e.get("name", ""); t = next((t for t in teile if name.startswith(t[0])), None)
        if t is None or "mesh" not in e: continue
        for p in j["meshes"][e["mesh"]]["primitives"]:
            P = lesen(p["attributes"]["POSITION"]).astype(float); I = lesen(p["indices"]).ravel() if "indices" in p else np.arange(len(P)); g = np.array((t[1], t[2], t[1])); T = (np.round(P[I] / g) * g).reshape(-1, 3, 3); T = T[np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])).sum(1) > 1e-6]
            if not len(T): continue
            s = np.round(T * 100).astype(int); s = np.take_along_axis(s, np.lexsort((s[:, :, 2], s[:, :, 1], s[:, :, 0]), axis=1)[:, :, None], 1).reshape(len(s), 9); _, u = np.unique(s, axis=0, return_index=True); T = T[np.sort(u)]
            f = t[3] or "#" + "".join(f"{round(255 * min(1, c) ** (1 / 2.2)):02x}" for c in j["materials"][p["material"]]["pbrMetallicRoughness"]["baseColorFactor"][:3]); aus.setdefault(f, []).append(np.stack([T[:, :, 0], T[:, :, 2], T[:, :, 1] + dz], -1))
    return {f: np.concatenate(t) for f, t in aus.items()}


def stadion():
    """Fußballstadion am Wasser aus seinem fertigen Modell: Tribünen, Türme, Häuser zur Straße, Wasserfront, Wellendach. Innenräume, Sitze und Treppen bleiben weg."""
    T = [(f"Tribüne {n}|stufe", .5, .5, "#3f6b94") for n in ("Straße", "Wasser", "Ost")] + [("Tribüne West|stufe", 1, .5, "#b0392c"), ("Eckrang|stufe", 1.5, .5, "#3f6b94")] + [(f"Tribüne {n}|beton", 1, 1, "#b9b6ae") for n in ("Straße", "Wasser", "Ost", "West")] + [("Eckrang|beton", 1, 1, "#b9b6ae"), ("Logen|weiss", 1, .5, None), ("Logen|glas", 1, .5, "#4f6c7d")]
    T += [(f"Turm {n}|{m}", .5, .25, f) for n in ("links", "rechts") for m, f in (("boden", None), ("weiss", "#f2efe8"), ("glas", "#7fa3b5"), ("zink", "#8d979c"))] + [(f"Häuser des Stadions|{m}", .5, .5, None) for m in ("stein", "schiefer", "weiss", "kamin", "kupfer", "zink")] + [(f"Feld|{m}", .01, .01, None) for m in ("rasen", "rand", "linie")] + [("Feld|pflaster", .5, .01, "#cfc6b4"), ("Park|rasen", .5, .1, "#6f9a4c")]
    return _glb("Fußballstadion Modell/Fussballstadion.glb", T + [("Wasserfront|", .5, .25, None), ("Dach|membran", 1, .1, "#f4f1e8"), ("Dach|dachled", .5, .5, None), ("Dachwand", .5, .5, None), ("Verkleidung Ost|schleier", .5, .5, "#dcc79f"), ("Verkleidung West|schleier", .5, .5, "#dcc79f"), ("Verkleidung Ost|weiss", 1, 1, "#f2efe8"), ("Verkleidung West|weiss", 1, 1, "#f2efe8")], .4)


def arena():
    """Arena zwischen den Häusern aus ihrem fertigen Modell: Außenwände, Glasfront mit LED-Streben, Kopfbauten, Druckring und Foliendach. Das Spielfeld liegt 6 m unter der Straße und ist von außen nicht zu sehen."""
    d = _glb("Sportarena Modell/Sportarena.glb", [("Dachrand", .5, .5, "#3a3c40"), ("Dach|Folienkissen", 1, .25, "#e3edf2"), ("Dach|Foyerdach", 1, .5, "#cfdde4"), ("Dach|Klemmleisten", .5, .25, "#6b7076"), ("Fassade|Glasfront", .1, .1, "#5f8296"), ("Fassade|Streben", .1, .1, None), ("Fassade|Fensterbänder", .1, .1, "#e9b866"), ("Fassade|Außenwand", .1, .1, "#77716a"), ("Fassade|", .05, .05, None)], -6); B = Bau()
    for j in (-1, 1):      # je ein Mietshaus der Gründerzeit schließt die Lücke zu den Nachbarn
        o = (72.5 * j, 39); B.quader(o, 24, 16, 0, 17, ("#d8c19a", "#b5705a")[j > 0], None); B.band(o, 24, 16, 16.4, 17, HELL, .3); B.band(o, 24, 16, 4.4, 4.8, HELL, .2); B.zelt(o, 24, 16, 17, 4.5, SCHIEFER, first=16, ue=.3)
        for s in (0, 2): [B.fenster(o, 24, 16, s, 8, 1.2, z, z + 2.2, "recht") for z in (5.8, 9.4, 13)]; B.fenster(o, 24, 16, s, 5, 3, .5, 3.6, "recht")
    for p, f in B.f: d[f] = np.concatenate(([d[f]] if f in d else []) + [np.array([[p[0], p[i], p[i + 1]] for i in range(1, len(p) - 1)])])
    return d


NAMEN = {"Stadtwerke und E-Werk": ("ewerk", 0), "Brauerei": ("brauerei", 0), "Arena zwischen den Häusern": ("arena", 2), "Fußballstadion am Wasser": ("stadion", 0)}; _speicher = {}


def dreiecke(name):
    """Alle Dreiecke eines Baus je Farbe, in den Koordinaten des Bauplatzes."""
    if name not in _speicher:
        B = globals()[name](); d = B
        if isinstance(B, Bau):
            d = {}
            for p, f in B.f: d.setdefault(f, []).extend([p[0], p[i], p[i + 1]] for i in range(1, len(p) - 1))
            d = {f: np.array(t) for f, t in d.items()}
        _speicher[name] = (B, d)
    return _speicher[name]


def _farbe(f, k): return "#" + "".join(f"{max(0, min(255, round(int(f[i:i + 2], 16) * k))):02x}" for i in (1, 3, 5))


def _toene(d):
    """Für die Draufsicht: das Dach des Stadions in vier Helligkeiten nach der Neigung, damit die Wellen zu sehen sind; Spielfeldlinien und Klemmleisten zeichnet plan() selbst."""
    aus = {}
    for f, t in d.items():
        if f in ("#6b7076", "#f5f7f2"): continue
        if f != "#f4f1e8": aus[f] = t; continue
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n *= np.where(n[:, 2:] < 0, -1, 1); k = np.clip(np.round(4 * (n[:, 0] - n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-9)), -2, 2).astype(int)
        for i in range(-2, 3):
            if (k == i).any(): aus[_farbe(f, .94 + .045 * i)] = t[k == i]
    return aus


def _aufsicht(d, m=.3):
    """Draufsicht eines Modells aus Dreiecken: in jedem Rasterpunkt zählt die oberste Fläche, daraus werden Umrisse je Farbe."""
    alle = np.concatenate([t.reshape(-1, 3) for t in d.values()]); u0, v0 = alle[:, :2].min(0) - 2 * m; nx, ny = np.ceil((alle[:, :2].max(0) - (u0, v0)) / m).astype(int) + 3; Z = np.full((ny, nx), -99.); F = np.full((ny, nx), -1)
    for i, t in enumerate(d.values()):
        for a, b, c in t:
            D = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(D) < 1e-6: continue
            (x0, y0), (x1, y1) = (np.floor((np.minimum(np.minimum(a, b), c)[:2] - (u0, v0)) / m).astype(int), np.ceil((np.maximum(np.maximum(a, b), c)[:2] - (u0, v0)) / m).astype(int)); X, Y = np.meshgrid(u0 + m * np.arange(x0, x1 + 1), v0 + m * np.arange(y0, y1 + 1))
            g = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / D; h = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / D; z = a[2] + g * (b[2] - a[2]) + h * (c[2] - a[2]); s = (slice(y0, y1 + 1), slice(x0, x1 + 1)); ok = (g > -1e-6) & (h > -1e-6) & (g + h < 1 + 1e-6) & (z > Z[s]); Z[s][ok] = z[ok]; F[s][ok] = i
    aus = []
    for i, f in [(-1, "#c9c4b8"), *enumerate(d)]:
        M = (F == i if i >= 0 else F >= 0).astype(float)
        if M.sum() * m * m < 8: continue
        r = [p for p in contourpy.contour_generator(u0 + m * np.arange(nx), v0 + m * np.arange(ny), M).lines(.5) if abs(np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1])) / 2 > 5]
        if r: aus.append((f, r))
    return aus


def plan(s, _pf):
    """Draufsicht der vier Bauten für die Karten."""
    o = []; w = o.append
    for q in s["bau"]["plaetze"]:
        if q["name"] not in NAMEN: continue
        n, dv = NAMEN[q["name"]]; B, d = dreiecke(n); c, e = np.cos(np.radians(q["w"])), np.sin(np.radians(q["w"])); auf = lambda p: np.c_[q["mitte0"][0] + p[:, 0] * c - (p[:, 1] + dv) * e, q["mitte0"][1] + p[:, 0] * e + (p[:, 1] + dv) * c]
        w(f'<!-- {q["nr"]} {q["name"]}: Draufsicht (Entwurf) --><g id="bau-{n}" stroke="#2a2622" stroke-width=".25" stroke-linejoin="round" fill-rule="evenodd">')
        if isinstance(B, Bau):
            L = []
            for p, f in B.f:
                v = np.cross(p[1] - p[0], p[2] - p[0]); v = v / (np.hypot(*v[:2]) ** 2 + v[2] ** 2) ** .5
                if v[2] > .05 and np.ptp(p[:, 2]) < 60: L.append((p[:, 2].mean(), f, 1.02 + .2 * float(v[0] * c - v[1] * e) * -1 + .1 * float(v[0] * e + v[1] * c) * -1, p))
            for z, f, k, p in sorted(L, key=lambda a: a[0]): w(f'<path fill="{_farbe(f, k)}" d="{_pf(auf(p), True, .01)}"/>')
        else:
            if n == "stadion": d = d | _glb("Fußballstadion Modell/Fussballstadion.glb", [("Dach|membran", .05, .01, "#f4f1e8")], .4)      # Wellen hier ungerundet
            for f, r in _aufsicht(_toene(d)): w(f'<path fill="{f}" stroke="none" d="{"".join(_pf(auf(p), True, .2) for p in r)}"/>')
            g = lambda *p: _pf(auf(np.array(p, float))); kreis = lambda u, r, a, b: g(*[(u + r * np.cos(t), r * np.sin(t)) for t in np.linspace(a, b, 25)])
            if n == "stadion": w('<path fill="none" stroke="#fff" stroke-width=".35" d="' + g((-52.5, -34), (52.5, -34), (52.5, 34), (-52.5, 34), (-52.5, -34)) + g((0, -34), (0, 34)) + kreis(0, 9.15, 0, 2 * np.pi) + "".join(g((j * 52.5, -a), (j * (52.5 - b), -a), (j * (52.5 - b), a), (j * 52.5, a)) for j in (-1, 1) for a, b in ((20.16, 16.5), (9.16, 5.5))) + "".join(kreis(j * 41.5, 9.15, (np.pi if j > 0 else 0) - .925, (np.pi if j > 0 else 0) + .925) for j in (-1, 1)) + '"/>')
            else: w('<path fill="none" stroke="#6b7076" stroke-width=".7" d="' + "".join(g(*(((u, -b), (u, b)))) for u in range(-48, 49, 8) for b in [39 if abs(u) <= 24 else 9 + (30 ** 2 - (abs(u) - 24) ** 2) ** .5]) + "".join(g((-a, v), (a, v)) for v in range(-32, 33, 8) for a in [54 if abs(v) <= 9 else 24 + (30 ** 2 - (abs(v) - 9) ** 2) ** .5]) + '"/>')
        w("</g>")
    return "".join(o)


def ansicht(s):
    """Die vier Bauten für die 3D-Ansicht: je Farbe Ecken in cm (Int16) und Dreiecke (Uint16), beides Base64."""
    aus = []
    for q in s["bau"]["plaetze"]:
        if q["name"] not in NAMEN: continue
        n, dv = NAMEN[q["name"]]; _, d = dreiecke(n); teile = []
        for f, t in d.items():
            for a in range(0, len(t), 20000): p = np.round(t[a:a + 20000].reshape(-1, 3) * 100).astype(int); p[:, 1] += dv * 100; e, i = np.unique(p, axis=0, return_inverse=True); teile.append([f, base64.b64encode(e.astype("<i2").tobytes()).decode(), base64.b64encode(i.ravel().astype("<u2").tobytes()).decode()])
        X, Y = (a.ravel() for a in np.meshgrid(np.linspace(-q["l"] / 2, q["l"] / 2, 9), np.linspace(-q["b"] / 2, q["b"] / 2, 9) + q["v0"])); c, e = np.cos(np.radians(q["w"])), np.sin(np.radians(q["w"])); h = s["hoehe"](np.c_[q["mitte0"][0] + X * c - Y * e, q["mitte0"][1] + X * e + Y * c])
        eben = np.linalg.lstsq(np.c_[X, Y, X * 0 + 1], h, rcond=None)[0] if n == "brauerei" else (0, 0, np.percentile(h, dict(ewerk=75, arena=60, stadion=70)[n]))      # die Brauerei folgt dem Hang, die drei anderen stehen auf einer ebenen Terrasse
        aus.append(dict(n=n, m=[round(float(x), 2) for x in q["mitte0"]], w=round(float(np.radians(q["w"])), 5), h=[round(float(x), 5) for x in eben], l=q["l"], b=q["b"], v0=q["v0"], t=teile))
    return aus
