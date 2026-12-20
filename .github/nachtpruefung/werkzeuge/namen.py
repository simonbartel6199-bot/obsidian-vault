#!/usr/bin/env python3
"""Namenswerkzeug für ein Namensregister im Vault (z. B. Bände/Namensregister_neutral.md).

Liest nur; schreibt nichts in den Vault.

Aufrufe:
  namen.py stand       <vault> <welt> [--json out.json]
      Register gegen tatsächliche Vergabe: Zähler falsch, Namen ohne Registereintrag, gesperrte Namen.
  namen.py pruefen     <vault> <welt> "Vorname Nachname" [--jahr 1982] [--gruppe "Feuerwehr"]
      Prüft einen Namen nach den Grundsätzen: Register, Jahrgang, Obergrenze, voller Name eindeutig,
      Ähnlichkeit (Klang/Schrift), besonders in der Gruppe.
  namen.py vorschlagen <vault> <welt> --geschlecht w|m|u --jahr 1982 [--anzahl 10] [--gruppe X]
                        [--herkunft "Schottisch,Walisisch"] [--regional "Schottisch,Keltisch und irisch"] [--seed 1]
      Vorschläge aus dem Register: Jahrgang passend, Zähler < 5, voller Name frei, klanglich weit
      genug von der Gruppe; Mischung regional/überregional.
  namen.py register    <vault> <welt> [--abschnitt "Nachnamen"] [--herkunft X] [--frei]
      Auszug aus dem Register (zum Nachschlagen).

Optionen: --register <pfad>   anderes Register als Bände/Namensregister*.md
          --personen <pfad>   eigene Personenliste (JSON mit "name", optional "alter")
"""
import os, re, sys, json, glob, random, unicodedata, collections

TITEL = {'dr.', 'prof.', 'abt', 'äbtissin', 'bruder', 'schwester', 'pfarrer', 'pfarrerin', 'sir', 'lady', 'lord',
         'graf', 'gräfin', 'fürst', 'fürstin', 'darth', 'meister', 'meisterin', 'sankt', 'st.', 'dame', 'mutter', 'vater',
         'baumeister', 'dombaumeister', 'bischof', 'orgelbauer', 'könig', 'königin', 'herzog', 'herzogin', 'ritter',
         'kaplan', 'prior', 'priorin', 'pater', 'frater', 'magister', 'hauptmann', 'bürgermeister', 'bürgermeisterin',
         'baron', 'baronin', 'freiherr', 'freifrau', 'jarl', 'häuptling', 'fürstbischof', 'äbtissin', 'schwester'}


def ist_nachname_eintrag(e):
    return bool(e['abschnitt'].startswith(('Nachnamen', 'Doppelnach'))
                or re.search(r'familienname|nachname', (e['herkunft'] or ''), re.I)
                or (e['abschnitt'].startswith('Historische') and re.search(r'familienname|beiname', e.get('unterabschnitt') or '', re.I))
                or (e['abschnitt'].startswith('Historische') and re.match(r"(Ó |O'|Mac|Mc|Fitz|von |de |van |ap |ferch |Ní |Nic )", e['name'])))
OBERGRENZE = 5


def opt(a, n, default=None):
    if n in a:
        i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    return default


