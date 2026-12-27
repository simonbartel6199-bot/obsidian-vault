#!/usr/bin/env python3
"""Spielplan Handball (NHL Frauen und Männer) für Firbrook, Saisons 2026/27 und 2027/28. Deterministisch.
Hinrunde September bis Dezember, Rückrunde Februar bis Juni als gespiegelte Hinrunde; Spieltage Freitag bis Montag."""
import sys, json, random, datetime as dt
NHL = ["Firbrook HK","IK Skarvik","Ravnsholm HK","Kilbrannan Handball Club","HSG Hohenstein","TV Bergfeld 1885","Glenrowan Wolves",
       "Val d'Orsenne Handball","HC Westerdiek","Port Lismore Mariners","HV Lindwijk","Tarnmouth Handball","SG Altenhafen",
       "US Saint-Aldric","Halbrook Harriers","Stonehaven HC"]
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
def easter(y):
    a=y%19;b=y//100;c=y%100;d=b//4;e=b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30;i=c//4;k=c%4;l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451
    mo=(h+l-7*m+114)//31; da=((h+l-7*m+114)%31)+1; return dt.date(y,mo,da)
def fridays(a, b):
    d = a + dt.timedelta((4 - a.weekday()) % 7); out = []
    while d <= b: out.append(d); d += dt.timedelta(7)
    return out
def slots(y):
    okt = [f for f in fridays(dt.date(y,10,1), dt.date(y,10,31))][1]          # Länderspielfenster Herbst: 2. Wochenende im Oktober
    hin = [f for f in fridays(dt.date(y,9,1), dt.date(y,12,21)) if f != okt][:15]
    y2 = y + 1; e = easter(y2); pf = e + dt.timedelta(49)
    mar = [f for f in fridays(dt.date(y2,3,1), dt.date(y2,3,31))][-1]          # Länderspielfenster Frühjahr: letztes Wochenende im März
    frei = {mar, e - dt.timedelta(2), pf - dt.timedelta(2)}                     # dazu Ostern und Pfingsten frei
    rueck = [f for f in fridays(dt.date(y2,2,8), dt.date(y2,6,30)) if f not in frei][:15]
    return hin + rueck, dict(herbst=okt.isoformat(), fruehjahr=mar.isoformat(), ostern=(e - dt.timedelta(2)).isoformat(), pfingsten=(pf - dt.timedelta(2)).isoformat())
ZEIT = [("Fr",0,"19:30"),("Sa",1,"17:00"),("Sa",1,"19:30"),("So",2,"15:00"),("So",2,"17:00"),("Mo",3,"19:30")]
def plan(y, seed, flip=False, sperr=()):
    rng = random.Random(seed); idx = list(range(16)); rng.shuffle(idx)
    hr = berger(16); rr = [[(b, a) for a, b in r] for r in hr]
    rounds = (rr + hr) if flip else (hr + rr)
    s, fenster = slots(y); games = []
    for k, (r, fri) in enumerate(zip(rounds, s)):
        for a, b in r:
            h, g = NHL[idx[a]], NHL[idx[b]]
            while True:
                tag, off, zeit = rng.choice(ZEIT); d = fri + dt.timedelta(off)
                if not (h == "Firbrook HK" and d.isoformat() in sperr): break
            games.append(dict(spieltag=k+1, datum=d.isoformat(), tag=tag, zeit=zeit, heim=h, gast=g))
    return games, fenster
SAISONS = {2026: dict(frauen=70, maenner=55, sperr=("2027-02-27",)), 2027: dict(frauen=68, maenner=33, sperr=("2028-02-26",))}   # Sperrtage Arena: Ausbildungsbörse
VERLEGT = {("2027-04-26", "Firbrook HK"): dict(datum="2027-04-25", tag="So", zeit="17:00")}
def last_sat(y, m):
    d = dt.date(y, m + 1, 1) - dt.timedelta(1)
    while d.weekday() != 5: d -= dt.timedelta(1)
    return d
def saison(y):   # weitere Jahre: Sperrtag Arena am letzten Samstag im Februar (Ausbildungsbörse)
    return SAISONS.get(y, dict(frauen=y * 7 % 97 + 3, maenner=y * 11 % 89 + 3, sperr=(last_sat(y + 1, 2).isoformat(),)))
if __name__ == "__main__":
    import os
    out = json.load(open("spielplan_handball.json")) if os.path.exists("spielplan_handball.json") else {}
    for y in ([int(x) for x in sys.argv[1:]] or list(SAISONS)):
        c = saison(y)
        f, fe = plan(y, c["frauen"], sperr=c["sperr"]); m, _ = plan(y, c["maenner"], flip=True)
        ff = easter(y + 1) + dt.timedelta(39); fri = ff + dt.timedelta(1)   # Final Four am Wochenende nach Christi Himmelfahrt (bestätigt 10.12.2026)
        for g in f + m:   # Spieltag dieses Wochenendes an Christi Himmelfahrt
            if fri.isoformat() <= g["datum"] <= (fri + dt.timedelta(3)).isoformat():
                g.update(datum=ff.isoformat(), tag="Do", zeit={"15:00": "15:00", "17:00": "17:00"}.get(g["zeit"], "19:30"))
        for g in f:   # Verlegungen wegen MLH-Playoffs (bestätigt 10.12.2026)
            if (g["datum"], g["heim"]) in VERLEGT:
                g.update(VERLEGT[(g["datum"], g["heim"])])
        out[f"{y}/{str(y+1)[2:]}"] = dict(frauen=f, maenner=m, fenster=fe)
    json.dump(out, open("spielplan_handball.json", "w"), ensure_ascii=False, indent=1)
