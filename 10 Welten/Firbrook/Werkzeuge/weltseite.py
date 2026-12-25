#!/usr/bin/env python3
"""Seite zum Durchklicken der Weltdatenbank (Simon, 25.12.2026, Punkt 1: Ablage „Als Artifact-Link“; Inhalt „Personen“,
„Orte und Bauwerke“, „Fahrzeuge, Teams, Feste“, „Karte“; Suche „Suchfeld über alles“ und „Filter“).

Baut aus der Weltdatenbank die Dateien der Seite in einen Ordner außerhalb des Vaults (Vorgabe ~/.cache/firbrook/weltseite):

  index.html   die Seite (Vorlage: Werkzeuge/weltseite/index.html, versioniert)
  daten.json   ein Datensatz je Zeile: Personen, Orte und Bauwerke, Fahrzeuge, Teams, Vereine, Feste, Termine
  karte.webp   der Stadtplan (Plaene/Stadtplan.svg) als Bild, 5 m je Bildpunkt – nur neu, wenn der Plan neuer ist

Die Seite ist ein Artifact auf claude.ai; die Kennung steht in Werkzeuge/weltseite/artifact.json. Sie wird nicht von der
Action erneuert: In einem Chat `python3 weltseite.py` laufen lassen und die drei Dateien mit publish_files (slug und
base_version aus artifact.json bzw. get_artifact) neu veröffentlichen, danach die neue Version in artifact.json eintragen.

Aufruf im Ordner Werkzeuge:  python3 weltseite.py [--ziel ORDNER]
"""
import json, os, re, subprocess, sys, datetime as dt

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import weltdb, eigenschaften

PLAN = os.path.join(HIER, "..", "Plaene", "Stadtplan.svg")
VORLAGE = os.path.join(HIER, "weltseite", "index.html")

# Gruppen der Seite: welche Arten der Datenbank wohin
GRUPPEN = {
    "p": ["person"],
    "o": ["viertel", "teilgebiet", "dorf", "hof", "platz", "straße", "adresse", "bauwerk", "betrieb", "gewässer", "wald",
          "gipfel", "wiese", "landschaft", "pass", "naturdenkmal", "schutzgebiet", "gebirge", "zone"],
    "f": ["fahrzeug", "team", "verein", "organisation", "fraktion", "fest", "brauch", "vereinsbrauch", "veranstaltung", "termin"],
}
ART_NAME = {"straße": "Straße", "gewässer": "Gewässer", "vereinsbrauch": "Vereinsbrauch", "termin": "Termin im Jahr"}

# Beziehungen: (Bezeichnung von der Quelle aus, Bezeichnung vom Ziel aus)
BEZ = {
    "liegt_in": ("Liegt in", "Darin"), "liegt_an": ("Liegt an", "Daran"), "mitglied_von": ("Mitglied von", "Mitglieder"),
    "wohnt_in_viertel": ("Viertel", "Bewohner"), "wohnt_in": ("Wohnt in", "Bewohner"), "verortet_bei": ("Ort über", "Verortet hier"),
    "arbeitet_bei": ("Arbeitet bei", "Belegschaft"), "fuehrt": ("Führt", "Geführt von"), "vorsitz_von": ("Vorsitz von", "Vorsitz"),
    "teamchef_von": ("Teamchef von", "Teamchef"), "faehrt_fuer": ("Fährt für", "Fahrer"), "spielt_fuer": ("Spielt für", "Kader"),
    "faehrt": ("Fährt", "Gefahren von"), "faehrt_rennwagen": ("Rennwagen", "Fahrer"), "hat_adresse": ("Adresse", "Gebäude"),
    "termin_von": ("Termin von", "Termine"), "haelt": ("Hält", "Gehalten von"), "elternteil_von": ("Kinder", "Eltern"),
    "grosselternteil_von": ("Enkel", "Großeltern"), "ehe_mit": ("Ehe mit", "Ehe mit"), "partner_von": ("Partner", "Partner"),
    "geschwister_von": ("Geschwister", "Geschwister"), "verwandt_mit": ("Verwandt mit", "Verwandt mit"),
    "verbunden_mit": ("Verknüpft", "Verknüpft"),
}
AUSLASSEN = {"quelle", "id", "viertel", "organisation", "liegt_in", "koordinaten", "gf_absatz", "gf_bauwerk", "oeffentlich_quelle",
             "abschnitt", "kalender", "waerme_geschaetzt", "fw_alter_pb", "tut_nicht_satz"}
