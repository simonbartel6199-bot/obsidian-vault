#!/usr/bin/env python3
"""Terminsammler: sammelt aus Bänden alles, was als Termin infrage kommt, und trägt es ins Terminregister ein.

  termine.py sammeln   <vault> "10 Welten/<Welt>" --band <Bandname> [...] [--schreiben] [--json x.json]
  termine.py abschluss <vault> [--vorher <git-ref>] [--nachher HEAD] [--schreiben]
  termine.py alle      <vault> "10 Welten/<Welt>" [--bericht "00 Inbox/…md"]

abschluss: findet Bände, die zwischen zwei Ständen vom Entwurf zum Kanon geworden sind (Überschrift verliert
„*(Entwurf)*“ bzw. dokumentart entwurf → kanon; ein neuer Band ohne Entwurfszeichen zählt auch) und sammelt aus
ihnen. Ohne --schreiben nur Ausgabe. Mit --schreiben kommen neue Kandidaten in den Abschnitt
„Neu gesammelt *(ungeprüft)*“ des Terminregisters; was dort oder in den anderen Abschnitten schon steht, nicht.
Nur Standardbibliothek (läuft auch in einer GitHub Action).
"""
import argparse, datetime as dt, json, os, re, subprocess, sys

WT = r'(?:montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonnabend|sonntag)'
MON = r'(?:januar|februar|märz|april|mai|juni|juli|august|september|oktober|november|dezember)'
ORD = r'(?:ersten|zweiten|dritten|vierten|letzten|1\.|2\.|3\.|4\.)'
ZEIT_STARK = [
    rf'\b(?:jeden|jede[ns]?|am|an|ab|bis)\s+(?:{ORD}\s+)?{WT}(?:en|s)?\b(?:\s+(?:im|des)\s+(?:monat|{MON})s?)?',
    rf'\b{WT}s\b', rf'\b(?:werk|sonn|feier)tags\b',
    rf'\b(?:\d{{1,2}}\.\s*)?{MON}\b', r'\b\d{1,2}\.\d{1,2}\.(?!\d)',
    r'\b(?:all)?jährlich\b', r'\bjedes\s+jahr\b', r'\beinmal\s+im\s+(?:jahr|monat)\b', r'\b(?:zweimal|dreimal)\s+(?:im|in\s+der|am)\s+(?:jahr|monat|woche|tag)\b',
    r'\b(?:täglich|wöchentlich|monatlich|vierteljährlich|halbjährlich)\b', r'\bjeden\s+(?:tag|abend|morgen|mittag|monat|winter|sommer|herbst|frühling)\b',
    r'\b(?:im|am|zum|zu|an|vor|nach)\s+(?:ersten\s+|zweiten\s+|dritten\s+|vierten\s+)?advent(?:s?sonntag)?\b', r'\badventszeit\b',
    r'\b(?:heilig(?:en)?\s*abend|christnacht|weihnacht(?:en|stag|sfeiertag)?|silvester|neujahr|dreikönig|ostern|osterm\w+|karfreitag|pfingsten|himmelfahrt|fronleichnam|allerheiligen|allerseelen|sankt\s+martin|martinstag|nikolaus(?:tag|abend)|fastnacht|fasching|karneval|lichtmess|johanni|erntedank|kirchweih|kerwe|kirmes|sonnwend\w*|wintersonnenwende|sommersonnenwende)\b',
    r'\b\d{1,2}(?::\d{2})?\s*(?:–\s*\d{1,2}(?::\d{2})?\s*)?uhr\b', r'\bzur\s+vollen\s+stunde\b',
    r'\b(?:in|außerhalb)\s+der\s+(?:schulferien|saison|nebensaison|hauptsaison)\b', r'\b(?:saisonstart|saisonende|saisoneröffnung)\b',
    r'\bim\s+(?:frühjahr|frühling|sommer|herbst|winter)\b',
]
ZEIT_RX = re.compile('|'.join(f'(?:{z})' for z in ZEIT_STARK), re.I)
CUE = (r'fest|feste|festes|feier|markt|märkte|konzert|konzerte|führung|führungen|übung|übungen|übungsabend|probe|proben|treffen|'
       r'turnier|rennen|lauf|umzug|prozession|ball|messe|gottesdienst|hochamt|andacht|vesper|gedenken|geläut|glockenspiel|'
       r'ausstellung|sprechstunde|sitzung|versammlung|wettbewerb|meisterschaft|derby|spiel|spieltag|training|dienstabend|'
       r'feuer|spieltag|festtag|markttag|gedenktag|aktionstag|ruhetag|öffnungszeit|übungsabend|liederabend|preis|verleihung|eröffnung|aufstellen|segnung|wallfahrt|'
       r'wallfahrt|schlittenfahrt|kutschfahrt|sonderfahrt|rundfahrt|tanz|kirmes|kerwe|fasching|stammtisch|basar|flohmarkt|auktion|versteigerung|zug|corso|parade|schießen|'
       r'regatta|chorprobe|kinderfeuerwehr|jugendfeuerwehr|festival|feierlichkeit|zeremonie|einweihung|jubiläum|aufführung|krippenspiel|'
       r'theater|lesung|vortrag|brauch|tradition|ritual|kirmes|weihe|gedenkfeier|kranzniederlegung|singen|blasen|schmücken|'
       r'anzünden|lichterkette|basteln|backen|frühschoppen|party|disco|tanzabend|vorführung|'
       r'wettkampf|derby|parade|feuerwerk|umtrunk|grillen|ausflug|pilgerfahrt')
