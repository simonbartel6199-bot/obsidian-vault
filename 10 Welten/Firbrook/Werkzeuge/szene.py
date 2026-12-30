#!/usr/bin/env python3
"""Szenenpaket: alles, was eine Szene braucht, in einem Block – statt die Erzählgrundlagen ganz zu lesen.

Aufruf im Ordner Werkzeuge:
  python3 szene.py --zeit "2026-12-21 07:30" --ort "Zunftgasse 14" --figuren "Esme, Simon" [--aus datei.md]

--figuren: Vor- oder volle Namen (die acht und jede Person aus personen_ids.json). --ort: Adresse, Gebäude, Platz
oder Viertel, so wie er in den Bänden heißt. Ausgabe nach stdout oder --aus.

Inhalt: Zeit und Licht am Ort · Wetter (heute, Vortag, Vorhersage) · Termine des Tages, laut Kalender jetzt, nächstes
persönliches und allgemeines Ereignis · Sport des Tages · je Figur Stimme (Stimmenbuch), Alltag (Vollprofil XIV),
Kleiderschrank kurz, Fahrzeuge, Wohnort und Wege · letzter Stand je Figur (wo zuletzt, mit wem, Weg hierher, Kleidung des Tages) · Beziehungen zwischen den Anwesenden und ihr Umfeld · der Ort in Bänden und
Netzen · was die Figuren schon erlebt und geschrieben haben (Chroniken, Nachrichtenprotokoll) · Fundstellen zum
gezielten Nachlesen · Nahverkehr am Ort: nächste Haltestellen, was zur Uhrzeit fährt. Liest nur."""
import os, re, sys, json, glob, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sport_gemeinsam as SG, wetter, sonne, termine, ligen

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.join(HIER, "..")
B = os.path.join(WELT, "Bände"); E = os.path.join(WELT, "Erzählgrundlagen"); G = os.path.join(WELT, "Garderobe")
WT = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MON = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
SIEBEN = {"Simon": "Simon Bartel", "Esme": "Esme Bartel", "Justine": "Justine Charbonneau", "Maëlle": "Maëlle Thibodeau",
          "Tristan": "Tristan Gallant", "Rhiannon": "Rhiannon MacPherson", "Cilian": "Cilian MacPherson",
          "Senara": "Senara O'Halloran"}
_T = {}


def lies(pfad):
    if pfad not in _T:
        t = open(pfad, encoding="utf-8").read() if os.path.exists(pfad) else ""
        # Kopf nur mit der Dokumentart (24.12.2026) als Leerzeilen: Zeilennummern bleiben, Leser sehen keinen Kopf
        _T[pfad] = re.sub(r"\A---\ndokumentart: \w+\n---\n", "\n\n\n", t)
    return _T[pfad]


def abschnitt(text, kopf_rx):
    """Text eines Abschnitts ab der Überschrift (Regex), bis zur nächsten Überschrift gleicher oder höherer Ebene."""
    m = re.search(r"^(#{1,6}) " + kopf_rx + r".*$", text, re.M)
    if not m: return ""
    ebene = len(m[1]); rest = text[m.end():]
    n = re.search(r"^#{1," + str(ebene) + r"} ", rest, re.M)
    return (m[0] + rest[:n.start()] if n else m[0] + rest).strip()


def absaetze(text):
    return [a.strip() for a in re.split(r"\n\s*\n", text) if a.strip()]


def ascii_name(n):
    return n.replace("ë", "e").replace("é", "e").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace(" ", "_").replace("'", "")


# ---------------- Figuren ----------------
def figuren_lesen(angabe):
    reg = [p for p in json.load(open(os.path.join(HIER, "personen_ids.json"), encoding="utf-8"))["personen"]
           if p.get("status") in (None, "aktiv")]   # verwaiste Kennungen (Notiz umbenannt) nicht mehr zuordnen
    out = []
    for teil in [t.strip() for t in angabe.split(",") if t.strip()]:
        voll = SIEBEN.get(teil, teil)
        treffer = [p for p in reg if p["name"] == voll] or [p for p in reg if p["name"].split()[0] == teil]
        if not treffer:
            try:
                import weltdb
                ids = [i for i in weltdb.finde(voll) if i.startswith("FB-P")]
                treffer = [p for p in reg if p["id"] in ids]
            except Exception:
                pass
        if not treffer: out.append(dict(name=voll, id="?", sieben=voll in SIEBEN.values())); continue
        p = treffer[0]
        out.append(dict(name=p["name"], id=p["id"], sieben=p["name"] in SIEBEN.values(), mehrdeutig=len(treffer) > 1,
                        rolle=p.get("rolle", ""), notiz=p.get("notiz", "")))
    return out


def vorname(f): return f["name"].split()[0]


# ---------------- Bausteine ----------------
def zeit_licht(t, ort, figs):
    d = t.date(); tg = sonne.tagesgang(d)
    hm = t.hour * 60 + t.minute; mi = tg["_min"]
    if hm < mi["daemmerung_von"] or hm > mi["daemmerung_bis"]: licht = "dunkel (vor der Dämmerung oder nach ihrem Ende)"
    elif hm < mi["aufgang_von"]: licht = "Morgendämmerung, die Sonne ist noch nicht aufgegangen"
    elif hm > mi["aufgang_bis"]: licht = "Abenddämmerung, die Sonne ist untergegangen"
    else: licht = "Tag"
    # Sonne über den Graten am nächsten bekannten Ort
    orte = list(sonne.ORTE)
    wahl = next((o for o in orte if o.split()[0].lower() in ort.lower()), None)
    if not wahl:
        for f in figs:
            if f["sieben"]:
                w = wohnort(f["name"])
                wahl = next((o for o in orte if w and o.split()[0].lower() in w.lower()), None)
                if wahl and any(x in ort.lower() for x in ("zuhause", "zu hause", "wohnung", "haus", "hof")): break
                wahl = None
    wahl = wahl or "Hauptplatz"
    a, b = sonne.zeiten(wahl, d)
    ueber = a and (int(a.split(":")[0]) * 60 + int(a.split(":")[1]) <= hm <= int(b.split(":")[0]) * 60 + int(b.split(":")[1]))
    return [f"- **{WT[d.weekday()]}, {d.day}. {MON[d.month - 1]} {d.year} · {t.strftime('%H:%M')} Uhr** ({'Sommerzeit' if sonne.sommerzeit(d) else 'Winterzeit'})",
            f"- Dämmerung {tg['daemmerung']} · Aufgang {tg['aufgang']} · Untergang {tg['untergang']} · Dämmerung bis {tg['daemmerung_ende']} (astronomisch)",
            f"- Sonne über den Graten ({wahl}): " + (f"{a}–{b}" if a else "heute keine") + f" · jetzt: **{licht}**" +
            ("" if licht != "Tag" else (", Sonne über den Graten" if ueber else ", Sonne hinter den Graten (Schatten im Tal)"))]


def wetter_teil(t):
    tage = wetter.rechnen(t.date() + dt.timedelta(days=2))
    idx = {x["tag"]: x for x in tage}; d = t.date()
    out = []
    for k, label in ((-1, "gestern"), (0, "heute"), (1, "morgen"), (2, "übermorgen")):
        x = idx.get(d + dt.timedelta(days=k))
        if x:
            zeile = wetter.zeile(x).strip("|").split("|")
            out.append(f"- {label}: {zeile[1].strip()} · {zeile[2].strip()} · Neuschnee {zeile[4].strip()} · Schneehöhe Stadt/Vorland {zeile[5].strip()} · {zeile[6].strip()}" + (f" · {zeile[7].strip()}" if zeile[7].strip() else ""))
    return out


def regel_am(regel, d):
    """Terminregel für einen bestimmten Tag: Von „…wochenenden ab 15 Uhr, unter der Woche ab 17 Uhr“ gilt Montag bis Freitag
    nur „ab 17 Uhr“ (Simon, 30.12.2026)."""
    m = re.search(r"unter der woche ab (\d{1,2})(?::(\d{2}))? uhr", regel.lower())
    return f"ab {m[1]}{':' + m[2] if m[2] else ''} Uhr" if m and d.weekday() < 5 else regel


