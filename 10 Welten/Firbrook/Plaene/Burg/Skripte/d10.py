# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d10.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D10 Wohnturm 3, Wohnung des Kastellans. Grundrisse 1:50 aller zehn Ebenen.
# Planrahmen: oben = Westnordwest (Hof, Treppenturm), rechts = Nordnordost, unten = Ostsüdost (Gang zur Kapelle), links = Südsüdwest (zu Wohnturm 2).
# Ecken: oben links Westsüdwest (Hofecke), oben rechts Nordnordwest, unten rechts Ostnordost (Erkertürmchen), unten links Südsüdost. Nordpfeil 15°.
import math
from lib import *
W,H=100,58
S=Sheet(W,H,'ST-34 Burg · D10 Wohnturm 3 · Wohnung des Kastellans · Grundrisse 1:50, möbliert (Entwurf)')
L=B=12
def lab(t,sub,x=6): S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t,fill=C['holz'],a=0.2,fw=False):
    c=C['holzd'] if fw else C['wand']
    for r in ((0,0,L,t),(0,B-t,L,t),(0,0,t,B),(L-t,0,t,B)): S.rect(*r,c,lw=0.6,z=5)
    S.rect(t,t,L-2*t,B-2*t,fill,z=2,a=a)
    S.txt(L/2,-0.6,'Ostsüdost · Kapelle',6,C['t2'])
    S.txt(-0.8,B/2,'Südsüdwest',6,C['t2'],rot=90); S.txt(L+0.7,B/2,'Nordnordost',6,C['t2'],rot=90)
def tower(t,door=True,top=False):
    cx,cy,R=4.0,B+1.6,2.38
    pts=[(cx+R*math.cos(math.radians(22.5+k*45)),cy+R*math.sin(math.radians(22.5+k*45))) for k in range(8)]
    S.poly(pts,C['wand'],z=5.2); r2=R-0.6
    S.poly([(cx+r2*math.cos(math.radians(22.5+k*45)),cy+r2*math.sin(math.radians(22.5+k*45))) for k in range(8)],C['stein'],z=5.3)
    S.spiral(cx,cy,1.5,0)
    if door: opening(3.2,B-t-0.05,1.6,t+0.6); S.door(3.2,B-t,1.6,0,-1)
    S.txt(cx+3.2,cy+0.9,'Treppenturm',5,ha='left')
def oak(t,up=True,n=24,l=5.6,lab_=''):
    x0=t+0.05; y0=2.0; S.stairs(x0,y0,1.0,l,n,False,False)
    a,b=(y0+0.2,y0+l-0.2) if up else (y0+l-0.2,y0+0.2)
    S.ax.annotate('',xy=(x0+0.5+S.ox,b+S.oy),xytext=(x0+0.5+S.ox,a+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8,color=C['kontur']),zorder=8)
    S.txt(x0+1.4,y0+l/2,lab_,4.5,rot=90)
def chimney(t,ofen=True):
    S.rect(L-t-0.8,7.0,0.8,2.2,C['stein'],z=6)
    if ofen: S.rect(L-t-2.0,7.1,1.2,2.0,'#6f8f5f',z=6.5)
def turret(): S.circ(11.7,0.3,1.8,C['stein'],lw=1.2,z=6.5); S.circ(11.7,0.3,1.3,C['papier'],z=6.6); S.txt(11.7,0.3,'Erker-\ntürmchen',4.5)
def win(face,pos,w,t):
    if face=='W': S.window(pos,B-t,w,t)
    if face=='O': S.window(pos,0,w,t)
    if face=='S': S.window(0,pos,w,t,False)
    if face=='N': S.window(L-t,pos,w,t,False)
def wl(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.4,z=5.5)
def room(x,y,t,s=6,bold=True): S.txt(x,y,t,s,bold=bold)
def modern(x,y,w,h,t): S.rect(x,y,w,h,'#dfe6ea',z=2.5); S.txt(x+w/2,y+h/2,t,5)

