"""Nachbearbeitung der Stichwortnotizen (läuft in alle_notizen.sh nach allen Generatoren).

1. Aufräumen: Stichwortnotizen, die in diesem Lauf kein Generator mehr geschrieben hat
   (älter als die Marke .laufbeginn), werden gelöscht. Notizen mit Tag `handgepflegt` bleiben.
2. Sammelaliase: Ein Alias, der auf mehreren Notizen steht, bleibt nur bei der Organisation,
   der Straße oder dem Platz und wird bei Bauwerken und Ensembles entfernt.
3. Verbunden mit: Nennt eine Notiz in Kurz oder Stichworte eine andere Notiz über deren Namen
   oder einen mehrwortigen Alias, ohne sie zu verlinken, kommt der Link unter „Verbunden mit“.

4. Rückverweise für Notizen ohne eingehenden Link.
5. Kanonstatus: `dokumentart: abgeleitet` in jede Stichwortnotiz (außer handgepflegt).

Aufruf: python3 nachbearbeitung.py   (im Ordner Werkzeuge)
"""
import os, re, collections

HIER = os.path.dirname(os.path.abspath(__file__))
ST = os.path.join(HIER, '..', 'Stichworte')
MARKE = os.path.join(HIER, '.laufbeginn')

def lesen(p):
    return open(p, encoding='utf-8').read()

def frontmatter(t):
    m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
    return m.group(1) if m else ''

def feld(fm, name):
    m = re.search(r'^' + name + r': (.*)$', fm, re.M)
    return m.group(1).strip() if m else ''

def liste(wert):
    return [x.strip().strip('"') for x in re.findall(r'"[^"]*"|[^,\[\]]+', wert) if x.strip().strip('"')]

# ---- 1. Aufräumen ----
geloescht = []
if os.path.exists(MARKE):
    grenze = os.path.getmtime(MARKE)
    for root, _, fs in sorted(os.walk(ST)):
        for f in sorted(fs):
            if not f.endswith('.md'):
                continue
            p = os.path.join(root, f)
            t = lesen(p)
            tags = feld(frontmatter(t), 'tags')
            if 'stichwort' in tags and 'handgepflegt' not in tags and os.path.getmtime(p) < grenze:
                os.remove(p); geloescht.append(f[:-3])
print('Aufgeräumt:', len(geloescht), geloescht[:20])

# ---- Bestand einlesen ----
notizen = {}
for root, _, fs in sorted(os.walk(ST)):
    for f in sorted(fs):
        if f.endswith('.md'):
            p = os.path.join(root, f)
            t = lesen(p); fm = frontmatter(t)
            notizen[f[:-3]] = dict(pfad=p, text=t, typ=feld(fm, 'typ'), aliases=liste(feld(fm, 'aliases')),
                                   tags=feld(fm, 'tags'))

# ---- 2. Sammelaliase ----
VORRANG = ('organisation', 'straße', 'platz', 'gewässer', 'viertel', 'dorf')
wo = collections.defaultdict(list)
for n, d in notizen.items():
    for a in d['aliases']:
        wo[a.lower()].append(n)
namen = {n.lower(): n for n in notizen}
entfernt = 0
for a, ns in wo.items():
    if a in namen and namen[a] not in ns:
        ns = [namen[a]] + ns          # Alias gleich dem Namen einer anderen Notiz: die Notiz mit dem Namen behält ihn
    if len(ns) < 2:
        continue
    behalten = [namen[a]] if a in namen else ([n for n in ns if notizen[n]['typ'] in VORRANG] or ns[:1])
    for n in ns:
        if n in behalten[:1] or 'handgepflegt' in notizen[n]['tags'] or a not in [x.lower() for x in notizen[n]['aliases']]:
            continue
        d = notizen[n]
        neu = [x for x in d['aliases'] if x.lower() != a]
        zeile = 'aliases: [' + ', '.join('"%s"' % x for x in neu) + ']'
        d['text'] = re.sub(r'^aliases: .*$', zeile, d['text'], count=1, flags=re.M)
        d['aliases'] = neu; entfernt += 1
print('Sammelaliase entfernt:', entfernt)

# ---- 3. Verbunden mit ----
ziele = {}
for n, d in notizen.items():
    if '(' not in n and len(n) >= 4:
        ziele.setdefault(n, n)
    for a in d['aliases']:
        if ' ' in a and len(a) >= 6 and not re.match(r'^(LU-P-|ST-|BS-|DK-|DV-)', a):
            ziele.setdefault(a, n)
