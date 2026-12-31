#!/usr/bin/env python3
"""Nachtprüfung: prüft den ganzen Kanon einer Welt mechanisch und schreibt den Bericht in 00 Inbox.

Jede Welt hat ihre eigene Prüfung mit eigenem Bericht und eigenem Stand (Simon, 26.12.2026). Ein Lauf sieht nur seine Welt;
ohne --welt ist es Firbrook. Berichtsname: „Nachtprüfung <Welt> <Datum>.md“.

  nacht.py lauf <vault> [--welt <Name>] [--datum JJJJ-MM-TT] [--werkzeuge <ordner>]
  nacht.py aenderungen <vault> [--welt <Name>]   # seit der letzten Nacht geänderte Kanondokumente (für Claudes Lesung)
  nacht.py inhalt <vault> <bericht.md> <befunde.md>   # Claudes inhaltliche Befunde in den Bericht einsetzen
  nacht.py abschluss <vault> [--welt <Name>]     # Stand (Commit, Fingerabdrücke) für die nächste Nacht festhalten

Werkzeuge (Kopien aus den Plugins, im Repo unter .github/nachtpruefung/werkzeuge/):
  konsistenz.py, verlinkung.py (Weltenpflege) · namen.py (Namenswerk; nur für Welten ohne eigene Namensdatenbank) · fuhrpark/ (Fuhrparkprüfung) · kanon.py (Kanonstatus)
  form.py (Tabellen, Codeblöcke, Abschnittsnummern, Kennungen) · abgleich.py (Stichwortnotiz gegen Quelle, Wohnort gegen Hausbuch)
  hersteller.py (Fahrzeugdaten der Fuhrparkdokumente gegen die recherchierte Referenz herstellerangaben.json; Farben nicht)
Eigene Prüfungen: Summen im Zahlenregister, doppelte Termine im Terminregister, doppelte Personen im ID-Register,
wörtlich doppelte Sätze in verschiedenen Bänden.
Aus der technischen Prüfung von ChatGPT übernommen (ersetzt sie, 23.12.2026): JSON-/Python-Dateien unter Werkzeuge lesbar,
Personen-IDs eindeutig, Alter im Vollprofil gegen Geburtsdatum und Weltjahr, „Sa/So“-Daten sind Wochenenden, Massen im
Fuhrpark (Leergewicht + Nutzlast nicht über der zulässigen Gesamtmasse). Wikilinks prüft verlinkung.py.
Liest das Ausnahmenregister jeder Welt mit: Befunde, deren Kennzeichen (Funkrufname, Nummer, Name, Alias, typ,
Satzanfang) oder Prüfungstitel dort in der Spalte Element steht – bei passendem Band in der Dokumentspalte –, gelten als
gedeckt; sie stehen im Bericht in einem eigenen Abschnitt und zählen nicht als offen.
Neue Befunde und Claudes Befunde stehen als Kästchen „- [ ]“ im Bericht. berichte.py löscht abgearbeitete Berichte und
fasst liegen gebliebene zusammen. Skriptbefunde früherer Berichte, die nicht mehr auftreten, hakt „lauf“ selbst ab.
Liest den Vault; schreibt nur den Bericht und den Stand der Welt (.github/nachtpruefung/stand.json für Firbrook,
sonst stand_<Welt>.json).
"""
import argparse, collections, contextlib, datetime as dt, fnmatch, hashlib, json, os, re, shutil, subprocess, sys, tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import berichte as ablage  # noqa: E402  löschen und zusammenfassen
STANDARD = 'Firbrook'
MARKE = '<!-- INHALT -->'

