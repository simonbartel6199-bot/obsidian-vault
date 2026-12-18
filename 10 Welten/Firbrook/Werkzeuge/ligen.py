#!/usr/bin/env python3
"""Ligen: Spielpläne aller Vereine und Ergebnisse der Profiligen und Pokale. Deterministisch.

Aufrufe im Ordner Werkzeuge:
  python3 ligen.py plaene 2026/27                       schreibt ../Bände/Ligaspielplaene_2026_27.md
  python3 ligen.py ergebnisse 2026/27 --bis 2026-12-17  schreibt ergebnisse_2026_27.json und ../Erzählgrundlagen/Sportchronik_Firbrook.md (Teil unter der Kopfzeile)

Neue Saison: erst die Spielpläne erzeugen (python3 spielplan_fussball.py 2028, dann handball, dann eishockey), danach ligen.py plaene.
Stärke der Vereine: ligen_staerke.json. Jedes Spiel hat einen eigenen festen Zufallswert (Saison, Wettbewerb, Spiel),
deshalb ändern sich gespielte Ergebnisse nicht, wenn später weitergerechnet wird."""
import json, sys, os, re, math, random, hashlib, datetime as dt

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
        c = [x.strip() for x in l.strip("|").split("|")]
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
        if tage[0] > bis: break
        r = rng("founders", saison, "los", nr); r.shuffle(feld); neu = []
        for k in range(0, len(feld), 2):
            a, b = feld[k], feld[k + 1]
            if b in regio and a not in regio: a, b = b, a
            neutral = rname == "Finale"
            tag = tage[k // 2 % len(tage)]
            sa = staerke("nfl", a); sb = staerke("nfl", b)
            x, y, note = spiel("fb", sa, sb, rng("founders", saison, rname, a, b), ko=True, neutral=neutral)
            if tag <= bis:
                w = a if (x > y or (x == y and note.startswith("n. E.") and int(note.split()[-1].split(":")[0]) > int(note.split()[-1].split(":")[1]))) else b
                spiele.append(dict(runde=rname, datum=tag.isoformat(), heim=a, gast=b, x=x, y=y, note=note)); neu.append(w)
        if len(neu) < len(feld) // 2: break
        feld = neu
    return dict(nord=nord, sued=sued, spiele=spiele)

def nhl_pokal(saison, games, bis):
    rounds = pokaltermine("Pokal, Frauen und Männer", saison)
    if not rounds: return None
    conf = ST["nhl_conferences"]; out = {}; verlierer = []
    for key in ("frauen", "maenner"):
        sp = []; weiter = []; verlierer = []
        for nr, (rname, tage) in enumerate(rounds):
            tag = tage[0]
            if tag > bis: break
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
            neu = []; verlierer = []
            for k, (a, b) in enumerate(paare):
                neutral = "Final Four" in rname
                x, y, note = spiel("hb", staerke(key, a), staerke(key, b), rng("nhlpokal", saison, key, rname, a, b), ko=True, neutral=neutral)
                if x > y or note.endswith("4:3"): w, l = a, b
                else: w, l = b, a
                titel = rname
                if "Platz 3" in rname and len(paare) == 2: titel = "Spiel um Platz 3" if k == 0 else "Finale"
                sp.append(dict(runde=titel, datum=tag.isoformat(), heim=a, gast=b, x=x, y=y, note=note))
                if not (len(paare) == 2 and "Platz 3" in rname and k == 0): neu.append(w)
                verlierer.append(l)
            weiter = neu
        out[key] = sp
    return out

def ergebnisse(saison, bis):
    bis = dt.date.fromisoformat(bis); P = laden(saison); erg = {}
    for key, sport, name, datei, feld, art in LIGEN:
        for g in P[key]:
            if dt.date.fromisoformat(g["datum"]) <= bis:
                g["x"], g["y"], g["note"] = spiel(art, staerke(key, g["heim"]), staerke(key, g["gast"]), rng(saison, key, g["spieltag"], g["heim"], g["gast"]))
        erg[key] = P[key]
    nfl_teams = sorted({g["heim"] for g in P["nfl"]})
    fc = founders(saison, nfl_teams, bis); nhlp = nhl_pokal(saison, P, bis)
    json.dump(dict(saison=saison, bis=bis.isoformat(), ligen=erg, founders=fc, nhl_pokal=nhlp),
              open(os.path.join(HIER, f"ergebnisse_{saison.replace('/', '_')}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    teil = [f"# Saison {saison}\n", f"*Stand: alle Spiele bis {datum(bis.isoformat())}.*\n"]
    for i, (key, sport, name, datei, feld, art) in enumerate(LIGEN, 1):
        gs = [g for g in erg[key] if "x" in g]
        teams = sorted({g["heim"] for g in erg[key]})
        voll = [s for s in sorted({g["spieltag"] for g in erg[key]}) if all("x" in g for g in erg[key] if g["spieltag"] == s)]
        last = max(voll) if voll else 0
        teil_ = any("x" in g for g in erg[key] if g["spieltag"] == last + 1)
        stand = f"Stand Spieltag {last}" + (f", Spieltag {last + 1} noch nicht ganz gespielt" if teil_ else "")
        teil.append("---\n"); teil.append(f"## {i} · {sport} · {name}\n")
        teil.append(f"### Tabelle *({stand})*\n")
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
        teil.append("")
    n = len(LIGEN)
    if fc:
        n += 1; teil.append("---\n"); teil.append(f"## {n} · Fußball · Founders' Cup\n")
        teil.append(f"*Regionalligisten im Feld: Division Nord {', '.join(fc['nord'])}; Division Süd {', '.join(fc['sued'])}.*\n")
        teil += ["| Datum | Runde | Heim | Gast | Ergebnis |", "|---|---|---|---|---|"]
        for g in fc["spiele"]:
            teil.append(f"| {datum(g['datum'])} | {g['runde']} | {g['heim']} | {g['gast']} | {g['x']}:{g['y']}{' ' + g['note'] if g['note'] else ''} |")
        teil.append("")
    if nhlp:
        for key, nm in (("frauen", "Frauen"), ("maenner", "Männer")):
            n += 1; teil.append("---\n"); teil.append(f"## {n} · Handball · Pokal der NHL, {nm}\n")
            teil += ["| Datum | Runde | Heim | Gast | Ergebnis |", "|---|---|---|---|---|"]
            for g in nhlp[key]:
                teil.append(f"| {datum(g['datum'])} | {g['runde']} | {g['heim']} | {g['gast']} | {g['x']}:{g['y']}{' ' + g['note'] if g['note'] else ''} |")
            teil.append("")
    f = os.path.join(ERZ, "Sportchronik_Firbrook.md"); marke = "<!-- ab hier erzeugt von Werkzeuge/ligen.py -->"
    kopf = open(f, encoding="utf-8").read().split(marke)[0] if os.path.exists(f) else ""
    open(f, "w", encoding="utf-8").write(kopf.rstrip("\n") + "\n\n" + marke + "\n\n" + "\n".join(teil))
    print("geschrieben:", os.path.relpath(f, HIER))

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "plaene": plaene(a[1])
    elif len(a) >= 4 and a[0] == "ergebnisse" and a[2] == "--bis": ergebnisse(a[1], a[3])
    else: print(__doc__)