# ---------- Keller ----------
S.at(4,32); t=1.4; shell(t,C['stein'],0.55); tower(t,False)
S.line([(1.4,1.4),(10.6,10.6)],lw=0.5,ls='--'); S.line([(1.4,10.6),(10.6,1.4)],lw=0.5,ls='--')
room(6,7.8,'Gewölbekeller 9,2 × 9,2 m'); S.txt(6,7.0,'im Fels, Kreuzgratgewölbe',5,bold=False)
for k in range(4): S.rect(8.6,2.0+k*1.5,1.6,1.1,C['holzd'],z=6)
S.txt(9.4,8.5,'Wein, Most',5); S.rect(2.4,2.0,3.0,1.2,C['holz'],a=0.6,z=6); S.txt(3.9,2.6,'Holz',5)
S.rect(4.6,4.4,2.6,1.6,'#dfe6ea',z=6); S.txt(5.9,5.2,'Hausanschlüsse',4.5)
opening(3.2,B-t,1.6,t)
lab('Keller','−3–0 m · nicht öffentlich')

# ---------- Erdgeschoss ----------
S.at(23.5,32); shell(t,C['stein'],0.35); tower(t); oak(t,True,24,5.6,'Eichentreppe ↑ 1. OG')
S.rect(2.4,B+3.9,3.2,1.6,C['stein'],z=4); S.stairs(2.4,B+3.9,1.6,3.2,5,True,False); S.txt(4.0,B+6.0,'Freitreppe, Tor aus Schmiedeeisen',5)
S.line([(2.2,B+5.6),(5.8,B+5.6)],c=C['kontur'],lw=1.6)
wl(1.4,5.6,9.2,0.15); wl(6.0,1.4,0.15,4.2)
room(6,8.6,'Halle'); S.rect(8.0,9.4,2.2,0.6,C['holzd'],z=6); S.txt(9.1,8.8,'Garderobe, Truhe',5)
room(8.3,3.8,'Kanzlei des Kastellans',5); S.rect(7.4,2.0,2.4,1.2,C['holz'],z=6); S.txt(8.6,2.6,'Schreibtisch',4.5,C['papier'])
S.rect(10.0,1.6,0.5,3.6,C['holzd'],z=6)
modern(3.6,1.5,2.3,2.2,'WC (modern)'); wl(3.45,1.4,0.15,2.3); wl(3.45,3.7,2.55,0.15)
S.door(6.0,4.0,0.9,90,-1); S.door(4.6,5.6,0.9,0,1); S.door(4.0,3.7,0.8,0,1)
chimney(t,False)
for f,p in (('O',7.6),('N',3.0),('S',8.0)): win(f,p,1.2,t)
lab('Erdgeschoss','0–4,5 m · Halle, Kanzlei, WC')

# ---------- 1. OG Küche ----------
S.at(43,32); shell(t,C['stein'],0.25); tower(t); oak(t,False,24,5.6,'Eichentreppe ↑ 2. OG'); chimney(t,False)
S.rect(L-t-2.4,6.6,1.6,2.6,'#3a3a3a',z=6.5); S.txt(L-t-1.6,7.9,'Koch-\nmaschine',4.5,C['papier'])
S.rect(L-t-0.6,2.0,0.6,2.0,C['stein'],z=6); S.txt(L-t-1.3,3.0,'Spülstein',4.5,rot=90)
S.rect(3.0,1.5,3.6,0.7,C['holzd'],z=6); S.txt(4.8,2.6,'Küchenbuffet',5)
S.rect(4.0,5.0,3.2,1.6,C['holz'],z=6); S.txt(5.6,5.8,'Tisch',5,C['papier'])
wl(1.4,8.4,4.6,0.15); wl(6.0,8.4,0.15,2.2); room(3.8,9.6,'Speisekammer',5); S.door(3.0,8.4,0.8,0,1)
room(7.6,4.0,'Wohnküche um 1900')
for f,p in (('O',3.0),('O',7.6),('N',3.0),('S',8.2)): win(f,p,1.2,t)
lab('1. Obergeschoss','4,5–9 m · Küche')

