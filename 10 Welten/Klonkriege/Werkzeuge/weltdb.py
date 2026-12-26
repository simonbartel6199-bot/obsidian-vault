#!/usr/bin/env python3
"""Weltdatenbank Klonkriege (Arbeitswerkzeug für Claude, kein Kanon).

Kanon sind die Notizen der Welt. Diese Datenbank wird aus ihnen erzeugt, nie von Hand gepflegt, und liegt als
`Werkzeuge/welt.db` im Vault, aber nicht in git. Sie baut sich neu, sobald eine Quelle neuer ist.
Feste Kennungen (Weltkürzel KK) stehen in `welt_ids.json` und `personen_ids.json`; sie werden nur ergänzt.
Grundlage: `50 Wissen/Leitfäden/Leitfaden Weltdatenbank.md`. Befehle und Tabellen: `README.md` in diesem Ordner.

  python3 weltdb.py bauen                        # neu bauen (sonst automatisch)
  python3 weltdb.py ding "<Name oder Kennung>"   # ein Ding: Namen, Eigenschaften, Beziehungen, Fundstellen
  python3 weltdb.py wer "<Name>"                 # alle Dinge, auf die ein Name passt
  python3 weltdb.py suche "<Wörter>" [--notiz N] [-n 10]   # Volltext über alle Abschnitte
  python3 weltdb.py liste <art> [--<feld> "<Teilwort>"]    # z. B. liste planet --region "Outer Rim"
  python3 weltdb.py mitglieder "<Gruppe>"        # wer zu einer Gruppe gehört, wer sie führt
  python3 weltdb.py verbindung "<A>" ["<B>"]     # wie Personen oder Gruppen zueinander stehen, beide Richtungen
  python3 weltdb.py zeitleiste ["<Name>"] [--von JAHR] [--bis JAHR]   # datierte Einträge, Jahre als VSY-Zahl
  python3 weltdb.py lebt JAHR ["<Gruppe>"]       # wer in diesem Jahr (VSY) lebt
  python3 weltdb.py name "<Name>"                # ist ein Name vergeben, klingt etwas ähnlich?
  python3 weltdb.py umbenennen <art> "<alt>" "<neu>"   # Kennung behalten, wenn eine Notiz umbenannt wurde
  python3 weltdb.py leitfaden "<Wörter>" | formen "<Typ>" | checkliste "<Typ>" | dokumentart ["<Name>"]
  python3 weltdb.py pruefen | selbst [--bericht DATEI] | stand

Im Code:  import weltdb; db = weltdb.verbindung(); weltdb.finde("Rex") -> [ID, ...]; weltdb.ding(ID) -> dict

Tabellen
  ding(id, art, name, notiz)            alles mit fester Kennung
  alias(name, id)                       Namen, Kurznamen, Kennungen (klein geschrieben)
  eigenschaft(id, schluessel, wert)     Felder aus Kopf, Steckbrief und Merkmaltabelle
  beziehung(von, art, zu, quelle)       mitglied_von, fuehrt, stammt_von, schueler_von, liegt_in, gehoert_zu, sitz_in,
                                        beschrieben_in, geschah_an, beteiligt_an, bewohnt, vom_volk
  verbindung(von, zu, grund, quelle)    Abschnitte „Beziehungen“ und „Verhältnis zu anderen Gruppen“
  zeitleiste(id, jahr, text, notiz, anker, zeile, ereignis)   jeder datierte Listenpunkt (19 VSY = -19)
  chronik(id, nr, jahr, name, text, ereignis)   Kriegschronik in ihrer Reihenfolge; ereignis = Kennung aus der Planetennotiz
  vergabe(person, name)                 Namensteile der Personen
  abschnitt(nr, band, anker, ebene, von, bis, text) + abschnitt_fts   alle Abschnitte (band = Name der Notiz)
  fundstelle(id, band, anker, zeile)    wo ein Ding genannt wird
  dokument(pfad, name, ordner, dokumentart, quelle)
  leitfaden, leitfaden_abschnitt + leitfaden_fts, leitfaden_form, leitfaden_frage   Leitfäden des Vaults, getrennt von der Welt
  meta(schluessel, wert)
"""
import datetime as dt, difflib, glob, json, os, re, sqlite3, sys

WELT = os.environ.get("KLONKRIEGE_WELT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIER = os.path.join(WELT, "Werkzeuge")
CODE = os.path.dirname(os.path.abspath(__file__))
LF = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(CODE))), "50 Wissen", "Leitfäden")
IDS, PIDS = os.path.join(HIER, "welt_ids.json"), os.path.join(HIER, "personen_ids.json")
DB = os.environ.get("KLONKRIEGE_WELTDB", os.path.join(HIER, "welt.db"))
HUB, CHRONIK = "Klonkriege", "Kriegschronik"
KZ = "KK"
# Art → Kürzel nach Leitfaden Weltdatenbank, Abschnitt 4 (keine neuen Kürzel). Völker zählen wie die Gruppen unter O.
PRAEFIX = {"person": "P", "organisation": "O", "volk": "O", "geschehen": "C", "region": "G", "planet": "G", "schiff": "FZ", "station": "B", "ereignis": "E", "zeitleiste": "H"}
ARTEN = ("kanon", "entwurf", "register", "arbeit", "abgeleitet", "vorbild", "leitfaden")
FTS = ("abschnitt_fts", "leitfaden_fts", "sqlite_")
TITEL = {"der", "die", "das", "count", "captain", "königin", "könig", "mutter", "darth", "commander", "general", "admiral", "bruder", "mas", "san",
         "shu", "wat", "nala", "lama", "mon", "bail", "mace", "plo", "kit", "sly", "lom", "cad", "saw", "cut", "pre", "gar", "lux", "von", "amidala",
         "jar", "binks", "free", "orn", "taa", "nu", "su", "se", "ti", "ri", "too", "kaa", "watt", "tee", "hill", "mai", "moj", "nass", "sing", "loo"}
EREIGNIS = re.compile(r"\b(Schlacht|Belagerung|Übernahme|Invasion|Mission|Verteidigung|Gefecht|Blockade|Bürgerkrieg)\b")
JAHR = re.compile(r"(\d[\d.]*)(?:\s+(?:oder|bis)\s+\d+)?\s+(VSY|NSY)")


# ------------------------------------------------------------------ lesen

def _lies(p):
    with open(p, encoding="utf-8") as f: return f.read()


def _frontmatter(text):
    if not text.startswith("---\n"): return {}
    out, k = {}, None
    for z in text.split("---", 2)[1].split("\n"):
        m = re.match(r"^([\wäöüß]+):\s*(.*)$", z)
        if m:
            k, v = m[1], m[2].strip()
            if v.startswith("[") and not v.startswith("[["): out[k] = [x.strip().strip('"') for x in v[1:-1].split(",") if x.strip()]
            else: out[k] = v.strip('"')
        elif k and re.match(r"^\s*- ", z):
            if not isinstance(out[k], list): out[k] = []
            out[k].append(z.split("- ", 1)[1].strip().strip('"'))
    return out


