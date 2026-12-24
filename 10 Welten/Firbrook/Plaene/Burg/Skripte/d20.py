# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d20.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# D20 Überdachte Gänge: fünf Gänge im Grundriss, jeder von Fassade zu Fassade gestreckt gezeichnet,
# dazu der Längsschnitt des Treppengangs von Wohnturm 3 zur Kapelle. Höhen über NN nach Karte (Burghügel) und Bauwerksbuch.
from lib import *
W,H=50,100
S=Sheet(W,H,'ST-34 Burg · D20 Überdachte Gänge · Grundrisse und Längsschnitt (Entwurf)')
X0=7.0
def dline(pts,c=None,lw=0.7): S.line(pts,c=c or C['t3'],lw=lw,ls='--',z=9)
def gang(y0,L,labA,labB,title,sub,steps=(),pillars=(),wall=None,lant=()):
    S.at(X0,y0); S.geschoss(title); S.raum('Gang',0,0.25,L,2.5)
    S.rect(-3.5,-0.5,3.5,4.0,C['stein'],a=0.5,lw=0.4,z=1); S.txt(-1.75,1.5,labA,6,C['t2'],rot=90)
    S.rect(L,-0.5,3.5,4.0,C['stein'],a=0.5,lw=0.4,z=1); S.txt(L+1.75,1.5,labB,6,C['t2'],rot=90)
    S.rect(0,0.25,L,2.5,C['holz'],a=0.35,lw=0,z=2)
    for k in np.arange(0.35,L,0.35): S.line([(k,0.25),(k,2.75)],c=C['holzd'],lw=0.15,z=3)
    S.rect(0,0,L,0.25,C['wand'],lw=0.4,z=5); S.rect(0,2.75,L,0.25,C['wand'],lw=0.4,z=5)
    # Fenstergruppen je 3 m
    for x in np.arange(1.2,L-1.0,3.0):
        S.window(x,-0.02,1.4,0.29); S.window(x,2.73,1.4,0.29)
    S.door(0,0.9,1.1,90,-1); S.door(L,0.9,1.1,90,1)
    for (xa,n,tr,lab) in steps:   # n Stufen = n−1 Auftritte zwischen den Podesten
        S.stairs(xa,0.45,2.1,(n-1)*tr,n-1,horiz=True); S.txt(xa+(n-1)*tr/2,2.55,lab,5)
        S.feld['hind'].pop()   # die Treppe im Gang ist Teil des Weges, kein Hindernis für die Prüfung (Türflügel schwenkt über die tiefer liegende erste Stufe)
    for px in pillars:
        dline([(px-0.75,0.1),(px+0.75,0.1),(px+0.75,2.9),(px-0.75,2.9),(px-0.75,0.1)])
        S.txt(px,-0.9,'Pfeiler',5,C['t3'])
    if wall is not None:
        a,b=wall
        dline([(a,-1.6),(a,4.6)],C['wand'],1.0); dline([(b,-1.6),(b,4.6)],C['wand'],1.0)
        S.txt((a+b)/2,-1.2,'innere Mauer\nWehrgang darunter',5,C['wand'])
    for x in lant: S.circ(x,1.5,0.14,C['rot'],z=8)
    S.txt(L/2,4.9,title,9,bold=True,ha='center'); S.txt(L/2,4.0,sub,6,C['t2'])

# ---------- 1 · Wohnturm 3 → Kapelle (Treppengang) ----------
L1=27.6
gang(90,L1,'Wohnturm 3\n2. OG','Kapelle\nEmpore','Wohnturm 3 → Kapelle · Treppengang · ca. 28 m',
     'von ca. 1.095,9 m auf ca. 1.084,6 m · 60 Stufen von 18,8 cm auf 25 cm',
     steps=((1.0,10,0.25,'10 Stufen ab'),(13.0,24,0.25,'24 Stufen ab'),(19.95,26,0.25,'26 Stufen ab')),   # Läufe 1,0–3,25 · 13,0–18,75 · 19,95–26,2 wie im Längsschnitt
     pillars=(6.0,17.5,23.0),wall=(10.05,12.55),lant=(0.5,5,8,11,15.5,19.3,27.0))
