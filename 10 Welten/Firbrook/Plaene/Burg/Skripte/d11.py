# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d11.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D11 Wohnturm 4: Burgküche, Backstube, Kochschule, Gästezimmer, Brautsuite. Grundrisse 1:50 aller neun Ebenen.
# Planrahmen: oben = Südsüdost (Hof, Freitreppe), rechts = Westsüdwest (Giebel mit Rauchfang und Schornstein), unten = Nordnordwest (innere Mauer), links = Ostnordost (Giebel, Gang zum Festsaal).
# Ecken: oben links Ostsüdost (Wendeltreppe), oben rechts Südsüdwest (Erkertürmchen), unten rechts Westnordwest, unten links Nordnordost (Gang). Nordpfeil 245°.
from lib import *
W,H=104,56
S=Sheet(W,H,'ST-34 Burg · D11 Wohnturm 4 · Burgküche, Kochschule, Gäste · Grundrisse 1:50, möbliert (Entwurf)')
L,B=14,11
def lab(t,sub,x=7): S.geschoss(t); S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t,fill=C['holz'],a=0.2,fw=False):
    c=C['holzd'] if fw else C['wand']
    for r in ((0,0,L,t),(0,B-t,L,t),(0,0,t,B),(L-t,0,t,B)): S.rect(*r,c,lw=0.6,z=5)
    S.rect(t,t,L-2*t,B-2*t,fill,z=2,a=a)
    S.txt(L/2,-0.6,'Nordnordwest · innere Mauer',6,C['t2'])
    S.txt(-0.8,B/2,'Ostnordost · Festsaal',6,C['t2'],rot=90); S.txt(L+0.7,B/2,'Westsüdwest',6,C['t2'],rot=90)
def spiral(): S.spiral(1.7,B-1.7,1.2,0); S.circ(1.7,B-1.7,1.35,'none',lw=1.3,z=5.8); S.txt(4.0,B-2.9,'Wendeltreppe',5); S.zugang('Wendeltreppe',3.13,B-2.525)
def turmpts(t):   # obere rechte Raumecke mit dem Erkertürmchen (innen Ø 2,6 m um 13,7/10,7)
    cx,cy,r=13.7,10.7,1.3; x1,y1=L-t,B-t; yb=cy-math.sqrt(r*r-(x1-cx)**2); xa=cx-math.sqrt(r*r-(y1-cy)**2)
    a0=math.degrees(math.atan2(yb-cy,x1-cx)); a1=math.degrees(math.atan2(y1-cy,xa-cx))
    while a1<=a0: a1+=360
    return [(x1,yb)]+[(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,40)]+[(xa,y1)]
LAEUFE=[(23,4.85),(23,4.85),(23,4.85),(23,4.85),(23,4.85),(17,4.1),(17,4.1)]; _k=[0]
def _lauf(k,auge=False):
    """Geschoss k: gerade Läufe (k gerade) im Flur an der Ostnordostwand, x 1,65–2,6, steigen nach Westnordwest (im Blatt nach oben);
    ungerade Läufe an der Hofwand, y 8,9–9,8, ab x 4,0, steigen nach Westsüdwest (im Blatt nach rechts). So liegt nie ein Lauf über
    dem des Geschosses darunter (Simon 24.12.2026: versetzen). Auftritt 21 cm, damit der Lauf vor der Wendeltreppe endet (Simon: kürzen)."""
    n,l=LAEUFE[k]
    if k%2==0:
        if auge: S.auge(1.65,2.35,0.95,l,n,True,'Treppe von unten')
        else: S.lauf(1.65,2.35,0.95,l,n,True)
    else:
        x,y,w=4.0,8.9,0.9
        if auge:
            S.rect(x,y,l,w,C['papier'],ec=C['t3'],lw=0.6,z=6,rolle='hind',name='Treppe von unten')
            for m in range(1,n): S.line([(x+m*l/n,y+0.08),(x+m*l/n,y+w-0.08)],c=C['t3'],lw=0.25,z=6.5)
            for yy in (y,y+w): S.line([(x,yy),(x+l,yy)],c=C['holzd'],lw=1.2,z=7)
            S.line([(x,y),(x,y+w)],c=C['holzd'],lw=1.2,z=7); S.zugang('Austritt Treppe von unten',x+l+0.43,y+w/2)
        else: S.stairs(x,y,w,l,n,True,True)
def oak(t,up=True,n=23,l=5.5,lab_=''):
    k=_k[0]; _k[0]+=1
    if k>0: _lauf(k-1,True)
    _lauf(k)
    if k%2==0: S.txt(3.0,2.35+LAEUFE[k][1]/2,lab_,4.5,rot=90)
    else: S.txt(4.0+LAEUFE[k][1]/2,8.55,lab_,4.5)
