// Camping vor den Toren: Wohnmobile, Anhänger, Busse und Zelte. Nah an der Kamera genau, weiter weg vereinfacht.
class Camping{
 constructor(A,L){this.A=A;this.L=L;this.wo=new THREE.Vector3(1e9,0,0);const n=[0,1,2,3,4].map(t=>L.filter(c=>c[3]===t).length||1);
  this.F=['#c8372d','#294a78','#e8b72a','#3a7a55','#7fb8dc','#d9772b'].map(Wagenbau.linear);
  this.M=[1,0].map(fein=>n.map((z,t)=>{const q=new THREE.InstancedMesh(this.form(t,fein),A.autostoff(),z);q.setColorAt(0,this.F[0]);q.frustumCulled=false;q.count=0;A.S.add(q);return q}))}
 // Bauteile [Farbe, Breite, Höhe, Länge, x, y unten, z, oben schmaler]; Farbe L = Farbe des Platzes
 form(t,fein){const W=[.80,.80,.76],D=[.012,.018,.024],R=[.01,.01,.011],S=[.45,.47,.5],G=[.55,.56,.54],k=[],an=(f,b,h,l,x,y,z,o=1,ol=o)=>{const g=new THREE.BoxGeometry(b,h,l),p=g.attributes.position;for(let i=0;i<p.count;i++)if(p.getY(i)>0){p.setX(i,p.getX(i)*o);p.setZ(i,p.getZ(i)*ol)}g.translate(x,y+h/2,z);k.push([f,g.toNonIndexed()])};
  const raeder=(x,Z)=>{if(fein)for(const s of [-1,1])for(const z of Z)an(R,.26,.74,.74,x+s*1.05,0,z)},markise=(x,z,l)=>{an('L',2.7,.07,l,x+1.35,2.55,z);if(fein)for(const s of [-1,1])an(S,.06,2.55,.06,x+2.62,0,z+s*(l/2-.05))};
  const pkw=(x,z,f)=>{an(f,1.85,.62,4.7,x,.35,z);an(D,1.66,.55,2.5,x,.97,z+.25,.84);raeder(x,[z-1.5,z+1.5])};
  const tisch=(x,z)=>{if(fein){an([.4,.28,.16],.8,.06,1.7,x,.7,z);an(S,.08,.7,.08,x,0,z);for(const s of [-1,1])an('L',.5,.45,.5,x+s*.85,0,z+.2)}};
  if(t===0){an(W,2.5,2.75,9.6,-1.5,.45,0);an('L',2.54,.42,9.64,-1.5,1.0,0);if(fein){an(D,2.2,1.05,.06,-1.5,1.75,-4.82);for(const z of [-2.6,.2,2.9])an(D,2.56,.62,1.3,-1.5,1.85,z);an(W,1,.3,1.2,-1.5,3.2,-1.5);an(W,1,.3,1.2,-1.5,3.2,2.2);an(G,.06,1.95,.75,-.24,.75,-1.3)}raeder(-1.5,[-3,2.7]);markise(-.25,.9,4.2);tisch(1.3,.6)}
  if(t===1){an(W,2.45,2.5,6.4,-1.5,.6,1.9);an('L',2.49,.35,6.44,-1.5,1.05,1.9);if(fein){for(const z of [.6,3.4])an(D,2.51,.6,1.1,-1.5,1.85,z);an(W,.9,.28,.9,-1.5,3.1,2.4);an(S,.12,.12,1.6,-1.5,.5,-1.9)}raeder(-1.5,[1.6,2.5]);pkw(-1.5,-3.9,'L');markise(-.27,2.2,3.4);tisch(1.2,2)}
  if(t===2){an(W,2,1.75,5.6,-1.6,.4,0);an('L',2.03,.35,5.63,-1.6,.75,0);an(W,1.7,.5,3.6,-1.6,2.15,.5,.8);if(fein){an(D,1.8,.62,.05,-1.6,1.4,-2.82);an(D,2.04,.55,3.6,-1.6,1.45,.3)}raeder(-1.6,[-1.8,1.8]);markise(-.6,.4,3);tisch(.8,.4)}
  if(t===3){an('L',2.6,1.9,3.4,1.2,0,1.6,.03,1);if(fein)an(D,.7,1.2,.04,1.2,0,-.12,.05,1);pkw(-1.5,.3,[.25,.27,.3])}
  if(t===4){an('L',2.9,.8,2.9,1.1,0,1.4,.86);an('L',2.5,.7,2.5,1.1,.8,1.4,.45);if(fein)an(D,.8,1.1,.05,1.1,0,-.06,.7,1);pkw(-1.5,.5,[.5,.5,.48])}
  const p=[],n=[],l=[],c=[];for(const [f,g] of k){g.computeVertexNormals();p.push(...g.attributes.position.array);n.push(...g.attributes.normal.array);for(let i=0;i<g.attributes.position.count;i++){l.push(f==='L'?1:0);c.push(...(f==='L'?W:f))}}
  const g=new THREE.BufferGeometry();for(const [a,b,z] of [['position',p,3],['normal',n,3],['lack',l,1],['fest',c,3]])g.setAttribute(a,new THREE.Float32BufferAttribute(b,z));return g}
 lauf(C){if(C.position.distanceTo(this.wo)<18)return;this.wo.copy(C.position);const P=this.A.P,n=[[0,0,0,0,0],[0,0,0,0,0]],h=C.position.y;
  for(const [x,y,d,t,f] of this.L){const a=Math.hypot(x-C.position.x,y+C.position.z,h)<150?0:1,q=this.M[a][t];P.position.set(x,-.2,-y);P.rotation.set(0,d?Math.PI:0,0);P.updateMatrix();q.setMatrixAt(n[a][t],P.matrix);q.setColorAt(n[a][t]++,this.F[f])}
  this.M.forEach((m,a)=>m.forEach((q,t)=>{q.count=n[a][t];q.instanceMatrix.needsUpdate=true;q.instanceColor.needsUpdate=true}))}
}