def _links(s): return [m.strip() for m in re.findall(r"\[\[([^\]|#]+)", s or "")]
def _klar(s): return re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s or "").replace("**", "").strip()
def _kurz(n): return re.sub(r"\s*\((?:Fakten|Klonkriege)\)$", "", n)


def _jahr(s):
    """Erstes Jahr im Text als Zahl: 19 VSY → -19, 4 NSY → 4, sonst None."""
    m = JAHR.search(s or "")
    return None if not m else (-1 if m[2] == "VSY" else 1) * int(m[1].replace(".", ""))


def _zeit(j): return "–" if j is None else f"{abs(j)} {'VSY' if j < 0 else 'NSY'}"


def _zellen(z): return [c.strip() for c in re.split(r"(?<!\\)\|", z.strip().strip("|"))]


def _abschnitte(band, text):
    zeilen = text.split("\n"); out = []; a = [band, 0, 1, []]
    for i, z in enumerate(zeilen, 1):
        m = re.match(r"^(#{1,4})\s+(.+?)\s*$", z)
        if m:
            if a[3]: out.append((band, a[0], a[1], a[2], i - 1, "\n".join(a[3])))
            a = [m[2], len(m[1]), i, []]
        else: a[3].append(z)
    if a[3]: out.append((band, a[0], a[1], a[2], len(zeilen), "\n".join(a[3])))
    return out


def _notizen():
    """Jede Markdown-Notiz der Welt außer Werkzeuge/: (pfad, name, ordner, text), feste Reihenfolge."""
    out = []
    for w, ds, fs in os.walk(WELT):
        ds.sort(); rel = os.path.relpath(w, WELT); oben = "" if rel == "." else rel.split(os.sep)[0]
        if oben == "Werkzeuge" or oben.startswith("."): continue
        for f in sorted(fs):
            if f.endswith(".md"): out.append((os.path.relpath(os.path.join(w, f), WELT).replace(os.sep, "/"), f[:-3], oben, _lies(os.path.join(w, f))))
    return sorted(out)


# ------------------------------------------------------------------ feste Kennungen

class Kennungen:
    def __init__(self):
        self.d = json.loads(_lies(IDS)) if os.path.exists(IDS) else {"stand": None, "zaehler": {}, "ids": {}}
        self.p = json.loads(_lies(PIDS)) if os.path.exists(PIDS) else {"kuerzel": KZ, "naechste": 1, "personen": []}
        self.alt = json.dumps([self.d, self.p], sort_keys=True); self.pn = {x["name"]: x for x in self.p["personen"]}

    def hole(self, art, schluessel):
        pr = f"{KZ}-{PRAEFIX[art]}"; k = f"{pr}|{schluessel}"
        if k not in self.d["ids"]:
            n = self.d["zaehler"].get(pr, 0) + 1; self.d["zaehler"][pr] = n; self.d["ids"][k] = f"{pr}-{n:05d}"
        return self.d["ids"][k]

    def person(self, name, notiz, felder):
        x = self.pn.get(name)
        if not x:
            x = {"id": f"{KZ}-P-{self.p['naechste']:05d}", "name": name, "seit": dt.date.today().isoformat()}
            self.p["naechste"] += 1; self.p["personen"].append(x); self.pn[name] = x
        x.update(notiz=notiz, geburtsjahr=_jahr(felder.get("Geboren")), zeit=felder.get("Geboren"), rolle=_klar(felder.get("Rolle")), status="aktiv")
        return x["id"]

    def sichern(self, namen):
        for x in self.p["personen"]:
            if x["name"] not in namen: x["status"] = "verwaist"
        if json.dumps([self.d, self.p], sort_keys=True) == self.alt: return
        self.d["stand"] = dt.date.today().isoformat()
        with open(IDS, "w", encoding="utf-8") as f: json.dump(self.d, f, ensure_ascii=False, indent=0, sort_keys=True)
        with open(PIDS, "w", encoding="utf-8") as f: json.dump(self.p, f, ensure_ascii=False, indent=1)


def umbenennen(art, alt, neu):
    """Überträgt die Kennung auf den neuen Namen einer umbenannten Notiz."""
    if art == "person":
        d = json.loads(_lies(PIDS)); a = [x for x in d["personen"] if x["name"] == alt]
        if not a or any(x["name"] == neu for x in d["personen"]): return False
        a[0]["name"] = neu
        with open(PIDS, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=1)
        return True
    d = json.loads(_lies(IDS)); pr = f"{KZ}-{PRAEFIX[art]}"
    if f"{pr}|{alt}" not in d["ids"] or f"{pr}|{neu}" in d["ids"]: return False
    d["ids"][f"{pr}|{neu}"] = d["ids"].pop(f"{pr}|{alt}")
    with open(IDS, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=0, sort_keys=True)
    return True


# ------------------------------------------------------------------ Lesestellen, je Art genau eine

def person_lesen(n, S):
    """Charaktere/: Kopf, Callout „Steckbrief“ (> **Feld:** Wert), Abschnitt „Beziehungen“ (- [[Name]]: Grund)."""
    st = {m[1]: m[2].strip() for m in re.finditer(r"^> \*\*([^*]+):\*\*\s*(.*?)\s*$", n["text"], re.M)}
    i = S["K"].person(n["name"], n["pfad"], st); S["ding"](i, "person", n)
    for k, v in st.items(): S["eig"](i, k.lower(), _klar(v))
    for k in ("gruppe", "status"): S["eig"](i, k, n["fm"].get(k))
    for f in n["fm"].get("fraktion") or []: S["bez"](i, "mitglied_von", f, n)
    S["bez"](i, "stammt_von", n["fm"].get("heimat"), n); S["spezies"].append((i, _klar(n["fm"].get("spezies")), n))
    for k in ("Meister", "Lehrmeister"): S["bez"](i, "schueler_von", st.get(k), n)
    S["schueler"].append((i, st.get("Schüler"), n))
    _verbindungen(i, n, "Beziehungen", r"^- \[\[([^\]|]+)[^\]]*\]\]:\s*(.+)$", S)


def _verbindungen(i, n, abschnitt, muster, S):
    for band, anker, _, von, _, text in n["abschnitte"]:
        if anker != abschnitt: continue
        for z in text.split("\n"):
            m = re.match(muster, z)
            if m: S["verb"].append((i, m[1].strip(), _klar(m[2]).rstrip("| "), n["name"]))


def _merkmale(n, i, S):
    """Tabelle | Merkmal | Angabe | → Eigenschaften; gibt die rohen Werte zurück."""
    m = {}
    for z in n["text"].split("\n"):
        c = _zellen(z) if z.startswith("|") else []
        if z.startswith("## "): break
        if len(c) == 2 and c[0] not in ("Merkmal",) and not c[0].startswith("---"): m[c[0]] = c[1]; S["eig"](i, c[0].lower(), _klar(c[1]))
    return m


