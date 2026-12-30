#!/usr/bin/env python3
"""Straßen- und Haltestellenregister der Lundharde: Abfrage und Prüfung (Arbeitswerkzeug, kein Kanon).

  adresse X Y        Straße und nächste Nummern an einem Punkt der Karte
  nummer NAME N      wo Nummer N an der Straße NAME steht
  strasse NAME       Nummernbereich und Länge
  suche TEIL         Straßen, Gebäude und Haltestellen, die TEIL enthalten
  weg "ADR" "ADR"    Fußweg über die Straßen (4,8 km/h), Beispiel: weg "Lange Straße 12" "Bahnhofsgasse 25"
  pruefen            doppelte Adressen, Lücken, falsche Straßenseite, Überschneidungen auf der Karte
  schreiben          Strassenregister_Lundharde.md neu erzeugen
"""
import heapq, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(H, "Strassenregister.json"), encoding="utf-8")); HS = json.load(open(os.path.join(H, "Haltestellen.json"), encoding="utf-8"))
HN, ST = R["hausnummern"], R["strassen"]
def lot(q, zug):
    best = (1e18, None, 0)
    for (ax, ay), (bx, by) in zip(zug, zug[1:]):
        vx, vy = bx-ax, by-ay; L = vx*vx+vy*vy; t = max(0, min(1, ((q[0]-ax)*vx+(q[1]-ay)*vy)/L)) if L else 0
        p = (ax+vx*t, ay+vy*t); e = math.dist(p, q)
        if e < best[0]: best = (e, p, vx*(q[1]-ay)-vy*(q[0]-ax))
    return best
ab = lambda q, n: min(lot(q, z)[0] for z in ST[n]["verlauf"])
lg = lambda z: sum(math.dist(a, b) for a, b in zip(z, z[1:]))
def finde(a):
    for x, y, n, s in HN:
        if a.lower() in (f"{s} {n}".lower(), f"{s.split(' (')[0]} {n}".lower()): return (x, y), s
    sys.exit("Adresse nicht im Register: "+a)
