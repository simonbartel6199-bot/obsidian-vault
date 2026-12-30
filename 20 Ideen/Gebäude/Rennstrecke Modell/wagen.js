// Die drei Wagen als 3D-Modelle, nach Simons Fotos vereinfacht. Lokale Achsen: x rechts, y oben, −z vorn; Boden y = 0; Maße in m.
const Wagenbau=(()=>{
const linear=f=>new THREE.Color(f).convertSRGBToLinear();
// Weiche Kurve ohne Überschwinger durch [z, Wert]
function kurve(p){const n=p.length,h=[],d=[],m=[];
 for(let i=0;i<n-1;i++){h[i]=p[i+1][0]-p[i][0];d[i]=(p[i+1][1]-p[i][1])/h[i]}
 m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:2*d[i-1]*d[i]/(d[i-1]+d[i]);
 return z=>{if(z<=p[0][0])return p[0][1];if(z>=p[n-1][0])return p[n-1][1];let i=0;while(z>p[i+1][0])i++;
  const t=(z-p[i][0])/h[i],a=t*t,b=a*t;return p[i][1]*(2*b-3*a+1)+h[i]*m[i]*(b-2*a+t)+p[i+1][1]*(3*a-2*b)+h[i]*m[i+1]*(b-a)}}
// Lack: ein Bild mit fünf Ansichten (links, rechts, oben, vorn, hinten), gezeichnet in Metern
const LG=5.3,HO=1.35,BR=2.1,GH=HO*3+BR;
class Lack{
 constructor(s){this.s=s;this.c=document.createElement('canvas');this.c.width=Math.round(LG*s);this.c.height=Math.round(GH*s);this.g=this.c.getContext('2d')}
 // Ansicht a, Ort (p, q) in m -> Bildpunkt. links/rechts: z, y; oben: z, x; vorn/hinten: x, y
 px(a,p,q){const L=LG/2,B=BR/2;const [u,v]=a==='links'?[p+L,HO-q]:a==='rechts'?[L-p,2*HO-q]:a==='oben'?[p+L,2*HO+B-q]:a==='vorn'?[B-p,GH-q]:[BR+.2+B+p,GH-q];return [u*this.s,v*this.s]}
 feld(a){const f={links:[0,0,LG,HO],rechts:[0,HO,LG,HO],oben:[0,2*HO,LG,BR],vorn:[0,GH-HO,BR,HO],hinten:[BR+.2,GH-HO,BR,HO]}[a];return f.map(x=>x*this.s)}
 innen(a,f){for(const e of a==='seiten'?['links','rechts']:[a]){const g=this.g;g.save();g.beginPath();g.rect(...this.feld(e));g.clip();f(e);g.restore()}}
 grund(f){this.g.fillStyle=f;this.g.fillRect(0,0,this.c.width,this.c.height)}
 weg(e,p){this.g.beginPath();p.forEach((q,i)=>{const [x,y]=this.px(e,...q);i?this.g.lineTo(x,y):this.g.moveTo(x,y)})}
 flaeche(a,f,p){this.innen(a,e=>{this.weg(e,p);this.g.closePath();this.g.fillStyle=f;this.g.fill()})}
 strich(a,f,b,p){this.innen(a,e=>{this.weg(e,p);this.g.strokeStyle=f;this.g.lineWidth=b*this.s;this.g.lineJoin='round';this.g.stroke()})}
 kreis(a,f,p,q,r){this.innen(a,e=>{const [x,y]=this.px(e,p,q);this.g.beginPath();this.g.arc(x,y,r*this.s,0,7);this.g.fillStyle=f;this.g.fill()})}
 // Schrift steht in jeder Ansicht richtig herum; dreh in Grad im Uhrzeigersinn
 text(a,t,p,q,h,f,o={}){this.innen(a,e=>{const g=this.g,[x,y]=this.px(e,p,q);g.translate(x,y);g.rotate((o.dreh||0)*Math.PI/180);if(o.schraeg)g.transform(1,0,-o.schraeg,1,0,0);
  g.font=`800 ${h*this.s}px "Arial Black",Arial,sans-serif`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
  for(const [w,k] of o.rand||[]){g.strokeStyle=w;g.lineWidth=k*this.s;g.strokeText(t,0,0)}g.fillStyle=f;g.fillText(t,0,0)})}
 textur(){const t=new THREE.CanvasTexture(this.c);t.encoding=THREE.sRGBEncoding;t.anisotropy=4;return t}
}
// Haut über Querschnitte. quer(z) liefert Punkte von unten Mitte über die rechte Seite bis oben Mitte.
function haut(zs,quer,mitte=true){
 const pos=[],idx=[],R=zs.map(z=>{const h=quer(z);return mitte?h.concat(h.slice(1,-1).reverse().map(([x,y])=>[-x,y])):h}),K=R[0].length;
 R.forEach((r,i)=>r.forEach(([x,y])=>pos.push(x,y,zs[i])));
 for(let i=0;i<zs.length-1;i++)for(let j=0;j<K;j++){const a=i*K+j,b=i*K+(j+1)%K,c=a+K,d=b+K;idx.push(a,b,c,b,d,c)}
 for(const [i,um] of [[0,1],[zs.length-1,0]]){const m=pos.length/3,r=R[i];pos.push(r.reduce((s,q)=>s+q[0],0)/K,r.reduce((s,q)=>s+q[1],0)/K,zs[i]);
  for(let j=0;j<K;j++){const a=i*K+j,b=i*K+(j+1)%K;um?idx.push(m,b,a):idx.push(m,a,b)}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();return g}
// Jedes Dreieck holt seine Farbe aus der Ansicht, der es am meisten zugewandt ist
function bemalen(geo,L){const g=geo.index?geo.toNonIndexed():geo,p=g.attributes.position,uv=[],A=new THREE.Vector3(),B=A.clone(),C=A.clone();
 for(let i=0;i<p.count;i+=3){A.fromBufferAttribute(p,i);B.fromBufferAttribute(p,i+1);C.fromBufferAttribute(p,i+2);
  const n=B.clone().sub(A).cross(C.clone().sub(A)).normalize(),x=Math.abs(n.x),y=Math.abs(n.y),z=Math.abs(n.z);
  const a=z>x&&z>y*.9?(n.z<0?'vorn':'hinten'):x>y*.85?(n.x<0?'links':'rechts'):'oben';
  for(const q of [A,B,C]){const [u,v]=a==='oben'?L.px(a,q.z,q.x):a==='links'||a==='rechts'?L.px(a,q.z,q.y):L.px(a,q.x,q.y);uv.push(u/L.c.width,1-v/L.c.height)}}
 g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));return g}
const stufen=(a,b,n)=>Array.from({length:n+1},(_,i)=>a+(b-a)*i/n);
// Schwarze und farbige Kleinteile sammeln, damit ein Wagen wenige Zeichenaufrufe braucht
class Teile{
 constructor(){this.p=[];this.n=[];this.f=[]}
 geo(g,farbe){g=g.index?g.toNonIndexed():g;const c=linear(farbe);this.p.push(...g.attributes.position.array);this.n.push(...g.attributes.normal.array);for(let i=0;i<g.attributes.position.count;i++)this.f.push(c.r,c.g,c.b);return this}
 kiste(f,x0,x1,y0,y1,z0,z1,dreh=0){const g=new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0);if(dreh)g.rotateX(dreh);g.translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);return this.geo(g,f)}
 stab(f,a,b,r){const A=new THREE.Vector3(...a),B=new THREE.Vector3(...b),d=B.clone().sub(A),g=new THREE.CylinderGeometry(r,r,d.length(),6);
  g.applyMatrix4(new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize())));g.translate((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2);return this.geo(g,f)}
 // Platte: Umriss [z, y], Dicke in x
 platte(f,x,d,um){const s=new THREE.Shape(um.map(([z,y])=>new THREE.Vector2(z,y))),g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false});g.rotateY(-Math.PI/2);g.translate(x+d/2,0,0);return this.geo(g,f)}
 netz(mat){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(this.n,3));g.setAttribute('color',new THREE.Float32BufferAttribute(this.f,3));return new THREE.Mesh(g,mat)}
}
// Rad: Reifen mit gemalter Flanke und Felge
const radbild={};
function radtextur(art){if(radbild[art])return radbild[art];const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d'),K=(f,r)=>{g.fillStyle=f;g.beginPath();g.arc(128,128,r,0,7);g.fill()};
 g.fillStyle='#17181a';g.fillRect(0,0,256,256);K('#17181a',128);
 const [flanke,felge,ring,speichen]={NASCAR:['#17181a','#101113','#8c9096',10],Hypercar:['#b58a5e','#0c0d0f','#1c1e21',7],IndyCar:['#17181a','#141518','#e87b18',10]}[art];
 K(flanke,122);K('#17181a',art==='Hypercar'?100:92);K(ring,art==='Hypercar'?98:90);K('#060708',art==='Hypercar'?93:84);
 g.strokeStyle=art==='NASCAR'?'#4a4e54':'#33363b';g.lineWidth=art==='Hypercar'?15:9;for(let i=0;i<speichen;i++){const a=i/speichen*6.2832;g.beginPath();g.moveTo(128,128);g.lineTo(128+88*Math.cos(a),128+88*Math.sin(a));g.stroke()}
 K(felge,20);K('#b9a27a',9);
 if(art!=='Hypercar'){g.strokeStyle=art==='NASCAR'?'#d8c53a':'#f4f4f4';g.lineWidth=9;for(const a of [.3,3.44]){g.beginPath();g.arc(128,128,107,a,a+1.15);g.stroke()}}
 const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=4;return radbild[art]=t}
