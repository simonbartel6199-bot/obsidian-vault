#!/usr/bin/env python3
"""Prüft ein Fuhrparkdokument (Markdown) einer Welt. Liest nur.

Aufrufe:
  fuhrpark.py pruefen <Fuhrparkdokument.md> [--tor 3.5x4.0] [--stellplatz 4.5x12.5] [--json out.json]
  fuhrpark.py geraet  <Typ> "<Gegenstand>"        z. B.  geraet "HLF 20" Sprungpolster
  fuhrpark.py liste   <Fuhrparkdokument.md>        Fahrzeuge mit Kerndaten als JSON

Erwartetes Format (wie Firbrook):
  Übersichtstabellen mit Kopf | Funkrufname | Typ | Baujahr | … | L × B × H | zul. Gesamtmasse | Stellplatz |
  je Fahrzeug ein Abschnitt "### <Funkrufname> · <Typ> · <Baujahr> · <Stellplatz>" mit fett eingeleiteten
  Absätzen (**Kabine.**, **Aufbau.**, **Löschtechnik.**, **Beladung.**, **Maße und Massen.** …).

Prüfungen: Übersicht ↔ Abschnitt (Typ, Baujahr, Stellplatz, Maße, Masse) · Norm zum Typ · Typbezeichnung
zum Baujahr · Besatzung zum Typ · Wassertank zum Typ · Atemschutzgeräte zur Mindestbeladung · Maße gegen
Tor/Stellplatz · doppelte Funkrufnamen.
"""
import os, re, sys, json

HIER = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HIER, '..', 'references')

# Typ -> (Norm, Besatzung, Wassertank min l, Tank max l, Gültigkeit Typbezeichnung ab ~Jahr, bis ~Jahr)
# Werte für neue Normfahrzeuge aus der Mindestbeladung bzw. den DIN-Typen; Jahre sind Richtwerte (prüfen).
TYPEN = {
    'ELW 1':      ('DIN SPEC 14507-2', '1/1', None, None, None, None),
    'KDOW':       ('DIN 14507-5', '1/1', None, None, None, None),
    'TSF-W':      ('DIN 14530-17', '1/5', 500, None, 2005, None),
    'TSF':        ('DIN 14530-16', '1/5', None, None, None, None),
    'STLF 10/6':  ('DIN 14530-25:2008', '1/5', 600, None, 2005, 2012),
    'MLF':        ('DIN 14530-25:2019', '1/5', 600, None, 2012, None),
    'LF 10':      ('DIN 14530-5', '1/8', 1200, None, 2005, None),
    'HLF 10':     ('DIN 14530-26', '1/8', 1000, None, 2009, None),
    'LF 20':      ('DIN 14530-11', '1/8', 2000, None, 2007, None),
    'LF 20 KATS': ('DIN 14530-8', '1/8', 1000, None, 2009, None),
    'HLF 20':     ('DIN 14530-27', '1/8', 1600, None, 2009, None),
    'TLF 3000':   ('DIN 14530-22', '1/2', 2500, None, 2009, None),
    'TLF 4000':   ('DIN 14530-21', '1/2', 4000, None, 2009, None),
    'DLK 23/12':  ('DIN EN 14043', '1/2', None, None, None, None),
    'DLA(K) 23-12': ('DIN EN 14043', '1/2', None, None, None, None),
    'RW':         ('DIN 14555-3', '1/2', None, None, None, None),
    'RTW':        ('DIN EN 1789 Typ C', '0/2', None, None, None, None),
    'KTW':        ('DIN EN 1789 Typ A/B', '0/2', None, None, None, None),
    'NEF':        ('DIN 75079', '0/2', None, None, None, None),
}
ALT = {  # alte Bezeichnungen -> typischer Bauzeitraum (Richtwert)
    'LF 8': (1950, 2000), 'LF 8/6': (1990, 2008), 'LF 16': (1950, 1990), 'LF 16-TS': (1970, 2008),
    'LF 16/12': (1990, 2008), 'TLF 8/18': (1970, 2008), 'TLF 16/25': (1980, 2010), 'TLF 20/40': (1990, 2011),
    'TLF 24/50': (1970, 2011), 'STLF 20/25': (1995, 2010), 'TLF 20/40-SL': (1995, 2011), 'LF 20/16': (1990, 2008),
}
ATEM = {'TSF-W': 4, 'STLF 10/6': 4, 'MLF': 4, 'LF 10': 4, 'HLF 10': 4, 'TLF 3000': 2, 'LF 20 KATS': 4,
        'HLF 20': 4, 'DLA(K) 23-12': 2, 'DLK 23/12': 2, 'TLF 4000': 2}
