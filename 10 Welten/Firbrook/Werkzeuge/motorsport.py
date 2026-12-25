#!/usr/bin/env python3
"""Motorsport am Glenhaven Ring: Qualifying und Rennen aller Serien aus Rennkalender und Starterfeldern. Deterministisch.

Aufrufe im Ordner Werkzeuge:
  python3 motorsport.py ergebnisse --bis "2027-06-05 17:00"
        schreibt ../Erzählgrundlagen/Motorsportchronik_Firbrook.md (Teil unter der Kopfzeile): jedes Qualifying und
        Rennen, das zu diesem Zeitpunkt vorbei ist, mit Sieg, Plätzen 2 und 3, den Wagen aus dem Tal, dem ganzen
        Ergebnis und den Wertungen der Clubserien
  python3 motorsport.py blatt --ab "2027-06-04 12:00" [--tage 7]
        druckt die Qualifyings und Rennen ab diesem Zeitpunkt mit vorgeschlagenem Ergebnis (für sport.py)

Festlegungen aus der Geschichte (Tabelle „Aus der Geschichte“ im Kopf der Motorsportchronik) gelten immer:
  „Simon Bartel Platz 3“, „Platz 3 Simon Bartel“, „Sieg Phöbe Fabre“, „Pole Simon Bartel“, „Ausfall Simon Bartel“.
  In Serien mit mehreren Klassen zählt der Platz in der Klasse. Der Rest des Feldes wird passend gerechnet.
Stärke: je Wagen ein fester Zufallswert; die Meister 2026 und die Platzierten aus dem Tal (Tabelle „Meister 2026“)
sind stärker. Wertung der Clubserien: 25, 18, 15, 12, 10, 8, 6, 4, 2, 1 Punkte je Rennen; in der Formelserie dazu\ndie Wertung der Neulinge (Zeile „Neulinge 2027:“ in den Starterfeldern), mit den Punkten aus der Gesamtwertung."""
import os, re, sys, random, hashlib, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sport_gemeinsam as SG

HIER = os.path.dirname(os.path.abspath(__file__))
BAENDE = os.path.join(HIER, "..", "Bände")
ERZ = os.path.join(HIER, "..", "Erzählgrundlagen")
WT = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
TAL_ORTE = ("Firbrook", "Glenhaven", "Candlewick", "Neelville")
PUNKTE = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]
KAPITEL = {"Formelserie": "Formelserie", "Tourenwagen": "Tourenwagen", "Cuprennen": "Cuprennen",
           "Historisches Rennen": "Historisches Rennen", "IMSA": "IMSA", "WEC": "WEC", "Firestone GT Series": "Firestone GT Series", "IGTC": "IGTC"}
# Klassen nach Tempo (Abstand in Stärke-Einheiten)
TEMPO = {"GT3": 3.0, "Porsche 911 Cup": 2.4, "GT4": 1.6, "Porsche 718 Cayman GT4 RS Clubsport": 1.5, "BMW M2 Cup": 0.9,
         "BMW M240i Racing": 0.0, "GTP": 4.0, "LMP2": 3.0, "GTD Pro": 1.2, "GTD": 1.0, "Hypercar": 2.0, "LMGT3": 0.0,
         "Pro": 0.6, "Gold Cup": 0.4, "Pro-Am": 0.3, "Silver Cup": 0.2, "Silver": 0.2, "Bronze Cup": 0.0, "Bronze": 0.0}
