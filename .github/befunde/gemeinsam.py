#!/usr/bin/env python3
"""Gemeinsames Firbrook-Prüfsystem 2.0: führt die Befunde der drei Prüfinstanzen zusammen.

  gemeinsam.py <vault> [--datum JJJJ-MM-TT] [--md <datei>] [--json <datei>]
               [--register <datei>] [--ohne-perplexity] [--warte-minuten N] [--keine-sperre]

Vier Ergebnisquellen aus drei Prüfinstanzen:
  Claude      technische und inhaltliche Nachtprüfung
  ChatGPT     technische Prüfengine
  ChatGPT     inhaltliche Kanonprüfung
  Perplexity  Formprüfung und Kanonabgleich

Ablauf: sammeln (quellen.py) → Ausnahmen zuordnen (ausnahmen.py) → gruppieren (zuordnung.py)
→ Register und Historie fortschreiben (register.py) → Bericht bauen (bericht.py).

Das Skript liest ausschließlich und schreibt nur den Bericht, die Befunddatei und das
gemeinsame Register. Die Prüfstände der einzelnen Prüfinstanzen bleiben unverändert; der
Kanon wird nie angefasst. Bei gleichen Eingaben entstehen dieselben IDs und Gruppierungen.
"""
import datetime
import fcntl
import hashlib
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ausnahmen as ausnahmen_modul
import bericht as bericht_modul
import modell
import quellen
import register as register_modul
import zuordnung
from modell import (AUSNAHME, BEHOBEN, BESTAETIGT, NICHT_GEPRUEFT, OFFEN, STRITTIG,
                    VERDACHT, WIDERLEGT, ausgabe)

STANDARD_GRENZEN = [
    'Die Zuordnung ist eine Heuristik aus Wortlaut, Dokument, Zeile, Kategorie, Entitäten und '
    'Zahlen. Sie erkennt keine inhaltliche Gleichheit, die anders formuliert ist.',
    'Nur Zuordnungen mit hoher Sicherheit werden zusammengeführt; mögliche Überschneidungen '
    'bleiben getrennt und sind im Bericht ausgewiesen.',
    'Ob eine Prüfinstanz einen Befund übernommen oder selbst gefunden hat, wird aus der '
    'Wortlautgleichheit geschlossen. Das ist ein Indiz, kein Beweis.',
    'Die Prüfabdeckung der Quellen ist nur so genau, wie die Quellen sie ausweisen; unbekannte '
    'Werte werden nicht geschätzt.',
    'Behoben gilt nur, was eine Quelle ausdrücklich so nennt. Ob eine Nachprüfung dokumentiert '
    'ist, wird vermerkt, aber nicht ersetzt.',
    'Dieses Skript prüft den Kanon nicht selbst nach. Es führt die Prüfungen anderer zusammen.',
]


# ---------------------------------------------------------------- Hilfsmittel

def atomar_schreiben(pfad, inhalt):
    os.makedirs(os.path.dirname(pfad) or '.', exist_ok=True)
    tmp = pfad + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(inhalt)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, pfad)


