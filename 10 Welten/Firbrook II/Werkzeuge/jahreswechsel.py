#!/usr/bin/env python3
"""Jahreswechsel per Knopf (Simon, 25.12.2026: „Den Jahreswechsel würde ich irgendwann mitten im Jahr machen, nicht am 1.1.
wenn die Leute kein festen Geburtstag haben“).

Die Bände nennen Alter im Bezugsjahr (welt_jahr.json, jetzt 2026). Der Wechsel geschieht jedes Jahr am Stichtag 1. Juli
(Simon, 25.12.2026: „Irgendwo im Jahr werden automatisch alle ohne festes Geburtsdatum automatisch älter“, Stichtag „1. Juli“):
pflege.py ruft das Werkzeug von selbst auf, sobald der Erzählstand der Welt den 1. Juli nach dem Bezugsjahr erreicht. Dann gilt:
  - Personen ohne festes Geburtsdatum: Alter + 1 (je Jahr Abstand), weil ihr Geburtstag irgendwann im Jahr liegt.
  - Personen mit festem Geburtsdatum (Vollprofil, Kurzprofil, „geboren 16. August 1978“): genaues Alter am Stichtag.
  - Verstorbene, historische Personen, Geschichten (erzählte Kapitel) und Chroniken bleiben, wie sie sind: sie erzählen
    Vergangenes.

Geändert werden, je Person mit ganzem Namen: „Name (27)“ (auch „**Name (27), …**“ und Tabellenzeilen), „**Name**, 27“, „**Name** (27)“,
„| Name | 27 |“ (Familientabellen der Vollprofile), im eigenen Abschnitt der Profile „| **Alter** | 27 (geboren …)“ und
„| **Geburtsdatum** | 6. Januar 1999 (27) |“ bzw. „· 27 Jahre“, dazu Dienstjahre „Seit 2019 dabei, 7 Jahre“. Was das Werkzeug nicht sicher ändern kann (Altersspannen und
Median der Verteilungen, Schulklassen, „seit 30 Jahren“, Jahreszahlen der Werkzeuge), steht im Bericht zum Ansehen.

  python3 jahreswechsel.py --stichtag 2027-07-01            zeigt, was sich ändern würde (Bericht in 00 Inbox)
  python3 jahreswechsel.py --stichtag 2027-07-01 --schreiben ändert die Bände und setzt das Bezugsjahr
Von Hand nur zum Ansehen (ohne --schreiben); geschrieben wird es von pflege.py am Stichtag.
"""
import datetime as dt, glob, json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.normpath(os.path.join(HIER, ".."))
VAULT = os.path.normpath(os.path.join(WELT, "..", ".."))
JAHR_DATEI = os.path.join(HIER, "welt_jahr.json")
ORDNER = ("Bände", "Erzählgrundlagen", "Garderobe")
NICHT = re.compile(r"^(Chronik_|Nachrichtenprotokoll_|Wetterchronik_|Einsatzchronik_|Vorbildband|Geschichtsbuch|Gesellschaftsstruktur)")
BERICHT = os.path.join(VAULT, "00 Inbox", "Jahreswechsel Firbrook II.md")


def stichtag_im_jahr():
    """Der feste Stichtag (Simon, 25.12.2026: 1. Juli) als (Monat, Tag)."""
    try: m, t = json.load(open(JAHR_DATEI, encoding="utf-8")).get("stichtag", "07-01").split("-")
    except Exception: m, t = "07", "01"
    return int(m), int(t)


def faellig(heute):
    """Der nächste Stichtag nach dem Bezugsjahr, wenn er erreicht ist, sonst None."""
    m, t = stichtag_im_jahr(); st = dt.date(bezugsjahr() + 1, m, t)
    return st if heute >= st else None


def bezugsjahr():
    try: return json.load(open(JAHR_DATEI, encoding="utf-8"))["bezugsjahr"]
    except Exception: return 2026


