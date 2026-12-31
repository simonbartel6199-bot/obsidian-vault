"""Alles, was an die Seitenlinien gehört: Mannschaftsbänke, Technik, Medizin, Schiedsgericht und Fernsehen, dazu die Menschen.

Ein Ort ist (u, d, y): u = längs zum Feld, d = Abstand von der Seitenlinie nach außen, y = Höhe. Heim liegt auf der Seite z > 0, Gast gegenüber.
Abstände nach dem Regelbuch der NFL 2026, Regel 1; die Maße der Geräte sind angenommen."""
import math, random

F, YD = .3048, .9144
RAND = 6 * F                        # weißer Rand
TRAINER = 12 * F                    # durchgezogene gelbe Linie: davor dürfen im Bankbereich nur Trainer stehen
AUSSEN = 6 * F + 9 * F + 4 * .0254  # gestrichelte gelbe Linie neben dem Bankbereich
BANK = 30 * F + 4 * .0254           # so weit müssen die Bänke mindestens weg sein
BEREICH, KNICK = 20 * YD, 25 * YD   # Bänke zwischen den 30-Yard-Linien; an der 25 knickt die gelbe Linie hinter die Bänke
BAENKE = (8, 4.1, 4.5, 6)           # je Mannschaft: Zahl, Länge, Abstand von Mitte zu Mitte, Sitze
DOWN = dict(ball=-16 * YD, erster=-9 * YD)       # passend zur Videowand: 2. & 7 an der 34, also liegt der neue erste Versuch an der 41
FARBEN = dict(s_grau=(.20, .22, .24), s_heim=(.18, .36, .31), s_gast=(.54, .29, .23), s_orange=(.95, .42, .08), s_weiss=(.93, .93, .91), s_zelt=(.10, .28, .60), s_metall=(.62, .65, .67), s_schwarz=(.08, .09, .10), s_gelb=(.95, .77, .15), s_netz=(.78, .80, .80), s_kanne=(.90, .45, .12))
DINGE, SITZENDE, STEHENDE, STAB, TAFELN = [], ([], []), ([], []), [], []


