// Die Wagen als 3D-Modelle, nach Simons Fotos vereinfacht. Lokale Achsen: x rechts, y oben, −z vorn; Boden y = 0; Maße in m.
// Bild gleich in die Grafikkarte laden und die Zeichenfläche leeren: iOS erlaubt allen Flächen zusammen je nach Gerät nur 224 bis 384 MB.
// R (der Renderer) steht in der Ansicht; ohne ihn bleibt das Bild, wie es ist
const ablegen=t=>{if(typeof R!=='undefined'&&R.initTexture){R.initTexture(t);t.image.width=t.image.height=1}return t};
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
 constructor(s){this.s=s;this.c=document.createElement('canvas');this.b=this.c.width=Math.round(LG*s);this.h=this.c.height=Math.round(GH*s);this.g=this.c.getContext('2d')}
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
 textur(){const t=new THREE.CanvasTexture(this.c);t.encoding=THREE.sRGBEncoding;t.anisotropy=4;return ablegen(t)}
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
function bemalen(geo,L,gr){const g=geo.index?geo.toNonIndexed():geo,p=g.attributes.position,sp=g.attributes.sp,uv=[],A=new THREE.Vector3(),B=A.clone(),C=A.clone();
 for(let i=0;i<p.count;i+=3){A.fromBufferAttribute(p,i);B.fromBufferAttribute(p,i+1);C.fromBufferAttribute(p,i+2);
  const n=B.clone().sub(A).cross(C.clone().sub(A)).normalize(),x=Math.abs(n.x),y=Math.abs(n.y),z=Math.abs(n.z);
  let a=z>x&&z>y*.9?(n.z<0?'vorn':'hinten'):x>y*.85?(n.x<0?'links':'rechts'):'oben';
  if(gr&&gr!=='oben'&&gr[2]&&n.y>.12&&(A.z+B.z+C.z)/3<gr[2]&&(A.z+B.z+C.z)/3>gr[3]&&Math.max(A.y,B.y,C.y)>gr[4])a='oben';
  if(gr&&gr!=='oben'&&(a==='oben'&&n.y<0||a==='vorn'&&(A.z+B.z+C.z)/3>gr[0]||a==='hinten'&&(A.z+B.z+C.z)/3<gr[1]||a==='seiten'&&Math.max(Math.abs(A.x),Math.abs(B.x),Math.abs(C.x))<.605&&(A.y+B.y+C.y)/3<.74&&A.y<.75))a='schwarz';
  if(sp&&(a==='oben'||a==='links'||a==='rechts'))a=Math.max(sp.getX(i),sp.getX(i+1),sp.getX(i+2))>.5?'oben':n.x<0?'links':'rechts';
  if(gr==='oben')a=n.y<-.3?'schwarz':'oben';
  if(gr&&gr[5]&&gr!=='oben'&&(a==='links'||a==='rechts')&&n.x*(A.x+B.x+C.x)<0)a=Math.max(A.y,B.y,C.y)<.37&&A.z<gr[0]?'schwarz':'oben';
  for(const q of [A,B,C]){const [u,v]=a==='schwarz'?L.px('links',0,.02):a==='oben'?L.px(a,q.z,q.x):a==='links'||a==='rechts'?L.px(a,q.z,q.y):L.px(a,q.x,q.y);uv.push(u/L.b,1-v/L.h)}}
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
 const [flanke,nabe,ring,speichen,farbe]={NASCAR:['#17181a','#c9a13a','#8c9096',10,'#4a4e54'],IndyCar:['#17181a','#c9ced3','#e87b18',10,'#3a3d42'],IndyGrau:['#17181a','#c9ced3','#8c9096',10,'#3a3d42']}[art];const R=180;
 K('#17181a',254);if(flanke!=='#17181a')B(flanke,(R+244)/2,244-R);B('#26282b',240,3);B('#26282b',R+14,2);
 // Bremsscheibe hinter den Speichen: gelocht, mit Sattel
 K('#08090a',R);K('#3a3b3d',R*.80);for(let i=0;i<48;i++){const a=i/48*6.2832,q=R*(.62+.12*(i%3)/2);g.fillStyle='#17181a';g.beginPath();g.arc(256+q*Math.cos(a),256+q*Math.sin(a),4,0,7);g.fill()}K('#0c0d0e',R*.46);B(art==='NASCAR'?'#a8231f':'#c9a13a',R*.68,R*.24,-.45,.45);
 B(ring,R-6,12);B('rgba(255,255,255,.35)',R-13,2);
 for(let i=0;i<speichen;i++){const a=i/speichen*6.2832,p=(q,w)=>[256+q*Math.cos(a+w),256+q*Math.sin(a+w)];g.fillStyle=farbe;g.beginPath();g.moveTo(...p(R*.2,-.42));g.lineTo(...p(R-10,-.09));g.lineTo(...p(R-10,.09));g.lineTo(...p(R*.2,.42));g.fill();g.strokeStyle='rgba(255,255,255,.22)';g.lineWidth=2;g.beginPath();g.moveTo(...p(R*.2,-.42));g.lineTo(...p(R-10,-.09));g.stroke()}
 // Zentralverschluss
 K('#1c1e21',R*.25);K(nabe,R*.17);g.fillStyle='#17181a';for(let i=0;i<6;i++){const a=i/6*6.2832;g.beginPath();g.arc(256+R*.17*Math.cos(a),256+R*.17*Math.sin(a),4,0,7);g.fill()}K('#0c0d0e',R*.07);
 {for(const a of [.3,3.44])B(art==='NASCAR'?'#d8c53a':'#f4f4f4',(R+250)/2,16,a,a+1.15);g.fillStyle='#17181a';for(const m of [.3,3.44])for(let i=1;i<8;i++){const a=m+i*.144,q=(R+250)/2;g.save();g.translate(256+q*Math.cos(a),256+q*Math.sin(a));g.rotate(a);g.fillRect(-10,-2,20,i%3?3:6);g.restore()}}
 const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=4;return radbild[art]=ablegen(t)}
// Innenraum, nur bei der Fahrt im Cockpit sichtbar: Armaturen, Dachsäulen, Lenkrad
function innenraum(w,b,oben,z,x,lenk,saeulen,blende){const t=new Teile(),D=0x17191c;t.kiste(D,-b,b,.12,oben,z-.12,z+.12).kiste(0x24282c,-b,b,oben-.03,oben+.01,z-.2,z+.14);
 for(const [a,c] of saeulen)for(const s of [-1,1])t.stab(D,[s*a[0],a[1],a[2]],[s*c[0],c[1],c[2]],.028);
 if(blende)t.kiste(D,-b,b,.60,oben-.005,z+.1,.35).kiste(D,-.56,.56,blende[0],blende[0]+.5,blende[1],blende[1]+.02);else for(const [,c] of saeulen)t.kiste(D,-c[0]-.03,c[0]+.03,c[1]-.03,c[1]+.06,c[2]-.02,c[2]+.12);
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
const leuchte=()=>stoff.l||(stoff.l=new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.DoubleSide}));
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
 else if(art==='HY'){for(const s of [-1,1]){knopf(s*.24,o.Z[0]-.42);knopf(s*.30,o.cz-.10);knopf(s*.16,1.55);fuge('oben',[[-2.3,s*.44],[o.cz-.05,s*.50]]);fuge('seiten',[[.98,.62],[1.02,.24]]);t.kiste(S,s*.955-.012,s*.955+.012,.06,.30,o.Z[1]+.42,o.Z[1]+.80)}
   haken(.30,.17,vorn(.30,.42)+.02,-1);haken(-.30,.30,o.Z[1]+.70,1);const z0=o.cz+.20,w=k=>z0+(o.dach-.10-z0)*k;auf(S,.006,[[.05,w(0)],[.03,w(.35)],[.01,w(.7)],[0,w(1)]],.016);auf(S,.004,[[-.06,w(.1)],[-.05,w(.5)],[-.04,w(.9)]],.012)}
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
 for(const g of koerper)w.add(new THREE.Mesh(bemalen(g,lack,g.ganz||o.grenze),m));w.add(teile.netz(kleinteil()));if(licht)w.add(licht.netz(leuchte()));w.add(extra.netz(leuchte()));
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

// ---- NASCAR (Next Gen, Saison 2027): 4,91 x 2,00 x 1,28 m, Radstand 2,79 m
// Fahrwerk, Zelle und Räder sind für alle Marken gleich; Front, Leuchten, Heck und Dachauslauf kommen aus NC.
// Formen und Kleinteile entstehen je Marke einmal und werden geteilt, nur der Lack gehört zum einzelnen Wagen.
const NZ=[-1.42,1.374],NG={rund:1,fest:.48,Z:NZ,a:-2.46,e:2.36,w:[.965,.998,.955,.998,.925],cut:[.44,.16],ein:[.72,.24],kante:.82,wulst:.026,bh:.30,
 f:[[-2.46,.64],[-2.25,.735],[-1.85,.825],[-1.42,.868],[-.9,.862],[-.2,.845],[.5,.87],[1.0,.925],[1.374,.955],[1.8,.948],[2.36,.90]],
 d:[[-2.46,.635],[-2.25,.71],[-1.85,.79],[-1.42,.845],[-.95,.895],[0,.87],[.9,.91],[1.6,.955],[2.36,.945]],
 r:[[-1.06,.90],[-.94,.945],[-.60,1.10],[-.30,1.215],[0,1.268],[.32,1.28],[.62,1.262],[1.0,1.185],[1.5,1.055],[1.88,.965]],ws:[-1.06,-.22],he:1.88,
 gx:[[-1.06,.74],[-.3,.80],[.6,.795],[1.2,.74],[1.88,.62]],rx:[[-1.06,.60],[-.24,.565],[.5,.555],[1.2,.53],[1.88,.47]]};
const NC={
 Ford:{titel:'Ford Mustang',schrift:'MUSTANG',vorn:[.27,.06],hinten:[.15,-.05],felge:'#54585e',nabe:'#8c9096',reifen:'#d9962e',
  bug(M,W){const K='#0b0c0e';
   // schmaler Wabengrill mit Rahmen, seitlich anschließend die flachen Scheinwerfer mit drei Leuchtelementen
   M.auf('vorn',0x0b0c0e,[[0,.655],[.42,.655],[.50,.625],[.47,.555],[.40,.53],[0,.53]]);W([[-.47,.55],[-.42,.655],[.42,.655],[.47,.55],[.40,.53],[-.40,.53]],.052,0x565c64);M.linie('vorn',0x23262a,.007,[[0,.658],[.42,.658],[.50,.625],[.47,.552],[.40,.527],[0,.527]]);
   M.auf('vorn',0x08090a,[[.50,.632],[.60,.655],[.965,.695],[.955,.655],[.90,.61],[.52,.578]]);for(let i=0;i<3;i++){const x=.585+i*.105,y=.622+i*.012;M.auf('vorn',0x7d8790,[[x,y-.022],[x+.078,y-.014],[x+.084,y+.012],[x+.004,y+.004]],M.t,.015);M.auf('vorn',0xf4faff,[[x+.004,y+.006],[x+.086,y+.014],[x+.090,y+.026],[x+.004,y+.018]],M.l,.016)}
   // Emblemfläche in der Grillmitte, bewusst ohne Markenzeichen
   M.auf('vorn',0x9aa2aa,[[0,.612],[.030,.606],[.055,.592],[.030,.578],[0,.572]],M.t,.022);
   // untere Öffnung, seitlich die großen Wabenfenster in dunklem Rahmen
   M.auf('vorn',0x08090a,[[0,.395],[.46,.395],[.54,.335],[.50,.13],[0,.13]]);W([[.32,.38],[.45,.38],[.525,.33],[.49,.14],[.32,.14]],.050,0x3d4248,1);M.auf('vorn',0x15181b,[[0,.36],[.30,.36],[.30,.15],[0,.15]],M.t,.016);for(let i=0;i<5;i++)M.linie('vorn',0x2f3439,.003,[[0,.18+i*.04],[.29,.18+i*.04]],M.t,.020);
   const F=[[.62,.375],[.72,.425],[.89,.435],[.945,.36],[.90,.235],[.68,.205],[.615,.26]];M.auf('vorn',0x0b0c0e,F);W(F.map(([x,y])=>[.78+(x-.78)*.86,.325+(y-.325)*.84]),.052,0x7b8189,1);M.linie('vorn',0x2a2e33,.010,[...F,F[0]]);M.linie('vorn',0x15181b,.006,[[.60,.44],[.70,.475],[.92,.485],[.98,.43]])},
  heck(M){const D=0x3b3f45;M.auf('hinten',0x08090a,[[.545,.800],[.575,.845],[.87,.850],[.905,.80],[.925,.635],[.90,.615],[.555,.605],[.535,.64]]);M.linie('hinten',0x2a2e33,.006,[[.545,.800],[.575,.845],[.87,.850],[.905,.80],[.925,.635],[.90,.615],[.555,.605],[.535,.64],[.545,.800]]);
   for(let i=0;i<3;i++){const x=.608+i*.104;M.auf('hinten',0xe01f1a,[[x,.826],[x+.060,.828],[x+.086,.632],[x+.020,.630]],M.l,.018);M.auf('hinten',0xff4a38,[[x+.006,.815],[x+.016,.815],[x+.036,.645],[x+.026,.645]],M.l,.020)}
   M.box(-.37,.80);M.linie('hinten',0x0e1a66,.004,[[0,.572],[.40,.578],[.54,.603]]);
   M.auf('hinten',D,[[0,.300],[.54,.300],[.66,.345],[.80,.392],[.94,.410],[.945,.24],[.80,.195],[0,.19]]);M.linie('hinten',0x15171a,.006,[[0,.300],[.54,.300],[.66,.345],[.80,.392],[.94,.410]]);M.auf('hinten',0xe8291f,[[.64,.300],[.70,.322],[.90,.358],[.915,.335],[.88,.318],[.66,.292]],M.l,.018)}},
 Toyota:{titel:'Toyota Camry XSE',schrift:'CAMRY',vorn:[.36,.16],hinten:[.13,.02],felge:'#1f2125',nabe:'#c8392c',reifen:'#ded32a',kantegelb:1,
  r:[[-1.06,.90],[-.94,.945],[-.60,1.10],[-.30,1.215],[0,1.268],[.32,1.28],[.66,1.262],[1.06,1.185],[1.6,1.05],[2.0,.96]],he:2.0,
  bug(M,W){// hammerförmige Lampen: weiße C-Linie, zwei blaue Linsen, orange Ecke
   M.auf('vorn',0x08090a,[[.40,.615],[.56,.655],[.80,.712],[.965,.745],[.975,.70],[.90,.622],[.80,.588],[.56,.572],[.46,.585]]);M.linie('vorn',0xf6fbff,.0075,[[.44,.622],[.58,.648],[.74,.682],[.765,.668],[.72,.625],[.66,.602],[.52,.592]],M.l,.016);
   for(const [x,y] of [[.815,.688],[.80,.640],[.855,.700],[.845,.650]])M.auf('vorn',0x7ec4ff,[[x-.018,y-.012],[x+.018,y-.008],[x+.018,y+.012],[x-.018,y+.008]],M.l,.017);M.auf('vorn',0xf28a1c,[[.895,.700],[.945,.722],[.950,.700],[.905,.645],[.885,.640]],M.l,.017);
   // schmales Band mit zwei Schlitzen, Emblemfläche auf der Haubenspitze
   M.auf('vorn',0x15171a,[[0,.603],[.30,.605],[.44,.622],[.45,.592],[.30,.583],[0,.581]]);M.linie('vorn',0xa8adb3,.003,[[.10,.594],[.30,.596],[.42,.606]],M.t,.016);M.auf('vorn',0xe9edf0,[[0,.650],[.03,.647],[.052,.632],[.03,.617],[0,.614]],M.t,.016);M.auf('vorn',0x23262a,[[0,.641],[.018,.639],[.030,.632],[.018,.625],[0,.623]],M.t,.020);
   // sehr großer unterer Grill, dessen Waben seitlich in Schuppen auslaufen
   const F=[[-.52,.485],[.52,.485],[.60,.44],[.78,.20],[.70,.14],[-.70,.14],[-.78,.20],[-.60,.44]];M.auf('vorn',0x0a0b0d,[[0,.485],[.50,.485],[.57,.44],[.64,.20],[.60,.14],[0,.14]]);W(F,.056,0x6d737b);
   for(let i=0;i<4;i++)for(let j=0;j<3-(i>2);j++){const x=.645+i*.030+j*.008,y=.40-i*.055-j*.042;if(x<.80&&y>.16)M.auf('vorn',0x17191c,[[x-.014,y],[x,y+.013],[x+.020,y+.010],[x+.026,y-.005],[x+.008,y-.014]])}
   M.auf('vorn',0x0a0b0c,[[0,.405],[.36,.405],[.36,.165],[0,.165]],M.t,.020);M.auf('vorn',0x1c2024,[[0,.385],[.335,.385],[.335,.185],[0,.185]],M.t,.025);M.linie('vorn',0x3f454b,.005,[[0,.405],[.36,.405],[.36,.165],[0,.165]],M.t,.024);for(let i=0;i<5;i++)M.linie('vorn',0x31363c,.0022,[[0,.215+i*.036],[.33,.215+i*.036]],M.t,.028);
   for(const y of [.225,.345])for(const s of [-1,1]){const g=new THREE.CircleGeometry(.045,16);g.rotateY(Math.PI);g.translate(s*.465,y,M.V(s*.465,y)-.024);M.t.geo(g,0x050607);const q=new THREE.TorusGeometry(.045,.005,5,18);q.translate(s*.465,y,M.V(s*.465,y)-.024);M.t.geo(q,0x2c3035)}
   // Schlitze an der Bugecke
   M.auf('vorn',0x0a0b0d,[[.80,.475],[.88,.47],[.955,.33],[.975,.17],[.93,.17],[.905,.30]]);for(let i=0;i<4;i++)M.linie('vorn',0x777d84,.004,[[.85+i*.026,.43-i*.06],[.905+i*.018,.405-i*.06]])},
  heck(M){M.auf('hinten',0x15171a,[[0,.852],[.44,.852],[.92,.868],[.94,.80],[.90,.745],[.46,.735],[0,.775]]);
   // C-förmige Leuchten: roter Rand, heller Kern
   M.linie('hinten',0xf02a22,.010,[[.43,.832],[.62,.838],[.895,.850],[.915,.80],[.885,.762],[.62,.752],[.45,.755]],M.l,.020);M.auf('hinten',0xb9bdb6,[[.50,.815],[.68,.822],[.74,.79],[.80,.770],[.62,.768],[.52,.772]],M.t,.018);M.auf('hinten',0xa81c18,[[.70,.828],[.885,.836],[.90,.80],[.88,.775],[.82,.772],[.76,.79]],M.l,.017);
   M.box(-.25,.875);M.auf('hinten',0xe9edf0,[[0,.895],[.03,.892],[.05,.875],[.03,.858],[0,.855]],M.t,.016);
   // trapezförmige Vertiefung und Sicke über dem Stoßfänger
   M.linie('hinten',0x1c1f23,.005,[[0,.60],[.50,.60],[.52,.615],[.42,.735]]);M.linie('hinten',0x2a2e33,.004,[[.52,.60],[.94,.63]]);M.auf('hinten',0x101214,[[0,.255],[.90,.275],[.92,.20],[0,.20]])}},
 Dodge:{titel:'Dodge Charger SRT',schrift:'CHARGER',vorn:[.20,.02],hinten:[.12,-.04],felge:'#1f2125',nabe:'#c8392c',reifen:'#ded32a',
  f:[[-2.46,.625],[-2.25,.735],[-1.85,.83],[-1.42,.872],[-.9,.862],[-.2,.845],[.5,.87],[1.0,.925],[1.374,.955],[1.8,.955],[2.36,.93]],d:[[-2.46,.615],[-2.25,.705],[-1.85,.79],[-1.42,.845],[-.95,.895],[0,.87],[.9,.91],[1.6,.96],[2.36,.965]],
  r:[[-1.06,.90],[-.94,.945],[-.60,1.10],[-.30,1.215],[0,1.268],[.32,1.28],[.70,1.262],[1.14,1.185],[1.7,1.05],[2.12,.965]],he:2.12,
  bug(M,W){// schmales Band: Wabengrill zwischen flachen Leuchten
   M.auf('vorn',0x08090a,[[0,.590],[.80,.592],[.84,.582],[.835,.532],[.80,.515],[0,.512]]);W([[-.55,.585],[.55,.585],[.55,.517],[-.55,.517]],.036,0x5b6168);M.linie('vorn',0x2a2e33,.005,[[0,.593],[.80,.595],[.845,.582],[.838,.530],[.80,.512],[0,.509]]);
   M.auf('vorn',0x7d868e,[[.575,.578],[.80,.582],[.825,.572],[.818,.535],[.60,.530]],M.t,.014);for(let i=0;i<5;i++){const x=.590+i*.045;M.auf('vorn',0xf6fbff,[[x,.541],[x+.034,.542],[x+.038,.566],[x+.006,.565]],M.l,.018)}M.linie('vorn',0xf6fbff,.0035,[[.58,.574],[.815,.576]],M.l,.018);
   M.auf('vorn',0xc9ced3,[[0,.588],[.012,.572],[.036,.524],[.022,.520],[0,.532]],M.t,.020);
   // große Öffnung unter einem umgedrehten U in Wagenfarbe, darin Kühler und seitliche Waben
   M.auf('vorn',0x0a0b0d,[[0,.462],[.44,.462],[.505,.435],[.575,.30],[.615,.115],[0,.115]]);M.linie('vorn',0x3a3f45,.005,[[0,.452],[.43,.452]],M.t,.018);W([[.385,.285],[.555,.300],[.600,.130],[.395,.125]],.044,0x5b6168,1);
   M.auf('vorn',0x050607,[[0,.325],[.355,.325],[.355,.135],[0,.135]],M.t,.016);M.linie('vorn',0x3f454b,.007,[[0,.330],[.365,.330],[.355,.130],[0,.130]],M.t,.018);for(let i=0;i<4;i++)M.linie('vorn',0x24282c,.0022,[[0,.17+i*.036],[.34,.17+i*.036]],M.t,.020);M.linie('vorn',0x1c1f23,.004,[[.44,.452],[.40,.36],[.385,.325]]);
   // dunkle Felder außen neben den roten Stegen
   M.auf('vorn',0x0a0b0d,[[.665,.478],[.845,.490],[.850,.165],[.715,.160],[.715,.30]]);M.linie('vorn',0x2f3439,.004,[[.70,.40],[.835,.41],[.80,.33]],M.t,.014);
   const z=M.F(0,.12);M.t.kiste(0x101214,-.045,.045,.095,.150,z-.045,z+.02)},
  heck(M){// umlaufendes Leuchtenband
   M.auf('hinten',0x08090a,[[0,.878],[.86,.882],[.925,.855],[.935,.76],[.89,.705],[.80,.690],[0,.690]]);const R=[[0,.858],[.82,.862],[.892,.845],[.902,.775],[.87,.727],[.79,.712],[0,.712]];M.linie('hinten',0xff2a20,.011,R,M.l,.018);M.linie('hinten',0x5e1210,.004,R.map(([x,y])=>[x*.965,.785+(y-.785)*.70]),M.t,.016);
   M.auf('hinten',0xe01f1a,[[0,.815],[.036,.755],[.021,.755],[0,.776]],M.l,.020);M.box(-.30,.64);
   M.auf('hinten',0x131518,[[0,.36],[.70,.36],[.93,.42],[.94,.28],[.80,.20],[0,.20]]);M.auf('hinten',0xd8281f,[[.62,.335],[.86,.36],[.85,.33],[.62,.305]],M.l,.018)}},
 Chevrolet:{titel:'Chevrolet Camaro ZL1',schrift:'CAMARO',vorn:[.30,.09],hinten:[.13,-.02],felge:'#1f2125',nabe:'#c8392c',reifen:'#ded32a',lz:-.20,
  r:[[-1.06,.90],[-.94,.945],[-.60,1.10],[-.30,1.215],[0,1.268],[.30,1.28],[.62,1.258],[1.0,1.18],[1.45,1.06],[1.82,.965]],he:1.82,
  bug(M,W){// schmales oberes Band mit Wabenlinien zwischen den schrägen Scheinwerfern
   M.auf('vorn',0x0b0c0e,[[0,.578],[.46,.580],[.50,.525],[0,.515]]);W([[-.46,.575],[.46,.575],[.48,.525],[-.48,.525]],.075,0x6a7078);M.linie('vorn',0x2a2e33,.005,[[0,.581],[.46,.583]]);
   M.auf('vorn',0x08090a,[[.45,.585],[.60,.612],[.80,.655],[.945,.690],[.950,.655],[.900,.600],[.78,.548],[.62,.525],[.47,.520]]);
   M.linie('vorn',0xf6fbff,.0085,[[.50,.532],[.62,.538],[.775,.562],[.885,.608],[.930,.660]],M.l,.018);M.linie('vorn',0x8c949b,.003,[[.60,.606],[.80,.648],[.93,.681]],M.t,.014);
   M.auf('vorn',0xe8e2c8,[[.545,.592],[.665,.614],[.690,.566],[.560,.552]],M.l,.014);for(let i=0;i<4;i++)M.linie('vorn',0x3a3f45,.002,[[.572+i*.030,.590+i*.005],[.582+i*.030,.556+i*.003]],M.t,.017);
   for(const s of [-1,1])for(const [q,f,v] of [[.034,0x9aa6b0,.018],[.024,0x4c86d8,.021],[.011,0xf4faff,.024]]){const g=new THREE.CircleGeometry(q,16);g.rotateY(Math.PI);g.translate(s*.800,.612,M.V(s*.800,.612)-v);(f===0xf4faff?M.l:M.t).geo(g,f)}
   // Emblemfläche in der Bandmitte, bewusst ohne Markenzeichen
   M.auf('vorn',0xc3c9ce,[[0,.562],[.075,.562],[.062,.535],[0,.535]],M.t,.022);
   // großer unterer Grill mit Waben, darin Kühleröffnung und je ein rundes Loch
   const F=[[0,.452],[.48,.452],[.565,.405],[.555,.25],[.515,.115],[0,.115]];M.auf('vorn',0x0c0d0f,F);W([[0,.445],[.47,.445],[.553,.400],[.545,.25],[.505,.125],[0,.125]],.115,0x767d85,1);M.linie('vorn',0x3a3f45,.007,F);
   M.auf('vorn',0x050607,[[0,.300],[.315,.300],[.315,.130],[0,.130]],M.t,.022);M.linie('vorn',0x3f454b,.005,[[0,.302],[.317,.302],[.317,.128],[0,.128]],M.t,.024);for(let i=0;i<5;i++)M.linie('vorn',0x2a2e33,.0022,[[0,.158+i*.028],[.31,.158+i*.028]],M.t,.026);
   for(const y of [.200,.325])for(const s of [-1,1]){const x=s*.435,g=new THREE.CircleGeometry(.040,16);g.rotateY(Math.PI);g.translate(x,y,M.V(x,y)-.024);M.t.geo(g,0x040506);const q=new THREE.TorusGeometry(.040,.004,5,18);q.translate(x,y,M.V(x,y)-.024);M.t.geo(q,0x30353a)}
   // seitliche Einlässe mit Steg und senkrechter Lichtleiste
   const E=[[.655,.330],[.80,.372],[.925,.385],[.945,.150],[.640,.135]];M.auf('vorn',0x0a0b0d,E);M.linie('vorn',0x2f3439,.006,[...E,E[0]]);M.linie('vorn',0xe9eef2,.006,[[.905,.370],[.922,.175]],M.l,.018);M.linie('vorn',0x8c949b,.0045,[[.800,.360],[.755,.150]],M.t,.016);W([[.665,.300],[.735,.320],[.725,.155],[.655,.150]],.028,0x3f454b,1);
   const z=M.F(0,.11);M.t.kiste(0x101214,-.040,.040,.085,.145,z-.050,z+.02);
   // erhabene Haubenkuppel mit Pfeilspitze nach vorn
   const A=[[.47,-1.03],[.46,-1.30],[.36,-1.44],[.18,-1.60],[0,-1.63]],I=[[.40,-1.03],[.39,-1.27],[.31,-1.38],[.15,-1.51],[0,-1.535]],aus=[];for(const s of [-1,1])for(let i=0;i<4;i++){const P=(q,h)=>[s*q[0],M.Y(s*q[0],q[1])+h,q[1]],a=P(A[i],.003),b=P(A[i+1],.003),c=P(I[i+1],.036),d=P(I[i],.036);aus.push(...(s>0?[a,b,c,a,c,d]:[a,c,b,a,d,c]).flat())}
   const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(aus,3));g.computeVertexNormals();M.haube=new Teile().geo(g,0xffffff);M.auf('oben',0xffffff,[...I,[0,-1.03]],M.haube,.036)},
  heck(M){// je zwei abgerundete Leuchten mit rotem Rand in schwarzer Fassung
   M.auf('hinten',0x08090a,[[.325,.800],[.365,.852],[.59,.852],[.64,.862],[.825,.868],[.868,.810],[.845,.745],[.64,.742],[.59,.732],[.365,.732]]);
   for(const [x,y,b,h] of [[.738,.806,.106,.050],[.472,.793,.106,.047]]){const R=(k,q=0)=>[[-.70,1],[.70,1],[.93,.62],[1,0],[.93,-.62],[.70,-1],[-.70,-1],[-.93,-.62],[-1,0],[-.93,.62]].map(([u,v])=>[x+u*(b-k)+q,y+v*(h-k)]),r=R(0);M.linie('hinten',0xff2a20,.0095,[...r,r[0]],M.l,.020);M.auf('hinten',0x3a3f44,R(.014),M.t,.017);M.auf('hinten',0xdfe5ea,[[x-b*.80,y+.007],[x+b*.80,y+.007],[x+b*.80,y-.006],[x-b*.80,y-.006]],M.l,.020)}
   M.box(-.265,.825);M.auf('hinten',0xc3c9ce,[[0,.848],[.105,.848],[.088,.815],[0,.815]],M.t,.016);
   // Abrisskante unter den Leuchten, dunkler unterer Stoßfänger
   M.linie('hinten',0x15171a,.007,[[0,.560],[.70,.566],[.87,.572]]);M.linie('hinten',0x34383d,.004,[[0,.468],[.70,.470],[.86,.480]]);
   M.auf('hinten',0x1a1c1f,[[0,.285],[.94,.310],[.945,.21],[.80,.19],[0,.19]])}}};
