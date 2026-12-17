#!/usr/bin/env python3
"""Zuordnung: erkennt, ob zwei Befunde denselben Sachverhalt meinen.

Verglichen werden nicht nur Wörter, sondern mehrere Merkmale: Dokument, Zeilenbereich,
Kategorie, betroffene Entitäten, Zahlen und Datumsangaben, Titel und normalisierter Wortlaut.
Ein gemeinsames Dokument allein reicht ausdrücklich nicht zum Zusammenführen.

Ergebnis je Paar:
  identisch      hohe Zuordnungssicherheit, darf automatisch gruppiert werden
  wahrscheinlich mögliche Überschneidung, wird nur ausgewiesen
  verwandt       inhaltlich verwandt, aber eigenständig
  verschieden    kein Zusammenhang

Zusammengeführt wird nur gegen den Keim (ersten Befund) einer Gruppe, nie gegen die
gewachsene Vereinigung. Damit kann A~B und B~C nicht dazu führen, dass A und C verschmelzen.
"""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modell import norm

STOPP = set('''der die das den dem des ein eine einer eines und oder aber auch nicht kein keine
ist sind war waren wird werden wurde wurden hat haben hatte hatten im in am an auf aus bei
für mit von vor zu zur zum sich es er sie als wie dass diese dieser dieses dort hier sowie
bzw ca rund über unter zwischen nach seit durch gegen ohne um werden kann könnte muss soll
sowie damit dabei dazu daher dann noch nur schon sehr mehr meisten'''.split())


def worte(text):
    return {w for w in norm(text or '').split() if len(w) > 2 and w not in STOPP}


ZAHL_RE = re.compile(r'\d+(?:[.,]\d+)*')


def zahlen(text):
    werte = set()
    for m in ZAHL_RE.finditer(text or ''):
        roh = m.group(0)
        if 1800 <= int(re.sub(r'[.,]', '', roh)[:4] or 0) <= 2100 and len(re.sub(r'[.,]', '', roh)) == 4:
            werte.add('jahr:' + roh)
        else:
            werte.add(roh.rstrip('.,'))
    return werte


def dateien(b):
    namen = set()
    for f in b.get('files') or []:
        f = f.strip()
        if not f:
            continue
        namen.add(f)
        basis = f.rsplit('/', 1)[-1]
        if basis.endswith('.md'):
            namen.add(basis[:-3])
        namen.add(basis)
    return {norm(n) for n in namen if n}


def zeilen(b):
    bereiche = []
    for o in b.get('locations') or []:
        if not isinstance(o, dict):
            continue
        z = o.get('zeile')
        if z:
            bereiche.append((int(z), int(o.get('bis') or z)))
    return bereiche


def merkmale(b):
    text = ' '.join(str(b.get(k) or '') for k in ('title', 'description', 'evidence'))
    return {
        'worte': worte(text), 'dateien': dateien(b), 'zeilen': zeilen(b),
        'kategorie': norm(b.get('category') or ''), 'entitaeten': {norm(e) for e in (b.get('entities') or []) if norm(e)},
        'zahlen': zahlen(text), 'titel': norm(b.get('title') or ''),
    }


def _zeilen_naehe(a, b):
    for z1, b1 in a:
        for z2, b2 in b:
            if z1 <= b2 and z2 <= b1:
                return True
            if min(abs(z1 - b2), abs(z2 - b1)) <= 10:
                return True
    return False


