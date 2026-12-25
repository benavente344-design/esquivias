"""Crea la malla de relieve del juego. Uso: relieve.py DATOS mapa(data.json) index.html
DATOS es la carpeta que deja relieve_datos.py (MDT05 y MDT25 del IGN). Sustituye en index.html las constantes TERR_F y TERR_C.
Necesita numpy, scipy y shapely. Hay que repetirlo si cambian las calles o las casas de data.json.

Cómo funciona (todo en metros de juego; alturas y distancias van las dos al 75 %, EV=.75, así que cada cuesta y cada perfil contra el cielo tienen el ángulo real):
 1. MDT05 alisado (sigma 8 m reales) = terreno objetivo.
 2. Perfil de cada calle: mínimos cuadrados sobre la red (parecerse al terreno, sin quiebros, pendiente máxima PMAX y misma altura donde dos calles se tocan).
 3. Malla de 6 m: calzada y aceras toman la altura de su eje (llanas a lo ancho), casas y recintos rígidos casi planos, y el resto sigue el terreno con suavidad.
 4. Fuera del pueblo la calzada va ALZ m por encima del campo y el borde del mapa se une con la malla lejana.
 5. Se guarda en centímetros (paso Q) con predictor y código de Rice adaptativo en base64 (lo lee terrDec en index.html)."""
import os,sys,json,base64,re,math,numpy as np,scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import polygonize,unary_union
from shapely.prepared import prep
DAT,MAP,IDX=sys.argv[1:4]
OX,OY=434585.6,4439582.5;PASO=6.;M=409;R=PASO*(M-1)/2;MC=129;RC=4500.;Q=2.5;QC=10;PMAX=.135;ALZ=.45;EV=float(os.environ.get('EV',.75));SC=float(os.environ.get('SC',9));AJ=float(os.environ.get('AJ',.3));CV=float(os.environ.get('CV',.2));PV=float(os.environ.get("PV",9));AU=float(os.environ.get('AU',.3));CU_=float(os.environ.get('CR',14))
WID={'secondary':11.5,'tertiary':10,'residential':8.2,'unclassified':7.6,'unknown':7.4,'service':5.4,'pedestrian':6.5,'living_street':7.2,'track':3.6}
D=json.load(open(MAP));K=D['k']
def capa(f,s):
    d=np.load(DAT+'/'+f+'.npz');c=float(d['c']);g=gaussian_filter(d['a'],s/c);x0,y1=float(d['x0']),float(d['y1'])
    def q(x,z):# el mapa sale de latitud y longitud: en la cuadrícula del IGN va girado 0,5 grados (sin esto el relieve queda corrido hasta 14 m en los bordes)
        x,z=np.asarray(x)/K,np.asarray(z)/K;return EV*map_coordinates(g,[(y1-OY+.00862479*x+1.00384197*z)/c-.5,(1.00101419*x-.00867488*z+OX-x0)/c-.5],order=1,mode='nearest')
    return q
f5,f5s,f25=capa('mdt05',8),capa('mdt05',SC),capa('mdt25',45)
pm=next(p for p in D['pois'] if p[0]=='Plaza Mayor');H0=float(f5([pm[1]],[pm[2]])[0]);print('cota de la Plaza Mayor',round(H0,1))
# ---------- malla lejana ----------
q=np.linspace(-RC,RC,MC);Xc,Zc=np.meshgrid(q,q);C=np.round((f25(Xc,Zc)-H0)*100/QC)
def ampl(g,up):# misma interpolación cúbica que terrBuild
    n=g.shape[0];m=(n-1)*up+1;p=np.arange(m)/up;i=np.floor(p).astype(int);t=p-i;ix=lambda k:np.clip(i+k,0,n-1)
    cr=lambda a,b,c,e,t:b+.5*t*(c-a+t*(2*a-5*b+4*c-e+t*(3*(b-c)+e-a)))
    h=cr(g[:,ix(-1)],g[:,ix(0)],g[:,ix(1)],g[:,ix(2)],t);return cr(h[ix(-1)],h[ix(0)],h[ix(1)],h[ix(2)],t[:,None])
