#!/usr/bin/env python3
"""Mechanische Prüfung eines Kapitels nach den Regeln Storytelling und den Dialogregeln. Liest nur.

Aufruf im Ordner Werkzeuge:
  python3 kapitel_pruefen.py "<Kapitelnotiz.md oder Textdatei>"
  python3 kapitel_pruefen.py "<Datei mit einem Abschnitt>" --abschnitt JJJJ-MM-TT
        prüft einen einzelnen Abschnitt ohne Kapitelüberschrift, bevor er gezeigt wird

Der Text ist der Teil unter „## Text“; ohne diese Überschrift die ganze Datei.
Befunde: F = Fehler (Regel verletzt), H = Hinweis (ansehen). Was nicht mechanisch prüfbar ist, bleibt der Prüfliste.

Geprüft: Kapitelüberschrift (Wochentag zum Datum, Format) · je Strang Strangüberschrift und Ereigniszeile *Öffentlich: … · Vorname: …* (gegen den Kalender abgeglichen) · Stränge (Trenner,
Strangüberschrift *Ort · Uhrzeit*, Uhrzeit-Vermerk am Ende, ≥ 300 Wörter, Vermerk nicht vor dem Beginn) · Licht (Sonne
oder Tageslicht vor der Dämmerung oder nach ihrem Ende) · Nachrichtenblöcke (Format; gegen das Nachrichtenprotokoll:
gleiche Uhrzeit und Absender → gleicher Wortlaut) · Präteritum außerhalb wörtlicher Rede (Hinweis) · Nachrichten im
Fließtext (Hinweis) · in einer Feuerwache: Sätze mit „daneben/neben“ und Fahrzeugtyp gegen die Stellplatzbelegung (Hinweis) · Namen mit Vor- und Nachname, die nicht im Personenregister stehen (Hinweis) · Faktenabgleich je Strang gegen Hausbuch des Orts, Profile der
Personen und Fuhrpark: Richtung, Größe, Bauart, Beginn, Alter, Einrichtung (Hinweis; `faktenabgleich.py`) · Erzählstand gegen alle
Stränge der Geschichten: eine Person zur gleichen Zeit an zwei Orten, Weg zu kurz, Strang ohne Chronikeintrag (Hinweis; `weltdb.py`)."""
import os, re, sys, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sport_gemeinsam as SG, sonne

HIER = os.path.dirname(os.path.abspath(__file__))
E = os.path.join(HIER, "..", "Erzählgrundlagen")
WT = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MON = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
KOPF = re.compile(r"^#{1,3} (" + "|".join(WT) + r"), (\d{1,2})\. (" + "|".join(MON) + r") (\d{4}) · (\d{1,2}):(\d{2}) Uhr\s*$")
STRANG = re.compile(r"^\*([^*]+?) · (?:(" + "|".join(WT) + r"), (\d{1,2})\. (" + "|".join(MON) + r") (\d{4}) · )?(\d{1,2}):(\d{2}) Uhr\*\s*$")
VERMERK = re.compile(r"^\*(\d{1,2}):(\d{2}) Uhr\.\*\s*$")
PRAET = re.compile(r"\b(war|waren|hatte|hatten|ging|gingen|kam|kamen|sagte|sagten|stand|standen|saß|saßen|sah|sahen|lief|liefen|wurde|wurden|fragte|lachte|nickte|blieb|machte|stellte|legte|nahm|gab)\b")
befunde = []


GEB_GEMELDET = set()


def melde(art, zeile, text): befunde.append((art, zeile, text))


def ohne_rede(z):
    return re.sub(r"„[^“]*“", "", re.sub(r"\*\([^)]*\)\*", "", z))