def zeit_von(regel, d=None):
    """(Beginn, Ende) in Minuten aus einer Terminregel, sonst None; mit Tag d zählt die Zeit dieses Wochentags (regel_am)."""
    if d is not None: regel = regel_am(regel, d)
    r = regel.replace("–", " bis ")
    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*bis\s*(\d{1,2})(?::(\d{2}))?\s*Uhr", r)
    if m: return int(m[1]) * 60 + int(m[2] or 0), int(m[3]) * 60 + int(m[4] or 0)
    m = re.search(r"ab (\d{1,2})(?::(\d{2}))?\s*Uhr", r)
    if m: a = int(m[1]) * 60 + int(m[2] or 0); return a, a + 180
    m = re.search(r"(\d{1,2})(?::(\d{2}))\s*Uhr|(\d{1,2}) Uhr", r)
    if m:
        a = (int(m[1]) * 60 + int(m[2])) if m[1] else int(m[3]) * 60; return a, a + 60
    return None


def termine_teil(t, figs):
    d = t.date(); hm = t.hour * 60 + t.minute
    ts = termine.am_tag(d)
    namen = {f["name"] for f in figs}
    oeff = [x for x in ts if x["quelle"] == "Stadt" and x["abschnitt"] != "Laufende Termine"]
    pers = [x for x in ts if x["quelle"] != "Stadt" and x["abschnitt"] in namen]
    out = ["**Öffentlich heute:** " + (" · ".join(f"{x['was']} ({x['regel']})" for x in oeff) or "nichts Besonderes")]
    jetzt = []
    for x in pers:
        z = zeit_von(x["regel"], d)
        if z and z[0] <= hm < z[1]: jetzt.append(x)
    out.append("**Laut Kalender gerade (prüfen, ob die Szene dazu passt):** " +
               (" · ".join(f"{x['abschnitt'].split()[0]}: {x['was']} ({x['regel']})" for x in jetzt) or "nichts"))
    out.append("**Persönlich heute:** " + (" · ".join(f"{x['abschnitt'].split()[0]}: {x['was']} ({x['regel']})" for x in pers) or "nichts"))
    out.append("**Ereigniszeile für diesen Abschnitt:** " + ereigniszeile(t, figs))
    return out


def uhr(m):
    return f"{m // 60}:{m % 60:02d} Uhr" if m % 60 else f"{m // 60} Uhr"


VARIANTEN = {}   # je Vorname: [ganze Angabe, was gerade läuft, nächster Termin] der letzten Ereigniszeile (für die Kapitelprüfung)


def ereigniszeile(t, figs):
    """*Öffentlich: nächster öffentlicher Termin · Vorname: nächster Termin · …* – je Abschnitt, ab der Uhrzeit des Abschnitts.
    Öffentlich zählt nicht, was jeden Tag stattfindet (Glockenspiel, Laufendes); persönlich zählt nur, was eine Uhrzeit hat oder
    an einem späteren Tag liegt."""
    d = t.date(); hm = t.hour * 60 + t.minute
    tage = [termine.am_tag(d + dt.timedelta(days=k)) for k in range(15)]
    taeglich = set.intersection(*[{x["was"] for x in tg if x["quelle"] == "Stadt"} for tg in tage[:3]])
    try:
        import motorsport
        rennen = sorted(motorsport.sitzungen(), key=lambda x: x["beginn"])
    except Exception:
        rennen = []
    tw = lies(os.path.join(B, "Themenband_Weihnachten_und_Advent.md")).split("**Der lebendige Adventskalender.**")
    fenster = {}
    if len(tw) > 1:
        for z in tw[1].split("\n"):
            mm = re.match(r"^\| (\d+) \|", z)
            if mm: fenster[int(mm[1])] = re.sub(r" \(ST-\d+\)", "", SG_zellen(z)[1].strip())
    namen = {f["name"]: vorname(f) for f in figs}
    oeff = None; pers = {}; lauf = {}; lauf_was = {}; pers_was = {}
    for k, tg in enumerate(tage):
        tag = d + dt.timedelta(days=k)
        kand = []
        for x in tg:
            z = zeit_von(x["regel"], tag); beg = z[0] if z else None; gegen = False
            if beg is None and re.search(r"\babends?\b", x["regel"].lower()):
                # „abends“ ohne Uhrzeit: bei Einbruch der Dunkelheit, Ende der bürgerlichen Dämmerung auf die Viertelstunde
                beg = int(round(sonne.tagesgang(tag)["_min"]["daemmerung_bis"] / 15) * 15); gegen = True
            if x["regel"].lower().startswith("rennwochenenden") and rennen:
                serie = next((n for n in ("Cuprennen", "Tourenwagen", "Formelserie") if n.lower()[:6] in x["regel"].lower()), None)
                nx = next((q for q in rennen if (not serie or q["serie"] == serie) and q["beginn"] > t), None)
                if not nx or nx["beginn"].date() != tag: continue
                beg = nx["beginn"].hour * 60 + nx["beginn"].minute; x = dict(x, was=f"{nx['name']} ({nx['serie']})")
            if k == 0:
                laeuft = x["quelle"] != "Stadt" and beg is not None and z and z[1] > hm   # persönlicher Termin, der gerade läuft
                if beg is not None and beg < hm and not laeuft: continue   # was genau jetzt beginnt, zählt noch
                if beg is None and not (x["quelle"] == "Stadt" and (hm < 12 * 60 or "abend" in x["regel"].lower())): continue
            kand.append((beg if beg is not None else 24 * 60, dict(x, _gegen=gegen, _bis=z[1] if (k == 0 and beg is not None and beg < hm) else None)))
        for m, x in sorted(kand, key=lambda e: e[0]):
            vor = "" if k == 0 else WT[tag.weekday()] + " "
            was = re.split(r":\s|;", x["was"])[0].strip()   # nur am Doppelpunkt mit Leerzeichen kürzen, nicht in Uhrzeiten
            if x["quelle"] != "Stadt":
                # gilt am Tag eine Adventsfassung desselben Termins (gleiches erstes Wort), deren Wortlaut nehmen
                erst = was.split()[0].rstrip(",")
                adv = next((y for y in tg if y is not x and y.get("abschnitt") == x.get("abschnitt") and "advent" in y["regel"].lower()
                            and y["was"].split()[0].rstrip(",") == erst), None)
                if adv: was = re.split(r":\s|;", adv["was"])[0].strip()
            # Zusätze für einen bestimmten Tag nur an diesem Tag zeigen
            for wort, (mo, ta) in (("Heiligabend", (12, 24)), ("Silvester", (12, 31))):
                if (tag.month, tag.day) != (mo, ta): was = re.sub(r",\s*(?:an|am|zu)\s+" + wort + r"[^,;]*", "", was)
            if was.startswith("Der lebendige Adventskalender") and tag.month == 12 and tag.day in fenster:
                was = f"Adventsfenster: {fenster[tag.day]}"
            zeit = ("gegen " if x.get("_gegen") else "") + uhr(m) + " " if m < 24 * 60 and uhr(m).replace(" Uhr", "") not in was else ""
            if x.get("_bis") is not None:   # läuft gerade: „Laden bis 18 Uhr“ statt der Anfangszeit
                zeit = ""; was = re.sub(r"\s+geöffnet$", "", was)
                if not re.search(r"\bbis\b", was): was = f"{was} bis {uhr(x['_bis'])}"
            text = f"{vor}{zeit}{was}".strip()
            if x["quelle"] == "Stadt":
                woechentlich = re.match(r"(montags|dienstags|mittwochs|donnerstags|freitags|samstags|sonntags|werktags|täglich)\b", x["regel"].lower())
                if oeff is None and x["abschnitt"] != "Laufende Termine" and not woechentlich and (x["was"] not in taeglich or was.startswith("Adventsfenster")): oeff = text
            elif x["abschnitt"] in namen and x.get("_bis") is not None:
                if x["abschnitt"] not in lauf: lauf[x["abschnitt"]] = text; lauf_was[x["abschnitt"]] = x["was"]
            elif x["abschnitt"] in namen and x["abschnitt"] not in pers:
                pers[x["abschnitt"]] = text; pers_was[x["abschnitt"]] = x["was"]
        if oeff and len(pers) == len(namen): break
    # was gerade läuft, steht vor dem nächsten Termin: „Sprechstunde bis 12 Uhr, 14 Uhr Rollende Praxis“
    VARIANTEN.clear()
    for n in namen:
        naechst = None if (n in lauf and pers_was.get(n) == lauf_was.get(n)) else pers.get(n)   # derselbe Termin am Folgetag zählt nicht
        teile_n = [v for v in (lauf.get(n), naechst) if v]
        if teile_n:
            VARIANTEN[namen[n]] = [", ".join(teile_n)] + teile_n
            pers[n] = ", ".join(teile_n)
    teile = [f"Öffentlich: {oeff or '–'}"] + [f"{namen[n]}: {pers[n]}" for n in namen if n in pers]
    return "*" + " · ".join(teile) + "*"