// Rad mit zehn Doppelspeichen, Zentralverschluss und gebogener Reifenschrift
function radNC(n,extra){const id='nc'+n+(extra?JSON.stringify(extra):'');if(radbild[id])return radbild[id];const o={...NC[n],...extra},c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d'),K=(f,r)=>{g.fillStyle=f;g.beginPath();g.arc(256,256,r,0,7);g.fill()},B=(f,r,b,a=0,e=7)=>{g.strokeStyle=f;g.lineWidth=b;g.beginPath();g.arc(256,256,r,a,e);g.stroke()},R=184,P=(q,w)=>[256+q*Math.cos(w),256+q*Math.sin(w)];
 g.fillStyle='#17181a';g.fillRect(0,0,512,512);K('#1a1b1d',254);B('#2b2c30',246,2);B('#2b2c30',R+8,3);
 K('#070809',R);K('#2c2e31',R*.74);for(let i=0;i<54;i++){g.fillStyle='#141517';g.beginPath();g.arc(...P(R*(.54+.15*(i%3)/2),i/54*6.2832),3.2,0,7);g.fill()}K('#0c0d0e',R*.44);B('#4a4e54',R*.62,R*.24,-.5,.5);
 const st=(w0,w1,r0,r1,b0,b1)=>{const e=[P(r0,w0-b0/r0),P(r1,w1-b1/r1),P(r1,w1+b1/r1),P(r0,w0+b0/r0)];g.fillStyle=o.felge;g.beginPath();e.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.closePath();g.fill();g.strokeStyle='rgba(255,255,255,.42)';g.lineWidth=2.2;g.beginPath();g.moveTo(...e[0]);g.lineTo(...e[1]);g.stroke()};
 for(let i=0;i<10;i++){const w=i/10*6.2832;st(w,w,R*.18,R*.50,9,6.5);st(w-.01,w-.17,R*.46,R-6,5,5.5);st(w+.01,w+.17,R*.46,R-6,5,5.5)}
 B(o.felge,R-7,13);B('rgba(255,255,255,.5)',R-1,2.5);B('rgba(0,0,0,.55)',R-15,2);K(o.felge,R*.24);K('#0c0d0e',R*.17);K(o.nabe,R*.13);K('#0c0d0e',R*.055);
 g.fillStyle=o.reifen;g.font='900 40px "Arial Black",Arial,sans-serif';g.textAlign='center';g.textBaseline='middle';for(const [T,m] of [['GOODYEAR',-Math.PI/2],['EAGLE',Math.PI/2]])[...T].forEach((b,i)=>{const w=m+(i-(T.length-1)/2)*.158;g.save();g.translate(...P(221,w));g.rotate(w+Math.PI/2);g.fillText(b,0,0);g.restore()});
 const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=4;return radbild[id]=ablegen(t)}
const nbau={};
function ncform(n){if(nbau[n])return nbau[n];const c={...NG,...NC[n]},X=gtform(c),S=0x101214,t=new Teile(),l=new Teile(),L=new Lack(100),gr=[NZ[0]-RH,NZ[1]+RH,c.ws[1],c.ws[0]+.02,X.d(c.ws[0])+.05],e=c.e;X.bug=(x,y)=>X.vz(x,y)-c.a;
 const M=malhilfe(X,c,L,t,l),drin=(p,x,y)=>{let r=false;for(let i=0,j=p.length-1;i<p.length;j=i++){const [a,b]=p[i],[u,v]=p[j];if((b>y)!==(v>y)&&x<(u-a)*(y-b)/(v-b)+a)r=!r}return r};
 // Wabengitter als flache Bänder; um: Umriss gilt für eine Seite und wird gespiegelt
 const W=(p,b,f,um)=>{const x0=Math.min(...p.map(q=>q[0])),x1=Math.max(...p.map(q=>q[0])),y0=Math.min(...p.map(q=>q[1])),y1=Math.max(...p.map(q=>q[1])),h=b*.62,aus=[],band=(A,B)=>{if(!drin(p,...A)||!drin(p,...B))return;const dx=B[0]-A[0],dy=B[1]-A[1],q=.0026/Math.hypot(dx,dy),nx=-dy*q,ny=dx*q,E=[[A[0]+nx,A[1]+ny],[B[0]+nx,B[1]+ny],[B[0]-nx,B[1]-ny],[A[0]-nx,A[1]-ny]];for(const s of um?[1,-1]:[1])for(const i of [0,1,2,0,2,3]){const [x,y]=E[i];aus.push(s*x,y,M.V(s*x,y)-.017)}};
  for(let j=0,y=y0;y<y1+h;y+=h*.75,j++)for(let x=Math.floor(x0/b)*b+(j%2?b/2:0);x<x1+b;x+=b){const o=[x,y+h/2],l=[x-b/2,y+h/4],u=[x-b/2,y-h/4],r=[x+b/2,y+h/4];band(o,l);band(l,u);band(o,r)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(aus,3));g.computeVertexNormals();t.geo(g,f)};
 M.box=(x,y)=>{const z=M.H(x,y);t.kiste(0x15181b,x-.055,x+.055,y-.035,y+.035,z-.02,z+.022).kiste(0x15181b,x-.075,x+.075,y+.030,y+.042,z-.02,z+.030);const g=new THREE.CircleGeometry(.018,12);g.translate(x,y-.005,z+.0235);t.geo(g,0x3c4a58)};
 c.bug(M,W);c.heck(M);
 // Splitter mit hochgezogenen Ecken, Schweller mit Auspuff und Schlitzen auf beiden Seiten
 const xs=stufen(-1,1,18),zv=NZ[0]-RH-.03;M.brett(S,[...xs.map(x=>[x*.985,X.vz(x*.95,.12)-.070+.030*Math.abs(x)]),[.99,zv],[-.99,zv]],.062,.020);M.brett(0x1b1d20,[...xs.map(x=>[x*.96,X.vz(x*.93,.12)-.03]),[.96,zv],[-.96,zv]],.082,.068);
 for(const s of [-1,1]){M.brett(S,[[s*.90,X.vz(.93,.2)-.02],[s*1.0,X.vz(.97,.2)+.05],[s*1.01,zv+.02],[s*.93,zv+.02]],.20,.010);if(c.kantegelb)t.stab(0xcfe01e,[s*1.002,.072,X.vz(.97,.12)-.035],[s*1.002,.072,zv],.009);
  t.kiste(S,s*.965-.030,s*.965+.030,.075,.205,-1.0,.955);t.platte(S,s*1.0,.010,[[-1.0,.06],[-1.0,.10],[.95,.10],[.95,.06]]);
  const o=(z,y,b,h,f,v)=>{const g=new THREE.CylinderGeometry(1,1,.02,18);g.rotateZ(Math.PI/2);g.scale(1,h,b);g.translate(s*(.996+v),y,z);t.geo(g,f)};o(-.28,.142,.105,.046,0x4a4e54,0);o(-.28,.142,.080,.034,0x8d7a68,.004);o(-.28,.142,.062,.026,0x050506,.008);
  for(const z of [-.58,-.52,-.46,.20,.26,.32,.38,.44])t.kiste(0x000000,s*.992,s*1.0,.118,.170,z-.017,z+.017);t.kiste(0x1fb06a,s*.996-.002,s*.996+.002,.10,.13,.02,.035);
  // Dachkantenleisten, Dachklappen, Haubennadeln
  const kx=z=>.44+.06*Math.max(0,Math.min(1,(.9-z)/.9));for(let i=0;i<8;i++){const z=-.10+i*.20;if(z+.2<c.he-.1){const a=[s*kx(z),M.Y(s*kx(z),z)+.012,z],b=[s*kx(z+.2),M.Y(s*kx(z+.2),z+.2)+.012,z+.2];t.stab(S,a,b,.014)}}
  M.linie('oben',0x2a2e33,.003,[[s*.10,.36],[s*.38,.36],[s*.38,.72],[s*.10,.72],[s*.10,.36]].map(q=>[Math.abs(q[0]),q[1]]),t,.004);
  for(const x of [.24,.62]){const z=-2.075+.02*x,y=M.Y(s*x,z);t.kiste(0x14161a,s*x-.022,s*x+.022,y,y+.014,z-.014,z+.014);t.stab(0xaab0b6,[s*x-.03,y+.014,z],[s*x+.03,y+.014,z+.02],.004)}
  for(const x of [.30,.60]){const y=M.Y(s*x,2.20);t.kiste(0x14161a,s*x-.018,s*x+.018,y,y+.010,2.19,2.215)}
  // Haubenentlüftung: schwarze Öffnung mit Lamellen
  const lz=c.lz||0;if(!M.haube)M.haube=new Teile();for(let i=0;i<9;i++){const z=-1.555+lz+i*.042,x=.478+i*.0078,y=M.Y(s*x,z);M.haube.kiste(0xffffff,s*x-.070,s*x+.070,y+.003,y+.009,z-.014,z+.022,.22)}}
 // Tankstutzen links hinten, Abschlepphaken, Dachhutze, Kamera, Antennen
 {const y=.80,z=1.885,x=M.seite(-1,z,y);for(const [r,f,v] of [[.088,0x15181b,0],[.066,0x2f5a8c,.004],[.044,0x0b0c0e,.008],[.020,0x9aa0a6,.012]]){const g=new THREE.CylinderGeometry(r,r,.014,20);g.rotateZ(Math.PI/2);g.translate(x-v,y,z);t.geo(g,f)}}
 {const y=M.Y(.0,-.06);t.kiste(S,-.075,.075,y-.01,y+.042,-.10,.05);t.kiste(0x2c3035,-.060,.060,y+.005,y+.034,-.103,-.10);const q=M.Y(.0,.50);t.kiste(S,-.028,.028,q-.01,q+.055,.48,.55);t.stab(S,[-.14,M.Y(-.14,.30),.30],[-.14,M.Y(-.14,.30)+.20,.33],.0035);t.stab(0xc9a13a,[.16,M.Y(.16,.22),.22],[.16,M.Y(.16,.22)+.07,.22],.006)}
 // Heckscheibe mit fünf Längsstreben, Scheibenwischer gibt es am Oval nicht
 for(const x of [-.36,-.18,0,.18,.36])for(let i=0;i<5;i++){const z0=.98+i*(c.he-1.16)/5,z1=z0+(c.he-1.16)/5,k=1-(z0-.98)*.10;t.stab(S,[x*k,M.Y(x*k,z0)+.006,z0],[x*(k-.02),M.Y(x*(k-.02),z1)+.006,z1],.009)}
 // Spoiler: gebogene Leiste mit Schraubenreihe
 const sp=[],um=x=>X.hz(x,.94),y0=M.Y(0,e-.10)-.012,sq=x=>{const y=y0-.045*x*x,z=um(x)-.075;return[[x,y-.06,z],[x,y+.085,z+.040],[x,y+.085,z+.052],[x,y-.06,z+.016]]};
 for(let i=0;i<16;i++){const A=sq(-.84+i*.105),B=sq(-.735+i*.105);for(let j=0;j<4;j++){const k=(j+1)%4;sp.push(...A[j],...B[k],...B[j],...A[j],...A[k],...B[k])}}for(const x of [-.84,.84]){const E=sq(x);sp.push(...E[0],...E[1],...E[2],...E[0],...E[2],...E[3])}for(let i=0;i<8;i++){const E=sq(-.77+i*.22);t.kiste(0x0c0d0e,E[0][0]-.006,E[0][0]+.006,E[0][1]+.070,E[0][1]+.082,E[3][2]+.018,E[3][2]+.030)}
 const sg=new THREE.BufferGeometry();sg.setAttribute('position',new THREE.Float32BufferAttribute(sp,3));sg.computeVertexNormals();if(n!=='Ford')t.geo(sg,S);else{const u=[];for(let i=0;i<sp.length;i+=3){const [a,b]=L.px('oben',2.30,sp[i]);u.push(a/L.b,1-b/L.h)}sg.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));sg.fertig=true}
 // Diffusor mit nach unten ragenden Finnen
 M.brett(S,[[-.80,e-.55],[.80,e-.55],...stufen(.80,-.80,8).map(x=>[x,X.hz(x,.24)+.03])],.215,.016);for(const s of [-1,1])for(const x of [.34,.52,.70])t.platte(S,s*x,.010,[[e-.42,.10],[e-.05,.075],[X.hz(x,.2)+.17,.085],[X.hz(x,.2)+.12,.225],[e-.42,.225]]);t.kiste(0x2a2d31,-.30,.30,.17,.215,e-.10,X.hz(0,.2)+.06);t.kiste(0xd8202a,-.02,.02,.15,.18,X.hz(0,.2)+.04,X.hz(0,.2)+.09);
 l.kiste(0xff2a20,-.06,.06,.225,.25,X.hz(0,.24)+.0,X.hz(0,.24)+.022);
 // durchsichtige Flosse an der linken Kante der Heckscheibe und klarer Aufsatz auf dem Spoiler
 const fl=new Teile();{const z0=.85,z1=c.he+.18,p=[];for(let i=0;i<=8;i++){const z=z0+(z1-z0)*i/8;p.push([z,M.Y(-.47,z)-.01])}for(let i=0;i<14;i++){const A=sq(-.86+i*.123),B=sq(-.737+i*.123),g=new THREE.BufferGeometry(),h=.075;g.setAttribute('position',new THREE.Float32BufferAttribute([...A[1],...B[1],B[1][0],B[1][1]+h,B[1][2]+.03,...A[1],B[1][0],B[1][1]+h,B[1][2]+.03,A[1][0],A[1][1]+h,A[1][2]+.03],3));g.computeVertexNormals();fl.geo(g,0xffffff)}fl.platte(0xffffff,-.47,.005,[...p,[z1,M.Y(-.47,z1)+.13],[z1-.45,M.Y(-.47,z1-.45)+.075]])}
 if(M.haube){const h=M.haube.netz(null).geometry,q=h.attributes.position,u=[];for(let i=0;i<q.count;i++){const [a,b]=L.px('oben',q.getZ(i),q.getX(i));u.push(a/L.b,1-b/L.h)}h.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));h.fertig=true;X.haube=h}
 const koerper=[X.rumpf,X.kanzel,...(n==='Ford'?[sg]:[]),...(X.haube?[X.haube]:[])].map(g=>g.fertig?g:bemalen(g,L,gr)),G=(q)=>q.netz(null).geometry,grob=gtform({...c,rund:0}),gg=[grob.rumpf,grob.kanzel].map(g=>bemalen(g,L,gr));
 const far=new Teile();far.kiste(S,-.97,.97,.07,.20,-1.0,.95).kiste(S,-.80,.80,.95,1.05,2.26,2.30,.3).kiste(S,-.96,.96,.06,.12,-2.50,-2.05);
 L.c.width=L.c.height=1;return nbau[n]={c,X,koerper,teile:G(t),licht:G(l),flosse:G(fl),grob:gg,fern:G(far)}}
