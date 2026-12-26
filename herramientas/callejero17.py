#!/usr/bin/env python3
"""Corrige nombres del callejero. Uso: aplica.py CARPETA|mapa_real.json [--dudas]
Cada tramo se busca por nombre viejo + primer y ultimo punto (no por indice, 1 m de margen).
Si alguno no casa exactamente una vez, no escribe nada y sale con error.
Sin --dudas solo entra lo que confirman Google y CartoCiudad (IGN/Catastro)."""
import json,os,sys
a=[x for x in sys.argv[1:] if x!='--dudas'];F=a[0] if a else '.'
if os.path.isdir(F):F=os.path.join(F,'mapa_real.json')
T=[ # viejo, nuevo, x0,z0, x1,z1
('Calle de la Liebre','Calle de la Perdiz',328.9,-231.4,385.4,-228.3),
('Calle de la Liebre','Calle de la Perdiz',385.4,-228.3,391.2,-270.4),
('Calle de la Perdiz','Calle de la Liebre',385.4,-228.3,348.9,-257.5),
('Camino de Madrid','Calle del Guadatén',71.9,-576.2,91.5,-652.6),
('Camino de Madrid','Calle del Guadatén',91.5,-652.6,129.6,-643.8),
('Camino de Madrid','Calle del Guadatén',129.6,-643.8,110.7,-566.6),
('Calle de la Fuentecilla','Calle de Palomeque',-624.5,-599.6,-524.8,-580.8),
('Calle de Numancia','Calle de las Ánimas',359.1,-39.3,340.6,-41.8),
('Calle de Numancia','Calle de las Ánimas',340.6,-41.8,285,-11.4),
('Calle de Pablo Ruiz Picasso','Calle de Salvador Dalí',373.8,362.6,445.9,302),
('','Calle de Joan Miró',359,403.7,373.8,362.6),
('','Calle de La Rioja',-615.8,807.1,-597.8,1047.5),
('','Calle de La Rioja',-674.1,813,-615.8,807.1),
('','Calle de La Rioja',-631.1,630.2,-615.8,807.1),
('','Calle de Cataluña',-832.3,273.5,-674.2,655.9),
('','Calle de Lope de Rueda',298.4,-323.2,334.2,-249.1),
('','Calle de Lope de Rueda',283.6,-351.5,298.4,-323.2),
('','Calle del Conde de Lemos',298.4,-323.2,250.3,-299.3),
('','Calle del Cerro de Santa Bárbara',95.8,-244.7,160,-256.2),
]
# nombre entero: viejo, nuevo, cuantos tramos tiene que haber
G=[('Calle de Amirén','Calle de Ahirén',2),('Calle de Valdefuente','Calle de Valdelafuente',5),
('Camino de los Monjes','Camino de los Montes',3)]
U=[ # una sola fuente
('','Calle de Andalucía',-564.2,583.3,-832.3,273.5),
('','Calle de Euskadi',-615.8,807.1,-490,794.8),
('','Calle de Pedro Laínez',250.3,-299.3,290.3,-218),
('','Calle de Juana Gaitán',250.3,-299.3,245.5,-192),
('','Calle de Asturias',529.9,653.6,459.1,848),
]
if '--dudas' in sys.argv:T=T+U
# calles que faltan (foto aerea del IGN + Google; no estan en OSM). '*' = tiene que existir ya ese vertice
C=[('unclassified',['*',-597.8,1047.5,-590.6,1059.4,-540,1056.8,-472.5,1049.3,-438.8,1046.3]),
('track',['*',-334.9,803.6,-318.8,817.5,-303,824.4,-275,824.4,-267.2,817.5,-225,793.1,-184.4,763.4,'*',-160.2,746.4]),
('track',[-275,824.4,-303.1,854.1,-331.3,874.4,-350,890,-358.8,901.6,-380.6,931.3,-396,965.6,-427.5,1034.4,-438.8,1046.3])]
D=json.load(open(F,encoding='utf8'));N=D['names'];R=D['roads'];mal=[];pon=[];nom=lambda r:N[r[1]] if r[1]>=0 else ''
cerca=lambda p,i,x,z:abs(p[i]-x)<=1 and abs(p[i+1]-z)<=1
for v,n,x0,z0,x1,z1 in T:
    c=[i for i,r in enumerate(R) if nom(r)==v and cerca(r[2],0,x0,z0) and cerca(r[2],len(r[2])-2,x1,z1)]
    if len(c)!=1:mal.append(f'{v or "(sin nombre)"} -> {n} @{x0},{z0}: {len(c)} tramos')
    else:pon.append((c[0],n))
for v,n,k in G:
    c=[i for i,r in enumerate(R) if nom(r)==v]
    if len(c)!=k:mal.append(f'{v} -> {n}: {len(c)} tramos, esperaba {k}')
    pon+=[(i,n) for i in c]
if len({i for i,_ in pon})!=len(pon):mal.append('un tramo sale dos veces')
V=[(r[2][i],r[2][i+1]) for r in R for i in range(0,len(r[2]),2)];nue=[]
for c,p in C:
    q=[];f=False;p=iter(p)
    for x in p:
        if x=='*':f=True;continue
        z=next(p)
        if f:
            m=[v for v in V if abs(v[0]-x)<=1 and abs(v[1]-z)<=1]
            if len(set(m))!=1:mal.append(f'calle nueva: {len(set(m))} vertices en {x},{z}')
            else:x,z=m[0]
        q+=[x,z];f=False
    if any(r[0]==c and r[2]==q for r in R):mal.append(f'calle nueva ya puesta @{q[0]},{q[1]}')
    nue.append([c,-1,q])
if mal:sys.exit('NO CASA, no se escribe nada:\n '+'\n '.join(mal))
for i,n in pon:
    if n not in N:N.append(n)
    R[i][1]=N.index(n)
R+=nue
t=open(F,encoding='utf8').read();O=json.loads(t)
esp=json.dumps(O,ensure_ascii=False,separators=(',',':'))
json.dump(D,open(F,'w',encoding='utf8'),ensure_ascii=not any(ord(c)>127 for c in t),separators=(',',':') if t.strip()==esp else None)
print(len(pon),'tramos renombrados y',len(nue),'calles nuevas en',F)
