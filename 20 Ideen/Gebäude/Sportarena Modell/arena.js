// Ansicht der Sportarena: Sitze, Publikum, LED-Flächen, Spielbetrieb. Das Bauwerk selbst kommt aus arena.py.
// Speicher: Alle LED-Flächen rechnet die Grafikkarte; es gibt nur vier kleine Bilder und ein Livebild (zusammen unter 15 MB).
const $=i=>document.getElementById(i),V=(x,y,z)=>new THREE.Vector3(x,y,z),lin=h=>new THREE.Color(h).convertSRGBToLinear();
const ruhig=matchMedia('(prefers-reduced-motion:reduce)').matches;
const ART={
 Handball:{f:['#ff7a1a','#ffd23c'],g:['#0c3f9e','#0a7aa8'],heim:'#ff7a1a',gast:'#1f6fe0',ansage:'HANDBALL',tor:'TOR!',stand:[21,19]},
 Eishockey:{f:['#19b8ff','#dff6ff'],g:['#1274d8','#3fb4ee'],heim:'#0f5fd6',gast:'#d61f2c',ansage:'EISHOCKEY',tor:'TOR!',stand:[2,1]},
 Fussball:{f:['#28d764','#e6ff3a'],g:['#0b7a3a','#0f9a52'],heim:'#18a84a',gast:'#f0f0f0',ansage:'KLEINFELDFUSSBALL',tor:'TOR!',stand:[3,3]},
 Konzert:{f:['#ff2e93','#6a35ff'],ansage:'HEUTE LIVE'}};
// Platzhalter für die Tafeln am Videowürfel: Nummer und Name, zuerst das Tor; dazu Tore und Zahlen zum Spielstand oben
const KADER={
 Handball:[[[1,'LORENZ'],[4,'ADEYEMI'],[7,'BRANDT'],[9,'KOWALSKI'],[13,'YILMAZ'],[18,'PETERSEN'],[22,'HOFER']],[[16,'NOWAK'],[3,'SEIDEL'],[8,'DIALLO'],[11,'MARTENS'],[14,'RUSSO'],[20,'EBERT'],[25,'HOANG']]],
 Eishockey:[[[30,'VIRTANEN'],[5,'KRÜGER'],[10,'SVOBODA'],[17,'OKAFOR'],[21,'WINTER'],[44,'LINDNER'],[71,'BAUMANN']],[[35,'GRAF'],[6,'NOVOTNY'],[12,'HARTWIG'],[19,'TREMBLAY'],[28,'DEMIR'],[55,'FALK'],[88,'JENSEN']]],
 Fussball:[[[1,'BECKER'],[2,'MENSAH'],[6,'ARSLAN'],[8,'VOGT'],[10,'SANTOS'],[11,'KRAUSE'],[17,'NGUYEN']],[[12,'REUTER'],[4,'PAVLIĆ'],[5,'SCHOLZ'],[7,'HADDAD'],[9,'WERNER'],[14,'TRAORÉ'],[19,'BRUNS']]]};
const TORE={Handball:[[0,3,5,6,4,2,1],[0,2,4,5,3,4,1]],Eishockey:[[0,0,1,1,0,0,0],[0,0,0,1,0,0,0]],Fussball:[[0,0,1,0,2,0,0],[0,1,0,0,2,0,0]]},HALT={Handball:[11,9],Eishockey:[19,24],Fussball:[5,6]};
let tore=null,halt=null,schuetze=null;
// je Mannschaft fünf Zeilen; Tore, Schüsse, Quote und Paraden laufen mit dem Spiel mit
function werte(m){const g=1-m,s=stand[m]+halt[g];return{
 Handball:()=>[['WÜRFE',s+4],['QUOTE',Math.round(stand[m]/(s+4)*100)+' %'],['PARADEN',halt[m]],['7-METER',['3/4','2/2'][m]],['STRAFEN',['2','3'][m]]],
 Eishockey:()=>[['SCHÜSSE',s],['PARADEN',halt[m]],['BULLYS',['54 %','46 %'][m]],['ÜBERZAHL',['1/3','0/2'][m]],['STRAFMIN.',['4','6'][m]]],
 Fussball:()=>[['SCHÜSSE',s],['PARADEN',halt[m]],['BESITZ',['52 %','48 %'][m]],['ECKEN',['4','3'][m]],['FOULS',['5','6'][m]]]}[art]()}
let art='Handball',zeit='Abend',fenster='Spiel live',volk=true,dachAb=false,schnitt=false,innen=false,torT=-9,stand=[21,19];
const STEHT=()=>art==='Handball'||art==='Eishockey';   // Stehplätze nur bei diesen beiden
const uni={t:{value:0},a:{value:new THREE.Color()},b:{value:new THREE.Color()},tor:{value:0},art:{value:0},ball:{value:new THREE.Vector2()},live:{value:null},tag:{value:0}};
const setz=(c,h)=>c.set(h);   // LED-Farben bleiben Bildschirmwerte

// ------------------------------------------------ LED-Flächen
const VS='attribute float s;varying vec2 u;varying float vs;varying vec3 w;\n#include <clipping_planes_pars_vertex>\nvoid main(){u=uv;vs=s;w=position;vec4 mvPosition=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mvPosition;\n#include <clipping_planes_vertex>\n}';
const FK='uniform float t,tor,tag;uniform int art;uniform vec3 a,b;varying vec2 u;varying float vs;varying vec3 w;\n#include <clipping_planes_pars_fragment>\nfloat hash(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}\n';
function led(code,extra={},opt={}){return new THREE.ShaderMaterial(Object.assign({uniforms:Object.assign({},uni,extra),vertexShader:VS,fragmentShader:FK+(opt.kopf||'')+'void main(){\n#include <clipping_planes_fragment>\n'+code+'}',clipping:true,side:opt.side??THREE.DoubleSide,transparent:!!opt.durch,depthWrite:!opt.durch,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2},opt.durch==='plus'?{blending:THREE.AdditiveBlending}:opt.durch==='glas'?{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor}:{}))}
// Streifen aus Punktpaaren: unten, oben, u-Wert, s-Wert
function netz(paare,mat,zu){const p=[],q=[],s=[],d=[];for(const [a,b,u,k] of paare){p.push(...a,...b);q.push(u,0,u,1);s.push(k||0,k||0)}
 for(let i=0;i+3<paare.length*2;i+=2)if(paare[i/2][3]===paare[i/2+1][3])d.push(i,i+2,i+3,i,i+3,i+1);
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(q,2));g.setAttribute('s',new THREE.Float32BufferAttribute(s,1));g.setIndex(d);const m=new THREE.Mesh(g,mat);m.frustumCulled=false;return m}
function bild(b,h){const c=document.createElement('canvas');c.width=b;c.height=h;const t=new THREE.CanvasTexture(c);t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;return{c,x:c.getContext('2d'),t,b,h}}
const SCHRIFT='"Barlow",system-ui,sans-serif';
function schreib(x,s,px,py,g,f,al='center',max){x.font=`700 ${g}px ${SCHRIFT}`;x.textAlign=al;x.textBaseline='middle';x.fillStyle=f;max?x.fillText(s,px,py,max):x.fillText(s,px,py)}

function ebene(b,t,y){const g=new THREE.PlaneGeometry(b,t);g.rotateX(-Math.PI/2);g.translate(0,y,0);g.setAttribute('s',new THREE.Float32BufferAttribute([0,0,0,0],1));return g}

class Arena{
 constructor(S,gltf,F,R){Object.assign(this,{S,F,R});this.gruppen={};this.mat={};const fest={};
  gltf.traverse(o=>{if(!o.isMesh)return;const n=o.material.name;if(!fest[n]){const m=o.material,d=m.transparent;fest[n]=new THREE.MeshPhongMaterial({color:m.color,transparent:d,opacity:m.opacity,depthWrite:!d,side:THREE.DoubleSide,flatShading:true,shininess:n.startsWith('schwarz')||n.startsWith('glas')?60:8,specular:n.startsWith('schwarz')||n.startsWith('glas')?0x334455:0x111111})}o.material=fest[n]});
  this.mat=fest;
  // GLTFLoader wandelt Sonderzeichen in Knotennamen um, deshalb über die Reihenfolge der Meshes gehen
  for(const o of [...gltf.children]){const g=(o.userData.name||o.name).split('|')[0];(this.gruppen[g]=this.gruppen[g]||new THREE.Group()).add(o)}
  for(const g in this.gruppen)S.add(this.gruppen[g]);
  this.flaechen();this.leute();this.spielBauen()}

