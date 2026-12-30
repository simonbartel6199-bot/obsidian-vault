#!/usr/bin/env python3
"""Termine an einem Tag: liest die Regeln im Terminkalender und in den Persönlichen Terminkalendern und rechnet sie für
jedes Datum aus. Liest nur.

Aufrufe im Ordner Werkzeuge:
  python3 termine.py tag 2026-12-24            alle Termine an diesem Tag (öffentlich und die acht)
  python3 termine.py pruefen                   welche Regeln das Werkzeug nicht rechnen kann (zum Nachsehen)

Regelformen: „24. Dezember“, „2. Samstag im Oktober“ (auch „und der Sonntag danach“), „Letzter Sonntag im Monat“,
„2. Wochenende im Juli“, „Samstag vor dem 1. Advent“, „3. Advent“, „Im Advent“, „An den Adventswochenenden“,
„Samstag vor Heiligabend“, Ostern und Pfingsten („Karsamstag“, „Samstag nach Ostern“, „Pfingstmontag“ …),
Wochentage („Dienstags“, „Montag bis Donnerstag“, „Samstags und sonntags“, „Werktags“, „Täglich“), mit Monatsspannen
(„Mai bis September“, „Juli und August“, „Mitte September bis Mitte März“). Was nicht passt, meldet `pruefen`."""
import os, re, sys, datetime as dt

def _zellen(z):
    """Tabellenzeile in Zellen; ein geschützter Strich \\| (Link mit Anzeigetext) trennt nicht."""
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z)]


HIER = os.path.dirname(os.path.abspath(__file__))
ERZ = os.path.join(HIER, "..", "Erzählgrundlagen")
MON = {m: i for i, m in enumerate(["januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september",
                                   "oktober", "november", "dezember"], 1)}
WTG = ["montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag", "sonntag"]
WT = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
ZAHL = {"erste": 1, "ersten": 1, "zweite": 2, "zweiten": 2, "dritte": 3, "dritten": 3, "vierte": 4, "vierten": 4}


def ostern(j):
    a = j % 19; b = j // 100; c = j % 100; d = b // 4; e = b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i = c // 4; k = c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451; mon = (h + l - 7 * m + 114) // 31; tag = (h + l - 7 * m + 114) % 31 + 1
    return dt.date(j, mon, tag)


def advent(j, n=1):
    d = dt.date(j, 12, 24)
    vierter = d - dt.timedelta(days=(d.weekday() + 1) % 7)
    return vierter - dt.timedelta(weeks=4 - n)


