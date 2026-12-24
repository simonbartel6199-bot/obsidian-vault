#!/usr/bin/env python3
"""Kanonstatus: erkennt für jede Notiz der Welten, ob sie Kanon, abgeleitet, Arbeit oder Vorbild ist.

  kanon.py was      <vault> <pfad-oder-notizname> [...]
  kanon.py einstufen <vault> ["10 Welten/<Welt>"] [--bericht "00 Inbox/…md"] [--json x.json]
  kanon.py setzen   <vault> ["10 Welten/<Welt>"] [--anwenden] [--baende] [--korrigieren]

Regel: Ordner zuerst, dann Kennzeichnung.
  Welt mit Bände/:   Bände/Vorbildband → vorbild · Bände/* → kanon · Stichworte/**, *.base, Hub-Notiz → abgeleitet ·
                     Plaene/**, Erzählen/**, Handlung/** und alles Übrige → arbeit · Werkzeuge/ wird übergangen
                     (im Übrigen, z. B. Erzählgrundlagen/, Garderobe/, Geschichten/, Grafiken/, entscheidet eine gesetzte
                     Eigenschaft dokumentart; register und leitfaden verfeinern kanon in Bände/)
  Welt ohne Bände:   Handlung/**, Erzählen/** → arbeit · alles Übrige (Figuren, Orte, Lore, Hub …) → kanon
  00 Inbox → arbeit · Backup/, Werkzeuge/, 90 Vorlagen/ → nicht eingestuft
Kennzeichnung: Tag `entwurf`, `status: entwurf` oder „*(Entwurf)*“ in der Überschrift macht ein Kanondokument zur
Stufe entwurf. Entwurf gibt es nur bei Kanon; bei Abgeleitetem und Arbeit zählt das Zeichen nicht.
Eine vorhandene Eigenschaft `dokumentart`, die der Regel widerspricht, wird gemeldet, nie stillschweigend geändert.
`setzen` schreibt ohne --anwenden nichts (Probelauf). Bände bekommen die Eigenschaft nur mit --baende.
"""
import argparse, collections, datetime as dt, json, os, re, sys

STUFEN = ('kanon', 'entwurf', 'register', 'leitfaden', 'abgeleitet', 'arbeit', 'vorbild')
# register und leitfaden (Regelbuch § 4, 24.12.2026) erkennt keine Ordnerregel: im Ordner Bände/ verfeinern sie kanon
VERFEINERT = {'kanon': ('register', 'leitfaden')}
ERKLAERUNG = {
    'kanon': 'maßgeblich – was hier steht, gilt',
    'entwurf': 'Kanondokument im Entwurf – gilt, ist aber noch nicht freigegeben',
    'register': 'Verzeichnis zum Nachschlagen (Namen, Termine, Chroniken) – gilt wie Kanon, wird fortgeschrieben',
    'leitfaden': 'Regeln, wie gearbeitet und erzählt wird – gilt für die Arbeit, beschreibt nicht die Welt',
    'abgeleitet': 'aus dem Kanon erzeugt oder zusammengefasst – gilt nur, soweit die Quelle es sagt',
    'arbeit': 'Arbeitsstand: Pläne, Szenen, Entwürfe, Berichte, Werkzeugdaten – kein Kanon',
    'vorbild': 'reale Vorbilder zur Orientierung – ausdrücklich kein Kanon',
}
NIE = ('Backup', '90 Vorlagen')
FM = re.compile(r'^---\n(.*?)\n---\n?', re.S)


def fm_text(t):
    m = FM.match(t)
    return m.group(1) if m else None


def feld(fm, name):
    m = re.search(r'^' + re.escape(name) + r':[ \t]*(.*)$', fm or '', re.M)
    return m.group(1).strip().strip('"\'') if m else None


def entwurf(t, fm):
    tags = (feld(fm, 'tags') or '').lower()
    if re.search(r'\bentwurf\b', tags) or re.search(r'^\s*-\s*entwurf\s*$', fm or '', re.M | re.I):
        return 'Tag entwurf'
    if (feld(fm, 'status') or '').lower() == 'entwurf':
        return 'status: entwurf'
    h = re.search(r'^#\s+(.*)$', t, re.M)
    if h and '*(Entwurf)*' in h.group(1):
        return '„*(Entwurf)*“ in der Überschrift'
    return None


