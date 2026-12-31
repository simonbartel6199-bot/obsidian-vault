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
import glob, heapq, json, math, os, re, sys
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
    for zz in [s["verlauf"] for s in ST.values()]+[R.get("wege", [])]:
        for z in zz:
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
    # Straßenstücke im 60-m-Raster: nur Nachbarn vergleichen
    N = {}
    for s, v in ST.items():
        for z in v["verlauf"]:
            for p, q in zip(z, z[1:]):
                k = max(1, int(math.dist(p, q)//30))
                for i in range(k+1): N.setdefault((int((p[0]+(q[0]-p[0])*i/k)//60), int((p[1]+(q[1]-p[1])*i/k)//60)), set()).add((s, tuple(p), tuple(q), z[0] == z[-1]))
    def nah(q, platz=True):
        e = {}
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for s, a, b, ring in N.get((int(q[0]//60)+dx, int(q[1]//60)+dy), ()):
                    if platz or not ring: e[s] = min(e.get(s, 1e9), lot(q, (a, b))[0])
        return e
    for x, y, n, s in HN:
        if (s, n) in seen: f.append(f"doppelt: {s} {n}")
        seen[(s, n)] = (x, y); e = nah((x, y)); d = e.get(s) or ab((x, y), s)
        if d > 60: f.append(f"{s} {n} liegt {d:.0f} m von der Straße")
        if e and min(e, key=e.get) != s and d > (52 if ST[s]["art"].startswith("Gracht") else 30) and s != "Am Markt": f.append(f"{s} {n} liegt näher an einer anderen Straße")
    for s in ST:
        for rest in (0, 1):
            z = sorted(int(n) for _, _, n, k in HN if k == s and int(n) % 2 == rest)
            if not z: continue
            m_ = set(z); l = [m for m in range(z[0], z[-1], 2) if m not in m_]
            if len(l) > 12: f.append(f"{s}: Lücke bei {l[0]}–{l[-1]}")
    def pol(m): return [tuple(map(float, p.split(","))) for p in re.findall(r"-?[\d.]+,-?[\d.]+", m)]
    def tr(p, q):
        for r in (p, q):
            for a, b in zip(r, r[1:]+r[:1]):
                n = (a[1]-b[1], b[0]-a[0]); x = [v[0]*n[0]+v[1]*n[1] for v in p]; y = [v[0]*n[0]+v[1]*n[1] for v in q]; t = .15*math.hypot(*n)
                if max(x) <= min(y)+t or max(y) <= min(x)+t: return True
        return False
    alle = 0
    for ort in ORTE:
        svg = "\n".join(open(f_, encoding="utf-8").read() for f_ in sorted(glob.glob(os.path.join(glob.escape(os.path.join(H, "..", "Plaene")), f'Gesamtkarte_{KARTE.get(ort, ort).replace("ö", "oe")}.svg'))))   # Höfe: ein Blatt je Hof
        hs = [(k, pol(d)) for k, d in re.findall(r'<!-- ([^>]*?(?:haus|Haus|Gebäude|Nebengebäude|K-07 Schifferkirche)[^>]*?) --><path d="([^"]+)"', svg) if d.count("M") == 1 and "Z" in d]; alle += len(hs)
        G = {}
        for i, (k, p) in enumerate(hs): c = (sum(x for x, _ in p)/len(p), sum(y for _, y in p)/len(p)); G.setdefault((int(c[0]//40), int(c[1]//40)), []).append(i)
        for (a, b), l in G.items():
            um = [j for dx in (-1, 0, 1) for dy in (-1, 0, 1) for j in G.get((a+dx, b+dy), [])]
            for i in l:
                for j in um:
                    if j > i and not tr(hs[i][1], hs[j][1]): f.append(f"Überschneidung: {hs[i][0]} / {hs[j][0]}")
        bahn = [pol(d) for k, d in re.findall(r'<!-- (Bahnstrecke|Bahntrasse|Bahn, |Gleis \d)[^>]*--><path d="([^"]+)"', svg)]; fluss = [pol(d) for d in re.findall(r'<!-- Fluss Bardau[^>]*--><path d="([^"]+)"', svg)]
        for k, p in hs:
            for q in p:
                if bahn and min(lot(q, z)[0] for z in bahn) < 3.5: f.append(f"auf dem Gleis: {k}"); break
                if fluss and min(lot(q, z)[0] for z in fluss) < 14: f.append(f"in der Bardau: {k}"); break
                s = next((s for s, e in nah(q, False).items() if s != "Am Markt" and ST[s]["art"] != "Autobahn" and e < (3.2 if s == "Lange Straße" else 1.9 if ST[s]["ort"] == "Langby" else ST[s]["breite"]/2-.3)), None)
                if s: f.append(f"auf der Straße {s}: {k}"); break
    print(len(HN), "Nummern,", len(ST), "Straßen,", alle, "Gebäude geprüft,", len(f), "Befunde"); print("\n".join(f[:400]))
ORTE = list(dict.fromkeys(v["ort"] for v in ST.values()))
KARTE = {"Bakendorp": "Bakenoog", "Schloßwerder": "Schlosswerder", "Campingplatz an der Küste": "Camping_Kueste", "Campingplatz am See": "Camping_See", "Höfe": "Hof_*", "Landkreis": "Kreis_*"}  # Ort und Kartenblatt heißen nicht immer gleich
ZAEHLUNG = {"Langby": "An den Gassen beginnt der Nordast an der Langen Straße mit 1 und 2, der Südast zählt von dort weiter. Die Lange Straße zählt ab der 9. Gasse nach Westen, dann von dort nach Osten weiter.",
            "Reetum": "Gezählt wird vom Markt weg. Wo eine Straße am Markt vorbeiführt, beginnt sie dort und zählt erst in die eine, dann in die andere Richtung. Am Markt zählt rund um den Platz.",
            "Nesborg": "Gezählt wird vom Markt weg, im Sandviertel und Sülzviertel ab dem Ortskern des Viertels. Die Marktgasse zählt rechts um den Markt herum, der Stintmarkt rechtsherum ab der Lundburgbrücke.",
            "Frederikskoog": "Gezählt wird vom Marktplatz weg. Der Marktplatz zählt rechtsherum ab der Alten Waage. Die Ringstraße beginnt am Südende der Straße Am Markt und zählt gegen den Uhrzeigersinn.",
            "Sandhörn": "Die Dorfstraße zählt ab dem Bahnhofssteg erst nach Südwesten, dann nach Nordosten. Nach Südwesten liegen die geraden Nummern links, weil Feuerwache (2) und Kirche (8) dort stehen. Die Gassen zählen vom Kai weg, die Querwege von der Dorfstraße weg.",
            "Norderhavn": "Alle Straßen zählen vom Tor aus, die Fährstraße in den Hafen hinein, die Reetumer Straße nach Westen.",
            "Bakendorp": "Die Hafengasse zählt vom Kai aus, die Kirchgasse von der Kirche, der Deichweg vom Muschelweg, die Querwege vom Deichweg aus.",
            "Holtum": "Der Sandweg beginnt an der Einmündung des Mittelwegs und zählt erst nach Norden, dann nach Süden weiter. Köhlerweg und Westerweg zählen vom Süderweg aus, die übrigen Wege vom Sandweg.",
            "Osterlund": "Alle Häuser stehen am Dorfplatz und zählen rechtsherum, von der Zufahrt aus.",
            "Schloßwerder": "Die Insel selbst ist die Adresse; 1 ist das Schloss, danach folgen die Bauten im Garten.",
            "Fischerwerder": "Keine Straße; die Häuser zählen rechtsherum vom Anleger aus, 17 ist das Gemeinschaftshaus in der Mitte.",
            "Campingplatz an der Küste": "Die Stellplätze zählen vom Eingang aus, erst die Dauerstandplätze (1–90), dann die Touristikplätze (91–244).",
            "Campingplatz am See": "Die Stellplätze zählen vom Eingang aus, erst die Dauerstandplätze (1–45), dann die Touristikplätze (46–149). Eingang und Wohnhaus stehen am Landzungenweg.",
            "Höfe": "Der Hofname ist die Adresse. Das Wohnhaus trägt die 1, weitere Nummern haben nur Gebäude, in denen jemand wohnt oder übernachtet. Lage und Zufahrt je Hof auf dem Blatt `Gesamtkarte_Hof_<Name>.svg`.",
            "Landkreis": "Straßen zwischen den Orten, ohne Hausnummern. L-Straßen gehen durch, K-Straßen erschließen: K 1xx Südwesten, 2xx Nordwesten, 3xx Nordosten, 4xx Osten, 5xx Südosten. Wo eine Straße im Ort weitergeht, beginnt sie am Ortsende oder an der ersten Straße des Ortes."}
IN = lambda ort: "der Höfe" if ort == "Höfe" else "zwischen den Orten" if ort == "Landkreis" else f"in {ort}"
def kreis(o):
    km = lambda x: f"{x/1000:.1f}".replace(".", ",")+" km"; S = [(n, v) for n, v in ST.items() if v["ort"] == "Landkreis"]
    o += ["", "## Landkreis", "", ZAEHLUNG["Landkreis"], "", "### Straßen zwischen den Orten", "", "| Straße | Art | Länge | Verlauf |", "|---|---|---|---|"]+[f"| {n} | {v['art']} | {km(sum(map(lg, v['verlauf'])))} | {v['zweck'] or '–'} |" for n, v in S]
    art = {}
    for n, v in S: a = v["art"].split(" (")[0]; art[a] = art.get(a, 0)+sum(map(lg, v["verlauf"]))
    o += ["", "**Summen:** "+", ".join(f"{a} {km(l)}" for a, l in art.items())+". Die Bundesstraße geht in Norderhavn als Reetumer Straße und Fährstraße weiter.", "", "### Brücken, Bahnübergänge, Anschlussstellen", "", "| Bauwerk | Art | Länge | Lage (m) |", "|---|---|---|---|"]
    o += [f"| {b['name']} | {b['art']} | {str(b['laenge'])+' m' if b['laenge'] else '–'} | {b['x']} / {b['y']} |" for b in R["bauwerke"]]+["", "### Bahnstrecken", "", "| Strecke | Länge |", "|---|---|"]+[f"| {n} | {km(b['laenge'])} |" for n, b in R["bahn"].items()]
    o += ["", "### Haltestellen zwischen den Orten", "", "| Haltestelle | Lage | Linien |", "|---|---|---|"]+[f"| {h['name']} | {h['lage']} | {', '.join(h['linien'])} |" for h in HS["haltestellen"] if h["ort"] == "Landkreis"]
    o += ["", "### Linien im Kreis", "", "| Linie | Art | Takt | Länge | Halte | Straßen zwischen den Orten |", "|---|---|---|---|---|---|"]+[f"| {n} | {l['art']} | {l['takt'] or '–'} | {str(l['km']).replace('.', ',')} km | {' – '.join(l['halte'])} | {', '.join(l['strassen']) or '–'} |" for n, l in HS["linien"].items()]
def schreiben():
    o = ["---", "dokumentart: arbeit", "---", "# Straßenregister der Lundharde", "", f"Stand {R['stand']}, erzeugt aus der Gesamtkarte (`strassenregister.py schreiben`), nicht von Hand ändern. Maßgeblich ist die Karte.", "",
         "**Zählung:** rechts gerade, links ungerade, vom Ortskern nach außen."]
    for ort in ORTE:
        if ort == "Landkreis": kreis(o); continue
        o += ["", f"## {ort}", ""]+([ZAEHLUNG[ort], ""] if ort in ZAEHLUNG else [])+[f"### Straßen {IN(ort)}", "", "| Straße | Art | Länge | Nummern | Häuser |", "|---|---|---|---|---|"]
        for s, v in ST.items():
            if v["ort"] != ort: continue
            n = [int(n) for _, _, n, k in HN if k == s]; o.append(f"| {s} | {v['art']} | {sum(map(lg, v['verlauf'])):.0f} m | {f'{min(n)}–{max(n)}' if n else '–'} | {len(n)} |")
        o += ["", f"### Öffentliche Gebäude, Läden, Betriebe {IN(ort)}", "", "| Gebäude | Nr. im Gebäudeführer | Adresse | Lage (m) |", "|---|---|---|---|"]+[f"| {e['name']} | {e['nummer'] or '–'} | {e['adresse']} | {e['x']} / {e['y']} |" for e in R["oeffentlich"] if e.get("ort", "Langby") == ort]
        if ort == "Höfe" or not any(h["ort"] == ort for h in HS["haltestellen"]): continue   # Fischerwerder hat keine Haltestelle
        o += ["", f"### Haltestellen in {ort}", "", "| Haltestelle | Lage | Linien | Umstieg |", "|---|---|---|---|"]+[f"| {h['name']} | {h['lage']} | {', '.join(h['linien'])} | {', '.join(h['umstieg']) or '–'} |" for h in HS["haltestellen"] if h["ort"] == ort]
        for n, l in HS["linienwege"].items():
            if ort in n: o += ["", f"**{n}:** "+" – ".join(l)]
    open(os.path.join(H, "..", "Arbeitsdokumente", "Strassenregister_Lundharde.md"), "w", encoding="utf-8").write("\n".join(o)+"\n"); print("geschrieben")
a = sys.argv[1:] or ["hilfe"]
if a[0] == "adresse":
    q = (float(a[1]), float(a[2])); print(*[f"{n}: {e:.0f} m" for e, n in sorted((ab(q, n), n) for n in ST)[:3]], sep="\n"); print("nächste:", ", ".join(f"{s} {n} ({e:.0f} m)" for e, s, n in sorted((math.dist(q, h[:2]), h[3], h[2]) for h in HN)[:5]))
elif a[0] == "nummer": print(finde(f"{a[1]} {a[2]}")[0])
elif a[0] == "strasse" and ST[a[1]]["ort"] == "Landkreis": print(a[1], ST[a[1]]["art"], f"{sum(map(lg, ST[a[1]]['verlauf']))/1000:.1f} km", ST[a[1]]["zweck"])
elif a[0] == "strasse": n = [int(h[2]) for h in HN if h[3] == a[1]]; print(a[1], f"{sum(map(lg, ST[a[1]]['verlauf'])):.0f} m, Nr. {min(n)}–{max(n)}, {len(n)} Häuser")
elif a[0] == "suche": t = a[1].lower(); print(*[s for s in ST if t in s.lower()], *[f"{e['name']}: {e['adresse']}" for e in R["oeffentlich"] if t in e["name"].lower()], *["Haltestelle "+h["name"] for h in HS["haltestellen"] if t in h["name"].lower()], sep="\n")
elif a[0] == "weg": (p, _), (q, _) = finde(a[1]), finde(a[2]); l = weg(p, q); print(f"{l:.0f} m, {l/80:.0f} min zu Fuß" if l else "keine Verbindung")
elif a[0] == "pruefen": pruefen()
elif a[0] == "schreiben": schreiben()
else: print(__doc__)
