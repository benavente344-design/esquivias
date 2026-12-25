"""Campos, suelo y arbolado reales alrededor de Esquivias. Uso: campos.py DATOS mapa_real.json
Escribe la clave «campos» del mapa. No guarda ninguna foto: solo clases de suelo, parcelas y puntos.
DATOS lleva foto.jpg (ortofoto PNOA del IGN, 0,5 m, EPSG:25830, cuadro de ±1750 m alrededor del origen; se baja por trozos de 875 m del WMS https://www.ign.es/wms-inspire/pnoa-ma,
capa OI.OrthoimageCoverage) y recintos.json (SIGPAC: https://sigpac-hubcloud.es/ogcapi/collections/recintos con el uso_sigpac de sus teselas mvt/recinto en properties.uso).
 1. Copas: manchas oscuras redondas de la foto (diferencia de gaussianas). Con el uso del recinto salen olivos, almendros, viñas, pinos del cerro y árboles de linde.
 2. Suelo: color de cada celda de 6 m sin copas ni casas, reducido a NC clases (leyenda) y limpiado de motas.
 3. Parcelas: contorno, tipo y dirección de los surcos (hilera de los árboles, trama de la foto o lado largo).
Texto compacto: enteros en base 32 con bit de continuación (alfabeto AB), ver cmpD en index.html."""
import sys,json,math,numpy as np,cv2,pyproj,collections,shapely
from scipy.ndimage import gaussian_filter as G,maximum_filter,distance_transform_edt
from scipy.spatial import cKDTree
from shapely.geometry import shape,Point,Polygon
from shapely.strtree import STRtree
DAT,MAP=sys.argv[1:3];OX,OY,R,px,K=434585.6,4439582.5,1750,.5,.75;C,N,NC=6,548,8;LM=1640
MF=np.array([[1.00101419,-.00867488],[.00862479,1.00384197]]);MI=np.linalg.inv(MF)# mapa real -> cuadrícula UTM (giro de 0,5 grados)
AB='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
def vi(v):
    o=''
    while v>31:o+=AB[32+(v&31)];v>>=5
    return o+AB[v]
zz=lambda v:vi(2*v if v>=0 else -2*v-1)
D=json.load(open(MAP));im=cv2.imread(DAT+'/foto.jpg')[:,:,::-1].astype(np.float32);L=im@np.array([.3,.59,.11],np.float32);H=L.shape[0]
pix=lambda P:(np.asarray(P)@MF.T+R)/px
# ---------- copas ----------
best=np.zeros(L.shape,np.float32);S=np.zeros(L.shape,np.float32)
for s in(2.2,3.2,4.4,6.,8.):
    d=(G(L,s*1.8)-G(L,s))*1.35;m=d>best;best[m]=d[m];S[m]=s
j,i=np.nonzero((best==maximum_filter(best,size=9))&(best>9));V=G(im[:,:,1]-(im[:,:,0]+im[:,:,2])/2,2)[j,i];ct=best[j,i];rd=S[j,i]*px*1.41;lu=G(L,1.5)[j,i]
xy=np.c_[(i+.5)*px-R,(j+.5)*px-R]@MI.T
T=pyproj.Transformer.from_crs(4326,25830,always_xy=True)
def geo(p):
    e,n=T.transform(p[:,0],p[:,1]);return np.c_[e-OX,OY-n]@MI.T
