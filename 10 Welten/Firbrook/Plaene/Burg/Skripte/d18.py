# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d18.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D18 Burgvogtei, Wohnhaus der Burgherren. Grundrisse 1:50: Erdgeschoss, Obergeschoss, Dachgeschoss, Dach.
# Planrahmen: oben = Nordnordost (Fachwerkgiebel, Gang von Wohnturm 6), rechts = Ostsüdost (Laube, Kräutergarten), unten = Südsüdwest (Fachwerkgiebel), links = Westnordwest (äußere Mauer). Nordpfeil 110°.
from lib import *
W,H=92,36
S=Sheet(W,H,'ST-34 Burg · D18 Burgvogtei · Wohnhaus der Burgherren · Grundrisse 1:50, möbliert (Entwurf)')
L,B=11,16
def lab(t,sub,x=5.5): S.geschoss(t); S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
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
def stair(oben=False):
    """Zweiläufige Eichentreppe, um 90° gedreht (Simon 24.12.2026): Läufe von Ost nach West, Podest an der Westwand,
    Antritt und Austritt an der Ostseite. Unterer Lauf y 7,6–8,6 (steigt nach Westen), oberer Lauf y 8,65–9,65 (steigt nach Osten),
    je 12 Stufen auf 3,2 m. In jedem Geschoss an derselben Stelle; Läufe gleicher Richtung liegen übereinander."""
    if oben:   # Dachgeschoss: nur die Öffnung, Ankunft am Ostende des oberen Laufs
        S.auge(1.0,7.6,3.95,2.05,1,True,'Treppenauge'); S.feld['zugaenge'].pop()
        S.zugang('Austritt der Treppe',5.38,9.15); S.txt(3.0,8.6,'Treppe ↓',5)
        return
    S.stairs(1.75,7.6,1.0,3.2,12,True,False); S.stairs(1.75,8.65,1.0,3.2,12,True,False)
    S.rect(1.0,7.6,0.75,2.05,C['holz'],z=6,rolle='hind',name='Podest')
    S.ax.annotate('',xy=(1.95+S.ox,8.1+S.oy),xytext=(4.75+S.ox,8.1+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8),zorder=8)
    S.ax.annotate('',xy=(4.75+S.ox,9.15+S.oy),xytext=(1.95+S.ox,9.15+S.oy),arrowprops=dict(arrowstyle='->',lw=0.8),zorder=8)
def kamin(x,y,w=2.2,h=0.8): S.hind('Kamin',x,y,w,h,C['stein'],z=6); S.rect(x+0.3,y+0.1 if y>5 else y+0.35,w-0.6,0.4,C['rot'],a=0.6,z=6.5)

# ---------- Erdgeschoss ----------
S.at(6,9); shell(fill=C['stein'],a=0.3)
S.rect(L,3.0,2.6,10.0,C['stein'],a=0.6,z=2);
for y0 in (3.0,6.3,9.6,12.7): S.circ(L+2.3,y0+0.15,0.3,C['wand'],z=6)
S.txt(L+1.3,5.0,'Laube',6,bold=True,rot=90)
S.rect(L+2.6,1.0,4.6,14.0,C['gruen'],a=0.35,z=1); S.line([(L+7.2,1.0),(L+7.2,15.0)],c=C['wand'],lw=1.6)
for k in range(5): S.rect(L+3.2,1.8+k*2.6,3.4,1.6,C['baum'],a=0.35,z=1.5)
S.txt(L+4.9,15.6,'Kräutergarten',6,bold=True)
wl(1.0,6.4,9.0,0.15); wl(1.0,10.6,9.0,0.15)
S.raum('Esszimmer',1,1,9,5.4); S.raum('Halle mit Ahnengalerie',1,6.55,9,4.05); S.raum('Küche',1,10.75,7.45,4.25); S.raum('WC',8.6,10.75,1.4,2.1)
stair(); S.txt(5.2,8.1,'Treppe ↑',5,ha='left')
S.mob('Garderobe aus Eiche',7.0,10.0,1.6,0.55,C['holzd'],hoch=True,z=6); S.mob('Truhenbank',7.0,6.6,1.6,0.45,C['holzd'],z=6); S.mob('Läufer aus Wolle',4.2,7.6,4.4,1.2,'#9a3b3b',art='t',a=0.4,z=5.9)
opening(L-1.0,7.8,1.0,1.6); S.door(L,7.8,1.6,90,1); S.txt(L+1.3,10.2,'Portal',5,rot=90)
S.txt(6.8,8.8,'Halle mit Ahnengalerie',5.5,bold=True); S.door(6.0,6.4,0.9,180,1); S.door(6.0,10.6,0.9,0,1)
kamin(4.4,1.0); S.mob('Teppich',2.6,2.2,5.8,2.8,'#9a3b3b',art='t',a=0.35,z=5.9); S.mob('Esstisch aus Kirschbaum für 12',3.2,2.8,4.6,1.6,z=6); S.txt(5.5,3.6,'Esstisch',5,C['papier']); S.txt(5.5,5.6,'Esszimmer',6,bold=True)
for k in range(5):
    for yy in (2.35,4.45): S.mob('Polsterstuhl',3.35+k*0.9,yy,0.45,0.42,'#7a2a2a',z=6)
