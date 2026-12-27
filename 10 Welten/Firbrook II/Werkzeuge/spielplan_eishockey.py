#!/usr/bin/env python3
"""Spielplan Eishockey (MLH) für die Candlewick Ospreys, Saisons 2026/27 und 2027/28. Deterministisch.
60 Spieltage, jeder viermal gegen jeden; Freitag und Sonntag, jede zweite Woche dazu Dienstag oder Donnerstag."""
import json, random, datetime as dt, re, sys
MLH = ["Candlewick HC","Kilbrannan Stags","EC Hohenstein","EHC Kaltenbrunn","Glenrowan Highlanders","ERC Bergfeld","Skarvik Frost",
       "HC Val d'Orsenne","Fort Bellamy Voyageurs","Port Lismore Pirates","Halbrook Hawks","Saint-Aldric Voltigeurs","Corrbridge Blades",
       "Altenhafen Seewölfe","Tarnmouth Tide","Stonehaven Kings"]
def berger(n):
    t = list(range(n)); rounds = []
    for r in range(n - 1):
        pairs = []
        for i in range(n // 2):
            a, b = t[i], t[n - 1 - i]
            if i == 0: a, b = (a, b) if r % 2 == 0 else (b, a)
            elif (i + r) % 2: a, b = b, a
            pairs.append((a, b))
        rounds.append(pairs); t = [t[0]] + [t[-1]] + t[1:-1]
    return rounds
def advent1(y):
    d = dt.date(y, 12, 24)
    while d.weekday() != 6: d -= dt.timedelta(1)
    return d - dt.timedelta(21)
def nth_sun(y, m, n):
    d = dt.date(y, m, 1)
    while d.weekday() != 6: d += dt.timedelta(1)
    return d + dt.timedelta(7 * (n - 1))
def termine(y):
    start = dt.date(y, 9, 15)
    while start.weekday() != 4: start += dt.timedelta(1)          # erster Freitag ab 15. September
    nov = nth_sun(y, 11, 2); feb = nth_sun(y + 1, 2, 2)              # Pausen: Woche bis zum 2. Sonntag im November und im Februar (Spiel auf dem Miner's Lake)
    pause = set(); 
    for p in (nov, feb):
        for k in range(-6, 1): pause.add(p + dt.timedelta(k))
    sperr = {dt.date(y, 12, 24), dt.date(y, 12, 25), dt.date(y, 12, 26), dt.date(y, 12, 31), dt.date(y + 1, 1, 1), advent1(y) + dt.timedelta(14)}   # Weihnachten, Silvester, Neujahr; dritter Advent (Mettenschicht)
    out = []; d = start; wk = 0
    while len(out) < 60:
        week = [d, d + dt.timedelta(2)]                                 # Freitag, Sonntag
        if wk % 3 != 0: week.append(d + dt.timedelta(4 if wk % 2 == 0 else 6))   # in zwei von drei Wochen dazu Dienstag oder Donnerstag
        for x in week:
            if x not in pause and x not in sperr and len(out) < 60: out.append(x)
        d += dt.timedelta(7); wk += 1
    return sorted(out), dict(november=[min(p for p in pause if p.month == 11).isoformat(), nov.isoformat()],
                             februar=[min(p for p in pause if p.month == 2).isoformat(), feb.isoformat()])
def plan(y, seed, blocked, freiluft):
    rng = random.Random(seed); idx = list(range(16)); rng.shuffle(idx)
    hr = berger(16); rr = [[(b, a) for a, b in r] for r in hr]
    perm = list(range(15)); rng.shuffle(perm)
    hr2 = [hr[i] for i in perm]; rr2 = [[(b, a) for a, b in r] for r in hr2]
    rounds = hr + rr + rr2 + hr2
    dates, pausen = termine(y)
    O = idx.index(0)
    def o_home(r): return any(a == O for a, b in r)
    # Heim/Auswärts-Folge der Ospreys: gesperrte Arena-Tage auswärts, Freiluftspiel zu Hause, höchstens drei gleiche hintereinander, 30 Heimspiele
    fk = dates.index(freiluft)
    from functools import lru_cache
    allowed = []
    for k, dd in enumerate(dates):
        if k == fk: allowed.append("H")                       # Freiluftspiel im Stadion, nicht in der Arena
        elif dd.isoformat() in blocked: allowed.append("A")
        else: allowed.append("HA")
    @lru_cache(None)
    def feas(k, h, last, run):                                  # lässt sich die Folge ab k mit noch h Heimspielen vollenden?
        if k == 60: return h == 0
        for c in allowed[k]:
            r = run + 1 if c == last else 1
            if r > 3: continue
            nh = h - (c == "H")
            if nh < 0: continue
            if feas(k + 1, nh, c, r): return True
        return False
    def seq_ok():
        if not feas(0, 30, "", 0): raise SystemExit(f"keine Folge für {y}")
        s = []; h = 30; last = ""; run = 0
        for k in range(60):
            opts = [c for c in allowed[k] if (run + 1 if c == last else 1) <= 3 and h - (c == "H") >= 0
                    and feas(k + 1, h - (c == "H"), c, run + 1 if c == last else 1)]
            c = rng.choice(opts); run = run + 1 if c == last else 1; last = c; h -= (c == "H"); s.append(c)
        return s
    s = seq_ok()
    hrounds = [i for i in range(60) if o_home(rounds[i])]; arounds = [i for i in range(60) if not o_home(rounds[i])]
    hrounds.reverse(); arounds.reverse()                      # Runden in ihrer Reihenfolge lassen, damit die Gegner verteilt bleiben
    best = [hrounds.pop() if c == "H" else arounds.pop() for c in s]
    games = []
    for k, i in enumerate(best):
        for a, b in rounds[i]:
            games.append(dict(spieltag=k + 1, datum=dates[k].isoformat(), heim=MLH[idx[a]], gast=MLH[idx[b]]))
    return games, pausen
SAISONS = {2026: dict(seed=1, freiluft=dt.date(2027, 2, 21), sperr={"2027-02-27", "2027-01-02", "2027-01-03"}),
           2027: dict(seed=1, freiluft=dt.date(2028, 2, 20), sperr={"2028-02-26", "2028-01-01", "2028-01-02"})}   # Arena gesperrt: Ausbildungsbörse, Stadtturnier
def saison(y):   # weitere Jahre: Freiluftspiel am 3. Sonntag im Februar; Arena gesperrt am letzten Samstag im Februar und am ersten Januarwochenende
    if y in SAISONS: return SAISONS[y]
    fl = nth_sun(y + 1, 2, 3); d = dt.date(y + 1, 2, 28) + dt.timedelta(1 if (y + 1) % 4 == 0 else 0)
    while d.weekday() != 5: d -= dt.timedelta(1)
    sa = dt.date(y + 1, 1, 1)
    while sa.weekday() != 5: sa += dt.timedelta(1)
    return dict(seed=y % 50 + 2, freiluft=fl, sperr={d.isoformat(), sa.isoformat(), (sa + dt.timedelta(1)).isoformat()})
if __name__ == "__main__":
    import os
    H = json.load(open("spielplan_handball.json"))
    out = json.load(open("spielplan_eishockey.json")) if os.path.exists("spielplan_eishockey.json") else {}
    for y in ([int(x) for x in sys.argv[1:]] or list(SAISONS)):
        c = saison(y)
        s = f"{y}/{str(y+1)[2:]}"
        blocked = {g["datum"] for g in H[s]["frauen"] if g["heim"] == "Firbrook HK"} | c["sperr"]
        g, p = plan(y, c["seed"], blocked, c["freiluft"])
        out[s] = dict(spiele=g, pausen=p, freiluft=c["freiluft"].isoformat())
    json.dump(out, open("spielplan_eishockey.json", "w"), ensure_ascii=False, indent=1)
