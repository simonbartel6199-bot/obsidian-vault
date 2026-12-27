#!/usr/bin/env python3
"""Schreibt die Übersichtsnotiz Firbrook.md und die Übersichten (.base) der Welt.

Der Steckbrief kommt wörtlich aus dem Stadtbuch, Kapitel 1. Bände, Orte,
Epochen und die Zahlen der Stichwortnotizen werden aus dem Vault gelesen.
Aufruf: python3 hub_notiz.py   (als letztes Skript)
"""
import os, re, glob

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
STICH = os.path.join(WELT, 'Stichworte')
PFAD = '10 Welten/Firbrook II'

GRUPPEN = [
    ('Rahmen und Stadt', ['Rahmenfestlegung', 'Stadtbuch', 'Gesellschaftsstruktur', 'Vorbildband']),
    ('Viertel und Dörfer', ['Viertelband_Neustadt', 'Viertelband_Unterstadt', 'Viertelband_Kirchacker', 'Viertelband_Gartenfeld', 'Viertelband_Fischerwiek',
                            'Viertelband_Klosterbrunn', 'Ortsband_Glenhaven', 'Ortsband_Neelville', 'Ortsband_Candlewick']),
    ('Menschen', ['Buch_der_Menschen_Firbrook', 'Buch_der_Menschen_Doerfer', 'Personenband_Feuerwehr']),
    ('Bauwerke', ['Gebaeudefuehrer', 'Bauwerksbuch_Kathedrale', 'Bauwerksbuch_Burg', 'Bauwerksbuch_Kloster', 'Bauwerksbuch_Rennstrecke',
                  'Dienstgebaeudebuch_Feuerwache']),
    ('Organisationen und Themen', ['Organisationsband_Stadtverwaltung', 'Organisationsband_Feuerwehr', 'Organisationsband_Rettungsdienst',
                                   'Fuhrparkdokument_Feuerwehr', 'Fuhrparkdokument_Rettungsdienst', 'Organisationsband_Stadtwerke', 'Fuhrparkdokument_Stadtwerke', 'Themenband_Nahverkehr', 'Themenband_Infrastruktur', 'Themenband_Bildung', 'Themenband_Kitas', 'Themenband_Behoerden', 'Organisationsband_Polizei', 'Organisationsband_Bergwacht', 'Organisationsband_Bergbahnen', 'Organisationsband_Rennstrecke']),
    ('Vereine', ['Vereinsbuch_Fussball', 'Vereinsbuch_Handball', 'Ligenband']),
    ('Geschichte und Natur', ['Geschichtsbuch', 'Natur-und-Klimaband']),
    ('Register', ['Namensregister_neutral', 'Ortsnamenregister', 'Zahlenregister', 'Terminregister', 'Ausnahmenregister']),
]
VIERTEL = ['Neustadt', 'Unterstadt', 'Kirchacker', 'Gartenfeld', 'Fischerwiek', 'Klosterbrunn']
DOERFER = ['Glenhaven', 'Neelville', 'Candlewick']
BASES = {
    'Personen': ('person', ['file.name', 'aliases', 'alter', 'viertel', 'organisation']),
    'Bauwerke': ('bauwerk', ['file.name', 'nummer', 'stufe', 'liegt_in', 'zeit', 'adresse']),
    'Ereignisse': ('ereignis', ['file.name', 'zeit', 'aliases']),
    'Feste und Bräuche': ('stichwort', ['file.name', 'wann', 'aliases']),
    'Straßen und Plätze': ('stichwort', ['file.name', 'liegt_in', 'aliases']),
}


def plain(t):
    return t.replace('**', '').replace('*(Entwurf)*', '').replace('*(offen)*', '').strip()


