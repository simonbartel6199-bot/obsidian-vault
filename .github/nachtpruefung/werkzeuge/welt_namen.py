#!/usr/bin/env python3
"""Namensregister einer Welt mit eigener Werkzeuge/namen.py ohne Namensdatenbank (Lundharde): Das Register ist von Hand
geführt („Name **(3)** · …“), register() und ist() der Welt lesen es. Gemeldet wird nur, was sicher ist: Zahl im Register
kleiner als die Personen der Bände, Name fehlt im Register, mehr als fünf Vergaben. Eine zu hohe Zahl ist kein Befund, weil
ist() Personen ohne Alter nicht zählt. Adelsfamilien („von …“) und Vornamen mit Initiale werden ausgelassen.

  python3 -I welt_namen.py <Werkzeuge-Ordner> --json <Ausgabe>
"""
import json, os, re, sys

GRENZE = 5


def pruefen(register, vor, nach):
    zahl = {}
    for name, z, art, _ in register:
        k = (name, 'nach' if art == 'nach' else 'vor')
        zahl[k] = max(z, zahl.get(k, 0))
    res = {'zaehler_abweichend': [], 'ohne_registereintrag': [], 'gesperrt_oder_drueber': []}
    for art, zaehler in (('vor', vor), ('nach', nach)):
        for name, c in sorted(zaehler.items()):
            if name.startswith('von ') or re.search(r' [A-Z]\.$', name): continue
            z = zahl.get((name, art))
            if z is None: res['ohne_registereintrag'].append({'name': name, 'art': art, 'gezaehlt': c})
            elif z < c: res['zaehler_abweichend'].append({'name': name, 'art': art, 'register': z, 'gezaehlt': c})
            if c > GRENZE: res['gesperrt_oder_drueber'].append({'name': name, 'art': art, 'gezaehlt': c})
    return res


if __name__ == '__main__':
    ordner = os.path.abspath(sys.argv[1]); sys.path.insert(0, ordner)
    import namen
    v, n = namen.ist()
    json.dump(pruefen(namen.register(), v, n), open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False)
