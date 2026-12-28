#!/usr/bin/env python3
"""Namen der Welt: Vorrat, Vergabe und Zähler aus der Weltdatenbank.

Der Vorrat aller Vor- und Nachnamen liegt in `namen_vorrat.json` (Simon, 23.12.2026: „Datenbank führt alles“).
Das Namensregister (`Bände/Namensregister_neutral.md`) wird daraus erzeugt, mit den Zählern aus den Personen
der Weltdatenbank: **(n)** lebende Träger, **(h n)** Personen der Geschichte, beides **(n · h m)**.
Niemand pflegt die Zähler mehr von Hand; neue Namen kommen in den Vorrat, nicht ins Register.

Aufruf (im Ordner Werkzeuge):
  python3 namen.py schreiben            Register aus Vorrat und Datenbank neu schreiben (läuft in alle_notizen.sh)
  python3 namen.py migrieren            einmalig: Vorrat aus dem bisherigen Register erzeugen
  python3 namen.py name "<Name>"        Rolle, Herkunft, Jahrgang, Zähler und Träger eines Namens
  python3 namen.py vorschlagen --geschlecht w|m [--jahr 1998] [--regional|--ueberregional] [--herkunft Schottisch]
                               [--ort "<Ort>"] [--organisation "<Org>"] [--nachname] [--historisch] [-n 20]
  python3 namen.py pruefen "<Vorname Nachname>" [--jahr 1998] [--ort …] [--organisation …] [--historisch]
  python3 namen.py neu "<Name>" --rolle vorname_w|vorname_m|vorname_u|nachname|… --gruppe "<Gruppe>" [--jahrgang "nach 2000"]
                                        Namen in den Vorrat aufnehmen (nach Simons OK)
  python3 namen.py befunde               Namen der Personen ohne Eintrag im Vorrat, Obergrenze, Nähe, gleiche Nachnamen
"""
import json, os, re, sys, collections, datetime as dt
re._MAXCACHE = 100_000   # viele dynamische Suchmuster: nicht ständig neu übersetzen (Tempo, Ergebnis gleich; 25.12.2026)

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
B = os.path.join(WELT, "Bände")
REGISTER = os.path.join(B, "Namensregister_neutral.md")
VORRAT = os.path.join(HIER, "namen_vorrat.json")

ZAEHLER = re.compile(r"\s*\*\*\((?:\d+(?: · h\d+)?|h\d+)\)\*\*")

# Rolle je Abschnitt des Registers
ABSCHNITT_ROLLE = {"1": "vorname_w", "2": "vorname_m", "3": "vorname_u", "4": "nachname", "5": "doppelvorname",
                   "6": "doppelnachname", "7": "historisch", "8": "scherz"}
# Herkünfte des Tals (Grundsatz 1; Simon, 23.12.2026). Kanadisch nur mit den Rückkehrern aus Übersee (ab den 1870ern).
REGIONAL = ("schottisch", "keltisch", "irisch", "walisisch", "französisch", "kanadisch", "normann", "kelten")
KANADISCH_AB = 1870


# ------------------------------------------------------------------ Vorrat

def _ist_liste(rest):
    """Ist der Zeilenrest eine Namensliste (Komma-getrennt, kurze Namen) und keine Prosa?"""
    teile = [t.strip() for t in rest.split(",") if t.strip()]
    if not teile: return False
    gut = 0
    for t in teile:
        t0 = ZAEHLER.sub("", t).strip()
        w = t0.split()
        if 1 <= len(w) <= 4 and len(t0) <= 40 and (t0[0].isupper() or w[0] in ("von", "van", "de", "der", "zur", "zum", "vom", "ten", "ter", "le", "la", "fitz", "ap")) \
                and not re.search(r"[;()]|\b(und|oder|ab|bis|für|nach|aus|mit|etwa|im|in|zu)\b", t0):
            gut += 1
    return gut >= max(2, int(0.85 * len(teile))) or (len(teile) <= 2 and gut == len(teile) and len(rest) < 80)


def _zerlege_zeile(z):
    """Zeile → (Präfix, [Namen]) oder None. Präfix wie „*vor 1955:* “, „**Spanisch und portugiesisch:** “."""
    if not z.strip() or z.startswith(("#", "|", ">", "---")): return None
    m = re.match(r"^((?:\*\*[^*]+\*\*|\*[^*]+\*):?\s*)(.*)$", z)
    pre, rest = (m[1], m[2]) if m else ("", z)
    if pre and not re.search(r":\*{1,2}\s*$|\*{1,2}:\s*$", pre): return None
    if not _ist_liste(rest): return None
    return pre, [t.strip() for t in rest.split(",") if t.strip()]


