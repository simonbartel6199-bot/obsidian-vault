// Boxenstopps, Gelbphasen, Pace Car, Boxenmannschaften und Signallampen.
// Maße der Boxengasse kommen aus rennstrecke.py (F.box): x = Meter ab Start/Ziel auf der Mittellinie, D = Abstand von der Mittellinie, innen positiv.
let BOX=null;
const glatt=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
// Tempolimit m/s, Bremsen bei der Anfahrt m/s², Standzeit s, Tempo hinter dem Pace Car, Neustart paarweise
const STOPP={NASCAR:{limit:20.1,brems:8,zeit:[9.5,12.5],ref:11,gelb:31,paar:true},IndyCar:{limit:26.8,brems:12,zeit:[7.2,8.8],ref:8,gelb:36,paar:false},Langstrecke:{limit:16.6,brems:11,zeit:[19,22],ref:20,gelb:22.2}};
const gasse={
 fahr(x){const t=Math.max(0,Math.min((x-BOX.ein)/(BOX.von-BOX.ein),(BOX.aus-x)/(BOX.aus-BOX.bis),1));return BOX.rand+(BOX.mitte-BOX.rand)*glatt(t)-4.2*t},
 mitte(x){return this.fahr(x)+3.6},
 plaetze(n){const p=[];for(let i=0;i<n;i++)p.push(BOX.start+(Math.round(4+i*35/(n-1))+.5)*BOX.platz);return p}};