P=[(f['properties']['uso'],shapely.transform(shape(f['geometry']),geo).buffer(0)) for f in json.load(open(DAT+'/recintos.json'))]
tr=STRtree([p for _,p in P]);a,b=tr.query([Point(q) for q in xy],predicate='within');us=np.array(['--']*len(xy));rc=np.full(len(xy),-1);us[a]=[P[k][0] or '--' for k in b];rc[a]=b
BL=[Polygon(np.array(b[2][0]).reshape(-1,2)).buffer(0) for b in D['b'] if len(set(b[2][0]))>4];tb=STRtree(BL);ce=cKDTree([[p.centroid.x,p.centroid.y] for p in BL])
casa=np.zeros(len(xy),bool);casa[tb.query([Point(q).buffer(2.5) for q in xy],predicate='intersects')[0]]=True;urb=np.array([len(q)>2 for q in ce.query_ball_point(xy,45)])
RD=shapely.union_all([shapely.LineString(np.array(q[2]).reshape(-1,2)).buffer(3.2) for q in D['roads'] if len(q[2])>3 and q[0]!='track'])
via=np.zeros(len(xy),bool);via[STRtree(list(RD.geoms) if hasattr(RD,'geoms') else [RD]).query([Point(q) for q in xy],predicate='within')[0]]=True
den=np.array([len(q) for q in cKDTree(xy[(ct>10)&~casa]).query_ball_point(xy,25)])/(math.pi*.0625)# copas por hectárea
ok=~casa&~via&(np.abs(xy).max(1)<LM-45);cerro=(np.hypot((xy[:,0]-250)/330,(xy[:,1]+680)/520)<1)&np.isin(us,['IM','FO','PR','PA','PS','ZU','CA','OV','--'])
def sep(m,d):# quita las que están a menos de d m de otra más marcada
    k=np.nonzero(m)[0];k=k[np.argsort(-ct[k])];q=cKDTree(xy[k]);v=np.ones(len(k),bool)
    for e,near in enumerate(q.query_ball_point(xy[k],d)):
        if v[e]:v[[n for n in near if n>e]]=False
    return k[v]
oli=np.isin(us,['OV','VO']);A={}
A['p']=sep(ok&cerro&(ct>11)&(den>95)&~(oli&(den<130))&~urb,6.2)
rest=ok.copy();rest[A['p']]=False;pn=cKDTree(xy[A['p']]);enp=pn.query(xy)[0]<9
A['o']=sep(rest&oli&(ct>12)&~enp,4.6);A['a']=sep(rest&np.isin(us,['FY','VF'])&(ct>12),4.)
A['l']=sep(rest&~urb&~enp&np.isin(us,['PR','CA','TA','IM','AG','PA','PS','ED','--'])&(((ct>24)&(rd>2))|((ct>17)&(rd>2.9)))&(V>1.5),6.5)
# setos y ribera del arroyo: copas juntas que no salen sueltas. Verde oscuro continuo, sin las manchas macizas (campos de fútbol, balsas)
vm=((G(im[:,:,1]-(im[:,:,0]+im[:,:,2])/2,3)>4.5)&(G(L,3)<118)).astype(np.uint8);mz=cv2.morphologyEx(vm,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)));mz=cv2.dilate(mz,np.ones((15,15),np.uint8));vm[mz>0]=0
j,i=np.mgrid[7:H-7:15,7:H-7:15].reshape(2,-1);rn=np.random.default_rng(7);j,i=(q+rn.integers(-5,6,len(q)) for q in(j,i));m=cv2.blur(vm.astype(np.float32),(9,9))[j,i]>.55;j,i=j[m],i[m]
q=np.c_[(i+.5)*px-R,(j+.5)*px-R]@MI.T;ya=cKDTree(xy[np.concatenate(list(A.values()))]);S2=shapely.STRtree([Point(p) for p in q])
m=(np.abs(q).max(1)<LM-45)&(ya.query(q)[0]>4.2)&np.array([len(v)<=2 for v in ce.query_ball_point(q,38)])&(pn.query(q)[0]>14)
for g_ in(tb.query(S2.geometries,predicate='within')[0],np.array([k for k,p in enumerate(S2.geometries) if RD.contains(p)],int)):m[g_]=False
A['r']=np.arange(len(xy),len(xy)+m.sum());xy=np.r_[xy,q[m]]
print({k:len(v) for k,v in A.items()})
def puntos(k):# 0,5 m; en orden de fila, con salto de base 32
    q=np.unique(np.round((xy[k]+LM)*2).astype(int)@[1,LM*4]);return ''.join(vi(int(v)) for v in np.diff(np.r_[0,q]))