def regel(rel):
    """(stufe, grund) aus dem Pfad relativ zum Vault; None = nicht einstufen."""
    teile = rel.split('/')
    if teile[0] in NIE or '/Werkzeuge/' in '/' + rel or teile[-1].startswith('.'):
        return None
    if teile[0] == '00 Inbox':
        return 'arbeit', '00 Inbox'
    if teile[0] != '10 Welten' or len(teile) < 3:
        return None
    welt, rest = teile[1], teile[2:]
    wurzel = os.path.join(VAULT, '10 Welten', welt)
    baende = os.path.isdir(os.path.join(wurzel, 'Bände'))
    erster = rest[0]
    hub = len(rest) == 1 and rest[0] in (welt + '.md',)
    if erster in ('Handlung', 'Erzählen'):
        return 'arbeit', f'Ordner {erster}/'
    if baende:
        if erster == 'Bände':
            if rest[-1].lower().startswith('vorbildband'):
                return 'vorbild', 'Vorbildband'
            return 'kanon', 'Ordner Bände/'
        if erster == 'Stichworte':
            return 'abgeleitet', 'Ordner Stichworte/ (aus den Bänden erzeugt)'
        if rest[-1].endswith('.base'):
            return 'abgeleitet', 'Base (Übersicht über Notizen)'
        if hub:
            return 'abgeleitet', 'Hub-Notiz der Welt'
        if erster == 'Plaene':
            return 'arbeit', 'Ordner Plaene/'
        return 'arbeit', f'Welt mit Bänden, Ordner {erster if len(rest) > 1 else "(Wurzel)"} – nicht Bände/Stichworte'
    if rest[-1].endswith('.base'):
        return 'abgeleitet', 'Base (Übersicht über Notizen)'
    return 'kanon', ('Hub-Notiz' if hub else f'Welt ohne Bände: Notizen sind der Kanon ({erster if len(rest) > 1 else "Wurzel"})')


def einstufen_datei(pfad, entwurf_arbeit=False):
    rel = os.path.relpath(pfad, VAULT).replace(os.sep, '/')
    r = regel(rel)
    if not r:
        return None
    stufe, grund = r
    d = {'pfad': rel, 'stufe': stufe, 'grund': grund, 'entwurf': None, 'eigenschaft': None,
         'widerspruch': None, 'handgepflegt': False, 'frontmatter': True, 'md': rel.endswith('.md')}
    if d['md']:
        t = open(pfad, encoding='utf-8', errors='replace').read()
        fm = fm_text(t)
        d['frontmatter'] = fm is not None
        d['entwurf'] = entwurf(t, fm)
        d['eigenschaft'] = (feld(fm, 'dokumentart') or '').lower() or None
        d['handgepflegt'] = bool(re.search(r'\bhandgepflegt\b', feld(fm, 'tags') or ''))
        d['typ'] = feld(fm, 'typ')
    # Entwurf gibt es nur bei Kanondokumenten; bei Abgeleitetem und Arbeit zählt das Zeichen nicht
    if d['entwurf'] and stufe == 'kanon':
        d['stufe'], d['grund'] = 'entwurf', f"{grund}; {d['entwurf']}"
    elif d['entwurf']:
        d['entwurf_ignoriert'] = d['entwurf']; d['entwurf'] = None
    # Ordner ohne eigene Regel (Auffangregel „alles Übrige → arbeit“): dort entscheidet die gesetzte Eigenschaft
    # (Einordnung der Dokumentarten, von Simon bestätigt am 24.12.2026)
    if d['eigenschaft'] in STUFEN and grund.startswith('Welt mit Bänden, Ordner '):
        d['stufe'], d['grund'] = d['eigenschaft'], f"{grund}; Eigenschaft dokumentart: {d['eigenschaft']}"
    if d['eigenschaft'] in VERFEINERT.get(stufe, ()):
        d['stufe'], d['grund'] = d['eigenschaft'], f"{grund}; Eigenschaft dokumentart: {d['eigenschaft']}"
    if d['eigenschaft'] and d['eigenschaft'] != d['stufe']:
        d['widerspruch'] = f"Eigenschaft sagt {d['eigenschaft']}, Ordnerregel sagt {d['stufe']}"
    if d['eigenschaft'] and d['eigenschaft'] not in STUFEN:
        d['widerspruch'] = f"unbekannter Wert dokumentart: {d['eigenschaft']}"
    return d


