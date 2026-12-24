# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d15.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D15 Kapelle mit Chorturm. Grundrisse 1:50: Schiff und Chor, Empore, Turmkammer, Glockenstube, Dach.
# Planrahmen: Norden fast oben (Nordpfeil 95°). Chor im runden Turm im Norden, Portal im Süden, Gang von Wohnturm 3 an der Westseite.
import math
from lib import *
W,H=96,36
S=Sheet(W,H,'ST-34 Burg · D15 Kapelle mit Chorturm · Grundrisse 1:50, möbliert (Entwurf)')
def lab(t,sub,x=5): S.geschoss(t); S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
TX,TY,TR=5.0,15.5,4.0
def ring(r_out,r_in,fill=C['stein']):
    S.circ(TX,TY,r_out,C['wand'],z=5); S.circ(TX,TY,r_in,fill,z=5.2)
def nave(fill=C['stein'],a=0.35):
    S.wall(0,0,10,1); S.wall(0,0,1,15.2); S.wall(9,0,1,15.2); S.rect(1,1,8,14,fill,z=2,a=a)
    for y0 in (0,4.0,8.0,12.0):
        S.rect(-0.9,y0-0.1 if y0 else 0,0.9,1.0,C['stein'],z=4); S.rect(10,y0-0.1 if y0 else 0,0.9,1.0,C['stein'],z=4)
    S.txt(-1.8,7.5,'West · Gang von Wohnturm 3',6,C['t2'],rot=90); S.txt(11.8,7.5,'Ost · Zwinger',6,C['t2'],rot=90)
def win_lr(ys,side,w=1.4):
    for y0 in ys: S.window(0 if side=='W' else 9,y0,w,1.0,False)
def kreis(r,n=48): return [(TX+r*math.cos(2*math.pi*k/n),TY+r*math.sin(2*math.pi*k/n)) for k in range(n)]
def turret(): S.circ(10.0,15.9,1.25,C['wand'],z=5.5); S.spiral(10.0,15.9,0.95,0); S.txt(12.6,16.6,'Treppentürmchen',5,ha='left')

# ---------- 1 Schiff und Chor ----------
S.at(6,9); nave(); ring(TR,3.0); S.raum('Schiff',1,1,8,10.5); S.raum('Chorbogen',3.0,11.5,4.0,1.0); S.raum_poly('Chor',kreis(3.0))
opening(3.0,11.6,4.0,1.0); S.txt(5,12.2,'Chorbogen',5)
S.circ(TX,TY,3.0,C['stein'],z=5.2)
for k in range(5):
    a=math.radians(30+k*30); S.line([(TX,TY),(TX+3*math.cos(a),TY+3*math.sin(a))],lw=0.4,ls='--',z=6)
S.mob('Flügelaltar mit Predella und Gesprenge',3.2,16.4,3.6,1.4,hoch=True,zeichnen=False); S.rect(3.6,16.6,2.8,1.0,C['holz'],z=6.5); S.rect(3.2,16.4,0.4,1.4,C['holzd'],z=6.5); S.rect(6.4,16.4,0.4,1.4,C['holzd'],z=6.5); S.txt(5,18.1,'Flügelaltar',5)
for k,a in enumerate((60,90,120)):
    r=math.radians(a); S.ax.add_patch(Rectangle((TX+3.5*math.cos(r)-0.5+6,TY+3.5*math.sin(r)-0.5+9),1.0,1.0,fc=C['papier'],ec=C['kontur'],lw=0.5,zorder=6))
S.mob('Taufstein aus Sandstein',1.5,10.85,1.0,0.6,C['stein'],z=6); S.txt(2.0,12.0,'Taufstein',4.5)
for r in range(8):
    y0=3.8+r*0.9
    S.mob('Bank aus Eiche',1.6,y0,2.8,0.45,z=6); S.mob('Bank aus Eiche',5.6,y0,2.8,0.45,z=6)
S.txt(5,11.0,'Schiff 8 × 14 m · Netzgewölbe',6,bold=True)
S.line([(1,3.5),(9,3.5)],lw=0.6,ls='--'); S.line([(3.0,3.5),(3.0,7.5)],lw=0.6,ls='--'); S.txt(5,2.9,'unter der Empore',5,C['t2'])
opening(4.0,0,2.0,1.0); S.door(4.0,1.0,1.0,0,1); S.door(6.0,1.0,1.0,180,-1); S.txt(5,-0.6,'Südportal mit Tympanon',6,C['t2'])
opening(9,1.5,1.0,1.0); S.door(9,1.5,1.0,90,-1); S.txt(11.6,2.0,'Pforte',5)   # schlägt nach außen auf, sonst in die Wendelstiege
S.circ(6.9,2.2,0.8,C['holz'],z=6,rolle='hind',name='Wendeltreppe'); S.zugang('Wendelstiege',7.9,3.1); S.txt(6.9,2.2,'Stiege',4)   # Südostecke, so weit von der Pforte, dass man vor ihr stehen kann
win_lr((1.6,5.3,9.3),'W'); win_lr((1.6,5.3,9.3),'O'); turret(); opening(8.0,15.6,1.2,0.6); S.zugang('Treppentürmchen',7.6,15.9)   # Zugang aus dem Chor (Simon 24.12.2026: das Sinnvollste)
for p in ((-2.6,-1.4),(12.6,-1.4)): S.circ(p[0],p[1],1.2,C['baum'],z=3)
S.txt(5,-1.5,'',5); S.txt(13.8,-1.4,'Eibe',5,ha='left')
lab('Erdgeschoss','0–12 m · Schiff, Chor im Turm · Station 13')

