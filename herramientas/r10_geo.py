# comun: proyección del mapa y ajuste de una fuente de vías (lista de líneas con sentido) sobre roads
import math,collections
kx=math.cos(math.radians(40.1))*111320;kz=-110950;A,B=320806.5710088004,4449538.458234999
XY=lambda la,lo:(lo*kx+A,la*kz+B)
LL=lambda x,z:((z-B)/kz,(x-A)/kx)
class Red:
    def __init__(s,L):   # L: [(pts[(x,z)], o, dato)]
        s.S=collections.defaultdict(list)
        for p,o,t in L:
            for a,b in zip(p,p[1:]):
                l=math.hypot(b[0]-a[0],b[1]-a[1])
                if l<.01:continue
                q=(a,((b[0]-a[0])/l,(b[1]-a[1])/l),l,o,t);n=int(l/10)+1
                for k in {(int((a[0]+(b[0]-a[0])*i/n)//30),int((a[1]+(b[1]-a[1])*i/n)//30)) for i in range(n+1)}:s.S[k].append(q)
    def en(s,x,z,ux,uz,r=6,cos=.8):
        best=None
        for ix in(-1,0,1):
            for iz in(-1,0,1):
                for q in s.S.get((int(x//30)+ix,int(z//30)+iz),()):
                    u=min(max((x-q[0][0])*q[1][0]+(z-q[0][1])*q[1][1],0),q[2]);e=math.hypot(x-q[0][0]-q[1][0]*u,z-q[0][1]-q[1][1]*u);co=ux*q[1][0]+uz*q[1][1]
                    if e<r and abs(co)>cos and(best is None or e<best[0]):best=(e,q[3]*(1 if co>0 else -1) if q[3] is not None else None,q[4])
        return best
    def voto(s,p,r=6):   # p plano [x,z,…] → (sentido mayoritario, parte cubierta, reparto, datos)
        v=collections.Counter();T=collections.Counter();tot=0
        for i in range(2,len(p),2):
            d=(p[i]-p[i-2],p[i+1]-p[i-1]);L=math.hypot(*d)
            if L<.1:continue
            n=max(3,int(L/4))
            for k in range(n):
                u=(k+.5)/n;b=s.en(p[i-2]+d[0]*u,p[i-1]+d[1]*u,d[0]/L,d[1]/L,r);tot+=L/n
                if b:v[b[1]]+=L/n;T[b[2]]+=L/n
        if not v:return None,0,{},[]
        k,w=v.most_common(1)[0];return k,w/tot,{a:round(c/tot,2) for a,c in v.items()},[t for t,_ in T.most_common(2)]
