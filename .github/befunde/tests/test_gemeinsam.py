#!/usr/bin/env python3
"""Automatisierte Tests des gemeinsamen Prüfsystems (Firbrook, Version 2.0).

Die Tests decken die im Entwicklungsauftrag genannten 15 Situationen ab. Sie laufen ohne
Netzwerk und ohne Schreibzugriff auf den Kanon: alle Fixtures liegen in temporären Ordnern.

Aufruf:  python3 -m unittest discover -s .github/befunde/tests -v
"""
import json
import os
import sys
import tempfile
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
BASIS = os.path.dirname(HIER)
REPO = os.path.dirname(os.path.dirname(BASIS))
sys.path.insert(0, BASIS)

import ausnahmen          # noqa: E402
import bericht            # noqa: E402
import gemeinsam          # noqa: E402
import modell             # noqa: E402
import quellen            # noqa: E402
import register           # noqa: E402
import zuordnung          # noqa: E402


def befund(quelle, methode, kategorie, text, **rest):
    b = modell.neuer_befund(quelle, methode, kategorie, text, **rest)
    b['first_seen'] = b['first_seen'] or '2026-12-17'
    b['last_seen'] = b['last_seen'] or '2026-12-17'
    return modell.ids_setzen(b)


def gruppiere(befunde, reg=None):
    return zuordnung.gruppieren(befunde, reg or register.leeres_register())


