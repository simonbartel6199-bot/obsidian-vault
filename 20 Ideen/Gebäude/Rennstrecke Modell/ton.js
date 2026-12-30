// Motorklang ohne Aufnahmen: Für jeden Motor werden die Auspuffstöße in echter Zündfolge berechnet, je Zylinderbank getrennt.
// Die Drehzahl folgt Tempo und Gang, dazu Last, Schaltpausen, Turbolader, Getriebe, Entfernung und Dopplereffekt.
const reihe=(n,w=720/n)=>Array.from({length:n},(_,i)=>i*w),wechsel=n=>Array.from({length:n},(_,i)=>i%2),KREUZ=[0,1,1,0,1,0,0,1];
// max: Höchstdrehzahl; zuend: Zündwinkel über zwei Umdrehungen; bank: Zylinderbank je Zündung; breit: Länge der Stöße; turbo: Pfeifen;
// ton: Resonanzen der Anlage [Hz, dB, Güte]; ord: Pegel der halben Motorordnungen 0,5 bis 12 in dB, abgeglichen mit echten Aufnahmen; hart: Verzerrung; hell: Obergrenze in Hz unter Volllast; getriebe: Surren gerader Zahnräder
const MOTOREN={
 'NASCAR':{max:9300,zuend:reihe(8),bank:KREUZ,breit:38,turbo:0,ton:[[140,7,1.1],[420,5,1.4],[1500,4,1.2]],hart:2,hell:5600,getriebe:.25,laut:1.15,knall:.7,ord:[-11,-10,-9,-6,0,-10,-12,-5,-12,-16,-16,-18,-10,-15,-14,-18,-18,-18,-21,-23,-18,-19,-19,-23]},
 'IndyCar':{max:12000,zuend:reihe(6),bank:wechsel(6),breit:71,turbo:.8,ton:[[330,4,1.2],[900,6,1.5],[2600,5,1.3]],hart:1.9,hell:7600,getriebe:.7,laut:.9,knall:.15,ord:[-21,-10,0,-15,-21,-5,-18,-17,-8,-21,-25,-10,-19,-18,-9,-20,-24,-11,-23,-21,-19,-25,-28,-18]},
 'Ford GT41':{max:9000,zuend:reihe(8),bank:KREUZ,breit:41,turbo:0,ton:[[165,6,1.1],[520,5,1.4],[1900,4,1.2]],hart:2.3,hell:6000,getriebe:.6,laut:1,knall:.45,ord:[-26,-8,-3,-13,-1,-8,-15,0,-10,-6,-7,-11,-3,-9,-12,-5,-16,-12,-10,-14,-9,-15,-17,-12]},
 'Porsche 963':{max:8200,zuend:reihe(8),bank:wechsel(8),breit:73,turbo:.55,ton:[[190,5,1.1],[640,5,1.3],[1700,3,1.2]],hart:1.6,hell:4300,getriebe:.6,laut:.88,knall:.2,ord:[-35,-19,-17,0,-8,-10,-14,-4,-17,-17,-18,-15,-22,-18,-22,-17,-21,-19,-19,-20,-23,-23,-21,-21]},
 'Cadillac V-Series.R':{max:8800,zuend:reihe(8),bank:KREUZ,breit:36,turbo:0,ton:[[120,9,1.0],[360,6,1.3],[1250,4,1.1]],hart:2,hell:5200,getriebe:.5,laut:1.2,knall:.6,ord:[-11,-11,0,-10,-9,-11,-11,-3,-7,-8,-5,-10,-8,-8,-8,-9,-11,-12,-11,-12,-15,-14,-12,-14]},
 'BMW M Hybrid V8':{max:8200,zuend:reihe(8),bank:wechsel(8),breit:68,turbo:.6,ton:[[210,5,1.1],[760,6,1.4],[2100,3,1.2]],hart:1.8,hell:4700,getriebe:.6,laut:.9,knall:.3,ord:[-11,-22,-19,-5,-16,-17,-15,0,-16,-24,-16,-5,-18,-18,-15,-4,-14,-19,-17,-11,-17,-20,-17,-9]},
 'Ferrari 499P':{max:8000,zuend:reihe(6),bank:wechsel(6),breit:77,turbo:.6,ton:[[240,5,1.2],[820,6,1.4],[2300,4,1.2]],hart:1.7,hell:4900,getriebe:.7,laut:.88,knall:.25,ord:[-7,-7,-9,-8,-6,0,-7,-8,-5,-11,-14,-10,-14,-12,-12,-17,-20,-14,-19,-16,-17,-19,-21,-21]},
 'BMW M4 GT3':{max:7000,zuend:reihe(6),bank:reihe(6,0),breit:68,turbo:.45,ton:[[200,6,1.2],[600,5,1.4],[1800,3,1.2]],hart:1.9,hell:4300,getriebe:.8,laut:.92,knall:.7,ord:[-17,-7,-10,-9,-9,0,-13,-12,-6,-18,-19,-9,-16,-15,-14,-20,-19,-13,-20,-17,-14,-17,-20,-19]},
 'Toyota GR GT3':{max:7000,zuend:reihe(8),bank:KREUZ,breit:68,turbo:.4,ton:[[150,7,1.1],[460,5,1.3],[1500,3,1.2]],hart:2,hell:4200,getriebe:.7,laut:.96,knall:.6,ord:[-7,-13,-7,-10,0,-6,-5,-1,-2,-4,-12,-16,-12,-16,-12,-12,-14,-15,-15,-23,-21,-17,-18,-14]},
 'Mercedes-AMG GT3':{max:7500,zuend:reihe(8),bank:KREUZ,breit:35,turbo:0,ton:[[105,9,1.0],[310,7,1.2],[1100,4,1.1]],hart:1.8,hell:4800,getriebe:.6,laut:1.2,knall:1,ord:[-44,-36,-3,-4,0,-10,-20,-2,-11,-16,-9,-15,-9,-14,-24,-9,-19,-18,-15,-19,-13,-15,-20,-14]},
 'Porsche 911 GT3 R':{max:9400,zuend:reihe(6),bank:wechsel(6),breit:37,turbo:0,ton:[[230,5,1.2],[1000,8,1.8],[2900,6,1.4]],hart:2.4,hell:7800,getriebe:.9,laut:1.05,knall:.5,ord:[-20,-6,-13,-14,-18,0,-14,-8,-12,-13,-22,-4,-19,-13,-14,-16,-21,-10,-18,-16,-14,-18,-24,-14]},
 'Ford Mustang GT3':{max:8000,zuend:reihe(8),bank:KREUZ,breit:38,turbo:0,ton:[[125,8,1.0],[400,6,1.3],[1500,4,1.2]],hart:1.8,hell:5000,getriebe:.6,laut:1.12,knall:.8,ord:[-9,-11,0,-5,-4,-9,-11,-2,-3,-8,-7,-7,-16,-8,-12,-11,-10,-11,-13,-10,-17,-15,-13,-15]},
 'Audi R8 LMS GT3':{max:8500,zuend:[0,90,144,234,288,378,432,522,576,666],bank:wechsel(10),breit:35,turbo:0,ton:[[280,5,1.2],[1100,7,1.6],[2700,6,1.4]],hart:2.2,hell:7600,getriebe:.8,laut:1.05,knall:.5,ord:[-50,-18,-18,-16,0,-11,-7,-9,-13,-5,-16,-18,-15,-18,-11,-20,-20,-28,-23,-13,-21,-17,-21,-21]},
 'Aston Martin Vantage GT3':{max:7200,zuend:reihe(8),bank:KREUZ,breit:65,turbo:.4,ton:[[135,8,1.0],[380,6,1.3],[1350,3,1.2]],hart:1.5,hell:4100,getriebe:.6,laut:1,knall:.8,ord:[-29,-14,-1,-7,-7,0,-8,-8,-9,-10,-11,-9,-13,-11,-10,-11,-12,-12,-15,-12,-14,-15,-14,-14]},
 'Aston Martin Valkyrie':{max:8400,zuend:reihe(12),bank:wechsel(12),breit:34,turbo:0,ton:[[260,4,1.2],[820,6,1.5],[1500,3,1.3]],hart:1.7,hell:6800,getriebe:.55,laut:1.12,knall:.35,ord:[-9,-5,-3,-15,-13,-2,-10,-13,-14,-13,-10,0,-14,-14,-24,-17,-19,-8,-16,-31,-19,-20,-18,-15]},
 'Peugeot 9X8':{max:8500,zuend:[0,90,240,330,480,570],bank:wechsel(6),breit:76,turbo:.6,ton:[[210,5,1.2],[700,6,1.4],[2100,3,1.2]],hart:1.7,hell:4600,getriebe:.75,laut:.9,knall:.25,ord:[-20,-13,0,-15,-17,-3,-17,-20,-5,-18,-19,-12,-21,-22,-14,-22,-26,-15,-21,-23,-19,-24,-24,-22]},
 'Oreca 07 LMP2':{max:9000,zuend:reihe(8),bank:wechsel(8),breit:36,turbo:0,ton:[[280,5,1.1],[620,4,1.3],[1500,3,1.2]],hart:1.5,hell:6200,getriebe:.6,laut:1.12,knall:.55,ord:[-22,-18,-17,0,-20,-19,-20,-3,-21,-17,-18,-6,-20,-18,-20,-6,-18,-18,-17,-10,-20,-19,-19,-11]},
 'Corvette Z06 GT3.R':{max:8000,zuend:reihe(8),bank:wechsel(8),breit:36,turbo:0,ton:[[220,5,1.2],[900,6,1.5],[2300,4,1.3]],hart:2,hell:6400,getriebe:.65,laut:1.08,knall:.7,ord:[-26,-4,-12,-1,-14,-8,-19,0,-19,-9,-19,-8,-18,-11,-19,-8,-19,-25,-28,-11,-23,-15,-22,-15]}};