 // ---------------------------------------------- alle leuchtenden Flächen
 flaechen(){const F=this.F,S=this.S,L=this.L=new THREE.Group();S.add(L);
  // Bänder an den Balustraden und Lichtlinie am Dach
  this.bBand=bild(2048,40);this.bBand.t.wrapS=THREE.RepeatWrapping;
  const mb=led('if(w.y<1.6&&((w.z<-16.&&abs(abs(w.x)-tun.x)<tun.y)||(w.x>31.&&abs(w.z)<3.)))discard;vec4 c=texture2D(tx,vec2(u.x-t*.02,u.y));vec3 q=mix(a*.22,c.rgb,c.a);q=mix(q,mix(a,b,step(.5,fract(u.x*6.-t*2.))),tor);q*=.93+.07*step(.12,fract(u.x*160.));gl_FragColor=vec4(q,1.);',{tx:{value:this.bBand.t},tun:{value:new THREE.Vector2((F.tunnel[0]+F.tunnel[1])/2,(F.tunnel[1]-F.tunnel[0])/2)}},{kopf:'uniform sampler2D tx;uniform vec2 tun;'});
  const rund=(p,y0,y1,teil)=>{let l=0;const o=[];for(let i=0;i<=p.length;i++){const q=p[i%p.length],r=p[(i+p.length-1)%p.length];if(i)l+=Math.hypot(q[0]-r[0],q[1]-r[1]);o.push([[q[0],y0,q[1]],[q[0],y1,q[1]],l])}const n=Math.max(1,Math.round(l/teil));for(const e of o)e[2]=-e[2]/l*n;return o};
  F.baender.forEach(b=>L.add(netz(rund(b.p,b.y,b.y+F.led,46),mb)));
  // LED-Banden je Sportart: sechs Anzeigen, die alle sieben Sekunden weiterrücken; während des Spiels stehen sie still
  this.bBande=bild(2048,72);this.bBande.t.wrapS=THREE.RepeatWrapping;this.banden={};
  const bm=led('float k=t/7.;vec2 q2=vec2(u.x+(floor(k)+smoothstep(.93,1.,fract(k)))/6.,u.y);vec3 c=texture2D(tx,q2).rgb;c=mix(c,mix(a,b,step(.5,fract(u.x*12.-t*2.)))*(1.-c.r)+c.r,tor);gl_FragColor=vec4(c,1.);',{tx:{value:this.bBande.t}},{kopf:'uniform sampler2D tx;'});
  for(const n in F.banden){const {y0,y1,linien}=F.banden[n],y=F.bodenHoehe,g=this.banden[n]=new THREE.Group(),per=(y1-y0)*2048/72;let l0=0;L.add(g);
   for(const p of linien){let l=0;const zu=p.length>2,o=p.map((q,i)=>{if(i)l+=Math.hypot(q[0]-p[i-1][0],q[1]-p[i-1][1]);return[[q[0],y+y0,q[1]],[q[0],y+y1,q[1]],l]}),n2=zu?Math.round(l/per)/l:1/per;for(const e of o)e[2]=e[2]*n2+l0;l0+=zu?0:Math.ceil(l/per*6)/6;g.add(netz(o,bm))}}
  // Ballfangnetz: Maschen von 12 cm, aus der Ferne nur noch ein leichter Schleier
  const fn=led('vec2 p=vec2(w.x+w.z,w.y)/.12,d=fwidth(p),m=abs(fract(p)-.5),f=smoothstep(.5-.03-d,vec2(.5-.03)+d*.2,m);float nah=max(f.x,f.y),fern=clamp(max(d.x,d.y)*1.6-.2,0.,1.);float q=mix(nah*.55,.075,fern);gl_FragColor=vec4(vec3(.82,.86,.88)*q,q);',{},{durch:'glas'});fn.extensions={derivatives:true};
  this.gruppen.Fussball.children.forEach(o=>{if(o.material.name==='fangnetz'||o.material===this.mat.fangnetz){o.material=fn;o.renderOrder=6}});
  this.dachlinie=netz(rund(F.dachlinie.p,F.dachlinie.y,F.dachlinie.y+.35,60),led('float q=.55+.45*sin(u.x*12.566-t*1.4);gl_FragColor=vec4(mix(a,b,q)*(1.1-.5*tag),1.);'));L.add(this.dachlinie);
  // Streben der Glasfront: LED-Streifen, dahinter ein weicher Schein
  const st=[],sch=[];F.streben.forEach((p,k)=>{let l=0;p.forEach((q,i)=>{if(i)l+=Math.hypot(q[0]-p[i-1][0],q[1]-p[i-1][1]);const y=(q[1]-F.strasse)/(F.front[3]-F.strasse);st.push([[q[0]-.13,q[1],q[2]],[q[0]+.13,q[1],q[2]],y,k+1]);sch.push([[q[0]-1.1,q[1],q[2]-.04],[q[0]+1.1,q[1],q[2]-.04],y,k+1])})});
  const welle='float m=abs(vs-20.5);float q=.5+.5*sin(u.x*5.-t*2.2+m*.55);vec3 c=mix(a,b,q);c=mix(c,mix(b,vec3(1.),step(.5,fract(t*3.+vs*.5))),tor);';
  L.add(this.streben=netz(st,led(welle+'gl_FragColor=vec4(c*1.15+.08,1.);')));
  L.add(this.schein=netz(sch,led(welle+'float g=1.-abs(u.y-.5)*2.;gl_FragColor=vec4(c*g*g*.42*(1.-.8*tag),1.);',{},{durch:'plus',side:THREE.FrontSide})));
  // Fenster zur Straße: LEDs in den Scheiben, von innen fast unsichtbar
  this.bFront=bild(1536,230);const X=F.front[0],fp=[];for(let i=0;i<=60;i++){const x=-X+2*X*i/60,z=F.front[1]+F.front[2]*(1-(x/X)**2)+.05;fp.push([[x,F.medien,z],[x,F.front[3],z],i/60])}
  this.mFront=led('vec2 n=vec2(900.,135.),p=(floor(u*n)+.5)/n;vec4 c=texture2D(tx,p);vec2 lv=vec2((p.x-.275)/.45,.5+(p.y-.5)*.62);vec3 q=vec3(0.);if(prog==0){q=c.rgb*c.a;if(lv.x>0.&&lv.x<1.){vec3 v=texture2D(live,lv).rgb;q=mix(pow(v,vec3(.85))*1.15,c.rgb,c.a);}}else if(prog==1)q=mix(vec3(0.),c.rgb,c.a);else if(prog==2){float w1=sin(p.x*22.+t*.9+sin(p.y*5.+t))*.5+.5,w2=sin(p.x*9.-t*.6+p.y*4.)*.5+.5;q=mix(a,b,w1)*(.15+.95*pow(w2,2.));}if(prog<3)q=mix(q,mix(a,b,step(.5,fract(p.x*8.-t*1.5)))*(1.-c.a)+c.rgb*c.a,tor*(prog==0?.0:.6));vec2 d=fract(u*n)-.5;float fern=clamp(length(fwidth(u*n))*1.2,0.,1.);float pt=mix(smoothstep(.5,.28,length(d))*1.6,1.,fern);if(prog==3)discard;if(!gl_FrontFacing){gl_FragColor=vec4(q*.05,.02);return;}float h=max(q.r,max(q.g,q.b));gl_FragColor=vec4(q*pt,mix(.35,.9,tag)*h*pt+.08);',
   {tx:{value:this.bFront.t},prog:{value:0}},{kopf:'uniform sampler2D tx,live;uniform int prog;',durch:'glas'});this.mFront.extensions={derivatives:true};
  L.add(this.front=netz(fp,this.mFront));this.front.renderOrder=5;
  // Lichtträger unter den Kissenrändern: LED-Leisten, Lichtschein und angestrahlte Kissen, alles nur von unten zu sehen
  const lt=(b,y)=>{const o=[];F.traeger.forEach(([x0,z0,x1,z1],k)=>{const q=z0===z1,dx=q?0:b/2,dz=q?b/2:0,l=Math.hypot(x1-x0,z1-z0);for(const [x,z,u] of [[x0,z0,0],[x1,z1,l]])o.push([[x-dx,y,z-dz],[x+dx,y,z+dz],u,k+1])});return o},
   farbe='float mitte=smoothstep(22.,15.,abs(w.z))*smoothstep(36.,28.,abs(w.x));vec2 k=floor((w.xz+1.)/2.);float karo=mod(k.x+k.y,2.);vec3 c;if(art==3)c=mix(a,b,sin(k.x*.32+t*1.6)*cos(k.y*.4-t*1.1)*.5+.5)*(.2+1.1*smoothstep(.1,.9,sin(length(k)*.6-t*3.)));else c=mix(mix(a,b,karo*.6),vec3(1.,.99,.96),mitte*(.6+.4*karo));c=mix(c,mix(a,vec3(1.),step(.5,fract(length(k)*.12-t*2.))),tor);';
  this.decke=new THREE.Group();L.add(this.decke);
  this.decke.add(netz(lt(.34,F.decke-.13),led('if(cameraPosition.y>w.y)discard;'+farbe+'float q=fract((u.x)/2.);gl_FragColor=vec4(c*(.75+.5*karo)*step(.06,q),1.);')));
  this.decke.add(netz(lt(3.4,F.decke-.16),led('if(cameraPosition.y>w.y)discard;'+farbe+'float g=1.-abs(u.y-.5)*2.;gl_FragColor=vec4(c*g*g*.34*(1.-.6*tag),1.);',{},{durch:'plus'})));
  const ki=this.gruppen.Dach.children.find(o=>o.name.includes('Folienkissen')).geometry,kg0=new THREE.BufferGeometry();kg0.setAttribute('position',ki.attributes.position);kg0.setIndex(ki.index);
  const kiss=new THREE.Mesh(kg0,led('if(cameraPosition.y>w.y-1.)discard;vec2 k=floor(w.xz/8.),f=abs(fract(w.xz/8.)-.5)*2.;float karo=mod(k.x+k.y,2.),r=max(f.x,f.y);vec3 c;if(art==3){float q=sin(k.x*.9+t*1.6)*cos(k.y*1.1-t*1.1);c=mix(a,b,q*.5+.5)*(.35+.9*smoothstep(.0,.9,sin(length(k)*1.4-t*3.)));}else c=mix(a,b,karo*.7)*(.55+.35*sin(k.x*.8+k.y*.6-t*.6));c=mix(c,mix(a,vec3(1.),step(.5,fract(length(k)*.3-t*2.))),tor);float i=(.10+.55*r*r*r)*(.55+.45*karo)*(1.-.75*tag);gl_FragColor=vec4(c*i,i*.25);',{},{durch:'glas'}));kiss.renderOrder=4;this.decke.add(kiss);
  // Schilder der Buden, Fanshops und Türen
  this.bSchild=bild(1024,1536);const sp=[],su=[],si=[];F.schilder.forEach(([x0,z0,x1,z1,y0,y1,n],i)=>{const u=(n%2)/2,v=1-Math.floor(n/2)/24;sp.push(x0,y0,z0,x1,y0,z1,x1,y1,z1,x0,y1,z0);su.push(u,v-1/24,u+.5,v-1/24,u+.5,v,u,v);si.push(i*4,i*4+1,i*4+2,i*4,i*4+2,i*4+3)});
  const sg0=new THREE.BufferGeometry();sg0.setAttribute('position',new THREE.Float32BufferAttribute(sp,3));sg0.setAttribute('uv',new THREE.Float32BufferAttribute(su,2));sg0.setIndex(si);this.bSchild.t.generateMipmaps=true;this.bSchild.t.minFilter=THREE.LinearMipmapLinearFilter;L.add(this.schilder=new THREE.Mesh(sg0,led('gl_FragColor=texture2D(tx,u);',{tx:{value:this.bSchild.t}},{kopf:'uniform sampler2D tx;'})));this.schildBild();
  // LED-Boden je Sportart: Linien als Bild, Grund gerechnet, Lichtspur am Ball
  const [el,eb,er]=F.eis,h=el/2,b=eb/2,form=y=>{const sh=new THREE.Shape();sh.moveTo(-h+er,-b);sh.lineTo(h-er,-b);sh.absarc(h-er,-b+er,er,-Math.PI/2,0);sh.lineTo(h,b-er);sh.absarc(h-er,b-er,er,0,Math.PI/2);sh.lineTo(-h+er,b);sh.absarc(-h+er,b-er,er,Math.PI/2,Math.PI);sh.lineTo(-h,-b+er);sh.absarc(-h+er,-b+er,er,Math.PI,Math.PI*1.5);
   const g=new THREE.ShapeGeometry(sh,12),uv=g.attributes.uv,ps=g.attributes.position;for(let i=0;i<uv.count;i++)uv.setXY(i,ps.getX(i)/el+.5,ps.getY(i)/eb+.5);g.rotateX(-Math.PI/2);g.translate(0,y,0);return g};
  this.boden={};for(const n of ['Handball','Fussball','Eishockey']){const q=this.linien(n,el,eb),eis=n==='Eishockey';
   const grund='vec2 p=w.xz;float d=length(p-ball);vec3 c=mix(g1,g2,.5+.5*sin(p.x*.25+sin(p.y*.3+t*.3)*2.-t*.4));',ende='c=mix(c,mix(a,b,step(.5,fract(length(p)*.22-t*2.2)))*.9,tor);vec4 l=texture2D(tx,u);';
   // Eis: 4 cm klares Eis über dem laufenden LED-Bild, hell genug für den Puck, mit Kufenspuren und Spiegelung
   const code=eis?grund+'float zone=smoothstep(7.3,7.7,abs(p.x));c=mix(c,p.x<0.?g1:vec3(.75,.12,.18),zone*.55);c+=vec3(.0,.55,.9)*smoothstep(.22,.0,abs(d-mod(t*6.,30.)*.2-.6))*exp(-d*.5);'+ende+'c=mix(c,l.rgb,l.a);vec3 blick=normalize(cameraPosition-w);float spur=hash(floor(vec2(p.x*3.+p.y*9.,p.y*2.-p.x*1.3)));c=mix(vec3(.84,.92,.97),c,max(.46,max(l.a*.88,tor*.7)))+(spur-.5)*.025;c=mix(c,vec3(.93,.97,1.),pow(1.-abs(blick.y),4.)*.55);gl_FragColor=vec4(c,1.);'
    :grund+'c+=a*.9*exp(-d*d*.22);c+=b*.35*smoothstep(.25,.0,abs(d-mod(t*7.,40.)*.25-1.))*exp(-d*.35);vec2 j=abs(fract(p/vec2(2.,1.5)+.5)-.5)*vec2(2.,1.5);c*=1.-.35*step(min(j.x,j.y),.012);'+ende+'c=mix(c,l.rgb,l.a);gl_FragColor=vec4(c,1.);';
   const e=new THREE.Mesh(form(F.bodenHoehe+(eis?F.eisDicke:0)),led(code,{tx:{value:q.t},g1:{value:new THREE.Color(ART[n].g[0])},g2:{value:new THREE.Color(ART[n].g[1])}},{kopf:'uniform sampler2D tx;uniform vec2 ball;uniform vec3 g1,g2;'}));this.boden[n]=e;L.add(e)}
  // Videowürfel: zwei lange, zwei kurze Seiten
  // Runder Videowürfel: ein Schirm rundum mit vier Hauptbildern, Tafeln für Heim und Gast dazwischen und dem Spielstand unten
  const [wd,wh,wy]=F.wuerfel,[rd,rh,ry]=F.ring,[ro,ru,yu,ub]=F.unten;this.bLang=bild(2048,612);this.bRing=bild(2048,156);this.bName=bild(1024,146);this.wuerfel=new THREE.Group();this.ring=new THREE.Group();L.add(this.wuerfel,this.ring);
  const rolle=(r,y0,y1,n,mat,zu)=>{const o=[];for(let i=0;i<=96;i++){const f=i/96*2*Math.PI,x=Math.sin(f)*r,z=Math.cos(f)*r;o.push([[x,y0,z],[x,y1,z],i/96*n+.5])}zu.add(netz(o,mat))};
  for(const B of [this.bLang,this.bRing,this.bName])B.t.wrapS=THREE.RepeatWrapping;
  rolle(wd/2,wy,wy+wh,4,led('vec4 c=texture2D(tx,vec2(u.x*.5,u.y));vec2 p=vec2((fract(u.x)-.15)/.70,(u.y-.22)/.78);vec3 v=texture2D(live,vec2(.5+(p.x-.5)*.846,p.y)).rgb;vec3 q=mix(v*1.1,c.rgb,c.a);q=mix(q,mix(a,b,step(.5,fract((u.x+u.y*.6)*4.-t*1.5)))*(1.-c.a)+c.rgb*c.a,tor);gl_FragColor=vec4(q,1.);',{tx:{value:this.bLang.t}},{kopf:'uniform sampler2D tx,live;'}),this.wuerfel);
  rolle(4.5,wy+wh+.1,wy+wh+1.1,2,led('gl_FragColor=texture2D(tx,u);',{tx:{value:this.bName.t}},{kopf:'uniform sampler2D tx;'}),this.wuerfel);
  rolle(rd/2,ry,ry+rh,2,led('vec4 c=texture2D(tx,u);vec3 q=mix(mix(a*.25,b*.35,.5+.5*sin(u.x*20.+u.y*2.-t)),c.rgb,c.a);q=mix(q,mix(a,b,step(.5,fract(u.x*8.+u.y*.5-t*1.5)))*(1.-c.a)+c.rgb*c.a,tor);gl_FragColor=vec4(q,1.);',{tx:{value:this.bRing.t}},{kopf:'uniform sampler2D tx;'}),this.ring);
  // kleine Schirme an der Unterseite, für alle, die nah am Feld sitzen
  const um=led('vec3 q=texture2D(live,vec2(u.x,.5+(u.y-.5)*.84)).rgb*1.1;q=mix(q,mix(a,b,step(.5,fract((u.x+u.y)*3.-t*1.5))),tor);gl_FragColor=vec4(q,1.);',{},{kopf:'uniform sampler2D live;'});
  for(const [c,d] of [[0,1],[1,0],[0,-1],[-1,0]]){const e=(r,q,y)=>[c*r+d*q,y,d*r-c*q];this.wuerfel.add(netz([[e(ru,-ub/2,yu),e(ro,-ub/2,wy),0],[e(ru,ub/2,yu),e(ro,ub/2,wy),1]],um))}
  {const {x,b,h,t}=this.bName;x.fillStyle='#07090d';x.fillRect(0,0,b,h);for(const i of [0,1,2])schreib(x,'ARENA',i*b/2,h/2+5,104,'#fff');t.needsUpdate=true}
  this.wuerfel.add(this.gruppen['Würfel']);this.ring.add(this.gruppen.Ring);
  // Konzert: LED-Wand, Bühnenboden, Lichtkegel
  const [x0,x1,bb,bh]=F.buehne;this.show=new THREE.Group();L.add(this.show);
  const wg=new THREE.PlaneGeometry(26,11.5);wg.setAttribute('s',new THREE.Float32BufferAttribute([0,0,0,0],1));wg.rotateY(Math.PI/2);wg.translate(x0-.1,bh+6.6,0);
  this.show.add(new THREE.Mesh(wg,led('vec2 p=(u-.5)*vec2(2.26,1.);float r=length(p),w2=atan(p.y,p.x);float s=.5+.5*sin(w2*8.+t*1.1+sin(r*9.-t*2.));vec3 c=mix(b*.25,a,s*smoothstep(.95,.1,r));c+=vec3(1.,.9,.95)*smoothstep(.05,.0,abs(r-fract(t*.45)*1.3))*.8;float bal=step(u.y,.05+.28*abs(sin(floor(u.x*48.)*1.7+t*4.)*sin(floor(u.x*48.)*.37-t*2.3)))*step(.18,fract(u.x*48.));c=mix(c,mix(b,vec3(1.),u.y*2.5),bal*.8);gl_FragColor=vec4(c,1.);')));
  const bg=ebene(x1-x0,bb,bh+.02);bg.translate((x0+x1)/2,0,0);this.show.add(new THREE.Mesh(bg,led('float q=sin(w.x*.8+t*2.)*sin(w.z*.6-t*1.4);vec3 c=mix(b*.16,a*.55,smoothstep(.2,.9,q));vec2 j=abs(fract(w.xz/vec2(2.,1.5))-.5);c*=1.-.5*step(.49,max(j.x,j.y));gl_FragColor=vec4(c,1.);')));
  this.kegel=[];const kg=new THREE.ConeGeometry(1.5,20,14,1,true);kg.translate(0,-10,0);kg.setAttribute('s',new THREE.Float32BufferAttribute(new Float32Array(kg.attributes.position.count),1));
  const km=[0,1].map(i=>led(`float f=pow(u.y,1.6);gl_FragColor=vec4(${i?'a':'b'}*f*.30,1.);`,{},{durch:'plus'}));
  for(let i=0;i<14;i++){const k=new THREE.Mesh(kg,km[i%2]);k.position.set(i<8?x0+7:x1+1,15.4,(i<8?(i-3.5)*3.2:(i-10.5)*4));this.show.add(k);this.kegel.push(k)}
  // Handylichter im Publikum
  const hp=[];const alle=this.sitze=F.sitze.map(b64);alle.forEach(q=>{for(let i=0;i<q.length;i+=4*13)if(q[i]/250>-14)hp.push(q[i]/250,q[i+1]/250+1.35,q[i+2]/250)});const hg=new THREE.BufferGeometry();hg.setAttribute('position',new THREE.Float32BufferAttribute(hp,3));this.show.add(this.handys=new THREE.Points(hg,new THREE.PointsMaterial({color:0xffffff,size:.16,transparent:true,opacity:.9,blending:THREE.AdditiveBlending,depthWrite:false})));
  this.rt=new THREE.WebGLRenderTarget(640,360);this.rt.texture.encoding=THREE.sRGBEncoding;uni.live.value=this.rt.texture;this.tv=new THREE.PerspectiveCamera(30,16/9,.5,200);this.tvz=V(0,1,0)}

