#!/usr/bin/env python3
"""Kanonabgleich: vergleicht abgeleitete Notizen mit ihren Quellbänden und verlinkte Dokumente miteinander.

  abgleich.py <vault> [<bereich>] [--json <datei>]

<bereich> ist relativ zum Vault, z. B. "10 Welten/Firbrook"; ohne Angabe wird "10 Welten" geprüft.
Liest nur, schreibt nichts in den Vault. Ergebnis als JSON (stdout oder Datei).

Die bestehenden Werkzeuge prüfen jedes Dokument für sich (Alter, Namen, Links, Registersummen).
Dieses Werkzeug prüft die Beziehung zwischen zwei Dokumenten. Grundlage ist der Vertrag, den die
Stichwortnotizen selbst nennen: "Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht."
Derselbe Vertrag gilt für die Vollprofile und ihre Hausbücher.

Prüfungen:
  quelle_unbekannt         Stichwortnotiz nennt eine Quelle, zu der es in der Welt kein Dokument gibt
  zahl_nicht_belegt          Zahl mit Einheit in einer Stichwortnotiz, die in keiner ihrer Quellen steht
  wohnsitz_nicht_im_haus   Vollprofil nennt einen Wohnsitz, das verlinkte Hausbuch nennt die Person nicht,
                           oder das verlinkte Hausbuch gibt es nicht
  quelle_fehlt             Stichwortnotiz ohne Eigenschaft quelle

Die Prüfungen sind Kandidaten, keine Urteile: eine Zahl kann in der Notiz bewusst abgeleitet oder gerundet
sein, ein zitierter Band bewusst noch nicht geschrieben. Jeder Befund nennt Fundstelle und Quellen, damit
die Prüfung am Text nachvollziehbar bleibt.
"""
import glob
import json
import os
import re
import sys
import unicodedata

AUSSCHLUSS = {'.git', '.obsidian', '.trash', 'Backup', '90 Vorlagen', 'Werkzeuge', '__pycache__'}
ZAHL = re.compile(r'(?<![\w.,-])(\d{1,3}(?:\.\d{3})+|\d+(?:,\d+)?)\s*'
                  r'(Einwohner\w*|Personen|Mitglieder\w*|Prozent|Kilometer|km|Hektar|'
                  r'Euro|€|Tonnen|%)\b')
JAHR = re.compile(r'^(1[5-9]\d\d|20[0-4]\d)$')
QUELLE = re.compile(r'^quelle:\s*(.*)$', re.M)
WOHNORT = re.compile(r'^\|\s*\*\*Wohnort\*\*\s*\|([^|\n]*)\|', re.M)


def norm(s):
    s = unicodedata.normalize('NFKD', s.lower().replace('ß', 'ss'))
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def zahl(wert):
    v = wert.replace('.', '').replace(',', '.')
    try:
        return float(v)
    except ValueError:
        return None


def dateien(vault, bereich):
    wurzel = os.path.join(vault, bereich)
    for root, dirs, files in os.walk(wurzel):
        dirs[:] = sorted(d for d in dirs if d not in AUSSCHLUSS and not d.startswith('.'))
        for f in sorted(files):
            if f.endswith('.md'):
                yield os.path.join(root, f)


def index(vault, bereich):
    """normalisierter Dateiname -> Pfad, für die Auflösung der Eigenschaft quelle."""
    out = {}
    for p in dateien(vault, bereich):
        out.setdefault(norm(os.path.splitext(os.path.basename(p))[0]), p)
    return out


def quellen(text):
    m = QUELLE.search(text)
    if not m:
        return None
    roh = m.group(1).strip().strip('[]')
    return [x.strip().strip('"\'') for x in re.split(r',', roh) if x.strip().strip('"\'')]


