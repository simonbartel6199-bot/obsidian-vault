#!/usr/bin/env python3
"""Bericht: baut den gemeinsamen Tagesbericht in 16 Kapiteln.

Der Bericht entscheidet nichts. Er stellt dar, was die Prüfinstanzen gemeldet haben, wo sie
übereinstimmen, wo sie sich widersprechen und wie weit ihre Prüfung tatsächlich reicht.
Die Zusammenfassung ist kompakt; die vollständigen Befunde stehen im Register und in der
Befunddatei, auf die der Bericht verweist.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modell import (AUSNAHME, BEHOBEN, BESTAETIGT, HOCH, INFO_LUECKE, KRITISCH, NEU,
                    NICHT_GEPRUEFT, OFFEN, SCHWERE_RANG, STRITTIG, VERDACHT, WIDERLEGT)


def kuerzen(text, laenge=220):
    text = ' '.join(str(text or '').split())
    return text if len(text) <= laenge else text[:laenge - 1].rstrip() + '…'


def ort(b):
    dateien = b.get('files') or []
    text = kuerzen(dateien[0], 90) if dateien else 'ohne Pfadangabe'
    for o in b.get('locations') or []:
        if isinstance(o, dict) and o.get('zeile'):
            text += f", Zeile {o['zeile']}"
            break
    return text


def kennzahlen(gemeinsam, paare, original, metas):
    offen_status = (OFFEN, NEU, VERDACHT, INFO_LUECKE)
    alt = [b for b in gemeinsam if b['status'] in offen_status and not b.get('neu')]
    return {
        'originalbefunde': original,
        'gemeinsame_sachverhalte': len(gemeinsam),
        'bestaetigte_ueberschneidungen': sum(1 for b in gemeinsam if len(b['quellen']) > 1),
        'moegliche_ueberschneidungen': sum(1 for p in paare if p['stufe'] == 'wahrscheinlich'),
        'verwandte_befunde': sum(1 for p in paare if p['stufe'] == 'verwandt'),
        'neue_befunde': sum(1 for b in gemeinsam if b.get('neu')),
        'offene_altbefunde': len(alt),
        'strittige_befunde': sum(1 for b in gemeinsam if b['status'] == STRITTIG),
        'behobene_befunde': sum(1 for b in gemeinsam if b['status'] == BEHOBEN),
        'wiederaufgetretene_befunde': sum(1 for b in gemeinsam if b.get('wiederaufgetreten')),
        'genehmigte_ausnahmen': sum(1 for b in gemeinsam if b['status'] == AUSNAHME),
        'technische_prueffehler': sum(len(m.get('fehler') or []) for m in metas),
        'nicht_abgeschlossene_pruefbereiche': sum(1 for m in metas if m.get('aktualitaet') != 'Aktuell'),
    }


def bericht(daten):
    g = daten['gemeinsam']
    metas = daten['metas']
    k = daten['kennzahlen']
    z = []
    z += ['---', 'typ: bericht', 'dokumentart: arbeit', 'tags: [bericht, befunde]',
          f"revision: {daten['revision']}",
          f"vorlaeufig: {'ja' if daten['vorlaeufig'] else 'nein'}", '---',
          f"# Befundbericht {daten['datum']} · Revision {daten['revision']}", '']

    # 1 Zusammenfassung
    z += ['## 1 · Zusammenfassung und Gesamtstatus', '',
          daten['gesamtstatus'], '']
    z += [f"- Eingelesene Originalbefunde: {k['originalbefunde']}",
          f"- Eindeutige gemeinsame Sachverhalte: {k['gemeinsame_sachverhalte']}",
          f"- Bestätigte Überschneidungen (mehrere Prüfinstanzen): {k['bestaetigte_ueberschneidungen']}",
          f"- Mögliche Überschneidungen (nicht zusammengeführt): {k['moegliche_ueberschneidungen']}",
          f"- Neu heute: {k['neue_befunde']}; offene Altbefunde: {k['offene_altbefunde']}",
          f"- Strittig: {k['strittige_befunde']}; behoben: {k['behobene_befunde']}; "
          f"wiederaufgetreten: {k['wiederaufgetretene_befunde']}",
          f"- Genehmigte Ausnahmen: {k['genehmigte_ausnahmen']}; technische Prüffehler: {k['technische_prueffehler']}",
          '', 'Die Zahl der Originalbefunde ist keine Zahl von Kanonfehlern: dieselbe Sache kann '
              'mehrfach gemeldet sein. Eine hohe Befundzahl ist auch kein Beleg für eine bessere '
              'Prüfinstanz.', '']

    # 2 Status der Prüfinstanzen
    z += ['## 2 · Status der Prüfinstanzen und Ergebnisquellen', '',
          '| Prüfinstanz | Methode | Datum | Alter | Aktualität | Laufstatus | Umfang |',
          '|---|---|---|---|---|---|---|']
    zeilen = []
    for m in metas:
        # Die beiden eigenen Perplexity-Werkzeuge bilden zusammen eine Ergebnisquelle.
        if m['quelle'] == 'Perplexity' and zeilen and zeilen[-1]['quelle'] == 'Perplexity':
            zeilen[-1]['methode'] += ' + ' + m['methode']
            zeilen[-1]['aktualitaet'] = (zeilen[-1]['aktualitaet']
                                         if zeilen[-1]['aktualitaet'] == m['aktualitaet']
                                         else 'unterschiedlich')
            zeilen[-1]['umfang'] = f"{zeilen[-1].get('umfang') or 'unbekannt'}; {m.get('umfang') or 'unbekannt'}"
            continue
        zeilen.append(dict(m))
    for m in zeilen:
        z.append(f"| {m['quelle']} | {m['methode']} | {m['datum'] or 'unbekannt'} | "
                 f"{m['alter_tage'] if m['alter_tage'] is not None else 'unbekannt'} | "
                 f"{m['aktualitaet']} | {m['laufstatus'] or 'unbekannt'} | {kuerzen(m.get('umfang') or 'unbekannt', 70)} |")
    z += ['', f"Eindeutige Prüfinstanzen: {len({m['quelle'] for m in metas})}; "
              f"Ergebnisquellen: {len(zeilen)}. Technische und inhaltliche Prüfung von ChatGPT "
              f"zählen als zwei Methoden, nicht als zwei unabhängige Prüfinstanzen; die beiden "
              f"eigenen Perplexity-Werkzeuge bilden zusammen eine Ergebnisquelle.", '']
    if daten['fehlende_quellen']:
        z += [f"Fehlend oder nicht verwendbar: {', '.join(daten['fehlende_quellen'])}. "
              f"Der Bericht ist deshalb vorläufig.", '']

    # 3 Commitstände
    z += ['## 3 · Geprüfte Commitstände', '',
          '| Prüfinstanz | Methode | geprüfter Commit | Commit des Berichts |',
          '|---|---|---|---|']
    for m in metas:
        z.append(f"| {m['quelle']} | {m['methode']} | {kuerzen(m.get('commit') or 'unbekannt', 12)} | "
                 f"{kuerzen(m.get('bericht_commit') or 'unbekannt', 12)} |")
    z.append('')
    if daten['commit_vergleich']:
        z += ['Abweichende Stände sind nicht automatisch ein Problem. Geprüft wurde, ob dazwischen '
              'überhaupt Kanonänderungen liegen (ohne Werkzeuge und Prüfberichte):', '']
        for v in daten['commit_vergleich']:
            if v['unbekannt']:
                z.append(f"- {kuerzen(v['von'], 12)} → {kuerzen(v['bis'], 12)}: nicht verifizierbar (kein Git-Zugriff)")
            elif v['anzahl'] == 0:
                z.append(f"- {kuerzen(v['von'], 12)} → {kuerzen(v['bis'], 12)}: keine relevanten Kanonänderungen")
            else:
                z.append(f"- {kuerzen(v['von'], 12)} → {kuerzen(v['bis'], 12)}: {v['anzahl']} "
                         f"geänderte Kanondokumente, z. B. {kuerzen(', '.join(v['dateien'][:3]), 90)}")
        z.append('')

    def liste(titel, nummer, befundliste, hinweis=None, grenze=None):
        nonlocal z
        z.append(f'## {nummer} · {titel}')
        z.append('')
        if hinweis:
            z += [hinweis, '']
        if not befundliste:
            z += ['Heute nichts.', '']
            return
        gezeigt = befundliste if grenze is None else befundliste[:grenze]
        for b in gezeigt:
            z.append(f"- **{b['id']}** · {kuerzen(b['title'] or b['description'], 110)} · "
                     f"{b['severity']} · {ort(b)}")
        if grenze is not None and len(befundliste) > grenze:
            z += ['', f"Weitere {len(befundliste) - grenze} Befunde dieser Gruppe stehen im "
                      f"Befundregister (Abschnitt 16)."]
        z.append('')

    # 4-5 neu
    kritisch = [b for b in g if b.get('neu') and b['severity'] == KRITISCH]
    bestaetigt_neu = [b for b in g if b.get('neu') and b['status'] == BESTAETIGT]
    liste('Neue kritische Befunde', 4, kritisch)
    liste('Neue bestätigte Befunde', 5, bestaetigt_neu)

    # 6 unabhängig mehrfach
    mehrfach = [b for b in g if daten['unabhaengigkeit'].get(b['id'], {}).get('unabhaengig')]
    z += ['## 6 · Unabhängig mehrfach erkannte Befunde', '',
          'Nur Befunde, die mehr als eine Prüfinstanz eigenständig gefunden hat. Eine Übernahme '
          'zählt nicht als unabhängige Entdeckung; technische und inhaltliche Prüfung von ChatGPT '
          'gelten zusammen als eine Instanz.', '']
    if not mehrfach:
        z += ['Heute nichts.', '']
    for b in mehrfach:
        u = daten['unabhaengigkeit'][b['id']]
        z.append(f"- **{b['id']}** · {kuerzen(b['title'], 110)} · {b['severity']} · "
                 f"{', '.join(u['unabhaengig_von'])} · {ort(b)}")
        for name, stand in u['je_quelle'].items():
            z.append(f"    - {name}: {stand}")
    z.append('')
    if daten['paare']:
        z += ['### Mögliche Überschneidungen (nicht zusammengeführt)', '',
              'Diese Paare ähneln sich, erreichen aber keine hohe Zuordnungssicherheit. Sie bleiben '
              'getrennt und werden hier nur ausgewiesen.', '']
        for p in daten['paare']:
            z.append(f"- {p['stufe']} ({p['punkte']}, Merkmale: {', '.join(p['merkmale']) or 'keine'}): "
                     f"{kuerzen(p['a_text'], 150)}")
        z.append('')

    # 7 strittig
    z += ['## 7 · Strittige Befunde', '',
          'Verschiedene Bewertungen desselben Sachverhalts. Der Bericht stellt sie dar und '
          'entscheidet nicht, welche Prüfinstanz recht hat. Entscheidung: Auftraggeber.', '']
    strittig = [b for b in g if b['status'] == STRITTIG]
    if not strittig:
        z += ['Heute nichts.', '']
    for b in strittig:
        z += [f"### {b['id']} – {kuerzen(b['title'], 120)}", '']
        for q in b['quellen']:
            staende = ', '.join(q['status']) or 'unbekannt'
            original = ', '.join(q['status_original']) or 'unbekannt'
            z.append(f"- {q['source']}: {staende} (Original: {original})")
        for r in b.get('reviews') or []:
            z.append(f"- {r.get('instanz')}: {kuerzen(r.get('aussage'), 300)}")
        z += [f"- Gemeinsamer Status: {b['status']}",
              f"- Quellen: {', '.join(b['files']) or 'unbekannt'}",
              '- Entscheidung: Auftraggeber', '']

    # 8 nur eine Prüfinstanz
    z += ['## 8 · Ausschließlich von einer Prüfinstanz erkannt', '',
          'Getrennt je Prüfinstanz. Die vollständigen Wortlaute stehen im Befundregister; hier die '
          'Zählung und die Befunde der kleineren Quellen vollständig.', '']
    for quelle in ('Perplexity', 'ChatGPT', 'Claude'):
        eigene = [b for b in g if b['quellen'] and {q['source'] for q in b['quellen']} == {quelle}]
        z += [f'### {quelle} ({len(eigene)})', '']
        if not eigene:
            z += ['Heute nichts.', '']
            continue
        grenze = None if quelle != 'Claude' else 15
        for b in (eigene if grenze is None else eigene[:grenze]):
            z.append(f"- **{b['id']}** · {kuerzen(b['title'], 100)} · {b['severity']} · {ort(b)}")
        if grenze is not None and len(eigene) > grenze:
            z += ['', f"Weitere {len(eigene) - grenze} Befunde im Befundregister."]
        z.append('')

    # 9 Verdacht
    verdacht = [b for b in g if b['status'] in (VERDACHT, INFO_LUECKE)]
    liste('Verdachtsfälle und Rückfragen', 9, verdacht,
          'Verdachtsfälle sind gemeldete, aber nicht bestätigte Sachverhalte. Sie sind keine Fehler.')

    # 10 behoben
    behoben = [b for b in g if b['status'] == BEHOBEN]
    z += ['## 10 · Behobene Befunde', '']
    if not behoben:
        z += ['Heute nichts.', '']
    for b in behoben:
        zusatz = ' – Achtung: keine dokumentierte Nachprüfung an den Primärquellen' if b.get('ohne_nachpruefung') else ''
        z.append(f"- **{b['id']}** · {kuerzen(b['title'], 100)}{zusatz}")
    if behoben:
        z.append('')

    # 11 wiederaufgetreten
    wieder = [b for b in g if b.get('wiederaufgetreten')]
    liste('Wiederaufgetretene Befunde', 11, wieder,
          'Früher behoben, heute erneut gemeldet. Der Verlauf steht im Register.')

    # 12 Ausnahmen
    ausnahmen = [b for b in g if b['status'] == AUSNAHME]
    z += ['## 12 · Genehmigte Ausnahmen', '',
          'Durch das Ausnahmenregister gedeckt; zählen nicht als offene Kanonfehler.', '']
    if not ausnahmen:
        z += ['Heute nichts.', '']
    for b in ausnahmen:
        a = b.get('ausnahme') or {}
        z.append(f"- **{b['id']}** · {kuerzen(b['title'], 90)} · Ausnahme: "
                 f"{kuerzen(a.get('element') or 'unbekannt', 90)} "
                 f"({a.get('datum') or 'unbekannt'}) · Grund: {kuerzen(a.get('grund') or 'unbekannt', 100)}")
    if ausnahmen:
        z.append('')

    # 13 Altbefunde
    alt = [b for b in g if not b.get('neu') and b['status'] in (OFFEN, NEU, VERDACHT, INFO_LUECHE)]
    liste('Offene Altbefunde', 13, alt,
          'Seit früheren Läufen offen. Die vollständige Liste steht im Register.', grenze=20)

    # 14 technische Fehler
    z += ['## 14 · Technische Fehler der Prüfsysteme', '']
    fehler = [(m['quelle'], m['methode'], f) for m in metas for f in (m.get('fehler') or [])]
    if not fehler:
        z += ['Keine gemeldet.', '']
    for quelle, methode, f in fehler:
        z.append(f"- {quelle} ({methode}): {kuerzen(f, 200)}")
    if fehler:
        z.append('')

    # 15 Abdeckung
    z += ['## 15 · Prüfabdeckung und nicht geprüfte Bereiche', '',
          'Unbekannte Werte bleiben unbekannt und werden nicht rechnerisch ergänzt. Eine '
          'ausgeführte Regel mit null Datensätzen ist kein Nachweis eines geprüften Sachverhalts.',
          '', '| Prüfinstanz | Methode | inventarisiert | gelesen | technisch | inhaltlich | '
          'übergreifend | Regeln | Datensätze | Regeln fehlgeschlagen | Regeln ohne Datensatz |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for a in daten['abdeckungen']:
        def w(x):
            return 'unbekannt' if x is None else x
        z.append(f"| {a.get('quelle')} | {a.get('methode')} | {w(a.get('inventarisiert'))} | "
                 f"{w(a.get('gelesen'))} | {w(a.get('technisch_geprueft'))} | "
                 f"{w(a.get('inhaltlich_geprueft'))} | {w(a.get('uebergreifend'))} | "
                 f"{w(a.get('regeln_ausgefuehrt'))} | {w(a.get('datensaetze'))} | "
                 f"{w(a.get('regeln_fehlgeschlagen'))} | {w(a.get('regeln_null_treffer'))} |")
    z.append('')
    for a in daten['abdeckungen']:
        zusatz = []
        if a.get('null_treffer_regeln'):
            zusatz.append(f"Regeln ohne Datensatz: {', '.join(a['null_treffer_regeln'])}")
        if a.get('angaben'):
            zusatz.append('eigene Angaben: ' + '; '.join(kuerzen(x, 100) for x in a['angaben'][:4]))
        if a.get('hinweis'):
            zusatz.append(kuerzen(a['hinweis'], 200))
        if a.get('ungepruefte_bereiche') not in (None, 'unbekannt'):
            zusatz.append(f"ausgeschlossen: {kuerzen(str(a['ungepruefte_bereiche']), 150)}")
        if zusatz:
            z.append(f"- {a.get('quelle')} ({a.get('methode')}): {' · '.join(zusatz)}")
    z.append('')

    # 16 Register
    z += ['## 16 · Vollständiges Befundregister', '',
          f"Alle {k['gemeinsame_sachverhalte']} gemeinsamen Befunde stehen vollständig in der "
          f"Befunddatei `{daten['befunddatei']}` und im dauerhaften Register "
          f"`{daten['registerdatei']}`. Dort sind auch die Originalbefunde, Ursprungs-IDs, "
          f"Verläufe und Nachprüfungen enthalten.", '',
          f"- Register: `{daten['registerdatei']}` (Schema {daten['register_schema']})",
          f"- Tagesstand: `{daten['befunddatei']}`",
          f"- Vorherige Revisionen: `{daten['archiv']}`", '']

    # Grenzen
    z += ['## Technische Grenzen', '']
    for g_ in daten['grenzen']:
        z.append(f'- {g_}')
    z += ['', 'Der Bericht ändert nichts im Kanon. Die Kanonhoheit liegt beim Auftraggeber.', '']
    return '\n'.join(z)
