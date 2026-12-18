#!/usr/bin/env python3
"""Gemeinsames Befundmodell: Felder, Schweregrade, Status, Normalisierung.

Alle Prüfinstanzen liefern ihre Befunde in eigenen Formaten. Die Adapter in quellen.py
überführen sie hierher. Fehlende Angaben bleiben None und werden als "unbekannt"
ausgegeben; das Modul erfindet nichts.

Schweregrade und Status der Quellen werden auf die gemeinsame Klassifikation abgebildet,
die Originalwerte bleiben daneben erhalten (severity_original, status_original).
"""
import hashlib
import re
import unicodedata

# gemeinsame Schweregrade
KRITISCH, HOCH, MITTEL, GERING, HINWEIS, SCHWERE_UNBEKANNT = (
    'Kritisch', 'Hoch', 'Mittel', 'Gering', 'Hinweis', 'Unbekannt')
SCHWEREGRADE = (KRITISCH, HOCH, MITTEL, GERING, HINWEIS, SCHWERE_UNBEKANNT)
SCHWERE_RANG = {KRITISCH: 0, HOCH: 1, MITTEL: 2, GERING: 3, HINWEIS: 4, SCHWERE_UNBEKANNT: 5}

# gemeinsame Status
NEU, OFFEN, BESTAETIGT, STRITTIG, VERDACHT, INFO_LUECKE, AUSNAHME, BEWUSST_OFFEN = (
    'Neu', 'Offen', 'Bestätigt', 'Strittig', 'Verdachtsfall', 'Informationslücke',
    'Durch Ausnahme gedeckt', 'Bewusst offengelassen')
ZURUECKGESTELLT, AUSSERHALB, BEHOBEN, WIDERLEGT, NICHT_GEPRUEFT = (
    'Zurückgestellt', 'Außerhalb des Prüfumfangs', 'Behoben', 'Widerlegt', 'Nicht erneut geprüft')
STATUS = (NEU, OFFEN, BESTAETIGT, STRITTIG, VERDACHT, INFO_LUECKE, AUSNAHME, BEWUSST_OFFEN,
          ZURUECKGESTELLT, AUSSERHALB, BEHOBEN, WIDERLEGT, NICHT_GEPRUEFT)

METHODEN = ('Technisch', 'Inhaltlich', 'Formal')
QUELLEN = ('Claude', 'ChatGPT', 'Perplexity')
# Stillgelegte Quellen: ihre alten Einträge bleiben im Register, zählen aber nicht mehr für den Status.
# Perplexitys Prüfungen laufen seit 18.12.2026 in der Nachtprüfung (Claude) mit.
STILLGELEGT = ('Perplexity',)

# Abbildung der Quellwerte auf die gemeinsame Klassifikation.
# Der Schlüssel ist klein geschrieben und ohne Akzente; der Originalwert bleibt erhalten.
SCHWERE_QUELLE = {
    'Claude': {'widerspruch': HOCH, 'fehler': MITTEL, 'dopplung': MITTEL, 'hinweis': HINWEIS,
               'rückfrage': GERING, 'rueckfrage': GERING},
    'ChatGPT': {'kritisch': KRITISCH, 'hoch': HOCH, 'mittel': MITTEL, 'gering': GERING,
                'hinweis': HINWEIS, 'info': HINWEIS},
    'Perplexity': {'hoch': HOCH, 'mittel': MITTEL, 'gering': GERING, 'hinweis': HINWEIS},
}
STATUS_QUELLE = {
    'Claude': {'offen': OFFEN, 'neu': NEU, 'erledigt': BEHOBEN, 'behoben': BEHOBEN,
               'gedeckt': AUSNAHME, 'rückfrage': VERDACHT, 'rueckfrage': VERDACHT},
    'ChatGPT': {'bestätigt': BESTAETIGT, 'bestaetigt': BESTAETIGT, 'behoben': BEHOBEN,
                'unklar': VERDACHT, 'candidate': VERDACHT, 'offen': OFFEN,
                'widerlegt': WIDERLEGT, 'zurückgestellt': ZURUECKGESTELLT,
                'ausnahme': AUSNAHME, 'informationslücke': INFO_LUECKE,
                'außerhalb prüfumfang': AUSSERHALB, 'außerhalb des prüfumfangs': AUSSERHALB},
    'Perplexity': {'offen': OFFEN, 'kandidat': VERDACHT, 'candidate': VERDACHT},
}


