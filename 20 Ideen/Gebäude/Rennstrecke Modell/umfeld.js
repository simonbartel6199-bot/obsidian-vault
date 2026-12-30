// Leben und Licht rund um die Strecke: Publikum, Menschen, Fahnen, Elektrowagen, Tag und Nacht.
// Nachts beleuchtet eine Lichtkarte von oben alles, was unter Lampen liegt; so braucht es keine hundert Lichtquellen.
const LICHT={b:1280,h:840};
class Umfeld{
 constructor(S,modell,F,hl,sonne){this.S=S;this.u=F.umfeld;this.hl=hl;this.sonne=sonne;this.dunkel=false;this.t=0;
  this.N={value:0};this.karte={value:this.lichtkarte(F)};this.stoffe=new Set();
  modell.traverse(o=>{if(!o.isMesh)return;const n=o.name+' '+(o.parent?o.parent.name:'');o.material=o.material.clone();
   if(n.includes('Publikum'))this.publikum(o);else if(n.includes('Lampen'))this.lampen=o.material=new THREE.MeshBasicMaterial({color:0xc9ced2});
   else if(/Glas|Kiosk Tueren/.test(n)){(this.fenster=this.fenster||[]).push(o.material);this.patch(o.material)}else this.patch(o.material);
   if(n.includes('Netz')){o.material.depthWrite=false;o.renderOrder=2}});
  this.menschen();this.fahnen();this.wagen();this.schein();
  this.strahl=new THREE.SpotLight(0xfff2dc,0,170,.42,.55,1.1);S.add(this.strahl,this.strahl.target)}
 // ---- Lichtkarte: Nord oben, 1 m = 1 Bildpunkt
 lichtkarte(F){const c=document.createElement('canvas');c.width=LICHT.b;c.height=LICHT.h;const g=c.getContext('2d'),w=F.wege.Oval,X=x=>x+LICHT.b/2,Y=y=>LICHT.h/2-y;g.fillStyle='#000';g.fillRect(0,0,c.width,c.height);
  const zug=(a,b,f,filter)=>{g.save();g.filter=filter;g.strokeStyle=f;g.lineWidth=b;g.lineJoin='round';g.beginPath();a.forEach(([x,y],i)=>i?g.lineTo(X(x),Y(y)):g.moveTo(X(x),Y(y)));g.stroke();g.restore()};
  // Mittellinie aus Ideallinie zurückrechnen
  const m=w.x.map((x,i)=>{const n=w.x.length,a=(i+1)%n,b=(i+n-1)%n,dx=w.x[a]-w.x[b],dy=w.y[a]-w.y[b],l=Math.hypot(dx,dy);return [x+dy/l*w.d[i],w.y[i]-dx/l*w.d[i],-dy/l,dx/l]}),n=m.length,ds=2414/n;
  // zwei weiche Stufen statt Filter, damit es auch in Safari ohne Canvas-Filter stimmt
  const ring=m.concat([m[0]]);g.globalCompositeOperation='lighter';
  for(const [b,f] of [[60,'#0c0d0e'],[50,'#1a1c1e'],[42,'#3a3d40'],[34,'#50545a'],[24,'#484c52']])zug(ring,b,f,'none');
  const teil=(a,b,ab)=>{const r=[];for(let s=a;s<=b;s+=5){const q=m[((Math.round(s/ds)%n)+n)%n];r.push([q[0]+q[2]*ab,q[1]+q[3]*ab])}return r};
  for(const [b,f] of [[44,'#1c1d1e'],[30,'#3a3b3c']])zug(teil(-400,220,34),b,f,'none');       // Boxengasse
  for(const [b,f] of [[120,'#141414'],[90,'#242321'],[60,'#2a2826']])zug(teil(-F.umfeld.haupt,F.umfeld.haupt,-62),b,f,'none');
  for(const [b,f] of [[46,'#201f1d'],[30,'#2a2826']])zug(teil(1107,1307,-34),b,f,'none');
  for(const [x,y,z,art] of F.umfeld.lampen){if(!art||art===3)continue;const r=art===2?32:19,v=g.createRadialGradient(X(x),Y(y),0,X(x),Y(y),r),k=art===2?[210,214,220]:[255,196,120];
   for(const [p,a] of [[0,.62],[.35,.40],[.7,.12],[1,0]])v.addColorStop(p,`rgba(${k},${a})`);g.fillStyle=v;g.fillRect(X(x)-r,Y(y)-r,2*r,2*r)}
  const t=new THREE.CanvasTexture(c);t.minFilter=THREE.LinearFilter;t.generateMipmaps=false;return t}
 patch(m){if(this.stoffe.has(m)||!m.isMeshStandardMaterial)return;this.stoffe.add(m);const N=this.N,K=this.karte;
  m.onBeforeCompile=s=>{s.uniforms.uNacht=N;s.uniforms.uKarte=K;
   s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWelt;').replace('#include <project_vertex>','#include <project_vertex>\nvec4 weltP=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nweltP=instanceMatrix*weltP;\n#endif\nvWelt=(modelMatrix*weltP).xyz;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWelt;uniform float uNacht;uniform sampler2D uKarte;').replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
    if(uNacht>0.){vec3 nw=normalize(cross(dFdx(vWelt),dFdy(vWelt)));vec3 kl=texture2D(uKarte,vec2(vWelt.x/${LICHT.b}.+.5,.5-vWelt.z/${LICHT.h}.)).rgb;totalEmissiveRadiance+=diffuseColor.rgb*kl*uNacht*(.62+.62*abs(nw.y)+.25*abs(nw.z));}`)};
  m.customProgramCacheKey=()=>'nacht';m.needsUpdate=true}
 // ---- Publikum auf den Tribünen: je Reihe ein Band mit gemalten Menschen
 publikum(o){const c=document.createElement('canvas');c.width=1024;c.height=96;const g=c.getContext('2d');let z=11;const r=()=>(z=z*16807%2147483647)/2147483647,haut=['#e8b996','#c98f68','#8d5a3c','#f0c9a8','#5f3d2a'],hemd=['#c8372d','#294a78','#f2f2ee','#e8b72a','#3a7a55','#7fb8dc','#1d2126','#d9772b','#8a8f96'];
  for(let i=0;i<20;i++){if(r()<.14)continue;const x=25+i*51.2+r()*8-4,k=hemd[Math.floor(r()*9)],y=6+r()*12;g.fillStyle=k;g.beginPath();g.moveTo(x-17,96);g.lineTo(x-16,y+38);g.quadraticCurveTo(x-13,y+28,x,y+27);g.quadraticCurveTo(x+13,y+28,x+16,y+38);g.lineTo(x+17,96);g.fill();
   g.fillStyle=haut[Math.floor(r()*5)];g.beginPath();g.arc(x,y+15,9.5,0,7);g.fill();if(r()<.6){g.fillStyle=hemd[Math.floor(r()*9)];g.beginPath();g.arc(x,y+12,10,Math.PI,0);g.fill()}
   if(r()<.12){g.fillStyle=k;g.fillRect(x-19,y-4,6,44);g.fillRect(x+13,y-4,6,44)}}
  const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.wrapS=THREE.RepeatWrapping;t.anisotropy=4;
  const p=o.geometry.attributes.position,uv=new Float32Array(p.count*2);let u=0;for(let i=0;i<p.count;i+=2){const d=i?Math.hypot(p.getX(i)-p.getX(i-2),p.getZ(i)-p.getZ(i-2)):99;u=d<14&&Math.abs(p.getY(i)-p.getY(i-2))<.01?u+d/10:Math.random();uv.set([u,0,u,1],i*2)}
  o.geometry.setAttribute('uv',new THREE.BufferAttribute(uv,2));o.material=new THREE.MeshStandardMaterial({map:t,alphaTest:.4,flatShading:true,side:THREE.DoubleSide,roughness:1});this.patch(o.material);
  // Farbe aus verkleinerten Bildstufen zurückrechnen, sonst wird das Publikum in der Ferne schwarz
  const alt=o.material.onBeforeCompile;o.material.onBeforeCompile=s=>{alt(s);s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','vec4 bt=texture2D(map,vUv);bt.rgb/=max(bt.a,.05);diffuseColor*=mapTexelToLinear(bt);')};o.material.customProgramCacheKey=()=>'publikum'}
 // ---- Menschen im Infield und auf den Vorplätzen; ein Teil geht umher
 menschen(){const L=this.u.menschen,F=['#c8372d','#294a78','#f2f2ee','#e8b72a','#3a7a55','#7fb8dc','#30343a','#d9772b'],A=['#e8b996','#c98f68','#8d5a3c'],teil=(g,n,f)=>{const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:1});this.patch(m);const q=new THREE.InstancedMesh(g,m,n);L.forEach((a,i)=>q.setColorAt(i,Wagenbau.linear(f(a,i))));q.frustumCulled=false;this.S.add(q);return q};
  const beine=new THREE.CylinderGeometry(.15,.13,.82,5);beine.translate(0,.41,0);const rumpf=new THREE.CylinderGeometry(.22,.17,.62,6);rumpf.translate(0,1.13,0);const kopf=new THREE.SphereGeometry(.125,6,5);kopf.translate(0,1.6,0);
  this.leute=[teil(beine,L.length,(a,i)=>i%3?'#2b3444':'#8a7a5e'),teil(rumpf,L.length,a=>F[a[4]]),teil(kopf,L.length,(a,i)=>A[i%3])];this.puppe=new THREE.Object3D();this.leutestellen(true)}
 leutestellen(alle){const P=this.puppe;this.u.menschen.forEach((a,i)=>{const geht=i%5===0&&a[2]<1;if(!alle&&!geht&&i%4!==this.runde)return;let x=a[0],y=a[1],w=a[3];
   if(geht){const q=this.t*.12+i;x+=Math.cos(q)*3.2;y+=Math.sin(q)*2.2;w=-q}P.position.set(x,a[2]+Math.abs(Math.sin(this.t*(geht?5:1.6)+i))*.04,-y);P.rotation.y=w+(geht?0:Math.sin(this.t*.4+i)*.3);P.updateMatrix();for(const m of this.leute)m.setMatrixAt(i,P.matrix)});
  for(const m of this.leute)m.instanceMatrix.needsUpdate=true}
 // ---- Fahnen: alle in einem Netz, die Wellen rechnet die Grafikkarte
 fahnen(){const f=['#c8372d','#294a78','#f2f2ee','#e8b72a','#3a7a55','#7fb8dc'],pos=[],col=[],w=[],idx=[],st=new THREE.CylinderGeometry(.045,.05,1,5);st.translate(0,.5,0);const sm=new THREE.MeshStandardMaterial({color:0xb8bdc2,roughness:.6});this.patch(sm);const sq=new THREE.InstancedMesh(st,sm,this.u.fahnen.length);sq.frustumCulled=false;
  this.u.fahnen.forEach(([x,y,z,h,k],i)=>{sq.setMatrixAt(i,new THREE.Matrix4().makeScale(1,h,1).setPosition(x,z,-y));const o=pos.length/3,b=h>6.5?2.7:1.9,H=b*.62,q=Wagenbau.linear(f[k]);
   for(let a=0;a<=6;a++)for(let c=0;c<2;c++){pos.push(x+b*a/6*.94,z+h-.05-c*H,-y-b*a/6*.34);const s=c||k%2?q:q;col.push(s.r,s.g,s.b);w.push(a/6,i*1.7)}for(let a=0;a<6;a++){const e=o+a*2;idx.push(e,e+1,e+2,e+1,e+3,e+2)}});
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.setAttribute('welle',new THREE.Float32BufferAttribute(w,2));g.setIndex(idx);g.computeVertexNormals();
  const m=new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,roughness:1});this.patch(m);const alt=m.onBeforeCompile;this.zeit={value:0};m.onBeforeCompile=s=>{s.uniforms.uZeit=this.zeit;s.vertexShader='attribute vec2 welle;uniform float uZeit;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed.z+=sin(welle.x*6.-uZeit*5.+welle.y)*.28*welle.x;transformed.y-=welle.x*welle.x*.22;');alt(s)};m.customProgramCacheKey=()=>'fahne';
  const q=new THREE.Mesh(g,m);q.frustumCulled=false;this.S.add(sq,q)}
 // ---- Elektrowagen auf der Infield-Straße
 wagen(){const w=this.u.wege[0].map(([x,y])=>new THREE.Vector3(x,.05,-y));this.bahn=new THREE.CatmullRomCurve3(w);const l=this.bahn.getLength();this.karren=[];
  for(let i=0;i<7;i++){const g=new THREE.Group(),k=(f,a,b,c,x,y,z)=>{const m=new THREE.MeshStandardMaterial({color:Wagenbau.linear(f),roughness:.7});this.patch(m);const q=new THREE.Mesh(new THREE.BoxGeometry(a,b,c),m);q.position.set(x,y,z);g.add(q)};
   k(['#f2f2ee','#c8372d','#294a78'][i%3],1.2,.5,2.4,0,.5,0);k('#f2f2ee',1.3,.06,1.9,0,1.95,.1);k('#2a2d31',1.1,.45,.5,0,.95,.35);for(const s of [-.55,.55])for(const z of [-.75,.95])k('#8f959b',.05,1.2,.05,s,1.35,z);for(const s of [-.5,.5])for(const z of [-.8,.8])k('#17181a',.18,.42,.42,s,.21,z);
   k(['#d9772b','#7fb8dc','#e8b72a'][i%3],.4,.55,.3,-.25,1.4,.3);k('#e8b996',.22,.24,.22,-.25,1.8,.3);this.S.add(g);this.karren.push({g,u:i/7,r:i%2?1:-1,v:(4.2+i%3)/l})}}
 // ---- Lichtschein an allen Lampen
 schein(){const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),v=g.createRadialGradient(32,32,0,32,32,32);v.addColorStop(0,'rgba(255,255,255,1)');v.addColorStop(.16,'rgba(255,255,255,.75)');v.addColorStop(.4,'rgba(255,255,255,.16)');v.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=v;g.fillRect(0,0,64,64);const t=new THREE.CanvasTexture(c);this.sch=[];
  for(const [art,gr,f] of [[[0],15,0xeaf2ff],[[1,3],3.4,0xffc070],[[2],5,0xe8eef6]]){const p=[];for(const l of this.u.lampen)if(art.includes(l[3]))p.push(l[0],l[2],-l[1]);const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(p,3));
   const m=new THREE.Points(q,new THREE.PointsMaterial({size:gr,map:t,color:f,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));m.visible=false;m.renderOrder=3;this.S.add(m);this.sch.push(m)}}
 nacht(an){this.dunkel=an;document.body.classList.toggle('dunkel',an);this.N.value=an?1:0;this.S.background.set(an?0x0b1222:0xa9cbe3);this.hl.intensity=an?.10:.75;this.hl.color.set(an?0x8fa6d8:0xffffff);this.sonne.intensity=an?.05:.75;for(const m of this.sch)m.visible=an;this.lampen.color.set(an?0xffffff:0xc9ced2);
  for(const m of this.fenster||[]){m.emissive=new THREE.Color(an?0xffc98a:0);m.emissiveIntensity=an?.42:0}
  this.S.traverse(o=>{if(o.isMesh&&o.material.envMap){const m=o.material;this.patch(m);if(m.hell==null)m.hell=m.envMapIntensity;m.envMapIntensity=m.hell*(an?.16:1)}})}
 lauf(dt,z){this.t+=dt;this.zeit.value=this.t;this.runde=((this.runde||0)+1)%4;if(!ruhig){this.leutestellen(false);
   for(const k of this.karren){k.u+=k.v*k.r*dt;if(k.u>1||k.u<0){k.r*=-1;k.u=Math.max(0,Math.min(1,k.u))}const p=this.bahn.getPointAt(k.u),d=this.bahn.getTangentAt(k.u).multiplyScalar(k.r);k.g.position.copy(p).add(new THREE.Vector3(-d.z,0,d.x).multiplyScalar(1.4));k.g.rotation.y=Math.atan2(-d.x,-d.z)}}
  // Scheinwerfer für den Wagen im Bild: der Infield-Kurs hat kein Flutlicht
  const an=this.dunkel&&z&&z.pos&&z.wegname==='Infield';this.strahl.intensity=an?2.6:0;if(an){this.strahl.position.copy(z.pos).addScaledVector(z.vor,2.2).addScaledVector(z.auf,.75);this.strahl.target.position.copy(z.pos).addScaledVector(z.vor,40).addScaledVector(z.auf,-.6)}}
}
