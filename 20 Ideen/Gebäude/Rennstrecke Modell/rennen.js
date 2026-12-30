// Verkehr auf der Strecke, Ovalrennen (NASCAR und IndyCar), Langstreckenrennen, Fernsehregie, Videowand und Anzeigeturm.
const V=(w,i)=>{const n=w.x.length;i=(i%n+n)%n;return new THREE.Vector3(w.x[i],w.z[i],-w.y[i])};
// Punkt der Ideallinie bei Index i + f, weich durch die Nachbarpunkte
function ort(w,k){const i=Math.floor(k),f=k-i,a=V(w,i-1),b=V(w,i),c=V(w,i+1),d=V(w,i+2),g=(p,q,r,s)=>.5*(2*q+(r-p)*f+(2*p-5*q+4*r-s)*f*f+(3*q-p-3*r+s)*f*f*f);
 return new THREE.Vector3(g(a.x,b.x,c.x,d.x),g(a.y,b.y,c.y,d.y),g(a.z,b.z,c.z,d.z))}
const wert=(a,k)=>{const n=a.length,i=Math.floor(k),f=k-i,p=a[(i%n+n)%n];return p+(a[((i+1)%n+n)%n]-p)*f};
const schritt=w=>w.ds||(w.ds=w.x.reduce((s,_,i)=>s+V(w,i).distanceTo(V(w,i+1)),0)/w.x.length);
// Lage bei Index k, seitlich versetzt (innen positiv, entlang der überhöhten Fahrbahn)
function lage(w,k,ab=0){const ds=schritt(w),pos=ort(w,k),vor=ort(w,k+3/ds).sub(ort(w,k-1/ds)).normalize(),li=new THREE.Vector3(vor.z,0,-vor.x).normalize(),b=wert(w.b,k),
  auf=li.clone().multiplyScalar(Math.sin(b)).add(new THREE.Vector3(0,Math.cos(b),0)).normalize(),quer=li.clone().multiplyScalar(Math.cos(b)).add(new THREE.Vector3(0,-Math.sin(b),0));
 return {pos:pos.addScaledVector(quer,ab),vor,auf,li}}
const MX=new THREE.Matrix4();
function stelle(m,o){const h=o.vor.clone().negate(),re=new THREE.Vector3().crossVectors(o.auf,h).normalize();h.crossVectors(re,o.auf);m.position.copy(o.pos);m.quaternion.setFromRotationMatrix(MX.makeBasis(re,o.auf,h))}

// ---- Rennen: Feld auf dem Oval, Tempo aus der Rundenrechnung, dazu Windschatten, Spurwechsel und Überholen
// 36 Wagen, je neun Ford, Toyota, Dodge und Chevrolet: [Nummer, drei Farben, Marke, Muster, Schriftzug]. Erfundene Farben und Worte, keine echten Fahrer oder Sponsoren;
// 21, 11, 16 und 30 folgen den Vorstellungswagen auf den Fotos, 2 und 12 behalten Simons erste Farben
const FELD=[['21','#0f5fe0','#1a37c4','#0b0c0e','Ford','Ford','SPEEDWAY'], ['11','#6f7276','#4a4c50','#33363a','Toyota','Toyota','SPEEDWAY'], ['16','#e0261c','#e0261c','#0c0d0f','Dodge','Dodge','SPEEDWAY',{dachziffer:'#e6e01c',rand:'#e0261c'}],
 ['2','#d6f21d','#2a49c4','#d8431f','Ford','keil','SPEEDWAY'], ['20','#f2d21e','#14181c','#e23a26','Toyota','zacken','LAP LEADER'], ['31','#6b2bd0','#14181c','#b8f22a','Dodge','blitz','HIGH BANKS'],
 ['12','#d6f21d','#2f6fd6','#14181c','Ford','blitz','OVAL 1,5'], ['19','#f2f2ee','#14181c','#ee7722','Toyota','welle','TOP SPEED'], ['48','#7a3fc0','#e03a8c','#f2f2ee','Dodge','bogen','RACE WEEK'],
 ['5','#1c4fb8','#e8322a','#f2f2ee','Chevrolet','welle','RACING'], ['54','#6a2fa0','#f07a1a','#f2f2ee','Toyota','flammen','LATE BRAKER'], ['24','#e23a26','#14181c','#f2c230','Dodge','streifen','OVAL 1,5'],
 ['17','#1f7a3d','#f2f2ee','#f2c81e','Ford','streifen','GREEN FLAG'], ['45','#14181c','#c9281e','#f2f2ee','Chevrolet','blitz','OVERTIME'], ['8','#7fb8e6','#14306e','#f2f2ee','Dodge','keil','RESTART'],
 ['22','#f2c81e','#c9281e','#14181c','Ford','flammen','FULL THROTTLE'], ['23','#f2f2ee','#2f9d8a','#14181c','Toyota','bogen','SPEEDWAY'], ['1','#2f8fd0','#14306e','#e23a26','Dodge','splitter','FRONT ROW'],
 ['6','#0f2f66','#e2572a','#f2f2ee','Ford','zacken','TURN 1'], ['9','#12806f','#f2f2ee','#f2c230','Chevrolet','keil','TURN 4'], ['33','#3fae2a','#14181c','#f2f2ee','Chevrolet','zacken','GREEN FLAG'],
 ['38','#f07a1a','#14181c','#f2f2ee','Ford','karo','PIT STOP'], ['43','#6fb6ea','#d8362a','#f2f2ee','Toyota','zwei','VICTORY LANE'], ['77','#14181c','#f2a21e','#f2f2ee','Chevrolet','flammen','LAST LAP'],
 ['60','#8a1f2d','#e9d9b8','#c9a13a','Ford','zwei','HERITAGE'], ['42','#e65aa0','#14181c','#f2f2ee','Toyota','splitter','SLIPSTREAM'], ['88','#f2f2ee','#c8261c','#14306e','Chevrolet','waben','SPEEDWAY'],
 ['41','#14181c','#23b06a','#e8f5ec','Ford','waben','NIGHT RACE'], ['67','#1b2430','#3fc0e8','#d6f21d','Toyota','waben','RACING'], ['51','#c86a2a','#2a1a14','#f2e2c0','Dodge','verlauf','BACKSTRETCH'],
 ['10','#f2f2ee','#1f8fd6','#e23a26','Chevrolet','splitter','INFIELD'], ['84','#c8261c','#f2f2ee','#14306e','Chevrolet','streifen','ROUND ONE'], ['47','#0e4f4a','#e8b72a','#f2f2ee','Dodge','welle','WHITE FLAG'],
 ['30','#1c86e0','#125fb8','#0e1114','Chevrolet','Chevrolet','SPEEDWAY'], ['35','#e9dfc6','#2b5d3a','#c9281e','Toyota','verlauf','CAMPGROUND'], ['99','#ffd400','#1d4fc4','#f2f2ee','Dodge','karo','PIT STOP']];
