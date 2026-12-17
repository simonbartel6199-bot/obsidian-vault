#!/usr/bin/env python3
"""Formprüfung: prüft die Form der Kanondokumente und die Klartext-Verweise zwischen ihnen.

  form.py <vault> [<bereich>] [--ohne <ordner>] [--json <datei>]

<bereich> ist relativ zum Vault, z. B. "10 Welten/Firbrook"; ohne Angabe wird "10 Welten" geprüft.
Liest nur, schreibt nichts in den Vault. Ergebnis als JSON (stdout oder Datei).

Prüfungen (die bestehenden Werkzeuge prüfen Inhalte, Namen, Alter und Wikilinks; diese hier prüfen
die Form und die zweite Art von Verweisen, die Klartext-Fundstellen):
  tabelle_zeile_abweichend   Tabellenzeile mit anderer Zellenzahl als der Kopf der Tabelle
  zaun_offen                 ungerade Anzahl Code-Fences – der Rest des Dokuments gilt als Code
  abschnitt_nummer_doppelt   gleiche Abschnittsnummer zweimal unter demselben Elternabschnitt
  kennung_unbekannt          Kennung (ST-07, BS-02, DK-…, DV-…) zitiert, aber im Gebäudeführer nicht definiert
  bauwerk_abschnitt_fehlt    Fundstelle "BWB <Bauwerk> <Nummer>" nennt ein Abschnitt oder Bauwerksbuch, das es nicht gibt

Pipes in Wikilinks ([[Ziel|Anzeige]]) zählen nicht als Spaltentrenner; ohne diese Maskierung entstehen
Fehlalarme. Dokumente ohne nummerierte Überschriften werden bei Abschnittsprüfungen übersprungen, nicht
als Fehler gemeldet. Die Prüfungen sagen nichts über den Inhalt; sie melden Form und Verweise.
"""
import json
import os
import re
import sys

AUSSCHLUSS = {'.git', '.obsidian', '.trash', 'Backup', '90 Vorlagen', 'Werkzeuge', '__pycache__'}
LINK = re.compile(r'!?\[\[[^\]\n]*?\]\]')
ESCAPED = '\x00'
FENCE = re.compile(r'^\s*```')
TABSEP = re.compile(r'^\|[\s:|-]+\|?\s*$')
HEAD = re.compile(r'^(#{1,6})\s+(.*?)\s*$')

KENNUNG = re.compile(r'\b(ST|BS|DK|DV)-\d{2}\b')
BWB = re.compile(r'\bBWB ([A-ZÄÖÜ][\wäöüß-]*)(?: ([A-ZÄÖÜ][\wäöüß-]*))? (\d+(?:\.\d+)+)\b')


def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss'))


def dateien(vault, bereich, ohne):
    wurzel = os.path.join(vault, bereich)
    ohne_pf = tuple(os.path.join(wurzel, o) + os.sep for o in ohne)
    for root, dirs, files in os.walk(wurzel):
        dirs[:] = sorted(d for d in dirs if d not in AUSSCHLUSS and not d.startswith('.'))
        if ohne_pf and (root + os.sep).startswith(ohne_pf):
            continue
        for f in sorted(files):
            if f.endswith('.md'):
                yield os.path.join(root, f)


def zellen(zeile):
    """Zellenzahl einer Tabellenzeile; Pipes in Wikilinks und maskierte Pipes zählen nicht."""
    z = LINK.sub('L', zeile.replace('\\|', ESCAPED))
    return z.count('|')


def tabellen_und_fences(rel, text, befund):
    zeilen = text.splitlines()
    offen = sum(1 for z in zeilen if FENCE.match(z))
    if offen % 2:
        befund['zaun_offen'].append({'notiz': rel, 'fences': offen,
                                     'text': f'{offen} Code-Fences – eine ist nicht geschlossen'})
    i = 0
    while i < len(zeilen):
        if zeilen[i].startswith('|') and i + 1 < len(zeilen) and TABSEP.match(zeilen[i + 1]):
            breite = zellen(zeilen[i])
            j = i + 2
            while j < len(zeilen) and zeilen[j].startswith('|'):
                if zellen(zeilen[j]) != breite:
                    befund['tabelle_zeile_abweichend'].append({
                        'notiz': rel, 'zeile': j + 1, 'kopf': breite, 'zeile_zellen': zellen(zeilen[j]),
                        'text': zeilen[j][:160]})
                j += 1
            i = j
        else:
            i += 1