mehrdeutig = {a for a in ziele if sum(1 for n, d in notizen.items() if a == n or a in d['aliases']) > 1}
muster = sorted((a for a in ziele if a not in mehrdeutig), key=len, reverse=True)
rx = re.compile(r'(?<![\w\[|-])(?<!Antenne )(' + '|'.join(re.escape(a) for a in muster) + r')(?![\w\]-])')

ergaenzt = 0
for n, d in notizen.items():
    if 'handgepflegt' in d['tags']:
        continue
    t = d['text']
    m_kurz = re.search(r'\n## Kurz\n(.*?)\n## Verbunden mit\n', t, re.S)
    if not m_kurz:
        continue
    koerper = re.sub(r'\[\[[^\]]*\]\]', ' ', m_kurz.group(1))
    verlinkt = set(re.findall(r'\[\[([^\]|#]+)', t))
    neu = []
    for m in rx.finditer(koerper):
        ziel = ziele[m.group(1)]
        if ziel != n and ziel not in verlinkt and ziel not in neu:
            neu.append(ziel)
    if not neu:
        continue
    def anhaengen(mm):
        zeile = mm.group(1).rstrip()
        zus = ' · '.join('[[%s]]' % z for z in neu)
        if zeile.strip() in ('-', ''):
            return '## Verbunden mit\n- ' + zus + '\n'
        return '## Verbunden mit\n' + zeile + ' · ' + zus + '\n'
    t = re.sub(r'## Verbunden mit\n([^\n]*)\n', anhaengen, t, count=1)
    d['text'] = t; ergaenzt += len(neu)
print('Links unter „Verbunden mit“ ergänzt:', ergaenzt)

for d in notizen.values():
    if lesen(d['pfad']) != d['text']:
        open(d['pfad'], 'w', encoding='utf-8').write(d['text'])

# ---- 4. Rückverweise für Notizen ohne eingehenden Link ----
# (Text nach Schritt 3 neu einlesen)
eingehend = collections.Counter()
links = {}
for n, d in notizen.items():
    ls = set(re.findall(r'\[\[([^\]|#]+)', d['text'])) - {n}
    links[n] = ls
    for z in ls: eingehend[z] += 1
rueck = 0
for n, d in notizen.items():
    if eingehend[n] or 'handgepflegt' in d['tags']:
        continue
    for z in sorted(links[n]):
        if z not in notizen or z == 'Lundharde' or 'handgepflegt' in notizen[z]['tags']:
            continue
        zt = notizen[z]['text']
        if '[[%s]]' % n in zt or '\n## Verbunden mit\n' not in zt:
            continue
        def anh(mm, n=n):
            zeile = mm.group(1).rstrip()
            return '## Verbunden mit\n' + ('- [[%s]]' % n if zeile.strip() in ('-', '') else zeile + ' · [[%s]]' % n) + '\n'
        notizen[z]['text'] = re.sub(r'## Verbunden mit\n([^\n]*)\n', anh, zt, count=1)
        rueck += 1
print('Rückverweise ergänzt:', rueck)
for d in notizen.values():
    if lesen(d['pfad']) != d['text']:
        open(d['pfad'], 'w', encoding='utf-8').write(d['text'])

# ---- 5. Kanonstatus ----
# Stichwortnotizen sind aus den Bänden abgeleitet: Eigenschaft `dokumentart: abgeleitet` direkt unter `typ`.
# Notizen mit Tag `handgepflegt` bleiben unberührt (dort setzt das Plugin Kanonstatus die Eigenschaft nach OK).
gesetzt = 0
for root, _, fs in sorted(os.walk(ST)):
    for f in sorted(fs):
        if not f.endswith('.md'):
            continue
        p = os.path.join(root, f)
        t = lesen(p); fm = frontmatter(t)
        if not fm or 'handgepflegt' in feld(fm, 'tags') or feld(fm, 'dokumentart') == 'abgeleitet':
            continue
        if re.search(r'^dokumentart:', fm, re.M):
            neu_fm = re.sub(r'^dokumentart:.*$', 'dokumentart: abgeleitet', fm, flags=re.M)
        elif re.search(r'^typ:', fm, re.M):
            neu_fm = re.sub(r'^(typ:.*)$', r'\1\ndokumentart: abgeleitet', fm, count=1, flags=re.M)
        else:
            neu_fm = 'dokumentart: abgeleitet\n' + fm
        open(p, 'w', encoding='utf-8').write(t.replace(fm, neu_fm, 1))
        gesetzt += 1
print('dokumentart gesetzt:', gesetzt)