def sport_teil(t):
    try:
        import sport
        saison = sport.saison_fuer(t.date())
        ab = dt.datetime.combine(t.date(), dt.time(0, 0)); heute = t.strftime("%d.%m.%Y")
        res = [z for z in ligen.blatt(saison, ab, 1)[0] if heute in z.split("\n")[0]] if saison else []
        try:
            import motorsport
            res += [z for z in motorsport.blatt(ab, 1)[0] if heute in z.split("\n")[0] or t.strftime("%d.%m.") in z.split("\n")[0]]
        except Exception as e:
            res.append(f"*(Motorsport nicht gerechnet: {e})*")
        return res
    except Exception as e:
        return [f"*(Sport nicht gerechnet: {e})*"]


def wohnort(name):
    for l in lies(os.path.join(E, "Projektblatt_Storytelling_Firbrook.md")).split("\n"):
        if l.startswith(f"| {name} |"): return l.split("|")[2].strip() + ", " + l.split("|")[3].strip()
    return ""


def figur_teil(f, t, wetter_heute, ort=""):
    out = [f"### {f['name']} [{f['id']}]"]
    if f.get("mehrdeutig"): out.append("*Name mehrdeutig – ID prüfen.*")
    if not f["sieben"]:
        sb = abschnitt(lies(os.path.join(E, "Stimmenbuch_Firbrook.md")), re.escape(f["name"]))
        if sb: out.append(sb.split("\n", 1)[1].strip())
        for datei in sorted(glob.glob(os.path.join(B, "Buch_der_Menschen_*.md"))):
            for l in lies(datei).split("\n"):
                if l.startswith(f"**{f['name']} ("): out.append(f"- {l[:400]} ([[{os.path.basename(datei)[:-3]}]])")
        for datei in sorted(glob.glob(os.path.join(B, "Kurzprofil*.md"))):
            kp = abschnitt(lies(datei), re.escape(f["name"]) + r"\s*$")
            if not kp: continue
            for kap in (r"II · ", r"III · ", r"VII · "):
                teil = abschnitt(kp, kap)
                if teil: out.append(f"**{teil.split(chr(10), 1)[0].lstrip('# ')}** ([[{os.path.basename(datei)[:-3]}]])\n" + teil.split("\n", 1)[1].strip())
            break
        if f.get("notiz"): out.append(f"- Notiz: [[{f['notiz']}]]")
        return out
    sb = abschnitt(lies(os.path.join(E, "Stimmenbuch_Firbrook.md")), re.escape(f["name"]))
    if sb: out.append(sb.split("\n", 1)[1].strip())
    vp_datei = os.path.join(B, f"Vollprofil_{ascii_name(f['name'])}.md")
    vp = lies(vp_datei)
    alltag = abschnitt(vp, r"XIV · ")
    if alltag:
        gew = [a for a in absaetze(alltag.split("\n", 1)[1]) if alltag_passt(a, t)]
        out += ["", "**Alltag heute (Vollprofil XIV, Auszug):**", *gew]
        jetzt = alltag_jetzt([a for a in gew if not re.match(r"\*\*Erreichbar", a)], t)
        try:
            import weltdb
            ft = weltdb.feiertage(t.year).get(t.date())
        except Exception:
            ft = None
        if jetzt: out += ["", f"**Um {t.strftime('%H:%M')} laut Alltag** (Auskunft, keine Pflicht{'; heute ist Feiertag: ' + ft + ', der Alltag gilt dann meist nicht' if ft else ''}): " + " ".join(jetzt)]
    kap = re.findall(r"^### ([IVX]+ · .+)$", vp, re.M)
    if kap: out.append(f"*Vollprofil zum Nachlesen: [[{os.path.basename(vp_datei)[:-3]}]] – " + " · ".join(kap) + "*")
    w = wohnort(f["name"])
    if w: out.append(f"**Wohnort:** {w}")
    wege = [l for l in lies(os.path.join(E, "Projektblatt_Storytelling_Firbrook.md")).split("\n") if l.startswith(f"| {vorname(f)} |") or l.startswith(f"| {vorname(f)},") or (l.startswith("| Rhiannon, Cilian") and vorname(f) in ("Rhiannon", "Cilian"))]
    if wege: out.append("**Wege:** " + " · ".join(" ".join(c.strip() for c in SG_zellen(l)[1:5] if c.strip()) for l in wege))
    aus = abschnitt(vp, r"XII · ")
    if aus:
        ortart = ("Renn|Helm" if re.search(r"Ring|Fahrerlager|Rennstrecke|Boxen", ort) else
                  "Feuerwehr|Melde|Einsatz|Funk" if re.search(r"Wache|Einsatz|Feuerwehr", ort) else "^$")
        reihen = [z for z in aus.split("\n") if z.startswith("| ") and not z.startswith("| Gegenstand") and
                  (re.search(ortart, SG_zellen(z)[0] + SG_zellen(z)[1]) or (re.search(r"\b(am|um den|auf der|in der Hosen|in der Jacken)\b", SG_zellen(z)[-1])
                   and not re.search(r"Auto|Reisemobil|Rad|Wagen|Camper|Motorrad|Gitarre|Schlagzeug|Kamera", SG_zellen(z)[0])))]
        if reihen: out += ["", "**Dabei und am Ort gebraucht (Vollprofil XII):**", "| Gegenstand | Modell | Besonderheit | Standort |", "|---|---|---|---|", *reihen]
    ks = lies(os.path.join(G, f"Kleiderschrank {f['name']}.md"))
    if ks:
        stil = abschnitt(ks, r"2 · Stilbeschreibung")
        stil = absaetze(stil.split("\n", 1)[1])[0][:500] if stil else ""
        teile = []
        inv = abschnitt(ks, r"8 · Inventar")
        for kopf in re.findall(r"^### ([IVX]+ · .+)$", inv, re.M):
            if re.search(r"Zeit alleine|Nacht|Dessous|Unterwäsche", kopf): continue
            if re.search(r"Laufen|Sport", kopf) and not re.search(r"Lauf|Sport|Halle|Training|Stadion", ort): continue
            stuecke = re.findall(r"^\*\*\d+ · [IVX]+ · \w+ · (.+?)\*\*", abschnitt(inv, re.escape(kopf)), re.M)
            if stuecke: teile.append(f"{kopf.split(' · ', 1)[1]}: " + ", ".join(s.title() for s in stuecke))
        for nr_, titel in re.findall(r"^## (\d+) · (.+)$", ks, re.M):
            if int(nr_) < 9 or re.search(r"Zeit alleine|Nacht|Dessous|Unterwäsche", titel): continue
            if re.search(r"Christmas|Weihnacht", titel) and not weihnachtszeit(t.date()): continue
            stuecke = re.findall(r"^\*\*\d+ · \w+ · (.+?)\*\*", abschnitt(ks, re.escape(f"{nr_} · {titel}")), re.M)
            if stuecke: teile.append(f"{titel}: " + ", ".join(s.strip("„“\"") for s in stuecke))
        out += ["", f"**Kleidung** (Wetter heute: {wetter_heute}) – Stil: {stil}", *[f"- {x}" for x in teile],
                f"*Ganz: [[Kleiderschrank {f['name']}]] (Schuhe, Accessoires, Frisuren)*"]
    try:   # Fahrzeuge aus dem Fuhrparkdokument Privatfahrzeuge (über die Weltdatenbank)
        import weltdb
        db = weltdb.verbindung(); fz = []
        for (z,) in db.execute("select zu from beziehung where von=? and art in ('haelt','faehrt_rennwagen')", (f.get("id", ""),)):
            d = weltdb.ding(z); e = d["eigenschaften"]
            fz.append(f"{d['name']}" + (f", {e['ausfuehrung'][0]}" if e.get("ausfuehrung") else "") + (f", heißt {e['spitzname'][0]}" if e.get("spitzname") else "")
                      + (f", {e['art'][0]}" if e.get("art") else "") + f", steht {e.get('stellplatz', ['?'])[0]}")
        if fz: out += ["", "**Fahrzeuge** (Fuhrparkdokument Privatfahrzeuge):", *[f"- {x}" for x in fz]]
    except Exception:
        pass
    return out


WTK = ["montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag", "sonntag"]


def weihnachtszeit(d):
    """Vom Samstag vor dem 1. Advent bis Dreikönig."""
    j = d.year if d.month >= 9 else d.year - 1
    weihn = dt.date(j, 12, 25); a1 = weihn - dt.timedelta(days=weihn.weekday() + 1 + 21)
    return a1 - dt.timedelta(days=1) <= d <= dt.date(j + 1, 1, 6)


