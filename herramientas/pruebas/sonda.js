// misma maniobra a varios fps con el troceo real del juego, y coches a 200 km/h contra edificios
module.exports=async p=>{const r=await p.evaluate(()=>{const E=__esq,{P,cars,K}=E,W=__zau.WX;W.set('sol',true);W.mode='fija';const c=cars.find(c=>c.gti);cars.length=0;cars.push(c);const o={};
const go=(x,z,a,v)=>{for(const q in K)K[q]=(q=='sx'||q=='sy')?0:false;Object.assign(c,{x,z,a,vx:v*Math.cos(a),vz:v*Math.sin(a),dmg:0,drift:0,steer:0,yr:0,lat:0,pf:v,air:0,vy:0,inT:0,sf:1,lt:0,dA:0,rec:0,kS:0,bk:0,thr:0,lk:0,fkG:0,fkT:0,cT:0,dl:0,ay:0,pitch:0,roll:0,vh:0,fu:0,dD:0,bo:0,sv:0,eg:null,sq:null,ok:null,jt:null});P.car=c;P.x=x;P.z=z;E.wanted=0};
const fr=d=>{const n=Math.max(1,Math.ceil(d/.026));for(let i=0;i<n;i++)E.step(d/n)},sp=()=>Math.hypot(c.vx,c.vz),q=(x,n=2)=>+x.toFixed(n);
for(const f of[18,25,30,38,45,60,120]){window.__pista={};const d=1/f,m={};
go(0,0,0,0);K.up=true;let t=0,v0=0;while(t<20&&sp()<27.78){v0=sp();fr(d);t+=d}m.t100=q(t-d*(sp()-27.78)/(sp()-v0));
go(0,0,0,27.78);K.down=true;t=0;while(sp()>.3&&t<9){fr(d);t+=d}m.f100=q(c.x,1);
for(const[n,v,s]of[['g50',14,.6],['g90',25,.6],['aprox',14,1]]){go(0,0,0,v);K.sx=s;for(let i=0;i<f;i++)fr(d);m[n]=[q(Math.atan2(c.vz,c.vx)*57.3,1),q(c.x,1),q(c.z,1)]}
go(0,0,0,22);for(let i=0;i<4*f;i++){K.sx=((i/f)|0)%2?-.5:.5;K.up=true;fr(d)}m.eses=[q(c.a*57.3,1),q(c.x,1),q(c.z,1)];o['fps '+f]=m}
window.__pista=null;return o});for(const k in r)console.log(k,JSON.stringify(r[k]).replace(/"/g,''));
const u=await p.evaluate(()=>{const E=__esq;return{claves:Object.keys(E).join(' ').slice(0,900),ib:typeof E.insideB,pista:typeof window.__pista}});console.log(JSON.stringify(u))}