def volk_lesen(n, S):
    """Völker/: Merkmaltabelle, Heimat aus dem Kopf. Personen kommen über ihre „spezies“ dazu (Name oder Alias des Volkes)."""
    i = S["K"].hole("volk", n["name"]); S["ding"](i, "volk", n); _merkmale(n, i, S); S["bez"](i, "stammt_von", n["fm"].get("heimat"), n)


def chronik_lesen(n, S):
    """Kriegschronik: „## 22 VSY“, darunter „- **Ereignis:** Text“ in der Reihenfolge des Krieges."""
    nr = 0
    for band, anker, _, von, _, text in n["abschnitte"]:
        j = _jahr(anker)
        for m in re.finditer(r"^- \*\*(.+?):\*\*\s*(.+)$", text, re.M) if j else ():
            nr += 1; S["chronik"].append((S["K"].hole("geschehen", _klar(m[1])), nr, j, _klar(m[1]), _klar(m[2])))


def planet_lesen(n, S):
    """Planeten/<Region>/: Merkmaltabelle; Ereignisse liest ereignisse_lesen."""
    i = S["K"].hole("planet", n["name"]); S["ding"](i, "planet", n); m = _merkmale(n, i, S)
    S["eig"](i, "ortstyp", n["fm"].get("ortstyp"))
    S["bez"](i, "liegt_in", S["region"](n["fm"].get("region") or n["pfad"].split("/")[1]), n)
    S["bez"](i, "gehoert_zu", m.get("Zugehörigkeit im Krieg"), n); S["bez"](i, "bewohnt", m.get("Einheimische / Bewohner"), n, um=True)


def schiff_lesen(n, S):
    """Raumschiffe/<Klasse>/: Merkmaltabelle; der Ordner Raumstationen ergibt die Art „station“."""
    klasse = n["pfad"].split("/")[1]; art = "station" if klasse == "Raumstationen" else "schiff"
    i = S["K"].hole(art, n["name"]); S["ding"](i, art, n); m = _merkmale(n, i, S); S["eig"](i, "klasse", klasse)
    S["bez"](i, "gehoert_zu", m.get("Seite"), n); S["bez"](i, "liegt_in", m.get("Ort"), n)


def gruppe_lesen(n, S):
    """Gruppen/ (Eckdaten) und Personen/ (Lebensweise): Merkmaltabelle, „steht in [[…]]“, Verhältnistabelle."""
    i = S["K"].hole("organisation", n["name"]); S["ding"](i, "organisation", n)
    if n["ordner"] == "Gruppen":
        m = _merkmale(n, i, S); S["fuehrung"].append((i, m.get("Führung"), n)); S["bez"](i, "sitz_in", m.get("Sitz"), n)
        for z in re.findall(r"steht in (\[\[[^\]]+\]\])", n["text"]): S["bez"](i, "beschrieben_in", z, n)
    else:
        for k in ("sitz", "seite"): S["eig"](i, k, n["fm"].get(k))
        _verbindungen(i, n, "Verhältnis zu anderen Gruppen", r"^\| \[\[([^\]|]+)[^\]]*\]\] \|\s*(.+)$", S)


LESEN = {"Charaktere": person_lesen, "Planeten": planet_lesen, "Raumschiffe": schiff_lesen, "Gruppen": gruppe_lesen, "Personen": gruppe_lesen, "Völker": volk_lesen}
OHNE_VOLK = re.compile(r"droide|Machtwesen", re.I)   # Spezies, die kein Volk sind


def _ereignisname(label, n):
    t = re.sub(r"\s*\([^)]*\)\s*$", "", _klar(label)).strip()
    if n["ordner"] == "Planeten" and re.fullmatch(r"(?:Erste|Zweite|Dritte)?\s*Schlacht", t): t += f" von {_kurz(n['name'])}"
    return t


def ereignisse_lesen(notizen, S):
    """Listenpunkte „- **Name (19 VSY):** Text“: In Planetennotizen legen sie Ereignisse an; jeder datierte Punkt aller Notizen
    kommt in die Zeitleiste. Schiffe und Gruppen, die ein Ereignis so nennen, sind beteiligt."""
    punkte = []
    for n in notizen:
        for band, anker, _, von, _, text in n["abschnitte"]:
            if anker in ("Beziehungen", "Quellen", "Hinweise") or n["name"] == HUB: continue
            for k, z in enumerate(text.split("\n"), 1):
                m = re.match(r"^- (?:\*\*(.+?):\*\*\s*)?(.+)$", z)
                if m: punkte.append((n, anker, von + k, m[1] or "", m[2]))
    ev = {}
    for n, anker, zeile, label, text in punkte:
        if n["ordner"] != "Planeten" or not EREIGNIS.search(label): continue
        name = _ereignisname(label, n); i = S["K"].hole("ereignis", name); ev.setdefault(name.lower(), i)
        S["ding"](i, "ereignis", n, name=name); S["eig"](i, "zeit", _zeit(_jahr(label)) if _jahr(label) else None); S["eig"](i, "text", _klar(text))
        S["bez"](i, "geschah_an", f"[[{n['name']}]]", n); S["bez"](i, "beteiligt_an", text, n, um=True)
    for n, anker, zeile, label, text in punkte:
        name = _ereignisname(label, n); i = ev.get(name.lower())
        j = _jahr(label) or _jahr(text)
        if i and n["ordner"] != "Planeten" and n["id"]: S["bez_id"](n["id"], "beteiligt_an", i, n)
        if j is None: continue
        S["zeit"].append((S["K"].hole("zeitleiste", f"{n['name']}|{_klar(label)}|{_klar(text)[:80]}"), j, (f"{_klar(label)}: " if label else "") + _klar(text), n["name"], anker, zeile, i))


# ------------------------------------------------------------------ Leitfäden (wie in den anderen Welten)

def leitfaeden_lesen():
    lf, la, lform, lfrage = [], [], [], []; nr = 0
    for pfad in sorted(glob.glob(os.path.join(LF, "*.md"))):
        name = os.path.basename(pfad)[:-3]; text = _lies(pfad); z_ = text.split("\n")
        zweck = next((re.sub(r"^\*\*Zweck[^*]*:\*\*\s*", "", z).strip() for z in z_ if z.startswith("**Zweck")), "")
        lf.append((name, os.path.relpath(pfad, os.path.dirname(LF)), zweck[:500], len(z_)))
        for a in _abschnitte(name, text): nr += 1; la.append((nr,) + a)
        kopf, db_teil = name, False
        for z in z_:
            h = re.match(r"^(#{2,4})\s+(.+?)\s*$", z)
            if h:
                kopf = h[2]
                if len(h[1]) == 2 or "Weltdatenbank" in h[2]: db_teil = "Weltdatenbank" in h[2]
                continue
            if db_teil and z.startswith("|") and not z.startswith("|---"):
                c = _zellen(z); c[0] = re.sub(r"^\*\*(.+?)\*\*$", r"\1", c[0])
                if len(c) == 3 and c[0] not in ("Gegenstand", "Dokument", "Plan", "Teil", "Bereich", "Regel", "Art"): lform.append((name, kopf, *c))
            m = re.match(r"^\s*(?:- \[ \]|☐)\s+(.+?)\s*$", z)
            if m: lfrage.append((name, kopf, m[1]))
    return lf, la, lform, lfrage