 schildBild(){const {x,t}=this.bSchild,N=['BRATWURST','POMMES','BREZELN','GETRÄNKE','PIZZA','BURGER','KAFFEE','FALAFEL','FLAMMKUCHEN','POPCORN','CURRYWURST','SÜSSES','FANSHOP HANDBALL','FANSHOP EISHOCKEY','TOILETTEN'],U=['UMKLEIDE HEIM','UMKLEIDE GAST','ZUM SPIELFELD','SCHIEDSRICHTER','SANITÄTSRAUM','DOPINGKONTROLLE','KÜNSTLER','PRESSE','REGIE','LAGER BÜHNE','GÄSTE','VIP-EINGANG','RESTAURANT','RUHMESHALLE','TREPPENHAUS','AUFZUG','MEISTER','HEIMKURVE','VIP-LOUNGE'],V={33:'#a3281e',39:'#d61f2c',40:'#14110a',41:'#5a2414',42:'#14110a',43:'#0b7a3a',44:'#0b7a3a',45:'#0f5fd6',47:'#14110a'},W={40:'#e8c878',42:'#e8c878',47:'#e8c878'},K=['#a3281e','#b06a00','#6b4423','#0d5c8c','#8a2f14','#7a1f3d','#4a2f22','#3d6b2a','#8c4a12','#a81f5c','#93340f','#6a2f8a','#e0590a','#0f4fb8','#26323c'];
  for(let i=0;i<48;i++){const px=i%2*512,py=Math.floor(i/2)*64;x.fillStyle=K[i]||V[i]||(i>28?'#14202b':'#f4f1ea');x.fillRect(px,py,512,64);schreib(x,N[i]||U[i-29]||'BLOCK '+(i-14),px+256,py+35,46,W[i]||(i>14&&i<29?'#14202b':'#fff'),'center',480)}t.needsUpdate=true}

