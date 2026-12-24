# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d12.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# ST-34 Burg · D12 Wohnturm 5: Schatzkammer, Archiv, Bibliothek mit Lesesaal, Werkstatt. Grundrisse 1:50 aller acht Ebenen.
# Planrahmen: oben = Südost (Hof, Portal), rechts = Südwest (Giebel zur Vorburg), unten = Nordwest (innere Mauer), links = Nordost (Giebel zu Wohnturm 4).
# Ecken: oben links Ost (Ecktürmchen mit Rautenhelm), oben rechts Süd (Erker über Eck, Wendeltreppe), unten rechts West, unten links Nord. Nordpfeil 219°.
from lib import *
W,H=100,56
S=Sheet(W,H,'ST-34 Burg · D12 Wohnturm 5 · Schatzkammer, Archiv, Bibliothek, Werkstatt · Grundrisse 1:50 (Entwurf)')
L,B=12,11
def lab(t,sub,x=6): S.geschoss(t); S.txt(x,-2.4,t,12,bold=True); S.txt(x,-3.4,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
def shell(t,fill=C['holz'],a=0.2,fw=False):
    c=C['holzd'] if fw else C['wand']
    for r in ((0,0,L,t),(0,B-t,L,t),(0,0,t,B),(L-t,0,t,B)): S.rect(*r,c,lw=0.6,z=5)
    S.rect(t,t,L-2*t,B-2*t,fill,z=2,a=a)
    S.txt(L/2,-0.6,'Nordwest · innere Mauer',6,C['t2'])
    S.txt(-0.8,B/2-1,'Nordost · Wohnturm 4',6,C['t2'],rot=90); S.txt(L+0.7,B/2,'Südwest · Vorburg',6,C['t2'],rot=90)
def spiral(): S.spiral(10.5,1.7,1.2,0); S.circ(10.5,1.7,1.35,'none',lw=1.3,z=5.8); S.txt(10.0,3.6,'Wendeltreppe',5); S.zugang('Wendeltreppe',9.8,3.3)   # in der Westecke (Simon 24.12.2026: die Südecke gehört dem Erker über Eck)
LAEUFE=[(25,5.6),(25,5.6),(23,5.5),(23,5.5),(17,4.1),(17,4.1)]; _k=[0]
def oak(t,up=True,n=23,l=5.5,lab_=''):
    """Eichentreppe in zwei Spuren (x 8,25 und 7,25; östlich bleibt ein Gang zur Wendeltreppe), abwechselnd, damit kein Lauf über dem darunter liegt (Simon 24.12.2026)."""
    k=_k[0]; _k[0]+=1; S.versetzt(k,LAEUFE,(8.25,7.25),2.35,lab=False)
    S.txt((8.25,7.25)[k%2]-0.4,2.35+l/2,lab_,4.5,rot=90)
def erker(): S.poly([(9.6,B),(11.0,B+1.2),(12+1.2,B+1.2),(12+1.2,11-1.4+0),(12,9.6)],C['stein'],z=4); S.txt(12.4,B+1.9,'Erker über Eck',5)
def eckturm(): S.rect(-2.2,9.0,3.6,3.6,C['stein'],lw=1.2,z=6.5); S.rect(-1.7,9.5,2.6,2.6,C['papier'],z=6.6); S.txt(-0.4,10.8,'Eck-\ntürmchen',4.5)
def win(face,pos,w,t):
    if face=='H': S.window(pos,B-t,w,t)
    if face=='M': S.window(pos,0,w,t)
    if face=='O': S.window(0,pos,w,t,False)
    if face=='W': S.window(L-t,pos,w,t,False)
def wl(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.4,z=5.5)
def vit(x,y,w,h,name='Vitrine aus Eiche',hoch=True): S.mob(name,x,y,w,h,hoch=hoch,z=6); S.rect(x+0.1,y+0.1,w-0.2,h-0.2,'#e8eef0',z=6.2)

# ---------- 1 Erdgeschoss · Schatzkammer I ----------
S.at(5,32); t=1.6; shell(t,C['stein'],0.4); spiral(); S.raum('Schatzkammer I',1.6,1.6,5.4,7.8); S.raum('Vorraum',7.2,1.6,3.2,7.8)
S.rect(6.6,B,2.6,1.8,C['stein'],z=4); S.stairs(6.6,B+0.2,1.4,2.6,6,True,False); S.txt(7.9,B+2.4,'Freitreppe',5)
opening(7.4,B-t,1.4,t); S.door(7.4,B-t,1.4,0,-1); S.txt(8.1,8.6,'Portal',5)
oak(t,True,25,5.6,'Eichentreppe ↑'); wl(7.0,1.6,0.2,7.8); S.door(7.0,8.0,1.0,90,1); S.txt(5.9,7.6,'Eisentür',4.5)   # Eisentür mit drei Bändern, schlägt in die Schatzkammer auf
S.line([(1.6,1.6),(7.0,9.4)],lw=0.4,ls='--'); S.line([(1.6,9.4),(7.0,1.6)],lw=0.4,ls='--')
vit(2.2,2.0,1.2,0.9); vit(4.4,2.0,2.0,0.9); vit(2.2,8.1,3.6,0.9); vit(3.4,4.6,2.0,1.6,'Tischvitrine mit dem Becher des Landfriedens',False)
S.txt(4.3,7.3,'Schatzkammer I',6,bold=True); S.txt(4.3,3.4,'Gold und Silber',5)
S.txt(8.6,4.0,'Vorraum',5,bold=True)
for f,p in (('M',3.6),('O',4.6)): win(f,p,0.5,t)
lab('Erdgeschoss','0–4,5 m · Station 11')

# ---------- 2 1. OG · Schatzkammer II ----------
S.at(25,32); shell(t,C['stein'],0.35); spiral(); erker(); oak(t,False,25,5.6,'Eichentreppe ↑'); S.raum('Schatzkammer II',1.6,1.6,5.4,7.8); S.raum('Vorraum',7.2,1.6,3.2,7.8)
wl(7.0,1.6,0.2,7.8); S.door(7.0,8.0,1.0,90,1)
S.line([(1.6,1.6),(7.0,9.4)],lw=0.4,ls='--'); S.line([(1.6,9.4),(7.0,1.6)],lw=0.4,ls='--')
vit(2.2,2.0,1.2,0.9); vit(4.5,2.0,1.9,0.9); vit(1.9,4.2,0.9,3.0,'Vitrine mit Gläsern am Fenster (das Licht fällt hindurch)',False); vit(3.6,4.6,2.4,1.4,'Vitrine mit dem Bildnis der Fürstin Rhiannon',False)
S.mob('Münzschrank mit flachen Laden',3.0,8.4,1.8,0.6,C['holzd'],hoch=True,z=6)
S.txt(4.3,7.4,'Schatzkammer II',6,bold=True); S.txt(4.3,3.4,'Schmuck, Siegel, Münzen, Glas',4.5)
opening(9.2,B-t,2.6,t); S.raum_poly('Erker über Eck',[(9.2,B-t),(11.8,B-t),(11.8,B+1.2),(11.0,B+1.2),(9.6,B),(9.2,B)]); S.mob('Bank mit Blick über Hof und Vorburg',10.6,B+0.3,1.1,0.45,C['holzd'],z=6)
for f,p in (('M',3.6),('O',4.6)): win(f,p,0.6,t)
lab('1. Obergeschoss','4,5–9 m · Station 11 · Erker über Eck')

# ---------- 3 2. OG · Archiv ----------
S.at(45,32); t=1.2; shell(t,C['stein'],0.3); spiral(); erker(); oak(t,True,23,5.5,'Eichentreppe ↑'); S.raum('Archiv der Burg',t,t,L-2*t,B-2*t)
opening(9.2,B-t,2.6,t); S.raum_poly('Erker über Eck',[(9.2,B-t),(11.8,B-t),(11.8,B+1.2),(11.0,B+1.2),(9.6,B),(9.2,B)]); S.mob('Lesepult mit Lupe',10.9,B+0.2,0.6,0.6,z=6)
for k in range(3): S.mob('Urkundenschrank mit Maßwerk',1.5+k*1.7,1.25,1.5,0.6,C['holzd'],hoch=True,z=6)
for k in range(2): S.mob('Aktenschrank',1.25,2.6+k*1.7,0.6,1.5,C['holzd'],hoch=True,z=6)
S.mob('Planschrank mit flachen Laden',3.6,4.4,3.4,1.6,z=6); S.txt(5.3,5.2,'Planschrank',4.5,C['papier'])
S.mob('Urkundentruhe',3.4,7.4,1.6,0.9,C['holzd'],z=6); S.mob('Urkundentruhe',5.4,7.4,1.6,0.9,C['holzd'],z=6); S.txt(5.2,8.7,'Urkundentruhen',4.5)
for f,p in (('M',8.0),('O',6.8),('H',4.6)): win(f,p,1.2,t)
S.txt(5.6,3.0,'Archiv der Burg',6,bold=True)
lab('2. Obergeschoss','9–13 m · Archiv · nicht öffentlich')

# ---------- 4 3. OG · Bibliothekssaal ----------
S.at(65,32); shell(t,C['holz'],0.18); spiral(); eckturm(); oak(t,False,23,5.5,'Eichentreppe ↑'); S.raum('Bibliothek mit Lesesaal',t,t,L-2*t,B-2*t)
for x0,y0,w0,h0 in ((1.25,1.25,3.75,0.5),(1.25,1.75,0.5,2.6),(1.25,6.8,0.5,1.95)): S.mob('Bücherschrank aus Eiche',x0,y0,w0,h0,C['holzd'],hoch=True,z=6)   # neben dem Fenster frei
S.line([(1.2,2.2),(9.2,2.2)],lw=0.5,ls='--'); S.line([(2.2,2.2),(2.2,9.8)],lw=0.5,ls='--'); S.txt(5.4,2.7,'Galerie auf 17,5 m darüber',4.5)
for k in range(2):
    S.mob('Lesetisch mit Lesepulten',3.2,4.0+k*2.6,3.6,1.2,z=6); S.txt(5.0,4.6+k*2.6,'Lesetisch',4.5,C['papier'])
S.mob('Stühle',3.2,3.5,3.6,0.45,C['holzd'],a=0.6,z=6); S.mob('Stühle',3.2,7.85,3.6,0.45,C['holzd'],a=0.6,z=6)
S.mob_rund('Erdglobus',4.3,5.9,0.45,C['holzd'],z=6); S.mob_rund('Himmelsglobus',5.7,5.9,0.45,C['holzd'],z=6); S.txt(5.0,6.45,'Globen',4)   # zwischen den Lesetischen
opening(-0.1,9.4,1.3,1.2);
S.spiral(5.7,1.95,0.6,0)   # kleine Wendeltreppe aus Eiche zur Galerie
for f,p in (('H',3.0),('H',5.6),('W',4.0),('O',5.0)): win(f,p,1.2,t)
S.txt(5.6,9.2,'Bibliothek mit Lesesaal',6,bold=True)
lab('3. Obergeschoss','13–22 m · Saal über zwei Geschosse')

# ---------- 5 Galerie 17,5 m ----------
S.at(85,32); shell(t,C['holz'],0.08); spiral(); eckturm()
S.rect(1.2,1.2,8.0,1.0,C['holz'],a=0.6,z=3); S.rect(1.2,2.2,1.0,7.6,C['holz'],a=0.6,z=3)
S.rect(1.25,1.25,7.9,0.4,C['holzd'],z=6); S.rect(1.25,1.65,0.4,8.1,C['holzd'],z=6)
S.line([(2.2,2.2),(9.2,2.2)],lw=1.0); S.line([(2.2,2.2),(2.2,9.8)],lw=1.0)
S.spiral(5.7,1.95,0.6,0); S.txt(5.4,5.8,'Luftraum über dem Lesesaal',6,C['t2'])
opening(-0.1,9.4,1.3,1.2)
for f,p in (('H',3.0),('H',5.6),('W',4.0),('O',5.0)): win(f,p,1.2,t)
S.txt(5.4,3.0,'Galerie mit Geländer aus Eiche',5)
lab('Galerie','17,5–22 m · Bücherschränke, Lesekabinett im Ecktürmchen')

# ---------- 6 Werkstatt Fachwerk ----------
S.at(5,8); t=0.25; shell(t,C['holz'],0.15,True); spiral(); eckturm(); oak(1.2,True,17,4.1,'Eichentreppe ↑'); S.raum('Restaurierungswerkstatt',t,t,L-2*t,B-2*t)
for x0,n_ in ((1.0,'Werkbank für Holz'),(3.6,'Werkbank für Metall'),): S.mob(n_,x0,1.0,2.2,1.0,z=6)
S.mob('Werkbank',10.75,3.6,1.0,2.2,z=6)
S.txt(4.8,2.6,'Werkbänke am Fenster',5)
S.mob('Papiertisch mit Buchbinderpresse',2.0,5.0,3.4,1.6,z=6); S.txt(3.7,5.8,'Papiertisch',4.5,C['papier'])
S.mob('Textiltisch',2.0,7.2,2.0,1.4,C['holzd'],z=6); S.txt(3.0,7.9,'Textil',4.5,C['papier'])
for f,p in (('M',1.0),('M',2.4),('M',3.8),('M',5.2),('M',6.6),('M',8.0),('H',1.6),('H',3.0),('H',5.4),('O',4.6),('W',8.6)): win(f,p,1.1,t)
S.txt(5.0,8.6,'Restaurierungswerkstatt',6,bold=True)
lab('6. Geschoss','22–25 m · Fachwerk · nicht öffentlich')

# ---------- 7 Depot Fachwerk ----------
S.at(25,8); shell(t,C['holz'],0.15,True); spiral(); eckturm(); oak(1.2,False,17,4.1,'Stiege ↑ Dach'); S.raum('Depot',t,t,L-2*t,B-2*t)
for k in range(3): S.mob('Regal aus Eiche',1.2,1.4+k*2.4,5.6,0.7,C['holzd'],hoch=True,z=6)
S.txt(4.6,8.6,'Depot',6,bold=True)
for f,p in (('M',2.4),('M',6.6),('H',1.6),('H',5.4),('O',4.6)): win(f,p,1.1,t)
lab('7. Geschoss','25–28 m · Fachwerk · nicht öffentlich')

# ---------- 8 Dach ----------
S.at(45,8)
S.rect(-0.4,-0.4,L+0.8,B+0.8,C['holzd'],a=0.35,z=2); S.line([(-0.4,B/2),(L+0.4,B/2)],lw=1.0)
for x0 in (2.4,7.0): S.rect(x0,0.6,1.8,1.6,C['papier'],z=4)
S.rect(2.4,8.8,1.8,1.6,C['papier'],z=4)
S.rect(-2.2,9.0,3.6,3.6,C['holzd'],z=5); S.line([(-2.2,9.0),(1.4,12.6)],c=C['papier'],lw=0.5); S.line([(-2.2,12.6),(1.4,9.0)],c=C['papier'],lw=0.5)
S.txt(-0.4,13.4,'Rautenhelm',5)
S.txt(6.0,4.4,'Satteldach ~57°, First ca. 37 m',6)
lab('Dach','28–37 m · nicht öffentlich')

S.at(0,0)
S.north(95,50,219); S.scale(5,1.2)
S.txt(50,1.4,'Wände dunkel · Stein hell · Holz braun · Vitrinen hellblau gefüllt · Höhen ab Erdgeschoss, 1,0 m über dem Hof',7,C['t2'])
S.save('Burg_Detail_12_Wohnturm_5','ST-34 Burg D12 Wohnturm 5, Grundrisse 1:50, Entwurf, erzeugt von d12.py')
