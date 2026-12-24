# ST-34 Burg · Plan-Skript. Aufruf im Ordner Plaene/Burg/Skripte: python3 d04.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# Prüfung nach Leitfaden Pläne 9: python3 d04.py --pruefen
# Grundlage: Bauwerksbuch Burg, Abschnitt 3.5 Burgschenke. Koordinaten lokal (vor der Spiegelung): x 0–32, y 0–12,
# y = 0 zur inneren Mauer (Südosten), y = 12 zum Vorburghof (Nordwesten); x = 0 am Nordostgiebel (im Plan rechts).
from lib import *
W,H=88,46
S=MSheet(W,H,'ST-34 Burg · D04 Burgschenke · Grundrisse aller Geschosse, möbliert (Entwurf)')
def lab(t,sub,x=16): S.geschoss(t); S.txt(x,-1.4,t,12,bold=True); S.txt(x,-2.4,sub,8,C['t2'])
def outer(t=1.0):
    S.wall(0,0,32,t); S.wall(0,12-t,32,t); S.wall(0,0,t,12); S.wall(32-t,0,t,12)
def table(name,x,y,unten=True,oben=True,l=2.2):
    """Tafel 2,2 × 0,9 m aus Eiche, Bänke 0,35 m mit 0,2 m Abstand unten (y−) und oben (y+)"""
    S.mob(name,x,y,l,0.9,C['holz'])
    if unten: S.mob(name+', Bank',x,y-0.55,l,0.35,C['holzd'])
    if oben: S.mob(name+', Bank',x,y+1.1,l,0.35,C['holzd'])
