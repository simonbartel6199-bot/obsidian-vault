#!/usr/bin/env python3
"""Herstellerangaben der Fuhrparkdokumente gegen recherchierte Werte prüfen (Simon, 27.12.2026).

Das Skript liest die technischen Angaben jedes Fahrzeugs aus den Fuhrparkdokumenten einer Welt (Leistung, Drehmoment,
Hubraum, Zylinder, Gänge, Antriebsart, Maße, Radstand, Massen, Kofferraum, Tank, Verbrauch, Akku, Höchstgeschwindigkeit)
und vergleicht sie mit der Referenzdatei `.github/nachtpruefung/herstellerangaben.json`. Die Referenzwerte recherchiert
Claude mit der Websuche beim Hersteller (Datenblatt, Preisliste, Pressemappe); aus der Shell ist das Netz gesperrt,
darum liest dieses Skript nur und vergleicht.

Nicht geprüft werden **Farben** (Lack, Polster, Folierung: Fahrzeuge sind im Zweifel individuell lackiert) und die
Ausstattung (Felder Ausführung, Beladung, Kabine, Sondersignal, Besonderheiten: einzeln bestellbar). Ohne Rechnung
geprüft wird, ob kW und PS zueinander passen.

  hersteller.py auszug   <vault> [--welt W] [--json out]              # alle Fahrzeuge mit ihren Angaben
  hersteller.py offen    <vault> [--welt W] [--max N] [--ohne-welt W2] [--json out]    # Rechercheliste: Modelle mit Angaben ohne Referenz; --ohne-welt lässt Modelle weg, die auch W2 hat
  hersteller.py eintragen <neu.json> [--referenz F]                   # recherchierte Werte prüfen und in die Referenz übernehmen
  hersteller.py pruefen  <vault> [--welt W] [--json out]              # Befunde und Umfang (für nacht.py)

Referenz (JSON): {"modelle": {"<Modell>|<Baujahr>": {"bezeichnung": …, "baujahr": …, "werte": {
    "<merkmal>": {"wert": 527, "quelle": "https://…", "abgerufen": "JJJJ-MM-TT"}          # Zahl, Normeinheit (s. EINHEIT)
    "<merkmal>": {"von": 5270, "bis": 5660, "quelle": …, "abgerufen": …}                 # Spanne (Varianten)
    "<merkmal>": {"wert": ["allrad", "4x4"], "quelle": …, "abgerufen": …}                 # erlaubte Werte (Text)
    "<merkmal>": {"nicht_pruefbar": "Aufbauhersteller nennt keine Maße"}                  # bewusst ohne Wert
  }}}}
Ein Modell ist fertig recherchiert, wenn jedes Merkmal, das ein Dokument nennt, einen Eintrag hat. Nennt ein Fahrzeug ein Merkmal
mehrmals (Systemleistung und Elektromotor), heißen die weiteren leistung_kw_2, leistung_kw_3 …; jedes braucht einen eigenen Eintrag.
"""
import argparse, datetime as dt, json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REFERENZ = os.path.join(os.path.dirname(HIER), 'herstellerangaben.json')

EINHEIT = {
    'leistung_kw': 'kW', 'leistung_ps': 'PS', 'leistung_kw_zusatz': 'kW', 'leistung_ps_zusatz': 'PS',
    'drehmoment_nm': 'Nm', 'hubraum_l': 'l', 'zylinder': 'Anzahl', 'gaenge': 'Anzahl', 'antrieb': 'Text',
    'laenge_mm': 'mm', 'breite_mm': 'mm', 'hoehe_mm': 'mm', 'radstand_mm': 'mm', 'bodenfreiheit_mm': 'mm',
    'innen_laenge_mm': 'mm', 'innen_breite_mm': 'mm', 'innen_hoehe_mm': 'mm',
    'leergewicht_kg': 'kg', 'zul_gesamtmasse_kg': 'kg', 'nutzlast_kg': 'kg', 'anhaengelast_kg': 'kg',
    'kofferraum_l': 'l', 'tank_l': 'l', 'verbrauch_l100km': 'l/100 km', 'verbrauch_kwh100km': 'kWh/100 km',
    'akku_kwh': 'kWh', 'reichweite_km': 'km', 'vmax_kmh': 'km/h',
}
TEXT_MERKMALE = {'antrieb'}