for(const n of ['Oreca 07 Nr. 37','Oreca 07 Nr. 22'])MOTOREN[n]=MOTOREN['Oreca 07 LMP2'];
// iPhone und iPad: Berechneter Ton schweigt bei stummgeschaltetem Gerät, ein laufendes Audio-Element hebt das auf.
// navigator.audioSession allein reicht nicht, in eingebetteten Seiten ohne Mikrofonrecht wirkt es nicht.
function stilleSpur(){const n=16000,b=new DataView(new ArrayBuffer(44+n*2)),w=(o,t)=>[...t].forEach((c,i)=>b.setUint8(o+i,c.charCodeAt(0)));w(0,'RIFF');b.setUint32(4,36+n*2,true);w(8,'WAVEfmt ');b.setUint32(16,16,true);b.setUint16(20,1,true);b.setUint16(22,1,true);b.setUint32(24,8000,true);b.setUint32(28,16000,true);b.setUint16(32,2,true);b.setUint16(34,16,true);w(36,'data');b.setUint32(40,n*2,true);for(let i=0;i<n;i++)b.setInt16(44+i*2,i%2,true);
 let s='';for(const v of new Uint8Array(b.buffer))s+=String.fromCharCode(v);const a=document.createElement('audio');a.src='data:audio/wav;base64,'+btoa(s);a.loop=true;a.preload='auto';a.setAttribute('playsinline','');a.setAttribute('x-webkit-airplay','deny');return a}
