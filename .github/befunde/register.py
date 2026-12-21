#!/usr/bin/env python3
"""Register: stabile gemeinsame Befund-IDs und dauerhafte Befundhistorie.

Das Register liegt in .github/befunde/register.json. Jeder gemeinsame Befund behält seine
ID, auch wenn eine weitere Prüfinstanz ihn erkennt, sich der Wortlaut ändert, Zeilen
verschwinden, der Schweregrad wechselt oder der Befund behoben und später wieder erkannt wird.

Geschlossene Befunde verschwinden nicht: Sie bleiben im Register, verlieren aber ihren
Status nicht automatisch, wenn sie in einem neueren Bericht fehlen. Ein Fehlen bedeutet
"Nicht erneut geprüft", nicht "behoben". Behoben gilt nur, was eine Quelle ausdrücklich so
nennt; ob eine Nachprüfung dokumentiert ist, wird gesondert vermerkt.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modell import (AUSNAHME, BEHOBEN, BESTAETIGT, NEU, NICHT_GEPRUEFT, OFFEN, SCHWERE_RANG,
                    SCHWERE_UNBEKANNT, STRITTIG, VERDACHT, WIDERLEGT, norm)
from zuordnung import aehnlichkeit, merkmale

SCHEMA = 2


def leeres_register():
    return {'schema': SCHEMA, 'zaehler': 0, 'befunde': {}, 'zuordnungen': {}}


def laden(pfad):
    """Liest das Register; ein beschädigtes Register wird nicht stillschweigend ersetzt."""
    if not os.path.exists(pfad):
        return leeres_register(), None
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.load(f)
        if not isinstance(d, dict) or 'befunde' not in d:
            return None, 'Register ohne erwartete Felder'
        d.setdefault('schema', 1)
        d.setdefault('zaehler', len(d.get('befunde') or {}))
        d.setdefault('zuordnungen', {})
        return d, None
    except (ValueError, OSError) as e:
        return None, f'Register beschädigt: {type(e).__name__}'


def speichern(pfad, register):
    """Atomar schreiben: erst temporär, dann ersetzen."""
    tmp = pfad + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(register, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, pfad)


def naechste_id(register):
    register['zaehler'] = int(register.get('zaehler') or 0) + 1
    return f'FB-GEM-{register["zaehler"]:06d}'


def _schluessel(befund):
    """Stabile Zuordnung über Ursprungs-IDs, soweit die Quelle eine liefert."""
    for oid in befund.get('original_ids') or []:
        if oid.get('id'):
            return f"{oid['source']}|{oid['method']}|{oid['id']}"
    return None


def _status_gemeinsam(mitglieder, verlauf):
    staende = {m['status'] for m in mitglieder if m['status']}
    if not staende:
        return NICHT_GEPRUEFT
    if len(staende) == 1:
        return staende.pop()
    if AUSNAHME in staende:
        # eine im Ausnahmenregister genehmigte Ausnahme geht vor (Kanon-Reihenfolge); kein Streit zwischen den Prüfinstanzen
        return AUSNAHME
    behoben = [m for m in mitglieder if m['status'] == BEHOBEN]
    offen = [m for m in mitglieder if m['status'] in (OFFEN, NEU)]
    if behoben and offen:
        return STRITTIG
    return STRITTIG


def _wiederaufgetreten(verlauf, mitglieder):
    war_behoben = any(v.get('wert') == BEHOBEN for v in verlauf or [])
    ist_offen = any(m['status'] in (OFFEN, NEU, VERDACHT) for m in mitglieder)
    return bool(war_behoben and ist_offen)


def zusammenfuehren(gruppen, register, zyklus):
    """Weist IDs zu, führt Historie fort und gibt die gemeinsamen Befunde zurück."""
    gemeinsam, neue_ids = [], []
    gesehen = set()
    for gruppe in gruppen:
        mitglieder = gruppe['mitglieder']
        rid = gruppe.get('register_id')
        eintrag = register['befunde'].get(rid) if rid else None
        if not eintrag:
            rid = naechste_id(register)
            neue_ids.append(rid)
            eintrag = {
                'id': rid, 'erstellt': zyklus, 'titel': mitglieder[0].get('title'),
                'kategorie': mitglieder[0].get('category'),
                'beschreibung': mitglieder[0].get('description'),
                'files': [], 'locations': [], 'entities': [],
                'status': None, 'severity': None, 'severity_original': None,
                'first_seen': zyklus, 'last_seen': zyklus, 'last_verified': None,
                'verlauf': [], 'mitglieder': [], 'reviews': [], 'ausnahme': None,
            }
            register['befunde'][rid] = eintrag
        gesehen.add(rid)

        for b in mitglieder:
            if b.get('ausnahme') and not eintrag.get('ausnahme'):
                eintrag['ausnahme'] = b['ausnahme']
            schluessel = _schluessel(b)
            if schluessel:
                register['zuordnungen'][schluessel] = rid
            alt = next((m for m in eintrag['mitglieder']
                        if m['source'] == b['source'] and m['method'] == b['method']
                        and m['original_id'] == _original_id(b)), None)
            eintrag_mitglied = {
                'source': b['source'], 'method': b['method'], 'original_id': _original_id(b),
                'status': b['status'], 'status_original': b['status_original'],
                'severity': b['severity'], 'severity_original': b['severity_original'],
                'first_seen': b['first_seen'], 'last_seen': b['last_seen'],
                'last_verified': b['last_verified'],
            }
            if alt:
                if b.get('status') and alt.get('status') != b['status']:
                    eintrag['verlauf'].append({'datum': zyklus, 'art': 'status',
                                               'wert': b['status'], 'quelle': b['source'],
                                               'original': b['status_original']})
                if b.get('severity') and alt.get('severity') != b['severity']:
                    eintrag['verlauf'].append({'datum': zyklus, 'art': 'schweregrad',
                                               'wert': b['severity'], 'quelle': b['source'],
                                               'original': b['severity_original']})
                alt.update({k: v for k, v in eintrag_mitglied.items() if v is not None})
            else:
                eintrag['mitglieder'].append(eintrag_mitglied)
                if b.get('status'):
                    eintrag['verlauf'].append({'datum': zyklus, 'art': 'status',
                                               'wert': b['status'], 'quelle': b['source'],
                                               'original': b['status_original']})
                if b.get('severity'):
                    eintrag['verlauf'].append({'datum': zyklus, 'art': 'schweregrad',
                                               'wert': b['severity'], 'quelle': b['source'],
                                               'original': b['severity_original']})

        schwere = min((m['severity'] for m in eintrag['mitglieder'] if m['severity']),
                      key=lambda s: SCHWERE_RANG.get(s, 9), default=SCHWERE_UNBEKANNT)
        status = _status_gemeinsam(eintrag['mitglieder'], eintrag['verlauf'])
        eintrag['status'] = status
        eintrag['severity'] = schwere
        eintrag['last_seen'] = max([m['last_seen'] or zyklus for m in eintrag['mitglieder']] + [zyklus])
        eintrag['first_seen'] = min([m['first_seen'] for m in eintrag['mitglieder'] if m['first_seen']]
                                    + [eintrag.get('first_seen') or zyklus])
        eintrag['last_verified'] = max([m['last_verified'] for m in eintrag['mitglieder'] if m['last_verified']]
                                       + [eintrag.get('last_verified') or ''], default=None) or None
        eintrag['titel'] = eintrag.get('titel') or mitglieder[0].get('title')
        for f in mitglieder[0].get('files') or []:
            if f and f not in eintrag['files']:
                eintrag['files'].append(f)
        for e in mitglieder[0].get('entities') or []:
            if e and e not in eintrag['entities']:
                eintrag['entities'].append(e)
        for o in mitglieder[0].get('locations') or []:
            if o and o not in eintrag['locations']:
                eintrag['locations'].append(o)
        eintrag['beschreibung'] = eintrag.get('beschreibung') or mitglieder[0].get('description')
        eintrag['kategorie'] = eintrag.get('kategorie') or mitglieder[0].get('category')

        gemeinsam.append(_befund_aus_eintrag(eintrag, mitglieder, gruppe, zyklus))

    # Registerbefunde, die in diesem Lauf nicht auftauchen: nicht erneut geprüft, nie behoben
    for rid, eintrag in register['befunde'].items():
        if rid in gesehen:
            continue
        if eintrag.get('status') in (BEHOBEN, WIDERLEGT) and eintrag.get('abgeschlossen'):
            continue
        vorher = eintrag.get('status')
        eintrag['status'] = NICHT_GEPRUEFT
        if vorher and vorher != NICHT_GEPRUEFT:
            eintrag['verlauf'].append({'datum': zyklus, 'art': 'status',
                                       'wert': NICHT_GEPRUEFT, 'quelle': 'Gemeinsamer Bericht',
                                       'original': vorher})
        gemeinsam.append(_befund_aus_eintrag(eintrag, eintrag['mitglieder'], {}, zyklus))
    return gemeinsam, neue_ids


def _original_id(b):
    for oid in b.get('original_ids') or []:
        if oid.get('id'):
            return oid['id']
    return None


def _befund_aus_eintrag(eintrag, mitglieder, gruppe, zyklus):
    """Baut den gemeinsamen Befund für Bericht und JSON."""
    quellen = {}
    for m in mitglieder:
        schluessel = m['source']
        eintrag_q = quellen.setdefault(schluessel, {
            'source': schluessel, 'methoden': [], 'original_ids': [],
            'severity': [], 'severity_original': [], 'status': [], 'status_original': [],
            'last_seen': None,
        })
        if isinstance(m, dict):
            methode = m.get('method') if 'method' in m else None
            if methode and methode not in eintrag_q['methoden']:
                eintrag_q['methoden'].append(methode)
            oid = m.get('original_ids') if 'original_ids' in m else None
            if oid:
                eintrag_q['original_ids'].extend(oid)
            elif m.get('original_id'):
                eintrag_q['original_ids'].append({'source': m['source'], 'method': m.get('method'),
                                                  'id': m['original_id']})
            for feld in ('severity', 'severity_original', 'status', 'status_original'):
                wert = m.get(feld)
                if wert and wert not in eintrag_q[feld]:
                    eintrag_q[feld].append(wert)
            if m.get('last_seen'):
                eintrag_q['last_seen'] = max(eintrag_q['last_seen'] or '', m['last_seen'])
    status = eintrag.get('status')
    schwere_liste = sorted({s for q in quellen.values() for s in q['severity']},
                           key=lambda s: SCHWERE_RANG.get(s, 9))
    return {
        'id': eintrag['id'], 'title': eintrag.get('titel') or 'unbekannt',
        'category': eintrag.get('kategorie') or 'unbekannt',
        'description': eintrag.get('beschreibung') or '',
        'severity': eintrag.get('severity') or SCHWERE_UNBEKANNT,
        'severity_gemeldet': schwere_liste,
        'severity_abweichend': len([s for s in schwere_liste if s != SCHWERE_UNBEKANNT]) > 1,
        'status': status or NICHT_GEPRUEFT,
        'quellen': list(quellen.values()),
        'source': '+'.join(sorted(quellen)) or 'unbekannt',
        'method': '+'.join(sorted({mm for q in quellen.values() for mm in q['methoden']})) or 'unbekannt',
        'files': sorted(set(eintrag.get('files') or [])),
        'entities': sorted(set(eintrag.get('entities') or [])),
        'locations': eintrag.get('locations') or [],
        'first_seen': eintrag.get('first_seen'), 'last_seen': eintrag.get('last_seen'),
        'last_verified': eintrag.get('last_verified'),
        'mitglieder': mitglieder, 'reviews': eintrag.get('reviews') or [],
        'ausnahme': eintrag.get('ausnahme'), 'verlauf': eintrag.get('verlauf') or [],
        'neu': eintrag.get('erstellt') == zyklus,
        'wiederaufgetreten': _wiederaufgetreten(eintrag.get('verlauf') or [],
                                                 [m for m in mitglieder if isinstance(m, dict) and m.get('status')]),
        'ohne_nachpruefung': (status == BEHOBEN and not eintrag.get('last_verified')),
        'moegliche_ueberschneidung': gruppe.get('moeglich') if gruppe else None,
    }
