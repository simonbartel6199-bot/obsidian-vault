# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d11.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D11 Wohnturm 4: Burgküche, Backstube, Kochschule, Gästezimmer, Brautsuite. Grundrisse 1:50 aller neun Ebenen.
# Planrahmen: oben = Südsüdost (Hof, Freitreppe), rechts = Westsüdwest (Giebel mit Rauchfang und Schornstein), unten = Nordnordwest (innere Mauer), links = Ostnordost (Giebel, Gang zum Festsaal).
# Ecken: oben links Ostsüdost (Wendeltreppe), oben rechts Südsüdwest (Erkertürmchen), unten rechts Westnordwest, unten links Nordnordost (Gang). Nordpfeil 245°.
from lib import *
W,H=104,56
S=Sheet(W,H,'ST-34 Burg · D11 Wohnturm 4 · Burgküche, Kochschule, Gäste · Grundrisse 1:50, möbliert (Entwurf)')
L,B=14,11
def lab(t,sub,x=7): S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t,fill=C['holz'],a=0.2,fw=False):
    c=C['holzd'] if fw else C['wand']
    for r in ((0,0,L,t),(0,B-t,L,t),(0,0,t,B),(L-t,0,t,B)): S.rect(*r,c,lw=0.6,z=5)
    S.rect(t,t,L-2*t,B-2*t,fill,z=2,a=a)
    S.txt(L/2,-0.6,'Nordnordwest · innere Mauer',6,C['t2'])
    S.txt(-0.8,B/2,'Ostnordost · Festsaal',6,C['t2'],rot=90); S.txt(L+0.7,B/2,'Westsüdwest',6,C['t2'],rot=90)
def spiral(): S.spiral(1.7,B-1.7,1.2,0); S.circ(1.7,B-1.7,1.35,'none',lw=1.3,z=5.8); S.txt(4.0,B-2.9,'Wendeltreppe',5)
def oak(t,up=True,n=23,l=5.5,lab_=''):
    x0=t+0.05; y0=B-t-2.9-l if t>1 else 2.3; y0=max(y0,2.35); S.stairs(x0,y0,1.0,l,n,False,False)
    a,b=(y0+0.2,y0+l-0.2) if up else (y0+l-0.2,y0+0.2)
    S.ax.annotate('',xy=(x0+0.5+S.ox,b+S.oy),xytext=(x0+0.5+S.ox,a+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8,color=C['kontur']),zorder=8)
    S.txt(x0+1.4,y0+l/2,lab_,4.5,rot=90)
def chimney(t): S.rect(L-t-0.9,3.6,0.9,3.8,C['stein'],z=6)
def turret(): S.circ(13.7,10.7,1.8,C['stein'],lw=1.2,z=6.5); S.circ(13.7,10.7,1.3,C['papier'],z=6.6); S.txt(13.7,10.7,'Erker-\ntürmchen',4.5)
def win(face,pos,w,t):
    if face=='H': S.window(pos,B-t,w,t)
    if face=='M': S.window(pos,0,w,t)
    if face=='O': S.window(0,pos,w,t,False)
    if face=='W': S.window(L-t,pos,w,t,False)
def wl(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.4,z=5.5)
def modern(x,y,w,h,t): S.rect(x,y,w,h,'#dfe6ea',z=2.5); S.txt(x+w/2,y+h/2,t,4.5)
def gang(t): opening(0,1.25,t,1.0); S.door(t,1.25,1.0,90,1); S.poly([(0,1.25),(0,2.25),(-2.6,1.4),(-2.6,0.4)],C['holz'],a=0.5,z=1.5); S.txt(-1.6,-0.6,'Gang zum Festsaal, ca. 26 m',5)

# ---------- 1 Erdgeschoss · Burgküche ----------
S.at(5,32); t=1.6; shell(t,C['stein'],0.4); spiral()
S.rect(0.4,B,5.2,1.8,C['stein'],z=4); S.stairs(0.4,B+0.2,1.4,5.2,6,True,False); S.txt(3.0,B+2.4,'Freitreppe 6 Stufen, Podest',5)
opening(1.0,B-t,1.4,t); S.door(1.0,B-t,1.0,0,-1)
opening(3.6,B-t,1.6,t); S.door(3.6,B-t,1.6,0,-1); S.txt(4.4,8.9,'Portal',5)
# Herd und Rauchfang am Westsüdwestgiebel
S.rect(L-t-1.9,2.9,1.9,4.4,C['stein'],z=6); S.rect(L-t-1.6,3.3,1.2,3.6,C['rot'],a=0.6,z=6.5)
S.rect(L-t-2.4,2.6,2.4,5.0,'none',ec=C['kontur'],lw=0.8,z=7); S.txt(L-t-1.0,8.1,'Rauchfang',5)
S.txt(L-t-3.0,5.1,'offener Herd',5,rot=90)
S.circ(6.8,5.5,0.35,C['wand'],z=6); S.line([(1.6,1.6),(12.4,9.4)],lw=0.4,ls='--'); S.line([(1.6,9.4),(12.4,1.6)],lw=0.4,ls='--')
S.rect(4.2,4.3,4.6,1.0,C['holz'],z=6); S.txt(6.5,4.8,'Anrichtetisch',5,C['papier'])
S.rect(2.0,6.4,1.4,1.0,C['holzd'],z=6); S.txt(2.7,7.8,'Backtröge',4.5)
wl(1.6,3.2,4.4,0.15); wl(6.0,1.6,0.15,1.75); S.door(3.2,3.2,0.9,0,-1)
S.txt(3.8,2.3,'Vorratskammer',5,bold=True)
for k in range(3): S.circ(2.2+k*1.1,1.95,0.35,C['holzd'],z=6)
for f,p in (('H',7.0),('H',9.8),('M',8.4)): win(f,p,1.2,t)
win('O',4.6,0.5,t)
S.txt(7.4,8.6,'Burgküche 10,8 × 7,8 m',7,bold=True)
lab('Erdgeschoss','0–5 m · Burgküche · Station 10')

