"""Altura de ALERO de cada edificio para que la cubierta DIBUJADA dé la mediana del LiDAR del IGN. Uso: aleros.py mapa_real.json celdas.json auditoria.json
celdas.json: por edificio [x,z,altura,…] en coordenadas de juego; auditoria.json: por edificio [alero dibujado, cumbrera, [altura dibujada en cada celda]] (la saca la copia instrumentada).
Deja b[3]=alero en metros y b[0]=plantas coherentes con él. Sin medida (<30 % de la planta con eco): mediana de los 6 vecinos medidos parecidos a menos de 45 m."""
import json,sys,math,collections,numpy as np
m,ce,au=sys.argv[1:4];D=json.load(open(m));B=D['b'];L=json.load(open(ce));A=json.load(open(au))
F={1365,2048,2117,2172,2735,836,769,586,648,653,733,1104,1682,1679,899,2419,1725}
MON={2419:12.6,2172:8.4,2735:3.6,648:8.4,653:4.4,733:4.4,1104:4.4,1679:6.8,899:5.8,586:7.3}# monumentos con modelo propio: alero que da su mediana medida
for i,h in MON.items():B[i][3]=h
S=.75;area=lambda r:abs(sum(r[i]*r[i+3]-r[i+2]*r[i+1] for i in range(0,len(r)-2,2)))/2*S*S
MIN={1:2.55,2:5.45,3:8.0,4:10.7};MAX={1:5.1,2:7.85,3:11,4:14};CAM={1:5.1,2:7.85,3:10.95}
def encaja(f,e):
    f=max(1,min(4,f))
    while f>1 and e<{2:4.7,3:7.5,4:10.3}[f]:f-=1
    while f<4 and e>MAX[f]:f+=1
    return f,round(min(MAX[f],max(MIN[f],e)),1)
ch=collections.Counter();med=[];falta=[];sin=[]
for i,b in enumerate(B):
    r=b[2][0] if b[2] else []
    if i in F or len(r)<8 or b[1] not in('','house','industrial','retail'):continue
    ar=area(r);l=np.array(L[i][2::3]);a=A[i] if i<len(A) else None;ok=len(l)>=max(2,.3*ar/S/S/6.26);h,_,y=a if a else(0,0,[]);y=np.array(y);k=y>1.5
    if ok and h and k.sum()>=.5*len(y):e=float(np.median(l[k])-(np.median(y[k])-h))
    elif ok:e=float(np.median(l))-.5
    else:falta.append((i,ar,r[0]*S,r[1]*S));continue
    if b[1]=='industrial':b[3]=round(min(13.5,max(3,e)),1);med.append((i,ar,r[0]*S,r[1]*S,'n'));continue
    if ar<14 and e<4:b[3]=round(max(2.2,min(3.2,e)),1);ch['caseta']+=1;continue
    f0=b[0] or 1;f,b[3]=encaja(f0,e);b[0]=f;ch[f'{f0}>{f}']+=1;med.append((i,ar,r[0]*S,r[1]*S,f))
for i,ar,x,z in falta:
    b=B[i];n=b[1]=='industrial'
    if ar<14 and not n:b[3]=0;ch['caseta sin']+=1;continue
    f=b[0] or(2 if ar>60 else 1);q=sorted((math.hypot(x-X,z-Z)+12*abs(math.log(max(ar,1)/max(a,1))),j) for j,a,X,Z,g in med if (g=='n')==n and(n or g==f) and math.hypot(x-X,z-Z)<(120 if n else 45))[:6]
    if len(q)>1:e=float(np.median([B[j][3] for _,j in q]))
    else:e={1:3.2,2:6.1,3:8.9,4:11.6}[f] if not n else 6;ch['sin vecinos']+=1
    b[3]=round(e,1);sin.append(i)
    if not n:b[0]=f
json.dump(D,open(m,'w'),ensure_ascii=False,separators=(',',':'));print(sorted(ch.items()),'por vecinos',len(sin))
json.dump(sin,open('w/sin.json','w'))