def kopf_hash(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def quelle_vollstaendig(vault, zyklus):
    """Prüft, ob die Ergebnisquellen den aktuellen Zyklus abdecken."""
    stand = {}
    stand['Claude'] = os.path.exists(os.path.join(vault, '00 Inbox', f'Nachtprüfung {zyklus}.md'))
    d, _ = quellen.lies_json(os.path.join(vault, quellen.KANON_WURZEL,
                                          'Werkzeuge/ChatGPT/Technische_Pruefung/latest.json'))
    stand['ChatGPT technisch'] = bool(d and (d.get('created_at') or '')[:10] == zyklus)
    d2, _ = quellen.lies_json(os.path.join(vault, quellen.KANON_WURZEL, 'Werkzeuge/ChatGPT/stand.json'))
    ta = (d2 or {}).get('daily_audit') or {}
    stand['ChatGPT inhaltlich'] = ta.get('date') == zyklus
    stand['Perplexity'] = os.path.exists(os.path.join(vault, '.github', 'befunde', 'gemeinsam.py'))
    return stand


def warten(vault, zyklus, minuten):
    if minuten <= 0:
        return
    ende = time.time() + minuten * 60
    while time.time() < ende:
        stand = quelle_vollstaendig(vault, zyklus)
        if all(stand.values()):
            return
        print(f"warte auf Ergebnisse: {stand}", file=sys.stderr)
        time.sleep(60)


# ---------------------------------------------------------------- Ausnahmen

def ausnahmen_zuordnen(befunde, eintraege):
    """Setzt genehmigte Ausnahmen und sammelt unklare Zuordnungen."""
    unklar, gedeckt = [], 0
    for b in befunde:
        if b['status'] == AUSNAHME and ((b.get('evidence') or '').startswith('Ausnahme:')
                                         or (b.get('original') or {}).get('ausnahme')):
            if not b.get('ausnahme'):
                b['ausnahme'] = {
                    'element': ((b.get('original') or {}).get('ausnahme')
                                or (b.get('evidence') or '').replace('Ausnahme:', '', 1).strip()),
                    'datum': None, 'grund': None, 'quelle': f"{b['source']}-Bericht",
                    'herkunft': 'Angabe der Prüfinstanz, nicht im Ausnahmenregister nachgeschlagen'}
            gedeckt += 1
            continue
        treffer, vage = ausnahmen_modul.pruefen(b, eintraege)
        if treffer:
            b['status'] = AUSNAHME
            b['ausnahme'] = treffer
            gedeckt += 1
        elif vage:
            unklar.append({'befund': b['description'][:160], 'quelle': b['source'],
                           'ausnahme_element': vage['element'][:120],
                           'nur_dokument': bool(vage.get('nur_dokument')),
                           'gemeinsam': vage.get('gemeinsam')})
    return unklar, gedeckt


# ---------------------------------------------------------------- Bewertungen

def bewertungen_zuordnen(gemeinsam, bewertungen):
    """Hängt Bewertungen anderer Prüfinstanzen an den passenden gemeinsamen Befund."""
    offen = []
    for r in bewertungen:
        tw = zuordnung.worte(r.get('betreff') or '')
        bester, beste = None, 0
        for b in gemeinsam:
            bw = zuordnung.worte(' '.join([b['title'] or '', b['description'] or '']))
            gemeinsamkeiten = len(tw & bw)
            if gemeinsamkeiten > beste:
                bester, beste = b, gemeinsamkeiten
        if bester and beste >= 1:
            bester['reviews'].append(r)
        else:
            offen.append(r)
    return offen


def unabhaengigkeit(gemeinsam):
    """Bestimmt je Befund, welche Prüfinstanzen ihn unabhängig gefunden haben."""
    ergebnis = {}
    for b in gemeinsam:
        mitglieder = [m for m in b['mitglieder'] if isinstance(m, dict) and m.get('description')]
        uebernommen = set()
        for i, a in enumerate(mitglieder):
            for c in mitglieder[i + 1:]:
                if a['source'] == c['source']:
                    continue
                pa, _, jac, gem = zuordnung.aehnlichkeit(zuordnung.merkmale(a), zuordnung.merkmale(c))
                if jac >= 0.85 and gem >= 6:
                    spaeter = a if (a.get('first_seen') or '') > (c.get('first_seen') or '') else c
                    if (a.get('first_seen') or '') == (c.get('first_seen') or ''):
                        spaeter = a if a['source'] == 'ChatGPT' else c
                    uebernommen.add(spaeter['source'])
        quellen = {q['source'] for q in b['quellen']}
        eigenstaendig = quellen - uebernommen
        je_quelle = {}
        for q in b['quellen']:
            staende = [s for s in q['status'] if s]
            text = ', '.join(staende) or 'unbekannt'
            if q['source'] in uebernommen:
                text += ' (als Übernahme gewertet, nicht unabhängig)'
            je_quelle[q['source']] = text
        for r in b.get('reviews') or []:
            instanz = r.get('instanz')
            if instanz:
                bewer = {'bestätigt': 'durch eigene Quellenprüfung bestätigt',
                         'widerlegt': 'abweichend bewertet (widerlegt)'}.get(r.get('urteil'),
                                                                            'übernommen/nicht überprüft')
                je_quelle[instanz] = f'{bewer}: {bericht_modul.kuerzen(r.get("aussage"), 160)}'
        ergebnis[b['id']] = {'unabhaengig': len(eigenstaendig) > 1,
                             'unabhaengig_von': sorted(eigenstaendig),
                             'uebernommen': sorted(uebernommen), 'je_quelle': je_quelle}
    return ergebnis


# ---------------------------------------------------------------- Commitvergleich

def commitvergleich(vault, metas):
    commits = sorted({m['commit'] for m in metas if m.get('commit')})
    vergleich = []
    for a, b in zip(commits, commits[1:]):
        anzahl, dateien, unbekannt = quellen.relevante_aenderungen(vault, a, b)
        vergleich.append({'von': a, 'bis': b, 'anzahl': anzahl, 'dateien': dateien,
                          'unbekannt': unbekannt})
    return vergleich


# ---------------------------------------------------------------- Revision

def _ohne_revision(text):
    """Entfernt die Revisionszeile, damit derselbe Inhalt dieselbe Revision ergibt."""
    text = re.sub(r'^revision: \d+$', 'revision: -', text or '', flags=re.MULTILINE)
    return re.sub(r'· Revision \d+', '· Revision -', text)


def revision_bestimmen(archiv, datum, inhalt):
    """Gleiche Eingaben ergeben dieselbe Revision; neue Ergebnisse eine neue."""
    if not os.path.isdir(archiv):
        return 1
    vorhanden = sorted(f for f in os.listdir(archiv) if f.startswith(f'{datum}-r') and f.endswith('.md'))
    for name in reversed(vorhanden):
        alt = quellen.lies_text(os.path.join(archiv, name))
        if kopf_hash(_ohne_revision(alt)) == kopf_hash(_ohne_revision(inhalt)):
            nummer = int(name.rsplit('-r', 1)[1].split('.')[0])
            return nummer
    return len(vorhanden) + 1


# ---------------------------------------------------------------- Hauptlauf

def hauptlauf(argv):
    vault = argv[0] if argv and not argv[0].startswith('-') else '.'
    def arg(name, vorgabe=None):
        if name not in argv:
            return vorgabe
        i = argv.index(name) + 1
        if i >= len(argv) or argv[i].startswith('--'):
            sys.exit(f'{name} braucht einen Wert')
        return argv[i]
    zyklus = arg('--datum') or datetime.date.today().isoformat()
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', zyklus):
        sys.exit('Datum bitte als JJJJ-MM-TT angeben')
    warte = int(arg('--warte-minuten', '0'))
    mit_perplexity = '--ohne-perplexity' not in argv

    sperrpfad = os.path.join(vault, '.github', 'befunde', '.sperre')
    os.makedirs(os.path.dirname(sperrpfad), exist_ok=True)
    sperre = open(sperrpfad, 'w')
    if '--keine-sperre' not in argv:
        try:
            fcntl.flock(sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            sys.exit('Ein anderer Lauf schreibt gerade den gemeinsamen Stand. Nichts geändert.')
    try:
        warten(vault, zyklus, warte)
        gesammelt = quellen.sammeln(vault, zyklus, mit_perplexity)
        befunde = [modell.ids_setzen(b) for b in gesammelt['befunde']]

        eintraege, fehler_ausnahmen = ausnahmen_modul.lesen(vault)
        unklare_ausnahmen = []
        if eintraege:
            unklare_ausnahmen, _ = ausnahmen_zuordnen(befunde, eintraege)

        regpfad = arg('--register') or os.path.join(vault, '.github', 'befunde', 'register.json')
        reg, fehler_reg = register_modul.laden(regpfad)
        if reg is None:
            sys.exit(f'Register nicht verwendbar ({fehler_reg}). Nichts geändert.')

        gruppen, paare, ohne_merkmale = zuordnung.gruppieren(befunde, reg)
        gemeinsam, neue_ids = register_modul.zusammenfuehren(gruppen, reg, zyklus)
        paare = zuordnung.paare_zwischen_gruppen(gemeinsam)
        offene_bewertungen = bewertungen_zuordnen(gemeinsam, gesammelt['bewertungen'])
        unab = unabhaengigkeit(gemeinsam)

        metas = gesammelt['metas']
        fehlende = [f"{m['quelle']} ({m['methode']}): {m['aktualitaet']}"
                    for m in metas if m.get('aktualitaet') != 'Aktuell']
        vorlaeufig = bool(fehlende)
        kz = bericht_modul.kennzahlen(gemeinsam, paare, len(befunde), metas)

        archiv = os.path.join(vault, '.github', 'befunde', 'berichte')
        md_pfad = arg('--md') or os.path.join(vault, '00 Inbox', f'Befundbericht {zyklus}.md')
        # Ohne --json nur stand/latest.json: ein Tagesstand ist über 1 MB groß, und die
        # Geschichte steht ohnehin in git. Mit --json zusätzlich die genannte Datei.
        js_pfad = arg('--json') or os.path.join(vault, '.github', 'befunde', 'stand', 'latest.json')

        gesamtstatus = ('Vorläufig: nicht alle Ergebnisquellen liegen für den Zyklus vor. '
                        if vorlaeufig else
                        'Alle Ergebnisquellen liegen für den Zyklus vor. ')
        gesamtstatus += ('Die Prüfabdeckung ist je Quelle unterschiedlich und in Abschnitt 15 '
                         'ausgewiesen; keine Quelle weist eine vollständige semantische Prüfung nach.')

        daten = {
            'datum': zyklus, 'revision': 1, 'vorlaeufig': vorlaeufig,
            'gesamtstatus': gesamtstatus, 'fehlende_quellen': fehlende,
            'metas': metas, 'abdeckungen': gesammelt['abdeckungen'],
            'commit_vergleich': commitvergleich(vault, metas),
            'gemeinsam': gemeinsam, 'paare': paare, 'kennzahlen': kz, 'unabhaengigkeit': unab,
            'befunddatei': os.path.relpath(js_pfad, vault).replace(os.sep, '/'),
            'registerdatei': os.path.relpath(regpfad, vault).replace(os.sep, '/'),
            'register_schema': reg.get('schema'),
            'archiv': os.path.relpath(archiv, vault).replace(os.sep, '/'),
            'grenzen': STANDARD_GRENZEN + ([f'Ausnahmenregister: {fehler_ausnahmen}']
                                           if fehler_ausnahmen else []),
        }
        text = bericht_modul.bericht(daten)
        revision = revision_bestimmen(archiv, zyklus, text)
        daten['revision'] = revision
        text = bericht_modul.bericht(daten)

        atomar_schreiben(md_pfad, text)
        atomar_schreiben(os.path.join(archiv, f'{zyklus}-r{revision}.md'), text)
        stand = {
            'schema': 2, 'datum': zyklus, 'revision': revision, 'vorlaeufig': vorlaeufig,
            'kennzahlen': kz, 'metas': metas, 'abdeckungen': gesammelt['abdeckungen'],
            'commit_vergleich': daten['commit_vergleich'],
            'befunde': [dict(b, mitglieder=[ausgabe(m) if 'original' in m else m
                                            for m in b['mitglieder']]) for b in gemeinsam],
            'moegliche_ueberschneidungen': paare,
            'nicht_zugeordnete_bewertungen': offene_bewertungen,
            'unklare_ausnahmen': unklare_ausnahmen,
            'ohne_merkmale': [b['description'][:160] for b in ohne_merkmale],
            'unabhaengigkeit': unab,
            'neue_ids': neue_ids,
            'grenzen': daten['grenzen'],
        }
        js = json.dumps(stand, ensure_ascii=False, indent=1, sort_keys=True)
        atomar_schreiben(js_pfad, js)
        latest = os.path.join(os.path.dirname(js_pfad), 'latest.json')
        if os.path.abspath(latest) != os.path.abspath(js_pfad):
            atomar_schreiben(latest, js)
        register_modul.speichern(regpfad, reg)

        print(json.dumps({
            'bericht': os.path.relpath(md_pfad, vault).replace(os.sep, '/'),
            'revision': revision, 'vorlaeufig': vorlaeufig,
            'befunddatei': daten['befunddatei'],
            'register': daten['registerdatei'],
            'originalbefunde': kz['originalbefunde'],
            'gemeinsame_sachverhalte': kz['gemeinsame_sachverhalte'],
            'bestaetigte_ueberschneidungen': kz['bestaetigte_ueberschneidungen'],
            'moegliche_ueberschneidungen': kz['moegliche_ueberschneidungen'],
            'neue_befunde': kz['neue_befunde'], 'strittige_befunde': kz['strittige_befunde'],
            'fehlende_quellen': fehlende,
        }, ensure_ascii=False, indent=1))
    finally:
        try:
            fcntl.flock(sperre, fcntl.LOCK_UN)
        finally:
            sperre.close()


if __name__ == '__main__':
    hauptlauf(sys.argv[1:])
