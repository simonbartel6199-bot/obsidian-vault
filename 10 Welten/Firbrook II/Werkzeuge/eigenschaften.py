#!/usr/bin/env python3
"""Eigenschaften aus der Weltdatenbank in die Stichwortnotizen der Personen (Simon, 25.12.2026, Punkt 4: „Alter, Ort,
Arbeitsplatz und Familie als Felder in den Stichwortnotizen, damit du in Obsidian mit Bases filtern und sortieren kannst“).

Schreibt in den Kopf jeder Personennotiz (Stichworte/Personen/…) diese Felder, alle aus der Datenbank abgeleitet:

  rolle        die Ämter aus der Personenzeile (bis zum ersten Satzende)
  geburtstag   Datum, wenn ein festes Geburtsdatum im Kanon steht (JJJJ-MM-TT)
  rolle        Rolle aus der Personenzeile
  ort          der Ort der Person: Wohnung, Viertel oder Ort der Organisation (Leitfaden Personen, „Ort“)
  ort_art      Wohnung · Viertel · Organisation · außerhalb des Tals
  wohnort      nur wer fest wohnt: Adresse oder Hof (wohnt_in)
  arbeit       Betrieb oder Organisation, für die die Person arbeitet oder die sie führt
  fuehrt       was die Person führt (Betrieb, Verein, Team)
  team         Team oder Verein, für den sie fährt oder spielt
  eltern, kinder, partner, geschwister, grosseltern, enkel, verwandt

Ein Ziel mit eigener Stichwortnotiz steht als Link, sonst als Text. Andere Felder und der Text der Notiz bleiben, wie
der Erzeuger sie geschrieben hat; geschrieben wird nur, wenn sich etwas ändert. `weltdb.py` liest diese Felder nicht
zurück (ABGELEITETE_FELDER), damit die Datenbank sich nicht selbst füttert.

Aufruf im Ordner Werkzeuge (läuft in alle_notizen.sh nach dem Bau der Datenbank und damit auch in pflege.py):
  python3 eigenschaften.py [--probe]
"""
import os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import weltdb

VAULT = os.path.normpath(os.path.join(HIER, "..", "..", ".."))
FELDER = ["rolle", "geburtstag", "ort", "ort_art", "wohnort", "arbeit", "fuehrt", "team",
          "eltern", "kinder", "partner", "geschwister", "grosseltern", "enkel", "verwandt"]


def wert(db, zid):
    r = db.execute("select name, notiz from ding where id=?", (zid,)).fetchone()
    if not r: return None
    n, notiz = r
    return f"[[{n}]]" if notiz and "/Stichworte/" in notiz and notiz.endswith(".md") else n


def aemter(rolle):
    """Nur die Ämter: Text bis zum ersten Satzende; ist er abgeschnitten (120 Zeichen), bis zum letzten ganzen Teil."""
    r = re.split(r"\.\s", rolle.strip(), maxsplit=1)[0].rstrip(". ").strip()
    if len(rolle) >= 120 and r == rolle.strip():          # abgeschnitten: bis zum letzten ganzen Teil
        for t in (";", ",", " "):
            if t in r:
                r = r.rsplit(t, 1)[0].strip() + ("" if t == ";" else " …"); break
    return r


def felder(db, pid, geb):
    def ziele(sql, *a): return list(dict.fromkeys(w for (z,) in db.execute(sql, a) for w in [wert(db, z)] if w))
    raus = lambda art: ziele("select zu from beziehung where von=? and art=? order by zu", pid, art)
    rein = lambda art: ziele("select von from beziehung where zu=? and art=? order by von", pid, art)
    beide = lambda art: sorted(set(raus(art) + rein(art)))
    f = {}
    r = db.execute("select wert from eigenschaft where id=? and schluessel='rolle' and trim(wert)!='' limit 1", (pid,)).fetchone()
    if r: f["rolle"] = aemter(r[0])
    if pid in geb: f["geburtstag"] = geb[pid].isoformat()
    aussen = db.execute("select wert from eigenschaft where id=? and schluessel='wohnt_ausserhalb'", (pid,)).fetchone()
    wohnt, viertel, verortet = raus("wohnt_in"), raus("wohnt_in_viertel"), raus("verortet_bei")
    if wohnt: f["wohnort"] = wohnt
    if wohnt or viertel: f["ort"], f["ort_art"] = (wohnt or viertel), ("Wohnung" if wohnt else "Viertel")
    elif verortet: f["ort"], f["ort_art"] = verortet, "Organisation"
    elif aussen: f["ort"], f["ort_art"] = [aussen[0]], "außerhalb des Tals"
    f["arbeit"] = sorted(set(raus("arbeitet_bei") + raus("fuehrt")))
    f["fuehrt"] = sorted(set(raus("fuehrt") + raus("vorsitz_von") + raus("teamchef_von")))
    f["team"] = sorted(set(raus("faehrt_fuer") + raus("spielt_fuer")))
    f["eltern"], f["kinder"] = rein("elternteil_von"), raus("elternteil_von")
    f["grosseltern"], f["enkel"] = rein("grosselternteil_von"), raus("grosselternteil_von")
    f["partner"] = sorted(set(beide("ehe_mit") + beide("partner_von")))
    f["geschwister"], f["verwandt"] = beide("geschwister_von"), beide("verwandt_mit")
    return {k: v for k, v in f.items() if v}


def yaml(k, v):
    if isinstance(v, list): return f"{k}: [" + ", ".join('"' + x.replace('"', "'") + '"' for x in v) + "]"
    s = str(v)
    return f"{k}: {s}" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s) else f'{k}: "' + s.replace('"', "'") + '"'


def schreiben(probe=False):
    db = weltdb.verbindung(); geb = weltdb.geburtstage(); n_neu = 0; n_gesamt = 0
    for pid, notiz in db.execute("select id, notiz from ding where art='person' and notiz like '%/Stichworte/Personen/%'").fetchall():
        p = os.path.join(VAULT, notiz)
        if not os.path.exists(p): continue
        t = open(p, encoding="utf-8").read()
        if not t.startswith("---"): continue
        kopf, rest = t[3:].split("\n---", 1)
        if "handgepflegt" in kopf: continue      # von Hand gepflegte Notizen bleiben, wie Simon sie geschrieben hat
        zeilen = [z for z in kopf.strip("\n").split("\n") if not re.match(r"^(" + "|".join(FELDER) + r"):", z)]
        f = felder(db, pid, geb)
        # vor „quelle“ bzw. „tags“ einfügen, damit die Kennfelder oben bleiben
        pos = next((i for i, z in enumerate(zeilen) if re.match(r"^(quelle|tags):", z)), len(zeilen))
        zeilen[pos:pos] = [yaml(k, f[k]) for k in FELDER if k in f]
        neu = "---\n" + "\n".join(zeilen) + "\n---" + rest
        n_gesamt += 1
        if neu != t:
            n_neu += 1
            if not probe: open(p, "w", encoding="utf-8").write(neu)
    return n_neu, n_gesamt


if __name__ == "__main__":
    n, g = schreiben("--probe" in sys.argv)
    print(f"{g} Personennotizen, {n} {'würden geändert' if '--probe' in sys.argv else 'geändert'}")