CU=ampl(C*QC/100,2);lej=lambda x,z:map_coordinates(CU,[(np.asarray(z)+RC)/(2*RC)*(CU.shape[0]-1),(np.asarray(x)+RC)/(2*RC)*(CU.shape[0]-1)],order=1)
# ---------- casas y recintos ----------
poly=lambda r:Polygon(list(zip(r[::2],r[1::2]))).buffer(0)
B=[(poly(b[2][0]),b[1]) for b in D['b']];bc=np.array([[p.centroid.x,p.centroid.y] if not p.is_empty else [1e6,1e6] for p,_ in B]);bt=cKDTree(bc)
urb=lambda x,z:len(bt.query_ball_point([x,z],38))>1
_u=np.zeros((409,409));_i=np.round((bc[bc[:,0]<1e5]+R)/PASO).astype(int);_i=_i[(_i>0).all(1)&(_i<408).all(1)];np.add.at(_u,(_i[:,1],_i[:,0]),1);_u=np.clip(gaussian_filter(_u,5)*60,0,1)# 1 en el pueblo, 0 en el campo (allí el terreno se alisa más)
def T(x,z):
    k=map_coordinates(_u,[(np.asarray(z)+R)/PASO,(np.asarray(x)+R)/PASO],order=1,mode='nearest');return f5(x,z)*k+f5s(x,z)*(1-k)-H0
# ---------- perfiles de las calles ----------
key=lambda x,z:(round(x,1),round(z,1));N={};PX=[];W=[];SEG=[];ARC=[];DS=[]
def nodo(x,z,w,new=False):
    k=key(x,z)
    if k not in N:N[k]=len(PX);PX.append((x,z));W.append(w)
    else:W[N[k]]=max(W[N[k]],w)
    return N[k]
JC={}
for c,n,p,*_ in D['roads']:
    if c in WID:
        P=list(zip(p[::2],p[1::2]))
        for i,a in enumerate(P):JC[key(*a)]=JC.get(key(*a),0)+(1 if i in(0,len(P)-1) else 2)
for c,n,p,*_ in D['roads']:
    if c not in WID:continue
    w=WID[c];P=np.array(p).reshape(-1,2);ids=[nodo(*P[0],w)]
    for a,b in zip(P,P[1:]):
        l=math.hypot(*(b-a));m=max(1,round(l/4))
        if l<.05:continue
        for k in range(1,m):ids.append(len(PX));PX.append(tuple(a+(b-a)*k/m));W.append(w)
        ids.append(nodo(*b,w))
    ids=[i for j,i in enumerate(ids) if j==0 or i!=ids[j-1]];ARC.append((ids,w,c,n))
    SEG+=[(i,j,w,c) for i,j in zip(ids,ids[1:])]
PX=np.array(PX);W=np.array(W);n=len(PX);ur=np.array([urb(*p) for p in PX]);t0=T(PX[:,0],PX[:,1])+np.where(ur,0,ALZ);print('puntos de calle',n)
rw,cl,vl,rh=[],[],[],[];nr=0
def fila(cs,vs,b,w):
    global nr
    for c,v in zip(cs,vs):rw.append(nr);cl.append(c);vl.append(v*w)
    rh.append(b*w);nr+=1
L=lambda i,j:max(.5,math.hypot(PX[i][0]-PX[j][0],PX[i][1]-PX[j][1]))
for i in range(n):fila([i],[1],t0[i],.2)
def curva(a,b,c,w):
    l1,l2=L(a,b),L(b,c);fila([a,b,c],[1/l1,-1/l1-1/l2,1/l2],0,w)
veci={}
for ids,w,c,_ in ARC:
    for a,b,d in zip(ids,ids[1:],ids[2:]):curva(a,b,d,CU_*(.6 if c=='track' else 1))
    for e,f in((ids[0],ids[1]),(ids[-1],ids[-2])):veci.setdefault(e,[]).append(f)
for e,v in veci.items():# las calles que siguen una a otra comparten rasante
    for i in range(len(v)):
        for j in range(i):
            a,b=PX[v[i]]-PX[e],PX[v[j]]-PX[e];co=a@b/(np.hypot(*a)*np.hypot(*b)+1e-9)
            if co<-.7:curva(v[i],e,v[j],CU_)
# donde una calle pisa a otra (cruces, paralelas), misma altura que el eje de la otra
SA=np.array([[*PX[i],*PX[j]] for i,j,_,_ in SEG]);SW=np.array([s[2] for s in SEG]);mid=(SA[:,:2]+SA[:,2:])/2;st=cKDTree(mid);nv={}
for i,j,_,_ in SEG:nv.setdefault(i,set()).add(j);nv.setdefault(j,set()).add(i)
def cerca(i,k):
    s={i};f={i}
    for _ in range(k):f={y for x in f for y in nv.get(x,())}-s;s|=f
    return s
