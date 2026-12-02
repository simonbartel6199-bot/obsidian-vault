# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d08.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D08 Wohnturm 1. Grundrisse 1:50 aller acht Ebenen.
# Planrahmen: oben = Westnordwest (Hof, Laubengang), rechts = Nordnordost (Treppengiebel zur Kapelle), unten = Ostsüdost (innere Mauer, Gang zur Jugendherberge), links = Südsüdwest.
# Ecken: oben links West, oben rechts Nord (Erkertürmchen), unten rechts Ost (Wendeltreppe), unten links Süd (Gang). Nordpfeil 33°.
from lib import *
W,H=104,50
S=Sheet(W,H,'ST-34 Burg · D08 Wohnturm 1 · Grundrisse aller Geschosse 1:50, möbliert (Entwurf)')
def lab(t,sub,x=7): S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t,fill=C['stein'],a=0.35,fw=False):
    c=C['holzd'] if fw else C['wand']
    for r in ((0,0,14,t),(0,12-t,14,t),(0,0,t,12)): S.rect(*r,c,lw=0.6,z=5)
    S.rect(14-max(t,1.2),0,max(t,1.2),12,C['wand'],lw=0.6,z=5)   # Treppengiebel bleibt Stein
    S.rect(t,t,14-t-max(t,1.2),12-2*t,fill,z=2,a=a)
    S.txt(7,12.7,'Westnordwest · Hof',6,C['t2']); S.txt(7,-0.6,'Ostsüdost · innere Mauer',6,C['t2'])
    S.txt(-0.8,6,'Südsüdwest',6,C['t2'],rot=90); S.txt(14.6,6,'Nordnordost · Treppengiebel',6,C['t2'],rot=90)
def spiral(): S.spiral(12.4,1.6,1.2,0); S.circ(12.4,1.6,1.35,'none',lw=1.3,z=5.8); S.txt(10.2,3.3,'Wendeltreppe',5)
def win(face,pos,w,t):
    if face=='W': S.window(pos,12-t,w,t)
    if face=='O': S.window(pos,0,w,t)
    if face=='S': S.window(0,pos,w,t,False)
    if face=='N': S.window(14-max(t,1.2),pos,w,max(t,1.2),False)
def oak(t,up_y,east=True,n=24,l=5.8,lab_=''):
    S.stairs(2.2,up_y,1.0,l,n,True,False) if False else None
    x0=14-max(t,1.2)-1.1; y0=2.9; S.stairs(x0,y0,1.0,l,n,False,False)
    a,b=(y0+0.2,y0+l-0.2) if east else (y0+l-0.2,y0+0.2)
    S.ax.annotate('',xy=(x0+0.5+S.ox,b+S.oy),xytext=(x0+0.5+S.ox,a+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8,color=C['kontur']),zorder=8)
    S.txt(x0-0.4,y0+l/2,lab_,4.5,rot=90)
def chimney(t): S.rect(t,4.6,0.9,2.8,C['stein'],z=6); S.rect(t,4.9,0.45,2.2,C['rot'],a=0.6,z=7)
def turret(): S.circ(13.6,11.6,1.8,C['stein'],lw=1.2,z=6.5); S.circ(13.6,11.6,1.3,C['papier'],z=6.6); S.txt(13.6,11.6,'Erker-\ntürmchen',4.5)
def gallery(level):
    S.rect(0,12,14,2.5,C['holz'],a=0.35,z=1.5);
    for k in range(6): S.rect(0.1+k*2.72,14.2,0.3,0.3,C['holzd'],z=6)
    S.txt(5,13.6,'Laubengang '+level,6,bold=True)