CUE_RX = re.compile(rf'\b(?:[A-ZÄÖÜ][\wäöüß\'-]*?)?(?:{CUE})\b', re.I)
NAME_RX = re.compile(rf"\b([A-ZÄÖÜ][\wäöüß'-]*?(?:{CUE}))\b(?:\s+(?:der|des|am|im|auf\s+der|auf\s+dem|an\s+der)\s+[A-ZÄÖÜ][\wäöüß'-]+)?", re.I)
BOLD = re.compile(r'\*\*([^*]{3,80})\*\*')
LINK = re.compile(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]')
KEIN_TERMIN = re.compile(r'(?i)^(?:supermarkt|baumarkt|getränkemarkt|jahreslauf|ablauf|verlauf|wasserlauf|flusslauf|lebenslauf|'
                         r'hotel\b|gasthaus\b|gasthof\b|beispiel|adressen|baujahre)|(?:supermarkt|baumarkt|markthalle)$|'
                         r'(?:um|aus|ein|hand|ver|ab|an|zu|farbver|wasser)lauf\b|(?:auf|aus|lösch|schrift|last|schwerlastaus|lastenauf)zug\b|'
                         r'(?:gruppen|zug|schicht|verbands|ein|aus|geschäfts|betriebs)führung\b|\(\d{1,3}\)|\b(?:DLK|TLF|HLF|LF)\b')
# Für Stellen ohne Zeitangabe muss der Name nach einer Veranstaltung klingen
STARK = re.compile(r'(?i)(?:fest|feste|feier|markt|märkte|konzert|konzerte|ball|umzug|prozession|gottesdienst|messe|andacht|vesper|'
                   r'turnier|rennen|wettbewerb|meisterschaft|festival|ausstellung|brauch|tradition|gedenken|kirmes|kerwe|basar|'
                   r'auktion|versteigerung|wallfahrt|pilgerfahrt|parade|feuerwerk|aufführung|krippenspiel|lesung|versammlung|'
                   r'sitzung|treffen|stammtisch|derby|heimspiel|spieltag|sprechstunde|führungen|einweihung|jubiläum|'
                   r'singen|frühschoppen|umtrunk|feuer|lauf|tanz|tanzabend|kranzniederlegung|segnung|weihe)\b')
