#!/usr/bin/env python3
"""Wer ist wann wo (Simon, 25.12.2026, Punkt 2: „Abfrage im Werkzeug“ und „Wochenraster als Notiz“).

Wo eine der acht Hauptfiguren zu einer Zeit sein müsste – und ob die Geschichte etwas anderes erzählt:
  1. erzählt: ein Aufenthalt aus dem Erzählstand (nicht aus ruhenden Geschichten, geschichten_ruhend.json)
  2. Termin: ein Termin des persönlichen Terminkalenders, der die Zeit deckt („ab 19 Uhr“ ohne Ende = zwei Stunden)
  3. sonst nachts (22 bis 6 Uhr) zu Hause (Wohnung laut Datenbank), tagsüber „frei“
Der Kalender ist ein Vorschlag: Fallen zwei Termine zusammen, entscheidet das Erzählen (Persönliche Terminkalender,
Kopf). Termine aus dem Jahreslauf (Feste, Stände) stehen als „kann“ dabei.

Aufruf im Ordner Werkzeuge:
  python3 werwo.py wo "Simon Bartel" 2027-01-13 19:45     eine Person, eine Zeit
  python3 werwo.py alle 2027-01-13 19:45                  alle acht zu einer Zeit
  python3 werwo.py raster [--schreiben]                   7 Tage ab der Zeit der Geschichte im Raster
                                                          (schreibt Erzählgrundlagen/Wochenraster_Firbrook.md)
"""
import datetime as dt, json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import weltdb, termine, inhalt_pruefen as IP

RASTER = os.path.join(HIER, "..", "Erzählgrundlagen", "Wochenraster_Firbrook.md")
ZEITEN = [("Morgen", 6, 9), ("Vormittag", 9, 12), ("Mittag", 12, 14), ("Nachmittag", 14, 18), ("Abend", 18, 22), ("Nacht", 22, 30)]
WT = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def _ruhend():
    try: return json.load(open(os.path.join(HIER, "geschichten_ruhend.json"), encoding="utf-8")).get("ruhend", [])
    except Exception: return []


def _zuhause(c, pid):
    w = [n for (n,) in c.execute("select d.name from beziehung b join ding d on d.id=b.zu where b.von=? and b.art='wohnt_in' order by d.name", (pid,))]
    return w[0] if w else None


TAGE = ("montags", "dienstags", "mittwochs", "donnerstags", "freitags", "samstags", "sonntags")


def _beginn(regel, uhr, d):
    """Termin nur mit Anfangszeit („Sonntag 10:30 Uhr“, „Donnerstag, 18 Uhr“) oder im Anschluss an den Gottesdienst:
    zwei Stunden ab dem Beginn. „nach dem Gottesdienst“ und „nach der Messe“ beginnen um 12 Uhr."""
    m = re.search(r"\b(\d{1,2})(?::(\d\d))?\s*Uhr", regel) or (re.fullmatch(r"(\d{1,2}):(\d\d)", uhr or "") if uhr else None)
    if not m and re.search(r"nach (?:dem Gottesdienst|der Messe)", regel): m = ("12:00", "12", "00")
    if not m: return None
    von = dt.datetime.combine(d, dt.time(int(m[1]), int(m[2] or 0)))
    return von, von + dt.timedelta(hours=2), True


def _frueher(text, s, d):
    """„dienstags ab 6 Uhr, wenn die Lieferung kommt“ im Text: an diesem Wochentag beginnt der Termin früher."""
    m = re.search(r"\b(" + "|".join(TAGE) + r") ab (\d{1,2})(?::(\d\d))? Uhr", text)
    if m and TAGE.index(m[1]) == d.weekday():
        von = dt.datetime.combine(d, dt.time(int(m[2]), int(m[3] or 0)))
        if von < s[0]: return (von,) + tuple(s[1:])
    return s