def alle(bereich, entwurf_arbeit):
    wurzeln = [os.path.join(VAULT, bereich)] if bereich else [os.path.join(VAULT, '10 Welten'), os.path.join(VAULT, '00 Inbox')]
    out = []
    for w in wurzeln:
        for root, dirs, fs in os.walk(w):
            dirs[:] = sorted(x for x in dirs if not x.startswith('.') and x not in ('Werkzeuge', '__pycache__'))
            for f in sorted(fs):
                if f.endswith(('.md', '.base')):
                    d = einstufen_datei(os.path.join(root, f), entwurf_arbeit)
                    if d:
                        out.append(d)
    return out


def bericht(ds, bereich, entwurf_arbeit):
    heute = dt.date.today().isoformat()
    z = ['---', 'typ: bericht', 'dokumentart: arbeit', 'tags: [bericht, kanonstatus]', '---',
         f"# Kanonstatus {bereich or 'alle Welten'} {heute}", '',
         '*Automatisch erzeugt (Plugin Kanonstatus). Regel: Ordner zuerst, dann Kennzeichnung.*', '']
    welten = collections.defaultdict(list)
    for d in ds:
        p = d['pfad'].split('/')
        welten[p[1] if p[0] == '10 Welten' else p[0]].append(d)
    z += ['## Übersicht', '', '| Bereich | Kanon | Entwurf | Register | Leitfaden | abgeleitet | Arbeit | Vorbild | ohne Eigenschaft | Widersprüche |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for w, xs in sorted(welten.items()):
        c = collections.Counter(x['stufe'] for x in xs)
        z.append(f"| {w} | {c['kanon']} | {c['entwurf']} | {c['register']} | {c['leitfaden']} | {c['abgeleitet']} | {c['arbeit']} | {c['vorbild']} | "
                 f"{sum(1 for x in xs if x['md'] and not x['eigenschaft'])} | "
                 f"{sum(1 for x in xs if x['widerspruch'])} |")
    z += ['', '## Bedeutung', ''] + [f"- **{k}** – {v}" for k, v in ERKLAERUNG.items()]
    for w, xs in sorted(welten.items()):
        z += ['', f'## {w}', '']
        gruppen = collections.defaultdict(list)
        for x in xs:
            gruppen[(x['stufe'], x['grund'])].append(x)
        z += ['| Stufe | Regel | Notizen | Beispiele |', '|---|---|---|---|']
        for (st, gr), g in sorted(gruppen.items(), key=lambda kv: (STUFEN.index(kv[0][0]), kv[0][1])):
            bsp = ', '.join(f"[[{os.path.basename(x['pfad'])[:-3] if x['md'] else os.path.basename(x['pfad'])}]]" for x in g[:3])
            z.append(f"| {st} | {gr} | {len(g)} | {bsp}{' …' if len(g) > 3 else ''} |")
        kanon_e = [x for x in xs if x['stufe'] == 'entwurf']
        if kanon_e:
            z += ['', f"**Kanon im Entwurf** ({len(kanon_e)}):", '']
            z += [f"- [[{os.path.basename(x['pfad'])[:-3]}]] – {x['entwurf']}" for x in kanon_e]
        wid = [x for x in xs if x['widerspruch']]
        if wid:
            z += ['', f'**Widersprüche** ({len(wid)}):', '']
            z += [f"- `{x['pfad']}` – {x['widerspruch']}" for x in wid]
        ab_e = sum(1 for x in xs if x.get('entwurf_ignoriert'))
        if ab_e:
            z += ['', f"{ab_e} Notizen außerhalb des Kanons tragen ein Entwurfszeichen; es zählt dort nicht (Entwurf gibt es nur bei Kanon)."]
    return '\n'.join(z) + '\n'


def setze(pfad, wert):
    t = open(pfad, encoding='utf-8').read()
    m = FM.match(t)
    if not m:
        neu = f'---\ndokumentart: {wert}\n---\n' + t
    else:
        fm = m.group(1)
        if re.search(r'^dokumentart:', fm, re.M):
            fm = re.sub(r'^dokumentart:.*$', f'dokumentart: {wert}', fm, flags=re.M)
        elif re.search(r'^typ:.*$', fm, re.M):
            fm = re.sub(r'^(typ:.*)$', r'\1\ndokumentart: ' + wert, fm, count=1, flags=re.M)
        else:
            fm = f'dokumentart: {wert}\n' + fm
        neu = '---\n' + fm + '\n---\n' + t[m.end():]
    if neu != t:
        open(pfad, 'w', encoding='utf-8').write(neu)
        return True
    return False


def finde(name):
    if os.path.exists(os.path.join(VAULT, name)):
        return os.path.join(VAULT, name)
    if os.path.exists(name):
        return os.path.abspath(name)
    ziel = name[:-3] if name.endswith('.md') else name
    for root, dirs, fs in os.walk(VAULT):
        dirs[:] = [x for x in dirs if not x.startswith('.')]
        for f in fs:
            if f[:-3] == ziel or f == ziel:
                return os.path.join(root, f)
    return None


def main():
    global VAULT
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('was'); a.add_argument('vault'); a.add_argument('namen', nargs='+')
    a = sub.add_parser('einstufen'); a.add_argument('vault'); a.add_argument('bereich', nargs='?')
    a.add_argument('--bericht'); a.add_argument('--json')
    a = sub.add_parser('setzen'); a.add_argument('vault'); a.add_argument('bereich', nargs='?')
    a.add_argument('--anwenden', action='store_true'); a.add_argument('--baende', action='store_true')
    a.add_argument('--korrigieren', action='store_true')
    a.add_argument('--ohne-handgepflegt', action='store_true')
    args = ap.parse_args()
    VAULT = os.path.abspath(args.vault)
    if args.cmd == 'was':
        for n in args.namen:
            p = finde(n)
            if not p:
                print(f"{n}: nicht gefunden"); continue
            d = einstufen_datei(p, False)
            if not d:
                print(f"{os.path.relpath(p, VAULT)}: nicht eingestuft (außerhalb der Welten, Vorlage, Backup oder Werkzeug)"); continue
            z = f"{d['pfad']}: **{d['stufe']}** – {ERKLAERUNG[d['stufe']]} ({d['grund']})"
            if d['entwurf']:
                z += f" · Entwurf: {d['entwurf']}"
            if d['widerspruch']:
                z += f" · ! {d['widerspruch']}"
            print(z)
        return
    ds = alle(args.bereich, False)
    if args.cmd == 'einstufen':
        c = collections.Counter(d['stufe'] for d in ds)
        print(f"{len(ds)} Dateien: " + ', '.join(f"{k} {c[k]}" for k in STUFEN) +
              f" · Widersprüche {sum(1 for d in ds if d['widerspruch'])}")
        if args.json:
            json.dump(ds, open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if args.bericht:
            ziel = os.path.join(VAULT, args.bericht)
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            open(ziel, 'w', encoding='utf-8').write(bericht(ds, args.bereich, False))
            print(f"Bericht: {args.bericht}")
        return
    # setzen
    plan, ausgelassen = [], collections.Counter()
    for d in ds:
        if not d['md']:
            continue
        if d['eigenschaft'] == d['stufe']:
            continue
        if d['eigenschaft'] and not args.korrigieren:
            ausgelassen['Widerspruch (nur mit --korrigieren)'] += 1; continue
        if d['pfad'].split('/')[2:3] == ['Bände'] and not args.baende:
            ausgelassen['Band (nur mit --baende, nach Simons OK)'] += 1; continue
        if d['handgepflegt'] and args.ohne_handgepflegt:
            ausgelassen['handgepflegt'] += 1; continue
        plan.append(d)
    c = collections.Counter(d['stufe'] for d in plan)
    print(f"{'Setze' if args.anwenden else 'Probelauf – würde setzen'}: {len(plan)} Notizen (" +
          ', '.join(f"{k} {c[k]}" for k in STUFEN if c[k]) + ')')
    for k, v in ausgelassen.items():
        print(f"  ausgelassen: {v} × {k}")
    for d in plan[:8]:
        print(f"  {d['pfad']} → {d['stufe']}")
    if args.anwenden:
        n = sum(setze(os.path.join(VAULT, d['pfad']), d['stufe']) for d in plan)
        print(f"geändert: {n}")


if __name__ == '__main__':
    main()