# ---------- 2 1. OG · Backstube ----------
S.at(25,32); shell(t,C['stein'],0.3); spiral(); chimney(t)
S.rect(L-t-3.2,3.2,2.3,4.6,C['stein'],z=6); S.ax.add_patch(Arc((L-t-3.2+25,5.5+32),3.6,4.0,theta1=90,theta2=270,lw=0.8,zorder=7))
S.txt(L-t-2.1,5.5,'Holz-\nback-\nofen',5)
S.rect(4.0,4.6,4.6,1.2,C['holz'],z=6); S.txt(6.3,5.2,'Teigtisch',5,C['papier'])
for k in range(2): S.rect(3.2+k*2.4,1.8,1.8,0.8,C['holzd'],z=6)
S.txt(5.4,2.9,'Backtröge',5); S.rect(7.6,8.4,2.6,0.6,C['holzd'],z=6); S.txt(8.9,7.8,'Brotregal',5)
oak(t,True,23,5.0,'Eichentreppe ↑ 9 m')
for f,p in (('H',7.0),('M',8.0),('O',3.0)): win(f,p,1.2,t)
S.txt(7.0,7.0,'Backstube 10,8 × 7,8 m',7,bold=True)
lab('1. Obergeschoss','5–9 m · Backstube der Kochschule')

# ---------- 3 2. OG · Lehrküche ----------
S.at(45,32); t=1.2; shell(t,C['stein'],0.25); spiral(); chimney(t); gang(t)
S.rect(L-t-2.0,3.0,1.1,5.0,C['stein'],z=6); S.rect(L-t-1.8,3.4,0.6,4.2,C['rot'],a=0.6,z=6.5); S.txt(L-t-2.6,5.5,'Herdstellen',5,rot=90)
S.rect(3.6,4.4,5.6,1.8,C['holz'],z=6); S.txt(6.4,5.3,'Kochtafel für 16',5,C['papier'])
modern(3.0,1.3,3.8,1.6,'Spülküche, Kühlung (modern)'); modern(7.4,1.3,2.0,1.6,'WC')
oak(t,False,23,5.5,'Eichentreppe ↑ 13 m')
for f,p in (('H',7.0),('H',9.6),('M',10.2)): win(f,p,1.2,t)
S.txt(7.0,7.6,'Lehrküche 11,6 × 8,6 m',7,bold=True)
lab('2. Obergeschoss','9–13 m · Kochschule, Gang zum Festsaal')

# ---------- 4 3. OG · Gästezimmer ----------
def guest(n1,n2):
    wl(3.0,1.2,0.15,6.7); wl(3.0,7.9,9.4,0.15); wl(7.6,1.2,0.15,6.7)
    modern(3.2,5.5,2.0,2.35,'Bad'); modern(10.3,5.5,2.05,2.35,'Bad'); wl(5.2,5.4,0.12,2.5); wl(10.2,5.4,0.12,2.5)
    S.rect(4.2,1.6,2.2,2.6,C['holz'],z=6); S.rect(8.4,1.6,2.2,2.6,C['holz'],z=6)
    S.txt(5.3,4.8,n1,5,bold=True); S.txt(9.3,4.8,n2,5,bold=True)
    S.door(6.5,7.9,0.9,180,1); S.door(9.2,7.9,0.9,180,1); S.txt(8.0,8.9,'Flur',5)
S.at(65,32); shell(t); spiral(); chimney(t); turret(); guest('Gästezimmer 1','Gästezimmer 2')
oak(t,True,23,5.5,'↑ 17 m')
for f,p in (('H',4.6),('H',9.6),('M',3.6),('M',6.0),('M',8.6),('W',2.4)): win(f,p,1.2,t)
lab('3. Obergeschoss','13–17 m · Gästezimmer 1 und 2')

