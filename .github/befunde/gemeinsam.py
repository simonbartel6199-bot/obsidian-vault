#!/usr/bin/env python3
"""Befunde: führt die Prüfungen von Claude, ChatGPT und diesem Werkzeug zusammen.

  gemeinsam.py <vault> [--datum JJJJ-MM-TT] [--json <datei>] [--md <datei>]

Sammelt (sammeln), vergleicht (vergleichen) und schreibt einen Tagesbericht (bericht).
Liest nur; die einzigen geschriebenen Dateien sind der Bericht und die Befunddatei.

Quellen:
  Claude      "00 Inbox/Nachtprüfung JJJJ-MM-TT.md", Abschnitt "## Alle Befunde",
              Rufout <<> [!note]- Welt · Titel (n)>> mit <<> - Text>> je Befund
  ChatGPT     "10 Welten/Firbrook/Werkzeuge/ChatGPT/Technische_Pruefung/latest.json",
              Feld findings (id, rule, path, line, evidence, status)
  Perplexity  .github/formpruefung/form.py und .github/kanonabgleich/abgleich.py,
              hier als Unterprozess aufgerufen, JSON gelesen

Jeder Befund wird auf dieselbe Form gebracht:
  herkunft   Claude | ChatGPT | Perplexity
  pruefung   Name der Prüfung, z. B. "wikilink_target" oder "Zähler im Namensregister weicht ab"
  dokument   Pfad im Vault, soweit die Quelle ihn nennt, sonst ""
  zeile      Zeilennummer oder null
  text       der Befund im Wortlaut der Quelle
  status     Status der Quelle, soweit vorhanden (z. B. "candidate"), sonst "offen"

Verglichen wird über den Wortlaut: zwei Befunde gehören zusammen, wenn sich ihre
Wortmengen deutlich überschneiden (Jaccard >= 0,5 bei mindestens vier gemeinsamen Wörtern).
Das findet dieselbe Sache in verschiedenen Formulierungen, ohne Pfade zu erraten, die
Claude nicht nennt. Querlagen und Statuskonflikte stehen im Bericht oben.
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

STOPP = set('''der die das den dem des ein eine einer eines und oder aber auch nicht kein keine
ist sind war waren wird werden wurde wurden hat haben hatte hatten im in am an auf aus bei
für mit von vor zu zur zum sich es er sie als wie dass diese dieser dieses dem den dort hier
sowie bzw ca rund über unter zwischen nach seit durch gegen ohne um'''.split())

QUELLEN_TITEL = {'Claude': 'Claude', 'ChatGPT': 'ChatGPT', 'Perplexity': 'Perplexity'}
TITEL_RE = re.compile(r'^>\s*\[!note\]-\s*(.+?)\s*·\s*(.+?)\s*\((\d+)\)\s*$')
BULLET_RE = re.compile(r'^>\s*-\s*(.*)$')
LINK_RE = re.compile(r'\[\[([^\]|#]+)')


def norm(s):
    s = unicodedata.normalize('NFKD', s.lower().replace('ß', 'ss'))
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9\s]', ' ', s)).strip()


def worte(s):
    return {w for w in norm(s).split() if len(w) > 2 and w not in STOPP}


def befund(herkunft, pruefung, text, dokument='', zeile=None, status='offen'):
    return {'herkunft': herkunft, 'pruefung': pruefung, 'dokument': dokument,
            'zeile': zeile, 'text': re.sub(r'\s+', ' ', text).strip(), 'status': status}


def sammeln_claude(vault, datum):
    treffer = sorted(glob.glob(os.path.join(vault, '00 Inbox', 'Nachtprüfung *.md')))
    treffer = [p for p in treffer if os.path.basename(p) <= f'Nachtprüfung {datum}.md'] or treffer
    if not treffer:
        return [], ''
    pfad = treffer[-1]
    text = open(pfad, encoding='utf-8', errors='replace').read()
    text = text.split('## Alle Befunde', 1)[-1]
    befunde, pruefung = [], ''
    for zeile in text.splitlines():
        m = TITEL_RE.match(zeile)
        if m:
            pruefung = m.group(2)
            continue
        m = BULLET_RE.match(zeile)
        if m and pruefung and m.group(1).strip():
            inhalt = m.group(1).strip()
            link = LINK_RE.search(inhalt)
            befunde.append(befund('Claude', pruefung, inhalt,
                                  link.group(1) if link else ''))
    return befunde, os.path.relpath(pfad, vault).replace(os.sep, '/')


def sammeln_chatgpt(vault):
    pfad = os.path.join(vault, '10 Welten', 'Firbrook', 'Werkzeuge', 'ChatGPT',
                        'Technische_Pruefung', 'latest.json')
    if not os.path.exists(pfad):
        return [], ''
    try:
        d = json.load(open(pfad, encoding='utf-8'))
    except (ValueError, OSError):
        return [], ''
    befunde = []
    for f in d.get('findings', []):
        befunde.append(befund('ChatGPT', f.get('rule', 'ohne Regel'),
                              f.get('evidence', '') or f.get('id', ''),
                              f.get('path', ''), f.get('line'),
                              f.get('status', 'offen')))
    return befunde, os.path.relpath(pfad, vault).replace(os.sep, '/')


def starte(skript, vault, bereich):
    with tempfile.NamedTemporaryFile('r', suffix='.json', delete=False) as tmp:
        ziel = tmp.name
    try:
        subprocess.run([sys.executable, '-I', skript, vault, bereich, '--json', ziel],
                       check=True, timeout=600, stdout=subprocess.DEVNULL)
        return json.load(open(ziel, encoding='utf-8'))
    except (subprocess.SubprocessError, ValueError, OSError):
        return {}
    finally:
        if os.path.exists(ziel):
            os.unlink(ziel)


def sammeln_perplexity(vault):
    befunde, gelesen = [], []
    for ordner, skript, bereich in (('formpruefung', 'form.py', '10 Welten'),
                                    ('kanonabgleich', 'abgleich.py', '10 Welten')):
        pfad = os.path.join(vault, '.github', ordner, skript)
        if not os.path.exists(pfad):
            continue
        d = starte(pfad, vault, bereich)
        if not d:
            continue
        gelesen.append(os.path.relpath(pfad, vault).replace(os.sep, '/'))
        for pruefung, liste in d.items():
            if not isinstance(liste, list):
                continue
            for f in liste:
                if not isinstance(f, dict):
                    continue
                befunde.append(befund('Perplexity', pruefung,
                                      f.get('text') or f.get('fundstelle') or '',
                                      f.get('notiz', ''), f.get('zeile'),
                                      f.get('status', 'offen')))
    return befunde, gelesen


def sammeln(vault, datum, mit_perplexity=True):
    alle, grundlagen = [], {}

    def dazu(ergebnis, name):
        befunde, quelle = ergebnis
        if quelle:
            grundlagen[name] = quelle
        alle.extend(befunde)

    dazu(sammeln_claude(vault, datum), 'Claude')
    dazu(sammeln_chatgpt(vault), 'ChatGPT')
    if mit_perplexity:
        befunde, skripte = sammeln_perplexity(vault)
        if skripte:
            grundlagen['Perplexity'] = ', '.join(skripte)
        alle.extend(befunde)
    return alle, grundlagen


def vergleichen(befunde, schwelle=0.5, mindest=4):
    """Gruppiert Befunde, die dieselbe Sache meinen, und markiert Querlagen."""
    gruppen = []
    for b in befunde:
        w = worte(b['text'])
        if not w:
            continue
        for g in gruppen:
            gemeinsam = w & g['worte']
            if len(gemeinsam) < mindest:
                continue
            if len(gemeinsam) / len(w | g['worte']) >= schwelle:
                g['befunde'].append(b)
                g['worte'] |= w
                break
        else:
            gruppen.append({'worte': set(w), 'befunde': [b]})
    ergebnis = []
    for g in gruppen:
        herkuenfte = {b['herkunft'] for b in g['befunde']}
        staende = {b['status'] for b in g['befunde']}
        ergebnis.append({'befunde': g['befunde'], 'herkuenfte': sorted(herkuenfte),
                         'querlage': len(herkuenfte) > 1,
                         'statuskonflikt': len(staende) > 1})
    ergebnis.sort(key=lambda g: (not g['querlage'], g['herkuenfte']))
    return ergebnis


def kuerzen(text, laenge=240):
    text = re.sub(r'\s+', ' ', text).strip()
    return text if len(text) <= laenge else text[:laenge - 1].rstrip() + '…'


def bericht(befunde, gruppen, grundlagen, datum):
    nach = {}
    for b in befunde:
        nach.setdefault(b['herkunft'], []).append(b)
    quer = [g for g in gruppen if g['querlage']]
    konflikt = [g for g in quer if g['statuskonflikt']]
    zeilen = ['---', 'typ: bericht', 'dokumentart: arbeit', 'tags: [bericht, befunde]', '---',
              f'# Befundbericht {datum}', '',
              f'*Die Prüfungen von Claude, ChatGPT und Perplexity zu einem Bericht zusammengeführt: '
              f'{len(befunde)} Befunde, davon {len(quer)} von mehreren Prüfungen gemeldet. '
              f'Geändert wird nichts – Korrekturen nur nach deinem OK.*', '']
    zeilen += ['## Woher die Befunde kommen', '', '| Prüfung | Befunde | Grundlage |', '|---|---|---|']
    for herkunft in ('Perplexity', 'ChatGPT', 'Claude'):
        if herkunft not in nach:
            continue
        grund = grundlagen.get(herkunft, '')
        if isinstance(grund, list):
            grund = ', '.join(grund)
        grund = f'[[{grund[:-3]}]]' if grund.endswith('.md') else (grund or '–')
        zeilen.append(f'| {herkunft} | {len(nach[herkunft])} | {grund} |')
    zeilen.append('')

    zeilen += ['## Von mehreren Prüfungen gemeldet', '']
    if not quer:
        zeilen += ['Keine Überschneidung: keine zwei Prüfungen melden heute dieselbe Sache. '
                   'Die Prüfungen greifen also unterschiedliche Fehlerarten ab.', '']
    for g in quer:
        herkuenfte = ' + '.join(g['herkuenfte'])
        b0 = g['befunde'][0]
        ort = b0['dokument'] or 'ohne Pfadangabe'
        if b0['zeile']:
            ort += f', Zeile {b0["zeile"]}'
        zeilen.append(f'- **{herkuenfte}** · {b0["pruefung"]} · {ort}: {kuerzen(b0["text"])}')
        for b in g['befunde'][1:]:
            zeilen.append(f'    - {b["herkunft"]} ({b["pruefung"]}): {kuerzen(b["text"], 180)}')
    zeilen.append('')

    if konflikt:
        zeilen += ['## Statuskonflikte', '',
                   'Dieselbe Sache, aber die Prüfungen bewerten sie verschieden:', '']
        for g in konflikt:
            staende = ', '.join(f'{b["herkunft"]}: {b["status"]}' for b in g['befunde'])
            zeilen.append(f'- {kuerzen(g["befunde"][0]["text"], 160)} – {staende}')
        zeilen.append('')

    eigene = {h: [b for b in befunde if b['herkunft'] == h and not any(
        b in g['befunde'] for g in quer)] for h in ('Perplexity', 'ChatGPT')}
    zeilen += ['## Nur eine Prüfung meldet', '']
    for herkunft in ('Perplexity', 'ChatGPT'):
        liste = eigene.get(herkunft, [])
        zeilen.append(f'### {herkunft} ({len(liste)})')
        zeilen.append('')
        if not liste:
            zeilen += ['Heute nichts, was nicht schon eine andere Prüfung nennt.', '']
            continue
        for b in liste:
            ort = b['dokument'] or 'ohne Pfadangabe'
            if b['zeile']:
                ort += f', Zeile {b["zeile"]}'
            zeilen.append(f'- {b["pruefung"]} · {ort}: {kuerzen(b["text"])}')
        zeilen.append('')
    claude = [b for b in befunde if b['herkunft'] == 'Claude' and not any(
        b in g['befunde'] for g in quer)]
    if claude:
        quelle = grundlagen.get('Claude', '')
        verweis = f'[[{quelle[:-3]}]]' if isinstance(quelle, str) and quelle.endswith('.md') else 'die Nachtprüfung'
        zeilen += [f'### Claude ({len(claude)})', '',
                   f'{len(claude)} Befunde stehen im vollen Wortlaut in {verweis}, Abschnitt '
                   '„Alle Befunde“; hier nur die, die auch eine andere Prüfung meldet.', '']

    zeilen += ['## Grundlage', '',
               'Dieser Bericht liest nur. Er ändert nichts im Vault und schreibt nur sich selbst '
               'und die Befunddatei unter `.github/befunde/stand/`.', '',
               f'- Tag: {datum}',
               '- Reihenfolge der Prüfungen: Claude (Nachtprüfung), ChatGPT (Technische Prüfung), '
               'Perplexity (Formprüfung, Kanonabgleich)',
               '- Zusammengeführt, wenn sich zwei Befunde in mindestens vier Wörtern überschneiden '
               'und die Wortmengen zu mindestens der Hälfte decken', '']
    return '\n'.join(zeilen)


def main():
    args = [a for a in sys.argv[1:]]
    vault = args[0] if args and not args[0].startswith('-') else '.'
    datum = sys.argv[sys.argv.index('--datum') + 1] if '--datum' in sys.argv else \
        __import__('datetime').date.today().isoformat()
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', datum):
        sys.exit('Datum bitte als JJJJ-MM-TT angeben')
    mit = '--ohne-perplexity' not in sys.argv

    befunde, grundlagen = sammeln(vault, datum, mit)
    gruppen = vergleichen(befunde)
    text = bericht(befunde, gruppen, grundlagen, datum)

    md = sys.argv[sys.argv.index('--md') + 1] if '--md' in sys.argv else \
        os.path.join(vault, '00 Inbox', f'Befundbericht {datum}.md')
    js = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else \
        os.path.join(vault, '.github', 'befunde', 'stand', f'{datum}.json')

    os.makedirs(os.path.dirname(md) or '.', exist_ok=True)
    open(md, 'w', encoding='utf-8').write(text)
    os.makedirs(os.path.dirname(js) or '.', exist_ok=True)
    inhalt = json.dumps({
        'datum': datum, 'befunde': befunde,
        'gruppen': [{'herkuenfte': g['herkuenfte'], 'querlage': g['querlage'],
                     'statuskonflikt': g['statuskonflikt'],
                     'befunde': [b['herkunft'] + ' · ' + b['pruefung'] + ' · ' + kuerzen(b['text'], 120)
                                 for b in g['befunde']]} for g in gruppen],
        'zusammenfassung': {'befunde': len(befunde),
                            'je_herkunft': {h: sum(1 for b in befunde if b['herkunft'] == h)
                                            for h in ('Claude', 'ChatGPT', 'Perplexity')},
                            'querlagen': sum(1 for g in gruppen if g['querlage']),
                            'statuskonflikte': sum(1 for g in gruppen
                                                   if g['querlage'] and g['statuskonflikt'])}},
        ensure_ascii=False, indent=1)
    open(js, 'w', encoding='utf-8').write(inhalt)
    # gleiche Datei als latest.json, damit andere Prüfungen immer den letzten Stand lesen
    open(os.path.join(os.path.dirname(js) or '.', 'latest.json'), 'w', encoding='utf-8').write(inhalt)
    print(json.dumps({'bericht': os.path.relpath(md, vault), 'befunddatei': os.path.relpath(js, vault),
                      'befunde': len(befunde),
                      'querlagen': sum(1 for g in gruppen if g['querlage'])}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
