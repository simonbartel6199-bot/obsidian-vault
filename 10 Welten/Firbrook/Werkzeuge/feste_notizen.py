#!/usr/bin/env python3
"""Stichwortnotizen der Feste und Bräuche (Firbrook).

Entscheidung Simon 02.12.2026: Feste und Bräuche, Bräuche der Vereine, Feste der
Organisationen und Veranstaltungen; keine Öffnungszeiten, Linien, Übungen oder
Versammlungen. Quelle ist das Terminregister (Termin, Rahmen, Ort, Ausrichter,
Fundstelle); Käsepreis und Erntewagenfest stehen nur im Geschichtsbuch.
Stichworte: die Felder der Zeilen im Terminregister und Sätze der Bände, in
denen der Brauch vorkommt (wörtlich). Verbunden: Ort und Ausrichter, soweit es
dafür eine Notiz gibt, dazu das Ereignis, aus dem der Brauch kommt.
Aufruf: python3 feste_notizen.py   (nach den übrigen Notizskripten)
"""
import json, os, re, sys, glob
re._MAXCACHE = 100_000   # viele dynamische Suchmuster: nicht ständig neu übersetzen (Tempo, Ergebnis gleich; 25.12.2026)

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'Bände')
ERZ = os.path.join(WELT, 'Erzählgrundlagen')  # Erzählgrundlagen: Dokumente fürs Storytelling, mitgelesen wie die Bände
STICH = os.path.join(WELT, 'Stichworte')
ZIEL = os.path.join(STICH, 'Feste und Bräuche')
sys.path.insert(0, HIER)
import natur_notizen as NN

def _zellen(z):
    """Tabellenzeile in Zellen; ein geschützter Strich \\| (Link mit Anzeigetext) trennt nicht."""
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z)]

clean, plain = NN.clean, NN.plain
TR = 'Terminregister'

