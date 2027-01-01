#!/usr/bin/env python3
"""Gesamtkarte der Lundharde – die eine Karte: der ganze Kreis mit allen Orten, Höfen, Straßen und Hausnummern auf einem Blatt.

1 Einheit = 1 Meter, Nullpunkt = Nullpunkt der Landschaftskarte, Norden oben; dasselbe Netz wie alle Einzelblätter.
Hier wird nichts neu gezeichnet: Das Skript setzt die fertigen Blätter zusammen. Es ändert keins davon.
  Landschaft            Orte/Landschaftskarte.svg (Einheit / 0,02117 = Meter)
  Straßen, Bahn, Halte  ../Werkzeuge/Strassenregister.json und Haltestellen.json, in echter Breite
  Fähren                Gesamtkarte_Kreis_Linien.svg
  Orte, Höfe, Knoten    alle übrigen Gesamtkarte_*.svg, jedes auf sein Blatt zugeschnitten, ohne Legende
Nach jeder Änderung an einem Blatt neu starten, sonst ist diese Karte veraltet (plan.py meldet das).

  python3 Gesamtkarte_Lundharde.py [Zieldatei]     setzt die Karte aus den vorhandenen Blättern zusammen (wenige Sekunden)
  python3 Gesamtkarte_Lundharde.py --alles         zeichnet vorher alle Blätter neu (Gesamtkarte_Verkehr.py, rund eine Minute, braucht numpy)

Ein Ort allein: Gesamtkarte_Lundharde.svg#Langby zeigt nur diesen Ausschnitt. Suchen und messen: ../Werkzeuge/plan.py.
"""
import glob, hashlib, json, math, os, re, subprocess, sys
HIER = os.path.dirname(os.path.abspath(__file__)); WERK = os.path.join(HIER, "..", "Werkzeuge"); LK = .02117
NAME = "Gesamtkarte_Lundharde.svg"
VB, LEI = (1889, 1889, 47237, 51252), 2600
KON, PAPIER, ROT, SCHWARZ = "#2a2622", "#f4f1ea", "#8a1216", "#1a1a1a"
KNOTEN = {"Knoten_Nesborg_Ost": "Anschlussstelle Nesborg-Ost", "Knoten_Osteraubruecke": "Osteraubrücke", "Knoten_Abzweig_Frederikskoog": "Bahnabzweig Frederikskoog"}
lies = lambda *p: open(os.path.join(*p), encoding="utf-8").read()


def blaetter():
    """Die Einzelblätter in Zeichenreihenfolge: Knoten zuunterst, dann Höfe, dann Orte."""
    b = [os.path.basename(p)[12:-4] for p in glob.glob(os.path.join(glob.escape(HIER), "Gesamtkarte_*.svg"))]
    b = [x for x in b if not x.startswith("Kreis_") and x != "Lundharde"]
    return sorted(b, key=lambda x: (not x.startswith("Knoten"), not x.startswith("Hof_"), x))


def quellen():
    return [os.path.join(HIER, f"Gesamtkarte_{b}.svg") for b in blaetter()+["Kreis_Linien"]]+[os.path.join(HIER, "Orte", "Landschaftskarte.svg")]+[os.path.join(WERK, n) for n in ("Strassenregister.json", "Haltestellen.json")]


def pruefsumme():
    """Kennzahl aller Quellen; steht in der Karte, damit plan.py eine veraltete Karte erkennt."""
    h = hashlib.sha1()
    for p in quellen(): h.update(os.path.basename(p).encode()); h.update(open(p, "rb").read())
    return h.hexdigest()[:12]


# ============================================================ Verdichten: kürzere Schreibweise, gleiche Zeichnung ============================================================
KL = {}                                                          # Eigenschaften -> Klasse
CSS = ("fill", "fill-opacity", "fill-rule", "stroke", "stroke-width", "stroke-opacity", "stroke-linejoin", "stroke-linecap", "stroke-dasharray",
       "font-size", "font-weight", "font-style", "text-anchor", "letter-spacing", "paint-order", "opacity", "vector-effect")
def kurz(v, n=1):
    s = f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}"
    return "0" if s in ("-0", "") else s.replace("-0.", "-.", 1) if s.startswith("-0.") else s[1:] if s.startswith("0.") else s
