#!/usr/bin/env python3
"""Mechanische Konsistenzprüfung einer Welt in einem Obsidian-Vault.

Aufruf:
    python3 -I konsistenz.py <vault-pfad> <welt-ordner> [--weltjahr 2026] [--ohne Werkzeuge] [--json ausgabe.json]

Liest nur. Findet Widersprüche, die sich am Text ablesen lassen; inhaltliche
Widersprüche (Rollen, Abläufe, Realismus) prüft Claude anschließend selbst.

Prüfungen:
  alter_widerspruch      dieselbe Person mit verschiedenen Altersangaben (Notizen und Bände)
  alter_geburtsjahr      Alter passt nicht zu Geburtsjahr und Weltjahr
  geburtsjahr_widerspruch  verschiedene Geburtsjahre "(*1982)" für dieselbe Person
  lebensdaten_widerspruch  verschiedene Lebens-/Amtszeiten "(1820–1891)" für denselben Namen
  zeitspanne_verkehrt    Zeitspanne, deren Ende vor dem Anfang liegt
  nummer_doppelt         Eigenschaft "nummer" (z. B. ST-07) bei mehreren Notizen
  namensvarianten        Notizen, deren Namen sich nur durch Titel, Akzente oder Schreibweise unterscheiden
  alias_mehrfach         derselbe Alias in mehreren Notizen
  typ_unbekannt          seltene typ-Werte (Tippfehler-Verdacht)
"""
import os, re, sys, json, collections, unicodedata

AUSSCHLUSS = {'.git', '.obsidian', '.trash', 'Backup', '90 Vorlagen'}
PERSONENTYPEN = {'person', 'figur'}
TITEL = r'(?:Dr\.|Prof\.|Pfarrer|Pfarrerin|Abt|Äbtissin|Bruder|Schwester|Sir|Lady|Lord|Graf|Gräfin|Fürst|Fürstin|Darth|Meister|Meisterin)\s+'
DASH = '[–-]'


def frontmatter(text):
    if not text.startswith('---'):
        return {}, text
    end = text.find('\n---', 3)
    if end < 0:
        return {}, text
    try:
        import yaml
        d = yaml.safe_load(text[3:end]) or {}
        return (d if isinstance(d, dict) else {}), text[end + 4:]
    except Exception:
        return {}, text[end + 4:]


def liste(w):
    if w is None:
        return []
    return [str(x) for x in w] if isinstance(w, list) else [str(w)]


def grundform(name):
    n = re.sub('^(' + TITEL + ')+', '', name)
    n = unicodedata.normalize('NFKD', n)
    n = ''.join(c for c in n if not unicodedata.combining(c))
    return re.sub(r'[^a-z]', '', n.lower())