// IndyCar: erfundene Farben, nur die 7 folgt den Fotos
const FELDI=[['7','#f58220','#14171a'],['3','#f2d21e','#14181c'],['10','#1f8fd6','#f2f2ee'],['28','#e8c21a','#b3202a'],['5','#ff7a14','#f2f2ee'],['12','#f2f2ee','#c9281e'],['2','#1c3f94','#e23a26'],['9','#d8431f','#14181c'],
 ['60','#e65aa0','#14181c'],['26','#2f9d5a','#f2f2ee'],['45','#14181c','#e23a26'],['8','#c9281e','#f2f2ee'],['14','#7a1424','#f2f2ee'],['20','#8fd14f','#14181c'],['21','#6a2fa0','#f2f2ee'],['77','#5fd0d8','#14306e']];
const SPUR=3.4;
const nascarBau=([nr,a,b,c,marke,muster,titel,mehr],i,fein)=>Wagenbau.nascar({nr,farben:[a,b,c],marke,muster,titel,stil:i%4,fein:fein===true,...mehr});
// Ovalserien: Länge, Masse und Luftwiderstand der Wagen, Runden, Tempo in der Einführungsrunde, Stärke des Windschattens
const SERIEN={
 NASCAR:{feld:FELD,runden:15,laenge:4.91,masse:1610,kw:455,luft:.62,start:31,sog:.019,streu:.011,bau:nascarBau},
 IndyCar:{feld:FELDI,runden:20,laenge:5.12,masse:815,kw:400,luft:.405,start:36,sog:.026,streu:.010,bau:([nr,...farben],i)=>Wagenbau.indycar({nr,farben,fein:i<2})}};