ZAHLW = {"eins": 1, "ein": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10, "elf": 11, "zwölf": 12}
TAGESZEIT = [(r"\b(?:[Ff]rühmorgens|[Mm]orgens|[Aa]m Morgen|[Ff]rüh am Morgen|vor der Arbeit)\b", 5, 9),
             (r"\b(?:[Vv]ormittags|[Aa]m Vormittag)\b", 9, 12), (r"\b(?:[Mm]ittags|[Aa]m Mittag|[Zz]ur Mittagszeit|[Mm]ittagspause)\b", 12, 14),
             (r"\b(?:[Nn]achmittags|[Aa]m Nachmittag)\b", 13, 18), (r"\b(?:[Aa]bends|[Aa]m Abend|[Nn]ach Feierabend|[Ff]eierabend)\b", 18, 23),
             (r"\b(?:[Nn]achts|[Ii]n der Nacht|[Nn]ach Mitternacht)\b", 23, 29)]


def _stunden(satz):
    """Stundenbereiche, die ein Satz nennt: Tageszeiten, „um 19:30 Uhr“, „7 bis 19 Uhr“, „halb sieben“, „gegen fünf“."""
    b = [(a, e) for rx, a, e in TAGESZEIT if re.search(rx, satz)]
    for v, bis in re.findall(r"\b(\d{1,2})(?::\d\d)?\s*(?:bis|–|-)\s*(\d{1,2})(?::\d\d)?\s*Uhr", satz): b.append((int(v), int(bis)))
    for h in re.findall(r"(?<!bis )(?<!– )\b(\d{1,2})[:.](\d\d)\s*Uhr", satz): b.append((int(h[0]) + int(h[1]) / 60, int(h[0]) + int(h[1]) / 60 + 1.5))
    for wort, z in re.findall(r"\b(halb|um|gegen|kurz nach|kurz vor|bis)\s+(eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf)\b", satz):
        h = ZAHLW[z] - (1 if wort == "halb" else 0)
        if re.search(r"\b(?:[Aa]bends|[Nn]achmittags|[Aa]m Nachmittag|zurück)\b", satz) and h < 12 and h <= 9: h += 12
        b.append((h, h + 1))
    return b


def alltag_jetzt(absaetze_, t):
    """Sätze aus den heute passenden Absätzen von Vollprofil XIV, deren Tageszeit oder Uhrzeit die Stunde der Szene trifft (± 1 Stunde).
    Sätze nach einem fett gesetzten Wochentag („**Dienstags** ist …“) gelten nur an diesem Tag."""
    h = t.hour + t.minute / 60; out = []
    for a in absaetze_:
        a = re.sub(r"^\*\*[^*]+\*\*\s*", "", a)
        tag_nur = None
        for satz in re.split(r"(?<=[.!?])(?<!\bDr\.)(?<!\bSt\.)\s+", a):
            m = re.match(r"\*\*(\w+?)s?\*\*", satz)
            if m: tag_nur = next((i for i, w in enumerate(WTK) if m[1].lower().startswith(w[:5])), None)
            if tag_nur is not None and tag_nur != t.weekday(): continue
            for v, b in _stunden(satz):
                if v - 1 <= h <= b + 1 or v - 1 <= h + 24 <= b + 1:
                    out.append(re.sub(r"\*\*", "", satz)); break
    return out


def alltag_passt(absatz, t):
    """Absatz aus Vollprofil XIV passt zu Tag und Jahreszeit? Unklare Absätze bleiben drin."""
    m = re.match(r"\*\*([^*]+)\*\*", absatz)
    if not m: return True
    k = m[1].lower(); wd = t.weekday(); d = t.date()
    if "erreichbar" in k: return True
    if "advent" in k:
        weihn = dt.date(d.year, 12, 25); a1 = weihn - dt.timedelta(days=weihn.weekday() + 1 + 21)
        return a1 <= d <= dt.date(d.year, 12, 24)
    if "rennwochenende" in k: return 6 <= d.month <= 9 and wd >= 4
    if "wochenende" in k: return wd >= 5
    tage = [i for i, w in enumerate(WTK) if w in k]
    bis = re.search(r"(\w+?)s? bis (\w+?)s?\b", k)
    if bis and any(bis[1].startswith(w[:5]) for w in WTK) and any(bis[2].startswith(w[:5]) for w in WTK):
        a = next(i for i, w in enumerate(WTK) if bis[1].startswith(w[:5])); b = next(i for i, w in enumerate(WTK) if bis[2].startswith(w[:5]))
        return a <= wd <= b
    if tage: return wd in tage
    return True


def SG_zellen(l):
    return [c.replace("\\|", "|") for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))]


def beziehungen_teil(figs, ort=""):
    sieben = [vorname(f) for f in figs if f["sieben"]]
    alle = [vorname(f) for f in figs]
    pn = lies(os.path.join(E, "Privates_Netz_Firbrook.md")); out = []
    if len(sieben) >= 2:
        da = set(sieben)
        paar = lambda z: [(x, y) for x, y in re.findall(r"(\w+) [↔→] (\w+)", z)]
        passt = lambda z: any(x in da and y in da for x, y in paar(z))
        for blk in re.split(r"\n(?=#### )", abschnitt(pn, r"Tragend")):
            if blk.startswith("#### ") and passt(blk.split("\n", 1)[0]): out.append(blk.strip())
        for blk in (abschnitt(pn, r"Vorhanden"), abschnitt(pn, r"Lose")):
            for a in absaetze(blk):
                for z in a.split("\n"):
                    if (z.startswith("**") or z.startswith("- ")) and passt(z.split("—")[0].split(".")[0]): out.append(z)
        for blk in re.split(r"\n(?=### )", abschnitt(pn, r"5 · Konstellationen")):
            kopf = blk.split("\n", 1)[0]
            worte = [w for w in re.findall(r"[A-ZÄÖÜ][\wäöüß'-]{3,}", ort)] or [ort]
            if kopf.startswith("### ") and sum(1 for n in da if n in kopf.split(":")[-1]) >= 2 and any(w in kopf.split(":")[0] for w in worte):
                out.append(blk.strip())
    # Spitznamen und Späße der Anwesenden
    sp = abschnitt(pn, r"6 · Spitznamen")
    rows = [z for z in sp.split("\n") if z.startswith("| ") and any(z.startswith(f"| {f['name']}") for f in figs)]
    if rows: out.append("**Spitznamen:**\n\n| Person | Wie | Von wem | Wer nicht |\n|---|---|---|---|\n" + "\n".join(rows))
    spaesse = abschnitt(pn, r"8 · Laufende Späße")
    for blk in re.split(r"\n(?=### )", spaesse):
        kopf = blk.split("\n", 1)[0]
        genannt = [n for n in SIEBEN if n in kopf]
        if (genannt and all(n in alle for n in genannt)) or ("Familie Bartel" in kopf and ("Simon" in alle or "Esme" in alle)):
            items = [z for z in blk.split("\n")[1:] if z.startswith("- ")]
            if " und " in kopf and len(genannt) >= 2 or "Familie" in kopf:
                out.append(blk.strip()); continue
            voll = [z for z in items if sum(1 for n in alle if n in z) >= 2]
            titel = [re.match(r"- \*\*(.+?)\*\*", z)[1].rstrip(".") for z in items if z not in voll and re.match(r"- \*\*(.+?)\*\*", z)]
            teil = [kopf] + voll + ([f"- weitere (ohne Anwesende, bei Bedarf nachlesen): {', '.join(titel)}"] if titel else [])
            out.append("\n".join(teil))
    wo = abschnitt(pn, r"9 · Wo und wie")
    for z in wo.split("\n"):
        if z.startswith("- ") and any(n in z for n in sieben) and z not in out: out.append(z)
    return out


def umfeld_teil(figs, ort, am_ort=""):
    """Je Figur nur die Verbindungen, die die Szene berühren (Ort, Leute am Ort, Anwesende); die übrigen nur als Namen."""
    um = lies(os.path.join(E, "Privates_Netz_Firbrook_Umfeld.md")); out = []
    worte = [w for w in re.findall(r"[A-ZÄÖÜ][\wäöüß'-]{3,}", ort)] or [ort]
    anwesend = {f["name"] for f in figs} | {vorname(f) for f in figs}
    for f in figs:
        if not f["sieben"]: continue
        blk = abschnitt(um, r"\d+ · " + re.escape(f["name"]))
        if not blk: continue
        rein, rest = [], []
        for z in blk.split("\n"):
            if not z.startswith("| ") or z.startswith("| Verbindung") or z.startswith("| **"): continue
            c = SG_zellen(z); wer = re.sub(r"^\w+ [↔→] ", "", c[0].strip()); kurz = re.sub(r" \(\d+\)$", "", wer)
            if any(w in z for w in worte) or kurz in am_ort or any(a in wer for a in anwesend if a != vorname(f)):
                rein.append(z)
            else: rest.append(kurz)
        teil = [f"**{f['name']}:**"]
        if rein: teil += ["| Verbindung | Woran sie hängt |", "|---|---|", *rein]
        if rest: teil.append("Weitere (bei Bedarf in [[Privates_Netz_Firbrook_Umfeld]] nachlesen): " + ", ".join(rest))
        out.append("\n".join(teil))
    return out


