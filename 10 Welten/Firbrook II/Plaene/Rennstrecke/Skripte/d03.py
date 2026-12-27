# ST-44 Rennstrecke · Plan-Skript. Aufruf im Ordner Plaene/Rennstrecke/Skripte: python3 d03.py (braucht lib.py); schreibt SVG und PNG in denselben Ordner.
# D03 Tribünen: Haupttribüne E, Block 4 mit Halle (1 : 50) und Rangebene (1 : 100), Halle unter Block 1 und 2 mit dem Museum der Strecke (1 : 100),
# Querschnitt Haupttribüne mit Treppenturm (1 : 100), Querschnitte der Tribünen F, J, K und des Zuschauerhangs L (1 : 200).
# In allen Grundrissen liegt die Strecke unten, die Rückseite mit dem Weg oben; Block 1 im Norden links.
from lib import *
from matplotlib.patches import Rectangle as Rct
W,H=124,80
S=Sheet(W,H,'ST-44 Rennstrecke · D03 Tribünen und Zuschauerhang')
CREME='#f3ecd8'; ELF='#e6dcc0'; GRUEN='#2f5d46'; ROT='#b3202a'; MESS='#b8913a'; GRAU='#c9c1a8'; TERR='#ebe5d6'; KUPF='#b87333'; NUSS='#7a4a2a'
def head(x,y,t,sub=None):
    S.txt(x,y,t,11,ha='left',bold=True)
    if sub: S.txt(x,y-0.9,sub,7,C['t2'],ha='left')
def lab(x,y,t,s=8): S.txt(x,y,t,s,bold=True)
def sub(x,y,t,s=6): S.txt(x,y,t,s,C['t2'])
def iw(x,y,w,h): S.rect(x,y,w,h,C['wand'],lw=0.3,z=5)
def bar(x,y,f,lab_):
    for k in range(5): S.ax.add_patch(Rct((x+k*f,y),f,0.25,fc=C['kontur'] if k%2==0 else C['papier'],ec=C['kontur'],lw=0.6,zorder=10))
    S.txt(x,y+0.6,'0',6,ha='left'); S.txt(x+5*f,y+0.6,lab_,6)

# ---------------------------------------------------------------- Block 4, Halle 1 : 50
def block4_halle(ox,oy):
    S.at(ox,oy)
    S.feld('Halle unter Block 4',1,gebaeude='Haupttribüne E')   # Räume nach dem Bauwerksbuch, x ab Blockanfang
    S.raum('Sanitätsstation',0.3,10,7.8,25.4); S.raum('WC Damen',10.2,15,7.8,17); S.raum('WC Herren',15,20,7.8,17); S.raum('Vorraum der WC',10.2,20,17.2,25.4)
    S.raum('Kiosk mit Küche',20,28,7.8,25.4); S.raum('Fanartikel',28,36.7,7.8,25.4)
    S.rect(0,0,37,7.5,'#d8d2c2',z=1,lw=0.3); sub(18.5,4.6,'unter den vorderen Reihen: Erdreich und Stützmauer',6)
    S.rect(0,7.5,37,18.2,TERR,z=1); iw(0,25.4,37,0.3); iw(0,7.5,37,0.3); iw(0,7.5,0.3,18.2); iw(36.7,7.5,0.3,18.2)
    for x in np.arange(3.7,37,3.7): S.rect(x-0.3,25.7,0.6,0.35,ELF,z=6)          # Lisenen der Rückwand
    for x in np.arange(7.4,34,7.4): S.rect(x-0.3,14,0.6,0.6,'#9a917c',z=5)        # Stützen unter dem Rang
    # Sanitätsstation
    iw(10,7.8,0.2,17.6); lab(5,20,'Sanitätsstation'); sub(5,19.2,'für Zuschauer')
    for k in range(3): S.rect(1.0,9.0+k*2.6,2.2,0.9,'#e8eef0',z=4)
    S.rect(6,9,3,1.4,'#e8eef0',z=4); sub(7.5,11.2,'Arzt')
    S.door(4,25.4,1.6,-90,1); S.rect(3.5,26.2,3,1,ROT,z=4); sub(5,27.8,'Rotes Kreuz, Zufahrt')
    # WC
    iw(10.2,17,9.8,0.2); iw(15,7.8,0.2,9.2); iw(15,17.2,0.2,8.2)
    lab(12.6,12,'WC Damen',7); lab(17.6,12,'WC Herren',7); lab(15,21.5,'Vorraum',7)
    for k in range(6): S.rect(10.4+k*0.75,7.8,0.65,1.4,'#e8eef0',z=4); S.rect(15.4+k*0.75,7.8,0.65,1.4,'#e8eef0',z=4)
    S.door(13,17.2,1,90,1); S.door(17,17.2,1,90,-1); S.door(14,25.4,1.8,-90,1)
    # Treppenturm hinter der Halle
    S.rect(15.5,25.7,6,6,ELF,z=2); iw(15.5,25.7,6,0.3); iw(15.5,31.4,6,0.3); iw(15.5,25.7,0.3,6); iw(21.2,25.7,0.3,6)
    S.stairs(16,26.2,1.4,5,12,horiz=False); S.stairs(19.6,26.2,1.4,5,12,horiz=False,arrow=False)
    lab(18.5,32.8,'Treppenturm',7); sub(18.5,32.0,'bis 22 m, Glasbausteine, Flaggenmast')
    # Kiosk und Fanartikel
    iw(20,7.8,0.2,17.6); iw(28,7.8,0.2,17.6)
    lab(24,21,'Kiosk'); sub(24,20.2,'Würstchen, Brezeln, Getränke'); S.rect(20.5,23.8,7,0.9,GRUEN,z=4); S.rect(20.5,24.65,7,0.12,MESS,z=5)
    S.rect(20.6,8.2,7,1.2,'#c8cdd0',z=4); sub(24,10.2,'Küche')
    lab(32.4,21,'Fanartikel'); sub(32.4,20.2,'Programme, Mützen, Modelle'); S.rect(28.5,23.8,7.8,0.9,GRUEN,z=4)
    for k in range(4): S.rect(29+k*1.9,12,1.2,4,NUSS,z=4)
    for x in (24,32.4): S.rect(x-2.5,25.4,5,0.3,'#d9e8ec',z=6)
    sub(18.5,27,'Weg aus Granitpflaster hinter der Tribüne',6) if False else None
    S.txt(18.5,-1.0,'Strecke · Leitplanke mit Fangzaun',7,C['t2']); S.txt(30,27.0,'Weg hinter der Tribüne',6,C['t2'])