# ---------- 1 Erdgeschoss 0–4 m ----------
S.at(4,30); t=1.6; shell(t,C['stein'],0.55)
S.circ(7,6,0.45,C['wand'],z=6); S.line([(1.6,1.6),(12.4,10.4)],lw=0.5,ls='--'); S.line([(1.6,10.4),(12.4,1.6)],lw=0.5,ls='--')
S.txt(5.2,8.6,'Vorratsgewölbe 10,8 × 8,8 m',7,bold=True); S.txt(5.2,7.8,'Kreuzgratgewölbe auf einem Pfeiler',5)
spiral()
for k in range(4): S.rect(1.8,2.0+k*1.6,1.2,1.2,C['holzd'],z=6)
S.txt(3.6,1.1,'Fässer, Truhen, Museumslager',5,ha='left')
opening(3.0,12-t,1.4,t); S.door(3.0,12-t,1.4,0,-1); S.txt(3.7,11.0,'Tür zum Hof',5)
gallery('(Stützen)')
for f,p in (('O',6.4),('S',5.4),('N',8.6)): win(f,p,0.4,t)
lab('Erdgeschoss','0–4 m · Mauer 1,6 m · nicht öffentlich')

# ---------- 2 Rittersaal 4–11 m ----------
S.at(28,30); shell(t,C['stein'],0.3)
for xa in (1.6,5.2,8.8,12.4):
    S.line([(xa,1.6),(xa+3.6 if xa<12 else xa,10.4)],lw=0.4,ls='--') if xa<12 else None
for xa in (1.6,5.2,8.8):
    S.line([(xa,10.4),(xa+3.6,1.6)],lw=0.4,ls='--'); S.line([(xa,1.6),(xa+3.6,10.4)],lw=0.4,ls='--')
S.line([(1.6,6),(12.4,6)],lw=0.4,ls=':')
for xk in (3.4,7.0,10.6): S.circ(xk,6,0.25,C['rot'],z=6)
spiral(); chimney(t); S.txt(3.2,8.2,'Kamin',5,ha='left')
S.rect(3.6,4.6,7.2,1.2,C['holz'],z=6.2); S.txt(7.2,5.2,'Tafel',6,C['papier'])
for x0 in (3.6,5.4,7.2,9.0): S.rect(x0,4.0,1.2,0.4,C['holzd'],z=6.2); S.rect(x0,6.0,1.2,0.4,C['holzd'],z=6.2)
for x0 in (2.4,4.4,6.4,8.4): S.rect(x0,9.6,1.2,0.6,C['t3'],z=6.2)
S.txt(5.4,9.0,'Prunkharnische',5)
S.rect(11.2,6.6,1.0,2.6,C['holz'],z=6); S.txt(10.6,7.9,'Kredenz',5,rot=90)
opening(9.8,12-t,1.6,t); S.door(9.8,12-t,1.6,0,-1); S.txt(10.6,11.0,'Portal',5)
gallery('4 m');
S.rect(14,12,6.4,1.6,C['stein'],z=2); S.stairs(14,12,1.6,6.4,23,True,False)
S.ax.annotate('',xy=(14.3+S.ox,12.8+S.oy),xytext=(20.1+S.ox,12.8+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8),zorder=8)
S.txt(17.2,14.3,'Freitreppe ↑ vom Hof',5)
S.rect(-2.4,10.6,2.3,4.0,C['holz'],a=0.5,z=6); S.stairs(-2.3,10.7,1.0,3.8,20,False,False); S.stairs(-1.2,10.7,1.0,3.8,20,False,False); S.txt(-1.2,15.1,'Stiege ↑ 11 m',4.5)
for f,p in (('O',2.4),('O',6.2),('O',9.0),('W',3.2),('W',6.4),('N',2.6),('N',7.6)): win(f,p,1.6,t)
S.txt(7,2.6,'Rittersaal 10,8 × 8,8 m · Netzgewölbe, 7 m',7,bold=True)
lab('Rittersaal','4–11 m · Station 8 · Netzgewölbe')