class Rennen{
 constructor(w,v,serie='NASCAR'){const D=this.D=SERIEN[serie];this.serie=serie;this.w=w;this.vp=v;this.runden=D.runden;const vmax=Math.max(...v);this.ds=schritt(w);this.N=w.x.length;this.autos=D.feld.map((f,i)=>({nr:f[0],farbe:f[1],m:D.bau(f,i),name:'Nummer '+f[0],kurz:serie==='NASCAR'?f[4]:undefined,motor:serie,vmax}));this.neu()}
 neu(){this.t=0;this.ende=null;this.fuehrung=0;this.wechsel=0;const los=this.autos.map(a=>[Math.random(),a]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]);
  los.forEach((a,i)=>{a.s=-(45+Math.floor(i/2)*11+(i%2)*2);a.spur=i%2?-1:0;a.seit=a.spur*SPUR;a.v=this.D.start;a.form=(Math.random()-.5)*this.D.streu-(i*.0002);a.ph=Math.random()*6;a.om=.05+Math.random()*.07;a.ziel=null;a.warte=0});
  this.rang=los.slice();this.boxNeu(this.serie);this.paceNeu()}
 get runde(){return Math.min(this.runden,Math.max(1,Math.floor(this.rang[0].s/(this.N*this.ds))+1))}
 lang(){return this.N*this.ds}
 schritt(dt){this.t+=dt;const R=this.lang(),gruen=this.t>5,A=this.autos,D=this.D,RUNDEN=this.runden;this.vorfall(dt);this.paceLauf(dt);const reihe=this.gelb?this.reihe():null;
  for(const a of A){
   this.boxWunsch(a);if(a.box){this.boxLauf(a,dt);continue}
   if(this.gelb)this.gelbLauf(a,reihe,dt);else{
   let vor=null,gv=1e9;const frei={'-1':true,0:true,1:true};
   for(const b of A){if(b===a)continue;let g=b.s-a.s;g-=Math.round(g/R)*R;const q=Math.abs(b.seit-a.seit);
    if(g>0&&g<gv&&(q<2.3||b.spur===a.spur)){gv=g;vor=b}
    if(g>-8.5-Math.max(0,b.v-a.v)*1.6&&g<9.5+Math.max(0,a.v-b.v)*1.6)for(const s of [-1,0,1])if(Math.abs(b.seit-s*SPUR)<2.7||b.spur===s)frei[s]=false}
   const k=a.s/this.ds,pr=wert(this.vp,k)*(1+a.form+.004*Math.sin(this.t*a.om+a.ph))*(1-(a.spur?.0015:0));
   const sog=vor&&gv<45?D.sog*Math.min(1,(45-gv)/32):0;let ziel=a.ziel!=null?Math.min(Math.max(52,a.v-2.5*dt/.45),pr):gruen?pr*(1+sog):D.start;
   a.warte-=dt;
   const x=a.will?this.x(a):0;if(x>400||x<-690){if(a.spur<1&&frei[a.spur+1]&&a.warte<0){a.spur++;a.warte=1.5}if(this.runde>a.halt+1)ziel*=.95}
   else if(vor&&gv<17&&ziel>vor.v+.15&&a.warte<0&&gruen){const w=[a.spur+1,a.spur-1].filter(s=>frei[s]===true);if(w.length){a.spur=w[0];a.warte=2.2}}
   else if(a.spur&&frei[0]&&a.warte<-1.2&&(!vor||gv>14)&&gruen){let platz=true;for(const b of A){if(b===a||b.spur)continue;let g=b.s-a.s;g-=Math.round(g/R)*R;if(g>-13&&g<18)platz=false}if(platz){a.spur=0;a.warte=2.5}}
   if(vor&&gv<16+Math.max(0,a.v-vor.v)*3){const luft=gv-D.laenge-1.8;ziel=Math.min(ziel,vor.v+luft*(luft>9?.45:.9))}
   const zug=Math.min(6,D.kw*1e3/Math.max(a.v,5)/D.masse)-D.luft*a.v*a.v/D.masse-.15;
   a.b=Math.max(-9,Math.min(ziel>a.v?Math.max(.25,zug)*(1+sog*2):0,(ziel-a.v)*2.2));if(ziel<a.v)a.b=Math.max(-9,(ziel-a.v)*2.2);
   a.v=Math.max(5,a.v+a.b*dt);if(vor&&gv<D.laenge+.5&&Math.abs(vor.seit-a.seit)<2)a.v=Math.min(a.v,vor.v-.6)}
   const zs=a.spur*SPUR,d=zs-a.seit;a.qv=(a.qv||0)+((Math.max(-2.4,Math.min(2.4,d*1.6)))-(a.qv||0))*Math.min(1,dt*5);a.seit+=a.qv*dt}
  this.pace.s+=this.pace.weg;
  for(const a of A){const alt=a.s;if(!a.box)a.weg=a.v*dt;a.s+=a.weg;
   if(a.ziel==null&&a.s>=RUNDEN*R&&alt<RUNDEN*R||a.ziel==null&&this.ende!=null&&Math.floor(a.s/R)>Math.floor(alt/R)){a.ziel=this.fertig=(this.ende==null?0:this.fertig)+1;if(this.ende==null)this.ende=this.t}}
  const vorher=this.rang[0];this.rang=A.slice().sort((a,b)=>(a.ziel??99)-(b.ziel??99)||b.s-a.s);if(this.rang[0]!==vorher&&gruen&&!this.gelb&&this.ende==null)this.wechsel++;
  if(this.ende!=null&&this.t>this.ende+45)this.neu()}
 lauf(dt){for(let r=Math.min(dt,.5);r>0;r-=.04)this.schritt(Math.min(.04,r));
  for(const a of [...this.autos,this.pace]){if(a.box){a.wegname='Oval';this.boxLage(a);continue}const k=a.s/this.ds,ab=-.55*wert(this.w.d,k)+a.seit;a.k=k;a.wegname='Oval';Object.assign(a,lage(this.w,k,ab));
   a.vor=a.vor.clone().addScaledVector(a.li,(a.qv||0)/Math.max(20,a.v)).normalize();stelle(a.m,a);a.m.rolle(a.weg||0)}}
 abstand(i){const a=this.rang[i],b=this.rang[0];if(a.box&&a.ziel==null)return a.box.ph==='dreh'?'Dreher':'Box';if(!i)return this.ende!=null?'Sieger':'Führt';const g=b.s-a.s;return a.ziel!=null&&this.ende!=null?'im Ziel':g>this.lang()?'+'+Math.floor(g/this.lang())+' Rd.':'+'+(g/Math.max(25,a.v)).toLocaleString('de-DE',{minimumFractionDigits:2,maximumFractionDigits:2})}
 // Wagen, der als nächster an der Mauerkamera vorbeikommt; bleibt im Bild, bis er 45 m vorbei ist
 anMauer(z){const R=this.lang(),e=a=>((70+45-a.s)%R+R)%R;return z&&z.s!=null&&!z.box&&e(z)<260?z:this.rang.filter(a=>!a.box).concat(this.rang).slice(0,this.autos.length).map(a=>[e(a),a]).sort((a,b)=>a[0]-b[0])[0][1]}
 nahMauer(m){const R=this.lang();return this.autos.some(a=>!a.box&&((70-a.s)%R+R)%R<m)}
 kampf(){let m=1e9,z=0;for(let i=1;i<9;i++){const g=this.rang[i-1].s-this.rang[i].s+i*1.5;if(g<m){m=g;z=i}}return this.rang[z]}
}
function hell(f){const n=parseInt(f.slice(1),16);return (n>>16)*.3+((n>>8)&255)*.59+(n&255)*.11>125}

// ---- Langstrecke: Hypercars, LMP2 und GT3 zusammen auf dem Infield-Kurs, jeder Wagen mit seinem eigenen Tempo
const KLASSE={HYP:['Hypercar','#e0352b'],P2:['LMP2','#2f7de0'],GT3:['GT3','#2fa24f']};
const LANG=[['Aston Martin Valkyrie','Valkyrie','009','#0c5a44','HYP'],['Peugeot 9X8','Peugeot','94','#c8e02a','HYP'],['Ford GT41','Ford GT41','65','#0f3fae','HYP'],['Porsche 963','Porsche','6','#e0262c','HYP'],['Cadillac V-Series.R','Cadillac','38','#b3966a','HYP'],['BMW M Hybrid V8','BMW','25','#eef2f7','HYP'],['Ferrari 499P','Ferrari','50','#d3121b','HYP'],
 ['Oreca 07 LMP2','Oreca','07','#23292b','P2'],['Oreca 07 Nr. 37','Oreca','37','#c9202c','P2'],['Oreca 07 Nr. 22','Oreca','22','#7d1530','P2'],
 ['BMW M4 GT3','BMW M4','33','#1b1d21','GT3'],['Toyota GR GT3','Toyota','85','#6b707a','GT3'],['Mercedes-AMG GT3','AMG','77','#f07a10','GT3'],['Porsche 911 GT3 R','911','91','#141518','GT3'],['Ford Mustang GT3','Mustang','68','#2a2f7a','GT3'],['Audi R8 LMS GT3','Audi','15','#ea3348','GT3'],['Aston Martin Vantage GT3','Aston','007','#0b6f63','GT3'],['Corvette Z06 GT3.R','Corvette','03','#f2c81e','GT3']];
