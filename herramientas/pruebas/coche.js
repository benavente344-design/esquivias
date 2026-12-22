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
// bot en circuito por nodos aleatorios: atascos, golpes, entradas en edificios
let seed=5;const rn=()=>(seed=seed*16807%2147483647)/2147483647;let hits=0,ins=0,stk=0,jump=0,km=0,worst=[];
const T0=performance.now();for(let run=0;run<14;run++){let ed=edges[Math.floor(rn()*edges.length)];if(ed.len<30||ed.w<6){run--;continue}clr();let from=ed.a,to=ed.b;put(c,(nodes[from].x+nodes[to].x)/2,(nodes[from].z+nodes[to].z)/2,0);{const i=(ed.pts.length>>2)*2;const j=Math.min(i,ed.pts.length-4);put(c,ed.pts[j],ed.pts[j+1],Math.atan2(ed.pts[j+3]-ed.pts[j+1],ed.pts[j+2]-ed.pts[j]))}
 let route=[];const add=()=>{const pts=[];const f=from===ed.a;for(let i=0;i<ed.pts.length;i+=2)pts.push([ed.pts[i],ed.pts[i+1]]);if(!f)pts.reverse();for(let i=1;i<pts.length;i++){const A=pts[i-1],B=pts[i],L=Math.hypot(B[0]-A[0],B[1]-A[1]),m=Math.ceil(L/4);for(let q=1;q<=m;q++)route.push([A[0]+(B[0]-A[0])*q/m,A[1]+(B[1]-A[1])*q/m])}const N=nodes[to].adj.filter(o=>o.e!==ed);if(!N.length)return 0;const o=N[Math.floor(rn()*N.length)];ed=o.e;from=to;to=o.dir>0?ed.b:ed.a;return 1};
 add();let bi=0,bd=1e9;route.forEach((q,i)=>{const d=Math.hypot(q[0]-c.x,q[1]-c.z);if(d<bd){bd=d;bi=i}});route=route.slice(bi+1);let st=0;
 for(let i=0;i<60*40;i++){while(route.length<8&&add());while(route.length>1&&Math.hypot(route[0][0]-c.x,route[0][1]-c.z)<4)route.shift();const sp=Math.hypot(c.vx,c.vz),k=Math.min(route.length-1,1+Math.floor(sp*.12)),q=route[k];if(!q||route.length<2)break;const d=angle(Math.atan2(q[1]-c.z,q[0]-c.x)-c.a);const q2=route[Math.min(route.length-1,k+4)],d2=Math.abs(angle(Math.atan2(q2[1]-c.z,q2[0]-c.x)-c.a));K.sx=Math.max(-1,Math.min(1,d*2.2));const vt=d2>.7?7:d2>.35?12:19;K.up=sp<vt;K.down=sp>vt+3;const ox=c.x,oz=c.z,dm=c.dmg;E.step(dt);const mv=Math.hypot(c.x-ox,c.z-oz);km+=mv/1000;if(mv>sp*dt+.6){jump++}if(c.dmg>dm){hits++;c.dmg=0}if(E.insideB(c.x,c.z))ins++;if(sp<.6){st+=dt;if(st>2.5){stk++;worst.push([c.x|0,c.z|0]);break}}else st=0}}
out.bot={km:+km.toFixed(2),hits,ins,stk,jump,worst,ms:performance.now()-T0|0};return out});
for(const k in r)console.log(k,JSON.stringify(r[k]))}
