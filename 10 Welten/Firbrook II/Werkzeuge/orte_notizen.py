#!/usr/bin/env python3
"""Stichwortnotizen der Stadtteile und Dörfer (Firbrook).

Je Viertel- oder Ortsband eine Notiz in Stichworte/Stadtteile und Orte/.
Kurz: die Prägung (fetter Satz in Kapitel 1) und der Satz „Was das bedeutet“.
Stichworte: die Zeilen des Steckbriefs in Kapitel 1 mit ihrem ersten Satz, wörtlich.
Verbunden mit: angrenzende Viertel, Bauwerke und Organisationen dort.
Personen: alle Personennotizen, deren Feld `viertel` auf den Ort zeigt.
Fundstellen: alle Kapitel des eigenen Bands, dazu Abschnitte anderer Bände,
deren Überschrift den Ort nennt.
Notizen mit dem Tag `handgepflegt` werden nicht überschrieben.
Aufruf: python3 orte_notizen.py   (nach bauwerke_notizen.py, teilorte_notizen.py und strassen_notizen.py)
"""
import json, os, re, sys, glob

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
STICH = os.path.join(WELT, 'Stichworte')
ZIEL = os.path.join(STICH, 'Stadtteile und Orte')

ORTE = [  # Name, Band, typ
    ('Neustadt', 'Viertelband_Neustadt', 'viertel'), ('Gartenfeld', 'Viertelband_Gartenfeld', 'viertel'),
    ('Fischerwiek', 'Viertelband_Fischerwiek', 'viertel'), ('Klosterbrunn', 'Viertelband_Klosterbrunn', 'viertel'),
    ('Unterstadt', 'Viertelband_Unterstadt', 'viertel'), ('Kirchacker', 'Viertelband_Kirchacker', 'viertel'),
    ('Glenhaven', 'Ortsband_Glenhaven', 'dorf'), ('Neelville', 'Ortsband_Neelville', 'dorf'),
    ('Candlewick', 'Ortsband_Candlewick', 'dorf'),
]
NAMEN = [o[0] for o in ORTE]
WEG = {'Zuständigkeiten', 'Anbindung', 'Grenzen'}   # zu lang für Stichworte; stehen im Band


def clean(h):
    h = re.sub(r'\s*\*\((?:Entwurf|offen)\)\*', '', h)
    return h.replace('**', '').replace('*', '').strip()


def plain(t):
    return t.replace('**', '').replace('*(Entwurf)*', '').replace('*(offen)*', '')


ABK = ('ca', 'z. B', 'Nr', 'St', 'Dr', 'u. a', 'bzw', 'v. Chr', 'n. Chr', 'Jh', 'd. h', 'Kap', 'GF', 'v', 'n')


def erster_satz(t):
    t = plain(t).strip(); s = t
    for m in re.finditer(r'[.!?;](?=\s+[A-ZÄÖÜ„]|$)', t):
        vor = t[:m.start()]
        if m.group() == '.' and (any(vor.endswith(' ' + a) or vor == a for a in ABK) or re.search(r'\d$', vor)):
            continue
        s = t[:m.end()].rstrip(';'); break
    return s if len(s) <= 300 else s[:s.rfind(' ', 0, 290)] + ' …'


def frontmatter(f):
    t = open(f, encoding='utf-8').read()
    return t.split('---')[1] if t.startswith('---') else ''