def main():
    a = sys.argv[1:]
    out, weltjahr, ohne = None, None, []
    for opt in ('--json', '--weltjahr', '--ohne'):
        while opt in a:
            i = a.index(opt); v = a[i + 1]; del a[i:i + 2]
            if opt == '--json': out = v
            elif opt == '--weltjahr': weltjahr = int(v)
            else: ohne.append(v.strip('/'))
    if len(a) < 2:
        print(__doc__); sys.exit(1)
    vault, welt = os.path.abspath(a[0]), a[1].strip('/')
    wp = os.path.join(vault, welt)
    if not os.path.isdir(wp):
        sys.exit(f'Weltordner nicht gefunden: {wp}')
    ohne_pf = tuple(os.path.join(wp, o) + os.sep for o in ohne)

    texte, meta = {}, {}
    for w, ordner, files in os.walk(wp):
        ordner[:] = [o for o in ordner if o not in AUSSCHLUSS and not o.startswith('.')]
        if ohne_pf and (w + os.sep).startswith(ohne_pf):
            continue
        for f in files:
            if f.endswith('.md'):
                p = os.path.join(w, f); rel = os.path.relpath(p, vault)
                t = open(p, encoding='utf-8', errors='replace').read()
                texte[rel] = t
                meta[rel] = frontmatter(t)[0]

    if weltjahr is None:
        for t in texte.values():
            m = re.search(r'Weltjahr\D{0,15}(\d{4})', t)
            if m:
                weltjahr = int(m.group(1)); break
    erg = collections.defaultdict(list)

    # Personen und ihre Namensformen
    personen = {}
    for rel, fm in meta.items():
        if str(fm.get('typ', '')).strip() in PERSONENTYPEN:
            stem = os.path.basename(rel)[:-3]
            formen = {stem} | {x for x in liste(fm.get('aliases')) if len(x.split()) >= 2}
            personen[rel] = formen

    # Alters- und Datumsangaben im Text sammeln
    alter = collections.defaultdict(lambda: collections.defaultdict(set))   # person -> wert -> fundstellen
    geburt = collections.defaultdict(lambda: collections.defaultdict(set))
    spanne = collections.defaultdict(lambda: collections.defaultdict(set))
    formen_zu_person = {}
    for rel, formen in personen.items():
        for f in formen:
            formen_zu_person.setdefault(f, rel)
    if formen_zu_person:
        alle = sorted(formen_zu_person, key=len, reverse=True)
        muster = re.compile(r'(?<![\w])(' + '|'.join(map(re.escape, alle)) +
                            r')(?:\*\*)?\s*\((\*\s?\d{4}|\d{1,3}|\d{3,4}\s?' + DASH + r'\s?\d{3,4})[),]')
        for rel, t in texte.items():
            for m in muster.finditer(t):
                p = formen_zu_person[m.group(1)]; w = m.group(2).replace(' ', '')
                if w.startswith('*'):
                    geburt[p][int(w[1:])].add(rel)
                elif re.search(DASH, w):
                    spanne[p][w.replace('-', '–')].add(rel)
                else:
                    alter[p][int(w)].add(rel)
    for rel in personen:
        for x in liste(meta[rel].get('alter')):
            for z in re.findall(r'\d+', x):
                alter[rel][int(z)].add(rel + ' (Eigenschaft alter)')

    kurz = lambda s: sorted(s)[:6]
    for p, werte in alter.items():
        if len(werte) > 1:
            erg['alter_widerspruch'].append({'person': p, 'angaben': {str(k): kurz(v) for k, v in werte.items()}})
    if weltjahr:
        for p, gj in geburt.items():
            for jahr, stellen in gj.items():
                soll = {weltjahr - jahr, weltjahr - jahr - 1}
                falsch = {k: v for k, v in alter.get(p, {}).items() if k not in soll}
                if falsch:
                    erg['alter_geburtsjahr'].append({'person': p, 'geburtsjahr': jahr, 'weltjahr': weltjahr,
                                                     'erwartet': sorted(soll), 'gefunden': {str(k): kurz(v) for k, v in falsch.items()}})
    for p, gj in geburt.items():
        if len(gj) > 1:
            erg['geburtsjahr_widerspruch'].append({'person': p, 'angaben': {str(k): kurz(v) for k, v in gj.items()}})
    for p, sp in spanne.items():
        if len(sp) > 1:
            erg['lebensdaten_widerspruch'].append({'person': p, 'angaben': {k: kurz(v) for k, v in sp.items()}})

    # Zeitspannen mit verkehrtem Ende, in Eigenschaften
    for rel, fm in meta.items():
        for feld in ('zeit', 'wann', 'zeitpunkt'):
            for x in liste(fm.get(feld)):
                for v, b in re.findall(r'(\d{3,4})\s?' + DASH + r'\s?(\d{3,4})', x):
                    if int(b) < int(v) and len(b) == len(v):
                        erg['zeitspanne_verkehrt'].append({'notiz': rel, 'feld': feld, 'wert': x})

    # Doppelte Nummern
    num = collections.defaultdict(list)
    for rel, fm in meta.items():
        for n in liste(fm.get('nummer')):
            if n.strip():
                num[n.strip()].append(rel)
    erg['nummer_doppelt'] = [{'nummer': k, 'notizen': v} for k, v in num.items() if len(v) > 1]

    # Namensvarianten (Titel, Akzente) und Mehrfach-Aliase
    gruppen = collections.defaultdict(list)
    for rel in meta:
        gruppen[grundform(os.path.basename(rel)[:-3])].append(rel)
    erg['namensvarianten'] = [v for k, v in gruppen.items() if len(v) > 1 and len(k) > 3]
    ali = collections.defaultdict(set)
    for rel, fm in meta.items():
        for x in liste(fm.get('aliases')):
            ali[x.strip().lower()].add(rel)
    erg['alias_mehrfach'] = [{'alias': k, 'notizen': sorted(v)} for k, v in ali.items() if len(v) > 1 and k]

    # Seltene typ-Werte
    typen = collections.Counter(str(fm.get('typ')).strip() for fm in meta.values() if fm.get('typ'))
    erg['typ_unbekannt'] = [{'typ': t, 'anzahl': n, 'notizen': [r for r, fm in meta.items() if str(fm.get('typ')).strip() == t][:5]}
                            for t, n in typen.items() if n == 1]

    zus = {k: len(v) for k, v in erg.items() if v}
    zus.update({'notizen': len(texte), 'personen': len(personen), 'weltjahr': weltjahr, 'typen': dict(typen.most_common())})
    js = json.dumps({'welt': welt, 'zusammenfassung': zus, **{k: v for k, v in erg.items() if v}}, ensure_ascii=False, indent=1)
    if out:
        open(out, 'w', encoding='utf-8').write(js)
        print(json.dumps(zus, ensure_ascii=False, indent=1))
    else:
        print(js)


if __name__ == '__main__':
    main()