def bauen(S):
    q, viereck, stab = S.quader, S.viereck, S.stab; wuerfel = random.Random(7)
    for nr, s in enumerate((1, -1)):
        o = lambda u, d, y: (u, y, s * (S.FZ + d)); f = s * math.pi / 2; team = ("s_heim", "s_gast")[nr]
        def ding(name, u0, u1, d0, d1): DINGE.append((name, nr, u0, u1, d0, d1))
        k = lambda c, u0, u1, d0, d1, y0, y1: q(c, o, u0, u1, d0, d1, y0, y1)
        st = lambda c, a, b, w=.05: stab(c, o(*a), o(*b), w, w)
        steh = lambda u, d, liste, dreh=0: liste.append((*o(u, d, 0), f + dreh))
        # Bänke mit Rückenlehne, Fußpodest und Gebläse zum Heizen und Kühlen, dahinter die Helme
        n, lang, je, sitze = BAENKE
        for i in range(n):
            u = (i - (n - 1) / 2) * je; a, b = u - lang / 2, u + lang / 2; ding("Bank", a, b, BANK, BANK + .95)
            k("s_grau", a, b, BANK, BANK + .95, 0, .1); k(team, a + .45, b, BANK + .38, BANK + .82, .38, .46); k("s_grau", a + .45, b, BANK + .42, BANK + .82, .1, .38); k(team, a + .45, b, BANK + .82, BANK + .92, .38, 1.15); k("s_metall", a, a + .4, BANK + .3, BANK + .92, .1, .95); k("s_schwarz", a + .05, a + .35, BANK + .28, BANK + .3, .45, .85)
            for j in range(sitze):
                v = a + .45 + (j + .5) * (lang - .45) / sitze
                if wuerfel.random() < .5: SITZENDE[nr].append((*o(v, BANK + .62, .0), f))
                else: k("s_weiss", v - .13, v + .13, BANK + .74, BANK + .96, 1.15, 1.38)
        # Getränketische mit Kühlbehältern und Bechern
        for u in (-9, 0, 9):
            ding("Getränketisch", u - .9, u + .9, 7.8, 8.4); k("s_weiss", u - .9, u + .9, 7.8, 8.4, .72, .76)
            for a in (-.8, .8): k("s_metall", u + a - .03, u + a + .03, 7.85, 8.35, 0, .72)
            for a in (-.55, 0, .55): k("s_kanne", u + a - .17, u + a + .17, 7.95, 8.28, .76, 1.22); k("s_weiss", u + a - .18, u + a + .18, 7.94, 8.29, 1.22, 1.28)
        # Tablet-Wagen, Funkwagen, Taktiktafel
        for u in (-13.5, 13.5):
            ding("Tablet-Wagen", u - .45, u + .45, 7.8, 8.3); k("s_schwarz", u - .45, u + .45, 7.8, 8.3, .12, 1.0)
            for a in (-.28, 0, .28): viereck("licht", o(u + a - .11, 7.84, 1.05), o(u + a + .11, 7.84, 1.05), o(u + a + .11, 8.0, 1.22), o(u + a - .11, 8.0, 1.22))
        ding("Funkwagen", 4, 5, 7.8, 8.4); k("s_grau", 4, 5, 7.8, 8.4, .12, 1.15); st("s_metall", (4.85, 8.3, 1.15), (4.85, 8.3, 2.3), .03)
        for a in (4.2, 4.5): k("s_schwarz", a, a + .2, 7.95, 8.2, 1.15, 1.3)
        ding("Taktiktafel", -5.3, -4.1, 7.3, 7.7); k("s_weiss", -5.3, -4.1, 7.48, 7.52, .85, 1.75)
        for a in (-5.2, -4.2): st("s_metall", (a, 7.3, 0), (a, 7.5, 1.75), .04); st("s_metall", (a, 7.7, 0), (a, 7.5, 1.75), .04)
        # große Ventilatoren mit Sprühnebel an beiden Enden der Bänke
        for u in (-19.2, 19.2):
            ding("Ventilator", u - .5, u + .5, 9.3, 9.8); k("s_schwarz", u - .4, u + .4, 9.35, 9.75, 0, .5); st("s_metall", (u, 9.55, .5), (u, 9.55, 1.0), .06); w = [i * math.pi / 5 for i in range(11)]
            for a, b in zip(w, w[1:]): viereck("s_metall", *(o(u + .5 * math.cos(t), d, 1.45 + .5 * math.sin(t)) for t, d in ((a, 9.42), (b, 9.42), (b, 9.7), (a, 9.7)))); viereck("s_grau", o(u, 9.56, 1.45), o(u, 9.56, 1.45), *(o(u + .48 * math.cos(t), 9.56, 1.45 + .48 * math.sin(t)) for t in (a, b)))
        # Untersuchungszelt, Liege, Fahrräder, Kisten
        ding("Untersuchungszelt", 21.2, 24.2, 8.2, 10.4); bogen = [(8.2 + 1.1 * (1 - math.cos(t)), 2.15 * math.sin(t) ** .6) for t in (math.pi * i / 10 for i in range(11))]
        for (d0, y0), (d1, y1) in zip(bogen, bogen[1:]): viereck("s_zelt", o(21.2, d0, y0), o(24.2, d0, y0), o(24.2, d1, y1), o(21.2, d1, y1)); [viereck("s_zelt", o(u, d0, 0), o(u, d0, y0), o(u, d1, y1), o(u, d1, 0)) for u in (21.2, 24.2)]
        ding("Liege", -23.0, -21.1, 9.25, 9.95); k(team, -23.0, -21.1, 9.25, 9.95, .66, .76); [k("s_metall", a, a + .06, 9.3, 9.9, 0, .66) for a in (-22.9, -21.25)]
        for u in (-24.4, -25.6):
            ding("Standrad", u - .3, u + .3, 8.7, 9.9); k("s_schwarz", u - .25, u + .25, 8.75, 8.85, 0, .08); k("s_schwarz", u - .25, u + .25, 9.7, 9.8, 0, .08); k("s_grau", u - .06, u + .06, 8.8, 9.75, .08, .5); st("s_metall", (u, 9.55, .4), (u, 9.6, .98)); k("s_schwarz", u - .13, u + .13, 9.45, 9.75, .98, 1.05); st("s_metall", (u, 9.0, .4), (u, 8.9, 1.15)); k("s_schwarz", u - .25, u + .25, 8.87, 8.93, 1.12, 1.18)
        for a in (-23.2, -21.9): ding("Materialkiste", a, a + 1.1, 10.15, 10.7); k("s_schwarz", a, a + 1.1, 10.15, 10.7, .1, .95); k("s_metall", a, a + 1.1, 10.14, 10.71, .62, .66)
        # Kicknetz mit Ball auf dem Ständer
        ding("Kicknetz", 25.6, 27.8, 7.4, 8.8); rahmen = [(25.6, 7.9, 0), (25.6, 7.9, 2.7), (27.8, 7.9, 2.7), (27.8, 7.9, 0)]; [st("s_metall", a, b, .06) for a, b in zip(rahmen, rahmen[1:])]
        for u in (25.6, 27.8): st("s_metall", (u, 7.9, 2.0), (u, 8.8, 0), .05); st("s_metall", (u, 7.9, .04), (u, 8.8, .04), .05)
        for i in range(1, 11): st("s_netz", (25.6 + .2 * i, 7.9, .1), (25.6 + .2 * i, 8.2, 2.65), .015)
        for i in range(1, 13): y = .1 + .2 * i; st("s_netz", (25.6, 7.9 + .3 * y / 2.65, y), (27.8, 7.9 + .3 * y / 2.65, y), .015)
        k("s_orange", 26.65, 26.75, 5.95, 6.05, 0, .05); k("s_kanne", 26.62, 26.78, 5.92, 6.08, .05, .33)
        # Notarzt mit Trage und Wagen für Verletzte
        ding("Trage", -26.6, -24.7, 6.6, 7.2); k("s_orange", -26.6, -24.7, 6.6, 7.2, .5, .6); [k("s_metall", a, a + .05, 6.65, 7.15, 0, .5) for a in (-26.5, -24.85)]
        ding("Krankenwagen fürs Feld", 43.6, 46.6, 5.0, 6.4); k("s_weiss", 43.6, 46.6, 5.0, 6.4, .3, .75); k("s_weiss", 45.6, 46.6, 5.0, 6.4, .75, 1.0); k("s_schwarz", 44.6, 45.2, 5.1, 6.3, .75, 1.25); k("s_orange", 43.7, 44.5, 5.2, 6.2, .75, .85); k("s_weiss", 44.4, 46.2, 5.0, 6.4, 1.95, 2.0)
        for u in (44.4, 46.1): [st("s_metall", (u, d, .75), (u, d, 1.95), .04) for d in (5.05, 6.35)]
        for u in (44.1, 46.0): [k("s_schwarz", u - .25, u + .25, d, d + .2, 0, .5) for d in (5.0, 6.2)]
        # Fernsehen: fahrbare Kamera, Richtmikrofone
        ding("Kamerawagen", -35.4, -32.4, 5.0, 6.6); k("s_schwarz", -35.4, -32.4, 5.0, 6.6, .3, .6); [k("s_grau", u, u + .5, d, d + .2, 0, .5) for u in (-35.2, -33.1) for d in (4.98, 6.42)]
        st("s_metall", (-33.9, 5.8, .6), (-33.9, 5.8, 1.7), .3); k("s_grau", -34.5, -33.3, 5.2, 6.4, 1.7, 1.8); st("s_metall", (-33.9, 5.5, 1.8), (-33.9, 5.5, 2.9), .1); k("s_schwarz", -34.05, -33.75, 5.1, 5.9, 2.9, 3.25); k("s_grau", -34.0, -33.8, 4.8, 5.1, 2.95, 3.2)
        STAB.append((*o(-33.9, 6.1, 1.8), f)); STAB.append((*o(-34.9, 5.4, .6), f))
        for u in (-29.5, 31.0):
            steh(u, 5.2, STAB); w = [i * math.pi / 5 for i in range(11)]
            for a, b in zip(w, w[1:]): viereck("s_netz", o(u, 4.95, 1.3), o(u, 4.95, 1.3), *(o(u + .33 * math.cos(t), 4.78, 1.3 + .33 * math.sin(t)) for t in (a, b)))
        for u in (-41, -39.8, 38.5, 39.6): steh(u, 5.3, STAB)
        # Versuchstafel, Yard-Tafeln auf beiden Seiten; Kette nur gegenüber den Kommentatoren
        d = RAND + .35; b = DOWN["ball"]; st("s_orange", (b, d, 0), (b, d, 1.75), .04); k("s_schwarz", b - .2, b + .2, d - .06, d + .06, 1.75, 2.2); TAFELN.append((b, 1.975, s * (S.FZ + d), .38, .42, .07, "2", 1)); steh(b, d + .35, STAB)
        if s > 0:
            e = DOWN["erster"]
            for u in (e - 10 * YD, e): st("s_orange", (u, d, 0), (u, d, 2.0), .05); k("s_orange", u - .16, u + .16, d - .03, d + .03, 1.7, 2.2); steh(u, d + .35, STAB)
            for i in range(12): x0, x1 = e - 10 * YD * (i + 1) / 12, e - 10 * YD * i / 12; h = lambda x: .04 + .5 * (2 * (e - x) / (10 * YD) - 1) ** 4; st("s_metall", (x0, d, h(x0)), (x1, d, h(x1)), .03)
            ding("Bildschirm der Schiedsrichter", -29.0, -28.0, 6.6, 7.3); k("s_schwarz", -29.0, -28.0, 6.6, 7.3, .1, 1.05); k("s_schwarz", -28.95, -28.05, 6.75, 7.25, 1.05, 1.75); viereck("licht", o(-28.85, 6.74, 1.15), o(-28.15, 6.74, 1.15), o(-28.15, 6.74, 1.65), o(-28.85, 6.74, 1.65))
        for y in range(-50, 51, 10):
            u = y * YD; k("s_orange", u - .3, u + .3, d + .45, d + .85, 0, .06); viereck("s_orange", o(u - .3, d + .45, .06), o(u + .3, d + .45, .06), o(u + .22, d + .65, .85), o(u - .22, d + .65, .85)); viereck("s_orange", o(u - .3, d + .85, .06), o(u + .3, d + .85, .06), o(u + .22, d + .65, .85), o(u - .22, d + .65, .85)); TAFELN.append((u, .45, s * (S.FZ + d + .65), .44, .44, .14, "G" if abs(y) == 50 else str(50 - abs(y)), 0))
        # Menschen: Trainer vor der gelben Linie, Spieler dahinter, Betreuer am Zelt und an den Tischen
        for i in range(9): steh(-16 + 4 * i + wuerfel.uniform(-1, 1), wuerfel.uniform(RAND + 1.1, TRAINER - .3), STAB, wuerfel.uniform(-.5, .5))
        for i in range(29): steh(-17 + 34 * i / 28 + wuerfel.uniform(-.3, .3), wuerfel.uniform(TRAINER + .4, 6.9), STEHENDE[nr], wuerfel.uniform(-.4, .4))
        for u, e in ((-7.7, 8.1), (1.3, 8.1), (12.6, 8.0), (3.6, 8.0), (20.4, 9.0), (-20.4, 9.6), (-24.0, 6.9), (-27.0, 6.9), (24.9, 6.2)): steh(u, e, STAB, wuerfel.uniform(-1, 1))
        STEHENDE[nr].append((*o(27.2, 5.4, 0), f + math.pi))
    # Pylonen: an Tor- und Endlinie je Seite, dazu an den Endlinien in der Flucht der inneren Markierungen
    m = S.FZ - 70.75 * F
    for x in (-1, 1):
        for u, z in [(x * a, y) for a in (50 * YD + .1, S.FX + .1) for y in (-S.FZ - .1, S.FZ + .1)] + [(x * (S.FX + RAND + .1), y) for y in (-m, m)]: q("s_orange", lambda a, b, y: (u + a, y, z + b), -.05, .05, -.05, .05, 0, .457)