def main():
    a = sys.argv[1:]
    aus = None
    if '--json' in a:
        i = a.index('--json')
        aus = a[i + 1]
        del a[i:i + 2]
    if not a:
        print(__doc__)
        sys.exit(1)
    vault = os.path.abspath(a[0])
    bereich = a[1].strip('/') if len(a) > 1 else '10 Welten'
    if not os.path.isdir(os.path.join(vault, bereich)):
        sys.exit(f'Bereich nicht gefunden: {bereich}')

    befund = {k: [] for k in ('quelle_unbekannt', 'quelle_fehlt', 'zahl_nicht_belegt', 'wohnsitz_nicht_im_haus')}
    dok = index(vault, bereich)
    texte = {}
    for p in dateien(vault, bereich):
        rel = os.path.relpath(p, vault).replace(os.sep, '/')
        texte[rel] = open(p, encoding='utf-8', errors='replace').read()

    for rel, text in texte.items():
        # Stichwortnotizen gegen ihre Quellbände
        if '/Stichworte/' in '/' + rel:
            qn = quellen(text)
            if qn is None:
                befund['quelle_fehlt'].append({'notiz': rel, 'text': 'Stichwortnotiz ohne Eigenschaft quelle'})
            else:
                pfade, offen = [], []
                for q in qn:
                    ziel = dok.get(norm(q))
                    (pfade.append(ziel) if ziel else offen.append(q))
                for q in offen:
                    befund['quelle_unbekannt'].append({
                        'notiz': rel, 'quelle': q,
                        'text': f'Quelle „{q}“ – kein Dokument dieses Namens in der Welt'})
                if pfade:
                    queltext = '\n'.join(texte.get(os.path.relpath(z, vault).replace(os.sep, '/'), '') for z in pfade)
                    werte = {zahl(m.group(1)) for m in ZAHL.finditer(queltext)}
                    werte.discard(None)
                    gesehen = set()
                    for m in ZAHL.finditer(text):
                        wert = zahl(m.group(1))
                        if wert is None or JAHR.match(m.group(1)) or m.group(1) in gesehen:
                            continue
                        # Maßangaben wie „24 × 24 km“ nicht als Einzelzahl lesen
                        if re.search(r'[×x]\s*$', text[max(0, m.start() - 4):m.start()]):
                            continue
                        if wert < 10 and ',' not in m.group(1):
                            continue
                        gesehen.add(m.group(1))
                        if wert in werte:
                            continue
                        befund['zahl_nicht_belegt'].append({
                            'notiz': rel, 'zahl': m.group(0),
                            'text': f'{m.group(0)} – diese Zahl steht in keiner der genannten Quellen'})

        # Vollprofile gegen das Hausbuch ihres Wohnsitzes
        if os.path.basename(rel).startswith('Vollprofil_'):
            name = os.path.basename(rel)[len('Vollprofil_'):-3].replace('_', ' ')
            m = WOHNORT.search(text)
            if not m:
                continue
            for zielname in re.findall(r'\[\[([^\]|#]+)', m.group(1)):
                ziel = dok.get(norm(zielname))
                if not ziel:
                    befund['wohnsitz_nicht_im_haus'].append({
                        'notiz': rel, 'ziel': zielname,
                        'text': f'Wohnort verweist auf „{zielname}“, das es nicht gibt'})
                    continue
                haustext = texte.get(os.path.relpath(ziel, vault).replace(os.sep, '/'), '')
                if norm(name) in norm(haustext) or norm(name.split()[0]) in norm(haustext):
                    continue
                befund['wohnsitz_nicht_im_haus'].append({
                    'notiz': rel, 'ziel': os.path.basename(ziel)[:-3],
                    'text': f'{name} wohnt laut Profil in {os.path.basename(ziel)[:-3]}, '
                            f'dort steht der Name aber nicht'})

    for liste in befund.values():
        liste.sort(key=lambda x: x['notiz'])
    zus = {k: len(v) for k, v in befund.items() if v}
    zus.update({'bereich': bereich, 'stichwortnotizen': sum(1 for r in texte if '/Stichworte/' in '/' + r),
                'dokumente': len(dok)})
    ergebnis = {'bereich': bereich, 'zusammenfassung': zus, **{k: v for k, v in befund.items() if v}}
    js = json.dumps(ergebnis, ensure_ascii=False, indent=1)
    if aus:
        open(aus, 'w', encoding='utf-8').write(js)
        print(json.dumps(zus, ensure_ascii=False, indent=1))
    else:
        print(js)


if __name__ == '__main__':
    main()