# rotondas: caras pequeñas y redondas de la red; todo el anillo a la misma altura
RT=[]
for P in polygonize(unary_union([LineString(PX[a[0]]) for a in ARC if a[2] in('secondary','tertiary','unclassified','residential') and len(a[0])>1])):
    if 150<P.area<2600 and 4*math.pi*P.area/P.length**2>.88 and len(P.exterior.coords)>14:
        o=P.centroid;r=math.sqrt(P.area/math.pi);RT.append([(o.x,o.y),0,[i for i in range(n) if abs(math.dist(PX[i],(o.x,o.y))-r)<2.5],r+8.5])
print('rotondas',[(round(t[0][0]),round(t[0][1]),round(t[3])) for t in RT])
for t in RT:
    for i in t[2][1:]:fila([i,t[2][0]],[1,-1],0,1.5)
nc=0;VEC=[]# VEC: calles vecinas sin tocarse (fondos de saco, paralelas): entre ellas, talud máximo
for i in range(n):
    ce=None;best={}
    for s in st.query_ball_point(PX[i],18):
        a,b=SEG[s][0],SEG[s][1]
        if i in(a,b):continue
        e=PX[b]-PX[a];l2=e@e or 1;t=np.clip((PX[i]-PX[a])@e/l2,0,1);d=np.hypot(*(PX[a]+e*t-PX[i]))
        if d>SW[s]/2+2.2:
            if d<16:VEC.append((i,a,b,t,.33*max(0,d-SW[s]/2-W[i]/2)+.6))
            continue
        # se ignora la propia calle: su continuación recta ya lleva pendiente
        nb=[y for y in nv[i]];dr=PX[nb[0]]-PX[i];co=abs(dr@e)/(np.hypot(*dr)*math.sqrt(l2)+1e-9)
        if ce is None:ce=cerca(i,3)
        if (a in ce or b in ce) and co>.5:continue
        g=round(math.atan2(e[1],e[0])%math.pi*2)
        if g not in best or d<best[g][0]:best[g]=(d,a,b,t,SW[s])
    for d,a,b,t,w in best.values():fila([i,a,b],[1,t-1,-t],0,3 if d<w/2+.5 else 1.);nc+=1
print('cruces y contactos',nc)
VEC=[v for v in VEC if v[4]>0];base=(rw[:],cl[:],vl[:],rh[:],nr);lim={};lv={}
sol=lambda:splu((lambda A:(A.T@A).tocsc())(sp.csr_matrix((vl,(rw,cl)),(nr,n)))).solve(sp.csr_matrix((vl,(rw,cl)),(nr,n)).T@np.array(rh))
for it in range(14):
    p=sol();mx=0
    for i,j,w,c in SEG:
        s=(p[j]-p[i])/L(i,j);mx=max(mx,abs(s))
        if abs(s)>PMAX*.99:lim[(i,j)]=(math.copysign(PMAX,s),lim.get((i,j),(0,.6))[1]*1.7)
    nv2=0
    for i,a,b,t,m in VEC:
        e=p[i]-p[a]*(1-t)-p[b]*t
        if abs(e)>m*1.1:lv[(i,a)]=(b,t,math.copysign(m,e),lv.get((i,a),(0,0,0,.35))[3]*1.35);nv2+=1
    if mx<PMAX*1.05 and it>6:break
    rw,cl,vl,rh,nr=base[0][:],base[1][:],base[2][:],base[3][:],base[4]
    for (i,a),(b,t,m,w) in lv.items():fila([i,a,b],[1,t-1,-t],m,min(w,2.5))
    for (i,j),(s,w) in lim.items():fila([i,j],[-1/L(i,j),1/L(i,j)],s,w*12)
print('pendiente máxima',round(mx,3),'desvío medio',round(np.abs(p-t0).mean(),2),'máximo',round(np.abs(p-t0).max(),2),'en',[(int(PX[i][0]),int(PX[i][1]),round(p[i]-t0[i],1)) for i in np.argsort(-np.abs(p-t0))[::40][:12]])
# ---------- malla ----------
g1=np.arange(M)*PASO-R;X,Z=np.meshgrid(g1,g1);tt=T(X,Z);NM=M*M;I=[];J=[];V=[];RH=[];nr=0
def filas(cs,vs,b,w):# cs, vs: (k,m)
    global nr
    k,m=cs.shape;I.append(np.repeat(np.arange(k)+nr,m));J.append(cs.ravel());V.append((vs*np.reshape(w,(-1,1))).ravel());RH.append(b*np.ravel(w)*np.ones(k));nr+=k