S.mob('Bank in der Fensternische',18.8,2.3,1.1,0.4,C['holzd'],z=6)
# Längsschnitt, Höhen über NN: y = 50 + (NN - 1078)
S.at(X0,62)
def Y(nn): return nn-1078
# Gelände
S.poly([(-3.5,Y(1086)),(10.05,Y(1086)),(10.05,Y(1082.7)),(27.6,Y(1079.6)),(31.1,Y(1079.6)),(31.1,0),(-3.5,0)],C['gruen'],a=0.35,lw=0.4,z=1)
S.txt(3,Y(1086)-1.2,'Kernburg ca. 1.086 m',6,C['t2']); S.txt(20,Y(1080.4)-1.4,'Zwinger ca. 1.081–1.080 m',6,C['t2'])
# Wohnturm 3 und Kapelle als Stümpfe
S.rect(-3.5,Y(1086),3.5,14,C['stein'],a=0.6,lw=0.4,z=2); S.txt(-1.75,Y(1092),'Wohnturm 3',6,C['t2'],rot=90)
S.rect(27.6,Y(1079.6),3.5,13,C['stein'],a=0.6,lw=0.4,z=2); S.txt(29.35,Y(1086),'Kapelle',6,C['t2'],rot=90)
S.rect(27.6,Y(1084.6)-0.3,1.0,0.3,C['holzd'],z=4); S.txt(29.0,Y(1084.6)-0.8,'Empore 5 m',5)
# innere Mauer mit Wehrgang auf der Kernburgseite
S.rect(10.05,Y(1082.7),2.5,9.0,C['wand'],z=3);   # Fuß 1.082,7, Krone 1.091,7 (3.3) S.txt(11.3,Y(1086.5),'innere\nMauer',5,C['papier'])
S.rect(9.75,Y(1090.1)-0.2,1.8,0.2,C['holz'],z=4); S.txt(8.6,Y(1090.1)+0.7,'Wehrgang 1.090,1',5)   # auf dem Absatz, 1,0–2,8 m von der Zwingerseite (D21)   # nach D21 und 3.3 (08.12.2026)
# Gangboden
P=[(0,1095.9),(1.0,1095.9),(3.25,1094.02),(13.0,1094.02),(18.75,1089.51),(19.95,1089.51),(26.2,1084.62),(27.6,1084.62)]
S.line([(x,Y(z)) for x,z in P],c=C['holzd'],lw=1.6,z=6)
S.line([(x,Y(z)+2.2) for x,z in P],c=C['wand'],lw=0.8,z=6)
S.line([(x,Y(z)+4.0) for x,z in P],c=C['t3'],lw=0.6,ls='--',z=6)
# Stufen andeuten
def treppe(xa,za,n,tr=0.25,r=0.188):
    pts=[]; x=xa; z=za
    for k in range(n): pts+= [(x,Y(z)),(x,Y(z-r))]; z-=r; pts.append((x+tr,Y(z))); x+=tr
    S.line(pts,c=C['kontur'],lw=0.4,z=7)
treppe(1.0,1095.9,10,0.225); treppe(13.0,1094.02,24,0.24); treppe(19.95,1089.51,26,0.24)
# Pfeiler und Bögen
for px,top,g in ((6.0,1094.02,1086),(17.5,1090.6,1080.9),(23.0,1087.2,1080.3)):
    S.rect(px-0.75,Y(g),1.5,top-g-0.4,C['wand'],a=0.85,z=3)
S.txt(6.0,Y(1088),'Pfeiler',5,C['papier'],rot=90)
for t,z in ((0,1095.9),(13.0,1094.02),(27.6,1084.62)): S.txt(t,Y(z)+2.9,'%.1f'%z,5,C['t2'])
S.txt(13.8,Y(1097.6)+1.4,'Längsschnitt Wohnturm 3 → Kapelle · Höhen über NN · Traufe 2,2 m, First ca. 4 m über dem Gangboden',8,bold=True)

# ---------- 2 · Wohnturm 6 → Burgvogtei ----------
gang(50,23.2,'Wohnturm 6\n2. OG','Burgvogtei\nDach-\ngeschoss','Wohnturm 6 → Burgvogtei · ca. 23 m',
     'von ca. 1.095 m auf ca. 1.091,6 m · 18 Stufen von 18,9 cm · privat, Tür abgeschlossen',
     steps=((16.0,18,0.27,'18 Stufen ab'),),pillars=(10.5,16.0),wall=(3.45,5.95),lant=(1,8,13,22))
# ---------- 3 · Wohnturm 1 → Jugendherberge ----------
gang(38,17.5,'Wohnturm 1\n3. G.','Jugend-\nherberge\n3. OG','Wohnturm 1 → Jugendherberge · ca. 18 m',
     'von ca. 1.097 m auf ca. 1.095,7 m · 7 Stufen von 18,6 cm',
     steps=((13.5,7,0.27,'7 Stufen ab'),),pillars=(5.0,15.5),wall=(9.55,12.05),lant=(1,4,8,12.8,16.8))
# ---------- 4 · Wohnturm 4 → Festsaal ----------
gang(26,10.1,'Wohnturm 4\n2. OG','Festsaal\nEmpore','Wohnturm 4 → Festsaal · ca. 10 m',
     '1.096 → 1.095 m · 6 Stufen von 16,7 cm · Brautgang',
     steps=((6.5,6,0.29,'6 Stufen ab'),),pillars=(4.5,),lant=(1,3.5,9.3))
# ---------- 5 · Bergfried → Wohnturm 6 ----------
S.at(0,0)
X0=29.0
gang(26,7.0,'Bergfried\nHoch-\neingang','Wohnturm 6\n3. OG','Bergfried → Wohnturm 6 · ca. 7 m',
     'eben auf 14 m · ein Bogen · Weg der Führung',lant=(1.5,5.5))
X0=7.0
S.at(0,0)
S.txt(25,17.0,'Gänge von Fassade zu Fassade gemessen · Breite außen 3 m, innen 2,5 m · Fachwerk 0,25 m · Fenstergruppen alle 3 m · rote Punkte: Laternen',7,C['t3'])
S.txt(25,15.8,'gestrichelt: Pfeiler unter dem Gang und innere Mauer · Pfeile der Treppen zeigen von der Kernburg weg, abwärts',7,C['t3'])
S.scale(2,12.0)
S.save('Burg_Detail_20_Gaenge','ST-34 Burg, D20 Überdachte Gänge, Grundrisse 1:50 und Längsschnitt Wohnturm 3 → Kapelle, 1 m = 30 px (Entwurf). Gänge gestreckt, ohne Himmelsrichtung. Palette Leitfaden Pläne.')
