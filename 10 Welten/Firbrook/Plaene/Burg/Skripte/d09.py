# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d09.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D09 Wohnturm 2. Grundrisse 1:50 aller zehn Ebenen.
# Planrahmen: oben = Nordwest (Hof, Laubengang, Treppenhaus, Kastenerker), rechts = Nordost (Giebel zur Kapelle), unten = Südost (innere Mauer), links = Südwest (Giebel zu Wohnturm 1).
# Ecken: oben links West, oben rechts Nord, unten rechts Ost (Erkertürmchen), unten links Süd (Wendeltreppe). Nordpfeil 53°.
from lib import *
W,H=100,58
S=Sheet(W,H,'ST-34 Burg · D09 Wohnturm 2 · Grundrisse aller Geschosse 1:50, möbliert (Entwurf)')
L,B=13,11
def lab(t,sub,x=6.5): S.geschoss(t); S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t,fill=C['stein'],a=0.35,fw=False):
    c=C['holzd'] if fw else C['wand']
    for r in ((0,0,L,t),(0,B-t,L,t),(0,0,t,B),(L-t,0,t,B)): S.rect(*r,c,lw=0.6,z=5)
    S.rect(t,t,L-2*t,B-2*t,fill,z=2,a=a)
    S.txt(L/2,-0.6,'Südost · innere Mauer',6,C['t2'])
    S.txt(-0.8,B/2,'Südwest',6,C['t2'],rot=90); S.txt(L+0.7,B/2,'Nordost · Kapelle',6,C['t2'],rot=90)
def spiral(): S.spiral(1.6,1.6,1.2,0); S.circ(1.6,1.6,1.35,'none',lw=1.3,z=5.8); S.txt(3.6,3.2,'Wendeltreppe',5); S.zugang('Wendeltreppe',2.77,2.77)
def raum(name,t,turm=False,erker=False):
    """Raum des Geschosses, auf Wunsch mit dem Erkertürmchen (innen Ø 2,6 m um 12,7/0,3) und dem Kastenerker (4,7–8,3 zum Hof)"""
    x1,y1=L-t,B-t; pts=[(t,t)]
    if turm:
        cx,cy,r=12.7,0.3,1.3; xa=cx-math.sqrt(r*r-(t-cy)**2); yb=cy+math.sqrt(r*r-(x1-cx)**2)
        a0=math.degrees(math.atan2(t-cy,xa-cx)); a1=math.degrees(math.atan2(yb-cy,x1-cx))
        while a1<=a0: a1+=360
        pts+=[(xa,t)]+[(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,40)]+[(x1,yb)]
    else: pts+=[(x1,t)]
    pts+=[(x1,y1)]
    if erker: pts+=[(8.3,y1),(8.3,B+0.85),(4.7,B+0.85),(4.7,y1)]
    pts+=[(t,y1)]
    S.raum_poly(name,pts)
def win(face,pos,w,t):
    if face=='NW': S.window(pos,B-t,w,t)
    if face=='SO': S.window(pos,0,w,t)
    if face=='SW': S.window(0,pos,w,t,False)
    if face=='NO': S.window(L-t,pos,w,t,False)
LAEUFE=[(23,5.5),(23,5.5),(23,5.5),(23,5.5),(23,5.5),(17,4.1),(17,4.1)]; _k=[0]
def oak(t,up=True,n=23,l=5.5,lab_=''):
    """Eichentreppe in zwei Spuren (x 10,75 und 9,75), abwechselnd, damit kein Lauf über dem darunter liegt (Simon 24.12.2026)."""
    k=_k[0]; _k[0]+=1; S.versetzt(k,LAEUFE,(10.75,9.75),2.6,lab=False)
    S.txt((10.75,9.75)[k%2]-0.4,2.6+l/2,lab_,4.5,rot=90)
def chimney(t,ofen=True,name='Schornstein'):   # Schornstein an der Südostwand, davor der Kachelofen
    S.hind(name,5.4,t,2.2,0.8,C['stein'])
    if ofen: S.hind('Kachelofen',5.5,t+0.8,2.0,1.2,'#6f8f5f',z=6.5)