ORTSARTEN = ("betrieb", "verein", "bauwerk", "straße", "platz", "viertel", "teilgebiet", "dorf", "hof", "organisation", "gewässer", "wald", "wiese", "gipfel", "pass")


def ort_db(ort):
    """Der Ort laut Weltdatenbank: Kennung, Lage, Adresse, wer dort verbunden ist, wo er genannt wird."""
    try:
        import weltdb
        out = []
        for name, i in weltdb.im_text(ort, ORTSARTEN)[:3]:
            d = weltdb.ding(i); e = d["eigenschaften"]
            lage = [n for a, z, n in d["beziehungen"] if a == "liegt_in"]
            teile = [f"**{d['name']}** ({i}, {d['art']})"] + ([f"liegt in {', '.join(lage)}"] if lage else []) + \
                    ([f"Adresse {e['adresse'][0]}"] if e.get("adresse") else []) + ([f"Zeit {e['zeit'][0]}"] if e.get("zeit") else [])
            if d["art"] == "betrieb":
                fu = sorted({n for a, v, n in d["rueckwaerts"] if a == "fuehrt"}); ab = sorted({n for a, v, n in d["rueckwaerts"] if a == "arbeitet_bei"})
                teile += ([f"geführt von {', '.join(fu)}"] if fu else []) + ([f"dort arbeiten {', '.join(ab)}"] if ab else []) + \
                         ([f"Ruhetag {', '.join(e['ruhetag'])}"] if e.get("ruhetag") else [])
            out.append("- " + " · ".join(teile))
            leute = sorted({n for a, v, n in d["rueckwaerts"] if a in ("verbunden_mit", "liegt_an", "mitglied_von") and v.startswith("FB-P")})
            if leute: out.append(f"  - verbunden: {', '.join(leute[:15])}" + (f" (+{len(leute) - 15})" if len(leute) > 15 else ""))
            anker = []
            for b, a_, z in d["fundstellen"]:
                if f"[[{b}#{a_}]]" not in anker: anker.append(f"[[{b}#{a_}]]")
            if anker: out.append(f"  - genannt in: {' · '.join(anker[:10])}" + (f" (+{len(anker) - 10})" if len(anker) > 10 else ""))
        return (["**Der Ort laut Weltdatenbank:**"] + out) if out else []
    except Exception as e:
        return [f"*(Weltdatenbank nicht gelesen: {e})*"]


def ort_teil(ort):
    worte = [w for w in re.findall(r"[A-ZÄÖÜ][\wäöüß'-]{3,}", ort)] or [ort]
    out = ort_db(ort); fund = []
    for datei in sorted(glob.glob(os.path.join(B, "*.md"))):
        name = os.path.basename(datei)[:-3]
        if name.startswith(("Vollprofil_", "Kurzprofile_", "Ausnahmenregister", "Buch_der_Menschen")): continue
        teile = re.split(r"^(#{2,4} .+)$", lies(datei), flags=re.M)
        for i in range(1, len(teile) - 1, 2):
            h = teile[i].lstrip("#").strip()
            if ort in h or ort in teile[i + 1] or all(w in h for w in worte): fund.append(f"[[{name}#{h}]]")
    if fund: out.append("**Der Ort in den Bänden:** " + " · ".join(fund[:14]) + (f" · (+{len(fund) - 14})" if len(fund) > 14 else ""))
    leute = []
    for datei in sorted(glob.glob(os.path.join(B, "Oertliches_Netz_*.md")) + [os.path.join(B, "Buch_der_Menschen_Firbrook.md"), os.path.join(B, "Buch_der_Menschen_Doerfer.md")]):
        for z in lies(datei).split("\n"):
            if any(w in z for w in worte) and (re.match(r"^\| (?!Verbindung|---)", z) or re.match(r"^\*\*[^*]+ \(\d+\)", z)):
                leute.append(f"- {z[:260]} ({os.path.basename(datei)[:-3]})")
    if leute: out += ["**Leute und Verbindungen am Ort:**", *leute[:15], *(["- … weitere: Örtliches Netz lesen"] if len(leute) > 15 else [])]
    return out


WACHEN = {"Hauptwache": r"Hauptwache|Feuerwache(?! Nordwest)|Wache Kirchacker", "Wache Nordwest": r"Nordwest"}
TYPEN = r"ELW 1|ELW|HLF 20|HLF|DLK 23/12|DLK|Drehleiter|TLF 20/40|TLF|LF 20 KatS|LF 20|LF 16|LF 10|RW-K|RW|Rüstwagen|KdoW|WLF-Kran|WLF|Wechsellader|GW-Boot|GW-L|MTW"


def wache_von(ort):
    """Name der Feuerwache, in der der Ort liegt, sonst None."""
    for name, rx in WACHEN.items():
        if re.search(rx, ort or ""): return name
    return None


def stellplaetze(ort):
    """Stellplatzbelegung der Wache aus dem Organisationsband (maßgeblich), als Textzeilen und als Liste (Platz, Fahrzeug)."""
    w = wache_von(ort)
    if not w: return [], []
    ab = abschnitt(lies(os.path.join(B, "Organisationsband_Feuerwehr.md")), re.escape(w) + r"\s*$")
    if "**Stellplatzbelegung.**" not in ab: return [], []
    teil = ab.split("**Stellplatzbelegung.**", 1)[1].split("**Gebäudebuch", 1)[0].strip()
    plaetze = []
    for z in teil.split("\n"):
        c = [x.strip() for x in z.strip().strip("|").split("|")]
        for k in range(0, len(c) - 1, 3):
            if c[k].isdigit() and c[k + 1]: plaetze.append((int(c[k]), c[k + 1]))
    return ["**Stellplätze " + w + "** ([[Organisationsband_Feuerwehr#" + w + "]]): " + teil.split("\n", 1)[0],
            *[z for z in teil.split("\n")[1:] if z.strip()],
            "*Kommen Fahrzeuge vor: Platz und Nachbarn aus dieser Tabelle. „Daneben“ nur bei benachbarten Plätzen derselben Hallenhälfte.*"], sorted(plaetze)

JAHRESZEIT = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Frühjahr", 4: "Frühjahr", 5: "Frühjahr",
              6: "Sommer", 7: "Sommer", 8: "Sommer", 9: "Herbst", 10: "Herbst", 11: "Herbst"}


def hausbuch_teil(t, ort):
    """Spielt die Szene in einem Haus mit Hausbuch: die Räume am Ort und was das Hausbuch zur Jahreszeit sagt."""
    out = []
    for datei in sorted(glob.glob(os.path.join(B, "Hausbuch_*.md"))):
        txt = lies(datei); titel = next((z for z in txt.split("\n") if z.startswith("# ")), "").replace("# Hausbuch ", "").strip()
        tok = re.findall(r"[\wäöüß]+", titel)
        if not tok or not all(w.lower() in ort.lower() for w in tok): continue
        name = os.path.basename(datei)[:-3]
        rest = [w for w in re.findall(r"[A-ZÄÖÜ][\wäöüß]{3,}", ort) if w not in tok]
        jz = JAHRESZEIT[t.month]; jz_rx = {"Winter": r"\b[Ww]inter\b", "Frühjahr": r"\b(?:Frühjahr|Frühling)\b", "Sommer": r"\b[Ss]ommer\b", "Herbst": r"\b[Hh]erbst\b"}[jz]
        teile = re.split(r"^(#{2,4} .+)$", txt, flags=re.M); raeume = []; saetze = []
        for i in range(1, len(teile) - 1, 2):
            h = teile[i].lstrip("#").strip()
            for a in absaetze(teile[i + 1]):
                kopf = re.match(r"^\*\*([^*]+)\*\*", a)
                if rest and (any(w in h for w in rest) or (kopf and any(w in kopf[1] for w in rest))):
                    raeume.append(f"- {a[:420]}{'…' if len(a) > 420 else ''} ([[{name}#{h}]])")
                for satz in re.split(r"(?<=[.;])\s+", a):
                    if re.search(jz_rx, satz) and not satz.startswith("|"):
                        saetze.append(f"- {satz.strip()[:300]} ([[{name}#{h}]])")
        out.append(f"**Hausbuch:** [[{name}]]")
        if raeume: out += ["**Am Ort laut Hausbuch:**", *raeume[:8]]
        if saetze: out += [f"**Im {jz} laut Hausbuch** (gilt vor eigenen Bildern):", *list(dict.fromkeys(saetze))[:14]]
    return out