# ---------- 5 4. OG ----------
S.at(85,32); shell(t); spiral(); chimney(t); turret(); guest('Gästezimmer 3','Gästezimmer 4')
oak(t,False,23,5.5,'↑ 21 m')
for f,p in (('H',4.6),('H',9.6),('M',3.6),('M',6.0),('M',8.6),('W',2.4)): win(f,p,1.2,t)
lab('4. Obergeschoss','17–21 m · Gästezimmer 3 und 4')

# ---------- 6 5. OG · Salon ----------
S.at(5,8); shell(t); spiral(); chimney(t); turret()
S.rect(L-t-2.1,3.8,1.2,2.4,'#6f8f5f',z=6.5); S.txt(L-t-2.8,5.0,'Kachelofen',4.5,rot=90)
S.rect(4.2,4.4,4.8,1.6,C['holz'],z=6); S.txt(6.6,5.2,'Frühstückstafel',5,C['papier'])
S.rect(3.4,1.4,3.0,0.6,C['holzd'],z=6); S.txt(4.9,2.4,'Kredenz',4.5)
oak(t,True,23,5.5,'↑ 25 m')
for f,p in (('H',4.6),('H',8.6),('M',4.6),('M',9.4),('O',3.2)): win(f,p,1.2,t)
S.txt(7.0,7.8,'Salon der Gäste',7,bold=True)
lab('5. Obergeschoss','21–25 m · Salon und Frühstück')

# ---------- 7 6. Geschoss · Brautsuite ----------
S.at(25,8); t=0.25; shell(t,C['holz'],0.18,True); spiral(); chimney(t); turret()
wl(0.25,3.6,6.6,0.15); wl(6.85,0.25,0.15,3.5)
modern(1.2,0.4,5.5,3.1,'Bad der Brautsuite (modern)')
S.rect(7.6,4.4,2.6,3.2,C['holz'],z=6); S.rect(7.6,7.0,2.6,0.6,C['holzd'],z=6.3); S.txt(8.9,5.6,'Himmel-\nbett',4.5,C['papier'])
oak(1.2,False,17,4.1,'↑ 28 m')
for f,p in (('H',3.6),('H',5.0),('H',8.0),('H',9.4),('M',8.0),('M',9.4),('O',5.0)): win(f,p,1.1,t)
S.txt(5.0,8.6,'Brautsuite: Schlafkammer',6,bold=True)
lab('6. Geschoss','25–28 m · Fachwerk · Brautsuite')

# ---------- 8 7. Geschoss · Turmstube ----------
S.at(45,8); shell(t,C['holz'],0.18,True); spiral(); chimney(t); turret()
S.rect(4.0,4.4,2.6,1.4,C['holz'],z=6); S.txt(5.3,5.1,'Tisch',4.5,C['papier'])
S.rect(7.4,1.0,3.6,0.8,C['holzd'],z=6); S.txt(9.2,2.2,'Sitzbank am Fenster',4.5)
S.rect(L-t-2.1,3.8,1.2,2.4,'#6f8f5f',z=6.5)
oak(1.2,True,17,4.1,'Stiege ↑ Dach')
for f,p in (('H',3.6),('H',5.0),('H',8.0),('H',9.4),('M',7.4),('M',8.8),('M',10.2),('O',5.0)): win(f,p,1.1,t)
S.txt(7.0,8.4,'Brautsuite: Turmstube',6,bold=True)
lab('7. Geschoss','28–31 m · Fachwerk · Brautsuite')

# ---------- 9 Dach ----------
S.at(65,8)
S.rect(-0.4,-0.4,L+0.8,B+0.8,C['holzd'],a=0.35,z=2); S.line([(-0.4,B/2),(L+0.4,B/2)],lw=1.0)
for x0 in (3.0,8.6): S.rect(x0,0.6,1.8,1.6,C['papier'],z=4); S.rect(x0,8.8,1.8,1.6,C['papier'],z=4)
S.rect(L-1.0,3.6,1.0,3.8,C['stein'],z=4); S.txt(11.0,7.6,'Schornstein',5)
S.circ(13.7,10.7,1.8,C['holzd'],z=5); S.line([(11.9,10.7),(15.5,10.7)],c=C['papier'],lw=0.4); S.line([(13.7,8.9),(13.7,12.5)],c=C['papier'],lw=0.4)
S.txt(7.0,4.4,'Satteldach ~60°, First ca. 41,5 m',6)
lab('Dach','31–41,5 m · nicht öffentlich')

S.at(0,0)
S.north(99,50,245); S.scale(5,1.2)
S.txt(50,1.4,'Wände dunkel · Stein hell · Holz braun · modern nur Küchentechnik, Bäder, WC (hellblau) · Höhen ab Erdgeschoss, 1,0 m über dem Hof',7,C['t2'])
S.save('Burg_Detail_11_Wohnturm_4','ST-34 Burg D11 Wohnturm 4, Grundrisse 1:50, Entwurf, erzeugt von d11.py')
