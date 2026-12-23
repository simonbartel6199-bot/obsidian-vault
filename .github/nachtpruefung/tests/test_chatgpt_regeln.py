#!/usr/bin/env python3
"""Die aus der technischen Prüfung von ChatGPT übernommenen Regeln: je ein richtiger und ein falscher Fall.

  python3 -I -m unittest discover -s .github/nachtpruefung/tests
"""
import json, os, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import nacht  # noqa: E402


def welt(dateien):
    d = tempfile.mkdtemp()
    for pfad, text in dateien.items():
        p = os.path.join(d, pfad)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(text)
    return d


class Regeln(unittest.TestCase):
    def test_vollprofil_alter(self):
        w = welt({'Bände/Rahmenfestlegung.md': '| Zeitpunkt | Altersangaben rechnen mit dem Weltjahr 2026. |',
                  'Bände/Vollprofil_A.md': '| **Geburtsdatum** | 6. Januar 1999 · 27 Jahre |',
                  'Bände/Vollprofil_B.md': '| **Geburtsdatum** | 20. Dezember 2000 · 25 Jahre |',
                  'Bände/Vollprofil_C.md': '| **Geburtsdatum** | 3. März 1990 · 40 Jahre |',
                  'Bände/Vollprofil_D.md': '| **Geburtsdatum** | 17. Mai 1998 (28) |',
                  'Bände/Vollprofil_E.md': '| **Geburtsdatum** | 14. März 2003 (30) |'})
        r = nacht.vollprofil_alter(os.path.join(w, 'Bände'))
        self.assertEqual([x['dokument'] for x in r], ['Vollprofil_C', 'Vollprofil_E'])

    def test_wochenende(self):
        w = welt({'Bände/Rennkalender.md': '| Sa/So 25./26.09.2027 | ok |\n| Sa/So 30.09./01.10.2028 | ok |\n'
                                           '| Sa/So 26./27.09.2027 | falsch |\n| Sa/So 31./32.12.2027 | kein Datum |'})
        r = nacht.wochenenden(w)
        self.assertEqual([x['termin'] for x in r], ['Sa/So 26./27.09.2027', 'Sa/So 31./32.12.2027'])

    def test_massen(self):
        w = welt({'Bände/Fuhrparkdokument_X.md':
                  'Leergewicht **12.900 kg**, zulässige Gesamtmasse **16.000 kg**.\n'
                  '| Wagen | 5.920 kg leer, 10.500 kg Nutzlast, zulässige Gesamtmasse 16.000 kg |\n'
                  'Leergewicht 3.600 kg, zulässige Gesamtmasse **3.500 kg**.\n'})
        r = nacht.massen(os.path.join(w, 'Bände'))
        self.assertEqual([x['zeile'] for x in r], [2, 3])

    def test_ids_und_syntax(self):
        w = welt({'Werkzeuge/personen_ids.json': json.dumps({'personen': [{'id': 'P-1'}, {'id': 'P-2'}, {'id': 'P-1'}]}),
                  'Werkzeuge/kaputt.json': '{"a": ',
                  'Werkzeuge/kaputt.py': 'def f(:\n',
                  'Werkzeuge/gut.py': 'x = 1\n'})
        self.assertEqual(nacht.person_ids(w), [{'nummer': 'P-1', 'eintraege': 2}])
        self.assertEqual(sorted(x['datei'] for x in nacht.syntax(w)), ['Werkzeuge/kaputt.json', 'Werkzeuge/kaputt.py'])


if __name__ == '__main__':
    unittest.main()
