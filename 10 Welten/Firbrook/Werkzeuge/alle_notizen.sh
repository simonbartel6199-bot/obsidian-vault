#!/bin/sh
# Erzeugt alle Stichwortnotizen neu, in der richtigen Reihenfolge, und prüft sie.
# Aufruf im Ordner Werkzeuge: sh alle_notizen.sh
set -e
cd "$(dirname "$0")"
touch .laufbeginn; sleep 1
for s in personen.py personen_notizen.py geschichte_notizen.py bauwerke_notizen.py teilorte_notizen.py \
         organisationen_notizen.py strassen_notizen.py natur_notizen.py einzelorte_notizen.py \
         ereignisse_notizen.py feste_notizen.py orte_notizen.py hub_notiz.py nachbearbeitung.py; do
  echo "== $s"; python3 "$s" | tail -2
done
echo "== planraeume.py (Räume der Grundrisspläne)"; python3 planraeume.py
echo "== namen.py schreiben (Namensregister aus Vorrat und Weltdatenbank)"; python3 namen.py schreiben
echo "== personen_ids.py abschluss"; python3 personen_ids.py abschluss
echo "== eigenschaften.py (Ort, Arbeit, Familie, Geburtstag in die Personennotizen)"; python3 eigenschaften.py
echo "== pruefen_personen.py"; python3 pruefen_personen.py | tail -8
echo "== Grafiken"; sh Grafiken/alle_grafiken.sh