// Lackierungen: Muster in Metern, je Wagen mit eigenen Farben. P malt auf beide Hälften von Haube, Front und Heck
const MUSTER={
 welle(L,P,f,g){L.flaeche('seiten',f,[[-2.65,.42],[-1.9,.62],[-1.0,.58],[-.2,.40],[.8,.38],[1.7,.66],[2.65,.92],[2.65,0],[-2.65,0]]);L.strich('seiten',g,.035,[[-2.65,.45],[-1.9,.65],[-1.0,.61],[-.2,.43],[.8,.41],[1.7,.69],[2.65,.95]]);P('oben',f,[[-2.65,.55],[-2.0,.40],[-1.2,.52],[-1.0,.80],[-2.65,1.05]]);P('hinten',f,[[0,.62],[1.05,.95],[1.05,0],[0,0]])},
 keil(L,P,f,g){L.flaeche('seiten',f,[[-2.65,1.35],[-.95,1.35],[-1.75,0],[-2.65,0]]);L.strich('seiten',g,.07,[[-.88,1.35],[-1.68,0]]);L.flaeche('seiten',f,[[2.65,1.35],[1.25,1.35],[.55,0],[2.65,0]]);L.strich('seiten',g,.07,[[1.18,1.35],[.48,0]]);P('oben',f,[[-2.65,0],[-1.05,0],[-1.25,1.05],[-2.65,1.05]]);P('oben',f,[[1.2,0],[2.65,0],[2.65,1.05],[1.35,1.05]]);P('vorn',f,[[0,1.35],[1.05,1.35],[1.05,0],[0,0]]);P('hinten',f,[[0,1.35],[1.05,1.35],[1.05,0],[0,0]])},
 zacken(L,P,f,g){const p=[];for(let i=0;i<=22;i++)p.push([-2.65+i*.241,.40+(i%2?.16:0)+Math.max(0,i-13)*.045]);L.flaeche('seiten',f,[...p,[2.65,0],[-2.65,0]]);L.strich('seiten',g,.028,p.map(([z,y])=>[z,y+.05]));P('oben',f,[[-2.65,0],[-2.65,.30],[-1.9,.14],[-1.9,0]]);for(let i=0;i<3;i++)P('oben',g,[[-1.8+i*.22,0],[-1.92+i*.22,.24],[-1.84+i*.22,.24],[-1.72+i*.22,0]]);P('hinten',f,[[0,.70],[1.05,.80],[1.05,0],[0,0]])},
 streifen(L,P,f,g){for(const [a,b] of [[.06,.24],[.28,.32]])P('oben',f,[[-2.65,a],[2.65,a],[2.65,b],[-2.65,b]]);P('vorn',f,[[.06,1.35],[.24,1.35],[.24,.4],[.06,.4]]);P('hinten',f,[[.06,1.35],[.24,1.35],[.24,.2],[.06,.2]]);L.flaeche('seiten',f,[[-2.65,.36],[2.65,.36],[2.65,.24],[-2.65,.24]]);L.strich('seiten',g,.022,[[-2.65,.40],[2.65,.40]])},
 zwei(L,P,f,g){L.flaeche('seiten',f,[[-2.65,.56],[-.95,.50],[2.65,.70],[2.65,0],[-2.65,0]]);L.strich('seiten',g,.045,[[-2.65,.585],[-.95,.525],[2.65,.725]]);P('vorn',f,[[0,.56],[1.05,.56],[1.05,0],[0,0]]);P('hinten',f,[[0,.68],[1.05,.70],[1.05,0],[0,0]]);P('oben',g,[[-.05,.10],[.95,.10],[.95,.16],[-.05,.16]])},
 karo(L,P,f,g){for(let i=0;i<16;i++)for(let j=0;j<11;j++)if((i+j)%2&&i*.11+j*.02>.10+(j%3)*.10)L.flaeche('seiten',f,[[.70+i*.125,j*.125],[.825+i*.125,j*.125],[.825+i*.125,j*.125+.125],[.70+i*.125,j*.125+.125]]);for(let i=0;i<8;i++)for(let j=0;j<8;j++)if((i+j)%2)L.flaeche('oben',f,[[-2.46+i*.125,-.5+j*.125],[-2.335+i*.125,-.5+j*.125],[-2.335+i*.125,-.375+j*.125],[-2.46+i*.125,-.375+j*.125]]);for(let i=0;i<17;i++)for(let j=0;j<11;j++)if((i+j)%2)L.flaeche('hinten',f,[[-1.06+i*.125,j*.125],[-.935+i*.125,j*.125],[-.935+i*.125,j*.125+.125],[-1.06+i*.125,j*.125+.125]]);L.strich('seiten',g,.05,[[-2.65,.26],[2.65,.30]])},
 blitz(L,P,f,g){const p=[[-2.65,.86],[-1.2,.62],[-1.3,.46],[.35,.60],[.20,.42],[2.65,.92],[2.65,.62],[.75,.24],[.90,.40],[-.75,.24],[-.62,.38],[-2.65,.52]];L.flaeche('seiten',f,p);L.strich('seiten',g,.022,[...p,p[0]]);P('oben',f,[[-2.65,.02],[-1.7,.30],[-1.85,.36],[-1.0,.62],[-1.95,.52],[-1.8,.44],[-2.65,.30]]);P('hinten',f,[[0,.40],[1.05,.62],[1.05,.40],[0,.18]])},
 splitter(L,P,f,g){let z=7;const q=()=>(z=z*16807%2147483647)/2147483647;for(let i=0;i<46;i++){const x=-2.5+q()*5,y=.15+q()*.85,b=.08+q()*.32*(.35+Math.abs(x)/2.5),h=.05+q()*.20;L.flaeche('seiten',i%3?f:g,[[x,y],[x+b,y+h*.4],[x+b*1.5,y-h*.3],[x+b*.4,y-h]])}for(let i=0;i<26;i++){const x=-2.4+q()*1.3,y=q()*.9,b=.08+q()*.28,h=.05+q()*.18;P('oben',i%3?f:g,[[x,y],[x+b,y+h*.4],[x+b*1.4,y-h*.3],[x+b*.4,y-h]])}for(let i=0;i<16;i++){const x=q(),y=.3+q()*.6,b=.06+q()*.2;P('hinten',i%3?f:g,[[x,y],[x+b,y+.04],[x+b*.4,y-.10]])}},
 verlauf(L,P,f,g){const v=(a,x0,x1,q)=>L.innen(a,e=>{const G=L.g,[u]=L.px(e,x0,q),[w]=L.px(e,x1,q),k=G.createLinearGradient(u,0,w,0),r=L.feld(e);k.addColorStop(0,f+'00');k.addColorStop(1,f);G.fillStyle=k;G.fillRect(...r)});v('seiten',-.6,1.7,.5);v('oben',-.6,1.7,0);P('hinten',f,[[0,1.35],[1.05,1.35],[1.05,0],[0,0]]);for(let i=0;i<7;i++)L.strich('seiten',g,.012+.004*i,[[-2.65,.30+i*.055],[-1.75+i*.13,.30+i*.055]]);for(let i=0;i<5;i++)P('oben',g,[[-2.65,.08+i*.14],[-1.5-i*.12,.08+i*.14],[-1.5-i*.12,.10+i*.14],[-2.65,.10+i*.14]])},
 flammen(L,P,f,g){const F=(d,h)=>[[-2.65,.98+d],[-1.9,.92+d],[-1.0,.86+d],[-1.5,.76],[-.35,.74+d],[-1.05,.60],[.25,.54+d],[-.75,.42],[.95,.36+d],[-.4,.26],[-2.65,.16]];L.flaeche('seiten',g,F(.03));L.flaeche('seiten',f,F(0).map(([x,y])=>[x-.07,y-.012]));const H=[[-2.65,0],[-1.15,.05],[-1.75,.16],[-1.05,.30],[-1.8,.42],[-1.15,.60],[-2.0,.70],[-1.5,.90],[-2.65,1.05]];P('oben',g,H);P('oben',f,H.map(([x,y])=>[x-.08,y]));P('vorn',f,[[0,1.35],[1.05,1.35],[1.05,.45],[0,.45]])},
 waben(L,P,f,g){const h=(a,x,y,r,c)=>L.flaeche(a,c,[0,1,2,3,4,5].map(i=>[x+r*Math.cos(i*1.0472),y+r*Math.sin(i*1.0472)]));for(let i=0;i<22;i++)for(let j=0;j<8;j++){const x=-2.55+i*.24,y=.10+j*.139+(i%2)*.07,k=Math.min(1,Math.abs(x-.05)/2.1);if(k>.32)h('seiten',x,y,.078*k,(i*5+j*3)%7?f:g)}for(let i=0;i<7;i++)for(let j=-5;j<6;j++){const x=-2.45+i*.24,y=j*.139+(i%2)*.07;h('oben',x,y,.078*(1-i*.11),(i*5+j*3)%7?f:g)}for(let i=-4;i<5;i++)for(let j=0;j<7;j++)h('hinten',i*.24,.12+j*.139+(i%2?.07:0),.074,(i*5+j*3)%7?f:g)},
 bogen(L,P,f,g){for(const [r,c] of [[1.02,f],[.80,g],[.70,f]])L.kreis('seiten',c,NZ[1],.34,r);L.flaeche('seiten',f,[[1.9,1.35],[2.65,1.35],[2.65,0],[1.9,0]]);L.strich('seiten',f,.10,[[-2.65,.50],[-1.95,.80],[-1.42,.88],[-.9,.80],[-.65,.50],[-.62,.1]]);L.strich('seiten',g,.03,[[-2.65,.42],[-1.95,.72],[-1.42,.80]]);P('oben',f,[[1.0,0],[2.65,0],[2.65,1.05],[1.2,1.05]]);P('hinten',f,[[0,1.35],[1.05,1.35],[1.05,0],[0,0]]);P('oben',f,[[-2.65,.60],[-1.1,.50],[-1.1,.62],[-2.65,.78]])},
 // Vorstellungswagen nach den Fotos
 Ford(L,P,f,g){const p=[[-1.05,.25],[0,.30],[1.0,.42],[2.0,.76],[2.65,.92]];let z=11;const q=()=>(z=z*16807%2147483647)/2147483647,
   // gebrochenes Blockmuster aus Balken und Winkeln, nur innerhalb des Umrisses u
   block=(a,u,n,c,x0,x1,y0,y1)=>{const s0=z;L.innen(a,e=>{z=s0;const G=L.g;L.weg(e,u);G.closePath();G.clip();G.strokeStyle=c;G.lineCap='butt';for(let i=0;i<n;i++){const x=x0+q()*(x1-x0),y=y0+q()*(y1-y0),w=[.35,-.9,1.9,-.35][q()*4|0],l=.05+q()*.10,b=q()<.55?.05+q()*.05:0,A=[Math.cos(w)*l,Math.sin(w)*l],B=[-Math.sin(w)*b,Math.cos(w)*b];G.lineWidth=(.016+q()*.022)*L.s;G.beginPath();[[x,y],[x+A[0],y+A[1]],...(b?[[x+A[0]+B[0],y+A[1]+B[1]]]:[])].forEach((r,j)=>{const [k,v]=L.px(e,...r);j?G.lineTo(k,v):G.moveTo(k,v)});G.stroke()}})};
  const U=[...p,[2.65,0],[-1.05,0]];L.flaeche('seiten','#1c3fd0',U);block('seiten',U,420,'#12239c',-1.1,2.5,.1,.95);L.strich('seiten','#f6f8fa',.040,p);
  P('oben',g,[[-2.65,0],[-2.65,.42],[-1.5,.40],[-.95,.46],[-.95,0]]);block('oben',[[-2.65,.42],[-1.5,.40],[-.95,.46],[-.95,-.46],[-1.5,-.40],[-2.65,-.42]],150,'#24272c',-2.45,-1.0,-.42,.42);P('vorn',g,[[0,.80],[.42,.80],[.42,.62],[0,.62]]);
  P('hinten','#1c37cc',[[0,1.35],[1.05,1.35],[1.05,0],[0,0]]);block('hinten',[[-1.05,1],[1.05,1],[1.05,.2],[-1.05,.2]],420,'#3d78ee',-1.05,1,.25,.98);
  // wehende Linien auf der Flanke, frei gezeichnet statt des Markenzeichens
  L.innen('seiten',e=>{const G=L.g,F=(...p)=>p.flatMap(r=>L.px(e,...r));G.strokeStyle='#f6f8fa';G.lineWidth=.020*L.s;G.lineJoin='round';for(const k of [0,1,2]){G.beginPath();G.moveTo(...F([.10+k*.10,.50+k*.10]));G.bezierCurveTo(...F([.40,.86-k*.03],[.62,.62+k*.05],[.95,.76+k*.02]));G.bezierCurveTo(...F([1.20,.86+k*.01],[1.45,.70+k*.05],[2.0-k*.12,.86-k*.03]));G.stroke()}})},
 Chevrolet(L,P,f,g){// blauer Wagen auf der Strecke: dunklere Haubenmitte, große dunkle Fläche auf der Flanke statt des Markenzeichens
  P('oben',f,[[-2.65,0],[-2.65,.16],[-1.55,.30],[-1.0,.44],[-1.0,0]]);P('oben',f,[[1.84,0],[2.65,0],[2.65,1.05],[1.84,.90]]);
  const p=[[-.95,.74],[.10,.80],[.30,.62],[.92,.66],[.78,.34],[.16,.31],[-.02,.24],[-.95,.23]];L.flaeche('seiten',f,p);L.strich('seiten','rgba(190,225,255,.55)',.012,[...p,p[0]]);L.strich('seiten',g,.030,[[-2.65,.30],[-1.95,.25]]);P('hinten',f,[[0,.555],[1.05,.57],[1.05,0],[0,0]])},
 Toyota(L,P,f,g){P('oben',f,[[-2.65,0],[-2.65,.36],[-1.6,.50],[-1.0,.72],[-1.0,0]]);L.flaeche('seiten',f,[[-1.05,.86],[2.3,.93],[2.3,1.35],[-1.05,1.35]]);L.strich('seiten','rgba(255,255,255,.35)',.010,[[-1.05,.86],[2.1,.93]]);P('hinten',f,[[0,1.35],[1.05,1.35],[1.05,.62],[0,.62]])},
 Dodge(L,P,f,g){const G1='#4a4d52';L.flaeche('seiten',g,[[-2.24,.30],[-2.10,.66],[-1.95,.79],[-1.0,.88],[-1.0,1.35],[1.95,1.35],[1.95,.93],[1.78,.50],[1.0,.33],[-1.05,.23],[-1.95,.21]]);
  // graue Felder mit Linien, dazwischen glatte Dreiecke
  const feld=(p,n,y0,y1)=>L.innen('seiten',e=>{const G=L.g;L.weg(e,p);G.closePath();G.clip();G.strokeStyle=G1;G.lineWidth=.011*L.s;for(let i=0;i<n;i++){const y=y0+(y1-y0)*i/(n-1),[a,b]=L.px(e,-2.6,y),[c,d]=L.px(e,2.6,y+.05);G.beginPath();G.moveTo(a,b);G.lineTo(c,d);G.stroke()}});
  feld([[-1.05,.82],[-.55,.84],[-.20,.26],[-1.05,.24]],20,.20,.86);feld([[.0,.70],[.95,.72],[1.02,.32],[.0,.28]],17,.24,.74);feld([[.80,.92],[1.80,.94],[1.80,.82],[1.2,.80]],8,.76,.92);feld([[-2.24,.62],[-1.85,.66],[-1.95,.30],[-2.24,.28]],14,.24,.70);L.flaeche('seiten',G1,[[-1.03,.80],[-.94,.80],[-.60,.27],[-.78,.26]]);L.flaeche('seiten',g,[[.10,.66],[.46,.30],[.10,.27]]);L.flaeche('seiten',G1,[[.46,.62],[.78,.31],[.46,.29]]);
  L.strich('seiten','#8d9196',.022,[[.55,.86],[.66,.62],[.62,.36],[.70,.36],[.80,.46],[1.02,.44],[1.0,.40],[.86,.36],[.74,.60],[.80,.64],[.70,.82]]);
  P('oben',g,[[-1.98,0],[-1.98,.26],[-1.62,.34],[-1.02,.40],[-1.02,0]]);P('oben',g,[[-1.02,0],[2.05,0],[2.05,1.05],[-1.02,1.05]]);P('oben',f,[[-1.02,.70],[-1.02,1.05],[-2.3,1.05],[-2.3,.86]]);P('oben',g,[[-1.02,.72],[-1.02,1.05],[-2.3,1.05],[-2.3,.88]]);
  // Pfeilzeichen auf der Haube
  L.flaeche('oben',g,[[-1.08,0],[-1.55,.62],[-1.86,.72],[-1.84,.52],[-1.66,.30],[-1.66,-.30],[-1.84,-.52],[-1.86,-.72],[-1.55,-.62]]);L.strich('oben','#f2f4f6',.034,[[-1.12,0],[-1.52,.54],[-1.80,.64],[-1.79,.54],[-1.62,.36],[-1.52,.16],[-1.52,-.16],[-1.62,-.36],[-1.79,-.54],[-1.80,-.64],[-1.52,-.54],[-1.12,0]]);L.text('oben','CHARGER',-2.27,0,.10,'#f6f6f2',{dreh:90});
  P('hinten','#17191c',[[0,.40],[1.05,.44],[1.05,0],[0,0]]);L.flaeche('seiten','#17191c',[[1.80,.42],[2.65,.40],[2.65,0],[1.80,0]]);L.text('seiten','RACING',2.02,.47,.075,'#f6f6f2',{schraeg:.25})}};
function nascar(o){const K=o.lack&&LACKE.T[o.lack];if(K)o={...o,nr:K.nr,marke:K.marke,farben:[K.f,K.f,K.f],muster:'ohne'};const n=o.marke||'Ford',mu=o.muster||n,B=ncform(n),{c}=B,L=new Lack(o.fein?340:o.grob||160),[f1,f2,f3]=o.farben,H=x=>{const q=new THREE.Color(x);return .3*q.r+.59*q.g+.11*q.b>.55},P=(a,f,p)=>{L.flaeche(a,f,p);L.flaeche(a,f,a==='oben'?p.map(([z,x])=>[z,-x]):spiegeln(p))},zf=o.ziffer||(H(f1)?'#101214':'#f6f6f2'),zr=o.rand||(H(zf)?'#101214':'#f6f6f2');
 L.grund(f1);const Z=K&&new LACKE.Stift(L,n);if(K)K.mal(Z,K);else if(o.muster!=='ohne')MUSTER[mu](L,P,f2,f3);
 // Fugen, Radlaufkanten, Haubenkante, Schatten in den Lamellen der Haube
 {const lz=c.lz||0;for(let i=0;i<9;i++){const z=-1.533+lz+i*.042,x=.478+i*.0078;P('oben','rgba(0,0,0,.42)',[[z,x-.068],[z,x+.068],[z+.007,x+.068],[z+.007,x-.068]])}}

 const fu='rgba(6,7,8,.70)';for(const z of NZ){L.innen('seiten',e=>{const [x,y]=L.px(e,z,.345),g=L.g;g.beginPath();g.arc(x,y,.425*L.s,Math.PI,0);g.strokeStyle='rgba(255,255,255,.16)';g.lineWidth=.022*L.s;g.stroke();g.beginPath();g.arc(x,y,.402*L.s,Math.PI,0);g.strokeStyle='rgba(0,0,0,.45)';g.lineWidth=.016*L.s;g.stroke()})}
 L.strich('seiten',fu,.009,[[-1.0,.84],[-.97,.22]]);L.strich('seiten',fu,.009,[[.90,.88],[.93,.24]]);L.strich('seiten',fu,.008,[[2.02,.93],[1.98,.40]]);P('oben',fu,[[-2.10,.60],[-1.10,.665],[-1.10,.675],[-2.10,.612]]);P('oben',fu,[[-2.12,0],[-2.10,.60],[-2.09,.60],[-2.11,0]]);P('oben',fu,[[c.he+.04,0],[c.he+.04,.66],[c.he+.049,.66],[c.he+.049,0]]);
 L.flaeche('seiten','#0c0d0f',[[-2.65,.10],[2.65,.10],[2.65,0],[-2.65,0]]);
 // Frontscheibe mit Blendstreifen, Heckscheibe, Käfig dahinter
 const [s0,s1]=c.ws,G='#141b21',Kf='#6d747b';P('oben',G,[[s0+.04,0],[s0+.09,.42],[s0+.26,.69],[s1+.03,.545],[s1-.01,0]]);P('oben',Kf,[[s0+.34,.06],[s1-.10,.20],[s1-.10,.245],[s0+.34,.10]]);P('oben',Kf,[[s0+.30,.52],[s1-.10,.42],[s1-.10,.465],[s0+.30,.565]]);P('oben','#23292f',[[s0+.10,0],[s0+.14,.42],[s0+.26,.62],[s0+.32,.55],[s0+.30,0]]);
 P('oben',K?K.blende[0]:'#0c0d0f',[[s1-.15,0],[s1-.13,.60],[s1+.03,.55],[s1-.01,0]]);if(!K)L.text('oben',o.band||c.schrift,s1-.075,0,.085,'#f2f4f6',{dreh:90});P('oben','#141b21',[[.93,0],[.93,.42],[c.he-.10,.36],[c.he-.05,0]]);P('oben',Kf,[[1.0,.24],[c.he-.45,.10],[c.he-.45,.125],[1.0,.27]]);
 // Seitenscheiben: vorn offen, links mit Netz; hinten das kleine Dreieck mit Schraubenrand
 const sv=[[-.60,.905],[-.20,1.135],[.02,1.195],[.56,1.205],[.60,.925]],hi=[[.71,.945],[.70,1.185],[.86,1.150],[1.14,1.045],[c.he-.60,.965]];for(const p of [sv,hi]){L.innen('seiten',e=>{const G=L.g,[,a]=L.px(e,0,.92),[,b]=L.px(e,0,1.2),k=G.createLinearGradient(0,a,0,b);k.addColorStop(0,'#3a444c');k.addColorStop(.55,'#1a2127');k.addColorStop(1,'#0e1215');L.weg(e,p);G.closePath();G.fillStyle=k;G.fill()});L.strich('seiten','#050607',.020,[...p,p[0]])}
 L.strich('seiten','#a7adb3',.034,[[-.30,.92],[-.02,1.17]]);L.strich('seiten','#8b9197',.026,[[-.44,.92],[-.12,1.13]]);L.strich('seiten',Kf,.022,[[.78,.96],[.98,1.08]]);
 L.innen('links',()=>{const g=L.g,z=q=>L.px('links',...q);g.beginPath();[[.02,.93],[.05,1.185],[.545,1.19],[.58,.94]].forEach((q,i)=>{const [x,y]=z(q);i?g.lineTo(x,y):g.moveTo(x,y)});g.closePath();g.fillStyle='#0d0f11';g.fill();g.clip();g.strokeStyle='#565b62';g.lineWidth=.012*L.s;for(let i=0;i<14;i++){g.beginPath();g.moveTo(...z([.0+i*.045,.9]));g.lineTo(...z([.0+i*.045,1.22]));g.stroke()}for(let i=0;i<8;i++){g.beginPath();g.moveTo(...z([0,.93+i*.042]));g.lineTo(...z([.62,.93+i*.042]));g.stroke()}});
 for(let i=0;i<4;i++){const a=hi[i],b=hi[(i+1)%5];for(let k=0;k<4;k++)L.kreis('seiten','#8c9096',a[0]+(b[0]-a[0])*k/4,a[1]+(b[1]-a[1])*k/4,.0065)}
 if(K)LACKE.beschriften(Z,K,c);else{
 // Startnummer vorn auf der Tür (seit der neuen Wagengeneration vor der Mitte), auf Dach, Front und Heck
 const st=o.stil||0,sg=[0,.18,.28,-.12][st%4],rd=[[H(zr)?'#101214':'#f6f6f2',.052],[zr,.034]],R=st%3===2?[[zr,.050]]:rd;
 if(o.nr!==''){L.text('seiten',o.nr,o.nr.length>1?-.47:-.52,.545,.66,zf,{rand:R,schraeg:sg});L.text('oben',o.nr,.42,0,.70,o.dachziffer||zf,{rand:R,dreh:90});L.text('hinten',o.nr,.70,n==='Chevrolet'?.385:.445,.15,zf,{rand:[[zr,.014]]})}
 // Schriftzüge
 const sf=o.schriftfarbe||'#f6f6f2',sr=[[H(sf)?'#101214':'#f6f6f2',.036]],T=o.titel||'SPEEDWAY';if(mu!=='Ford')L.text('seiten',T,.50,.735,Math.min(.165,1.02/T.length),sf,{rand:sr,schraeg:.12});if(mu!=='Dodge')L.text('oben',T,mu==='Ford'?-1.32:n==='Chevrolet'?-1.92:-1.72,0,Math.min(mu==='Ford'?.13:n==='Chevrolet'?.17:.24,1.02/T.length),sf,{rand:sr,dreh:90});L.text('hinten',T,0,n==='Toyota'?.42:n==='Dodge'?.50:n==='Chevrolet'?.385:.435,Math.min(.10,.80/T.length),sf,{rand:[[H(sf)?'#101214':'#f6f6f2',.018]]});if(n==='Dodge'){if(mu!==n)L.text('oben',c.schrift,-2.27,0,.09,H(f1)?'#101214':'#f6f6f2',{dreh:90})}else if(n==='Chevrolet')L.text('hinten',c.schrift,-.68,.375,.050,H(mu===n?f2:f1)?'#101214':'#f6f6f2',{schraeg:.2});else L.text('vorn',c.schrift,0,n==='Toyota'?.533:n==='Dodge'?.487:.462,n==='Toyota'?.062:n==='Dodge'?.036:.050,H(f1)?'#101214':'#f6f6f2',{});
 L.flaeche('seiten','#f2f2ee',[[-1.02,.88],[-.86,.88],[-.86,.80],[-1.02,.80]]);L.flaeche('seiten','#c8261c',[[-1.02,.88],[-.86,.88],[-.86,.855],[-1.02,.855]]);
 // Reifenschrift über dem Vorderrad, kleine Aufkleber am Bug
 [...'SPEEDWAY'].forEach((b,i)=>{for(const e of ['links','rechts']){const w=(i-3.5)*.118,s=e==='links'?1:-1;L.text(e,b,NZ[0]+s*Math.sin(w)*.485,.345+Math.cos(w)*.485,.062,'#ded32a',{dreh:w*57.3,rand:[['#101214',.014]]})}});
 const kl=['#e2b714','#2a62c4','#f2f2ee','#c8261c'];for(let i=0;i<2;i++)L.flaeche('seiten',kl[(st+i)%4],[[-2.06+i*.0,.44-i*.13],[-1.90,.44-i*.13],[-1.90,.345-i*.13],[-2.06,.345-i*.13]]);L.text('seiten','V8',-1.98,.392,.055,'#101214');L.text('seiten','OVAL',-1.98,.262,.040,'#101214');
 }
 // Zusammenbau: nah mit allen Teilen, fern ein vereinfachter Körper
 const w=new THREE.Group(),lod=new THREE.LOD(),nah=new THREE.Group(),fern=new THREE.Group(),m=new THREE.MeshStandardMaterial({map:L.textur(),roughness:.32,envMap:ENV,envMapIntensity:.62});
 for(const g of B.koerper)nah.add(new THREE.Mesh(g,m));nah.add(new THREE.Mesh(B.teile,kleinteil()),new THREE.Mesh(B.licht,leuchte()),new THREE.Mesh(B.flosse,stoff.fl||(stoff.fl=new THREE.MeshStandardMaterial({color:0xdfe8ee,roughness:.1,transparent:true,opacity:.22,side:THREE.DoubleSide,depthWrite:false}))));
 for(const g of B.grob)fern.add(new THREE.Mesh(g,m));fern.add(new THREE.Mesh(B.fern,kleinteil()));lod.addLevel(nah,0);lod.addLevel(fern,o.weit||55);w.add(lod);
 const rk='rn'+n+(K&&K.rad?JSON.stringify(K.rad):''),rm=stoff[rk]||(stoff[rk]=new THREE.MeshStandardMaterial({map:radNC(n,K&&K.rad),roughness:.8})),k=stoff.f||(stoff.f={}),rg=k['.352/.31']||(k['.352/.31']=rad(.352,.31));w.raeder=[-1,1].flatMap(s=>NZ.map(z=>{const q=new THREE.Mesh(rg,rm);q.position.set(s*.822,.352,z);q.r=.352;w.add(q);return q}));
 const s=new THREE.Mesh(stoff.s||(stoff.s=new THREE.PlaneGeometry(2.7,5.9)),stoff.sm||(stoff.sm=new THREE.MeshBasicMaterial({map:schattenbild,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})));s.rotation.x=-Math.PI/2;s.position.y=.03;w.add(s);
 w.rolle=weg=>{for(const q of w.raeder)q.rotation.x-=weg/q.r};w.art='NASCAR';w.marke=n;w.lack=m;w.frei=()=>{m.map.image.width=m.map.image.height=1;m.map.dispose();m.dispose()};w.sitz=[-.36,1.10,.05];
 innenraum(w,.76,.955,-.74,-.36,.90,[[[.70,.93,-.92],[.54,1.24,-.20]]]);
 // Blende über dem Vorbau, damit aus dem Cockpit nicht die bemalte Karosserie unter der Scheibe zu sehen ist
 const bl=new THREE.Mesh(stoff.bl||(stoff.bl=new THREE.BoxGeometry(1.42,.03,1.55)),stoff.blm||(stoff.blm=new THREE.MeshStandardMaterial({color:linear(0x17191c),roughness:.95})));bl.position.set(0,.925,-.18);w.innen.add(bl);return w}