NACHBARN = {"Hauptplatz": ["Kathedrale", "Rathaus", "Grahams Brunnen"], "Zunftgasse": ["Hauptplatz"], "Litumaraplatz": ["Café Justine"]}


def heute_am_ort(t, ort):
    """Termine des Tages am Ort und in Hörweite, das Adventsfenster des Tages, die Stände des Weihnachtsmarkts am Ort."""
    d = t.date(); out = []
    worte = [w for w in re.findall(r"[A-ZÄÖÜ][\wäöüß'-]{3,}", ort)] or [ort]
    nah = worte + [n for w in worte for n in NACHBARN.get(w, [])]
    ts = [x for x in termine.am_tag(d) if any(w in (x.get("ort") or "") or w in x["was"] for w in nah)]
    if ts: out.append("**Termine heute am Ort und nebenan:** " + " · ".join(f"{x['was']} ({x['regel']}; {x.get('ort') or '–'})" for x in ts))
    tw = lies(os.path.join(B, "Themenband_Weihnachten_und_Advent.md"))
    if d.month == 12 and d.day <= 23:
        teil = tw.split("**Der lebendige Adventskalender.**", 1)[1] if "**Der lebendige Adventskalender.**" in tw else ""
        for z in teil.split("\n"):
            if z.startswith(f"| {d.day} |"):
                c = SG_zellen(z); out.append(f"**Adventsfenster heute, 18 Uhr:** {c[1].strip()} – {c[2].strip()}: {c[3].strip()}"); break
    if weihnachtszeit(d) and (d.month == 11 or d.day <= 24):
        wo = abschnitt(tw, r"3 · Der Weihnachtsmarkt der Stadt")
        for z in wo.split("\n"):
            if z.startswith("| **") and any(w in z for w in worte): out.append("**Weihnachtsmarkt hier:** " + " · ".join(c.strip().strip("*") for c in SG_zellen(z)[1:]))
        wt = {0: "Montag", 1: "Montag", 2: "Montag", 3: "Montag", 4: "Freitag", 5: "Freitag", 6: "Sonntag"}[d.weekday()]
        if d.day == 24: wt = "Heiligabend"
        for z in wo.split("\n"):
            if z.startswith(f"| {wt}"): out.append(f"**Markt offen:** {SG_zellen(z)[1].strip()}")
        st = abschnitt(tw, r"4 · Die Stände")
        for blk in re.split(r"\n(?=\*\*[^|*]+ \(\d+–\d+\)\*\*)", st):
            kopf = blk.strip().split("\n", 1)[0]
            if any(w in kopf for w in worte):
                reihen = [SG_zellen(z) for z in blk.split("\n") if re.match(r"^\| \d+ \|", z)]
                out.append(f"**Stände {kopf.strip('*')}:** " + " · ".join(f"{c[0].strip()} {c[1].replace('**', '').strip()} ({c[3].strip()})" for c in reihen))
    return out


def wissen_teil(figs, t=None):
    """Was schon geschehen ist: je Figur aus der Weltdatenbank (Chronik und Nachrichten, über die Kennung, bis zur Szene)."""
    out = []; alle = [vorname(f) for f in figs] + [f["name"] for f in figs]
    try:
        import weltdb
        bis = t.strftime("%Y-%m-%d %H:%M") if t else None
        for f in figs:
            g = weltdb.geschichte(f["id"], bis) if f.get("id", "?") != "?" else []
            if not g: continue
            out.append(f"**{f['name']}** (Chronik und Nachrichten bis zur Szene, letzte {min(10, len(g))} von {len(g)}):")
            for zeit, art, text, wie, wer, orte, i in g[-10:]:
                von = next((w for w in wer if not w.startswith("an ")), "")
                out.append(f"- {zeit[5:]} · " + (f"Nachricht {von} {next((w for w in wer if w.startswith('an ')), '')}: {text[:110]}" if art == "nachricht"
                                                  else f"[{wie}] {text[:150]}" + (f" · Ort: {', '.join(orte[:3])}" if orte else "")))
        for f in figs:   # Wissensstand: was schon geschehen ist, die Figur aber nicht weiß (letzte sechs)
            if f.get("id", "?") == "?": continue
            bekannt = {i for _, _, i, _, _ in weltdb.wissen(f["id"], bis)}
            fremd = [(z_, w_, tx) for z_, a_, tx, w_, _, _, i_ in weltdb.geschichte(None, bis) if a_ == "geschehen" and i_ not in bekannt]
            if fremd:
                out.append(f"**{f['name']} weiß noch nicht** (Chronik, nicht dabei und nicht erfahren; letzte {min(6, len(fremd))} von {len(fremd)}):")
                out += [f"- {z_[5:]} · [{w_}] {tx[:130]}" for z_, w_, tx in fremd[-6:]]
        quellen = (("Einsatzchronik_Firbrook.md", "Einsätze"),)
    except Exception as e:
        out.append(f"*(Weltdatenbank nicht gelesen: {e}; Chronik und Nachrichten aus den Dateien)*")
        quellen = (("Chronik_Firbrook.md", "Chronik"), ("Nachrichtenprotokoll_Firbrook.md", "Nachrichten"), ("Einsatzchronik_Firbrook.md", "Einsätze"))
    for datei, titel in quellen:
        zeilen = [z for z in lies(os.path.join(E, datei)).split("\n") if z.startswith("| ") and not z.startswith("| Datum") and any(n in z for n in alle)]
        if zeilen: out += [f"**{titel}** (letzte {min(12, len(zeilen))}):", *zeilen[-12:]]
    for datei in ("Sportchronik_Firbrook.md", "Motorsportchronik_Firbrook.md", "Wetterchronik_Firbrook.md"):
        fs = SG.festlegungen(datei)
        if fs: out.append(f"**Festlegungen {datei.split('_')[0]}:** " + " · ".join(f"{f['datum']:%d.%m.} {f['spiel']}: {f['was']}" for f in fs[-8:]))
    return out or ["*Noch nichts erzählt.*"]


def oeffnung_teil(t, ort):
    """Der Ort zur Uhrzeit: offen, zu oder unbekannt, laut Öffnungszeiten und Ruhetag der Bände."""
    try:
        import weltdb, datetime as dt_
        ist, tx = weltdb.offen(ort, dt_.datetime(t.year, t.month, t.day, t.hour, t.minute))
        return [f"- {ort} um {t:%H:%M}: " + {True: "offen", False: "zu", None: "keine Angabe in den Bänden"}[ist] + (f" ({tx})" if ist is not None else "")]
    except Exception as e:
        return [f"*(Öffnungszeiten nicht gelesen: {e})*"]


def geburtstage_teil(figs, t):
    """Geburtstage der Anwesenden und ihrer Familie und Freunde laut Netz in den nächsten 14 Tagen (Geburtsdaten der Bände)."""
    try:
        import weltdb
        db = weltdb.verbindung(); geb = weltdb.geburtstage()
        ids = {f["id"] for f in figs if f.get("id", "?") != "?"}
        ids |= {v for i in list(ids) for (v,) in db.execute("select von from beziehung where zu=? and art in ('elternteil_von','grosselternteil_von')", (i,))}
        ids |= {z for i in list(ids) for (z,) in db.execute("select zu from beziehung where von=? and art in ('verbunden_mit','verwandt_mit','elternteil_von','geschwister_von','partner_von','ehe_mit','grosselternteil_von')", (i,))}
        out = []
        for i in ids:
            g = geb.get(i)
            if not g: continue
            n = dt.date(t.year, g.month, g.day)
            if n < t.date(): n = dt.date(t.year + 1, g.month, g.day)
            if (n - t.date()).days <= 14:
                name = (db.execute("select name from ding where id=?", (i,)).fetchone() or [i])[0]
                out.append(f"- {n:%d.%m.} {name} wird {n.year - g.year}" + (" (heute)" if n == t.date() else ""))
        return sorted(out)
    except Exception:
        return []


