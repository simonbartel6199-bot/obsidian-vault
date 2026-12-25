#!/usr/bin/env python3
"""Stichwortnotizen für Einzelhöfe, Hütten und Naturdenkmale (Firbrook).

- Einzelhöfe (Ortsnamenregister 5) -> Stichworte/Stadtteile und Orte/
- Hütten (Ortsnamenregister 6) -> Stichworte/Bauwerke/ als „Name (Gebirge)“,
  verlinkt mit dem Sammeleintrag des Gebäudeführers; die Karseehütte hat schon
  ihre Notiz aus dem Gebäudeführer und wird übersprungen
- Naturdenkmale (Natur- und Klimaband 2.5): Wiekenahorn, Hoflinde der Burg und
  eine Sammelnotiz „Naturdenkmale“ -> Stichworte/Natur und Landschaft/
Entscheidung Simon 02.12.2026. Stichworte: Felder des Registers und Sätze der
Bände, in denen der Name steht (wörtlich).
Aufruf: python3 einzelorte_notizen.py   (nach bauwerke_notizen.py)
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
STICH = os.path.join(WELT, 'Stichworte')
sys.path.insert(0, HIER)
import natur_notizen as NN

def _zellen(z):
    """Tabellenzeile in Zellen; ein geschützter Strich \\| (Link mit Anzeigetext) trennt nicht."""
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z)]

clean, plain = NN.clean, NN.plain

GRUPPE = [(r'Almhütte', 'Almhütten (Gebirge)'), (r'Berggasthaus', 'Berggasthäuser (Gebirge)'), (r'Teehaus', 'Teehäuser (Gebirge)'),
          (r'Schutzhütte', 'Schutzhütten (Gebirge)')]
UEBERSPRINGEN = {'Karseehütte'}
NAH = {  # Hütte -> benannte Landschaft, die im Namen oder in der Art steckt
    'Schwarzturmalm': ['Ruine des Schwarzen Turms (Gebirge)'], 'Ollersalm': ['Ollersgrund (Gebirge)'],
    'Klosteralm': ['Mauerreste des ersten Klosters (Tal)'], 'Pilgerhaus': ['Pilgrims Pass', 'Gunnhild', 'Fionnán'],
    'Grenzstein-Unterstand': ['Grenzsteine des Moritasgos (Gebirge)'], 'Andekams-Unterstand': ['Andekamsbrücke (Gebirge)'],
    'Galgenalm-Unterstand': ['Galgenalm (Gebirge)'], 'Teehaus an der Stillen Halde': ['Ollersgrund (Gebirge)', "Miner's Lake"],
    'Teehaus am Edelweißsee': ['Edelweißsee'], 'Berggasthaus Edelweißkopf': ['Edelweißkopf', 'Seilbahn mit Tal-, Mittel- und Bergstation (Gebirge)'],
    'Berggasthaus Salzpass': ['Salzpass'],
}
GIPFEL_IN_LAGE = ['Edelweißkopf', 'Glacierhorn', 'Eaglerock', 'Lärchengipfel', 'Teine na Camhanaich', 'Sturmkappe',
                  'Faire Àrd', 'Ravenpeak', 'Windcairn', 'Schneehorn']


def zeilen(text, abschnitt):
    z = text.split('\n')
    i = next(k for k, l in enumerate(z) if l.startswith('## ' + abschnitt))
    j = next((k for k in range(i + 1, len(z)) if z[k].startswith('## ')), len(z))
    out = []
    for l in z[i:j]:
        if l.startswith('| **'):
            out.append([plain(c).strip().strip('*').strip() for c in _zellen(l.strip('|'))])
    return out


def main():
    alle = {f[:-3]: open(os.path.join(d, f), encoding='utf-8').read() for d in (BAND, ERZ) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}
    reg = alle['Ortsnamenregister']; n = 0
    vorhanden = {os.path.basename(f)[:-3] for d in sorted(os.listdir(STICH)) for f in
                 [os.path.join(STICH, d, x) for x in sorted(os.listdir(os.path.join(STICH, d)))] if f.endswith('.md')}
    # Höfe
    NN.ZIEL = os.path.join(STICH, 'Stadtteile und Orte')
    for name, art, fs in zeilen(reg, '5 '):
        rx = re.compile(re.escape(name))
        stw = [f'Art: {art}']; verb = ['Tal']
        for l in alle['Buch_der_Menschen_Firbrook'].split('\n'):
            m = re.match(r'^\| \*\*([^*]+)\*\* \| ' + re.escape(name) + r' \| ([^|(]+?) \((\d+)\) \|', l)
            if m:
                stw.append(f'{m.group(1)} · {m.group(2)} ({m.group(3)})')
                if m.group(2) in vorhanden: verb.append(m.group(2))
        stw += [s for b in sorted(alle) if not b.startswith('Namensregister') and b != 'Ortsnamenregister'
                for s in NN.saetze(alle[b]) if rx.search(s) and not s.startswith('*')][:5]
        NN.schreibe(name, 'hof', [], ['Tal'], ['Ortsnamenregister', 'Buch_der_Menschen_Firbrook'], art, stw, [' · '.join(f'[[{v}]]' for v in verb)],
                    NN.fundstellen(alle, rx), ['Ortsnamenregister', 'Buch_der_Menschen_Firbrook']); n += 1
    # Hütten
    NN.ZIEL = os.path.join(STICH, 'Bauwerke')
    for _z in zeilen(reg, '6 '):
        name, art, lage = _z[:3]
        # Spalte „Lage auf der Karte“ (x … · y … in Metern), falls vorhanden
        koord = re.sub(r'(\d) ·', r'\1 m ·', _z[3]) + ' m' if len(_z) == 5 and re.match(r'x [\d.]+ · y [\d.]+$', _z[3]) else None
        name = clean(name)
        if name in UEBERSPRINGEN: continue
        rx = re.compile(r'(?<![\wÀ-ÿ-])' + re.escape(name) + r'(?![\wÀ-ÿ])')
        stw = [f'Art: {art}', f'Lage und Höhe: {lage}'] + [s for s in NN.saetze(alle['Natur-und-Klimaband']) + NN.saetze(alle['Gebaeudefuehrer']) + NN.saetze(alle['Geschichtsbuch'])
                                                          if rx.search(s) and len(s) < 350 and not s.startswith('*')][:5]
        verb = ['Gebirge'] + [g for p, g in GRUPPE if re.search(p, art)] + NAH.get(name, [])
        verb += [g for g in GIPFEL_IN_LAGE if g in lage and g not in verb]
        verb = [v for v in dict.fromkeys(verb)]
        NN.schreibe(f'{name} (Gebirge)', 'bauwerk', [name], ['Gebirge'], ['Ortsnamenregister', 'Natur-und-Klimaband'],
                    f'{art} · {lage}', list(dict.fromkeys(stw)), [' · '.join(f'[[{v}]]' for v in verb)],
                    NN.fundstellen(alle, rx), ['Ortsnamenregister', 'Natur-und-Klimaband'], koord); n += 1
    # Naturdenkmale
    NN.ZIEL = os.path.join(STICH, 'Natur und Landschaft')
    nk = alle['Natur-und-Klimaband']
    satz = next(l for l in nk.split('\n') if l.startswith('**Geschützte Landschaftsbestandteile und Naturdenkmale.**'))
    s_nd = [s for s in NN.saetze(satz)][1:]
    NN.schreibe('Naturdenkmale', 'schutzgebiet', ['Naturdenkmal'], ['Tal', 'Vorland', 'Gebirge'], ['Natur-und-Klimaband'],
                s_nd[1] if len(s_nd) > 1 else '', s_nd, ['Benannt: [[Wiekenahorn]] · [[Hoflinde (Burg)]]', '[[Tal]] · [[Vorland]] · [[Gebirge]] · [[Naturschutzgebiete]]'],
                NN.fundstellen(alle, re.compile(r'Naturdenkmal')), ['Natur-und-Klimaband']); n += 1
    rx = re.compile('Wiekenahorn')
    stw = [s for s in NN.saetze(alle['Viertelband_Fischerwiek']) if rx.search(s) or 'alter, breiter Bergahorn' in s][:6]
    NN.schreibe('Wiekenahorn', 'naturdenkmal', [], ['Fischerwiek', 'Tal'], ['Viertelband_Fischerwiek', 'Natur-und-Klimaband'],
                'Ein alter Bergahorn mit Bank am Ende des Bootswegs an der Firwater im Außengebiet West.', stw,
                ['[[Fischerwiek]] · [[Bootsweg]] · [[Firwater]] · [[Naturdenkmale]]'], NN.fundstellen(alle, rx), ['Viertelband_Fischerwiek']); n += 1
    rx = re.compile(r'Hoflinde|Die Linde\.')
    bb = alle['Bauwerksbuch_Burg'].split('\n')
    stw = [NN.saetze(next(l for l in bb if l.startswith('**Die Linde.**')))[1]]
    stw += NN.saetze(next(l for l in bb if l.startswith('**Die Hoflinde.**')))[1:3]
    stw += [s for s in NN.saetze(alle['Bauwerksbuch_Burg']) if 'Hoflinde' in s and len(s) > 25][:4]
    NN.schreibe('Hoflinde (Burg)', 'naturdenkmal', ['Hoflinde'], ['Burg (Unterstadt)'], ['Bauwerksbuch_Burg'],
                'Eine Sommerlinde, die älteste Pflanze der Burg, ca. 600 Jahre alt.', stw,
                ['[[Burg (Unterstadt)]] · [[Naturdenkmale]]'], NN.fundstellen(alle, re.compile('Hoflinde')), ['Bauwerksbuch_Burg']); n += 1
    print(n, 'Notizen')


if __name__ == '__main__':
    main()
