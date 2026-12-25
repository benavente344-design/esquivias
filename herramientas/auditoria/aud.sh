#!/bin/bash
# aud.sh CARPETA SALIDA.json : altura dibujada en las celdas del LiDAR
cd /tmp/esq/alturas; H=/home/user/esquivias/herramientas; python3 $H/pruebas/instrumenta.py $1 w/ia >/dev/null
python3 - <<'P'
p='/tmp/esq/alturas/w/ia/index.html';s=open(p).read();a='const hh=bldg(b);';assert s.count(a)==1
s=s.replace(a,'const __n=[RP,FP,cPos].map(q=>q.length);const hh=bldg(b);__AU(bi,[RP,FP,cPos],__n,hh);')
f='''<script>window.__LZ=%s;window.__AUD=[];window.__AU=(bi,A,n0,h)=>{const L=__LZ[bi],m=L.length/3,y=new Float32Array(m);let rm=0;A.forEach((q,t)=>{const d=q.a||q;for(let i=n0[t];i<q.length;i+=9){const a=d[i],b=d[i+2],c=d[i+3],e=d[i+5],f=d[i+6],g=d[i+8],ya=d[i+1],yb=d[i+4],yc=d[i+7],T=(e-g)*(a-f)+(f-c)*(b-g);if(t<2)rm=Math.max(rm,ya,yb,yc);if(Math.abs(T)<1e-3)continue;for(let k=0;k<m;k++){const x=L[k*3],z=L[k*3+1],u=((e-g)*(x-f)+(f-c)*(z-g))/T,v=((g-b)*(x-f)+(a-f)*(z-g))/T;if(u<-1e-6||v<-1e-6||u+v>1.000001)continue;y[k]=Math.max(y[k],u*ya+v*yb+(1-u-v)*yc)}}});const s=[...y].map(v=>+v.toFixed(2));__AUD[bi]=[h?+h.toFixed(2):0,+rm.toFixed(2),s]}</script>'''%open('/tmp/esq/alturas/w/celdas.json').read()
i=s.index('<script>');open(p,'w').write(s[:i]+f+s[i:])
P
cat > w/aud.js <<'P'
module.exports=async(p,{fs})=>{fs.writeFileSync(process.env.OUT,JSON.stringify(await p.evaluate(()=>__AUD)))}
P
OUT=$PWD/w/$2 node $H/pruebas/nav.js w/ia w/aud.js 2>&1 | tail -5 | cut -c1-400 ; ls -la w/$2
