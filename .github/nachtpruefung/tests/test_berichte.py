#!/usr/bin/env python3
"""Löschen und Zusammenfassen der Berichte. python3 -I -m unittest discover -s .github/nachtpruefung/tests"""
import os, sys, tempfile, unicodedata, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import berichte as b  # noqa: E402

KOPF = '---\ntyp: bericht\nabarbeiten: true\n---\n# N\n\n## Inhaltlich (Claude)\n\n'
ENDE = '\n## Gesamtstand\n\n| x |\n'


class Berichte(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.v = self.t.name; os.makedirs(self.v + '/00 Inbox')

    def tearDown(self):
        self.t.cleanup()

    def leg(self, name, text, kopf=KOPF):
        b.schreiben(f'{self.v}/00 Inbox/{name}.md', kopf + text + ENDE)

    def da(self):
        return sorted(os.listdir(self.v + '/00 Inbox'))

    def lies(self, name):
        return b.lesen(f'{self.v}/00 Inbox/{name}.md')

    def test_abgearbeitet_wird_geloescht(self):
        self.leg('Nachtprüfung Firbrook 2026-01-01', '- [x] **Fehler** · A\n'); self.leg('Nachtprüfung Klonkriege 2026-01-01', '- [ ] **Fehler** · B\n')
        b.fertig(self.v); self.assertEqual(self.da(), ['Nachtprüfung Klonkriege 2026-01-01.md'])

    def test_zusammenfassen_ueber_mehrere_tage(self):
        self.leg('Nachtprüfung Firbrook 2026-01-01', '- [ ] **Fehler** · A\n  - Unterpunkt\n- [x] **Fehler** · erledigt\n')
        self.leg('Nachtprüfung Firbrook 2026-01-02', '- [ ] **Fehler** · B\n'); b.fertig(self.v)
        self.leg('Nachtprüfung Firbrook 2026-01-03', '- [ ] **Fehler** · C\n- [ ] **Fehler** · A\n'); b.fertig(self.v)
        self.assertEqual(self.da(), ['Nachtprüfung Firbrook 2026-01-03.md']); t = self.lies('Nachtprüfung Firbrook 2026-01-03')
        self.assertEqual([(h, x.split(' · ')[1][0]) for o, h, _, x in b.punkte(t, '2026-01-03')], [('2026-01-03', 'C'), ('2026-01-03', 'A'), ('2026-01-02', 'B')])
        self.assertNotIn('erledigt', t); self.assertEqual(t.count(b.FRUEHER), 1); self.assertIn('## Gesamtstand', t)

    def test_herkunft_und_unterpunkte_bleiben(self):
        self.leg('Nachtprüfung Firbrook 2026-01-01', '- [ ] **Fehler** · A\n  - Unterpunkt\n')
        for tag in (2, 3):
            self.leg(f'Nachtprüfung Firbrook 2026-01-0{tag}', f'- [ ] **Fehler** · N{tag}\n'); b.fertig(self.v)
        p = b.punkte(self.lies('Nachtprüfung Firbrook 2026-01-03'), '2026-01-03')
        self.assertEqual([x[1] for x in p], ['2026-01-03', '2026-01-02', '2026-01-01']); self.assertIn('  - Unterpunkt', p[2][3])

    def test_leerer_neuer_laesst_alten_stehen(self):
        self.leg('Nachtprüfung Firbrook 2026-01-01', '- [ ] **Fehler** · A\n'); self.leg('Nachtprüfung Firbrook 2026-01-02', 'Nichts.\n')
        b.fertig(self.v); self.assertEqual(self.da(), ['Nachtprüfung Firbrook 2026-01-01.md'])

    def test_unberuehrt(self):
        self.leg('Nachtprüfung 2026-01-01', '- [x] A\n'); self.leg('Nachtprüfung Firbrook 2026-01-01', b.MARKE); self.leg('Nachtprüfung Firbrook 2026-01-02', 'x', '---\ntyp: bericht\n---\n')
        b.fertig(self.v); self.assertEqual(len(self.da()), 3)

    def test_zerlegte_umlaute(self):
        self.leg(unicodedata.normalize('NFD', 'Nachtprüfung Firbrook 2026-01-01'), '- [x] A\n'); b.fertig(self.v); self.assertEqual(self.da(), [])

    def test_skriptbefund_erledigt_und_abhaken(self):
        self.leg('Nachtprüfung Firbrook 2026-01-01', '- [ ] X %%fp:aaaaaaaaaaaa%%\n- [ ] Y %%fp:bbbbbbbbbbbb%%\n- [ ] **Fehler** · Z\n')
        self.assertEqual(b.geloeste_abhaken(self.v, 'Firbrook', {'bbbbbbbbbbbb'}), 1); t = self.lies('Nachtprüfung Firbrook 2026-01-01')
        self.assertEqual([o for o, *_ in b.punkte(t, '')], [False, True, True])
        t, n = b.abhaken(t, {b.kennung('- [ ] **Fehler** · Z'), 'bbbbbb'}); self.assertEqual(n, 2)

    def test_kaestchen(self):
        self.assertEqual(b.als_kaestchen('- **Fehler / Rückfrage** · A\n- Gelesen: B\n  - c'), '- [ ] **Fehler / Rückfrage** · A\n- Gelesen: B\n  - c')


if __name__ == '__main__':
    unittest.main()