def termine(c, pid, tag, jl):
    """[(von, bis, was, ort, kann)] der Person an einem Tag (auch Termine vom Vortag, die über Mitternacht gehen)."""
    out = []
    for d in (tag - dt.timedelta(days=1), tag):
        for i, was, uhr in c.execute("""select t.id, d.name, t.uhrzeit from termin_tag t join beziehung b on b.von=t.id and b.art='termin_von' and b.zu=?
                                   join ding d on d.id=t.id where t.datum=? order by t.id""", (pid, d.isoformat())):
            e = {k: v for k, v in c.execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('regel','ort','text')", (i,))}
            text = e.get("text", was)
            s = IP._spanne(e.get("regel", ""), d) or _beginn(e.get("regel", ""), uhr, d)
            if not s: continue
            s = _frueher(text, s, d)
            out.append((s[0], s[1], text, e.get("ort", ""), text in jl or was in jl))
    # Termin nur mit Anfangszeit (genau zwei Stunden) endet spätestens, wenn der nächste am selben Tag beginnt
    out = sorted(set(out)); starts = sorted({t[0] for t in out if not t[4]})
    return [(t[0], next((x for x in starts if t[0] < x < t[1]), t[1])) + t[2:] if t[1] - t[0] == dt.timedelta(hours=2) and not t[4] else t for t in out]


def erzaehlt(name, zeit):
    ruh = _ruhend(); z = zeit.strftime("%Y-%m-%d %H:%M")
    for von, bis, ort, kap, nr, grund, mit in weltdb.aufenthalte(name, None) or []:
        if any(kap.startswith(g) for g in ruh): continue
        if von <= z <= bis: return f"{ort} (erzählt: {kap}, Strang {nr})"
    return None


def reise(c, pid, d):
    """Mehrtägige Reise ohne Uhrzeit („8. bis 12. April 2027 — WEC, 6 Stunden von Imola“): [(was, ort)] an diesem Tag."""
    out = []
    for i, was in c.execute("""select t.id, d.name from termin_tag t join beziehung b on b.von=t.id and b.art='termin_von' and b.zu=?
                               join ding d on d.id=t.id where t.datum=? order by t.id""", (pid, d.isoformat())):
        e = {k: v for k, v in c.execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('regel','ort','text')", (i,))}
        if re.match(r"\d{1,2}\. bis \d{1,2}\. \S+ \d{4}$", e.get("regel", "")): out.append((e.get("text", was), e.get("ort", "")))
    return out


def wo(c, name, zeit, jl=None):
    jl = IP._jahreslauf() if jl is None else jl
    pid = weltdb.finde(name)[0]
    e = erzaehlt(name, zeit)
    ts = [t for t in termine(c, pid, zeit.date(), jl) if t[0] <= zeit < t[1]]
    zeilen = []
    if e: zeilen.append(e)
    for von, bis, was, ort, kann in ts:
        zeilen.append(f"{'kann: ' if kann else ''}{was} · {ort} ({von:%H:%M}–{bis:%H:%M})")
    if not ts and not e:
        r = reise(c, pid, zeit.date())
        if r: return [f"unterwegs: {was} · {ort}" for was, ort in r]
        h = zeit.hour
        zu = _zuhause(c, pid)
        zeilen.append(f"zu Hause{', ' + zu if zu else ''} (kein Termin)" if h >= 22 or h < 6 else "frei (kein Termin)")
    return zeilen


def raster(c):
    jl = IP._jahreslauf(); start = weltdb.welttag()
    if not isinstance(start, dt.date): start = dt.date.fromisoformat(str(start)[:10])
    z = ["---", "dokumentart: arbeit", "---", "", "# Wochenraster Firbrook", "", "**Kennzeichnung:** erzeugt; nicht von Hand ändern.", "",
         "*Wo die Hauptfiguren laut [[Persoenliche_Terminkalender|persönlichem Terminkalender]] sein müssten, sieben Tage ab der Zeit der "
         "Geschichte; daneben das [[Tagesblatt_Firbrook|Tagesblatt]]. Vorschlag: Was erzählt wird, gilt. „kann“ = Fest oder Stand "
         "aus dem Jahreslauf, man ist dabei, wird aber nicht gebraucht. Leer = kein Termin; nachts zu Hause. Erzeugt von "
         "`Werkzeuge/werwo.py`.*", ""]
    for k in range(7):
        tag = start + dt.timedelta(days=k)
        z += [f"## {WT[tag.weekday()]} {tag:%d.%m.%Y}", "", "| | " + " | ".join(f"{n} {a}–{b % 24}" for n, a, b in ZEITEN) + " |",
              "|---|" + "---|" * len(ZEITEN)]
        for name in weltdb.SIEBEN:
            ids = weltdb.finde(name)
            if not ids: continue
            ts = termine(c, ids[0], tag, jl); weg = reise(c, ids[0], tag)
            zellen = []
            for n, a, b in ZEITEN:
                s0 = dt.datetime.combine(tag, dt.time(0)) + dt.timedelta(hours=a); s1 = dt.datetime.combine(tag, dt.time(0)) + dt.timedelta(hours=b)
                drin = [t for t in ts if t[0] < s1 and s0 < t[1]]
                def kurz(t):   # beim Beginn mit Zeitspanne, danach nur „…“
                    w = re.split(r"[;,]", t[2])[0].strip()
                    if len(w) > 60: w = w[:60].rsplit(" ", 1)[0] + " …"
                    if s0 <= t[0] < s1 or (t[0] < s0 and a == ZEITEN[0][1]): return f"{'*kann:* ' if t[4] else ''}{w} ({t[0]:%H:%M}–{t[1]:%H:%M})"
                    return "…"
                zellen.append("<br>".join(kurz(t) for t in drin) or (f"unterwegs: {weg[0][1]}" if weg else "zu Hause" if n == "Nacht" else ""))
            z.append(f"| **{name.split()[0]}** | " + " | ".join(x.replace("|", "/") for x in zellen) + " |")
        z.append("")
    return "\n".join(z)


def _zeit(a):
    return dt.datetime.fromisoformat(f"{a[0]} {a[1] if len(a) > 1 else '12:00'}")


if __name__ == "__main__":
    a = sys.argv[1:]; c = weltdb.verbindung()
    if a[:1] == ["wo"]:
        name = a[1]; zt = _zeit(a[2:])
        print(f"{name}, {WT[zt.weekday()]} {zt:%d.%m.%Y %H:%M}:"); print("\n".join("- " + x for x in wo(c, name, zt)))
    elif a[:1] == ["alle"]:
        zt = _zeit(a[1:]); jl = IP._jahreslauf()
        print(f"{WT[zt.weekday()]} {zt:%d.%m.%Y %H:%M}:")
        for n in weltdb.SIEBEN: print(f"- {n}: " + " · ".join(wo(c, n, zt, jl)))
    elif a[:1] == ["raster"]:
        t = raster(c)
        if "--schreiben" in a:
            alt = open(RASTER, encoding="utf-8").read() if os.path.exists(RASTER) else ""
            if alt != t: open(RASTER, "w", encoding="utf-8").write(t)
            print("Wochenraster geschrieben" if alt != t else "Wochenraster unverändert")
        else: print(t)
    else:
        print(__doc__)
