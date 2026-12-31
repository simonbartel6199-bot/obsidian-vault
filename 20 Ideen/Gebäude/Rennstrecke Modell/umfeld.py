"""Baut das Umfeld der Strecke: Tribünen, Fangzaun, Licht, weitere Videowände, Leben im Infield, Zufahrt.

Wird von rennstrecke.py benutzt. Geändert wird nur der Block MASSE.
s = Weg auf der Mittellinie ab Start/Ziel, e = Abstand nach außen ab der Außenseite der Mauer, z = Höhe.
"""
import math, random
import aussen, sicherheit, versorgung, ergaenzung

# ---------------------------------------------------------------- MASSE
HAUPT = dict(laenge=620.0, reihen=48, e=14.0, z=3.0, tief=.84, stufe=(.34, .54), rolli=dict(reihen=(17, 31), zahl=8, paare=17))   # Haupttribüne an der Zielgeraden
GEGEN = dict(laenge=200.0, reihen=25, e=14.0, z=3.0, tief=.84, stufe=(.36, .44), rolli=dict(reihen=(12,), zahl=4, paare=14))   # Tribüne an der Gegengeraden
SITZ, GAENGE = .50, .12         # Sitzbreite; Anteil der Treppen und Gänge
# rolli: Podeste für Rollstühle; erste der drei Reihen, die ein Podest ersetzt, Podeste je Reihe, Plätze (Rollstuhl und Begleitung) je Podest
ROLLI_PAAR, ROLLI_TOR = 1.5, 3.0     # Breite je Rollstuhl mit Begleitplatz; Breite des Zugangs dahinter
LOGEN_ETAGEN, LOGEN_HOEHE = 2, 3.7
RENNLEITUNG = 28.0              # Breite der Kanzel auf dem Dach, mittig über Start/Ziel
ZAUN_HOEHE, ZAUN_FELD = 6.5, 6.0    # über der Mauerkrone; Pfostenabstand
MAST_ABSTAND, MAST_HOEHE, MAST_E = 34.0, 30.0, 15.0
MAST_HINTEN = (40.0, 36.0)      # Abstand und Höhe hinter der Tribüne an der Gegengeraden
TERRASSE = dict(laenge=130.0, ebenen=((20.0, 7.5), (37.0, 10.8)), tief=16.0, platz=6.2)   # Kurve 3
WAND_NEU = [("Videowand West", -199, -108, 196), ("Videowand Ost", 214, -128, 164)]   # Mitte; Blickrichtung (0 = Nord, 180 = Süd)
WAND_NEU_MASS = (24.4, 12.2, 6.0)    # Breite, Höhe, Unterkante
PLATZ_CAMPING, CAMPING_ZAHL, CAMPING_WEG = (6.1, 13.7), 250, 8.0    # 20 x 45 Fuß
FANPLATZ = (-95, 50, 114, 200)  # x von, bis, y von, bis
HALLE = (-86, -21, 128, 178)    # 65 x 50 m
BUEHNE = (28, 40, 138, 164)
FAN_WAND = (10.9, 6.1, 6.0)     # 12,5 m Diagonale, über der Bühne
TUNNEL_S, TUNNEL_BREITE, TUNNEL_LICHT, TUNNEL_NEIGUNG = -470.0, 12.0, 5.1, .09   # zwei Spuren und Gehweg
BRUECKEN_X, BRUECKE_BREITE, BRUECKE_LICHT = 42.0, 4.0, 5.2
# ----------------------------------------------------------------------
GRUEN, ASPHALT, STAHL, WARM = (.42, .56, .31), (.38, .39, .41), (.62, .65, .68), (.80, .72, .55)
BLAU, SAND = (.16, .27, .47), (.66, .62, .52)
FARBEN = ((.78, .20, .17), BLAU, (.93, .93, .91), (1, .74, .15), (.20, .45, .33), (.50, .72, .86))