# ---------- 2 Empore ----------
S.at(25,9); nave(C['stein'],0.12); ring(TR,3.0,C['papier']); S.raum('Herrschaftsempore',1,1,8,2.5); S.raum('Empore an der Westwand',1,3.5,2.0,4.0)
S.rect(1,1,8,2.5,C['holz'],a=0.55,z=3); S.rect(1,3.5,2.0,4.0,C['holz'],a=0.55,z=3)
S.line([(3.0,3.5),(9,3.5)],c=C['holzd'],lw=1.4); S.line([(3.0,3.5),(3.0,7.5)],c=C['holzd'],lw=1.4)
for k in range(3): S.mob('Vitrine mit dem Kirchenschatz',1.3+k*1.6,1.15,1.45,0.8,hoch=True,z=6); S.rect(1.4+k*1.6,1.25,1.25,0.6,'#e8eef0',z=6.2)
S.txt(4.2,2.7,'Vitrinen: Kirchenschatz',5)
S.mob('Kleine Orgel mit Flügeltüren',1.1,3.8,1.0,1.6,C['holzd'],hoch=True,z=6); S.txt(2.5,4.6,'Orgel',4.5,rot=90)
S.circ(6.9,2.2,0.8,C['holz'],z=6,rolle='hind',name='Wendeltreppe'); S.zugang('Wendelstiege',8.2,2.6)
opening(0,6.0,1.0,1.4); S.door(1.0,6.0,1.4,90,-1)
S.poly([(0,6.0),(0,7.4),(-3.0,8.1),(-3.0,6.7)],C['holz'],a=0.5,z=1.5); S.txt(-2.0,10.0,'Gang von\nWohnturm 3',5)
S.txt(5,9.5,'Luftraum über dem Schiff',6,C['t2']); win_lr((9.3,),'O'); win_lr((9.3,),'W')
turret()
lab('Empore','5 m · Herrschaftsempore, Gang, Kirchenschatz')

# ---------- 3 Turmkammer ----------
S.at(44,9); ring(TR,3.0,C['holz']); turret(); opening(8.0,15.6,1.2,0.6); S.raum_poly('Sakristei',kreis(3.0)); S.zugang('Treppentürmchen',7.6,15.9)
S.mob('Paramentenschrank aus Eiche',3.0,13.4,4.0,0.6,C['holzd'],hoch=True,z=6); S.mob('Truhe',2.3,15.0,0.6,1.2,C['holzd'],z=6); S.txt(5,14.4,'Paramentenschrank',4.5)
S.mob('Ankleidetisch',3.6,16.4,2.8,1.0,z=6); S.txt(5,16.9,'Ankleidetisch',4.5,C['papier'])
S.txt(5,15.5,'Sakristei',6,bold=True)
for a in (90,210,330): r=math.radians(a); S.ax.add_patch(Rectangle((TX+3.5*math.cos(r)-0.4+44,TY+3.5*math.sin(r)-0.4+9),0.8,0.8,fc=C['papier'],ec=C['kontur'],lw=0.5,zorder=6))
S.poly([(1,15.2),(9,15.2),(9,11.0),(1,11.0)],C['holzd'],a=0.25,z=1); S.txt(5,12.0,'Dach des Schiffs',5,C['t2'])
lab('Turmkammer','12–16 m · Sakristei, nicht öffentlich')

# ---------- 4 Glockenstube ----------
S.at(63,9); ring(TR,3.2,C['holz']); turret(); S.raum_poly('Glockenstube',kreis(3.2)); S.zugang('Treppentürmchen',7.8,15.9)
for a in (45,135,225,315): r=math.radians(a); S.ax.add_patch(Rectangle((TX+3.6*math.cos(r)-0.6+63,TY+3.6*math.sin(r)-0.6+9),1.2,1.2,fc=C['papier'],ec=C['kontur'],lw=0.5,zorder=6))
S.mob('Glockenstuhl aus Eiche',3.0,14.4,4.0,2.2,C['holzd'],hoch=True,a=0.7,z=6); S.circ(4.1,15.5,0.4,'#b08a3a',z=6.5); S.circ(6.0,15.5,0.25,'#b08a3a',z=6.5); S.txt(5,13.6,'Glockenstuhl, zwei Glocken',4.5)   # Glocken Ø 0,8 und 0,5 m
lab('Glockenstube','16–22 m · Schallarkaden')

# ---------- 5 Dach ----------
S.at(80,9)
S.rect(-0.4,-0.4,10.8,15.6,C['holzd'],a=0.35,z=2); S.line([(5,-0.4),(5,13)],lw=1.0)
S.circ(TX,TY,TR,C['holzd'],z=3)
for k in range(8): a=math.radians(k*45); S.line([(TX,TY),(TX+TR*math.cos(a),TY+TR*math.sin(a))],c=C['papier'],lw=0.4,z=4)
S.circ(5,7.0,0.5,C['stein'],z=4); S.txt(5,6.0,'Dachreiter',4.5)
S.txt(5,3.0,'Satteldach ~61°\nFirst ca. 21 m',5); S.txt(5,TY,'Kegelhelm\nca. 32 m',4.5,C['papier'])
lab('Dach','Schiff 12–21 m · Turm 22–32 m')

S.at(0,0); S.north(92,30,95); S.scale(6,1.2)
S.txt(48,1.4,'Wände dunkel · Stein hell · Holz braun · Höhen ab Kapellenboden',7,C['t2'])
S.save('Burg_Detail_15_Kapelle','ST-34 Burg D15 Kapelle mit Chorturm, Grundrisse 1:50, Entwurf, erzeugt von d15.py')
