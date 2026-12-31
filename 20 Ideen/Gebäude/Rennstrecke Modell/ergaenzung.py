"""Baut Spotterstand, Rollstuhlplätze und Aufzüge, Lautsprecher, Fahrersaal, Müllhof und Tonnen.

Wird von umfeld.py angelegt und läuft nach versorgung.py. Die Podeste für Rollstühle schneidet umfeld.py aus den Rängen (rolli in HAUPT und GEGEN).
Geändert wird nur der Block MASSE. x = Ost, y = Nord, Meter; s = Weg ab Start/Ziel, e = Abstand nach außen ab der Mauer.
"""
import math, random

# ---------------------------------------------------------------- MASSE
SPOTTER = dict(s0=18.0, s1=45.0, hoch=3.9, stufe=.7, tief=1.5, plaetze=22)     # zwei Stufen auf dem Logendach, über den Lampen; Plätze je Stufe
ROLLI_REGEL = lambda sitze: 36 + math.ceil((sitze - 5000) / 200)                # ADA 221.2.1 ab 5.001 Sitzen, je Tribüne
AUFZUG = dict(neben=6.4, breit=5.0, tief=5.0, kabinen=2)                        # Turm neben jedem Treppenturm
LAUT_TRIBUENE, LAUT_GEGEN, LAUT_PLATZ = 28.0, 25.0, 40.0                        # Abstand der Lautsprecher: Logendach, Gegentribüne, Vorplatz
LAUT_WEITE, LAUT_MAST = 45.0, 8.0                                               # Reichweite und Höhe der Masten im Infield
MUELL_HOF = (-746, -690, -130, -74)                                             # x von, bis, y von, bis
MUELL_KG = .68                                                                  # je Zuschauer (1,5 Pfund)
TONNE_JE = 56                                                                   # Zuschauer je Tonne (Daytona: 3.000 auf 168.000 Sitze)
# ----------------------------------------------------------------------
STAHL, ROT, BLAU, GRUEN, ASPHALT = (.62, .65, .68), (.78, .20, .17), (.16, .27, .47), (.10, .45, .28), (.36, .37, .39)
SCHWARZ, TON, KLAR = (.09, .10, .11), (.16, .17, .19), (.72, .84, .90, .22)