class Umfeld:
    def __init__(self, R):
        self.R = R; self.zufall = random.Random(5)
        self.menschen, self.fahnen, self.lampen, self.masten, self.waende, self.wege = [], [], [], [], [], []
        self.plaetze = {}; self.masse = globals(); self.sicherheit = sicherheit.Sicherheit(self)
        self.s_haupt = HAUPT["laenge"] / 2 * R.BOGENRADIUS_ZIEL / (R.BOGENRADIUS_ZIEL + R.B2 + HAUPT["e"])
        self.s_t3 = R.OVAL_LAENGE - (R.A + R.UEBERGANG + R.C * .78)
        self.strasse = self.weich([(-340, -86), (-358, -62), (-371, -20), (-373, 30), (-358, 78), (-322, 102), (-240, 96), (-120, 90), (-84, 104), (-78, 118)])
        self.apron = [R.quer(s, R.innen(s) + R.APRON)[:2] for s in R.linie(0, R.OVAL_LAENGE, 6)[:-1]]
        self.stellplaetze(); self.aussen = aussen.Aussen(self); self.versorgung = versorgung.Versorgung(self); self.ergaenzung = ergaenzung.Ergaenzung(self)

    # ---- Werkzeuge
    def p(self, s, e, z): return self.R.quer(s, -(self.R.innen(s) + self.R.MAUER_DICKE + self.sicherheit.rueck(s) + e), z)

    def bogen(self, name, farbe, s0, s1, e0, e1, z0, z1, schritt=10.0):
        """Kasten, der dem Bogen der Strecke folgt."""
        S = self.R.linie(s0, s1, schritt); ecke = ((e0, z0), (e1, z0), (e1, z1), (e0, z1))
        q = [self.p(s, *k) for s in S for k in ecke]; d = []
        for i in range(len(S) - 1):
            for j in range(4):
                a, b = 4 * i + j, 4 * i + (j + 1) % 4; d += [(a, b, a + 4), (b, b + 4, a + 4)]
        n = 4 * (len(S) - 1); d += [(0, 1, 2), (0, 2, 3), (n, n + 2, n + 1), (n, n + 3, n + 2)]
        self.R.sammle(name, farbe, q, d)

    def streifen(self, name, farbe, S, a, b):
        l, r = [self.p(s, *a) for s in S], [self.p(s, *b) for s in S]
        q = [x for y in zip(l, r) for x in y]
        self.R.sammle(name, farbe, q, [t for i in range(0, len(q) - 2, 2) for t in ((i, i + 1, i + 2), (i + 1, i + 3, i + 2))])

    def kasten(self, name, farbe, x, y, w, u0, u1, v0, v1, z0, z1):
        """Gedrehter Kasten; w = Richtung der Achse u."""
        c, s = math.cos(w), math.sin(w)
        q = [(x + u * c - v * s, y + u * s + v * c, z) for z in (z0, z1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        d = [(4, 5, 6), (4, 6, 7), (0, 2, 1), (0, 3, 2)] + [t for i in range(4) for k in [(i + 1) % 4] for t in ((i, k, k + 4), (i, k + 4, i + 4))]
        self.R.sammle(name, farbe, q, d)

    def weich(self, p, runden=3):
        for _ in range(runden):
            q = [p[0]]
            for a, b in zip(p, p[1:]): q += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
            p = q + [p[-1]]
        return p

    def mensch(self, x, y, z=0.0):
        r = self.zufall; self.menschen.append([round(x, 1), round(y, 1), round(z, 2), round(r.random() * 6.28, 1), r.randrange(8)])

    # ---- Tribünen
    def podeste(self, m):
        """Podeste für Rollstühle: (s Mitte, halbe Länge in s, halbe Breite des Zugangs in s, Reihe, e vorn, Höhe des Bodens)."""
        R, q = self.R, m["rolli"]; a, b = m["stufe"]; n = m["reihen"]; o = []
        for r0 in q["reihen"]:
            e = m["e"] + r0 * m["tief"]; z = m["z"] + sum(a + (b - a) * r / (n - 1) for r in range(r0 + 2))
            k = (R.BOGENRADIUS_ZIEL + R.B2 + e) / R.BOGENRADIUS_ZIEL if m is HAUPT else 1; h = (q["paare"] * ROLLI_PAAR + .6) / 2 / k
            for i in range(q["zahl"]):
                s = (i - 3.5) * (2 * self.s_haupt - 70) / 7 if m is HAUPT else R.OVAL_LAENGE / 2 - 75 + 50 * i
                o.append((s, h, ROLLI_TOR / 2 / k, r0, e, z))
        return o

    @staticmethod
    def ohne(T, luecken):
        """Schneidet Lücken aus einer Folge von s-Werten und gibt die übrigen Stücke zurück."""
        o = [T]
        for c, h in luecken:
            neu = []
            for t in o:
                if c + h <= t[0] or c - h >= t[-1]: neu.append(t); continue
                l, r = [s for s in t if s < c - h - .3] + [c - h], [c + h] + [s for s in t if s > c + h + .3]
                neu += [x for x in (l, r) if len(x) > 1]
            o = neu
        return o

    def tribuene(self, name, s0, s1, m):
        R, S = self.R, self.R.linie(s0, s1, 10); n = m["reihen"]; e, z = m["e"], m["z"]; a, b = m["stufe"]
        self.streifen(name, R.BETON, S, (e, -.3), (e, z))
        bloecke = [S[i:i + 4] for i in range(0, len(S) - 1, 3)]; anfang = z; P = self.podeste(m)
        for r in range(n):
            luecken = [(q[0], q[1] if r < q[3] + 3 else q[2]) for q in P if q[3] <= r < q[3] + 9]
            h = a + (b - a) * r / (n - 1)
            self.streifen(name, (.60, .61, .62), S, (e, z), (e + m["tief"], z)); self.streifen(name, (.52, .53, .55), S, (e + m["tief"], z), (e + m["tief"], z + h))
            for k, B in enumerate(bloecke):
                if len(B) < 2: continue
                f = (BLAU, (.78, .20, .17), (.80, .81, .82))[(k + (r // 9) * 2) % 3]
                T = [B[0] + .8] + B[1:-1] + [B[-1] - .8]
                for T in self.ohne(T, luecken):
                    self.streifen(name + " Sitze", f, T, (e + .38, z + .42), (e + .78, z + .46))
                    self.streifen("Publikum", (.6, .5, .45), T, (e + .50, z + .36), (e + .56, z + 1.36))
            e += m["tief"]; z += h
        for s in (s0, s1):         # Seitenwände
            q = [self.p(s, m["e"], -.3), self.p(s, e, -.3), self.p(s, e, z), self.p(s, m["e"], anfang)]
            R.sammle(name, R.BETON, q, [(0, 1, 2), (0, 2, 3)])
        self.streifen(name + " Gelaender", STAHL, S, (e, z), (e, z + 1.1))
        self.streifen(name + " Gelaender", STAHL, S, (m["e"] - .1, anfang), (m["e"] - .1, anfang + 1.0))
        meter = sum(math.dist(self.p(a, m["e"], 0), self.p(b, m["e"], 0)) for a, b in zip(S, S[1:]))
        self.plaetze[name] = int((meter * n - self.weggefallen(m)) * (1 - GAENGE) / SITZ)
        return e, z

    def haupttribuene(self):
        R, a = self.R, self.s_haupt; W, G = R.WEISS, R.GLAS
        self.streifen("Vorplatz", (.58, .58, .57), R.linie(-a - 25, a + 25, 10), (9, -.12), (112, -.12))
        e, z = self.tribuene("Haupttribuene", -a, a, HAUPT)
        # Umgang hinter den Reihen, darüber die Logen
        self.bogen("Haupttribuene Bau", W, -a, a, e, e + 11, -.3, z - .3)
        for h in (4.5, 11, 17.5): self.bogen("Haupttribuene Glas", G, -a + 3, a - 3, e + 10.9, e + 11.12, h, h + 3.4)
        u = z + 2.6; l0, l1 = -a + 12, a - 12
        self.bogen("Haupttribuene Bau", W, l0, l1, e - 3, e + 11, z + 2.2, u)
        for s in R.linie(l0, l1, 25): self.bogen("Haupttribuene Bau", STAHL, s, s + .6, e - 2.6, e - 2, z - 1.4, z + 2.3); self.bogen("Haupttribuene Bau", STAHL, s, s + .6, e + 9.6, e + 10.4, z - .3, z + 2.3)
        for i in range(LOGEN_ETAGEN):
            self.bogen("Logen Glas", G, l0 + .5, l1 - .5, e - 2, e + 10.6, u, u + LOGEN_HOEHE - .4); u += LOGEN_HOEHE
            self.bogen("Haupttribuene Bau", W, l0, l1, e - 3, e + 11, u - .4, u)
            for s in R.linie(l0 + .5, l1 - 1, 12): self.bogen("Haupttribuene Bau", W, s, s + .35, e - 2.15, e - 1.9, u - LOGEN_HOEHE, u - .4)
        self.bogen("Haupttribuene Band", (.78, .20, .17), l0 - .1, l1 + .1, e - 3.15, e + 11.15, u - .4, u + .5)
        k = RENNLEITUNG / 2
        self.bogen("Rennleitung", W, -k, k, e - 3.5, e + 7, u + .5, u + 1.5); self.bogen("Rennleitung Glas", G, -k + .4, k - .4, e - 3.2, e + 6.6, u + 1.5, u + 4.2)
        self.bogen("Rennleitung", W, -k - .5, k + .5, e - 4.2, e + 7.5, u + 4.2, u + 4.8)
        self.dach = u
        # Lichtleiste auf der Dachkante
        for s in R.linie(l0 + 5, l1 - 5, 14):
            if abs(s) < k + 3: continue
            for q in (-1, 1): self.bogen("Lichtmasten", STAHL, s + q * 2.3 - .12, s + q * 2.3 + .12, e - 3.2, e - 2.9, u, u + 3.4, 1)
            self.bogen("Lampen", (.85, .87, .88), s - 3, s + 3, e - 3.7, e - 3.2, u + 2.0, u + 3.6, 6); x, y, h = self.p(s, e - 3.9, u + 2.8); self.lampen.append([round(x, 1), round(y, 1), round(h, 1), 0])
        for i in range(8):         # Treppentürme
            s = -a + 35 + i * (2 * a - 70) / 7
            self.bogen("Haupttribuene Bau", (.86, .86, .84), s - 6, s + 6, e + 11, e + 20, -.3, z + 4, 6); self.bogen("Haupttribuene Band", (.78, .20, .17), s - 6.1, s + 6.1, e + 11, e + 20.1, z + 1.5, z + 3, 6)
            self.bogen("Haupttribuene Glas", G, s - 2, s + 2, e + 19.9, e + 20.15, 1, z, 4)
        E = self.aussen.eingang_s(); mitten = [(p + q) / 2 for p, q in zip(E, E[1:])] + [E[0] - 58, E[-1] + 58]
        for i, s in enumerate(m + k for m in mitten for k in (-13, 13)):      # Imbiss- und Fanstände zwischen den Eingängen
            f = FARBEN[i % 6]
            self.bogen("Vorplatz Staende", W, s - 5, s + 5, 91, 96, -.12, 3, 5); self.bogen("Vorplatz Staende", f, s - 5.6, s + 5.6, 89, 96.4, 3, 3.4, 5)
            for _ in range(7): self.mensch(*self.p(s + self.zufall.uniform(-9, 9), self.zufall.uniform(80, 88), 0)[:2], -.12)
        for i in range(19): x, y, h = self.p(-a + 15 + i * (2 * a - 30) / 18, e + 5, u + .5); self.fahnen.append([round(x, 1), round(y, 1), round(h, 1), 7, i % 6]) if abs(i - 9) > 0 else None

    def gegentribuene(self):
        m = self.R.OVAL_LAENGE / 2; a = GEGEN["laenge"] / 2
        self.streifen("Vorplatz", (.58, .58, .57), self.R.linie(m - a - 15, m + a + 15, 10), (9, -.12), (62, -.12))
        e, z = self.tribuene("Gegentribuene", m - a, m + a, GEGEN)
        for s in self.R.linie(m - a, m + a, 10):
            self.bogen("Gegentribuene Stahl", STAHL, s - .15, s + .15, e - .3, e, -.3, z, 1)
        for i in range(4):
            s = m - 75 + 50 * i; self.bogen("Vorplatz Staende", self.R.WEISS, s - 5, s + 5, 50, 55, -.12, 3, 5); self.bogen("Vorplatz Staende", FARBEN[i], s - 5.6, s + 5.6, 48, 55.4, 3, 3.4, 5)
            for _ in range(5): self.mensch(*self.p(s + self.zufall.uniform(-8, 8), self.zufall.uniform(40, 47), 0)[:2], -.12)

    def zaun(self):
        R = self.R; n = round(R.OVAL_LAENGE / ZAUN_FELD); S = [R.OVAL_LAENGE * i / n for i in range(n + 1)]
        k = lambda s: R.aussen_hoehe(s) + R.MAUER_HOEHE; h = ZAUN_HOEHE
        def zug(name, farbe, a, b):
            l, r = [self.p(s, a[0], k(s) + a[1]) for s in S], [self.p(s, b[0], k(s) + b[1]) for s in S]
            q = [x for y in zip(l, r) for x in y]; R.sammle(name, farbe, q, [t for i in range(0, len(q) - 2, 2) for t in ((i, i + 1, i + 2), (i + 1, i + 3, i + 2))])
        zug("Fangzaun Netz", (.55, .58, .60, .20), (-.2, 0), (-.2, h - 1.2)); zug("Fangzaun Netz", (.55, .58, .60, .20), (-.2, h - 1.2), (-1.4, h))
        for z in (1.2, 2.4, 3.6, 4.8): zug("Fangzaun", STAHL, (-.24, z), (-.24, z + .05))
        zug("Fangzaun", STAHL, (-1.4, h), (-1.4, h + .06))
        for s in S[:-1]:
            x, y, w = R.oval(s); x, y, _ = self.p(s, -.1, 0); self.kasten("Fangzaun", STAHL, x, y, w, -.07, .07, -.07, .07, k(s) - 1, k(s) + h - 1.2)

    # ---- Licht
    def mast(self, x, y, w, h, breit=3.4):
        """w = Fahrtrichtung der Strecke; die Lampen schauen nach innen."""
        self.kasten("Lichtmasten", STAHL, x, y, w, -.28, .28, -.28, .28, -.3, h * .5); self.kasten("Lichtmasten", STAHL, x, y, w, -.18, .18, -.18, .18, h * .5, h)
        for i in range(3):
            z = h - 3.6 + i * 1.3; self.kasten("Lampen", (.85, .87, .88), x, y, w, -breit / 2, breit / 2, .3, .75, z, z + .9)
        self.lampen.append([round(x - math.sin(w) * .9, 1), round(y + math.cos(w) * .9, 1), round(h - 2, 1), 0])

    def flutlicht(self):
        R = self.R; m = R.OVAL_LAENGE / 2; frei = self.s_haupt + 6; n = round((R.OVAL_LAENGE - 2 * frei) / MAST_ABSTAND)
        for i in range(n + 1):
            s = frei + (R.OVAL_LAENGE - 2 * frei) * i / n; e, h = (MAST_HINTEN if abs(s - m) < GEGEN["laenge"] / 2 + 4 else (MAST_E, MAST_HOEHE))
            if abs(s - R.OVAL_LAENGE - TUNNEL_S) < TUNNEL_BREITE: s += TUNNEL_BREITE * 1.3
            x, y, _ = self.p(s, e, 0); self.mast(x, y, R.oval(s)[2], h); self.masten.append((x, y))

    def leuchte(self, x, y, h, warm=1, z=0):
        h += z
        self.R.quader("Leuchten", STAHL, x - .06, x + .06, y - .06, y + .06, z, h); self.R.quader("Lampen", (.85, .87, .88), x - .35, x + .35, y - .35, y + .35, h, h + .22)
        self.lampen.append([round(x, 1), round(y, 1), round(h + .1, 1), warm])

    # ---- Terrasse in Kurve 3
    def terrasse(self):
        R, m = self.R, TERRASSE; s0, s1 = self.s_t3 - m["laenge"] / 2, self.s_t3 + m["laenge"] / 2
        for i, (e, z) in enumerate(m["ebenen"]):
            t = e + m["tief"]; self.bogen("Terrasse", GRUEN, s0, s1, e, t + .8, -.3, z); self.streifen("Terrasse Asphalt", ASPHALT, R.linie(s0, s1, 10), (e + .2, z + .03), (t, z + .03))
            self.streifen("Terrasse Gelaender", STAHL, R.linie(s0, s1, 10), (e + .2, z), (e + .2, z + 1.1))
            faktor = (R.KURVENRADIUS + R.B2 + e) / R.KURVENRADIUS; n = int(m["laenge"] * faktor / m["platz"])
            for k in range(n):
                s = s0 + (k + .5) * m["laenge"] / n; x, y, _ = self.p(s, e + 8.6, 0); self.wohnmobil(x, y, R.oval(s)[2], k + i, z)
                if k % 2: self.mensch(*self.p(s + 1.6, e + 2, 0)[:2], z)
            self.plaetze["Terrasse"] = self.plaetze.get("Terrasse", 0) + n
            for k in range(8): x, y, _ = self.p(s0 + (k + .5) * m["laenge"] / 8, e + 1.2, 0); self.leuchte(x, y, 4, 1, z)
            for k in range(6): x, y, _ = self.p(s0 + 10 + k * (m["laenge"] - 20) / 5, e + .8, 0); self.fahnen.append([round(x, 1), round(y, 1), z, 6, k])
        e, z = m["ebenen"][-1]; e += m["tief"] + .8; S = R.linie(s0, s1, 10)      # Rampe an der Rückseite
        q = [k for i, s in enumerate(S) for k in (self.p(s, e, -.25 + (z + .25) * i / (len(S) - 1)), self.p(s, e + 7, -.25 + (z + .25) * i / (len(S) - 1)), self.p(s, e + 7, -.3))]
        R.sammle("Terrasse Rampe", ASPHALT, q, [t for i in range(0, len(q) - 3, 3) for t in ((i, i + 1, i + 3), (i + 1, i + 4, i + 3))]); R.sammle("Terrasse", GRUEN, q, [t for i in range(0, len(q) - 3, 3) for t in ((i + 1, i + 2, i + 4), (i + 2, i + 5, i + 4))])

    # ---- Camping, Fanbereich, Wege
    def wohnmobil(self, x, y, w, i, z=0.0):
        """Längsachse quer zu w; Vorzelt auf der Seite +u."""
        n = "Camping"; k = self.kasten; f = FARBEN[(i * 5 + i // 7) % 6]; hell = (self.R.WEISS, (.86, .84, .78), (.75, .78, .80))[i % 3]
        if i % 4 == 3:             # Pick-up mit Anhänger
            k(n, hell, x, y, w, -2.4, 0, -5.4, 2.0, z + .6, z + 3.1); k(n, f, x, y, w, -2.2, -.2, 2.8, 5.0, z + .5, z + 2.1); k(n, f, x, y, w, -2.2, -.2, 5.0, 6.3, z + .5, z + 1.3)
        else:
            k(n, hell, x, y, w, -2.5, .1, -5.2, 5.0, z + .5, z + 3.5); k(n, f, x, y, w, -2.53, .13, -5.23, 5.03, z + 1.0, z + 1.35)
        k(n + " Fenster", (.13, .14, .16), x, y, w, -2.55, .15, -3.6, 1.4, z + 1.9, z + 2.6)
        if i % 2 == 0: k(n + " Vorzelte", f, x, y, w, .1, 2.8, -3.4, 2.0, z + 2.5, z + 2.58); k(n + " Vorzelte", STAHL, x, y, w, 2.68, 2.74, -3.4, -3.34, z, z + 2.5); k(n + " Vorzelte", STAHL, x, y, w, 2.68, 2.74, 1.94, 2.0, z, z + 2.5)
        if i % 3 == 1: k(n, (.25, .26, .28), x, y, w, 1.4, 2.1, 3.2, 3.8, z + .7, z + 1.1); k(n, (.62, .48, .32), x, y, w, 1.0, 2.6, -1.2, -.2, z + .7, z + .78)
        if i % 5 == 0 and i % 4 != 3:   # Dachterrasse
            for a in ((-2.5, .1, -5.2, -5.12), (-2.5, .1, .5, .58), (-2.5, -2.42, -5.2, .5), (.02, .1, -5.2, .5)): k(n, STAHL, x, y, w, *a, z + 4.4, z + 4.48)
            c, s = math.cos(w), math.sin(w)
            for u, v in ((-1.8, -4), (-.7, -2.6), (-1.4, -1)): self.mensch(x + u * c - v * s, y + u * s + v * c, z + 3.5)

    def stellplaetze(self):
        """Sucht im Westen und Norden des Infields freie Plätze mit Abstand zu Kurs, Apron, Weg und Fanplatz."""
        R = self.R; b, t = PLATZ_CAMPING
        hindernis = [(p, R.INFIELD_BREITE / 2 + 12) for p in R.INF[::3]] + [(p, 8) for p in self.apron] + [((a[0] + (b[0] - a[0]) * k / 6, a[1] + (b[1] - a[1]) * k / 6), 5) for a, b in zip(self.strasse, self.strasse[1:]) for k in range(6)]
        x0, y0, w = R.oval(TUNNEL_S); nx, ny = -math.sin(w), math.cos(w); hindernis += [((x0 + nx * d, y0 + ny * d), 11) for d in range(0, 100, 4)]
        fx0, fx1, fy0, fy1 = FANPLATZ
        def frei(cx, cy):
            for (x, y), r in hindernis:
                if math.hypot(max(abs(x - cx) - b / 2, 0), max(abs(y - cy) - t / 2, 0)) < r: return False
            if cx + b / 2 > fx0 - 7 and cx - b / 2 < fx1 + 7 and cy + t / 2 > fy0 - 7 and cy - t / 2 < fy1 + 7: return False
            return self.drin(cx, cy)
        best = []
        for start in range(-36, 0, 6):
            p = []; zeile = 0; y = -50 + start
            while y < 236:
                for halb in (0, 1):
                    cy = y + t / 2 + halb * t
                    for i in range(96):
                        cx = -455 + i * b
                        if cx > 136: break
                        if cx > -340 and cy < 92 or not frei(cx, cy): continue
                        p.append((cx, cy, halb))
                y += 2 * t + CAMPING_WEG
            if len(p) > len(best): best = p
        # Häuser belegen je drei benachbarte Plätze
        self.camp_haus = []
        for ziel in ((-330, 150), (-165, 185), (-250, 135)):
            c = min(best, key=lambda q: math.dist(q[:2], ziel)); weg = [q for q in best if q[1] == c[1] and abs(q[0] - c[0]) < b * 1.6]
            self.camp_haus.append((sum(q[0] for q in weg) / len(weg), c[1])); best = [q for q in best if q not in weg]
        self.camp = sorted(best, key=lambda q: math.dist(q[:2], (-240, 160)))[:CAMPING_ZAHL]; self.plaetze["Camping"] = len(self.camp)

    def drin(self, x, y):
        c = False; P = self.apron
        for i in range(len(P)):
            a, d = P[i - 1], P[i]
            if (a[1] > y) != (d[1] > y) and x < (d[0] - a[0]) * (y - a[1]) / (d[1] - a[1]) + a[0]: c = not c
        return c

    def camping(self):
        R, r = self.R, self.zufall; b, t = PLATZ_CAMPING
        for i, (x, y, h) in enumerate(self.camp):
            self.wohnmobil(x, y, 0 if h else math.pi, i)
            R.quader("Camping Linien", (.86, .86, .80), x - b / 2 - .06, x - b / 2 + .06, y - t / 2, y + t / 2, -.28, .02)
            for _ in range(r.choice((0, 0, 1, 2, 2, 3))): self.mensch(x + (1.5 if h else -1.5) + r.uniform(-1, 1), y + r.uniform(-4, 5))
            if i % 4 == 0: self.fahnen.append([round(x + b / 2 - .4, 1), round(y + (t / 2 - 1) * (1 if h else -1), 1), 0, 6 + i % 3, i // 4 % 6])
        for i, (x, y) in enumerate(self.camp_haus):
            l = 14 if i < 2 else 12; n = "Duschhaus" if i < 2 else "Kiosk"
            R.quader(n, R.WEISS, x - l / 2, x + l / 2, y - 4, y + 4, -.3, 3.2); R.dach(n, R.BLECH, x - l / 2 - .6, x + l / 2 + .6, y - 4.6, y + 4.6, 3.2, 1.2)
            R.quader(n + " Tueren", R.DUNKEL if i < 2 else (1, .74, .15), x - l / 2 + 1.5, x + l / 2 - 1.5, y - 4.06, y + 4.06, .1, 2.2)
            for _ in range(5): self.mensch(x + r.uniform(-7, 7), y + r.choice((-1, 1)) * r.uniform(5, 7))
            self.leuchte(x - l / 2 - 1, y - 5, 4); self.leuchte(x + l / 2 + 1, y + 5, 4)
        reihen = {}
        for x, y, h in self.camp: reihen.setdefault(round(y + (t / 2 if not h else -t / 2) , 1), []).append(x)
        for y, X in reihen.items():     # niedrige Leuchten in der Mitte der Doppelreihen
            X = sorted(set(X)); letzte = -1e9
            for x in X:
                if x - letzte >= 24: self.leuchte(x + b / 2, y, 4.5); letzte = x

    def weg(self, p, breite, farbe=ASPHALT, z=.02):
        li, re = self.R.raender(p, breite); q = [k for a, b in zip(li, re) for k in ((*a, z), (*b, z))]
        self.R.sammle("Wege", farbe, q, [t for i in range(0, len(q) - 2, 2) for t in ((i, i + 1, i + 2), (i + 1, i + 3, i + 2))])

    def fanbereich(self):
        R, r = self.R, self.zufall; q = R.quader; x0, x1, y0, y1 = FANPLATZ
        q("Fanplatz", (.70, .66, .58), x0, x1, y0, y1, -.3, .03)
        a0, a1, b0, b1 = HALLE; n = "Fanhalle"
        for i in range(6):
            for k in range(5): x, y = a0 + 1 + i * (a1 - a0 - 2) / 5, b0 + 1 + k * (b1 - b0 - 2) / 4; q(n, STAHL, x - .2, x + .2, y - .2, y + .2, 0, 6.2)
        for k in range(2): R.dach(n + " Dach", R.WEISS, a0 - 2, a1 + 2, b0 - 2 + k * 27, b0 + 25 + k * 27, 6.2, 2.6)
        q(n + " Band", (.78, .20, .17), a0 - 2.1, a1 + 2.1, b0 - 2.1, b0 - 1.8, 5.6, 6.5); q(n + " Band", (.78, .20, .17), a0 - 2.1, a1 + 2.1, b1 + 1.8, b1 + 2.1, 5.6, 6.5)
        cx, cy = (a0 + a1) / 2, (b0 + b1) / 2          # Bar in der Mitte
        q(n + " Bar", (.45, .30, .20), cx - 14, cx + 14, cy - 4, cy + 4, 0, 1.1); q(n + " Bar", (.80, .78, .72), cx - 14.4, cx + 14.4, cy - 4.4, cy + 4.4, 1.1, 1.18); q(n + " Bar", R.DUNKEL, cx - 11, cx + 11, cy - 1.2, cy + 1.2, 1.1, 3)
        for i in range(9):
            for k in range(6):
                x, y = a0 + 5 + i * 6.9, b0 + 5 + k * 8
                if abs(x - cx) < 18 and abs(y - cy) < 7: continue
                q(n + " Tische", (.62, .48, .32), x - .9, x + .9, y - .4, y + .4, .72, .8); q(n + " Tische", STAHL, x - .1, x + .1, y - .1, y + .1, 0, .72)
                for _ in range(r.randrange(4)): self.mensch(x + r.uniform(-1.4, 1.4), y + r.choice((-1, 1)) * r.uniform(.7, 1.2), .03)
        for _ in range(26): self.mensch(cx + r.uniform(-15, 15), cy + r.choice((-1, 1)) * r.uniform(5, 6), .03)
        u0, u1, v0, v1 = BUEHNE
        q("Buehne", R.DUNKEL, u0, u1, v0, v1, 0, 1.3); q("Buehne", STAHL, u1 - .5, u1, v0, v1, 1.3, 12.6)
        for y in (v0 + .3, v1 - .3): q("Buehne", STAHL, u0, u0 + .5, y - .25, y + .25, 0, 13)
        q("Buehne", R.WEISS, u0 - .6, u1, v0 - .6, v1 + .6, 12.6, 13.1); b, h, z = FAN_WAND; my = (v0 + v1) / 2
        q("Buehne", R.DUNKEL, u0 - .1, u0 + .5, my - b / 2 - .4, my + b / 2 + .4, z - .3, z + h + .3)
        self.waende.append([u0 - .2, my, z + h / 2, b, h, 270])
        for _ in range(150): self.mensch(u0 - 2 - abs(r.gauss(0, 13)), my + r.gauss(0, 9), .03)
        for i in range(4): self.mensch(u0 + 4 + i, my - 4 + i * 2.6, 1.3)
        for i in range(12):        # Imbisswagen am Nordrand
            x = x0 + 8 + i * 11.6; f = FARBEN[(i * 5) % 6]
            q("Imbisswagen", f, x - 3, x + 3, y1 - 6, y1 - 3.4, .5, 3); q("Imbisswagen", R.WEISS, x - 2.4, x + 2.4, y1 - 7.6, y1 - 6, 2.5, 2.6); q("Imbisswagen", R.DUNKEL, x - 2, x + 2, y1 - 6.05, y1 - 5.9, 1.3, 2.3)
            for _ in range(3): self.mensch(x + r.uniform(-3, 3), y1 - r.uniform(8, 10), .03)
        for i in range(8): self.fahnen.append([x0 + 2 + i * (x1 - x0 - 4) / 7, y0 + 1, 0, 9, i % 6])
        for x in range(x0 + 6, x1, 22):
            for y in (y0 + 5, y1 - 14): self.leuchte(x, y, 5)
        for x, y in ((-12, 134), (-12, 157), (-12, 180), (8, 130), (8, 184), (20, 157)): self.leuchte(x, y, 6)
        for x in range(int(a0) + 8, int(a1), 16):
            for y in (b0 + 10, b1 - 10): self.lampen.append([x, y, 5.6, 1]); q("Lampen", (.85, .87, .88), x - .5, x + .5, y - .5, y + .5, 5.6, 5.75)
        for y in (v0 + 5, v1 - 5): self.lampen.append([u0 - .5, y, 12.2, 1])

    def wege_bauen(self):
        self.weg(self.strasse, 6.0); self.wege.append([[round(a, 1), round(b, 1)] for a, b in self.strasse])
        for i in range(6, len(self.strasse) - 4, 8):
            a, b = self.strasse[i], self.strasse[i + 1]; d = math.dist(a, b); self.leuchte(a[0] + (b[1] - a[1]) / d * 4, a[1] - (b[0] - a[0]) / d * 4, 4)
        for x, y in ((-215, -100), (-180, -138), (-128, -138.5), (-75, -138.5), (-28, -140), (28, -140), (70, -140), (120, -140), (-20, -95), (30, -95), (110, -98), (190, -95), (195, -60), (110, -58), (-250, -92), (-290, -92), (-250, -121), (-290, -121), (146, -172), (-30, -175), (-80, -178), (-160, -182)): self.leuchte(x, y, 7, 2)
        for _ in range(70): self.mensch(self.zufall.uniform(-160, 150), self.zufall.choice((-138, -139.5, -141, -98)) + self.zufall.uniform(-1, 1))
        # Fußweg vom Boxenhof über zwei Brücken zum Fanbereich
        x = BRUECKEN_X; mitte = []
        for grenze in ((-40, 40), (60, 130)):
            y = [p[1] for p in self.R.INF if abs(p[0] - x) < 3 and grenze[0] < p[1] < grenze[1]]; mitte.append(sum(y) / len(y))
        lauf = 11.0; halb = self.R.INFIELD_BREITE / 2 + 4; d, l = BRUECKE_LICHT, BRUECKE_BREITE / 2; q = self.R.quader
        self.weg([(x, -61), (x, mitte[0] - halb - lauf)], 3, SAND); self.weg([(x, mitte[0] + halb + lauf), (x, mitte[1] - halb - lauf)], 3, SAND)
        for m in mitte:
            q("Bruecke Deck", STAHL, x - l, x + l, m - halb, m + halb, d, d + .5)
            for sx in (-l, l - .08): q("Bruecke", STAHL, x + sx, x + sx + .08, m - halb, m + halb, d + .5, d + 1.6)
            for v in (-1, 1):
                q("Bruecke", self.R.BETON, x - l, x + l, m + v * halb - .4, m + v * halb + .4, -.3, d)
                for i in range(16): z = (d + .5) * (1 - (i + 1) / 16); a, b = sorted((m + v * (halb + i * lauf / 16), m + v * (halb + (i + 1) * lauf / 16))); q("Bruecke", self.R.BETON, x - l, x + l, a, b, max(-.3, z - .35), z + .02)
            for i in range(5): self.mensch(x + self.zufall.uniform(-1.4, 1.4), m + self.zufall.uniform(-8, 8), d + .5)
            for v in (-1, 1): self.leuchte(x + 3.2, m + v * (halb + lauf), 4)
        for y in range(int(mitte[0] + 34), int(mitte[1] - 24), 18): self.leuchte(x + 2.4, y, 3.5)
        self.bruecken = mitte

    # ---- Tunnel unter Kurve 4
    def tunnel_masse(self):
        R, s = self.R, TUNNEL_S; x, y, w = R.oval(s); u = (-math.sin(w), math.cos(w))
        innen = R.innen(s) + R.APRON + 1.5; aussen = -(R.innen(s) + R.MAUER_DICKE + self.sicherheit.rueck(s) + 2 * R.aussen_hoehe(s) + 2)
        tief = -.3 - .7 - TUNNEL_LICHT; lang = -tief / TUNNEL_NEIGUNG
        return dict(x=x, y=y, w=math.atan2(u[1], u[0]), u=u, innen=innen, aussen=aussen, tief=tief, lang=lang)

    def boden(self, farbe):
        """Gelände mit zwei Einschnitten für die Rampen."""
        t, g, b = self.tunnel_masse(), 3200, TUNNEL_BREITE / 2 + .4; (ux, uy) = t["u"]
        U = [-g, t["aussen"] - t["lang"], t["aussen"], t["innen"], t["innen"] + t["lang"], g]; W = [-g, -b, b, g]
        for i in range(5):
            for k in range(3):
                if k == 1 and i in (1, 3): continue
                for q in self.versorgung.ohne_becken([(t["x"] + ux * a - uy * c, t["y"] + uy * a + ux * c) for a, c in ((U[i], W[k]), (U[i + 1], W[k]), (U[i + 1], W[k + 1]), (U[i], W[k + 1]))]):
                    self.R.sammle("Gelaende", farbe, [(*p, -.3) for p in q], [(0, j, j + 1) for j in range(1, len(q) - 1)])

    def tunnel(self):
        t = self.tunnel_masse(); (ux, uy) = t["u"]; b = TUNNEL_BREITE / 2; T = t["tief"]; R = self.R
        P = lambda a, c, z: (t["x"] + ux * a - uy * c, t["y"] + uy * a + ux * c, z)
        def flaeche(name, farbe, *p): R.sammle(name, farbe, list(p), [(0, 1, 2), (0, 2, 3)])
        A, I, L = t["aussen"], t["innen"], t["lang"]
        for name, u0, u1, z0, z1 in (("Tunnel Rampe", A - L, A, -.25, T), ("Tunnel Strasse", A, I, T, T), ("Tunnel Rampe", I, I + L, T, .0)):
            flaeche(name, ASPHALT, P(u0, -b, z0), P(u1, -b, z1), P(u1, b, z1), P(u0, b, z0))
            flaeche("Tunnel Linie", (.95, .95, .95), P(u0, .9, z0 + .03), P(u1, .9, z1 + .03), P(u1, 1.05, z1 + .03), P(u0, 1.05, z0 + .03))
            flaeche("Tunnel Gehweg", SAND, P(u0, -b, z0 + .16), P(u1, -b, z1 + .16), P(u1, -b + 2.6, z1 + .16), P(u0, -b + 2.6, z0 + .16))
            for v in (-1, 1):
                for c in (b, b + .4): flaeche("Tunnel Wand", R.BETON, P(u0, v * c, z0 - .2), P(u1, v * c, z1 - .2), P(u1, v * c, .7 if name != "Tunnel Strasse" else -.35), P(u0, v * c, .7 if name != "Tunnel Strasse" else -.35))
                if name != "Tunnel Strasse": flaeche("Tunnel Wand", R.BETON, P(u0, v * b, .7), P(u1, v * b, .7), P(u1, v * (b + .4), .7), P(u0, v * (b + .4), .7))
        z = T + TUNNEL_LICHT; flaeche("Tunnel Decke", R.BETON, P(A, -b, z), P(I, -b, z), P(I, b, z), P(A, b, z))
        for a, k in ((A, -.3), (I, .3)):
            q = [P(a + j, c, h) for h in (z, .9) for j, c in ((0, -b - .4), (k, -b - .4), (k, b + .4), (0, b + .4))]
            R.sammle("Tunnel Portal", R.WEISS, q, [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7)] + [x for i in range(4) for j in [(i + 1) % 4] for x in ((i, j, j + 4), (i, j + 4, i + 4))])
        for u, h in ((A - L, -.24), (I + L, .02)): flaeche("Tunnel Wand", R.BETON, P(u, -b - .4, -.6), P(u, b + .4, -.6), P(u, b + .4, h), P(u, -b - .4, h))
        for i in range(5): p = P(A + (I - A) * (i + .5) / 5, 0, z - .2); self.lampen.append([round(p[0], 1), round(p[1], 1), round(p[2], 1), 3]); self.kasten("Lampen", (.85, .87, .88), p[0], p[1], t["w"], -1, 1, -.15, .15, z - .12, z - .02)
        e = P(I + L, 0, 0); self.weg(self.weich([e[:2], P(I + L + 9, 0, 0)[:2], (R.HOF_WEST - 9, -88), (R.HOF_WEST + 1, -92)]), 8.0); a = P(A - L, 0, 0); self.weg([a[:2], P(A - L - 260, 0, 0)[:2]], 9.0, z=-.24)
        self.tunnel_ende = e; self.tunnel_achse = (P(A - L, 0, 0), P(A, 0, 0), P(I, 0, 0), e)
        for u in (I + 14, I + 44): q = P(u, b + 1.6, 0); self.leuchte(q[0], q[1], 4)

    # ---- Videowände
    def videowaende(self):
        b, h, z = WAND_NEU_MASS
        for name, x, y, grad in WAND_NEU:
            w = math.radians(180 - grad); k = self.kasten       # u nach rechts vom Betrachter aus gesehen
            for u in (-b / 3, b / 3): k(name, self.R.BLECH, x, y, w, u - .5, u + .5, .6, 1.6, -.3, z + h - 1)
            k(name, self.R.DUNKEL, x, y, w, -b / 2, b / 2, -.4, .6, z, z + h); k(name + " Rahmen", (.78, .20, .17), x, y, w, -b / 2 - .4, b / 2 + .4, -.5, .7, z + h, z + h + .9)
            r = math.radians(grad); self.waende.append([round(x + math.sin(r) * .55, 2), round(y + math.cos(r) * .55, 2), z + h / 2, b - .6, h - .6, grad])

    def baue(self):
        self.haupttribuene(); self.gegentribuene(); self.zaun(); self.flutlicht(); self.terrasse()
        self.camping(); self.fanbereich(); self.wege_bauen(); self.tunnel(); self.videowaende(); self.aussen.baue(); self.sicherheit.baue()

    def daten(self):
        return dict(menschen=self.menschen, fahnen=self.fahnen, lampen=self.lampen, waende=self.waende, wege=self.wege, haupt=round(self.s_haupt, 1), aussen=self.aussen.daten(), sicher=self.sicherheit.daten(), versorgung=self.versorgung.daten())

    def messen(self, t, inf, um):
        """Misst am fertigen Modell."""
        R = self.R; kante = R.INFIELD_BREITE / 2; leben = [p[:2] for n in ("Camping", "Fanplatz", "Duschhaus", "Kiosk") for p in t[n][::2]]
        mauer = t["Mauer aussen"][::2]; vorn = [p for n in ("Haupttribuene", "Gegentribuene") for p in t[n][:60:2]]
        punkt = lambda p, w: math.hypot(max(w[0] - p[0], p[0] - w[1], 0), max(w[2] - p[1], p[1] - w[3], 0))
        kiste = lambda q: (min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)); neu = [kiste(t[n]) for n, *_ in WAND_NEU]
        spalt = lambda a, b: math.hypot(max(a[0] - b[1], b[0] - a[1], 0), max(a[2] - b[3], b[2] - a[3], 0))
        camp = [p for p in leben if self.drin(*p)]
        # Terrasse gehört zu "Camping", liegt aber außerhalb des Ovals
        return {"Zuschauerplätze": self.sitze(), "Stellplätze im Infield": len(self.camp), "Lichtmasten am Oval": self.mastzahl(t),
                "Freiraum Camping/Fanbereich zum Infield-Kurs (m)": min(math.dist(p, q[:2]) for p in camp for q in inf[::2]) - kante,
                "Freiraum Camping/Fanbereich zum Apron (m)": min(math.dist(p, q) for p in camp for q in self.apron),
                "Freiraum Mauer zu den Tribünen (m)": min(math.dist(p[:2], q[:2]) for p in vorn for q in mauer),
                "Freiraum neue Videowände (m)": min(min(spalt(a, b) for a in neu for b in um.values()), min(punkt(p, a) for p in inf for a in neu) - kante),
                "Tunnel, lichte Höhe (m)": min(p[2] for p in t["Tunnel Decke"]) - max(p[2] for p in t["Tunnel Strasse"]),
                "Brücken, lichte Höhe über dem Kurs (m)": min(p[2] for p in t["Bruecke Deck"]), **self.aussen.messen(t, self.sitze()), **self.sicherheit.messen(t, um), **self.versorgung.messen(), **self.ergaenzung.messen()}

    def sitze(self):
        n = 0
        for m, k in ((HAUPT, self.R.BOGENRADIUS_ZIEL), (GEGEN, None)): n += int((m["laenge"] * m["reihen"] - self.weggefallen(m)) * (1 - GAENGE) / SITZ) + 2 * m["rolli"]["paare"] * len(self.podeste(m))
        return n

    def weggefallen(self, m):
        """Meter Sitzreihe, die für Podeste und Zugänge entfallen."""
        return len(self.podeste(m)) * (3 * (m["rolli"]["paare"] * ROLLI_PAAR + .6) + 6 * ROLLI_TOR)

    def mastzahl(self, t): return sum(1 for p in t["Lichtmasten"] if abs(p[2] + .3) < .01) / 4

    # ---- Lageplan
    def svg(self, f):
        R = self.R; S = R.linie(-self.s_haupt, self.s_haupt, 8); m = R.OVAL_LAENGE / 2; G = R.linie(m - GEGEN["laenge"] / 2, m + GEGEN["laenge"] / 2, 10); T = R.linie(self.s_t3 - TERRASSE["laenge"] / 2, self.s_t3 + TERRASSE["laenge"] / 2, 8)
        ring = lambda S, a, b, farbe: f'<polygon points="{f([self.p(s, a, 0) for s in S] + [self.p(s, b, 0) for s in reversed(S)])}" fill="{farbe}"/>'
        e = HAUPT["e"] + HAUPT["reihen"] * HAUPT["tief"]; g = GEGEN["e"] + GEGEN["reihen"] * GEGEN["tief"]
        o = [ring(S, 14, e, "#3c5a78"), ring(S, e, e + 11, "#1f3550"), ring(G, 14, g, "#3c5a78"), ring(T, 20, 53.8, "#8a7d6b")]
        a, b, c, d = self.tunnel_achse
        o += [f'<polyline points="{f([a, d])}" fill="none" stroke="#777" stroke-width="{TUNNEL_BREITE}" /><polyline points="{f([b, c])}" fill="none" stroke="#1d2126" stroke-width="{TUNNEL_BREITE}" stroke-dasharray="4 3"/>',
              f'<polyline points="{f(self.strasse)}" fill="none" stroke="#8b8e94" stroke-width="6"/>']
        x0, x1, y0, y1 = FANPLATZ; h0, h1, h2, h3 = HALLE; u0, u1, v0, v1 = BUEHNE
        o += [f'<rect x="{x0}" y="{-y1}" width="{x1 - x0}" height="{y1 - y0}" fill="#d9ccae"/><rect x="{h0}" y="{-h3}" width="{h1 - h0}" height="{h3 - h2}" fill="#e2a93b"/><rect x="{u0}" y="{-v1}" width="{u1 - u0}" height="{v1 - v0}" fill="#1d2126"/>']
        w, t = PLATZ_CAMPING
        o.append(f'<path d="{"".join(f"M{x - w / 2 + .6:.1f} {-y - t / 2 + .8:.1f}h{w - 1.2:.1f}v{t - 1.6:.1f}h-{w - 1.2:.1f}z" for x, y, _ in self.camp)}" fill="#8a7d6b"/>')
        o += [f'<rect x="{x - 7:.1f}" y="{-y - 4:.1f}" width="14" height="8" fill="#3c5a78"/>' for x, y in self.camp_haus]
        for _, x, y, grad in WAND_NEU: o.append(f'<rect x="{-WAND_NEU_MASS[0] / 2}" y="-1.5" width="{WAND_NEU_MASS[0]}" height="3" fill="#c8372d" transform="translate({x} {-y}) rotate({grad - 180})"/>')
        o += [f'<circle cx="{x:.1f}" cy="{-y:.1f}" r="2.6" fill="#f0b400" stroke="#1d2126" stroke-width=".6"/>' for x, y in self.masten]
        return o + self.sicherheit.svg_unten(f)

    def bruecken_svg(self):
        l = self.R.INFIELD_BREITE / 2 + 15; x = BRUECKEN_X
        return [f'<path d="M{x} 61V{-self.bruecken[1] - l:.1f}" stroke="#8b8e94" stroke-width="2" stroke-dasharray="5 3"/>'] + [f'<path d="M{x} {-m - l:.1f}v{2 * l:.1f}" stroke="#1d2126" stroke-width="4"/>' for m in self.bruecken]
