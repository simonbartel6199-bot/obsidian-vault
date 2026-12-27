#!/usr/bin/env python3
"""Hält die Viertel- und Ortsbände mit den Büchern der Menschen in Gleichschritt (Simon, 25.12.2026: „Alles neue und
alles was sich ändert soll automatisch angepasst werden“).

Quelle sind die Bücher der Menschen (Buch_der_Menschen_Firbrook, Buch_der_Menschen_Doerfer): „## Viertel“ → „### Teilgebiet“
→ „**Name (Alter), Rolle** — …“. Daraus folgt in den Bänden:

  1. Personentabelle im Kapitel Menschen („| Teilgebiet | Name (Alter), Rolle |“): fehlt eine Person des Buchs, kommt eine
     Zeile dazu (hinter die letzte Zeile ihres Teilgebiets, mit der Bezeichnung, die der Band für dieses Teilgebiet
     benutzt); stimmt das Alter nicht, gilt das Alter des Buchs. Zeilen, die das Buch nicht kennt (Personen aus
     Personenbänden, Vollprofile), bleiben. Wird eine Person aus dem Buch gestrichen, fällt ihre Zeile weg.
  2. Alter in Kapitel 9 („; **Name**, 43“) wie im Buch.
  3. Zählzeilen: Die Zahlen folgen Simons eigener Zählung (sie zählen nicht jede Zeile mit), deshalb rechnet das Werkzeug
     nur die Änderung seit dem letzten Lauf nach (Stand in menschen_stand.json): neue oder gestrichene Personen ändern
     die Summe („: 98,“, „74 Benannte“, „**80 Benannte**“), Frauen und Männer (nach dem Vornamen im Namensregister) und
     die Zahl des Teilgebiets in der Verteilung („siebzehn im Kanalviertel“). Was sich nicht eindeutig ändern lässt
     („je elf …“, Vorname ohne Geschlecht), steht im Bericht.

Aufruf im Ordner Werkzeuge:
  python3 menschen.py pruefen            zeigt, was sich ändern würde
  python3 menschen.py schreiben          ändert die Bände und schreibt den Stand fort
  python3 menschen.py stand              setzt den Stand auf das heutige Buch, ohne etwas zu ändern
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HIER, "..", "Bände")
STAND = os.path.join(HIER, "menschen_stand.json")
BUECHER = (("Buch_der_Menschen_Firbrook.md", "Viertelband_"), ("Buch_der_Menschen_Doerfer.md", "Ortsband_"))
ZAHL = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf",
        "dreizehn", "vierzehn", "fünfzehn", "sechzehn", "siebzehn", "achtzehn", "neunzehn", "zwanzig"]
ZEHNER = {2: "zwanzig", 3: "dreißig", 4: "vierzig", 5: "fünfzig", 6: "sechzig", 7: "siebzig", 8: "achtzig", 9: "neunzig"}
EINER = ["", "ein", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun"]


def zahlwort(n):
    if n <= 20: return ZAHL[n]
    if n < 100: return (EINER[n % 10] + "und" if n % 10 else "") + ZEHNER[n // 10]
    return str(n)


WORTZAHL = {zahlwort(i): i for i in range(0, 100)}
WORTZAHL["ein"] = 1


def lies(p):
    with open(p, encoding="utf-8") as f: return f.read()


def schreib(p, t):
    with open(p, "w", encoding="utf-8") as f: f.write(t)


def buch(datei):
    """{Ort: [(Teilgebiet, Name, Alter, Rolle)]} in der Reihenfolge des Buchs."""
    out = {}; ort = tg = None
    for z in lies(os.path.join(B, datei)).split("\n"):
        if z.startswith("## "): ort = z[3:].strip(); tg = None; continue
        if z.startswith("### "): tg = z[4:].strip(); continue
        m = re.match(r"^\*\*([^(*]+?) \((\d+)\), (.+?)\*\*\s+—", z)   # Paare („**Markus (45) und Stéphanie …**“) zählen nicht einzeln
        if m and ort: out.setdefault(ort, []).append((tg, m[1].strip(), int(m[2]), m[3].strip()))
    return out


_GESCHLECHT = None


def geschlecht(name):
    """w, m oder None nach dem Vornamen im Namensvorrat (Rollen vorname_w, vorname_m)."""
    global _GESCHLECHT
    if _GESCHLECHT is None:
        _GESCHLECHT = {}
        try:
            sys.path.insert(0, HIER)
            import namen
            for e in namen.eintraege():
                r = e.get("rolle", "")
                if r in ("vorname_w", "vorname_m"):
                    _GESCHLECHT.setdefault(e["name"], r[-1])
        except Exception:
            pass
    for teil in re.sub(r"^(Dr\.|Prof\.)\s+", "", name).split():
        g = _GESCHLECHT.get(teil)
        if g: return g
    return None


def bandpfad(prefix, ort):
    p = os.path.join(B, prefix + ort.replace("ü", "ue").replace("ö", "oe").replace("ä", "ae") + ".md")
    return p if os.path.exists(p) else None


ZEILE = re.compile(r"^\| ([^|]+?) \| ([^|(]+?) \((\d+)\), ((?:[^|\\]|\\.)+?) \|$")   # „\|“ in Links ([[Hausbuch_…\|…]]) gehört zur Zelle


def tabelle_abgleichen(text, liste, entfernt, log, dazu=None, offen=None, ort=""):
    zeilen = text.split("\n")
    # Personentabelle: der Block mit Kopf „| Wo | Person, Rolle |“ bzw. Zeilen der Form oben im Kapitel Menschen
    idx = [i for i, z in enumerate(zeilen) if ZEILE.match(z)]
    if not idx: return text
    namen_tab = {}
    for i in idx:
        m = ZEILE.match(zeilen[i]); namen_tab.setdefault(m[2].strip(), i)
    # Bezeichnung je Teilgebiet des Buchs, wie der Band sie benutzt
    bez = {}
    for tg, n, a, r in liste:
        if n in namen_tab:
            bez.setdefault(tg, {}).setdefault(ZEILE.match(zeilen[namen_tab[n]])[1].strip(), 0)
            bez[tg][ZEILE.match(zeilen[namen_tab[n]])[1].strip()] += 1
    # Alter
    for tg, n, a, r in liste:
        if n in namen_tab:
            i = namen_tab[n]; m = ZEILE.match(zeilen[i])
            if int(m[3]) != a:
                zeilen[i] = f"| {m[1]} | {m[2]} ({a}), {m[4]} |"; log.append(f"Alter {n}: {m[3]} → {a} (Tabelle)")
    # gestrichene Personen
    for n in entfernt:
        if n in namen_tab:
            i = namen_tab[n]; log.append(f"Zeile gestrichen: {zeilen[i]}"); zeilen[i] = None
    # neue Personen
    for tg, n, a, r in liste:
        if n in namen_tab: continue
        if dazu is not None and n not in dazu:   # Lücke von früher: melden, nicht von selbst füllen
            if offen is not None: offen.append(f"{ort}: {n} ({a}) steht im Buch der Menschen, aber nicht in der Personentabelle des Bands")
            continue
        label = max(bez[tg].items(), key=lambda x: (x[1], x[0]))[0] if tg in bez else (tg or "")
        letzte = [i for i, z in enumerate(zeilen) if z and ZEILE.match(z) and ZEILE.match(z)[1].strip() == label]
        pos = (letzte[-1] if letzte else max(i for i, z in enumerate(zeilen) if z and ZEILE.match(z))) + 1
        zeilen.insert(pos, f"| {label} | {n} ({a}), {r} |"); log.append(f"Zeile neu: | {label} | {n} ({a}), {r} |")
        namen_tab = {ZEILE.match(z)[2].strip(): j for j, z in enumerate(zeilen) if z and ZEILE.match(z)}
    return "\n".join(z for z in zeilen if z is not None)


def alter_kapitel9(text, liste, log):
    for tg, n, a, r in liste:
        def f(m):
            if int(m[1]) != a: log.append(f"Alter {n}: {m[1]} → {a} (Text)")
            return f"**{n}**, {a}"
        text = re.sub(r"\*\*" + re.escape(n) + r"\*\*, (\d+)\b", f, text)
    return text


def zaehlzeilen(text, kopf, dn, dw, dm, d_tg, log, offen):
    """Ändert im Absatz, der mit kopf beginnt (oder in dem „**N Benannte**“ steht), die Summen um die Änderung."""
    zeilen = text.split("\n")
    for i, z in enumerate(zeilen):
        if not (z.startswith(kopf) if kopf else re.search(r"\*\*\d+ Benannte\*\*", z)): continue
        alt = z
        if dn:
            if kopf:
                m = re.search(r": (\d+)([,;.])", z) or re.search(r"(\d+) Benannte", z)
                if m:
                    z = z[:m.start(1)] + str(int(m[1]) + dn) + z[m.end(1):]
                else: offen.append(f"Summe nicht gefunden: {kopf}")
            else:
                z = re.sub(r"\*\*(\d+) Benannte\*\*", lambda m: f"**{int(m[1]) + dn} Benannte**", z, count=1)
        if dw or dm:
            m = re.search(r"(\d+) Frauen und (\d+) Männer", z)
            if m: z = z[:m.start()] + f"{int(m[1]) + dw} Frauen und {int(m[2]) + dm} Männer" + z[m.end():]
        if kopf:
            for tg, d in d_tg.items():
                if not d: continue
                stich = re.sub(r"^(Am|Im|An der|In der|In den|Die|Der|Das|Bei den|Auf dem)\s+", "", tg).split(":")[0].split(" und ")[0].strip()
                stich = stich.split()[0] if stich else stich
                pos = z.find(stich) if stich else -1
                w_ = "|".join(sorted(WORTZAHL, key=len, reverse=True))
                m = None
                if pos > 0:   # das Zahlwort direkt vor dem Teilgebiet: „siebzehn im Kanalviertel“, ohne Komma dazwischen, höchstens vier Wörter
                    for m_ in re.finditer(r"(?:\b(je)\s+)?\b(" + w_ + r")\b", z[:pos], re.I):
                        zw = z[m_.end():pos]
                        if "," not in zw and ";" not in zw and len(zw.split()) <= 4: m = m_
                if not stich or not m or m[1]:
                    offen.append(f"{kopf}: Zahl für „{tg}“ ({d:+d}) bitte von Hand prüfen"); continue
                neu = zahlwort(WORTZAHL[m[2].lower()] + d)
                if m[2][0].isupper(): neu = neu.capitalize()
                z = z[:m.start(2)] + neu + z[m.end(2):]
        if z != alt: zeilen[i] = z; log.append(f"Zählzeile: {kopf or 'Kapitel Menschen'} angepasst")
    return "\n".join(zeilen)


def lauf(schreiben_=False, nur_stand=False):
    stand = json.loads(lies(STAND)) if os.path.exists(STAND) else {}
    neu_stand, log, offen = {}, [], []
    for datei, prefix in BUECHER:
        orte = buch(datei)
        btext = lies(os.path.join(B, datei)); balt = btext
        for ort, liste in orte.items():
            namen = [n for _, n, _, _ in liste]
            neu_stand[ort] = {n: tg for tg, n, _, _ in liste}
            if nur_stand or ort not in stand: continue
            alt = stand[ort]
            dazu = [(tg, n) for tg, n, _, _ in liste if n not in alt]
            weg = [(tg, n) for n, tg in alt.items() if n not in neu_stand[ort]]
            dw = dm = 0; d_tg = {}
            for tg, n in dazu + [(t, n) for t, n in weg]:
                s = 1 if (tg, n) in dazu else -1
                g = geschlecht(n)
                if g == "w": dw += s
                elif g == "m": dm += s
                else: offen.append(f"{ort}: Geschlecht von {n} unklar, Frauen/Männer von Hand prüfen")
                d_tg[tg] = d_tg.get(tg, 0) + s
            dn = len(dazu) - len(weg)
            for _, n in dazu: log.append(f"{ort}: neu {n}")
            for _, n in weg: log.append(f"{ort}: gestrichen {n}")
            if dn or dw or dm:
                btext = zaehlzeilen(btext, f"**Verteilung {ort}.**", dn, dw, dm, d_tg, log, offen)
            p = bandpfad(prefix, ort)
            if not p: continue
            t = lies(p); t0 = t
            t = tabelle_abgleichen(t, liste, [n for _, n in weg], log, {n for _, n in dazu}, offen, ort)
            t = alter_kapitel9(t, liste, log)
            if dn or dw or dm: t = zaehlzeilen(t, None, dn, dw, dm, {}, log, offen)
            if t != t0 and schreiben_: schreib(p, t)
        if btext != balt and schreiben_: schreib(os.path.join(B, datei), btext)
    if schreiben_ or nur_stand:
        schreib(STAND, json.dumps(neu_stand, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    return log, offen


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
    if a == "stand":
        lauf(nur_stand=True); print("Stand gesetzt.")
    elif a in ("pruefen", "schreiben"):
        log, offen = lauf(schreiben_=(a == "schreiben"))
        for z in log: print(("geändert: " if a == "schreiben" else "würde ändern: ") + z)
        for z in offen: print("offen: " + z)
        if not log and not offen: print("Bände und Bücher der Menschen stimmen überein.")
    else:
        print(__doc__)
