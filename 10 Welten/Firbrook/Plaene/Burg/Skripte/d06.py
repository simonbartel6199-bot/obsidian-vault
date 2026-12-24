# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d06.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
from lib import *
W,H=56,40
S=Sheet(W,H,'ST-34 Burg · D06 Marstall · Grundrisse aller Geschosse, möbliert (Entwurf)')
def lab(t,sub,x=8): S.geschoss(t); S.txt(x,-1.8,t,12,bold=True); S.txt(x,-2.8,sub,8,C['t2'])
def opening(x,y,w,h): S.rect(x,y,w,h,C['papier'],ec='none',z=5.6)
# ---------- Erdgeschoss: Stall ----------
S.at(5,22)
S.wall(0,0,16,1); S.wall(0,10,16,1); S.wall(0,0,1,11); S.wall(15,0,1,11)
S.rect(1,1,14,9,C['stein'],z=2,a=0.45,ec='none'); S.raum('Stall',1,1,14,5.5); S.txt(8.0,5.0,'Stall 14 × 9 m · Kreuzgewölbe in sechs Jochen',8,bold=True)
xs=[1,5.67,10.33,15]; ys=[1,5.5,10]
for i in range(3):
    for j in range(2):
        S.line([(xs[i],ys[j]),(xs[i+1],ys[j+1])],lw=0.5,ls='--'); S.line([(xs[i],ys[j+1]),(xs[i+1],ys[j])],lw=0.5,ls='--')
for x0 in (5.67,10.33): S.circ(x0,5.5,0.35,C['wand'],z=6)
# Boxen
S.rect(4.5,6.5,10.5,0.15,C['holzd'],z=6,rolle='waende')                # Bohlenwand der Boxen zur Stallgasse
for x0 in (8.0,11.5): S.rect(x0,6.5,0.15,3.5,C['holzd'],z=6,rolle='waende')
S.rect(4.4,6.5,0.15,3.5,C['holzd'],z=6,rolle='waende')
for k,(x0,x1) in enumerate(((4.55,8.0),(8.15,11.5),(11.65,15.0))): S.raum(f'Box {k+1}',x0,6.65,x1-x0,3.35)   # je ca. 3,5 × 3,5 m, Boxtür als Lücke
S.raum('Sattel- und Geschirrkammer',1,6.65,3.4,3.35)
for k,x0 in enumerate((4.5,8.0,11.5)):
    S.rect(x0+1.0,6.5,1.4,0.15,C['papier'],ec='none',z=6.5); S.mob('Krippe aus Sandstein',x0+0.4,9.3,1.4,0.6,C['stein'],z=6)
    S.txt(x0+1.75 if k<2 else 14.1,8.1,['Box 1','Box 2','Box 3\nHolzpferd im\nPrunkgeschirr'][k],7 if k<2 else 6)