NORMBEZUG = re.compile(r'DIN(?: SPEC| EN)?\s*\d{4,5}(?:-\d+)?(?::\d{4}(?:-\d\d)?)?(?: Typ [A-C/]+)?')


def codes_aus(s):
    """Funkrufnamen-Kennungen aus einem Text, Bereiche '1/83-1 bis 1/83-4' ausgeschrieben."""
    out = set()
    for m in re.finditer(r'(\d+/\d+)-(\d+)\s*(?:bis|–)\s*\1-(\d+)', s):
        out |= {f"{m.group(1)}-{i}" for i in range(int(m.group(2)), int(m.group(3)) + 1)}
    out |= set(re.findall(r'\d+/\d+-\d+', s))
    return out


def zahl(s):
    s = str(s).replace('.', '').replace(',', '.')
    m = re.search(r'\d+(?:\.\d+)?', s)
    return float(m.group()) if m else None


def masse3(s):
    m = re.search(r'(\d+[,.]\d+)\s*[×x]\s*(\d+[,.]\d+)\s*[×x]\s*(\d+[,.]\d+)\s*m', str(s).replace('*', ''))
    return [float(g.replace(',', '.')) for g in m.groups()] if m else None


def typschluessel(t):
    t = re.sub(r'\s+', ' ', t.upper().replace('–', '-')).strip()
    t = re.sub(r'\s*\(.*?\)', '', t)
    for k in sorted(TYPEN, key=len, reverse=True):
        if t == k or t.startswith(k + ' ') or t.replace('-', ' ') == k.replace('-', ' '):
            return k
    if t.startswith('KDOW'):
        return 'KDOW'
    return t


# Funkrufname am Anfang der Überschrift: 1/46-1, beim THW und Zivilschutz auch 22/51 und 79/85/2
KENNUNG = re.compile(r'\d+/\d+(?:-\d+|/\d+|$)')


def lesen(pfad):
    """Übersicht und Abschnitte. Einsatzfahrzeuge: Übersicht mit Spalte Funkrufname, Abschnitte „### Funkrufname · Typ ·
    Baujahr · Stellplatz“. Übrige Fuhrparks (Hof, Stadtwerke, Privatfahrzeuge; Simon, 28.12.2026): Übersicht mit erster
    Spalte Fahrzeug oder Kennung und Spalte Stellplatz; Abschnitte „### Name · Hersteller und Typ · Baujahr · Stellplatz“,
    sofern der Name in der Übersicht steht. Rückgabe: Text, Übersicht, Abschnitte, Art („einsatz“ oder „zivil“)."""
    t = open(pfad, encoding='utf-8').read()
    def tabellen(muster):
        out = []
        for tab in re.finditer(r'^\|(' + muster + r')\|\n\|[-| :]+\|\n((?:\|[^\n]*\n?)+)', t, re.M):
            kopf = [k.strip().lower() for k in tab.group(1).split('|')]
            for zeile in tab.group(2).splitlines():
                z = [c.strip() for c in zeile.strip().strip('|').split('|')]
                if len(z) == len(kopf):
                    out.append(dict(zip(kopf, z)))
        return out
    uebersicht, art = tabellen(r'[^\n]*Funkrufname[^\n]*'), 'einsatz'
    if not uebersicht:
        roh = tabellen(r'\s*(?:Fahrzeug|Kennung)\s*\|[^\n]*Stellplatz[^\n]*')
        if roh:
            art = 'zivil'
            for u in roh:
                u['funkrufname'] = u.get('fahrzeug') or u.get('kennung', '')
                if u.get('hersteller und typ'):
                    u['typ'] = u['hersteller und typ']
            uebersicht = roh
    namen = {u['funkrufname'] for u in uebersicht} if art == 'zivil' else set()
    abschnitte = []
    teile = re.split(r'^### ', t, flags=re.M)
    for teil in teile[1:]:
        kopf, _, rumpf = teil.partition('\n')
        f = [x.strip() for x in kopf.split('·')]
        if len(f) < 2:
            continue
        if art == 'zivil' and f[0] not in namen:
            continue   # Gruppen- oder Personenüberschrift, kein Fahrzeugabschnitt
        felder = dict(re.findall(r'\*\*([^*]+?)\.\*\*\s*(.*?)(?=\n\n\*\*|\n\n#|\Z)', rumpf, re.S))
        codes = codes_aus(kopf)
        jahre = [x for x in f if re.fullmatch(r'\d{4}(?:[–-]\d{4})?(?:,.*)?', x)]
        if art == 'zivil':
            funk, typ = f[0], (f[1] if len(f) > 2 else '')
            bj = jahre[0] if jahre else ''
            sp = f[-1] if len(f) > 2 and not re.match(r'\d', f[-1]) else ''
        elif KENNUNG.match(f[0]):
            funk, typ, bj, sp = f[0], (f[1] if len(f) > 1 else ''), (f[2] if len(f) > 2 else ''), (f[3] if len(f) > 3 else '')
        else:
            funk, typ = (sorted(codes)[0] if codes else f[0]), f[0]
            bj = jahre[0] if jahre else ''
            sp = f[-1] if len(f) > 2 and not re.match(r'\d', f[-1]) else ''
        abschnitte.append({'kopf': kopf.strip(), 'funk': funk, 'codes': codes, 'typ': typ, 'baujahr': bj,
                           'stellplatz': sp, 'felder': felder, 'text': rumpf[:6000]})
    return t, uebersicht, abschnitte, art