def main(pfad, abschnitt_tag=None):
    roh = open(pfad, encoding="utf-8").read()
    m = re.search(r"^## Text[ \t]*$", roh, re.M)
    start = roh[:m.start()].count("\n") + 1 if m else 1   # Zeile von „## Text“ (1-basiert)
    zeilen = (roh[m.end():] if m else roh).split("\n")    # zeilen[0] = Rest dieser Zeile
    nr = lambda i: i + start
    # Kopf
    ki = next((i for i, z in enumerate(zeilen) if z.strip()), None)
    if ki is None: melde("F", 0, "kein Text"); return
    k = KOPF.match(zeilen[ki].strip())
    if abschnitt_tag and not k:
        # einzelner Abschnitt ohne Kapitelüberschrift (vor dem Zeigen geprüft): Tag aus --abschnitt
        tag = dt.date.fromisoformat(abschnitt_tag); beginn = None; ki -= 1
    elif not k:
        melde("F", nr(ki), f"Kapitelüberschrift nicht im Format „## Wochentag, T. Monat JJJJ · H:MM Uhr“: {zeilen[ki][:80]}")
        tag = None; beginn = None
    else:
        tag = dt.date(int(k[4]), MON.index(k[3]) + 1, int(k[2]))
        if WT[tag.weekday()] != k[1]: melde("F", nr(ki), f"Wochentag falsch: {tag:%d.%m.%Y} ist ein {WT[tag.weekday()]}, nicht {k[1]}")
        beginn = dt.datetime.combine(tag, dt.time(int(k[5]), int(k[6])))
    rest_ab = ki + 1
    if rest_ab < len(zeilen) and re.match(r"^\*?POV: ", zeilen[rest_ab].strip()): rest_ab += 1
    # Stränge
    straenge, akt = [], {"kopf": None, "ab": rest_ab, "zeilen": []}
    for i in range(rest_ab, len(zeilen)):
        if zeilen[i].strip() == "---":
            straenge.append(akt); akt = {"kopf": None, "ab": i + 1, "zeilen": []}; continue
        akt["zeilen"].append((i, zeilen[i]))
    straenge.append(akt)
    straenge = [s for s in straenge if any(z.strip() for _, z in s["zeilen"])]
    for n, s in enumerate(straenge, 1):
        inhalt = [(i, z) for i, z in s["zeilen"] if z.strip()]
        if not inhalt: continue
        s_beginn = beginn
        i0, z0 = inhalt[0]; m2 = STRANG.match(z0.strip())
        if not m2: melde("F", nr(i0), f"Strang {n}: Strangüberschrift *Ort · Uhrzeit* fehlt")
        if len(inhalt) > 1:
            i1, z1 = inhalt[1]
            if not re.match(r"^\*Öffentlich: .+\*\s*$", z1.strip()):
                melde("F", nr(i1), f"Strang {n}: Ereigniszeile *Öffentlich: … · Vorname: …* unter der Strangüberschrift fehlt")
            elif m2 and tag:
                try:
                    import szene
                    t2 = dt.datetime.combine(dt.date(int(m2[5]), MON.index(m2[4]) + 1, int(m2[3])) if m2[2] else tag, dt.time(int(m2[6]), int(m2[7])))
                    soll = szene.ereigniszeile(t2, []).strip("*").split(" · ")[0]
                    ist = z1.strip().strip("*").split(" · ")[0]
                    if soll != ist: melde("H", nr(i1), f"Strang {n}: Öffentlich laut Kalender „{soll}“, im Text „{ist}“")
                    for teil in z1.strip().strip("*").split(" · ")[1:]:
                        name = teil.split(":")[0].strip()
                        fig = szene.figuren_lesen(name)
                        if fig and fig[0]["id"] != "?":
                            soll_p = szene.ereigniszeile(t2, fig).strip("*").split(" · ")[1:]
                            erlaubt = [f"{name}: {v}" for v in szene.VARIANTEN.get(name, [])] or soll_p[:1]
                            if soll_p and teil.strip() not in erlaubt: melde("H", nr(i1), f"Strang {n}: {name} laut Kalender „{soll_p[0]}“, im Text „{teil.strip()}“")
                except Exception as e:
                    melde("H", nr(i1), f"Strang {n}: Ereigniszeile nicht gegen den Kalender geprüft ({e})")
        if m2:
            try:
                import szene
                _, plaetze = szene.stellplaetze(m2[1])
                if plaetze:
                    for i, z in inhalt[2:]:
                        if re.search(r"\bdaneben\b|\bneben (?:dem|der|den)\b|\bnebenan\b", z) and re.search(r"\b(" + szene.TYPEN + r")\b", z):
                            genannt = sorted(set(re.findall(r"\b(" + szene.TYPEN + r")\b", z)))
                            wo = [f"{p} {f}" for p, f in plaetze if any(g.split()[0] in f for g in genannt)]
                            melde("H", nr(i), f"Strang {n}: Lage von Fahrzeugen in der Wache („{', '.join(genannt)}“) – laut Organisationsband: {'; '.join(wo) or 'nicht gefunden'}")
            except Exception as e:
                melde("H", nr(i0), f"Strang {n}: Stellplätze nicht geprüft ({e})")
        if m2 and tag:
                t2 = dt.date(int(m2[5]), MON.index(m2[4]) + 1, int(m2[3])) if m2[2] else tag
                if m2[2] and WT[t2.weekday()] != m2[2]: melde("F", nr(i0), f"Strang {n}: Wochentag falsch für {t2:%d.%m.%Y}")
                s_beginn = dt.datetime.combine(t2, dt.time(int(m2[6]), int(m2[7])))
                if s_beginn.hour < 6 and not m2[2] and beginn and beginn.hour >= 12:
                    melde("H", nr(i0), f"Strang {n}: Uhrzeit nach Mitternacht ohne Datum in der Strangüberschrift (Regeln 9)")
                if beginn and s_beginn < beginn: melde("H", nr(i0), f"Strang {n} beginnt vor der Kapitelüberschrift ({s_beginn:%H:%M} < {beginn:%H:%M})")
                try:   # fester Geburtstag am Tag des Strangs (Simon, 25.12.2026: nicht stillschweigend Geburtstag haben)
                    import weltdb
                    strang_text = " ".join(z for _, z in inhalt)
                    for pid, g in weltdb.geburtstage().items():
                        if (g.month, g.day) != (t2.month, t2.day): continue
                        nm = weltdb.ding(pid)["name"]
                        if re.search(r"\b" + re.escape(nm.split()[0]) + r"\b", strang_text):   # Vor- oder ganzer Name im Strang
                            if "Geburtstag" not in strang_text and (pid, t2) not in GEB_GEMELDET:   # einmal je Person und Tag
                                GEB_GEMELDET.add((pid, t2))
                                melde("H", nr(i0), f"Strang {n}: {nm} hat am {t2:%d.%m.%Y} Geburtstag (wird {t2.year - g.year}) – im Text nicht erwähnt")
                except Exception as e:
                    melde("H", nr(i0), f"Strang {n}: Geburtstage nicht geprüft ({e})")
        il, zl = inhalt[-1]; v = VERMERK.match(zl.strip())
        if not v: melde("F", nr(il), f"Strang {n}: Uhrzeit-Vermerk *H:MM Uhr.* am Ende fehlt")
        elif s_beginn:
            ende = dt.datetime.combine(s_beginn.date(), dt.time(int(v[1]), int(v[2])))
            if ende < s_beginn: ende += dt.timedelta(days=1)
            if ende - s_beginn > dt.timedelta(hours=12): melde("H", nr(il), f"Strang {n}: Vermerk {v[1]}:{v[2]} liegt über zwölf Stunden nach dem Beginn")
            s["ende"] = ende
        text = " ".join(z for _, z in inhalt[2:-1] if not z.startswith(">"))
        w = len(re.findall(r"[\wÄÖÜäöüß'’-]+", text))
        if w < 300: melde("F", nr(inhalt[0][0]), f"Strang {n}: {w} Wörter, mindestens 300")
        elif w > 600: melde("F", nr(inhalt[0][0]), f"Strang {n}: {w} Wörter, Ziel rund 400 bis 550, höchstens 600 (Regeln 11)")
        s["beginn"] = s_beginn
        # Faktenabgleich gegen Hausbuch, Profile und Fuhrpark (über die Weltdatenbank)
        if m2:
            try:
                import faktenabgleich as FA
                if not FA.BESETZUNG: FA.BESETZUNG.update(FA.besetzung(roh))
                for i, h in FA.strang(inhalt[2:-1], m2[1], s_beginn or tag):
                    melde("H", nr(i), f"Strang {n}: {h}")
            except Exception as e:
                melde("H", nr(i0), f"Strang {n}: Faktenabgleich nicht gelaufen ({e})")
        # Licht
        if s_beginn:
            mi = sonne.tagesgang(s_beginn.date())["_min"]
            von = s_beginn.hour * 60 + s_beginn.minute
            bis = (s["ende"].hour * 60 + s["ende"].minute) if s.get("ende") and s["ende"].date() == s_beginn.date() else von
            if bis < mi["daemmerung_von"] or von > mi["daemmerung_bis"]:
                for i, z in inhalt:
                    if re.search(r"\b(Sonnenlicht|Sonnenstrahl\w*|Sonne scheint|scheint die Sonne|Tageslicht|taghell|Sonne steht)\b", ohne_rede(z)):
                        melde("H", nr(i), f"Strang {n}: Sonne/Tageslicht erwähnt, aber dunkel (Dämmerung ab {sonne.tagesgang(s_beginn.date())['daemmerung']}, bis {sonne.tagesgang(s_beginn.date())['daemmerung_ende']})")
        # Zeitform und Nachrichten im Fließtext
        for i, z in inhalt:
            if z.startswith(">") or z.startswith("*") and z.strip().endswith("*"): continue
            p = PRAET.findall(ohne_rede(z))
            if len(p) >= 2: melde("H", nr(i), f"Strang {n}: Präteritum außerhalb wörtlicher Rede ({', '.join(sorted(set(p)))}) – Rückblende?")
            if re.search(r"\b(schreibt|tippt|schickt)\b(?! nichts)[^„.]{0,40}„[^“]{1,80}“", z) and not z.startswith(">"):
                melde("H", nr(i), f"Strang {n}: Nachricht im Fließtext? Nachrichten stehen als Block (Dialogregeln 9)")
    # Nachrichtenblöcke
    prot = {}
    for t in SG.tabellen(open(os.path.join(E, "Nachrichtenprotokoll_Lundharde.md"), encoding="utf-8").read()):
        for r in t[1]:
            if len(r) >= 6 and r[1].strip(): prot.setdefault((r[0].strip(), r[1].strip(), r[2].strip().split()[0] if r[2].strip() else ""), []).append(r[5].strip())
    for n, s in enumerate(straenge, 1):
        block = None
        for i, z in s["zeilen"] + [(None, "")]:
            mk = re.match(r"^>\s*\*\*([^*]+)\*\*\s*·\s*(\d{1,2}:\d{2})\s*$", z)
            if mk: block = {"i": i, "von": mk[1].strip(), "uhr": mk[2], "text": []}; continue
            if block and z.startswith(">"): block["text"].append(z[1:].strip()); continue
            if block:
                if not block["text"]: melde("F", nr(block["i"]), "Nachrichtenblock ohne Text")
                d = s.get("beginn")
                if d:
                    key = (d.strftime("%d.%m.%Y"), block["uhr"], block["von"].split()[0])
                    alt = [k for k in prot if k[1] == block["uhr"] and k[2] == key[2] and k[0] in (d.strftime("%d.%m.%Y"), d.strftime("%Y-%m-%d"), f"{d.day}.{d.month}.{d.year}")]
                    for k in alt:
                        if not any(" ".join(block["text"]) in p or p in " ".join(block["text"]) for p in prot[k]):
                            melde("F", nr(block["i"]), f"Nachricht von {block['von']} {block['uhr']} weicht vom Nachrichtenprotokoll ab: „{prot[k][0][:60]}“")
                block = None
            if i is not None and re.match(r"^>\s*\*[^*]", z) is None and re.match(r"^>\s*\*\*", z) and not re.match(r"^>\s*\*\*[^*]+\*\*\s*·\s*\d", z):
                melde("F", nr(i), "Nachrichtenkopf nicht im Format **Absender** · H:MM")
    # Erzählstand: zwei Orte zugleich, Weg zu kurz (gegen alle anderen Stränge der Geschichten); im Vault auch Chronik ↔ Strang
    try:
        import weltdb
        mk = re.search(r"Geschichten/([^/]+)/Kapitel (\d+)\.md$", os.path.abspath(pfad).replace(os.sep, "/"))
        if mk and not abschnitt_tag:
            for b in weltdb.erzaehlstand_pruefen(kapitel=f"{mk[1]}, Kapitel {int(mk[2])}") + weltdb.kalender_pruefen(kapitel=f"{mk[1]}, Kapitel {int(mk[2])}"):
                g = weltdb.gedeckt(b)
                melde("H", 0, b.replace("Erzählstand: ", "Erzählstand · ") + (f" · gedeckt: Ausnahmenregister {g[0][1]}" if g else ""))
        else:
            kap = f"{mk[1]}, Kapitel {int(mk[2])}" if mk else "(Entwurf)"
            ex = weltdb.aufenthalte_aus_text(roh if m else "## Text\n" + roh, kap, dt.date.fromisoformat(abschnitt_tag) if abschnitt_tag else None)
            for b in weltdb.erzaehlstand_pruefen(extra=ex) + weltdb.kalender_pruefen(extra=ex, text=roh):
                melde("H", 0, b.replace("Erzählstand: ", "Erzählstand · ").replace("Kalender: ", "Kalender · "))
    except Exception as e:
        melde("H", 0, f"Erzählstand nicht geprüft ({e})")
    # Namen
    try:
        reg = json.load(open(os.path.join(HIER, "personen_ids.json"), encoding="utf-8"))["personen"]
        bekannt = {p["name"] for p in reg}; vornamen = {p["name"].split()[0] for p in reg}
        try:
            import weltdb   # auch Namen ohne Titel und Aliase („Valérie Côté“ für „Dr. Valérie Côté“)
            bekannt |= {r[0] for r in weltdb.verbindung().execute("select a.name from alias a join ding d on d.id=a.id where d.art='person'")}
            bekannt |= {n.title() for n in list(bekannt) if n.islower()}
        except Exception:
            pass
        nicht = re.compile(r"^(Uhr|Straße|Gasse|Platz|Kirche|Hof|Lundharde|Reetum|Nesborg|Frederikskoog|Langby|Sandhörn|Holtum|Osterlund|Bakendorp|Norderhavn|Café|Blumen)$")
        for i, z in enumerate(zeilen):
            for vn, nn in re.findall(r"\b([A-ZÄÖÜ][a-zäöüßéèëïçáàâ]+) ([A-ZÄÖÜ][a-zäöüßéèëïç'-]+)\b", z):
                name = f"{vn} {nn}"
                if vn in vornamen and name not in bekannt and not nicht.match(nn):
                    melde("H", nr(i), f"„{name}“ nicht im Personenregister (neue Person → Rückspeisung, Regeln 16)")
    except FileNotFoundError:
        pass


if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit()
    a = sys.argv[1:]
    main(a[0], a[a.index("--abschnitt") + 1] if "--abschnitt" in a else None)
    if not befunde: print("Keine Befunde."); sys.exit(0)
    for art, z, t in sorted(befunde, key=lambda b: (b[0] != "F", b[1])):
        print(f"{art} · Zeile {z}: {t}")
    print(f"\n{sum(1 for b in befunde if b[0] == 'F')} Fehler, {sum(1 for b in befunde if b[0] == 'H')} Hinweise.")
    sys.exit(1 if any(b[0] == "F" for b in befunde) else 0)
