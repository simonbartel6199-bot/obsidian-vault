# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d07.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D07 Bergfried. Grundrisse 1:50 aller neun Ebenen, dazu Ansicht der Stadtseite (Südwest) 1:125.
# Planrahmen: rechts = Nordostseite (zum Hof), oben = Nordwestseite, links = Südwestseite (Stadt, Christophorus), unten = Südostseite (Hocheingang, Gang zu Wohnturm 6).
# Ecken: oben links West, oben rechts Nord, unten rechts Ost, unten links Süd. Nordpfeil 51°.
from lib import *
W,H=106,52
S=Sheet(W,H,'ST-34 Burg · D07 Bergfried · Grundrisse aller Ebenen 1:50, Ansicht Südwest 1:125 (Entwurf)')
def lab(t,sub,x=7): S.txt(x,-1.6,t,12,bold=True); S.txt(x,-2.6,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t,fill=C['stein'],a=0.35):
    S.wall(0,0,14,t); S.wall(0,14-t,14,t); S.wall(0,0,t,14); S.wall(14-t,0,t,14)
    S.rect(t,t,14-2*t,14-2*t,fill,z=2,a=a)
    S.txt(-0.9,7,'Südwest · Stadt',6,C['t2'],rot=90); S.txt(14.9,7,'Nordost · Hof',6,C['t2'],rot=90)
    S.txt(7,14.6,'Nordwest',6,C['t2']); S.txt(7,-0.5,'Südost',6,C['t2'])
def spiral(t,label=True):
    S.spiral(1.9,12.1,1.2,0)
    if t<3.0: S.circ(1.9,12.1,1.35,'none',lw=1.4,z=5.8)
    if label: S.txt(4.6,13.0 if t<3 else 12.2,'Wendeltreppe',5)
def lift(t):
    S.rect(10.4,0.5,1.9,1.6,C['papier'],z=6); S.line([(10.4,0.5),(12.3,2.1)],lw=0.4); S.line([(10.4,2.1),(12.3,0.5)],lw=0.4)
    opening(10.85,2.1,1.0,max(t-2.1,0.15)); S.txt(11.35,2.6+max(t-2.1,0)*0.0,'Aufzug',5)
def mt(x,y,l,horiz,lab_,arrow=True,n=25):
    S.stairs(x,y,0.9,l,n,horiz,arrow);
    if lab_: S.txt(x+(l/2 if horiz else 0.45),y+(0.45 if horiz else l/2),lab_,4.5,rot=0 if horiz else 90)
def flight(t,east,n=25,x0=4.4,x1=10.65,lab_=''):
    y=14-t/2-0.45; S.stairs(x0,y,0.9,x1-x0,n,True,False)
    a,b=(x0+0.2,x1-0.2) if east else (x1-0.2,x0+0.2)
    S.ax.annotate('',xy=(b+S.ox,y+0.45+S.oy),xytext=(a+S.ox,y+0.45+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8,color=C['kontur']),zorder=8)
    S.txt((x0+x1)/2,y-0.45,lab_,4.5)
def landing(t,x): S.rect(x,14-t/2-0.45,0.9,0.9,C['stein'],z=6)
def win(face,pos,w,t):
    if face=='NW': S.window(pos,14-t,w,t)
    if face=='SE': S.window(pos,0,w,t)
    if face=='SW': S.window(0,pos,w,t,False)
    if face=='NE': S.window(14-t,pos,w,t,False)
def beams(t,n=4,c=C['holzd']):
    for k in range(1,n): S.line([(t,t+k*(14-2*t)/n),(14-t,t+k*(14-2*t)/n)],c=c,lw=0.5,ls=':')
def vault(t):
    a,b=t,14-t; S.line([(a,a),(b,b)],lw=0.6,ls='--'); S.line([(a,b),(b,a)],lw=0.6,ls='--')

