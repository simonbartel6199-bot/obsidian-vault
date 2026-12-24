# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d13.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D13 Wohnturm 6: Weihnacht auf der Burg, Turmcafé mit Konditorei. Grundrisse 1:50 aller acht Ebenen.
# Planrahmen: oben = Nordnordwest (Bergfried, Kapellenerker, Gang zum Bergfried), rechts = Ostnordost, unten = Südsüdost (Gang zur Burgvogtei), links = Westsüdwest (Stadt).
# Ecken: oben links Westnordwest (Erkertürmchen), oben rechts Nordnordost, unten rechts Ostsüdost, unten links Südsüdwest (Wendeltreppe). Nordpfeil 70°.
from lib import *
W,H=104,60
S=Sheet(W,H,'ST-34 Burg · D13 Wohnturm 6 · Weihnacht auf der Burg, Turmcafé · Grundrisse 1:50, möbliert (Entwurf)')
L,B=13,11
def lab(t,sub,x=6.5): S.geschoss(t); S.txt(x,-2.6,t,12,bold=True); S.txt(x,-3.6,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t,fill=C['holz'],a=0.2,fw=False):
    c=C['holzd'] if fw else C['wand']
    for r in ((0,0,L,t),(0,B-t,L,t),(0,0,t,B),(L-t,0,t,B)): S.rect(*r,c,lw=0.6,z=5)
    S.rect(t,t,L-2*t,B-2*t,fill,z=2,a=a)
    S.txt(-0.8,B/2,'Westsüdwest · Stadt',6,C['t2'],rot=90); S.txt(L+0.7,B/2,'Ostnordost',6,C['t2'],rot=90)
def spiral(): S.spiral(1.6,1.6,1.2,0); S.circ(1.6,1.6,1.35,'none',lw=1.3,z=5.8); S.txt(3.8,2.9,'Wendeltreppe',5); S.zugang('Wendeltreppe',2.7,2.7)
def lift(t): S.hind('Aufzugsschacht',3.1,0.3,1.9,1.6,C['papier'],z=6.8); S.zugang('Aufzug',4.05,2.5); S.rect(3.0,1.9,2.1,0.15,C['holz'],z=6.9); S.line([(3.1,0.3),(5.0,1.9)],lw=0.4,z=7); S.line([(3.1,1.9),(5.0,0.3)],lw=0.4,z=7); S.txt(4.05,2.4,'Aufzug',4.5)
LAEUFE=[(25,5.6),(25,5.6),(28,5.8),(20,4.4),(20,4.4),(17,4.1),(17,4.1)]; _k=[0]
def oak(t,up=True,n=23,l=5.5,lab_=''):
    """Eichentreppe in zwei Spuren (x 10,45 und 9,45), abwechselnd, damit kein Lauf über dem darunter liegt (Simon 24.12.2026)."""
    k=_k[0]; _k[0]+=1; S.versetzt(k,LAEUFE,(10.45,9.45),2.4,lab=False)
    S.txt((10.45,9.45)[k%2]-0.4,2.4+l/2,lab_,4.5,rot=90)
def turret(): S.circ(0.3,10.7,1.8,C['stein'],lw=1.2,z=6.5); S.circ(0.3,10.7,1.3,C['papier'],z=6.6); S.txt(0.3,10.7,'Erker-\ntürmchen',4.5)
def win(face,pos,w,t):
    if face=='N': S.window(pos,B-t,w,t)
    if face=='S': S.window(pos,0,w,t)
    if face=='W': S.window(0,pos,w,t,False)
    if face=='O': S.window(L-t,pos,w,t,False)
def wl(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.4,z=5.5)
def modern(x,y,w,h,t): S.rect(x,y,w,h,'#dfe6ea',z=2.5); S.txt(x+w/2,y+h/2,t,4.5)
def vit(x,y,w,h,name='Vitrine aus Eiche',hoch=True): S.mob(name,x,y,w,h,hoch=hoch,z=6); S.rect(x+0.1,y+0.1,w-0.2,h-0.2,'#e8eef0',z=6.2)
def ofen(t): S.mob('Kachelofen mit Bratapfelröhre',t,4.4,1.8,2.2,C['stein'],hoch=True,z=6); S.rect(t+0.8,4.6,1.0,1.8,'#6f8f5f',z=6.5)