def chimney(t): S.hind('Schornstein',L-t-0.9,3.6,0.9,3.8,C['stein'])   # Schornsteinzug am Westsüdwestgiebel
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
S.raum_poly('Burgküche',[(1.6,3.35),(6.15,3.35),(6.15,1.6),(12.4,1.6),(12.4,9.4),(1.6,9.4)]); S.raum('Vorratskammer',1.6,1.6,4.4,1.6)
S.rect(0.4,B,5.2,1.0,C['stein'],z=4); S.stairs(0.4,B+1.0,5.2,1.8,6,False,False); S.txt(3.0,B+3.2,'Freitreppe 6 Stufen auf 30 cm, Podest 1 m',5)   # 5,2 m breit, steigt vom Hof zum Podest
opening(1.0,B-t,1.4,t); S.door(1.0,B,1.0,0,1)     # Pforte zur Wendeltreppe an der Außenseite, schlägt aufs Podest auf
opening(3.6,B-t,1.6,t); S.door(3.6,B-t,1.6,0,-1); S.txt(4.4,8.9,'Portal',5)
# Herd und Rauchfang am Westsüdwestgiebel
S.hind('Offener Herd',L-t-1.9,2.9,1.9,4.4,C['stein']); S.rect(L-t-1.6,3.3,1.2,3.6,C['rot'],a=0.6,z=6.5)
S.rect(L-t-2.4,2.6,2.4,5.0,'none',ec=C['kontur'],lw=0.8,z=7); S.txt(L-t-1.0,8.1,'Rauchfang',5)
S.txt(L-t-3.0,5.1,'offener Herd',5,rot=90)
S.circ(6.8,5.5,0.35,C['wand'],z=6); S.line([(1.6,1.6),(12.4,9.4)],lw=0.4,ls='--'); S.line([(1.6,9.4),(12.4,1.6)],lw=0.4,ls='--')
S.mob('Anrichtetisch aus Eiche',4.2,6.4,4.6,1.0,z=6); S.txt(6.5,6.9,'Anrichtetisch',5,C['papier'])   # neben, nicht unter der Säule
S.mob('Backtröge',2.0,6.4,1.4,1.0,C['holzd'],z=6); S.txt(2.7,7.8,'Backtröge',4.5)
S.mob('Wasserstein mit Ausguss',7.0,1.65,1.2,0.6,C['stein'],z=6); S.mob('Mörser aus Stein',4.6,4.4,0.6,0.6,C['stein'],z=6)
wl(1.6,3.2,4.4,0.15); wl(6.0,1.6,0.15,1.75); S.door(3.2,3.2,0.9,0,-1)
S.txt(3.8,2.3,'Vorratskammer',5,bold=True)
for k in range(3): S.mob_rund('Fass',2.2+k*1.1,1.95,0.35,C['holzd'],z=6)
S.mob('Säcke und Steinguttöpfe',4.8,1.7,1.1,0.5,C['holz'],z=6)
for f,p in (('H',7.0),('H',9.8),('M',8.4)): win(f,p,1.2,t)
win('O',4.6,0.5,t)
S.txt(7.4,8.6,'Burgküche 10,8 × 7,8 m',7,bold=True)
lab('Erdgeschoss','0–5 m · Burgküche · Station 10')

# ---------- 2 1. OG · Backstube ----------
S.at(25,32); shell(t,C['stein'],0.3); spiral(); chimney(t); S.raum('Backstube',t,t,L-2*t,B-2*t)
S.hind('Holzbackofen',L-t-3.2,3.2,2.3,4.6,C['stein']); S.ax.add_patch(Arc((L-t-3.2+25,5.5+32),3.6,4.0,theta1=90,theta2=270,lw=0.8,zorder=7))
S.txt(L-t-2.1,5.5,'Holz-\nback-\nofen',5)
S.mob('Teigtisch aus Eiche',4.0,4.6,4.6,1.2,z=6); S.txt(6.3,5.2,'Teigtisch',5,C['papier'])
for k in range(2): S.mob('Backtrog',3.2+k*2.4,1.8,1.8,0.8,C['holzd'],z=6)
S.txt(5.4,2.9,'Backtröge',5); S.mob('Brotregal',9.9,1.65,1.5,0.5,C['holzd'],hoch=True,z=6); S.txt(10.6,2.5,'Brotregal',5)
S.mob('Mehlkiste',4.6,8.2,1.2,0.6,C['holz'],z=6)
oak(t,True,23,5.0,'Eichentreppe ↑ 9 m')
for f,p in (('H',7.0),('M',8.0),('O',3.0)): win(f,p,1.2,t)
S.txt(5.6,7.0,'Backstube 10,8 × 7,8 m',7,bold=True)
lab('1. Obergeschoss','5–9 m · Backstube der Kochschule')