class Langstrecke{
 constructor(w,daten,hol){this.w=w;this.ds=schritt(w);this.N=w.x.length;this.runden=12;this.autos=LANG.map(([name,kurz,nr,farbe,klasse])=>({name,kurz,nr,farbe,klasse,w,wegname:'Infield',vp:w.wagen[name].flug.v,vmax:Math.max(...w.wagen[name].flug.v),motor:name,d:daten[name],m:hol(name)}));this.neu()}
 neu(){this.t=0;this.ende=null;this.fertig=0;this.wechsel=0;const los=k=>this.autos.filter(a=>a.klasse===k).map(a=>[Math.random(),a]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]);
  this.rang=[...los('HYP'),...los('P2'),...los('GT3')];this.rang.forEach((a,i)=>{a.s=-(30+i*9+({P2:25,GT3:60}[a.klasse]||0));a.k=a.s/this.ds;a.q=i%2?-2.2:2.2;a.v=26;a.form=(Math.random()-.5)*.012;a.ph=Math.random()*6;a.om=.012+Math.random()*.03;a.ziel=null;a.neben=null;a.warte=0;a.weg=0});this.boxNeu('Langstrecke')}
 lang(){return this.N*this.ds}
 get runde(){return Math.min(this.runden,Math.max(1,Math.floor(this.rang[0].s/this.lang())+1))}
 schritt(dt){this.t+=dt;const R=this.lang(),A=this.autos,gruen=this.t>5,AB=2.5;this.vorfall(dt);const deckel=this.fcy();
  // Wer hinter einem Gegner seiner Klasse liegt, fährt eine Spur schneller: hält das Feld zusammen (gewollt vereinfacht)
  for(const a of A){let g=1e9;for(const b of A)if(b!==a&&b.klasse===a.klasse&&b.s>a.s)g=Math.min(g,b.s-a.s);a.jagd=g<1e9&&!this.training?Math.min(.014,.004+g*.00008):0}
  for(const a of A){this.boxWunsch(a);if(a.box){this.boxLauf(a,dt);continue}
   const k=a.s/this.ds,d=wert(this.w.d,k),rand=wert(this.w.g,k)+a.raus,dv=(wert(this.w.d,k+1)-d)/this.ds*a.v;let vor=null,gv=1e9;const nah=[];
   for(const b of A){if(b===a)continue;let g=b.s-a.s;g-=Math.round(g/R)*R;if(g>-7&&g<60)nah.push([b,g]);if(g>0&&g<gv&&(Math.abs(b.q-a.q)<AB-.15||g>7&&Math.abs(b.q-(a.neben?a.q:d))<AB-.15&&g<60)){gv=g;vor=b}}
   const eigen=wert(a.vp,k)*(1+a.form+a.jagd+.016*Math.sin(this.t*a.om+a.ph)),aus=Math.abs(a.q-d),sog=a.neben?.025:vor&&gv<40&&a.v>42?.03*Math.min(1,(40-gv)/25):0;
   let ziel=a.ziel!=null?Math.min(45,eigen):gruen?eigen*(1+sog)*(1-Math.min(.03,.003*aus)):26;ziel=Math.min(ziel,deckel,a.raus>1?32:99);a.warte-=dt;if(this.gelb)a.neben=null;
   // Überholen: Seite mit Platz suchen, danebenfahren, vorbei, zurück auf die Ideallinie
   if(a.neben){let g=a.neben.s-a.s;g-=Math.round(g/R)*R;if(g<-7.5||g>38||a.warte<-9){a.neben=null;a.warte=1.2}}
   else if(vor&&gruen&&!this.gelb&&!a.raus&&gv<9+Math.max(0,a.v-vor.v)*1.6+(a.klasse!==vor.klasse?8:5)&&ziel>vor.v*1.002&&a.warte<0){
    const voraus=Math.min(...[0,8,16,24].map(m=>wert(this.w.g,k+m/this.ds))),frei=[1,-1].map(s=>vor.q+s*(AB+.25)).filter(q=>Math.abs(q)<voraus&&!nah.some(([b,g])=>b!==vor&&g<gv+14&&Math.abs(b.q-q)<AB)).sort((p,q)=>Math.abs(p-a.q)-Math.abs(q-a.q));if(frei.length){a.neben=vor;a.warte=0;a.seite=Math.sign(frei[0]-vor.q)}}
   let qz=d;if(a.neben)qz=a.neben.q+a.seite*(AB+.25);if(!gruen)qz=a.q-dv*dt;
   // Abstand zu jedem Wagen halten, der auf gleicher Höhe fährt
   let lo=-rand,hi=rand,eng=false;for(const [b,g] of nah)if(g<7.5&&g>-7){if(b.q<a.q)lo=Math.max(lo,b.q+AB-.1);else hi=Math.min(hi,b.q-AB+.1);if(g>0&&Math.abs(b.q-a.q)<AB+.1&&(Math.abs(b.q+Math.sign(a.q-b.q)*AB)>rand-.05))eng=b}
   // Von beiden Seiten eingeklemmt oder zu dicht daneben: Der hintere Wagen steckt zurück
   if(!eng)for(const [b,g] of nah)if(g>0&&g<7.5&&Math.abs(b.q-a.q)<(lo>hi?AB+.1:AB-.3)){eng=b;break}
   qz=lo>hi?(lo+hi)/2:Math.max(lo,Math.min(hi,qz));
   if(vor&&vor!==a.neben||vor&&Math.abs(a.q-vor.q)<AB-.2){const luft=gv-5.1-1.6;ziel=Math.min(ziel,luft>0?Math.sqrt(vor.v*vor.v+9*luft):vor.v+luft*1.2)}
   if(eng)ziel=Math.min(ziel,eng.v-2.5);
   const D=a.d,zug=Math.min({HYP:8.5,P2:8,GT3:7}[a.klasse],D.kw*1e3/Math.max(a.v,6)/D.masse)-D.luft*(1-sog*13)*a.v*a.v/D.masse-.15,alt=a.v;
   a.v=Math.max(4,ziel>a.v?Math.min(ziel,a.v+Math.max(.2,zug)*(1+sog*5+a.form+a.jagd)*dt):Math.max(ziel,a.v-24*dt));a.b=(a.v-alt)/dt;
   const rate=(2.4+Math.abs(dv))*dt,z=qz-a.q;a.dq=Math.max(-rate,Math.min(rate,Math.abs(z)<.6?z*Math.min(1,dt*6)+Math.max(-Math.abs(dv)*dt,Math.min(Math.abs(dv)*dt,z)):z))}
  for(const a of A){const alt=a.s;if(!a.box){a.raus=Math.max(0,a.raus-a.v*dt*.17);a.q+=a.dq;const rand=wert(this.w.g,a.s/this.ds)+a.raus;a.q=Math.max(-rand,Math.min(rand,a.q));a.weg=a.v*dt}a.s+=a.weg;
   if(a.ziel==null&&(a.s>=this.runden*R&&alt<this.runden*R||this.ende!=null&&Math.floor(a.s/R)>Math.floor(alt/R))){a.ziel=++this.fertig;a.rd=Math.floor(a.s/R);if(this.ende==null)this.ende=this.t}}
  // Letzte Sicherung gegen Berührungen: nebeneinander seitlich auseinander, am Rand weicht nur der andere, sonst bremst der Hintere
  for(let n=0;n<2;n++)for(const a of A)for(const b of A){if(a===b||a.box||b.box)continue;let g=b.s-a.s;g-=Math.round(g/R)*R;const e=b.q-a.q;if(g<0||g>5.8||Math.abs(e)>2.25)continue;
   const x=(e<0?-1:1)*Math.min(.05,2.25-Math.abs(e)),ra=wert(this.w.g,a.s/this.ds),rb=wert(this.w.g,b.s/this.ds),fa=Math.abs(a.q-x)<ra,fb=Math.abs(b.q+x)<rb;
   if(fa)a.q-=fb?x/2:x;if(fb)b.q+=fa?x/2:x;if(g>3.5||!fa&&!fb)a.v=Math.min(a.v,b.v-2)}
  const erst=this.rang[0];const stand=a=>a.ziel==null?a.s:a.rd*R;this.rang=A.slice().sort((a,b)=>stand(b)-stand(a)||(a.ziel??99)-(b.ziel??99));if(this.rang[0]!==erst&&gruen&&!this.gelb&&this.ende==null)this.wechsel++;
  if(this.ende!=null&&this.t>this.ende+110)this.neu()}
 lauf(dt){for(let r=Math.min(dt,.5);r>0;r-=.04)this.schritt(Math.min(.04,r));
  for(const a of this.autos){if(a.box){this.boxLage(a);continue}const k=a.s/this.ds,d=wert(this.w.d,k);a.k=k;Object.assign(a,a.raus?lageBox(this.w,k,a.q):lage(this.w,k,a.q-d));a.vor=a.vor.clone().addScaledVector(a.li,((a.dq||0)/.04-(wert(this.w.d,k+1)-d)/this.ds*a.v)/Math.max(15,a.v)).normalize();stelle(a.m,a);a.m.rolle(a.weg||0)}}
 // Rückstand auf den Ersten der eigenen Klasse
 abstand(i){const a=this.rang[i],b=this.rang.find(q=>q.klasse===a.klasse);if(a.box&&a.ziel==null)return a.box.ph==='dreh'?'Dreher':'Box';if(a===b)return this.ende!=null&&a.ziel!=null?'Sieger':'Führt';if(a.ziel!=null)return'im Ziel';const g=b.s-a.s;return g>this.lang()?'+'+Math.floor(g/this.lang())+' Rd.':'+'+(g/Math.max(25,a.v)).toLocaleString('de-DE',{minimumFractionDigits:1,maximumFractionDigits:1})}
 // Erster einer Klasse und engster Zweikampf in einer Klasse
 erster(kl){return this.rang.find(a=>a.klasse===kl)}
 kampf(kl){let m=1e9,z=this.erster(kl)||this.rang[0];const R=this.lang(),A=kl?this.autos.filter(a=>a.klasse===kl):this.autos;for(const a of A)for(const b of A)if(a!==b){let g=b.s-a.s;g-=Math.round(g/R)*R;if(g>0&&g+Math.random()*12<m){m=g;z=a}}return z}
}