# Sitzungen je Serie: (Name, Tag relativ zum Samstag, Beginn, Dauer in Minuten, Art, Klasse oder None)
SITZUNG = {
    "club": [("Qualifying", 0, "09:30", 30, "q", None), ("Rennen 1", 0, "13:00", 35, "r", None), ("Rennen 2", 1, "11:00", 35, "r", None)],
    "Cuprennen": [("Qualifying", 0, "09:30", 45, "q", None), ("Rennen 1", 0, "13:00", 40, "r", None), ("Rennen 2", 1, "11:00", 40, "r", None)],
    "Historisches Rennen": [("Qualifying", 0, "10:15", 75, "q", None),
                            ("Rennen, Sportwagen und GT bis 1965", 0, "13:30", 30, "r", "Sportwagen und GT bis 1965"),
                            ("Rennen, GT 1966–1981", 0, "15:00", 30, "r", "GT 1966–1981"),
                            ("Rennen, Tourenwagen 1966–1990", 1, "11:00", 30, "r", "Tourenwagen 1966–1990")],
    "IMSA": [("Qualifying", 0, "14:00", 90, "q", None), ("Rennen", 1, "11:00", 360, "r", None)],
    "WEC": [("Qualifying und Hyperpole", -1, "15:00", 75, "q", None), ("Rennen", 0, "16:00", 480, "r", None)],
    "Firestone GT Series": [("Qualifying", 0, "10:00", 30, "q", None), ("Rennen", 1, "14:00", 120, "r", None)],
    "IGTC": [("Qualifying und Superpole", -1, "15:00", 165, "q", None), ("Rennen", 0, "20:00", 720, "r", None)],
}
LANG = {"IMSA", "WEC", "IGTC"}
# Firestone GT Series im Rahmen anderer Serien (Rennkalender 1.3): Zeiten nach der Serie am selben Wochenende
RAHMEN = {"Firestone GT Series": {
    "IMSA": [("Qualifying", -1, "17:00", 30, "q", None), ("Rennen", 0, "15:45", 120, "r", None)],
    "IGTC": [("Qualifying", -1, "12:00", 30, "q", None), ("Rennen", 0, "14:00", 120, "r", None)],
    "Tourenwagen": [("Qualifying", 0, "11:15", 30, "q", None), ("Rennen", 1, "14:30", 120, "r", None)]}}
GEMEINSAM = {}   # Samstag -> Serien an diesem Wochenende


def rng(*teile):
    return random.Random(int(hashlib.sha256("|".join(map(str, teile)).encode()).hexdigest()[:12], 16))


ZEITEN = {}   # (Samstag, Serie) -> {Sitzungsname: "HH:MM"} für Wochenenden mit zwei Serien (Rennkalender, Spalten Rennen und Besonderes)


def _zeiten(sa, serien, rennen, besonderes):
    """„Tourenwagen Sa 13 Uhr, So 11 Uhr; Cuprennen Sa 14:30 Uhr, So 12:30 Uhr“ und „Qualifying 9:30–10:00 und 10:15–11:00 Uhr“."""
    hm = lambda t: t if ":" in t else t + ":00"
    for teil in rennen.split(";"):
        serie = next((x for x in serien if teil.strip().startswith(x)), None)
        if not serie: continue
        m_sa = re.search(r"Sa (\d{1,2}(?::\d\d)?) Uhr", teil); m_so = re.search(r"So (\d{1,2}(?::\d\d)?) Uhr", teil)
        z = ZEITEN.setdefault((sa, serie), {})
        if m_sa: z["Rennen 1"] = hm(m_sa[1])
        if m_so: z["Rennen 2"] = hm(m_so[1])
    q = re.search(r"Qualifying ((?:\d{1,2}:\d\d–\d{1,2}:\d\d(?: und |, )?)+)", besonderes)
    if q:
        for serie, beginn in zip(serien, re.findall(r"(\d{1,2}:\d\d)–", q[1])):
            ZEITEN.setdefault((sa, serie), {})["Qualifying"] = beginn