# Felder mit technischen Herstellerangaben; alles andere (Ausführung, Folierung, Beladung …) bleibt außen vor
FELD_JA = re.compile(r'antrieb|fahrgestell|motor|maße|masse|aufbau|getriebe|leistung|tank|daten|fahrwerk', re.I)
# Im Aufbau zählen nur Maße und Nutzlast (Stromerzeuger, Pumpen und Lichtmasten sind keine Fahrzeugdaten)
NUR_AUFBAU = {'innen_laenge_mm', 'innen_breite_mm', 'innen_hoehe_mm', 'laenge_mm', 'breite_mm', 'hoehe_mm', 'nutzlast_kg'}
FELD_NEIN = re.compile(r'ausführung|ausstattung|folierung|farbe|lack|polster|beladung|besonderheit|kabine|sondersignal|'
                       r'warn|stellplatz|führerschein|beschriftung|design|innenraum', re.I)
FARBE = re.compile(r'\b(?:RAL|weiß|weiss|schwarz|rot|blau|grün|gelb|orange|silber|grau|anthrazit|beige|braun|violett|'
                   r'lila|gold|bronze|türkis|creme|elfenbein|perlmutt|metallic|matt\w*|lackiert|lackierung|farbe)\w*', re.I)
ZAHLWORT = {'zwei': 2, 'drei': 3, 'vier': 4, 'fünf': 5, 'sechs': 6, 'sieben': 7, 'acht': 8, 'neun': 9, 'zehn': 10,
            'zwölf': 12, 'sechzehn': 16, 'zwanzig': 20}
N = r'(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)'      # 5.100 · 6,2 · 527
UNGEFAEHR = re.compile(r'(?:rund|ca\.|etwa|knapp|gut|um)\s*$', re.I)


def zahl(s):
    s = s.strip()
    if re.fullmatch(r'\d{1,3}(?:\.\d{3})+(?:,\d+)?', s):
        s = s.replace('.', '')
    return float(s.replace(',', '.'))