# ------------------------------------------------------------------ bauen

def _namen_einer_person(name, aliase):
    """Kurznamen: Teile mehrteiliger Namen ab vier Buchstaben, ohne Titel und kurze Namensteile."""
    out = set()
    for n in [_kurz(name)] + aliase:
        t = [w for w in n.split() if w[:1].isupper()]
        if len(t) > 1: out |= {w for w in t if len(w) >= 4 and w.lower() not in TITEL}
    return out


def bauen(still=False):
    global _c
    if _c is not None: _c.close(); _c = None
    notizen = [dict(pfad=p, name=n, ordner=o, text=t, fm=_frontmatter(t), abschnitte=_abschnitte(n, t), id=None) for p, n, o, t in _notizen()]
    nach_name = {n["name"]: n for n in notizen}
    K = Kennungen(); dinge, eig, bez_roh, bez, fehler, tot = {}, [], [], set(), [], []
    S = {"K": K, "verb": [], "zeit": [], "schueler": [], "fuehrung": [], "spezies": [], "chronik": []}

    def ding(i, art, n, name=None):
        if i not in dinge: dinge[i] = (i, art, name or n["name"], n["name"])
        if name is None: n["id"] = i
    def region(r):
        i = K.hole("region", r); dinge.setdefault(i, (i, "region", r, HUB)); return i
    S["ding"], S["region"] = ding, region
    S["eig"] = lambda i, k, v: eig.append((i, k, str(v))) if v else None
    S["bez"] = lambda i, art, roh, n, um=False: bez_roh.append((i, art, roh, n["name"], um)) if roh else None
    S["bez_id"] = lambda a, art, b, n: bez.add((a, art, b, n["name"]))
    for n in notizen:
        f = chronik_lesen if n["name"] == CHRONIK and not n["ordner"] else LESEN.get(n["ordner"])
        if not f: continue
        try: f(n, S)
        except Exception as x: fehler.append(f"{n['pfad']}: {type(x).__name__} {x}")
    ereignisse_lesen(notizen, S)
    ziel = {n["name"]: n["id"] for n in notizen if n["id"]}

    for i, art, roh, q, um in bez_roh:
        if re.fullmatch(KZ + r"-[A-Z]+-\d+", roh): bez.add((i, art, roh, q)); continue
        for l in _links(roh):
            if l in ziel and ziel[l] != i: bez.add((ziel[l], art, i, q) if um else (i, art, ziel[l], q))
    for i, roh, n in S["schueler"]:
        for l in _links(roh):
            if l in ziel: bez.add((ziel[l], "schueler_von", i, n["name"]))

    # Volk einer Person: „spezies“ ohne Klammer gegen Namen und Aliase in Völker/ und Personen/
    volk = {}
    for n in notizen:
        if n["id"] and n["ordner"] in ("Personen", "Völker"):
            al = n["fm"].get("aliases") or []
            for x in [_kurz(n["name"]), *([al] if isinstance(al, str) else al)]: volk[x.lower()] = n["id"]
    ohne_volk = []
    for i, sp, n in S["spezies"]:
        x = re.sub(r"\s*\([^)]*\)$", "", sp)
        if x.lower() in volk: bez.add((i, "vom_volk", volk[x.lower()], n["name"]))
        elif x and not OHNE_VOLK.search(x): ohne_volk.append((n["name"], x))

    # Namen: voller Name, Aliase, eindeutige Kurznamen
    kand = {}
    for i, art, name, notiz in dinge.values():
        al = (nach_name[notiz]["fm"].get("aliases") or []) if notiz in nach_name and ziel.get(notiz) == i else []
        al = [al] if isinstance(al, str) else al
        for x in {name, _kurz(name), *al}: kand.setdefault(x, {})[i] = 0
        if art == "person":
            for x in _namen_einer_person(name, al): kand.setdefault(x, {}).setdefault(i, 1)
    alias = {(i.lower(), i) for i in dinge}; eindeutig = {}
    for x, wer in kand.items():
        voll = [i for i, r in wer.items() if r == 0]
        for i in (voll or (list(wer) if len(wer) == 1 else [])): alias.add((x.lower(), i))
        erste = [i for i in voll if dinge[i][2] == x] or voll or (list(wer) if len(wer) == 1 else [])
        if len(erste) == 1 and len(x) >= 3 and not x.isdigit(): eindeutig[x] = erste[0]
    # Eine Gruppe in Gruppen/ und ihre Beschreibung in Personen/ heißen oft gleich: der Name meint die Gruppe
    muster = re.compile(r"(?<![\w’'-])(" + "|".join(re.escape(x) for x in sorted(eindeutig, key=lambda x: (-len(x), x))) + r")(?![\w-])") if eindeutig else None

    def nennungen(z):
        out = [ziel[l] for l in _links(z) if l in ziel]
        rest = re.sub(r"\[\[[^\]]*\]\]|\[[^\]]*\]\([^)]*\)", " ", z)
        return set(out) | ({eindeutig[m] for m in muster.findall(rest)} if muster else set())

    for i, roh, n in S["fuehrung"]:
        for j in nennungen(roh or ""):
            if dinge[j][1] == "person": bez.add((j, "fuehrt", i, n["name"]))
    fund = set(); andere = {f for _, _, fs in os.walk(WELT) for f in fs}   # Links auf Übersichten (.base)
    for n in notizen:
        for band, anker, _, von, _, text in n["abschnitte"]:
            for k, z in enumerate(text.split("\n")):
                if anker == "Quellen" or re.match(r"^\s*- \[Wookiee", z): continue
                for l in _links(z):
                    if l not in nach_name and l not in andere: tot.append((n["name"], l))
                for i in nennungen(z):
                    if i != n["id"]: fund.add((i, band, anker, von + (k if anker == band else k + 1)))
    verb = []
    for i, z, grund, q in S["verb"]:
        if z in ziel: verb.append((i, ziel[z], grund, q))
    vergabe = {(i, w) for i, art, name, _ in dinge.values() if art == "person" for w in re.findall(r"[\wÀ-ÿ’'-]+", _kurz(name)) if len(w) > 1}
    K.sichern({d[2] for d in dinge.values() if d[1] == "person"})

    doks = []
    for w, ds, fs in sorted(os.walk(WELT)):
        rel = os.path.relpath(w, WELT); oben = "" if rel == "." else rel.split(os.sep)[0]
        if oben.startswith("."): continue
        for f in sorted(fs):
            if not f.endswith(".md"): continue
            da = _frontmatter(_lies(os.path.join(w, f))).get("dokumentart"); q = "eigenschaft" if da else "fehlt"
            if not da and oben == "Werkzeuge": da, q = "arbeit", "ordner"
            doks.append((os.path.normpath(os.path.join(rel, f)).replace(os.sep, "/"), f[:-3], oben, da, q))

    neu = DB + ".neu"
    if os.path.exists(neu): os.remove(neu)
    db = sqlite3.connect(neu)
    db.executescript("""
    create table ding(id text primary key, art text, name text, notiz text);
    create table alias(name text, id text);
    create table eigenschaft(id text, schluessel text, wert text);
    create table beziehung(von text, art text, zu text, quelle text);
    create table verbindung(von text, zu text, grund text, quelle text);
    create table zeitleiste(id text, jahr int, text text, notiz text, anker text, zeile int, ereignis text);
    create table chronik(id text, nr int, jahr int, name text, text text, ereignis text);
    create table vergabe(person text, name text);
    create table abschnitt(nr integer primary key, band text, anker text, ebene int, von int, bis int, text text);
    create virtual table abschnitt_fts using fts5(text, content='abschnitt', content_rowid='nr', tokenize='unicode61 remove_diacritics 0');
    create table fundstelle(id text, band text, anker text, zeile int);
    create table dokument(pfad text, name text, ordner text, dokumentart text, quelle text);
    create table leitfaden(name text, pfad text, zweck text, zeilen int);
    create table leitfaden_abschnitt(nr integer primary key, leitfaden text, anker text, ebene int, von int, bis int, text text);
    create virtual table leitfaden_fts using fts5(text, content='leitfaden_abschnitt', content_rowid='nr', tokenize='unicode61 remove_diacritics 0');
    create table leitfaden_form(leitfaden text, abschnitt text, gegenstand text, form text, ergebnis text);
    create table leitfaden_frage(leitfaden text, gruppe text, frage text);
    create table meta(schluessel text primary key, wert text);""")
    def rein(tab, zeilen):
        zeilen = list(zeilen)
        if zeilen: db.executemany(f"insert into {tab} values({','.join('?' * len(zeilen[0]))})", zeilen)
    rein("ding", sorted(dinge.values())); rein("alias", sorted(alias)); rein("eigenschaft", eig); rein("beziehung", sorted(bez)); rein("verbindung", verb)
    rein("zeitleiste", sorted(S["zeit"], key=lambda x: (x[1], x[3], x[5]))); rein("vergabe", sorted(vergabe))
    ev = {n.lower(): i for i, a, n, _ in dinge.values() if a == "ereignis"}; rein("chronik", [(*c, ev.get(c[3].lower())) for c in S["chronik"]])
    rein("abschnitt", [(k,) + a for k, a in enumerate((a for n in notizen for a in n["abschnitte"]), 1)]); rein("fundstelle", sorted(fund)); rein("dokument", doks)
    lf, la, lform, lfrage = leitfaeden_lesen(); rein("leitfaden", lf); rein("leitfaden_abschnitt", la); rein("leitfaden_form", lform); rein("leitfaden_frage", lfrage)
    db.execute("insert into abschnitt_fts(abschnitt_fts) values('rebuild')"); db.execute("insert into leitfaden_fts(leitfaden_fts) values('rebuild')")
    rein("meta", [("gebaut", dt.datetime.now().isoformat(timespec="seconds")), ("quellen", str(len(_quellen()))),
                  ("fehler", json.dumps(fehler, ensure_ascii=False)), ("ohne_volk", json.dumps(sorted(ohne_volk), ensure_ascii=False)), ("tote_links", json.dumps(sorted(set(tot)), ensure_ascii=False))])
    db.execute("create index i_al on alias(name)"); db.execute("create index i_ei on eigenschaft(id)"); db.commit(); db.close(); os.replace(neu, DB)
    if not still: print(f"gebaut: {len(dinge)} Dinge, {len(bez)} Beziehungen, {len(verb)} Verbindungen, {len(S['zeit'])} Einträge der Zeitleiste, {len(fund)} Fundstellen")


