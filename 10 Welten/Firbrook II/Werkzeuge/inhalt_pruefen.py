#!/usr/bin/env python3
"""Inhaltliche Prüfungen (Simon, 25.12.2026, Punkt 7: „Beruf und Alter“, „Ämter in der Geschichte“, „Wer gleichzeitig wo
sein muss“). Nur Hinweise; geändert wird nichts. Was das Ausnahmenregister deckt (weltdb.gedeckt), fällt weg.

1. Beruf und Alter: Alter einer lebenden Person unter dem frühesten Alter, in dem man den Beruf nach deutscher Ausbildung
   haben kann (Quellen: Approbationsordnung, NotSanG § 5 und Träger, HwO § 49; Stand der Recherche 25.12.2026):
     Chef-/Oberarzt 33 · Ärztin, Arzt, Zahn-, Tier-, Haus-, Kinderarzt 25 · Assistenzarzt 24 · Apotheke 23 ·
     Lehrer, Rektor 25 · Pfarrer 26 · Richter, Anwalt, Notar 25 · Notfallsanitäter 20 · Pflegefachkraft, Hebamme 19 ·
     Polizeikommissar 21 · Meister im Handwerk 20 (Feuerwehrdienstgrade, Haus- und Bürgermeister zählen nicht).
   „in Ausbildung“, „Studentin“, „Azubi“ zählen nicht.
2. Ämter in der Geschichte: aus den datierten Zeilen der Bände (Zeitleisten „| **1632** | …“ und „- **1632 · …**“) die
   Belege „Titel Name“ (Fürst, Abt, Bischof, Bürgermeister, Komtur, Prior, Kastellan). Hinweis, wenn zwei verschiedene
   Inhaber desselben Amts im selben Jahr belegt sind, wenn ein Inhaber nach seinem Nachfolger wieder belegt ist, wenn
   einer über mehr als 60 Jahre belegt ist oder nach seinem Tod („X stirbt“, „Tod des X“) noch belegt ist.
3. Wer gleichzeitig wo sein muss: persönliche Terminkalender der Hauptfiguren (termin_tag); zwei laufende Termine mit
   Uhrzeit am selben Tag ab dem Erzählstand, die sich überschneiden. Termine aus dem „Jahreslauf“ (Feste, Stände,
   Absicherungen; nicht eigene Rennen, Spiele oder der eigene Betrieb) zählen nicht: Dort macht man mit, wird aber nicht gebraucht (Simon, 25.12.2026). „ab 19 Uhr“ ohne Ende gilt als zwei Stunden. Steht im Termin schon, wer ihn
   übernimmt („läuft mit“, „Aushilfe“, „Vertretung“, „übernimmt“), zählt er nicht.

Aufruf im Ordner Werkzeuge: python3 inhalt_pruefen.py [--schreiben]   (schreibt „00 Inbox/Inhalt Firbrook II.md“)
"""
import collections, datetime as dt, glob, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import weltdb

VAULT = os.path.normpath(os.path.join(HIER, "..", "..", ".."))
B = os.path.join(HIER, "..", "Bände")
LISTE = os.path.join(VAULT, "00 Inbox", "Inhalt Firbrook II.md")