def tiere_teil(figs, ort):
    """Tiere der Anwesenden und des Orts (Bände, `weltdb.tiere`)."""
    try:
        import weltdb
        ids = {f["id"] for f in figs if f.get("id", "?") != "?"} | {i for _, i in weltdb.im_text(ort, ("bauwerk", "hof", "betrieb", "platz"))}
        db = weltdb.verbindung()
        nm = lambda x: (db.execute("select name from ding where id=?", (x,)).fetchone() or [x])[0]
        return [f"- {t[0]}: {t[1][:60]} · {t[2][:80]} · bei {nm(t[3])} ({t[4]})" for t in weltdb.tiere() if t[3] in ids]
    except Exception:
        return []


def glocken_teil(t):
    """Was die Kathedrale eine halbe Stunde um die Szene läutet (Läuteordnung, `weltdb.gelaeut`)."""
    try:
        import weltdb
        return [f"- {x:%H:%M} {w}" for x, w in weltdb.gelaeut(t, 30)]
    except Exception:
        return []


def preise_teil(ort):
    """Preise der Bände für den Ort der Szene (und die Räume und Betriebe darin)."""
    try:
        import weltdb
        ids = {i for _, i in weltdb.im_text(ort, ("bauwerk", "betrieb", "fest", "veranstaltung", "raum", "platz", "organisation", "verein"))}
        return [f"- {p[1][:160]} ({p[0]})" for p in weltdb.preise() if p[4] & ids][:8]
    except Exception:
        return []


def wehr_teil(t, ort):
    """Fahrzeuge der Wehr zur Uhrzeit (Einsatzchronik): laufende Einsätze mit Fahrzeugen; an einer Wache alle Stellplätze."""
    try:
        import weltdb
        st = weltdb.fahrzeug_status(t); lauf = [e for e in weltdb.einsaetze() if e[2] <= t < e[3]]
    except Exception:
        return []
    out = [f"- läuft: {n} (Alarm {a:%H:%M}, Ende {z:%H:%M}): " + ", ".join(sorted(f"{st[i][1]} ({st[i][0]})" for i in st if st[i][0] in fz))
           for _, n, a, z, fz, _ in lauf]
    if re.search(r"hauptwache|feuerwache|wache nordwest", ort.lower()):
        out += [f"- {f} {typ}: {s}" for f, typ, s, _ in sorted(st.values())]
    return out


def nahverkehr_teil(t, ort):
    """Nächste Haltestellen am Ort, was zur Uhrzeit fährt (Straßenbahn, Linie E, RE, RB, Seilbahn)."""
    try:
        import weltdb, datetime as dt_
        z = dt_.datetime(t.year, t.month, t.day, t.hour, t.minute)
        out = [f"- {h}: Linie {', '.join(ls.split())}, {m} m Luftlinie, etwa {f} min zu Fuß" for h, ls, m, f in weltdb.halte_bei(ort, 2)]
        for v, li in (("Straßenbahn", ""), ("Straßenbahn", "E"), ("Bahn", "RE"), ("Bahn", "RB"), ("Seilbahn", "")):
            tk, tx = weltdb.betrieb(v, z, li)
            out.append(f"- {v}{' ' + li if li else ''} um {z:%H:%M}: " + (f"fährt, Takt {tk} Minuten" if tk else f"keine Fahrt ({tx})"))
        return out
    except Exception as e:
        return [f"*(Nahverkehr nicht gelesen: {e})*"]