def turret(): S.circ(12.7,0.3,1.8,C['stein'],lw=1.2,z=6.5); S.circ(12.7,0.3,1.3,C['papier'],z=6.6); S.txt(12.7,0.3,'Erker-\ntürmchen',4.5)
def kasten(): opening(4.7,B-1.2,3.6,1.2); S.rect(4.5,B,4.0,1.0,C['holz'],z=6.5); S.rect(4.7,B+0.15,3.6,0.7,C['papier'],z=6.6); S.txt(6.5,B+1.5,'Kastenerker',5)
def gallery(level,stiege=None):
    S.rect(0,B,L,2.5,C['holz'],a=0.35,z=1.5)
    for k in range(6): S.rect(0.1+k*2.52,B+2.2,0.3,0.3,C['holzd'],z=6)
    S.txt(4.0,B+1.4,'Laubengang '+level,6,bold=True)
    if stiege: S.stairs(7.2,B+1.3,1.0,5.5,23,True,False); S.txt(9.9,B+0.85,stiege,4.5)

# ---------- 1 Erdgeschoss 0–4 m ----------
S.at(4,32); t=1.6; shell(t,C['stein'],0.55); raum('Holz- und Vorratsgewölbe',t); S.txt(6.5,B+3.0,'Nordwest · Hof',6,C['t2'])
S.circ(6.5,5.5,0.45,C['wand'],z=6); S.line([(1.6,1.6),(11.4,9.4)],lw=0.5,ls='--'); S.line([(1.6,9.4),(11.4,1.6)],lw=0.5,ls='--')
S.txt(6.0,6.5,'Holz- und Vorratsgewölbe 9,8 × 7,8 m',6,bold=True); spiral()
for k in range(4): S.mob('Fass',9.6,2.2+k*1.4,1.2,1.2,C['holzd'],z=6)
S.mob('Truhe',5.6,8.4,1.2,0.6,C['holzd'],z=6); S.mob('Truhe',7.2,8.4,1.2,0.6,C['holzd'],z=6)
S.mob('Holzlege (Brennholz)',2.6,7.6,2.6,1.4,C['holz'],a=0.6,z=6,hoch=True); S.txt(3.9,8.3,'Holzlege',5)
opening(10.4,B-t,1.4,t); S.door(10.4,B-t,1.4,0,-1); S.txt(11.1,8.9,'Tür',5)
gallery('(Stützen)')
for f,p in (('SO',4.0),('SW',5.0),('NO',5.0)): win(f,p,0.4,t)
lab('Erdgeschoss','0–4 m · nicht öffentlich')

# ---------- 2 Diele 4–8 m ----------
S.at(23.5,32); shell(t,C['stein'],0.3); raum('Diele',t); spiral(); chimney(t,False,'Kamin')
S.rect(5.5,t+0.8,2.0,0.4,C['rot'],a=0.6,z=6.6); S.txt(6.5,3.0,'Kamin',5)
S.mob('Truhenbank',3.6,8.6,2.4,0.6,C['holzd'],z=6); S.mob('Truhenbank',7.6,8.6,3.2,0.6,C['holzd'],z=6); S.txt(6.6,7.9,'Truhenbänke',5)
S.mob('Kleiderhaken mit Mänteln und Laternen',9.6,6.4,1.0,1.4,hoch=True,z=6); S.txt(9.0,5.8,'Kleiderhaken',5)
opening(1.8,B-t,1.6,t); S.door(1.8,B-t,1.6,0,-1); S.txt(2.6,8.9,'Portal',5)
gallery('4 m','Stiege ↑ 8 m')
# überdachte Freitreppe im Treppenhaus aus Fachwerk, vom Hof herab auf den Laubengang
S.rect(0.0,B+2.5,2.6,7.0,C['holzd'],z=2); S.rect(0.25,B+2.5,2.1,6.75,C['papier'],z=2.2)
S.stairs(0.5,B+2.6,1.6,6.4,23,False,False)
S.ax.annotate('',xy=(1.3+S.ox,B+2.8+S.oy),xytext=(1.3+S.ox,B+8.8+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8),zorder=8)
S.txt(4.6,B+6.0,'Treppenhaus aus Fachwerk\nüber der Freitreppe\n↑ vom Hof auf 4 m',5,ha='left')
for f,p in (('SO',2.4),('SO',8.6),('NW',5.0),('NO',3.4),('NO',6.2)): win(f,p,1.4,t)
S.txt(6.5,5.2,'Diele 9,8 × 7,8 m',7,bold=True)
lab('Diele','4–8 m · Eingang vom Laubengang')