// ---- Freies Training: dieselben 18 Wagen, jeder für sich mit kurzen Fahrten und Stopps an der Box; gereiht nach der besten Runde
class Training extends Langstrecke{
 neu(){super.neu();this.training=true;this.runden=1e6;this.t=20;this.planGelb=null;this.st={...this.st,zeit:[19,30]};const R=this.lang(),n=this.autos.length,mix=this.autos.map(a=>[Math.random(),a]).sort((p,q)=>p[0]-q[0]).map(q=>q[1]);
  // Vier Wagen stehen zu Beginn an der Box, die übrigen sind über die Runde verteilt unterwegs
  mix.forEach((a,i)=>{a.n=0;a.r0=null;a.best=a.vp&&this.w.wagen[a.name].flug.t[this.N]*(1.006+Math.random()*.02);a.halt=2+Math.floor(Math.random()*5);
   if(i<4){a.s=a.platz/this.w.m*this.ds;a.v=0;this.insBox(a,'stand');a.box.u=i*3.5;a.box.T=24+i*2;a.stopps=1;this.Dsetz(a,BOX.stand)}
   else{const k=(.13+.80*(i-4)/(n-5))*this.N;a.s=k*this.ds;a.q=wert(this.w.d,k);a.v=wert(a.vp,k)*.9}});this.reihen()}
 reihen(){this.rang=this.autos.slice().sort((a,b)=>a.best-b.best)}
 // Gelb gibt es im Training nur auf Knopfdruck, es dauert bis zu einer Minute oder bis zum zweiten Druck
 vorfall(dt){if(this.wunsch)super.vorfall(dt)}
 gelbStart(a){super.gelbStart(a);this.gelb.dauer=60}
 gelbEnde(){if(this.gelb)this.gelb.dauer=0}
 boxWunsch(a){if(!a.box&&a.stopps){a.stopps=0;a.halt=Math.floor(a.s/this.lang())+3+Math.floor(Math.random()*4)}super.boxWunsch(a)}
 schritt(dt){super.schritt(dt);const R=this.lang();for(const a of this.autos){const n=Math.floor(a.s/R);if(n>a.n){const t=this.t-(a.s-n*R)/Math.max(a.v,5);if(a.r0!=null&&t-a.r0<a.best)a.best=t-a.r0;a.r0=t;a.n=n}if(a.box)a.r0=null}this.reihen()}
 abstand(i){const a=this.rang[i],t=a.best,s=t%60;return a.box?'Box':Math.floor(t/60)+':'+(s<9.995?'0':'')+s.toLocaleString('de-DE',{minimumFractionDigits:2,maximumFractionDigits:2})}
 erster(kl){return this.rang.find(a=>a.klasse===kl&&!a.box)||super.erster(kl)}
}