SCHLUESSEL = {
    "rolle": "Ämter", "alter": "Alter", "geburtsjahr": "Geburtsjahr", "beschreibung": "Beschreibung", "zeit": "Zeit",
    "bereich": "Bereich", "flaeche": "Fläche", "nummer": "Nummer", "ort": "Ort", "text": "Was", "regel": "Wann",
    "serie": "Serie", "startnummer": "Startnummer", "dach": "Dach", "baustil": "Baustil", "baujahre": "Baujahre",
    "baujahr": "Baujahr", "material": "Material", "geschosse": "Geschosse", "lage_text": "Lage", "adresse": "Adresse",
    "fahrzeugtyp": "Fahrzeugtyp", "funkrufname": "Funkrufname", "stellplatz": "Stellplatz", "sitz": "Sitz", "art": "Art",
    "ruhetag": "Ruhetag", "wann": "Wann", "stufe": "Stufe", "fw_wache": "Feuerwehr · Wache", "fw_kern": "Feuerwehr · Kern",
    "fw_dienstgrad": "Feuerwehr · Dienstgrad", "fw_funktion": "Feuerwehr · Funktion", "fw_zusatz": "Feuerwehr · Zusatzausbildung",
    "fw_stufe1": "Feuerwehr · Stufe 1", "fw_eingeschraenkt": "Feuerwehr · Verfügbarkeit", "fw_seit": "Feuerwehr · seit",
    "fw_jahre": "Feuerwehr · Jahre", "fw_eintrittsalter": "Feuerwehr · Eintrittsalter", "wohnt_ausserhalb": "Wohnt außerhalb",
    "sprache": "Sprache", "kaffee": "Kaffee", "nie": "Nie", "tut_nicht": "Tut nicht", "gf_von": "Gebäudeführer von",
    "gf_bis": "bis", "oeffentlich_rolle": "Öffentliche Rolle", "oeffentlich_art": "Öffentlich als", "antrieb": "Antrieb",
    "ausfuehrung": "Ausführung", "masse": "Maße", "privat": "Privat", "vb_sitz": "Sitz", "vb_startnummern": "Startnummern",
    "vb_fahrer": "Fahrer", "vb_fahrzeuge": "Fahrzeuge", "termin_intern": "Termin intern", "kapitel_geschichte": "Geschichte",
    "jahr_von": "von", "jahr_bis": "bis",
}
FUND_MAX = 25


_TITEL = {}


def lesbar(band):
    """Titel eines Bandes aus seiner Überschrift (mit Umlauten und Akzenten), sonst der Dateiname."""
    if band not in _TITEL:
        t = None
        for p in [os.path.join(weltdb.B, band + ".md")] + [os.path.join(weltdb.WELT, d, band + ".md")
                                                           for d in ("Erzählgrundlagen", "Register", "Garderobe", "")]:
            if os.path.exists(p):
                for z in open(p, encoding="utf-8"):
                    if z.startswith("# "): t = z[2:].strip().strip("*"); break
                break
        _TITEL[band] = t or band.replace("_Firbrook", "").replace("_", " ")
    return _TITEL[band]