# ---------- 3 Harnischkammer 11–15 m ----------
S.at(52,30); t=1.2; shell(t,C['holz'],0.18)
spiral(); chimney(t)
oak(t,0,True,24,5.8,'Eichentreppe ↑ 15 m')
for x0 in (2.4,4.2,6.0,7.8): S.circ(x0,9.6,0.4,C['t3'],z=6)
S.txt(5.1,8.6,'Harnische auf Ständern',5)
S.rect(2.6,4.0,4.2,1.2,C['holz'],z=6); S.txt(4.7,4.6,'Plattnerbank',5,C['papier'])
S.rect(7.4,2.0,2.2,0.5,C['holzd'],z=6); S.txt(8.5,2.9,'Waffenrechen',5)
opening(1.8,0,1.6,t); S.door(1.8,t,1.6,0,1)
S.poly([(1.8,0),(3.4,0),(2.6,-2.6),(1.0,-2.6)],C['holz'],a=0.5,z=1.5); S.txt(4.6,-1.6,'Gang zur Jugendherberge, ca. 33 m',5,ha='left')
opening(9.8,12-t,1.6,t); S.door(9.8,12-t,1.6,0,-1)
gallery('11 m'); S.rect(-2.4,10.6,2.3,4.0,C['holz'],a=0.5,z=6); S.stairs(-2.3,10.7,1.0,3.8,20,False,False); S.stairs(-1.2,10.7,1.0,3.8,20,False,False); S.txt(-1.2,15.1,'Stiege ↓ 4 m',4.5)
for f,p in (('O',6.6),('W',3.6),('W',6.6),('N',6.0)): win(f,p,1.4,t)
S.txt(5.4,6.6,'Harnischkammer 11,6 × 9,6 m',7,bold=True)
lab('3. Geschoss','11–15 m · Mauer 1,2 m · Gang und Laubengang')

# ---------- 4 Herrenkammer 15–19,5 m ----------
S.at(76,30); shell(t,C['holz'],0.25)
spiral(); chimney(t); oak(t,0,False,24,5.8,'Eichentreppe ↑ 19,5 m'); turret()
S.rect(4.6,7.6,2.6,3.0,C['holz'],z=6); S.rect(4.6,10.0,2.6,0.6,C['holzd'],z=6.3); S.txt(5.9,8.8,'Himmel-\nbett',5,C['papier'])
S.rect(2.4,2.0,1.6,1.2,C['holzd'],z=6); S.txt(3.2,3.6,'Truhe',5)
S.rect(2.1,4.4,1.0,2.2,'#6f8f5f',z=6.5); S.txt(3.4,5.5,'Kachelofen',5,ha='left')
S.rect(6.6,2.2,2.4,1.4,C['holz'],z=6); S.txt(7.8,2.9,'Tisch',5,C['papier'])
S.rect(1.2,8.6,0.6,1.0,C['papier'],z=6.6); S.txt(1.8,10.0,'Abort-\nerker',4.5,ha='left'); S.rect(-0.9,8.5,0.9,1.2,C['stein'],z=4)
for f,p in (('O',4.8),('O',8.4),('W',8.2),('N',4.8)): win(f,p,1.4,t)
S.txt(6,6.4,'Herrenkammer 11,6 × 9,6 m',7,bold=True)
lab('4. Geschoss','15–19,5 m · Erkertürmchen ab hier')

# ---------- 5 Schreibstube 19,5–24 m ----------
S.at(4,7); shell(t,C['holz'],0.2)
spiral(); chimney(t); oak(t,0,True,24,5.8,'Eichentreppe ↑ 24 m'); turret()
S.rect(4.0,4.2,3.0,1.4,C['holz'],z=6); S.txt(5.5,4.9,'Schreibtisch',5,C['papier'])
for k in range(3): S.rect(2.4+k*2.4,9.6,2.0,0.6,C['holzd'],z=6)
S.txt(5.0,9.0,'Urkundenschränke',5)
S.rect(7.8,2.0,1.6,1.0,C['holzd'],z=6); S.txt(8.6,3.4,'Truhe',5)
for f,p in (('O',4.8),('O',8.4),('W',8.2),('N',4.8),('S',3.0)): win(f,p,1.4,t)
S.txt(6,6.8,'Schreibstube 11,6 × 9,6 m',7,bold=True)
lab('5. Geschoss','19,5–24 m · Schreibstube und Archiv')

