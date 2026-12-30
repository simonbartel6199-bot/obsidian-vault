// Die Wagen als 3D-Modelle, nach Simons Fotos vereinfacht. Lokale Achsen: x rechts, y oben, −z vorn; Boden y = 0; Maße in m.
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
function radtextur(art){if(radbild[art])return radbild[art];const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d'),K=(f,r)=>{g.fillStyle=f;g.beginPath();g.arc(256,256,r,0,7);g.fill()},B=(f,r,b,a=0,e=7)=>{g.strokeStyle=f;g.lineWidth=b;g.beginPath();g.arc(256,256,r,a,e);g.stroke()};
 g.fillStyle='#17181a';g.fillRect(0,0,512,512);
 const [flanke,nabe,ring,speichen,farbe]={NASCAR:['#17181a','#c9a13a','#8c9096',10,'#4a4e54'],Hypercar:['#b58a5e','#c43a2c','#24272b',7,'#383c42'],IndyCar:['#17181a','#c9ced3','#e87b18',10,'#3a3d42'],IndyGrau:['#17181a','#c9ced3','#8c9096',10,'#3a3d42'],'963':['#1c1e21','#c43a2c','#30343a',12,'#3c4046'],GT3:['#1b1c1f','#c43a2c','#2b2f34',10,'#4a4e54'],GT3rot:['#1b1c1f','#d8202a','#c9ced3',10,'#4a4e54']}[art];const breit=art==='Hypercar'||art==='963',R=breit?196:180;
 K('#17181a',254);if(flanke!=='#17181a')B(flanke,(R+244)/2,244-R);B('#26282b',240,3);B('#26282b',R+14,2);
 // Bremsscheibe hinter den Speichen: gelocht, mit Sattel
 K('#08090a',R);K('#3a3b3d',R*.80);for(let i=0;i<48;i++){const a=i/48*6.2832,q=R*(.62+.12*(i%3)/2);g.fillStyle='#17181a';g.beginPath();g.arc(256+q*Math.cos(a),256+q*Math.sin(a),4,0,7);g.fill()}K('#0c0d0e',R*.46);B(art==='NASCAR'?'#a8231f':'#c9a13a',R*.68,R*.24,-.45,.45);
 B(ring,R-6,12);B('rgba(255,255,255,.35)',R-13,2);
 for(let i=0;i<speichen;i++){const a=i/speichen*6.2832,p=(q,w)=>[256+q*Math.cos(a+w),256+q*Math.sin(a+w)];g.fillStyle=farbe;g.beginPath();g.moveTo(...p(R*.2,-.42));g.lineTo(...p(R-10,-.09));g.lineTo(...p(R-10,.09));g.lineTo(...p(R*.2,.42));g.fill();g.strokeStyle='rgba(255,255,255,.22)';g.lineWidth=2;g.beginPath();g.moveTo(...p(R*.2,-.42));g.lineTo(...p(R-10,-.09));g.stroke()}
 // Zentralverschluss
 K('#1c1e21',R*.25);K(nabe,R*.17);g.fillStyle='#17181a';for(let i=0;i<6;i++){const a=i/6*6.2832;g.beginPath();g.arc(256+R*.17*Math.cos(a),256+R*.17*Math.sin(a),4,0,7);g.fill()}K('#0c0d0e',R*.07);
 if(art!=='Hypercar'){for(const a of [.3,3.44])B(art==='NASCAR'?'#d8c53a':'#f4f4f4',(R+250)/2,16,a,a+1.15);g.fillStyle='#17181a';for(const m of [.3,3.44])for(let i=1;i<8;i++){const a=m+i*.144,q=(R+250)/2;g.save();g.translate(256+q*Math.cos(a),256+q*Math.sin(a));g.rotate(a);g.fillRect(-10,-2,20,i%3?3:6);g.restore()}}
 const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=4;return radbild[art]=t}
// Innenraum, nur bei der Fahrt im Cockpit sichtbar: Armaturen, Dachsäulen, Lenkrad
function innenraum(w,b,oben,z,x,lenk,saeulen){const t=new Teile(),D=0x17191c;t.kiste(D,-b,b,.12,oben,z-.12,z+.12).kiste(0x24282c,-b,b,oben-.03,oben+.01,z-.2,z+.14);
 for(const [a,c] of saeulen)for(const s of [-1,1])t.stab(D,[s*a[0],a[1],a[2]],[s*c[0],c[1],c[2]],.028);
 for(const [,c] of saeulen)t.kiste(D,-c[0]-.03,c[0]+.03,c[1]-.03,c[1]+.06,c[2]-.02,c[2]+.12);
 const g=new THREE.TorusGeometry(.15,.016,6,24);g.scale(1.1,.8,1);g.rotateX(-.35);g.translate(x,lenk,z+.24);t.geo(g,0x2c3035).kiste(0x2c3035,x-.14,x+.14,lenk-.02,lenk+.02,z+.23,z+.25);
 w.innen=t.netz(kleinteil());w.innen.visible=false;w.add(w.innen);return w}
// Reifen mit runden Schultern, Felge tief eingesetzt
function rad(r,b){const h=b/2,p=[],u=[],n=36,seite=[[0,h-.075],[.22,h-.075],[.30,h-.10],[.70,h-.07],[.735,h-.012],[.80,h],[.93,h-.004],[.975,h-.022]],lauf=[[.975,h-.022],[1,h-.05],[1,-h+.05],[.975,-h+.022]],q=(a,k)=>[a[1],a[0]*r*Math.cos(k),a[0]*r*Math.sin(k)];
 const band=(l,v,flach)=>{for(let i=0;i<l.length-1;i++)for(let j=0;j<n;j++){const k0=j/n*6.28319,k1=(j+1)/n*6.28319,e=[[l[i],k0],[l[i+1],k0],[l[i+1],k1],[l[i],k0],[l[i+1],k1],[l[i],k1]];for(const [a,k] of v>0?e:e.reverse()){const w=q(a,k);p.push(w[0]*v,w[1],w[2]);flach?u.push(.02,.02):u.push(.5+.5*a[0]*Math.cos(k)*v,.5+.5*a[0]*Math.sin(k))}}};
 band(seite,1);band(seite,-1);band(lauf,1,true);const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.computeVertexNormals();return g}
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
// Kleinteile, die jeder Wagen dieser Bauart hat; der Strahl von außen findet die Stelle auf der Karosserie
function zubehoer(art,koerper,L,t,l,o){const S=0x0d0f11,R=0xd8202a,M=0x9aa0a6,m=koerper.map(g=>new THREE.Mesh(g,new THREE.MeshBasicMaterial({side:THREE.DoubleSide}))),c=new THREE.Raycaster(),X=new THREE.Vector3(),Y=new THREE.Vector3(),wirf=(p,r)=>{c.set(X.set(...p),Y.set(...r));const h=c.intersectObjects(m);return h.length?h[0].point:null};
 const oben=(x,z)=>(wirf([x,4,z],[0,-1,0])||{y:.5}).y,seite=(s,y,z)=>(wirf([s*4,y,z],[-s,0,0])||{x:s*.95}).x,vorn=(x,y)=>(wirf([x,y,-6],[0,0,1])||{z:-2.4}).z,hinten=(x,y)=>(wirf([x,y,6],[0,0,-1])||{z:2.3}).z;
 const rohr=(x,y,z,r,q='z',f=M)=>{const g=new THREE.CylinderGeometry(r,r,.12,12,1,true);q==='z'?g.rotateX(Math.PI/2):g.rotateZ(Math.PI/2);g.translate(x,y,z);t.geo(g,f);const i=new THREE.CylinderGeometry(r*.8,r*.8,.05,12);q==='z'?i.rotateX(Math.PI/2):i.rotateZ(Math.PI/2);i.translate(x,y,z);t.geo(i,0x050506)};
 const knopf=(x,z,r=.022,f=M)=>{const g=new THREE.CylinderGeometry(r,r,.012,10);g.translate(x,oben(x,z)+.004,z);t.geo(g,f)},scheibe=(s,y,z,r,f)=>{const g=new THREE.CylinderGeometry(r,r,.012,12);g.rotateZ(Math.PI/2);g.translate(seite(s,y,z)+s*.003,y,z);t.geo(g,f)};
 const auf=(f,r,p,h=.012)=>{for(let i=0;i<p.length-1;i++){const [a,b]=[p[i],p[i+1]].map(([x,z])=>[x,oben(x,z)+h,z]);t.stab(f,a,b,r)}},haken=(x,y,z,v)=>t.stab(R,[x-.035,y,z],[x-.035,y,z+v*.09],.010).stab(R,[x+.035,y,z],[x+.035,y,z+v*.09],.010).stab(R,[x-.035,y,z+v*.09],[x+.035,y,z+v*.09],.010);
 const fuge=(a,p)=>L.strich(a,'rgba(8,9,10,.75)',.010,p);
 if(art==='NASCAR'){for(const s of [-1,1]){rohr(s*.93,.145,.80,.045,'x');rohr(s*.93,.145,.92,.045,'x');for(const z of [-2.12,-1.18])knopf(s*.42,z,.026);knopf(s*.5,2.08,.026);scheibe(s,.19,-.95,.035,0xe8b72a);fuge('seiten',[[-.95,.86],[-.93,.24]]);fuge('seiten',[[.86,.88],[.90,.27]]);fuge('oben',[[-2.2,s*.62],[-1.05,s*.66]]);
   for(let i=0;i<5;i++)auf(S,.008,[[s*(.22+i*.05),-1.36],[s*(.24+i*.05),-1.14]],.006);t.stab(S,[s*.30,oben(s*.30,.62),.62],[s*.30,oben(s*.30,1.0)+.012,1.0],.012)}
   scheibe(-1,.80,1.62,.07,0x3a3d42);scheibe(-1,.80,1.62,.04,0x9aa0a6);haken(.55,.30,vorn(.55,.30),-1);haken(-.55,.42,hinten(-.55,.42),1);fuge('oben',[[-1.06,-.68],[-1.06,.68]]);fuge('oben',[[1.92,-.66],[1.92,.66]]);for(const x of [-.35,-.12,.12,.35])t.kiste(S,x-.008,x+.008,oben(x,1.35)+.0,oben(x,1.35)+.035,1.05,1.75,.16);
   for(let i=0;i<9;i++)t.kiste(0x23282d,-.42+i*.105,-.41+i*.105,.20,.36,vorn(0,.28)-.012,vorn(0,.28));l.kiste(0xff2a20,-.12,.12,.80,.83,hinten(0,.8)-.01,hinten(0,.8)+.012)}
 else if(art==='Hypercar'||art==='963'){for(const s of [-1,1]){rohr(s*.09,.44,hinten(s*.09,.44)+.03,.042);// Lüftungsschlitze über den Vorderrädern, Haubenverschlüsse, Fugen
   for(let i=0;i<6;i++)auf(S,.009,[[s*.70,-1.70+i*.065],[s*.86,-1.70+i*.065]],.005);for(let i=0;i<5;i++)auf(S,.008,[[s*.72,1.48+i*.07],[s*.86,1.48+i*.07]],.005);knopf(s*.30,-1.85);knopf(s*.62,-1.25);knopf(s*.34,1.55);fuge('seiten',[[-.98,.62],[-.92,.28],[.36,.26],[.44,.66]]);fuge('oben',[[-2.2,s*.36],[-1.2,s*.46]]);fuge('seiten',[[1.02,.62],[1.05,.26]]);
   scheibe(s,.40,.98,.050,0x2a2d31);scheibe(s,.40,.98,.028,s<0?0x9aa0a6:0xe8b72a);l.kiste(0xffffff,seite(s,.50,.16)-.006,seite(s,.50,.16)+.006,.455,.545,.10,.22);t.stab(S,[s*.985,.16,1.02],[s*.985,.16,-.98],.016);t.kiste(S,s*.80-.01,s*.80+.01,.12,.34,2.0,2.5)}
   haken(.40,.20,vorn(.40,.20),-1);haken(-.42,.36,hinten(-.42,.36),1);auf(S,.006,[[.02,-1.06],[.03,-.86],[.04,-.64],[.05,-.46]],.02);auf(S,.004,[[.075,-1.0],[.085,-.80],[.095,-.60],[.10,-.46]],.012);for(const [x,z] of [[-.16,.10],[.2,.22],[-.10,.42]])t.stab(S,[x,oben(x,z)-.01,z],[x,oben(x,z)+(z>.4?.10:.24),z+.05],.005);
   l.kiste(0xff2018,-.045,.045,.66,.80,2.45,2.475);t.kiste(S,-.065,.065,.56,.82,2.36,2.455);for(let i=0;i<4;i++)t.kiste(S,-.06,.06,.67+i*.036,.674+i*.036,2.474,2.48);for(let i=-3;i<4;i++)t.kiste(0x1c1f23,i*.20-.006,i*.20+.006,.14,.30,2.36,2.62)}
 else if(art==='IndyCar'||art==='IndyGrau'){l.kiste(0xff2018,-.05,.05,.44,.56,2.235,2.25);for(const s of [-1,1]){rohr(s*.17,.46,2.12,.045);t.kiste(S,s*.30-.006,s*.30+.006,.115,.30,-2.44,-2.02);for(let i=0;i<4;i++)t.kiste(S,s*(.50+i*.07)-.005,s*(.50+i*.07)+.005,.05,.17,-.95+i*.05,-.60);for(let i=0;i<5;i++)auf(S,.008,[[s*.50,.55+i*.09],[s*.74,.60+i*.09]],.005);
   // Bremsbelüftung, Spurstange, Dämpfer
   t.kiste(S,s*.655-.03,s*.655+.03,.22,.50,-1.60,-1.38).kiste(S,s*.59-.03,s*.59+.03,.24,.52,1.42,1.62).stab(M,[s*.12,.52,-1.36],[s*.68,.36,-1.46],.012).stab(S,[s*.16,.22,-1.5],[s*.66,.42,-1.5],.014);t.kiste(o.farbe,s*.50-.013,s*.50-.006+.013,.70,.96,2.06,2.46)}
   t.stab(S,[0,.68,-.80],[0,.90,-.80],.005);t.kiste(S,-.035,.035,.985,1.03,.52,.66);for(let i=0;i<4;i++)t.kiste(S,-.17,.17,.12+i*.05,.125+i*.05,2.21,2.30);const v=new THREE.TorusGeometry(.115,.014,6,16);v.rotateX(-.5);v.translate(0,.66,-.02);t.geo(v,0x2c3035);for(const s of [-1,1])t.stab(0x1d2126,[s*.17,.60,.20],[s*.10,.66,0],.035);
   auf(M,.008,[[-.05,-2.2],[-.05,-1.7]],.004);haken(0,.72,2.24,1)}
 else{const [s0,s1]=o.ws,e=hinten(0,.6),a=vorn(0,.55);for(const s of [-1,1]){rohr(s*.16,.36,hinten(s*.16,.36)+.02,.05);knopf(s*.45,s0-.25);knopf(s*.40,a+.38);knopf(s*.44,e-.22);scheibe(s,.70,o.Z[1]+.02,.065,0x2a2d31);scheibe(s,.70,o.Z[1]+.02,.038,0x9aa0a6);
   for(let i=0;i<3;i+=2)t.kiste(S,Math.min(seite(s,.42+i*.10,a+.42),seite(s,.42+i*.10,a+.42)+s*.05),Math.max(seite(s,.42+i*.10,a+.42),seite(s,.42+i*.10,a+.42)+s*.05),.42+i*.10,.428+i*.10,a+.26,a+.50,.24);
   for(let i=0;i<5;i++)auf(S,.008,[[s*.76,o.Z[0]-.14+i*.07],[s*.90,o.Z[0]-.14+i*.07]],.005);for(let i=0;i<4;i++)auf(S,.009,[[s*.18,s0-.62+i*.08],[s*.44,s0-.58+i*.08]],.005);fuge('oben',[[a+.25,s*.66],[s0-.06,s*.76]]);fuge('seiten',[[e-.62,.92],[e-.50,.70],[e-.05,.66]]);t.stab(S,[s*.95,.13,o.Z[1]-.45],[s*.95,.13,o.Z[0]+.45],.022)}
   haken(.52,.30,vorn(.52,.30),-1);haken(-.52,.36,hinten(-.52,.36),1);fuge('oben',[[s0-.07,-.74],[s0-.07,.74]]);const w=k=>s0+.02+(s1-s0-.12)*k;auf(S,.006,[[.05,w(0)],[.03,w(.3)],[.01,w(.6)],[-.01,w(.85)]],.02);auf(S,.004,[[-.06,w(.2)],[-.05,w(.5)],[-.04,w(.85)]],.012);
   for(const [x,z] of [[-.2,s1+.25],[.22,s1+.4]])t.stab(S,[x,oben(x,z)-.01,z],[x,oben(x,z)+.22,z+.05],.005);t.kiste(S,-.17,.17,oben(0,s1+.62)-.01,oben(0,s1+.62)+.05,s1+.50,s1+.74);l.kiste(0xff2018,-.05,.05,.46,.53,hinten(0,.5),hinten(0,.5)+.02)}}
