#!/usr/bin/env python3
"""Stichwortnotizen Natur und Landschaft (Firbrook).

- Zonen Tal, Vorland, Gebirge aus dem Natur- und Klimaband, Kapitel 2.1–2.3
- Gebirge, Gipfel, Pässe, Gewässer, Wälder und Wiesen aus dem Ortsnamenregister, Abschnitt 2–4 und 8
- Schutzgebiete aus dem Natur- und Klimaband, Kapitel 2.5
Stichworte: Felder des Registers und Sätze der Bände, in denen der Name steht
(wörtlich). Fundstellen: alle Abschnitte, in denen der Name steht.
Notizen mit dem Tag `handgepflegt` werden nicht überschrieben.
Aufruf: python3 natur_notizen.py
"""
import json, os, re, sys
re._MAXCACHE = 100_000   # viele dynamische Suchmuster: nicht ständig neu übersetzen (Tempo, Ergebnis gleich; 25.12.2026)

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
ZIEL = os.path.join(WELT, 'Stichworte', 'Natur und Landschaft')
sys.path.insert(0, HIER)
import bauwerke_notizen as BW
clean, plain, erster_satz = BW.clean, BW.plain, BW.erster_satz
NK = 'Natur-und-Klimaband'

ZONEN = [('Tal', '2.1 Tal', ['Talboden', 'Kessel'], None),
         ('Vorland', '2.2 Vorland', [], 'Tal'),
         ('Gebirge', '2.3 Gebirge', ['Silverpeaks-Gebirge'], None)]
# Register-Name -> Zonen und Orte, in denen er liegt
LAGE = {
    'Silverpeaks': ['Gebirge'], 'Salzpass': ['Gebirge'], 'Pilgrims Pass': ['Gebirge', 'Glenhaven'],
    'Firwater': ['Tal', 'Vorland'], 'Mühlkanal': ['Tal', 'Neustadt', 'Gartenfeld', 'Klosterbrunn', 'Fischerwiek'],
    'Kranichsee': ['Tal'], 'Blauer Karsee': ['Gebirge'], 'Whiterush': ['Gebirge', 'Tal'], 'Edelweißsee': ['Gebirge'],
    "Miner's Lake": ['Gebirge', 'Candlewick'], 'Glaciertarn': ['Gebirge'], 'Froschweiher': ['Tal'], 'Seerosenweiher': ['Tal'],
    'Biberweiher': ['Tal', 'Glenhaven'], 'Fallbrook': ['Gebirge', 'Tal'], 'Steinbach': ['Gebirge', 'Tal'],
    'Teapot Brook': ['Gebirge', 'Tal'], 'Fir Brook': ['Gebirge', 'Tal'], 'Glacierbrook': ['Gebirge', 'Tal'],
    # Wälder und Wiesen (Ortsnamenregister, Abschnitt 8)
    'Mönchsholz': ['Tal', 'Klosterbrunn'], 'Haselhag': ['Tal', 'Unterstadt'], 'Krähenholz': ['Tal', 'Unterstadt'],
    'Birkenhag': ['Tal', 'Unterstadt'], 'Hofholz': ['Tal', 'Kirchacker'], 'Ellernbusch': ['Tal', 'Kirchacker'],
    'Schäfersholz': ['Tal', 'Kirchacker'], 'Erlenau': ['Tal', 'Vorland'], 'Weidenau': ['Tal'],
    'Sonnenwald': ['Gebirge'], 'Schattenwald': ['Gebirge'], 'Lärchenwald': ['Gebirge'], 'Rabenwald': ['Gebirge'],
    'Sturmwald': ['Gebirge'], 'Ulfsholz': ['Gebirge', 'Vorland'], 'Mönchswald am Pilgrims Pass': ['Gebirge'],
    'Kranichwiese': ['Tal'], 'Krokuswiese': ['Tal', 'Fischerwiek'], 'Sonnwendwiese': ['Tal', 'Unterstadt'],
    'Hirtenwiese': ['Tal', 'Kirchacker'], 'Säumerwiese': ['Tal', 'Gartenfeld'], 'Bleichwiese': ['Tal', 'Klosterbrunn'],
    'Gärtnerwiese': ['Tal', 'Gartenfeld'],
}
SCHUTZ = [  # Name, fetter Anfang im Band, Aliasse
    ('Nationalpark', 'Nationalpark.', []),
    ('Naturschutzgebiete', 'Naturschutzgebiete.', ['Naturschutzgebiet']),
    ('Landschaftsschutzgebiet', 'Landschaftsschutzgebiet.', []),
    ('Natura 2000', 'Natura 2000.', ['FFH-Gebiet', 'Vogelschutzgebiet']),
    ('Biosphärenreservat', 'Biosphärenreservat.', ['UNESCO-Biosphärenreservat']),
]


def abschnitt(text, titel):
    z = text.split('\n')
    i = next(k for k, l in enumerate(z) if l.startswith('### ') and clean(l[4:]).startswith(titel))
    j = next((k for k in range(i + 1, len(z)) if re.match(r'^#{2,3} ', z[k])), len(z))
    return z[i + 1:j]