# ---------- 3 Kemenate 8–12 m ----------
S.at(43,32); t=1.2; shell(t,C['holz'],0.22); raum('Kemenate',t); spiral(); chimney(t)
oak(t,True,23,5.5,'Eichentreppe ↑ 12 m')
S.mob('Tisch aus Eiche mit Brettspiel',3.6,4.6,3.6,1.4,z=6); S.txt(5.4,5.3,'Tisch',5,C['papier'])
S.mob('Bank',3.6,4.1,3.6,0.4,C['holzd'],z=6); S.mob('Bank',3.6,6.1,3.6,0.4,C['holzd'],z=6); S.mob('Ofenbank',5.5,3.2,2.0,0.4,C['holzd'],z=6)
S.mob('Wandbank an der Vertäfelung',1.25,3.8,0.5,4.0,C['holzd'],z=6); S.txt(2.1,5.8,'Wandbank',4.5,rot=90)
S.mob('Kredenz mit Zinn, Glas und Majolika',8.6,8.4,1.6,0.8,C['holzd'],hoch=True,z=6); S.txt(9.4,7.8,'Kredenz',4.5)
S.txt(6.5,3.0,'Kachelofen',5)
opening(1.8,B-t,1.6,t); S.door(1.8,B-t,1.6,0,-1)
gallery('8 m','Stiege ↓ 4 m')
for f,p in (('SO',2.4),('SO',8.6),('NW',5.0),('NO',8.4),('SW',4.6)): win(f,p,1.4,t)
S.txt(6.5,6.8,'Kemenate 10,6 × 8,6 m',7,bold=True)
lab('Kemenate','8–12 m · Station 9')

# ---------- 4 Frauenzimmer 12–16 m ----------
S.at(62.5,32); shell(t,C['holz'],0.18); raum('Frauenzimmer',t,erker=True); spiral(); chimney(t); oak(t,False,23,5.5,'Eichentreppe ↑ 16 m'); kasten()
S.mob('Webstuhl mit begonnenem Tuch',2.2,5.0,2.0,2.4,hoch=True,z=6); S.txt(3.2,6.2,'Web-\nstuhl',5,C['papier'])
S.mob_rund('Spinnrad',6.2,7.6,0.6,C['holzd'],z=6); S.txt(6.2,6.6,'Spinnrad',5)
S.mob('Stickrahmen',7.6,4.2,1.6,1.2,z=6); S.txt(8.4,3.6,'Stickrahmen',5)
S.mob('Truhe mit Stoffen und Garnen',7.9,1.3,1.4,0.7,C['holzd'],z=6)
S.mob('Bank im Kastenerker (Nähplatz)',4.8,11.2,3.4,0.45,C['holzd'],z=6.7)
for f,p in (('SO',2.4),('SO',8.6),('NO',8.4),('SW',4.6)): win(f,p,1.4,t)
S.txt(6.5,8.6,'Frauenzimmer 10,6 × 8,6 m',6,bold=True); S.txt(6.5,B+3.0,'Nordwest · Hof',6,C['t2'])
lab('Frauenzimmer','12–16 m · Kastenerker 1')

