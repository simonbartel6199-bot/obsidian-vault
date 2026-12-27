#!/bin/sh
# Erzeugt alle Grafiken und Lesefassungen nach 10 Welten/Firbrook II/Grafiken/.
# Aufruf: sh alle_grafiken.sh (läuft auch am Ende von Werkzeuge/alle_notizen.sh und in der GitHub Action „Grafiken“).
set -e
cd "$(dirname "$0")"
# Firbrook II: persönliche Kalender und Beziehungsnetz erst, wenn es Hauptfiguren gibt
for s in stadtkalender.py feuerwehr_organigramme.py funkkommunikation.py; do
  python3 -I "$s"
done
