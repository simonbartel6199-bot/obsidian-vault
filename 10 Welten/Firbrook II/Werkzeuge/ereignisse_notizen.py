#!/usr/bin/env python3
"""Stichwortnotizen der Ereignisse und Epochen (Firbrook).

Entscheidung Simon 02.12.2026: eigene Notizen für die benannten Ereignisse der
Zeitleiste und die großen Ereignisse (Brände, Seuchen, Lawinen, Hochwasser,
Unglücke mit Toten); dazu je Kapitel des Geschichtsbuchs eine Epochen-Notiz.
Name eines Ereignisses: der Abschnitt im Geschichtsbuch mit Jahr; fehlt das
Jahr im Abschnitt, steht es in Klammern dahinter. Kurz ist die Zeile der
Zeitleiste, die Stichworte sind die Sätze des Abschnitts (wörtlich).
Personen: alle Personennotizen, deren Fundstellen auf den Abschnitt zeigen.
Aufruf: python3 ereignisse_notizen.py   (nach den Personen-, Orts- und Naturskripten)
"""
import json, os, re, sys, glob

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
STICH = os.path.join(WELT, 'Stichworte')
ZIEL = os.path.join(STICH, 'Ereignisse')
sys.path.insert(0, HIER)
import natur_notizen as NN
clean, plain = NN.clean, NN.plain
GB = 'Geschichtsbuch'

