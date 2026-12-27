#!/usr/bin/env python3
"""Stichwortnotizen der Bauwerke (Firbrook) aus dem Gebäudeführer.

Je Eintrag (ST-, DK-, DV-, BS-) eine Notiz in Stichworte/Bauwerke/.
Name: Name im Gebäudeführer mit Ort in Klammern, außer der Ort steht schon im
Namen (Regel von Simon, 02.12.2026). Plätze (PLAETZE) kommen später in den
Ordner Straßen und Plätze und werden hier übersprungen.
Kurz ist die Kopfzeile des Eintrags, die Stichworte sind die fett
ausgezeichneten Punkte des Eintrags mit ihrem ersten Satz, wörtlich.
Schreibt zusätzlich bauwerke.json (Nummer -> Notizname) für die anderen Skripte.
Notizen mit dem Tag `handgepflegt` werden nicht überschrieben.
Aufruf: python3 bauwerke_notizen.py
"""
import json, os, re, sys, glob
re._MAXCACHE = 100_000   # viele dynamische Suchmuster: nicht ständig neu übersetzen (Tempo, Ergebnis gleich; 25.12.2026)

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
STICH = os.path.join(WELT, 'Stichworte')
ZIEL = os.path.join(STICH, 'Bauwerke')
sys.path.insert(0, HIER)

PLAETZE = {'ST-09', 'ST-57'}
# Ort für Einträge außerhalb der Ortslage (Zonen des Natur- und Klimabands)
AUSSEN = {'ST-44': 'Tal', 'ST-45': 'Tal', 'ST-46': 'Gebirge', 'ST-47': 'Gebirge', 'ST-48': 'Gebirge',
          'ST-49': 'Gebirge', 'ST-50': 'Gebirge', 'ST-51': 'Gebirge', 'ST-52': 'Gebirge'}
ABSCHNITT_ORT = {'Neustadt (Altstadt)': 'Neustadt', 'Gartenfeld': 'Gartenfeld', 'Fischerwiek': 'Fischerwiek',
                 'Klosterbrunn': 'Klosterbrunn', 'Unterstadt': 'Unterstadt', 'Kirchacker': 'Kirchacker'}
TEIL_ORT = {'2': 'Glenhaven', '3': 'Neelville', '4': 'Candlewick'}
BAUWERKSBUCH = {'ST-07': 'Bauwerksbuch_Kathedrale', 'ST-30': 'Bauwerksbuch_Kloster', 'ST-34': 'Bauwerksbuch_Burg',
                'ST-44': 'Bauwerksbuch_Rennstrecke', 'ST-42': 'Dienstgebaeudebuch_Feuerwache'}
ORGANISATION = {
    'ST-08': ['Stadtverwaltung Firbrook'], 'ST-14': ['Stadtverwaltung Firbrook'], 'ST-62': ['Stadtverwaltung Firbrook'],
    'ST-07': ["Bistum Allt a' Ghiuthais"], 'ST-30': ['Abtei St. Johannes', 'Isla-Hochschule'], 'ST-27': ['Agatha-MacCorquodale-Schulen'],
    'ST-37': ['Polizeiinspektion'], 'ST-42': ['Freiwillige Feuerwehr der Stadt'], 'ST-53': ['Freiwillige Feuerwehr der Stadt'],
    'ST-55': ['Rettungsdienst der Stadt'], 'ST-41': ['Firbrook Athletic 1900'], 'ST-64': ['Firbrook Athletic 1900'],
    'ST-35': ['Firbrook HK'], 'ST-23': ['Firbrooker Verkehrsbetriebe'], 'ST-46': ['Firbrooker Verkehrsbetriebe'],
    'ST-61': ['Firbrooker Verkehrsbetriebe'], 'ST-11': ['Stadtwerke'], 'ST-45': ['Stadtwerke'],
    'DK-04': ['Freiwillige Feuerwehr Glenhaven'], 'DV-04': ['Freiwillige Feuerwehr Neelville'],
    'BS-05': ['Freiwillige Feuerwehr Candlewick'], 'ST-52': ['Bergwacht'],
}
ZUSATZ_ALIAS = {'ST-56': ['Monument der Schlacht']}  # benannter Ort im Geschichtsbuch, Anhang
STUFE = {'A': 'A', 'B': 'B', 'C': 'C', 'E': 'E (Ensemble)', 'G': 'G (eigenes Buch)'}