# ---------- Keller ----------
S.at(8,29,32)
outer(1.2)
S.raum('Gewölbekeller, Weinkeller und Kellerstube',1.2,1.2,18.8,9.6,C['stein'],a=0.6); S.txt(10,10,'Gewölbekeller 18,8 × 9,6 m · Weinkeller und Kellerstube',9,bold=True)
for x0 in (6.6,13.4): S.circ(x0,6,0.4,C['wand'],z=6)                     # zwei Säulen aus Sandstein (Kreuzgratgewölbe, sechs Joche)
for k in range(6): S.mob(f'Lagerfass {k+1}',1.6,1.5+k*1.05,1.6,1.0,C['holzd'],hoch=True)   # sechs Lagerfässer an der Nordostwand, Ø 1 m; vor dem Kellerhals frei
S.txt(2.4,8.4,'Fässer',6,C['t2'])
table('Tafel 1',8.0,3.0); table('Tafel 2',11.6,3.0); table('Tafel 3',8.0,7.2); table('Tafel 4',11.6,7.2)   # vier Tafeln mit Bänken für Weinproben, ca. 40 Plätze
S.wall(20,1.2,0.8,9.6)
S.raum('Treppe',20.8,1.2,3,9.6,C['stein'],a=0.4); S.stairs(20.7,4.1,1.2,5.4,20,False); S.txt(22.6,3.4,'Treppe ↑ EG',7)
S.door(20,2.9,1.0,90,1)                   # Gewölbekeller ↔ Treppe, neben dem Treppenfuß, schlägt in den Keller auf
S.raum('Kühlräume',24.6,1.2,6.2,4.6,C['papier']); S.txt(26.2,3.5,'Kühlräume\n(modern)',7)
S.mob('Kühlzelle Küche',27.8,1.4,2.8,2.0,C['papier'],hoch=True); S.mob('Kühlzelle Schank',27.8,3.6,2.8,2.0,C['papier'],hoch=True)
S.wall(23.8,1.2,0.8,9.6); S.wall(24.6,5.8,6.2,0.4)
S.raum('Lager und Technik',24.6,6.2,6.2,4.6,C['stein'],a=0.4); S.txt(26.6,8.0,'Lager, Technik\n(modern)',7)
S.mob('Heizung und Wasseranschluss',29.4,6.5,1.2,1.6,C['papier'],hoch=True); S.mob('Regale',25.2,10.25,4.6,0.5,C['holzd'],hoch=True)
S.door(23.8,8.0,1.0,90,-1); S.door(23.8,3.0,1.0,90,-1)   # Treppe → Lager und Technik, Treppe → Kühlräume
S.raum('Kellerhals',-3.0,8.0,3.0,1.6,C['stein']); S.stairs(-3.0,8.0,1.6,3.0,9,True); S.txt(-1.5,10.3,'Kellerhals',7)
S.door(0,8.0,1.4,90,-1)                   # Kellerhals → Gewölbekeller, Anlieferung der Fässer, zweiter Rettungsweg
lab('Keller','−3,5–0 m · Kreuzgratgewölbe auf zwei Säulen')
# ---------- EG ----------
S.at(52,29,32)
outer()
S.raum('Gaststube',1,1,19,10,C['stein'],a=0.45); S.txt(10.5,10.15,'Gaststube 19 × 10 m · ca. 120 Plätze',8,bold=True)
S.hind('Kamin',0.4,4.2,0.8,3.6,C['holzd']); S.txt(2.4,6.0,'Kamin',7)           # Kamin aus Sandstein am Nordostgiebel
for x0 in (7.0,13.5): S.circ(x0,6.0,0.3,C['holzd'],z=6,rolle='hind',name='Eichensäule')   # zwei Eichensäulen unter dem Unterzug
S.mob('Wandbank',1.2,1.0,15.8,0.45,C['holzd'])                                  # Sitzbank der Vertäfelung, Seite zur Mauer
S.mob('Wandbank',1.2,10.55,13.6,0.45,C['holzd']); S.mob('Wandbank',16.4,10.55,2.1,0.45,C['holzd'])   # Seite zum Vorburghof, Lücke am Eingang
for x0 in (3.2,6.6,10.0,13.4): table('Tafel',x0,1.6,unten=False)              # Reihe an der Mauer, Wandseite sitzt auf der Wandbank
for x0 in (8.2,10.8,13.9): table('Tafel',x0,5.2)                                # Mittelreihe zwischen den Säulen, vor dem Kamin frei
for x0 in (3.2,6.6,10.0,13.4): table('Tafel',x0,8.3)                            # Reihe zum Vorburghof
S.mob('Schank',17.0,1.6,0.8,7.0,C['holzd']); S.txt(18.6,5.0,'Schank',7,rot=90)   # Tresen aus Eiche längs der Flurwand
S.mob('Buffet mit Borden für die Zinnkrüge',19.4,3.0,0.6,2.0,C['holz'],hoch=True)
S.wall(20,1,0.5,10); S.door(20,10.6,1.0,-90,1); S.door(20,1.2,1.0,90,-1)      # Gaststube ↔ Flur, beide außerhalb des Treppenlaufs
S.raum('Flur und Treppe',20.5,1,3,10,C['stein'],a=0.35); S.stairs(20.7,3.0,1.2,6.5,24,False); S.txt(21.3,2.4,'↑ OG, darunter ↓ Keller',6)
S.mob('Garderobe',23.1,4.4,0.4,1.4,C['holzd'],hoch=True)
S.door(14.8,12-1,1.6,0,1); S.txt(15.6,12.6,'Eingang vom Vorburghof',7,C['t2'])   # Portal, zweiflügelig, schlägt nach außen auf
S.wall(23.5,1,0.3,10); S.wall(23.8,6.0,7.2,0.3)
S.raum('Küche',23.8,1,7.2,5,C['papier']); S.txt(27.0,5.3,'Küche (modern)',8)
S.mob('Spültheke und Arbeitszeile',24.2,1.2,6.4,0.7,'none'); S.mob('Herdzeile mit Abzug',29.8,3.4,0.8,2.2,'none')
S.mob('Herdblock',25.4,3.0,2.4,1.2,'none')
S.raum('Vorraum',23.8,6.3,7.2,1.3,C['stein'],a=0.4); S.txt(27.4,6.95,'Vorraum',6)
S.wall(23.8,7.6,7.2,0.25); S.wall(27.2,7.85,0.3,3.15)
S.raum('WC Damen',23.8,7.85,3.4,3.15,C['papier']); S.raum('WC Herren und barrierefrei',27.5,7.85,3.5,3.15,C['papier'])
S.txt(25.5,9.6,'WC Damen',7); S.txt(29.2,9.6,'WC Herren\nund barrierefrei',6)
S.door(23.5,3.0,0.9,90,-1); S.door(23.5,6.4,1.0,90,-1)                          # Flur → Küche, Flur → Vorraum
S.door(24.6,7.6,0.9,0,1); S.door(28.4,7.6,0.9,0,1)                              # Vorraum → WC Damen, Vorraum → WC Herren
S.door(31.0,2.0,1.2,90,-1); S.txt(33.6,2.6,'Lieferung',7,C['t2'])               # Lieferung am Südwestgiebel, schlägt nach außen auf
for x0 in (3,7,11): S.window(x0,11,1.4,1.0,True)                                # drei Kreuzstockfenster zum Vorburghof
for x0 in (3,7,11,15): S.window(x0,0,1.4,1.0,True)                              # vier zur inneren Mauer
S.raum('Terrasse',32,6.4,6,5.6,C['stein'],a=0.6,z=1); S.txt(35,11.6,'Terrasse unter den Kastanien',7)
for y0 in (7.1,9.7):                                                             # Tische und Bänke aus Eiche, neben dem Fuß der Außentreppe
    table('Terrasse, Tisch',33.55,y0); table('Terrasse, Tisch',35.75,y0)