S.mob('Anrichte aus Kirschbaum',1.05,4.0,0.5,1.8,C['holzd'],z=6)
S.mob('Landhausküche aus Eiche',1.9,10.8,2.9,0.65,z=6); S.mob('Landhausküche aus Eiche, Gasherd',1.05,10.8,0.65,4.0,z=6); S.mob('Anrichte',6.2,14.35,0.9,0.6,z=6); S.mob('Hochschrank mit Kühlschrank',7.2,14.35,1.2,0.6,C['holzd'],hoch=True,z=6)
S.mob('Esstisch aus Eiche',4.6,12.4,2.4,1.2,z=6); S.mob('Eckbank',4.6,13.65,2.4,0.45,C['holzd'],z=6); S.txt(6.0,11.6,'Küche',6,bold=True)
modern(8.6,11.0,1.3,1.8,'WC',4); wl(8.45,10.75,0.15,2.1); wl(8.45,12.85,1.55,0.15); S.door(8.75,10.6,0.8,0,1)   # WC von der Halle
for f,p in (('W',2.4),('W',12.6),('S',2.0),('S',7.6),('N',4.8),('O',2.0),('O',11.6)): win(f,p,1.2)
lab('Erdgeschoss','0–4,5 m · Halle, Esszimmer, Küche')

# ---------- Obergeschoss ----------
S.at(28,9); shell(fill=C['holz'],a=0.18)
wl(1.0,7.4,9.0,0.15); wl(1.0,10.6,9.0,0.15); wl(6.2,10.75,0.15,4.25)
S.raum('Salon',1,1,9,6.4); S.raum('Diele',1,7.55,9,3.05); S.raum('Bibliothek',1,10.75,5.2,4.25); S.raum_poly('Gästezimmer',[(6.35,10.75),(10,10.75),(10,15),(8.7,15),(8.7,13.5),(6.35,13.5)]); S.raum('Bad',6.35,13.65,2.25,1.35)
stair(); S.txt(6.8,8.9,'Diele',6,bold=True); S.mob('Kommode',7.6,7.6,1.4,0.5,C['holzd'],z=6)
kamin(4.4,1.0); S.mob('Teppich',2.2,2.4,5.6,3.8,'#5f7f5a',art='t',a=0.35,z=5.9)
S.mob('Sofa, Bezug in Tannengrün',2.6,3.0,2.8,1.0,'#5f7f5a',z=6); S.mob('Sofa, Bezug in Tannengrün',6.4,3.6,1.0,2.4,'#5f7f5a',z=6); S.mob('Couchtisch aus Eiche',3.6,4.4,1.6,1.0,z=6)
S.mob_rund('Ohrensessel aus Leder',2.7,5.6,0.45,'#6b3a22',z=6); S.mob_rund('Ohrensessel aus Leder',5.6,5.9,0.45,'#6b3a22',z=6)
S.mob('Schrank mit Fernseher',1.05,4.4,0.6,1.6,C['holzd'],hoch=True,z=6)
S.txt(5.5,6.6,'Salon',6,bold=True)
S.rect(L,3.0,2.6,10.0,C['holz'],a=0.4,z=2); S.txt(L+1.3,8.0,'Altan über der Laube',5,rot=90); opening(L-1.0,4.2,1.0,1.4); S.door(L,4.2,1.4,90,1)
S.mob('Bücherregal aus Eiche bis unter die Decke',1.05,10.8,0.5,1.2,C['holzd'],hoch=True,z=6); S.mob('Bücherregal aus Eiche bis unter die Decke',5.6,11.6,0.55,3.35,C['holzd'],hoch=True,z=6); S.mob('Bücherregal aus Eiche bis unter die Decke',4.2,14.45,1.35,0.5,C['holzd'],hoch=True,z=6)
S.mob('Schreibtisch',2.6,12.2,2.0,1.2,z=6); S.mob_rund('Lesesessel',1.9,13.9,0.4,'#6b3a22',z=6); S.txt(3.6,14.4,'Bibliothek',5.5,bold=True)
S.mob('Bett aus Kirschbaum',8.55,11.0,1.4,2.0,bett=1,z=6); S.mob('Schrank',6.4,10.8,0.6,1.1,C['holzd'],hoch=True,z=6)
wl(6.35,13.5,2.35,0.15); wl(8.6,13.65,0.1,1.35); modern(6.5,13.8,2.0,1.1,'Bad',4); S.door(6.6,13.5,0.8,0,1); S.txt(8.6,14.4,'Gäste',5,bold=True)
S.door(4.6,10.6,0.9,0,1); S.door(7.4,10.6,0.9,0,1); S.door(6.0,7.4,0.9,180,1)
for f,p in (('W',2.4),('W',12.6),('S',2.0),('S',7.6),('N',2.4),('N',7.4),('O',2.0),('O',11.6)): win(f,p,1.2)
lab('Obergeschoss','4,5–9 m · Salon, Bibliothek, Gäste')