def nter(j, m, wt, n):
    d = dt.date(j, m, 1); d += dt.timedelta(days=(wt - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def letzter(j, m, wt):
    d = (dt.date(j, m + 1, 1) if m < 12 else dt.date(j + 1, 1, 1)) - dt.timedelta(days=1)
    return d - dt.timedelta(days=(d.weekday() - wt) % 7)


def wt_von(s):
    for i, w in enumerate(WTG):
        if s.startswith(w): return i
    return None


def bewegliche(j):
    o = ostern(j); D = dt.timedelta
    return {"aschermittwoch": o - D(46), "palmsonntag": o - D(7), "gründonnerstag": o - D(3), "karfreitag": o - D(2),
            "karsamstag": o - D(1), "ostersonntag": o, "ostern": o, "ostermontag": o + D(1), "samstag nach ostern": o + D(6),
            "weißer sonntag": o + D(7), "christi himmelfahrt": o + D(39), "samstag vor pfingsten": o + D(48),
            "sonntag rogate": o + D(35), "rogate": o + D(35), "pfingstsonntag": o + D(49), "pfingsten": o + D(49), "pfingstmontag": o + D(50), "fronleichnam": o + D(60),
            "heiligabend": dt.date(j, 12, 24), "christnacht": dt.date(j, 12, 24), "heilige nacht": dt.date(j, 12, 24),
            "silvester": dt.date(j, 12, 31), "neujahr": dt.date(j, 1, 1)}


_FERIEN = None
def ferien():
    """[(Art, von, bis)] aus der Tabelle Schulferien im Projektblatt Storytelling."""
    global _FERIEN
    if _FERIEN is None:
        _FERIEN = []; t = open(os.path.join(ERZ, "Projektblatt_Storytelling_Firbrook.md"), encoding="utf-8").read()
        i = t.find("### Schulferien")
        for l in t[i:].split("\n")[1:]:
            if l.startswith("## "): break
            c = [x.strip() for x in _zellen(l.strip("|"))]
            if len(c) == 5 and re.match(r"\d{4}/\d{2}", c[0]):
                for art, feld in zip(("sommer", "herbst", "weihnacht", "oster"), c[1:]):
                    m = re.match(r"(\d{2})\.(\d{2})\.(\d{4})?–(\d{2})\.(\d{2})\.(\d{4})", feld)
                    if m:
                        bis = dt.date(int(m[6]), int(m[5]), int(m[4])); von = dt.date(int(m[3] or m[6]), int(m[2]), int(m[1]))
                        _FERIEN.append((art, von, bis))
    return _FERIEN


_FT = {}


def feiertag(d):
    """Name des Feiertags nach der Rahmenfestlegung oder None (Muttertag ist ohnehin Sonntag)."""
    if d.year not in _FT:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import weltdb
            _FT[d.year] = weltdb.feiertage(d.year)
        except Exception:
            _FT[d.year] = {}
    return _FT[d.year].get(d)


_WEIH = {"erster Weihnachtstag", "zweiter Weihnachtstag"}
KIRCHE = {"katholischen": _WEIH | {"Neujahr", "Ostermontag", "Christi Himmelfahrt", "Pfingstmontag", "Fronleichnam", "Allerheiligen"},
          "evangelischen": _WEIH | {"Karfreitag", "Ostermontag", "Christi Himmelfahrt", "Pfingstmontag"},
          "frei": _WEIH | {"Karfreitag", "Ostermontag"}}


_WEC = None


def _wec_reisen():
    """Alle Tage der Einträge „18. bis 29. März 2027 — WEC, …“ in den persönlichen Terminkalendern."""
    global _WEC
    if _WEC is None:
        _WEC = set()
        for _, r, was, _x in lesen("Persoenliche_Terminkalender.md"):
            m = re.match(r"(\d{1,2})\. bis (\d{1,2})\. (\S+) (\d{4})$", r)
            if m and was.startswith("WEC,"):
                a = dt.date(int(m[4]), MON[m[3].lower()], int(m[1]))
                _WEC |= {a + dt.timedelta(days=k) for k in range(int(m[2]) - int(m[1]) + 1)}
    return _WEC


def _wt(d):
    """Wochentag für Wochentagsregeln: an Feiertagen gilt der Sonntag (Themenband Wirtschaft und Handel)."""
    return 6 if feiertag(d) else d.weekday()


def passt(regel, d):
    """True/False, ob die Regel auf das Datum fällt; None, wenn die Regel nicht lesbar ist."""
    r = re.sub(r"\(.*?\)", " ", regel.lower().replace("’", "'")); j = d.year
    # Dienstplan im Takt: „Montag bis Freitag, …, alle vier Wochen ab dem 28.12.2026“ gilt in der Woche (Mo–So) dieses Datums und
    # dann alle vier Wochen; davor nie. Er läuft an Feiertagen weiter, außer es steht „außer an Feiertagen“ dabei.
    # „außer alle vier Wochen ab dem …“ nimmt genau diese Wochen aus. (Seraphina Hudson, 29.12.2026)
    takt = False
    m = re.search(r",?\s*(außer )?alle (zwei|drei|vier|fünf|sechs) wochen ab dem (\d{1,2})\.(\d{1,2})\.(\d{4})", r)
    if m:
        a = dt.date(int(m[5]), int(m[4]), int(m[3])); a -= dt.timedelta(days=a.weekday())
        n = {"zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6}[m[2]]
        drin = d >= a and (d - a).days // 7 % n == 0
        if drin == bool(m[1]): return False
        takt = not m[1]; r = r.replace(m[0], "")
        if takt and "außer an feiertagen" in r:
            if feiertag(d): return False
            r = re.sub(r",?\s*außer an feiertagen", "", r)
    # Kirchen: „Sonntags und an den katholischen Feiertagen“, „… evangelischen Feiertagen“, „Sonntag sowie an Ostern und Weihnachten“
    # (Freie evangelische Gemeinde). Nur echte Sonntage und diese Tage, der 1. Mai zählt nicht mit. (Simon, 30.12.2026)
    m = re.match(r"\s*sonntags? (?:und an den (katholischen|evangelischen) feiertagen|sowie an (?:(ostern) und )?weihnachten)", r)
    if m:
        if d.weekday() != 6 and feiertag(d) not in (KIRCHE[m[1] or "frei"] if m[1] or m[2] else _WEIH): return False
        r = "täglich" + r[m.end():]
    # „24. Dezember, 10 bis 14 Uhr, außer am Sonntag und Montag“: Laden mit Ruhetag (Élianne Beauchamp, 30.12.2026)
    if "außer am sonntag und montag" in r:
        if d.weekday() in (6, 0): return False
        r = re.sub(r",?\s*außer am sonntag und montag", "", r)
    # „Dienstag 10 Uhr, außer während der WEC-Reisen“: nicht an den Tagen der eigenen WEC-Einträge (Fiora Lozano, 30.12.2026)
    if "außer während der wec-reisen" in r:
        if d in _wec_reisen(): return False
        r = re.sub(r",?\s*außer während der wec-reisen", "", r)
    # Monatsspannen
    m = re.search(r"(mitte )?(" + "|".join(MON) + r")\s+(?:bis|und)\s+(mitte )?(" + "|".join(MON) + r")", r)
    if m:
        a, b = MON[m[2]], MON[m[4]]; tag_a = 15 if m[1] else 1
        von = (a, tag_a); bis = (b, 15 if m[3] else 31)
        x = (d.month, d.day)
        drin = von <= x <= bis if von <= bis else (x >= von or x <= bis)
        if not drin: return False
        r = r.replace(m[0], " ")
    # Advent
    a1 = advent(j); a4 = advent(j, 4)
    m = re.search(r"(zwei|drei|einen|ein) sonntage? vor dem 1\. advent", r)
    if m: return d == a1 - dt.timedelta(weeks={"zwei": 2, "drei": 3, "einen": 1, "ein": 1}[m[1]])
    if "außer an heiligabend" in r:
        if d.month == 12 and d.day == 24: return False
        r = r.replace("außer an heiligabend", " ")
    if "in der spielzeit" in r:
        # Spielzeit September bis Juni; spielfrei von Heiligabend bis vor dem ersten Freitag im Februar, an Ostern und Pfingsten
        f = dt.date(j, 2, 1); f += dt.timedelta(days=(4 - f.weekday()) % 7)
        o = ostern(j)
        if d.month in (7, 8) or (d.month == 12 and d.day >= 24) or d < f and d.month <= 2: return False
        if o - dt.timedelta(days=2) <= d <= o + dt.timedelta(days=1) or o + dt.timedelta(days=48) <= d <= o + dt.timedelta(days=50): return False
        r = r.replace("in der spielzeit", " ")
    # „Freitag vor den Rennwochenenden der Tourenwagen“, auch mit „außer am … und vom 24. bis 26.12.“ (Simon Bartel, 30.12.2026)
    m = re.search(r"(außer am )?freitag vor den rennwochenenden (?:des |der )?(cuprennens|cuprennen|tourenwagen|formelserie)( und)?", r)
    if m:
        serie = {"cuprennens": "Cuprennen"}.get(m[2], m[2].capitalize())
        try:
            import motorsport
            drin = any(x["serie"] == serie and d == x["sa"] - dt.timedelta(days=1) for x in motorsport.sitzungen())
        except Exception:
            drin = False
        if not m[1]: return drin
        if drin: return False
        r = r.replace(m[0], "außer" if m[3] else " ")
    # „Sonntag, …, außer an Feiertagen am Montag und Freitag und am 24. und 25.12.“ (Josefine Moulin, 30.12.2026)
    m = re.search(r"außer an feiertagen am (montag|dienstag|mittwoch|donnerstag|freitag|samstag) und (montag|dienstag|mittwoch|donnerstag|freitag|samstag)( und)?", r)
    if m:
        if feiertag(d) and d.weekday() in (wt_von(m[1]), wt_von(m[2])): return False
        r = r.replace(m[0], "außer" if m[3] else " ")
    # „außer am 2. Mittwoch im Monat“ (25.12.2026: Probe fällt für die gemeinsame Übung aus); „… und vom 24. bis 26.12.“ bleibt
    m = re.search(r"außer am (\d)\. (montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag) im monat( und)?", r)
    if m:
        if d.weekday() == wt_von(m[2]) and (d.day - 1) // 7 + 1 == int(m[1]): return False
        r = r.replace(m[0], "außer" if m[3] else " ")
    m = re.search(r"außer (?:vom|am) (\d+)\. (bis|und) (\d+)\.12\.?", r)
    if m:
        a_, b_ = int(m[1]), int(m[3])
        if d.month == 12 and (a_ <= d.day <= b_ if m[2] == "bis" else d.day in (a_, b_)): return False
        r = r.replace(m[0], " ")
    if "außer im advent" in r:
        if a1 <= d <= dt.date(j, 12, 24): return False
        r = r.replace("außer im advent", " ")
    m = re.search(r"(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag) vor dem (\d)\. advent", r)
    if m:
        if re.search(r"und (\d)\. advent", r) and d == advent(j, int(re.search(r"und (\d)\. advent", r)[1])): return True
        return d == advent(j, int(m[2])) - dt.timedelta(days=(6 - wt_von(m[1])) or 7)
    m = re.match(r"\s*(\d)\. advent", r)
    if m: return d == advent(j, int(m[1]))
    if "samstag vor heiligabend" in r:
        h = dt.date(j, 12, 24); s = h - dt.timedelta(days=(h.weekday() - 5) % 7 or 7); return d == s
    if "advent" in r:
        if not (a1 <= d <= dt.date(j, 12, 24)): return False
        if "adventswochenende" in r and "unter der woche" not in r: return d.weekday() >= 5
        if "adventssonntag" in r: return d.weekday() == 6
        if re.search(r"\bwerktags\b", r): return d.weekday() < 6
        tage = {i for i, w in enumerate(WTG) if re.search(r"\b" + w + r"s\b", r)}
        return d.weekday() in tage if tage else True
    # Rennwochenenden selbst: einer Serie oder aller Serien
    m = re.match(r"\s*(?:samstag und sonntag der )?rennwochenenden(?: (?:des |der )?(cuprennens|tourenwagen|formelserie))?\b", r)
    if m:
        serie = {"cuprennens": "Cuprennen"}.get(m[1], (m[1] or "").capitalize())
        try:
            import motorsport
            tage = {x["sa"] + dt.timedelta(days=k) for x in motorsport.sitzungen() if not serie or x["serie"] == serie for k in (0, 1)}
        except Exception:
            tage = set()
        return d in tage
    # Rennwochenenden einer Serie (Samstag und Sonntag aus dem Rennkalender)
    m = re.search(r"(?:außer|und) an den rennwochenenden (?:des |der )?(cuprennens|cuprennen|tourenwagen|formelserie)", r)
    if m:
        serie = {"cuprennens": "Cuprennen"}.get(m[1], m[1].capitalize())
        try:
            import motorsport
            tage = {x["sa"] + dt.timedelta(days=k) for x in motorsport.sitzungen() if x["serie"] == serie for k in (0, 1)}
        except Exception:
            tage = set()
        if d in tage: return False
        r = r.replace(m[0], " ")
    # Schulferien
    if "außer in den ferien" in r:
        if any(von <= d <= bis for _, von, bis in ferien()): return False
        r = r.replace("außer in den ferien", " ")
    m = re.search(r"(letzte[rn]?|erste[rn]?) (montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag|schultag) (vor|nach) den (sommer|herbst|weihnachts|oster)ferien", r)
    if m:
        art = {"weihnachts": "weihnacht"}.get(m[4], m[4])
        for a_, von, bis in ferien():
            if a_ != art: continue
            if m[3] == "vor":
                wt = 4 if m[2] == "schultag" else wt_von(m[2])
                t = von - dt.timedelta(days=(von.weekday() - wt) % 7 or 7)
            else:
                t = bis + dt.timedelta(days=1)
                while (m[2] == "schultag" and t.weekday() > 4) or (m[2] != "schultag" and t.weekday() != wt_von(m[2])): t += dt.timedelta(days=1)
            if d == t: return True
        return False
    # Sonderformen
    o = ostern(j); D = dt.timedelta
    for name, tag in (("fastnachtssamstag", o - D(50)), ("fastnachtssonntag", o - D(49)), ("rosenmontag", o - D(48)),
                      ("fastnachtsdienstag", o - D(47))):
        if r.strip().startswith(name): return d == tag
    # „18. bis 29. März“ gilt jedes Jahr, „18. bis 29. März 2027“ nur in diesem (Fiora Lozano, 29.12.2026)
    m = re.search(r"(\d{1,2})\.\s*(?:bis|und)\s*(\d{1,2})\.\s*(" + "|".join(MON) + r")(?:\s+(\d{4}))?", r)
    if m: return (not m[4] or int(m[4]) == j) and d.month == MON[m[3]] and int(m[1]) <= d.day <= int(m[2])
    m = re.match(r"\s*erste[rn]? (montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag) ab dem (\d{1,2})\. (" + "|".join(MON) + ")", r)
    if m:
        t = dt.date(j, MON[m[3]], int(m[2])); t += D(days=(wt_von(m[1]) - t.weekday()) % 7); return d == t
    if r.strip().startswith("kerwemontag"): return d == nter(j, 9, 5, 1) + D(2)
    m = re.match(r"\s*ab dem (\d)\. (montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag) im (" + "|".join(MON) + "), zwei wochen", r)
    if m:
        t = nter(j, MON[m[3]], wt_von(m[2]), int(m[1])); return t <= d < t + D(14)
    if r.strip().startswith("erstes wochenende nach weihnachten"):
        for jj in (j, j - 1):
            sa = dt.date(jj, 12, 27) + D(days=(5 - dt.date(jj, 12, 27).weekday()) % 7)
            if d in (sa, sa + D(1)): return True
        return False
    m = re.match(r"\s*ab (heiligabend|(\d{1,2})\. (" + "|".join(MON) + "))", r)
    if m:
        t = dt.date(j, 12, 24) if m[1] == "heiligabend" else dt.date(j, MON[m[3]], int(m[2])); return d == t
    # einzelner Wochentag mit Bezug: „Samstag nach Dreikönig“, „Samstag vor Erntedank“, „Samstag, 29. Mai 2027“, „… ab dem 12. Juni“
    bw = bewegliche(j)
    bw["dreikönig"] = dt.date(j, 1, 6); bw["erntedank"] = nter(j, 10, 6, 1)
    m = re.match(r"\s*(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)\b(?! bis)(?:\s+und\s+(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag))?\s*(vor|nach|ab dem|,)\s*(.*)", r)
    if m:
        wt = wt_von(m[1]); rest = m[4]
        m2 = re.match(r"(\d{1,2})\.\s*(" + "|".join(MON) + r")\s*(\d{4})?", rest)
        bezug = None
        if m2:
            bezug = dt.date(int(m2[3]) if m2[3] else j, MON[m2[2]], int(m2[1]))
            if m[3] == ",": return d == bezug
        else:
            name = next((n for n in sorted(bw, key=len, reverse=True) if rest.startswith(n)), None)
            if name: bezug = bw[name]
        if bezug:
            if m[3] == "vor": t = bezug - dt.timedelta(days=(bezug.weekday() - wt) % 7 or 7)
            elif m[3] == "nach": t = bezug + dt.timedelta(days=(wt - bezug.weekday()) % 7 or 7)
            else: t = bezug + dt.timedelta(days=(wt - bezug.weekday()) % 7)
            if d == t: return True
            if m[2] and d == t + dt.timedelta(days=(wt_von(m[2]) - wt) % 7): return True
            if "palmsonntag" in rest and "und palmsonntag" in rest and d == bw["palmsonntag"]: return True
            return False
    # bewegliche und benannte Tage
    for name in sorted(bw, key=len, reverse=True):
        if r.strip().startswith(name):
            rest = r.strip()[len(name):]
            m2 = re.match(r"\s*bis zum (zweiten|ersten|dritten) sonntag danach", rest)
            if m2:
                ende = bw[name] + dt.timedelta(days=(6 - bw[name].weekday()) % 7) + dt.timedelta(weeks=ZAHL[m2[1]] - 1)
                return bw[name] <= d <= ende
            return d == bw[name]
    # festes Datum, auch Spanne „27. bis 29. Dezember“
    m = re.match(r"\s*(\d{1,2})\.\s*(?:bis\s*(\d{1,2})\.\s*)?(" + "|".join(MON) + ")", r)
    if m:
        mon = MON[m[3]]; von = int(m[1]); bis = int(m[2]) if m[2] else von
        return d.month == mon and von <= d.day <= bis
    # N. Wochenende im Monat
    m = re.match(r"\s*(\d)\. wochenende im (" + "|".join(MON) + ")", r)
    if m:
        sa = nter(j, MON[m[2]], 5, int(m[1])); return d in (sa, sa + dt.timedelta(days=1))
    # N. / letzter Wochentag im Monat oder in einem Monat
    m = re.match(r"\s*(\d|letzte[rn]?)\.?\s*(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)\s+im\s+(monat|" + "|".join(MON) + ")", r)
    if m:
        wt = wt_von(m[2]); mons = range(1, 13) if m[3] == "monat" else [MON[m[3]]]
        for mo in mons:
            t = letzter(j, mo, wt) if m[1].startswith("letzte") else nter(j, mo, wt, int(m[1]))
            if d == t: return True
            if "sonntag danach" in r and d == t + dt.timedelta(days=1): return True
        return False
    # Wochentage
    m = re.match(r"\s*(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)s?\s+([a-zäöüß]+)", r)
    if m and m[2] not in ("und", "bis", "ab", "abends", "abend", "morgens", "mittags", "nachmittags", "vormittags", "nachts", "außer"):
        return None
    tage = set()
    m = re.match(r"\s*(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)s?\s+bis\s+(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)", r)
    if m:
        a, b = wt_von(m[1]), wt_von(m[2]); tage = set(range(a, b + 1)) if a <= b else set(range(a, 7)) | set(range(0, b + 1))
    elif re.match(r"\s*werktags", r): tage = set(range(6))
    elif re.match(r"\s*täglich", r) or re.match(r"\s*(stündlich|zur vollen stunde|jeden abend)", r):
        tage = set(range(7)) - ({6} if "außer sonntags" in r else set())
    else:
        for i, w in enumerate(WTG):
            if re.match(r"\s*(?:(?:montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)s?\s*(?:und|,)\s*)*" + w, r) and re.search(r"\b" + w + r"s?\b", r[:60]):
                tage.add(i)
    if tage: return (d.weekday() if takt else _wt(d)) in tage
    if r.strip().startswith(("im winter",)): return d.month in (12, 1, 2)
    return None


def lesen(datei):
    """[(Abschnitt, Regel, Rest der Zeile)] aus den fett gesetzten Terminzeilen."""
    out = []; abschnitt = ""
    for l in open(os.path.join(ERZ, datei), encoding="utf-8").read().split("\n"):
        if l.startswith("## "): abschnitt = l[3:].split("·", 1)[-1].strip()
        m = re.match(r"\*\*(.+?) — (.+?)\*\*(.*)", l)
        if m and not m[1].startswith("Je Termin"): out.append((abschnitt, m[1].strip(), m[2].strip(), m[3]))
    return out


ALLTAG = ("täglich", "stündlich", "zur vollen stunde", "werktags")


_PLAN = None


def uebungsplan():
    """Einzeltermine aus dem Übungskalender (Organisationsband Feuerwehr, Kapitel 14): {Dienst: Daten}, Zeitraum des Plans.
    Nur Dienste mit höchstens zwei Zeilen im Jahr (Jahreshauptübung), nicht die wöchentlichen Übungsabende."""
    global _PLAN
    if _PLAN is not None: return _PLAN
    datei = os.path.join(HIER, "..", "Bände", "Organisationsband_Feuerwehr.md"); dienste = {}; alle = []
    if os.path.exists(datei):
        teil = open(datei, encoding="utf-8").read().split("\n## 14 ·", 1)
        for z in (teil[1].split("\n## ", 1)[0].split("\n") if len(teil) > 1 else []):
            m = re.match(r"^\| (\d{2})\.(\d{2})\.(\d{4}) \| [^|]+\| ([^|]+?) \|", z)
            if not m: continue
            d = dt.date(int(m[3]), int(m[2]), int(m[1])); alle.append(d)
            dienste.setdefault(m[4].strip(), []).append(d)
    einzel = {n: set(ds) for n, ds in dienste.items() if max(sum(1 for x in ds if x.year == j) for j in {x.year for x in ds}) <= 2}
    _PLAN = (einzel, (min(alle), max(alle)) if alle else None)
    return _PLAN


def passt_termin(was, regel, d):
    """Wie passt(), aber ein Einzeltermin des Übungskalenders gilt in dessen Zeitraum an seinem Datum dort, nicht nach der
    Formel (Jahreshauptübung 2027 am 2. Oktober, Ausnahmenregister 5)."""
    einzel, raum = uebungsplan()
    if raum and raum[0] <= d <= raum[1]:
        for n, tage in einzel.items():
            if was.lower().startswith(n.lower()): return d in tage
    return passt(regel, d)


def am_tag(d, mit_alltag=False):
    out = []
    for quelle, datei in (("Stadt", "Terminkalender.md"), ("persönlich", "Persoenliche_Terminkalender.md")):
        for abschnitt, regel, was, rest in lesen(datei):
            if not mit_alltag and regel.lower().startswith(ALLTAG): continue
            if passt_termin(was, regel, d):
                ort = rest.split("·")[1].strip() if rest.count("·") >= 1 else ""
                out.append(dict(quelle=quelle, abschnitt=abschnitt, regel=regel, was=was, ort=ort))
    return out


def blatt(ab, tage=7):
    zeilen = []
    for k in range(tage + 1):
        d = ab.date() + dt.timedelta(days=k); ts = am_tag(d)
        oeff = [t for t in ts if t["quelle"] == "Stadt" and t["abschnitt"] != "Laufende Termine"]
        pers = [t for t in ts if t["quelle"] != "Stadt"]
        zeilen.append(f"- **{WT[d.weekday()]} {d.strftime('%d.%m.%Y')}**")
        if oeff: zeilen.append("  - Stadt und Dörfer: " + " · ".join(
            f"{t['was']} ({t['regel']}{', ' + t['abschnitt'] if t['abschnitt'] in ('Glenhaven', 'Neelville', 'Candlewick') else ''})" for t in oeff))
        if pers: zeilen.append("  - Die acht: " + " · ".join(f"{t['abschnitt']}: {t['was']} ({t['regel']})" for t in pers))
    return zeilen


def tagesplan(d):
    """Übersicht vor dem ersten Abschnitt eines Tages (Regeln Storytelling Kap. 11): chatfertig, nur für den Chat."""
    import szene
    def kurz(was, n=90):
        was = re.split(r":\s|;|\s\(", was)[0].strip()
        return was if len(was) <= n else was[:n].rsplit(" ", 1)[0] + " …"
    def zeit(regel):
        m = re.search(r"unter der woche ab (\d{1,2})(?::(\d{2}))? uhr", regel.lower())
        if m and d.weekday() < 5: regel = f"ab {m[1]}{':' + m[2] if m[2] else ''} Uhr"
        z = szene.zeit_von(regel)
        spanne = re.search(r"\d\s*(?:uhr)?\s*(?:bis|–)\s*\d", regel.lower())
        if z: return z[0], szene.uhr(z[0]) + (f" bis {szene.uhr(z[1])}" if spanne else "")
        if re.search(r"\babends?\b", regel.lower()): return 17 * 60 + 30, "abends"
        if "nachmittag" in regel.lower(): return 14 * 60, "nachmittags"
        if "vormittag" in regel.lower(): return 9 * 60, "vormittags"
        if "mittag" in regel.lower(): return 12 * 60, "mittags"
        return 24 * 60, "den ganzen Tag"
    ts = am_tag(d, mit_alltag=True)
    fenster = {}
    tw = szene.lies(os.path.join(szene.B, "Themenband_Weihnachten_und_Advent.md")).split("**Der lebendige Adventskalender.**")
    if len(tw) > 1:
        for z in tw[1].split("\n"):
            mm = re.match(r"^\| (\d+) \|", z)
            if mm: fenster[int(mm[1])] = re.sub(r" \(ST-\d+\)", "", szene.SG_zellen(z)[1].strip())
    oeff, laufend, deko, pers = [], [], [], {}
    def ort_kurz(o, dorf):
        o = re.sub(r"\s*\((?:GF |ST-|DK-)[^)]*\)", "", o or "").strip()
        return o + (f" ({dorf})" if dorf and dorf not in o else "")
    advent = {}
    for t in ts:
        if t["quelle"] != "Stadt" and "advent" in t["regel"].lower() and not szene.zeit_von(t["regel"]):
            advent[(t["abschnitt"], t["was"].split()[0].rstrip(","))] = t
    for t in ts:
        r = t["regel"].lower(); m, z = zeit(t["regel"]); was = kurz(t["was"])
        if t["quelle"] == "Stadt":
            if was.startswith("Der lebendige Adventskalender") and d.day in fenster: was = f"Adventsfenster: {fenster[d.day]}"
            dorf = t["abschnitt"] if t["abschnitt"] in ("Glenhaven", "Neelville", "Candlewick") else ""
            if t["abschnitt"] == "Laufende Termine" and r.startswith(ALLTAG): laufend.append(was)
            elif z == "den ganzen Tag": deko.append(was + (f" ({dorf})" if dorf else ""))
            else:
                o = ort_kurz(t["ort"], dorf)
                if was.startswith("Adventsfenster"): o = ""
                oeff.append((m, f"{z} {was}" + (f", {o}" if o and o.lower() != was.lower() else "")))
        else:
            if t in advent.values() and any(x is not t and x["abschnitt"] == t["abschnitt"] and x["was"].split()[0].rstrip(",") == k[1]
                                             for k in [(t["abschnitt"], t["was"].split()[0].rstrip(","))] for x in ts): continue
            ad = advent.get((t["abschnitt"], t["was"].split()[0].rstrip(",")))
            if ad and ad is not t:
                w = kurz(ad["was"]).split(" ", 1)
                was = w[0].rstrip(",") + ", im Advent " + (w[1] if len(w) > 1 else ""); z = z.split(" bis ")[0]
            if not (d.month == 12 and d.day == 24): was = re.sub(r",? an Heiligabend [^,;]*", "", was)
            pers.setdefault(t["abschnitt"], []).append((m, f"{z} {was}"))
    MON = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
    aus = [f"**{szene.WT[d.weekday()]}, {d.day}. {MON[d.month - 1]} {d.year}**", "", "**Öffentlich**"]
    aus += [f"- {x}" for _, x in sorted(oeff)] or ["- nichts Besonderes"]
    sport = [z.split("\n")[0].strip("- *") for z in szene.sport_teil(dt.datetime.combine(d, dt.time(0, 0))) if z.strip().startswith("- **")]
    if sport: aus += [f"- {re.sub(r'^\w\w \d\d\.\d\d\.\d{4}, ', '', x)}" for x in sport]
    if deko: aus.append("- Den ganzen Tag: " + " · ".join(deko))
    if laufend: aus.append("- Wie jeden Tag: " + " · ".join(laufend))
    aus += ["", "**Die acht**"]
    for name, liste in pers.items():
        aus.append(f"- **{name.split()[0]}:** " + "; ".join(x for _, x in sorted(liste)))
    ohne = [n for n in tuple(__import__("weltdb").SIEBEN) if n not in pers]
    if ohne: aus.append("- Ohne Termin: " + ", ".join(n.split()[0] for n in ohne))
    return aus


def pruefen():
    for datei in ("Terminkalender.md", "Persoenliche_Terminkalender.md"):
        offen = [(a, r, w) for a, r, w, _ in lesen(datei) if passt(r, dt.date(2027, 1, 1)) is None]
        print(f"{datei}: {len(lesen(datei))} Termine, nicht rechenbar {len(offen)}")
        for a, r, w in offen: print(f"  - {a}: „{r}“ — {w[:60]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "tag":
        for t in am_tag(dt.date.fromisoformat(a[1]), mit_alltag=True): print(f"{t['quelle']} · {t['abschnitt']} · {t['regel']} — {t['was']}")
    elif len(a) >= 2 and a[0] == "tagesplan": print("\n".join(tagesplan(dt.date.fromisoformat(a[1]))))
    elif a and a[0] == "pruefen": pruefen()
    else: print(__doc__)
