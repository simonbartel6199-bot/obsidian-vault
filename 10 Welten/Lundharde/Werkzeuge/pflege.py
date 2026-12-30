#!/usr/bin/env python3
"""Pflege nach Änderungen an der Lundharde: alles nachführen, was sich aus den Bänden ableitet. Läuft nach jedem Push als GitHub
Action (.github/workflows/weltdatenbank-lundharde.yml); von Hand: python3 pflege.py

  1. alle_notizen.sh        Stichwortnotizen, Kennungen, Weltdatenbank, Eigenschaften, Prüfung der Personen
  2. weltdb.py selbst, pruefen; inhalt_pruefen.py; termine.py pruefen; namen.py zaehler
  3. entwuerfe.py liste, kanonchronik.py; werwo.py raster (sobald es Hauptfiguren gibt)
  4. Bericht „00 Inbox/Datenbank Lundharde.md“

Am Kanon ändert es nichts. Den Jahreswechsel (jahreswechsel.py) macht es nicht von selbst: Das Werkzeug ändert Altersangaben in den
Bänden und läuft nur auf Simons Ansage."""
import datetime, os, re, subprocess, sys
from quellen import HIER, VAULT, hauptfiguren

BERICHT = os.path.join(VAULT, "00 Inbox", "Datenbank Lundharde.md")


def lauf(*cmd):
    r = subprocess.run([sys.executable if cmd[0].endswith(".py") else "sh", *cmd], cwd=HIER, capture_output=True, text=True)
    return r.returncode, r.stdout + ("\n" + r.stderr if r.returncode else "")


def main():
    rc, an = lauf("alle_notizen.sh"); sehen = [f"alle_notizen.sh brach ab: {an.strip().splitlines()[-1][:300]}"] if rc else []
    sehen += [z for z in an.split("\n") if z.startswith(("FEHLER", "VERSCHIEDENES ALTER"))]
    for w in ("selbst", "pruefen"): sehen += [z[2:] for z in lauf("weltdb.py", w)[1].split("\n") if z.startswith("- ")]
    # Tabellen, die auf Geschichte, Hauptfiguren oder einen Stadtplan mit Straßennamen warten, und Notizen ohne Zusatzangaben sind kein Befund
    sehen = [z for z in sehen if not re.search(r"^\*\*Fehler\*\* · Tabelle .* ist leer|kein Punkt auf dem Stadtplan|kein Mitglied$|kein Baujahr$|keine Lage|ohne Hausnummern im Straßenregister|: kein Ort$", z)]
    ohne = [z for z in sehen if "kein Ort (weder" in z]
    if ohne: sehen = [z for z in sehen if z not in ohne] + [f"{len(ohne)} Personen ohne Ort (weder Wohnung noch Viertel noch Organisation); einzeln: `python3 weltdb.py selbst`"]
    m = re.search(r"beruf (\d+), aemter (\d+), gleichzeitig (\d+)", lauf("inhalt_pruefen.py")[1])
    if m and any(int(x) for x in m.groups()): sehen.append(f"inhalt_pruefen.py: {m[1]} Beruf und Alter, {m[2]} Ämter, {m[3]} Termine zur selben Zeit")
    _, n = lauf("namen.py", "zaehler"); lauf("entwuerfe.py", "liste"); lauf("kanonchronik.py")
    if hauptfiguren(): lauf("werwo.py", "raster", "--schreiben")
    t = ["---", "dokumentart: arbeit", "---", "# Datenbank Lundharde", "", f"*Stand {datetime.date.today().isoformat()}. Erzeugt von `Werkzeuge/pflege.py`. Arbeitsliste, kein Kanon.*", "",
         "## Bitte ansehen", ""] + ([f"- {x}" for x in sehen] or ["- nichts"]) + ["", "## Namensregister", "", f"- {n.split(chr(10))[0]} Einzeln: `python3 namen.py zaehler`"]
    neu = "\n".join(t) + "\n"; alt = open(BERICHT, encoding="utf-8").read() if os.path.exists(BERICHT) else ""
    ohne_stand = lambda x: re.sub(r"\*Stand \S+", "", x)
    if ohne_stand(alt) != ohne_stand(neu):   # sonst gäbe es jeden Tag einen Commit nur für das Datum
        with open(BERICHT, "w", encoding="utf-8") as f: f.write(neu)
    print(len(sehen), "Punkte →", os.path.relpath(BERICHT, VAULT))


if __name__ == "__main__": main()