# Name, Art, Zeilen im Terminregister (Anfang des Termins), Suche in den Bänden, Aliasse, feste Verbindungen
F = [
 # Feste und Bräuche
 ('Sonnenfeuer', 'brauch', [r'Laternenzug zum Sonnenfeuer'], r'Sonnenfeuer', ['Laternenzug zum Sonnenfeuer'], ['Das Sonnenfeuer (539)', 'Der Frieden der längsten Nacht (858)', 'Burg (Unterstadt)', 'Burgweg']),
 ('Nikolaustag', 'fest', [r'Nikolaustag'], r'Nikolaustag', ['6. Dezember'], ['Kathedrale St. Nikolaus (Neustadt)']),
 ('Heilige Nacht', 'fest', [r'Heilige Nacht', r'Christmette', r'Lawinenglocke', r'Quellbock'], r'Heilige[n]? Nacht|Christmette|Christnacht', ['Christnacht', 'Christmette'], ['Kathedrale St. Nikolaus (Neustadt)', 'Die Lawine am Kloster (1094)', 'Abtei St. Johannes']),
 ('Neujahrsgeläut', 'brauch', [r'Neujahrsgeläut'], r'Neujahrsgeläut|läuten zu Neujahr', [], ['Kathedrale St. Nikolaus (Neustadt)']),
 ('Nikolausruf', 'brauch', [r'Glockenspiel: Nikolausruf', r'Glockenspiel mit Weihnachtsliedern'], r'Nikolausruf|Lied der Säumer', ['Glockenspiel der Kathedrale'], ['Kathedrale St. Nikolaus (Neustadt)']),
 ('Weihnachtsmarkt der Stadt', 'fest', [r'Weihnachtsmarkt der Stadt', r'Sanitätsdienst auf dem Weihnachtsmarkt'], r'Weihnachtsmarkt(?! im Fahrerlager)', ['Weihnachtsmarkt'], ['Hauptplatz']),
 ('Großer Weihnachtsbaum der Stadt', 'brauch', [r'Großer Weihnachtsbaum', r'Obelisk des Brunnens'], r'Großer Weihnachtsbaum|große Tanne|Obelisk', ['Weihnachtsbaum im Brunnen'], ['Hauptplatz', 'Kenny Ó Floinn']),
 ('Weihnachtsbaum am Dónalsplatz', 'brauch', [r'Weihnachtsbaum am Dónalsplatz'], r'Weihnachtsbaum am Dónalsplatz', [], ['Dónalsplatz', 'Unterstadt']),
 ('Mettenschicht', 'brauch', [r'Mettenschicht', r'Lichterzug mit Grubenlampen'], r'Mettenschicht', [], ['Der Wassereinbruch im Bergwerk (1897)', 'Altes Bergwerk (Candlewick)', 'Candlewick']),
 ('Luciafest in der Fischerwiek', 'fest', [r'Luciafest'], r'Luciafest', ['Luciafest'], ['Fischerwiek', 'Bunte Reihe (Fischerwiek)']),
 ('Winterturnier der Ritter', 'brauch', [r'Winterturnier'], r'Winterturnier', ['Winterturnier'], ['Der Landfrieden (1290)', 'Burg (Unterstadt)']),
 ('Käsepreis', 'brauch', [], r'Käsepreis|besten Käse des Tals', [], ['Die Käsefehde (1219)', 'Neelville']),
 ('Erntewagenfest', 'fest', [], r'Erntewagen', ['Erntewagen'], ['Der Brotaufstand (1817)', 'Fraser MacIver', 'MacIverstraße']),
 ('Grundsteintag der Kathedrale', 'brauch', [r'Grundsteintag der Kathedrale', r'Viehtrieb über den Domplatz'], r'Grundsteintag|Viehtrieb', ['Grundsteintag', 'Viehtrieb über den Domplatz'], ['Kathedrale St. Nikolaus (Neustadt)']),
 ('Almauftrieb', 'brauch', [r'Almauftrieb'], r'Almauftrieb', [], ['Almhütten (Gebirge)', 'Gebirge']),
 ('Almabtrieb', 'brauch', [r'Almabtrieb'], r'Almabtrieb', [], ['Almhütten (Gebirge)', 'Gebirge', 'Glenhaven']),
 ('Mittsommer in der Fischerwiek', 'fest', [r'Mittsommer'], r'Mittsommer', ['Mittsommer'], ['Fischerwiek']),
 ('Johannistag', 'fest', [r'Johannistag'], r'Johannistag|Tag Johannes des Täufers', ['24. Juni'], ['Abtei St. Johannes']),
 ('Martinsfeuer und Martinsumzug', 'fest', [r'Martinsfeuer'], r'Martinsfeuer|Martinsumzug', ['Martinsfeuer', 'Martinsumzug'], ['Burg (Unterstadt)', 'Freiwillige Feuerwehr der Stadt']),
 ('Lichter an den Pestgräbern', 'brauch', [r'Lichter an den Pestgräbern'], r'Pestgräber', [], ['Die zweite Pest (1566)']),
 ('Gedenken an die Sieben von 1848', 'brauch', [r'Gedenken an die Sieben'], r'Sieben von 1848|Gedenkstein am Burgweg', [], ['Der Bürgeraufstand (1848)', 'Burgweg']),
 ('Burgfest in Caisteal Nèill', 'fest', [r'Burgfest'], r'Burgfest', ['Burgfest'], ['Caisteal Nèill (Neelville)', 'Neelville']),
 ('Strohsterne am größten Bergahorn', 'brauch', [r'Strohsterne'], r'Strohsterne', [], ['Burg (Unterstadt)']),
 # Bräuche der Vereine
 ('Weihnachtsspiel', 'vereinsbrauch', [r'Weihnachtsspiel'], r'Weihnachtsspiel', ['Christmas Jersey'], ['Firbrook Athletic 1900', 'Stadion (Kirchacker)']),
 ('Whiteout Game', 'vereinsbrauch', [r'Whiteout Game'], r'Whiteout', [], ['Firbrook Athletic 1900', 'Stadion (Kirchacker)']),
 ("St.-Patrick's-Spiel", 'vereinsbrauch', [r"St\.-Patrick's-Spiel"], r"St\.?[ -]Patrick", [], ['Firbrook Athletic 1900', 'Stadion (Kirchacker)']),
 ('Schweigeminute für die Toten von 1994', 'vereinsbrauch', [r'Schweigeminute'], r'Schweigeminute', [], ['Das Unglück an der Seilbahn (1994)', 'Firbrook Athletic 1900']),
 ('Derby der Pässe', 'vereinsbrauch', [r'Derby der Pässe'], r'Derby der Pässe|Lantern Express', ['Lantern Express'], ['Firbrook Athletic 1900', 'Kilbrannan Rovers']),
 ('Lucia-Spiel', 'vereinsbrauch', [r'Lucia-Spiel'], r'Lucia-Spiel|Lucia-Trikot', [], ['Firbrook HK', 'Arena (Unterstadt)']),
 ('Nordlicht-Spiel', 'vereinsbrauch', [r'Nordlicht-Spiel', r'Heimspiele im Nordlicht-Trikot'], r'Nordlicht-Spiel|Nordlicht-Trikot', [], ['Firbrook HK', 'Arena (Unterstadt)']),
 # Feste der Organisationen
 ('Feuerwehrfest', 'fest', [r'Feuerwehrfest'], r'Feuerwehrfest', [], ['Freiwillige Feuerwehr der Stadt', 'Feuerwache (Kirchacker)']),
 ('Tag der offenen Tür der Feuerwehr', 'fest', [r'Tag der offenen Tür der Feuerwehr'], r'Tag der offenen Tür(?! im Heizkraftwerk| der Schule| der Polizeiinspektion)', [], ['Freiwillige Feuerwehr der Stadt']),
 ('Tag der offenen Tür der Polizeiinspektion', 'fest', [r'Tag der offenen Tür der Polizeiinspektion'], r'Tag der offenen Tür der Polizeiinspektion', [], ['Polizeiinspektion']),
 ('Weihnachtsfeier der Polizeiinspektion', 'fest', [r'Weihnachtsfeier der Polizeiinspektion'], r'Weihnachtsfeier der Polizeiinspektion', [], ['Polizeiinspektion']),
 ('Laternentag', 'fest', [r'Laternentag'], r'Laternentag', [], ['Polizeiinspektion']),
 ('Tag der offenen Tür im Heizkraftwerk', 'fest', [r'Tag der offenen Tür im Heizkraftwerk'], r'Tag der offenen Tür im Heizkraftwerk', [], ['Stadtwerke', 'Heizkraftwerk (Tal)']),
 ('Weihnachtsessen der Stadtwerke', 'fest', [r'Weihnachtsessen der Stadtwerke'], r'Weihnachtsessen (der Stadtwerke|aller Bereiche)', [], ['Stadtwerke']),
 ('Glühweinstand der Feuerwehr', 'brauch', [r'Glühweinstand der Feuerwehr'], r'Glühweinstand', [], ['Freiwillige Feuerwehr der Stadt']),
 ('Johannifeier der Malteser', 'fest', [r'Johannifeier'], r'Johannifeier', [], ['Rettungsdienst der Stadt', 'Johannistag']),
 ('Nikolausaktion der Malteser', 'brauch', [r'Nikolausaktion'], r'Nikolausaktion', [], ['Rettungsdienst der Stadt', 'Nikolaustag']),
 ('Weihnachtsessen auf der Rettungswache', 'brauch', [r'Weihnachtsessen auf der Rettungswache'], r'Weihnachtsessen', [], ['Rettungsdienst der Stadt', 'Rettungswache (Klosterbrunn)']),
 # Veranstaltungen
 ('Musikfestival', 'veranstaltung', [r'Musikfestival'], r'Musikfestival', [], []),
 ('Kurkonzert', 'veranstaltung', [r'Kurkonzert'], r'Kurkonzert', [], ['Kurpark (Klosterbrunn)']),
 ('Orgelreihe', 'veranstaltung', [r'Orgelreihe'], r'Orgelreihe', [], ['Kathedrale St. Nikolaus (Neustadt)']),
 ('Adventskonzerte', 'veranstaltung', [r'Adventskonzerte'], r'Adventskonzert', [], ['Kathedrale St. Nikolaus (Neustadt)']),
 ('Kurpark-Lauf', 'veranstaltung', [r'Kurpark-Lauf'], r'Kurpark-Lauf', [], ['Kurpark (Klosterbrunn)']),
 ('Adventsball im Kurhotel', 'veranstaltung', [r'Adventsball'], r'Adventsball', [], ['Kurhotel (Klosterbrunn)']),
 ('Adventszirkus', 'veranstaltung', [r'Adventszirkus'], r'Adventszirkus', [], []),
 ('Adventsmarkt mit Erzeugnissen aus dem Tal', 'veranstaltung', [r'Adventsmarkt'], r'Adventsmarkt', ['Adventsmarkt'], []),
 ('Weihnachtsmarkt im Fahrerlager', 'veranstaltung', [r'Weihnachtsmarkt im Fahrerlager'], r'Weihnachtsmarkt im Fahrerlager', [], ['Rennstrecke mit ihren Bauten (Tal)']),
 ('Laternenführung auf der Burg', 'veranstaltung', [r'Laternenführung'], r'Laternenführung', [], ['Burg (Unterstadt)']),
 ('Schlittenzug', 'veranstaltung', [r'Schlittenzug'], r'Schlittenzug', [], []),
 ('Weihnachtszug', 'veranstaltung', [r'Weihnachtszug', r'Nikolauszug'], r'Weihnachtszug|Nikolauszug', ['Nikolauszug'], ['Firbrooker Verkehrsbetriebe', 'Neelville']),
 ('Weihnachtsbahn', 'veranstaltung', [r'Weihnachtsbahn', r'Geschmückte Straßenbahnen'], r'Weihnachtsbahn', [], ['Firbrooker Verkehrsbetriebe', 'Aubry-Ring']),
 ('Sternfahrt der Seilbahn', 'veranstaltung', [r'Sternfahrt'], r'Sternfahrt', [], ['Seilbahn mit Tal-, Mittel- und Bergstation (Gebirge)', 'Firbrooker Verkehrsbetriebe']),
 ('Rennen auf der Rennstrecke', 'veranstaltung', [r'Rennen: lokale Formelserie', r'Eis- und Schneerennen', r'Trackdays'], r'Schneerennen|Trackday|Formelserie', [], ['Rennstrecke mit ihren Bauten (Tal)']),
]


