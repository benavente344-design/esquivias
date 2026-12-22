"""Pasa el mapa de tamaño real a escala de juego. Uso: escalar_mapa.py real.json salida.json [escala]
Todo se acerca al origen (la escala queda en D.k), pero las calles conservan su ancho en el juego. Las zonas de ZON (gasolineras y hotel) mantienen su tamaño real y su distancia a la calle: van en D.z como [x, z, radio, dx, dz] y index.html las aplica con WP(x,z).
Las casas que quedan encima de una calzada o de una zona se recortan. Los índices de los edificios no cambian. Necesita shapely.
Entrada: siempre herramientas/mapa_real.json (tamaño real); no volver a pasar sobre un mapa ya escalado."""
import json,sys,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
D=json.load(open(sys.argv[1]));K=float(sys.argv[3]) if len(sys.argv)>3 else .75
assert 'k' not in D,'el mapa de entrada ya está escalado'
WID={'secondary':11.5,'tertiary':10,'residential':8.2,'unclassified':7.6,'unknown':7.4,'service':5.4,'pedestrian':6.5,'living_street':7.2}
# centro real, radio, edificios que conservan su tamaño, huella que debe quedar libre [giro, medio ancho, v0, v1]
ZON=[((-539.5,573.5),24,[],(.611,14.6,-12,18.6)),((-215,-460.5),20,[],(2.443,11.6,-12,10.6)),((432.8,597.65),44,[1365],None)]
real=[(c,LineString(list(zip(p[::2],p[1::2])))) for c,n,p,*_ in D['roads'] if c in WID and len(p)>=4]
poly=lambda r:Polygon(list(zip(r[::2],r[1::2]))).buffer(0)
Z=[];keep={};free=[]
for (x,z),r,bs,hu in ZON:
    P=Point(x,z);c,l=min(real,key=lambda q:q[1].distance(P)-WID[q[0]]/2);q=l.interpolate(l.project(P));dx,dz=(K-1)*q.x,(K-1)*q.y
    Z.append([x,z,r,round(dx,2),round(dz,2)])
    for i in bs:keep[i]=(dx,dz)
    if hu:
        a,w,v0,v1=hu;co,si=math.cos(a),math.sin(a);X,Y=x+dx,z+dz
        free.append(Polygon([(X+co*v+si*u,Y+si*v-co*u) for u,v in((-w,v0),(w,v0),(w,v1),(-w,v1))]))
print('zonas',Z,'conservan tamaño',keep)
def mv(p,d=None):return [round(v*K,2) for v in p] if d is None else [round(v+d[i%2],2) for i,v in enumerate(p)]
for q in D['roads']:q[2]=mv(q[2])
for q in D['land']:q[1]=[mv(r) for r in q[1]]
def pt(x,z):
    for a,b,r,dx,dz in Z:
        if math.hypot(x-a,z-b)<r:return round(x+dx,2),round(z+dz,2)
    return round(x*K,2),round(z*K,2)
for q in D['pois']+D['shops']:q[1],q[2]=pt(q[1],q[2])
for i,b in enumerate(D['b']):b[2]=[mv(r,keep.get(i)) for r in b[2]]
R=[LineString(list(zip(p[::2],p[1::2]))).buffer((WID[c]/2+.4 if WID[c]>=10 else 3.2 if WID[c]>=7 else 2.6),cap_style=1,join_style=1,quad_segs=2) for c,n,p,*_ in D['roads'] if c in WID and len(p)>=4]
for i in keep:free.append(poly(D['b'][i][2][0]).buffer(1.2,join_style=2))
for f in free:
    a=sum(f.intersection(r).area for r in R)
    if a>1:print('OJO zona pisa calzada',round(a),[round(v) for v in f.centroid.coords[0]])
R+=free;T=STRtree(R);ch=0;drop=[];loss=[]
for i,b in enumerate(D['b']):
    r=b[2][0]
    if len(r)<8 or i in keep:continue
    P=poly(r)
    if P.is_empty:continue
    S=[R[k] for k in T.query(P) if R[k].intersects(P)]
    if not S:continue
    a=P.area;Q=P.difference(unary_union(S))
    if a-Q.area<.05:continue
    big=lambda G:G if G.geom_type=='Polygon' else max([g for g in getattr(G,'geoms',[]) if g.geom_type=='Polygon'],key=lambda g:g.area,default=Polygon())
    Q=big(Q)
    if not Q.is_empty:
        Q2=Q.buffer(-.8,join_style=2).buffer(.8,join_style=2);Q=big(big(Q2.intersection(Q)).simplify(.12))
    ch+=1;f=1-Q.area/a;loss.append((round(f,2),i,round(a)))
    if Q.is_empty or Q.area<14 and Q.area<a*.97 or Q.area<a*.25:drop.append(i);b[2]=[[r[0],r[1]]*4];continue
    b[2]=[[round(v,2) for xy in Q.exterior.coords for v in xy]]+[h for h in b[2][1:] if poly(h).within(Q)]
loss.sort(reverse=True)
D['k']=K;D['z']=Z
print('recortadas',ch,'quitadas',len(drop),'pérdida media %.2f'%(sum(l[0] for l in loss)/max(1,ch)),loss[len(drop):len(drop)+12])
json.dump(D,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
