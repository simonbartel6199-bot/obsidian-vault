#!/usr/bin/env python3
"""Ligen: Spielpläne aller Vereine und Ergebnisse der Profiligen und Pokale. Deterministisch.

Aufrufe im Ordner Werkzeuge:
  python3 ligen.py plaene 2026/27                       schreibt ../Bände/Ligaspielplaene_2026_27.md
  python3 ligen.py ergebnisse 2026/27 --bis "2026-12-17 17:45"
        schreibt ergebnisse_2026_27.json und ../Erzählgrundlagen/Sportchronik_Firbrook.md (Teil unter der Kopfzeile);
        gewertet wird jedes Spiel, das zu diesem Zeitpunkt zu Ende ist (ohne Uhrzeit: bis zum Ende des Tages)
  python3 ligen.py blatt 2026/27 --ab "2026-12-17 17:45" [--tage 7]
        druckt die Spiele der Vereine aus dem Tal ab diesem Zeitpunkt mit vorgeschlagenem Verlauf (für sport.py)

Vereine aus dem Tal (TAL): jedes Spiel bekommt einen vollständigen Verlauf (Tore mit Minute und Schütze aus dem
Kader im Vereinsbuch, Zwischenstände). Festlegungen aus der Geschichte (Tabelle „Aus der Geschichte“ im Kopf der
Sportchronik) gelten immer; das Werkzeug sucht den ersten Verlauf, der zu allen passt, und meldet, was nicht passt.

Neue Saison: erst die Spielpläne erzeugen (python3 spielplan_fussball.py 2028, dann handball, dann eishockey), danach ligen.py plaene.
Stärke der Vereine: ligen_staerke.json. Jedes Spiel hat einen eigenen festen Zufallswert (Saison, Wettbewerb, Spiel),
deshalb ändern sich gespielte Ergebnisse nicht, wenn später weitergerechnet wird."""
import json, sys, os, re, math, random, hashlib, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sport_gemeinsam as SG

def _zellen(z):
    """Tabellenzeile in Zellen; ein geschützter Strich \\| (Link mit Anzeigetext) trennt nicht."""
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z)]


HIER = os.path.dirname(os.path.abspath(__file__))
BAENDE = os.path.join(HIER, "..", "Bände")
ERZ = os.path.join(HIER, "..", "Erzählgrundlagen")
ST = json.load(open(os.path.join(HIER, "ligen_staerke.json"), encoding="utf-8"))
WT = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
# Schlüssel, Sportart, Name, Datei, Feld, Art
LIGEN = [("nfl", "Fußball", "NFL, Männer", "fussball", "nfl", "fb"),
         ("wfc", "Fußball", "WFC, Frauen", "fussball", "wfc", "fb"),
         ("frauen", "Handball", "NHL, Frauen", "handball", "frauen", "hb"),
         ("maenner", "Handball", "NHL, Männer", "handball", "maenner", "hb"),
         ("mlh", "Eishockey", "MLH", "eishockey", "spiele", "ih")]
PUNKTE = {"fb": "3 für einen Sieg, 1 für ein Unentschieden", "hb": "2:0 für einen Sieg, 1:1 für ein Unentschieden",
          "ih": "2 für einen Sieg, 1 für eine Niederlage nach Verlängerung oder Penaltyschießen"}

def rng(*teile):
    return random.Random(int(hashlib.sha256("|".join(map(str, teile)).encode()).hexdigest()[:12], 16))

def staerke(key, team):
    for i, stufe in enumerate(ST.get(key, [])):
        if team in stufe:
            return [1.0, 0.55, 0.2, -0.2][i] + rng("staerke", key, team).uniform(-0.18, 0.18)
    return -0.6 + rng("staerke", key, team).uniform(-0.15, 0.15)   # Regionalligisten im Pokal

def pois(r, l):
    L = math.exp(-l); k = 0; p = 1.0
    while True:
        p *= r.random()
        if p < L: return k
        k += 1

def spiel(art, sa, sb, r, ko=False, neutral=False):
    d = sa - sb; hv = 0 if neutral else 1
    if art == "fb":
        x = pois(r, (1.3 + 0.15 * hv) * math.exp(0.55 * d)); y = pois(r, (1.3 - 0.2 * hv) * math.exp(-0.55 * d))
        if ko and x == y:
            x += pois(r, 0.35 * math.exp(0.4 * d)); y += pois(r, 0.35 * math.exp(-0.4 * d))
            if x == y:
                a = 4 + r.randrange(2); w = r.random() < 1 / (1 + math.exp(-0.8 * d))
                return x, y, f"n. E. {a}:{a - 1}" if w else f"n. E. {a - 1}:{a}"
            return x, y, "n. V."
        return x, y, ""
    if art == "hb":
        x = round(r.gauss(28 + 1.2 * hv + 3.0 * d, 3.3)); y = round(r.gauss(28 - 3.0 * d, 3.3))
        if ko and x == y:
            x += round(r.gauss(4, 1.5)); y += round(r.gauss(4, 1.5))
            if x == y:
                w = r.random() < 1 / (1 + math.exp(-0.8 * d))
                return x, y, "n. 7m 4:3" if w else "n. 7m 3:4"
            return x, y, "n. V."
        return x, y, ""
    x = pois(r, 3.05 * math.exp(0.22 * d)); y = pois(r, 2.8 * math.exp(-0.22 * d)); note = ""
    if x == y:
        note = "n. P." if r.random() < 0.45 else "n. V."
        if r.random() < 1 / (1 + math.exp(-1.2 * d - 0.1)): x += 1
        else: y += 1
    elif abs(x - y) == 1 and r.random() < 0.3:
        note = "n. P." if r.random() < 0.45 else "n. V."
    return x, y, note

