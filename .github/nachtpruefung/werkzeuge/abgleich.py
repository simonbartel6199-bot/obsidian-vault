#!/usr/bin/env python3
"""Kanonabgleich: vergleicht abgeleitete Dokumente einer Welt mit ihren Quellen.

  abgleich.py <vault> <bereich> [--json <datei>]

Grundlage ist der Satz der Stichwortnotizen: „Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht
dort steht.“ Quellen einer Notiz sind die Eigenschaft „quelle“ und die Links unter „## Fundstellen“.

  quelle_fehlt             Stichwortnotiz ohne Eigenschaft quelle
  quelle_unbekannt         die Eigenschaft quelle nennt ein Dokument, das es nicht gibt
  zahl_nicht_belegt        Zahl mit Einheit, die mit dieser Einheit in keiner Quelle der Notiz steht
  wohnsitz_nicht_im_haus   Wohnort im Vollprofil nennt ein Haus, dessen Haus- oder Wohnungsbuch die Person nicht kennt

Kandidaten, keine Urteile: Eine Zahl kann bewusst gerundet sein. Ganze Zahlen unter 10 zählen nicht,
Jahre auch nicht (das Alter prüft konsistenz.py). „geprueft“
nennt je Prüfung, wie viele Stellen angesehen wurden. Liest nur.
Übernommen aus dem Kanonabgleich von Perplexity (17.12.2026) und erweitert.
"""
import json, os, re, sys, unicodedata

AUSSCHLUSS = {'Backup', '90 Vorlagen', 'Werkzeuge', '__pycache__'}
EINHEIT = {'einwohner': 'einwohner', 'personen': 'personen', 'mitglieder': 'mitglieder', 'prozent': '%', '%': '%',
           'kilometer': 'km', 'km': 'km', 'hektar': 'ha', 'ha': 'ha', 'euro': '€', '€': '€', 'tonnen': 't',
           'm': 'm', 'meter': 'm', 'cm': 'cm', 'm²': 'm²', 'minuten': 'min', 'stunden': 'h', 'uhr': 'uhr', 'plätze': 'plätze',
           'plätzen': 'plätze', 'sitzplätze': 'plätze', 'sitzplätzen': 'plätze', 'liter': 'l', 'ps': 'ps', 'kw': 'kw', 'kg': 'kg',
           'grad': 'grad', 'beschäftigte': 'beschäftigte', 'beschäftigten': 'beschäftigte', 'wohnungen': 'wohnungen',
           'häuser': 'häuser', 'häusern': 'häuser', 'tiere': 'tiere', 'kühe': 'kühe'}
ZAHL = re.compile(r'(?<![\w.,-])(\d{1,3}(?:\.\d{3})+|\d+(?:,\d+)?)\s*('
                  + '|'.join(sorted(map(re.escape, EINHEIT), key=len, reverse=True)) + r')(?![\w²³/])', re.I)


def norm(s):
    s = unicodedata.normalize('NFKD', s.lower().replace('ß', 'ss'))
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def umlaut(s):
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue')):
        s = s.replace(a, b).replace(a.upper(), b.capitalize())
    return norm(s)


