#!/usr/bin/env python3
"""Kanonchronik: was sich am Kanon geändert hat, nach jedem Push in Klartext (Simon, 25.12.2026, Punkt 5: eigene Notiz,
Personen, Orte und Bauwerke, Fahrzeuge, Teams und Feste; ab jetzt, nicht rückwirkend).

Vergleicht die Weltdatenbank mit dem letzten Stand (`kanonstand.json`) und schreibt einen Abschnitt oben in
`10 Welten/Lundharde/Kanonchronik Lundharde.md`: neue Dinge, entfallene Dinge, Umbenennungen (gleiche Kennung, neuer
Name) und geänderte Eigenschaften. Je Push ein Abschnitt mit Datum, Commit und Commit-Zeile; ändert sich nichts,
entsteht kein Abschnitt. Lange Abschnitte stehen ab 40 Zeilen in einem eingeklappten Kasten.

Aufruf im Ordner Werkzeuge (läuft in pflege.py nach dem Bau der Datenbank):
  python3 kanonchronik.py [--probe]     ohne --probe werden Chronik und kanonstand.json geschrieben
"""
import datetime, json, os, re, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import weltdb, eigenschaften

WELT = os.path.dirname(HIER)
CHRONIK = os.path.join(WELT, "Kanonchronik Lundharde.md")
STAND = os.path.join(HIER, "kanonstand.json")

GRUPPEN = [   # Reihenfolge in der Chronik; Arten nach Simons Auswahl
    ("Personen", ["person"]),
    ("Orte und Bauwerke", ["viertel", "teilgebiet", "dorf", "hof", "straße", "platz", "adresse", "bauwerk", "betrieb",
                           "organisation", "verein", "gewässer", "schutzgebiet", "wald", "wiese", "gipfel", "landschaft",
                           "naturdenkmal", "pass", "gebirge"]),
    ("Fahrzeuge, Teams und Feste", ["fahrzeug", "team", "fest", "brauch", "vereinsbrauch", "veranstaltung", "termin"]),
]
ARTEN = {a: g for g, arten in GRUPPEN for a in arten}
OHNE = {"quelle", "id", "abschnitt", "text", "gf_absatz", "oeffentlich_quelle", "kalender", "lage_text", "termin_intern",
        "koordinaten", "geburtsjahr", "rolle", "viertel", "organisation", "wohnt_ausserhalb"}   # Personen: aus eigenschaften.py
NAMEN = {"alter": "Alter", "rolle": "Ämter", "ort": "Ort", "ort_art": "Ort (Art)", "wohnort": "Wohnort", "arbeit": "Arbeit",
         "fuehrt": "führt", "team": "Team", "eltern": "Eltern", "kinder": "Kinder", "partner": "Partner",
         "geschwister": "Geschwister", "grosseltern": "Großeltern", "enkel": "Enkel", "verwandt": "verwandt",
         "geburtstag": "Geburtstag", "liegt_in": "liegt in", "hat_adresse": "Adresse", "fahrzeugtyp": "Typ",
         "funkrufname": "Funkrufname", "stellplatz": "Stellplatz", "baujahr": "Baujahr", "baujahre": "Baujahre",
         "baustil": "Baustil", "sitz": "Sitz", "serie": "Serie", "regel": "Regel", "wann": "wann", "zeit": "Zeit"}


def _text(w):
    return ", ".join(re.sub(r"\[\[(?:[^]|]*\|)?([^]]*)\]\]", r"\1", x) for x in w) if isinstance(w, list) else str(w)


def stand():
    db = weltdb.verbindung(); geb = weltdb.geburtstage(); out = {}
    for i, art, name in db.execute("select id, art, name from ding order by id"):
        if art not in ARTEN: continue
        f = {}
        for k, w in db.execute("select schluessel, wert from eigenschaft where id=? order by schluessel, wert", (i,)):
            if k in OHNE or not str(w).strip(): continue
            f.setdefault(k, []).append(str(w).strip())
        f = {k: sorted(set(v)) if len(set(v)) > 1 else v[0] for k, v in f.items()}
        if art == "person":
            for k, v in eigenschaften.felder(db, i, geb).items():
                f[k] = v if not isinstance(v, list) else [re.sub(r"\[\[(?:[^]|]*\|)?([^]]*)\]\]", r"\1", x) for x in v]
        else:
            for rel in ("liegt_in", "hat_adresse"):
                z = sorted({n for (n,) in db.execute("select d.name from beziehung b join ding d on d.id=b.zu "
                                                       "where b.von=? and b.art=?", (i, rel))})
                if z: f[rel] = z
        out[i] = {"art": art, "name": name, "f": f}
    return out