idx=np.arange(NM).reshape(M,M);un=lambda a:a.ravel();rur_=map_coordinates(_u,[(Z+R)/PASO,(X+R)/PASO],order=1,mode='nearest')<.05
filas(un(idx)[:,None],np.ones((NM,1)),un(tt),np.where(un(rur_),AJ,AU))
for a,b,c in((idx[:,:-2],idx[:,1:-1],idx[:,2:]),(idx[:-2],idx[1:-1],idx[2:])):filas(np.c_[un(a),un(b),un(c)],np.tile([1.,-2,1],(a.size,1)),0,np.where(un(rur_).reshape(M,M).ravel()[un(b)],CV,.34))
a=[un(idx[:-1,:-1]),un(idx[:-1,1:]),un(idx[1:,:-1]),un(idx[1:,1:])];filas(np.c_[a[0],a[1],a[2],a[3]],np.tile([1.,-1,-1,1],(len(a[0]),1)),0,np.full(len(a[0]),.3))
def bil(x,z):
    u=np.clip((x+R)/PASO,0,M-1.001);v=np.clip((z+R)/PASO,0,M-1.001);i=u.astype(int);j=v.astype(int);a,b=u-i,v-j;o=j*M+i
    return np.c_[o,o+1,o+M,o+M+1],np.c_[(1-a)*(1-b),a*(1-b),(1-a)*b,a*b]
xs,zs,hs,ws=[],[],[],[]
for i,j,w,c in SEG:
    l=L(i,j);d=(PX[j]-PX[i])/l;m=max(1,round(l/2.5));u=ur[i]
    lat=[0,1.6,3.2,w/2,w/2+1.8,w/2+(3.4 if u else 2.6)] if c!='track' else [0,1.8]
    for k in range(m):
        t=(k+.5)/m;h=p[i]+(p[j]-p[i])*t
        for y in lat:
            for s in((1,-1) if y else (1,)):
                xs.append(PX[i][0]+d[0]*l*t-d[1]*y*s);zs.append(PX[i][1]+d[1]*l*t+d[0]*y*s);hs.append(h);ws.append((PV if y<=w/2 else 1.8)*(.5 if c=='track' else 1)*(1.25 if w>9 else 1))
xs,zs,hs,ws=map(np.array,(xs,zs,hs,ws));ok=np.maximum(np.abs(xs),np.abs(zs))<R-7;xs,zs,hs,ws=xs[ok],zs[ok],hs[ok],ws[ok]
c4,v4=bil(xs,zs);filas(c4,v4,hs,ws)
# suelos casi planos: dentro de una casa o recinto, la malla casi no cambia de altura
def plano(P,w):
    x0,z0,x1,z1=P.bounds;i0,i1=max(0,int((x0+R)/PASO)),min(M-1,int((x1+R)/PASO)+1);j0,j1=max(0,int((z0+R)/PASO)),min(M-1,int((z1+R)/PASO)+1);pr=prep(P);cs=[]
    ins={(i,j) for i in range(i0,i1+1) for j in range(j0,j1+1) if pr.contains(Point(g1[i],g1[j]))}
    for i,j in ins:
        for a,b in((i+1,j),(i,j+1)):
            if (a,b) in ins:cs.append((j*M+i,b*M+a))
    if cs:filas(np.array(cs),np.tile([1.,-1],(len(cs),1)),0,np.full(len(cs),w))
for P,c in B:
    if P.is_empty:continue
    A=P.area
    if A>350:plano(P.buffer(4),3. if A>900 or c in('church','monastery','chapel') else 1.6)
    else:plano(P.buffer(3.5),.22)
for c,rs in D['land']:
    P=poly(rs[0])
    if c in('pitch','stadium'):plano(P.buffer(2),3)
    elif c in('plaza','pedestrian','playground'):plano(P.buffer(1),1.1)
for t in RT:plano(Point(*t[0]).buffer(t[3]),2.5)
for x,z,r,dx,dz in D['z']:plano(Point(x+dx,z+dz).buffer(r+3),3.5)
for nm,r,w in(('Plaza Mayor',30,1.6),('Plaza de Toros',34,3),('Piscina municipal',40,1.5),('Ayuntamiento',16,1.5),('Iglesia de Nuestra Señora de la Asunción',26,2)):
    q=next(p for p in D['pois'] if p[0]==nm);plano(Point(q[1],q[2]).buffer(r),w)