 // ---------------------------------------------- Spielfeldlinien
 linien(n,lx,lz){const px=n==='Eishockey'?20:20,B=bild(lx*px,lz*px),x=B.x;x.save();x.translate(B.b/2,B.h/2);x.scale(px,px);const li=(...p)=>{x.beginPath();p.forEach((q,i)=>i?x.lineTo(...q):x.moveTo(...q));x.stroke()},kr=(a,b,r,v=0,w=7)=>{x.beginPath();x.arc(a,b,r,v,w);x.stroke()},pt=(a,b,r)=>{x.beginPath();x.arc(a,b,r,0,7);x.fill()};
  if(n==='Eishockey'){
   for(const s of [-1,1]){x.strokeStyle='#cf1f2e';x.lineWidth=.08;li([s*26,-15],[s*26,15]);x.fillStyle='#8fc9ee';x.beginPath();x.arc(s*26,0,1.83,0,7);x.save();x.clip();x.fillRect(Math.min(s*26,s*24.1),-1.83,1.9,3.66);x.restore();x.strokeStyle='#cf1f2e';x.beginPath();x.arc(s*26,0,1.83,s>0?Math.PI/2:-Math.PI/2,s>0?Math.PI*1.5:Math.PI/2);x.stroke();
    x.strokeStyle='#1c57b8';x.lineWidth=.3;li([s*7.5,-15],[s*7.5,15]);x.strokeStyle='#cf1f2e';x.fillStyle='#cf1f2e';x.lineWidth=.08;for(const t of [-7,7]){kr(s*20,t,4.5);pt(s*20,t,.3);pt(s*6,t,.3)}}
   x.strokeStyle='#cf1f2e';x.lineWidth=.3;li([0,-15],[0,15]);x.strokeStyle='#1c57b8';x.lineWidth=.08;kr(0,0,4.5);x.fillStyle='#1c57b8';pt(0,0,.25);x.save();x.globalAlpha=.16;x.scale(1/px,1/px);for(const s of [-1,1])schreib(x,'ARENA',s*13.7*px,0,4.2*px,'#0f5fd6');x.restore()}
  else{x.strokeStyle='#fff';x.fillStyle='#fff';x.lineWidth=.09;const [a,b]=n==='Handball'?[20,10]:[23,14];x.strokeRect(-a,-b,2*a,2*b);li([0,-b],[0,b]);
   if(n==='Handball'){kr(0,0,2);for(const s of [-1,1]){const w=r=>{x.beginPath();x.arc(s*20,-1.5,r,s>0?Math.PI:0,s>0?Math.PI*1.5:-Math.PI/2,s<0);x.moveTo(s*(20-r),-1.5);x.lineTo(s*(20-r),1.5);x.arc(s*20,1.5,r,s>0?Math.PI:0,Math.PI/2,s>0);};
      x.save();x.beginPath();x.rect(-20,-10,40,20);x.clip();x.fillStyle='rgba(255,122,26,.8)';x.beginPath();x.moveTo(s*20,-7.5);x.arc(s*20,-1.5,6,-Math.PI/2,s>0?Math.PI:0,s>0);x.lineTo(s*14,1.5);x.arc(s*20,1.5,6,s>0?Math.PI:0,Math.PI/2,s>0);x.fill();w(6);x.stroke();x.setLineDash([.3,.3]);w(9);x.stroke();x.setLineDash([]);x.restore();li([s*13,-.5],[s*13,.5]);li([s*16,-.08],[s*16,.08]);li([s*4.5,-9.85],[s*4.5,-10.15])}}
   else{kr(0,0,3);for(const s of [-1,1]){x.strokeRect(Math.min(s*23,s*16),-7,7,14);x.fillStyle='#fff';pt(s*16,0,.12)}}}
  x.restore();return B}

