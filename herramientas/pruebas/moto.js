module.exports=async(p)=>{const r=await p.evaluate(()=>{const E=__esq,{P,cars,K,peds}=E,o={},dt=1/60;const run=n=>{for(let i=0;i<n;i++)E.step(dt)};const clr=()=>{for(const k in K)K[k]=(k=='sx'||k=='sy')?0:false};
const key=c=>dispatchEvent(new KeyboardEvent('keydown',{code:c}))+dispatchEvent(new KeyboardEvent('keyup',{code:c}));
o.motos={npc:cars.filter(c=>c.moto&&c.type=='npc').length,free:cars.filter(c=>c.moto&&c.type=='free').map(c=>c.car)};
const m=cars.find(c=>c.own);o.own=!!m;o.distInicio=+Math.hypot(m.x-P.x,m.z-P.z).toFixed(1);
P.x=m.x-Math.sin(m.a)*1.2;P.z=m.z+Math.cos(m.a)*1.2;key('KeyE');o.subir=P.car===m;
const a0=m.a;K.up=true;let t=0;const X=m.x,Z=m.z;run(90);o.vel90=(m.pf*3.6)|0;K.sx=.7;let ml=0;for(let i=0;i<30;i++){E.step(dt)}o.yr=+(m.yr||0).toFixed(2);clr();o.trasGiro=P.car===m;
// velocidad punta en recta
let best=null;for(const e of E.edges){if(e.w<8)continue;const n=e.pts.length,d=Math.hypot(e.pts[n-2]-e.pts[0],e.pts[n-1]-e.pts[1]);if(d/e.len>.995&&(!best||d>best.d))best={e,d}}const q=best.e.pts,n=q.length,al=Math.atan2(q[n-1]-q[1],q[n-2]-q[0]);
const pos=(c,s,v)=>Object.assign(c,{x:q[0]+Math.cos(al)*s,z:q[1]+Math.sin(al)*s,a:al,vx:Math.cos(al)*v,vz:Math.sin(al)*v,pf:v,dmg:0,yr:0,steer:0,ok:null,gl:undefined});
// la recta se despeja cada paso: antes un coche del tráfico parado 8 m delante la frenaba y salían 5-9 s
const estor=cars.filter(c=>c!==m&&!(c.moto&&c.type==='npc')),motosN=cars.filter(c=>c!==m&&c.moto&&c.type==='npc');cars.length=0;cars.push(m);const oc=peds.filter(p=>!p.hid);oc.forEach(p=>{p.hid=true});
pos(m,5,0);P.car=m;K.up=true;t=0;while(m.pf<27.8&&t<9){for(let i=cars.length;i--;)if(cars[i]!==m)cars.splice(i,1);E.step(dt);t+=dt}
cars.push(...estor,...motosN);oc.forEach(p=>{p.hid=false});o['moto 0-100']=+t.toFixed(2);clr();
// caida contra un coche
if(P.car!==m){P.car=m}pos(m,40,16);const w=cars.find(c=>c.type=='free'&&!c.moto&&!c.gti);Object.assign(w,{x:q[0]+Math.cos(al)*55,z:q[1]+Math.sin(al)*55,a:al+1.57,vx:0,vz:0});run(60);o.caida=[P.car===null,+(P.fall||0).toFixed(2)];run(120);o.levanta=!(P.fall>0);
// tirar a un motorista
const nm=cars.find(c=>c.moto&&c.type=='npc');const g=cars.find(c=>c.gti);E.wanted=0;P.car=g;pos(g,100,0);const ne=nm.e;const np=nm;g.x=np.x-Math.cos(np.a)*6;g.z=np.z-Math.sin(np.a)*6;g.a=np.a;g.vx=Math.cos(np.a)*24;g.vz=Math.sin(np.a)*24;g.pf=24;const pn=peds.length;K.up=true;run(40);clr();o.motorista=[nm.type,peds.length-pn,E.wanted];
// grua del golf
E.wanted=0;P.car=null;g.dmg=100;P.x=g.x+20;P.z=g.z+3;for(let i=0;i<60*70&&g.dmg;i++)E.step(dt);o.grua=[g.dmg,+Math.hypot(g.x-P.x,g.z-P.z).toFixed(0),E.insideB(g.x,g.z)];
// atropello al jugador a pie y pausa de marcha atras
P.car=g;pos(g,30,8);K.down=true;let st=0;for(let i=0;i<60;i++){E.step(dt);if(Math.abs(g.pf)<.05)st+=dt}o.paradaAntesMarchaAtras=+st.toFixed(2);clr();
// pasar por inicio de mision en taxi/carrera/persecucion no la activa
P.car=g;E.wanted=2;const pm=E.POI['Ayuntamiento'];g.x=pm.x;g.z=pm.z;g.vx=g.vz=0;run(5);o.misionPersec=!!E.mission;E.wanted=0;run(3);o.mision=!!E.mission;return o});for(const k in r)console.log(k,JSON.stringify(r[k]))}