# ---------- 1 Erdgeschoss ----------
S.at(5,35); t=1.5; shell(t,C['stein'],0.4); spiral(); lift(t); S.raum('Halle der Krippen',t,t,L-2*t,B-2*t)
S.txt(L/2,B+0.6,'Nordnordwest · Bergfried',6,C['t2'])
opening(6.0,0,1.6,t); S.door(6.0,t,1.6,0,1); S.rect(5.6,-1.0,2.4,1.0,C['stein'],z=4); S.txt(6.8,-0.5,'Portal, 2 Stufen',4.5); S.rect(8.0,-1.0,5.0,1.0,C['stein'],a=0.6,z=4); S.txt(10.5,-0.5,'Rampe 6 %',4.5)
S.mob('Burgkrippe, Landschaftskrippe 5 × 3,2 m',4.0,4.6,5.0,3.2,z=6); S.rect(4.3,4.9,4.4,2.6,C['gruen'],a=0.6,z=6.2); S.txt(6.5,6.2,'Burgkrippe',6,bold=True)
S.ax.add_patch(Rectangle((4.0+5,4.6+35),5.0,3.2,fc='none',ec=C['kontur'],lw=0.6,ls='--',zorder=6.4))
for x0 in (2.0,7.5): vit(x0,8.6,2.2,0.8,'Vitrine mit kleinen Krippen')
vit(1.6,6.2,0.8,2.2,'Vitrine mit kleinen Krippen')
oak(t,True,25,5.6,'Eichentreppe ↑ 4,5 m')
for f,p in (('W',4.2),('N',5.6),('S',9.2)): win(f,p,1.2,t)
S.txt(6.5,3.6,'Halle der Krippen',6)
lab('Erdgeschoss','0–4,5 m · Station 12 · Burgkrippe')

# ---------- 2 1. OG ----------
S.at(25,35); shell(t,C['stein'],0.3); spiral(); lift(t); oak(t,False,25,5.6,'Eichentreppe ↑ 9 m'); S.raum('Krippen aus mehreren Jahrhunderten',t,t,L-2*t,B-2*t)
S.txt(L/2,B+0.6,'Nordnordwest · Bergfried',6,C['t2'])
for x0,w0 in ((1.7,1.5),(3.4,1.5),(7.4,0.9)): vit(x0,8.4,w0,1.0,'Vitrine mit Krippen')
vit(1.7,2.9,1.0,1.4,'Vitrine mit Krippen'); vit(1.7,6.8,1.0,1.4,'Vitrine mit Krippen'); vit(4.2,4.6,4.2,1.6,'Tischvitrine mit Krippen',False)
S.txt(6.3,7.3,'Krippen aus mehreren Jahrhunderten',5.5,bold=True)
for f,p in (('W',5.0),('N',5.6),('S',7.0)): win(f,p,1.2,t)
lab('1. Obergeschoss','4,5–9 m · Station 12 · Krippen')

# ---------- 3 2. OG ----------
S.at(45,35); t=1.2; shell(t,C['holz'],0.2); spiral(); lift(t); oak(t,True,28,5.8,'Eichentreppe ↑ 14 m'); S.raum('Christbaumschmuck und Hauskapelle',t,t,L-2*t,B-2*t)
S.raum_poly('Hauskapelle im Kapellenerker',[(3.0,B-t),(5.6,B-t),(5.6,B),(5.7,B),(5.7,B+0.6),(5.0,B+1.5),(3.3,B+1.5),(2.6,B+0.6),(2.6,B),(3.0,B)])
opening(3.0,B-t,2.6,t)
S.poly([(2.6,B),(2.6,B+0.6),(3.3,B+1.5),(5.0,B+1.5),(5.7,B+0.6),(5.7,B)],C['stein'],z=4)
S.mob('Altar mit Bild der Geburt Christi',3.6,B+0.75,1.2,0.6,z=6.5); S.mob('Kniebank',3.7,B-0.3,1.0,0.35,C['holzd'],z=6.5); S.txt(4.15,B+2.2,'Kapellenerker',5)
S.mob_rund('Christbaum, geschmückt wie um 1900',7.6,6.0,1.1,C['gruen'],hoch=True,z=6); S.txt(7.6,6.0,'Christ-\nbaum',4.5)
for y0 in (2.8,6.4): vit(1.6,y0,1.0,1.6,'Vitrine mit Christbaumschmuck')
vit(4.4,2.9,2.4,0.9,'Tischvitrine mit Christbaumschmuck',False)
opening(8.4,0,1.0,t); S.door(8.4,t,1.0,0,1)
S.poly([(8.4,0),(9.4,0),(10.6,-3.2),(9.6,-3.2)],C['holz'],a=0.5,z=1.5); S.txt(11.2,-2.2,'Gang zur Burgvogtei',4.5,ha='left')
for f,p in (('W',4.6),('N',8.6),('S',6.2)): win(f,p,1.2,t)
S.txt(4.6,8.8,'Christbaumschmuck und Hauskapelle',5,bold=True)
lab('2. Obergeschoss','9–14 m · Station 12 · Gang zur Burgvogtei')