# ---------- 1 Verlies 0–14 m ----------
S.at(3,30); shell(3.5,C['stein'],0.55)
S.circ(7,7,0.4,C['papier'],lw=0.6,z=6); S.ax.add_patch(Circle((7+3,7+30),3.5,fc='none',ec=C['kontur'],lw=0.6,ls='--',zorder=6))
S.txt(7,8.3,'Verlies 7 × 7 m',8,bold=True); S.txt(7,5.6,'Kuppelgewölbe, darin\ndas Angstloch Ø 0,8 m',6)
lift(3.5); opening(12.3,0.6,1.7,1.4); S.txt(15.6,1.3,'Tür Aufzug',5,C['t2'],ha='left')
# Mauertreppe: Pforte an der Nordostseite, Lauf in der NO-Mauer nach Norden, Lauf in der NW-Mauer nach Westen
opening(12.2,3.4,1.8,1.0); S.door(14,3.4,0.9,90,1); S.txt(15.6,3.9,'Fußpforte',5,C['t2'],ha='left')
S.stairs(11.8,3.5,0.9,8.5,34,False,False); S.stairs(4.0,11.8,0.9,8.7,32,True,False)
S.ax.annotate('',xy=(4.2+3,12.25+30),xytext=(12.5+3,12.25+30),arrowprops=dict(arrowstyle='->',lw=0.8))
S.txt(12.25,8,'Mauertreppe ↑',4.5,rot=90); S.txt(8.3,12.25,'Mauertreppe ↑ 14 m',4.5)
lab('Verlies','0–14 m · Mauer 3,5 m · nur durch das Angstloch')

# ---------- 2 Strafe und Gericht 14–19 m ----------
S.at(21,30); t=3.0; shell(t)
S.circ(7,7,0.4,C['papier'],z=6); S.txt(7,6.2,'Angstloch, Bronzegitter',5)
spiral(t); lift(t)
landing(t,3.3); flight(t,True,lab_='Mauertreppe ↑ 19 m · Podest vom Verlieslauf')
opening(1.8,0,1.6,t); S.door(1.8,t,1.6,0,1); S.txt(2.6,-0.5,'',5)
S.txt(2.6,1.5,'Hoch-\neingang',5,C['papier'])
S.rect(4.4,3.4,4.0,1.6,C['holz'],z=6); S.txt(6.4,4.2,'Richtertisch',6,C['papier'])
S.rect(3.3,6.0,0.8,2.6,C['holzd'],z=6); S.txt(3.7,7.3,'Pranger',5,C['papier'],rot=90)
S.rect(9.7,4.5,1.0,3.8,C['holzd'],z=6); S.txt(10.2,6.4,'Streckleiter',5,C['papier'],rot=90)
S.rect(8.6,9.2,2.2,1.4,C['holz'],z=6); S.txt(9.7,9.9,'Vitrinen',5,C['papier'])
S.rect(5.2,9.4,2.6,1.0,C['holz'],z=6); S.txt(6.5,9.9,'Schandmasken',5,C['papier'])
for f,p in (('SE',8.5),('NE',8.0),('SW',6.4)): win(f,p,0.5,t)
lab('Strafe und Gericht','14–19 m · Mauer 3,0 m · Hocheingang')

# ---------- 3 Wachstube 19–24 m ----------
S.at(39,30); shell(t); spiral(t); lift(t)
landing(t,10.75); flight(t,False,lab_='Mauertreppe ↑ 24 m')
S.rect(3.0,5.0,0.8,3.0,C['stein'],z=6); S.rect(3.0,5.3,0.4,2.4,C['rot'],a=0.6,z=7); S.txt(4.6,6.5,'Kamin',6,ha='left')
S.rect(5.2,5.6,3.6,1.4,C['holz'],z=6); S.txt(7.0,6.3,'Wachtisch',6,C['papier'])
S.rect(4.2,9.6,4.0,1.0,C['holzd'],z=6); S.txt(6.2,10.1,'Pritschen',5,C['papier'])
S.rect(9.4,3.2,1.6,0.6,C['holzd'],z=6); S.txt(8.2,3.6,'Waffenrechen',5)
for f,p in (('NE',6.3),('SE',5.6)): win(f,p,1.4,t)
S.txt(7,8.4,'Wachstube 8 × 8 m',8,bold=True)
lab('Wachstube','19–24 m · Biforien')