// ---- Wagen im Probelauf, jeder auf seiner Runde
class Probe{
 constructor(name,weg,m,spur,F){Object.assign(this,{name,motor:name,wegname:weg,m,spur,w:F.wege[weg],p:F.wege[weg].wagen[name],s:0,nr:''});this.t=0;this.k=0;this.oval=F.wege.Oval;this.vmax=Math.max(...this.p.flug.v)}
 lauf(dt){const u=this.p.flug.t,N=this.w.x.length;this.t+=dt;if(this.t>=u[N]){this.t-=u[N];this.letzte=u[N]}
  let a=0,b=N;while(b-a>1){const m=(a+b)>>1;u[m]<=this.t?a=m:b=m}const v0=this.p.flug.v[a],v1=this.p.flug.v[(a+1)%N],T=u[a+1]-u[a],z=(this.t-u[a])/T;
  this.wegname=this.w===this.oval?'Oval':'Infield';this.v=v0+(v1-v0)*z;this.k=a+(v0*z+(v1-v0)*z*z/2)/((v0+v1)/2);Object.assign(this,lage(this.w,this.k,this.spur==null?0:-.55*wert(this.w.d,this.k)+this.spur));stelle(this.m,this);this.m.rolle(this.v*dt)}
}

// ---- Feste Kameraplätze aus dem Modell: [Art, x, y, z]; o am Oval, i am Infield-Kurs, t auf den Rängen, b am Kran über der Boxengasse
const TUERME={liste:[],fest(a){const [,x,y,z]=this.liste.find(t=>t[0]===a);return new THREE.Vector3(x,z,-y)}};
function tuerme(w,oval){if(w.tuerme)return w.tuerme;const ds=schritt(w);return w.tuerme=TUERME.liste.filter(t=>t[0]==='o'||t[0]==='i'&&!oval).map(([a,x,y,z])=>{let i=0,m=1e9;w.x.forEach((X,k)=>{const d=Math.hypot(X-x,w.y[k]-y);if(d<m){m=d;i=k}});return{a,i,m,s:i*ds,p:new THREE.Vector3(x,z,-y)}}).filter(t=>t.a==='i'?t.m<40:oval||t.m<95&&w.g[t.i]>5)}
// ---- Kameras. st merkt sich den Zustand einer Kamera; z ist der Wagen im Bild
const KAM={
 'Tribüne'(C,z,st,dt){C.position.copy(TUERME.fest('t'));zoom(C,z,st,dt,17,4,46)},
 'Helikopter'(C,z,st,dt){const h=z.vor.clone();h.y=0;h.normalize();st.h=(st.h||h.clone()).lerp(h,Math.min(1,dt*.8));const p=z.pos.clone().addScaledVector(st.h,-62).addScaledVector(z.li,26);p.y+=46;weich(st,'p',p,dt*2.5);C.position.copy(st.p);C.fov=34;blickauf(C,z.pos,st,dt*6)},
 'Verfolger'(C,z,st,dt){C.position.copy(z.pos).addScaledVector(z.vor,-9.5).addScaledVector(z.auf,3.3);C.fov=52;C.up.copy(z.auf).lerp(new THREE.Vector3(0,1,0),.5).normalize();C.lookAt(z.pos.clone().addScaledVector(z.vor,9).addScaledVector(z.auf,.6))},
 'Bordkamera'(C,z){C.position.copy(z.pos).addScaledVector(z.auf,1.52).addScaledVector(z.vor,-.05);C.fov=66;C.up.copy(z.auf);C.lookAt(z.pos.clone().addScaledVector(z.vor,16).addScaledVector(z.auf,.75))},
 'Mauer'(C,z,st,dt,W){const p=lage(W,70/schritt(W),0),d=wert(W.d,70/schritt(W));C.position.copy(p.pos).addScaledVector(p.li,-(d+9.1));C.position.y+=2.2;zoom(C,z,st,dt,6,6,58)},
 // Kameratürme stehen fest im Modell: der nächste Turm vor dem Wagen übernimmt, lässt ihn vorbeifahren und gibt weiter
 'Strecke'(C,z,st,dt,W){const w=z.wegname==='Oval'?W:z.w,T=tuerme(w,w===W),L=w.x.length*schritt(w),s=z.k*schritt(w),vor=w===W?48:26,ab=t=>Math.abs(((t.s-s-vor)%L+L*1.5)%L-L/2);
  let b=T[0];for(const t of T)if(ab(t)<ab(b))b=t;if(!st.t||st.w!==w||ab(st.t)>ab(b)+14){st.t=b;st.w=w;st.b=null;st.f=null}
  const q=z.pos.clone().sub(st.t.p).setY(0).normalize();C.position.copy(st.t.p).addScaledVector(q,1.1);zoom(C,z,st,dt,w===W?10:9,6,w===W?50:58)},
 // Über der Boxenmauer, schräg vor dem Standplatz; ohne Wagen in der Box ein Blick die Gasse hinunter
 'Boxengasse'(C,z,st,dt,W){if(z&&z.box){const q=lageBox(W,(z.platz+8.2)/W.m,40.5),x=lageBox(W,z.platz/W.m,BOX.stand-1).pos;q.pos.y=4.3;C.position.copy(q.pos);const e=z.pos.distanceTo(x),t=glatt((60-e)/45),b=z.pos.clone().lerp(x,t);b.y+=.7;C.fov=C.aspect<1?64:14+34*glatt((70-e)/60);blickauf(C,b,st,dt*7)}
  else{const b=TUERME.fest('b'),q=lageBox(W,-30/W.m,33).pos;C.position.copy(b).addScaledVector(q.sub(b).normalize(),1.2);C.fov=C.aspect<1?58:40;blickauf(C,lageBox(W,-30/W.m,33).pos,st,dt*3)}},
 'Videowand'(C){C.position.set(9,15,292);C.up.set(0,1,0);C.fov=C.aspect<1?40:33;C.lookAt(2,11,60)}
};
// Freie Kamera um den Wagen: w Winkel (0 = von hinten), h Höhenwinkel, z Abstand; bleibt über der Fahrbahn und vor Mauer und Leitplanke
function rundum(C,z,D,st,dt){const w=z.w,k=z.k,d=wert(w.d,k),c=Math.cos(D.h)*D.z,l0=Math.sin(D.w)*c,r=Math.round(k+w.x.length)%w.x.length,oval=z.wegname==='Oval',li=oval?30:BOX.sperre[0][r]-d-.6,re=oval||wert(w.g,k)>5?d+8.4:BOX.sperre[1][r]+d-.6,ziel=Math.max(-Math.max(1.6,re),Math.min(Math.max(1.6,li),l0));
 st.l=st.l==null?ziel:st.l+(ziel-st.l)*Math.min(1,dt*9);C.position.copy(z.pos).addScaledVector(z.vor,-Math.cos(D.w)*c).addScaledVector(z.li,st.l).addScaledVector(z.auf,.55+Math.sin(D.h)*D.z);C.up.copy(z.auf);C.fov=C.aspect<1?60:46;C.lookAt(z.pos.clone().addScaledVector(z.auf,.5))}
