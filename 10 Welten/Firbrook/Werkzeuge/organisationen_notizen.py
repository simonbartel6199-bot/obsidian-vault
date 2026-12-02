#!/usr/bin/env python3
"""Stichwortnotizen der Organisationen (Firbrook).

Liest die Angaben je Organisation aus ORGS, prüft jedes Stichwort wörtlich
gegen seinen Band (Fettdruck entfernt), sammelt die Personen aus personen.json
und schreibt die Notizen nach Stichworte/Organisationen/.
Notizen mit dem Tag `handgepflegt` werden nicht überschrieben.
Aufruf: python3 organisationen_notizen.py   (nach personen.py)
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
BAND = os.path.join(WELT, 'claude')
ZIEL = os.path.join(WELT, 'Stichworte', 'Organisationen')

# typ, aliases, Bände (erster = Hauptband), Kurz, Stichworte (wörtlich im Hauptband), Verbunden mit
ORGS = [
 dict(name='Freiwillige Feuerwehr der Stadt', typ='organisation', art='Feuerwehr',
  aliases=['Feuerwehr', 'Stadtwehr', 'Florian Firbrook'],
  baende=['Organisationsband_Feuerwehr', 'Personenband_Feuerwehr', 'Fuhrparkdokument_Feuerwehr', 'Dienstgebaeudebuch_Feuerwache'],
  zeit='gegründet 1862',
  kurz='Rein ehrenamtliche Freiwillige Feuerwehr mit zwei Wachen, ohne Hauptamtliche; Träger ist die Stadt.',
  stichworte=['Die Stadt hat keine Berufsfeuerwehr, sondern eine rein ehrenamtliche Freiwillige Feuerwehr mit zwei Wachen, ohne Hauptamtliche',
   'Drehleiter, Rüstwagen mit Kran, Wechselladersystem mit elf Abrollbehältern und Boot',
   'Hauptwache in Kirchacker am Aubry-Ring', 'Wache Nordwest an der Südseite des Aubry-Rings',
   'rund 118 Aktive (Hauptwache rund 100, Wache Nordwest 18)',
   'Jugendfeuerwehr mit 25 Jugendlichen, Kinderfeuerwehr mit 15 Kindern und Ehrenabteilung mit rund 30 Mitgliedern',
   'Wehrleiterin Ivy Cormier, Stellvertreter Rhys Okafor', '„Florian Firbrook“'],
  verbunden=['Stadtverwaltung Firbrook', 'Rettungsdienst der Stadt', 'Kirchacker', 'Klosterbrunn', 'Ivy Cormier', 'Rhys Okafor']),
 dict(name='Rettungsdienst der Stadt', typ='organisation', art='Rettungsdienst',
  aliases=['Rettungsdienst', 'Malteser', 'Johannes Firbrook'],
  baende=['Organisationsband_Rettungsdienst', 'Fuhrparkdokument_Rettungsdienst'],
  zeit='Malteser im Tal seit der Jahrtausendwende',
  kurz='Öffentlicher Rettungsdienst des Tals; Träger ist die Stadt, durchgeführt von den Maltesern.',
  stichworte=['Durchgeführt wird er von den Maltesern, die die Stadt beauftragt',
   'fünf RTW am Tag, ein eigenes Medical Intervention Car und in jedem Dorf ein Notfallkrankenwagen',
   'Rettungswache am Krankenhaus in Klosterbrunn', 'Hilfsfrist', '15 Minuten nach Landesrecht',
   'rund 95 Vollzeitstellen hauptberuflich', '18 Ehrenamtliche in den Schnelleinsatzgruppen',
   'Leitung Rettungsdienst Gwendolyn Harcourt', 'Ärztliche Leitung Rettungsdienst Dr. Corinne Lafrance',
   '„Johannes Firbrook“'],
  verbunden=['Stadtverwaltung Firbrook', 'Freiwillige Feuerwehr der Stadt', 'Klosterbrunn', 'Glenhaven', 'Neelville', 'Candlewick', 'Gwendolyn Harcourt', 'Dr. Corinne Lafrance']),
 dict(name='Stadtverwaltung Firbrook', typ='organisation', art='Verwaltung',
  aliases=['Stadtverwaltung', 'Stadt Firbrook', 'Stadtrat', 'Rathaus'],
  baende=['Organisationsband_Stadtverwaltung'],
  zeit='Stadtrecht 1203, gewählter Rat 1848',
  kurz='Verwaltung der eigenständigen Stadt, über der kein Kreis steht; führt auch die Verwaltungsgeschäfte von Glenhaven, Neelville und Candlewick.',
  stichworte=['Firbrook ist eine eigenständige Stadt; über ihr steht kein Kreis',
   'Organe sind der Stadtrat und die hauptamtliche Bürgermeisterin',
   'Rathaus am Nordbogen des Hauptplatzes (ST-08)', 'Bürgerbüro daneben, durch den gedeckten Gang verbunden (ST-14)',
   '313 Stellen in der Kernverwaltung', 'Gästebeitrag (Kurtaxe)',
   '1203 Stadtrecht mit eigenem Rat und Siegel', 'Davina Ó Néill (*1982), Bürgermeisterin'],
  verbunden=['Neustadt', 'Glenhaven', 'Neelville', 'Candlewick', 'Freiwillige Feuerwehr der Stadt', 'Firbrooker Verkehrsbetriebe', 'Davina Ó Néill']),
 dict(name='Firbrooker Verkehrsbetriebe', typ='organisation', art='Unternehmen',
  aliases=['FVB', 'Verkehrsbetriebe'],
  baende=['Themenband_Nahverkehr'],
  zeit='',
  kurz='Stadteigenes Unternehmen für Straßenbahn, Bus, Bahn und Seilbahn.',
  stichworte=['Die Firbrooker Verkehrsbetriebe (FVB) sind ein stadteigenes Unternehmen',
   'Sie fahren Straßenbahn, Bus, Bahn und Seilbahn', 'Ca. 300 Beschäftigte',
   'Straßenbahn-Betriebshof an der Isabeaustraße außerhalb der bebauten Stadt',
   'Kundencenter im Bahnhof', 'Ersatzteile für die DÜWAG-Wagen werden zum Teil selbst gefertigt'],
  verbunden=['Stadtverwaltung Firbrook', 'Seonaid Whitaker']),
 dict(name='Firbrook Athletic 1900', typ='organisation', art='Verein',
  aliases=['Firbrook Athletic', 'die Eisenbahner', 'Athletic'],
  baende=['Vereinsbuch_Fussball', 'Ligenband'],
  zeit='gegründet 1900',
  kurz='Fußballverein der Stadt in der National Football League (NFL).',
  stichworte=['die Eisenbahner', '1900 von Ruairidh MacLachlan', 'National Football League (NFL), geschlossene Liga',
   'Stadion am Ostrand von Kirchacker, rund 37.700 Plätze (ST-41), Maletstraße 2',
   'Rot #bb0000, Grau #666666, Schwarz #000000, Dunkelrot #70071c, Leuchtrot #ed0404',
   '„Dìleas gu Bràth“ (gälisch: „Treu für immer“)', 'rund 9.000',
   'Präsidentin Mhairi McKinnon; Vorstandsvorsitzender der AG Alexandre Beaulieu'],
  verbunden=['Kirchacker', 'Ruairidh MacLachlan', 'Mhairi McKinnon', 'Kilbrannan Rovers']),
 dict(name='Firbrook HK', typ='organisation', art='Verein',
  aliases=['Firbrook Håndboldklub', 'Fischerwiek Håndboldklub', 'die Nordlichter', 'FHK'],
  baende=['Vereinsbuch_Handball', 'Ligenband'],
  zeit='gegründet 1931',
  kurz='Handballverein aus der Fischerwiek; die Frauen sind ein Spitzenteam der obersten Liga.',
  stichworte=['nordisch, aus der Fischerwiek', 'Blau #0038a8, Rot #ce1126, Weiß #ffffff, Orange #ff4c00, Anthrazit #2e2e2e',
   'Arena (ST-35), gemeinsam mit dem Eishockeyverein', '„die Nordlichter“', 'rund 2.500',
   '1931 von der Sportlehrerin Astrid Momsen als Fischerwiek Håndboldklub, im Gasthaus Zum Netz',
   'Vorsitzende Bente Kjeldsen; Geschäftsführer der Spielbetriebs-GmbH Kjell Sandberg'],
  verbunden=['Fischerwiek', 'Astrid Momsen', 'Bente Kjeldsen', 'IK Skarvik']),
]


def plain(t):
    return t.replace('**', '').replace('*(Entwurf)*', '').replace('*(offen)*', '')


def ueberschriften(b):
    out = []
    for z in open(os.path.join(BAND, b + '.md'), encoding='utf-8'):
        if z.startswith('## ') or z.startswith('# '):
            h = re.sub(r'\s*\*\((?:Entwurf|offen)\)\*', '', z.lstrip('#').strip()).replace('**', '').strip()
            out.append((z.startswith('# '), h))
    return out


def main():
    P = json.load(open(os.path.join(HIER, 'personen.json'), encoding='utf-8'))
    os.makedirs(ZIEL, exist_ok=True)
    fehler = 0
    for o in ORGS:
        haupt = plain(open(os.path.join(BAND, o['baende'][0] + '.md'), encoding='utf-8').read())
        for s in o['stichworte']:
            if s not in haupt:
                print('FEHLT im Band:', o['name'], '|', s); fehler += 1
        pers = {}
        for p in P:
            if p['band'] in o['baende']:
                pers.setdefault(p['name'], p)
        pfad = os.path.join(ZIEL, o['name'] + '.md')
        if os.path.exists(pfad) and 'handgepflegt' in open(pfad, encoding='utf-8').read().split('---')[1]:
            print('übersprungen (handgepflegt):', o['name']); continue
        fm = ['---', 'typ: organisation', 'welt: "[[Firbrook]]"',
              'aliases: ' + json.dumps(o['aliases'], ensure_ascii=False),
              'art: ' + o['art'],
              *(['zeit: "' + o['zeit'] + '"'] if o['zeit'] else []),
              'quelle: ' + json.dumps(o['baende'], ensure_ascii=False),
              'tags: [firbrook, stichwort, organisation, entwurf]', '---']
        body = ['# ' + o['name'], '',
                '*Stichwortnotiz (Entwurf). Maßgeblich ist der verlinkte Band; hier steht nichts, was nicht dort steht.*', '',
                '## Kurz', o['kurz'], '', '## Stichworte'] + ['- ' + s for s in o['stichworte']]
        body += ['', '## Verbunden mit', '- ' + ' · '.join('[[' + v + ']]' for v in o['verbunden'])]
        if pers:
            body += ['', f'## Personen ({len(pers)})']
            for n in sorted(pers, key=lambda n: n.split()[-1] + ' ' + n):
                p = pers[n]
                rolle = p['rolle'].rstrip('.').strip()
                body.append(f"- [[{n}]] ({p['alter']})" + (' · ' + rolle if rolle else ''))
        body += ['', '## Fundstellen']
        for b in o['baende']:
            hs = ueberschriften(b)
            body.append(f'- [[{b}]]')
            if b == o['baende'][0]:
                body += [f'  - [[{b}#{h}]]' for top, h in hs if not top and not h.startswith('Gliederung')]
        open(pfad, 'w', encoding='utf-8').write('\n'.join(fm + body) + '\n')
        print('geschrieben:', o['name'], f'({len(pers)} Personen)')
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