def saetze(text):
    out = []
    for z in text.split('\n'):
        if z.startswith('#') or z.startswith('|---'): continue
        z = plain(z).strip().lstrip('-> ').strip()
        if z.startswith('|'): continue
        out += [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-ZÄÖÜ„])', z) if s.strip()]
    return out


def fundstellen(alle, rx):
    fund = {}
    for b, t in sorted(alle.items()):
        if b.startswith('Namensregister'): continue
        h = None; hs = []
        for z in t.split('\n'):
            if re.match(r'^#{2,3} ', z):
                h = clean(z.lstrip('#'))
                if rx.search(z) and h not in hs: hs.append(h)
                continue
            if h and rx.search(z) and h not in hs: hs.append(h)
        if hs: fund[b] = hs
    return fund


def schreibe(name, typ, alias, liegt, quelle, kurz, stw, verb, fund, reihen, koord=None):
    pfad = os.path.join(ZIEL, name + '.md')
    if os.path.exists(pfad) and 'handgepflegt' in open(pfad, encoding='utf-8').read().split('---')[1]:
        print('übersprungen (handgepflegt):', name); return
    fm = ['---', 'typ: ' + typ, 'welt: "[[Firbrook]]"', 'aliases: ' + json.dumps(alias, ensure_ascii=False),
          'liegt_in: ' + json.dumps([f'[[{o}]]' for o in liegt], ensure_ascii=False),
          'quelle: ' + json.dumps(quelle, ensure_ascii=False)] + ([f'koordinaten: "{koord}"'] if koord else []) + [f'tags: [firbrook, stichwort, {typ}, entwurf]', '---']
    body = ['# ' + name, '', '*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*', '',
            '## Kurz', kurz, '', '## Stichworte'] + ['- ' + s for s in stw]
    if verb: body += ['', '## Verbunden mit'] + ['- ' + v for v in verb]
    body += ['', '## Fundstellen']
    for b in list(dict.fromkeys(reihen + list(fund))):
        if b not in fund: continue
        body.append(f'- [[{b}]]'); body += [f'  - [[{b}#{h}]]' for h in fund[b][:10]]
        if len(fund[b]) > 10: body.append(f'  - … und {len(fund[b]) - 10} weitere Abschnitte')
    open(pfad, 'w', encoding='utf-8').write('\n'.join(fm + body) + '\n')