function fertig(art,koerper,lack,teile,licht,raeder,o={}){const extra=new Teile();zubehoer(art,koerper,lack,teile,extra,o);
 const w=new THREE.Group(),m=new THREE.MeshStandardMaterial({map:lack.textur(),roughness:.36,envMap:ENV,envMapIntensity:.55});
 for(const g of koerper)w.add(new THREE.Mesh(bemalen(g,lack),m));w.add(teile.netz(kleinteil()));if(licht)w.add(licht.netz(leuchte()));w.add(extra.netz(leuchte()));
 const rm=stoff['r'+art]||(stoff['r'+art]=new THREE.MeshStandardMaterial({map:radtextur(art),roughness:.8}));
 w.raeder=raeder.map(([x,z,r,b])=>{const k=stoff.f||(stoff.f={}),n=r+'/'+b,q=new THREE.Mesh(k[n]||(k[n]=rad(r,b)),rm);q.position.set(x,r,z);q.r=r;w.add(q);return q});
 const s=new THREE.Mesh(stoff.s||(stoff.s=new THREE.PlaneGeometry(2.7,5.9)),stoff.sm||(stoff.sm=new THREE.MeshBasicMaterial({map:schattenbild,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})));
 s.rotation.x=-Math.PI/2;s.position.y=.03;w.add(s);w.rolle=weg=>{for(const q of w.raeder)q.rotation.x-=weg/q.r};w.art=art;
 if(licht){const c=new THREE.Mesh(stoff.kg||(stoff.kg=new THREE.PlaneGeometry(9,34)),stoff.km||(stoff.km=new THREE.MeshBasicMaterial({map:kegelbild(),transparent:true,blending:THREE.CustomBlending,blendEquation:THREE.MaxEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3})));c.rotation.x=-Math.PI/2;c.position.set(0,.05,-19);c.visible=false;w.kegel=c;w.add(c)}
 // Glühende Bremsscheiben, sichtbar beim harten Bremsen
 if(licht){const g=new Teile();for(const [x,z,r,b] of raeder)for(const s of [Math.sign(x)]){const q=new THREE.RingGeometry(r*.36,r*.56,24);q.rotateY(s*Math.PI/2);q.translate(x+s*(b/2-.05),r,z);g.geo(q,0xff7a1c)}w.glut=g.netz(stoff.gl||(stoff.gl=new THREE.MeshBasicMaterial({vertexColors:true,transparent:true,opacity:.5,blending:THREE.AdditiveBlending,depthWrite:false,fog:false,side:THREE.DoubleSide})));w.glut.visible=false;w.add(w.glut)}
 return w}
// Lichtkegel der Scheinwerfer auf der Fahrbahn, nur nachts
function kegelbild(){const c=document.createElement('canvas');c.width=64;c.height=256;const g=c.getContext('2d'),d=g.createImageData(64,256);for(let y=0;y<256;y++)for(let x=0;x<64;x++){const v=(255-y)/255,u=(x-31.5)/32/(.22+.72*v),q=Math.max(0,1-u*u)*Math.min(1,v*9)*Math.pow(1-v,1.3)*.16,i=(y*64+x)*4;d.data[i]=255*q;d.data[i+1]=248*q;d.data[i+2]=228*q;d.data[i+3]=255}g.putImageData(d,0,0);return new THREE.CanvasTexture(c)}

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
// Tiefe der Karosserie von vorn an der Stelle x, y: damit sitzen Leuchten genau auf der Fläche
function tiefe(geo){const m=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({side:THREE.DoubleSide})),c=new THREE.Raycaster();return(x,y,vor=.012)=>{c.set(new THREE.Vector3(x,y,-5),new THREE.Vector3(0,0,1));const h=c.intersectObject(m);return(h.length?h[0].point.z:-2.2)-vor}}
function leiste(l,V,f,p,r,n=5){for(let k=0;k<p.length-1;k++)for(let i=0;i<n;i++){const q=u=>{const x=p[k][0]+(p[k+1][0]-p[k][0])*u,y=p[k][1]+(p[k+1][1]-p[k][1])*u;return[x,y,V(x,y)]};l.stab(f,q(i/n),q((i+1)/n),r)}}
function protoform(kf){const b=kurve([[-2.45,.20],[-2.2,.12],[1.9,.12],[2.4,.32]]),w=kurve([[-2.45,.78],[-2.3,.90],[-1.9,.985],[-1.3,.99],[-.7,.93],[0,.90],[.7,.95],[1.3,.99],[2.1,.99],[2.4,.97]]),
  f=kurve(kf||[[-2.45,.40],[-2.25,.53],[-1.95,.68],[-1.55,.77],[-1.1,.72],[-.5,.58],[.1,.54],[.7,.62],[1.2,.74],[1.6,.80],[2.0,.80],[2.4,.74]]),
  v=kurve([[-2.45,.36],[-2.1,.42],[-1.5,.50],[-.9,.55],[0,.47],[.8,.50],[1.5,.55],[2.4,.62]]),
  c=kurve([[-2.45,.38],[-2.1,.46],[-1.5,.56],[-1.05,.65],[-.5,.92],[-.1,1.05],[.3,1.08],[.8,1.01],[1.3,.88],[1.9,.72],[2.4,.65]]),
  cw=kurve([[-2.45,.25],[-1.5,.38],[-1.0,.55],[-.4,.64],[.3,.62],[1,.46],[1.7,.26],[2.4,.14]]),cx=kurve([[-2.45,.12],[-1.0,.36],[-.2,.40],[.3,.38],[1,.24],[1.7,.10],[2.4,.05]]);
  return haut([-2.45,-2.42,-2.36,...stufen(-2.25,2.3,46),2.36,2.4],z=>{const B=b(z),W=w(z),F=f(z),V=Math.min(v(z),F-.015),C=Math.max(c(z),V+.02),k=cw(z),x=cx(z),e=Math.max(V+.012,C-.05);
   return[[0,B],[W*.96,B],[W,B+.14],[W,.55*(B+F)],[W*.97,F-.12],[W*.90,F-.025],[W*.80,F],[W*.70,F-.03],[Math.max(k+.05,W*.60),V+.02],[k+.02,V],[(k+x)/2+.05,(V+e)/2+.03],[x,e],[x*.5,C-.008],[0,C]]})}