def zeit_mlh(datum):
    return "16:00" if dt.date.fromisoformat(datum).weekday() == 6 else "19:30"

def laden(saison):
    out = {}
    for key, sport, name, datei, feld, art in LIGEN:
        d = json.load(open(os.path.join(HIER, f"spielplan_{datei}.json"), encoding="utf-8"))
        if saison not in d: raise SystemExit(f"Saison {saison} fehlt in spielplan_{datei}.json")
        g = [dict(x) for x in d[saison][feld]]
        for x in g:
            x.setdefault("zeit", zeit_mlh(x["datum"]))
            x["tag"] = WT[dt.date.fromisoformat(x["datum"]).weekday()]
        out[key] = sorted(g, key=lambda x: (x["spieltag"], x["datum"], x["zeit"]))
    return out

def datum(d):
    d = dt.date.fromisoformat(d); return f"{WT[d.weekday()]} {d.day:02d}.{d.month:02d}.{d.year}"


# ---------- Vereine aus dem Tal: Kader, Verlauf, Festlegungen ----------
TAL = {"nfl": "Firbrook Athletic 1900", "wfc": "Firbrook Athletic", "frauen": "Firbrook HK", "maenner": "Firbrook HK",
       "mlh": "Candlewick HC"}
KADER_QUELLE = {"nfl": ("Vereinsbuch_Fussball.md", "## Kapitel 8 · Kader"),
                "wfc": ("Vereinsbuch_Fussball.md", "## Kapitel 13 · Die Frauenmannschaft"),
                "frauen": ("Vereinsbuch_Handball.md", "## Kapitel 8 · Die Frauen: Kader"),
                "maenner": ("Vereinsbuch_Handball.md", "## Kapitel 13 · Die Männer"),
                "mlh": ("Vereinsbuch_Eishockey.md", "## Kapitel 8 · Kader")}
DAUER = {"fb": 115, "hb": 100, "ih": 145}          # Minuten vom Anstoß bis zum Abpfiff, mit Pausen
VERL = {"fb": 35, "hb": 25, "ih": 20}               # dazu bei Verlängerung, Elfmeter, Siebenmeter, Penaltys
_KADER = {}

def kader(key):
    if key in _KADER: return _KADER[key]
    datei, kopf = KADER_QUELLE[key]; txt = open(os.path.join(BAENDE, datei), encoding="utf-8").read()
    i = txt.find(kopf); out = []
    if i >= 0:
        teil = txt[i + len(kopf):]; j = teil.find("\n## "); teil = teil[:j] if j >= 0 else teil
        label = ""; spalten = None
        for l in teil.split("\n"):
            if re.fullmatch(r"\*\*[^*|]+\*\*\s*", l.strip()): label = l.strip().strip("*")
            if l.startswith("| Nr."): spalten = [x.strip() for x in _zellen(l.strip().strip("|"))]; continue
            if l.startswith("|") and spalten and re.match(r"^\|\s*\d+\s*\|", l):
                c = [x.strip() for x in _zellen(l.strip().strip("|"))]
                name = re.sub(r"\(.*?\)", "", c[1]).replace("*", "").strip()
                pos = c[spalten.index("Position")] if "Position" in spalten and spalten.index("Position") < len(c) else label
                out.append((name, pos))
            elif not l.startswith("|"): spalten = None if l.strip() else spalten
    _KADER[key] = out
    return out

def gewicht(art, pos):
    p = pos.lower()
    if "torh" in p or "torwart" in p or p.strip() in ("tor", "torhüterin"): return 0.03 if art != "ih" else 0.0
    if art == "fb":
        if "stürm" in p or "sturm" in p or "angriff" in p or "flügel" in p: return 3.5
        if "mittelfeld" in p: return 1.6
        if "verteidig" in p or "abwehr" in p or "libero" in p: return 0.6
        return 1.0
    if art == "hb":
        if "rückraum" in p: return 2.0
        if "kreis" in p: return 1.8
        if "außen" in p: return 1.7
        return 1.4
    if "verteidig" in p: return 0.5
    return 1.8