def personen():
    """{name: (pid, alter, geburtsdatum|None)} lebender Personen der Gegenwart."""
    sys.path.insert(0, HIER)
    import weltdb
    db = weltdb.verbindung(); geb = weltdb.geburtstage(); out = {}
    for pid, n, a in db.execute("""select d.id, d.name, e.wert from ding d join eigenschaft e on e.id=d.id and e.schluessel='alter'
                                    where d.art='person' and not exists(select 1 from eigenschaft x where x.id=d.id and x.schluessel='gestorben')"""):
        if str(a).isdigit(): out[n] = (pid, int(a), geb.get(pid))
    return out


def neues_alter(alt, geb, stichtag, jahre):
    if geb: return stichtag.year - geb.year - ((stichtag.month, stichtag.day) < (geb.month, geb.day))
    return alt + jahre


def lauf(stichtag, schreiben=False):
    alt_jahr = bezugsjahr(); jahre = stichtag.year - alt_jahr
    if jahre <= 0: raise SystemExit(f"Stichtag {stichtag} liegt nicht nach dem Bezugsjahr {alt_jahr}")
    P = personen()
    neu = {n: neues_alter(a, g, stichtag, jahre) for n, (_, a, g) in P.items()}
    namen = sorted(P, key=lambda x: (-len(x), x))
    rx_namen = "|".join(re.escape(n) for n in namen)
    geaendert, ansehen = {}, []
    for o in ORDNER:
        for f in sorted(glob.glob(os.path.join(WELT, o, "*.md"))):
            band = os.path.basename(f)[:-3]
            if NICHT.match(band): continue
            t = open(f, encoding="utf-8").read(); zeilen = t.split("\n"); n_aend = 0; wer = None
            for i, z in enumerate(zeilen):
                h = re.match(r"^#{2,3}\s+(?:[IVX]+ · )?(.+?)\s*$", z)
                if h:
                    k = re.sub(r"\s*\(.*\)$", "", h[1]).strip()
                    if k in P: wer = k
                    elif z.startswith("## "): wer = None
                if band.startswith("Vollprofil_") and not wer:
                    m = re.match(r"^# Vollprofil (.+)", z)
                    if m and m[1].strip() in P: wer = m[1].strip()
                z0 = z
                if not namen: continue

                def ers(m, gruppe_name, gruppe_alter):
                    n_, a_ = m[gruppe_name], int(m[gruppe_alter])
                    if n_ in P and a_ == P[n_][1] and neu[n_] != a_:
                        return m[0][:m.start(gruppe_alter) - m.start()] + str(neu[n_]) + m[0][m.end(gruppe_alter) - m.start():]
                    return m[0]
                z = re.sub(r"(?P<n>" + rx_namen + r") \((?P<a>\d{1,3})\)", lambda m: ers(m, "n", "a"), z)
                z = re.sub(r"\*\*(?P<n>" + rx_namen + r")\*\*, (?P<a>\d{1,3})\b", lambda m: ers(m, "n", "a"), z)
                z = re.sub(r"\*\*(?P<n>" + rx_namen + r")\*\* \((?P<a>\d{1,3})\)", lambda m: ers(m, "n", "a"), z)   # „**Ewan Kincaid** (27)“
                # Dienstjahre: „Seit 2019 dabei, 7 Jahre“ → Jahre bis zum neuen Bezugsjahr
                z = re.sub(r"([Ss]eit (\d{4})(?: dabei)?, )(\d{1,2})( Jahre)",
                           lambda m: f"{m[1]}{stichtag.year - int(m[2])}{m[4]}" if int(m[3]) == alt_jahr - int(m[2]) else m[0], z)
                z = re.sub(r"^\| (?:\*\*)?(?P<n>" + rx_namen + r")(?:\*\*)? \| (?P<a>\d{1,3}) \|", lambda m: ers(m, "n", "a"), z)
                if wer and wer in P and neu[wer] != P[wer][1]:
                    z = re.sub(r"^(\|\s*\*\*Alter\*\*\s*\|\s*)" + str(P[wer][1]) + r"\b", lambda m: m[1] + str(neu[wer]), z)
                    z = re.sub(r"^(\|\s*\*\*Geburtsdatum\*\*\s*\|[^|]*?\()" + str(P[wer][1]) + r"\)", lambda m: m[1] + str(neu[wer]) + ")", z)
                    z = re.sub(r"^(\|\s*\*\*Geburtsdatum\*\*\s*\|[^|]*?· )" + str(P[wer][1]) + r" Jahre", lambda m: m[1] + str(neu[wer]) + " Jahre", z)
                if z != z0: zeilen[i] = z; n_aend += 1
                if re.search(r"Alter von \d+ bis \d+|Median|\d+\. Klasse|Klasse \d+|seit \d+ Jahren|\b" + str(alt_jahr) + r"\b(?! ?[–-])", z0) and not z0.startswith("|---"):
                    if re.search(r"Alter von \d+ bis \d+|Median|Klasse", z0):
                        ansehen.append(f"{os.path.relpath(f, WELT)}, Zeile {i + 1}: {re.sub(r'\\s+', ' ', z0.strip())[:160]}")
            if n_aend:
                geaendert[os.path.relpath(f, WELT)] = n_aend
                if schreiben: open(f, "w", encoding="utf-8").write("\n".join(zeilen))
    werkzeuge = []
    for f in sorted(glob.glob(os.path.join(HIER, "*.py"))):
        for i, z in enumerate(open(f, encoding="utf-8").read().split("\n"), 1):
            if re.search(r"\b" + str(alt_jahr) + r"\s+[-−]\s+|\s[-−]\s+" + str(alt_jahr) + r"\b|BEZUGSJAHR\s*=\s*" + str(alt_jahr), z) and not z.lstrip().startswith("#"):
                werkzeuge.append(f"Werkzeuge/{os.path.basename(f)}, Zeile {i}: {z.strip()[:140]}")
    if schreiben:
        d = {}
        try: d = json.load(open(JAHR_DATEI, encoding="utf-8"))
        except Exception: pass
        d.update({"bezugsjahr": stichtag.year, "letzter_wechsel": stichtag.isoformat(), "vorher": alt_jahr})
        d.setdefault("stichtag", "07-01")
        json.dump(d, open(JAHR_DATEI, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    mit_geb = sorted(n for n, (_, a, g) in P.items() if g and neu[n] != a + jahre)
    z = ["---", "dokumentart: arbeit", "---", f"# Jahreswechsel Firbrook II {alt_jahr} → {stichtag.year}", "",
         f"*Stichtag {stichtag:%d.%m.%Y}. {'Geschrieben' if schreiben else 'Probe, nichts geändert'}. Erzeugt von `Werkzeuge/jahreswechsel.py`.*", "",
         f"**{sum(1 for n in P if neu[n] != P[n][1])} Personen** älter, {sum(geaendert.values())} Zeilen in {len(geaendert)} Dateien. "
         f"Mit festem Geburtstag nach dem Stichtag (noch nicht älter): {', '.join(mit_geb) or 'keine'}.", "",
         "## Dateien", ""] + [f"- {d}: {k} Zeilen" for d, k in sorted(geaendert.items())] + ["", "## Von Hand ansehen", ""] + \
        [f"- {x}" for x in ansehen] + ["", "## Werkzeuge mit dem Bezugsjahr", ""] + [f"- {x}" for x in werkzeuge] + [""]
    os.makedirs(os.path.dirname(BERICHT), exist_ok=True)
    open(BERICHT, "w", encoding="utf-8").write("\n".join(z))
    return P, neu, geaendert, ansehen, werkzeuge


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--stichtag" not in a: print(__doc__); sys.exit(1)
    st = dt.date.fromisoformat(a[a.index("--stichtag") + 1])
    P, neu, g, an, wz = lauf(st, "--schreiben" in a)
    print(f"{sum(1 for n in P if neu[n] != P[n][1])} Personen älter, {sum(g.values())} Zeilen in {len(g)} Dateien; "
          f"{len(an)} Stellen von Hand, {len(wz)} Werkzeugstellen → 00 Inbox/Jahreswechsel Firbrook II.md")
