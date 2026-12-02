# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d18.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D18 Burgvogtei, Wohnhaus der Burgherren. Grundrisse 1:50: Erdgeschoss, Obergeschoss, Dachgeschoss, Dach.
# Planrahmen: oben = Nordnordost (Fachwerkgiebel, Gang von Wohnturm 6), rechts = Ostsüdost (Laube, Kräutergarten), unten = Südsüdwest (Fachwerkgiebel), links = Westnordwest (äußere Mauer). Nordpfeil 110°.
from lib import *
W,H=92,36
S=Sheet(W,H,'ST-34 Burg · D18 Burgvogtei · Wohnhaus der Burgherren · Grundrisse 1:50, möbliert (Entwurf)')
L,B=11,16
def lab(t,sub,x=5.5): S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t=1.0,fill=C['holz'],a=0.15):
    for r in ((0,0,L,t),(0,B-t,L,t),(0,0,t,B),(L-t,0,t,B)): S.rect(*r,C['wand'],lw=0.6,z=5)
    S.rect(t,t,L-2*t,B-2*t,fill,z=2,a=a)
    S.txt(-0.8,B/2,'Westnordwest · äußere Mauer',6,C['t2'],rot=90); S.txt(L/2,-0.6,'Südsüdwest',6,C['t2'])
def win(face,pos,w,t=1.0):
    if face=='N': S.window(pos,B-t,w,t)
    if face=='S': S.window(pos,0,w,t)
    if face=='W': S.window(0,pos,w,t,False)
    if face=='O': S.window(L-t,pos,w,t,False)
def wl(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.4,z=5.5)
def modern(x,y,w,h,t,s=4.5): S.rect(x,y,w,h,'#dfe6ea',z=2.5); S.txt(x+w/2,y+h/2,t,s)
def stair(up=True):
    S.stairs(1.1,6.6,1.2,3.2,12,False,False); S.stairs(2.4,6.6,1.2,3.2,12,False,False)
    S.rect(1.1,9.8,2.5,0.65,C['holz'],z=6)
    S.ax.annotate('',xy=(1.7+S.ox,9.6+S.oy),xytext=(1.7+S.ox,6.8+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8),zorder=8)
def kamin(x,y,w=2.2,h=0.8): S.rect(x,y,w,h,C['stein'],z=6); S.rect(x+0.3,y+0.1 if y>5 else y+0.35,w-0.6,0.4,C['rot'],a=0.6,z=6.5)

# ---------- Erdgeschoss ----------
S.at(6,9); shell(fill=C['stein'],a=0.3)
S.rect(L,3.0,2.6,10.0,C['stein'],a=0.6,z=2);
for y0 in (3.0,6.3,9.6,12.7): S.circ(L+2.3,y0+0.15,0.3,C['wand'],z=6)
S.txt(L+1.3,5.0,'Laube',6,bold=True,rot=90)
S.rect(L+2.6,1.0,4.6,14.0,C['gruen'],a=0.35,z=1); S.line([(L+7.2,1.0),(L+7.2,15.0)],c=C['wand'],lw=1.6)
for k in range(5): S.rect(L+3.2,1.8+k*2.6,3.4,1.6,C['baum'],a=0.35,z=1.5)
S.txt(L+4.9,15.6,'Kräutergarten',6,bold=True)
wl(1.0,6.4,9.0,0.15); wl(1.0,10.6,9.0,0.15)
stair(); S.txt(3.9,8.5,'Treppe ↑',5,ha='left')
opening(L-1.0,7.8,1.0,1.6); S.door(L,7.8,1.6,90,1); S.txt(L+1.3,10.2,'Portal',5,rot=90)
S.txt(6.8,8.8,'Halle mit Ahnengalerie',5.5,bold=True); S.door(6.0,6.4,0.9,180,1); S.door(6.0,10.6,0.9,0,1)
kamin(4.4,1.0); S.rect(3.2,2.8,4.6,1.6,C['holz'],z=6); S.txt(5.5,3.6,'Esstisch',5,C['papier']); S.txt(5.5,5.6,'Esszimmer',6,bold=True)
S.rect(1.2,11.0,3.6,0.7,C['holz'],z=6); S.rect(1.2,11.0,0.7,3.8,C['holz'],z=6); S.rect(6.2,14.3,3.6,0.7,C['holz'],z=6)
S.rect(4.6,12.4,2.4,1.2,C['holz'],z=6); S.txt(6.0,11.6,'Küche',6,bold=True)
modern(8.6,11.0,1.3,1.8,'WC',4); wl(8.45,10.75,0.15,2.1)
for f,p in (('W',2.4),('W',12.6),('S',2.0),('S',7.6),('N',4.8),('O',2.0),('O',11.6)): win(f,p,1.2)
lab('Erdgeschoss','0–4,5 m · Halle, Esszimmer, Küche')