# Name, Zeitleiste (Jahresfeld), Abschnitt im Geschichtsbuch, Filter für Sätze, Aliasse, Suche in anderen Bänden
E = [
 ('Gründung (um 550 v. Chr.)', 'um 550 v. Chr.', '3 · Die Gründung', None, ['Gründung'], None),
 ('Gründung des Dorfs im Vorland (um 50 v. Chr.)', 'um 50 v. Chr.', '4 · Die Quelle, der Weg und der Zoll', r'Vorland|Matugena|Familie', [], None),
 ('Der Erbstreit (um 30 v. Chr.)', 'um 30 v. Chr.', 'Der Erbstreit', None, ['Erbstreit im Fürstenhaus'], None),
 ("Gründung von Caladh a' Ghlinne (um 280)", 'um 280', 'Die Blütezeit', r'Senovira|280|Glenhaven', ['Gründung von Glenhaven'], None),
 ('Die dunklen Jahre (536–540)', '536–540', 'Die dunklen Jahre', None, [], None),
 ('Das Hagelkorn (537)', '537', 'Die dunklen Jahre', r'Hagel|Korn', [], None),
 ('Der Viehraub (538)', 'Winter 538', 'Die dunklen Jahre', r'Cassicos|Vieh', [], None),
 ('Das Sonnenfeuer (539)', 'Winter 539', 'Die dunklen Jahre', r'Feuer|Sonne', ['erstes Sonnenfeuer'], None),
 ('Die Seuche (541–543)', '541–543', 'Die dunklen Jahre', r'Seuche|541', [], None),
 ('Der verschüttete Pass (um 610)', 'um 610', 'Der verschüttete Pass', r'Bergsturz|610|Schutt|Pass', ['Bergsturz über dem Pilgrims Pass'], None),
 ('Der Almstreit (um 700)', 'um 700', 'Der verschüttete Pass', r'Alm|Moritasgos|Grenzstein', ['Almstreit'], None),
 ('Der Rabe (842–858)', '842–858', 'Der Rabe', None, [], None),
 ('Der Verrat (857)', '857', 'Der Verrat', None, [], None),
 ('Der Frieden der längsten Nacht (858)', 'Wintersonnenwende 858', 'Der Frieden der längsten Nacht', None, ['Frieden der längsten Nacht'], None),
 ('Gründung des Klosters (um 990)', 'um 990', 'Der Mönch', None, [], None),
 ('Eroberung durch die Normannen (1049)', '1049', 'Die Eroberung', None, ['Die Eroberung'], None),
 ('Der Aufstand der Talleute (1051–1053)', '1051–1053', 'Der Aufstand', None, [], None),
 ('Die Lawine am Kloster (1094)', 'Weihnachten 1094', 'Die Lawine am Kloster', None, [], None),
 ('Gründung der Burg (um 1150)', 'um 1150', 'Burg, Lehen und Ritter', None, [], None),
 ('Der Stier (1174)', '1174', 'Der Stier (1174)', None, ['Die Fehde um den Stier'], None),
 ('Der Brückenkrieg (1188)', '1188', 'Der Brückenkrieg (1188)', None, [], None),
 ('Der Wolf am Pilgrims Pass (1203–1205)', '1203–1205', 'Der Wolf am Pilgrims Pass (1203–1205)', None, ['Der Raubritter vom Pilgrims Pass'], None),
 ('Die Käsefehde (1219)', '1219', 'Die Käsefehde (1219)', None, [], r'Käsefehde'),
 ('Die Hochzeit (1236)', '1236', 'Die Hochzeit (1236)', None, [], None),
 ('Das Kreuz (1245–1250)', '1245–1250', 'Das Kreuz (1245–1250)', None, ['Kreuzzug'], None),
 ('Schlacht auf den Totenmatten (1253)', '1253', 'Die Totenmatten (1253)', None, ['Die Totenmatten (1253)'], r'Schlacht auf den Totenmatten|Schlacht von 1253'),
 ('Der Raubritter vom Salzpass (1261)', '1261', 'Drogo le Noir (1261)', None, ['Drogo le Noir (1261)'], None),
 ('Der Landfrieden (1290)', '1290', 'Der Landfrieden (1290)', None, [], r'Landfrieden'),
 ('Der Stadtbrand (1274)', '1274', 'Der Stadtbrand', None, ['Großer Stadtbrand'], r'Stadtbrand'),
 ('Der Säumerkrieg (1312–1316)', '1312–1316', 'Der Säumerkrieg (1312–1316)', None, [], r'Säumerkrieg'),
 ('Die Pest (1349)', '1349', 'Die Pest (1349)', None, [], None),
 ('Das Hochwasser (1372)', '1372', 'Das Hochwasser (1372)', None, [], None),
 ('Der Verrat am Salzpass (1388)', '1388', 'Der Verrat am Salzpass (1388)', None, [], None),
 ('Der Zunftaufstand (1463)', '1463', 'Die Zünfte und der Aufstand (1458 und 1463)', None, ['Die Zünfte und der Aufstand'], r'Zunftaufstand'),
 ('Die Lawine am Hospiz (1478)', '1478', 'Die Lawine am Hospiz (1478)', None, [], None),
 ('Der Brand im Kessel (1491)', '1491', 'Der Brand im Kessel (1491)', None, ['Großbrand in Glenhaven'], None),
 ('Umbau des Klosters (1480–1530)', '1480–1530', 'Das Kloster wächst (1480–1530)', None, ['Das Kloster wächst'], None),
 ('Der Krieg am Pilgrims Pass (1499–1501)', '1499–1501', 'Der Krieg am Pilgrims Pass (1499–1501)', None, [], None),
 ('Der Ölfälscherprozess (1506)', '1506', 'Der Ölfälscherprozess (1506)', None, [], r'Ölfälscher'),
 ('Der Brand in der Christnacht (1517)', 'Christnacht 1517', 'Der Brand in der Christnacht (1517)', None, ['Brand in der Kathedrale'], None),
 ('Die zweite Pest (1566)', '1566', 'Die zweite Pest (1566)', None, [], None),
 ('Die Hexenprozesse (1591–1597)', '1591–1597', 'Die Hexenprozesse (1591–1597)', None, [], r'Hexenprozess'),
 ('Erdbeben und Kuppel (1601–1626)', '1601', 'Erdbeben und Kuppel (1601–1626)', None, ['Erdbeben 1601'], None),
 ('Die Söldner (1632)', '1632', 'Die Söldner (1632)', None, ['Belagerung der Stadt', 'Freikauf'], None),
 ('Der Brand in der Unterstadt (1667)', '1667', 'Der Brand in der Unterstadt (1667)', None, [], None),
 ('Der Hungerwinter (1689)', '1689', 'Der Hungerwinter (1689)', None, [], None),
 ('Die Stille Halde (1741)', '1741', 'Die Stille Halde (1741)', None, ['Bergsturz am Osthang'], None),
 ('Der Brand im Vorland (1755)', '1755', 'Der Brand im Vorland (1755)', None, ['Großbrand in Neelville', 'Blitzbrand'], r'1755'),
 ('Die Durchzüge (1799–1801)', '1799–1801', 'Die Durchzüge (1799–1801)', None, [], None),
 ('Das Jahr ohne Sommer (1816)', '1816', 'Das Jahr ohne Sommer (1816)', None, [], r'Jahr ohne Sommer'),
 ('Der Brotaufstand (1817)', 'Frühjahr 1817', 'Der Brotaufstand (1817)', None, [], r'Brotaufstand'),
 ('Die Auswanderung (1817–1819)', '1817–1819', 'Die Auswanderung (1817–1819)', None, [], None),
 ('Der Bürgeraufstand (1848)', '1848', 'Der Bürgeraufstand (1848)', None, [], r'Bürgeraufstand'),
 ('Der Speicherbrand (1862)', 'Frühjahr 1862', 'Die Feuerwehr (1862)', None, ['Speicherbrand'], r'Speicherbrand'),
 ('Der Wassereinbruch im Bergwerk (1897)', 'Advent 1897', 'Die Mettenschicht (1897)', None, ['Grubenunglück'], r'Grubenunglück|Wassereinbruch'),
 ('Die Grippe (1918–1920)', '1918–1920', 'Die Grippe (1918–1920)', None, [], None),
 ('Gründung der Hochschule (1923)', '1923', 'Die Hochschule (1923)', None, [], None),
 ('Der Brand in den Fachwerkgassen (1924)', '1924', 'Der Brand in den Fachwerkgassen (1924)', None, [], r'1924'),
 ('Das Hochwasser (1927)', '1927', 'Das Hochwasser (1927)', None, [], r'Hochwasser.{0,20}1927|1927.{0,30}Hochwasser'),
 ('Der Lawinenwinter (1951)', '1951', 'Der Lawinenwinter (1951)', None, [], r'Lawinenwinter.{0,15}1951|1951.{0,30}Lawine'),
 ('Der Streit um den Ausbau der Rennstrecke (1969–1971)', '1969–1971', 'Der Streit um den Ausbau der Rennstrecke (1969–1971)', None, [], None),
 ('Das Unglück an der Seilbahn (1994)', '1994', 'Das Unglück an der Seilbahn (1994)', None, [], r'1994'),
 ('Der Lawinenwinter (1999)', '1999', 'Der Lawinenwinter (1999)', None, [], r'1999'),
 ('Die Mure (2013)', '2013', 'Die Mure (2013)', None, [], r'\bMure\b'),
 ('Der Waldbrand (2021)', '2021', 'Der Waldbrand (2021)', None, [], r'Waldbrand.{0,40}2021|2021.{0,40}Waldbrand'),
]