function weich(st,n,p,f){st[n]=st[n]&&st[n].distanceTo(p)<120?st[n].lerp(p,Math.min(1,f)):p.clone()}
function blickauf(C,p,st,f){weich(st,'b',p,f);C.up.set(0,1,0);C.lookAt(st.b)}
function zoom(C,z,st,dt,hoehe,min,max){const e=C.position.distanceTo(z.pos),f=Math.max(min,Math.min(max,2*Math.atan(hoehe/e)*57.3));st.f=st.f?st.f+(f-st.f)*Math.min(1,dt*4):f;C.fov=st.f;blickauf(C,z.pos.clone().addScaledVector(z.vor,-3),st,dt*14)}
// Regie: wechselt von allein Kamera und Wagen
class Regie{
 constructor(folge,klasse=1){this.folge=folge;this.i=-1;this.kl=klasse;this.rest=0;this.st={};this.art=folge[0]}
 lauf(C,dt,autos,ren,W){this.rest-=dt;const G=ren&&ren.gelb,dreh=G&&G.wer&&G!==this.G&&G.wer.box;if(dreh){this.G=G;this.rest=8;this.art='Strecke';this.st={};this.z=G.wer}
  else if(this.rest<=0||!autos.includes(this.z)){this.i=(this.i+1)%this.folge.length;this.art=this.folge[this.i];if(this.art==='Mauer'&&ren&&!ren.nahMauer(700))this.art='Tribüne';this.st={};this.rest=this.art==='Mauer'?9:7+Math.random()*4;
   if(ren&&ren.erster){
    // Langstrecke: Jeder Schnitt wechselt die Klasse, mal zum Führenden, mal zum engsten Kampf
    this.kl=(this.kl+1)%3;const k=Object.keys(KLASSE)[this.kl],e=ren.erster(k);this.z=ren.ende!=null&&ren.t<ren.ende+10&&ren.rang[0].ziel===1?ren.rang[0]:ren.t<16&&!ren.training||ren.ende!=null||Math.random()<.35?e:ren.kampf(k)}
   else if(ren&&ren.ende!=null&&ren.t<ren.ende+14)this.z=ren.rang[0];else if(ren)this.z=ren.t<20||Math.random()<.35?ren.rang[0]:ren.kampf();else this.z=autos[this.i%autos.length];
   // Boxenstopps ins Bild holen, sobald ein Wagen kommt
   const b=ren&&ren.anBox&&!this.warBox?ren.anBox():null;if(b&&Math.random()<.8){this.art='Boxengasse';this.z=b;this.rest=11}this.warBox=!!b&&this.art==='Boxengasse'}
  if(this.art==='Mauer'&&ren)this.z=ren.anMauer(this.z)
  if(this.art==='Boxengasse'&&!this.z.box)this.rest=0;KAM[this.art](C,this.z,this.st,dt,W);C.updateProjectionMatrix()}
}

