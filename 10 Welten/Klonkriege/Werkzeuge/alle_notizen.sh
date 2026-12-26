#!/bin/sh
# Prüflauf nach jeder Änderung an einer Notiz. Diese Welt hat keine erzeugten Notizen: Die Notizen sind selbst der Kanon.
# Baut die Datenbank, prüft sie und lässt die Werkzeugtests laufen. Aufruf: sh alle_notizen.sh
set -e
cd "$(dirname "$0")"
python3 weltdb.py bauen
python3 weltdb.py selbst | tail -1
python3 weltdb.py pruefen
python3 tests/tests.py
