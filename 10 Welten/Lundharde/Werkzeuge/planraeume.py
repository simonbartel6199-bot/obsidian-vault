#!/usr/bin/env python3
"""Räume aus den Grundrissplänen (Simon, 23.12.2026: Punkt 4, Teil 2).

Ruft die Grundrissskripte in `../Plaene/<Haus>/` mit `--liste` auf und schreibt ihre Räume mit Fläche nach
`planraeume.json` (Haus, Band, Gebäude, Geschoss, Raum, Fläche, Wohnfläche), dazu die Räume der Detailserien mit
Raumliste (Burg, `Skripte/*.py --liste` als JSON) und die Maßangaben der Detailpläne von Burg
und Rennstrecke („Vorhalle 19,2 × 9,1 m“). `weltdb.py` lädt sie in die Tabelle `planraum`
und vergleicht sie in der Datenbankprüfung (Teil 9 Pläne) mit den Räumen und Flächen der Haus- und Wohnungsbücher.
Nach Leitfaden Pläne gilt bei Widerspruch der Plan; die Flächen im Plan folgen aus der Geometrie.

Läuft in `alle_notizen.sh`. Die Skripte schreiben mit `--liste` nichts.

  python3 planraeume.py            alle Pläne lesen, planraeume.json schreiben
  python3 planraeume.py --zeigen   nur anzeigen
"""
import glob, json, os, re, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
PLAENE = os.path.join(HIER, "..", "Plaene")
BAENDE = os.path.join(HIER, "..", "Bände")
ZIEL = os.path.join(HIER, "planraeume.json")
GESCHOSSE = ("Kellergeschoss", "Erdgeschoss", "Obergeschoss", "Dachgeschoss", "Spitzboden", "Untergeschoss")


def band_zu(ordner):
    for vor in ("Hausbuch_", "Wohnungsbuch_", "Bauwerksbuch_", "Dienstgebaeudebuch_"):
        if os.path.exists(os.path.join(BAENDE, vor + ordner + ".md")): return vor + ordner
    return None


def zeile(z):
    """„Erdgeschoss  Küche  15.1 m²   Wohnfläche  15.1 m²“ oder „Wohnhaus  Erdgeschoss  Stube  39.0 m²“"""
    m = re.match(r"^(.*?)\s+(\d+(?:\.\d+)?) m²(?:\s+Wohnfläche\s+(\d+(?:\.\d+)?) m²)?\s*(?:\(.*\))?\s*$", z)   # auch „(Nebenfläche)“
    if not m: return None
    g = re.search(r"\b(" + "|".join(GESCHOSSE) + r")\b", m[1])   # Geschoss steht vor dem Raum, Gebäude davor
    if g:
        raum = m[1][g.end():].strip(); geb = m[1][:g.start()].strip(); gs = g[1]
    else:   # eigene Ebenen der Skripte: „Keller“, „Heuboden“, „Dachkammer“, Anbau „Esszimmer“, Schuppen „Proberaum“ (24.12.2026)
        sp = [x for x in re.split(r"\s{2,}", m[1].strip()) if x]
        if len(sp) == 2: geb, gs, raum = "", sp[0], sp[1]
        elif len(sp) == 3: geb, gs, raum = sp
        else: return None
    if not raum or raum.startswith("Wohnfläche"): return None
    return {"gebaeude": geb or None, "geschoss": gs, "raum": re.sub(r"\s{2,}", " ", raum),
            "flaeche": float(m[2]), "wohnflaeche": float(m[3]) if m[3] else None}


def masse():
    """Maßangaben aus den Detailplänen (`../Plaene/<Ort>/Plaene/*.svg`, Beschriftung „Vorhalle 19,2 × 9,1 m · …“):
    [{ort, band, plan, name, a, b, text}] – für Burg und Rennstrecke, deren Skripte keine Raumliste haben."""
    out = []
    for f in sorted(glob.glob(os.path.join(PLAENE, "*", "Plaene", "*.svg"))):
        ort = os.path.basename(os.path.dirname(os.path.dirname(f)))
        for t in re.findall(r"<!-- ([^<>]{2,160}?) -->", open(f, encoding="utf-8").read()):
            m = re.match(r"^(.+?)\s+(\d+(?:,\d+)?)\s*[×x]\s*(\d+(?:,\d+)?)\s*m\b", t)
            if m: out.append({"ort": ort, "band": band_zu(ort), "plan": os.path.basename(f), "name": m[1].strip(), "a": m[2], "b": m[3], "text": t.strip()})
    return out