def schuetze(art, key, r):
    k = kader(key)
    if not k: return None
    w = [gewicht(art, p) * rng("spielerfaktor", key, n).uniform(0.4, 1.8) ** 2 for n, p in k]
    if sum(w) <= 0: return None
    return r.choices([n for n, _ in k], weights=w)[0]

def minute_aus_zeit(art, d):
    """Spielminute aus Minuten seit dem Anstoß (Pausen eingerechnet)."""
    if art == "fb":
        if d <= 47: return min(d, 45)
        if d <= 63: return 45
        return min(45 + d - 63, 90 if d <= 113 else 120)
    if art == "hb":
        if d <= 42: return d * 30 / 42
        if d <= 57: return 30
        return min(30 + (d - 57) * 30 / 42, 60 if d <= 100 else 70)
    for k, start in enumerate((0, 53, 106)):
        if d <= start + 35: return 20 * k + max(0, d - start) * 20 / 35
        if k < 2 and d < start + 53: return 20 * (k + 1)
    return 60 if d <= 145 else 65

def verlauf(art, key, heim, gast, x, y, note, r):
    """Tore [(Minute, 'h'/'g', Schütze oder None)], passend zu Ergebnis und Vermerk."""
    tal_h = heim == TAL.get(key); tal_g = gast == TAL.get(key)
    lang = {"fb": 90, "hb": 60, "ih": 60}[art]; tore = []
    def setzen(nh, ng, von, bis):
        if art == "hb":   # Handball: Tore gleichmäßiger über das Spiel verteilt
            gleich = lambda n: [min(bis, von + int((i + r.uniform(0.1, 0.9)) * (bis - von + 1) / n)) for i in range(n)]
            paare = [(m, "h") for m in gleich(nh)] + [(m, "g") for m in gleich(ng)]
        else:
            paare = [(r.randint(von, bis), "h") for _ in range(nh)] + [(r.randint(von, bis), "g") for _ in range(ng)]
        for m, s in sorted(paare):
            tal = (s == "h" and tal_h) or (s == "g" and tal_g)
            tore.append((m, s, schuetze(art, key, r) if tal else None))
    if art in ("fb", "hb") and note:
        if note.startswith("n. V."):
            x0 = y0 = r.randint(0, min(x, y)) if art == "fb" else r.randint(max(0, min(x, y) - 8), min(x, y))
        else: x0 = y0 = min(x, y) if art == "fb" else r.randint(max(0, min(x, y) - 8), min(x, y))
        setzen(x0, y0, 1, lang); setzen(x - x0, y - y0, lang + 1, lang + (30 if art == "fb" else 10))
    elif art == "ih" and note:
        hw = x > y; setzen(x - (1 if hw else 0), y - (0 if hw else 1), 1, 60)
        if note == "n. V.":
            s = "h" if hw else "g"; tal = (s == "h" and tal_h) or (s == "g" and tal_g)
            tore.append((r.randint(61, 65), s, schuetze(art, key, r) if tal else None))
    else:
        setzen(x, y, 1, lang)
    return sorted(tore, key=lambda t: t[0])

def stand(tore, m):
    return (sum(1 for t in tore if t[0] <= m and t[1] == "h"), sum(1 for t in tore if t[0] <= m and t[1] == "g"))

def pruefen(art, key, g, x, y, note, tore, fests):
    """Leere Liste, wenn alle Festlegungen passen; sonst die nicht passenden."""
    falsch = []
    for f in fests:
        for teil in [t.strip() for t in re.split(r";|\n", f["was"]) if t.strip()]:
            tl = teil.lower(); ok = True
            m_min = re.search(r"(\d{1,3})\.\s*minute|minute\s*(\d{1,3})", tl)
            mm = int(m_min[1] or m_min[2]) if m_min else None
            if mm is None and f["uhrzeit"] and g.get("anstoss"):
                d = (dt.datetime.combine(f["datum"], f["uhrzeit"]) - g["anstoss"]).total_seconds() / 60
                mm = minute_aus_zeit(art, max(0, d))
            sc = re.search(r"(\d{1,2})\s*:\s*(\d{1,2})", tl)
            if tl.startswith("endstand") or (sc and mm is None and "halbzeit" not in tl and "drittel" not in tl):
                ok = sc and (x, y) == (int(sc[1]), int(sc[2]))
                for v in ("n. v.", "n. e.", "n. p.", "n. 7m"):
                    if v in tl: ok = ok and note.lower().startswith(v)
            elif "halbzeit" in tl and sc:
                ok = stand(tore, 45 if art == "fb" else 30) == (int(sc[1]), int(sc[2]))
            elif "drittel" in tl and sc:
                n = re.search(r"(\d)\.\s*drittel", tl); n = int(n[1]) if n else 1
                ok = stand(tore, 20 * n) == (int(sc[1]), int(sc[2]))
            elif tl.startswith("tor ") or tl.startswith("tor:"):
                name = re.sub(r"(in der )?\d{1,3}\.\s*minute|minute\s*\d+", "", teil[4:]).strip(" :,")
                treffer = [t for t in tore if t[2] and name.lower() in t[2].lower() and (mm is None or t[0] <= mm)]
                if m_min: treffer = [t for t in treffer if abs(t[0] - mm) <= 1]
                ok = bool(treffer)
            elif sc and mm is not None:
                ok = stand(tore, mm) == (int(sc[1]), int(sc[2]))
            else:
                falsch.append(f"nicht lesbar: „{teil}“"); continue
            if not ok: falsch.append(teil)
    return falsch

