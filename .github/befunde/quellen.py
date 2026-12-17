#!/usr/bin/env python3
"""Adapter: liest die vier Ergebnisquellen und überführt sie in das gemeinsame Modell.

  Claude        technische und inhaltliche Nachtprüfung   (00 Inbox/Nachtprüfung <Datum>.md)
  ChatGPT       technische Python-Prüfengine              (Technische_Pruefung/latest.json)
  ChatGPT       inhaltliche Kanonprüfung                  (Werkzeuge/ChatGPT/stand.json + Prüfbericht)
  Perplexity    Formprüfung und Kanonabgleich             (form.py, abgleich.py)

Jeder Adapter gibt ein Bündel zurück: befunde, meta, abdeckung. Fehlt eine Quelle oder ist
sie beschädigt, wird das als Zustand gemeldet und nicht als leere Befundliste ausgegeben.
Es werden nur gelesen: keine Datei einer Prüfinstanz wird verändert.
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modell import (AUSNAHME, BEHOBEN, METHODEN, OFFEN, SCHWERE_UNBEKANNT, VERDACHT,
                    neuer_befund, status as status_map, schweregrad, titel_hash)

KANON_WURZEL = '10 Welten/Firbrook'
BERICHTE = '10 Welten/Firbrook/Werkzeuge/ChatGPT/Prüfberichte'

# Schweregrade der Perplexity-Prüfungen, bewusst je Prüfung festgelegt
SCHWERE_PRUEFUNG = {
    'tabelle_zeile_abweichend': 'Mittel', 'zaun_offen': 'Hoch',
    'abschnitt_nummer_doppelt': 'Gering', 'kennung_unbekannt': 'Mittel',
    'bauwerk_abschnitt_fehlt': 'Gering', 'quelle_unbekannt': 'Mittel',
    'quelle_fehlt': 'Gering', 'zahl_nicht_belegt': 'Gering',
    'wohnsitz_nicht_im_haus': 'Mittel',
}
METHODE_PRUEFUNG = {'formpruefung': 'Formal', 'kanonabgleich': 'Inhaltlich'}


# ---------------------------------------------------------------- Hilfsmittel

def lies_text(pfad):
    try:
        with open(pfad, encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        return ''


def lies_json(pfad):
    """Gibt (daten, fehler) zurück; ein beschädigtes JSON ist ein Fehler, keine leere Liste."""
    if not os.path.exists(pfad):
        return None, 'nicht vorhanden'
    try:
        with open(pfad, encoding='utf-8') as f:
            daten = json.load(f)
        if not isinstance(daten, dict):
            return None, 'kein JSON-Objekt'
        return daten, None
    except (ValueError, OSError) as e:
        return None, f'beschädigt: {type(e).__name__}'


def git(vault, *args):
    try:
        r = subprocess.run(['git', '-C', vault, *args], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def git_kopf(vault):
    return git(vault, 'rev-parse', 'HEAD')


def git_commit_datei(vault, rel):
    aus = git(vault, 'log', '-1', '--format=%H', '--', rel)
    return aus or None


def git_datum_commit(vault, commit):
    aus = git(vault, 'show', '-s', '--format=%cI', commit)
    return aus[:10] if aus else None


def relevante_aenderungen(vault, von, bis):
    """Kanonänderungen zwischen zwei Commits, ohne Prüfberichte und Werkzeuge.

    Gibt (anzahl, dateien, unbekannt) zurück. Reine Prüfbericht-Commits zählen nicht.
    """
    if not von or not bis or von == bis:
        return 0, [], False
    aus = git(vault, 'diff', '--name-only', f'{von}..{bis}')
    if aus is None:
        return None, [], True
    dateien = []
    for d in aus.splitlines():
        d = d.strip()
        if not d or not d.endswith('.md'):
            continue
        if d.startswith(KANON_WURZEL) and '/Werkzeuge/' not in d:
            dateien.append(d)
        elif d.startswith('10 Welten/') and '/Werkzeuge/' not in d:
            dateien.append(d)
    return len(dateien), sorted(dateien), False


def tage_zwischen(a, b):
    try:
        return (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days
    except (ValueError, TypeError):
        return None


def meta(quelle, methode, datum=None, beginn=None, ende=None, commit=None,
         bericht_commit=None, laufstatus=None, umfang=None, vollstaendigkeit=None,
         fehler=None, zyklus=None):
    alter = tage_zwischen(datum, zyklus) if datum and zyklus else None
    if not datum:
        aktualitaet = 'Nicht verifizierbar'
    elif alter is None:
        aktualitaet = 'Nicht verifizierbar'
    elif alter < 0:
        aktualitaet = 'Nicht verifizierbar'
    elif alter == 0:
        aktualitaet = 'Aktuell'
    else:
        aktualitaet = 'Veraltet'
    if laufstatus and 'fehlgeschlagen' in str(laufstatus).lower():
        aktualitaet = 'Fehlgeschlagen'
    if laufstatus and ('partial' in str(laufstatus).lower() or 'teilweise' in str(laufstatus).lower()):
        if aktualitaet == 'Aktuell':
            aktualitaet = 'Teilweise abgeschlossen'
    return {'quelle': quelle, 'methode': methode, 'datum': datum, 'beginn': beginn,
            'ende': ende, 'commit': commit, 'bericht_commit': bericht_commit,
            'laufstatus': laufstatus, 'alter_tage': alter, 'aktualitaet': aktualitaet,
            'umfang': umfang, 'vollstaendigkeit': vollstaendigkeit,
            'fehler': fehler or []}


def _leer(quelle, methode, grund):
    return {'befunde': [], 'meta': meta(quelle, methode, fehler=[grund], laufstatus='fehlgeschlagen'),
            'abdeckung': {'zustand': 'Nicht verfügbar', 'grund': grund}}


# ---------------------------------------------------------------- Claude

def _claude_dokumente(text):
    """Zieht Dokumentnamen aus einem Claude-Befundtext."""
    namen = []
    for m in re.finditer(r'\[\[([^\]|#]+)', text):
        namen.append(m.group(1).strip())
    for feld in ('dokument', 'baende', 'band', 'datei', 'pfad'):
        m = re.search(rf'\b{feld}:\s*([^·←]+)', text)
        if m:
            for teil in re.split(r',\s*', m.group(1)):
                teil = teil.strip().strip('„“"')
                if teil and len(teil) > 2:
                    namen.append(teil)
    return sorted({n for n in namen if n and not n.startswith('http')})


def _claude_zeilen(text):
    zeilen = []
    for m in re.finditer(r'\bZ\.\s*(\d+)(?:\s*[–-]\s*(\d+))?', text):
        zeilen.append({'zeile': int(m.group(1)),
                       'bis': int(m.group(2)) if m.group(2) else None})
    m = re.search(r'\bzeile:\s*(\d+)', text)
    if m:
        zeilen.append({'zeile': int(m.group(1)), 'bis': None})
    return zeilen


def _claude_entitaeten(text):
    werte = []
    for feld in ('name', 'person', 'figur', 'fahrzeug', 'ort', 'ereignis', 'organisation',
                 'notizen', 'betrieb', 'haus'):
        for m in re.finditer(rf'\b{feld}:\s*([^·←]+)', text):
            w = m.group(1).strip().strip('„“"')
            if w and len(w) > 1:
                werte.append(w)
    return sorted(set(werte))


def claude(vault, zyklus):
    pfade = sorted(glob.glob(os.path.join(vault, '00 Inbox', 'Nachtprüfung *.md')))
    if not pfade:
        return _leer('Claude', 'Inhaltlich', 'keine Nachtprüfung gefunden')
    wahl = [p for p in pfade if os.path.basename(p) <= f'Nachtprüfung {zyklus}.md'] or pfade
    pfad = wahl[-1]
    rel = os.path.relpath(pfad, vault).replace(os.sep, '/')
    text = lies_text(pfad)
    m = re.search(r'Nachtprüfung (\d{4}-\d{2}-\d{2})', os.path.basename(pfad))
    datum = m.group(1) if m else None

    commit = None
    stand, fehler_stand = lies_json(os.path.join(vault, '.github', 'nachtpruefung', 'stand.json'))
    if stand and stand.get('datum') == datum:
        commit = stand.get('commit')
    if not commit:
        m = re.search(r'\(([0-9a-f]{7,40})\s*→\s*([0-9a-f]{7,40})\)', text)
        if m:
            commit = m.group(2)
    offen = neu = erledigt = gedeckt = None
    m = re.search(r'(\d+)\s+Befunde offen,\s*\*{0,2}(\d+)\*{0,2}\s+neu,\s*(\d+)\s+seit der letzten Nacht erledigt;'
                  r'\s*(\d+)\s+weitere sind durch das Ausnahmenregister gedeckt', text)
    if m:
        offen, neu, erledigt, gedeckt = (int(g) for g in m.groups())

    befunde = []
    # inhaltliche Befunde: Abschnitt "## Inhaltlich (Claude)", je Zeile
    # - **Art** · [[Band#Abschnitt]] ↔ [[Band#Abschnitt]]: Text
    inhalt_teil = text.split('## Inhaltlich (Claude)', 1)
    if len(inhalt_teil) > 1:
        for zeile in inhalt_teil[1].split('\n## ', 1)[0].splitlines():
            m = re.match(r'^-\s*\*\*(Widerspruch|Dopplung|Fehler|Rückfrage|Hinweis)\*\*\s*·\s*(.+\S)\s*$',
                         zeile.strip())
            if not m:
                continue
            art, rest = m.group(1), m.group(2)
            if ']]: ' in rest:
                ort, aussage = rest.split(']]: ', 1)
                ort += ']]'
            else:
                ort, aussage = '', rest
            befunde.append(neuer_befund(
                'Claude', 'Inhaltlich', art, aussage,
                title=f'{art}: {aussage[:70]}',
                severity=schweregrad('Claude', art), severity_original=art,
                status=VERDACHT if art == 'Rückfrage' else OFFEN, status_original=art.lower(),
                files=_claude_dokumente(rest), locations=_claude_zeilen(aussage),
                entities=[], evidence=rest,
                source_commit=commit, first_seen=datum, last_seen=datum,
                original={'datei': rel, 'abschnitt': 'Inhaltlich (Claude)', 'ort': ort,
                          'zeile': zeile.strip()}))

    # offene Befunde: Callouts je Prüfung, Bullet je Befund
    teil = text.split('## Alle Befunde', 1)[-1]
    teil = teil.split('## Durch das Ausnahmenregister gedeckt', 1)[0]
    kategorie = None
    for zeile in teil.splitlines():
        m = re.match(r'^>\s*\[!note\]-\s*(.+?)\s*·\s*(.+?)\s*\((\d+)\)\s*$', zeile)
        if m:
            kategorie = m.group(2)
            continue
        m = re.match(r'^>\s*-\s*(.*\S)\s*$', zeile)
        if m and kategorie:
            inhalt = m.group(1)
            befunde.append(neuer_befund(
                'Claude', 'Inhaltlich', kategorie, inhalt,
                title=kategorie, severity=schweregrad('Claude', _claude_stufe(inhalt, kategorie)),
                severity_original=_claude_stufe(inhalt, kategorie),
                status=OFFEN, status_original='offen',
                files=_claude_dokumente(inhalt), locations=_claude_zeilen(inhalt),
                entities=_claude_entitaeten(inhalt), evidence=inhalt,
                source_commit=commit, first_seen=datum, last_seen=datum,
                original={'datei': rel, 'kategorie': kategorie, 'bullet': inhalt}))

    # durch das Ausnahmenregister gedeckte Befunde: Status Ausnahme, Ausnahme als Beleg
    gedeckt_teil = text.split('## Durch das Ausnahmenregister gedeckt', 1)
    if len(gedeckt_teil) > 1:
        for zeile in gedeckt_teil[1].splitlines():
            m = re.match(r'^>\s*-\s*(.*\S)\s*$', zeile)
            if not m:
                continue
            inhalt = m.group(1)
            ausnahme = ''
            if '←' in inhalt:
                inhalt, ausnahme = [t.strip() for t in inhalt.rsplit('←', 1)]
            ausnahme = ausnahme.strip('*').strip()
            kategorie = inhalt.split('·', 1)[1].split(':', 1)[0].strip() if '·' in inhalt else 'unbekannt'
            befunde.append(neuer_befund(
                'Claude', 'Inhaltlich', kategorie, inhalt,
                title=kategorie, severity=schweregrad('Claude', _claude_stufe(inhalt, kategorie)),
                severity_original=_claude_stufe(inhalt, kategorie),
                status=AUSNAHME, status_original='durch Ausnahmenregister gedeckt',
                files=_claude_dokumente(inhalt), locations=_claude_zeilen(inhalt),
                entities=_claude_entitaeten(inhalt),
                evidence=None,
                source_commit=commit, first_seen=datum, last_seen=datum,
                original={'datei': rel, 'bullet': m.group(1), 'ausnahme': ausnahme}))

    gelesen = None
    m = re.search(r'Gelesen \([^)]*\):\s*([^\n]+)', text)
    if m:
        gelesen = len([t for t in re.split(r',| und ', m.group(1)) if t.strip()])
    abdeckung = {
        'zustand': 'Teilweise bekannt',
        'inventarisiert': None,
        'gelesen': gelesen,
        'technisch_geprueft': None,
        'inhaltlich_geprueft': None,
        'uebergreifend': None,
        'regeln_ausgefuehrt': None,
        'datensaetze': None,
        'regeln_fehlgeschlagen': None,
        'regeln_null_treffer': None,
        'ungepruefte_bereiche': 'unbekannt',
        'hinweis': ('Zahlen aus dem Kopf der Nachtprüfung; Dokumentzahlen nur für die '
                    'tatsächlich gegengelesenen Änderungen bekannt'),
        'zaehlung': {'offen': offen, 'neu': neu, 'erledigt': erledigt, 'gedeckt': gedeckt},
    }
    return {'befunde': befunde,
            'meta': meta('Claude', 'Inhaltlich', datum=datum, commit=commit,
                         bericht_commit=git_commit_datei(vault, rel),
                         laufstatus='abgeschlossen' if offen is not None else None,
                         umfang=f'{len(befunde)} Befunde im Bericht', vollstaendigkeit='unbekannt',
                         fehler=[fehler_stand] if fehler_stand and fehler_stand != 'nicht vorhanden' else [],
                         zyklus=zyklus),
            'abdeckung': abdeckung}


def _claude_stufe(inhalt, kategorie):
    """Claude nennt die Stufe teils im Text (stufe: Rückfrage), sonst gibt sie der Prüfname."""
    m = re.search(r'\bstufe:\s*(\w+)', inhalt)
    if m:
        return m.group(1)
    for stufe in ('Widerspruch', 'Fehler', 'Dopplung', 'Hinweis'):
        if kategorie and stufe.lower() in kategorie.lower():
            return stufe
    return 'Hinweis'


# ---------------------------------------------------------------- ChatGPT technisch

def chatgpt_technisch(vault, zyklus):
    rel = f'{KANON_WURZEL}/Werkzeuge/ChatGPT/Technische_Pruefung/latest.json'
    pfad = os.path.join(vault, rel)
    d, fehler = lies_json(pfad)
    if d is None:
        return _leer('ChatGPT', 'Technisch', f'Technische_Pruefung/latest.json {fehler}')
    datum = (d.get('created_at') or '')[:10] or None
    befunde = []
    for f in d.get('findings', []) or []:
        if not isinstance(f, dict):
            continue
        befunde.append(neuer_befund(
            'ChatGPT', 'Technisch', f.get('rule') or 'unbekannt',
            f.get('evidence') or f.get('id') or '',
            title=f.get('rule'), severity=SCHWERE_UNBEKANNT,
            status=status_map('ChatGPT', f.get('status')), status_original=f.get('status'),
            files=[f.get('path')] if f.get('path') else [],
            locations=[{'zeile': f.get('line'), 'bis': None}] if f.get('line') else [],
            evidence=f.get('evidence'), source_commit=d.get('source_commit'),
            first_seen=datum, last_seen=datum, original=f))
    cov = d.get('coverage') or []
    regeln = [c for c in cov if isinstance(c, dict) and c.get('rule')]
    null_treffer = [c for c in regeln if c.get('rule') != 'read' and not c.get('checks')]
    fehlgeschlagen = [c for c in regeln if c.get('status') not in ('passed', None)]
    inv = d.get('inventory') or {}
    abdeckung = {
        'zustand': 'Teilweise bekannt',
        'inventarisiert': inv.get('tracked'),
        'gelesen': inv.get('read'),
        'technisch_geprueft': inv.get('read'),
        'inhaltlich_geprueft': 0,
        'uebergreifend': None,
        'regeln_ausgefuehrt': len(regeln),
        'datensaetze': sum(int(c.get('checks') or 0) for c in regeln),
        'regeln_fehlgeschlagen': len(fehlgeschlagen),
        'regeln_null_treffer': len(null_treffer),
        'ungepruefte_bereiche': inv.get('excluded'),
        'hinweis': ('technische Prüfung, keine semantische; Regeln mit null Datensätzen sind '
                    'ausgeführt, aber ohne geprüften Sachverhalt'),
        'null_treffer_regeln': sorted({c.get('rule') for c in null_treffer})[:20],
    }
    return {'befunde': befunde,
            'meta': meta('ChatGPT', 'Technisch', datum=datum, commit=d.get('source_commit'),
                         bericht_commit=git_commit_datei(vault, rel), laufstatus=d.get('status'),
                         umfang=f"{len(regeln)} Regelzeilen, {inv.get('read')} gelesene Dokumente",
                         vollstaendigkeit='technisch vollständig nach eigener Angabe'
                         if d.get('status') == 'implemented_rules_completed' else 'unbekannt',
                         fehler=[str(e) for e in (d.get('errors') or [])], zyklus=zyklus),
            'abdeckung': abdeckung}


# ---------------------------------------------------------------- ChatGPT inhaltlich

def _url_teile(url):
    """Zerlegt eine GitHub-Blob-URL in Pfad, Commit und Zeilenbereich."""
    m = re.match(r'https://github\.com/[^/]+/[^/]+/blob/([0-9a-f]+)/([^#]+)(?:#L(\d+)(?:-L(\d+))?)?', url)
    if not m:
        return None, None, []
    pfad = urllib.parse.unquote(m.group(2))
    ort = []
    if m.group(3):
        ort.append({'zeile': int(m.group(3)), 'bis': int(m.group(4)) if m.group(4) else None})
    return pfad, m.group(1), ort


def _bericht_befunde(text, bekannt):
    """Liest Befunde aus dem inhaltlichen Prüfbericht, die im Prüfstand noch fehlen."""
    befunde = []
    for zeile in text.splitlines():
        m = re.match(r'^-\s*(FB-CGPT-[A-Z]*-?\d+)\s*\((.*?)\):\s*(.+)$', zeile.strip())
        if not m:
            continue
        bid, klammer, rest = m.group(1), m.group(2), m.group(3)
        if bid in bekannt:
            continue
        teile = [t.strip() for t in klammer.split(',')]
        schwere = teile[0] if teile else None
        stand = teile[1] if len(teile) > 1 else None
        urls = re.findall(r'https://github\.com/\S+', rest)
        ohne_urls = re.sub(r'https://github\.com/\S+', '', rest)
        files, orte, commits = [], [], []
        for u in urls:
            p, c, o = _url_teile(u.rstrip(' .,;'))
            if p:
                files.append(p)
                orte.extend(o)
                commits.append(c)
        beschreibung = re.sub(r'\s+', ' ', ohne_urls).strip(' .;-')
        befunde.append(neuer_befund(
            'ChatGPT', 'Inhaltlich', teile[0] if len(teile) > 2 else 'Kanonprüfung',
            beschreibung, title=None,
            severity=schweregrad('ChatGPT', schwere), severity_original=schwere,
            status=status_map('ChatGPT', stand), status_original=stand,
            files=files, locations=orte, evidence=beschreibung,
            source_commit=commits[0] if commits else None, first_seen=None, last_seen=None,
            original={'id': bid, 'klammer': klammer, 'text': rest}))
        # ID als Ursprungs-ID nachtragen
        befunde[-1]['original_ids'] = [{'source': 'ChatGPT', 'method': 'Inhaltlich', 'id': bid}]
    return befunde


def _claude_bewertungen(text):
    """Liest ChatGPTs Bewertungen von Claude-Befunden aus dem Abschnitt Claude-Abgleich."""
    teil = text.split('## Claude-Abgleich', 1)
    if len(teil) < 2:
        return []
    teil = teil[1].split('\n## ', 1)[0]
    bewertungen = []
    for zeile in teil.splitlines():
        z = zeile.strip().lstrip('-* ').strip()
        if not z or len(z) < 15:
            continue
        m = re.match(r'^([A-ZÄÖÜ][\wÄÖÜäöüß .\-]{2,60}):\s*(.+)$', z)
        if not m:
            continue
        betreff, aussage = m.group(1).strip(), m.group(2).strip()
        klein = aussage.lower()
        if any(w in klein for w in ('fehlalarm', 'keine korrektur', 'vereinbar', 'kein bestätigter',
                                    'nicht geschlossen', 'keine änderung erforderlich')):
            urteil = 'widerlegt'
        elif any(w in klein for w in ('zutreffend', 'bestätigt', 'besteht zu recht')):
            urteil = 'bestätigt'
        else:
            urteil = 'unbekannt'
        bewertungen.append({'instanz': 'ChatGPT', 'betreff': betreff, 'aussage': aussage,
                            'urteil': urteil})
    return bewertungen


def chatgpt_inhaltlich(vault, zyklus):
    rel_stand = f'{KANON_WURZEL}/Werkzeuge/ChatGPT/stand.json'
    d, fehler = lies_json(os.path.join(vault, rel_stand))
    if d is None:
        return _leer('ChatGPT', 'Inhaltlich', f'Werkzeuge/ChatGPT/stand.json {fehler}')
    befunde, bekannt = [], set()
    for f in d.get('findings', []) or []:
        if not isinstance(f, dict):
            continue
        files, orte, commits = [], [], []
        for u in f.get('sources') or []:
            p, c, o = _url_teile(u)
            if p:
                files.append(p)
                orte.extend(o)
                commits.append(c)
        datum = None
        for c in commits:
            datum = datum or git_datum_commit(vault, c)
        befunde.append(neuer_befund(
            'ChatGPT', 'Inhaltlich', f.get('category') or 'unbekannt',
            f.get('evidence') or '', title=f.get('title'),
            severity=schweregrad('ChatGPT', f.get('severity')),
            severity_original=f.get('severity'),
            status=status_map('ChatGPT', f.get('status')), status_original=f.get('status'),
            files=files, locations=orte, evidence=f.get('evidence'),
            proposal=f.get('proposal'), source_commit=commits[0] if commits else None,
            first_seen=datum, last_seen=datum,
            original_ids=[{'source': 'ChatGPT', 'method': 'Inhaltlich', 'id': f.get('id')}] if f.get('id') else [],
            original=f))
        if f.get('id'):
            bekannt.add(f['id'])

    ta = d.get('daily_audit') or {}
    bericht_rel = ta.get('report')
    zusatz, bewertungen = [], []
    if bericht_rel:
        text = lies_text(os.path.join(vault, bericht_rel.replace('/', os.sep)))
        if text:
            zusatz = _bericht_befunde(text, bekannt)
            bewertungen = _claude_bewertungen(text)
        else:
            bericht_rel = None
    befunde.extend(zusatz)

    datum = ta.get('date')
    commit = ta.get('source_commit')
    bericht_commit = git_commit_datei(vault, bericht_rel) if bericht_rel else None
    abdeckung = {
        'zustand': 'Teilweise bekannt',
        'inventarisiert': None, 'gelesen': None,
        'technisch_geprueft': 0, 'inhaltlich_geprueft': None, 'uebergreifend': None,
        'regeln_ausgefuehrt': None, 'datensaetze': None,
        'regeln_fehlgeschlagen': None, 'regeln_null_treffer': None,
        'ungepruefte_bereiche': ', '.join(ta.get('excluded') or []) or 'unbekannt',
        'hinweis': ('inhaltliche Teilprüfung; eigene Abdeckungsangaben als Text, keine Zahl '
                    'geprüfter Dokumente'),
        'angaben': ta.get('coverage') or [],
        'offen': ta.get('pending'),
    }
    return {'befunde': befunde,
            'meta': meta('ChatGPT', 'Inhaltlich', datum=datum, commit=commit,
                         bericht_commit=bericht_commit, laufstatus=ta.get('status'),
                         umfang=f'{len(befunde)} Befunde, Bericht {bericht_rel or "unbekannt"}',
                         vollstaendigkeit='teilweise (eigene Angabe)',
                         fehler=[x for x in (d.get('errors') or []) if isinstance(x, str)],
                         zyklus=zyklus),
            'abdeckung': abdeckung, 'bewertungen': bewertungen,
            'bericht': bericht_rel}


# ---------------------------------------------------------------- Perplexity

def _starte(skript, vault, bereich):
    with tempfile.NamedTemporaryFile('r', suffix='.json', delete=False) as tmp:
        ziel = tmp.name
    try:
        r = subprocess.run([sys.executable, '-I', skript, vault, bereich, '--json', ziel],
                           capture_output=True, text=True, timeout=900)
        if r.returncode != 0:
            return None, f'Fehler {r.returncode}: {(r.stderr or "").strip()[:200]}'
        with open(ziel, encoding='utf-8') as f:
            return json.load(f), None
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        return None, f'{type(e).__name__}: {e}'
    finally:
        if os.path.exists(ziel):
            os.unlink(ziel)


def perplexity(vault, zyklus):
    befunde, metas, abdeckungen, fehler = [], [], [], []
    for ordner, skript in (('formpruefung', 'form.py'), ('kanonabgleich', 'abgleich.py')):
        pfad = os.path.join(vault, '.github', ordner, skript)
        rel = os.path.relpath(pfad, vault).replace(os.sep, '/')
        if not os.path.exists(pfad):
            fehler.append(f'{rel} fehlt')
            metas.append(meta('Perplexity', METHODE_PRUEFUNG[ordner], fehler=[f'{rel} fehlt'],
                              laufstatus='fehlgeschlagen', zyklus=zyklus))
            continue
        d, f = _starte(pfad, vault, '10 Welten')
        if d is None:
            fehler.append(f'{rel}: {f}')
            metas.append(meta('Perplexity', METHODE_PRUEFUNG[ordner], fehler=[f], laufstatus='fehlgeschlagen', zyklus=zyklus))
            continue
        regeln, null_treffer, treffer = 0, [], 0
        for pruefung, liste in d.items():
            if not isinstance(liste, list):
                continue
            regeln += 1
            if not liste:
                null_treffer.append(pruefung)
            for x in liste:
                if not isinstance(x, dict):
                    continue
                treffer += 1
                text = x.get('text') or x.get('fundstelle') or ''
                befunde.append(neuer_befund(
                    'Perplexity', METHODE_PRUEFUNG[ordner], pruefung, text,
                    title=pruefung, severity=SCHWERE_PRUEFUNG.get(pruefung, SCHWERE_UNBEKANNT),
                    severity_original=None, status=OFFEN, status_original='offen',
                    files=[x['notiz']] if x.get('notiz') else [],
                    locations=[{'zeile': x.get('zeile'), 'bis': None}] if x.get('zeile') else [],
                    evidence=text, source_commit=git_kopf(vault),
                    first_seen=zyklus, last_seen=zyklus, original=x))
        metas.append(meta('Perplexity', METHODE_PRUEFUNG[ordner], datum=zyklus,
                          commit=git_kopf(vault), bericht_commit=git_commit_datei(vault, rel),
                          laufstatus='abgeschlossen', umfang=f'{regeln} Regeln, {treffer} Befunde',
                          vollstaendigkeit='unbekannt', zyklus=zyklus))
        abdeckungen.append({'zustand': 'Teilweise bekannt',
                            'inventarisiert': d.get('zusammenfassung', {}).get('dokumente'),
                            'gelesen': d.get('zusammenfassung', {}).get('dokumente'),
                            'technisch_geprueft': None, 'inhaltlich_geprueft': None,
                            'uebergreifend': None, 'regeln_ausgefuehrt': regeln,
                            'datensaetze': treffer, 'regeln_fehlgeschlagen': 0,
                            'regeln_null_treffer': len(null_treffer),
                            'ungepruefte_bereiche': 'unbekannt',
                            'hinweis': 'eigene Prüfungen; Regeln mit null Treffern sind ausgeführt, '
                                       'aber ohne geprüften Sachverhalt',
                            'null_treffer_regeln': null_treffer})
    return {'befunde': befunde, 'metas': metas, 'abdeckungen': abdeckungen, 'fehler': fehler}


# ---------------------------------------------------------------- Sammeln

def sammeln(vault, zyklus, mit_perplexity=True):
    """Führt alle vier Ergebnisquellen zusammen. Gibt Befunde, Quellenmetas, Abdeckung zurück."""
    befunde, metas, abdeckungen, bewertungen, berichte = [], [], [], [], {}
    for ergebnis in (claude(vault, zyklus), chatgpt_technisch(vault, zyklus),
                     chatgpt_inhaltlich(vault, zyklus)):
        befunde.extend(ergebnis['befunde'])
        metas.append(ergebnis['meta'])
        abdeckungen.append(dict(ergebnis['abdeckung'], quelle=ergebnis['meta']['quelle'],
                                methode=ergebnis['meta']['methode']))
        if ergebnis.get('bewertungen'):
            bewertungen.extend(ergebnis['bewertungen'])
        if ergebnis.get('bericht'):
            berichte['chatgpt_inhaltlich'] = ergebnis['bericht']
    if mit_perplexity:
        pe = perplexity(vault, zyklus)
        befunde.extend(pe['befunde'])
        metas.extend(pe['metas'])
        for a, m in zip(pe['abdeckungen'], pe['metas']):
            abdeckungen.append(dict(a, quelle='Perplexity', methode=m['methode']))
        # Fehler stehen schon in der Meta des fehlgeschlagenen Werkzeugs (pe['metas']);
        # eine zweite Fehler-Meta würde dieselbe Störung doppelt ausweisen.
    for b in befunde:
        b['first_seen'] = b['first_seen'] or None
        b['last_seen'] = b['last_seen'] or zyklus
        b['last_verified'] = b['last_verified'] or None
    return {'befunde': befunde, 'metas': metas, 'abdeckungen': abdeckungen,
            'bewertungen': bewertungen, 'berichte': berichte}
