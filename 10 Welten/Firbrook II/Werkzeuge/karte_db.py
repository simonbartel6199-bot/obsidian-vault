#!/usr/bin/env python3
"""Karte und Datenbank (Simon, 25.12.2026, Punkt 6: „Lücken füllen“ und „Prüfung nach jedem Push“).

1. Lücken füllen – `ableiten(c)`, läuft am Ende von `weltdb.py bauen`: Betriebe, Organisationen und Vereine ohne eigenen
   Punkt bekommen einen Punkt aus dem, was der Kanon schon sagt. Nichts wird erfunden. Die Quelle steht in `lage.quelle`:
   „abgeleitet über <Art>, <Name>“, z. B. „abgeleitet über Platz, Litumaraplatz“. Der Reihe nach:
     a) Adresse, Straße oder Haus des Dings (hat_adresse, liegt_an, liegt_in)
     b) Vereine: das Feld „Ort“ aus dem Buch der kleinen Vereine (Haus oder Platz vor Straße vor Viertel)
     c) Text der Bände: im Satz nach dem Namen „am/an der/in der/hinter dem … <Ort>“, „<Name>, <Straße>“ oder eine
        Adresse mit Hausnummer (Adresse vor Platz oder Haus vor Straße; Viertel zählen hier nicht)
   Eine Hausnummer im Satz („Untertorstraße 18“) gilt über das Straßenregister, auch ohne eigenen Adresseintrag.
   Ist nur die Straße, das Viertel oder das Dorf bekannt, ist der Punkt grob (Straße: Mitte des Verlaufs) und steht nicht in
   `lage`, sondern in `lage_grob`: Wege, Kalender und Erzählstand rechnen nur mit genauen Punkten.
2. Prüfung – `pruefen()`: (a) Dinge ohne Punkt; (b) Punkt außerhalb des Viertels oder Dorfs, das der Band nennt (kein
   Straßenstück dieses Viertels in 120 m); (c) Adressen, deren Hausnummer der Plan an dieser Straße nicht kennt;
   (d) Beschriftungen des Stadtplans, die im Kanon nicht vorkommen.
   Neustadt ist die Altstadt innerhalb des Rhiannonrings (Stadtband): dort entscheidet der Ring, nicht die Straßen.
   `python3 karte_db.py pruefen [--schreiben]` schreibt die Liste nach „00 Inbox/Karte Firbrook II.md“; pflege.py nennt
   die Zahlen im Bericht.
"""
import json, math, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
VAULT = os.path.normpath(os.path.join(HIER, "..", "..", ".."))
B = os.path.join(HIER, "..", "Bände")
LISTE = os.path.join(VAULT, "00 Inbox", "Karte Firbrook II.md")
ARTEN = ("betrieb", "organisation", "verein")
PRAEP = r"(?:am|an der|an den|an dem|in der|im|in den|auf dem|auf der|beim|bei der|zur|zum|hinter der|hinter dem|neben der|neben dem|gegenüber der|gegenüber dem)"


def _punkt(c, i):
    r = c.execute("select avg(x), avg(y), count(*) from lage where id=?", (i,)).fetchone()
    return (r[0], r[1]) if r and r[2] else None


def _mitte(punkte):
    """Punkt in der Mitte eines Verlaufs (halbe Länge)."""
    d = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(punkte, punkte[1:])]
    halb, s = sum(d) / 2, 0
    for (a, b), l in zip(zip(punkte, punkte[1:]), d):
        if s + l >= halb and l:
            t = (halb - s) / l; return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        s += l
    return tuple(punkte[0]) if punkte else None


def _strassenmitte(c, name):
    zs = [json.loads(p) for (p,) in c.execute("select punkte from strassenverlauf where lower(strasse)=lower(?) order by teil", (name,))]
    zs = [z for z in zs if len(z) > 1]
    return _mitte(max(zs, key=len)) if zs else None