def _quellen():
    return [os.path.join(WELT, p) for p, *_ in _notizen()] + sorted(glob.glob(os.path.join(LF, "*.md"))) + [os.path.abspath(__file__)]


_c = None
def verbindung():
    global _c
    if _c is None:
        q = _quellen(); alt = not os.path.exists(DB) or any(os.path.getmtime(x) > os.path.getmtime(DB) for x in q)
        if not alt:
            _c = sqlite3.connect(DB); n = _c.execute("select wert from meta where schluessel='quellen'").fetchone()
            alt = not n or int(n[0]) != len(q)   # gelöschte Notiz
        if alt: bauen(still=True)
        if _c is None: _c = sqlite3.connect(DB)
        _c.row_factory = sqlite3.Row
    return _c


# ------------------------------------------------------------------ abfragen

def finde(name):
    return [r[0] for r in verbindung().execute("select distinct a.id from alias a join ding d on d.id=a.id where a.name=? order by d.art!='person', a.id", (name.strip().lower(),))]


def name_von(i): return (verbindung().execute("select name from ding where id=?", (i,)).fetchone() or ["?"])[0]


def gruppe(name):
    """Kennungen einer Gruppe samt ihrer zweiten Notiz (Eckdaten in Gruppen/, Lebensweise in Personen/; Beziehung beschrieben_in)."""
    ids = [i for i in finde(name) if i.startswith(f"{KZ}-{PRAEFIX['organisation']}-")]; db = verbindung()
    for i in list(ids):
        ids += [r[0] for r in db.execute("select zu from beziehung where art='beschrieben_in' and von=? union select von from beziehung where art='beschrieben_in' and zu=?", (i, i)) if r[0] not in ids]
    return ids


def ding(i):
    db = verbindung(); r = db.execute("select * from ding where id=?", (i,)).fetchone()
    if not r: return None
    d = dict(r); d["aliase"] = [x[0] for x in db.execute("select name from alias where id=? order by name", (i,))]; d["eigenschaften"] = {}
    for k, v in db.execute("select schluessel, wert from eigenschaft where id=?", (i,)):
        if v not in d["eigenschaften"].setdefault(k, []): d["eigenschaften"][k].append(v)
    d["beziehungen"] = [(a, z, name_von(z)) for a, z in db.execute("select distinct art, zu from beziehung where von=? order by art, zu", (i,))]
    d["rueckwaerts"] = [(a, v, name_von(v)) for a, v in db.execute("select distinct art, von from beziehung where zu=? order by art, von", (i,))]
    d["fundstellen"] = [tuple(x) for x in db.execute("select band, anker, zeile from fundstelle where id=? order by band, zeile", (i,))]
    return d


def verbindungen(a, b=None):
    """[(von, zu, grund)] aus den Abschnitten Beziehungen und Verhältnis, beide Richtungen."""
    db = verbindung(); A = set(finde(a)); X = set(finde(b)) if b else None
    return [(name_von(v), name_von(z), g) for v, z, g in db.execute("select von, zu, grund from verbindung")
            if (v in A and (X is None or z in X)) or (z in A and (X is None or v in X))]