TITEL = {
    'alter_widerspruch': ('Widerspruch', 'Person mit verschiedenen Altersangaben'),
    'alter_geburtsjahr': ('Widerspruch', 'Alter passt nicht zum Geburtsjahr'),
    'geburtsjahr_widerspruch': ('Widerspruch', 'verschiedene Geburtsjahre'),
    'lebensdaten_widerspruch': ('Widerspruch', 'verschiedene Lebens- oder Amtszeiten'),
    'zeitspanne_verkehrt': ('Fehler', 'Zeitspanne endet vor ihrem Anfang'),
    'nummer_doppelt': ('Dopplung', 'Nummer bei mehreren Notizen'),
    'namensvarianten': ('Dopplung', 'Notizen, die sich nur in der Schreibweise unterscheiden'),
    'alias_mehrfach': ('Dopplung', 'Alias in mehreren Notizen'),
    'typ_unbekannt': ('Hinweis', 'seltener typ-Wert'),
    'links_ohne_ziel': ('Fehler', 'Link ohne Ziel'),
    'abschnitt_fehlt': ('Fehler', 'Link auf fehlenden Abschnitt'),
    'mehrdeutige_namen': ('Dopplung', 'gleicher Dateiname in mehreren Ordnern'),
    'alias_kollisionen': ('Dopplung', 'Alias zugleich Name oder Alias einer anderen Notiz'),
    'zaehler_abweichend': ('Fehler', 'Zähler im Namensregister weicht ab'),
    'namensregister_veraltet': ('Fehler', 'Namensregister nicht auf dem Stand der Namensdatenbank'),
    'datenbank_namen': ('Hinweis', 'Datenbankprüfung: Namen'),
    'datenbank_adressen': ('Hinweis', 'Datenbankprüfung: Adresse nicht auf der Karte'),
    'datenbank_karten': ('Hinweis', 'Datenbankprüfung: Ort in Lawinenstrich oder Kernzone'),
    'datenbank_plaene': ('Hinweis', 'Datenbankprüfung: Plan und Buch weichen ab'),
    'ohne_registereintrag': ('Fehler', 'vergebener Name ohne Registereintrag'),
    'gesperrt_oder_drueber': ('Fehler', 'Name über der Obergrenze'),
    'voller_name_doppelt': ('Dopplung', 'voller Name doppelt vergeben'),
    'fuhrpark': ('Fehler', 'Fuhrparkdokument'),
    'kanonstatus': ('Widerspruch', 'Eigenschaft dokumentart widerspricht der Einstufung'),
    'zahlenregister_summe': ('Fehler', 'Summe im Zahlenregister stimmt nicht'),
    'termin_doppelt': ('Dopplung', 'Termin mehrfach im Terminregister'),
    'person_doppelt': ('Dopplung', 'Person mehrfach im ID-Register'),
    'tabelle_zeile_abweichend': ('Fehler', 'Tabellenzeile mit falscher Spaltenzahl'),
    'zaun_offen': ('Fehler', 'Codeblock nicht geschlossen'),
    'abschnitt_nummer_doppelt': ('Fehler', 'Abschnittsnummer doppelt'),
    'kennung_unbekannt': ('Fehler', 'Kennung fehlt im Gebäudeführer'),
    'bauwerk_abschnitt_fehlt': ('Fehler', 'Fundstelle im Bauwerksbuch fehlt'),
    'quelle_fehlt': ('Fehler', 'Stichwortnotiz ohne Quelle'),
    'quelle_unbekannt': ('Fehler', 'Quelle der Stichwortnotiz gibt es nicht'),
    'zahl_nicht_belegt': ('Fehler', 'Zahl der Stichwortnotiz steht in keiner Quelle'),
    'wohnsitz_nicht_im_haus': ('Widerspruch', 'Wohnort und Hausbuch passen nicht zusammen'),
    'satz_doppelt': ('Dopplung', 'derselbe Satz in mehreren Bänden'),
    'weltdatenbank': ('Hinweis', 'Weltdatenbank: doppelt angelegt oder abweichende Zahl'),
    'datenbank_fehler': ('Fehler', 'Datenbankprüfung: Links und Werkzeuge'),
    'datenbank_verknuepfung': ('Hinweis', 'Datenbankprüfung: fehlende Verknüpfung'),
    'datenbank_vollstaendig': ('Hinweis', 'Datenbankprüfung: unvollständiger Eintrag'),
    'datenbank_geschichte': ('Hinweis', 'Datenbankprüfung: Ergänzung aus der Geschichte'),
    'werkzeugtest': ('Hinweis', 'Werkzeugtests: Ergebnis weicht vom erwarteten ab'),
    'einsatzkleidung': ('Fehler', 'Einsatzkleidung passt nicht zur Funktion (Geschichten)'),
    # aus der technischen Prüfung von ChatGPT übernommen (23.12.2026)
    'syntax': ('Fehler', 'JSON- oder Python-Datei lässt sich nicht lesen'),
    'person_id_doppelt': ('Dopplung', 'Personen-ID mehrfach vergeben'),
    'vollprofil_alter': ('Widerspruch', 'Alter im Vollprofil passt nicht zum Geburtsdatum'),
    'wochenende_datum': ('Fehler', 'Sa/So-Datum ist kein Wochenende'),
    'masse_bilanz': ('Fehler', 'Massen im Fuhrpark gehen nicht auf'),
    # Herstellerangaben (hersteller.py, Simon 27.12.2026): Werte gegen herstellerangaben.json, Farben ausgenommen
    'hersteller_abweichung': ('Fehler', 'Fuhrpark: Angabe weicht von der Herstellerangabe ab'),
    'hersteller_kw_ps': ('Fehler', 'Fuhrpark: kW und PS passen nicht zusammen'),
    'hersteller_ohne_referenz': ('Hinweis', 'Fuhrpark: Angabe noch ohne recherchierte Herstellerangabe'),
}
ORDNUNG = ('Widerspruch', 'Fehler', 'Dopplung', 'Hinweis')


