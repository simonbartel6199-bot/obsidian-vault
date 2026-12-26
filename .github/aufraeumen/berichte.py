#!/usr/bin/env python3
"""Löscht wiederkehrende Prüfberichte, die älter als zwei Tage sind.

  berichte.py <vault> [--tage N] [--heute JJJJ-MM-TT] [--probe]

Jede Prüfung schreibt jeden Tag einen neuen Bericht, und der jeweils neueste enthält alle
offenen Befunde. Ältere Berichte werden deshalb nicht gebraucht; die Geschichte steht in git.

Gelöscht wird ein Bericht, dessen Datum im Dateinamen mehr als N Tage (Vorgabe 2) vor heute
liegt (Europe/Berlin). Am 17.12. bleiben also die Berichte vom 15., 16. und 17. Der neueste
Bericht jeder Art bleibt immer stehen, auch wenn er älter ist.

Nur diese Arten werden angefasst (alles andere, auch einmalige Berichte in 00 Inbox, bleibt):
  00 Inbox/Nachtprüfung [<Welt> ]JJJJ-MM-TT.md                Claude, Nachtprüfung (je Welt)
  00 Inbox/Befundbericht JJJJ-MM-TT.md                        gemeinsamer Befundbericht
  .github/befunde/berichte/JJJJ-MM-TT-rN.md                   Archiv des Befundberichts
  .github/befunde/stand/JJJJ-MM-TT.json                       Tagesstand des Befundberichts
  .github/befunde/alt/Befundbericht JJJJ-MM-TT*.md            alte Fassungen des Befundberichts
  10 Welten/<Welt>/Werkzeuge/ChatGPT/Prüfberichte/JJJJ-MM-TT-*.md        ChatGPT, inhaltlich
  10 Welten/<Welt>/Werkzeuge/ChatGPT/Technische_Pruefung/JJJJMMTTT*.json ChatGPT, technisch

Mit --probe wird nur aufgelistet. Ausgabe: JSON mit den gelöschten (bzw. zu löschenden) Pfaden.
"""
import datetime
import glob
import json
import os
import re
import sys

ARTEN = [
    ('Nachtprüfung', '00 Inbox/Nachtprüfung *.md', r'Nachtprüfung (?:[^/\d][^/]*? )?(\d{4})-(\d{2})-(\d{2})\.md$'),
    ('Befundbericht', '00 Inbox/Befundbericht *.md', r'Befundbericht (\d{4})-(\d{2})-(\d{2})\.md$'),
    ('Befundbericht-Archiv', '.github/befunde/berichte/*.md', r'(\d{4})-(\d{2})-(\d{2})-r\d+\.md$'),
    ('Befundbericht-Stand', '.github/befunde/stand/*.json', r'(\d{4})-(\d{2})-(\d{2})\.json$'),
    ('Befundbericht-alt', '.github/befunde/alt/*.md', r'Befundbericht (\d{4})-(\d{2})-(\d{2})[^/]*\.md$'),
    ('ChatGPT-inhaltlich', '10 Welten/*/Werkzeuge/ChatGPT/Prüfberichte/*.md', r'(\d{4})-(\d{2})-(\d{2})-[^/]+\.md$'),
    ('ChatGPT-technisch', '10 Welten/*/Werkzeuge/ChatGPT/Technische_Pruefung/*.json', r'(\d{4})(\d{2})(\d{2})T[^/]*\.json$'),
]


def heute_berlin():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('Europe/Berlin')).date()
    except Exception:
        return datetime.date.today()


def welt_im_namen(pfad):
    """Welt im Namen einer Nachtprüfung; Berichte ohne Welt (bis 26.12.2026) gehören zu Firbrook."""
    m = re.match(r'Nachtprüfung (?:([^\d].*?) )?\d{4}-', os.path.basename(pfad))
    return (m[1] or 'Firbrook') if m else ''


def kandidaten(vault, grenze):
    """Gibt je Art die zu löschenden Dateien zurück; der neueste Bericht jeder Art bleibt."""
    weg = []
    for art, muster, datum_re in ARTEN:
        gruppen = {}
        for pfad in glob.glob(os.path.join(vault, muster)):
            m = re.search(datum_re, pfad.replace(os.sep, '/'))
            if not m or not os.path.isfile(pfad):
                continue
            try:
                datum = datetime.date(*(int(g) for g in m.groups()))
            except ValueError:
                continue
            # je Welt bzw. Ordner getrennt, damit jede Welt ihren neuesten Bericht behält
            gruppen.setdefault((os.path.dirname(pfad), welt_im_namen(pfad)), []).append((datum, pfad))
        for liste in gruppen.values():
            liste.sort()
            neuester = liste[-1][1]
            for datum, pfad in liste:
                if datum < grenze and pfad != neuester:
                    weg.append((art, datum.isoformat(), pfad))
    return weg


def main(argv):
    vault = argv[0] if argv and not argv[0].startswith('-') else '.'

    def wert(name, vorgabe=None):
        if name not in argv:
            return vorgabe
        i = argv.index(name) + 1
        if i >= len(argv):
            sys.exit(f'{name} braucht einen Wert')
        return argv[i]

    tage = int(wert('--tage', '2'))
    heute = datetime.date.fromisoformat(wert('--heute')) if wert('--heute') else heute_berlin()
    grenze = heute - datetime.timedelta(days=tage)
    probe = '--probe' in argv

    weg = kandidaten(vault, grenze)
    if not probe:
        for _, _, pfad in weg:
            os.remove(pfad)
    print(json.dumps({'heute': heute.isoformat(), 'behalten_ab': grenze.isoformat(), 'probe': probe,
                      'geloescht' if not probe else 'wuerde_loeschen':
                          [{'art': a, 'datum': d, 'pfad': os.path.relpath(p, vault).replace(os.sep, '/')}
                           for a, d, p in weg]},
                     ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