def ohne_akzente(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


def koelner(s):
    """Kölner Phonetik (klangliche Ähnlichkeit deutscher und eingedeutschter Namen)."""
    s = ohne_akzente(s).upper().replace('ß', 'S')
    s = re.sub('[^A-Z]', '', s)
    if not s:
        return ''
    code = []
    for i, c in enumerate(s):
        v = s[i - 1] if i else ''
        n = s[i + 1] if i + 1 < len(s) else ''
        if c in 'AEIJOUY': k = '0'
        elif c == 'H': k = ''
        elif c == 'B': k = '1'
        elif c == 'P': k = '3' if n == 'H' else '1'
        elif c in 'DT': k = '8' if n in 'CSZ' else '2'
        elif c in 'FVW': k = '3'
        elif c in 'GKQ': k = '4'
        elif c == 'C':
            if i == 0: k = '4' if n in 'AHKLOQRUX' else '8'
            else: k = '8' if v in 'SZ' or n not in 'AHKOQUX' else '4'
        elif c == 'X': k = '8' if v in 'CKQ' else '48'
        elif c == 'L': k = '5'
        elif c in 'MN': k = '6'
        elif c == 'R': k = '7'
        elif c in 'SZ': k = '8'
        else: k = ''
        code.append(k)
    out = ''
    for k in ''.join(code):
        if not out or out[-1] != k:
            out += k
    return out[0] + out[1:].replace('0', '') if out else ''


def lev(a, b):
    a, b = ohne_akzente(a.lower()), ohne_akzente(b.lower())
    if abs(len(a) - len(b)) > 3:
        return 9
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def aehnlich(a, b):
    if a.lower() == b.lower():
        return 'gleich'
    if ohne_akzente(a.lower()) == ohne_akzente(b.lower()):
        return 'gleich bis auf Akzente'
    d = lev(a, b)
    if koelner(a) == koelner(b) and len(a) > 2 and ohne_akzente(a)[0].lower() == ohne_akzente(b)[0].lower() and d <= 3:
        return 'gleicher Klang'
    if d == 1 or (d == 2 and min(len(a), len(b)) >= 6):
        return f'Schreibabstand {d}'
    return None


# ------------------------------------------------------------------ Register

JG_RE = re.compile(r'^\*([^*:]+):\*\s*(.*)$')
LABEL_RE = re.compile(r'^\*\*([^*]+):\*\*\s*(.*)$')
NAME_RE = re.compile(r'^\s*(.+?)\s*(?:\*\*\((\d+)\)\*\*)?\s*$')


def register_finden(vault, welt, pfad=None):
    if pfad:
        return pfad
    kand = sorted(glob.glob(os.path.join(vault, welt, '**', 'Namensregister*.md'), recursive=True))
    if not kand:
        sys.exit('Kein Namensregister gefunden (Namensregister*.md). Mit --register angeben.')
    return kand[0]


def register_lesen(pfad):
    eintraege, abschnitt, herkunft = [], None, None
    jahrgaenge = []
    for zeile in open(pfad, encoding='utf-8'):
        z = zeile.rstrip('\n')
        if z.startswith('**Jahrgangsgruppen**'):
            jahrgaenge = re.findall(r'\*\*([^*]+)\*\*\s*\(', z)
        if z.startswith('## '):
            abschnitt = re.sub(r'^\d+\s*·\s*', '', z[3:]).replace('*(Entwurf)*', '').strip(); herkunft = None; continue
        if z.startswith('### '):
            herkunft = z[4:].replace('*(Entwurf)*', '').strip(); continue
        if not abschnitt or not z.strip() or z.startswith('|') or z.startswith('#') or z.startswith('---'):
            continue
        if abschnitt.lower().startswith(('zahlen', 'scherz')):
            continue
        jg, her, rest = None, herkunft, z
        m = JG_RE.match(z)
        if m:
            label, rest = m.group(1).strip(), m.group(2)
            if re.search(r'\d{4}|zeitlos|vor |nach ', label):
                jg = label
            else:
                her = label
        m = LABEL_RE.match(rest)
        if m:
            her = (her + ' · ' if her else '') + m.group(1).strip(); rest = m.group(2)
        if rest.startswith('**') or len(rest.split(',')) < 2 and not re.search(r'\*\*\(\d+\)\*\*', rest):
            continue  # Fließtext, keine Namensliste
        for teil in rest.split(','):
            m = NAME_RE.match(teil)
            if not m:
                continue
            name = m.group(1).strip().strip('*').strip()
            if not name or len(name) > 40 or len(name.split()) > 2 and abschnitt.startswith('Vornamen') or ' ' in name and abschnitt.startswith('Vornamen') and not all(w[:1].isupper() for w in name.split()):
                continue
            eintraege.append({'name': name, 'abschnitt': abschnitt, 'herkunft': her, 'jahrgang': jg, 'unterabschnitt': herkunft,
                              'zaehler': int(m.group(2)) if m.group(2) else 0})
    return eintraege, jahrgaenge


def jg_passt(jg, jahr):
    if jahr is None or not jg:
        return True
    if 'zeitlos' in jg:
        return True
    m = re.match(r'vor (\d{4})', jg)
    if m: return jahr < int(m.group(1)) + 2
    m = re.match(r'nach (\d{4})', jg)
    if m: return jahr > int(m.group(1)) - 2
    m = re.match(r'(\d{4})\D+(\d{4})', jg)
    if m: return int(m.group(1)) - 2 <= jahr <= int(m.group(2)) + 2
    return True


# ------------------------------------------------------------------ Personen

def zerlegen(voll):
    teile = [t for t in voll.replace('  ', ' ').split(' ') if t]
    while teile and teile[0].lower() in TITEL:
        teile = teile[1:]
    if not teile:
        return None, None
    if len(teile) == 1:
        return teile[0], None
    return teile[0], ' '.join(teile[1:])


def personen_lesen(vault, welt, pfad=None):
    leute = {}
    wp = os.path.join(vault, welt)
    for j in ([pfad] if pfad else glob.glob(os.path.join(wp, '**', 'personen.json'), recursive=True)):
        try:
            for p in json.load(open(j, encoding='utf-8')):
                leute.setdefault(p['name'], {'name': p['name'], 'alter': p.get('alter'), 'gruppen': set(), 'quelle': 'personen.json'})
                for k in ('band', 'abschnitt', 'rolle'):
                    if p.get(k): leute[p['name']]['gruppen'].add(str(p[k]))
        except Exception:
            pass
    for f in glob.glob(os.path.join(wp, '**', '*.md'), recursive=True):
        try:
            t = open(f, encoding='utf-8', errors='replace').read(2500)
        except Exception:
            continue
        if not re.search(r'^typ:\s*"?(person|figur)', t, re.M):
            continue
        name = os.path.basename(f)[:-3]
        e = leute.setdefault(name, {'name': name, 'alter': None, 'gruppen': set(), 'quelle': 'notiz'})
        for feld in ('organisation', 'viertel', 'fraktion', 'heimat'):
            m = re.search(rf'^{feld}:\s*(.*)$', t, re.M)
            if m:
                e['gruppen'].update(re.findall(r'\[\[([^\]|\\]+)', m.group(1)))
        m = re.search(r'^alter:\s*(\d+)', t, re.M)
        if m and not e['alter']:
            e['alter'] = int(m.group(1))
    return list(leute.values())


def in_gruppe(p, gruppe):
    g = gruppe.lower()
    return any(g in x.lower() for x in p['gruppen'])


# ------------------------------------------------------------------ Befehle

def scherznamen_lesen(pfad):
    """Volle Namen aus dem Abschnitt Scherznamen (gezählt wird dort von Hand, nicht über die Personen)."""
    namen, drin = set(), False
    for z in open(pfad, encoding='utf-8'):
        if z.startswith('## '):
            drin = 'scherz' in z.lower(); continue
        if drin:
            for t in re.split(r',|\bund\b|:', re.sub(r'\*\*\(\d+\)\*\*|\*', '', z)):
                t = t.strip(' .\n')
                if t and len(t.split()) >= 2 and t[0].isupper():
                    namen.add(ohne_akzente(t.lower()))
    return namen


def bereinigen(voll, vornamen):
    """Rollen vor dem Namen weglassen („Geschäftsführerin Jenna Maddox“ → „Jenna Maddox“)."""
    teile = voll.split()
    while len(teile) >= 2 and teile[0] not in vornamen and teile[1] in vornamen:
        teile = teile[1:]
    if len(teile) > 2 and ' '.join(teile[:2]) in vornamen:   # Vorname mit Leerzeichen („Mehmet Ali“)
        teile = ['\u00a0'.join(teile[:2])] + teile[2:]
    return ' '.join(teile)


def baende_text(vault, welt):
    t = []
    for f in glob.glob(os.path.join(vault, welt, '**', 'Bände', '*.md'), recursive=True):
        b = os.path.basename(f)
        if b.startswith(('Namensregister', 'Vorbildband')):
            continue
        try:
            t.append(open(f, encoding='utf-8', errors='replace').read())
        except Exception:
            pass
    return '\n'.join(t)


def cmd_stand(a):
    out = opt(a, '--json'); reg = opt(a, '--register'); pp = opt(a, '--personen')
    vault, welt = a[0], a[1]
    eintraege, _ = register_lesen(register_finden(vault, welt, reg))
    leute = personen_lesen(vault, welt, pp)
    regpfad = register_finden(vault, welt, reg)
    scherz = scherznamen_lesen(regpfad)
    vornamen = {e['name'] for e in eintraege if not ist_nachname_eintrag(e)}
    nachnamen = {e['name'] for e in eintraege if ist_nachname_eintrag(e)}
    gesehen = set()
    vor, nach = collections.Counter(), collections.Counter()
    for p in leute:
        name = bereinigen(p['name'], vornamen)
        if ohne_akzente(name.lower()) in scherz or name in gesehen:
            continue
        gesehen.add(name)
        v, n = zerlegen(name)
        v = v.replace('\u00a0', ' ') if v else v
        if n and n not in nachnamen and n in vornamen:   # zweiter Name ist ein Vorname (Vatersname, „Ieuan Madoc“)
            vor[n] += 1; n = None
        if v:
            for x in v.split('-') if '-' in v and v not in {e['name'] for e in eintraege} else [v]:
                vor[x] += 1
        if n:
            nach[n] += 1
    erste = {}
    for e in eintraege:
        erste.setdefault((e['name'], 'nach' if ist_nachname_eintrag(e) else 'vor'), e)
    abw, fehlt = [], []
    for (name, art), e in erste.items():
        ist = (nach if art == 'nach' else vor).get(name, 0)
        if ist != e['zaehler']:
            abw.append({'name': name, 'art': art, 'register': e['zaehler'], 'gezaehlt': ist})
    # Register zählt mehr als die Personennotizen: Personen, die nur im Fließtext der Bände stehen
    # (ohne eigene Notiz), zählt das Register von Hand mit. Steht der Name als ganzes Wort in den Bänden,
    # ist das kein Fehler, sondern geht in die Liste nur_im_fliesstext.
    text = baende_text(vault, welt)
    fliess = [x for x in abw if x['gezaehlt'] < x['register']
              and re.search(r'(?<![\w-])' + re.escape(x['name']) + r'(?![\w-])', text)]
    abw = [x for x in abw if x not in fliess]
    bekannt = {k for k in erste}
    for name, c in vor.items():
        if (name, 'vor') not in bekannt:
            fehlt.append({'name': name, 'art': 'vor', 'gezaehlt': c})
    for name, c in nach.items():
        if (name, 'nach') not in bekannt:
            fehlt.append({'name': name, 'art': 'nach', 'gezaehlt': c})
    voll = collections.Counter(ohne_akzente(p['name'].lower()) for p in leute)
    res = {'register_eintraege': len(eintraege), 'personen': len(leute),
           'zaehler_abweichend': sorted(abw, key=lambda x: -abs(x['gezaehlt'] - x['register'])),
           'ohne_registereintrag': sorted(fehlt, key=lambda x: -x['gezaehlt']),
           'nur_im_fliesstext': fliess,
           'gesperrt_oder_drueber': [x for x in abw if x['gezaehlt'] >= OBERGRENZE] +
                                    [{'name': n, 'gezaehlt': c} for n, c in (vor + nach).items() if c > OBERGRENZE],
           'voller_name_doppelt': [n for n, c in voll.items() if c > 1],
           'hinweis': 'Gezählt wird aus personen.json und Personennotizen (Rollen vor dem Namen weggelassen, Scherznamen ausgenommen); was nur im Fließtext der Bände steht, steht unter nur_im_fliesstext. Abweichungen können auch an der Zählung liegen '
                      '(Titel, zusammengesetzte Namen, Familien-Ausnahme) – jede vor einer Korrektur prüfen.'}
    kurz = {k: (len(v) if isinstance(v, list) else v) for k, v in res.items() if k != 'hinweis'}
    js = json.dumps(res, ensure_ascii=False, indent=1)
    if out:
        open(out, 'w', encoding='utf-8').write(js); print(json.dumps(kurz, ensure_ascii=False, indent=1))
    else:
        print(js)


def pruef_daten(a):
    reg = opt(a, '--register'); pp = opt(a, '--personen')
    vault, welt = a[0], a[1]
    eintraege, jg = register_lesen(register_finden(vault, welt, reg))
    return eintraege, jg, personen_lesen(vault, welt, pp)


def bewerten(voll, jahr, gruppe, eintraege, leute):
    v, n = zerlegen(voll)
    befunde = []
    def reg(name, nach):
        return [e for e in eintraege if e['name'].lower() == (name or '').lower()
                and (bool(ist_nachname_eintrag(e)) == nach or e['abschnitt'].startswith('Historische'))]
    for teil, nach in ((v, False), (n, True)):
        if not teil:
            continue
        r = reg(teil, nach)
        if not r:
            befunde.append(('Rückfrage', f'„{teil}“ steht nicht im Register – erst eintragen, dann verwenden (Grundsatz: Register führt).'))
            continue
        z = max(e['zaehler'] for e in r)
        if z >= OBERGRENZE:
            befunde.append(('Fehler', f'„{teil}“ ist gesperrt (Zähler {z}); Ausnahme nur bei festgehaltener Familie.'))
        elif z:
            befunde.append(('Hinweis', f'„{teil}“ bereits {z}× vergeben.'))
        if not nach and jahr and not any(jg_passt(e['jahrgang'], jahr) for e in r):
            befunde.append(('Fehler', f'„{teil}“ passt nicht zum Geburtsjahr {jahr} (Register: '
                                      f'{", ".join(sorted({e["jahrgang"] or "ohne Jahrgang" for e in r}))}).'))
        herk = sorted({e['herkunft'] or '' for e in r})
        befunde.append(('Info', f'„{teil}“: {r[0]["abschnitt"]} · {", ".join(h for h in herk if h)}'))
    va = ohne_akzente(voll.lower())
    for p in leute:
        if ohne_akzente(p['name'].lower()) == va or (zerlegen(p['name']) == (v, n)):
            befunde.append(('Fehler', f'Voller Name schon vergeben: {p["name"]}'
                                      f'{" (" + str(p["alter"]) + ")" if p["alter"] else ""}.'))
    nah = []
    for p in leute:
        pv, pn = zerlegen(p['name'])
        if not pv:
            continue
        g = bool(gruppe and in_gruppe(p, gruppe))
        for mein, sein, was in ((v, pv, 'Vorname'), (n, pn, 'Nachname')):
            if mein and sein and mein != sein:
                art = aehnlich(mein, sein)
                if art and (g or art != f'Schreibabstand 2'):
                    nah.append((0 if g else 1, was, mein, sein, p['name'], art, g))
            elif mein and sein and mein == sein and g:
                nah.append((0, was, mein, sein, p['name'], 'gleich', g))
    nah.sort()
    gebuendelt = collections.OrderedDict()
    for _, was, mein, sein, wer, art, g in nah:
        k = (was, mein, sein, art, g)
        gebuendelt.setdefault(k, []).append(wer)
    for (was, mein, sein, art, g), wer in list(gebuendelt.items())[:12]:
        liste = ', '.join(wer[:4]) + (f' und {len(wer) - 4} weitere' if len(wer) > 4 else '')
        befunde.append(('Fehler' if g and art in ('gleich', 'gleicher Klang', 'gleich bis auf Akzente') else 'Hinweis',
                        f'{was} „{mein}“ ~ „{sein}“ ({art}) bei {liste}{" – in derselben Gruppe" if g else ""}.'))
    return befunde


def cmd_pruefen(a):
    jahr = opt(a, '--jahr'); gruppe = opt(a, '--gruppe')
    eintraege, jg, leute = pruef_daten(a)
    voll = a[2]
    bef = bewerten(voll, int(jahr) if jahr else None, gruppe, eintraege, leute)
    stufe = {'Fehler': 0, 'Rückfrage': 1, 'Hinweis': 2, 'Info': 3}
    bef.sort(key=lambda b: stufe[b[0]])
    ergebnis = 'nicht verwenden' if any(b[0] == 'Fehler' for b in bef) else \
               ('erst ins Register eintragen' if any(b[0] == 'Rückfrage' for b in bef) else 'verwendbar')
    print(json.dumps({'name': voll, 'jahr': jahr, 'gruppe': gruppe, 'ergebnis': ergebnis,
                      'befunde': [{'stufe': s, 'text': t} for s, t in bef]}, ensure_ascii=False, indent=1))


def cmd_vorschlagen(a):
    gesch = opt(a, '--geschlecht', 'w'); jahr = opt(a, '--jahr'); jahr = int(jahr) if jahr else None
    anzahl = int(opt(a, '--anzahl', '10')); gruppe = opt(a, '--gruppe')
    herkunft = opt(a, '--herkunft'); regional = opt(a, '--regional'); seed = int(opt(a, '--seed', '0'))
    eintraege, jg, leute = pruef_daten(a)
    rnd = random.Random(seed or None)
    abschn = {'w': 'Vornamen weiblich', 'm': 'Vornamen männlich', 'u': 'Vornamen unisex'}[gesch]
    hk = [h.strip().lower() for h in herkunft.split(',')] if herkunft else None
    rg = [h.strip().lower() for h in regional.split(',')] if regional else []
    def ok_h(e):
        return not hk or any(h in (e['herkunft'] or '').lower() for h in hk)
    def ist_regional(e):
        return any(h in (e['herkunft'] or '').lower() for h in rg)
    vorn = [e for e in eintraege if e['abschnitt'] == abschn and e['zaehler'] < OBERGRENZE and jg_passt(e['jahrgang'], jahr) and ok_h(e)]
    nachn = [e for e in eintraege if e['abschnitt'] == 'Nachnamen' and e['zaehler'] < OBERGRENZE]
    if not vorn or not nachn:
        sys.exit('Keine passenden Registereinträge (Herkunft/Jahrgang zu eng?).')
    gewicht = lambda e: 1.0 / (1 + e['zaehler']) ** 2
    gruppe_leute = [p for p in leute if gruppe and in_gruppe(p, gruppe)]
    vorhandene = {ohne_akzente(p['name'].lower()) for p in leute}
    out, versuche = [], 0
    while len(out) < anzahl and versuche < anzahl * 200:
        versuche += 1
        v = rnd.choices(vorn, weights=[gewicht(e) for e in vorn])[0]
        # Grundsatz Kombination: regionaler Vorname mit überregionalem Nachnamen und umgekehrt
        pool = [e for e in nachn if not rg or ist_regional(e) != ist_regional(v)] or nachn
        n = rnd.choices(pool, weights=[gewicht(e) for e in pool])[0]
        voll = f"{v['name']} {n['name']}"
        if ohne_akzente(voll.lower()) in vorhandene or any(voll == o['name'] for o in out):
            continue
        if any(aehnlich(v['name'], zerlegen(p['name'])[0] or '') in ('gleich', 'gleicher Klang', 'gleich bis auf Akzente')
               or aehnlich(n['name'], zerlegen(p['name'])[1] or '') in ('gleich', 'gleicher Klang', 'gleich bis auf Akzente')
               for p in gruppe_leute):
            continue
        if any(aehnlich(v['name'], o['vorname']) for o in out):
            continue
        out.append({'name': voll, 'vorname': v['name'], 'nachname': n['name'],
                    'herkunft': f"{v['herkunft']} / {n['herkunft']}", 'jahrgang': v['jahrgang'] or 'ohne',
                    'zaehler': f"{v['zaehler']} / {n['zaehler']}",
                    'regional': f"{'regional' if ist_regional(v) else 'überregional'} / {'regional' if ist_regional(n) else 'überregional'}" if rg else None})
    print(json.dumps({'geschlecht': gesch, 'jahr': jahr, 'gruppe': gruppe, 'vorschlaege': out,
                      'hinweis': 'Vorschläge sind frei; vor der Verwendung ins Register eintragen (Zähler erhöhen).'},
                     ensure_ascii=False, indent=1))


def cmd_register(a):
    ab = opt(a, '--abschnitt'); her = opt(a, '--herkunft'); frei = '--frei' in a
    a = [x for x in a if x != '--frei']
    eintraege, jg, _ = pruef_daten(a + [])
    r = [e for e in eintraege if (not ab or ab.lower() in e['abschnitt'].lower())
         and (not her or her.lower() in (e['herkunft'] or '').lower()) and (not frei or e['zaehler'] == 0)]
    print(json.dumps({'jahrgangsgruppen': jg, 'anzahl': len(r), 'eintraege': r[:400]}, ensure_ascii=False, indent=1))


def main():
    if len(sys.argv) < 4:
        print(__doc__); sys.exit(1)
    cmd, a = sys.argv[1], sys.argv[2:]
    {'stand': cmd_stand, 'pruefen': cmd_pruefen, 'vorschlagen': cmd_vorschlagen,
     'register': cmd_register}.get(cmd, lambda _: sys.exit(__doc__))(a)


if __name__ == '__main__':
    main()