def kalender():
    """[(Samstag, Serie, Lauf-Text)] aus Kapitel 2 und 3 des Rennkalenders; eigene Zeiten bei zwei Serien an einem Wochenende in ZEITEN."""
    txt = open(os.path.join(BAENDE, "Rennkalender.md"), encoding="utf-8").read(); out = []
    for kopf, zeilen in SG.tabellen(txt):
        if not kopf or kopf[0] != "Wochenende": continue
        for z in zeilen:
            wo, ver = z[0], z[1]
            if ver.strip() in ("—", "-", ""): continue
            zahlen = re.findall(r"(\d{1,2})\.(\d{2})?\.?(\d{4})?", wo)
            jahr = int(re.search(r"(\d{4})", wo)[1]); monate = [int(m) for _, m, _ in zahlen if m]
            tag = int(zahlen[0][0]); mon = monate[0] if monate else None
            if len(zahlen) > 1 and zahlen[0][1] == "" and len(monate) == 1 and int(zahlen[1][0]) < tag: mon = monate[0] - 1
            sa = dt.date(jahr, mon, tag)
            if sa.weekday() != 5: sa += dt.timedelta(days=(5 - sa.weekday()) % 7)
            serien = []
            for teil in re.split(r";\s*|,?\s+und\s+|,\s+(?=[A-ZÄÖÜ][a-zäöü])", ver):
                serie = next((s for s in KAPITEL if teil.startswith(s)), None)
                if serie: out.append((sa, serie, teil.strip())); serien.append(serie)
            GEMEINSAM[sa] = serien
            if len(serien) > 1: _zeiten(sa, serien, z[3] if len(z) > 3 else "", z[4] if len(z) > 4 else "")
    return sorted(out)


def felder():
    txt = open(os.path.join(BAENDE, "Starterfelder.md"), encoding="utf-8").read(); out = {}
    for serie in KAPITEL:
        i = txt.find(f"· {serie}\n")
        if i < 0: continue
        teil = txt[i:]; j = teil.find("\n## "); teil = teil[:j] if j > 0 else teil
        wagen = []
        for kopf, zeilen in SG.tabellen(teil):
            if not kopf or kopf[0] != "Nr.": continue
            for z in zeilen:
                d = dict(zip(kopf, z))
                fahrer = re.sub(r"\s*\((?:\d+|siehe Vollprofil)\)", "", d.get("Fahrer", "")).strip()
                wagen.append(dict(nr=d["Nr."], wagen=d.get("Fahrzeug", ""), klasse=d.get("Klasse", ""), team=d.get("Team", ""),
                                  fahrer=fahrer, tal=d.get("Team", "").strip().endswith(TAL_ORTE)))
        out[serie] = wagen
    return out


def neulinge():
    """{Jahr: [Namen]} aus den Zeilen „**Neulinge 2027:** Augustin Chadwick (#3), …“ der Starterfelder."""
    txt = open(os.path.join(BAENDE, "Starterfelder.md"), encoding="utf-8").read(); out = {}
    for j, liste in re.findall(r"\*\*Neulinge (\d{4}):\*\*\s*(.+)", txt):
        out[int(j)] = [re.sub(r"\s*\(#?\d+\)", "", n).strip(" .") for n in liste.split(",")]   # „Augustin Chadwick (#3)“
    return out


def meister_2026():
    f = os.path.join(ERZ, "Motorsportchronik_Firbrook.md")
    if not os.path.exists(f): return {}
    staerker = {}
    for kopf, zeilen in SG.tabellen(open(f, encoding="utf-8").read().split("<!-- ab hier erzeugt")[0]):
        if "Meisterin oder Meister" not in kopf: continue
        for z in zeilen:
            d = dict(zip(kopf, z)); staerker[d["Meisterin oder Meister"]] = 0.8
            for name, platz in re.findall(r"([A-ZÄÖÜÉ][\wäöüéëï'-]+ [A-ZÄÖÜÉ][\wäöüéëï'-]+) (Zweite|Zweiter|Dritte|Dritter|Vierte|Vierter|Fünfte|Fünfter)", d.get("Aus dem Tal", "")):
                staerker[name] = {"Zw": 0.6, "Dr": 0.5, "Vi": 0.4, "Fü": 0.3}[platz[:2]]
    return staerker


def staerke(serie, w, jahr, bonus):
    s = rng("motorsport", jahr, serie, w["nr"], w["fahrer"]).gauss(0, 0.5)
    return s + max([bonus.get(n.strip(), 0) for n in w["fahrer"].split(",")] + [0]) + TEMPO.get(w["klasse"], 0)