// Lage mit Abstand D zur Mittellinie: auf der Schräge geneigt, unterhalb der Fahrbahn eben
function lageBox(w,k,D){const P=lage(w,k,0),d=wert(w.d,k),b=wert(w.b,k),tb=Math.tan(b),roh=P.pos.y-.06-(D-d)*tb,e=tb>.01?roh/tb:-9;P.pos.addScaledVector(P.li,D-d);P.pos.y=.06+Math.max(0,roh);P.auf.lerp(new THREE.Vector3(0,1,0),glatt((1-e)/2)).normalize();P.vor.y*=e>0?1:0;P.vor.normalize();return P}
// Gemeinsames für beide Rennarten
const Boxenlauf={
 boxNeu(serie){this.st=STOPP[serie];this.gelb=null;this.wunsch=null;const p=gasse.plaetze(this.autos.length),n=this.runden;
  this.autos.forEach((a,i)=>{Object.assign(a,{box:null,stopps:0,will:false,platz:p[i],gier:0,hub:0,kipp:0,raus:0,aus:false,rund:false,halt:Math.round(n*(.48+.24*Math.random()))})});
  this.planGelb=Math.random()<.65?Math.round(n*(.27+.2*Math.random())):null},
 x(a){const L=this.N*this.w.m,x=((a.s/this.ds*this.w.m)%L+L)%L;return x>L*.6?x-L:x},
 luecke(a,b){const R=this.lang(),g=b.s-a.s;return g-Math.round(g/R)*R},
 Dvon(a){const k=a.s/this.ds,d=wert(this.w.d,k);return a.q!=null?a.q:d+(a.seit-.55*d)*Math.cos(wert(this.w.b,k))},
 Dsetz(a,D){a.D=D;if(a.q!=null)a.q=D;else{const k=a.s/this.ds,d=wert(this.w.d,k);a.seit=(D-d)/Math.cos(wert(this.w.b,k))+.55*d;a.spur=9}},
 insBox(a,ph='an'){a.D=this.Dvon(a);a.Dz=a.D;a.box={ph,u:0,T:this.st.zeit[0]+Math.random()*(this.st.zeit[1]-this.st.zeit[0])};a.p=0;a.will=false;a.neben=null;a.rund=false;a.qv=0;a.dq=0;if(a.q==null)a.spur=9},
 inGasse(a){return !!a.box&&a.box.ph!=='dreh'&&this.x(a)>BOX.ein&&this.x(a)<BOX.aus},
 // Darf und will der Wagen jetzt an die Box?
 boxWunsch(a){if(a.box||a.pace||this.ende!=null)return;const x=this.x(a),G=this.gelb;if(!G&&!a.stopps&&Math.floor(a.s/this.lang())+1>=a.halt)a.will=true;
  if(!a.will||a.s>(this.runden-1)*this.lang()+600||x<-800||x>(G?-600:-690)||G&&!G.offen)return;const D=this.Dvon(a);if(this.autos.some(b=>b!==a&&(b.box?b.box.ph!=='stand'&&Math.abs(this.luecke(a,b))<8.5:Math.abs(this.luecke(a,b))<9&&this.Dvon(b)>D+1)))return;this.insBox(a)},
 boxLauf(a,dt){const B=a.box,S=this.st,x=this.x(a),pl=a.platz,gelb=!!this.gelb,alle=this.pace?[...this.autos,this.pace]:this.autos;let ziel=99,Dz=BOX.rand,br=S.brems;B.u+=dt;
  if(B.ph==='dreh'){const oval=a.q==null;br=13;ziel=B.u<.7?a.v:0;Dz=oval?17:B.Dz;a.gier=B.r*Math.PI*2*glatt(B.u/3.4);
   if(a.v<.6&&B.u>3.6){a.v=0;a.gier=0;B.steht=(B.steht||0)+dt;
    if(oval&&B.steht>2.5){B.ph='an';B.T+=5}
    else if(!oval&&B.steht>6&&!this.autos.some(b=>b!==a&&!b.box&&this.luecke(b,a)>-12&&this.luecke(b,a)<60)){a.box=null;a.raus=Math.max(0,Math.abs(a.D)-wert(this.w.g,a.s/this.ds));a.v=6;a.weg=0;a.b=0;return}}}
  else if(B.ph==='an'){const xa=x>600?x-this.N*this.w.m:x,vor=BOX.von-3-xa;ziel=gelb?Math.max(S.gelb+6,S.limit):wert(this.vp||a.vp,a.s/this.ds);if(vor>0)ziel=Math.min(ziel,Math.sqrt(S.limit*S.limit+2*S.brems*.85*vor));else ziel=S.limit;
   if(xa>BOX.ein)Dz=gasse.fahr(xa);const r=pl-xa;
   if(r<58){Dz=gasse.mitte(x);if(alle.some(b=>b!==a&&b.box&&b.box.ph!=='stand'&&Math.abs(this.luecke(a,b))<7.5&&Math.abs(b.D-Dz)<2.4&&Math.abs(b.D-a.D)>2)){Dz=gasse.fahr(x);ziel=Math.min(ziel,S.limit*.6)}}
   if(r<22)Dz=BOX.stand;if(r<60)ziel=Math.min(ziel,Math.sqrt(2*6.5*Math.max(0,r)));br=Math.max(br,9);
   if(r<.25){B.ph='stand';B.u=0;a.v=0;a.stopps++}}
  else if(B.ph==='stand'){a.v=0;a.weg=0;a.b=0;a.p=0;a.aus=a.q!=null&&B.u<B.T-1.2;
   if(B.u>B.T&&!alle.some(b=>{if(b===a||!b.box||b.box.ph==='stand'||b.v<.4&&B.u>B.T+3)return false;const g=this.luecke(b,a);return g>-6&&g<8+b.v*1.15&&!(b.box.ph==='an'&&b.platz<a.platz-1)}))B.ph='aus';return}
  else if(B.ph==='aus'){ziel=x<BOX.bis&&!a.pace?S.limit:gelb?S.gelb+8:99;Dz=a.pace?gasse.fahr(x):x<pl+45&&x<BOX.bis-15?gasse.mitte(x):gasse.fahr(x);
   if(!a.pace&&x>Math.min(pl+45,BOX.bis-16)&&a.D-gasse.fahr(x)>1.2&&alle.some(b=>b!==a&&b.box&&this.luecke(a,b)<8&&this.luecke(b,a)<8+Math.max(0,b.v-a.v)*2&&(Math.abs(b.D-Dz)<2.4||Math.abs(b.Dz-Dz)<1&&b.platz>a.platz)&&Math.abs(a.D-b.D)>1.6)){if(x<BOX.bis+40)Dz=gasse.mitte(x);ziel=Math.min(ziel,S.limit*.4)}
   if(a.q!=null){ // Einfädeln vor der ersten Infield-Kurve: Lücke im Verkehr abwarten
    if(x>BOX.bis)ziel=Math.min(ziel,30);if(x>150&&x<232){const ta=(262-x)/Math.max(9,(a.v+22)/2);if(this.autos.some(b=>{if(b.box||b===a)return false;const w=262-this.x(b);if(w<-14||w>420)return false;return Math.abs(w/Math.max(b.v,8)-ta)<1.5}))ziel=Math.min(ziel,Math.sqrt(2*7*Math.max(.5,236-x)),10)}
    if(x>BOX.aus){a.box=null;a.raus=7.5;a.q=a.D;return}}
   else if(x>BOX.aus)B.ph='apron'}
  else if(B.ph==='apron'){ziel=gelb?S.gelb+(a.pace?0:12):.985*wert(this.vp,a.s/this.ds);
   if(gelb?x>290&&x<1300:x>760&&x<1300){const k=a.s/this.ds,d=wert(this.w.d,k),platz=!alle.some(b=>{if(b===a)return false;const g=this.luecke(b,a);if(b.box)return g<0&&g>-26&&b.D<16;return b.seit>(gelb?-2.3:1.1)&&g>-13&&g<12+Math.max(0,b.v-a.v)*2.6});
    if(platz){a.box=null;a.spur=gelb?0:1;a.seit=(a.D-d)/Math.cos(wert(this.w.b,k))+.55*d;a.qv=0;a.warte=2;a.weg=a.v*dt;return}}
   else if(x>1300||x<0){B.ph='an';a.stopps--}}
  // Abstand zu Wagen vor ihm in derselben Spur der Boxengasse
  for(const b of alle){if(b===a)continue;const g=this.luecke(a,b),bD=b.box?b.D:this.Dvon(b);if(g<=0||g>70)continue;if(!b.box||b.box.ph==='stand'||b.box.ph==='dreh'){if(Math.abs(bD-a.D)>(b.box&&b.box.ph==='stand'?2.1:2.35))continue;if(b.box&&b.box.ph==='stand'&&a.box.ph==='an'&&pl-x<g)continue;}else if(!(Math.min(...[b.D,b.Dz].flatMap(q=>[Math.abs(q-a.D),Math.abs(q-Dz)]))<2.35))continue;ziel=Math.min(ziel,g<7?0:Math.sqrt(b.v*b.v+2*5.5*(g-7)))}
  const F=this.D||a.d,zug=Math.min(6,F.kw*1e3/Math.max(a.v,6)/F.masse)-F.luft*a.v*a.v/F.masse,alt=a.v;a.v=ziel>a.v?Math.min(ziel,a.v+Math.max(.3,zug)*dt):Math.max(ziel,a.v-br*1.25*dt,0);a.b=(a.v-alt)/dt;a.weg=(a.v+alt)/2*dt;
  a.Dz=Dz;const m=Math.min(.3,(B.ph==='dreh'?8:gelb&&a.v>22?3.6:5)/Math.max(a.v,1)),pz=Math.max(-m,Math.min(m,(Dz-a.D)*.17));a.p+=(pz-a.p)*Math.min(1,a.weg*.4+(a.v>30?dt*5:0));this.Dsetz(a,a.D+a.p*a.weg)},
 // Lage und Drehung eines Wagens in der Boxengasse oder im Dreher
 boxLage(a){const k=a.s/this.ds;a.k=k;Object.assign(a,this.w.oval===false&&a.box&&a.box.ph==='dreh'?lage(this.w,k,a.D-wert(this.w.d,k)):lageBox(this.w,k,a.D));a.vor=a.vor.clone().addScaledVector(a.li,a.p||0).normalize();stelle(a.m,a);
  if(a.gier)a.m.rotateY(a.gier);if(a.hub){a.m.position.y+=a.hub;a.m.rotateZ(a.kipp)}a.m.rolle(a.weg||0)},
 // Seite des Infield-Kurses, auf der ein Dreher ohne Leitplanke Platz hat: 1 links, -1 rechts, 0 keine
 freieSeite(a){const k=a.s/this.ds,n=this.w.x.length,frei=v=>{for(let i=-3;i<50;i++)if(BOX.sperre[v>0?0:1][((Math.round(k)+i)%n+n)%n]<13.5)return false;return true},v=a.q>0?1:-1;return frei(v)?v:frei(-v)?-v:0},
 // Unfallfreie Ursache der Gelbphase: ein Wagen dreht sich ohne Berührung ins Gras
 vorfall(dt){if(this.gelb||this.ende!=null)return;const W=this.wunsch;if(!W){if(this.planGelb!=null&&this.runde>=this.planGelb){this.planGelb=null;this.wunsch={t:0}}return}
  W.t+=dt;const oval=!!this.D,frei=this.autos.filter(a=>{if(a.box||a.will)return false;const x=this.x(a),r=this.rang.indexOf(a);if(oval?x<900||x>1260||r<(W.t>30?1:4):x<700&&x>-1100||a.klasse!=='GT3'||a.v<25||a.neben)return false;
   if(!oval&&(x<650||Math.abs(wert(a.vp,a.s/this.ds+8)-a.v)>6||!this.freieSeite(a)))return false;
   return !this.autos.some(b=>{if(b===a)return false;const g=this.luecke(b,a);if(oval){const e=b.seit-a.seit;return e>-1.6&&g>-11&&g<(e>1.6?34:W.t>20?8.5:12)}return g>-14&&g<48&&(g>0||b.q>a.q-1)})});
  if(frei.length){const a=frei[Math.floor(Math.random()*frei.length)];this.insBox(a,'dreh');a.box.r=Math.random()<.5?-1:1;a.box.Dz=oval?0:this.freieSeite(a)*(wert(this.w.g,a.s/this.ds)+4);this.wunsch=null;this.gelbStart(a)}
  else if(W.t>60){this.wunsch=null;this.gelbStart(null)}},
 // Wagen für die Boxenkamera: bleibt im Bild, bis er seinen Platz 45 m hinter sich hat
 anBox(z){const da=a=>a.box&&(a.box.ph==='an'&&this.x(a)>BOX.von-60&&this.x(a)<BOX.aus||a.box.ph==='stand'||a.box.ph==='aus'&&this.x(a)<a.platz+45),neu=this.autos.filter(a=>da(a)&&(a.box.ph==='an'||a.box.ph==='stand'&&a.box.u<a.box.T-3.5)).sort((a,b)=>(a.platz-this.x(a))-(b.platz-this.x(b)));return z&&z.box&&da(z)?z:neu[0]||null},
 gelbText(){const G=this.gelb;return !G?'':({sammeln:'Boxen geschlossen',holen:'Pace Car kommt',hinter:'Boxen offen',stopps:'Boxenstopps',aufstellen:'Aufstellung',los:'Gleich Neustart',fcy:'Alle 80 km/h'})[G.ph]},
 kannGelb(){return !this.gelb&&!this.wunsch&&this.ende==null&&this.t>12&&this.runde<=this.runden-4},
 gelbStart(a){this.gelb={ph:this.D?'sammeln':'fcy',t:this.t,offen:false,weg:0,wer:a,v0:Math.max(...this.autos.map(b=>b.v)),n:this.runde}},
 // Full Course Yellow der Langstrecke: alle 80 km/h, Abstände bleiben, Boxeneinfahrt zu
 fcy(){const G=this.gelb;if(!G)return 99;if(this.t-G.t>38&&!(G.wer&&G.wer.box&&G.wer.box.ph==='dreh')){this.gelb=null;this.gruenT=this.t;return 99}return Math.max(this.st.gelb,G.v0-7*(this.t-G.t-.8))}
};
// Gelbphase auf dem Oval: Feld einfrieren, Pace Car, Boxenstopps, Aufstellung, Neustart
const Gelblauf={
 paceNeu(){const s=BOX.pace*this.ds/this.w.m;this.pace=this.pace||{pace:true,nr:'',name:'Pace Car',farbe:'#f2f2ee',motor:'NASCAR',vmax:70,m:Boxenbau.pace()};Object.assign(this.pace,{s,v:0,seit:0,spur:9,platz:BOX.pace,D:BOX.stand,p:0,gier:0,hub:0,stopps:0,warte:0,qv:0,weg:0,b:0});this.pace.box={ph:'stand',u:0,T:1e9};this.Dsetz(this.pace,BOX.stand)},
 paceLauf(dt){const P=this.pace,G=this.gelb;
  if(G){const L=this.rang[0],R=this.lang();
   if(G.ph==='sammeln'){const e=(P.s-L.s)%R,q=(e+R)%R;if(q>250&&q<420&&!L.box){P.box.T=0;P.box.u=1;G.ph='holen'}}
   else if(G.ph==='holen'){const g=this.luecke(L,P);const r0=!P.box&&this.reihe()[0];if(!P.box&&(g>0&&g<45||this.t-G.t>70&&r0&&r0[0]<45)){G.ph='hinter';G.offen=true;const letzte=this.runden-this.runde<5;for(const a of this.autos)if(!a.box&&(!a.stopps||this.rang.indexOf(a)>6&&Math.random()<.4&&!letzte))a.will=true}}
   else if(G.ph==='hinter'){if(L.box||this.x(P)>-520&&this.x(P)<0)G.ph='stopps'}
   else if(G.ph==='stopps'){if(!this.autos.some(a=>a.box||a.will&&!L.will)&&this.dicht()&&!this.autos.some(a=>a.rund)){G.ph='aufstellen';G.offen=false;G.weg=0;for(const a of this.autos)a.will=false}}
   else if(G.ph==='aufstellen'){G.weg+=P.weg||0;const x=this.x(P);if(G.weg>380&&x>-800&&x<-700){this.insBox(P);P.box.T=1e9;G.ph='los'}}
   else if(G.ph==='los'){const x=this.x(L);if(x>-70&&x<400){this.gelb=null;this.gruenT=this.t;this.autos.forEach(a=>{a.warte=.8+Math.random()*1.5;a.rund=false})}}
   // Überrundete zwischen Pace Car und Führendem dürfen vorbei und schließen hinten wieder auf
   if((G.ph==='holen'||G.ph==='hinter'||G.ph==='stopps')&&!P.box&&!L.box)for(const a of this.autos){const ga=this.luecke(a,P);if(a.rund){if(ga<-25)a.rund=false}else if(!a.box&&!a.will&&a!==L&&L.s-a.s>R*.5&&ga>0&&ga<this.luecke(L,P)&&ga<200)a.rund=true}}
  if(P.box)this.boxLauf(P,dt);else{const z=this.st.gelb;P.b=Math.max(-4,Math.min(3,(z-P.v)*1.5));P.v+=P.b*dt;P.weg=P.v*dt;P.spur=0;P.qv+=(Math.max(-2.2,Math.min(2.2,-P.seit*1.4))-P.qv)*Math.min(1,dt*5);P.seit+=P.qv*dt}},
 reihe(){const R=this.lang(),P=this.pace,F=P.box?this.rang.find(a=>!a.box):P;return this.autos.filter(a=>!a.box&&!a.rund).map(a=>[((F.s-a.s)%R+R)%R,a]).sort((a,b)=>a[0]-b[0])},
 dicht(){const r=this.reihe();return r.length>2&&r[r.length-1][0]<30+r.length*15.5},
 // Tempo und Spur eines Wagens unter Gelb
 gelbLauf(a,reihe,dt){const G=this.gelb,S=this.st,P=this.pace,len=this.D.laenge,paar=S.paar&&(G.ph==='aufstellen'||G.ph==='los'),i=reihe.findIndex(q=>q[1]===a),weit=i<0?0:reihe[i][0]-i*13-25;let vor=null,gv=1e9,sv=null,gs=1e9,frei=true;
  for(const b of P.box?this.autos:[...this.autos,P]){if(b===a)continue;const g=this.luecke(a,b),q=Math.abs(b.seit-a.seit);if(!b.box&&g>0&&g<gv&&!b.rund){gv=g;vor=b}if(g>0&&g<gs&&(q<2.35||b.spur===a.spur)){gs=g;sv=b}}
  const spur=a.rund?-1:paar?(i%2?-1:0):0;
  for(const b of P.box?this.autos:[...this.autos,P])if(b!==a&&!b.box&&Math.abs(this.luecke(a,b))<7.4&&(b.spur===spur||Math.abs(b.seit-spur*SPUR)<2.4))frei=false;
  if(frei||Math.abs(a.seit-spur*SPUR)<.3)a.spur=spur;
  const fern=a.rund?52:weit>140||gv>140?62:weit>45||gv>60?48:S.gelb+9,sicher=(b,g)=>Math.sqrt(b.v*b.v+2*4.5*Math.max(0,g-len-2.2))-(g<len+1.8?3:0);let ziel=fern;
  if(sv)ziel=Math.min(ziel,sicher(sv,gs),sv.v+(gs-(paar?10.5:11))*.35);
  if(!a.rund&&!paar&&vor)ziel=Math.min(ziel,vor.v+(gv-(vor===P?22:12))*.35);
  if(paar){const drin=Math.abs(a.seit-spur*SPUR)<1.1,vorn=i>=2?reihe[i-2][1]:P.box?null:P,neben=i%2?reihe[i-1][1]:null;
   if(!drin&&vor)ziel=Math.min(ziel,vor.v+(gv-9)*.35);else if(neben)ziel=Math.min(ziel,neben.v+(this.luecke(a,neben)-2)*.5);else if(vorn)ziel=Math.min(ziel,vorn.v+(this.luecke(a,vorn)-(vorn===P?24:11))*.35)
   if(i===0&&P.box)ziel=S.gelb}
  else if(i===0&&G.ph==='los')ziel=S.gelb;
  a.warte=1;a.b=Math.max(ziel===fern?-5:-11,Math.min(3.5,(ziel-a.v)*2+(sv&&gs<22?Math.min(0,(sv.b||0)*.8):0)));a.v=Math.max(4,a.v+a.b*dt);if(sv&&gs<len+.7)a.v=Math.min(a.v,sv.v-1)}
};