def vergleich(alt, neu):
    zeilen = {g: [] for g, _ in GRUPPEN}
    for i in sorted(set(alt) | set(neu), key=lambda i: ((neu.get(i) or alt.get(i))["name"].lower(), i)):
        a, n = alt.get(i), neu.get(i); d = n or a; g = ARTEN[d["art"]]
        if a is None:
            kurz = "; ".join(f"{NAMEN.get(k, k)} {_text(v)}" for k, v in n["f"].items() if k in ("alter", "ort", "rolle", "liegt_in", "fahrzeugtyp", "regel"))
            zeilen[g].append(f"- **neu:** {n['name']} ({n['art']}){' – ' + kurz if kurz else ''}")
        elif n is None:
            zeilen[g].append(f"- **entfallen:** {a['name']} ({a['art']})")
        else:
            teile = []
            if a["name"] != n["name"]: teile.append(f"umbenannt von „{a['name']}“")
            for k in sorted(set(a["f"]) | set(n["f"])):
                va, vn = a["f"].get(k), n["f"].get(k)
                if va == vn: continue
                teile.append(f"{NAMEN.get(k, k)} {_text(va) if va else '–'} → {_text(vn) if vn else '–'}")
            if teile: zeilen[g].append(f"- {n['name']}: " + "; ".join(teile))
    return zeilen


def commit():
    try:
        sha = os.environ.get("GITHUB_SHA") or subprocess.run(["git", "rev-parse", "HEAD"], cwd=HIER, capture_output=True, text=True).stdout.strip()
        zeile = subprocess.run(["git", "log", "-1", "--format=%s", sha], cwd=HIER, capture_output=True, text=True).stdout.strip()
        return sha[:8], zeile
    except Exception:
        return "", ""


def schreiben(probe=False):
    neu = stand(); heute = datetime.date.today().isoformat(); sha, zeile = commit()
    kopf = ["---", "dokumentart: abgeleitet", "tags: [lundharde, kanonchronik]", "---", "# Kanonchronik Lundharde", "",
            "*Erzeugt von `Werkzeuge/kanonchronik.py` nach jedem Push: was sich am Kanon geändert hat (Personen, Orte und "
            "Bauwerke, Fahrzeuge, Teams und Feste). Neueste Einträge oben. Maßgeblich sind die Bände.*", ""]
    if not os.path.exists(STAND):
        zahl = {g: sum(1 for d in neu.values() if ARTEN[d["art"]] == g) for g, _ in GRUPPEN}
        abschnitt = [f"## {heute} · Ausgangsstand", "", "Ab hier führt die Chronik. Im Kanon stehen "
                     + ", ".join(f"{zahl[g]} {g}" for g, _ in GRUPPEN) + ".", ""]
        n = 0
    else:
        alt = json.load(open(STAND, encoding="utf-8"))
        z = vergleich(alt, neu); n = sum(len(v) for v in z.values())
        if not n:
            print("Kanonchronik: keine Änderung"); return 0
        abschnitt = [f"## {heute}" + (f" · `{sha}` {zeile}" if sha else ""), ""]
        for g, _ in GRUPPEN:
            if not z[g]: continue
            abschnitt += [f"**{g}** ({len(z[g])})", ""]
            if len(z[g]) > 40:
                abschnitt += ["> [!note]- Alle Änderungen"] + ["> " + x for x in z[g]]
            else:
                abschnitt += z[g]
            abschnitt.append("")
    if probe:
        print("\n".join(abschnitt)); return n
    rest = []
    if os.path.exists(CHRONIK):
        t = open(CHRONIK, encoding="utf-8").read()
        m = re.search(r"^## ", t, re.M)
        rest = t[m.start():].rstrip("\n").split("\n") if m else []
    open(CHRONIK, "w", encoding="utf-8").write("\n".join(kopf + abschnitt + rest) + "\n")
    json.dump(neu, open(STAND, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print(f"Kanonchronik: {n} Änderungen" if n else "Kanonchronik: Ausgangsstand geschrieben")
    return n


if __name__ == "__main__":
    schreiben("--probe" in sys.argv)
