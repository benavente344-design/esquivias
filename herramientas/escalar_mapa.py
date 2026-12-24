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
# naves: si en la realidad hay retranqueo o acera delante, no se quedan pegadas al asfalto al encoger el mapa
EJ=[(LineString(list(zip(p[::2],p[1::2]))),WID[c]) for c,n,p,*_ in D['roads'] if c in WID and len(p)>=4];TE=STRtree([e[0] for e in EJ]);retr=0
def nave(P):
    S=[]
    for k in TE.query(P.buffer(8)):
        l,w=EJ[k];d=l.distance(P)
        if d>.5:
            g=d/K-(2.6 if w<8 else 3 if w<10 else 3.4)# hueco real entre el borde de la calzada y la fachada: se respeta hasta 2 m, y nunca menos de 1,1
            r=w/2+min(2,max(1.1,g))
            if g>.5 and r>d+.05:S.append(l.buffer(r,cap_style=1,join_style=1,quad_segs=2))
    return S
R+=free;T=STRtree(R);ch=0;drop=[];loss=[]
for i,b in enumerate(D['b']):
    r=b[2][0]
    if len(r)<8 or i in keep:continue
    P=poly(r)
    if P.is_empty:continue
    S=[R[k] for k in T.query(P) if R[k].intersects(P)]
    if b[1]=='industrial':
        X=nave(P)
        if X and P.difference(unary_union(X+S)).area>.6*P.area:S+=X;retr+=1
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
# casetas sueltas que al encoger el mapa quedarían plantadas en la acera o la calzada: fuera
PP=[poly(b[2][0]) if len(b[2][0])>=8 else Polygon() for b in D['b']];TP=STRtree(PP);AX=[LineString(list(zip(p[::2],p[1::2]))).buffer(WID[c]/2+1.3) for c,n,p,*_ in D['roads'] if c in WID and len(p)>=4];TA=STRtree(AX);cs=0
for i,p in enumerate(PP):
    if 1<p.area<16 and D['b'][i][1] in('','house') and any(AX[k].intersection(p).area>.12*p.area for k in TA.query(p)) and not any(j!=i and PP[j].area>1 and PP[j].distance(p)<.4 for j in TP.query(p.buffer(.4))):
        r=D['b'][i][2][0];D['b'][i][2]=[[r[0],r[1]]*4];cs+=1
