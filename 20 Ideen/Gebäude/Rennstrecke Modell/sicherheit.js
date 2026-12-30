// Bewegtes und Vielfaches zur Sicherheit: Reifenstapel, Lichttafeln, Blinklichter des Streckendienstes, Wagen vor dem Museum.
// Lichttafeln nach FIA-Norm 3504-2019: ein Bild mit allen Signalen als LED-Punkte, jede Tafel zeigt einen Ausschnitt daraus.
// D: [x, y, z, Winkel, Kante, Meter auf dem Oval, Meter auf der Infield-Runde, Art, Abstand der Rückanzeige]; Art 1 = Start/Ziel, 2 = Boxeneinfahrt, 3 = Boxenausfahrt
const SIGNAL=['aus','frei','gelb','links','rechts','gruen','blau','weiss','rot','SC','FCY','ziel','ziel2','kreuz'];
const SCHEIN={gelb:0xffc21a,links:0xb08410,rechts:0xb08410,gruen:0x1fe06a,blau:0x2a6cff,weiss:0xdfe8f2,rot:0xff2a1a,SC:0xdfe8f2,FCY:0xffc21a,ziel:0x9aa2aa,ziel2:0x9aa2aa,kreuz:0xa01810};
class Lichttafeln{
 constructor(S,D,boxen,punkt){this.D=[...D,...boxen];this.t=0;this.uhr=0;this.an=this.D.map(()=>'');const n=this.D.length,p=[],ix=[],gl=[];
  for(const [x,y,z,gr,b,,,,ab] of this.D){const g=gr*Math.PI/180,w=Math.PI-g,nx=Math.sin(g),ny=Math.cos(g);
   // vorn die Leuchtfläche, hinten die kleine Anzeige für die Marshals
   for(const [h,q,u] of [[b/2,0,1],[.11,-ab,-1]])for(const [i,e] of [[-1,-1],[1,-1],[1,1],[-1,1]])p.push(x+nx*q+Math.cos(w)*i*h*u,z+e*h,-(y+ny*q)-Math.sin(w)*i*h*u);
   for(const o of [p.length/3-8,p.length/3-4])ix.push(o,o+1,o+2,o,o+2,o+3);gl.push(x+nx*.25,z,-(y+ny*.25))}
  const g=this.g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(n*16),2));g.setIndex(ix);
  this.c=document.createElement('canvas');this.c.width=1024;this.c.height=512;this.k=document.createElement('canvas');this.k.width=this.k.height=32;this.tex=new THREE.CanvasTexture(this.c);this.tex.encoding=THREE.sRGBEncoding;this.tex.anisotropy=4;SIGNAL.forEach((s,i)=>this.zelle(i,s));this.nummern([]);
  const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({map:this.tex,fog:false}));m.frustumCulled=false;S.add(m);
  const h=this.h=new THREE.BufferGeometry();h.setAttribute('position',new THREE.Float32BufferAttribute(gl,3));h.setAttribute('color',new THREE.Float32BufferAttribute(new Float32Array(n*3),3));const q=new THREE.Points(h,new THREE.PointsMaterial({size:5.5,map:punkt,vertexColors:true,transparent:true,opacity:.6,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));q.frustumCulled=false;S.add(q);this.setzen(this.D.map(()=>'frei'))}
 // Zeichnet ein Signal mit 32 x 32 Leuchtpunkten in Feld i
 zelle(i,s){const k=this.k.getContext('2d',{willReadFrequently:true}),F=f=>{k.fillStyle=f;k.fillRect(0,0,32,32)},T=(t,f,h)=>{k.fillStyle=f;k.textAlign='center';k.textBaseline='middle';do k.font=`800 ${h}px "Arial Black",Arial,sans-serif`;while(k.measureText(t).width>31&&--h>6);k.fillText(t,16,17.5)},Y='#ffc814';F('#000');
  if(s==='frei'){k.strokeStyle='#0c7a38';k.lineWidth=2;k.strokeRect(1,1,30,30)}else if(s==='gelb')F(Y);else if(s==='links'||s==='rechts'){k.fillStyle=Y;k.beginPath();const l=s==='links';k.moveTo(l?0:32,0);k.lineTo(l?32:0,l?0:32);k.lineTo(l?0:32,32);k.fill()}else if(s==='gruen')F('#12e05c');else if(s==='blau')F('#1450ff');else if(s==='weiss')F('#f2f6ff');else if(s==='rot')F('#ff1a10');
  else if(s==='SC'){F('#f2f6ff');T('SC','#000',22)}else if(s==='FCY'){F(Y);T('FCY','#000',20)}else if(s==='ziel'||s==='ziel2'){for(let a=0;a<4;a++)for(let b=0;b<4;b++)if((a+b)%2===(s==='ziel'?0:1)){k.fillStyle='#f2f6ff';k.fillRect(a*8,b*8,8,8)}}
  else if(s==='kreuz'){k.strokeStyle='#ff1a10';k.lineWidth=6;k.beginPath();k.moveTo(4,4);k.lineTo(28,28);k.moveTo(28,4);k.lineTo(4,28);k.stroke()}else if(s[0]==='#'){F('#1450ff');T(s.slice(1),'#fff',24)}
  const d=k.getImageData(0,0,32,32).data,g=this.c.getContext('2d'),X=i%8*128,Y0=Math.floor(i/8)*128;g.fillStyle='#050607';g.fillRect(X,Y0,128,128);
  for(let y=0;y<32;y++)for(let x=0;x<32;x++){const o=(y*32+x)*4;if(d[o]+d[o+1]+d[o+2]<30)continue;const h=[d[o],d[o+1],d[o+2]];g.fillStyle=`rgb(${h.map(q=>q*.72|0)})`;g.fillRect(X+x*4,Y0+y*4,4,4);g.fillStyle=`rgb(${h})`;g.beginPath();g.arc(X+x*4+2,Y0+y*4+2,1.95,0,7);g.fill()}}
 // Startnummern für die blaue Flagge
 nummern(l){this.nr=l;l.slice(0,18).forEach((n,i)=>this.zelle(14+i,'#'+n));this.tex.needsUpdate=true}
 setzen(a){const uv=this.g.attributes.uv,co=this.h.attributes.color,f=new THREE.Color();let neu=false;a.forEach((s,i)=>{if(this.an[i]===s)return;this.an[i]=s;neu=true;const z=s[0]==='#'?14+this.nr.indexOf(s.slice(1)):SIGNAL.indexOf(s),u=z%8/8,v=1-Math.floor(z/8)/4,e=.002;for(const o of [0,4])[[u+e,v-.25+e],[u+.125-e,v-.25+e],[u+.125-e,v-e],[u+e,v-e]].forEach((q,j)=>uv.setXY(i*8+o+j,...q));f.setHex(SCHEIN[s[0]==='#'?'blau':s]||0).convertSRGBToLinear();co.setXYZ(i,f.r,f.g,f.b)});if(neu)uv.needsUpdate=co.needsUpdate=true}
 // Welches Signal jede Tafel gerade zeigt, noch ohne Blinken
 signale(ren){const D=this.D;if(!ren)return D.map(()=>'frei');const lang=!ren.D,N=ren.lang(),G=ren.gelb,P=D.map(d=>{const m=lang?d[6]:d[5];return m<0?-1:m/ren.w.m*ren.ds}),rest=(a,b)=>((a-b)%N+N)%N,vor=!G&&ren.t>5&&(ren.t<15||ren.gruenT!=null&&ren.t-ren.gruenT<10);
  let dopp=-1;const w=G&&G.wer;if(w&&w.box&&w.box.ph==='dreh'){let e=1e9;P.forEach((p,i)=>{if(p<0||D[i][7]>1)return;const q=rest(w.s,p);if(q<e){e=q;dopp=i}})}
  return D.map((d,i)=>{const art=d[7],p=P[i];if(art===2)return G&&!G.offen?'kreuz':'frei';if(art===3)return G&&G.ph==='sammeln'?'rot':'gruen1';if(p<0)return'aus';
   if(ren.ende!=null)return art===1?'ziel':'frei';if(ren.t<=5)return'gelb1';if(G)return i===dopp?'doppel':lang?'FCY':'gelb';
   if(art===1&&ren.rang[0].s>=(ren.runden-1)*N)return'weiss';if(vor)return'gruen';
   // Blau: Ein Wagen fährt auf die Tafel zu und wird gleich überrundet oder, auf dem Infield-Kurs, von einem deutlich schnelleren Wagen überholt
   for(const a of ren.autos){if(a.box||rest(p,a.s)>(lang?90:170))continue;for(const b of ren.autos)if(b!==a&&!b.box&&(b.s-a.s>N*.5&&!ren.training||lang&&(ren.training||ren.t>75&&a.klasse!==b.klasse)&&ren.w.wagen[a.name].flug.t[ren.N]-ren.w.wagen[b.name].flug.t[ren.N]>2)&&rest(a.s,b.s)<(lang?45:70))return'#'+a.nr}
   return'frei'})}
 lauf(dt,ren){this.t+=dt;this.uhr-=dt;if(ren!==this.ren||this.uhr<=0){if(ren&&ren!==this.ren)this.nummern(ren.autos.map(a=>a.nr));if(ren!==this.ren)this.an.fill('');this.ren=ren;this.uhr=.12;this.soll=this.signale(ren)}
  const an=this.t%.5<.25,an3=this.t%.34<.17;this.setzen(this.soll.map(s=>s==='doppel'?(an3?'links':'rechts'):s==='ziel'?(an?'ziel':'ziel2'):s==='gelb'||s==='FCY'||s==='gruen'?(an?s:'aus'):s==='gelb1'?'gelb':s==='gruen1'?'gruen':s[0]==='#'?(an?s:'blau'):s))}
}
// Flaggen, die Marshals an den Posten und im Starterstand schwenken; jeder Posten zeigt dasselbe wie seine Lichttafel.
// D: [x, y, z der Schulter, Winkel des Postens, Seite der anfahrenden Wagen, Nummer der Lichttafel (-1 = Start/Ziel)]
const TUCH={gelb:'#ffd21e',blau:'#41b6e6',gruen:'#12a84a',weiss:'#f4f4f0',schwarz:'#15171a',arm:'#ec6b1a',stock:'#d8d0bc'};
class Schwenker{
 constructor(U,S,D,tafeln){this.D=D;this.L=tafeln;this.t=0;this.start=tafeln.D.findIndex(d=>d[7]===1);this.B=8;this.H=6;const n=D.length*2*(this.B*this.H+8)*6;this.f={};for(const k in TUCH)this.f[k]=Wagenbau.linear(TUCH[k]);
  const g=this.g=new THREE.BufferGeometry();for(const k of ['position','normal','color'])g.setAttribute(k,new THREE.BufferAttribute(new Float32Array(n*3),3).setUsage(THREE.DynamicDrawUsage));g.setDrawRange(0,0);
  const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.8,side:THREE.DoubleSide});U.patch(m);const q=this.m=new THREE.Mesh(g,m);q.frustumCulled=false;S.add(q)}
 // Aus dem Signal der Tafel: Farbe, Zahl der Flaggen, geschwenkt oder still gehalten
 flagge(s){return s==='doppel'?['gelb',2,1]:s==='gelb'||s==='FCY'?['gelb',1,1]:s==='gelb1'?['gelb',1,0]:s==='gruen'?['gruen',1,1]:s==='weiss'?['weiss',1,1]:s==='ziel'?['ziel',1,1]:s[0]==='#'?['blau',1,1]:null}
 viereck(a,b,c,d,f){const P=this.g.attributes.position.array,N=this.g.attributes.normal.array,F=this.g.attributes.color.array,u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],v=[d[0]-a[0],d[1]-a[1],d[2]-a[2]],n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],l=Math.hypot(...n)||1;
  for(const p of [a,b,c,a,c,d]){const i=this.i;P[i]=p[0];P[i+1]=p[1];P[i+2]=p[2];N[i]=n[0]/l;N[i+1]=n[1]/l;N[i+2]=n[2]/l;F[i]=f.r;F[i+1]=f.g;F[i+2]=f.b;this.i+=3}}
 lauf(dt,ren){this.t+=dt;this.i=0;const soll=this.L.soll;if(ren&&soll)this.D.forEach((d,j)=>{const f=this.flagge(soll[d[5]<0?this.start:d[5]]||'aus');if(!f)return;for(let k=0;k<f[1];k++)this.eine(d,f[0],f[2],this.t*5.2+j*1.7+k*Math.PI,k*.42,!!(ren.st&&ren.st.paar))});
  this.g.setDrawRange(0,this.i/3);this.m.visible=this.i>0;if(this.i)for(const k of ['position','normal','color'])this.g.attributes[k].needsUpdate=true}
 // Der Stock zeigt zur Strecke und schwingt auf und ab, das Tuch weht der Bewegung hinterher. Von vorn sehen die Fahrer die volle Fläche
 eine([x,y,z,w,an],farbe,wedel,ph,neben,streif){const c=Math.cos(w*Math.PI/180),s=Math.sin(w*Math.PI/180),welt=(u,v,h)=>{const X=u+an*neben;return[x+X*c-v*s,z+h,-(y+X*s+v*c)]};
  const phi=wedel?.18+.62*Math.sin(ph):.25,tempo=wedel?Math.cos(ph):0,cp=Math.cos(phi),sp=Math.sin(phi),B=this.B,H=this.H,q=(l,h,u=0)=>welt(u,l*cp-h*sp,l*sp+h*cp);
  for(const [a,b,r,f] of [[0,.58,.045,'arm'],[.5,1.77,.013,'stock']]){const e=[[r,r],[-r,r],[-r,-r],[r,-r]];e.forEach(([h,u],i)=>{const [h2,u2]=e[(i+1)%4];const w=a?0:-an*neben;this.viereck(q(a,h,u+w),q(b,h,u),q(b,h2,u2),q(a,h2,u2+w),this.f[f])})}
  // Tuch 100 x 80 cm: hängt ohne Bewegung, stellt sich beim Schwung quer zum Stock auf die Rückseite
  const seite=wedel?-Math.tanh(tempo*3):-1,punkt=(i,k)=>{const l=1.75-.80*(1-k/H),t=i/B*1.0,W=.07*Math.sin(ph*2.6+i*1.1+k*.35)*(i/B),zug=1-.18*Math.abs(tempo);return q(l-.12*(1-zug)*t-.10*(1-Math.abs(seite))*t,seite*t*(.35+.65*Math.abs(seite))*zug,W+.45*t*(1-Math.abs(seite)))};
  for(let i=0;i<B;i++)for(let k=0;k<H;k++){let f=this.f[farbe]||this.f.weiss;if(farbe==='ziel')f=this.f[(Math.floor(i/2)+Math.floor(k/2))%2?'schwarz':'weiss'];if(farbe==='blau'&&streif&&Math.abs(i/B-k/H)<.16)f=this.f.gelb;this.viereck(punkt(i,k),punkt(i+1,k),punkt(i+1,k+1),punkt(i,k+1),f)}}
}
class Sicherheit{
 constructor(U,S,D,wagen,boxen=[]){this.t=0;const M=new THREE.Matrix4(),n=D.reifen.length/2,g=new THREE.CylinderGeometry(.32,.32,1,9,5),p=g.attributes.position;
  // fünf Reifen je Stapel: an den Fugen etwas schmaler
  for(let i=0;i<p.count;i++){const h=p.getY(i);if(Math.abs(h)<.49&&Math.hypot(p.getX(i),p.getZ(i))>.1){p.setX(i,p.getX(i)*.94);p.setZ(i,p.getZ(i)*.94)}}g.translate(0,.5,0);g.computeVertexNormals();
  const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.95,flatShading:true});U.patch(m);const q=new THREE.InstancedMesh(g,m,n),f=['#d8d8d4','#b8322a','#26282b'].map(x=>Wagenbau.linear(x));
  for(let i=0;i<n;i++){q.setMatrixAt(i,M.makeTranslation(D.reifen[2*i],0,-D.reifen[2*i+1]));q.setColorAt(i,f[Math.floor(i/8)%6===1?0:Math.floor(i/8)%6===4?1:2])}q.frustumCulled=false;S.add(q);
  const c=document.createElement('canvas');c.width=c.height=64;const G=c.getContext('2d'),v=G.createRadialGradient(32,32,0,32,32,32);v.addColorStop(0,'rgba(255,255,255,1)');v.addColorStop(.3,'rgba(255,255,255,.35)');v.addColorStop(1,'rgba(255,255,255,0)');G.fillStyle=v;G.fillRect(0,0,64,64);
  const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.Float32BufferAttribute(D.blink.flatMap(([x,y,z])=>[x,z,-y]),3));this.blitz=new THREE.Points(b,new THREE.PointsMaterial({size:4.5,map:this.punkt=new THREE.CanvasTexture(c),color:0xffa01e,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));this.blitz.visible=false;this.blitz.frustumCulled=false;S.add(this.blitz);this.tafeln=new Lichttafeln(S,D.tafeln,boxen,this.punkt);this.schwenker=new Schwenker(U,S,D.schwenk,this.tafeln);
  if(wagen){const [x,y,z,w]=wagen,a=Wagenbau.nascar({nr:'1',farben:['#b8322a','#f2f2ee','#1f3550'],marke:'Dodge',muster:'zwei',titel:'HERITAGE'});if(a.innen)a.innen.visible=false;a.position.set(x,z,-y);a.rotation.order='YXZ';a.rotation.y=w*Math.PI/180;a.rotation.x=-.16;S.add(a)}}
 lauf(dt,ren){this.t+=dt;const G=ren&&ren.gelb;this.blitz.visible=!!(G&&this.t%.6<.3);this.tafeln.lauf(dt,ren);this.schwenker.lauf(dt,ren)}
}
