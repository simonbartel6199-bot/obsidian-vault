#!/usr/bin/env python3
"""Namenszusatz „ II“ für Firbrook II (Simon, 27.12.2026: Zusatz „II“, damit Obsidian-Links nicht in die Welt Firbrook springen).

Jede Notiz dieser Welt heißt „<Name> II.md“; Links auf sie lauten [[<Name> II|<Name>]]. Die Werkzeuge sind eine Kopie der
Werkzeuge von Firbrook und arbeiten mit den Namen ohne Zusatz. Deshalb nimmt `ent` den Zusatz vor einem Lauf weg und `an`
setzt ihn danach wieder (alle_notizen.sh und pflege.py tun das selbst).

  python3 ii_namen.py an     Zusatz setzen (Dateinamen und Links)
  python3 ii_namen.py ent    Zusatz entfernen
  python3 ii_namen.py stand  wie viele Notizen mit und ohne Zusatz

Ausgenommen: der Ordner Werkzeuge. Mit umgeschrieben werden die Berichte dieser Welt in „00 Inbox“ („… Firbrook II.md“)."""
import os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WELT = os.path.dirname(HIER)
VAULT = os.path.dirname(os.path.dirname(WELT))
SUF = " II"
LINK = re.compile(r"(!?)\[\[([^\]\|#\n\\]+?)(#[^\]\|\n\\]*)?(\\?\|[^\]\n]*)?\]\]")

def notizen():
    for root, ds, fs in os.walk(WELT):
        if os.path.relpath(root, WELT).split(os.sep)[0] == "Werkzeuge": continue
        for f in fs:
            if f.endswith(".md"): yield os.path.join(root, f)

def berichte():
    ib = os.path.join(VAULT, "00 Inbox")
    return [os.path.join(ib, f) for f in os.listdir(ib) if f.endswith("Firbrook II.md")] if os.path.isdir(ib) else []

def stamm(p):
    s = os.path.basename(p)[:-3]
    return s[:-len(SUF)] if s.endswith(SUF) else s

TAB = [False]   # in einer Tabellenzeile braucht der Alias „\|“

def umschreiben(dateien, f):
    n = 0
    for p in dateien:
        t = open(p, encoding="utf-8").read()
        zeilen = []
        for z in t.split("\n"):
            TAB[0] = z.lstrip().startswith("|")
            zeilen.append(LINK.sub(f, z))
        u = "\n".join(zeilen)
        if u != t:
            open(p, "w", encoding="utf-8").write(u); n += 1
    return n

def an():
    alle = list(notizen()); staemme = {stamm(p) for p in alle}
    for p in alle:
        if not os.path.basename(p)[:-3].endswith(SUF):
            os.rename(p, p[:-3] + SUF + ".md")
    def f(m):
        bang, ziel, kopf, alias = m.groups()
        z = ziel.strip(); basis = z.split("/")[-1]
        if basis.endswith(SUF) or basis not in staemme: return m.group(0)
        neu = z + SUF
        if bang: return f"{bang}[[{neu}{kopf or ''}{alias or ''}]]"
        sep = "\\|" if TAB[0] else "|"
        return f"[[{neu}{kopf or ''}{alias or sep + basis + (' › ' + kopf[1:] if kopf else '')}]]"
    return umschreiben(list(notizen()) + berichte(), f)

def ent():
    for p in list(notizen()):
        if os.path.basename(p)[:-3].endswith(SUF):
            ziel = p[:-3 - len(SUF)] + ".md"
            if not os.path.exists(ziel): os.rename(p, ziel)
    staemme = {stamm(p) for p in notizen()}
    def f(m):
        bang, ziel, kopf, alias = m.groups()
        z = ziel.strip(); basis = z.split("/")[-1]
        if not basis.endswith(SUF) or basis[:-len(SUF)] not in staemme: return m.group(0)
        alt = z[:-len(SUF)]; b = basis[:-len(SUF)]
        if alias and alias.lstrip("\\") in ("|" + b, "|" + b + (" › " + kopf[1:] if kopf else "")): alias = None
        return f"{bang}[[{alt}{kopf or ''}{alias or ''}]]"
    return umschreiben(list(notizen()) + berichte(), f)

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "stand"
    if a == "an": print(f"Zusatz gesetzt, {an()} Dateien mit Links angepasst")
    elif a == "ent": print(f"Zusatz entfernt, {ent()} Dateien mit Links angepasst")
    else:
        alle = list(notizen()); m = sum(1 for p in alle if os.path.basename(p)[:-3].endswith(SUF))
        print(f"{m} von {len(alle)} Notizen mit Zusatz")