# ---------------------------------------------------------------- Block 4, Rangebene 1 : 100
def block4_rang(ox,oy):
    S.at(ox,oy); f=0.5
    S.rect(0,0,37*f,2.5*f,'#d8d2c2',z=1,lw=0.3)
    for r in range(24):
        y=(2.5+r*0.8)*f; S.rect(0,y,37*f,0.8*f,ROT if 8<=r<=15 else GRUEN,z=2,lw=0.15)
    for x in (1.5,26.5): S.rect((x-0.6)*f,2.5*f,1.2*f,19.2*f,C['stein'],z=3,lw=0.3)
    S.rect(0,21.7*f,37*f,4*f,'#d8d2c2',z=1,lw=0.3)
    S.rect(15.5*f,25.7*f,6*f,6*f,ELF,z=2)
    sub(18.5*f,1.25*f,'vorderer Umgang 2,5 m',5); sub(18.5*f,23.7*f,'hinterer Umgang 4 m',5)
    sub(14*f,-1.6,'Reihen 9–16 rennrot, sonst dunkelgrün; Treppengänge alle 25 m',6)
    bar(0,-3.4,1.0,'10 m'); S.txt(6.2,-3.3,'1 : 100',6,ha='left')
# ---------------------------------------------------------------- Museum, Block 1 und 2, 1 : 100
def museum(ox,oy):
    S.at(ox,oy); f=0.5
    S.feld('Halle unter Block 1 und 2',f,0,7.5,gebaeude='Haupttribüne E'); S.raum('Museum',0,62,7.5,25.7); S.raum('WC und Kiosk',62,74,7.5,25.7)
    S.rect(0,0,74*f,18.2*f,TERR,z=1); iw(0,0,74*f,0.15); iw(0,18.05*f,74*f,0.15); iw(0,0,0.15,18.2*f); iw(74*f-0.15,0,0.15,18.2*f)
    iw(62*f,0,0.1,18.2*f); sub(68*f,9*f,'WC und Kiosk',6)
    for k in range(6):
        x=(4+k*9.5)*f; S.rect(x,8*f,4.4*f,1.8*f,['#b3202a','#2f5d46','#c0c0c0','#1d3a6b','#b8913a','#444'][k],z=4); S.rect(x-0.3,7.6*f,5.0*f,2.6*f,'none',z=3) if False else None
    sub(31*f,12.5*f,'Rennwagen der ersten Rennen auf Podesten aus Travertin',6)
    for k in range(8): S.rect((3+k*7)*f,16.6*f,5*f,1.0*f,NUSS,z=4)
    sub(31*f,15.8*f,'Vitrinen: Pokale, Helme, Programme, Plakate',6)
    S.rect(10*f,1*f,40*f,2*f,'#d9d0bb',z=3); sub(30*f,2*f,'Modell der Strecke 1 : 500',6)
    S.door(30*f,18.2*f,1.0,-90,1); sub(30*f,19.8*f,'Eingang vom Weg',6)
    lab(31*f,6.0,'Museum der Strecke')
    bar(0,-1.8,1.0,'10 m'); S.txt(6.2,-1.7,'1 : 100',6,ha='left')
