"""Rundes Dach: eine flache Kuppel aus Stahl, die auf dem erhöhten Rand der Fassade aufliegt und über dem Spielfeld ein rundes Auge offen lässt."""
import math

PI = math.pi
# ---------------------------------------------------------------- MASSE
ERHOEHT = 4.0                       # so weit liegt der Rand über der Oberkante der Tribünen
AUGE = 63.5                         # Radius der runden Öffnung: das Feld mit den Endzonen und dem weißen Rand bleibt frei
STICH = 20.0                        # so viel höher als der Rand liegt die Kante der Öffnung
RIPPEN = 72                         # eine Rippe je Binderachse; jede zweite ist ein Fachwerkträger
RINGE = 8                           # Ringe zwischen Rand und Öffnung; mit den Rippen ergeben sie Kassetten
FARBEN = dict(dachhaut=(.86, .87, .85), dachglas=(.62, .78, .84), dachrippe=(.80, .79, .75), dachring=(.93, .90, .82), dachlinie=(1, .87, .66))


def form(R):
    """Radius der Kugel, von der die Kuppel ein Stück ist."""
    a, b = R + 1, 1e4
    for _ in range(80): m = (a + b) / 2; a, b = (m, b) if math.sqrt(m * m - AUGE ** 2) - math.sqrt(m * m - R * R) > STICH else (a, m)
    return a


def bauen(S, R, rand):
    global K, RAND, AUSSEN, hoehe, tiefe
    viereck, stab = S.viereck, S.stab; RAND, AUSSEN = rand, R; K = form(R); hoehe = lambda r: rand + .9 + math.sqrt(K * K - r * r) - math.sqrt(K * K - R * R); tiefe = lambda r: .7 + 1.9 * math.sin(PI * min(1, max(0, (R - r) / (R - AUGE) * .85))) ** .8
    pol = lambda t, r, y: (r * math.cos(t), y, r * math.sin(t)); w = [2 * PI * (k + .5) / RIPPEN for k in range(RIPPEN + 1)]; rr = [AUGE + .6 + (R - AUGE - .6) * i / RINGE for i in range(RINGE + 1)]
    for k in range(RIPPEN):
        a, b = w[k], w[k + 1]; m = (a + b) / 2
        for i, (r0, r1) in enumerate(zip(rr, rr[1:])):
            for p, q in ((a, m), (m, b)): viereck("dachglas" if i == 0 else "dachhaut", pol(p, r0, hoehe(r0) + .25), pol(q, r0, hoehe(r0) + .25), pol(q, r1, hoehe(r1) + .25), pol(p, r1, hoehe(r1) + .25))
            h0, h1 = hoehe(r0), hoehe(r1); stab("dachrippe", pol(a, r0, h0), pol(a, r1, h1), .45, .5)
            if k % 2 == 0:                              # Fachwerkträger: Untergurt und Streben
                u0, u1 = h0 - tiefe(r0), h1 - tiefe(r1); stab("dachrippe", pol(a, r0, u0), pol(a, r1, u1), .4, .4); rm = (r0 + r1) / 2; stab("dachrippe", pol(a, r0, u0), pol(a, rm, hoehe(rm) - .2), .2, .2); stab("dachrippe", pol(a, rm, hoehe(rm) - .2), pol(a, r1, u1), .2, .2)
            if i: stab("dachrippe", pol(a, r0, h0 - .1), pol(b, r0, h0 - .1), .35, .6)
        # Druckring um die Öffnung, mit einer warmen Lichtlinie an der Unterkante
        h = hoehe(AUGE); q = ((AUGE, h - 1.9), (AUGE, h + .7), (AUGE + 1.3, h + .7), (AUGE + 1.3, h - 1.9))
        for p, z in ((a, m), (m, b)):
            for (r0, y0), (r1, y1) in zip(q, q[1:] + q[:1]): viereck("dachring", pol(p, r0, y0), pol(z, r0, y0), pol(z, r1, y1), pol(p, r1, y1))
            for y0, y1 in ((h - 1.6, h - 1.3),): viereck("dachlinie", pol(p, AUGE - .04, y0), pol(z, AUGE - .04, y0), pol(z, AUGE - .04, y1), pol(p, AUGE - .04, y1))
            # Randring auf der Fassade: Auflager, Gesims und Rinne
            e = ((R - 1.2, rand), (R + .35, rand), (R + .35, rand + .3), (R + 1.0, rand + .55), (R + 1.0, rand + 1.0), (R + .3, rand + 1.2), (R - 1.2, rand + 1.2), (R - 1.2, rand))
            for (r0, y0), (r1, y1) in zip(e, e[1:]): viereck("dachring", pol(p, r0, y0), pol(z, r0, y0), pol(z, r1, y1), pol(p, r1, y1))
        for r, unten, d in ((S.KREIS + .7, S.TOP - .2, .35), (128.1, S.TOP - .3, .5)): stab("dachrippe", pol(a, r, unten), pol(a, r, hoehe(r) - (tiefe(r) if k % 2 == 0 else .2)), d, d)