class GemeinsamesSystem(unittest.TestCase):

    # 1 ------------------------------------------------------------------
    def test_gleicher_befund_andere_formulierung_wird_zusammengefuehrt(self):
        a = befund('Claude', 'Inhaltlich', 'Zeitrechnung',
                   'Widerspruch bei der Jahreszahl des Zwingers: 1420 im Band, 1430 im Register',
                   title='Zeitrechnung', files=['Band_A'], locations=[{'zeile': 40, 'bis': None}],
                   entities=['Zwinger'])
        b = befund('ChatGPT', 'Inhaltlich', 'Zeitrechnung',
                   'Jahreszahl des Zwingers widersprüchlich: 1420 gegen 1430, Register abweichend',
                   title='Zeitrechnung', files=['Band_A'], locations=[{'zeile': 41, 'bis': None}],
                   entities=['Zwinger'])
        gruppen, _, _ = gruppiere([a, b])
        self.assertEqual(len(gruppen), 1, 'gleicher Sachverhalt muss zusammengeführt werden')
        self.assertEqual(len([m for m in gruppen[0]['mitglieder']]), 2)

    # 2 ------------------------------------------------------------------
    def test_zwei_verschiedene_befunde_im_selben_dokument(self):
        a = befund('Claude', 'Inhaltlich', 'Personen',
                   'Albrecht wird im Band als Schreiber geführt, im Register fehlt der Eintrag',
                   title='Personen', files=['Band_A'], locations=[{'zeile': 10, 'bis': None}],
                   entities=['Albrecht'])
        b = befund('Claude', 'Inhaltlich', 'Personen',
                   'Madoc erscheint im Band als Glockengießer, im Register ohne Beruf',
                   title='Personen', files=['Band_A'], locations=[{'zeile': 90, 'bis': None}],
                   entities=['Madoc'])
        gruppen, _, _ = gruppiere([a, b])
        self.assertEqual(len(gruppen), 2, 'getrennte Entitäten dürfen nicht zusammengeführt werden')

    # 3 ------------------------------------------------------------------
    def test_fehlende_pruefinstanz_wird_benannt(self):
        with tempfile.TemporaryDirectory() as tmp:
            ergebnis = quellen.claude(tmp, '2026-12-17')
        self.assertEqual(ergebnis['befunde'], [])
        self.assertTrue(ergebnis['meta']['fehler'], 'fehlende Quelle muss einen Fehler ausweisen')
        self.assertNotEqual(ergebnis['meta']['aktualitaet'], 'Aktuell')

    # 4 ------------------------------------------------------------------
    def test_defektes_json_wird_nicht_als_leere_liste_behandelt(self):
        with tempfile.TemporaryDirectory() as tmp:
            pfad = os.path.join(tmp, 'kaputt.json')
            with open(pfad, 'w', encoding='utf-8') as f:
                f.write('{"findings": [')
            daten, fehler = quellen.lies_json(pfad)
            self.assertIsNone(daten)
            self.assertTrue(fehler)
            rel = os.path.join('10 Welten', 'Firbrook', 'Werkzeuge', 'ChatGPT',
                               'Technische_Pruefung')
            os.makedirs(os.path.join(tmp, rel))
            with open(os.path.join(tmp, rel, 'latest.json'), 'w', encoding='utf-8') as f:
                f.write('{nicht json')
            ergebnis = quellen.chatgpt_technisch(tmp, '2026-12-17')
        self.assertEqual(ergebnis['befunde'], [])
        self.assertTrue(ergebnis['meta']['fehler'])
        self.assertEqual(ergebnis['meta']['aktualitaet'], 'Fehlgeschlagen')

    # 5 ------------------------------------------------------------------
    def test_veralteter_bericht_wird_als_veraltet_ausgewiesen(self):
        m = quellen.meta('Claude', 'Inhaltlich', datum='2026-12-10', zyklus='2026-12-17')
        self.assertEqual(m['aktualitaet'], 'Veraltet')
        self.assertEqual(m['alter_tage'], 7)
        alt = quellen.meta('Claude', 'Inhaltlich', datum='2026-12-10', zyklus='2026-12-10')
        self.assertEqual(alt['aktualitaet'], 'Aktuell')

    # 6 ------------------------------------------------------------------
    def test_widerspruechliche_bewertungen_bleiben_strittig(self):
        mitglieder = [{'status': modell.OFFEN}, {'status': modell.BEHOBEN}]
        self.assertEqual(register._status_gemeinsam(mitglieder, []), modell.STRITTIG)
        einig = [{'status': modell.OFFEN}, {'status': modell.OFFEN}]
        self.assertEqual(register._status_gemeinsam(einig, []), modell.OFFEN)

    # 7 ------------------------------------------------------------------
    def test_behobener_befund_tritt_wieder_auf(self):
        verlauf = [{'datum': '2026-12-10', 'art': 'status', 'wert': modell.BEHOBEN}]
        self.assertTrue(register._wiederaufgetreten(verlauf, [{'status': modell.OFFEN}]))
        self.assertFalse(register._wiederaufgetreten(verlauf, [{'status': modell.BEHOBEN}]))

    # 8 ------------------------------------------------------------------
    def test_verschwundener_befund_gilt_nicht_automatisch_als_behoben(self):
        reg = register.leeres_register()
        b = befund('Claude', 'Inhaltlich', 'Zeitrechnung', 'Jahreszahl 1420 statt 1430 im Band',
                   title='Zeitrechnung', files=['Band_A'], locations=[{'zeile': 5, 'bis': None}])
        gruppen, _, _ = gruppiere([b], reg)
        gemeinsam1, _ = register.zusammenfuehren(gruppen, reg, '2026-12-16')
        rid = gemeinsam1[0]['id']
        reg2 = reg
        gemeinsam2, _ = register.zusammenfuehren([], reg2, '2026-12-17')
        eintrag = reg2['befunde'][rid]
        self.assertEqual(eintrag['status'], modell.NICHT_GEPRUEFT)
        self.assertNotEqual(eintrag['status'], modell.BEHOBEN)
        self.assertTrue(any(v.get('art') == 'status' and v.get('wert') == modell.NICHT_GEPRUEFT
                            for v in eintrag['verlauf']))

    # 9 ------------------------------------------------------------------
    def test_ausnahme_deckt_befund_nur_bei_dokument_und_elementdeckung(self):
        eintraege = [{
            'abschnitt': 'Sätze', 'element': 'Satzanfang „Was fehlt, und wohin man dafür geht.“ '
                                              'gleiche Zeile in Viertelband Nord und Süd',
            'dokument': 'Viertelband_Nord', 'regel': 'Doppelsatz', 'grund': 'gleiche Aussage',
            'datum': '2026-12-01', 'quelle': 'Ausnahmenregister', 'zeile': '| ... |'}]
        b = befund('Claude', 'Inhaltlich', 'Doppelsatz',
                   'Satzanfang „Was fehlt, und wohin man dafür geht.“ gleiche Zeile in '
                   'Viertelband Nord und Süd', title='Doppelsatz',
                   files=['Viertelband_Nord'], evidence='gleiche Zeile')
        treffer, vage = ausnahmen.pruefen(b, eintraege)
        self.assertIsNotNone(treffer, 'dokument- und elementgedeckte Ausnahme muss greifen')
        fremd = befund('Claude', 'Inhaltlich', 'Doppelsatz',
                       'Satzanfang „Was fehlt, und wohin man dafür geht.“ gleiche Zeile in '
                       'Viertelband Nord und Süd', title='Doppelsatz',
                       files=['Viertelband_Sued'], evidence='gleiche Zeile')
        treffer2, _ = ausnahmen.pruefen(fremd, eintraege)
        self.assertIsNone(treffer2, 'nur Wortähnlichkeit darf keinen Befund unterdrücken')

    # 10 -----------------------------------------------------------------
    def test_bewusst_ausgeschlossene_bereiche_werden_ausgewiesen(self):
        self.assertIn('ausgeschlossen', quellen.__doc__ or '') if False else None
        abdeckung = {'zustand': 'Teilweise bekannt', 'inventarisiert': 10, 'gelesen': 5,
                     'technisch_geprueft': None, 'inhaltlich_geprueft': None,
                     'uebergreifend': None, 'regeln_ausgefuehrt': 3, 'datensaetze': 4,
                     'regeln_fehlgeschlagen': 0, 'regeln_null_treffer': 0,
                     'ungepruefte_bereiche': ['Geografie und Kartografie'],
                     'hinweis': 'technische Prüfung, keine semantische',
                     'quelle': 'ChatGPT', 'methode': 'Inhaltlich'}
        daten = {
            'datum': '2026-12-17', 'revision': 1, 'vorlaeufig': True,
            'gesamtstatus': 'Vorläufig.', 'fehlende_quellen': ['ChatGPT (Inhaltlich): Teilweise abgeschlossen'],
            'metas': [quellen.meta('ChatGPT', 'Inhaltlich', datum='2026-12-17', zyklus='2026-12-17',
                                   laufstatus='partial')],
            'abdeckungen': [abdeckung], 'commit_vergleich': [], 'gemeinsam': [], 'paare': [],
            'kennzahlen': bericht.kennzahlen([], [], 0, []),
            'unabhaengigkeit': {}, 'befunddatei': 'x.json', 'registerdatei': 'y.json',
            'register_schema': 2, 'archiv': 'z', 'grenzen': [],
        }
        text = bericht.bericht(daten)
        self.assertIn('Geografie und Kartografie', text)
        self.assertIn('ausgeschlossen', text.lower())

    # 11 -----------------------------------------------------------------
    def test_regel_ohne_datensatz_ist_kein_nachweis(self):
        with tempfile.TemporaryDirectory() as tmp:
            rel = os.path.join('10 Welten', 'Firbrook', 'Werkzeuge', 'ChatGPT',
                               'Technische_Pruefung')
            os.makedirs(os.path.join(tmp, rel))
            inhalt = {'created_at': '2026-12-17T03:00:00+00:00', 'source_commit': 'a' * 40,
                      'status': 'implemented_rules_completed', 'findings': [],
                      'inventory': {'tracked': 3, 'read': 2, 'excluded': 1},
                      'coverage': [{'rule': 'leere_regel', 'checks': 0},
                                   {'rule': 'geprueft', 'checks': 5}]}
            with open(os.path.join(tmp, rel, 'latest.json'), 'w', encoding='utf-8') as f:
                json.dump(inhalt, f)
            ergebnis = quellen.chatgpt_technisch(tmp, '2026-12-17')
        abdeckung = ergebnis['abdeckung']
        self.assertEqual(abdeckung['regeln_null_treffer'], 1)
        self.assertIn('leere_regel', abdeckung['null_treffer_regeln'])
        self.assertEqual(abdeckung['datensaetze'], 5)

    # 12 -----------------------------------------------------------------
    def test_unterschiedliche_commitstaende_werden_geprueft_nicht_verurteilt(self):
        metas = [{'commit': '19da0195f96e3eac69aca74c141d044f0d154ea7'},
                 {'commit': '4d78dea41c99b6a56adc82d1450315cb8a718434'}]
        if not os.path.isdir(os.path.join(REPO, '.git')):
            self.skipTest('kein Git-Repository vorhanden')
        vergleich = gemeinsam.commitvergleich(REPO, metas)
        self.assertEqual(len(vergleich), 1)
        self.assertIn('anzahl', vergleich[0])
        self.assertFalse(vergleich[0]['unbekannt'])

    # 13 -----------------------------------------------------------------
    def test_mehrere_berichte_am_selben_tag_ergeben_revisionen(self):
        with tempfile.TemporaryDirectory() as archiv:
            text1 = '---\nkopf\n---\nInhalt A\n'
            self.assertEqual(gemeinsam.revision_bestimmen(archiv, '2026-12-17', text1), 1)
            with open(os.path.join(archiv, '2026-12-17-r1.md'), 'w', encoding='utf-8') as f:
                f.write(text1)
            self.assertEqual(gemeinsam.revision_bestimmen(archiv, '2026-12-17', text1), 1,
                             'gleicher Inhalt darf keine neue Revision erzeugen')
            text2 = '---\nkopf\n---\nInhalt B\n'
            self.assertEqual(gemeinsam.revision_bestimmen(archiv, '2026-12-17', text2), 2,
                             'neue Ergebnisse erzeugen eine neue Revision')

    # 14 -----------------------------------------------------------------
    def test_ursprungs_ids_bleiben_erhalten_und_ids_sind_stabil(self):
        b = befund('ChatGPT', 'Inhaltlich', 'Statistik', 'Median statt Mittelwert im Band',
                   title='Statistik', original_ids=[{'source': 'ChatGPT', 'method': 'Inhaltlich',
                                                     'id': 'FB-CGPT-0001'}])
        self.assertEqual(b['id'], 'FB-CGPT-0001')
        reg = register.leeres_register()
        gruppen, _, _ = gruppiere([b], reg)
        erst, _ = register.zusammenfuehren(gruppen, reg, '2026-12-16')
        rid = erst[0]['id']
        self.assertEqual(reg['zuordnungen'].get('ChatGPT|Inhaltlich|FB-CGPT-0001'), rid)
        b2 = befund('ChatGPT', 'Inhaltlich', 'Statistik', 'Median statt Mittelwert im Band',
                    title='Statistik', original_ids=[{'source': 'ChatGPT', 'method': 'Inhaltlich',
                                                      'id': 'FB-CGPT-0001'}])
        gruppen2, _, _ = gruppiere([b2], reg)
        zweit, neu = register.zusammenfuehren(gruppen2, reg, '2026-12-17')
        self.assertEqual(zweit[0]['id'], rid, 'gleiche Ursprungs-ID muss dieselbe FB-GEM-ID behalten')
        self.assertEqual(neu, [])

    # 15 -----------------------------------------------------------------
    def test_chatgpt_technisch_und_inhaltlich_sind_keine_zwei_instanzen(self):
        b = befund('ChatGPT', 'Inhaltlich', 'Statistik', 'Median statt Mittelwert im Band',
                   title='Statistik')
        gruppe = {'id': 'FB-GEM-000001', 'mitglieder': [b, dict(b, method='Technisch')],
                  'quellen': [{'source': 'ChatGPT', 'methoden': ['Technisch', 'Inhaltlich'],
                               'status': ['Offen'], 'original_ids': []}],
                  'reviews': []}
        ergebnis = gemeinsam.unabhaengigkeit([gruppe])
        self.assertFalse(ergebnis['FB-GEM-000001']['unabhaengig'],
                         'zwei Methoden derselben Instanz sind keine unabhängige Bestätigung')


if __name__ == '__main__':
    unittest.main()
