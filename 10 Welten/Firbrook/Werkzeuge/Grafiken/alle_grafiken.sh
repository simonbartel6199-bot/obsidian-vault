#!/bin/sh
# Erzeugt alle Grafiken und Lesefassungen nach 10 Welten/Firbrook/Grafiken/.
# Aufruf: sh alle_grafiken.sh (läuft auch am Ende von Werkzeuge/alle_notizen.sh und in der GitHub Action „Grafiken“).
set -e
cd "$(dirname "$0")"
for s in stadtkalender.py persoenliche_kalender.py beziehungsnetz.py beziehungsdynamik.py feuerwehr_organigramme.py funkkommunikation.py; do
  python3 -I "$s"
done
