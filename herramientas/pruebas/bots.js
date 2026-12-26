// banco de conduccion: bot que sigue la calzada + pruebas de maniobra
module.exports=async(p)=>{const r=await p.evaluate(()=>{const E=__esq,{P,cars,K,nodes,edges}=E;const out={};
const put=(c,x,z,a)=>{Object.assign(c,{x,z,a,vx:0,vz:0,dmg:0,drift:0,steer:0,yr:0,lat:0,pf:0,gear:1,sus:0,sv:0,air:0,vy:0,ok:null,inT:0,gl:undefined,vg:0,vgp:0});P.car=c;P.x=x;P.z=z};
const clr=()=>{for(const k in K)K[k]=(k=='sx'||k=='sy')?0:false};
const c=cars.find(c=>c.gti);P.car=c;
// quitar trafico para medir
const oth=cars.filter(o=>o!==c);cars.length=0;cars.push(c);for(const q of E.peds)q.hid=true;
// tramo recto mas largo
const len=e=>{let l=0;for(let i=0;i+3<e.pts.length;i+=2)l+=Math.hypot(e.pts[i+2]-e.pts[i],e.pts[i+3]-e.pts[i+1]);return l};
let best=null;for(const e of edges){if(e.w<8)continue;const n=e.pts.length,d=Math.hypot(e.pts[n-2]-e.pts[0],e.pts[n-1]-e.pts[1]);if(d/len(e)>.995&&(!best||d>best.d))best={e,d}}
const e=best.e,n=e.pts.length,a=Math.atan2(e.pts[n-1]-e.pts[1],e.pts[n-2]-e.pts[0]);out.recta=best.d|0;
const x0=e.pts[0]+Math.cos(a)*4,z0=e.pts[1]+Math.sin(a)*4;const dt=1/60;
const test=(name,fn)=>{clr();put(c,x0,z0,a);E.wanted=0;out[name]=fn()};
test('0-100/200m',()=>{K.up=true;let t=0,t100=0;while(t<12&&Math.hypot(c.x-x0,c.z-z0)<Math.min(best.d-10,400)){E.step(dt);t+=dt;if(!t100&&c.pf>27.8)t100=+t.toFixed(2)}return[t100,+t.toFixed(2),(c.pf*3.6)|0,'desv',+angle(c.a-a).toFixed(3)]});
function angle(d){return Math.atan2(Math.sin(d),Math.cos(d))}
for(const v of [8,14,22,32])for(const inpt of ['giro','giro+gas'])test(inpt+' '+(v*3.6|0),()=>{c.vx=Math.cos(a)*v;c.vz=Math.sin(a)*v;c.pf=v;K.sx=.6;K.up=inpt!='giro';let t=0,yaw=0,la=c.a,mx=0;while(t<1){E.step(dt);t+=dt;yaw+=angle(c.a-la);la=c.a;mx=Math.max(mx,Math.abs(c.lat))}return['rad/s',+yaw.toFixed(2),'lat',+mx.toFixed(1),'v',(Math.hypot(c.vx,c.vz)*3.6)|0,c.drift?'DERR':'']});
test('frenada 100-0',()=>{c.vx=Math.cos(a)*27.8;c.vz=Math.sin(a)*27.8;c.pf=27.8;K.down=true;let t=0;const X=c.x,Z=c.z;while(c.pf>.3&&t<8){E.step(dt);t+=dt}return[+t.toFixed(2),(Math.hypot(c.x-X,c.z-Z))|0]});
// ---- maniobras en una explanada llana (window.__pista, la pone instrumenta.py)
{const PI=Math.PI,md={};const gti=c.gti,car=c.car;const W=__zau.WX;W.set('sol',true);W.mode='fija';
const go=(k,v,pi)=>{window.__pista=pi||{};clr();c.gti=k==='golf'?gti:false;c.car=k==='golf'?car:k;c.eg=null;put(c,0,0,0);c.vx=v;c.pf=v;c.sf=1;c.lt=c.yr=c.dA=c.rec=c.kS=c.bk=c.thr=c.lk=c.fkG=c.fkT=c.cT=c.dl=c.cbT=c.ay=c.pitch=c.roll=c.vh=c.fu=0;c.cob=pi&&pi.cob?1:0;c.jt=null;c.dD=0;c.sq=null;c.ok=null;E.wanted=0};
const st=d=>{const n=Math.max(1,Math.ceil(d/.026));for(let i=0;i<n;i++)E.step(d/n)},sp=()=>Math.hypot(c.vx,c.vz),bt=()=>angle(c.a-Math.atan2(c.vz,c.vx));
const man=v=>{K.up=sp()<v;K.down=sp()>v+1.2};
// radio a una velocidad con el volante a tope
const radio=(k,v,s)=>{go(k,v);K.sx=s||1;let t=0,ya=0,d=0;while(t<3){man(v);const a0=c.a;st(dt);t+=dt;if(t>1){ya+=Math.abs(angle(c.a-a0));d+=sp()*dt}}return +(d/ya).toFixed(1)};
const fren=(k,v,pi,wet)=>{go(k,v,pi);W.wet=wet||0;K.down=true;let t=0,p=0;while(c.pf>.3&&t<9){st(dt);t+=dt;p=Math.min(p,c.pitch)}W.wet=0;return[+t.toFixed(2),+c.x.toFixed(1),'morro',+(p*57.3).toFixed(1)]};
// de recto a girar: ms hasta el 50 % y el 90 % del giro que acaba teniendo; y al soltar, ms hasta quedar recto
const resp=(k,v,s)=>{go(k,v);K.sx=s;const Y=[];let t=0;while(t<1){man(v);st(dt/2);t+=dt/2;Y.push(Math.abs(c.yr))}const f=Y.slice(-20).reduce((a,b)=>a+b)/20,T=q=>Math.round((Y.findIndex(y=>y>f*q)+1)*500/60);const a0=[T(.5),T(.9),+f.toFixed(2),'pico',+(Math.max(...Y)/f).toFixed(2)];K.sx=0;t=0;let mn=0;const s0=Math.sign(c.yr);let t9=0;while(t<1){man(v);st(dt/2);t+=dt/2;mn=Math.min(mn,c.yr*s0);if(!t9&&Math.abs(c.yr)<f*.1)t9=Math.round(t*1000)}return a0.concat(['soltar',t9,'pasada',+(mn/f).toFixed(2)])};
const lat=(k,v,s,pi,wet)=>{go(k,v,pi);W.wet=wet||0;K.sx=s;let t=0,m=0,y=0,r=0;while(t<1.6){man(v);const h0=Math.atan2(c.vz,c.vx);st(dt);t+=dt;if(t>.6){const w=Math.abs(angle(Math.atan2(c.vz,c.vx)-h0));m+=w*sp();y+=w;r=Math.max(r,Math.abs(c.roll))}}W.wet=0;return[+m.toFixed(1),+y.toFixed(2),'balanceo',+(r*57.3).toFixed(1),'v',sp()*3.6|0]};
// derrape: freno de mano medio segundo, se mantiene con gas y volante, se recoge soltando el volante
const derr=(k,hold,rel)=>{go(k,16);K.up=true;K.sx=.9;K.hb=true;let t=0;while(t<.5){st(dt);t+=dt}K.hb=false;let B=[],tr=0;t=0;while(t<2.5){const b=bt()*57.3;K.sx=hold==='bot'?Math.max(-1,Math.min(1,.2+(28-b)*.03)):hold;st(dt);t+=dt;B.push(b);if(c.drift)tr+=dt}const mx=Math.max(...B),fin=B[B.length-1];K.sx=rel;t=0;const a1=c.a;let t0=0,ov=0;while(t<2){st(dt);t+=dt;const b=bt()*57.3;if(!t0&&b<4){t0=+t.toFixed(2);K.sx=0}if(t0)ov=Math.min(ov,b)}return['mantiene s',+tr.toFixed(1),'max',mx|0,'final',fin|0,'km/h',sp()*3.6|0,'recoge s',t0,'latigazo',+ov.toFixed(0)]};
const KS=['golf','p208','berlingo','master','seat600'];
for(const k of KS)md['ficha '+k]=(()=>{go(k,0);K.up=true;let t=0,t5=0;while(t<25&&c.pf<27.8){st(dt);t+=dt;if(!t5&&c.pf>13.9)t5=+t.toFixed(1)}const a0=t>=25?0:+t.toFixed(1);return{'0-50':t5,'0-100':a0,'R25':radio(k,6.94),'R35':radio(k,9.7),'f50':fren(k,13.9),'f100':fren(k,27.8),lat80:lat(k,22,1)}})();
for(const [v,s]of[[8,.5],[14,.5],[22,.5],[32,.5]])md['respuesta '+(v*3.6|0)]=resp('golf',v,s);md['respuesta 600 50']=resp('seat600',14,.5);md['respuesta master 50']=resp('master',14,.5);
md['curva mando 50 km/h']=[.1,.2,.3,.5,.7,1].map(s=>lat('golf',14,s)[1]);md['curva mando 110']=[.1,.2,.3,.5,.7,1].map(s=>lat('golf',30,s)[1]);
for(const [n,pi,w]of[['asfalto',{},0],['mojado',{},1],['adoquin',{cob:1},0],['adoq.mojado',{cob:1},1],['tierra',{sf:0},0]])md['suelo '+n]={lat:lat('p208',16,1,pi,w)[0],f50:fren('p208',13.9,pi,w).slice(0,2)};
md['derrape golf .5']=derr('golf',.5,0);md['derrape golf 1']=derr('golf',1,-.5);md['derrape golf bot']=derr('golf','bot',0);md['derrape p208 bot']=derr('p208','bot',0);md['derrape 600 bot']=derr('seat600','bot',0);
// entrar pasado: volante a tope a 80 y frenando a fondo; angulo de zaga y si trompea
md['frenar girando 80']=(()=>{go('golf',22);K.down=true;K.sx=1;let t=0,b=0;while(t<1.2){st(dt);t+=dt;b=Math.max(b,Math.abs(bt()))}return['angulo',b*57.3|0,'giro',+c.a.toFixed(2)]})();
// pared: 12 y 35 grados a 50 km/h con gas; velocidad al segundo y si se engancha
const mur={col:(o,r)=>{const L=3;if(o.z+r<=L)return 0;o.z=L-r;if(o.vz>0){const h=o.vz;o.vz-=1.35*h;return h}return 0}};
for(const g of[8,20,40])md['pared '+g]=(()=>{go('golf',14,mur);const q=g*PI/180;c.a=q;c.vx=14*Math.cos(q);c.vz=14*Math.sin(q);c.z=0;K.up=true;let t=0,m=99;while(t<1.5){st(dt);t+=dt;m=Math.min(m,sp())}return['min',m*3.6|0,'final',sp()*3.6|0,'rumbo',c.a*57.3|0,'golpe',c.dmg|0]})();
// marcha atras y maniobra
md['atras 2 s']=(()=>{go('golf',0);K.down=true;let t=0;while(t<2){st(dt);t+=dt}return['km/h',-c.pf*3.6|0,'m',-c.x|0]})();
// la misma maniobra a 20, 30 y 60 imagenes por segundo
{const G=[];for(const f of[20,30,60,120]){go('golf',10);let L=0,mb=0;const n=Math.round(6.4*f);for(let i=0;i<n;i++){const t=(i+.01)/f;K.up=t<2||t>3.6;K.down=t>=2.6&&t<3.2;K.sx=t<1?0:t<2?.7:t<2.6?-.6:t<3.6?0:t<4.6?.9:t<5.2?-.3:0;K.hb=t>=3.8&&t<4.2;const x=c.x,z=c.z;st(1/f);L+=Math.hypot(c.x-x,c.z-z);mb=Math.max(mb,Math.abs(bt()))}G.push({f,x:c.x,z:c.z,a:c.a,L,mb,v:sp()})}const r=G[3];for(const q of G)md['fps '+q.f]=['pos %',+(Math.hypot(q.x-r.x,q.z-r.z)/r.L*100).toFixed(1),'rumbo',+(angle(q.a-r.a)*57.3).toFixed(1),'recorrido %',+((q.L/r.L-1)*100).toFixed(1),'max zaga',q.mb*57.3|0,'v',+(q.v*3.6).toFixed(0)]}
window.__pista=null;c.gti=gti;c.car=car;c.eg=null;c.sq=null;for(const k in md)out[k]=md[k]}
// bot en circuito por nodos aleatorios: atascos, golpes, entradas en edificios
for(const SD of [0,1,2,3,4,5]){let seed=SD*97+5;const rn=()=>(seed=seed*16807%2147483647)/2147483647;let hits=0,ins=0,stk=0,jump=0,km=0,worst=[],man=0;
const T0=performance.now();for(let run=0;run<42;run++){let ed=edges[Math.floor(rn()*edges.length)];if(ed.len<30||ed.w<6){run--;continue}clr();let from=ed.a,to=ed.b;put(c,(nodes[from].x+nodes[to].x)/2,(nodes[from].z+nodes[to].z)/2,0);{const i=(ed.pts.length>>2)*2;const j=Math.min(i,ed.pts.length-4);put(c,ed.pts[j],ed.pts[j+1],Math.atan2(ed.pts[j+3]-ed.pts[j+1],ed.pts[j+2]-ed.pts[j]))}
 let route=[];const add=()=>{const pts=[];const f=from===ed.a;for(let i=0;i<ed.pts.length;i+=2)pts.push([ed.pts[i],ed.pts[i+1]]);if(!f)pts.reverse();for(let i=1;i<pts.length;i++){const A=pts[i-1],B=pts[i],L=Math.hypot(B[0]-A[0],B[1]-A[1]),m=Math.ceil(L/4);for(let q=1;q<=m;q++)route.push([A[0]+(B[0]-A[0])*q/m,A[1]+(B[1]-A[1])*q/m])}const N=nodes[to].adj.filter(o=>o.e!==ed);if(!N.length)return 0;const o=N[Math.floor(rn()*N.length)];ed=o.e;from=to;to=o.dir>0?ed.b:ed.a;return 1};
 add();let bi=0,bd=1e9;route.forEach((q,i)=>{const d=Math.hypot(q[0]-c.x,q[1]-c.z);if(d<bd){bd=d;bi=i}});route=route.slice(bi+1);let st=0,ma=0,sa=0,mt=0;// atascado: marcha atrás con el volante al revés, como haría cualquiera
 for(let i=0;i<60*40;i++){while(route.length<8&&add());while(route.length>1&&Math.hypot(route[0][0]-c.x,route[0][1]-c.z)<4)route.shift();const sp=Math.hypot(c.vx,c.vz),k=Math.min(route.length-1,1+Math.floor(sp*.12)),q=route[k];if(!q||route.length<2)break;const d=angle(Math.atan2(q[1]-c.z,q[0]-c.x)-c.a);const q2=route[Math.min(route.length-1,k+4)],d2=Math.abs(angle(Math.atan2(q2[1]-c.z,q2[0]-c.x)-c.a));K.sx=Math.max(-1,Math.min(1,d*2.2-(c.yr||0)*.12));let dm3=d2;for(let j=k+1;j<Math.min(route.length-1,k+7);j++)dm3=Math.max(dm3,Math.abs(angle(Math.atan2(route[j+1][1]-route[j][1],route[j+1][0]-route[j][0])-c.a)));const vt=dm3>1?4.5:dm3>.6?6.5:dm3>.3?10:16;/* sin ayudas frena antes de la esquina, como una persona */K.up=sp<vt;K.down=sp>vt+3;if(ma>0){ma-=dt;K.up=false;K.down=true;K.sx=-sa}else if(sp<.6&&(mt+=dt)>.5){mt=0;ma=1.4;sa=d>0?1:-1;man++}else if(sp>2)mt=0;const ox=c.x,oz=c.z,dm=c.dmg;E.step(dt);const mv=Math.hypot(c.x-ox,c.z-oz);km+=mv/1000;if(mv>sp*dt+.6){jump++}if(c.dmg>dm){hits++;c.dmg=0}if(E.insideB(c.x,c.z))ins++;if(sp<.6){st+=dt;if(st>2.5){stk++;worst.push([c.x|0,c.z|0]);break}}else st=0}}
out[SD]={km:+km.toFixed(2),hits,"golpes/km":+(hits/km).toFixed(2),ins,stk,jump,'marcha atrás':man,worst,ms:performance.now()-T0|0};}return out});
for(const k in r)console.log(k,JSON.stringify(r[k]))}