 // ---------------------------------------------- Sitze und Menschen
 leute(){const F=this.F,S=this.S,M=new THREE.Matrix4(),bau=(k,c)=>{const p=[],n=[];for(const [a,b,c2,d] of k){const u=V(...b).sub(V(...a)),v=V(...d).sub(V(...a)),q=u.cross(v).normalize();for(const e of [a,b,c2,a,c2,d]){p.push(...e);n.push(q.x,q.y,q.z)}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));if(c)g.setAttribute('color',new THREE.Float32BufferAttribute(c(p),3));return g};
  const kiste=(b0,t0,b1,t1,y0,y1,z0,z1=z0)=>{const e=(b,t,y,z)=>[[-b,y,z-t],[b,y,z-t],[b,y,z+t],[-b,y,z+t]],u=e(b0,t0,y0,z0),o=e(b1,t1,y1,z1);return[[u[3],u[2],o[2],o[3]],[u[1],u[0],o[0],o[1]],[u[0],u[3],o[3],o[0]],[u[2],u[1],o[1],o[2]],[o[3],o[2],o[1],o[0]]]};
  // Farbe je Ecke: Haut für den Kopf, Hose dunkel, Rumpf nimmt die Farbe der Person
  const farb=(ab,ho)=>p=>{const c=[];for(let i=0;i<p.length;i+=18){const y=Math.max(p[i+1],p[i+7],p[i+13]),yy=Math.min(p[i+1],p[i+7],p[i+13]),q=yy>=ab-.001?[1.5,1.1,.85]:y<=ho+.001?[.3,.3,.36]:[1,1,1];for(let k=0;k<6;k++)c.push(...q)}return c};
  this.gSitzer=bau([...kiste(.2,.13,.23,.12,.44,1.0,-.12),...kiste(.17,.06,.17,.06,.05,.44,.34),...kiste(.18,.24,.18,.24,.42,.56,.14),...kiste(.09,.1,.08,.09,1.03,1.28,-.08)],farb(1.03,.44));
  this.gSteher=bau([...kiste(.13,.09,.17,.11,0,.85,0),...kiste(.18,.11,.24,.12,.85,1.48,0),...kiste(.09,.1,.08,.09,1.52,1.78,0)],farb(1.52,.85));
  const spiel=[...kiste(.07,.08,.09,.1,0,.8,.12,0).map(q=>q.map(e=>[e[0]-.11,e[1],e[2]])),...kiste(.07,.08,.09,.1,0,.8,-.14,0).map(q=>q.map(e=>[e[0]+.11,e[1],e[2]])),...kiste(.19,.12,.27,.14,.8,1.5,0,.06),...kiste(.05,.05,.06,.06,1.0,1.45,.3,.08).map(q=>q.map(e=>[e[0]-.3,e[1],e[2]])),...kiste(.05,.05,.06,.06,1.0,1.45,.3,.08).map(q=>q.map(e=>[e[0]+.3,e[1],e[2]])),...kiste(.1,.11,.09,.1,1.56,1.84,.08)];
  this.gSpieler=bau(spiel,farb(1.56,.8));this.gEis=bau([...spiel,...kiste(.03,.02,.03,.02,.05,1.05,.95,.3).map(q=>q.map(e=>[e[0]+.25,e[1],e[2]])),...kiste(.03,.16,.03,.16,.02,.1,1.05).map(q=>q.map(e=>[e[0]+.25,e[1],e[2]]))],farb(1.56,0));
  const sg=bau([[[-.22,.43,-.18],[-.22,.43,.24],[.22,.43,.24],[.22,.43,-.18]],[[-.22,.4,-.2],[.22,.4,-.2],[.22,.86,-.28],[-.22,.86,-.28]]]);
  const phong=o=>new THREE.MeshPhongMaterial(Object.assign({shininess:5,specular:0x111111},o));
  this.mSitz=phong({color:lin('#174a5a'),side:THREE.DoubleSide});this.mMensch=phong({vertexColors:true,emissive:0x000000});
  const lies=(q,i)=>{M.makeRotationY(q[i+3]/1000);M.setPosition(q[i]/250,q[i+1]/250,q[i+2]/250);return M};this.lies=lies;
  const sm=(q,n)=>{const m=new THREE.InstancedMesh(sg,this.mSitz,n);let k=0;for(const l of q)for(let i=0;i<l.length;i+=4)m.setMatrixAt(k++,lies(l,i));m.frustumCulled=false;return m},zahl=q=>q.reduce((a,l)=>a+l.length/4,0);
  this.tele=b64(F.tele);this.rolli=b64(F.rolli);this.steh=b64(F.steh);this.menschen=b64(F.menschen);
  this.kurve=F.kurve.map(b64);this.steher2=F.steher.map(b64);this.presse=b64(F.presse);S.add(this.stuehle=sm([...this.sitze,this.presse],zahl([...this.sitze,this.presse])));S.add(this.kurvenStuehle=sm(this.kurve,zahl(this.kurve)));S.add(this.teleStuehle=sm([this.tele],zahl([this.tele])));
  const im=(g,n)=>{const m=new THREE.InstancedMesh(g,this.mMensch,n);m.frustumCulled=false;m.setColorAt(0,new THREE.Color());S.add(m);return m};
  this.sitzer=im(this.gSitzer,zahl(this.sitze)+zahl([this.tele,this.rolli,this.presse,...this.kurve]));this.bank=im(this.gSitzer,40);this.bankSteher=im(this.gSteher,12);this.steher=im(this.gSteher,zahl([this.steh,this.menschen,...this.steher2]))}
 // Publikum je Belegung setzen; feste Reihenfolge der Zufallszahlen, damit es beim Umschalten nicht flackert
 fuellen(){let s=7;const z=()=>(s=(s*16807)%2147483647)/2147483647,K=['#2b3442','#6d7480','#8a2f2f','#d8d2c4','#31543f','#3e5f8a','#17181c','#a78a5a','#5a4668'].map(lin),A=ART[art],T=A.heim?[lin(A.heim),lin(A.heim),lin(A.gast)]:null,x1=this.F.buehne[1]-1,c=new THREE.Color();
  const wahl=()=>{const w=z();return c.copy(T&&w<.42?T[Math.floor(z()*3)]:K[Math.floor(z()*K.length)]).multiplyScalar(.7+z()*.6)};
  let n=0;const m=this.sitzer,setze=(q,dicht)=>{for(let i=0;i<q.length;i+=4){const w=z();if(FREI.some(p=>Math.hypot(p[0]-q[i]/250,p[2]-q[i+2]/250)<.8&&Math.abs(p[1]-q[i+1]/250)<2.2))continue;if(art==='Konzert'&&q[i]/250<x1)continue;if(w>dicht)continue;m.setMatrixAt(n,this.lies(q,i));m.setColorAt(n++,wahl())}};
  if(volk){this.sitze.forEach(q=>setze(q,.94));setze(this.rolli,.9);if(A.heim&&art!=='Konzert')setze(this.presse,.85);if(!STEHT())this.kurve.forEach(q=>setze(q,.94));if(art==='Handball')setze(this.tele,.95)}m.count=n;m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true;
  n=0;const e=this.steher;for(const q of volk?art==='Konzert'?[this.menschen,this.steh]:[this.menschen]:[])for(let i=0;i<q.length;i+=4){if(FREI.some(p=>Math.hypot(p[0]-q[i]/250,p[2]-q[i+2]/250)<2.2&&Math.abs(p[1]-q[i+1]/250)<2.5))continue;e.setMatrixAt(n,this.lies(q,i));e.setColorAt(n++,wahl())}if(volk&&STEHT())this.steher2.forEach((q,g)=>{const f=lin(g?A.gast:A.heim),w=lin('#e9ecef');for(let i=0;i<q.length;i+=4){if(z()>.96||FREI.some(p=>Math.hypot(p[0]-q[i]/250,p[2]-q[i+2]/250)<.9&&Math.abs(p[1]-q[i+1]/250)<2.4))continue;const v=z();e.setMatrixAt(n,this.lies(q,i));e.setColorAt(n++,v<.72?c.copy(f).multiplyScalar(.7+z()*.5):v<.86?c.copy(w).multiplyScalar(.7+z()*.3):wahl())}});e.count=n;e.instanceMatrix.needsUpdate=e.instanceColor.needsUpdate=true}

 // ---------------------------------------------- Spiel: zwei Mannschaften, Pässe, Schüsse, Tore
 spielBauen(){this.team=new THREE.InstancedMesh(this.gSpieler,this.mMensch,16);this.eisTeam=new THREE.InstancedMesh(this.gEis,this.mMensch,16);for(const m of [this.team,this.eisTeam]){m.frustumCulled=false;m.setColorAt(0,new THREE.Color());m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);this.S.add(m)}
  this.ball=new THREE.Mesh(new THREE.SphereGeometry(1,12,8),new THREE.MeshPhongMaterial({color:0xffffff}));this.S.add(this.ball)}
 anstoss(){const A={Handball:{l:20,b:10,y:this.F.bodenHoehe,n:7,r:.1,v:9,tb:1.3,th:1.7,linie:6.4},Eishockey:{l:26,b:14,y:this.F.bodenHoehe+this.F.eisDicke+.005,n:6,r:.09,v:16,tb:.8,th:.5,linie:3},Fussball:{l:23,b:14,y:this.F.bodenHoehe,n:6,r:.13,v:11,tb:1.8,th:1.6,linie:4}}[art];this.A=A;this.sp=[];
  this.team.visible=art!=='Eishockey';this.eisTeam.visible=art==='Eishockey';const c=new THREE.Color();
  if(!A){const m=this.team;[[-20,0],[-23.5,5],[-23.5,-5],[-26,1.5]].forEach((p,i)=>this.sp.push({x:p[0],z:p[1],hx:p[0],hz:p[1],w:Math.PI/2}));m.count=4;for(let i=0;i<4;i++)m.setColorAt(i,c.copy(lin(i?'#1a1a22':'#f5f0ff')));m.instanceColor.needsUpdate=true;this.ball.visible=false;return}
  const m=art==='Eishockey'?this.eisTeam:this.team;m.count=A.n*2;this.ball.visible=true;this.ball.scale.setScalar(A.r);if(art==='Eishockey')this.ball.scale.y*=.35;this.ball.material.color.copy(lin({Handball:'#e8f0ff',Eishockey:'#08080a',Fussball:'#ffffff'}[art]));
  for(let t=0;t<2;t++)for(let i=0;i<A.n;i++){const k=(i-1)/(A.n-2)*2-1;this.sp.push({t,i,x:0,z:0,k,ph:t*3+i*1.7});m.setColorAt(t*A.n+i,lin(i?ART[art][t?'gast':'heim']:t?'#8fd43a':'#f3d21c'))}m.instanceColor.needsUpdate=true;
  this.sp.forEach(s=>{const z=this.ziel(s,0,0);s.x=z[0];s.z=z[1]});this.hat=this.sp[2];this.flug=null;this.warte=1;this.paesse=0;this.bx=this.hat.x;this.bz=this.hat.z;this.by=A.y+1}
 // Wunschplatz: Angriff im Bogen vor dem Kreis, Abwehr davor
 ziel(s,an,t){const A=this.A,seite=s.t?-1:1;if(!s.i)return[-seite*(A.l-1.1),Math.sin(t*.8+s.t)*A.tb*.7];const vor=an===s.t,r=Math.cos(s.k*1.25),x=vor?seite*(A.l-A.linie-1.2-r*4.2+(s.i%3===2?3:0)):-seite*(A.l-A.linie-r*1.4);return[x+Math.sin(t*.9+s.ph)*(vor?1.6:.6),s.k*A.b*(vor?.86:.55)+Math.cos(t*.7+s.ph)*.9]}
 lauf(dt,t){const M=new THREE.Matrix4(),E=new THREE.Euler(),Q=new THREE.Quaternion(),P=V(0,0,0),E1=V(1,1,1);
  if(!this.A){this.sp.forEach((s,i)=>{const h=i?0:Math.max(0,Math.sin(t*5))*.25;if(!i){s.x=-13+Math.sin(t*.25)*7;s.z=Math.sin(t*.4)*1.1}this.team.setMatrixAt(i,M.compose(P.set(s.x,(s.x>-15?this.F.buehne[3]-.3:this.F.buehne[3])+h,s.z),Q.setFromEuler(E.set(0,Math.PI/2+Math.sin(t*1.3+i)*.5,0)),E1))});this.team.instanceMatrix.needsUpdate=true;this.bx=this.sp[0].x;this.bz=this.sp[0].z;this.by=3;return}
  const A=this.A,an=this.hat.t;for(const s of this.sp){const z=this.ziel(s,an,t),dx=z[0]-s.x,dz=z[1]-s.z,l=Math.hypot(dx,dz),v=Math.min(l*1.6,s.i?A.v*.62:3);if(l>.05){s.x+=dx/l*v*dt;s.z+=dz/l*v*dt}const w=v>1.2?Math.atan2(dx,dz):Math.atan2(this.bx-s.x,this.bz-s.z);let d=w-(s.w||0);d=Math.atan2(Math.sin(d),Math.cos(d));s.w=(s.w||0)+d*Math.min(1,dt*7);s.v=v}
  if(this.flug){const f=this.flug;f.t+=dt;const k=Math.min(1,f.t/f.d),zx=f.zu?f.zu.x:f.x,zz=f.zu?f.zu.z:f.z,zy=f.zu?this.hand():f.y;this.bx=f.a[0]+(zx-f.a[0])*k;this.bz=f.a[2]+(zz-f.a[2])*k;this.by=f.a[1]+(zy-f.a[1])*k+(art==='Handball'?Math.sin(k*Math.PI)*.35:0);
   if(k>=1){this.flug=null;if(f.zu){this.hat=f.zu;this.warte=.35+Math.random()*.8;this.paesse++}else{if(!f.tor)halt[1-an]++;if(f.tor){stand[an]++;const nr=Math.max(0,this.sp.indexOf(this.hat))%A.n||3;tore[an][nr]++;schuetze=[an,nr];torT=t;this.warte=4;this.tafeln()}else this.warte=1;this.hat=this.sp[(1-an)*A.n+(f.tor?3:0)];this.paesse=0;this.imTor=f.tor}}}
  else{if(!this.imTor){const h=this.hat;this.bx=h.x+Math.sin(h.w)*.5;this.bz=h.z+Math.cos(h.w)*.5;this.by=this.hand()}
   if((this.warte-=dt)<0){const a=[this.bx,this.by,this.bz];if(this.imTor){this.imTor=false;this.warte=.6}
    else{const tief=(an?-1:1)*this.hat.x>A.l*.35;if(this.paesse>4&&tief&&Math.random()<.45){const seite=an?-1:1;this.flug={a,t:0,d:Math.max(.25,Math.hypot(seite*A.l-this.bx,this.bz)/(art==='Eishockey'?32:24)),x:seite*(A.l+.6),z:(Math.random()*2-1)*A.tb,y:A.y+.1+Math.random()*A.th,tor:Math.random()<.42}}
     else{const kand=this.sp.filter(s=>s.t===an&&s!==this.hat&&s.i),zu=kand[Math.floor(Math.random()*kand.length)];this.flug={a,t:0,zu,d:Math.max(.2,Math.hypot(zu.x-this.bx,zu.z-this.bz)/(A.v*1.7))}}}}}
  const m=art==='Eishockey'?this.eisTeam:this.team;this.sp.forEach((s,i)=>m.setMatrixAt(i,M.compose(P.set(s.x,A.y+(s.v>1&&art!=='Eishockey'?Math.abs(Math.sin(t*9+s.ph))*.07:0),s.z),Q.setFromEuler(E.set(Math.min(.25,s.v*.03),s.w,0,'YXZ')),E1)));m.instanceMatrix.needsUpdate=true;
  this.ball.position.set(this.bx,this.by,this.bz)}
 hand(){return this.A.y+(art==='Handball'?1.15:this.A.r)}

 // ---------------------------------------------- Bilder der Tafeln
 // LED-Ring: alle sieben Sekunden eine Seite, jede zweite ist Werbung; dazwischen Statistik, Fun Facts und die nächsten Spiele
 ringBild(jubel,kon,uhr){const {x,b,h,t}=this.bRing,A=ART[art],n=Math.floor(uni.t.value/7),seite=this.ringSeite??n%6,o=h*.64;x.clearRect(0,0,b,h);
  const unten=(s,c,w,f='#fff')=>schreib(x,s,c,h*.83,40,f,'center',w),grund=f=>{x.fillStyle=f;x.fillRect(0,0,b,o)};
  // zwei breite Felder: farbiges Schild links, große Zeile, darunter die kleine
  const feld=(i,schild,g,f,gross,klein)=>{const l=i*b/2;x.fillStyle=g;x.fillRect(l,0,250,o);schreib(x,schild,l+125,o/2+4,44,f,'center',226);schreib(x,gross,l+270+(b/2-290)/2,o/2+4,64,'#fff','center',b/2-300);unten(klein,l+b/4,b/2-40,'#ffd76a')};
  if(jubel)for(let i=0;i<4;i++)schreib(x,A.tor,(i+.5)*b/4,h/2+6,130,'#fff');
  else if(seite%2===0){const S=[['#6d2aa0','STADTBAHN'],['#f2b705','BÄCKEREI AM RING'],['#0a7d5a','BRATWURST AM BLOCK 5'],['#c8202f','KONZERTSOMMER']];grund('#f4f6f8');
   for(let i=0;i<4;i++){const q=S[(i%2+seite)%4],c=(i+.5)*b/4;x.fillStyle=q[0];x.fillRect(c-b/8+22,14,72,o-28);schreib(x,q[1],c+44,h*.33,60,'#12161d','center',b/4-140);unten(kon?['EINLASS 18:30','BEGINN 20:00'][i%2]:i%2?'FANSHOPS AUF ALLEN UMLÄUFEN':`HEIM ${stand[0]} : ${stand[1]} GAST`,c,b/4-30)}}
  else if(kon){grund('#180628');const P={1:[['ABLAUF','BEGINN 20:00 UHR','VORBAND AB 19:15 UHR'],['ABLAUF','PAUSE 21:00 UHR','GETRÄNKE AUF ALLEN UMLÄUFEN']],3:[['FUN FACT',Math.round(this.F.bild)+' M² BILD ÜBER DIR','SO GROSS IST DER VIDEOWÜRFEL'],['FUN FACT','DIE BÜHNE IST EIN LED-SCHIRM','DU SIEHST DAS BILD UNTER DEN FÜSSEN DER BAND']],5:[['DEMNÄCHST','KONZERTSOMMER','KARTEN GIBT ES AM EINGANG'],['DEMNÄCHST','HANDBALL · SA 09.01.','ANWURF 19:30 UHR']]}[seite];P.forEach((q,i)=>feld(i,q[0],A.f[i],'#fff',q[1],q[2]))}
  else if(seite===1){grund('#0b0e13');const H=werte(0),G=werte(1);for(let i=0;i<4;i++){const c=(i+.5)*b/4,w=b/8-14;x.fillStyle=A.heim;x.fillRect(c-w,12,14,o-24);x.fillStyle=A.gast;x.fillRect(c+w-14,12,14,o-24);schreib(x,H[i][1],c-w+84,o/2+4,58,'#fff','center',112);schreib(x,G[i][1],c+w-84,o/2+4,58,'#fff','center',112);schreib(x,H[i][0],c,o/2+4,40,'#ffd76a','center',190);unten(i%2?uhr:`HEIM ${stand[0]} : ${stand[1]} GAST`,c,b/4-30)}}
  else if(seite===3){grund('#0b0e13');const m=n%12<6?0:1,k=tore[m].indexOf(Math.max(...tore[m])),z=tore[m][k],[mi,se]=uhr.split(':').map(Number),alle=stand[0]+stand[1],takt=(mi*60+se)/alle,FF={Handball:['SEIT 1972 IMMER BEI OLYMPIA','HALLENHANDBALL DER MÄNNER, FRAUEN SEIT 1976'],Eishockey:['DER PUCK KOMMT AUS DEM GEFRIERFACH','KALT SPRINGT ER WENIGER'],Fussball:['5 GEGEN 5, DAZU JE EIN TORWART','DAS FELD IST 46 × 28 METER GROSS']}[art];
   feld(0,'FUN FACT',A.f[0],'#10141a',...(n%4===1?[`${KADER[art][m][k][1]} TRIFFT AM BESTEN`,`HEUTE ${z} ${z===1?'TOR':'TORE'} FÜR ${m?'DIE GÄSTE':'UNSER TEAM'}`]:[takt<100?`ALLE ${Math.round(takt)} SEKUNDEN EIN TOR`:`ALLE ${Math.round(takt/60)} MINUTEN EIN TOR`,`${alle} TORE IN ${mi} MINUTEN`]));feld(1,'FUN FACT',A.f[0],'#10141a',...FF)}
  else{grund('#0b0e13');const S={Handball:[['FALKEN NORD','SA 09.01. · 19:30 UHR'],['HC HAFENSTADT','MI 13.01. · 19:00 UHR']],Eishockey:[['EISBRECHER SÜD','FR 08.01. · 19:30 UHR'],['HC BERGTAL','SO 10.01. · 17:00 UHR']],Fussball:[['BLAU-WEISS WEST','SO 10.01. · 15:00 UHR'],['KICKERS AM KANAL','SA 16.01. · 18:00 UHR']]}[art];feld(0,'HEIMSPIEL',A.heim,'#fff','GEGEN '+S[0][0],S[0][1]+' · KARTEN IM FANSHOP');feld(1,'AUSWÄRTS',A.gast,A.gast==='#f0f0f0'?'#14202b':'#fff','BEI '+S[1][0],S[1][1])}
  t.needsUpdate=true}
 tafel(x,p,l,h,k,kon,jubel){const A=ART[art],li=p-l+20,re=p+l-20,seite=Math.floor(uni.t.value/7)%3,kopf=(t,g,f)=>{x.fillStyle=g;x.fillRect(p-l,0,2*l,84);schreib(x,t,p,46,50,f,'center',2*l-30)},
   zeile=(i,n,a1,a2,f='#fff')=>{const y=96+(i+.5)*(h-104)/n;if(i%2===0){x.fillStyle='rgba(255,255,255,.08)';x.fillRect(p-l,96+i*(h-104)/n,2*l,(h-104)/n)}schreib(x,a1,li,y+3,n>5?36:38,f,'left',n>5?l*1.28:l*.84);schreib(x,a2,re,y+3,n>5?40:44,'#ffd76a','right')};
  x.fillStyle=kon?'#180628':'#0b0e13';x.fillRect(p-l,0,2*l,h);
  if(kon){kopf('ABLAUF',A.f[0],'#fff');[['EINLASS','18:30'],['VORBAND','19:15'],['BEGINN','20:00'],['PAUSE','21:00'],['ENDE','22:30']].forEach((q,i)=>zeile(i,5,...q));return}
  const g=k?A.gast:A.heim,f=g==='#f0f0f0'?'#14202b':'#fff',K=KADER[art][k],trikot=(nr,y)=>{x.fillStyle=g;x.beginPath();for(const [a,b] of [[-46,0],[-100,34],[-74,88],[-54,74],[-54,190],[54,190],[54,74],[74,88],[100,34],[46,0],[0,20]])x.lineTo(p+a,y+b);x.fill();schreib(x,nr,p,y+112,92,f)};
  if(jubel&&schuetze){const [m,i]=schuetze,mein=m===k;kopf(k?'GAST':'HEIM',g,f);if(mein){trikot(K[i][0],118);schreib(x,K[i][1],p,372,56,'#fff','center',2*l-30);schreib(x,'TOR NR.',p,452,40,'#fff');schreib(x,tore[k][i],p,540,104,'#ffd76a')}else K.forEach((q,n)=>zeile(n,7,q[0]+'  '+q[1],tore[k][n]||'–'));return}
  if(seite===0){kopf(k?'GAST · TORE':'HEIM · TORE',g,f);K.forEach((q,i)=>zeile(i,7,q[0]+'  '+q[1],i?tore[k][i]:'TW'))}
  else if(seite===1){kopf(k?'GAST · TEAM':'HEIM · TEAM',g,f);werte(k).forEach((q,i)=>zeile(i,5,...q))}
  else{const i=tore[k].indexOf(Math.max(...tore[k]));kopf(k?'GAST · TOP':'HEIM · TOP',g,f);trikot(K[i][0],118);schreib(x,K[i][1],p,372,56,'#fff','center',2*l-30);schreib(x,tore[k][i]===1?'TOR':'TORE',p,452,40,'#fff');schreib(x,tore[k][i],p,540,104,'#ffd76a')}}
 tafeln(){const A=ART[art],uhr=this.uhr||'41:07',kon=art==='Konzert',jubel=uni.t.value-torT<4&&!kon;
  {const {x,h,t}=this.bLang,b=1024,l=b*.15,m=b*.70,u=h*.78,s=h*.22;x.clearRect(0,0,2*b,h);
   for(const o of [0,b]){
    if(jubel){schreib(x,A.tor,o+b/2,h*.4,200,'#fff');schreib(x,`${stand[0]} : ${stand[1]}`,o+b/2,h*.78,120,'#fff')}
    else{x.fillStyle=kon?'#180628':'#0b0e13';x.fillRect(o+l,u,m,s);const q=o+l,y=u+s*.54;
     if(kon)schreib(x,A.ansage,o+b/2,y,84,'#fff');
     else{x.fillStyle=A.heim;x.fillRect(q,u,12,s);x.fillStyle=A.gast;x.fillRect(q+m-12,u,12,s);schreib(x,'HEIM',q+m*.125,y,56,'#fff');schreib(x,'GAST',q+m*.875,y,56,'#fff');schreib(x,stand[0],q+m*.325,y,88,'#fff');schreib(x,stand[1],q+m*.675,y,88,'#fff');schreib(x,uhr,o+b/2,y,46,'#ffd76a')}}}
   // Tafeln: Heim in der Mitte des Bildes, Gast an der Naht; so wechseln sie sich rund um den Würfel ab
   for(const [p,k] of [[b,0],[0,1],[2*b,1]])this.tafel(x,p,l,h,k,kon,jubel);
   t.needsUpdate=true}
  this.ringBild(jubel,kon,uhr);
  {const {x,b,h,t}=this.bBand;x.clearRect(0,0,b,h);if(jubel)for(let i=0;i<8;i++)schreib(x,A.tor,(i+.5)*b/8,h/2+2,36,'#fff');else{const w=kon?['HEUTE LIVE','WILLKOMMEN IN DER ARENA','HEUTE LIVE','LAUTER!']:[A.ansage,`HEIM ${stand[0]} : ${stand[1]} GAST`,'WILLKOMMEN IN DER ARENA','AUF GEHT’S HEIM'];w.forEach((s,i)=>{schreib(x,s,(i+.5)*b/4,h/2+2,28,'#fff');x.fillStyle=A.f[1];x.fillRect(i*b/4-3,8,6,h-16)})}t.needsUpdate=true}
  {const {x,b,h,t}=this.bBande,W=jubel?null:[[A.f[0],'#10141a',A.ansage],['#0a7d5a','#fff','STADTBAHN'],['#f2b705','#1a1400','BÄCKEREI AM RING'],['#f4f1ea','#14202b','FANSHOP UMLAUF 1'],['#151a4a','#ff6fb1','KONZERTSOMMER'],['#c8202f','#fff','BRATWURST AM BLOCK 5']];
   for(let i=0;i<6;i++){const l=i*b/6;x.fillStyle=W?W[i][0]:'#000';x.fillRect(l,0,b/6+1,h);schreib(x,W?W[i][2]:A.tor,l+b/12,h/2+3,W?44:62,W?W[i][1]:'#fff','center',b/6-28)}t.needsUpdate=true}
  this.frontBild()}
 frontBild(){const {x,b,h,t}=this.bFront,A=ART[art],kon=art==='Konzert';x.clearRect(0,0,b,h);
  if(fenster==='Spiel live'){const l=b*.275,r=b*.725;if(kon){schreib(x,'HEUTE',l/2,h*.36,86,A.f[0]);schreib(x,'LIVE',l/2,h*.7,86,'#fff');schreib(x,'EINLASS',(r+b)/2,h*.36,72,'#fff');schreib(x,'18:30',(r+b)/2,h*.7,92,A.f[0])}
    else{x.fillStyle=A.heim;x.fillRect(l-14,0,14,h);x.fillStyle=A.gast;x.fillRect(r,0,14,h);schreib(x,'HEIM',l*.3,h/2,78,'#fff');schreib(x,stand[0],l*.76,h/2,124,'#fff');schreib(x,stand[1],r+l*.24,h/2,124,'#fff');schreib(x,'GAST',r+l*.7,h/2,78,'#fff')}}
  else if(fenster==='Werbung'){const S=[['#0a7d5a','#fff','STADTBAHN','Ohne Stau zur Arena'],['#f2b705','#1a1400','BÄCKEREI AM RING','Brezeln an allen drei Umläufen'],['#151a4a','#ff6fb1','KONZERTSOMMER','Karten gibt es am Eingang'],['#c8202f','#fff','HEUTE '+(kon?'20:00':'19:30'),A.ansage]],i=Math.floor(uni.t.value/5)%S.length,[g,f,a1,a2]=S[i];this.wi=i;x.fillStyle=g;x.fillRect(0,0,b,h);x.save();x.globalAlpha=.16;x.fillStyle=f;for(let k=-2;k<14;k++){x.beginPath();x.moveTo(k*130,h);x.lineTo(k*130+60,h);x.lineTo(k*130+190,0);x.lineTo(k*130+130,0);x.fill()}x.restore();schreib(x,a1,b*.5,h*.38,124,f,'center',b*.92);schreib(x,a2,b*.5,h*.8,52,f)}
  t.needsUpdate=true}

 // ---------------------------------------------- Umschalten
 stelle(){const A=ART[art],G=this.gruppen,kon=art==='Konzert';
  {const M=new THREE.Matrix4(),b=this.F.bank[art]||[],nn=[0,0],ms=[this.bank,this.bankSteher];b.forEach(([x,z,w,r=0,st=0,dy=0])=>{M.makeRotationY(r);M.setPosition(x,this.F.bodenHoehe+dy,z);ms[st].setMatrixAt(nn[st],M);ms[st].setColorAt(nn[st]++,lin([A.heim,A.gast,'#3a4252'][w]))});ms.forEach((m,i)=>{m.count=nn[i];m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true})}
setz(uni.a.value,A.f[0]);setz(uni.b.value,A.f[1]);uni.art.value={Handball:0,Eishockey:1,Fussball:2,Konzert:3}[art];if(A.stand){stand=[...A.stand];tore=TORE[art].map(q=>[...q]);halt=[...HALT[art]]}schuetze=null;torT=-9;
  for(const n of Object.keys(ART))G[n].visible=n===art;for(const n in this.boden)this.boden[n].visible=n===art;for(const n in this.banden)this.banden[n].visible=n===art;this.show.visible=kon;this.teleStuehle.visible=art==='Handball';G['Stehplätze'].visible=STEHT();this.kurvenStuehle.visible=!STEHT();if(A.heim){this.mat.team_a.color.copy(lin(A.heim));this.mat.team_b.color.copy(lin(A.gast))}
  // Beim Konzert fährt der Würfel unter die Decke
  this.wZiel=kon?3:0;this.anstoss();this.fuellen();this.tafeln();this.licht()}
 licht(){const nacht=zeit==='Abend',hell=innen||dachAb||schnitt,G=this.gruppen,m=this.mat,A=ART[art],kon=art==='Konzert';uni.tag.value=nacht?0:1;
  const T=lin(A.f[0]),B=lin(A.f[1]),setE=(n,c,k)=>{if(m[n])m[n].emissive.copy(c).multiplyScalar(k)},w=lin('#ffd9a0'),we=new THREE.Color(1,1,1);
  G.Dach.visible=!dachAb;G.Dachtragwerk.visible=!dachAb;this.decke.visible=!dachAb;G.Dachrand.visible=true;
  this.mFront.uniforms.prog.value=['Spiel live','Werbung','Lichtspiel','Aus'].indexOf(fenster);
  setE('fenster_an',w,nacht?.95:.05);setE('laden',w,nacht?1:.25);setE('laterne',w,nacht?1.6:.2);setE('theke',w,.9);setE('strahler',we,kon&&hell?.15:1.4);
  // Foyer und Umläufe sind abends erleuchtet; das Dach leuchtet nach außen in der Farbe des Abends
  setE('umlauf',w,hell?.10:nacht?.42:.08);setE('schwarz_hell',lin('#8fa5c0'),hell?.02:nacht?.05:.02);
  m.folie.color.set(nacht&&!hell?0x3a4250:0xe6f0fa).convertSRGBToLinear();setE('beton_dunkel',w,innen&&nacht?(kon?.05:.12):.02);setE('beton',w,innen&&nacht?.10:.02);m.folie.emissive.copy(hell?(nacht?lin(schnitt?'#7f95b5':'#0a1428'):we):(nacht?T.clone().lerp(B,.3):we)).multiplyScalar(hell?(nacht?.5:.75):(nacht?.55:.12));m.folie.opacity=hell?.22:nacht?.40:.34;m.folie.specular.setHex(0x222a33);
  this.mMensch.emissive.copy(w).multiplyScalar(!hell&&nacht?.10:0);
  this.ziel_=hell?(kon?{h:.20,s:.10,sp:.25,c:T.clone().lerp(B,.5).lerp(we,.35),bg:nacht?0x070b16:0x9cc3dd}:{h:nacht?.62:.8,s:.42,sp:.55,c:we,bg:nacht?0x0b1222:0xa9cbe3}):nacht?{h:.30,s:.10,sp:.4,c:lin('#a9bfff'),bg:0x101a33}:{h:.85,s:.85,sp:.2,c:we,bg:0xa9cbe3};
  const z=this.ziel_;HL.intensity=z.h;HL.color.copy(z.c);HL.groundColor.copy(z.c).multiplyScalar(hell?.55:.4);SO.intensity=z.s;SP.intensity=z.sp;this.S.background.set(z.bg);if(this.S.fog)this.S.fog.color.copy(this.S.background)}

 bild(dt,t,C){uni.t.value=t;uni.tor.value=art!=='Konzert'&&t-torT<3.6?1:0;this.lauf(dt,t);uni.ball.value.set(this.bx,this.bz);
  this.wuerfel.position.y+=(this.wZiel-this.wuerfel.position.y)*Math.min(1,dt*1.2);this.ring.position.y=this.wuerfel.position.y*.3;
  if(art==='Konzert'){this.kegel.forEach((k,i)=>k.rotation.set(Math.sin(t*.9+i*.8)*.5,0,.55+Math.sin(t*.6+i*.5)*.45));this.handys.material.opacity=.55+.45*Math.sin(t*2)}
  const s=Math.floor(t);if(s!==this.sek){this.sek=s;const r=41*60+7+s;this.uhr=`${String(Math.floor(r/60)%60).padStart(2,'0')}:${String(r%60).padStart(2,'0')}`;this.tafeln()}
  // Livebild für Würfel und Fenster: jedes dritte Bild, ohne Publikum und Stadt
  if(this.k=(this.k||0)+1,this.k%3||schnitt)return;
  const G=this.gruppen,aus=[G.Stadt,G['Gegenüber'],G.Fassade,G.Dach,G.Dachtragwerk,G.Dachrand,G.Umlauf,this.sitzer,this.steher,this.wuerfel,this.ring,this.decke,this.front,this.streben,this.schein,this.dachlinie,this.schilder].filter(o=>o.visible);aus.forEach(o=>o.visible=false);
  const kon=art==='Konzert',z=this.tvz;z.lerp(V(kon?this.bx:Math.max(-15,Math.min(15,this.bx)),kon?3.2:1,this.bz*.6),Math.min(1,dt*6));if(kon)this.tv.position.set(4,4.6,7);else this.tv.position.set(z.x*.55,13,27);this.tv.fov=kon?34:23;this.tv.updateProjectionMatrix();this.tv.lookAt(z);
  const h=HL.intensity,f=SO.intensity,g=SP.intensity;if(!kon){HL.intensity=.7;SO.intensity=.4;SP.intensity=.6}uni.live.value=null;this.R.setRenderTarget(this.rt);this.R.render(this.S,this.tv);this.R.setRenderTarget(null);uni.live.value=this.rt.texture;HL.intensity=h;SO.intensity=f;SP.intensity=g;aus.forEach(o=>o.visible=true)}
}
function b64(s){const r=Uint8Array.from(atob(s),c=>c.charCodeAt(0));return new Int16Array(r.buffer)}