def sitzungen():
    """Alle Sitzungen: dict(serie, lauf, name, beginn, ende, art, klasse, sa)."""
    out = []
    for sa, serie, lauf in kalender():
        plan = SITZUNG.get(serie) or SITZUNG["club"]
        for andere, p in RAHMEN.get(serie, {}).items():
            if andere in GEMEINSAM.get(sa, []): plan = p; break
        eigen = ZEITEN.get((sa, serie), {})
        for name, tag, zeit, dauer, art, klasse in plan:
            b = dt.datetime.combine(sa + dt.timedelta(days=tag), SG.zeit_lesen(eigen.get(name, zeit)))
            out.append(dict(serie=serie, lauf=lauf, name=name, beginn=b, ende=b + dt.timedelta(minutes=dauer),
                            art=art, klasse=klasse, sa=sa))
    return out


def fests_fuer(s, fest):
    w = SG.woerter(s["lauf"] + " " + s["name"])
    out = []
    for f in fest:
        if f["datum"] not in (s["beginn"].date(), s["ende"].date()): continue
        fw = SG.woerter(f["spiel"])
        if not (fw & SG.woerter(s["serie"])): continue
        if re.search(r"rennen\s*[12]|qualifying|pole|superpole|hyperpole|bis 1965|1966", f["spiel"].lower()) or "pole" in f["was"].lower():
            if s["art"] == "q" and not ("qualifying" in f["spiel"].lower() or "pole" in f["was"].lower()): continue
            if s["art"] == "r" and ("qualifying" in f["spiel"].lower() or "pole" in f["was"].lower()): continue
            nr = re.search(r"rennen\s*([12])", f["spiel"].lower())
            if nr and f"rennen {nr[1]}" not in s["name"].lower(): continue
            if s["klasse"] and not (SG.woerter(s["klasse"]) & fw): continue
        elif s["art"] == "q": continue
        out.append(f)
    return out


def ergebnis(s, feld, jahr, bonus, fest):
    """Reihenfolge der Wagen (ausgefallene am Ende mit aus=True) und Hinweise."""
    wagen = [w for w in feld if not s["klasse"] or w["klasse"] == s["klasse"]]
    r = rng("motorsport", jahr, s["serie"], s["lauf"], s["name"])
    sigma = 0.9 if s["serie"] in LANG else (0.35 if s["art"] == "q" else 0.6)
    p_aus = 0.0 if s["art"] == "q" else (0.12 if s["serie"] in LANG else 0.04)
    rows = []
    for w in wagen:
        rows.append(dict(w, wert=staerke(s["serie"], w, jahr, bonus) + r.gauss(0, sigma), aus=r.random() < p_aus))
    hinweise = []; fs = fests_fuer(s, fest)
    mehrklassig = len({w["klasse"] for w in wagen}) > 1
    fix_platz = []; fix_aus = set(); fix_ok = set()
    for f in fs:
        for teil in [t.strip() for t in re.split(r";|\n", f["was"]) if t.strip()]:
            tl = teil.lower()
            ziel = next((w for w in rows if any(n.strip().lower() in tl for n in w["fahrer"].split(",") if n.strip())), None)
            if not ziel: hinweise.append(f"{s['lauf']}, {s['name']}: niemand aus „{teil}“ im Starterfeld"); continue
            if "ausfall" in tl or "fällt aus" in tl: fix_aus.add(id(ziel)); continue
            m = re.search(r"platz\s*(\d+)|(\d+)\.\s*platz", tl)
            platz = int(m[1] or m[2]) if m else (1 if ("sieg" in tl or "pole" in tl or "gewinnt" in tl) else None)
            if platz is None: hinweise.append(f"{s['lauf']}, {s['name']}: nicht lesbar „{teil}“"); continue
            fix_platz.append((platz, ziel)); fix_ok.add(id(ziel))
    for w in rows:
        if id(w) in fix_aus: w["aus"] = True
        if id(w) in fix_ok: w["aus"] = False
    def ordnen(liste):
        frei = [w for w in liste if id(w) not in {id(z) for _, z in fix_platz}]
        frei.sort(key=lambda w: (w["aus"], -w["wert"]))
        return frei
    if mehrklassig:
        klassen = {}
        for w in rows: klassen.setdefault(w["klasse"], []).append(w)
        for k, ws in klassen.items():
            frei = ordnen(ws)
            for platz, z in sorted([(p, z) for p, z in fix_platz if z["klasse"] == k], key=lambda t: t[0]):
                frei.insert(min(platz - 1, len(frei)), z)
            for i, w in enumerate(frei): w["kp"] = i + 1
        # Gesamt: in der Klasse geordnet, Klassen nach Tempo verschränkt
        gesamt = sorted(rows, key=lambda w: (w["aus"], -(TEMPO.get(w["klasse"], 0) + max(-1.5, 0.15 * (len(klassen.get(w["klasse"], [])) - w["kp"])))))
        return gesamt, hinweise, fs
    frei = ordnen(rows)
    for platz, z in sorted(fix_platz, key=lambda t: t[0]):
        frei.insert(min(platz - 1, len(frei)), z)
    for i, w in enumerate(frei): w["kp"] = i + 1
    return frei, hinweise, fs