BERUF = [   # (Muster, Mindestalter, Begründung) – erste passende Zeile gilt
    (r"Chefärzt|Oberärzt", 33, "Facharzt nach Approbation (etwa 24–25) und 5–6 Jahren Weiterbildung, dazu Erfahrung"),
    (r"Assistenzärzt", 24, "Approbation frühestens mit etwa 24"),
    (r"Fachärzt|Hausärzt|Kinderärzt|Zahnärzt|Tierärzt|Notärzt|\bÄrztin\b|\bArzt\b|Dr\. med\.", 25, "Medizinstudium 6 Jahre 3 Monate nach dem Abitur"),
    (r"Apotheker", 23, "Pharmaziestudium 4 Jahre und 1 Jahr Praktikum"),
    (r"Lehrer(in)?\b|Studienrät|Rektor(in)?\b", 25, "Lehramtsstudium und Referendariat"),
    (r"Pfarrer(in)?\b|Pastor(in)?\b", 26, "Theologiestudium und Vikariat"),
    (r"Richter(in)?\b|Staatsanwält|Rechtsanwält|Notar(in)?\b", 25, "Jurastudium und Referendariat"),
    (r"Polizeikommissar|Kriminalkommissar", 21, "Studium im gehobenen Dienst, 3 Jahre"),
    (r"Notfallsanitäter", 20, "Ausbildung 3 Jahre (NotSanG § 5), Beginn bei vielen Trägern mit 18"),
    (r"Pflegefachkraft|Pflegefachfrau|Pflegefachmann|Krankenschwester|Krankenpfleger|Hebamme", 19, "Ausbildung 3 Jahre"),
    (r"\b(?!Haus|Bürger|Lösch|Brand|Oberbrand|Hauptbrand|Ober|Haupt|Wacht|Kapell|Platz|Bahnhofs|Zug|Rotten|Wehr)[A-ZÄÖÜ][a-zäöüß-]*meister(in)?\b", 20,
     "Gesellenprüfung nach 3 Jahren Lehre, danach Meisterschule (HwO § 49)"),
]
LERNT = re.compile(r"(?i)in Ausbildung|Auszubildend|Azubi|Student|studiert|Praktikant|Schüler|Anwärter|Referendar|Vikar")


def beruf_und_alter(c):
    out = []
    for i, n, a, r in c.execute("""select d.id, d.name, e.wert, r.wert from ding d join eigenschaft e on e.id=d.id and e.schluessel='alter'
                                    join eigenschaft r on r.id=d.id and r.schluessel='rolle' where d.art='person' order by d.name"""):
        try: a = int(a)
        except (TypeError, ValueError): continue
        teile = [t.strip() for t in re.split(r"[;.]", r or "") if t.strip()]
        for t in teile:
            if LERNT.search(t): continue
            for m_, mi, g in BERUF:
                mm = re.search(m_, t)
                if mm:
                    if a < mi: out.append(f"{n} ({a}): „{t[:60]}“ – frühestens mit etwa {mi} ({g})")
                    break
    return out


TIT = r"(Fürst|Fürstin|Abt|Äbtissin|Bischof|Bischöfin|Komtur|Prior|Priorin|Bürgermeister|Bürgermeisterin|Kastellan|Kastellanin)"
NORM = {"Fürstin": "Fürst", "Äbtissin": "Abt", "Bischöfin": "Bischof", "Priorin": "Prior", "Bürgermeisterin": "Bürgermeister", "Kastellanin": "Kastellan"}
DATIERT = [re.compile(r"^\|\s*\**(?:um |ab |nach |vor |seit |bis )?(\d{3,4})(?:[–-]\d{2,4})?\**\s*\|(.*)$"),
           re.compile(r"^\s*-\s*\*\*(?:um |ab |nach |vor |seit |bis )?(\d{3,4})(?:[–-]\d{2,4})?\s*·(.*)$")]


