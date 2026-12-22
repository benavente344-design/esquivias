"""Plantas y altura reales de cada edificio, medidas con el LiDAR del IGN (MDSn de edificación, 2,5 m).
Uso (una sola vez sobre un mapa sin medir): alturas.py mapa_real.json salida.json malla.asc   (si malla.asc no existe, la descarga)
Corrige b[0] (plantas), añade b[3] (altura mediana de la cubierta en metros, 0 si no hay medida) y parte las casas que tienen un cuerpo alto y otro bajo:
el alto se queda en su índice y el bajo va al final de D.b con b[4]=índice de origen. Después hay que pasar escalar_mapa.py. Necesita numpy, shapely y pyproj."""
import json,sys,os,math,subprocess,collections,numpy as np,shapely,pyproj
from shapely.geometry import Polygon,LineString
from shapely.ops import split
FIJOS={1365,2048,2117,2172,2735,836,769,586,648,653,733,1104,1682,1679,899,2419,1725}# monumentos y edificios con modelo propio
src,out,asc=sys.argv[1:4]
if not os.path.exists(asc):
    u='https://wcs-mds.idee.es/mds?service=WCS&version=2.0.1&request=GetCoverage&coverageId=mdsn_e025&subset=x(432700,436500)&subset=y(4437600,4441500)&format=ArcGrid'
    subprocess.run(['curl','-sf','-m','120','-o',asc,u],check=True)
t=open(asc,encoding='latin1').read();t=t[t.index('ncols'):].split('\n');h={l.split()[0]:float(l.split()[1]) for l in t[:6]};nc,nr=int(h['ncols']),int(h['nrows']);v=[]
for l in t[6:]:
    if l.startswith('--'):break
    if 'NODATA' not in l.upper():v+=l.split()
a=np.array(v[:nc*nr],float).reshape(nr,nc);x0,y0,dx,dy=h['xllcorner'],h['yllcorner'],h['dx'],h['dy']
D=json.load(open(src));assert all(len(b)<4 for b in D['b']),'este mapa ya tiene alturas'
T=pyproj.Transformer.from_crs(4326,25830,always_xy=True);kx=math.cos(math.radians(40.1))*111320;kz=-110950;A,B=320806.5710088004,4449538.458234999
# celdas de la malla en coordenadas del mapa (la transformación es casi lineal: se ajusta una afín)
G=np.array([[x,z,1] for x in(-1500,0,1500) for z in(-1500,0,1500)],float);W=np.array([T.transform((x-A)/kx,(z-B)/kz) for x,z,_ in G]);W=np.c_[W+[-1.2,0],np.ones(9)]
M=np.linalg.lstsq(W,G[:,:2],rcond=None)[0];J,I=np.nonzero(a>1.5);C=np.c_[x0+(I+.5)*dx,y0+(nr-J-.5)*dy,np.ones(len(I))]@M;H=a[J,I]
tree=shapely.STRtree(shapely.points(C))
def dentro(P):return tree.query(P,predicate='contains')
def pl(m):return 1 if m<4.9 else 2 if m<8.2 else 3 if m<11.3 else 4
def plantas(f,m):# el dato del plano manda salvo que la medida lo contradiga con claridad
    if not m:return f or 1
    if not f:return pl(m)
    if f>1 and m<4.7:return 1
    if f>2 and m<7.7:return 2
    if f==1 and m>5.9:return pl(m)
    if f==2 and m>9.2:return 3
    return f
ch=collections.Counter();new=[];N=len(D['b'])
for i,b in enumerate(D['b']):
    r=b[2][0];P=Polygon(list(zip(r[::2],r[1::2]))) if len(r)>=8 else None
    if P is None or i in FIJOS or b[1] not in('','house','industrial'):b+= [0];continue
    if not P.is_valid:P=P.buffer(0)
    k=dentro(P);m=float(np.median(H[k])) if len(k)>=max(2,.3*P.area/6.26) else 0
    if b[1]=='industrial':b.append(round(m,1));continue
    if len(k)>=12 and P.area>=65 and P.geom_type=='Polygon' and len(b[2])==1:
        q=C[k];hh=np.clip(H[k],2.4,12);S0=((hh-hh.mean())**2).sum();best=(0,)
        E=max(zip(r[:-2:2],r[1:-2:2],r[2::2],r[3::2]),key=lambda e:math.hypot(e[2]-e[0],e[3]-e[1]));an=math.atan2(E[3]-E[1],E[2]-E[0])
        for g in(an,an+math.pi/2):
            s=q@np.array([math.cos(g),math.sin(g)])
            for c in np.arange(s.min()+2.5,s.max()-2,.75):
                l=hh[s<c];u=hh[s>=c]
                if len(l)<5 or len(u)<5:continue
                d=S0-((l-l.mean())**2).sum()-((u-u.mean())**2).sum()
                if d>best[0]:best=(d,g,c,np.median(l),np.median(u))
        if len(best)>1 and best[0]>.5*S0 and abs(best[3]-best[4])>2.1 and pl(best[3])!=pl(best[4]):
            _,g,c,_,_=best;n=np.array([math.cos(g),math.sin(g)]);w=np.array([-n[1],n[0]]);o=n*c
            R=[x for x in split(P,LineString([o-w*500,o+w*500])).geoms]
            mr=lambda x:min(math.dist(e[0],e[1]) for e in [list(x.minimum_rotated_rectangle.exterior.coords)[j:j+2] for j in(0,1)])
            if len(R)==2 and all(x.area>26 and mr(x)>3.6 for x in R):
                z=[(float(np.median(H[kk])) if len(kk:=dentro(x))>3 else 0,x) for x in R];z.sort(key=lambda e:-e[0])
                if z[1][0]:
                    rr=lambda x:[[round(c_,2) for p in x.exterior.coords for c_ in p]]
                    f=[max(pl(z[0][0]),plantas(b[0],z[0][0])),pl(z[1][0])]
                    if f[0]>f[1]:
                        ch['partidas']+=1;new.append([f[1],b[1],rr(z[1][1]),round(z[1][0],1),i]);b[0]=f[0];b[2]=rr(z[0][1]);b.append(round(z[0][0],1));continue
    f=plantas(b[0],m);ch[(b[0],f)]+=1;b[0]=f;b.append(round(m,1))
D['b']+=new;json.dump(D,open(out,'w'),ensure_ascii=False,separators=(',',':'));print(sorted(ch.items(),key=str),N,'->',len(D['b']))