def zahlen(text):
    """[(Zeile, Fundtext, (Wert, Einheit))]; Fettdruck stört nicht, Maßangaben „24 × 24 km“ zählen nicht einzeln."""
    out, kopf = [], text.startswith('---')
    for nr, z in enumerate(text.splitlines(), 1):
        if kopf:  # Eigenschaften (Koordinaten, Höhe aus der Karte) gehören nicht zum Text
            kopf = nr == 1 or z.strip() != '---'
            continue
        z = z.replace('*', '').replace('\u00a0', ' ')
        for m in ZAHL.finditer(z):
            if re.search(r'[×x]\s*$', z[:m.start()]):
                continue
            out.append((nr, m.group(0), (float(m.group(1).replace('.', '').replace(',', '.')), EINHEIT[m.group(2).lower()])))
    return out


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
    namen = ('quelle_fehlt', 'quelle_unbekannt', 'zahl_nicht_belegt', 'wohnsitz_nicht_im_haus')
    bef, n = {k: [] for k in namen}, dict.fromkeys(namen, 0)
    texte, index = {}, {}
    for root, dirs, files in os.walk(wurzel):
        dirs[:] = sorted(d for d in dirs if d not in AUSSCHLUSS and not d.startswith('.'))
        for f in sorted(files):
            if f.endswith('.md'):
                p = os.path.join(root, f)
                texte[p] = open(p, encoding='utf-8', errors='replace').read()
                index.setdefault(norm(f[:-3]), p)
                index.setdefault(umlaut(f[:-3]), p)
    finde = lambda q: index.get(norm(q)) or index.get(umlaut(q))
    werte = {}

    for p, t in texte.items():
        dok = os.path.basename(p)[:-3]
        if os.sep + 'Stichworte' + os.sep in p:
            n['quelle_fehlt'] += 1
            m = re.search(r'^quelle:[ \t]*(.*(?:\n[ \t]*- .*)*)', t, re.M)
            qn = [re.sub(r'^\[\[|\]\]$', '', x.strip(' -"\'')).split('|')[0].split('#')[0]
                  for x in re.split(r',|\n', re.sub(r'^\[(?!\[)|(?<!\])\]$', '', m.group(1).strip()))] if m else []
            qn = [q for q in qn if q]
            if not qn:
                bef['quelle_fehlt'].append({'dokument': dok, 'befund': 'Stichwortnotiz ohne Quelle'})
            quellen = set()
            for q in qn:
                n['quelle_unbekannt'] += 1
                z = finde(q)
                if z:
                    quellen.add(z)
                else:
                    bef['quelle_unbekannt'].append({'dokument': dok, 'befund': f'Quelle „{q}“ gibt es nicht'})
            fund = t.split('## Fundstellen', 1)[1].split('\n## ')[0] if '## Fundstellen' in t else ''
            quellen |= {finde(q) for q in re.findall(r'\[\[([^\]|#]+)', fund)} - {None, p}
            belegt = set()
            for q in quellen:
                if q not in werte:
                    werte[q] = {w for _, _, w in zahlen(texte[q])}
                belegt |= werte[q]
            gemeldet = set()
            if quellen:
                for nr, fundtext, w in zahlen(t):
                    if w[0] < 10 and w[0] == int(w[0]):
                        continue
                    n['zahl_nicht_belegt'] += 1
                    if w not in belegt and w not in gemeldet:
                        gemeldet.add(w)
                        bef['zahl_nicht_belegt'].append({'dokument': dok, 'zeile': nr, 'befund': f'„{fundtext}“ steht in keiner Quelle der Notiz'})
        if dok.startswith('Vollprofil_'):
            m = re.search(r'^\|\s*\*\*Wohnort\*\*\s*\|((?:\[\[[^\]]*\]\]|[^|\n])*)\|', t, re.M)
            if not m:
                continue
            nr, ort = t[:m.start()].count('\n') + 1, m.group(1)
            ziele = re.findall(r'\[\[([^\]|#]+)', ort)
            if not ziele:  # ohne Link: Haus- oder Wohnungsbuch, dessen Name im Wohnort steht
                ziele = [os.path.basename(q)[:-3] for q in texte
                         if re.match(r'(Haus|Wohnungs)buch_', os.path.basename(q))
                         and umlaut(os.path.basename(q)[:-3].split('_', 1)[1]) in umlaut(ort)]
            vorname = dok[len('Vollprofil_'):].split('_')[0]
            for ziel in ziele:
                n['wohnsitz_nicht_im_haus'] += 1
                z = finde(ziel)
                if not z:
                    bef['wohnsitz_nicht_im_haus'].append({'dokument': dok, 'zeile': nr, 'befund': f'Wohnort verweist auf „{ziel}“, das es nicht gibt'})
                elif norm(vorname) not in {norm(w) for w in re.findall(r'\w+', texte[z])} | {norm(w[:-1]) for w in re.findall(r'\w+s\b', texte[z])}:
                    bef['wohnsitz_nicht_im_haus'].append({'dokument': dok, 'zeile': nr, 'befund': f'{vorname} kommt in {ziel} nicht vor'})

    js = json.dumps({'geprueft': n, **bef}, ensure_ascii=False, indent=1)
    open(aus, 'w', encoding='utf-8').write(js) if aus else print(js)


if __name__ == '__main__':
    main()