def weg(a, b):
    # Netz: alle Straßenpunkte auf 5 m verdichtet, nahe Punkte verschiedener Züge verbunden
    P, E = [], {}
    def kante(i, j): e = math.dist(P[i], P[j]); E.setdefault(i, []).append((j, e)); E.setdefault(j, []).append((i, e))
    for s in ST.values():
        for z in s["verlauf"]:
            vor = None
            for p, q in zip(z, z[1:]):
                n = max(1, int(math.dist(p, q)//5))
                for k in range(n+1): P.append((p[0]+(q[0]-p[0])*k/n, p[1]+(q[1]-p[1])*k/n)); vor is not None and kante(vor, len(P)-1); vor = len(P)-1
    G = {}
    for i, p in enumerate(P): G.setdefault((int(p[0]//6), int(p[1]//6)), []).append(i)
    for i, p in enumerate(P):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in G.get((int(p[0]//6)+dx, int(p[1]//6)+dy), []):
                    if j > i and math.dist(p, P[j]) < 6: kante(i, j)
    n = lambda q: min(range(len(P)), key=lambda i: math.dist(P[i], q)); s, z = n(a), n(b); D = {s: 0}; Q = [(0, s)]
    while Q:
        d, i = heapq.heappop(Q)
        if i == z: return d+math.dist(a, P[s])+math.dist(b, P[z])
        for j, e in E.get(i, []):
            if d+e < D.get(j, 1e18): D[j] = d+e; heapq.heappush(Q, (d+e, j))
def pruefen():
    f = []; seen = {}
    for x, y, n, s in HN:
        if (s, n) in seen: f.append(f"doppelt: {s} {n}")
        seen[(s, n)] = (x, y)
        if ab((x, y), s) > 45: f.append(f"{s} {n} liegt {ab((x, y), s):.0f} m von der Straße")
        if min(ST, key=lambda k: ab((x, y), k)) != s and ab((x, y), s) > 30: f.append(f"{s} {n} liegt näher an einer anderen Straße")
    for s in ST:
        for rest in (0, 1):
            z = sorted(int(n) for _, _, n, k in HN if k == s and int(n) % 2 == rest); l = [m for m in range(z[0], z[-1], 2) if m not in z]
            if len(l) > 12: f.append(f"{s}: Lücke bei {l[0]}–{l[-1]}")
    svg = open(os.path.join(H, "..", "Plaene", "Gesamtkarte_Langby.svg"), encoding="utf-8").read()
    def pol(m): return [tuple(map(float, p.split(","))) for p in re.findall(r"-?[\d.]+,-?[\d.]+", m)]
    hs = [(k, pol(d)) for k, d in re.findall(r'<!-- ([^>]*?(?:haus|Gebäude|Nebengebäude|K-07 Schifferkirche)[^>]*?) --><path d="([^"]+)"', svg)]
    def tr(p, q):
        for r in (p, q):
            for a, b in zip(r, r[1:]+r[:1]):
                n = (a[1]-b[1], b[0]-a[0]); x = [v[0]*n[0]+v[1]*n[1] for v in p]; y = [v[0]*n[0]+v[1]*n[1] for v in q]; t = .15*math.hypot(*n)
                if max(x) <= min(y)+t or max(y) <= min(x)+t: return True
        return False
    G = {}
    for i, (k, p) in enumerate(hs): c = (sum(x for x, _ in p)/len(p), sum(y for _, y in p)/len(p)); G.setdefault((int(c[0]//40), int(c[1]//40)), []).append(i)
    for (a, b), l in G.items():
        um = [j for dx in (-1, 0, 1) for dy in (-1, 0, 1) for j in G.get((a+dx, b+dy), [])]
        for i in l:
            for j in um:
                if j > i and not tr(hs[i][1], hs[j][1]): f.append(f"Überschneidung: {hs[i][0]} / {hs[j][0]}")
    bahn = [pol(d) for k, d in re.findall(r'<!-- (Bahnstrecke|Gleis \d)[^>]*--><path d="([^"]+)"', svg)]; fluss = [pol(d) for d in re.findall(r'<!-- Fluss Bardau[^>]*--><path d="([^"]+)"', svg)]
    for k, p in hs:
        for q in p:
            if min(lot(q, z)[0] for z in bahn) < 3.5: f.append(f"auf dem Gleis: {k}"); break
            if min(lot(q, z)[0] for z in fluss) < 14: f.append(f"in der Bardau: {k}"); break
            for s in ST:
                if ab(q, s) < (3.2 if s == "Lange Straße" else 1.9): f.append(f"auf der Straße {s}: {k}"); break
    print(len(HN), "Nummern,", len(ST), "Straßen,", len(hs), "Gebäude geprüft,", len(f), "Befunde"); print("\n".join(f[:40]))
def schreiben():
    o = ["---", "dokumentart: arbeit", "---", "# Straßenregister der Lundharde", "", f"Stand {R['stand']}, erzeugt aus der Gesamtkarte (`strassenregister.py schreiben`), nicht von Hand ändern. Maßgeblich ist die Karte.", "",
         "**Zählung:** rechts gerade, links ungerade, vom Ortskern nach außen. An den Gassen beginnt der Nordast an der Langen Straße mit 1 und 2, der Südast zählt von dort weiter. Die Lange Straße zählt ab der 9. Gasse nach Westen, dann von dort nach Osten weiter.", "", "## Langby", "", "### Straßen", "", "| Straße | Art | Länge | Nummern | Häuser |", "|---|---|---|---|---|"]
    for s, v in ST.items():
        n = [int(n) for _, _, n, k in HN if k == s]; o.append(f"| {s} | {v['art']} | {sum(map(lg, v['verlauf'])):.0f} m | 1–{max(n)} | {len(n)} |")
    o += ["", "### Öffentliche Gebäude, Läden, Betriebe", "", "| Gebäude | Nr. im Gebäudeführer | Adresse | Lage (m) |", "|---|---|---|---|"]+[f"| {e['name']} | {e['nummer'] or '–'} | {e['adresse']} | {e['x']} / {e['y']} |" for e in R["oeffentlich"]]
    o += ["", "### Haltestellen", "", "| Haltestelle | Lage | Linien | Umstieg |", "|---|---|---|---|"]+[f"| {h['name']} | {h['lage']} | {', '.join(h['linien'])} | {', '.join(h['umstieg']) or '–'} |" for h in HS["haltestellen"]]
    o += ["", "**Linienweg:** "+" – ".join(HS["linienwege"]["Regiobus nach Langby"])]
    open(os.path.join(H, "..", "Arbeitsdokumente", "Strassenregister_Lundharde.md"), "w", encoding="utf-8").write("\n".join(o)+"\n"); print("geschrieben")
a = sys.argv[1:] or ["hilfe"]
if a[0] == "adresse":
    q = (float(a[1]), float(a[2])); print(*[f"{n}: {e:.0f} m" for e, n in sorted((ab(q, n), n) for n in ST)[:3]], sep="\n"); print("nächste:", ", ".join(f"{s} {n} ({e:.0f} m)" for e, s, n in sorted((math.dist(q, h[:2]), h[3], h[2]) for h in HN)[:5]))
elif a[0] == "nummer": print(finde(f"{a[1]} {a[2]}")[0])
elif a[0] == "strasse": n = [int(h[2]) for h in HN if h[3] == a[1]]; print(a[1], f"{sum(map(lg, ST[a[1]]['verlauf'])):.0f} m, Nr. {min(n)}–{max(n)}, {len(n)} Häuser")
elif a[0] == "suche": t = a[1].lower(); print(*[s for s in ST if t in s.lower()], *[f"{e['name']}: {e['adresse']}" for e in R["oeffentlich"] if t in e["name"].lower()], *["Haltestelle "+h["name"] for h in HS["haltestellen"] if t in h["name"].lower()], sep="\n")
elif a[0] == "weg": (p, _), (q, _) = finde(a[1]), finde(a[2]); l = weg(p, q); print(f"{l:.0f} m, {l/80:.0f} min zu Fuß" if l else "keine Verbindung")
elif a[0] == "pruefen": pruefen()
elif a[0] == "schreiben": schreiben()
else: print(__doc__)