def name_kurz(w):
    return f"{w['fahrer']} (#{w['nr']}, {w['team'].split(',')[0]})"


def rechnen(bis):
    fest = SG.festlegungen("Motorsportchronik_Firbrook.md"); F = felder(); bonus = meister_2026()
    out = []; hinweise = []
    for s in sitzungen():
        if s["beginn"] > bis: continue
        feld = F.get(s["serie"], [])
        if not feld: continue
        reihe, h, fs = ergebnis(s, feld, s["sa"].year, bonus, fest); hinweise += h
        out.append(dict(s, reihe=reihe, fest=fs))
    return out, hinweise


def zeile_tal(s):
    teile = []
    for w in s["reihe"]:
        if w["tal"]:
            teile.append(f"{w['fahrer']} " + ("Ausfall" if w["aus"] else f"Platz {w['kp']}" + (f" ({w['klasse']})" if s.get("mehr") else "")))
    return ", ".join(teile)


def datum(d):
    return f"{WT[d.weekday()]} {d.day:02d}.{d.month:02d}.{d.year}"


def ergebnisse(bis):
    bis = SG.zeitpunkt_lesen(bis) if isinstance(bis, str) else bis
    alle, hinweise = rechnen(bis)
    fertig = [s for s in alle if s["ende"] <= bis]
    teil = [f"*Stand: alle Qualifyings und Rennen bis {datum(bis.date())}" + ("" if bis.time() == dt.time(23, 59) else f", {bis.strftime('%H:%M')} Uhr") + ".*\n"]
    if hinweise: teil.append("**Hinweise zu den Festlegungen:**\n"); teil += [f"- {h}" for h in dict.fromkeys(hinweise)]; teil.append("")
    teil += ["## Ergebnisse\n", "| Datum | Serie | Lauf und Rennen | Sieg | Zweiter Platz | Dritter Platz | Aus dem Tal | Kapitel |",
             "|---|---|---|---|---|---|---|---|"]
    for s in fertig:
        s["mehr"] = len({w["klasse"] for w in s["reihe"]}) > 1
        top = [w for w in s["reihe"] if not w["aus"]][:3] + [None] * 3
        kap = ", ".join(dict.fromkeys(f["kapitel"] for f in s["fest"] if f["kapitel"]))
        was = "Pole" if s["art"] == "q" else ""
        teil.append(f"| {datum(s['beginn'].date())} | {s['serie']} | {s['lauf'].split(',', 1)[-1].strip() if ',' in s['lauf'] else s['lauf']}, {s['name']} | "
                    + " | ".join(name_kurz(w) if w else "" for w in top[:3]) + f" | {zeile_tal(s)} | {kap} |")
    teil.append("\n## Klassement je Rennen\n")
    for s in fertig:
        if s["art"] == "q": continue
        reihe = s["reihe"]
        txt = " · ".join(f"{i}. {w['fahrer']}" + (f" ({w['klasse']} {w['kp']})" if s["mehr"] else "") for i, w in enumerate([w for w in reihe if not w["aus"]], 1))
        aus = ", ".join(w["fahrer"] for w in reihe if w["aus"])
        teil.append(f"- **{datum(s['beginn'].date())} · {s['lauf']}, {s['name']}:** {txt}" + (f" · Ausfall: {aus}" if aus else ""))
    # Wertungen der Clubserien
    wert = {}
    for s in fertig:
        if s["art"] != "r" or s["serie"] not in ("Formelserie", "Tourenwagen", "Cuprennen", "Firestone GT Series"): continue
        for w in s["reihe"]:
            if w["aus"]: continue
            k = (s["serie"], w["klasse"] if s["mehr"] else "")
            wert.setdefault(k, {}).setdefault(w["fahrer"], 0)
            if w["kp"] <= 10: wert[k][w["fahrer"]] += PUNKTE[w["kp"] - 1]
    neu = neulinge()
    for (serie, kl), pk in list(wert.items()):
        if serie == "Formelserie":
            jahr = max((s["sa"].year for s in fertig if s["serie"] == "Formelserie"), default=None)
            if jahr in neu: wert[(serie, "Neulinge")] = {n: p for n, p in pk.items() if n in neu[jahr]}
    if wert:
        teil.append("\n## Wertungen der Clubserien\n")
        for (serie, kl), pk in sorted(wert.items()):
            reihe = sorted(pk.items(), key=lambda kv: (-kv[1], kv[0]))
            teil.append(f"- **{serie}{' · ' + kl if kl else ''}:** " + " · ".join(f"{i}. {n} {p}" for i, (n, p) in enumerate(reihe, 1)))
    f = os.path.join(ERZ, "Motorsportchronik_Firbrook.md"); marke = "<!-- ab hier erzeugt von Werkzeuge/motorsport.py -->"
    kopf = open(f, encoding="utf-8").read().split(marke)[0]
    open(f, "w", encoding="utf-8").write(kopf.rstrip("\n") + "\n\n" + marke + "\n\n" + "\n".join(teil) + "\n")
    print("geschrieben:", os.path.relpath(f, HIER))


