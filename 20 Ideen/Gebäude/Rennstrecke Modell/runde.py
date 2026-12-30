"""Berechnet die Mitfahrt: Ideallinie, Tempo, Gas und Bremse für jeden Wagen.

Wird von rennstrecke.py benutzt. Das Tempo folgt aus Haftung, Abtrieb, Luftwiderstand,
Motorleistung und Überhöhung. Vereinfacht: kein Reifenverschleiß, kein Verkehr, keine Schaltpausen.
"""
import math

G = 9.81
# Masse kg mit Fahrer; Leistung am Rad kW; Haftung; Luftkräfte = Beiwert * v² (N, v in m/s)
# Je Strecke eigene Abstimmung: Oval, Infield. Die Beiwerte sind an echten Runden geeicht.
WAGEN = {
    "NASCAR": dict(masse=1610, gaenge=(24, 37, 50, 64, 99), auge=1.15,
                   Oval=dict(kw=455, haftung=.93, abtrieb=1.55, luft=.62, bremse=.80),
                   Infield=dict(kw=455, haftung=1.27, abtrieb=1.75, luft=.62, bremse=.80)),
    "IndyCar": dict(masse=815, gaenge=(27, 40, 53, 66, 80, 120), auge=.95,
                    Oval=dict(kw=400, haftung=1.62, abtrieb=1.55, luft=.405, bremse=.85),
                    Infield=dict(kw=450, haftung=1.62, abtrieb=2.75, luft=.62, bremse=.85)),
    # Mindestgewicht 1030 kg und 500 kW nach Reglement, dazu Fahrer und etwas Kraftstoff; Beiwerte geschätzt
    "Ford GT41": dict(masse=1130, gaenge=(24, 34, 45, 57, 70, 84, 120), auge=.90,
                     Oval=dict(kw=490, haftung=1.42, abtrieb=2.45, luft=.62, bremse=.85),
                     Infield=dict(kw=490, haftung=1.50, abtrieb=2.60, luft=.66, bremse=.85)),
}


def _hyper(haftung, abtrieb, luft):
    """Hypercar nach Reglement wie oben; kleine Unterschiede zwischen den Wagen sind gewählt."""
    return dict(masse=1130, gaenge=(24, 34, 45, 57, 70, 84, 120), auge=.90,
                Oval=dict(kw=490, haftung=1.42, abtrieb=2.45, luft=.62, bremse=.85),
                Infield=dict(kw=490, haftung=haftung, abtrieb=abtrieb, luft=luft, bremse=.85))


def _gt3(masse, kw, haftung, abtrieb, luft):
    """GT3: Masse mit Fahrer und Kraftstoff (Wagen + 110 kg); Beiwerte so geeicht, dass der Abstand zum Hypercar
    etwa dem aus Daytona entspricht (Qualifikation 2026: 1:34,0 gegen 1:45,1)."""
    return dict(masse=masse, gaenge=(24, 35, 46, 58, 70, 110), auge=1.05,
                Oval=dict(kw=kw, haftung=1.24, abtrieb=1.55, luft=luft, bremse=.82),
                Infield=dict(kw=kw, haftung=haftung, abtrieb=abtrieb, luft=luft, bremse=.82))


def _lmp2(haftung):
    """LMP2: 950 kg und 400 kW (536 PS) nach dem Reglement seit 2021, sechs Gänge; Beiwerte geschätzt."""
    return dict(masse=1050, gaenge=(27, 39, 51, 63, 75, 110), auge=.88,
                Oval=dict(kw=392, haftung=1.40, abtrieb=2.20, luft=.60, bremse=.84),
                Infield=dict(kw=392, haftung=haftung, abtrieb=2.25, luft=.64, bremse=.84))


WAGEN.update({
    "Aston Martin Valkyrie": _hyper(1.50, 2.60, .66),
    "Peugeot 9X8": _hyper(1.495, 2.58, .655),
    "Oreca 07 LMP2": _lmp2(1.45),
    "Oreca 07 Nr. 37": _lmp2(1.452),
    "Oreca 07 Nr. 22": _lmp2(1.448),
    "Corvette Z06 GT3.R": _gt3(1375, 372, 1.362, 1.75, .66),
    "Porsche 963": _hyper(1.50, 2.62, .665),
    "Cadillac V-Series.R": _hyper(1.505, 2.58, .665),
    "BMW M Hybrid V8": _hyper(1.495, 2.62, .66),
    "Ferrari 499P": _hyper(1.51, 2.56, .655),
    "BMW M4 GT3": _gt3(1375, 372, 1.36, 1.75, .66),
    "Toyota GR GT3": _gt3(1410, 380, 1.365, 1.75, .65),
    "Mercedes-AMG GT3": _gt3(1395, 372, 1.37, 1.79, .67),
    "Porsche 911 GT3 R": _gt3(1360, 366, 1.36, 1.75, .66),
    "Ford Mustang GT3": _gt3(1410, 382, 1.36, 1.75, .66),
    "Audi R8 LMS GT3": _gt3(1345, 362, 1.36, 1.73, .66),
    "Aston Martin Vantage GT3": _gt3(1375, 373, 1.36, 1.75, .66),
})