def stand_teil(figs, t, ort):
    """Letzter Stand je Figur vor der Szene: wo zuletzt erzählt (mit wem, bis wann), Weg zum Ort der Szene, Kleidung des Tages
    (Kleidungsstücke, die die Stränge des Tages bei ihr nennen, und die Angabe „kleidung“ der Kapitelnotiz)."""
    out = []
    try:
        import weltdb, faktenabgleich as FA, math
    except Exception as e:
        return [f"*(Letzter Stand nicht gelesen: {e})*"]
    bis = t.strftime("%Y-%m-%d %H:%M"); tag = t.strftime("%Y-%m-%d")
    db = weltdb.verbindung()
    kl_rx = re.compile(r"(?<![\wäöüß-])(" + "|".join(sorted(FA.KLEID, key=len, reverse=True)) + r")(?![a-zäöüß])")
    for f in figs:
        if f.get("id", "?") == "?": continue
        au = [a for a in weltdb.aufenthalte(f["id"], bis) if a[0] < bis]
        if not au:
            out.append(f"- **{f['name']}:** in der Geschichte noch nicht erzählt"); continue
        von, bis_, o, kap, nr, grund, mit = au[-1]
        zeile = f"- **{f['name']}:** zuletzt {o}, {von[5:]}–{bis_[11:]} ({kap}, Strang {nr})" + (f", mit {', '.join(mit[:6])}" if mit else "")
        if o.split(",")[0].strip().lower() != ort.split(",")[0].strip().lower():
            oid = (db.execute("select ort_id from aufenthalt where person=? and kapitel=? and strang=?", (f["id"], kap, nr)).fetchone() or [None])[0]
            pa = weltdb.lage(oid) if oid else None; pb = weltdb.lage(ort)
            luecke = (t - dt.datetime.fromisoformat(bis_)).total_seconds() / 60
            if pa and pb:
                d = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
                wf, wa = weltdb.weg(tuple(pa), tuple(pb), "fuss"), weltdb.weg(tuple(pa), tuple(pb), "auto")
                if wf or wa:
                    zeile += "; bis hierher " + ", ".join(x for x in (
                        f"zu Fuß {wf['weg_m'] / 1000:.1f} km, {wf['min']:.0f} min" if wf else "",
                        f"mit dem Auto {wa['min']:.0f} min" if wa else "") if x) + f"; {luecke:.0f} min seit dem Strang"
                else:
                    zeile += f"; bis hierher {d / 1000:.1f} km Luftlinie, {luecke:.0f} min seit dem Strang"
        out.append(zeile)
        # Kleidung des Tages: Stränge dieses Tages, in denen sie anwesend war
        schrank = [(n.lower(), n) for (n,) in db.execute("select d.name from beziehung r join ding d on d.id=r.zu where r.von=? and r.art='besitzt'", (f["id"],))]
        gesehen = []
        for kap_, nr_, zl in db.execute("""select s.kapitel, s.nr, s.zeile from strang s join aufenthalt a on a.kapitel=s.kapitel and a.strang=s.nr
                                           where a.person=? and substr(s.beginn,1,10)=? and s.beginn<? order by s.beginn""", (f["id"], tag, bis)):
            m = re.match(r"(.+), Kapitel (\d+)$", kap_)
            pfad = os.path.join(WELT, "Geschichten", m[1], f"Kapitel {int(m[2]):03d}.md") if m else ""
            if not os.path.exists(pfad): continue
            zz = lies(pfad).split("\n")
            kopf = re.search(r'^kleidung:\s*"?(.+?)"?\s*$', "\n".join(zz[:80]), re.M)
            if kopf:
                for teil in kopf[1].split("; "):
                    if teil.startswith(vorname(f) + ":") and teil not in gesehen: gesehen.append(teil)
            strang_z = []
            for z in zz[zl:]:
                if z.strip() == "---": break
                strang_z.append(z)
            andere = [n.split()[0] for n in weltdb.SIEBEN if n.split()[0] != vorname(f)]
            vg = weltdb.vornamen_geschlecht(); ich = vorname(f); gs = vg.get(ich)
            pron = {"w": r"\b(?:[Ss]ie|ihr|ihre[mnrs]?)\b", "m": r"\b(?:[Ee]r|sein|seine[mnrs]?|ihm|ihn)\b"}.get(gs)
            bezug = {"w": [], "m": []}   # wer zuletzt beim Namen genannt war, je Geschlecht
            for satz in FA.SATZ.split(FA.ohne_rede(" ".join(strang_z))):
                genannt = [n for n in vg if n in satz and re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", satz)]
                ueber = ""
                if genannt:
                    for g_ in ("w", "m"):
                        if any(vg.get(n) == g_ for n in genannt): bezug[g_] = [n for n in genannt if vg.get(n) == g_]
                    if ich not in genannt or any(re.search(r"\b" + a_ + r"\b", satz) for a_ in andere): continue   # nur Sätze, die allein sie nennen
                elif (pron and bezug.get(gs) == [ich] and re.search(pron, satz) and not HANTIEREN.search(satz)
                      and (TRAGEN.search(satz) or any(IN_KLEID.search(satz[:mk.start()]) for mk in kl_rx.finditer(satz)))):
                    ueber = ", über „" + ("sie" if gs == "w" else "er") + "“"   # Satz ohne Namen, Pronomen auf die zuletzt allein Genannte
                else: continue
                for mk in kl_rx.finditer(satz):
                    w = mk[1].lower(); treffer = [n for low, n in schrank if w in low or re.sub(r"(en|n|s|e)$", "", w) in low]
                    eintrag = f"{mk[1]} ({kap_.split(',')[-1].strip()}, Strang {nr_}{ueber})" + (f" → {treffer[0][:50]}" if len(treffer) == 1 else "")
                    if eintrag not in gesehen: gesehen.append(eintrag)
        try:   # Kleiderschrank passend zum Wetter (Wärme laut Datenbank)
            w_ = weltdb.wetter_am(t.date().isoformat(), t.strftime("%H:%M"), ort.split(",")[0])
            if w_ and w_.get("temp") is not None:
                stufe = "warm" if w_["temp"] < 8 else "luftig" if w_["temp"] > 20 else None
                if stufe:
                    st_ = [n for (n,) in db.execute("""select d.name from beziehung r join ding d on d.id=r.zu join eigenschaft e on e.id=d.id
                           and e.schluessel='waerme_geschaetzt' and e.wert=? where r.von=? and r.art='besitzt'""", (stufe, f["id"]))]
                    if st_: out.append(f"  - Zum Wetter ({w_['temp']:.0f} °C) im Kleiderschrank, {stufe}: " + " · ".join(x[:40] for x in st_[:6]))
        except Exception:
            pass
        offen_ = [z for z in weltdb.zustaende(f["id"], bis) if not z[5]]
        if offen_: out.append("  - Noch offen laut Erzählung: " + " · ".join(f"{z[1]}: {z[2]} ({z[4]}: {z[3][:70]})" for z in offen_[-5:]))
        se = weltdb.schlaf_essen(f["id"], bis)
        teile_ = []
        if se["wach"]: teile_.append(f"zuletzt wach geworden {se['wach'][-1][0][5:]} ({se['wach'][-1][2]})")
        if se["bett"]: teile_.append(f"zuletzt zu Bett {se['bett'][-1][0][5:]} ({se['bett'][-1][2]})")
        if se["essen"]: teile_.append(f"zuletzt gegessen {se['essen'][-1][0][5:]} ({se['essen'][-1][2]}: {se['essen'][-1][1][:60]})")
        if teile_: out.append("  - Schlaf und Essen laut Erzählung: " + " · ".join(teile_))
        for was, sort, sv, sb, _ in weltdb.kalender_soll(f["id"], t):   # Auskunft, kein Befund (Simon, 22.12.2026)
            out.append(f"  - Laut Terminkalender jetzt: {was} ({sv:%H:%M}–{sb:%H:%M}) · {sort}")
        kopf_ = [g for g in gesehen if g.startswith(vorname(f) + ":")]
        rest_ = [g for g in gesehen if g not in kopf_]
        if gesehen: out.append(f"  - Kleidung heute: " + " · ".join(kopf_ + rest_[-10:]))
    return out


# Sätze ohne Namen zählen nur, wenn sie vom Tragen sprechen, nicht vom Hantieren mit Kleidung (Laden, Haken, Bügel)
TRAGEN = re.compile(r"\b(?:trägt|trug|anhat|hat\b[^.]{0,40}\ban|zieht\b[^.]{0,60}\b(?:an|über|zu|hoch|tiefer|enger)\b|schlüpft|"
                    r"steckt in|knöpft|schnürt|setzt\b[^.]{0,40}\bauf)\b", re.I)
IN_KLEID = re.compile(r"\b(?:in|unter|mit) (?:der|dem|den|ihrer|ihrem|ihren|seiner|seinem|seinen|einer|einem)(?: [\wäöüß-]+){0,2} $", re.I)
HANTIEREN = re.compile(r"\b(?:nimmt|legt|stellt|hängt|hält|faltet|reicht|bügelt|verkauft|zeigt|Puppe|Bügel|Kabine|Schaufenster|Regal|"
                       r"Haken|Ständer|Größe)\b")


def gags_teil(figs, t):
    """Laufende Späße der Anwesenden: wann zuletzt erzählt (`weltdb.gag_vorkommen`), mit Warnung unter zwölf Stunden."""
    try:
        import weltdb
    except Exception:
        return []
    da = {vorname(f) for f in figs}
    jetzt = t.strftime("%Y-%m-%d %H:%M"); vork = weltdb.gag_vorkommen(bis=jetzt); out = []
    for titel, anker, vn, text in weltdb._gags():
        if not anker or len(vn & da) < min(2, len(vn)): continue   # alle Beteiligten, höchstens zwei, müssen da sein
        name = f"„{titel}“" if "“" in titel else titel
        letzt = [v for v in vork if v[0] == titel]
        if letzt:
            _, b, kap, nr, w = letzt[-1]
            h = (t - dt.datetime.fromisoformat(b)).total_seconds() / 3600
            out.append(f"- **{name}**: zuletzt {b[8:10]}.{b[5:7]}. {b[11:]} ({kap}, Strang {nr}, „{w}“), {len(letzt)}× erzählt"
                       + (f" · ⚠ erst vor {h:.0f} Stunden" if h < 12 else ""))
        else:
            out.append(f"- **{name}**: noch nicht erzählt")
    return out


def paket(zeit, ort, figuren):
    t = SG.zeitpunkt_lesen(zeit); figs = figuren_lesen(figuren)
    wh = wetter_teil(t); heute = next((w for w in wh if w.startswith("- heute")), "")
    teil = [f"# Szenenpaket · {ort} · {t.strftime('%d.%m.%Y %H:%M')}", "",
            "*Erzeugt von `Werkzeuge/szene.py`. Ersetzt das vollständige Lesen der Erzählgrundlagen; die Fundstellen ganz lesen, wenn die Szene sie berührt.*", "",
            "## Zeit und Licht", *zeit_licht(t, ort, figs), "", "## Wetter", *wh, "",
            "## Termine", *[f"- {x}" for x in termine_teil(t, figs)], ""]
    sp = sport_teil(t)
    if sp: teil += ["## Sport heute (Vorschlag, bis erzählt)", *sp, ""]
    st = stand_teil(figs, t, ort)
    if st: teil += ["## Letzter Stand (Erzählstand bis zur Szene)", *st, ""]
    teil += ["## Figuren"]
    for f in figs: teil += figur_teil(f, t, heute.replace("- heute: ", ""), ort) + [""]
    bz = beziehungen_teil(figs, ort)
    if bz: teil += ["## Zwischen den Anwesenden", *[x + "\n" for x in bz]]
    gg = gags_teil(figs, t)
    if gg: teil += ["## Laufende Späße der Anwesenden (zuletzt erzählt)", *gg, ""]
    ot = ort_teil(ort)
    um = umfeld_teil(figs, ort, "\n".join(ot))
    if um: teil += ["## Umfeld der Anwesenden", *[x + "\n" for x in um]]
    sp_z, _ = stellplaetze(ort); sp_z += hausbuch_teil(t, ort)
    teil += ["## Der Ort", *[f"- {x}" for x in heute_am_ort(t, ort)], *ot, *([""] + sp_z if sp_z else []), "",
             "## Geöffnet? (`weltdb.py offen`)", *oeffnung_teil(t, ort), "",
             "## Nahverkehr (Haltestellenregister, Themenband Nahverkehr; `weltdb.py fahrt` für Wege)", *nahverkehr_teil(t, ort), "",
             *(["## Wehr (Einsatzchronik)", *wehr_teil(t, ort), ""] if wehr_teil(t, ort) else []),
             *(["## Preise am Ort (Bände)", *preise_teil(ort), ""] if preise_teil(ort) else []),
             *(["## Glocken der Kathedrale (± 30 Minuten)", *glocken_teil(t), ""] if glocken_teil(t) else []),
             *(["## Geburtstage in den nächsten 14 Tagen", *geburtstage_teil(figs, t), ""] if geburtstage_teil(figs, t) else []),
             *(["## Tiere der Anwesenden und am Ort", *tiere_teil(figs, ort), ""] if tiere_teil(figs, ort) else []),
             "## Was schon geschehen ist", *wissen_teil(figs, t), ""]
    return "\n".join(teil)


if __name__ == "__main__":
    a = sys.argv[1:]; opt = {a[i]: a[i + 1] for i in range(0, len(a) - 1, 2) if a[i].startswith("--")}
    if "--zeit" not in opt or "--figuren" not in opt: print(__doc__); sys.exit()
    txt = paket(opt["--zeit"], opt.get("--ort", "Hauptplatz"), opt["--figuren"])
    if "--aus" in opt: open(opt["--aus"], "w", encoding="utf-8").write(txt); print("geschrieben:", opt["--aus"], len(txt), "Zeichen")
    else: print(txt)
