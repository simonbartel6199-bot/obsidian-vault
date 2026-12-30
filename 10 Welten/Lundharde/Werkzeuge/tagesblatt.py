#!/usr/bin/env python3
"""Tagesblatt: Wetter, Sonne und Termine der sieben Tage nach der Zeit der Geschichte (spätester Eintrag der Chronik).
  python3 tagesblatt.py [--bis "2026-12-20 17:45"]
Schreibt Erzählgrundlagen/Wetterchronik_Lundharde.md (Teil unter der Marke) und Tagesblatt_Lundharde.md. Ohne Einträge in der
Chronik und ohne --bis passiert nichts. Ligen und Rennen rechnet es nicht: Dafür gibt es in der Lundharde noch keine Spielpläne."""
import datetime as dt, os, sys
import sonne, sport_gemeinsam as SG, termine, wetter
from quellen import ERZ
TAGE = 7
a = sys.argv[1:]
bis = SG.zeitpunkt_lesen(a[1]) if len(a) >= 2 and a[0] == "--bis" else SG.zeit_der_geschichte()
if not bis: sys.exit(print("Keine Zeit der Geschichte (Chronik leer); nichts zu rechnen."))
wetter.chronik(bis)
z = ["---\ndokumentart: arbeit\n---\n", "# Tagesblatt Lundharde\n", "**Kennzeichnung:** erzeugt; nicht von Hand ändern. Ein Vorschlag: Was erzählt ist, gilt.\n",
     f"*Zeit der Geschichte: {bis:%d.%m.%Y, %H:%M} Uhr*\n", "## Wetter\n"] + wetter.blatt(bis, TAGE) + ["", "## Sonne\n"]
z += [f"- {d:%d.%m.%Y}: {sonne.zeile(d)}" for d in (bis.date() + dt.timedelta(days=k) for k in range(TAGE + 1))] + ["", "## Termine\n"] + termine.blatt(bis, TAGE)
open(os.path.join(ERZ, "Tagesblatt_Lundharde.md"), "w", encoding="utf-8").write("\n".join(z) + "\n"); print("Tagesblatt geschrieben")