FEST = None
def fests_fuer(g):
    global FEST
    if FEST is None: FEST = SG.festlegungen("Sportchronik_Firbrook.md")
    d = dt.date.fromisoformat(g["datum"]); w = SG.woerter(g["heim"] + " " + g["gast"])
    return [f for f in FEST if f["datum"] == d and len(SG.woerter(f["spiel"]) & w) >= 2]

HINWEISE = []
def austragen(art, key, g, ident, sa, sb, ko=False, neutral=False):
    """Ergebnis eines Spiels; bei Vereinen aus dem Tal mit Verlauf und Festlegungen."""
    x, y, note = spiel(art, sa, sb, rng(*ident), ko=ko, neutral=neutral)
    if TAL.get(key) not in (g["heim"], g["gast"]): return x, y, note, None
    fs = fests_fuer(g)
    namen = [n.lower() for n, _ in kader(key)]
    for f in fs:
        for teil in re.split(r";|\n", f["was"]):
            m = re.match(r"\s*tor[ :]+(.+)", teil, re.I)
            if m:
                nm = re.sub(r"(in der )?\d{1,3}\.\s*minute|minute\s*\d+", "", m[1], flags=re.I).strip(" :,").lower()
                if nm and not any(nm in n for n in namen):
                    HINWEISE.append(f"{datum(g['datum'])} {g['heim']} – {g['gast']}: „{m[1].strip()}“ steht nicht im Kader von {TAL[key]}")
    tore = verlauf(art, key, g["heim"], g["gast"], x, y, note, rng(*ident, "verlauf", 0))
    if not fs: return x, y, note, dict(tore=tore, fest=[])
    for k in range(0, 6000):
        if k:
            x, y, note = spiel(art, sa, sb, rng(*ident, "alt", k), ko=ko, neutral=neutral)
            tore = verlauf(art, key, g["heim"], g["gast"], x, y, note, rng(*ident, "verlauf", k))
        if not pruefen(art, key, g, x, y, note, tore, fs):
            return x, y, note, dict(tore=tore, fest=fs)
    x, y, note = spiel(art, sa, sb, rng(*ident), ko=ko, neutral=neutral)
    tore = verlauf(art, key, g["heim"], g["gast"], x, y, note, rng(*ident, "verlauf", 0))
    HINWEISE.append(f"{datum(g['datum'])} {g['heim']} – {g['gast']}: kein Verlauf passt zu „" +
                    "; ".join(f["was"] for f in fs) + "“; gerechnet ohne Festlegung")
    return x, y, note, dict(tore=tore, fest=[])

def anstoss(g):
    return dt.datetime.combine(dt.date.fromisoformat(g["datum"]), SG.zeit_lesen(g["zeit"]))

def ende(art, g, note=""):
    return g["anstoss"] + dt.timedelta(minutes=DAUER[art] + (VERL[art] if note else 0))

def verlauf_text(art, g, v, mit_kopf=True):
    tore = v["tore"]; s = []
    if art == "fb":
        hz = stand(tore, 45); s.append(f"Halbzeit {hz[0]}:{hz[1]}")
        h = g_ = 0
        for m, seite, n in tore:
            h += seite == "h"; g_ += seite == "g"
            s.append(f"{m if m <= 90 else m}. {n + ' ' if n else ''}{h}:{g_}")
    elif art == "hb":
        for m in (10, 20, 30, 40, 50, 60):
            st = stand(tore, m); s.append(("Halbzeit " if m == 30 else f"{m}. ") + f"{st[0]}:{st[1]}")
        werfer = {}
        for _, _, n in tore:
            if n: werfer[n] = werfer.get(n, 0) + 1
        if werfer: s.append(("beste Werferinnen: " if g.get("frauen") else "beste Werfer: ") + ", ".join(f"{n} {k}" for n, k in sorted(werfer.items(), key=lambda kv: -kv[1])[:3]))
    else:
        dr = [stand(tore, 20), stand(tore, 40), stand(tore, 60)]
        s.append("Drittel " + ", ".join(f"{a}:{b}" for a, b in dr))
        h = g_ = 0
        for m, seite, n in tore:
            h += seite == "h"; g_ += seite == "g"
            s.append(f"{m}. {n + ' ' if n else ''}{h}:{g_}")
    erg = f"{g['x']}:{g['y']}{' ' + g['note'] if g['note'] else ''}"
    kopf = f"**{datum(g['datum'])}, {g['zeit']} Uhr · {g['heim']} – {g['gast']} {erg}**" if mit_kopf else ""
    fest = ""
    if v["fest"]:
        fest = " · *aus der Geschichte: " + "; ".join(f["was"] + (f" (Kapitel {f['kapitel']})" if f["kapitel"] else "") for f in v["fest"]) + "*"
    return (kopf + " · " if kopf else "") + " · ".join(s) + fest