lab('Erdgeschoss','0–4,2 m · Gaststube, Küche, Toiletten')
# ---------- OG ----------
S.at(8,6,32)
S.rect(0,0,32,12,C['holz'],z=1,a=0.15)
outer(0.35)
S.raum_poly('Saal der Schenke',[(0.35,0.35),(20,0.35),(20,11.65),(12,11.65),(12,12.9),(8,12.9),(8,11.65),(0.35,11.65)])   # mit Erker
S.rect(0.35,0.35,19.65,11.3,C['holz'],z=2,a=0.25,ec='none'); S.txt(10,10.8,'Saal der Schenke 19,6 × 11,3 m · Feste bis 80 Gäste',9,bold=True)
for k,y0 in enumerate((3.0,6.4)):
    S.mob(f'Festtafel {k+1}',3,y0,13,1.0,C['holz'])                             # zwei lange Tafeln, je ca. 40 Plätze
    S.mob(f'Festtafel {k+1}, Stühle',3,y0-0.55,13,0.5,C['holzd'],a=0.5); S.mob(f'Festtafel {k+1}, Stühle',3,y0+1.05,13,0.5,C['holzd'],a=0.5)
S.txt(9.5,5.25,'Tafel',7)
S.hind('Kachelofen',0.35,9.0,2.4,1.6,C['rot'],a=0.6); S.txt(1.6,8.4,'Kachelofen',6)   # grün glasiert, in der Nordecke
S.mob('Ofenbank',2.75,9.0,0.45,1.6,C['holzd'])
S.wall(20,0.35,0.3,11.3); S.raum('Flur und Treppe',20.3,0.35,3.2,11.3,C['stein'],a=0.35); S.stairs(20.7,3.0,1.2,6.5,24,False,arrow=False)
S.hind('Leiter zum Dachboden',22.7,0.6,0.6,1.2,C['holzd']); S.txt(22.0,1.2,'Leiter ↑',6)
S.door(20,10.6,1.0,-90,1)                                                       # Saal ↔ Flur, außerhalb des Treppenlaufs
S.wall(23.5,0.35,0.3,11.3)
S.raum('Büro des Wirts',23.8,0.35,7.85,5.5,C['papier']); S.txt(27.6,4.9,'Büro des Wirts',7)
S.mob('Schreibtisch aus Eiche',26.6,1.8,1.8,0.9,C['holz']); S.mob('Truhe',24.2,0.5,1.2,0.5,C['holzd'])
S.mob('Wandschrank (Telefon, Rechner)',31.05,1.4,0.6,1.6,C['holzd'],hoch=True)
S.raum('Personal: Umkleide, Pausenraum',23.8,6.2,7.85,5.45,C['papier']); S.txt(27.6,8.6,'Personal: Umkleide, Pausenraum',7)
S.wall(23.8,5.85,7.85,0.35)
S.door(23.5,3.0,0.9,90,-1); S.door(23.5,9.4,0.9,90,-1)                          # Flur → Büro, Flur → Personal
S.door(31.65,9.0,1.2,90,1); S.rect(31.8,6.4,1.6,5.0,C['holzd'],z=3,a=0.8); S.stairs(32.0,6.6,1.2,4.6,14,False); S.txt(35.4,9.0,'Außentreppe\nzur Terrasse,\nzweiter\nRettungsweg',7)
for x0 in (1.0,3.6,6.2,13.0,15.6,18.2): S.window(x0,11.65,1.4,0.35,True)       # sechs Fenster zum Vorburghof, neben dem Erker
for x0 in (2,5,8,11,14,17): S.window(x0,0,1.4,0.35,True)                        # sechs Fenster zur Mauer
S.rect(8.0,12.0,4.0,0.9,C['holz'],z=6); S.rect(8.0,11.65,4.0,0.35,C['holz'],z=6,ec='none'); S.txt(10,13.4,'Erker zum Vorburghof',7)
S.mob('Sitzbank im Erker',8.1,12.4,3.8,0.45,C['holzd'],z=7)
for x0 in (8.3,9.5,10.7): S.window(x0,12.75,1.0,0.15,True)                     # drei Erkerfenster mit Wappenscheiben
lab('Obergeschoss (Fachwerk)','4,2–8,0 m · Saal, Büro, Personal')
# ---------- Dach ----------
S.at(52,6,32)
S.poly([(0,0),(32,0),(32,12),(0,12)],C['holzd'],a=0.35,z=2); S.line([(0,6),(32,6)],lw=0.9)
for x0 in (5,13,21): S.rect(x0,8.0,2.0,1.6,C['papier'],z=6); S.rect(x0,2.4,2.0,1.6,C['papier'],z=6)   # sechs Schleppgauben, je drei
S.txt(16,6.6,'Satteldach, Moselschiefer, ~49°, First 15 m',8); S.txt(16,10.6,'Schleppgauben',7)
lab('Dach','8–15 m · Dachboden, Lager')
S.at(52,6); S.north(85,42,31); S.scale(52,1.0)
S.txt(3,1.1,'Lokale Achse: Langseite nach Nordnordosten (rechts), Vorburghof oben (Nordwesten)',8,C['t2'],ha='left')
S.save('Burg_Detail_04_Burgschenke','ST-34 Burg, D04 Burgschenke, Keller, EG, OG, Dach, möbliert, 1:50, 1 m = 30 px (Entwurf). Palette Leitfaden Pläne.')