def main():
    sb = open(os.path.join(BAND, 'Stadtbuch.md'), encoding='utf-8').read()
    feld = {}
    for l in sb.split('\n'):
        m = re.match(r'^\| \*\*([^*]+)\*\* \| (.+) \|$', l)
        if m and m.group(1) not in feld: feld[m.group(1)] = plain(m.group(2))
    baende = {f[:-3] for f in sorted(os.listdir(BAND)) if f.endswith('.md')}
    zahl = {d: len(sorted(glob.glob(os.path.join(STICH, d, '**', '*.md'), recursive=True))) for d in sorted(os.listdir(STICH))}
    epochen = sorted(glob.glob(os.path.join(STICH, 'Ereignisse', '*(Epoche).md')),
                     key=lambda f: int(re.search(r'^kapitel: (\d+)', open(f, encoding='utf-8').read(), re.M).group(1)))
    z = ['---', 'typ: welt', 'dokumentart: abgeleitet', "aliases: [\"Allt a' Ghiuthais\", Weihnachtsstadt, Weihnachtstadt]", 'tags: [welt, firbrook]', '---',
         '# Firbrook', '',
         '*Übersicht der Welt. Maßgeblich sind die Bände im Ordner `Bände/`; die Stichwortnotizen führen nur zu ihnen hin.*', '',
         '## Steckbrief']
    for k in ('Name', 'Einwohner', 'Lage', 'Höhe über dem Meer', 'Gründung', 'Gliederung', 'Durchschnittsalter'):
        if k in feld: z.append(f'- **{k}:** {feld[k]}')
    z += ['', '*Aus dem [[Stadtbuch#Steckbrief]].*', '', '## Orte',
          '- **Viertel:** ' + ' · '.join(f'[[{v}]]' for v in VIERTEL),
          '- **Dörfer:** ' + ' · '.join(f'[[{d}]]' for d in DOERFER),
          '- **Landschaft:** [[Tal]] · [[Vorland]] · [[Gebirge]] · [[Silverpeaks]] · [[Firwater]] · [[Mühlkanal]] · [[Kranichsee]]',
          '- **Wahrzeichen:** [[Kathedrale St. Nikolaus (Neustadt)]] · [[Burg (Unterstadt)]] · [[Kloster (Klosterbrunn)]] · [[Hauptplatz]] · [[Stadion (Kirchacker)]] · [[Arena (Unterstadt)]]',
          '', '## Geschichte in Epochen']
    z += [f'{i}. [[{os.path.basename(f)[:-3]}]]' for i, f in enumerate(epochen, 1)]
    z += ['', '## Organisationen und Vereine']
    for d in ('Organisationen', 'Vereine und Ligen'):
        n = sorted(os.path.basename(f)[:-3] for f in sorted(glob.glob(os.path.join(STICH, d, '*.md'))))
        z.append(f'- **{d}:** ' + ' · '.join(f'[[{x}]]' for x in n))
    z += ['', '## Stichwortnotizen', '| Ordner | Notizen | Übersicht |', '|---|---|---|']
    for d, n in zahl.items():
        b = f'![[{d}.base]]'.replace('![[', '[[') if d in BASES else ''
        z.append(f'| `Stichworte/{d}` | {n} | {b} |')
    z += ['', '## Bände']
    for titel, liste in GRUPPEN:
        da = [b for b in liste if b in baende]
        if da: z.append(f'- **{titel}:** ' + ' · '.join(f'[[{b}]]' for b in da))
    rest = sorted(baende - {b for _, l in GRUPPEN for b in l})
    if rest: z.append('- **Weitere:** ' + ' · '.join(f'[[{b}]]' for b in rest))
    erz = sorted(f[:-3] for f in sorted(os.listdir(ERZ)) if f.endswith('.md')) if os.path.isdir(ERZ) else []
    if erz: z += ['', '## Erzählgrundlagen', '- ' + ' · '.join(f'[[{b}]]' for b in erz)]
    arbeit = sorted(os.path.basename(f)[:-3] for f in sorted(glob.glob(os.path.join(WELT, 'Arbeitsdokumente', '*.md'))))
    if arbeit: z += ['', '## Arbeitsdokumente'] + ['- ' + ' · '.join(f'[[{a}]]' for a in arbeit)]
    plaene = sorted(os.path.basename(f) for f in sorted(glob.glob(os.path.join(WELT, 'Plaene', '*.svg'))))
    z += ['', '## Pläne'] + [f'- [[{PFAD}/Plaene/{p}|{p[:-4]}]]' for p in plaene]
    z += ['- Burg und Rennstrecke: `Plaene/Burg/`, `Plaene/Rennstrecke/`', '',
          '## Werkzeuge', f'- [[{PFAD}/Werkzeuge/README|README der Werkzeuge und Reihenfolge der Skripte]]', '']
    open(os.path.join(WELT, 'Firbrook.md'), 'w', encoding='utf-8').write('\n'.join(z))
    for name, (tag, spalten) in BASES.items():
        ordner = 'Personen' if name == 'Personen' else name
        b = ['filters:', '  and:', f'    - file.inFolder("{PFAD}/Stichworte/{ordner}")',
             'views:', '  - type: table', f'    name: {name}', '    order:'] + [f'      - {s}' for s in spalten]
        vorlage = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ansichten', name + '.base')
        # Übersichten mit mehreren Ansichten (Personen, 25.12.2026) stehen als Vorlage in Werkzeuge/ansichten/
        text = open(vorlage, encoding='utf-8').read() if os.path.exists(vorlage) else '\n'.join(b) + '\n'
        open(os.path.join(WELT, name + '.base'), 'w', encoding='utf-8').write(text)
    print('Firbrook.md und', len(BASES), 'Übersichten geschrieben')


if __name__ == '__main__':
    main()