// ---- GT3-Wagen: gemeinsamer Bauplan, Form und Bemalung je Wagen in GT.
// Der Rumpf hat echte Radhäuser, ausgestellte Kotflügel und eine gewölbte Front; die Kanzel sitzt als eigenes Teil darauf.
// Knicke bleiben scharf: Jede Ecke mittelt nur Flächen, die weniger als grad voneinander abweichen
function kanten(geo,grad=34){const g=geo.index?geo.toNonIndexed():geo,p=g.attributes.position,n=p.count,F=[],E=new Map(),key=[],A=new THREE.Vector3(),B=A.clone(),C=A.clone(),c=Math.cos(grad*Math.PI/180),out=new Float32Array(n*3);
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
 const weich=(p,ab,n)=>{let u=p.slice(0,ab),q=p.slice(ab);for(let k=0;k<n;k++){const r=[q[0]];for(let i=0;i<q.length-1;i++){const [A,B]=[q[i],q[i+1]];r.push([A[0]*.75+B[0]*.25,A[1]*.75+B[1]*.25],[A[0]*.25+B[0]*.75,A[1]*.25+B[1]*.75])}r.push(q[q.length-1]);q=r}return u.concat(q)};
 const ring0=z=>{const v=Math.max(0,1-(z-a)/.12),h=Math.max(0,1-(e-z)/.08),ab=.055*v*v+.03*h*h,w=W(z)-.05*v*v-.03*h*h,B=boden(z);let Y=B;for(const q of o.Z){const dz=Math.abs(z-q);if(dz<RH)Y=Math.max(Y,RM+Math.sqrt(RH*RH-dz*dz))}
  const F=Math.max(f(z)-ab,Y+.07),D=d(z)-ab,k=o.kante||.80;
  return[[0,B],[.21,B],[.41,B],[.60,B],[.60,Y],[.60+(w-.63)*.5,Y],[w-.03,Y],[w-.004,Y+.012],...(o.fest?[[w,Math.max(Y+.03,o.fest)],[w-.010,Math.max(Y+.05,o.fest+(F-o.fest)*.62)],[w-.045,Math.max(Y+.06,F-(F-o.fest)*.10)],[w-.120,F-.006]]:[[w,Y+(F-Y)*.40],...(o.rund?[[w-.022,Y+(F-Y)*.70],[w-.080,F-(F-Y)*.12],[w-.165,F-.010]]:[[w-.012,Y+(F-Y)*.70],[w-.045,F-(F-Y)*.10],[w-.11,F-.006]])]),[w*k,F],[w*k-.09,F*.62+D*.38],[w*k-.20,D+.012],[.34,D+.006],[.17,D+.006+(o.wulst||.02)*.55],[0,D+(o.wulst||.02)]]},ring=z=>o.rund?weich(ring0(z),7,o.rund):ring0(z);
 const S=new Set(),add=z=>{if(z>=a&&z<=e)S.add(Math.round(z*1000)/1000)};for(const q of [0,.03,.07,.12,.19,.27])add(a+q);for(const q of [0,.03,.08])add(e-q);
 for(const q of o.Z){add(q-RH-.003);add(q+RH+.003);for(let i=0;i<=14;i++)add(q-RH*.9999*Math.cos(i/14*Math.PI))}for(const q of [zc,zc+lc,zi,zi+li])add(q);
 let zs=[...S].sort((p,q)=>p-q);zs=zs.flatMap((z,i)=>{const n=i<zs.length-1?Math.ceil((zs[i+1]-z)/(o.rund?.06:.12)):1;return Array.from({length:n},(_,j)=>z+(j?(zs[i+1]-z)*j/n:0))});
 const pos=[],idx=[],voll=z=>{const h=ring(z);return h.concat(h.slice(1,-1).reverse().map(([x,y])=>[-x,y]))},R=zs.map(voll),K=R[0].length;
 R.forEach((q,i)=>q.forEach(([x,y])=>pos.push(x,y,biege(x,y,zs[i]))));for(let i=0;i<zs.length-1;i++)for(let j=0;j<K;j++){const p=i*K+j,q=i*K+(j+1)%K;j<K/2?idx.push(p,q,p+K,q,q+K,p+K):idx.push(p,q,q+K,p,q+K,p+K)}
 // Bug und Heck als gewölbte Flächen aus Ringen
 for(const [i,um] of [[0,1],[zs.length-1,0]]){let vor=i*K;const q=R[i],yc=(q[0][1]+q[K>>1][1])/2;for(const s of [.90,.74,.54,.30,0]){const n=pos.length/3;for(const [x,y] of q){const X=x*s,Y=yc+(y-yc)*s;pos.push(X,Y,zs[i]+(um?bug:heck)(X,Y))}for(let j=0;j<K;j++){const A=vor+j,B=vor+(j+1)%K,C=n+j,D=n+(j+1)%K;const v=j<K/2;um?(v?idx.push(A,C,B,B,C,D):idx.push(A,C,D,A,D,B)):(v?idx.push(A,B,C,B,D,C):idx.push(A,B,D,A,D,C))}vor=n}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);
 if(o.rund){const H=(K+2)/2,q=[];for(let i=0;i<pos.length/3;i++){const j=i%K,u=Math.min(j,K-j);q.push(u<7?0:(u-7)/(H-8)*10+7>11.1?1:0)}g.setAttribute('sp',new THREE.Float32BufferAttribute(q,1))}
 // Kanzel
 const gx=kurve(o.gx),rx=kurve(o.rx),kz=o.rund?[s0,s0+.03,...stufen(s0+.07,s1,12),...stufen(s1+.05,he-.08,24),he-.04,he]:[s0,s0+.05,...stufen(s0+.12,s1,5),...stufen(s1+.10,he-.12,9),he-.04,he],kp=[],ki=[],quer=z=>{const T=Math.max(r(z),d(z)+.004),D=d(z)-.05,G=gx(z),X=Math.min(rx(z),G-.02),h=T-D;let q=[[G+.02,D],[G,D+.05+(h-.05)*.12],[G+(X-G)*.45,D+.05+(h-.05)*.50],...(o.rund?[[X+.025,T-Math.min(.115,h*.42)],[X-.075,T-Math.min(.034,h*.14)]]:[[X+.02,T-Math.min(.075,h*.35)],[X-.05,T-Math.min(.022,h*.12)]]),[X*.55,T-.004],[0,T]];if(o.rund)q=weich(q,0,o.rund);return q.concat(q.slice(0,-1).reverse().map(([x,y])=>[-x,y]))},KK=quer((s0+s1)/2).length;
 kz.forEach(z=>quer(z).forEach(([x,y])=>{const v=Math.max(0,1-(z-s0)/(s1-s0+.1)),h=Math.max(0,1-(he-z)/.7);kp.push(x,y,z+.20*v*x*x/.5-.12*h*x*x/.5)}));for(let i=0;i<kz.length-1;i++)for(let j=0;j<KK-1;j++){const p=i*KK+j,q=p+1;ki.push(p,q,p+KK,q,q+KK,p+KK)}
 const k=new THREE.BufferGeometry();k.setAttribute('position',new THREE.Float32BufferAttribute(kp,3));k.setIndex(ki);if(o.rund)k.setAttribute('sp',new THREE.Float32BufferAttribute(kz.flatMap(()=>Array.from({length:KK},(_,j)=>{const u=Math.min(j,KK-1-j);return u/((KK-1)/2)*6>3.45?1:0})),1));
 const rumpf=kanten(g,o.rund?48:34),P=rumpf.attributes.position,Q=rumpf.attributes.normal,nk=new THREE.Vector3();
 // Bug- und Heckfläche bekommen ihre Normalen aus der Wölbung selbst, sonst blitzen einzelne Dreiecke auf
 for(let i=0;i<P.count;i+=3)for(const [h,z0,s] of [[bug,a,-1],[heck,e,1]])if([0,1,2].every(j=>Math.abs(P.getZ(i+j)-z0-h(P.getX(i+j),P.getY(i+j)))<1e-4))for(let j=0;j<3;j++){const x=P.getX(i+j),y=P.getY(i+j);nk.set(-(h(x+.01,y)-h(x-.01,y))/.02,-(h(x,y+.01)-h(x,y-.01))/.02,1).multiplyScalar(s).normalize();Q.setXYZ(i+j,nk.x,nk.y,nk.z)}
 return{rumpf,kanzel:kanten(k,o.rund?62:40),W,f,d,r,vz:(x,y)=>a+bug(x,y),hz:(x,y)=>e+heck(x,y),zc,zi}}
// Rad je Wagen: Speichenzahl, Doppelspeichen, Farben von Felge, Nabe, Scheibe, Sattel und Reifenschrift
const RAD={BMW:[10,0,'#33363b','#8c9096','#6d7075','#8f949a','#f0f0f0'],Toyota:[10,1,'#303338','#c4a57a','#77797d','#8f949a','#e9d04a'],AMG:[10,1,'#3a3d42','#d4b04a','#66696d','#c9a13a','#17181a'],Porsche:[10,1,'#4c4f55','#e2231a','#cfc9b8','#e2231a','#e8edf2'],Ford:[10,1,'#8b9097','#3a3d42','#5d6065','#c9a13a','#f2cf1c'],Audi:[10,1,'#34373c','#8c9096','#66696d','#c43a2c','#ea3348'],Aston:[7,1,'#303338','#8c9096','#66696d','#c43a2c','#e2e81c'],
 // Hypercars; achter Wert: Farbe der ganzen Reifenflanke
 Valkyrie:[10,0,'#24272b','#9aa0a6','#3a3d41','#2f3236','#dfe6f2'],Peugeot:[8,1,'#2a2d31','#8c9096','#3a3d41','#2f3236','#e8edf2'],P963:[6,1,'#26292d','#c43a2c','#3a3d41','#2f3236','#e8edf2'],GT41:[7,0,'#2b2e32','#d8dcdf','#3a3d41','#2f3236','#b58a5e','#b58a5e'],Cadillac:[8,1,'#2f3236','#c43a2c','#3a3d41','#2f3236','#cfd4da'],BMWH:[9,0,'#26292d','#c43a2c','#3a3d41','#2f3236','#e8edf2'],Ferrari:[10,1,'#2b2e32','#b9bec4','#3a3d41','#2f3236','#cfe0ff'],Oreca:[14,0,'#26292c','#b08a3a','#33363a','#2f3236','#f0cf1e'],OrecaB:[14,0,'#3a3d41','#cfe01e','#33363a','#2f3236','#c9a13a'],OrecaC:[14,0,'#26292c','#c43a2c','#33363a','#2f3236','#5fb0ea'],Corvette:[10,1,'#1f2125','#9aa0a6','#4a4d52','#2f3236','#e9c41e']};
function radGT(n){const id='gt'+n;if(radbild[id])return radbild[id];const [sp,dop,felge,nabe,scheibe,sattel,schrift,flanke]=RAD[n],c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d'),K=(f,r)=>{g.fillStyle=f;g.beginPath();g.arc(256,256,r,0,7);g.fill()},B=(f,r,b,a=0,e=7)=>{g.strokeStyle=f;g.lineWidth=b;g.beginPath();g.arc(256,256,r,a,e);g.stroke()},R=182,P=(q,w)=>[256+q*Math.cos(w),256+q*Math.sin(w)];
 g.fillStyle='#1b1c1f';g.fillRect(0,0,512,512);K('#1d1e21',254);B('#2c2d31',238,3);B('#2c2d31',R+12,3);if(n==='Audi')B(schrift,226,9);if(flanke)B(flanke,220,44);
 K('#0b0c0d',R);K(scheibe,R*.80);for(let i=0;i<60;i++){const w=i/60*6.2832;K;g.fillStyle='rgba(10,10,12,.55)';g.beginPath();g.arc(...P(R*(.56+.17*(i%3)/2),w),3.4,0,7);g.fill()}K('#1a1b1e',R*.45);B(sattel,R*.66,R*.26,-.5,.5);
 // Speichen mit heller Kante, damit die Felge auch in dunkler Farbe lesbar bleibt
 const st=(w0,w1,b0,b1)=>{g.fillStyle=felge;g.strokeStyle='rgba(255,255,255,.38)';g.lineWidth=2.4;g.beginPath();g.moveTo(...P(R*.20,w0-b0));g.lineTo(...P(R-8,w1-b1));g.lineTo(...P(R-8,w1+b1));g.lineTo(...P(R*.20,w0+b0));g.closePath();g.fill();g.beginPath();g.moveTo(...P(R*.20,w0-b0));g.lineTo(...P(R-8,w1-b1));g.stroke()};
 const paare=dop?Math.round(sp/(sp>8?2:1)):sp;for(let i=0;i<paare;i++){const w=i/paare*6.2832;if(dop){const v=sp>8?.20:.13;st(w-.05,w-v,.24,.045);st(w+.05,w+v,.24,.045)}else st(w,w,.26,.055)}
 B(felge,R-7,14);B('rgba(255,255,255,.55)',R-1,2.5);B('rgba(0,0,0,.5)',R-15,2);K(felge,R*.25);K(nabe,R*.17);K('#0c0d0e',R*.08);
 for(const a of flanke?[]:[.3,3.44]){g.fillStyle=schrift;for(let i=0;i<7;i++){const w=a+i*.13,q=218;g.save();g.translate(...P(q,w));g.rotate(w+Math.PI/2);g.fillRect(-9,-11,i%3===1?7:15,22);g.fillStyle='#1d1e21';g.fillRect(-4,-4,i%2?8:3,8);g.fillStyle=schrift;g.restore()}}
 const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=4;return radbild[id]=ablegen(t)}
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
 'Audi R8 LMS GT3':{nr:'15',rad:'Audi',rund:2,grund:'#d3d4d9',ziffer:'#101214',Z:[-1.36,1.34],a:-2.20,e:2.12,vorn:[.40,.34],hinten:[.24,-.05],w:[.94,.995,.90,.998,.93],cut:[.44,.14],ein:[.86,.30],kante:.76,wulst:.03,
  f:[[-2.20,.55],[-2.02,.665],[-1.36,.835],[-.8,.815],[.1,.80],[.7,.875],[1.34,.925],[1.8,.90],[2.12,.86]],d:[[-2.20,.53],[-2.0,.62],[-1.36,.735],[-.98,.825],[-.1,.85],[.8,.89],[1.6,.915],[2.12,.89]],r:[[-1.0,.82],[-.88,.875],[-.18,1.14],[.10,1.172],[.45,1.155],[1.1,1.04],[1.7,.935],[1.95,.905]],ws:[-1.0,-.18],he:1.95,
  gx:[[-1.0,.72],[-.2,.775],[.45,.76],[1.95,.60]],rx:[[-1.0,.55],[-.18,.575],[.45,.56],[1.95,.44]],seite:[[-.58,.845],[-.12,1.065],[.16,1.105],[.46,1.075],[.56,.89],[.1,.845]],saeule:.40,sitz:.10,fl:[1.90,1.26],schwanz:.03,
  mal(M){const {L,l,t}=M,R='#ea3348',G='#8d8f96',K='#15161a',H='#f2f2f5';let z=5;const q=()=>(z=z*16807%2147483647)/2147483647,feld=(b,f,x0,x1,y0,y1,um)=>L.innen(b,e=>{const g=L.g,[a,c]=L.px(e,x0,y0),[d,h]=L.px(e,x1,y1),v=g.createLinearGradient(um?d:a,0,um?a:d,0);v.addColorStop(0,f);v.addColorStop(.45,f);v.addColorStop(1,f+'00');g.fillStyle=v;g.fillRect(Math.min(a,d),Math.min(c,h),Math.abs(d-a),Math.abs(h-c))});
   // Pixelmuster in Rot, Grau und Weiß
   L.flaeche('seiten',R,[[-2.3,.62],[-1.0,.80],[-.2,.80],[.46,.74],[.46,.30],[-.95,.30],[-2.3,.30]]);L.flaeche('seiten',R,[[1.35,.92],[2.3,.92],[2.3,.52],[1.76,.66],[1.6,.78]]);for(let i=0;i<40;i++){const a=-2.1+q()*3.9,b=.24+q()*.56,c=.22+q()*.50,d=.06+q()*.13;feld('seiten',[R,H,R,G,'#7c1f2c',H,'#c4c5ca','#f28a96'][q()*8|0],a,a+c,b,b+d,q()<.5)}
   L.flaeche('oben',R,[[-2.0,.18],[-1.0,.10],[-1.0,.60],[-1.8,.62]]);L.flaeche('oben',G,[[-1.95,-.66],[-1.0,-.70],[-1.0,-.34],[-1.7,-.30]]);for(let i=0;i<22;i++){const a=-2.0+q()*1.0,b=-.72+q()*1.4,c=.25+q()*.5,d=.07+q()*.15;feld('oben',[R,G,H,'#f28a96',H][q()*5|0],a,a+c,b,b+d,q()<.5)}L.flaeche('oben',R,[[-.16,.20],[1.0,.20],[1.0,.50],[-.16,.54]]);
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
 // 4,630 x 2,050 x 1,148 m, Radstand 2,723 m; Mittelmotor, Kanzel weit vorn
 'Corvette Z06 GT3.R':{nr:'03',rad:'Corvette',grund:'#6d7179',matt:.30,Z:[-1.42,1.303],a:-2.36,e:2.16,vorn:[.40,.40],hinten:[.12,-.06],w:[.93,1.02,.90,1.025,.96],cut:[.46,.05],ein:[.92,.40],kante:.78,wulst:.05,
  f:[[-2.36,.50],[-2.15,.63],[-1.8,.765],[-1.42,.835],[-.9,.80],[-.1,.80],[.6,.88],[1.303,.955],[1.75,.935],[2.16,.90]],d:[[-2.36,.47],[-2.1,.575],[-1.42,.72],[-.98,.815],[-.1,.85],[.7,.905],[1.5,.945],[2.16,.935]],r:[[-1.0,.81],[-.88,.865],[-.20,1.115],[.08,1.150],[.45,1.140],[1.1,1.055],[1.7,.965],[1.95,.945]],ws:[-1.0,-.20],he:1.95,
  gx:[[-1.0,.71],[-.2,.77],[.45,.76],[1.95,.62]],rx:[[-1.0,.54],[-.20,.56],[.45,.55],[1.95,.42]],seite:[[-.60,.845],[-.14,1.045],[.14,1.085],[.42,1.070],[.60,.90],[.1,.85]],saeule:.36,sitz:.05,fl:[1.90,1.245],schwanz:.04,platte:0x5d6169,
  mal(M){const {L,l,t}=M,G='#f2c416',K='#0a0b0d',D='#2a2d32';
   // gelbe Unterkante, darüber ein Raster aus kleinen Winkeln, das nach oben ausläuft
   const raster=(b,x0,x1,y0,y1)=>{for(let j=0;j<11;j++){const y=y0+(y1-y0)*j/10,k=.030*(1-j/13),w=.022*(1-j/12);for(let x=x0+(j%2)*.03;x<x1;x+=.06)L.strich(b,G,w*.62,[[x-k,y+k*.8],[x,y],[x+k,y+k*.8]])}};
   L.flaeche('seiten',G,[[-2.6,.24],[-1.84,.26],[-1.84,.10],[-2.6,.10]]);raster('seiten',-2.2,-1.84,.26,.46);L.flaeche('seiten',G,[[-.94,.24],[.55,.30],[.92,.42],[.92,.12],[-.94,.12]]);raster('seiten',-.92,.92,.27,.60);L.flaeche('seiten',G,[[1.68,.34],[2.4,.44],[2.4,.12],[1.68,.12]]);raster('seiten',1.70,2.2,.42,.74);
   // Tür: dunkles Streifenfeld, Nummer, Schriftzug
   for(let i=0;i<5;i++)L.flaeche('seiten',D,[[-.82+i*.02,.745-i*.055],[.18+i*.03,.745-i*.055],[.20+i*.03,.712-i*.055],[-.81+i*.02,.712-i*.055]]);L.flaeche('seiten',K,[[-.84,.75],[-.52,.75],[-.44,.58],[-.78,.58]]);for(let i=0;i<4;i++)for(let j=0;j<3;j++)L.kreis('seiten','#8d9199',-.76+i*.08+j*.02,.72-j*.05,.011);
   L.text('seiten','GT3.R',-.10,.475,.085,'#f4f6f8',{schraeg:.2,rand:[['#2a2d32',.02]]});
   // breites Maul, seitliche Schächte mit je vier Leuchten, gelber Winkel darunter
   M.p('vorn',K,[[0,.40],[.40,.41],[.52,.36],[.44,.14],[0,.13]]);for(let i=0;i<5;i++)M.s('vorn','#24272b',.008,[[0,.17+i*.045],[.46,.17+i*.045]]);M.s('vorn','#3b3f46',.012,[[0,.405],[.41,.415],[.53,.36],[.45,.135]]);
   M.p('vorn',K,[[.60,.41],[.95,.46],[.95,.23],[.64,.22]]);for(const x of [.725,.825])for(const y of [.30,.385]){M.punkt(x,y,.030,0xf2f8ff);M.ringl(x,y,.038,0x6a6f77)}M.p('vorn',G,[[.52,.36],[.60,.20],[1.05,.22],[1.05,.12],[.46,.12]]);M.p('vorn',K,[[.55,.13],[1.05,.13],[1.05,0],[.5,0]]);
   // schmale, weit nach hinten gezogene Scheinwerfer
   M.p('vorn','#0b0d10',[[.50,.485],[.62,.575],[.86,.70],[.93,.70],[.90,.60],[.72,.51]]);M.led([[.55,.500],[.72,.545],[.90,.665]],.012);M.led([[.66,.570],[.80,.645]],.006);M.p('oben','#0b0d10',[[-2.10,.62],[-1.86,.80],[-1.74,.90],[-1.80,.74],[-1.98,.58]]);
   for(const s of [-1,1])t.stab(0xb03030,[s*.045,.545,M.V(.045,.545)-.012],[0,.505,M.V(0,.505)-.012],.008);
   // Haube: zwei Doppelstreifen, Auslass mit Kante, Nummer
   for(const y of [.17,.235])M.s('oben',G,.036,[[-1.98,y*.7],[-1.02,y]]);L.flaeche('oben',K,[[-1.62,-.10],[-1.52,-.13],[-1.52,.13],[-1.62,.10]]);M.s('oben','#4c5057',.014,[[-2.2,.30],[-1.6,.42],[-1.0,.56]]);L.text('oben','03',-1.86,.40,.20,'#f4f6f8',{dreh:90});for(const s of [-1,1])M.kiemen(s,[-1.66,-1.56,-1.46,-1.36,-1.26],.80,.15,.026,0x1a1c20);
   // Dach- und Heckstreifen
   for(const y of [.17,.235])M.s('oben',G,.036,[[-.20,y],[.46,y]]);for(let i=0;i<5;i++)M.s('oben',G,.026,[[.95+i*.05,.10+i*.055],[1.9,.06+i*.05]]);
   // großer dreieckiger Einlass vor dem Hinterrad mit Finne
   L.flaeche('seiten','#060708',[[.30,.76],[.78,.845],[.94,.80],[.86,.60],[.74,.38],[.62,.36],[.60,.56]]);L.strich('seiten','#15171a',.030,[[.12,.735],[.44,.755],[.80,.84]]);L.strich('seiten','#a3a7af',.010,[[.32,.775],[.78,.862],[.95,.815]]);L.flaeche('seiten',K,[[-.98,.78],[-.88,.74],[-.88,.22],[-.98,.20]]);L.flaeche('seiten',K,[[.60,.945],[.98,.965],[1.10,.945],[.72,.90]]);
   // Heck: je zwei Winkelleuchten, Kennzeichenfeld, zwei runde Endrohre
   M.p('hinten','#0d0e10',[[.38,.79],[.92,.84],[.96,.78],[.84,.665],[.40,.665]]);for(const x of [.44,.67])M.rot([[x+.015,.785],[x+.155,.735],[x+.13,.690],[x-.02,.682]],.016);L.flaeche('hinten','#7d818a',[[-.34,.64],[.34,.64],[.26,.44],[-.26,.44]]);L.text('hinten','03',.12,.535,.12,'#f0f2f4');L.flaeche('hinten',K,[[-.18,.56],[-.05,.56],[-.05,.46],[-.18,.46]]);L.text('hinten','SPEEDWAY',0,.735,.07,'#1a1c20');
   for(const s of [-1,1])raster('hinten',s>0?.40:-.94,s>0?.94:-.40,.42,.63);M.p('hinten',G,[[.30,.40],[1.05,.44],[1.05,.10],[.88,.10],[.80,.32],[.34,.345]]);M.p('hinten',K,[[.52,.53],[.86,.54],[.84,.44],[.50,.43]]);M.p('hinten',K,[[0,.345],[.34,.345],[.78,.31],[.80,.05],[0,.05]]);for(const s of [-1,1])M.rohrh(s*.24,.285,.050,0x9aa0a6)},hals:'schwan',spiegel:0x101214},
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
 const [h0,h1]=[o.hs?o.hs[0]:s1+(o.he-s1)*.52,o.he-.16];if(!/Audi/.test(name))L.flaeche('oben','#151c21',[[h0,-.44],[h1,-.34],[h1,.34],[h0,.44]]);else{L.flaeche('oben','#15161a',[[h0-.1,-.44],[h1,-.38],[h1,.38],[h0-.1,.44]]);for(let i=0;i<5;i++)L.strich('oben','#43474e',.016,[[h0+i*.10,-.38],[h0+i*.10,.38]])}
 L.text('oben','OVAL 1,5',s1-.075,0,.10,name.startsWith('Merc')?'#ee7411':name.startsWith('Audi')?'#ea3348':'#f2f4f6',{dreh:90});L.flaeche('seiten','#26313a',o.seite);L.strich('seiten','#08090a',.014,[...o.seite,o.seite[0]]);L.strich('seiten','#0a0b0d',.045,[[o.saeule,.88],[o.saeule+.03,1.26]]);
 const tz=Math.max(s0+.16,X.zc+.10);L.strich('seiten','rgba(4,5,6,.85)',.010,[[o.saeule+.05,.88],[o.saeule+.06,.55],[o.saeule-.06,.24],[tz+.05,.24],[tz,.86]]);L.strich('seiten','#08090a',.026,[[o.saeule-.06,.775],[o.saeule-.20,.775]]);
 // Startnummer
 const zf=o.ziffer||'#f4f6f8',rand=[[o.ziffer?'#ffffff':'#0c0d0f',.03]];if(o.nr!=='68'&&o.nr!=='007'&&o.nr!=='03')L.text('seiten',o.nr,name.startsWith('Merc')?.02:.0,name.startsWith('Merc')?.615:.60,.24,zf,{rand});if(o.nr==='03')L.text('seiten','03',-.16,.655,.17,zf,{rand});L.text('oben',o.nr,(s1+h0)/2+.02,o.rot?.28:0,o.rot?.30:.40,zf,{rand,dreh:90});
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

// ---- Hypercars: gemeinsamer Bauplan, Form und Bemalung je Wagen in HY.
// Der Rumpf hat freistehende Kotflügel mit echten Radhäusern, Kanäle zwischen Kotflügel und Mitte, eine angehobene Nase über dem Splitter
// und eingezogene Flanken über dem Unterboden; die Zelle (Cockpit und Motorhaube) sitzt als eigene Haut darauf.
// Tastet Flächen schnell ab: größte oder kleinste Lage auf der Karosserie, von oben, vorn, hinten oder der Seite gesehen
class Abtast{
 constructor(geos){this.D=[];for(const g of geos){const p=g.attributes.position.array;for(let i=0;i<p.length;i+=9)this.D.push(p.slice(i,i+9))}this.G={}}
 netz(a){if(this.G[a])return this.G[a];const [u,v]={oben:[0,2],vorn:[0,1],hinten:[0,1],links:[2,1],rechts:[2,1]}[a],m=new Map();for(const t of this.D){const U=[t[u],t[3+u],t[6+u]],W=[t[v],t[3+v],t[6+v]];for(let i=Math.floor(Math.min(...U)*20);i<=Math.floor(Math.max(...U)*20);i++)for(let j=Math.floor(Math.min(...W)*20);j<=Math.floor(Math.max(...W)*20);j++){const k=i*1000+j,q=m.get(k);q?q.push(t):m.set(k,[t])}}return this.G[a]=m}
 an(a,p,q){const [u,v,w,s]={oben:[0,2,1,1],vorn:[0,1,2,-1],hinten:[0,1,2,1],links:[2,1,0,-1],rechts:[2,1,0,1]}[a];let b=null;for(const t of this.netz(a).get(Math.floor(p*20)*1000+Math.floor(q*20))||[]){const x0=t[u],y0=t[v],x1=t[3+u]-x0,y1=t[3+v]-y0,x2=t[6+u]-x0,y2=t[6+v]-y0,d=x1*y2-x2*y1;if(Math.abs(d)<1e-9)continue;const i=((p-x0)*y2-(q-y0)*x2)/d,j=((q-y0)*x1-(p-x0)*y1)/d;if(i<-.002||j<-.002||i+j>1.002)continue;const z=t[w]+i*(t[3+w]-t[w])+j*(t[6+w]-t[w]);if(b===null||s*z>s*b){b=z;this.t=t}}return b}
 // Außennormale des zuletzt getroffenen Dreiecks
 normale(a){const t=this.t;if(!t)return[0,0,0];const x=t[3]-t[0],y=t[4]-t[1],z=t[5]-t[2],u=t[6]-t[0],v=t[7]-t[1],w=t[8]-t[2],n=[y*w-z*v,z*u-x*w,x*v-y*u],l=Math.hypot(...n)||1,[k,s]={oben:[1,1],vorn:[2,-1],hinten:[2,1],links:[0,-1],rechts:[0,1]}[a],f=(n[k]*s<0?-1:1)/l;return n.map(q=>q*f)}
}
const HYF={ // Grundform, je Wagen überschrieben; Kurven [z, Wert]
 Z:[-1.52,1.63],a:-2.44,e:2.14,rh:.385,vorn:[.36,.34],hinten:[.05,-.10],
 w:[[-2.44,.93],[-2.2,.985],[-1.5,1.0],[-1.10,1.0],[-1.05,.985],[-.92,.83],[-.5,.815],[0,.85],[.6,.92],[1.05,.985],[1.24,1.0],[2.14,.985]],
 u:[[-1.0,0],[-.85,.10],[-.2,.13],[.6,.06],[1.05,0]],
 f:[[-2.44,.43],[-2.2,.60],[-1.85,.745],[-1.5,.80],[-1.14,.765],[-.98,.69],[-.78,.57],[-.3,.53],[.4,.57],[.95,.71],[1.4,.80],[1.75,.80],[2.14,.74]],
 v:[[-2.44,.40],[-2.0,.50],[-1.6,.50],[-1.2,.42],[-.8,.38],[-.3,.46],[.8,.52],[1.5,.55],[2.14,.56]],
 n:[[-2.44,.41],[-2.0,.53],[-1.5,.605],[-1.0,.64],[-.5,.60],[.5,.58],[1.4,.58],[2.14,.58]],
 k:[[-2.44,.74],[-1.5,.80],[-.9,.74],[0,.72],[1.2,.80],[2.14,.82]],i:[[-2.44,.52],[-1.5,.56],[-.9,.58],[0,.60],[1.2,.52],[2.14,.50]],m:[[-2.44,.34],[-1.5,.36],[-.9,.40],[0,.45],[1.2,.30],[2.14,.26]],
 cz:-1.16,c:[[-1.16,.62],[-1.02,.68],[-.50,.955],[-.15,1.035],[.25,1.05],[.8,.98],[1.4,.82],[1.9,.68],[2.12,.62]],g:[[-1.16,.36],[-.9,.52],[-.4,.61],[.2,.60],[.9,.43],[1.5,.27],[2.12,.15]],spitz:.30,
 bm:[[-2.44,.30],[-2.0,.20],[-1.3,.09],[1.7,.10],[2.14,.36]],bo:[[-2.44,.13],[-1.9,.10],[1.9,.12],[2.14,.20]],dach:-.42};
function hyform(o){const [Z0,Z1]=o.Z,{a,e,rh:RR}=o,HM=.352,K=Object.fromEntries('wufvnkimcg'.split('').map(q=>[q,kurve(o[q])])),bm=kurve(o.bm),bo=kurve(o.bo),[sv,rv]=o.vorn,[sh,rq]=o.hinten,lv=Z0-RR-.02-a,lh=e-Z1-RR-.02;
 const bug=(x,y)=>sv*Math.pow(Math.min(1.02,Math.abs(x)),2.6)+rv*(y-.36)+(o.nase||0)*Math.min(1,Math.abs(x)),heck=(x,y)=>-sh*Math.pow(Math.min(1.02,Math.abs(x)),2.8)-rq*(y-.5),biege=(x,y,z)=>z+(z<a+lv?bug(x,y)*(1-(z-a)/lv):0)+(z>e-lh?heck(x,y)*(1-(e-z)/lh):0);
 const s3=t=>t*t*(3-2*t),ring=z=>{const v=Math.max(0,1-(z-a)/.10),h=Math.max(0,1-(e-z)/.07),ab=.035*v*v+.02*h*h,w=K.w(z)-.035*v*v-.02*h*h,B=bm(z);let Y=bo(z);for(const q of o.Z){const d=Math.abs(z-q);if(d<RR)Y=Math.max(Y,HM+Math.sqrt(RR*RR-d*d))}
  const F=Math.max(K.f(z)-ab,Y+.035),k=K.k(z),i=K.i(z),m=K.m(z),V=Math.min(K.v(z)-ab*.5,F-.004),N=K.n(z)-ab,u=K.u(z),ys=Y+(F-Y)*.42,p=[[0,B],[.21,B],[.41,B],[.60,B],[.60,Y],[.60+(w-u-.63)*.5,Y],[w-u-.03,Y],[w-u-.004,Y+.012],[w-u*.40,Y+(ys-Y)*.55],[w,ys]];
  for(const t of [.2,.4,.6,.8,1])p.push([k+(w-k)*Math.pow(Math.max(0,Math.cos(t*1.5708)),.62),ys+(F-ys)*Math.pow(Math.sin(t*1.5708),.85)]);
  for(const t of [.25,.5,.75,1])p.push([k+(i-k)*t,F+(V-F)*s3(t)]);for(const t of [.33,.67,1])p.push([i+(m-i)*t,V+(N-V)*s3(t)]);p.push([m*.5,N+.012],[0,N+.018]);return p};
 const S=new Set(),add=z=>{if(z>=a&&z<=e)S.add(Math.round(z*1000)/1000)};for(const q of [0,.02,.05,.10,.17,.26])add(a+q);for(const q of [0,.02,.07])add(e-q);for(const q of o.Z){add(q-RR-.003);add(q+RR+.003);for(let i=0;i<=14;i++)add(q-RR*.9999*Math.cos(i/14*Math.PI))}for(const q of [-1.10,-1.04,-.98,-.92,-.86])add(q-1.52*0+Z0+1.52);
 let zs=[...S].sort((p,q)=>p-q);zs=zs.flatMap((z,i)=>{const n=i<zs.length-1?Math.ceil((zs[i+1]-z)/.10):1;return Array.from({length:n},(_,j)=>z+(j?(zs[i+1]-z)*j/n:0))});
 const pos=[],idx=[],R=zs.map(z=>{const h=ring(z);return h.concat(h.slice(1,-1).reverse().map(([x,y])=>[-x,y]))}),n=R[0].length;R.forEach((q,i)=>q.forEach(([x,y])=>pos.push(x,y,biege(x,y,zs[i]))));
 for(let i=0;i<zs.length-1;i++)for(let j=0;j<n;j++){const p=i*n+j,q=i*n+(j+1)%n;j<n/2?idx.push(p,q,p+n,q,q+n,p+n):idx.push(p,q,q+n,p,q+n,p+n)}
 // Bug und Heck: Spalten von der Unterkante zur Oberkante, damit die Öffnung unter der Nase frei bleibt
 for(const [z,fn,um] of [[zs[0],bug,1],[zs[zs.length-1],heck,0]]){const r=ring(z),rand=r.slice(6,15),oben=r.slice(14),N=rand.length-1,yo=x=>{for(let i=0;i<oben.length-1;i++)if(x<=oben[i][0]+1e-9&&x>=oben[i+1][0]-1e-9){const [p,q]=[oben[i],oben[i+1]];return p[0]===q[0]?p[1]:q[1]+(p[1]-q[1])*(x-q[0])/(p[0]-q[0])}return oben[0][1]},kx=oben[0][0],col=[];
  for(const x of [0,.10,.21,.31,.41,.50,.60,.6001,.66,.72,kx].filter(x=>x<=kx)){const yb=x<=.60?r[0][1]:r[4][1],yt=yo(x);col.push(Array.from({length:N+1},(_,j)=>[x,yb+(yt-yb)*j/N]))}
  const l=col[col.length-1];for(const t of [.35,.7,1])col.push(rand.map(([x,y],j)=>[l[j][0]+(x-l[j][0])*t,l[j][1]+(y-l[j][1])*t]));
  for(const s of [1,-1]){const b=pos.length/3;for(const c of col)for(const [x,y] of c)pos.push(s*x,y,z+fn(x,y));for(let i=0;i<col.length-1;i++)for(let j=0;j<N;j++){const A=b+i*(N+1)+j,B=A+1,C=A+N+1,D=C+1;(s>0)===!!um?idx.push(A,B,D,A,D,C):idx.push(A,D,B,A,C,D)}}}
 const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));G.setIndex(idx);
 const rumpf=kanten(G,42),P=rumpf.attributes.position,Q=rumpf.attributes.normal,nk=new THREE.Vector3();for(let i=0;i<P.count;i+=3)for(const [h,z0,s] of [[bug,zs[0],-1],[heck,zs[zs.length-1],1]])if([0,1,2].every(j=>Math.abs(P.getZ(i+j)-z0-h(P.getX(i+j),P.getY(i+j)))<1e-4))for(let j=0;j<3;j++){const x=P.getX(i+j),y=P.getY(i+j);nk.set(-(h(x+.01,y)-h(x-.01,y))/.02,-(h(x,y+.01)-h(x,y-.01))/.02,1).multiplyScalar(s).normalize();Q.setXYZ(i+j,nk.x,nk.y,nk.z)}
 // Zelle: vorn spitz zulaufende Scheibe, hinten die schmale Motorhaube
 const c0=o.cz,c1=o.c[o.c.length-1][0],kz=[...stufen(c0,c0+.24,4),...stufen(c0+.24,.3,12).slice(1),...stufen(.3,c1,14).slice(1)],T=11,kp=[],ki=[];
 for(const z of kz){const g=K.g(z),t=K.c(z),D=Math.min(K.v(z),K.n(z))-.07,q=Array.from({length:T},(_,j)=>{const w=j/(T-1)*1.5708;return[g*Math.pow(Math.max(0,Math.cos(w)),.80),D+(t-D)*Math.pow(Math.sin(w),.80)]});q[T-1][0]=0;for(const [x,y] of q.concat(q.slice(0,-1).reverse().map(([x,y])=>[-x,y])))kp.push(x,y,z+o.spitz*x*x/.36*Math.max(0,Math.min(1,(.1-z)/(.1-c0))))}
 const m=2*T-1;for(let i=0;i<kz.length-1;i++)for(let j=0;j<m-1;j++){const p=i*m+j;j<T-1?ki.push(p,p+1,p+m,p+1,p+1+m,p+m):ki.push(p,p+1,p+1+m,p,p+1+m,p+m)}
 const kg=new THREE.BufferGeometry();kg.setAttribute('position',new THREE.Float32BufferAttribute(kp,3));kg.setIndex(ki);
 return{rumpf,kanzel:kanten(kg,50),K,bug,heck}}