def ueberschriften(rel, text, befund):
    """Doppelte Abschnittsnummer unter demselben Elternabschnitt."""
    stapel = []          # [(ebene, titel)]
    gesehen = {}
    for nr, zeile in enumerate(text.splitlines(), 1):
        m = HEAD.match(zeile)
        if not m:
            continue
        ebene, titel = len(m.group(1)), m.group(2)
        while stapel and stapel[-1][0] >= ebene:
            stapel.pop()
        eltern = ' / '.join(t for _, t in stapel)
        nummer = re.match(r'(\d+(?:\.\d+)*)\s', titel)
        if nummer:
            schluessel = (eltern, nummer.group(1))
            if schluessel in gesehen:
                befund['abschnitt_nummer_doppelt'].append({
                    'notiz': rel, 'zeile': nr, 'nummer': nummer.group(1),
                    'eltern': eltern or '(oben)',
                    'text': f'Abschnitt {nummer.group(1)} steht zweimal unter {eltern or "dem Dokumentanfang"} '
                            f'(zuerst Zeile {gesehen[schluessel]})'})
            else:
                gesehen[schluessel] = nr
        stapel.append((ebene, re.sub(r'[*`]', '', titel)))


def kennungen_definiert(vault, bereich):
    """Kennungen, die im Gebäudeführer als Überschrift stehen (### ST-07 · …)."""
    ids = set()
    for p in dateien(vault, bereich, []):
        if os.path.basename(p) != 'Gebaeudefuehrer.md':
            continue
        for zeile in open(p, encoding='utf-8', errors='replace'):
            if HEAD.match(zeile):
                ids.update(m.group(0) for m in KENNUNG.finditer(zeile))
    return ids


def abschnitte_bauwerke(vault, bereich):
    """Nummerierte Überschriften je Bauwerksbuch; None, wenn ein Buch nicht nummeriert ist."""
    out = {}
    for p in dateien(vault, bereich, []):
        name = os.path.basename(p)
        if not name.startswith('Bauwerksbuch_'):
            continue
        text = open(p, encoding='utf-8', errors='replace').read()
        nummern = set(re.findall(r'^#{2,6}\s+(\d+(?:\.\d+)*)\b', text, re.M))
        out[name[:-3]] = nummern or None
    return out


def main():
    a = sys.argv[1:]
    aus, ohne = None, []
    for opt in ('--json', '--ohne'):
        while opt in a:
            i = a.index(opt)
            if opt == '--json':
                aus = a[i + 1]
            else:
                ohne.append(a[i + 1].strip('/'))
            del a[i:i + 2]
    if not a:
        print(__doc__)
        sys.exit(1)
    vault = os.path.abspath(a[0])
    bereich = a[1].strip('/') if len(a) > 1 else '10 Welten'
    if not os.path.isdir(os.path.join(vault, bereich)):
        sys.exit(f'Bereich nicht gefunden: {bereich}')

    befund = {k: [] for k in ('tabelle_zeile_abweichend', 'zaun_offen', 'abschnitt_nummer_doppelt',
                              'kennung_unbekannt', 'bauwerk_abschnitt_fehlt')}
    ids = kennungen_definiert(vault, bereich)
    bauwerke = abschnitte_bauwerke(vault, bereich)

    for p in dateien(vault, bereich, ohne):
        rel = os.path.relpath(p, vault).replace(os.sep, '/')
        text = open(p, encoding='utf-8', errors='replace').read()
        tabellen_und_fences(rel, text, befund)
        ueberschriften(rel, text, befund)

        for m in KENNUNG.finditer(text):
            if m.group(0) not in ids and ids:
                befund['kennung_unbekannt'].append({'notiz': rel, 'kennung': m.group(0),
                                                    'text': f'{m.group(0)} zitiert, im Gebäudeführer nicht definiert'})

        for m in BWB.finditer(text):
            buch = 'Bauwerksbuch_' + m.group(1)
            nummer = m.group(3)
            if buch not in bauwerke:
                befund['bauwerk_abschnitt_fehlt'].append({'notiz': rel, 'fundstelle': m.group(0),
                                                          'text': f'{m.group(0)} – {buch} gibt es nicht'})
            elif bauwerke[buch] is not None and nummer not in bauwerke[buch]:
                befund['bauwerk_abschnitt_fehlt'].append({
                    'notiz': rel, 'fundstelle': m.group(0),
                    'text': f'{m.group(0)} – Abschnitt {nummer} fehlt in {buch}'})

    for liste in befund.values():
        liste.sort(key=lambda x: (x['notiz'], x.get('zeile', 0)))
    zus = {k: len(v) for k, v in befund.items() if v}
    zus.update({'bereich': bereich, 'kennungen': len(ids), 'bauwerksbuecher': len(bauwerke)})
    ergebnis = {'bereich': bereich, 'zusammenfassung': zus, **{k: v for k, v in befund.items() if v}}
    js = json.dumps(ergebnis, ensure_ascii=False, indent=1)
    if aus:
        open(aus, 'w', encoding='utf-8').write(js)
        print(json.dumps(zus, ensure_ascii=False, indent=1))
    else:
        print(js)


if __name__ == '__main__':
    main()