def fp(*teile):
    return hashlib.sha1(json.dumps(teile, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def kurz(x):
    if isinstance(x, dict):
        return ' · '.join(f"{k}: {kurz(v)}" for k, v in x.items() if v not in (None, '', []))
    if isinstance(x, list):
        return ', '.join(kurz(v) for v in x[:6]) + (' …' if len(x) > 6 else '')
    s = str(x)
    s = re.sub(r'10 Welten/[^/]+/(?:Stichworte/[^/]+/(?:[^/]+/)?|Bände/)?', '', s)
    return s[:-3] if s.endswith('.md') else s


def lauf_json(cmd):
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
        out = f.name
    r = subprocess.run([sys.executable, '-I', *cmd, '--json', out], capture_output=True, text=True)
    try:
        return json.load(open(out, encoding='utf-8')), None
    except Exception:
        return None, (r.stderr or r.stdout)[-300:]
    finally:
        os.unlink(out)


def welten(vault):
    wd = os.path.join(vault, '10 Welten')
    return sorted(d for d in os.listdir(wd) if os.path.isdir(os.path.join(wd, d)) and not d.startswith('.'))


def stand_pfad(welt):
    return os.path.join('.github', 'nachtpruefung', 'stand.json' if welt == STANDARD else f'stand_{welt}.json')


def nur_diese_welt(welt, eintrag):
    """Doppelte Namen zählen nur, wenn mindestens zwei der Notizen in dieser Welt liegen; None, wenn nicht."""
    n = eintrag.get('notizen') if isinstance(eintrag, dict) else None
    if not isinstance(n, list) or not all(isinstance(x, str) for x in n):
        return eintrag
    eigene = [x for x in n if not x.startswith('10 Welten/') or x.startswith(f'10 Welten/{welt}/')]
    return dict(eintrag, notizen=eigene) if len(eigene) > 1 else None


def lesen(p):
    return open(p, encoding='utf-8', errors='replace').read()


# ---------- eigene Prüfungen
def zahl(s):
    s = re.sub(r'\*|rund|ca\.|etwa|~', '', s).strip()
    m = re.match(r'^([\d.]+(?:,\d+)?)', s)
    if not m:
        return None
    return float(m.group(1).replace('.', '').replace(',', '.'))


def zahlenregister(baende):
    out = []
    p = os.path.join(baende, 'Zahlenregister.md')
    if not os.path.exists(p):
        return out
    for z in lesen(p).splitlines():
        if not z.startswith('|'):
            continue
        c = [x.strip() for x in z.strip('|').split('|')]
        if len(c) < 2:
            continue
        m = re.search(r'\(([^()]*\+[^()]*)\)', c[0])
        if not m:
            continue
        teile = re.findall(r'(?:^|\+)\s*[^+]*?([\d.]+(?:,\d+)?)\s*(?=\+|$)', m.group(1))
        wert = zahl(c[1])
        if not teile or wert is None:
            continue
        summe = sum(float(t.replace('.', '').replace(',', '.')) for t in teile)
        if abs(summe - wert) > 0.01:
            out.append({'zeile': re.sub(r'\*', '', c[0])[:120], 'steht': c[1], 'summe': round(summe, 2)})
    return out


def terminregister(baende):
    p = os.path.join(baende, 'Terminregister.md')
    if not os.path.exists(p):
        return []
    t = lesen(p).split('## 6 · Neu gesammelt')[0]
    zaehl = collections.defaultdict(list)
    abschnitt = ''
    for z in t.splitlines():
        if z.startswith('#'):
            abschnitt = z.strip('# ').strip()
        if z.startswith('|') and not re.match(r'^\|\s*-', z):
            c = [x.strip() for x in z.strip('|').split('|')]
            if c and c[0].lower() not in ('termin', 'element'):
                key = re.sub(r'\*\(.*?\)\*|\W+', ' ', c[0].lower()).strip()
                zaehl[key].append(f'{c[0]} ({abschnitt})')
    return [{'termin': v[0], 'stellen': v} for v in zaehl.values() if len(v) > 1]


def personenregister(wp):
    for p in (os.path.join(wp, 'Werkzeuge', 'personen_ids.json'), os.path.join(wp, 'personen_ids.json')):
        if os.path.exists(p):
            d = json.load(open(p, encoding='utf-8'))
            g = collections.defaultdict(list)
            for r in d.get('personen', []):
                if r.get('status', 'aktiv') == 'aktiv' and r.get('geburtsjahr'):
                    g[(r['name'], r['geburtsjahr'])].append(r['id'])
            return [{'name': n, 'geburtsjahr': j, 'ids': ids} for (n, j), ids in g.items() if len(ids) > 1]
    return []


def saetze_doppelt(baende):
    sitz = collections.defaultdict(set)
    for f in sorted(os.listdir(baende)):
        if not f.endswith('.md') or f.startswith(('Vorbildband', 'Terminregister', 'Zahlenregister', 'Namensregister', 'Ortsnamenregister')):
            continue
        for s in re.split(r'(?<=[.!?])\s+', re.sub(r'\s+', ' ', re.sub(r'^\|.*$|^#.*$', '', lesen(os.path.join(baende, f)), flags=re.M))):
            s = re.sub(r'\*|\[\[|\]\]', '', s).strip()
            if len(s.split()) >= 18:
                sitz[s].add(f[:-3])
    return [{'satz': s[:140] + '…', 'baende': sorted(b)} for s, b in sitz.items() if len(b) > 1]


# ---------- aus der technischen Prüfung von ChatGPT übernommen (23.12.2026)
def syntax(wp):
    """JSON- und Python-Dateien unter Werkzeuge der Welt müssen sich lesen lassen."""
    import ast
    out, wz = [], os.path.join(wp, 'Werkzeuge')
    for root, dirs, files in os.walk(wz):
        dirs[:] = [d for d in dirs if d not in ('Backup', '__pycache__') and not d.startswith('.')]
        for f in sorted(files):
            if not f.endswith(('.json', '.py')):
                continue
            p = os.path.join(root, f)
            try:
                t = open(p, encoding='utf-8').read()
                json.loads(t) if f.endswith('.json') else ast.parse(t)
            except Exception as e:
                out.append({'datei': os.path.relpath(p, wp), 'fehler': str(e)[:160]})
    return out


def person_ids(wp):
    """Jede ID im Personenregister nur einmal."""
    p = os.path.join(wp, 'Werkzeuge', 'personen_ids.json')
    if not os.path.exists(p):
        return []
    c = collections.Counter(r.get('id') for r in json.load(open(p, encoding='utf-8')).get('personen', []))
    return [{'nummer': k, 'eintraege': n} for k, n in c.items() if k and n > 1]


def weltjahr(baende):
    p = os.path.join(baende, 'Rahmenfestlegung.md')
    m = re.search(r'Weltjahr\D{0,15}(\d{4})', lesen(p)) if os.path.exists(p) else None
    return int(m.group(1)) if m else None


def vollprofil_alter(baende):
    """Zeile Geburtsdatum der Vollprofile: Alter gegen Weltjahr (Geburtstag im Jahr noch nicht gehabt: ein Jahr weniger)."""
    jahr, out = weltjahr(baende), []
    if not jahr:
        return out
    for f in sorted(os.listdir(baende)):
        if not (f.startswith('Vollprofil_') and f.endswith('.md')):
            continue
        for i, z in enumerate(lesen(os.path.join(baende, f)).splitlines(), 1):
            if 'Geburtsdatum' not in z:
                continue
            m = re.search(r'(\d{4})\s*(?:·\s*(\d{1,3})\s*Jahr|\(\s*(\d{1,3})\s*\))', z)   # „1999 · 27 Jahre“ oder „1998 (28)“
            if m:
                b, a = int(m.group(1)), int(m.group(2) or m.group(3))
                if a not in (jahr - b, jahr - b - 1):
                    out.append({'dokument': f[:-3], 'zeile': i, 'geburtsjahr': b, 'alter': a, 'weltjahr': jahr})
            break
    return out


SASO = re.compile(r'Sa/So\s+(\d{1,2})\.(?:(\d{1,2})\.)?/(\d{1,2})\.(\d{1,2})\.(\d{4})')


def wochenenden(wp):
    """„Sa/So 25./26.09.2027“ (auch über den Monatswechsel, „Sa/So 30.09./01.10.2028“): Samstag und Sonntag danach."""
    out = []
    for ordner in ('Bände', 'Erzählgrundlagen'):
        d = os.path.join(wp, ordner)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.endswith('.md') or f.startswith('Vorbildband'):
                continue
            for i, z in enumerate(lesen(os.path.join(d, f)).splitlines(), 1):
                for m in SASO.finditer(z):
                    t1, m1, t2, m2, j = m.groups()
                    try:
                        a = dt.date(int(j) - (1 if m1 and int(m1) > int(m2) else 0), int(m1 or m2), int(t1))
                        ok = a.weekday() == 5 and dt.date(int(j), int(m2), int(t2)) - a == dt.timedelta(days=1)
                    except ValueError:
                        ok = False
                    if not ok:
                        out.append({'dokument': f[:-3], 'zeile': i, 'termin': m.group(0)})
    return out


def kg(s):
    return int(re.sub(r'\D', '', s))


def massen(baende):
    """Fuhrpark: Leergewicht über der zulässigen Gesamtmasse, oder Leergewicht + Nutzlast darüber.
    Weniger ist erlaubt (die Nutzlast kann unabhängig begrenzt sein); bei „bis“ zählt der obere Wert."""
    out = []
    for f in sorted(os.listdir(baende)):
        if not (f.startswith('Fuhrparkdokument') and f.endswith('.md')):
            continue
        for i, z in enumerate(lesen(os.path.join(baende, f)).splitlines(), 1):
            for teil in (z.split('|') if z.startswith('|') else [z]):
                t = teil.replace('*', '')
                g = re.search(r'zulässige Gesamtmasse\s*(?:rund\s*)?([\d.]{3,})\s*kg', t)
                if not g:
                    continue
                l = re.search(r'Leergewicht[^,;.]*?([\d.]{3,})\s*kg|([\d.]{3,})\s*kg leer', t)
                n = re.search(r'Nutzlast\s*(?:rund\s*)?([\d.]{3,})\s*kg|([\d.]{3,})\s*kg Nutzlast', t)
                leer = kg(l.group(1) or l.group(2)) if l else None
                last = kg(n.group(1) or n.group(2)) if n else 0
                gm = kg(g.group(1))
                if leer and leer + last > gm:
                    out.append({'dokument': f[:-3], 'zeile': i, 'fahrzeug': t.strip()[:60],
                                'befund': f'{leer} kg leer' + (f' + {last} kg Nutzlast' if last else '') + f' > zulässige Gesamtmasse {gm} kg'})
    return out


# ---------- Ausnahmenregister
def ausnahmen(wp):
    """Zeilen aller Ausnahmenregister einer Welt (Backup und Vorbildband ausgenommen)."""
    rows = []
    for root, dirs, files in os.walk(wp):
        dirs[:] = [d for d in dirs if d != 'Backup' and not d.startswith('.')]
        for f in sorted(files):
            if not (f.startswith('Ausnahmenregister') and f.endswith('.md')):
                continue
            for z in lesen(os.path.join(root, f)).splitlines():
                if not z.startswith('|') or re.match(r'^\|\s*:?-', z):
                    continue
                c = [x.strip() for x in z.strip().strip('|').split('|')]
                if len(c) < 2 or c[0].lower() == 'element':
                    continue
                rows.append({'element': c[0], 'dokument': c[1], 'datum': c[-1] if len(c) > 4 else '',
                             'docs': [doc_muster(d) for d in re.findall(r'`([^`]+?)(?:\.md)?`', c[1])],
                             'text': norm(c[0]),
                             'anfaenge': [norm(a.strip(' …')) for a in re.findall(r'„([^“]+)“', c[0])]})
    return rows


def doc_muster(d):
    """Band aus der Dokumentspalte wie norm(), aber mit * als Platzhalter (`Viertelband_*.md`)."""
    return '*'.join(norm(t) for t in str(d).split('*'))


def satz_schluessel(satz, laenge=40):
    """Anfang eines doppelten Satzes zum Abgleich mit dem Ausnahmenregister.

    Auf ganze Wörter gekürzt: Ein mitten im Wort abgeschnittener Anfang („… der r“) fände im
    Register nie ein ganzes Wort und deckte deshalb keinen Satz."""
    k = norm(str(satz).strip(' ·-…'))
    if len(k) > laenge:
        k = k[:laenge + 1].rsplit(' ', 1)[0] if ' ' in k[:laenge + 1] else k[:laenge]
    return k.strip(' ,;:')


def norm(s):
    s = str(s).lower().replace('.md', '')
    s = re.sub(r'[*`„“"‚‘’\']', '', s)
    return re.sub(r'\s+', ' ', s).strip()


SCHLUESSEL = ('fahrzeug', 'funk', 'nummer', 'name', 'alias', 'typ', 'notiz', 'termin')


def gedeckt_durch(item, titel, rows):
    """Die Zeile des Ausnahmenregisters, die diesen Befund deckt, sonst None.
    Gedeckt ist ein Befund, wenn das Element sein Kennzeichen (Funkrufname, Nummer,
    Name, Alias, typ, Satzanfang) als ganzes Wort nennt oder den Titel der Prüfung, und die Dokumentspalte
    (in Backticks, * als Platzhalter) alle betroffenen Bände nennt bzw. gar keinen Band nennt. Steht beim Namen
    (vor) oder (nach), muss auch die Art passen.
    Doppelte Sätze: gedeckt, wenn der Satz mit einem im Element zitierten Anfang („…“) beginnt, oder wenn das
    Element allgemein von „Satzanfänge“ spricht, nichts zitiert und die Bände in Backticks alle Bände des Satzes
    nennen. Namensvarianten (Notizpaare): gedeckt, wenn das Element alle Notiznamen nennt."""
    if not rows:
        return None
    keys, docs = [], []
    if isinstance(item, dict):
        keys = [norm(item[k]) for k in SCHLUESSEL if item.get(k) and isinstance(item[k], (str, int))]
        if item.get('satz'):
            keys.append(satz_schluessel(item['satz']))
        for k in ('dokument', 'baende', 'datei'):
            v = item.get(k)
            if v:
                docs += [norm(os.path.basename(str(x))) for x in (v if isinstance(v, list) else [v])]
    elif isinstance(item, list):
        # Paare von Notizen (Namensvarianten): gedeckt nur, wenn die Zeile alle Notizen nennt
        namen = [norm(os.path.basename(str(x))) for x in item]
        for r in rows:
            if namen and all(wort_in(n, r['text']) for n in namen):
                return r
        keys = [norm(x) for x in item]
    else:
        keys = [norm(item)]
    keys = [k for k in keys if len(k) >= 3] + [norm(titel)]
    satz = norm(str(item.get('satz')).strip(' ·-…')) if isinstance(item, dict) and item.get('satz') else ''
    for r in rows:
        if docs and r['docs'] and not all(any(fnmatch.fnmatchcase(d, m) for m in r['docs']) for d in docs):
            continue
        art = isinstance(item, dict) and item.get('art')
        if art and re.search(r'\((vor|nach)\)', r['text']) and f'({norm(art)})' not in r['text']:
            continue
        # zitierter Satzanfang im Register („…“), mit dem der doppelte Satz beginnt
        if satz and any(len(a) >= 15 and satz.startswith(a) for a in r['anfaenge']):
            return r
        # Zeile über Satzanfänge ohne zitierten Anfang, mit Bänden in Backticks (z. B. die Zeitleisten
        # der Bauwerksbücher im Gebäudeführer): deckt jeden doppelten Satz, der nur in diesen Bänden steht
        if satz and docs and r['docs'] and not r['anfaenge'] and wort_in('satzanfänge', r['text']):
            return r
        for k in keys:
            if wort_in(k, r['text']):
                return r
    return None


def wort_in(k, text):
    return bool(re.search(r'(?<!\w)' + re.escape(k) + r'(?!\w)', text))


# ---------- Lauf
@contextlib.contextmanager
def arbeitskopie(vault, welt):
    """Welten mit Namenszusatz (Werkzeuge/ii_namen.py, „<Name> II.md“): Die Werkzeuge erwarten die Namen ohne Zusatz.
    Deshalb prüft der Lauf eine Wegwerfkopie, in der „ii_namen.py ent“ gelaufen ist; der Vault bleibt unberührt.
    Alle anderen Welten werden direkt geprüft."""
    skript = os.path.join('10 Welten', welt, 'Werkzeuge', 'ii_namen.py')
    if not os.path.exists(os.path.join(vault, skript)):
        yield vault
        return
    with tempfile.TemporaryDirectory(prefix='nacht_') as d:
        kopie = os.path.join(d, 'vault')
        shutil.copytree(vault, kopie, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        r = subprocess.run([sys.executable, os.path.join(kopie, skript), 'ent'], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'ii_namen.py ent ist in der Arbeitskopie gescheitert: {(r.stderr or r.stdout)[-300:]}')
        yield kopie


def lauf(vault, werkzeuge, welt):
    with arbeitskopie(vault, welt) as kopie:
        return pruefen(kopie, werkzeuge, welt, links_in=vault)


def pruefen(vault, werkzeuge, welt, links_in):
    """links_in: Vault für die Linkprüfung. Immer das Original, denn ohne Zusatz hießen gleichnamige Notizen zweier Welten
    gleich, und Links träfen die falsche."""
    befunde, stoerungen, gedeckt, umfang = [], [], [], collections.Counter()
    regs = {}

    def add(welt, pruefung, item):
        stufe, titel = TITEL.get(pruefung, ('Hinweis', pruefung))
        if pruefung in ('fuhrpark', 'einsatzkleidung') and isinstance(item, dict):
            stufe = {'Fehler': 'Fehler', 'Rückfrage': 'Hinweis'}.get(item.get('stufe'), 'Hinweis')
        b = {'welt': welt, 'pruefung': pruefung, 'stufe': stufe, 'titel': titel,
             'text': kurz(item),
             'fp': fp(welt, pruefung, {k: v for k, v in item.items() if k != 'zeile'} if isinstance(item, dict) else item)}
        r = gedeckt_durch(item, titel, regs.get(welt))
        if r:
            b['ausnahme'] = r['element'] + (f" ({r['datum']})" if r['datum'] else '')
            gedeckt.append(b)
        else:
            befunde.append(b)

    W = lambda n: os.path.join(werkzeuge, n)
    for welt in [welt]:
        rel = f'10 Welten/{welt}'
        wp = os.path.join(vault, rel)
        baende = os.path.join(wp, 'Bände')
        hat_baende = os.path.isdir(baende)
        regs[welt] = ausnahmen(wp)
        d, err = lauf_json([W('konsistenz.py'), vault, rel, '--ohne', 'Werkzeuge'])
        if err: stoerungen.append(f'{welt} konsistenz: {err}')
        for k, v in (d or {}).items():
            if isinstance(v, list):
                for x in v: add(welt, k, x)
        cmd = [W('verlinkung.py'), links_in, rel, '--ohne', 'Werkzeuge'] + (['--kanon', 'Bände'] if hat_baende else [])
        d, err = lauf_json(cmd)
        if err: stoerungen.append(f'{welt} verlinkung: {err}')
        for k in ('links_ohne_ziel', 'abschnitt_fehlt', 'mehrdeutige_namen', 'alias_kollisionen'):
            for x in (d or {}).get(k, []):
                x = nur_diese_welt(welt, x)
                if x: add(welt, k, x)
        for skript in ('form.py', 'abgleich.py'):
            d, err = lauf_json([W(skript), vault, rel])
            if err: stoerungen.append(f'{welt} {skript[:-3]}: {err}')
            for k, v in (d or {}).items():
                if k == 'geprueft':
                    for p, n in v.items(): umfang[(welt, p)] += n
                else:
                    for x in v: add(welt, k, x)
        # Welten mit eigener Namensdatenbank (Werkzeuge/namen_vorrat.json): Zähler und Register prüft die Weltdatenbank
        # (Teil 6 Namen); die Kopie von namen.py zählt nur für Welten ohne (Simon, 23.12.2026)
        eigene_namen = os.path.exists(os.path.join(wp, 'Werkzeuge', 'namen_vorrat.json'))
        if hat_baende and not eigene_namen and any(f.startswith('Namensregister') for f in os.listdir(baende)):
            # Von Hand geführtes Register mit eigenem Lesewerkzeug (Lundharde): dessen Lesart gilt
            eigen = os.path.join(wp, 'Werkzeuge', 'namen.py')
            d, err = lauf_json([W('welt_namen.py'), os.path.dirname(eigen)] if os.path.exists(eigen) else [W('namen.py'), 'stand', vault, rel])
            if err: stoerungen.append(f'{welt} namen: {err}')
            for k in ('zaehler_abweichend', 'ohne_registereintrag', 'gesperrt_oder_drueber', 'voller_name_doppelt'):
                for x in (d or {}).get(k, []): add(welt, k, x)
        if hat_baende:
            for f in sorted(os.listdir(baende)):
                if f.startswith('Fuhrparkdokument'):
                    d, err = lauf_json([os.path.join(werkzeuge, 'fuhrpark', 'scripts', 'fuhrpark.py'), 'pruefen', os.path.join(baende, f)])
                    if err: stoerungen.append(f'{welt} fuhrpark {f}: {err}')
                    for x in (d or {}).get('befunde', []): add(welt, 'fuhrpark', dict(x, dokument=f[:-3]))
                    z = (d or {}).get('zusammenfassung', {})
                    if z.get('status') in ('nicht_ausgewertet', 'teilweise_ausgewertet'):   # Nulltreffer nicht als bestanden zählen (TECH-0001)
                        stoerungen.append(f"{welt} fuhrpark {f}: {z['status'].replace('_', ' ')} – {z.get('grund', '')}")
            # Herstellerangaben: Fahrzeugdaten gegen die recherchierte Referenz (Recherche macht Claude, ABLAUF Schritt 3a)
            d, err = lauf_json([W('hersteller.py'), 'pruefen', vault, '--welt', welt,
                                '--referenz', os.path.join(HIER, 'herstellerangaben.json')])
            if err: stoerungen.append(f'{welt} hersteller: {err}')
            for x in (d or {}).get('befunde', []): add(welt, x.pop('art'), x)
            for p, n in (d or {}).get('geprueft', {}).items(): umfang[(welt, p)] += n
            for x in zahlenregister(baende): add(welt, 'zahlenregister_summe', x)
            for x in terminregister(baende): add(welt, 'termin_doppelt', x)
            for x in saetze_doppelt(baende): add(welt, 'satz_doppelt', x)
            for x in vollprofil_alter(baende): add(welt, 'vollprofil_alter', x)
            for x in massen(baende): add(welt, 'masse_bilanz', x)
        for x in personenregister(wp): add(welt, 'person_doppelt', x)
        for x in person_ids(wp): add(welt, 'person_id_doppelt', x)
        for x in syntax(wp): add(welt, 'syntax', x)
        for x in wochenenden(wp): add(welt, 'wochenende_datum', x)
        wdb = os.path.join(wp, 'Werkzeuge', 'weltdb.py')
        if os.path.exists(wdb):   # Weltdatenbank der Welt: doppelt angelegte Dinge, abweichende Zahlen
            pfad_vorher, module_vorher = list(sys.path), set(sys.modules)
            sys.path.insert(0, os.path.dirname(os.path.abspath(wdb)))   # eigene Module der Welt (Lundharde: quellen.py)
            try:
                import importlib.util, tempfile
                os.environ.setdefault('FIRBROOK_WELTDB', os.path.join(tempfile.gettempdir(), f'welt_{welt}.db'))
                spec = importlib.util.spec_from_file_location(f'weltdb_{welt}', wdb); m = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(m); m.bauen(still=True)
                for x in m.pruefen(): add(welt, 'weltdatenbank', x)
                if hasattr(m, 'selbst'):   # Datenbankprüfung: die Datenbank prüft sich selbst (Simon, 22.12.2026)
                    art = {'3': 'datenbank_verknuepfung', '4': 'datenbank_vollstaendig', '5': 'datenbank_geschichte', '6': 'datenbank_namen', '7': 'datenbank_adressen', '8': 'datenbank_karten', '9': 'datenbank_plaene'}
                    for st, teil, text in m.selbst():
                        if teil.startswith('6') and text.startswith('Namensregister nicht auf dem Stand'):
                            add(welt, 'namensregister_veraltet', text); continue
                        add(welt, 'datenbank_fehler' if st == 'F' else art.get(teil[:1], 'datenbank_vollstaendig'), f'{teil} · {text}')
            except Exception as e:
                stoerungen.append(f'{welt} weltdatenbank: {e}')
            finally:   # gleichnamige Module der nächsten Welt nicht verdecken
                sys.path[:] = pfad_vorher
                for k in set(sys.modules) - module_vorher:
                    if (getattr(sys.modules[k], '__file__', None) or '').startswith(os.path.dirname(os.path.abspath(wdb)) + os.sep): del sys.modules[k]
        tst = os.path.join(wp, 'Werkzeuge', 'tests', 'tests.py')
        if os.path.exists(tst):   # Werkzeugtests: Testfälle gegen erwartete Ergebnisse (Simon, 22.12.2026)
            try:
                r = subprocess.run([sys.executable, tst], cwd=os.path.dirname(os.path.dirname(tst)),
                                   capture_output=True, text=True, timeout=900)
                for z in r.stdout.split('\n'):
                    if z.startswith(('ABWEICHUNG', 'ohne Erwartung')):
                        add(welt, 'werkzeugtest', f'{z.split()[-1]}: {z[:16].strip()} (python3 tests/tests.py {z.split()[-1]} zeigt die Zeilen)')
                if r.returncode not in (0, 1): stoerungen.append(f'{welt} werkzeugtests: {r.stderr.strip()[-300:]}')
            except Exception as e:
                stoerungen.append(f'{welt} werkzeugtests: {e}')
        ek = os.path.join(wp, 'Werkzeuge', 'einsatzkleidung.py')
        gesch = os.path.join(wp, 'Geschichten')
        if os.path.exists(ek) and os.path.isdir(gesch):   # Einsatzkleidung in den Geschichten (Simon, 28.12.2026); meldet nur Falsches, nie Fehlendes
            kap = sorted(os.path.join(r, f) for r, _, fs in os.walk(gesch) for f in fs if f.endswith('.md'))
            if kap:
                d, err = lauf_json([ek, 'pruefen', *kap])
                if err: stoerungen.append(f'{welt} einsatzkleidung: {err}')
                for x in (d or {}).get('befunde', []):
                    add(welt, 'einsatzkleidung', {'stufe': x['stufe'], 'dokument': x['datei'][:-3], 'zeile': x['zeile'], 'befund': x['text']})
        d, err = lauf_json([W('kanon.py'), 'einstufen', vault, rel])
        if err: stoerungen.append(f'{welt} kanonstatus: {err}')
        for x in (d or []):
            if x.get('widerspruch') and x['stufe'] in ('kanon', 'entwurf', 'vorbild'):
                add(welt, 'kanonstatus', {'notiz': x['pfad'], 'befund': x['widerspruch']})
    return befunde, stoerungen, gedeckt, umfang


def stand_lesen(vault, welt=STANDARD):
    p = os.path.join(vault, stand_pfad(welt))
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def git(vault, *a):
    return subprocess.run(['git', '-c', 'core.quotepath=off', '-C', vault, *a], capture_output=True, text=True).stdout


def aenderungen(vault, welt=STANDARD):
    st = stand_lesen(vault, welt)
    seit = st.get('commit')
    if not seit:
        return {'seit': None, 'dateien': [], 'hinweis': 'erste Nacht – keine Vergleichsbasis'}
    out = []
    for z in git(vault, 'diff', '--numstat', seit, 'HEAD', '--', f'10 Welten/{welt}').splitlines():
        plus, minus, pfad = z.split('\t', 2)
        if re.search(r'/Bände/[^/]+\.md$', pfad) and not re.search(r'Vorbildband', pfad) \
                or (re.match(r'10 Welten/[^/]+/', pfad) and not re.search(r'/(Bände|Stichworte|Werkzeuge|Plaene|Erzählen|Handlung)/', pfad) and pfad.endswith('.md')):
            out.append({'datei': pfad, 'plus': plus, 'minus': minus})
    return {'seit': seit, 'datum': st.get('datum'), 'dateien': out,
            'lesehinweise': ['Kapitel der Geschichten: Jeder Strang (Chronik, Spalte Strang) wird ein Stück am Stück erzählt; '
                             'springt die Uhrzeit zwischen zwei Strängen zurück, ist das gewollt und kein Befund. '
                             'Melden nur, wenn die Uhrzeit innerhalb desselben Strangs zurückspringt.']}


def bericht(vault, datum, befunde, stoerungen, vorher, aend, gedeckt=(), umfang=None, welt=STANDARD):
    alt = set(vorher.get('befunde', []))
    bekannt = 'befunde' in vorher  # ein leerer Stand ist ein Stand, nicht die erste Nacht
    jetzt = {b['fp'] for b in befunde}
    neu = [b for b in befunde if b['fp'] not in alt] if bekannt else []
    erledigt = len(alt - jetzt)
    z = ['---', 'typ: bericht', 'dokumentart: arbeit', 'abarbeiten: true', 'tags: [bericht, nachtpruefung]', '---',
         f'# Nachtprüfung {welt} {datum}', '',
         f"*Ganzer Kanon der Welt {welt}, automatisch in der Nacht geprüft. {len(befunde)} Befunde offen"
         + (f", **{len(neu)} neu**, {erledigt} seit der letzten Nacht erledigt" if bekannt else ' (erste Nacht, alles gilt als Bestand)')
         + (f'; {len(gedeckt)} weitere sind durch das Ausnahmenregister gedeckt' if gedeckt else '')
         + '. Geändert wird nichts – Korrekturen nur nach deinem OK.*', '',
         '*Erledigte Punkte abhaken. Sind alle abgehakt, verschwindet der Bericht von selbst; bleibt etwas offen, kommt es in den nächsten Bericht.*', '']
    if stoerungen:
        z += ['> [!warning] Nicht alle Prüfungen liefen', ''] + [f'> - {s}' for s in stoerungen] + ['']
    z += ['## Inhaltlich (Claude)', '', MARKE, '']
    if bekannt:
        z += ['## Neu seit der letzten Nacht', '']
        if not neu:
            z.append('Nichts Neues aus den Prüfskripten.')
        for st in ORDNUNG:
            xs = [b for b in neu if b['stufe'] == st]
            if xs:
                z += [f'### {st} ({len(xs)})', '']
                z += [f"- [ ] {b['titel']}: {' '.join(b['text'].split())} %%fp:{b['fp']}%%" for b in xs]
                z.append('')
    z += ['## Gesamtstand', '', '| Welt | Prüfung | Art | Anzahl |', '|---|---|---|---|']
    c = collections.Counter((b['welt'], b['titel'], b['stufe']) for b in befunde)
    for (w, t, s), n in sorted(c.items(), key=lambda kv: (kv[0][0], ORDNUNG.index(kv[0][2]), -kv[1])):
        z.append(f'| {w} | {t} | {s} | {n} |')
    z += ['', '## Alle Befunde', '']
    for (w, t, s), n in sorted(c.items(), key=lambda kv: (kv[0][0], ORDNUNG.index(kv[0][2]), -kv[1])):
        xs = [b for b in befunde if (b['welt'], b['titel'], b['stufe']) == (w, t, s)]
        z += [f'> [!note]- {w} · {t} ({n})'] + [f"> - {b['text']}" for b in xs[:200]] + ([f'> - … {n - 200} weitere'] if n > 200 else []) + ['']
    if gedeckt:
        z += [f'## Durch das Ausnahmenregister gedeckt ({len(gedeckt)})', '',
              'Diese Befunde der Prüfskripte stehen als bewusste Ausnahme im Ausnahmenregister und zählen nicht als offen.', '',
              f'> [!note]- Gedeckte Befunde ({len(gedeckt)})']
        z += [f"> - {b['welt']} · {b['titel']}: {b['text']} ← *{b['ausnahme']}*" for b in gedeckt] + ['']
    if umfang:
        z += ['## Umfang von Formprüfung und Quellenabgleich', '',
              'So viele Stellen wurden angesehen. Steht dort 0, wurde nichts geprüft; das heißt nicht, dass alles stimmt.', '',
              '| Welt | Prüfung | Stellen |', '|---|---|---|']
        z += [f'| {w} | {TITEL[p][1]} | {n} |' for (w, p), n in umfang.items()] + ['']
    if aend.get('dateien'):
        z += ['## Seit der letzten Nacht geändert', ''] + [f"- {a['datei']} (+{a['plus']} / −{a['minus']})" for a in aend['dateien']]
    return '\n'.join(z) + '\n', neu


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('lauf'); a.add_argument('vault'); a.add_argument('--datum'); a.add_argument('--werkzeuge'); a.add_argument('--welt', default=STANDARD)
    a = sub.add_parser('aenderungen'); a.add_argument('vault'); a.add_argument('--welt', default=STANDARD)
    a = sub.add_parser('inhalt'); a.add_argument('vault'); a.add_argument('bericht'); a.add_argument('befunde')
    a = sub.add_parser('abschluss'); a.add_argument('vault'); a.add_argument('--welt', default=STANDARD)
    args = ap.parse_args()
    v = os.path.abspath(args.vault)
    welt = getattr(args, 'welt', STANDARD)
    if welt not in welten(v):
        sys.exit(f'Welt „{welt}“ gibt es nicht. Vorhanden: ' + ', '.join(welten(v)))
    if args.cmd == 'lauf':
        datum = args.datum or dt.date.today().isoformat()
        wz = args.werkzeuge or os.path.join(v, '.github', 'nachtpruefung', 'werkzeuge')
        befunde, stoer, gedeckt, umfang = lauf(v, wz, welt)
        vorher = stand_lesen(v, welt)
        text, neu = bericht(v, datum, befunde, stoer, vorher, aenderungen(v, welt), gedeckt, umfang, welt)
        ziel = os.path.join('00 Inbox', f'Nachtprüfung {welt} {datum}.md')
        geloest = ablage.geloeste_abhaken(v, welt, {b['fp'] for b in befunde})
        if os.path.exists(os.path.join(v, ziel)):   # zweiter Lauf am selben Tag: offene Punkte behalten
            text = ablage.einfuegen(text, [(h, k, b) for o, h, k, b in ablage.punkte(lesen(os.path.join(v, ziel)), datum) if o])
        open(os.path.join(v, ziel), 'w', encoding='utf-8').write(text)
        json.dump({'welt': welt, 'befunde': befunde, 'gedeckt': gedeckt}, open(os.path.join(tempfile.gettempdir(), 'nacht_befunde.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        c = collections.Counter(b['stufe'] for b in befunde)
        print(f"{len(befunde)} Befunde (" + ', '.join(f'{k} {c[k]}' for k in ORDNUNG if c[k]) + f"), neu {len(neu)}, durch Ausnahmenregister gedeckt {len(gedeckt)}, Störungen {len(stoer)}")
        print(f'Bericht: {ziel}' + (f' · {geloest} ältere Skriptbefunde erledigt' if geloest else ''))
    elif args.cmd == 'aenderungen':
        print(json.dumps(aenderungen(v, welt), ensure_ascii=False, indent=1))
    elif args.cmd == 'inhalt':
        p = os.path.join(v, args.bericht)
        t = lesen(p); b = lesen(args.befunde).strip() or 'Keine inhaltlichen Widersprüche gefunden.'
        open(p, 'w', encoding='utf-8').write(t.replace(MARKE, ablage.als_kaestchen(b), 1))
    elif args.cmd == 'abschluss':
        bf = json.load(open(os.path.join(tempfile.gettempdir(), 'nacht_befunde.json'), encoding='utf-8'))
        if bf['welt'] != welt:
            sys.exit(f"Der letzte Lauf war {bf['welt']}, nicht {welt}. Stand nicht gespeichert.")
        bf = bf['befunde']
        os.makedirs(os.path.join(v, '.github', 'nachtpruefung'), exist_ok=True)
        json.dump({'commit': git(v, 'rev-parse', 'HEAD').strip(), 'datum': dt.date.today().isoformat(),
                   'befunde': sorted({b['fp'] for b in bf})}, open(os.path.join(v, stand_pfad(welt)), 'w', encoding='utf-8'), indent=1)
        print('Stand gespeichert.')


if __name__ == '__main__':
    main()