// Innenraum, nur bei der Fahrt im Cockpit sichtbar: Armaturen, Dachsäulen, Lenkrad
function innenraum(w,b,oben,z,x,lenk,saeulen){const t=new Teile(),D=0x17191c;t.kiste(D,-b,b,.12,oben,z-.12,z+.12).kiste(0x24282c,-b,b,oben-.03,oben+.01,z-.2,z+.14);
 for(const [a,c] of saeulen)for(const s of [-1,1])t.stab(D,[s*a[0],a[1],a[2]],[s*c[0],c[1],c[2]],.028);
 for(const [,c] of saeulen)t.kiste(D,-c[0]-.03,c[0]+.03,c[1]-.03,c[1]+.06,c[2]-.02,c[2]+.12);
 const g=new THREE.TorusGeometry(.15,.016,6,24);g.scale(1.1,.8,1);g.rotateX(-.35);g.translate(x,lenk,z+.24);t.geo(g,0x2c3035).kiste(0x2c3035,x-.14,x+.14,lenk-.02,lenk+.02,z+.23,z+.25);
 w.innen=t.netz(kleinteil());w.innen.visible=false;w.add(w.innen);return w}
function rad(r,b){const g=new THREE.CylinderGeometry(r,r,b,28),u=g.attributes.uv;for(let i=0;i<29*2;i++)u.setXY(i,.02,.02);g.rotateZ(Math.PI/2);return g}
let ENV=null,schattenbild=null;
function umgebung(R){ // schlichter Himmel zum Spiegeln im Lack
 const s=new THREE.Scene(),k=new THREE.Mesh(new THREE.SphereGeometry(50,24,16),new THREE.ShaderMaterial({side:THREE.BackSide,vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'varying vec3 p;void main(){float h=p.y;vec3 c=h>0.?mix(vec3(.72,.82,.9),vec3(.2,.4,.68),pow(h,.5)):vec3(.10,.11,.10);c+=smoothstep(.93,.99,dot(p,normalize(vec3(-.5,.7,.5))))*vec3(1.1);gl_FragColor=vec4(c,1.);\n#include <encodings_fragment>\n}'}));
 s.add(k);const p=new THREE.PMREMGenerator(R);ENV=p.fromScene(s,.02).texture;p.dispose();
 const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),v=g.createRadialGradient(32,32,12,32,32,32);v.addColorStop(0,'rgba(0,0,0,.62)');v.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=v;g.fillRect(0,0,64,64);schattenbild=new THREE.CanvasTexture(c)}