def ideallinie(p, n, lo, hi, runden=6000):
    """Kleinste Krümmung innerhalb der Fahrbahn; p Mittellinie, n Normalen nach links."""
    N = len(p); d = [0.0] * N
    stufe = 16
    while stufe >= 1:                      # grob nach fein
        idx = list(range(0, N - stufe // 2, stufe)); M = len(idx)
        P = [p[i] for i in idx]; Q = [n[i] for i in idx]; e = [d[i] for i in idx]
        L = [lo[i] for i in idx]; H = [hi[i] for i in idx]
        X = [P[i][0] + Q[i][0] * e[i] for i in range(M)]; Y = [P[i][1] + Q[i][1] * e[i] for i in range(M)]
        for _ in range(max(150, runden // M) if stufe > 1 else 250):
            for i in range(M):
                a, b, c, f = i - 2, i - 1, (i + 1) % M, (i + 2) % M
                # Minimum der Summe der quadrierten zweiten Differenzen
                zx = (4 * (X[b] + X[c]) - X[a] - X[f]) / 6; zy = (4 * (Y[b] + Y[c]) - Y[a] - Y[f]) / 6
                z = (zx - P[i][0]) * Q[i][0] + (zy - P[i][1]) * Q[i][1]
                z = e[i] + 1.5 * (z - e[i]); z = min(max(z, L[i]), H[i])
                e[i] = z; X[i] = P[i][0] + Q[i][0] * z; Y[i] = P[i][1] + Q[i][1] * z
        for k in range(N):                 # auf das feine Raster übertragen
            j = min(k // stufe, M - 1); a = idx[j]; b = idx[(j + 1) % M]; w = (b - a) if b > a else N - a
            t = (k - a) / w; d[k] = min(max(e[j] * (1 - t) + e[(j + 1) % M] * t, lo[k]), hi[k])
        stufe //= 2
    return d


def kruemmung(x, y):
    N = len(x); k = []
    for i in range(N):
        a, c = i - 1, (i + 1) % N
        ux, uy, vx, vy = x[i] - x[a], y[i] - y[a], x[c] - x[i], y[c] - y[i]
        k.append(2 * (ux * vy - uy * vx) / (math.hypot(ux, uy) * math.hypot(vx, vy) * math.hypot(ux + vx, uy + vy)))
    for _ in range(3): k = [(k[i - 1] + 2 * k[i] + k[(i + 1) % N]) / 4 for i in range(N)]
    return k


def fahrt(w, v, strecke):
    """Tempo über eine Runde: aus dem Stand und fliegend."""
    c = w[strecke]; m, mu, ab, lu = w["masse"], c["haftung"], c["abtrieb"], c["luft"]
    ds, kr, bank = v["ds"], v["k"], v["bank"]; N = len(ds)

    def seite(i, u):
        """Nötige Seitenkraft und Haftgrenze in N."""
        q = u * u * kr[i]; s, co = math.sin(bank[i]), math.cos(bank[i])
        return abs(m * (q * co - G * s)), mu * max(0, m * (G * co + q * s) + ab * u * u)

    def grenze(i):
        u = 8.0
        while u < 112 and seite(i, u)[0] <= seite(i, u)[1]: u += .25
        return u

    def rest(i, u):
        a, b = seite(i, u); return b * math.sqrt(max(0, 1 - (a / b) ** 2)) if b else 0

    def gas(i, u):
        zug = min(c["kw"] * 1000 / max(u, 5), .62 * rest(i, u))
        return (zug - lu * u * u - .015 * m * G) / m

    def brems(i, u): return (c["bremse"] * rest(i, u) + lu * u * u) / m

    top = [grenze(i) for i in range(N)]
    f = top[:]
    for i in range(2 * N, 0, -1):          # rückwärts: Bremspunkte
        j, k = (i - 1) % N, i % N
        f[j] = min(f[j], math.sqrt(f[k] ** 2 + 2 * brems(j, min(f[k], top[j])) * ds[j]))
    ziel = f[:]
    for i in range(3 * N):                 # vorwärts: Beschleunigung
        j, k = i % N, (i + 1) % N
        f[k] = min(ziel[k], math.sqrt(max(1, f[j] ** 2 + 2 * gas(j, f[j]) * ds[j])))
    start = [0.0]
    for j in range(N - 1): start.append(min(f[j + 1], math.sqrt(max(.01, start[j] ** 2 + 2 * gas(j, start[j]) * ds[j]))))

    def aus(u, letzt):
        t, pedal = [0.0], []
        for j in range(N):
            n = u[j + 1] if j + 1 < N else letzt
            t.append(t[-1] + 2 * ds[j] / max(.2, u[j] + n))
            a = (n * n - u[j] ** 2) / (2 * ds[j]); roll = -(lu * u[j] ** 2 / m + .15); voll = c["kw"] * 1000 / max(u[j], 5) / m
            pedal.append(min(1, (a - roll) / max(.5, min(voll, gas(j, u[j]) - roll))) if a >= roll else max(-1, (a - roll) / max(4, brems(j, u[j]))))
        pedal = [(pedal[i - 1] + 2 * pedal[i] + pedal[(i + 1) % N]) / 4 for i in range(N)]
        return dict(v=[round(q, 2) for q in u], t=[round(q, 3) for q in t], p=[round(q, 2) for q in pedal])
    return dict(start=aus(start, f[0]), flug=aus(f, f[0]))


def berechne(R):
    """R ist das Modul rennstrecke. Liefert alles für die Ansicht."""
    oval_n = lambda w: (-math.sin(w), math.cos(w))
    wege = {}
    # Oval
    S = R.linie(0, R.OVAL_LAENGE, 5)[:-1]
    p = [R.oval(s) for s in S]
    wege["Oval"] = ([q[:2] for q in p], [oval_n(q[2]) for q in p], [-(R.innen(s) - 1.8) for s in S], [R.innen(s) - 1.6 for s in S])
    # Infield: Zielgerade bis Abzweig, Infield-Abschnitt, T3 und T4
    a = [(q[:2], 'o') for q in (R.oval(s) for s in R.linie(0, R.INFIELD_AB, 1)[:-1])]
    b = [(q, 'i') for q in R.INF[:-1]]
    c = [(q[:2], 'o') for q in (R.oval(s) for s in R.linie(R.S_ZURUECK, R.OVAL_LAENGE, 1)[:-1])]
    roh = a + b + c; pts = [q[0] for q in roh]
    kum = [0.0]
    for i in range(len(pts)): kum.append(kum[-1] + math.dist(pts[i], pts[(i + 1) % len(pts)]))
    N = round(kum[-1] / 3); P, ART, j = [], [], 0
    for i in range(N):
        s = i * kum[-1] / N
        while kum[j + 1] <= s: j += 1
        f = (s - kum[j]) / (kum[j + 1] - kum[j]); q, z = pts[j], pts[(j + 1) % len(pts)]
        P.append((q[0] + (z[0] - q[0]) * f, q[1] + (z[1] - q[1]) * f)); ART.append(roh[j][1])
    nor = []
    for i in range(N):
        u, z = P[i - 1], P[(i + 1) % N]; l = math.dist(u, z); nor.append((-(z[1] - u[1]) / l, (z[0] - u[0]) / l))
    weit = [R.B2 - 2.2 if x == 'o' else R.INFIELD_BREITE / 2 - 1.1 for x in ART]
    eng = [min(weit[(i + k) % N] + max(0, abs(k) - 2) * .15 for k in range(-20, 21)) for i in range(N)]
    wege["Infield"] = (P, nor, [-e for e in eng], eng)
    aus = {}
    for name, (p, n, lo, hi) in wege.items():
        d = ideallinie(p, n, lo, hi)
        x = [q[0] + m[0] * e for q, m, e in zip(p, n, d)]; y = [q[1] + m[1] * e for q, m, e in zip(p, n, d)]
        M = len(x); z = [R.hoehe(x[i], y[i]) + .06 for i in range(M)]
        ho = lambda i, k: R.hoehe(x[i] + n[i][0] * k, y[i] + n[i][1] * k)
        bank = [math.atan((ho(i, -1.5) - ho(i, 1.5)) / 3) for i in range(M)]
        for _ in range(4):
            bank = [(bank[i - 1] + 2 * bank[i] + bank[(i + 1) % M]) / 4 for i in range(M)]
            z = [(z[i - 1] + 2 * z[i] + z[(i + 1) % M]) / 4 for i in range(M)]
        v = dict(ds=[math.dist((x[i], y[i]), (x[(i + 1) % M], y[(i + 1) % M])) for i in range(M)], k=kruemmung(x, y), bank=bank)
        aus[name] = dict(oval=name == "Oval", m=sum(math.dist(p[i], p[(i + 1) % M]) for i in range(M)) / M,      # Schritt der Mittellinie in m
                         x=[round(q, 2) for q in x], y=[round(q, 2) for q in y], z=[round(q, 3) for q in z], b=[round(q, 4) for q in bank],
                         d=[round(q, 2) for q in d], g=[round(q, 2) for q in hi],      # Abstand der Ideallinie von der Mittellinie, innen positiv
                         wagen={w: fahrt(c, v, name) for w, c in WAGEN.items()}, _k=v["k"], _d=d)
    return aus


def bericht(aus):
    for s, a in aus.items():
        for w, f in a["wagen"].items():
            v, t = f["flug"]["v"], f["flug"]["t"][-1]
            print(f"{s:8} {w:24} Runde {t:6.2f} s, Schnitt {sum(math.dist((a['x'][i-1],a['y'][i-1]),(a['x'][i],a['y'][i])) for i in range(len(v)))/t*3.6:4.0f} km/h, "
                  f"schnellste {max(v)*3.6:4.0f}, langsamste {min(v)*3.6:4.0f} km/h; aus dem Stand {f['start']['t'][-1]:6.2f} s")
