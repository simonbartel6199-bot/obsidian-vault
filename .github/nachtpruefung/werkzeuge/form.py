#!/usr/bin/env python3
"""Formprüfung: Form der Kanondokumente einer Welt und Klartext-Verweise (Kennungen, Bauwerksbücher).

  form.py <vault> <bereich> [--json <datei>]

<bereich> ist relativ zum Vault, z. B. "10 Welten/Firbrook". Liest nur.

  tabelle_zeile_abweichend   Tabellenzeile mit anderer Spaltenzahl als der Kopf
  zaun_offen                 Codezaun ohne Gegenstück – der Rest des Dokuments gilt als Code
  abschnitt_nummer_doppelt   gleiche Abschnittsnummer zweimal unter demselben Elternabschnitt
  kennung_unbekannt          Kennung (ST-07, DK-01 …), die der Gebäudeführer nicht vergibt
  bauwerk_abschnitt_fehlt    „BWB <Bauwerk> <Nummer>“ nennt ein Buch oder einen Abschnitt, den es nicht gibt

Pipes in Wikilinks und maskierte Pipes trennen keine Spalten; Tabellen und Überschriften in Codeblöcken zählen
nicht. „geprueft“ nennt je Prüfung, wie viele Stellen angesehen wurden: 0 heißt, dass nichts geprüft wurde.
Übernommen aus der Formprüfung von Perplexity (17.12.2026) und erweitert.
"""
import json, os, re, sys

AUSSCHLUSS = {'Backup', '90 Vorlagen', 'Werkzeuge', '__pycache__'}
FENCE = re.compile(r'^\s*```')
TABSEP = re.compile(r'^\|[\s:|-]+\|?\s*$')
HEAD = re.compile(r'^(#{1,6})\s+(.*?)\s*$')
KENN = re.compile(r'\b([A-Z]{2,3})-(\d{2})\b')
BWB = re.compile(r'\bBWB ([A-ZÄÖÜ][\wäöüß-]*)(?: (\d+(?:\.\d+)*)(?![\w.]*\d))?')


def dateien(wurzel):
    for root, dirs, files in os.walk(wurzel):
        dirs[:] = sorted(d for d in dirs if d not in AUSSCHLUSS and not d.startswith('.'))
        for f in sorted(files):
            if f.endswith('.md'):
                yield os.path.join(root, f)


def lesen(p):
    return open(p, encoding='utf-8', errors='replace').read()


def spalten(z):
    z = re.sub(r'!?\[\[[^\]\n]*?\]\]', 'L', z.replace('\\|', ' ')).strip()
    return len(z.strip('|').split('|')) if z.strip('|') else z.count('|') - 1


def zeilen_ohne_code(text):
    """(Zeilennummer, Zeile) außerhalb von Codeblöcken; leere Zeile statt Codeinhalt."""
    code = False
    for nr, z in enumerate(text.splitlines(), 1):
        if FENCE.match(z):
            code = not code
            yield nr, ''
        else:
            yield nr, '' if code else z


def main():
    a = sys.argv[1:]
    aus = None
    if '--json' in a:
        i = a.index('--json'); aus = a[i + 1]; del a[i:i + 2]
    if len(a) != 2:
        sys.exit(__doc__)
    wurzel = os.path.join(os.path.abspath(a[0]), a[1].strip('/'))
    if not os.path.isdir(wurzel):
        sys.exit(f'Bereich nicht gefunden: {a[1]}')
    namen = ('tabelle_zeile_abweichend', 'zaun_offen', 'abschnitt_nummer_doppelt', 'kennung_unbekannt', 'bauwerk_abschnitt_fehlt')
    bef, n = {k: [] for k in namen}, dict.fromkeys(namen, 0)

    texte = {p: lesen(p) for p in dateien(wurzel)}
    ids, buecher = set(), {}
    for p, t in texte.items():
        b = os.path.basename(p)[:-3]
        if b == 'Gebaeudefuehrer':
            ids |= {m.group(0) for z in t.splitlines() if HEAD.match(z) for m in KENN.finditer(z)}
        if b.startswith('Bauwerksbuch_'):
            buecher[b] = set(re.findall(r'^#{2,6}\s+(\d+(?:\.\d+)*)\b', t, re.M))
    praefixe = {i.split('-')[0] for i in ids}

    for p, t in texte.items():
        dok = os.path.basename(p)[:-3]
        melde = lambda k, nr, befund, **x: bef[k].append({'dokument': dok, 'zeile': nr, **x, 'befund': befund})
        zaeune = [i for i, z in enumerate(t.splitlines(), 1) if FENCE.match(z)]
        n['zaun_offen'] += len(zaeune)
        if len(zaeune) % 2:
            melde('zaun_offen', zaeune[-1], f'{len(zaeune)} Codezäune, einer ist nicht geschlossen')
        zs = list(zeilen_ohne_code(t))
        breite, stapel, gesehen, kenn = None, [], {}, set()
        for i, (nr, z) in enumerate(zs):
            if z.startswith('|'):
                if breite is None:
                    if i + 1 < len(zs) and TABSEP.match(zs[i + 1][1]):
                        breite = spalten(z)
                elif not TABSEP.match(z):
                    n['tabelle_zeile_abweichend'] += 1
                    if spalten(z) != breite:
                        melde('tabelle_zeile_abweichend', nr, f'{spalten(z)} statt {breite} Spalten: {z[:140]}')
            else:
                breite = None
            m = HEAD.match(z)
            if m:
                ebene, titel = len(m.group(1)), m.group(2)
                while stapel and stapel[-1][0] >= ebene:
                    stapel.pop()
                eltern = ' / '.join(x for _, x in stapel)
                num = re.match(r'(\d+(?:\.\d+)*)\s', titel)
                if num:
                    n['abschnitt_nummer_doppelt'] += 1
                    k = (eltern, num.group(1))
                    if k in gesehen:
                        melde('abschnitt_nummer_doppelt', nr, f'Abschnitt {k[1]} steht schon in Zeile {gesehen[k]}' + (f' (unter {eltern})' if eltern else ''))
                    gesehen.setdefault(k, nr)
                stapel.append((ebene, re.sub(r'[*`]', '', titel)))
            for m in KENN.finditer(z):
                if m.group(1) in praefixe:
                    n['kennung_unbekannt'] += 1
                    if m.group(0) not in ids and m.group(0) not in kenn:
                        kenn.add(m.group(0))
                        melde('kennung_unbekannt', nr, 'im Gebäudeführer nicht vergeben', nummer=m.group(0))
            for m in BWB.finditer(z):
                n['bauwerk_abschnitt_fehlt'] += 1
                buch = 'Bauwerksbuch_' + m.group(1)
                if buch not in buecher:
                    melde('bauwerk_abschnitt_fehlt', nr, f'„{m.group(0)}“: {buch} gibt es nicht')
                elif m.group(2) and buecher[buch] and m.group(2) not in buecher[buch]:
                    melde('bauwerk_abschnitt_fehlt', nr, f'„{m.group(0)}“: Abschnitt {m.group(2)} fehlt in {buch}')

    js = json.dumps({'geprueft': n, **bef}, ensure_ascii=False, indent=1)
    open(aus, 'w', encoding='utf-8').write(js) if aus else print(js)


if __name__ == '__main__':
    main()