// ---- Videowand: links Rangliste, rechts Fernsehbild; dazu der Anzeigeturm
class Wand{
 constructor(S,modell,umfeld){const B=59.8,H=23.4,L=16;this.B=B;
  modell.traverse(o=>{if(o.name.startsWith('Videowand Bild')||o.parent&&o.parent.name.startsWith('Videowand Bild'))o.visible=false});
  this.rt=new THREE.WebGLRenderTarget(832,448,{generateMipmaps:false});this.rt.texture.encoding=THREE.sRGBEncoding;this.C=new THREE.PerspectiveCamera(40,(B-L)/H,.5,3000);
  this.c=document.createElement('canvas');this.c.width=384;this.c.height=562;this.t=new THREE.CanvasTexture(this.c);this.t.encoding=THREE.sRGBEncoding;this.t.anisotropy=8;
  this.k=document.createElement('canvas');this.k.width=1024;this.k.height=64;this.kt=new THREE.CanvasTexture(this.k);this.kt.encoding=THREE.sRGBEncoding;
  const f=(b,h,x,y,m,z=48.06)=>{const q=new THREE.Mesh(new THREE.PlaneGeometry(b,h),new THREE.MeshBasicMaterial({map:m}));q.position.set(x,y,z);S.add(q);return q};
  this.bild=f(B-L,H,L/2,21.2,this.rt.texture);f(L,H,-(B-L)/2,21.2,this.t);this.zeile=f(B-L,(B-L)/16,L/2,21.2-H/2+(B-L)/32,this.kt,48.12);
  // Rückseite der großen Wand zeigt dasselbe Bild nach Norden, dazu die weiteren Wände aus umfeld.py
  this.bilder=[this.bild,this.zeile];const rueck=new THREE.Group();rueck.position.z=93.6;rueck.rotation.y=Math.PI;S.add(rueck);
  for(const [b,h,x,y,m,z] of [[B-L,H,L/2,21.2,this.rt.texture,48.06],[L,H,-(B-L)/2,21.2,this.t,48.06],[B-L,(B-L)/16,L/2,21.2-H/2+(B-L)/32,this.kt,48.12]]){const q=new THREE.Mesh(new THREE.PlaneGeometry(b,h),new THREE.MeshBasicMaterial({map:m}));q.position.set(x,y,z);rueck.add(q);if(m!==this.t)this.bilder.push(q)}
  for(const [x,y,z,b,h,g] of umfeld.waende){const q=new THREE.Mesh(new THREE.PlaneGeometry(b,h),new THREE.MeshBasicMaterial({map:this.rt.texture}));q.position.set(x,z,-y);q.rotation.y=Math.PI-g*Math.PI/180;S.add(q);this.bilder.push(q)}
  this.kugeln=this.bilder.map(q=>{q.updateWorldMatrix(true,false);const p=q.getWorldPosition(new THREE.Vector3()),n=new THREE.Vector3(0,0,1).transformDirection(q.matrixWorld);return {s:new THREE.Sphere(p,q.geometry.parameters.width/2),n,w:q.geometry.parameters.width}});
  this.n=document.createElement('canvas');this.n.width=144;this.n.height=1260;this.nt=new THREE.CanvasTexture(this.n);this.nt.encoding=THREE.sRGBEncoding;
  for(let i=0;i<4;i++){const q=new THREE.Mesh(new THREE.PlaneGeometry(3.2,27),new THREE.MeshBasicMaterial({map:this.nt})),a=i*Math.PI/2;q.position.set(172+Math.sin(a)*1.74,18,186+Math.cos(a)*1.74);q.rotation.y=a;S.add(q)}
  this.regie=new Regie(['Verfolger','Strecke','Helikopter','Strecke','Verfolger','Tribüne'],0);this.takt=0;this.uhr=0;this.uhr2=0;this.fr=new THREE.Frustum()}
 lauf(R,S,C,dt,autos,ren,W){
  this.regie.lauf(this.C,dt,autos,ren,W);this.uhr-=dt;if(this.uhr<=0){this.uhr=.3;this.tafel(autos,ren)}
  this.fr.setFromProjectionMatrix(MX.multiplyMatrices(C.projectionMatrix,C.matrixWorldInverse));
  const d=new THREE.Vector3();if(!this.kugeln.some(k=>d.copy(C.position).sub(k.s.center).dot(k.n)>0&&d.length()<k.w*25&&this.fr.intersectsSphere(k.s)))return;if(this.takt++%2)return;
  for(const q of this.bilder)q.visible=false;R.setRenderTarget(this.rt);R.render(S,this.C);R.setRenderTarget(null);for(const q of this.bilder)q.visible=true}
 tafel(autos,ren){const g=this.c.getContext('2d'),dz=(x,n)=>x.toLocaleString('de-DE',{minimumFractionDigits:n,maximumFractionDigits:n});g.fillStyle='#0c1016';g.fillRect(0,0,384,562);g.textBaseline='middle';
  const S='Barlow,Arial,sans-serif',T=(t,x,y,f,h,al='left',c=g)=>{c.font=`700 ${h}px ${S}`;c.fillStyle=f;c.textAlign=al;c.fillText(t,x,y)};
  g.fillStyle=ren?(ren.ende!=null?'#e8ecef':ren.gelb?'#ffc414':ren.t>5?'#1f9d4d':'#e2b714'):'#c8372d';g.fillRect(0,0,384,66);
  T(ren?(ren.ende!=null?'ZIEL':ren.gelb?ren.training?'GELB':`GELB ${ren.runde}/${ren.runden}`:ren.training?'TRAINING':ren.t>5?`RUNDE ${ren.runde}/${ren.runden}`:'EINFÜHRUNG'):'PROBELAUF',192,35,ren&&(ren.ende!=null||ren.gelb||ren.t<=5)?'#101214':'#fff',42,'center');
  if(ren){const n=ren.rang.length,ab=n>20?10*(Math.floor(performance.now()/7000)%Math.ceil(n/10)):0;ren.rang.slice(ab,ab+10).forEach((a,j)=>{const i=ab+j,y=90+j*48.5;if(j%2){g.fillStyle='#161c25';g.fillRect(0,y-24,384,48.5)}T(i+1,46,y+2,'#fff',32,'right');if(a.klasse){g.fillStyle=KLASSE[a.klasse][1];g.fillRect(0,y-24,8,48.5)}schild(g,a,60,y-19,70,38);T(ren.abstand(i),372,y+2,i?'#dfe5ea':'#ffd23a',30,'right')})}
  else autos.slice(0,3).forEach((a,i)=>{const y=110+i*150;T(a.name,20,y,'#fff',a.name.length>14?28:40);T(Math.round(a.v*3.6)+' km/h',20,y+44,'#ffd23a',38);T('Runde '+dz(a.p.flug.t[a.w.x.length],2)+' s',20,y+84,'#aeb8c2',28)});
  this.t.needsUpdate=true;
  const k=this.k.getContext('2d'),z=this.regie.z;if(z){k.fillStyle='#0c1016';k.fillRect(0,0,1024,64);k.fillStyle='#c8372d';k.fillRect(0,0,130,64);T('LIVE',65,34,'#fff',38,'center',k);T(ren&&ren.gelb&&this.uhr2++%20>13?'Gelb: '+ren.gelbText():ren?`${z.kurz||'Nummer'} ${z.nr}, Platz ${ren.rang.indexOf(z)+1}`:z.name,154,34,'#fff',38,'left',k);T(Math.round(z.v*3.6)+' km/h',1004,34,'#ffd23a',38,'right',k);this.kt.needsUpdate=true}
  const n=this.n.getContext('2d');n.fillStyle='#0d1014';n.fillRect(0,0,144,1260);const r=ren?ren.rang:[],zl=Math.max(20,r.length),hz=1260/zl;for(let i=0;i<zl;i++)T(r[i]?r[i].nr:ren?'':'–',72,hz*(i+.52),i?'#ffc21a':'#fff',hz*.95,'center',n);this.nt.needsUpdate=true}
}
function schild(g,a,x,y,b,h){g.fillStyle=a.farbe;g.fillRect(x,y,b,h);g.fillStyle=hell(a.farbe)?'#101214':'#fff';g.textAlign='center';g.font=`700 ${h*.86}px Barlow,Arial,sans-serif`;g.fillText(a.nr,x+b/2,y+h/2+2)}