def suche(woerter, band=None, n=10):
    q = " ".join(f'"{w}"' for w in re.findall(r"[\w-]+", woerter))
    if not q: return []
    sql = "select a.band, a.anker, a.von, snippet(abschnitt_fts, 0, '»', '«', ' … ', 18) from abschnitt_fts f join abschnitt a on a.nr=f.rowid where abschnitt_fts match ?"
    return [tuple(r) for r in verbindung().execute(sql + (" and a.band=?" if band else "") + " order by rank limit ?", [q] + ([band] if band else []) + [n])]


def zeitleiste(name=None, von=None, bis=None):
    db = verbindung(); ids = finde(name) if name else []
    notizen = {name_von(i) for i in ids}; wo = {(b, z) for i in ids for b, z in db.execute("select band, zeile from fundstelle where id=?", (i,))}
    return [(j, t, n) for j, t, n, z, e in db.execute("select jahr, text, notiz, zeile, ereignis from zeitleiste order by jahr, notiz, zeile")
            if (von is None or j >= -von) and (bis is None or j <= -bis) and (not name or n in notizen or (n, z) in wo or e in ids)]


def chronik(wort=None):
    """Kriegschronik in ihrer Reihenfolge: [(nr, jahr, name, text)], nach Jahr („20“) oder Wort gefiltert."""
    j = re.fullmatch(r"(\d+)(?:\s*VSY)?", wort or "")
    return [tuple(r) for r in verbindung().execute("select nr, jahr, name, text from chronik order by nr")
            if not wort or (r[1] == -int(j[1]) if j else wort.lower() in f"{r[2]} {r[3]}".lower())]


def lebt(jahr, gr=None):
    """Personen im Jahr <jahr> VSY: [(name, rolle, vermerk)]. Ohne Geburtsjahr gilt jemand als schon geboren."""
    db = verbindung(); g = {v for i in (gruppe(gr) if gr else []) for (v,) in db.execute("select von from beziehung where art='mitglied_von' and zu=?", (i,))}
    out = []
    for i, n in db.execute("select id, name from ding where art='person' order by name"):
        if gr and i not in g: continue
        e = ding(i)["eigenschaften"]; geb, tod = _jahr((e.get("geboren") or [""])[0]), _jahr((e.get("gestorben") or [""])[0])
        if (geb is not None and geb > -jahr) or (tod is not None and tod < -jahr): continue
        out.append((n, (e.get("rolle") or [""])[0], "stirbt in diesem Jahr" if tod == -jahr else ""))
    return out


def name_pruefen(name):
    """(vergeben an, ähnlich klingende Namen) unter allen Namen der Welt."""
    db = verbindung(); w = [x for x in re.findall(r"[\wÀ-ÿ’'-]+", name) if len(x) > 1]
    alle = {}
    for p, x in db.execute("select person, name from vergabe"): alle.setdefault(x, set()).add(name_von(p))
    for n, in db.execute("select name from ding where art not in ('person','ereignis')"): alle.setdefault(_kurz(n), set()).add(n)
    verg = {x: sorted(alle[k]) for x in w + [name] for k in alle if k.lower() == x.lower()}
    aehn = {x: [k for k in difflib.get_close_matches(x, sorted(alle), 6, 0.75) if k.lower() != x.lower()] for x in w}
    return verg, {k: v for k, v in aehn.items() if v}


def leitfaden_suche(woerter, n=10):
    q = " ".join(f'"{w}"' for w in re.findall(r"[\w-]+", woerter))
    return [] if not q else verbindung().execute("select a.leitfaden, a.anker, a.von, snippet(leitfaden_fts, 0, '»', '«', ' … ', 18) from leitfaden_fts f "
                                                 "join leitfaden_abschnitt a on a.nr=f.rowid where leitfaden_fts match ? order by rank limit ?", (q, n)).fetchall()


def formen(typ): return verbindung().execute("select leitfaden, gegenstand, form, ergebnis from leitfaden_form where lower(leitfaden) like ? order by rowid", (f"%{typ.lower()}%",)).fetchall()
def checkliste(typ): return verbindung().execute("select leitfaden, gruppe, frage from leitfaden_frage where lower(leitfaden) like ? order by rowid", (f"%{typ.lower()}%",)).fetchall()


def dokumentart(name):
    r = verbindung().execute("select dokumentart from dokument where name=? or pfad=?", (name, name)).fetchone(); return r[0] if r else None


# ------------------------------------------------------------------ Prüfungen (nur melden, nie ändern)

def pruefen():
    """Widersprüche zwischen den Notizen: Lebensdaten, Status, Jahre desselben Ereignisses, Kopf gegen Steckbrief und Tabelle."""
    db = verbindung(); out = []
    for i, n, notiz in db.execute("select id, name, notiz from ding where art='person' order by name").fetchall():
        e = ding(i)["eigenschaften"]; w = lambda k: (e.get(k) or [""])[0]
        geb, tod, st = _jahr(w("geboren")), _jahr(w("gestorben")), w("status")
        if geb is not None and tod is not None and geb > tod: out.append(f"{n}: geboren {_zeit(geb)}, gestorben {_zeit(tod)}")
        if st.startswith("tot") and tod is not None and _jahr(st) != tod: out.append(f"{n}: Status „{st}“, Steckbrief gestorben {_zeit(tod)}")
        if st.startswith("tot") and tod is None: out.append(f"{n}: Status „{st}“, aber kein Todesjahr im Steckbrief")
        if st.startswith("überlebt den Krieg") and tod is not None and tod < -19: out.append(f"{n}: Status „{st}“, Steckbrief gestorben {_zeit(tod)}")
        for m, in db.execute("select zu from beziehung where von=? and art='schueler_von'", (i,)):
            if (i, ) in db.execute("select zu from beziehung where von=? and art='schueler_von'", (m,)).fetchall(): out.append(f"{n} und {name_von(m)}: gegenseitig Schüler")
    jahre = {}
    for nz, t, j in db.execute("select notiz, text, jahr from zeitleiste"):
        k = t.split(":")[0]
        if EREIGNIS.search(k):
            v = re.sub(r"\s*\([^)]*\)$", "", k)
            if re.fullmatch(r"(?:Erste|Zweite|Dritte)?\s*Schlacht", v): v += f" von {_kurz(nz)}"
            jahre.setdefault(v, {}).setdefault(j, set()).add(nz)
    for k, v in sorted(jahre.items()):
        if len(v) > 1: out.append(f"{k}: verschiedene Jahre – " + ", ".join(f"{_zeit(j)} ({', '.join(sorted(q))})" for j, q in sorted(v.items())))
    for n, j, i in db.execute("select name, jahr, ereignis from chronik where ereignis is not null order by nr").fetchall():
        z = _jahr((ding(i)["eigenschaften"].get("zeit") or [""])[0])
        if z is not None and z != j: out.append(f"{n}: Kriegschronik {_zeit(j)}, Planetennotiz {_zeit(z)}")
    for pfad, name, ordner, text in _notizen():
        fm = _frontmatter(text); fs = lambda k: _klar(fm.get(k) if isinstance(fm.get(k), str) else "")
        paare = [("spezies", "Spezies", r"^> \*\*Spezies:\*\*\s*(.*?)\s*$"), ("heimat", "Heimat", r"^> \*\*Heimat:\*\*\s*(.*?)\s*$")] if ordner == "Charaktere" else \
                [("region", "Region", r"^\| Region \| (.*?) \|$"), ("hauptstadt", "Hauptstadt", r"^\| Hauptstadt \| (.*?) \|$")] if ordner == "Planeten" else \
                [("laenge", "Länge", r"^\| Länge \| (.*?) \|$")] if ordner == "Raumschiffe" else \
                [("heimat", "Heimat", r"^\| Heimat \| (.*?) \|$"), ("region", "Region", r"^\| Region \| (.*?) \|$")] if ordner == "Völker" else []
        for k, was, mu in paare:
            m = re.search(mu, text, re.M); a, b = fs(k), _klar(m[1]) if m else ""
            if a and b and _kurz(a) != _kurz(b): out.append(f"{name}: {was} im Kopf „{a}“, im Text „{b}“")
    return out