def norm(s):
    if not isinstance(s, str):
        return ''
    s = unicodedata.normalize('NFKD', s.lower().replace('ß', 'ss'))
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9\s]', ' ', s)).strip()


def _genormt(tabelle):
    # norm() entfernt Umlautzeichen (rückfrage → ruckfrage); die Schlüssel der Tabellen
    # werden deshalb genauso genormt, sonst fänden Werte mit Umlaut nie ihren Eintrag.
    return {q: {norm(k): v for k, v in werte.items()} for q, werte in tabelle.items()}


_SCHWERE_NORM = _genormt(SCHWERE_QUELLE)
_STATUS_NORM = _genormt(STATUS_QUELLE)


def schweregrad(quelle, wert):
    if not wert:
        return SCHWERE_UNBEKANNT
    return _SCHWERE_NORM.get(quelle, {}).get(norm(wert), SCHWERE_UNBEKANNT)


def status(quelle, wert):
    if not wert:
        return OFFEN
    return _STATUS_NORM.get(quelle, {}).get(norm(wert), OFFEN)


def titel_hash(text):
    return hashlib.sha1(norm(text).encode('utf-8')).hexdigest()[:12]


def ids_setzen(b):
    """Ergänzt Ursprungs-IDs und die Befund-ID, ohne Angaben zu erfinden.

    Quellen ohne eigene IDs erhalten eine inhaltsbasierte Kennung (FP-...), die in der
    Dokumentation als Ersatzkennung ausgewiesen ist.
    """
    if not b.get('original_ids'):
        alt = b.get('original')
        if isinstance(alt, dict) and alt.get('id'):
            b['original_ids'] = [{'source': b['source'], 'method': b['method'], 'id': alt['id']}]
        elif b.get('description'):
            b['original_ids'] = [{'source': b['source'], 'method': b['method'],
                                  'id': 'FP-' + titel_hash(b['description'])}]
    if not b.get('id'):
        b['id'] = next((o.get('id') for o in b['original_ids'] if o.get('id')), None)
    return b


def unbekannt(wert):
    if wert is None or wert == '' or wert == [] or wert == {}:
        return 'unbekannt'
    return wert


def neuer_befund(quelle, methode, kategorie, beschreibung, **rest):
    """Legt einen Befund im gemeinsamen Modell an."""
    if quelle not in QUELLEN:
        raise ValueError(f'unbekannte Prüfinstanz: {quelle}')
    if methode not in METHODEN:
        raise ValueError(f'unbekannte Methode: {methode}')
    b = {
        'id': None, 'original_ids': [], 'source': quelle, 'method': methode,
        'category': kategorie or 'unbekannt', 'title': None, 'description': beschreibung or '',
        'severity': SCHWERE_UNBEKANNT, 'severity_original': None, 'status': OFFEN,
        'status_original': None, 'confidence': None, 'files': [], 'locations': [],
        'entities': [], 'evidence': None, 'source_commit': None, 'first_seen': None,
        'last_seen': None, 'last_verified': None, 'proposal': None, 'reviews': [],
        'original': None,
    }
    b.update(rest)
    if not b['title'] and b['description']:
        b['title'] = b['description'][:80]
    b['files'] = sorted({f for f in b['files'] if f})
    return b


def ausgabe(b):
    """Befund für JSON: fehlende Angaben ausdrücklich als unbekannt."""
    d = dict(b)
    for feld in ('title', 'category', 'description', 'confidence', 'evidence', 'source_commit',
                 'first_seen', 'last_seen', 'last_verified', 'proposal',
                 'severity_original', 'status_original'):
        d[feld] = unbekannt(d.get(feld))
    if d.get('id') is None:
        d['id'] = 'unbekannt'
    return d