# ---------- Spielpläne ----------
def plaene(saison):
    P = laden(saison); s = []
    s.append(f"# Ligaspielpläne {saison}\n")
    s.append("**Kennzeichnung:** *(Entwurf)* bis zur Bestätigung, *(offen)* für Ungeklärtes.\n")
    s.append("*Spiele der Vereine aus Firbrook mit Ort und Besonderem: [[Spielplaene|Spielpläne]] · Ligen und Vereine: [[Ligenband]] · Ergebnisse: [[Sportchronik_Firbrook|Sportchronik]]*\n")
    s.append("**Erzeugt** von `Werkzeuge/ligen.py` aus den Spielplänen der Werkzeuge (`spielplan_fussball.py`, `spielplan_handball.py`, `spielplan_eishockey.py`); nicht von Hand ändern, sondern das Werkzeug neu laufen lassen.\n")
    s.append(f"**Zweck:** alle Spiele der Saison {saison} in den Profiligen, in denen Vereine aus Firbrook spielen, Spieltag für Spieltag. Wer gegen wen spielt, an welchem Tag und um wie viel Uhr.\n")
    s.append("**Gliederung:** " + " · ".join(f"{i} {sp} · {nm}" for i, (k, sp, nm, *_ ) in enumerate(LIGEN, 1)) + ".\n")
    for i, (key, sport, name, *_x) in enumerate(LIGEN, 1):
        s.append("---\n"); s.append(f"## {i} · {sport} · {name}\n")
        s.append("| Spieltag | Tag | Datum | Zeit | Heim | Gast |"); s.append("|---|---|---|---|---|---|")
        for g in P[key]:
            s.append(f"| {g['spieltag']} | {g['tag']} | {datum(g['datum'])[3:]} | {g['zeit']} | {g['heim']} | {g['gast']} |")
        s.append("")
    f = os.path.join(BAENDE, f"Ligaspielplaene_{saison.replace('/', '_')}.md")
    open(f, "w", encoding="utf-8").write("\n".join(s)); print("geschrieben:", os.path.relpath(f, HIER))

# ---------- Ergebnisse ----------
def tabelle(games, art, teams):
    T = {t: dict(sp=0, s=0, u=0, n=0, ov=0, gf=0, ga=0, pt=0) for t in teams}
    for g in games:
        if "x" not in g: continue
        for t, f, c in ((g["heim"], g["x"], g["y"]), (g["gast"], g["y"], g["x"])):
            R = T[t]; R["sp"] += 1; R["gf"] += f; R["ga"] += c
            if f > c: R["s"] += 1; R["pt"] += 3 if art == "fb" else 2
            elif f == c: R["u"] += 1; R["pt"] += 1
            elif art == "ih" and g["note"]: R["ov"] += 1; R["pt"] += 1
            else: R["n"] += 1
    return sorted(T.items(), key=lambda kv: (-kv[1]["pt"], -(kv[1]["gf"] - kv[1]["ga"]), -kv[1]["gf"], -kv[1]["s"], kv[0]))

def pokaltermine(titel, saison):
    txt = open(os.path.join(BAENDE, "Spielplaene.md"), encoding="utf-8").read()
    y = saison[:4]; i = txt.find(f"Saison {saison}")
    if i < 0: return []
    j = txt.find(f"#### {titel}", i)
    if j < 0: return []
    rows = []
    for l in txt[j:].split("\n")[4:]:
        if not l.startswith("|"): break
        c = [x.strip() for x in _zellen(l.strip("|"))]
        m2 = re.findall(r"(\d\d)\.", c[2]); yy = re.search(r"(\d{4})", c[2]).group(1); mm = m2[-1]
        tage = [dt.date(int(yy), int(mm), int(t)) for t in m2[:-1]]
        rows.append((c[0], tage))
    return rows