def luft(S, u):
    """Platz von der Seitenlinie bis zur Brüstung an der Stelle u."""
    r = S.RADIEN[0]; return min(math.hypot(u, 0) and S.B - r + math.sqrt(r * r - u * u), S.B) - S.FZ if u else S.B - S.FZ


def daten(S): return dict(sitzend=[S.pack(a) for a in SITZENDE], stehend=[S.pack(a) for a in STEHENDE], stab=S.pack(STAB), tafeln=[[round(v, 3) if isinstance(v, float) else v for v in t] for t in TAFELN], trainer=TRAINER, aussen=AUSSEN, knick=KNICK, hinten=round(BANK + 1.5, 2))


def pruefen(S, ok):
    b = [q for q in DINGE if q[0] == "Bank"]; r = [ok(min(q[4] for q in b) >= 30 * F + 4 * .0254 - 1e-9 and max(abs(v) for q in b for v in q[2:4]) <= BEREICH, f"Mannschaftsbänke: je Seite {len(b) // 2} mit {BAENKE[0] * BAENKE[3]} Plätzen, {min(q[4] for q in b):.2f} m hinter der Seitenlinie (nötig 9,25), höchstens {max(abs(v) for q in b for v in q[2:4]):.1f} m neben der Mittellinie (erlaubt {BEREICH:.1f})")]
    gang = min(luft(S, v) - q[5] for q in b for v in q[2:4]); r.append(ok(gang >= 1.1, f"hinter den Bänken bleiben mindestens {gang:.2f} m bis zur Brüstung"))
    eng = min((luft(S, v) - q[5], q[0]) for q in DINGE for v in q[2:4]); vorn = min((q[4] - (TRAINER if max(abs(q[2]), abs(q[3])) <= KNICK else AUSSEN), q[0]) for q in DINGE); r.append(ok(eng[0] > .1 and vorn[0] > .3, f"alle {len(DINGE)} Geräte stehen hinter der gelben Linie (mindestens {vorn[0]:.2f} m, {vorn[1]}) und vor der Brüstung (mindestens {eng[0]:.2f} m, {eng[1]})"))
    paare = [(a, c) for i, a in enumerate(DINGE) for c in DINGE[i + 1:] if a[1] == c[1] and a[2] < c[3] and c[2] < a[3] and a[4] < c[5] and c[4] < a[5]]; r.append(ok(not paare, f"kein Gerät steht in einem anderen{'' if not paare else ': ' + str(paare[:3])}")); return all(r)