# ---------- 5 Schlafkammer 16–20 m ----------
S.at(82,32); shell(t,C['holz'],0.22); raum('Schlafkammer',t,turm=True,erker=True); spiral(); chimney(t); oak(t,True,23,5.5,'Eichentreppe ↑ 20 m'); kasten(); turret()
S.mob('Himmelbett mit grünen Vorhängen',3.0,5.6,2.6,3.0,hoch=True,bett=2,z=6); S.rect(3.0,8.0,2.6,0.6,C['holzd'],z=6.3); S.txt(4.3,6.8,'Himmel-\nbett',5,C['papier'])
for x0 in (8.4,9.9): S.mob('Truhe mit Eisenbeschlägen',x0,8.6,1.4,0.8,C['holzd'],z=6)
S.txt(9.3,8.0,'Truhen',5); S.mob('Wiege aus Eiche',7.2,4.4,1.2,1.2,z=6); S.txt(7.8,3.9,'Wiege',5)
S.mob('Betstuhl',12.6,0.0,0.6,0.6,C['holzd'],z=6.7); S.mob('Bank im Kastenerker',4.8,11.2,3.4,0.45,C['holzd'],z=6.7)
for f,p in (('SO',2.4),('NO',8.4),('SW',4.6)): win(f,p,1.4,t)
S.txt(6.5,B+3.0,'Nordwest · Hof',6,C['t2'])
lab('Schlafkammer','16–20 m · Kastenerker 2, Erkertürmchen')

# ---------- 6 Kinderkammer 20–24 m ----------
S.at(4,8); shell(t,C['holz'],0.22); raum('Kinderkammer',t,turm=True,erker=True); spiral(); chimney(t); oak(t,False,23,5.5,'Eichentreppe ↑ 24 m'); kasten(); turret()
for x0 in (2.4,4.6): S.mob('Kinderbett',x0,7.4,1.6,2.2,bett=1,z=6); S.mob('Truhe am Fußende',x0+0.2,6.7,1.2,0.5,C['holzd'],z=6)
S.txt(3.9,6.2,'Kinderbetten',5)
S.mob('Spieltisch',7.0,6.0,2.2,1.2,z=6); S.txt(8.1,6.6,'Spieltisch',5,C['papier'])
S.mob_rund('Steckenpferd und Puppen',4.0,4.6,0.4,C['holzd'],z=6); S.txt(4.0,3.8,'Steckenpferd',4.5)
S.mob('Lesebank im Kastenerker',4.8,11.2,3.4,0.45,C['holzd'],z=6.7)
for f,p in (('SO',2.4),('NO',8.4),('SW',4.6)): win(f,p,1.4,t)
S.txt(6.5,B+3.0,'Nordwest · Hof',6,C['t2'])
lab('Kinderkammer','20–24 m · Kastenerker 3')

# ---------- 7 Kleiderkammer 24–28 m ----------
S.at(23.5,8); shell(t,C['holz'],0.18); raum('Kleider- und Wäschekammer',t,turm=True); spiral(); chimney(t,False); oak(t,True,23,5.5,'Eichentreppe ↑ 28 m'); turret()
for k in range(4): S.mob('Kleiderschrank aus Eiche',2.0+k*2.0,8.4,1.7,0.6,C['holzd'],hoch=True,z=6)
S.txt(5.4,7.8,'Kleiderschränke',5)
S.mob('Zuschneidetisch',3.0,4.6,3.0,1.2,z=6); S.txt(4.5,5.2,'Zuschneidetisch',5,C['papier'])
for x0 in (6.4,7.9): S.mob('Truhe mit Leinen',x0,3.8,1.2,0.8,C['holzd'],z=6)
S.mob('Wäschemangel',7.6,5.8,1.8,0.8,z=6); S.txt(8.5,5.45,'Mangel',4.5)
for f,p in (('SO',2.4),('SO',8.6),('NW',2.6),('NW',8.0),('NO',8.4),('SW',4.6)): win(f,p,1.4,t)
S.txt(6.5,6.9,'Kleider- und Wäschekammer',6,bold=True); S.txt(6.5,B+0.7,'Nordwest · Hof',6,C['t2'])
lab('7. Geschoss','24–28 m · Kleider und Wäsche')