# ---------- 4 3. OG ----------
S.at(65,35); shell(t,C['holz'],0.25); spiral(); lift(t); oak(t,False,20,4.4,'↑ 17,5 m'); turret(); ofen(t); S.raum('Weihnachtsstube um 1900',t,t,L-2*t,B-2*t)
S.txt(L/2,B+3.4,'Nordnordwest · Bergfried',6,C['t2'])
opening(9.4,B-t,1.4,t); S.door(9.4,B-t,1.4,0,-1)
S.poly([(9.1,B),(11.1,B),(11.1,B+7.3),(9.1,B+7.3)],C['holz'],a=0.5,z=1.5); S.txt(12.0,B+4.0,'Gang zum Bergfried,\nca. 7 m, auf 14 m',4.5,ha='left')
S.mob('Teppich',3.8,4.2,4.2,2.8,'#b07a6a',art='t',a=0.4,z=5.9); S.mob('Tisch mit Gebäck',4.4,4.8,3.0,1.6,z=6); S.txt(5.9,5.6,'Tisch',4.5,C['papier'])
S.mob_rund('Christbaum',7.6,8.6,0.9,C['gruen'],hoch=True,z=6); S.txt(7.6,8.6,'Baum',4.5)
S.mob('Gabentisch mit Spielzeug',6.0,1.4,2.4,0.8,C['holzd'],z=6); S.txt(7.2,2.6,'Gabentisch',4.5)
for f,p in (('W',7.4),('N',4.8),('S',6.4)): win(f,p,1.2,t)
S.txt(6.5,3.8,'Weihnachtsstube um 1900',5.5,bold=True)
lab('3. Obergeschoss','14–17,5 m · Station 12 · Gang zum Bergfried')

# ---------- 5 4. OG ----------
S.at(85,35); shell(t,C['holz'],0.2); spiral(); lift(t); oak(t,True,20,4.4,'↑ 21 m'); turret(); S.raum('Gebäck und Bräuche',t,t,L-2*t,B-2*t)
S.txt(L/2,B+0.6,'',6)
for x0 in (2.0,7.2): S.mob('Vitrine mit Lebkuchen, Adventskalendern und Kränzen',x0,8.6,2.2,0.9,C['holzd'],hoch=True,z=6)
S.mob('Vitrine mit dem alten Stern des Hauses Rainald',1.6,6.6,0.9,2.0,C['holzd'],hoch=True,z=6)
S.txt(5.4,8.0,'Gebäckmodel an den Wänden',4.5)
S.mob('Backtisch für Kinder',3.6,4.6,4.4,1.6,z=6); S.txt(5.8,5.4,'Backtisch für Kinder',4.5,C['papier'])
vit(1.6,2.8,1.0,1.8,'Vitrine mit Schellen und Plakaten')
for f,p in (('W',5.0),('N',5.6),('S',6.4),('O',8.6)): win(f,p,1.2,t)
S.txt(6.5,2.4,'Gebäck und Bräuche',6,bold=True)
lab('4. Obergeschoss','17,5–21 m · Station 12')