# ---------- suelo ----------
cs=(np.arange(N)-N/2+.5)*C;X,Z=np.meshgrid(cs,cs);cp=pix(np.c_[X.ravel(),Z.ravel()])
cop=np.zeros(L.shape,np.uint8);c0=pix(xy[:len(ct)]);m=ct>9
for (x,y),r in zip(c0[m],rd[m]):cv2.circle(cop,(int(x),int(y)),int(r/px*1.35+2.5),1,-1)
for p in BL:
    for g in getattr(p.buffer(1.),'geoms',[p.buffer(1.)]):cv2.fillPoly(cop,[pix(np.array(g.exterior.coords)).round().astype(np.int32)],1)
w=int(C/px);col=np.zeros((N*N,3),np.float32);bad=np.zeros(N*N,bool);im8=im
for k,(x,y) in enumerate(cp):
    x0,y0=max(0,int(x-w/2-1)),max(0,int(y-w/2-1));c=im8[y0:y0+w+3,x0:x0+w+3].reshape(-1,3);v=c[cop[y0:y0+w+3,x0:x0+w+3].ravel()==0]
    if len(v)<14:bad[k]=True
    else:
        l=v.sum(1);col[k]=np.median(v[l>=np.percentile(l,35)],0)
col=col.reshape(N,N,3);bad=bad.reshape(N,N);ix=distance_transform_edt(bad,return_distances=False,return_indices=True);col=col[ix[0],ix[1]]
lab=cv2.cvtColor((col/255).astype(np.float32),cv2.COLOR_RGB2LAB);lab=np.dstack([G(cv2.bilateralFilter(cv2.medianBlur(lab[:,:,k].astype(np.float32),3),5,7,2),.6) for k in range(3)])
f=(lab*[1,1.9,1.5]).reshape(-1,3).astype(np.float32);cv2.setRNGSeed(5);_,cl,cc=cv2.kmeans(f,NC,None,(3,60,.05),4,cv2.KMEANS_PP_CENTERS);o=np.argsort(-cc[:,0]);rk=np.empty(NC,int);rk[o]=range(NC);cc=cc[o]
cl=rk[cl.ravel()].reshape(N,N)
for _ in range(3):# mayoría 3x3 (cada celda pesa doble): fuera motas
    ct3=np.stack([cv2.filter2D((cl==k).astype(np.float32),-1,np.array([[1,1,1],[1,2.2,1],[1,1,1]],np.float32),borderType=cv2.BORDER_REPLICATE) for k in range(NC)]);cl=ct3.argmax(0)
