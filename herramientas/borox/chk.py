import json,numpy as np,subprocess
from shapely.geometry import Polygon,LineString,Point
from shapely import STRtree
D=json.load(open('borox.json'));t=D['terr']
js="const fs=require('fs'),s=fs.readFileSync('index.html','utf8'),i=s.indexOf('function terrDec'),f=new Function(s.slice(i,s.indexOf('return g}',i)+9)+';return terrDec')(),t=JSON.parse(fs.readFileSync('borox.json')).terr;console.time('dec');const g=f(t.s,t.n);console.timeEnd('dec');fs.writeFileSync('w/_dec.json',JSON.stringify(Array.from(g)))"
print(subprocess.run(['node','-e',js],capture_output=True,text=True))
g=np.array(json.load(open('w/_dec.json'))).reshape(433,433)*t['q']/100;m=np.load('w/malla.npz');print('descodifica igual',np.abs(g-m['F']).max(),'rango',g.min(),g.max())
# solape con TERR_F: x 354..1224, z 1194..1224
E=m['EF'];x0=(354+1224)//6;z0=(1194+1224)//6;print('solape',np.abs(E[z0:,x0:]-g[:409-z0,:409-x0]).max(),E[z0:,x0:].shape)
CU=m['CU'];h=lambda x,z:g[int(round((z-1194)/6)),int(round((x-354)/6))]
c=lambda x,z:CU[int(round((z+4500)/9000*256)),int(round((x+4500)/9000*256))]
for n,x,z in(('ayto',2204,3779),('ermita',2759,3752),('toros',2440,4350),('poligono',1450,2650),('empalme',643.6,1586.8)):print(n,round(h(x*.75,z*.75),1),end=' ')
a=np.array([abs(h(x,3786)-c(x,3786)) for x in range(354,2947,6)]);print('borde sur contra la lejana (vecino mas proximo)',a.max().round(2))
W=dict(secondary=11.5,tertiary=10,residential=8.2,unclassified=7.6,unknown=7.4,service=5.4,living_street=7.2)
P=[Polygon(np.array(b[2][0]).reshape(-1,2)).buffer(0) if b[2] else Polygon() for b in D['b']];T=STRtree(P);mal=0;tm=0
R=[LineString(np.array(r[2]).reshape(-1,2)).buffer(W[r[0]]/2-.8) for r in D['roads'] if r[0] in W]
from shapely.ops import unary_union
RU=unary_union(R)
from shapely.prepared import prep
pr=prep(RU);print('casas en calzada',[(i,round(p.intersection(RU).area)) for i,p in enumerate(P) if not p.is_empty and pr.intersects(p) and p.intersection(RU).area>3][:20])
A=np.array(D['arboles']).reshape(-1,3);print('arboles',len(A),'en calzada',sum(pr.contains(Point(x,z)) for x,z,_ in A),'en casa',sum(len(T.query(Point(x,z),'within')) for x,z,_ in A))
print('locales lejos de casa',[(s[0],round(min(P[T.nearest(Point(s[1],s[2]))].distance(Point(s[1],s[2])),99),1)) for s in D['shops'] if P[T.nearest(Point(s[1],s[2]))].distance(Point(s[1],s[2]))>4])