const stoff={};
const kleinteil=()=>stoff.k||(stoff.k=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.55,envMap:ENV,envMapIntensity:.5,side:THREE.DoubleSide}));
const leuchte=()=>stoff.l||(stoff.l=new THREE.MeshBasicMaterial({vertexColors:true}));
const glas=()=>stoff.g||(stoff.g=new THREE.MeshStandardMaterial({color:linear(0x1d2a33),roughness:.05,envMap:ENV,transparent:true,opacity:.42,side:THREE.DoubleSide,depthWrite:false}));
function fertig(art,koerper,lack,teile,licht,raeder){
 const w=new THREE.Group(),m=new THREE.MeshStandardMaterial({map:lack.textur(),roughness:.36,envMap:ENV,envMapIntensity:.55});
 for(const g of koerper)w.add(new THREE.Mesh(bemalen(g,lack),m));w.add(teile.netz(kleinteil()));if(licht)w.add(licht.netz(leuchte()));
 const rm=stoff['r'+art]||(stoff['r'+art]=new THREE.MeshStandardMaterial({map:radtextur(art),roughness:.8}));
 w.raeder=raeder.map(([x,z,r,b])=>{const k=stoff.f||(stoff.f={}),n=r+'/'+b,q=new THREE.Mesh(k[n]||(k[n]=rad(r,b)),rm);q.position.set(x,r,z);q.r=r;w.add(q);return q});
 const s=new THREE.Mesh(stoff.s||(stoff.s=new THREE.PlaneGeometry(2.7,5.9)),stoff.sm||(stoff.sm=new THREE.MeshBasicMaterial({map:schattenbild,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})));
 s.rotation.x=-Math.PI/2;s.position.y=.03;w.add(s);w.rolle=weg=>{for(const q of w.raeder)q.rotation.x-=weg/q.r};w.art=art;return w}

