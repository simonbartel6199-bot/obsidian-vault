#!/usr/bin/env python3
"""Weltdatenbank Firbrook (Arbeitswerkzeug für Claude, kein Kanon).

Die Bände bleiben Prosa und Kanon. Diese Datenbank wird aus dem Vault erzeugt, nie von Hand gepflegt,
und liegt als `Werkzeuge/welt.db` im Vault, aber nicht in git (rund 13 MB; jede Fassung würde das Repo
um so viel wachsen lassen). Sie bleibt bestehen und wird nur neu gebaut, wenn eine Quelle neuer ist (rund 3 s).
Feste Kennungen stehen in
`welt_ids.json` (wird nur ergänzt, nie neu nummeriert; Personen behalten ihre F2-P-Nummern aus
personen_ids.json, Bauwerke ihre ST-Kennung).

  python3 weltdb.py bauen                    # neu bauen (sonst automatisch, sobald ein Band neuer ist)
  python3 weltdb.py ding "<Name oder ID>"    # ein Ding: Art, Aliase, Eigenschaften, Beziehungen, Fundstellen
  python3 weltdb.py suche "<Wörter>" [--band B] [-n 10]   # Volltext über alle Abschnitte der Bände
  python3 weltdb.py wer "<Name>"             # alle Dinge, auf die ein Name passt (Mehrdeutigkeit sehen)
  python3 weltdb.py stand                    # Zahlen der Datenbank
  python3 weltdb.py geschichte ["<Name>"] [--bis "JJJJ-MM-TT HH:MM"] [--seit …]   # Chronik und Nachrichten nach Zeit, je Person
  python3 weltdb.py wo "<Name>" [--zeit "JJJJ-MM-TT HH:MM"]                      # was zuletzt mit der Person erzählt ist, mit Ort,
                                             # und ihre letzten Aufenthalte (Ort, von, bis, mit wem)
  python3 weltdb.py anwesend "JJJJ-MM-TT HH:MM"   # wer laut Erzählstand zu dieser Zeit wo ist (Stränge und Chronik)
  python3 weltdb.py straenge ["<Geschichte oder Kapitel>"]   # alle Stränge: Ort, Beginn, Ende, Figuren, Wörter, Chronikeinträge
  python3 weltdb.py nachsehen "<Stichworte>" [-n 5]  # vor jeder Rückfrage: Dinge, Regeln/Leitfäden, Bände, Nachtprüfung
  python3 weltdb.py feiertage [JAHR]         # Feiertage nach der Rahmenfestlegung, mit Datum und Wochentag
  python3 weltdb.py fahrzeuge ["<Name>"]     # Privatfahrzeuge und Rennwagen der sieben: Art, Farbe, Name, Stellplatz
  python3 weltdb.py weiss "<Name>" [--bis "JJJJ-MM-TT HH:MM"]        # was die Person weiß: Chronik (dabei oder aus der Ferne), Nachrichten
  python3 weltdb.py weiss_nicht "<Name>" [--bis "JJJJ-MM-TT HH:MM"]  # was schon geschehen ist, die Person aber nicht weiß
  python3 weltdb.py offen ["<Ort>"] ["JJJJ-MM-TT HH:MM"]   # Öffnungszeiten aus den Bänden; mit Zeit: offen, zu oder unbekannt
  python3 weltdb.py halt "<Ort>" [--zeit "JJJJ-MM-TT HH:MM"]   # nächste Straßenbahnhaltestellen mit Linien und Fußweg
  python3 weltdb.py fahrt "<A>" "<B>" [--zeit "JJJJ-MM-TT HH:MM"]   # mit der Straßenbahn: Linie, Fahrzeit, Fußwege, Umstieg, Takt
  python3 weltdb.py betrieb "JJJJ-MM-TT HH:MM"   # was zu dieser Zeit fährt: Straßenbahn, Linie E, RE, RB, Seilbahn
  python3 weltdb.py zonen "<Ding>" | zonen X Y   # Gestein, Lawinen und Schutzstatus laut Themenkarten (Plaene/*karte.svg)
  python3 weltdb.py entfernung "<A>" "<B>"   # Luftlinie und Richtung laut Stadtplan, Weg und Zeit zu Fuß und mit dem Auto auf dem Straßennetz
  python3 weltdb.py termine JJJJ-MM-TT [--ort "<Teilwort>"] [--ab HH:MM]   # Termine an einem Tag (Sept. 2026 bis Dez. 2027)
  python3 weltdb.py spiele ["<Verein>"] [--seit/--bis JJJJ-MM-TT] [--tor "<Name>"]   # Spiele, Ergebnisse, Torschützen
  python3 weltdb.py zeitleiste ["<Name>"] [--von JAHR] [--bis JAHR]   # Zeitleiste des Geschichtsbuchs, je Ding oder Zeitraum
  python3 weltdb.py rennen ["<Serie, Fahrer oder Team>"] [--seit/--bis JJJJ-MM-TT]   # Sitzungen am Ring, Ergebnisse bis zur Zeit der Geschichte
  python3 weltdb.py starter "<Serie, Fahrer oder Team>"   # Starterfelder: Nummer, Wagen, Klasse, Team, Fahrer, Alter, Kennung
  python3 weltdb.py zahl "<Wort>"            # Zahlen des Zahlenregisters zu einem Gegenstand, mit Fundstelle
  python3 weltdb.py gedeckt "<Text eines Befunds>"   # welche Zeile des Ausnahmenregisters ihn deckt
  python3 weltdb.py bauform "<Bauwerk oder Adresse>"   # Baujahre, Baustil, Material, Dach, Geschosse aus dem Gebäudeführer
  python3 weltdb.py alltag "<Name>" [XIV|Montag|Trinken …]   # Alltag, Essen, Fortbewegung, Eigenheiten, Stimme aus dem Vollprofil
  python3 weltdb.py wetter JJJJ-MM-TT [--uhr H:MM] [--ort "<Ort>"]   # Wetter des Tags aus der Wetterchronik (danach gerechnet),
                                             # Temperatur zur Uhrzeit, Zone des Orts (Stadt, Vorland, Gebirge)
  python3 weltdb.py pruefen                  # doppelt angelegte Personen, abweichende Zahlen, Betriebe mit mehreren Führenden,
                                             # Adressen oder Ruhetagen, Familie (Altersabstand, Widersprüche),
                                             # Erzählstand (zwei Orte zugleich, Weg zu kurz, Strang ohne Chronik) (nur melden)

Im Code:  import weltdb; db = weltdb.verbindung()   # baut neu, wenn nötig
          weltdb.finde("Simon Bartel") -> [ID, ...]; weltdb.ding(ID) -> dict; weltdb.suche(...)

Tabellen
  ding(id, art, name, notiz)               alles mit fester Kennung
  alias(name, id)                          Namen, Kurznamen, Kennungen (ohne Groß/klein)
  eigenschaft(id, schluessel, wert)        Felder der Stichwortnotizen und Register
  beziehung(von, art, zu, quelle)          liegt_in, mitglied_von, wohnt_in_viertel, liegt_an, steht_auf, verbunden_mit,
                                           fuehrt / arbeitet_bei (Person → Betrieb), elternteil_von, grosselternteil_von,
                                           geschwister_von, ehe_mit, partner_von, verwandt_mit (Familie), beteiligt_an,
                                           geschah_an, sendet, an (Geschichte: Chronik und Nachrichtenprotokoll) …
  Arten u. a. betrieb (F2-BT, aus Viertel-, Orts- und Themenbänden) und verein (F2-V, Buch der kleinen Vereine)
  abschnitt(nr, band, anker, ebene, von, bis, text) + abschnitt_fts (Volltext)
  fundstelle(id, band, anker, zeile)       wo ein Ding in den Bänden genannt wird
  wetter(datum, wort, tmin, tmax, mm, neu, hoehe, hoehe_v, wind, nebel_bis, besonderes)   jeder Tag der Wetterchronik
  wetter_fest(datum, uhrzeit, ort, was, kapitel)   Festlegungen aus der Geschichte (Kopf der Wetterchronik)
  startplatz(serie, nr, wagen, klasse, team, team_id, fahrer, person, alter_)   Starterfelder (Teams als Ding „team“, F2-TM)
  rennsitzung(serie, lauf, name, beginn, ende, art, klasse)   Qualifyings und Rennen aus dem Rennkalender
  rennergebnis(beginn, serie, lauf, name, platz, kp, klasse, nr, fahrer, person, aus)   bis zur Zeit der Geschichte (motorsport.py)
  saisonplatz(jahr, serie, wertung, platz, name, person, team)   Meister und Platzierte aus dem Tal (Motorsportchronik)
  ausnahme(nr, abschnitt, element, dokument, regel, grund, datum), ausnahme_anker(nr, anker)   Ausnahmenregister; gedeckt(text)
  leitfaden(name, pfad, zweck, zeilen), leitfaden_abschnitt(…) + leitfaden_fts, leitfaden_form(leitfaden, abschnitt, gegenstand,
           form, ergebnis), leitfaden_frage(leitfaden, gruppe, frage)   die Leitfäden des Vaults; leitfaden_suche, formen, checkliste
  achse_bezug(achse, von, zu, richtung, text, quelle)   Pfeile der Achsen des öffentlichen Netzes (Dinge „achse“ F2-AC mit
           Feldern feld:…, Beteiligte als beteiligt_an; Fraktionen „fraktion“ F2-FK); achsen([name])
  dokument(pfad, name, ordner, dokumentart, quelle)   jedes Dokument der Welt mit seiner Dokumentart (Eigenschaft `dokumentart`;
           Pläne ohne Eigenschaft nach Regelbuch 4 als kanon über den Ordner); dokumentart(name)
  kennzahl(nr, abschnitt, gegenstand, wert_text, wert, ungefaehr, einheit, fundstelle, band, kern)   Zahlenregister
  Bauform: Eigenschaften gf_von/gf_bis, baujahre, baustil, lage_text, material, dach, geschosse je Bauwerk (Gebäudeführer),
           baustil und gf_absatz je Adresse mit eigenem Absatz; bautext(id) liefert den Kanontext zur Gestalt
  strang(kapitel, nr, zeile, ort, ort_id, beginn, ende, namen, woerter, chronik)   jeder Strang der Kapitel aller Geschichten
  aufenthalt(person, von, bis, ort, ort_id, kapitel, strang, grund)   wer wann wo war: Beteiligte der Chronik (nicht am Telefon,
                                           per Chat …) ab ihrer ersten Zeile bis zum Ende des Strangs; ohne Chronik die sieben
                                           aus der Ereigniszeile (grund „ereigniszeile“)
  chronikzuordnung(geschehen, zeit, kapitel, strang)   Chronikzeile → Strang (Zeitfenster, Ort im Text, Strangname); None = ohne Strang
  oeffnung(id, name, regeln, text, band, anker)   Öffnungszeiten aus Bänden und Vollprofilen (Regeln als JSON: Tage, von, bis,
                                           Zeitraum wie advent oder april-oktober); dazu Eigenschaft ruhetag der Betriebe
  name(name, rolle, klasse, herkunft, jahrgang, epoche, regional, nachtrag_lebend, nachtrag_geschichte)   Vorrat der Namen (namen_vorrat.json)
  vergabe(person, name, klasse, lebend)   Vor- und Nachname jeder Person (namen.py), daraus die Zähler des Namensregisters
  halt(name, linien, stadtteil, x, y, benannt, art)   Haltestellenregister (Straßenbahn mit Lage, Passbusse)
  linie(linie, verkehr, weg, laenge, fahrzeit, takt, fahrzeug)   Straßenbahn, Bus, Bahn aus dem Themenband Nahverkehr
  linienhalt(linie, nr, halt, km, minute)   Linienweg als kürzeste Kette der Haltestellen einer Linie, Minute geschätzt
  takt(verkehr, linie, tage, von, bis, minuten, text)   Takte (Minuten nach Mitternacht, tage 0 = Montag), Seilbahnzeiten als Text
  profil(person, kapitel, schluessel, text)   Vollprofile der sieben, Kapitel XI, XIII, XIV, XV (Absätze, Eigenheiten, Stimme);
                                           dazu Eigenschaften nie, tut_nicht, kaffee, marker, sprache, spricht_nicht
"""
import collections, datetime as dt, glob, json, math, os, re, sqlite3, sys
re._MAXCACHE = 100_000   # viele dynamische Suchmuster: nicht ständig neu übersetzen (Tempo, Ergebnis gleich; 25.12.2026)

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
LF = os.path.join(os.path.dirname(os.path.dirname(WELT)), "50 Wissen", "Leitfäden")   # Leitfäden des Vaults (Simon, 24.12.2026)
B = os.path.join(WELT, "Bände")
try: BEZUGSJAHR = json.load(open(os.path.join(HIER, "welt_jahr.json"), encoding="utf-8"))["bezugsjahr"]   # jahreswechsel.py setzt es
except Exception: BEZUGSJAHR = 2026
ERZ = os.path.join(WELT, "Erzählgrundlagen")
STW = os.path.join(WELT, "Stichworte")
IDS = os.path.join(HIER, "welt_ids.json")
DB = os.environ.get("FIRBROOK_WELTDB", os.path.join(HIER, "welt.db"))   # im Vault, aber nicht in git (.gitignore)

PRAEFIX = {"person": "F2-P", "bauwerk": "F2-B", "straße": "F2-S", "platz": "F2-S", "organisation": "F2-O",
           "ereignis": "F2-E", "epoche": "F2-E", "fest": "F2-F", "brauch": "F2-F", "veranstaltung": "F2-F",
           "vereinsbrauch": "F2-F", "viertel": "F2-G", "teilgebiet": "F2-G", "dorf": "F2-G", "hof": "F2-G",
           "zone": "F2-G", "fahrzeug": "F2-FZ", "termin": "F2-T", "betrieb": "F2-BT", "verein": "F2-V",
           "geschehen": "F2-C", "nachricht": "F2-NA", "einsatz": "F2-EZ", "kleidung": "F2-K", "zeitleiste": "F2-H", "raum": "F2-R"}
NATUR = "F2-N"


def _lies(p):
    if not os.path.exists(p): return ""   # Firbrook II: Bände der Hauptfiguren von Firbrook gibt es hier nicht
    with open(p, encoding="utf-8") as f: t = f.read()
    return re.sub(r"\A---\ndokumentart: \w+\n---\n", "\n\n\n", t)   # Kopf nur mit der Dokumentart als Leerzeilen (24.12.2026)


def _lies_roh(p):
    with open(p, encoding="utf-8") as f: return f.read()


def _frontmatter(text):
    if not text.startswith("---"): return {}
    kopf = text.split("---", 2)[1]; out = {}
    for z in kopf.split("\n"):
        m = re.match(r"^([a-z_]+):\s*(.*)$", z)
        if not m: continue
        k, v = m[1], m[2].strip()
        if v.startswith("["):
            out[k] = [x.strip().strip('"') for x in re.findall(r'"[^"]*"|[^,\[\]]+', v[1:-1]) if x.strip().strip('"')]
        else:
            out[k] = v.strip('"')
    return out


def _link_ziel(s):
    m = re.match(r"\[\[([^\]|#]+)", s or ""); return m[1].strip() if m else (s or "").strip()


def _zellen(z):
    return [c.strip() for c in re.split(r"(?<!\\)\|", z.strip().strip("|"))]


# ------------------------------------------------------------------ feste Kennungen

class Kennungen:
    def __init__(self):
        self.d = json.load(open(IDS, encoding="utf-8")) if os.path.exists(IDS) else {"stand": None, "zaehler": {}, "ids": {}}
        self.neu = 0

    def hole(self, praefix, schluessel):
        k = f"{praefix}|{schluessel}"
        if k not in self.d["ids"]:
            n = self.d["zaehler"].get(praefix, 0) + 1; self.d["zaehler"][praefix] = n
            self.d["ids"][k] = f"{praefix}-{n:05d}"; self.neu += 1
        return self.d["ids"][k]

    def sichern(self):
        if self.neu:
            self.d["stand"] = dt.date.today().isoformat()
            json.dump(self.d, open(IDS, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)


# ------------------------------------------------------------------ bauen

def _abschnitte(band, text):
    zeilen = text.split("\n"); out = []; aktuell = [band, band, 0, 1, []]
    for i, z in enumerate(zeilen, 1):
        m = re.match(r"^(#{1,4})\s+(.+?)\s*$", z)
        if m:
            if aktuell[4]: out.append((band, aktuell[1], aktuell[2], aktuell[3], i - 1, "\n".join(aktuell[4])))
            aktuell = [band, m[2].strip(), len(m[1]), i, []]
        else:
            aktuell[4].append(z)
    if aktuell[4]: out.append((band, aktuell[1], aktuell[2], aktuell[3], len(zeilen), "\n".join(aktuell[4])))
    return out


def leitfaeden_lesen():
    """Leitfäden aus `50 Wissen/Leitfäden/`: (leitfaden, leitfaden_abschnitt, leitfaden_form, leitfaden_frage).
    Formen: Tabellenzeilen mit drei Spalten in Abschnitten, deren Überschrift „Weltdatenbank“ enthält; Fragen: Zeilen „- [ ] …“
    und „☐ …“ mit der Überschrift darüber als Gruppe."""
    lf, la, lform, lfrage = [], [], [], []; nr = 0
    for pfad in sorted(glob.glob(os.path.join(LF, "*.md"))):
        name = os.path.basename(pfad)[:-3]; text = _lies_roh(pfad); z_ = text.split("\n")
        zweck = next((re.sub(r"^\*\*Zweck[^*]*:\*\*\s*", "", z).strip() for z in z_ if z.startswith("**Zweck")), "")
        lf.append((name, os.path.relpath(pfad, os.path.dirname(LF)), zweck[:500], len(z_)))
        for a in _abschnitte(name, text):
            nr += 1; la.append((nr,) + a)
        kopf = name; db_teil = False
        for z in z_:
            h = re.match(r"^(#{2,4})\s+(.+?)\s*$", z)
            if h:
                kopf = h[2]
                if len(h[1]) == 2 or "Weltdatenbank" in h[2]: db_teil = "Weltdatenbank" in h[2]
                continue
            if db_teil and z.startswith("|") and not z.startswith("|---"):
                c = [x.strip() for x in _zellen(z)]; c[:1] = [re.sub(r"^\*\*(.+?)\*\*$", r"\1", c[0])] if c else []
                if len(c) == 3 and c[0] not in ("Gegenstand", "Dokument", "Plan", "Teil", "Bereich", "Regel", "Art"):
                    lform.append((name, kopf, c[0], c[1], c[2]))
            m = re.match(r"^\s*(?:- \[ \]|☐)\s+(.+?)\s*$", z)
            if m: lfrage.append((name, kopf, m[1]))
    return lf, la, lform, lfrage


def leitfaden_suche(woerter, n=10):
    """Volltextsuche in den Leitfäden: [(leitfaden, anker, zeile, ausschnitt)]."""
    q = " ".join(f'"{w}"' for w in re.findall(r"[\wÄÖÜäöüß-]+", woerter))
    if not q: return []
    return verbindung().execute("select a.leitfaden, a.anker, a.von, snippet(leitfaden_fts, 0, '»', '«', ' … ', 18) from leitfaden_fts f "
                                "join leitfaden_abschnitt a on a.nr=f.rowid where leitfaden_fts match ? order by rank limit ?", (q, n)).fetchall()


def formen(typ):
    """Formen, in denen die Datenbank einen Dokumenttyp liest (Abschnitt „In der Weltdatenbank“ seines Leitfadens):
    [(leitfaden, gegenstand, form, ergebnis)]."""
    return verbindung().execute("select leitfaden, gegenstand, form, ergebnis from leitfaden_form where lower(leitfaden) like ? order by rowid",
                                (f"%{typ.lower()}%",)).fetchall()


def checkliste(typ):
    """Fragen der Checklisten eines Leitfadens: [(leitfaden, gruppe, frage)]."""
    return verbindung().execute("select leitfaden, gruppe, frage from leitfaden_frage where lower(leitfaden) like ? order by rowid",
                                (f"%{typ.lower()}%",)).fetchall()


ABGELEITETE_FELDER = {"geburtstag", "rolle", "ort", "ort_art", "wohnort", "arbeit", "fuehrt", "team", "eltern", "kinder", "partner",
                      "geschwister", "grosseltern", "enkel", "verwandt"}   # schreibt eigenschaften.py aus der Datenbank; nicht zurücklesen

STW_REIHE = ["Organisationen", "Feste und Bräuche", "Natur und Landschaft", "Personen", "Ereignisse", "Vereine und Ligen",
             "Stadtteile und Orte", "Straßen und Plätze", "Bauwerke"]   # feste Reihenfolge der Ordner: bei gleichem Namen gewinnt der frühere
                                                                     # (Organisation vor Bauwerk, wie die Datenbank es bisher las), auf jedem Rechner gleich


def _stw_dateien():
    def k(p):
        teil = os.path.relpath(p, STW).split(os.sep)[0]
        return (STW_REIHE.index(teil) if teil in STW_REIHE else len(STW_REIHE), teil, p)
    return sorted(glob.glob(os.path.join(STW, "**", "*.md"), recursive=True), key=k)


def bauen(still=False):
    t0 = dt.datetime.now()
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    tmp = DB + ".neu"
    if os.path.exists(tmp): os.remove(tmp)
    c = sqlite3.connect(tmp)
    c.executescript("""
    create table ding(id text primary key, art text, name text, notiz text);
    create table alias(name text, id text);
    create table eigenschaft(id text, schluessel text, wert text);
    create table beziehung(von text, art text, zu text, quelle text);
    create table abschnitt(nr integer primary key, band text, anker text, ebene int, von int, bis int, text text);
    create virtual table abschnitt_fts using fts5(text, content='abschnitt', content_rowid='nr', tokenize='unicode61 remove_diacritics 2');
    create table fundstelle(id text, band text, anker text, zeile int);
    create table meta(schluessel text primary key, wert text);
    create table verbindung(von text, zu text, richtung text, stufe text, grund text, quelle text);
    create table spitzname(person text, name text, von text, nicht text, quelle text);
    create table gag(titel text, gruppe text, beteiligte text, text text, quelle text);
    create table achse_bezug(achse text, von text, zu text, richtung text, text text, quelle text);
    create table lage(id text, x real, y real, quelle text);
    create table hausnummer(x real, y real, nummer text, strasse text);
    create table strassenverlauf(strasse text, quelle text, teil int, punkte text);
    create table beschriftung(x real, y real, text text);
    create table planmass(ort text, band text, plan text, name text, a text, b text, text text);
    create table planraum(haus text, band text, plan text, gebaeude text, geschoss text, raum text, flaeche real, wohnflaeche real);
    create table dokument(pfad text, name text, ordner text, dokumentart text, quelle text);
    create table leitfaden(name text, pfad text, zweck text, zeilen int);
    create table leitfaden_abschnitt(nr integer primary key, leitfaden text, anker text, ebene int, von int, bis int, text text);
    create virtual table leitfaden_fts using fts5(text, content='leitfaden_abschnitt', content_rowid='nr', tokenize='unicode61 remove_diacritics 2');
    create table leitfaden_form(leitfaden text, abschnitt text, gegenstand text, form text, ergebnis text);
    create table leitfaden_frage(leitfaden text, gruppe text, frage text);
    create table zone(karte text, klasse text, farbe text, ring int, punkte text, xmin real, ymin real, xmax real, ymax real);
    create table termin_tag(id text, datum text, uhrzeit text, ort text);
    create table spiel(liga text, spieltag int, datum text, zeit text, heim text, gast text, tore_heim int, tore_gast int, vermerk text);
    create table tor(datum text, heim text, gast text, minute text, stand text, schuetze text, person text);
    create table wetter(datum text primary key, wort text, tmin real, tmax real, mm real, neu int, hoehe int, hoehe_v int, wind text, nebel_bis text, besonderes text);
    create table wetter_fest(datum text, uhrzeit text, ort text, was text, kapitel text);
    create table startplatz(serie text, nr text, wagen text, klasse text, team text, team_id text, fahrer text, person text, alter_ int);
    create table rennsitzung(serie text, lauf text, name text, beginn text, ende text, art text, klasse text);
    create table rennergebnis(beginn text, serie text, lauf text, name text, platz int, kp int, klasse text, nr text, fahrer text, person text, aus int);
    create table saisonplatz(jahr int, serie text, wertung text, platz int, name text, person text, team text);
    create table profil(person text, kapitel text, schluessel text, text text);
    create table ausnahme(nr int, abschnitt text, element text, dokument text, regel text, grund text, datum text);
    create table ausnahme_anker(nr int, anker text, art text);
    create table kennzahl(nr int, abschnitt text, gegenstand text, wert_text text, wert real, ungefaehr int, einheit text, fundstelle text, band text, kern text);
    create table strang(kapitel text, nr int, zeile int, ort text, ort_id text, beginn text, ende text, namen text, woerter int, chronik int);
    create table aufenthalt(person text, von text, bis text, ort text, ort_id text, kapitel text, strang int, grund text);
    create table chronikzuordnung(geschehen text, zeit text, kapitel text, strang int);
    create table halt(name text, linien text, stadtteil text, x real, y real, benannt text, art text);
    create table linie(linie text, verkehr text, weg text, laenge real, fahrzeit int, takt text, fahrzeug text);
    create table linienhalt(linie text, nr int, halt text, km real, minute real);
    create table takt(verkehr text, linie text, tage text, von int, bis int, minuten int, text text);
    create table oeffnung(id text, name text, regeln text, text text, band text, anker text);
    create table name(name text, rolle text, klasse text, herkunft text, jahrgang text, epoche text, regional int, nachtrag_lebend int, nachtrag_geschichte int);
    create table vergabe(person text, name text, klasse text, lebend int);
    """)
    K = Kennungen(); dinge = {}; aliase = []; eig = []; bez = []

    def ding(i, art, name, notiz=""):
        if i not in dinge: dinge[i] = (i, art, name, notiz)
        if art in ("zeitleiste", "geschehen", "nachricht", "einsatz"): return   # lange Texte sind keine Namen
        aliase.append((name.lower(), i))
        kurz = re.sub(r"\s*\([^)]*\)$", "", name).strip()   # „Rathaus (Glenhaven)“ heißt im Text „Rathaus“
        if kurz != name and len(kurz) >= 6 and art != "raum": aliase.append((kurz.lower(), i))

    # Personen: Kennungen aus personen_ids.json
    pid = json.load(open(os.path.join(HIER, "personen_ids.json"), encoding="utf-8"))
    try:
        _pj = json.load(open(os.path.join(HIER, "personen.json"), encoding="utf-8"))
        _pj = _pj.get("personen", _pj) if isinstance(_pj, dict) else _pj
        text_von = {x["name"]: x.get("text", "") for x in _pj if isinstance(x, dict) and x.get("name")}
    except Exception:
        text_von = {}
    for p in pid["personen"]:
        if p.get("status") not in (None, "aktiv"): continue
        ding(p["id"], "person", p["name"], p.get("notiz", ""))
        ohne = re.sub(r"^(Dr\.|Prof\.|Abt|Äbtissin|Bruder|Schwester|Pater|Mutter|Fürst|Fürstin|Graf|Gräfin|Herzog|Herzogin|König|Königin|Ritter|Sir|Lady)\s+", "", p["name"])
        if ohne != p["name"] and " " in ohne: aliase.append((ohne.lower(), p["id"]))
        if p.get("geburtsjahr"): eig.append((p["id"], "geburtsjahr", str(p["geburtsjahr"])))
        if p.get("rolle"): eig.append((p["id"], "rolle", p["rolle"]))
        elif text_von.get(p["name"]):   # Eintrag ohne Rolle im Kopf („**Ronja Albrecht (28)** — ihre Freundin aus dem Studium, …“): erster Satzteil
            eig.append((p["id"], "rolle", re.split(r"[,.;]", text_von[p["name"]], maxsplit=1)[0].strip()[:80]))
        if p.get("zeit"): eig.append((p["id"], "zeit", p["zeit"]))
        # wer außerhalb des Tals lebt (Tristans Eltern, Ronja Albrecht), zählt im Namensregister nicht (Simon, 25.12.2026; Ausnahmenregister 1)
        if re.search(r"lebt[^.;]{0,30} außerhalb des Tals", (p.get("rolle") or "") + " " + text_von.get(p["name"], "")):
            eig.append((p["id"], "wohnt_ausserhalb", "außerhalb des Tals"))
    person_nach_notiz = {p.get("notiz"): p["id"] for p in pid["personen"]}

    # Stichwortnotizen: alles andere bekommt eine feste Kennung, Felder werden Eigenschaften und Beziehungen
    notiz_id = {}
    for pfad in _stw_dateien():
        fm = _frontmatter(_lies(pfad)); typ = fm.get("typ", "")
        name = os.path.basename(pfad)[:-3]; rel = os.path.relpath(pfad, os.path.dirname(os.path.dirname(WELT)))
        if typ == "person":
            i = person_nach_notiz.get(rel) or fm.get("id")
            if not i: continue
        elif re.match(r"^[A-Z]{2}-\d+$", fm.get("nummer", "")):   # Kennungen der Bände (ST-, DK-) gelten
            i = fm["nummer"]
        else:
            i = K.hole(PRAEFIX.get(typ, NATUR), name)
        ding(i, typ, name, rel); notiz_id[name.lower()] = i
        for a in fm.get("aliases", []) if isinstance(fm.get("aliases"), list) else []:
            aliase.append((a.lower(), i))
        for k, v in fm.items():
            if k in ("aliases", "tags", "welt", "dokumentart", "typ") or (typ == "person" and k in ABGELEITETE_FELDER): continue
            for w in (v if isinstance(v, list) else [v]):
                if w: eig.append((i, k, w))
    # Beziehungen aus den Feldern (Ziele über Notizname)
    art_von = {"liegt_in": "liegt_in", "viertel": "viertel_notiz", "organisation": "mitglied_von"}   # Wohnen gilt nach dem Buch der Menschen
    for pfad in _stw_dateien():
        text = _lies(pfad); fm = _frontmatter(text); name = os.path.basename(pfad)[:-3]
        i = notiz_id.get(name.lower())
        if not i: continue
        for feld, art in art_von.items():
            for w in (fm.get(feld) if isinstance(fm.get(feld), list) else [fm.get(feld)] if fm.get(feld) else []):
                z = notiz_id.get(_link_ziel(w).lower())
                if z: bez.append((i, art, z, "Stichwortnotiz"))
        if fm.get("adresse"):
            st = re.sub(r"\s+\d+\w?$", "", fm["adresse"]).strip()
            z = notiz_id.get(st.lower())
            if z: bez.append((i, "liegt_an", z, "Stichwortnotiz"))
        m = re.search(r"^## Verbunden mit\n(.+?)(?:\n## |\Z)", text, re.S | re.M)
        if m:
            for ziel in re.findall(r"\[\[([^\]|#]+)", m[1]):
                z = notiz_id.get(ziel.strip().lower())
                if z and z != i: bez.append((i, "verbunden_mit", z, "Stichwortnotiz"))

    # Bauwerke aus dem Gebäudeführer, die keine Notiz haben
    bw = json.load(open(os.path.join(HIER, "bauwerke.json"), encoding="utf-8"))
    for st, name in bw.items():
        if st not in dinge: ding(st, "bauwerk", name)
        aliases_st = [st.lower(), name.lower()]
        aliase.extend((a, st) for a in aliases_st)

    # Kurzname eines Bauwerks („Kathedrale“ für „Kathedrale St. Nikolaus“), wenn das erste Wort nur ein Bauwerk anfängt und nichts anderes so heißt
    vorhanden_a = {a_ for a_, _ in aliase}
    erst = {}
    for i, (_, art, n, _) in dinge.items():
        if art == "bauwerk" and " " in n: erst.setdefault(n.split()[0].lower(), set()).add(i)
    for w, ids in erst.items():
        if len(ids) == 1 and len(w) >= 6 and w not in vorhanden_a and w[0].isalpha(): aliase.append((w, next(iter(ids))))

    # Fahrzeuge aus den Fuhrparkdokumenten: Funkrufname als Schlüssel, Stellplatz als Beziehung
    for datei in sorted(glob.glob(os.path.join(B, "Fuhrparkdokument_*.md"))):
        band = os.path.basename(datei)[:-3]
        for z in _lies(datei).split("\n"):
            m = re.match(r"^### ([^·]+?) · ([^·]+?) · (\d{4}) · (.+?)\s*$", z)
            if not m: continue
            fr, typ, bj, platz = (x.strip() for x in m.groups())
            i = K.hole("F2-FZ", f"{band}|{fr}")
            ding(i, "fahrzeug", f"{fr} {typ}", band)
            aliase.extend(((fr.lower(), i), (f"{fr} {typ}".lower(), i)))
            eig.extend(((i, "funkrufname", fr), (i, "fahrzeugtyp", typ), (i, "baujahr", bj), (i, "stellplatz", platz), (i, "quelle", band)))

    # Wagen, die nur in einem Hausbuch stehen (Simon, 25.12.2026: Autos der Eltern in der Remise der Kurstraße 5): „an Tor N ein
    # **Name** … in Farbe“ im Absatz „**Nebengebäude.**“; wer sie fährt, aus „Die zwei Elektrowagen fahren A und B“. Wagen aus dem
    # Fuhrparkdokument (Shelby, Audi RS 5) werden dort gelesen und hier übergangen.
    fz_fp = set()
    fp_txt = _lies(os.path.join(B, "Fuhrparkdokument_Privatfahrzeuge.md")) if os.path.exists(os.path.join(B, "Fuhrparkdokument_Privatfahrzeuge.md")) else ""
    for m_ in re.finditer(r"^#### ([^·]+?) · ([^·]+?) ·", fp_txt, re.M): fz_fp.update((m_[1].strip().lower(), m_[2].strip().lower()))
    pers_v = {a.split()[0]: j for a, j in aliase if j.startswith("F2-P") and " " in a}
    for datei in sorted(glob.glob(os.path.join(B, "Hausbuch_*.md"))):
        band = os.path.basename(datei)[:-3]
        absatz = next((z for z in _lies(datei).split("\n") if z.startswith("**Nebengebäude.**")), "")
        fahrer = re.search(r"Die (?:zwei|beiden) \w+ fahren ([A-ZÀ-ÖØ-Þ][\wäöüßáéíóú]+) und ([A-ZÀ-ÖØ-Þ][\wäöüßáéíóú]+)", absatz)
        fahrer = [pers_v.get(x.lower()) for x in fahrer.groups()] if fahrer else []
        bj = re.search(r"beide von (\d{4})", absatz)
        for m_ in re.finditer(r"an Tor (\d) (?:der|die|das|ein|eine) \*\*([^*]+)\*\*([^,.]*?)(?= und an Tor|[,.])", absatz):
            name = m_[2].strip()
            if any(name.lower() in x or x in name.lower() for x in fz_fp): continue
            i = K.hole("F2-FZ", f"{band}|{name}")
            ding(i, "fahrzeug", name, band); aliase.append((name.lower(), i))
            farbe = re.search(r"\bin (.+)$", m_[3].strip())
            eig.extend(((i, "stellplatz", f"Remise, Tor {m_[1]}"), (i, "quelle", band), (i, "privat", name)))
            if farbe: eig.append((i, "ausfuehrung", farbe[1].strip()))
            eig.append((i, "fahrzeugtyp", (name + " " + re.sub(r"\s*\bin .+$", "", m_[3].strip())).strip()))
            if bj: eig.append((i, "baujahr", bj[1]))
            for f_ in fahrer:
                if f_: bez.append((f_, "faehrt", i, band))

    # Privatfahrzeuge der sieben und Rennwagen: „#### Name · Typ · Baujahr · Stellplatz“ unter „### Person“ bzw. „## 4 · Rennwagen“
    privat = os.path.join(B, "Fuhrparkdokument_Privatfahrzeuge.md")
    if os.path.exists(privat):
        pers = {a: j for a, j in aliase if j.startswith("F2-P")}
        txt = _lies(privat); halter = None; i = None; uebers = {}
        for z in txt.split("\n"):
            if z.startswith("| ") and not z.startswith("| Fahrzeug") and not z.startswith("|---"):
                cz = _zellen(z)
                if len(cz) >= 8: uebers[(cz[0], cz[1])] = cz[2]
        for z in txt.split("\n"):
            h3 = re.match(r"^### (.+?)\s*$", z)
            if h3: halter = pers.get(h3[1].strip().lower()); continue
            if z.startswith("## 4"): halter = None
            m = re.match(r"^#### ([^·]+?) · ([^·]+?) · ([^·]+?) · (.+?)\s*$", z)
            if m:
                name, typ, bj, platz = (x.strip() for x in m.groups())
                i = K.hole("F2-FZ", f"Fuhrparkdokument_Privatfahrzeuge|{name}")
                ding(i, "fahrzeug", f"{name} ({typ})", "Fuhrparkdokument_Privatfahrzeuge")
                aliase.append((typ.lower(), i))
                if name.lower() not in ("camper", "campervan", "reisemobil") and len(name) >= 4: aliase.append((name.lower(), i))
                eig.extend(((i, "fahrzeugtyp", typ), (i, "baujahr", bj), (i, "stellplatz", platz), (i, "privat", name), (i, "quelle", "Fuhrparkdokument_Privatfahrzeuge")))
                hn = next((v for (f, hh), v in uebers.items() if f == name and halter and pers.get(hh.lower()) == halter), "")
                if hn: eig.append((i, "art", hn))
                if halter: bez.append((halter, "haelt", i, "Fuhrparkdokument_Privatfahrzeuge"))
                continue
            if not i: continue
            aus = re.match(r"^- \*\*Ausführung:\*\* ([^;]+)", z)
            if aus: eig.append((i, "ausfuehrung", aus[1].strip()))
            lack = re.search(r"Außen (?:\w+ )?in ([^.]+?) lackiert", z)
            if lack: eig.append((i, "ausfuehrung", lack[1].strip()))
            nm_ = re.match(r"^- \*\*Name:\*\* ([^.]+)\.", z)
            if nm_: eig.append((i, "spitzname", nm_[1].strip())); aliase.append((nm_[1].strip().lower(), i))
            sp_ = re.search(r"\bheißt ([A-ZÀ-ÖØ-Þ][\wäöüß]+(?: [A-ZÀ-ÖØ-Þ][\wäöüß]+)?)", z)
            if sp_ and z.startswith("- **Besonderheiten:**"):
                eig.append((i, "spitzname", sp_[1])); aliase.append((sp_[1].lower(), i))
            fa = re.match(r"^- \*\*Team und Fahrer(?:in)?:\*\* ([^,]+), ([^,]+), Startnummer (\d+)", z)
            if fa and pers.get(fa[2].strip().lower()):
                bez.append((pers[fa[2].strip().lower()], "faehrt_rennwagen", i, "Fuhrparkdokument_Privatfahrzeuge")); eig.append((i, "team", fa[1].strip()))
            ant = re.match(r"^- \*\*(?:Antrieb|Fahrgestell und Motor|Motor):\*\* (.+)", z)
            if ant: eig.append((i, "antrieb", ant[1][:160]))

        # Farbe ohne Ausführung im Fuhrparkdokument: aus dem Vollprofil der Halterin oder des Fahrers (Kapitel XII: Zeile des
        # Fahrzeugs, beim Rennwagen der Absatz „**Rennwagen.**“ mit dem Design)
        FARBW = r"(?:leuchtend |hell|dunkel)?(?:rot|royalblau|marineblau|blau|weiß|schwarz|gelb|grün|grau|silber\w*|creme\w*|rosa|altrosa|orange|beige|braun)"
        hat_farbe = {x[0] for x in eig if x[1] == "ausfuehrung"}
        for v, art_, f_, q in bez:
            if q != "Fuhrparkdokument_Privatfahrzeuge" or f_ in hat_farbe: continue
            pn = dinge.get(v, (0, "", ""))[2]
            pfad = os.path.join(B, "Vollprofil_" + pn.replace(" ", "_").replace("ë", "e").replace("é", "e").replace("'", "") + ".md")
            if not os.path.exists(pfad): continue
            vp = _lies(pfad); kurz = next((w for (i_, k_, w) in eig if i_ == f_ and k_ == "privat"), "")
            if art_ == "faehrt_rennwagen":
                absatz = re.search(r"\*\*Rennwagen\.\*\*([^\n]+)", vp)
                stelle = absatz[1] if absatz else ""
            else:
                zeile = re.search(r"^\| " + re.escape(kurz) + r" \|([^\n]+)", vp, re.M)
                stelle = zeile[1] if zeile else ""
            farben = list(dict.fromkeys(m.lower() for m in re.findall(r"\b" + FARBW + r"\b", stelle, re.I)))
            if farben:
                eig.append((f_, "ausfuehrung", ", ".join(farben) + f" (Vollprofil {pn})")); hat_farbe.add(f_)

    # Termine aus den Kalendern (Regeln wie termine.py)
    try:
        sys.path.insert(0, HIER); import termine
        for quelle, datei in (("Stadt", "Terminkalender.md"), ("persönlich", "Persoenliche_Terminkalender.md")):
            for abschnitt, regel, was, rest in termine.lesen(datei):
                i = K.hole("F2-T", f"{datei}|{abschnitt}|{was[:80]}")
                ding(i, "termin", was.split(":")[0][:120], datei)
                eig.extend(((i, "regel", regel), (i, "abschnitt", abschnitt), (i, "kalender", quelle), (i, "text", was)))
                if quelle == "persönlich":
                    p = [x for x in dinge.values() if x[1] == "person" and x[2] == abschnitt]
                    if p: bez.append((i, "termin_von", p[0][0], datei))
                ort = rest.split("·")[1].strip() if rest.count("·") >= 1 else ""
                if ort: eig.append((i, "ort", ort))
    except Exception as e:
        eig.append(("_", "fehler_termine", str(e)))
    # Termin und gleichnamiges Fest, Brauch oder Veranstaltung verbinden (Kalenderzeile ↔ Stichwortnotiz)
    feste = {n.lower(): i for i, (_, art, n, _) in dinge.items() if art in ("fest", "brauch", "veranstaltung", "vereinsbrauch")}
    feste.update({a_: j for a_, j in aliase if j in dinge and dinge[j][1] in ("fest", "brauch", "veranstaltung", "vereinsbrauch") and len(a_) >= 6})
    for i, (_, art, n, _) in list(dinge.items()):
        if art != "termin": continue
        nl = n.lower()
        if nl in feste: bez.append((i, "termin_von", feste[nl], "Name")); continue
        # „Winterturnier der Ritter, seit 1290; …“ → Winterturnier der Ritter (Kalenderzeile beginnt mit dem Namen)
        k = next((k for k in sorted(feste, key=len, reverse=True) if nl.startswith(k) and nl[len(k):len(k) + 1] in (",", ";", " ", "(", ":")), None)
        if k: bez.append((i, "termin_von", feste[k], "Name am Anfang")); continue
        # „Herbstmarkt mit Käsepreis“ → Käsepreis (Name ab 8 Zeichen als ganzes Wort in der Kalenderzeile)
        k = next((k for k in sorted(feste, key=len, reverse=True) if len(k) >= 8 and re.search(r"(?<![\wäöüß])" + re.escape(k) + r"(?![\wäöüß])", nl)), None)
        if k: bez.append((i, "termin_von", feste[k], "Name in der Zeile"))
    # Was so noch ohne Termin ist: alle Wörter des Namens ab 5 Buchstaben (Wortanfang ohne Endung) in Text, Regel und Ort einer Kalenderzeile
    # („Großer Weihnachtsbaum der Stadt“ ↔ „… stellt den großen Weihnachtsbaum der Stadt …“; „Adventszirkus“ ↔ „… dazu der Adventszirkus“)
    verbunden = {z for _, a_, z, _ in bez if a_ == "termin_von"}
    tt = {}
    for j, k_, w in eig:
        if j in dinge and dinge[j][1] == "termin" and k_ in ("text", "regel", "ort"): tt[j] = tt.get(j, "") + " " + w.lower()
    for f_, (_, art, n, _) in list(dinge.items()):
        if art not in ("fest", "brauch", "veranstaltung", "vereinsbrauch") or f_ in verbunden: continue
        worte = [w.lower()[:max(5, len(w) - 2)] for w in re.findall(r"[\wäöüßÄÖÜ]{5,}", n)]   # Wortanfang ohne die letzten zwei Buchstaben (großer/großen)
        if not worte or (len(worte) == 1 and len(n) < 8): continue
        for j, txt in tt.items():
            if all(re.search(r"(?<![\wäöüß])" + re.escape(w), txt) for w in worte):
                bez.append((j, "termin_von", f_, "Wörter des Namens"))
    # Interne Feiern (Simon, 22.12.2026: „Es sind keine öffentliche Termine also haben sie im Terminkalender nichts zu suchen“):
    # Fest ohne Kalenderzeile, das in einem Organisationsband steht → Termin aus der Zeile des Bands, die das erste Wort des Namens
    # und eine Zeitangabe nennt („Weihnachtsessen … am Freitag vor dem 2. Advent“)
    verbunden = {z for _, a_, z, _ in bez if a_ == "termin_von"}
    q_ = {}
    for j, k_, w in eig:
        if k_ == "quelle": q_.setdefault(j, []).append(w)
    zeitrx = re.compile(r"Advent|Dezember|Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Ostern|Pfingsten|"
                        r"Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag|Heiligabend|\b\d{1,2}\. ")
    for f_, (_, art, n, _) in list(dinge.items()):
        if art not in ("fest", "brauch", "veranstaltung", "vereinsbrauch") or f_ in verbunden: continue
        erstes = (re.findall(r"[\wäöüßÄÖÜ]{5,}", n) or [""])[0]
        if not erstes: continue
        for band in [b for b in q_.get(f_, []) if b.startswith("Organisationsband_")]:
            z = next((z for z in _lies(os.path.join(B, band + ".md")).split("\n") if erstes in z and zeitrx.search(z)), None)
            if z:
                zt = re.sub(r"\*\*|\[\[[^|\]]*\|?|\]\]", "", z).strip(" |")
                eig.append((f_, "termin_intern", f"{band}: {re.sub(r'\s*\|\s*', ' · ', zt)[:200]}")); break

    # Betriebe (Läden, Gasthäuser, Werkstätten …) aus den Viertel-, Orts- und Themenbänden, Vereine aus dem Buch der kleinen Vereine
    betriebe_lesen(ding, aliase, eig, bez, dinge, K)

    # Familie: Verwandtschaft aus Übersichtstabellen, Zuordnungszeilen, Personeneinträgen und Vollprofilen
    familie_lesen(aliase, bez, dinge)

    # Geschichte: Chronik und Nachrichtenprotokoll mit Beteiligten (über die Besetzung des Kapitels), Orten und Strang
    geschichte_lesen(ding, aliase, eig, bez, dinge, K)

    # Feuerwehr: Personal (Organisationsband Kap. 6, Personenband) und Einsätze (Einsatzchronik)
    feuerwehr_lesen(ding, aliase, eig, bez, dinge, K)

    # Kleiderschränke: jedes Stück mit Kennung, Kategorie, Beschreibung, Wärme (geschätzt aus Kategorie und Beschreibung)
    kleider_lesen(ding, aliase, eig, bez, dinge, K)

    # Öffentliches Netz: Fraktionen, Achsen mit Beteiligten und Pfeilen, Rollen der Akteure (Simon, 24.12.2026)
    achse_rows = oeffentlich_lesen(ding, aliase, eig, bez, dinge, K)

    # Beziehungsnetze, Spitznamen, Running Gags, Ortsspitznamen
    netz = netze_lesen(aliase, dinge)
    c.executemany("insert into verbindung values (?,?,?,?,?,?)", netz["verbindung"])
    c.executemany("insert into spitzname values (?,?,?,?,?)", netz["spitzname"])
    c.executemany("insert into gag values (?,?,?,?,?)", netz["gag"])
    c.executemany("insert into achse_bezug values (?,?,?,?,?,?)", achse_rows)
    aliase.extend(netz["ortsalias"])

    # Abschnitte und Volltext
    nr = 0; abschn = []
    for datei in sorted(glob.glob(os.path.join(B, "*.md")) + sorted(glob.glob(os.path.join(ERZ, "*.md")))):
        band = os.path.basename(datei)[:-3]
        if band == "Vorbildband": continue
        for a in _abschnitte(band, _lies(datei)):
            nr += 1; abschn.append((nr,) + a)
    c.executemany("insert into abschnitt values (?,?,?,?,?,?,?)", abschn)
    c.execute("insert into abschnitt_fts(abschnitt_fts) values('rebuild')")

    # Leitfäden des Vaults (Simon, 24.12.2026: „Wir binden die Leitfäden in die Firbrooker Datenbank ein“): eigene Tabellen,
    # damit ihre neutralen Beispiele nicht in die Prüfungen der Welt geraten
    lf, la, lform, lfrage = leitfaeden_lesen()
    c.executemany("insert into leitfaden values (?,?,?,?)", lf)
    c.executemany("insert into leitfaden_abschnitt values (?,?,?,?,?,?,?)", la)
    c.execute("insert into leitfaden_fts(leitfaden_fts) values('rebuild')")
    c.executemany("insert into leitfaden_form values (?,?,?,?,?)", lform)
    c.executemany("insert into leitfaden_frage values (?,?,?)", lfrage)

    # Fundstellen: Namen und mehrwortige Aliase in den Zeilen der Bände (nicht der Erzählgrundlagen)
    namen = {}
    for a, i in aliase:
        if len(a) < 4 or re.fullmatch(r"fb-[a-z]+-\d+", a): continue
        if " " not in a and not re.match(r"st-\d+", a) and a.count("-") == 0 and len(a) < 6: continue
        namen.setdefault(a, set()).add(i)
    erstes = {}
    for a in namen: erstes.setdefault(a.split(" ")[0], []).append(a)
    for k in erstes: erstes[k].sort(key=len, reverse=True)
    fund = []
    einnamen = sorted({(re.sub(r"^\S+ ", "", n) if re.match(r"^(Säumer|Säumerin|Abt|Äbtissin|Bruder|Schwester|Pater|Fürst|Fürstin|Ritter) ", n) else n, i)
                       for i, (_, art, n, _) in dinge.items() if art == "person" and n and len(re.sub(r"^\S+ ", "", n).split()) == 1
                       and i not in {x for x, *_ in []}})
    einnamen = [(n_, i) for n_, i in einnamen if " " not in n_ and len(n_) >= 3]
    vornamen_anderer = {n.split()[0] for i, (_, art, n, _) in dinge.items() if art == "person" and n and len(n.split()) > 1}
    for nr_, band, anker, ebene, von, bis, text in abschn:
        if band not in {os.path.basename(x)[:-3] for x in sorted(glob.glob(os.path.join(B, "*.md")))}: continue
        for k, zeile in enumerate(text.split("\n"), von + 1):
            klein = zeile.lower(); gesehen = set()
            for w in set(re.findall(r"[\wäöüßéèêàâçëïîôûùœ'’/-]+", klein)) | set(re.findall(r"[\wäöüßéèêàâçëïîôûùœ'’-]+", klein)):
                for a in erstes.get(w, ()):
                    if a in klein and re.search(r"(?<![\w])" + re.escape(a) + r"(?![\w])", klein):
                        for i in namen[a]:
                            if i not in gesehen: gesehen.add(i); fund.append((i, band, anker, k))
            # Personen mit nur einem Namen (Nuala, Angus, Ríona): genau so geschrieben, nicht Teil eines längeren Namens
            # („Mairi Lowther“ ist nicht Mairi; 25.12.2026)
            for n_, i in einnamen:
                if n_ not in zeile or band.startswith("Namensregister"): continue
                # Vorname auch einer anderen Person (Nuala MacPherson): nur Zeilen mit einer Jahreszahl vor 1950
                if n_ in vornamen_anderer and not re.search(r"\b(1[0-8]\d\d|19[0-4]\d)\b", zeile): continue
                for m in re.finditer(r"(?<![\w-])" + re.escape(n_) + r"(?![\w-])", zeile):
                    if re.match(r" [A-ZÄÖÜ][a-zäöüßéè]", zeile[m.end():]) or re.search(r"[A-ZÄÖÜ][a-zäöüßéè]+ $", zeile[:m.start()]): continue
                    if i not in gesehen: gesehen.add(i); fund.append((i, band, anker, k))
                    break
    # Straßenregister (Hausnummern und Straßenverläufe der Karte; Simon, 23.12.2026: Punkt 3)
    SR = json.load(open(os.path.join(HIER, "Strassenregister.json"), encoding="utf-8"))
    c.executemany("insert into hausnummer values (?,?,?,?)", [tuple(h) for h in SR["hausnummern"]])
    c.executemany("insert into strassenverlauf values (?,?,?,?)", [(n, v.get("quelle"), k, json.dumps(t)) for n, v in SR["strassen"].items() for k, t in enumerate(v["verlauf"])])
    c.executemany("insert into beschriftung values (?,?,?)", [tuple(b) for b in SR["beschriftungen"]])
    sr_strassen = {n.lower() for n in SR["strassen"]}
    sr_nummer = {}
    for x_, y_, n_, s_ in SR["hausnummern"]:
        if s_: sr_nummer.setdefault((s_.lower(), n_), (x_, y_))
    # Adressen (Straße + Hausnummer) als Dinge; „wohnt“ in derselben Zeile wie genau eine Person → wohnt_in
    strassen = {n.lower(): i for i, (_, art, n, _) in dinge.items() if art in ("straße", "platz")}
    # Nur echte Straßen: bekannt als Straße oder Platz, im Straßenregister oder mit sicherer Endung (straße, gasse, weg, allee);
    # „Stellplatz 1“, „Fahrmotor 23“, „Behandlungsplatz 50“, „Laubengang 4“ sind keine Adressen (Simon, 23.12.2026)
    adr_strassen = {re.sub(r"\s+\d+\s?[a-z]?$", "", n).lower() for i, (_, art, n, _) in dinge.items() if art == "adresse"}
    def _echte_strasse(st, davor=""):
        k_ = st.lower(); ohne_ = re.sub(r"^(am|an der|auf der|im|in der|zum|zur|unter der) ", "", k_)
        return k_ in strassen or ohne_ in strassen or k_ in sr_strassen or k_ in adr_strassen or \
            bool(re.search(r"(straße|gasse|weg|allee)$", k_)) or bool(re.search(r"Adresse:?\**:?\s*$", davor))
    adr_rx = re.compile(r"\b((?:Am |An der |Auf der |Im |In der |Zum |Zur |Unter der )?[A-ZÄÖÜ][\wäöüß'-]*(?:straße|gasse|weg|ufer|platz|ring|kai|markt|steig|hof|allee|zeile|stieg|reihe|graben|gang|wall|tor)) (\d{1,3}[a-z]?(?:–\d{1,3})?)\b(?![,.–]\d)(?!\s*(?:km|m\b|m²|ha|%))")
    personen_namen = sorted(((a_, i) for a_, i in aliase if i.startswith("F2-P") and " " in a_ and len(a_) >= 7), key=lambda x: (-len(x[0]), x))
    wohnwort = re.compile(r"\b(wohnt|wohnen|wohnte|lebt|leben|Wohnort|zur Miete|Cottage|Dachwohnung|Wohnung)\b")
    eintrag = re.compile(r"^\s*[-|]?\s*\*\*([^*(]+?)(?: \(\d+\))?[,.*]")
    for nr_, band, anker, ebene, von, bis, text in abschn:
        if band.startswith("Vorbild"): continue
        for k, zeile in enumerate(text.split("\n"), von + 1):
            for m in adr_rx.finditer(zeile):
                st, hn = m[1].strip(), m[2]
                ohne_v = re.sub(r"^(Am|An der|Auf der|Im|In der|Zum|Zur|Unter der) ", "", st)
                if ohne_v != st and not any(st.lower() in q for q in (strassen, sr_strassen, adr_strassen)) and \
                        any(ohne_v.lower() in q for q in (strassen, sr_strassen, adr_strassen)):
                    st = ohne_v   # „An der Salzstraße 7 öffnet …“: Präposition im Satz, die Straße heißt Salzstraße
                if not _echte_strasse(st, zeile[:m.start()]): continue
                sid = strassen.get(st.lower()) or strassen.get(re.sub(r"^(Am|An der|Auf der|Im|In der|Zum|Zur|Unter der) ", "", st).lower())
                adr = f"{st} {hn}"
                i = K.hole("F2-A", adr.lower())
                if i not in dinge:
                    ding(i, "adresse", adr)
                    if sid: bez.append((i, "liegt_an", sid, "Adresse"))
                fund.append((i, band, anker, k))
                davor = zeile[max(0, m.start() - 90):m.start()]
                if wohnwort.search(davor):
                    wer = []
                    if band.startswith("Vollprofil_") and re.match(r"^\|\s*\*\*Wohnort\*\*", zeile):
                        eigner = _vp_person(band).lower()
                        wer = [j for a_, j in personen_namen if a_ == eigner][:1]
                    elif not band.startswith("Vollprofil_"):
                        e = eintrag.match(zeile)
                        if e: wer = [j for a_, j in personen_namen if a_ == e[1].strip().lower()][:1]
                        if not wer:
                            kl = zeile[:m.start()].lower()   # nur, wer vor der Adresse genannt ist
                            for a_, j in personen_namen:
                                if a_ in kl and j not in wer: wer.append(j)
                    if len(wer) == 1: bez.append((wer[0], "wohnt_in", i, f"{band}#{anker}"))
    # Wohnen ohne Hausnummer: Wohnort-Zeile der Vollprofile und „wohnt auf/im/in …“ mit einem Hof, Dorf oder Bauwerk
    import unicodedata
    falt = lambda x: unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()
    orte = sorted(((a_, i) for a_, i in aliase if dinge.get(i, (0, ""))[1] in ("hof", "dorf", "teilgebiet", "viertel", "bauwerk") and len(a_) >= 6),
                  key=lambda x: (-len(x[0]), x))
    pers_falt = {falt(a_): j for a_, j in personen_namen}
    hat_wohnung = {v for v, art, z, q in bez if art == "wohnt_in"}
    for nr_, band, anker, ebene, von, bis, text in abschn:
        for k, zeile in enumerate(text.split("\n"), von + 1):
            wer = None; rest = None
            if band.startswith("Vollprofil_") and re.match(r"^\|\s*\*\*Wohnort\*\*", zeile):
                wer = pers_falt.get(falt(_vp_person(band))); rest = zeile
            else:
                m = re.search(r"\bwohnt (?:auf|im|in|am) (.{0,60})", zeile)
                e = eintrag.match(zeile)
                if m and e: wer = pers_falt.get(falt(e[1].strip())); rest = m[1]
            if not wer or wer in hat_wohnung or not rest: continue
            kl = re.split(r"[.;]\s|\b(?:nahe|nah an|neben|bei|unweit|von der|vom|zwei|drei|gegenüber)\b", rest.lower())[0]
            treffer = [(kl.find(a_), -len(a_), i) for a_, i in orte if a_ in kl]
            ort = min(treffer)[2] if treffer else None   # der zuerst genannte Ort
            if ort: bez.append((wer, "wohnt_in", ort, f"{band}#{anker}")); hat_wohnung.add(wer)
    # Bauwerke mit Adresse: die Adresse ist das Bauwerk
    for i, k_, w in list(eig):
        if k_ == "adresse" and not i.startswith("F2-A"):
            j = K.hole("F2-A", w.lower())
            if j not in dinge: ding(j, "adresse", w)
            bez.append((i, "hat_adresse", j, "Stichwortnotiz"))
    # Wohnen nach dem Buch der Menschen: genaue Wohnung über einem benannten Betrieb → wohnt_in Betrieb (mit dessen Adresse);
    # wer keinen genauen Wohnort hat, wohnt im Viertel oder Ort seines Abschnitts (## Viertel / ## Dorf), ohne Adresse
    betr = sorted(((n.lower(), i) for i, (_, art, n, _) in dinge.items() if art == "betrieb"), key=lambda x: (-len(x[0]), x))
    adresse_von = {}
    for i, k_, w in eig:
        if k_ == "adresse" and dinge.get(i, (0, ""))[1] == "betrieb": adresse_von.setdefault(i, w)
    gebiete = {a_: i for a_, i in aliase if dinge.get(i, (0, ""))[1] in ("viertel", "dorf", "teilgebiet", "zone")}
    hat_viertel = set()
    eintr = re.compile(r"^\s*[-|]?\s*\*\*([^*(]+?) \(\d+\)")
    wohn_betrieb = re.compile(r"\b(?:wohnt|Wohnung|lebt)\b[^.;]{0,60}?\b(?:über|unter dem Dach|hinter|im Haus|oberhalb)\b[^.;]{0,40}")
    # Außengebiete: Himmelsrichtung als eigene Gebiete; die Lage eines Unterabschnitts aus dem Satz in den Bänden, der ihn „im Außengebiet …“ verortet
    aussen = {}
    for r in ("Nord", "Ost", "Süd", "West"):
        j = K.hole("F2-G", f"außengebiet {r.lower()}"); ding(j, "zone", f"Außengebiet {r}"); aussen[r] = j
        eig.append((j, "liegt_in", "[[Firbrook]]"))
        aliase.append((f"außengebiete {r.lower()}", j)); gebiete[f"außengebiet {r.lower()}"] = j
    alle_saetze = [x for d_ in sorted(glob.glob(os.path.join(B, "*.md"))) if not os.path.basename(d_).startswith("Vorbild")
                   for x in re.split(r"(?<=[.;])\s+|\n", _lies(d_)) if "Außengebiet" in x]
    def aussen_lage(kopf):
        worte = [w for w in re.findall(r"[A-ZÄÖÜ][\wäöüß-]{4,}", kopf) if w not in ("Tankstellen", "Gewerbegebiet")]
        for x in alle_saetze:
            m = re.search(r"Außengebiete? (Nord|Ost|Süd|West)", x)
            if m and worte and any(w in x for w in worte): return aussen[m[1]]
        return None
    hoefe = {n.lower(): i for i, (_, art, n, _) in dinge.items() if art == "hof" and not n.endswith("weg")}
    bdm_personen = set()
    for datei in sorted(glob.glob(os.path.join(B, "Buch_der_Menschen*.md"))):
        band = os.path.basename(datei)[:-3]; gebiet = None; im_aussen = False; unter = None
        for z in _lies(datei).split("\n"):
            h = re.match(r"^##\s+(.+?)\s*$", z)
            if h:
                gebiet = gebiete.get(h[1].strip().lower()); im_aussen = h[1].strip() == "Außengebiete"; unter = None
                # „Im Wald an der Passstraße West“ (die Hütte des Einsiedlers, Simon 22.12.2026: „die Hütte wird Wohnort“) → Außengebiet West
                hr = re.search(r"^Im Wald .*\b(Nord|Ost|Süd|West)$", h[1].strip())
                if not gebiet and hr: gebiet = aussen.get(hr[1])
                continue
            h3 = re.match(r"^###\s+(.+?)\s*$", z)
            if h3:
                if im_aussen: unter = h3[1].strip()
                continue
            e = eintr.match(z)
            if not e: continue
            wer = next((j for a_, j in personen_namen if a_ == e[1].strip().lower()), None)
            if not wer: continue
            bdm_personen.add(wer)
            m = wohn_betrieb.search(z)
            if m and wer not in hat_wohnung:
                kl = m[0].lower(); t = [i for n, i in betr if n in kl]
                if t:
                    bez.append((wer, "wohnt_in", t[0], f"{band}"))
                    if t[0] in adresse_von:
                        j = K.hole("F2-A", adresse_von[t[0]].lower())
                        if j not in dinge: ding(j, "adresse", adresse_von[t[0]])
                        bez.append((t[0], "hat_adresse", j, band))
                    hat_wohnung.add(wer)
            if wer in hat_viertel or wer in hat_wohnung: continue   # ausdrücklicher Wohnort im Text geht vor
            ziel = gebiet
            if not ziel:   # Abschnitt ohne Viertel (Stadtwerke, Einzelhöfe, Motorsport …): Ort aus dem Eintrag
                w = re.search(r"\b(?:wohnt|lebt|wohnen|leben)\b (?:in |im |auf |am |an der |auf dem |in der |bei \w+ \w+ in )?(.{0,50})", z[e.end():])
                kl = (w[1] if w else "").lower()
                w2 = re.search(r"\b(?:in|im|durch|auf)\s+(?:der|die|den|dem|das)?\s*([A-ZÄÖÜ][\wäöüß -]{2,40}?),\s+wo (?:sie|er) (?:wohnt|lebt)", z[e.end():])
                if w2: kl = w2[1].lower() + " " + kl   # „… durch die Unterstadt, wo sie wohnt“
                treffer = sorted((kl.find(a_), -len(a_), i) for a_, i in list(gebiete.items()) + [(a2, i2) for a2, i2 in aliase if dinge.get(i2, (0, ""))[1] == "hof" and len(a2) >= 6] if a_ in kl)
                ziel = treffer[0][2] if treffer else None
            if not ziel and im_aussen:
                kl = z.lower(); nn = e[1].strip().split()[-1].lower(); hof = None
                if unter == "Einzelhöfe":
                    verwandt = [x.lower() for x in re.findall(r"\b(?:Mutter|Vater|Tochter|Sohn|Frau|Mann|Großmutter|Großvater|Enkelin|Enkel|Schwester|Bruder) von \w+ ([A-ZÄÖÜ][\wäöüß'-]+)", z)]
                    hof = next((i for n, i in hoefe.items() if n.startswith(nn + "-") or any(n.startswith(v + "-") for v in verwandt)), None) \
                        or next((i for n, i in hoefe.items() if re.search(r"\b(führt|führen|auf) (?:den |dem )?" + re.escape(n), kl)), None)
                    if not hof and "christbaumhof" in kl: hof = next((i for n, i in hoefe.items() if n.startswith("lindberg")), None)
                alm = next((i for a2, i in aliase if dinge.get(i, (0, ""))[1] == "bauwerk" and "alm" in a2 and len(a2) >= 6 and a2.split(" (")[0] in kl), None)
                ziel = hof or alm or (aussen_lage(unter) if unter else None)
            if ziel:
                bez.append((wer, "wohnt_in" if dinge[ziel][1] in ("hof", "bauwerk") else "wohnt_in_viertel", ziel, band)); hat_viertel.add(wer)
    # Kurzprofile: Zeile „| **Wohnort** | Wohnung im Kanalviertel, Gartenfeld; allein |“ im Steckbrief der Person, wenn sie noch keinen hat
    hat_w = {v for v, art, z, q in bez if art in ("wohnt_in", "wohnt_in_viertel")}
    orte_kp = sorted(((n.lower(), i) for i, (_, art, n, _) in dinge.items() if art in ("teilgebiet", "viertel", "dorf", "hof")),
                     key=lambda x: (dinge[x[1]][1] != "teilgebiet", dinge[x[1]][1] != "hof", -len(x[0])))
    for datei in sorted(glob.glob(os.path.join(B, "Kurzprofile*.md"))):
        band = os.path.basename(datei)[:-3]; wer = None
        for z in _lies(datei).split("\n"):
            h = re.match(r"^#{2,3}\s+(.+?)\s*$", z)
            if h:
                ids = [j for a_, j in aliase if a_ == re.sub(r"\s*\(.*\)$", "", h[1]).strip().lower() and j.startswith("F2-P")]
                wer = ids[0] if len(set(ids)) == 1 else (wer if h[0].startswith("###") and not ids else None)
                continue
            m = re.match(r"^\|\s*\*\*Wohnort\*\*\s*\|\s*(.+?)\s*\|", z)
            if not (m and wer) or wer in hat_w: continue
            kl = m[1].lower()
            ziel = next((i for n, i in orte_kp if re.search(r"(?<![\wäöüß])" + re.escape(n) + r"(?![\wäöüß])", kl)), None)
            if ziel:
                bez.append((wer, "wohnt_in" if dinge[ziel][1] == "hof" else "wohnt_in_viertel", ziel, band)); hat_w.add(wer)
    # Kurzprofile, Steckbrief (Simon, 25.12.2026): Adresse im Wohnort („Villa Kurstraße 5“, „**Lavendelweg 9**“) → wohnt_in;
    # Zuordnung („Senaras Vater“, „Sohn von Séarlas O'Halloran“, „Ehefrau von …“) → Familie; Beziehungsstatus „mit X zusammen“ → Partner
    adressen = sorted(((n.lower(), i) for i, (_, art, n, _) in dinge.items() if art == "adresse"), key=lambda x: (-len(x[0]), x))
    hat_adr = {v for v, art, z, q in bez if art == "wohnt_in"}
    schon_f = {(v, art, z) for v, art, z, q in bez}
    REL = {"vater": "eltern", "mutter": "eltern", "großvater": "großeltern", "großmutter": "großeltern", "sohn": "kind", "tochter": "kind",
           "ehemann": "ehe", "ehefrau": "ehe", "enkel": "enkel", "enkelin": "enkel"}
    def neu_bez(a, art, b, q):
        if a and b and a != b and (a, art, b) not in schon_f and (b, art, a) not in schon_f or art in ("elternteil_von", "grosselternteil_von") and a and b and (a, art, b) not in schon_f:
            bez.append((a, art, b, q)); schon_f.add((a, art, b))
    for datei in sorted(glob.glob(os.path.join(B, "Kurzprofile*.md"))):
        band = os.path.basename(datei)[:-3]; text = _lies(datei)
        im_band = {}
        haupt = re.match(r"Kurzprofile_Umfeld_(.+)$", band)
        for h in re.findall(r"^##\s+(.+?)\s*$", text, re.M):
            ids = {j for a_, j in aliase if a_ == h.strip().lower() and j.startswith("F2-P")}
            if len(ids) == 1: im_band[h.split()[0].lower()] = next(iter(ids))
        if haupt:
            hn = falt(haupt[1].replace("_", " ").split()[0])
            for a_, j in aliase:
                if j.startswith("F2-P") and " " in a_ and falt(a_.split()[0]) == hn: im_band.setdefault(a_.split()[0], j)
        def wen(t):
            t = t.strip()
            ids = {j for a_, j in aliase if a_ == t.lower() and j.startswith("F2-P")}
            if len(ids) == 1: return next(iter(ids))
            return im_band.get(t.split()[0].lower()) if t else None
        wer = None
        for z in text.split("\n"):
            h = re.match(r"^##\s+(.+?)\s*$", z)
            if h: wer = im_band.get(h[1].split()[0].lower()) if wen(h[1]) else None; continue
            if not wer: continue
            m = re.match(r"^\|\s*\*\*(Wohnort|Zuordnung|Beziehungsstatus)\*\*\s*\|\s*(.+?)\s*\|", z)
            if not m: continue
            feld, wert = m[1], re.sub(r"\*\*", "", m[2])
            if feld == "Wohnort" and wer not in hat_adr:
                kl = wert.lower()
                ziel = next((i for n, i in adressen if re.search(r"(?<![\wäöüß])" + re.escape(n) + r"(?![\d\w])", kl)), None)
                if ziel: bez.append((wer, "wohnt_in", ziel, band)); hat_adr.add(wer)
            elif feld == "Zuordnung":
                for teil in re.split(r";\s*", wert):
                    a = re.match(r"^([A-ZÀ-ÖØ-Þ][\wäöüßáéíóú']+)s (Vater|Mutter|Großvater|Großmutter|Sohn|Tochter|Enkel|Enkelin)$", teil.strip())
                    b = re.match(r"^(Vater|Mutter|Großvater|Großmutter|Sohn|Tochter|Ehemann|Ehefrau|Enkel|Enkelin) von (.+)$", teil.strip())
                    if a: rel, x = a[2].lower(), wen(a[1])
                    elif b: rel, x = b[1].lower(), wen(b[2])
                    else: continue
                    r_ = REL[rel]
                    if r_ == "eltern": neu_bez(wer, "elternteil_von", x, band)
                    elif r_ == "kind": neu_bez(x, "elternteil_von", wer, band)
                    elif r_ == "großeltern": neu_bez(wer, "grosselternteil_von", x, band)
                    elif r_ == "enkel": neu_bez(x, "grosselternteil_von", wer, band)
                    elif r_ == "ehe": neu_bez(wer, "ehe_mit", x, band)
            elif feld == "Beziehungsstatus":
                p_ = re.search(r"\bmit (.+?) zusammen\b", wert)
                if p_: neu_bez(wer, "partner_von", wen(p_[1]), band)
    # Wer nicht im Buch der Menschen steht: Viertel der Stichwortnotiz als Wohnviertel (ohne Adresse)
    for v, art, z, q in list(bez):
        if art == "viertel_notiz" and v.startswith("F2-P") and v not in hat_w and v not in bdm_personen:
            bez.append((v, "wohnt_in_viertel", z, "Stichwortnotiz")); hat_w.add(v)
    # Personenzeilen aller Bände: „wohnt bei den Eltern in Kirchacker“, „lebt mit ihrer Partnerin im Viertel“ (Viertelband:
    # dessen Viertel) → wohnt_in_viertel, für wen noch kein Wohnort feststeht (Simon, 25.12.2026)
    try:
        _pj = json.load(open(os.path.join(HIER, "personen.json"), encoding="utf-8"))
    except Exception:
        _pj = []
    gebiete_w = sorted(((n.lower(), i) for i, (_, art, n, _) in dinge.items() if art in ("viertel", "teilgebiet", "dorf")),
                       key=lambda x: (-len(x[0]), x))
    viertel_von_band = {}
    for i, (_, art, n, _) in dinge.items():
        if art in ("viertel", "dorf"): viertel_von_band["viertelband_" + falt(n).replace(" ", "_")] = i; viertel_von_band["ortsband_" + falt(n).replace(" ", "_")] = i
    p_id = {n.lower(): i for i, (_, art, n, _) in dinge.items() if art == "person" and n}
    for p in _pj:
        wer = p_id.get(p.get("name", "").lower())
        if not wer or wer in hat_w: continue
        t = (p.get("rolle", "") + " · " + p.get("text", ""))
        w = re.search(r"\b(?:wohnt|lebt|wohnen|leben)\b([^.;·]{0,60})", t)
        if not w: continue
        kl = w[1].lower(); ziel = None
        for n, i in gebiete_w:
            if re.search(r"\b(?:in|im|in der|am)\s+" + re.escape(n) + r"(?![\wäöüß])", kl): ziel = i; break
        if not ziel and re.search(r"\bim viertel\b|\bim ort\b|\bim dorf\b", kl):
            ziel = viertel_von_band.get(falt(p.get("band", "")).lower())
        if ziel: bez.append((wer, "wohnt_in_viertel", ziel, p.get("band", ""))); hat_w.add(wer)
    # Zeitleiste des Geschichtsbuchs und Räume der Haus- und Wohnungsbücher
    zeitleiste_lesen(ding, aliase, eig, bez, dinge, K)
    raeume_lesen(ding, aliase, eig, bez, dinge, K)
    gf_raeume_lesen(ding, aliase, eig, bez, dinge, K)
    plan_raeume_lesen(ding, eig, bez, dinge, K)
    namen_nachtragen(ding, aliase, eig, bez, dinge, K)
    praxen_verknuepfen(dinge, bez)
    # Sport: alle Spiele der Saison, Spielverläufe der Vereine aus dem Tal mit Torschützen, Kader als Mitgliedschaft
    sp = sport_lesen(aliase, bez)
    c.executemany("insert into spiel values (?,?,?,?,?,?,?,?,?)", sp["spiel"])
    c.executemany("insert into tor values (?,?,?,?,?,?,?)", sp["tor"])
    # Termine als Daten (1. September 2026 bis 31. Dezember 2027), zwischengespeichert, solange die Kalender gleich bleiben
    c.executemany("insert into termin_tag values (?,?,?,?)", termin_tage(K))
    # Motorsport: Starterfelder, Teams (F2-TM) mit Teamchefs und Fahrern, Sitzungen des Rennkalenders, Ergebnisse bis zur Zeit
    # der Geschichte, Meister und Platzierte der Vorsaison
    ms = motorsport_lesen(ding, aliase, eig, bez, dinge, K)
    for t, rows in ms.items(): c.executemany(f"insert into {t} values ({','.join('?' * len(rows[0]))})", rows) if rows else None
    # Ausnahmenregister: jede Zeile mit Ankern (Namen von Dingen, Kennungen, Funkrufnamen, Schlüsselwörter), damit Befunde als gedeckt gelten
    au, an = ausnahmen_lesen(aliase, dinge)
    c.executemany("insert into ausnahme values (?,?,?,?,?,?,?)", au)
    c.executemany("insert into ausnahme_anker values (?,?,?)", an)
    # Zahlenregister: jede Zahl mit Gegenstand, Einheit, Fundstelle (Band aufgelöst) und Kernwörtern; Zeilen mit „A / B / C“ geteilt
    c.executemany("insert into kennzahl values (?,?,?,?,?,?,?,?,?,?)", kennzahlen_lesen())
    # Bauform aus dem Gebäudeführer: Baujahre, Baustil, Material, Dach, Geschosse je Bauwerk, Stil einzelner Häuser (Adressen)
    bauform_lesen(aliase, eig, dinge)
    # Alltag und Stimme der sieben (Vollprofile XI, XIII, XIV, XV): Absätze, Eigenheiten, Stimme; daraus nie (Essen), tut_nicht,
    # marker (Mundart laut Referenzsatz), sprache
    c.executemany("insert into profil values (?,?,?,?)", profil_lesen(aliase, eig))
    # Wetter: jeder Tag der Wetterchronik, dazu die Festlegungen aus der Geschichte
    wt, wf = wetter_lesen()
    c.executemany("insert into wetter values (?,?,?,?,?,?,?,?,?,?,?)", wt)
    c.executemany("insert into wetter_fest values (?,?,?,?,?)", wf)
    # Lage auf dem Stadtplan (1 Einheit = 1 m, Nullpunkt oben links, Norden oben); nach den Adressen
    lz = karte_lesen(aliase, dinge)
    # Koordinaten aus dem Ortsnamenregister („| **Adlerfels-Unterstand** | … | x 3.931 · y 12.420 | … |“) für Dinge ohne Punkt auf dem Plan
    hat_p = {r[0] for r in lz}; al = {}
    for a_, j in aliase: al.setdefault(a_, j)
    for z in _lies(os.path.join(B, "Ortsnamenregister.md")).split("\n"):
        m = re.match(r"^\|\s*\*\*(.+?)\*\*\s*\|.*?\bx ([\d.]+) · y ([\d.]+)", z)
        if not m: continue
        j = al.get(m[1].strip().lower())
        if j and j not in hat_p:
            lz.append((j, float(m[2].replace(".", "")), float(m[3].replace(".", "")), "Ortsnamenregister")); hat_p.add(j)
    # Themenkarten: Flächen der Gesteins-, Lawinen- und Schutzgebietskarte (themenkarten.py; Simon, 23.12.2026: Punkt 4)
    sys.path.insert(0, HIER); import themenkarten as _TK
    c.executemany("insert into zone values (?,?,?,?,?,?,?,?,?)",
                  [(k, kl, f, r, json.dumps(p), min(a for a, b in p), min(b for a, b in p), max(a for a, b in p), max(b for a, b in p)) for k, kl, f, r, p in _TK.lesen()])
    # Räume der Grundrisspläne (planraeume.py, läuft in alle_notizen.sh; Simon, 23.12.2026: Punkt 4, Teil 2)
    _pr = os.path.join(HIER, "planraeume.json")
    if os.path.exists(_pr):
        c.executemany("insert into dokument values (?,?,?,?,?)", dokumente_lesen())
        c.executemany("insert into planraum values (?,?,?,?,?,?,?,?)", [(r["haus"], r["band"], r["plan"], r["gebaeude"], r["geschoss"], r["raum"], r["flaeche"], r["wohnflaeche"])
                                                                         for r in json.load(open(_pr, encoding="utf-8"))["raeume"]])
        c.executemany("insert into planmass values (?,?,?,?,?,?,?)", [(m["ort"], m["band"], m["plan"], m["name"], m["a"], m["b"], m["text"])
                                                                      for m in json.load(open(_pr, encoding="utf-8")).get("masse", [])])
    # Adressen ohne Punkt: Lage der Hausnummer an dieser Straße laut Straßenregister
    for i, (_, art, n, _) in dinge.items():
        if art != "adresse" or i in hat_p: continue
        m = re.match(r"^(.*?)\s+(\d+\s?[a-z]?)$", n)
        g = _sr_nummer(SR["strassen"], SR["hausnummern"], m[1], m[2].replace(" ", "")) if m else None
        if g: lz.append((i, g[0], g[1], "Straßenregister")); hat_p.add(i)
    # Betriebe und Bauwerke ohne Punkt, aber mit Adresse: Lage der Hausnummer laut Straßenregister (25.12.2026)
    adr_von = {}
    for i, k_, w in eig:
        if k_ == "adresse" and i not in hat_p and dinge.get(i, (0, ""))[1] in ("betrieb", "bauwerk"): adr_von.setdefault(i, w)
    for i, w in sorted(adr_von.items()):
        m = re.match(r"^(.*?)\s+(\d+\s?[a-z]?)$", w.strip())
        g = _sr_nummer(SR["strassen"], SR["hausnummern"], m[1], m[2].replace(" ", "")) if m else None
        if g: lz.append((i, g[0], g[1], "Straßenregister über die Adresse")); hat_p.add(i)
    c.executemany("insert into lage values (?,?,?,?)", lz)
    # Erzählstand: Stränge der Kapitel (Ort, Beginn, Ende), wer wann wo war (Chronik, sonst Ereigniszeile), Chronik → Strang
    st, au_, zu = erzaehlstand_lesen(aliase, dinge, lz, K)
    c.executemany("insert into strang values (?,?,?,?,?,?,?,?,?,?)", st)
    c.executemany("insert into aufenthalt values (?,?,?,?,?,?,?,?)", au_)
    c.executemany("insert into chronikzuordnung values (?,?,?,?)", zu)
    # Nahverkehr: Haltestellen mit Lage und Linien, Linien mit Weg, Länge, Fahrzeit, Takt; Linienwege; Takte und Betriebszeiten
    # Öffnungszeiten: Sätze mit „geöffnet/offen/Öffnungszeiten“ und Uhrzeiten, dem Ding im Satz, der Überschrift oder dem
    # Betrieb der Person (Vollprofil) zugeordnet; Regeln als JSON [(Wochentage, von, bis, Zeitraum)]
    c.executemany("insert into oeffnung values (?,?,?,?,?,?)", oeffnung_lesen(aliase, dinge, eig, bez) + sprechstunden_lesen(dinge, eig))
    for t, rows in zip(("halt", "linie", "linienhalt", "takt"), nahverkehr_lesen()):
        if rows: c.executemany(f"insert into {t} values ({','.join('?' * len(rows[0]))})", rows)
    # Geburtsnamen (Simon, 25.12.2026: „Zählen wir Geburtsnamen mit“): „Vorname Nachname, geb. X“ und
    # „**Vorname Nachname (Alter), …** — geborene X“ → Eigenschaft geburtsname; das Namensregister zählt sie als Nachnamen
    _pers = {n_.lower(): i for i, (_, art, n_, _) in dinge.items() if art == "person" and n_}
    _gb = set()
    for datei in sorted(glob.glob(os.path.join(B, "*.md"))) + sorted(glob.glob(os.path.join(ERZ, "*.md"))):
        if os.path.basename(datei).startswith(("Vorbild", "Namensregister")): continue
        t_ = open(datei, encoding="utf-8").read()
        for m in re.finditer(r"([A-ZÀ-ÖØ-Þ][\w'’-]+(?: [A-ZÀ-ÖØ-Þ][\w'’-]+)+)(?: \(\d+\))?,? geb\. ([A-ZÀ-ÖØ-Þ][\w'’-]+)"
                             r"|\*\*([A-ZÀ-ÖØ-Þ][\w'’-]+(?: [A-ZÀ-ÖØ-Þ][\w'’-]+)+) \(\d+\)[^*\n]*\*\* — geborene ([A-ZÀ-ÖØ-Þ][\w'’-]+)", t_):
            n_, g_ = (m[1], m[2]) if m[1] else (m[3], m[4])
            i = _pers.get(n_.lower())
            if i and (i, g_) not in _gb: _gb.add((i, g_)); eig.append((i, "geburtsname", g_))
    verorten(dinge, aliase, eig, bez, ms.get("startplatz", []))
    c.executemany("insert into ding values (?,?,?,?)", dinge.values())
    c.executemany("insert into alias values (?,?)", sorted(set(aliase)))
    c.executemany("insert into eigenschaft values (?,?,?)", eig)
    c.executemany("insert into beziehung values (?,?,?,?)", sorted(set(bez)))
    c.executemany("insert into fundstelle values (?,?,?,?)", fund)
    c.executescript("""create index i_alias on alias(name); create index i_eig on eigenschaft(id);
                       create index i_bez_von on beziehung(von); create index i_bez_zu on beziehung(zu);
                       create index i_fund on fundstelle(id); create index i_ab on abschnitt(band, anker);""")
    # Namen: Vorrat (namen_vorrat.json) und Vergabe je Person (namen.py; Simon, 23.12.2026: „Datenbank führt alles“)
    try:
        sys.path.insert(0, HIER); import namen as _N
        _N._VG_CACHE.clear(); _N.DOPPELT.clear()
        nt = []
        for e in _N.eintraege():
            na = next((x.get("nachtrag") for b in _N.vorrat()["bloecke"][e["block"]:e["block"] + 1] for x in b["namen"][e["pos"]:e["pos"] + 1]), None) or {}
            nt.append((e["name"], e["rolle"], _N.klasse(e["rolle"]), e["herkunft"], e["jahrgang"], e["epoche"], int(e["regional"]),
                       na.get("lebend", 0), na.get("historisch", 0)))
        c.executemany("insert into name values (?,?,?,?,?,?,?,?,?)", nt)
        vg, _ = _N.vergaben(c)
        c.executemany("insert into vergabe values (?,?,?,?)", [(pid, t, kl, int(le)) for pid, n_, teil, t, kl, le in vg])
        c.execute("create index i_vergabe on vergabe(name, klasse)"); c.execute("create index i_name on name(name)")
    except Exception as e:
        print(f"Namen nicht eingelesen: {e}")
    # Karte und Datenbank (Punkt 6, 25.12.2026): Punkte für Betriebe, Organisationen und Vereine aus Adresse, Ort oder Text
    try:
        sys.path.insert(0, HIER); import karte_db as _KD
        _KD.ableiten(c)
    except Exception as e:
        print(f"Kartenpunkte nicht abgeleitet: {e}")
    c.execute("insert into meta values ('gebaut', ?)", (dt.datetime.now().isoformat(timespec="seconds"),))
    c.commit(); c.close(); os.replace(tmp, DB); K.sichern()
    if not still:
        print(f"welt.db gebaut in {(dt.datetime.now() - t0).seconds} s: {len(dinge)} Dinge, {len(set(aliase))} Namen, "
              f"{len(eig)} Eigenschaften, {len(set(bez))} Beziehungen, {len(abschn)} Abschnitte, {len(fund)} Fundstellen; "
              f"neue Kennungen {K.neu} → {DB}")


TYPWORT = re.compile(r"(?i)\b(Bäckerei|Backstube|Metzgerei|Konditorei|Confiserie|Café|Kaffeehaus|Rösterei|Gasthaus|Gasthof|Wirtshaus|Wirtsstube|Hotel|Pension|"
                     r"Herberge|Bar|Kneipe|Pub|Weinstube|Brauerei|Brauhaus|Brennerei|Destille|Buchhandlung|Boutique|Laden|\w+laden|General Store|Molkerei|Kiosk|Apotheke|Drogerie|"
                     r"Manufaktur|Werkstatt|Schreinerei|Tischlerei|Schmiede|Glasbläserei|Töpferei|Goldschmiede|Uhrmacher\w*|Schneiderei|"
                     r"Schuhmacherei|Kerzenzieherei|Schnitzerei|Imbiss|Restaurant|Bistro|Stube|Käserei|Salon|Friseur\w*|Optiker|Sparkasse|"
                     r"Markt|Supermarkt|Fischhandel|Räucherei|Gärtnerei|Blumen\w*|Werft|Bootsbau\w*|Sägewerk|Mühle|Garage|Tankstelle|Hofladen|"
                     r"Praxis|Studio|Atelier|Galerie|Kino|Theater|Club|Lager \d+|Autohaus|Bankett|Catering|Kita|Kindergarten|Zimmerei|Schornsteinfeger|Bauunternehmen|Getränkehandel|Baustoffe|Haustechnik|Druckerei|Bestattungshaus)\b|^(Zum|Zur|Zu den|Am|Im|Alte|Altes|Café) ")
BETRIEB_BAENDE = re.compile(r"^(Viertelband_|Ortsband_|Themenband_Wirtschaft|Themenband_Kultur|Themenband_Land|Themenband_Kitas|Buch_der_Menschen)")
FUEHRT = re.compile(r"(?i)\b(Inhaber\w*|Wirt\b|Wirtin|Wirte|führt\w*|übernomm\w*|übernahm|kaufte|gekauft|Chef\w*|Besitzer\w*|gehört|Leiter\w*|leitet|\w*[Mm]eister\w*)\b")   # auch „Käsermeisterin“, „Bäckermeister“
RUHE = re.compile(r"(?i)\bRuhetag(?:e)? (?:ist )?(montags|dienstags|mittwochs|donnerstags|freitags|samstags|sonntags|Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag)|\b(montags|dienstags|mittwochs|donnerstags|freitags|samstags|sonntags)(?:nachmittags?)? (?:zu|geschlossen)\b")


def betriebe_lesen(ding, aliase, eig, bez, dinge, K):
    personen = {a: i for a, i in aliase if i.startswith("F2-P") and " " in a}
    strassen = {n.lower(): i for i, (_, art, n, _) in dinge.items() if art in ("straße", "platz")}
    vorhanden = {a: i for a, i in aliase if not i.startswith(("F2-P", "F2-T", "F2-A"))}
    adr_rx = re.compile(r"\b([A-ZÄÖÜ][\wäöüß'-]*(?:straße|gasse|weg|ufer|platz|ring|kai|markt|steig|allee|zeile|stieg|reihe|graben|gang|wall)) (\d{1,3}[a-z]?)\b(?![,.]\d)(?!\s*(?:km|m\b|m²|ha|%))")
    gefunden = {}
    for datei in sorted(glob.glob(os.path.join(B, "*.md"))):
        band = os.path.basename(datei)[:-3]
        if not BETRIEB_BAENDE.match(band): continue
        strasse = None; kopf = None
        for z in _lies(datei).split("\n"):
            h = re.match(r"^#{2,4}\s+(.+?)\s*$", z)
            if h: strasse = strassen.get(re.sub(r"^\d+[.\d]* · ", "", h[1]).strip().lower()); continue
            if z.startswith("|"):
                if not z.startswith(("| **", "|---", "| ---")): kopf = z.split("|")[1].strip()   # Tabellenkopf
            else: kopf = None
            m = re.match(r"^\s*-\s+\*\*([^*]{3,60})\*\*(.*)$", z)
            if not m and kopf in ("Betrieb", "Kita"): m = re.match(r"^\|\s*\*\*([^*]{3,60})\*\*(.*)$", z)   # Zeile einer Betriebs- oder Kita-Tabelle (25.12.2026); Häuser mit „…, 8 Zimmer“ sind Beherbergungsbetriebe auch ohne Gattungswort (Lotsenstube, Brückenhaus)
            if not m: continue
            name = re.sub(r"\s+", " ", m[1]).strip(" ,.:;")
            if name.lower() in personen or not (TYPWORT.search(name) or re.search(r"\b\d+\s+Zimmer\b", m[2][:60])) or re.match(r"(?i)^(Läden|Filialen|Wochenmarkt|Markt)$", name): continue
            if re.fullmatch(r"[A-ZÄÖÜ][\wäöüß-]+", name) and TYPWORT.fullmatch(name): continue   # nur die Gattung („Apotheke“, „Wirtshaus“)
            ort_ = re.sub(r"^(Am|Im|Zum|Zur|An der|In der) ", "", name).lower()
            if re.match(r"^(Am|Im|An der|In der) ", name): continue   # Lage- oder Zeitangaben („Am Nachmittag“, „Im Pflegeheim“)
            if not [w for w in re.findall(r"\b[A-ZÄÖÜ][\wäöüß'-]+", name) if not TYPWORT.fullmatch(w) and w not in ("Zum", "Zur", "Café")]: continue
            i = vorhanden.get(name.lower()) or K.hole("F2-BT", name.lower())
            if i not in dinge: ding(i, "betrieb", name, band)
            else: aliase.append((name.lower(), i))
            gefunden[name.lower()] = i
            eig.append((i, "quelle", band))
            rest = m[2]
            if strasse: bez.append((i, "liegt_an", strasse, band))
            for am in adr_rx.finditer(rest[:120]):
                eig.append((i, "adresse", f"{am[1]} {am[2]}"))
            for r in RUHE.finditer(rest):
                eig.append((i, "ruhetag", (r[1] or r[2]).lower().rstrip("s").replace("tag", "tag") + ("" if (r[1] or r[2]).endswith("s") else "")))
            for pn in re.findall(r"\*\*([^*]{5,50})\*\*", rest):
                pi = personen.get(re.sub(r"^(Dr\.|Prof\.)\s+", "", pn.strip()).lower()) or personen.get(pn.strip().lower())
                if not pi: continue
                vor = rest[:rest.find("**" + pn)][-60:]
                angestellt = re.search(r"(?i)angestellt|mitarbeit|kellner|aushilf|lehrling|azubi|auszubild|verkäufer|bedienung|gesell", vor[-30:])
                bez.append((pi, "arbeitet_bei" if angestellt else "fuehrt" if FUEHRT.search(vor) or rest.find("**" + pn) < 25 else "arbeitet_bei", i, band))
    # Personeneinträge „**Name (Alter), Rolle**“: Rolle nennt einen Betrieb → arbeitet_bei / fuehrt
    namen = sorted(gefunden.items(), key=lambda x: (-len(x[0]), x)); fest_angestellt = set()
    eintrag = re.compile(r"^\s*[-|]?\s*\*\*([^*(]+?) \(\d+\),\s*([^*]+)\*\*")
    for datei in sorted(glob.glob(os.path.join(B, "*.md"))):
        band = os.path.basename(datei)[:-3]
        for z in _lies(datei).split("\n"):
            e = eintrag.match(z)
            if not e: continue
            pi = personen.get(e[1].strip().lower())
            if not pi: continue
            rolle = e[2].strip().lower()
            for n, i in namen:
                if n in rolle:
                    danach = z[e.end():e.end() + 90]
                    angestellt = re.search(r"(?i)angestellt|kellner|aushilf|lehrling|auszubild|bedienung|servicekraft|assistent|gesell|mechaniker|erzieher|barkeeper|stellvertret|hausmeister|köchin", rolle + " " + danach)   # Stellvertretung und Hausmeister führen nicht (25.12.2026)
                    if angestellt: fest_angestellt.add((pi, i))
                    bez.append((pi, "fuehrt" if not angestellt and (FUEHRT.search(rolle) or FUEHRT.search(danach)) else "arbeitet_bei", i, band)); break
    # Kurzprofile: „| **Beruf** | … bei <Betrieb> …“ im Steckbrief (Simon, 25.12.2026); führt nur, wer Inhaber oder Geschäftsführer ist;
    # wer im Ruhestand ist, arbeitet nicht mehr dort
    for datei in sorted(glob.glob(os.path.join(B, "Kurzprofile*.md"))):
        band = os.path.basename(datei)[:-3]; wer = None
        for z in _lies(datei).split("\n"):
            h = re.match(r"^##\s+(.+?)\s*$", z)
            if h: wer = personen.get(h[1].strip().lower()); continue
            m = re.match(r"^\|\s*\*\*Beruf\*\*\s*\|\s*(.+?)\s*\|", z)
            if not (m and wer) or re.search(r"(?i)ruhestand", m[1]): continue
            t = m[1].lower()
            for n, i in namen:
                if n in t:
                    if re.match(r"(?i)(inhaber\w*|geschäftsführer\w*)\b", m[1]): bez.append((wer, "fuehrt", i, band))
                    else: bez.append((wer, "arbeitet_bei", i, band)); fest_angestellt.add((wer, i))
                    break
    # Bereinigen: Nachname im Betriebsnamen → führt; wer einen Betrieb führt, arbeitet dort nicht zusätzlich
    pname = {i: n for n, i in personen.items()}
    bname = {i: n for n, i in gefunden.items()}
    neu = []; schon = set()
    for v, art, zu, q in bez:
        if art == "arbeitet_bei" and v in pname and zu in bname and pname[v].split()[-1] in bname[zu].split() and (v, zu) not in fest_angestellt:
            art = "fuehrt"
        if (v, art, zu) in schon: continue   # doppelt
        schon.add((v, art, zu)); neu.append((v, art, zu, q))
    fuehrt = {(v, zu) for v, art, zu, q in neu if art == "fuehrt"}
    bez[:] = [x for x in neu if not (x[1] == "arbeitet_bei" and (x[0], x[2]) in fuehrt)]
    # Vereine: Übersichtstabelle des Buchs der kleinen Vereine
    datei = os.path.join(B, "Buch_der_kleinen_Vereine.md")
    text = _lies(datei); band = "Buch_der_kleinen_Vereine"
    vereine = {}
    for z in text.split("\n"):
        c = _zellen(z) if z.startswith("|") else []
        if len(c) >= 4 and re.fullmatch(r"\d+", c[0].strip()):
            name = re.sub(r"\*\*|\[\[|\]\]", "", c[1]).split("|")[-1].strip()
            i = vorhanden.get(name.lower()) or K.hole("F2-V", name.lower())
            if i not in dinge: ding(i, "verein", name, band)
            vereine[name] = i
            kurz = re.sub(r"\s+(Firbrook|Candlewick|Glenhaven|Neelville)$", "", name)   # „Grubenverein Candlewick“ heißt im Text auch „Grubenverein“
            if kurz != name and len(kurz.split()) == 1 and kurz.lower() not in {a_ for a_, _ in aliase}: aliase.append((kurz.lower(), i))
            eig.extend(((i, "bereich", c[2].strip()), (i, "ort", c[3].strip()), (i, "quelle", band)))
    # Mitglieder: fett genannte Personen im Abschnitt des Vereins
    akt = None
    for z in text.split("\n"):
        h = re.match(r"^#{3,4}\s+(.+?)\s*$", z)   # auch Abteilungen („#### Firbrook Pipe Band“ unter der Gälischen Gesellschaft)
        if h: akt = vereine.get(h[1].strip()); continue
        if re.match(r"^##\s", z): akt = None; continue
        if not akt: continue
        for pn in re.findall(r"\*\*([^*(]{5,50}?)(?: \(\d+\))?\*\*", z):
            pi = personen.get(pn.strip().lower())
            if pi: bez.append((pi, "mitglied_von", akt, band))


VERWANDT = {"vater": "eltern", "mutter": "eltern", "sohn": "kind", "tochter": "kind", "großvater": "großeltern", "großmutter": "großeltern",
            "enkel": "enkel", "enkelin": "enkel", "bruder": "geschwister", "schwester": "geschwister", "frau": "ehe", "mann": "ehe",
            "ehefrau": "ehe", "ehemann": "ehe", "witwe": "ehe", "witwer": "ehe", "onkel": "verwandt", "tante": "verwandt",
            "neffe": "verwandt", "nichte": "verwandt", "cousin": "verwandt", "cousine": "verwandt", "schwager": "verwandt",
            "schwägerin": "verwandt", "schwiegertochter": "verwandt", "schwiegersohn": "verwandt", "schwiegervater": "verwandt",
            "schwiegermutter": "verwandt", "partner": "partner", "partnerin": "partner", "lebensgefährte": "partner", "lebensgefährtin": "partner"}
REL_RX = "|".join(sorted(VERWANDT, key=len, reverse=True))


def familie_lesen(aliase, bez, dinge):
    import unicodedata
    falt = lambda x: unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()
    personen = {}
    for a_, i in aliase:
        if i.startswith("F2-P") and " " in a_: personen.setdefault(a_, i)
    pf = {falt(a_): i for a_, i in personen.items()}
    vor = {}
    for a_, i in personen.items(): vor.setdefault(a_.split()[0], set()).add(i)
    nach_id = {}
    for a_, i in personen.items(): nach_id.setdefault(i, a_)

    def person(name, kontext=()):
        n = re.sub(r"\*\*|\[\[|\]\]|\(\d+\)|, geb\..*$|^(Dr\.|Prof\.)\s+", "", name).split("|")[-1].strip(" .,;:").lower()
        if not n: return None
        if n in personen: return personen[n]
        if falt(n) in pf: return pf[falt(n)]
        w = n.split()
        if len(w) == 1:
            for nn in kontext:
                if f"{w[0]} {nn}" in personen: return personen[f"{w[0]} {nn}"]
            if len(vor.get(w[0], ())) == 1: return next(iter(vor[w[0]]))
        return None

    def nachname(i):
        n = nach_id.get(i, ""); return n.split()[-1] if n else ""

    def gruppe(text, kontext):
        """„Simon und Esme Bartel“ → [IDs]; der letzte Nachname gilt für alle."""
        teile = [t.strip() for t in re.split(r",| und | & ", text) if t.strip()]
        nn = teile[-1].split()[-1].lower() if teile and len(teile[-1].split()) > 1 else None
        out = []
        for t in teile:
            i = person(t, ([nn] if nn else []) + list(kontext))
            if i: out.append(i)
        return out

    def merke(rel, a, b, quelle):
        """a ist <rel> von b."""
        if not a or not b or a == b: return
        art = VERWANDT.get(rel.lower())
        if art == "eltern": bez.append((a, "elternteil_von", b, quelle))
        elif art == "kind": bez.append((b, "elternteil_von", a, quelle))
        elif art == "großeltern": bez.append((a, "grosselternteil_von", b, quelle))
        elif art == "enkel": bez.append((b, "grosselternteil_von", a, quelle))
        elif art in ("geschwister", "ehe", "partner", "verwandt"):
            k = {"geschwister": "geschwister_von", "ehe": "ehe_mit", "partner": "partner_von", "verwandt": "verwandt_mit"}[art]
            bez.append((a, k, b, quelle)); bez.append((b, k, a, quelle))

    zuordnung = re.compile(r"\b(" + REL_RX + r") (?:von|des|der) ((?:[A-ZÀ-ÖØ-Þ][\wäöüßéèçë'-]+)(?:(?:,| und) [A-ZÀ-ÖØ-Þ][\wäöüßéèçë'-]+)*(?: [A-ZÀ-ÖØ-Þ][\wäöüßéèçë'-]+)?)", re.I)
    pron = re.compile(r"\b(?:sein|seine|seinem|seinen|seiner|ihr|ihre|ihrem|ihren|ihrer) ((?i:" + REL_RX + r")) ([A-ZÀ-ÖØ-Þ][\wäöüßéèçë'-]+(?: [A-ZÀ-ÖØ-Þ][\wäöüßéèçë'-]+)?)")
    ehe = re.compile(r"\bverheiratet mit ([A-ZÀ-ÖØ-Þ][\wäöüßéèçë'-]+(?: [A-ZÀ-ÖØ-Þ][\wäöüßéèçë'-]+)?)")
    eintrag = re.compile(r"^\s*[-|]?\s*\*\*([^*(]+?)(?: \(\d+\))?(?:,[^*]*)?\*\*")
    for datei in sorted(glob.glob(os.path.join(B, "*.md"))):
        band = os.path.basename(datei)[:-3]
        if band.startswith("Vorbild") or band in ("Geschichtsbuch",): continue
        eigner = pf.get(falt(_vp_person(band))) if band.startswith("Vollprofil_") else None
        kopf_person = None; tab_kopf = None
        for z in _lies(datei).split("\n"):
            h = re.match(r"^(#{2,3})\s+(.+?)\s*$", z)
            if h:
                if len(h[1]) == 2: kopf_person = person(h[2])
                tab_kopf = None; continue
            q = f"{band}"
            if z.startswith("|"):
                c = _zellen(z)
                if tab_kopf is None: tab_kopf = [x.lower() for x in c]; continue
                if set(z.replace("|", "").strip()) <= set("-: "): continue
                if c and c[0].strip() == "**Zuordnung**" and kopf_person and len(c) > 1:
                    for m in zuordnung.finditer(c[1]):
                        for b_ in gruppe(m[2], [nachname(kopf_person)]): merke(m[1], kopf_person, b_, q)
                    continue
                if c and c[0].strip() == "**Beziehungsstatus**" and eigner and len(c) > 1:   # Steckbrief im Vollprofil: „vergeben, Fanny Bouquet (28)“
                    m = re.match(r"\s*(vergeben|verlobt|verheiratet),? (?:mit )?([^(,;]+?)\s*(?:\(|,|;|$)", c[1])
                    if m: merke("ehemann" if m[1] == "verheiratet" else "partner", eigner, person(m[2]), q)
                    continue
                if tab_kopf and tab_kopf[0].startswith("person") and len(c) >= 3:
                    a_ = person(c[0])
                    if not a_: continue
                    for k, w in zip(tab_kopf[1:], c[1:]):
                        if "zuordnung" in k:
                            for m in zuordnung.finditer(w):
                                for b_ in gruppe(m[2], [nachname(a_)]): merke(m[1], a_, b_, q)
                        elif "verhältnis" in k and eigner:
                            m = re.match(r"\s*(" + REL_RX + r")\b", w, re.I)
                            if m: merke(m[1], a_, eigner, q)
                continue
            tab_kopf = None
            # „**Großvater: Peadar MacPherson (86).**“ im Vollprofil
            m = re.match(r"^\s*[-]?\s*\*\*(" + REL_RX + r"): ([^*(]+?)(?: \(\d+\))?(?:, geborene [^*]+?)?\.?\*\*", z, re.I)
            if m and eigner:
                merke(m[1], person(m[2], [nachname(eigner)]), eigner, q); continue
            e = eintrag.match(z)
            wer = person(e[1]) if e else None
            if not wer: continue
            rest = z[e.end():]
            for m in zuordnung.finditer(rest):
                for b_ in gruppe(m[2], [nachname(wer)]): merke(m[1], wer, b_, q)
            for m in pron.finditer(rest):
                merke(m[1], person(m[2], [nachname(wer)]), wer, q)
            for m in ehe.finditer(rest):
                merke("ehemann", wer, person(m[1], [nachname(wer)]), q)


GESCH = os.path.join(WELT, "Geschichten")
WT_KURZ = {"Mo": 0, "Di": 1, "Mi": 2, "Do": 3, "Fr": 4, "Sa": 5, "So": 6}


def _datum(z):
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", z)
    return dt.date(int(m[3]), int(m[2]), int(m[1])) if m else None


def figur_saetze(pid, bis=None):
    """Sätze der Erzählung, die eine der sieben betreffen: [(strangbeginn, kapitel, strang, satz)] aus allen Strängen, in denen sie
    anwesend ist; Sätze, die sie allein beim Vornamen nennen, und Sätze ohne Namen mit „sie“/„er“, wenn sie zuletzt allein
    genannt war. Ohne wörtliche Rede."""
    db = verbindung(); out = []
    name = (db.execute("select name from ding where id=?", (pid,)).fetchone() or [""])[0]
    ich = re.sub(r"^(Dr\.|Prof\.)\s+", "", name).split()[0] if name else ""
    vg = vornamen_geschlecht(); gs = vg.get(ich)
    pron = {"w": r"\b(?:[Ss]ie|ihr|ihre[mnrs]?)\b", "m": r"\b(?:[Ee]r|sein|seine[mnrs]?|ihm|ihn)\b"}.get(gs)
    andere = [n.split()[0] for n in SIEBEN if n.split()[0] != ich]
    for kap, nr, von in db.execute("select distinct kapitel, strang, von from aufenthalt where person=? order by von", (pid,)):
        if bis and von > bis: continue
        txt = re.sub(r"„[^“]*“|\"[^\"]*\"", " ", "\n".join(z for z in _strang_text(kap, nr).split("\n")[1:] if not z.lstrip().startswith((">", "*"))))
        bezug = {"w": [], "m": []}   # zuletzt Genannte je Geschlecht: „er“ meint den zuletzt genannten Mann
        for satz in re.split(r"(?<=[.!?])\s+", txt):
            genannt = [n for n in vg if n in satz and re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", satz)]
            if genannt:
                for g_ in ("w", "m"):
                    if any(vg[n] == g_ for n in genannt): bezug[g_] = [n for n in genannt if vg[n] == g_]
                if ich in genannt and not any(re.search(r"\b" + a_ + r"\b", satz) for a_ in andere): out.append((von, kap, nr, satz.strip()))
            elif pron and bezug.get(gs) == [ich] and re.search(pron, satz): out.append((von, kap, nr, satz.strip()))
    return out


SCHLAF_WACH = re.compile(r"\b(?:wacht\b|aufgewacht|wach\b|ist wach|Wecker klingelt|steht auf|aus dem Bett)")
SCHLAF_EIN = re.compile(r"\b(?:schläft ein|eingeschlafen|ins Bett|legt sich hin|löscht das Licht|macht das Licht aus|Wecker\b[^.]*\bstellt)")
ESSEN = re.compile(r"\b(?:isst|aß|gegessen|frühstückt|Frühstück|Mittagessen|Abendessen|Brot|Brötchen|Suppe|Teller|kaut|beißt)\b")


def schlaf_essen(pid, bis):
    """Schlaf und Essen einer der sieben bis zur Zeit aus der Erzählung: {wach: [(zeit, satz)], bett: […], essen: […]}."""
    out = {"wach": [], "bett": [], "essen": []}
    for von, kap, nr, satz in figur_saetze(pid, bis):
        st = f"{kap.split(',')[-1].strip()}, Strang {nr}"
        if SCHLAF_WACH.search(satz): out["wach"].append((von, satz[:90], st))
        if SCHLAF_EIN.search(satz): out["bett"].append((von, satz[:90], st))
        if ESSEN.search(satz) and not re.search(r"\b(?:verbietet|nicht|kein)\b", satz): out["essen"].append((von, satz[:90], st))
    return out


ZUSTAND = [   # (Art, Muster für den Anfang, Muster für das Ende)
    ("Verletzung", r"\b(?:Schnitt\w*|Pflaster|Verband|verbunden|Prellung|blaue[rnm]? Fleck|Bluterguss|Brandblase|verbrannt|verstaucht|"
                   r"Kratzer|Schramme|aufgeschürft|humpelt|blutet|Beule|Splitter|geschwollen|Bandage|Schiene)\b",
     r"\b(?:verheilt|abgeheilt|heilt|nimmt das Pflaster ab|Pflaster ab|ohne Pflaster|schwillt ab|nicht mehr weh)\b"),
    ("liegen gelassen", r"\b(?:liegen ?gelassen|liegen ?lässt|vergessen|verloren|verlegt|nicht mehr da|weg ist|steckt noch in|hängt noch)\b",
     r"\b(?:findet|gefunden|wieder da|holt\b[^.]*\bab|abgeholt|bringt\b[^.]*\bzurück|zurückgebracht|war in der|steckte in)\b"),
    ("kaputt", r"\b(?:kaputt|gerissen|zerrissen|ein Loch|Riss|abgebrochen|gesprungen|zerbrochen|platt|leer\b(?= ist| war)|Fleck auf|verschmiert|durchnässt|nass bis)\b",
     r"\b(?:repariert|geflickt|genäht|gewechselt|ersetzt|neue[nrs]?|gewaschen|trocken|geladen|aufgeladen)\b"),
]
KOERPER = re.compile(r"\b(?:Hand|Händen|Finger\w*|Daumen|Knie|Knöchel|Arm|Unterarm|Bein|Stirn|Lippe|Schulter|Fuß|Rücken|Handgelenk|Wange|Kinn)\b")
DINGE = re.compile(r"\b(?:Handy|Telefon|Schlüssel\w*|Mütze|Schal|Handschuh\w*|Jacke|Mantel|Portemonnaie|Geldbörse|Tasche|Rucksack|Brille|"
                   r"Melder|Hose|Ärmel|Stiefel|Schuh\w*|Akku|Reifen|Scheibe|Spiegel|Becher|Tasse|Thermoskanne|Laptop|Buch)\b")


def zustaende(pid, bis=None):
    """Was einer der sieben anhängt und noch nicht aufgelöst ist (Verletzung, liegen gelassen, kaputt): [(seit, art, gegenstand,
    satz, stelle, aufgelöst)] aus den Sätzen der Erzählung über sie; aufgelöst, wenn ein späterer Satz denselben Gegenstand mit
    einem Ende nennt („findet die Mütze“, „das Pflaster ab“)."""
    out = []
    saetze = figur_saetze(pid, bis)
    for k, (von, kap, nr, satz) in enumerate(saetze):
        if re.search(r"\b(?:nicht|kein|keine|ohne)\b[^.]{0,20}$", satz[:0]): pass
        for art, anf, ende in ZUSTAND:
            if not re.search(anf, satz) or re.search(ende, satz): continue
            g = (KOERPER if art == "Verletzung" else DINGE).search(satz)
            if not g: continue
            auf = next((f"{s_[1].split(',')[-1].strip()}, Strang {s_[2]}" for s_ in saetze[k + 1:]
                        if re.search(r"\b" + re.escape(g[0]) + r"\b", s_[3]) and re.search(ende, s_[3])), "")
            out.append((von, art, g[0], satz[:110], f"{kap.split(',')[-1].strip()}, Strang {nr}", auf))
    return out


_REDE_VERB = r"(?:sagt|fragt|ruft|antwortet|meint|murmelt|flüstert|nickt|lacht|grinst|seufzt|winkt|brummt|erwidert)"
_FERNE = re.compile(r"\b(?:denkt|dachte|erinnert|schreibt|schrieb|geschrieben|geschickt|Nachricht\w*|Telefon\w*|telefoniert|Chat\w*|Handy\w*|Display|anruf\w*|"
                    r"ruft\b[^.]*\ban\b|Funk\w*|nimmt\b[^.]*\bab\b|Leitung|"
                    r"vermisst|früher|gestern|morgen|wird|würde|hätte|wäre)\b")


def _im_strang_da(text, bes):
    """Personen der Besetzung, die im Erzähltext eines Strangs selbst handeln: ein Satz der Erzählung (ohne wörtliche Rede und
    Nachrichten) beginnt mit ihrem Namen und einem kleingeschriebenen Wort („Linus nickt“), oder „sagt Linus“; nicht in Sätzen
    über Gedanken, Erinnerungen, Telefon, Chat, Funk oder andere Zeiten."""
    if not text or not bes: return set()
    erz = "\n".join(z for z in text.split("\n")[1:] if z.strip() and not z.lstrip().startswith((">", "*")))
    erz = re.sub(r"„[^“]*“|\"[^\"]*\"", " ", erz)
    out = set()
    saetze = re.split(r"(?<=[.!?])\s+", erz)
    for k, satz in enumerate(saetze):
        if _FERNE.search(satz) or (k and _FERNE.search(saetze[k - 1])): continue   # auch der Satz davor („ruft die Praxis an. Kayleigh nimmt ab.“)
        for name, pid in bes.items():
            n = re.escape(" ".join(w.capitalize() if not w.startswith(("dr.", "ó")) else w for w in name.split()))
            if re.match(r"^(?:Und |Dann |Jetzt )?" + n + r"\s+[a-zäöüß]", satz, re.I) and re.match(r"^(?:Und |Dann |Jetzt )?[A-ZÄÖÜ]", satz) \
               or re.search(_REDE_VERB + r"\s+" + n + r"\b", satz, re.I):
                if re.search(r"(?<![\w])" + n + r"(?![\w])", satz): out.add(pid)
    return out


def _kapitel_besetzung(kap):
    """„Advent im Tal, Kapitel 1“ → {Name: ID} aus der Besetzung der Kapitelnotiz (Vor- und Vollname)."""
    m = re.match(r"\s*(.+?),\s*Kapitel\s+(\d+)", re.sub(r"\*\([^)]*\)\*", "", kap or ""))
    if not m: return {}
    pfad = os.path.join(GESCH, m[1].strip(), f"Kapitel {int(m[2]):03d}.md")
    out = {}; vor = {}
    for i, name in re.findall(r"^\s*-\s*(F2-P-\d+)\s+(.+?)\s*$", _lies(pfad).split("\n## Text")[0], re.M):
        n = re.sub(r"^(Dr\.|Prof\.)\s+", "", name).strip(); out[n.lower()] = i; out[name.lower()] = i
        vor.setdefault(n.split()[0].lower(), set()).add(i)
    for v, ids in vor.items():
        if len(ids) == 1: out.setdefault(v, next(iter(ids)))
    return out


def geschichte_lesen(ding, aliase, eig, bez, dinge, K):
    personen = {a: i for a, i in aliase if i.startswith("F2-P")}
    orte = sorted(((a, i) for a, i in aliase if dinge.get(i, (0, ""))[1] in ("bauwerk", "straße", "platz", "viertel", "teilgebiet", "dorf", "hof", "betrieb", "adresse", "gewässer")
                   and len(a) >= 6 and not re.fullmatch(r"(fb|st|dk)-[a-z]*-?\d+", a)), key=lambda x: (-len(x[0]), x))
    def leute(text, bes, i=None):
        out = []
        for t in re.split(r",|;| und |\(", re.sub(r"\*\([^)]*\)\*|\)", "", text)):
            t = t.strip().lower()
            if not t: continue
            j = bes.get(t) or personen.get(t) or bes.get(t.split()[0])
            if j and j not in out: out.append(j)
            elif not j and i and not re.search(r"chat|alle|niemand|^per |leitstelle|gäste|kinder|bewohner|kita|pipe band|zug\b|telefon|funk", t):
                eig.append((i, "unaufgeloest", t))
        return out
    def orte_in(text):
        kl = text.lower(); out = []; belegt = []
        for a, i in orte:
            for m in re.finditer(r"(?<![\w])" + re.escape(a) + r"(?![\w])", kl):
                if any(x <= m.start() < y for x, y in belegt): continue
                belegt.append((m.start(), m.end()))
                if i not in out: out.append(i)
                break
        return out
    # Chronik
    for z in _lies(os.path.join(ERZ, "Chronik_Firbrook.md")).split("\n"):
        if not z.startswith("| ") or z.startswith("| Datum"): continue
        c = _zellen(z)
        if len(c) < 7: continue
        d = _datum(c[0])
        if not d: continue
        uhr = c[1].strip(); strang, was, wer, doks, kap = c[2].strip(), c[3].strip(), c[4], c[5], c[6].strip()
        i = K.hole("F2-C", f"{d.isoformat()}|{uhr}|{was[:80]}")
        ding(i, "geschehen", re.sub(r"\s*\*\(Entwurf\)\*", "", was)[:200], "Chronik_Firbrook")
        eig.extend(((i, "datum", d.isoformat()), (i, "uhrzeit", uhr), (i, "strang", strang), (i, "kapitel", kap), (i, "quelle", "Chronik_Firbrook")))
        if "*(Entwurf)*" in z: eig.append((i, "stand", "Entwurf"))
        for p in leute(wer, _kapitel_besetzung(kap), i): bez.append((p, "beteiligt_an", i, "Chronik_Firbrook"))
        for o in orte_in(was): bez.append((i, "geschah_an", o, "Chronik_Firbrook"))
        for dok in re.split(r",\s*", doks):
            if dok.strip(): eig.append((i, "dokument", dok.strip()))
    # Nachrichtenprotokoll
    for z in _lies(os.path.join(ERZ, "Nachrichtenprotokoll_Firbrook.md")).split("\n"):
        if not z.startswith("| ") or z.startswith("| Datum"): continue
        c = _zellen(z)
        if len(c) < 7: continue
        d = _datum(c[0])
        if not d: continue
        uhr, von, an, weg, inhalt, kap = (x.strip() for x in c[1:7])
        i = K.hole("F2-NA", f"{d.isoformat()}|{uhr}|{von}|{inhalt[:60]}")
        ding(i, "nachricht", re.sub(r"\s*\*\(Entwurf\)\*", "", inhalt)[:200], "Nachrichtenprotokoll_Firbrook")
        eig.extend(((i, "datum", d.isoformat()), (i, "uhrzeit", uhr), (i, "weg", weg), (i, "kapitel", kap), (i, "quelle", "Nachrichtenprotokoll_Firbrook")))
        bes = _kapitel_besetzung(kap)
        for p in leute(von, bes, i): bez.append((p, "sendet", i, "Nachrichtenprotokoll_Firbrook"))
        for p in leute(an, bes, i): bez.append((i, "an", p, "Nachrichtenprotokoll_Firbrook"))


def geschichte(name=None, bis=None, seit=None):
    """Was in der Geschichte geschehen ist, nach Zeit: [(datum, uhrzeit, art, text, strang/weg, beteiligte, orte)].
    name: nur, woran die Person beteiligt war oder was sie geschickt/bekommen hat; bis/seit: „JJJJ-MM-TT[ HH:MM]“."""
    db = verbindung(); ids = finde(name) if name else None
    if name and not ids:   # Vorname: eindeutig unter den Personen der Geschichte
        ids = list({v for (v, n) in db.execute("""select distinct b.von, d.name from beziehung b join ding d on d.id=b.von
                    where b.art in ('beteiligt_an','sendet')""") if n.lower().replace("dr. ", "").split()[0] == name.lower().strip()})
        if len(ids) != 1: return []
    nm = lambda j: (db.execute("select name from ding where id=?", (j,)).fetchone() or [j])[0]
    e = lambda i, k: (db.execute("select wert from eigenschaft where id=? and schluessel=?", (i, k)).fetchone() or [""])[0]
    out = []
    for i, art, text in db.execute("select id, art, name from ding where art in ('geschehen','nachricht') order by rowid"):
        wer = [v for (v,) in db.execute("select von from beziehung where zu=? and art in ('beteiligt_an','sendet')", (i,))]
        an = [z for (z,) in db.execute("select zu from beziehung where von=? and art='an'", (i,))]
        if ids and not (set(ids) & set(wer + an)): continue
        d, u = e(i, "datum"), e(i, "uhrzeit")
        zeit = f"{d} {int(u.split(':')[0]):02d}:{u.split(':')[1]}" if re.match(r"\d{1,2}:\d\d", u) else d
        if bis and zeit > bis: continue
        if seit and zeit < seit: continue
        orte = [nm(z) for (z,) in db.execute("select zu from beziehung where von=? and art='geschah_an'", (i,))]
        wie = e(i, "strang") if art == "geschehen" else e(i, "weg")
        beteiligt = [nm(v) for v in wer] + ([f"an {', '.join(nm(z) for z in an)}"] if an else [])
        out.append((zeit, art, text, wie, beteiligt, orte, i))
    return sorted(out, key=lambda x: x[0])   # gleiche Minute: Reihenfolge der Chronik und des Protokolls


def feuerwehr_lesen(ding, aliase, eig, bez, dinge, K):
    personen = {}
    for a_, i in aliase:
        if i.startswith("F2-P") and " " in a_: personen.setdefault(a_, i)
    wehr = next((i for a_, i in aliase if a_ == "freiwillige feuerwehr der stadt"), None)
    # Organisationsband Kap. 6: Tabellen je Wache und Kern
    wache = kern = None; drin = False
    for z in _lies(os.path.join(B, "Organisationsband_Feuerwehr.md")).split("\n"):
        h = re.match(r"^(#{2,3})\s+(.+?)\s*$", z)
        if h:
            if len(h[1]) == 2: drin = h[2].startswith("6 ·")
            m = re.match(r"(Hauptwache|Wache Nordwest) · (.+)$", h[2])
            wache, kern = (m[1], m[2]) if m else (None, None); continue
        if not (drin and wache and z.startswith("| ")): continue
        c = _zellen(z)
        if len(c) < 6 or c[0] in ("Name",) or set(z.replace("|", "").strip()) <= set("-: "): continue
        p = personen.get(re.sub(r"\*\*|\[\[[^|\]]*\||\]\]|\[\[|\\", "", c[0]).strip().lower())
        if not p: continue
        q = "Organisationsband_Feuerwehr#6 · Personal"
        eig.extend(((p, "fw_wache", wache), (p, "fw_kern", kern), (p, "fw_dienstgrad", c[2].strip()), (p, "fw_funktion", c[3].strip())))
        for zu in [x.strip() for x in re.split(r",|;", c[4]) if x.strip()]: eig.append((p, "fw_zusatz", zu))
        if c[5].strip().lower() == "ja": eig.append((p, "fw_stufe1", "ja"))
        if len(c) > 6 and c[6].strip(): eig.append((p, "fw_eingeschraenkt", c[6].strip()))
        if wehr: bez.append((p, "mitglied_von", wehr, q))
    # Personenband: „**Name (Alter)…. Seit JJJJ dabei, N Jahre, mit A …; Dienstgrad, Funktionen.**“ und Listenzeilen
    rx = re.compile(r"^\s*-?\s*\*\*([^*(]+?) \((\d+)\)(?:, [^.*]*)?[.*]*\s*(?:\*\*,\s*)?[Ss]eit (\d{4})(?: dabei)?, (\d+) Jahre?(?:, mit (\d+))?")
    for z in _lies(os.path.join(B, "Personenband_Feuerwehr.md")).split("\n"):
        m = rx.match(z)
        if not m: continue
        p = personen.get(m[1].strip().lower())
        if not p: continue
        eig.extend(((p, "fw_seit", m[3]), (p, "fw_jahre", m[4]), (p, "fw_alter_pb", m[2])))
        if m[5]: eig.append((p, "fw_eintrittsalter", m[5]))
        if re.search(r"(?i)kein(?:e|)\s+Atemschutz|nicht Atemschutz|kein Atemschutzgeräteträger", z): eig.append((p, "fw_kein_atemschutz", "ja"))
        if wehr: bez.append((p, "mitglied_von", wehr, "Personenband_Feuerwehr"))
    # Einsatzchronik
    fz = {}
    for i, (_, art, n, _) in dinge.items():
        if art == "fahrzeug":
            for a_, j in aliase:
                if j == i: fz[a_] = i
    for z in _lies(os.path.join(ERZ, "Einsatzchronik_Firbrook.md")).split("\n"):
        if not z.startswith("| ") or z.startswith("| Datum"): continue
        c = _zellen(z)
        d = _datum(c[0]) if c else None
        if not d or len(c) < 9: continue
        i = K.hole("F2-EZ", f"{d.isoformat()}|{c[1].strip()}|{c[2].strip()}")
        ding(i, "einsatz", f"{c[2].strip()} · {c[3].strip()}", "Einsatzchronik_Firbrook")
        eig.extend(((i, "datum", d.isoformat()), (i, "uhrzeit", c[1].strip()), (i, "stichwort", c[2].strip()), (i, "einsatzort", c[3].strip()),
                    (i, "verlauf", c[5].strip()[:400]), (i, "ende", c[6].strip()), (i, "kapitel", c[8].strip()), (i, "quelle", "Einsatzchronik_Firbrook")))
        for f in re.findall(r"\((\d/\d+-\d)\)", c[4]):
            if f in fz: bez.append((fz[f], "rueckte_aus_zu", i, "Einsatzchronik_Firbrook"))
        bes = _kapitel_besetzung(c[8])
        for w in re.findall(r"[A-ZÀ-ÖØ-Þ][\wäöüßéèëç'-]+(?: [A-ZÀ-ÖØ-Þ][\wäöüßéèëç'-]+)?", c[4] + " " + c[5]):
            p = bes.get(w.lower()) or bes.get(w.split()[0].lower())
            if p: bez.append((p, "im_einsatz", i, "Einsatzchronik_Firbrook"))


GARDEROBE = os.path.join(WELT, "Garderobe")
WARM = re.compile(r"(?i)daunen|gefüttert|\bwolle|wollmantel|fleece|lammfell|teddy|winterjacke|thermo|parka|mantel\b|strickpullover|grobstrick|schal\b|mütze|handschuh|stiefel|overknee|fellkragen")
KALT = re.compile(r"(?i)bauchfrei|trägerlos|ärmellos|bandeau|crop|shorts|sandale|spaghetti|neckholder|bikini|leinen|tank-?top|minirock")


ON_ARTEN = ("person", "organisation", "betrieb", "bauwerk", "dorf", "viertel", "teilgebiet", "verein", "fraktion", "hof")
def oeffentlich_lesen(ding, aliase, eig, bez, dinge, K):
    """Öffentliches Netz (Simon, 24.12.2026: „Das öffentliche Netz muss dann auch noch in die Datenbank“):
    Fraktionen des Stadtrats als Dinge „fraktion“ (F2-FK, Sitze, Ausrichtung, Vorsitz), jede Achse („**G1 · Titel** *(Art)*“
    mit „- **Feld:** Text“) als Ding „achse“ (F2-AC) mit ihren Feldern, die Beteiligten als Beziehung beteiligt_an und die
    Pfeile der Zeile Beteiligte als Zeilen von achse_bezug; die Rolle der Akteure aus den Akteurstabellen.
    Die Pfeile gehen nicht in die Tabelle verbindung: eine öffentliche Achse heißt nicht, dass sich zwei duzen."""
    datei = os.path.join(B, "Oeffentliches_Netz.md"); band = "Oeffentliches_Netz"
    text = _lies(datei)
    if not text: return []
    zeilen = text.split("\n")
    # Fraktionen: Tabelle „| Fraktion | Sitze | Vorsitz | Ausrichtung |“
    drin = False
    personen = {}
    for a_, i in aliase:
        if i.startswith("F2-P") and " " in a_: personen.setdefault(a_, i)
    for z in zeilen:
        if re.match(r"^\| Fraktion \| Sitze \|", z): drin = True; continue
        if not z.startswith("|"): drin = False; continue
        if not drin or z.startswith("|---"): continue
        c = [re.sub(r"\*\*", "", x).strip() for x in _zellen(z)]
        if len(c) < 4 or not c[1].isdigit() or c[0].lower() == "zusammen": continue
        i = K.hole("F2-FK", c[0].lower())
        ding(i, "fraktion", c[0], band); aliase.append((c[0].lower(), i))
        eig.extend(((i, "sitze", c[1]), (i, "ausrichtung", c[3]), (i, "quelle", f"{band}#2.1 · Die Akteure")))
        v = personen.get(re.sub(r"\s*\(\d+\)\s*$", "", c[2]).strip().lower())
        if v:
            bez.append((v, "vorsitz_von", i, band)); bez.append((v, "mitglied_von", i, band))
    namen = sorted(((a_, i) for a_, i in set(aliase) if dinge.get(i, (0, ""))[1] in ON_ARTEN and len(a_) >= 4
                    and not re.fullmatch(r"(fb|st|dk|dv)-[a-z]*-?\d+", a_)), key=lambda x: (-len(x[0]), x[0], x[1]))
    # Ein Name für mehrere Dinge („Rathaus“ in Glenhaven und Neelville): das Ding, dessen Name den Ort des Abschnitts trägt
    # (Abschnitt „3.2 · Neelville“ → „Rathaus (Neelville)“), sonst das erste; feste Reihenfolge (25.12.2026)
    _mehr = {}
    for a_, i in namen: _mehr.setdefault(a_, []).append(i)
    def _wahl(a_, i, wo):
        ids = _mehr[a_]
        if len(ids) < 2: return i
        ort = [i_ for i_ in ids if wo and any(w.lower() in dinge[i_][2].lower() for w in re.findall(r"[A-ZÄÖÜ][\wäöüß'-]{3,}", wo))]
        return (ort or ids)[0]
    def finden(t, wo=None):
        wo = wo or anker
        kl = re.sub(r"\*\*|\[\[[^|\]]*\||\]\]|\[\[", "", t).lower(); out = []; belegt = []
        for a_, i in namen:
            if i != _mehr[a_][0]: continue
            i = _wahl(a_, i, wo)
            if a_ not in kl: continue   # schneller Vorfilter, Ergebnis gleich
            for m in re.finditer(r"(?<![\wäöüß])" + re.escape(a_) + r"(?![\wäöüß])", kl):
                if any(m.start() < e and m.end() > b for b, e in belegt): continue
                belegt.append((m.start(), m.end()))
                if i not in [x for _, x in out]: out.append((m.start(), i))
        return [i for _, i in sorted(out)]
    bezuege = []; anker = band; achse = None; titel_von = {}; zeilen_von = {}; mit_feld = set()
    for z in zeilen:
        h = re.match(r"^#{2,4}\s+(.+?)\s*$", z)
        if h: anker = h[1]; achse = None; continue
        m = re.match(r"^\*\*([A-ZÄÖÜ]{1,4}\d+) · (.+?)\*\*\s*(?:\*\((.+?)\)\*)?\s*$", z)
        if m:
            kenn, titel = m[1], m[2].strip()
            achse = K.hole("F2-AC", kenn)
            ding(achse, "achse", f"{kenn} · {titel}", band)
            aliase.append((kenn.lower(), achse))
            eig.extend(((achse, "kennung", kenn), (achse, "titel", titel), (achse, "ebene", anker), (achse, "quelle", f"{band}#{anker}")))
            if m[3]: eig.append((achse, "art", m[3]))
            titel_von[achse] = (titel, anker); zeilen_von[achse] = []
            continue
        f = re.match(r"^- \*\*([^*:]+):\*\*\s*(.+)$", z)
        if achse and f:
            feld = f[1].strip(); wert = f[2].strip(); mit_feld.add(achse)
            eig.append((achse, "feld:" + feld.lower(), wert[:600]))
            if feld.lower() in ("beteiligte", "wer beteiligt ist", "wer beteiligt war"):
                for i in finden(wert): bez.append((i, "beteiligt_an", achse, f"{band}#{anker}"))
                for teil in re.split(r";\s*", wert):
                    stuecke = re.split(r"\s+(↔|→)\s+", teil)
                    for k in range(1, len(stuecke) - 1, 2):
                        li, re_ = finden(stuecke[k - 1]), finden(stuecke[k + 1])
                        if li and re_:
                            bezuege.append((achse, li[-1], re_[0], stuecke[k], teil.strip()[:300], f"{band}#{anker}"))
            continue
        if not z.strip(): continue
        if achse and z.startswith("- "): zeilen_von[achse].append(z[2:]); continue
        if achse: achse = None
        # Akteurstabellen „| Name | Art | Rolle im Netz |“
        if z.startswith("| **"):
            c = [x.strip() for x in _zellen(z)]
            if len(c) >= 3 and re.search(r"Mandat|Amt|Betrieb|Eigentum|Verband", c[1]):
                for i in finden(c[0])[:1]:
                    eig.extend(((i, "oeffentlich_art", c[1]), (i, "oeffentlich_rolle", re.sub(r"\*\*", "", c[2])[:400]),
                                (i, "oeffentlich_quelle", f"{band}#{anker}")))
    # Achsen ohne Feld (Zwischen den Ebenen): Beteiligte aus Titel und Zeilen, Pfeile aus dem Titel
    for a_, (titel, ank) in titel_von.items():
        if a_ in mit_feld: continue
        eig.append((a_, "feld:text", " ".join(zeilen_von[a_])[:600]))
        for i in finden(titel + " " + " ".join(zeilen_von[a_]), ank): bez.append((i, "beteiligt_an", a_, f"{band}#{ank}"))
        st = re.split(r"\s+(↔|→)\s+", re.sub(r"\s*\(.*?\)", "", titel))
        for k in range(1, len(st) - 1, 2):
            li, re_ = finden(st[k - 1], ank), finden(st[k + 1], ank)
            if li and re_: bezuege.append((a_, li[-1], re_[0], st[k], titel, f"{band}#{ank}"))
    return bezuege


def achsen(name=None):
    """Achsen des öffentlichen Netzes, auf Wunsch nur die, an denen ein Name beteiligt ist: [(kennung, titel, ebene, [beteiligte])]."""
    db = verbindung(); ids = set(finde(name)) if name else None
    out = []
    for a, n in db.execute("select id, name from ding where art='achse' order by id"):
        bet = [r[0] for r in db.execute("select d.name from beziehung b join ding d on d.id=b.von where b.art='beteiligt_an' and b.zu=?", (a,))]
        bid = {r[0] for r in db.execute("select von from beziehung where art='beteiligt_an' and zu=?", (a,))}
        if ids is not None and not (ids & bid): continue
        e = dict(db.execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('kennung','titel','ebene')", (a,)).fetchall())
        out.append((e.get("kennung", ""), e.get("titel", n), e.get("ebene", ""), bet))
    return out


def kleider_lesen(ding, aliase, eig, bez, dinge, K):
    for datei in sorted(glob.glob(os.path.join(GARDEROBE, "Kleiderschrank *.md"))):
        text = _lies(datei); fm = _frontmatter(text); p = fm.get("figur")
        if not p: continue
        band = os.path.basename(datei)[:-3]; kap = sub = ""; zeilen = text.split("\n")
        for k, z in enumerate(zeilen):
            h = re.match(r"^(#{2,3})\s+(.+?)\s*$", z)
            if h:
                if len(h[1]) == 2: kap = re.sub(r"^\d+ · ", "", h[2]); sub = ""
                else: sub = re.sub(r"^[IVX]+ · ", "", h[2])
                continue
            m = re.match(r"^\*\*(\d+(?: · [IVX]+)? · [a-z]+) · (.+?)\*\*\s*$", z)
            if not m: continue
            nr, titel = m[1], m[2].strip()
            if re.search(r"(?i)frisur|tattoo|farbpalette|stilbeschreibung", kap): continue
            besch = next((x.strip() for x in zeilen[k + 1:k + 3] if x.strip()), "")
            i = K.hole("F2-K", f"{p}|{nr}|{titel.lower()}")
            name = titel.title() if titel.isupper() else titel
            ding(i, "kleidung", name, band)
            kat = sub or kap
            w = "luftig" if KALT.search(titel + " " + besch.split(".")[0]) else "warm" if WARM.search(titel + " " + besch.split(".")[0]) else "mittel"
            eig.extend(((i, "nummer", nr), (i, "kategorie", kat), (i, "beschreibung", besch[:400]), (i, "quelle", band)))
            if not re.search(r"(?i)accessoire|schmuck|tasche", kat): eig.append((i, "waerme_geschaetzt", w))
            bez.append((p, "besitzt", i, band))


TT_CACHE = os.path.join(HIER, "termin_tage.json")
TT_VON, TT_BIS = dt.date(2026, 9, 1), dt.date(2027, 12, 31)


def termin_tage(K):
    kal = [os.path.join(ERZ, "Terminkalender.md"), os.path.join(ERZ, "Persoenliche_Terminkalender.md"), os.path.join(ERZ, "Projektblatt_Storytelling_Firbrook.md"),
           os.path.join(B, "Organisationsband_Feuerwehr.md")]
    stand = max(os.path.getmtime(x) for x in kal if os.path.exists(x))
    if os.path.exists(TT_CACHE):
        try:
            c = json.load(open(TT_CACHE, encoding="utf-8"))
            if c.get("stand") == stand: return [tuple(x) for x in c["zeilen"]]
        except Exception:
            pass
    sys.path.insert(0, HIER); import termine
    regeln = []
    for datei in ("Terminkalender.md", "Persoenliche_Terminkalender.md"):
        for abschnitt, regel, was, rest in termine.lesen(datei):
            i = K.hole("F2-T", f"{datei}|{abschnitt}|{was[:80]}")
            ort = rest.split("·")[1].strip() if rest.count("·") >= 1 else ""
            beginn = r"\b(\d{1,2})(?::(\d\d))?(?=(?:\s*(?:bis|–|-)\s*(?:gegen\s*)?\d{1,2}(?::\d\d)?)?\s*Uhr)"
            m = re.search(beginn, regel) or re.search(r"\b(?:ab|um|von)\s+" + beginn[2:], was) or re.search(beginn, was)
            regeln.append((i, regel, f"{int(m[1])}:{m[2] or '00'}" if m else "", ort, was))
    zeilen = []; d = TT_VON
    while d <= TT_BIS:
        for i, regel, uhr, ort, was in regeln:
            try:
                if termine.passt_termin(was, regel, d): zeilen.append((i, d.isoformat(), uhr, ort))
            except Exception:
                pass
        d += dt.timedelta(days=1)
    json.dump({"stand": stand, "zeilen": zeilen}, open(TT_CACHE, "w", encoding="utf-8"))
    return zeilen


def termine_am(datum, ort=None, ab=None):
    """Termine an einem Tag (JJJJ-MM-TT), optional an einem Ort (Teilwort) und ab einer Uhrzeit: [(uhrzeit, name, ort, id)]."""
    db = verbindung(); out = []
    for i, uhr, o, name in db.execute("select t.id, t.uhrzeit, t.ort, d.name from termin_tag t join ding d on d.id=t.id where t.datum=?", (datum,)):
        if ort and ort.lower() not in (o or "").lower() and ort.lower() not in name.lower(): continue
        if ab and uhr and tuple(map(int, uhr.split(":"))) < tuple(map(int, ab.split(":"))): continue
        out.append((uhr, name, o, i))
    return sorted(out, key=lambda x: (tuple(map(int, x[0].split(":"))) if x[0] else (99, 0), x[1]))


def sport_lesen(aliase, bez):
    out = {"spiel": [], "tor": []}
    personen = {a_: i for a_, i in aliase if i.startswith("F2-P") and " " in a_}
    vereine = {a_: i for a_, i in aliase if not i.startswith(("F2-P", "F2-T", "F2-A"))}
    try:
        d = json.load(open(os.path.join(HIER, "ergebnisse_2026_27.json"), encoding="utf-8"))
        for liga, spiele in d.get("ligen", {}).items():
            for g in spiele:
                out["spiel"].append((liga, g.get("spieltag"), g.get("datum"), g.get("zeit"), g.get("heim"), g.get("gast"),
                                     g.get("x"), g.get("y"), g.get("note", "")))
    except Exception:
        pass
    # Spielverläufe der Sportchronik: „**Sa 15.08.2026, 15:30 Uhr · Heim – Gast 2:0** · Halbzeit 0:0 · 47. Matías Romero 1:0 · …“
    for z in _lies(os.path.join(ERZ, "Sportchronik_Firbrook.md")).split("\n"):
        m = re.match(r"^-\s+\*\*\w+ (\d{2})\.(\d{2})\.(\d{4}), [\d:]+ Uhr · (.+?) – (.+?) \d+:\d+[^*]*\*\*(.*)$", z)
        if not m: continue
        datum = f"{m[3]}-{m[2]}-{m[1]}"
        for t in re.finditer(r"(\d{1,3}(?:\+\d)?)\.\s+(?:([A-ZÄÖÜ][^·\d]*?)\s+)?(\d+:\d+)", m[6]):
            name = (t[2] or "").strip()
            out["tor"].append((datum, m[4].strip(), m[5].strip(), t[1], t[3], name, personen.get(name.lower())))
    # Kader der Vereine aus dem Tal (Vereinsbücher) als Mitgliedschaft mit Position
    try:
        sys.path.insert(0, HIER); import ligen
        for key, verein in ligen.TAL.items():
            v = vereine.get(verein.lower())
            for name, pos in ligen.kader(key):
                p = personen.get(name.lower())
                if p and v: bez.append((p, "spielt_fuer", v, f"Kader {key}: {pos}"))
    except Exception:
        pass
    return out


def spiele(verein=None, bis=None, seit=None, person=None):
    """Spiele (eines Vereins) nach Datum: [(datum, zeit, liga, heim, gast, tore_heim, tore_gast, vermerk, [Torschützen])]."""
    db = verbindung(); out = []
    for liga, st, d, z, h, g, x, y, v in db.execute("select * from spiel order by datum, zeit"):
        if verein and verein.lower() not in (h or "").lower() and verein.lower() not in (g or "").lower(): continue
        if bis and d > bis: continue
        if seit and d < seit: continue
        tore = [f"{m}. {n or '–'} {st_}" for m, st_, n in db.execute("select minute, stand, schuetze from tor where datum=? and heim=? and gast=?", (d, h, g))]
        if person and not any(person.lower() in t.lower() for t in tore): continue
        out.append((d, z, liga, h, g, x, y, v, tore))
    return out


def _jahre(t):
    """„1253“, „um 1100“, „1914–1918“, „ab ca. 3500 v. Chr.“, „vor ca. 20.000 Jahren“ → (von, bis) als Jahreszahlen oder None."""
    t = t.replace(".", "") if "Mio" not in t and "Jahren" not in t else t
    m = re.search(r"vor ca\. ([\d.,]+)\s*(Mio\. )?Jahren", t)
    if m:
        n = float(m[1].replace(".", "").replace(",", ".")) * (1e6 if m[2] else 1); return (int(BEZUGSJAHR - n), int(BEZUGSJAHR - n))
    vchr = "v Chr" in t.replace(".", "")
    z = [int(x) for x in re.findall(r"\d{1,4}", t)]
    if not z: return None
    if vchr: z = [-x for x in z]
    return (min(z), max(z))


def zeitleiste_lesen(ding, aliase, eig, bez, dinge, K):
    namen = sorted(((a_, i) for a_, i in aliase if len(a_) >= 6 and not i.startswith(("F2-T", "F2-A", "F2-C", "F2-NA", "F2-K"))
                    and not re.fullmatch(r"(fb|st|dk)-[a-z]*-?\d+", a_)), key=lambda x: (-len(x[0]), x))
    drin = False
    for z in _lies(os.path.join(B, "Geschichtsbuch.md")).split("\n"):
        if z.startswith("## "): drin = z.startswith("## Zeitleiste"); continue
        if not (drin and z.startswith("| ")): continue
        c = _zellen(z)
        if len(c) < 2 or c[0] == "Zeit" or set(z.replace("|", "").strip()) <= set("-: "): continue
        zeit = c[0].replace("**", "").strip(); text = c[1].strip()
        j = _jahre(zeit)
        i = K.hole("F2-H", f"{zeit}|{text[:60]}")
        ding(i, "zeitleiste", text[:200], "Geschichtsbuch")
        eig.extend(((i, "zeit", zeit), (i, "quelle", "Geschichtsbuch#Zeitleiste")))
        if j: eig.extend(((i, "jahr_von", str(j[0])), (i, "jahr_bis", str(j[1]))))
        kl = re.sub(r"\*\*|\[\[|\]\]", "", text).lower(); belegt = []
        for a_, d in namen:
            k = kl.find(a_)
            if k >= 0 and not any(x <= k < y for x, y in belegt) and re.search(r"(?<![\w])" + re.escape(a_) + r"(?![\w])", kl):
                belegt.append((k, k + len(a_))); bez.append((i, "betrifft", d, "Geschichtsbuch#Zeitleiste"))


ARTEN = ("kanon", "entwurf", "register", "arbeit", "abgeleitet", "vorbild", "leitfaden")


def dokumente_lesen():
    """Jedes Dokument der Welt mit seiner Dokumentart (Simon, 24.12.2026): Markdown mit der Eigenschaft `dokumentart`,
    die Pläne (Skripte und Grafiken in Plaene/) nach Regelbuch Abschnitt 4 als kanon über den Ordner, Markdown in Werkzeuge/
    ohne Eigenschaft (Anleitungen, Testfälle, Prüfberichte) als arbeit über den Ordner."""
    out = []
    for wurzel, ordner, dateien in sorted(os.walk(WELT)):
        rel = os.path.relpath(wurzel, WELT); oben = rel.split(os.sep)[0] if rel != "." else ""
        if oben.startswith("."): continue
        for f in sorted(dateien):
            p = os.path.join(rel, f) if rel != "." else f
            if f.endswith(".md"):
                da = _frontmatter(_lies_roh(os.path.join(wurzel, f))).get("dokumentart")
                if not da and oben == "Werkzeuge": out.append((p.replace(os.sep, "/"), f[:-3], oben, "arbeit", "ordner")); continue   # Anleitungen, Testfälle, Prüfberichte
                out.append((p.replace(os.sep, "/"), f[:-3], oben, da, "eigenschaft" if da else "fehlt"))
            elif oben == "Plaene" and f.endswith((".py", ".svg", ".png")):
                out.append((p.replace(os.sep, "/"), os.path.splitext(f)[0], oben, "kanon", "ordner"))
    return out


def dokumentart(name):
    """Dokumentart eines Dokuments nach Name oder Pfad, z. B. dokumentart("Zahlenregister") → "register"."""
    r = verbindung().execute("select dokumentart from dokument where name=? or pfad=? or pfad like ?", (name, name, "%/" + name)).fetchone()
    return r[0] if r else None


def raeume_lesen(ding, aliase, eig, bez, dinge, K):
    ziele = {a_: i for a_, i in aliase if not i.startswith(("F2-P", "F2-T", "F2-C", "F2-NA", "F2-K"))}
    for datei in sorted(glob.glob(os.path.join(B, "Hausbuch_*.md")) + sorted(glob.glob(os.path.join(B, "Wohnungsbuch_*.md")))):
        text = _lies(datei); band = os.path.basename(datei)[:-3]
        titel = re.sub(r"^#\s*(Hausbuch|Wohnungsbuch)\s*", "", next((z for z in text.split("\n") if z.startswith("# ")), "")).split(",")[0].strip()
        haus = ziele.get(titel.lower())
        bereich = ""; kap = ""; gesehen = set(); tabelle = []   # tabelle: Räume der Flächentabellen (Kapitel 3)
        def raum(name, fl, ber, besch=""):
            i = K.hole("F2-R", f"{band}|{ber}|{name}")
            ding(i, "raum", f"{name} ({titel})", band); gesehen.add(name.lower())
            eig.extend(((i, "flaeche", fl), (i, "bereich", ber), (i, "beschreibung", besch[:500]), (i, "quelle", f"{band}#{ber}")))
            for e in dict.fromkeys(re.findall(r"\*\*([^*]{2,40})\*\*", besch)): eig.append((i, "einrichtung", e))
            if haus: bez.append((i, "liegt_in", haus, band))
        for z in text.split("\n"):
            h = re.match(r"^###\s+(.+?)\s*$", z)
            if h: bereich = h[1]; continue
            if z.startswith("## "): bereich = ""; kap = z; continue
            # „**Diele, 12,0 m².**“ und „**Flur, 10,1 m²** (15,2 m² Grundfläche).“ (Simon, 24.12.2026: Befundliste Pläne)
            m = re.match(r"^\*\*([A-ZÄÖÜ][^*,]{2,60}), (?:je )?([\d.,]+) m²\.?\*\*\s*(.*)$", z)
            if m:
                for n_ in re.split(r"\s+und\s+", m[1]) if " je " in z[:len(m[1]) + 12] else [m[1]]:
                    raum(n_.strip(), m[2], bereich, m[3])
                continue
            # Flächentabellen in Kapitel 3: „| Hauswirtschaftsraum | 11,2 m² | …“; Raum ohne eigenen Absatz (Groppenstraße 14)
            if z.startswith("| ") and kap.startswith(("## 3", "## 4", "## 5", "## 6")):
                c_ = [x.strip() for x in z.strip().strip("|").split("|")]
                n_ = re.sub(r"\s*\(.*?\)\s*$", "", re.sub(r"^\*[^*]+:\*\s*", "", c_[0])) if c_ else ""
                fm = re.match(r"^([\d.,]+) m²", c_[1]) if len(c_) >= 2 else None
                if fm and n_ and not c_[0].startswith("**") and n_ != "Raum" and "," not in n_ and n_[0].isupper():
                    tabelle.append((n_, fm[1], bereich or kap[3:].strip()))
        for n_, fl, ber in tabelle:
            if n_.lower() not in gesehen: raum(n_, fl, ber)


def plan_raeume_lesen(ding, eig, bez, dinge, K):
    """Räume der Detailserien in Bauwerksbüchern (Burg) aus den Plänen (planraeume.json; Simon, 25.12.2026): das Buch nennt
    die Räume nur im Text und in Koordinatentabellen, maßgeblich ist der Plan (Leitfaden Pläne, Abschnitt 8). Als
    „Raum (Gebäude, Bauwerk)“ mit Fläche aus der Geometrie, Gebäude und Geschoss, liegt_in dem Bauwerk; Quelle „plan:…“,
    damit die Prüfung der Pläne (Teil 9) sie nicht als Räume des Buchs zählt."""
    pr = os.path.join(HIER, "planraeume.json")
    if not os.path.exists(pr): return
    zaehl = {}
    for r in json.load(open(pr, encoding="utf-8"))["raeume"]:
        band = r.get("band") or ""
        if not band.startswith("Bauwerksbuch_"): continue
        kopf = _lies(os.path.join(B, band + ".md"))[:4000]
        st = re.search(r"\bST-\d+\b", kopf); st = st[0] if st and st[0] in dinge else None
        bau = re.sub(r"\s*\(.*\)$", "", dinge[st][2]) if st else band.split("_", 1)[1]
        k_ = (band, r["gebaeude"], r["geschoss"], r["raum"]); zaehl[k_] = zaehl.get(k_, 0) + 1
        i = K.hole("F2-R", "plan|" + "|".join(str(x) for x in k_) + (f"|{zaehl[k_]}" if zaehl[k_] > 1 else ""))
        ding(i, "raum", f"{r['raum']} ({r['gebaeude']}, {bau})", band)
        eig.extend(((i, "flaeche", f"{r['flaeche']:.1f}".replace(".", ",")), (i, "bereich", f"{r['gebaeude']} · {r['geschoss']}"),
                    (i, "gebaeude", r["gebaeude"]), (i, "geschoss", r["geschoss"]), (i, "quelle", f"plan:{r['plan']}")))
        if st: bez.append((i, "liegt_in", st, band))


def gf_raeume_lesen(ding, aliase, eig, bez, dinge, K):
    """Räume aus den Raumtabellen des Gebäudeführers („| Raum | Lage | …“) als „Raum (Gebäude)“, liegt_in dem Gebäude.
    Den kurzen Namen bekommt ein Raum nur, wenn er aus mehreren Wörtern besteht, nur in einem Gebäude vorkommt und
    auch außerhalb des Gebäudeführers genannt ist („Café de la Gare“); „Halle“ oder „Bar“ bleiben ohne kurzen Namen."""
    datei = os.path.join(B, "Gebaeudefuehrer.md"); text = _lies(datei)
    if not text: return
    rest = " ".join(_lies(f) for f in sorted(glob.glob(os.path.join(B, "*.md"))) if not f.endswith("Gebaeudefuehrer.md"))
    rest += " ".join(_lies(f) for f in sorted(glob.glob(os.path.join(WELT, "Geschichten", "*", "*.md"))))
    st = titel = None; in_t = False; zeilen = []
    for z in text.split("\n"):
        h = re.match(r"^#+ (ST-\d+) · (.+?) ·", z)
        if h: st, titel = h[1], h[2].strip(); in_t = False; continue
        if re.match(r"^\| Raum \|", z): in_t = True; continue
        if in_t and z.startswith("|"):
            c = [x.strip() for x in z.strip().strip("|").split("|")]
            if c[0].startswith("---") or not st: continue
            zeilen.append((st, titel, re.sub(r"\*\*", "", c[0]).strip(), c))
        else: in_t = False
    wo = {}
    for st, _, n, _ in zeilen: wo.setdefault(n, set()).add(st)
    vorhanden = {a for a, _ in aliase}
    for st, titel, n, c in zeilen:
        if st not in dinge or not n: continue
        i = K.hole("F2-R", f"Gebaeudefuehrer|{st}|{n}")
        ding(i, "raum", f"{n} ({titel})", "Gebaeudefuehrer")
        eig.extend(((i, "lage_im_haus", c[1] if len(c) > 1 else ""), (i, "masse", c[2] if len(c) > 2 else ""),
                    (i, "beschreibung", c[-1][:500]), (i, "quelle", f"Gebaeudefuehrer#{st}")))
        bez.append((i, "liegt_in", st, "Gebaeudefuehrer"))
        if (len(n.split()) >= 2 and len(wo[n]) == 1 and n.lower() not in vorhanden
                and re.search(r"(?<![\w])" + re.escape(n) + r"(?![\w])", rest)):
            aliase.append((n.lower(), i)); vorhanden.add(n.lower())


# Namen, die in Geschichte und Bänden für ein Ding stehen, das die Bände anders oder gar nicht als eigenes Ding führen.
# Jede Zeile mit ihrer Fundstelle; Werkzeugdaten, kein Kanon.
NACHTRAG = [
    # (Schlüssel, Art, Name, weitere Namen, liegt_in, adresse, Fundstelle)
    ("ST-42", None, None, ["Hauptwache"], None, None, "Organisationsband_Feuerwehr#Standorte"),
    ("MVZ", "bauwerk", "Medizinisches Versorgungszentrum", ["Versorgungszentrum", "MVZ"], "Kirchacker", "Aubry-Ring",
     "Viertelband_Kirchacker"),
    ("Praxis Côté", "betrieb", "Praxis Dr. Côté", ["Hausarztpraxis Dr. Valérie Côté", "Praxis von Dr. Côté"],
     "Medizinisches Versorgungszentrum", None, "Themenband_Gesundheitsversorgung"),
]


def praxen_verknuepfen(dinge, bez):
    """„Praxis von Dr. Côté“ im Personeneintrag → arbeitet_bei, „ihre Praxis“ bei der Ärztin selbst → fuehrt (25.12.2026)."""
    personen = {n.lower(): i for i, (_, art, n, _) in dinge.items() if art == "person" and n}
    personen.update({re.sub(r"^(dr|prof)\. ", "", k): v for k, v in list(personen.items())})
    eintrag = re.compile(r"^\s*[-|]?\s*\*\*([^*(]+?) \(\d+\),\s*([^*]+)\*\*")
    praxen = {re.sub(r"^praxis dr\. ", "", n.lower()): i for i, (_, art, n, _) in dinge.items() if art == "betrieb" and n.lower().startswith("praxis dr. ")}
    if praxen:
        for datei in sorted(glob.glob(os.path.join(B, "*.md"))):
            band = os.path.basename(datei)[:-3]
            for z in _lies(datei).split("\n"):
                e = eintrag.match(z)
                if not e: continue
                pi = personen.get(e[1].strip().lower())
                if not pi: continue
                nn = e[1].strip().split()[-1].lower()
                z = re.sub(r"\[\[[^\]]*\]\]", "", z)   # Verweise („Kurzprofile Praxis Dr. Côté“) zählen nicht
                for arzt, i in praxen.items():
                    if nn == arzt:   # die Ärztin selbst führt ihre Praxis
                        if re.search(r"(?i)\b(ihre|seine) (eigene )?praxis\b|\bihre eigene\b", z): bez.append((pi, "fuehrt", i, band))
                    elif re.search(r"(?i)praxis (?:von |bei )?dr\. " + re.escape(arzt), z):
                        bez.append((pi, "arbeitet_bei", i, band))
    inhaber = {(v, z) for v, a, z, q in bez if a == "fuehrt"}
    bez[:] = [b_ for b_ in bez if not (b_[1] == "arbeitet_bei" and (b_[0], b_[2]) in inhaber)]


# Verortung ohne Wohnort (Simon, 25.12.2026): „Wohnort keiner. Wer aber aus dem Tal kommt wird dort geführt wo seine Organisation
# im Tal ist. Wer nachweislich von außerhalb kommt (Fahrer von Teams mit Sitz außerhalb des Tals) kommt in die Kategorie
# ‚außerhalb des Tals‘.“ → Beziehung verortet_bei (Person → Bauwerk, Adresse, Viertel oder Dorf der Organisation), kein Wohnort.
TAL_ORTE = ("firbrook", "glenhaven", "neelville", "candlewick")
VERORT_KOPF = [   # (Band oder None, Muster in den Überschriften des Eintrags, Name des Orts) – Werkzeugdaten nach den Bänden
    (None, r"Hauptwache", "Feuerwache (Kirchacker)"), (None, r"Wache Nordwest", "Wache Nordwest (Klosterbrunn)"),
    (None, r"Außenposten Candlewick", "Candlewick"), (None, r"Agatha-MacCorquodale", "Agatha-MacCorquodale-Schulen"),
    (None, r"Isla-Hochschule", "Isla-Hochschule"), (None, r"Volkshochschule", "Volkshochschule (Neustadt)"),
    (None, r"Musikschule", "Musikschule (Neustadt)"), (None, r"Krankenhaus", "Krankenhaus (Klosterbrunn)"),
    (None, r"Bistum und die Kathedrale", "Kathedrale St. Nikolaus (Neustadt)"),
    (None, r"\bin Kirchacker\b", "Kirchacker"), (None, r"\bin Gartenfeld\b", "Gartenfeld"), (None, r"\bin Candlewick\b", "Candlewick"),
    (None, r"\bin Neelville\b", "Neelville"), (None, r"\bin Glenhaven\b", "Glenhaven"),
    ("Vereinsbuch_Handball", r"Die Männer", "Agatha-MacCorquodale-Schulen"), ("Vereinsbuch_Handball", r"", "Arena (Unterstadt)"),
    ("Vereinsbuch_Eishockey", r"", "Arena (Unterstadt)"), ("Vereinsbuch_Fussball", r"", "Stadion (Kirchacker)"),
    ("Themenband_Nahverkehr", r"Die Bahn", "Bahnhof mit Bahnhofsplatz (Gartenfeld)"), ("Themenband_Nahverkehr", r"Verkehrsbetriebe", "Am Betriebshof 5"),
    ("Organisationsband_Stadtwerke", r"", "Am Betriebshof 4"), ("Buch_der_Menschen_Firbrook", r"Bei den Stadtwerken", "Am Betriebshof 4"),
    ("Organisationsband_Bergbahnen", r"", "Seilbahn mit Tal-, Mittel- und Bergstation (Gebirge)"),
    ("Organisationsband_Bergwacht", r"", "Bergrettungswache (Firbrook)"), ("Organisationsband_Rettungsdienst", r"", "Rettungswache (Klosterbrunn)"),
    ("Organisationsband_Polizei", r"", "Polizeiinspektion"), ("Organisationsband_Stadtverwaltung", r"", "Rathaus (Neustadt)"),
    ("Organisationsband_Rennstrecke", r"", "Rennstrecke mit ihren Bauten (Tal)"), ("Organisationsband_Feuerwehr", r"", "Feuerwache (Kirchacker)"),
    ("Personenband_Feuerwehr", r"", "Feuerwache (Kirchacker)"),
]
VERORT_ORG = {   # Organisation → Ort im Tal, wenn die Überschrift nichts sagt
    "freiwillige feuerwehr der stadt": "Feuerwache (Kirchacker)", "rettungsdienst der stadt": "Rettungswache (Klosterbrunn)",
    "polizeiinspektion": "Polizeiinspektion", "stadtverwaltung firbrook": "Rathaus (Neustadt)", "firbrook athletic 1900": "Stadion (Kirchacker)",
    "firbrook hk": "Arena (Unterstadt)", "candlewick hc": "Arena (Unterstadt)", "stadtwerke": "Am Betriebshof 4",
    "bergwacht": "Bergrettungswache (Firbrook)", "firbrooker verkehrsbetriebe": "Am Betriebshof 5", "glenhaven ring gmbh": "Rennstrecke mit ihren Bauten (Tal)",
}


def verorten(dinge, aliase, eig, bez, startplatz=()):
    name_id = {}
    for i, (_, art, n, _) in dinge.items():
        if n: name_id.setdefault(n.lower(), i)
    def ort(n): return name_id.get(n.lower())
    hat = {v for v, a, z, q in bez if a in ("wohnt_in", "wohnt_in_viertel")}
    aussen = {i for i, k, w in eig if k == "wohnt_ausserhalb"}
    lebend = {i for i, k, w in eig if k in ("alter", "geburtsjahr")}
    sitz = {i: w for i, k, w in eig if k == "sitz"}
    team = {}
    for v, a, z, q in bez:
        if a in ("faehrt_fuer", "teamchef_von") and z in sitz: team.setdefault(v, z)
    orgs = {}
    for v, a, z, q in bez:
        if a in ("mitglied_von", "arbeitet_bei", "spielt_fuer", "fuehrt") and dinge.get(z, (0, ""))[1] in ("organisation", "betrieb", "verein"):
            orgs.setdefault(v, []).append(z)
    try:
        pj = json.load(open(os.path.join(HIER, "personen.json"), encoding="utf-8"))
    except Exception:
        pj = []
    eintraege = {}
    for p in pj: eintraege.setdefault(p.get("name", "").lower(), []).append(p)
    ort_text = {i: w for i, k, w in eig if k == "ort"}
    for i, (_, art, n, _) in sorted(dinge.items()):
        if art != "person" or i in hat or i in aussen or i not in lebend: continue
        # 1 · Teams und Privatfahrer der Starterfelder („Privatfahrerin, Hohenstein“): Ort außerhalb des Tals → außerhalb;
        #     im Tal → das Dorf; „Firbrook“ allein nennt kein Viertel und bleibt offen
        sp = next((r for r in startplatz if r[7] == i), None)
        if sp and i not in team and "," in (sp[4] or ""):
            s_ = sp[4].rsplit(",", 1)[1].strip()
            if not any(t in s_.lower() for t in TAL_ORTE):
                eig.append((i, "wohnt_ausserhalb", f"außerhalb des Tals ({sp[4]})")); continue
            z = ort(s_) if s_.lower() != "firbrook" else None
            if z: bez.append((i, "verortet_bei", z, f"Starterfelder ({sp[4]})")); continue
        if i in team:
            s_ = sitz[team[i]]
            if not any(t in s_.lower() for t in TAL_ORTE):
                eig.append((i, "wohnt_ausserhalb", f"außerhalb des Tals (Team mit Sitz in {s_})")); continue
            z = ort(s_.split(",")[0].strip()) if s_.split(",")[0].strip().lower() != "firbrook" else None
            if z: bez.append((i, "verortet_bei", z, f"Team {dinge[team[i]][2]}")); continue
        ziel = None; quelle = None
        # 2 · Überschriften des Eintrags („Hauptwache · erweiterter Kern“, „Die Gärtnerkirche in Gartenfeld“)
        for p in eintraege.get(n.lower(), []):
            kopf = " > ".join(p.get("kopf", [])[1:])
            for band, muster, zn in VERORT_KOPF:
                if band and p.get("band") != band: continue
                if muster and not re.search(muster, kopf): continue
                if not band and not muster: continue
                z = ort(zn)
                if z: ziel, quelle = z, f"{p.get('band')}#{(p.get('kopf') or [''])[-1]}"; break
            if ziel: break
            # Verein im Buch der kleinen Vereine oder Themenband: dessen Ort
            if not ziel and len(p.get("kopf", [])) > 2:
                v_ = ort(p["kopf"][-1])
                if v_ and v_ in ort_text:
                    for kand in sorted(name_id, key=len, reverse=True):
                        if len(kand) >= 5 and kand in ort_text[v_].lower() and dinge[name_id[kand]][1] in ("bauwerk", "viertel", "dorf", "zone", "adresse", "organisation", "betrieb"):
                            ziel, quelle = name_id[kand], f"{p.get('band')}#{p['kopf'][-1]}"; break
            if ziel: break
        # 2b · Überschrift ist selbst ein Bauwerk („Lager 9“ → „Lager 9 (Gartenfeld)“), oder die Rolle nennt Viertel oder Dorf
        #      („Lehrerin an der Grundschule Unterstadt“), oder ein Team trägt den Ort im Namen („Kirchacker Motorsport“)
        if not ziel:
            kurz = {re.sub(r"\s*\(.*\)$", "", n_).lower(): j for n_, j in name_id.items() if dinge[j][1] in ("bauwerk",)}
            for al, j in aliase:
                if j.startswith("ST-") and len(al) >= 6 and not al.startswith("st-"): kurz.setdefault(al, j)
            gebiet = {n_: j for n_, j in name_id.items() if dinge[j][1] in ("viertel", "dorf", "zone", "teilgebiet")}
            for p in eintraege.get(n.lower(), []):
                k_ = (p.get("kopf") or [""])[-1].lower()
                if k_ in kurz: ziel, quelle = kurz[k_], f"{p.get('band')}#{p['kopf'][-1]}"; break
                ro = (p.get("rolle") or "").lower()
                if p.get("art") == "zelle" and p.get("zeile"):   # Tabellenzelle („| **Vorsitz** | **Valerie Butler** (41), Bäuerin … im Vorland |“)
                    try: ro += " " + _lies(os.path.join(B, p["band"] + ".md")).split("\n")[p["zeile"] - 1].lower()
                    except Exception: pass
                for g_, j in sorted(list(kurz.items()) + list(gebiet.items()), key=lambda x: (-len(x[0]), x)):
                    if len(g_) >= 6 and re.search(r"(?<![\wäöüß])" + re.escape(g_) + r"(?![\wäöüß])", ro):
                        ziel, quelle = j, f"{p.get('band')} (Rolle)"; break
                if ziel: break
            if not ziel and i in team:
                for g_, j in gebiet.items():
                    if g_ in dinge[team[i]][2].lower(): ziel, quelle = j, f"Team {dinge[team[i]][2]}"; break
            if not ziel and any(r[7] == i for r in startplatz):
                tn = next(r[4] for r in startplatz if r[7] == i).lower()
                for g_, j in gebiet.items():
                    if g_ in tn: ziel, quelle = j, f"Starterfelder ({tn})"; break
        # 2c · Rolle nach Werkzeugregel (VERORT_ROLLE), Kirche „in Viertel“ aus einer Überschrift der Bände, oder der
        #      Abschnitt (bzw. ein Abschnitt, den die Rolle nennt) hat eine Zeile „| **Ort/Kirche/Sitz** | … (GF ST-28)“
        if not ziel:
            st_ab, in_ab = _verort_abschnitte(aliase)
            for p in eintraege.get(n.lower(), []):
                ro = (p.get("rolle") or "")
                for muster, zn in VERORT_ROLLE:
                    if re.search(muster, ro) and ort(zn): ziel, quelle = ort(zn), f"{p.get('band')} (Rolle)"; break
                if ziel: break
                for kn, zn in in_ab.items():
                    if kn in ro.lower() and ort(zn): ziel, quelle = ort(zn), f"{p.get('band')} (Rolle: {kn})"; break
                if ziel: break
                k_ = (p.get("kopf") or [""])[-1]
                if (p.get("band"), k_) in st_ab: ziel, quelle = st_ab[(p.get("band"), k_)], f"{p.get('band')}#{k_}"; break
                for (bd, kp), j in st_ab.items():
                    w_ = [w[:-2].lower() for w in re.findall(r"[A-Za-zÄÖÜäöüß]{5,}", re.sub(r"^[\d.]+ · ", "", kp))]
                    if w_ and all(w in ro.lower() for w in w_): ziel, quelle = j, f"{bd}#{kp} (Rolle)"; break
                if ziel: break
        # 3 · Organisation, Kita oder Betrieb mit Ort
        if not ziel:
            for o in orgs.get(i, []):
                zn = VERORT_ORG.get(dinge[o][2].lower())
                if zn and ort(zn): ziel, quelle = ort(zn), dinge[o][2]; break
                if dinge[o][1] in ("betrieb",) or o.startswith("ST-"): ziel, quelle = o, dinge[o][2]; break
        # 4 · Motorsport: Team mit Halle im Tal („Halle Am Sägewerk 13“), sonst die Rennstrecke, an der sie fahren
        if not ziel and (i in team or any(r[7] == i for r in startplatz) or any("Motorsport" in " ".join(p.get("kopf", [])) for p in eintraege.get(n.lower(), []))):
            tm = team.get(i)
            if not tm:   # Personal eines Teams unter dessen Überschrift („6.2 · FBM Racing, Firbrook“)
                for p in eintraege.get(n.lower(), []):
                    k_ = (p.get("kopf") or [""])[-1]
                    tm = next((j for j, (_, a_, nm, _) in sorted(dinge.items()) if a_ == "team" and nm and nm in k_), None)
                    if tm: break
            vs = next((w for j, k, w in eig if tm and j == tm and k == "vb_sitz"), "")
            m_ = re.search(r"([A-ZÄÖÜ][\wäöüß-]*(?: [\wäöüß-]+)*? \d+[a-z]?)\b", vs)
            if m_ and ort(m_[1]): ziel, quelle = ort(m_[1]), f"Team {dinge[tm][2]} ({vs})"
            elif "Gewerbegebiet an der Isabeaustraße" in vs and ort("Außengebiet Ost"): ziel, quelle = ort("Außengebiet Ost"), f"Team {dinge[tm][2]} ({vs})"
            elif ort("Rennstrecke mit ihren Bauten (Tal)"): ziel, quelle = ort("Rennstrecke mit ihren Bauten (Tal)"), "Starterfelder (Firbrook)"
        if ziel: bez.append((i, "verortet_bei", ziel, quelle))


VERORT_ROLLE = [   # Rolle → Ort (Werkzeugdaten nach den Bänden)
    (r"Pflegeschule|Pflegepädagog", "Krankenhaus (Klosterbrunn)"),       # Themenband Bildung: Pflegeschule am Krankenhaus
    (r"Kurdirekt", "Kurviertel (Klosterbrunn)"),                         # Themenband Gesundheitsversorgung 9
    (r"Schiedsm|Schiedsperson|Schiedsfrau", "Rathaus (Neustadt)"),        # Themenband Behörden 3: Sprechstunde im Rathaus
]
_VA = None


def _verort_abschnitte(aliase):
    """(Band, Überschrift) → Bauwerk aus „| **Ort/Kirche/Sitz** | … ST-28 …“; „Die Gärtnerkirche in Gartenfeld“ → {gärtnerkirche: Gartenfeld}."""
    global _VA
    if _VA is not None: return _VA
    al = {a: j for a, j in aliase}
    st, inn = {}, {}
    for datei in sorted(glob.glob(os.path.join(B, "*.md"))):
        band = os.path.basename(datei)[:-3]; kopf = None
        for z in _lies(datei).split("\n"):
            h = re.match(r"#{2,5} (.+)", z)
            if h:
                kopf = h[1].strip()
                m = re.match(r"(?:Die |Der |Das )?(.+?) in (Neustadt|Unterstadt|Gartenfeld|Kirchacker|Klosterbrunn|Fischerwiek|Glenhaven|Neelville|Candlewick)$", kopf)
                if m and len(m[1]) >= 6: inn.setdefault(m[1].lower(), m[2])
                continue
            if kopf and (band, kopf) not in st and re.match(r"\|\s*\*\*(Ort|Kirche|Sitz)\*\*\s*\|", z):
                m = re.search(r"\bST-(\d+)\b", z)
                if m and al.get(f"st-{m[1]}"): st[(band, kopf)] = al[f"st-{m[1]}"]
                else:   # ohne Kennung: ein Betrieb oder Bauwerk, das die Zeile nennt („Treffen im Gasthaus Zum Netz“)
                    for kand in sorted((a_ for a_ in al if len(a_) >= 8 and al[a_].startswith(("ST-", "F2-BT"))), key=lambda x: (-len(x), x)):
                        if kand in z.lower(): st[(band, kopf)] = al[kand]; break
    _VA = (st, inn)
    return _VA


def namen_nachtragen(ding, aliase, eig, bez, dinge, K):
    for schl, art, name, weitere, liegt, adresse, quelle in NACHTRAG:
        if art is None:
            i = schl
            if i not in dinge: continue
        else:
            i = K.hole(PRAEFIX[art], f"nachtrag|{schl}")
            ding(i, art, name, quelle.split("#")[0]); eig.append((i, "quelle", quelle))
        bekannt = {a for a, j in aliase if j == i}
        for w in weitere:
            if w.lower() not in bekannt: aliase.append((w.lower(), i))
        for art_, ziel in (("liegt_in", liegt), ("liegt_an", adresse)):
            if not ziel: continue
            z = next((j for a, j in aliase if a == ziel.lower() and j != i and not j.startswith(("F2-P", "F2-T"))), None)
            if z: bez.append((i, art_, z, quelle.split("#")[0]))


def zeitleiste(von=None, bis=None, name=None):
    db = verbindung(); ids = set(finde(name)) if name else None; out = []
    for i, text in db.execute("select id, name from ding where art='zeitleiste' order by rowid"):
        e = dict(db.execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('zeit','jahr_von','jahr_bis')", (i,)).fetchall())
        jv, jb = int(e.get("jahr_von", -10**9)), int(e.get("jahr_bis", 10**9))
        if von is not None and jb < von: continue
        if bis is not None and jv > bis: continue
        if ids is not None and not ids & {z for (z,) in db.execute("select zu from beziehung where von=? and art='betrifft'", (i,))}: continue
        out.append((e.get("zeit", ""), text))
    return out


KARTE = os.path.join(WELT, "Plaene", "Stadtplan.svg")


def _mitte(tag):
    t = re.search(r'translate\(([\d.]+)[ ,]+([\d.]+)\)', tag)   # gedrehte Beschriftung: x="0" y="0", Lage im transform
    if t: return float(t[1]), float(t[2])
    m = re.search(r'\bx="([\d.]+)"[^>]*\by="([\d.]+)"', tag)
    if m: return float(m[1]), float(m[2])
    m = re.search(r'\bcx="([\d.]+)"[^>]*\bcy="([\d.]+)"', tag)
    if m: return float(m[1]), float(m[2])
    d = re.search(r'\bd="([^"]+)"', tag) or re.search(r'\bpoints="([^"]+)"', tag)
    if d:
        z = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", d[1])[:400]]
        xs, ys = z[0::2], z[1::2]
        if xs and ys: return sum(xs) / len(xs), sum(ys) / len(ys)
    return None


PLATZWORT = {"Meister": 1, "Meisterin": 1, "Zweite": 2, "Zweiter": 2, "Dritte": 3, "Dritter": 3, "Vierte": 4, "Vierter": 4,
             "Fünfte": 5, "Fünfter": 5, "Sechste": 6, "Sechster": 6, "Siebte": 7, "Siebter": 7, "Achte": 8, "Achter": 8}


def motorsport_lesen(ding, aliase, eig, bez, dinge, K):
    """Starterfelder, Vereinsbuch Motorsport (Teams, Teamchefs), Rennkalender (Sitzungen), Motorsportchronik (Ergebnisse, Meister)."""
    out = {"startplatz": [], "rennsitzung": [], "rennergebnis": [], "saisonplatz": []}
    try:
        sys.path.insert(0, HIER); import motorsport as M, sport_gemeinsam as SG
    except Exception:
        return out
    personen = {a_: i for a_, i in aliase if i.startswith("F2-P") and " " in a_}
    teams = {}
    def team(name):
        kurz = name.split(",")[0].strip()
        if not kurz or kurz.lower().startswith("privatfahrer"): return None
        if kurz.lower() not in teams:
            i = K.hole("F2-TM", kurz); teams[kurz.lower()] = i
            ding(i, "team", kurz, "Starterfelder")
            if "," in name: eig.append((i, "sitz", name.split(",", 1)[1].strip()))
        return teams[kurz.lower()]
    F = M.felder()
    txt = _lies(os.path.join(B, "Starterfelder.md"))
    alter = {}
    for n, a_ in re.findall(r"\|\s*([A-ZÄÖÜÉÈÁÍÓÚ][^|(]+?)\s*\((\d{1,2})\)\s*\|", txt): alter[n.strip()] = int(a_)
    for serie, wagen in F.items():
        for w in wagen:
            ti = team(w["team"])
            if ti: eig.append((ti, "serie", serie))
            for f in [x.strip() for x in w["fahrer"].split(",") if x.strip()]:
                p = personen.get(f.lower())
                out["startplatz"].append((serie, w["nr"], w["wagen"], w["klasse"], w["team"], ti, f, p, alter.get(f)))
                if p and ti: bez.append((p, "faehrt_fuer", ti, f"Starterfelder {serie} #{w['nr']}"))
                if p: eig.append((p, "startnummer", f"{serie} #{w['nr']}"))
    # Vereinsbuch: Teams mit Teamchef, Startnummern und Fahrern
    vb = _lies(os.path.join(B, "Vereinsbuch_Motorsport.md"))
    for kopf, rumpf in re.findall(r"^### \d+\.\d+ · (.+?)\n(.*?)(?=^### |^## |\Z)", vb, re.M | re.S):
        felder = {}
        for z in rumpf.split("\n"):
            c_ = [x.strip() for x in _zellen(z)] if z.startswith("|") else []
            if len(c_) >= 2 and c_[0].startswith("**"): felder[c_[0].strip("* ")] = c_[1]
        chef = felder.get("Teamchefin") or felder.get("Teamchef")
        if not chef: continue
        ti = team(kopf)
        eig.append((ti, "quelle", "Vereinsbuch_Motorsport"))
        for k in ("Startnummern", "Fahrer", "Fahrerin", "Fahrerinnen", "Sitz", "Fahrzeuge"):
            if k in felder: eig.append((ti, "vb_" + k.lower(), felder[k]))
        for n in re.split(r",\s*|\s+und\s+", re.sub(r"\s*\(\d+\)", "", chef)):
            p = personen.get(n.strip().lower())
            if p: bez.append((p, "teamchef_von", ti, "Vereinsbuch_Motorsport"))
    # Sitzungen und Ergebnisse bis zur Zeit der Geschichte
    for s_ in M.sitzungen():
        out["rennsitzung"].append((s_["serie"], s_["lauf"], s_["name"], s_["beginn"].isoformat(" ", "minutes"), s_["ende"].isoformat(" ", "minutes"), s_["art"], s_["klasse"]))
    bis = SG.zeit_der_geschichte()
    if bis:
        alle, _ = M.rechnen(bis)
        for s_ in alle:
            if s_["ende"] > bis: continue
            platz = 0
            for w in s_["reihe"]:
                if not w["aus"]: platz += 1
                for f in [x.strip() for x in w["fahrer"].split(",") if x.strip()]:
                    out["rennergebnis"].append((s_["beginn"].isoformat(" ", "minutes"), s_["serie"], s_["lauf"], s_["name"], None if w["aus"] else platz,
                                                w.get("kp"), w["klasse"], w["nr"], f, personen.get(f.lower()), int(w["aus"])))
    # Meister der Vorsaison und Platzierte aus dem Tal
    chr_ = _lies(os.path.join(ERZ, "Motorsportchronik_Firbrook.md"))
    for jahr, rumpf in re.findall(r"^## Meister (\d{4})\n(.*?)(?=^## |\Z)", chr_, re.M | re.S):
        for z in rumpf.split("\n"):
            c_ = [x.strip() for x in _zellen(z)] if z.startswith("| ") and not z.startswith("| Serie") else []
            if len(c_) < 4: continue
            serie, wertung, name, tm = c_[0], c_[1], c_[2], c_[3]
            out["saisonplatz"].append((int(jahr), serie, wertung, 1, name, personen.get(name.lower()), tm))
            for n, w_ in re.findall(r"([A-ZÄÖÜÉ][\wäöüéëï'-]+ [A-ZÄÖÜÉ][\wäöüéëï'-]+) (" + "|".join(PLATZWORT) + r")\b", c_[4] if len(c_) > 4 else ""):
                out["saisonplatz"].append((int(jahr), serie, wertung, PLATZWORT[w_], n, personen.get(n.lower()), None))
    return out


AU_STOPP = set("""Element Dokument Kapitel Abschnitt Satzanfang Derselbe Gleiche Gleicher Echte Reale Namen Name Notizen Notiz
Geschichte Geschichten Stadt Zeile Zeilen Einzelhäuser Kanon Kanondokumente Auftraggeber Befund Prüfung Prüfskript Regel Realismus Welt
Bände Bänden Bandes Organisationen Mehrere Satz Sätze Häuser Stichwortnotizen Stichwortnotiz Gestaltung Bauwerke Personen Person
Gebäudeführer Bauwerksbuch Bauwerksbücher Bauwerksbüchern Vollprofil Vollprofile Vollprofilen Hausbuch Hausbücher Starterfelder Fuhrparkdokument
Organisationsband Viertelband Viertelbänden Themenband Absätze Absatz Zeitleisten Zeitleiste Kurzprofilbänden Netzen Register""".split())


KZ_STOPP = set("""rund etwa davon gesondert gezählt mit ohne außerhalb innerhalb im in am an der die das des dem den und oder je pro für bei nach vor über unter
zusammen gesamt insgesamt alle allen einsätze einsatz personen person stück jahr jahre jahr tage tag stunden stunde minuten anzahl zahl""".split())


def _zahl(t):
    m = re.search(r"(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?", t or "")
    return float(m[1].replace(".", "") + ("." + m[2] if m[2] else "")) if m else None


def kennzahlen_lesen():
    """Zahlenregister → [(nr, abschnitt, gegenstand, wert_text, wert, ungefähr, einheit, fundstelle, band, kern)]."""
    t = _lies(os.path.join(B, "Zahlenregister.md")); out = []
    kurz = {}
    m = re.search(r"Abkürzungen der Fundstellen:\*\*(.+)", t)
    if m:
        for k, v in re.findall(r"([A-Za-zÄÖÜäöü]+(?: [A-Za-zÄÖÜäöü]+)?) = ([^·]+)", m[1]): kurz[k.strip()] = v.strip(" .")
    baende = {os.path.basename(p)[:-3]: p for p in sorted(glob.glob(os.path.join(B, "*.md")))}
    def band(f):
        for k in sorted(kurz, key=len, reverse=True):
            if f.startswith(k + " ") or f == k:
                if k == "ZR": return "Zahlenregister"
                name = re.sub(r"_+", "_", kurz[k].replace(",", "").replace("-", "").replace(" ", "_").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")).lower()
                treffer = [b for b in baende if b.lower().replace("-", "") == name] or [b for b in baende if b.lower().startswith(name)]
                return treffer[0] if len(treffer) == 1 else kurz[k]
        w = f.split()[0] if f else ""
        return next((b for b in baende if b.startswith(w)), "") if w else ""
    abschnitt = ""; nr = 0
    for z in t.split("\n"):
        mm = re.match(r"^#{2,3} (.+)$", z)
        if mm: abschnitt = mm[1].strip(); continue
        if not z.startswith("| ") or re.match(r"^\| (Gegenstand|Angabe) \|", z): continue
        c_ = [x.strip() for x in _zellen(z)]
        if len(c_) < 4: continue
        geg, wert, einh, fund = (re.sub(r"\*\*", "", x) for x in c_[:4])
        teile_g = [x.strip() for x in re.split(r"\s*/\s*", geg.split(":", 1)[1])] if ":" in geg and " / " in geg else None
        teile_w = [x.strip() for x in wert.split(" / ")]
        teile_e = [x.strip() for x in einh.split(" / ")]
        if teile_g and len(teile_g) == len(teile_w):
            vorn = geg.split(":", 1)[0]
            paare = [(f"{vorn}: {g}", w, teile_e[k] if len(teile_e) == len(teile_w) else einh) for k, (g, w) in enumerate(zip(teile_g, teile_w))]
        else:
            paare = [(geg, wert, einh)]
        for g, w, e in paare:
            nr += 1
            kern = " ".join(x for x in re.findall(r"[A-Za-zÄÖÜäöüß][\wäöüß-]{3,}", re.sub(r"\([^)]*\)", "", g)) if x.lower() not in KZ_STOPP)
            out.append((nr, abschnitt, g, w, _zahl(w), int(bool(re.search(r"(?i)\b(rund|ca\.|etwa|gut|knapp|über|fast)\b", w))), e, fund, band(fund), kern))
    return out


def kennzahlen_pruefen():
    """Zahlenregister: Kürzel in den Fundstellen, die die Abkürzungsliste nicht führt; ausgeschriebene Bandnamen neben einem Kürzel."""
    t = _lies(os.path.join(B, "Zahlenregister.md")); out = []
    m = re.search(r"Abkürzungen der Fundstellen:\*\*(.+)", t)
    kurz = {k.strip(): v.strip(" .") for k, v in re.findall(r"([A-Za-zÄÖÜäöü]+(?: [A-Za-zÄÖÜäöü]+)?) = ([^·]+)", m[1])} if m else {}
    lang = {v.split()[-1].lower(): k for k, v in kurz.items()}
    gesehen = set()
    for f, g in verbindung().execute("select distinct fundstelle, gegenstand from kennzahl"):
        for teil in re.split(r",\s*|;\s*", f):
            mm = re.match(r"([A-Z][A-Za-zÄÖÜäöü]*(?: [A-Z][A-Za-zÄÖÜäöü]*)?)(?=\s|$)", teil.strip())
            if not mm: continue
            k = mm[1]
            if k in kurz or k.split()[0] in ("ST", "DK") or k in ("Gesellschaftsstruktur",) or k in gesehen: continue
            if k.split()[0] in ("OB", "TB") and len(k.split()) == 2 and len(k.split()[1]) > 4:
                gleich = next((kk for kk, v in kurz.items() if v.endswith(k.split()[1])), None)
                if gleich: out.append(f"Zahlenregister: Fundstelle „{k}“ ausgeschrieben, die Abkürzungsliste führt dafür „{gleich}“ ({g[:50]})"); gesehen.add(k)
                continue
            if re.fullmatch(r"[A-Z]{1,3}(?: [A-Z][A-Za-z]{0,3})?", k):
                out.append(f"Zahlenregister: Kürzel „{k}“ in der Fundstelle ({g[:50]}), fehlt in der Abkürzungsliste"); gesehen.add(k)
    return out


def kennzahl(wort):
    """Zahlen des Zahlenregisters, deren Gegenstand das Wort enthält: [(gegenstand, wert_text, einheit, fundstelle, band)]."""
    return [tuple(r) for r in verbindung().execute("select gegenstand, wert_text, einheit, fundstelle, band from kennzahl where lower(gegenstand) like ? order by nr",
                                                   (f"%{wort.lower()}%",))]


def ausnahmen_lesen(aliase, dinge):
    """Ausnahmenregister → [(nr, abschnitt, element, dokument, regel, grund, datum)] und [(nr, anker)].
    Anker: Namen von Dingen im Element (ab 5 Zeichen), Kennungen (ST-07, 1/44-1, #66), fett, kursiv oder in Anführung Gesetztes,
    großgeschriebene Wörter ab 6 Zeichen außer allgemeinen."""
    t = _lies(os.path.join(B, "Ausnahmenregister.md")); out, anker = [], []
    namen = sorted({a_ for a_, i in aliase if len(a_) >= 5 and dinge.get(i, (0, ""))[1] not in ("termin", "geschehen", "nachricht", "einsatz", "zeitleiste", "kleidung", "raum")
                    and not re.fullmatch(r"(fb|st|dk)-[a-z]*-?\d+", a_)}, key=len, reverse=True)
    abschnitt = ""; nr = 0
    pers_w = {w for a_, i in aliase if i.startswith("F2-P") for w in a_.split() if len(w) >= 3}
    for z in t.split("\n"):
        m = re.match(r"^## (.+)$", z)
        if m: abschnitt = m[1].strip(); continue
        if not z.startswith("| ") or z.startswith("| Element"): continue
        c_ = [x.strip() for x in _zellen(z)]
        if len(c_) < 5: continue
        nr += 1
        out.append((nr, abschnitt, *[re.sub(r"\*\*", "", x) for x in c_[:5]]))
        el = re.sub(r"\*\*", "", c_[0]); kl = el.lower(); a_ = {}
        woerter = set(re.findall(r"[\wäöüß'-]+", kl))
        for n in namen:
            if n.split()[0] in woerter and re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w])", kl): a_[n] = "name"
        for x in re.findall(r"\b(?:ST|DK)-\d+\b|\b\d/\d{2}-\d\b|#\d+", el) + re.findall(r"\b(?=[A-Z0-9]*[A-Z])[A-Z0-9]{3,}\b", el):
            a_[x.lower()] = "code"   # ST-07, 1/44-1, #66, WEC, HLF, 9X8
        for x in re.findall(r"[„*]([^“*]{3,40})[“*]", c_[0]):
            if len(x.strip()) >= 4: a_.setdefault(x.strip(" .").lower(), "wort")
        for w in re.findall(r"\b[A-ZÄÖÜ][\wäöüß'-]{5,}", el):   # Vor- und Nachnamen von Personen zählen als Name, nicht als Stichwort
            if w not in AU_STOPP: a_.setdefault(w.lower(), "name" if w.lower() in pers_w else "wort")
        for d_, mo, _j in re.findall(r"\b(\d{1,2})\. (" + "|".join(m_.capitalize() for m_ in _MONATE) + r")(?: (\d{4}))?", el):   # Daten als Kennung
            mn = [m_.capitalize() for m_ in _MONATE].index(mo) + 1
            a_[f"{int(d_)}. {mo.lower()}"] = "code"; a_[f"{int(d_):02d}.{mn:02d}"] = "code"
        for d_, mn, _j in re.findall(r"\b(\d{2})\.(\d{2})\.(\d{4})\b", el):
            a_[f"{d_}.{mn}"] = "code"; a_[f"{int(d_)}. {_MONATE[int(mn) - 1]}"] = "code"
        kp, st_ = re.findall(r"Kapitel (\d+)", c_[1]), re.findall(r"Strang (\d+)", c_[1])   # Ausnahmen in Geschichten
        for k_ in kp:
            if st_:   # Kapitel und Strang zusammen: deckt nur diesen Strang
                for s__ in st_: a_[f"kapitel {int(k_)}, strang {int(s__)}"] = "code"
            else: a_[f"kapitel {int(k_)}"] = "code"
        anker += [(nr, x, art) for x, art in sorted(a_.items())]
    # Allgemeine Wörter (in mindestens 15 % der Bände: Familie, Eltern, heute, Straße …) decken nichts
    texte = [_lies(f).lower() for f in sorted(glob.glob(os.path.join(B, "*.md")))]
    grenze = max(3, int(len(texte) * 0.15)); haeufig = {}
    for i, (nr, x, art) in enumerate(anker):
        if art != "wort": continue
        if x not in haeufig:
            muster = re.compile(r"(?<![\w-])" + re.escape(x) + r"(?![\w])")
            haeufig[x] = sum(1 for t_ in texte if muster.search(t_)) >= grenze
        if haeufig[x]: anker[i] = (nr, x, "allgemein")
    return out, anker


def gedeckt(text):
    """Ausnahmen, die einen Befund oder Hinweis decken: [(nr, abschnitt, element)]. Gedeckt ist, was zwei Anker einer Zeile an
    verschiedenen Stellen nennt, davon mindestens ein Stichwort oder eine Kennung (ST-07, 1/44-1, WEC); Namen allein reichen nicht.
    Allgemeine Wörter (in mindestens 15 % der Bände: Familie, Eltern, heute …) zählen gar nicht."""
    db = verbindung(); kl = text.lower(); treffer = {}
    for nr, a_, art in db.execute("select nr, anker, art from ausnahme_anker where art != 'allgemein'"):
        m = re.search(r"(?<![\w-])" + re.escape(a_) + r"(?![\w])", kl)
        if m: treffer.setdefault(nr, []).append((m.start(), m.end(), art))
    out = []
    for nr, spans in treffer.items():
        spans = [s_ for s_ in spans if not any(o[0] <= s_[0] and s_[1] <= o[1] and o != s_ for o in spans)]   # „Bartel“ in „Simon Bartel“ zählt nicht extra
        if len(spans) >= 2 and any(art != "name" for *_, art in spans):
            r = db.execute("select abschnitt, element from ausnahme where nr=?", (nr,)).fetchone()
            out.append((nr, r[0], r[1]))
    return out


def ausnahmen_pruefen():
    """Ausnahmenregister selbst: genannte Dateien vorhanden, Datum lesbar, Element doppelt."""
    db = verbindung(); out = []; vault = os.path.dirname(os.path.dirname(WELT))
    dateien = {os.path.basename(p) for p in sorted(glob.glob(os.path.join(vault, "**", "*.*"), recursive=True)) if "/Backup/" not in p}
    gesehen = {}
    for nr, ab, el, dok, regel, grund, datum in db.execute("select * from ausnahme"):
        for d in re.findall(r"`([^`]+\.(?:md|py|svg))`", dok + " " + regel):
            if "*" in d: continue
            if os.path.basename(d) not in dateien: out.append(f"Ausnahmenregister {ab}: „{el[:60]}“ nennt `{d}`, die Datei gibt es nicht")
        if not re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", datum.strip()): out.append(f"Ausnahmenregister {ab}: „{el[:60]}“ ohne lesbares Datum („{datum[:20]}“)")
        k = re.sub(r"\W+", " ", el.lower()).strip()
        if k in gesehen: out.append(f"Ausnahmenregister: „{el[:60]}“ doppelt ({gesehen[k]} und {ab})")
        gesehen[k] = ab
    return out


BAUSTOFFE = ["Kalkstein", "Sandstein", "Granit", "Backstein", "Klinker", "Bruchstein", "Feldstein", "Basalt", "Marmor", "Tuff", "Beton",
             "Fachwerk", "Schiefer", "Tonziegel", "Kupfer", "Zink", "Reet", "Schindel", "Lärche", "Blockbau", "Naturstein"]
DACHFORM = ["Satteldach", "Walmdach", "Krüppelwalmdach", "Mansarddach", "Mansardwalmdach", "Flachdach", "Pultdach", "Zeltdach", "Kuppel",
            "Tonnendach", "Haube", "Turmhelm", "Staffelgiebel", "Treppengiebel"]
ZAHLWORT = {"ein": 1, "eins": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10, "elf": 11, "zwölf": 12}


def bauform_lesen(aliase, eig, dinge):
    """Je Bauwerk des Gebäudeführers: gf_von/gf_bis (Zeilen), baujahre, baustil, lage_text (Kopfzeile), material, dach, geschosse (von–bis);
    je Haus mit eigenem Absatz („**Hauptplatz 6.** Ein Haus der Weserrenaissance.“) baustil an der Adresse."""
    t = _lies(os.path.join(B, "Gebaeudefuehrer.md")).split("\n")
    adr = {a_: i for a_, i in aliase if i.startswith("F2-A")}
    kopf = [(n, m[1]) for n, z in enumerate(t) for m in [re.match(r"^### ((?:ST|DK)-\d+|F2-B-\d+) · ", z)] if m]
    ende = [n for n, z in enumerate(t) if re.match(r"^#{2,3} ", z)] + [len(t)]
    for n, st in kopf:
        if st not in dinge: continue
        bis = next(e for e in ende if e > n)
        teil = t[n:bis]; text = "\n".join(teil)
        eig.extend(((st, "gf_von", str(n + 1)), (st, "gf_bis", str(bis))))
        kz = next((z for z in teil[1:6] if z.startswith("*") and not z.startswith("**")), "")
        if kz:
            stuecke = [x.strip(" *") for x in kz.strip("*").split(" · ")]
            if stuecke: eig.append((st, "baujahre", stuecke[0].replace("Baujahre ", "").replace("Baujahr ", "")))
            if len(stuecke) > 1: eig.append((st, "baustil", stuecke[1]))
            if len(stuecke) > 2: eig.append((st, "lage_text", stuecke[2]))
        roh = re.sub(r"(?i)lärchen(?:gold|zweig)\w*|(?:ahorn|pappel) und lärche|zweige von lärche", "", text)   # Schmuckmotive sind kein Baustoff
        for w in BAUSTOFFE:
            if re.search(r"(?i)" + w.lower(), roh): eig.append((st, "material", w))
        dz = "\n".join(z for z in teil if re.match(r"^(?:- )?\*\*Dach[.:]\*\*", z)).replace("dächer", "dach").replace("Dächer", "Dach")
        if not any(w.lower() in dz.lower() for w in DACHFORM): dz = text   # ohne eigene Dachzeile der ganze Eintrag
        for w in DACHFORM:
            if re.search(r"(?i)" + w.lower(), dz): eig.append((st, "dach", w))
        werte = []
        for m in re.finditer(r"\|\s*Geschosse\s*\|\s*\**(\d+)(?:\s*[–-]\s*(\d+))?", text): werte += [int(m[1]), int(m[2] or m[1])]
        for m in re.finditer(r"(?i)\b(\d+|" + "|".join(ZAHLWORT) + r")\s*(?:Geschosse|Vollgeschosse|Stockwerke)\b|\b(" + "|".join(ZAHLWORT) + r")geschossig", text):
            w = (m[1] or m[2]).lower(); werte.append(int(w) if w.isdigit() else ZAHLWORT[w])
        if werte: eig.append((st, "geschosse", f"{min(werte)}–{max(werte)}" if min(werte) != max(werte) else str(min(werte))))
        stile = [x.strip() for x in re.split(r",| und |;", kz.strip("*").split(" · ")[1])] if kz and " · " in kz else []
        for m in re.finditer(r"^\*\*([A-ZÄÖÜ][^*]*? \d{1,3}[a-z]?)\.\*\*\s*(.+)$", text, re.M):
            a_ = adr.get(m[1].lower())
            if not a_: continue
            stil = next((x for x in sorted(stile, key=len, reverse=True) if x and x.lower() in m[2].lower()), None)
            if stil: eig.append((a_, "baustil", stil))
            eig.extend(((a_, "gf_absatz", m[2][:400]), (a_, "gf_bauwerk", st)))


def umfeld_text(name, breite=1):
    """Sätze aller Bände, die den Namen nennen, mit je einem Satz davor und danach (für Orte ohne eigenen Abschnitt)."""
    db = verbindung(); out = []; n = name.lower()
    for (text,) in db.execute("select text from abschnitt where lower(text) like ?", (f"%{n}%",)):
        s_ = re.split(r"(?<=[.!?|])\s+", text)
        for k, x in enumerate(s_):
            if n in x.lower(): out.append(" ".join(s_[max(0, k - breite):k + breite + 1]))
    return "\n".join(out)


def bautext(i):
    """Kanontext zur Gestalt eines Bauwerks oder einer Adresse: Abschnitt im Gebäudeführer, eigenes Bauwerksbuch, Hausbuch der Adresse."""
    db = verbindung(); out = []
    st = i
    if i.startswith("F2-A"):
        r = db.execute("select wert from eigenschaft where id=? and schluessel='gf_bauwerk'", (i,)).fetchone()
        g = db.execute("select von from beziehung where zu=? and art='hat_adresse'", (i,)).fetchone()
        st = (r and r[0]) or (g and g[0]) or i
    w = dict(db.execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('gf_von','gf_bis')", (st,)).fetchall())
    if w:
        z = _lies(os.path.join(B, "Gebaeudefuehrer.md")).split("\n"); out.append("\n".join(z[int(w["gf_von"]) - 1:int(w["gf_bis"])]))
    for (q,) in db.execute("select wert from eigenschaft where id=? and schluessel='quelle' and wert like 'Bauwerksbuch%'", (st,)):
        out.append(_lies(os.path.join(B, q + ".md")))
    name = ding(i)["name"] if ding(i) else ""
    hb = os.path.join(B, "Hausbuch_" + re.sub(r"[^\w]+", "_", name.replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")).strip("_") + ".md")
    if os.path.exists(hb): out.append(_lies(hb))
    return "\n".join(out)


def marker():
    """Marker der Mundart aus dem Projektblatt Dialog, Abschnitt 1.2, Tabelle „| Hochdeutsch | Mundart | … |“: das fette Wort der
    zweiten Spalte, ohne Fragezeichen (Simon, 24.12.2026: aus dem Projektblatt lesen statt fest im Werkzeug)."""
    global _MARKER
    if _MARKER is not None: return _MARKER
    _MARKER = []; drin = False
    for z in _lies(os.path.join(ERZ, "Projektblatt_Dialog_Firbrook.md")).split("\n"):
        if re.match(r"^\|\s*Hochdeutsch\s*\|\s*Mundart\s*\|", z): drin = True; continue
        if not z.startswith("|"):
            if drin and z.strip(): break
            continue
        if not drin or z.startswith("|---"): continue
        c = _zellen(z)
        m = re.search(r"\*\*([^*]+)\*\*", c[1]) if len(c) > 1 else None
        if m: _MARKER.append(m[1].strip().rstrip("?").strip())
    return _MARKER
_MARKER = None


def profil_lesen(aliase, eig):
    """Vollprofile der sieben: Kapitel XI (Essen), XIII (Fortbewegung), XIV (Alltag), XV (Eigenheiten, Stimme) als Zeilen der Tabelle profil."""
    personen = {a_: i for a_, i in aliase if i.startswith("F2-P") and " " in a_}
    out = []
    for f in sorted(glob.glob(os.path.join(B, "Vollprofil_*.md"))):
        t = _lies(f); kopf = re.search(r"^# Vollprofil (.+)$", t, re.M)
        p = personen.get(kopf[1].strip().lower()) if kopf else None
        if not p: continue
        for kap, rumpf in re.findall(r"^### (XI|XIII|XIV|XV) · [^\n]*\n(.*?)(?=^### |^---|\Z)", t, re.M | re.S):
            gruppe = None
            for z in rumpf.split("\n"):
                z = z.strip()
                m = re.match(r"^\*\*([^*]+?)\.\*\*\s*(.+)$", z)
                if m: out.append((p, kap, m[1], m[2])); continue
                m = re.match(r"^\*\*([^*]+)\*\*$", z)
                if m: gruppe = m[1]; continue
                if z.startswith("- ") and gruppe: out.append((p, kap, gruppe, z[2:])); continue
                c_ = [x.strip() for x in _zellen(z)] if z.startswith("| **") else []
                if len(c_) >= 2: out.append((p, kap, c_[0].strip("* "), c_[1]))
        for _, kap, k, text in [r for r in out if r[0] == p]:
            if k == "Was nie":
                erst = re.sub(r"\([^)]*\)|„[^“]*“", "", text.split(".")[0])
                erst = re.sub(r"(?: lehnt (?:sie|er) ab)?, so \w+, dass .*$", "", erst)   # „… lehnt sie ab, so freundlich, dass …“: nur die Sache zählt
                for w in re.split(r",\s*|\s+und\s+", erst):
                    w = re.sub(r"\b(in keiner Form|im Kuchen|auch nicht.*)$", "", w.strip()).strip()
                    if w: eig.append((p, "nie", w))
            elif k in ("Was sie nicht tut", "Was er nicht tut"):
                for w in re.findall(r"\b(Fahrrad|Rad|Motorrad|Roller|E-Scooter|Ski|Snowboard)\b", text.split(".")[0]):
                    eig.append((p, "tut_nicht", w))
                eig.append((p, "tut_nicht_satz", text))
            elif k == "Trinken" and re.search(r"(?i)Kaffee,? schwarz|schwarze[nr]? Kaffee", text):
                eig.append((p, "kaffee", "schwarz"))
            elif k == "Referenzsatz":
                rest = text.split("—", 1)[1] if "—" in text else ""
                for mk in marker():
                    if re.search(r"(?<![\wäöüß])" + re.escape(mk) + r"(?![\wäöüß])", rest): eig.append((p, "marker", mk))
            elif k == "Sprachmuster":
                eig.append((p, "sprache", "Hochdeutsch ohne Dialekt" if re.search(r"Hochdeutsch, ohne Dialekt", text) else "Firbrooker Einschlag" if "Einschlag" in text else "offen"))
                if re.search(r"spricht es aber nicht|spricht es nicht", text): eig.append((p, "spricht_nicht", "Gälisch"))
    return out


def rennen(name=None, seit=None, bis=None):
    """Sitzungen am Ring nach Zeit, mit Ergebnis, wenn sie vor der Zeit der Geschichte liegen: [(beginn, serie, lauf, name, [Plätze])].
    name: Serie, Fahrer oder Team (Teilwort)."""
    db = verbindung(); out = []
    for serie, lauf, nm, b, e, art, kl in db.execute("select * from rennsitzung order by beginn"):
        if seit and b < seit: continue
        if bis and b > bis: continue
        erg = db.execute("select platz, kp, klasse, nr, fahrer, aus from rennergebnis where beginn=? and serie=? and name=? order by aus, platz", (b, serie, nm)).fetchall()
        if name:
            nl = name.lower()
            treffer = nl in serie.lower() or nl in lauf.lower() or any(nl in (f or "").lower() for *_, f, _a in erg) or \
                      db.execute("select 1 from startplatz where serie=? and (lower(fahrer) like ? or lower(team) like ?)", (serie, f"%{nl}%", f"%{nl}%")).fetchone()
            if not treffer: continue
        out.append((b, serie, lauf, nm, erg))
    return out


WMARKE = "<!-- ab hier erzeugt von Werkzeuge/wetter.py -->"


def _grad(t):
    m = re.search(r"([−-]?\d+(?:,\d+)?)\s*°", t or "")
    return float(m[1].replace("−", "-").replace(",", ".")) if m else None


def wetter_lesen():
    """Wetterchronik: je Tag Wetterwort, Tiefst- und Höchstwert, Niederschlag, Neuschnee, Schneehöhe Stadt und Vorland, Wind, Nebel;
    aus dem Kopf die Festlegungen aus der Geschichte."""
    t = _lies(os.path.join(ERZ, "Wetterchronik_Firbrook.md"))
    kopf, _, teil = t.partition(WMARKE)
    tage, fest = [], []
    for z in teil.split("\n"):
        if not z.startswith("| ") or z.startswith("| Datum"): continue
        c = [x.strip() for x in _zellen(z)]
        d = _datum(c[0]) if c else None
        if not d or len(c) < 8: continue
        tmin, tmax = (_grad(x) for x in c[2].split("/"))
        mm = float(re.sub(r"[^\d,]", "", c[3]).replace(",", ".") or 0)
        neu = int(re.sub(r"\D", "", c[4]) or 0)
        h = [int(x) for x in re.findall(r"\d+", c[5])] + [0, 0]
        nb = re.search(r"Nebel im Kessel bis (\d{1,2}:\d{2})", c[7])
        tage.append((d.isoformat(), c[1], tmin, tmax, mm, neu, h[0], h[1], c[6], nb[1] if nb else "", c[7]))
    for z in kopf.split("\n"):
        if not z.startswith("| ") or z.startswith("| Datum"): continue
        c = [x.strip() for x in _zellen(z)]
        d = _datum(c[0]) if c else None
        if d and len(c) >= 5: fest.append((d.isoformat(), c[1], c[2], c[3], re.sub(r"\s*\*\(Entwurf\)\*", "", c[4])))
    return tage, fest


TALBODEN = (5500, 18700, 4200, 19200)   # Natur- und Klimaband, Kapitel 2.1: Kartenblatt x 5,5–18,7 km, y 4,2–19,2 km; südlich davon das Vorland


def zone(ort):
    """Klimazone eines Orts nach seiner Lage auf dem Stadtplan: 'Stadt' (Talboden), 'Vorland' oder 'Gebirge'; ohne Lage 'Stadt'."""
    if not ort: return "Stadt"
    p = lage(ort.split(",")[0].strip()) or (lage(ort) if "," in ort else None)
    if not p: return "Stadt"
    x, y = p
    if y > TALBODEN[3]: return "Vorland"
    if not (TALBODEN[0] <= x <= TALBODEN[1] and TALBODEN[2] <= y): return "Gebirge"
    return "Stadt"


def wetter_am(tag, uhr=None, ort=None):
    """Wetter eines Tags (Datum oder 'JJJJ-MM-TT') aus der Wetterchronik, sonst aus wetter.py gerechnet (quelle 'gerechnet').
    Mit uhr (datetime.time oder 'H:MM') die Temperatur zu dieser Zeit nach dem Tagesgang von wetter.py; mit ort die Zone
    (Vorland ein bis zwei Grad wärmer, Schneehöhe Vorland, meist ohne Nebel)."""
    tag = tag if isinstance(tag, dt.date) else dt.date.fromisoformat(str(tag)[:10])
    r = verbindung().execute("select * from wetter where datum=?", (tag.isoformat(),)).fetchone()
    if r:
        d = dict(zip(["datum", "wort", "tmin", "tmax", "mm", "neu", "hoehe", "hoehe_v", "wind", "nebel_bis", "besonderes"], r)); d["quelle"] = "Wetterchronik"
    else:
        import wetter as W
        w = W.rechnen(tag)[-1]
        d = dict(datum=tag.isoformat(), wort=W.wetterwort(w), tmin=round(w["tmin"]), tmax=round(w["tmax"]), mm=w["mm"], neu=w["neu"],
                 hoehe=w["hoehe"], hoehe_v=w["hoehe_v"], wind=w["wind"], nebel_bis=w["nebel"], besonderes="", quelle="gerechnet (noch nicht in der Wetterchronik)")
    wo = d["wort"].lower()
    d["art"] = "Schneeregen" if "schneeregen" in wo else "Schnee" if "schnee" in wo else "Regen" if ("regen" in wo or "gewitter" in wo) else "trocken"
    d["wolken"] = "bedeckt" if d["art"] != "trocken" or "bedeckt" in wo else next((k for k in ("klar", "heiter", "wolkig") if k in wo), "bedeckt")
    d["foehn"] = "föhn" in wo or "Föhn" in (d["wind"] or ""); d["sturm"] = "Sturm" in (d["wind"] or "") or "Sturm" in (d["besonderes"] or "")
    d["zone"] = zone(ort) if ort else "Stadt"
    if d["zone"] == "Vorland":
        d["tmin"] += 1.5; d["tmax"] += 1.5; d["hoehe"] = d["hoehe_v"]; d["nebel_bis"] = ""
        d["neu"] = round(d["neu"] * (0.5 if (d["tmin"] + d["tmax"]) / 2 < 0.5 else 0.3))   # wie wetter.py: etwa halb so viel Neuschnee
    if uhr is not None:
        if isinstance(uhr, str): hh, mi = uhr.split(":"); uhr = dt.time(int(hh), int(mi))
        h = uhr.hour + uhr.minute / 60
        import math
        import wetter as W
        d["temp"] = round(d["tmin"] + (d["tmax"] - d["tmin"]) * W.tagesgang_anteil(tag, h), 1)
    return d


DORF_PLATZHALTER = {"Dorf im Vorland": "Neelville", "Dorf im Kessel": "Glenhaven", "Bergsiedlung": "Candlewick",
                    "Neelville": "Neelville", "Glenhaven": "Glenhaven", "Candlewick": "Candlewick"}


def karte_lesen(aliase, dinge):
    """Punkte für Dinge: Kennungen und Namen in den Kommentaren, Adressen in den Kommentaren, eindeutige Beschriftungen."""
    svg = _lies(KARTE)
    if not svg: return []
    namen = {}
    for a_, i in aliase:
        art = dinge.get(i, (0, ""))[1]
        if art in ("person", "termin", "geschehen", "nachricht", "einsatz", "fahrzeug", "") or len(a_) < 5: continue
        namen.setdefault(a_, set()).add(i)
    einzig = {a_: next(iter(ids)) for a_, ids in namen.items() if len(ids) == 1}
    # Straßennamen, die auch ein Sammeleintrag des Gebäudeführers tragen („Diviciacosstraße“ = Straße und Häuserzeile): die Straße
    strasse = {a_: [i for i in ids if dinge[i][1] in ("straße", "platz")][0] for a_, ids in namen.items()
               if len(ids) > 1 and len([i for i in ids if dinge[i][1] in ("straße", "platz")]) == 1}
    rx_adr = re.compile(r"\b([A-ZÄÖÜ][\wäöüß'-]*(?:straße|gasse|weg|ufer|platz|ring|kai|markt|steig|allee|zeile|stieg|reihe|graben|gang|wall)) (\d{1,3}[a-z]?)\b(?![,.]\d)(?!\s*(?:km|m\b|m²|ha|%))")
    out = []; beschr = {}
    for m in re.finditer(r"(<(?:path|rect|text|circle|ellipse|polygon|polyline|line)\b[^>]*>(?:([^<]{1,80})</text>)?)\s*(?:<!--\s*(.*?)\s*-->)?", svg):
        tag, label, kom = m[1], m[2], m[3]
        import html as _html
        label = _html.unescape(label) if label else label; kom = _html.unescape(kom) if kom else kom
        if not (label or kom): continue
        pt = _mitte(tag)
        if not pt: continue
        if kom:
            for st in set(re.findall(r"\b((?:ST|DK)-\d+)\b", kom)):
                if st in dinge: out.append((st, pt[0], pt[1], "Kommentar"))
            for am in rx_adr.finditer(kom):
                i = einzig.get(f"{am[1]} {am[2]}".lower())
                if i: out.append((i, pt[0], pt[1], "Adresse im Kommentar"))
            kl = kom.lower(); kopf = kl.split(":")[0].split(",")[0].strip()
            if kopf in einzig: out.append((einzig[kopf], pt[0], pt[1], "Kommentar"))
            else:
                k3 = re.sub(r"\s+\d+(?:[.,]\d+)?\s*m\b.*$|\s*\(.*$", "", kopf).strip()   # „Straße am Bahnhof 8 m (Süd)“
                if k3 in einzig or k3 in strasse: out.append((einzig.get(k3) or strasse[k3], pt[0], pt[1], "Kommentar"))
            if ":" in kl:   # „Hauptstraße der Altstadt 12 m: Diviciacosstraße (Südtor – Brücke – …)“
                k4 = re.split(r"\s*[(,]", kl.split(":", 1)[1].strip(), maxsplit=1)[0].strip()
                if (k4 in einzig or k4 in strasse) and k4 != kopf: out.append((einzig.get(k4) or strasse[k4], pt[0], pt[1], "Kommentar"))
            # Einrichtungen der Dörfer: „Feuerwehrhaus (1–2 Fahrzeuge) (Neelville)“ → „Feuerwehrhaus (Neelville)“; ältere Stände des
            # Stadtplans nannten die Dörfer mit Platzhaltern (Dorf im Vorland, Dorf im Kessel, Bergsiedlung)
            dm = re.search(r"\((Dorf im Vorland|Dorf im Kessel|Bergsiedlung|Neelville|Glenhaven|Candlewick)\)", kom)
            if dm:
                basis = re.split(r"\s*[(,:]", kom, maxsplit=1)[0].strip().lower()
                k2 = f"{basis} ({DORF_PLATZHALTER[dm[1]].lower()})"
                if k2 in einzig: out.append((einzig[k2], pt[0], pt[1], "Kommentar, Dorf"))
        if label:
            i = einzig.get(label.strip().lower())
            if i: out.append((i, pt[0], pt[1], "Beschriftung"))
            beschr.setdefault(label.strip().lower(), []).append(pt)
    # „Gervaiskai und Idriskai“: Mitte der beiden Beschriftungen
    hat = {o[0] for o in out}
    for a_, i in einzig.items():
        if i in hat or " und " not in a_: continue
        teile = [beschr.get(t_.strip()) for t_ in a_.split(" und ")]
        if all(teile):
            pts = [p_[0] for p_ in teile]
            out.append((i, sum(p_[0] for p_ in pts) / len(pts), sum(p_[1] for p_ in pts) / len(pts), "Beschriftungen")); hat.add(i)
    return out


def lage(name):
    """Mittelpunkt eines Dings auf dem Stadtplan (x, y) oder None; über Adresse oder liegt_an, wenn es selbst keinen Punkt hat."""
    db = verbindung()
    ids = finde(name) if not re.fullmatch(r"(F2-[A-Z]+-\d+|ST-\d+|DK-\d+)", name) else [name]
    for i in ids:
        for j in [i] + [z for (z,) in db.execute("select zu from beziehung where von=? and art in ('hat_adresse','wohnt_in','liegt_an')", (i,))]:
            p = db.execute("select avg(x), avg(y), count(*) from lage where id=?", (j,)).fetchone()
            if p and p[2]: return (p[0], p[1])
        # Räume und Betriebe ohne eigenen Punkt: der Punkt des Hauses, in dem sie liegen
        if (db.execute("select art from ding where id=?", (i,)).fetchone() or [""])[0] in ("raum", "betrieb"):
            for (j,) in db.execute("select zu from beziehung where von=? and art='liegt_in'", (i,)):
                p = lage(j) if j != i else None
                if p: return p
    return None


BETRAG = re.compile(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?)(?:\s*(?:bis|–|-)\s*(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?))?\s*(?:\*\*)?\s*(?:€|Euro\b)")
PREIS_STOPP = {"Gästekarte", "Kinder", "Erwachsene", "Monat", "Woche", "Stunde", "Stunden", "Person", "Personen", "brutto", "netto", "warm", "kalt"}
_PREISE = None


def _betrag(s):
    return float(s.replace(".", "").replace(",", "."))


def preise():
    """Preise der Bände: [(band, text, [beträge], {hauptwörter}, {dinge})]; je Satz oder Tabellenzeile mit Euro-Betrag."""
    global _PREISE
    if _PREISE is not None: return _PREISE
    _PREISE = []
    db = verbindung()
    def mit_haus(ids):   # Räume und Betriebe zählen auch für das Haus, in dem sie liegen
        return set(ids) | {z for i in ids for (z,) in db.execute("select zu from beziehung where von=? and art='liegt_in'", (i,))}
    for f in sorted(glob.glob(os.path.join(B, "*.md"))):
        band = os.path.basename(f)[:-3]
        haus = set()
        if band.startswith("Bauwerksbuch_"):
            haus = set(finde(band[len("Bauwerksbuch_"):].replace("_", " "))[:1])
        for z in _lies(f).split("\n"):
            h = re.match(r"^#{2,4} (ST-\d+|DK-\d+|DV-\d+|BS-\d+)\b", z)
            if h and band == "Gebaeudefuehrer": haus = {h[1]}; continue
            for s in (re.split(r"(?<=[.!?])\s+", z) if not z.startswith("|") else [z]):
                if not BETRAG.search(s): continue
                rein = re.sub(r"\*\*|\[\[[^|\]]*\||\]\]|\[\[", "", s)
                b_ = [_betrag(m[1]) for m in BETRAG.finditer(rein)] + [_betrag(m[2]) for m in BETRAG.finditer(rein) if m[2]]
                w = {x for x in re.findall(r"\b[A-ZÄÖÜ][a-zäöüß]{4,}", rein)} - PREIS_STOPP
                d = mit_haus({i for _, i in im_text(rein, ("bauwerk", "betrieb", "fest", "veranstaltung", "raum", "platz", "organisation", "verein"))}) | haus
                _PREISE.append((band, rein.strip(" |")[:240], b_, w, d))
    return _PREISE


FUNKRUF = re.compile(r"\b\d/\d{2}-\d\b")


def wehrfahrzeuge():
    """Fahrzeuge der Feuerwehr: {id: (funkrufname, typ, stellplatz)}."""
    db = verbindung(); out = {}
    for i, n in db.execute("select id, name from ding where art='fahrzeug'"):
        f = (db.execute("select wert from eigenschaft where id=? and schluessel='funkrufname'", (i,)).fetchone() or [""])[0]
        if FUNKRUF.fullmatch(f or ""):
            sp = (db.execute("select wert from eigenschaft where id=? and schluessel='stellplatz'", (i,)).fetchone() or [""])[0]
            out[i] = (f, n[len(f):].strip(), sp)
    return out


def einsaetze():
    """Einsätze der Einsatzchronik mit Zeitfenster: [(id, name, alarm, ende, funkrufnamen, einsatzort)]; ohne Ende 3 Stunden."""
    db = verbindung(); out = []
    for i, n in db.execute("select id, name from ding where art='einsatz'"):
        e = {k: v for k, v in db.execute("select schluessel, wert from eigenschaft where id=?", (i,))}
        if not re.match(r"\d{4}-\d\d-\d\d", e.get("datum", "")) or not re.match(r"\d{1,2}:\d\d", e.get("uhrzeit", "")): continue
        a = dt.datetime.fromisoformat(f"{e['datum']} {int(e['uhrzeit'].split(':')[0]):02d}:{e['uhrzeit'].split(':')[1]}")
        m = re.match(r"\s*(\d{1,2}):(\d\d)", e.get("ende", ""))
        z = a.replace(hour=int(m[1]), minute=int(m[2])) if m else a + dt.timedelta(hours=3)
        if z < a: z += dt.timedelta(days=1)
        fz = {(db.execute("select wert from eigenschaft where id=? and schluessel='funkrufname'", (f,)).fetchone() or [""])[0]
              for (f,) in db.execute("select von from beziehung where zu=? and art='rueckte_aus_zu'", (i,))}
        out.append((i, n, a, z, {x for x in fz if x}, e.get("einsatzort", "")))
    return out


def fahrzeug_status(zeit):
    """Wo die Fahrzeuge der Wehr zur Zeit sind: {id: (funkrufname, typ, status, einsatz)}; status „im Einsatz“ zwischen Alarm
    und Ende (Einsatzchronik), sonst „am Stellplatz“."""
    if isinstance(zeit, str): zeit = dt.datetime.fromisoformat(zeit)
    lauf = [e for e in einsaetze() if e[2] <= zeit < e[3]]
    out = {}
    for i, (f, typ, sp) in wehrfahrzeuge().items():
        e = next((x for x in lauf if f in x[4]), None)
        out[i] = (f, typ, "im Einsatz" if e else f"am Stellplatz ({sp})", e[1] if e else "")
    return out


def gelaeut(zeit, fenster=30):
    """Was die Kathedrale zwischen zeit−fenster und zeit+fenster Minuten läutet oder spielt (Bauwerksbuch Kathedrale,
    Läuteordnung und Glockenspiel; Messen aus dem Terminkalender): [(datetime, was)]. Auslegung des Werkzeugs: Angelus
    täglich 7, 12 und 18 Uhr; Stundenschlag der Nikolausglocke nach dem Nikolausruf zu jeder vollen Stunde."""
    if isinstance(zeit, str): zeit = dt.datetime.fromisoformat(zeit)
    von, bis = zeit - dt.timedelta(minutes=fenster), zeit + dt.timedelta(minutes=fenster)
    out = []; db = verbindung()
    tage = {von.date(), bis.date()}
    for d in sorted(tage):
        advent = _advent1(d.year) <= d <= dt.date(d.year, 12, 24)
        for h in range(24):
            t = dt.datetime.combine(d, dt.time(h))
            out.append((t, f"Nikolausruf und Stundenschlag ({h % 12 or 12} Schläge)"))
        for h in (7, 12, 18): out.append((dt.datetime.combine(d, dt.time(h)), "Angelus, vier Gebetsglocken im Nordturm"))
        out.append((dt.datetime.combine(d, dt.time(12)), "Glockenspiel: Lied nach dem Kirchenjahr"))
        if advent: out.append((dt.datetime.combine(d, dt.time(18)), "Glockenspiel: Weihnachtslieder, etwa 15 Minuten"))
        if (d.month, d.day) == (12, 25): out.append((dt.datetime.combine(d, dt.time(0)), "Heilige Nacht: alle 16 Glocken, zehn Minuten"))
        if (d.month, d.day) == (1, 1): out.append((dt.datetime.combine(d, dt.time(0)), "Neujahr: das ganze Hauptgeläut"))
        if (d.month, d.day) == (5, 9): out.append((dt.datetime.combine(d, dt.time(12)), "Grundsteintag: die Iantumaraglocke allein"))
        for n, u in db.execute("""select d.name, t.uhrzeit from termin_tag t join ding d on d.id=t.id where t.datum=? and t.ort like '%Kathedrale%'
                                  and (d.name like '%esse%' or d.name like '%ochamt%' or d.name like '%ottesdienst%' or d.name like '%ette%')""", (d.isoformat(),)):
            if re.match(r"\d{1,2}:\d\d", u or ""):
                t = dt.datetime.combine(d, dt.time(int(u.split(":")[0]), int(u.split(":")[1]))) - dt.timedelta(minutes=15)
                out.append((t, f"Messglocken, 15 Minuten vor „{n[:40]}“"))
    return sorted((t, w) for t, w in out if von <= t <= bis)


_GEB = None
_MONATE = ["januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "dezember"]


def geburtstage():
    """Geburtsdaten aus den Bänden (Steckbrief der Vollprofile „| **Geburtsdatum** | … |“; „geboren 16. August 1978“ im Abschnitt einer Person): {person: date}."""
    global _GEB
    if _GEB is not None: return _GEB
    _GEB = {}
    for f in sorted(glob.glob(os.path.join(B, "*.md"))):
        wer = None
        band = os.path.basename(f)[:-3]
        if band.startswith("Vollprofil_"):   # Steckbrief: „| **Geburtsdatum** | 9. Oktober 2000 (26) |“
            kopf = re.search(r"^#\s+Vollprofil\s+(.+)", _lies(f), re.M)   # Name mit Akzent aus der Überschrift (Maëlle)
            ids = [i for i in finde(kopf[1].strip() if kopf else _vp_person(band)) if i.startswith("F2-P")]
            m = re.search(r"\|\s*\*\*Geburtsdatum\*\*\s*\|\s*(\d{1,2})\. (" + "|".join(_MONATE) + r") (\d{4})", _lies(f), re.I)
            if len(ids) == 1 and m:
                _GEB[ids[0]] = dt.date(int(m[3]), [x.lower() for x in _MONATE].index(m[2].lower()) + 1, int(m[1]))
        for z in _lies(f).split("\n"):
            h = re.match(r"^##\s+(.+?)\s*$", z)   # Abschnitt einer Person; Unterabschnitte (### I · Steckbrief) gehören dazu
            if h:
                ids = [i for i in finde(re.sub(r"\s*\(.*\)$", "", h[1]).strip()) if i.startswith("F2-P")]
                wer = ids[0] if len(ids) == 1 else None
                continue
            m = re.search(r"geboren (?:am )?(\d{1,2})\. (" + "|".join(_MONATE) + r") (\d{4})", z, re.I)
            if m and wer and wer not in _GEB:
                _GEB[wer] = dt.date(int(m[3]), _MONATE.index(m[2].lower()) + 1, int(m[1]))
    # Wer keinen eigenen Abschnitt hat (Simons Großeltern): Tabelle „Geburtstage“ der Persönlichen Terminkalender
    for f in glob.glob(os.path.join(WELT, "Erzählgrundlagen", "Persoenliche_Terminkalender*.md")):
        for m in re.finditer(r"^\| (\d{1,2})\. (" + "|".join(_MONATE) + r") \| ([^(|]+?) \((\d{4})\)", _lies(f), re.M | re.I):
            ids = [i for i in finde(m[3]) if i.startswith("F2-P")]
            if len(ids) == 1 and ids[0] not in _GEB:
                _GEB[ids[0]] = dt.date(int(m[4]), _MONATE.index(m[2].lower()) + 1, int(m[1]))
    return _GEB


def welttag():
    """Erzählstand der Welt: der späteste Tag aus Chronik und Kapitelüberschriften der Geschichten, mindestens heute."""
    tage = [dt.date.today()]
    for f in sorted(glob.glob(os.path.join(WELT, "Erzählgrundlagen", "Chronik_*.md"))) + sorted(glob.glob(os.path.join(WELT, "Geschichten", "*", "Kapitel *.md"))):
        for m in re.finditer(r"(?:^\| \w\w |^## \w+, )(\d{1,2})\.(?:(\d{1,2})\.| (" + "|".join(_MONATE) + r") )(\d{4})", _lies(f), re.M | re.I):
            mon = int(m[2]) if m[2] else [x.lower() for x in _MONATE].index(m[3].lower()) + 1
            try: tage.append(dt.date(int(m[4]), mon, int(m[1])))
            except ValueError: pass
    return max(tage)


def geburtstage_bald(von=None, tage=42):
    """Feste Geburtstage im Zeitraum (Simon, 25.12.2026: „ein Werkzeug, dass diese ankündigt, damit nicht jemand
    stillschweigend Geburtstag hat, der relevant in der Geschichte vorkommt“). → [(datum, pid, name, wird, relevant)];
    relevant: Vollprofil, Kurzprofil, Erzählgrundlagen oder Geschichten nennen die Person."""
    von = von or welttag(); bis = von + dt.timedelta(days=tage); db = verbindung(); out = []
    for pid, g in geburtstage().items():
        for j in (von.year, von.year + 1):
            try: d = g.replace(year=j)
            except ValueError: d = dt.date(j, 3, 1)   # 29. Februar
            if von <= d <= bis:
                n = db.execute("select name from ding where id=?", (pid,)).fetchone()[0]
                rel = db.execute("select 1 from fundstelle where id=? and (band like 'Vollprofil%' or band like 'Kurzprofil%' or band like 'Geschichte%' "
                                 "or band like 'Kapitel%' or band in ('Privates_Netz_Firbrook','Privates_Netz_Firbrook_Umfeld','Chronik_Firbrook','Stimmenbuch_Firbrook'))", (pid,)).fetchone()
                out.append((d, pid, n, d.year - g.year, bool(rel) or os.path.exists(os.path.join(B, f"Vollprofil_{_ascii(n)}.md"))))
    return sorted(out)


def _ascii(n):
    return re.sub(r"[^A-Za-z_]", "", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().replace(" ", "_").replace("'", ""))


def alter_am(pid, tag):
    """Alter am Tag: genau aus dem Geburtsdatum, sonst aus dem Geburtsjahr zwei mögliche Werte. → set."""
    if isinstance(tag, dt.datetime): tag = tag.date()
    g = geburtstage().get(pid)
    if g: return {tag.year - g.year - ((tag.month, tag.day) < (g.month, g.day))}
    j = (verbindung().execute("select wert from eigenschaft where id=? and schluessel='geburtsjahr'", (pid,)).fetchone() or [""])[0]
    return {tag.year - int(j) - 1, tag.year - int(j)} if str(j).isdigit() else set()


_AUSST = None


def ausstattung():
    """Ausstattung der sieben aus dem Vollprofil (Kapitel XII, Tabelle Gegenstand · Modell · Besonderheit · Standort):
    [(person, gegenstand, modell, besonderheit, standort)]."""
    global _AUSST
    if _AUSST is not None: return _AUSST
    _AUSST = []
    for f in sorted(glob.glob(os.path.join(B, "Vollprofil_*.md"))):
        t = _lies(f); kopf = re.search(r"^#\s+Vollprofil\s+(.+)", t, re.M)
        ids = [i for i in finde(kopf[1].strip()) if i.startswith("F2-P")] if kopf else []
        if len(ids) != 1: continue
        teil = re.search(r"^### XII\b.*?$(.*?)(?=^###? |\Z)", t, re.M | re.S)
        for z in (teil[1] if teil else "").split("\n"):
            if not z.startswith("| ") or z.startswith("| Gegenstand") or z.startswith("|---"): continue
            c_ = [re.sub(r"\*\*", "", x).strip() for x in _zellen(z)]
            if len(c_) >= 4: _AUSST.append((ids[0], c_[0], c_[1], c_[2], c_[3]))
    return _AUSST


GAG_STOPP = {"ja", "nein", "bald", "doch", "gut", "okay"}


def gag_anker(titel, text):
    """Woran man einen laufenden Spaß im Text erkennt: Wendungen in „…“ aus seiner Beschreibung (ab 3 Zeichen) und der Titel ohne
    Artikel (ab 6 Zeichen). Groß- und Kleinschreibung zählt („Doc“)."""
    a_ = {("rede", x.strip(" .,!?")) for x in re.findall(r"„([^“]{3,60})“", re.sub(r"\[\[[^\]]*\]\]", "", text))}
    t_ = re.sub(r"^(?:Der|Die|Das|Den|Dem)\s+", "", titel.strip(" „“"))
    if len(t_) >= 6 and "“" not in titel and all(t_ != x for _, x in a_): a_.add(("titel", t_))
    # einzelne kleingeschriebene Wörter („ihm“) und Allerweltswörter taugen nicht
    return sorted((art, x) for art, x in a_ if len(x) >= 3 and x.lower() not in GAG_STOPP and (" " in x or x[0].isupper()))


_GAGS = None


def _gags():
    """[(titel, anker, vornamen der Beteiligten, beschreibung)] aus der Tabelle gag."""
    global _GAGS
    if _GAGS is not None: return _GAGS
    db = verbindung(); _GAGS = []
    for titel, gruppe, wer, text, q in db.execute("select * from gag"):
        vn = set()
        for pid in [x for x in (wer or "").split(",") if x]:
            n = (db.execute("select name from ding where id=?", (pid,)).fetchone() or [""])[0]
            if n: vn.add(re.sub(r"^(Dr\.|Prof\.)\s+", "", n).split()[0])
        vn |= {w for w in re.findall(r"[A-ZÀ-ÖØ-Þ][a-zäöüé]+", gruppe) if w in {x.split()[0] for x in SIEBEN}}
        _GAGS.append((titel, gag_anker(titel, text), vn, text))
    return _GAGS


def gag_im_text(txt):
    """Laufende Späße in einem Text: [(titel, wendung)]. Eine Wendung aus „…“ zählt in wörtlicher Rede, wenn eine beteiligte Person
    (Vorname) im Text genannt ist; der Titel („Strichliste“) nur in einem Satz, der eine beteiligte Person nennt."""
    out = []
    rede = " ".join(re.findall(r"„[^“]*“", txt))
    saetze_ = re.split(r"(?<=[.!?“])\s+", txt)
    for titel, anker, vn, _ in _gags():
        if vn and not any(re.search(r"\b" + re.escape(v) + r"\b", txt) for v in vn): continue
        w = next((x for art, x in anker if (art == "rede" and re.search(r"(?<![\w])" + re.escape(x) + r"(?![\w])", rede)) or
                  (art == "titel" and any(re.search(r"(?<![\w])" + re.escape(x) + r"(?![\w])", s_) and
                                           (not vn or any(re.search(r"\b" + re.escape(v) + r"\b", s_) for v in vn)) for s_ in saetze_))), None)
        if w: out.append((titel, w))
    return out


def gag_vorkommen(bis=None):
    """Laufende Späße in der Erzählung: [(titel, strangbeginn, kapitel, strang, wendung)] (`gag_im_text` je Strang)."""
    db = verbindung(); out = []
    for kap, nr, beginn in db.execute("select kapitel, nr, beginn from strang order by beginn"):
        if bis and beginn and beginn >= bis: continue
        out += [(titel, beginn, kap, nr, w) for titel, w in gag_im_text(_strang_text(kap, nr))]
    return out

def kennen(a, b):
    """Kennen sich zwei Personen laut Datenbank? → Grund (Netz, Familie, gemeinsame Organisation oder Arbeit) oder None."""
    db = verbindung()
    r = db.execute("select grund from verbindung where (von=? and zu=?) or (von=? and zu=?)", (a, b, b, a)).fetchone()
    if r: return f"Netz: {r[0][:60]}"
    r = db.execute("""select art from beziehung where ((von=? and zu=?) or (von=? and zu=?)) and art in
                      ('elternteil_von','grosselternteil_von','geschwister_von','ehe_mit','partner_von','verwandt_mit')""", (a, b, b, a)).fetchone()
    if r: return f"Familie ({r[0]})"
    for art in ("mitglied_von", "arbeitet_bei", "fuehrt", "spielt_fuer"):
        r = db.execute(f"""select d.name from beziehung x join beziehung y on x.zu=y.zu join ding d on d.id=x.zu
                           where x.von=? and y.von=? and x.art in ('mitglied_von','arbeitet_bei','fuehrt','spielt_fuer')
                           and y.art in ('mitglied_von','arbeitet_bei','fuehrt','spielt_fuer')""", (a, b)).fetchone()
        if r: return f"gemeinsam: {r[0][:50]}"
    return None


TIERART = r"(?:Wallach|Stute|Hengst|Fohlen|Pony|Pferd|Kaltblüter|Esel|Hund|Hündin|Rüde|Welpe|Kater|Katze|Ziege|Kuh|Ochse|Schaf|Hahn|Henne|Kaninchen)"
_TIERE = None


def tiere():
    """Tiere mit Namen aus den Bänden: [(name, art, beschreibung, halter_id, band)]. Quellen: Zeilen „| Hund | Siberian Husky,
    Hündin, **Bran** | Aussehen |“ in Vollprofilen (Halter: die Figur des Profils) und Fließtext „Hündin Molly“, „der Wallach
    **Bran**“, „Pferd namens Kevin“, „Malamute-Hündin Nuka“ (Halter: die Person des Eintrags oder das Haus des Bauwerksbuchs)."""
    global _TIERE
    if _TIERE is not None: return _TIERE
    _TIERE = []
    for f in sorted(glob.glob(os.path.join(B, "*.md"))):
        band = os.path.basename(f)[:-3]
        profil = finde(_vp_person(band)) if band.startswith("Vollprofil_") else []
        haus = finde(band[len("Bauwerksbuch_"):].replace("_", " "))[:1] if band.startswith("Bauwerksbuch_") else []
        if band.startswith("Hausbuch_"): continue   # Hausbücher nennen die Tiere der Bewohner nur
        for z in _lies(f).split("\n"):
            c = [x.strip() for x in z.strip().strip("|").split("|")] if z.startswith("|") else []
            if c and len(c) >= 3 and re.fullmatch(TIERART, c[0]) and profil:
                n = re.search(r"\*\*([^*]+)\*\*|„([^“]+)“", c[1])
                if n: _TIERE.append(((n[1] or n[2]).strip(), c[0] + ", " + re.sub(r"\*\*|„|“", "", c[1]), c[2] if len(c) > 2 else "", profil[0], band)); continue
            wer = re.match(r"^\*\*([^*(]+?)\s*\(\d+\)", z) or (re.match(r"^\|\s*\*\*([^*]+)\*\*\s*\|", z) if c else None)
            halter = ([i for i in finde(wer[1].strip()) if i.startswith("F2-P")][:1] if wer else []) or haus or profil
            for m in re.finditer(r"(?:[\w-]*-)?" + TIERART + r"\s+(?:namens\s+)?(?:\*\*|„)?([A-ZÄÖÜ][a-zäöüß]{1,})(?:\*\*|“)?", z):
                if m[1] in ("Der", "Die", "Das", "Mit", "Und", "Im", "Am", "Aus") or not halter: continue
                art = re.search(TIERART, m[0])[0]
                _TIERE.append((m[1], (m[0].split()[0] if "-" in m[0].split()[0] else art), z[max(0, m.start() - 60):m.end() + 80].strip(), halter[0], band))
    seen = set(); out = []
    for t_ in _TIERE:
        k = (t_[0], t_[3])
        if k not in seen: seen.add(k); out.append(t_)
    _TIERE = out
    return _TIERE


_VG = None


def vornamen_geschlecht():
    """Vorname → "w" oder "m" aus dem Vorrat der Namen (namen_vorrat.json; Rollen vorname_w, vorname_m),
    sonst aus dem Namensregister (Abschnitte „Vornamen weiblich“ und „Vornamen männlich“)."""
    global _VG
    if _VG is not None: return _VG
    _VG = {}; art = None
    try:
        sys.path.insert(0, HIER); import namen as _N
        for e in _N.eintraege():
            if e["rolle"] in ("vorname_w", "vorname_m"): _VG.setdefault(e["name"], e["rolle"][-1])
        if _VG: return _VG
    except Exception:
        pass
    for z in _lies(os.path.join(B, "Namensregister_neutral.md")).split("\n"):
        if z.startswith("## "): art = "w" if "Vornamen weiblich" in z else "m" if "Vornamen männlich" in z else None; continue
        if not art: continue
        for n in re.findall(r"(?:^|[:,]\s*)([A-ZÄÖÜÉÈÁÍÓÚ][\wäöüßéèëêçñáíóúœ'’-]+)(?=\s*(?:\*\*\(\d+\)\*\*)?\s*(?:,|$))", re.sub(r"^\*[^*]+\*\s*", "", z)):
            _VG.setdefault(n, art)
    return _VG


def weg(a, b, art="auto"):
    """Weg auf dem Straßennetz des Stadtplans (wege.py) zwischen zwei Dingen, Kennungen oder Punkten (x, y):
    {weg_m, min, luft_m, anschluss_m} oder None. art "auto" (Tempo nach Straßenart, freie Fahrt) oder "fuss"."""
    pa = a if isinstance(a, tuple) else lage(a); pb = b if isinstance(b, tuple) else lage(b)
    if not pa or not pb: return None
    try:
        sys.path.insert(0, HIER); import wege
        return wege.weg(pa, pb, art)
    except Exception:
        return None


_ZONEN = None
def zonen_an(x, y):
    """Klassen der Themenkarten an einem Punkt: [(karte, klasse)] (Gestein, Lawinen, Schutz)."""
    global _ZONEN
    if _ZONEN is None:
        _ZONEN = [(k, kl, json.loads(p), x0, y0, x1, y1) for k, kl, p, x0, y0, x1, y1 in
                  verbindung().execute("select karte, klasse, punkte, xmin, ymin, xmax, ymax from zone")]
    sys.path.insert(0, HIER); import themenkarten as _TK
    return _TK.klassen_an(x, y, _ZONEN)


def zonen(name):
    """Gestein, Lawinen und Schutzstatus eines Dings (über seinen Punkt auf dem Stadtplan) als Text."""
    p = lage(name)
    if not p: return f"{name}: kein Punkt auf dem Stadtplan"
    z = zonen_an(*p); je = {}
    for k, kl in z: je.setdefault(k, []).append(kl)
    return f"{name} (x {p[0]:.0f}, y {p[1]:.0f})\n" + "\n".join(f"  {k}: {', '.join(je.get(k, ['keine Fläche']))}" for k in ("Gestein", "Lawinen", "Schutz"))


def entfernung(a, b):
    """Luftlinie in Metern und Himmelsrichtung von a nach b, oder None."""
    pa, pb = lage(a), lage(b)
    if not pa or not pb: return None
    import math
    dx, dy = pb[0] - pa[0], pa[1] - pb[1]
    w = (math.degrees(math.atan2(dx, dy)) + 360) % 360
    richtung = ["Norden", "Nordosten", "Osten", "Südosten", "Süden", "Südwesten", "Westen", "Nordwesten"][int((w + 22.5) // 45) % 8]
    return round(math.hypot(dx, dy)), richtung


# ------------------------------------------------------------------ Erzählstand: Stränge der Kapitel und wer wann wo war

_WT = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
_MON = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
_KOPF = re.compile(r"^#{1,3} (?:" + "|".join(_WT) + r"), (\d{1,2})\. (" + "|".join(_MON) + r") (\d{4}) · (\d{1,2}):(\d{2}) Uhr\s*$")
_STRANG = re.compile(r"^\*([^*]+?) · (?:(?:" + "|".join(_WT) + r"), (\d{1,2})\. (" + "|".join(_MON) + r") (\d{4}) · )?(\d{1,2}):(\d{2}) Uhr\*\s*$")
_VERMERK = re.compile(r"^\*(\d{1,2}):(\d{2}) Uhr\.\*\s*$")
NICHT_DA = re.compile(r"\((?:am |per |über |via )?(?:telefon|chat|funk|video|nachricht|sms|anruf)[^)]*\)|\b(?:per|am|über) (?:telefon|chat|funk|video)\b", re.I)
ORT_ERSATZ = {"hauptwache": "feuerwache (kirchacker)"}   # Name in der Geschichte → Name des Dings in der Datenbank


def straenge_aus(text, tag=None):
    """Stränge eines Kapiteltexts (Teil unter „## Text“): [{nr, zeile, ort, beginn, ende, namen, woerter}].
    Beginn und Ende als datetime; Ende aus dem Vermerk *H:MM Uhr.* (fehlt er: None); namen = Vornamen der Ereigniszeile.
    tag: Datum für einen einzelnen Abschnitt ohne Kapitelüberschrift."""
    m = re.search(r"^## Text[ \t]*$", text, re.M)
    start = text[:m.start()].count("\n") + 1 if m else 1
    zeilen = (text[m.end():] if m else text).split("\n")
    bloecke, akt = [], []
    for i, z in enumerate(zeilen):
        if z.strip() == "---": bloecke.append(akt); akt = []; continue
        akt.append((i + start, z))
    bloecke.append(akt)
    out, kbeginn = [], None
    for blk in bloecke:
        inhalt = [(i, z.strip()) for i, z in blk if z.strip()]
        while inhalt and _KOPF.match(inhalt[0][1]):
            k = _KOPF.match(inhalt[0][1]); tag = dt.date(int(k[3]), _MON.index(k[2]) + 1, int(k[1]))
            kbeginn = dt.datetime.combine(tag, dt.time(int(k[4]), int(k[5]))); inhalt = inhalt[1:]
            if inhalt and inhalt[0][1].startswith(("*POV", "POV")): inhalt = inhalt[1:]
        if not inhalt: continue
        s = _STRANG.match(inhalt[0][1])
        if not s or not tag: continue
        t = dt.date(int(s[4]), _MON.index(s[3]) + 1, int(s[2])) if s[2] else tag
        beginn = dt.datetime.combine(t, dt.time(int(s[5]), int(s[6])))
        if not s[2] and kbeginn and kbeginn.hour >= 12 and beginn.hour < 6: beginn += dt.timedelta(days=1)
        namen = []
        if len(inhalt) > 1 and inhalt[1][1].startswith("*Öffentlich:"):
            namen = [p.split(":")[0].strip() for p in inhalt[1][1].strip("*").split(" · ")[1:]
                     if ":" in p and re.fullmatch(r"[A-ZÄÖÜ][\wÄÖÜäöüßéèëç'-]+", p.split(":")[0].strip())]
        v = _VERMERK.match(inhalt[-1][1]); ende = None
        if v:
            ende = dt.datetime.combine(beginn.date(), dt.time(int(v[1]), int(v[2])))
            if ende < beginn: ende += dt.timedelta(days=1)
        rumpf = " ".join(z for _, z in inhalt[2:-1] if not z.startswith(">"))
        out.append({"nr": len(out) + 1, "zeile": inhalt[0][0], "ort": s[1].strip(), "beginn": beginn, "ende": ende,
                    "namen": namen, "woerter": len(re.findall(r"[\wÄÖÜäöüß'’-]+", rumpf))})
    return out


def _ort_aufloesen(ort, orte, lagen, einzel):
    """Ort einer Strangüberschrift → (id, (x, y) oder None): der erste Name im Text, bevorzugt einer mit Lage."""
    kl = ort.lower()
    for a, b in ORT_ERSATZ.items(): kl = re.sub(r"(?<![\w-])" + re.escape(a) + r"(?![\w])", b, kl)
    treffer = []
    for a, i in orte:
        if a not in kl: continue   # Vorfilter, gleiches Ergebnis
        mm = re.search(r"(?<![\w-])" + re.escape(a) + r"(?![\w])", kl)
        if mm and not any(p <= mm.start() < q for p, q, _ in treffer): treffer.append((mm.start(), mm.end(), i))
    treffer.sort()   # der erste Name ist der genaueste („Blandovikastraße 3, Glenhaven“ → die Adresse)
    if treffer: return treffer[0][2], next((lagen[i] for _, _, i in treffer if lagen.get(i)), None)
    return einzel.get(kl), None


def _wer_da(zelle, bes, personen):
    """Personen einer Chronikzelle „Wer beteiligt war“, ohne die nur am Telefon, per Chat usw. Beteiligten."""
    out = []
    for t in re.split(r",|;| und ", re.sub(r"\*\([^)]*\)\*", "", zelle)):
        if NICHT_DA.search(t): continue
        t = re.sub(r"\([^)]*\)", "", t).strip().lower()
        if not t: continue
        j = bes.get(t) or personen.get(t) or bes.get(t.split()[0])
        if j and j not in out: out.append(j)
    return out


def erzaehlstand_lesen(aliase, dinge, lage_zeilen, K):
    """Tabellen strang, aufenthalt, chronikzuordnung aus den Kapiteln aller Geschichten und der Chronik."""
    personen = {a: i for a, i in aliase if i.startswith("F2-P")}
    arten = ("bauwerk", "straße", "platz", "viertel", "teilgebiet", "dorf", "hof", "betrieb", "adresse", "gewässer", "raum", "organisation")
    orte = sorted(((a, i) for a, i in set(aliase) if dinge.get(i, (0, ""))[1] in arten and len(a) >= 4
                   and not re.fullmatch(r"(fb|st|dk)-[a-z]*-?\d+", a)), key=lambda x: (-len(x[0]), x))
    einzel = {a: i for a, i in aliase}
    summe = {}
    for i, x, y, _ in lage_zeilen: summe.setdefault(i, []).append((x, y))
    lagen = {i: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for i, v in summe.items()}
    st_rows, auf_rows, zu_rows = [], [], []
    straenge = {}
    for pfad in sorted(glob.glob(os.path.join(GESCH, "*", "Kapitel *.md"))):
        mk = re.search(r"Kapitel (\d+)\.md$", pfad)
        kap = f"{os.path.basename(os.path.dirname(pfad))}, Kapitel {int(mk[1])}"
        roh_ = _lies(pfad); zz_ = roh_.split("\n")
        ss = straenge_aus(roh_)
        for s in ss:
            s["ort_id"], s["lage"] = _ort_aufloesen(s["ort"], orte, lagen, einzel)
            s["da"] = {}
            blk = []
            for z in zz_[s["zeile"]:]:
                if z.strip() == "---": break
                blk.append(z)
            s["roh"] = "\n".join(blk)
        straenge[kap] = ss
    # Chronik: jede Zeile dem Strang zuordnen, dessen Zeitfenster sie trifft (Ort im Text, Strangname unter den Vornamen)
    for z in _lies(os.path.join(ERZ, "Chronik_Firbrook.md")).split("\n"):
        if not z.startswith("| ") or z.startswith("| Datum"): continue
        c = _zellen(z)
        if len(c) < 7: continue
        d = _datum(c[0]); um = re.match(r"(\d{1,2}):(\d{2})", c[1].strip())
        if not d or not um: continue
        t = dt.datetime.combine(d, dt.time(int(um[1]), int(um[2])))
        strang, was, wer, kap = c[2].strip(), c[3].strip(), c[4], re.sub(r"\s*\*\([^)]*\)\*", "", c[6]).strip()
        gid = K.hole("F2-C", f"{d.isoformat()}|{c[1].strip()}|{was[:80]}")
        kandidaten = []
        for s in straenge.get(kap, []):
            bis = s["ende"] or s["beginn"] + dt.timedelta(minutes=30)
            if not (s["beginn"] - dt.timedelta(minutes=2) <= t <= bis + dt.timedelta(minutes=2)): continue
            p = 0
            teile = [x for x in re.split(r"[,\s]+", s["ort"]) if len(x) >= 4]
            if any(x.lower() in was.lower() for x in teile): p += 2
            if s["namen"] and all(n in s["namen"] for n in re.split(r" und |, ", strang)): p += 1
            if s["beginn"] == t: p += 1
            kandidaten.append((p, -s["nr"], s))
        s = max(kandidaten, key=lambda x: (x[0], x[1]))[2] if kandidaten else None
        zu_rows.append((gid, t.strftime("%Y-%m-%d %H:%M"), kap, s["nr"] if s else None))
        if s:
            s.setdefault("chronik", 0); s["chronik"] += 1
            for p_ in _wer_da(wer, _kapitel_besetzung(kap), personen): s["da"].setdefault(p_, t)
    vor = {n.split()[0]: i for n, i in personen.items() if i in {personen.get(x.lower()) for x in SIEBEN}}
    for kap, ss in straenge.items():
        for s in ss:
            ende = s["ende"] or s["beginn"] + dt.timedelta(minutes=15)
            st_rows.append((kap, s["nr"], s["zeile"], s["ort"], s["ort_id"], s["beginn"].strftime("%Y-%m-%d %H:%M"),
                            ende.strftime("%Y-%m-%d %H:%M"), ", ".join(s["namen"]), s["woerter"], s.get("chronik", 0)))
            da = dict(s["da"]); grund = "chronik"
            if not da:   # noch kein Chronikeintrag: die Vornamen der Ereigniszeile
                grund = "ereigniszeile"
                for n in s["namen"]:
                    if vor.get(n.lower()): da[vor[n.lower()]] = s["beginn"]
            for p_, ab in da.items():
                auf_rows.append((p_, ab.strftime("%Y-%m-%d %H:%M"), ende.strftime("%Y-%m-%d %H:%M"), s["ort"], s["ort_id"], kap, s["nr"], grund))
            for p_ in _im_strang_da(s.get("roh", ""), _kapitel_besetzung(kap)) - set(da):   # Nebenfiguren aus dem Text
                auf_rows.append((p_, s["beginn"].strftime("%Y-%m-%d %H:%M"), ende.strftime("%Y-%m-%d %H:%M"), s["ort"], s["ort_id"], kap, s["nr"], "text"))
    return st_rows, auf_rows, zu_rows


def _gleicher_ort(a, b):
    """a, b: (ort, ort_id, lage). Gleich, wenn dieselbe Kennung, derselbe erste Teil des Namens oder unter 250 m."""
    if a[1] and a[1] == b[1]: return True
    if a[0].split(",")[0].strip().lower() == b[0].split(",")[0].strip().lower(): return True
    if a[2] and b[2]:
        import math
        # zwei verschiedene Orte mit eigener Kennung (Betrieb, Adresse, Bauwerk): nur dasselbe Haus zählt (unter 50 m);
        # sonst 250 m für ungefähre Orte (25.12.2026, seit Betriebe genaue Punkte haben)
        grenze = 50 if a[1] and b[1] else 250
        return math.hypot(a[2][0] - b[2][0], a[2][1] - b[2][1]) < grenze
    return False


PUNKTARTEN = ("bauwerk", "adresse", "betrieb", "platz", "hof", "raum")   # Orte mit einem Punkt; Straßen und Viertel sind zu ausgedehnt


def _lage_id(db, i, punkt=False):
    """Lage eines Orts aus dem Erzählstand über lage() (folgt Adresse und liegt_an). punkt: nur Orte mit einem Punkt."""
    if not i: return None
    if punkt and (db.execute("select art from ding where id=?", (i,)).fetchone() or [""])[0] not in PUNKTARTEN: return None
    return lage(i)


def erzaehlstand_pruefen(kapitel=None, extra=None):
    """Befunde zum Erzählstand. kapitel: nur Befunde, die dieses Kapitel berühren. extra: zusätzliche Aufenthalte
    [(person, von, bis, ort, ort_id, kapitel, strang, grund)] (ein Abschnitt vor dem Zeigen); dann nur Befunde zu diesen."""
    import math
    db = verbindung(); out = []
    nm = lambda j: (db.execute("select name from ding where id=?", (j,)).fetchone() or [j])[0]
    hm = lambda s: s[11:]
    if extra is None:
        for kap, nr, ort, b in db.execute("select kapitel, nr, ort, beginn from strang where chronik=0 order by kapitel, nr"):
            if kapitel and kap != kapitel: continue
            out.append(f"Erzählstand: Strang ohne Chronikeintrag: {kap}, Strang {nr} ({ort}, {hm(b)}) – Chronik nachtragen")
        for gid, t, kap in db.execute("select geschehen, zeit, kapitel from chronikzuordnung where strang is null"):
            if kapitel and kap != kapitel: continue
            if not db.execute("select 1 from strang where kapitel=?", (kap,)).fetchone(): continue
            out.append(f"Erzählstand: Chronikeintrag ohne Strang: {t} „{nm(gid)[:70]}“ ({kap}) – Uhrzeit oder Strang prüfen")
    auf = [tuple(r) for r in db.execute("select * from aufenthalt order by person, von")]
    if extra:
        neu_kap = {e[5] for e in extra}
        auf = [r for r in auf if r[5] not in neu_kap] + list(extra)
    je = {}
    for r in auf: je.setdefault(r[0], []).append(r)
    gemeldet = set()
    for p, rs in je.items():
        rs.sort(key=lambda r: (r[1], r[2]))
        for k, a in enumerate(rs):
            for b in rs[k + 1:]:
                if b[1] >= a[2]: break
                if (a[5], a[6]) == (b[5], b[6]): continue
                la, lb = _lage_id(db, a[4]), _lage_id(db, b[4])
                if _gleicher_ort((a[3], a[4], la), (b[3], b[4], lb)): continue
                if extra is not None and a not in extra and b not in extra: continue
                if kapitel and kapitel not in (a[5], b[5]): continue
                key = (p, a[5], a[6], b[5], b[6])
                if key in gemeldet: continue
                gemeldet.add(key)
                out.append(f"Erzählstand: {nm(p)} zur gleichen Zeit an zwei Orten: {a[3]} {hm(a[1])}–{hm(a[2])} ({a[5]}, Strang {a[6]}) "
                           f"und {b[3]} ab {hm(b[1])} ({b[5]}, Strang {b[6]})")
        for a, b in zip(rs, rs[1:]):
            if (a[5], a[6]) == (b[5], b[6]) or b[1] < a[2]: continue
            la, lb = _lage_id(db, a[4], True), _lage_id(db, b[4], True)
            if not la or not lb or _gleicher_ort((a[3], a[4], la), (b[3], b[4], lb)): continue
            if extra is not None and a not in extra and b not in extra: continue
            if kapitel and kapitel not in (a[5], b[5]): continue
            d = math.hypot(la[0] - lb[0], la[1] - lb[1])
            luecke = (dt.datetime.fromisoformat(b[1]) - dt.datetime.fromisoformat(a[2])).total_seconds() / 60
            ef = _einsatzfahrt(a, b)
            wa = weg(tuple(la), tuple(lb), "einsatz" if ef else "auto")
            if wa:   # Straßennetz: schnellster Weg mit dem Auto bei freier Fahrt, zur Einsatzstelle mit Sonderrechten
                if luecke + 1 < wa["min"]:   # Uhrzeiten der Geschichte sind auf die Minute gerundet
                    wf = weg(tuple(la), tuple(lb), "fuss")
                    out.append(f"Erzählstand: Weg zu kurz für {nm(p)}: {a[3]} bis {hm(a[2])} → {b[3]} ab {hm(b[1])}: {luecke:.0f} min; "
                               f"Weg auf dem Stadtplan {wa['weg_m'] / 1000:.1f} km, " + (f"Einsatzfahrt ({ef}) {wa['min']:.0f} min" if ef else f"mit dem Auto bei freier Fahrt {wa['min']:.0f} min")
                               + (f", zu Fuß {wf['min']:.0f} min ({wf['weg_m'] / 1000:.1f} km)" if wf else "") + f" ({b[5]}, Strang {b[6]})")
                continue
            weg_ = d * 1.3   # ohne Netz: Straße statt Luftlinie
            if luecke < weg_ / 833:   # selbst mit 50 km/h im Schnitt nicht zu schaffen
                out.append(f"Erzählstand: Weg zu kurz für {nm(p)}: {a[3]} bis {hm(a[2])} → {b[3]} ab {hm(b[1])}: {luecke:.0f} min für "
                           f"Luftlinie {d:.0f} m (Weg etwa {weg_ / 1000:.1f} km); mit 50 km/h im Schnitt {weg_ / 833:.1f} min, mit 30 km/h "
                           f"{weg_ / 500:.0f} min, zu Fuß {weg_ / 80:.0f} min ({b[5]}, Strang {b[6]})")
    return out


SPANNE = re.compile(r"\b(\d{1,2})(?::(\d\d))?\s*(?:bis|–|-)\s*(\d{1,2})(?::(\d\d))?\s*Uhr")
GRUND = re.compile(r"(?i)\b(?:Alarm\w*|alarmiert|Melder|Einsatz\w*|krank\w*|Fieber|Grippe|im Bett|frei\b|freie[nm]? (?:Tag|Nachmittag|Vormittag)|"
                   r"Urlaub|Ferien|Auftrag|geschickt|schickt|vertritt|Vertretung|abgesagt|fällt aus|ausgefallen|Hausbesuch|Pause|Mittag\w*|"
                   r"Feierabend|Schluss|zu(?:gemacht| hat)|geschlossen|Besorgung|unterwegs|Termin|Notfall|Ruhetag)\b")


def _einsatzfahrt(a, b):
    """Weg zwischen zwei Aufenthalten während eines Einsatzes, der an einem der beiden Orte ist (Wache ↔ Einsatzstelle):
    Name des Einsatzes, sonst None. Die Anfahrt zur Wache mit dem eigenen Auto ist keine Einsatzfahrt."""
    t = dt.datetime.fromisoformat(b[1])
    for i, n, al, ende, fz, eort in einsaetze():
        if not (al <= t <= ende + dt.timedelta(minutes=30)) or not eort: continue
        k = eort.split(",")[0].strip().lower()
        wache = lambda o: bool(re.search(r"hauptwache|feuerwache|wache nordwest", o.lower()))
        if (k in b[3].lower() and wache(a[3])) or (k in a[3].lower() and wache(b[3])) or (k in a[3].lower() and k in b[3].lower()):
            return n
    return None


def kalender_soll(pid, zeit):
    """Feste Termine einer Person zur Zeit (persönlicher Terminkalender, nur mit Uhrzeit von–bis):
    [(was, ort, von, bis, regel)]."""
    db = verbindung(); out = []
    if isinstance(zeit, str): zeit = dt.datetime.fromisoformat(zeit)
    tag = zeit.date().isoformat()
    for i, was in db.execute("""select t.id, d.name from termin_tag t join beziehung b on b.von=t.id and b.art='termin_von' and b.zu=?
                                join ding d on d.id=t.id where t.datum=?""", (pid, tag)):
        e = {k: v for k, v in db.execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('regel','ort')", (i,))}
        m = SPANNE.search(e.get("regel", ""))
        if not m: continue
        von = dt.datetime.combine(zeit.date(), dt.time(int(m[1]), int(m[2] or 0)))
        bh = int(m[3]); bis = dt.datetime.combine(zeit.date(), dt.time(bh % 24, int(m[4] or 0)))
        if bis <= von: bis += dt.timedelta(days=1)
        if von <= zeit < bis: out.append((was, e.get("ort", ""), von, bis, e.get("regel", "")))
    return out


def _ort_punkt(text):
    """Lage des ersten Orts mit einem Punkt, der in einem Ortstext genannt ist („Boutique Maëlle, Untertorstraße 18“)."""
    for n, i in im_text(text, PUNKTARTEN):
        p = lage(i)
        if p: return i, p
    return None, None


def _strang_text(kapitel, nr):
    db = verbindung()
    r = db.execute("select zeile from strang where kapitel=? and nr=?", (kapitel, nr)).fetchone()
    m = re.match(r"(.+), Kapitel (\d+)$", kapitel or "")
    if not r or not m: return ""
    pfad = os.path.join(WELT, "Geschichten", m[1], f"Kapitel {int(m[2]):03d}.md")
    zz = _lies(pfad).split("\n"); out = []
    for z in zz[r[0] - 1:]:
        if z.strip() == "---" and out: break
        out.append(z)
    return "\n".join(out)


def kalender_pruefen(kapitel=None, extra=None, text=None):
    """Hinweise: eine der sieben ist laut persönlichem Terminkalender zu einer festen Zeit (von–bis) an einem anderen Ort
    erzählt, und weder der Strang noch die Chronik des Tages nennen einen Grund (Alarm, Einsatz, krank, frei, Auftrag …).
    Keine Fehler: eine Abweichung mit Grund ist gewollt (Simon, 22.12.2026)."""
    db = verbindung(); out = []
    nm = lambda j: (db.execute("select name from ding where id=?", (j,)).fetchone() or [j])[0]
    sieben = {i for n in SIEBEN for i in finde(n)}
    auf = list(extra) if extra is not None else [tuple(r) for r in db.execute("select * from aufenthalt order by person, von")]
    for p, von, bis, ort, oid, kap, nr, _ in auf:
        if p not in sieben or (kapitel and kap != kapitel): continue
        soll = kalender_soll(p, von)
        if not soll: continue
        pi = lage(oid) if oid else None
        if text is not None:   # Abschnitt vor dem Zeigen: der Block des Strangs (Blöcke mit Strangüberschrift, in Folge)
            bl = [b_ for b_ in re.split(r"\n---[ \t]*\n", text) if re.search(r"^\*[^*]+ · .*\d{1,2}:\d{2} Uhr\*\s*$", b_, re.M)]
            st = bl[nr - 1] if 0 < nr <= len(bl) else text
        else: st = _strang_text(kap, nr)
        for was, sort, sv, sb, regel in soll:
            si, sp = _ort_punkt(sort)
            if not sp: continue   # „wechselnd“, „auf dem Dorfplatz“: kein Ort zum Vergleichen
            if (si and si == oid) or (pi and _gleicher_ort((ort, oid, pi), (sort, si, sp))): continue
            if ort.split(",")[0].strip().lower() in sort.lower(): continue
            tag = von[:10]
            chronik = " ".join(t_ for (t_,) in db.execute("""select distinct d.name from beziehung b join ding d on d.id=b.zu and b.art='beteiligt_an'
                       join eigenschaft e on e.id=d.id and e.schluessel='datum' join eigenschaft u on u.id=d.id and u.schluessel='uhrzeit'
                       where b.von=? and d.art='geschehen' and e.wert=? and printf('%05s', u.wert)<=?""", (p, tag, von[11:])))
            g = GRUND.search(st) or GRUND.search(chronik)
            if g: continue
            out.append(f"Kalender: {nm(p)} laut Terminkalender {sv:%H:%M}–{sb:%H:%M} „{was[:50]}“ ({sort.split(',')[0]}), erzählt "
                       f"{von[11:]} {ort} ({kap}, Strang {nr}); kein Grund im Strang oder in der Chronik des Tages – Hinweis, kein Fehler")
    return out


def aufenthalte_aus_text(text, kapitel, tag=None):
    """Aufenthalte aus einem Kapiteltext, der (noch) nicht in der Datenbank steht: je Strang die sieben, deren Vorname in
    der Ereigniszeile steht (vor dem Chronikeintrag gibt es keine andere Quelle für Anwesende)."""
    db = verbindung(); out = []
    vor = {n.split()[0].lower(): (finde(n) or [None])[0] for n in SIEBEN}
    arten = ("bauwerk", "straße", "platz", "viertel", "teilgebiet", "dorf", "hof", "betrieb", "adresse", "gewässer", "raum", "organisation")
    bes = {}
    for i_, name in re.findall(r"^\s*-\s*(F2-P-\d+)\s+(.+?)\s*$", text.split("\n## Text")[0], re.M):
        n_ = re.sub(r"^(Dr\.|Prof\.)\s+", "", name).strip(); bes[n_.lower()] = i_; bes.setdefault(n_.split()[0].lower(), i_)
    bes = bes or _kapitel_besetzung(kapitel)
    bl = [b_ for b_ in re.split(r"\n---[ \t]*\n", text) if re.search(r"^\*[^*]+ · .*\d{1,2}:\d{2} Uhr\*\s*$", b_, re.M)]
    for s_ in straenge_aus(text, tag):
        kl = s_["ort"]
        for a, b in ORT_ERSATZ.items(): kl = re.sub(r"(?i)(?<![\w-])" + re.escape(a) + r"(?![\w])", b, kl)
        tr = sorted(((s_["ort"].lower().find(n) if n in s_["ort"].lower() else kl.lower().find(n), i) for n, i in im_text(kl, arten)))
        oid = tr[0][1] if tr else None
        ende = s_["ende"] or s_["beginn"] + dt.timedelta(minutes=15)
        for n in s_["namen"]:
            if vor.get(n.lower()):
                out.append((vor[n.lower()], s_["beginn"].strftime("%Y-%m-%d %H:%M"), ende.strftime("%Y-%m-%d %H:%M"), s_["ort"], oid,
                            kapitel, s_["nr"], "ereigniszeile"))
        schon = {o[0] for o in out if o[6] == s_["nr"]}
        blk = bl[s_["nr"] - 1] if 0 < s_["nr"] <= len(bl) else ""
        blk = blk[re.search(r"^\*[^*]+ · .*\d{1,2}:\d{2} Uhr\*\s*$", blk, re.M).start():] if blk else ""
        for p_ in _im_strang_da(blk, bes) - schon:
            out.append((p_, s_["beginn"].strftime("%Y-%m-%d %H:%M"), ende.strftime("%Y-%m-%d %H:%M"), s_["ort"], oid, kapitel, s_["nr"], "text"))
    return out


def anwesend(zeit):
    """Wer laut Erzählstand zur Zeit „JJJJ-MM-TT HH:MM“ wo ist: {ort: [(name, von, bis, kapitel, strang, grund)]}."""
    db = verbindung(); out = {}
    for p, von, bis, ort, oid, kap, nr, grund in db.execute("select * from aufenthalt where von <= ? and bis >= ? order by ort, von", (zeit, zeit)):
        n = (db.execute("select name from ding where id=?", (p,)).fetchone() or [p])[0]
        out.setdefault(ort, []).append((n, von, bis, kap, nr, grund))
    return out


def aufenthalte(name, bis=None):
    """Aufenthalte einer Person nach Zeit: [(von, bis, ort, kapitel, strang, grund, mit)]."""
    db = verbindung(); ids = finde(name)
    if not ids:
        ids = list({p for (p,) in db.execute("select distinct person from aufenthalt")
                    if (db.execute("select name from ding where id=?", (p,)).fetchone() or [""])[0].lower().replace("dr. ", "").split()[0] == name.lower().strip()})
    out = []
    for p in ids:
        for von, bis_, ort, kap, nr, grund in db.execute("select von, bis, ort, kapitel, strang, grund from aufenthalt where person=? order by von", (p,)):
            if bis and von > bis: continue
            mit = [n for (n,) in db.execute("""select d.name from aufenthalt a join ding d on d.id=a.person
                    where a.kapitel=? and a.strang=? and a.person<>? order by d.name""", (kap, nr, p))]
            out.append((von, bis_, ort, kap, nr, grund, mit))
    return sorted(out)


# ------------------------------------------------------------------ Nahverkehr: Haltestellen, Linien, Takte, Betriebszeiten

NV = os.path.join(B, "Themenband_Nahverkehr.md")
HR = os.path.join(B, "Haltestellenregister.md")
_TAGE = {"montag": 0, "dienstag": 1, "mittwoch": 2, "donnerstag": 3, "freitag": 4, "samstag": 5, "sonntag": 6}


def _tage(t):
    """„Montag bis Samstag“, „Sonntag“, „Freitag und Samstag“ → Liste der Wochentage (0 = Montag); ohne Angabe alle."""
    t = t.lower(); w = [d for d in _TAGE if d in t]
    m = re.search(r"(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag) bis (montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)", t)
    if m: return list(range(_TAGE[m[1]], _TAGE[m[2]] + 1))
    return [_TAGE[d] for d in w] or list(range(7))


def _km(t):
    m = re.search(r"(\d+(?:,\d+)?)\s*km", t)
    return float(m[1].replace(",", ".")) if m else None


def nahverkehr_lesen():
    """(halt, linie, linienhalt, takt) aus Haltestellenregister und Themenband Nahverkehr.
    takt(verkehr, linie, tage, von, bis, minuten, text): von/bis in Minuten nach Mitternacht; tage „0123456“."""
    halte, linien, lh, takte = [], [], [], []
    hr = _lies(HR); nv = _lies(NV)
    # Haltestellen der Straßenbahn (Abschnitt 1) mit Lage; Passbusse (Abschnitt 2) ohne Lage
    abschnitt, erst = None, {}
    for z in hr.split("\n"):
        mk = re.match(r"^### Linie (\w+)", z)
        if mk: abschnitt = mk[1]; continue
        if z.startswith("## 2"): abschnitt = "Passbus"; continue
        if not z.startswith("| **"): continue
        c = _zellen(z); name = re.sub(r"\*", "", c[0]).strip()
        if abschnitt == "Passbus":
            halte.append((name, c[1], "", None, None, c[2], "Passbus")); continue
        lin = " ".join(x.strip() for x in c[1].split("·"))
        xy = re.search(r"x ([\d.]+) · y ([\d.]+)", c[3])
        x, y = (float(xy[1].replace(".", "")), float(xy[2].replace(".", ""))) if xy else (None, None)
        halte.append((name, lin, c[2], x, y, c[4] if len(c) > 4 else "", "Straßenbahn"))
        erst.setdefault(abschnitt, name)
    # Linien: Straßenbahn, Bus, Bahn aus den Tabellen des Themenbands
    teil = lambda n: (re.split(r"^## ", nv, flags=re.M) + [""])[n] if False else next((t for t in re.split(r"(?m)^## ", nv) if t.startswith(f"{n} ")), "")
    fz = {m[1]: int(m[2]) for m in re.finditer(r"Linie (\w+) \*\*ca\. (\d+) Minuten\*\*", teil(3))}
    for verkehr, t in (("Straßenbahn", teil(3)), ("Bus", teil(4)), ("Bahn", teil(5))):
        kopf = None
        for z in t.split("\n"):
            if not z.startswith("|"): kopf = None; continue
            c = _zellen(z)
            if kopf is None: kopf = [x.lower() for x in c]; continue
            if set(z.replace("|", "").strip()) <= set("-: ") or kopf[0] != "linie": continue
            d = dict(zip(kopf, c)); li = re.sub(r"\*", "", d["linie"]).strip()
            fahr = fz.get(li) if verkehr == "Straßenbahn" else (int(re.search(r"(\d+)", d.get("fahrzeit", "")).group(1)) if re.search(r"\d", d.get("fahrzeit", "")) else None)
            linien.append((li, verkehr, re.sub(r"\*", "", d.get("weg", "")), _km(d.get("länge", "")), fahr,
                           re.sub(r"\*", "", d.get("takt", "")), re.sub(r"\*", "", d.get("wagen", d.get("busse", d.get("züge", ""))))))
            if verkehr in ("Bus", "Bahn"):
                tt = re.sub(r"\*", "", d.get("takt", ""))
                mm = re.search(r"stündlich, (\d{1,2}) bis (\d{1,2}) Uhr", tt)
                if mm: takte.append((verkehr, li, "0123456", int(mm[1]) * 60, int(mm[2]) * 60, 60, tt))
    # Takt der Straßenbahn
    for z in teil(3).split("\n"):
        if not z.startswith("| ") or "Takt" in z and "Wann" in z: continue
        c = _zellen(z)
        if len(c) != 2: continue
        wann, takt = c[0], re.sub(r"\*", "", c[1])
        mt = re.search(r"alle (\d+) Minuten", takt)
        mz = re.search(r"(\d{1,2}) bis (\d{1,2}) Uhr", wann)
        if mt and mz and not wann.startswith("Linie"):
            takte.append(("Straßenbahn", "", "".join(map(str, _tage(wann))), int(mz[1]) * 60, int(mz[2]) * 60, int(mt[1]), f"{wann}: {takt}"))
        elif "einmal in der Stunde" in takt and wann.startswith("Nächte"):
            # Auslegung des Werkzeugs: die Nacht Freitag auf Samstag reicht bis zum Morgenbetrieb um 5 Uhr,
            # Samstag auf Sonntag bis zum Sonntagsbetrieb um 7 Uhr
            if "Freitag auf Samstag" in wann: takte.append(("Straßenbahn", "", "5", 0, 5 * 60, 60, f"{wann}: {takt}"))
            if "Samstag auf Sonntag" in wann: takte.append(("Straßenbahn", "", "6", 0, 7 * 60, 60, f"{wann}: {takt}"))
        elif mt and wann.startswith("Linie E"):
            takte.append(("Straßenbahn", "E", "0123456", 0, 24 * 60, int(mt[1]), f"{wann}: {takt} (nur an Veranstaltungstagen)"))
    # Seilbahn: Betriebszeiten
    for z in teil(6).split("\n"):
        c = _zellen(z) if z.startswith("| ") else []
        if len(c) == 2 and re.search(r"\d{1,2}:\d\d|\bbis \d", c[1]):
            takte.append(("Seilbahn", "", "0123456", 0, 0, 10, f"{c[0]}: {c[1]}"))
    # Linienwege: Haltestellen einer Linie als kürzeste Kette (die Reihenfolge im Register gilt nur für die erste Linie einer Haltestelle)
    import math
    for li in sorted({l for _, ls, _, x, _, _, art in halte if art == "Straßenbahn" for l in ls.split()}):
        pts = [(n, x, y) for n, ls, _, x, y, _, art in halte if art == "Straßenbahn" and li in ls.split() and x is not None]
        if len(pts) < 2: continue
        d = lambda a, b: math.hypot(a[1] - b[1], a[2] - b[2])
        best = None
        for s in pts:
            kette, rest = [s], [p for p in pts if p is not s]
            while rest:
                nx = min(rest, key=lambda p: d(kette[-1], p)); kette.append(nx); rest.remove(nx)
            lang = sum(d(a, b) for a, b in zip(kette, kette[1:]))
            if best is None or lang < best[0]: best = (lang, kette)
        lang, kette = best
        fahr = next((l[4] for l in linien if l[0] == li and l[1] == "Straßenbahn"), None)
        km = 0.0
        for k, p in enumerate(kette):
            if k: km += d(kette[k - 1], p) / 1000
            minute = round(km / (lang / 1000) * fahr, 1) if fahr else round(km / 18 * 60, 1)
            lh.append((li, k + 1, p[0], round(km, 2), minute))
    return halte, linien, lh, takte


def _ostern(j):
    a, b, c = j % 19, j // 100, j % 100; d, e = b // 4, b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i, k = c // 4, c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451
    return dt.date(j, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)


def _advent1(j):
    w = dt.date(j, 12, 24); return w - dt.timedelta(days=(w.weekday() + 1) % 7 + 21)


def betrieb(verkehr, zeit, linie=""):
    """Fährt der Verkehr zur Zeit (datetime)? → (takt in Minuten oder None, Text). Straßenbahn und Bahn nach Takt,
    Seilbahn nach Betriebszeiten (Winter vom 1. Advent bis Ostern, Sommer Mai bis Oktober, Advent Fr/Sa bis 21 Uhr,
    Zwischensaison 9 bis 16 Uhr, Revisionen zwei Wochen ab dem 17. April bzw. nach Ostern und Anfang November)."""
    db = verbindung(); m = zeit.hour * 60 + zeit.minute; wt = str(zeit.weekday())
    ft = feiertag(zeit.date()) if verkehr == "Straßenbahn" else None
    if ft and zeit.weekday() != 6: wt = "6"   # Sonntag und Feiertag
    if verkehr == "Seilbahn":
        j = zeit.year; tag = zeit.date()
        winter = tag >= _advent1(j) or tag <= _ostern(j)
        # Revision im Frühjahr: zwei Wochen ab dem 17. April, liegt Ostern später, ab dem Dienstag nach Ostern (26.12.2026)
        rv_a = max(dt.date(j, 4, 17), _ostern(j) + dt.timedelta(days=2)); rv_e = rv_a + dt.timedelta(days=13)
        if rv_a <= tag <= rv_e: return None, f"Revision (zwei Wochen ab dem {rv_a:%d.%m.})"
        sommer = 5 <= zeit.month <= 10 and tag > rv_e
        if not (winter or sommer):
            # Zwischensaison: Ostern bis zur Revision und Mitte November bis zum 1. Advent, 9 bis 16 Uhr
            if zeit.month == 11 and tag.day <= 14: return None, "Revision (zwei Wochen Anfang November)"
            zus = ""
            return ((10, "Zwischensaison, Betrieb 9 bis 16 Uhr" + zus) if 9 * 60 <= m <= 16 * 60
                    else (None, "Zwischensaison, Betrieb nur 9 bis 16 Uhr" + zus))
        bis = 16 * 60 + 30 if winter else 17 * 60 + 30
        if _advent1(j) <= tag <= dt.date(j, 12, 24) and zeit.weekday() in (4, 5): bis = 21 * 60
        return (10, f"Betrieb 8:30 bis {bis // 60}:{bis % 60:02d} Uhr") if 8 * 60 + 30 <= m <= bis else (None, f"Betrieb nur 8:30 bis {bis // 60}:{bis % 60:02d} Uhr")
    if verkehr == "Straßenbahn" and linie == "E":
        j = zeit.year; tag = zeit.date()
        advent = _advent1(j) <= tag <= dt.date(j, 12, 24) and zeit.weekday() in (5, 6)
        rennen = db.execute("select 1 from rennsitzung where substr(beginn,1,10)=? limit 1", (tag.isoformat(),)).fetchone()
        if not (advent or rennen):
            return None, "Linie E nur zu Veranstaltungen und an den Adventswochenenden (Rennen laut Rennkalender geprüft, andere Veranstaltungen nicht)"
    for v, li, tage, von, bis, takt, text in db.execute("select * from takt where verkehr=? and linie in ('', ?) order by linie desc", (verkehr, linie)):
        if verkehr == "Straßenbahn" and li == "E" and linie != "E": continue
        echt = str(zeit.weekday()) if "Nächte" in text else wt   # Nachtfahrten nach dem echten Wochentag
        if echt in tage and von <= m < bis: return takt, text + (f" ({ft})" if ft and "Nächte" not in text else "")
    return None, "laut Takt keine Fahrt"


def halte_bei(ort, n=2):
    """Die nächsten Straßenbahnhaltestellen an einem Ort: [(halt, linien, meter, minuten zu Fuß)]."""
    import math
    p = lage(ort)
    if not p: return []
    db = verbindung(); out = []
    for name, ls, x, y in db.execute("select name, linien, x, y from halt where x is not null"):
        d = math.hypot(x - p[0], y - p[1]); out.append((name, ls, round(d), round(d * 1.3 / 80), (x, y)))
    out = sorted(out, key=lambda r: r[2])[:max(n + 2, 4)]
    neu = []
    for name, ls, d, mi, xy in out:   # Fußweg auf dem Straßennetz, wo es ihn gibt
        w = weg(tuple(p), xy, "fuss")
        neu.append((name, ls, d, max(1, round(w["min"])) if w else mi))
    return sorted(neu, key=lambda r: (r[3], r[2]))[:n]


def fahrt(a, b, zeit=None):
    """Mit der Straßenbahn von a nach b: [(text)] je Möglichkeit, direkt oder mit einem Umstieg; Zeiten geschätzt."""
    db = verbindung(); out = []
    ha, hb = halte_bei(a, 2), halte_bei(b, 2)
    for ort, hs in ((a, ha), (b, hb)):   # heißt der Ort selbst wie eine Haltestelle, gehört sie dazu
        r = db.execute("select name, linien from halt where lower(name)=lower(?) and x is not null", (ort.strip(),)).fetchone()
        if r and r[0] not in [h[0] for h in hs]: hs.insert(0, (r[0], r[1], 0, 0))
    if not ha or not hb: return ["Lage eines der Orte unbekannt"]
    weg = {}
    for li, nr, halt, km, minute in db.execute("select * from linienhalt"): weg.setdefault(li, {})[halt] = minute
    rund = {li: db.execute("select fahrzeit from linie where linie=? and verkehr='Straßenbahn'", (li,)).fetchone() for li in weg}
    def dauer(li, x, y):
        d = abs(weg[li][y] - weg[li][x])
        if li == "3" and rund[li] and rund[li][0]: d = min(d, rund[li][0] - d)   # Ringlinie in beiden Richtungen
        return d
    for x, lx, dx, fx in ha:
        for y, ly, dy, fy in hb:
            if x == y: out.append((fx + fy, f"zu Fuß: {a} → {b} über {x} ist nicht sinnvoll mit der Bahn")); continue
            for li in set(lx.split()) & set(ly.split()):
                if li in weg and x in weg[li] and y in weg[li]:
                    t = dauer(li, x, y); out.append((fx + t + fy, f"Linie {li}: {fx} min zu Fuß zu {x}, {t:.0f} min Fahrt bis {y}, {fy} min zu Fuß"))
            for l1 in lx.split():
                for l2 in ly.split():
                    if l1 == l2 or l1 not in weg or l2 not in weg: continue
                    for u in set(weg[l1]) & set(weg[l2]):
                        if x in weg[l1] and y in weg[l2] and u not in (x, y):
                            t = dauer(l1, x, u) + dauer(l2, u, y)
                            out.append((fx + t + fy + 5, f"Linie {l1} bis {u}, um in Linie {l2}: {fx} min zu Fuß zu {x}, {t:.0f} min Fahrt bis {y}, {fy} min zu Fuß, Umstieg"))
    res = [t for _, t in sorted(set(out))[:4]]
    if zeit:
        tk, tx = betrieb("Straßenbahn", zeit)
        res.append(f"um {zeit:%H:%M} am {['Mo','Di','Mi','Do','Fr','Sa','So'][zeit.weekday()]}: " + (f"Takt {tk} Minuten ({tx})" if tk else tx))
    return res


def oeffnung_pruefen():
    """Ruhetag gegen eine Öffnungsangabe, die diesen Tag einschließt."""
    db = verbindung(); out = []
    for i, regeln, text, band in db.execute("select id, regeln, text, band from oeffnung where id is not null"):
        for (w,) in db.execute("select wert from eigenschaft where id=? and schluessel='ruhetag'", (i,)):
            if any(_WTAG.get(w) in t for t, *_ in json.loads(regeln)):
                n = db.execute("select name from ding where id=?", (i,)).fetchone()[0]
                out.append(f"Öffnungszeiten: {n} ({i}) hat Ruhetag {w}, [[{band}]] nennt den Tag als geöffnet: „{text[:90]}“")
    return out


def nahverkehr_pruefen():
    """Haltestellenregister gegen den Themenband: Zahl der Haltestellen, Linien ohne Beschreibung, große Lücken im Linienweg."""
    db = verbindung(); out = []
    n = db.execute("select count(*) from halt where art='Straßenbahn'").fetchone()[0]
    for quelle, t in (("Haltestellenregister", _lies(HR)), ("Themenband_Nahverkehr", _lies(NV))):
        m = re.search(r"\*\*(\d+)\*\* Haltestellen", t)
        if m and int(m[1]) != n: out.append(f"Nahverkehr: [[{quelle}]] nennt {m[1]} Haltestellen, das Register führt {n}")
    bekannt = {r[0] for r in db.execute("select linie from linie where verkehr='Straßenbahn'")}
    for name, ls in db.execute("select name, linien from halt where art='Straßenbahn'"):
        for li in ls.split():
            if li not in bekannt: out.append(f"Nahverkehr: Haltestelle {name} auf Linie {li}, die der Themenband nicht führt")
    prev = {}
    for li, nr, halt, km in db.execute("select linie, nr, halt, km from linienhalt order by linie, nr"):
        if li in prev and km - prev[li][1] > 1.6:
            out.append(f"Nahverkehr: Linie {li} zwischen {prev[li][0]} und {halt} {km - prev[li][1]:.1f} km ohne Haltestelle (Themenband: außerhalb der Stadt höchstens rund 1000 m)")
        prev[li] = (halt, km)
    return out


# ------------------------------------------------------------------ Öffnungszeiten

_WTAG = {"montag": 0, "dienstag": 1, "mittwoch": 2, "donnerstag": 3, "freitag": 4, "samstag": 5, "sonntag": 6}
_WR = r"(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)s?"
OEFFNEN = re.compile(r"(?i)\b(geöffnet|Öffnungszeit\w*|offen|Was offen ist)\b")
_SPANNE = re.compile(r"(?:von\s+)?(\d{1,2})(?:[:.](\d\d))?\s*(?:–|-|bis)\s*(\d{1,2})(?:[:.](\d\d))?\s*Uhr")
_NUR_BIS = re.compile(r"\bbis\s+(\d{1,2})(?:[:.](\d\d))?\s*Uhr")
OE_ARTEN = ("betrieb", "bauwerk", "platz", "fest", "veranstaltung", "organisation", "raum", "verein")


def _tage_aus(t):
    """Wochentage aus einem Satzteil: „dienstags bis sonntags“, „Montag bis Freitag“, „freitags und samstags“, „täglich“."""
    t = t.lower()
    m = re.search(_WR + r"\s+bis\s+" + _WR, t)
    if m: return set(range(_WTAG[m[1]], _WTAG[m[2]] + 1))
    tage = {_WTAG[d] for d in re.findall(_WR, t)}
    if tage: return tage
    if re.search(r"täglich|jeden tag|das ganze jahr", t): return set(range(7))
    if "werktags" in t: return set(range(6))
    if "wochenende" in t: return {5, 6}
    return None


def _zeitraum(t):
    t = t.lower()
    if "advent" in t: return "advent"
    m = re.search(r"(januar|februar|märz|april|mai|juni|juli|august|september|oktober|november|dezember) bis (januar|februar|märz|april|mai|juni|juli|august|september|oktober|november|dezember)", t)
    if m: return f"{m[1]}-{m[2]}"
    return ""


def oeffnung_regeln(text):
    """Satz → Regeln [(tage, von, bis, zeitraum)]; von/bis in Minuten. Ein Teil ohne Tage übernimmt die des vorigen,
    ein „bis 22 Uhr“ ohne Beginn den Beginn des vorigen Teils."""
    regeln, tage, von, zr, erste, imp = [], None, None, "", None, True   # imp: Tage nicht genannt, nur angenommen
    for teil in re.split(r";|,(?!\d)| sowie ", re.sub(r"\*\*", "", text)):
        t2 = _tage_aus(teil); z = _zeitraum(teil) or zr
        if _zeitraum(teil) and t2 is None and erste is not None: tage = erste   # „im Advent bis 20 Uhr“ gilt für die Haupttage
        zr = z
        if t2 is not None: tage = t2; imp = False
        m = _SPANNE.search(teil)
        if m:
            von = int(m[1]) * 60 + int(m[2] or 0); bis = int(m[3]) * 60 + int(m[4] or 0)
            regeln.append((tage if tage is not None else set(range(7)), von, bis, z, imp))   # letztes Feld: ohne Tagesangabe
            if erste is None: erste = regeln[-1][0]
            continue
        m = _NUR_BIS.search(teil)
        if m and von is not None:
            regeln.append((t2 if t2 is not None else (tage if tage is not None else set(range(7))), von, int(m[1]) * 60 + int(m[2] or 0), z, imp))
    return regeln


_ZW = {"sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10, "elf": 11, "zwölf": 12, "eins": 13, "zwei": 14, "drei": 15,
       "vier": 16, "fünf": 17}   # Uhrzeit in Worten; „zwei“ nach „zwölf“ ist 14 Uhr


def sprechstunden_lesen(dinge, eig):
    """Sprechstunde einer Praxis aus ihrem Band („von acht bis zwölf Sprechstunde“); werktags, „Am Wochenende hat die Praxis
    zu“ bestätigt es. Betrieb über die Fundstelle (`quelle`) des Betriebs."""
    out = []
    for i, (_, art, name, _) in dinge.items():
        if art != "betrieb" or "Praxis" not in name: continue
        for band in {v.split("#")[0] for j, k, v in eig if j == i and k == "quelle"}:
            text = _lies(os.path.join(B, band + ".md"))
            m = re.search(r"von (\w+) bis (\w+)(?: Uhr)? Sprechstunde|Sprechstunde (?:ist )?von (\w+) bis (\w+)", text)
            if not m: continue
            a_, b_ = (m[1], m[2]) if m[1] else (m[3], m[4])
            von = int(a_) if a_.isdigit() else _ZW.get(a_.lower()); bis = int(b_) if b_.isdigit() else _ZW.get(b_.lower())
            if von is None or bis is None: continue
            if bis < von: bis += 12
            satz = text[max(0, text.rfind(".", 0, m.start()) + 1):text.find(".", m.end()) + 1].strip()
            zu_ = re.search(r"[^.]*\b(?:Wochenende|Heiligabend)\b[^.]*\bhat die Praxis zu\.", text)   # „Am Wochenende und an Heiligabend hat die Praxis zu.“
            if zu_: satz = (satz + " " + zu_[0].strip())[:300]
            out.append((i, name, json.dumps([([0, 1, 2, 3, 4], von * 60, bis * 60, "", False)]), satz[:300], band, "Sprechstunde"))
            break
    return out


def oeffnung_lesen(aliase, dinge, eig, bez):
    """Öffnungszeiten aus den Bänden und Vollprofilen: [(id, name, regeln_json, text, band, anker)]."""
    namen = sorted(((a, i) for a, i in set(aliase) if dinge.get(i, (0, ""))[1] in OE_ARTEN and len(a) >= 5
                    and not re.fullmatch(r"(fb|st|dk|dv|bs)-[a-z]*-?\d+", a)), key=lambda x: (-len(x[0]), x))
    eng = [(a, i) for a, i in namen if dinge[i][1] in ("betrieb", "fest", "veranstaltung", "raum", "verein")]
    def name_in(t, liste=None, genau=False):
        kl = t.lower(); best = None
        for a, i in (liste or namen):
            if a not in kl: continue   # Vorfilter, gleiches Ergebnis
            m = re.search(r"(?<![\w-])" + re.escape(a) + r"(?![\w])", kl)
            # genau (Überschrift): „Weihnachtsmarkt am Ring“ ist nicht der Weihnachtsmarkt der Stadt
            if m and genau and re.match(r"\s+(am|an der|an den|auf der|auf dem|im|in der|vom|von der|beim|bei der)\b", kl[m.end():]): continue
            if m and (best is None or m.start() < best[0]): best = (m.start(), i)
        return best[1] if best else None
    fuehrt = {}
    for v, art, z, q in bez:
        if art == "fuehrt": fuehrt.setdefault(v, z)
    falte = lambda t: t.lower().replace("ë", "e").replace("é", "e").replace("è", "e").replace("ç", "c")
    out = []
    for pfad in sorted(glob.glob(os.path.join(B, "*.md"))):
        band = os.path.basename(pfad)[:-3]
        if band in ("Terminregister", "Ausnahmenregister", "Zahlenregister", "Vorbildband"): continue
        anker = band
        for z in _lies(pfad).split("\n"):
            h = re.match(r"^#{1,4} (.+)$", z)
            if h: anker = h[1].strip(); continue
            for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ*])", z):
                wochentage = re.match(r"\s*" + _WR.replace("s?", "") + r"s?\b", s, re.I) and z.lstrip().startswith(("- **", "**"))
                if not (OEFFNEN.search(s) or wochentage) or not (_SPANNE.search(s) or _NUR_BIS.search(s)): continue
                if band.startswith("Vollprofil_") and not re.search(r"Öffnungszeit|Geöffnet ist", s): continue   # nur die feste Angabe, nicht der Alltag
                regeln = oeffnung_regeln(s)
                if not regeln: continue
                sp = _SPANNE.search(s) or _NUR_BIS.search(s)
                klausel = re.split(r"[,;:|]|(?<=\.)\s", s[:sp.start()])[-1]   # der Satzteil vor der Uhrzeit
                subj = re.findall(r"\b(?:[Dd]er|[Dd]ie|[Dd]as)\s+([A-ZÄÖÜ][\wäöüß-]+)", klausel) or re.findall(r"\b(?:[Dd]er|[Dd]ie|[Dd]as)\s+([A-ZÄÖÜ][\wäöüß-]+)", s[:sp.start()])
                i = name_in(klausel)
                st = re.match(r"^((?:ST|DK|DV|BS)-\d+) · ", anker)
                if not i and st and st[1] in dinge: i = st[1]   # Gebäudeführer: das Bauwerk des Abschnitts
                if not i and wochentage: i = name_in(re.match(r"\s*-?\s*\*\*([^*]+)\*\*", z)[1] if re.match(r"\s*-?\s*\*\*([^*]+)\*\*", z) else "", eng)
                if not i: i = name_in(anker, eng, True)
                if not i and band.startswith("Vollprofil_"):
                    p = next((j for a, j in aliase if j.startswith("F2-P") and falte(a) == falte(band[11:].replace("_", " "))), None)
                    i = fuehrt.get(p)
                fett = re.match(r"\s*-?\s*\*\*([^*]+)\*\*", z)
                if i and i in dinge: name = dinge[i][2]
                elif wochentage and fett: name = fett[1].strip()
                elif subj and subj[-1] not in ("Markt",): name = f"{subj[-1]} ({band.replace('_', ' ')}, {re.sub(r'[*#]', '', anker).strip()})"
                else: name = re.sub(r"\*", "", anker).strip()
                out.append((i, name, json.dumps([(sorted(t), v, b, zr, imp) for t, v, b, zr, imp in regeln]), re.sub(r"\*\*", "", s.strip(" |"))[:300], band, anker))
    return out


# Pauschale Öffnungszeiten je Betriebsart (Themenband Wirtschaft und Handel, Kapitel 13, Absatz „Öffnungszeiten“).
# Zuordnung eines Betriebs zu einer Zeile über das Wort im Namen (Auslegung des Werkzeugs).
BETRIEBSART = [
    ("Bäckerei", r"Bäckerei|Konditorei|Backstube|Confiserie"),
    ("Metzgerei", r"Metzgerei"),
    ("Supermarkt", r"Supermarkt|Markt Lemieux|Wiekmarkt"),
    ("Apotheke", r"Apotheke"),
    ("Blumenladen", r"Blumen|Gärtnerei"),
    ("Kiosk", r"Kiosk|Zeitungen"),
    ("Hofladen", r"Hofladen"),
    ("Friseur", r"Friseur|Salon"),
    ("Café", r"Café|Kaffeehaus"),
    ("Gasthaus", r"Gasthaus|Gasthof|Wirtshaus|Weinstube|Restaurant|Bistro|Ratskeller"),
    ("Kneipe", r"Kneipe|\bBar\b|Pub\b|Säumerstube"),
    ("Hotel", r"Hotel|Pension|Herberge"),
    ("Tankstelle", r"Tankstelle"),
    ("Bankett und Service", r"Bankett|Catering"),   # arbeitet auf Bestellung, ohne Öffnungszeit
    ("Schornsteinfeger", r"Schornsteinfeger"),   # unterwegs von Haus zu Haus, ohne Öffnungszeit (28.12.2026)
    ("Bestattungshaus", r"Bestattungshaus"),   # Tag und Nacht erreichbar, ohne Öffnungszeit (29.12.2026)
    ("Kita", r"\bKita\b|Kindergarten"),   # Öffnungszeiten nennt der Themenband Kitas nicht (25.12.2026)
    ("Werkstatt ohne Laden", r"Bootsbau|Schmiede\b|Werft|Sägewerk|Garage|Schreinerei|Zimmerei|Tischlerei|Molkerei|Autohaus|Bauunternehmen|Baustoffe|Haustechnik|Getränkehandel"),
    ("Laden in den Gassen", r"Goldschmiede|Uhrmacher|Schuhmacherei|Schneiderei|Töpferei|Glasbläserei|Schnitzerei|Kerzenzieherei|Manufaktur|Atelier|Galerie"),
    ("Laden an den Hauptstraßen", r"Boutique|Buchhandlung|Optiker|Drogerie|Schuh|Mode|Laden|\wladen\b|General Store"),
]
LAEDEN = ("Bäckerei", "Metzgerei", "Supermarkt", "Apotheke", "Blumenladen", "Kiosk", "Hofladen", "Laden in den Gassen", "Laden an den Hauptstraßen")


_ART_BAND = {}


def betriebsart(name):
    """Betriebsart aus dem Namen, sonst aus dem Band, das den Betrieb einführt („**Zum Kuppelblick**, die Bar …“)."""
    for art, rx in BETRIEBSART:
        if re.search(rx, name): return art
    if name not in _ART_BAND:
        _ART_BAND[name] = None
        try:
            for (t,) in verbindung().execute("select text from abschnitt where text like ?", (f"%**{name}**%",)):
                m = re.search(r"\*\*" + re.escape(name) + r"\*\*,?\s+(?:die|das|der|ein|eine)\s+([A-ZÄÖÜ][\wäöüß-]+)", t)
                if m:
                    _ART_BAND[name] = next((art for art, rx in BETRIEBSART if re.search(rx, m[1])), None)
                    if _ART_BAND[name]: break
                if re.search(r"\*\*" + re.escape(name) + r"\*\*,[^,\n]{1,40},\s*\d+\s+Zimmer\b", t):   # „**Lotsenstube**, Lotsengasse, 8 Zimmer“
                    _ART_BAND[name] = "Hotel"; break
        except Exception:
            pass
    return _ART_BAND[name]


def _spannen(zelle):
    """„11:30–14:30 und 17:30–23 Uhr“ → [(690, 870), (1050, 1380)]; über Mitternacht: bis + 1440."""
    out = []
    for m in re.finditer(r"(\d{1,2})(?::(\d\d))?–(\d{1,2})(?::(\d\d))?", zelle):
        a = int(m[1]) * 60 + int(m[2] or 0); b = int(m[3]) * 60 + int(m[4] or 0)
        out.append((a, b + 1440 if b <= a else b))
    return out


def pauschal_lesen():
    """Zeilen der Tabelle → [(betriebsart, {wochentag: [(von, bis)]}, text)]; None je Tag = keine Angabe (Notdienst, nach Absprache)."""
    t = _lies(os.path.join(B, "Themenband_Wirtschaft_und_Handel.md"))
    m = re.search(r"\*\*Öffnungszeiten\.\*\*.*?\n\n(\|.*?)\n\n", t, re.S)
    if not m: return []
    out = []
    for z in m[1].split("\n")[2:]:
        c = _zellen(z)
        if len(c) < 4: continue
        zeile = {"Laden an den Hauptstraßen": "Laden an den Hauptstraßen", "Laden und Werkstatt in den Gassen": "Laden in den Gassen",
                 "Werkstatt ohne Laden": "Werkstatt ohne Laden"}
        art = next((v for k, v in zeile.items() if c[0].startswith(k)), None) or \
              next((a for a, _ in BETRIEBSART if c[0].startswith(a.split()[0]) and a not in zeile.values()), None)
        if not art: continue
        werk, sa, so = c[1], c[2], c[3]
        sa = werk if sa.startswith("ebenso") else sa; so = werk if so.startswith("ebenso") else so
        tage = {}
        for d in range(7):
            zelle = werk if d < 5 else (sa if d == 5 else so)
            if re.search(r"Notdienst|nach Absprache", zelle): tage[d] = None; continue
            if re.fullmatch(r"\s*zu\s*", zelle): tage[d] = []; continue
            sp = _spannen(re.sub(r"\d{1,2}–\d{1,2} Uhr Mittag", "", zelle))
            pause = re.search(r"(\d{1,2})–(\d{1,2}) Uhr Mittag", zelle)
            if pause:
                p0, p1 = int(pause[1]) * 60, int(pause[2]) * 60
                sp = [x for a, b in sp for x in ((a, p0), (p1, b))]
            tage[d] = sp
        if re.search(r"Ruhetag Montag|Montag Ruhetag", werk): tage[0] = []
        mb = re.search(r"Dienstag bis Freitag", werk)
        if mb: tage[0] = []
        if re.search(r"Mittwochnachmittag zu", werk): tage[2] = [(a, min(b, 12 * 60)) for a, b in tage[2] if a < 12 * 60]
        if "auch freitags" in sa: tage[4] = list(tage[5])
        out.append((art, tage, " · ".join(c)))
    return out


def _pauschal(art):
    global _PAUSCHAL
    if _PAUSCHAL is None: _PAUSCHAL = {a: (t, tx) for a, t, tx in pauschal_lesen()}
    return _PAUSCHAL.get(art)


_PAUSCHAL = None


# ------------------------------------------------------------------ Feiertage (Rahmenfestlegung, Zeile „Feiertage“)

_FEIERTAG_REGEL = [
    (r"Neujahr", lambda j: dt.date(j, 1, 1)),
    (r"Karfreitag", lambda j: _ostern(j) - dt.timedelta(days=2)),
    (r"Ostermontag", lambda j: _ostern(j) + dt.timedelta(days=1)),
    (r"1\. Mai", lambda j: dt.date(j, 5, 1)),
    (r"Christi Himmelfahrt", lambda j: _ostern(j) + dt.timedelta(days=39)),
    (r"Muttertag", lambda j: dt.date(j, 5, 1) + dt.timedelta(days=(6 - dt.date(j, 5, 1).weekday()) % 7 + 7)),
    (r"Pfingstmontag", lambda j: _ostern(j) + dt.timedelta(days=50)),
    (r"Fronleichnam", lambda j: _ostern(j) + dt.timedelta(days=60)),
    (r"Weltkindertag", lambda j: dt.date(j, 9, 20)),
    (r"Tag der Deutschen Einheit(?! ?\))", lambda j: dt.date(j, 10, 3)),
    (r"Allerheiligen", lambda j: dt.date(j, 11, 1)),
    (r"erster und zweiter Weihnachtstag|1\. Weihnachtstag", lambda j: dt.date(j, 12, 25)),
    (r"erster und zweiter Weihnachtstag|2\. Weihnachtstag", lambda j: dt.date(j, 12, 26)),
]
_FT = {}


def feiertage(jahr):
    """{Datum: Name} der Feiertage des Jahres nach der Rahmenfestlegung (nur die dort nach dem Doppelpunkt genannten)."""
    if jahr in _FT: return _FT[jahr]
    z = next((z for z in _lies(os.path.join(B, "Rahmenfestlegung.md")).split("\n") if z.startswith("| **Feiertage**")), "")
    liste = z.split(":", 1)[1] if ":" in z else ""
    out = {}
    for rx, f in _FEIERTAG_REGEL:
        m = re.search(rx, liste)
        if m:
            d = f(jahr); name = {25: "erster Weihnachtstag", 26: "zweiter Weihnachtstag"}.get(d.day) if d.month == 12 else re.sub(r"\\", "", m[0])
            out[d] = name
    _FT[jahr] = out
    return out


def feiertag(tag):
    return feiertage(tag.year).get(tag)


WEIHNACHT_ZU = ("Bäckerei", "Metzgerei", "Supermarkt", "Blumenladen", "Hofladen", "Friseur", "Laden in den Gassen",
                "Laden an den Hauptstraßen", "Werkstatt ohne Laden", "Tankstelle")   # Einzelhandel und Handwerk (Themenband Wirtschaft und Handel 13)


def offen(name, zeit):
    """Hat ein Ort zur Zeit (datetime) offen? → (True/False/None, Text). Eigene Angaben der Bände gehen vor, sonst die
    Pauschale der Betriebsart (Themenband Wirtschaft und Handel, Kapitel 13); None: keine Angabe."""
    db = verbindung()
    ids = finde(name) if not re.fullmatch(r"(F2-[A-Z]+-\d+|ST-\d+)", name) else [name]
    if not ids: ids = [i for _, i in im_text(name, OE_ARTEN)[:1]]
    # ohne Ding mit Angabe: über den Namen der Angabe („Wiekmarkt“, „Der Weihnachtsmarkt am Ring“)
    mit_angabe = [i for i in ids if db.execute("select 1 from oeffnung where id=?", (i,)).fetchone()]
    nach_name = ["name:" + n for (n,) in db.execute("select distinct name from oeffnung where id is null and (lower(name) like ? or lower(name) like ? or lower(name) like ? or lower(name) like ?)",
                     tuple(f"{art}{name.lower()}%" for art in ("", "der ", "die ", "das ")))][:1]
    ids = mit_angabe + nach_name + [i for i in ids if i not in mit_angabe]
    if betriebsart(name): ids.append("art:" + name)
    tag = zeit.date(); m = zeit.hour * 60 + zeit.minute; wt = zeit.weekday(); mon = zeit.month
    ft = feiertag(tag)
    if ft: wt = 6   # An Feiertagen gilt die Spalte Sonntag
    still = (tag.month, tag.day) in ((12, 25), (12, 26), (1, 1)) and ft
    MON = ["januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "dezember"]
    advent = _advent1(tag.year) <= tag <= dt.date(tag.year, 12, 24)
    fmt = lambda iv: " und ".join(f"{a // 60 % 24}:{a % 60:02d}–{b // 60 % 24}:{b % 60:02d}" for a, b in iv) + " Uhr"
    for i in ids:
        if i.startswith("name:"): rows = db.execute("select regeln, text, band from oeffnung where name=?", (i[5:],)).fetchall(); nm = i[5:]
        elif i.startswith("art:"): rows = []; nm = i[4:]
        else:
            rows = db.execute("select regeln, text, band from oeffnung where id=?", (i,)).fetchall()
            nm = (db.execute("select name from ding where id=?", (i,)).fetchone() or [i])[0]
        if still:   # erster und zweiter Weihnachtstag, Neujahr: Einzelhandel und Handwerk zu, eigene Schließung (Burg)
            if betriebsart(nm) in WEIHNACHT_ZU: return False, f"{ft}: Einzelhandel und Handwerk zu (Themenband Wirtschaft und Handel, Kapitel 13)"
            if any(re.search(r"Weihnachtstag und an Neujahr geschlossen", t) for _, t, _ in rows): return False, f"{ft}: geschlossen ({rows[0][2]})"
        ruhe = [w for (w,) in db.execute("select wert from eigenschaft where id=? and schluessel='ruhetag'", (i,))]
        if ruhe and _WTAG.get(ruhe[0]) == wt and not ft: return False, f"Ruhetag {ruhe[0]}"
        if rows and tag.month == 12 and tag.day == 24 and any(re.search(r"Heiligabend\b[^.]*\b(?:zu|geschlossen)\b", t_) for _, t_, _ in rows):
            return False, f"Heiligabend: geschlossen ({rows[0][2]})"
        if rows:
            passend = []
            alle_r = [r for regeln, _, _ in rows for r in json.loads(regeln)]
            genau = any(not r[4] for r in alle_r)   # gibt es Angaben mit Wochentagen, gelten Angaben ohne Tage nicht für fehlende Tage
            for regeln, text, band in rows:
                for tage, von, bis, zr, imp in json.loads(regeln):
                    if imp and genau: continue
                    if zr == "advent" and not advent: continue
                    if "-" in zr:
                        a_, b_ = (MON.index(x) + 1 for x in zr.split("-"))
                        if not (a_ <= mon <= b_ if a_ <= b_ else (mon >= a_ or mon <= b_)): continue
                    if wt in tage: passend.append((1 if zr else 0, von, bis, text, band))
            alle = " · ".join(f"{t} ({b})" for _, t, b in rows)
            if not passend: return False, f"an diesem Tag laut Band nicht geöffnet: {alle}"
            rang = max(p[0] for p in passend); oben = [p for p in passend if p[0] == rang]
            iv = [(min(p[1] for p in oben), max(p[2] for p in oben))]
            return any(a <= m < b for a, b in iv), f"geöffnet {fmt(iv)} ({oben[0][3][:120]}, {oben[0][4]})"
        art = betriebsart(nm)
        p = _pauschal(art) if art else None
        if not p: continue
        tage, ptext = p
        iv = tage.get(wt)
        gestern = tage.get((wt - 1) % 7) or []
        if any(b > 1440 and m < b - 1440 for a, b in gestern): return True, f"Pauschale {art}: vom Vortag offen bis {(max(b for a, b in gestern) - 1440) // 60}:{(max(b for a, b in gestern) - 1440) % 60:02d} Uhr"
        if iv is None: return None, f"Pauschale {art}: keine feste Zeit ({ptext})" + (f", {ft}" if ft else "")
        if art in LAEDEN and advent and wt == 5 and art not in ("Bäckerei", "Metzgerei"):
            iv = [(a, max(b, 20 * 60)) for a, b in iv[-1:]] if iv else iv
        if tag.month == 12 and tag.day == 24 and art in LAEDEN:
            ende = 12 * 60 if art == "Bäckerei" else 14 * 60
            iv = [(a, min(b, ende)) for a, b in iv if a < ende]
        if not iv: return False, f"Pauschale {art}: an diesem Tag zu"
        return any(a <= m < b for a, b in iv), f"Pauschale {art}: {fmt(iv)}{' wie sonntags, ' + ft if ft else ''} (Themenband Wirtschaft und Handel, Kapitel 13)"
    return None, "keine Öffnungszeiten in den Bänden"


# ------------------------------------------------------------------ Wissensstand: wer was weiß (Chronik und Nachrichten)

STOPP_WISSEN = set("""diese dieser dieses einem einen einer eines seine seiner seinem seinen ihren ihrer ihrem ihre dabei danach dann
noch schon wieder gegen unter über durch zwischen neben hinter während bevor nachdem damit sodass zusammen ebenfalls heute
morgen abends morgens mittags nachts später zuerst zurück hinauf hinunter herein heraus kommt kommen fährt fahren steht stehen
sitzt sitzen bleibt bleiben macht machen nimmt nehmen trifft treffen gibt geben sagt sagen schreibt schreiben bringt bringen
letzte letzten ersten erste zweite zweiten offen""".split())


def wissen(name, bis=None):
    """Was eine Person bis zur Zeit weiß: [(zeit, art, id, text, wie)]; wie = dabei, aus der Ferne (per Chat, am Telefon),
    geschrieben, gelesen."""
    db = verbindung(); ids = finde(name) if not re.fullmatch(r"F2-P-\d+", name) else [name]
    if not ids:
        ids = list({p for (p,) in db.execute("select distinct von from beziehung where art in ('beteiligt_an','sendet')")
                    if (db.execute("select name from ding where id=?", (p,)).fetchone() or [""])[0].lower().replace("dr. ", "").split()[0] == name.lower().strip()})
    out = []
    e = lambda i, k: (db.execute("select wert from eigenschaft where id=? and schluessel=?", (i, k)).fetchone() or [""])[0]
    def zeit(i):
        d, u = e(i, "datum"), e(i, "uhrzeit")
        return f"{d} {int(u.split(':')[0]):02d}:{u.split(':')[1]}" if re.match(r"\d{1,2}:\d\d", u) else d
    for p in ids:
        da = {(k, s) for k, s in db.execute("select kapitel, strang from aufenthalt where person=?", (p,))}
        for (g,) in db.execute("select zu from beziehung where von=? and art='beteiligt_an'", (p,)):
            z = zeit(g)
            if bis and z > bis: continue
            zu = db.execute("select kapitel, strang from chronikzuordnung where geschehen=?", (g,)).fetchone()
            wie = "dabei" if zu and (zu[0], zu[1]) in da else "aus der Ferne"
            out.append((z, "geschehen", g, db.execute("select name from ding where id=?", (g,)).fetchone()[0], wie))
        for art, sql in (("geschrieben", "select zu from beziehung where von=? and art='sendet'"), ("gelesen", "select von from beziehung where zu=? and art='an'")):
            for (n,) in db.execute(sql, (p,)):
                z = zeit(n)
                if bis and z > bis: continue
                out.append((z, "nachricht", n, db.execute("select name from ding where id=?", (n,)).fetchone()[0], art))
    if ids and not _IM_GESPRAECH:
        out += _gehoert(ids, bis, {x[2] for x in out})
    return sorted(set(out))


_IM_GESPRAECH = []   # Schutz gegen Rekursion


def _gehoert(ids, bis, bekannt):
    """Stufe „im Gespräch“ (Simon, 22.12.2026): Wer im Strang mit jemandem zusammen ist, der eine frühere Chronikzeile weiß,
    und in der wörtlichen Rede dieses Strangs fallen zwei Kennwörter der Zeile, weiß sie ab Beginn des Strangs.
    Nur anwesend sein reicht nicht."""
    db = verbindung(); ww = wissensworte(); out = []; _IM_GESPRAECH.append(1)
    try:
        strs = sorted({(v, k, s) for p in ids for v, k, s in db.execute("select von, kapitel, strang from aufenthalt where person=?", (p,))
                       if not bis or v <= bis})
        andere_w = {}
        for von, kap, nr in strs:
            andere = {q for (q,) in db.execute("select person from aufenthalt where kapitel=? and strang=?", (kap, nr)) if q not in ids}
            if not andere: continue
            rede = " ".join(re.findall(r"„([^“]+)“|\"([^\"]+)\"", _strang_text(kap, nr)) and
                            [a or b for a, b in re.findall(r"„([^“]+)“|\"([^\"]+)\"", _strang_text(kap, nr))]).lower()
            if not rede: continue
            for q in andere:
                if q not in andere_w: andere_w[q] = wissen(q)
                for z, art, g, text, wie in andere_w[q]:
                    if art != "geschehen" or g in bekannt or z >= von: continue
                    kw = ww.get(g, set())
                    if len([w for w in kw if w in rede]) >= 2:
                        bekannt.add(g); out.append((von, "geschehen", g, text, f"im Gespräch ({kap}, Strang {nr})"))
    finally:
        _IM_GESPRAECH.pop()
    return out


def wissensworte():
    """Kennwörter je Chronikzeile: Hauptwörter ab 6 Buchstaben, ohne Namen und Füllwörter, die in höchstens zwei Zeilen stehen."""
    global _WW
    if _WW is not None: return _WW
    db = verbindung()
    namen = {w.lower() for (n,) in db.execute("select name from ding where art='person'") for w in n.split()}
    je = {}
    for i, t in db.execute("select id, name from ding where art='geschehen'"):
        je[i] = {w.lower() for w in re.findall(r"(?<![.:!?] )\b[A-ZÄÖÜ][a-zäöüß-]{5,}", t)} - STOPP_WISSEN - namen   # Hauptwörter
    zahl = {}
    for ws in je.values():
        for w in ws: zahl[w] = zahl.get(w, 0) + 1
    _WW = {i: {w for w in ws if zahl[w] <= 2} for i, ws in je.items()}
    return _WW


_WW = None


def wer_weiss(geschehen, bis=None):
    """Personen, die von einer Chronikzeile wissen (beteiligt, auch aus der Ferne)."""
    db = verbindung()
    return {p for (p,) in db.execute("select von from beziehung where zu=? and art='beteiligt_an'", (geschehen,))}


SIEBEN = ["Simon Bartel", "Josefine Moulin", "Seraphina Hudson", "Levi Keogh", "Fiora Lozano", "Élianne Beauchamp"]   # Hauptfiguren von Firbrook II (seit 28.12.2026); neue kommen hier und in szene.py dazu


def _vp_person(band):
    """Name der Hauptfigur zu einem Band „Vollprofil_…“ (Dateiname ohne Akzente und Apostroph)."""
    k = band[len("Vollprofil_"):].replace("_", " ")
    norm = lambda t: t.replace("'", "").replace("’", "").replace("ë", "e").replace("é", "e").lower()
    return next((n for n in SIEBEN if norm(n) == norm(k)), k)


def netze_lesen(aliase, dinge):
    """Verbindungen (A ↔ B / A → B) aus Privatem Netz, Umfeld und Örtlichen Netzen; Spitznamen; Running Gags; Ortsspitznamen."""
    personen = {}
    for a_, i in aliase:
        if i.startswith("F2-P") and " " in a_: personen.setdefault(a_, i)
    sieben = {n.split()[0].lower(): personen.get(n.lower()) for n in SIEBEN}
    vor = {}
    for a_, i in personen.items(): vor.setdefault(a_.split()[0], set()).add(i)
    def person(t, kontext=None):
        t = re.sub(r"\*\*|\[\[[^|\]]*\||\]\]|\[\[|\(\d+\)|^(Dr\.|Prof\.)\s+", "", t).strip(" .,;:").lower()
        if not t: return None
        if t in personen: return personen[t]
        if t in sieben and sieben[t]: return sieben[t]
        if kontext and t.split()[0] == kontext.split()[0].lower(): return personen.get(kontext.lower())
        if " " not in t and len(vor.get(t, ())) == 1: return next(iter(vor[t]))
        return None
    out = {"verbindung": [], "spitzname": [], "gag": [], "ortsalias": []}
    dateien = [os.path.join(ERZ, "Privates_Netz_Firbrook.md"), os.path.join(ERZ, "Privates_Netz_Firbrook_Umfeld.md")] + \
              sorted(glob.glob(os.path.join(B, "Oertliches_Netz_*.md")))
    for datei in dateien:
        band = os.path.basename(datei)[:-3]; eigner = None; kopf = ""
        for z in _lies(datei).split("\n"):
            h = re.match(r"^(#{2,4})\s+(.+?)\s*$", z)
            if h:
                kopf = h[2]; m = re.match(r"\d+ · (.+)$", h[2])
                if m and person(m[1]): eigner = m[1]
                continue
            # Tabellenzeilen „A ↔ B | Grund“ oder Listen „- **A ↔ B** — Grund“ / „**A ↔ B.** Text“
            m = re.match(r"^\|\s*(.+?)\s+(↔|→)\s+(.+?)\s*\|\s*(.*?)\s*\|(?:\s*(.*?)\s*\|)?\s*$", z) or \
                re.match(r"^\s*-?\s*\*\*(.+?)\s+(↔|→)\s+(.+?)\.?\*\*\.?\s*[—–-]?\s*(.*)$", z)
            if not m: continue
            a_, b_ = person(m[1], eigner), person(m[3], eigner)
            if not a_ or not b_: continue
            stufe = m[4].strip() if len(m.groups()) >= 5 and m[5] is not None and m[4] in ("tragend", "vorhanden", "lose") else \
                    ("tragend" if "Tragend" in kopf else "vorhanden" if "Vorhanden" in kopf else "lose" if "Lose" in kopf else "")
            grund = (m[5] if len(m.groups()) >= 5 and m[5] is not None else m[4] or "").strip()[:300]
            out["verbindung"].append((a_, b_, m[2], stufe, grund, f"{band}#{kopf}"))
    # Spitznamen: Tabelle „Person | Wie sie genannt wird | Von wem | Wer nicht“
    for z in _lies(os.path.join(ERZ, "Privates_Netz_Firbrook.md")).split("\n"):
        c = _zellen(z) if z.startswith("|") else []
        if len(c) >= 4:
            p = person(c[0])
            if not p: continue
            for n in re.findall(r"„([^“]{1,20})“", c[1]):
                if " " in n and not re.fullmatch(r"die \d+.*|der .*", n): pass
                von = c[2].strip(); nicht = c[3].strip() if len(c) > 3 else ""
                out["spitzname"].append((p, n, von, nicht, "Privates_Netz_Firbrook#6 · Spitznamen und Anreden"))
    # Running Gags: Abschnitt „Laufende Späße und Rituale“ der Netze
    for datei in dateien:
        band = os.path.basename(datei)[:-3]; gruppe = None; drin = False
        for z in _lies(datei).split("\n"):
            h = re.match(r"^(#{2,4})\s+(.+?)\s*$", z)
            if h:
                if len(h[1]) == 2: drin = "Späße" in h[2] or "Rituale" in h[2] or "Running" in h[2]
                gruppe = h[2]; continue
            m = re.match(r"^\s*-\s+\*\*(.+?)\*\*\s*(.*)$", z)
            if drin and m:
                text = m[2]
                wer = []
                for w in re.findall(r"[A-ZÀ-ÖØ-Þ][\wäöüßéèëç'-]+(?: [A-ZÀ-ÖØ-Þ][\wäöüßéèëç'-]+)?", m[1] + " " + text):
                    i = person(w) or person(w.split()[0]) if w.split()[0].lower() in sieben else person(w)
                    if i and i not in wer: wer.append(i)
                out["gag"].append((m[1].strip(" .“„"), gruppe, ",".join(wer), text[:400], f"{band}#{gruppe}"))
    # Ortsspitznamen aus dem Projektblatt Dialog („der Acker“ = Stadion)
    ziel = {a_: i for a_, i in aliase if not i.startswith(("F2-P", "F2-T"))}
    for z in _lies(os.path.join(ERZ, "Projektblatt_Dialog_Firbrook.md")).split("\n"):
        c = _zellen(z) if z.startswith("|") else []
        if len(c) >= 2 and "[[" in c[0] and re.match(r"\*\*(der|die|das) ", c[1]):
            ort = re.sub(r"\[\[([^|\]]+).*", r"\1", c[0]).strip("[ \\").lower()
            if ort in ziel:
                sp = c[1].strip("* ").lower()
                out["ortsalias"] += [(sp, ziel[ort]), (re.sub(r"^(der|die|das) ", "", sp), ziel[ort])]
    return out


def _sr_nummer(strassen_sr, hausnummern, st, h, r=40):
    """Lage der Hausnummer h an der Straße st nach dem Straßenregister: zuerst die zugeordnete Nummer, sonst eine Nummer h
    ohne Zuordnung höchstens r m vom Straßenverlauf (die Ketten des Registers lassen 824 Nummern offen). None, wenn keine."""
    k = st.lower()
    def gleich(n):   # Kartennummer „13–14“ deckt 13 und 14
        if n == h: return True
        r = re.match(r"^(\d+)[–-](\d+)$", str(n)); z = re.match(r"^\d+", h)
        return bool(r and z and int(r[1]) <= int(z[0]) <= int(r[2]))
    for x, y, n, s_ in hausnummern:
        if s_ and s_.lower() == k and gleich(n): return (x, y, "zugeordnet")   # Straße zuerst prüfen (schneller, gleiches Ergebnis)
    verl = next((v["verlauf"] for n, v in strassen_sr.items() if n.lower() == k), None)
    if not verl: return None
    best = None
    for x, y, n, s_ in hausnummern:
        if n != h or s_: continue
        d = min(math.hypot(ax + (bx - ax) * t - x, ay + (by - ay) * t - y)
                for p in verl for (ax, ay), (bx, by) in zip(p[:-1], p[1:])
                for t in [max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / (((bx - ax) ** 2 + (by - ay) ** 2) or 1)))])
        if d <= r and (best is None or d < best[0]): best = (d, x, y)
    return (best[1], best[2], f"nach Lage, {best[0]:.0f} m von der Straße") if best else None


def _veraltet():
    if not os.path.exists(DB): return True
    t = os.path.getmtime(DB)
    quellen = sorted(glob.glob(os.path.join(B, "*.md"))) + sorted(glob.glob(os.path.join(ERZ, "*.md"))) + [os.path.join(HIER, "personen_ids.json")] + \
              sorted(glob.glob(os.path.join(WELT, "Geschichten", "**", "*.md"), recursive=True)) + sorted(glob.glob(os.path.join(WELT, "Garderobe", "*.md"))) + \
              [os.path.join(HIER, "ergebnisse_2026_27.json"), os.path.join(HIER, "namen_vorrat.json"), os.path.join(HIER, "Strassenregister.json"), os.path.join(HIER, "planraeume.json")] + \
              [os.path.join(WELT, "Plaene", f) for f in ("Gesteinskarte.svg", "Lawinenkarte.svg", "Schutzgebietskarte.svg")] + \
              sorted(glob.glob(os.path.join(LF, "*.md")))
    return any(os.path.getmtime(q) > t for q in quellen)


_c = None
def verbindung():
    global _c
    if _c is None:
        if _veraltet(): bauen(still=True)
        _c = sqlite3.connect(DB); _c.row_factory = sqlite3.Row
    return _c


# ------------------------------------------------------------------ abfragen

def finde(name):
    db = verbindung(); n = name.strip()
    if re.fullmatch(r"(F2-[A-Z]+-\d+|ST-\d+)", n): return [n] if db.execute("select 1 from ding where id=?", (n,)).fetchone() else []
    return [r[0] for r in db.execute("select distinct id from alias where name=?", (n.lower(),))]


def im_text(text, arten=None):
    """Dinge, deren Name (oder mehrwortiger Alias) im Text steht, längste Namen zuerst: [(name, id)]."""
    db = verbindung(); klein = text.lower(); out = []; belegt = []
    sql = "select a.name, a.id from alias a join ding d on d.id=a.id where length(a.name) >= 4"
    if arten: sql += " and d.art in (%s)" % ",".join("?" * len(arten))
    for name, i in sorted((tuple(r) for r in db.execute(sql, list(arten or []))), key=lambda x: (-len(x[0]), x)):
        if re.fullmatch(r"fb-[a-z]+-\d+", name): continue
        if name not in klein: continue   # Vorfilter, gleiches Ergebnis
        for m in re.finditer(r"(?<![\w-])" + re.escape(name) + r"(?![\w])", klein):   # nicht als Ende eines Bindestrichworts („Aubry-Ring“)
            if any(a <= m.start() < b for a, b in belegt): continue
            belegt.append((m.start(), m.end())); out.append((name, i)); break
    return out


def ding(i):
    db = verbindung(); r = db.execute("select * from ding where id=?", (i,)).fetchone()
    if not r: return None
    d = dict(r)
    d["aliase"] = [x[0] for x in db.execute("select name from alias where id=? order by name", (i,))]
    d["eigenschaften"] = {}
    for k, v in db.execute("select schluessel, wert from eigenschaft where id=?", (i,)): d["eigenschaften"].setdefault(k, []).append(v)
    name = lambda j: (db.execute("select name from ding where id=?", (j,)).fetchone() or [j])[0]
    d["beziehungen"] = [(a, z, name(z)) for a, z in db.execute("select art, zu from beziehung where von=?", (i,))]
    d["rueckwaerts"] = [(a, v, name(v)) for a, v in db.execute("select art, von from beziehung where zu=?", (i,))]
    d["fundstellen"] = [tuple(x) for x in db.execute("select band, anker, zeile from fundstelle where id=? order by band, zeile", (i,))]
    return d


def suche(woerter, band=None, n=10):
    db = verbindung(); q = " ".join(f'"{w}"' for w in re.findall(r"[\wäöüß-]+", woerter))
    sql = "select a.band, a.anker, a.von, snippet(abschnitt_fts, 0, '»', '«', ' … ', 18) from abschnitt_fts f join abschnitt a on a.nr=f.rowid where abschnitt_fts match ?"
    arg = [q]
    if band: sql += " and a.band=?"; arg.append(band)
    return [tuple(r) for r in db.execute(sql + " order by rank limit ?", arg + [n])]


def _drucke_ding(i):
    d = ding(i)
    print(f"{d['id']} · {d['art']} · {d['name']}" + (f" · {d['notiz']}" if d["notiz"] else ""))
    al = [a for a in d["aliase"] if a != d["name"].lower()]
    if al: print("  Namen:", ", ".join(al[:12]))
    for k, v in d["eigenschaften"].items(): print(f"  {k}: {' · '.join(v)[:200]}")
    for a, z, n in d["beziehungen"]: print(f"  → {a}: {n} ({z})")
    for a, v, n in d["rueckwaerts"][:25]: print(f"  ← {a}: {n} ({v})")
    if len(d["rueckwaerts"]) > 25: print(f"  ← … {len(d['rueckwaerts']) - 25} weitere")
    fs = d["fundstellen"]; bands = {}
    for b, a, z in fs: bands.setdefault(b, []).append(z)
    print(f"  Fundstellen: {len(fs)} in {len(bands)} Bänden: " + " · ".join(f"{b} ({len(z)})" for b, z in sorted(bands.items(), key=lambda x: -len(x[1]))[:10]))


# ------------------------------------------------------------------ Prüfungen (nur melden, nie ändern)

EINHEIT = (r"Einwohner(?:innen)?|Mitglieder|Betten|Sitzplätze|Stehplätze|Stellplätze|Plätze|Zimmer|Wohnungen|Beschäftigte|"
           r"Mitarbeitende|Schülerinnen und Schüler|Schüler|Kinder|Einsatzkräfte|Aktive|Fahrzeuge|Glocken|Stufen|Fenster|"
           r"Meter hoch|m hoch|Meter lang|m lang|Höhenmeter|Zuschauer|Gäste")


def motorsport_pruefen():
    """Starterfelder gegen sich selbst, Vereinsbuch Motorsport, Neulinge, Alter; Rennkalender: Sitzungen zur selben Zeit."""
    db = verbindung(); out = []
    q = lambda sql, *a: [tuple(r) for r in db.execute(sql, a).fetchall()]
    for serie, nr, n in q("select serie, nr, count(distinct team || wagen) from startplatz group by serie, nr having count(distinct team || wagen) > 1"):
        out.append(f"Starterfelder {serie}: Startnummer {nr} an {n} Wagen vergeben")
    for serie, f, nrs in q("select serie, fahrer, group_concat(distinct nr) from startplatz group by serie, fahrer having count(distinct nr) > 1"):
        out.append(f"Starterfelder {serie}: {f} in mehreren Wagen (#{nrs})")
    for f, serie, a_, p in q("select fahrer, serie, alter_, person from startplatz where person is not null and alter_ is not null"):
        w = db.execute("select wert from eigenschaft where id=? and schluessel='alter'", (p,)).fetchone()
        if w and w[0].isdigit() and not 0 <= a_ - int(w[0]) <= 1:
            out.append(f"Starterfelder {serie}: {f} ({a_}), laut Personeneintrag {w[0]} Jahre")
    vb = _lies(os.path.join(B, "Vereinsbuch_Motorsport.md"))
    for name, nr in re.findall(r"^\*\*([^*(]+?) \(\d+\), Fahrer(?:in)?, Startnummer (\d+)\*\*", vb, re.M):
        nrs = [x for (x,) in q("select distinct nr from startplatz where fahrer=?", name.strip())]
        if not nrs: out.append(f"Vereinsbuch Motorsport: {name.strip()} (Startnummer {nr}) steht in keinem Starterfeld")
        elif nr not in nrs: out.append(f"Vereinsbuch Motorsport: {name.strip()} Startnummer {nr}, im Starterfeld #{', #'.join(nrs)}")
    for i, tn in q("select id, name from ding where art='team'"):
        for (nrs,) in q("select wert from eigenschaft where id=? and schluessel='vb_startnummern'", i):
            soll = set(re.findall(r"\d+", nrs)); ist = {x for (x,) in q("select distinct nr from startplatz where team_id=?", i)}
            if ist and soll != ist: out.append(f"Vereinsbuch Motorsport, {tn}: Startnummern {', '.join(sorted(soll, key=int))}, im Starterfeld {', '.join(sorted(ist, key=int))}")
    try:
        import motorsport as M
        for jahr, namen in M.neulinge().items():
            for n in namen:
                if not q("select 1 from startplatz where serie='Formelserie' and fahrer=?", n): out.append(f"Starterfelder: Neuling {jahr} {n} nicht im Feld der Formelserie")
    except Exception:
        pass
    rs = q("select serie, lauf, name, beginn, ende from rennsitzung order by beginn")
    for k, a_ in enumerate(rs):
        for b_ in rs[k + 1:]:
            if b_[3] >= a_[4]: break
            if b_[0] != a_[0]: out.append(f"Rennkalender: {a_[1]}, {a_[2]} ({a_[3][5:]}–{a_[4][11:]}) und {b_[1]}, {b_[2]} ({b_[3][11:]}–{b_[4][11:]}) zur selben Zeit auf der Strecke")
    return out


def wetter_pruefen():
    """Wetterchronik gegen die Chronik der Geschichte: reicht sie bis zum letzten erzählten Tag, stimmen die Festlegungen."""
    db = verbindung(); out = []
    letzt = db.execute("select max(wert) from eigenschaft e join ding d on d.id=e.id where d.art='geschehen' and e.schluessel='datum'").fetchone()[0]
    bis = db.execute("select max(datum) from wetter").fetchone()[0]
    if letzt and (not bis or bis < letzt):
        out.append(f"Wetterchronik reicht nur bis {bis}, die Chronik schon bis {letzt} (wetter.py chronik neu rechnen)")
    for datum, uhr, ort, was, kap in db.execute("select * from wetter_fest").fetchall():
        try: w = wetter_am(datum, uhr if re.fullmatch(r"\d{1,2}:\d{2}", uhr or "") else None)
        except Exception: continue
        if w["quelle"] != "Wetterchronik": continue
        for teil in [x.strip().lower() for x in was.split(";") if x.strip()]:
            v = _grad(teil); hz = re.search(r"(\d+)\s*cm", teil); falsch = None
            if teil.startswith("schneehöhe") and hz and abs(w["hoehe"] - int(hz[1])) > 2: falsch = f"Schneehöhe {w['hoehe']} cm"
            elif teil.startswith("neuschnee") and hz and abs(w["neu"] - int(hz[1])) > 1: falsch = f"Neuschnee {w['neu']} cm"
            elif teil.startswith("höchstwert") and v is not None and abs(w["tmax"] - v) > 1: falsch = f"Höchstwert {w['tmax']:.0f} °C"
            elif teil.startswith("tiefstwert") and v is not None and abs(w["tmin"] - v) > 1: falsch = f"Tiefstwert {w['tmin']:.0f} °C"
            elif v is not None and "temp" in w and abs(w["temp"] - v) > 1.5: falsch = f"um {uhr} gerechnet {w['temp']:.0f} °C"
            elif teil == "trocken" and w["art"] != "trocken": falsch = w["wort"]
            elif teil in ("schnee", "regen") and w["art"].lower() != teil: falsch = w["wort"]
            elif teil in ("klar", "sonnig") and w["wolken"] not in ("klar", "heiter"): falsch = w["wort"]
            elif teil in ("bewölkt", "bedeckt") and w["wolken"] in ("klar", "heiter"): falsch = w["wort"]
            if falsch: out.append(f"Wetterchronik {datum}: festgelegt „{teil}“ ({kap}), die Zeile zeigt {falsch} (wetter.py chronik neu rechnen)")
    return out


def pruefen():
    """Doppelt angelegte Personen und abweichende Zahlen zu demselben Ding. Ausgabe: Liste von Befunden (Text)."""
    db = verbindung(); out = []
    # 1 Personen, die ohne Titel gleich heißen, aber zwei Kennungen haben
    titel = re.compile(r"^(dr\.|prof\.|abt|äbtissin|bruder|schwester|pater|mutter|fürst|fürstin|graf|gräfin|ritter|sir|lady)\s+")
    nach = {}
    for i, name in db.execute("select id, name from ding where art='person'"):
        nach.setdefault(titel.sub("", name.lower()), []).append((i, name))
    for k, v in sorted(nach.items()):
        if len(v) > 1:
            jahre = {i: [w for (w,) in db.execute("select wert from eigenschaft where id=? and schluessel in ('alter','geburtsjahr','zeit')", (i,))] for i, _ in v}
            out.append("Person doppelt? " + " · ".join(f"{n} ({i}; {', '.join(jahre[i]) or 'ohne Alter'})" for i, n in v))
    # 2 Person mit mehreren Wohnadressen
    for i, n, adr in db.execute("""select p.id, p.name, group_concat(distinct a.name) from beziehung b join ding p on p.id=b.von
                                    join ding a on a.id=b.zu where b.art='wohnt_in' group by p.id having count(distinct b.zu) > 1"""):
        out.append(f"Wohnt an mehreren Adressen? {n} ({i}): {adr}")
    # 3 Wohnort und Viertel der Stichwortnotiz passen nicht zusammen (Wohnort ein Viertel, oder Adresse an einer Straße in einem Viertel)
    def viertel_von(j, tiefe=0):
        art = db.execute("select art from ding where id=?", (j,)).fetchone()
        if not art or tiefe > 3: return None
        if art[0] == "viertel": return j
        for (z,) in db.execute("select zu from beziehung where von=? and art in ('liegt_an','liegt_in')", (j,)):
            v = viertel_von(z, tiefe + 1)
            if v: return v
        return None
    for p_, n, w, wn in db.execute("""select p.id, p.name, b.zu, a.name from beziehung b join ding p on p.id=b.von join ding a on a.id=b.zu
                                      where b.art='wohnt_in'"""):
        v = viertel_von(w); vs = [z for (z,) in db.execute("select zu from beziehung where von=? and art='wohnt_in_viertel'", (p_,))]
        if v and vs and v not in vs:
            vn = ", ".join(db.execute("select name from ding where id=?", (z,)).fetchone()[0] for z in vs)
            out.append(f"Wohnort und Viertel passen nicht: {n} ({p_}) wohnt laut Band in {wn}, die Stichwortnotiz führt {vn}")
    # 4 Zahlen zu demselben Ding mit derselben Einheit, verschieden
    namen = [(a, i) for a, i in db.execute("select a.name, a.id from alias a join ding d on d.id=a.id where d.art not in ('person','termin') and length(a.name) >= 6")]
    werte = {}
    rx = re.compile(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})*|\d+)(?:,\d+)?\s+(" + EINHEIT + r")\b")
    for band, anker, von, text in db.execute("select band, anker, von, text from abschnitt where band not like 'Vollprofil%'"):
        for k, satz in enumerate(re.split(r"(?<=[.;!?])\s+|\n", text)):
            if not rx.search(satz): continue
            kl = satz.lower(); dinge = list({i for a, i in namen if a in kl})
            if not dinge:   # kein Ding im Satz: das Ding der Abschnittsüberschrift
                dinge = list({i for a, i in namen if a in anker.lower()})
            if len(dinge) != 1: continue   # nur eindeutige Sätze: genau ein Ding
            for m in rx.finditer(satz):
                vor = satz[max(0, m.start() - 12):m.start()].lower()
                if re.search(r"(über|unter|bis zu|mehr als|knapp|je|pro|von|bis|und|zwischen|weitere|zusätzlich)\s*$", vor): continue
                werte.setdefault((dinge[0], m[2].replace("m hoch", "Meter hoch").replace("m lang", "Meter lang")), {}).setdefault(m[1], []).append(f"[[{band}#{anker}]]")
    # Tabellen: erste Spalte ein Ding, Spaltenkopf eine Größe, Zelle eine reine Zahl
    groesse = re.compile(r"einwohner|mitglieder|betten|plätze|zimmer|wohnungen|beschäftigte|schüler|kinder|aktive|fahrzeuge|"
                         r"glocken|höhe|baujahr|gegründet|fläche|länge|zuschauer|gäste|stellplätze|haushalte|kräfte", re.I)
    alias_genau = {}
    for a_, i in db.execute("select a.name, a.id from alias a join ding d on d.id=a.id where d.art not in ('termin','adresse')"):
        alias_genau.setdefault(a_, set()).add(i)
    for band, anker, von, text in db.execute("select band, anker, von, text from abschnitt where band not like 'Vollprofil%'"):
        kopf = None
        for z in text.split("\n"):
            if not z.startswith("|"): kopf = None; continue
            zellen = _zellen(z)
            if kopf is None: kopf = zellen; continue
            if set(z.replace("|", "").strip()) <= set("-: "): continue
            erste = re.sub(r"\*\*|\[\[|\]\]|\\", "", zellen[0]).split("|")[-1].strip().lower()
            ids = alias_genau.get(erste, set())
            if len(ids) != 1: continue
            i = next(iter(ids))
            for h, c in zip(kopf[1:], zellen[1:]):
                if not groesse.search(h): continue
                m = re.fullmatch(r"(?:ca\.\s*|rund\s*)?(\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?\s*(m|m²|km|ha)?", c.replace("\u202f", " ").strip())
                if m:
                    werte.setdefault((i, re.sub(r"\s+", " ", h.lower().strip("* "))), {}).setdefault(m[1], []).append(f"[[{band}#{anker}]]")
    # 5 Baujahr im Text gegen die Zeitangabe des Bauwerks
    bau = re.compile(r"\b(?:erbaut|gebaut|errichtet|fertiggestellt|eingeweiht|vollendet)\s+(?:um |im Jahr |ab |bis )?(\d{3,4})\b|\b(\d{3,4})\s+(?:erbaut|gebaut|errichtet|fertiggestellt|eingeweiht|vollendet)\b")
    zeit = {i: " ".join(w for (w,) in db.execute("select wert from eigenschaft where id=? and schluessel='zeit'", (i,)))
            for (i,) in db.execute("select id from ding where art='bauwerk'")}
    bnamen = [(a, i) for a, i in namen if i in zeit and zeit[i]]
    gemeldet = set()
    for band, anker, von, text in db.execute("select band, anker, von, text from abschnitt where band not in ('Geschichtsbuch','Vorbildband')"):
        for satz in re.split(r"(?<=[.;!?])\s+|\n", text):
            for m in bau.finditer(satz):
                jahr = m[1] or m[2]; kl = satz.lower()
                ds = list({i for a, i in bnamen if a in kl})
                if len(ds) != 1: continue
                i = ds[0]; z = zeit[i]
                jahre = [int(x) for x in re.findall(r"\b\d{3,4}\b", z)]
                if jahre and str(jahr) not in z and not (min(jahre) - 5 <= int(jahr) <= max(jahre) + 5) and (i, jahr) not in gemeldet:
                    gemeldet.add((i, jahr)); name = db.execute("select name from ding where id=?", (i,)).fetchone()[0]
                    out.append(f"Baujahr weicht ab: {name} ({i}) laut Gebäudeführer {z}; [[{band}#{anker}]] nennt {jahr}")
    # 6 Betriebe: mehrere, die ihn führen; mehrere Adressen; verschiedene Ruhetage
    for i, n, wer in db.execute("""select d.id, d.name, group_concat(distinct p.name) from beziehung b join ding d on d.id=b.zu join ding p on p.id=b.von
                                    where b.art='fuehrt' and d.art='betrieb' group by d.id having count(distinct b.von) > 1"""):
        out.append(f"Betrieb mit mehreren, die ihn führen: {n} ({i}): {wer}")
    for schl, text in (("adresse", "Adressen"), ("ruhetag", "Ruhetage")):
        for i, n, w in db.execute(f"""select d.id, d.name, group_concat(distinct e.wert) from eigenschaft e join ding d on d.id=e.id
                                      where e.schluessel='{schl}' and d.art='betrieb' group by d.id having count(distinct e.wert) > 1"""):
            out.append(f"Betrieb mit verschiedenen {text}: {n} ({i}): {w}")
    for i, n, w in db.execute("""select p.id, p.name, group_concat(distinct d.name) from beziehung b join ding p on p.id=b.von join ding d on d.id=b.zu
                                 where b.art='fuehrt' and d.art='betrieb' group by p.id having count(distinct b.zu) > 1"""):
        out.append(f"Person führt mehrere Betriebe (gewollt?): {n} ({i}): {w}")
    # 7 Familie: Altersabstand, Widersprüche zwischen Bänden, mehr als zwei Eltern
    gj = {}
    for i, k_, w in db.execute("select id, schluessel, wert from eigenschaft where schluessel in ('geburtsjahr','alter') and id like 'F2-P%'"):
        if str(w).isdigit():
            if k_ == "geburtsjahr": gj[i] = int(w)
            else: gj.setdefault(i, BEZUGSJAHR - int(w))
    nm = lambda j: db.execute("select name from ding where id=?", (j,)).fetchone()[0]
    rel = {}
    for v, art, z, q in db.execute("select von, art, zu, group_concat(distinct quelle) from beziehung where art in ('elternteil_von','grosselternteil_von','geschwister_von','ehe_mit') group by von, art, zu"):
        rel.setdefault(frozenset((v, z)), set()).add((art, v, z, q))
        if v in gj and z in gj:
            d = gj[z] - gj[v]
            if art == "elternteil_von" and not 14 <= d <= 60:
                out.append(f"Altersabstand Eltern–Kind: {nm(v)} ({gj[v]}) und {nm(z)} ({gj[z]}): {d} Jahre ({q})")
            if art == "grosselternteil_von" and d < 30:
                out.append(f"Altersabstand Großeltern–Enkel: {nm(v)} ({gj[v]}) und {nm(z)} ({gj[z]}): {d} Jahre ({q})")
    for paar, r in rel.items():
        arten = {(a_, v) for a_, v, z, q in r}
        nur = {a_ for a_, v in arten}
        widerspruch = len(nur - {"ehe_mit"}) > 1 or ("ehe_mit" in nur and len(nur) > 1) or \
            any(a_ == "elternteil_von" for a_, v in arten) and len({v for a_, v in arten if a_ == "elternteil_von"}) > 1
        if widerspruch:
            a_, b_ = sorted(paar)
            out.append(f"Verwandtschaft widersprüchlich: {nm(a_)} / {nm(b_)}: " + " · ".join(sorted(f"{nm(v)} {a2.replace('_von','').replace('_mit','')} ({q})" for a2, v, z, q in r)))
    for z, n, ps in db.execute("""select b.zu, d.name, group_concat(distinct p.name) from beziehung b join ding d on d.id=b.zu join ding p on p.id=b.von
                                  where b.art='elternteil_von' group by b.zu having count(distinct b.von) > 2"""):
        out.append(f"Mehr als zwei Eltern: {n} ({z}): {ps}")
    # 9 Feuerwehr: „seit JJJJ, N Jahre, mit A“ rechnet; Alter im Personenband = Alter der Person
    for i, n in db.execute("select id, name from ding where art='person' and id in (select id from eigenschaft where schluessel='fw_seit')"):
        e = {k: w for k, w in db.execute("select schluessel, wert from eigenschaft where id=? and schluessel like 'fw_%' or (id=? and schluessel='alter')", (i, i))}
        seit, jahre = int(e["fw_seit"]), int(e["fw_jahre"])
        if BEZUGSJAHR - seit != jahre: out.append(f"Feuerwehr: {n} seit {seit}, aber {jahre} Jahre ({BEZUGSJAHR} − {seit} = {BEZUGSJAHR - seit}) [[Personenband_Feuerwehr]]")
        alt = int(e.get("fw_alter_pb") or e.get("alter") or 0)
        # mit festem Geburtstag darf das Eintrittsalter um ein Jahr abweichen (Alter am Stichtag, Eintritt irgendwann im Jahr)
        if e.get("fw_eintrittsalter") and alt and abs(alt - jahre - int(e["fw_eintrittsalter"])) > (1 if i in geburtstage() else 0):
            out.append(f"Feuerwehr: {n} ({alt}) mit {e['fw_eintrittsalter']} eingetreten, aber {alt} − {jahre} = {alt - jahre} [[Personenband_Feuerwehr]]")
        if e.get("alter") and e.get("fw_alter_pb") and e["alter"] != e["fw_alter_pb"]:
            out.append(f"Feuerwehr: {n} im Personenband {e['fw_alter_pb']}, sonst {e['alter']} Jahre")
    # 10 Alarm in der Chronik ohne Zeile in der Einsatzchronik
    einsaetze = {(d, u) for d, u in db.execute("""select a.wert, b.wert from eigenschaft a join eigenschaft b on a.id=b.id
                  where a.schluessel='datum' and b.schluessel='uhrzeit' and a.id like 'F2-EZ%'""")}
    for i, n in db.execute("select id, name from ding where art='geschehen'"):
        m = re.search(r"\b(?:Alarm|meldet|Melder)\b[^;]{0,40}?\b((?:B|TH|ABC|RD|W) ?\d?\s?[A-ZÄÖÜ][\wäöü-]*)", n)
        if not m: continue
        d = dict(db.execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('datum','uhrzeit')", (i,)).fetchall())
        if not any(dd == d.get("datum") and abs(int(uu.split(":")[0]) * 60 + int(uu.split(":")[1]) - int(d["uhrzeit"].split(":")[0]) * 60 - int(d["uhrzeit"].split(":")[1])) <= 15
                   for dd, uu in einsaetze if re.match(r"\d{1,2}:\d\d", uu)):
            out.append(f"Einsatzchronik: Alarm „{m[1]}“ am {d.get('datum')} um {d.get('uhrzeit')} (Chronik) hat keine Zeile in der Einsatzchronik")
    # 8 Geschichte: Namen in Chronik oder Nachrichtenprotokoll ohne Zuordnung; Person zur selben Zeit an zwei Orten
    for i, t, n in db.execute("select e.id, e.wert, d.name from eigenschaft e join ding d on d.id=e.id where e.schluessel='unaufgeloest'"):
        out.append(f"Geschichte: „{t}“ keiner Person zugeordnet (nicht in der Besetzung des Kapitels?) – {n[:80]} ({i})")
    zeitorte = {}
    for p_, i in db.execute("select von, zu from beziehung where art='beteiligt_an'"):
        d = dict(db.execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('datum','uhrzeit')", (i,)).fetchall())
        os_ = {z for (z,) in db.execute("select zu from beziehung where von=? and art='geschah_an'", (i,))}
        if os_: zeitorte.setdefault((p_, d.get("datum"), d.get("uhrzeit")), []).append((i, os_))
    def umfasst(a_, b_):
        for x in a_:
            for y in b_:
                if x == y or db.execute("select 1 from beziehung where ((von=? and zu=?) or (von=? and zu=?)) and art in ('liegt_in','liegt_an','hat_adresse','geschah_an')", (x, y, y, x)).fetchone(): return True
        return False
    for (p_, d, u), ev in zeitorte.items():
        if len(ev) > 1 and not all(umfasst(ev[0][1], o) for _, o in ev[1:]):
            out.append(f"Geschichte: {db.execute('select name from ding where id=?', (p_,)).fetchone()[0]} am {d} um {u} an verschiedenen Orten? " +
                       " · ".join(db.execute('select name from ding where id=?', (i,)).fetchone()[0][:60] for i, _ in ev))
    for (i, einheit), w in sorted(werte.items()):
        if len(w) > 1:
            # derselbe Band, jeder Wert in einem anderen Abschnitt: verschiedene Bezugsgrößen (z. B. ohne und mit SEG), kein Widerspruch
            orte = {z: {x.split("#")[0] for x in f} for z, f in w.items()}
            abschn = {z: set(f) for z, f in w.items()}
            if len(set().union(*orte.values())) == 1 and not set.intersection(*abschn.values()): continue
            name = db.execute("select name from ding where id=?", (i,)).fetchone()[0]
            out.append(f"Zahl weicht ab: {name} ({i}), {einheit}: " + " · ".join(f"{z} in {', '.join(sorted(set(f))[:2])}" for z, f in w.items()))
    # 11 Wetter: Wetterchronik bis zum letzten erzählten Tag, Festlegungen aus der Geschichte in den Tageszeilen
    out += wetter_pruefen()
    # 12 Motorsport: Startnummern, Fahrer und Alter in Starterfeldern und Vereinsbuch, Neulinge, Sitzungen zur selben Zeit
    out += motorsport_pruefen()
    # 13 Ausnahmenregister: genannte Dateien, Datum, doppelte Zeilen
    out += ausnahmen_pruefen()
    # 14 Zahlenregister: Kürzel der Fundstellen (Summen prüft die Nachtprüfung, Werte gegen die Bände die Kanonrevision S1)
    out += kennzahlen_pruefen()
    # 15 Erzählstand: zwei Orte zugleich, Weg zu kurz, Strang ohne Chronik, Chronik ohne Strang
    # Ruhende Geschichten (geschichten_ruhend.json; Simon, 25.12.2026): ihre Erzählstand-Befunde zählen nicht mehr
    try:
        _ruh = json.load(open(os.path.join(HIER, "geschichten_ruhend.json"), encoding="utf-8")).get("ruhend", [])
    except Exception:
        _ruh = []
    out += [b_ for b_ in erzaehlstand_pruefen() if not any(f"({g}, Kapitel" in b_ or f"{g}, Kapitel" in b_ for g in _ruh)]
    out += kalender_pruefen()
    # 16 Nahverkehr: Zahl der Haltestellen, Linien ohne Beschreibung, große Lücken im Linienweg
    out += nahverkehr_pruefen()
    # 17 Öffnungszeiten: Ruhetag gegen Öffnungsangabe
    out += oeffnung_pruefen()
    # Was eine Ausnahme deckt, ist kein Befund; es bleibt in GEDECKT sichtbar
    global GEDECKT
    GEDECKT = [(b, g) for b in out for g in [gedeckt(b)] if g]
    return [b for b in out if not gedeckt(b)]


GEDECKT = []   # [(befund, [(nr, abschnitt, element)])] aus dem letzten pruefen()


# ------------------------------------------------------------------ Datenbankprüfung (Selbstprüfung)

LEER_II = {"aufenthalt", "chronikzuordnung", "gag", "profil", "saisonplatz", "spitzname", "strang", "tor", "wetter", "wetter_fest",
           "nachricht", "einsatz", "rennergebnis", "chronik", "geschehen"}   # Firbrook II: leer, bis erzählt wird (Simon, 27.12.2026)
LEER_ERLAUBT = {"rennergebnis": "erst gefüllt, wenn bis zur Zeit der Geschichte ein Rennen gelaufen ist"}
FARBE_LEER = {"Reisemobil", "Enyaq", "Rafale", "Gimli", "Bonneville"}   # Simon, 22.12.2026: „Wir lasses es leer“
FARBE_LEER |= {"Audi #87", "BMW #9", "Corvette #87"}   # Firbrook II: Farbe der Rennwagen stand in den Vollprofilen von Firbrook
FTS = ("abschnitt_fts", "leitfaden_fts")
SAMMEL = re.compile(r"^(?:Wohngebiet\b|Die |Das |Der )|(?:hütten|häuser|gassen|höfe|almen|viertel|straße|gasse|weg)\b|\b(?:Candlewick|Neelville|Glenhaven)\b")
ABSCHNITT_ARBEIT = ("Bei den Stadtwerken", "Motorsport")   # Abschnitte des Buchs der Menschen nach Arbeitsplatz (Ort über verorten())


def selbst():
    """Datenbankprüfung: die Datenbank prüft sich selbst. → [(stufe, teil, text)], stufe F (Fehler) oder H (Hinweis).
    Teile (Simon, 22.12.2026): 1 Links, 2 Werkzeuge (Fehler); 3 Verknüpfungen, 4 Vollständigkeit, 5 aus der Geschichte (Hinweise);
    6 Namen (Simon, 23.12.2026; Hinweise aus namen.befunde)."""
    db = verbindung(); out = []
    F = lambda teil, t: out.append(("F", teil, t)); H = lambda teil, t: out.append(("H", teil, t))
    ids = {r[0] for r in db.execute("select id from ding")}
    name = lambda i: (db.execute("select name from ding where id=?", (i,)).fetchone() or ["?"])[0]
    vault_md = {os.path.basename(p)[:-3] for p in sorted(glob.glob(os.path.join(WELT, "**", "*.md"), recursive=True))}

    # 1 · Links
    T = "1 Links"
    for von, art, zu in db.execute("select von, art, zu from beziehung"):
        if von not in ids: F(T, f"Beziehung {art}: Ausgang {von} gibt es nicht (→ {zu})")
        if zu not in ids: F(T, f"Beziehung {art}: Ziel {zu} gibt es nicht ({von} {name(von)})")
    for tab in ("eigenschaft", "alias", "lage", "fundstelle"):
        for (i,) in db.execute(f"select distinct id from {tab}"):
            if i not in ids and i != "_": F(T, f"{tab}: Kennung {i} gibt es nicht")
    for (b,) in db.execute("select distinct band from fundstelle"):
        if b and b.split("#")[0] not in vault_md: F(T, f"Fundstelle nennt den Band „{b}“, den es nicht gibt")
    abschn = {(b, a_) for b, a_ in db.execute("select band, anker from abschnitt")}
    baende_mit_abschn = {b for b, _ in abschn}
    fehlt = {}
    for i, b, a_ in db.execute("select id, band, anker from fundstelle where anker != ''"):
        if b in baende_mit_abschn and (b, a_) not in abschn: fehlt.setdefault((b, a_), i)
    for (b, a_), i in sorted(fehlt.items()): F(T, f"Fundstelle [[{b}#{a_}]] ({name(i)}): Abschnitt gibt es nicht")
    try:
        wi = json.load(open(os.path.join(HIER, "welt_ids.json"), encoding="utf-8"))
        flach = {}
        def gehe(x, pfad=""):
            if isinstance(x, dict):
                for k, v in x.items(): gehe(v, f"{pfad}/{k}")
            elif isinstance(x, str) and re.fullmatch(r"F2-[A-Z]+-\d+|ST-\d+|DK-\d+", x): flach.setdefault(x, []).append(pfad)
        gehe(wi)
        for k, v in flach.items():
            if len(v) > 1: F(T, f"welt_ids.json: {k} doppelt vergeben ({', '.join(p_[-50:] for p_ in v[:3])})")
    except Exception as e:
        F(T, f"welt_ids.json nicht lesbar ({e})")
    for (i,) in db.execute("select id from ding where name is null or trim(name)=''"): F(T, f"{i} hat keinen Namen")

    # 2 · Werkzeuge
    T = "2 Werkzeuge"
    gelesen = {r[0].split("#")[0] for r in db.execute("select distinct band from fundstelle")} | {r[0] for r in db.execute("select distinct band from abschnitt")}
    for (q,) in db.execute("select distinct quelle from beziehung union select distinct wert from eigenschaft where schluessel='quelle'"):
        gelesen |= set(re.findall(r"[A-Za-zÄÖÜäöüß_0-9-]+", q or ""))
    code = " ".join(_lies(p_) for p_ in sorted(glob.glob(os.path.join(HIER, "*.py"))))
    for ordner in ("Bände", "Erzählgrundlagen"):
        for p_ in sorted(glob.glob(os.path.join(WELT, ordner, "*.md"))):
            b = os.path.basename(p_)[:-3]
            if b not in gelesen and b not in code: F(T, f"{ordner}/{b}: kein Werkzeug liest den Band")
    tabellen = [r[0] for r in db.execute("select name from sqlite_master where type='table'") if not r[0].startswith(FTS)]
    for t_ in tabellen:
        if db.execute(f'select count(*) from "{t_}"').fetchone()[0]: continue
        if t_ == "rennergebnis":
            bis = db.execute("select max(beginn) from strang").fetchone()[0] or ""
            if not db.execute("select count(*) from rennsitzung where beginn <= ?", (bis,)).fetchone()[0]: continue
        if t_ in LEER_II: continue   # Firbrook II: Erzählgrundlagen beginnen leer
        F(T, f"Tabelle {t_} ist leer" + (f" ({LEER_ERLAUBT[t_]})" if t_ in LEER_ERLAUBT else ""))
    for (k, v) in db.execute("select schluessel, wert from eigenschaft where id='_' and schluessel like 'fehler%'"): F(T, f"Beim Bauen: {k} – {v[:120]}")
    readme = _lies(os.path.join(HIER, "README.md"))
    eigen = _lies(os.path.join(HIER, "weltdb.py"))
    befehle_code = set(re.findall(r'a\[0\] == "(\w+)"', eigen)) | {x for g in re.findall(r'a\[0\] in \(([^)]*)\)', eigen) for x in re.findall(r'"(\w+)"', g)}
    befehle_readme = set(re.findall(r"weltdb\.py (\w+)", readme))
    for b in sorted(befehle_readme - befehle_code): F(T, f"README nennt `weltdb.py {b}`, den Befehl gibt es nicht")
    for b in sorted(befehle_code - befehle_readme):
        if not re.search(r"`(?:python3 weltdb\.py )?" + b + r"[` \"\[]", readme): F(T, f"Befehl `weltdb.py {b}` steht nicht in der README")
    for fn in sorted(set(re.findall(r"`weltdb\.(\w+)\(", readme))):
        if not re.search(r"^def " + fn + r"\(", eigen, re.M): F(T, f"README nennt `weltdb.{fn}()`, die Funktion gibt es nicht")

    heute = "not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel='zeit')"
    # 3 · Verknüpfungen
    T = "3 Verknüpfungen"
    # Nicht geprüft (Simon, 22.12.2026): Personen ohne Familie, Organisation oder Netz und Betriebe ohne Führung brauchen für die
    # Geschichte nichts davon; Betriebe ohne Adresse bekommen bei Bedarf eine.
    for (i, n) in db.execute("select id, name from ding d where art='raum' and not exists(select 1 from beziehung b where b.von=d.id and b.art='liegt_in')"):
        H(T, f"Raum {n}: in keinem Haus")
    for (i, n) in db.execute("select id, name from ding d where art='verein' and not exists(select 1 from beziehung b where b.zu=d.id and b.art='mitglied_von')"):
        H(T, f"Verein {n}: kein Mitglied")
    for (i, n, a_) in db.execute("""select id, name, art from ding d where art in ('fest','brauch','veranstaltung','vereinsbrauch')
                                   and not exists(select 1 from beziehung b where b.zu=d.id and b.art='termin_von')
                                   and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel='termin_intern')"""):
        H(T, f"{a_.capitalize()} {n}: keine Zeile im Terminkalender")
    for (i, n) in db.execute("select id, name from ding d where art='termin' and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel='ort' and trim(e.wert)!='')"):
        H(T, f"Termin {n[:60]}: kein Ort")
    for titel, anker, vn, _ in _gags():
        if not vn: H(T, f"Laufender Spaß „{titel.strip('„“')}“: keine beteiligte Person aufgelöst")

    # 4 · Vollständigkeit
    T = "4 Vollständigkeit"
    # Leitfäden: jeder Leitfaden eines Dokumenttyps hat einen Abschnitt zur Weltdatenbank (Regelwerke, Aufbau Punkt 6)
    for (n,) in db.execute("select name from leitfaden l where name not in ('Leitfäden', 'Regelbuch', 'Leitfaden Regelwerke') and not exists("
                           "select 1 from leitfaden_abschnitt a where a.leitfaden=l.name and a.anker like '%Weltdatenbank%')"):
        H(T, f"{n}: kein Abschnitt zur Weltdatenbank")
    for (i, n) in db.execute("select id, name from ding d where art='achse' and not exists(select 1 from beziehung b where b.zu=d.id and b.art='beteiligt_an')"):
        H(T, f"Öffentliches Netz, Achse {n[:60]}: keine Beteiligten in der Datenbank")
    # Dokumentarten (Simon, 24.12.2026): jedes Dokument der Welt trägt `dokumentart` mit einer der sieben Arten
    for pfad, da in db.execute("select pfad, dokumentart from dokument where quelle != 'ordner' order by pfad"):
        if not da: H(T, f"Dokument {pfad}: ohne Eigenschaft dokumentart")
        elif da not in ARTEN: H(T, f"Dokument {pfad}: dokumentart „{da}“ ist keine der Arten {', '.join(ARTEN)}")
    # Alter nur Pflicht bei eigenem Eintrag („**Name (…“ oder „| **Name** |“); nur Erwähnte bekommen eines, wenn die Geschichte es braucht
    # (Simon, 22.12.2026: „Machen wir so“)
    alle_baende = " ".join(_lies(p_) for p_ in sorted(glob.glob(os.path.join(B, "*.md"))))
    for (i, n) in db.execute(f"select id, name from ding d where art='person' and {heute} and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel in ('geburtsjahr','alter'))"):
        if f"**{n} (" not in alle_baende and f"| **{n}** |" not in alle_baende: continue
        H(T, f"Person {n}: kein Alter und kein Geburtsjahr")
    for (i, n) in db.execute(f"select id, name from ding d where art='person' and {heute} and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel='rolle' and trim(e.wert)!='')"):
        H(T, f"Person {n}: keine Rolle")
    # Ort statt Wohnort (Simon, 25.12.2026: „Wir sollten uns vom Wort Wohnort verabschieden … dass Leute ohne festen Wohnort dem Ort
    # zugeordnet sind, in dem die Organisation oder Betrieb oder Ähnliches verortet ist“): jede lebende Person mit eigenem Eintrag
    # („**Name (Alter)“ oder „| **Name** |“ in einem Band) hat einen Ort – wohnt_in, wohnt_in_viertel, verortet_bei oder außerhalb des Tals
    for (i, n) in db.execute(f"""select d.id, d.name from ding d where d.art='person' and {heute}
                               and exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel in ('alter','geburtsjahr'))
                               and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel='wohnt_ausserhalb')
                               and not exists(select 1 from beziehung b where b.von=d.id and b.art in ('wohnt_in','wohnt_in_viertel','verortet_bei'))"""):
        if f"**{n} (" not in alle_baende and f"| **{n}** |" not in alle_baende: continue
        H(T, f"Person {n}: kein Ort (weder Wohnung noch Viertel noch Ort der Organisation)")
    # Sammeleinträge (Wohngebiete, „Die Häuser am Wasser“, Almhütten, Straßenzüge, Dörfer) brauchen keinen Punkt; ein Baujahr ist nur
    # Pflicht für Bauwerke im Gebäudeführer (Simon, 22.12.2026: „Regel 1 und 2 passen so“)
    for (i, n) in db.execute("select id, name from ding d where art='bauwerk' and not exists(select 1 from lage l where l.id=d.id)"):
        if SAMMEL.search(re.sub(r"\s*\([^)]*\)$", "", n)): continue
        H(T, f"Bauwerk {n}: kein Punkt auf dem Stadtplan")
    for (i, n) in db.execute("""select id, name from ding d where art='bauwerk' and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel in ('baujahre','zeit'))
                               and exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel in ('gf_von','nummer'))"""):
        H(T, f"Bauwerk {n}: kein Baujahr")
    for (i, n) in db.execute("""select id, name from ding d where art='bauwerk' and not exists(select 1 from beziehung b where b.von=d.id and b.art='liegt_in')
                               and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel='liegt_in' and trim(e.wert)!='')"""):
        H(T, f"Bauwerk {n}: keine Lage (Viertel oder Ort)")
    for (i, n) in db.execute("select id, name from ding d where art='betrieb'"):
        try:
            if offen(i, dt.datetime(2026, 12, 22, 11, 0))[0] is None and not betriebsart(n): H(T, f"Betrieb {n}: keine Öffnungszeit und keine Betriebsart")
        except Exception:
            pass
    for (i, n, a_) in db.execute("select id, name, art from ding d where art in ('straße','platz') and not exists(select 1 from lage l where l.id=d.id)"):
        H(T, f"{a_.capitalize()} {n}: kein Punkt auf dem Stadtplan")
    for (i, n) in db.execute("select id, name from ding d where art='raum' and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel in ('masse','flaeche'))"):
        H(T, f"Raum {n}: keine Maße und keine Fläche")
    for (i, n) in db.execute("select id, name from ding d where art='termin' and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel='regel' and trim(e.wert)!='')"):
        H(T, f"Termin {n[:60]}: keine Regel")
    for (i, n) in db.execute("select id, name from ding d where art='fahrzeug'"):
        e_ = {k for (k,) in db.execute("select schluessel from eigenschaft where id=?", (i,))}
        for k in ("fahrzeugtyp", "baujahr", "stellplatz"):
            if k not in e_: H(T, f"Fahrzeug {n}: {k} fehlt")
        sp_ = " ".join(w for (w,) in db.execute("select wert from eigenschaft where id=? and schluessel='spitzname'", (i,)))
        if "privat" in e_ and "ausfuehrung" not in e_ and not any(x in n + " " + sp_ for x in FARBE_LEER): H(T, f"Fahrzeug {n}: keine Farbe")
    for (i, n, a_) in db.execute("""select id, name, art from ding d where art in ('wald','gewässer','gipfel','wiese','hof','teilgebiet','schutzgebiet','landschaft','zone','pass','naturdenkmal','gebirge')
                                   and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel='liegt_in')"""):
        H(T, f"{a_.capitalize()} {n}: keine Lage")
    for (i, n) in db.execute("select id, name from ding d where art in ('zeitleiste','epoche','ereignis') and not exists(select 1 from eigenschaft e where e.id=d.id and e.schluessel in ('zeit','jahr_von','kapitel'))"):
        H(T, f"{n[:60]}: keine Zeit")

    # 5 · Aus der Geschichte
    T = "5 Aus der Geschichte"
    personen = {r[0] for r in db.execute("select a.name from alias a join ding d on d.id=a.id where d.art='person'")}
    personen |= {r[0].lower() for r in db.execute("select name from ding where art='person'")}
    vg = vornamen_geschlecht()
    texte = [(os.path.relpath(p_, WELT), _lies(p_)) for p_ in sorted(glob.glob(os.path.join(WELT, "Geschichten", "*", "Kapitel *.md")))]
    texte += [(f"Erzählgrundlagen/{b}.md", _lies(os.path.join(WELT, "Erzählgrundlagen", b + ".md"))) for b in
              ("Chronik_Firbrook", "Nachrichtenprotokoll_Firbrook", "Einsatzchronik_Firbrook", "Sportchronik_Firbrook", "Motorsportchronik_Firbrook")]
    nicht = re.compile(r"^(Uhr|Straße|Gasse|Platz|Kirche|Hof|Weg|Ring|Ufer|Brücke|Markt|Firbrook|Glenhaven|Neelville|Candlewick|Café|Blumen|Bartel)$")
    nachnamen = _lies(os.path.join(B, "Namensregister_neutral.md"))   # nur Wörter, die das Namensregister als Namen kennt
    gemeldet = set()
    for wo, txt in texte:
        for vn, nn in re.findall(r"(?<![\w'’-])([A-ZÀ-ÖØ-Þ][a-zäöüßéèëïçáàâ]+) ((?:O['’]|Mac|Mc)?[A-ZÀ-ÖØ-Þ][a-zäöüßéèëïç]+(?:-[A-ZÀ-ÖØ-Þ][a-zäöüßéèëïç]+)?)(?![\w'’-])", txt):
            nm = f"{vn} {nn}"
            if not re.search(r"(?<![\w-])" + re.escape(nn.split("-")[0]) + r"(?![\w])", nachnamen): continue
            if vn in vg and nm.lower() not in personen and nm not in personen and not nicht.match(nn) and nm not in gemeldet:
                gemeldet.add(nm); H(T, f"„{nm}“ ({wo}): Person in keinem Band (Rückspeisung: Buch der Menschen und Namensregister)")
        for m in re.finditer(r"\b((?:Bäckerei|Metzgerei|Café|Wirtshaus|Gasthaus|Gasthof|Weinstube|Kneipe|Boutique|Buchhandlung|Werkstatt|Apotheke|Pension|Hotel|Kiosk|Restaurant|Imbiss)\s+(?:zu[mr]\s+)?[A-ZÄÖÜ][\wäöüßé'-]+(?:\s+[A-ZÄÖÜ][\wäöüßé'-]+)?)", txt):
            nm = m[1]
            if not finde(nm) and nm not in gemeldet:
                gemeldet.add(nm); H(T, f"„{nm}“ ({wo}): Betrieb in keinem Band (Rückspeisung: zuständiger Viertel- oder Ortsband)")
    for b in erzaehlstand_pruefen() if "erzaehlstand_pruefen" in globals() else []:
        if "ohne Zuordnung" in b: H(T, b)

    # 6 · Namen (Simon, 23.12.2026): Namen der Personen gegen den Vorrat, Obergrenze, Nähe, doppelt angelegte Personen
    T = "6 Namen"
    try:
        sys.path.insert(0, HIER); import namen as _N
        _N._VG_CACHE.clear(); _N.DOPPELT.clear()
        for b in _N.stand(db): H(T, b)
        for b in _N.befunde(db): H(T, b.replace("Namen: ", ""))
        for a_, b_, n_ in _N.DOPPELT: H(T, f"{a_} und {b_} „{n_}“: dieselbe Person zweimal in der Datenbank (gezählt einmal)")
        # nur lebende Nachträge melden; historische Träger ohne Personenband bleiben gezählt (Simon, 25.12.2026)
        na = db.execute("select group_concat(name, ', '), sum(nachtrag_lebend) from name where nachtrag_lebend > 0").fetchone()
        if na and na[1]: H(T, f"{na[1]} lebende Träger ohne Personeneintrag in der Datenbank ({na[0]}; `python3 namen.py nachtrag-liste`)")
        # Menschen mit Alter im Text („Denis Gallant (55)“), die die Datenbank nicht als Person kennt (Simon, 25.12.2026)
        for n_, wo_ in personen_ohne_eintrag(db): H(T, f"„{n_}“ steht mit Alter in {wo_}, die Datenbank kennt keine Person dieses Namens")
    except Exception as e:
        F("2 Werkzeuge", f"Namen nicht geprüft ({e})")

    # 7 · Adressen (Simon, 23.12.2026): Adressen der Bände gegen die Hausnummern der Karte (Straßenregister)
    T = "7 Adressen"
    st_sr = {}
    for n_, q_, t_, pk in db.execute("select strasse, quelle, teil, punkte from strassenverlauf order by strasse, teil"):
        st_sr.setdefault(n_, {"quelle": q_, "verlauf": []})["verlauf"].append(json.loads(pk))
    hn_sr = list(db.execute("select x, y, nummer, strasse from hausnummer"))
    sr_s = {n_.lower() for n_ in st_sr} | {s_.lower() for *_, s_ in hn_sr if s_}   # auch Plätze ohne Verlauf, deren Nummern zugeordnet sind
    nr = collections.defaultdict(set)
    for x_, y_, n_, s_ in hn_sr:
        if s_: nr[s_.lower()].add(n_)
    ohne_strasse = collections.defaultdict(list)
    for i, n0 in db.execute("select id, name from ding where art='adresse' order by name"):
      ms = re.match(r"^(\D*?)\s+(\d.*)$", n0)
      if not ms: continue
      # neutrale Beispiele in Leitfäden (Funkbeispiel „Krämerstraße 8“) sind keine Adressen der Welt (Simon, 24.12.2026)
      if all(re.match(r"(Fach)?[Ll]eitfaden", b_) for (b_,) in db.execute("select band from fundstelle where id=?", (i,))): continue
      for h in re.findall(r"\d+\s?[a-z]?\b", ms[2]):   # „Blandovikastraße 24, 26 und 28“ je Nummer
        st = ms[1]; h = h.replace(" ", ""); k_ = st.lower(); n = f"{st} {h}"
        if k_ not in sr_s: ohne_strasse[st].append(h); continue
        g = _sr_nummer(st_sr, hn_sr, st, h)
        if not g:
            vorh = sorted(nr[k_], key=lambda z: int(re.match(r"\d+", z)[0]) if re.match(r"\d+", z) else 0)
            H(T, f"{n}: Nummer {h} steht auf der Karte nicht an „{st}“" + (f" (dort {vorh[0]}–{vorh[-1]}, {len(vorh)} Nummern)" if vorh else " (dort keine Nummern)"))
            continue
        for x_, y_, q_ in db.execute("select x, y, quelle from lage where id=? and quelle != 'Straßenregister'", (i,)):
            if math.hypot(g[0] - x_, g[1] - y_) > 40 and "–" not in n0: H(T, f"{n}: Punkt laut {q_} {math.hypot(g[0] - x_, g[1] - y_):.0f} m von der Hausnummer der Karte entfernt")
    for st, hs in sorted(ohne_strasse.items()):
        H(T, f"„{st}“ ({', '.join(sorted(set(hs), key=lambda z: int(re.match(r'\d+', z)[0])))}): Straße oder Platz ohne Hausnummern im Straßenregister")

    # 8 · Karten (Simon, 23.12.2026: Punkt 4): Orte in Lawinenstrichen und in der Kernzone des Nationalparks laut Themenkarten,
    # wenn ihre Notiz und ihre Fundstellen das nicht ansprechen
    T = "8 Karten"
    try: BESTAETIGT = json.load(open(os.path.join(HIER, "karten_bestaetigt.json"), encoding="utf-8"))["orte"]
    except Exception: BESTAETIGT = {}
    PRUEF = (("Anrissgebiet", r"lawin|spaltkeil|anriss"), ("Sturzbahn", r"lawin|spaltkeil|sturzbahn"), ("Nationalpark, Kernzone", r"kernzone|nationalpark"))
    for i, n, art, x_, y_ in db.execute("select d.id, d.name, d.art, avg(l.x), avg(l.y) from ding d join lage l on l.id=d.id "
                                        "where d.art in ('bauwerk','hof','adresse','betrieb','dorf','platz','teilgebiet') group by d.id"):
        if n.split(" (")[0] in BESTAETIGT: continue   # Lage von Simon bestätigt (karten_bestaetigt.json)
        treffer = [(kl, rx) for k_, kl in zonen_an(x_, y_) for w, rx in PRUEF if kl.startswith(w)]
        if not treffer: continue
        txt = " ".join(str(v) for (v,) in db.execute("select wert from eigenschaft where id=?", (i,))).lower()
        txt += " " + " ".join(t or "" for (t,) in db.execute("select a.text from fundstelle f join abschnitt a on a.band=f.band and a.anker=f.anker where f.id=?", (i,))).lower()
        for kl, rx in treffer:
            if not re.search(rx, txt): H(T, f"{n}: liegt laut Themenkarte in „{kl.split(' (')[0]}“, die Bände sagen dazu nichts")

    # 9 · Pläne (Simon, 23.12.2026: Punkt 4, Teil 2): Räume und Flächen der Grundrisse gegen die Haus- und Wohnungsbücher.
    # Nach Leitfaden Pläne gilt bei Widerspruch der Plan; gemeldet wird, wo das Buch abweicht oder schweigt.
    T = "9 Pläne"
    def _rn(t): return re.sub(r"\s+mit\s+.*$|\s*\(.*\)$", "", t or "").strip().lower()
    def _gleich(a_, b_):   # „Hauswirtschaft“ = „Hauswirtschaftsraum“, „Ankleide“ = „Ankleidezimmer“
        k1, k2 = sorted((a_, b_), key=len)
        return k1 == k2 or (len(k1) >= 5 and k2.startswith(k1) and len(k2) - len(k1) <= 6 and " " not in k2[len(k1):])   # „Vorraum“ ≠ „Vorraum Büro“
    def _passt(anker, geb, gs):   # Abschnitt des Buchs passt zu Gebäude und Geschoss des Plans
        a_ = (anker or "").lower(); g_ = (geb or "").lower()
        ok_g = not g_ or (g_ in a_ if re.search(r"\d", g_) else (g_ in a_ and not re.search(re.escape(g_) + r"\s*\d", a_)) or g_ not in a_ and not re.search(r"wohnhaus|scheune|stall|halle|laden", a_))
        return ok_g and (gs.lower() in a_ or not re.search(r"geschoss|keller|boden", a_))
    for band, in db.execute("select distinct band from planraum where band is not null"):
        plan = db.execute("select coalesce(gebaeude,''), geschoss, raum, flaeche, wohnflaeche from planraum where band=?", (band,)).fetchall()
        buch = []
        for i, n, q in db.execute("select d.id, d.name, e.wert from ding d join eigenschaft e on e.id=d.id where d.art='raum' and e.schluessel='quelle' and e.wert like ?", (band + "#%",)):
            f_ = db.execute("select wert from eigenschaft where id=? and schluessel='flaeche'", (i,)).fetchone()
            buch.append((_rn(n), n, q.split("#", 1)[1], float(f_[0].replace(",", ".")) if f_ and re.fullmatch(r"[\d.,]+", f_[0]) else None))
        btxt = " ".join(t for (t,) in db.execute("select text from abschnitt where band=?", (band,))).lower()
        fehlt_db, ohne = [], {}
        gefunden = set()
        for geb, gs, r, fl, wf in plan:
            if r in ("Treppenloch", "Luftraum"): continue   # keine Räume
            k_ = _rn(r); wo = f"{(geb + ', ') if geb else ''}{gs}"
            kand = [b_ for b_ in buch if _gleich(k_, b_[0])]; sammel = False
            kand = [b_ for b_ in kand if b_[0] == k_] or kand   # genauer Name vor ähnlichem
            if not kand:   # „Abseite Nord“ und „Abseite Süd“ stehen im Buch zusammen als „Abseiten“ (Fläche ist die Summe)
                kand = [b_ for b_ in buch if b_[0] in (k_.split()[0] + "n", k_.split()[0] + "en")]; sammel = bool(kand)
            if kand:
                genau = [b_ for b_ in kand if _passt(b_[2], geb, gs)] or (kand if len(kand) == 1 else [])
                genau = [b_ for b_ in genau if gs.lower() in (b_[2] or "").lower()] or genau   # gleiches Geschoss zuerst („Flur“ im Hochparterre, „Flur mit Treppe“ in der Mansarde; 25.12.2026)
                for b_ in genau:
                    gefunden.add(b_[1])
                    bf = b_[3]
                    if bf is not None and not sammel and all(abs(bf - v) > 0.15 for v in (fl, wf) if v is not None):
                        H(T, f"{band}: {r} ({wo}) im Plan {fl:.1f} m²".replace(".", ",") + (f" (Wohnfläche {wf:.1f} m²)".replace(".", ",") if wf is not None and wf != fl else "") + f", im Buch {bf:.1f} m²".replace(".", ","))
                if not genau: gefunden.update(b_[1] for b_ in kand)
            elif re.search(r"(?<![\wäöüß])" + re.escape(k_) + r"(?![\wäöüß])", btxt): fehlt_db.append(r)
            elif re.match(r"feld \d", k_) and "| feld |" in btxt: pass   # Felder der Gerätehalle stehen im Buch als Tabelle „| Feld | Was dort steht |“
            elif geb and sum(1 for g_, *_ in plan if g_ == geb) == 1 and geb.lower() in btxt: pass   # Bau mit nur einem Raum (Häuschen des Blockheizkraftwerks): das Buch beschreibt den Bau
            else: ohne.setdefault(wo, []).append((r, fl))
        for wo, rs in ohne.items():
            if len(rs) > 3: H(T, f"{band}: {len(rs)} Räume im Plan ({wo}), die das Buch nicht einzeln nennt: {', '.join(r for r, _ in rs[:6])}{' …' if len(rs) > 6 else ''}")
            else:
                for r, fl in rs: H(T, f"{band}: {r} ({wo}, {fl:.1f} m²) steht im Plan, das Buch nennt den Raum nicht".replace(".", ",", 1))
        if fehlt_db and buch: H(T, f"{band}: {len(fehlt_db)} Räume des Plans stehen im Buch, die Datenbank kennt sie nicht als Raum ({', '.join(fehlt_db[:8])}{' …' if len(fehlt_db) > 8 else ''})")
        plan_n = [_rn(r) for _, _, r, _, _ in plan]
        for k_, n, anker, _ in buch:
            mehrzahl = k_.endswith(("en", "n")) and any(p_.startswith(k_[:-2] if k_.endswith("en") else k_[:-1]) for p_ in plan_n)   # „Abkalbebuchten“ = „Abkalbebucht 1“, „Abkalbebucht 2“
            if not any(gs_.lower() in (anker or "").lower() or (g_ and g_.lower() in (anker or "").lower()) for g_, gs_, *_ in plan): continue   # Bau oder Geschoss, das der Plan nicht zeichnet (Remise und Gästewohnung der Kurstraße 5; 25.12.2026)
            if n not in gefunden and not mehrzahl and not any(_gleich(k_, p_) for p_ in plan_n): H(T, f"{band}: {n} ({anker}) steht im Buch, der Plan hat keinen Raum dieses Namens")
    # Maßangaben der Detailpläne (Burg, Rennstrecke) gegen ihr Bauwerksbuch
    for band, plan, name, a_, b_, txt_ in db.execute("select band, plan, name, a, b, text from planmass where band is not null"):
        btxt = " ".join(t for (t,) in db.execute("select text from abschnitt where band=?", (band,)))
        if not re.search(re.escape(a_) + r"\s*[×x]\s*" + re.escape(b_), btxt) and not re.search(re.escape(b_) + r"\s*[×x]\s*" + re.escape(a_), btxt):
            H(T, f"{band}: „{txt_[:80]}“ ({plan}) – dieses Maß steht nicht im Buch")
    # Hinweise, die eine Zeile des Ausnahmenregisters deckt, entfallen (Simon, 25.12.2026: zwei Orlas, „Option 2“)
    return [x for x in out if x[0] != "H" or not gedeckt(x[2])]


def personen_ohne_eintrag(db=None):
    """Namen der Form „Vorname Nachname (Alter)“ in Bänden und Erzählgrundlagen, die keine Person der Datenbank sind:
    [(Name, Bände)]. Vor dem Namen stehende Wörter („Wehrführer Leif Ohrt“) werden abgestreift; gemeldet wird nur, was mit
    einem Vornamen des Namensvorrats beginnt (Mannschaften wie „IK Skarvik“ nicht). Wer laut seiner Zeile „außerhalb des
    Tals“ lebt (Seraphina Hudsons Familie), braucht keinen Eintrag, bis ein Band die Person führt."""
    db = db or verbindung()
    pers = {n.lower() for (n,) in db.execute("select name from ding where art='person'")} | \
           {a.lower() for (a,) in db.execute("select a.name from alias a join ding d on d.id=a.id where d.art='person'")}
    vor = {n for (n,) in db.execute("select name from name where rolle like 'vorname%' or rolle like 'doppelvorname%'")}
    rx = re.compile(r"(?<![\w])((?:[A-ZÄÖÜÉ][\wäöüéèáíóúñçÁÉÍÓÚ'’-]+ ){1,4}[A-ZÄÖÜÉ][\wäöüéèáíóúñç'’-]+) \((\d{1,3}|\*\d{4})\)")
    fund = {}; fern = set()
    for f in sorted(glob.glob(os.path.join(B, "*.md")) + sorted(glob.glob(os.path.join(ERZ, "*.md")))):
        band = os.path.basename(f)[:-3]
        if band.startswith(("Vorbild", "Namensregister", "Ausnahmenregister")): continue
        for m in rx.finditer(_lies(f).replace("**", "")):
            w = m[1].split()
            kand = [" ".join(w[k:]) for k in range(len(w) - 1)]   # längster zuerst, mindestens zwei Wörter
            if any(k.lower() in pers or re.sub(r"^(Dr|Prof)\. ", "", k).lower() in pers for k in kand): continue
            name = next((k for k in kand if k.split()[0] in vor), None)
            if not name: continue
            fund.setdefault(name, []).append(band)
            if re.match(r"[^\n]*?lebt[^.;\n]{0,30} außerhalb des Tals", m.string[m.end():]): fern.add(name)
    return [(n, ", ".join(sorted(set(b)))) for n, b in sorted(fund.items()) if n not in fern]


def selbst_bericht(pfad=None):
    """Bericht der Datenbankprüfung als Markdown; mit pfad auch in die Datei."""
    erg = selbst(); heute_ = dt.date.today().isoformat()
    f_ = [x for x in erg if x[0] == "F"]; h_ = [x for x in erg if x[0] == "H"]
    zeilen = ["---", "typ: pruefbericht", "welt: \"[[Firbrook]]\"", f"datum: {heute_}", "tags: [pruefbericht, datenbank]", "---",
              f"# Datenbankprüfung Firbrook ({heute_})", "",
              "*Erzeugt von `Werkzeuge/weltdb.py selbst`. Fehler: Links und Werkzeuge. Hinweise: Verknüpfungen, Vollständigkeit, Ergänzungen aus der Geschichte. Geändert wird nichts.*", "",
              "| Teil | Fehler | Hinweise |", "|---|---|---|"]
    teile = sorted({x[1] for x in erg} | {"1 Links", "2 Werkzeuge", "3 Verknüpfungen", "4 Vollständigkeit", "5 Aus der Geschichte", "6 Namen", "7 Adressen", "8 Karten", "9 Pläne"})
    for t_ in teile: zeilen.append(f"| {t_} | {sum(1 for x in f_ if x[1] == t_)} | {sum(1 for x in h_ if x[1] == t_)} |")
    for t_ in teile:
        z_ = [x for x in erg if x[1] == t_]
        if not z_: continue
        zeilen += ["", f"## {t_}", ""] + [f"- {'**Fehler** · ' if s_ == 'F' else ''}{t}" for s_, _, t in sorted(z_, key=lambda x: (x[0] != "F", x[2]))]
    txt = "\n".join(zeilen) + "\n"
    if pfad: open(pfad, "w", encoding="utf-8").write(txt)
    return txt, len(f_), len(h_)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == "bauen": bauen()
    elif a[0] == "selbst":
        pf = a[a.index("--bericht") + 1] if "--bericht" in a else None
        txt, nf, nh = selbst_bericht(pf)
        print(txt if not pf else f"geschrieben: {pf}"); print(f"{nf} Fehler, {nh} Hinweise")
    elif a[0] == "pruefen":
        bef = pruefen(); print(f"{len(bef)} Befunde"); print("\n".join("- " + x for x in bef))
        if GEDECKT:
            print(f"\n{len(GEDECKT)} durch das Ausnahmenregister gedeckt:")
            for b, g in GEDECKT: print(f"- {b} · gedeckt: {g[0][1]}, „{g[0][2][:70]}“")
    elif a[0] == "stand":
        db = verbindung()
        for t in ("ding", "alias", "eigenschaft", "beziehung", "abschnitt", "fundstelle"):
            print(t, db.execute(f"select count(*) from {t}").fetchone()[0])
        for art, n in db.execute("select art, count(*) from ding group by art order by 2 desc"): print(f"  {art}: {n}")
        print("gebaut:", db.execute("select wert from meta where schluessel='gebaut'").fetchone()[0])
    elif a[0] in ("ding", "wer"):
        ids = finde(" ".join(a[1:]))
        if not ids: print("nichts gefunden")
        for i in ids:
            if a[0] == "ding": _drucke_ding(i)
            else: d = ding(i); print(f"{i} · {d['art']} · {d['name']}")
    elif a[0] == "suche":
        band = a[a.index("--band") + 1] if "--band" in a else None
        n = int(a[a.index("-n") + 1]) if "-n" in a else 10
        w = " ".join(x for k, x in enumerate(a[1:], 1) if x not in ("--band", "-n") and (k < 2 or a[k - 1] not in ("--band", "-n")))
        for b, anker, z, snip in suche(w, band, n): print(f"[[{b}#{anker}]] (Z. {z}): {snip.replace(chr(10), ' ')}")
    elif a[0] == "geschichte":
        bis = a[a.index("--bis") + 1] if "--bis" in a else None
        seit = a[a.index("--seit") + 1] if "--seit" in a else None
        name = " ".join(x for k, x in enumerate(a[1:], 1) if x not in ("--bis", "--seit") and a[k - 1] not in ("--bis", "--seit")) or None
        for zeit, art, text, wie, wer, orte, i in geschichte(name, bis, seit):
            print(f"{zeit} · {'Nachricht' if art == 'nachricht' else wie} · {text[:140]}" + (f" · {', '.join(wer)}" if wer else "") + (f" · Ort: {', '.join(orte)}" if orte else ""))
    elif a[0] == "leitfaden":
        for lf_, anker, z, snip in leitfaden_suche(" ".join(a[1:])): print(f"[[{lf_}#{anker}]] (Z. {z}): {snip.replace(chr(10), ' ')}")
    elif a[0] == "nachsehen":
        # Regel 1.13 (26.12.2026): ein Aufruf statt Lesen – Dinge mit Kennung, Regeln und Leitfäden, Bände, Nachtprüfung
        w = " ".join(x for x in a[1:] if not x.startswith("-"))
        n = int(a[a.index("-n") + 1]) if "-n" in a else 5
        db = verbindung(); wl = [x for x in re.findall(r"[\wÄÖÜäöüß-]+", w) if len(x) >= 3]
        ids = finde(w) or [r[0] for r in db.execute("select distinct id from alias where " + " and ".join(["name like ?"] * len(wl)) + " limit ?",
                                                     [f"%{x.lower()}%" for x in wl] + [n])] if wl else []
        ids = ids[:n]
        if ids: print("Dinge:"); [print(f"  {i} · {ding(i)['art']} · {ding(i)['name']}") for i in ids]
        q = " ".join(f'"{x}"*' for x in wl)   # Wortanfang: „Feiertag“ findet „Feiertagen“
        lf = db.execute("select a.leitfaden, a.anker, a.von, snippet(leitfaden_fts, 0, '»', '«', ' … ', 18) from leitfaden_fts f "
                        "join leitfaden_abschnitt a on a.nr=f.rowid where leitfaden_fts match ? order by rank limit ?", (q, n)).fetchall() if q else []
        if lf: print("Regeln und Leitfäden:"); [print(f"  [[{x[0]}#{x[1]}]] (Z. {x[2]}): {x[3].replace(chr(10), ' ')}") for x in lf]
        bd = db.execute("select a.band, a.anker, a.von, snippet(abschnitt_fts, 0, '»', '«', ' … ', 18) from abschnitt_fts f "
                        "join abschnitt a on a.nr=f.rowid where abschnitt_fts match ? order by rank limit ?", (q, n)).fetchall() if q else []
        if bd: print("Bände und Erzählgrundlagen:"); [print(f"  [[{x[0]}#{x[1]}]] (Z. {x[2]}): {x[3].replace(chr(10), ' ')}") for x in bd]
        abl = os.path.join(HIER, "..", "..", "..", ".github", "nachtpruefung", "ABLAUF.md")
        if os.path.exists(abl):
            ws = [x.lower() for x in re.findall(r"[\wÄÖÜäöüß-]{4,}", w)]
            for k, z in enumerate(open(abl, encoding="utf-8").read().split("\n"), 1):
                if ws and all(x in z.lower() for x in ws): print(f"Nachtprüfung ABLAUF.md (Z. {k}): {z[:200]}")
        if not (ids or lf or bd): print("nichts gefunden")
    elif a[0] == "formen":
        for lf_, g, f_, e in formen(" ".join(a[1:])): print(f"{lf_} · {g}: {f_} → {e}")
    elif a[0] == "checkliste":
        for lf_, g, f_ in checkliste(" ".join(a[1:])): print(f"{lf_} · {g}: {f_}")
    elif a[0] == "achsen":
        for kenn, titel, ebene, bet in achsen(" ".join(a[1:]) or None):
            print(f"{kenn} · {titel} ({ebene}) · {', '.join(bet) or '–'}")
    elif a[0] == "dokumentart":
        if len(a) > 1: print(dokumentart(" ".join(a[1:])) or "unbekannt")
        else:
            for da, n in verbindung().execute("select coalesce(dokumentart, '(ohne)'), count(*) from dokument group by 1 order by 2 desc"): print(f"{da}: {n}")
    elif a[0] == "zonen":
        if len(a) == 3 and all(re.fullmatch(r"-?[\d.]+", v) for v in a[1:]): print(zonen_an(float(a[1]), float(a[2])) or "keine Fläche")
        else: print(zonen(" ".join(a[1:])))
    elif a[0] == "entfernung":
        teile = " ".join(a[1:]).split(" -- ") if " -- " in " ".join(a[1:]) else a[1:3]
        e = entfernung(teile[0], teile[1]) if len(teile) == 2 else None
        if not e: print("keine Lage auf dem Stadtplan")
        else:
            print(f"Luftlinie {e[0]} m nach {e[1]}")
            for art, wort in (("fuss", "zu Fuß"), ("auto", "mit dem Auto bei freier Fahrt")):
                w = weg(teile[0], teile[1], art)
                print(f"{wort}: {w['weg_m'] / 1000:.1f} km, {w['min']:.0f} min (Straßennetz des Stadtplans)" if w else f"{wort}: keine Verbindung im Netz")
    elif a[0] == "termine":
        ort = a[a.index("--ort") + 1] if "--ort" in a else None
        ab = a[a.index("--ab") + 1] if "--ab" in a else None
        for uhr, name, o, i in termine_am(a[1], ort, ab): print(f"{uhr or '—':>5} · {name[:110]}" + (f" · {o}" if o else ""))
    elif a[0] == "spiele":
        bis = a[a.index("--bis") + 1] if "--bis" in a else None
        seit = a[a.index("--seit") + 1] if "--seit" in a else None
        wer = a[a.index("--tor") + 1] if "--tor" in a else None
        v = " ".join(x for k, x in enumerate(a[1:], 1) if x not in ("--bis", "--seit", "--tor") and a[k - 1] not in ("--bis", "--seit", "--tor")) or None
        for d, z, liga, h, g, x, y, vm, tore in spiele(v, bis, seit, wer):
            erg = f"{x}:{y}" if x is not None else "–"
            print(f"{d} {z or ''} · {liga} · {h} – {g} {erg} {vm or ''}".rstrip() + (f" · {' · '.join(tore)}" if tore else ""))
    elif a[0] == "zeitleiste":
        von = int(a[a.index("--von") + 1]) if "--von" in a else None
        bis = int(a[a.index("--bis") + 1]) if "--bis" in a else None
        name = " ".join(x for k, x in enumerate(a[1:], 1) if x not in ("--von", "--bis") and a[k - 1] not in ("--von", "--bis")) or None
        for zeit, text in zeitleiste(von, bis, name): print(f"{zeit} · {text}")
    elif a[0] == "rennen":
        seit = a[a.index("--seit") + 1] if "--seit" in a else None
        bis = a[a.index("--bis") + 1] if "--bis" in a else None
        name = " ".join(x for k, x in enumerate(a[1:], 1) if x not in ("--seit", "--bis") and a[k - 1] not in ("--seit", "--bis")) or None
        for b, serie, lauf, nm, erg in rennen(name, seit, bis):
            fertig = [r for r in erg if not r["aus"]]
            print(f"{b} · {lauf}, {nm}" + (" · " + " · ".join(f"{r['platz']}. {r['fahrer']} #{r['nr']}" + (f" ({r['klasse']} {r['kp']})" if r['klasse'] and serie in ('Cuprennen', 'IMSA', 'WEC', 'IGTC') else "")
                                                         for r in fertig[:3]) if fertig else " · noch nicht gefahren (Zeit der Geschichte)"))
    elif a[0] == "starter":
        w = " ".join(a[1:]).lower()
        for r in verbindung().execute("select * from startplatz where lower(serie) like ? or lower(fahrer) like ? or lower(team) like ? order by serie, cast(nr as int)", (f"%{w}%",) * 3):
            print(f"{r['serie']} · #{r['nr']} · {r['wagen']}" + (f" · {r['klasse']}" if r['klasse'] else "") + f" · {r['team']} · {r['fahrer']}" + (f" ({r['alter_']})" if r['alter_'] else "") + (f" · {r['person']}" if r['person'] else ""))
    elif a[0] == "zahl":
        for g, w, e, f, b in kennzahl(" ".join(a[1:])): print(f"{g}: {w} {e} · {f}" + (f" ({b})" if b and b not in f else ""))
    elif a[0] == "gedeckt":
        g = gedeckt(" ".join(a[1:]))
        print("\n".join(f"{ab}: {el}" for _, ab, el in g) if g else "keine Ausnahme deckt das")
    elif a[0] == "bauform":
        for i in finde(" ".join(a[1:]))[:3]:
            print(f"{i} · {ding(i)['name']}")
            for sch, w in verbindung().execute("select schluessel, group_concat(wert, ' · ') from eigenschaft where id=? and schluessel in ('baujahre','baustil','material','dach','geschosse','gf_absatz') group by schluessel", (i,)):
                print(f"  {sch}: {w}")
    elif a[0] == "alltag":
        ids = finde(a[1]) if len(a) > 1 else []
        if not ids and len(a) > 1:   # Vorname der sieben
            ids = [i for (i,) in verbindung().execute("select distinct p.person from profil p join ding d on d.id=p.person where d.name like ?", (a[1] + " %",))]
        k = a[2] if len(a) > 2 else None
        for i in ids[:1]:
            for kap, sch, text in verbindung().execute("select kapitel, schluessel, text from profil where person=?" + (" and (kapitel=? or schluessel like ?)" if k else ""),
                                                       (i, k, f"%{k}%") if k else (i,)):
                print(f"{kap} · {sch}: {text}")
            for sch, w in verbindung().execute("select schluessel, wert from eigenschaft where id=? and schluessel in ('nie','tut_nicht','kaffee','marker','sprache','spricht_nicht')", (i,)):
                print(f"  {sch}: {w}")
    elif a[0] == "wetter":
        uhr = a[a.index("--uhr") + 1] if "--uhr" in a else None
        ort = a[a.index("--ort") + 1] if "--ort" in a else None
        w = wetter_am(a[1], uhr, ort)
        g = lambda x: f"{round(x) + 0} °C".replace("-", "−")
        print(f"{w['datum']} · {w['wort']} · {g(w['tmin'])} / {g(w['tmax'])}" + (f" · um {uhr} ca. {g(w['temp'])}" if uhr else "") +
              (f" · Niederschlag {w['mm']:.0f} mm" if w['mm'] else "") + (f" · Neuschnee {w['neu']} cm" if w['neu'] else "") +
              f" · Schneehöhe {w['hoehe']} cm · Wind {w['wind']}" + (f" · Nebel bis {w['nebel_bis']} Uhr" if w['nebel_bis'] else "") +
              f" · Zone {w['zone']} · {w['quelle']}")
    elif a[0] == "wo":
        zeit = a[a.index("--zeit") + 1] if "--zeit" in a else None
        name = " ".join(x for k, x in enumerate(a[1:], 1) if x != "--zeit" and a[k - 1] != "--zeit")
        g = [x for x in geschichte(name, zeit) if x[1] == "geschehen"]
        if not g: print("nichts erzählt")
        else:
            zeit_, art, text, wie, wer, orte, i = g[-1]
            print(f"zuletzt erzählt {zeit_} ({wie}): {text[:160]}" + (f" · Ort: {', '.join(orte)}" if orte else ""))
        au = aufenthalte(name, zeit)
        if au:
            print("Aufenthalte (Erzählstand):")
            for von, bis, ort, kap, nr, grund, mit in au[-6:]:
                print(f"- {von} bis {bis[11:]} · {ort} · {kap}, Strang {nr}" + (f" · mit {', '.join(mit)}" if mit else "")
                      + (" · nur laut Ereigniszeile" if grund == "ereigniszeile" else ""))
    elif a[0] == "anwesend":
        zeit = " ".join(a[1:3]) if len(a) > 2 else a[1]
        aw = anwesend(zeit)
        if not aw: print("zu dieser Zeit ist niemand erzählt")
        for ort, leute in aw.items():
            print(f"{ort} ({leute[0][3]}, Strang {leute[0][4]}, {leute[0][1][11:]}–{leute[0][2][11:]}): " + ", ".join(x[0] for x in leute))
    elif a[0] in ("halt", "fahrt", "betrieb"):
        zeit = dt.datetime.fromisoformat(a[a.index("--zeit") + 1]) if "--zeit" in a else None
        rest = [x for k, x in enumerate(a[1:], 1) if x != "--zeit" and a[k - 1] != "--zeit"]
        if a[0] == "halt":
            for h, ls, m, f in halte_bei(" ".join(rest), 3): print(f"{h} · Linie {', '.join(ls.split())} · {m} m Luftlinie, etwa {f} min zu Fuß")
            if zeit: tk, tx = betrieb("Straßenbahn", zeit); print(f"um {zeit:%H:%M}: " + (f"Takt {tk} Minuten" if tk else tx))
        elif a[0] == "fahrt":
            for x in fahrt(rest[0], rest[1], zeit): print("- " + x)
        else:
            zeit = dt.datetime.fromisoformat(" ".join(rest))
            for v, li in (("Straßenbahn", ""), ("Straßenbahn", "E"), ("Bahn", "RE"), ("Bahn", "RB"), ("Seilbahn", "")):
                tk, tx = betrieb(v, zeit, li)
                print(f"{v}{' ' + li if li else ''}: " + (f"fährt, Takt {tk} Minuten ({tx})" if tk else f"keine Fahrt ({tx})"))
            print("Busse: Takte nur als Text im Themenband Nahverkehr, Kapitel 4")
    elif a[0] == "offen":
        if len(a) >= 3 and re.match(r"\d{4}-\d\d-\d\d", a[-1].split()[0]) or (len(a) >= 4 and re.match(r"\d{4}-\d\d-\d\d$", a[-2])):
            zeit_t = " ".join(a[-2:]) if re.match(r"\d{4}-\d\d-\d\d$", a[-2]) else a[-1]
            name = " ".join(a[1:len(a) - (2 if re.match(r"\d{4}-\d\d-\d\d$", a[-2]) else 1)])
            ist, tx = offen(name, dt.datetime.fromisoformat(zeit_t))
            print({True: "offen", False: "zu", None: "unbekannt"}[ist] + f" · {tx}")
        else:
            db = verbindung()
            for i, n, t, b in db.execute("select id, name, text, band from oeffnung order by name"):
                if len(a) > 1 and " ".join(a[1:]).lower() not in n.lower(): continue
                print(f"{n}{' (' + i + ')' if i else ''} · {t[:140]} · {b}")
    elif a[0] == "geburtstage":   # python3 weltdb.py geburtstage [--von JJJJ-MM-TT] [--tage 42]
        von = dt.date.fromisoformat(a[a.index("--von") + 1]) if "--von" in a else None
        tg = int(a[a.index("--tage") + 1]) if "--tage" in a else 42
        print(f"Erzählstand {(von or welttag()):%d.%m.%Y}, nächste {tg} Tage:")
        for d, pid, n, wird, rel in geburtstage_bald(von, tg):
            print(f"{d:%d.%m.%Y} {['Mo','Di','Mi','Do','Fr','Sa','So'][d.weekday()]} · {n} wird {wird}" + (" · kommt in der Geschichte vor" if rel else ""))
    elif a[0] == "feiertage":
        j = int(a[1]) if len(a) > 1 else 2027
        for d, n in sorted(feiertage(j).items()): print(f"{d:%d.%m.%Y} {['Mo','Di','Mi','Do','Fr','Sa','So'][d.weekday()]} · {n}")
    elif a[0] == "fahrzeuge":
        db = verbindung(); name = " ".join(a[1:])
        for p, art, f in db.execute("select von, art, zu from beziehung where art in ('haelt','faehrt_rennwagen') order by von"):
            pn = db.execute("select name from ding where id=?", (p,)).fetchone()[0]
            if name and name.lower() not in pn.lower(): continue
            e = ding(f)["eigenschaften"]
            print(f"{pn} · {ding(f)['name']} · {e.get('art', [''])[0] or ('Rennwagen, ' + e.get('team', [''])[0])} · {e.get('ausfuehrung', [''])[0]}"
                  + (f" · heißt {e['spitzname'][0]}" if e.get("spitzname") else "") + f" · {e.get('stellplatz', [''])[0]}")
    elif a[0] in ("weiss", "weiss_nicht"):
        bis = a[a.index("--bis") + 1] if "--bis" in a else None
        name = " ".join(x for k, x in enumerate(a[1:], 1) if x != "--bis" and a[k - 1] != "--bis")
        w = wissen(name, bis)
        if a[0] == "weiss":
            for z, art, i, t, wie in w: print(f"{z} · {wie} · {t[:150]}")
        else:
            bekannt = {i for _, _, i, _, _ in w}
            db = verbindung()
            for zeit_, art, text, wie, wer, orte, i in geschichte(None, bis):
                if art == "geschehen" and i not in bekannt: print(f"{zeit_} · [{wie}] {text[:140]} · wissen: {', '.join(wer)[:80]}")
    elif a[0] == "straenge":
        db = verbindung(); kap = " ".join(a[1:])
        for r in db.execute("select kapitel, nr, ort, beginn, ende, namen, woerter, chronik from strang order by kapitel, nr"):
            if kap and kap not in r[0]: continue
            print(f"{r[0]} · {r[1]:>2} · {r[3]}–{r[4][11:]} · {r[2]} · {r[5] or '–'} · {r[6]} Wörter · {r[7]} Chronikeinträge")
    else: print(__doc__)


