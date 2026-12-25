// clientes y camareros de los bares: ninguno en la calzada ni dentro de una casa
module.exports=async p=>{p.on('pageerror',e=>console.log('ERR',e.message));console.log(await p.evaluate(()=>{const E=__esq,{P,peds,edges,step}=E,B=window.__bars,o=[];
const seg=(x,z,e)=>{let m=1e9;const q=e.pts;for(let i=2;i<q.length;i+=2){const dx=q[i]-q[i-2],dz=q[i+1]-q[i-1],u=Math.max(0,Math.min(1,((x-q[i-2])*dx+(z-q[i-1])*dz)/(dx*dx+dz*dz||1)));m=Math.min(m,Math.hypot(x-q[i-2]-dx*u,z-q[i-1]-dz*u))}return m};
let v=0,bad=0,oc=0;for(const [bx,bz] of B){P.x=bx;P.z=bz+90;for(let i=0;i<60;i++)step(1/20);P.x=bx;P.z=bz;for(let i=0;i<20;i++)step(1/20);let n=0;
for(const q of peds){if(!q.bar||Math.hypot(q.x-bx,q.z-bz)>7)continue;if(q.nob){oc++;continue}v++;for(const e of edges)if(seg(q.x,q.z,e)<e.w/2-.05){bad++;o.push([q.x|0,q.z|0,(e.w/2-seg(q.x,q.z,e)).toFixed(1)].join(','));break}}}
return 'bares '+B.length+' clientes '+v+' en calzada '+bad+' sin sitio (ocultos) '+oc+' | '+o.slice(0,12).join(' ')}))}