// Hilfen zum Bemalen: p, s malen auf den Lack (beide Seiten); auf legt eine scharf begrenzte Fläche auf die Karosserie
function malhilfe(X,o,L,t,l){const ab=new Abtast([X.rumpf,X.kanzel,...(X.nase?[X.nase]:[])]),letzt={},an=(a,p,q,vor=0)=>{let v=ab.an(a,p,q);if(v===null)v=letzt[a]??{oben:.5,vorn:o.a+.3,hinten:o.e,links:-.9,rechts:.9}[a];letzt[a]=v;return v+vor*(a==='vorn'||a==='links'?-1:1)};
 const um=(b,p)=>b==='oben'?p.map(([z,x])=>[z,-x]):spiegeln(p),V=(x,y)=>an('vorn',x,y),H=(x,y)=>an('hinten',x,y),Y=(x,z)=>an('oben',x,z);
 const lage=(a,p,q,vor)=>{ab.t=null;const w=an(a,p,q),n=ab.normale(a),r=a==='oben'?[p,w,q]:a==='vorn'||a==='hinten'?[p,q,w]:[w,q,p];return r.map((c,i)=>c+n[i]*vor)};
 // Fläche mit Umriss in Ansicht a: vorn/hinten [x, y], oben [x, z], seiten [z, y]; wird fein geteilt und aufgelegt
 const auf=(a,f,p,T=t,vor=.011,flach)=>{const R=a==='seiten'?[['links',p],['rechts',p]]:[[a,p],[a,p.map(([x,y])=>[-x,y])]];for(const [w,u] of R){const g=new THREE.ShapeGeometry(new THREE.Shape(u.map(q=>new THREE.Vector2(...q)))),q=g.attributes.position,D=[];for(let i=0;i<g.index.count;i+=3)D.push([0,1,2].map(j=>[q.getX(g.index.getX(i+j)),q.getY(g.index.getX(i+j))]));const aus=[];
   while(D.length){const d=D.pop(),e=[0,1,2].map(j=>Math.hypot(d[j][0]-d[(j+1)%3][0],d[j][1]-d[(j+1)%3][1])),j=e.indexOf(Math.max(...e));if(e[j]>.042){const A=d[j],B=d[(j+1)%3],C=d[(j+2)%3],M=[(A[0]+B[0])/2,(A[1]+B[1])/2];D.push([A,M,C],[M,B,C])}else for(const z of d)aus.push(...(flach?[z[0],z[1],o.a+X.bug(z[0],z[1])-vor]:lage(w,z[0],z[1],vor)))}
   const h=new THREE.BufferGeometry();h.setAttribute('position',new THREE.Float32BufferAttribute(aus,3));T.geo(kanten(h,60),f)}};
 // Linie auf der Karosserie, gleiche Ansichten wie auf
 const linie=(a,f,r,p,T=t,vor=.008)=>{for(const s of [1,-1])for(let k=0;k<p.length-1;k++){const w=a==='seiten'?(s>0?'rechts':'links'):a,m=a==='seiten'?1:s,n=Math.max(1,Math.ceil(Math.hypot(p[k+1][0]-p[k][0],p[k+1][1]-p[k][1])/.10)),q=i=>lage(w,m*(p[k][0]+(p[k+1][0]-p[k][0])*i/n),p[k][1]+(p[k+1][1]-p[k][1])*i/n,vor);for(let i=0;i<n;i++)T.stab(f,q(i),q(i+1),r);if(p.every(q=>q[0]===0)&&a!=='seiten'&&s>0&&k===p.length-2)return}};
 const M={L,l,t,V,H,Y,auf,linie,F:(x,y)=>o.a+X.bug(x,y),seite:(s,z,y)=>an(s>0?'rechts':'links',z,y),p:(b,f,p)=>{L.flaeche(b,f,p);if(b!=='seiten')L.flaeche(b,f,um(b,p))},s:(b,f,w,p)=>{L.strich(b,f,w,p);if(b!=='seiten')L.strich(b,f,w,um(b,p))},
  led:(p,r,f=0xf4faff)=>linie('vorn',f,r,p,l,.020),rot:(p,r)=>linie('hinten',0xff2a20,r,p,l,.010),
  punkt:(x,y,r,f=0xf4faff)=>{for(const s of [-1,1]){const g=new THREE.SphereGeometry(r,8,5);g.scale(1,1,.5);g.translate(s*x,y,V(s*x,y)-.018);l.geo(g,f)}},
  // Lamellen über einer Öffnung im Kotflügel
  kiemen:(x,b,zs,f=0x0d0f11,h=.03)=>{for(const s of [-1,1])for(const z of zs){const y=Y(s*x,z);t.kiste(f,s*x-b/2,s*x+b/2,y+.002,y+h*.4,z-.03,z+.028,.40)}},
  brett:(f,p,y,d,T=t)=>{const g=new THREE.ExtrudeGeometry(new THREE.Shape(p.map(([x,z])=>new THREE.Vector2(x,-z))),{depth:d,bevelEnabled:false});g.rotateX(-Math.PI/2);g.translate(0,y,0);T.geo(g,f)},
  // Oval oder Kreis auf der Karosserie, etwa Tankdeckel
  scheibe:(s,z,y,r,f)=>{const g=new THREE.CylinderGeometry(r,r,.012,18);g.rotateZ(Math.PI/2);g.translate(M.seite(s,z,y)+s*.004,y,z);t.geo(g,f)}};
 return M}