VERB = re.compile(r'(?i)\b(?:findet[^.;]{0,60}?statt|stattfinden|stattfindet|feiert|feiern|gefeiert|begeht|begehen|begangen|'
                  r'veranstaltet|veranstalten|richtet[^.;]{0,40}?aus|ausgerichtet|lädt[^.;]{0,40}?ein|eingeladen|'
                  r'trifft sich|treffen sich|kommen[^.;]{0,30}?zusammen|versammel\w+ sich|zieht[^.;]{0,40}?durch|ziehen[^.;]{0,40}?durch|'
                  r'spielt[^.;]{0,20}?auf|tritt[^.;]{0,30}?auf|treten[^.;]{0,30}?auf|eröffnet|wird[^.;]{0,30}?eröffnet|'
                  r'zündet[^.;]{0,30}?an|entzündet|segnet|gesegnet|pilgern|pilgert|läuten|läutet|singt|singen|'
                  r'wird[^.;]{0,40}?(?:gefeiert|veranstaltet|ausgetragen|abgehalten|aufgestellt|gezeigt|aufgeführt)|'
                  r'(?:ist|bleibt) (?:es )?(?:Brauch|Tradition|üblich)|zur Tradition|alter Brauch|jedes Mal|immer wenn|immer dann)\b')
ANLASS = re.compile(r'(?i)\b(?:(?:bei|nach|vor|zu|zum|zur)\s+(?:jedem|jeder|jedes|allen)\s+[A-ZÄÖÜa-zäöüß-]+(?:\s+[A-ZÄÖÜ][\wäöüß-]+)?|'
                    r'wenn\s+[^,.;]{3,45}|sobald\s+[^,.;]{3,45}|zu\s+(?:Beginn|Ende|Anfang)\s+(?:der|des)\s+[\wäöüß-]+)')
WEICH = {'tag', 'nacht', 'woche', 'abend', 'saison', 'feuer', 'fahrt', 'zug', 'spiel', 'preis'}


def lesen(p):
    return open(p, encoding='utf-8').read()


def entwurf_titel(t):
    """Entwurfszeichen wie im Plugin Kanonstatus: „*(Entwurf)*“ in der Überschrift, Tag entwurf, status: entwurf.
    Die Eigenschaft dokumentart wird bewusst nicht gelesen – sie folgt den Zeichen, nicht umgekehrt."""
    fm = re.match(r'^---\n(.*?)\n---', t, re.S)
    f = fm.group(1) if fm else ''
    if re.search(r'^tags:.*\bentwurf\b', f, re.M | re.I) or re.search(r'^status:\s*entwurf\s*$', f, re.M | re.I):
        return True
    m = re.search(r'^#\s+(.*)$', t, re.M)
    return bool(m and '*(Entwurf)*' in m.group(1))