# ---------- 6 Fachwerk 24–27 m ----------
S.at(28,7); t=0.25; shell(t,C['holz'],0.15,fw=True)
for k in range(1,11): S.line([(k*1.3,0),(k*1.3,0.25)],c=C['papier'],lw=0.4,z=6); S.line([(k*1.3,11.75),(k*1.3,12)],c=C['papier'],lw=0.4,z=6)
spiral(); chimney(t); oak(1.2,0,False,17,4.1,'Eichentreppe ↑ 27 m'); turret()
S.wall(0.25,6.0,4.6,0.15); S.wall(4.85,0.25,0.15,11.5); S.wall(5.0,6.0,3.4,0.15); S.wall(8.4,0.25,0.15,11.5)
for x0,y0,tt in ((2.5,3.1,'Gästekammer'),(2.5,9.0,'Gästekammer'),(6.7,3.1,'Flur'),(6.7,9.0,'Gästekammer')): S.txt(x0,y0,tt,5)
for x0,y0 in ((0.8,7.0),(0.8,1.0),(5.4,7.0)): S.rect(x0,y0,2.0,1.5,C['holz'],z=6)
S.door(4.85,4.4,0.9,90,1); S.door(4.85,7.4,0.9,90,-1); S.door(8.4,4.4,0.9,90,1); S.door(6.2,6.0,0.9,0,1)
for f,p in (('O',1.2),('O',2.6),('O',9.6),('W',1.2),('W',2.6),('W',5.6),('W',7.0)): win(f,p,1.1,t)
S.txt(7,-1.4,'Fachwerk, je Seite 0,4 m vorgekragt (hier nicht gezeichnet)',5,C['t2'])
lab('6. Geschoss','24–27 m · Fachwerk · Gästekammern')

# ---------- 7 Fachwerk 27–30 m ----------
S.at(52,7); shell(t,C['holz'],0.15,fw=True)
spiral(); chimney(t); oak(1.2,0,True,17,4.1,'Eichenstiege ↑ Dach'); turret()
S.wall(0.25,6.0,8.15,0.15); S.wall(4.85,0.25,0.15,5.75)
for x0,y0,tt in ((2.5,3.1,'Kammer'),(6.7,3.1,'Kammer'),(4.5,9.0,'Gesindestube')): S.txt(x0,y0,tt,5)
S.rect(0.6,8.0,1.0,2.0,'#6f8f5f',z=6.5); S.txt(2.2,7.2,'Ofen',5)
S.door(2.4,6.0,0.9,0,1); S.door(6.4,6.0,0.9,0,-1)
for f,p in (('O',1.2),('O',2.6),('O',5.6),('O',7.0),('W',1.2),('W',2.6),('W',5.6),('W',7.0)): win(f,p,1.1,t)
lab('7. Geschoss','27–30 m · Fachwerk · Gesinde')

# ---------- 8 Dach ----------
S.at(76,7)
S.rect(-0.4,-0.4,14.4,12.8,C['holzd'],a=0.35,z=2); S.line([(-0.4,6),(14,6)],lw=1.0)
S.rect(13.2,-0.4,1.2,12.8,C['wand'],z=3)
for k in range(7): S.rect(13.2+0.0,0.4+k*1.6,1.2,0.8,C['stein'],z=3.5)
S.txt(12.3,-1.2,'Treppengiebel, sieben Stufen je Seite',5)
for x0 in (3.0,8.0): S.rect(x0,1.2,1.8,1.6,C['papier'],z=4); S.rect(x0,9.2,1.8,1.6,C['papier'],z=4)
S.txt(5.6,2.0,'Schleppgauben',5); S.rect(0.2,5.4,1.0,1.2,C['stein'],z=4); S.txt(1.8,7.0,'Schornstein',5,ha='left')
S.circ(13.6,11.6,1.8,C['holzd'],z=5); S.line([(11.8,11.6),(15.4,11.6)],c=C['papier'],lw=0.4); S.line([(13.6,9.8),(13.6,13.4)],c=C['papier'],lw=0.4)
S.txt(6.6,6.8,'Satteldach ~59°, First ca. 40,5 m',6)
lab('Dach','30–40,5 m · Moselschiefer · nicht öffentlich')

S.at(0,0)
S.north(100,44,33); S.scale(4,1.2)
S.txt(52,1.4,'Wände dunkel · Steinflächen hell · Holz braun · Wendeltreppe und Eichentreppe als getrennte Rettungswege · Laubengänge mit Freitreppe und Stiege',7,C['t2'])
S.save('Burg_Detail_08_Wohnturm_1','ST-34 Burg D08 Wohnturm 1, Grundrisse 1:50, Entwurf, erzeugt von d08.py')
