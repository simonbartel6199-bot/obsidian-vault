#!/usr/bin/env python3
"""Verwaltet die Berichte der Nachtprüfung (Simon, 26.12.2026): löscht abgearbeitete und fasst liegen gebliebene zusammen.

  berichte.py offen <vault> --welt <Name>              offene Punkte mit Kennung auflisten
  berichte.py abhaken <vault> --welt <Name> <Kennung>…  Punkte als erledigt abhaken
  berichte.py fertig <vault> [--welt <Name>]           löschen und zusammenfassen (ohne --welt: jede Welt für sich)

Jeder Punkt eines Berichts ist ein Kästchen „- [ ] …“ (Unterpunkte eingerückt darunter). Es gilt je Welt:
  1. Ein Bericht ohne offenes Kästchen ist abgearbeitet und wird gelöscht.
  2. Bleibt mehr als ein Bericht übrig, wandern die offenen Punkte der älteren in den neuesten, unter
     „Noch offen aus früheren Berichten“ mit dem Datum ihres Berichts; die älteren werden gelöscht.
Es liegt also höchstens ein Bericht je Welt im Vault, und kein offener Punkt geht verloren. Berichte ohne die Eigenschaft
„abarbeiten: true“ und Berichte, in denen Claudes Lesung noch fehlt, bleiben unberührt. Die Geschichte steht in git.
"""
import argparse, hashlib, os, re, unicodedata

MARKE = '<!-- INHALT -->'
FRUEHER = '## Noch offen aus früheren Berichten'
KASTEN = re.compile(r'^- \[([ xX])\] ')
FP = re.compile(r'\s*%%fp:([0-9a-f]+)%%')
BEFUND = re.compile(r'^- (?=\*\*(?:Widerspruch|Fehler|Dopplung|Rückfrage|Hinweis|Verstoß)\b)')