// ---- Sichtbares: Pace Car, Mannschaften, Reifen, Tankschlauch, Signallampen, Reifenrauch
const Boxenbau={
 pace(){const m=Wagenbau.nascar({nr:'',farben:['#f2f2ee','#c8372d','#14181c'],ziffer:'#f2f2ee',rand:'#f2f2ee'}),g=new THREE.BoxGeometry(.5,.11,.2);m.blitz=[-1,1].map(s=>{const q=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:0xffa51e}));q.position.set(s*.3,1.36,.25);m.add(q);return q});return m}};
// Wege der Mannschaft beim Halt: [Sekunde, längs, quer, arbeitet]; längs vorn positiv, quer zur Mauer positiv
const MANN={
 NASCAR:{heben:[[1.5,4.9,-1],[6.2,10,1]],leute:[
  [[0,2.6,2.5],[1,3.2,-.9],[1.5,.1,-1.75,1],[4.9,.1,-1.75],[5.7,3.2,-.3],[6.2,.1,1.75,1],[10.1,.1,1.75],[11,.1,2.9]],
  [[0,3.3,2.2],[1.1,3.2,-1.4],[1.6,1.4,-1.6,1],[4.8,1.4,-1.6],[5.6,3.3,0],[6.3,1.4,1.6,1],[10,1.4,1.6],[11,1.8,2.9]],
  [[0,-3.2,2.3],[1.1,-3.2,-1.4],[1.7,-1.4,-1.6,1],[4.8,-1.4,-1.6],[5.6,-3.2,0],[6.3,-1.4,1.6,1],[10,-1.4,1.6],[11,-1,2.9]],
  [[0,2.2,2.8],[1.3,3.4,-1.7],[1.9,.8,-2.2],[4.4,-.7,-2.2],[5.5,3.6,-.6],[6.3,.8,2.3],[9.6,-.6,2.3],[11,.6,3]],
  [[0,-2.6,2.7],[.9,-2,1.4,1],[10.2,-2,1.4],[11,-2.6,2.8]]],tank:[4,1.1,10.1],kanne:true},
 IndyCar:{heben:[[.8,5.7,0]],leute:[
  [[0,3.2,-1.5],[.7,1.5,-1.5,1],[5.4,1.5,-1.5],[6.4,3.3,-1.2],[8,3.4,.4]],
  [[0,2.6,2.3],[.6,1.5,1.5,1],[5.3,1.5,1.5],[6.2,1.9,2.6]],
  [[0,-2.4,2.3],[.6,-1.5,1.5,1],[5.3,-1.5,1.5],[6.2,-1.9,2.6]],
  [[0,-3.4,2],[1.1,-3.2,-1.2],[1.4,-1.5,-1.5,1],[5.7,-1.5,-1.5],[7,-3.4,1],[8,-3.4,2.6]],
  [[0,-3.3,1.6],[.6,-2.9,.3,1],[5.8,-2.9,.3],[7,-3.3,2.6]],
  [[0,-.3,2.4],[.7,-.3,1.25,1],[7.4,-.3,1.25],[8,-.3,2.6]]],tank:[5,.8,7.3]},
 Langstrecke:{heben:[[9.4,18.9,0]],leute:[
  [[0,3.7,.6],[18.9,3.7,.6],[20,3.6,2.5]],
  [[0,-1,2.9],[1,-1.2,1.4,1],[8.2,-1.2,1.4],[9,-1.2,3]],
  [[0,-2.6,2.9],[1,-2.6,2.4],[8.4,-2.6,2.4],[9.2,-2.6,3]],
  [[0,2.4,3],[8.6,2.4,3],[9.8,3.2,-1],[10.2,1.5,-1.5,1],[13.4,1.5,-1.5],[14.4,3.1,0],[15,1.5,1.55,1],[18.5,1.5,1.55],[20,1.8,3]],
  [[0,1.6,3],[8.6,1.6,3],[9.9,3.4,-1.6],[10.4,2.1,-1.9],[13.3,2.1,-1.9],[14.6,3.4,.6],[15.2,2.1,1.9],[18.5,2.1,1.9],[20,1.4,3]],
  [[0,-1.8,3],[8.6,-1.8,3],[9.8,-3.2,-1],[10.2,-1.5,-1.5,1],[13.4,-1.5,-1.5],[14.4,-3.1,0],[15,-1.5,1.55,1],[18.5,-1.5,1.55],[20,-1.8,3]],
  [[0,-.9,3],[8.6,-.9,3],[9.9,-3.4,-1.6],[10.4,-2.1,-1.9],[13.3,-2.1,-1.9],[14.6,-3.4,.6],[15.2,-2.1,1.9],[18.5,-2.1,1.9],[20,-1,3]]],tank:[1,1.2,8.1]}};