def blatt(ab, tage=7):
    ab = SG.zeitpunkt_lesen(ab) if isinstance(ab, str) else ab
    alle, hinweise = rechnen(dt.datetime.combine((ab + dt.timedelta(days=tage)).date(), dt.time(23, 59))); out = []
    for s in alle:
        if s["ende"] <= ab: continue
        s["mehr"] = len({w["klasse"] for w in s["reihe"]}) > 1
        laeuft = " · *läuft zur Zeit der Geschichte*" if s["beginn"] <= ab else ""
        top = [w for w in s["reihe"] if not w["aus"]][:3]
        wort = "Pole" if s["art"] == "q" else "Sieg"
        out.append(f"- **{datum(s['beginn'].date())}, {s['beginn'].strftime('%H:%M')} Uhr · {s['lauf']}, {s['name']}**{laeuft}  \n"
                   f"  Vorschlag: {wort} {name_kurz(top[0]) if top else '–'}" + (f", dann {', '.join(w['fahrer'] for w in top[1:])}" if len(top) > 1 else "")
                   + (f" · aus dem Tal: {zeile_tal(s)}" if zeile_tal(s) else "")
                   + (" · *aus der Geschichte: " + "; ".join(f["was"] for f in s["fest"]) + "*" if s["fest"] else ""))
    return out, list(dict.fromkeys(hinweise))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "ergebnisse" and a[1] == "--bis": ergebnisse(a[2])
    elif len(a) >= 3 and a[0] == "blatt" and a[1] == "--ab":
        z, h = blatt(a[2], int(a[4]) if len(a) >= 5 and a[3] == "--tage" else 7)
        print("\n".join(z + [f"Hinweis: {x}" for x in h]))
    else: print(__doc__)
