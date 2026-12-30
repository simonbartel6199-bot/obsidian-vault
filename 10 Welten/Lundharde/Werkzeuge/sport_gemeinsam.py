#!/usr/bin/env python3
"""Gemeinsame Teile für ligen.py, motorsport.py und sport.py: Zeit der Geschichte und Festlegungen.

Zeit der Geschichte: der späteste Zeitpunkt (Datum und Uhrzeit) in der Tabelle der Chronik
(../Erzählgrundlagen/Chronik_Lundharde.md). Ohne Einträge gibt es keine Zeit der Geschichte.

Festlegungen: die Tabelle „Aus der Geschichte“ im Kopf der Sport- und der Motorsportchronik
(Datum · Uhrzeit · Spiel oder Rennen · Was feststeht · Kapitel). Was dort steht, gilt; die Werkzeuge
rechnen alles andere passend dazu."""
import os, re, datetime as dt

def _zellen(z):
    """Tabellenzeile in Zellen; ein geschützter Strich \\| (Link mit Anzeigetext) trennt nicht."""
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", z)]


HIER = os.path.dirname(os.path.abspath(__file__))
ERZ = os.path.join(HIER, "..", "Erzählgrundlagen")
MONATE = {m: i for i, m in enumerate(["januar", "februar", "märz", "april", "mai", "juni", "juli", "august",
                                       "september", "oktober", "november", "dezember"], 1)}
MONATE["maerz"] = 3


def datum_lesen(s):
    """Liest 20.12.2026, 20.12.26, So 20.12.2026, Sonntag, 20. Dezember 2026, 2026-12-20. Sonst None."""
    s = s.strip().replace("*", "")
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m: return dt.date(int(m[1]), int(m[2]), int(m[3]))
    m = re.search(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{2,4})", s)
    if m:
        j = int(m[3]); j += 2000 if j < 100 else 0
        return dt.date(j, int(m[2]), int(m[1]))
    m = re.search(r"(\d{1,2})\.\s*([A-Za-zÄÖÜäöü]+)\s+(\d{4})", s)
    if m and m[2].lower() in MONATE: return dt.date(int(m[3]), MONATE[m[2].lower()], int(m[1]))
    return None


def zeit_lesen(s):
    m = re.search(r"(\d{1,2})[:.](\d{2})", s or "")
    return dt.time(int(m[1]), int(m[2])) if m else None


def zeitpunkt_lesen(s):
    """'2026-12-20', '2026-12-20 17:45', '20.12.2026 17:45' → datetime (ohne Uhrzeit: 23:59)."""
    d = datum_lesen(s)
    if not d: raise SystemExit(f"Zeitpunkt nicht lesbar: {s}")
    t = zeit_lesen(s.split(str(d.year))[-1]) if str(d.year) in s else None
    return dt.datetime.combine(d, t or dt.time(23, 59))


def tabellen(text):
    """Alle Markdown-Tabellen eines Textes als (Kopfzellen, Zeilen)."""
    out = []; kopf = None; zeilen = []
    for l in text.split("\n") + [""]:
        if l.startswith("|"):
            c = [x.strip() for x in _zellen(l.strip().strip("|"))]
            if kopf is None: kopf = c
            elif not all(re.fullmatch(r":?-+:?", x) for x in c): zeilen.append(c)
        else:
            if kopf: out.append((kopf, zeilen))
            kopf = None; zeilen = []
    return out


def zeit_der_geschichte():
    """Spätester Zeitpunkt in der Chronik der Geschichte oder None."""
    f = os.path.join(ERZ, "Chronik_Lundharde.md")
    if not os.path.exists(f): return None
    best = None
    for kopf, zeilen in tabellen(open(f, encoding="utf-8").read()):
        k = [x.lower() for x in kopf]
        if "datum" not in k: continue
        i = k.index("datum"); j = k.index("uhrzeit") if "uhrzeit" in k else None
        for z in zeilen:
            d = datum_lesen(z[i]) if i < len(z) else None
            if not d: continue
            t = zeit_lesen(z[j]) if j is not None and j < len(z) else None
            p = dt.datetime.combine(d, t or dt.time(0, 0))
            best = p if best is None or p > best else best
    return best


def festlegungen(datei):
    """Zeilen der Tabelle „Aus der Geschichte“ im Kopf einer Chronik."""
    f = os.path.join(ERZ, datei)
    if not os.path.exists(f): return []
    text = open(f, encoding="utf-8").read().split("<!-- ab hier erzeugt")[0]
    i = text.find("## Aus der Geschichte")
    if i < 0: return []
    out = []
    for kopf, zeilen in tabellen(text[i:]):
        k = [x.lower() for x in kopf]
        if not any("feststeht" in x for x in k): continue
        ix = {n: next((j for j, x in enumerate(k) if n in x), None) for n in ("datum", "uhrzeit", "spiel", "feststeht", "kapitel")}
        if ix["spiel"] is None: ix["spiel"] = next((j for j, x in enumerate(k) if "rennen" in x), None)
        for z in zeilen:
            g = lambda n: z[ix[n]] if ix[n] is not None and ix[n] < len(z) else ""
            d = datum_lesen(g("datum"))
            if not d or not g("feststeht"): continue
            out.append(dict(datum=d, uhrzeit=zeit_lesen(g("uhrzeit")), spiel=g("spiel"), was=g("feststeht"),
                            kapitel=g("kapitel")))
        break
    return out


def woerter(s):
    return {w for w in re.findall(r"[a-zäöüéèëïçñ0-9']+", s.lower()) if len(w) > 2 and w not in ("und", "gegen", "der", "die", "das")}