# ---------- Obergeschoss ----------
S.at(28,9); shell(fill=C['holz'],a=0.18)
wl(1.0,7.4,9.0,0.15); wl(1.0,10.6,9.0,0.15); wl(6.2,10.75,0.15,4.25)
stair(); S.txt(6.8,8.9,'Diele',6,bold=True)
kamin(4.4,1.0); S.rect(2.6,3.0,2.8,1.0,C['holzd'],z=6); S.rect(6.4,3.6,1.0,2.4,C['holzd'],z=6); S.rect(3.6,4.4,1.6,1.0,C['holz'],z=6)
S.txt(5.5,6.6,'Salon',6,bold=True)
S.rect(L,3.0,2.6,10.0,C['holz'],a=0.4,z=2); S.txt(L+1.3,8.0,'Altan über der Laube',5,rot=90); opening(L-1.0,4.2,1.0,1.4); S.door(L,4.2,1.4,90,1)
for k in range(3): S.rect(1.2,11.0+k*1.3,0.5,1.1,C['holzd'],z=6)
S.rect(2.6,12.2,2.0,1.2,C['holz'],z=6); S.txt(3.6,14.4,'Bibliothek',5.5,bold=True)
S.rect(7.6,11.2,2.0,2.4,C['holz'],z=6); modern(6.5,13.8,2.0,1.1,'Bad',4); S.txt(8.6,14.4,'Gäste',5,bold=True)
S.door(4.6,10.6,0.9,0,1); S.door(7.4,10.6,0.9,0,1); S.door(6.0,7.4,0.9,180,1)
for f,p in (('W',2.4),('W',12.6),('S',2.0),('S',7.6),('N',2.4),('N',7.4),('O',2.0),('O',11.6)): win(f,p,1.2)
lab('Obergeschoss','4,5–9 m · Salon, Bibliothek, Gäste')

# ---------- Dachgeschoss ----------
S.at(50,9); shell(fill=C['holz'],a=0.18)
S.line([(1.0,1.0),(1.0,15.0)],lw=0.4,ls=':'); S.txt(5.5,0.4,'',4)
wl(1.0,6.4,9.0,0.15); wl(1.0,10.6,9.0,0.15); wl(5.5,10.75,0.15,4.25); wl(6.6,1.0,0.15,5.4)
S.stairs(1.1,6.6,1.2,3.2,12,False,False); S.txt(2.9,8.5,'Treppe',5,rot=90)
S.rect(2.4,2.0,2.6,2.8,C['holz'],z=6); S.txt(3.7,5.6,'Burgherren',5.5,bold=True)
modern(6.8,1.1,3.1,2.6,'Bad',4.5)
S.rect(1.6,11.4,1.6,2.2,C['holz'],z=6); S.rect(7.6,11.4,1.6,2.2,C['holz'],z=6)
S.txt(3.4,14.4,'Zimmer',5); S.txt(8.0,14.4,'Zimmer',5)
modern(7.6,7.0,2.3,2.0,'Bad',4)
opening(1.6,B-1.0,1.2,1.0); S.door(1.6,B-1.0,1.2,0,-1)
S.poly([(1.6,B),(2.8,B),(1.0,B+3.0),(-0.2,B+3.0)],C['holz'],a=0.5,z=1.5); S.txt(-1.4,B+3.6,'Gang von Wohnturm 6',4.5)
S.door(6.0,6.4,0.9,180,1); S.door(3.4,10.6,0.9,0,1); S.door(6.6,10.6,0.9,0,1)
for y0 in (2.4,11.6): S.rect(L-0.2,y0,0.6,1.6,C['papier'],z=6); S.rect(-0.4,y0,0.6,1.6,C['papier'],z=6)
win('N',7.0,1.0); win('S',4.6,1.2)
lab('Dachgeschoss','9–13 m · Wohnung · Gang')

# ---------- Dach ----------
S.at(72,9)
S.rect(-0.4,-0.4,L+0.8,B+0.8,C['holzd'],a=0.35,z=2); S.line([(L/2,-0.4),(L/2,B+0.4)],lw=1.0)
for y0 in (2.4,11.6): S.rect(-0.2,y0,1.6,1.6,C['papier'],z=4); S.rect(9.6,y0,1.6,1.6,C['papier'],z=4)
S.rect(4.9,1.2,1.2,1.0,C['stein'],z=4); S.rect(4.9,12.0,1.2,1.0,C['stein'],z=4); S.txt(5.5,3.0,'Schornsteine',4.5)
S.txt(5.5,8.0,'Satteldach ~55°\nFirst ca. 18 m\nFachwerkgiebel an beiden Enden',5.5)
lab('Dach','13–18 m · Spitzboden')

S.at(0,0); S.north(88,30,110); S.scale(6,1.2)
S.txt(48,1.4,'Wände dunkel · Stein hell · Holz braun · modern nur Bäder und WC (hellblau)',7,C['t2'])
S.save('Burg_Detail_18_Burgvogtei','ST-34 Burg D18 Burgvogtei, Grundrisse 1:50, Entwurf, erzeugt von d18.py')