A=sp.csr_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),(nr,NM));b=np.concatenate(RH)
print('sistema',A.shape);H=splu((A.T@A).tocsc(),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0,options=dict(SymmetricMode=True)).solve(A.T@b).reshape(M,M)
m=np.maximum(np.abs(X),np.abs(Z));w=np.clip((m-1105)/(R-1105-6),0,1);w=w*w*(3-2*w);H=H+(lej(X,Z)-H)*w
# el asfalto no puede doblarse de golpe, pero limar toda la calle mete el talud del vecino en la calzada y la deja ladeada:
# se alisan solo los nudos junto a un quiebro medido a lo largo del eje
hB=lambda H,x,z:(lambda c,v:(H.ravel()[c]*v).sum(1))(*bil(x,z))
E=np.array([(*(PX[i]+(PX[j]-PX[i])*(k+.5)/m),*((PX[j]-PX[i])/L(i,j))) for i,j,_,_ in SEG for m in [max(1,round(L(i,j)/3))] for k in range(m)]);E=E[np.abs(E[:,:2]).max(1)<R-7].T
qb=lambda H,d:np.abs(hB(H,E[0]+E[2]*d,E[1]+E[3]*d)+hB(H,E[0]-E[2]*d,E[1]-E[3]*d)-2*hB(H,E[0],E[1]))/d
for _ in range(40):
    b=np.maximum(qb(H,2.5),qb(H,5)/2)>.06
    if not b.any():break
    vi=np.zeros((M,M));vi[np.round((E[1][b]+R)/PASO).astype(int),np.round((E[0][b]+R)/PASO).astype(int)]=1;vi=np.clip(gaussian_filter(vi,.7)*3.7,0,1)
    a=np.pad(H,1,mode='edge');e=(a[:-2,1:-1]+a[2:,1:-1]+a[1:-1,:-2]+a[1:-1,2:])/4-H;dg=(a[:-2,:-2]+a[2:,2:]+a[:-2,2:]+a[2:,:-2])/4-H
    H+=vi*(.45*(e-np.clip(e,-.1,.1))+.2*(dg-np.clip(dg,-.3,.3)))
F=np.round(H*100/Q).astype(int)
# ---------- compresión: predictor lineal + Rice adaptativo ----------
# pesos/16 de los vecinos izq, arriba, arriba-izq, arriba-der, 2 izq, 2 arriba
def comp(g):# el contexto es el tamaño de los tres últimos errores vecinos
    bits=[];n=g.shape[0];A=[16]*9;c=[4]*9;g0=int(g[0,0]);G=(g-g0).tolist();E=[[0]*n for _ in G]
    for j in range(n):
        for i in range(n):
            a=G[j][i-1] if i else (G[j-1][0] if j else 0);u=G[j-1][i] if j else a;ul=(G[j-1][i-1] if j else a) if i else u;ur=G[j-1][i+1] if j and i+1<n else u
            pr=(16*a+9*u-6*ul+4*ur-4*(G[j][i-2] if i>1 else a)-3*(G[j-2][i] if j>1 else u)+8)>>4;d=G[j][i]-pr;E[j][i]=abs(d)
            e=(2*E[j][i-1] if i else 0)+((2*E[j-1][i]+(E[j-1][i+1] if i+1<n else 0)) if j else 0);k=min(8,e.bit_length());s=2*d if d>=0 else -2*d-1
            r=0
            while(c[k]<<r)<A[k] and r<14:r+=1
            q=s>>r
            if q<20:bits+=[1]*q+[0]+[(s>>t)&1 for t in range(r-1,-1,-1)]
            else:bits+=[1]*20+[(s>>t)&1 for t in range(15,-1,-1)]
            A[k]+=s;c[k]+=1
            if c[k]>63:A[k]>>=1;c[k]>>=1
    bits+=[0]*(-len(bits)%8);return str(g0)+':'+base64.b64encode(np.packbits(bits).tobytes()).decode()
fb,cb=comp(F),comp(C.astype(int));print('texto',len(fb),len(cb))
t=open(IDX).read();t,k1=re.subn(r"TERR_F='[^']*'","TERR_F='"+fb+"'",t);t,k2=re.subn(r"TERR_C='[^']*'","TERR_C='"+cb+"'",t);assert k1==k2==1;open(IDX,'w').write(t)
np.savez(DAT+'/malla.npz',F=F*Q/100,C=C*QC/100,CU=CU,p=p,PX=PX,H0=H0)
json.dump([[[int(i) for i in a[0]],a[1],a[2],a[3]] for a in ARC],open(DAT+'/arcos.json','w'))
