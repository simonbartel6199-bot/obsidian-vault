#!/usr/bin/env python3
"""Auf den Plänen der Lundharde nachsehen und messen. Ändert nichts an den Plänen.

Auf der einen Karte, im ganzen Kreis (Plaene/Gesamtkarte_Lundharde.svg, 1 Einheit = 1 Meter):
  python3 plan.py finde "<Text>"                 Adressen, Straßen, Gebäude, Höfe, Haltestellen, Linien, Gewässer, Berge, Beschriftungen
  python3 plan.py messen "<A>" "<B>"             Luftlinie, Fußweg und Autofahrt auf den Straßen, auch von Ort zu Ort
  python3 plan.py umkreis "<A>" [Meter]          was im Umkreis liegt (ohne Angabe 250 m)
  python3 plan.py karte "<A>" [Meter] [Datei]    kleiner Ausschnitt als SVG, so breit wie angegeben (ohne Angabe 600 m); öffnet auch auf dem Handy
  python3 plan.py pruefen                        ist die Karte aktuell, hängt das Straßennetz zusammen?
<A>, <B>: „Krämerstraße 15“, „Hof Heidhus“, „Bahnhof Langby“, „R-13“, „Reetum“ oder ein Punkt „x,y“ in Metern. Der Ort im Text grenzt ein.
Adressen, Gebäude und Haltestellen sind auf den Meter genau, Beschriftungen stehen neben der Sache. Fahrzeiten sind Richtwerte.

Auf den einzelnen Plänen in den Unterordnern (Ortspläne, Dom, Schloss, Feuerwehr):
  python3 plan.py liste                          alle Pläne mit Maßstab
  python3 plan.py orte <Plan>                    Beschriftungen des Plans mit ihrer Stelle
  python3 plan.py messen <Plan> "<A>" "<B>"      Luftlinie zwischen zwei Beschriftungen oder Punkten „x,y“, dazu Gehzeit
<Plan> ist ein Teil des Dateinamens (Nesborg_Stadtplan). Gemessen wird von Beschriftung zu Beschriftung: Der Text steht neben
dem Gebäude, der Wert ist deshalb auf einige zehn Meter genau."""
import glob, heapq, html, json, math, os, re, sys
import xml.etree.ElementTree as ET
from quellen import WELT

PL = os.path.join(WELT, "Plaene")


def massstab(p):
    m = re.search(r"^MASSSTAB = ([\d.e-]+)", open(p[:-4] + ".py", encoding="utf-8").read(), re.M); return float(m[1]) if m else None


def plan(teil):
    da = [p for p in sorted(glob.glob(os.path.join(PL, "*", "*.svg"))) if teil.lower() in os.path.basename(p).lower()]
    if len(da) != 1: sys.exit("Plan nicht eindeutig: " + (", ".join(os.path.basename(p)[:-4] for p in da) or "keiner"))
    return da[0]


def texte(p):
    out = []
    def lauf(e, dx, dy):
        m = re.fullmatch(r"\s*translate\(([-\d.]+)[ ,]+([-\d.]+)\)\s*", e.get("transform", ""))
        if m: dx += float(m[1]); dy += float(m[2])
        if e.tag.endswith("}text") and e.get("x"):
            t = "".join(e.itertext()).strip()
            if re.search(r"[A-Za-zÄÖÜäöü]{3}", t): out.append((t, float(e.get("x")) + dx, float(e.get("y")) + dy))
        for c in e: lauf(c, dx, dy)
    lauf(ET.parse(p).getroot(), 0.0, 0.0); return out


def punkt(p, s):
    m = re.fullmatch(r"\s*([-\d.]+)\s*,\s*([-\d.]+)\s*", s)
    if m: return s, float(m[1]), float(m[2])
    T = texte(p); da = [t for t in T if t[0].lower() == s.lower()] or [t for t in T if s.lower() in t[0].lower()]
    if not da: sys.exit(f"Nicht auf dem Plan beschriftet: {s}")
    if len(da) > 1: print(f"„{s}“ steht {len(da)}-mal auf dem Plan; genommen: {da[0][0]} bei {da[0][1]:.0f},{da[0][2]:.0f}")
    return da[0]