# ---------- 3 2. OG · Lehrküche ----------
S.at(45,32); t=1.2; shell(t,C['stein'],0.25); spiral(); chimney(t); gang(t)
S.raum_poly('Lehrküche',[(1.2,1.2),(7.3,1.2),(7.3,3.02),(9.52,3.02),(9.52,1.2),(12.8,1.2),(12.8,9.8),(1.2,9.8)]); S.raum('WC',7.42,1.2,1.98,1.7)
S.hind('Herdstellen unter dem Rauchfang',L-t-2.0,3.0,1.1,5.0,C['stein']); S.rect(L-t-1.8,3.4,0.6,4.2,C['rot'],a=0.6,z=6.5); S.txt(L-t-2.6,5.5,'Herdstellen',5,rot=90)
S.mob('Kochtafel aus Eiche für 16',3.6,4.4,5.6,1.8,z=6); S.txt(6.4,5.3,'Kochtafel für 16',5,C['papier'])
S.mob('Bänke',3.6,3.85,5.6,0.45,C['holzd'],z=6); S.mob('Bänke',3.6,6.35,5.6,0.45,C['holzd'],z=6)
modern(3.45,1.3,3.8,1.6,'Spülküche, Kühlung (modern)'); S.mob('Spülküche und Kühlung (modern)',3.45,1.3,3.8,1.6,zeichnen=False)
modern(7.42,1.2,1.98,1.7,'WC'); wl(7.3,1.2,0.12,1.82); wl(7.3,2.9,2.22,0.12); wl(9.4,1.2,0.12,1.82); S.door(7.8,3.02,0.8,0,-1)   # WC mit Wänden und Tür
oak(t,False,23,5.5,'Eichentreppe ↑ 13 m')
for f,p in (('H',7.0),('H',9.6),('M',10.2)): win(f,p,1.2,t)
S.txt(7.0,7.6,'Lehrküche 11,6 × 8,6 m',7,bold=True)
lab('2. Obergeschoss','9–13 m · Kochschule, Gang zum Festsaal')

# ---------- 4 3. OG · Gästezimmer ----------
def guest(n1,n2):
    wl(3.4,1.2,0.15,6.7); wl(3.4,7.9,9.4,0.15); wl(7.6,1.2,0.15,6.7)   # Flur neben der Eichentreppe 2 m breit
    modern(3.55,5.52,1.85,2.38,'Bad'); modern(7.75,5.52,2.05,2.38,'Bad'); wl(5.4,5.4,0.12,2.5); wl(9.8,5.4,0.12,2.5)   # Bäder an der Flurseite, das zweite neben dem Schornstein
    wl(3.55,5.4,1.85,0.12); wl(7.75,5.4,2.05,0.12); S.door(3.8,5.52,0.8,0,1); S.door(8.0,5.52,0.8,0,1)
    S.raum('Bad '+n1,3.55,5.52,1.85,2.38); S.raum('Bad '+n2,7.75,5.52,2.05,2.38)
    S.raum_poly(n1,[(3.55,1.2),(7.6,1.2),(7.6,7.9),(5.52,7.9),(5.52,5.4),(3.55,5.4)]); S.raum_poly(n2,[(7.75,1.2),(12.8,1.2),(12.8,7.9),(9.92,7.9),(9.92,5.4),(7.75,5.4)])
    S.raum_poly('Flur',[(1.2,1.2),(3.4,1.2),(3.4,8.05)]+[(12.8,8.05)]+turmpts(1.2)+[(1.2,9.8)])
    S.mob('Himmelbett',4.35,1.95,2.2,2.6,hoch=True,bett=2,z=6); S.mob('Himmelbett',8.6,1.95,2.2,2.6,hoch=True,bett=2,z=6)
    S.mob('Schrank aus Eiche',6.95,5.3,0.6,1.2,C['holzd'],hoch=True,z=6); S.mob('Truhe am Fußende',4.75,1.3,1.4,0.6,C['holzd'],z=6); S.mob('Tisch am Fenster',6.75,1.3,0.8,0.8,z=6); S.mob('Stühle',6.75,2.15,0.8,0.4,C['holzd'],z=6)
    S.mob('Schrank aus Eiche',9.92,5.6,0.6,1.3,C['holzd'],hoch=True,z=6); S.mob('Truhe',11.95,7.45,0.8,0.4,C['holzd'],z=6); S.mob('Tisch am Fenster',11.9,1.3,0.8,1.0,z=6); S.mob('Stühle',11.4,1.4,0.45,0.8,C['holzd'],z=6)
    S.mob('Sitzbank in der Nische',13.2,10.4,1.0,0.6,C['holzd'],z=6.7)
    S.txt(5.3,5.0,n1,5,bold=True); S.txt(10.6,5.6,n2,5,bold=True)
    S.door(6.5,7.9,0.9,180,1); S.door(11.2,7.9,0.9,180,1); S.txt(8.0,8.9,'Flur',5)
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
S.at(5,8); shell(t); spiral(); chimney(t); turret(); S.raum_poly('Salon der Gäste',[(t,t),(L-t,t)]+turmpts(t)+[(t,B-t)])
S.hind('Kachelofen',L-t-2.1,3.8,1.2,2.4,'#6f8f5f',z=6.5); S.txt(L-t-2.8,5.0,'Kachelofen',4.5,rot=90)
S.mob('Frühstückstafel für 12',4.2,4.4,4.8,1.6,z=6); S.txt(6.6,5.2,'Frühstückstafel',5,C['papier'])
S.mob('Stühle',4.2,3.85,4.8,0.45,C['holzd'],a=0.6,z=6); S.mob('Stühle',4.2,6.1,4.8,0.45,C['holzd'],a=0.6,z=6)
S.mob('Kredenz',6.4,1.25,2.4,0.6,C['holzd'],hoch=True,z=6); S.txt(7.6,2.3,'Kredenz',4.5)
oak(t,True,23,5.5,'↑ 25 m')
for f,p in (('H',4.6),('H',8.6),('M',4.6),('M',9.4),('O',3.2)): win(f,p,1.2,t)
S.txt(7.0,7.8,'Salon der Gäste',7,bold=True)
lab('5. Obergeschoss','21–25 m · Salon und Frühstück')