# ---------- 6 Fachwerk 21–24 · Küche und Konditorei ----------
S.at(5,10); t=0.25; shell(t,C['holz'],0.15,True); spiral(); lift(t); oak(1.2,False,17,4.1,'↑ 24 m'); turret()
S.raum('Küche, Konditorei und Flur',t,t,L-2*t,6.35); S.raum_poly('Flur',[(5.0,6.6),(L-t,6.6),(L-t,7.85),(7.85,7.85),(7.85,B-t),(5.0,B-t)]); S.raum('Personal und Lager',8.0,8.0,L-t-8.0,B-t-8.0); S.raum('WC',t,6.75,2.25,B-t-6.75); S.raum('WC barrierefrei',2.6,6.75,2.25,B-t-6.75)
modern(4.6,0.4,5.6,3.4,'Küche und Konditorei (modern)')
S.mob('Tortentisch aus Eiche',4.8,4.4,4.0,1.2,z=6); S.txt(6.8,5.0,'Tortentisch',4.5,C['papier'])
wl(0.25,6.6,4.6,0.15); wl(4.85,6.6,0.15,4.15); wl(2.5,6.75,0.1,4.0)
modern(0.4,6.8,2.1,3.9,'WC'); modern(2.6,6.8,2.2,3.9,'WC\nbarrierefrei'); S.door(1.5,6.6,0.8,0,1); S.door(3.2,6.6,0.9,0,1)   # barrierefrei: 0,9 m (Simon 24.12.2026)
wl(7.85,7.85,4.9,0.15); wl(7.85,8.0,0.15,B-t-8.0); S.door(8.5,7.85,0.9,0,1)   # Raum für Personal und Lager (Simon 24.12.2026)
S.mob('Spinde für das Personal',10.0,8.05,2.0,0.55,C['holzd'],hoch=True,z=6); S.mob('Tisch',10.2,9.3,1.2,0.8,z=6); S.mob('Regal für Vorräte',8.05,10.15,0.9,0.55,C['holzd'],z=6)
S.txt(10.4,10.4,'Personal, Lager',4.5)
for f,p in (('S',0.8),('S',10.6),('N',5.6),('N',7.0),('N',9.0),('W',3.4),('O',9.4)): win(f,p,1.1,t)
lab('6. Geschoss','21–24 m · Fachwerk · Küche, Konditorei, WC')

# ---------- 7 Fachwerk 24–27 · Turmcafé ----------
S.at(25,10); shell(t,C['holz'],0.15,True); spiral(); lift(t); oak(1.2,True,17,4.1,'Stiege ↑ Dach'); turret(); S.raum('Turmcafé Zum Stern',t,t,L-2*t,B-2*t)
for (x0,y0) in ((2.6,5.6),(5.0,5.6),(7.4,5.6),(2.6,8.4),(5.0,8.4),(7.4,8.4)):
    S.mob_rund('Runder Tisch aus Eiche',x0+0.5,y0,0.55,z=6)
    for dx,dy in ((-0.9,0),(0.9,0),(0,-0.9),(0,0.9)): S.mob_rund('Stuhl',x0+0.5+dx,y0+dy,0.2,C['holzd'],z=6)
S.mob_rund('Tisch für zwei im Erkertürmchen',1.0,10.0,0.35,z=6)
for dx in (-0.55,0.55): S.mob_rund('Stuhl',1.0+dx,10.0,0.2,C['holzd'],z=6)
S.mob('Kuchentheke mit Glasaufsatz',5.4,1.6,3.6,0.9,C['holzd'],z=6); S.txt(7.2,2.0,'Kuchentheke',4.5,C['papier'])
S.mob('Fensterbank mit Kissen',0.3,3.4,0.6,4.6,C['holzd'],z=6); S.txt(1.4,5.7,'Fensterbank',4.5,rot=90)
for f,p in (('S',5.0),('S',9.2),('N',2.6),('N',4.0),('N',5.4),('N',6.8),('N',8.2),('N',9.6),('W',3.4),('W',4.8),('W',6.2),('W',7.6),('O',4.6),('O',6.0),('O',7.4)): win(f,p,1.1,t)
S.txt(6.5,3.6,'Turmcafé · ca. 32 Plätze',6,bold=True)
lab('7. Geschoss','24–27 m · Fachwerk · Turmcafé bis unter die Kehlbalken')

# ---------- 8 Dach ----------
S.at(45,10)
S.rect(-0.4,-0.4,L+0.8,B+0.8,C['holzd'],a=0.35,z=2); S.line([(-0.4,B/2),(L+0.4,B/2)],lw=1.0)
for x0 in (3.0,8.6): S.rect(x0,0.6,1.8,1.6,C['papier'],z=4); S.rect(x0,8.8,1.8,1.6,C['papier'],z=4)
S.circ(0.3,10.7,1.8,C['holzd'],z=5); S.line([(-1.5,10.7),(2.1,10.7)],c=C['papier'],lw=0.4); S.line([(0.3,8.9),(0.3,12.5)],c=C['papier'],lw=0.4)
S.txt(6.5,4.4,'Satteldach ~59°, First ca. 37 m · Wetterfahne mit Stern',6)
lab('Dach','27–37 m · nicht öffentlich')

S.at(0,0); S.north(98,54,70); S.scale(5,1.2)
S.txt(52,1.4,'Wände dunkel · Stein hell · Holz braun · modern nur Küche, WC und Aufzug (hellblau) · Höhen ab Erdgeschoss',7,C['t2'])
S.save('Burg_Detail_13_Wohnturm_6','ST-34 Burg D13 Wohnturm 6, Grundrisse 1:50, Entwurf, erzeugt von d13.py')