def pruefen(pfad, tor=None, stell=None):
    t, ueb, abs_, art = lesen(pfad)
    bef = []
    def melde(stufe, wo, was):
        bef.append({'stufe': stufe, 'fahrzeug': wo, 'befund': was})
    nach_funk = {}
    for u in ueb:
        f = u.get('funkrufname', '')
        if f in nach_funk and not re.search(r'bis|,', f):
            melde('Fehler', f, 'Funkrufname in der Übersicht doppelt vergeben')
        nach_funk[f] = u
    # Übersicht <-> Abschnitt
    for a in abs_:
        u = nach_funk.get(a['funk'])
        if u:
            tu, ta = typschluessel(u.get('typ', '')), typschluessel(a['typ'])
            if art == 'zivil':   # „2 × Geräteträger“, „Iveco Daily 72C21 mit Koffer …“: Anzahl und Zusätze weglassen
                kern = lambda x: re.split(r',| MIT ', re.sub(r'^\d+\s*[×X]\s*', '', x))[0].strip()
                tu, ta = kern(tu), kern(ta)
            if tu != ta and not tu.startswith(ta) and not ta.startswith(tu):
                melde('Fehler', a['funk'], f"Typ Übersicht „{u.get('typ')}“ ≠ Abschnitt „{a['typ']}“")
            if u.get('baujahr') and a['baujahr'] and zahl(u['baujahr']) != zahl(a['baujahr']):
                melde('Fehler', a['funk'], f"Baujahr Übersicht {u['baujahr']} ≠ Abschnitt {a['baujahr']}")
            if u.get('stellplatz') and a['stellplatz'] and u['stellplatz'].lower() not in a['stellplatz'].lower() \
                    and a['stellplatz'].lower() not in u['stellplatz'].lower():
                melde('Hinweis', a['funk'], f"Stellplatz Übersicht „{u['stellplatz']}“ ≠ Abschnitt „{a['stellplatz']}“")
            mm = a['felder'].get('Maße und Massen', '')
            lu, la = masse3(u.get('l × b × h', '')), masse3(mm)
            if lu and la and [round(x, 2) for x in lu] != [round(x, 2) for x in la]:
                melde('Fehler', a['funk'], f"Maße Übersicht {lu} ≠ Abschnitt {la}")
            gu = zahl(u.get('zul. gesamtmasse', ''))
            ga = re.search(r'zulässige Gesamtmasse\s*\**([\d.,]+)\s*\**\s*(kg|t)\b', mm)
            gak = (zahl(ga.group(1)) * (1000 if ga.group(2) == 't' else 1)) if ga else None
            if gu and gak and abs(gu - gak) > 0.5:
                melde('Fehler', a['funk'], f"zul. Gesamtmasse Übersicht {gu:.0f} ≠ Abschnitt {gak:.0f} kg")
        elif not re.match(r'^\d', a['funk']) and not a['funk'][:1].isdigit():
            pass
        k = typschluessel(a['typ'])
        bj = zahl(a['baujahr'])
        # Normbezüge
        if k in TYPEN:
            norm, bes, tank_min, _, ab, bis = TYPEN[k]
            nennt = set(NORMBEZUG.findall(a['text']))
            stamm = norm.split(':')[0].replace('DIN SPEC', 'DIN')
            falsche = [n for n in nennt if n.startswith(('DIN 1453', 'DIN 1455', 'DIN 1450', 'DIN SPEC 1450'))
                       and not n.replace('DIN SPEC', 'DIN').startswith(stamm)]
            if falsche:
                melde('Fehler', a['funk'], f"{a['typ']}: Norm {', '.join(sorted(falsche))} genannt, für den Typ gilt {norm}")
            if ab and bj and bj < ab - 1:
                melde('Hinweis', a['funk'], f"Typbezeichnung {a['typ']} gibt es erst ab etwa {ab}; Baujahr {bj:.0f} → ältere Bezeichnung prüfen")
            if bis and bj and bj > bis + 1:
                melde('Hinweis', a['funk'], f"{a['typ']} wurde nur bis etwa {bis} beschafft; Baujahr {bj:.0f} prüfen")
            m = re.search(r'Besatzung\s*\**\s*(\d/\d)', a['text'])
            if m and bes and m.group(1) != bes and k not in ('ELW 1', 'KDOW'):
                melde('Rückfrage', a['funk'], f"Besatzung {m.group(1)}, Normtyp {a['typ']} sieht {bes} vor (bewusst? dann Ausnahmenregister)")
            m = re.search(r'Wassertank\s*\**\s*([\d.]+)\s*l', a['text'])
            if m and tank_min and zahl(m.group(1)) < tank_min:
                melde('Fehler', a['funk'], f"Wassertank {m.group(1)} l, {a['typ']} verlangt mindestens {tank_min} l")
            m = re.search(r'(\d+)\s+(?:Pressluftatmer|Atemschutzgeräte|PA)\b', a['felder'].get('Beladung', ''))
            if m and k in ATEM and int(m.group(1)) < ATEM[k]:
                melde('Rückfrage', a['funk'], f"nur {m.group(1)} Atemschutzgeräte genannt, Mindestbeladung {a['typ']}: {ATEM[k]} (weitere im Geräteraum?)")
        elif art == 'einsatz':
            for alt, (von, bis) in ALT.items():
                if typschluessel(a['typ']).startswith(alt.upper()) and bj and not (von - 2 <= bj <= bis + 2):
                    melde('Hinweis', a['funk'], f"Alte Bezeichnung {a['typ']} passt zu Baujahren etwa {von}–{bis}, nicht {bj:.0f}")
        # Maße gegen Tor/Stellplatz
        mm = masse3(a['felder'].get('Maße und Massen', '')) or masse3((nach_funk.get(a['funk']) or {}).get('l × b × h', ''))
        if mm and tor:
            if mm[1] > tor[0] - 0.4:
                melde('Fehler' if mm[1] >= tor[0] else 'Hinweis', a['funk'], f"Breite {mm[1]} m bei Tor {tor[0]} m: {(tor[0]-mm[1])/2*100:.0f} cm je Seite")
            if mm[2] > tor[1] - 0.2:
                melde('Fehler' if mm[2] >= tor[1] else 'Hinweis', a['funk'], f"Höhe {mm[2]} m bei Tor {tor[1]} m")
        if mm and stell and 'halle' in a['stellplatz'].lower():
            if mm[0] > stell[1] - 1.0:
                melde('Hinweis', a['funk'], f"Länge {mm[0]} m bei Stellplatz {stell[1]} m: wenig Raum vor/hinter dem Fahrzeug")
        # Normtyp ohne Beladung?
        if k in TYPEN and 'Beladung' not in a['felder'] and k not in ('KDOW',):
            melde('Hinweis', a['funk'], 'kein Absatz „Beladung“')
    alle_codes = set().union(*[a['codes'] for a in abs_]) if abs_ else set()
    eigene = {a['funk'] for a in abs_}   # Kennungen ohne laufende Nummer (22/51) stehen nicht in codes_aus
    ohne = [u.get('funkrufname') for u in ueb
            if u.get('funkrufname') not in eigene and not (codes_aus(u.get('funkrufname', '')) and codes_aus(u.get('funkrufname', '')) <= alle_codes)]
    for f in (ohne if art == 'einsatz' else []):
        melde('Hinweis', f, 'in der Übersicht, aber ohne eigenen Abschnitt')
    stufe = {'Fehler': 0, 'Rückfrage': 1, 'Hinweis': 2}
    bef.sort(key=lambda b: (stufe[b['stufe']], b['fahrzeug']))
    # Nulltreffer nicht als bestanden ausgeben (Befund TECH-0001, 18.12.2026)
    if art == 'zivil':   # Hof, Stadtwerke, Privatfahrzeuge: keine Funkrufnamen, Daten über Übersicht und Herstellerangaben
        status, grund = 'ausgewertet', ('' if abs_ else 'Übersicht ohne Einzelabschnitte; Fahrzeugdaten über die Herstellerangaben')
    elif not ueb and not abs_:
        status = 'nicht_ausgewertet'; grund = 'keine Übersicht mit Spalte Funkrufname und keine Abschnitte „### Funkrufname · Typ · Baujahr · Stellplatz“ erkannt; das Dokument folgt nicht dem Schema der Einsatzfahrzeuge'
    elif not ueb or not abs_:
        status = 'teilweise_ausgewertet'; grund = ('keine Übersicht mit Spalte Funkrufname: Abgleich Übersicht ↔ Abschnitt nicht möglich' if not ueb
                                                   else 'keine Abschnitte im Schema: nur die Übersicht geprüft')
    else:
        status = 'ausgewertet'; grund = ''
    z = {s: sum(b['stufe'] == s for b in bef) for s in stufe}
    z['status'] = status
    if grund: z['grund'] = grund
    return {'dokument': os.path.basename(pfad), 'art': art, 'fahrzeuge_uebersicht': len(ueb), 'abschnitte': len(abs_),
            'befunde': bef, 'zusammenfassung': z}


