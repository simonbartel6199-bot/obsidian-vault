#!/usr/bin/env python3
"""Übersichten (.base) der Lundharde und der Abschnitt „Stichwortnotizen“ in Lundharde.md.
Alles andere in der Übersichtsnotiz ist von Hand geschrieben und bleibt. Aufruf: python3 hub_notiz.py"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quellen import *

BASES = {"Personen Lundharde": ("Personen", ["file.name", "alter", "rolle", "viertel", "organisation"]),
         "Bauwerke Lundharde": ("Bauwerke", ["file.name", "nummer", "stufe", "liegt_in", "zeit", "stil", "adresse"]),
         "Feste Lundharde": ("Feste und Termine", ["file.name", "wann", "quelle"]),
         "Vereine Lundharde": ("Vereine", ["file.name", "liegt_in"])}
for n, (ordner, felder) in BASES.items():
    t = [f'filters:\n  and:\n    - file.inFolder("10 Welten/Lundharde/Stichworte/{ordner}")\nviews:\n  - type: table\n    name: {n}\n    order:'] + [f"      - {f}" for f in felder]
    open(os.path.join(WELT, n + ".base"), "w", encoding="utf-8").write("\n".join(t) + "\n")
A, E = "<!-- erzeugt: hub_notiz.py -->", "<!-- Ende erzeugt -->"
z = [A, "## Stichwortnotizen", "", "*Aus den Bänden erzeugt (`Werkzeuge/alle_notizen.sh`). Maßgeblich sind die Bände.*", "", "| Bereich | Notizen |", "|---|---|"]
for d in sorted(os.listdir(STICH)): z.append(f"| {d} | {len(glob.glob(os.path.join(STICH, d, '**', '*.md'), recursive=True))} |")
z += ["", "Tabellen: " + " · ".join(f"[[{n}.base]]" for n in BASES), E]
p = os.path.join(WELT, "Lundharde.md"); t = lies(p); neu = "\n".join(z)
t = re.sub(re.escape(A) + ".*?" + re.escape(E), lambda m: neu, t, flags=re.S) if A in t else t.rstrip("\n") + "\n\n" + neu + "\n"
open(p, "w", encoding="utf-8").write(t)
print("Übersicht geschrieben")
