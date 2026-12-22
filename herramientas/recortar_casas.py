"""Recorta en data.json las plantas de las casas que pisan la calzada. Uso: recortar_casas.py entrada.json salida.json
Necesita shapely. WID debe coincidir con el de index.html. Los índices de los edificios no cambian: el juego usa algunos."""
import json,sys
from shapely.geometry import Polygon,LineString,MultiPolygon,Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
D=json.load(open(sys.argv[1]))
WID={'secondary':11.5,'tertiary':10,'residential':8.2,'unclassified':7.6,'unknown':7.4,'service':5.4,'pedestrian':6.5,'living_street':7.2};DRV=set(WID)
R=[]
for c,n,p in D['roads']:
    if c in DRV and len(p)>=4:R.append(LineString(list(zip(p[::2],p[1::2]))).buffer((WID[c]/2+.4 if WID[c]>=10 else 3.2 if WID[c]>=7 else 2.6),cap_style=1,join_style=1,quad_segs=2))
T=STRtree(R);ch=0;drop=[];loss=[]
for i,b in enumerate(D['b']):
    r=b[2][0]
    if len(r)<8:continue
    P=Polygon(list(zip(r[::2],r[1::2])))
    if not P.is_valid:P=P.buffer(0)
    if P.is_empty:continue
    S=[R[k] for k in T.query(P) if R[k].intersects(P)]
    if not S:continue
    a=P.area;Q=P.difference(unary_union(S))
    if a-Q.area<.05:continue
    if isinstance(Q,MultiPolygon) or Q.geom_type!='Polygon':
        L=[g for g in getattr(Q,'geoms',[]) if g.geom_type=='Polygon'];Q=max(L,key=lambda g:g.area) if L else Polygon()
    # quita puntas finas
    if not Q.is_empty:
        Q=Q.buffer(0);Q2=Q.buffer(-.9,join_style=2).buffer(.9,join_style=2)
        try:Q2=Q2.intersection(Q)
        except Exception:Q2=Q2.buffer(-.01).buffer(0)
        if Q2.geom_type!='Polygon':
            L=[g for g in getattr(Q2,'geoms',[]) if g.geom_type=='Polygon'];Q2=max(L,key=lambda g:g.area) if L else Polygon()
        Q=Q2.simplify(.12)
    loss.append((round(1-(Q.area if not Q.is_empty else 0)/a,2),i,round(a)));ch+=1
    if Q.is_empty or Q.area<26 and Q.area<a*.97 or Q.area<a*.25:drop.append((i,round(a),b[:2],[round(r[0]),round(r[1])]));b[2]=[[r[0],r[1]]*4];continue
    o=[round(v,1) for xy in Q.exterior.coords for v in xy]
    holes=[h for h in b[2][1:] if Polygon(list(zip(h[::2],h[1::2]))).within(Q)]
    b[2]=[o]+holes
loss.sort(reverse=True)
print('cambiadas',ch,'quitadas',len(drop),drop[:50]);print('perdida >30%:',sum(l[0]>.3 for l in loss),loss[len(drop):len(drop)+25])
json.dump(D,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