def aemter():
    bel = collections.defaultdict(set); tod = {}; quelle = collections.defaultdict(set)
    for f in sorted(glob.glob(os.path.join(B, "*.md"))):
        if os.path.basename(f).startswith("Vorbild"): continue
        band = os.path.basename(f)[:-3]
        for z in open(f, encoding="utf-8"):
            for R in DATIERT:
                m = R.match(z)
                if not m: continue
                j = int(m[1])
                if not 400 <= j <= 2100: break
                for mm in re.finditer(TIT + r"\s+\**([A-ZÄÖÜ][\w'’-]+)", m[2]):
                    k = (NORM.get(mm[1], mm[1]), mm[2]); bel[k].add(j); quelle[k].add(band)
                for mm in re.finditer(r"\b([A-ZÄÖÜ][\w'’-]+) stirbt|\bTod (?:des|der) (?:Fürsten |Fürstin |Abtes |Bischofs )?([A-ZÄÖÜ][\w'’-]+)", m[2]):
                    n = mm[1] or mm[2]; tod[n] = min(tod.get(n, j), j)
                break
    out = []
    nach_amt = collections.defaultdict(list)
    for (amt, n), js in bel.items(): nach_amt[amt].append((min(js), max(js), n, sorted(js)))
    for amt, ps in nach_amt.items():
        ps.sort()
        for a in ps:
            if a[1] - a[0] > 60: out.append(f"{amt} {a[2]}: über {a[1] - a[0]} Jahre belegt ({a[0]}–{a[1]})")
            if a[2] in tod and a[1] > tod[a[2]]: out.append(f"{amt} {a[2]}: stirbt {tod[a[2]]}, noch {a[1]} belegt")
            for b in ps:
                if b[2] == a[2]: continue
                gleich = set(a[3]) & set(b[3])
                if gleich and a[2] < b[2]: out.append(f"{amt}: {a[2]} und {b[2]} beide {min(gleich)} belegt")
                if a[0] < b[0] and any(j > b[0] for j in a[3]) and b[1] < max(a[3]):
                    out.append(f"{amt}: {a[2]} ({a[0]}–{a[1]}) ist nach {b[2]} ({b[0]}–{b[1]}) wieder belegt")
    return sorted(set(out))


AB = re.compile(r"ab (\d{1,2})(?::(\d\d))? Uhr")
VERTRETEN = re.compile(r"(?i)läuft mit|Aushilfe|Vertretung|übernimmt|vertritt")


def _spanne(regel, d):
    """(von, bis, offen) für einen Termin am Datum d; Wochenende und „unter der Woche“ getrennt."""
    r = regel
    werk = d.weekday() < 5
    m_w = re.search(r"unter der Woche ab (\d{1,2})(?::(\d\d))? Uhr", r); m_e = re.search(r"[Ww]ochenende\w* ab (\d{1,2})(?::(\d\d))? Uhr", r)
    if werk and m_w: m, offen = m_w, True
    elif not werk and m_e: m, offen = m_e, True
    else:
        s = weltdb.SPANNE.search(r)
        if s:
            von = dt.datetime.combine(d, dt.time(int(s[1]), int(s[2] or 0))); bis = dt.datetime.combine(d, dt.time(int(s[3]) % 24, int(s[4] or 0)))
            return von, (bis if bis > von else bis + dt.timedelta(days=1)), False
        m, offen = AB.search(r), True
        if not m: return None
    von = dt.datetime.combine(d, dt.time(int(m[1]), int(m[2] or 0)))
    return von, von + dt.timedelta(hours=2), offen


EIGEN = re.compile(r"(?i)Rennen|Training|Qualifying|geöffnet|Betriebsferien|Spielzeit|Renningenieur|Medical Car|WEC|Silvesterbereitschaft|letzte Tour|Le Mans|Firestone|Hyperpole|Warm-up|Christvesper|Gottesdienst an Heiligabend|Laute Nacht|Arbeit im Advent|Arbeit an Heiligabend")   # eigene Rennen und Dienste, eigener Betrieb, eigene Spiele bleiben Pflicht


def _jahreslauf():
    """Texte der Termine unter „### Jahreslauf“ je Person im Register der persönlichen Terminkalender. Das sind Feste,
    Stände und Veranstaltungen, bei denen die Person mitmacht, aber nicht gebraucht wird (Simon, 25.12.2026: „muss ja
    nicht jedes Mitglied der Feuerwehr anwesend sein“, „sie ist nicht die einzige vom Hof, die die Stände betreuen kann“)."""
    p = os.path.join(HIER, "..", "Erzählgrundlagen", "Persoenliche_Terminkalender.md")
    out = set(); im = False
    for z in open(p, encoding="utf-8"):
        if z.startswith("### "): im = z.strip() == "### Jahreslauf"; continue
        if z.startswith("## "): im = False; continue
        m = re.match(r"^\*\*.*? — (.+?)\*\*", z)
        if im and m and not EIGEN.search(m[1]): out.add(m[1].strip())
    return out


