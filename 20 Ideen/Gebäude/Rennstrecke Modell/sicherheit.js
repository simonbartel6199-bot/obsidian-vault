// Bewegtes und Vielfaches zur Sicherheit: Reifenstapel, Lichttafeln der Streckenposten, Blinklichter des Streckendienstes, Wagen vor dem Museum.
class Sicherheit{
 constructor(U,S,D,wagen){this.t=0;const M=new THREE.Matrix4(),n=D.reifen.length/2,g=new THREE.CylinderGeometry(.32,.32,1,9,5),p=g.attributes.position;
  // fünf Reifen je Stapel: an den Fugen etwas schmaler
  for(let i=0;i<p.count;i++){const h=p.getY(i);if(Math.abs(h)<.49&&Math.hypot(p.getX(i),p.getZ(i))>.1){p.setX(i,p.getX(i)*.94);p.setZ(i,p.getZ(i)*.94)}}g.translate(0,.5,0);g.computeVertexNormals();
  const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.95,flatShading:true});U.patch(m);const q=new THREE.InstancedMesh(g,m,n),f=['#d8d8d4','#b8322a','#26282b'].map(x=>Wagenbau.linear(x));
  for(let i=0;i<n;i++){q.setMatrixAt(i,M.makeTranslation(D.reifen[2*i],0,-D.reifen[2*i+1]));q.setColorAt(i,f[Math.floor(i/8)%6===1?0:Math.floor(i/8)%6===4?1:2])}q.frustumCulled=false;S.add(q);
  // Lichttafeln: grün, bei Gelb gelb blinkend
  this.tafeln=new THREE.MeshBasicMaterial({color:0x1f8f48,side:THREE.DoubleSide});const pg=new THREE.PlaneGeometry(1.06,1.06);for(const [x,y,z,w] of D.posten){const t=new THREE.Mesh(pg,this.tafeln);t.position.set(x,z,-y);t.rotation.y=Math.PI-w*Math.PI/180;S.add(t)}
  const c=document.createElement('canvas');c.width=c.height=64;const G=c.getContext('2d'),v=G.createRadialGradient(32,32,0,32,32,32);v.addColorStop(0,'rgba(255,255,255,1)');v.addColorStop(.3,'rgba(255,255,255,.35)');v.addColorStop(1,'rgba(255,255,255,0)');G.fillStyle=v;G.fillRect(0,0,64,64);
  const b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.Float32BufferAttribute(D.blink.flatMap(([x,y,z])=>[x,z,-y]),3));this.blitz=new THREE.Points(b,new THREE.PointsMaterial({size:4.5,map:new THREE.CanvasTexture(c),color:0xffa01e,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));this.blitz.visible=false;this.blitz.frustumCulled=false;S.add(this.blitz);
  if(wagen){const [x,y,z,w]=wagen,a=Wagenbau.nascar({nr:'1',farben:['#b8322a','#f2f2ee','#1f3550']});if(a.innen)a.innen.visible=false;a.position.set(x,z,-y);a.rotation.order='YXZ';a.rotation.y=w*Math.PI/180;a.rotation.x=-.16;S.add(a)}}
 lauf(dt,ren){this.t+=dt;const G=ren&&ren.gelb,an=this.t%.8<.45;this.tafeln.color.setHex(G?(an?0xffc81e:0x5a430a):0x1f8f48);this.blitz.visible=!!(G&&this.t%.6<.3)}
}
