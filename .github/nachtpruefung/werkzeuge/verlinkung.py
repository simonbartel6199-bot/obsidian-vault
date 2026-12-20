#!/usr/bin/env python3
"""Prüft die Verlinkung einer Welt in einem Obsidian-Vault.

Aufruf:
    python3 -I verlinkung.py <vault-pfad> <welt-ordner> [--kanon Bände] [--ohne Werkzeuge] [--json ausgabe.json]

<welt-ordner> ist relativ zum Vault, z. B. "10 Welten/Firbrook".
--kanon  Unterordner der Welt mit maßgeblichen Langtexten (Bände). Sie werden als
         Linkziele geprüft, aber nicht als Waise/Sackgasse/ohne Eigenschaften gemeldet
         und nicht nach unverlinkten Nennungen durchsucht. Mehrfach möglich.
--ohne   Unterordner der Welt, die ganz übersprungen werden (Skripte, Pläne). Mehrfach möglich.
Liest nur, schreibt nichts in den Vault. Ergebnis als JSON (stdout oder Datei).

Prüfungen:
  links_ohne_ziel        [[Link]], zu dem es weder Notiz noch Alias noch Datei gibt
  abschnitt_fehlt        [[Notiz#Abschnitt]], dessen Überschrift es nicht gibt
  waisen                 Notizen der Welt ohne eingehende Links
  sackgassen             Notizen der Welt ohne ausgehende Links
  unverlinkte_nennungen  Name oder Alias einer Notiz steht im Text, ist dort aber nicht verlinkt
  mehrdeutige_namen      gleicher Dateiname in mehreren Ordnern (Links landen zufällig)
  alias_kollisionen      Alias, der zugleich Notizname oder Alias einer anderen Notiz ist
  fehlende_eigenschaften Notizen ohne typ oder welt
"""
import os, re, sys, json, collections

AUSSCHLUSS_ORDNER = {'.git', '.obsidian', '.trash', 'Backup', '90 Vorlagen'}
MIN_NAMENSLAENGE = 4
MAX_NENNUNGEN_JE_NOTIZ = 15

LINK_RE = re.compile(r'!?\[\[([^\]\n]+?)\]\]')
HEAD_RE = re.compile(r'^#{1,6}\s+(.*?)\s*$', re.M)
CODE_RE = re.compile(r'```.*?```|`[^`\n]*`', re.S)


def frontmatter(text):
    if not text.startswith('---'):
        return {}, text
    end = text.find('\n---', 3)
    if end < 0:
        return {}, text
    roh, rest = text[3:end], text[end + 4:]
    try:
        import yaml
        daten = yaml.safe_load(roh) or {}
        if not isinstance(daten, dict):
            daten = {}
    except Exception:
        daten = {}
        for zeile in roh.splitlines():
            if ':' in zeile and not zeile.startswith(' '):
                k, _, v = zeile.partition(':')
                daten[k.strip()] = v.strip()
    return daten, rest


def als_liste(wert):
    if wert is None:
        return []
    if isinstance(wert, list):
        return [str(x) for x in wert if x is not None]
    s = str(wert).strip()
    if s.startswith('[') and s.endswith(']'):
        return [x.strip().strip('"\'') for x in s[1:-1].split(',') if x.strip()]
    return [s] if s else []


def norm_head(h):
    h = re.sub(r'\*\((?:Entwurf|offen)\)\*', '', h)
    h = h.replace('**', '').replace('*', '').replace('`', '')
    h = re.sub(r'[\[\]]', '', h)
    return re.sub(r'\s+', ' ', h).strip().lower()


