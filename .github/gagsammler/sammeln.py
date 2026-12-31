#!/usr/bin/env python3
"""Baut „00 Inbox/Scherznamen und Running Gags.md“ aus beiden Firbrook-Welten (Simon, 29.12.2026)
und, in einem eigenen Abschnitt, aus der Lundharde (Simon, 31.12.2026).

  sammeln.py <vault>            schreibt das Sammeldokument
  sammeln.py <vault> --probe    zeigt nur die Zahlen

Die Welten werden nur gelesen. Gelesen wird je Welt:
  Erzählgrundlagen/Running_Gags_Firbrook.md     je „## “-Kapitel ein Gag (außer „Regeln“ und „Scherznamen“)
  Erzählgrundlagen/Privates_Netz_Firbrook.md    Kapitel mit „Späße“ im Titel, je Spaß „- **Name.** Text“
  Bände/Namensregister_neutral.md               Hinweis „Zurückgehalten“
  Werkzeuge/namen_vorrat.json                   Scherznamen (Abschnitt 8); wer sie trägt, aus Stichworte/Personen
Für die Lundharde:
  Erzählgrundlagen/Running_Gags_Lundharde.md    je „## “-Kapitel ein Gag; Kapitel „Scherznamen“: Tabelle | Name | Wer | Steht in |
  Bände/Freundeskreis_um_Walls_of_Seven.md      Kapitel „Was sich eingespielt hat“, je Spaß „- **Name.** Text“
Fehlt eine Quelle oder ist sie nicht lesbar, bricht das Skript ab und lässt das Sammeldokument, wie es ist.
"""
import glob
import json
import os
import re
import sys

WELTEN = [("Firbrook II", " II"), ("Firbrook", "")]     # Ordner unter „10 Welten“, Zusatz der Notiznamen
LUNDHARDE = "Lundharde"
L_GAGS, L_FREUNDE = "Running_Gags_Lundharde", "Freundeskreis_um_Walls_of_Seven"
ZIEL = os.path.join("00 Inbox", "Scherznamen und Running Gags.md")
SPASS = re.compile(r"^- \*\*(.+?)\*\*\s*(.*)$")