def aehnlichkeit(m1, m2):
    """Gibt (punkte, merkmale, wort_jaccard, gemeinsame_worte) zurück."""
    punkte, treffer = 0.0, []
    w1, w2 = m1['worte'], m2['worte']
    gemeinsam = w1 & w2
    jaccard = len(gemeinsam) / len(w1 | w2) if (w1 | w2) else 0.0
    if len(gemeinsam) >= 4:
        punkte += 0.45 * jaccard
        treffer.append('wortlaut')
    if m1['dateien'] & m2['dateien']:
        punkte += 0.22
        treffer.append('dokument')
        if _zeilen_naehe(m1['zeilen'], m2['zeilen']):
            punkte += 0.12
            treffer.append('zeile')
    if m1['kategorie'] and m1['kategorie'] == m2['kategorie']:
        punkte += 0.12
        treffer.append('kategorie')
    if m1['entitaeten'] & m2['entitaeten']:
        punkte += 0.12
        treffer.append('entitaet')
    if m1['zahlen'] & m2['zahlen']:
        punkte += 0.10
        treffer.append('zahl')
    if m1['titel'] and m1['titel'] == m2['titel'] and len(m1['titel']) > 3:
        punkte += 0.10
        treffer.append('titel')
    return min(round(punkte, 3), 1.0), treffer, round(jaccard, 3), len(gemeinsam)


def einstufung(punkte, treffer, jaccard, gemeinsam, entitaeten_getrennt=False,
               zahlen_getrennt=False):
    """Nur klare Fälle dürfen automatisch gruppiert werden.

    Getrennte Entitäten (verschiedene Personen, Objekte) oder getrennte Zahlen sprechen gegen
    denselben Sachverhalt; dann wird höchstens eine mögliche Überschneidung ausgewiesen.
    """
    if entitaeten_getrennt:
        return 'verschieden'
    if jaccard >= 0.62 and gemeinsam >= 6:
        return 'identisch'
    if punkte >= 0.80 and jaccard >= 0.50:
        return 'identisch'
    if {'dokument', 'zeile', 'kategorie'} <= set(treffer) and jaccard >= 0.40 and gemeinsam >= 5:
        return 'identisch'
    if entitaeten_getrennt or zahlen_getrennt:
        return 'wahrscheinlich' if punkte >= 0.45 else 'verwandt'
    if punkte >= 0.45:
        # gleiche Kategorie im gleichen Dokument allein ist noch keine Überschneidung
        if ('wortlaut' in treffer and (jaccard >= 0.50 or 'zeile' in treffer or 'entitaet' in treffer)):
            return 'wahrscheinlich'
        return 'verwandt'
    if punkte >= 0.28:
        return 'verwandt'
    return 'verschieden'


def gruppieren(befunde, register, aehnlichkeit=aehnlichkeit):
    """Baut Gruppen aus Befunden und vorhandenen Registereinträgen.

    Rückgabe: gruppen (Liste von {'register_id', 'mitglieder', 'keim'}), paare
    (mögliche/verwandte Überschneidungen), nicht_zugeordnet (Befunde ohne Merkmale).
    """
    sortiert = sorted(befunde, key=lambda b: (b['source'], b['method'],
                                              str((b['original_ids'] or [{}])[0].get('id') or ''),
                                              b['description'][:60]))
    gruppen, paare, ohne = [], [], []
    for b in sortiert:
        m = merkmale(b)
        if not m['worte'] and not m['dateien']:
            ohne.append(b)
            continue
        # 1. gespeicherte Zuordnung über Ursprungs-ID
        ziel = None
        for oid in b['original_ids']:
            schluessel = f"{oid['source']}|{oid['method']}|{oid['id']}"
            if schluessel in register.get('zuordnungen', {}):
                ziel = register['zuordnungen'][schluessel]
                break
        if ziel:
            for g in gruppen:
                if g['register_id'] == ziel:
                    g['mitglieder'].append(b)
                    break
            else:
                eintrag = register.get('befunde', {}).get(ziel)
                gruppen.append({'register_id': ziel, 'mitglieder': [b],
                                'keim_merkmale': merkmale(_keim_aus_register(eintrag)) if eintrag else m,
                                'aus_register': True})
            continue
        # 2. Vergleich gegen Keime der laufenden Gruppen und gegen das Register
        bester, beste_punkte, beste_treffer, beste_jac, beste_gem = None, 0, [], 0, 0
        beste_merkmale = None
        for g in gruppen:
            p, t, j, gem = aehnlichkeit(m, g['keim_merkmale'])
            if p > beste_punkte:
                bester, beste_punkte, beste_treffer, beste_jac, beste_gem = g, p, t, j, gem
                beste_merkmale = g['keim_merkmale']
        for rid, eintrag in (register.get('befunde') or {}).items():
            if any(g['register_id'] == rid for g in gruppen):
                continue
            rm = merkmale(_keim_aus_register(eintrag))
            p, t, j, gem = aehnlichkeit(m, rm)
            if p > beste_punkte:
                bester, beste_punkte, beste_treffer, beste_jac, beste_gem = {'register_id': rid, 'neu': True}, p, t, j, gem
                beste_merkmale = rm
        ent_getrennt = zahlen_getrennt = False
        if bester and beste_merkmale:
            a_e, b_e = m['entitaeten'], beste_merkmale['entitaeten']
            a_z, b_z = m['zahlen'], beste_merkmale['zahlen']
            ent_getrennt = bool(a_e and b_e and not (a_e & b_e))
            zahlen_getrennt = bool(a_z and b_z and not (a_z & b_z))
        stufe = einstufung(beste_punkte, beste_treffer, beste_jac, beste_gem,
                           ent_getrennt, zahlen_getrennt)
        if bester and stufe == 'identisch':
            if bester.get('neu'):
                bester = {'register_id': bester['register_id'], 'mitglieder': [b],
                          'keim_merkmale': m, 'aus_register': True}
                gruppen.append(bester)
            else:
                bester['mitglieder'].append(b)
            continue
        if bester and stufe in ('wahrscheinlich', 'verwandt'):
            if bester.get('register_id'):
                btxt = bester['register_id']
            else:
                erst = (bester.get('mitglieder') or [{}])[0]
                btxt = erst.get('description', '') if isinstance(erst, dict) else str(erst)
            paare.append({'a': b['description'][:120], 'b': btxt[:120],
                          'a_text': b['description'][:200], 'b_text': btxt[:200],
                          'punkte': beste_punkte, 'merkmale': beste_treffer, 'stufe': stufe})
        gruppen.append({'register_id': None, 'mitglieder': [b], 'keim_merkmale': m})
    return gruppen, paare, ohne