def gleichzeitig(c):
    """Nur ab dem Erzählstand (Vergangenes ist erzählt oder vorbei) und nur zwischen festen, laufenden Pflichten."""
    out = []
    ab = weltdb.welttag().isoformat() if hasattr(weltdb.welttag(), "isoformat") else str(weltdb.welttag())[:10]
    jl = _jahreslauf()
    for pn in weltdb.SIEBEN:
        ids = weltdb.finde(pn)
        if not ids: continue
        tage = collections.defaultdict(list)
        for i, datum, was in c.execute("""select t.id, t.datum, d.name from termin_tag t join beziehung b on b.von=t.id and b.art='termin_von'
                                          and b.zu=? join ding d on d.id=t.id order by t.datum, t.id""", (ids[0],)):
            e = {k: v for k, v in c.execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('regel','ort','text')", (i,))}
            if datum < ab or e.get("text", was) in jl or was in jl: continue
            s = _spanne(e.get("regel", ""), dt.date.fromisoformat(datum))
            if s: tage[datum].append((s[0], s[1], s[2], e.get("text", was), e.get("ort", ""), e.get("regel", "")))
        paare = collections.defaultdict(list)
        for datum, ts in sorted(tage.items()):
            for x in range(len(ts)):
                for y in range(x + 1, len(ts)):
                    a, b = ts[x], ts[y]
                    if a[3] == b[3] or not (a[0] < b[1] and b[0] < a[1]): continue
                    if VERTRETEN.search(a[3]) or VERTRETEN.search(b[3]): continue
                    k = tuple(sorted([(a[3], a[4], a[5], a[2]), (b[3], b[4], b[5], b[2])]))
                    paare[k].append(datum)
        for (a, b), ds in paare.items():
            offen = " (Ende offen, zwei Stunden angenommen)" if a[3] or b[3] else ""
            out.append(f"{pn}: „{a[0][:50]}“ ({a[2][:60]}, {a[1][:40]}) und „{b[0][:50]}“ ({b[2][:60]}, {b[1][:40]}) "
                       f"überschneiden sich an {len(ds)} Tag{'en' if len(ds) > 1 else ''}, zuerst am {dt.date.fromisoformat(ds[0]):%d.%m.%Y}{offen}")
    return out


def _gedeckt(x):
    """Ausnahmenregister deckt den Hinweis; Ausnahmen zu Namen (Abschnitt „Namen“) zählen hier nicht."""
    return [g for g in weltdb.gedeckt(x) if "Namen" not in g[1]]


def pruefen():
    c = weltdb.verbindung()
    f = {"beruf": beruf_und_alter(c), "aemter": aemter(), "gleichzeitig": gleichzeitig(c)}
    gedeckt = {k: [x for x in v if _gedeckt(x)] for k, v in f.items()}
    return {k: [x for x in v if not _gedeckt(x)] for k, v in f.items()}, gedeckt


def schreiben(f, g):
    z = ["---", "dokumentart: arbeit", "---", "# Inhalt Firbrook II", "",
         f"*Stand {dt.date.today().isoformat()}. Erzeugt von `Werkzeuge/inhalt_pruefen.py` nach jedem Push. Arbeitsliste, kein Kanon. "
         "Was gewollt ist, gehört ins Ausnahmenregister; dann fällt der Hinweis weg.*", ""]
    titel = {"beruf": "Beruf und Alter", "aemter": "Ämter in der Geschichte", "gleichzeitig": "Wer gleichzeitig wo sein muss"}
    for k, t in titel.items():
        z += [f"## {t} ({len(f[k])})", ""] + [f"- {x}" for x in f[k]] + ([f"- *durch das Ausnahmenregister gedeckt: {len(g[k])}*"] if g[k] else []) + [""]
    os.makedirs(os.path.dirname(LISTE), exist_ok=True)
    open(LISTE, "w", encoding="utf-8").write("\n".join(z))


if __name__ == "__main__":
    f, g = pruefen()
    if "--schreiben" in sys.argv: schreiben(f, g)
    print("Inhalt: " + ", ".join(f"{k} {len(v)}" for k, v in f.items()))
    if "--schreiben" not in sys.argv:
        for k, v in f.items():
            print("==", k); print("\n".join("  " + x for x in v))
