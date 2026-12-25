import json,sys,numpy as np,collections
D=json.load(open(sys.argv[2] if len(sys.argv)>2 else 'data.json'))['b'];L=json.load(open('w/celdas.json'));A=json.load(open('w/'+sys.argv[1]))
F={1365,2048,2117,2172,2735,836,769,586,648,653,733,1104,1682,1679,899,2419,1725}
pl=lambda m:1 if m<4.9 else 2 if m<8.2 else 3 if m<11.3 else 4
G=collections.defaultdict(list);out=[]
def area(r):return abs(sum(r[i]*r[i+3]-r[i+2]*r[i+1] for i in range(0,len(r)-2,2)))/2
for i,b in enumerate(D):
    a=A[i] if i<len(A) else None
    if not a or not b[2]:continue
    h,rm,y=a;l=L[i][2::3]
    if not h:continue
    ar=area(b[2][0]);g='fijo' if i in F else 'deposito' if b[1]=='deposito' else b[1] if b[1] in('retail','school') else 'nave' if b[1]=='industrial' else 'casa'
    ok=len(l)>=max(2,.3*ar/.5625/6.26)
    if not ok:G[g+' sin medida'].append((0,0,0,0));continue
    ml,md=np.median(l),np.median(y);pl9,pd9=np.percentile(l,90),np.percentile(y,90)
    G[g].append((md-ml,pd9-pl9,h,rm));out.append((abs(md-ml),i,g,b[0],b[3] if len(b)>3 else None,h,rm,round(md,1),round(ml,1),round(float(pd9),1),round(float(pl9),1),len(l),round(ar),pl(ml)))
for g,v in G.items():
    v=np.array(v);e=v[:,0];print(g,len(v),'' if 'sin' in g else 'mediana err med %.2f |err| %.2f; >.8: %d >1.5: %d; >3: %d | p90 sesgo %.2f |err| %.2f >1.2: %d'%(np.median(e),np.mean(abs(e)),(abs(e)>.8).sum(),(abs(e)>1.5).sum(),(abs(e)>3).sum(),np.median(v[:,1]),np.mean(abs(v[:,1])),(abs(v[:,1])>1.2).sum()), np.histogram(e,[-99,-3,-1.5,-.8,-.3,.3,.8,1.5,3,99])[0] if 'sin' not in g else '')
print('i g plantas b3 alero cumbr medDib medLid p90Dib p90Lid n area');
for t in ('casa','nave','fijo','retail','school'):
    q=sorted([o for o in out if o[2]==t],reverse=True)
    for o in q[:9 if t=='casa' else 6]:print(*o[1:])
q=collections.Counter((o[3],o[13]) for o in out if o[2]=='casa' and o[11]>=6);print('plantas dato vs por mediana',sorted(q.items()))
