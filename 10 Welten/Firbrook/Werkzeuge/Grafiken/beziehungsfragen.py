# -*- coding: utf-8 -*-
"""Beziehungsfragen: sucht in Chronik und Kapiteln nach Stellen, an denen sich zwischen zwei Hauptfiguren etwas verändert haben
könnte, stellt Simon dazu eine Frage und trägt die Antwort ein (Simon, 30.12.2026: „Richte das Skript so ein, dass es anhand der
Chronik bzw. der mitgeschrieben Geschichte erkennt, bzw. mich dann fragt ob sich was verändert hat und es dann selbst einträgt“).

Gehört zu beziehungsdynamik.py und wird darüber aufgerufen (fragen, antworten, vormerken). Eingetragen wird nie ohne Antwort.

Quellen: Erzählgrundlagen/Chronik_Firbrook (alle Zeilen) und Geschichten/*/Kapitel *.md ab „## Text“, Strang für Strang;
ruhende Geschichten (geschichten_ruhend.json) bleiben draußen. Gefragt wird, wenn
  - zwei, die sich noch nicht kennen, im selben Strang nah beieinander vorkommen oder in derselben Chronikzeile stehen,
  - bei zwei Bekannten Wörter für Nähe, Streit, Versöhnung oder Anrede fallen (ZEICHEN, zusammen mindestens Gewicht 2),
  - ein loses Paar in drei Kapiteln zusammen vorkam, ohne dass dazu gefragt wurde,
  - Claude beim Erzählen etwas vorgemerkt hat (vormerken); das Skript versteht den Text nicht, es findet nur solche Zeichen.
Fragen stehen in Arbeitsdokumente/Beziehungsfragen mit Kästchen zum Ankreuzen. Merkzettel: beziehungsfragen.json
(erledigt = beantwortete Stellen, vorgemerkt = von Claude, gestellt = was zuletzt in der Notiz stand)."""
import argparse, datetime, hashlib, itertools, json, re
from pathlib import Path

MERK = Path(__file__).with_name("beziehungsfragen.json")
RUHEND = Path(__file__).resolve().parents[1] / "geschichten_ruhend.json"
MON = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()
# (Art, Gewicht, Muster); 2 = genügt allein, 1 = erst zusammen mit einem anderen Zeichen
ZEICHEN = [(art, g, re.compile(m, re.I)) for art, g, m in [
    ("Nähe", 2, r"\bküss\w*|\bKuss\b|\bumarm\w*|\bin den Arm\b|\bverliebt\b|\bgesteht\b|\bgestanden, dass\b|\bnoch niemandem (?:erzählt|gesagt)|\bbeste[rn]? Freund(?:in|e)?\b"),
    ("Nähe", 1, r"\bGeheimnis\b|\bvertraut (?:ihr|ihm)\b|\bweint\b|\b(?:ihre|seine|die) Hand\b|\bdanke, dass du\b|\ban (?:ihre|seine) Schulter\b"),
    ("Streit", 2, r"\bstreiten\b|\bstreitet\b|\bStreit\b|\bschrei(?:t|en) \w+ an\b|\blässt \w+ (?:einfach )?stehen\b|\bbelogen\b|\bangelogen\b|\blass mich in Ruhe\b|\baus dem Weg\b.{0,12}\bgeh|\bgeh(?:t|en) \w+ aus dem Weg\b|\bverraten\b"),
    ("Streit", 1, r"\bwütend\b|\bsauer auf\b|\benttäuscht\b|\bgekränkt\b|\bverletzt (?:ihn|sie)\b|\bgelogen\b|\bschweigen sich an\b"),
    ("Versöhnung", 2, r"\bversöhn\w*|\bvertragen sich\b|\bverzeih\w*|\bverzieh\b"),
    ("Versöhnung", 1, r"\btut mir leid\b|\bentschuldigt sich\b"),
    ("Anrede", 2, r"\bduzen\b|\bper Du\b|\bdas Du an\b|\bsiezen\b"),
]]
STIMMUNG = {"Nähe": "vertrauter", "Streit": "angespannt", "Versöhnung": "versöhnt"}
KONTAKTE = 3