def migrieren():
    """Einmalig: Vorrat aus dem bisherigen Register. Jede Zeile wird ein Block: Text oder Namensliste."""
    text = open(REGISTER, encoding="utf-8").read()
    zeilen = text.split("\n")
    ende = next(i for i, z in enumerate(zeilen) if z.startswith("## 9 · Zahlen"))
    bloecke = []; ab = None; gruppe = None
    for z in zeilen[:ende]:
        m = re.match(r"^## (\d+) · (.+)$", z)
        if m: ab, gruppe = m[1], None
        m3 = re.match(r"^### (.+)$", z)
        if m3: gruppe = m3[1].strip()
        zl = _zerlege_zeile(z) if ab else None
        if not zl:
            bloecke.append({"text": z}); continue
        pre, items = zl
        label = re.sub(r"[*:]", "", pre).strip()
        namen = []
        for it in items:
            alt = re.search(r"\((\d+)\)", it)
            namen.append({"name": ZAEHLER.sub("", it).strip(), "alt": int(alt[1]) if alt else 0})
        bloecke.append({"abschnitt": ab, "gruppe": gruppe, "label": label, "praefix": pre, "namen": namen})
    nachspann = zeilen[ende:]
    d = {"stand": dt.date.today().isoformat(), "bloecke": bloecke, "zahlen_text": "\n".join(nachspann)}
    json.dump(d, open(VORRAT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(len(b.get("namen", [])) for b in bloecke)
    print(f"Vorrat: {n} Namen in {sum(1 for b in bloecke if 'namen' in b)} Listen, {len(bloecke)} Blöcke → {VORRAT}")


_V = None
def vorrat():
    global _V
    if _V is None: _V = json.load(open(VORRAT, encoding="utf-8"))
    return _V


def _jahrgang(label):
    l = label.lower()
    for j in ("vor 1955", "1955–1970", "1970–1985", "1985–2000", "nach 2000", "zeitlos"):
        if j in l: return j
    if "eher jung" in l: return "jung"
    if "eher älter" in l: return "älter"
    return None


def eintraege():
    """Alle Namen des Vorrats als Liste von dicts: name, rolle, herkunft, jahrgang, epoche, regional, block, pos."""
    out = []
    for bi, b in enumerate(vorrat()["bloecke"]):
        if "namen" not in b: continue
        ab, gr, lab = b["abschnitt"], b["gruppe"] or "", b["label"]
        rolle = ABSCHNITT_ROLLE.get(ab, "?"); herkunft = gr; epoche = None; jg = _jahrgang(lab)
        if ab == "3": herkunft = lab
        if ab == "5": rolle = "doppelvorname_w" if gr == "Weiblich" else "doppelvorname_m"; herkunft = lab
        if ab == "6": herkunft = lab
        if ab == "7":
            epoche = gr
            if lab.startswith("weiblich"): rolle = "vorname_w"
            elif lab.startswith("männlich"): rolle = "vorname_m"
            elif gr == "Beinamen": rolle = "beiname"
            else: rolle = "nachname"; herkunft = f"{gr}, {lab}" if lab else gr
            jg = None
        if ab == "4" and lab: herkunft = f"{gr}, {lab}"
        h = (herkunft or "").lower() + " " + (epoche or "").lower()
        reg = any(k in h for k in REGIONAL)
        for pi, n in enumerate(b["namen"]):
            out.append({"name": n["name"], "rolle": rolle, "abschnitt": ab, "herkunft": herkunft, "jahrgang": jg,
                        "epoche": epoche, "regional": reg, "historisch_abschnitt": ab == "7", "block": bi, "pos": pi})
    return out


def klasse(rolle):
    """Zählklasse: Vornamen und Nachnamen werden getrennt gezählt (Douglas als Vorname ≠ Douglas als Nachname)."""
    if rolle.startswith(("vorname", "doppelvorname")): return "vorname"
    if rolle in ("nachname", "doppelnachname", "beiname"): return "nachname"
    return rolle


# ------------------------------------------------------------------ Vergabe aus der Datenbank

TITEL = {"abt", "äbtissin", "bruder", "schwester", "mutter", "vater", "meister", "meisterin", "steinmetz", "fürst", "fürstin",
         "graf", "gräfin", "dr.", "prof.", "pfarrer", "pfarrerin", "pastor", "pastorin", "bischof", "baumeister",
         "dombaumeister", "orgelbauer", "glockengießer", "bildhauer", "sir", "lady", "lord", "dame", "könig", "königin",
         "herzog", "herzogin", "ritter", "bürgermeister", "bürgermeisterin", "kaplan", "diakon", "prior", "priorin",
         "geschäftsführerin", "geschäftsführer", "leitung", "frau", "herr", "pater", "père", "soeur", "sœur", "säumer", "säumerin",
         "käsermeister", "käsermeisterin", "pächter", "pächterin", "förster", "försterin", "nachfolger", "nachfolgerin",
         "gasthäuser", "wirt", "wirtin", "senn", "sennerin", "hirte", "hirtin", "müller", "müllerin"} - {"müller"}


def _index():
    idx = collections.defaultdict(list)
    for e in eintraege(): idx[e["name"]].append(e)
    return idx


def zerlege(name, idx=None):
    """Personenname → (Vorname-Eintrag oder Text, Nachname-Eintrag oder Text, Scherzname, unbekannte Teile)."""
    idx = idx or _index()
    n = re.sub(r"\s*\(.*?\)\s*", " ", name).strip()
    if n in idx and any(e["rolle"] == "scherz" for e in idx[n]): return None, None, n, []
    w = n.split()
    while len(w) > 1 and w[0].lower() in TITEL: w = w[1:]
    while len(w) > 1 and w[-1].lower().strip(",") in ("der", "die") : w = w[:-1]
    if not w: return None, None, None, []
    vn_rollen = lambda t: [e for e in idx.get(t, []) if klasse(e["rolle"]) == "vorname"]
    nn_rollen = lambda t: [e for e in idx.get(t, []) if klasse(e["rolle"]) == "nachname"]
    # Vorname: längster Anfang (bis drei Wörter) mit Rolle Vorname; Rest als ganzer Nachname
    for k in (3, 2, 1):
        if len(w) < k: continue
        vt = " ".join(w[:k]); rest = " ".join(w[k:])
        if vn_rollen(vt) and (not rest or nn_rollen(rest)):
            return vt, (rest or None), None, []
    for k in (3, 2, 1):
        if len(w) < k: continue
        vt = " ".join(w[:k]); rest = " ".join(w[k:])
        if vn_rollen(vt):
            unb = [rest] if rest else []
            return vt, None, None, unb
    if len(w) == 1: return None, None, None, w
    rest = " ".join(w[1:])
    return None, (rest if nn_rollen(rest) else None), None, [w[0]] + ([] if nn_rollen(rest) else [rest])


def lebend(c, pid):
    """lebend: Alter oder Geburtsjahr in den Bänden oder in der Liste `lebend` des Vorrats (Simons Festlegung);
    historisch: Zeitangabe oder keins von beiden."""
    if pid in vorrat().get("lebend", {}): return True
    return bool(c.execute("select 1 from eigenschaft where id=? and schluessel in ('alter','geburtsjahr') limit 1", (pid,)).fetchone())


_VG_CACHE = {}
def vergaben(c):
    """Alle Personen der Datenbank → Liste (person, name, teil, text, klasse, lebend), unbekannte Teile.
    Dieselbe Person zweimal in der Datenbank (gleicher voller Name ohne Titel, Grundsatz 8) zählt einmal."""
    if id(c) in _VG_CACHE: return _VG_CACHE[id(c)]
    idx = _index(); out = []; unbekannt = []; gesehen = {}
    aussen = {i for (i,) in c.execute("select id from eigenschaft where schluessel='wohnt_ausserhalb'")}
    for pid, n in c.execute("select id, name from ding where art='person' and name is not null order by id"):
        if pid in aussen: continue   # lebt außerhalb des Tals: zählt nicht (Simon, 25.12.2026)
        le = lebend(c, pid)
        vt, nt, sz, unb = zerlege(n, idx)
        schl = (sz or " ".join(x for x in (vt, nt) if x) or n, le)
        if (vt or sz) and schl in gesehen: DOPPELT.append((gesehen[schl], pid, n)); continue
        gesehen[schl] = pid
        if sz:
            out.append((pid, n, "scherz", sz, "scherz", le))
            w = sz.split()        # Vorname des Scherznamens zählt mit, wie bisher im Register (Anna Mnese, Anna Lüse)
            if w and any(klasse(e["rolle"]) == "vorname" for e in idx.get(w[0], [])): out.append((pid, n, "vorname", w[0], "vorname", le))
        if vt: out.append((pid, n, "vorname", vt, "vorname", le))
        if nt: out.append((pid, n, "nachname", nt, "nachname", le))
        for u in unb: unbekannt.append((pid, n, u, le))
    # Geburtsnamen zählen als Nachnamen mit (Simon, 25.12.2026)
    try:
        for pid, g in c.execute("select id, wert from eigenschaft where schluessel='geburtsname'"):
            if pid in aussen: continue
            n = c.execute("select name from ding where id=?", (pid,)).fetchone()
            if n and any(klasse(e["rolle"]) == "nachname" for e in idx.get(g, [])):
                out.append((pid, n[0], "nachname", g, "nachname", lebend(c, pid)))
    except Exception: pass
    _VG_CACHE[id(c)] = (out, unbekannt)
    return out, unbekannt


DOPPELT = []


def _klasse_block(b):
    return "scherz" if b["abschnitt"] == "8" else ("vorname" if b["abschnitt"] in ("1", "2", "3", "5") else
           "nachname" if b["abschnitt"] in ("4", "6") else
           ("vorname" if b["label"].startswith(("weiblich", "männlich")) else "nachname"))


def zaehler(c):
    """(Text, Klasse) → [lebend, historisch]: Personen der Datenbank plus Nachtrag (Träger, die die Bände nennen,
    die aber noch kein Ding in der Datenbank sind; aus dem bisherigen Register übernommen)."""
    z = collections.defaultdict(lambda: [0, 0]); v, _ = vergaben(c)
    for pid, n, teil, t, kl, le in v: z[(t, kl)][0 if le else 1] += 1
    for b in vorrat()["bloecke"]:
        for nm in b.get("namen", []):
            na = nm.get("nachtrag")
            if na: k = (nm["name"], _klasse_block(b)); z[k][0] += na.get("lebend", 0); z[k][1] += na.get("historisch", 0)
    return z


def nachtrag_anlegen():
    """Einmalig nach der Migration: Wo der alte Zähler höher ist als die Personen der Datenbank, bleibt der Rest als
    Nachtrag stehen, damit kein vergebener Name frei wird. Lebend oder Geschichte nach dem Umfeld der Fundstellen
    (Abschnitt 7 und Jahreszahlen vor 1950 nahe am Namen: Geschichte)."""
    import glob
    sys.path.insert(0, HIER); import weltdb
    c = weltdb.verbindung(); V = vorrat()
    for b in V["bloecke"]:
        for nm in b.get("namen", []): nm.pop("nachtrag", None)
    z = zaehler(c)
    txt = ""
    for f in sorted(glob.glob(os.path.join(B, "*.md"))) + sorted(glob.glob(os.path.join(WELT, "Erzählgrundlagen", "*.md"))):
        if "Namensregister" not in f: txt += open(f, encoding="utf-8").read() + "\n"
    gesehen = set(); liste = []
    for b in V["bloecke"]:
        kl = _klasse_block(b) if "namen" in b else None
        for nm in b.get("namen", []):
            k = (nm["name"], kl)
            if k in gesehen: continue
            gesehen.add(k); n, h = z.get(k, [0, 0]); rest = nm.get("alt", 0) - n - h
            if rest <= 0: continue
            stellen = [m.start() for m in re.finditer(r"(?<![\wÀ-ÿ])" + re.escape(nm["name"]) + r"(?![\wÀ-ÿ])", txt)]
            hist = b["abschnitt"] == "7" or any(re.search(r"\b1[0-8]\d\d\b|\b19[0-4]\d\b|†", txt[max(0, s_ - 90):s_ + 90]) for s_ in stellen)
            nm["nachtrag"] = {"historisch" if hist else "lebend": rest, "grund": "Zähler aus dem Register vom 23.12.2026, Träger ohne Personeneintrag in der Datenbank"}
            liste.append((nm["name"], kl, rest, "Geschichte" if hist else "lebend", [txt[max(0, s_ - 60):s_ + 60].replace("\n", " ") for s_ in stellen[:2]]))
    json.dump(V, open(VORRAT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return liste


# ------------------------------------------------------------------ Register schreiben

def _fmt(n, h):
    if n and h: return f" **({n} · h{h})**"
    if n: return f" **({n})**"
    if h: return f" **(h{h})**"
    return ""


KOPF = "---\ndokumentart: register\n---\n"   # Dokumentart (Simon, 24.12.2026: „definitiv Register“)


def register_text(z, alt=False):
    """Register aus dem Vorrat; z = Zähler aus der Datenbank. alt=True: mit den alten Zählern (Probe der Migration)."""
    zeilen = [KOPF.rstrip("\n")]; gesehen = set()
    for b in vorrat()["bloecke"]:
        if "namen" not in b: zeilen.append(b["text"]); continue
        teile = []
        for i, nm in enumerate(b["namen"]):
            if alt:
                teile.append(nm["name"] + (f" **({nm['alt']})**" if nm.get("alt") else ""))
                continue
            kl = _klasse_block(b)
            k = (nm["name"], kl)
            if k in gesehen: teile.append(nm["name"]); continue
            gesehen.add(k); n, h = z.get(k, [0, 0])
            teile.append(nm["name"] + _fmt(n, h))
        zeilen.append(b["praefix"] + ", ".join(teile))
    return "\n".join(zeilen)


def zahlen_text(c, z):
    """Abschnitt 9 aus Vorrat und Datenbank."""
    E = eintraege()
    def bestand(pred):
        namen = {(e["name"], klasse(e["rolle"])) for e in E if pred(e)}
        verg = sum(1 for k in namen if z.get(k, [0, 0])[0])
        hist = sum(1 for k in namen if z.get(k, [0, 0])[1])
        return len(namen), verg, hist
    reihen = [("Vornamen weiblich", lambda e: e["abschnitt"] == "1"),
              ("Vornamen männlich", lambda e: e["abschnitt"] == "2"),
              ("Vornamen unisex", lambda e: e["abschnitt"] == "3"),
              ("Nachnamen (einfach)", lambda e: e["abschnitt"] == "4"),
              ("Doppelvornamen und Doppelnachnamen", lambda e: e["abschnitt"] in ("5", "6")),
              ("Historische Namen", lambda e: e["abschnitt"] == "7" and e["epoche"] not in ("Alte Familiennamen",)),
              ("Alte Familiennamen", lambda e: e["abschnitt"] == "7" and e["epoche"] == "Alte Familiennamen"),
              ("Scherznamen", lambda e: e["abschnitt"] == "8")]
    ent = " *(Entwurf)*" if vorrat().get("entwurf") else ""
    t = ["## 9 · Zahlen", "", f"*Erzeugt aus dem Vorrat (`Werkzeuge/namen_vorrat.json`) und den Personen der Weltdatenbank; nicht von Hand ändern.*{ent}", "",
         "| | Register | davon lebend vergeben | davon in der Geschichte vergeben |", "|---|---|---|---|"]
    for lab, p in reihen:
        a, v, h = bestand(p); t.append(f"| {lab} | {a} | {v} | {h} |")
    vergaben(c); doppelt = {b for a_, b, n_ in DOPPELT}
    aussen = {i for (i,) in c.execute("select id from eigenschaft where schluessel='wohnt_ausserhalb'")}
    pers = [p for (p,) in c.execute("select id from ding where art='person'") if p not in doppelt and p not in aussen]
    le = sum(1 for p in pers if lebend(c, p))
    ueber = sorted(((k[0], v[0]) for k, v in z.items() if v[0] > 5 and k[1] == "nachname"), key=lambda x: -x[1])
    gesperrt = sorted(k[0] for k, v in z.items() if v[0] == 5)
    t += ["", f"**Vergeben insgesamt:** {le} lebende Personen und {len(pers) - le} Personen der Geschichte in der Weltdatenbank "
              f"(Stand {dt.date.today().strftime('%d.%m.%Y')}), jede Person einmal; die Fahrer der großen Serien sind echte Personen und nicht mitgezählt, ebenso wer außerhalb des Tals lebt. "
              f"Gesperrte Namen (Zähler 5): {', '.join(gesperrt) if gesperrt else 'keine'}. "
              f"Über fünf: {', '.join(f'{n} ({k})' for n, k in ueber) if ueber else 'keine'} (nur Familien nach Grundsatz 5)."]
    return "\n".join(t)


def _ohne_datum(t):
    """Text ohne das Tagesdatum „(Stand TT.MM.JJJJ)“: Ein neuer Tag allein ist keine Änderung (Simon, 28.12.2026)."""
    return re.sub(r"\(Stand \d\d\.\d\d\.\d{4}\)", "(Stand)", t)


def schreiben(probe=False):
    sys.path.insert(0, HIER); import weltdb
    c = weltdb.verbindung(); z = zaehler(c)
    text = register_text(z) + "\n" + zahlen_text(c, z) + "\n"
    if probe: return text
    alt = open(REGISTER, encoding="utf-8").read()
    if _ohne_datum(text) != _ohne_datum(alt):
        open(REGISTER, "w", encoding="utf-8").write(text); print("Namensregister neu geschrieben")
    else:
        print("Namensregister unverändert")


def stand(c):
    """Ist das Register auf dem Stand der Namensdatenbank? Liste der Befunde (leer, wenn ja)."""
    z = zaehler(c); soll = register_text(z) + "\n" + zahlen_text(c, z) + "\n"
    ist = open(REGISTER, encoding="utf-8").read() if os.path.exists(REGISTER) else ""
    if _ohne_datum(soll) == _ohne_datum(ist): return []
    a, b = _ohne_datum(ist).split("\n"), _ohne_datum(soll).split("\n")
    import difflib
    n = sum(1 for d in difflib.ndiff(a, b) if d[:2] in ("- ", "+ "))
    return [f"Namensregister nicht auf dem Stand der Namensdatenbank ({n} Zeilen abweichend; von Hand geändert oder "
            f"`alle_notizen.sh` nicht gelaufen; `python3 namen.py schreiben` schreibt es neu)"]


# ------------------------------------------------------------------ Abfragen

def _db():
    sys.path.insert(0, HIER); import weltdb
    return weltdb, weltdb.verbindung()


def traeger(c, text, kl=None):
    v, _ = vergaben(c)
    return [(pid, n, le) for pid, n, teil, t, k, le in v if t == text and (kl is None or k == kl)]


def _umfeld(weltdb, c, ort=None, organisation=None):
    """Personen im Umfeld: Ort (Viertel, Dorf, Hof) oder Organisation → Menge von Kennungen."""
    ids = set()
    for wert, arten in ((ort, ("wohnt_in", "wohnt_in_viertel", "liegt_in")), (organisation, ("mitglied_von", "arbeitet_bei", "fuehrt", "faehrt_fuer", "spielt_fuer"))):
        if not wert: continue
        for z in weltdb.finde(wert):
            for (p,) in c.execute(f"select von from beziehung where zu=? and art in ({','.join('?' * len(arten))})", (z, *arten)):
                ids.add(p)
            for (p,) in c.execute("select id from eigenschaft where schluessel in ('organisation','viertel','fw_wache') and lower(wert) like ?", (f"%{wert.lower()}%",)):
                ids.add(p)
    return ids


def _netz(c, pid):
    s = set()
    for (z,) in c.execute("select zu from beziehung where von=? and art not in ('viertel_notiz')", (pid,)): s.add(z)
    for (z,) in c.execute("select von from beziehung where zu=?", (pid,)): s.add(z)
    return s


def koelner(t):
    """Kölner Phonetik (für klangliche Nähe, Grundsatz 4)."""
    t = t.lower().replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("ß", "s")
    t = re.sub(r"[^a-z]", "", t); out = []
    for i, ch in enumerate(t):
        v = t[i - 1] if i else ""; n = t[i + 1] if i + 1 < len(t) else ""
        if ch in "aeijouy": c = "0"
        elif ch == "h": c = ""
        elif ch == "b": c = "1"
        elif ch == "p": c = "3" if n == "h" else "1"
        elif ch in "dt": c = "8" if n in "csz" else "2"
        elif ch in "fvw": c = "3"
        elif ch in "gkq": c = "4"
        elif ch == "c":
            c = ("4" if n in "ahkloqrux" else "8") if i == 0 else ("8" if v in "sz" or n not in "ahkoqux" else "4")
        elif ch == "x": c = "8" if v in "ckq" else "48"
        elif ch == "l": c = "5"
        elif ch in "mn": c = "6"
        elif ch == "r": c = "7"
        elif ch in "sz": c = "8"
        else: c = ""
        out.append(c)
    s = "".join(out); r = s[:1]
    for ch in s[1:]:
        if ch != r[-1]: r += ch
    return r[0] + r[1:].replace("0", "") if r else ""


def _lev(a, b):
    a, b = a.lower(), b.lower()
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]


def _geruest(s):
    """Mitlaute eines Namens in ihrer Folge (Jonas und Janis: j-n-s)."""
    import unicodedata
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(ch))
    return re.sub(r"[aeiouy]", "", s)


_KLANG = [set("aeiouyäöüéèàâêîôûëï"), set("vwf"), set("ckqg"), set("sz"), set("dt"), set("bp"), set("iy"), set("mn")]


def _klangnah(p, q):
    """Zwei Buchstaben, die beim Lesen leicht verwechselt werden: Vokal gegen Vokal, v/w/f, c/k/q/g, s/z, d/t, b/p, m/n."""
    return p == q or any(p in g and q in g for g in _KLANG)


def nah(a, b):
    """Zu nah beim Lesen, was man verwechselt (Leitfaden: Boyens/Boysen, Ketels/Ketelsen). Doppelte Buchstaben zählen
    einfach (Jannis wie Janis). Zu nah (Simon, 23.12.2026):
    - ein Buchstabe mehr oder weniger (Mairi/Mhairi) oder ein Buchstabe getauscht, wenn beide ähnlich klingen
      (Vokal gegen Vokal, v/w, s/z …: Evan/Ewan, Soren/Seren); nicht Iwan/Ilan;
    - zwei Buchstaben anders bei gleicher Länge ab fünf, wenn sich die Namen nur in einem Buchstaben unterscheiden,
      der Rest also nur umgestellt ist (Garnet/Gareth, Jonas/Jannis, Boyens/Boysen); nicht Aline/Aliza, Connor/Conall,
      Megan/Milan, Thabo/Tiago;
    - der eine Name ist der Anfang des anderen (Ketels/Ketelsen).
    Nicht: gleicher Klang nach Kölner Phonetik allein (Bjarne/Bryony, Heinrich/Henrik, Kiana/Kenji) und zwei Buchstaben
    bei verschiedener Länge (Marcel/Marisol, Matti/Mateo)."""
    if a == b or a[0].lower() != b[0].lower(): return False
    x, y = (re.sub(r"(.)\1", r"\1", s.lower()) for s in (a, b))
    if x == y: return True
    k = min(len(x), len(y))
    if k < 4: return False
    d = _lev(x, y)
    if d == 1:
        if len(x) != len(y): return True
        p, q = next((p, q) for p, q in zip(x, y) if p != q)
        return _klangnah(p, q)
    if len(x) == len(y) and k >= 5 and d <= 2:
        from collections import Counter
        return sum((Counter(x) - Counter(y)).values()) <= 1
    return k >= 5 and abs(len(x) - len(y)) <= 3 and (x.startswith(y) or y.startswith(x))


def _jg_gruppe(jahr):
    if not jahr: return None
    if jahr < 1955: return "vor 1955"
    if jahr < 1970: return "1955–1970"
    if jahr < 1985: return "1970–1985"
    if jahr <= 2000: return "1985–2000"
    return "nach 2000"


def vorschlagen(geschlecht="w", jahr=None, regional=None, herkunft=None, ort=None, organisation=None,
                nachname=False, historisch=False, n=20):
    weltdb, c = _db(); z = zaehler(c); E = eintraege()
    umfeld = _umfeld(weltdb, c, ort, organisation)
    umfeld_namen = set()
    for pid in umfeld:
        nm = c.execute("select name from ding where id=?", (pid,)).fetchone()
        if nm and nm[0]: umfeld_namen |= set(re.sub(r"\(.*?\)", "", nm[0]).split())
    jg = _jg_gruppe(jahr)
    kl = "nachname" if nachname else "vorname"
    gut = []; gesehen = set()
    for e in E:
        if klasse(e["rolle"]) != kl or e["rolle"].startswith("doppel"): continue
        if not nachname and e["rolle"] not in (f"vorname_{geschlecht}", "vorname_u"): continue
        if historisch != e["historisch_abschnitt"] and not (historisch and e["regional"]): continue
        if not historisch and e["historisch_abschnitt"]: continue
        if regional is True and not e["regional"]: continue
        if regional is False and e["regional"]: continue
        if herkunft and herkunft.lower() not in (e["herkunft"] or "").lower(): continue
        if not nachname and not historisch and jg and e["jahrgang"] not in (jg, "zeitlos", None):
            continue
        if historisch and jahr and "kanad" in (e["herkunft"] or "").lower() and jahr < KANADISCH_AB: continue
        if e["name"] in gesehen: continue
        gesehen.add(e["name"])
        le, hi = z.get((e["name"], kl), [0, 0])
        if (hi if historisch else le) >= 5: continue
        if e["name"] in umfeld_namen: continue
        if any(nah(e["name"], u) for u in umfeld_namen): continue
        gut.append((le + hi, e))
    import random
    r = random.Random()
    gut.sort(key=lambda x: (x[0], 0 if (jg and x[1]["jahrgang"] == jg) else 1, r.random()))
    return [(e["name"], e["herkunft"], e["jahrgang"], k) for k, e in gut[:n]]


def pruefen_name(voll, jahr=None, ort=None, organisation=None, historisch=False):
    weltdb, c = _db(); z = zaehler(c); idx = _index()
    vt, nt, sz, unb = zerlege(voll, idx); out = []
    if unb: out.append(f"nicht im Vorrat: {', '.join(unb)} (zuerst mit `namen.py neu` aufnehmen)")
    if c.execute("select 1 from alias where name=?", (voll.lower(),)).fetchone():
        out.append(f"voller Name schon vergeben (Grundsatz 8): {', '.join(i for (i,) in c.execute('select id from alias where name=?', (voll.lower(),)))}")
    umfeld = _umfeld(weltdb, c, ort, organisation)
    for t, kl in ((vt, "vorname"), (nt, "nachname")):
        if not t: continue
        le, hi = z.get((t, kl), [0, 0])
        if (hi if historisch else le) >= 5: out.append(f"{t}: Zähler {le if not historisch else hi}, gesperrt (Grundsatz 5)")
        for pid, n, l in traeger(c, t, kl):
            if pid in umfeld: out.append(f"{t}: Träger {n} ({pid}) im selben Umfeld (Grundsatz 6)")
        for pid in umfeld:
            nm = (c.execute("select name from ding where id=?", (pid,)).fetchone() or [""])[0] or ""
            for u in nm.split():
                if nah(t, u): out.append(f"{t}: klanglich nah an {u} ({nm}, {pid}) im selben Umfeld (Grundsatz 4)")
        if kl == "vorname" and jahr and not historisch:
            jg = _jg_gruppe(jahr); gr = {e["jahrgang"] for e in idx.get(t, []) if klasse(e["rolle"]) == "vorname"}
            if jg and not (gr & {jg, "zeitlos", None, "jung" if jahr > 1985 else "älter"}):
                out.append(f"{t}: Jahrgang {jahr} ({jg}) passt nicht, steht unter {', '.join(sorted(g for g in gr if g))} (Grundsatz 2)")
        if historisch and jahr and jahr < KANADISCH_AB and all("kanad" in (e["herkunft"] or "").lower() for e in idx.get(t, [])):
            out.append(f"{t}: kanadisch, im Tal erst mit den Rückkehrern aus Übersee (ab den 1870ern)")
    return out


def befunde(c=None):
    """Für pruefen und Nachtprüfung: Namen ohne Eintrag im Vorrat; über fünf ohne Familie; gleiche Vor- oder Nachnamen
    und klanglich nahe Namen in derselben Organisation; kanadische Namen vor den Rückkehrern."""
    if c is None: _, c = _db()
    v, unb = vergaben(c); idx = _index(); out = []
    for pid, n, u, le in sorted(set(unb)):
        out.append(f"Namen: „{u}“ ({n}, {pid}) steht nicht im Vorrat")
    z = zaehler(c)
    for (t, kl), (le, hi) in sorted(z.items()):
        if le > 5:
            tr = [p for p, nn, l in traeger(c, t, kl) if l]
            fam = all(c.execute("select 1 from beziehung where (von=? or zu=?) and art in ('elternteil_von','grosselternteil_von','geschwister_von','ehe_mit','partner_von','verwandt_mit')", (p, p)).fetchone() for p in tr)
            if not fam: out.append(f"Namen: {t} lebend {le}-mal vergeben, nicht alle Träger als Familie verbunden (Grundsatz 5)")
    # gleiche Namen und nahe Namen in derselben Organisation
    orgs = collections.defaultdict(set)
    for p, o in c.execute("select von, zu from beziehung where art in ('mitglied_von','arbeitet_bei','faehrt_fuer','spielt_fuer')"): orgs[o].add(p)
    teile = collections.defaultdict(dict)
    for pid, n, teil, t, kl, le in v:
        if le: teile[pid][kl] = t
    for o, ps in orgs.items():
        ps = [p for p in ps if p in teile]
        for i, a in enumerate(ps):
            for b in ps[i + 1:]:
                for kl in ("vorname",):
                    x, y = teile[a].get(kl), teile[b].get(kl)
                    if x and y and (x == y or nah(x, y)):
                        on = (c.execute("select name from ding where id=?", (o,)).fetchone() or ["?"])[0]
                        out.append(f"Namen: {'gleicher' if x == y else 'naher'} Vorname {x}/{y} in {on} (Grundsatz 4/6)")
    for pid, n, teil, t, kl, le in v:
        if le: continue
        zeit = (c.execute("select wert from eigenschaft where id=? and schluessel='zeit'", (pid,)).fetchone() or [""])[0]
        m = re.match(r"(\d{3,4})", zeit or "")
        if m and int(m[1]) < KANADISCH_AB and idx.get(t) and all("kanad" in (e["herkunft"] or "").lower() for e in idx[t]):
            out.append(f"Namen: {n} ({zeit}) trägt den kanadischen Namen {t} vor den Rückkehrern")
    return out


def neu(name, rolle, gruppe, jahrgang=None):
    """Namen in den Vorrat aufnehmen: an die passende Liste (Abschnitt der Rolle, Gruppe, Jahrgang) anhängen."""
    V = vorrat(); ab = {"vorname_w": "1", "vorname_m": "2", "vorname_u": "3", "nachname": "4"}.get(rolle)
    if any(e["name"] == name and klasse(e["rolle"]) == klasse(rolle) for e in eintraege()): return f"{name} steht schon im Vorrat"
    for b in V["bloecke"]:
        if b.get("abschnitt") == ab and (b.get("gruppe") or "").lower() == gruppe.lower() or \
           (ab == "3" and b.get("abschnitt") == "3" and b["label"].lower() == gruppe.lower()):
            if jahrgang and ab in ("1", "2") and _jahrgang(b["label"]) != jahrgang: continue
            b["namen"].append({"name": name, "alt": 0})
            V["stand"] = dt.date.today().isoformat()
            json.dump(V, open(VORRAT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            return f"{name} aufgenommen: {b['gruppe']} · {b['label'] or '—'}"
    return "keine passende Liste gefunden (Abschnitt, Gruppe, Jahrgang prüfen)"


# ------------------------------------------------------------------ Befehle

def _opt(a, k, typ=str):
    return typ(a[a.index(k) + 1]) if k in a else None


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == "migrieren": migrieren()
    elif a[0] == "schreiben": schreiben()
    elif a[0] == "nachtrag-liste":
        for b in vorrat()["bloecke"]:
            for nm in b.get("namen", []):
                if nm.get("nachtrag"): print(f"- {nm['name']} ({_klasse_block(b)}) · " + ", ".join(f"{k} {v}" for k, v in nm["nachtrag"].items() if k != "grund"))
    elif a[0] == "nachtrag":
        l = nachtrag_anlegen(); print(f"{len(l)} Namen mit Nachtrag")
        for n, kl, r, w, st in l: print(f"- {n} ({kl}) +{r} {w} · „…{st[0] if st else ''}…“")
    elif a[0] == "probe":
        alt = open(REGISTER, encoding="utf-8").read()
        neu_ = register_text({}, alt=True) + "\n" + vorrat()["zahlen_text"]
        print("gleich" if neu_ == alt else "abweichend")
        if neu_ != alt:
            import difflib
            for l in list(difflib.unified_diff(alt.split("\n"), neu_.split("\n"), lineterm="", n=0))[:40]: print(l[:200])
    elif a[0] == "name":
        weltdb, c = _db(); t = " ".join(a[1:]); z = zaehler(c)
        es = _index().get(t, [])
        if not es: print("nicht im Vorrat")
        for e in es:
            kl = klasse(e["rolle"]); le, hi = z.get((t, kl), [0, 0])
            print(f"{t} · {e['rolle']} · {e['herkunft']}" + (f" · {e['jahrgang']}" if e['jahrgang'] else "") +
                  (" · regional" if e["regional"] else " · überregional") + f" · lebend {le}, Geschichte {hi}")
        for pid, n, le in traeger(c, t): print(f"  {pid} · {n} · {'lebend' if le else 'Geschichte'}")
    elif a[0] == "vorschlagen":
        r = True if "--regional" in a else False if "--ueberregional" in a else None
        for nm, h, j, k in vorschlagen(_opt(a, "--geschlecht") or "w", _opt(a, "--jahr", int), r, _opt(a, "--herkunft"),
                                       _opt(a, "--ort"), _opt(a, "--organisation"), "--nachname" in a, "--historisch" in a, _opt(a, "-n", int) or 20):
            print(f"{nm} · {h}" + (f" · {j}" if j else "") + f" · bisher {k}")
    elif a[0] == "pruefen":
        voll = a[1]; r = pruefen_name(voll, _opt(a, "--jahr", int), _opt(a, "--ort"), _opt(a, "--organisation"), "--historisch" in a)
        print("\n".join("- " + x for x in r) if r else "passt")
    elif a[0] == "neu":
        print(neu(a[1], _opt(a, "--rolle"), _opt(a, "--gruppe"), _opt(a, "--jahrgang")))
    elif a[0] == "stand":
        r = stand(_db()[1]); print("\n".join("- " + x for x in r) if r else "Namensregister auf dem Stand der Datenbank")
    elif a[0] == "befunde":
        bef = befunde(); print(f"{len(bef)} Befunde"); print("\n".join("- " + x for x in bef[:200]))
