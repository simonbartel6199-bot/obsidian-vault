#!/usr/bin/env python3
"""Pflege nach jeder Änderung (Simon, 25.12.2026: „Alles neue und alles was sich ändert soll automatisch angepasst werden
in der Datenbank“). Läuft nach jedem Push als GitHub Action (.github/workflows/weltdatenbank.yml) und von Hand mit
`python3 pflege.py` im Ordner Werkzeuge.

Reihenfolge:
  0. jahreswechsel.py        – am Stichtag 1. Juli nach dem Bezugsjahr: alle ohne festes Geburtsdatum ein Jahr älter, die übrigen genau
     Grafiken/beziehungsnetz.py fragen – Simons Antworten auf Beziehungsfragen eintragen, neue Fragen aus Chronik und Kapiteln stellen
  1. menschen.py schreiben   – Personentabellen, Alter und Zählzeilen der Viertel- und Ortsbände nach den Büchern der Menschen
  2. alle_notizen.sh         – Stichwortnotizen (mit eigenschaften.py: Ort, Arbeit, Familie, Geburtstag), Hub, Räume der Pläne, Namensregister, Personenkennungen, Grafiken
  3. weltdb.py bauen, selbst, pruefen – Weltdatenbank neu, Selbstprüfung und Prüfung des Kanons
  4. karte_db.py pruefen    – Punkte auf dem Stadtplan, Viertel, Hausnummern, Beschriftungen („00 Inbox/Karte Firbrook II.md“)
     inhalt_pruefen.py      – Beruf und Alter, Ämter in der Geschichte, Termine zur selben Zeit („00 Inbox/Inhalt Firbrook II.md“)
     werwo.py raster        – Wochenraster der acht („Erzählgrundlagen/Wochenraster_Firbrook.md“)
     kanonchronik.py        – Änderungen am Kanon seit dem letzten Lauf in „Kanonchronik Firbrook.md“
     entwuerfe.py liste      – Übersicht der offenen Entwürfe in 00 Inbox; tests/tests.py – die Testfälle der Werkzeuge
  5. Bericht „00 Inbox/Datenbank Firbrook II.md“: was automatisch angepasst wurde, was Simon ansehen sollte und welche festen
     Geburtstage in den nächsten sechs Wochen der Welt anstehen (weltdb.py geburtstage);
     gibt es nichts anzusehen, wird der Bericht gelöscht.

Geändert wird nur, was sich aus dem Kanon ableitet (Tabellen, Zahlen, Notizen, Register). Inhalte schreibt das Werkzeug
nie; Widersprüche und Lücken stehen im Bericht.
"""
import datetime, os, re, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.normpath(os.path.join(HIER, "..", "..", ".."))
BERICHT = os.path.join(VAULT, "00 Inbox", "Datenbank Firbrook II.md")


def lauf(*cmd):
    r = subprocess.run(list(cmd), cwd=HIER, capture_output=True, text=True)
    return r.returncode, r.stdout + (("\n" + r.stderr) if r.returncode else "")