# ---------- 2. OG Wohnstube ----------
S.at(62.5,32); t=1.2; shell(t,C['holz'],0.22); tower(t); oak(t,True,24,5.6,'Eichentreppe ↑ 3. OG'); chimney(t)
room(6.2,4.4,'Wohnstube 9,6 × 9,6 m'); S.txt(6.2,3.7,'Bohlenstube, Kachelofen',5,bold=False)
S.rect(4.4,5.6,3.0,1.6,C['holz'],z=6); S.txt(5.9,6.4,'Tisch',5,C['papier'])
S.rect(2.6,9.6,4.0,0.6,C['holzd'],z=6); S.txt(4.6,9.0,'Wandbank',5)
S.rect(8.2,1.4,2.2,0.7,C['holzd'],z=6); S.txt(9.3,2.6,'Bücherschrank',4.5)
opening(9.4,0,1.6,t); S.door(9.4,t,1.6,0,1)
S.poly([(9.4,0),(11.0,0),(12.2,-2.8),(10.6,-2.8)],C['holz'],a=0.5,z=1.5); S.txt(13.2,-1.4,'Gang zur Kapelle, ca. 40 m',5,ha='left')
for f,p in (('O',3.6),('O',6.6),('W',8.0),('N',3.0),('S',8.2)): win(f,p,1.2,t)
lab('2. Obergeschoss','9–13,5 m · Wohnstube, Gang zur Kapelle')

# ---------- 3. OG Eltern ----------
S.at(82,32); shell(t); tower(t); oak(t,False,22,5.2,'Eichentreppe ↑ 4. OG'); chimney(t); turret()
wl(1.2,6.8,6.0,0.15); wl(7.2,1.2,0.15,5.75)
modern(2.4,1.3,4.7,5.4,'Bad (modern)'); S.door(4.2,6.8,0.8,0,-1)
room(7.6,9.0,'Schlafkammer der Eltern',5); S.rect(7.6,5.0,2.4,3.0,C['holz'],z=6); S.txt(8.8,6.2,'Himmel-\nbett',4.5,C['papier'])
S.rect(3.0,9.4,1.6,0.8,C['holzd'],z=6); S.txt(3.8,8.6,'Truhe',4.5)
for f,p in (('O',8.6),('W',8.2),('N',3.0),('S',3.4)): win(f,p,1.2,t)
lab('3. Obergeschoss','13,5–17,5 m · Eltern, Bad')

# ---------- 4. OG Kinder ----------
S.at(4,8); shell(t); tower(t); oak(t,True,22,5.2,'Eichentreppe ↑ 5. OG'); chimney(t); turret()
wl(6.1,1.2,0.15,9.6); wl(2.4,7.4,3.7,0.15)
room(4.2,9.8,'Spielstube',5); room(9.0,9.8,'Kinderkammer',5); room(9.0,4.4,'Kinderkammer',5)
modern(2.5,1.3,3.5,6.0,'Kinderbad\n(modern)')
S.rect(7.4,6.0,1.8,2.2,C['holz'],z=6); S.rect(8.0,2.0,1.8,2.2,C['holz'],z=6); S.rect(3.0,8.6,1.6,0.7,C['holz'],z=6)
wl(6.25,5.0,4.55,0.15)
S.door(6.1,8.2,0.9,90,-1); S.door(6.1,3.0,0.9,90,1); S.door(4.0,7.4,0.8,0,1)
for f,p in (('O',8.6),('W',8.4),('W',2.6),('N',3.0)): win(f,p,1.2,t)
lab('4. Obergeschoss','17,5–21,5 m · Kinder')

