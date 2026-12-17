#!/usr/bin/env python3
"""Ausnahmenregister: erkennt, ob ein Befund durch eine genehmigte Ausnahme gedeckt ist.

Eine bloße Wortähnlichkeit unterdrückt keinen Befund. Als gedeckt gilt ein Befund nur, wenn
beides zutrifft:
  - das im Ausnahme-Eintrag genannte Dokument ist auch das Dokument des Befunds,
  - das Element des Eintrags deckt sich deutlich mit dem Befund (mindestens drei gemeinsame
    bedeutungstragende Wörter und ein Drittel des Elements).
Alles andere bleibt sichtbar: entweder als offener Befund oder als unklare Zuordnung mit
Prüfbedarf.

Nennt die Dokumentspalte Bände in Backticks, muss jedes Dokument des Befunds darunter fallen;
`*` ist als Platzhalter erlaubt (`Viertelband_*.md`).
"""
import fnmatch
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modell import norm
from zuordnung import worte

REGISTER = '10 Welten/Firbrook/Bände/Ausnahmenregister.md'


def lesen(vault):
    pfad = os.path.join(vault, REGISTER.replace('/', os.sep))
    if not os.path.exists(pfad):
        return [], 'Ausnahmenregister nicht gefunden'
    eintraege, abschnitt = [], ''
    with open(pfad, encoding='utf-8', errors='replace') as f:
        for zeile in f:
            if zeile.startswith('## '):
                abschnitt = zeile[3:].strip()
                continue
            if not zeile.startswith('|'):
                continue
            zellen = [z.strip() for z in zeile.strip().strip('|').split('|')]
            if len(zellen) < 5 or not zellen[0] or set(zellen[0]) <= set('-: '):
                continue
            if zellen[0].lower().startswith('element'):
                continue
            eintraege.append({'abschnitt': abschnitt, 'element': zellen[0],
                              'dokument': zellen[1], 'regel': zellen[2],
                              'grund': zellen[3], 'datum': zellen[4],
                              'quelle': REGISTER, 'zeile': zeile.strip()})
    return eintraege, None


def _dateien(befund):
    namen = set()
    for f in befund.get('files') or []:
        if f:
            namen.add(norm(f))
            namen.add(norm(f.rsplit('/', 1)[-1]))
            namen.add(norm(re.sub(r'\.md$', '', f.rsplit('/', 1)[-1])))
    return {n for n in namen if n}


def _stamm(pfad):
    """Dateiname ohne Ordner und ohne .md, klein geschrieben."""
    return re.sub(r'\.md$', '', str(pfad).strip().rsplit('/', 1)[-1]).lower()


def _benannte_dokumente(dokument):
    """Dokumente, die ein Eintrag in Backticks nennt (auch mit * als Platzhalter)."""
    return [_stamm(d) for d in re.findall(r'`([^`]+)`', dokument or '') if d.strip()]


def dokument_deckung(befund, eintrag):
    """Deckt die Dokumentspalte des Eintrags die Dokumente des Befunds?

    Nennt der Eintrag Dokumente in Backticks, muss jedes Dokument des Befunds darunter fallen
    (Platzhalter wie `Viertelband_*.md` erlaubt). Ein Eintrag für Viertelband Nord und Ost deckt
    also keinen Befund, der zusätzlich die Viertelbände Altstadt und West nennt. Ohne Backticks
    gilt der bisherige Vergleich über den Wortlaut der Dokumentspalte.
    """
    staemme = {_stamm(f) for f in (befund.get('files') or []) if f}
    if not staemme:
        return False
    benannt = _benannte_dokumente(eintrag.get('dokument'))
    if benannt:
        return all(any(fnmatch.fnmatchcase(s, muster) for muster in benannt) for s in staemme)
    dok = norm(eintrag.get('dokument'))
    dateien = _dateien(befund)
    return any(d and (d in dok or dok in d) for d in dateien) or \
        any(norm(f.rsplit('/', 1)[-1]) in dok for f in (befund.get('files') or []))


def pruefen(befund, eintraege):
    """Gibt (ausnahme, unklar) zurück; ausnahme nur bei Dokument- und Elementdeckung."""
    text = ' '.join(str(befund.get(k) or '') for k in ('title', 'description', 'evidence'))
    tw = worte(text)
    beste, unklar = None, None
    for e in eintraege:
        dok_treffer = dokument_deckung(befund, e)
        ew = worte(e['element'])
        gemeinsam = ew & tw
        element_treffer = len(gemeinsam) >= 3 and len(gemeinsam) / max(len(ew), 1) >= 0.3
        if dok_treffer and element_treffer:
            eintrag = dict(e, gemeinsam=sorted(gemeinsam))
            if not beste or len(gemeinsam) > len(beste['gemeinsam']):
                beste = eintrag
        elif dok_treffer or element_treffer:
            if not unklar or len(gemeinsam) > len(unklar.get('gemeinsam') or []):
                unklar = dict(e, gemeinsam=sorted(gemeinsam), nur_dokument=dok_treffer)
    return beste, unklar