def main():
    gb = open(os.path.join(BAND, GB + '.md'), encoding='utf-8').read()
    alle = {f[:-3]: open(os.path.join(d, f), encoding='utf-8').read() for d in (BAND, ERZ) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}
    # Geburtsjahre sind keine Fundstellen eines Ereignisses („geboren 14. März 1999“, Tabelle „Geburtstage“ der Terminkalender)
    alle = {b: re.sub(r'(?m)^(\| \d{1,2}\. \w+ \| [^(|]+)\(\d{4}\)', r'\1', re.sub(r'(geboren \d{1,2}\. \w+) \d{4}', r'\1', t)) for b, t in alle.items()}
    z = gb.split('\n')
    # Abschnitte: Überschrift -> (Kapitel, Zeilen)
    sek = {}; kap = None; cur = None
    for l in z:
        if re.match(r'^## \d', l): kap = clean(l[3:]); cur = kap; sek[cur] = (kap, []); continue
        if l.startswith('## '): kap = None; cur = None; continue
        if l.startswith('### ') and kap: cur = clean(l[4:]); sek[cur] = (kap, []); continue
        if cur: sek[cur][1].append(l)
    kapitel_teile = {}
    for h, (k, _) in sek.items():
        kapitel_teile.setdefault(k, []).append(h)
    zl = {}
    for l in z:
        m = re.match(r'^\| \*\*([^*]+)\*\* \| (.+) \|$', l)
        if m: zl.setdefault(m.group(1).strip(), plain(m.group(2)).strip())
    # Personen je Abschnitt
    pers_ab = {}
    for f in sorted(glob.glob(os.path.join(STICH, 'Personen', '*', '*.md'))):
        for h in re.findall(r'\[\[' + GB + r'#([^\]]+)\]\]', open(f, encoding='utf-8').read()):
            pers_ab.setdefault(h, set()).add(os.path.basename(f)[:-3])
    os.makedirs(ZIEL, exist_ok=True)
    epoche_von = {}
    for name, jahr, ab, filt, alias, such in E:
        if ab not in sek: print('ABSCHNITT FEHLT', ab); continue
        kapn, zeilen = sek[ab]
        epoche = re.sub(r'^\d+ · ', '', kapn) + ' (Epoche)'
        epoche_von.setdefault(epoche, []).append(name)
        ss = [s for s in NN.saetze('\n'.join(zeilen)) if len(s) > 25 and not s.startswith('Was daraus folgt')]
        if filt: ss = [s for s in ss if re.search(filt, s)]
        stw = ss[:6]
        kurz = zl.get(jahr, '')
        pers = sorted(pers_ab.get(ab, set()))
        fund = {GB: ['Zeitleiste', ab]}
        if such:
            f2 = NN.fundstellen(alle, re.compile(such))
            for b, hs in f2.items():
                if b == GB: fund[GB] += [h for h in hs if h not in fund[GB]]
                else: fund[b] = hs
        verb = [f'Epoche: [[{epoche}]]']
        if pers: verb.append('Personen: ' + ' · '.join(f'[[{p}]]' for p in pers))
        jahr_txt = re.search(r'\(([^)]*\d[^)]*)\)$', name).group(1)
        NN.ZIEL = ZIEL
        NN.schreibe(name, 'ereignis', alias, [], [GB], kurz, stw, verb, fund, [GB])
        # Jahr in den Kopf
        p = os.path.join(ZIEL, name + '.md'); t = open(p, encoding='utf-8').read()
        t = t.replace('liegt_in: []\n', f'zeit: "{jahr_txt}"\n', 1)
        open(p, 'w', encoding='utf-8').write(t)
    # Epochen
    for h, (k, zeilen) in sek.items():
        if h != k: continue
        name = re.sub(r'^\d+ · ', '', k) + ' (Epoche)'
        ss = [s for s in NN.saetze('\n'.join(zeilen)) if len(s) > 25]
        if not ss and kapitel_teile.get(k):
            erste = [x for x in kapitel_teile[k] if x != k]
            if erste: ss = [s for s in NN.saetze('\n'.join(sek[erste[0]][1])) if len(s) > 25]
        teile = [t for t in kapitel_teile.get(k, []) if t != k]
        pers = sorted(set().union(*[pers_ab.get(t, set()) for t in [k] + teile]))
        verb = []
        if epoche_von.get(name): verb.append('Ereignisse: ' + ' · '.join(f'[[{e}]]' for e in epoche_von[name]))
        if pers: verb.append('Personen: ' + ' · '.join(f'[[{p}]]' for p in pers))
        nr = int(k.split(' ')[0])
        nach = [re.sub(r'^\d+ · ', '', x) + ' (Epoche)' for x in sek if x == sek[x][0] and int(x.split(' ')[0]) in (nr - 1, nr + 1)]
        if nach: verb.append('davor und danach: ' + ' · '.join(f'[[{x}]]' for x in nach))
        fund = {GB: [k] + teile}
        NN.ZIEL = ZIEL
        NN.schreibe(name, 'epoche', [re.sub(r'^\d+ · ', '', k)], [], [GB], ss[0] if ss else '',
                    [f'Abschnitt: {t}' for t in teile] or ss[1:6], verb, fund, [GB])
        p = os.path.join(ZIEL, name + '.md'); t = open(p, encoding='utf-8').read()
        t = t.replace('liegt_in: []\n', f'kapitel: {nr}\n', 1)
        open(p, 'w', encoding='utf-8').write(t)
    print(len(E), 'Ereignisse,', sum(1 for h in sek if h == sek[h][0]), 'Epochen')


if __name__ == '__main__':
    main()
