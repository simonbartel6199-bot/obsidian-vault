# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d01.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
from lib import *
W,H=82,27
S=Sheet(W,H,'ST-34 Burg · D01 Torhaus mit Halsgraben und Zugbrücke · Grundrisse aller Geschosse, möbliert (Entwurf)')
def shell(upper=False):
    # Außenwände: Torwand W 1,8 · Ostwand 1,8 · Südwand 1,4 · Nordwand 2,4 (mit Mauertreppe)
    S.wall(0,0,1.8,16); S.wall(10.2,0,1.8,16); S.wall(1.8,0,8.4,1.4); S.wall(1.8,13.6,8.4,2.4)
def labels(t,sub):
    S.geschoss(t); S.txt(6,-1.2,t,12,bold=True); S.txt(6,-2.2,sub,8,C['t2'])
# ---------------- EG ----------------
S.at(12,5.5)
# Halsgraben 8 m, Burgweg
S.rect(-10,-1,10,18,C['gruen'],ec='none',z=1,a=0.6); S.txt(-5,3,'Halsgraben\n8 m breit, 5 m tief\nFarn und Moos',8,C['t2'])
S.rect(-8,9.6,8,4,C['holz'],z=3); [S.line([(-8+k*0.5,9.6),(-8+k*0.5,13.6)],lw=0.3,z=4) for k in range(1,16)]
S.txt(-4,14.3,'Zugbrücke 8 × 4 m, Eichenbohlen',8)
S.rect(12,9.6,2,4,C['stein'],ec='none',z=1); S.txt(13.2,8.9,'Burgweg →\nZwingertor',8,C['t2'])
shell()
S.wall(1.8,8.4,8.4,1.2)                       # Mittelwand Durchfahrt / Wachstube
S.raum('Durchfahrt',0,9.6,12,4,C['stein'],z=5.5,ec=None); S.txt(6,11.6,'Durchfahrt 4,0 × 12,0 m\nKreuzrippengewölbe, Großpflaster',8)
S.rect(-0.3,9.6,0.25,4,C['wand'],z=6)          # Zugbrückenblende-Kante
S.line([(1.1,9.6),(1.1,13.6)],c=C['rot'],lw=1.6,z=8); S.txt(1.1,14.3,'Fallgitter',7,C['rot'])
S.door(1.85,9.6,2.0,90,-1); S.door(1.85,13.6,2.0,-90,1)   # Torflügel (zweiflügelig)
S.line([(6,11.6)],lw=0)
S.rect(5.7,10.6,0.6,0.6,'none',ec=C['rot'],lw=0.8,z=8,rolle='hind',name='Mordloch'); S.txt(6,10.2,'Mordloch',6,C['rot'])
# Wachstube
S.raum('Torwächterstube',1.8,1.4,8.4,7.0,C['stein'],a=0.55); S.txt(6.0,6.4,'Torwächterstube 8,4 × 7,0 m',9,bold=True)
S.door(6.4,8.4,1.0,0,-1)                      # Tür Durchfahrt -> Wachstube, schlägt in die Stube auf (nicht in die Fahrbahn)
S.spiral(8.9,2.7,1.3,10); S.txt(8.9,4.4,'Wendeltreppe Ø 2,6',7)
S.hind('Kamin',1.8,3.6,0.6,1.8,C['holzd']); S.txt(2.9,4.5,'Kamin',7)      # Kamin aus Sandstein mit Wappen in der Torwand
S.mob('Tisch aus Eiche',3.6,4.0,2.4,0.9); S.mob('Bank',3.6,3.4,2.4,0.4); S.mob('Bank',3.6,5.1,2.4,0.4); S.txt(4.8,2.8,'Tisch und Bänke',7)
S.mob('Waffenrechen (Hellebarden, Spieße)',3.4,7.85,2.0,0.45,C['holzd'],hoch=True)   # an der Mittelwand, neben der Tür
S.mob('Truhe mit Eisenbeschlägen',2.0,6.6,1.2,0.6,C['holz']); S.txt(2.6,6.2,'Truhe',6)
S.txt(4.4,8.07,'Waffenrechen',6,C['papier'])
for x0 in (3.5,6.3): S.window(x0,0,1.0,1.4,True)    # Südfenster
S.window(10.2,5.0,1.0,1.8,False)                    # Ostfenster
S.window(0,5.6,0.4,1.8,False)                       # Scharte West
# Mauertreppe Nordwand
S.stairs(2.6,14.4,0.8,7.4,28,True); S.door(2.0,13.6,0.8,0,1); S.txt(6.4,15.6,'Mauertreppe 0,8 m, zweiter Rettungsweg',7,C['papier'])
# Scharwachttürmchen nur oben
labels('Erdgeschoss','0,0–6,0 m · Durchfahrt und Torwächterstube')
# ---------------- 1. OG ----------------
S.at(28,5.5)
shell()
S.raum('Windenstube',1.8,1.4,8.4,12.2,C['holz'],a=0.25); S.txt(6,7.6,'Windenstube 8,4 × 12,2 m',9,bold=True)
S.circ(4.1,10.2,1.2,'none',z=6); S.circ(4.1,13.0,1.2,'none',z=6); S.line([(4.1,9.0),(4.1,13.6)],lw=1.4,c=C['holzd']); S.txt(4.1,8.4,'Haspel der Zugbrücke',7)
S.mob('Haspel der Zugbrücke',2.9,9.0,2.4,4.4,zeichnen=False)     # Sinnbild: zwei Speichenräder Ø 2,4 m auf einer Welle; Aufstandsfläche
S.line([(2.9,10.2),(0.2,10.2)],c=C['t3'],lw=1.0,ls=':'); S.line([(2.9,13.0),(0.2,13.0)],c=C['t3'],lw=1.0,ls=':'); S.txt(0.9,8.9,'Ketten',6,C['papier'])
S.rect(0.9,9.6,0.4,4.0,'none',ec=C['rot'],lw=1.0,z=8)                  # Schlitz des Fallgitters in der Torwand, senkrecht über dem Fallgitter im EG (x 1,1)
S.circ(7.2,12.6,0.9,'none',z=6); S.line([(6.3,12.6),(8.1,12.6)],lw=0.8); S.txt(7.2,11.3,'Fallgitterwinde',7)
S.mob('Fallgitterwinde',6.3,11.7,1.8,1.8,zeichnen=False)                # Rad Ø 1,8 m, Aufstandsfläche
S.rect(5.7,10.6,0.6,0.6,'none',ec=C['rot'],lw=0.8,z=8,rolle='hind',name='Mordloch'); S.txt(6.0,10.0,'Mordloch, Gitter',6,C['rot'])
S.mob('Modell der Mechanik auf einem Tisch',4.0,3.2,3.0,1.6); S.txt(5.5,2.6,'Modell der Mechanik',7)
S.hind('Kamin',1.8,5.8,0.6,1.8,C['holzd']); S.txt(2.9,6.7,'Kamin',7)
S.spiral(8.9,2.7,1.3,40)
for x0 in (3.5,6.3): S.window(x0,0,1.0,1.4,True)
S.window(10.2,5.0,1.0,1.8,False); S.window(10.2,10.4,1.0,1.8,False)
S.stairs(2.6,14.4,0.8,7.4,26,True); S.txt(6.0,15.6,'Mauertreppe: Ankunft vom EG im Osten · Lauf zum 2. OG ab Westen',7,C['papier'])
S.door(9.4,13.6,0.8,0,1); S.door(2.0,13.6,0.8,0,1)
labels('1. Obergeschoss','6,0–10,5 m · Windenstube')
# ---------------- 2. OG ----------------
S.at(47,5.5)
shell()
S.raum('Wehrgeschoss',1.8,1.4,8.4,12.2,C['holz'],a=0.25); S.txt(6,8.4,'Wehrgeschoss 8,4 × 12,2 m',9,bold=True)
S.rect(-0.8,6.0,0.8,4.0,C['wand'],z=5); S.txt(-1.6,8.0,'Wurferker',7,rot=90)
for y0 in (6.2,7.8,9.4): S.rect(-0.75,y0,0.3,0.35,C['rot'],z=6)
S.circ(-0.6,-0.6,1.25,C['wand'],z=5); S.circ(-0.6,16.6,1.25,C['wand'],z=5); S.circ(-0.6,-0.6,0.8,C['stein'],z=6); S.circ(-0.6,16.6,0.8,C['stein'],z=6)
S.txt(-0.6,-2.3,'Scharwachttürmchen',7); S.txt(-0.6,18.4,'Scharwachttürmchen',7)
S.poly([(2.045,1.5),(1.555,2.0),(-0.845,-0.35),(-0.355,-0.85)],C['stein'],z=5.5,ec='none')   # Gang in der Mauer zum südlichen Türmchen
S.poly([(2.045,13.5),(1.555,13.0),(-0.845,16.35),(-0.355,16.85)],C['stein'],z=5.5,ec='none') # zum nördlichen Türmchen
S.door(1.8,1.4,0.7,90,-1); S.door(1.8,13.6,0.7,-90,1)   # Türen in die Scharwachttürmchen, an der Innenseite der Mauer
for y0 in (3.0,12.0): S.window(0,y0,0.4,1.8,False)
S.window(10.2,4.4,1.0,1.8,False); S.window(10.2,9.8,1.0,1.8,False)
for x0 in (4.0,7.0): S.window(x0,0,0.6,1.4,True)
S.mob('Vitrinen: Waffen und Rüstungen',3.0,10.4,4.0,0.6,hoch=True); S.txt(5,10.0,'Vitrinen: Waffen und Rüstungen',7)
S.mob('Vitrine',3.0,4.0,0.8,3.0,hoch=True); S.mob('Vitrine',7.4,4.0,0.8,3.0,hoch=True)
S.mob('Modell der Belagerung',4.6,4.8,2.0,1.4); S.txt(5.6,4.3,'Modell der Belagerung',7)
S.spiral(8.9,2.7,1.3,70)
S.rect(5.0,12.4,1.2,0.9,'none',ec=C['t3'],lw=0.8,z=6,rolle='hind',name='Leiter zur Luke'); S.txt(7.6,12.8,'Luke zum Dachboden',6,C['t2'])
S.stairs(2.6,14.4,0.8,7.4,26,True,arrow=False); S.txt(6.4,15.6,'Mauertreppe ↓ 1. OG, Ankunft im Osten',7,C['papier']); S.door(9.4,13.6,0.8,0,1)
labels('2. Obergeschoss','10,5–15,0 m · Wehrgeschoss mit Wurferker')
# ---------------- Dach ----------------
S.at(66,5.5)
S.poly([(0,0),(12,0),(12,16),(0,16)],C['holzd'],a=0.35,z=2)
S.line([(0,0),(6,6),(6,10),(0,16)],lw=0.8); S.line([(12,0),(6,6)],lw=0.8); S.line([(12,16),(6,10)],lw=0.8)
S.txt(9,8,'Walmdach\nSchiefer, ~53°\nFirst 23 m',8)
S.rect(1.6,6.6,1.2,1.0,C['papier'],z=6); S.rect(9.2,8.6,1.2,1.0,C['papier'],z=6); S.txt(2.2,5.8,'Spitzgaube',6); S.txt(9.8,10.2,'Spitzgaube',6)
S.circ(-0.6,-0.6,1.25,C['holzd'],z=5); S.circ(-0.6,16.6,1.25,C['holzd'],z=5)
labels('Dach','15,0–23,0 m · Dachboden, nicht öffentlich')
# Nordpfeil, Maßstab, Legende
S.north(78.5,22.5,104); S.scale(12,1.0)
S.txt(30,1.1,'Lokale Achse: Durchfahrt in Fahrtrichtung zum Zwingertor (nach rechts) · Rot: Wehrtechnik · Fallgitter, Mordloch',8,C['t2'],ha='left')
S.save('Burg_Detail_01_Torhaus','ST-34 Burg, D01 Torhaus, Grundrisse EG, 1. OG, 2. OG, Dach, möbliert, 1:50, 1 m = 30 px (Entwurf). Palette Leitfaden Pläne.')