const SINUS=Float32Array.from({length:4096},(_,i)=>Math.sin(i/4096*2*Math.PI)),sinT=v=>SINUS[(v*651.8986469|0)&4095],cosT=v=>SINUS[((v*651.8986469|0)+1024)&4095];
class Ton{
 constructor(daten,ctx){this.F=daten;this.x=ctx;this.an=false;this.stimmen=new Map();this.puffer={};
  const x=ctx,k=this.aus=x.createGain();k.gain.value=0;const c=x.createDynamicsCompressor();c.threshold.value=-14;c.ratio.value=6;c.attack.value=.004;c.release.value=.18;k.connect(c);const e=x.createGain();e.gain.value=1.25;c.connect(e);
  // Begrenzer: hebt leise Szenen an, ohne dass laute übersteuern
  const l=x.createDynamicsCompressor(),z=x.createGain();l.threshold.value=-9;l.knee.value=4;l.ratio.value=20;l.attack.value=.002;l.release.value=.12;z.gain.value=.8;e.connect(l);l.connect(z);z.connect(x.destination);
  // Rauschen als Grundstoff für Ansaugen, Wind und Publikum
  const n=x.sampleRate*3,b=this.rauschen=x.createBuffer(1,n,x.sampleRate),d=b.getChannelData(0);let q=0;for(let i=0;i<n;i++){const w=Math.random()*2-1;q=.97*q+.03*w;d[i]=w*.35+q*2.2}
  const band=(f,g)=>{const s=this.schleife(b),p=x.createBiquadFilter(),h=x.createGain();p.type='bandpass';p.frequency.value=f;p.Q.value=g;h.gain.value=0;s.connect(p);p.connect(h);h.connect(k);s.start(0,Math.random()*2);return{p,h}};
  this.wind=band(420,.5);this.volk=band(760,.7);this.phase=0}
 schleife(b){const s=this.x.createBufferSource();s.buffer=b;s.loop=true;return s}
 // 64 Arbeitstakte eines Motors bei 80 Prozent der Höchstdrehzahl, kein Takt gleicht genau dem anderen
 klang(name){if(this.puffer[name])return this.puffer[name];const M=MOTOREN[name],sr=this.x.sampleRate,bez=M.max*.8,L=sr*120/bez,T=64,N=Math.round(L*T),l=N/T,b=this.x.createBuffer(1,N,sr),d=b.getChannelData(0);let z=name.length*7919+M.max;const r=()=>(z=z*16807%2147483647)/2147483647;
  // Bei gekreuzter Kurbelwelle stößt jede Bank ungleichmäßig aus; eine Seite ist lauter, daher das Blubbern
  const seite=M.bank===KREUZ?.42:.8,zyl=M.zuend.map(()=>.93+r()*.14),w=M.breit/720*l;
  for(let t=0;t<T;t++)M.zuend.forEach((g,i)=>{const p=(t+g/720)*l+(r()-.5)*l*.0022+(M.bank[i]?l*.007:0),a=zyl[i]*(.95+r()*.1)*(M.bank[i]?seite:1),lang=Math.ceil(w*3.2),o=Math.floor(p);
   for(let k=1;k<lang;k++){const u=(o+k-p)/w,v=u*5,h=v*Math.exp(1-v)-.42*Math.exp(-Math.pow((u-.75)/.42,2)),j=((o+k)%N+N)%N;d[j]+=a*(h+(M.bank[i]?.10:.16)*Math.sin(u*21)*Math.exp(-u*3.2)+(r()-.5)*.16*Math.exp(-v*.8))}});
  // Motorordnungen (0,5 bis 12 mal Drehzahl) auf die Pegel aus echten Aufnahmen stellen; die Phasen bleiben aus den Auspuffstößen
  if(M.ord){const w=2*Math.PI/l;let e=0;const K=M.ord.map((db,j)=>{const k=j+1;let a=0,b=0;for(let i=0;i<N;i++){a+=d[i]*cosT(k*w*i);b+=d[i]*sinT(k*w*i)}return{k,a:a*2/N,b:b*2/N,z:10**(db/20)}});
   for(const o of K){o.f=Math.atan2(o.b,o.a);e+=o.z*o.z}e=Math.sqrt(e);d.fill(0);
   for(const o of K){const st=Array.from({length:T/4},()=>[1+(r()-.5)*.5,(r()-.5)*.35]);for(let i=0;i<N;i++){const t=i/N*T/4,n=Math.floor(t),u=t-n,h=u*u*(3-2*u),p=st[n%st.length],q=st[(n+1)%st.length];d[i]+=o.z/e*(p[0]+(q[0]-p[0])*h)*cosT(o.k*w*i-o.f+25.13274123+p[1]+(q[1]-p[1])*h)}}
   for(let i=0;i<N;i++)d[i]+=(r()-.5)*.12}
  let m=0;for(const v of d)m+=v/N;let q=0;for(let i=0;i<N;i++){d[i]-=m;q+=d[i]*d[i]/N}q=.24/Math.sqrt(q);for(let i=0;i<N;i++)d[i]*=q;return this.puffer[name]={b,bez}}
 kennlinie(h){this.kl=this.kl||{};if(this.kl[h])return this.kl[h];const c=new Float32Array(1025);for(let i=0;i<1025;i++){const v=i/512-1;c[i]=Math.tanh(v*h+.12)-Math.tanh(.12)}return this.kl[h]=c}
 stimme(name){const x=this.x,M=MOTOREN[name],k=this.klang(name),s={M,k,name,g:1,last:.5,dreh:M.max*.4,lader:0,d:null,pause:0};
  const G=(v=0)=>{const g=x.createGain();g.gain.value=v;return g},P=(t,f,q=.7,g=0)=>{const p=x.createBiquadFilter();p.type=t;p.frequency.value=f;p.Q.value=q;p.gain.value=g;return p},kette=(...a)=>{a.reduce((u,v)=>(u.connect(v),v));return a[a.length-1]};
  s.q=this.schleife(k.b);s.vor=G(1);const form=x.createWaveShaper();form.curve=this.kennlinie(M.hart);form.oversample='2x';s.tief=P('lowpass',3000,.8);s.fern=P('lowpass',12000,.5);s.laut=G(0);
  const pan=x.createStereoPanner?x.createStereoPanner():G(1);s.pan=pan.pan;const res=M.ton.map(([f,g,q])=>P('peaking',f,q,g)),teiler=G(.42);
  kette(s.q,s.vor,form,...res,P('highpass',45),s.tief,teiler,s.fern,s.laut,pan,this.aus);
  s.rq=this.schleife(this.rauschen);s.rf=P('bandpass',1400,.6);s.rg=G(0);kette(s.rq,s.rf,s.rg,s.fern);
  s.o=[];if(M.turbo){s.tu=x.createOscillator();s.tg=G(0);kette(s.tu,s.tg,s.fern);s.o.push(s.tu)}s.ge=x.createOscillator();s.ge.type='triangle';s.gg=G(0);kette(s.ge,s.gg,s.fern);s.o.push(s.ge);
  s.kn=G(0);s.kf=P('bandpass',420,.9);s.kq=this.schleife(this.rauschen);kette(s.kq,s.kf,s.kn,s.fern);
  for(const q of [s.q,s.rq,s.kq])q.start(0,Math.random()*q.buffer.duration);for(const o of s.o)o.start();return s}
 weg(s){const t=this.x.currentTime;s.laut.gain.cancelScheduledValues(t);s.laut.gain.setTargetAtTime(0,t,.05);for(const q of [s.q,s.rq,s.kq,...s.o])q.stop(t+.4)}
 // Drehzahl aus Tempo und Gang; der letzte genutzte Gang endet knapp über dem Höchsttempo der Strecke
 gang(s,v,F,vmax){const E=F.gaenge.map(e=>Math.min(e,vmax*1.03));while(s.g<E.length&&v>E[s.g-1]*.995&&E[s.g-1]<vmax*1.03){s.g++;s.pause=.07}while(s.g>1&&v<E[s.g-2]*.80){s.g--;s.pause=-.09}return Math.max(.26,Math.min(1.02,v/E[s.g-1]))*s.M.max}
 setze(s,o){const t=this.x.currentTime,M=s.M,S=(p,v,f=.03)=>p.setTargetAtTime(v,t,f),dt=o.dt;const n=this.gang(s,o.v,o.F,o.vmax);s.dreh+=(n-s.dreh)*Math.min(1,dt*22);
  let gas=o.gas;if(s.pause>0){gas=0;s.pause=Math.max(0,s.pause-dt)}else if(s.pause<0){gas=Math.max(gas,.7);s.pause=Math.min(0,s.pause+dt)}s.last+=(gas-s.last)*Math.min(1,dt*(gas>s.last?16:11));const L=s.last,r=s.dreh/M.max,dop=o.dop;
  S(s.q.playbackRate,s.dreh/s.k.bez*dop,.02);S(s.vor.gain,.34+.66*L,.03);S(s.tief.frequency,Math.max(500,M.hell*1.5*(.18+.82*L)*(.45+.55*r)));
  S(s.rf.frequency,900+2300*r);S(s.rg.gain,(.03+.30*L*r)*(o.innen?1.2:1));
  if(M.turbo){s.lader+=(L*r-s.lader)*Math.min(1,dt*3.2);S(s.tu.frequency,Math.min(15000,(2600+8200*s.lader)*dop));S(s.tg.gain,M.turbo*.030*s.lader*(o.innen?1.6:1));if(gas<.1&&s.lader>.55&&!s.blas){s.blas=.5;s.kf.frequency.setTargetAtTime(2600,t,.01);s.kn.gain.setTargetAtTime(M.turbo*.20,t,.01);s.kn.gain.setTargetAtTime(0,t+.05,.07)}s.blas=Math.max(0,(s.blas||0)-dt)}
  S(s.ge.frequency,Math.min(9000,o.v*(13+3*s.g)*2.1*dop));S(s.gg.gain,M.getriebe*(o.innen?.055:.010)*(.3+.7*L)*Math.min(1,o.v/40));
  // Nachbrennen im Schiebebetrieb
  if(L<.25&&r>.45&&Math.random()<dt*9*M.knall){s.kf.frequency.setTargetAtTime(260+Math.random()*420,t,.005);s.kn.gain.setTargetAtTime(.5+Math.random()*.7,t,.003);s.kn.gain.setTargetAtTime(0,t+.012,.028)}
  S(s.fern.frequency,o.innen?6500:Math.max(700,15000/(1+o.d/75)));S(s.laut.gain,M.laut*o.nah,.05);S(s.pan,o.pan,.05)}
 // Alle Wagen im Umkreis; die fünf lautesten bekommen eine Stimme
 lauf(dt,C,autos,lage={}){if(!this.an||this.x.state!=='running'||!(dt>0))return;const re=new THREE.Vector3(1,0,0).applyQuaternion(C.quaternion),sprung=!this.ohr||this.ohr.distanceTo(C.position)>Math.max(12,140*dt);this.ohr=(this.ohr||new THREE.Vector3()).copy(C.position);
  // Aus der Übersicht hört man wie durch ein Richtmikrofon, sonst wäre dort alles still
  const nah=lage.frei?d=>d<40?d:40+(d-40)*.05:d=>d,L=autos.filter(a=>a.pos&&!a.aus&&MOTOREN[a.motor]).map(a=>[nah(a.pos.distanceTo(C.position)),a]).sort((p,q)=>p[0]-q[0]).filter(q=>q[0]<620).slice(0,5),da=new Set(L.map(q=>q[1]));
  for(const [a,s] of this.stimmen)if(!da.has(a)||s.name!==a.motor){this.weg(s);this.stimmen.delete(a)}
  for(const [d,a] of L){let s=this.stimmen.get(a);if(!s){s=this.stimme(a.motor);s.v=a.v;this.stimmen.set(a,s)}const F=this.F[a.motor],b=Math.max(-30,Math.min(30,(a.v-s.v)/dt));s.v=a.v;s.b=(s.b??0)+(b-(s.b??0))*Math.min(1,dt*9);
   // Gas aus der Fahrphysik: Leistung für Beschleunigung und Luftwiderstand, gemessen an der Motorleistung
   const gas=lage.gas!=null&&a===lage.ich?lage.gas:Math.max(0,Math.min(1,((s.b+.35)*F.masse+F.luft*a.v*a.v)*a.v/(F.kw*1e3)*1.06)),innen=d<2.6;
   let vr=sprung||s.d==null?0:(s.d-d)/dt;s.d=d;s.vr=(s.vr||0)+(Math.max(-110,Math.min(110,vr))-(s.vr||0))*(sprung?1:Math.min(1,dt*14));
   const p=a.pos.clone().sub(C.position).normalize();this.setze(s,{dt,v:a.v,F,vmax:a.vmax||90,gas,innen,d,dop:343/(343-Math.min(200,s.vr)),nah:innen?.80:Math.min(1,Math.pow(11/(11+d),.95)*1.25),pan:innen?0:Math.max(-.85,Math.min(.85,p.dot(re)))})}
  this.schrauber(dt,C,autos);const t=this.x.currentTime,vorn=L[0]&&L[0][0]<2.6?L[0][1].v:0;this.phase+=dt;this.wind.p.frequency.setTargetAtTime(300+vorn*9,t,.2);this.wind.h.gain.setTargetAtTime(vorn?vorn*vorn*2.2e-5:.012,t,.2);
  const e=Math.hypot(Math.max(0,Math.abs(C.position.x)-300),C.position.y-14,C.position.z-300);this.volk.h.gain.setTargetAtTime((lage.rennen?.16:.07)/(1+(lage.frei?Math.min(e,120):e)/60)*(1+.35*Math.sin(this.phase*.7)*Math.sin(this.phase*.23)),t,.3)}
 // Schlagschrauber beim Reifenwechsel: schnelle Schläge, nur in der Nähe der Box zu hören
 schrauber(dt,C,autos){let e=1e9;for(const a of autos)if(a.hub>.05&&a.pos)e=Math.min(e,a.pos.distanceTo(C.position));if(!this.ss){if(e>150)return;const x=this.x,o=x.createOscillator(),f=x.createBiquadFilter(),g=x.createGain();o.type='sawtooth';o.frequency.value=38;f.type='bandpass';f.frequency.value=2100;f.Q.value=1.2;g.gain.value=0;o.connect(f);f.connect(g);g.connect(this.aus);o.start();this.ss={o,g,u:0}}
  const s=this.ss;s.u+=dt;const an=s.u%1.25<.55;s.o.frequency.setTargetAtTime(an?41+6*Math.sin(s.u*9):24,this.x.currentTime,.05);s.g.gain.setTargetAtTime(e<150&&an?.5*Math.min(1,9/(6+e)):0,this.x.currentTime,.02)}
 schalte(an){this.an=an;const t=this.x.currentTime;this.aus.gain.cancelScheduledValues(t);this.aus.gain.setTargetAtTime(an?1:0,t,.08);if(!an){for(const s of this.stimmen.values())this.weg(s);this.stimmen.clear()}}
}