def kennung(*t): return hashlib.sha1("|".join(t).encode()).hexdigest()[:12]
def schluessel(k): return " + ".join(sorted(k))


def merkzettel():
    m = json.loads(MERK.read_text(encoding="utf-8")) if MERK.exists() else {}
    return {"erledigt": m.get("erledigt", []), "vorgemerkt": m.get("vorgemerkt", []), "gestellt": m.get("gestellt", {})}


def merken(m):
    m["erledigt"] = sorted(set(m["erledigt"]))
    MERK.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def ohne_rede(t):
    """Nur Erzähltext: ohne wörtliche Rede, Gedanken und Nachrichten. Wer bloß erwähnt wird, ist nicht da."""
    t = re.sub(r"^>.*$", "", t, flags=re.M)
    return re.sub(r"„[^“]*“", "", re.sub(r"\*\([^)]*\)\*", "", t))


def wer(vor, text): return {v for v in vor if re.search(rf"(?<!\w){re.escape(v)}(?!\w)", text)}


def zeichen(t): return [(art, g, m) for art, g, r in ZEICHEN for m in [r.search(t)] if m]


def ausschnitt(t, m=None, breit=170):
    t = re.sub(r"\s+", " ", re.sub(r"[*>|]", "", t)).strip()
    if len(t) <= breit: return t
    i = max(0, t.find(m[0]) - breit // 2) if m else 0
    s = t[i:i + breit]
    if i: s = "… " + s.split(" ", 1)[-1]
    return s.rsplit(" ", 1)[0] + (" …" if i + breit < len(t) else "")


def kapitel(welt):
    """(Geschichte, Kapitelnummer, Datum, Absätze) je Strang."""
    ruhend = json.loads(RUHEND.read_text(encoding="utf-8")).get("ruhend", []) if RUHEND.exists() else []
    for f in sorted((welt / "Geschichten").glob("*/Kapitel *.md")):
        if f.parent.name.removesuffix(" II") in ruhend: continue
        t = f.read_text(encoding="utf-8"); nr = int(re.search(r"\d+", f.stem)[0])
        b = re.search(r"^beginn: *[\"']?(\d{4}-\d\d-\d\d)", t, re.M)
        text = re.split(r"^## Text[ \t]*$", t, maxsplit=1, flags=re.M)[-1]
        if text is t: text = re.sub(r"\A---\n.*?\n---\n", "", t, flags=re.S)
        tag = b[1] if b else ""
        for strang in re.split(r"^---\s*$", text, flags=re.M):
            d = re.search(r"\b(\d{1,2})\. (" + "|".join(MON) + r") (\d{4})\b[^\n]*Uhr", strang)
            if d: tag = f"{d[3]}-{MON.index(d[2]) + 1:02d}-{int(d[1]):02d}"
            abs_ = [a for a in re.split(r"\n\s*\n", strang) if a.strip() and not a.lstrip().startswith("#")
                    and not re.match(r"\s*\*[^*\n]*\d{1,2}:\d\d Uhr", a)]
            if tag and abs_: yield f.parent.name.removesuffix(" II"), nr, tag, abs_


def stellen(n, welt, chronik):
    """{Paar: [Stelle]} · Stelle: id, am, kapitel, art, gewicht, zitat."""
    out = {k: {} for k in n.paare}

    def dazu(k, art, gewicht, am, kap, zitat, wort):
        i = kennung(schluessel(k), kap, am, art, wort)
        out[k].setdefault(i, {"id": i, "am": am, "kapitel": kap, "art": art, "gewicht": gewicht, "zitat": zitat})

    def bekannt(k): return n.paare[k]["stufe"] != "fremd"

    for titel, nr, am, abs_ in kapitel(welt):
        kap = f"{titel}, Kapitel {nr}"; da = [wer(n.vor, ohne_rede(a)) for a in abs_]; alle = set().union(*da)
        for k in map(frozenset, itertools.combinations(sorted(alle), 2)):
            nah = [i for i in range(len(abs_)) if da[i] & k and k <= set().union(*da[max(0, i - 2):i + 3])]
            if not nah: continue
            if not bekannt(k): dazu(k, "Begegnung", 2, am, kap, ausschnitt(abs_[nah[0]]), "")
            dazu(k, "Kontakt", 0, am, kap, "", "")
        for i, a in enumerate(abs_):
            z = zeichen(a)
            if not z: continue
            um = wer(n.vor, a)      # wer im Absatz steht, auch in der Rede; bei weniger als zweien die zuletzt Genannten dazu
            for j in (i - 1, i - 2, i - 3, i + 1):
                if len(um) < 2 and 0 <= j < len(abs_) and len(um | da[j]) == 2: um |= da[j]
            for k in map(frozenset, itertools.combinations(sorted(um), 2)):
                for art, g, m in z: dazu(k, art, g, am, kap, ausschnitt(a, m), m[0].lower())
    for l in chronik.read_text(encoding="utf-8").split("\n"):
        c = [x.strip() for x in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
        d = re.search(r"(\d\d)\.(\d\d)\.(\d{4})", c[0]) if len(c) >= 7 else None
        if not d: continue
        am = f"{d[3]}-{d[2]}-{d[1]}"; mit = wer(n.vor, c[4]); kap = n.klar(c[6])
        for k in map(frozenset, itertools.combinations(sorted(mit), 2)):
            if not bekannt(k): dazu(k, "Begegnung", 2, am, kap, ausschnitt(n.klar(c[3])), "")
            dazu(k, "Kontakt", 0, am, kap, "", "")
            if k <= wer(n.vor, c[3] + " " + c[2]) or len(mit) == 2:
                for art, g, m in zeichen(c[3]): dazu(k, art, g, am, kap, ausschnitt(n.klar(c[3]), m), m[0].lower())
    return {k: list(v.values()) for k, v in out.items()}


def fragen_bauen(n, merk, welt, chronik):
    """Je Paar höchstens eine Frage aus allen Stellen, zu denen es noch keine Antwort gibt."""
    weg = set(merk["erledigt"]); out = {}
    for k, alle in stellen(n, welt, chronik).items():
        p = n.paare[k]; neu = [s for s in alle if s["id"] not in weg]
        stark = [s for s in neu if s["art"] != "Kontakt"]; kontakt = [s for s in neu if s["art"] == "Kontakt"]
        vm = [v for v in merk["vorgemerkt"] if frozenset((v["a"], v["b"])) == k]
        oft = p["stufe"] == "lose" and len({s["kapitel"] for s in kontakt}) >= KONTAKTE
        if p["stufe"] == "fremd" and not vm and not any(s["art"] == "Begegnung" for s in stark): continue
        if not (vm or oft or sum(s["gewicht"] for s in stark) >= 2): continue
        stark.sort(key=lambda s: (s["art"] != "Begegnung", -s["gewicht"], s["am"]))
        belege = [f'Beim Lesen aufgefallen ({v["kapitel"] or tagtext(v["am"])}): {v["grund"]}' for v in vm]
        belege += [f'{s["kapitel"]}, {tagtext(s["am"])}: ' + (f'„{s["zitat"]}“ ' if s["zitat"] and "„" not in s["zitat"] else f'{s["zitat"]} ' if s["zitat"] else "") + f'*({s["art"]})*' for s in stark[:4]]
        belege = list(dict.fromkeys(belege))
        if len(stark) > 4: belege.append(f"dazu {len(stark) - 4} weitere Zeichen")
        if oft: belege.append("Zusammen vorgekommen in: " + ", ".join(sorted({s["kapitel"] for s in kontakt})))
        letzte = max([v["am"] for v in vm] or [s["am"] for s in stark or kontakt])
        arten = [s["art"] for s in stark if s["art"] in STIMMUNG and s["am"] == max(x["am"] for x in stark if x["art"] in STIMMUNG)]
        v = vm[-1] if vm else {}
        vorschlag = v.get("stufe") or ("lose" if p["stufe"] == "fremd" else "vorhanden" if oft else "")
        out[schluessel(k)] = {"a": p["a"], "b": p["b"], "stufe": p["stufe"], "pfeil": p["pfeil"], "belege": belege, "vorschlag": vorschlag,
            "am": letzte, "stimmung": v.get("stimmung") or (STIMMUNG[arten[-1]] if arten else ""), "satz": v.get("text") or "",
            "richtung": v.get("richtung") or "", "ids": [s["id"] for s in neu] + [v["id"] for v in vm],
            "warum": "; ".join(sorted({s["kapitel"] for s in stark or kontakt} | {v["kapitel"] for v in vm if v["kapitel"]})) + (f': {v["grund"]}' if v else "")}
    return out


def tagtext(iso): return "{2}.{1}.{0}".format(*iso.split("-"))


NEIN, NUR = "nein, alles wie bisher", "gleich eng, aber die Stimmung ist anders"


def antworten_lesen(text):
    """{Paar: Kreuze und Felder} aus der Notiz."""
    out = {}
    for blk in re.split(r"^### ", text, flags=re.M)[1:]:
        m = re.match(r"(\S+) (?:und|↔|→|←) (\S+)", blk)
        if not m: continue
        feld = lambda f: (re.search(rf"^{f}:[ \t]*(.*?)[ \t]*$", blk, re.M) or [0, ""])[1]
        kreuze = [re.sub(r" \*\(Vorschlag\)\*$", "", x.strip()) for x in re.findall(r"^- \[[xX]\] (.+)$", blk, re.M)]
        out[schluessel(m.groups())] = {"kreuze": kreuze, "am": feld("Datum"), "stimmung": feld("Stimmung"), "satz": feld("Satz zum Paar")}
    return out


def eintragen(B, merk, k, g, wahl, am, stimmung, satz, richtung=None):
    """Eine beantwortete Frage übernehmen. g = gestellte Frage; wahl = nein, stimmung oder eine Stufe."""
    if wahl != "nein":
        if wahl == "stimmung":
            if g["stufe"] == "fremd": raise B.Fehler("Die beiden kennen sich noch nicht: bitte eine Stufe wählen")
            if not stimmung: raise B.Fehler("Bei „Stimmung“ fehlt noch das Wort")
        stufe = g["stufe"] if wahl == "stimmung" else wahl
        if stufe == g["stufe"] and not (stimmung or satz or richtung): raise B.Fehler(f"{stufe} sind sie schon: bitte eine Stimmung nennen oder „nein“ ankreuzen")
        if not satz and g["stufe"] == "fremd" and stufe != "fremd": satz = f"haben sich am {tagtext(am) if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', am) else am} kennengelernt *(offen)*"
        sauber = lambda t: re.sub(r"\s+", " ", (t or "").replace("|", "/")).strip()
        B.aendern(argparse.Namespace(a=g["a"], b=g["b"], stufe=stufe, am=am, ausloeser=sauber(g["warum"]), stimmung=sauber(stimmung) or None,
                                     richtung=richtung or g.get("richtung") or None, text=sauber(satz) or None, ziel=None), False)
    merk["erledigt"] += g["ids"]; merk["vorgemerkt"] = [v for v in merk["vorgemerkt"] if v["id"] not in g["ids"]]
    merk["gestellt"].pop(k, None); merken(merk)
    return f'{g["a"]} und {g["b"]}: ' + ("keine Veränderung" if wahl == "nein" else f'{g["stufe"]} → {stufe}' + (f", {stimmung}" if stimmung else ""))


def fragen(B, notiz):
    """Kreuze übernehmen, neu suchen, Notiz schreiben. Gibt (eingetragen, offene Fragen) zurück."""
    merk = merkzettel(); alt = notiz.read_text(encoding="utf-8"); da = antworten_lesen(alt); getan, hinweis = [], {}
    for k, a in da.items():
        g = merk["gestellt"].get(k)
        if not g or not a["kreuze"]: continue
        try:
            if len(a["kreuze"]) > 1: raise B.Fehler("Bitte nur ein Kästchen ankreuzen")
            w = {NEIN: "nein", NUR: "stimmung"}.get(a["kreuze"][0], a["kreuze"][0])
            if w not in ("nein", "stimmung", *B.STUFEN): raise B.Fehler("Das angekreuzte Kästchen kenne ich nicht")
            getan.append(eintragen(B, merk, k, g, w, a["am"] or g["am"], a["stimmung"], a["satz"]))
        except B.Fehler as e: hinweis[k] = str(e)
    offen = fragen_bauen(B.Netz(), merk, B.WELT, B.chronikdatei()); z = []
    for k, f in offen.items():
        g, a = merk["gestellt"].get(k), da.get(k)
        if g and a:      # was Simon schon hineingeschrieben hat, bleibt stehen
            for x in ("am", "stimmung", "satz"):
                if a[x] != g[x]: f[x] = a[x]
        kreuze = a["kreuze"] if g and a else []
        kasten = lambda t, v=False: f"- [{'x' if t in kreuze else ' '}] {t}" + (" *(Vorschlag)*" if v else "")
        ab = B.STUFEN.index(f["stufe"])
        wahl = [s for i, s in enumerate(B.STUFEN[:3]) if i != ab and (f["stufe"] != "tragend")]
        z += [f'### {f["a"]} {"und" if f["stufe"] == "fremd" else f["pfeil"]} {f["b"]}', "",
              ("Kennen sich laut Privatem Netz noch nicht. **Haben sie sich kennengelernt?**" if f["stufe"] == "fremd" else
               f'Im Privaten Netz: {f["stufe"]}. **Hat sich etwas verändert?**'), ""] + [f"- {b}" for b in f["belege"]] + [""]
        if k in hinweis: z += [f"**Noch nicht eingetragen:** {hinweis[k]}.", ""]
        z += [kasten(NEIN)] + ([] if f["stufe"] == "fremd" else [kasten(NUR, f["vorschlag"] == f["stufe"])]) + [kasten(s, s == f["vorschlag"]) for s in reversed(wahl)]
        z += ["", f'Datum: {f["am"]}', f'Stimmung: {f["stimmung"]}', f'Satz zum Paar: {f["satz"]}', ""]
    merk["gestellt"] = {k: {x: f[x] for x in ("a", "b", "stufe", "am", "stimmung", "satz", "richtung", "ids", "warum")} for k, f in offen.items()}
    merken(merk)
    kopf = alt.split("\n## Offen", 1)[0].rstrip("\n")
    neu = kopf + "\n\n## Offen\n\n" + ("\n".join(z) if z else "Keine offene Frage.\n")
    if neu != alt: notiz.write_text(neu, encoding="utf-8")
    return getan, offen, hinweis


def antworten(B, notiz, o):
    """Simons Antwort aus dem Chat übernehmen."""
    fragen(B, notiz); merk = merkzettel(); k = schluessel((o.a, o.b)); g = merk["gestellt"].get(k)
    if not g: raise B.Fehler(f"Zu {o.a} und {o.b} ist keine Frage offen. Direkt ändern: beziehungsdynamik.py aendern")
    richtung = o.richtung if not o.richtung or o.a == g["a"] else {"hin": "her", "her": "hin"}.get(o.richtung, o.richtung)
    a = antworten_lesen(notiz.read_text(encoding="utf-8")).get(k, g)
    satz = o.text if o.text is not None else a["satz"]; st = o.stimmung if o.stimmung is not None else a["stimmung"]
    return eintragen(B, merk, k, g, o.wahl, o.am or a["am"], st, satz, richtung)


def vormerken(B, o):
    n = B.Netz(); p = n.paare.get(frozenset((o.a, o.b)))
    if not p: raise B.Fehler(f"{o.a} und {o.b}: kein Paar im Privaten Netz (Vornamen verwenden)")
    try: datetime.date.fromisoformat(o.am)
    except ValueError: raise B.Fehler("Das Datum braucht die Form 2027-02-14")
    richtung = o.richtung if not o.richtung or o.a == p["a"] else {"hin": "her", "her": "hin"}.get(o.richtung, o.richtung)
    merk = merkzettel(); i = "v" + kennung(schluessel((o.a, o.b)), o.am, o.grund)
    if i not in {v["id"] for v in merk["vorgemerkt"]} | set(merk["erledigt"]):
        merk["vorgemerkt"].append({"id": i, "a": p["a"], "b": p["b"], "stufe": o.stufe or "", "am": o.am, "kapitel": o.kapitel or "",
                                   "grund": re.sub(r"\s+", " ", o.grund), "stimmung": o.stimmung or "", "richtung": richtung or "", "text": o.text or ""})
        merken(merk)