def main():
    personen = {}
    for f in sorted(glob.glob(os.path.join(STICH, 'Personen', '*', '*.md'))):
        m = re.search(r'^viertel: (.*)$', frontmatter(f), re.M)
        if m:
            for o in re.findall(r'\[\[([^\]]+)\]\]', m.group(1)):
                personen.setdefault(o, []).append(os.path.basename(f)[:-3])
    bauwerke, orgs = {}, {}
    for f in sorted(glob.glob(os.path.join(STICH, 'Bauwerke', '*.md'))):
        m = re.search(r'^liegt_in: "\[\[([^\]]+)\]\]"', frontmatter(f), re.M)
        if m: bauwerke.setdefault(m.group(1), []).append(os.path.basename(f)[:-3])
    for f in sorted(glob.glob(os.path.join(STICH, 'Organisationen', '*.md'))) + sorted(glob.glob(os.path.join(STICH, 'Vereine und Ligen', '*.md'))):
        n = os.path.basename(f)[:-3]; t = open(f, encoding='utf-8').read()
        v = re.search(r'## Verbunden mit\n- (.*)', t)
        for o in NAMEN:
            if v and f'[[{o}]]' in v.group(1): orgs.setdefault(o, []).append(n)
    alle = {f[:-3]: open(os.path.join(d, f), encoding='utf-8').read() for d in (BAND, ERZ) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}
    os.makedirs(ZIEL, exist_ok=True); fehler = 0
    for name, band, typ in ORTE:
        t = alle[band]; z = t.split('\n')
        i = next(k for k, l in enumerate(z) if l.startswith('## 1 '))
        j = next(k for k in range(i + 1, len(z)) if z[k].startswith('## '))
        kap1 = z[i:j]
        praegung = next((clean(l) for l in kap1 if re.match(r'^\*\*[^*]+\*\*$', l) and not l.startswith('**Entfernungen')), '')
        bedeutet = next((erster_satz(l.split('**Was das bedeutet:**', 1)[1]) for l in kap1 if '**Was das bedeutet:**' in l), '')
        felder = {}
        for l in kap1:
            m = re.match(r'^\| \*\*([^*]+)\*\* \| (.+) \|\s*$', l)
            if m: felder[m.group(1)] = m.group(2)
        stw = []
        for k, v in felder.items():
            if k in WEG: continue
            s = erster_satz(v)
            if s.rstrip(' …') not in plain(t): fehler += 1; print('FEHLT', name, k, s[:50])
            stw.append(f'{k}: {s}')
        # Namen: gälisch (kursiv) und „…“ im Alltag
        alias = []
        nv = re.sub(r'(\*[^*]+\*),\s*„[^“]+“', r'\1', felder.get('Name', ''))  # Übersetzung des gälischen Namens weg
        alias += [a for a in re.findall(r'\*([^*]+)\*', nv.replace('**', '')) if a != name]
        alias += [a for a in re.findall(r'„([^“]+)“', nv) if a != name and len(a) < 30]
        alias = list(dict.fromkeys(alias))
        grenz = [o for o in NAMEN if o != name and re.search(r'\*\*' + o + r'\*\*', felder.get('Angrenzende Viertel', ''))]
        verb = []
        if grenz: verb.append('angrenzend: ' + ' · '.join(f'[[{o}]]' for o in grenz))
        tg = json.load(open(os.path.join(HIER, 'teilgebiete.json'), encoding='utf-8')) if os.path.exists(os.path.join(HIER, 'teilgebiete.json')) else {}
        teile = tg.get('teilgebiete', {}).get(name, []) + tg.get('ensembles', {}).get(name, [])
        if teile: verb.append('Teilgebiete: ' + ' · '.join(f'[[{x}]]' for x in teile))
        strassen = sorted(os.path.basename(f)[:-3] for f in sorted(glob.glob(os.path.join(STICH, 'Straßen und Plätze', '*.md')))
                          if f'"[[{name}]]"' in (re.search(r'^liegt_in: (.*)$', frontmatter(f), re.M) or [''])[0])
        if strassen: verb.append('Straßen und Plätze: ' + ' · '.join(f'[[{x}]]' for x in strassen))
        if orgs.get(name): verb.append('Organisationen: ' + ' · '.join(f'[[{o}]]' for o in sorted(orgs[name])))
        if bauwerke.get(name): verb.append('Bauwerke: ' + ' · '.join(f'[[{b}]]' for b in sorted(bauwerke[name])))
        zeit = clean(felder.get('Bauzeit', felder.get('Gründung', '')))
        zeit = erster_satz(zeit).split(';')[0] if zeit else ''
        pfad = os.path.join(ZIEL, name + '.md')
        if os.path.exists(pfad) and 'handgepflegt' in frontmatter(pfad):
            print('übersprungen (handgepflegt):', name); continue
        fm = ['---', 'typ: ' + typ, 'welt: "[[Firbrook]]"', 'aliases: ' + json.dumps(alias, ensure_ascii=False),
              'liegt_in: "[[Firbrook]]"', *(['zeit: "' + zeit.replace('"', "'") + '"'] if zeit else []),
              'quelle: ' + json.dumps([band], ensure_ascii=False),
              f'tags: [firbrook, stichwort, {typ}, entwurf]', '---']
        body = ['# ' + name, '',
                '*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*', '',
                '## Kurz'] + ([f'**{praegung}**', ''] if praegung else []) + [bedeutet, '', '## Stichworte'] + ['- ' + s for s in stw]
        body += ['', '## Verbunden mit'] + ['- ' + v for v in verb]
        ps = sorted(set(personen.get(name, [])), key=lambda n: n.split()[-1] + ' ' + n)
        if ps:
            body += ['', f'## Personen ({len(ps)})', ' · '.join(f'[[{p}]]' for p in ps)]
        body += ['', '## Fundstellen', f'- [[{band}]]']
        body += [f'  - [[{band}#{clean(l[3:])}]]' for l in z if l.startswith('## ')]
        for b, bt in sorted(alle.items()):
            if b == band or b.startswith('Namensregister'): continue
            hs = [clean(l.lstrip('#')) for l in bt.split('\n') if re.match(r'^#{2,3} ', l) and re.search(r'\b' + name + r'\b', l)]
            if hs:
                body.append(f'- [[{b}]]'); body += [f'  - [[{b}#{h}]]' for h in hs[:8]]
                if len(hs) > 8: body.append(f'  - … und {len(hs) - 8} weitere Abschnitte')
        open(pfad, 'w', encoding='utf-8').write('\n'.join(fm + body) + '\n')
        print('geschrieben:', name, f'({len(stw)} Stichworte, {len(ps)} Personen)')
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