# ---------- Dachgeschoss ----------
S.at(50,9); shell(fill=C['holz'],a=0.18)
S.line([(1.0,1.0),(1.0,15.0)],lw=0.4,ls=':'); S.txt(5.5,0.4,'',4)
wl(1.0,6.4,9.0,0.15); wl(1.0,10.6,9.0,0.15); wl(5.5,10.75,0.15,4.25); wl(6.6,1.0,0.15,5.4)
S.raum('Schlafzimmer der Burgherren',1,1,5.6,5.4); S.raum('Bad der Burgherren',6.75,1,3.25,5.4); S.raum_poly('Flur',[(1,6.55),(10,6.55),(10,6.55),(7.3,6.55),(7.3,9.35),(10,9.35),(10,10.6),(1,10.6)]); S.raum('Bad',7.4,6.55,2.6,2.65)
S.raum('Zimmer von Bethan',1,10.75,4.5,4.25); S.raum('Zimmer für Ieuan und Gäste',5.65,10.75,4.35,4.25)
stair(oben=True)
S.mob('Doppelbett aus Eiche mit hohem Kopfteil',1.05,2.2,2.1,1.8,bett=2,z=6); S.txt(3.7,5.6,'Burgherren',5.5,bold=True)
S.mob('Kleiderschrank',1.2,5.8,2.0,0.55,C['holzd'],hoch=True,z=6); S.mob('Kommode',5.9,1.05,0.65,1.2,C['holzd'],z=6); S.mob_rund('Sessel',4.6,2.0,0.4,'#6b3a22',z=6)
S.door(6.6,4.6,0.9,90,-1)   # Tür ins Bad der Burgherren
modern(6.8,1.1,3.1,2.6,'Bad',4.5)
S.mob('Bett',1.6,11.4,1.0,2.0,bett=1,z=6); S.mob('Bett',8.9,12.0,1.0,2.0,bett=1,z=6); S.mob('Schrank',3.6,14.4,1.4,0.55,C['holzd'],hoch=True,z=6); S.mob('Schrank',5.7,12.5,0.55,1.4,C['holzd'],hoch=True,z=6)
S.mob('Schreibtisch',3.9,12.4,1.2,0.6,z=6); S.mob('Schreibtisch',6.0,11.6,1.2,0.6,z=6)
S.txt(3.4,13.6,'Zimmer',5); S.txt(7.6,13.6,'Zimmer',5)
wl(7.3,6.55,0.1,2.8); wl(7.3,9.25,2.7,0.1); modern(7.6,7.0,2.3,2.0,'Bad',4); S.door(7.3,7.0,0.8,90,-1)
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
