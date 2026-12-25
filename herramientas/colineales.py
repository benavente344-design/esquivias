#!/usr/bin/env python3
# colineales.py mapa_real.json [tolerancia m] : quita de los contornos los puntos que caen en mitad de un muro recto.
# Partían la fachada en tramos de menos de 2,1 m, que salen ciegos. No toca índices de D.b ni el primer punto del anillo.
import json,sys,math
p=sys.argv[1];T=float(sys.argv[2]) if len(sys.argv)>2 else .06
M=json.load(open(p));n=t=e=0
def dist(q,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dz)
    if L<1e-6:return 9
    s=((q[0]-a[0])*dx+(q[1]-a[1])*dz)/L
    return abs((q[0]-a[0])*dz-(q[1]-a[1])*dx)/L if 0<s<L else 9
for b in M['b']:
    ch=0
    for k,r in enumerate(b[2]):
        P=[r[i:i+2] for i in range(0,len(r)-1,2)];t+=len(P)
        if len(P)<5:continue
        O=[P[0]];i=0
        while i<len(P)-1:
            j=i+1
            while j+1<len(P) and j-i<12 and all(dist(P[m],P[i],P[j+1])<T for m in range(i+1,j+1)):j+=1
            O.append(P[j]);i=j
        if len(O)>=4 and len(O)<len(P):n+=len(P)-len(O);ch=1;b[2][k]=[v for q in O for v in q]
    e+=ch
json.dump(M,open(p,'w'),ensure_ascii=False,separators=(',',':'))
print('puntos',t,'quitados',n,'edificios',e)