# ---------------------------------------------------------------- Querschnitte
def schnitt(ox,oy,f,rows,dep_front,dep_back,first,riser,dach,name,breit,stair=False):
    S.at(ox,oy)
    def P(x,z): return (x*f,z*f)
    def poly(pts,fc): S.poly([P(*p) for p in pts],fc,lw=0.5)
    poly([(-6,0),(0,0),(0,-0.5),(-6,-0.5)],C['gruen'])
    S.line([P(0,0),P(0,1.0)],lw=1.2); S.line([P(0,1.0),P(0,4.5)],c=C['t2'],lw=0.5,ls='--')
    pts=[(0,0),(dep_front,0),(dep_front,first)]
    for r in range(rows): pts+=[(dep_front+r*0.8,first+r*riser),(dep_front+(r+1)*0.8,first+r*riser)]
    xb=dep_front+rows*0.8; zt=first+(rows-1)*riser; pts+=[(xb,zt),(xb+dep_back,zt),(xb+dep_back,0)]
    poly(pts,GRAU)
    if dach:
        S.poly([P(xb+dep_back-0.3,zt),P(xb+dep_back,zt),P(xb+dep_back,dach),P(xb+dep_back-0.3,dach)],ELF,lw=0.5)
        S.poly([P(dep_front-0.5,dach-3.0),P(xb+dep_back,dach),P(xb+dep_back,dach+0.3),P(dep_front-0.5,dach-2.8)],KUPF,lw=0.5)
        sub(*P((xb+dep_back)/2,dach+1.6),'Kragdach %d m'%dach,5)
    else:
        S.poly([P(xb+dep_back-0.6,zt),P(xb+dep_back,zt),P(xb+dep_back,zt+6),P(xb+dep_back-0.6,zt+6)],ELF,lw=0.5); sub(*P(xb+dep_back,zt+7.5),'Pylon',5)
    if stair:
        S.poly([P(xb+dep_back,0),P(xb+dep_back+6,0),P(xb+dep_back+6,22),P(xb+dep_back+5,22),P(xb+dep_back+5,24),P(xb+dep_back+1,24),P(xb+dep_back+1,22),P(xb+dep_back,22)],ELF)
        sub(*P(xb+dep_back+3,25.5),'Treppenturm 22 m',5)
        S.rect(*P(dep_front+5,0),(xb+dep_back-dep_front-5)*f,4.5*f,TERR,z=4,lw=0.4); sub(*P((xb+dep_back+dep_front+5)/2,2.2),'Halle 4,5 m',5)
    sub(*P(xb/2,-2.6),'%s · %d Reihen · %s'%(name,rows,breit),6)
S.at(0,0)
head(4,77.5,'Haupttribüne E · Block 4 · Halle 0–4,5 m · 1 : 50','gegenüber dem Zielturm; Sanitätsstation, WC, Kiosk, Fanartikel, Treppenturm'); block4_halle(4,40)
S.at(0,0); head(46,77.5,'Block 4 · Rangebene · 1 : 100','24 Reihen von 0,8 m, Sitze 0,55 m'); block4_rang(47,58)
S.at(0,0); head(70,77.5,'Halle unter Block 1 und 2 · 1 : 100','Museum der Strecke'); museum(70,64)
S.at(0,0); head(70,55.5,'Querschnitt Haupttribüne E · 1 : 100','Reihen 1,5 → 10,7 m, Kragdach 18 m, Treppenturm 22 m'); schnitt(76,36,0.5,24,2.5,4.0,1.5,0.4,18,'Haupttribüne E','12.000 Plätze',stair=True)
S.at(0,0); head(4,30,'Querschnitte · 1 : 200','Tribünen F, J, K und Zuschauerhang L')
schnitt(6,14,0.25,23,2.5,1.5,1.2,0.4,14,'Tribüne F','6.000 Plätze')
schnitt(30,14,0.25,26,2.5,1.5,1.2,0.4,0,'Tribüne J','6.000 Plätze, ohne Dach')
schnitt(56,14,0.25,23,2.5,1.5,1.2,0.4,0,'Tribüne K','5.000 Plätze, ohne Dach')
S.at(82,14); f=0.25
S.poly([(0,0),(2.5*f,0)]+[((2.5+k*1.6)*f,(0.8+k*0.55)*f) for k in range(40)]+[(66.5*f,22.3*f),(66.5*f,0)],C['gruen'],lw=0.5)
for k in range(0,40,6): S.line([((2.5+k*1.6)*f,(0.8+k*0.55)*f),((2.5+k*1.6)*f,(1.9+k*0.55)*f)],lw=0.8)
S.line([(0,0),(0,1.0*f)],lw=1.2); sub(33*f,-2.6*f,'Zuschauerhang L · Rasenterrassen, Wellenbrecher aus Stahl · 16.000 Stehplätze',6)
S.at(0,0); bar(4,5,1.25,'25 m'); S.txt(11,5.1,'1 : 200',6,ha='left')
S.scale(4,36.5)
S.save('Rennstrecke_Detail_03_Tribuenen','ST-44 Rennstrecke · D03 Tribünen · Halle Block 4 1:50 (1 m = 30 px), Rangebene, Museum und Querschnitt E 1:100, Querschnitte F J K L 1:200')