def geraet(typ, gegenstand):
    k = typschluessel(typ)
    t = open(os.path.join(REF, 'mindestbeladung.md'), encoding='utf-8').read()
    abschnitte = re.split(r'^## \d+\. ', t, flags=re.M)[1:]
    for ab in abschnitte:
        titel = ab.split('\n', 1)[0]
        kk = k.replace('DLK 23/12', 'DLA(K) 23-12')
        if re.search(r'(?<![A-Za-z])' + re.escape(kk) + r'(?![\w/])', titel.upper()):
            treffer = [z for z in ab.splitlines() if z.startswith('|') and gegenstand.lower() in z.lower()]
            norm = re.search(r'\*\*Beladung nach:\*\*\s*(.*)', ab)
            return {'typ': titel.strip(), 'norm': norm.group(1).strip() if norm else None, 'gegenstand': gegenstand,
                    'vorhanden': bool(treffer),
                    'zeilen': [re.sub(r'\s*\|\s*', ' | ', z.strip('| ')) for z in treffer],
                    'hinweis': None if treffer else 'Nicht in der Mindestbeladung; kann als Zusatzbeladung im Fuhrparkdokument stehen.'}
    return {'typ': typ, 'fehler': 'Typ nicht in der Mindestbeladung (ELW 1, TSF-W, StLF 10/6, MLF, LF 10, HLF 10, TLF 3000, LF 20 KatS, HLF 20, DLA(K) 23-12, RW, TLF 4000).'}


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__); sys.exit(1)
    def opt(n):
        if n in a:
            i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    out = opt('--json'); tor = opt('--tor'); st = opt('--stellplatz')
    tor = [float(x.replace(',', '.')) for x in tor.lower().split('x')] if tor else None
    st = [float(x.replace(',', '.')) for x in st.lower().split('x')] if st else None
    cmd = a[0]
    if cmd == 'pruefen':
        r = pruefen(a[1], tor, st)
    elif cmd == 'geraet':
        r = geraet(a[1], a[2])
    elif cmd == 'liste':
        _, ueb, abs_, _art = lesen(a[1])
        r = {'uebersicht': ueb, 'abschnitte': [{k: v for k, v in x.items() if k not in ('text',)} | {'felder': list(x['felder']), 'codes': sorted(x['codes'])} for x in abs_]}
    else:
        print(__doc__); sys.exit(1)
    js = json.dumps(r, ensure_ascii=False, indent=1)
    if out:
        open(out, 'w', encoding='utf-8').write(js)
        print(json.dumps(r.get('zusammenfassung', {'gespeichert': out}), ensure_ascii=False))
    else:
        print(js)


if __name__ == '__main__':
    main()