# ---------- 5. OG Studierstube ----------
S.at(23.5,8); shell(t); tower(t); oak(t,False,24,5.6,'Eichentreppe ↑ 6. OG'); chimney(t); turret()
wl(6.1,1.2,0.15,9.6)
room(8.6,9.6,'Studierstube',5); for_x=0
for k in range(3): S.rect(7.0+k*1.3,10.2,1.1,0.5,C['holzd'],z=6)
S.rect(7.6,5.4,2.2,1.2,C['holz'],z=6); S.txt(8.7,6.0,'Lesetisch',4.5,C['papier'])
room(3.8,9.6,'Gästekammer',5); S.rect(2.6,6.0,2.0,2.4,C['holz'],z=6)
S.door(6.1,8.4,0.9,90,1)
for f,p in (('O',3.6),('O',8.6),('W',8.4),('N',3.0),('S',8.2)): win(f,p,1.2,t)
lab('5. Obergeschoss','21,5–26 m · Studierstube, Gäste')

# ---------- 6. Fachwerk ----------
S.at(43,8); t=0.25; shell(t,C['holz'],0.15,True); tower(1.2); oak(1.2,True,17,4.1,'Eichentreppe ↑ 7.'); chimney(t,False); turret()
room(6.8,6.0,'Nähstube und Spielboden',5)
S.rect(7.0,8.6,2.4,1.2,C['holz'],z=6); S.txt(8.2,9.2,'Nähtisch',4.5,C['papier'])
for f,p in (('O',2.6),('O',4.0),('W',7.4),('W',8.8),('N',4.0),('S',8.4)): win(f,p,1.1,t)
lab('6. Geschoss','26–29 m · Fachwerk')

# ---------- 7. Fachwerk ----------
S.at(62.5,8); shell(t,C['holz'],0.15,True); tower(1.2); oak(1.2,False,17,4.1,'Stiege ↑ Dach'); chimney(t,False); turret()
room(6.8,6.0,'Wäsche- und Trockenboden',5)
for k in range(3): S.line([(3.0,7.6+k*0.8),(10.6,7.6+k*0.8)],lw=0.4,ls=':')
for f,p in (('O',2.6),('O',4.0),('W',7.4),('W',8.8)): win(f,p,1.1,t)
lab('7. Geschoss','29–32 m · Fachwerk')

# ---------- Dach ----------
S.at(82,8)
S.rect(-0.4,-0.4,L+0.8,B+0.8,C['holzd'],a=0.35,z=2); S.line([(-0.4,B/2),(L+0.4,B/2)],lw=1.0)
for x0 in (2.2,7.8): S.rect(x0,0.6,1.8,1.6,C['papier'],z=4)
S.rect(8.6,7.6,1.8,1.4,C['papier'],z=4); S.rect(L-1.2,7.0,1.2,2.2,C['stein'],z=4); S.txt(9.6,10.4,'Schornstein',5)
cx,cy,R=4.0,B+1.6,2.38
S.poly([(cx+R*math.cos(math.radians(22.5+k*45)),cy+R*math.sin(math.radians(22.5+k*45))) for k in range(8)],C['holzd'],z=5)
for k in range(8): S.line([(cx,cy),(cx+R*math.cos(math.radians(22.5+k*45)),cy+R*math.sin(math.radians(22.5+k*45)))],c=C['papier'],lw=0.4)
S.circ(11.7,0.3,1.8,C['holzd'],z=5)
S.txt(6,4.4,'Satteldach ~55°, First ca. 41 m',6)
lab('Dach','32–41 m · Treppenturm bis ca. 42 m')

S.at(0,0)
S.north(96,52,15); S.scale(4,1.2)
S.txt(52,1.4,'Wände dunkel · Steinflächen hell · Holz braun · modern nur Bad und WC (hellblau) · Wendeltreppe im Treppenturm und Eichentreppe als getrennte Rettungswege · Höhen ab Erdgeschoss, 0,9 m über dem Hof',7,C['t2'])
S.save('Burg_Detail_10_Wohnturm_3','ST-34 Burg D10 Wohnturm 3, Grundrisse 1:50, Entwurf, erzeugt von d10.py')
