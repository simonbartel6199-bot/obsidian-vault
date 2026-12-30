#!/usr/bin/env python3
"""Faktenabgleich: Angaben im Erzähltext gegen die Bände (Arbeitswerkzeug für Claude, liest nur).

Je Strang (Abschnitt) werden die zuständigen Kanonquellen gesammelt:
  · Hausbuch oder Wohnungsbuch des Orts aus der Strangüberschrift (Teil wie „Wohnhaus 2“ eigens),
  · Vollprofile und Kurzprofile der Personen, die im Strang vorkommen (über die Weltdatenbank),
  · alle Fuhrparkdokumente.
Dann wird jeder Satz des Strangs mit den Kanonsätzen verglichen, die dasselbe Hauptwort nennen, und gemeldet,
wo beide etwas Unvereinbares sagen:
  Richtung   Nord/Süd/Ost/West (Nordseite, westlich, nach Osten …)
  Größe      klein/winzig gegen groß/Sleeve/„von der Schulter bis zum Handgelenk“
  Bauart     Kombi, Pick-up, Transporter … (Modelle der Fuhrparkdokumente über eine kleine Liste)
  Beginn     „seit September“ ohne Jahr gegen ein früheres Jahr oder ein zweites/drittes Lehrjahr
  Alter      „ist neunzehn“, „(19)“, „19 Jahre“ bei einer Person gegen ihr Alter laut Datenbank
  Einrichtung  Möbel und Ausstattung im Strang gegen den Teil des Hausbuchs (nicht genannt / steht anderswo)
  Dialog     Spitzname im falschen Mund; Sie zwischen Leuten, die sich duzen (Netz, Familie, Organisation)
  Wege       „zehn Minuten zu Fuß“, „2 km“ zwischen zwei Orten gegen den Weg auf dem Straßennetz (wege.py), sonst die Luftlinie
  Kleidung   Kleidungsstück und Farbe bei einer Figur gegen ihren Kleiderschrank (verbindlich und vollständig); Jacke, Weste,
             Mütze, Mantel ohne Beschreibung reichen; Dienst- und Einsatzkleidung ausgenommen
  Wetter     Schneefall, Regen, Neuschnee, Nebel, klarer oder bedeckter Himmel, Sonne, Sturm und Föhn, Temperaturen in Grad und
             Schneehöhen gegen die Wetterchronik des Tags (Zone des Orts: Stadt, Vorland, Gebirge; Temperatur zur Uhrzeit des Strangs)
  Bauform    Stil und Baustoff eines Bauwerks oder Hauses (Fachwerk, gotisch, Backstein, Schiefer …) und Geschosszahl gegen Gebäudeführer,
             Bauwerksbuch, Hausbuch und die Sätze der Bände zum Ort (Bauwerk oder Adresse im Satz, sonst der Ort des Strangs)
  Zahlen     eine Zahl mit Bezugswort im Erzähltext („480 Einwohner“, „117 Aktive“) gegen das Zahlenregister, wenn die übrigen
             Kernwörter des Gegenstands im Satz stehen („Reetum“, „Hauptwache“); bei „rund“ im Register rund 15 % Spielraum
  Alltag     bei den sieben: Essen, das sie laut Vollprofil nie essen; Fahrzeuge, die sie nicht fahren; Kaffee mit Milch bei „schwarz“;
             Mundart in der wörtlichen Rede: Marker bei „Hochdeutsch, ohne Dialekt“, Marker, die der Referenzsatz der Figur nicht hat
  Motorsport Startnummer, Team und Rennwagen einer Fahrerin oder eines Fahrers gegen die Starterfelder; Meister und Plätze der
             Vorsaison gegen die Motorsportchronik; Sieg, Pole und Platz gegen das letzte Ergebnis vor dem Strang (auch in wörtlicher Rede)
  Feuerwehr  Rolle im Text (Maschinist, Truppführer, Drehleiter, Kettensäge …) ohne die Ausbildung laut Organisationsband
Alles sind Hinweise zum Nachlesen; was gilt, sagt der Band. Deckt eine Zeile des Ausnahmenregisters einen Hinweis, steht das dahinter.

  python3 faktenabgleich.py "<Kapitel.md>"          # eigenständig
  import faktenabgleich; faktenabgleich.strang(zeilen, ort, tag) -> [(index, text)]   # aus kapitel_pruefen
"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HIER = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HIER, "..", "Bände")
WELTJAHR = 2026

RICHTUNG = [("N", r"\bnord\w*|\bnördlich\w*|\bNord\w*|\bim Norden\b|nach Norden"),
            ("S", r"\bsüd\w*|\bsüdlich\w*|\bSüd\w*|\bim Süden\b|nach Süden"),
            ("O", r"\bost\w*|\böstlich\w*|\bOst\w*|\bim Osten\b|nach Osten"),
            ("W", r"\bwest\w*|\bwestlich\w*|\bWest\w*|\bim Westen\b|nach Westen")]
NICHT_RICHTUNG = re.compile(r"Ostern|Osterei|Ostsee|Westflügel|Ostflügel|Treppenhaus Ost|Westfalen|Nordsee|Süden?frankreich|Weste\b|Westen\b(?= mit)|Westernhagen", re.I)
KLEIN = re.compile(r"\b(klein\w*|winzig\w*|zierlich\w*)\b", re.I)
GROSS = re.compile(r"\b(groß\w*|großflächig\w*|Sleeve|Ärmel-Tattoo|von der Schulter bis|über den ganzen)\b", re.I)
BAUART = {"Kombi": r"\bKombi\b|\bVariant\b|\bTouring\b|\bEstate\b",
          "Pick-up": r"\bPick-?up\b|\bPritsche\w*\b",
          "Transporter": r"\bTransporter\b|\bKastenwagen\b|\bKleinbus\b|\bBulli\b",
          "Limousine": r"\bLimousine\b", "SUV": r"\bSUV\b|\bGeländewagen\b"}
MODELL = {"Ranger": "Pick-up", "Hilux": "Pick-up", "Amarok": "Pick-up", "L200": "Pick-up", "Navara": "Pick-up",
          "D-Max": "Pick-up", "Sprinter": "Transporter", "Crafter": "Transporter", "Transit": "Transporter",
          "Vito": "Transporter", "Multivan": "Transporter", "California": "Transporter", "Ducato": "Transporter",
          "Enyaq": "SUV", "XC60": "SUV", "XC90": "SUV", "EX30": "SUV", "Defender": "SUV", "Land Cruiser": "SUV",
          "Tiguan": "SUV", "Kodiaq": "SUV", "V60": "Kombi", "V90": "Kombi", "Octavia Combi": "Kombi", "Passat Variant": "Kombi"}
EINRICHTUNG = ["Sofa", "Couch", "Sessel", "Ohrensessel", "Schaukelstuhl", "Spinnrad", "Webstuhl", "Kamin", "Ofen",
               "Kachelofen", "Holzofen", "Herd", "Klavier", "Flügel", "Fernseher", "Eckbank", "Kommode", "Truhe",
               "Regal", "Bücherregal", "Schreibtisch", "Badewanne", "Kronleuchter", "Stehlampe", "Haspel", "Wiege"]
ZAHL = {w: i for i, w in enumerate("null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn zwanzig".split())}
for z, w in [(30, "dreißig"), (40, "vierzig"), (50, "fünfzig"), (60, "sechzig"), (70, "siebzig"), (80, "achtzig"), (90, "neunzig")]:
    ZAHL[w] = z
    for e, ew in enumerate(["ein", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun"], 1): ZAHL[f"{ew}und{w}"] = z + e
for e, ew in enumerate(["ein", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun"], 1): ZAHL[f"{ew}undzwanzig"] = 20 + e
MONATE = "Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember"
STOPP = set("""Der Die Das Den Dem Des Ein Eine Einen Einem Einer Er Sie Es Wir Ihr Und Aber Dann Doch Noch Nur Auch Als Wie Wenn Was Wer Wo Im In Am An Auf Aus Bei Mit Nach Vor Von Zu Zum Zur Über Unter Hinter Neben Zwischen Durch Für Ohne Um So Da Hier Dort Jetzt Heute Morgen Abend Mittag Nacht Tag Uhr Mal Jahr Jahre Minuten Stunde Hand Hände Kopf Augen Stimme Moment Seite Weg Haus Tür Leute Simon Esme""".split())


def lies(p):
    try: t = open(p, encoding="utf-8").read()
    except OSError: return ""
    return re.sub(r"\A---\ndokumentart: \w+\n---\n", "\n\n\n", t)   # Kopf nur mit der Dokumentart als Leerzeilen (24.12.2026)


SATZ = re.compile(r"(?<=[.!?])(?<!\bSt\.)(?<!\bDr\.)(?<!\bNr\.)(?<!\bca\.)(?<!\bbzw\.)(?<!\bz\.)(?<!\bSr\.)(?<!\bHl\.)\s+(?=[A-ZÄÖÜ„])")   # nicht nach „St.“, „Dr.“ …


def saetze(text):
    """Sätze eines Bandtexts mit der nächsthöheren Überschrift: [(überschrift, satz)]."""
    out = []; kopf = ""
    for z in text.split("\n"):
        m = re.match(r"^#{1,4}\s+(.+?)\s*$", z)
        if m: kopf = m[1]; continue
        z = z.strip()
        if not z: continue
        if z.startswith("|"):
            out.append((kopf, re.sub(r"\s*\|\s*", " · ", z.strip("|")))); continue
        for s in re.split(r"(?<=[.!?;])\s+(?=[A-ZÄÖÜ„*])", z):
            if len(s) > 8: out.append((kopf, s))
    return out


def richtungen(s):
    s2 = NICHT_RICHTUNG.sub(" ", s)
    return {k for k, rx in RICHTUNG if re.search(rx, s2)}


def bauarten(s):
    b = {k for k, rx in BAUART.items() if re.search(rx, s)}
    b |= {v for m, v in MODELL.items() if re.search(r"(?<![\w-])" + re.escape(m) + r"(?![\w])", s)}
    return b


def hauptwoerter(s):
    return {w for w in re.findall(r"(?<![\w-])([A-ZÄÖÜ][a-zäöüß]{3,}(?:-[A-ZÄÖÜa-zäöüß]+)?)", s) if w not in STOPP}


def ohne_rede(z):
    return re.sub(r"„[^“]*“", " ", z)


# ------------------------------------------------------------------ Quellen je Strang

_cache = {}
def _band(name):
    if name not in _cache: _cache[name] = saetze(lies(os.path.join(B, name + ".md")))
    return _cache[name]


def hausbuch(ort):
    """(Bandname, Teilwörter) des Haus- oder Wohnungsbuchs, dessen Titel im Ort steht, sonst (None, [])."""
    for datei in sorted(glob.glob(os.path.join(B, "Hausbuch_*.md")) + sorted(glob.glob(os.path.join(B, "Wohnungsbuch_*.md")))):
        titel = next((z for z in lies(datei).split("\n") if z.startswith("# ")), "")
        titel = re.sub(r"^#\s*(Hausbuch|Wohnungsbuch)\s*", "", titel).strip()
        tok = re.findall(r"[\wäöüß]+", titel)
        if tok and all(w.lower() in ort.lower() for w in tok):
            rest = [w for w in re.findall(r"[\wäöüß]+", ort) if w not in tok and w.lower() not in {"am", "an", "der", "die", "das"}]
            return os.path.basename(datei)[:-3], rest
    return None, []


def besetzung(roh):
    """Besetzung aus dem Kopf einer Kapitelnotiz: {Name: ID} (auch Vorname allein, wenn eindeutig)."""
    out = {}; vor = {}
    for i, name in re.findall(r"^\s*-\s*(LU-P-\d+)\s+(.+?)\s*$", roh.split("\n## Text")[0], re.M):
        name = re.sub(r"^(Dr\.|Prof\.)\s+", "", name); out[name] = i
        vor.setdefault(name.split()[0], set()).add(i)
    for v, ids in vor.items():
        if len(ids) == 1 and v not in out: out[v] = next(iter(ids))
    return out


BESETZUNG = {}


def quellen(text, ort):
    """Kanonsätze für einen Strang: [(band, überschrift, satz)]."""
    q = []
    hb, _ = hausbuch(ort or "")
    if hb: q += [(hb, k, s) for k, s in _band(hb)]
    try:
        import weltdb
        db = weltdb.verbindung()
        ids = {j for n, _ in weltdb.im_text(text, ["person"]) for j in weltdb.finde(n)}
        ids |= {i for n, i in BESETZUNG.items() if re.search(r"(?<![\w])" + re.escape(n) + r"(?![\w])", text)}
        baende = set()
        for i in ids:
            for band, anker in db.execute("select distinct band, anker from fundstelle where id=? and (band like 'Vollprofil%' or band like 'Kurzprofile%')", (i,)):
                baende.add((band, None))
        for band, anker in sorted(baende, key=lambda x: (x[0], x[1] or "")):
            q += [(band, k, s) for k, s in _band(band) if anker is None or k == anker]
    except Exception:
        pass
    for f in sorted(glob.glob(os.path.join(B, "Fuhrparkdokument_*.md"))):
        n = os.path.basename(f)[:-3]; q += [(n, k, s) for k, s in _band(n)]
    return list(dict.fromkeys(q))


# ------------------------------------------------------------------ Vergleich

def _kurz(s, n=160):
    s = re.sub(r"\s+", " ", s).strip(); return s if len(s) <= n else s[:n] + "…"


TOK = re.compile(r"[\wäöüßÄÖÜ]+(?:-[\wäöüßÄÖÜ]+)*")
LAGE_REL = re.compile(r"\b(nördlich|südlich|östlich|westlich)\w* (vom|von|des|der|dem)\b|\b(Nord|Süd|Ost|West)seite\b|\bim (Norden|Süden|Osten|Westen) (des|der|vom)\b|\b(Nord|Süd|Ost|West)(ende|rand|ufer|hang|flanke)\b")


def _fenster(s, w, breite):
    """Textstücke um jedes Vorkommen von w (Wortgrenze, auch als Teil eines Bindestrichworts), breite Wörter je Seite."""
    t = TOK.findall(s); out = []
    for i, x in enumerate(t):
        if x == w or x.startswith(w + "-") or x.endswith("-" + w):
            out.append(" ".join(t[max(0, i - breite): i + breite + 1]))
    return out


def index(kanon):
    ix = {}
    for n, (b, k, s) in enumerate(kanon):
        for w in set(TOK.findall(s)) | {p for x in TOK.findall(s) for p in x.split("-")}: ix.setdefault(w, []).append(n)
        for w in set(TOK.findall(k)): ix.setdefault("§" + w, []).append(n)
    return ix


_namen = None
def personennamen():
    global _namen
    if _namen is None:
        try:
            import weltdb
            _namen = {w for (a,) in weltdb.verbindung().execute("select a.name from alias a join ding d on d.id=a.id where d.art='person'") for w in a.title().split()}
            _namen |= {w for n in BESETZUNG for w in n.split()}
        except Exception:
            _namen = set()
    return _namen


def vergleiche(satz, kanon, ix, personen_im_satz=()):
    """Unvereinbares zwischen einem Erzählsatz und den Kanonsätzen mit gleichem Hauptwort: [text]."""
    out = []; nar = ohne_rede(satz)
    hw = {w for w in hauptwoerter(nar) if w not in personennamen() and w.rstrip("s") not in personennamen()}
    seit = re.search(r"\bseit (" + MONATE + r")\b(?! \d{4})", nar)
    for w in sorted(hw):
        fen = _fenster(nar, w, 5)
        r1 = set().union(*[richtungen(m[0]) for f in fen for m in LAGE_REL.finditer(f)]) if fen else set()
        k1 = any(KLEIN.search(f) for f in _fenster(nar, w, 2)); g1 = any(GROSS.search(f) for f in _fenster(nar, w, 2))
        b1 = bauarten(re.sub(r"(?<![\w-])" + re.escape(w) + r"(?!\w)", " ", nar)) if w in MODELL else set()
        # Bauart über das Modell, ohne Kanonsatz
        if w in MODELL and b1 and MODELL[w] not in b1 and any(re.search(r"(?<![\w-])" + w + r"(?!\w)", s) for _, _, s in kanon):
            out.append(f"Bauart „{w}“: Text {'/'.join(sorted(b1))}, laut Fuhrpark ein Modell der Bauart {MODELL[w]}")
        if not (r1 or k1 or g1 or seit): continue
        for n in sorted(set(ix.get(w, [])) | set(ix.get("§" + w, []))):
            b, k, s = kanon[n]; ort = f"[[{b}#{k}]]" if k else f"[[{b}]]"
            im_satz = w in s or any(x.startswith(w + "-") or x.endswith("-" + w) for x in TOK.findall(s))
            if im_satz:
                kf = _fenster(s, w, 7)
                r2 = set().union(*[richtungen(m[0]) for f in kf for m in LAGE_REL.finditer(f)]) if kf else set()
                g2 = any(GROSS.search(f) for f in _fenster(s, w, 3)); k2 = any(KLEIN.search(f) for f in _fenster(s, w, 3))
            else:   # Hauptwort nur in der Überschrift: nur Lagesätze des Abschnitts
                m = LAGE_REL.search(s); r2 = richtungen(m[0]) if m else set(); g2 = k2 = False
            if r1 and r2 and not (r1 & r2):
                out.append(f"Richtung „{w}“: Text {'/'.join(sorted(r1))}, Band {'/'.join(sorted(r2))} – „{_kurz(s)}“ {ort}")
            nah = " ".join(_fenster(s, w, 6))
            bezug = b.startswith(("Hausbuch", "Wohnungsbuch")) or any(p.split()[0] in b if b.startswith("Vollprofil") else (p in nah or p in k) for p in personen_im_satz)
            if bezug and ((k1 and g2 and not k2) or (g1 and k2 and not g2)):
                out.append(f"Größe „{w}“: Text {'klein' if k1 else 'groß'}, Band {'groß' if g2 else 'klein'} – „{_kurz(s)}“ {ort}")
            if seit and im_satz and (not personen_im_satz or any(p in s for p in personen_im_satz)):
                jahre = [int(j) for j in re.findall(r"\b(19\d\d|20\d\d)\b", s)]
                if any(j < WELTJAHR for j in jahre) or re.search(r"\b(zweiten|dritten|vierten) (Lehrjahr|Ausbildungsjahr|Studienjahr)", s):
                    out.append(f"Beginn „{w}“: Text „seit {seit[1]}“ (liest sich als {WELTJAHR}), Band – „{_kurz(s)}“ {ort}")
    return list(dict.fromkeys(out))


ZEIT_DES_STRANGS = [None]


def alter_pruefen(satz):
    out = []
    if not re.search(r"\(\d{1,2}\)|\b\d{1,2} Jahre alt|\b(ist|wird) (" + "|".join(sorted(ZAHL, key=len, reverse=True)) + r")\b", satz): return out
    try:
        import weltdb
        db = weltdb.verbindung()
        for name, i in weltdb.im_text(satz, ["person"]):
            a = [int(v) for (v,) in db.execute("select wert from eigenschaft where id=? and schluessel='alter'", (i,)) if str(v).isdigit()]
            if ZEIT_DES_STRANGS[0] is not None:   # Alter am Tag der Geschichte (Geburtsdatum, sonst Geburtsjahr)
                a = sorted(weltdb.alter_am(i, ZEIT_DES_STRANGS[0])) or a
            if not a: continue
            for m in re.finditer(r"\b(?:ist|wird|war)\s+(\w+)(?:\s+Jahre(?: alt)?)?(?=[\s,.;])|\((\d{1,2})\)|\b(\d{1,2}) Jahre alt", satz):
                wort = m[1] or m[2] or m[3]
                z = ZAHL.get(wort.lower()) if not wort.isdigit() else int(wort)
                if z is None or z < 3: continue
                if m[1] and not (re.match(r"\s*Jahre", satz[m.end(1):]) or wort.lower() in ZAHL): continue
                if all(abs(z - x) > 0 for x in a):
                    out.append(f"Alter {name.title()}: Text {z}, Datenbank {a[0]}")
    except Exception:
        pass
    return out


def einrichtung(text, ort):
    hb, teil = hausbuch(ort or "")
    if not hb or not teil: return []
    abschn = [(k, s) for k, s in _band(hb) if all(t in k for t in teil)]
    if not abschn: return []
    wo = {}
    for w in EINRICHTUNG:
        if not re.search(r"(?<![\wäöüß])" + w + r"(?![a-zäöüß])", ohne_rede(text)): continue
        if any(re.search(r"(?<![\wäöüß])" + e + r"(?![a-zäöüß])", ohne_rede(text)) and e != w and e.endswith(w.lower()) for e in EINRICHTUNG): pass
        wo[w] = sorted({k for k, s in abschn if w.lower() in s.lower()})
    if not wo: return []
    zahl = {}
    for ks in wo.values():
        for k in ks: zahl[k] = zahl.get(k, 0) + 1
    haupt = max(zahl.values()) if zahl else 0
    hauptraeume = {k for k, n in zahl.items() if n == haupt}
    nicht = [w for w, ks in wo.items() if not ks]
    anders = [f"{w} → {', '.join(k.replace(' '.join(teil), '').strip(' ·') or k for k in ks)}" for w, ks in wo.items() if ks and not (set(ks) & hauptraeume)]
    if len(hauptraeume) > 1: anders = [f"{w} → {', '.join(k.replace(' '.join(teil), '').strip(' ·') or k for k in ks)}" for w, ks in wo.items() if ks and len(ks) < len(hauptraeume)]
    if not (nicht or anders): return []
    teile = (["steht anderswo: " + "; ".join(anders)] if anders else []) + (["nicht genannt: " + ", ".join(nicht)] if nicht else [])
    return [f"Einrichtung laut Hausbuch, {' '.join(teil)}: " + " · ".join(teile) + f" ([[{hb}]])"]


FORMELL = re.compile(r"(?<![.!?„]\s)(?<!^)(?<![.!?]\s\s)\b(Sie|Ihnen|Ihr|Ihre|Ihren|Ihrem|Ihrer)\b")


def _reden(zeilen, vorn):
    """Wörtliche Rede mit Sprecher und Angesprochenem: [(index, rede, sprecher, an)]. Sprecher aus „sagt X (zu Y)“, sonst die eine
    genannte Figur der Zeile; Nachrichtenblöcke über ihren Kopf „> **Name** · …“."""
    out = []
    sprecher_block = None
    for i, z in zeilen:
        m = re.match(r"^>\s*\*\*([^*]+)\*\*\s*·", z)
        if m: sprecher_block = vorn.get(m[1].strip().split()[0]); continue
        if z.startswith(">"):
            reden = [(z[1:], sprecher_block, None)]
        else:
            sprecher_block = None
            draussen = re.sub(r"„[^“]*“", " ", z)
            genannt = [vorn[w] for w in dict.fromkeys(re.findall(r"[A-ZÄÖÜ][\wäöüßéèëç'-]+", draussen)) if w in vorn]
            sv = re.search(r"\b(?:sagt|fragt|ruft|meint|antwortet|murmelt|flüstert|brummt|erwidert)\s+([A-ZÄÖÜ][\wäöüßéèëç'-]+)(?:\s+zu\s+([A-ZÄÖÜ][\wäöüßéèëç'-]+))?", draussen)
            sp = vorn.get(sv[1]) if sv and sv[1] in vorn else (genannt[0] if len(genannt) == 1 else None)
            an_ = vorn.get(sv[2]) if sv and sv[2] and sv[2] in vorn else None
            andere = [g for g in dict.fromkeys(vorn[w] for w in re.findall(r"[A-ZÄÖÜ][\wäöüßéèëç'-]+", z) if w in vorn) if g != sp]
            reden = [(q, sp, an_ or (andere[0] if len(andere) == 1 else None)) for q in re.findall(r"„([^“]*)“", z)]
        out += [(i, q, sp, an) for q, sp, an in reden]
    return out


def dialog(zeilen):
    """Spitznamen im falschen Mund und Sie unter Leuten, die sich duzen (Beziehungsnetze, Organisationen, Familie)."""
    out = []
    try:
        import weltdb
        db = weltdb.verbindung()
    except Exception:
        return out
    vorn = {}
    for n, i in BESETZUNG.items():
        if " " not in n: vorn[n] = i
    name = lambda i: (db.execute("select name from ding where id=?", (i,)).fetchone() or [i])[0]
    familie = lambda i: {z for (z,) in db.execute("select zu from beziehung where von=? and art in ('elternteil_von','grosselternteil_von','geschwister_von','ehe_mit','partner_von','verwandt_mit')", (i,))} | \
                        {v for (v,) in db.execute("select von from beziehung where zu=? and art in ('elternteil_von','grosselternteil_von','geschwister_von','ehe_mit','partner_von','verwandt_mit')", (i,))}
    spitz = [(p, n, von, nicht) for p, n, von, nicht in db.execute("select person, name, von, nicht from spitzname") if len(n) <= 6 and " " not in n]
    def erlaubt(p, von, sprecher):
        if sprecher == p: return True
        if re.search(r"(?i)familie", von) and sprecher in familie(p): return True
        for t in re.split(r",| und |;", re.sub(r"„[^“]*“|\bnur\b|\bihre?\b|\bseine?\b", "", von)):
            t = t.strip()
            if not t: continue
            if any(i == sprecher for i in weltdb.finde(t)) or (t.split()[0] in vorn and vorn[t.split()[0]] == sprecher): return True
        return False
    def du(a, b):
        if b in familie(a): return True
        if db.execute("select 1 from verbindung where (von=? and zu=?) or (von=? and zu=?)", (a, b, b, a)).fetchone(): return True
        org = lambda x: {z for (z,) in db.execute("select zu from beziehung where von=? and art='mitglied_von'", (x,))}
        return bool(org(a) & org(b))
    for i, q, sp, an in _reden(zeilen, vorn):
        if not sp: continue
        for p, n, von, nicht in spitz:
            if re.search(r"(?<![\wäöüß])" + re.escape(n) + r"(?![\wäöüß])", q) and not erlaubt(p, von, sp):
                out.append((i, f"Spitzname „{n}“ für {name(p)}: hier sagt ihn {name(sp)}; laut Privatem Netz: {von[:80]}"))
        if an and FORMELL.search(" " + q) and du(sp, an):
            out.append((i, f"Anrede: {name(sp)} siezt {name(an)}? Die beiden duzen sich (Netz, Familie oder gemeinsame Organisation)"))
    return out


FW_ROLLEN = [  # (Muster im Satz nahe dem Namen, was die Person dafür braucht, Prüffunktion über Funktion+Zusatz)
    (r"\bMaschinist\w*|\bam Pumpenstand\b|\bfährt (?:das|den) (?:HLF|LF|TLF|DLK|ELW|RW|WLF|GW)", "Maschinist", lambda f: "maschinist" in f),
    (r"\bTruppführer\w*", "Truppführer", lambda f: any(x in f for x in ("truppführer", "gruppenführer", "zugführer", "verbandsführer"))),
    (r"\bGruppenführer\w*", "Gruppenführer", lambda f: any(x in f for x in ("gruppenführer", "zugführer", "verbandsführer"))),
    (r"\bZugführer\w*|\bEinsatzleit\w*|\bC-Dienst\b", "Zugführer", lambda f: any(x in f for x in ("zugführer", "verbandsführer", "wehrleiter", "c-dienst", "b-dienst"))),
    (r"\bBedienstand\b|\bKorb der Drehleiter\b|\bdie Leiter (?:aus|hoch|in Stellung)", "Maschinist Drehleiter", lambda f: "drehleiter" in f),
    (r"\bKettensäge\b|\bMotorkettensäge\b", "Motorkettensäge", lambda f: "kettensäge" in f),
    (r"\bBoot\b.{0,20}\b(fährt|steuert)|\bBootsführer\w*", "Bootsführer", lambda f: "boot" in f),
    (r"\bDrohne\b", "Drohnenpilot", lambda f: "drohne" in f),
]


def feuerwehr(zeilen):
    """Wer im Text eine Rolle übernimmt, für die ihm laut Organisationsband die Ausbildung fehlt (nur Wehrmitglieder)."""
    out = []
    try:
        import weltdb
        db = weltdb.verbindung()
    except Exception:
        return out
    vorn = {n: i for n, i in BESETZUNG.items() if " " not in n}
    info = {}
    def quali(i):
        if i not in info:
            e = db.execute("select group_concat(wert, ' · ') from eigenschaft where id=? and schluessel in ('fw_funktion','fw_zusatz')", (i,)).fetchone()[0]
            info[i] = (e or "").lower() if e else None
        return info[i]
    for i, z in zeilen:
        if not z.strip(): continue
        for satz in SATZ.split(ohne_rede(z)):
            tok = re.findall(r"[\wäöüßÄÖÜéèëç/'.-]+", satz)
            for k, w in enumerate(tok):
                if w not in vorn: continue
                p = vorn[w]; f = quali(p)
                if f is None: continue
                nah = " ".join(tok[max(0, k - 4): k + 6])
                for rx, braucht, ok in FW_ROLLEN:
                    if re.search(rx, nah) and not ok(f):
                        out.append((i, f"Feuerwehr: {w} als {braucht}? Laut Organisationsband: {f}"))
    return list(dict.fromkeys(out))


TEMPO = {"zu fuß": 85, "gehen": 85, "läuft": 85, "laufen": 85, "mit dem rad": 300, "radelt": 300, "mit dem fahrrad": 300,
         "mit dem auto": 700, "fährt": 700, "fahrt": 700, "mit dem wagen": 700, "mit der bahn": 700, "mit der straßenbahn": 350}   # Meter je Minute, großzügig
ZEIT_RX = re.compile(r"\b(\d{1,3}|ein|eine|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|fünfzehn|zwanzig|dreißig|vierzig|fünfzig|sechzig)\s+Minuten?\b")
WEG_RX = re.compile(r"\b(\d+(?:,\d+)?)\s*(km|Kilometer|Meter|m)\b")


def wege(zeilen, ort):
    """Zeit- oder Entfernungsangaben zwischen zwei Orten gegen die Luftlinie auf dem Stadtplan."""
    out = []
    try:
        import weltdb
    except Exception:
        return out
    arten = ["bauwerk", "straße", "platz", "viertel", "teilgebiet", "dorf", "hof", "betrieb", "adresse", "gewässer"]
    for i, z in zeilen:
        for satz in SATZ.split(z):
            zt = ZEIT_RX.search(satz); wg = WEG_RX.search(satz)
            if not (zt or wg): continue
            orte = [n for n, _ in weltdb.im_text(satz, arten)]
            if len(orte) == 1 and ort: orte = [ort.split(",")[0]] + orte
            if len(orte) < 2: continue
            e = weltdb.entfernung(orte[0], orte[1])
            if not e: continue
            luft, richtung = e
            kl = satz.lower()
            art = "fuss" if any(k in kl for k in ("zu fuß", "gehen", "läuft", "laufen", "spazier")) else (
                "auto" if any(k in kl for k in ("mit dem auto", "fährt", "fahrt", "mit dem wagen")) else None)
            netz = weltdb.weg(orte[0], orte[1], art) if art else None
            if zt and netz:   # Straßennetz des Stadtplans: Fußweg 4,8 km/h, Auto bei freier Fahrt
                w = zt[1].lower(); minuten = int(w) if w.isdigit() else ZAHL.get(w, 1 if w in ("ein", "eine") else 0)
                if minuten and (minuten + 1 < netz["min"] * 0.75 or minuten > netz["min"] * 1.5 + 3):
                    out.append((i, f"Weg {orte[0]} – {orte[1]}: Text {minuten} min {'zu Fuß' if art == 'fuss' else 'mit dem Auto'}, "
                                   f"auf dem Stadtplan {netz['weg_m'] / 1000:.1f} km, etwa {netz['min']:.0f} min"))
                zt = None
            if zt:
                w = zt[1].lower(); minuten = int(w) if w.isdigit() else ZAHL.get(w, 1 if w in ("ein", "eine") else 0)
                tempo = next((v for k, v in TEMPO.items() if k in kl), None)
                if tempo and minuten and luft > tempo * minuten * 1.15:
                    out.append((i, f"Weg {orte[0]} – {orte[1]}: Text {minuten} min, Luftlinie laut Stadtplan schon {luft} m (≈ {round(luft / tempo)} min oder mehr)"))
            if wg:
                meter = float(wg[1].replace(",", ".")) * (1000 if wg[2] in ("km", "Kilometer") else 1)
                wn = netz or weltdb.weg(orte[0], orte[1], "fuss")
                if meter < luft * 0.85:
                    out.append((i, f"Weg {orte[0]} – {orte[1]}: Text {wg[0]}, Luftlinie laut Stadtplan {luft} m"
                                   + (f", Weg {wn['weg_m'] / 1000:.1f} km" if wn else "")))
                elif wn and meter > 400 and abs(meter - wn["weg_m"]) > 0.4 * wn["weg_m"]:
                    out.append((i, f"Weg {orte[0]} – {orte[1]}: Text {wg[0]}, auf dem Stadtplan {wn['weg_m'] / 1000:.1f} km"))
    return out


KLEID = ["Jeans", "Hose", "Leggings", "Shorts", "Minirock", "Rock", "Kleid", "Top", "Shirt", "Hemd", "Bluse", "Pullover", "Pulli",
         "Strickjacke", "Cardigan", "Hoodie", "Sweatshirt", "Bikerjacke", "Lederjacke", "Jacke", "Mantel", "Parka", "Weste", "Mütze",
         "Beanie", "Schal", "Handschuhe", "Stiefel", "Stiefeletten", "Overknees", "Boots", "Sneaker", "Turnschuhe", "Laufschuhe", "Gürtel",
         "Kette", "Ohrringe", "Brille", "Sonnenbrille", "Strumpfhose", "Overall", "Latzhose", "Fleecejacke", "Daunenjacke", "Trenchcoat", "Troyer"]
FARBE = ["Schwarz", "Weiß", "Weiss", "Cremeweiß", "Creme", "Grau", "Anthrazit", "Taupe", "Beige", "Braun", "Cognac", "Rot", "Bordeaux", "Rosa",
         "Altrosa", "Pink", "Blau", "Jeansblau", "Dunkelblau", "Marine", "Navy", "Grün", "Oliv", "Olivgrün", "Flaschengrün", "Petrol",
         "Gelb", "Senf", "Orange", "Mint", "Gold", "Silber", "Lila", "Violett", "Khaki"]
ALLGEMEIN = {"Jacke", "Weste", "Mütze", "Mantel"}   # Simon, 22.12.: reicht ohne Beschreibung; Kleiderschrank bleibt verbindlich
DIENST = re.compile(r"(?i)einsatz|warnweste|helm|flammschutz|überhose|dienst|kasack|arbeitskleidung|haarschutz|umkleide|spind|vom haken|wäschesack")


def kleidung(zeilen):
    """Kleidung im Text gegen den Kleiderschrank der Figur: Stück vorhanden, Farbe passt."""
    out = []
    try:
        import weltdb
        db = weltdb.verbindung()
    except Exception:
        return out
    vorn = {n: i for n, i in BESETZUNG.items() if " " not in n}
    schrank = {}
    def stuecke(p):
        if p not in schrank:
            schrank[p] = [(n + " " + (b or "")).lower() for n, b in db.execute("""select d.name, (select wert from eigenschaft where id=d.id and schluessel='beschreibung')
                          from beziehung r join ding d on d.id=r.zu where r.von=? and r.art='besitzt'""", (p,))]
        return schrank[p]
    kl_rx = re.compile(r"(?<![\wäöüß-])(" + "|".join(sorted(KLEID, key=len, reverse=True)) + r")(?![a-zäöüß])")
    fa_rx = re.compile(r"(?i)(?<![\wäöüß])(" + "|".join(sorted(FARBE, key=len, reverse=True)) + r")\w*")
    letzter = None
    for i, z in zeilen:
        if not z.strip() or z.startswith(">") or z.startswith("*"): continue
        for satz in SATZ.split(ohne_rede(z)):
            namen = [vorn[w] for w in re.findall(r"[A-ZÄÖÜ][\wäöüßéèëç'-]+", satz) if w in vorn]
            if namen: letzter = namen[0] if len(set(namen)) == 1 else None
            p = letzter
            if not p or not stuecke(p) or DIENST.search(satz): continue
            if re.search(r"(?i)\b(betrachtet|Schaufenster|Puppe|Bügel|Kleiderstange|im Laden hängt|verkauft|anprobiert)\b", satz): continue   # nicht getragen
            for m in kl_rx.finditer(satz):
                n = m[1]; inhalt = stuecke(p)
                stamm = re.sub(r"(en|n|s|e)$", "", n.lower()) if len(n) > 5 else n.lower()
                vor_ = re.search(r"(?i)(" + "|".join(FARBE) + r")\w*\s+(?:[a-zäöüß]+\s+)?$", satz[:m.start()])
                nach_ = re.match(r"(?i)\s+in\s+(?:\w+\s+)?(" + "|".join(FARBE) + r")\w*", satz[m.end():])
                fen = " ".join(x[1] for x in (vor_, nach_) if x)
                if n in ALLGEMEIN and not fa_rx.search(fen): continue   # allgemein genannt, ohne Farbe: reicht
                if not any(n.lower() in x or stamm in x for x in inhalt):
                    out.append((i, f"Kleidung: „{n}“ bei {weltdb.ding(p)['name']} – kein solches Stück im Kleiderschrank")); continue
                for f in fa_rx.findall(fen):
                    passend = [x for x in inhalt if n.lower() in x or stamm in x]
                    if passend and not any(f.lower()[:4] in x for x in passend):
                        out.append((i, f"Kleidung: „{n}“ in {f} bei {weltdb.ding(p)['name']} – im Kleiderschrank nur: " + "; ".join(x.split(" ")[0] + " " + x.split(".")[0][len(x.split(" ")[0]):][:50] for x in passend[:3])))
    return list(dict.fromkeys(out))


W_SCHNEIT = re.compile(r"(?i)\b(es schneit|schneit es|schneite|schneien|Schneefall|Schneeflocken|Flocken (?:fallen|fielen|treiben|trieben|tanzen|tanzten|wirbeln|rieseln|sinken)|"
                       r"fallende\w* Schnee|Schneetreiben|Schneegestöber)\b")
W_NICHT_SCHNEIT = re.compile(r"(?i)vom Dach|von den (?:Ästen|Zweigen|Dächern)|vom (?:Ast|Baum|Zweig)|aufgewirbelt|wirbelt\w* \w* ?auf|Schneekanone|Schneekugel|Schneefräse|morgen|übermorgen|angesagt|soll\b|Vorhersage|Wetterbericht|letzte\w* (?:Winter|Woche)|gestern")
W_NEU = re.compile(r"(?i)\b(Neuschnee|frisch gefallene\w* Schnee|frische\w* Schnee|über Nacht geschneit|in der Nacht geschneit|heute Nacht geschneit)\b")
W_REGEN = re.compile(r"(?i)\b(es regnet|regnet es|regnete|Regentropfen|Nieselregen|nieselt\w*|Platzregen|Regenschauer|im Regen|der Regen|Regen prasselt|Regen trommelt)\b")
W_KLAR = re.compile(r"(?i)(Sternenhimmel|sternklar\w*|wolkenlos\w*|klare\w* (?:Nacht)?himmel|blaue\w* Himmel|Himmel (?:ist|war|wird) (?:klar|blau|wolkenlos)|Milchstraße|Sterne (?:am|über|stehen|standen|funkeln|funkelten|glitzern))")
W_BEDECKT = re.compile(r"(?i)(Himmel (?:ist |war )?(?:bedeckt|grau|verhangen|bleiern)|Wolkendecke|bewölkt\w*|graue\w* Himmel|tief hängende\w* Wolken|verhangene\w* Himmel|bleierne\w* Himmel)")
W_NEBEL = re.compile(r"(?i)\b(Nebel\w*|neblig\w*|Hochnebel)\b")
W_NICHT_NEBEL = re.compile(r"(?i)\bwie (?:ein\w* )?Nebel|Atem|Nebelmaschine|Nebelscheinwerfer|Nebelschlussleuchte|Bühnennebel|Trockennebel|Dampf|Kaffee|Tee\b|Dusche|Kamin|Rauch")
W_SONNE = re.compile(r"(?i)\b(Sonnenschein|Sonnenlicht|die Sonne scheint|scheint die Sonne|schien die Sonne|in der Sonne|Sonne blendet|Sonnenstrahl\w*)\b")
W_STURM = re.compile(r"(?i)\b(Sturm|stürm(?:t|isch\w*)|Orkan|Sturmböe\w*|Föhnwind|Föhnlage|Föhnsturm|Föhn (?:weht|bläst|drückt|setzt|fällt))\b")
W_NICHT_STURM = re.compile(r"(?i)Sturmhaube|Sturmlampe|Sturmklingel|Sturmfeuerzeug|Ansturm|Sturm im Wasserglas|Sturm und Drang|stürmt (?:auf|in|hinaus|herein|los|davon)|stürmisch\w* (?:Beifall|Applaus|Begrüßung|Umarmung)")
W_WINDSTILL = re.compile(r"(?i)\b(windstill\w*|kein Lüftchen|kein Wind|regungslos hängen die Fahnen)\b")
W_GRAD = re.compile(r"(?i)(?<![\w,.])(minus |plus |−|-)?(\d{1,2}|" + "|".join(sorted([w for w in ZAHL if ZAHL[w] <= 40], key=len, reverse=True)) +
                    r")\s*(?:Grad|°\s*C?)(?:\s+(unter|über) (?:null|Null))?")
W_NICHT_GRAD = re.compile(r"(?i)Fieber|Körper|Wasser\b|Ofen|Sauna|Backofen|Kühl\w*|Gefrier\w*|Neigung|Steigung|Winkel|Kurve|Drehung|drinnen|im Raum|Zimmer|Halle|Thermostat|Heizung|Grad Celsius im|Kerntemperatur|Badewanne|Glühwein|Tee|Kaffee|Suppe|Milch")
W_HOEHE = re.compile(r"(?i)(\d{1,3}|" + "|".join(sorted(ZAHL, key=len, reverse=True)) + r")\s*(?:Zentimeter|cm)\b")
W_METER = re.compile(r"(?i)\b(einen|ein|anderthalb|eineinhalb|zwei|\d(?:,\d)?)\s*Meter (?:hoch|Schnee|tief)\b")
W_KEIN_SCHNEE = re.compile(r"(?i)\b(kein Schnee|keinen Schnee|schneefrei\w*|aper\w*)\b")
W_SCHNEE_LIEGT = re.compile(r"(?i)\b(Schnee liegt|Schnee lag|verschneit\w*|Schneedecke|Schneewehe\w*|tief im Schnee|knirscht\w* (?:der )?Schnee|Schnee knirscht\w*|im Schnee)\b")


def wetter(zeilen, ort, zeitpunkt):
    """Wetter im Erzähltext gegen die Wetterchronik des Tags (wörtliche Rede und Nachrichten ausgenommen)."""
    out = []
    if not zeitpunkt: return out
    try:
        import weltdb, datetime as dt
    except Exception:
        return out
    tag = zeitpunkt.date() if hasattr(zeitpunkt, "date") else zeitpunkt
    uhr = zeitpunkt.time() if hasattr(zeitpunkt, "time") else None
    try:
        w = weltdb.wetter_am(tag, uhr, ort)
        vortag = weltdb.wetter_am(tag - dt.timedelta(days=1), None, ort)
    except Exception:
        return out
    zone = w["zone"]; kurz = f"laut Wetterchronik {w['datum'][8:10]}.{w['datum'][5:7]}.: {w['wort']}"
    h = (uhr.hour + uhr.minute / 60) if uhr else None
    def nebel_ok():
        if zone == "Vorland": return False
        if w["nebel_bis"] and h is not None:
            nb = int(w["nebel_bis"].split(":")[0]) + int(w["nebel_bis"].split(":")[1]) / 60
            if h <= nb + 1: return True
            if h >= 20:   # Nebel des nächsten Morgens bildet sich in der Nacht
                try: return bool(weltdb.wetter_am(tag + dt.timedelta(days=1), None, ort)["nebel_bis"])
                except Exception: return False
            return False
        return bool(w["nebel_bis"]) and h is None
    for i, z in zeilen:
        if not z.strip() or z.startswith(">"): continue
        for satz in SATZ.split(ohne_rede(z)):
            if W_SCHNEIT.search(satz) and not W_NICHT_SCHNEIT.search(satz) and w["art"] not in ("Schnee", "Schneeregen"):
                out.append((i, f"Wetter: Schneefall im Text – {kurz}"))
            if W_NEU.search(satz) and not w["neu"] and not vortag["neu"]:
                out.append((i, f"Wetter: Neuschnee im Text – laut Wetterchronik an diesem Tag und am Vortag kein Neuschnee"))
            if W_REGEN.search(satz) and w["art"] not in ("Regen", "Schneeregen"):
                out.append((i, f"Wetter: Regen im Text – {kurz}"))
            if W_KLAR.search(satz) and w["wolken"] == "bedeckt":
                out.append((i, f"Wetter: klarer Himmel im Text – {kurz}"))
            if W_BEDECKT.search(satz) and w["wolken"] == "klar":
                out.append((i, f"Wetter: bedeckter Himmel im Text – {kurz}"))
            if W_SONNE.search(satz) and w["wolken"] == "bedeckt" and not re.search(r"(?i)Sonnenbrille|Sonnenfeuer|Sonnenfenster", satz):
                out.append((i, f"Wetter: Sonne im Text – {kurz}"))
            nm = W_NEBEL.search(satz)
            if nm and not W_NICHT_NEBEL.search(satz[max(0, nm.start() - 40):nm.end() + 30]) and not nebel_ok():
                out.append((i, f"Wetter: Nebel im Text – laut Wetterchronik " + (f"Nebel nur bis {w['nebel_bis']} Uhr" if w["nebel_bis"] and zone != "Vorland" else
                                                                                   "im Vorland meist kein Nebel" if zone == "Vorland" else "an diesem Tag kein Nebel")))
            if W_STURM.search(satz) and not W_NICHT_STURM.search(satz) and not (w["sturm"] or w["foehn"]):
                out.append((i, f"Wetter: Sturm oder Föhn im Text – laut Wetterchronik Wind {w['wind']}"))
            if W_WINDSTILL.search(satz) and (w["sturm"] or "mäßig" in (w["wind"] or "")):
                out.append((i, f"Wetter: windstill im Text – laut Wetterchronik Wind {w['wind']}"))
            if zone != "Gebirge" and "temp" in w:
                for m in W_GRAD.finditer(satz):
                    if W_NICHT_GRAD.search(satz[max(0, m.start() - 50):m.end() + 40]): continue
                    v = m[2].lower(); v = int(v) if v.isdigit() else ZAHL.get(v)
                    if v is None: continue
                    neg = bool(m[1] and m[1].strip().lower() in ("minus", "−", "-")) or (m[3] or "").lower() == "unter"
                    v = -v if neg else v
                    tol = 3 if zone == "Stadt" else 4
                    if abs(v - w["temp"]) > tol:
                        out.append((i, f"Wetter: {m[0].strip()} im Text – laut Wetterchronik um {uhr:%H:%M} ca. {round(w['temp']):.0f} °C ({w['tmin']:.0f} bis {w['tmax']:.0f} °C, {zone})".replace("-", "−")))
            if zone != "Gebirge" and re.search(r"(?i)Schnee", satz):
                hoehen = []
                for m in W_HOEHE.finditer(satz):
                    v = m[1].lower(); hoehen.append(int(v) if v.isdigit() else ZAHL.get(v, 0))
                for m in W_METER.finditer(satz):
                    v = m[1].lower(); hoehen.append(int(150 if v in ("anderthalb", "eineinhalb") else 100 if v.startswith("ein") else 200 if v == "zwei" else float(v.replace(",", ".")) * 100))
                neu = bool(re.search(r"(?i)Neuschnee|frisch|über Nacht|geschneit", satz))
                for v in hoehen:
                    soll = (w["neu"] + vortag["neu"]) if neu else w["hoehe"]
                    if v and abs(v - soll) > max(10, soll * 0.25):
                        out.append((i, f"Wetter: {v} cm {'Neuschnee' if neu else 'Schnee'} im Text – laut Wetterchronik " +
                                    (f"Neuschnee {w['neu']} cm, am Vortag {vortag['neu']} cm" if neu else f"Schneehöhe {w['hoehe']} cm ({zone})")))
            if W_KEIN_SCHNEE.search(satz) and w["hoehe"] > 10 and zone != "Gebirge":
                out.append((i, f"Wetter: kein Schnee im Text – laut Wetterchronik Schneehöhe {w['hoehe']} cm ({zone})"))
            if W_SCHNEE_LIEGT.search(satz) and w["hoehe"] < 2 and zone != "Gebirge":
                out.append((i, f"Wetter: liegender Schnee im Text – laut Wetterchronik Schneehöhe {w['hoehe']} cm ({zone})"))
    return list(dict.fromkeys(out))


STILWORT = [  # (Muster im Text, Muster im Kanontext, Anzeige)
    (r"Fachwerk\w*", r"fachwerk", "Fachwerk"), (r"\b(?:[Gg]otisch\w*|\w*[Gg]otik)\b", r"goti", "gotisch"),
    (r"\b(?:[Rr]omanisch\w*|Romanik)\b", r"romani", "romanisch"), (r"\b[Bb]arock\w*", r"barock", "barock"),
    (r"\bRenaissance\b", r"renaissance", "Renaissance"), (r"\bJugendstil\w*", r"jugendstil", "Jugendstil"),
    (r"\b(?:Gründerzeit\w*|gründerzeitlich\w*)", r"gründerzeit", "Gründerzeit"), (r"\b(?:[Kk]lassizis\w*)", r"klassizis", "klassizistisch"),
    (r"\b(?:Backstein\w*|Klinker\w*|Ziegelbau\w*)", r"backstein|klinker|ziegelbau|ziegelmauer", "Backstein"),
    (r"\bSandstein\w*", r"sandstein", "Sandstein"), (r"\bGranit\w*", r"granit", "Granit"), (r"\bSchiefer\w*", r"schiefer", "Schiefer"),
    (r"\bReet\w*", r"reet", "Reet"), (r"\bBeton\w*", r"beton", "Beton"), (r"\bBlock(?:haus|bau)\w*", r"blockhaus|blockbau", "Blockbau"),
    (r"\b(?:Bruchstein\w*|Feldstein\w*)", r"bruchstein|feldstein", "Bruchstein")]
BAUNOMEN = re.compile(r"\b(Haus|Häuser\w*|Cottage|Villa|Scheune|Stall|Hütte|Kate|Gebäude|Fassade\w*|Giebel\w*|Mauer\w*|Wand|Wände|Dach|Dächer|Turm|Türme|Kirche|Halle|Fachwerk\w*|Bau\b|Front)\b")
STOCK = re.compile(r"(?i)\b(\d{1,2}|ein|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf)(?:stöckig\w*|geschossig\w*|\s+(?:Stockwerke|Geschosse|Etagen))\b")


def bauform(zeilen, ort):
    """Stil, Baustoff und Geschosse im Text gegen den Kanontext des genannten Bauwerks oder des Orts des Strangs."""
    out = []
    try:
        import weltdb
        db = weltdb.verbindung()
    except Exception:
        return out
    texte = {}
    def text(i):
        if i not in texte:
            n = weltdb.ding(i)["name"] if weltdb.ding(i) else ""
            texte[i] = (weltdb.bautext(i) + "\n" + weltdb.umfeld_text(re.sub(r"\s*\([^)]*\)$", "", n))).lower()
        return texte[i]
    ort_ids = []
    for teil in [x.strip() for x in (ort or "").split(",")]:
        for i in weltdb.finde(teil):
            if (weltdb.ding(i) or {}).get("art") in ("bauwerk", "adresse", "platz", "hof", "betrieb"): ort_ids.append(i)
    arten = ["bauwerk", "adresse"]
    for i, z in zeilen:
        if not z.strip() or z.startswith(">") or re.match(r"^\*[^*]+\*\s*$", z.strip()): continue
        for satz in SATZ.split(ohne_rede(z)):
            treffer = [(m, k, anz) for m, k, anz in STILWORT if re.search(m, satz)]
            stock = STOCK.search(satz)
            if not treffer and not stock: continue
            ids = [j for _, j in weltdb.im_text(satz, arten)]
            if not ids and BAUNOMEN.search(satz): ids = ort_ids[:1]
            for j in ids[:2]:
                t = text(j); name = weltdb.ding(j)["name"]
                if len(t) < 40: continue
                for m, k, anz in treffer:
                    if re.search(r"(?i)" + m, satz) and not re.search(k, t):
                        stil = db.execute("select wert from eigenschaft where id=? and schluessel='baustil'", (j,)).fetchone()
                        out.append((i, f"Bauform: „{re.search(m, satz)[0]}“ bei {name} – nicht im Kanon zu diesem Ort" + (f"; laut Gebäudeführer: {stil[0][:120]}" if stil else "")))
                if stock:
                    g = db.execute("select wert from eigenschaft where id=? and schluessel='geschosse'", (j,)).fetchone() or \
                        db.execute("""select e.wert from eigenschaft e join eigenschaft b on b.wert=e.id where b.id=? and b.schluessel='gf_bauwerk'
                                      and e.schluessel='geschosse'""", (j,)).fetchone()
                    if g:
                        w = stock[1].lower(); n_ = int(w) if w.isdigit() else ZAHL.get(w, 1 if w == "ein" else 0)
                        lo, hi = (int(x) for x in (g[0].split("–") + g[0].split("–"))[:2])
                        if n_ and not lo - 1 <= n_ <= hi + 1:
                            out.append((i, f"Bauform: {stock[0]} bei {name} – laut Gebäudeführer {g[0]} Geschosse"))
    return list(dict.fromkeys(out))


ZAHL_BEZUG = re.compile(r"(?<![\w.,])(\d{1,3}(?:\.\d{3})+|\d+(?:,\d+)?|" + "|".join(sorted(ZAHL, key=len, reverse=True)) + r")\s+([A-ZÄÖÜ][\wäöüß-]{2,})")


def zahlen(zeilen):
    """Zahlen im Erzähltext gegen das Zahlenregister (Einheit oder Kernwort direkt hinter der Zahl, übrige Kernwörter im Satz)."""
    out = []
    try:
        import weltdb
        rows = [dict(r) for r in weltdb.verbindung().execute("select * from kennzahl where wert is not null")]
    except Exception:
        return out
    stamm = lambda w: re.sub(r"(en|n|e|s)$", "", w.lower())
    for i, z in zeilen:
        if not z.strip() or z.startswith(">") or re.match(r"^\*[^*]+\*\s*$", z.strip()): continue
        for satz in SATZ.split(ohne_rede(z)):
            for m in ZAHL_BEZUG.finditer(satz):
                roh = m[1]; v = float(roh.replace(".", "").replace(",", ".")) if roh[0].isdigit() else float(ZAHL.get(roh.lower(), -1))
                if v < 0 or (1900 <= v <= 2100 and roh.isdigit()): continue   # Jahreszahlen
                bez = stamm(m[2]); sl = satz.lower(); beste = []
                for r in rows:
                    kern = [k for k in r["kern"].split() if len(k) >= 4]
                    einh = [stamm(x) for x in re.findall(r"[\wäöüß]{4,}", r["einheit"] or "")]
                    if bez not in [stamm(k) for k in kern] + einh: continue
                    rest = [k for k in kern if stamm(k) != bez]
                    if (not rest and (len(kern) != 1 or len(kern[0]) < 8)) or not all(stamm(k) in sl for k in rest): continue   # ein langes Wort wie „Gästebetten“ reicht
                    if re.search(r"(?i)im jahr|je monat|je tag", r["einheit"] or "") and not re.search(r"(?i)\bjahr|\bjährlich|monat|täglich|am tag", satz): continue
                    beste.append((len(rest), r))
                if not beste: continue
                beste.sort(key=lambda x: -x[0]); n, r = beste[0]
                if len([b for b in beste if b[0] == n]) > 1: continue   # mehrdeutig
                tol = 0.15 if r["ungefaehr"] else 0.0
                if abs(v - r["wert"]) > max(tol * r["wert"], 0.001):
                    out.append((i, f"Zahl: „{m[0]}“ – laut Zahlenregister {r['gegenstand'][:70]}: {r['wert_text']} {r['einheit']} ({r['fundstelle']})"))
    return list(dict.fromkeys(out))


ESSEN = re.compile(r"(?i)\b(isst|aß|essen|probiert\w*|beißt|biss|kaut\w*|nimmt sich|schiebt sich|lädt sich|bestellt\w*|nascht|futtert)\b")
NEGATION = re.compile(r"(?i)\b(kein\w*|nicht|nie|statt|sortiert\w* .{0,30}aus|schiebt .{0,40} zu|lässt .{0,30} liegen|rührt .{0,20} nicht)\b")
VOR_NEG = r"(?i)\b(?:kein\w*|nicht|nie|ohne|statt)\s+(?:\S+\s+){0,2}"   # direkt vor dem Gegenstand
FLEISCH = r"Fleisch|Braten|Steak|Wurst|Würstchen|Bratwurst|Schnitzel|Burger|Speck|Hähnchen|Hühnchen|Schinken|Gulasch|Lamm|Rind\w*|Schwein\w*|Hack\w*"
FAHREN = re.compile(r"(?i)\b(fährt|fuhr|radelt\w*|steigt auf|schwingt sich auf|tritt in die Pedale|schiebt)\b")


def alltag(zeilen):
    """Essen, Fortbewegung, Kaffee und Mundart der acht gegen ihr Vollprofil (Weltdatenbank, Tabelle profil)."""
    out = []
    try:
        import weltdb
        db = weltdb.verbindung()
    except Exception:
        return out
    eig = {}
    for i, k, w in db.execute("select id, schluessel, wert from eigenschaft where schluessel in ('nie','tut_nicht','kaffee','marker','sprache')"):
        eig.setdefault(i, {}).setdefault(k, []).append(w)
    vorn = {n: i for n, i in BESETZUNG.items() if " " not in n and i in eig}
    if not vorn: return out
    name = lambda i: weltdb.ding(i)["name"]
    def stamm(w):
        w = w.strip(); return w[:-1] if w.endswith(("n", "e")) and len(w) > 4 else w
    letzter = None
    for i, z in zeilen:
        if not z.strip() or z.startswith(">") or re.match(r"^\*[^*]+\*\s*$", z.strip()): continue
        for satz in SATZ.split(ohne_rede(z)):
            namen = [vorn[w] for w in re.findall(r"[A-ZÄÖÜ][\wäöüßéèëç'-]+", satz) if w in vorn]
            if namen: letzter = namen[0] if len(set(namen)) == 1 else None
            p = letzter
            if not p: continue
            e = eig[p]
            if ESSEN.search(satz) and not NEGATION.search(satz):
                for n in e.get("nie", []):
                    rx = FLEISCH if n == "Fleisch" else re.escape(stamm(n)) + r"\w*"
                    if re.search(r"(?i)(?<![\wäöüß])(" + rx + r")", satz) and not re.search(VOR_NEG + r"(?:" + rx + r")", satz):
                        out.append((i, f"Alltag: {name(p)} isst „{re.search('(?i)(' + rx + ')', satz)[1]}“ – laut Vollprofil, Kapitel XI, nie: {n}"))
            if FAHREN.search(satz) and not NEGATION.search(satz) and not re.search(r"(?i)\bohne\s+(?:\S+\s+){0,2}(?:Fahrrad|Rad|Motorrad)", satz):
                for n in e.get("tut_nicht", []):
                    if re.search(r"(?<![\wäöüß-])" + re.escape(n) + r"(?![a-zäöüß])", satz) and not (n == "Rad" and re.search(r"Motorrad|Fahrrad|Lenkrad", satz)):
                        out.append((i, f"Alltag: {name(p)} und {n} – laut Vollprofil, Kapitel XIII, tut die Figur das nicht"))
            if "schwarz" in e.get("kaffee", []) and re.search(r"(?i)Kaffee|Tasse", satz) and re.search(r"(?i)\b(mit Milch|Milchkaffee|Latte|Cappuccino|Zucker|Sahne|Hafermilch)\b", satz) and not NEGATION.search(satz):
                out.append((i, f"Alltag: {name(p)} trinkt den Kaffee laut Vollprofil, Kapitel XI, schwarz"))
    # Mundart in der wörtlichen Rede
    for i, q, sp, an in _reden(zeilen, vorn):
        if not sp or sp not in eig: continue
        e = eig[sp]; ohne = "Hochdeutsch ohne Dialekt" in e.get("sprache", [])
        if not ohne and "Lundhardeer Einschlag" not in e.get("sprache", []): continue
        import weltdb
        for mk in weltdb.marker():
            if re.search(r"(?i)(?<![\wäöüß])" + re.escape(mk) + r"(?![\wäöüß])", q):
                if ohne: out.append((i, f"Stimme: „{mk}“ bei {name(sp)} – laut Vollprofil Hochdeutsch, ohne Dialekt"))
                elif mk in ("nich", "dat", "wat", "mer") and mk not in e.get("marker", []):
                    out.append((i, f"Stimme: „{mk}“ bei {name(sp)} – laut Referenzsatz nur: {', '.join(e.get('marker', [])) or 'keine Marker'}"))
    return list(dict.fromkeys(out))


MARKEN = ["Aston Martin", "BMW", "Porsche", "Audi", "Ferrari", "Mercedes", "Tatuus", "Cupra", "Hyundai", "Honda", "Lamborghini", "McLaren",
          "Ford", "Cadillac", "Toyota", "Peugeot", "Alpine", "Lexus", "Corvette", "Acura", "Alfa Romeo", "Ligier", "Oreca", "Lotus", "Opel", "VW", "Volkswagen"]
RENNWORT = re.compile(r"(?i)\b(Renn\w*|Qualifying|Startnummer|Box\w*|am Ring|Ring\b|Strecke|Cockpit|Lauf\b|Läufe|Cup\b|Startaufstellung|Boxengasse|Saison|Pole|Podium)")
PLATZ_WORT = {"Meister": 1, "Meisterin": 1, "Vizemeister": 2, "Vizemeisterin": 2, "Siegerin": 1, "Sieger": 1, "Erste": 1, "Erster": 1,
              "Zweite": 2, "Zweiter": 2, "Dritte": 3, "Dritter": 3, "Vierte": 4, "Vierter": 4, "Fünfte": 5, "Fünfter": 5,
              "Sechste": 6, "Sechster": 6, "Siebte": 7, "Siebter": 7, "Achte": 8, "Achter": 8, "Neunte": 9, "Neunter": 9, "Zehnte": 10, "Zehnter": 10}
VORSAISON = re.compile(r"(?i)letzte\w* (?:Saison|Jahr|Sommer)|Vorjahr|vergangene\w* (?:Saison|Sommer|Jahr)|\b2026\b|Meister(?:in)?\b|Vizemeister")


def motorsport(zeilen, zeitpunkt=None):
    """Motorsport im Text (auch in wörtlicher Rede) gegen Starterfelder, Motorsportchronik und Ergebnisse."""
    out = []
    try:
        import weltdb
        db = weltdb.verbindung()
        rows = [dict(r) for r in db.execute("select * from startplatz where person is not null")]
    except Exception:
        return out
    if not rows: return out
    fahrer = {}
    for r in rows: fahrer.setdefault(r["person"], []).append(r)
    namen = {}
    for r in rows: namen[r["fahrer"]] = r["person"]
    for n, i in BESETZUNG.items():
        if i in fahrer: namen.setdefault(n, i)
    nrx = re.compile(r"(?<![\wäöüß])(" + "|".join(re.escape(n) for n in sorted(namen, key=len, reverse=True)) + r")(?![\wäöüß])")
    teams = {nm.lower(): (i, nm) for i, nm in db.execute("select id, name from ding where art='team'")}
    zp = zeitpunkt.isoformat(" ", "minutes") if hasattr(zeitpunkt, "hour") else (str(zeitpunkt) + " 23:59" if zeitpunkt else None)
    for i, z in zeilen:
        if not z.strip() or re.match(r"^\*[^*]+\*\s*$", z.strip()): continue
        for satz in re.split(r"(?<=[.!?“])\s+(?=[A-ZÄÖÜ„])", z.lstrip("> ")):
            wer = list(dict.fromkeys(namen[m[1]] for m in nrx.finditer(satz)))
            if len(wer) != 1: continue
            p = wer[0]; st = fahrer[p]; name = weltdb.ding(p)["name"]
            nrs = {r["nr"] for r in st}
            for m in re.finditer(r"(?:Startnummer|Nummer|#)\s*(\d{1,3})\b", satz):
                if m[1] not in nrs: out.append((i, f"Motorsport: Startnummer {m[1]} bei {name} – laut Starterfeldern #{', #'.join(sorted(nrs, key=int))}"))
            for tn, (ti, tname) in teams.items():
                if re.search(r"(?<![\wäöüß])" + re.escape(tn) + r"(?![\wäöüß])", satz.lower()) and re.search(r"(?i)\b(für|bei|im Team|vom Team|von)\b", satz):
                    if ti not in {r["team_id"] for r in st}:
                        out.append((i, f"Motorsport: Team „{tname}“ bei {name} – laut Starterfeldern {'; '.join(sorted({r['team'] for r in st}))}"))
            if RENNWORT.search(satz):
                for mk in MARKEN:
                    if re.search(r"(?<![\wäöüß])" + re.escape(mk) + r"(?![\wäöüß])", satz) and not any(mk.lower() in r["wagen"].lower() for r in st):
                        out.append((i, f"Motorsport: {mk} als Rennwagen bei {name} – laut Starterfeldern {'; '.join(sorted({r['wagen'] for r in st}))}"))
            # Plätze: Vorsaison gegen die Motorsportchronik, sonst gegen das letzte Ergebnis vor dem Strang
            pl = None
            m = re.search(r"(?i)\bPlatz\s*(\d{1,2})\b|\bP(\d{1,2})\b|\b(\d{1,2})\.\s*Platz\b", satz)
            if m: pl = int(m[1] or m[2] or m[3])
            else:
                w = re.search(r"\b(" + "|".join(PLATZ_WORT) + r")\b", satz)
                if w: pl = PLATZ_WORT[w[1]]
                elif re.search(r"(?i)\b(gewinnt|gewann|gewonnen|siegt\w*|Sieg\b|Pole)", satz): pl = 1
            if pl is None or not RENNWORT.search(satz): continue   # „Tempo, Meister“ ist eine Anrede, kein Titel
            if VORSAISON.search(satz):
                vs = db.execute("select platz, serie, wertung from saisonplatz where person=? order by jahr desc", (p,)).fetchall()
                if vs and pl not in [r["platz"] for r in vs]:
                    out.append((i, f"Motorsport: Platz {pl} der Vorsaison bei {name} – laut Motorsportchronik " + "; ".join(f"{r['serie']} {r['wertung']}: Platz {r['platz']}" for r in vs)))
                elif not vs and pl <= 2 and re.search(r"Meister|Vizemeister", satz):
                    out.append((i, f"Motorsport: Meistertitel bei {name} – nicht in der Motorsportchronik"))
                continue
            if not zp: continue
            art = "q" if re.search(r"(?i)\bPole|Qualifying|Startplatz", satz) else "r"
            letzt = db.execute("""select e.* from rennergebnis e join rennsitzung s on s.beginn=e.beginn and s.serie=e.serie and s.name=e.name
                                  where e.person=? and s.ende<=? and s.art=? order by e.beginn desc limit 1""", (p, zp, art)).fetchone()
            if not letzt: continue
            ist = None if letzt["aus"] else (letzt["kp"] or letzt["platz"])
            if ist != pl:
                out.append((i, f"Motorsport: Platz {pl} bei {name} – laut Motorsportchronik {letzt['lauf']}, {letzt['name']}: " + ("Ausfall" if ist is None else f"Platz {ist}")))
    return list(dict.fromkeys(out))


TRAM = re.compile(r"\b(Straßenbahn\w*|Tram\w*|GT8|ET12)\b|\bLinie ([123E])\b")
SEIL = re.compile(r"\b(Seilbahn\w*|Gondel\w*)\b")
ZUG = re.compile(r"\b(RE|RB|Regionalexpress|Regionalbahn)\b")
LAEUFT = re.compile(r"(?i)\b(fährt|fahren|kommt|kommen|hält|halten|quietscht|rattert|klingelt|bimmelt|rollt|rollen|biegt|steig\w* (?:ein|aus|zu)|nimmt (?:die|den)|nehmen (?:die|den)|wartet auf die|schwebt|gleitet)\b")
ANDERE_ZEIT = re.compile(r"(?i)\b(\d{1,2}(?::\d\d)? Uhr|morgen\w*|nachher|später|gestern|früher|sonst|tagsüber|wenn|nie|kein\w*|nicht mehr|erst wieder|ab \d)\b")


def nahverkehr(zeilen, zeitpunkt=None):
    """Straßenbahn, Seilbahn und Züge im Text gegen Haltestellenregister, Linienwege, Takt und Betriebszeiten."""
    out = []
    try:
        import weltdb
        db = weltdb.verbindung()
        halte = {n: ls.split() for n, ls in db.execute("select name, linien from halt where art='Straßenbahn'")}
    except Exception:
        return out
    if not halte: return out
    hrx = re.compile(r"(?<![\wäöüß-])(" + "|".join(re.escape(h) for h in sorted(halte, key=len, reverse=True)) + r")(?![\wäöüß])")
    zp = zeitpunkt if hasattr(zeitpunkt, "hour") else None
    for i, z in zeilen:
        if not z.strip() or re.match(r"^\*[^*]+\*\s*$", z.strip()): continue
        for satz in SATZ.split(z.lstrip("> ")):
            erz = ohne_rede(satz)
            # Linie und Haltestelle im selben Satz: liegt die Haltestelle an der Linie?
            for m in re.finditer(r"\bLinie ([123E])\b", satz):
                for h in hrx.findall(satz):
                    if m[1] not in halte[h]:
                        out.append((i, f"Nahverkehr: Linie {m[1]} an der Haltestelle {h} – dort halten laut Haltestellenregister Linie {', '.join(halte[h])}"))
            # „Haltestelle X“, die es nicht gibt
            for m in re.finditer(r"\bHaltestelle (?:am |an der |beim |vor dem |vor der )?([A-ZÄÖÜ][\wäöüß-]+(?: [A-ZÄÖÜ][\wäöüß-]+)?)", satz):
                if not hrx.search(satz) and not re.match(r"(Straßenbahn|Bus|Linie)", m[1]):
                    out.append((i, f"Nahverkehr: Haltestelle „{m[1]}“ steht nicht im Haltestellenregister"))
            if not zp or ANDERE_ZEIT.search(erz) or not LAEUFT.search(erz): continue
            for rx, verkehr in ((TRAM, "Straßenbahn"), (SEIL, "Seilbahn"), (ZUG, "Bahn")):
                m = rx.search(erz)
                if not m: continue
                li = (m.group(2) if verkehr == "Straßenbahn" and m.lastindex and m.group(2) else "") if verkehr != "Bahn" else m[1].replace("Regionalexpress", "RE").replace("Regionalbahn", "RB")
                takt, text = weltdb.betrieb(verkehr, zp, li)
                if takt is None:
                    out.append((i, f"Nahverkehr: {verkehr}{' Linie ' + li if li and verkehr == 'Straßenbahn' else ''} fährt im Text, "
                                   f"um {zp:%H:%M} am {['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag'][zp.weekday()]} aber {text}"))
    return list(dict.fromkeys(out))


OFFEN_SAGT = re.compile(r"(?i)\b(hat|ist|sind|haben)\b(?:\s+[\wäöüßÄÖÜéë'-]+){0,4}?\s+(geöffnet|offen)\b|\b(hat|haben)\s+auf\b|\böffnet\b|\bschließt\s+(?:gerade\s+)?auf\b")
ZU_SAGT = re.compile(r"(?i)\b(hat|ist|sind|haben)\b(?:\s+[\wäöüßÄÖÜéë'-]+){0,4}?\s+(geschlossen|zu)\b|\bRuhetag\b")
ORTSWORT = re.compile(r"\b(Laden|Läden|Café|Boutique|Geschäft|Markt|Bibliothek|Museum|Wirtshaus|Stube|Bäckerei|Praxis|Lokal|Restaurant)\b")
BETRIEB_LAEUFT = re.compile(r"(?i)\b(bedient|kassiert|nimmt\s+\w+\s+Bestellung|verkauft\s+\w+\s+(?:an|einer|einem)|die ersten Kund\w+ kommen herein|steht an der Kasse)\b")


_OE = {}   # einmal gebaut: Namen der Orte mit Öffnungsangabe → Kennung, als ein Ausdruck


def oeffnung(zeilen, ort, zeitpunkt=None):
    """Öffnungszeiten: was der Text über offen oder zu sagt, gegen die Angaben der Bände zur Zeit des Strangs."""
    out = []
    if not hasattr(zeitpunkt, "hour"): return out
    try:
        import weltdb
        db = weltdb.verbindung()
        mit = {i for (i,) in db.execute("select distinct id from oeffnung where id is not null")} | \
              {i for (i,) in db.execute("select id from eigenschaft where schluessel='ruhetag'")} | \
              {i for i, n in db.execute("select id, name from ding where art='betrieb'") if weltdb.betriebsart(n)}
        if not _OE:
            namen = {}
            for a, d in db.execute("select name, id from alias"):
                if d in mit and len(a) >= 5 and not re.fullmatch(r"(fb|st)-[a-z]*-?\d+", a): namen.setdefault(a, d)
            _OE["rx"] = re.compile(r"(?<![\w-])(" + "|".join(re.escape(a) for a in sorted(namen, key=len, reverse=True)) + r")(?![\w])")
            _OE["id"] = namen
    except Exception:
        return out
    ort_status = weltdb.offen(ort, zeitpunkt) if ort else (None, "")
    for i, z in zeilen:
        if not z.strip() or re.match(r"^\*[^*]+\*\s*$", z.strip()): continue
        for satz in SATZ.split(z.lstrip("> ")):
            erz = ohne_rede(satz)
            if ANDERE_ZEIT.search(erz) and not re.search(r"\bjetzt\b", erz): continue
            dinge = list(dict.fromkeys(_OE["id"][m[1]] for m in _OE["rx"].finditer(erz.lower())))
            ziele = [(d, weltdb.offen(d, zeitpunkt), True) for d in dinge] or \
                    ([(ort, ort_status, bool(ORTSWORT.search(erz)))] if ort_status[0] is not None else [])
            for d, (ist, text), genannt in ziele:
                name = weltdb.ding(d)["name"] if str(d).startswith(("LU-", "ST-")) else d
                if ist is False and ((genannt and OFFEN_SAGT.search(erz)) or BETRIEB_LAEUFT.search(erz)):
                    out.append((i, f"Öffnungszeiten: {name} im Text offen, um {zeitpunkt:%H:%M} laut Band zu – {text}"))
                elif ist is True and genannt and ZU_SAGT.search(erz):
                    out.append((i, f"Öffnungszeiten: {name} im Text zu, um {zeitpunkt:%H:%M} laut Band offen – {text}"))
    return list(dict.fromkeys(out))


FARBE = {"weiß": r"weiß|white|creme", "blau": r"blau|blue", "schwarz": r"schwarz|black", "grün": r"grün|green", "rot": r"rot\b|red|bordeaux",
         "grau": r"grau|grey|gray", "silbern": r"silber|silver", "gelb": r"gelb|yellow", "rosa": r"rosa|rosé|rose"}
FAHR_VERB = re.compile(r"(?i)\b(fährt|fahren|steigt|parkt|startet|stellt|lenkt|setzt sich (?:ans|hinters) Steuer|sein\w*|ihr\w*|lädt|tankt)\b")
_FZ = {}


def fahrzeuge(zeilen):
    """Fahrzeuge der acht im Text gegen das Fuhrparkdokument Privatfahrzeuge: Marke oder Modell, das die Figur nicht hat;
    Farbe gegen die Ausführung; Tanken bei einem Elektroauto."""
    out = []
    try:
        import weltdb
        db = weltdb.verbindung()
        if not _FZ:
            for p, f in db.execute("select von, zu from beziehung where art in ('haelt','faehrt_rennwagen')"):
                d = weltdb.ding(f); e = d["eigenschaften"]
                worte = {w for w in re.findall(r"[A-Za-zÄÖÜäöüßŠšë0-9#-]{3,}", e.get("fahrzeugtyp", [""])[0]) if not re.fullmatch(r"\d{1,2}|[a-z].*", w)}
                worte |= {x for x in e.get("privat", []) + e.get("spitzname", [])}
                _FZ.setdefault(p, []).append({"name": d["name"], "worte": worte, "farbe": " ".join(e.get("ausfuehrung", [])),
                                              "elektro": bool(re.search(r"Elektro", " ".join(e.get("art", []))))})
            _FZ["_alle"] = {w: p for p, fz in _FZ.items() if p != "_alle" for f in fz for w in f["worte"]}
            _FZ["_namen"] = {}
            for p in [p for p in _FZ if p.startswith("LU-P")]:
                n = weltdb.ding(p)["name"]; _FZ["_namen"][n] = p; _FZ["_namen"][n.split()[0]] = p
    except Exception:
        return out
    alle = _FZ.get("_alle", {})
    if not alle: return out
    wrx = re.compile(r"(?<![\wÄÖÜäöüß#-])(" + "|".join(re.escape(w) for w in sorted(alle, key=len, reverse=True)) + r")(?![\wÄÖÜäöüß-])")
    prx = re.compile(r"\b(" + "|".join(re.escape(n) for n in sorted(_FZ["_namen"], key=len, reverse=True)) + r")\b")
    for i, z in zeilen:
        if not z.strip() or re.match(r"^\*[^*]+\*\s*$", z.strip()): continue
        for satz in SATZ.split(z.lstrip("> ")):
            erz = ohne_rede(satz)
            woerter = [m[1] for m in wrx.finditer(erz)]
            if not woerter: continue
            leute = list(dict.fromkeys(_FZ["_namen"][m[1]] for m in prx.finditer(erz)))
            if len(leute) != 1 or not FAHR_VERB.search(erz): continue
            p = leute[0]; eigene = _FZ.get(p, []); name = weltdb.ding(p)["name"]
            for w in woerter:
                treffer = [f for f in eigene if w in f["worte"]]
                if not treffer:
                    gehoert = weltdb.ding(alle[w])["name"] if alle.get(w) else "?"
                    out.append((i, f"Fahrzeug: „{w}“ bei {name} – laut Fuhrparkdokument Privatfahrzeuge gehört es {gehoert}; {name} hat {', '.join(f['name'] for f in eigene) or 'kein Fahrzeug'}"))
                    continue
                f = treffer[0]
                for farbe, rx in FARBE.items():
                    if re.search(r"\b" + farbe[:4] + r"\w*\s+(?:\w+\s+)?" + re.escape(w), erz, re.I) and f["farbe"] and not re.search(rx, f["farbe"], re.I):
                        out.append((i, f"Fahrzeug: {farbe} bei {f['name']} – Ausführung laut Fuhrparkdokument: {f['farbe']}"))
                if f["elektro"] and re.search(r"(?i)\btankt\b|Tankstelle|Zapfsäule|Sprit|Benzin|Diesel", erz):
                    out.append((i, f"Fahrzeug: {f['name']} ist ein Elektroauto – im Text getankt"))
    return list(dict.fromkeys(out))


def wissensstand(zeilen, zeitpunkt=None):
    """Wörtliche Rede und Nachrichten gegen den Wissensstand: Spricht eine Figur von etwas, das laut Chronik schon geschehen ist
    (mindestens zwei Kennwörter der Chronikzeile), ohne dabei gewesen zu sein oder davon gehört zu haben, ist das ein Hinweis."""
    out = []
    if not hasattr(zeitpunkt, "hour"): return out
    try:
        import weltdb
        ww = weltdb.wissensworte(); db = weltdb.verbindung()
    except Exception:
        return out
    vorn = {n: i for n, i in BESETZUNG.items() if " " not in n}
    bis = zeitpunkt.strftime("%Y-%m-%d %H:%M")
    zeit = {}
    for i in ww:
        d = db.execute("select wert from eigenschaft where id=? and schluessel='datum'", (i,)).fetchone()
        u = db.execute("select wert from eigenschaft where id=? and schluessel='uhrzeit'", (i,)).fetchone()
        if d and u and re.match(r"\d{1,2}:\d\d", u[0]): zeit[i] = f"{d[0]} {int(u[0].split(':')[0]):02d}:{u[0].split(':')[1]}"
    for idx, rede, sp, an in _reden(zeilen, vorn):
        if not sp: continue
        worte = set(re.findall(r"[a-zäöüß-]{6,}", rede.lower()))
        for g, kw in ww.items():
            if g not in zeit or zeit[g] >= bis: continue
            treffer = worte & kw
            if len(treffer) < 2 or sp in weltdb.wer_weiss(g): continue
            name = weltdb.ding(sp)["name"]; text = weltdb.ding(g)["name"]
            out.append((idx, f"Wissensstand: {name} spricht von „{', '.join(sorted(treffer))}“ – laut Chronik {zeit[g][11:]} am {zeit[g][8:10]}.{zeit[g][5:7]}. "
                             f"({text[:90]}), {name} war nicht dabei und hat es nicht erfahren"))
    return list(dict.fromkeys(out))


HALLE = re.compile(r"\b(?:Halle|Fahrzeughalle|Stellplatz|Stellplätze|steht an seinem Platz|stehen in der Halle)\b")
ANKUNFT = re.compile(r"\b(?:hält|halten|fährt vor|fahren vor|rollt|rollen|trifft ein|treffen ein|eingetroffen|kommt an|kommen an|steht vor|stehen vor|biegt|biegen)\b")


def wehr(zeilen, ort, zeitpunkt=None):
    """Fahrzeuge der Wehr zur Zeit des Strangs (Einsatzchronik): in der Halle genannt, obwohl im Einsatz; an der Einsatzstelle
    ankommend, obwohl nicht alarmiert."""
    import datetime as dt
    if not isinstance(zeitpunkt, dt.datetime): return []
    try:
        import weltdb
        st = weltdb.fahrzeug_status(zeitpunkt); lauf = [e for e in weltdb.einsaetze() if e[2] <= zeitpunkt < e[3]]
    except Exception:
        return []
    zeichen = {}
    for i, (f, typ, status, e) in st.items():
        for tok in {f, typ, typ.split()[0], " ".join(typ.split()[:2])} | ({"Drehleiter"} if typ.startswith("DLK") else set()):
            if len(tok) >= 2: zeichen.setdefault(tok, set()).add(i)
    rx = re.compile(r"(?<![\w/-])(" + "|".join(sorted(map(re.escape, zeichen), key=len, reverse=True)) + r")(?![\w/-])")
    vor_ort = [e for e in lauf if e[5] and ort and e[5].split(",")[0].strip().lower() in ort.lower()]
    out = []
    for i, z in zeilen:
        for s in SATZ.split(z):
            for m in rx.finditer(s):
                ids = zeichen[m[1]]
                if (HALLE.search(s) and re.search(r"\b(?:steht|stehen|parkt|parken|wartet|warten)\b", s)
                        and not re.search(r"\b(?:aus der Halle|rückt|rücken|rollt|rollen|fährt|fahren)\b", s) and all(st[j][2] == "im Einsatz" for j in ids)):
                    out.append((i, f"Wehr: {m[1]} in der Halle genannt, laut Einsatzchronik um {zeitpunkt:%H:%M} im Einsatz ({st[next(iter(ids))][3]})"))
                if vor_ort and ANKUNFT.search(s) and not any(st[j][0] in vor_ort[0][4] for j in ids):
                    out.append((i, f"Wehr: {m[1]} kommt an der Einsatzstelle an, laut Einsatzchronik nicht alarmiert ({vor_ort[0][1]})"))
                break
    return out


TIERFAMILIE = {"Hund": "Hund", "Hündin": "Hund", "Rüde": "Hund", "Welpe": "Hund", "Husky": "Hund", "Malamute": "Hund",
               "Wallach": "Pferd", "Stute": "Pferd", "Hengst": "Pferd", "Pferd": "Pferd", "Pony": "Pferd", "Fohlen": "Pferd", "Kaltblüter": "Pferd",
               "Kater": "Katze", "Katze": "Katze", "Esel": "Esel", "Kuh": "Rind", "Ochse": "Rind", "Ziege": "Ziege", "Schaf": "Schaf"}
WEIBLICH = {"Hündin", "Stute", "Katze", "Kuh", "Ziege", "Henne"}
MAENNLICH = {"Rüde", "Wallach", "Hengst", "Kater", "Ochse", "Hahn"}
FELL = re.compile(r"\b(?:schwarz|weiß|grau|braun|rot|rötlich|golden|blond|beige|gescheckt|gefleckt|getigert|cremefarben|silbern)\w*")


def tiere(zeilen):
    """Tiere mit Namen (Bände, `weltdb.tiere`): Art oder Geschlecht im Text passt zu keinem Tier dieses Namens; Fellfarbe nicht in
    der Beschreibung; „Tristans Hund Bran“, obwohl Tristans Hund anders heißt."""
    try:
        import weltdb
        alle = weltdb.tiere()
    except Exception:
        return []
    if not alle: return []
    namen = {t[0] for t in alle}
    rx_art = re.compile(r"\b(" + "|".join(TIERFAMILIE) + r")\b")
    fam = lambda s: next((TIERFAMILIE[w] for w in TIERFAMILIE if w in s), None)
    out = []
    for i, z in zeilen:
        for s in SATZ.split(z):
            for n in namen:
                if not re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", s): continue
                kand = [t for t in alle if t[0] == n]
                a = rx_art.search(s)
                if a and not any(fam(t[1]) == TIERFAMILIE[a[1]] for t in kand) and re.search(re.escape(a[1]) + r"\W{0,3}(?:\*\*|„)?" + re.escape(n) + r"|" + re.escape(n) + r"\W{0,6}(?:\w+\s+){0,2}" + re.escape(a[1]), s):
                    out.append((i, f"Tier: {n} ist im Text {a[1]}, laut Bänden " + " oder ".join(f"{t[1][:40]} ({t[4]})" for t in kand)))
                if a and not any(fam(t[1]) != TIERFAMILIE[a[1]] for t in kand) and (a[1] in WEIBLICH and all(any(m in t[1] for m in MAENNLICH) for t in kand) or a[1] in MAENNLICH and all(any(w in t[1] for w in WEIBLICH) for t in kand)):
                    out.append((i, f"Tier: {n} ist im Text {a[1]}, laut Bänden {kand[0][1][:40]}"))
                fm = FELL.findall(s)
                beschr = " ".join(t[2] + " " + t[1] for t in kand).lower()
                if fm and FELL.search(beschr) and not any(f[:4].lower() in beschr for f in fm) and re.search(re.escape(n) + r"[^.]{0,40}(?:Fell|Schnauze|Ohren)|(?:Fell|Schnauze)[^.]{0,40}" + re.escape(n), s):
                    out.append((i, f"Tier: Fell von {n} im Text {', '.join(fm)}, laut Bänden „{kand[0][2][:60]}“"))
            for m in re.finditer(r"\b([A-ZÄÖÜ][\wäöüéèëç]+)s\s+(" + "|".join(TIERFAMILIE) + r")(?:\s+(?:\*\*|„)?([A-ZÄÖÜ][a-zäöüß]+))?", s):
                pid = next((x for nn in weltdb.SIEBEN if nn.split()[0] == m[1] for x in weltdb.finde(nn)), None)
                if not pid: continue
                eigene = [t for t in alle if t[3] == pid and fam(t[1]) == TIERFAMILIE[m[2]]]
                if m[3] and eigene and m[3] not in {t[0] for t in eigene}:
                    out.append((i, f"Tier: {m[1]}s {m[2]} heißt laut Bänden {', '.join(t[0] for t in eigene)}, im Text {m[3]}"))
                if not eigene and m[3] is None and not any(t[3] == pid for t in alle):
                    out.append((i, f"Tier: {m[1]}s {m[2]} – {m[1]} hat laut Bänden kein Tier"))
    return out


LANGE_BEKANNT = re.compile(r"\b(?:kennt|kennen|kannte)\b[^.]{0,40}\b(?:seit Jahren|seit Ewigkeiten|seit der Schul\w*|seit Kindertagen|"
                           r"seit der Kindheit|ewig|schon immer|von früher)\b|\b(?:alte[rn]? Freund\w*|Jugendfreund\w*|Schulfreund\w*)\b")
VORSTELLUNG = re.compile(r"„[^“]*\b(?:Ich bin (?:die |der )?[A-ZÄÖÜ]\w+|Ich heiße|Freut mich|Angenehm|Sehr erfreut)\b[^“]*“|\bstellt sich\b[^.]*\bvor\b")


def bekannt(zeilen):
    """Wer kennt wen: „kennt sie seit Jahren“, „alte Freundin“ zwischen zwei Personen, die laut Netz, Familie oder gemeinsamer
    Organisation nichts verbindet; eine Vorstellung („Ich bin …“, „stellt sich vor“) zwischen Personen, die sich laut Datenbank
    kennen."""
    try:
        import weltdb
    except Exception:
        return []
    out = []
    for i, z in zeilen:
        for s in SATZ.split(z):
            lb, vs = LANGE_BEKANNT.search(s), VORSTELLUNG.search(s)
            if not (lb or vs): continue
            pers = []
            for name, pid in weltdb.im_text(s, ["person"]):
                if pid not in pers: pers.append(pid)
            for n_ in re.findall(r"\b[A-ZÄÖÜ][\wäöüéèëç'-]+", s):   # Vornamen der Besetzung
                pid = next((p_ for n, p_ in BESETZUNG.items() if n.split()[0] == n_), None) if isinstance(BESETZUNG, dict) else None
                if pid and pid not in pers: pers.append(pid)
            if len(pers) < 2: continue
            a, b = pers[0], pers[1]
            k = weltdb.kennen(a, b)
            nm = lambda x: (weltdb.verbindung().execute("select name from ding where id=?", (x,)).fetchone() or [x])[0]
            if lb and not k: out.append((i, f"Bekannt: „{lb[0]}“ zwischen {nm(a)} und {nm(b)}, ohne Verbindung in Netz, Verwandtschaft und Organisationen"))
            if vs and k: out.append((i, f"Bekannt: Vorstellung zwischen {nm(a)} und {nm(b)}, die sich laut Datenbank kennen ({k})"))
    return out


GLOCKE = re.compile(r"(?i)glocke|geläut|glockenspiel|\bläuten|\bläutet|nikolausruf|angelus")
SCHLAEGE = {"eins": 1, "ein": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10,
            "elf": 11, "zwölf": 12}


def glocken(zeilen, ort, zeitpunkt=None):
    """Glocken im Text gegen die Läuteordnung der Kathedrale (`weltdb.gelaeut`): Glocken läuten oder schlagen, obwohl in den
    15 Minuten um die Zeit des Strangs nichts läutet; „schlägt zwölf“ zur falschen Stunde. Nur Glocken der Stadt (Kathedrale
    genannt oder keine andere Kirche); ohne wörtliche Rede und andere Zeiten."""
    import datetime as dt
    if not isinstance(zeitpunkt, dt.datetime): return []
    try:
        import weltdb
        nah = weltdb.gelaeut(zeitpunkt, 15)
    except Exception:
        return []
    out = []
    for i, z in zeilen:
        for s in SATZ.split(ohne_rede(z)):
            if not GLOCKE.search(s) or re.search(r"\b(?:Kloster|Blockkirche|Feldkirche|weiße[n]? Kirche|Rathaus|Uhrenturm|Kapelle|Schlitten|Tür|Laden|Fahrrad|"
                                                  r"morgen|gestern|früher|wird|würde|erinnert|denkt|Melder|Telefon|Handy)\b", s): continue
            m = re.search(r"\bschläg\w*\s+(?:die\s+)?(eins|ein|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|\d{1,2})\b", s)
            if m:
                n_ = int(m[1]) if m[1].isdigit() else SCHLAEGE[m[1]]
                if not any(t.minute == 0 and (t.hour % 12 or 12) == n_ % 12 or (n_ == 12 and t.hour % 12 == 0) for t, _ in weltdb.gelaeut(zeitpunkt, 40)):
                    out.append((i, f"Glocken: schlägt {m[1]} im Text, um {zeitpunkt:%H:%M} schlägt die Nikolausglocke {', '.join(w for _, w in nah if 'Stundenschlag' in w) or 'nicht'}"))
                continue
            if re.search(r"\b(?:läuten|läutet|Geläut|klingen|schlagen|schlägt|spielt)\b", s) and not nah:
                out.append((i, f"Glocken: läuten im Text, laut Läuteordnung der Kathedrale um {zeitpunkt:%H:%M} (±15 min) nichts"))
    return out


LUFTIG = re.compile(r"\b(?:T-Shirt|Shirt|Shorts|kurze[nr]? Hose|Sandalen|Flip-Flops|Tanktop|Top\b|Crop-\w*|Trägerkleid|Sommerkleid|barfuß|ärmellos|Badeanzug|Bikini)")
WARM = re.compile(r"\b(?:Daunenjacke|Wintermantel|Wintermütze|Handschuhe|Fäustlinge|Thermo\w*|Pudelmütze|Schneehose|Skijacke)")
DRAUSSEN = re.compile(r"\b(?:draußen|im Schnee|auf der Straße|über den Platz|auf dem Platz|vor die Tür|vor der Tür|hinaus|im Freien|unter freiem|"
                      r"auf dem Hof|im Hof|am Ufer|auf dem Weg|in der Kälte|im Regen)\b")
DRIN = re.compile(r"\b(?:drinnen|Küche\w*|\w*zimmer\w*|\w*[Ss]tube|Laden|Café|Bett\w*|Bad\b|Halle|Wohnung|Flur|Diele|Kabine|Umkleide|Sauna|"
                  r"Schwimmbad|Sofa|Couch|Tresen|Theke|Esstisch|Schreibtisch|Gaube)")


def kleidung_wetter(zeilen, ort, zeitpunkt=None):
    """Kleidung draußen gegen das Wetter zur Uhrzeit (Wetterchronik): Luftiges (T-Shirt, Shorts, Sandalen …) unter 8 °C,
    Winterkleidung (Daunenjacke, Handschuhe …) über 20 °C. Nur Sätze, die draußen spielen, nicht drinnen; ohne wörtliche Rede."""
    import datetime as dt
    if not isinstance(zeitpunkt, dt.datetime): return []
    try:
        import weltdb
        w = weltdb.wetter_am(zeitpunkt.date().isoformat(), zeitpunkt.strftime("%H:%M"), (ort or "").split(",")[0] or None)
    except Exception:
        return []
    if not w or w.get("temp") is None: return []
    temp = w["temp"]; out = []
    aussen_ort = False
    try:
        tr = weltdb.im_text(ort or "", ("platz", "gewässer"))   # Plätze und Ufer; eine Adresse ist meist ein Haus
        aussen_ort = bool(tr) and not re.search(r"\d", ort or "")
    except Exception:
        pass
    for i, z in zeilen:
        for s in SATZ.split(ohne_rede(z)):
            if DRIN.search(s) or not (DRAUSSEN.search(s) or aussen_ort): continue
            if re.search(r"\b(?:morgen|gestern|im Sommer|früher|wird|würde|denkt|erinnert)\b", s): continue
            m = LUFTIG.search(s)
            if m and temp < 8: out.append((i, f"Kleidung und Wetter: {m[0]} draußen bei {temp:.0f} °C ({w.get('wort', '')})"))
            m = WARM.search(s)
            if m and temp > 20: out.append((i, f"Kleidung und Wetter: {m[0]} draußen bei {temp:.0f} °C"))
    return out


NACHRICHT_KOPF = re.compile(r"^>\s*\*\*([^*]+)\*\*\s*·\s*(\d{1,2}):(\d{2})")


def nachrichten(zeilen, zeitpunkt=None):
    """Nachrichten im Text („> **Esme** · 9:52“): Reihenfolge der Uhrzeiten im Strang; Eintrag im Nachrichtenprotokoll
    (Absender, Datum, Uhrzeit), sobald das Protokoll für den Tag Einträge hat; Absender laut Erzählstand gerade im Einsatz."""
    import datetime as dt
    if not isinstance(zeitpunkt, dt.datetime): return []
    try:
        import weltdb
        db = weltdb.verbindung()
    except Exception:
        return []
    out = []; vorher = None
    tag = zeitpunkt.date().isoformat()
    prot = [(u, (db.execute("select d.name from beziehung b join ding d on d.id=b.von where b.zu=? and b.art='sendet'", (i,)).fetchone() or [""])[0])
            for i, u in db.execute("""select d.id, u.wert from ding d join eigenschaft e on e.id=d.id and e.schluessel='datum'
                                      join eigenschaft u on u.id=d.id and u.schluessel='uhrzeit' where d.art='nachricht' and e.wert=?""", (tag,))]
    for i, z in zeilen:
        m = NACHRICHT_KOPF.match(z.strip())
        if not m: continue
        wer, h, mi = m[1].strip(), int(m[2]), int(m[3])
        t = dt.datetime.combine(zeitpunkt.date(), dt.time(h % 24, mi))
        if t < zeitpunkt - dt.timedelta(hours=6): t += dt.timedelta(days=1)   # nach Mitternacht
        if vorher and t < vorher:
            out.append((i, f"Nachricht: {wer} · {h}:{mi:02d} steht nach einer Nachricht von {vorher:%H:%M} (Reihenfolge)"))
        vorher = t
        if prot and not any(u in (f"{h}:{mi:02d}", f"{h:02d}:{mi:02d}") and n.split()[0] == wer.split()[0] for u, n in prot):
            out.append((i, f"Nachricht: {wer} · {h}:{mi:02d} fehlt im Nachrichtenprotokoll"))
        pid = next((x for n in weltdb.SIEBEN if n.split()[0] == wer.split()[0] for x in weltdb.finde(n)), None)
        if pid:
            ts = t.strftime("%Y-%m-%d %H:%M")
            for e in weltdb.einsaetze():
                if not (e[2] <= t <= e[3]) or not e[5]: continue
                k = e[5].split(",")[0].strip().lower()
                if db.execute("select 1 from aufenthalt where person=? and von<=? and bis>=? and lower(ort) like ?", (pid, ts, ts, f"%{k}%")).fetchone():
                    out.append((i, f"Nachricht: {wer} schreibt um {h}:{mi:02d}, laut Erzählstand an der Einsatzstelle ({e[1]})"))
    return out


def zustand(zeilen, zeitpunkt=None):
    """Ein Gegenstand, den eine der acht laut Erzählung liegen gelassen oder verloren hat, ist im Text wieder bei ihr, ohne
    dass er zurückgekommen ist (Hinweis)."""
    import datetime as dt
    if not isinstance(zeitpunkt, dt.datetime): return []
    try:
        import weltdb
    except Exception:
        return []
    out = []; offen = {}
    for i, z in zeilen:
        for s in SATZ.split(ohne_rede(z)):
            for n in weltdb.SIEBEN:
                if not re.search(r"\b" + re.escape(n.split()[0]) + r"\b", s): continue
                if n not in offen:
                    pid = (weltdb.finde(n) or [None])[0]
                    offen[n] = [x for x in weltdb.zustaende(pid, zeitpunkt.strftime("%Y-%m-%d %H:%M")) if x[1] == "liegen gelassen" and not x[5]] if pid else []
                for x in offen[n]:
                    if re.search(r"\b" + re.escape(x[2]) + r"\b", s) and not re.search(weltdb.ZUSTAND[1][2], s) and not re.search(weltdb.ZUSTAND[1][1], s):
                        out.append((i, f"Zustand: {n} hat die {x[2]} laut Erzählung liegen gelassen ({x[4]}: {x[3][:60]}), im Text wieder dabei"))
    return out


def preise(zeilen, ort):
    """Euro-Beträge im Text gegen die Preise der Bände: gleiches Hauptwort (Glühwein, Führung, Eintritt …) und, wo die Bände
    einen Ort nennen, derselbe Ort (im Satz oder Ort des Strangs); der Betrag steht dort nicht."""
    try:
        import weltdb
        alle = weltdb.preise()
    except Exception:
        return []
    arten = ("bauwerk", "betrieb", "fest", "veranstaltung", "raum", "platz", "organisation", "verein")
    o_ids = {i for _, i in weltdb.im_text(ort or "", arten)}
    out = []
    for i, z in zeilen:
        for s in SATZ.split(z):
            m = weltdb.BETRAG.search(s)
            if not m: continue
            betrag = weltdb._betrag(m[1])
            w = {x for x in re.findall(r"\b[A-ZÄÖÜ][a-zäöüß]{4,}", s)} - weltdb.PREIS_STOPP
            d = {i_ for _, i_ in weltdb.im_text(s, arten)} | o_ids
            d |= {z_ for i_ in list(d) for (z_,) in weltdb.verbindung().execute("select zu from beziehung where von=? and art='liegt_in'", (i_,))}
            kand = [p for p in alle if w & p[3] and (not p[4] or p[4] & d)
                    and any(0.2 * betrag <= x <= 5 * betrag for x in p[2])]   # gleiche Größenordnung (kein Jahresumsatz für einen Becher)
            if not kand: continue
            if any(betrag in p[2] or (len(p[2]) >= 2 and min(p[2]) <= betrag <= max(p[2]) and re.search(r"\bbis\b|–", p[1])) for p in kand): continue
            p = max(kand, key=lambda p: (len(w & p[3]), len(p[4] & d)))
            out.append((i, f"Preis: {m[0].strip()} im Text, laut {p[0]}: „{p[1][:110]}“"))
    return out


SONNE_DA = re.compile(r"\b(?:Sonne (?:scheint|steht|blendet|wärmt|brennt|fällt|liegt)|Sonnenlicht|Sonnenstrahl\w*|Sonnenschein|in der Sonne|"
                      r"im Sonnenlicht|die Sonne auf)\b")
DUNKEL = re.compile(r"\b(?:stockdunkel|stockfinster|es ist (?:noch |schon )?(?:dunkel|finster)|draußen (?:ist es )?(?:noch |schon )?dunkel|"
                    r"wird (?:es )?dunkel|im Dunkeln|Dunkelheit|Nacht über)\b")   # Umgebung, nicht ein Gegenstand („Leuchte noch dunkel“)
DAEMMER = re.compile(r"\b(?:Dämmerung|dämmert|Zwielicht|Abendrot|Morgenrot|blaue Stunde|Abenddämmerung|Morgendämmerung)\b")
DRINNEN = re.compile(r"\b(?:Keller|Schlafzimmer|Vorhang|Vorhänge|Rollladen|Kammer|Stollen|Tunnel|Schrank|Kino|Saal|Flur|Treppenhaus|Halle|"
                     r"Rauch|Qualm|Nebel|Schneesturm|Lampe|Licht aus|ohne Licht|Augen)\b")


def licht(zeilen, ort, zeitpunkt=None):
    """Licht im Text gegen den Sonnenstand zur Zeit des Strangs (sonne.py; am nächsten Ort mit Horizont auch die Grate):
    Sonne scheint, obwohl Nacht oder die Sonne hinter den Graten ist; es ist dunkel am hellen Tag (nicht drinnen, nicht im
    Rauch); Dämmerung weit weg von der Dämmerung. Wörtliche Rede ausgenommen."""
    import datetime as dt
    if not isinstance(zeitpunkt, dt.datetime): return []
    try:
        import sonne, weltdb, math
    except Exception:
        return []
    tg = sonne.tagesgang(zeitpunkt.date())["_min"]; m = zeitpunkt.hour * 60 + zeitpunkt.minute
    nacht = m < tg["daemmerung_von"] - 20 or m > tg["daemmerung_bis"] + 20
    tag = tg["aufgang_von"] + 30 < m < tg["aufgang_bis"] - 30
    nah = min(abs(m - tg["daemmerung_von"]), abs(m - tg["aufgang_von"]), abs(m - tg["aufgang_bis"]), abs(m - tg["daemmerung_bis"]))
    grat = None
    p = weltdb.lage(ort.split(",")[0]) if ort else None
    if p:
        o_, d_ = min(((o, math.dist(p, xy)) for o, xy in sonne.ORTE.items()), key=lambda x: x[1])
        if d_ < 1500:
            a_, b_ = sonne.zeiten(o_, zeitpunkt.date())
            hm = lambda s: int(s.split(":")[0]) * 60 + int(s.split(":")[1])
            grat = (o_, None, None) if not a_ else (o_, hm(a_), hm(b_))
    out = []
    for i, z in zeilen:
        for s in SATZ.split(ohne_rede(z)):
            if re.search(r"\b(?:morgen|gestern|später|früher|wird|würde|im Sommer|erinnert|denkt)\b", s): continue
            if SONNE_DA.search(s):
                if nacht or m < tg["aufgang_von"] - 10 or m > tg["aufgang_bis"] + 10:
                    out.append((i, f"Licht: Sonne im Text, um {zeitpunkt:%H:%M} ist die Sonne nicht über dem Horizont (Aufgang {sonne.tagesgang(zeitpunkt.date())['aufgang']}, Untergang {sonne.tagesgang(zeitpunkt.date())['untergang']})"))
                elif grat and (grat[1] is None or not (grat[1] - 15 <= m <= grat[2] + 15)):
                    out.append((i, f"Licht: Sonne im Text, am {grat[0]} ist die Sonne um {zeitpunkt:%H:%M} hinter den Graten "
                                   + (f"(über den Graten {grat[1] // 60}:{grat[1] % 60:02d}–{grat[2] // 60}:{grat[2] % 60:02d})" if grat[1] is not None else "(an diesem Tag keine Sonne)")))
            if DUNKEL.search(s) and tag and not DRINNEN.search(s):
                out.append((i, f"Licht: dunkel im Text, um {zeitpunkt:%H:%M} ist heller Tag (Aufgang {sonne.tagesgang(zeitpunkt.date())['aufgang']}, Untergang {sonne.tagesgang(zeitpunkt.date())['untergang']})"))
            if DAEMMER.search(s) and nah > 45:
                out.append((i, f"Licht: Dämmerung im Text, um {zeitpunkt:%H:%M} ist keine Dämmerung (Morgen {sonne.tagesgang(zeitpunkt.date())['daemmerung']}–{sonne.tagesgang(zeitpunkt.date())['aufgang']}, Abend {sonne.tagesgang(zeitpunkt.date())['untergang']}–{sonne.tagesgang(zeitpunkt.date())['daemmerung_ende']})"))
    return out


AUSGERUHT = re.compile(r"\b(?:ausgeschlafen|ausgeruht|erholt|frisch wie)\b")


def schlaf(zeilen, zeitpunkt=None):
    """Eine der acht heißt ausgeschlafen oder ausgeruht, obwohl sie laut Erzählung in der Nacht davor geweckt wurde
    (wach zwischen 23 und 6 Uhr, etwa durch den Melder)."""
    import datetime as dt
    if not isinstance(zeitpunkt, dt.datetime): return []
    try:
        import weltdb
    except Exception:
        return []
    out = []
    for i, z in zeilen:
        for s in SATZ.split(ohne_rede(z)):
            if not AUSGERUHT.search(s) or re.search(r"\b(?:nicht|kein|wenig)\b", s): continue
            for n in weltdb.SIEBEN:
                if not re.search(r"\b" + re.escape(n.split()[0]) + r"\b", s): continue
                pid = (weltdb.finde(n) or [None])[0]
                if not pid: continue
                nacht = [w for w in weltdb.schlaf_essen(pid, zeitpunkt.strftime("%Y-%m-%d %H:%M"))["wach"]
                         if (zeitpunkt - dt.datetime.fromisoformat(w[0])) < dt.timedelta(hours=20) and (int(w[0][11:13]) >= 23 or int(w[0][11:13]) < 6)]
                if nacht:
                    out.append((i, f"Schlaf: {n} heißt ausgeruht, laut Erzählung in der Nacht geweckt ({nacht[-1][0][11:]}, {nacht[-1][2]})"))
    return out


# Dinge der Figuren: Wort im Text → Gegenstände im Vollprofil, die dazu zählen
DING_ART = {
    r"Brille": r"^Brillen?$|runde Brille|Ray-Ban",
    r"(?:Smartwatch|Armbanduhr|Sportuhr|Uhr)": r"Smartwatch|Sportuhr|Armbanduhr|^Uhr",
    r"Kamera": r"Kamera",
    r"(?:E-)?Gitarre": r"Gitarre",
    r"(?:E-)?Bass": r"Bass",
    r"Schlagzeug": r"Schlagzeug",
    r"(?:Handy|Smartphone|Telefon)": r"Handy|Smartphone",
    r"(?:Handtasche|Tasche|Schultertasche|Kettentasche)": r"Tasche|Handtasche",
}
MARKEN = ["Apple", "iPhone", "Samsung", "Galaxy", "Pixel", "Xiaomi", "Huawei", "Nokia", "Canon", "Nikon", "Fujifilm", "Leica", "Sony",
          "Olympus", "Panasonic", "Fender", "Gibson", "Ibanez", "Jackson", "Gretsch", "PRS", "ESP", "Schecter", "Yamaha", "Tama", "Pearl",
          "Sonor", "Rolex", "Omega", "Casio", "Seiko", "Garmin", "Polar", "Suunto", "Ray-Ban", "Oakley", "POC", "Scicon", "Michael Kors",
          "Gucci", "Prada", "Louis Vuitton", "Saint Laurent", "Chanel", "Fossil", "Swatch", "Tissot"]
KONTAKTLINSE = re.compile(r"\bKontaktlinsen?\b")


def dinge(zeilen):
    """Dinge der Figuren (Vollprofil, Kapitel XII): „Simons Kamera“, „ihre Gitarre“ mit einer Marke, die die Figur für diesen
    Gegenstand nicht hat (Canon statt Sony); eine Brille bei einer der acht, die laut Profil keine hat; Kontaktlinsen bei einer,
    die Brille trägt. Nur Sätze, die genau eine der acht beim Vornamen nennen; wörtliche Rede ausgenommen."""
    try:
        import weltdb
        alle = weltdb.ausstattung()
        vor = {n.split()[0]: weltdb.finde(n)[0] for n in weltdb.SIEBEN}
    except Exception:
        return []
    if not alle: return []
    marke_rx = re.compile(r"(?<![\w-])(" + "|".join(re.escape(m) for m in sorted(MARKEN, key=len, reverse=True)) + r")(?![\w])")
    out = []
    for i, z in zeilen:
        for s in SATZ.split(ohne_rede(z)):
            wer = [v for v in vor if re.search(r"\b" + v + r"s?\b", s)]
            if len(wer) != 1: continue
            pid = vor[wer[0]]; eigene = [a for a in alle if a[0] == pid]
            besitz = r"(?:\b" + wer[0] + r"s|\b(?:sein|ihr)(?:e|en|em|er)?)\s+(?:[a-zäöüß]+(?:e|en|er|es|em)\s+)?"
            for wort, ding_rx in DING_ART.items():
                m = re.search(besitz + r"(?:[A-ZÄÖÜ][\w-]*\s+|[A-ZÄÖÜ][\w]*-)?(" + wort + r")\b", s)
                if not m: continue
                passend = [a for a in eigene if re.search(ding_rx, a[1] + " · " + a[2])]
                fremd = [mk for mk in marke_rx.findall(s) if not any(mk.lower() in (a[1] + " " + a[2]).lower() for a in passend)]
                if fremd and passend:
                    out.append((i, f"Ding: {wer[0]}s {m[1]} ist laut Vollprofil {'; '.join(a[2][:50] for a in passend)}, im Text {', '.join(fremd)} ({_kurz(s, 80)})"))
                if wort == "Brille" and not passend and "Sonnenbrille" not in s and "Sportbrille" not in s:
                    out.append((i, f"Ding: {wer[0]} trägt laut Vollprofil keine Brille ({_kurz(s, 80)})"))
            if KONTAKTLINSE.search(s) and any(re.search(DING_ART["Brille"], a[1] + " · " + a[2]) for a in eigene):
                out.append((i, f"Ding: {wer[0]} trägt laut Vollprofil Brille, im Text Kontaktlinsen ({_kurz(s, 80)})"))
    return out


GAG_ABSTAND = 12   # Stunden: kommt derselbe laufende Spaß in kürzerem Abstand wieder, gibt es einen Hinweis


def gags(zeilen, ort, zeitpunkt=None):
    """Laufende Späße (Privates Netz, Abschnitt 8; `weltdb.gag_im_text`): derselbe Spaß kam schon weniger als zwölf Stunden vorher
    in einem anderen Strang. Kein Hinweis, wenn der frühere Strang am selben Ort bis höchstens 30 Minuten vorher lief (dieselbe Szene)."""
    if not zeitpunkt or not hasattr(zeitpunkt, "hour"): return []
    try:
        import weltdb
        db = weltdb.verbindung()
    except Exception:
        return []
    import datetime as _dt
    text = "\n".join(z for _, z in zeilen)
    hier = weltdb.gag_im_text(text)
    if not hier: return []
    jetzt = zeitpunkt.strftime("%Y-%m-%d %H:%M")
    r0 = db.execute("select ort_id from strang where beginn=? and ort=?", (jetzt, ort or "")).fetchone()
    ort_id = r0[0] if r0 and r0[0] else (weltdb.finde(re.split(r",", ort or "")[0].strip()) or [None])[0]
    frueher = weltdb.gag_vorkommen(bis=jetzt)
    erste = next((i for i, z in zeilen if z.strip()), 0); out = []
    for titel, w in hier:
        for t2, beginn, kap, nr, w2 in reversed(frueher):
            if t2 != titel or not beginn: continue
            r = db.execute("select ort_id, ende from strang where kapitel=? and nr=?", (kap, nr)).fetchone()
            ende = _dt.datetime.fromisoformat(r[1]) if r and r[1] else _dt.datetime.fromisoformat(beginn)
            if r and r[0] and ort_id and r[0] == ort_id and (zeitpunkt - ende) <= _dt.timedelta(minutes=30): break
            if zeitpunkt - _dt.datetime.fromisoformat(beginn) < _dt.timedelta(hours=GAG_ABSTAND):
                out.append((erste, f"Laufender Spaß „{titel}“ („{w}“) kam schon {beginn[8:10]}.{beginn[5:7]}. {beginn[11:]} ({kap}, Strang {nr}), weniger als {GAG_ABSTAND} Stunden vorher"))
            break
    return out


RAUMART = ["Balkon", "Dachterrasse", "Terrasse", "Loggia", "Wintergarten", "Garten", "Keller", "Kellerraum", "Dachboden", "Garage",
           "Carport", "Sauna", "Pool", "Whirlpool", "Gästezimmer", "Arbeitszimmer", "Esszimmer", "Waschküche", "Speisekammer",
           "Ankleide", "Kinderzimmer", "Hobbyraum", "Proberaum", "Werkstatt"]
_RAUM_RX = re.compile(r"\b(?:auf den|auf dem|auf die|auf der|im|in den|in die|in der|ins|aus dem|aus der|vom|von der|zum|zur|"
                      r"durch den|durch die|durch das)\s+(?:[a-zäöüß]+(?:e|en|er|es|em)\s+)?(" + "|".join(sorted(RAUMART, key=len, reverse=True)) + r")\b")
ZUHAUSE = re.compile(r"\b(?:zu Hause|zuhause|daheim|nach Hause|in (?:ihrer|seiner) Wohnung|in (?:ihrem|seinem) Haus)\b")


def _haus_band(ort):
    """Haus- oder Wohnungsbuch zum Ort; beim Titel zählt nur der Teil vor dem Komma („Zunftgasse 14, Dachgeschoss“)."""
    band = hausbuch(ort or "")[0]
    if band or not ort: return band
    for datei in sorted(glob.glob(os.path.join(B, "Hausbuch_*.md")) + sorted(glob.glob(os.path.join(B, "Wohnungsbuch_*.md")))):
        titel = re.sub(r"^#\s*(Hausbuch|Wohnungsbuch)\s*", "", next((z for z in lies(datei).split("\n") if z.startswith("# ")), "")).split(",")[0].strip()
        tok = re.findall(r"[\wäöüß]+", titel)
        if tok and all(w.lower() in ort.lower() for w in tok): return os.path.basename(datei)[:-3]
    return None


def _hat_raum(band, wort):
    """Nennt das Haus- oder Wohnungsbuch den Raum (nicht nur verneint: „kein Balkon“, „ohne Garten“)?"""
    t = lies(os.path.join(B, band + ".md"))
    treffer = [m.start() for m in re.finditer(wort.lower(), t.lower())]   # auch in Zusammensetzungen: Gewölbekeller, Kellerabteil
    return any(not re.search(r"\b(?:kein\w*|ohne|nicht|weder|noch nie)\b[^.]{0,25}$", t[max(0, p - 30):p].lower()) for p in treffer)


def raeume(zeilen, ort):
    """Räume und Häuser: eine Figur ist in einem Raum (Balkon, Keller, Garage, Gästezimmer …), den das Haus laut Haus- oder
    Wohnungsbuch nicht hat. Haus: der Ort des Strangs, sonst bei „zu Hause“, „daheim“ die Wohnung der einen genannten Figur."""
    hb_ort = _haus_band(ort)
    heim = {}
    try:
        import weltdb
        db = weltdb.verbindung()
        for n in weltdb.SIEBEN:
            pid = weltdb.finde(n)[:1]
            r = db.execute("select d.name from beziehung b join ding d on d.id=b.zu where b.von=? and b.art='wohnt_in'", (pid[0],)).fetchone() if pid else None
            if r: heim[n.split()[0]] = _haus_band(r[0])
    except Exception:
        pass
    out = []
    for i, z in zeilen:
        for s in SATZ.split(ohne_rede(z)):
            m = _RAUM_RX.search(s)
            if not m: continue
            band = hb_ort
            if ZUHAUSE.search(s):
                wer = [v for v in heim if re.search(r"\b" + v + r"\b", s)]
                if len(wer) == 1 and heim[wer[0]]: band = heim[wer[0]]
            if band and not _hat_raum(band, m[1]):
                out.append((i, f"Raum: „{m[1]}“ – das Haus hat laut [[{band}]] keinen ({_kurz(s, 90)})"))
    return out


def strang(zeilen, ort, tag=None):
    """zeilen: [(index, text)] eines Strangs ohne Überschrift und Ereigniszeile; tag: Datum oder Zeitpunkt des Strangbeginns.
    Rückgabe [(index, hinweis)]."""
    text = "\n".join(z for _, z in zeilen)
    import datetime as _dt
    ZEIT_DES_STRANGS[0] = tag if isinstance(tag, (_dt.datetime, _dt.date)) else None
    kanon = quellen(text, ort); ix = index(kanon)
    strangpers = sorted({w for w in TOK.findall(text) if w in {n.split()[0] for n in BESETZUNG}})
    out = []
    for i, z in zeilen:
        if not z.strip() or z.startswith(">") or re.match(r"^\*[^*]+\*\s*$", z.strip()): continue
        for s in SATZ.split(z):
            pers = [w for w in TOK.findall(z) if w in personennamen()] + strangpers
            for h in vergleiche(s, kanon, ix, pers) + alter_pruefen(s): out.append((i, h))
    # Jede Prüfung für sich: Fehlt in der Lundharde der Band, den eine braucht, bleibt nur diese eine stumm
    for f, arg in ((dialog, (zeilen,)),
                   (feuerwehr, (zeilen,)),
                   (wege, (zeilen, ort,)),
                   (kleidung, (zeilen,)),
                   (wetter, (zeilen, ort, tag,)),
                   (motorsport, (zeilen, tag,)),
                   (alltag, (zeilen,)),
                   (bauform, (zeilen, ort,)),
                   (zahlen, (zeilen,)),
                   (nahverkehr, (zeilen, tag,)),
                   (oeffnung, (zeilen, ort, tag,)),
                   (fahrzeuge, (zeilen,)),
                   (wissensstand, (zeilen, tag,)),
                   (wehr, (zeilen, ort, tag,)),
                   (schlaf, (zeilen, tag,)),
                   (licht, (zeilen, ort, tag,)),
                   (preise, (zeilen, ort,)),
                   (zustand, (zeilen, tag,)),
                   (nachrichten, (zeilen, tag,)),
                   (kleidung_wetter, (zeilen, ort, tag,)),
                   (glocken, (zeilen, ort, tag,)),
                   (bekannt, (zeilen,)),
                   (tiere, (zeilen,)),
                   (raeume, (zeilen, ort,)),
                   (dinge, (zeilen,)),
                   (gags, (zeilen, ort, tag,))):
        try: out += f(*arg)
        except (KeyError, IndexError, FileNotFoundError): pass
    erste = next((i for i, z in zeilen if z.strip()), 0)
    out += [(erste, h) for h in einrichtung(text, ort)]
    gesehen = set(); res = []
    for i, h in out:
        if (i, h) not in gesehen: gesehen.add((i, h)); res.append((i, h))
    # Was das Ausnahmenregister deckt, bleibt sichtbar, ist aber gekennzeichnet
    try:
        import weltdb
        res = [(i, h + (f" · gedeckt: Ausnahmenregister {g[0][1]}, „{g[0][2][:70]}“" if g else "")) for i, h in res for g in [weltdb.gedeckt(h)]]
    except Exception:
        pass
    return res


if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit()
    roh = open(sys.argv[1], encoding="utf-8").read(); BESETZUNG.update(besetzung(roh)); roh = roh.split("\n")
    STR = re.compile(r"^\*([^*]+?) · (?:[^*]*· )?(\d{1,2}):(\d{2}) Uhr\*\s*$")
    import datetime as dt
    fm = re.search(r"^beginn:\s*(\d{4}-\d\d-\d\d)", "\n".join(roh), re.M)
    tag0 = dt.date.fromisoformat(fm[1]) if fm else None
    ort, akt, alle, zp = None, [], [], None
    def fertig():
        if akt: alle.extend(strang(akt, ort, zp))
    for n, z in enumerate(roh, 1):
        m = STR.match(z.strip())
        if z.strip() == "---": fertig(); akt = []; ort = None; continue
        if m:
            ort = m[1]; dm = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", z)
            t = dt.date(int(dm[3]), int(dm[2]), int(dm[1])) if dm else tag0
            zp = dt.datetime.combine(t, dt.time(int(m[2]), int(m[3]))) if t else None
            continue
        if z.startswith("*Öffentlich:"): continue
        akt.append((n, z))
    fertig()
    for n, h in alle: print(f"H · Zeile {n}: {h}")
    print(f"\n{len(alle)} Hinweise.")