// ---- NASCAR (Next Gen): 4,91 x 2,00 x 1,28 m, Radstand 2,79 m
const N={};
function nascar(o){const Z=[-1.42,1.374];
 if(!N.geo){const b=kurve([[-2.45,.17],[-2.2,.13],[1.7,.13],[2.45,.36]]),w=kurve([[-2.45,.80],[-2.33,.92],[-2,.985],[-1.4,.998],[0,.975],[1.4,.998],[2.1,.97],[2.45,.90]]),
  d=kurve([[-2.45,.60],[-2.36,.68],[-1.9,.78],[-1.05,.90],[-.3,.87],[.8,.88],[1.5,.93],[2.0,.95],[2.42,.95],[2.45,.93]]),
  r=kurve([[-2.45,.62],[-2.36,.71],[-1.9,.82],[-1.06,.945],[-.98,.97],[-.36,1.235],[.1,1.28],[.5,1.275],[1.0,1.205],[1.85,.985],[2.0,.965],[2.45,.945]]),
  gx=kurve([[-2.45,.6],[-1.1,.78],[-.4,.80],[1.2,.76],[1.9,.66],[2.45,.66]]),rx=kurve([[-2.45,.35],[-1.05,.62],[-.36,.56],[.6,.55],[1.1,.54],[1.9,.52],[2.45,.4]]);
  const zs=[-2.45,-2.42,-2.38,-2.3,-2.2,...stufen(-2.05,-1.15,6),-1.06,-.98,...stufen(-.85,2.3,27),2.42,2.45];
  N.geo=haut(zs,z=>{const B=b(z),W=w(z),D=d(z),T=r(z),g=gx(z),x=rx(z),e=Math.max(D+.012,T-.045),s=Math.max(g+.03,W*.93);
   return[[0,B],[W*.95,B],[W*.985,B+.14],[W,.5*(B+D)],[W*.985,D-.10],[s,D-.015],[g,D+.01],[(g+x)/2+.025,(D+e)/2+.01],[x,e],[x*.55,T-.008],[0,T]]})}
 const L=new Lack(o.fein?340:170),[f1,f2,f3]=o.farben;L.grund(f1);
 // Haube, Schweller und Heckecken in der Zweitfarbe, roter Bogen über dem Vorderrad
 L.flaeche('oben',f2,[[-2.65,-1.05],[-2.2,-1.05],[-1.02,-.80],[-1.02,.80],[-2.2,1.05],[-2.65,1.05]]);
 L.flaeche('seiten',f2,[[-2.65,.62],[-2.2,.62],[-1.75,.80],[-1.0,.9],[-1.0,1.35],[-2.65,1.35]]);
 L.strich('seiten',f3,.06,[[-2.12,.12],[-2.06,.45],[-1.88,.70],[-1.55,.82],[-1.1,.86],[-.45,.865]]);
 L.flaeche('seiten',f2,[[-1.0,.20],[1.0,.27],[1.0,.10],[-1.0,.10]]);L.flaeche('seiten',f2,[[1.78,.42],[2.2,.55],[2.65,.68],[2.65,0],[1.78,0]]);
 L.strich('seiten',f3,.025,[[-.15,.47],[.9,.63],[1.9,.72]]);
 L.flaeche('seiten','#121417',[[-2.65,.16],[2.65,.16],[2.65,0],[-2.65,0]]);
 // Scheiben
 L.flaeche('oben','#1b242b',[[-1.0,-.74],[-.40,-.60],[-.40,.60],[-1.0,.74]]);L.flaeche('oben','#1b242b',[[1.0,-.50],[1.82,-.50],[1.82,.50],[1.0,.50]]);
 L.strich('oben','#e9ecee',.03,[[-.44,-.56],[-.44,.56]]);
 L.flaeche('seiten','#14191d',[[-.62,.915],[-.12,1.19],[.62,1.215],[1.05,1.14],[1.52,.965],[1.40,.93]]);
 L.strich('seiten','#0a0c0e',.09,[[.62,.91],[.66,1.24]]);L.strich('seiten',f1,.045,[[-.72,.89],[-.15,1.22]]);
 for(let i=0;i<7;i++)L.strich('seiten','#30363b',.012,[[-.1+i*.1,.93],[-.1+i*.1,1.18]]);
 // Radhäuser
 for(const z of Z){L.kreis('seiten','#08090a',z,.34,.425)}
 // Startnummer auf Tür und Dach, Schriftzug auf der Flanke
 const rand=[[o.rand||'#c9ced6',.075],['#ffffff',.045]];
 L.text('seiten',o.nr,-.42,.545,.50,o.ziffer||'#101214',{rand,schraeg:.2});
 L.text('oben',o.nr,.25,0,.80,o.ziffer||'#101214',{rand,dreh:90});
 L.text('seiten','SPEEDWAY',.62,.75,.185,'#f6f6f2',{rand:[['#101214',.085]],schraeg:.1,dreh:0});
 L.text('oben','OVAL 1,5',-1.72,0,.26,'#f6f6f2',{dreh:90});L.text('oben','SPEEDWAY',2.17,0,.17,'#101214',{dreh:90});
 // Front und Heck
 L.innen('vorn',()=>{});L.flaeche('vorn',f2,[[-1.05,.60],[1.05,.60],[1.05,1.35],[-1.05,1.35]]);L.flaeche('vorn','#15181b',[[-.62,.60],[.62,.60],[.52,.44],[-.52,.44]]);L.flaeche('vorn','#0b0c0e',[[-.45,.37],[.45,.37],[.45,.19],[-.45,.19]]);
 for(const s of [-1,1]){L.flaeche('vorn','#22272c',[[s*.64,.60],[s*1.0,.62],[s*1.0,.50],[s*.66,.50]]);L.strich('vorn','#eef6ff',.022,[[s*.68,.575],[s*.96,.592]]);L.flaeche('vorn','#15181b',[[s*.55,.36],[s*.9,.38],[s*.84,.2],[s*.55,.2]]);}
 L.flaeche('seiten','#23282d',[[-2.65,.62],[-2.14,.64],[-2.2,.54],[-2.65,.50]]);L.strich('seiten','#eef6ff',.02,[[-2.42,.60],[-2.2,.61]]);
 L.flaeche('hinten',f2,[[-1.05,.70],[-.55,.62],[.55,.62],[1.05,.70],[1.05,0],[-1.05,0]]);L.flaeche('hinten','#15181b',[[-.8,.5],[.8,.5],[.8,0],[-.8,0]]);
 for(const s of [-1,1])for(let i=0;i<3;i++)L.flaeche('hinten','#c3201c',[[s*(.44+i*.14),.86],[s*(.53+i*.14),.86],[s*(.53+i*.14),.72],[s*(.44+i*.14),.72]]);
 const t=new Teile(),S=0x111316;
 t.kiste(S,-.93,.93,.08,.12,-2.53,-2.1).kiste(S,-.955,.955,.09,.20,-1.0,.98).kiste(S,-.72,.72,.13,.36,2.1,2.44);
 t.kiste(0x3b4148,-.80,.80,.94,1.14,2.38,2.40,-.35);for(const s of [-.5,0,.5])t.kiste(S,s-.015,s+.015,.94,1.08,2.38,2.46);
 for(const s of [-1,1])t.kiste(o.farben[0],s*.55-.006,s*.55+.006,1.18,1.27,.5,1.05);
 t.kiste(S,-.05,.05,1.275,1.32,-.12,.06);t.stab(S,[.1,1.27,.15],[.1,1.55,.2],.005);
 return innenraum(fertig('NASCAR',[N.geo],L,t,null,[-1,1].flatMap(s=>Z.map(z=>[s*.835,z,.352,.36]))),.80,.90,-.72,-.36,.86,[[[.80,.90,-1.0],[.58,1.27,-.34]]])}