def main():
    alle = {f[:-3]: open(os.path.join(d, f), encoding='utf-8').read() for d in (BAND, ERZ) if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith('.md')}
    vorhanden = {os.path.basename(f)[:-3] for f in sorted(glob.glob(os.path.join(STICH, '**', '*.md'), recursive=True))} | {x[0] for x in F}
    # Zeilen des Terminregisters mit Kopf und Abschnitt
    rows = []; kopf = None; h = None
    for l in alle[TR].split('\n'):
        if re.match(r'^#{2,3} ', l): h = clean(l.lstrip('#')); continue
        if l.startswith('|') and not l.startswith('|---'):
            cells = [c.strip() for c in _zellen(l.strip('|'))]
            if cells[0] in ('Termin', 'Element'): kopf = cells; continue
            if kopf: rows.append((h, dict(zip(kopf, cells))))
    os.makedirs(ZIEL, exist_ok=True); n = 0; fehlt = []
    for name, art, termine, such, alias, feste in F:
        treffer = [(h, r) for h, r in rows for t in termine if re.match(t, plain(r.get('Termin', '')))]
        if termine and not treffer: fehlt.append(name)
        stw = []
        for h, r in treffer:
            pre = plain(r['Termin']) if len(treffer) > 1 else ''
            for k in ('Rahmen', 'Ort', 'Ausrichter'):
                v = plain(r.get(k, '')).strip()
                if v and v != '*(offen)*': stw.append((pre + ' · ' if pre else '') + f'{k}: {v}')
        rx = re.compile(such)
        leute = []
        for b in ('Buch_der_Menschen_Firbrook', 'Buch_der_Menschen_Doerfer'):
            for z in alle[b].split('\n'):
                m = re.match(r'^\*\*([^*(]+?) \((\d+)\)', z)
                if m and rx.search(plain(z)) and m.group(1).strip() in vorhanden: leute.append(m.group(1).strip())
        for b in ('Terminregister', 'Geschichtsbuch') + tuple(sorted(alle)):
            if b.startswith('Namensregister') or b.startswith('Buch_der_Menschen'): continue
            for s in NN.saetze(alle[b]):
                if rx.search(s) and 25 < len(s) < 350 and s not in stw and not s.startswith('*'): stw.append(s)
                if len(stw) >= 10: break
            if len(stw) >= 10: break
        kurz = plain(treffer[0][1]['Termin']) if treffer else (stw[0] if stw else '')
        orte = ' '.join(plain(r.get('Ort', '')) + ' ' + plain(r.get('Ausrichter', '')) for _, r in treffer)
        verb = list(feste)
        for v in sorted(vorhanden):
            if len(v) >= 6 and v not in verb and v != name and re.search(r'(?<![\wÀ-ÿ])' + re.escape(v) + r'(?![\wÀ-ÿ])', orte): verb.append(v)
        verb += [x for x in leute if x not in verb]
        fund = NN.fundstellen(alle, rx)
        if treffer:
            fund.setdefault(TR, [])
            for h, _ in treffer:
                if h not in fund[TR]: fund[TR].insert(0, h)
        NN.ZIEL = ZIEL
        NN.schreibe(name, art, alias, [], [TR] if treffer else ([k for k in fund if k != TR][:3] or ['Geschichtsbuch']), kurz, stw,
                    [' · '.join(f'[[{v}]]' for v in verb)] if verb else [], fund, [TR, 'Geschichtsbuch'])
        p = os.path.join(ZIEL, name + '.md'); t = open(p, encoding='utf-8').read()
        zeit = '; '.join(plain(r.get('Rahmen', '')) for _, r in treffer if r.get('Rahmen'))
        t = t.replace('liegt_in: []\n', (f'wann: "{zeit}"\n' if zeit else ''), 1)
        open(p, 'w', encoding='utf-8').write(t); n += 1
    print(n, 'Feste und Bräuche;', 'ohne Zeile im Terminregister:', fehlt)


if __name__ == '__main__':
    main()
