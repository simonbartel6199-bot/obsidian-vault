# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d16.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D16 Festsaal mit Vorhalle. Grundrisse 1:50: Vorhalle, Saal, Musikantenempore, Dach.
# Planrahmen: oben = Nord (Tal, auf der inneren Mauer), rechts = Ost (Kamin), unten = Süd (Kernburg, Portal), links = West (Empore, Gang von Wohnturm 4). Nordpfeil 95°.
from lib import *
W,H=64,52
S=Sheet(W,H,'ST-34 Burg · D16 Festsaal mit Vorhalle · Grundrisse 1:50, möbliert')
L,B=22,13
def lab(t,sub,x=11): S.geschoss(t); S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def win(face,pos,w,t):
    if face=='N': S.window(pos,B-t,w,t)
    if face=='S': S.window(pos,0,w,t)
    if face=='W': S.window(0,pos,w,t,False)
    if face=='O': S.window(L-t,pos,w,t,False)
def spiral(): S.spiral(19.3,2.7,1.2,0); S.circ(19.3,2.7,1.35,'none',lw=1.3,z=5.8); S.txt(17.0,4.3,'Wendeltreppe',5); S.zugang('Wendeltreppe',17.6,3.6)
def plift(): S.hind('Aufzugsschacht',12.05,1.45,1.9,1.6,C['papier'],z=6.8); S.zugang('Aufzug',13.0,3.6); S.rect(11.95,3.05,2.1,0.15,C['holz'],z=6.9); S.line([(12.05,1.45),(13.95,3.05)],lw=0.4,z=7); S.line([(12.05,3.05),(13.95,1.45)],lw=0.4,z=7); S.txt(13.0,3.6,'Aufzug',4.5)
def lift():   # Speiseaufzug in der Anrichte, im Saal hinter einer Vertäfelung
    S.hind('Speiseaufzug',17.0,9.2,1.1,1.1,C['papier'],z=6.8); S.line([(17.0,9.2),(18.1,10.3)],lw=0.4,z=7); S.line([(17.0,10.3),(18.1,9.2)],lw=0.4,z=7); S.txt(17.55,8.8,'Speiseaufzug',4)
def labels():
    S.txt(L/2,B+0.6,'Nord · Tal, innere Mauer',6,C['t2']); S.txt(L/2,-0.6,'Süd · Kernburg',6,C['t2'])
    S.txt(-0.8,B/2,'West · Wohnturm 4',6,C['t2'],rot=90); S.txt(L+0.8,B/2,'Ost',6,C['t2'],rot=90)

# ---------- 1 Vorhalle ----------
S.at(5,32); t=1.4
S.wall(0,0,L,t); S.wall(0,B-2.5,L,2.5); S.wall(0,0,t,B); S.wall(L-t,0,t,B); S.rect(t,t,L-2*t,B-2.5-t,C['stein'],z=2,a=0.4); labels()
S.raum_poly('Vorhalle',[(1.4,1.4),(20.6,1.4),(20.6,6.4),(12.8,6.4),(12.8,10.5),(1.4,10.5)]); S.raum('Toiletten',12.95,6.55,3.65,3.95); S.raum('Anrichte mit Spülküche',16.75,6.55,3.85,3.95)
S.rect(0,B-2.5,L,2.5,'#7a756a',z=5.1,a=0.6); S.txt(L/2,B-1.25,'innere Ringmauer, 2,5 m',5,C['papier'])
for x0 in (5.4,10.2,15.0): S.circ(x0,6.0,0.35,C['wand'],z=6)
for xa in (1.4,5.4,10.2,15.0):
    xb={1.4:5.4,5.4:10.2,10.2:15.0,15.0:20.6}[xa]
    for ya,yb in ((1.4,6.0),(6.0,10.5)): S.line([(xa,ya),(xb,yb)],lw=0.35,ls='--'); S.line([(xa,yb),(xb,ya)],lw=0.35,ls='--')
S.stairs(1.6,2.18,2.4,8.12,29,False,False); S.ax.annotate('',xy=(2.8+5,10.1+32),xytext=(2.8+5,2.5+32),arrowprops=dict(arrowstyle='->',lw=0.9),zorder=8)
S.txt(4.6,6.0,'Prachttreppe ↑ Saal',5,rot=90)
spiral(); lift(); plift()
opening(10.2,0,1.6,t); S.door(10.2,t,0.8,0,1); S.door(11.8,t,0.8,180,-1); S.txt(11,-1.4,'Portal',6)
S.mob('Garderobe aus Eiche',6.6,1.6,3.0,0.8,C['holzd'],hoch=True,z=6); S.txt(8.1,2.9,'Garderobe',5)
S.wall(12.8,6.4,7.8,0.15); S.wall(16.6,6.55,0.15,3.95); S.wall(12.8,6.55,0.15,3.95)
S.rect(12.95,6.6,3.6,3.85,'#dfe6ea',z=2.5); S.txt(14.75,8.5,'WC Damen,\nHerren,\nbarrierefrei',4.5)
S.rect(16.8,6.6,3.8,3.85,'#dfe6ea',z=2.5); S.txt(18.9,7.6,'Anrichte\n(modern)',5)   # an der Lieferungstür
S.door(14.0,6.4,0.9,0,1); S.door(18.0,6.4,0.9,0,-1)   # WC-Tür schlägt nach innen, sonst an die Säule
opening(L-t,7.4,t,1.2); S.door(L-t,7.4,1.2,90,1); S.txt(L+1.6,8.0,'Lieferung',5,ha='left')
for f,p in (('S',3.0),('S',17.6),('W',5.0)): win(f,p,1.2,t)
S.txt(11,4.4,'Vorhalle 19,2 × 9,1 m · Kreuzrippengewölbe auf drei Säulen',6,bold=True)
lab('Vorhalle','0–5 m')

