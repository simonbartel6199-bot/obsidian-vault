#!/usr/bin/env python3
"""Einsatzkleidung der Feuerwehr Firbrook: was eine Person im Einsatz trägt, und ob ein Text das richtig darstellt
(Simon, 28.12.2026).

Quelle ist allein der Organisationsband Feuerwehr, Kapitel „Einsatzkleidung“ (Tabelle Teil · Modell · Wann) und
„Woran man Funktionen erkennt“ (Helm, Koller, Westen), dazu die Personaltabellen, die Fachberater und die Fachgruppe
Drohne desselben Bands; ob jemand sanitäts- oder rettungsdienstlich ausgebildet ist (Äskulapstab), steht in der
Personaltabelle, im Personenband oder im Vollprofil.

**Erzählregel (Simon, 28.12.2026):** Kleidung wird in Geschichten nur erwähnt, wenn die Szene es braucht. Das Werkzeug
sagt, was stimmt, falls sie erwähnt wird; es ist kein Anlass, sie zu erwähnen. `pruefen` meldet deshalb nur falsche
Darstellung, nie fehlende.

Aufrufe im Ordner Werkzeuge:
  python3 einsatzkleidung.py regeln                                   was der Band festlegt
  python3 einsatzkleidung.py person "<Name>" [--lage brand|th|wetter] [--rolle "<Funktion im Einsatz>"]
  python3 einsatzkleidung.py pruefen <Datei.md> [<Datei.md> …] [--json [ziel.json]]   Weste, Koller, Helm, Jacken im Text
                                                                      (nur Absätze im Einsatz oder an der Wache)
--rolle: was die Person in diesem Einsatz tut, z. B. „Einsatzleiterin“, „Zugführer“, „C-Dienst“, „Gruppenführer“,
„Fahrzeugführer“, „B-Dienst“, „Einsatzabschnittsleiter“, „Drohnenpilot“, „Atemschutz“; ohne --rolle nennt das Werkzeug,
was je nach Aufgabe in Frage kommt.
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
BAENDE = os.path.join(HIER, '..', 'Bände')
ORG = os.path.join(BAENDE, 'Organisationsband_Feuerwehr.md')
PERS = os.path.join(BAENDE, 'Personenband_Feuerwehr.md')
REGEL = 'Nur erwähnen, wenn die Szene es braucht (Simon, 28.12.2026).'


def lesen(p):
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


def tabelle(text, kopf_muster):
    """Alle Zeilen der Tabellen, deren Kopf zum Muster passt, als Dicts (Schlüssel klein, ohne **)."""
    out = []
    for m in re.finditer(r'^\|(' + kopf_muster + r')\|\n\|[-| :]+\|\n((?:\|[^\n]*\n?)+)', text, re.M):
        kopf = [k.strip().lower() for k in m.group(1).split('|')]
        for z in m.group(2).splitlines():
            zellen = [c.strip().replace('**', '') for c in z.strip().strip('|').split('|')]
            if len(zellen) == len(kopf):
                out.append(dict(zip(kopf, zellen)))
    return out


def regeln():
    t = lesen(ORG)
    if not t:
        sys.exit('Organisationsband_Feuerwehr.md nicht gefunden')
    r = {'kleidung': tabelle(t, r'\s*Teil\s*\|\s*Modell\s*\|\s*Wann\s*'),
         'koller': {z['koller'].lower(): z['wer'] for z in tabelle(t, r'\s*Koller\s*\|\s*Wer\s*')}}
    m = re.search(r'\*\*Am Helm:\*\*\s*(.*)', t)
    r['helm'] = m.group(1).strip() if m else ''
    m = re.search(r'\*\*Westen\*\* tragen (.*)', t)
    r['westen'] = ('Westen tragen ' + m.group(1).strip()) if m else ''
    # Was das Werkzeug aus den Sätzen liest; ändert sich der Wortlaut im Band, meldet `regeln` es (nichts raten)
    pruef = {'Helm: ein Streifen Gruppenführer': 'ein roter Streifen für Gruppenführer' in r['helm'],
             'Helm: zwei Streifen Zugführer': 'zwei rote Streifen für Zugführer' in r['helm'],
             'Helm: Ring Wehrleitung und A-Dienst': 'roter Ring für Wehrleitung' in r['helm'] and 'A-Dienst' in r['helm'],
             'Westen: A-Dienst, Fachberater, Einsatzabschnittsleiter': all(w in r['westen'] for w in ('A-Dienst', 'Fachberater', 'Einsatzabschnittsleiter')),
             'Westen: Drohnenpiloten grau': 'Drohnenpiloten' in r['westen'] and 'graue Weste' in r['westen'],
             'Koller blau, rot, gelb': set(r['koller']) >= {'blau', 'rot', 'gelb'}}
    r['gelesen'] = pruef
    return r


def personen():
    """Name → {dienstgrad, funktion, zusatz, quelle}. Personaltabellen, Fachberater, A-Dienst, Fachgruppe Drohne."""
    t, pb = lesen(ORG), lesen(PERS)
    leute = {}
    for z in tabelle(t, r'\s*Name\s*\|\s*Alter\s*\|\s*Dienstgrad[^\n]*'):
        leute[z['name']] = {'dienstgrad': z.get('dienstgrad', ''), 'funktion': z.get('ausbildung · funktion', ''),
                            'zusatz': z.get('zusatzausbildungen', ''), 'quelle': 'Organisationsband, Personal'}
    for z in tabelle(t, r'\s*Fach\s*\|\s*Fachberater[^\n]*'):
        name = re.sub(r'\s*\(\d+\)', '', z.get('fachberater', '')).strip()
        if name:
            leute.setdefault(name, {'dienstgrad': '', 'funktion': '', 'zusatz': '', 'quelle': 'Organisationsband, Fachberater'})
            leute[name]['fachberater'] = z.get('fach', '')
    m = re.search(r'^\*\*([^*(]+?) \(\d+\), [^*]*A-Dienst\.\*\*', pb, re.M)
    if m:
        name = m.group(1).strip()
        leute.setdefault(name, {'dienstgrad': '', 'funktion': '', 'zusatz': '', 'quelle': 'Personenband'})
        leute[name]['funktion'] = (leute[name]['funktion'] + ', A-Dienst').strip(', ')
    m = re.search(r'\*\*Fachgruppe Drohne:\*\*.*?Leitung \*\*([^*]+)\*\*', t)
    if m and m.group(1).strip() in leute:
        leute[m.group(1).strip()]['drohne_leitung'] = True
    for name, d in leute.items():
        d['sanitaet'] = bool(re.search(r'[Ss]anität|sanitäter|Rettungsdienst', d['funktion'] + ' ' + d['zusatz']))
        if not d['sanitaet']:
            eintrag = re.search(r'^\*\*' + re.escape(name) + r' \(\d+\)[^\n]*', pb, re.M)
            vp = lesen(os.path.join(BAENDE, 'Vollprofil_' + name.replace(' ', '_') + '.md'))
            d['sanitaet'] = bool((eintrag and re.search(r'sanitäter|Sanitätsdienst', eintrag.group(0)))
                                 or re.search(r'Notfallsanitäter|Rettungssanitäter', vp))
    return leute


def merkmale(d):
    """Welche Führungsmerkmale die Funktionen einer Person erlauben."""
    f = d['funktion']
    helm = ('roter Ring' if re.search(r'Wehrleiter|A-Dienst', f) else
            'zwei rote Streifen' if re.search(r'Zugführer', f) else
            'ein roter Streifen' if re.search(r'Gruppenführer', f) else 'ohne Streifen')
    koller, weste = [], []
    if re.search(r'Gruppenführer|Fahrzeugführer', f): koller.append(('blau', 'als Gruppen- oder Fahrzeugführer'))
    if re.search(r'Zugführer', f): koller.append(('rot', 'als Zugführer, Einsatzleiter oder C-Dienst'))
    if re.search(r'B-Dienst|Wehrleiter', f): koller.append(('gelb', 'als B-Dienst'))
    if re.search(r'A-Dienst', f): weste.append(('des A-Dienstes', ''))
    if d.get('fachberater'): weste.append(('rot', f"als Fachberater {d['fachberater']}"))
    if re.search(r'Drohnenpilot', d['zusatz']):
        weste.append(('dunkelblau' if d.get('drohne_leitung') else 'grau', 'als Drohnenpilot im Einsatz'))
    return helm, koller, weste


def rolle_zu(rolle, d):
    r = (rolle or '').lower()
    if not r: return None
    if 'drohne' in r: return ('Weste', 'dunkelblau' if d.get('drohne_leitung') else 'grau')
    if 'fachberat' in r: return ('Weste', 'rot')
    if 'a-dienst' in r: return ('Weste', 'des A-Dienstes')
    if 'abschnitt' in r: return ('Weste', 'Einsatzabschnittsleiter (nur ohne Funktion mit Koller)')
    if 'b-dienst' in r or 'wehrleit' in r: return ('Koller', 'gelb')
    if 'zugführ' in r or 'c-dienst' in r or 'einsatzleit' in r:
        return ('Koller', 'rot') if re.search(r'Zugführer', d['funktion']) else ('Koller', 'blau') if re.search(r'Gruppenführer', d['funktion']) else None
    if 'gruppenführ' in r or 'fahrzeugführ' in r: return ('Koller', 'blau')
    return ('kein Koller, keine Weste', '')


def person(name, lage=None, rolle=None):
    r, leute = regeln(), personen()
    treffer = [n for n in leute if n == name] or [n for n in leute if name.lower() in n.lower()]
    if not treffer:
        return f'„{name}“ steht in keiner Personaltabelle des Organisationsbands Feuerwehr.'
    if len(treffer) > 1:
        return 'Mehrere Treffer: ' + ', '.join(treffer)
    n = treffer[0]; d = leute[n]
    helm, koller, weste = merkmale(d)
    z = [f'# Einsatzkleidung · {n}', f'*{REGEL}*', '',
         f"{d['dienstgrad'] or '—'} · {d['funktion'] or '—'}" + (f" · {d['zusatz']}" if d['zusatz'] else '') + f"  ({d['quelle']})", '']
    lage_wort = {'brand': 'Brandschutz', 'th': 'Technische Hilfe', 'wetter': 'Wetter und Winter'}.get((lage or '').lower())
    for k in r['kleidung']:
        if lage_wort and k['teil'] in ('Brandschutz', 'Technische Hilfe', 'Wetter und Winter') and k['teil'] != lage_wort:
            continue
        if k['teil'] == 'Waldbrand' and lage != 'brand':
            continue
        z.append(f"- **{k['teil']}:** {k['modell']} — {k['wann']}")
    z.append(f"- **Am Helm:** {helm}" + (', Äskulapstab' if d['sanitaet'] else ''))
    if rolle:
        a = rolle_zu(rolle, d)
        z.append(f"- **In diesem Einsatz ({rolle}):** " + (f'{a[0]} {a[1]}'.strip() if a else 'Funktion passt nicht zu den Funktionen der Person – prüfen'))
    else:
        if koller: z.append('- **Koller, nur wenn sie/er im Einsatz führt:** ' + '; '.join(f'{c} {w}' for c, w in koller))
        if weste: z.append('- **Weste:** ' + '; '.join(f'{c} {w}'.strip() for c, w in weste))
        if not koller and not weste: z.append('- **Koller oder Weste:** keine')
    if not lage:
        z.append('- *Jacke nach Lage: Brand rot (Brandschutz), Technische Hilfe rot (Guardian), alles ohne Feuer im Freien warngelb und dunkelblau (Wetter und Winter).*')
    return '\n'.join(z)


EINSATZ = re.compile(r'Einsatz|Alarm|Atemschutz|Pressluftatmer|Drehleiter|Löschfahrzeug|HLF|TLF|DLK|ELW|Funk|Wache|Brand|Helm|Melder|Strahlrohr|Schlauch|Feuerwehr', re.I)
FARBEN = r'(blau|dunkelblau|rot|gelb|grau|warngelb|orange|grün|weiß|schwarz|silber)\w*'


def pruefen(pfade):
    leute = personen()
    vornamen = {}
    for n in leute:
        vornamen.setdefault(n.split()[0], []).append(n)
    bef = []
    for p in pfade:
        t = lesen(p)
        absaetze = t.split('\n\n'); zeile = 1
        for a in absaetze:
            genannt = [n for n in leute if n in a]
            genannt += [vornamen[v][0] for v in vornamen if len(vornamen[v]) == 1 and re.search(r'\b' + re.escape(v) + r'\b', a)
                        and vornamen[v][0] not in genannt]
            wer = genannt
            if not EINSATZ.search(a):
                zeile += a.count('\n') + 2
                continue   # nur Absätze im Einsatz oder an der Wache; Alltagskleidung bleibt außen vor
            # „Weste“ und Zusammensetzungen (Einsatzleiterweste); „Westen“ ist meist die Himmelsrichtung und bleibt außen vor
            for m in re.finditer(r'(?i)\b(\w*weste|koller|streifen am helm|helmstreifen|einsatzjacke|wetterjacke)\b', a):
                wort, zl = m.group(1), zeile + a[:m.start()].count('\n')
                if re.search(r'(?i)(süd|nord|ost)weste$|westnordweste$|westsüdweste$', wort) or \
                        ('weste' in wort.lower() and not re.fullmatch(r'(?i)weste|einsatzleiterweste|führungsweste|funktionsweste|kennzeichnungsweste|fachberaterweste|zugführerweste|gruppenführerweste|warnweste', wort)):
                    continue   # Himmelsrichtung; Strick-, Leder-, Daunen-, Schutzweste und andere Alltagskleidung
                umfeld = a[max(0, m.start() - 60):m.end() + 40]
                farbe = re.search(FARBEN, umfeld, re.I)
                farbe = farbe.group(1).lower() if farbe else ''
                # die Person, deren Name dem Wort am nächsten vorausgeht
                vor = a[:m.start()]
                pos = {n: max(vor.rfind(n), vor.rfind(n.split()[0])) for n in wer}
                naechste = max(pos, key=pos.get, default=None)
                if naechste and pos[naechste] < 0:
                    naechste = None if genannt else naechste   # im Absatz genannt, aber erst danach: nicht zuordnen
                d = leute.get(naechste) if naechste else None
                datei = os.path.basename(p)
                if 'warnweste' in wort.lower():
                    continue   # Warnweste von Nichtfeuerwehr (Polizei, Bauhof) nicht prüfen
                if 'weste' in wort.lower():
                    if d is None:
                        if 'einsatzleiter' in wort.lower():
                            bef.append(dict(stufe='Fehler', datei=datei, zeile=zl, person='', text=f'„{wort}“: die Wehr führt mit Kollern, nicht mit Westen'))
                        continue
                    _, koller, weste = merkmale(d)
                    if not weste:
                        k = ', '.join(f'{c} ({w})' for c, w in koller) or 'keiner'
                        bef.append(dict(stufe='Fehler', datei=datei, zeile=zl, person=naechste,
                                        text=f'„{wort}“ bei {naechste} ({d["funktion"] or "ohne Führungsfunktion"}): Westen tragen nur A-Dienst, Fachberater, Einsatzabschnittsleiter und Drohnenpiloten; Koller: {k}'))
                elif wort.lower() == 'koller' and d is not None and farbe:
                    _, koller, _ = merkmale(d)
                    erlaubt = [c for c, _ in koller]
                    if farbe not in erlaubt:
                        bef.append(dict(stufe='Fehler', datei=datei, zeile=zl, person=naechste,
                                        text=f'Koller {farbe} bei {naechste} ({d["funktion"]}): möglich ' + (', '.join(erlaubt) or 'kein Koller')))
                elif 'helm' in wort.lower() and d is not None:
                    helm, _, _ = merkmale(d)
                    zahl = 'zwei' if re.search(r'zwei|2', umfeld) else 'ein' if re.search(r'\bein(en)?\b', umfeld) else ''
                    if zahl and zahl not in helm:
                        bef.append(dict(stufe='Fehler', datei=datei, zeile=zl, person=naechste, text=f'Helm bei {naechste}: {helm}'))
                elif wort.lower() == 'einsatzjacke' and farbe and farbe not in ('rot',):
                    bef.append(dict(stufe='Hinweis', datei=datei, zeile=zl, person=naechste or '', text=f'Einsatzjacke {farbe}: Brandschutz und Technische Hilfe sind rot'))
                elif wort.lower() == 'wetterjacke' and farbe and farbe not in ('warngelb', 'gelb', 'dunkelblau', 'blau'):
                    bef.append(dict(stufe='Hinweis', datei=datei, zeile=zl, person=naechste or '', text=f'Wetterjacke {farbe}: Texport Superior ist warngelb und dunkelblau'))
            zeile += a.count('\n') + 2
    return bef


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('regeln', 'person', 'pruefen'):
        print(__doc__); return
    if a[0] == 'regeln':
        r = regeln()
        print(f'*{REGEL}*\n')
        for k in r['kleidung']: print(f"- {k['teil']}: {k['modell']} — {k['wann']}")
        print(f"- Am Helm: {r['helm']}")
        for c, w in r['koller'].items(): print(f'- Koller {c}: {w}')
        print(f"- {r['westen']}")
        fehlt = [k for k, ok in r['gelesen'].items() if not ok]
        if fehlt: print('\nACHTUNG, Wortlaut im Band geändert, Werkzeug anpassen: ' + '; '.join(fehlt))
    elif a[0] == 'person':
        def opt(n):
            return a[a.index(n) + 1] if n in a and a.index(n) + 1 < len(a) else None
        print(person(a[1], opt('--lage'), opt('--rolle')))
    else:
        ziel = a[a.index('--json') + 1] if '--json' in a and a.index('--json') + 1 < len(a) else None
        pfade = [x for x in a[1:] if not x.startswith('--') and x != ziel]
        b = pruefen(pfade)
        if ziel:
            json.dump({'befunde': b}, open(ziel, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        elif '--json' in a:
            print(json.dumps({'befunde': b}, ensure_ascii=False, indent=1))
        else:
            for x in b: print(f"{x['stufe']} · {x['datei']} Z. {x['zeile']}: {x['text']}")
            if not b: print('Einsatzkleidung: ohne Befund.')


if __name__ == '__main__':
    main()