def _flaeche(pts):
    """Fläche eines Vielecks (Gaußsche Trapezformel), Punkte in Metern."""
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2


def detailserien():
    """Räume der Detailserien mit Raumliste als JSON (`../Plaene/<Ort>/Skripte/*.py --liste`, z. B. die Burg über lib.py;
    Simon, 25.12.2026): je Feld (Geschoss) die Räume als Vieleck; die Fläche folgt aus der Geometrie. Gebäude aus dem
    Blatttitel „ST-34 Burg · D08 Wohnturm 1 · …“ oder aus dem Feld (Rennstrecke: `S.feld(…, gebaeude=…)`),
    Geschoss aus dem Feldnamen."""
    out, fehler = [], []
    for skript in sorted(glob.glob(os.path.join(PLAENE, "*", "Skripte", "*.py"))):
        ordner = os.path.basename(os.path.dirname(os.path.dirname(skript)))
        txt = open(skript, encoding="utf-8").read()
        lib = os.path.join(os.path.dirname(skript), "lib.py")   # nur Serien, deren lib.py die Raumliste kennt (sonst zeichnet das Skript)
        if not os.path.exists(lib) or "'--liste' in sys.argv" not in open(lib, encoding="utf-8").read(): continue
        m = re.search(r"Sheet\(\s*W\s*,\s*H\s*,\s*'[^']*?·\s*D\d+\s+([^·']+?)\s*[·']", txt)
        if not m: continue   # lib.py, Lageplan, Skripte ohne Raumliste
        r = subprocess.run([sys.executable, os.path.basename(skript), "--liste"], cwd=os.path.dirname(skript),
                           capture_output=True, text=True, timeout=300)
        if r.returncode or not r.stdout.lstrip().startswith("["):
            if r.returncode: fehler.append(f"{ordner}/{os.path.basename(skript)}: {r.stderr.strip()[-200:]}")
            continue
        plan = os.path.basename(skript)
        for feld in json.loads(r.stdout):
            for rm in feld["raeume"]:
                out.append({"haus": ordner, "band": band_zu(ordner), "plan": plan, "gebaeude": feld.get("gebaeude") or m[1].strip(), "geschoss": feld["name"],
                            "raum": rm["name"], "flaeche": round(_flaeche([tuple(p) for p in rm["pts"]]), 1), "wohnflaeche": None})
    return out, fehler


def lesen():
    out, fehler = [], []
    for skript in sorted(glob.glob(os.path.join(PLAENE, "*", "*.py"))):
        ordner = os.path.basename(os.path.dirname(skript))
        if not re.search(r"Grundriss|Wirtschaftsgebaeude", os.path.basename(skript)): continue
        txt = open(skript, encoding="utf-8").read()
        if "--liste" not in txt: continue
        r = subprocess.run([sys.executable, os.path.basename(skript), "--liste"], cwd=os.path.dirname(skript),
                           capture_output=True, text=True, timeout=300)
        if r.returncode: fehler.append(f"{ordner}/{os.path.basename(skript)}: {r.stderr.strip()[-200:]}"); continue
        for z in r.stdout.split("\n"):
            e = zeile(z)
            if e: out.append(dict(e, haus=ordner, band=band_zu(ordner), plan=os.path.basename(skript)))
    d_, f_ = detailserien(); out += d_; fehler += f_
    return out, fehler


if __name__ == "__main__":
    r, f = lesen()
    for x in f: print("FEHLER", x)
    if "--zeigen" in sys.argv:
        for x in r: print(x)
    elif f and os.path.exists(ZIEL):   # ein Skript lief nicht (etwa ohne numpy/matplotlib): alte Liste behalten statt Räume zu verlieren
        print(f"FEHLER planraeume.json nicht neu geschrieben ({len(f)} Skripte ohne Raumliste)")
    else:
        ms = masse()
        json.dump({"raeume": r, "masse": ms}, open(ZIEL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{len(r)} Räume aus {len({x['plan'] for x in r})} Plänen, {len(ms)} Maßangaben aus {len({x['plan'] for x in ms})} Detailplänen → planraeume.json")