def founders(saison, nfl_teams, bis):
    rounds = pokaltermine("Founders' Cup", saison)
    if not rounds: return None
    R = rng("founders", saison, "feld")
    nord = sorted(R.sample(ST["regionalliga"]["Nord"], 8)); sued = sorted(R.sample(ST["regionalliga"]["Süd"], 8))
    regio = set(nord + sued); feld = list(nfl_teams) + nord + sued; spiele = []
    for nr, (rname, tage) in enumerate(rounds):
        if dt.datetime.combine(tage[0], dt.time(20, 30)) > bis: break
        r = rng("founders", saison, "los", nr); r.shuffle(feld); neu = []; voll = True
        for k in range(0, len(feld), 2):
            a, b = feld[k], feld[k + 1]
            if b in regio and a not in regio: a, b = b, a
            neutral = rname == "Finale"
            tag = tage[k // 2 % len(tage)]
            g = dict(runde=rname, datum=tag.isoformat(), zeit="20:30", heim=a, gast=b); g["anstoss"] = anstoss(g)
            if g["anstoss"] > bis: voll = False; continue
            x, y, note, v = austragen("fb", "nfl", g, ("founders", saison, rname, a, b), staerke("nfl", a), staerke("nfl", b), ko=True, neutral=neutral)
            if ende("fb", g, note) > bis: voll = False; continue
            w = a if (x > y or (x == y and note.startswith("n. E.") and int(note.split()[-1].split(":")[0]) > int(note.split()[-1].split(":")[1]))) else b
            g.update(x=x, y=y, note=note)
            if v: g["verlauf"] = v
            spiele.append(g); neu.append(w)
        if not voll: break
        feld = neu
    return dict(nord=nord, sued=sued, spiele=spiele)

def pokal_zeit(rname, key, k):
    if "Halbfinale" in rname: return (["11:30", "14:15"] if key == "frauen" else ["17:00", "19:45"])[k % 2]
    if "Platz 3" in rname:
        return (["11:00", "16:00"] if key == "frauen" else ["13:30", "18:30"])[k % 2]
    return "19:30"

def nhl_pokal(saison, games, bis):
    rounds = pokaltermine("Pokal, Frauen und Männer", saison)
    if not rounds: return None
    conf = ST["nhl_conferences"]; out = {}; verlierer = []
    for key in ("frauen", "maenner"):
        sp = []; weiter = []; verlierer = []
        for nr, (rname, tage) in enumerate(rounds):
            tag = tage[0]
            if dt.datetime.combine(tag, dt.time(11, 0)) > bis: break
            vor = [g for g in games[key] if dt.date.fromisoformat(g["datum"]) < tag]
            tab = dict(tabelle(vor, "hb", [t for c in conf.values() for t in c]))
            rang = {c: sorted(ts, key=lambda t: (-tab[t]["pt"], -(tab[t]["gf"] - tab[t]["ga"]), t)) for c, ts in conf.items()}
            C = list(conf)
            if nr == 0:
                paare = [(rang[C[i]][2], rang[C[(i + 1) % 4]][3]) for i in range(4)]
            elif nr == 1:
                zweite = [rang[c][1] for c in C]; w = weiter[:]; rng("nhlpokal", saison, key, nr).shuffle(w)
                paare = list(zip(zweite, w))
            elif rname.startswith("Viertel"):
                feld = [rang[c][0] for c in C] + weiter; rng("nhlpokal", saison, key, nr).shuffle(feld)
                paare = [(feld[k], feld[k + 1]) for k in range(0, 8, 2)]
            elif "Halbfinale" in rname:
                feld = weiter[:]; rng("nhlpokal", saison, key, nr).shuffle(feld)
                paare = [(feld[0], feld[1]), (feld[2], feld[3])]
            else:
                paare = [(weiter[0], weiter[1])]
                if verlierer: paare.insert(0, (verlierer[0], verlierer[1]))
            neu = []; verlierer = []; voll = True
            for k, (a, b) in enumerate(paare):
                neutral = "Final Four" in rname
                titel = rname
                if "Platz 3" in rname and len(paare) == 2: titel = "Spiel um Platz 3" if k == 0 else "Finale"
                g = dict(runde=titel, datum=tag.isoformat(), zeit=pokal_zeit(rname, key, k), heim=a, gast=b, frauen=key == "frauen"); g["anstoss"] = anstoss(g)
                if g["anstoss"] > bis: voll = False; continue
                x, y, note, v = austragen("hb", key, g, ("nhlpokal", saison, key, rname, a, b), staerke(key, a), staerke(key, b), ko=True, neutral=neutral)
                if ende("hb", g, note) > bis: voll = False; continue
                if x > y or note.endswith("4:3"): w, l = a, b
                else: w, l = b, a
                g.update(x=x, y=y, note=note)
                if v: g["verlauf"] = v
                sp.append(g)
                if not (len(paare) == 2 and "Platz 3" in rname and k == 0): neu.append(w)
                verlierer.append(l)
            if not voll: break
            weiter = neu
        out[key] = sp
    return out

def rechnen(saison, bis):
    """Alle Ergebnisse bis zum Zeitpunkt bis (datetime); Spiele, die dann noch laufen, zählen nicht."""
    global FEST
    FEST = None; HINWEISE.clear(); P = laden(saison)
    art_von = {key: art for key, *_x, art in LIGEN}
    for key, sport, name, datei, feld, art in LIGEN:
        for g in P[key]:
            g["anstoss"] = anstoss(g)
            if g["anstoss"] > bis: continue
            if key in ("wfc", "frauen"): g["frauen"] = True
            x, y, note, v = austragen(art, key, g, (saison, key, g["spieltag"], g["heim"], g["gast"]), staerke(key, g["heim"]), staerke(key, g["gast"]))
            if ende(art, g, note) <= bis:
                g.update(x=x, y=y, note=note)
                if v: g["verlauf"] = v
    nfl_teams = sorted({g["heim"] for g in P["nfl"]})
    fc = founders(saison, nfl_teams, bis); nhlp = nhl_pokal(saison, P, bis)
    # Festlegungen, die keinem Spiel zugeordnet werden konnten
    alle = [g for key in P for g in P[key]] + (fc["spiele"] if fc else []) + [g for k in (nhlp or {}) for g in nhlp[k]]
    for f in FEST or []:
        if f["datum"] <= bis.date() and not any(f in (g.get("verlauf") or {}).get("fest", []) for g in alle) \
                and not any(f["spiel"] in h or f["was"] in h for h in HINWEISE) \
                and not any(g.get("anstoss") and g["anstoss"] > bis and dt.date.fromisoformat(g["datum"]) == f["datum"]
                            and len(SG.woerter(f["spiel"]) & SG.woerter(g["heim"] + " " + g["gast"])) >= 2 for g in alle):
            HINWEISE.append(f"Festlegung ohne passendes Spiel: {f['datum'].strftime('%d.%m.%Y')} „{f['spiel']}“: {f['was']}")
    return P, fc, nhlp

def stand_text(bis):
    t = "" if bis.time() == dt.time(23, 59) else f", {bis.strftime('%H:%M')} Uhr"
    return f"alle Spiele bis {datum(bis.date().isoformat())}{t}"

def ergebnisse(saison, bis):
    bis = SG.zeitpunkt_lesen(bis) if isinstance(bis, str) else bis
    erg, fc, nhlp = rechnen(saison, bis)
    sauber = lambda o: {k: v for k, v in o.items() if k not in ("anstoss", "frauen")}
    json.dump(dict(saison=saison, bis=bis.isoformat(timespec="minutes"),
                   ligen={k: [sauber(g) for g in v] for k, v in erg.items()},
                   founders=dict(fc, spiele=[sauber(g) for g in fc["spiele"]]) if fc else None,
                   nhl_pokal={k: [sauber(g) for g in v] for k, v in nhlp.items()} if nhlp else None),
              open(os.path.join(HIER, f"ergebnisse_{saison.replace('/', '_')}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=str)
    teil = [f"# Saison {saison}\n", f"*Stand: {stand_text(bis)}.*\n"]
    if HINWEISE:
        teil.append("**Hinweise zu den Festlegungen:**\n"); teil += [f"- {h}" for h in HINWEISE]; teil.append("")
    for i, (key, sport, name, datei, feld, art) in enumerate(LIGEN, 1):
        gs = [g for g in erg[key] if "x" in g]
        teams = sorted({g["heim"] for g in erg[key]})
        voll = [s for s in sorted({g["spieltag"] for g in erg[key]}) if all("x" in g for g in erg[key] if g["spieltag"] == s)]
        last = max(voll) if voll else 0
        teil_ = any("x" in g for g in erg[key] if g["spieltag"] == last + 1)
        stand_ = f"Stand Spieltag {last}" + (f", Spieltag {last + 1} noch nicht ganz gespielt" if teil_ else "")
        teil.append("---\n"); teil.append(f"## {i} · {sport} · {name}\n")
        teil.append(f"### Tabelle *({stand_})*\n")
        if art == "ih": teil += ["| Platz | Verein | Sp. | S | N n. V./P. | N | Tore | Diff. | Punkte |", "|---|---|---|---|---|---|---|---|---|"]
        else: teil += ["| Platz | Verein | Sp. | S | U | N | Tore | Diff. | Punkte |", "|---|---|---|---|---|---|---|---|---|"]
        for j, (t, R) in enumerate(tabelle(gs, art, teams), 1):
            mid = R["ov"] if art == "ih" else R["u"]
            pk = f"{R['pt']}:{2 * R['sp'] - R['pt']}" if art == "hb" else str(R["pt"])
            teil.append(f"| {j} | {t} | {R['sp']} | {R['s']} | {mid} | {R['n']} | {R['gf']}:{R['ga']} | {R['gf'] - R['ga']:+d} | {pk} |")
        teil.append("\n### Ergebnisse\n")
        teil += ["| Datum | Uhrzeit | Spieltag | Heim | Gast | Ergebnis |", "|---|---|---|---|---|---|"]
        for g in sorted(gs, key=lambda g: (g["datum"], g["zeit"], g["heim"])):
            teil.append(f"| {datum(g['datum'])} | {g['zeit']} | {g['spieltag']} | {g['heim']} | {g['gast']} | {g['x']}:{g['y']}{' ' + g['note'] if g['note'] else ''} |")
        tal = [g for g in sorted(gs, key=lambda g: (g["datum"], g["zeit"])) if g.get("verlauf")]
        if tal:
            teil.append(f"\n### Spielverläufe {TAL[key]}\n")
            teil += [f"- {verlauf_text(art, g, g['verlauf'])}" for g in tal]
        teil.append("")
    n = len(LIGEN)
    if fc:
        n += 1; teil.append("---\n"); teil.append(f"## {n} · Fußball · Founders' Cup\n")
        teil.append(f"*Regionalligisten im Feld: Division Nord {', '.join(fc['nord'])}; Division Süd {', '.join(fc['sued'])}.*\n")
        teil += ["| Datum | Runde | Heim | Gast | Ergebnis |", "|---|---|---|---|---|"]
        for g in fc["spiele"]:
            teil.append(f"| {datum(g['datum'])} | {g['runde']} | {g['heim']} | {g['gast']} | {g['x']}:{g['y']}{' ' + g['note'] if g['note'] else ''} |")
        tal = [g for g in fc["spiele"] if g.get("verlauf")]
        if tal: teil.append(""); teil += [f"- {verlauf_text('fb', g, g['verlauf'])}" for g in tal]
        teil.append("")
    if nhlp:
        for key, nm in (("frauen", "Frauen"), ("maenner", "Männer")):
            n += 1; teil.append("---\n"); teil.append(f"## {n} · Handball · Pokal der NHL, {nm}\n")
            teil += ["| Datum | Runde | Heim | Gast | Ergebnis |", "|---|---|---|---|---|"]
            for g in nhlp[key]:
                teil.append(f"| {datum(g['datum'])} | {g['runde']} | {g['heim']} | {g['gast']} | {g['x']}:{g['y']}{' ' + g['note'] if g['note'] else ''} |")
            tal = [g for g in nhlp[key] if g.get("verlauf")]
            if tal: teil.append(""); teil += [f"- {verlauf_text('hb', g, g['verlauf'])}" for g in tal]
            teil.append("")
    f = os.path.join(ERZ, "Sportchronik_Firbrook.md"); marke = "<!-- ab hier erzeugt von Werkzeuge/ligen.py -->"
    kopf = open(f, encoding="utf-8").read().split(marke)[0] if os.path.exists(f) else ""
    open(f, "w", encoding="utf-8").write(kopf.rstrip("\n") + "\n\n" + marke + "\n\n" + "\n".join(teil))
    print("geschrieben:", os.path.relpath(f, HIER))

def blatt(saison, ab, tage=7):
    """Spiele der Vereine aus dem Tal, die zum Zeitpunkt ab noch nicht vorbei sind, mit vorgeschlagenem Verlauf."""
    ab = SG.zeitpunkt_lesen(ab) if isinstance(ab, str) else ab
    weit = dt.datetime.combine((ab + dt.timedelta(days=tage)).date(), dt.time(23, 59))
    erg, fc, nhlp = rechnen(saison, weit)
    art_von = {key: art for key, *_x, art in LIGEN}
    reihe = []
    for i, (key, sport, name, *_x) in enumerate(LIGEN):
        for g in erg[key]:
            if TAL[key] in (g["heim"], g["gast"]): reihe.append((g, art_von[key], f"{sport} · {name}, {g['spieltag']}. Spieltag"))
    if fc: reihe += [(g, "fb", f"Fußball · Founders' Cup, {g['runde']}") for g in fc["spiele"] if TAL["nfl"] in (g["heim"], g["gast"])]
    for key, nm in (("frauen", "Frauen"), ("maenner", "Männer")):
        if nhlp: reihe += [(g, "hb", f"Handball · Pokal der NHL, {nm}, {g['runde']}") for g in nhlp[key] if TAL[key] in (g["heim"], g["gast"])]
    out = []
    for g, art, wo in sorted(reihe, key=lambda t: t[0]["anstoss"]):
        if g["anstoss"] > weit or ende(art, g, g.get("note", "")) <= ab: continue
        kopf = f"**{datum(g['datum'])}, {g['zeit']} Uhr · {wo}: {g['heim']} – {g['gast']}**"
        if "x" in g and g.get("verlauf"):
            laeuft = " · *läuft zur Zeit der Geschichte*" if g["anstoss"] <= ab else ""
            out.append(f"- {kopf}{laeuft}  \n  Vorschlag: {g['x']}:{g['y']}{' ' + g['note'] if g['note'] else ''} · {verlauf_text(art, g, g['verlauf'], mit_kopf=False)}")
        else:
            out.append(f"- {kopf}  \n  Vorschlag folgt, sobald die Paarung feststeht")
    return out, list(HINWEISE)

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "plaene": plaene(a[1])
    elif len(a) >= 4 and a[0] == "ergebnisse" and a[2] == "--bis": ergebnisse(a[1], a[3])
    elif len(a) >= 4 and a[0] == "blatt" and a[2] == "--ab":
        zeilen, hinweise = blatt(a[1], a[3], int(a[5]) if len(a) >= 6 and a[4] == "--tage" else 7)
        print("\n".join(zeilen + [f"Hinweis: {h}" for h in hinweise]))
    else: print(__doc__)
