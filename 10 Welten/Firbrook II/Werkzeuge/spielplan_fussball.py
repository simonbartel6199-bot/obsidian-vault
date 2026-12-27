#!/usr/bin/env python3
"""Spielplan Fußball (NFL Männer, WFC Frauen) für Firbrook, Saisons 2026/27 und 2027/28.
Deterministisch. Erzeugt den ganzen Ligaplan (doppelte Runde nach Berger, Rückrunde gespiegelt)
und schreibt ihn als JSON; der Band zeigt nur die Spiele von Firbrook Athletic."""
import json, random, datetime as dt, sys
NFL = ["Firbrook Athletic 1900","Kilbrannan Rovers","SV Hohenstein 08","Olympique Val d'Orsenne","Glenrowan Thistle",
       "Bergfelder SC","IF Skarvik","Stonehaven County","Port Lismore United","FC Lindwijk","Halbrook Rangers",
       "Racing Saint-Aldric","Corrbridge City","VfB Altenhafen","AS Belmaris","Tarnmouth Swifts"]
WFC = ["Firbrook Athletic","Kilbrannan Rovers","Corrbridge City","AS Belmaris","Ravnsholm BK","TSV Kaltenbrunn",
       "Dunmorie Albion","Lochgarry Harriers","Ardnish Saints","US Val-Brémont","SC Westerdiek","VV Oosterveld",
       "Ellingford Corinthians","Kilmara Shamrocks","Eintracht Brühlstedt","Sporting Lamarelle"]
def berger(n):
    # Kreismethode mit wechselndem Heimrecht
    t = list(range(n)); rounds = []
    for r in range(n - 1):
        pairs = []
        for i in range(n // 2):
            a, b = t[i], t[n - 1 - i]
            if i == 0: a, b = (a, b) if r % 2 == 0 else (b, a)
            elif (i + r) % 2: a, b = b, a
            pairs.append((a, b))
        rounds.append(pairs)
        t = [t[0]] + [t[-1]] + t[1:-1]
    return rounds
def fridays(a, b):
    d = a + dt.timedelta((4 - a.weekday()) % 7); out = []
    while d <= b: out.append(d); d += dt.timedelta(7)
    return out
def nth_fri(y, m, n):
    f = fridays(dt.date(y, m, 1), dt.date(y, m, 28 + 3)); f = [x for x in f if x.month == m]; return f[n - 1] if n > 0 else f[n]
def slots(y):
    pause = {nth_fri(y, 10, 2), nth_fri(y + 1, 3, -1)}          # Länderspielpausen: 2. Wochenende im Oktober, letztes im März
    a = [f for f in fridays(dt.date(y, 8, 11), dt.date(y, 12, 18)) if f not in pause]
    b = [f for f in fridays(dt.date(y + 1, 1, 12), dt.date(y + 1, 4, 30)) if f not in pause]
    s = (a + b)[:30]
    return s, sorted(pause)
KICK = [("Fr", 0, "20:30"), ("Sa", 1, "15:30"), ("Sa", 1, "18:30"), ("So", 2, "13:30"), ("So", 2, "15:30"), ("So", 2, "17:30")]
def plan(teams, y, seed, home_ok=None, women=False, flip=False):
    rng = random.Random(seed); idx = list(range(16)); rng.shuffle(idx)
    hr = berger(16); rr = [[(b, a) for a, b in r] for r in hr]
    rounds = rr + hr if flip else hr + rr      # flip: Frauen beginnen mit der gespiegelten Runde, damit ihre Heimspiele auf die Auswärtswochenenden der Männer fallen
    s, pause = slots(y); games = []
    for k, (r, fri) in enumerate(zip(rounds, s)):
        for a, b in r:
            h, g = teams[idx[a]], teams[idx[b]]
            if women: tag, off, zeit = ("So", 2, "14:00") if rng.random() < 0.8 else ("Sa", 1, "14:00")
            else: tag, off, zeit = rng.choice(KICK)
            games.append(dict(spieltag=k + 1, datum=(fri + dt.timedelta(off)).isoformat(), tag=tag, zeit=zeit, heim=h, gast=g))
    return games, s, pause
def athletic(games, name):
    return [g for g in games if name in (g["heim"], g["gast"])]
SEEDS = {2026: (68, 55), 2027: (55, 68)}   # feste Saisons; weitere Jahre: python3 spielplan_fussball.py 2028 2029
def seeds(y): return SEEDS.get(y, (y * 7 % 97 + 1, y * 11 % 89 + 1))
if __name__ == "__main__":
    import os
    out = json.load(open("spielplan_fussball.json")) if os.path.exists("spielplan_fussball.json") else {}
    jahre = [int(x) for x in sys.argv[1:]] or list(SEEDS)
    for y in jahre:
        seeds_y = seeds(y)
        m, s, pause = plan(NFL, y, seeds_y[0]); w, _, _ = plan(WFC, y, seeds_y[1], women=True, flip=True)
        out[f"{y}/{str(y+1)[2:]}"] = dict(nfl=m, wfc=w, freitage=[x.isoformat() for x in s], pausen=[x.isoformat() for x in pause])
    json.dump(out, open("spielplan_fussball.json", "w"), ensure_ascii=False, indent=1)