# ---------- 7 6. Geschoss · Brautsuite ----------
S.at(25,8); t=0.25; shell(t,C['holz'],0.18,True); spiral(); chimney(t); turret()
wl(2.65,0.25,0.15,3.35); wl(2.8,3.6,4.05,0.15); wl(6.85,0.25,0.15,3.5)   # Bad neben dem Lauf der Eichentreppe
modern(2.8,0.25,4.05,3.35,'Bad der Brautsuite (modern)'); S.door(4.0,3.6,0.8,0,-1); S.raum('Bad der Brautsuite',2.8,0.25,4.05,3.35)
S.mob('Freistehende Wanne',2.95,0.5,1.8,0.8,'#c9d4da',z=6); S.mob('Dusche',5.7,0.4,1.0,1.0,'#c9d4da',z=6)
S.raum_poly('Brautsuite: Schlafkammer',[(0.25,0.25),(2.65,0.25),(2.65,3.75),(7.0,3.75),(7.0,0.25),(L-t,0.25)]+turmpts(t)+[(0.25,B-t)])
S.mob('Himmelbett mit weißem Leinen',7.6,4.4,2.6,3.2,hoch=True,bett=2,z=6); S.rect(7.6,7.0,2.6,0.6,C['holzd'],z=6.3); S.txt(8.9,5.6,'Himmel-\nbett',4.5,C['papier'])
S.mob('Truhe für das Brautkleid',4.0,7.6,1.4,0.6,C['holzd'],z=6); S.mob('Spiegel im geschnitzten Rahmen',11.6,8.6,0.3,1.0,C['holzd'],hoch=True,z=6)
oak(1.2,False,17,4.1,'↑ 28 m')
for f,p in (('H',3.6),('H',5.0),('H',8.0),('H',9.4),('M',8.0),('M',9.4),('O',5.0)): win(f,p,1.1,t)
S.txt(5.0,8.6,'Brautsuite: Schlafkammer',6,bold=True)
lab('6. Geschoss','25–28 m · Fachwerk · Brautsuite')

# ---------- 8 7. Geschoss · Turmstube ----------
S.at(45,8); shell(t,C['holz'],0.18,True); spiral(); chimney(t); turret(); S.raum_poly('Brautsuite: Turmstube',[(t,t),(L-t,t)]+turmpts(t)+[(t,B-t)])
S.mob('Kleiner Tisch',4.0,4.4,2.6,1.4,z=6); S.txt(5.3,5.1,'Tisch',4.5,C['papier'])
S.mob('Lange Sitzbank am Fenster',7.4,1.0,3.6,0.8,C['holzd'],z=6); S.txt(9.2,2.2,'Sitzbank am Fenster',4.5)
S.hind('Kachelofen',L-t-2.1,3.8,1.2,2.4,'#6f8f5f',z=6.5)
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