const HY={
 // Länge laut Simulator 4,50 m, aus Simons Seitenfoto gemessen rund 4,65 m; Breite 1,965 m; Radstand aus dem Foto 3,03 m
 'Aston Martin Valkyrie':{nr:'009',rad:'Valkyrie',grund:'#0c4f48',matt:.30,Z:[-1.50,1.53],a:-2.34,e:2.02,rh:.376,vorn:[.24,.42],nase:.06,hinten:[.10,.10],zf:[1.25,.52],
  w:[[-2.34,.90],[-2.1,.955],[-1.5,.982],[-1.14,.975],[-1.05,.93],[-.95,.78],[-.70,.74],[-.2,.84],[.5,.93],[1.0,.975],[2.02,.95]],u:[[-1.05,0],[-.85,.14],[-.3,.26],[.4,.24],[1.0,.04]],
  f:[[-2.34,.39],[-2.15,.52],[-1.85,.685],[-1.5,.765],[-1.24,.75],[-1.05,.68],[-.88,.56],[-.55,.53],[-.1,.57],[.5,.60],[1.0,.72],[1.45,.79],[1.75,.755],[2.02,.64]],
  v:[[-2.34,.37],[-2.0,.455],[-1.74,.52],[-1.64,.48],[-1.46,.22],[-.86,.20],[-.62,.34],[-.30,.50],[.4,.55],[1.0,.53],[2.02,.47]],n:[[-2.34,.375],[-2.0,.475],[-1.6,.575],[-1.3,.62],[-.9,.58],[0,.56],[1.0,.55],[2.02,.50]],
  k:[[-2.34,.72],[-1.5,.79],[-.9,.70],[0,.72],[1.2,.80],[2.02,.80]],i:[[-2.34,.52],[-1.7,.56],[-1.4,.61],[-.9,.60],[-.3,.62],[1.2,.52],[2.02,.48]],m:[[-2.34,.40],[-1.7,.50],[-1.4,.40],[-.9,.44],[0,.46],[1.2,.28],[2.02,.22]],
  cz:-1.42,c:[[-1.42,.605],[-1.2,.70],[-.75,.915],[-.35,.985],[.05,.99],[.5,.925],[1.1,.765],[1.7,.605],[2.0,.54]],g:[[-1.42,.22],[-1.15,.38],[-.7,.51],[-.2,.55],[.4,.47],[1.1,.29],[1.7,.16],[2.0,.09]],spitz:.42,dach:-.62,
  bm:[[-2.34,.30],[-2.0,.24],[-1.3,.10],[1.5,.10],[2.02,.40]],bo:[[-2.34,.17],[-1.9,.11],[1.8,.14],[2.02,.26]],hutze:[-.50,.10,.115,1.035],
  mal(M){const {L,l,t}=M,N='#c9e01c',NZ=0xc9e01c,D='#0a2a29',H1='#2f8a7e',H2='#176459',K='#0b0d0e';
   // Rautenmuster in Grüntönen
   const raute=(b,c,s,k)=>{for(let i=-9;i<10;i++)for(let j=-9;j<10;j++){const x=(i+j)*s,y=(i-j)*s*k,f=[D,null,H1,null,H2,D,null][((i*2+j*3)%7+7)%7];if(f)L.flaeche(b,f,[[x-s,y+c],[x,y+s*k+c],[x+s,y+c],[x,y-s*k+c]])}};raute('oben',0,.24,.75);raute('seiten',.5,.24,.75);raute('vorn',.4,.20,.8);
   L.flaeche('oben',D,[[-2.6,-.34],[-1.40,-.46],[-1.1,-.50],[-.6,-.56],[.8,-.44],[2.1,-.20],[2.1,.20],[.8,.44],[-.6,.56],[-1.1,.50],[-1.40,.46],[-2.6,.34]]);L.flaeche('vorn',D,[[-.35,.6],[.35,.6],[.33,.2],[-.33,.2]]);
   // Startnummer auf der Nase
   L.flaeche('oben','#d92c40',[[-1.93,-.20],[-1.73,-.20],[-1.73,.20],[-1.93,.20]]);L.flaeche('oben','#f4f6f6',[[-1.73,-.20],[-1.65,-.20],[-1.65,.20],[-1.73,.20]]);L.text('oben','009',-1.83,0,.19,'#f6f7f7',{dreh:90});L.text('oben','OVAL 1,5',-1.98,0,.075,'#f4f6f6',{dreh:90});
   // Kanäle zwischen Kotflügel und Zelle, neongelb umrandet
   M.auf('oben',0x060708,[[.47,-1.66],[.60,-1.60],[.66,-1.28],[.68,-1.02],[.70,-.84],[.62,-.66],[.56,-.60],[.47,-.88],[.43,-1.30]]);M.linie('oben',NZ,.011,[[.68,-.98],[.655,-1.28],[.60,-1.60],[.55,-1.67],[.47,-1.66],[.42,-1.42]],t,.012);
   M.linie('oben',NZ,.009,[[.36,-2.27],[.42,-1.95],[.47,-1.66]]);M.linie('vorn',NZ,.012,[[.33,.335],[.55,.335],[.90,.37]]);M.linie('oben',NZ,.009,[[.43,-.93],[.50,-.62],[.555,-.20],[.53,.20],[.44,.75]],t,.008);
   // Scheinwerfer: schwarze Tropfen mit Punktraster in fünf Reihen
   M.auf('vorn',0x0a0c0d,[[.60,.50],[.63,.60],[.72,.665],[.84,.67],[.92,.62],[.93,.52],[.86,.43],[.76,.405],[.66,.42]]);[[.68,.79,.645,4],[.655,.885,.600,6],[.66,.885,.555,6],[.69,.87,.510,5],[.73,.835,.465,3]].forEach(([a,b,y,n])=>{for(let i=0;i<n;i++)M.punkt(a+(b-a)*i/(n-1),y,.0155,0xfff6e2)});
   // Öffnungen oben auf den Kotflügeln, vorn und hinten
   M.auf('oben',0x070809,[[.68,-1.60],[.73,-1.68],[.84,-1.68],[.88,-1.60],[.88,-1.36],[.83,-1.29],[.73,-1.29],[.68,-1.36]]);M.kiemen(.78,.17,[-1.55,-1.45],0x14181a);M.auf('oben',0x070809,[[.64,1.36],[.90,1.34],[.90,1.70],[.62,1.68]]);
   // Flanke: dunkler Unterboden, Luftauslass hinter dem Vorderrad, Öffnung vor dem Hinterrad
   L.flaeche('seiten',K,[[-1.10,.62],[-.80,.53],[-.62,.44],[-.50,.18],[1.1,.18],[1.1,0],[-1.15,0]]);L.flaeche('seiten',K,[[-.62,.46],[-.30,.50],[.0,.36],[.62,.24],[1.02,.24],[.95,.16],[-.52,.16]]);L.flaeche('seiten','#d92c40',[[.42,.42],[.78,.42],[.75,.20],[.40,.20]]);L.text('seiten','009',.585,.31,.20,'#f6f7f7');L.flaeche('seiten','#f1f3f3',[[.20,.36],[.40,.36],[.40,.20],[.20,.20]]);
   L.strich('seiten',N,.014,[[-.92,.62],[-.40,.60],[.3,.63],[.55,.60]]);L.text('seiten','SPEEDWAY',-.80,.33,.07,'#cfe9e2');L.flaeche('seiten','#e9b81c',[[.56,.60],[.86,.655],[.86,.60],[.56,.55]]);
   for(const s of [-1,1]){const g=new THREE.CylinderGeometry(.052,.052,.02,18);g.rotateZ(Math.PI/2-s*.75);g.translate(s*.455,.80,.12);t.geo(g,0xd8dcde)}
   // Frontflügel: breite Klappe unter der Nase, zwei Stützen, hochgezogene Ecken
   M.brett(0x101314,[...stufen(-.92,.92,14).map(x=>[x,M.V(x*.8,.34)-.02+.05*Math.abs(x)]),[.92,-1.98],[-.92,-1.98]],.165,.014);for(const s of [-1,1]){t.platte(0x101314,s*.085,.012,[[-2.40,.08],[-2.24,.31],[-2.05,.30],[-2.14,.08]]);t.platte(0x173f3a,s*.955,.014,[[-2.30,.07],[-2.18,.30],[-1.92,.34],[-1.90,.07]])}
   // Heck: ovale Leuchten mit Punktraster
   M.auf('hinten',0x08090a,[[.62,.53],[.66,.58],[.86,.58],[.92,.53],[.88,.46],[.66,.46]]);for(const y of [.545,.505])for(let i=0;i<5;i++)for(const s of [-1,1])l.kiste(0xff2a20,s*(.68+i*.045)-.013,s*(.68+i*.045)+.013,y-.008,y+.008,M.H(s*(.68+i*.045),y)+.004,M.H(s*(.68+i*.045),y)+.018)},
  hinten2(M){const {t}=M,S=0x101314,N=0xc9e01c,G=0x176459;for(const s of [-1,1]){t.platte(G,s*.955,.024,[[1.66,.70],[1.80,1.075],[2.34,1.11],[2.34,.42],[2.22,.34],[2.10,.44],[2.0,.62]]);t.stab(N,[s*.955,.72,1.66],[s*.955,1.078,1.80],.011).stab(N,[s*.955,1.078,1.80],[s*.955,1.113,2.34],.011)}
   flosse(t,0x0c3a36,[[.32,.945],[.80,1.045],[1.66,1.07],[1.60,.86],[1.70,.60],[1.0,.72]],.028);t.stab(N,[0,.948,.32],[0,1.05,.80],.009).stab(N,[0,1.05,.80],[0,1.075,1.66],.009);
   fluegel(t,2.02,.93,.95,.32);for(const s of [-1,1]){t.platte(S,s*.31,.014,[[1.80,.58],[1.98,.94],[1.96,1.07],[2.34,1.09],[2.36,.96],[2.12,.92],[2.02,.50]]).platte(S,s*.63,.012,[[1.98,.92],[1.96,1.06],[2.34,1.08],[2.36,.95]])}},
  diff:3,spiegel:[.66,.86,-.95,0xc9e01c]},
 // 5,00 x 2,08 x 1,18 m, Radstand 3,045 m; Fassung ab 2024 mit Heckflügel
 'Peugeot 9X8':{nr:'94',rad:'Peugeot',grund:'#eceeec',matt:.34,Z:[-1.52,1.525],a:-2.36,e:2.12,vorn:[.20,.16],hinten:[.02,0],
  w:[[-2.36,.95],[-2.1,1.0],[-1.5,1.02],[-1.10,1.02],[-1.02,.99],[-.90,.86],[-.4,.85],[.3,.90],[1.0,1.01],[1.24,1.025],[2.12,1.0]],u:[[-1.0,0],[-.8,.10],[-.1,.16],[.6,.10],[1.0,0]],
  f:[[-2.36,.60],[-2.2,.70],[-1.9,.80],[-1.5,.845],[-1.15,.82],[-1.0,.74],[-.80,.60],[-.3,.56],[.3,.60],[.9,.73],[1.4,.82],[1.75,.825],[2.12,.78]],
  v:[[-2.36,.47],[-2.0,.555],[-1.6,.56],[-1.2,.47],[-.85,.36],[-.3,.46],[.5,.53],[1.2,.55],[2.12,.54]],n:[[-2.36,.47],[-2.0,.575],[-1.5,.645],[-1.0,.67],[-.5,.62],[.5,.60],[1.4,.58],[2.12,.54]],
  k:[[-2.36,.84],[-1.5,.84],[-.9,.76],[0,.75],[1.2,.83],[2.12,.85]],i:[[-2.36,.62],[-1.5,.60],[-.9,.60],[0,.62],[1.2,.55],[2.12,.56]],m:[[-2.36,.42],[-1.5,.40],[-.9,.44],[0,.46],[1.2,.36],[2.12,.34]],
  cz:-1.16,c:[[-1.16,.655],[-1.0,.73],[-.52,.985],[-.2,1.06],[.2,1.07],[.7,1.01],[1.3,.84],[1.8,.69],[2.10,.60]],g:[[-1.16,.36],[-.9,.52],[-.4,.60],[.2,.59],[.9,.44],[1.5,.32],[2.10,.24]],spitz:.30,dach:-.44,
  bm:[[-2.36,.33],[-2.0,.24],[-1.3,.09],[1.7,.10],[2.12,.40]],bo:[[-2.36,.12],[-1.9,.10],[1.9,.12],[2.12,.18]],zf:[.72,.36],
  mal(M){const {L,l,t}=M,N='#c6e01e',NZ=0xc6e01e,K='#101214',G='#3b4145',H='#8b9395';let z=11;const q=()=>(z=z*16807%2147483647)/2147483647;
   // Splittertarnung in Weiß, Grau und Neongelb
   const splitter=(b,n,x0,x1,y0,y1)=>{for(let i=0;i<n;i++){const x=x0+q()*(x1-x0),y=y0+q()*(y1-y0),a=.14+q()*.30,h=.04+q()*.11,d=(q()-.5)*.24,f=[G,N,H,G,'#f7f8f7','#f7f8f7',N][q()*7|0];L.flaeche(b,f,[[x,y],[x+a*.6,y+h+d*.4],[x+a,y+d],[x+a*.35,y-h*.5+d*.5]])}};splitter('oben',120,-2.3,2.2,-1,1);splitter('seiten',70,-1.9,2.1,.35,1.1);
   L.flaeche('oben',K,[[-1.70,-.30],[-1.10,-.44],[-1.10,.44],[-1.70,.30]]);L.flaeche('oben','#df2f3a',[[-1.98,-.20],[-1.76,-.20],[-1.76,.20],[-1.98,.20]]);L.text('oben','94',-1.87,0,.22,'#f7f8f7',{dreh:90});L.text('oben','SPEEDWAY',-2.13,0,.105,G,{dreh:90});
   // schwarze Leuchtenflächen bis auf den Kotflügel, je drei schräge Krallen
   M.auf('vorn',0x0a0c0e,[[.58,.50],[.66,.63],[.80,.70],[.955,.70],[.96,.18],[.80,.18],[.68,.30]]);for(let i=0;i<3;i++){const x=.675+i*.095;M.led([[x+.025,.60+i*.025],[x-.005,.45+i*.012],[x+.035,.30]],.0135);M.led([[x+.045,.60+i*.025],[x+.015,.45+i*.012],[x+.055,.30]],.006)}
   for(const s of [-1,1]){M.brett(NZ,[[s*.70,M.V(.72,.24)-.10],[s*1.0,M.V(.94,.24)-.02],[s*1.02,-1.94],[s*.80,-2.06]],.215,.030);t.platte(0x101214,s*1.0,.014,[[-2.22,.07],[-2.14,.24],[-1.93,.28],[-1.93,.07]])}
   // breites Maul mit Kühlergitter und Zeichen
   M.brett(0x0d0f11,[...stufen(-.60,.60,8).map(x=>[x,M.V(x,.40)+.05]),[.60,-1.95],[-.60,-1.95]],.30,.012);t.kiste(0x08090a,-.60,.60,.10,.31,-2.0,-1.97);t.kiste(0x2a2e31,-.075,.075,.12,.30,M.V(0,.40)+.02,M.V(0,.40)+.04);
   M.auf('oben',0x070809,[[.70,-1.72],[.92,-1.70],[.92,-1.28],[.70,-1.26]]);M.kiemen(.81,.21,[-1.64,-1.54,-1.44,-1.34],0x1b1f22);M.auf('oben',0x070809,[[.72,1.44],[.92,1.44],[.92,1.80],[.72,1.80]]);M.kiemen(.82,.19,[1.50,1.60,1.70],0x1b1f22);M.auf('oben',0x070809,[[.52,-1.10],[.62,-1.06],[.64,-.72],[.54,-.66]]);
   L.flaeche('seiten',K,[[-1.12,.70],[-.86,.62],[-.80,.42],[-.50,.20],[1.1,.20],[1.1,0],[-1.12,0]]);L.flaeche('seiten',K,[[.30,.20],[.44,.56],[.98,.62],[1.08,.45],[1.08,.10]]);for(let i=0;i<7;i++)L.strich('seiten','#4a5054',.012,[[.52+i*.06,.60],[.52+i*.06,.50]]);
   L.flaeche('seiten','#df2f3a',[[.20,.47],[.50,.47],[.50,.23],[.20,.23]]);L.text('seiten','94',.35,.35,.21,'#f7f8f7');L.text('seiten','SPEEDWAY',-.32,.42,.085,G);L.flaeche('seiten',K,[[1.93,.78],[2.6,.78],[2.6,0],[1.93,0]]);
   // seitliche Schlitze der Zelle und Tankdeckel
   for(let i=0;i<6;i++)L.strich('seiten',K,.022,[[.36+i*.055,.70],[.29+i*.055,.88]]);
   // Heck: offen, je drei senkrechte rote Krallen
   M.auf('hinten',0x0a0c0e,[[.60,.76],[.98,.76],[.98,.20],[.60,.20]]);for(let i=0;i<3;i++){const x=.69+i*.10;for(const s of [-1,1])t.kiste(0x0a0c0e,s*x-.030,s*x+.030,.20,.70,2.10,2.30);M.l.kiste}
   for(const s of [-1,1])for(let i=0;i<3;i++){const x=s*(.69+i*.10);l.stab(0xff2a20,[x,.70,2.285],[x,.62,2.315],.016).stab(0xff2a20,[x,.62,2.315],[x,.22,2.305],.016)}},
  hinten2(M){const {t}=M,S=0x101214,N=0xc6e01e;for(const s of [-1,1]){t.platte(S,s*.60,.03,[[1.86,.56],[2.02,.70],[2.10,.97],[2.36,.99],[2.40,.93],[2.26,.72],[2.24,.42]]);t.platte(S,s*1.0,.022,[[2.06,.80],[2.12,1.03],[2.46,1.06],[2.50,.86],[2.36,.74],[2.32,.20],[2.18,.20],[2.18,.70]]);t.stab(0x0a0c0e,[s*1.0,.86,2.50],[s*1.0,1.05,2.465],.014);M.l.stab(0xff2a20,[s*1.0,.87,2.512],[s*1.0,1.04,2.478],.009)}
   fluegel(t,2.12,.985,1.0,.32);t.kiste(N,-.98,.98,1.034,1.046,2.40,2.44);t.kiste(S,-.62,.62,.52,.55,2.10,2.30).kiste(S,-.98,.98,.17,.23,2.26,2.32);t.kiste(0x16191b,-.17,.17,.20,.30,2.30,2.36);for(const s of [-1,1])t.stab(0x6c7276,[s*.10,.36,2.05],[s*.62,.42,1.9],.010).stab(0x6c7276,[s*.10,.42,2.08],[s*.62,.34,2.2],.009);t.kiste(0x0b0c0e,-.16,.16,.26,.48,1.96,2.10);
   // Flosse: beginnt schon auf dem Dach und fällt zum Heck hin ab
   t.geo(haut(stufen(-.32,.62,8),z=>{const h=1.145-.05*Math.max(0,z),b=.10*(1-Math.max(0,z)*1.2);return[[0,.95],[b*1.25,.95],[b,h-.03],[b*.7,h],[0,h]]}),S);flosse(t,S,[[-.30,1.12],[-.28,1.165],[.30,1.175],[1.10,1.03],[2.05,.86],[2.12,.56],[1.2,.70]],.036)},
  diff:2,spiegel:[.88,.845,-1.02,0x101214]},
 // 5,10 x 2,00 x 1,06 m, Radstand 3,148 m
 'Porsche 963':{nr:'6',rad:'P963',grund:'#f4f4f1',matt:.27,vorn:[.40,.30],hinten:[.02,0],hutze:[-.12,.95,.15,1.165],zf:[.80,.60],
  mal(M){const {L,l,t}=M,P='#dc2430',K='#101114',W='#f4f4f1';
   // rote Bahn auf der Nase mit feinen weißen Streifen, hinten ganz rot mit schwarzen Linien
   L.flaeche('oben',P,[[-2.42,-.27],[-1.14,-.42],[-.75,-.70],[-.66,-1.05],[2.65,-1.05],[2.65,1.05],[-.66,1.05],[-.75,.70],[-1.14,.42],[-2.42,.27]]);for(let i=-5;i<6;i++)L.strich('oben',W,.012,[[-2.40,i*.046],[-1.10,i*.072]]);L.flaeche('seiten',P,[[-.80,1.35],[-.86,.70],[-.62,.52],[-.60,.10],[2.65,.1],[2.65,1.35]]);
   for(const [a,b] of [[.10,.10],[.22,.24],[.35,.42]])M.s('oben',K,.022,[[-.36,a],[.5,a*1.05],[2.2,b]]);M.s('oben',K,.026,[[.0,.50],[.9,.62],[1.25,.98]]);M.s('oben',K,.022,[[.9,.40],[1.5,.55],[2.15,.72]]);
   L.strich('seiten',K,.024,[[.10,.62],[.62,.62],[.98,.44],[1.05,.28]]);L.strich('seiten',K,.020,[[.30,.72],[.92,.80],[1.4,.90]]);
   // schwarze Flanke hinter dem Vorderrad
   L.flaeche('seiten',K,[[-1.10,.66],[-.72,.60],[-.30,.50],[.10,.44],[.42,.26],[.95,.20],[.95,0],[-1.12,0]]);M.p('oben',K,[[-1.02,.66],[-.72,.60],[-.45,.72],[.05,.96],[-1.0,1.05]]);L.flaeche('seiten','#2b2e33',[[-.92,.52],[-.70,.50],[-.66,.22],[-.90,.22]]);
   // Kotflügel: rotes Feld mit schwarzer Öffnung und Lamellen, hinten weiß umrandet
   M.auf('oben',0xdc2430,[[.70,-1.98],[.90,-1.98],[.92,-1.66],[.68,-1.66]],t,.008);M.auf('oben',0x08090b,[[.68,-1.72],[.92,-1.72],[.92,-1.24],[.70,-1.24]]);M.kiemen(.80,.17,[-1.92,-1.86,-1.80],0x101114,.02);M.auf('oben',0xf4f4f1,[[.68,1.40],[.93,1.40],[.93,1.88],[.68,1.88]],t,.008);M.auf('oben',0x08090b,[[.70,1.54],[.91,1.54],[.91,1.86],[.70,1.86]]);M.kiemen(.80,.16,[1.44,1.49],0x101114,.02);
   // Scheinwerfer: flaches dunkles Glas, innen spitz; darin zwei Blöcke mit je zwei Lichtbalken, zusammen die vier Punkte
   M.auf('vorn',0x0a0d12,[[.435,.392],[.52,.455],[.60,.480],[.925,.520],[.945,.500],[.905,.392],[.80,.378]]);
   for(const [p,f,v] of [[[[.555,.392],[.60,.468],[.735,.484],[.725,.390]],0x6aa2ff,.018],[[[.755,.390],[.765,.488],[.905,.505],[.880,.396]],0x6aa2ff,.018],
    [[[.580,.434],[.602,.464],[.732,.480],[.728,.446]],0xf2f8ff,.026],[[[.558,.393],[.574,.421],[.727,.428],[.723,.392]],0xf2f8ff,.026],[[[.763,.450],[.767,.484],[.902,.501],[.892,.462]],0xf2f8ff,.026],[[[.757,.392],[.761,.429],[.885,.439],[.877,.398]],0xf2f8ff,.026]])M.auf('vorn',f,p,l,v);
   M.p('vorn',K,[[0,.325],[.46,.345],[.80,.372],[.80,.10],[0,.10]]);M.p('vorn',P,[[.80,.372],[1.05,.41],[1.05,.10],[.80,.10]]);L.flaeche('seiten',P,[[-2.6,.40],[-1.94,.40],[-1.94,.10],[-2.6,.10]]);
   L.text('seiten','6',1.93,.62,.17,W);L.text('seiten','SPEEDWAY',.70,.55,.075,W);L.text('oben','6',-1.72,0,.24,W,{dreh:90,rand:[[K,.03]]});M.s('oben','#101114',.0,[[0,0],[0,0]]);
   for(const s of [-1,1]){// Luftauslässe neben der Motorhaube
    t.geo(haut(stufen(1.02,1.75,6),z=>{const h=M.Y(.25,z)+.075*Math.sin(Math.min(1,(1.75-z)/.55)*1.5),b=.075*Math.min(1,(1.78-z)/.3);return[[0,.55],[b,.55],[b,h-.02],[b*.6,h],[0,h]]}).translate(s*.27,0,0),0x101114)}
   L.flaeche('hinten',K,[[-1.05,.50],[1.05,.50],[1.05,0],[-1.05,0]]);l.stab(0xff2a24,[-.93,.60,2.17],[.93,.60,2.17],.011)},
  hinten2(M){const {t}=M,S=0x101114;for(const s of [-1,1])t.platte(S,s*.975,.030,[[1.98,.34],[2.06,.72],[2.22,.90],[2.24,1.15],[2.50,1.17],[2.53,.80],[2.46,.62],[2.46,.10],[2.10,.10]]);fluegel(t,2.20,1.045,.97,.30);t.kiste(0xb9bec4,-.955,.955,1.088,1.096,2.42,2.50);flosse(t,S,[[.70,1.02],[1.15,1.17],[1.95,1.17],[1.98,.78],[2.10,.60],[1.2,.80]],.030);t.kiste(S,-.95,.95,.10,.40,2.16,2.22);t.kiste(S,-.42,.42,.08,.30,2.40,2.44)},
  diff:3,spiegel:[.88,.845,-1.02,0x15171a]},
 // Tarnlack nach den Bildern; Maße nach Reglement geschätzt
 'Ford GT41':{nr:'65',rad:'GT41',grund:'#1144b8',matt:.36,vorn:[.34,.30],hinten:[.02,0],hutze:[-.16,.95,.17,1.175],zf:null,
  f:[[-2.44,.44],[-2.2,.62],[-1.85,.765],[-1.5,.815],[-1.14,.78],[-.98,.70],[-.78,.58],[-.3,.53],[.4,.57],[.95,.71],[1.4,.81],[1.75,.81],[2.14,.75]],n:[[-2.44,.42],[-2.0,.52],[-1.5,.59],[-1.0,.63],[-.5,.60],[.5,.58],[1.4,.58],[2.14,.58]],
  c:[[-1.16,.61],[-1.02,.67],[-.50,.945],[-.15,1.04],[.25,1.06],[.8,1.0],[1.4,.84],[1.9,.69],[2.12,.62]],
  mal(M){const {L,l,t}=M,K='#0c0e10';let q=77;const r=()=>(q=q*16807%2147483647)/2147483647,g=L.g;
   // Tarnmuster aus kurzen hellblauen Winkeln
   for(let i=0;i<4600;i++){const x=r()*L.b,y=r()*L.h,a=Math.round(r()*7)*Math.PI/8,w=(.05+r()*.11)*L.s;g.save();g.translate(x,y);g.rotate(a);g.fillStyle=r()<.62?'#4a98f5':'#0b2c8a';g.fillRect(0,0,w,.020*L.s);if(r()<.6)g.fillRect(0,0,.020*L.s,w*.6);g.restore()}
   // Scheinwerfer: schwarzer Keil mit zwei Reihen Punkten, darüber orange Blinker
   M.auf('vorn',0x0b0d0f,[[.54,.44],[.60,.545],[.72,.60],[.95,.665],[.955,.52],[.76,.43]]);for(const [k,y0] of [[0,.475],[1,.53]])for(let i=0;i<4;i++)M.punkt(.625+i*.078+k*.012,y0+i*.021,.022,0xf6fbff);M.led([[.66,.592],[.90,.655]],.007,0xff8a1c);
   M.auf('oben',0x07080a,[[.68,-1.70],[.90,-1.70],[.92,-1.26],[.70,-1.26]]);M.kiemen(.80,.20,[-1.62,-1.50,-1.38],0x16181b);M.auf('oben',0x07080a,[[.72,1.44],[.92,1.44],[.92,1.86],[.72,1.86]]);
   // Kanäle neben der Nase, Flanke, weiße Tafel
   M.p('oben',K,[[-1.34,.42],[-1.0,.54],[-.70,.60],[-.75,.74],[-1.0,.72],[-1.3,.60]]);L.flaeche('seiten',K,[[-1.10,.50],[-.72,.46],[-.42,.27],[1.05,.22],[1.05,0],[-1.12,0]]);L.flaeche('seiten',K,[[2.0,.40],[2.65,.42],[2.65,0],[1.98,0]]);L.flaeche('seiten','#f4f6f8',[[.40,.325],[1.10,.350],[1.10,.245],[.44,.225]]);L.text('seiten','GT41',.78,.288,.085,'#101a30');L.text('seiten','65',.72,.48,.20,'#f4f6f8',{rand:[['#0a1a50',.03]]});
   L.strich('oben','#f4f6f8',.0,[[0,0],[0,0]]);L.flaeche('hinten',K,[[-1.05,.52],[1.05,.52],[1.05,0],[-1.05,0]]);
   for(const s of [-1,1]){const h=new THREE.SphereGeometry(1,12,8);h.scale(.11,.030,.16);h.translate(s*.42,.585,1.86);t.geo(h,0x08090b)}
   // rotes Leuchtband, das außen an den Endplatten hochläuft
   l.stab(0xff2a24,[-.62,.545,2.30],[.62,.545,2.30],.011);for(const s of [-1,1])l.stab(0xff2a24,[s*.62,.545,2.30],[s*.90,.60,2.34],.011).stab(0xff2a24,[s*.90,.60,2.34],[s*.972,.70,2.40],.011).stab(0xff2a24,[s*.975,.70,2.40],[s*.975,1.16,2.475],.011)},
  hinten2(M){const {t}=M,S=0x0d0f11;for(const s of [-1,1]){t.platte(0x1b56cf,s*.975,.030,[[1.72,.76],[2.02,.86],[2.22,1.17],[2.47,1.17],[2.42,.70],[2.30,.52],[1.96,.60]]);t.platte(S,s*.985,.05,[[2.06,.10],[2.06,.52],[2.44,.56],[2.52,.46],[2.52,.14],[2.44,.10]]);t.kiste(S,s*.70-.30,s*.70+.30,.12,.50,2.10,2.16)}
   fluegel(t,2.16,1.00,.97,.30);flosse(t,S,[[.78,1.0],[1.22,1.17],[1.92,1.175],[1.98,1.03],[2.26,1.03],[2.26,.98],[2.0,.94],[2.06,.60],[1.2,.80]],.030);t.kiste(S,-.96,.96,.26,.42,2.42,2.46).kiste(S,-.10,.10,.08,.44,2.34,2.52);t.kiste(S,-.93,.93,.49,.53,2.10,2.30)},
  diff:2,spiegel:[.88,.845,-1.00,0x101214]},
 // Radstand 3,148 m, Breite 1,996 m
 'Cadillac V-Series.R':{nr:'38',rad:'Cadillac',grund:'#b0905f',matt:.30,vorn:[.30,.16],hinten:[.02,0],hutze:[-.20,.85,.17,1.17],zf:[-.495,.37],
  f:[[-2.44,.47],[-2.22,.63],[-1.9,.76],[-1.5,.81],[-1.14,.78],[-.98,.71],[-.78,.59],[-.3,.54],[.4,.58],[.95,.72],[1.4,.80],[1.75,.80],[2.14,.77]],k:[[-2.44,.84],[-1.9,.86],[-1.5,.82],[-.9,.76],[0,.74],[1.2,.81],[2.14,.84]],
  mal(M){const {L,l,t}=M,K='#121317',W='#f1efe8',R='#d3202f',G='#e8aa2c',B='#2b3190',X='#8d8f98';
   L.flaeche('oben',W,[[-2.12,-.32],[-1.55,-.44],[-1.10,-.40],[-1.10,.40],[-1.55,.44],[-2.12,.32]]);L.strich('oben',G,.035,[[-2.07,-.29],[-2.07,.29]]);L.text('oben','SPEEDWAY',-1.95,0,.13,K,{dreh:90,schraeg:.15});L.flaeche('oben',R,[[-1.78,-.18],[-1.52,-.18],[-1.52,.18],[-1.78,.18]]);L.text('oben','38',-1.65,0,.22,W,{dreh:90});
   L.flaeche('oben',K,[[-1.15,-.62],[-.4,-.66],[.45,-.40],[.45,.40],[-.4,.66],[-1.15,.62]]);
   for(const s of [-1,1]){L.flaeche('oben',K,[[-1.45,s*.52],[-.72,s*.60],[-.75,s*.80],[-1.35,s*.74]]);let i=0;for(const f of [R,X,B,G])L.flaeche('oben',f,[[-1.44+i*.15,s*.46],[-1.34+i*.15,s*.46],[-1.24+i*.15,s*.76],[-1.34+i++*.15,s*.76]]);L.strich('oben',G,.04,[[1.0,s*.60],[1.42,s*.94]]);for(let j=0;j<5;j++)L.flaeche('oben',`rgba(18,19,23,${.2+j*.2})`,[[1.10+j*.09,s*.60],[1.36+j*.09,s*1.05],[2.65,s*1.05],[2.65,s*.60]])}
   M.auf('oben',0x08090b,[[.70,-1.72],[.92,-1.72],[.93,-1.26],[.70,-1.26]]);M.kiemen(.81,.21,[-1.60,-1.46,-1.34],0x17191d);M.auf('oben',0x08090b,[[.70,1.40],[.92,1.40],[.92,1.86],[.70,1.86]]);
   // senkrechte Leuchten: abgeknickte Lichtstäbe an der Außenkante, daneben kleine Leuchtreihe
   M.auf('vorn',0x0a0c0f,[[.70,.60],[.80,.67],[.965,.67],[.93,.42],[.965,.14],[.80,.14],[.78,.40]]);M.led([[.80,.655],[.885,.42]],.018,0xeaf3ff);M.led([[.835,.655],[.92,.42]],.012,0xeaf3ff);M.led([[.885,.40],[.885,.16]],.018,0xeaf3ff);M.led([[.92,.40],[.92,.18]],.010,0xeaf3ff);for(let i=0;i<4;i++)M.punkt(.765,.19+i*.05,.012,0xbfd4e8);
   // rote Spange über die Nase, seitlich je ein Einlass
   M.auf('vorn',0xd3202f,[[0,.405],[.40,.415],[.60,.545],[.74,.555],[.73,.385],[.46,.345],[0,.33]]);M.auf('vorn',0x08090b,[[.50,.435],[.61,.515],[.715,.52],[.71,.43]],t,.024);M.linie('vorn',0x2a2d32,.006,[[.53,.46],[.71,.462]],t,.028);M.linie('vorn',0x2a2d32,.006,[[.56,.485],[.71,.49]],t,.028);L.text('vorn','SPEEDWAY',0,.37,.05,W);
   t.platte(0x15171b,.13,.010,[[-2.42,.08],[-2.36,.32],[-2.2,.30],[-2.2,.08]]).platte(0x15171b,-.13,.010,[[-2.42,.08],[-2.36,.32],[-2.2,.30],[-2.2,.08]]);
   // Flanke: weißes Feld, dunkler Verlauf zum Heck
   L.flaeche('seiten',W,[[-.62,.50],[.3,.58],[1.2,.66],[1.2,.22],[.02,.22],[-.2,.30]]);for(let i=0;i<6;i++)L.flaeche('seiten',`rgba(18,19,23,${.12+i*.18})`,[[.80+i*.05,1.35],[1.0+i*.05,.66],[1.12+i*.05,0],[2.65,0],[2.65,1.35]]);
   L.flaeche('seiten',K,[[-1.08,.62],[-.80,.54],[-.45,.40],[-.12,.23],[1.05,.20],[1.05,0],[-1.12,0]]);L.flaeche('seiten',R,[[-2.12,.46],[-1.94,.48],[-1.94,.34],[-2.14,.32]]);L.flaeche('seiten',R,[[-.68,.50],[-.34,.50],[-.30,.24],[-.66,.24]]);L.text('seiten','SPEEDWAY',.44,.43,.15,K,{schraeg:.15});L.strich('seiten',G,.022,[[.08,.335],[.80,.335]]);L.flaeche('seiten','#3a3c40',[[.92,.50],[1.10,.52],[1.08,.30],[.92,.30]]);
   L.flaeche('hinten',K,[[-1.05,.9],[1.05,.9],[1.05,0],[-1.05,0]]);for(const s of [-1,1])l.stab(0xff2a24,[s*.978,.80,2.47],[s*.978,1.14,2.485],.011).stab(0xff2a24,[s*.93,.24,2.47],[s*.93,.62,2.46],.011)},
  hinten2(M){const {t}=M,S=0x121317,G=0xe8aa2c;for(const s of [-1,1]){t.platte(S,s*.978,.030,[[2.10,.72],[2.20,.92],[2.20,1.18],[2.46,1.18],[2.50,.90],[2.42,.70],[2.42,.10],[2.06,.10],[2.06,.50]]);t.platte(G,s*.978,.034,[[2.20,1.06],[2.20,1.18],[2.46,1.18],[2.475,1.06]]);for(let i=0;i<4;i++)t.kiste(S,s*.90-.07,s*.90+.07,.26+i*.09,.275+i*.09,2.20,2.44)}
   fluegel(t,2.18,.985,.97,.30);t.kiste(S,-.86,.86,.12,.44,2.34,2.38).kiste(S,-.92,.92,.50,.53,2.10,2.26);t.kiste(0xc3201c,-.05,.05,.31,.34,2.38,2.40);
   flosse(t,S,[[.45,1.02],[.62,1.19],[2.05,1.17],[2.05,1.03],[1.98,.60],[1.2,.80]],.030);t.platte(G,0,.036,[[.62,1.175],[.62,1.192],[2.05,1.172],[2.05,1.155]]);let k=0;for(const f of [0xd3202f,0x8d8f98,0x2b3190])t.platte(f,0,.036,[[1.62-k*.05,1.03-k*.085],[1.90-k*.05,1.03-k*.085],[1.84-k*.05,.965-k*.085],[1.56-k++*.05,.965-k*.085+.085]]);t.platte(G,0,.036,[[1.22,1.03],[1.46,1.03],[1.36,.96],[1.12,.96]])},
  diff:2,spiegel:[.88,.845,-1.02,0x15171b]},
 // 5,10 x 2,00 m, Radstand 3,150 m
 'BMW M Hybrid V8':{nr:'25',rad:'BMWH',grund:'#eef2f7',matt:.30,vorn:[.26,-.02],hinten:[.02,0],hutze:[-.10,.80,.13,1.15],zf:null,
  f:[[-2.44,.56],[-2.25,.67],[-1.9,.77],[-1.5,.815],[-1.14,.78],[-.98,.71],[-.78,.59],[-.3,.54],[.4,.57],[.95,.71],[1.4,.80],[1.75,.79],[2.14,.70]],v:[[-2.44,.49],[-2.0,.54],[-1.6,.52],[-1.2,.42],[-.8,.38],[-.3,.46],[.8,.52],[1.5,.55],[2.14,.56]],n:[[-2.44,.50],[-2.0,.575],[-1.5,.63],[-1.0,.65],[-.5,.60],[.5,.58],[1.4,.58],[2.14,.58]],bm:[[-2.44,.20],[-2.0,.17],[-1.3,.09],[1.7,.10],[2.14,.36]],
  mal(M){const {L,l,t}=M,K='#14161b',R='#dc2a34',B='#2238a8',H='#5ab4e8',G='#b9c6d6',d=(f,p)=>L.flaeche('oben',f,p),S=(f,p)=>L.flaeche('seiten',f,p);
   // links dunkel, rechts hell, dazu gebrochene Flächen in Blau, Violett und Rot
   d(K,[[-2.6,.02],[-1.1,.02],[-1.1,.62],[-1.0,1.05],[-2.6,1.05]]);d(G,[[-2.0,-.20],[-1.5,-.36],[-1.15,-.12],[-1.15,.02],[-2.1,.02]]);d(G,[[-1.95,-.72],[-1.6,-.62],[-1.3,-.90],[-1.8,-1.0]]);d(H,[[-2.4,-.95],[-2.0,-.98],[-2.15,-.74]]);d(B,[[-2.3,-.70],[-1.95,-.96],[-1.7,-.94],[-2.05,-.66]]);
   for(const s of [-1,1]){d(B,[[-.6,s*.62],[.25,s*.55],[.55,s*1.05],[-.95,s*1.05]]);d(H,[[-.3,s*.70],[.05,s*.64],[-.05,s*.92]]);d(R,[[.25,s*.55],[.75,s*.30],[1.15,s*.62],[.62,s*1.05],[.45,s*1.05]]);d(G,[[1.3,s*.35],[1.75,s*.70],[1.35,s*.92]]);d(B,[[1.7,s*.90],[2.0,s*.55],[2.15,s*1.0]]);d(H,[[1.2,s*.90],[1.5,s*.72],[1.45,s*.98]]);d(B,[[.6,s*.10],[1.2,s*.05],[1.0,s*.30]])}
   d(R,[[-.05,-.30],[.35,-.30],[.12,.05]]);d(B,[[.1,.05],[.5,-.2],[.62,.3],[.2,.34]]);L.flaeche('oben','#f6f7f8',[[-1.62,-.30],[-1.28,-.30],[-1.28,.02],[-1.62,.02]]);d(K,[[-1.56,-.28],[-1.36,-.28],[-1.36,.0],[-1.56,.0]]);L.text('oben','25',-1.46,-.14,.17,'#f6f7f8',{dreh:90});
   // Doppelniere: zwei breite Öffnungen, von einer Leuchtlinie gerahmt
   const r=[[.035,.325],[.10,.425],[.50,.455],[.60,.41],[.57,.30],[.44,.22],[.10,.215]];M.auf('vorn',0x050608,r);for(const [s,f] of [[-1,0x5aa8ff],[1,0xff4238]])for(let i=0;i<r.length;i++){const a=r[i],b=r[(i+1)%r.length],n=4,q=u=>{const x=s*(a[0]+(b[0]-a[0])*u),y=a[1]+(b[1]-a[1])*u;return[x,y,M.V(x,y)-.012]};for(let j=0;j<n;j++)l.stab(f,q(j/n),q((j+1)/n),.0085)}for(let i=0;i<4;i++)M.linie('vorn',0x24272c,.005,[[.12+i*.11,.23],[.14+i*.11,.44]],t,.010);
   const wz=new THREE.CylinderGeometry(.034,.034,.012,18);wz.rotateX(1.2);wz.translate(0,.515,M.V(0,.50)-.006);t.geo(wz,0xe8ecef);
   // hohe schwarze Leuchtenflächen mit je zwei schrägen Lichtstäben
   M.auf('vorn',0x0a0c10,[[.655,.44],[.70,.60],[.80,.665],[.955,.69],[.96,.20],[.80,.20]]);M.led([[.74,.60],[.80,.36]],.015);M.led([[.845,.63],[.90,.38]],.015);M.led([[.70,.36],[.79,.24]],.006,0x8fc4ff);
   M.auf('oben',0x08090b,[[.68,-1.72],[.92,-1.70],[.92,-1.26],[.70,-1.24]]);M.kiemen(.80,.21,[-1.62,-1.50,-1.38],0x15171b);M.auf('oben',0x08090b,[[.72,1.44],[.92,1.44],[.92,1.84],[.72,1.84]]);
   S(K,[[-2.6,.9],[-2.02,.76],[-1.92,0],[-2.6,0]]);S(B,[[-1.05,.66],[-.2,.66],[.35,.62],[.05,.34],[-.95,.28]]);S(H,[[-1.1,.60],[-.85,.62],[-.80,.48],[-1.05,.44]]);S(R,[[.35,1.1],[.85,1.1],[.55,.56],[.80,.44],[.10,.38],[.18,.56]]);S(G,[[-.1,.62],[.2,.60],[.05,.45]]);S(H,[[1.0,.9],[1.3,.62],[1.12,.60]]);S(B,[[1.35,.86],[1.52,.62],[1.25,.62]]);S(K,[[.80,.24],[1.05,.50],[1.4,.62],[1.95,.72],[2.65,.66],[2.65,0],[.8,0]]);S(K,[[-1.05,.24],[.9,.24],[1.1,.30],[1.1,0],[-1.05,0]]);S(K,[[-1.10,.70],[-.92,.62],[-.98,.22],[-1.12,.2]]);
   for(let i=0;i<9;i++)L.strich('seiten','#e6ebf0',.010,[[-.90+i*.055,.66],[-.84+i*.055,.58]]);S('#111318',[[-.86,.50],[-.50,.50],[-.50,.25],[-.86,.25]]);L.text('seiten','25',-.68,.375,.21,'#f4f6f8');L.text('seiten','SPEEDWAY',.44,.31,.08,K);
   // Heckleuchten als liegendes Y
   L.flaeche('hinten',K,[[-1.05,.8],[1.05,.8],[1.05,0],[-1.05,0]]);for(const s of [-1,1])for(const [a,b] of [[[.93,.66],[.70,.52]],[[.95,.52],[.70,.52]],[[.93,.36],[.70,.52]]])l.stab(0xff2a24,[s*a[0],a[1],2.30],[s*b[0],b[1],2.24],.013)},
  hinten2(M){const {t}=M,S=0x14161b;for(const s of [-1,1]){t.platte(S,s*.975,.030,[[1.98,.10],[2.0,.56],[2.14,.72],[2.22,.96],[2.22,1.21],[2.52,1.21],[2.53,.92],[2.42,.74],[2.40,.10]]);t.platte(0x2238a8,s*.975,.034,[[2.23,1.08],[2.22,1.21],[2.52,1.21]]);t.platte(0xdc2a34,s*.975,.034,[[2.23,.98],[2.23,1.08],[2.52,1.21],[2.53,1.04]]);t.platte(0xeef2f7,s*.975,.034,[[2.20,.88],[2.23,.98],[2.53,1.04],[2.53,.94],[2.46,.83]])}
   fluegel(t,2.20,1.03,.97,.30);t.kiste(S,-.95,.95,.10,.42,2.18,2.22).kiste(S,-.94,.94,.60,.63,2.08,2.30);
   flosse(t,0xe9f0f8,[[.62,1.0],[.98,1.19],[2.12,1.20],[2.14,1.06],[2.02,.98],[2.10,.60],[1.2,.78]],.030);const q=(f,p)=>t.platte(f,0,.036,p);q(0xdc2a34,[[.62,1.02],[.98,1.19],[1.22,1.19],[.94,.92]]);q(0x5ab4e8,[[1.22,1.19],[1.30,1.19],[1.02,.90],[.94,.92]]);q(0x2238a8,[[1.62,1.195],[1.74,1.195],[1.64,1.08]]);q(0xb9c6d6,[[1.40,1.19],[1.56,1.195],[1.50,.90]]);q(0x14161b,[[1.96,1.198],[2.12,1.20],[2.14,1.06],[2.02,.98],[2.08,.70],[1.94,.80]]);q(0x2238a8,[[1.86,1.198],[1.96,1.198],[1.94,.88],[1.88,.80]])},
  diff:2,spiegel:[.88,.845,-1.00,0xe02a34]},
 // 5,10 x 2,00 x 1,055 m, Radstand 3,150 m
 'Ferrari 499P':{nr:'50',rad:'Ferrari',grund:'#cf121c',matt:.26,vorn:[.42,.36],hinten:[.02,0],hutze:[-.16,.90,.15,1.16],zf:[1.05,.48],
  f:[[-2.44,.385],[-2.22,.54],[-1.88,.72],[-1.5,.815],[-1.14,.79],[-.98,.71],[-.78,.58],[-.3,.53],[.4,.56],[.9,.70],[1.35,.825],[1.65,.835],[2.14,.70]],n:[[-2.44,.375],[-2.0,.49],[-1.5,.58],[-1.0,.63],[-.5,.60],[.5,.58],[1.4,.57],[2.14,.55]],v:[[-2.44,.365],[-2.0,.46],[-1.6,.47],[-1.2,.40],[-.8,.37],[-.3,.46],[.8,.52],[1.5,.54],[2.14,.53]],
  bm:[[-2.44,.25],[-2.0,.19],[-1.3,.09],[1.7,.10],[2.14,.36]],
  mal(M){const {L,l,t}=M,K='#121317',G='#f5c518',W='#f4f4f0',R='#cf121c';
   // gelber Mittelstreifen und Startnummer im Oval
   L.strich('oben',G,.10,[[-2.5,0],[-1.12,0]]);L.strich('oben',K,.045,[[-2.5,0],[-1.12,0]]);const e=(x,y)=>Array.from({length:28},(_,i)=>[-1.84+x*Math.cos(i*Math.PI/14),y*Math.sin(i*Math.PI/14)]);L.flaeche('oben',G,e(.30,.40));L.flaeche('oben',W,e(.265,.365));L.text('oben','50',-1.84,0,.34,R,{dreh:90});
   // geschwungene gelbe Bahn von der Zelle zur Flanke
   for(const s of [-1,1]){L.strich('oben',G,.17,[[-.30,s*.30],[.25,s*.46],[.80,s*.98]]);L.strich('oben',R,.016,[[-.30,s*.30],[.25,s*.46],[.80,s*.98]])}L.flaeche('seiten',G,[[-.20,1.1],[.24,1.1],[.52,.72],[.86,.50],[1.02,.24],[.66,.24],[.44,.50],[.05,.72]]);L.strich('seiten',R,.016,[[.12,1.1],[.40,.70],[.70,.48],[.88,.26]]);
   M.auf('oben',0x0a0b0d,[[.66,-1.74],[.76,-1.80],[.90,-1.74],[.93,-1.28],[.70,-1.24]]);M.kiemen(.80,.22,[-1.66,-1.54,-1.42,-1.31],0x17191d);M.auf('oben',0x0a0b0d,[[.72,1.44],[.92,1.44],[.92,1.86],[.72,1.86]]);M.p('oben',K,[[-1.34,.44],[-1.0,.54],[-.72,.60],[-.75,.74],[-1.0,.72],[-1.3,.60]]);
   // schmales Leuchtband über den blauen Feldern, darunter schwarze Gehäuse mit Punktfeld
   M.auf('oben',0x2350a8,[[.40,-2.26],[.86,-1.98],[.80,-1.88],[.42,-2.12]],t,.005);M.auf('vorn',0x0a0c0e,[[.40,.375],[.90,.535],[.955,.52],[.95,.16],[.70,.18],[.62,.33]]);M.led([[.36,.385],[.60,.455],[.88,.555]],.0125);for(let i=0;i<3;i++)for(let j=0;j<4;j++){const x=.76+i*.055,y=.24+j*.048;for(const s of [-1,1]){const z=M.V(s*x,y)-.012;l.kiste(0xe6f2ff,s*x-.017,s*x+.017,y-.013,y+.013,z-.004,z+.004)}}
   M.linie('vorn',0x0a0b0d,.012,[[0,.27],[.34,.275],[.44,.33]],t,.008);t.kiste(0x0b0c0e,-.07,.07,.09,.27,-2.40,-2.30);t.kiste(0x1f8a4a,-.03,-.01,.09,.10,-2.55,-2.545);
   // Flanke
   L.flaeche('seiten',K,[[-1.10,.62],[-.80,.54],[-.55,.30],[.05,.36],[.40,.36],[.52,.23],[1.05,.20],[1.05,0],[-1.12,0]]);L.flaeche('seiten',K,[[2.0,.48],[2.65,.50],[2.65,0],[1.98,0]]);L.flaeche('seiten',K,[[-2.6,.24],[-1.92,.24],[-1.92,0],[-2.6,0]]);L.text('seiten','SPEEDWAY',.06,.485,.085,W);L.text('seiten','50',1.92,.62,.17,W);L.text('seiten','50',-.42,.46,.15,W);
   for(let i=0;i<4;i++)L.strich('seiten',K,.020,[[.44+i*.06,.80],[.38+i*.06,.90]]);
   L.flaeche('hinten',K,[[-1.05,.52],[1.05,.52],[1.05,0],[-1.05,0]]);l.stab(0xff2a24,[-.93,.715,2.445],[.93,.715,2.445],.010)},
  hinten2(M){const {t}=M,S=0x15171b;for(const s of [-1,1]){t.platte(S,s*.975,.030,[[1.92,.76],[2.12,.94],[2.22,1.20],[2.52,1.20],[2.53,.92],[2.42,.76],[2.46,.62],[2.54,.45],[2.54,.20],[2.42,.10],[2.10,.10],[2.10,.55]]);for(let i=0;i<3;i++)t.platte(0xcf121c,s*.975,.034,[[2.22+i*.07,.80],[2.30+i*.07,.98],[2.325+i*.07,.98],[2.245+i*.07,.80]]);t.stab(0xcf121c,[s*.93,.66,2.10],[s*1.0,.665,2.52],.011)}
   // zwei Flügelebenen, die untere mit Leuchtband
   fluegel(t,2.20,1.02,.97,.30);t.kiste(0xf5c518,-.95,.95,1.062,1.070,2.40,2.50);t.kiste(S,-.96,.96,.70,.73,2.20,2.44);t.kiste(S,-.90,.90,.12,.42,2.18,2.22);
   flosse(t,S,[[.30,1.03],[.70,1.12],[1.22,1.02],[1.52,1.0],[1.66,1.19],[2.08,1.20],[2.08,1.04],[1.96,.96],[2.0,.60],[1.2,.78]],.030)},
  diff:3,spiegel:[.88,.845,-1.00,0xf5c518]}
};
// ---- LMP2: Oreca 07, 4,745 x 1,895 x 1,045 m, Radstand 3,005 m. Einheitsklasse, daher eine Form in drei Lackierungen
// Maße laut Hersteller 4,745 x 1,895 x 1,045 m; Achsen und Umrisse aus Simons Seitenansicht gemessen.
// Vorn liegt ein flaches Deck mit schmalem Nasenrücken, die Kotflügel stehen als Tropfen dahinter; hinten enden sie in offenen Kästen mit Lamellen
const ORECA={klasse:'P2',Z:[-1.50,1.505],a:-2.17,e:2.22,rh:.372,vorn:[.17,.46],nase:0,hinten:[.03,.02],cz:-1.04,dach:-.42,spitz:.26,hutze:[-.40,.60,.115,1.035],zf:null,lang:1,dl:.05,
 w:[[-2.17,.875],[-2.05,.915],[-1.9,.938],[-1.5,.947],[-1.12,.945],[-1.05,.92],[-.94,.80],[-.55,.78],[-.1,.76],[.35,.84],[.75,.925],[1.1,.945],[2.22,.942]],u:[[-1.02,0],[-.85,.08],[-.2,.10],[.4,.16],[1.0,.03]],
 f:[[-2.17,.655],[-2.08,.685],[-1.88,.715],[-1.5,.728],[-1.18,.68],[-.98,.58],[-.8,.47],[-.2,.44],[.12,.50],[.42,.63],[.75,.70],[1.3,.725],[1.7,.71],[2.22,.655]],
 v:[[-2.17,.15],[-2.0,.19],[-1.5,.30],[-1.15,.37],[-1.0,.40],[-.6,.40],[.2,.43],[1.0,.46],[1.6,.42],[2.22,.355]],n:[[-2.17,.16],[-2.0,.26],[-1.5,.46],[-1.15,.57],[-1.0,.60],[-.4,.56],[.4,.54],[1.2,.49],[2.22,.375]],
 k:[[-2.17,.755],[-1.5,.79],[-.9,.72],[-.2,.69],[.6,.77],[1.3,.79],[2.22,.80]],i:[[-2.17,.56],[-1.5,.56],[-.95,.58],[-.2,.60],[.4,.60],[1.0,.56],[2.22,.60]],m:[[-2.17,.10],[-1.9,.18],[-1.5,.28],[-1.04,.40],[0,.46],[1.0,.32],[2.22,.10]],
 c:[[-1.04,.60],[-.92,.67],[-.45,.895],[-.12,.965],[.22,.97],[.75,.90],[1.3,.73],[1.8,.53],[2.16,.40]],g:[[-1.04,.36],[-.8,.50],[-.4,.555],[.2,.55],[.8,.40],[1.4,.22],[2.16,.07]],
 bm:[[-2.17,.10],[1.7,.10],[2.22,.30]],bo:[[-2.17,.15],[-1.9,.10],[1.8,.13],[2.22,.24]],diff:3,
 // Deck und Nasenrücken als eigene Haut vor der Zelle
 nasenform(){const D=kurve([[-2.49,.120],[-2.3,.165],[-2.0,.245],[-1.5,.335],[-1.15,.405],[-.86,.425]]),N=kurve([[-2.49,.122],[-2.465,.130],[-2.425,.205],[-2.3,.275],[-2.0,.405],[-1.5,.545],[-1.15,.612],[-.86,.585]]),M=kurve([[-2.49,.070],[-2.425,.080],[-2.3,.115],[-2.0,.185],[-1.5,.285],[-1.04,.385],[-.86,.42]]),W=kurve([[-2.49,.90],[-2.44,.935],[-2.08,.935],[-2.02,.60],[-.86,.60]]);
  const zs=[-2.49,-2.475,-2.46,-2.445,-2.425,-2.39,-2.35,-2.30,...stufen(-2.22,-2.08,2),-2.02,...stufen(-1.94,-.86,13)];
  const g=kanten(haut(zs,z=>{const d=D(z),h=N(z)-d,m=M(z),w=W(z),v=Math.max(0,Math.min(1,(z+2.49)/.3)),a=z<-2.03?.088:d-.03,p=[[0,.072],[.3,.072],[w,.072],[w,a],[Math.max(.60,w-.10),a+.004]];
   // Das Deck fällt vor den Kotflügeln zum Splitter ab
   for(const t of [.25,.5,.75,1])p.push([Math.max(.60,w-.10)+(.50-Math.max(.60,w-.10))*t,a+.004+(d-a-.004)*t*t*(3-2*t)]);
   p.push([m+.060,d+.003*v],[m+.018,d+.010],[m-.004,d+h*.26],[m*.95,d+h*.62],[m*.85,d+h*.87],[m*.66,d+h*.975],[m*.34,d+h],[0,d+h+.003]);return p}),40);g.ganz='oben';return g},
 mal(M){const {L,l,t}=M,K='#0b0d0e',S=0x121416;this.lack(M);
  // Scheinwerfer: hohes dunkles Glas, dahinter der helle Einsatz mit vier runden Leuchten
  M.auf('vorn',0x15191c,[[.60,.36],[.592,.47],[.60,.60],[.66,.655],[.80,.655],[.865,.60],[.885,.48],[.865,.36],[.81,.315],[.66,.315]],t,.012,1);M.auf('vorn',0x565e64,[[.655,.375],[.645,.56],[.69,.605],[.79,.605],[.825,.555],[.815,.375],[.77,.350],[.70,.350]],t,.018,1);M.auf('vorn',0x3b4247,[[.67,.475],[.668,.495],[.805,.495],[.805,.475]],t,.024,1);
  for(const [x,y,r] of [[.695,.545,.030],[.775,.545,.026],[.70,.425,.028],[.772,.420,.030]]){for(const s of [-1,1]){const g=new THREE.TorusGeometry(r*1.22,.006,6,16);g.translate(s*x,y,M.F(s*x,y)-.028);t.geo(g,0x2a2f33)}for(const s of [-1,1]){const g=new THREE.SphereGeometry(r,14,8);g.scale(1,1,.45);g.translate(s*x,y,M.F(s*x,y)-.022);l.geo(g,0xf7fbff)}}
  // Bremskühlung unter dem Glas mit farbiger Leiste
  M.auf('vorn',0x050607,[[.60,.19],[.60,.275],[.72,.275],[.76,.19]],t,.010,1);{const p=[[.735,.284],[.612,.284],[.602,.272],[.600,.185]];for(const s of [-1,1])for(let i=0;i<3;i++)t.stab(this.leiste,[s*p[i][0],p[i][1],M.F(s*p[i][0],p[i][1])-.016],[s*p[i+1][0],p[i+1][1],M.F(s*p[i+1][0],p[i+1][1])-.016],.010)}
  // Splitter: Endplatten, je zwei Leitbleche mit hochgezogener Kante, Stützen
  for(const s of [-1,1]){t.platte(this.blech||S,s*.940,.014,[[-2.45,.066],[-2.47,.10],[-2.36,.165],[-2.02,.205],[-1.90,.20],[-1.90,.066]]);
   for(const [y,z0,b] of [[.235,-2.235,.012],[.385,-2.145,0]]){const z=x=>M.V(s*x,y);M.brett(this.blech||S,[[s*.74,z(.74)+.03],[s*.80,z(.80)-.055],[s*.90,z0-.02],[s*.945,z0+.03],[s*.945,-1.90],[s*.86,-1.89]],y,.009);t.platte(this.blech||S,s*.942,.009,[[z0+.03,y],[z0+.09,y+.055],[-1.93,y+.075],[-1.90,y]])}
   t.stab(0x9aa0a6,[s*.885,.088,-2.27],[s*.885,.24,-2.21],.006);t.stab(0x9aa0a6,[s*.885,.24,-2.20],[s*.885,.388,-2.13],.006)}
  // Radhausöffnungen oben auf den Kotflügeln
  M.auf('oben',0x050607,[[.60,-1.70],[.66,-1.74],[.84,-1.72],[.88,-1.66],[.88,-1.26],[.80,-1.20],[.62,-1.20]]);M.auf('oben',0x050607,[[.64,1.26],[.86,1.24],[.89,1.32],[.89,1.72],[.66,1.72]]);
  for(const s of [-1,1])for(const [a,b,z] of [[.60,.88,-1.74],[.64,.89,1.23]]){const y=M.Y(s*.74,z);t.kiste(S,Math.min(s*a,s*b),Math.max(s*a,s*b),y-.01,y+.020,z-.05,z+.03,.3)}
  // Flanke: Sockel mit drei Punkten, Einzug unter dem Seitenkasten, runder Einlass in der Zelle
  L.flaeche('seiten',K,[[-.60,.44],[-.50,.44],[-.36,.24],[.55,.20],[1.05,.20],[1.05,.10],[-.60,.10]]);for(let i=0;i<3;i++)L.kreis('seiten','#2f8fe0',-.665,.40-i*.085,.026);L.strich('seiten','#2a3033',.008,[[-1.08,.16],[-.60,.16],[-.60,.46],[-1.05,.50]]);
  for(const s of [-1,1]){const x=M.seite(s,.52,.70);const g=new THREE.TorusGeometry(.062,.012,6,18);g.rotateY(Math.PI/2);g.translate(x,.70,.52);t.geo(g,0x2a2f33);const h=new THREE.CircleGeometry(.058,16);h.rotateY(s*Math.PI/2);h.translate(x+s*.012,.70,.52);t.geo(h,0x040505)}
  // Heck: unter der geschwungenen Deckkante alles schwarz
  L.flaeche('hinten',K,[[-1,.70],[1,.70],[1,0],[-1,0]])},
 hinten2(M){const {t,l}=M,S=0x121416,G=0x24282b,F=this.flosse||S,E=this.platte||S,e=2.22,W=parseInt((this.seitenteil||this.grund).slice(1),16);
  // Finne bis zum Flügel, oben mit dem runden Durchbruch
  const f=new THREE.Shape([[.28,.985],[.62,1.040],[1.90,1.042],[1.985,1.03],[2.02,.985],[2.035,.74],[2.06,.42],[1.9,.42],[1.2,.62],[.6,.80]].map(q=>new THREE.Vector2(...q))),h=new THREE.Path();h.absellipse(1.945,.945,.030,.048,0,7);f.holes.push(h);const g=new THREE.ExtrudeGeometry(f,{depth:.024,bevelEnabled:false});g.rotateY(-Math.PI/2);g.translate(.012,0,0);t.geo(g,F);
  // Flügel mit schmalen, hohen Endplatten
  for(const s of [-1,1]){t.platte(E,s*.936,.018,[[1.965,.80],[1.965,1.045],[2.255,1.045],[2.255,.78],[2.215,.66],[2.10,.64],[2.02,.70]]);l.stab(0xff2a20,[s*.948,.76,2.250],[s*.948,.96,2.258],.007);
   // Kasten hinter dem Hinterrad: Außenwand, geschwungene Innenwand, Rahmen und drei Lamellen vor schwarzem Grund
   t.platte(W,s*.934,.016,[[1.94,.24],[1.94,.665],[2.12,.660],[2.275,.640],[2.285,.235],[2.10,.235]]);const n=[[.925,.640],[.735,.655],[.690,.625],[.672,.52],[.645,.42],[.585,.370],[.30,.352],[0,.318]];
   for(let i=0;i<n.length-1;i++)t.stab(i<5?S:G,[s*n[i][0],n[i][1],e+.060],[s*n[i+1][0],n[i+1][1],e+.060],.010);
   for(let i=1;i<n.length-1;i++){const [a,b]=[n[i],n[i+1]],q=new THREE.BufferGeometry(),p=[[s*a[0],a[1],e-.06],[s*b[0],b[1],e-.06],[s*b[0],b[1],e+.06],[s*a[0],a[1],e-.06],[s*b[0],b[1],e+.06],[s*a[0],a[1],e+.06]];q.setAttribute('position',new THREE.Float32BufferAttribute(p.flat(),3));q.computeVertexNormals();t.geo(q,i<5?S:W)}
   for(const [y,x] of [[.545,.68],[.455,.655],[.355,.60]])t.kiste(G,Math.min(s*x,s*.93),Math.max(s*x,s*.93),y,y+.008,e+.01,e+.058);t.kiste(G,s*.60-.005,s*.60+.005,.235,.368,e+.0,e+.058);t.kiste(G,s*.29-.005,s*.29+.005,.235,.345,e,e+.052);t.stab(0x9aa0a6,[s*.58,.262,e+.07],[s*.42,.292,e+.03],.005);
   // Leuchtenkästen außen, nach unten abgeschrägt
   const q=new THREE.Shape([[.47,.232],[.925,.232],[.947,.205],[.947,.115],[.915,.085],[.52,.055],[.47,.085]].map(([x,y])=>new THREE.Vector2(s*x,y))),k=new THREE.ExtrudeGeometry(q,{depth:.20,bevelEnabled:false});k.translate(0,0,e-.09);t.geo(k,0x191c1f);const zl=e+.112,R=(x0,x1,y0,y1,f)=>t.kiste(f,Math.min(s*x0,s*x1),Math.max(s*x0,s*x1),y0,y1,zl-.004,zl+.002);R(.50,.93,.095,.215,0x0b0c0d);R(.575,.675,.115,.195,0x2a2e31);R(.715,.865,.140,.185,0x2a2e31);
   const p=(x,y,r,f)=>{const c=new THREE.CircleGeometry(r,10);c.translate(s*x,y,zl+.004);l.geo(c,f)};for(let i=0;i<4;i++)for(let j=0;j<3;j++)p(.590+i*.0235,.131+j*.024,.0088,0xff2a20);for(let i=0;i<5;i++)p(.735+i*.028,.1625,.0105,0xff5a2c)}
  fluegel(t,2.00,.895,.925,.235);t.platte(S,0,.05,[[1.94,.80],[1.98,.90],[2.10,.915],[2.10,.89],[2.03,.86],[2.02,.76]]);
  // Mitte: Querträger, Getriebe, ovale Regenleuchte, Finnen des Diffusors
  t.kiste(0x0a0b0c,-.60,.60,.235,.318,e-.03,e+.03).kiste(S,-.60,.60,.215,.238,e-.06,e+.09);const w=new THREE.Shape([[-.14,.215],[.14,.215],[.14,.105],[0,.055],[-.14,.105]].map(q=>new THREE.Vector2(...q))),v=new THREE.ExtrudeGeometry(w,{depth:.16,bevelEnabled:false});v.translate(0,0,e-.11);t.geo(v,0x1c1f22);
  const o=new THREE.SphereGeometry(1,16,8);o.scale(.060,.026,.022);o.translate(0,.275,e+.040);t.geo(o,0x2a2e31);l.kiste(0xff2018,-.030,.030,.267,.283,e+.060,e+.064);for(const x of [-.40,-.36,.36,.40])t.platte(S,x,.008,[[e-.10,.08],[e+.06,.09],[e+.06,.215],[e-.10,.215]]);
  if(this.fluegeltext){const n=6;for(let i=0;i<n;i++)t.kiste(0xeef2f4,-.66+i*.23,-.52+i*.23,.938,.942,2.05,2.16)}},
 spiegel:[.80,.80,-.98,0x15181a]};
