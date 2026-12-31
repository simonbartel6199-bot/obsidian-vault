"""Liest alle Personen mit Alter aus den Bänden und schreibt personen.json.

Wie personen.py in Firbrook, für die Schreibweisen der Lundharde:
  **Broder Fehn (59), Hafenmeister des Yachthafens** — …     Personenzeile, auch mehrere je Absatz
  **Bernhard Ohlrich (61), Dombaumeister.** …
  | Name | Alter | Position |                                  Tabellen mit Name (oder Person) und Alter
  … Leitung: Ingrid Bahnsen (56) …                             im Fließtext oder in einer Zelle genannt
Aufruf im Ordner Werkzeuge: python3 personen.py
"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quellen import HIER, OHNE_PERSONEN, baende, sauber

G = r"[A-ZÄÖÜÁÉÍÓÚØ]"
WORT = G + r"[\w'’.-]*"
NAME = rf"(?:(?:Prof\. )?Dr\. )?{WORT}(?:-{WORT})*(?: (?:von der|von|van der|van den|van|de|zu|al|el|{WORT})(?=[ \w]))*(?: {WORT})"
VORN = re.compile(rf"\*\*({NAME}) \((\d{{1,3}})\)([^*]*)\*\*\s*[—.,]?\s*(.*)$")
IRG = re.compile(rf"(?<![\w-])({NAME}) \((\d{{1,2}})\)")
ROLLE = (r"(?:Bürgermeister(?:in)?|Landrätin|Landrat|Bischof|Pastor(?:in)?|Pfarrer(?:in)?|Direktor(?:in)?|Leiter(?:in)?|Leitung|Kanzler|Trainer(?:in)?|"
         r"Co-Trainer(?:in)?|Torwarttrainer(?:in)?|Steuermann|Vorsitz(?:ende[r]?)?|Geschäftsführer(?:in)?|Wehrführer(?:in)?|Kreisbrandmeister(?:in)?|Rektor(?:in)?|"
         r"Schulleiter(?:in)?|Frau|Herr|Tochter|Sohn|Mutter|Vater|Schwester|Bruder|Wirt(?:in)?|Kapitän(?:in)?|Chefredakteur(?:in)?|Stellvertreter(?:in)?|Dombaumeister|"
         r"\w+direktorin|\w+direktor|\w+rätin|\w+rat|Dom\w+|Kantor(?:in)?|Posten-Chefin|Großvater|Großmutter|Eltern|Geführt|Sitz|von|"
         r"Kämmerer|Kämmerin|Intendant(?:in)?|Dekan(?:in)?|Propst|Generalvikar|Inhaber(?:in)?|Pächter(?:in)?|Der|Die|Das|Und|Mit|Bei|Von|Seine|Ihre|Ihr|Sein|Dazu)")
KEINE = re.compile(r"^(Freiherr|Freifrau|Freiin|(?:Seine?|Ihre?) \w+|Zug|Hof|Baujahr|Platz|Linie|Kennung|Gleis|Abteilung|Stufe|Nr|Typ|Kapitel|Halle|Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\b")


def teile(name):
    """Rollenwort vor dem Namen abtrennen: („Trainer“, „Andre Falk“)."""
    name = re.sub(r"^(?!Prof\.)\w{3,}\. ", "", name)   # „Leute. Focko Eilts“
    m = re.match(rf"^((?:{ROLLE} )+)(.+)$", name)
    return (m[1].strip(), m[2]) if m and len(m[2].split()) >= 2 else ("", name)


def lesen():
    out = []
    for band, text in baende().items():
        if band in OHNE_PERSONEN: continue
        cur = [None] * 7; kopf = None; vor = ""
        for i, l in enumerate(text.split("\n"), 1):
            m = re.match(r"^(#{1,6}) (.*)", l)
            if m:
                lv = len(m[1]); cur[lv] = m[2].strip(); cur[lv + 1:] = [None] * (6 - lv); kopf = None; vor = ""; continue
            sect = [h for h in cur if h]
            def dazu(name, alter, rolle, txt, art):
                if KEINE.match(name): return   # „Seine Frau Inken (39)“: ohne Nachnamen keine eigene Notiz
                titel, name = teile(name)
                if len(name.split()) < 2 or KEINE.match(name) or not 0 < int(alter) < 111: return
                p = dict(name=name, alter=int(alter), rolle=rolle.strip(" ,.;·—"), text=txt.strip(), band=band,
                         abschnitt=sect[-1] if sect else "", kopf=sect, zeile=i, art=art)
                if titel and titel not in ("Der", "Die", "Das", "Und", "Mit", "Bei", "Von", "Dazu", "Frau", "Herr"): p["rolle"] = p["rolle"] or titel
                out.append(p)
            if l.startswith("|"):
                c = [x.replace("\\|", "|").strip() for x in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
                if "Alter" in c and ("Name" in c or "Person" in c): kopf = c; continue
                if set(l) <= set("|-: "): continue
                if kopf and len(c) == len(kopf):
                    n = c[kopf.index("Name" if "Name" in kopf else "Person")].replace("*", ""); a = c[kopf.index("Alter")]
                    n = re.sub(r"\s*\([^)]*\)$", "", n)
                    n = re.sub(r"^([\w-]+), (?:Freiherr|Freifrau|Freiin) (von \w+)$", r"\1 \2", n)
                    if re.fullmatch(r"\d{1,3}", a) and len(n.split()) >= 2:
                        rest = [x for j, x in enumerate(c) if kopf[j] not in ("Name", "Person", "Alter", "Nr.", "Tiefenstufe") and x]
                        dazu(n, a, sauber(rest[0]) if rest else "", " · ".join(rest[1:] + ([sauber(vor)] if vor else [])), "tabelle")
                        continue
                for x in c:
                    for mm in IRG.finditer(x.replace("**", "")):
                        andere = [y.replace("**", "") for y in c if y != x]
                        if andere and re.fullmatch(r"(?:Mandat|Amt|Betrieb|Eigentum|Verband)(?: und (?:Mandat|Amt|Betrieb|Eigentum|Verband))?", andere[0]):
                            andere = andere[1:] or andere   # Akteurstabelle des öffentlichen Netzes: Name, Art, Rolle im Netz
                        dazu(mm[1], mm[2], sauber(andere[0]) if andere else "", " · ".join(andere[1:]), "zelle")
                continue
            kopf = None
            if l.strip(): vor = l if re.match(r"^\*\*.*\*\*$", l.strip()) and len(l) < 160 else ""
            m = VORN.match(re.sub(r"^\s*(?:> ?|[-*] |\d+\. )*", "", l))
            if m and "·" not in m[3]:
                dazu(m[1], m[2], m[3].lstrip(", "), m[4], "prosa"); fuehrend = m[1]
            else: fuehrend = None
            for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ„*])|\s·\s", l):
                roh = s.replace("**", "").strip("- >*")
                for mm in IRG.finditer(roh):
                    if fuehrend and mm[1] == fuehrend: continue
                    r = re.match(r"^, ([^,.;()]{3,70})", roh[mm.end():])
                    dazu(mm[1], mm[2], r[1] if r else "", roh, "text")
    # Führungswort vor dem Namen, das sonst ohne steht („Kommandant Jan Voss“): gleicher Name, gleiches Alter
    ohne = {(p["name"], p["alter"]) for p in out}
    for p in out:
        w = p["name"].split(" ", 1)
        if len(w) == 2 and not w[0].endswith(".") and len(w[1].split()) >= 2 and (w[1], p["alter"]) in ohne: p["rolle"] = p["rolle"] or w[0]; p["name"] = w[1]
    mit = {(re.sub(r"^(Prof\. )?Dr\. ", "", p["name"]), p["alter"]): p["name"] for p in out if "Dr. " in p["name"]}
    for p in out: p["name"] = mit.get((p["name"], p["alter"]), p["name"])
    gesehen = set(); neu = []
    for p in out:
        k = (p["name"], p["band"], p["zeile"], p["text"][:60])
        if k not in gesehen: gesehen.add(k); neu.append(p)
    return neu


if __name__ == "__main__":
    out = lesen()
    json.dump(out, open(os.path.join(HIER, "personen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    by = collections.defaultdict(set)
    for p in out: by[p["name"]].add(p["alter"])
    print(len(out), "Personenstellen,", len(by), "Namen")
    for n, a in sorted(by.items()):
        if len(a) > 1: print("VERSCHIEDENES ALTER", n, sorted(a), sorted({p["band"] for p in out if p["name"] == n}))
