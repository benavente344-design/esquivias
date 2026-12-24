# ¿Queda alguien atrapado? Uso: python3 sentidos_red.py data.json   Monta el mismo grafo que index.html y busca lo que no pertenece al mayor componente fuertemente conexo
import sys,json,math,collections;sys.setrecursionlimit(99999)
D=json.load(open(sys.argv[1]));K=D.get('k',1);DR={'secondary','tertiary','residential','unclassified','unknown','service','living_street'}
if len(sys.argv)>2:DR=set(sys.argv[2].split(','))
import re
vk=lambda x,z:(math.floor(x*2+.5),math.floor(z*2+.5));C=collections.Counter()
for ro in D['roads']:
    if ro[0] in DR:
        p=ro[2]
        for i in range(0,len(p),2):C[vk(p[i],p[i+1])]+=2 if i in(0,len(p)-2) else 1
E=[];A=collections.defaultdict(list)
for q,ro in enumerate(D['roads']):
    if ro[0] not in DR:continue
    p=ro[2];st=0
    for i in range(2,len(p),2):
        if i==len(p)-2 or C[vk(p[i],p[i+1])]>=2:
            s=p[st:i+2];L=sum(math.hypot(s[k]-s[k-2],s[k+1]-s[k-1]) for k in range(2,len(s),2));st=i
            if L>.5:E.append((vk(*s[:2]),vk(*s[-2:]),L,(ro[3] if len(ro)>3 else 0) or 0,q))
for n,(a,b,L,o,q) in enumerate(E):
    if o>=0:A[a].append(b)
    if o<=0:A[b].append(a)
N={v for e in E for v in e[:2]};G=collections.defaultdict(list)
for a in A:
    for b in A[a]:G[b].append(a)
def al(g,s):
    v={s};Q=[s]
    while Q:
        for w in g[Q.pop()]:
            if w not in v:v.add(w);Q.append(w)
    return v
U=collections.defaultdict(list)
for a,b,*_ in E:U[a].append(b);U[b].append(a)
best=set();S=set(N)
while S:
    s=next(iter(S));c=al(A,s)&al(G,s);S-=c
    if len(c)>len(best):best=c
s=next(iter(best));sal=al(A,s);ent=al(G,s);com=al(U,s)
nm=lambda q:D['names'][D['roads'][q][1]] if D['roads'][q][1]>=0 else D['roads'][q][0]
print('nudos',len(N),'conectados',len(com),'red principal',len(best),'· único',sum(e[3]!=0 for e in E),'de',len(E))
for t,Z in(('no se puede SALIR',(com-ent)),('no se puede ENTRAR',(com-sal))):
    print(t,len(Z),sorted({(nm(e[4]),e[4],e[3],round(e[0][0]/2/K),round(e[0][1]/2/K),round(e[1][0]/2/K),round(e[1][1]/2/K)) for e in E if e[0] in Z or e[1] in Z}))