def ableiten(c):
    """Punkte für Betriebe, Organisationen und Vereine ohne eigenen Punkt; schreibt in lage, gibt die Zahl zurück."""
    ding = {i: (art, n) for i, art, n in c.execute("select id, art, name from ding")}
    hat = {i for (i,) in c.execute("select distinct id from lage")}
    orte = {}   # kleingeschriebener Name → (id, Rang); Rang 0 Adresse, 1 Platz/Bauwerk/Hof, 2 Straße, 3 Viertel/Dorf
    rang = {"adresse": 0, "platz": 1, "bauwerk": 1, "hof": 1, "organisation": 1, "straße": 2, "teilgebiet": 3, "viertel": 3, "dorf": 3}
    for i, (art, n) in ding.items():
        if art in rang and (i in hat or art == "straße"):
            orte.setdefault(n.lower(), (i, rang[art]))
    for a, i in c.execute("select name, id from alias"):
        art = ding.get(i, ("", ""))[0]
        if art in rang and len(a) > 4 and (i in hat or art == "straße"): orte.setdefault(a.lower(), (i, rang[art]))
    namen = sorted(orte, key=len, reverse=True)
    muster = re.compile(PRAEP + r"\s+(" + "|".join(re.escape(n) for n in namen) + r")\b", re.I)
    komma = re.compile(r"^\**,\s*(" + "|".join(re.escape(n) for n in namen) + r")\b", re.I)
    import weltdb
    SR = json.load(open(os.path.join(HIER, "Strassenregister.json"), encoding="utf-8"))
    strassen = sorted(SR["strassen"], key=len, reverse=True)
    nummern = re.compile(r"\b(" + "|".join(re.escape(n) for n in strassen) + r")\s+(\d+\s?[a-z]?)\b")
    adressen = re.compile(r"\b(" + "|".join(re.escape(n) for n in namen if orte[n][1] == 0) + r")\b", re.I)

    zielart = {"adresse": "Adresse", "straße": "Straße", "platz": "Platz", "bauwerk": "Haus", "hof": "Hof", "organisation": "Haus",
               "teilgebiet": "Viertel", "viertel": "Viertel", "dorf": "Dorf"}
    def punkt_von(j):
        """(Punkt, Art des Ziels); Straßen: Mitte des Verlaufs, sonst ihr Punkt."""
        art_ = ding.get(j, ("",))[0]
        if art_ == "straße":
            return (_strassenmitte(c, ding[j][1]) or _punkt(c, j)), "Straße, " + ding[j][1]
        p = _punkt(c, j)
        return (p, zielart.get(art_, art_) + ", " + ding[j][1]) if p else (None, None)

    texte = {}
    def text(band):
        if band not in texte:
            p = os.path.join(B, band + ".md")
            texte[band] = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        return texte[band]

    neu = []
    for i, (art, n) in sorted(ding.items()):
        if art not in ARTEN or i in hat: continue
        p = q = None
        # 1. Adresse, Straße oder Haus
        for (j,) in c.execute("select zu from beziehung where von=? and art in ('hat_adresse','liegt_an','liegt_in') order by art, zu", (i,)):
            p, art_q = punkt_von(j)
            if p: q = "abgeleitet über " + art_q; break
        grob_ = ("abgeleitet über Straße", "abgeleitet über Viertel", "abgeleitet über Dorf")
        zuvor = (p, q) if p and q.startswith(grob_) else None   # grob: weitersuchen, ob der Kanon es genauer sagt
        if zuvor: p = q = None
        # 2. Vereine: Feld „Ort“; Organisationen: Feld „sitz“
        if not p:
            for (w,) in c.execute("select wert from eigenschaft where id=? and schluessel in ('ort','sitz')", (i,)):
                teile = [t.strip() for t in re.split(r",| und ", w) if t.strip()]
                treffer = sorted((orte[t.lower()][1], t) for t in teile if t.lower() in orte)
                for _, t in treffer:
                    p, art_q = punkt_von(orte[t.lower()][0])
                    if p: q = "abgeleitet über " + art_q; break
                if p: break
        # 3. Text der Bände: „<Name> … am/an der/in der <Ort>“, höchstens 80 Zeichen danach, im selben Satz
        if not p:
            baende = [w for (w,) in c.execute("select distinct wert from eigenschaft where id=? and schluessel='quelle' order by wert", (i,))]
            best = None
            for band in baende:
                t = text(band)
                for m in re.finditer(re.escape(n), t):
                    rest = re.split(r"(?<=[.;!?])\s|\n", t[m.end():m.end() + 160])[0]
                    kand = [(mm[1], mm.start()) for mm in muster.finditer(rest)]
                    mm = komma.match(rest)                       # „**Pension Am Ring**, Greenwoodstraße, 10 Zimmer“
                    if mm: kand.append((mm[1], 0))
                    kand += [(mm[1], mm.start()) for mm in adressen.finditer(rest)]   # Adresse mit Nummer irgendwo im Satz
                    for mm in nummern.finditer(rest):            # „Untertorstraße 18“ ohne eigenen Adresseintrag
                        g = weltdb._sr_nummer(SR["strassen"], SR["hausnummern"], mm[1], mm[2].replace(" ", ""))
                        if g and (best is None or (0, mm.start()) < best[:2]):
                            best = (0, mm.start(), ((g[0], g[1]), f"Hausnummer, {mm[1]} {mm[2]}"))
                    for name_, pos in kand:
                        j, r_ = orte[name_.lower()]
                        if r_ < 3 and (best is None or (r_, pos) < best[:2]): best = (r_, pos, j)
            if best:
                p, art_q = best[2] if isinstance(best[2], tuple) else punkt_von(best[2])
                if p: q = "abgeleitet über " + art_q
        if zuvor and (not p or q.startswith(grob_)): p, q = zuvor
        if p: neu.append((i, p[0], p[1], q))
    # Adressen ohne Punkt: der Punkt des Hauses, das diese Adresse hat (Krankenhaus → Ó-Ceallaigh-Straße 7)
    for i, (art, n) in sorted(ding.items()):
        if art != "adresse" or i in hat: continue
        for (j,) in c.execute("select von from beziehung where zu=? and art='hat_adresse' order by von", (i,)):
            p = _punkt(c, j)
            if p and ding.get(j, ("",))[0] == "bauwerk":
                neu.append((i, p[0], p[1], f"abgeleitet über Haus, {ding[j][1]}")); break
    # Grob (nur Straße, Viertel oder Dorf bekannt) kommt nicht in lage: Wege, Kalender und Erzählstand rechnen mit Punkten,
    # und eine Straßenmitte täuscht Nähe vor. Diese stehen in lage_grob, für die Karte und die Liste.
    grob = ("über Straße", "über Viertel", "über Dorf")
    c.execute("create table if not exists lage_grob(id text, x real, y real, quelle text)")
    c.executemany("insert into lage values (?,?,?,?)", [r for r in neu if not r[3].startswith(tuple("abgeleitet " + g for g in grob))])
    c.executemany("insert into lage_grob values (?,?,?,?)", [r for r in neu if r[3].startswith(tuple("abgeleitet " + g for g in grob))])
    return len(neu)


