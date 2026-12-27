#!/usr/bin/env python3
"""Stichwortnotizen der Straßen und Plätze (Firbrook).

Quellen: die Straßentabellen in Kapitel 3 der Viertel- und Ortsbände (Spalte
„Name nach“ oder „Benannt nach“), dazu Speicherufer und Litumaraplatz aus dem
Fließtext des Viertelbands Neustadt und die Plätze ST-09 und ST-57 aus dem
Gebäudeführer. Eine Straße durch mehrere Viertel bekommt eine Notiz.
Die 128 Handwerksgassen der Neustadt stehen nur als Liste im Viertelband.
Notizen mit dem Tag `handgepflegt` werden nicht überschrieben.
Aufruf: python3 strassen_notizen.py   (nach bauwerke_notizen.py und orte_notizen.py)
"""
import json, os, re, sys, glob
re._MAXCACHE = 100_000   # viele dynamische Suchmuster: nicht ständig neu übersetzen (Tempo, Ergebnis gleich; 25.12.2026)

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
STICH = os.path.join(WELT, 'Stichworte')
ZIEL = os.path.join(STICH, 'Straßen und Plätze')
sys.path.insert(0, HIER)
import bauwerke_notizen as BW

def _zellen(z):
    """Tabellenzeile in Zellen; ein geschützter Strich \\| (Link mit Anzeigetext) trennt nicht."""
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z)]


BAENDE = {'Viertelband_Neustadt': 'Neustadt', 'Viertelband_Gartenfeld': 'Gartenfeld', 'Viertelband_Fischerwiek': 'Fischerwiek',
          'Viertelband_Klosterbrunn': 'Klosterbrunn', 'Viertelband_Unterstadt': 'Unterstadt', 'Viertelband_Kirchacker': 'Kirchacker',
          'Ortsband_Glenhaven': 'Glenhaven', 'Ortsband_Neelville': 'Neelville', 'Ortsband_Candlewick': 'Candlewick'}
# aus dem Fließtext (Band, fetter Name, Ort)
PROSA = [('Viertelband_Neustadt', 'Speicherufer', 'Neustadt'), ('Viertelband_Neustadt', 'Litumaraplatz', 'Neustadt')]
PLAETZE_GF = {'ST-09': 'Hauptplatz', 'ST-57': 'Rhiannonplatz'}

clean, plain = BW.clean, BW.plain


def frontmatter(f):
    t = open(f, encoding='utf-8').read()
    return t.split('---')[1] if t.startswith('---') else ''


def tabellen(band, text):
    z = text.split('\n')
    i = next(k for k, l in enumerate(z) if l.startswith('## 3 '))
    j = next(k for k in range(i + 1, len(z)) if z[k].startswith('## '))
    k = i; out = []
    while k < j:
        if z[k].startswith('|') and k + 1 < j and z[k + 1].startswith('|---'):
            kopf = [c.strip() for c in _zellen(z[k].strip('|'))]
            if re.search(r'(Name|Benannt) nach', z[k]) and kopf[0] in ('Straße', 'Gasse', 'Name'):
                k += 2
                while k < j and z[k].startswith('|'):
                    cells = [c.strip() for c in _zellen(z[k].strip('|'))]
                    out.append(dict(zip(kopf, cells))); k += 1
                continue
        k += 1
    return out