# ============================================================ Die eine Karte: suchen und messen im ganzen Kreis ============================================================
KARTE = os.path.join(PL, "Gesamtkarte_Lundharde.svg"); ZAHL = re.compile(r"-?(?:\d+\.?\d*|\.\d+)")
register = lambda n: json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), encoding="utf-8"))
norm = lambda s: re.sub(r"[^\w]+", " ", html.unescape(s).casefold()).strip()
laenge = lambda z: sum(math.dist(a, b) for a, b in zip(z, z[1:]))
def weite(m): return f"{m:.0f} m" if m < 1000 else f"{m / 1000:.1f} km".replace(".", ",")
def dauer(m): return f"{max(1, round(m))} min" if m < 60 else f"{int(round(m)) // 60} h {int(round(m)) % 60:02d} min"
MITTE = {"Reetum": "Am Markt", "Nesborg": "Marktgasse", "Frederikskoog": "Marktplatz", "Osterlund": "Dorfplatz"}          # von wo an ein Ort gemessen wird: Straße …
MITTE_H = {"Langby": "Schifferkirche", "Sandhörn": "Anger", "Norderhavn": "Güterbahnhof", "Holtum": "Holtum Mitte"}      # … oder Haltestelle, sonst der Schwerpunkt der Häuser


def stand():
    """Meldung, falls die Karte fehlt oder älter ist als ihre Quellen."""
    if not os.path.exists(KARTE): return "Die Gesamtkarte fehlt: Plaene/Gesamtkarte_Lundharde.py starten."
    sys.dont_write_bytecode = True; sys.path.insert(0, PL); import Gesamtkarte_Lundharde as G
    m = re.search(r"Quellen (\w+) -->", open(KARTE, encoding="utf-8").read(200000))
    return "" if m and m[1] == G.pruefsumme() else "Achtung: Die Gesamtkarte ist älter als ihre Blätter oder Register. Plaene/Gesamtkarte_Lundharde.py starten."