def pfad(d, f=1., n=1):
    """Punkte in Metern, gerundet auf n Stellen; ab dem zweiten Punkt nur der Versatz. Gerundet wird die Lage, Fehler summieren sich nicht."""
    o, q = [], 10**n
    for t in re.findall(r"M[^M]*", d):
        z = [(round(float(x)*f*q), round(float(y)*f*q)) for x, y in re.findall(r"(-?[\d.]+)[ ,]+(-?[\d.]+)", t)]
        if not z: continue
        o.append(f"M{kurz(z[0][0]/q, n)} {kurz(z[0][1]/q, n)}"); r = ""
        for (a, b), (c, e) in zip(z, z[1:]):
            if (a, b) == (c, e) and len(z) > 2: continue
            for v in (kurz((c-a)/q, n), kurz((e-b)/q, n)): r += v if not r or v[0] == "-" else " "+v
        o.append(("l"+r if r else "")+("z" if "Z" in t else ""))
    return "".join(o)
def klasse(a):
    s = ";".join(f"{k}:{v+'px' if k in ('font-size', 'letter-spacing') else v}" for k, v in a)
    return KL.setdefault(s, "abcdefghijklmnopqrstuvwxyz"[len(KL) % 26]+(str(len(KL)//26) if len(KL) > 25 else ""))
def marke(m, vor, n):
    name, rest = m[1], m[2]; a = re.findall(r'([\w-]+)="([^"]*)"', rest); css = [(k, v) for k, v in a if k in CSS]; r = ""
    for k, v in a:
        if k in CSS: continue
        if k == "d": v = pfad(v, n=n)
        elif k in ("id",): v = vor+v
        elif k == "clip-path": v = v.replace("#", "#"+vor)
        elif re.fullmatch(r"-?\d*\.\d+", v): v = kurz(float(v), n)
        r += f' {k}="{v}"'
    if css: r += f' class="{klasse(css)}"'
    return f"<{name}{r}{'/' if rest.rstrip().endswith('/') else ''}>"
def verdichte(s, vor, n=1):
    s = re.sub(r'(fill|stroke)="url\(#(\w+)\)"', lambda m: f'{m[1]}="url(#{vor}{m[2]})"', s)
    s = re.sub(r"<!--.*?-->|<([a-zA-Z]+)\b([^>]*)>", lambda m: m[0] if m[0].startswith("<!") else marke(m, vor, n), s, flags=re.S)
    # gleicher Kommentar in Folge: nur einmal
    o, letzt = [], None
    for l in s.split("\n"):
        k = re.match(r"<!-- (.*?) -->", l)
        if k and k[1] == letzt and l[k.end():].startswith("<"): l = l[k.end():]
        elif k: letzt = k[1]
        elif l.strip(): letzt = None
        if l.strip(): o.append(l.strip())
    return o


def ausschnitt(b):
    """Zeichnung eines Einzelblatts ohne Rahmen und Legende: (Blattfläche, Kopfname, Inhalt)."""
    s = lies(HIER, f"Gesamtkarte_{b}.svg"); vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s)[1].split()]; titel = re.search(r"<title>(.*?)</title>", s)[1].split(" – ")[-1].replace("Ausschnitt ", "")
    m = re.search(r'<clipPath id="blatt"><rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"/></clipPath>', s)
    r = [float(m[k]) for k in range(1, 5)] if m else vb[:3]+[vb[3]-170]                   # Langby: ohne Schnittmaske, Legende 170 hoch
    s = s[s.index("</title>")+8:]; s = s[:s.rindex("</svg>")]
    s = s.replace(m[0], "") if m else s
    # Legende: alles ab ihrem Papierkasten unter der Blattfläche
    y = r[1]+r[3]; k = [x for x in re.finditer(r'(?:<!-- [^>]*? -->)?<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"[^>]*>', s) if abs(float(x[1])-r[0]) < .6 and abs(float(x[2])-y) < .6 and abs(float(x[3])-r[2]) < .6]
    if not k: sys.exit("Legende nicht gefunden: "+b)
    s = s[:k[-1].start()]; s = re.sub(r"<!-- (Gesamtkarte der Lundharde|Palette)[^>]*-->", "", s).replace("<defs></defs>", "")
    auf = len(re.findall(r"<g\b", s))-s.count("</g>")                                      # die Gruppe mit der Schnittmaske endet vor oder nach der Legende
    if auf not in (0, 1): sys.exit(f"Gruppen gehen nicht auf: {b} {auf}")
    return r, titel, s+"</g>"*auf


def umfasst(z, q):
    x = [float(a) for a, _ in z]; y = [float(b) for _, b in z]; return min(x) < q[0] < max(x) and min(y) < q[1] < max(y) and max(x)-min(x) < 60


def landschaft():
    """Gelände, Gewässer, Höhenlinien aus der Landschaftskarte, Farben wie auf den Kreisblättern."""
    s = lies(HIER, "Orte", "Landschaftskarte.svg"); s = s[:s.index("Zeichenerklärung")]; o = []
    ART = [("#f3efe1", "path", None, 'fill="#f4eedb"'), ("#e9e3cd", "path", "Geest im Süden", 'fill="#efe8d0"'), ("#cfdcb8", "path", "Bergland mit Wald", 'fill="#d6e0bf" fill-rule="evenodd"'), ("#dfe6c4", "path", "Marsch", 'fill="#e6ebcf" fill-rule="evenodd"'),
           ("#dfe7c8", "path", "Marschgrünland mit Grüppen", 'fill="#e3e9cc" fill-rule="evenodd"'), ("#b9ab97", "path", "Moor", 'fill="#d6cdb8" stroke="#b3a88f" stroke-width="20"'), ("#d9c3cf", "path", "Heide", 'fill="#e0cdd6" stroke="#bfa3b2" stroke-width="20"')]
    ART += [(f, "path", "Felder und Äcker", f'fill="{f}" stroke="#c0b892" stroke-width="15"') for f in ("#e6e0bd", "#dde3c0", "#eae4c8", "#d9dfba")]
    p = re.findall(r"<path\b([^>]*)>", s); g = lambda a, k: (re.search(rf'\b{k}="([^"]*)"', a) or [0, ""])[1]
    def dazu(a, komm, attr): o.append(f'<!-- {komm} --><path d="{pfad(g(a, "d"), 1/LK, 0)}" {attr}/>')
    for f, _, k, attr in ART:
        if k: [dazu(a, k, attr) for a in p if g(a, "fill") == f and "stroke-opacity" not in a]
    [dazu(a, "Höhenlinien", f'fill="none" stroke="#b08a5e" stroke-width="{14 if g(a, "stroke-width") == "0.7" else 22}" stroke-opacity=".6"') for a in p if g(a, "fill") == "none" and g(a, "stroke") == "#b08a5e"]
    [dazu(a, "Ostsee, Lundsee und Flüsse", 'fill="#3d7fb0" fill-rule="evenodd" stroke="#17466c" stroke-width="6"') for a in p if g(a, "fill") == "#14509b" and g(a, "stroke") == "#0b3766"]
    [(dazu(a, "Bach am Bekhof", 'fill="none" stroke="#3d7fb0" stroke-width="1.1" vector-effect="non-scaling-stroke"'), dazu(a, "Bach am Bekhof", 'fill="none" stroke="#3d7fb0" stroke-width="3"')) for a in p if g(a, "stroke") == "#2f6fae"]
    [dazu(a, "Sandstrand", 'fill="#ecd9a0" fill-rule="evenodd"') for a in p if g(a, "fill") == "#ffd400"]
    schloss = (423.7, 527.2)                                     # Schloßwerder ist auf der Landschaftskarte vergrößert; hier gilt das Blatt in echter Größe (Simon, 30.12.2026)
    for a in p:
        if g(a, "fill") not in ("#7fcf88", "#d5e3cd"): continue
        t = [q for q in re.findall(r"M[^M]*", g(a, "d")) if not umfasst(re.findall(r"(-?[\d.]+),(-?[\d.]+)", q), schloss)]
        if t: o.append(f'<!-- Inseln --><path d="{pfad("".join(t), 1/LK, 0)}" fill="#dfe6c8" stroke="#17466c" stroke-width="6"/>')
    return o


def zusammen():
    R, H = json.loads(lies(WERK, "Strassenregister.json")), json.loads(lies(WERK, "Haltestellen.json")); o = []; w = o.append
    d = lambda z: pfad("M"+" L".join(f"{x},{y}" for x, y in z), n=0); lang = lambda z: sum(math.dist(a, b) for a, b in zip(z, z[1:]))
    x0, y0, b, h = VB; teile = []
    for t in blaetter():
        r, titel, s = ausschnitt(t); vor = f"b{len(teile)}_"; fein = 2 if t == "Schlosswerder" else 1
        w_ = [f"<!-- ==== {titel}, aus Gesamtkarte_{t}.svg ==== -->", f'<clipPath id="{vor}k"><rect x="{r[0]:.0f}" y="{r[1]:.0f}" width="{r[2]:.0f}" height="{r[3]:.0f}"/></clipPath><g id="Blatt_{t}" clip-path="url(#{vor}k)">'] + verdichte(s.replace('clip-path="url(#blatt)"', ""), vor, fein) + ["</g>"]
        teile.append((t, titel, r, w_))
    w("<!-- ==== Landschaft ==== -->"); w(f'<g id="Landschaft"><!-- Land --><rect x="{x0}" y="{y0}" width="{b}" height="{h}" fill="#f4eedb"/>'); o += landschaft(); w("</g>")
    # Straßen in echter Breite; darunter eine Linie, die in jeder Vergrößerung mindestens haarfein bleibt
    S = [(n, v) for n, v in R["strassen"].items() if v["ort"] == "Landkreis"]; rang = ["Wirtschaftsweg", "Landstraße (K)", "Landstraße (L)", "Bundesstraße", "Autobahn"]; S.sort(key=lambda x: rang.index(x[1]["art"]))
    F = {"Wirtschaftsweg": ("#8a6a45", "#cbb48e", .5), "Landstraße (K)": ("#8d7f5f", "#fff6d2", .6), "Landstraße (L)": ("#7d6a45", "#ffe07a", .9), "Bundesstraße": ("#8a5a10", "#ffc36a", 1.3), "Autobahn": ("#1f4f8f", "#7fa3cc", 1.6)}
    w("<!-- ==== Straßen zwischen den Orten, echte Breite; die dünne Linie darunter bleibt in jeder Vergrößerung sichtbar ==== -->"); w('<g id="Strassen" fill="none" stroke-linejoin="round" stroke-linecap="round">')
    for n, v in S:
        e, f, px = F[v["art"]]
        for z in v["verlauf"]: w(f'<path d="{d(z)}" stroke="{e}" stroke-width="{px}" vector-effect="non-scaling-stroke"/><path d="{d(z)}" stroke="{e}" stroke-width="{v["breite"]+1.6}"/>')
    for n, v in S:
        for z in v["verlauf"]: w(f'<!-- {n}, {v["art"]}, {v["breite"]} m breit, {lang(z)/1000:.1f} km{", "+v["zweck"] if v["zweck"] else ""} --><path d="{d(z)}" stroke="{F[v["art"]][1]}" stroke-width="{v["breite"]}"/>')
    w("</g>"); w('<!-- ==== Bahn ==== --><g id="Bahn" fill="none" stroke-linejoin="round">')
    for n, v in R["bahn"].items(): q = d(v["verlauf"]); w(f'<path d="{q}" stroke="{SCHWARZ}" stroke-width="1.1" vector-effect="non-scaling-stroke"/><path d="{q}" stroke="#b5ada0" stroke-width="9"/><!-- Bahn, {n}, {v["laenge"]/1000:.1f} km --><path d="{q}" stroke="{SCHWARZ}" stroke-width="3.2"/><path d="{q}" stroke="#d8d2c2" stroke-width="1.9" stroke-dasharray="3 2"/>')
    w("</g>"); w('<!-- ==== Fährlinien ==== --><g id="Faehren" fill="none" stroke="#cfe0ee" stroke-linejoin="round">')
    L = lies(HIER, "Gesamtkarte_Kreis_Linien.svg")
    for n, q in re.findall(r'<!-- ((?:Autofähre|Personenfähre|Seelinie|Skandinavienfähren)[^>]*?) --><path d="([^"]+)"', L): q = pfad(q, n=0); w(f'<path d="{q}" stroke-width=".8" stroke-dasharray="4 3" vector-effect="non-scaling-stroke"/><!-- {n.replace(" ,", ",")} --><path d="{q}" stroke-width="5" stroke-dasharray="30 20"/>')
    w("</g>")
    for t, titel, r, z in teile: o += z
    w("<!-- ==== Haltestellen zwischen den Orten, Bauwerke ==== -->"); w('<g id="Halte_und_Bauwerke" font-size="26" text-anchor="start" stroke-linejoin="round">')
    def innen(x, y): return any(r[0] <= x <= r[0]+r[2] and r[1] <= y <= r[1]+r[3] for _, _, r, _ in teile)
    halo = f'fill="{KON}" stroke="{PAPIER}" stroke-width="6" paint-order="stroke"'
    for h_ in H["haltestellen"]:
        if not innen(h_["x"], h_["y"]): w(f'<!-- Haltestelle {h_["ort"]}, {h_["name"]} --><circle cx="{h_["x"]}" cy="{h_["y"]}" r="9" fill="{PAPIER}" stroke="{ROT}" stroke-width="3"/><text x="{h_["x"]+16}" y="{h_["y"]+9}" {halo}>{h_["name"]}</text>')
    for v in R["bauwerke"]:
        if not innen(v["x"], v["y"]): w(f'<!-- {v["art"]} {v["name"]} --><circle cx="{v["x"]}" cy="{v["y"]}" r="7" fill="none" stroke="{KON}" stroke-width="2"/><text x="{v["x"]+16}" y="{v["y"]-9}" {halo}>{v["name"] if v["art"] != "Bahnübergang" else "Bahnübergang "+v["name"]}</text>')
    w("</g>")
    # Namen für die Übersicht: neben den Blättern, damit sie beim Hineingehen nichts verdecken
    belegt = []; T = lambda x, y, s, g, f=KON, e="", hal=True, rand=PAPIER: w(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{g}" text-anchor="middle" fill="{f}"'+(f' stroke="{rand}" stroke-width="{g*.18:.0f}" stroke-linejoin="round" paint-order="stroke"' if hal else "")+f"{e}>{s}</text>")
    w('<!-- ==== Namen in der Übersicht ==== --><g id="Namen">')
    for m in re.finditer(r'<text x="([\d.]+)" y="([\d.]+)" font-size="(\d+)"([^>]*)>([^<]+)</text>', lies(HIER, "Orte", "Landschaftskarte.svg")):
        x, y, s = float(m[1]), float(m[2]), m[5]
        if x > 1040 or y > 1125 or not re.search("Ostsee|Wittsand|Lundsee|Bardau|Osterau|Erlenbek|Steenbek|Krumme Au|Nordau|Lehne$|berg \\d|Vogelwerder|Flachland|Bergland", s): continue
        nass = "italic" in m[4] or s in ("Wittsand", "Vogelwerder"); T(x/LK, y/LK, s, 900 if s in ("Ostsee", "Lundsee") else 380, "#e3eef5" if nass else "#4f5f3a", ' font-style="italic"', rand="#3d7fb0" if nass else "#e6ebcf"); belegt.append((x/LK, y/LK-120, len(s)*200, 420))
    def frei(x, y, b_, h_): return not any(abs(x-(r[0]+r[2]/2)) < (b_+r[2])/2 and abs(y-(r[1]+r[3]/2)) < (h_+r[3])/2 for _, _, r, _ in teile) and not any(abs(x-u) < (b_+p)/2 and abs(y-v) < (h_+q)/2 for u, v, p, q in belegt)
    for t, titel, r, _ in sorted(teile, key=lambda x: -x[2][2]):
        if t in KNOTEN: continue
        gr = 900 if t in ("Reetum", "Nesborg") else 230 if t.startswith(("Hof_", "THW")) else 300 if t in ("Schlosswerder", "Fischerwerder") or t.startswith("Camping") else 600
        n_ = titel.split(", ")[-1]; b_, mx, my = len(n_)*gr*.55, r[0]+r[2]/2, r[1]+r[3]/2   # erste freie Stelle: oben, unten, rechts, links, dann weiter weg
        orte = [q for k in (0, 1, 2, 3) for v in (0, -.5, .5) for q in ((mx+v*r[2], r[1]-gr*(.7+k)), (mx+v*r[2], r[1]+r[3]+gr*(.7+k)), (r[0]+r[2]+b_/2+gr*(.4+k), my+v*r[3]), (r[0]-b_/2-gr*(.4+k), my+v*r[3]))]
        x, y = next((q for q in orte if frei(*q, b_, gr*1.1)), orte[0]); belegt.append((x, y, b_, gr*1.1))
        T(x, y+gr*.35, n_, gr, "#5a3521" if t.startswith("Hof_") else ROT, "" if t.startswith("Hof_") else ' font-weight="bold"')
    for n, v in S:                                               # Straßennummern neben der Straße
        if v["art"] == "Wirtschaftsweg": continue
        z = v["verlauf"][0]; L_ = lang(z); g = {"Autobahn": 330, "Bundesstraße": 300, "Landstraße (L)": 250, "Landstraße (K)": 150}[v["art"]]
        for k in range(max(1, round(L_/11000))):
            s_ = L_*(k+.5)/max(1, round(L_/11000))
            for p, q in zip(z, z[1:]):
                l = math.dist(p, q)
                if s_ <= l: break
                s_ -= l
            u = ((q[0]-p[0])/l, (q[1]-p[1])/l); u = u if u[1] < 0 or (u[1] == 0 and u[0] > 0) else (-u[0], -u[1]); x, y = p[0]+(q[0]-p[0])*s_/l-u[1]*g*1.1, p[1]+(q[1]-p[1])*s_/l+u[0]*g*.8
            if frei(x, y, len(n)*g*.65, g*1.2): belegt.append((x, y, len(n)*g*.65, g*1.2)); T(x, y+g*.35, n, g, F[v["art"]][0] if v["art"] == "Autobahn" else KON, ' font-weight="bold"')
    w("</g>")
    yl = y0+h; w(f'<!-- ==== Leiste ==== --><rect x="{x0}" y="{yl}" width="{b}" height="{LEI}" fill="{PAPIER}" stroke="{KON}" stroke-width="40"/>'); x = x0+700
    for f, e, br, s in ((F["Autobahn"][1], F["Autobahn"][0], 160, "Autobahn"), (F["Bundesstraße"][1], F["Bundesstraße"][0], 140, "Bundesstraße"), (F["Landstraße (L)"][1], F["Landstraße (L)"][0], 120, "Landstraße L"), (F["Landstraße (K)"][1], F["Landstraße (K)"][0], 90, "Landstraße K"), (None, SCHWARZ, 90, "Bahn"), (None, "#3d7fb0", 60, "Fähre"), ("#c9b48c", "#8a6a45", 60, "Forstweg")):
        w(f'<path d="M{x:.0f} {yl+1000}l900 0" stroke="{e}" stroke-width="{br+50}" fill="none"/>'+(f'<path d="M{x:.0f} {yl+1000}l900 0" stroke="{f}" stroke-width="{br}" fill="none"/>' if f else "")); w(f'<text x="{x+1050:.0f}" y="{yl+1130}" font-size="380" fill="{KON}">{s}</text>'); x += 1700+len(s)*205
    w(f'<text x="{x0+700}" y="{yl+2050}" font-size="380" fill="{KON}">1 Einheit = 1 Meter. Straßen in echter Breite, Orte und Höfe mit allen Hausnummern: hineinzoomen. Messen: Werkzeuge/plan.py</text>')
    x, y = x0+b-13500, yl+1500
    for k in range(5): w(f'<rect x="{x+k*2000}" y="{y}" width="2000" height="260" fill="{SCHWARZ if k % 2 == 0 else PAPIER}" stroke="{SCHWARZ}" stroke-width="30"/>')
    for k in (0, 2, 5): T(x+k*2000, y-200, f"{k*2}"+(" km" if k == 5 else ""), 420, hal=False)
    x += 12000; w(f'<!-- Nordpfeil --><path d="M{x} {yl+350}l300 1300l-300 -250l-300 250z" fill="{SCHWARZ}"/>'); T(x, yl+2300, "N", 620, SCHWARZ, ' font-weight="bold"', False)
    # Kopf zuletzt, weil die Klassen erst jetzt feststehen
    K = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {b} {h+LEI}" font-family="Georgia, \'Times New Roman\', serif">', "<title>Gesamtkarte der Lundharde – ganzer Kreis mit allen Orten</title>",
         f"<!-- Gesamtkarte der Lundharde, 1 Einheit = 1 m, ein Blatt für alles. Erzeugt von Gesamtkarte_Lundharde.py aus den Einzelblättern, nicht von Hand ändern. Quellen {pruefsumme()} -->",
         f"<!-- Palette: Land #f4eedb, Bergland #d6e0bf, Marsch #e6ebcf, Wasser #3d7fb0, Strand #ecd9a0, Inseln #dfe6c8, Schrift {KON}, Papier {PAPIER}; Orte wie auf ihren Blättern -->"]
    K += [f'<view id="{re.sub("^Hof_", "", t)}" viewBox="{r[0]:.0f} {r[1]:.0f} {r[2]:.0f} {r[3]:.0f}"/>' for t, _, r, _ in teile]
    K += ["<style>"+"".join(f".{k}{{{s}}}" for s, k in KL.items())+"</style>"]
    return "\n".join(K+o+["</svg>"])+"\n"


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--alles"]
    if "--alles" in sys.argv: subprocess.run([sys.executable, os.path.join(HIER, "Gesamtkarte_Verkehr.py")], check=True, stdout=subprocess.DEVNULL)
    s = zusammen(); z = a[0] if a else os.path.join(HIER, NAME); open(z, "w", encoding="utf-8").write(s); print(z, f"{len(s.encode())/1e6:.1f} MB,", len(blaetter()), "Blätter,", s.count("<text"), "Beschriftungen")