def main():
    py = sys.executable
    # Jahreswechsel am Stichtag (1. Juli; Simon, 25.12.2026): von selbst, sobald der Erzählstand ihn erreicht
    wechsel = []
    sys.path.insert(0, HIER)
    import jahreswechsel, weltdb
    st = jahreswechsel.faellig(weltdb.welttag())
    while st:
        P, neu, g, an, wz = jahreswechsel.lauf(st, schreiben=True)
        wechsel.append(f"Jahreswechsel {st.year - 1} → {st.year} am {st:%d.%m.%Y}: {sum(1 for n in P if neu[n] != P[n][1])} Personen älter, "
                       f"{sum(g.values())} Zeilen in {len(g)} Dateien; von Hand ansehen: [[Jahreswechsel Firbrook II]]")
        st = jahreswechsel.faellig(weltdb.welttag())
    # Beziehungsfragen (Simon, 30.12.2026): angekreuzte Antworten ins Private Netz, neue Stellen aus Chronik und Kapiteln als Frage
    rb, bf = lauf(py, "-I", os.path.join("Grafiken", "beziehungsnetz.py"), "fragen")
    bez_neu = ["Beziehung " + z[len("eingetragen: "):] for z in bf.split("\n") if z.startswith("eingetragen: ")]
    bez_offen = [z[len("offen: "):] for z in bf.split("\n") if z.startswith("offen: ")]
    bez_offen = ["Beziehungsfragen: " + ", ".join(bez_offen) + " → [[Beziehungsfragen II|Beziehungsfragen]]"] if bez_offen else []
    if rb: bez_offen.append("beziehungsnetz.py fragen brach ab: " + bf.strip().split("\n")[-1][:300])
    _, m = lauf(py, "menschen.py", "schreiben")
    geaendert = [z[len("geändert: "):] for z in m.split("\n") if z.startswith("geändert: ")]
    offen_m = [z[len("offen: "):] for z in m.split("\n") if z.startswith("offen: ")]
    rc, an = lauf("sh", "alle_notizen.sh")
    fehler_lauf = [] if rc == 0 else ["alle_notizen.sh brach ab: " + an.strip().split("\n")[-1][:300]]
    fehler_lauf += [z.strip()[:300] for z in an.split("\n") if z.startswith("FEHLER")]
    lauf(py, "weltdb.py", "bauen")
    _, s = lauf(py, "weltdb.py", "selbst")
    summe = next((z for z in s.split("\n") if re.match(r"^\d+ Fehler, \d+ Hinweise", z)), "")
    befunde_s = [z[2:] for z in s.split("\n") if z.startswith("- ")]
    _, p = lauf(py, "weltdb.py", "pruefen")
    befunde_p = [z[2:] for z in p.split("\n") if z.startswith("- ")]
    _, e = lauf(py, "entwuerfe.py", "liste")
    # 26 Testfälle der Werkzeuge (Simon, 25.12.2026: Tests auch nach jedem Push); eine Abweichung kommt in den Bericht.
    # Gewollte Abweichungen (der Kanon hat sich geändert) übernimmt Claude nach dem Ansehen mit tests/tests.py --neu.
    _, t = lauf(py, os.path.join("tests", "tests.py"))
    tests = [f"Testfall {z.split()[-1]} weicht ab (Werkzeuge/tests/tests.py zeigt die Zeilen; gewollt → --neu)"
             for z in t.split("\n") if z.startswith("ABWEICHUNG") or z.startswith("ohne Erwartung")]
    zahl = next((z for z in t.split("\n") if re.match(r"^\d+ Fälle", z)), "")
    _, gb = lauf(py, "weltdb.py", "geburtstage", "--tage", "42")
    geburtstage = [z for z in gb.split("\n")[1:] if z.strip()]
    # Karte und Datenbank (Punkt 6, 25.12.2026): Liste in „00 Inbox/Karte Firbrook II.md“, Zahlen im Bericht
    _, kt = lauf(py, "karte_db.py", "pruefen", "--schreiben")
    km = re.search(r"ohne (\d+), viertel (\d+), nummer (\d+), beschriftung (\d+)", kt)
    karte = []
    if km and any(int(x) for x in km.groups()[1:]):
        karte = [f"Karte: {km[2]} Punkte außerhalb des Viertels laut Band, {km[3]} Hausnummern nicht auf dem Plan, "
                 f"{km[4]} Beschriftungen, die im Kanon fehlen, {km[1]} ohne Punkt → [[Karte Firbrook II]]"]
    # Inhaltliche Prüfungen (Punkt 7, 25.12.2026): Beruf und Alter, Ämter in der Geschichte, Termine zur selben Zeit
    _, it = lauf(py, "inhalt_pruefen.py", "--schreiben")
    im = re.search(r"beruf (\d+), aemter (\d+), gleichzeitig (\d+)", it)
    inhalt = []
    if im and any(int(x) for x in im.groups()):
        inhalt = [f"Inhalt: {im[1]} Beruf und Alter, {im[2]} Ämter in der Geschichte, {im[3]} Termine zur selben Zeit → [[Inhalt Firbrook II]]"]
    # Wer ist wann wo (Punkt 2, 25.12.2026): Wochenraster der acht neben dem Tagesblatt
    lauf(py, "werwo.py", "raster", "--schreiben")
    # Kanonchronik (Punkt 5, 25.12.2026): was sich am Kanon geändert hat, in „Kanonchronik Firbrook.md“
    _, kc = lauf(py, "kanonchronik.py"); print(kc.strip().split("\n")[-1] if kc.strip() else "Kanonchronik: –")
    print("menschen:", len(geaendert), "Änderungen,", len(offen_m), "offen")
    print("Selbstprüfung:", summe); print("pruefen:", len(befunde_p), "Befunde"); print(e.strip()); print("Tests:", zahl)
    ansehen = fehler_lauf + bez_offen + befunde_s + befunde_p + tests + offen_m + karte + inhalt
    geaendert = wechsel + bez_neu + geaendert
    if not ansehen and not geaendert and not geburtstage:
        if os.path.exists(BERICHT): os.remove(BERICHT)
        return 0
    z = ["---", "dokumentart: arbeit", "---", "# Datenbank Firbrook II", "",
         f"*Stand {datetime.date.today().isoformat()}. Erzeugt von `Werkzeuge/pflege.py` nach dem letzten Push. Arbeitsliste, kein Kanon. "
         "Verschwindet von selbst, wenn nichts mehr anzusehen ist.*", "", f"**Selbstprüfung:** {summe or '—'} · **Prüfung des Kanons:** {len(befunde_p)} Befunde · "
         f"**Tests:** {zahl or '—'} · **Entwürfe:** [[Entwürfe Firbrook II]]", ""]
    if ansehen:
        z += ["## Bitte ansehen", ""] + [f"- {x}" for x in ansehen] + [""]
    if geburtstage:   # feste Geburtstage in den nächsten sechs Wochen der Welt (weltdb.py geburtstage)
        z += ["## Geburtstage bald", "", f"*{gb.split(chr(10))[0]}*", ""] + [f"- {x}" for x in geburtstage] + [""]
    if geaendert:
        z += ["## Automatisch angepasst", ""] + [f"- {x}" for x in geaendert] + [""]
    neu = "\n".join(z) + "\n"
    alt = open(BERICHT, encoding="utf-8").read() if os.path.exists(BERICHT) else ""
    if re.sub(r"\*Stand \S+", "", alt) != re.sub(r"\*Stand \S+", "", neu) or geaendert:
        os.makedirs(os.path.dirname(BERICHT), exist_ok=True)
        with open(BERICHT, "w", encoding="utf-8") as f: f.write(neu)
    return 0


if __name__ == "__main__":
    # Firbrook II: Werkzeuge laufen mit den Namen ohne Zusatz „ II“ (ii_namen.py), danach wird er wieder gesetzt
    import ii_namen
    os.environ["II_OHNE"] = "1"   # alle_notizen.sh setzt den Zusatz dann nicht selbst
    ii_namen.ent()
    try: rc = main()
    finally: ii_namen.an()
    sys.exit(rc)