def clean(h):
    h = re.sub(r'\s*\*\((?:Entwurf|offen)\)\*', '', h)
    return h.replace('**', '').replace('*', '').strip()


def plain(t):
    return t.replace('**', '').replace('*(Entwurf)*', '').replace('*(offen)*', '')


ABK = ('ca', 'z. B', 'Nr', 'St', 'Dr', 'u. a', 'bzw', 'v. Chr', 'n. Chr', 'Jh', 'evtl', 'd. h', 'u', 'a', 'B', 'Kap', 'S')


def erster_satz(t):
    t = plain(t).strip()
    s = t
    for m in re.finditer(r'[.!?](?=\s+[A-ZÄÖÜ„]|$)', t):
        vor = t[:m.start()]
        if m.group() == '.' and (any(vor.endswith(' ' + a) or vor == a for a in ABK) or re.search(r'\d$', vor)):
            continue
        s = t[:m.end()]; break
    return s if len(s) <= 260 else s[:s.rfind(' ', 0, 250)] + ' …'


def eintraege():
    zeilen = open(os.path.join(BAND, 'Gebaeudefuehrer.md'), encoding='utf-8').read().split('\n')
    abschnitt = teil = None; cur = None; out = []
    for z in zeilen:
        m = re.match(r'^# Teil (\d)', z)
        if m: teil = m.group(1)
        if z.startswith('## '): abschnitt = clean(z[3:])
        m = re.match(r'^### ((?:ST|DK|DV|BS)-\d+) · (.+?) · \*\*([A-Z])\*\*', z)
        if m:
            cur = dict(nr=m.group(1), name=m.group(2).strip(), stufe=m.group(3), kopf=clean(z[4:]),
                       abschnitt=abschnitt, teil=teil, zeilen=[]); out.append(cur); continue
        if cur is not None and (z.startswith('### ') or z.startswith('## ') or z.startswith('# ')):
            cur = None
        if cur is not None: cur['zeilen'].append(z)
    return out


def ort_von(e):
    if e['nr'] in AUSSEN: return AUSSEN[e['nr']]
    if e['teil'] in TEIL_ORT: return TEIL_ORT[e['teil']]
    return ABSCHNITT_ORT.get(e['abschnitt'], 'Firbrook')


def notizname(e, ort):
    return e['name'] if ort in e['name'] else f"{e['name']} ({ort})"


def personen_namen():
    """Notizname -> Suchbegriffe (Name und Aliasse aus dem Kopf der Notiz)."""
    namen = {}
    for f in sorted(glob.glob(os.path.join(STICH, 'Personen', '*', '*.md'))):
        n = os.path.basename(f)[:-3]
        such = [n]
        m = re.search(r'^aliases: (\[.*\])$', open(f, encoding='utf-8').read(), re.M)
        if m:
            liste = [a.strip().strip('"\'') for a in m.group(1)[1:-1].split(',')]
            such += [a for a in liste if len(a) >= 5 and a[:1].isupper()]
        namen[n] = [s for s in such if len(s) >= 4]
    return namen