def selbst():
    """Datenbankprüfung nach Leitfaden, Abschnitt 7: [(F oder H, Teil, Text)]. Die Teile 5, 7, 8 und 9 (Geschichte, Adressen, Karten,
    Pläne) entfallen, solange es in dieser Welt keine Kapitel, Adressen und Pläne gibt."""
    db = verbindung(); out = []; F = lambda t, x: out.append(("F", t, x)); H = lambda t, x: out.append(("H", t, x))
    ids = {r[0] for r in db.execute("select id from ding")}; meta = dict(db.execute("select schluessel, wert from meta").fetchall())
    T = "1 Links"
    for v, a, z in db.execute("select von, art, zu from beziehung union all select von, 'verbindung', zu from verbindung"):
        for i in (v, z):
            if i not in ids: F(T, f"Beziehung {a}: {i} gibt es nicht")
    for tab in ("eigenschaft", "alias", "fundstelle"):
        for i, in db.execute(f"select distinct id from {tab}"):
            if i not in ids: F(T, f"{tab}: Kennung {i} gibt es nicht")
    ab = {tuple(r) for r in db.execute("select band, anker from abschnitt")}
    for b, a in db.execute("select distinct band, anker from fundstelle"):
        if (b, a) not in ab: F(T, f"Fundstelle [[{b}#{a}]]: Abschnitt gibt es nicht")
    for n, l in json.loads(meta["tote_links"]): F(T, f"[[{n}]]: Link [[{l}]] zeigt auf keine Notiz dieser Welt")
    werte = list(json.loads(_lies(IDS))["ids"].values()) + [x["id"] for x in json.loads(_lies(PIDS))["personen"]]
    for i in sorted({x for x in werte if werte.count(x) > 1}): F(T, f"Kennung {i} doppelt vergeben")
    T = "2 Werkzeuge"
    for x in json.loads(meta["fehler"]): F(T, f"Beim Bauen: {x}")
    gelesen = {r[0] for r in db.execute("select notiz from ding where art not in ('region','ereignis')")}
    for pfad, name, ordner, _ in _notizen():
        if name not in gelesen and name not in (HUB, CHRONIK): F(T, f"{pfad}: keine Lesestelle liest die Notiz")
    for t, in db.execute("select name from sqlite_master where type='table'").fetchall():
        if not t.startswith(FTS) and not db.execute(f'select count(*) from "{t}"').fetchone()[0]: F(T, f"Tabelle {t} ist leer")
    readme, code = _lies(os.path.join(CODE, "README.md")), _lies(os.path.abspath(__file__))
    bc = set(re.findall(r'b == "(\w+)"', code)); br = set(re.findall(r"weltdb\.py (\w+)", readme))
    for b in sorted(br - bc): F(T, f"README nennt `weltdb.py {b}`, den Befehl gibt es nicht")
    for b in sorted(bc - br): F(T, f"Befehl `weltdb.py {b}` steht nicht in der README")
    for t, in db.execute("select name from sqlite_master where type='table'").fetchall():
        if not t.startswith(FTS) and f"`{t}`" not in readme: F(T, f"Tabelle {t} steht nicht in der README")
    T = "3 Verknüpfungen"
    for i, n in db.execute("select id, name from ding d where art='person' and not exists(select 1 from verbindung v where v.von=d.id)"): H(T, f"Person {n}: keine Beziehung gelesen")
    for i, n in db.execute("select id, name from ding d where art='ereignis' and not exists(select 1 from beziehung b where b.von=d.id and b.art='geschah_an')"): H(T, f"Ereignis {n}: kein Ort")
    for n, x in json.loads(meta["ohne_volk"]): H(T, f"Person {n}: Spezies „{x}“ hat keine Notiz unter Völker")
    if db.execute("select 1 from chronik").fetchone():
        for n, in db.execute("select name from ding where art='ereignis' and id not in (select ereignis from chronik where ereignis is not null) order by name"): H(T, f"Ereignis {n}: fehlt in der [[{CHRONIK}]]")
    T = "4 Vollständigkeit"
    hub = set(_links(next((t for _, n, _, t in _notizen() if n == HUB), "")))
    for pfad, name, ordner, text in _notizen():
        if name != HUB and name not in hub: H(T, f"[[{name}]] fehlt auf der Startseite")
        if ordner in LESEN and "\n## Quellen\n" not in text: H(T, f"[[{name}]]: kein Abschnitt „Quellen“")
    for pfad, da in db.execute("select pfad, dokumentart from dokument"):
        if not da: H(T, f"Dokument {pfad}: ohne Eigenschaft dokumentart")
        elif da not in ARTEN: H(T, f"Dokument {pfad}: dokumentart „{da}“ gibt es nicht")
    T = "6 Namen"
    voll = {}
    for i, a, n in db.execute("select id, art, name from ding where art in ('person','planet','schiff','station')"): voll.setdefault(_kurz(n).lower(), []).append(n)
    for k, v in sorted(voll.items()):
        if len(v) > 1: H(T, f"Name doppelt: {', '.join(v)}")
    return out


