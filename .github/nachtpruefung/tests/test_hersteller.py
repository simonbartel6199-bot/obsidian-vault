#!/usr/bin/env python3
"""Prüft hersteller.py an einem kleinen Fuhrparkdokument: Auslesen, Farben außen vor, Vergleich mit der Referenz,
kW gegen PS, Rechercheliste und Eintragen mit Quellenpflicht.

  python3 -I -m unittest discover -s .github/nachtpruefung/tests
"""
import json, os, subprocess, sys, tempfile, unittest

SK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'werkzeuge', 'hersteller.py')

DOK = """# Fuhrparkdokument Test

## 3 · Fahrzeuge

### Charger · Dodge Charger SRT Hellcat · 2023 · Hof

- **Antrieb:** 6,2-l-HEMI-V8 mit Kompressor, 527 kW (717 PS) und 881 Nm; Achtgang-Automatik, Hinterradantrieb.
- **Maße und Massen:** 5.100 × 1.905 × 1.478 mm; Radstand 3.058 mm; Leergewicht rund 2.075 kg.
- **Ausführung:** Weiß, 20-Zoll-Räder, 900 kW Phantasieanlage.

### 1/10-1 · KdoW · 2023 · Halle

**Fahrgestell und Motor.** Ford Ranger Wildtrak mit Allradantrieb, 151 kW (250 PS).

**Maße und Massen.** **5,37 × 1,92 × 1,88 m**, zulässige Gesamtmasse **3.280 kg**.

**Folierung.** Rot nach RAL 3000, 4 × 2 × 1 m Streifen.

| Kennung | Fahrgestell | L × B × H | zul. Gesamtmasse |
|---|---|---|---|
| 1/10-1 | Ford Ranger Wildtrak | 5,37 × 1,92 × 1,88 m | 3.280 kg |
"""

REF = {'modelle': {
    'Dodge Charger SRT Hellcat|2023': {'werte': {
        'leistung_kw': {'wert': 527, 'quelle': 'https://example.org/a', 'abgerufen': '2026-12-27'},
        'laenge_mm': {'wert': 5040, 'quelle': 'https://example.org/a', 'abgerufen': '2026-12-27'},
        'leergewicht_kg': {'wert': 2120, 'quelle': 'https://example.org/a', 'abgerufen': '2026-12-27'},
        'antrieb': {'wert': ['hinterrad'], 'quelle': 'https://example.org/a', 'abgerufen': '2026-12-27'},
        'breite_mm': {'nicht_pruefbar': 'nur mit Spiegeln angegeben'}}}}}


def schreib(p, text):
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)


def lauf(*args, ref=None, neu=None):
    with tempfile.TemporaryDirectory() as v:
        p = os.path.join(v, '10 Welten', 'W', 'Bände')
        os.makedirs(p)
        schreib(os.path.join(p, 'Fuhrparkdokument_Test.md'), DOK)
        rp = os.path.join(v, 'ref.json')
        schreib(rp, json.dumps(ref or {'modelle': {}}))
        if neu is not None:
            np_ = os.path.join(v, 'neu.json')
            schreib(np_, json.dumps(neu))
            r = subprocess.run([sys.executable, '-I', SK, 'eintragen', np_, '--referenz', rp], capture_output=True, text=True)
            with open(rp, encoding='utf-8') as f:
                return json.loads(r.stdout), json.load(f)
        r = subprocess.run([sys.executable, '-I', SK, args[0], v, '--welt', 'W', '--referenz', rp, *args[1:]],
                           capture_output=True, text=True, check=True)
        return json.loads(r.stdout)


class Hersteller(unittest.TestCase):
    def test_auszug(self):
        d = lauf('auszug')
        ch = next(x for x in d if x['fahrzeug'] == 'Charger')
        m = {a['merkmal']: a.get('wert') for a in ch['angaben']}
        self.assertEqual(m['leistung_kw'], 527)
        self.assertEqual(m['leistung_ps'], 717)
        self.assertEqual(m['hubraum_l'], 6.2)
        self.assertEqual(m['zylinder'], 8)
        self.assertEqual(m['gaenge'], 8)
        self.assertEqual(m['antrieb'], 'hinterrad')
        self.assertEqual((m['laenge_mm'], m['breite_mm'], m['radstand_mm']), (5100, 1905, 3058))
        # Ausführung (Farbe, Ausstattung) bleibt außen vor
        self.assertNotIn(900, m.values())
        kd = [x for x in d if x['fahrzeug'] == '1/10-1']
        self.assertEqual(len(kd), 2)                                 # Abschnitt und Tabellenzeile
        self.assertEqual({x['schluessel'] for x in kd}, {'Ford Ranger Wildtrak|2023'})
        self.assertNotIn(4000, [a.get('wert') for x in kd for a in x['angaben']])   # Folierung nicht gelesen

    def test_pruefen(self):
        d = lauf('pruefen', ref=REF)
        ab = {b['merkmal'].split(' ')[0]: b for b in d['befunde'] if b['art'] == 'hersteller_abweichung'}
        self.assertIn('laenge_mm', ab)                               # 5.100 gegen 5.040
        self.assertEqual(ab['laenge_mm']['quelle'], 'https://example.org/a')
        self.assertNotIn('leergewicht_kg', ab)                       # „rund“: 2.075 gegen 2.120 liegt in 3 %
        self.assertNotIn('leistung_kw', ab)
        self.assertNotIn('antrieb', ab)
        self.assertNotIn('breite_mm', ab)                            # nicht prüfbar
        kwps = [b for b in d['befunde'] if b['art'] == 'hersteller_kw_ps']
        self.assertEqual([b['fahrzeug'] for b in kwps], ['1/10-1'])  # 151 kW sind 205 PS, nicht 250
        self.assertEqual(d['geprueft']['hersteller_abweichung'], 4)

    def test_offen(self):
        d = lauf('offen', ref=REF)
        schl = [m['schluessel'] for m in d['modelle']]
        self.assertIn('Ford Ranger Wildtrak|2023', schl)
        ch = next(m for m in d['modelle'] if m['schluessel'].startswith('Dodge'))
        self.assertNotIn('leistung_kw', ch['merkmale'])
        self.assertIn('drehmoment_nm', ch['merkmale'])
        self.assertEqual(len(lauf('offen', '--max', '1', ref=REF)['modelle']), 1)

    def test_eintragen(self):
        neu = {'modelle': {'Ford Ranger Wildtrak|2023': {'werte': {
            'laenge_mm': {'wert': 5370, 'quelle': 'https://example.org/f', 'abgerufen': '2026-12-27'},
            'breite_mm': {'wert': 1918},                                            # ohne Quelle: abgelehnt
            'farbe': {'wert': 'rot', 'quelle': 'https://example.org/f', 'abgerufen': '2026-12-27'},   # kein Merkmal
            'hoehe_mm': {'nicht_pruefbar': 'Aufbau ändert die Höhe'}}}}}
        r, ref = lauf(neu=neu)
        self.assertEqual(r['uebernommen'], 2)
        self.assertEqual(len(r['fehler']), 2)
        self.assertEqual(set(ref['modelle']['Ford Ranger Wildtrak|2023']['werte']), {'laenge_mm', 'hoehe_mm'})


if __name__ == '__main__':
    unittest.main()