# ---------- 4 Fundkammer 24–29 m ----------
S.at(57,30); t=2.5; shell(t); spiral(t); lift(t)
landing(t,3.45); flight(t,True,lab_='Mauertreppe ↑ 29 m')
for x0,y0,w0,h0 in ((3.2,4.0,0.8,6.0),(10.0,5.2,0.8,5.0),(5.2,3.0,4.0,0.8)): S.rect(x0,y0,w0,h0,C['holz'],z=6)
S.rect(5.6,6.0,2.8,1.8,C['holz'],z=6); S.txt(7.0,6.9,'Tischvitrine',5,C['papier'])
S.txt(7,9.4,'Fundkammer 9 × 9 m',8,bold=True); S.txt(7,4.6,'Wandvitrinen',5)
for f,p in (('NE',6.3),('SE',5.6)): win(f,p,1.4,t)
lab('Fundkammer','24–29 m · Mauer 2,5 m')

# ---------- 5 Prunkstube 29–34 m ----------
S.at(75,30); shell(t,C['holz'],0.2); spiral(t); lift(t)
landing(t,10.75); flight(t,False,lab_='Mauertreppe ↑ 34 m')
S.rect(7.0,2.5,3.2,1.0,C['stein'],z=6); S.rect(7.3,2.5,2.6,0.5,C['rot'],a=0.6,z=7); S.txt(8.6,3.9,'Prunkkamin',6)
S.rect(5.6,5.6,3.6,2.0,C['holz'],z=6); S.txt(7.4,6.6,'Tafel',6,C['papier'])
for f,p in (('SW',6.4),('NE',6.4),('SE',3.4)): win(f,p,2.2,t)
for x0,y0,w0,h0 in ((2.5,6.4,0.5,2.2),(11.0,6.4,0.5,2.2),(3.4,2.5,2.2,0.5)): S.rect(x0,y0,w0,h0,C['stein'],z=6.5)
S.txt(7,9.6,'Prunkstube 9 × 9 m',8,bold=True); S.txt(7,8.8,'Flachschnitzdecke',5)
lab('Prunkstube','29–34 m · Triforien mit Sitznischen')

# ---------- 6 Turmkapelle 34–39 m ----------
S.at(3,9); shell(t,C['stein'],0.35); spiral(t); lift(t)
landing(t,3.45); flight(t,True,lab_='Mauertreppe ↑ 39 m')
# Kapellenerker an der NO-Seite: Chorbogen 2,4 m, 5/8-Schluss
opening(11.5,5.8,2.5,2.4)
S.poly([(14,5.4),(15.1,5.4),(15.8,6.2),(15.8,7.8),(15.1,8.6),(14,8.6)],C['stein'],z=4)
S.line([(14,5.4),(15.1,5.4),(15.8,6.2),(15.8,7.8),(15.1,8.6),(14,8.6)],lw=1.4,z=6)
S.rect(14.2,6.4,0.9,1.2,C['holz'],z=7); S.txt(17.2,7.0,'Kapellen-\nerker,\nAltar',5,ha='left')
vault(t)
for k in range(3): S.rect(4.0+k*2.1,4.2,1.6,0.5,C['holz'],z=6)
for k in range(3): S.rect(4.0+k*2.1,5.6,1.6,0.5,C['holz'],z=6)
S.txt(7,9.4,'Turmkapelle 9 × 9 m',8,bold=True); S.txt(7,3.4,'Bänke',5)
for f,p in (('SE',5.6),('SW',6.3)): win(f,p,1.0,t)
lab('Turmkapelle','34–39 m · Kreuzrippengewölbe')

# ---------- 7 Trauzimmer 39–46 m ----------
S.at(21,9); t=2.0; shell(t,C['stein'],0.35); spiral(t);
S.rect(10.4,0.5,1.9,2.1,C['papier'],z=6); S.rect(10.2,2.0,2.3,0.7,C['holz'],z=6.2); S.txt(11.35,1.3,'Aufzug',5)
landing(t,11.65); flight(t,False,n=35,x0=3.9,x1=11.6,lab_='Mauertreppe ↑ 46 m')
S.line([(2,2),(12,12)],lw=0.6,ls='--'); S.line([(2,12),(12,2)],lw=0.6,ls='--')
S.line([(7,2),(7,12)],lw=0.4,ls=':'); S.line([(2,7),(12,7)],lw=0.4,ls=':')
S.circ(7,7,0.45,C['rot'],z=6)
S.rect(8.9,5.8,1.4,2.4,C['holz'],z=6); S.txt(9.6,7.0,'Trau-\ntisch',5,C['papier'])
for r in range(5):
    for side in (0,1):
        S.rect(2.9+r*1.1,3.2+side*5.4,0.8,2.4,C['holzd'],a=0.55,z=6)