def main():
    E = eintraege()
    personen = personen_namen()
    tabelle = {}
    for e in E:
        ort = ort_von(e)
        tabelle[e['nr']] = notizname(e, ort) if e['nr'] not in PLAETZE else None
    json.dump({k: v for k, v in tabelle.items() if v}, open(os.path.join(HIER, 'bauwerke.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    alle = {f[:-3]: open(os.path.join(d, f), encoding='utf-8').read() for d in (BAND, ERZ) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}
    os.makedirs(ZIEL, exist_ok=True); n = 0; fehler = 0
    for e in E:
        if e['nr'] in PLAETZE: continue
        ort = ort_von(e); name = tabelle[e['nr']]
        text = '\n'.join(e['zeilen'])
        kopfzeile = next((l for l in e['zeilen'] if re.match(r'^\*[^*]', l) and l.rstrip().endswith('*')
                          and not re.match(r'^\*(Bauwerksbuch|Dienstgebäudebuch)', l)), '')
        kurz = re.sub(r'\s*·\s*Adressen? \(offen\)\s*$', '', kopfzeile.strip('*').strip())
        zeit = re.search(r'(?:^|· )Baujahre? ([^·]+)', kurz) or re.match(r'(\d[^·]+)', kurz)
        zeit = zeit.group(1).strip() if zeit else ''
        adr = re.search(r'\*\*Adresse:\*\*\s*([^*\n]+)', text); adr = adr.group(1).strip() if adr else ''
        # Stichworte: fett ausgezeichnete Punkte mit erstem Satz
        stw = []
        for l in e['zeilen']:
            m = re.match(r'^(?:- )?\*\*([^*]{2,80}?)[:.]\*\*\s*(.+)$', l) or re.match(r'^(?:- )?\*\*([^*]{2,80}?)\*\*[:.]\s*(.+)$', l)
            if not m: continue
            label, rest = m.group(1).strip(), m.group(2)
            if label.lower().startswith('adresse'): continue
            s = erster_satz(rest)
            if s.rstrip(' …') not in plain(text): fehler += 1; print('FEHLT', e['nr'], s[:60])
            stw.append(f'{label}: {s}')
        stw = stw[:14]
        # Verbunden mit
        verb = [ort] + ORGANISATION.get(e['nr'], [])
        for p in sorted(personen):
            if p not in verb and any(re.search(r'(?<![\wÀ-ÿ])' + re.escape(s) + r'(?![\wÀ-ÿ])', plain(text)) for s in personen[p]):
                verb.append(p)
        andere = [tabelle[x] for x in dict.fromkeys(re.findall(r'\b((?:ST|DK|DV|BS)-\d+)\b', text))
                  if x != e['nr'] and tabelle.get(x)]
        verb += [a for a in andere if a not in verb]
        # Fundstellen
        fund = {'Gebaeudefuehrer': [e['kopf']]}
        if e['nr'] in BAUWERKSBUCH: fund[BAUWERKSBUCH[e['nr']]] = []
        rx = re.compile(r'\b' + re.escape(e['nr']) + r'\b')
        for b, t in sorted(alle.items()):
            if b == 'Gebaeudefuehrer' or b.startswith('Namensregister'): continue
            h = None; hs = fund.get(b, [])
            for z in t.split('\n'):
                if re.match(r'^#{2,3} ', z): h = clean(z.lstrip('#')); continue
                if h and rx.search(z) and h not in hs: hs.append(h)
            if hs or b in fund: fund[b] = hs
        quelle = ['Gebaeudefuehrer'] + ([BAUWERKSBUCH[e['nr']]] if e['nr'] in BAUWERKSBUCH else [])
        pfad = os.path.join(ZIEL, name + '.md')
        if os.path.exists(pfad) and 'handgepflegt' in open(pfad, encoding='utf-8').read().split('---')[1]:
            print('übersprungen (handgepflegt):', name); continue
        alias = [e['nr']] + ([e['name']] if e['name'] != name and sum(x['name'] == e['name'] for x in E) == 1 else [])
        alias += ZUSATZ_ALIAS.get(e['nr'], [])
        fm = ['---', 'typ: bauwerk', 'welt: "[[Firbrook]]"', 'aliases: ' + json.dumps(alias, ensure_ascii=False),
              f'liegt_in: "[[{ort}]]"', 'nummer: ' + e['nr'], 'stufe: ' + STUFE[e['stufe']],
              *(['zeit: "' + zeit + '"'] if zeit else []), *(['adresse: "' + adr + '"'] if adr else []),
              'quelle: ' + json.dumps(quelle, ensure_ascii=False),
              'tags: [firbrook, stichwort, bauwerk' + (', ensemble' if e['stufe'] == 'E' else '') + ', entwurf]', '---']
        body = ['# ' + name, '',
                '*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*', '',
                '## Kurz', kurz or e['name'], '', '## Stichworte'] + ['- ' + s for s in stw]
        body += ['', '## Verbunden mit', '- ' + ' · '.join('[[' + v + ']]' for v in verb), '', '## Fundstellen']
        for b in ['Gebaeudefuehrer'] + [x for x in fund if x != 'Gebaeudefuehrer']:
            body.append(f'- [[{b}]]')
            body += [f'  - [[{b}#{h}]]' for h in fund[b][:10]]
            if len(fund[b]) > 10: body.append(f'  - … und {len(fund[b]) - 10} weitere Abschnitte')
        open(pfad, 'w', encoding='utf-8').write('\n'.join(fm + body) + '\n'); n += 1
    print(n, 'Bauwerke geschrieben,', fehler, 'Stichworte nicht wörtlich gefunden')
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