S.txt(9.75,9.65,'Krippen aus Sandstein',5)
S.mob('Holzpferd im Prunkgeschirr',12.25,7.0,0.7,2.2,C['holz'],z=6)   # lebensgroß, Kopf zur Krippe
# Sattelkammer mit Stiege
S.txt(2.9,9.2,'Sattel- und\nGeschirrkammer',6,bold=True)
S.rect(1,6.5,3.4,0.15,C['holzd'],z=6,rolle='waende'); opening(2.0,6.5,0.9,0.15); S.door(2.0,6.5,0.9,0,-1)
S.stairs(1.1,7.4,0.9,2.6,24,False); S.txt(3.0,7.0,'Stiege ↑ Heuboden',5)   # 24 Stufen von 20 cm, steil (Simon 24.12.2026: mehr Stufen)   # Antritt im Süden mit 0,75 m Podest vor der Tür
S.mob('Sattelböcke',3.6,7.8,0.6,2.0,C['holz'],z=6)
# Tränke
S.mob('Tränke aus Sandstein',1.0,4.2,0.7,2.2,C['stein'],z=6); S.txt(2.6,5.3,'Tränke',6)   # Weg von der Pforte bleibt frei
# Schlitten und Wagen
S.mob('Prunkschlitten',2.2,1.6,3.4,1.5,C['rot'],a=0.7,z=6); S.txt(3.9,2.35,'Prunkschlitten',6,C['papier'])
S.mob('Reisewagen aus Eiche',6.2,1.6,4.6,1.9,C['holz'],z=6); S.txt(8.5,2.55,'Reisewagen',7,C['papier'])
# Tor und Pforte
opening(11.6,0,3.0,1); S.door(11.6,1,1.5,0,1); S.door(14.6,1,1.5,180,-1); S.txt(13.1,-0.6,'Stalltor zum Vorburghof',7,C['t2'])
opening(0,2.0,1,1.0); S.door(0,2.0,1.0,90,1); S.txt(-1.6,2.5,'Pforte',6,C['t2'])
for x0 in (2.6,7.2): S.window(x0,0,1.2,1.0)
for x0 in (5.6,9.1,12.6): S.window(x0,10,1.2,1.0)
S.window(15,4.0,1.2,1.0,False)
lab('Erdgeschoss','0–4,8 m · Stall, Sattelkammer')
# ---------- Heuboden ----------
S.at(31,22)
S.wall(0,0,16,0.8); S.wall(0,10.2,16,0.8); S.wall(0,0,0.8,11); S.wall(15.2,0,0.8,11)
S.raum('Heuboden',0.8,0.8,14.4,9.4,C['holz'],a=0.2); S.txt(8,6.2,'Heuboden 14,4 × 9,4 m',8,bold=True)
S.stairs(1.1,7.4,0.9,2.6,24,False,arrow=False); S.txt(3.0,7.0,'Stiege',5)
for x0 in (4.0,8.0,12.0): S.hind('Stuhlsäule',x0-0.15,5.35,0.3,0.3,C['holzd'])   # drei Stuhlsäulen des Dachstuhls
S.mob('Stroh und Heu',4.6,7.0,4.6,2.8,C['gruen'],a=0.35,z=3,hoch=True); S.txt(6.9,8.4,'Stroh und Heu',6)
S.mob('Geschirr und Schmuck der Schlittenzüge',9.8,7.0,5.0,2.8,C['holzd'],a=0.25,z=3,hoch=True); S.txt(12.3,8.4,'Geschirr der\nSchlittenzüge',6)
opening(12.4,0,1.4,0.8); S.rect(12.6,0.9,1.0,1.2,'none',ec=C['t3'],z=6,rolle='hind',name='Aufzugsluke'); S.txt(13.1,2.6,'Aufzugsluke\nmit Kranbalken',6)
S.txt(13.1,-0.6,'zweiter Rettungsweg über die Luke (anleiterbar)',6,C['t2'])
S.window(0,4.6,1.2,0.8,False); S.window(15.2,4.6,1.2,0.8,False)
lab('Heuboden','4,8–7,0 m (Kniestock), Dach bis 13 m')
# ---------- Dach ----------
S.at(5,4)
S.poly([(0,0),(16,0),(16,11),(0,11)],C['holzd'],a=0.35,z=2); S.line([(0,5.5),(16,5.5)],lw=0.9)
S.rect(11.9,0,2.4,2.8,C['holz'],z=6); S.txt(13.1,3.4,'Aufzugsgaube',6)
S.rect(3,7.8,1.6,1.4,C['papier'],z=6); S.rect(9,7.8,1.6,1.4,C['papier'],z=6); S.txt(6.8,8.5,'Schleppgauben',6)
S.txt(8,6.1,'Satteldach, Moselschiefer, ~47°, First 13 m',8)
lab('Dach','7–13 m')
S.at(0,0)
S.north(52,35,117); S.scale(31,6.0)
S.txt(31,9.0,'Lokale Achse: Langseite nach Ostsüdosten (rechts), Vorburghof unten (Südsüdwesten)',8,C['t2'],ha='left')
S.save('Burg_Detail_06_Marstall','ST-34 Burg, D06 Marstall, EG, Heuboden, Dach, möbliert, 1:50, 1 m = 30 px (Entwurf). Palette Leitfaden Pläne.')