# ---------- 2 Saal ----------
S.at(37,32); t=1.2
S.wall(0,0,L,t); S.wall(0,B-t,L,t); S.wall(0,0,t,B); S.wall(L-t,0,t,B); S.rect(t,t,L-2*t,B-2*t,C['rot'],z=2,a=0.12); labels(); S.raum('Saal',t,t,L-2*t,B-2*t)
S.rect(1.2,1.2,3.5,10.6,C['holz'],a=0.25,z=2.2); S.txt(2.95,11.2,'unter der Empore',4.5)
S.rect(1.6,2.18,2.4,8.12,C['papier'],z=3,rolle='hind',name='Treppe');   # Auftritt 28 cm (Simon 25.12.2026: das Sinnvollste), davor 0,78 m frei S.txt(2.8,6.0,'Treppenauge',4.5,rot=90)
S.line([(1.6,2.18),(4.0,2.18),(4.0,10.3)],c=C['holzd'],lw=1.4)   # Brüstung; die Prachttreppe kommt im Norden an
S.zugang('Prachttreppe',2.8,10.8)
S.spiral(5.0,1.9,0.6,0); S.txt(5.0,0.9,'Stiege ↑ Empore',4.5); S.zugang('Stiege zur Empore',5.9,2.9)
S.hind('Kamin',L-1.2-1.4,4.0,1.4,5.0,C['stein'],z=6); S.rect(L-1.2-0.7,4.6,0.7,3.8,C['rot'],a=0.6,z=6.5); S.txt(L-3.6,6.5,'Kamin',6,rot=90)
spiral(); lift(); plift()
S.mob('Brauttafel',6.6,9.6,8.0,1.0,z=6); S.txt(10.6,10.1,'Brauttafel',5,C['papier'])
for x0 in (7.0,10.4,13.8,17.2):
    for y0 in (3.0,6.6):
        if not (x0 in (13.8,17.2) and y0==3.0): S.mob_rund('Runder Tisch aus Eiche',x0,y0,0.9,z=6)
for x0 in (7.0,12.1,17.2): S.circ(x0,6.0,0.55,'#c9a227',z=6.6) if False else None
for x0 in (6.2,11.0,15.8): S.circ(x0,6.5,0.35,'#c9a227',z=7)
S.txt(11.0,1.9,'bis ca. 120 Gäste',5)
for p in (5.6,9.6,14.2,18.0): win('N',p,2.2,t); win('S',p,2.2,t)
S.txt(11,8.2,'Saal 19,6 × 10,6 m · offene Holztonne',6,bold=True)
lab('Saal','5–13 m, Tonne bis ca. 17 m · Station 14')

# ---------- 3 Empore ----------
S.at(5,8)
S.wall(0,0,L,t); S.wall(0,B-t,L,t); S.wall(0,0,t,B); S.wall(L-t,0,t,B); S.rect(t,t,L-2*t,B-2*t,C['papier'],z=2); labels()
S.rect(1.2,1.2,3.5,10.6,C['holz'],a=0.6,z=3); S.raum('Musikantenempore',1.2,1.2,3.5,10.6); S.line([(4.7,1.2),(4.7,11.8)],c=C['holzd'],lw=1.6)
for y0 in (5.0,6.8,8.6): S.mob_rund('Hocker der Musikanten',3.2,y0,0.4,C['holzd'],z=6)
S.txt(3.0,10.4,'Musikanten-\nempore',5,bold=True)
opening(0,2.6,t,1.4); S.door(t,2.6,1.4,90,-1)
S.poly([(0,2.6),(0,4.0),(-3.4,1.4),(-3.4,0.0)],C['holz'],a=0.5,z=1.5); S.txt(-2.6,-1.0,'Gang von Wohnturm 4, ca. 9 m',5)
S.spiral(5.0,1.9,0.6,0); S.txt(6.4,1.4,'Stiege ↓ Saal',4.5,ha='left'); S.zugang('Stiege zum Saal',3.9,2.0)
S.txt(13,6.5,'Luftraum des Saals',7,C['t2']); spiral()
S.rect(L-1.2-1.4,4.0,1.4,5.0,C['stein'],z=6); S.txt(L-3.6,6.5,'Kaminhaube',5,rot=90)
lab('Musikantenempore','ca. 9 m · Ankunft des Gangs')

# ---------- 4 Dach ----------
S.at(37,8)
S.rect(-0.4,-0.4,L+0.8,B+0.8,C['holzd'],a=0.35,z=2); S.line([(-0.4,B/2),(L+0.4,B/2)],lw=1.0)
for x0 in (-0.4,L-0.6):
    for k in range(6): S.rect(x0,0.4+k*2.2,1.0,1.0,C['stein'],z=4)
S.txt(1.6,-1.2,'Treppengiebel',5); S.txt(L-1.6,-1.2,'Treppengiebel',5)
S.circ(11,B/2,0.9,C['stein'],z=4); S.txt(11,B/2+1.6,'Dachreiter mit Laterne',5)
S.rect(L-2.6,5.4,1.2,1.2,C['stein'],z=4); S.txt(L-3.4,7.4,'Schornstein',5)
S.txt(11,3.2,'Satteldach ~57°, First ca. 23 m',6)
lab('Dach','13–23 m · nicht öffentlich')

S.at(0,0); S.north(60,47,95); S.scale(5,1.2)
S.txt(34,1.4,'Wände dunkel · Stein hell · Holz braun · modern nur Anrichte, WC, Aufzug und Speiseaufzug · Höhen ab Boden der Vorhalle',7,C['t2'])
S.save('Burg_Detail_16_Festsaal','ST-34 Burg D16 Festsaal, Grundrisse 1:50, erzeugt von d16.py')