def bauen(ziel):
    os.makedirs(ziel, exist_ok=True)
    weltdb.bauen(still=True)
    db = weltdb.verbindung()
    art_gruppe = {a: g for g, arten in GRUPPEN.items() for a in arten}
    dinge = {i: (a, n) for i, a, n in db.execute("select id, art, name from ding") if a in art_gruppe}
    geb = weltdb.geburtstage()
    haupt = {p for (p,) in db.execute("select distinct person from profil")}

    eig = {}
    for i, k, w in db.execute("select id, schluessel, wert from eigenschaft"):
        if i in dinge and k not in AUSLASSEN and w and w.strip() and not k.startswith("feld:"):
            eig.setdefault(i, []).append((k, w.strip()))
    bez = {}
    for v, a, z in db.execute("select von, art, zu from beziehung"):
        if a not in BEZ or v == z: continue
        if v in dinge and z in dinge:
            bez.setdefault(v, {}).setdefault(BEZ[a][0], []).append(z)
            bez.setdefault(z, {}).setdefault(BEZ[a][1], []).append(v)
    netz = {}
    for v, z, r, s, g in db.execute("select von, zu, richtung, stufe, grund from verbindung"):
        if v in dinge and z in dinge:
            netz.setdefault(v, []).append([z, s or "", g or ""]); netz.setdefault(z, []).append([v, s or "", g or ""])
    alias = {}
    for n, i in db.execute("select name, id from alias"):
        if i in dinge and n.lower() != dinge[i][1].lower() and not n.islower(): alias.setdefault(i, set()).add(n)
    spitz = {}
    for p, n in db.execute("select person, name from spitzname"):
        spitz.setdefault(p, []).append(n)
    fund = {}
    for i, b, a in db.execute("select id, band, anker from fundstelle order by band, zeile"):
        if i in dinge:
            l = fund.setdefault(i, [])
            s = lesbar(b) + (" › " + a if a else "")
            if s not in l: l.append(s)
    lage = {}
    for i, x, y in db.execute("select id, x, y from lage"):
        if i in dinge and i not in lage: lage[i] = (round(x), round(y), 0)
    for i, x, y in db.execute("select id, x, y from lage_grob"):
        if i in dinge and i not in lage: lage[i] = (round(x), round(y), 1)
    for i in list(dinge):                          # Adresse ohne Punkt: Punkt ihres Hauses und umgekehrt
        if i not in lage:
            for z in bez.get(i, {}).get("Adresse", []) + bez.get(i, {}).get("Gebäude", []):
                if z in lage: lage[i] = lage[z][:2] + (1,); break
    tage = {}
    for i, d in db.execute("select id, min(datum) from termin_tag where datum>=? group by id", (weltdb.welttag().isoformat(),)):
        tage[i] = d

    zeilen = []
    for i, (a, n) in sorted(dinge.items(), key=lambda t: (t[1][1].lower(), t[0])):
        r = {"i": i, "g": art_gruppe[a], "a": ART_NAME.get(a, a[:1].upper() + a[1:]), "n": n}
        if i in alias: r["al"] = sorted(alias[i])[:8]
        if i in spitz: r["sp"] = spitz[i]
        k = []
        if a == "person":
            f = eigenschaften.felder(db, i, geb)
            if "rolle" in f: k.append(["Ämter", f["rolle"]])
            if "geburtstag" in f: k.append(["Geburtstag", dt.date.fromisoformat(f["geburtstag"]).strftime("%-d.%-m.%Y")])
            if f.get("ort_art"):
                r["oa"] = f["ort_art"]
                k.append(["Ort", ", ".join(x.strip("[]") for x in f["ort"]) + f" ({f['ort_art']})"])
            if i in haupt: r["h"] = 1
        for kk, w in eig.get(i, []):
            if a == "person" and (kk == "rolle" or (kk == "geburtsjahr" and "geburtstag" in f)): continue
            lab = SCHLUESSEL.get(kk, kk.replace("_", " ").capitalize())
            if w.startswith("[[") and w.endswith("]]"): w = w[2:-2]
            k.append([lab, w])
        if i in tage: k.append(["Nächster Tag", dt.date.fromisoformat(tage[i]).strftime("%-d.%-m.%Y")])
        if k: r["k"] = k
        al = [x for x in eig.get(i, []) if x[0] == "alter"]
        if al and re.fullmatch(r"\d+", al[0][1]): r["al_"] = int(al[0][1])
        rel = {}
        for lab, ziele in bez.get(i, {}).items():
            z = list(dict.fromkeys(ziele))
            if lab == "Verknüpft":
                schon = {x for l, zz in bez[i].items() if l != "Verknüpft" for x in zz}
                z = [x for x in z if x not in schon]
            if z: rel[lab] = z
        if rel: r["r"] = rel
        if i in netz: r["nz"] = netz[i]
        if i in fund:
            r["fs"] = fund[i][:FUND_MAX]
            if len(fund[i]) > FUND_MAX: r["fm"] = len(fund[i]) - FUND_MAX
        if i in lage: r["x"], r["y"] = lage[i][0], lage[i][1]; r["gb"] = lage[i][2] or None
        if r.get("gb") is None: r.pop("gb", None)
        zeilen.append(r)

    with open(os.path.join(ziel, "daten.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(z, ensure_ascii=False, separators=(",", ":")) for z in zeilen) + "\n]\n")
    karte = os.path.join(ziel, "karte.webp")
    if not os.path.exists(karte) or os.path.getmtime(karte) < os.path.getmtime(PLAN):
        png = os.path.join(ziel, "karte.png")
        subprocess.run(["rsvg-convert", "-w", "6240", "-h", "4800", PLAN, "-o", png], check=True)
        from PIL import Image
        Image.open(png).convert("RGB").save(karte, quality=78, method=4); os.remove(png)
    html = open(VORLAGE, encoding="utf-8").read().replace("{{STAND}}", dt.date.today().strftime("%-d.%-m.%Y") +
                                                           " · Welt " + weltdb.welttag().strftime("%-d.%-m.%Y"))
    open(os.path.join(ziel, "index.html"), "w", encoding="utf-8").write(html)
    n = {g: sum(1 for z in zeilen if z["g"] == g) for g in GRUPPEN}
    print(f"Weltseite: {len(zeilen)} Datensätze (Personen {n['p']}, Orte {n['o']}, Fahrzeuge/Teams/Feste {n['f']}), "
          f"{sum(1 for z in zeilen if 'x' in z)} mit Kartenpunkt → {ziel}")


if __name__ == "__main__":
    a = sys.argv[1:]
    bauen(os.path.expanduser(a[a.index("--ziel") + 1] if "--ziel" in a else "~/.cache/firbrook/weltseite"))
