#!/usr/bin/env python3
"""Tests der Werkzeuge: Läuft jeden Testfall durch die Prüfungen und vergleicht mit dem erwarteten Ergebnis.

Aufruf (im Ordner Werkzeuge):
  python3 tests/tests.py            alle Fälle prüfen; Ausgabe gleich / ABWEICHUNG mit den geänderten Zeilen
  python3 tests/tests.py raeume     nur Fälle, deren Name das Wort enthält
  python3 tests/tests.py --neu      erwartete Ergebnisse neu schreiben (nur, wenn die Abweichung gewollt ist)

Fälle:
  faelle/*.md        erfundene Abschnitte, je einer für eine Prüfung; laufen durch faktenabgleich.py (Prosa)
                     und kapitel_pruefen.py --abschnitt <Tag aus „beginn:“> (Erzählstand, Kalender, Wege)
  Kapitel 001        das erzählte Kapitel aus Geschichten/Advent im Tal, durch kapitel_pruefen.py
  gedeckt            Proben für das Ausnahmenregister (weltdb.gedeckt)
  datenbank          eingebaute Fehler müssen gemeldet werden (weltdb.selbst), die echte Datenbank ohne Befund
Dateinamen beginnen mit testfall_, damit Obsidian sie nicht mit Notizen der Welt verwechselt.
Erwartet: erwartet/<Fall>.txt. Ändern sich Bände oder Werkzeuge gewollt, nach dem Ansehen mit --neu übernehmen.
Rückgabe 0, wenn alles gleich ist, sonst 1. Die Nachtprüfung ruft `lauf()` auf.
"""
import difflib, os, re, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WZ = os.path.dirname(HIER)
WELT = os.path.dirname(WZ)
KAPITEL = os.path.join(WELT, "Geschichten", "Advent im Tal", "Kapitel 001.md")

GEDECKT_PROBEN = [
    "Das LF 10 hat Pressluftatmer statt Überdruck.",
    "HLF 20 mit Besatzung 1/5 statt 1/8.",
    "Die Seitenschiffe der Kathedrale sind gotisch.",
    "Der Peugeot 9X8 fährt in der Serie.",
    "Die Rüstung des Osbern steht im Festsaal.",
    "Weg zu kurz für Simon Bartel: Mönchsufer 54 → Hauptwache (Advent im Tal, Kapitel 1, Strang 2)",
    "Weg zu kurz: Hauptwache → Eannaplatz (Advent im Tal, Kapitel 1, Strang 4)",
    "Simon Bartel fährt Motorrad.",
    "Backstein an der Kathedrale.",
    "Gérald Bartel ist laut Familie 61, im Text 60.",
    "Esme besucht heute die Eltern im Pflegeheim.",
    "Familie MacPherson und die Großeltern heute auf dem Hof.",
    "Termin Jahreshauptübung am 02.10.2027 statt nach der Formel",
    "Esme am 2. Oktober im Café",
]


def _lauf(args):
    r = subprocess.run([sys.executable] + args, cwd=WZ, capture_output=True, text=True, timeout=900)
    out = r.stdout + (("\n" + r.stderr) if r.returncode and r.stderr else "")
    return "\n".join(z.rstrip() for z in out.strip().split("\n") if "DeprecationWarning" not in z) + "\n"


def _tag(pfad):
    m = re.search(r"^beginn:\s*(\d{4}-\d\d-\d\d)", open(pfad, encoding="utf-8").read(), re.M)
    return m[1] if m else "2026-12-21"


def faelle():
    """[(name, funktion, die die Ausgabe liefert)]"""
    out = []
    for f in sorted(os.listdir(os.path.join(HIER, "faelle"))):
        if f.endswith(".md"):
            p = os.path.join(HIER, "faelle", f)
            out.append((f[:-3], lambda p=p: "## faktenabgleich\n" + _lauf(["faktenabgleich.py", p])
                        + "## kapitel_pruefen --abschnitt\n" + _lauf(["kapitel_pruefen.py", p, "--abschnitt", _tag(p)])))
    if os.path.exists(KAPITEL):  # Firbrook II hat noch keine Geschichte
        out.append(("testfall_kapitel_001", lambda: _lauf(["kapitel_pruefen.py", KAPITEL])))
    out.append(("testfall_gedeckt", _gedeckt))
    out.append(("testfall_datenbank", _datenbank))
    return out


def _gedeckt():
    sys.path.insert(0, WZ); import weltdb
    z = []
    for p in GEDECKT_PROBEN:
        g = weltdb.gedeckt(p)
        z.append(f"{'gedeckt' if g else 'offen  '} | {p}" + (f" ← {g[0][1]}: {g[0][2][:50]}" if g else ""))
    return "\n".join(z) + "\n"


def _datenbank():
    sys.path.insert(0, WZ); import weltdb
    db = weltdb.verbindung(); z = []
    echt = weltdb.selbst()
    z.append("echte Datenbank: " + (f"{sum(1 for x in echt if x[0] == 'F')} Fehler, {sum(1 for x in echt if x[0] == 'H')} Hinweise" if echt else "ohne Befund"))
    try:   # eingebaute Fehler, danach zurückgerollt
        db.execute("insert into beziehung values ('F2-P-99999','mitglied_von','F2-O-00001','test')")
        db.execute("insert into fundstelle values ('F2-P-00849','Stadtbuch','Gibt es nicht',1)")
        f = [x for x in weltdb.selbst() if x[0] == "F"]
        z += [f"eingebaut: {x[1]} · {x[2]}" for x in f]
    finally:
        db.rollback()
    return "\n".join(z) + "\n"


def lauf(nur=None, neu=False):
    """→ [(name, 'gleich' | 'neu geschrieben' | 'ABWEICHUNG' | 'ohne Erwartung', diff)]"""
    erg = []
    alle = [(n_, f_) for n_, f_ in faelle() if not nur or nur in n_]
    # Fälle mit eigenem Prozess laufen nebeneinander (so viele wie Kerne), die übrigen danach; Ergebnis gleich (25.12.2026)
    from concurrent.futures import ThreadPoolExecutor
    getrennt = [x for x in alle if x[0] not in ("testfall_gedeckt", "testfall_datenbank")]
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        fertig = dict(zip([n_ for n_, _ in getrennt], ex.map(lambda x: x[1](), getrennt)))
    for name, fn in alle:
        ist = fertig[name] if name in fertig else fn(); ziel = os.path.join(HIER, "erwartet", name + ".txt")
        if neu:
            open(ziel, "w", encoding="utf-8").write(ist); erg.append((name, "neu geschrieben", "")); continue
        if not os.path.exists(ziel):
            erg.append((name, "ohne Erwartung", "")); continue
        soll = open(ziel, encoding="utf-8").read()
        if soll == ist: erg.append((name, "gleich", ""))
        else:
            d = "\n".join(l for l in difflib.unified_diff(soll.split("\n"), ist.split("\n"), "erwartet", "jetzt", lineterm="", n=0))
            erg.append((name, "ABWEICHUNG", d))
    return erg


if __name__ == "__main__":
    a = sys.argv[1:]
    neu = "--neu" in a; nur = next((x for x in a if not x.startswith("--")), None)
    erg = lauf(nur, neu)
    for name, st, d in erg:
        print(f"{st:16} {name}")
        if d: print("\n".join("    " + z for z in d.split("\n")[:40]))
    schlecht = [e for e in erg if e[1] in ("ABWEICHUNG", "ohne Erwartung")]
    print(f"\n{len(erg)} Fälle, {len(schlecht)} abweichend")
    sys.exit(1 if schlecht else 0)
