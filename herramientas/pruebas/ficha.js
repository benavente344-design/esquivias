// ficha de cada coche: medidas de manejo en la explanada llana
module.exports=async p=>{const r=await p.evaluate(()=>{const E=__esq,{P,cars,K}=E,W=__zau.WX,PI=Math.PI,dt=1/60;W.set('sol',true);W.mode='fija';const an=d=>Math.atan2(Math.sin(d),Math.cos(d));
const c=cars.find(c=>c.gti),gti=c.gti,car=c.car;cars.length=0;cars.push(c);const tx=E.npcs;const o={};
const go=(k,v,pi,w)=>{window.__pista=pi||{};for(const q in K)K[q]=(q=='sx'||q=='sy')?0:false;c.gti=k==='golf'?gti:false;c.car=k==='golf'?car:k;c.eg=null;c.sq=null;c.ok=null;c.jt=null;Object.assign(c,{x:0,z:0,a:0,vx:v,vz:0,dmg:0,drift:0,steer:0,yr:0,lat:0,pf:v,air:0,vy:0,inT:0,sf:pi&&pi.sf===0?.58:1,lt:0,dA:0,rec:0,kS:0,bk:0,thr:0,lk:0,fkG:0,fkT:0,cT:0,dl:0,cbT:0,ay:0,pitch:0,roll:0,vh:0,fu:0,cob:0,dD:0,bo:0,boP:0,sv:0});P.car=c;P.x=P.z=0;E.wanted=0;W.wet=w||0};
const st=()=>{E.step(dt)},sp=()=>Math.hypot(c.vx,c.vz),man=v=>{K.up=sp()<v;K.down=sp()>v+1.2};
const curva=(k,v,s,pi,w)=>{go(k,v,pi,w);K.sx=s;let t=0,ya=0,d=0,rl=0,us=0;while(t<2.6){man(v);const h=Math.atan2(c.vz,c.vx);st();t+=dt;if(t>1.2){ya+=Math.abs(an(Math.atan2(c.vz,c.vx)-h));d+=sp()*dt;rl=Math.max(rl,Math.abs(c.roll))}}const R=d/ya,V=d/(t-1.2);return[+R.toFixed(1),+(V*V/R/9.8).toFixed(2),+(rl*57.3).toFixed(1),+(V*3.6).toFixed(0)]};
const fren=(k,v,pi,w)=>{go(k,v,pi,w);let t=0;K.down=true;while(c.pf>.3&&t<12){st();t+=dt}return +Math.hypot(c.x,c.z).toFixed(1)};
const V=('golf,leon,focus,megane,c4,p208,ibiza,clio,sandero,berlingo,kangoo,transporter,master,seat600').split(',');
for(const k of V){const m={};go(k,0);K.up=true;let t=0;while(t<45&&!m.t100){st();t+=dt;if(!m.t50&&c.pf>13.89)m.t50=+t.toFixed(1);if(c.pf>27.78)m.t100=+t.toFixed(1);if(t>44)m.vm=c.pf*3.6|0}
m.f100=fren(k,27.8);m.f50=fren(k,13.9);m.fmoj=fren(k,27.8,{},1);m.ftie=fren(k,13.9,{sf:0});m.Rmin=curva(k,4,1)[0];m.g50=curva(k,13.9,1);m.g80=curva(k,22.2,1);m.g110=curva(k,30.5,1);m.moj80=curva(k,22.2,1,{},1)[1];m.tie50=curva(k,13.9,1,{sf:0})[1];
// respuesta: tiempo al 60 % y 90 %, y sobrepaso, con medio mando de golpe a 50 y 110
for(const v of[8,14,30]){go(k,v);K.sx=.5;const Y=[];t=0;while(t<1.1){man(v);st();t+=dt;Y.push(Math.abs(c.yr))}const f=Y.slice(-15).reduce((a,b)=>a+b)/15;m['r'+(v*3.6|0)]=[Math.round((Y.findIndex(y=>y>f*.6)+1)*16.7),Math.round((Y.findIndex(y=>y>f*.9)+1)*16.7),+f.toFixed(2),+(Math.max(...Y)/f).toFixed(2)]}
// levantar el pie y retencion 100->80
go(k,27.8);t=0;while(c.pf>22.2&&t<20){st();t+=dt}m.ret=+t.toFixed(1);o[k]=m}
window.__pista=null;return o});for(const k in r)console.log(k,JSON.stringify(r[k]).replace(/"/g,''))}