def lesen(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def schreiben(p, t):
    with open(p, 'w', encoding='utf-8') as f:
        f.write(t)


def als_kaestchen(text):
    """Befundzeilen „- **Widerspruch** · …“ werden zu Kästchen."""
    return '\n'.join(BEFUND.sub('- [ ] ', z) for z in text.split('\n'))


def berichte(vault, welt=None):
    """{Welt: [(Datum, Pfad)]} aller Berichte zum Abarbeiten, ältester zuerst."""
    inbox = os.path.join(vault, '00 Inbox'); out = {}
    for f in sorted(os.listdir(inbox)) if os.path.isdir(inbox) else []:
        m = re.match(r'Nachtprüfung (\D.*?) (\d{4}-\d\d-\d\d)\b.*\.md$', unicodedata.normalize('NFC', f))
        if not m or (welt and m[1] != welt):
            continue
        t = lesen(os.path.join(inbox, f))
        if re.search(r'^abarbeiten: true$', t.split('\n---', 1)[0], re.M) and MARKE not in t:
            out.setdefault(m[1], []).append((m[2], os.path.join(inbox, f)))
    return {w: sorted(x) for w, x in out.items()}


def kennung(text):
    m = FP.search(text)
    return m[1][:6] if m else hashlib.sha1(re.sub(r'\W+', '', KASTEN.sub('', text)).lower().encode()).hexdigest()[:6]


def punkte(text, datum):
    """[(offen, Herkunftsdatum, Kennung, Block)] – ein Block ist die Kästchenzeile mit ihren eingerückten Zeilen."""
    out, herkunft, zeilen, i = [], datum, text.split('\n'), 0
    while i < len(zeilen):
        z = zeilen[i]
        if z.startswith('## '):
            herkunft = datum
        m = re.match(r'### Aus dem Bericht vom (\d{4}-\d\d-\d\d)', z)
        if m:
            herkunft = m[1]
        k = KASTEN.match(z); i += 1
        if k:
            block = [z]
            while i < len(zeilen) and re.match(r'\s+\S', zeilen[i]):
                block.append(zeilen[i]); i += 1
            out.append((k[1] == ' ', herkunft, kennung(z), '\n'.join(block)))
    return out


def abhaken(text, kennungen):
    n, out = 0, []
    for z in text.split('\n'):
        if z.startswith('- [ ] ') and kennung(z) in kennungen:
            z = '- [x] ' + z[6:]; n += 1
        out.append(z)
    return '\n'.join(out), n


def geloeste_abhaken(vault, welt, fingerabdruecke):
    """Hakt Skriptbefunde ab, die der neue Lauf nicht mehr meldet."""
    n = 0
    for _, p in berichte(vault, welt).get(welt, []):
        t = lesen(p)
        weg = {m[1][:6] for z in t.split('\n') if z.startswith('- [ ] ') for m in [FP.search(z)] if m and m[1] not in fingerabdruecke}
        if weg:
            t, k = abhaken(t, weg); schreiben(p, t); n += k
    return n


def einfuegen(text, neue):
    """Setzt [(Datum, Kennung, Block)] in den Abschnitt „Noch offen aus früheren Berichten“; was schon da steht, nicht doppelt."""
    da = {k for _, _, k, _ in punkte(text, '')}
    gruppen = {}
    for d, k, b in neue:
        if k not in da:
            da.add(k); gruppen.setdefault(d, []).append(b)
    if not gruppen:
        return text
    kopf, rest = text, ''
    m = re.search(r'^' + re.escape(FRUEHER) + r'\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    if m:   # vorhandene Gruppen übernehmen
        datum = None
        for teil in re.split(r'^(?=### )', m[1], flags=re.M):
            g = re.match(r'### Aus dem Bericht vom (\S+)\n(.*)', teil, re.S)
            if g and g[2].strip():
                gruppen.setdefault(g[1], []).insert(0, g[2].strip('\n'))
        kopf, rest = text[:m.start()], text[m.end():]
    else:   # vor den Gesamtstand, sonst ans Ende
        m = re.search(r'^## (?:Gesamtstand|Alle Befunde)', text, re.M)
        if m:
            kopf, rest = text[:m.start()], text[m.start():]
    teil = [FRUEHER, '']
    for d in sorted(gruppen, reverse=True):
        teil += [f'### Aus dem Bericht vom {d}', '', '\n'.join(gruppen[d]), '']
    return kopf.rstrip('\n') + '\n\n' + '\n'.join(teil) + ('\n' + rest if rest else '')


def fertig(vault, welt=None):
    meldungen = []
    for w, liste in sorted(berichte(vault, welt).items()):
        bleibt = []
        for d, p in liste:
            if any(o for o, *_ in punkte(lesen(p), d)):
                bleibt.append((d, p))
            else:
                os.remove(p); meldungen.append(f'{w}: Bericht {d} abgearbeitet, gelöscht')
        if len(bleibt) > 1:
            ziel = bleibt[-1][1]; neue = [(h, k, b) for d, p in reversed(bleibt[:-1]) for o, h, k, b in punkte(lesen(p), d) if o]
            schreiben(ziel, einfuegen(lesen(ziel), neue))
            for d, p in bleibt[:-1]:
                os.remove(p)
            meldungen.append(f"{w}: {len(bleibt)} Berichte zusammengefasst in {os.path.basename(ziel)[:-3]}")
        if bleibt:
            meldungen.append(f"{w}: {sum(o for o, *_ in punkte(lesen(bleibt[-1][1]), bleibt[-1][0]))} Punkte offen")
    return meldungen


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    for n in ('offen', 'abhaken', 'fertig'):
        a = sub.add_parser(n); a.add_argument('vault'); a.add_argument('--welt', required=n != 'fertig')
        if n == 'abhaken':
            a.add_argument('kennung', nargs='+')
    a = ap.parse_args()
    if a.cmd == 'fertig':
        print('\n'.join(fertig(a.vault, a.welt)) or 'Keine Berichte zum Abarbeiten.')
        return
    liste = berichte(a.vault, a.welt).get(a.welt, []); n = 0
    for d, p in liste:
        t = lesen(p)
        if a.cmd == 'abhaken':
            t, k = abhaken(t, set(a.kennung)); n += k
            if k:
                schreiben(p, t)
        else:
            for o, h, k, b in punkte(t, d):
                if o:
                    n += 1; print(f'{k} · {h} · {FP.sub("", b)[6:]}')
    print(f"{n} Punkte {'abgehakt' if a.cmd == 'abhaken' else 'offen'}")


if __name__ == '__main__':
    main()