def lesen(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def modell_rein(m):
    m = re.sub(r'\s+', ' ', re.sub(r'[*_`]', '', m)).strip()
    m = re.split(r'\s+in\s+(?=[a-zäöü])|\s+in\s+Polizei', m)[0]
    return m.rstrip(' .:;,')


def schluessel(modell, baujahr):
    m = modell_rein(modell)
    j = re.search(r'(19|20)\d\d', str(baujahr or ''))
    return f'{m}|{j.group(0) if j else "?"}'


# ---------- Angaben aus einem Text
def angaben(text, zeile, zaehler=None, nur=None):
    """Merkmale aus einem Feldtext. Jede Angabe: merkmal, wert (Normeinheit) oder von/bis, ungefaehr, zeile, kontext.
    zaehler: gemeinsam für alle Felder eines Fahrzeugs (zweite Nennung → merkmal_2); nur: erlaubte Grundnamen."""
    t = re.sub(r'[*_]', '', text)
    out = []
    zaehler = {} if zaehler is None else zaehler

    def neu(merkmal, start, ende, **w):
        if nur and merkmal not in nur:
            return
        if merkmal in TEXT_MERKMALE and w.get('wert') in zaehler.get(('text', merkmal), set()):
            return
        zaehler.setdefault(('text', merkmal), set()).add(w.get('wert'))
        vor = t[max(0, start - 14):start]
        zaehler[merkmal] = zaehler.get(merkmal, 0) + 1
        name = merkmal if zaehler[merkmal] == 1 else f'{merkmal}_{zaehler[merkmal]}'
        out.append(dict(merkmal=name, zeile=zeile, ungefaehr=bool(UNGEFAEHR.search(vor)),
                        kontext=t[max(0, start - 40):min(len(t), ende + 25)].strip(), **w))

    def mm(v, einheit):
        return round(v * 1000) if einheit == 'm' else round(v)

    for m in re.finditer(N + r'\s*kW\b(?!h)(?:\s*\(\s*' + N + r'\s*PS\s*\))?', t):
        zusatz = re.search(r'zusatz|boost|overboost|kurzzeitig|spitze', t[max(0, m.start() - 30):m.start()], re.I)
        k = '_zusatz' if zusatz else ''
        neu('leistung_kw' + k, m.start(), m.end(), wert=zahl(m.group(1)))
        if m.group(2):
            neu('leistung_ps' + k, m.start(2), m.end(), wert=zahl(m.group(2)))
    for m in re.finditer(r'(?<!\()' + N + r'\s*PS\b(?!\s*\))', t):
        if not re.search(r'kW\s*\(\s*$', t[max(0, m.start() - 8):m.start()]):
            neu('leistung_ps', m.start(), m.end(), wert=zahl(m.group(1)))
    for m in re.finditer(N + r'\s*Nm\b', t):
        neu('drehmoment_nm', m.start(), m.end(), wert=zahl(m.group(1)))
    for m in re.finditer(N + r'\s*(?:cm³|ccm|cm3)', t):
        neu('hubraum_l', m.start(), m.end(), wert=round(zahl(m.group(1)) / 1000, 3))
    for m in re.finditer(r'(?<![\d,])(\d,\d)\s*-?\s*(?:l|Liter)\b(?=\s*-?\s*(?:[A-ZÄÖÜ]|V\d|Hubraum|Motor|Diesel|Benzin|\w*zylinder))', t):
        neu('hubraum_l', m.start(), m.end(), wert=zahl(m.group(1)), toleranz_abs=0.051)
    for m in re.finditer(r'(?<![\d,])(\d,\d)\s*(?=(?:TDI|TSI|TFSI|CDI|HDi|BlueHDi|dCi|D-4D|TD4|Multijet|MultiJet|EcoBlue|EcoBoost|JTD|i-DTEC)\b)', t):
        neu('hubraum_l', m.start(), m.end(), wert=zahl(m.group(1)), toleranz_abs=0.051)
    for m in re.finditer(r'\b[VW](6|8|10|12|16)\b|\b(Zwei|Drei|Vier|Fünf|Sechs|Acht|Zehn|Zwölf)zylinder', t, re.I):
        n = int(m.group(1)) if m.group(1) else ZAHLWORT[m.group(2).lower()]
        neu('zylinder', m.start(), m.end(), wert=n)
    for m in re.finditer(r'\b(\d{1,2}|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|zwölf|sechzehn)\s*-?\s*[Gg]ang', t, re.I):
        g = m.group(1).lower()
        neu('gaenge', m.start(), m.end(), wert=int(g) if g.isdigit() else ZAHLWORT[g])
    for m in re.finditer(r'Allrad\w*|\b[468]\s*[×x]\s*[24]\b(?:\s*-\s*\d)?|quattro|xDrive|4MATIC|4Motion|Hinterradantrieb|'
                         r'Heckantrieb|Frontantrieb|Vorderradantrieb', t):
        w = m.group(0).lower().replace('×', 'x').replace(' ', '')
        w = ('allrad' if w.startswith('allrad') or w in ('quattro', 'xdrive', '4matic', '4motion', '4x4') else
             'hinterrad' if w in ('hinterradantrieb', 'heckantrieb') else 'vorderrad' if w in ('frontantrieb', 'vorderradantrieb') else w)
        neu('antrieb', m.start(), m.end(), wert=w)
    for m in re.finditer(N + r'\s*[×x]\s*' + N + r'\s*[×x]\s*' + N + r'\s*(mm|m)\b', t):
        innen = 'innen_' if re.search(r'innen', t[max(0, m.start() - 25):m.start()], re.I) else ''
        for i, k in ((1, 'laenge_mm'), (2, 'breite_mm'), (3, 'hoehe_mm')):
            neu(innen + k, m.start(), m.end(), wert=mm(zahl(m.group(i)), m.group(4)))
    for m in re.finditer(N + r'(?:\s*bis\s*' + N + r')?\s*(mm|m)\s+(lang|breit|hoch)\b', t):
        k = {'lang': 'laenge_mm', 'breit': 'breite_mm', 'hoch': 'hoehe_mm'}[m.group(4)]
        if m.group(2):
            neu(k, m.start(), m.end(), von=mm(zahl(m.group(1)), m.group(3)), bis=mm(zahl(m.group(2)), m.group(3)))
        else:
            neu(k, m.start(), m.end(), wert=mm(zahl(m.group(1)), m.group(3)))
    for wort, k in (('Radstand', 'radstand_mm'), ('Bodenfreiheit', 'bodenfreiheit_mm')):
        for m in re.finditer(wort + r'\s*(?:von\s*)?(?:rund\s*|ca\.\s*)?' + N + r'\s*(mm|m)\b', t):
            neu(k, m.start(1), m.end(), wert=mm(zahl(m.group(1)), m.group(2)))
    for m in re.finditer(r'(Leergewicht|Leermasse|Betriebsgewicht|Eigengewicht|Leer)\s*(?:von\s*)?(?:rund\s*|ca\.\s*|etwa\s*)?' + N + r'\s*kg', t):
        neu('leergewicht_kg', m.start(2), m.end(), wert=zahl(m.group(2)))
    for m in re.finditer(r'zulässige[rs]?\s*Gesamt(?:masse|gewicht)\s*(?:von\s*)?(?:rund\s*)?' + N + r'\s*kg', t):
        neu('zul_gesamtmasse_kg', m.start(1), m.end(), wert=zahl(m.group(1)))
    for wort, k in (('Nutzlast', 'nutzlast_kg'), ('Anhängelast', 'anhaengelast_kg')):
        for m in re.finditer(wort + r'\w*\s*(?:von\s*|bis\s*)?(?:rund\s*)?' + N + r'\s*kg', t):
            neu(k, m.start(1), m.end(), wert=zahl(m.group(1)))
    for m in re.finditer(r'(Kofferraum|Laderaum|Gepäckraum)\w*\s*(?:von\s*)?(?:rund\s*)?' + N + r'\s*(?:l|Liter)\b', t):
        neu('kofferraum_l', m.start(2), m.end(), wert=zahl(m.group(2)))
    for m in re.finditer(r'(?<![Ww]asser)(?<![Ss]chaum)(?<![Ll]ösch)(Kraftstofftank|Dieseltank|Tank)\s*(?:mit\s*|von\s*|für\s*)?(?:rund\s*)?' + N + r'\s*(?:l|Liter)\b', t):
        neu('tank_l', m.start(2), m.end(), wert=zahl(m.group(2)))
    for m in re.finditer(N + r'\s*l/100\s*km', t):
        neu('verbrauch_l100km', m.start(), m.end(), wert=zahl(m.group(1)))
    for m in re.finditer(N + r'\s*kWh/100\s*km', t):
        neu('verbrauch_kwh100km', m.start(), m.end(), wert=zahl(m.group(1)))
    for m in re.finditer(N + r'\s*kWh\b(?!/)', t):
        neu('akku_kwh', m.start(), m.end(), wert=zahl(m.group(1)))
    for m in re.finditer(r'Reichweite\w*\s*(?:von\s*)?(?:bis\s*zu\s*|rund\s*)?' + N + r'\s*km\b(?!/)', t):
        neu('reichweite_km', m.start(1), m.end(), wert=zahl(m.group(1)))
    for m in re.finditer(r'(?:Höchstgeschwindigkeit|Spitze|vmax|V-max|vorwärts[^;.]*?bis|bis)\s*(?:von\s*)?' + N + r'\s*km/h', t, re.I):
        if not re.search(r'rückwärts', t[max(0, m.start() - 12):m.start()], re.I):
            neu('vmax_kmh', m.start(1), m.end(), wert=zahl(m.group(1)))
    return out


# ---------- Fahrzeuge aus einem Dokument
KOPF = re.compile(r'^(#{3,4})\s+(.+?)\s*$')
FELD = re.compile(r'^\s*(?:-\s*)?\*\*([^*]{2,60}?)[.:]\*\*\s*(.*)$|^\s*-\s*\*\*([^*]{2,60}?):\*\*\s*(.*)$')
MARKE = re.compile(r'\b(Mercedes-Benz|MAN|Iveco|Scania|Volvo|DAF|Renault|Ford|VW|Volkswagen|Fendt|Dodge|BMW|Audi|Toyota|'
                   r'Land Rover|Range Rover|Dethleffs|Triumph|Chevrolet|Corvette|Fiat|Citroën|Peugeot|Škoda|Skoda|Nissan|Porsche|'
                   r'Mazda|Kia|Hyundai|Opel|Tesla|Jeep|Mitsubishi|Subaru|Suzuki|Honda|Yamaha|Kawasaki|Ducati|Harley-Davidson|'
                   r'KTM|John Deere|Claas|Deutz|Steyr|Case|New Holland|Massey Ferguson|Kubota|Valtra|Unimog|Kässbohrer|'
                   r'PistenBully|Prinoth|Kärcher|Hako|Aebi|Holder|Multicar|Isuzu|Mini|Smart|Cupra|Seat|Alfa Romeo|Lancia|'
                   r'Jaguar|Bentley|Aston Martin|Ferrari|Lamborghini|McLaren|Lotus|Polestar|Volvo|Hymer|Knaus|Westfalia|'
                   r'Pössl|Vespa|Piaggio|Airstream|Ape|Rosenbauer|Magirus|Schmitz|Ziegler|Lentner|WAS|Tigis|TIGIS|'
                   r'Wietmarscher|BAS|Binz|Ambulanz Mobile|GSF|System Strobel|Bergmann|Airbus|Eurocopter|Bell|'
                   r'Atego|Arocs|Actros|Sprinter|Vito|Crafter|Transit|Ranger|Amarok|Hilux|Defender|Wrangler)\b')


def modell_aus(kopfteile, felder):
    """Modell: aus dem Feld Fahrgestell/Motor, wenn es mit einer Marke beginnt, sonst aus dem Kopf (2. Teil)."""
    for k, v, _ in felder:
        if re.search(r'fahrgestell|basis|grundfahrzeug', k, re.I):
            erst = re.split(r',|;|\s+mit\s+|\s+und\s+|\.\s', re.sub(r'[*_]', '', v))[0].strip()
            if MARKE.search(erst[:40]):
                return erst
    for teil in kopfteile[1:3]:
        if MARKE.search(teil):
            return teil
    return None


def tabellen(zeilen, dok):
    """Tabellen mit Spalte Fahrgestell oder Modell: je Zeile ein Fahrzeug (Kennung, Modell, Maße, zul. Gesamtmasse)."""
    out, kopf = [], None
    for i, z in enumerate(zeilen, 1):
        if not z.startswith('|'):
            kopf = None
            continue
        c = [x.strip() for x in z.strip().strip('|').split('|')]
        if re.match(r'^:?-', c[0] if c else ''):
            continue
        low = [re.sub(r'[*_]', '', x).lower() for x in c]
        if kopf is None:
            if any(x in ('fahrgestell', 'modell', 'fahrzeug') for x in low):
                kopf = low
            continue
        row = dict(zip(kopf, c))
        modell = row.get('fahrgestell') or row.get('modell')
        if not modell or modell in ('—', '-', '–') or not MARKE.search(modell):
            continue
        modell = re.split(r',', re.sub(r'[*_]', '', modell))[0].strip()
        bj = row.get('baujahr', '')
        texte = []
        for k, v in row.items():
            if 'l × b × h' in k or k in ('maße',):
                texte.append(v.replace('—', '').strip())
            elif 'gesamtmasse' in k and v and v not in ('—', '-'):
                texte.append(f'zulässige Gesamtmasse {v}')
            elif k in ('leistung', 'antrieb', 'motor'):
                texte.append(v)
        a, zz = [], {}
        for t in texte:
            a += angaben(t, i, zz)
        kennung = re.sub(r'[*_]', '', row.get('kennung') or row.get('funkrufname') or row.get('wehr') or c[0])
        if a:
            out.append({'dokument': dok, 'fahrzeug': kennung, 'modell': modell, 'baujahr': bj, 'zeile': i,
                        'schluessel': schluessel(modell, bj), 'angaben': a, 'quelle': 'Tabelle'})
    return out


def fahrzeuge(pfad):
    dok = os.path.basename(pfad)[:-3]
    zeilen = lesen(pfad).splitlines()
    out, akt = [], None

    def ab():
        if akt and akt['felder']:
            modell = modell_aus(akt['teile'], akt['felder'])
            a, z = [], {}
            for k, v, i in akt['felder']:
                if FELD_JA.search(k) and not FELD_NEIN.search(k):
                    a += angaben(v, i, z, NUR_AUFBAU if re.search(r'aufbau', k, re.I) else None)
            if modell and a:
                bj = next((t for t in akt['teile'] if re.search(r'(19|20)\d\d', t)), '')
                out.append({'dokument': dok, 'fahrzeug': akt['teile'][0], 'modell': modell, 'baujahr': bj,
                            'zeile': akt['zeile'], 'schluessel': schluessel(modell, bj), 'angaben': a, 'quelle': 'Abschnitt'})

    for i, z in enumerate(zeilen, 1):
        k = KOPF.match(z)
        if k or z.startswith('## '):
            ab()
            akt = None
            if k and ' · ' in k.group(2):
                akt = {'teile': [re.sub(r'[*_]', '', x).strip() for x in k.group(2).split(' · ')], 'zeile': i, 'felder': []}
            continue
        if akt:
            f = FELD.match(z)
            if f:
                akt['felder'].append(((f.group(1) or f.group(3)).strip(), f.group(2) or f.group(4) or '', i))
    ab()
    # Tabellenzeilen gehören zum Abschnitt desselben Fahrzeugs (gleiche Kennung, sonst gleiches Baujahr und gleiche
    # ersten zwei Wörter des Modells): eine Referenz je Modell, nicht zwei Schreibweisen
    def woerter(m):
        return re.sub(r'^vw\b', 'volkswagen', modell_rein(m).lower()).split()[:2]
    for t in tabellen(zeilen, dok):
        s = next((x for x in out if x['fahrzeug'] == t['fahrzeug']), None) or next(
            (x for x in out if x['schluessel'].split('|')[1] == t['schluessel'].split('|')[1]
             and woerter(x['modell']) == woerter(t['modell'])), None)
        if s:
            t.update(modell=s['modell'], schluessel=s['schluessel'], baujahr=s['baujahr'])
        out.append(t)
    return out


def alle(vault, welt):
    b = os.path.join(vault, '10 Welten', welt, 'Bände')
    if not os.path.isdir(b):
        return []
    out = []
    for f in sorted(os.listdir(b)):
        if f.startswith('Fuhrparkdokument') and f.endswith('.md'):
            out += fahrzeuge(os.path.join(b, f))
    return out


# ---------- Referenz
def referenz_laden(p):
    if not os.path.exists(p):
        return {'modelle': {}}
    with open(p, encoding='utf-8') as f:
        d = json.load(f)
    d.setdefault('modelle', {})
    return d


def grundname(m):
    return re.sub(r'_\d+$', '', m)


def ref_wert(ref, schl, merkmal):
    return ((ref['modelle'].get(schl) or {}).get('werte', {})).get(merkmal)


def passt(a, r):
    """True, wenn die Angabe zum Referenzwert passt; None, wenn nicht vergleichbar."""
    if 'nicht_pruefbar' in r:
        return None
    if a['merkmal'].split('_')[0] == 'antrieb' or grundname(a['merkmal']) in TEXT_MERKMALE:
        erlaubt = r.get('wert')
        erlaubt = [erlaubt] if not isinstance(erlaubt, list) else erlaubt
        return str(a['wert']).lower() in [str(x).lower().replace('×', 'x').replace(' ', '') for x in erlaubt]
    tol = 0.03 if a.get('ungefaehr') else 0.01
    absol = a.get('toleranz_abs', 0.5)
    lo, hi = (r['von'], r['bis']) if 'von' in r else (r.get('wert'), r.get('wert'))
    if lo is None or isinstance(lo, (str, list)):
        return None
    lo, hi = lo - max(abs(lo) * tol, absol), hi + max(abs(hi) * tol, absol)
    werte = [a['von'], a['bis']] if 'von' in a else [a['wert']]
    return all(lo <= w <= hi for w in werte)


def zeige(x):
    if 'von' in x:
        return f"{fmt(x['von'])} bis {fmt(x['bis'])}"
    w = x.get('wert')
    return ' / '.join(map(str, w)) if isinstance(w, list) else fmt(w)


def fmt(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return f'{v:,}'.replace(',', '.') if isinstance(v, int) and v >= 10000 else str(v).replace('.', ',') if isinstance(v, float) else str(v)


def pruefen(vault, welt, ref):
    befunde, geprueft, ohne = [], 0, 0
    gesehen = set()
    for fz in alle(vault, welt):
        # kW und PS derselben Angabe: 1 PS = 0,73549875 kW (ohne Referenz prüfbar)
        kw = {a['merkmal'].replace('leistung_kw', ''): a for a in fz['angaben'] if a['merkmal'].startswith('leistung_kw')}
        for a in fz['angaben']:
            if a['merkmal'].startswith('leistung_ps'):
                k = kw.get(a['merkmal'].replace('leistung_ps', ''))
                if k and 'wert' in k and k['zeile'] == a['zeile'] and abs(a['wert'] * 0.73549875 - k['wert']) > max(1.0, k['wert'] * 0.01):
                    befunde.append({'art': 'hersteller_kw_ps', 'dokument': fz['dokument'], 'fahrzeug': fz['fahrzeug'],
                                    'zeile': a['zeile'], 'modell': fz['modell'],
                                    'befund': f"{fmt(k['wert'])} kW sind {round(k['wert'] / 0.73549875)} PS, genannt {fmt(a['wert'])} PS"})
        for a in fz['angaben']:
            r = ref_wert(ref, fz['schluessel'], a['merkmal'])
            if not r:
                ohne += 1
                continue
            ok = passt(a, r)
            if ok is None:
                continue
            geprueft += 1
            if ok:
                continue
            doppelt = (fz['schluessel'], a['merkmal'], json.dumps(a.get('wert', [a.get('von'), a.get('bis')])))
            if doppelt in gesehen:
                continue
            gesehen.add(doppelt)
            befunde.append({'art': 'hersteller_abweichung', 'dokument': fz['dokument'], 'fahrzeug': fz['fahrzeug'],
                            'zeile': a['zeile'], 'modell': fz['schluessel'].replace('|', ', Baujahr '),
                            'merkmal': f"{grundname(a['merkmal'])} ({EINHEIT.get(grundname(a['merkmal']), '')})",
                            'angabe': zeige(a), 'hersteller': zeige(r), 'quelle': r.get('quelle', ''),
                            'abgerufen': r.get('abgerufen', '')})
    return {'befunde': befunde, 'geprueft': {'hersteller_abweichung': geprueft, 'hersteller_ohne_referenz': ohne}}


def offen(vault, welt, ref, maximal, ohne_welt=None):
    """Rechercheliste: je Modell (Schlüssel) die Merkmale ohne Referenzeintrag, mit den Angaben aus den Dokumenten."""
    modelle = {}
    fremd = {fz['schluessel'] for fz in alle(vault, ohne_welt)} if ohne_welt else set()
    for fz in alle(vault, welt):
        if fz['schluessel'] in fremd:
            continue
        for a in fz['angaben']:
            if ref_wert(ref, fz['schluessel'], a['merkmal']):
                continue
            m = modelle.setdefault(fz['schluessel'], {'schluessel': fz['schluessel'], 'modell': fz['modell'],
                                                       'baujahr': fz['schluessel'].split('|')[1], 'merkmale': {}, 'fundstellen': []})
            fs = f"{fz['dokument']} Z. {fz['zeile']} ({fz['fahrzeug']})"
            if fs not in m['fundstellen']:
                m['fundstellen'].append(fs)
            g = a['merkmal']
            m['merkmale'].setdefault(g, {'einheit': EINHEIT.get(grundname(g), ''), 'angaben': []})
            m['merkmale'][g]['angaben'].append(f"{zeige(a)} – „{a['kontext']}“")
    liste = list(modelle.values())
    return {'offen_gesamt': len(liste), 'modelle': liste[:maximal] if maximal else liste}


def eintragen(neu_pfad, ref_pfad):
    """Recherchierte Werte prüfen und übernehmen. Jeder Wert braucht eine https-Quelle und ein Abrufdatum."""
    ref = referenz_laden(ref_pfad)
    with open(neu_pfad, encoding='utf-8') as f:
        neu = json.load(f)
    fehler, n = [], 0
    for schl, e in (neu.get('modelle') or neu).items():
        if '|' not in schl:
            fehler.append(f'{schl}: Schlüssel muss „Modell|Baujahr“ sein')
            continue
        ziel = ref['modelle'].setdefault(schl, {'bezeichnung': e.get('bezeichnung', schl.split('|')[0]),
                                                 'baujahr': schl.split('|')[1], 'werte': {}})
        for k in ('bezeichnung', 'hinweis'):
            if e.get(k):
                ziel[k] = e[k]
        for merkmal, w in (e.get('werte') or {}).items():
            g = grundname(merkmal)
            if g not in EINHEIT:
                fehler.append(f'{schl} {merkmal}: unbekanntes Merkmal')
                continue
            if 'nicht_pruefbar' in w:
                if not str(w['nicht_pruefbar']).strip():
                    fehler.append(f'{schl} {merkmal}: nicht_pruefbar braucht einen Grund')
                    continue
            else:
                if not str(w.get('quelle', '')).startswith('https://'):
                    fehler.append(f'{schl} {merkmal}: Quelle (https-Adresse) fehlt')
                    continue
                if not re.fullmatch(r'\d{4}-\d\d-\d\d', str(w.get('abgerufen', ''))):
                    fehler.append(f'{schl} {merkmal}: Abrufdatum JJJJ-MM-TT fehlt')
                    continue
                if 'wert' not in w and not ('von' in w and 'bis' in w):
                    fehler.append(f'{schl} {merkmal}: wert oder von/bis fehlt')
                    continue
                if g not in TEXT_MERKMALE and not all(isinstance(w.get(x), (int, float)) for x in (('von', 'bis') if 'von' in w else ('wert',))):
                    fehler.append(f'{schl} {merkmal}: Zahl in {EINHEIT[g]} erwartet')
                    continue
            ziel['werte'][merkmal] = w
            n += 1
    ref['modelle'] = dict(sorted(ref['modelle'].items()))
    ref['stand'] = dt.date.today().isoformat()
    with open(ref_pfad, 'w', encoding='utf-8') as f:
        json.dump(ref, f, ensure_ascii=False, indent=1)
        f.write('\n')
    return {'uebernommen': n, 'fehler': fehler}


def ausgabe(d, pfad):
    js = json.dumps(d, ensure_ascii=False, indent=1)
    if pfad:
        with open(pfad, 'w', encoding='utf-8') as f:
            f.write(js)
    else:
        print(js)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('befehl', choices=['auszug', 'offen', 'eintragen', 'pruefen'])
    ap.add_argument('pfad', help='Vault (auszug, offen, pruefen) oder JSON mit neuen Werten (eintragen)')
    ap.add_argument('--welt', default='Firbrook')
    ap.add_argument('--referenz', default=REFERENZ)
    ap.add_argument('--max', type=int, default=0)
    ap.add_argument('--ohne-welt')
    ap.add_argument('--json')
    a = ap.parse_args()
    if a.befehl == 'eintragen':
        r = eintragen(a.pfad, a.referenz)
        ausgabe(r, a.json)
        sys.exit(1 if r['fehler'] else 0)
    ref = referenz_laden(a.referenz)
    if a.befehl == 'auszug':
        ausgabe(alle(a.pfad, a.welt), a.json)
    elif a.befehl == 'offen':
        ausgabe(offen(a.pfad, a.welt, ref, a.max, a.ohne_welt), a.json)
    else:
        ausgabe(pruefen(a.pfad, a.welt, ref), a.json)


if __name__ == '__main__':
    main()
