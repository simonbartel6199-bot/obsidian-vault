#!/usr/bin/env python3
"""Tagesblatt zur Zeit der Geschichte: rechnet Wetter, Ligen und Motorsport bis zum spätesten Zeitpunkt der Chronik und
schreibt das Tagesblatt mit Wetter, Spielen und Rennen der nächsten Tage.

Aufruf im Ordner Werkzeuge (so ruft es auch die GitHub Action .github/workflows/spieltage.yml auf):
  python3 sport.py                         Zeit der Geschichte aus ../Erzählgrundlagen/Chronik_Firbrook.md
  python3 sport.py --bis "2026-12-20 17:45"   Zeitpunkt von Hand
Ohne Einträge in der Chronik und ohne --bis passiert nichts.

Schreibt: ../Erzählgrundlagen/Wetterchronik_Firbrook.md (wetter.py), ../Erzählgrundlagen/Sportchronik_Firbrook.md (ligen.py), ../Erzählgrundlagen/Motorsportchronik_Firbrook.md
(motorsport.py, sobald das erste Rennwochenende erreicht ist) und ../Erzählgrundlagen/Tagesblatt_Firbrook.md."""
import os, sys, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sport_gemeinsam as SG, ligen, motorsport, wetter, sonne, termine

HIER = os.path.dirname(os.path.abspath(__file__))
TAGE = 7


def saison_fuer(tag):
    erste = {}
    for datei, felder in [("fussball", ["nfl", "wfc"]), ("handball", ["frauen", "maenner"]), ("eishockey", ["spiele"])]:
        d = json.load(open(os.path.join(HIER, f"spielplan_{datei}.json"), encoding="utf-8"))
        for s, inhalt in d.items():
            for f in felder:
                for g in inhalt[f]:
                    erste[s] = min(erste.get(s, g["datum"]), g["datum"])
    laufend = [s for s, a in erste.items() if a <= tag.isoformat()]
    return max(laufend) if laufend else None


def main():
    a = sys.argv[1:]
    bis = SG.zeitpunkt_lesen(a[1]) if len(a) >= 2 and a[0] == "--bis" else SG.zeit_der_geschichte()
    if not bis:
        print("Keine Zeit der Geschichte (Chronik leer); nichts zu rechnen."); return
    print("Zeit der Geschichte:", bis.strftime("%d.%m.%Y %H:%M"))
    saison = saison_fuer(bis.date())
    blatt = ["---\ndokumentart: arbeit\n---\n", "# Tagesblatt Firbrook\n",   # erzeugt, nur Vorschlag (Simon, 25.12.2026)
             "**Kennzeichnung:** erzeugt; nicht von Hand ändern.\n",
             "*Wie es war: [[Wetterchronik_Firbrook|Wetterchronik]], [[Sportchronik_Firbrook|Sportchronik]], [[Motorsportchronik_Firbrook|Motorsportchronik]] · "
             "Spiele aller Vereine: [[Spielplaene|Spielpläne]], [[Rennkalender]] · wie festgelegt wird: "
             "[[Regeln_Storytelling_Firbrook#16 · Rückspeisung, Chronik, Nachrichtenprotokoll|Regeln Storytelling, Kapitel 16]]*\n",
             f"**Zweck:** das Wetter, die Termine, die Spiele der Vereine aus dem Tal und die Rennen am Ring in den {TAGE} Tagen nach der Zeit der "
             "Geschichte, mit einem **vorgeschlagenen** Verlauf. Der Vorschlag gilt, bis die Geschichte etwas anderes erzählt; was erzählt ist, "
             "steht als Festlegung in der Wetter-, Sport- oder Motorsportchronik und wird beim nächsten Rechnen eingehalten. Die Figuren wissen "
             "nur, was bis zur Uhrzeit ihrer Szene gespielt ist; das Wetter der kommenden Tage kennen sie als Vorhersage.\n",
             f"*Zeit der Geschichte: {ligen.datum(bis.date().isoformat())}, {bis.strftime('%H:%M')} Uhr · gerechnet bis "
             f"{ligen.datum((bis + dt.timedelta(days=TAGE)).date().isoformat())}, Ende des Tages.*\n", "---\n", "## Wetter\n"]
    wetter.chronik(bis)
    blatt += wetter.blatt(bis, TAGE)
    blatt += ["", "**Sonne über den Graten** (wann sie an diesen Orten über die Berge kommt und dahinter verschwindet; bei Wolken oder Nebel nur hinter den Wolken):", ""]
    for k in range(TAGE + 1):
        t = bis.date() + dt.timedelta(days=k)
        blatt.append(f"- {ligen.datum(t.isoformat())}: {sonne.zeile(t)}")
    blatt += ["", "---\n", "## Termine\n",
              "*Aus dem [[Terminkalender]] ohne die laufenden Termine (Kapitel 1) und aus den [[Persoenliche_Terminkalender|Persönlichen Terminkalendern]]. "
              "Was nur mit Bedingung stattfindet (Heimspiel, Wetter, Ferien), steht nicht hier; dafür die Kalender selbst.*", ""]
    blatt += termine.blatt(bis, TAGE)
    blatt += ["", "---\n", "## Ligen und Pokale\n"]
    if saison:
        P = f"../Bände/Ligaspielplaene_{saison.replace('/', '_')}.md"
        if not os.path.exists(os.path.join(HIER, P)): ligen.plaene(saison)
        ligen.ergebnisse(saison, bis)
        zeilen, hinweise = ligen.blatt(saison, bis, TAGE)
        blatt += zeilen or ["*In diesen Tagen spielt kein Verein aus dem Tal.*"]
        if hinweise: blatt += ["", "**Hinweise:**"] + [f"- {h}" for h in hinweise]
    else:
        blatt.append("*Keine Saison hat begonnen.*")
    blatt += ["", "---\n", "## Am Ring\n"]
    sitz = motorsport.sitzungen()
    if sitz and sitz[0]["beginn"] <= bis: motorsport.ergebnisse(bis)
    zeilen, hinweise = motorsport.blatt(bis, TAGE)
    blatt += zeilen or ["*In diesen Tagen fährt am Ring niemand Rennen.*"]
    if hinweise: blatt += ["", "**Hinweise:**"] + [f"- {h}" for h in hinweise]
    f = os.path.join(HIER, "..", "Erzählgrundlagen", "Tagesblatt_Firbrook.md")
    open(f, "w", encoding="utf-8").write("\n".join(blatt) + "\n"); print("geschrieben:", os.path.relpath(f, HIER))


if __name__ == "__main__":
    main()