def _keim_aus_register(eintrag):
    """Baut aus einem Registereintrag einen Befund zum Vergleich."""
    if not eintrag:
        return {}
    return {'title': eintrag.get('title'), 'description': eintrag.get('beschreibung') or '',
            'category': eintrag.get('category'),
            'files': eintrag.get('files') or [], 'locations': eintrag.get('locations') or [],
            'entities': eintrag.get('entities') or [], 'evidence': ''}


def paare_zwischen_gruppen(gruppen, grenze=60):
    """Meldet mögliche Überschneidungen zwischen getrennten Befunden.

    Wird nach dem Registerabgleich aufgerufen, damit der Hinweis nicht davon abhängt, ob ein
    Befund neu ist. Nur Fälle mit deutlicher Ähnlichkeit werden ausgewiesen; zusammengeführt
    wird hier nichts.
    """
    merkmale_liste = [(g, merkmale(g)) for g in gruppen]
    paare = []
    for i, (g1, m1) in enumerate(merkmale_liste):
        for g2, m2 in merkmale_liste[i + 1:]:
            punkte, treffer, jac, gem = aehnlichkeit(m1, m2)
            if punkte < 0.45:
                continue
            e1, e2 = m1['entitaeten'], m2['entitaeten']
            z1, z2 = m1['zahlen'], m2['zahlen']
            stufe = einstufung(punkte, treffer, jac, gem,
                               bool(e1 and e2 and not (e1 & e2)),
                               bool(z1 and z2 and not (z1 & z2)))
            if stufe in ('wahrscheinlich', 'verwandt'):
                paare.append({'a': (g1.get('description') or g1.get('title') or '')[:120],
                              'b': (g2.get('description') or g2.get('title') or '')[:120],
                              'a_text': (g1.get('description') or '')[:200],
                              'b_text': (g2.get('description') or '')[:200],
                              'a_id': g1.get('id'), 'b_id': g2.get('id'),
                              'punkte': punkte, 'merkmale': treffer, 'stufe': stufe})
    paare.sort(key=lambda p: -p['punkte'])
    return paare[:grenze]