# ---------- 8 Fachwerk 28–31 m ----------
S.at(43,8); t=0.25; shell(t,C['holz'],0.15,fw=True); spiral(); chimney(t,False); oak(1.2,False,17,4.1,'Eichentreppe ↑ 31 m'); turret()
S.wall(0.25,5.5,8.3,0.15); S.wall(4.4,5.65,0.15,5.1); S.wall(8.4,5.65,0.15,5.1)   # Kammerwände
S.raum('Mägdekammer 1',0.25,5.65,4.15,5.1); S.raum('Mägdekammer 2',4.55,5.65,3.85,5.1)
S.raum_poly('Flur',[(0.25,0.25),(11.401,0.25)]+[(12.7+1.3*math.cos(math.radians(a)),0.3+1.3*math.sin(math.radians(a))) for a in np.linspace(182.2,447.8,40)]+[(12.75,10.75),(8.55,10.75),(8.55,5.5),(0.25,5.5)])
for x0,y0,tt in ((2.4,8.2,'Mägdekammer'),(6.5,8.2,'Mägdekammer'),(5.0,3.6,'Flur')): S.txt(x0,y0,tt,5)
S.door(2.4,5.5,0.9,0,1); S.door(6.0,5.5,0.9,0,1)
for f,p in (('SO',1.0),('SO',2.4),('NW',1.2),('NW',2.6),('NW',6.4),('NW',7.8),('SW',4.6),('NO',8.4)): win(f,p,1.1,t)
S.txt(6.5,B+0.7,'Nordwest · Hof',6,C['t2'])
lab('8. Geschoss','28–31 m · Fachwerk · Mägde')

# ---------- 9 Fachwerk 31–34 m ----------
S.at(62.5,8); shell(t,C['holz'],0.15,fw=True); raum('Trockenboden und Lager',t,turm=True); spiral(); chimney(t,False); oak(1.2,True,17,4.1,'Stiege ↑ Dach'); turret()
S.txt(6.5,6.2,'Trockenboden und Lager',6,bold=True)
for k in range(3): S.line([(1.0,7.6+k*0.8),(9.6,7.6+k*0.8)],lw=0.4,ls=':')
for f,p in (('SO',1.0),('SO',2.4),('NW',1.2),('NW',2.6),('NW',6.4),('NW',7.8)): win(f,p,1.1,t)
S.txt(6.5,B+0.7,'Nordwest · Hof',6,C['t2'])
lab('9. Geschoss','31–34 m · Fachwerk · nicht öffentlich')

# ---------- 10 Dach ----------
S.at(82,8)
S.rect(-0.4,-0.4,L+0.8,B+0.8,C['holzd'],a=0.35,z=2); S.line([(-0.4,B/2),(L+0.4,B/2)],lw=1.0)
for x0 in (2.6,8.4): S.rect(x0,0.6,1.8,1.6,C['papier'],z=4); S.rect(x0,8.8,1.8,1.6,C['papier'],z=4)
S.rect(5.6,-0.4,1.8,1.4,C['stein'],z=4); S.txt(6.5,1.6,'Schornstein',5)
S.circ(12.7,0.3,1.8,C['holzd'],z=5); S.line([(10.9,0.3),(14.5,0.3)],c=C['papier'],lw=0.4); S.line([(12.7,-1.5),(12.7,2.1)],c=C['papier'],lw=0.4)
S.txt(6.5,6.3,'Satteldach ~60°, First ca. 44 m',6); S.txt(6.5,4.8,'Fachwerkgiebel mit Fächerrosetten',5)
lab('Dach','34–44 m · Moselschiefer · nicht öffentlich')

S.at(0,0)
S.north(96,52,53); S.scale(4,1.2)
S.txt(52,1.4,'Wände dunkel · Steinflächen hell · Holz braun · Wendeltreppe und Eichentreppe als getrennte Rettungswege · Laubengang mit Treppenhaus und Stiege',7,C['t2'])
S.save('Burg_Detail_09_Wohnturm_2','ST-34 Burg D09 Wohnturm 2, Grundrisse 1:50, Entwurf, erzeugt von d09.py')
