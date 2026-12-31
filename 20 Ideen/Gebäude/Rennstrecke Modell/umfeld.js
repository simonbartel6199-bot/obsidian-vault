// Leben und Licht rund um die Strecke: Publikum, Menschen, Fahnen, Elektrowagen, Himmel, Tag, Dämmerung und Nacht.
// Nachts beleuchtet eine Lichtkarte von oben alles, was unter Lampen liegt; so braucht es keine hundert Lichtquellen.
const LICHT={b:1500,h:1780,x:-50,y:-145};              // Ausschnitt in m und seine Mitte
// Uhrzeiten zur Auswahl; die Sonne geht um 6 im Osten auf, steht mittags im Süden und geht um 18 Uhr im Westen unter
const ZEITEN={'Tag':13.4,'Sonnenaufgang':6.42,'Sonnenuntergang':17.6,'Nacht':0};
// Stützstellen nach Sonnenhöhe: [Höhe, Zenit, Horizont, Himmelslicht, Stärke, Sonne, Stärke, Lampen, Abendrot]
const HIMMEL=[[-.30,'#060a17','#0d1530','#8fa6d8',.10,'#9fb4e6',.05,1,0],[-.13,'#0c1a3a','#27335c','#8093cc',.20,'#9fb4e6',.03,1,.35],[-.03,'#1d3565','#8a6a78','#a9a4cc',.36,'#ff7a45',.05,.92,1],
 [.05,'#3f66a0','#e6a070','#dcc4c2',.50,'#ff8a48',.62,.42,1],[.13,'#4f82bb','#f0c596','#f4dfcd',.62,'#ffb070',.95,.06,.7],[.27,'#5f98cd','#cfe0ea','#fbf6f0',.72,'#ffe2ba',.86,0,.12],[.55,'#6ba6d6','#b4d3e6','#ffffff',.75,'#fff4e0',.75,0,0]].map(z=>z.map((w,i)=>typeof w==='string'?new THREE.Color(w):w));