print('casetas en la acera quitadas',cs,'naves retranqueadas',retr)
loss.sort(reverse=True)
D['k']=K;D['z']=Z
# D.ac y D.ah (contornos en decímetros): pavimento que falta entre la acera de 1,7 m y las fachadas; ac baldosa ante viviendas, ah hormigón ante naves.
# Huecos de menos de 6 m: siempre. De 6 a 12,5 m (y toda la nave): cada tramo de fachada que ve la acera de frente, salvo donde la foto da hierba (D.hierba, solo en el mapa real); ahí queda un paso de 1,8 m pegado a la puerta. Sin parques ni plazas
hb=D.pop('hierba',None)
try:
    import numpy as np,base64,zlib,shapely
    HM=np.unpackbits(np.frombuffer(zlib.decompress(base64.b64decode(hb['z'])),np.uint8))[:hb['n']**2].reshape(hb['n'],-1).astype(bool) if hb else None
    def hierba(X,Z):
        if HM is None:return np.zeros(len(X),bool)
        n,c=hb['n'],hb['c'];return HM[((Z/K+n*c/2)//c).astype(int).clip(0,n-1),((X/K+n*c/2)//c).astype(int).clip(0,n-1)]
    CZ=unary_union([LineString(list(zip(p[::2],p[1::2]))).buffer(WID[c]/2+1.7,cap_style=2,quad_segs=3) for c,n,p,*_ in D['roads'] if c in WID and len(p)>=4])
    PG=[(i,poly(b[2][0])) for i,b in enumerate(D['b']) if len(b[2][0])>=8];PG=[(i,p) for i,p in PG if p.area>1];ind=lambda i:D['b'][i][1]=='industrial'
    BU=unary_union([p for i,p in PG if not ind(i)]);BI=unary_union([p for i,p in PG if ind(i)]);BT=unary_union([BU,BI])
    UR=BT.buffer(20,quad_segs=2);S=CZ.intersection(UR);SU=CZ.intersection(BU.buffer(20,quad_segs=2))
    NO=unary_union([poly(r[0]) for c,r in D['land'] if c in('park','playground','pitch','plaza','pedestrian','cemetery','stadium')]+free+[LineString(list(zip(p[::2],p[1::2]))).buffer(1.4) for c,n,p,*_ in D['roads'] if c=='track' and len(p)>=4])
    F=unary_union([SU,BU]).buffer(3,quad_segs=3).buffer(-3,quad_segs=3).intersection(BU.buffer(6.2,quad_segs=2)).intersection(SU.buffer(6.2,quad_segs=2))
    shapely.prepare(S);TB=STRtree([p for _,p in PG]);FR={0:[],1:[]};MAX=12.5;nh=0
    for q,(i,p) in enumerate(PG):
        if p.distance(S)>MAX or p.area<14:continue
        e=list(shapely.geometry.polygon.orient(p).exterior.coords);a=ind(i)
        for (x1,z1),(x2,z2) in zip(e,e[1:]):
            L=math.hypot(x2-x1,z2-z1)
            if L<1.2:continue
            tx,tz=(x2-x1)/L,(z2-z1)/L;nx,nz=tz,-tx;m=max(1,round(L/1.5));w=L/m;C=[]
            for k in range(m):
                x,z=x1+tx*w*(k+.5),z1+tz*w*(k+.5);ry=LineString([(x+nx*.05,z+nz*.05),(x+nx*MAX,z+nz*MAX)]);h=ry.intersection(S)
                if h.is_empty:continue
                d=h.distance(Point(x,z))
                if d<.05:continue
                ob=[j for j in TB.query(ry) if j!=q and PG[j][1].intersects(ry) and PG[j][1].distance(Point(x,z))<d]
                if ob or LineString([(x+nx*.05,z+nz*.05),(x+nx*d,z+nz*d)]).intersection(p).length>.2:continue
                t=np.arange(.6,d,1.);C.append((k,d,hierba(x+nx*t,z+nz*t).mean() if len(t) else 0))
            if not C:continue
            g=sum(c[1]*c[2] for c in C)/sum(c[1] for c in C);nh+=g>.45
            for k,d,_ in C:
                u0,u1=w*k-.03,w*(k+1)+.03;d=min(d+.2,1.8) if g>.45 else d+.2
                FR[a].append(Polygon([(x1+tx*u0,z1+tz*u0),(x1+tx*u1,z1+tz*u1),(x1+tx*u1+nx*d,z1+tz*u1+nz*d),(x1+tx*u0+nx*d,z1+tz*u0+nz*d)]))
    ali=lambda g:g.buffer(.7,join_style=2).buffer(-1.4,join_style=2).buffer(.7,join_style=2)# cierra rendijas y quita picos
    def sal(F,CB):
        o=[]
        for g in getattr(F,'geoms',[F]):
            if g.geom_type!='Polygon' or g.area<.5 or not g.intersects(CB):continue
            # se mete un poco bajo la acera y la fachada para no dejar rendija
            g=g.buffer(.18,join_style=2,mitre_limit=2).simplify(.22)
            for q in getattr(g,'geoms',[g]):
                if q.geom_type=='Polygon' and q.area>2.2:o.append([[round(v*10) for xy in r.coords[:-1] for v in xy] for r in [q.exterior]+[h for h in q.interiors if Polygon(h).area>1.5]])
        return o
    AH=unary_union([ali(unary_union(FR[1]+[BI.buffer(1.6,join_style=2)])),BI]);AH=AH.difference(unary_union([CZ,BT,NO]))
    AC=unary_union([F,ali(unary_union(FR[0]+[BU]))]).difference(unary_union([CZ,BT,NO]));Q=unary_union([AC,S,BT])
    def lle(g):return Polygon(g.exterior,[h for h in g.interiors if Polygon(h).area>70])# isletas de tierra rodeadas de acera
    Q=unary_union([lle(g) for g in getattr(Q,'geoms',[Q]) if g.geom_type=='Polygon']).buffer(1.8,quad_segs=2).buffer(-1.8,quad_segs=2)
    AC=unary_union([AC,Q.intersection(AC.buffer(7,quad_segs=2)).difference(BI.buffer(3))]).difference(unary_union([CZ,BT,NO]));AH=AH.difference(AC)
    D['ac']=sal(AC,unary_union([S,BU]).buffer(.12));D['ah']=sal(AH,BI.buffer(.3))
    ar=lambda A:round(sum(sum((1 if not k else -1)*Polygon(list(zip(r[::2],r[1::2]))).area for k,r in enumerate(a)) for a in A)/100)
    print('pavimento hasta la fachada: baldosa',len(D['ac']),ar(D['ac']),'m2, hormigón',len(D['ah']),ar(D['ah']),'m2; fachadas con jardín',nh,(len(json.dumps(D['ac'],separators=(',',':')))+len(json.dumps(D['ah'],separators=(',',':'))))//1024,'KB')
except Exception as ex:print('sin relleno de aceras:',ex)
print('recortadas',ch,'quitadas',len(drop),'pérdida media %.2f'%(sum(l[0] for l in loss)/max(1,ch)),loss[len(drop):len(drop)+12])
json.dump(D,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