// ---- WEC-Hypercar: 5,00 x 2,00 m, Radstand höchstens 3,15 m
const H={};
function hypercar(o={}){const Z=[-1.52,1.60],zuf=(s=>()=>(s=s*16807%2147483647)/2147483647)(77);
 if(!H.geo){const b=kurve([[-2.45,.20],[-2.2,.12],[1.9,.12],[2.4,.32]]),w=kurve([[-2.45,.78],[-2.3,.90],[-1.9,.985],[-1.3,.99],[-.7,.93],[0,.90],[.7,.95],[1.3,.99],[2.1,.99],[2.4,.97]]),
  f=kurve([[-2.45,.40],[-2.25,.53],[-1.95,.68],[-1.55,.77],[-1.1,.72],[-.5,.58],[.1,.54],[.7,.62],[1.2,.74],[1.6,.80],[2.0,.80],[2.4,.74]]),
  v=kurve([[-2.45,.36],[-2.1,.42],[-1.5,.50],[-.9,.55],[0,.47],[.8,.50],[1.5,.55],[2.4,.62]]),
  c=kurve([[-2.45,.38],[-2.1,.46],[-1.5,.56],[-1.05,.65],[-.5,.92],[-.1,1.05],[.3,1.08],[.8,1.01],[1.3,.88],[1.9,.72],[2.4,.65]]),
  cw=kurve([[-2.45,.25],[-1.5,.38],[-1.0,.55],[-.4,.64],[.3,.62],[1,.46],[1.7,.26],[2.4,.14]]),cx=kurve([[-2.45,.12],[-1.0,.36],[-.2,.40],[.3,.38],[1,.24],[1.7,.10],[2.4,.05]]);
  H.geo=haut([-2.45,-2.42,-2.36,...stufen(-2.25,2.3,46),2.36,2.4],z=>{const B=b(z),W=w(z),F=f(z),V=Math.min(v(z),F-.015),C=Math.max(c(z),V+.02),k=cw(z),x=cx(z),e=Math.max(V+.012,C-.05);
   return[[0,B],[W*.96,B],[W,B+.14],[W,.55*(B+F)],[W*.97,F-.12],[W*.90,F-.025],[W*.80,F],[W*.70,F-.03],[Math.max(k+.05,W*.60),V+.02],[k+.02,V],[(k+x)/2+.05,(V+e)/2+.03],[x,e],[x*.5,C-.008],[0,C]]})}
 const L=new Lack(340);L.grund('#0f3fae');
 // Tarnmuster aus kurzen hellblauen Winkeln
 const g=L.g;for(let i=0;i<5200;i++){const x=zuf()*L.c.width,y=zuf()*L.c.height,a=Math.round(zuf()*7)*Math.PI/8,l=(.05+zuf()*.11)*L.s;g.save();g.translate(x,y);g.rotate(a);g.fillStyle=zuf()<.62?'#3f8df2':'#0a2c86';g.fillRect(0,0,l,.019*L.s);if(zuf()<.6)g.fillRect(0,0,.019*L.s,l*.6);g.restore()}
 // Scheiben und schwarze Zonen
 L.flaeche('oben','#10161b',[[-1.12,-.40],[-.95,-.56],[-.34,-.52],[-.24,-.40],[-.24,.40],[-.34,.52],[-.95,.56],[-1.12,.40]]);L.flaeche('oben','#0d0f11',[[-1.5,-.36],[-1.12,-.5],[-1.12,.5],[-1.5,.36]]);
 L.strich('oben','#f4f6f8',.035,[[-.36,-.36],[-.36,.36]]);
 L.flaeche('seiten','#10161b',[[-1.05,.62],[-.42,.93],[-.05,1.0],[.38,.94],[.52,.80],[.30,.66],[-.2,.60]]);
 L.strich('seiten','#0f3fae',.05,[[-.52,.60],[-.36,1.0]]);
 for(const s of [-1,1])for(let i=0;i<4;i++)L.strich('oben','#0b0d0f',.03,[[-1.72+i*.09,s*.68],[-1.72+i*.09,s*.88]]);
 L.flaeche('seiten','#0b0d0f',[[-1.0,.44],[-.78,.42],[-.45,.28],[1.1,.24],[1.1,0],[-1.05,0]]);L.flaeche('seiten','#0b0d0f',[[1.95,.36],[2.65,.42],[2.65,0],[1.95,0]]);
 L.flaeche('seiten','#f4f6f8',[[.42,.335],[1.12,.355],[1.12,.255],[.46,.235]]);L.text('seiten','HYPERCAR',.78,.295,.07,'#101a30');
 for(const z of Z)L.kreis('seiten','#07080a',z,.35,.42);
 // Scheinwerfer: Punkte wie auf den Fotos, orange Blinker
 L.flaeche('vorn','#0b0d0f',[[-.62,.36],[.62,.36],[.72,.0],[-.72,.0]]);
 const t=new Teile(),l=new Teile(),S=0x0d0f11;
 for(const s of [-1,1]){L.flaeche('oben','#0e1114',[[-2.42,s*.55],[-2.38,s*.88],[-2.0,s*.95],[-2.1,s*.74]]);L.flaeche('vorn','#0e1114',[[s*.55,.44],[s*.95,.60],[s*.98,.50],[s*.6,.37]]);L.flaeche('seiten','#0e1114',[[-2.5,.48],[-1.98,.66],[-2.0,.52],[-2.5,.38]]);
  for(let i=0;i<7;i++){const u=i/6,x=s*(.60+.30*u),z=-2.385+.22*u*u,y=.455+.085*u;for(const k of [0,1]){const q=new THREE.SphereGeometry(.021,6,4);q.translate(x,y+k*.052,z+k*.05);l.geo(q,0xf6fbff)}}
  l.kiste(0xff8a1c,s*.80-.1,s*.80+.1,.625,.64,-2.17,-2.15);
  // Endplatten hochgezogen, Heckleuchten daran
  t.platte(0x1b56cf,s*.965,.05,[[1.72,.74],[2.05,.86],[2.28,1.17],[2.52,1.17],[2.5,.62],[2.3,.40],[1.95,.60]]);l.stab(0xff2a24,[s*.965,.66,2.52],[s*.965,1.15,2.545],.014);l.stab(0xff2a24,[s*.965,.66,2.52],[s*.62,.565,2.46],.014);
  t.kiste(S,s*.98-.03,s*.98+.03,.12,.5,2.2,2.56).stab(S,[s*.66,.66,-.92],[s*.86,.82,-1.0],.018).kiste(S,s*.90-.10,s*.90+.10,.78,.90,-1.05,-.95)}
 l.stab(0xff2a24,[-.62,.565,2.46],[.62,.565,2.46],.014);
 t.kiste(S,-.99,.99,.07,.11,-2.58,-2.05).kiste(S,-.95,.95,.08,.14,-1.0,1.1).kiste(S,-.95,.95,.12,.30,2.0,2.48).kiste(S,-.03,.03,.12,.5,2.3,2.55).kiste(S,-.96,.96,.985,1.02,2.2,2.5,.09).kiste(S,-.96,.96,.955,.975,2.08,2.2,.03);
 // Hutze auf dem Dach und die große Flosse
 const hz=kurve([[-.02,.17],[.25,.17],[.9,.05]]),hh=kurve([[-.02,1.17],[.2,1.18],[.95,1.03]]);
 t.geo(haut(stufen(-.02,.95,8),z=>[[0,.95],[hz(z)*1.15,.95],[hz(z),hh(z)-.03],[hz(z)*.8,hh(z)],[0,hh(z)]]),S);
 t.platte(S,0,.03,[[.75,.95],[1.25,1.16],[1.95,1.17],[2.0,1.02],[2.38,1.0],[2.4,.62],[1.6,.70]]);
 return innenraum(fertig('Hypercar',[H.geo],L,t,l,[-1,1].flatMap(s=>Z.map(z=>[s*.845,z,.355,.33]))),.56,.66,-.86,-.2,.66,[[[.55,.62,-1.0],[.42,1.04,-.2]]])}