class Umfeld{
 constructor(S,modell,F,hl,sonne){this.S=S;this.u=F.umfeld;this.hl=hl;this.sonne=sonne;this.t=0;this.uhr=this.zieluhr=ZEITEN.Tag;this.raffer=false;
  this.N={value:0};this.karte={value:this.lichtkarte(F)};this.stoffe=new Set();
  modell.traverse(o=>{if(!o.isMesh)return;const n=o.name+' '+(o.parent?o.parent.name:'');o.material=o.material.clone();
   if(n.includes('Parkplatz'))o.visible=false;if(n.includes('Publikum'))this.publikum(o);else if(n.includes('Lampen'))this.lampen=o.material=new THREE.MeshBasicMaterial({color:0xc9ced2});
   else if(/Glas|Kiosk Tueren/.test(n)){(this.fenster=this.fenster||[]).push(o.material);this.patch(o.material)}else this.patch(o.material);
   if(n.includes('becken Wasser')){o.material.roughness=.18;o.material.metalness=.25}
   if(n.includes('Netz')){o.material.depthWrite=false;o.renderOrder=2}});
  this.menschen();this.fahnen();this.wagen();this.schein();
  this.strahl=new THREE.SpotLight(0xfff2dc,0,170,.42,.55,1.1);S.add(this.strahl,this.strahl.target);this.himmel();this.aussen=new Aussen(this,S,this.u.aussen);this.camping=new Camping(this.aussen,this.u.versorgung.camper);this.licht()}
 get dunkel(){return this.N.value>.3}
 // ---- Lichtkarte: Nord oben, 1 m = 1 Bildpunkt
 lichtkarte(F){const c=document.createElement('canvas');c.width=LICHT.b;c.height=LICHT.h;const g=c.getContext('2d'),w=F.wege.Oval,X=x=>x-LICHT.x+LICHT.b/2,Y=y=>LICHT.h/2-y+LICHT.y;g.fillStyle='#000';g.fillRect(0,0,c.width,c.height);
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
  const t=new THREE.CanvasTexture(c);t.minFilter=THREE.LinearFilter;t.generateMipmaps=false;return ablegen(t)}
 patch(m){if(this.stoffe.has(m)||!m.isMeshStandardMaterial)return;this.stoffe.add(m);const N=this.N,K=this.karte;
  m.onBeforeCompile=s=>{s.uniforms.uNacht=N;s.uniforms.uKarte=K;
   s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWelt;').replace('#include <project_vertex>','#include <project_vertex>\nvec4 weltP=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nweltP=instanceMatrix*weltP;\n#endif\nvWelt=(modelMatrix*weltP).xyz;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWelt;uniform float uNacht;uniform sampler2D uKarte;').replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
    if(uNacht>0.){vec3 nw=normalize(cross(dFdx(vWelt),dFdy(vWelt)));vec3 kl=texture2D(uKarte,vec2((vWelt.x-(${LICHT.x.toFixed(1)}))/${LICHT.b}.+.5,.5+(-vWelt.z-(${LICHT.y.toFixed(1)}))/${LICHT.h}.)).rgb;totalEmissiveRadiance+=diffuseColor.rgb*kl*uNacht*(.62+.62*abs(nw.y)+.25*abs(nw.z));}`)};
  m.customProgramCacheKey=()=>'nacht';m.needsUpdate=true}
 // ---- Publikum auf den Tribünen: je Reihe ein Band mit gemalten Menschen
 publikum(o){const c=document.createElement('canvas');c.width=1024;c.height=96;const g=c.getContext('2d');let z=11;const r=()=>(z=z*16807%2147483647)/2147483647,haut=['#e8b996','#c98f68','#8d5a3c','#f0c9a8','#5f3d2a'],hemd=['#c8372d','#294a78','#f2f2ee','#e8b72a','#3a7a55','#7fb8dc','#1d2126','#d9772b','#8a8f96'];
  for(let i=0;i<20;i++){if(r()<.14)continue;const x=25+i*51.2+r()*8-4,k=hemd[Math.floor(r()*9)],y=6+r()*12;g.fillStyle=k;g.beginPath();g.moveTo(x-17,96);g.lineTo(x-16,y+38);g.quadraticCurveTo(x-13,y+28,x,y+27);g.quadraticCurveTo(x+13,y+28,x+16,y+38);g.lineTo(x+17,96);g.fill();
   g.fillStyle=haut[Math.floor(r()*5)];g.beginPath();g.arc(x,y+15,9.5,0,7);g.fill();if(r()<.6){g.fillStyle=hemd[Math.floor(r()*9)];g.beginPath();g.arc(x,y+12,10,Math.PI,0);g.fill()}
   if(r()<.12){g.fillStyle=k;g.fillRect(x-19,y-4,6,44);g.fillRect(x+13,y-4,6,44)}}
  const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.wrapS=THREE.RepeatWrapping;t.anisotropy=4;ablegen(t);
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
   const m=new THREE.Points(q,new THREE.PointsMaterial({size:gr,map:t,color:f,fog:false,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));m.visible=false;m.renderOrder=3;this.S.add(m);this.sch.push(m)}}
 // ---- Himmel: Kuppel um die Kamera mit Sonne, Abendrot und Sternen
 himmel(){this.H={zen:{value:new THREE.Color()},hor:{value:new THREE.Color()},rot:{value:new THREE.Color()},so:{value:new THREE.Vector3()},gl:{value:0},st:{value:0}};
  const m=new THREE.ShaderMaterial({uniforms:this.H,side:THREE.BackSide,depthTest:false,depthWrite:false,vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*100.,1.);}',
   fragmentShader:`varying vec3 p;uniform vec3 zen,hor,rot,so;uniform float gl,st;float w(vec3 q){return fract(sin(dot(q,vec3(12.99,78.23,37.72)))*43758.5);}
    void main(){vec3 d=normalize(p);float h=max(d.y,0.),c=dot(d,so);vec3 f=mix(hor,zen,pow(h,.45));vec2 a=normalize(d.xz+1e-5),b=normalize(so.xz+1e-5);float z=max(dot(a,b),0.);
    f=mix(f,rot,clamp(gl*pow(z,3.)*exp(-h*5.5),0.,.92));f+=vec3(1.,.86,.62)*(pow(max(c,0.),90.)*.32*step(-.06,so.y)+smoothstep(.99945,.9998,c)*step(-.004,d.y)*1.2);
    if(st>0.){vec3 q=floor(d*130.);float s=w(q);f+=st*step(.9966,s)*smoothstep(.55,.1,length(fract(d*130.)-.5))*(.35+.65*w(q+7.))*smoothstep(.02,.25,d.y);}
    gl_FragColor=vec4(f,1.);}`});
  const k=new THREE.Mesh(new THREE.SphereGeometry(1,32,20),m);k.frustumCulled=false;k.renderOrder=-10;this.S.add(k);this.S.fog=new THREE.Fog(0xa9cbe3,2200,6200)}
 stelleZeit(n){this.raffer=n==='Zeitraffer';if(!this.raffer)this.zieluhr=ZEITEN[n]}
 springe(n){this.stelleZeit(n);this.uhr=this.zieluhr;this.licht()}
 // Neue Wagen an Lichtkarte und Tageszeit anschließen
 anschluss(){this.S.traverse(o=>{if(o.isMesh&&o.material.envMap){const m=o.material;this.patch(m);if(m.hell==null){m.hell=m.envMapIntensity;(this.spiegel=this.spiegel||[]).push(m)}m.envMapIntensity=m.hell*(1-.84*this.N.value)}})}
 licht(){const w=(this.uhr-6)/12*Math.PI,s=Math.sin(w),d=new THREE.Vector3(Math.cos(w),s*.82,s*.57).normalize(),e=d.y,T=HIMMEL;let i=0;while(i<T.length-2&&e>T[i+1][0])i++;const A=T[i],B=T[i+1],f=Math.max(0,Math.min(1,(e-A[0])/(B[0]-A[0]))),z=n=>A[n]+(B[n]-A[n])*f,F=n=>A[n].clone().lerp(B[n],f),N=z(7),H=this.H;
  this.N.value=N;H.zen.value.copy(F(1));H.hor.value.copy(F(2));H.so.value.copy(d);H.gl.value=z(8);H.st.value=Math.max(0,Math.min(1,(-e-.02)*7));H.rot.value.set(this.uhr<12?'#ffab86':'#ff7a34').lerp(new THREE.Color('#b8506a'),Math.max(0,Math.min(1,-e*6)));
  this.S.fog.color.copy(F(2));this.hl.color.copy(F(3));this.hl.intensity=z(4);this.hl.groundColor.set(0x9a9a80).lerp(new THREE.Color(0x3a4260),N*.6);this.sonne.color.copy(F(5));this.sonne.intensity=z(6);this.sonne.position.copy(e>-.04?d:new THREE.Vector3(-.5,.6,.5)).multiplyScalar(900);
  document.body.classList.toggle('dunkel',N>.15);for(const m of this.sch){m.visible=N>.02;m.material.opacity=N}this.lampen.color.setHex(0xc9ced2).lerp(new THREE.Color(0xffffff),N);
  for(const m of this.fenster||[]){m.emissive.set(0xffc98a);m.emissiveIntensity=.42*N}for(const m of this.spiegel||[])m.envMapIntensity=m.hell*(1-.84*N)}
 lauf(dt,z,C){this.t+=dt;if(this.raffer){this.uhr=(this.uhr+dt*(this.N.value>.99||this.sonne.position.y>300?.3:.1))%24;this.licht()}
  else if(this.uhr!==this.zieluhr){const d=((this.zieluhr-this.uhr+12)%24+24)%24-12,m=Math.max(.12,Math.abs(d)*.9)*dt;this.uhr=Math.abs(d)<=m?this.zieluhr:(this.uhr+Math.sign(d)*m+24)%24;this.licht()}
  this.aussen.lauf(dt,C);if(C)this.camping.lauf(C);this.zeit.value=this.t;this.runde=((this.runde||0)+1)%4;if(!ruhig){this.leutestellen(false);
   for(const k of this.karren){k.u+=k.v*k.r*dt;if(k.u>1||k.u<0){k.r*=-1;k.u=Math.max(0,Math.min(1,k.u))}const p=this.bahn.getPointAt(k.u),d=this.bahn.getTangentAt(k.u).multiplyScalar(k.r);k.g.position.copy(p).add(new THREE.Vector3(-d.z,0,d.x).multiplyScalar(1.4));k.g.rotation.y=Math.atan2(-d.x,-d.z)}}
  // Scheinwerfer für den Wagen im Bild: der Infield-Kurs hat kein Flutlicht
  const an=this.dunkel&&z&&z.pos&&z.wegname==='Infield';this.strahl.intensity=an?2.6:0;if(an){this.strahl.position.copy(z.pos).addScaledVector(z.vor,2.2).addScaledVector(z.auf,.75);this.strahl.target.position.copy(z.pos).addScaledVector(z.vor,40).addScaledVector(z.auf,-.6)}}
}