S.txt(4.9,7.0,'Stühle ca. 40',6,bold=True)
for f,p in (('NE',6.2),('SE',6.2),('SW',6.2)): win(f,p,1.6,t)
S.rect(10.3,12.0,1.2,2.0,C['papier'],ec=C['kontur'],lw=0.5,z=6.8); S.txt(10.9,14.6,'hoch über dem Antritt',4.5)
lab('Trauzimmer','39–46 m · Mauer 2,0 m · Aufzug bis hier')

# ---------- 8 Wehrplatte 46–48 m ----------
S.at(42,9)
S.rect(0,0,14,14,C['wand'],z=3); S.rect(0.6,0.6,12.8,12.8,C['stein'],z=4,a=1)
S.rect(2.3,2.3,9.4,9.4,C['holzd'],a=0.35,z=5); S.txt(7,7,'Fuß des Helms\n9,4 × 9,4 m',7,bold=True)
for cx_,cy_ in ((0,0),(14,0),(0,14),(14,14)): S.circ(cx_,cy_,2.2,C['stein'],lw=1.2,z=6); S.circ(cx_,cy_,1.6,C['papier'],z=6.5)
for k in range(9):
    for f in range(4):
        u=3.0+k*0.95
        p={0:(u,0),1:(u,13.6),2:(0,u),3:(13.6,u)}[f]
        S.rect(p[0],p[1],0.45 if f<2 else 0.4,0.4 if f<2 else 0.45,C['papier'],ec='none',z=6)
S.txt(0,14,'W',7,bold=True); S.txt(14,14,'N',7,bold=True); S.txt(14,0,'O',7,bold=True); S.txt(0,0,'S',7,bold=True)
S.txt(7,1.45,'Umgang 1,7 m · Zinnen · Wasserspeier an den Ecken',5)
S.txt(1.6,12.5,'Wendel-\ntreppe',4.5,ha='left'); S.txt(10.5,12.9,'Mauertreppe',4.5)
lab('Wehrplatte','46–48 m · vier Ecktürmchen Ø 4,4 m')

# ---------- 9 Helm 48–60 m ----------
S.at(65,9)
S.rect(0,0,14,14,C['wand'],z=2,a=0.6)
S.poly([(2.3,2.3),(11.7,2.3),(11.7,11.7),(2.3,11.7)],C['holzd'],a=0.45,z=3)
S.line([(2.3,2.3),(11.7,11.7)],lw=0.8); S.line([(2.3,11.7),(11.7,2.3)],lw=0.8)
for p,q in (((7,2.3),(7,4.0)),((7,11.7),(7,10.0)),((2.3,7),(4.0,7)),((11.7,7),(10.0,7))):
    S.poly([(p[0]-0.6 if p[0]==7 else p[0],p[1]-0.6 if p[1]==7 else p[1]),(p[0]+0.6 if p[0]==7 else p[0],p[1]+0.6 if p[1]==7 else p[1]),q],C['papier'],z=4)
for cx_,cy_ in ((0,0),(14,0),(0,14),(14,14)):
    S.circ(cx_,cy_,2.2,C['holzd'],z=5); S.line([(cx_-2.2,cy_),(cx_+2.2,cy_)],c=C['papier'],lw=0.4); S.line([(cx_,cy_-2.2),(cx_,cy_+2.2)],c=C['papier'],lw=0.4)
S.circ(7,7,0.35,C['rot'],z=6)
S.txt(7,8.4,'Pyramidenhelm',7,bold=True); S.txt(7,5.6,'Spitze ca. 60 m',6)
S.txt(7,1.1,'Spitzgauben in jeder Seite',5)
lab('Dach','Helm 48–60 m · Ecktürmchen bis ca. 59 m')