pal=cv2.cvtColor((cc/[1,1.9,1.5]).astype(np.float32)[None],cv2.COLOR_LAB2RGB)[0];pal=['#%02x%02x%02x'%tuple(int(255*v) for v in np.clip(p,0,1)) for p in pal]
s='';fl=cl.ravel();e=np.r_[0,np.nonzero(np.diff(fl))[0]+1,len(fl)]
s=''.join(vi(int((b-a-1)*NC+fl[a])) for a,b in zip(e,e[1:]));print('leyenda',pal,'reparto %',(np.bincount(fl,minlength=NC)/len(fl)*100).round(1),'texto',len(s))
# ---------- parcelas ----------
gx,gy=cv2.Sobel(G(L,1.),cv2.CV_32F,1,0),cv2.Sobel(G(L,1.),cv2.CV_32F,0,1);V_=[];n=collections.Counter();fu=collections.Counter()
for k,(u,p) in enumerate(P):
    t={'TA':0,'OV':1,'VO':1,'FY':1,'VF':1,'VI':2,'PS':3,'PA':3,'PR':3}.get(u)
    if t is None:continue
    for g in getattr(p,'geoms',[p]):
        if g.geom_type!='Polygon' or g.area<(500 if t else 700):continue
        g=g.simplify(2.2);
        if g.geom_type!='Polygon' or len(g.exterior.coords)<4 or np.abs(np.array(g.exterior.coords)).max()>LM+300:
            g=g.intersection(shapely.box(-LM,-LM,LM,LM))
            if g.geom_type!='Polygon' or g.area<500:continue
        an=None
        if t==1:
            q=xy[A['o' if u in('OV','VO') else 'a']];q=q[shapely.contains_xy(g,q[:,0],q[:,1])]
            if len(q)>9:
                d,ii=cKDTree(q).query(q,k=min(7,len(q)));e=(q[ii[:,1:]]-q[:,None]).reshape(-1,2);l=np.hypot(*e.T);e=e[(l<np.median(d[:,1])*1.7)];h=np.degrees(np.arctan2(e[:,1],e[:,0]))%180
                hh=np.bincount((h/3).astype(int)%60,minlength=60).astype(float);hh=hh+np.roll(hh,1)+np.roll(hh,-1);b=hh.argmax();an=(b*3+1.5);w_=np.abs((h-an+90)%180-90)<6;an+=float(np.mean((h[w_]-an+90)%180-90));fu['árboles']+=1
        if an is None:
            q=pix(np.array(g.buffer(-4).exterior.coords)) if g.buffer(-4).geom_type=='Polygon' and not g.buffer(-4).is_empty else None
            if q is not None:
                x0,y0=np.clip(q.min(0).astype(int),0,H-2);x1,y1=np.minimum(H-1,q.max(0).astype(int));x1,y1=max(x1,x0+1),max(y1,y0+1);mk=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(mk,[(q-[x0,y0]).round().astype(np.int32)],1);mk&=1-cop[y0:y0+mk.shape[0],x0:x0+mk.shape[1]]
                a_,b_=gx[y0:y0+mk.shape[0],x0:x0+mk.shape[1]][mk>0],gy[y0:y0+mk.shape[0],x0:x0+mk.shape[1]][mk>0]
                if len(a_)>400:
                    w_=np.hypot(a_,b_);c_=np.minimum(1,12/(w_+1e-3));a_,b_=a_*c_,b_*c_;j2,jj,j3=(a_*a_).mean(),(a_*b_).mean(),(b_*b_).mean();co=math.hypot(j2-j3,2*jj)/(j2+j3+1e-6)
                    if co>.12:an=math.degrees(.5*math.atan2(2*jj,j2-j3))+90-.5;fu['trama']+=1
        if an is None:
            r=np.array(g.minimum_rotated_rectangle.exterior.coords);e=np.diff(r,axis=0)[:2];e=e[np.hypot(*e.T).argmax()];an=math.degrees(math.atan2(e[1],e[0]));fu['lado largo']+=1
        q=np.round(np.array(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]).astype(int);q=q[np.any(q!=np.roll(q,1,0),axis=1)]
        if len(q)<3:continue
        n[t]+=1;V_.append((q[0][1],q[0][0],vi(t)+vi(int(round(an/180*64))%64)+vi(len(q))+''.join(zz(int(v)) for v in np.diff(np.r_[[[0,0]],q],axis=0).ravel())))
V_.sort();ps=''.join(v[2] for v in V_)
D['campos']={'pal':pal,'c':C,'n':N,'s':s,'a':{k:puntos(v) for k,v in A.items()},'lm':LM,'v':ps}
print('parcelas',dict(n),'dirección por',dict(fu),'texto',len(ps),'copas',{k:len(v) for k,v in D['campos']['a'].items()})
crudo=open(MAP,encoding='utf8').read(400000);json.dump(D,open(MAP,'w',encoding='utf8'),ensure_ascii='\\u' in crudo,separators=(',',':') if '": ' not in crudo[:400] else None)
if len(sys.argv)>3:
    v=np.zeros((N,N,3),np.uint8);h=[tuple(int(p[k:k+2],16) for k in(5,3,1)) for p in pal]
    for k in range(NC):v[cl==k]=h[k]
    v=cv2.resize(v,None,fx=2.5,fy=2.5,interpolation=cv2.INTER_NEAREST);f=lambda q:tuple(int(a) for a in (np.asarray(q)+N*C/2)/C*2.5)
    for k,cc_ in(('o',(60,140,60)),('p',(20,70,20)),('l',(0,0,255)),('r',(0,160,255)),('a',(255,0,200))):
        for q in xy[A[k]]:cv2.circle(v,f(q),2,cc_,-1)
    cv2.imwrite(sys.argv[3],v)
