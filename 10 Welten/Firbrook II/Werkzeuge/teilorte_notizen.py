#!/usr/bin/env python3
"""Stichwortnotizen der Teilgebiete und der benannten Orte (Firbrook).

Teilgebiete (Gliederung der Viertelbände) -> Stichworte/Stadtteile und Orte/
Benannte Orte (Geschichtsbuch, Anhang; Caisteal Nèill) -> Stichworte/Bauwerke/
Entscheidungen Simon 02.12.2026: Teilgebiete bekommen eigene Notizen; benannte
Orte gehören zu den Bauwerken; ihr Ort (Tal, Gebirge) nach der Karte (Stadtplan_Skript.py: Talboden-Maske floor). Teilgebiete, die schon als Ensemble im
Gebäudeführer stehen (Bahnhofsviertel, Kanalviertel, Wohngebiet am Rand,
Wohngebiet Unterstadt, Fachwerkviertel = ST-39, Holzhäuser = ST-40), bekommen
keine zweite Notiz; die Viertelnotiz verlinkt das Ensemble.
Stichworte: Sätze aus dem Quellband, in denen der Name steht (wörtlich).
Fundstellen: alle Abschnitte aller Bände, in denen der Name steht.
Aufruf: python3 teilorte_notizen.py   (nach bauwerke_notizen.py)
"""
import json, os, re, sys

def _zellen(z):
    """Tabellenzeile in Zellen; ein geschützter Strich \\| (Link mit Anzeigetext) trennt nicht."""
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z)]


HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
STICH = os.path.join(WELT, 'Stichworte')

# Notizname, Suchmuster, Viertel/Ort, Quellband, Aliasse
TEILGEBIETE = [
    ('Gewerbe an der Bahn (Gartenfeld)', r'Gewerbe an der Bahn', 'Gartenfeld', 'Viertelband_Gartenfeld', ['Gewerbe an der Bahn']),
    ('Alte Unterstadt', r'[Aa]lte Unterstadt|alten Unterstadt', 'Unterstadt', 'Viertelband_Unterstadt', ['alte Unterstadt']),
    ('Hofblöcke (Unterstadt)', r'Hofblöcke|Hofblöcken', 'Unterstadt', 'Viertelband_Unterstadt', ['Hofblöcke']),
    ('Arenapark (Unterstadt)', r'Arenapark', 'Unterstadt', 'Viertelband_Unterstadt', ['Arenapark']),
    ('Cottages am Kanal (Klosterbrunn)', r'Cottages am Kanal', 'Klosterbrunn', 'Viertelband_Klosterbrunn', ['Cottages am Kanal']),
    ('Cottages (Klosterbrunn)', r'Cottages(?! am Kanal)', 'Klosterbrunn', 'Viertelband_Klosterbrunn', ['Cottages']),
    ('Kurviertel (Klosterbrunn)', r'Kurviertel', 'Klosterbrunn', 'Viertelband_Klosterbrunn', ['Kurviertel']),
    ('Festwiese (Kirchacker)', r'Festwiese', 'Kirchacker', 'Viertelband_Kirchacker', ['Festwiese']),
    ('Altwiek (Fischerwiek)', r'Altwiek', 'Fischerwiek', 'Viertelband_Fischerwiek', ['Altwiek']),
    ('Bunte Reihe (Fischerwiek)', r'Bunte(n)? Reihe', 'Fischerwiek', 'Viertelband_Fischerwiek', ['Bunte Reihe']),
]
# Teilgebiet, das als Ensemble im Gebäudeführer steht -> Bauwerk-Notiz
ENSEMBLE = {'Gartenfeld': ['Bahnhofsviertel (Gartenfeld)', 'Kanalviertel (Gartenfeld)', 'Wohngebiet am Rand (Gartenfeld)'],
            'Unterstadt': ['Wohngebiet Unterstadt'], 'Kirchacker': ['Wohngebiet Kirchacker innen', 'Wohngebiet Kirchacker außen'],
            'Fischerwiek': ['Wohngebiet Fischerwiek'], 'Klosterbrunn': ['Wohngebiet Klosterbrunn']}

BENANNT = [
    ('Witwenbühl (Tal)', r'Witwenbühl', 'Tal', 'Geschichtsbuch', ['Witwenbühl']),
    ('Andekamsbrücke (Gebirge)', r'Andekamsbrücke', 'Gebirge', 'Geschichtsbuch', ['Andekamsbrücke']),
    ('Grenzsteine des Moritasgos (Gebirge)', r'Grenzsteine', 'Gebirge', 'Geschichtsbuch', ['Grenzsteine des Moritasgos']),
    ('Galgenalm (Gebirge)', r'Galgenalm', 'Gebirge', 'Geschichtsbuch', ['Galgenalm']),
    ('Mauerreste des ersten Klosters (Tal)', r'Mauerreste des ersten Klosters|ersten Klosters', 'Tal', 'Geschichtsbuch', ['Mauerreste des ersten Klosters', 'erstes Kloster']),
    ('Ruine des Schwarzen Turms (Gebirge)', r'Schwarze[nm]? Turm', 'Gebirge', 'Geschichtsbuch', ['Ruine des Schwarzen Turms', 'Schwarzer Turm']),
    ('Untertor (Neustadt)', r'Untertor', 'Neustadt', 'Geschichtsbuch', ['Untertor', 'Nordtor']),
    ('Totenmatten (Tal)', r'Totenmatten', 'Tal', 'Geschichtsbuch', ['Totenmatten']),
    ('Ollersgrund (Gebirge)', r'Ollersgrund|Stille[n]? Halde', 'Gebirge', 'Geschichtsbuch', ['Ollersgrund', 'Stille Halde']),
    ('Caisteal Nèill (Neelville)', r'Caisteal Nèill', 'Neelville', 'Ortsband_Neelville', ['Caisteal Nèill', 'Burgruine Neelville']),
]