const REIFEN={NASCAR:[1,2,3],IndyCar:[0,1,2,3],Langstrecke:[3,4,5,6]};
class Boxenteam{
 constructor(S,umfeld,W){this.S=S;this.W=W;const n=16*7,neu=(g,k,f=0xffffff)=>{const m=new THREE.MeshStandardMaterial({color:f,roughness:.8});umfeld.patch(m);const q=new THREE.InstancedMesh(g,m,k);q.frustumCulled=false;q.visible=false;S.add(q);return q},z=(a,b,h,y,s)=>{const g=new THREE.CylinderGeometry(a,b,h,s);g.translate(0,y,0);return g},k=new THREE.SphereGeometry(.16,8,6);k.translate(0,1.62,0);
  const paar=(b,h,t,x,y,z,nx=0)=>{const g=[-1,1].map(s=>{const q=new THREE.BoxGeometry(b,h,t);if(nx)q.rotateX(nx);q.translate(s*x,y,z);return q.toNonIndexed()}),m=new THREE.BufferGeometry();for(const n of ['position','normal']){const a=g[0].attributes[n].array,c=new Float32Array(a.length*2);c.set(a);c.set(g[1].attributes[n].array,a.length);m.setAttribute(n,new THREE.BufferAttribute(c,3))}return m},arm=paar(.12,.13,.56,.27,1.16,.2,.5);const rad=new THREE.CylinderGeometry(.34,.34,.3,14);rad.rotateZ(Math.PI/2);const kanne=new THREE.CylinderGeometry(.14,.14,.8,8);
  this.leib=[neu(paar(.16,.84,.2,.11,.42,0),n),neu(z(.23,.18,.62,1.13,7),n),neu(arm,n),neu(k,n)];this.rad=neu(rad,64,0x15171a);this.rohr=neu(kanne,16,0xc8261c);this.schlauch=neu(new THREE.BoxGeometry(.09,.09,1),16,0x1a1c1f);this.alle=[...this.leib,this.rad,this.rohr,this.schlauch];this.P=new THREE.Object3D();this.ort=new Map();
  // Signallampen an der Außenmauer und an der Boxeneinfahrt
  this.lampen=[];const p=[];for(let i=0;i<14;i++){const x=60+i*W.m*W.x.length/14,k=x/W.m,q=lage(W,k,0);q.pos.addScaledVector(q.li,-(wert(W.d,k)+9.3));q.pos.y=Math.max(q.pos.y,0)+wert(W.b,k)*(9+wert(W.d,k))+3.1;p.push([q.pos,Math.atan2(q.vor.x,q.vor.z)])}
  for(const [x,D] of [[BOX.ein+18,BOX.rand+5.5],[BOX.bis+30,BOX.stand+2.5]]){const q=lageBox(W,x/W.m,D);q.pos.y+=2.6;p.push([q.pos,Math.atan2(q.vor.x,q.vor.z)])}
  const kasten=new THREE.BoxGeometry(.9,.6,.3),mast=new THREE.MeshStandardMaterial({color:0x2a2d31,roughness:.8});umfeld.patch(mast);this.licht=p.map(([v,w],i)=>{const m=new THREE.Mesh(kasten,new THREE.MeshBasicMaterial({color:0x20342a}));m.position.copy(v);m.rotation.y=w;S.add(m);const s=new THREE.Mesh(new THREE.BoxGeometry(.12,3,.12),mast);s.position.copy(v);s.position.y-=1.75;S.add(s);return m});
  const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),v=g.createRadialGradient(32,32,0,32,32,32);v.addColorStop(0,'rgba(255,255,255,1)');v.addColorStop(.3,'rgba(255,255,255,.35)');v.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=v;g.fillRect(0,0,64,64);const t=new THREE.CanvasTexture(c),pg=new THREE.BufferGeometry();
  pg.setAttribute('position',new THREE.Float32BufferAttribute(p.slice(0,14).flatMap(q=>[q[0].x,q[0].y,q[0].z]),3));this.schein=new THREE.Points(pg,new THREE.PointsMaterial({size:7,map:t,color:0xffb31a,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));this.schein.visible=false;this.schein.frustumCulled=false;S.add(this.schein);
  this.rauch=Array.from({length:26},()=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:t,color:0xe8e8e8,transparent:true,opacity:0,depthWrite:false}));s.visible=false;s.alter=9;S.add(s);return s});this.ri=0;this.t=0}
 basis(w,x){const s=w.m.toFixed(3)+x.toFixed(1);let b=this.ort.get(s);if(!b){const q=lageBox(w,x/w.m,BOX.stand);b={p:q.pos,v:q.vor.clone().setY(0).normalize(),l:q.li};this.ort.set(s,b)}return b}
 lauf(dt,ren,serie){this.t+=dt;const blink=this.t%.8<.45,G=ren&&ren.gelb,frisch=ren&&ren.gruenT!=null&&ren.t-ren.gruenT<8&&ren.t>=ren.gruenT;
  this.licht.forEach((m,i)=>{const f=i>13?(ren?i===14&&G&&!G.offen||i===15&&G&&G.ph==='sammeln'?0xff2a1a:0x25d060:0x20342a):G?(blink?0xffc01e:0x4a3608):ren?(frisch?0x34ff78:0x1f8f48):0x20342a;m.material.color.setHex(f)});this.schein.visible=!!(G&&blink);
  if(ren&&ren.pace){ren.pace.m.visible=true;ren.pace.m.blitz.forEach((q,i)=>q.material.color.setHex(G&&(this.t%.5<.25)===!i?0xffd34a:0x6b3d08))}
  for(const s of this.rauch)if(s.visible){s.alter+=dt;s.scale.setScalar(1.6+s.alter*3.4);s.position.y+=dt*.9;s.material.opacity=Math.max(0,.55*(1-s.alter/2.6));if(s.alter>2.6)s.visible=false}
  if(ren)for(const a of ren.autos)if(a.box&&a.box.ph==='dreh'&&a.v>4&&a.pos){a.ra=(a.ra||0)-dt;if(a.ra<=0){a.ra=.12;const s=this.rauch[this.ri++%26];s.visible=true;s.alter=0;s.position.copy(a.pos).addScaledVector(a.vor,-1);s.position.y+=.6}}
  for(const q of this.alle)q.visible=!!ren;if(!ren)return;
  const M=MANN[serie],H=REIFEN[serie],O=this.P,ref=ren.st.ref,far=new THREE.Color();let n=0,r=0,ka=0,sl=0;const setz=(m,i)=>{O.updateMatrix();m.setMatrixAt(i,O.matrix)};
  if(this.serie!==serie){this.serie=serie;let i=0;for(const a of ren.autos)for(const _ of M.leute){for(const [t,m] of this.leib.entries())m.setColorAt(i,t===0?far.setHex(0x23262b):t===3?far.setHex(0xe9ebee):Wagenbau.linear(a.farbe));i++}for(const m of this.leib)m.instanceColor.needsUpdate=true}
  for(const a of ren.autos){const b=this.basis(ren.w,a.platz),B=a.box,x=B?a.platz-ren.x(a):99,nah=B&&B.ph==='an'&&x<45,steht=B&&B.ph==='stand',u=steht?Math.min(ref,B.u/B.T*ref):null;a.hub=0;a.kipp=0;
   if(steht)for(const [v,e,s] of M.heben){const h=glatt((u-v)/.35)*glatt((e-u)/.35);a.hub+=h*(s?.09:.13);a.kipp+=h*s*.075}
   M.leute.forEach((W,j)=>{let f,l,w=0,geh=0,y=0;const f0=(j-(M.leute.length-1)/2)*1.05,s=W[0];
    if(steht){let i=0;while(i<W.length-1&&W[i+1][0]<=u)i++;const p=W[i],q=W[Math.min(i+1,W.length-1)],k=q===p?0:(u-p[0])/(q[0]-p[0]);f=p[1]+(q[1]-p[1])*k;l=p[2]+(q[2]-p[2])*k;w=p[3]||0;geh=Math.hypot(q[1]-p[1],q[2]-p[2])>.4?1:0}
    else if(a.ab!=null&&B&&B.ph==='aus'){const k=Math.min(1,a.ab/1.4),e=W[W.length-1];f=e[1]+(f0-e[1])*k;l=e[2]+(4-e[2])*k;y=Math.sin(k*Math.PI)*.75;geh=1}
    else if(nah){const k=glatt((45-x)/26);f=f0+(Math.max(-3,Math.min(3,s[1]))*1-f0)*k;l=4+(2.95-4)*k;y=Math.sin(k*Math.PI)*.75;geh=k<1?1:0;if(serie!=='Langstrecke'&&x<9)l=2.7}
    else{f=f0;l=4}
    const wand=Math.atan2(-b.l.x*(l>0?1:-1),-b.l.z*(l>0?1:-1)),i=n++;O.position.copy(b.p).addScaledVector(b.v,f).addScaledVector(b.l,l);O.position.y+=y+(geh?Math.abs(Math.sin(this.t*11+j))*.06:0);O.rotation.set(w?.35:0,wand,0);O.scale.set(1,w?.72:1,1);for(const m of this.leib)setz(m,i);
    if(H.includes(j)){O.position.addScaledVector(b.v,.45*(j%2?1:-1));O.position.y=b.p.y+(geh||!steht?.75:.34)+y;O.rotation.set(0,Math.atan2(b.l.x,b.l.z)+Math.PI/2,0);O.scale.set(1,1,1);setz(this.rad,r++)}
    if(M.kanne&&j===M.tank[0]){O.position.copy(b.p).addScaledVector(b.v,f+.15).addScaledVector(b.l,l-(w?.35:.1));O.position.y+=1.25+y;O.rotation.set(0,Math.atan2(b.l.x,b.l.z),0);O.rotateX(w?1.1:0);O.scale.set(1,1,1);setz(this.rohr,ka++)}
    if(!M.kanne&&j===M.tank[0]&&steht&&u>M.tank[1]&&u<M.tank[2]){const L=3.2;O.position.copy(b.p).addScaledVector(b.v,f).addScaledVector(b.l,.95+L/2);O.position.y+=1.05;O.rotation.set(0,Math.atan2(b.l.x,b.l.z),0);O.rotateX(-.18);O.scale.set(1,1,L);setz(this.schlauch,sl++)}});
   a.ab=B&&B.ph==='aus'?(a.ab||0)+dt:0}
  for(const m of this.leib)m.count=n;this.rad.count=r;this.rohr.count=ka;this.schlauch.count=sl;for(const m of this.alle)m.instanceMatrix.needsUpdate=true}
}
Object.assign(Rennen.prototype,Boxenlauf,Gelblauf);Object.assign(Langstrecke.prototype,Boxenlauf);
