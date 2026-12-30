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
// gr = [z, z]: nur davor gilt die Front-, nur dahinter die Heckansicht; Unterseiten, Radhäuser und Stufen dazwischen werden schwarz
function bemalen(geo,L,gr){const g=geo.index?geo.toNonIndexed():geo,p=g.attributes.position,uv=[],A=new THREE.Vector3(),B=A.clone(),C=A.clone();
 for(let i=0;i<p.count;i+=3){A.fromBufferAttribute(p,i);B.fromBufferAttribute(p,i+1);C.fromBufferAttribute(p,i+2);
  const n=B.clone().sub(A).cross(C.clone().sub(A)).normalize(),x=Math.abs(n.x),y=Math.abs(n.y),z=Math.abs(n.z);
  let a=z>x&&z>y*.9?(n.z<0?'vorn':'hinten'):x>y*.85?(n.x<0?'links':'rechts'):'oben';
  if(gr&&gr[2]&&n.y>.12&&(A.z+B.z+C.z)/3<gr[2]&&(A.z+B.z+C.z)/3>gr[3]&&Math.max(A.y,B.y,C.y)>gr[4])a='oben';
  if(gr&&(a==='oben'&&n.y<0||a==='vorn'&&(A.z+B.z+C.z)/3>gr[0]||a==='hinten'&&(A.z+B.z+C.z)/3<gr[1]||a==='seiten'&&Math.max(Math.abs(A.x),Math.abs(B.x),Math.abs(C.x))<.605&&(A.y+B.y+C.y)/3<.74&&A.y<.75))a='schwarz';
  for(const q of [A,B,C]){const [u,v]=a==='schwarz'?L.px('links',0,.02):a==='oben'?L.px(a,q.z,q.x):a==='links'||a==='rechts'?L.px(a,q.z,q.y):L.px(a,q.x,q.y);uv.push(u/L.c.width,1-v/L.c.height)}}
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
 const [flanke,nabe,ring,speichen,farbe]={NASCAR:['#17181a','#c9a13a','#8c9096',10,'#4a4e54'],Hypercar:['#b58a5e','#c43a2c','#24272b',7,'#383c42'],IndyCar:['#17181a','#c9ced3','#e87b18',10,'#3a3d42'],IndyGrau:['#17181a','#c9ced3','#8c9096',10,'#3a3d42'],'963':['#1c1e21','#c43a2c','#30343a',12,'#3c4046'],}[art];const breit=art==='Hypercar'||art==='963',R=breit?196:180;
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
 else{const [s0,s1]=o.ws,e=hinten(0,.6),a=vorn(0,.45);for(const s of [-1,1]){knopf(s*.45,s0-.14);knopf(s*.42,a+.42);knopf(s*.44,e-.22);scheibe(s,.72,o.Z[1]+.50,.05,0x2a2d31);t.stab(S,[s*.95,.13,o.Z[1]-.45],[s*.95,.13,o.Z[0]+.45],.022)}
   haken(.46,.30,vorn(.46,.30),-1);haken(-.52,.36,hinten(-.52,.36),1);const w=k=>s0+.06+(s1-s0-.16)*k;auf(S,.006,[[.05,w(0)],[.03,w(.3)],[.01,w(.6)],[-.01,w(.85)]],.02);auf(S,.004,[[-.06,w(.2)],[-.05,w(.5)],[-.04,w(.85)]],.012);
   const an={BMW:[[0,.30,.30]],Toyota:[[0,.35,.08]],AMG:[[-.15,.3,.16]],Porsche:[[-.12,.32,.26]],Ford:[[0,.4,.12]],Audi:[[.1,.35,.12]],Aston:[[-.1,.2,.16],[.12,.34,.30]]}[o.rad]||[];for(const [x,z,h] of an)t.stab(S,[x,oben(x,s1+z)-.01,s1+z],[x,oben(x,s1+z)+h,s1+z+.05],.005);t.kiste(S,-.10,.10,oben(0,s1+.16)-.01,oben(0,s1+.16)+.04,s1+.10,s1+.24);l.kiste(0xff2018,-.05,.05,.46,.53,hinten(0,.5),hinten(0,.5)+.02)}}