# ---------- Ansicht Südwest 1:125 ----------
f=0.4; X0,Y0=93.5,8.0
def E(u,z): return (X0+u*f, Y0+z*f)
def er(u,z,w,h,fc,ec=None,lw=0.6,zo=3,a=1): S.ax.add_patch(Rectangle(E(u,z),w*f,h*f,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=zo,alpha=a))
def ep(pts,fc,ec=None,lw=0.6,zo=3,a=1): S.ax.add_patch(Polygon([E(*p) for p in pts],closed=True,fc=fc,ec=ec or C['kontur'],lw=lw,zorder=zo,alpha=a))
S.at(0,0)
er(0,0,14,14,'#b9ad8f');
for r in range(14):
    for k in range(4):
        er((k*3.5+(1.75 if r%2 else 0))%14,r,3.5 if (k*3.5+(1.75 if r%2 else 0))%14<=10.5 else 14-(k*3.5+(1.75 if r%2 else 0))%14,1,'#b9ad8f',lw=0.25,zo=3.1)
er(0,14,14,32,'#d9b86a')
for z0 in (19,24,29,34,39): er(0,z0,14,0.25,'#c9a24f',lw=0.3,zo=3.2)
for k in range(10): S.ax.add_patch(Arc(E(0.7+k*1.4,13.6),1.4*f,1.0*f,theta1=0,theta2=180,lw=0.5,zorder=3.3))
er(3.0,17,8,12,'#e8dcc0',zo=3.3); ep([(5.4,18),(8.6,18),(8.2,26),(7.6,28),(6.4,28),(5.8,26)],'#7a4a2a',zo=3.4,a=0.7)
S.circ(*E(7,27.2),0.3,'#c9a227',z=3.5); S.txt(*E(7,22),'Christophorus',4.5,C['papier'])
for u in (5.9,):
    er(u,30.3,2.2,3.0,C['papier'],zo=3.4)
for u in (6.75,): er(u,14.8,0.5,2.4,C['papier'],zo=3.4)
for u in (3.0,10.2): er(u,35,0.8,2.6,C['papier'],zo=3.4)
for u in (6.2,): er(u,40,1.6,3.6,C['papier'],zo=3.4)
er(0,44.6,14,0.9,'#c9a24f',lw=0.3,zo=3.3); S.txt(*E(7,45.05),'Wappenfries',3.5)
for k in range(8): er(0.4+k*1.75,46,1.0,2.0,'#d9b86a',lw=0.4,zo=3.4)
for u in (0,14):
    er(u-2.2,48,4.4,6,'#d9b86a',zo=3.6); ep([(u-2.4,54),(u+2.4,54),(u,59)],'#4b5560',zo=3.6)
    for k in range(3): er(u-2.2+k*0.3,47.2-k*0.6,4.4-k*0.6,0.6,'#c9a24f',lw=0.3,zo=3.5)
ep([(2.3,48),(11.7,48),(7,60)],'#4b5560',zo=3.5); ep([(6.3,49.5),(7.7,49.5),(7,52.5)],'#d9b86a',zo=3.6)
S.line([E(7,60),E(7,61.5)],lw=0.8);
er(10.5,13.6,6,3,C['holz'],zo=2.9,a=0.8); S.txt(*E(13.5,12.6),'Gang zu WT 6',4)
for zz,tt in ((0,'0'),(14,'14'),(46,'46'),(60,'60 m')): S.txt(X0-0.9,Y0+zz*f,tt,5,ha='right')
S.txt(X0+2.8,Y0-1.6,'Ansicht Südwest',12,bold=True); S.txt(X0+2.8,Y0-2.6,'Stadtseite · 1:125',8,C['t2'])
S.txt(X0+2.8,Y0+64*f,'romanisch bis 14 m, darüber gotisch',5,C['t2'])

S.north(100,44,51); S.scale(3,1.2)
S.txt(52,1.6,'Wände dunkel · Steinflächen hell · Holz braun · Mauertreppe und Wendeltreppe als zweite Rettungswege · Aufzug in der Ostecke von 0 bis 39 m',7,C['t2'])
S.save('Burg_Detail_07_Bergfried','ST-34 Burg D07 Bergfried, Grundrisse 1:50 und Ansicht 1:125, Entwurf, erzeugt von d07.py')