// Leiterbahnen: Linienzug mit Punkten an den Enden
function bahn(M,b,f,p,w=.009){const {L}=M;M.s(b,f,w,p);for(const q of [p[0],p[p.length-1]]){L.kreis(b,f,q[0],q[1],.017);if(b!=='seiten')L.kreis(b,f,b==='oben'?q[0]:-q[0],b==='oben'?-q[1]:q[1],.017)}}
Object.assign(HY,{
 'Oreca 07 LMP2':{...ORECA,nr:'07',rad:'Oreca',grund:'#23292b',matt:.42,leiste:0x2f8fe0,fluegeltext:1,
  lack(M){const {L}=M,C='#7fd4ea',W='#dfe6e8';
   for(let i=0;i<5;i++){const y=.03+i*.035;bahn(M,'oben',W,[[-1.08,y+.03],[-1.42,y+.03],[-1.56-i*.02,y*.75],[-1.86-i*.05,y*.75],[-1.96-i*.05,y*.4]])}for(let i=0;i<3;i++)bahn(M,'oben',W,[[-1.66,.33+i*.045],[-1.42,.33+i*.045],[-1.30,.37+i*.04]]);
   L.text('oben','07',-2.20,-.40,.17,C,{dreh:90});L.flaeche('oben','#1f5fd0',[[-2.42,-.85],[-2.30,-.85],[-2.30,-.67],[-2.42,-.67]]);L.flaeche('oben','#eef2f6',[[-2.41,-.84],[-2.31,-.84],[-2.31,-.68],[-2.41,-.68]]);L.text('oben','P2',-2.36,-.76,.085,'#1f5fd0',{dreh:90});
   for(let i=0;i<5;i++)bahn(M,'seiten',W,[[.26+i*.015,.66+i*.035],[.44+i*.02,.66+i*.035],[.60+i*.02,.74+i*.035],[.95,.74+i*.035]]);for(let i=0;i<4;i++)bahn(M,'seiten',W,[[-.52,.60+i*.028],[-.24,.60+i*.028],[-.14,.66+i*.028],[.02,.66+i*.028]]);
   for(let i=0;i<5;i++)bahn(M,'seiten',W,[[.42+i*.05,.25+i*.018],[.62+i*.03,.28+i*.03],[.80+i*.02,.45+i*.03],[1.14,.52+i*.04]]);for(let i=0;i<2;i++)M.s('seiten',W,.008,[[-.56,.35-i*.05],[.10,.33-i*.05],[.36,.42-i*.05]]);
   L.text('seiten','07',.74,.555,.21,C,{schraeg:.15});L.text('seiten','LMP2',-.86,.36,.075,'#e8eef0');for(let i=0;i<4;i++)L.strich('seiten',W,.016,[[-.50+i*.012,.72+i*.035],[-.38+i*.012,.74+i*.035]])}},
 'Oreca 07 Nr. 37':{...ORECA,nr:'37',rad:'OrecaB',grund:'#141618',matt:.26,leiste:0xb5202c,blech:0xb5202c,platte:0xb5202c,spiegel:[.82,.80,-.98,0xb5202c],
  lack(M){const {L}=M,R='#b5202c',W='#f1f2f0',G='#c99a3a';let z=9;const q=()=>(z=z*16807%2147483647)/2147483647;
   // weiße Ranken auf Schwarz
   const ranke=(b,x,y,r,s,f=W,w=.017)=>L.strich(b,f,w,Array.from({length:15},(_,i)=>{const a=i/14*4.6*s+x*9,k=r*(1-i/18);return[x+Math.cos(a)*k,y+Math.sin(a)*k]}));
   for(let i=0;i<58;i++){const x=-2.2+q()*4.1,y=(q()-.5)*1.9;ranke('oben',x,y,.05+q()*.05,q()<.5?1:-1)}for(let i=0;i<64;i++)ranke('seiten',-2.0+q()*3.6,.34+q()*.55,.04+q()*.045,q()<.5?1:-1);for(let i=0;i<16;i++)ranke('vorn',(q()-.5)*1.9,.2+q()*.4,.05,1);
   for(let i=0;i<9;i++){L.kreis('seiten',R,-1.8+q()*2.4,.42+q()*.4,.035);L.kreis('oben',R,-2.0+q()*3,(q()-.5)*1.7,.035)}
   // Nase schwarz mit weißem Keil, Dach und Heck rot
   L.flaeche('oben','#141618',[[-2.4,-.14],[-1.04,-.42],[-1.04,.42],[-2.4,.14]]);L.flaeche('oben',W,[[-2.05,0],[-1.12,-.24],[-1.12,.24]]);L.text('oben','SPEEDWAY',-1.30,0,.075,'#141618',{dreh:90});
   L.flaeche('oben',R,[[-.42,-.62],[.7,-.40],[2.2,-.16],[2.2,.16],[.7,.40],[-.42,.62]]);for(const s of [-1,1])L.flaeche('oben',R,[[.45,s*.62],[2.2,s*.55],[2.2,s*1],[.45,s*1]]);
   L.flaeche('seiten',R,[[-.46,1.2],[-.40,.90],[.30,.86],[.62,.66],[1.0,.62],[1.3,1.2]]);L.flaeche('seiten',R,[[.30,.80],[2.3,.80],[2.3,.50],[1.05,.46],[.40,.30],[.28,.44]]);L.strich('seiten',W,.030,[[.36,.27],[.62,.36],[1.10,.44]]);L.strich('seiten',G,.010,[[.36,.245],[.62,.335],[1.12,.415]]);
   L.text('seiten','SPEEDWAY',.80,.555,.085,W);L.flaeche('seiten','#1f5fb4',[[-1.04,.44],[-.72,.44],[-.72,.17],[-1.04,.17]]);L.text('seiten','37',-.88,.295,.21,W);L.flaeche('seiten',W,[[-.58,.42],[-.40,.42],[-.40,.27],[-.58,.27]]);L.text('seiten','P2',-.49,.345,.10,'#1f3f8a')},
  hinten2(M){ORECA.hinten2.call(this,M);M.t.platte(0xb5202c,0,.030,[[.28,.985],[.62,1.045],[1.16,1.045],[.98,.72],[.6,.80]]);M.t.platte(0xf1f2f0,0,.032,[[1.18,1.03],[1.78,1.03],[1.76,.62],[1.42,.66],[1.02,.76]])}},
 'Oreca 07 Nr. 22':{...ORECA,nr:'22',rad:'OrecaC',grund:'#5a1a26',matt:.30,leiste:0xf0c419,platte:0x16181a,flosse:0x5a1a26,blech:0xf0c419,
  lack(M){const {L}=M,G='#f0c419',W='#eef0f0',D='#3c1019',A='#8b9094';
   L.flaeche('oben',G,[[-2.4,-.10],[-1.04,-.34],[-1.04,.34],[-2.4,.10]]);L.flaeche('oben',D,[[-2.05,-.10],[-1.04,-.24],[-1.04,.24],[-2.05,.10]]);L.text('oben','22',-1.42,0,.24,W,{dreh:90});for(const s of [-1,1]){L.flaeche('oben',W,[[-2.2,s*.56],[-1.75,s*.52],[-1.9,s*1]]);L.flaeche('oben',G,[[.2,s*.30],[.9,s*.52],[1.4,s*1],[.7,s*1]]);L.flaeche('oben',W,[[1.5,s*.50],[2.2,s*.60],[2.2,s*1],[1.75,s*1]])}
   L.flaeche('seiten',G,[[-.10,1.2],[.34,1.2],[.70,.62],[.52,.24],[.34,.24],[.44,.62]]);L.flaeche('seiten',W,[[.40,1.2],[.56,1.2],[.92,.62],[.76,.24],[.60,.24],[.78,.62]]);L.flaeche('seiten',D,[[-1.12,.50],[-.55,.46],[-.55,.12],[-1.12,.12]]);L.flaeche('seiten',G,[[-2.3,.42],[-1.9,.56],[-1.9,.40],[-2.3,.26]]);L.flaeche('seiten',W,[[1.88,.70],[2.3,.70],[2.3,.42],[1.88,.52]]);L.strich('seiten',A,.012,[[-1.05,.50],[-.5,.52],[.3,.60]]);
   L.text('seiten','22',-.86,.32,.22,W);L.text('seiten','P2',-.62,.52,.07,G);L.text('seiten','SPEEDWAY',1.02,.56,.07,W)}}
});
function flosse(t,f,p,d){t.platte(f,0,d,p)}
// Flügelblatt: vorn bei z, Höhe y, halbe Breite b, Tiefe c
function fluegel(t,z,y,b,c,f=0x101214){t.platte(f,0,b*2-.03,[[0,0],[.06,.024],[.30,.036],[.64,.040],[1,.058],[1.01,.048],[.64,.016],[.30,-.004],[.08,-.010]].map(([u,h])=>[z+u*c,y+h]));t.kiste(f,-b+.02,b-.02,y+.050,y+.072,z+c-.006,z+c+.004)}
function proto(name){const o={...HYF,...HY[name]},Z=o.Z,X=hyform(o);if(o.nasenform)X.nase=o.nasenform();const S=0x101214,L=new Lack(240),t=new Teile(),l=new Teile(),dach=new Teile();L.grund(o.grund);const M=malhilfe(X,o,L,t,l),{V,brett}=M,c=X.K.c,zs=o.dach,cz=o.cz;
 L.flaeche('seiten','#0c0d0f',[[-2.65,.10],[2.65,.10],[2.65,0],[-2.65,0]]);o.mal(M);
 // Scheiben: vorn spitz, oben ein Blendstreifen; Seitenfenster mit Rahmen
 L.flaeche('oben','#151c21',[[cz+.03,-.05],[cz+.16,-.36],[cz+.42,-.62],[zs+.12,-.60],[zs,-.34],[zs-.02,0],[zs,.34],[zs+.12,.60],[cz+.42,.62],[cz+.16,.36],[cz+.03,.05]]);L.flaeche('oben','#0b0c0e',[[zs-.13,-.42],[zs+.06,-.42],[zs+.01,0],[zs+.06,.42],[zs-.13,.42],[zs-.16,0]]);L.text('oben','OVAL 1,5',zs-.065,0,.085,name==='Ferrari 499P'?'#f5c518':name.startsWith('Aston')?'#c9e01c':'#f2f4f6',{dreh:90});
 const h=c(zs+.3),q=c(-.75)*.92,F=[[zs-.30,.68],[zs+.02,h-.13],[zs+.30,h-.075],[zs+.72,h-.085],[zs+.92,h-.19],[zs+.78,.705]];L.flaeche('seiten','#1a2229',F);L.strich('seiten','#08090a',.016,[...F,F[0]]);L.strich('seiten','#0a0b0d',.040,[[zs+.40,.66],[zs+.44,h-.05]]);L.strich('seiten','rgba(4,5,6,.8)',.010,[[zs+.90,h-.2],[zs+.86,.56],[zs+.70,.30],[zs-.20,.32],[zs-.30,.66]]);
 if(o.zf){const [z,y]=o.zf;if(!name.startsWith('Aston')&&!name.startsWith('Ferrari')&&!name.startsWith('Porsche')&&!name.startsWith('Peugeot'))L.text('seiten',o.nr,z,y,.20,'#f4f6f8')}
 // Splitter folgt dem Bug, Endstücke, Unterboden, Schwellerkante
 const zv=Z[0]+o.rh+.03,zh=Z[1]-o.rh-.03;if(!X.nase)brett(S,[...stufen(-1,1,18).map(x=>[x*.99,o.a+X.bug(x*.95,.36)-.085+.045*x*x]),[.99,Z[0]-o.rh-.03],[-.99,Z[0]-o.rh-.03]],.060,.020);brett(0x08090a,[[-.62,-2.05],[.62,-2.05],[.62,zv],[-.62,zv]],.085,.012);
 brett(S,[[-.94,zv+.02],[.94,zv+.02],[.965,-.4],[.965,zh-.04],[-.965,zh-.04],[-.965,-.4]],.066,.022);for(const s of [-1,1]){t.kiste(S,s*.955-.010,s*.955+.010,.088,.150,-.45,zh-.05);
  const z=V(s*.93,.30);if(!X.nase)brett(S,[[s*.86,z-.03],[s*.99,z+.05],[s*1.0,Z[0]-o.rh-.05],[s*.92,Z[0]-o.rh-.05]],.30,.010);if(!X.nase)t.platte(S,s*.985,.012,[[z-.02,.07],[z+.04,.17],[Z[0]-o.rh-.03,.22],[Z[0]-o.rh-.03,.07]]);
  // Leitblech hinter dem Vorderrad
  if(!o.klasse)t.platte(S,s*.90,.014,[[zv+.02,.08],[zv+.04,.46],[zv+.18,.50],[zv+.36,.20],[zv+.44,.08]]);
  const [mx,my,mz,mf]=o.spiegel,g=new THREE.SphereGeometry(1,12,8);g.scale(.105,.050,.075);g.translate(s*mx,my,mz);t.geo(g,mf);t.kiste(0x9fb0bd,s*mx-.078,s*mx+.078,my-.030,my+.030,mz+.050,mz+.058).platte(S,s*mx*.97,.022,[[mz-.05,X.K.f(mz)*.8],[mz-.02,my],[mz+.05,my],[mz+.10,X.K.f(mz)*.8]])}
 // Diffusor mit Finnen
 const dl=o.dl??.24;brett(S,[[-.80,o.e-.45],[.80,o.e-.45],[.88,o.e+dl],[-.88,o.e+dl]],.30,.014);for(let i=-o.diff;i<=o.diff;i++){const x=i*.78/o.diff;t.platte(S,x,.012,[[o.e-.40,.08],[o.e+dl+.03,.09],[o.e+dl+.02,.31],[o.e-.36,.24]])}
 o.hinten2({...M,t:dach});
 // Dachhutze mit offenem Mund
 if(o.hutze){const [z0,z1,b,y]=o.hutze,hb=kurve([[z0,b],[z0+.25,b],[z1,b*.35]]),hh=kurve([[z0,y],[z0+.2,y+.005],[z1,c(z1)+.03]]);dach.geo(haut(stufen(z0,z1,9),z=>[[0,c(z)-.10],[hb(z)*1.12,c(z)-.10],[hb(z),hh(z)-.025],[hb(z)*.8,hh(z)],[0,hh(z)]]),S);dach.kiste(0x030404,-b*.82,b*.82,c(z0)+.004,y-.018,z0-.006,z0+.002)}
 // Bordkamera, Antenne, Regenlicht
 dach.kiste(S,-.05,.05,c(.1)+(o.hutze||name.startsWith('Peugeot')?.09:.0),c(.1)+(o.hutze||name.startsWith('Peugeot')?.15:.05),.02,.14).stab(S,[.20,c(-.1)-.05,-.1],[.20,c(-.1)+.26,-.04],.004);if(!X.nase)l.kiste(0xff2018,-.028,.028,.38,.43,o.e+.02,o.e+.03);
 const xv=X.K.w(Z[0])-.012-.145,xh=X.K.w(Z[1])-.012-.17,w=fertig('HY',[X.rumpf,X.kanzel,...(X.nase?[X.nase]:[])],L,t,l,[-1,1].flatMap(s=>[[s*xv,Z[0],.352,.29],[s*xh,Z[1],.355,.34]]),{Z,rad:o.rad,matt:o.matt,dach:zs,cz,grenze:[Z[0]-o.rh,Z[1]+o.rh,zs+.02,cz+.02,X.K.n(cz)+.03,1]});w.sitz=[-.16,c(-.2)-.12,-.20];w.dach=dach.netz(kleinteil());w.add(w.dach);
 return innenraum(w,.52,.66,cz+.34,-.16,.66,[[[.47,.66,cz+.30],[.36,c(zs)-.01,zs+.02]]],[c(zs)+.005,zs+.02])}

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
return {umgebung,nascar,indycar,gt3,GT3:Object.keys(GT),proto,PROTO:Object.keys(HY).filter(n=>!HY[n].klasse),LMP2:Object.keys(HY).filter(n=>HY[n].klasse),linear}})();