unterkante = lambda r: hoehe(r) - tiefe(r) - .2


def zahlen(S, plaetze):
    drin = sum(math.hypot(p[0], p[2]) >= AUGE for p in plaetze); n = 200; dr = (AUSSEN - AUGE) / n
    return dict(auge=2 * AUGE, rand=RAND, oben=hoehe(AUGE) + .7, spann=2 * AUSSEN, stich=STICH, erhoeht=ERHOEHT, gedeckt=drin / len(plaetze), flaeche=sum(2 * PI * r * math.hypot(dr, hoehe(r) - hoehe(r + dr)) for r in (AUGE + i * dr for i in range(n))), breite=AUSSEN - AUGE)


def pruefen(S, ok, z):
    d = z["dach"]; e = math.hypot(S.FX, S.FZ); v = math.hypot(S.FX + 6 * S.FUSS, S.FZ + 6 * S.FUSS); r = [ok(AUGE >= v, f"Dachöffnung {2 * AUGE:.0f} m rund: Feldecken liegen {AUGE - e:.1f} m, die Ecken des weißen Rands {AUGE - v:.1f} m innerhalb")]
    hoch = max(q[1] for f, (p, _) in S.TEILE.items() if not f.startswith("dach") for q in p if math.hypot(q[0], q[2]) < S.KREIS + .5); kopf = min(unterkante(q / 2) for q in range(int(2 * AUGE) + 3, int(2 * S.KREIS) + 2)); r.append(ok(kopf - S.TOP >= 4, f"Dach beginnt {RAND - S.TOP:.1f} m über der Oberkante der Tribünen; tiefste Stelle über den Rängen {kopf - S.TOP:.1f} m darüber"))
    r.append(ok(d["gedeckt"] > .5, f"{100 * d['gedeckt']:.0f}% der Plätze liegen unter dem Dach; {d['flaeche']:.0f} m² Fläche, Öffnung {d['oben'] - S.GELAENDE:.1f} m über dem Gelände"))
    # freie Sicht: vom Auge jedes Platzes zur Oberkante des gegenüberliegenden Rands bleibt die Linie unter dem Dach
    frei = 99
    for i, p in enumerate(S.alle_plaetze()):
        if i % 37: continue
        a = (p[0], p[1] + 1.75, p[2]); t = math.atan2(-a[2], -a[0]); b = (S.KREIS * math.cos(t), S.TOP, S.KREIS * math.sin(t))
        for j in range(21): q = [a[m] + (b[m] - a[m]) * j / 20 for m in range(3)]; s = math.hypot(q[0], q[2]); frei = min(frei, unterkante(s) - q[1] if s >= AUGE else 99)
    r.append(ok(frei > 0, f"auch im Stehen (Auge 1,75 m) bleibt der Blick bis zum Rand gegenüber frei, mindestens {frei:.1f} m Luft unter dem Dach")); return all(r)