class Ergaenzung:
    def __init__(self, U): self.U, self.R = U, U.R; self.zufall = random.Random(33); self.zahlen, self.masten, self.tonnen = {}, [], 0

    # ---- 1 Spotterstand
    def spotterstand(self):
        U, R, m = self.U, self.R, SPOTTER; H = U.masse["HAUPT"]; e = H["e"] + H["reihen"] * H["tief"] - 3.4; a, b = m["s0"], m["s1"]; dach = U.dach + .5; n = "Spotterstand"; t = m["tief"]
        for i in (0, 1):
            z = U.dach + m["hoch"] + i * m["stufe"]; e0 = e + i * t; U.bogen(n, (.45, .47, .50), a, b, e0, e0 + t, z - .16, z, 9)
            for s in R.linie(a + .3, b - .3, 6.6):
                for v in (.15, t - .15): U.bogen(n, STAHL, s - .1, s + .1, e0 + v - .1, e0 + v + .1, dach, z - .16, 1)
            for h in (.55, 1.08): U.bogen(n, STAHL, a, b, e0 + .03, e0 + .08, z + h - .05, z + h, 9)
            for s in R.linie(a, b, 3): U.bogen(n, STAHL, s - .03, s + .03, e0 + .02, e0 + .08, z, z + 1.05, 1)
            for k in range(m["plaetze"]):
                s = a + (k + .5) * (b - a) / m["plaetze"]; w = R.oval(s)[2] + math.pi / 2; x, y, _ = U.p(s, e0 + .45, 0); U.menschen.append([round(x, 1), round(y, 1), round(z, 2), round(w, 1), (k * 5 + i * 3) % 8])
        z = U.dach + m["hoch"]; U.bogen(n, ROT, a - .05, b + .05, e - .06, e, z - .75, z - .16, 9); hinten = e + 2 * t; oben = z + m["stufe"]
        U.bogen(n, STAHL, a, b - 1.4, hinten - .06, hinten, oben + 1.03, oben + 1.08, 9); U.bogen(n, STAHL, a, b - 1.4, hinten - .06, hinten, oben + .5, oben + .55, 9)
        for v in (a, b): U.bogen(n, STAHL, v - .04, v + .04, e, hinten, z + 1.03, z + 1.08, 1); U.bogen(n, STAHL, v - .04, v + .04, e + t, hinten, oben + 1.03, oben + 1.08, 1)
        for s in R.linie(a, b - 1.4, 3): U.bogen(n, STAHL, s - .03, s + .03, hinten - .06, hinten, oben, oben + 1.05, 1)
        stufen = 23; lauf = 6.6                               # Treppe vom Dach
        for i in range(stufen): h = oben - (i + 1) * (oben - dach) / (stufen + 1); k = hinten + i * lauf / stufen; U.bogen(n, (.45, .47, .50), b - 1.3, b, k, k + lauf / stufen + .02, h - .06, h, 2)
        for v in (b - 1.34, b + .02):
            p, q = U.p(v, hinten, oben + 1), U.p(v, hinten + lauf, dach + 1); U.versorgung.rohr(n, STAHL, p, q, .04, 5); U.versorgung.rohr(n, STAHL, (*p[:2], oben), p, .04, 5); U.versorgung.rohr(n, STAHL, (*q[:2], dach), q, .04, 5)
        s = (a + b) / 2; x, y, _ = U.p(s, e - .1, 0); U.aussen.schild(x, y, z - .45, U.aussen.nach_aussen(s) + 180, 7, .56, "SPOTTER", "#c8372d")
        self.zahlen["Plätze auf dem Spotterstand"] = 2 * m["plaetze"]

    # ---- 2 Rollstuhlplätze und Aufzüge
    def rollstuhl(self, s, e, z):
        """Rollstuhl mit Person, Blick zur Strecke; e = Mitte des Platzes."""
        x, y, _ = self.U.p(s, e, 0); w = self.R.oval(s)[2]; k = lambda c, *a: self.U.kasten("Rollstuehle", c, x, y, w, *a)
        for u in (-.31, .25): k(SCHWARZ, u, u + .06, -.32, .26, z + .02, z + .60)
        k(BLAU, -.24, .24, -.22, .24, z + .42, z + .50); k(BLAU, -.24, .24, -.28, -.22, z + .48, z + .95); k(STAHL, -.2, .2, .42, .60, z + .10, z + .14)
        self.U.menschen.append([round(x, 1), round(y, 1), round(z - .42, 2), round(w + math.pi / 2, 1), self.zufall.randrange(8)])

    def rollstuhlplaetze(self):
        U, R, r = self.U, self.R, self.zufall; self.rolli = {}; sicht = []
        for name, m in (("Haupttribuene", U.masse["HAUPT"]), ("Gegentribuene", U.masse["GEGEN"])):
            P = U.podeste(m); t = m["tief"]; n = m["rolli"]["paare"]; self.rolli[name] = n * len(P)
            for s, h, tor, r0, e, z in P:
                e1 = e + 3 * t; N = "Rollstuhlplaetze"; f = z + .05
                U.bogen(N, (.74, .75, .76), s - h, s + h, e, e1, z - 1.25, f, 7); U.bogen(N, BLAU, s - h, s + h, e - .04, e, f - .45, f + .02, 7)
                U.bogen(N + " Netz", KLAR, s - h, s + h, e + .02, e + .06, f, f + .82, 7); U.bogen(N, STAHL, s - h, s + h, e, e + .08, f + .82, f + .87, 7)
                for v in (-1, 1): c = s + v * h; U.bogen(N, STAHL, c - .03, c + .03, e, e1, f + .82, f + .87, 1); U.bogen(N + " Netz", KLAR, c - .02, c + .02, e, e1, f, f + .82, 1)
                # Zugang aus dem Umgang unter den Rängen
                U.bogen(N, R.WEISS, s - tor, s + tor, e1, e1 + 5.6, z - .1, f + 2.55, 3); U.bogen(N, R.DUNKEL, s - tor * .72, s + tor * .72, e1 - .03, e1, f, f + 2.1, 2); U.bogen(N, BLAU, s - tor, s + tor, e1 - .05, e1, f + 2.13, f + 2.55, 2)
                x, y, _ = U.p(s, e1 - .1, 0); U.aussen.schild(x, y, f + 2.34, U.aussen.nach_aussen(s) + 180, 2.7, .36, "ROLLSTUHL", "#294a78")
                for i in range(n):
                    c = s - h + (.3 + (i + .5) * U.masse["ROLLI_PAAR"]) * h * 2 / (n * U.masse["ROLLI_PAAR"] + .6); g = h * 2 / (n * U.masse["ROLLI_PAAR"] + .6)
                    if r.random() < .7: self.rollstuhl(c - .27 * g, e + .75, f)
                    x, y, _ = U.p(c + .45 * g, e + .75, 0); w = R.oval(s)[2]; U.kasten("Rollstuehle", (.25, .27, .30), x, y, w, -.22, .22, -.2, .22, f + .40, f + .46); U.kasten("Rollstuehle", (.25, .27, .30), x, y, w, -.22, .22, -.24, -.2, f + .40, f + .85)
                    if r.random() < .6: U.menschen.append([round(x, 1), round(y, 1), round(f - .42, 2), round(w + math.pi / 2, 1), r.randrange(8)])
                # Sicht über den Kopf eines Stehenden in der Reihe davor: ab welchem e ist die Bahn (2 m hoch) zu sehen?
                a, b = m["stufe"]; davor = z - sum(a + (b - a) * j / (m["reihen"] - 1) for j in range(r0 - 1, r0 + 2)); auge = (e + .75, f + 1.2); kopf = (e - .42, davor + 1.75); sicht.append(auge[0] - (auge[1] - 2) * (auge[0] - kopf[0]) / (auge[1] - kopf[1]) if auge[1] > kopf[1] else 1e9)
        self.zahlen["Rollstuhlplätze"] = sum(self.rolli.values()); self.zahlen["Rollstuhlplätze, Sicht über Stehende ab (m vor der Mauer)"] = max(sicht)

    def aufzugturm(self, s, e, hoch, k=1.0, halt=()):
        """Glasturm mit zwei Kabinen an der Rückseite der Tribüne."""
        U, R, m = self.U, self.R, AUFZUG; b = m["breit"] / k; n = "Aufzuege"; g = U.aussen.nach_aussen(s)
        U.bogen(n + " Glas", R.GLAS, s + .12, s + b - .12, e, e + m["tief"] - .1, .1, hoch, 3)
        for v in (0, b / 2, b): 
            for u in (.0, m["tief"]): U.bogen(n, R.WEISS, s + v - .16, s + v + .16, e + u - .16, e + u + .16, -.3, hoch, 1)
        for z in halt: U.bogen(n, R.WEISS, s - .1, s + b + .1, e, e + m["tief"] + .12, z - .22, z, 3)
        U.bogen(n, ROT, s - .2, s + b + .2, e - .1, e + m["tief"] + .25, hoch, hoch + 1.1, 3)
        for i in range(m["kabinen"]):
            z = self.zufall.choice((0, *halt)); c = s + b * (.25 + .5 * i); U.bogen(n + " Kabinen", (1, .82, .45), c - .85, c + .85, e + m["tief"] - 1.9, e + m["tief"] - .2, z + .05, z + 2.35, 1)
            U.bogen(n, R.DUNKEL, c - .7, c + .7, e + m["tief"] + .1, e + m["tief"] + .2, -.1, 2.2, 1)
        x, y, _ = U.p(s + b / 2, e + m["tief"] + .3, 0); U.aussen.schild(x, y, 3.2, g, 4.4, .8, "AUFZUG", "#294a78")
        self.V.pruefe("Aufzug s %.0f" % s, [U.p(t, u, 0)[:2] for t, u in ((s, e + 1), (s + b, e + 1), (s + b, e + m["tief"]), (s, e + m["tief"]))], 0, False, ("Haupttribuene Bau", "Haupttribuene Band", "Haupttribuene Glas", "Gegentribuene", "Gegentribuene Stahl"))
        self.kabinen += m["kabinen"]

    def aufzuege(self):
        U, R = self.U, self.R; self.kabinen = 0; H, G = U.masse["HAUPT"], U.masse["GEGEN"]; e = H["e"] + H["reihen"] * H["tief"] + 11; k = (R.BOGENRADIUS_ZIEL + R.B2 + e) / R.BOGENRADIUS_ZIEL
        eb = sorted({q[5] for q in U.podeste(H)}); halt = (*eb, U.dach - 10, U.dach - 7.4, U.dach - 3.7, U.dach + .5)
        def frei(s, e, b): return not self.V.treffer([U.p(t, u, 0)[:2] for t, u in ((s, e + 1.5), (s + b, e + 1.5), (s + b, e + AUFZUG["tief"] + .3), (s, e + AUFZUG["tief"] + .3))], .3, False) - {"Haupttribuene Bau"}
        for i in range(8):                                   # auf der freien Seite des Treppenturms
            s = (i - 3.5) * (2 * U.s_haupt - 70) / 7; b = AUFZUG["breit"] / k; self.aufzugturm(next((q for d in range(0, 24) for q in (s + AUFZUG["neben"] + d, s - AUFZUG["neben"] - d - b) if frei(q, e, b)), s + AUFZUG["neben"]), e, U.dach + 3.2, k, halt)
        eb = U.podeste(G)[0][5]; e = G["e"] + G["reihen"] * G["tief"]; m = R.OVAL_LAENGE / 2
        for v in (-1, 1):                                    # Gegentribüne: Turm und Steg unter den Rängen
            s = next((q for d in range(0, 14) for q in (m + v * (50 - d) - 2.5, m + v * (50 + d) - 2.5) if frei(q, e, 5)), m + v * 50 - 2.5); self.aufzugturm(s, e + .4, eb + 3.4, 1, (eb,)); U.bogen("Aufzuege", (.74, .75, .76), s - 24, s + 29, e - 6, e + .4, eb - .25, eb, 8)
            U.bogen("Aufzuege", STAHL, s - 24, s + 29, e + .3, e + .38, eb + 1.0, eb + 1.06, 8)
        self.zahlen["Aufzüge"] = self.kabinen

    # ---- 3 Lautsprecher
    def box(self, x, y, w, z, n=2):
        """n Lautsprecher übereinander; w = Richtung, in die sie strahlen."""
        for i in range(n): self.U.kasten("Lautsprecher", TON, x, y, w, -.05 - i * .07, .50 - i * .07, -.36, .36, z - (i + 1) * .62, z - i * .62 - .05); self.U.kasten("Lautsprecher", (.36, .38, .40), x, y, w, .50 - i * .07, .53 - i * .07, -.32, .32, z - (i + 1) * .62 + .05, z - i * .62 - .1)
        self.laut += n

    def lautmast(self, x, y, z=-.2, h=LAUT_MAST, arme=(0, math.pi)):
        self.V.rohr("Lautsprecher", STAHL, (x, y, z - .1), (x, y, z + h), .09, 6)
        for w in arme: self.box(x + .15 * math.cos(w), y + .15 * math.sin(w), w, z + h - .1)

    def lautsprecher(self):
        U, R = self.U, self.R; self.laut = 0; H, G = U.masse["HAUPT"], U.masse["GEGEN"]; e = H["e"] + H["reihen"] * H["tief"] - 3.2; a = U.s_haupt - 22
        n = round(2 * a / LAUT_TRIBUENE)
        for i in range(n + 1):                                # hängen an der Dachkante der Logen und strahlen auf die Ränge
            s = -a + 2 * a * i / n; x, y, _ = U.p(s, e - .35, 0); w = R.oval(s)[2] + math.pi / 2; U.kasten("Lautsprecher", STAHL, x, y, w, -.4, .3, -.06, .06, U.dach + .1, U.dach + .2); self.box(x, y, w, U.dach + .1, 4)
        m = R.OVAL_LAENGE / 2; b = G["laenge"] / 2 - 12.5; e = G["e"] + G["reihen"] * G["tief"] + .25; a, c = G["stufe"]; oben = G["z"] + (a + c) / 2 * G["reihen"]
        for i in range(int(2 * b / LAUT_GEGEN) + 1): s = m - b + i * LAUT_GEGEN; x, y, _ = U.p(s, e, 0); w = R.oval(s)[2] + math.pi / 2; self.V.rohr("Lautsprecher", STAHL, (x, y, 0), (x, y, oben + 7), .11, 6); self.box(x + .15 * math.cos(w), y + .15 * math.sin(w), w, oben + 6.9, 3)
        def frei(x, y, r=.7): return not self.V.treffer([(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)], .3)
        for mitte, halb, reihe in ((0, U.s_haupt + 10, (84, 82, 86, 98, 99)), (m, G["laenge"] / 2 + 5, (45, 44, 58))):      # Vorplätze
            for i in range(int(2 * halb / LAUT_PLATZ) + 1):
                for ds, k in ((d, k) for d in (0, 3, -3, 6, -6, 9, -9) for k in reihe):
                    s = mitte - halb + i * LAUT_PLATZ + ds; x, y, _ = U.p(s, k, 0)
                    if frei(x, y): w = R.oval(s)[2]; self.lautmast(x, y, -.1, 6.5, (w, w + math.pi)); break
                else: self.V.stoss.append("Lautsprecher am Vorplatz ohne Platz")
        # Infield: Masten, bis jeder Stellplatz und das Boxengelände in Reichweite liegt
        x0, x1, y0, y1 = U.masse["FANPLATZ"]; ziele = [(p[0], p[1]) for p in U.camp] + [(x, y) for x in range(x0 + 5, x1, 15) for y in range(y0 + 5, y1, 15)] + [(x, y) for x in range(-225, 196, 15) for y in range(-175, -65, 15)]
        orte = [(x, y) for x in range(-330, 210, 5) for y in range(-190, 236, 5) if U.drin(x, y)]; orte = [p for p in orte if min(math.dist(p, q[:2]) for q in R.INF[::3]) > R.INFIELD_BREITE / 2 + 8 and frei(*p)]; offen = set(ziele)
        nah = {p: {q for q in offen if math.dist(p, q) <= LAUT_WEITE} for p in orte}
        while offen:
            p = max(nah, key=lambda p: len(nah[p] & offen))
            if not nah[p] & offen: self.V.stoss.append(f"{len(offen)} Orte im Infield ohne Lautsprecher"); break
            offen -= nah[p]; self.masten.append(p); self.lautmast(*p, 0, LAUT_MAST, (0, 2.1, 4.2))
        self.zahlen["Lautsprecher"] = self.laut; self.zahlen["davon Masten im Infield"] = len(self.masten)

    # ---- 4 Fahrersaal
    def fahrersaal(self):
        U, R, q, r = self.U, self.R, self.R.quader, self.zufall; _, cx, cy, l, b, h = next(k for k in R.BAUTEN if k[0] == "Fahrersaal"); x0, x1, y0, y1 = cx - l / 2, cx + l / 2, cy - b / 2, cy + b / 2; n = "Fahrersaal"
        q(n + " Band", ROT, x0 - .1, x1 + .1, y0 - .1, y1 + .1, h - .9, h - .15)
        q(n + " Glasfront", R.GLAS, x1 - .02, x1 + .1, y0 + 2, y1 - 2, .1, 3.4)
        for i in range(6): y = y0 + 2 + i * (b - 4) / 5; q(n + " Glasfront", R.WEISS, x1, x1 + .16, y - .1, y + .1, 0, 3.5)
        q(n + " Tueren", R.DUNKEL, x1 + .02, x1 + .14, cy - 2, cy + 2, .05, 2.5); q(n + " Vordach", R.WEISS, x1, x1 + 5, cy - 6, cy + 6, 3.5, 3.85); q(n + " Vordach", ROT, x1 + 4.9, x1 + 5.05, cy - 6.05, cy + 6.05, 3.4, 3.95)
        for v in (-5.5, 5.5): q(n + " Vordach", STAHL, x1 + 4.4, x1 + 4.6, cy + v - .1, cy + v + .1, 0, 3.5)
        q(n + " Tueren", R.DUNKEL, x0 + 3, x0 + 5, y0 - .1, y0, .05, 2.3); q(n + " Technik", STAHL, cx - 9, cx - 5, cy - 2, cy + 2, h + .5, h + 1.7); q(n + " Technik", STAHL, cx + 3, cx + 7, cy - 2, cy + 2, h + .5, h + 1.7)
        U.aussen.schild(x1 + .15, cy, h - .52, 90, 15, .7, "FAHRERBESPRECHUNG", "#c8372d"); U.aussen.schild(cx, y0 - .15, h - .52, 180, 15, .7, "FAHRERBESPRECHUNG", "#c8372d")
        for _ in range(34): U.mensch(x1 + r.uniform(1, 13), cy + r.gauss(0, 4.5), .02)
        self.zahlen["Fahrersaal (m²)"] = l * b

    # ---- 5 Müllhof und Tonnen
    def muellwagen(self, x, y, w, voll=True):
        k = lambda c, *a, n="Muellwagen": self.U.kasten(n, c, x, y, w, *a); W = self.R.WEISS
        k((.30, .55, .30), -4.4, 1.6, -1.25, 1.25, .75, 3.3); k(GRUEN, -5.4, -4.4, -1.2, 1.2, .5, 2.9); k(W, 2.0, 4.0, -1.2, 1.2, .5, 2.8); k(self.R.DUNKEL, 3.5, 4.03, -1.1, 1.1, 1.7, 2.6); k(SCHWARZ, -4.6, 3.8, -.9, .9, .25, .75)
        for u in (-3.4, -2.2, 3.0):
            for v in (-1.05, 1.05): k(SCHWARZ, u - .5, u + .5, v - .18, v + .18, -.2, .8)

    def container(self, x, y, w, farbe, presse=False):
        k = lambda c, *a: self.U.kasten("Container", c, x, y, w, *a)
        k(farbe, -3.2, 3.2, -1.2, 1.2, -.02, 2.35 if not presse else 2.6)
        for u in range(-3, 4): k(tuple(c * .8 for c in farbe), u - .06, u + .06, -1.26, 1.26, .1, 2.2)
        if presse: k(STAHL, 3.2, 5.0, -1.0, 1.0, .0, 1.7); k(ROT, 3.5, 4.7, -.8, .8, 1.7, 2.5)
        else: k((.24, .23, .21), -3.05, 3.05, -1.05, 1.05, 2.3, 2.38)
        k(STAHL, -3.4, -3.2, -.5, .5, .5, .8)

    def muellhof(self):
        U, R, q, r, V = self.U, self.R, self.R.quader, self.zufall, self.V; x0, x1, y0, y1 = MUELL_HOF; P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; W = R.WEISS; tor = (y0 + y1) / 2 - 12
        V.pruefe("Müllhof", P, 3); U.aussen.platte("Muellhof", ASPHALT, x0, x1, y0, y1, -.225); V.zaun("Muellhof Zaun", P, ((x0, tor, 5),), 2.4); U.weg([(-760, tor), (x0 + 4, tor)], 7, ASPHALT, -.215)
        # Sortierhalle, zum Hof offen
        a, b, c, d = x0 + 6, x1 - 6, y1 - 19, y1 - 4; n = "Sortierhalle"
        q(n, W, a, b, d - .3, d, -.3, 6.5); q(n, W, a, a + .3, c, d, -.3, 6.5); q(n, W, b - .3, b, c, d, -.3, 6.5); R.dach(n + " Dach", R.BLECH, a - 1, b + 1, c - 1.5, d + 1, 6.5, 1.8); q(n, GRUEN, a - .1, b + .1, c - .1, c + .2, 5.6, 6.5)
        for i in range(1, 4): x = a + i * (b - a) / 4; q(n, STAHL, x - .2, x + .2, c, c + .4, -.3, 5.6); q(n, R.BETON, x - .2, x + .2, c + 4, d, -.3, 2.6)
        for i, f in enumerate(((.62, .50, .36), (.55, .60, .66), (.28, .48, .36), (.24, .24, .25))):       # Pappe, Dosen, Flaschen, Restmüll
            m = a + (i + .5) * (b - a) / 4
            for _ in range(26): x, y, g = m + r.uniform(-3.6, 3.6), d - 1.2 - abs(r.gauss(0, 2.6)), r.uniform(.35, .9); U.kasten("Muell", tuple(k * r.uniform(.8, 1.15) for k in f), x, max(c + 4, y), r.uniform(0, 3), -g, g, -g, g, -.25, max(.3, (1.9 - (d - y) * .22)) * r.uniform(.5, 1))
            U.aussen.schild(m, c - .15, 6.05, 180, 5.4, .7, ("PAPPE", "DOSEN", "FLASCHEN", "RESTMÜLL")[i], "#1a7a45")
        for i in range(4): self.container(x0 + 9 + i * 4.2, y0 + 6, math.pi / 2, (.30, .33, .36), True)
        for i in range(6): self.container(x0 + 29 + i * 4.0, y0 + 5, math.pi / 2, (GRUEN, BLAU, (.62, .45, .14))[i % 3])
        # Waage mit Wiegehaus, Wagen
        q("Muellhof Waage", (.50, .52, .54), x0 + 7, x0 + 23, tor - 1.6, tor + 1.6, -.22, -.12); q("Muellhof Waage", (1, .74, .15), x0 + 7, x0 + 23, tor - 1.75, tor - 1.6, -.22, .05); q("Muellhof Waage", (1, .74, .15), x0 + 7, x0 + 23, tor + 1.6, tor + 1.75, -.22, .05)
        q("Wiegehaus", W, x0 + 12, x0 + 17, tor + 3.4, tor + 6.6, -.25, 2.8); q("Wiegehaus", GRUEN, x0 + 11.6, x0 + 17.4, tor + 3, tor + 7, 2.8, 3.1); q("Wiegehaus Glas", R.GLAS, x0 + 13, x0 + 16, tor + 3.35, tor + 6.65, .9, 2.1)
        self.muellwagen(x0 + 15, tor, 0); self.muellwagen(x0 + 36, c - 5, 1.2); self.muellwagen(x1 - 8, tor + 2, math.pi / 2)
        U.aussen.schild(x0 - .3, tor + 9, 1.7, 270, 6, 1.1, "MÜLLHOF", "#1a7a45")
        for x, y in ((x0 + 3, y1 - 24), (x1 - 3, y1 - 24), (x1 - 3, y0 + 3), (x0 + 3, y0 + 3)): U.leuchte(x, y, 7, 2, -.2)
        for _ in range(9): U.mensch(r.uniform(x0 + 8, x1 - 8), r.uniform(tor + 7, c - 2), -.2)
        self.zahlen["Müll an einem Renntag (t)"] = U.sitze() * MUELL_KG / 1000

    def tonne(self, x, y, z=-.2):
        """Runde Tonne mit Deckel, wenn der Platz frei ist."""
        if self.V.treffer([(x - .4, y - .4), (x + .4, y - .4), (x + .4, y + .4), (x - .4, y + .4)]): return
        N = 6; f = (GRUEN, BLAU, (.22, .24, .26))[self.tonnen % 3]; kr = lambda r, h: [(x + r * math.cos(2 * math.pi * i / N), y + r * math.sin(2 * math.pi * i / N), z + h) for i in range(N)]
        self.R.sammle("Tonnen", f, kr(.27, 0) + kr(.31, .92) + [(x, y, z + 1.08)], [t for i in range(N) for k in [(i + 1) % N] for t in ((i, k, N + k), (i, N + k, N + i), (N + i, N + k, 2 * N))]); self.tonnen += 1

    def tonnen_stellen(self):
        U, R = self.U, self.R; m = R.OVAL_LAENGE / 2; a = U.s_haupt + 20
        for k in (72, 80, 87.5, 99, 114): [self.tonne(*U.p(s, k, 0)[:2], -.12 if k < 112 else -.2) for s in R.linie(-a, a, 7.6)]
        for k in (45.5, 58): [self.tonne(*U.p(s, k, 0)[:2], -.12) for s in R.linie(m - 110, m + 110, 8)]
        w = U.masse["PLATZ_CAMPING"]
        for x, y, h in U.camp[::2]: self.tonne(x + w[0] / 2 - .5, y + (w[1] / 2 - .8) * (-1 if h else 1), 0)
        x0, x1, y0, y1 = U.masse["FANPLATZ"]; [self.tonne(x, y, .03) for x in range(x0 + 4, x1, 12) for y in range(y0 + 3, y1, 14)]
        [self.tonne(x, y, 0) for x in range(-225, 196, 17) for y in (-181, -143, -136, -99, -66)]
        for x, y, *_ in U.versorgung.camper[::4]: self.tonne(x + 2.7, y + 5.2)
        for x in (-11.5, 11.5): [self.tonne(x, y) for y in range(-1000, -395, 12)]
        self.zahlen["Tonnen auf dem Gelände"] = self.tonnen; self.zahlen["Tonnen nach Regel"] = math.ceil(U.sitze() / TONNE_JE)

    # ----
    def baue(self):
        self.V = self.U.versorgung; self.V.strassen = set(); self.V.raster(("Hof", "Fanplatz"))      # ebene Plätze, auf denen Masten und Tonnen stehen dürfen
        self.spotterstand(); self.rollstuhlplaetze(); self.aufzuege(); self.lautsprecher(); self.fahrersaal(); self.muellhof(); self.tonnen_stellen()

    def messen(self): return self.zahlen

    def fehler(self):
        o = []; U = self.U
        for name, m in (("Haupttribuene", U.masse["HAUPT"]), ("Gegentribuene", U.masse["GEGEN"])):
            if self.rolli[name] < ROLLI_REGEL(U.plaetze[name]): o.append(f"Zu wenige Rollstuhlplätze: {name}, {self.rolli[name]} statt {ROLLI_REGEL(U.plaetze[name])}")
        if self.zahlen["Rollstuhlplätze, Sicht über Stehende ab (m vor der Mauer)"] < 0: o.append("Rollstuhlplätze ohne freie Sicht auf die Bahn")
        if self.tonnen < self.zahlen["Tonnen nach Regel"]: o.append("Zu wenige Tonnen")
        if self.zahlen["Plätze auf dem Spotterstand"] < self.R.BOX_PLAETZE: o.append("Spotterstand ist zu klein")
        return o

    def svg_umgebung(self, T, o):
        x0, x1, y0, y1 = MUELL_HOF; o.append(f'<rect x="{x0}" y="{-y1}" width="{x1 - x0}" height="{y1 - y0}" fill="#1a7a45"/>'); T((x0 + x1) / 2, (y0 + y1) / 2 - 8, "L", 24, "#fff")
