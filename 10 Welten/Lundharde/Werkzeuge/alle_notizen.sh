#!/bin/sh
# Erzeugt alle Stichwortnotizen der Lundharde neu, in der richtigen Reihenfolge, und prüft sie.
# Aufruf im Ordner Werkzeuge: sh alle_notizen.sh
set -e
cd "$(dirname "$0")"
touch .laufbeginn; sleep 1
for s in personen.py personen_notizen.py bauwerke_notizen.py abschnitt_notizen.py hub_notiz.py nachbearbeitung.py; do
  echo "== $s"; python3 "$s" | tail -3
done
echo "== namen.py zaehler"; python3 namen.py zaehler --schreiben
echo "== personen_ids.py abschluss"; python3 personen_ids.py abschluss
echo "== weltdb.py bauen"; python3 weltdb.py bauen
echo "== eigenschaften.py"; python3 eigenschaften.py
echo "== pruefen_personen.py"; python3 pruefen_personen.py | tail -12