def main():
    alle = {f[:-3]: open(os.path.join(d, f), encoding='utf-8').read() for d in (BAND, ERZ) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}
    os.makedirs(ZIEL, exist_ok=True); n = 0
    # Register
    reg = []
    for z in alle['Ortsnamenregister'].split('\n'):
        m = re.match(r'^\| \*\*\**([^*|]+?)\**\*\* \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \|$', z)
        if m and clean(m.group(1)) in LAGE: reg.append([clean(m.group(1))] + [plain(c).strip() for c in m.groups()[1:]])
    gipfel = []
    for z in alle['Ortsnamenregister'].split('\n'):
        m = re.match(r'^\| \*\*\**([^*|]+?)\**\*\* \| ([^|]*) \| ([^|]*) \| (Gipfel[^|]*) \| ([^|]*) \| ([^|]*) \|$', z)
        if m: gipfel.append(clean(m.group(1))); LAGE.setdefault(clean(m.group(1)), ['Gebirge']); reg.append([clean(m.group(1))] + [plain(c).strip() for c in m.groups()[1:]])
    zonen_inhalt = {'Tal': [], 'Vorland': [], 'Gebirge': []}
    for name, gael, bed, art, lage, fs in reg:
        rx = re.compile(r'(?<![\wÀ-ÿ])(?<!Antenne )' + re.escape(name) + r'(?![\wÀ-ÿ])')
        stw = [f'gälisch: {gael.strip("*")}'] + ([f'Bedeutung: {bed}'] if bed and bed != '—' else []) + [f'Art: {art}', f'Lage: {lage}']
        for b in (NK,):
            stw += [s for s in saetze(alle[b]) if rx.search(s) and len(s) < 350][:4]
        stw = list(dict.fromkeys(stw))
        liegt = LAGE[name]
        for zn in liegt:
            if zn in zonen_inhalt: zonen_inhalt[zn].append(name)
        typ = 'wiese' if 'iese' in art.split(',')[0] else 'wald' if re.search(r'[Ww]ald|Wäldchen', art.split(';')[0]) else 'gipfel' if art.startswith('Gipfel') else 'pass' if art.startswith('Pass') else 'gebirge' if art == 'Gebirge' else 'gewässer'
        fund = fundstellen(alle, rx)
        alias = [gael.strip('*')] if gael.strip('*') != name else []
        if name == 'Fir Brook': alias = [x + ' (Bach)' for x in alias]   # der gälische Name gehört als Alias der Stadt; Ausnahmenregister 07.12.2026
        verb = [' · '.join(f'[[{o}]]' for o in liegt)]
        if name == 'Silverpeaks': verb.append('Gipfel: ' + ' · '.join(f'[[{g}]]' for g in gipfel))
        schreibe(name, typ, alias, liegt, ['Ortsnamenregister', NK], f'{art} · {lage}', stw, verb, fund, ['Ortsnamenregister', NK]); n += 1
    # Landschaften (Ortsnamenregister, Abschnitt 0): das Tal und seine Teile
    LAND_LAGE = {'Firglen': ['Firbrook'], 'Sommerweiden': ['Firglen', 'Tal'], 'Sonnenfenster': ['Firglen'], 'Warmes Land': ['Firglen', 'Vorland']}
    land = []
    for z in alle['Ortsnamenregister'].split('\n'):
        m = re.match(r'^\| \*\*([^*|]+?)\*\* \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \|$', z)
        if m and clean(m.group(1)) in LAND_LAGE: land.append([clean(m.group(1))] + [plain(c).strip() for c in m.groups()[1:]])
    for name, gael, bed, art, lage, fs in land:
        rx = re.compile(r'(?<![\wÀ-ÿ])(?<!Antenne )(' + re.escape(name) + '|' + re.escape(gael.strip('*')) + r')(?![\wÀ-ÿ])')
        stw = [f'gälisch: {gael.strip("*")}', f'Bedeutung: {bed}', f'Art: {art}', f'Lage: {lage}']
        for b in ('Geschichtsbuch', 'Stadtbuch', NK):
            stw += [s for s in saetze(alle[b]) if rx.search(s) and len(s) < 350][:3]
        stw = list(dict.fromkeys(stw))
        liegt = LAND_LAGE[name]
        for zn in liegt:
            if zn in zonen_inhalt: zonen_inhalt[zn].append(name)
        verb = [' · '.join(f'[[{o}]]' for o in liegt)]
        if name == 'Firglen': verb.append('Teile: ' + ' · '.join(f'[[{x[0]}]]' for x in land if x[0] != 'Firglen'))
        schreibe(name, 'landschaft', [gael.strip('*')], liegt, ['Ortsnamenregister', 'Geschichtsbuch'], f'{art.split(";")[0]} · {lage}',
                 stw, verb, fundstellen(alle, rx), ['Ortsnamenregister', 'Geschichtsbuch']); n += 1
    # Zonen
    for name, titel, alias, ober in ZONEN:
        zeilen = abschnitt(alle[NK], titel)
        stw = []; kurz = ''
        for l in zeilen:
            m = re.match(r'^\*\*([^*]{2,80}?)[.:]?\*\*[,.:]?\s*(.+)$', l)
            if not m: continue
            s = erster_satz(m.group(2))
            if not kurz: kurz = clean(m.group(1)) + ', ' + s; continue
            stw.append(f'{clean(m.group(1))}: {s}')
        verb = []
        if ober: verb.append(f'liegt in [[{ober}]]')
        if name == 'Tal': verb.append('Teilzone: [[Vorland]]')
        if zonen_inhalt[name]: verb.append('Landschaft: ' + ' · '.join(f'[[{x}]]' for x in zonen_inhalt[name]))
        verb.append('Schutz: ' + ' · '.join(f'[[{s[0]}]]' for s in SCHUTZ))
        rx = re.compile(r'^' + re.escape(titel) + r'|(?<![\wÀ-ÿ])' + name + r'(?![\wÀ-ÿ])')
        fund = {NK: [h for h in [clean(l.lstrip('#')) for l in alle[NK].split('\n') if re.match(r'^#{2,3} ', l)]
                     if h.startswith(titel) or re.search(r'\b' + name + r'\b', h)]}
        schreibe(name, 'zone', alias, [ober] if ober else ['Firbrook'], [NK], kurz, stw[:12], verb, fund, [NK]); n += 1
    # Schutzgebiete
    nk = alle[NK].split('\n')
    for name, anfang, alias in SCHUTZ:
        l = next(x for x in nk if x.startswith('**' + anfang + '**'))
        rest = plain(l[len(anfang) + 4:]).strip()
        satz = [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-ZÄÖÜ„])', rest) if s.strip()]
        stw = [s for s in satz[1:6] if not s.endswith(':')]
        k = nk.index(l) + 1
        while k < len(nk) and (nk[k].startswith('- **') or nk[k].startswith('|') or not nk[k].strip()):
            m = re.match(r'^- \*\*([^*]+)\*\* \(([^)]+)\)', nk[k])
            if m: stw.append(f'{m.group(1)} ({m.group(2)})')
            m = re.match(r'^\| ([A-Z][^|]+?) \| (ca\. [^|]+) \|', nk[k])
            if m and 'Zone' not in m.group(1): stw.append(f'{m.group(1)}: {m.group(2)}')
            k += 1
        rx = re.compile(r'(?<![\wÀ-ÿ])(' + '|'.join(re.escape(a) for a in [name] + alias) + r')')
        fund = fundstellen(alle, rx)
        schreibe(name, 'schutzgebiet', alias, ['Tal', 'Vorland', 'Gebirge'], [NK], satz[0] if satz else '', stw,
                 ['[[Tal]] · [[Vorland]] · [[Gebirge]]'], fund, [NK]); n += 1
    print(n, 'Notizen Natur und Landschaft')


if __name__ == '__main__':
    main()
