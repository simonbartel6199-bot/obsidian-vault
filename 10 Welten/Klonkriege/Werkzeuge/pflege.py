#!/usr/bin/env python3
"""Führt die Weltdatenbank nach einem Push nach (Action .github/workflows/weltdatenbank-klonkriege.yml).
Baut die Datenbank, vergibt neuen Notizen ihre Kennung und prüft. Gibt es etwas anzusehen, steht es in
„00 Inbox/Datenbank Klonkriege.md“; ist alles in Ordnung, verschwindet die Notiz. An den Notizen der Welt ändert sich nichts.
  python3 pflege.py [--probe]    --probe zeigt den Bericht, ohne ihn zu schreiben"""
import datetime as dt, os, subprocess, sys
import weltdb

INBOX = os.path.join(os.path.dirname(os.path.dirname(weltdb.WELT)), "00 Inbox", "Datenbank Klonkriege.md")


def bericht():
    weltdb.bauen(still=True)
    teile = [("Fehler", [f"{t}: {x}" for s, t, x in weltdb.selbst() if s == "F"]), ("Widersprüche", weltdb.pruefen()),
             ("Hinweise", [f"{t}: {x}" for s, t, x in weltdb.selbst() if s == "H"])]
    r = subprocess.run([sys.executable, os.path.join(weltdb.CODE, "tests", "tests.py")], capture_output=True, text=True)
    teile.append(("Werkzeugtests", [z for z in r.stdout.split("\n") if z.startswith(("ABWEICHUNG", "ohne"))] or ([r.stderr[-300:]] if r.returncode else [])))
    teile = [(t, x) for t, x in teile if x]
    if not teile: return None
    z = ["---", "dokumentart: arbeit", "---", "# Datenbank Klonkriege", "", f"*Stand {dt.date.today().isoformat()}. Erzeugt von `Werkzeuge/pflege.py` nach dem letzten Push. "
         "Arbeitsliste, kein Kanon. Verschwindet von selbst, wenn nichts mehr anzusehen ist.*"]
    for t, x in teile: z += ["", f"## {t} ({len(x)})", ""] + [f"- {y}" for y in x]
    return "\n".join(z) + "\n"


if __name__ == "__main__":
    b = bericht()
    if "--probe" in sys.argv: print(b or "nichts anzusehen")
    elif b:
        with open(INBOX, "w", encoding="utf-8") as f: f.write(b)
        print("geschrieben: Datenbank Klonkriege.md")
    else:
        if os.path.exists(INBOX): os.remove(INBOX)
        print("alles in Ordnung")