def _viertel_der_strassen(c):
    """[(viertel-id, Liste der Punkte)] aus den Straßen mit „liegt in“ Viertel, Teilgebiet oder Dorf."""
    out = []
    for s, v, art in c.execute("select d.name, b.zu, z.art from beziehung b join ding d on d.id=b.von join ding z on z.id=b.zu "
                               "where b.art='liegt_in' and d.art in ('straße','platz') and z.art in ('viertel','dorf','teilgebiet')"):
        for (pk,) in c.execute("select punkte from strassenverlauf where lower(strasse)=lower(?)", (s,)):
            out.append((v, json.loads(pk)))
    return out


def _abstand(p, punkte):
    best = 1e18
    for (ax, ay), (bx, by) in zip(punkte, punkte[1:]):
        dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy
        t = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / l2)) if l2 else 0
        best = min(best, math.hypot(ax + dx * t - p[0], ay + dy * t - p[1]))
    return best


def _innen(p, poly):
    x, y = p; innen = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: innen = not innen
    return innen


def _ring():
    """Neustadt ist die Altstadt innerhalb des Rhiannonrings (Stadtband, Gliederung); der Ring als Vieleck."""
    try:
        v = json.load(open(os.path.join(HIER, "Strassenregister.json"), encoding="utf-8"))["strassen"]["Rhiannonring"]["verlauf"]
        return v[0] if len(v) == 1 and v[0][0] == v[0][-1] else None
    except Exception:
        return None