def klar(s):
    s = re.sub(r'%%.*?%%', ' ', s)
    s = LINK.sub(lambda m: m.group(2) or m.group(1), s)
    s = re.sub(r'\*\*?|__|`', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def abschnitte(t):
    """[(abschnittsnr, überschrift, text)]"""
    out, nr, titel, buf = [], '', '', []
    for z in t.splitlines():
        m = re.match(r'^(#{2,4})\s+(.*)$', z)
        if m:
            if buf:
                out.append((nr, titel, '\n'.join(buf)))
            titel = m.group(2).strip()
            if m.group(1) == '##':
                n = re.match(r'^(\d+[a-z]?)\b', titel)
                nr = n.group(1) if n else ''
            buf = []
        else:
            buf.append(z)
    if buf:
        out.append((nr, titel, '\n'.join(buf)))
    return out


def saetze(text):
    for block in re.split(r'\n\s*\n', text):
        for z in block.splitlines():
            z = z.strip()
            if not z or re.match(r'^\|?\s*-{3,}', z) or z.startswith('>'):
                continue
            if z.startswith('|'):
                yield z, True
                continue
            z = re.sub(r'^[-*]\s+|^\d+\.\s+', '', z)
            for s in re.split(r'(?<=[.!?])\s+(?=[A-ZÄÖÜ„*])', z):
                if s.strip():
                    yield s.strip(), False


LADENWORT = re.compile(r'(?i)supermarkt|lebensmittel|\bladen\b|geschäft|einkauf|theke|obst|gemüse|kiosk|verkauft|filiale|kasse')


def laeden(texte):
    """Namen auf -markt, die irgendwo in den Bänden als Laden beschrieben sind (z. B. ein Supermarkt)."""
    out = set()
    for t in texte:
        for s, _ in saetze(t):
            s_k = klar(s)
            if LADENWORT.search(s_k):
                out |= {m.lower() for m in re.findall(r"\b([A-ZÄÖÜ][\wäöüß'-]*markt)\b", s_k)}
    return out - {'markt', 'wochenmarkt', 'weihnachtsmarkt', 'herbstmarkt', 'jahrmarkt', 'flohmarkt', 'bauernmarkt'}


def kandidaten(t, band, kurz, streng=False, ladennamen=frozenset(), kategorien='standard', nur_markiert=False):
    if kategorien == 'standard':
        kategorien = STANDARD_KAT
    out = []
    for nr, titel, text in abschnitte(t):
        geschichte = re.search(r'zeitleiste|chronik|geschichte|^\d+\s*·\s*geschichte', titel, re.I)
        for s, tabelle in saetze(text):
            roh = s
            s_k = klar(s)
            mk = MARKE.search(roh)
            if mk:                          # Simons Markierung: immer aufnehmen
                zeiten = [m.group(0).strip() for m in ZEIT_RX.finditer(s_k)][:3]
                if mk.group(1):
                    name = mk.group(1)
                elif tabelle:
                    name = klar(roh.strip('|').split('|')[0])
                else:
                    fett = [klar(b) for b in BOLD.findall(roh)]
                    nm = [m.group(0) for m in NAME_RX.finditer(s_k) if m.group(0)[:1].isupper()]
                    fett_cue = [b for b in fett if CUE_RX.search(b)]
                    name = (fett_cue or nm or fett or [' '.join(s_k.split()[:8])])[0]
                rahmen = mk.group(2) or '; '.join(zeiten) or '*(offen)*'
                orte = [m.group(1) for m in LINK.finditer(roh)]
                out.append({'termin': name[:70], 'rahmen': rahmen, 'erkannt': 'markiert', 'stufe': 'markiert',
                            'ort': ', '.join(orte[:2]) or '*(offen)*', 'ausrichter': '*(offen)*',
                            'fundstelle': f"{kurz}{(' ' + nr) if nr else ''}", 'abschnitt': titel, 'band': band,
                            'satz': (s_k[:180] + '…') if len(s_k) > 180 else s_k})
                continue
            if geschichte or nur_markiert:
                continue                   # Vergangenes ist kein Termin; nur Markiertes gewünscht
            zeiten = []
            for m in ZEIT_RX.finditer(s_k):
                w = m.group(0).strip()
                if re.fullmatch(r'\d{1,2}\.?\s*' + MON, w, re.I) and re.search(r'\b1[0-9]{3}\b|\b20[0-9]{2}\b', s_k):
                    continue               # Datum mit Jahreszahl: Ereignis, kein Termin
                if w.lower() not in [x.lower() for x in zeiten]:
                    zeiten.append(w)
            verb = VERB.search(s_k)
            anlass = [m.group(0).strip() for m in ANLASS.finditer(s_k)][:2]
            if not zeiten and (streng or not (verb or anlass or BOLD.search(roh))):
                continue
            if not zeiten and re.search(r'\b(?:fand|feierte|wurde|war|hatte|gab es|einst|früher|damals|bis \d{4})\b', s_k, re.I) and not re.search(r'\b(?:heute|noch heute|bis heute|jedes jahr)\b', s_k, re.I):
                continue                   # Vergangenes
            if re.search(r'\b(?:kein|keine|nie|nicht mehr)\b[^.;]{0,20}(?:fest|markt|feier)', s_k, re.I):
                continue
            if re.search(r'\b(?:1[0-9]{3}|20[0-2][0-9])\b', s_k) and not re.search(r'jährlich|jedes jahr|seit|jeden|alljährlich', s_k, re.I):
                continue                   # datiertes Einzelereignis
            fett = [klar(b) for b in BOLD.findall(roh)]
            namen = [b for b in fett if CUE_RX.search(b) and not re.search(r'[.:?]$', b) and len(b.split()) <= 8]
            if not namen:
                namen = [m.group(0) for m in NAME_RX.finditer(s_k) if m.group(0).lower() not in WEICH]
            stark = [n for n in namen if n[:1].isupper() and not KEIN_TERMIN.search(n) and not re.fullmatch(r'(?i)(?:' + '|'.join(WEICH) + r')', n)]
            if tabelle:
                if not zeiten:
                    continue
                zellen = [klar(c) for c in s.strip('|').split('|')]
                if not zellen or not CUE_RX.search(zellen[0]) or not zellen[0][:1].isupper():
                    continue
                name = zellen[0]
            elif not stark:
                continue
            else:
                name = stark[0]
            if re.search(r'(?i)markt\b', name) and (LADENWORT.search(s_k) or name.lower() in ladennamen):
                continue                   # Laden, kein Markttag
            if not zeiten:
                if re.search(r'(?i)^(?:ausstellung|dauerausstellung)\b', name):
                    continue
                if not STARK.search(name) or re.search(r'(?i)^(?:liga|pokal|cup|finale|halbfinale|hauptrunde)$', name):
                    continue
                if not (verb or anlass) and name not in fett:
                    continue
            kat = kategorie(name, kategorien)
            if not kat:
                continue                   # Art ausgeschlossen (Kommentar im Terminregister)
            if zeiten:
                erkannt, rahmen = 'Zeitangabe', '; '.join(zeiten[:3])
            elif anlass:
                erkannt, rahmen = 'Anlass', 'Anlass: ' + '; '.join(anlass)
            else:
                erkannt, rahmen = ('Veranstaltungswort' if verb else 'Name'), '*(offen)*'
            if len(name) > 70:
                name = name[:67] + '…'
            orte = [m.group(1) for m in LINK.finditer(roh)]
            out.append({'termin': name, 'rahmen': rahmen, 'stufe': erkannt,
                        'erkannt': f'{erkannt} · {kat}', 'ort': ', '.join(orte[:2]) or '*(offen)*',
                        'ausrichter': '*(offen)*', 'fundstelle': f"{kurz}{(' ' + nr) if nr else ''}",
                        'abschnitt': titel, 'band': band, 'satz': (s_k[:180] + '…') if len(s_k) > 180 else s_k})
    # Gleicher Termin mehrfach im selben Band: zu einer Zeile zusammenfassen
    zus = {}
    for k in out:
        key = ' '.join(norm(k['termin']))
        if key not in zus:
            zus[key] = k
            continue
        z = zus[key]
        for f, sep in (('rahmen', '; '), ('fundstelle', ', ')):
            teile = z[f].split(sep)
            for x in k[f].split(sep):
                if x.lower() not in [t.lower() for t in teile]:
                    teile.append(x)
            z[f] = sep.join(teile)
        if z['ort'] == '*(offen)*':
            z['ort'] = k['ort']
        if RANG[k['stufe']] < RANG[z['stufe']]:
            z['erkannt'], z['stufe'] = k['erkannt'], k['stufe']
        z['rahmen'] = '; '.join(x for x in z['rahmen'].split('; ') if x != '*(offen)*') or '*(offen)*'
    for z in zus.values():
        z['fundstelle'] = re.sub(r', (?:' + re.escape(kurz) + r') ', ', ', z['fundstelle'])
    return sorted(zus.values(), key=lambda z: RANG[z['stufe']])


RANG = {'markiert': -1, 'Zeitangabe': 0, 'Anlass': 1, 'Veranstaltungswort': 2, 'Name': 3}

# Arten für die Spalte „Erkannt an“. Standard: alles automatisch (STANDARD_KAT = None).
# Ein Kommentar %%terminsammler: …%% im Terminregister kann auf einzelne Arten beschränken.
KATEGORIEN = {
    'maerkte': ('Markt', re.compile(r'(?i)(?:markt|märkte|basar|flohmarkt|kirmes|kerwe|jahrmarkt|messe)\b')),
    'feste': ('Fest', re.compile(r'(?i)(?:fest|feste|feier|festival|ball|umzug|prozession|feuerwerk|sonnenfeuer|martinsfeuer|'
                                 r'kirchweih|jubiläum|parade|brauch)\b')),
    'sport': ('Sport', re.compile(r'(?i)(?:spiel|heimspiel|spieltag|derby|turnier|rennen|lauf|regatta|wettkampf|wettbewerb|'
                                  r'cup|pokalspiel|meisterschaftsspiel|finale|rallye|biathlon|abfahrt|springen)\b')),
    'konzerte': ('Konzert', re.compile(r'(?i)(?:konzert|konzerte|aufführung|krippenspiel|theater|lesung|singen)\b')),
    'gottesdienste': ('Gottesdienst', re.compile(r'(?i)(?:gottesdienst|messe|hochamt|andacht|vesper|christmette|wallfahrt|segnung)\b')),
    'fuehrungen': ('Führung', re.compile(r'(?i)(?:führung|führungen|ausstellung)\b')),
    'versammlungen': ('Versammlung', re.compile(r'(?i)(?:versammlung|sitzung|treffen|stammtisch|sprechstunde)\b')),
    'uebungen': ('Übung', re.compile(r'(?i)(?:übung|übungen|übungsabend|dienstabend|training|probe|proben)\b')),
}
STANDARD_KAT = None
MARKE = re.compile(r'%%\s*termin\b\s*(?::\s*([^%|]*?)\s*(?:\|\s*([^%]*?)\s*)?)?%%', re.I)


def kategorie(name, kategorien):
    for k in (kategorien or KATEGORIEN):
        if k in KATEGORIEN and KATEGORIEN[k][1].search(name):
            return KATEGORIEN[k][0]
    return None if kategorien else 'Sonstiges'


def kategorien_aus(register):
    m = re.search(r'%%\s*terminsammler\s*:\s*([^%]+)%%', register, re.I)
    if not m:
        return STANDARD_KAT
    ks = [x.strip().lower().replace('ä', 'ae').replace('ü', 'ue').replace('ö', 'oe') for x in m.group(1).split(',')]
    return tuple(k for k in ks if k in KATEGORIEN) or STANDARD_KAT


def norm(s):
    s = re.sub(r'\*\(.*?\)\*|\(.*?\)', '', klar(s)).lower()
    return re.sub(r'[^a-zäöüß0-9 ]', ' ', s).split()


STOP = {'der', 'die', 'das', 'des', 'den', 'dem', 'und', 'mit', 'im', 'am', 'an', 'auf', 'zum', 'zur', 'von', 'vom', 'in', 'ein', 'eine'}


def woerter(s):
    s = re.sub(r'(\w+)-\s+und\s+(\w+?)(konzert\w*|fest\w*|markt\w*|feier\w*|führung\w*)', r'\1\3 \2\3', klar(s), flags=re.I)
    return {w for w in norm(s) if w not in STOP and len(w) > 2}


def kopf(ws):
    return {w for w in ws if CUE_RX.fullmatch(w) or STARK.search(w)}


def aehnlich(a, b, zeile=''):
    """a: Kandidat, b: Termin im Register, zeile: ganze Registerzeile (Ort, Ausrichter …)."""
    x, y = woerter(a), woerter(b)
    if not x or not y:
        return False
    kx, ky = kopf(x), kopf(y)
    if kx and ky:
        if not kx & ky:
            return False
        qx = x - kx
        if not qx:
            return True                      # „Weihnachtsmarkt“ gegen „Weihnachtsmarkt der Stadt“
        umfeld = woerter(zeile or b)
        return len(qx & umfeld) / len(qx) >= 0.5
    if x <= y or y <= x:
        return True
    return len(x & y) / min(len(x), len(y)) >= 0.6


def register_bestand(t):
    zeilen = []
    for z in t.splitlines():
        if z.startswith('|') and not re.match(r'^\|\s*-', z):
            c = [x.strip() for x in z.strip('|').split('|')]
            if c and c[0].lower() not in ('termin', 'element'):
                zeilen.append((c[0], z))
    for z in t.splitlines():
        for b in BOLD.findall(z):
            zeilen.append((klar(b).rstrip(':'), z))     # auch Fettgedrucktes in „Zur Klärung“ usw.
    t_klein = klar(t).lower()
    return zeilen, t_klein


def kuerzel(register):
    m = re.search(r'Abkürzungen der Fundstellen:\*\*(.*?)(?:\n|$)', register)
    k = {}
    if m:
        for teil in m.group(1).split('·'):
            a, _, b = teil.partition('=')
            if b.strip():
                k[b.strip().rstrip('.').lower()] = a.strip()
    return k


def bandkurz(band, kz):
    voll = band.replace('_', ' ').replace('-', ' ')
    for name, a in kz.items():
        if name.replace('-', ' ') == voll.lower():
            return a
    return voll


def neue(kand, register):
    bestand, _ = register_bestand(register)
    frisch, schon = [], []
    for k in kand:
        treffer = next((b for b, zeile in bestand if aehnlich(k['termin'], b, zeile)), None)
        (schon if treffer else frisch).append(dict(k, im_register=treffer))
    return frisch, schon


ABSCHNITT = '## 6 · Neu gesammelt *(ungeprüft)*'
KOPF = ('*Automatisch gesammelt (Plugin Terminsammler), sobald ein Band vom Entwurf zum Kanon wird. Prüfen, '
        'in die Abschnitte 1–4 übernehmen oder streichen und die Zeile hier löschen. Was hier steht, gilt noch nicht.*')


def eintragen(register, band, frisch):
    heute = dt.date.today().isoformat()
    tab = ['', f'### Aus {band.replace("_", " ")} · {heute}', '',
           '| Termin | Rahmen | Ort | Ausrichter | Fundstelle | Erkannt an | Fundsatz |', '|---|---|---|---|---|---|---|']
    for k in frisch:
        zellen = [k['termin'], k['rahmen'], k['ort'], k['ausrichter'], k['fundstelle'], k['erkannt'], k['satz']]
        tab.append('| ' + ' | '.join(z.replace('|', '/') for z in zellen) + ' |')
    block = '\n'.join(tab) + '\n'
    if ABSCHNITT in register:
        return register.rstrip('\n') + '\n' + block
    return register.rstrip('\n') + '\n\n---\n\n' + ABSCHNITT + '\n\n' + KOPF + '\n' + block


def sammle_band(vault, welt, band, schreiben, ausgabe, streng=False, nur_markiert=False, alle_kat=False):
    wp = os.path.join(vault, welt)
    pfad = os.path.join(wp, 'Bände', band + '.md')
    rp = os.path.join(wp, 'Bände', 'Terminregister.md')
    if not os.path.exists(pfad):
        print(f'Band fehlt: {pfad}', file=sys.stderr); return None
    if band.lower() in ('terminregister', 'vorbildband'):
        return None
    register = lesen(rp) if os.path.exists(rp) else ''
    bd = os.path.join(wp, 'Bände')
    ln = laeden(lesen(os.path.join(bd, f)) for f in os.listdir(bd) if f.endswith('.md'))
    kat = None if alle_kat else kategorien_aus(register)   # None = alle Arten
    kand = kandidaten(lesen(pfad), band, bandkurz(band, kuerzel(register)), streng, ln, kat, nur_markiert)
    frisch, schon = neue(kand, register)
    if nur_markiert and not kand:
        return []
    print(f"\n== {band}{' (nur Markiertes)' if nur_markiert else ''}: {len(kand)} Kandidaten, {len(schon)} schon im Register, {len(frisch)} neu")
    for k in frisch:
        print(f"  + [{k['erkannt']}] {k['termin']} | {k['rahmen']} | {k['fundstelle']}")
    for k in schon[:12]:
        print(f"  = {k['termin']}  ~ {k['im_register']}")
    if schreiben and frisch and os.path.exists(rp):
        open(rp, 'w', encoding='utf-8').write(eintragen(register, band, frisch))
        print(f"  → {len(frisch)} in {os.path.relpath(rp, vault)} eingetragen")
    ausgabe.append({'band': band, 'neu': frisch, 'schon': schon})
    return frisch


def git(vault, *a):
    return subprocess.run(['git', '-c', 'core.quotepath=off', '-C', vault, *a], capture_output=True, text=True)


def abgeschlossen(vault, vorher, nachher):
    r = git(vault, 'diff', '--name-status', vorher, nachher, '--', '10 Welten')
    out = []
    for z in r.stdout.splitlines():
        teile = z.split('\t')
        st, pfad = teile[0], teile[-1]
        m = re.match(r'^10 Welten/([^/]+)/Bände/([^/]+)\.md$', pfad)
        if not m or st.startswith('D'):
            continue
        welt, band = m.groups()
        jetzt = git(vault, 'show', f'{nachher}:{pfad}').stdout
        alt_pfad = teile[1] if st.startswith('R') else pfad
        alt = git(vault, 'show', f'{vorher}:{alt_pfad}')
        if not entwurf_titel(jetzt):
            if st.startswith('A'):
                out.append((welt, band, 'neu ohne Entwurf')); continue
            if alt.returncode == 0 and entwurf_titel(alt.stdout):
                out.append((welt, band, 'Entwurf → Kanon')); continue
        neu_marken = len(MARKE.findall(jetzt)) > (len(MARKE.findall(alt.stdout)) if alt.returncode == 0 else 0)
        if neu_marken:
            out.append((welt, band, 'markiert'))
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('sammeln'); a.add_argument('vault'); a.add_argument('welt'); a.add_argument('--band', nargs='+', required=True)
    a.add_argument('--schreiben', action='store_true'); a.add_argument('--json')
    a = sub.add_parser('abschluss'); a.add_argument('vault'); a.add_argument('--vorher', default='HEAD~1'); a.add_argument('--nachher', default='HEAD')
    a.add_argument('--schreiben', action='store_true'); a.add_argument('--json')
    a = sub.add_parser('alle'); a.add_argument('vault'); a.add_argument('welt'); a.add_argument('--bericht'); a.add_argument('--json')
    for x in sub.choices.values():
        x.add_argument('--streng', action='store_true', help='nur Stellen mit Zeitangabe')
        x.add_argument('--alle-kategorien', action='store_true', help='Beschränkung aus dem Terminregister ignorieren')
    args = ap.parse_args()
    ausgabe = []
    if args.cmd == 'sammeln':
        for b in args.band:
            sammle_band(args.vault, args.welt, b[:-3] if b.endswith('.md') else b, args.schreiben, ausgabe, args.streng, alle_kat=args.alle_kategorien)
    elif args.cmd == 'abschluss':
        if set(args.vorher) == {'0'}:
            print('Erster Push – kein Vergleich möglich.'); return
        fertig = abgeschlossen(args.vault, args.vorher, args.nachher)
        if not fertig:
            print('Kein Band abgeschlossen, keine neue Markierung.'); return
        for welt, band, grund in fertig:
            print(f'{"Neue Markierung" if grund == "markiert" else "Abgeschlossen"}: {welt} / {band} ({grund})')
            sammle_band(args.vault, os.path.join('10 Welten', welt), band, args.schreiben, ausgabe, args.streng,
                        nur_markiert=(grund == 'markiert'))
    elif args.cmd == 'alle':
        wp = os.path.join(args.vault, args.welt, 'Bände')
        for f in sorted(os.listdir(wp)):
            if f.endswith('.md'):
                sammle_band(args.vault, args.welt, f[:-3], False, ausgabe, args.streng, alle_kat=args.alle_kategorien)
        if args.bericht:
            z = ['---', 'typ: bericht', 'dokumentart: arbeit', 'tags: [bericht, terminsammler]', '---',
                 f'# Terminkandidaten {os.path.basename(args.welt)} {dt.date.today().isoformat()}', '',
                 '*Alle Bände durchsucht; nichts eingetragen. Was übernommen werden soll, ins Terminregister.*']
            for b in ausgabe:
                if not b['neu']:
                    continue
                z += ['', f"## {b['band'].replace('_', ' ')} ({len(b['neu'])} neu, {len(b['schon'])} schon im Register)", '',
                      '| Termin | Rahmen | Ort | Fundstelle | Erkannt an | Fundsatz |', '|---|---|---|---|---|---|']
                z += ['| ' + ' | '.join(x.replace('|', '/') for x in (k['termin'], k['rahmen'], k['ort'], k['fundstelle'], k['erkannt'], k['satz'])) + ' |' for k in b['neu']]
            ziel = os.path.join(args.vault, args.bericht)
            open(ziel, 'w', encoding='utf-8').write('\n'.join(z) + '\n')
            print(f'\nBericht: {args.bericht}')
    if getattr(args, 'json', None):
        json.dump(ausgabe, open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
