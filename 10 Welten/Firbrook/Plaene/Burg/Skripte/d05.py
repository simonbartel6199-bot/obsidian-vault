# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d05.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
from lib import *
W,H=62,46
S=Sheet(W,H,'ST-34 Burg · D05 Museumskasse · Grundrisse aller Geschosse, möbliert (Entwurf)')
def lab(t,sub,x=11): S.geschoss(t); S.txt(x,-1.8,t,12,bold=True); S.txt(x,-2.8,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
# ---------- Erdgeschoss ----------
S.at(5,26)
S.wall(0,0,22,1); S.wall(0,10,22,1); S.wall(0,0,1,11); S.wall(21,0,1,11)
# Laube mit drei Spitzbögen zum Vorburghof
for x0 in (9.4,13.6,17.8): opening(x0,0,3.2,1); S.line([(x0,0.5),(x0+3.2,0.5)],lw=0.4,ls=':')
for x0 in (9,13,17):
    S.line([(x0,1),(x0+4,4)],lw=0.5,ls='--'); S.line([(x0,4),(x0+4,1)],lw=0.5,ls='--')
S.raum('Laube',9,1,12,3,C['stein'],a=0.5); S.txt(15,2.0,'Laube · drei Joche Kreuzrippengewölbe · 12 × 3 m',8,bold=True)
S.mob('Bank aus Eiche',9.4,3.45,4.2,0.45,C['holzd']); S.mob('Bank aus Eiche',16.4,3.45,4.2,0.45,C['holzd'])   # zwei Bänke an der Rückwand
S.wall(9,4,12,0.6); opening(14.2,4,1.6,0.6); S.door(14.2,4.6,0.8,0,1); S.door(15.8,4.6,0.8,180,-1)
# Laden
S.wall(8.4,1,0.6,9); S.raum('Laden',1,1,7.4,9,C['stein'],a=0.35); S.txt(4.4,6.8,'Laden 7,4 × 9,0 m',9,bold=True)
opening(3.5,0,1.5,1); S.door(3.5,1,1.5,0,1)
opening(8.4,7.0,0.6,1.0); S.door(9.0,7.0,1.0,90,1)
S.mob('Wandschrank aus Eiche (Regal)',1.1,1.6,0.5,2.4,hoch=True); S.mob('Wandschrank aus Eiche (Regal)',1.1,6.6,0.5,2.7,hoch=True); S.txt(2.0,7.9,'Wandschrank',6,rot=90)   # neben dem Giebelfenster
S.mob('Wandschrank aus Eiche (Regal)',5.1,9.4,2.9,0.5,hoch=True)              # an der Mauerseite, neben dem Fenster
S.mob('Truhe (Auslage)',2.6,3.0,1.6,0.8,C['holzd']); S.mob('Truhe (Auslage)',2.6,5.0,1.6,0.8,C['holzd']); S.txt(3.4,4.4,'Truhen',6)
S.mob('Vitrine aus Eiche',5.6,2.2,1.8,0.8,C['papier'],hoch=True); S.txt(6.5,3.4,'Vitrine',6)
S.mob('Zahltisch',6.0,7.8,1.9,0.8); S.txt(6.9,7.2,'Zahltisch',6)
S.window(1.6,0,1.4,1.0); S.window(5.8,0,1.4,1.0); S.window(3.0,10,1.4,1.0); S.window(0,4.6,1.4,1.0,False)
# Kassenhalle
S.rect(9,4.6,12,5.4,C['holz'],z=2,a=0.18,ec='none'); S.raum_poly('Kassenhalle',[(9,4.6),(18.25,4.6),(18.25,7.75),(21,7.75),(21,10),(9,10)]); S.txt(16.2,8.1,'Kassenhalle 12 × 5,4 m',8,bold=True)
S.mob('Kassentresen',10.4,5.9,0.8,2.7,C['holzd'])   # beidseits Durchgang zum Laden; S.txt(10.0,7.0,'Kasse',6,rot=90)
S.mob('Modell der Burg auf einem Tisch',12.8,5.8,3.0,1.6); S.txt(14.3,6.6,'Burgmodell',6,C['papier'])
S.mob('Schließfächer im Wandschrank',9.2,9.4,3.4,0.6,hoch=True); S.txt(10.9,8.9,'Schließfächer',6)
S.stairs(13.0,8.8,1.2,6.2,23,True); S.txt(20.0,9.5,'↑ OG',6)
S.wall(18.25,4.6,0.15,3.0); S.wall(18.25,7.6,2.75,0.15); S.raum('WC, barrierefrei',18.4,4.6,2.6,3.0,C['papier']); S.txt(19.7,6.6,'WC\nbarrierefrei',6)
S.door(18.25,5.0,0.9,90,-1)
opening(21,8.2,1,1.0); S.door(21,8.2,1.0,90,-1); S.txt(24.6,8.7,'Ausgang zur Kernburg',6,C['t2'])
S.window(15.6,10,1.4,1.0)
S.rect(22.2,1.4,1.2,6.2,'none',ec=C['t3'],z=3); S.txt(24.6,4.4,'Außentreppe\ndarüber',6,C['t2'])
S.txt(15,-0.6,'Vorburghof',7,C['t2'])
lab('Erdgeschoss','0–4,0 m · Laube, Kassenhalle, Laden')
# ---------- Obergeschoss ----------
S.at(33,26)
S.wall(0,0,22,0.9); S.wall(0,10.1,22,0.9); S.wall(0,0,0.9,11); S.wall(21.1,0,0.9,11)
S.raum('Flur',9.5,7.4,11.6,2.7,C['stein'],a=0.35); S.txt(12.2,8.0,'Flur',7)
S.stairs(13.0,8.8,1.2,6.2,23,True,arrow=False)
S.rect(9.8,9.2,1.6,0.8,'none',ec=C['t3'],z=6,rolle='hind',name='Bodenluke mit Stiege'); S.txt(10.6,9.6,'Bodenluke',5)   # Stiege zum Dachboden, abseits der Türen
S.wall(9.35,0.9,0.15,9.2); S.wall(9.5,7.25,11.6,0.15); S.wall(14.4,0.9,0.15,6.35)
S.raum('Lager und Archiv',0.9,0.9,8.45,9.2,C['papier']); S.txt(5.1,9.4,'Lager und Archiv',8,bold=True)
for y0 in (2.0,4.2,6.4): S.mob('Regalreihe aus Eiche',1.8,y0,6.6,0.6,hoch=True)   # drei Regalreihen
S.door(9.5,7.8,0.9,90,1)
S.raum('Büro der Museumsleitung',9.5,0.9,4.9,6.35,C['holz'],a=0.15); S.txt(12.2,5.0,'Büro der\nMuseumsleitung',7,bold=True)
S.mob('Schreibtisch aus Eiche',10.6,3.0,1.8,0.8); S.mob('Wandschrank (Rechner, Telefon)',9.6,1.4,0.6,4.4,C['holzd'],hoch=True); S.mob('Truhe',12.9,1.1,1.2,0.5,C['holzd'])
S.door(11.5,7.25,0.9,0,-1)
S.raum('Führerstube',14.55,0.9,6.55,6.35,C['holz'],a=0.25); S.txt(17.4,4.7,'Führerstube',8,bold=True)
S.mob('Tafel aus Eiche',15.6,2.4,3.0,1.0); S.mob('Bank',15.6,1.8,3.0,0.4,C['holzd']); S.mob('Bank',15.6,3.6,3.0,0.4,C['holzd'])
S.hind('Kachelofen',19.6,5.6,1.5,1.6,C['rot'],a=0.6); S.txt(20.3,5.2,'Kachelofen',5)
S.mob('Truhe mit den Gewändern',17.2,6.4,2.2,0.7,C['holzd']); S.txt(18.3,5.9,'Kostümtruhe',5)
S.door(16.0,7.25,0.9,0,-1)
opening(21.1,8.0,0.9,1.0); S.door(21.1,8.0,1.0,90,-1)
S.rect(22.0,7.6,1.6,1.8,C['holzd'],z=3,a=0.8); S.stairs(22.2,1.4,1.2,6.2,23,False); S.txt(25.6,4.6,'Außentreppe\naus Eiche ↓,\nzweiter\nRettungsweg',6)
for x0 in (2.5,6.0,11.2,16.0,19.0): S.window(x0,0,1.4,0.9)
for x0 in (3.0,7.0,16.0): S.window(x0,10.1,1.4,0.9)
S.window(0,4.6,1.4,0.9,False)
lab('Obergeschoss','4,0–7,0 m · Büro, Führerstube, Lager')
# ---------- Dach ----------
S.at(5,5)
S.poly([(0,0),(22,0),(22,11),(0,11)],C['holzd'],a=0.35,z=2); S.line([(0,5.5),(22,5.5)],lw=0.9)
for x0 in (5,15): S.rect(x0,1.6,2.0,1.6,C['papier'],z=6); S.rect(x0,7.8,2.0,1.6,C['papier'],z=6)
S.rect(-0.3,0,0.3,11,C['holz'],z=6); S.rect(22,0,0.3,11,C['holz'],z=6)
S.txt(11,6.1,'Satteldach, Moselschiefer, ~47°, First 13 m',8); S.txt(11,4.0,'Schleppgauben',7)
S.txt(-1.4,5.5,'Fachwerkgiebel',7,rot=90); S.txt(23.4,5.5,'Fachwerkgiebel',7,rot=90)
lab('Dach','7–13 m · Dachboden, Lager')
S.at(0,0)
S.north(57,40,63); S.scale(33,6.0)
S.txt(33,9.0,'Lokale Achse: Langseite nach Ostnordosten (rechts), Vorburghof unten (Südsüdosten)',8,C['t2'],ha='left')
S.save('Burg_Detail_05_Museumskasse','ST-34 Burg, D05 Museumskasse, EG, OG, Dach, möbliert, 1:50, 1 m = 30 px (Entwurf). Palette Leitfaden Pläne.')