def main():
    alle = {f[:-3]: open(os.path.join(d, f), encoding='utf-8').read() for d in (BAND, ERZ) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}
    # Personen (Name + Aliasse), Bauwerke (Adresse)
    personen = {}
    for f in sorted(glob.glob(os.path.join(STICH, 'Personen', '*', '*.md'))):
        n = os.path.basename(f)[:-3]; such = [n]
        m = re.search(r'^aliases: (\[.*\])$', frontmatter(f), re.M)
        if m: such += [a.strip().strip('"\'') for a in m.group(1)[1:-1].split(',') if len(a.strip().strip('"\'')) >= 5]
        personen[n] = such
    adressen = {}
    for f in sorted(glob.glob(os.path.join(STICH, 'Bauwerke', '*.md'))):
        m = re.search(r'^adresse: "([^"]+)"', frontmatter(f), re.M)
        if m: adressen[os.path.basename(f)[:-3]] = m.group(1)
    bauwerknamen = [os.path.basename(f)[:-3] for f in sorted(glob.glob(os.path.join(STICH, 'Bauwerke', '*.md')))]

    S = {}   # Name -> {orte, zeilen, alias}
    for band, ort in BAENDE.items():
        for r in tabellen(band, alle[band]):
            roh = list(r.values())[0]
            alias = re.findall(r'\(([^)]+)\)', roh)
            name = clean(re.sub(r'\s*\([^)]*\)', '', roh))
            if not name: continue
            s = S.setdefault(name, dict(orte=[], zeilen=[], alias=[], band=[]))
            s['orte'].append(ort); s['band'].append(band); s['alias'] += alias
            s['zeilen'].append((ort, {k: plain(v) for k, v in list(r.items())[1:]}))
    for band, name, ort in PROSA:
        m = re.search(r'^\*\*(?:Der |Das |Die )?' + name + r'\*\*,?\s*(.+)$', alle[band], re.M)
        if m:
            s = S.setdefault(name, dict(orte=[], zeilen=[], alias=[], band=[]))
            s['orte'].append(ort); s['band'].append(band)
            s['zeilen'].append((ort, {'Beschreibung': BW.erster_satz(m.group(1))}))
    gf = {e['nr']: e for e in BW.eintraege()}
    for nr, name in PLAETZE_GF.items():
        e = gf[nr]; text = '\n'.join(e['zeilen'])
        kopf = next((l for l in e['zeilen'] if re.match(r'^\*[^*]', l) and l.rstrip().endswith('*')), '')
        punkte = {}
        for l in e['zeilen']:
            m = re.match(r'^(?:- )?\*\*([^*]{2,80}?)[:.]\*\*\s*(.+)$', l) or re.match(r'^(?:- )?\*\*([^*]{2,80}?)\*\*[:.]\s*(.+)$', l)
            if m and not m.group(1).lower().startswith('adresse'): punkte[m.group(1).strip()] = BW.erster_satz(m.group(2))
        s = S.setdefault(name, dict(orte=[], zeilen=[], alias=[], band=[]))
        s['orte'].insert(0, 'Neustadt'); s['band'].insert(0, 'Gebaeudefuehrer'); s['alias'] += [nr, e['name']]
        s['kurz'] = re.sub(r'\s*·\s*Adressen? \(offen\)\s*$', '', kopf.strip('*').strip()); s['gf'] = e['kopf']
        s['zeilen'].insert(0, ('Neustadt', dict(list(punkte.items())[:12])))

    os.makedirs(ZIEL, exist_ok=True); n = 0
    for name, s in sorted(S.items()):
        orte = list(dict.fromkeys(s['orte']))
        rx = re.compile(r'(?<![\wÀ-ÿ-])' + re.escape(name) + r'(?![\wÀ-ÿ])')
        stw = []
        for ort, felder in s['zeilen']:
            pre = f'{ort}: ' if len(orte) > 1 else ''
            for k, v in felder.items():
                if v: stw.append(f'{pre}{k}: {v}')
        erstes = s['zeilen'][0][1]
        kurz = s.get('kurz') or next((v for k, v in erstes.items() if k in ('Verlauf', 'Was', 'Lage', 'Beschreibung')), '')
        verb = [o for o in orte]
        namen_nach = ' '.join(v for _, f in s['zeilen'] for k, v in f.items() if 'nach' in k)
        for p, such in sorted(personen.items()):
            if any(re.search(r'(?<![\wÀ-ÿ])' + re.escape(x) + r'(?![\wÀ-ÿ])', namen_nach) for x in such): verb.append(p)
        verb += sorted(b for b, a in adressen.items() if rx.match(a))
        verb += sorted(b for b in bauwerknamen if b.startswith(name + ' (') and b not in verb)
        fund = {}
        if s.get('gf'): fund['Gebaeudefuehrer'] = [s['gf']]
        for b, t in sorted(alle.items()):
            if b.startswith('Namensregister') or b == 'Gebaeudefuehrer' and s.get('gf'): continue
            h = None; hs = []
            for z in t.split('\n'):
                if re.match(r'^#{2,3} ', z):
                    h = clean(z.lstrip('#'))
                    if rx.search(z) and h not in hs: hs.append(h)
                    continue
                if h and rx.search(z) and h not in hs: hs.append(h)
            if hs: fund[b] = hs
        reihen = list(dict.fromkeys(s['band'] + list(fund)))
        pfad = os.path.join(ZIEL, name + '.md')
        if os.path.exists(pfad) and 'handgepflegt' in frontmatter(pfad):
            print('übersprungen (handgepflegt):', name); continue
        typ = 'platz' if re.search(r'platz|Square', name) else 'straße'
        fm = ['---', 'typ: ' + typ, 'welt: "[[Firbrook]]"', 'aliases: ' + json.dumps(list(dict.fromkeys(s['alias'])), ensure_ascii=False),
              'liegt_in: ' + json.dumps([f'[[{o}]]' for o in orte], ensure_ascii=False),
              'quelle: ' + json.dumps(list(dict.fromkeys(s['band'])), ensure_ascii=False),
              f'tags: [firbrook, stichwort, {typ}, entwurf]', '---']
        body = ['# ' + name, '', '*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*', '',
                '## Kurz', kurz, '', '## Stichworte'] + ['- ' + x for x in stw]
        body += ['', '## Verbunden mit', '- ' + ' · '.join(f'[[{v}]]' for v in dict.fromkeys(verb)), '', '## Fundstellen']
        for b in reihen:
            if b not in fund: continue
            body.append(f'- [[{b}]]'); body += [f'  - [[{b}#{h}]]' for h in fund[b][:10]]
            if len(fund[b]) > 10: body.append(f'  - … und {len(fund[b]) - 10} weitere Abschnitte')
        open(pfad, 'w', encoding='utf-8').write('\n'.join(fm + body) + '\n'); n += 1
    print(n, 'Straßen und Plätze geschrieben')


if __name__ == '__main__':
    main()