def lies(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def kapitel(text, ebene):
    """[(Überschrift, Inhalt)] aller Überschriften genau dieser Ebene; eine höhere Ebene beendet das Kapitel."""
    out, titel, puffer = [], None, []
    for z in text.split("\n"):
        m = re.match(r"^(#{1,6}) (.+?)\s*$", z)
        if m and len(m[1]) <= ebene:
            if titel is not None:
                out.append((titel, "\n".join(puffer)))
            titel, puffer = (m[2] if len(m[1]) == ebene else None), []
        elif titel is not None:
            puffer.append(z)
    if titel is not None:
        out.append((titel, "\n".join(puffer)))
    return out


def ohne_nummer(t):
    return re.sub(r"^\d+ · ", "", t)


def anker(t):
    """Überschrift, wie Obsidian sie in einem Link erwartet."""
    return re.sub(r"\s+", " ", re.sub(r"[#|^:%\[\]\\]", " ", t)).strip()


def sauber(t):
    return re.sub(r"\n-{3,}\s*$", "", t.strip()).strip()


def leser_gags(note, wurzel):
    out = []
    for titel, inhalt in kapitel(lies(os.path.join(wurzel, "Erzählgrundlagen", note + ".md")), 2):
        if ohne_nummer(titel) in ("Regeln", "Scherznamen"):   # Scherznamen haben unten ihre eigene Liste (Simon, 29.12.2026)
            continue
        zeilen = sauber(inhalt).split("\n")
        text = re.sub(r"\n{3,}", "\n\n", "\n".join(z for z in zeilen if not z.startswith("|"))).strip()
        tabelle = [z for z in zeilen if z.startswith("|")]
        out.append((ohne_nummer(titel), text, tabelle, f"[[{note}#{anker(titel)}|Quelle]]"))
    return out


def figuren_gags(note, wurzel, ordner="Erzählgrundlagen", wort="Späße"):
    out = []
    ks = [k for k in kapitel(lies(os.path.join(wurzel, ordner, note + ".md")), 2) if wort in k[0]]
    if not ks:
        raise ValueError(f"{note}: kein Kapitel mit „{wort}“ im Titel")
    for titel, inhalt in ks:
        gruppe, ziel = "", titel
        for z in inhalt.split("\n"):
            m = re.match(r"^#{3,6} (.+?)\s*$", z)
            if m:
                gruppe = ziel = m[1]
            m = SPASS.match(z)
            if m:
                out.append((gruppe, m[1], m[2], f"[[{note}#{anker(ziel)}|Quelle]]"))
            elif out and re.match(r"^\s+\S", z):          # eingerückte Fortsetzung des Spaßes darüber
                g, n, t, q = out[-1]
                out[-1] = (g, n, f"{t} {z.strip()}", q)
    return out


def traeger(name, suf, wurzel):
    """Alter und Rolle aus der Personennotiz, wenn jemand in der Welt so heißt."""
    ps = sorted(glob.glob(os.path.join(wurzel, "Stichworte", "Personen", "*", glob.escape(name + suf) + ".md")))
    if not ps:
        return None
    t = lies(ps[0])
    rolle = re.search(r'^rolle: "?(.*?)"?$', t, re.M)
    alter = re.search(r"^alter: (\d+)", t, re.M)
    return " · ".join(x for x in (alter and alter[1], rolle and rolle[1].split(";")[0]) if x)


def scherznamen(welt, suf, wurzel):
    """{Name: (Gruppe, Angaben zum Träger oder None)}"""
    v = json.loads(lies(os.path.join(wurzel, "Werkzeuge", "namen_vorrat.json")))
    out = {}
    for b in v["bloecke"]:
        if b.get("abschnitt") == "8":
            for n in b.get("namen", []):
                out[n["name"]] = (b.get("label") or "", traeger(n["name"], suf, wurzel))
    if not out:
        raise ValueError(f"{welt}: keine Scherznamen im Namensvorrat")
    return out


def zurueckgehalten(suf, wurzel):
    """Der Hinweis „Zurückgehalten“ aus dem Namensregister, wenn es einen gibt."""
    m = re.search(r"^\*\*Zurückgehalten:\*\* .+$", lies(os.path.join(wurzel, "Bände", f"Namensregister_neutral{suf}.md")), re.M)
    return m[0] if m else ""


def lundharde_namen(wurzel):
    """[(Name, Angaben, Fundstelle)] aus der Tabelle im Kapitel „Scherznamen“; das Alter kommt aus der Personennotiz."""
    ks = [i for t, i in kapitel(lies(os.path.join(wurzel, "Erzählgrundlagen", L_GAGS + ".md")), 2) if ohne_nummer(t) == "Scherznamen"]
    if not ks:
        raise ValueError(f"{L_GAGS}: kein Kapitel „Scherznamen“")
    out = []
    for z in [z for z in ks[0].split("\n") if z.startswith("|")][2:]:
        sp = [s.strip() for s in re.split(r"(?<!\\)\|", z)[1:-1]]
        if len(sp) != 3:
            raise ValueError(f"{L_GAGS}: Zeile in „Scherznamen“ hat nicht drei Spalten: {z}")
        name, wer, stelle = sp
        for note in (f"{name} ({LUNDHARDE})", name):
            ps = glob.glob(os.path.join(wurzel, "Stichworte", "Personen", "**", glob.escape(note) + ".md"), recursive=True)
            if ps:
                alter = re.search(r"^alter: (\d+)", lies(ps[0]), re.M)
                wer = f"[[{note}\\|{alter[1] + ' · ' if alter else ''}{wer}]]"
                break
        out.append((name, wer, stelle))
    return sorted(out, key=lambda x: x[0].casefold())


def lundharde(vault):
    """Der eigene Abschnitt der Lundharde und seine Zahlen."""
    w = os.path.join(vault, "10 Welten", LUNDHARDE)
    gags = leser_gags(L_GAGS, w)
    spaesse = figuren_gags(L_FREUNDE, w, "Bände", "eingespielt")
    namen = lundharde_namen(w)
    z = [f"## {LUNDHARDE}", "", f"### {LUNDHARDE} · Leserschaft", ""]
    for name, text, tabelle, quelle in gags:
        z += gag_block(LUNDHARDE, name, text, tabelle, quelle)
    z += [f"### {LUNDHARDE} · Figuren", "", "#### Freundeskreis um Walls of Seven", ""]
    z += [f"- **{name}** {text} *({LUNDHARDE} · {quelle})*" for _, name, text, quelle in spaesse]
    z += ["", f"### {LUNDHARDE} · Scherznamen", "", "| Name | Wer | Steht in |", "|---|---|---|"]
    z += [f"| {a} | {b} | {c} |" for a, b, c in namen]
    return z + [""], (LUNDHARDE, len(gags), len(spaesse), len(namen), len(namen))


def gag_block(welt, name, text, tabelle, quelle):
    z = [f"#### {name}", "", f"*{welt} · {quelle}*", ""]
    if text:
        z += [text, ""]
    if tabelle:
        z += [f"> [!note]- Vorrat ({max(0, len(tabelle) - 2)})"] + ["> " + t for t in tabelle] + [""]
    return z


def zelle(t):
    return re.sub(r"(?<!\\)\|", r"\\|", t)


def bauen(vault):
    daten = []
    for welt, suf in WELTEN:
        w = os.path.join(vault, "10 Welten", welt)
        daten.append((welt, suf, leser_gags(f"Running_Gags_Firbrook{suf}", w), figuren_gags(f"Privates_Netz_Firbrook{suf}", w), scherznamen(welt, suf, w)))
    zahl = [(welt, len(l), len(f), len(s), sum(1 for x in s.values() if x[1] is not None)) for welt, _, l, f, s in daten]
    abschnitt, l_zahl = lundharde(vault)
    zahl.append(l_zahl)
    z = ["---", "dokumentart: arbeit", "---", "# Scherznamen und Running Gags", "",
         "*Erzeugt von `.github/gagsammler/sammeln.py` nach jedem Push. Hier nichts von Hand ändern, der nächste Lauf "
         "überschreibt es. Neue Einträge kommen an ihre Stelle in der Welt (siehe unten).*", "",
         "| Welt | Gags für die Leserschaft | Späße zwischen Figuren | Scherznamen | davon vergeben |", "|---|---|---|---|---|"]
    z += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in zahl]
    z += ["", "## Running Gags für die Leserschaft", ""]
    for welt, _, gags, _, _ in daten:
        z += [f"### {welt} · Leserschaft", ""]
        if not gags:
            z += ["*Noch keine.*", ""]
        for name, text, tabelle, quelle in gags:
            z += gag_block(welt, name, text, tabelle, quelle)
    z += ["## Späße zwischen Figuren", ""]
    for welt, _, _, spaesse, _ in daten:
        z += [f"### {welt} · Figuren", ""]
        if not spaesse:
            z += ["*Noch keine.*", ""]
        letzte = ""
        for gruppe, name, text, quelle in spaesse:
            if gruppe != letzte:
                z += ([""] if z[-1] else []) + [f"#### {gruppe}", ""]
                letzte = gruppe
            z.append(f"- **{name}** {text} *({welt} · {quelle})*")
        if z[-1]:
            z.append("")
    z += ["## Scherznamen", "", "Wer den Namen trägt, mit Alter und Rolle; „frei“ heißt im Vorrat, aber nicht vergeben; "
          "„–“ heißt, dass die Welt den Namen nicht führt.", "",
          "| Name | " + " | ".join(d[0] for d in daten) + " |", "|---" * (len(daten) + 1) + "|"]
    alle = {n: s[n][0] for *_, s in reversed(daten) for n in s}
    for n in sorted(alle, key=lambda x: (alle[x], x.casefold())):
        sp = []
        for _, suf, _, _, s in daten:
            if n not in s:
                sp.append("–")
            elif s[n][1] is None:
                sp.append("frei")
            else:
                sp.append(f"[[{n}{suf}\\|{zelle(s[n][1]) or n}]]")
        z.append(f"| {n}{' (' + alle[n] + ')' if alle[n] else ''} | " + " | ".join(sp) + " |")
    for h in dict.fromkeys(zurueckgehalten(suf, os.path.join(vault, "10 Welten", welt)) for welt, suf in WELTEN):
        if h:
            z += ["", h]
    z += [""] + abschnitt + ["## So kommt ein neuer Eintrag hierher", "",
          "- **Gag für die Leserschaft:** eigenes Kapitel „## Nummer · Name“ in `Running_Gags_Firbrook` der Welt, darunter "
          "„**Formel.** …“ und „**Wo.** …“, bei Bedarf „**Vorlage.** …“ und eine Tabelle mit dem Vorrat.",
          "- **Spaß zwischen Figuren:** Zeile „- **Name.** Text“ im Kapitel „Laufende Späße und Rituale“ in "
          "`Privates_Netz_Firbrook` der Welt, gern unter einer Zwischenüberschrift „### Figur“.",
          "- **Scherzname:** in Firbrook II im Ordner Werkzeuge `python3 namen.py neu \"<Name>\" --rolle scherz`. "
          "Steht die Person in einem Band, erscheint sie hier mit Alter und Rolle.",
          "- **Lundharde:** Gag als eigenes Kapitel und Scherzname als Zeile im Kapitel „Scherznamen“ von "
          "`Running_Gags_Lundharde`; Späße des Freundeskreises in `Freundeskreis_um_Walls_of_Seven`, Kapitel "
          "„Was sich eingespielt hat“."]
    return "\n".join(z) + "\n", zahl


def main(a):
    if not a:
        print(__doc__)
        return 2
    try:
        text, zahl = bauen(a[0])
    except (OSError, ValueError, KeyError) as e:
        print(f"Abbruch, Sammeldokument unverändert: {e}", file=sys.stderr)
        return 1
    for w, l, f, s, v in zahl:
        print(f"{w}: {l} Gags für die Leserschaft, {f} Späße zwischen Figuren, {s} Scherznamen ({v} vergeben)")
    if "--probe" not in a:
        with open(os.path.join(a[0], ZIEL), "w", encoding="utf-8") as f:
            f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
