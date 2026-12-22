# Sentidos reales de las calles (OpenStreetMap, ODbL). Baja antes: api.openstreetmap.org/api/0.6/map?bbox=-3.785,40.088,-3.750,40.116 -> map.osm. Escribe ow.json: 1/-1/0 por cada tramo de roads (4º campo en mapa_real.json)
import xml.etree.ElementTree as E,json,math,collections,sys
r=E.parse('map.osm').getroot();N={n.get('id'):(float(n.get('lat')),float(n.get('lon'))) for n in r.iter('node')}
kx=math.cos(math.radians(40.1))*111320;kz=-110950;A,B=320806.5710088004,4449538.458234999
S=collections.defaultdict(list);nw=0
for w in r.iter('way'):
    t={g.get('k'):g.get('v') for g in w.iter('tag')}
    if 'highway' not in t or t['highway'] in('footway','steps','path'):continue
    o={'yes':1,'-1':-1}.get(t.get('oneway'),0)
    if t.get('junction')=='roundabout' and not o:o=1
    p=[N[q.get('ref')] for q in w.iter('nd') if q.get('ref') in N];p=[(b*kx+A,a*kz+B) for a,b in p]
    for a,b in zip(p,p[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L<.01:continue
        s=(a,((b[0]-a[0])/L,(b[1]-a[1])/L),L,o,t.get('name'))
        for k in {(int((a[0]+(b[0]-a[0])*u)//30),int((a[1]+(b[1]-a[1])*u)//30)) for u in [i/max(1,int(L/10)) for i in range(int(L/10)+1)]}:S[k].append(s)
F='/home/user/esquivias/herramientas/mapa_real.json';D=json.load(open(F));out=[];bad=[]
for ro in D['roads']:
    c,n,p=ro[:3];v=collections.Counter();tot=0
    for i in range(2,len(p),2):
        a=p[i-2:i];d=(p[i]-a[0],p[i+1]-a[1]);L=math.hypot(*d)
        if L<.1:continue
        for u in [.25,.5,.75]:
            x,z=a[0]+d[0]*u,a[1]+d[1]*u;best=None
            for ix in(-1,0,1):
                for iz in(-1,0,1):
                    for s in S.get((int(x//30)+ix,int(z//30)+iz),()):
                        q=(x-s[0][0])*s[1][0]+(z-s[0][1])*s[1][1];q=min(max(q,0),s[2]);e=math.hypot(x-s[0][0]-s[1][0]*q,z-s[0][1]-s[1][1]*q);co=(d[0]*s[1][0]+d[1]*s[1][1])/L
                        if abs(co)>.8 and (best is None or e<best[0]):best=(e,s[3]*(1 if co>0 else -1))
            tot+=L
            if best and best[0]<6:v[best[1]]+=L
            else:v['x']+=L
    k,w=v.most_common(1)[0] if v else ('x',0);o=k if k in(1,-1) and w>tot*.6 else 0;out.append(o)
    if k=='x' or w<tot*.6:bad.append((c,D['names'][n] if n>=0 else '',dict(v)))
print(collections.Counter(out),len(bad),[b[:2] for b in bad][:40])
print(collections.Counter((ro[0],o) for ro,o in zip(D['roads'],out)))
json.dump(out,open('ow.json','w'))
