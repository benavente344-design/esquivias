# celdas LiDAR por edificio en coordenadas de juego (.75) -> w/celdas.json
import json,math,numpy as np,shapely,pyproj
from shapely.geometry import Polygon
t=open('/tmp/esq/alturas/w/dl/m.asc',encoding='latin1').read();t=t[t.index('ncols'):].split('\n');k6=6 if 'dx' in t[4] else 5;h={l.split()[0]:float(l.split()[1]) for l in t[:k6]};h.setdefault('dx',h.get('cellsize'));h.setdefault('dy',h.get('cellsize'));nc,nr=int(h['ncols']),int(h['nrows']);v=[]
for l in t[k6:]:
    if l.startswith('--'):break
    if 'NODATA' not in l.upper():v+=l.split()
a=np.array(v[:nc*nr],float).reshape(nr,nc);x0,y0,dx,dy=h['xllcorner'],h['yllcorner'],h['dx'],h['dy'];print(h,a.shape,a.min(),a.max())
T=pyproj.Transformer.from_crs(4326,25830,always_xy=True);kx=math.cos(math.radians(40.1))*111320;kz=-110950;A,B=320806.5710088004,4449538.458234999
G=np.array([[x,z,1] for x in(-1500,0,1500) for z in(-1500,0,1500)],float);W=np.array([T.transform((x-A)/kx,(z-B)/kz) for x,z,_ in G]);W=np.c_[W+[-1.2,0],np.ones(9)]
M=np.linalg.lstsq(W,G[:,:2],rcond=None)[0];J,I=np.nonzero(a>1.5);C=np.c_[x0+(I+.5)*dx,y0+(nr-J-.5)*dy,np.ones(len(I))]@M;H=a[J,I]
np.savez('w/cel.npz',C=C,H=H)
tr=shapely.STRtree(shapely.points(C));D=json.load(open('mapa_real.json'));o=[]
for b in D['b']:
    r=b[2][0] if b[2] else []
    if len(r)<8:o.append([]);continue
    P=Polygon(list(zip(r[::2],r[1::2])))
    P=P if P.is_valid else P.buffer(0);P=Polygon(P.exterior,[list(zip(q[::2],q[1::2])) for q in b[2][1:] if len(q)>=8]) if P.geom_type=='Polygon' else P
    k=tr.query(P if P.is_valid else P.buffer(0),predicate='contains');o.append([round(float(c),2) for i in k for c in(C[i,0]*.75,C[i,1]*.75,H[i])])
json.dump(o,open('w/celdas.json','w'),separators=(',',':'));print(sum(map(len,o))//3, C.min(0),C.max(0))