def pruefen():
    import weltdb
    c = weltdb.verbindung()
    ding = {i: (art, n) for i, art, n in c.execute("select id, art, name from ding")}
    hat = {i for (i,) in c.execute("select distinct id from lage")}
    f = {"ohne": [], "viertel": [], "nummer": [], "beschriftung": []}
    # (a) ohne Punkt
    for i, (art, n) in sorted(ding.items(), key=lambda x: (x[1][0], x[1][1].lower())):
        if art == "bauwerk" and not c.execute("select 1 from eigenschaft where id=? and schluessel='nummer'", (i,)).fetchone():
            continue   # Sammeleinträge des Gebäudeführers (Wohngebiete, Fachwerkgassen) sind keine Punkte
        if art in ARTEN + ("bauwerk", "adresse") and i not in hat and not weltdb.lage(i):
            g = c.execute("select quelle from lage_grob where id=?", (i,)).fetchone()
            f["ohne"].append(f"{n} ({art})" + (f" · grob {g[0][len('abgeleitet '):]}" if g else ""))
    # (b) Punkt außerhalb des genannten Viertels
    vs = _viertel_der_strassen(c); bekannt = {v for v, _ in vs}; ring_ = _ring()
    for i, v, vn in c.execute("select b.von, b.zu, z.name from beziehung b join ding z on z.id=b.zu where b.art='liegt_in' "
                              "and z.art in ('viertel','dorf','teilgebiet') order by b.von"):
        if ding.get(i, ("",))[0] not in ("bauwerk", "betrieb", "adresse", "platz", "organisation", "verein") or v not in bekannt: continue
        p = _punkt(c, i)
        if not p: continue
        ring = ring_ if ring_ and (vn == "Neustadt" or _innen(p, ring_)) else None
        if ring:   # Neustadt: drinnen gehört dazu, draußen nicht
            if (vn == "Neustadt") == _innen(p, ring): continue
            f["viertel"].append(f"{ding[i][1]} ({ding[i][0]}): laut Band in {vn}, auf dem Plan "
                                + ("innerhalb" if _innen(p, ring) else "außerhalb") + " des Rhiannonrings"); continue
        d_v = min((_abstand(p, pk) for vv, pk in vs if vv == v), default=1e18)
        naechst = min(((_abstand(p, pk), vv) for vv, pk in vs), default=(0, None))
        # Grenzlage: Die nächste Straße des genannten Viertels ist höchstens 150 m weiter als die nächste überhaupt
        # (Trainingszentrum: Unterstadt 219 m, Klosterbrunn 191 m – am Rand, kein Widerspruch)
        if d_v > 120 and d_v - naechst[0] > 150:
            f["viertel"].append(f"{ding[i][1]} ({ding[i][0]}): laut Band in {vn}, auf dem Plan bei {ding.get(naechst[1], ('', '?'))[1]}")
    # (c) Hausnummer, die der Plan an dieser Straße nicht kennt
    for i, n in c.execute("select id, name from ding where art='adresse' order by name"):
        m = re.match(r"^(.*?)\s+(\d+)\s?([a-z])?(?:[–-]\d+)?$", n)
        if not m or not c.execute("select 1 from strassenverlauf where lower(strasse)=lower(?)", (m[1],)).fetchone(): continue
        nr = m[2] + (m[3] or "")
        da = c.execute("select 1 from hausnummer where lower(strasse)=lower(?) and (nummer=? or nummer like ? or nummer like ?)",
                       (m[1], nr, nr + "–%", "%–" + nr)).fetchone()
        quelle = [q for (q,) in c.execute("select quelle from lage where id=?", (i,))]
        if not da and "Straßenregister" not in quelle and not any(q.startswith("abgeleitet über Haus") for q in quelle):   # Haus mit eigenem Punkt
            f["nummer"].append(f"{n}: Hausnummer {nr} steht nicht an der {m[1]} auf dem Plan")
    # (d) Beschriftungen ohne Gegenstück
    # Beschriftungen, die im Kanon nicht vorkommen (weder als Ding noch im Text eines Bands oder einer Erzählgrundlage)
    al = {a.lower() for (a,) in c.execute("select name from alias")} | {n.lower() for _, n in ding.values()}
    import glob
    kanon = " ".join(open(x, encoding="utf-8").read() for x in sorted(glob.glob(os.path.join(B, "*.md")))
                     + sorted(glob.glob(os.path.join(HIER, "..", "Erzählgrundlagen", "*.md")))).lower()
    for (t,) in c.execute("select distinct text from beschriftung order by text"):
        if t.lower() not in al and t.lower() not in kanon: f["beschriftung"].append(t)
    zahl = {a: sum(1 for i in ding if ding[i][0] == a) for a in ARTEN}
    mit = {a: sum(1 for i in hat if ding.get(i, ("",))[0] == a) for a in ARTEN}
    abg = {q: n for q, n in c.execute("select quelle, count(*) from lage where quelle like 'abgeleitet über%' group by quelle")}
    return f, zahl, mit, abg