def selbst_bericht(pfad=None):
    erg = selbst(); h = dt.date.today().isoformat(); teile = ["1 Links", "2 Werkzeuge", "3 Verknüpfungen", "4 Vollständigkeit", "6 Namen"]
    z = ["---", "typ: pruefbericht", "dokumentart: arbeit", f'welt: "[[{HUB}]]"', f"datum: {h}", "tags: [pruefbericht, datenbank]", "---", f"# Datenbankprüfung {HUB} ({h})", "",
         "| Teil | Fehler | Hinweise |", "|---|---|---|"]
    z += [f"| {t} | {sum(x[:2] == ('F', t) for x in erg)} | {sum(x[:2] == ('H', t) for x in erg)} |" for t in teile]
    for t in teile:
        e = sorted(x for x in erg if x[1] == t)
        if e: z += ["", f"## {t}", ""] + [f"- {'**Fehler** · ' if s == 'F' else ''}{x}" for s, _, x in e]
    txt = "\n".join(z) + "\n"
    if pfad:
        with open(pfad, "w", encoding="utf-8") as f: f.write(txt)
    return txt, sum(x[0] == "F" for x in erg), sum(x[0] == "H" for x in erg)


# ------------------------------------------------------------------ Befehle

def _drucke(i):
    d = ding(i); print(f"{d['id']} · {d['art']} · {d['name']}" + (f" · Notiz [[{d['notiz']}]]" if d["notiz"] != d["name"] else ""))
    al = [a for a in d["aliase"] if a not in (d["name"].lower(), i.lower())]
    if al: print("  Namen:", ", ".join(al))
    for k, v in d["eigenschaften"].items(): print(f"  {k}: {' · '.join(v)[:220]}")
    for a, z, n in d["beziehungen"]: print(f"  → {a}: {n} ({z})")
    for a, v, n in d["rueckwaerts"][:30]: print(f"  ← {a}: {n} ({v})")
    if len(d["rueckwaerts"]) > 30: print(f"  ← … {len(d['rueckwaerts']) - 30} weitere")
    if d["art"] in ("person", "organisation"):
        for v, z, g in verbindungen(i): print(f"  {v} ⇒ {z}: {g}")
    b = {}
    for x, _, _ in d["fundstellen"]: b[x] = b.get(x, 0) + 1
    print(f"  Fundstellen: {len(d['fundstellen'])} in {len(b)} Notizen: " + " · ".join(f"{k} ({n})" for k, n in sorted(b.items(), key=lambda x: (-x[1], x[0]))[:12]))


def haupt(a):
    if not a: print(__doc__); return 0
    b, rest, opt, k = a[0], [], {}, 1
    while k < len(a):
        if a[k].startswith("-") and k + 1 < len(a): opt[a[k].lstrip("-")] = a[k + 1]; k += 2
        else: rest.append(a[k]); k += 1
    wort = " ".join(rest); zahl = lambda x: int(re.search(r"\d+", opt[x])[0]) if x in opt else None
    if b == "bauen": bauen()
    elif b == "ding":
        i_ = finde(wort)
        for i in i_: _drucke(i)
        if not i_: print("nichts gefunden")
    elif b == "wer":
        for i in finde(wort) or [None]: print(f"{i} · {ding(i)['art']} · {ding(i)['name']}" if i else "nichts gefunden")
    elif b == "suche":
        for n, an, z, s in suche(wort, opt.get("notiz"), int(opt.get("n", 10))): print(f"[[{n}#{an}]] (Z. {z}): {s.replace(chr(10), ' ')}")
    elif b == "liste":
        for i, n in verbindung().execute("select id, name from ding where art=? order by name", (wort,)).fetchall():
            e = ding(i)["eigenschaften"]
            if all(any(v.lower() in x.lower() for x in e.get(k, [])) for k, v in opt.items()): print(f"{i} · {n}" + "".join(f" · {k}: {', '.join(e[k])}" for k in opt))
    elif b == "mitglieder":
        ds = [ding(i) for i in gruppe(wort)]
        for art, t in (("fuehrt", "führt"), ("mitglied_von", "gehört dazu")):
            x = sorted({n for d in ds for a_, _, n in d["rueckwaerts"] if a_ == art})
            if x: print(f"{' / '.join(d['name'] for d in ds)}, {t} ({len(x)}): {', '.join(x)}")
        if not ds: print("keine Gruppe gefunden")
    elif b == "verbindung":
        for v, z, g in verbindungen(*rest[:2]) or [(None,) * 3]: print(f"{v} ⇒ {z}: {g}" if v else "keine Beziehung eingetragen")
    elif b == "zeitleiste":
        for j, t, n in zeitleiste(wort or None, zahl("von"), zahl("bis")): print(f"{_zeit(j)} · {t} [[{n}]]")
    elif b == "chronik":
        for nr, j, n, t in chronik(wort or None): print(f"{nr}. {_zeit(j)} · {n}: {t}")
    elif b == "lebt":
        x = lebt(int(re.search(r"\d+", rest[0])[0]), " ".join(r for r in rest[1:] if r != "VSY") or None)
        for n, r, v in x: print(f"{n} · {r}" + (f" · {v}" if v else ""))
        print(f"{len(x)} Personen")
    elif b == "name":
        v, ae = name_pruefen(wort)
        for x, w in v.items(): print(f"vergeben: {x} – {', '.join(w)}")
        for x, w in ae.items(): print(f"ähnlich zu {x}: {', '.join(w)}")
        if not v: print(f"frei: {wort}" + (" (auf ähnliche Namen achten)" if ae else ""))
    elif b == "umbenennen": print("übertragen" if umbenennen(rest[0], rest[1], rest[2]) else "nicht möglich: alter Name unbekannt oder neuer schon vergeben")
    elif b == "leitfaden":
        for l, an, z, s in leitfaden_suche(wort): print(f"[[{l}#{an}]] (Z. {z}): {s.replace(chr(10), ' ')}")
    elif b == "formen":
        for l, g, f, e in formen(wort): print(f"{l} · {g}: {f} → {e}")
    elif b == "checkliste":
        for l, g, f in checkliste(wort): print(f"{l} · {g}: {f}")
    elif b == "dokumentart":
        if wort: print(dokumentart(wort) or "unbekannt")
        else:
            for d, n in verbindung().execute("select coalesce(dokumentart,'(ohne)'), count(*) from dokument group by 1 order by 2 desc"): print(f"{d}: {n}")
    elif b == "pruefen":
        x = pruefen(); print(f"{len(x)} Befunde"); print("\n".join("- " + y for y in x))
    elif b == "selbst":
        t, f, h = selbst_bericht(opt.get("bericht")); print(t if "bericht" not in opt else f"geschrieben: {opt['bericht']}"); print(f"{f} Fehler, {h} Hinweise"); return 1 if f else 0
    elif b == "stand":
        db = verbindung()
        for t in ("ding", "alias", "eigenschaft", "beziehung", "verbindung", "zeitleiste", "abschnitt", "fundstelle"): print(t, db.execute(f"select count(*) from {t}").fetchone()[0])
        for art, n in db.execute("select art, count(*) from ding group by art order by 2 desc"): print(f"  {art}: {n}")
        print("gebaut:", db.execute("select wert from meta where schluessel='gebaut'").fetchone()[0])
    else: print(f"Unbekannter Befehl: {b}"); return 2
    return 0


if __name__ == "__main__": sys.exit(haupt(sys.argv[1:]))
