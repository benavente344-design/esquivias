# Sentidos del callejero de Esri (datos comerciales HERE/TomTom/INSTITUTOS; DirTravel: F a favor de la geometría, T en contra, B ambos), teselas vectoriales públicas. Solo como contraste.
# fl = línea de flecha (solo estas conservan el orden de la geometría para F/T; las de rótulo se dan la vuelta)
# Uso: python3 sentidos_esri.py CARPETA_CACHE salida.json   (pip install mapbox-vector-tile)
import sys,os,math,json,gzip,subprocess,collections;import mapbox_vector_tile as m
from concurrent.futures import ThreadPoolExecutor
C,OUT=sys.argv[1:3];Z=16;os.makedirs(C,exist_ok=True);n=2**Z
tx=lambda lo:(lo+180)/360*n;ty=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
J=[(x,y) for x in range(int(tx(-3.785)),int(tx(-3.750))+1) for y in range(int(ty(40.116)),int(ty(40.088))+1)]
def g(q):
    f=f'{C}/{Z}_{q[1]}_{q[0]}.pbf'
    for _ in range(4):
        if os.path.exists(f):break
        subprocess.run(['curl','-s','-f','-m','40','-o',f,f'https://basemaps.arcgis.com/arcgis/rest/services/World_Basemap_v2/VectorTileServer/tile/{Z}/{q[1]}/{q[0]}.pbf'])
    b=open(f,'rb').read();return q,(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
R=[]
with ThreadPoolExecutor(4) as e:
    for (x,y),b in e.map(g,J):
        T=m.decode(b)
        for k,l in T.items():
            if not k.startswith('Road'):continue
            E=l['extent']
            for F in l['features']:
                P=F['properties'];G=F['geometry']
                if 'DirTravel' not in P or 'Line' not in G['type']:continue
                for li in ([G['coordinates']] if G['type']=='LineString' else G['coordinates']):
                    R.append(dict(capa=k,fl=P.get('_label_class') in(82,83,84,85,86),n=P.get('_name_local') or P.get('_name_global') or P.get('_name') or '',d=P['DirTravel'],p=[[math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+1-b/E)/n)))),(x+a/E)/n*360-180] for a,b in li]))
json.dump(R,open(OUT,'w'));print(len(J),len(R),collections.Counter((r['capa'],r['d']) for r in R))