function fertig(art,koerper,lack,teile,licht,raeder,o={}){const extra=new Teile();zubehoer(art,koerper,lack,teile,extra,o);
 const w=new THREE.Group(),m=new THREE.MeshStandardMaterial({map:lack.textur(),roughness:o.matt||.36,envMap:ENV,envMapIntensity:.55});
 for(const g of koerper)w.add(new THREE.Mesh(bemalen(g,lack,o.grenze),m));w.add(teile.netz(kleinteil()));if(licht)w.add(licht.netz(leuchte()));w.add(extra.netz(leuchte()));
 const ra=o.rad||art,rm=stoff['r'+ra]||(stoff['r'+ra]=new THREE.MeshStandardMaterial({map:o.rad?radGT(o.rad):radtextur(art),roughness:.8}));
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

// ---- GT3-Wagen: gemeinsamer Bauplan, Form und Bemalung je Wagen in GT.
// Der Rumpf hat echte Radhäuser, ausgestellte Kotflügel und eine gewölbte Front; die Kanzel sitzt als eigenes Teil darauf.
// Knicke bleiben scharf: Jede Ecke mittelt nur Flächen, die weniger als grad voneinander abweichen
function kanten(geo,grad=34){const g=geo.toNonIndexed(),p=g.attributes.position,n=p.count,F=[],E=new Map(),key=[],A=new THREE.Vector3(),B=A.clone(),C=A.clone(),c=Math.cos(grad*Math.PI/180),out=new Float32Array(n*3);
 for(let i=0;i<n;i+=3){A.fromBufferAttribute(p,i);B.fromBufferAttribute(p,i+1);C.fromBufferAttribute(p,i+2);const f=B.clone().sub(A).cross(C.clone().sub(A)),l=f.length();F.push([f,l>1e-10?f.clone().divideScalar(l):null]);
  for(let j=0;j<3;j++){const k=Math.round(p.getX(i+j)*2000)+','+Math.round(p.getY(i+j)*2000)+','+Math.round(p.getZ(i+j)*2000);key.push(k);let e=E.get(k);if(!e)E.set(k,e=[]);e.push(i/3)}}
 for(let i=0;i<n;i++){const f=F[Math.floor(i/3)][1];A.set(0,0,0);if(f)for(const q of E.get(key[i])){const h=F[q];if(h[1]&&h[1].dot(f)>c)A.add(h[0])}if(A.lengthSq()<1e-14)A.set(0,1,0);A.normalize();out[3*i]=A.x;out[3*i+1]=A.y;out[3*i+2]=A.z}
 g.setAttribute('normal',new THREE.BufferAttribute(out,3));return g}
const RH=.392,RM=.345;                     // Radhaus: Halbmesser und Höhe der Mitte
function gtform(o){const [Z0,Z1]=o.Z,a=o.a,e=o.e,[s0,s1]=o.ws,he=o.he,f=kurve(o.f),d=kurve(o.d),r=kurve(o.r),[wv,wf,wt,wr,wh]=o.w,[sv,rv]=o.vorn,[sh,rh]=o.hinten;
 const zc=Z0+o.cut[0],lc=o.cut[1],zi=Z1-o.ein[0],li=o.ein[1],m=(p,q,t)=>{t=Math.max(0,Math.min(1,t));return p+(q-p)*t*t*(3-2*t)},ln=(p,q,t)=>p+(q-p)*Math.max(0,Math.min(1,t));
 const W=z=>z<Z0-.15?m(wv,wf,(z-a)/(Z0-.15-a)):z<zc?wf:z<zc+lc?ln(wf,wt,(z-zc)/lc):z<zi?wt:z<zi+li?ln(wt,wr,(z-zi)/li):z<Z1+.3?wr:m(wr,wh,(z-Z1-.3)/(e-Z1-.3));
 const lv=Z0-RH-.02-a,lh=e-Z1-RH-.02;
 // Wölbung von Bug und Heck: Ecken weichen zurück, die Fläche neigt sich
 const bug=(x,y)=>sv*Math.pow(Math.min(1.02,Math.abs(x)),2.8)+rv*(y-.32),heck=(x,y)=>-sh*Math.pow(Math.min(1.02,Math.abs(x)),2.8)-rh*(y-.45);
 const biege=(x,y,z)=>z+(z<a+lv?bug(x,y)*(1-(z-a)/lv):0)+(z>e-lh?heck(x,y)*(1-(e-z)/lh):0);
 const boden=kurve([[a,.13],[a+.25,.10],[Z1+.3,.10],[e,o.bh||.30]]);
 const ring=z=>{const v=Math.max(0,1-(z-a)/.12),h=Math.max(0,1-(e-z)/.08),ab=.055*v*v+.03*h*h,w=W(z)-.05*v*v-.03*h*h,B=boden(z);let Y=B;for(const q of o.Z){const dz=Math.abs(z-q);if(dz<RH)Y=Math.max(Y,RM+Math.sqrt(RH*RH-dz*dz))}
  const F=Math.max(f(z)-ab,Y+.07),D=d(z)-ab,k=o.kante||.80;
  return[[0,B],[.21,B],[.41,B],[.60,B],[.60,Y],[.60+(w-.63)*.5,Y],[w-.03,Y],[w-.004,Y+.012],[w,Y+(F-Y)*.40],[w-.012,Y+(F-Y)*.70],[w-.045,F-(F-Y)*.10],[w-.11,F-.006],[w*k,F],[w*k-.09,F*.62+D*.38],[w*k-.20,D+.012],[.34,D+.006],[.17,D+.006+(o.wulst||.02)*.55],[0,D+(o.wulst||.02)]]};
 const S=new Set(),add=z=>{if(z>=a&&z<=e)S.add(Math.round(z*1000)/1000)};for(const q of [0,.03,.07,.12,.19,.27])add(a+q);for(const q of [0,.03,.08])add(e-q);
 for(const q of o.Z){add(q-RH-.003);add(q+RH+.003);for(let i=0;i<=14;i++)add(q-RH*.9999*Math.cos(i/14*Math.PI))}for(const q of [zc,zc+lc,zi,zi+li])add(q);
 let zs=[...S].sort((p,q)=>p-q);zs=zs.flatMap((z,i)=>{const n=i<zs.length-1?Math.ceil((zs[i+1]-z)/.12):1;return Array.from({length:n},(_,j)=>z+(j?(zs[i+1]-z)*j/n:0))});
 const pos=[],idx=[],voll=z=>{const h=ring(z);return h.concat(h.slice(1,-1).reverse().map(([x,y])=>[-x,y]))},R=zs.map(voll),K=R[0].length;
 R.forEach((q,i)=>q.forEach(([x,y])=>pos.push(x,y,biege(x,y,zs[i]))));for(let i=0;i<zs.length-1;i++)for(let j=0;j<K;j++){const p=i*K+j,q=i*K+(j+1)%K;j<K/2?idx.push(p,q,p+K,q,q+K,p+K):idx.push(p,q,q+K,p,q+K,p+K)}
 // Bug und Heck als gewölbte Flächen aus Ringen
 for(const [i,um] of [[0,1],[zs.length-1,0]]){let vor=i*K;const q=R[i],yc=(q[0][1]+q[K>>1][1])/2;for(const s of [.90,.74,.54,.30,0]){const n=pos.length/3;for(const [x,y] of q){const X=x*s,Y=yc+(y-yc)*s;pos.push(X,Y,zs[i]+(um?bug:heck)(X,Y))}for(let j=0;j<K;j++){const A=vor+j,B=vor+(j+1)%K,C=n+j,D=n+(j+1)%K;const v=j<K/2;um?(v?idx.push(A,C,B,B,C,D):idx.push(A,C,D,A,D,B)):(v?idx.push(A,B,C,B,D,C):idx.push(A,B,D,A,D,C))}vor=n}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);
 // Kanzel
 const gx=kurve(o.gx),rx=kurve(o.rx),kz=[s0,s0+.05,...stufen(s0+.12,s1,5),...stufen(s1+.10,he-.12,9),he-.04,he],kp=[],ki=[],quer=z=>{const T=Math.max(r(z),d(z)+.004),D=d(z)-.05,G=gx(z),X=Math.min(rx(z),G-.02),h=T-D,q=[[G+.02,D],[G,D+.05+(h-.05)*.12],[G+(X-G)*.45,D+.05+(h-.05)*.50],[X+.02,T-Math.min(.075,h*.35)],[X-.05,T-Math.min(.022,h*.12)],[X*.55,T-.004],[0,T]];return q.concat(q.slice(0,-1).reverse().map(([x,y])=>[-x,y]))},KK=13;
 kz.forEach(z=>quer(z).forEach(([x,y])=>{const v=Math.max(0,1-(z-s0)/(s1-s0+.1)),h=Math.max(0,1-(he-z)/.7);kp.push(x,y,z+.20*v*x*x/.5-.12*h*x*x/.5)}));for(let i=0;i<kz.length-1;i++)for(let j=0;j<KK-1;j++){const p=i*KK+j,q=p+1;ki.push(p,q,p+KK,q,q+KK,p+KK)}
 const k=new THREE.BufferGeometry();k.setAttribute('position',new THREE.Float32BufferAttribute(kp,3));k.setIndex(ki);
 const rumpf=kanten(g),P=rumpf.attributes.position,Q=rumpf.attributes.normal,nk=new THREE.Vector3();
 // Bug- und Heckfläche bekommen ihre Normalen aus der Wölbung selbst, sonst blitzen einzelne Dreiecke auf
 for(let i=0;i<P.count;i+=3)for(const [h,z0,s] of [[bug,a,-1],[heck,e,1]])if([0,1,2].every(j=>Math.abs(P.getZ(i+j)-z0-h(P.getX(i+j),P.getY(i+j)))<1e-4))for(let j=0;j<3;j++){const x=P.getX(i+j),y=P.getY(i+j);nk.set(-(h(x+.01,y)-h(x-.01,y))/.02,-(h(x,y+.01)-h(x,y-.01))/.02,1).multiplyScalar(s).normalize();Q.setXYZ(i+j,nk.x,nk.y,nk.z)}
 return{rumpf,kanzel:kanten(k,40),W,f,d,r,vz:(x,y)=>a+bug(x,y),hz:(x,y)=>e+heck(x,y),zc,zi}}
// Rad je Wagen: Speichenzahl, Doppelspeichen, Farben von Felge, Nabe, Scheibe, Sattel und Reifenschrift
const RAD={BMW:[10,0,'#33363b','#8c9096','#6d7075','#8f949a','#f0f0f0'],Toyota:[10,1,'#303338','#c4a57a','#77797d','#8f949a','#e9d04a'],AMG:[10,1,'#3a3d42','#d4b04a','#66696d','#c9a13a','#17181a'],Porsche:[10,1,'#4c4f55','#e2231a','#cfc9b8','#e2231a','#e8edf2'],Ford:[10,1,'#8b9097','#3a3d42','#5d6065','#c9a13a','#f2cf1c'],Audi:[10,1,'#34373c','#8c9096','#66696d','#c43a2c','#ea3348'],Aston:[7,1,'#303338','#8c9096','#66696d','#c43a2c','#e2e81c']};
function radGT(n){const id='gt'+n;if(radbild[id])return radbild[id];const [sp,dop,felge,nabe,scheibe,sattel,schrift]=RAD[n],c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d'),K=(f,r)=>{g.fillStyle=f;g.beginPath();g.arc(256,256,r,0,7);g.fill()},B=(f,r,b,a=0,e=7)=>{g.strokeStyle=f;g.lineWidth=b;g.beginPath();g.arc(256,256,r,a,e);g.stroke()},R=182,P=(q,w)=>[256+q*Math.cos(w),256+q*Math.sin(w)];
 g.fillStyle='#1b1c1f';g.fillRect(0,0,512,512);K('#1d1e21',254);B('#2c2d31',238,3);B('#2c2d31',R+12,3);if(n==='Audi')B(schrift,226,9);
 K('#0b0c0d',R);K(scheibe,R*.80);for(let i=0;i<60;i++){const w=i/60*6.2832;K;g.fillStyle='rgba(10,10,12,.55)';g.beginPath();g.arc(...P(R*(.56+.17*(i%3)/2),w),3.4,0,7);g.fill()}K('#1a1b1e',R*.45);B(sattel,R*.66,R*.26,-.5,.5);
 // Speichen mit heller Kante, damit die Felge auch in dunkler Farbe lesbar bleibt
 const st=(w0,w1,b0,b1)=>{g.fillStyle=felge;g.strokeStyle='rgba(255,255,255,.38)';g.lineWidth=2.4;g.beginPath();g.moveTo(...P(R*.20,w0-b0));g.lineTo(...P(R-8,w1-b1));g.lineTo(...P(R-8,w1+b1));g.lineTo(...P(R*.20,w0+b0));g.closePath();g.fill();g.beginPath();g.moveTo(...P(R*.20,w0-b0));g.lineTo(...P(R-8,w1-b1));g.stroke()};
 const paare=dop?Math.round(sp/(sp>8?2:1)):sp;for(let i=0;i<paare;i++){const w=i/paare*6.2832;if(dop){const v=sp>8?.20:.13;st(w-.05,w-v,.24,.045);st(w+.05,w+v,.24,.045)}else st(w,w,.26,.055)}
 B(felge,R-7,14);B('rgba(255,255,255,.55)',R-1,2.5);B('rgba(0,0,0,.5)',R-15,2);K(felge,R*.25);K(nabe,R*.17);K('#0c0d0e',R*.08);
 for(const a of [.3,3.44]){g.fillStyle=schrift;for(let i=0;i<7;i++){const w=a+i*.13,q=218;g.save();g.translate(...P(q,w));g.rotate(w+Math.PI/2);g.fillRect(-9,-11,i%3===1?7:15,22);g.fillStyle='#1d1e21';g.fillRect(-4,-4,i%2?8:3,8);g.fillStyle=schrift;g.restore()}}
 const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=4;return radbild[id]=t}
const spiegeln=p=>p.map(([x,y])=>[-x,y]);
const GT={
 // 5,02 x 2,04 m, Radstand 2,917 m
 'BMW M4 GT3':{nr:'33',rad:'BMW',grund:'#25272b',matt:.46,Z:[-1.60,1.317],a:-2.42,e:2.24,vorn:[.24,.22],hinten:[.16,.10],w:[.95,1.02,.915,1.02,.90],cut:[.50,.05],ein:[.70,.16],kante:.80,wulst:.03,
  f:[[-2.42,.63],[-2.2,.755],[-1.6,.86],[-.8,.885],[0,.88],[.7,.92],[1.3,.985],[1.9,.96],[2.24,.90]],d:[[-2.42,.60],[-2.2,.74],[-1.6,.86],[-.95,.955],[0,.93],[1,.95],[1.8,1.0],[2.24,.975]],r:[[-1.02,.95],[-.9,1.01],[-.25,1.285],[.1,1.33],[.55,1.32],[1.1,1.20],[1.6,1.045],[1.86,.99]],ws:[-1.02,-.25],he:1.86,
  gx:[[-1.02,.70],[-.3,.775],[.6,.77],[1.86,.60]],rx:[[-1.02,.55],[-.25,.58],[.6,.56],[1.86,.42]],seite:[[-.60,.965],[-.14,1.21],[.30,1.265],[.80,1.225],[1.12,1.09],[1.20,1.0],[.6,.965]],saeule:.52,sitz:.18,fl:[2.02,1.36],schwanz:.045,
  mal(M){const {L,l,t}=M,K='#0b0c0e';
   // große hohe Doppelniere mit Stegen, Scheinwerfer mit zwei hellen Winkeln
   M.p('vorn',K,[[.035,.565],[.31,.60],[.385,.52],[.37,.22],[.29,.09],[.045,.09]]);M.s('vorn','#6a6f77',.022,[[.035,.565],[.31,.60],[.385,.52],[.37,.22],[.29,.09],[.045,.09],[.035,.565]]);for(let i=0;i<6;i++)M.s('vorn','#24272c',.010,[[.05,.15+i*.07],[.37,.15+i*.07]]);M.s('vorn','#3a3e44',.03,[[.05,.31],[.375,.31]]);L.strich('vorn','#b3262a',.022,[[-.30,.31],[-.12,.31]]);
   M.p('vorn','#08090a',[[.44,.60],[.90,.665],[.93,.545],[.80,.47],[.50,.49]]);for(const [x,y] of [[.52,.50],[.72,.515]]){M.led([[x,y+.075],[x,y],[x+.145,y+.008],[x+.150,y+.085]],.011);M.punkt(x+.075,y+.045,.030,0xbfd4e8)}
   M.p('vorn',K,[[.46,.33],[.68,.36],[.78,.16],[.42,.10]]);M.s('vorn','#33373d',.012,[[.46,.33],[.68,.36],[.78,.16],[.42,.10],[.46,.33]]);L.kreis('vorn','#e8ecef',0,.615,.028);L.kreis('vorn','#2f7fd0',0,.615,.018);
   // Haube mit Auslass und Powerdome
   M.p('oben',K,[[-1.72,.16],[-1.42,.20],[-1.42,.46],[-1.70,.40]]);for(const s of [-1,1]){L.strich('oben','#3d4148',.012,[[-2.3,s*.30],[-1.05,s*.52]]);for(let i=0;i<9;i++)M.kiemen(s,[-1.86+i*.085],.76,.09,.03)}L.text('oben','SPEEDWAY',-1.22,0,.15,'#dfe3e8',{dreh:90});
   // Flanke: Schulter hinter dem Vorderrad, Öffnung vor dem Hinterrad
   L.flaeche('seiten','#0a0b0d',[[-1.09,.80],[-1.00,.80],[-.93,.62],[-.98,.20],[-1.09,.20]]);L.flaeche('seiten',K,[[.46,.80],[.66,.82],[.60,.44],[.50,.40]]);L.strich('seiten','#4a4e55',.012,[[-.98,.82],[-.90,.60],[-.95,.24]]);L.strich('seiten','#4a4e55',.012,[[.42,.82],[.46,.36]]);L.text('seiten','SPEEDWAY',-.36,.79,.070,'#f2f4f6');
   for(const [z,y] of [[-1.98,.62],[.86,.32],[1.86,.70]])L.flaeche('seiten','#e8e12a',[[z,y],[z+.03,y+.08],[z+.055,y-.02]]);
   // Heck: L-förmige Leuchten
   M.p('hinten','#16080a',[[.42,.80],[.94,.90],[.95,.74],[.62,.73]]);M.rot([[.46,.795],[.66,.79],[.90,.80],[.915,.885]],.016);M.rot([[.60,.765],[.86,.765]],.010);L.kreis('hinten','#e8ecef',0,.86,.036);L.kreis('hinten','#2f7fd0',0,.86,.024);L.text('hinten','SPEEDWAY',0,.545,.085,'#f2f4f6');M.p('hinten','#e8e12a',[[.70,.66],[.80,.68],[.80,.64]]);M.p('hinten','#050607',[[0,.44],[.62,.44],[.74,.30],[.70,.05],[0,.05]]);M.s('hinten','#4a4e55',.012,[[0,.45],[.62,.45],[.76,.30]]);
   L.strich('hinten','#0c0d0f',.012,[[-.45,.92],[-.40,.70],[.40,.70],[.45,.92]])},hals:'schwan',spiegel:0x17181b},
 // 4,785 x 2,05 m; Radstand geschätzt
 'Toyota GR GT3':{nr:'85',rad:'Toyota',grund:'#33363c',matt:.40,Z:[-1.50,1.23],a:-2.36,e:2.14,vorn:[.30,.30],hinten:[.20,.08],w:[.94,1.02,.90,1.02,.90],cut:[.50,.04],ein:[.62,.30],kante:.78,wulst:.045,
  f:[[-2.36,.57],[-2.15,.69],[-1.5,.835],[-.9,.835],[.2,.815],[.7,.86],[1.23,.935],[1.8,.90],[2.14,.86]],d:[[-2.36,.55],[-2.15,.65],[-1.5,.775],[-.7,.885],[.3,.86],[1.1,.90],[1.8,.94],[2.14,.95]],r:[[-.74,.885],[-.6,.94],[.02,1.165],[.3,1.195],[.7,1.175],[1.3,1.02],[1.72,.945]],ws:[-.74,.02],he:1.72,
  gx:[[-.74,.68],[0,.74],[.7,.73],[1.72,.52]],rx:[[-.74,.52],[.02,.54],[.7,.52],[1.72,.34]],seite:[[-.34,.895],[.10,1.09],[.40,1.135],[.82,1.105],[.92,.92],[.5,.885]],saeule:.62,sitz:.45,fl:[1.96,1.30],schwanz:.07,
  mal(M){const {L,l,t}=M,K='#0a0b0d';
   // breiter Trapezgrill mit Netz, zwei Vierpunktleuchten je Seite, flache Scheinwerfer
   M.p('vorn',K,[[0,.505],[.50,.505],[.60,.40],[.74,.17],[0,.15]]);for(let i=0;i<9;i++)M.s('vorn','#2b2e33',.007,[[0,.19+i*.036],[.70-i*.022,.19+i*.036]]);for(let i=0;i<9;i++)M.s('vorn','#2b2e33',.007,[[.05+i*.07,.17],[.05+i*.06,.49]]);M.s('vorn','#7a7f88',.014,[[0,.43],[.58,.43]]);M.s('vorn','#7a7f88',.012,[[0,.515],[.51,.515],[.62,.40],[.76,.17]]);
   M.p('vorn',K,[[.40,.575],[.62,.66],[.93,.71],[.95,.62],[.66,.565]]);M.led([[.50,.595],[.72,.625],[.92,.685]],.010);M.punkt(.66,.605,.026,0xe8f4ff);M.punkt(.76,.622,.026,0xe8f4ff);
   M.p('vorn','#24272c',[[.70,.47],[.95,.49],[.95,.33],[.76,.31]]);M.s('vorn','#7a7f88',.008,[[.70,.47],[.95,.49],[.95,.33],[.76,.31],[.70,.47]]);for(const x of [.785,.885])for(const a of [-1,1])for(const b of [-1,1])M.punkt(x+a*.019,.405+b*.019,.016,0xe4eef6);
   // tiefer Haubenauslass und Kiemen
   L.flaeche('oben',K,[[-1.62,-.32],[-1.40,-.40],[-1.40,.40],[-1.62,.32]]);L.flaeche('oben','#3b3f46',[[-1.38,-.40],[-.92,-.30],[-.92,.30],[-1.38,.40]]);M.p('oben',K,[[-1.12,.44],[-.98,.47],[-.98,.60],[-1.08,.56]]);for(const s of [-1,1]){M.kiemen(s,[-1.66,-1.53,-1.40,-1.27],.80,.17,.055);L.strich('oben','#2b2e33',.012,[[-2.2,s*.44],[-1.7,s*.56],[-.85,s*.66]])}L.kreis('vorn','#d8202a',0,.545,.020);
   // große Öffnung hinter dem Vorderrad, Schweller mit Auspuff
   L.flaeche('seiten',K,[[-1.02,.80],[-.80,.79],[-.80,.32],[-1.02,.22]]);L.strich('seiten','#8b9099',.012,[[-.78,.80],[-.78,.30]]);L.flaeche('seiten','#4b4f57',[[-.76,.34],[.74,.34],[.82,.12],[-.76,.12]]);L.strich('seiten','#8b9099',.012,[[-.76,.34],[.0,.34],[.18,.27],[.66,.30],[.78,.36]]);for(let i=0;i<8;i++)L.strich('seiten',K,.014,[[-.66+i*.035,.29],[-.66+i*.035,.17]]);for(const s of [-1,1])M.rohr(s,.235,-.24,.05,0xc79a6e);L.flaeche('seiten',K,[[.02,.28],[.34,.27],[.30,.18],[.06,.18]]);
   L.flaeche('seiten','#0c0d0f',[[.98,.955],[1.36,.90],[1.42,.925],[1.05,1.03]]);L.kreis('seiten','#0c0d0f',1.02,.985,.05);L.strich('seiten','#eef2f6',.016,[[1.70,.80],[1.80,.62],[1.66,.24]]);
   // Heck: schmale Leuchten, Schlitze, rote Leuchte in der Mitte
   M.p('hinten','#17181b',[[.30,.80],[.94,.83],[.90,.74],[.34,.755]]);M.rot([[.46,.79],[.90,.805]],.013);M.s('hinten','#e8ecf0',.012,[[.50,.765],[.88,.775]]);M.p('hinten',K,[[.62,.68],[.88,.66],[.80,.40],[.66,.40]]);for(const y of [.47,.54,.61])M.s('hinten','#5a5f68',.022,[[.64,y],[.88,y]]);L.flaeche('hinten',K,[[-.52,.60],[.52,.60],[.56,.42],[-.56,.42]]);L.flaeche('hinten','#17181b',[[-.62,.38],[.62,.38],[.60,.05],[-.60,.05]]);l.kiste(0xff2a20,-.028,.028,.44,.58,M.H(0,.5),M.H(0,.5)+.02)},hals:'schwan',spiegel:0x4a4e56},
 // 4,746 x 2,049 x 1,238 m; Radstand geschätzt
 'Mercedes-AMG GT3':{nr:'77',rad:'AMG',grund:'#e4690c',ziffer:'#101214',Z:[-1.50,1.13],a:-2.34,e:2.10,vorn:[.32,.26],hinten:[.30,.20],w:[.93,1.02,.925,1.02,.84],cut:[.47,.04],ein:[.55,.40],kante:.77,wulst:.03,platte:0xf07a10,spiegel:0xf07a10,
  f:[[-2.34,.60],[-2.12,.735],[-1.5,.865],[-.8,.85],[.2,.82],[.6,.87],[1.13,.965],[1.6,.91],[2.1,.76]],d:[[-2.34,.585],[-2.1,.70],[-1.5,.80],[-.6,.905],[.3,.87],[1.0,.93],[1.6,.90],[2.1,.80]],r:[[-.66,.905],[-.52,.97],[.06,1.205],[.35,1.24],[.75,1.205],[1.3,1.055],[1.75,.90]],ws:[-.66,.06],he:1.75,
  gx:[[-.66,.70],[.05,.75],[.7,.74],[1.75,.50]],rx:[[-.66,.53],[.06,.56],[.7,.53],[1.75,.34]],seite:[[-.24,.905],[.16,1.125],[.46,1.18],[.88,1.12],[1.22,.985],[1.16,.93],[.5,.895]],saeule:.70,sitz:.45,fl:[1.94,1.27],schwanz:.02,
  mal(M){const {L,l,t}=M,K='#15171b',P='#e4690c';
   // Panamericana-Grill: unten breit, senkrechte Chromstäbe, Stern
   const g=[[0,.53],[.36,.525],[.52,.47],[.66,.30],[.69,.18],[.60,.125],[0,.12]];M.p('vorn','#07080a',g);M.s('vorn','#c25c0c',.012,g);for(let i=0;i<8;i++){const x=.045+i*.083,o=.505-.55*Math.pow(x,3.2),u=.255;if(i)M.stab(0xc3c9d0,[x,o],[x*1.04,u],.0095)}M.stab(0xc3c9d0,[.0,.505],[.0,.255],.0095);M.s('vorn','#2a2d32',.012,[[0,.235],[.67,.235]]);M.s('vorn','#23262b',.03,[[.26,.22],[.26,.13]]);
   {const q=new THREE.TorusGeometry(.098,.011,6,22);q.translate(0,.385,M.V(0,.385)-.022);t.geo(q,0xe2e6ea);for(const w of [1.5708,3.665,5.760])t.stab(0xe2e6ea,[0,.385,M.V(0,.385)-.024],[Math.cos(w)*.095,.385+Math.sin(w)*.095,M.V(0,.385)-.024],.011)}
   // tropfenförmige Scheinwerfer mit Lichtwinkel
   M.p('vorn','#0b0d10',[[.60,.50],[.62,.60],[.76,.70],[.89,.735],[.90,.62],[.80,.51],[.70,.47]]);M.led([[.865,.715],[.76,.675],[.635,.585],[.665,.535],[.72,.53]],.012);for(let i=0;i<3;i++)M.punkt(.735+i*.045,.555+i*.018,.018,0xdfeaf4);
   L.kreis('vorn','#c9ced3',0,.575,.022);M.p('vorn',K,[[.76,.24],[1.05,.30],[1.05,.10],[.70,.12]]);
   // Haube: schwarze Flächen mit zwei Streifen je Seite
   M.p('oben',K,[[-1.92,.40],[-1.76,.66],[-.72,.70],[-.62,.60],[-.68,.40]]);M.s('oben',P,.035,[[-1.92,.475],[-.60,.475]]);M.s('oben',K,.06,[[-1.95,.36],[-.62,.36]]);M.p('oben','#b8590c',[[-1.10,0],[-1.00,.20],[-.72,.24],[-.72,0]]);M.s('oben',K,.07,[[.10,.34],[1.6,.30]]);M.s('oben',K,.03,[[.10,.25],[1.6,.22]]);for(const s of [-1,1])for(let i=0;i<6;i++)M.kiemen(s,[-1.62+i*.10],.82,.13,.022,0x15171b);
   // Flanke: Streifen, Schlitze, verchromter Auspuff im Schweller
   L.flaeche('seiten',K,[[-1.05,.835],[-.30,.845],[.75,.845],[.84,.80],[-.98,.755]]);L.flaeche('seiten',K,[[-1.0,.70],[-.56,.70],[-.36,.52],[.52,.52],[.60,.47],[-.92,.47]]);L.flaeche('seiten',P,[[-.90,.665],[-.60,.665],[-.44,.55],[-.80,.55]]);for(let i=0;i<4;i++)L.flaeche('seiten',K,[[-.32+i*.13,.70],[-.23+i*.13,.70],[-.17+i*.13,.56],[-.26+i*.13,.56]]);L.flaeche('seiten',K,[[.20,.70],[.70,.70],[.62,.60],[.24,.60]]);L.flaeche('seiten',K,[[-.80,.42],[.30,.42],[.44,.38],[-.76,.38]]);L.flaeche('seiten',K,[[.66,.40],[.74,.46],[.74,.24],[.60,.24]]);
   for(let i=0;i<6;i++)L.strich('seiten','#d9dee3',.026,[[-.58+i*.075,.17],[-.62+i*.075,.27]]);for(const s of [-1,1])M.rohr(s,.215,-.06,.045,0xc9ced3);L.flaeche('seiten',K,[[1.50,.52],[2.3,.50],[2.3,.44],[1.52,.45]]);
   // Heck
   M.p('hinten','#17080a',[[.36,.745],[.82,.765],[.80,.665],[.40,.66]]);M.rot([[.42,.725],[.78,.74]],.014);M.rot([[.44,.685],[.76,.692]],.009);L.kreis('hinten','#c9ced3',0,.70,.045);M.p('hinten',K,[[0,.42],[.70,.42],[.78,.30],[.72,.05],[0,.05]]);M.p('hinten',K,[[.62,.60],[.80,.60],[.80,.48],[.66,.48]]);L.text('hinten','SPEEDWAY',0,.54,.09,'#15171b')},hals:'stuetze'},
 // Radstand 2,507 m; Länge aus dem Seitenfoto
 'Porsche 911 GT3 R':{nr:'91',rad:'Porsche',grund:'#15161a',matt:.27,Z:[-1.36,1.147],a:-2.18,e:2.08,vorn:[.34,.42],hinten:[.26,.10],w:[.93,1.01,.915,1.03,.90],cut:[.44,.10],ein:[.72,.34],kante:.76,wulst:.03,platte:0x17181b,rot:true,
  f:[[-2.18,.54],[-2.0,.68],[-1.72,.815],[-1.36,.875],[-.8,.84],[0,.80],[.5,.865],[1.147,.965],[1.6,.915],[2.08,.78]],d:[[-2.18,.50],[-1.95,.59],[-1.36,.725],[-.8,.885],[0,.86],[.8,.93],[1.3,.945],[1.8,.90],[2.08,.80]],r:[[-.88,.875],[-.74,.95],[-.10,1.225],[.14,1.255],[.5,1.23],[1.1,1.09],[1.62,.945],[1.84,.90]],ws:[-.88,-.10],he:1.84,
  gx:[[-.88,.69],[-.1,.755],[.5,.76],[1.2,.68],[1.84,.52]],rx:[[-.88,.52],[-.1,.55],[.5,.53],[1.84,.36]],seite:[[-.44,.885],[.0,1.135],[.30,1.185],[.62,1.165],[.98,1.065],[1.14,.985],[.6,.89]],saeule:.52,sitz:.25,fl:[1.92,1.33],schwanz:.08,
  mal(M){const {L,l,t}=M,P='#e2231a',K='#060708';
   // Mittelstreifen, graue Haubenfelder
   M.p('oben','#4a4e55',[[-1.52,.06],[-1.44,.36],[-.86,.62],[-.86,.06]]);L.flaeche('oben',P,[[-1.55,-.055],[2.3,-.055],[2.3,.055],[-1.55,.055]]);M.p('oben',K,[[-1.66,.30],[-1.52,.33],[-1.54,.50],[-1.66,.46]]);M.s('oben','#33363b',.010,[[-2.05,.42],[-1.6,.52],[-.86,.66]]);
   // runde Scheinwerfer mit vier Leuchtfeldern
   for(const s of [-1,1]){const x=.755,y=.665,g=new THREE.SphereGeometry(.140,20,10,0,6.2832,0,1.25);g.scale(1,.62,1);g.rotateX(-.98);g.rotateY(-s*.22);g.translate(s*x,y-.012,M.V(x,y)+.048);t.geo(g,0x23272c);const q=new THREE.TorusGeometry(.136,.009,6,24);q.rotateX(.62);q.rotateY(-s*.22);q.translate(s*x,y,M.V(x,y)+.006);t.geo(q,0x8f959c)}
   for(const a of [-1,1])for(const b of [-1,1]){const q=new THREE.BoxGeometry(.066,.030,.012);for(const s of [-1,1]){const h=q.clone();h.rotateX(.62);h.translate(s*.755+a*.043,.668+b*.030,M.V(.755,.668)-.046+b*.030*.62);l.geo(h,0xf2f8ff)}}
   // Front: breite Lufteinlässe, roter Splitter, Flicks
   M.p('vorn',K,[[0,.355],[.60,.365],[.66,.14],[0,.13]]);M.p('vorn',K,[[.68,.33],[.88,.30],[.90,.13],[.72,.13]]);for(const x of [.0,.22,.42])M.s('vorn','#23262b',.012,[[x,.35],[x,.14]]);M.s('vorn','#3b3f46',.010,[[0,.375],[.62,.385],[.72,.13]]);L.text('vorn','SPEEDWAY',0,.475,.055,'#f2f4f6');L.kreis('vorn','#c9a13a',0,.60,.022);
   // rote Kiemen hinter dem Vorderrad, Zierlinie über den Fenstern, Öffnung vor dem Hinterrad
   L.flaeche('seiten',P,[[-.90,.76],[-.76,.79],[-.80,.52],[-.89,.50]]);for(let i=0;i<4;i++)L.strich('seiten',K,.012,[[-.91,.56+i*.055],[-.76,.575+i*.055]]);L.flaeche('seiten',K,[[.42,.78],[.70,.80],[.80,.52],[.66,.42]]);for(let i=0;i<5;i++)L.strich('seiten','#2b2e33',.010,[[.45+i*.05,.77-i*.055],[.72,.77-i*.055]]);L.strich('seiten',P,.022,[[-.62,.92],[-.36,1.06],[-.06,1.185],[.22,1.225],[.52,1.20],[.98,1.10],[1.30,.985]]);
   L.strich('seiten',P,.030,[[-.88,.118],[.70,.118]]);L.text('seiten','SPEEDWAY',1.72,.52,.065,'#f2f4f6');L.kreis('seiten',P,.78,1.075,.028);L.strich('seiten','#3b3f46',.012,[[-.84,.30],[.36,.26],[.62,.36]]);
   // Heck: durchgehendes Leuchtband, zwei mittige Rohre, rote Zierlinie
   L.flaeche('hinten','#1a0507',[[-.92,.775],[.92,.775],[.88,.695],[-.88,.695]]);M.rot([[0,.745],[.55,.745],[.90,.735]],.016);M.rot([[0,.712],[.60,.710]],.006);L.text('hinten','911 GT3',0,.635,.06,'#c9ced3');M.s('hinten',P,.016,[[0,.455],[.18,.455],[.24,.41],[.66,.405],[.72,.33],[.94,.33]]);M.p('hinten',K,[[0,.42],[.20,.42],[.26,.38],[.64,.375],[.68,.05],[0,.05]]);for(const s of [-1,1])for(let i=0;i<1;i++)M.rohrh(s*.065,.355,.052,0x9aa0a6);M.p('hinten',K,[[.74,.56],[.90,.58],[.90,.44],[.78,.44]])},hals:'schwan',spiegel:0x17181b,lippe:'#e2231a',nurflick:1},
 // Länge und Radstand aus den Fotos geschätzt
 'Ford Mustang GT3':{nr:'68',rad:'Ford',grund:'#212969',Z:[-1.50,1.22],a:-2.38,e:2.18,vorn:[.24,.05],hinten:[.16,-.12],w:[.965,1.02,.92,1.02,.92],cut:[.50,.05],ein:[.66,.30],kante:.80,wulst:.035,platte:0x8a8f96,buegel:0x7d828a,lippe:'#4a4d52',
  f:[[-2.38,.71],[-2.2,.785],[-1.5,.90],[-.8,.89],[0,.87],[.6,.93],[1.22,1.01],[1.8,.98],[2.18,.91]],d:[[-2.38,.69],[-2.2,.775],[-1.5,.875],[-.8,.96],[0,.92],[1,.97],[1.7,1.01],[2.18,.985]],r:[[-.86,.955],[-.72,1.02],[-.05,1.275],[.25,1.315],[.6,1.295],[1.2,1.15],[1.7,1.02],[1.84,1.0]],ws:[-.86,-.04],he:1.84,
  gx:[[-.86,.70],[-.05,.77],[.7,.76],[1.84,.58]],rx:[[-.86,.54],[-.04,.57],[.7,.54],[1.84,.42]],seite:[[-.44,.955],[.02,1.20],[.32,1.25],[.74,1.205],[.92,1.03],[.86,.965],[.4,.945]],saeule:.60,sitz:.32,fl:[2.0,1.37],schwanz:.05,
  mal(M){const {L,l,t}=M,G='#f4cf1c',K='#0a0b0d',A='#4a4d52',B='#212969';
   // hohe Front: schmaler Grill mit Rundleuchten, Dreifach-Scheinwerfer, gelber Winkel, grauer Unterbau
   M.p('vorn',A,[[0,.36],[.55,.36],[.80,.42],[1.05,.30],[1.05,0],[0,0]]);M.p('vorn',K,[[0,.70],[.56,.70],[.60,.62],[.56,.545],[0,.545]]);M.s('vorn','#6b7078',.014,[[0,.705],[.57,.705],[.61,.62],[.565,.54],[0,.54]]);for(let i=0;i<4;i++)M.s('vorn','#2b2e33',.010,[[0,.57+i*.035],[.40,.57+i*.035]]);for(const x of [.47])for(const a of [-1,1])for(const b of [-1,1])M.punkt(x+a*.022,.62+b*.022,.017,0xe8eef4);
   M.p('vorn',K,[[.63,.70],[.96,.735],[.97,.60],[.68,.585]]);M.led([[.65,.700],[.94,.728]],.013,0xffd428);for(let i=0;i<3;i++){M.punkt(.70+i*.095,.645+i*.008,.031,0xf4faff);M.s('vorn','#8b9097',.007,[[.655+i*.095,.60],[.655+i*.095,.69]])}
   M.p('vorn',G,[[0,.50],[.60,.50],[.90,.33],[1.05,.33],[1.05,.42],[.92,.43],[.64,.545],[0,.53]]);M.p('vorn',K,[[0,.42],[.50,.42],[.62,.30],[.58,.15],[0,.14]]);for(let i=0;i<5;i++)M.s('vorn','#33363b',.009,[[0,.19+i*.05],[.54,.19+i*.05]]);L.flaeche('vorn','#f4f4f0',[[-.20,.535],[.20,.535],[.20,.475],[-.20,.475]]);L.text('vorn','SPEEDWAY',0,.505,.045,'#c8261c');
   // Haube
   M.p('oben',K,[[-1.76,.18],[-1.44,.22],[-1.38,.50],[-1.70,.46]]);M.s('oben','#4a52b0',.012,[[-2.3,.36],[-1.0,.58]]);L.text('oben','SPEEDWAY',-2.0,0,.13,G,{dreh:90});L.flaeche('oben',G,[[-.18,-.58],[-.02,-.55],[-.02,.55],[-.18,.58]]);
   // Flanke
   L.flaeche('seiten',A,[[-2.6,.30],[-1.88,.27],[-1.88,0],[-2.6,0]]);L.flaeche('seiten',G,[[-.92,.36],[.60,.40],[.68,.26],[-.92,.24]]);L.text('seiten','SPEEDWAY',.0,.315,.075,B);for(let i=0;i<6;i++)L.strich('seiten',G,.022,[[-.98+i*.045,.36],[-.92+i*.045,.50]]);L.flaeche('seiten',A,[[-1.0,.22],[.82,.24],[.82,0],[-1.0,0]]);for(let i=0;i<5;i++)L.flaeche('seiten',K,[[-.50+i*.10,.19],[-.43+i*.10,.19],[-.41+i*.10,.13],[-.48+i*.10,.13]]);
   L.flaeche('seiten','#f4f4f0',[[-.74,.80],[-.40,.80],[-.40,.46],[-.74,.46]]);L.flaeche('seiten','#1f9a55',[[-.74,.80],[-.40,.80],[-.40,.71],[-.74,.71]]);L.flaeche('seiten',G,[[-.74,.545],[-.40,.545],[-.40,.46],[-.74,.46]]);L.text('seiten','68',-.57,.628,.15,'#101214');
   L.strich('seiten',G,.018,[[-.28,.66],[.36,.68],[.42,.60],[.36,.52],[-.28,.50],[-.24,.58],[-.28,.66]]);L.text('seiten','SPEEDWAY',.06,.592,.082,G);L.flaeche('seiten',K,[[.52,.84],[.74,.84],[.74,.66],[.62,.56]]);
   // Mähne: gelbe Fahne mit Streifen über dem Hinterrad
   L.flaeche('seiten',G,[[.90,1.02],[1.30,1.06],[1.75,.99],[2.3,.86],[2.3,.56],[1.92,.60],[1.72,.86],[1.40,.90],[1.02,.94]]);for(let i=0;i<9;i++)L.strich('seiten',B,.022,[[1.00+i*.095,1.02-i*.006],[1.06+i*.095,.90-i*.012]]);for(let i=0;i<5;i++)L.strich('seiten',B,.020,[[1.84+i*.06,.58],[1.94+i*.06,.70]]);L.strich('seiten',G,.018,[[.42,.74],[.52,.88],[.70,.94],[.90,.98]]);
   // Heck: drei senkrechte Leuchten je Seite
   M.p('hinten',K,[[0,.88],[.94,.88],[.92,.70],[0,.70]]);for(let i=0;i<3;i++)for(const s of [-1,1]){const x=s*(.52+i*.14);l.kiste(0xff2a20,x-.036,x+.036,.725,.86,M.H(x,.79)-.01,M.H(x,.79)+.014)}M.p('hinten',G,[[.40,.66],[.98,.66],[.98,.52],[.60,.52]]);L.text('hinten','SPEEDWAY',0,.60,.085,G);M.p('hinten',A,[[0,.46],[.72,.46],[1.0,.40],[1.0,0],[0,0]]);M.p('hinten',K,[[0,.42],[.62,.42],[.72,.30],[.66,.05],[0,.05]])},hals:'schwan',spiegel:0x212969},
 // 4,599 x 1,997 x 1,171 m, Radstand 2,70 m; Mittelmotor, Kanzel weit vorn
 'Audi R8 LMS GT3':{nr:'15',rad:'Audi',grund:'#d3d4d9',ziffer:'#101214',Z:[-1.36,1.34],a:-2.20,e:2.12,vorn:[.30,.34],hinten:[.12,-.05],w:[.94,.995,.90,.998,.93],cut:[.46,.05],ein:[.86,.30],kante:.76,wulst:.03,
  f:[[-2.20,.55],[-2.02,.665],[-1.36,.835],[-.8,.815],[.1,.80],[.7,.875],[1.34,.925],[1.8,.90],[2.12,.86]],d:[[-2.20,.53],[-2.0,.62],[-1.36,.735],[-.98,.825],[-.1,.85],[.8,.89],[1.6,.915],[2.12,.89]],r:[[-1.0,.82],[-.88,.875],[-.18,1.14],[.10,1.172],[.45,1.155],[1.1,1.04],[1.7,.935],[1.95,.905]],ws:[-1.0,-.18],he:1.95,
  gx:[[-1.0,.72],[-.2,.775],[.45,.76],[1.95,.60]],rx:[[-1.0,.55],[-.18,.575],[.45,.56],[1.95,.44]],seite:[[-.58,.845],[-.12,1.065],[.16,1.105],[.46,1.075],[.56,.89],[.1,.845]],saeule:.40,sitz:.10,fl:[1.90,1.26],schwanz:.03,
  mal(M){const {L,l,t}=M,R='#ea3348',G='#8d8f96',K='#15161a',H='#f2f2f5';let z=5;const q=()=>(z=z*16807%2147483647)/2147483647;
   // Pixelmuster in Rot, Grau und Weiß
   L.flaeche('seiten',R,[[-2.3,.62],[-1.0,.80],[-.2,.80],[.46,.74],[.46,.30],[-.95,.30],[-2.3,.30]]);L.flaeche('seiten',R,[[1.35,.92],[2.3,.92],[2.3,.52],[1.76,.66],[1.6,.78]]);for(let i=0;i<54;i++){const a=-2.1+q()*4,b=.24+q()*.58,c=.12+q()*.40,d=.04+q()*.11;L.flaeche('seiten',[R,H,R,G,K,H,'#c4c5ca','#f28a96'][q()*8|0],[[a,b+d],[a+c,b+d],[a+c,b],[a,b]])}
   L.flaeche('oben',R,[[-2.0,.18],[-1.0,.10],[-1.0,.60],[-1.8,.62]]);L.flaeche('oben',G,[[-1.95,-.66],[-1.0,-.70],[-1.0,-.34],[-1.7,-.30]]);for(let i=0;i<26;i++){const a=-2.0+q()*1.0,b=-.72+q()*1.4,c=.16+q()*.4,d=.05+q()*.13;L.flaeche('oben',[R,G,H,'#f28a96',H][q()*5|0],[[a,b],[a+c,b],[a+c,b+d],[a,b+d]])}L.flaeche('oben',R,[[-.16,.20],[1.0,.20],[1.0,.50],[-.16,.54]]);
   for(let a=-1.9;a<-1.0;a+=.16)for(let b=-.54;b<.56;b+=.18){L.strich('oben',K,.008,[[a-.035,b],[a+.035,b]]);L.strich('oben',K,.008,[[a,b-.035],[a,b+.035]])}for(let a=-.74;a<.4;a+=.15)for(const b of [.38,.52,.66]){L.strich('seiten',K,.008,[[a-.035,b],[a+.035,b]]);L.strich('seiten',K,.008,[[a,b-.035],[a,b+.035]])}
   // helle Blende (Sideblade) mit schwarzer Öffnung
   L.flaeche('seiten',H,[[.44,.86],[.72,.88],[.70,.36],[.50,.30]]);L.flaeche('seiten','#08090a',[[.52,.80],[.80,.86],[.84,.56],[.72,.40],[.60,.40],[.62,.60]]);L.strich('seiten',K,.014,[[.44,.86],[.50,.30]]);L.kreis('seiten','#9aa0a6',.72,.965,.045);L.kreis('seiten',K,.72,.965,.028);
   // breite schwarze Maske, sechseckiger Wabengrill, flache Scheinwerfer
   M.p('vorn',K,[[0,.505],[.55,.505],[.98,.44],[1.05,.10],[0,.10]]);M.p('vorn','#050608',[[0,.475],[.47,.475],[.60,.38],[.50,.15],[0,.15]]);M.s('vorn','#5a5e66',.018,[[0,.48],[.475,.48],[.605,.38],[.505,.145],[0,.145]]);for(let i=0;i<7;i++)for(let j=0;j<6;j++)M.s('vorn','#30343a',.007,[[.03+i*.08+(j%2)*.04,.175+j*.048],[.07+i*.08+(j%2)*.04,.195+j*.048],[.11+i*.08+(j%2)*.04,.175+j*.048]].map(([x,y])=>[Math.min(x,.55),y]));L.flaeche('vorn',R,[[-.26,.455],[-.17,.455],[-.17,.415],[-.26,.415]]);L.text('vorn','SPEEDWAY',.05,.435,.05,R);
   for(let i=-1.5;i<2;i++){const c=new THREE.TorusGeometry(.034,.006,6,18);c.translate(i*.045,.535,M.V(0,.535)-.012);t.geo(c,0x2a2d32)}
   M.p('vorn','#0b0d10',[[.44,.53],[.70,.61],[.95,.665],[.96,.57],[.66,.50],[.50,.495]]);M.led([[.50,.515],[.66,.52],[.92,.585],[.935,.64]],.010);M.led([[.62,.560],[.84,.612]],.008);for(let i=0;i<3;i++)M.punkt(.68+i*.075,.568+i*.012,.018,0xdfeaf4);M.p('vorn',K,[[.68,.36],[.92,.38],[.92,.16],[.66,.15]]);
   for(const s of [-1,1])M.kiemen(s,[-1.66,-1.56,-1.46,-1.36,-1.26],.80,.15,.022,0x15161a);
   // Heck: schwarzes Gitter über die ganze Breite
   L.flaeche('hinten',K,[[-.95,.83],[.95,.83],[.93,.08],[-.93,.08]]);M.p('hinten',H,[[.52,.60],[.97,.62],[.97,.42],[.60,.42]]);M.p('hinten',R,[[.70,.60],[.97,.61],[.97,.50],[.74,.50]]);for(let i=0;i<5;i++)M.s('hinten','#33373d',.010,[[0,.50+i*.055],[.46,.50+i*.055]]);M.rot([[.50,.70],[.52,.785],[.90,.80]],.013);M.rot([[.60,.74],[.90,.752]],.010);L.text('hinten','SPEEDWAY',0,.80,.05,H)},hals:'schwan',spiegel:0x15161a},
 // Maße geschätzt; Radstand wie beim Straßenwagen angenommen
 'Aston Martin Vantage GT3':{nr:'007',rad:'Aston',grund:'#085e52',matt:.28,Z:[-1.42,1.28],a:-2.30,e:2.14,vorn:[.34,.30],hinten:[.20,-.10],w:[.93,1.02,.91,1.02,.88],cut:[.50,.05],ein:[.60,.32],kante:.77,wulst:.035,spiegel:0xc9e21c,
  f:[[-2.30,.60],[-2.1,.735],[-1.42,.875],[-.8,.855],[.2,.825],[.7,.875],[1.28,.96],[1.75,.925],[2.14,.87]],d:[[-2.30,.575],[-2.1,.685],[-1.42,.80],[-.65,.905],[.3,.875],[1.1,.93],[1.7,.965],[2.14,.955]],r:[[-.72,.905],[-.58,.965],[.05,1.215],[.32,1.25],[.7,1.225],[1.3,1.07],[1.72,.97]],ws:[-.72,.05],he:1.72,
  gx:[[-.72,.69],[.0,.75],[.7,.74],[1.72,.52]],rx:[[-.72,.53],[.05,.55],[.7,.53],[1.72,.36]],seite:[[-.30,.91],[.12,1.135],[.42,1.185],[.82,1.135],[1.12,1.01],[1.08,.945],[.5,.90]],saeule:.66,sitz:.42,fl:[1.95,1.32],schwanz:.06,
  mal(M){const {L,l,t}=M,G='#cbe31b',K='#0b0d0f',E='#085e52';
   // breiter, unten schmalerer Grill mit Querstreben, große ovale Scheinwerfer
   const g=[[0,.515],[.40,.505],[.62,.42],[.66,.33],[.52,.18],[0,.165]];M.p('vorn',K,g);M.s('vorn','#5a5f66',.016,g);for(let i=0;i<5;i++)M.s('vorn','#3b4046',.012,[[0,.225+i*.055],[.56-Math.abs(i-2.6)*.03,.225+i*.055]]);
   M.p('vorn','#0c0f12',[[.52,.545],[.60,.65],[.74,.735],[.89,.755],[.92,.68],[.84,.56],[.68,.50]]);M.s('vorn','#aab1b8',.008,[[.52,.545],[.60,.65],[.74,.735],[.89,.755],[.92,.68],[.84,.56],[.68,.50],[.52,.545]]);for(const [x,y] of [[.655,.585],[.765,.650]]){M.punkt(x,y,.040,0xf4faff);M.ringl(x,y,.050,0x9aa1a8)}M.led([[.86,.735],[.89,.70],[.83,.585]],.007);
   M.s('vorn',G,.032,[[.70,.46],[.86,.42],[.93,.32],[.90,.16]]);M.p('vorn',K,[[.74,.36],[.88,.36],[.86,.16],[.72,.15]]);L.flaeche('vorn','#e8ecef',[[-.07,.565],[.07,.565],[.05,.545],[-.05,.545]]);
   // gelbgrüne Haubenbahn mit auslaufenden Streifen, zwei Auslässe
   L.flaeche('oben',G,[[-2.35,-.26],[-1.66,-.20],[-1.66,.20],[-2.35,.26]]);L.flaeche('vorn',G,[[-.27,.62],[.27,.62],[.25,.53],[-.25,.53]]);for(let i=0;i<5;i++)M.s('oben',G,.030-.004*i,[[-2.32,.30+i*.052],[-1.58+i*.05,.235+i*.045]]);L.text('oben','SPEEDWAY',-1.50,0,.13,'#f4f6f6',{dreh:90});M.p('oben',K,[[-1.44,.28],[-1.30,.48],[-.86,.60],[-.84,.40]]);for(const s of [-1,1])M.kiemen(s,[-1.60,-1.51,-1.42,-1.33,-1.24],.80,.15,.035,0x101316);
   // schwarze Öffnung hinter dem Vorderrad, gelbgrüner Winkel, Streifen am Schweller
   L.flaeche('seiten',K,[[-.93,.82],[-.60,.76],[-.72,.46],[-.62,.24],[-.93,.22]]);L.strich('seiten',G,.022,[[-.60,.76],[-.72,.46],[-.63,.26]]);for(const s of [-1,1])M.rohr(s,.20,-.74,.045,0x8b8f94);L.flaeche('seiten',G,[[-.58,.26],[.50,.42],[.74,.46],[.74,.24],[-.58,.22]]);for(let i=0;i<3;i++)L.strich('seiten',E,.012,[[-.40+i*.12,.255],[.72,.41-i*.05]]);L.flaeche('seiten','#4a4f55',[[-.60,.21],[.80,.22],[.80,0],[-.60,0]]);
   L.flaeche('seiten',G,[[1.68,.50],[2.3,.58],[2.3,.40],[1.68,.34]]);L.strich('seiten',G,.030,[[.62,1.20],[.98,1.125],[1.24,.985]]);L.flaeche('seiten','#f4f6f6',[[.20,.78],[.54,.78],[.54,.47],[.20,.47]]);L.text('seiten','SPEEDWAY',-.20,.62,.115,'#f2f6f4');L.text('seiten','007',.37,.625,.15,'#101214');L.flaeche('seiten','#c8261c',[[.20,.50],[.54,.50],[.54,.47],[.20,.47]]);
   // Heck: schmales Leuchtband unter dem Bürzel
   M.p('hinten',K,[[0,.80],[.50,.80],[.92,.76],[.88,.66],[0,.70]]);M.rot([[.08,.785],[.55,.785],[.90,.735],[.88,.68]],.013);L.text('hinten','SPEEDWAY',0,.60,.09,'#f2f6f4');M.p('hinten',K,[[0,.44],[.66,.44],[.80,.32],[.70,.05],[0,.05]]);M.s('hinten',G,.018,[[0,.455],[.67,.455],[.82,.325],[.94,.32]])},hals:'schwan'}
};
function gt3(name){const o=GT[name],Z=o.Z,X=gtform(o),{a,e}=o,[s0,s1]=o.ws,S=0x111316,L=new Lack(230),t=new Teile(),l=new Teile(),N=[X.rumpf,X.kanzel];L.grund(o.grund);
 // M: Hilfen für beide Seiten zugleich. V, H = Lage der Front- und Heckfläche an der Stelle x, y
 const V=(x,y)=>X.vz(x,y),H=(x,y)=>X.hz(x,y),band=(T,Q,p,r,f)=>{for(const s of [-1,1])for(let k=0;k<p.length-1;k++){const n=Math.max(1,Math.ceil(Math.hypot(p[k+1][0]-p[k][0],p[k+1][1]-p[k][1])/.14)),q=u=>{const x=s*(p[k][0]+(p[k+1][0]-p[k][0])*u),y=p[k][1]+(p[k+1][1]-p[k][1])*u;return[x,y,Q(x,y)]};for(let i=0;i<n;i++)T.stab(f,q(i/n),q((i+1)/n),r)}};
 const scheibe=(T,x,y,z,r0,r1,f,um)=>{const g=r0?new THREE.RingGeometry(r0,r1,18):new THREE.CircleGeometry(r1,14);if(um)g.rotateY(Math.PI);g.translate(x,y,z);T.geo(g,f)};
 const seite=y=>z=>X.W(z)-.004;
 const M={L,l,t,V,H,p:(b,f,p)=>{L.flaeche(b,f,b==='oben'?p:p);L.flaeche(b,f,b==='oben'?p.map(([z,x])=>[z,-x]):spiegeln(p))},s:(b,f,w,p)=>{L.strich(b,f,w,p);L.strich(b,f,w,b==='oben'?p.map(([z,x])=>[z,-x]):spiegeln(p))},
  led:(p,r,f=0xf4faff)=>band(l,(x,y)=>V(x,y)-.004,p,r,f),rot:(p,r)=>band(l,(x,y)=>H(x,y)+.004,p,r,0xff2a20),stab:(f,p,q,r)=>{for(const s of p[0]||q[0]?[-1,1]:[1])t.stab(f,[s*p[0],p[1],V(p[0],p[1])-.012],[s*q[0],q[1],V(q[0],q[1])-.012],r)},
  punkt:(x,y,r,f)=>{for(const s of [-1,1])scheibe(l,s*x,y,V(x,y)-.012,0,r,f,1)},ringl:(x,y,r,f)=>{for(const s of [-1,1])scheibe(t,s*x,y,V(x,y)-.012,r*.82,r,f,1)},
  // Kiemen: schräge Lamellen auf dem Kotflügel
  kiemen:(s,zs,x,b,h,f=S)=>{for(const z of zs)t.kiste(f,s*x-b/2,s*x+b/2,X.f(z)-.012,X.f(z)+h*.35,z-.045,z+.03,.42)},
  rohr:(s,y,z,r,f)=>{const x=s*(X.W(z)+.004),g=new THREE.CylinderGeometry(r,r,.07,14,1,true);g.rotateZ(Math.PI/2);g.translate(x,y,z);t.geo(g,f);const i=new THREE.CircleGeometry(r*.86,14);i.rotateY(s*Math.PI/2);i.translate(x+s*.012,y,z);t.geo(i,0x060607)},
  rohrh:(x,y,r,f)=>{const z=H(x,y)+.03,g=new THREE.CylinderGeometry(r,r,.14,14,1,true);g.rotateX(Math.PI/2);g.translate(x,y,z);t.geo(g,f);scheibe(t,x,y,z+.02,0,r*.86,0x060607)}};
 L.flaeche('seiten','#0c0d0f',[[-2.65,.13],[2.65,.13],[2.65,0],[-2.65,0]]);o.mal(M);
 // Scheiben mit Blendstreifen, Türfuge, Türgriff
 L.flaeche('oben','#18222a',[[s0+.03,-.10],[s0+.07,-.40],[s0+.22,-.72],[s1+.04,-.62],[s1+.01,0],[s1+.04,.62],[s0+.22,.72],[s0+.07,.40],[s0+.03,.10]]);L.flaeche('oben','#0c0d0f',[[s1-.15,-.66],[s1+.03,-.62],[s1,0],[s1+.03,.62],[s1-.15,.66],[s1-.18,0]]);
 const [h0,h1]=[o.hs?o.hs[0]:s1+(o.he-s1)*.52,o.he-.16];if(name!=='Audi R8 LMS GT3')L.flaeche('oben','#151c21',[[h0,-.44],[h1,-.34],[h1,.34],[h0,.44]]);else{L.flaeche('oben','#15161a',[[h0-.1,-.44],[h1,-.38],[h1,.38],[h0-.1,.44]]);for(let i=0;i<5;i++)L.strich('oben','#43474e',.016,[[h0+i*.10,-.38],[h0+i*.10,.38]])}
 L.text('oben','OVAL 1,5',s1-.075,0,.10,name.startsWith('Merc')?'#ee7411':name.startsWith('Audi')?'#ea3348':'#f2f4f6',{dreh:90});L.flaeche('seiten','#26313a',o.seite);L.strich('seiten','#08090a',.014,[...o.seite,o.seite[0]]);L.strich('seiten','#0a0b0d',.045,[[o.saeule,.88],[o.saeule+.03,1.26]]);
 const tz=Math.max(s0+.16,X.zc+.10);L.strich('seiten','rgba(4,5,6,.85)',.010,[[o.saeule+.05,.88],[o.saeule+.06,.55],[o.saeule-.06,.24],[tz+.05,.24],[tz,.86]]);L.strich('seiten','#08090a',.026,[[o.saeule-.06,.775],[o.saeule-.20,.775]]);
 // Startnummer
 const zf=o.ziffer||'#f4f6f8',rand=[[o.ziffer?'#ffffff':'#0c0d0f',.03]];if(o.nr!=='68'&&o.nr!=='007')L.text('seiten',o.nr,name.startsWith('Merc')?.02:.0,name.startsWith('Merc')?.615:.60,.24,zf,{rand});L.text('oben',o.nr,(s1+h0)/2+.02,o.rot?.28:0,o.rot?.30:.40,zf,{rand,dreh:90});
 // Splitter folgt der Wölbung der Front, dazu Endstücke und Schweller
 const brett=(f,p,y,d,T=t)=>{const g=new THREE.ExtrudeGeometry(new THREE.Shape(p.map(([x,z])=>new THREE.Vector2(x,-z))),{depth:d,bevelEnabled:false});g.rotateX(-Math.PI/2);g.translate(0,y,0);T.geo(g,f)},xs=stufen(-1,1,16),LF=o.lippe?parseInt(o.lippe.slice(1),16):S;
 brett(LF,[...xs.map(x=>[x*.995,V(x*.96,.10)-.085+.03*Math.abs(x)]),[1.0,Z[0]-RH-.03],[-1.0,Z[0]-RH-.03]],.062,.024);if(o.rot)brett(S,[...xs.map(x=>[x*.97,V(x*.94,.10)-.02]),[.97,Z[0]-RH-.03],[-.97,Z[0]-RH-.03]],.088,.03);
 const zv=Z[0]+RH+.03,zh=Z[1]-RH-.03;for(const s of [-1,1]){brett(o.rot?0xe2231a:S,[[s*.80,zv],[s*1.0,zv+.02],[s*1.0,zh-.02],[s*.80,zh]],.066,.022);t.kiste(S,s*.955-.02,s*.955+.02,.085,.17,zv+.04,zh-.04);
  // Luftleitbleche an der Bugecke
  for(const y of o.nurflick?[.24,.37]:[.30]){const z=V(.93,y);brett(S,[[s*.86,z-.03],[s*1.02,z+.06],[s*1.035,Z[0]-RH-.05],[s*.93,Z[0]-RH-.05]],y,.010)}t.platte(S,s*1.0,.012,[[V(.97,.1)-.02,.085],[V(.97,.1)+.05,.20],[Z[0]-RH-.03,.24],[Z[0]-RH-.03,.085]]);
  // Spiegel auf Armen
  const m=new THREE.SphereGeometry(1,12,8);m.scale(.100,.056,.070);m.translate(s*.955,1.00,s0+.40);t.geo(m,o.spiegel||S);t.kiste(0x9fb0bd,s*.955-.072,s*.955+.072,.968,1.030,s0+.444,s0+.452).stab(S,[s*.76,.90,s0+.42],[s*.92,.985,s0+.40],.015)}
 // Diffusor mit Finnen
 brett(S,[[-.78,e-.42],[.78,e-.42],...stufen(.78,-.78,8).map(x=>[x,H(x,.3)+.10])],.17,.016);for(const x of [-.74,-.50,-.25,0,.25,.50,.74])t.platte(S,x,.012,[[e-.40,.09],[H(x,.2)+.14,.10],[H(x,.2)+.13,.30],[e-.38,.22]]);
 // Bürzel: Abrisskante am Heckdeckel
 if(o.schwanz){const y=X.d(e)-.02,um=x=>H(x,y);brett(o.rot||name.startsWith('Toy')?S:parseInt(o.grund.slice(1),16),[...stufen(-.86,.86,10).map(x=>[x,um(x)-.10]),...stufen(.86,-.86,10).map(x=>[x,um(x)+o.schwanz])],y+.012,.026)}
 // Heckflügel: gewölbtes Blatt, Endplatten, Halter je nach Wagen
 const [fz,fy]=o.fl,bg=o.buegel||S,top=z=>Math.max(z<o.he?X.r(z):0,X.d(z)),blatt=[[0,.0],[.02,.022],[.10,.036],[.22,.040],[.34,.052],[.345,.044],[.22,.018],[.10,.004],[.03,-.006]].map(([z,y])=>[fz+z,fy+y]);t.platte(S,0,1.84,blatt);t.kiste(S,-.92,.92,fy+.044,fy+.070,fz+.336,fz+.345);
 for(const s of [-1,1]){t.platte(o.platte||S,s*.93,.016,[[fz-.05,fy+.055],[fz+.02,fy+.075],[fz+.40,fy+.085],[fz+.42,fy+.03],[fz+.38,fy-.15],[fz+.12,fy-.19],[fz-.02,fy-.09]]);
  if(o.hals==='stuetze')t.platte(bg,s*.40,.022,[[fz-.12,top(fz-.12)-.02],[fz+.10,fy+.02],[fz+.22,fy+.02],[fz+.06,top(fz+.04)-.02]]);
  else t.platte(bg,s*.42,.024,[[fz-.30,top(fz-.30)-.03],[fz-.20,fy+.03],[fz-.13,fy+.095],[fz-.03,fy+.115],[fz+.16,fy+.10],[fz+.18,fy+.045],[fz+.05,fy+.035],[fz-.05,fy+.045],[fz-.09,fy-.01],[fz-.14,top(fz-.14)-.03]]);
  if(o.rot)t.stab(0xe2231a,[s*.93,fy+.055,fz-.05],[s*.93,fy+.085,fz+.40],.010)}
 const xv=X.W(Z[0])-.012-.155,xh=X.W(Z[1])-.012-.16,w=fertig('GT3',N,L,t,l,[-1,1].flatMap(s=>[[s*xv,Z[0],.345,.31],[s*xh,Z[1],.352,.32]]),{ws:o.ws,Z,rad:o.rad,matt:o.matt,grenze:[Z[0]-RH,Z[1]+RH,s1,s0+.02,X.d(s0)+.14]});w.sitz=[-.36,X.r(s1)-.19,o.sitz];
 return innenraum(w,.74,X.d(s0)-.02,s0+.36,-.36,X.d(s0)-.06,[[[.73,X.d(s0)+.02,s0+.12],[.56,X.r(s1)-.03,s1+.02]]])}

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