function hypercar(o={}){const Z=[-1.52,1.60],zuf=(s=>()=>(s=s*16807%2147483647)/2147483647)(77);
 if(!H.geo)H.geo=protoform();
 if(o.art==='963')return porsche963(H.geo,Z);
 const L=new Lack(260);L.grund('#0f3fae');
 // Tarnmuster aus kurzen hellblauen Winkeln
 const g=L.g;for(let i=0;i<5200;i++){const x=zuf()*L.c.width,y=zuf()*L.c.height,a=Math.round(zuf()*7)*Math.PI/8,l=(.05+zuf()*.11)*L.s;g.save();g.translate(x,y);g.rotate(a);g.fillStyle=zuf()<.62?'#3f8df2':'#0a2c86';g.fillRect(0,0,l,.019*L.s);if(zuf()<.6)g.fillRect(0,0,.019*L.s,l*.6);g.restore()}
 // Scheiben und schwarze Zonen
 L.flaeche('oben','#10161b',[[-1.12,-.40],[-.95,-.56],[-.34,-.52],[-.24,-.40],[-.24,.40],[-.34,.52],[-.95,.56],[-1.12,.40]]);L.flaeche('oben','#0d0f11',[[-1.5,-.36],[-1.12,-.5],[-1.12,.5],[-1.5,.36]]);
 L.strich('oben','#f4f6f8',.035,[[-.36,-.36],[-.36,.36]]);
 L.flaeche('seiten','#10161b',[[-1.05,.62],[-.42,.93],[-.05,1.0],[.38,.94],[.52,.80],[.30,.66],[-.2,.60]]);
 L.strich('seiten','#0f3fae',.05,[[-.52,.60],[-.36,1.0]]);
 for(const s of [-1,1])for(let i=0;i<4;i++)L.strich('oben','#0b0d0f',.03,[[-1.72+i*.09,s*.68],[-1.72+i*.09,s*.88]]);
 L.flaeche('seiten','#0b0d0f',[[-1.0,.44],[-.78,.42],[-.45,.28],[1.1,.24],[1.1,0],[-1.05,0]]);L.flaeche('seiten','#0b0d0f',[[1.95,.36],[2.65,.42],[2.65,0],[1.95,0]]);
 L.flaeche('seiten','#f4f6f8',[[.42,.335],[1.12,.355],[1.12,.255],[.46,.235]]);L.text('seiten','GT41',.78,.295,.085,'#101a30');L.text('seiten','65',.95,.52,.20,'#f4f6f8',{rand:[['#0a1a50',.03]]});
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

// ---- Porsche 963: 5,10 x 2,00 x 1,06 m, Radstand 3,148 m; nutzt die Grundform des Hypercars
function porsche963(geo,Z){const L=new Lack(260),t=new Teile(),l=new Teile(),S=0x0f1013,P='#e0262c',K='#0e0f12',W='#f4f4f1';L.grund(W);
 L.flaeche('oben',P,[[-2.28,-.24],[-1.1,-.48],[-.6,-.75],[-.30,-1.05],[2.65,-1.05],[2.65,1.05],[-.30,1.05],[-.6,.75],[-1.1,.48],[-2.28,.24]]);for(let i=-3;i<4;i++)L.strich('oben',W,.016,[[-2.2,i*.066],[-1.12,i*.13]]);
 for(const s of [-1,1]){L.flaeche('oben',K,[[-1.05,s*.62],[-.35,s*.66],[.35,s*1.05],[-.9,s*1.05]]);L.flaeche('oben',P,[[-1.98,s*.70],[-1.90,s*.90],[-1.2,s*.90],[-1.2,s*.68]]);L.flaeche('oben',K,[[-1.76,s*.72],[-1.72,s*.90],[-1.25,s*.90],[-1.25,s*.72]]);L.flaeche('oben',K,[[1.42,s*.72],[1.42,s*.92],[2.0,s*.92],[2.0,s*.72]]);L.strich('oben',W,.03,[[1.34,s*.70],[1.34,s*.94]]);
  for(const [a,b] of [[.14,.10],[.27,.30],[.40,.52]])L.strich('oben',K,.026,[[-.2,s*a],[.8,s*a],[2.4,s*b]]);L.strich('oben',K,.03,[[.1,s*.50],[.9,s*.70],[1.3,s*.98]]);
  l.kiste(0xdcecff,s*.78-.16,s*.78+.15,.485,.505,-2.40,-2.28);l.kiste(0xdcecff,s*.78-.16,s*.78+.15,.53,.548,-2.37,-2.25);L.flaeche('vorn','#101318',[[s*.55,.46],[s*.98,.60],[s*.98,.45],[s*.58,.38]]);L.flaeche('oben','#101318',[[-2.44,s*.58],[-2.40,s*.90],[-2.12,s*.96],[-2.2,s*.62]]);
  // Heckflügel mit hohen Endplatten
  t.platte(S,s*.975,.03,[[1.98,.55],[2.10,.80],[2.16,1.13],[2.52,1.15],[2.55,.62],[2.50,.30],[2.1,.30]]);t.kiste(S,s*.98-.02,s*.98+.02,.10,.36,2.2,2.56).stab(S,[s*.66,.66,-.92],[s*.86,.82,-1.0],.018).kiste(S,s*.90-.10,s*.90+.10,.78,.90,-1.05,-.95);
  t.geo(haut(stufen(.95,1.75,5),z=>{const h=.80-.10*(z-.95),b=.09*(1.8-z);return[[0,.6],[b,.6],[b,h-.02],[b*.5,h],[0,h]]}).translate(s*.30,.02,0),S)}
 L.flaeche('oben','#10161b',[[-1.12,-.40],[-.95,-.56],[-.34,-.52],[-.24,-.40],[-.24,.40],[-.34,.52],[-.95,.56],[-1.12,.40]]);L.strich('oben',W,.03,[[-.36,-.34],[-.36,.34]]);
 L.flaeche('seiten',P,[[-.1,1.35],[-.2,.45],[.3,.22],[2.65,.22],[2.65,1.35]]);L.flaeche('seiten',K,[[-1.05,.50],[-.85,.62],[-.2,.62],[.25,.36],[.9,.26],[.9,0],[-1.05,0]]);L.flaeche('seiten',K,[[1.95,.40],[2.65,.60],[2.65,0],[1.95,0]]);L.flaeche('seiten',P,[[-2.6,.34],[-1.96,.34],[-1.96,.14],[-2.6,.14]]);
 L.flaeche('seiten','#10161b',[[-1.05,.62],[-.42,.93],[-.05,1.0],[.38,.94],[.52,.80],[.30,.66],[-.2,.60]]);L.strich('seiten',P,.05,[[-.52,.60],[-.36,1.0]]);L.strich('seiten',K,.028,[[.2,.62],[.8,.60],[1.2,.40]]);
 L.text('seiten','6',.62,.45,.24,W,{rand:[[K,.03]]});L.text('oben','6',-1.62,0,.26,W,{dreh:90,rand:[[K,.03]]});for(const z of Z)L.kreis('seiten','#07080a',z,.35,.42);
 L.flaeche('vorn',K,[[-.80,.34],[.80,.34],[.86,0],[-.86,0]]);L.flaeche('hinten',K,[[-1.05,.70],[1.05,.70],[1.05,0],[-1.05,0]]);
 l.stab(0xff2a24,[-.95,.56,2.47],[.95,.56,2.47],.013);t.kiste(S,-.99,.99,.07,.11,-2.58,-2.05).kiste(S,-.95,.95,.08,.14,-1.0,1.1).kiste(S,-.95,.95,.12,.32,2.0,2.48);for(let i=-2;i<3;i++)t.kiste(S,i*.32-.012,i*.32+.012,.10,.42,2.25,2.55);
 t.kiste(S,-.97,.97,1.05,1.08,2.22,2.5,.08);const hz=kurve([[-.02,.17],[.25,.17],[.9,.05]]),hh=kurve([[-.02,1.15],[.2,1.16],[.95,1.03]]);
 t.geo(haut(stufen(-.02,.95,8),z=>[[0,.95],[hz(z)*1.15,.95],[hz(z),hh(z)-.03],[hz(z)*.8,hh(z)],[0,hh(z)]]),S);t.platte(S,0,.03,[[.75,.95],[1.35,1.20],[1.98,1.20],[2.2,1.05],[2.38,.62],[1.6,.70]]);
 return innenraum(fertig('963',[geo],L,t,l,[-1,1].flatMap(s=>Z.map(z=>[s*.845,z,.355,.33]))),.56,.66,-.86,-.2,.66,[[[.55,.62,-1.0],[.42,1.04,-.2]]])}

// ---- Cadillac V-Series.R, BMW M Hybrid V8 und Ferrari 499P: gemeinsamer Bauplan, eigene Kotflügel, Flosse, Flügel, Leuchten und Bemalung
const PROTO={
 // Radstand 3,148 m, Breite 1,996 m
 'Cadillac V-Series.R':{nr:'38',grund:'#b3966a',tafel:'#d3202f',f:[[-2.45,.42],[-2.25,.58],[-1.95,.71],[-1.55,.77],[-1.1,.74],[-.5,.58],[.1,.54],[.7,.62],[1.2,.73],[1.6,.78],[2.0,.79],[2.4,.76]],
  flosse:[[.55,1.0],[.75,1.20],[2.02,1.17],[2.08,1.02],[2.0,.66],[1.6,.70]],platte:[[2.16,.74],[2.22,.90],[2.20,1.18],[2.46,1.18],[2.54,.90],[2.46,.72]],fluegel:1.0,
  mal(L,l,t,V){const K='#121317',W='#f1efe8',R='#d3202f',G='#e8aa2c',B='#2b3190';
   L.flaeche('oben',W,[[-2.05,-.34],[-1.55,-.44],[-1.15,-.36],[-1.15,.36],[-1.55,.44],[-2.05,.34]]);L.strich('oben',G,.035,[[-2.0,-.30],[-2.0,.30]]);L.flaeche('oben',R,[[-1.62,-.15],[-1.34,-.15],[-1.34,.15],[-1.62,.15]]);
   L.flaeche('oben',K,[[-1.15,-.60],[-.4,-.62],[.45,-.46],[.45,.46],[-.4,.62],[-1.15,.60]]);
   for(const s of [-1,1]){L.flaeche('oben',K,[[-1.45,s*.56],[-.75,s*.60],[-.75,s*.80],[-1.35,s*.74]]);let i=0;for(const f of [R,'#8d8f98',B,G])L.flaeche('oben',f,[[-1.42+i*.15,s*.56],[-1.34+i*.15,s*.56],[-1.24+i*.15,s*.76],[-1.32+i++*.15,s*.76]]);L.flaeche('oben',K,[[1.25,s*.62],[1.6,s*.94],[2.4,s*.94],[2.4,s*.62]]);L.strich('oben',G,.04,[[1.0,s*.60],[1.42,s*.94]]);
    L.flaeche('oben',R,[[-2.40,s*.42],[-2.22,s*.50],[-2.12,s*.82],[-2.36,s*.82]]);L.flaeche('oben',K,[[-2.33,s*.52],[-2.24,s*.54],[-2.18,s*.76],[-2.28,s*.76]]);
    L.flaeche('vorn','#101318',[[s*.80,.62],[s*1.02,.62],[s*1.02,.16],[s*.84,.16]]);L.flaeche('seiten','#101318',[[-2.55,.62],[-2.14,.66],[-2.28,.44],[-2.2,.20],[-2.55,.18]]);
    leiste(l,V,0xf2f8ff,[[s*.82,.55],[s*.86,.40],[s*.80,.20]],.020);l.stab(0xff2a24,[s*.975,.76,2.50],[s*.975,1.16,2.47],.014);l.stab(0xff2a24,[s*.93,.30,2.47],[s*.93,.66,2.46],.012);
    t.platte(0xe8aa2c,s*.975,.034,[[2.21,1.06],[2.20,1.18],[2.46,1.18],[2.49,1.06]])}
   L.flaeche('vorn',R,[[-.92,.44],[-.5,.40],[.5,.40],[.92,.44],[.92,.36],[.5,.32],[-.5,.32],[-.92,.36]]);L.flaeche('vorn',K,[[-.62,.31],[.62,.31],[.70,.10],[-.70,.10]]);
   L.flaeche('seiten',W,[[-.75,.50],[.6,.56],[1.15,.60],[1.15,.24],[.1,.24],[-.2,.34]]);L.flaeche('seiten',K,[[1.05,.80],[2.65,.90],[2.65,0],[1.15,0]]);for(let i=0;i<5;i++)L.strich('seiten',i%2?'#8c8a86':'#55555a',.03,[[.98+i*.03,.60],[1.02+i*.03,.24]]);
   L.flaeche('seiten',K,[[-.95,.46],[-.6,.42],[-.25,.26],[.9,.22],[.9,0],[-1.05,0]]);L.flaeche('seiten',R,[[-2.12,.46],[-1.94,.48],[-1.94,.34],[-2.14,.32]]);L.flaeche('seiten',R,[[-1.08,.50],[-.80,.50],[-.74,.22],[-1.06,.22]]);L.text('seiten','SPEEDWAY',.42,.42,.15,K);L.strich('seiten',G,.025,[[.02,.31],[.80,.31]]);
   t.platte(0xe8aa2c,0,.036,[[.75,1.185],[.75,1.20],[2.02,1.17],[2.02,1.155]]);let k=0;for(const f of [0xd3202f,0x8d8f98,0x2b3190])t.platte(f,0,.036,[[1.62-k*.05,1.03-k*.085],[1.90-k*.05,1.03-k*.085],[1.84-k*.05,.965-k*.085],[1.56-k++*.05,.965-k*.085+.085]]);t.platte(0xe8aa2c,0,.036,[[1.22,1.03],[1.46,1.03],[1.36,.96],[1.12,.96]])}},
 // 5,10 x 2,00 m, Radstand 3,150 m
 'BMW M Hybrid V8':{nr:'25',grund:'#eef2f7',tafel:'#111318',spiegel:0xe02a34,f:[[-2.45,.46],[-2.25,.60],[-1.95,.70],[-1.55,.77],[-1.1,.73],[-.5,.58],[.1,.54],[.7,.60],[1.2,.70],[1.6,.77],[2.0,.76],[2.4,.68]],
  flosse:[[.62,1.02],[.98,1.19],[2.18,1.20],[2.2,1.06],[2.08,.98],[2.2,.72],[1.5,.70]],farbe:0xe9f0f8,platte:[[2.18,.66],[2.24,.96],[2.22,1.21],[2.54,1.21],[2.54,.94],[2.46,.78],[2.46,.62]],fluegel:1.06,
  mal(L,l,t,V){const K='#14161b',R='#dc2a34',B='#2238a8',H='#5ab4e8',G='#b9c6d6';
   L.flaeche('oben',K,[[-2.6,.02],[-1.1,.02],[-1.1,.62],[-1.0,1.05],[-2.6,1.05]]);L.flaeche('oben',G,[[-2.0,-.20],[-1.5,-.36],[-1.15,-.12],[-1.15,.02],[-2.1,.02]]);L.flaeche('oben',G,[[-1.95,-.72],[-1.6,-.62],[-1.3,-.90],[-1.8,-1.0]]);
   L.flaeche('oben',R,[[-.42,-.50],[-.28,-.46],[-.28,.46],[-.42,.50]]);const d=(f,p)=>L.flaeche('oben',f,p);
   for(const s of [-1,1]){d(B,[[-.6,s*.62],[.25,s*.55],[.55,s*1.05],[-.95,s*1.05]]);d(H,[[-.3,s*.70],[.05,s*.64],[-.05,s*.92]]);d(R,[[.25,s*.55],[.75,s*.30],[1.15,s*.62],[.62,s*1.05],[.45,s*1.05]]);d(G,[[1.3,s*.35],[1.75,s*.70],[1.35,s*.92]]);d(B,[[1.7,s*.90],[2.0,s*.55],[2.15,s*1.0]]);d(H,[[2.0,s*.55],[2.35,s*.60],[2.15,s*.95]]);d(K,[[1.40,s*.70],[1.44,s*.86],[1.80,s*.86],[1.80,s*.70]])}
   d(R,[[-.05,-.30],[.35,-.30],[.12,.05]]);d(B,[[.1,.05],[.5,-.2],[.62,.3],[.2,.34]]);
   // Doppelniere, außen von einer Leuchtlinie gerahmt
   for(const s of [-1,1]){const r=[[s*.05,.40],[s*.46,.475],[s*.62,.42],[s*.56,.27],[s*.20,.21],[s*.05,.25]];L.flaeche('vorn','#050608',r);const f=s<0?0x4f9cff:0xff3a3a;for(let i=0;i<6;i++){leiste(l,V,f,[r[i],r[(i+1)%6]],.009,3)}
    L.flaeche('vorn','#0c0e12',[[s*.68,.60],[s*1.02,.64],[s*1.02,.20],[s*.72,.24]]);L.flaeche('seiten','#0c0e12',[[-2.55,.62],[-2.05,.68],[-2.12,.40],[-2.55,.26]]);
    for(const k of [0,.085])leiste(l,V,0xf6fbff,[[s*(.80+k),.55-k*.3],[s*(.72+k),.40-k*.3]],.017);
    // Heckleuchten als liegendes Y
    for(const [a,b] of [[[.93,.68],[.70,.52]],[[.95,.52],[.70,.52]],[[.93,.36],[.70,.52]]])l.stab(0xff2a24,[s*a[0],a[1],2.46],[s*b[0],b[1],2.44],.015);
    t.platte(0x2238a8,s*.975,.034,[[2.23,1.08],[2.22,1.21],[2.54,1.21]]);t.platte(0xdc2a34,s*.975,.034,[[2.24,.98],[2.23,1.08],[2.54,1.21],[2.54,1.04]]);t.platte(0xeef2f7,s*.975,.034,[[2.22,.90],[2.24,.98],[2.54,1.04],[2.54,.94],[2.48,.85]])}
   L.flaeche('seiten',K,[[-2.6,.8],[-2.05,.72],[-1.95,0],[-2.6,0]]);const S=(f,p)=>L.flaeche('seiten',f,p);S(B,[[-1.05,.66],[-.2,.66],[.35,.62],[.05,.34],[-.95,.28]]);S(H,[[-1.1,.60],[-.85,.62],[-.80,.48],[-1.05,.44]]);S(R,[[.35,1.1],[.85,1.1],[.55,.56],[.80,.44],[.10,.38],[.18,.56]]);S(H,[[1.0,.9],[1.3,.62],[1.12,.60]]);S(B,[[1.35,.86],[1.52,.62],[1.25,.62]]);S(K,[[1.0,.30],[1.35,.52],[1.7,.50],[2.05,.56],[2.65,.50],[2.65,0],[.9,0]]);S(K,[[-1.05,.24],[.9,.24],[1.1,.30],[1.1,0],[-1.05,0]]);
   L.text('seiten','SPEEDWAY',.62,.32,.09,K);L.flaeche('seiten','#111318',[[-.92,.52],[-.60,.52],[-.60,.26],[-.92,.26]]);
   t.platte(0xdc2a34,0,.036,[[.62,1.02],[.98,1.19],[1.22,1.19],[.94,.92]]);t.platte(0x5ab4e8,0,.036,[[1.22,1.19],[1.30,1.19],[1.02,.90],[.94,.92]]);t.platte(0x2238a8,0,.036,[[1.62,1.195],[1.74,1.195],[1.64,1.08]]);t.platte(0x14161b,0,.036,[[2.02,1.198],[2.18,1.20],[2.2,1.06],[2.08,.98],[2.16,.80],[2.0,.88]]);t.platte(0x2238a8,0,.036,[[1.92,1.198],[2.02,1.198],[2.0,.88],[1.94,.80]])}},
 // 5,10 x 2,00 x 1,055 m, Radstand 3,150 m
 'Ferrari 499P':{nr:'50',grund:'#d3121b',f:[[-2.45,.34],[-2.25,.48],[-1.95,.67],[-1.55,.80],[-1.1,.75],[-.5,.56],[.1,.52],[.7,.55],[1.15,.72],[1.6,.83],[2.0,.78],[2.4,.66]],
  flosse:[[.35,1.04],[.8,1.13],[1.35,1.0],[1.62,.98],[1.78,1.18],[2.16,1.19],[2.16,1.06],[2.0,.98],[2.02,.66],[1.4,.70]],platte:[[1.95,.76],[2.18,.98],[2.24,1.20],[2.54,1.20],[2.55,.96],[2.42,.78],[2.42,.64]],fluegel:1.02,
  mal(L,l,t,V){const K='#121317',G='#f5c518',W='#f4f4f0',R='#d3121b';
   // gelber Streifen und Startnummer im Oval auf der Front
   L.strich('oben',G,.13,[[-2.5,0],[-1.15,0]]);L.strich('oben',K,.05,[[-2.0,0],[-1.15,0]]);const e=(x,y)=>Array.from({length:28},(_,i)=>[-1.80+x*Math.cos(i*Math.PI/14),y*Math.sin(i*Math.PI/14)]);L.flaeche('oben',G,e(.36,.40));L.flaeche('oben',W,e(.32,.36));L.flaeche('oben',R,[[-1.94,-.24],[-1.68,-.24],[-1.68,.24],[-1.94,.24]]);
   L.flaeche('oben',G,[[-.46,-.52],[-.28,-.46],[-.28,.46],[-.46,.52]]);for(const s of [-1,1]){L.strich('oben',G,.13,[[-.05,s*.28],[.35,s*.46],[.95,s*.98]]);L.strich('oben',R,.02,[[-.05,s*.28],[.35,s*.46],[.95,s*.98]]);L.flaeche('oben',K,[[-1.80,s*.68],[-1.76,s*.90],[-1.25,s*.90],[-1.25,s*.68]]);L.flaeche('oben',K,[[1.40,s*.72],[1.44,s*.86],[1.85,s*.86],[1.85,s*.72]]);
    L.flaeche('oben','#2350a8',[[-2.36,s*.42],[-2.20,s*.86],[-2.10,s*.84],[-2.28,s*.42]]);L.flaeche('vorn','#0c0e12',[[s*.50,.36],[s*1.0,.46],[s*1.0,.20],[s*.66,.18]]);L.flaeche('seiten','#0c0e12',[[-2.55,.46],[-2.10,.52],[-2.10,.28],[-2.55,.20]]);
    leiste(l,V,0xf6fbff,[[s*.42,.352],[s*.88,.44]],.014,8);for(let i=0;i<3;i++)for(let j=0;j<3;j++){const x=s*(.76+i*.045),y=.24+j*.05,z=V(x,y,0);l.kiste(0xe6f2ff,x-.014,x+.014,y,y+.028,z-.012,z+.02)}
    for(let i=0;i<3;i++)t.platte(0xd3121b,s*.975,.034,[[2.26+i*.07,.80],[2.33+i*.07,.98],[2.355+i*.07,.98],[2.285+i*.07,.80]]);t.platte(0x15171b,s*.985,.03,[[2.18,.60],[2.46,.62],[2.55,.45],[2.55,.24],[2.42,.12],[2.2,.12]]);t.stab(0xd3121b,[s*.96,.66,2.36],[s*1.0,.67,2.60],.012)}
   L.flaeche('vorn',K,[[-.52,.31],[.52,.31],[.66,.10],[-.66,.10]]);L.flaeche('seiten',G,[[.05,1.1],[.30,1.1],[.80,.52],[1.02,.28],[.72,.26],[.50,.52]]);L.strich('seiten',R,.02,[[.25,1.1],[.72,.54],[.94,.28]]);
   L.flaeche('seiten',K,[[-1.05,.26],[-.35,.26],[-.1,.36],[.55,.36],[.8,.26],[1.05,.24],[1.05,0],[-1.05,0]]);L.flaeche('seiten',K,[[1.98,.44],[2.65,.50],[2.65,0],[1.98,0]]);L.flaeche('seiten',K,[[-2.55,.20],[-1.94,.24],[-1.94,0],[-2.55,0]]);L.text('seiten','SPEEDWAY',.02,.47,.09,W);
   // unterer Flügel mit durchgehendem Leuchtband
   t.kiste(0x15171b,-.96,.96,.70,.73,2.28,2.50);l.kiste(0xff2a24,-.95,.95,.705,.725,2.50,2.515)}}
};
function proto(name){const o=PROTO[name],Z=[-1.52,1.62],S=0x121418,L=new Lack(260),t=new Teile(),l=new Teile();L.grund(o.grund);const form=protoform(o.f);o.mal(L,l,t,tiefe(form));
 L.flaeche('oben','#10161b',[[-1.12,-.40],[-.95,-.56],[-.42,-.53],[-.42,.53],[-.95,.56],[-1.12,.40]]);L.flaeche('seiten','#1a2229',[[-1.05,.64],[-.42,.93],[-.05,1.0],[.34,.95],[.44,.82],[.24,.68],[-.2,.62]]);L.strich('seiten','#0c0d10',.05,[[-.52,.62],[-.36,1.0]]);
 L.text('oben','OVAL 1,5',-.35,0,.09,o.nr==='50'?'#121317':'#f4f6f8',{dreh:90});for(const z of Z)L.kreis('seiten','#07080a',z,.35,.42);L.flaeche('hinten','#0d0e11',[[-1.05,.58],[1.05,.58],[1.05,0],[-1.05,0]]);
 const n=o.nr==='50'?[-.66,.46,.20]:o.nr==='38'?[-.92,.36,.20]:[-.76,.39,.21];L.text('seiten',o.nr,n[0],n[1],n[2],'#f4f6f8');L.text('oben',o.nr,o.nr==='50'?-1.81:-1.48,0,.22,'#f4f6f8',{dreh:90,rand:[['#15171b',.02]]});
 t.kiste(S,-.99,.99,.07,.11,-2.58,-2.05).kiste(S,-.95,.95,.08,.14,-1.0,1.1).kiste(S,-.95,.95,.12,.32,2.0,2.48);for(let i=-2;i<3;i++)t.kiste(S,i*.32-.012,i*.32+.012,.10,.42,2.25,2.55);
 for(const s of [-1,1])t.platte(S,s*.975,.03,o.platte).kiste(S,s*.98-.02,s*.98+.02,.10,.36,2.2,2.56).stab(S,[s*.66,.66,-.92],[s*.86,.82,-1.0],.018).kiste(o.spiegel||S,s*.90-.10,s*.90+.10,.78,.89,-1.05,-.95);
 t.kiste(S,-.97,.97,o.fluegel,o.fluegel+.03,2.24,2.5,.08);const hz=kurve([[-.02,.17],[.25,.17],[.9,.05]]),hh=kurve([[-.02,1.15],[.2,1.16],[.95,1.03]]);
 t.geo(haut(stufen(-.02,.95,8),z=>[[0,.95],[hz(z)*1.15,.95],[hz(z),hh(z)-.03],[hz(z)*.8,hh(z)],[0,hh(z)]]),S).platte(o.farbe||S,0,.03,o.flosse);t.stab(S,[.12,1.0,-.3],[.12,1.3,-.26],.005);
 return innenraum(fertig('963',[form],L,t,l,[-1,1].flatMap(s=>Z.map(z=>[s*.845,z,.355,.33]))),.56,.66,-.86,-.2,.66,[[[.55,.62,-1.0],[.42,1.04,-.2]]])}

// ---- GT3-Wagen: gemeinsamer Bauplan, Form und Bemalung je Wagen in GT
const GT={
 // Maße: BMW 5,02 x 2,04 m, Radstand 2,917 m
 'BMW M4 GT3':{nr:'33',grund:'#1b1d21',Z:[-1.60,1.317],hoch:.0,
  b:[[-2.42,.16],[-2.2,.10],[1.6,.10],[2.2,.32]],w:[[-2.42,.84],[-2.28,.95],[-1.6,1.02],[-.7,.95],[.5,.95],[1.3,1.02],[2.0,.99],[2.2,.92]],
  f:[[-2.42,.66],[-2.25,.77],[-1.6,.86],[-.8,.86],[0,.85],[.7,.89],[1.3,.95],[1.9,.95],[2.2,.90]],d:[[-2.42,.68],[-2.25,.78],[-1.6,.85],[-.95,.94],[0,.91],[1,.95],[1.85,.97],[2.2,.94]],
  r:[[-2.42,.70],[-2.25,.80],[-1.6,.90],[-1.02,.98],[-.9,1.02],[-.25,1.27],[.1,1.30],[.6,1.28],[1.2,1.16],[1.85,1.0],[2.2,.97]],ws:[-.98,-.28],hs:[1.0,1.72],
  seite:[[-.70,.95],[-.20,1.19],[.55,1.215],[1.05,1.09],[1.30,.985],[.6,.95]],saeule:.42,sitz:.18,fl:[2.12,1.34],
  mal(L,l,t,V){L.flaeche('oben','#24272c',[[-2.1,-.45],[-1.1,-.62],[-1.1,.62],[-2.1,.45]]);for(const s of [-1,1])L.strich('oben','#0b0c0e',.03,[[-2.2,s*.25],[-1.1,s*.42]]);
   // große Doppelniere
   for(const s of [-1,1]){L.flaeche('vorn','#050607',[[s*.05,.73],[s*.33,.75],[s*.42,.62],[s*.40,.34],[s*.30,.22],[s*.06,.22]]);L.strich('vorn','#3a3e44',.022,[[s*.05,.73],[s*.33,.75],[s*.42,.62],[s*.40,.34],[s*.30,.22],[s*.05,.22],[s*.05,.73]]);
    L.flaeche('vorn','#08090a',[[s*.52,.38],[s*.80,.40],[s*.84,.20],[s*.50,.20]]);L.flaeche('vorn','#0a0b0d',[[s*.50,.73],[s*.90,.77],[s*.92,.66],[s*.56,.62]]);
    for(const m of [.62,.80])l.kiste(0xf4faff,s*m-.06,s*m+.06,.665,.69,-2.44,-2.36);
    L.flaeche('seiten','#0a0b0d',[[-2.5,.76],[-2.10,.80],[-2.16,.68],[-2.5,.66]]);l.kiste(0xff2a20,s*.80-.13,s*.80+.12,.80,.845,2.17,2.215);l.kiste(0xff2a20,s*.93-.02,s*.93+.03,.80,.84,2.0,2.17)}
   L.flaeche('hinten','#060708',[[-.75,.42],[.75,.42],[.66,.05],[-.66,.05]]);L.text('seiten','SPEEDWAY',-.15,.76,.10,'#f2f4f6');L.text('hinten','SPEEDWAY',0,.55,.10,'#f2f4f6')
   L.flaeche('seiten','#08090a',[[.50,.68],[.82,.74],[.74,.40],[.56,.44]]);for(const [z,y] of [[-1.98,.60],[1.72,.62]])L.flaeche('seiten','#e8e12a',[[z,y],[z+.04,y+.09],[z+.06,y-.03]])}},
 // 4,785 x 2,05 m; Radstand geschätzt
 'Toyota GR GT3':{nr:'85',grund:'#4b4f57',Z:[-1.50,1.23],
  b:[[-2.38,.18],[-2.15,.10],[1.5,.10],[2.12,.34]],w:[[-2.38,.72],[-2.2,.90],[-1.5,1.025],[-.6,.95],[.4,.95],[1.23,1.025],[1.9,.99],[2.12,.92]],
  f:[[-2.38,.52],[-2.2,.62],[-1.5,.83],[-.8,.82],[.2,.80],[.7,.84],[1.23,.91],[1.8,.90],[2.12,.86]],d:[[-2.38,.54],[-2.2,.62],[-1.5,.78],[-.6,.90],[.3,.88],[1.1,.92],[1.8,.93],[2.12,.92]],
  r:[[-2.38,.56],[-2.2,.65],[-1.5,.83],[-.72,.93],[-.6,.96],[.02,1.16],[.3,1.19],[.7,1.17],[1.3,1.03],[1.85,.93],[2.02,.955],[2.12,.95]],ws:[-.68,.0],hs:[1.0,1.7],
  seite:[[-.38,.92],[.06,1.10],[.62,1.125],[1.02,1.03],[1.12,.95],[.6,.91]],saeule:.60,sitz:.45,fl:[2.02,1.30],
  mal(L,l,t,V){for(const s of [-1,1]){L.strich('oben','#24272c',.09,[[-1.85,s*.34],[-1.35,s*.42]]);for(let i=0;i<4;i++)t.kiste(0x3a3e45,s*.80-.10,s*.80+.10,.845,.885,-1.62+i*.11,-1.55+i*.11,.4);
    L.flaeche('vorn','#0b0d0f',[[s*.46,.62],[s*.92,.70],[s*.95,.60],[s*.55,.55]]);L.flaeche('seiten','#0b0d0f',[[-2.45,.62],[-1.92,.74],[-1.98,.64],[-2.45,.54]]);l.kiste(0xf4faff,s*.66-.10,s*.66+.10,.585,.612,-2.33,-2.22);l.kiste(0xf4faff,s*.82-.04,s*.82+.05,.615,.645,-2.24,-2.14);
    L.flaeche('vorn','#1d2024',[[s*.60,.46],[s*.92,.48],[s*.88,.32],[s*.64,.32]]);for(const m of [.70,.82])l.kiste(0xdfe8ee,s*m-.035,s*m+.035,.36,.43,-2.33+(m-.7)*.6,-2.28+(m-.7)*.6);
    l.kiste(0xff2a20,s*.72-.2,s*.72+.2,.79,.812,2.08,2.135);L.flaeche('hinten','#101214',[[s*.62,.66],[s*.86,.66],[s*.80,.40],[s*.66,.40]]);L.strich('seiten','#e9edf0',.02,[[1.86,.74],[1.92,.60],[1.80,.24]])}
   L.flaeche('vorn','#070809',[[-.52,.48],[.52,.48],[.40,.18],[-.40,.18]]);L.strich('vorn','#30343a',.02,[[-.5,.42],[.5,.42]]);L.flaeche('oben','#1a1c20',[[-1.75,-.30],[-1.5,-.34],[-1.5,.34],[-1.75,.30]]);
   L.flaeche('seiten','#0b0c0e',[[-1.02,.78],[-.76,.78],[-.80,.30],[-.98,.30]]);L.flaeche('seiten','#33363c',[[-.7,.30],[.8,.34],[.9,.12],[-.7,.12]]);for(let i=0;i<8;i++)L.strich('seiten','#0b0c0e',.014,[[-.58+i*.035,.26],[-.58+i*.035,.16]]);L.kreis('seiten','#7d5a45',-.2,.22,.045);
   L.flaeche('hinten','#08090a',[[-.7,.38],[.7,.38],[.6,.05],[-.6,.05]]);l.kiste(0xff2a20,-.03,.03,.42,.54,2.10,2.15);t.kiste(0xd8202a,.24,.32,.47,.50,-2.44,-2.36)}},
 // 4,746 x 2,049 x 1,238 m; Radstand geschätzt
 'Mercedes-AMG GT3':{nr:'77',grund:'#f07a10',ziffer:'#101214',Z:[-1.50,1.13],spiegel:0xf07a10,platte:0xf07a10,
  b:[[-2.32,.18],[-2.1,.10],[1.5,.10],[2.1,.34]],w:[[-2.32,.78],[-2.15,.93],[-1.5,1.025],[-.7,.95],[.3,.95],[1.13,1.025],[1.8,.97],[2.1,.84]],
  f:[[-2.32,.58],[-2.12,.71],[-1.5,.85],[-.7,.84],[.2,.82],[.6,.86],[1.13,.94],[1.7,.89],[2.1,.74]],d:[[-2.32,.60],[-2.1,.72],[-1.4,.84],[-.55,.92],[.3,.89],[1.1,.93],[1.7,.90],[2.1,.77]],
  r:[[-2.32,.62],[-2.1,.75],[-1.4,.90],[-.65,.97],[-.52,1.0],[.08,1.215],[.35,1.238],[.8,1.20],[1.45,1.02],[1.9,.88],[2.1,.80]],ws:[-.62,.05],hs:[.95,1.6],
  seite:[[-.32,.925],[.12,1.145],[.70,1.165],[1.10,1.05],[1.24,.965],[.6,.92]],saeule:.62,sitz:.45,fl:[2.0,1.28],
  mal(L,l,t,V){const K='#14161a',P='#f07a10';for(const s of [-1,1]){L.flaeche('oben',K,[[-1.75,s*.36],[-1.65,s*.72],[-.65,s*.80],[-.65,s*.36]]);L.strich('oben',P,.03,[[-1.8,s*.44],[-.6,s*.44]]);L.strich('oben',K,.07,[[-2.2,s*.28],[-1.7,s*.36]]);L.strich('oben',K,.05,[[.05,s*.30],[1.0,s*.30]]);
    L.flaeche('vorn','#0c0e11',[[s*.62,.70],[s*.86,.78],[s*.92,.62],[s*.74,.54]]);L.flaeche('seiten','#0c0e11',[[-2.4,.72],[-1.95,.80],[-2.0,.66],[-2.4,.56]]);l.stab(0xf4faff,[s*.66,.70,-2.24],[s*.86,.745,-2.13],.012);l.stab(0xf4faff,[s*.66,.70,-2.24],[s*.76,.60,-2.27],.010);
    l.kiste(0xff2a20,s*.62-.18,s*.62+.18,.70,.73,2.05,2.115);L.flaeche('vorn',K,[[s*.72,.34],[s*1.05,.40],[s*1.05,.16],[s*.66,.18]])}
   L.flaeche('vorn','#07080a',[[-.60,.52],[-.48,.62],[.48,.62],[.60,.52],[.66,.28],[.56,.20],[-.56,.20],[-.66,.28]]);for(let i=0;i<13;i++)L.strich('vorn','#9aa0a7',.016,[[-.54+i*.09,.60-Math.abs(i-6)*.008],[-.54+i*.09,.30]]);
   L.flaeche('seiten',K,[[-1.05,.86],[.9,.84],[1.02,.76],[-.95,.76]]);L.strich('seiten',K,.045,[[-1.0,.40],[.2,.42],[.75,.54],[.95,.72]]);L.strich('seiten',K,.03,[[-.95,.32],[.35,.35],[.85,.47]]);L.flaeche('seiten',K,[[.25,.70],[.86,.70],[.72,.58],[.2,.60]]);
   for(let i=0;i<4;i++)L.strich('seiten',K,.03,[[-.45+i*.09,.70],[-.38+i*.09,.52]]);L.flaeche('seiten','#101114',[[-.95,.24],[.85,.27],[.85,0],[-.95,0]]);for(let i=0;i<5;i++)L.strich('seiten','#c9ced3',.03,[[-.62+i*.08,.15],[-.58+i*.08,.23]]);
   L.flaeche('hinten','#0a0b0d',[[-.72,.40],[.72,.40],[.6,.05],[-.6,.05]])}},
 // Radstand 2,507 m; Länge aus dem Seitenfoto geschätzt
 'Porsche 911 GT3 R':{nr:'91',grund:'#141518',Z:[-1.36,1.147],nabe:'#d8202a',platte:0x17181b,rot:true,
  b:[[-2.2,.18],[-2.0,.10],[1.4,.10],[2.04,.36]],w:[[-2.2,.80],[-2.02,.93],[-1.36,1.01],[-.6,.93],[.2,.93],[1.147,1.025],[1.7,.99],[2.04,.86]],
  f:[[-2.2,.50],[-2.0,.66],[-1.72,.80],[-1.36,.86],[-.7,.80],[0,.78],[.5,.84],[1.147,.94],[1.6,.90],[2.04,.74]],d:[[-2.2,.50],[-1.95,.60],[-1.36,.73],[-.75,.89],[0,.87],[.8,.93],[1.3,.93],[1.8,.89],[2.04,.77]],
  r:[[-2.2,.51],[-1.95,.62],[-1.36,.77],[-.86,.92],[-.76,.955],[-.12,1.225],[.12,1.25],[.5,1.225],[1.2,1.06],[1.74,.92],[1.92,.93],[2.04,.82]],ws:[-.84,-.15],hs:[.98,1.6],
  seite:[[-.56,.905],[-.06,1.145],[.55,1.165],[1.05,1.05],[1.42,.945],[.7,.91]],saeule:.56,sitz:.25,fl:[2.0,1.31],
  mal(L,l,t,V){const P='#e2231a';L.flaeche('oben',P,[[-1.55,-.06],[2.3,-.06],[2.3,.06],[-1.55,.06]]);L.flaeche('oben','#3b3f45',[[-1.5,-.45],[-.86,-.62],[-.86,-.06],[-1.5,-.06]]);L.flaeche('oben','#3b3f45',[[-1.5,.45],[-.86,.62],[-.86,.06],[-1.5,.06]]);
   L.strich('seiten',P,.028,[[-.72,.90],[-.40,1.06],[-.08,1.185],[.5,1.20],[1.0,1.10],[1.45,.96]]);
   for(const s of [-1,1]){const g=new THREE.SphereGeometry(.125,14,10);g.scale(1,1,.5);g.rotateX(-.65);g.translate(s*.76,.665,-1.90);t.geo(g,0x1b1e22);for(const a of [-1,1])for(const e of [-1,1])l.kiste(0xf6fbff,s*.76+a*.045-.028,s*.76+a*.045+.028,.675+e*.034-.016,.675+e*.034+.016,-2.005+e*.035,-1.96+e*.035);
    L.flaeche('seiten',P,[[-.98,.72],[-.84,.72],[-.90,.42],[-1.0,.42]]);t.kiste(P,s*.97-.05,s*1.02+.03,.40,.42,-2.12,-1.88).kiste(0x2a2d31,s*.97-.05,s*1.02+.03,.27,.29,-2.14,-1.88)}
   L.flaeche('vorn','#060708',[[-.62,.36],[.62,.36],[.70,.16],[-.70,.16]]);L.strich('hinten',P,.018,[[-.95,.30],[-.7,.44],[-.2,.46],[.2,.46],[.7,.44],[.95,.30]]);L.flaeche('hinten','#070809',[[-.62,.42],[.62,.42],[.6,.05],[-.6,.05]]);
   l.kiste(0xff2a20,-.82,.82,.735,.758,2.03,2.06);L.flaeche('seiten','#0a0b0d',[[.42,.70],[.66,.74],[.72,.38],[.60,.42]]);L.strich('seiten',P,.03,[[-.95,.115],[.75,.115]]);t.kiste(P,-.95,.95,.10,.125,-2.30,-2.12)}},
 // Länge und Radstand aus den Fotos geschätzt
 'Ford Mustang GT3':{nr:'68',grund:'#2a2f7a',Z:[-1.50,1.22],platte:0x8a8f96,buegel:0x8a8f96,
  b:[[-2.38,.20],[-2.2,.10],[1.6,.10],[2.18,.32]],w:[[-2.38,.86],[-2.24,.95],[-1.5,1.02],[-.7,.95],[.4,.95],[1.22,1.02],[1.9,.98],[2.18,.90]],
  f:[[-2.38,.68],[-2.2,.77],[-1.5,.88],[-.8,.87],[0,.85],[.6,.90],[1.22,.97],[1.8,.95],[2.18,.88]],d:[[-2.38,.70],[-2.2,.79],[-1.5,.89],[-.75,.96],[0,.92],[1,.96],[1.8,.97],[2.18,.93]],
  r:[[-2.38,.72],[-2.2,.82],[-1.5,.94],[-.85,1.0],[-.72,1.03],[-.05,1.27],[.25,1.30],[.65,1.275],[1.25,1.14],[1.8,1.0],[2.05,.985],[2.18,.95]],ws:[-.80,-.08],hs:[1.0,1.7],
  seite:[[-.50,.96],[.0,1.19],[.62,1.21],[1.10,1.08],[1.32,.99],[.6,.95]],saeule:.52,sitz:.32,fl:[2.08,1.34],
  mal(L,l,t,V){const G='#f4cf1c';L.flaeche('seiten',G,[[-.95,.34],[-.5,.36],[.9,.40],[1.0,.24],[-.95,.22]]);L.flaeche('seiten',G,[[1.02,1.02],[1.5,.98],[2.3,.80],[2.3,.52],[1.95,.60],[1.7,.80]]);for(let i=0;i<8;i++)L.strich('seiten','#2a2f7a',.025,[[1.25+i*.085,1.0],[1.33+i*.085,.80]]);
   for(let i=0;i<6;i++)L.strich('seiten',G,.025,[[-2.05+i*.05,.30],[-1.98+i*.05,.46]]);L.flaeche('seiten','#3a3d42',[[-1.0,.22],[1.0,.24],[1.0,0],[-1.0,0]]);L.flaeche('seiten','#3a3d42',[[-2.5,.30],[-1.95,.26],[-1.95,0],[-2.5,0]]);
   L.flaeche('seiten','#f4f4f0',[[-.72,.78],[-.36,.78],[-.36,.44],[-.72,.44]]);L.flaeche('seiten','#1f9a55',[[-.72,.78],[-.36,.78],[-.36,.69],[-.72,.69]]);L.flaeche('seiten',G,[[-.72,.53],[-.36,.53],[-.36,.44],[-.72,.44]]);L.text('seiten','68',-.54,.61,.15,'#101214');
   L.strich('seiten',G,.02,[[-.22,.66],[.55,.70],[.60,.55],[-.18,.50],[-.22,.66]]);L.text('seiten','SPEEDWAY',.18,.60,.10,G);
   L.flaeche('vorn','#2c2f34',[[-.62,.74],[.62,.74],[.58,.58],[-.58,.58]]);L.flaeche('vorn',G,[[-1,.52],[-.6,.56],[.6,.56],[1,.52],[1,.40],[.62,.50],[-.62,.50],[-1,.40]]);L.flaeche('vorn','#0a0b0d',[[-.55,.44],[.55,.44],[.48,.18],[-.48,.18]]);
   for(const s of [-1,1]){L.flaeche('vorn','#0b0c0e',[[s*.60,.74],[s*.98,.76],[s*.98,.62],[s*.62,.62]]);L.flaeche('seiten','#0b0c0e',[[-2.5,.74],[-2.12,.76],[-2.12,.66],[-2.5,.62]]);l.kiste(0xffd84a,s*.78-.15,s*.78+.14,.725,.74,-2.38,-2.29);for(let i=0;i<3;i++)l.kiste(0xf4faff,s*(.67+i*.10)-.028,s*(.67+i*.10)+.028,.655,.70,-2.40+i*.015,-2.33+i*.015);for(let i=0;i<3;i++)l.kiste(0xff2a20,s*(.50+i*.13)-.035,s*(.50+i*.13)+.035,.74,.86,2.15,2.19);
    L.strich('oben','#14161a',.10,[[-1.7,s*.36],[-1.25,s*.40]])}
   L.flaeche('oben',G,[[-.14,-.56],[-.02,-.52],[-.02,.52],[-.14,.56]]);L.flaeche('hinten','#0a0b0d',[[-.75,.42],[.75,.42],[.62,.05],[-.62,.05]])}},
 // 4,599 x 1,997 x 1,171 m, Radstand 2,70 m; Mittelmotor, Kanzel weit vorn
 'Audi R8 LMS GT3':{nr:'15',grund:'#d9dade',ziffer:'#101214',Z:[-1.36,1.34],
  b:[[-2.22,.18],[-2.0,.10],[1.5,.10],[2.08,.34]],w:[[-2.22,.80],[-2.05,.92],[-1.36,.995],[-.6,.93],[.4,.94],[1.34,.998],[1.8,.97],[2.08,.90]],
  f:[[-2.22,.54],[-2.05,.63],[-1.36,.82],[-.7,.80],[.1,.80],[.7,.86],[1.34,.90],[1.8,.88],[2.08,.82]],d:[[-2.22,.55],[-2.0,.63],[-1.36,.74],[-.95,.83],[-.1,.88],[.8,.90],[1.6,.91],[2.08,.86]],
  r:[[-2.22,.57],[-2.0,.66],[-1.36,.78],[-1.0,.88],[-.88,.92],[-.18,1.15],[.12,1.17],[.5,1.15],[1.2,1.02],[1.8,.93],[2.08,.88]],ws:[-.95,-.22],hs:[.62,1.5],
  seite:[[-.64,.89],[-.12,1.08],[.38,1.10],[.62,1.02],[.66,.92],[.1,.88]],saeule:.36,sitz:.10,fl:[1.98,1.24],
  mal(L,l,t,V){const R='#ea3348',G='#8d8f96',K='#17181c';let z=5;const q=()=>(z=z*16807%2147483647)/2147483647;
   for(let i=0;i<46;i++){const a=-2.1+q()*4,b=.22+q()*.6,c=.14+q()*.42,d=.05+q()*.12;L.flaeche('seiten',[R,R,R,G,K,'#f2f2f4','#c4c5ca'][q()*7|0],[[a,b+d],[a+c,b+d],[a+c,b],[a,b]])}
   L.flaeche('seiten',R,[[-.95,.78],[.42,.78],[.30,.52],[-.80,.46]]);L.flaeche('seiten',R,[[1.5,.86],[2.2,.86],[2.2,.56],[1.75,.70]]);
   for(let i=0;i<22;i++){const a=-2.0+q()*1.0,b=-.8+q()*1.5,c=.2+q()*.5,d=.05+q()*.16;L.flaeche('oben',[R,G,'#f4f4f6','#f0a0a8',K][q()*5|0],[[a,b],[a+c,b],[a+c,b+d],[a,b+d]])}
   for(let a=-1.95;a<-1.0;a+=.16)for(let b=-.5;b<.55;b+=.18){L.strich('oben',K,.008,[[a-.035,b],[a+.035,b]]);L.strich('oben',K,.008,[[a,b-.035],[a,b+.035]])}for(let a=-.7;a<.4;a+=.15)for(const b of [.38,.52,.66]){L.strich('seiten',K,.008,[[a-.035,b],[a+.035,b]]);L.strich('seiten',K,.008,[[a,b-.035],[a,b+.035]])}
   // Blende vor dem Hinterrad, achteckiger Grill, schmale Scheinwerfer
   L.flaeche('seiten',K,[[.46,.86],[.86,.88],[.80,.40],[.60,.32]]);L.flaeche('seiten','#e6e6ea',[[.58,.84],[.76,.85],[.72,.44],[.64,.40]]);
   L.flaeche('vorn',K,[[-.98,.46],[-.6,.52],[.6,.52],[.98,.46],[.98,.16],[-.98,.16]]);L.flaeche('vorn','#050608',[[-.62,.42],[-.52,.50],[.52,.50],[.62,.42],[.52,.18],[-.52,.18]]);L.strich('vorn','#4a4d54',.018,[[-.62,.42],[-.52,.50],[.52,.50],[.62,.42],[.52,.18],[-.52,.18],[-.62,.42]]);L.text('vorn','SPEEDWAY',0,.455,.05,R);
   for(const s of [-1,1]){L.flaeche('vorn','#0c0e11',[[s*.50,.56],[s*.96,.66],[s*.96,.55],[s*.56,.51]]);L.flaeche('oben','#0c0e11',[[-2.2,s*.52],[-2.1,s*.90],[-1.90,s*.93],[-1.98,s*.62]]);L.flaeche('seiten','#0c0e11',[[-2.3,.62],[-1.86,.72],[-1.90,.60],[-2.3,.50]]);leiste(l,V,0xf4faff,[[s*.54,.525],[s*.84,.555],[s*.88,.61]],.013);leiste(l,V,0xf4faff,[[s*.62,.565],[s*.80,.595]],.012);
    for(const y of [.25,.36])t.kiste(K,s*.95-.07,s*.95+.07,y,y+.02,-2.12,-1.84);l.kiste(0xff2a20,s*.70-.20,s*.70+.20,.735,.77,2.05,2.105);l.kiste(0xff2a20,s*.52-.02,s*.52+.02,.69,.77,2.06,2.108);L.flaeche('oben',K,[[-1.62,s*.62],[-1.58,s*.88],[-1.10,s*.88],[-1.10,s*.62]]);for(let i=0;i<6;i++)L.strich('oben','#c9cad0',.035,[[-1.56+i*.085,s*.64],[-1.56+i*.085,s*.88]])}
   L.flaeche('hinten','#0c0e11',[[-.90,.80],[.90,.80],[.86,.10],[-.86,.10]]);L.strich('hinten',R,.012,[[-.8,.64],[.8,.64]]);L.strich('hinten',R,.012,[[-.7,.36],[.7,.36]])}},
 // Maße geschätzt; Radstand wie beim Straßenwagen angenommen
 'Aston Martin Vantage GT3':{nr:'007',grund:'#0b6f63',Z:[-1.42,1.28],spiegel:0xc9e21c,
  b:[[-2.30,.18],[-2.1,.10],[1.5,.10],[2.12,.34]],w:[[-2.30,.76],[-2.12,.92],[-1.42,1.02],[-.6,.94],[.4,.94],[1.28,1.02],[1.8,.97],[2.12,.84]],
  f:[[-2.30,.56],[-2.12,.68],[-1.42,.86],[-.7,.84],[.2,.81],[.7,.86],[1.28,.94],[1.75,.90],[2.12,.84]],d:[[-2.30,.57],[-2.1,.68],[-1.42,.80],[-.6,.92],[.3,.89],[1.1,.93],[1.7,.94],[2.12,.93]],
  r:[[-2.30,.59],[-2.1,.71],[-1.42,.86],[-.72,.95],[-.58,.985],[.05,1.22],[.32,1.245],[.7,1.22],[1.35,1.06],[1.8,.97],[2.02,.98],[2.12,.95]],ws:[-.66,.0],hs:[.95,1.6],
  seite:[[-.36,.92],[.08,1.145],[.62,1.17],[1.02,1.06],[1.20,.97],[.6,.915]],saeule:.58,sitz:.42,fl:[2.02,1.30],
  mal(L,l,t,V){const G='#c9e21c',K='#101316';L.flaeche('oben',G,[[-2.4,-.24],[-1.62,-.18],[-1.62,.18],[-2.4,.24]]);for(const s of [-1,1]){for(let i=0;i<4;i++)L.strich('oben',G,.026-.004*i,[[-2.4,s*(.30+i*.06)],[-1.55+i*.05,s*(.22+i*.05)]]);L.flaeche('oben',K,[[-1.5,s*.30],[-1.35,s*.50],[-.78,s*.62],[-.78,s*.36]]);for(let i=0;i<5;i++)t.kiste(0x15181b,s*.82-.09,s*.82+.09,.868,.90,-1.50+i*.085,-1.44+i*.085,.4);
    // große Scheinwerfer
    L.flaeche('vorn','#0c0f12',[[s*.56,.66],[s*.80,.78],[s*.95,.72],[s*.92,.56],[s*.66,.54]]);L.flaeche('oben','#0c0f12',[[-2.24,s*.60],[-2.18,s*.88],[-1.92,s*.93],[-1.98,s*.74]]);L.flaeche('seiten','#0c0f12',[[-2.4,.70],[-1.92,.80],[-2.0,.66],[-2.4,.56]]);for(const m of [0,1]){const x=s*(.68+m*.11),y=.60+m*.025,z=V(x,y,0);l.kiste(0xf4faff,x-.033,x+.033,y,y+.05,z-.012,z+.05)}
    L.strich('vorn',G,.03,[[s*.62,.48],[s*.84,.46],[s*.92,.36],[s*.90,.18]]);l.stab(0xff2a20,[s*.12,.865,2.135],[s*.55,.86,2.125],.012);l.stab(0xff2a20,[s*.55,.86,2.125],[s*.80,.80,2.06],.012);t.platte(0xc9e21c,s*.95,.024,[[1.96,1.35],[2.0,1.36],[2.06,1.13],[1.99,1.20]])}
   // breiter Grill mit gelbgrünem Rand
   const g=[[-.64,.42],[-.50,.54],[.50,.54],[.64,.42],[.58,.22],[-.58,.22]];L.flaeche('vorn','#060809',g);L.strich('vorn',G,.02,[...g,g[0]]);for(const y of [.34,.43])L.strich('vorn','#2c3236',.018,[[-.58,y],[.58,y]]);
   L.flaeche('seiten',K,[[-1.02,.84],[-.62,.74],[-.80,.42],[-.72,.24],[-1.02,.24]]);L.strich('seiten',G,.025,[[-.98,.80],[-.62,.72],[-.80,.42]]);L.flaeche('seiten',G,[[-.60,.27],[.55,.42],[.80,.44],[.80,.24],[-.60,.24]]);L.strich('seiten','#0b6f63',.012,[[-.40,.28],[.75,.40]]);L.flaeche('seiten',G,[[1.68,.50],[2.2,.60],[2.2,.36],[1.68,.34]]);L.flaeche('seiten','#4a4f55',[[-1.0,.22],[.9,.24],[.9,0],[-1.0,0]]);
   L.strich('seiten',G,.035,[[.72,1.17],[1.16,1.06],[1.30,.96]]);L.flaeche('seiten','#f4f6f6',[[.16,.76],[.52,.76],[.52,.44],[.16,.44]]);L.text('seiten','SPEEDWAY',-.22,.60,.12,'#f2f6f4');L.text('seiten','007',.34,.60,.15,'#101214');L.kreis('seiten','#8b8f94',-.88,.20,.045);
   L.flaeche('hinten','#0a0c0e',[[-.72,.40],[.72,.40],[.62,.05],[-.62,.05]]);L.strich('hinten',G,.018,[[-.90,.30],[-.72,.41],[.72,.41],[.90,.30]])}}
};
function gt3(name){const o=GT[name],Z=o.Z,k={};for(const n of 'bwfdr')k[n]=kurve(o[n]);
 const a=o.b[0][0],e=o.b[o.b.length-1][0],[s0,s1]=o.ws,[h0,h1]=o.hs,gx=kurve([[a,.42],[a+.3,.56],[s0-.1,.70],[s1,.735],[h0,.72],[h1,.62],[e,.60]]),rx=kurve([[a,.25],[s0-.25,.42],[s0,.60],[s1,.54],[h0-.2,.53],[h1,.44],[e,.40]]);
 const zs=[a,a+.03,a+.08,a+.16,...stufen(a+.26,s0-.06,13),s0,...stufen(s0+.08,s1,6),...stufen(s1+.12,e-.18,20),e-.09,e-.03,e];
 const geo=haut(zs,z=>{const B=k.b(z),W=k.w(z),F=k.f(z),D=k.d(z),T=k.r(z),g=gx(z),x=rx(z),E=Math.max(D+.008,T-.045);
  return[[0,B],[W*.95,B],[W*.99,B+.12],[W,.5*(B+F)],[W*.985,F-.11],[W*.945,F-.03],[W*.86,F],[Math.max(g+.04,W*.78),F*.5+D*.5-.012],[g,D],[(g+x)/2+.03,(D+E)/2+.008],[x,E],[x*.55,T-.008],[0,T]]});
 const L=new Lack(230),t=new Teile(),l=new Teile(),S=0x111316;L.grund(o.grund);
 L.flaeche('seiten','#0c0d0f',[[-2.65,.15],[2.65,.15],[2.65,0],[-2.65,0]]);o.mal(L,l,t,tiefe(geo));
 // Scheiben, Türfuge, Türgriff
 L.flaeche('oben','#1a242b',[[s0+.02,-.70],[s1-.02,-.55],[s1-.02,.55],[s0+.02,.70]]);L.flaeche('oben','#161d22',[[h0,-.50],[h1,-.42],[h1,.42],[h0,.50]]);L.flaeche('oben','#0c0d0f',[[s1-.17,-.58],[s1-.02,-.55],[s1-.02,.55],[s1-.17,.58]]);
 L.text('oben','OVAL 1,5',s1-.10,0,.10,'#f2f4f6',{dreh:90});L.flaeche('seiten','#2b363e',o.seite);L.strich('seiten','#08090a',.05,[[o.saeule,.90],[o.saeule+.05,1.24]]);
 L.strich('seiten','#08090a',.012,[[o.saeule+.06,.90],[o.saeule+.10,.55],[o.saeule-.05,.24]]);L.strich('seiten','#08090a',.012,[[s0+.18,.86],[s0+.15,.28]]);L.strich('seiten','#08090a',.03,[[o.saeule-.10,.79],[o.saeule-.26,.79]]);
 if(o.rot)L.strich('seiten','#e2231a',.028,[[-.72,.90],[-.40,1.06],[-.08,1.185],[.5,1.20],[1.0,1.10],[1.45,.96]]);
 for(const z of Z)L.kreis('seiten','#07080a',z,.345,.41);
 // Startnummer
 const hellz=o.ziffer||'#f4f6f8',rand=[[o.ziffer?'#ffffff':'#0c0d0f',.03]];if(o.nr!=='68'&&o.nr!=='007')L.text('seiten',o.nr,s0+.62,.58,.30,hellz,{rand});L.text('oben',o.nr,(s1+h0)/2,o.rot?.30:0,o.rot?.34:.46,hellz,{rand,dreh:90});
 // Frontlippe, Schweller, Diffusor, Spiegel
 t.kiste(S,-.99,.99,.07,.10,a-.13,a+.32).kiste(S,-.97,.97,.07,.15,Z[0]+.42,Z[1]-.42).kiste(S,-.80,.80,.10,.30,e-.35,e+.04);for(let i=-2;i<3;i++)t.kiste(S,i*.30-.01,i*.30+.01,.08,.30,e-.2,e+.18);
 for(const s of [-1,1]){t.stab(S,[s*.76,.93,s0+.30],[s*.98,1.0,s0+.34],.014).kiste(o.spiegel||S,s*1.0-.10,s*1.0+.08,.95,1.06,s0+.28,s0+.38);t.kiste(S,s*.985-.02,s*.985+.02,.10,.42,a+.05,a+.30);
  t.stab(0xc3b9a2,[s*.70,.14,Z[0]+.6],[s*.70,.14,Z[0]+.62],.01)}
 // Heckflügel an zwei Schwanenhälsen
 const [fz,fy]=o.fl,yd=k.r(fz-.28)-.02,bg=o.buegel||S;t.kiste(S,-.94,.94,fy-.015,fy+.015,fz,fz+.34,-.10);
 for(const s of [-1,1]){t.platte(o.platte||S,s*.95,.02,[[fz-.06,fy+.05],[fz+.40,fy+.07],[fz+.42,fy-.16],[fz+.10,fy-.20],[fz-.04,fy-.08]]);t.platte(bg,s*.42,.03,[[fz-.42,yd],[fz-.24,fy+.03],[fz-.10,fy+.10],[fz+.16,fy+.09],[fz+.16,fy+.02],[fz-.04,fy+.02],[fz-.12,fy-.04],[fz-.22,yd]]);
  if(o.rot)t.stab(0xe2231a,[s*.95,fy+.055,fz-.06],[s*.95,fy+.075,fz+.40],.012)}
 t.stab(S,[.1,k.r(.3),.3],[.1,k.r(.3)+.26,.34],.005);
 const w=fertig(o.nabe?'GT3rot':'GT3',[geo],L,t,l,[-1,1].flatMap(s=>[[s*.85,Z[0],.342,.32],[s*.855,Z[1],.355,.33]]),{ws:o.ws,Z});w.sitz=[-.36,k.r(s1)-.19,o.sitz];
 return innenraum(w,.74,k.d(s0)-.02,s0+.36,-.36,k.d(s0)-.06,[[[.73,k.d(s0)+.02,s0+.05],[.56,k.r(s1)-.03,s1+.02]]])}

// ---- IndyCar: 5,12 x 1,94 x 1,02 m, Radstand 2,98 bis 3,09 m
function indycar(o={}){const Z=[-1.50,1.52],nr=o.nr||'7',[P,K]=o.farben||['#f58220','#14171a'],PZ=parseInt(P.slice(1),16),S=0x101215,dunkel=(PZ>>16)*.3+((PZ>>8)&255)*.59+(PZ&255)*.11<120,ZF=dunkel?'#f4f6f8':'#101214';
 const b=kurve([[-2.4,.20],[-1.5,.16],[-.8,.07],[2.1,.10]]),w=kurve([[-2.42,.07],[-2.2,.11],[-1.5,.19],[-.8,.30],[-.2,.37],[.4,.36],[1,.24],[2.1,.12]]),h=kurve([[-2.42,.27],[-2.1,.34],[-1.5,.47],[-.75,.64],[-.3,.68],[.3,.70],[.42,.93],[.6,.97],[.95,.86],[1.5,.66],[2.1,.50]]),
  o2=kurve([[-2.42,.04],[-1.5,.10],[-.6,.20],[.3,.24],[.42,.13],[.6,.11],[2.1,.05]]);
 const rumpf=haut([-2.42,-2.36,...stufen(-2.25,.3,24),.36,.42,.5,...stufen(.6,2.1,14)],z=>{const B=b(z),W=w(z),T=h(z),x=o2(z),m=B+(T-B)*.5,u=Math.min(T-.05,.60);return[[0,B],[W*.8,B],[W,B+(m-B)*.5],[W,m],[Math.max(x,W*.86),Math.min(u,B+(T-B)*.78)],[x*1.05,T-.04],[x*.6,T-.008],[0,T]]});
 const kx=kurve([[-.62,.80],[-.45,.90],[.3,.92],[.9,.80],[1.7,.42]]),kh=kurve([[-.62,.42],[-.45,.50],[.3,.52],[.9,.43],[1.7,.27]]);
 const kasten=s=>haut([-.62,-.58,...stufen(-.5,1.7,16)],z=>{const X=kx(z),T=kh(z);const q=[[.2,.09],[X*.86,.09],[X*.95,.2],[X,T*.72],[X*.96,T*.93],[X*.85,T],[.25,T+.05],[.2,.3]];return s>0?q:q.map(([x,y])=>[-x,y]).reverse()},false);
 const L=new Lack(o.fein===false?200:340);L.grund(P);
 L.flaeche('seiten',K,[[-.2,.0],[-.1,.30],[.35,.20],[.8,.40],[1.0,.80],[1.25,1.35],[2.65,1.35],[2.65,0]]);L.flaeche('seiten',P,[[.55,1.35],[.62,.62],[1.05,.55],[2.1,.50],[2.1,1.35]]);L.flaeche('seiten',K,[[-.7,.30],[.4,.14],[1.7,.14],[1.7,0],[-.7,0]]);
 L.flaeche('seiten',K,[[-2.2,.24],[-1.0,.34],[-.75,.0],[-2.2,0]]);
 L.flaeche('oben',K,[[1.0,-1.05],[1.35,-.3],[1.35,.3],[1.0,1.05],[2.65,1.05],[2.65,-1.05]]);L.flaeche('oben',P,[[.5,-.2],[2.1,-.12],[2.1,.12],[.5,.2]]);
 L.flaeche('oben','#0c0e10',[[-.62,-.10],[-.5,-.2],[.32,-.22],[.32,.22],[-.5,.2],[-.62,.10]]);
 L.text('oben',nr,-1.35,0,nr.length>1?.17:.30,ZF,{dreh:90});L.text('seiten','SPEEDWAY',.10,.42,.13,ZF,{schraeg:.15});L.text('seiten',nr,.80,.76,.17,ZF,{schraeg:.15});
 for(const s of [-1,1]){L.flaeche('oben','#101214',[[-.1,s*.62],[.35,s*.60],[.35,s*.80],[-.1,s*.82]]);L.flaeche('vorn','#0a0b0d',[[s*.36,.40],[s*.80,.40],[s*.80,.14],[s*.36,.14]])}
 const t=new Teile();
 t.kiste(S,-.88,.88,.04,.075,-.75,1.75).kiste(S,-.32,.32,.10,.42,1.9,2.22).kiste(0x0a0b0d,-.09,.09,.80,.90,.40,.42);
 // Frontflügel: Hauptblatt, zwei Klappen je Seite, Endplatten
 t.kiste(S,-.93,.93,.09,.115,-2.52,-2.20);
 for(const s of [-1,1]){const m=s*.60;t.kiste(PZ,m-.34,m+.34,.15,.17,-2.36,-2.10,.28).kiste(S,m-.34,m+.34,.21,.225,-2.20,-1.98,.42).kiste(PZ,s*.945-.012,s*.945+.012,.07,.27,-2.55,-1.98).stab(S,[s*.10,.13,-2.35],[s*.08,.28,-2.2],.03);
  // Querlenker
  for(const [z,y,x] of [[-1.72,.40,.16],[-1.28,.42,.2],[-1.70,.2,.14],[-1.25,.18,.2]])t.stab(S,[s*x,y,z],[s*.72,y>.3?.43:.22,Z[0]],.016);
  for(const [z,y,x] of [[1.25,.36,.2],[1.85,.40,.12],[1.25,.16,.25],[1.85,.18,.15]])t.stab(S,[s*x,y,z],[s*.68,y>.3?.45:.22,Z[1]],.018);
  // Heckflügel mit Endplatten
  t.platte(S,s*.50,.02,[[1.98,.62],[2.02,.98],[2.5,1.0],[2.52,.60],[2.3,.52]]).kiste(S,s*.45-.012,s*.45+.012,.72,.80,-.42,-.30).kiste(S,s*.41-.05,s*.41+.05,.74,.82,-.44,-.42);}
 t.kiste(S,-.50,.50,.80,.825,2.05,2.32,-.12).kiste(PZ,-.50,.50,.90,.92,2.28,2.48,-.45).kiste(S,-.02,.02,.42,.8,2.08,2.24);
 // Kopfschutz: Rahmen, Scheibe, Helm
 const bg=new THREE.TorusGeometry(.30,.022,6,18,Math.PI);bg.scale(1,.75,1);bg.translate(0,.735,-.06);t.geo(bg,S);t.stab(S,[0,.63,-.60],[0,.955,-.06],.012);for(const s of [-1,1])t.stab(S,[s*.30,.73,-.06],[0,.63,-.62],.018).stab(S,[s*.30,.73,-.06],[s*.24,.74,.42],.022);
 const helm=new THREE.SphereGeometry(.135,12,10);helm.translate(0,.80,.25);t.geo(helm,nr==='7'?0xf2f2ee:PZ);t.kiste(0x101215,-.10,.10,.785,.835,.105,.14).kiste(S,-.03,.03,.97,1.03,.5,.62);
 const sch=kurve([[-.62,.05],[-.35,.20],[-.06,.29]]),hh=kurve([[-.62,.645],[-.35,.80],[-.06,.95]]);
 const sg=haut(stufen(-.62,-.06,6),z=>[[0,.62],[sch(z),.66],[sch(z)*.95,(hh(z)+.68)/2],[sch(z)*.6,hh(z)-.02],[0,hh(z)]]);
 const wg=fertig(nr==='7'?'IndyCar':'IndyGrau',[rumpf,kasten(1),kasten(-1)],L,t,null,[-1,1].flatMap(s=>[[s*.825,Z[0],.33,.27],[s*.79,Z[1],.35,.37]]),{farbe:PZ});
 wg.scheibe=new THREE.Mesh(sg,glas());wg.add(wg.scheibe);return wg}
return {umgebung,nascar,hypercar,indycar,gt3,GT3:Object.keys(GT),proto,PROTO:Object.keys(PROTO),linear}})();