def main():
    args = sys.argv[1:]
    out = None
    kanon, ohne = [], []
    for opt, ziel in (('--json', None), ('--kanon', kanon), ('--ohne', ohne)):
        while opt in args:
            i = args.index(opt)
            if ziel is None:
                out = args[i + 1]
            else:
                ziel.append(args[i + 1].strip('/'))
            del args[i:i + 2]
    if len(args) < 2:
        print(__doc__); sys.exit(1)
    vault, welt = os.path.abspath(args[0]), args[1].strip('/')
    weltpfad = os.path.join(vault, welt)
    if not os.path.isdir(weltpfad):
        sys.exit(f'Weltordner nicht gefunden: {weltpfad}')

    kanon_pf = tuple(os.path.join(welt, k) + os.sep for k in kanon)
    ohne_pf = tuple(os.path.join(welt, k) + os.sep for k in ohne)
    notizen = {}      # relpfad -> dict
    dateien = set()   # alle Nicht-md-Dateinamen (klein) und Pfade
    for wurzel, ordner, files in os.walk(vault):
        ordner[:] = [o for o in ordner if o not in AUSSCHLUSS_ORDNER and not o.startswith('.')]
        for f in files:
            rel = os.path.relpath(os.path.join(wurzel, f), vault)
            if ohne_pf and rel.startswith(ohne_pf):   # übersprungen, bleibt aber Linkziel
                dateien.add(rel.lower()); dateien.add(os.path.splitext(rel)[0].lower())
                dateien.add(os.path.splitext(f)[0].lower())
                continue
            if f.endswith('.md'):
                t = open(os.path.join(wurzel, f), encoding='utf-8', errors='replace').read()
                fm, body = frontmatter(t)
                notizen[rel] = {
                    'stem': f[:-3], 'fm': fm, 'body': body, 'text': t,
                    'aliases': als_liste(fm.get('aliases') or fm.get('alias')),
                    'welt': rel.startswith(welt + os.sep),
                    'kanon': bool(kanon_pf) and rel.startswith(kanon_pf),
                    'heads': {norm_head(h) for h in HEAD_RE.findall(body)},
                }
            else:
                dateien.add(f.lower()); dateien.add(rel.lower())
                stem = os.path.splitext(f)[0].lower()
                dateien.add(stem)

    # Namensindex: Dateiname und Aliase -> Notizen
    nach_stem = collections.defaultdict(list)
    nach_alias = collections.defaultdict(list)
    for rel, n in notizen.items():
        nach_stem[n['stem'].lower()].append(rel)
        for a in n['aliases']:
            nach_alias[a.lower()].append(rel)

    def aufloesen(ziel):
        z = ziel.strip()
        if z.lower().endswith('.md'):
            z = z[:-3]
        zl = z.lower()
        if '/' in z:
            kand = [r for r in notizen if r[:-3].lower() == zl or r[:-3].lower().endswith('/' + zl)]
            if kand:
                return kand
            return ['DATEI'] if zl in dateien or os.path.basename(zl) in dateien else []
        if zl in nach_stem:
            return nach_stem[zl]
        if zl in dateien:
            return ['DATEI']
        if zl in nach_alias:   # Obsidian löst Aliase nicht auf, Link wäre trotzdem tot
            return []
        return []

    erg = collections.defaultdict(list)
    eingehend = collections.Counter()
    ausgehend = collections.Counter()
    verlinkt_in = collections.defaultdict(set)  # quelle -> set(ziel-rel)

    for rel, n in notizen.items():
        for m in LINK_RE.finditer(n['text']):
            roh = m.group(1).split('|')[0].rstrip('\\')   # in Tabellen steht der Strich geschützt: [[Ziel\\|Text]]
            ziel, _, abschnitt = roh.partition('#')
            if not ziel.strip():           # [[#Abschnitt]] innerhalb der Notiz
                treffer = [rel]
            else:
                treffer = aufloesen(ziel)
            if not treffer:
                if n['welt']:
                    hinweis = nach_alias.get(ziel.strip().lower())
                    erg['links_ohne_ziel'].append({
                        'quelle': rel, 'link': roh,
                        'hinweis': (f'ist Alias von {", ".join(hinweis)}' if hinweis else '')})
                continue
            if treffer == ['DATEI']:
                continue
            for t in treffer:
                if t != rel:
                    eingehend[t] += 1
                    ausgehend[rel] += 1
                    verlinkt_in[rel].add(t)
            if abschnitt and n['welt']:
                kopf = abschnitt.split('^')[0]
                if kopf and norm_head(kopf) not in notizen[treffer[0]]['heads']:
                    erg['abschnitt_fehlt'].append({'quelle': rel, 'link': roh})

    for rel, n in notizen.items():
        if not n['welt'] or n['kanon']:
            continue
        if eingehend[rel] == 0:
            erg['waisen'].append(rel)
        if ausgehend[rel] == 0:
            erg['sackgassen'].append(rel)
        pflicht = ('typ',) if str(n['fm'].get('typ', '')).strip('"') == 'welt' else ('typ', 'welt')
        fehlt = [k for k in pflicht if not n['fm'].get(k)]
        if fehlt:
            erg['fehlende_eigenschaften'].append({'notiz': rel, 'fehlt': fehlt})

    for stem, rels in nach_stem.items():
        if len(rels) > 1 and any(notizen[r]['welt'] for r in rels):
            erg['mehrdeutige_namen'].append({'name': stem, 'notizen': rels})
    for a, rels in nach_alias.items():
        andere = set(nach_stem.get(a, [])) | set(rels)
        if len(andere) > 1 and any(notizen[r]['welt'] for r in andere):
            erg['alias_kollisionen'].append({'alias': a, 'notizen': sorted(andere)})

    # Unverlinkte Nennungen (nur innerhalb der Welt)
    namen = {}
    for rel, n in notizen.items():
        if not n['welt']:
            continue
        for name in [n['stem']] + n['aliases']:
            name = name.strip()
            if len(name) < MIN_NAMENSLAENGE or not name[0].isupper():
                continue
            if '_' in name or re.fullmatch(r'[A-Z]{1,4}-\d+', name):  # Banddateinamen, Kennnummern
                continue
            namen.setdefault(name, set()).add(rel)
    if namen:
        sortiert = sorted(namen, key=len, reverse=True)
        muster = re.compile(r'(?<![\w\[])(' + '|'.join(re.escape(x) for x in sortiert) + r')(?![\w\]])')
        for rel, n in notizen.items():
            if not n['welt'] or n['kanon']:
                continue
            body = CODE_RE.sub(' ', n['body'])
            body = LINK_RE.sub(lambda m: ' ' * len(m.group(0)), body)
            funde = collections.OrderedDict()
            for m in muster.finditer(body):
                ziele = namen[m.group(1)] - {rel}
                if not ziele or ziele & verlinkt_in[rel]:
                    continue
                for z in ziele:
                    funde.setdefault(z, m.group(1))
            for z, name in list(funde.items())[:MAX_NENNUNGEN_JE_NOTIZ]:
                ueber = 'name' if name == notizen[z]['stem'] else 'alias'
                sicher = ueber == 'name' or ' ' in name
                erg['unverlinkte_nennungen'].append(
                    {'notiz': rel, 'nennt': name, 'ziel': z, 'ueber': ueber, 'sicher': sicher})
        erg['unverlinkte_nennungen'].sort(key=lambda x: (not x['sicher'], x['notiz']))

    zusammenfassung = {k: len(v) for k, v in erg.items()}
    zusammenfassung['notizen_in_welt'] = sum(1 for n in notizen.values() if n['welt'])
    ergebnis = {'welt': welt, 'zusammenfassung': zusammenfassung, **erg}
    js = json.dumps(ergebnis, ensure_ascii=False, indent=1)
    if out:
        open(out, 'w', encoding='utf-8').write(js)
        print(json.dumps(zusammenfassung, ensure_ascii=False, indent=1))
    else:
        print(js)


if __name__ == '__main__':
    main()