def clean(h):
    h = re.sub(r'\s*\*\((?:Entwurf|offen)\)\*', '', h)
    return h.replace('**', '').replace('*', '').strip()


def plain(t):
    return t.replace('**', '').replace('*(Entwurf)*', '').replace('*(offen)*', '')


def saetze(text):
    out = []
    for z in text.split('\n'):
        if z.startswith('#') or z.startswith('|---'): continue
        z = plain(z).strip().lstrip('-> ').strip()
        if z.startswith('|'):
            out += [c.strip() for c in _zellen(z.strip('|')) if len(c.strip()) > 20]; continue
        out += [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-ZÄÖÜ„])', z) if s.strip()]
    return out


def main():
    alle = {f[:-3]: open(os.path.join(d, f), encoding='utf-8').read() for d in (BAND, ERZ) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}
    anhang = {}
    for z in alle['Geschichtsbuch'].split('\n'):
        m = re.match(r'^\| ([^|]+?) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$', z)
        if m: anhang[m.group(1).strip()] = (m.group(2).strip(), m.group(3).strip(), m.group(4).strip())
    n = 0
    for gruppe, ordner, typ in ((TEILGEBIETE, 'Stadtteile und Orte', 'teilgebiet'), (BENANNT, 'Bauwerke', 'benannter-ort')):
        for name, muster, ort, quelle, alias in gruppe:
            rx = re.compile(muster)
            stw = []
            for s in saetze(alle[quelle]):
                if rx.search(s) and s not in stw and len(s) < 400: stw.append(s)
            stw = stw[:8]
            key = next((k for k in anhang if rx.search(k) or k == name.split(' (')[0]), None)
            kurz = anhang[key][1] if key else ''
            if typ == 'teilgebiet':
                gl = re.search(r'^\| \*\*Gliederung\*\* \| (.+) \|$', alle[quelle], re.M)
                seg = [s.strip() for s in plain(gl.group(1)).split(';') if rx.search(s)] if gl else []
                if seg: kurz = seg[0][0].upper() + seg[0][1:] + '.'
                stw = [s for s in stw if not (gl and s in plain(gl.group(1)))]
            if not kurz: kurz = stw[0] if stw else ''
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
            quellen = [quelle] + [b for b in fund if b != quelle]
            fm = ['---', f'typ: {"teilgebiet" if typ == "teilgebiet" else "bauwerk"}', 'welt: "[[Firbrook]]"',
                  'aliases: ' + json.dumps(alias, ensure_ascii=False),
                  *([f'liegt_in: "[[{ort}]]"'] if ort else []),
                  *([f'koordinaten: "{anhang[key][2]}"', f'kapitel_geschichte: "{anhang[key][0]}"'] if key and typ != 'teilgebiet' else []),
                  'quelle: ' + json.dumps([quelle], ensure_ascii=False),
                  f'tags: [firbrook, stichwort, {typ}, entwurf]', '---']
            body = ['# ' + name, '',
                    '*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*', '',
                    '## Kurz', kurz, '', '## Stichworte'] + ['- ' + s for s in stw]
            if ort: body += ['', '## Verbunden mit', f'- [[{ort}]]']
            body += ['', '## Fundstellen']
            for b in quellen:
                if b not in fund: continue
                body.append(f'- [[{b}]]'); body += [f'  - [[{b}#{h}]]' for h in fund[b][:10]]
                if len(fund[b]) > 10: body.append(f'  - … und {len(fund[b]) - 10} weitere Abschnitte')
            pfad = os.path.join(STICH, ordner, name + '.md')
            if os.path.exists(pfad) and 'handgepflegt' in open(pfad, encoding='utf-8').read().split('---')[1]:
                print('übersprungen (handgepflegt):', name); continue
            open(pfad, 'w', encoding='utf-8').write('\n'.join(fm + body) + '\n'); n += 1
            print('geschrieben:', ordner + '/' + name, f'({len(stw)} Stichworte, {sum(map(len, fund.values()))} Fundstellen)')
    json.dump({'teilgebiete': {t[2]: [x[0] for x in TEILGEBIETE if x[2] == t[2]] for t in TEILGEBIETE}, 'ensembles': ENSEMBLE},
              open(os.path.join(HIER, 'teilgebiete.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(n, 'Notizen')


if __name__ == '__main__':
    main()