def verzeichnis():
    """Alles, was einen Namen hat: dict(name, art, ort, x, y, zusatz, rang, strasse). Rang 0 Register, 1 Beschriftung, 2 Kommentar der Zeichnung."""
    R, H = register("Strassenregister.json"), register("Haltestellen.json"); S, V = R["strassen"], []
    def dazu(name, art, ort, x, y, zusatz="", rang=0, strasse=None): V.append(dict(name=name, art=art, ort=ort, x=x, y=y, zusatz=zusatz, rang=rang, strasse=strasse, n=norm(name), alles=norm(f"{name} {art} {ort} {zusatz}")))
    haus, halt = {}, {}
    for x, y, n, s in R["hausnummern"]: haus.setdefault(s, []).append((x, y)); dazu(f"{s} {n}", "Adresse", S[s]["ort"], x, y, strasse=s)
    for h in H["haltestellen"]: halt[h["ort"], h["name"]] = h["x"], h["y"]; dazu(h["name"], "Haltestelle", h["ort"], h["x"], h["y"], h["lage"]+(" · "+", ".join(h["linien"]) if h["linien"] else ""))
    for s, v in S.items():
        z = max(v["verlauf"], key=laenge); L = laenge(z)/2
        for a, b in zip(z, z[1:]):
            e = math.dist(a, b)
            if L <= e and e: break
            L -= e
        t = L/e if e else 0; hof = v["ort"] == "Höfe"; h = haus.get(s, [[a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t]])[0]
        x, y = h if hof else (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
        dazu(("Hof " if hof else "")+s, "Hof" if hof else "Straße", v["ort"], round(x), round(y), f"{v['art']}, {weite(sum(map(laenge, v['verlauf'])))}"+(f", {v['zweck']}" if v.get("zweck") else ""), strasse=s)
    for e in R["oeffentlich"]: dazu(e["name"], "Gebäude", e.get("ort", "Langby"), e["x"], e["y"], ", ".join(t for t in (e["adresse"], e["nummer"]) if t), strasse=next((s for s in S if e["adresse"].rsplit(" ", 1)[0] == s), None))
    for b in R["bauwerke"]: dazu(b["name"], b["art"], "Landkreis", b["x"], b["y"], f"{b['laenge']} m" if b["laenge"] else "")
    for o in dict.fromkeys(v["ort"] for v in S.values()):
        if o in ("Landkreis", "Höfe"): continue
        if o in MITTE and any(s.split(" (")[0] == MITTE[o] and S[s]["ort"] == o for s in S): s = next(s for s in S if s.split(" (")[0] == MITTE[o] and S[s]["ort"] == o); p = [q for z in S[s]["verlauf"] for q in z]; wo = MITTE[o]
        elif (o, MITTE_H.get(o)) in halt: p = [halt[o, MITTE_H[o]]]; wo = "Haltestelle "+MITTE_H[o]
        else: p = [q for s in haus if S[s]["ort"] == o for q in haus[s]]; wo = "Mitte der Häuser" if "Camping" not in o else "Mitte der Stellplätze"
        dazu(o, "Ort", o, round(sum(q[0] for q in p)/len(p)), round(sum(q[1] for q in p)/len(p)), "gemessen ab "+wo)
    for n, l in H["linien"].items(): dazu(n, "Linie", l["art"], None, None, f"{str(l['km']).replace('.', ',')} km · {l['takt'] or 'ohne Takt'} · "+" – ".join(l["halte"]))
    if os.path.exists(KARTE):
        s = open(KARTE, encoding="utf-8").read(); blatt = "Landkreis"
        for m in re.finditer(r'<!-- ==== (.*?)(?:, aus .*?)? ==== -->|<text x="([^"]+)" y="([^"]+)"[^>]*>([^<]*)</text>|<!-- ([^=][^>]*?) --><(?:path d="M([-\d.]+) ([-\d.]+)([^"]*)"|circle cx="([^"]+)" cy="([^"]+)"|rect x="([^"]+)" y="([^"]+)" width="([^"]+)" height="([^"]+)")', s):
            if m[1]:
                if m[1] == "Leiste": break
                blatt = "Landkreis" if re.match("Straßen zw|Landsch|Bahn$|Fähr|Halte|Namen", m[1]) else m[1]
            elif m[4]:
                t = html.unescape(m[4]).strip()
                if re.search(r"[A-Za-zÄÖÜäöü]{3}", t): dazu(t, "Beschriftung", blatt, round(float(m[2])), round(float(m[3])), rang=1)
            elif m[5]:
                if m[6]:
                    x, y = float(m[6]), float(m[7]); d = m[8].split("M")[0]; z = [float(v) for v in ZAHL.findall(d)]; q = [(0, 0)]
                    for a, b in zip(z[::2], z[1::2]): q.append((q[-1][0]+a, q[-1][1]+b))
                    x += (min(a for a, _ in q)+max(a for a, _ in q))/2; y += (min(b for _, b in q)+max(b for _, b in q))/2
                elif m[9]: x, y = float(m[9]), float(m[10])
                else: x, y = float(m[11])+float(m[13])/2, float(m[12])+float(m[14])/2
                dazu(html.unescape(m[5]), "Zeichnung", blatt, round(x), round(y), rang=2)
    return V


RANG = ["Ort", "Hof", "Gebäude", "Straße", "Haltestelle", "Linie"]
def suche(V, text, alle=False):
    """Treffer der besten Güte: genauer Name, dann alle Wörter (auch Ort, Adresse, Nummer), dann Teil eines Namens; alle: jede Güte nacheinander."""
    t = norm(text); w = t.split(); aus = []
    kurz = lambda v: norm(re.sub(r" \([^)]*\)", "", v["name"]))
    if not w: return []
    for p in (lambda v: v["n"] == t or kurz(v) == t, lambda v: sorted(w) == sorted((kurz(v)+" "+norm(v["ort"])).split()) or (norm(v["ort"]) in t and kurz(v) and t in (kurz(v)+" "+norm(v["ort"]), norm(v["ort"])+" "+kurz(v))),
              lambda v: v["art"] != "Adresse" and f" {t} " in f" {v['alles']} " and v["art"] != "Linie", lambda v: set(w) <= set(v["alles"].split()), lambda v: all(x in v["alles"] for x in w)):
        for r in (0, 1, 2):
            f = [v for v in V if v["rang"] == r and p(v)]
            if f: f.sort(key=lambda v: RANG.index(v["art"]) if v["art"] in RANG else 9)
            if f and not alle: return f
            aus += f
    return aus


def zeile(v): return f"{v['name']} ({v['art']}, {v['ort']}"+(f", {v['zusatz']}" if v["zusatz"] else "")+")"+(f"  bei {v['x']},{v['y']}" if v["x"] is not None else "")


def stelle(V, text):
    """Eine Stelle auf der Karte. Ist der Name mehrdeutig, wird nicht geraten, sondern aufgezählt."""
    m = re.fullmatch(r"\s*([\d.]+)\s*[,/]\s*([\d.]+)\s*", text)
    if m: return dict(name=text.strip(), art="Punkt", ort="", x=float(m[1]), y=float(m[2]), zusatz="", strasse=None, rang=0)
    f = [v for v in suche(V, text) if v["x"] is not None]
    if not f: sys.exit(f"Nicht gefunden: {text}. Mit „finde“ die Schreibweise suchen oder „x,y“ angeben.")
    for a in ("Ort", "Hof", "Gebäude", "Adresse", "Haltestelle"):                          # gleicher Name, verschiedene Art: das Genauere
        g = [v for v in f if v["art"] == a]
        if g and (a in ("Ort", "Hof") or max(math.dist((v["x"], v["y"]), (g[0]["x"], g[0]["y"])) for v in f) < 150): f = g; break
    if max(math.dist((v["x"], v["y"]), (f[0]["x"], f[0]["y"])) for v in f) > 60:
        print(f"„{text}“ gibt es {len(f)}-mal. Bitte genauer, zum Beispiel mit Ort oder Adresse:"); [print("  "+zeile(v)) for v in f[:15]]; sys.exit(1)
    return f[0]


TEMPO = [("Autobahn", 120), ("Bundesstraße", 80), ("Landstraße (L)", 80), ("Landstraße (K)", 60), ("Landstraße", 60), ("Hauptstraße", 40), ("Ringstraße", 50), ("Hafenstraße", 30), ("Gasse", 15), ("Hof", 15), ("Zufahrt", 30), ("Weg", 15), ("Sandweg", 15), ("Rundling", 15)]
def tempo(art): return next((k for a, k in TEMPO if art.startswith(a)), 30)
def autofrei(art): return bool(re.search("autofrei|ohne Autoverkehr|Wirtschaftsweg|Gartenwege|Trampelpfade|Promenade am|Naturweg", art))


class Netz:
    """Straßennetz aus dem Register: Kreuzungen, Einmündungen (Straßenende bis 14 m neben einer anderen Straße), Autobahnbrücken ohne Verbindung."""
    def __init__(self):
        R, H = register("Strassenregister.json"), register("Haltestellen.json"); self.L, self.P, self.K, self.an = [], [], {}, []
        def dazu(n, art, z):
            z = [tuple(map(float, p)) for i, p in enumerate(z) if not i or p != z[i-1]]
            if len(z) > 1: self.L.append((n, art, z)); self.an.append({})
        for n, v in R["strassen"].items():
            for z in v["verlauf"]:
                if v["ort"] not in ("Schloßwerder", "Fischerwerder") and not v["art"].startswith("Stellplätze"): dazu(n, v["art"], z)
        for z in R["wege"]: dazu("Verbindungsweg", "Nebenstraße", z)
        auf = [(b["x"], b["y"]) for b in R["bauwerke"] if b["art"] == "Anschlussstelle"]
        self.G, self.R_ = {}, 200; self.kum = []
        for i, (_, _, z) in enumerate(self.L):
            s = 0; k = [0]
            for j, (p, q) in enumerate(zip(z, z[1:])):
                for c in self.zellen(p, q): self.G.setdefault(c, set()).add((i, j))
                s += math.dist(p, q); k.append(s)
            self.kum.append(k); self.setze(i, 0, z[0]); self.setze(i, s, z[-1])
        fertig = set()
        for c in list(self.G.values()):
            for i, a in c:
                for j, b in c:
                    if i >= j or (i, a, j, b) in fertig: continue
                    fertig.add((i, a, j, b)); x = self.kreuz(self.L[i][2][a:a+2], self.L[j][2][b:b+2])
                    if not x: continue
                    p, s, t = x; s += self.kum[i][a]; t += self.kum[j][b]
                    if ("Autobahn" in (self.L[i][1], self.L[j][1])) and min(s, self.kum[i][-1]-s, t, self.kum[j][-1]-t) > 30 and not any(math.dist(p, q) < 60 for q in auf): continue
                    self.setze(i, s, p); self.setze(j, t, p)
        for i, (_, _, z) in enumerate(self.L):                    # Einmündungen
            for s, p in ((0, z[0]), (self.kum[i][-1], z[-1])):
                for j, e, t, q in self.nah(p, 14):
                    if j != i: self.verbinde(self.setze(i, s, p), self.setze(j, t, q), e, i)
        for i, a in enumerate(self.an):
            z = sorted(a.items())
            for (s, u), (t, v) in zip(z, z[1:]): self.verbinde(u, v, t-s, i)
        self.faehren = []; ha = {f"{h['ort']}, {h['name']}": (h["x"], h["y"]) for h in H["haltestellen"]}
        for n, l in H["linien"].items():
            if l["art"] == "Schiff":
                for h, k in zip(l["halte"], l["halte"][1:]): self.faehren.append((n, l["km"]*1000, ha[h], ha[k]))
    def zellen(self, p, q):
        r = 200; x0, x1, y0, y1 = min(p[0], q[0])-15, max(p[0], q[0])+15, min(p[1], q[1])-15, max(p[1], q[1])+15
        n = max(1, int(math.dist(p, q)//100)); return {(int((p[0]+(q[0]-p[0])*k/n+a)//r), int((p[1]+(q[1]-p[1])*k/n+b)//r)) for k in range(n+1) for a in (-60, 0, 60) for b in (-60, 0, 60)}
    @staticmethod
    def kreuz(a, b):
        (x1, y1), (x2, y2) = a; (x3, y3), (x4, y4) = b; d = (x2-x1)*(y4-y3)-(y2-y1)*(x4-x3)
        if abs(d) < 1e-9: return None
        t = ((x3-x1)*(y4-y3)-(y3-y1)*(x4-x3))/d; s = ((x3-x1)*(y2-y1)-(y3-y1)*(x2-x1))/d
        return ((x1+(x2-x1)*t, y1+(y2-y1)*t), t*math.dist(*a), s*math.dist(*b)) if 0 <= t <= 1 and 0 <= s <= 1 else None
    def setze(self, i, s, p):
        s = round(s, 1)
        if s not in self.an[i]: self.P.append(p); self.an[i][s] = len(self.P)-1
        k = self.an[i][s]
        if not hasattr(self, "ort_"): self.ort_ = {}
        for x in (-1, 0, 1):                                      # gleicher Punkt auf einer anderen Linie
            for y in (-1, 0, 1):
                for m in self.ort_.get((round(p[0])+x, round(p[1])+y), ()):
                    if m != k: self.verbinde(k, m, 0, i)
        self.ort_.setdefault((round(p[0]), round(p[1])), set()).add(k); return k
    def verbinde(self, a, b, l, i): self.K.setdefault(a, {})[b] = min((l, i), self.K.get(a, {}).get(b, (1e18, 0))); self.K.setdefault(b, {})[a] = self.K[a][b]
    def nah(self, p, r, name=None):
        """Linien in der Nähe eines Punkts: (Linie, Abstand, Weglänge, Fußpunkt), je Linie der nächste Punkt."""
        b = {}; n = int(r//200)+1
        for x in range(-n, n+1):
            for y in range(-n, n+1):
                for i, j in self.G.get((int(p[0]//200)+x, int(p[1]//200)+y), ()):
                    if name and self.L[i][0] != name: continue
                    (ax, ay), (bx, by) = self.L[i][2][j:j+2]; vx, vy = bx-ax, by-ay; l = vx*vx+vy*vy; t = max(0, min(1, ((p[0]-ax)*vx+(p[1]-ay)*vy)/l)); q = (ax+vx*t, ay+vy*t); e = math.dist(p, q)
                    if e <= r and e < b.get(i, (0, 1e18))[1]: b[i] = (i, e, self.kum[i][j]+t*math.sqrt(l), q)
        return sorted(b.values(), key=lambda v: v[1])
    def einstieg(self, p, art, name=None):
        """Nächste benutzbare Straße; bei Adressen die eigene."""
        geht = lambda v: self.L[v[0]][1] != "Autobahn" and not (art == "auto" and autofrei(self.L[v[0]][1]))
        for r, n in ((90, name), (300, None), (3000, None)):
            f = [v for v in self.nah(p, r, n) if geht(v)] if n or r > 90 else []
            if f: return f[0]
    def weg(self, a, b, art, faehre=False):
        """Schnellster Weg: (Meter auf der Straße, Minuten, Abschnitte, Fähren, Zugänge) oder None. Art: fuss, auto."""
        A, B = self.einstieg((a["x"], a["y"]), art, a["strasse"]), self.einstieg((b["x"], b["y"]), art, b["strasse"])
        if not A or not B: return None
        zu = {}                                                   # Knoten, an denen Start und Ziel hängen
        def haenge(v, k):
            i, e, s, q = v; z = sorted(self.an[i].items())
            for t, u in {max((x for x in z if x[0] <= s+.05), default=z[0]), min((x for x in z if x[0] >= s-.05), default=z[-1])}: zu.setdefault(k, {})[u] = (abs(t-s), i)
        haenge(A, "A"); haenge(B, "B"); ziel = {u: v for u, v in zu["B"].items()}
        if A[0] == B[0]: zu["A"]["B"] = (abs(A[2]-B[2]), A[0])
        F = {}
        if faehre:
            for n, l, p, q in self.faehren:
                if art == "auto" and "Autofähre" not in n: continue
                u, v = ("F", n, 0), ("F", n, 1); F.setdefault(u, {})[v] = F.setdefault(v, {})[u] = (l, n)
                for f, p_ in ((u, p), (v, q)):
                    x = self.einstieg(p_, art)
                    if not x: continue
                    i, e, s, _ = x; t, k = min(self.an[i].items(), key=lambda y: abs(y[0]-s)); F[f][k] = (e+abs(t-s), i); F.setdefault(k, {})[f] = (e+abs(t-s), i)
        def zeit(l, i): return l/1000*(60/15) if isinstance(i, str) else l/80 if art == "fuss" else l/1000*60/tempo(self.L[i][1])
        D, V, Q = {"A": 0}, {}, [(0, 0, "A")]; nr = 0
        while Q:
            d, _, u = heapq.heappop(Q)
            if u == "B": break
            if d > D[u]: continue
            n = dict(zu["A"]) if u == "A" else {**self.K.get(u, {}), **F.get(u, {})}
            if u in ziel: n["B"] = ziel[u]
            for v, (l, i) in n.items():
                if not isinstance(i, str):
                    r = self.L[i][1]
                    if art == "fuss" and r == "Autobahn" or art == "auto" and autofrei(r): continue
                e = d+zeit(l, i)
                if e < D.get(v, 1e18): D[v] = e; V[v] = (u, l, i); nr += 1; heapq.heappush(Q, (e, nr, v))
        if "B" not in V: return None
        r, u = [], "B"
        while u != "A": v, l, i = V[u]; r.append((i if isinstance(i, str) else self.L[i][0], l)); u = v
        t = []
        for n, l in r[::-1]:
            if t and t[-1][0] == n: t[-1][1] += l
            elif l > .5: t.append([n, l])
        namen = {n for n, *_ in self.faehren}; return sum(l for n, l in t if n not in namen), D["B"], t, [n for n, _ in t if n in namen], (A[1], B[1])


def messen(a, b):
    V = verzeichnis(); A, B = stelle(V, a), stelle(V, b); d = math.dist((A["x"], A["y"]), (B["x"], B["y"]))
    print("von  "+zeile(A)); print("nach "+zeile(B)); w = ("Norden", "Nordosten", "Osten", "Südosten", "Süden", "Südwesten", "Westen", "Nordwesten")[round(math.degrees(math.atan2(B["x"]-A["x"], A["y"]-B["y"]))/45) % 8]
    print(f"Luftlinie: {weite(d)}"+(f" ({d:.0f} m)" if d >= 1000 else "")+(f" nach {w}" if d >= 1 else ""))
    if max(A["rang"], B["rang"]): print("Hinweis: Mindestens ein Ende ist eine Beschriftung oder Fläche; auf einige zehn Meter genau, bei Gewässern und Bergen nur ungefähr.")
    if d < 1: return
    i = [v["ort"] for v in (A, B) if v["ort"] in ("Schloßwerder", "Fischerwerder")]
    if i: print(f"{i[0]} ist eine Insel ohne Straßenverbindung, dorthin geht es nur mit dem Boot."); return
    N = Netz()
    for art, t in (("fuss", "Zu Fuß"), ("auto", "Mit dem Auto")):
        r = N.weg(A, B, art); f = N.weg(A, B, art, True)
        if not r and not f: print(f"{t}: keine Verbindung auf den Straßen der Karte"); continue
        for x in ([r] if r else [])+([f] if f and f[3] and (not r or f[1] < r[1]*.8) else []):
            m, z, T, s, (e1, e2) = x; T = [y for y in T if y[1] >= max(15, m*.01) or y[0] in s]
            print(f"{t}{' mit Fähre' if s else ''}: {weite(m)}"+(f" an Land und {', '.join(dict.fromkeys(s))}, zusammen etwa {dauer(z)} ohne Wartezeit" if s else f", etwa {dauer(z)}")+" über "+", ".join(f"{n} {weite(l)}" for n, l in T))
            if max(e1, e2) > 60: print(f"    dazu abseits der Straße: {weite(e1)} am Anfang, {weite(e2)} am Ende (Luftlinie)")


def umkreis(a, r):
    V = verzeichnis(); A = stelle(V, a); print("um "+zeile(A)); g = set()
    f = sorted((math.dist((A["x"], A["y"]), (v["x"], v["y"])), v["art"] == "Beschriftung", zeile(v), v) for v in V if v["x"] is not None and v["rang"] < 2 and v["art"] not in ("Adresse", "Straße") and v is not A)
    f = [(d, v) for d, _, _, v in f if d <= r and not (v["rang"] and v["n"] in g or g.add(v["n"]))]; [print(f"{d:6.0f} m  {zeile(v)}") for d, v in f[:60]]
    if len(f) > 60: print(f"… und {len(f)-60} weitere")
    N = Netz(); s = {}; [s.setdefault(N.L[i][0], e) for i, e, _, _ in N.nah((A["x"], A["y"]), r)]; print("Straßen: "+(", ".join(f"{n} ({e:.0f} m)" for n, e in list(s.items())[:25]) or "keine")); print(f"Adressen im Umkreis: {sum(v['art'] == 'Adresse' and math.dist((A['x'], A['y']), (v['x'], v['y'])) <= r for v in V)}")


def karte(a, breite=600, datei=None):
    """Schneidet ein Stück aus der Gesamtkarte: nur, was darin liegt, mit Maßstab und Nordpfeil."""
    V = verzeichnis(); A = stelle(V, a); b, h = breite, round(breite*.75); x0, y0 = A["x"]-b/2, A["y"]-h/2; NS = "{http://www.w3.org/2000/svg}"
    ET.register_namespace("", NS[1:-1]); W = ET.parse(KARTE).getroot(); drin = lambda q, r: q[2]+r >= x0 and q[0]-r <= x0+b and q[3]+r >= y0 and q[1]-r <= y0+h
    dick = {k: float(m[1]) for k, e in re.findall(r"\.(\w+)\{([^}]*)\}", W.find(NS+"style").text) for m in [re.search(r"stroke-width:([\d.]+)", e)] if m}
    def teil(e):
        t = e.tag[len(NS):] if isinstance(e.tag, str) else ""; z = lambda k: float(e.get(k, 0)); r = max(float(e.get("stroke-width") or 0), dick.get(e.get("class"), 0), 1)+2
        if t == "path":
            o = []
            for s in re.findall(r"M[^M]*", e.get("d")):
                n = [float(v) for v in ZAHL.findall(s)]; x, y = n[0], n[1]; q = [x, y, x, y]
                for dx, dy in zip(n[2::2], n[3::2]): x += dx; y += dy; q = [min(q[0], x), min(q[1], y), max(q[2], x), max(q[3], y)]
                if drin(q, r): o.append(s)
            e.set("d", "".join(o)); return bool(o)
        if t == "circle": return drin((z("cx"), z("cy"), z("cx"), z("cy")), z("r")+r)
        if t == "rect": return drin((z("x"), z("y"), z("x")+z("width"), z("y")+z("height")), r)
        if t == "text": return drin((z("x"), z("y"), z("x"), z("y")), 200 if float(e.get("font-size") or 0) < 100 else 0)
        return True
    def lauf(e):
        for c in list(e):
            t = c.tag[len(NS):] if isinstance(c.tag, str) else ""
            if t in ("view", "title") or c.get("id") == "Namen": e.remove(c); continue
            if t in ("style", "clipPath", "pattern", "defs"): continue
            if t == "g": lauf(c)
            if (t == "g" and not any(k.tag != NS+"clipPath" for k in c)) or t != "g" and not teil(c): e.remove(c)
    lauf(W); alt = {k for e in W.iter() for k in [e.get("class")] if k} ; st = W.find(NS+"style"); ref = {m for e in W.iter() for m in re.findall(r"#(\w+)", e.get("clip-path") or "")}
    st.text = "".join(f".{k}{{{e}}}" for k, e in re.findall(r"\.(\w+)\{([^}]*)\}", st.text) if k in alt)
    muster = set(re.findall(r"#(\w+)\)", st.text))
    for p in list(W.iter()):
        for c in list(p):
            if c.tag in (NS+"clipPath", NS+"pattern") and c.get("id") not in ref | muster: p.remove(c)
    g = b/40; W.set("viewBox", f"{x0:.0f} {y0:.0f} {b} {h}"); neu = lambda t, text=None, **k: setattr(ET.SubElement(W, NS+t, {n.replace("_", "-"): str(v) for n, v in k.items()}), "text", text)
    s = next(k*10**n for n in range(5, -1, -1) for k in (5, 2, 1) if k*10**n <= b/4); X, Y = x0+b-s-g*3.4, y0+h-g*1.2
    neu("circle", cx=A["x"], cy=A["y"], r=round(b/60, 1), fill="none", stroke="#8a1216", stroke_width=round(b/300, 2))
    neu("rect", x=X-g*.8, y=Y-g*1.5, width=s+g*3.8, height=g*2.3, fill="#f4f1ea", fill_opacity=.9); neu("rect", x=X, y=Y, width=s, height=g*.3, fill="#1a1a1a")
    neu("text", f"{s} m", x=X, y=Y-g*.4, font_size=round(g, 1), fill="#1a1a1a"); neu("path", d=f"M{X+s+g*1.6} {Y-g*1.2}l{g*.4} {g*1.7}l{-g*.4} {-g*.3}l{-g*.4} {g*.3}z", fill="#1a1a1a")
    datei = datei or "Ausschnitt_"+re.sub(r"\W+", "_", A["name"])+".svg"; ET.ElementTree(W).write(datei, encoding="utf-8", xml_declaration=True); print(f"{datei}: {b} × {h} m um {zeile(A)}, {os.path.getsize(datei)//1000} kB")


def pruefen():
    print(stand() or "Die Gesamtkarte ist aktuell."); N = Netz(); G, teile = set(), []
    for s in range(len(N.P)):
        if s in G: continue
        t, Q = set(), [s]
        while Q:
            u = Q.pop()
            if u in t: continue
            t.add(u); Q += [v for v in N.K.get(u, ()) if v not in t]
        G |= t; teile.append(t)
    teile.sort(key=len, reverse=True); print(len(N.L), "Straßenzüge,", weite(sum(k[-1] for k in N.kum)), "·", len(teile), "Teile, die nicht zusammenhängen")
    for t in teile[1:]: n = list(dict.fromkeys(N.L[i][0] for i, a in enumerate(N.an) if set(a.values()) & t)); p = N.P[min(t)]; print(f"  für sich: {', '.join(n[:8])}{' …' if len(n) > 8 else ''}  bei {p[0]:.0f},{p[1]:.0f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] and a[0] in ("finde", "umkreis", "karte") or len(a) == 3 and a[0] == "messen":
        if stand(): print(stand(), file=sys.stderr)
    if len(a) >= 2 and a[0] == "finde":
        f = suche(verzeichnis(), " ".join(a[1:]), True); g = set(); f = [z for v in f for z in [zeile(v)] if not (z in g or g.add(z))]; print("\n".join(f[:40]) or "Nichts gefunden."); len(f) > 40 and print(f"… und {len(f)-40} weitere, bitte genauer suchen")
    elif len(a) == 3 and a[0] == "messen": messen(a[1], a[2])
    elif len(a) in (2, 3) and a[0] == "umkreis": umkreis(a[1], float(a[2]) if len(a) > 2 else 250)
    elif len(a) in (2, 3, 4) and a[0] == "karte": karte(a[1], int(a[2]) if len(a) > 2 else 600, a[3] if len(a) > 3 else None)
    elif a == ["pruefen"]: pruefen()
    elif a[:1] == ["liste"]:
        for p in sorted(glob.glob(os.path.join(PL, "*", "*.svg"))):
            m = massstab(p); print(f"{os.path.relpath(p, PL)[:-4]}: " + (f"1 Einheit = {1 / m:.2f} m" if m else "nicht maßstäblich"))
    elif len(a) == 2 and a[0] == "orte":
        for t, x, y in texte(plan(a[1])): print(f"{x:7.0f},{y:<7.0f} {t}")
    elif len(a) == 4 and a[0] == "messen":
        p = plan(a[1]); m = massstab(p)
        if not m: sys.exit("Dieser Plan ist nicht maßstäblich.")
        A, B = punkt(p, a[2]), punkt(p, a[3]); d = math.hypot(A[1] - B[1], A[2] - B[2]) / m
        print(f"{A[0]} → {B[0]}: {d:.0f} m Luftlinie; zu Fuß mindestens {d / 80:.0f} min" + (f", Luftlinie {d / 1000:.1f} km" if d > 2000 else ""))
    else: print(__doc__)