def schreiben(f, zahl, mit, abg):
    import datetime
    z = ["---", "dokumentart: arbeit", "---", "# Karte Firbrook II", "",
         f"*Stand {datetime.date.today().isoformat()}. Erzeugt von `Werkzeuge/karte_db.py` nach jedem Push. Arbeitsliste, kein Kanon.*", "",
         "**Punkte auf dem Stadtplan:** " + " · ".join(f"{a.capitalize()} {mit[a]} von {zahl[a]}" for a in ARTEN)
         + (" · davon abgeleitet " + str(sum(abg.values())) if abg else ""), ""]
    titel = {"ohne": "Ohne Punkt auf dem Stadtplan", "viertel": "Punkt außerhalb des Viertels laut Band",
             "nummer": "Hausnummer nicht auf dem Plan", "beschriftung": "Beschriftung des Plans, die im Kanon nicht vorkommt"}
    for k, t in titel.items():
        z += [f"## {t} ({len(f[k])})", ""] + [f"- {x}" for x in f[k]] + [""]
    import weltdb
    c = weltdb.verbindung()
    abl = [f"- {n} ({a}) · {q[len('abgeleitet über '):]}" for n, a, q in c.execute(
        "select d.name, d.art, l.quelle from lage l join ding d on d.id=l.id where l.quelle like 'abgeleitet über%' order by d.art, d.name")]
    z += [f"## Abgeleitete Punkte ({len(abl)})", "", "*Aus Adresse, Haus, Ort oder Text der Bände; „Straße“ heißt Mitte des Verlaufs, "
          "„Viertel“ und „Dorf“ nur grob.*", ""] + abl + [""]
    os.makedirs(os.path.dirname(LISTE), exist_ok=True)
    open(LISTE, "w", encoding="utf-8").write("\n".join(z))


if __name__ == "__main__":
    if sys.argv[1:2] == ["pruefen"]:
        f, zahl, mit, abg = pruefen()
        if "--schreiben" in sys.argv: schreiben(f, zahl, mit, abg)
        print("Karte: " + " · ".join(f"{a} {mit[a]}/{zahl[a]}" for a in ARTEN) + " · " +
              ", ".join(f"{k} {len(v)}" for k, v in f.items()))
        if "--schreiben" not in sys.argv:
            for k, v in f.items():
                print(f"== {k}"); print("\n".join("  " + x for x in v[:60]))
    else:
        print(__doc__)
