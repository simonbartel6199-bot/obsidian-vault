#!/usr/bin/env python3
"""Baut eine kleine Welt mit absichtlichen Fehlern und prüft, ob form.py und abgleich.py genau diese finden.

  python3 -I -m unittest discover -s .github/nachtpruefung/tests
"""
import json, os, subprocess, sys, tempfile, unittest

WZ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'werkzeuge')


def lauf(skript, dateien):
    with tempfile.TemporaryDirectory() as v:
        for pfad, text in dateien.items():
            p = os.path.join(v, 'W', pfad)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(text)
        r = subprocess.run([sys.executable, '-I', os.path.join(WZ, skript), v, 'W'], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)


NOTIZ = '---\nquelle: ["Band_A"]\nhoehe: 999 m\n---\n# N\n{}\n## Fundstellen\n- [[Band_B#1 · X]]\n'
BAENDE = {'Bände/Band_A.md': 'Es sind **ca. 329** Beschäftigte und 7,5 km.', 'Bände/Band_B.md': 'Der Turm ist 42 m hoch, 60 % Eis.'}


class Form(unittest.TestCase):
    def test_tabelle(self):
        d = lauf('form.py', {'A.md': '| a | b |\n|---|---|\n| [[X|Y]] | 2 |\n| 1 | 2 | 3 |\n\n```\n| a | b |\n|---|---|\n| 1 |\n```\n'})
        self.assertEqual([x['zeile'] for x in d['tabelle_zeile_abweichend']], [4])
        self.assertEqual(d['zaun_offen'], [])

    def test_zaun_und_abschnitt(self):
        d = lauf('form.py', {'A.md': '## 1 · A\n### 1.1 B\n## 1 · C\n```\noffen\n', 'B.md': '# Teil I\n## 1 A\n# Teil II\n## 1 A\n'})
        self.assertEqual(len(d['zaun_offen']), 1)
        self.assertEqual([(x['dokument'], x['zeile']) for x in d['abschnitt_nummer_doppelt']], [('A', 3)])

    def test_kennung_und_bauwerksbuch(self):
        d = lauf('form.py', {'Bände/Gebaeudefuehrer.md': '### ST-01 · Haus\n', 'Bände/Bauwerksbuch_Burg.md': '## 3 · A\n### 3.1 B\n',
                             'A.md': 'ST-01, ST-99, HLF-20; BWB Burg 3.1, BWB Burg 3.7, BWB Turm 1; BWB Burg\n'})
        self.assertEqual([x['nummer'] for x in d['kennung_unbekannt']], ['ST-99'])
        self.assertEqual(len(d['bauwerk_abschnitt_fehlt']), 2)


class Abgleich(unittest.TestCase):
    def zahlen(self, satz):
        d = lauf('abgleich.py', {**BAENDE, 'Stichworte/N.md': NOTIZ.format(satz)})
        return [x['befund'] for x in d['zahl_nicht_belegt']]

    def test_belegte_zahlen(self):
        self.assertEqual(self.zahlen('329 Beschäftigte, 7,5 km, 42 m, 60 Prozent, 24 × 25 km, 50 Jahre'), [])

    def test_falsche_zahl_falsche_einheit_und_prozent(self):
        self.assertEqual(len(self.zahlen('300 Beschäftigte')), 1)
        self.assertEqual(len(self.zahlen('42 km')), 1)
        self.assertEqual(len(self.zahlen('61 % Eis')), 1)

    def test_quellen(self):
        d = lauf('abgleich.py', {**BAENDE, 'Stichworte/O.md': '# O\n', 'Stichworte/P.md': '---\nquelle: ["Band_C"]\n---\n',
                                 'Stichworte/Q.md': '---\nquelle:\n  - "[[Band_A]]"\n---\n'})
        self.assertEqual([x['dokument'] for x in d['quelle_fehlt']], ['O'])
        self.assertEqual([x['dokument'] for x in d['quelle_unbekannt']], ['P'])

    def test_wohnsitz(self):
        wohn = '| **Wohnort** | {} |\n'
        d = lauf('abgleich.py', {'Bände/Hausbuch_Muehlweg_3.md': 'Annas Küche', 'Bände/Vollprofil_Anna_A.md': wohn.format('Mühlweg 3'),
                                 'Bände/Vollprofil_Bert_B.md': wohn.format('Mühlweg 3 ([[Hausbuch_Muehlweg_3|Hausbuch]])')})
        self.assertEqual([x['dokument'] for x in d['wohnsitz_nicht_im_haus']], ['Vollprofil_Bert_B'])
        self.assertEqual(d['geprueft']['wohnsitz_nicht_im_haus'], 2)


if __name__ == '__main__':
    unittest.main()