// ---- IndyCar: 5,12 x 1,94 x 1,02 m, Radstand 2,98 bis 3,09 m
function indycar(o={}){const Z=[-1.50,1.52],P='#f58220',S=0x101215;
 const b=kurve([[-2.4,.20],[-1.5,.16],[-.8,.07],[2.1,.10]]),w=kurve([[-2.42,.07],[-2.2,.11],[-1.5,.19],[-.8,.30],[-.2,.37],[.4,.36],[1,.24],[2.1,.12]]),h=kurve([[-2.42,.27],[-2.1,.34],[-1.5,.47],[-.75,.64],[-.3,.68],[.3,.70],[.42,.93],[.6,.97],[.95,.86],[1.5,.66],[2.1,.50]]),
  o2=kurve([[-2.42,.04],[-1.5,.10],[-.6,.20],[.3,.24],[.42,.13],[.6,.11],[2.1,.05]]);
 const rumpf=haut([-2.42,-2.36,...stufen(-2.25,.3,24),.36,.42,.5,...stufen(.6,2.1,14)],z=>{const B=b(z),W=w(z),T=h(z),x=o2(z),m=B+(T-B)*.5,u=Math.min(T-.05,.60);return[[0,B],[W*.8,B],[W,B+(m-B)*.5],[W,m],[Math.max(x,W*.86),Math.min(u,B+(T-B)*.78)],[x*1.05,T-.04],[x*.6,T-.008],[0,T]]});
 const kx=kurve([[-.62,.80],[-.45,.90],[.3,.92],[.9,.80],[1.7,.42]]),kh=kurve([[-.62,.42],[-.45,.50],[.3,.52],[.9,.43],[1.7,.27]]);
 const kasten=s=>haut([-.62,-.58,...stufen(-.5,1.7,16)],z=>{const X=kx(z),T=kh(z);const q=[[.2,.09],[X*.86,.09],[X*.95,.2],[X,T*.72],[X*.96,T*.93],[X*.85,T],[.25,T+.05],[.2,.3]];return s>0?q:q.map(([x,y])=>[-x,y]).reverse()},false);
 const L=new Lack(340);L.grund(P);
 L.flaeche('seiten','#14171a',[[-.2,.0],[-.1,.30],[.35,.20],[.8,.40],[1.0,.80],[1.25,1.35],[2.65,1.35],[2.65,0]]);L.flaeche('seiten',P,[[.55,1.35],[.62,.62],[1.05,.55],[2.1,.50],[2.1,1.35]]);L.flaeche('seiten','#14171a',[[-.7,.30],[.4,.14],[1.7,.14],[1.7,0],[-.7,0]]);
 L.flaeche('seiten','#14171a',[[-2.2,.24],[-1.0,.34],[-.75,.0],[-2.2,0]]);
 L.flaeche('oben','#14171a',[[1.0,-1.05],[1.35,-.3],[1.35,.3],[1.0,1.05],[2.65,1.05],[2.65,-1.05]]);L.flaeche('oben',P,[[.5,-.2],[2.1,-.12],[2.1,.12],[.5,.2]]);
 L.flaeche('oben','#0c0e10',[[-.62,-.10],[-.5,-.2],[.32,-.22],[.32,.22],[-.5,.2],[-.62,.10]]);
 L.text('oben','7',-1.35,0,.30,'#101214',{dreh:90});L.text('seiten','SPEEDWAY',.10,.42,.13,'#101214',{schraeg:.15});L.text('seiten','7',.80,.76,.17,'#101214',{schraeg:.15});
 for(const s of [-1,1]){L.flaeche('oben','#101214',[[-.1,s*.62],[.35,s*.60],[.35,s*.80],[-.1,s*.82]]);L.flaeche('vorn','#0a0b0d',[[s*.36,.40],[s*.80,.40],[s*.80,.14],[s*.36,.14]])}
 const t=new Teile();
 t.kiste(S,-.88,.88,.04,.075,-.75,1.75).kiste(S,-.32,.32,.10,.42,1.9,2.22).kiste(0x0a0b0d,-.09,.09,.80,.90,.40,.42);
 // Frontflügel: Hauptblatt, zwei Klappen je Seite, Endplatten
 t.kiste(S,-.93,.93,.09,.115,-2.52,-2.20);
 for(const s of [-1,1]){const m=s*.60;t.kiste(0xf58220,m-.34,m+.34,.15,.17,-2.36,-2.10,.28).kiste(S,m-.34,m+.34,.21,.225,-2.20,-1.98,.42).kiste(s*0+0xf58220,s*.945-.012,s*.945+.012,.07,.27,-2.55,-1.98).stab(S,[s*.10,.13,-2.35],[s*.08,.28,-2.2],.03);
  // Querlenker
  for(const [z,y,x] of [[-1.72,.40,.16],[-1.28,.42,.2],[-1.70,.2,.14],[-1.25,.18,.2]])t.stab(S,[s*x,y,z],[s*.72,y>.3?.43:.22,Z[0]],.016);
  for(const [z,y,x] of [[1.25,.36,.2],[1.85,.40,.12],[1.25,.16,.25],[1.85,.18,.15]])t.stab(S,[s*x,y,z],[s*.68,y>.3?.45:.22,Z[1]],.018);
  // Heckflügel mit Endplatten
  t.platte(S,s*.50,.02,[[1.98,.62],[2.02,.98],[2.5,1.0],[2.52,.60],[2.3,.52]]).kiste(S,s*.45-.012,s*.45+.012,.72,.80,-.42,-.30).kiste(S,s*.41-.05,s*.41+.05,.74,.82,-.44,-.42);}
 t.kiste(S,-.50,.50,.80,.825,2.05,2.32,-.12).kiste(0xf58220,-.50,.50,.90,.92,2.28,2.48,-.45).kiste(S,-.02,.02,.42,.8,2.08,2.24);
 // Kopfschutz: Rahmen, Scheibe, Helm
 const bg=new THREE.TorusGeometry(.30,.022,6,18,Math.PI);bg.scale(1,.75,1);bg.translate(0,.735,-.06);t.geo(bg,S);t.stab(S,[0,.63,-.60],[0,.955,-.06],.012);for(const s of [-1,1])t.stab(S,[s*.30,.73,-.06],[0,.63,-.62],.018).stab(S,[s*.30,.73,-.06],[s*.24,.74,.42],.022);
 const helm=new THREE.SphereGeometry(.135,12,10);helm.translate(0,.80,.25);t.geo(helm,0xf2f2ee);t.kiste(0x101215,-.10,.10,.785,.835,.105,.14).kiste(S,-.03,.03,.97,1.03,.5,.62);
 const sch=kurve([[-.62,.05],[-.35,.20],[-.06,.29]]),hh=kurve([[-.62,.645],[-.35,.80],[-.06,.95]]);
 const sg=haut(stufen(-.62,-.06,6),z=>[[0,.62],[sch(z),.66],[sch(z)*.95,(hh(z)+.68)/2],[sch(z)*.6,hh(z)-.02],[0,hh(z)]]);
 const wg=fertig('IndyCar',[rumpf,kasten(1),kasten(-1)],L,t,null,[-1,1].flatMap(s=>[[s*.825,Z[0],.33,.27],[s*.79,Z[1],.35,.37]]));
 wg.scheibe=new THREE.Mesh(sg,glas());wg.add(wg.scheibe);return wg}
return {umgebung,nascar,hypercar,indycar,linear}})();
