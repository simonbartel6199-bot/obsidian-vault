#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Firbrook: Jahreskalender der Stadt als SVG, HTML und Lesefassung.

Liest bei jedem Lauf `Erzählgrundlagen/Terminkalender.md` neu ein; nichts ist abgeschrieben.
Grafische Vorlage: Firbrook_Terminkalender.py von ChatGPT (16.12.2026).
Nur Python-Standardbibliothek. Aufruf: python3 -I stadtkalender.py [Ausgabeordner]
"""
from pathlib import Path
from html import escape
import re, sys, textwrap
import xml.etree.ElementTree as ET

WELT = Path(__file__).resolve().parents[2]
QUELLE = WELT / 'Erzählgrundlagen' / 'Terminkalender.md'
MONTHS = 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split()
COLORS = ['#2779BC', '#27834D', '#9560B5', '#C38B22', '#C04450', '#64748B']
CATEGORIES = ['Kultur und Freizeit', 'Sport und Natur', 'Kirche und Gedenken', 'Feste und Traditionen', 'Stadt und Einrichtungen', 'Verkehr und Saison']
# Farbgruppe nach Stichworten im Termin; die erste passende Gruppe gilt.
KEYS = [
    (2, r'gottesdienst|messe|mette|vesper|andacht|prozession|wallfahrt|gedenk|segnung|hochamt|laudes|vigil|komplet|hore|angelus|beichte|kirch|kloster|pfingst|oster|karfreitag|fronleichnam|nikolaus|rorate|friedenslicht|krippe|geläut|glocke|allerheilig|totensonntag|volkstrauer|sternsinger'),
    (5, r'seilbahn|dampfzug|bus|straßenbahn|linie|omnibus|zug nach|saison der|öffnungszeit|sperrung|bahn'),
    (1, r'rennen|lauf|turnier|spiel|meisterschaft|curling|bonspiel|ski|rodeln|fischen|ruder|sport|eislauf|cyclocross|marathon|schach|hütte|liga|derby'),
    (4, r'feuerwehr|polizei|stadt der|einwohner|rat|tag der offenen|schule|einschulung|ausbildung|blaulicht|malteser|sprechstunde|praxis|heizkraftwerk|museum'),
    (0, r'konzert|führung|theater|bühne|kino|lesung|orgel|singen|oratorium|ausstellung|radio|kanal 9|antenne|bands?\b|musik|lieder|show|zirkus'),
    (3, r'.'),
]
SUBTITLES = ['Winter · Jahresbeginn · Ausklang der Weihnachtszeit', 'Wintersport · Fastnacht · Vorbereitung auf den Frühling', 'Frühlingsbeginn · Fastenzeit · Vorbereitung auf Ostern', 'Ostern · Frühlingsfest · Beginn der Freiluftsaison', 'Maifeste · Handwerk · Pfingsten · Saisonbeginn am Berg', 'Stadtgeburtstag · Mittsommer · Almauftrieb · Rennsaison', 'Sommerfeste · Feuerwehrfest · Musik und Freiluftveranstaltungen', 'Dorffeste · Almfest · Sommerferien · Fußballbeginn', 'Kirchweih · Almabtriebe · Ernte · Herbstbeginn', 'Erntedank · Herbstmärkte · Ende der Sommersaison', 'Gedenkzeit · Wintervorbereitung · Beginn des Weihnachtsmarkts', 'Advent · Weihnachten · Wintertraditionen · Jahresabschluss']
NOTES = {'Februar': 'Fastnacht kann je nach Osterdatum auch in den Januar oder März fallen.', 'April': 'Ostertermine können auch im März stattfinden.', 'Mai': 'Pfingsten kann auch im Juni, Rogate im April liegen.', 'Juni': 'Die Schultermine richten sich nach dem Ferienkalender Rheinland-Pfalz und können im Juli liegen. Fronleichnam kann auch im Mai stattfinden.', 'Dezember': 'Advent kann im November beginnen.'}


def plain(s):
    """Links und Auszeichnung entfernen."""
    s = re.sub(r'\[\[([^\]|]+)\|([^\]]+)\]\]', r'\2', s)
    s = re.sub(r'\[\[([^\]]+)\]\]', r'\1', s)
    return s.replace('**', '').replace('*', '').strip()


def kategorie(text):
    t = text.lower()
    for k, pat in KEYS:
        if re.search(pat, t):
            return k
    return 3


def parse():
    """Gibt {Kapitel: {Abschnitt: [(Regel, Was, Ort, Kategorie) | (None, Zwischenüberschrift, None, None)]}} zurück."""
    tx = QUELLE.read_text(encoding='utf-8')
    kap = {}
    cur_k = cur_s = None
    for line in tx.splitlines():
        if line.startswith('## '):
            cur_k = re.sub(r'^## \d+ · ', '', line).strip(); kap[cur_k] = {}; cur_s = None
        elif line.startswith('### ') and cur_k:
            cur_s = line[4:].strip(); kap[cur_k][cur_s] = []
        elif line.startswith('#### ') and cur_s:
            kap[cur_k][cur_s].append((None, line[5:].strip(), None, None))
        elif line.startswith('**') and cur_s and ' — ' in line:
            m = re.match(r'^\*\*(.*?) — (.*?)\*\*(.*)$', line)
            if not m:
                continue
            regel, was, rest = plain(m.group(1)), plain(m.group(2)), m.group(3)
            teile = [plain(x) for x in rest.split(' · ') if plain(x)]
            ort = teile[0] if teile else ''
            kap[cur_k][cur_s].append((regel, was, ort, kategorie(was + ' ' + regel)))
    return kap


def txt(x, y, s, size=16, color='#182332', bold=False, anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(s)}</text>'


def svg(w, h, body, label):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}" font-family="Arial, sans-serif"><title>{escape(label)}</title><rect width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>'


def timeline(title, rows, subtitle='', note=''):
    w = 800; y = 75; parts = [txt(25, 34, title, 26, bold=True), txt(25, 56, subtitle, 14, '#536174')]; dots = []
    for regel, was, ort, cat in rows:
        if regel is None:
            y += 16; parts.append(txt(25, y, was, 19, bold=True)); y += 28; continue
        kopf = regel + (' · ' + ort if ort else '')
        dl = textwrap.wrap(kopf, 78); nl = textwrap.wrap(was, 70)
        dots.append((y + 6, cat))
        for k, line in enumerate(dl): parts.append(txt(55, y + 10 + k * 17, line, 14, '#536174'))
        for k, line in enumerate(nl): parts.append(txt(55, y + 10 + len(dl) * 17 + k * 21, line, 18, bold=True))
        y += len(dl) * 17 + len(nl) * 21 + 19
    if dots:
        parts.insert(2, f'<line x1="31" y1="{dots[0][0]}" x2="31" y2="{dots[-1][0]}" stroke="#B9C4D0" stroke-width="2"/>')
        for yy, c in dots: parts.append(f'<circle cx="31" cy="{yy}" r="6" fill="{COLORS[c]}" stroke="white" stroke-width="2"/>')
    if note:
        for line in textwrap.wrap(note, 95): parts.append(txt(25, y, line, 13, '#536174')); y += 18
    return svg(w, y + 15, ''.join(parts), title)


def lesefassung(kap):
    out = ['# Lesefassung · Terminkalender der Stadt', '',
           f'Automatisch erzeugt aus `Erzählgrundlagen/Terminkalender.md` von `Werkzeuge/Grafiken/stadtkalender.py`. Kein Kanon; maßgeblich ist der Terminkalender. Je Termin: Regel — was · Ort.', '']
    for k, abschnitte in kap.items():
        out += [f'## {k}', '']
        for s, rows in abschnitte.items():
            out.append(f'### {s}')
            for regel, was, ort, _ in rows:
                out.append(f'- *{was}*' if regel is None else f'- {regel} — {was}' + (f' · {ort}' if ort else ''))
            out.append('')
    return '\n'.join(out)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else WELT / 'Grafiken' / 'Stadtkalender'
    out.mkdir(parents=True, exist_ok=True)
    kap = parse()
    jahr = next(v for k, v in kap.items() if k.startswith('Der Jahreslauf'))
    laufend = next(v for k, v in kap.items() if k.startswith('Laufende'))
    doerfer = {k: v for k, v in kap.items() if k in ('Glenhaven', 'Neelville', 'Candlewick')}
    assert list(jahr) == MONTHS, list(jahr)
    for alt in out.glob('*.svg'): alt.unlink()
    files = {}
    def save(name, content):
        ET.fromstring(content); files[name] = content; (out / (name + '.svg')).write_text(content, encoding='utf-8'); return content
    month_html = []
    for i, m in enumerate(MONTHS):
        month_html.append(f'<section id="m{i+1}">' + save(f'{i+1:02d}_{m}', timeline(m, jahr[m], SUBTITLES[i], NOTES.get(m, ''))) + '</section>')
    routine_html = []; options = []; n = 0
    for gruppe, abschnitte in [('Stadt', laufend)] + list(doerfer.items()):
        for s, rows in abschnitte.items():
            titel = s if gruppe == 'Stadt' else f'{gruppe} · {s}'
            content = save(f'{13+n:02d}_{re.sub(r"[^A-Za-zÄÖÜäöüß0-9]+", "_", titel).strip("_")}', timeline(titel, rows, 'Laufende Termine' if gruppe == 'Stadt' else 'Ortsgemeinde'))
            options.append(f'<option value="r{n}">{escape(titel)}</option>')
            routine_html.append(f'<section class="routine" id="r{n}" {"hidden" if n else ""}>{content}</section>'); n += 1
    legend = ''.join(f'<span><i style="background:{c}"></i>{escape(k)}</span>' for k, c in zip(CATEGORIES, COLORS))
    nav = ' '.join(f'<a href="#m{i+1}">{m}</a>' for i, m in enumerate(MONTHS))
    html = f'''<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Firbrook – Der Jahreslauf der Stadt</title><style>*{{box-sizing:border-box}}body{{margin:0 auto;max-width:900px;padding:24px;font:16px/1.5 Arial,sans-serif;color:#182332;background:#F4F6F8}}section{{background:white;border:1px solid #DCE3EA;border-radius:12px;margin:12px 0;padding:12px}}svg{{display:block;width:100%;height:auto}}nav{{display:flex;flex-wrap:wrap;gap:12px}}a{{color:#2165AD}}.legend{{display:flex;flex-wrap:wrap;gap:12px}}.legend i{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px}}select{{padding:8px;font:inherit;width:100%}}[hidden]{{display:none!important}}@media print{{.routine[hidden]{{display:block!important}}nav,select{{display:none}}}}</style><h1>Firbrook – Der Jahreslauf der Stadt</h1><p>Aus dem Terminkalender der Stadt bei jedem Lauf neu erzeugt. Farben nach Stichworten im Termin, nur zur Orientierung.</p><div class="legend">{legend}</div><h2>1. Monate</h2><nav>{nav}</nav>{''.join(month_html)}<h2>2. Laufende Termine der Stadt und der Ortsgemeinden</h2><select aria-label="Zeitraum" onchange="document.querySelectorAll('.routine').forEach(e=>e.hidden=e.id!==this.value)">{''.join(options)}</select>{''.join(routine_html)}</html>'''
    (out / 'Stadtkalender.html').write_text(html, encoding='utf-8')
    (out.parent / 'Lesefassung_Stadtkalender.md').write_text('---\ndokumentart: abgeleitet\n---\n' + lesefassung(kap), encoding='utf-8')
    termine = sum(1 for a in kap.values() for r in a.values() for x in r if x[0])
    print(f'Stadtkalender: {len(files)} SVG, {termine} Termine, Lesefassung geschrieben.')


if __name__ == '__main__':
    main()
