// Alles vor den Toren, das sich bewegt oder Schrift trägt: parkende Autos, Schilder, Bäume, Traktorbahnen, Verkehr.
// Von weitem sind die Autos auf den Boden gemalt, rund um die Kamera stehen an denselben Stellen echte Körper.
class Aussen{
 constructor(U,S,D){this.U=U;this.S=S;this.D=D;this.P=new THREE.Object3D();this.t=0;const z=(s=>()=>(s=s*16807%2147483647)/2147483647)(41);this.z=z;
  // Kachel: 20 Stellplätze breit, zwei Doppelreihen tief; jeder Eintrag ein Auto oder frei
  const F=['#f1f2f2','#f1f2f2','#c9ced2','#8f959b','#2b2f34','#17191c','#17191c','#a8231f','#24477c','#5b6b7a','#6d5a44','#2f5a45'];
  this.K=Array.from({length:4},()=>Array.from({length:20},()=>z()<.05?null:{f:F[Math.floor(z()*F.length)],g:z()<.42?1:0,x:(z()-.5)*.26,y:(z()-.5)*.5,r:z()<.5}));
  this.felder();this.autos();this.schilder();this.baeume();this.bahnen();this.verkehr()}
 stoff(o){const m=new THREE.MeshStandardMaterial(Object.assign({roughness:.9},o));this.U.patch(m);return m}
 felder(){const [b,t,g]=this.D.platz,M=2*t+g,s=20,W=20*b,H=2*M;this.M=M;this.teile=[];
  for(const art of ['Asphalt','Schotter','Gras']){const c=document.createElement('canvas');c.width=Math.round(W*s);c.height=Math.round(H*s);const G=c.getContext('2d');G.fillStyle={Asphalt:'#5c5f64',Schotter:'#a89f8d',Gras:'#7f9a5a'}[art];G.fillRect(0,0,c.width,c.height);
   for(let i=0;i<9000;i++){G.fillStyle=this.z()<.5?'rgba(0,0,0,.05)':'rgba(255,255,255,.05)';G.fillRect(this.z()*c.width,this.z()*c.height,3,3)}
   if(art!=='Asphalt'){G.fillStyle=art==='Gras'?'rgba(150,130,90,.35)':'rgba(120,110,95,.25)';for(let m=0;m<2;m++)for(const q of [.28,.62])G.fillRect(0,(m*M+t+g*q-.3)*s,c.width,.7*s)}
   else{G.fillStyle='rgba(245,245,245,.85)';for(let r=0;r<4;r++)for(let i=0;i<20;i++)G.fillRect(i*b*s-1,this.reihe(r)*s-t/2*s,2,t*s)}
   for(let r=0;r<4;r++)for(let i=0;i<20;i++){const a=this.K[r][i];if(!a)continue;const l=a.g?4.9:4.4,w=a.g?1.95:1.8;G.save();G.translate((i+.5)*b*s+a.x*s,(this.reihe(r)+a.y)*s);if(!a.r)G.rotate(Math.PI);
    G.fillStyle='rgba(0,0,0,.35)';G.fillRect(-w/2*s-2,-l/2*s-2,w*s+7,l*s+7);G.fillStyle=a.f;G.beginPath();const R=.35*s,x=-w/2*s,y=-l/2*s;G.moveTo(x+R,y);G.arcTo(x+w*s,y,x+w*s,y+l*s,R);G.arcTo(x+w*s,y+l*s,x,y+l*s,R);G.arcTo(x,y+l*s,x,y,R);G.arcTo(x,y,x+w*s,y,R);G.fill();
    G.fillStyle='#1b2127';G.fillRect(-w*.42*s,-l*.24*s,w*.84*s,l*.56*s);G.fillStyle=a.f;G.fillRect(-w*.36*s,-l*.10*s,w*.72*s,l*.32*s);G.restore()}
   const T=new THREE.CanvasTexture(c);T.encoding=THREE.sRGBEncoding;T.wrapS=T.wrapT=THREE.RepeatWrapping;T.anisotropy=8;ablegen(T);const p=[],uv=[],ix=[];
   this.D.felder.forEach((f,n)=>{if(f[5]!==art)return;const [x0,x1,y0,y1]=f,N=Math.floor((x1-x0-8)/2/b),R=Math.floor((y1-y0)/M),oy=y0+((y1-y0)-R*M)/2;for(const x of [x0,x1-N*b]){const e={x,y:oy,N,R,o:n*7%20};this.teile.push(e);const k=p.length/3;p.push(x,-.2,-oy,x+N*b,-.2,-oy,x+N*b,-.2,-oy-R*M,x,-.2,-oy-R*M);
     // Bildzeile 0 liegt oben: v = 1 - Tiefe / Kachelhöhe
     const u0=e.o/20,u1=(e.o+N)/20,v1=1-R/2;uv.push(u0,1,u1,1,u1,v1,u0,v1);ix.push(k,k+1,k+2,k,k+2,k+3)}
    // Rest des Feldes ohne Autos: Querfahrt in der Mitte und die Ränder oben und unten
    for(const [a,c,d,e] of [[x0+N*b,x1-N*b,y0,y1],[x0,x0+N*b,y0,oy],[x0,x0+N*b,oy+R*M,y1],[x1-N*b,x1,y0,oy],[x1-N*b,x1,oy+R*M,y1]]){const k=p.length/3;p.push(a,-.2,-d,c,-.2,-d,c,-.2,-e,a,-.2,-e);for(let i=0;i<4;i++)uv.push(.5,1-(t+g*.45)/H);ix.push(k,k+1,k+2,k,k+2,k+3)}});
   const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(p,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));q.setIndex(ix);q.computeVertexNormals();this.S.add(new THREE.Mesh(q,this.stoff({map:T,roughness:1})))}}
 // Mitte der Reihe r in der Kachel, von ihrer südlichen Kante aus
 reihe(r){const [,t,g]=this.D.platz;return Math.floor(r/2)*this.M+(r%2?1.5*t+g:t/2)}
 // ---- Autokörper: Karosserie in Wagenfarbe, dazu Scheiben und Räder
 autoform(gr){const k=[],an=(f,b,h,l,x,y,z,o=1)=>{const g=new THREE.BoxGeometry(b,h,l),p=g.attributes.position;for(let i=0;i<p.count;i++)if(p.getY(i)>0){p.setX(i,p.getX(i)*o);p.setZ(i,p.getZ(i)*(o<1?o*.94:1))}g.translate(x,y,z);k.push([f,g.toNonIndexed()])};
  const L=gr?4.9:4.4,B=gr?1.95:1.8,h=gr?1.05:.82;an(0,B,h-.28,L,0,(h+.28)/2,0);an(1,B*.92,gr?.62:.52,L*.56,0,h+(gr?.31:.26),L*.06,.84);an(0,B*.76,.05,L*.42,0,h+(gr?.64:.54),L*.06);for(const s of [-1,1])for(const z of [-1,1])an(2,.24,.62,.62,s*(B/2-.12),.31,z*L*.31);
  for(const s of [-1,1]){an(3,.36,.13,.05,s*B*.36,h-.12,-L/2-.01);an(4,.34,.14,.05,s*B*.37,h-.1,L/2+.01)}
  const p=[],n=[],c=[];const F=[[1,1,1],[.012,.018,.024],[.009,.009,.01],[.75,.78,.8],[.35,.02,.02]];for(const [f,g] of k){p.push(...g.attributes.position.array);g.computeVertexNormals();n.push(...g.attributes.normal.array);for(let i=0;i<g.attributes.position.count;i++)c.push(f===0?1:0,...F[f])}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));const lack=[],fest=[];for(let i=0;i<c.length;i+=4){lack.push(c[i]);fest.push(c[i+1],c[i+2],c[i+3])}
  g.setAttribute('lack',new THREE.Float32BufferAttribute(lack,1));g.setAttribute('fest',new THREE.Float32BufferAttribute(fest,3));return g}
 autostoff(){if(this.am)return this.am;const m=this.stoff({color:0xffffff,roughness:.45}),alt=m.onBeforeCompile;m.onBeforeCompile=s=>{alt(s);s.vertexShader='attribute float lack;attribute vec3 fest;\n'+s.vertexShader.replace('#include <color_vertex>','#include <color_vertex>\n#ifdef USE_INSTANCING_COLOR\nvColor.xyz=mix(fest,instanceColor.xyz,lack);\n#endif')};m.customProgramCacheKey=()=>'auto';return this.am=m}
 autos(){this.G=[this.autoform(0),this.autoform(1)];this.nah=this.G.map(g=>{const q=new THREE.InstancedMesh(g,this.autostoff(),1700);q.frustumCulled=false;q.setColorAt(0,new THREE.Color());q.count=0;this.S.add(q);return q});this.wo=new THREE.Vector3(1e9,0,0);this.farbe={}}
 stelleAutos(C){const v=new THREE.Vector3(0,0,-1).applyQuaternion(C.quaternion);v.y=0;v.normalize();const m=C.position.clone().addScaledVector(v,95);if(m.distanceTo(this.wo)<22)return;this.wo.copy(m);const r=C.position.y<190?135:0,b=this.D.platz[0],P=this.P,n=[0,0];
  if(r)for(const e of this.teile){const y0=-m.z,W=e.N*b,H=e.R*this.M;if(m.x+r<e.x||m.x-r>e.x+W||y0+r<e.y||y0-r>e.y+H)continue;
   for(let R=0;R<e.R*2;R++){const k=R%4,y=e.y+Math.floor(R/4)*2*this.M+this.reihe(k);if(Math.abs(y-y0)>r)continue;for(let i=Math.max(0,Math.floor((m.x-r-e.x)/b));i<Math.min(e.N,(m.x+r-e.x)/b);i++){const a=this.K[k][(i+e.o)%20];if(!a||n[a.g]>=1700||Math.hypot(e.x+i*b-m.x,y-y0)>r)continue;
     P.position.set(e.x+(i+.5)*b+a.x,-.2,-y-a.y);P.rotation.set(0,a.r?Math.PI:0,0);P.updateMatrix();const q=this.nah[a.g];q.setMatrixAt(n[a.g],P.matrix);q.setColorAt(n[a.g]++,this.farbe[a.f]||(this.farbe[a.f]=Wagenbau.linear(a.f)))}}}
  this.nah.forEach((q,i)=>{q.count=n[i];q.instanceMatrix.needsUpdate=true;q.instanceColor.needsUpdate=true})}
 // ---- Schilder: alle auf einem Bild, nachts leuchten sie
 schilder(){const c=document.createElement('canvas');c.width=2048;c.height=2048;const g=c.getContext('2d'),wo={};let x=0,y=0,z=0;const p=[],uv=[],ix=[];g.textAlign='center';g.textBaseline='middle';
  for(const [X,Y,Z,gr,b,h,t,f] of this.D.schilder){const k=t+f+b+h;if(!wo[k]){const H=h>3?120:64,W=Math.min(2040,Math.round(H*b/h));if(x+W>2048){x=0;y+=z+4;z=0}z=Math.max(z,H);wo[k]=[x,y,W,H];g.fillStyle=f;g.fillRect(x,y,W,H);const du=hell(f)&&/^#f/.test(f)&&b<2;g.strokeStyle=du?'#14181c':'#fff';g.lineWidth=3;if(t.length>1)g.strokeRect(x+4,y+4,W-8,H-8);g.fillStyle=du?'#14181c':'#fff';let s=H*.66;do g.font=`700 ${s}px Barlow,Arial,sans-serif`;while(g.measureText(t).width>W-(t.length>1?22:6)&&(s-=2)>12);g.fillText(t,x+W/2,y+H/2+3);x+=W+4}
   const [u,v,W,H]=wo[k],w=Math.PI-gr*Math.PI/180,o=p.length/3;for(const [a,e] of [[-1,-1],[1,-1],[1,1],[-1,1]]){p.push(X+Math.cos(w)*a*b/2,Z+e*h/2,-Y-Math.sin(w)*a*b/2);uv.push((u+(a+1)/2*W)/2048,1-(v+(1-e)/2*H)/2048)}ix.push(o,o+1,o+2,o,o+2,o+3)}if(y+z>2048)console.warn('Schilder: Bild ist voll')
  const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=8;ablegen(t);const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(p,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));q.setIndex(ix);this.S.add(new THREE.Mesh(q,new THREE.MeshBasicMaterial({map:t})))}
 baeume(){const B=this.D.baeume,k=new THREE.IcosahedronGeometry(1,1),s=new THREE.CylinderGeometry(.13,.2,1,5);s.translate(0,.5,0);const p=k.attributes.position;for(let i=0;i<p.count;i++){const v=new THREE.Vector3().fromBufferAttribute(p,i),f=1+.16*Math.sin(v.x*7+v.y*5)*Math.cos(v.z*6);p.setXYZ(i,v.x*f,v.y*f,v.z*f)}
  const a=new THREE.InstancedMesh(k,this.stoff({flatShading:true,roughness:1}),B.length),b=new THREE.InstancedMesh(s,this.stoff({color:0x5a4632}),B.length),P=this.P,F=['#55793f','#64894a','#4a6d3c','#74924f'].map(Wagenbau.linear);
  B.forEach(([x,y,h],i)=>{P.position.set(x,h*.62-.3,-y);P.rotation.set(0,i,0);P.scale.set(h*.27,h*.40,h*.27);P.updateMatrix();a.setMatrixAt(i,P.matrix);a.setColorAt(i,F[i%4]);P.position.y=-.3;P.scale.set(1.3,h*.5,1.3);P.updateMatrix();b.setMatrixAt(i,P.matrix)});P.scale.set(1,1,1);a.frustumCulled=b.frustumCulled=false;this.S.add(a,b)}
 // ---- Traktorbahnen: Traktor mit drei offenen Wagen, fahren im Kreis zwischen den Parkplätzen und den Toren
 bahnen(){this.weg=this.D.bahn.concat([this.D.bahn[0]]);this.weglang=[0];for(let i=1;i<this.weg.length;i++)this.weglang.push(this.weglang[i-1]+Math.hypot(this.weg[i][0]-this.weg[i-1][0],this.weg[i][1]-this.weg[i-1][1]));this.zuege=[];
  const st={},k=(g,f,a,b,c,x,y,z)=>{const q=new THREE.Mesh(new THREE.BoxGeometry(a,b,c),st[f]||(st[f]=this.stoff({color:Wagenbau.linear(f)})));q.position.set(x,y,z);g.add(q)};
  for(let n=0;n<5;n++){const z=[];for(let i=0;i<4;i++){const g=new THREE.Group();if(!i){k(g,'#c8372d',1.1,.8,1.7,0,1.05,-.7);k(g,'#c8372d',1.7,.25,1.2,0,1.0,.6);k(g,'#17191c',1.3,1.0,1.2,0,1.75,.55);k(g,'#f2f2ee',1.5,.1,1.5,0,2.3,.55);for(const s of [-1,1]){k(g,'#17191c',.4,1.3,1.3,s*.95,.65,.75);k(g,'#17191c',.25,.75,.75,s*.75,.38,-1.15)}}
    else{k(g,'#6d4f35',2.2,.2,5.4,0,.85,0);k(g,'#f2f2ee',2.3,.08,5.6,0,2.7,0);k(g,'#294a78',2.32,.3,5.62,0,2.55,0);for(const s of [-1,1]){for(const e of [-2.5,0,2.5])k(g,'#9aa0a6',.08,1.7,.08,s*1.05,1.75,e);for(const e of [-1.7,1.7])k(g,'#17191c',.25,.7,.7,s*.9,.35,e);k(g,'#6d4f35',.35,.35,5,s*.6,1.15,0);for(let e=0;e<5;e++)k(g,['#c8372d','#e8b72a','#7fb8dc','#f2f2ee','#3a7a55'][(e+n+i)%5],.36,.6,.32,s*.6,1.6,-2+e)}}
    this.S.add(g);z.push(g)}this.zuege.push({z,s:n/5*this.weglang[4]})}}
 punkt(s){const L=this.weglang,G=L[L.length-1];s=(s%G+G)%G;let i=1;while(L[i]<s)i++;const a=this.weg[i-1],b=this.weg[i],f=(s-L[i-1])/(L[i]-L[i-1]);const dx=(b[0]-a[0])/(L[i]-L[i-1]),dy=(b[1]-a[1])/(L[i]-L[i-1]);return[a[0]+(b[0]-a[0])*f+dy*2.8,a[1]+(b[1]-a[1])*f-dx*2.8]}
 // ---- Verkehr auf der Landstraße, rechts gefahren
 verkehr(){const q=this.fluss=new THREE.InstancedMesh(this.G[0],this.autostoff(),34);q.frustumCulled=false;this.fl=Array.from({length:34},(_,i)=>({x:-2300+i*140+this.z()*60,r:i%2?1:-1,v:19+this.z()*4}));this.fl.forEach((a,i)=>q.setColorAt(i,Wagenbau.linear(['#f1f2f2','#8f959b','#a8231f','#24477c','#2b2f34'][i%5])));this.S.add(q)}
 lauf(dt,C){this.t+=dt;if(C)this.stelleAutos(C);if(ruhig&&this.steht)return;this.steht=true;
  for(const z of this.zuege){z.s+=4.2*dt;z.z.forEach((g,i)=>{const s=z.s-i*5.9-(i?.4:0),a=this.punkt(s+1.6),b=this.punkt(s-1.6);g.position.set((a[0]+b[0])/2,-.2,-(a[1]+b[1])/2);g.rotation.y=Math.atan2(b[0]-a[0],-(b[1]-a[1]))})}
  const P=this.P;this.fl.forEach((a,i)=>{a.x+=a.r*a.v*dt;if(Math.abs(a.x)>2380)a.x=-a.r*2380;P.position.set(a.x,-.2,1090+a.r*3.6);P.rotation.set(0,-a.r*Math.PI/2,0);P.updateMatrix();this.fluss.setMatrixAt(i,P.matrix)});this.fluss.instanceMatrix.needsUpdate=true}
}
