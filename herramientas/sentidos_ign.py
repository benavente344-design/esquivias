# Sentidos oficiales de las calles: IGN, Redes de Transporte (IGR-RT, CC-BY 4.0 scne.es), por WFS INSPIRE.
# Uso: python3 sentidos_ign.py CARPETA_CACHE salida.json   (se puede cortar y repetir: guarda cada tanda)
# salida: [{id, sen (1 a favor de la geometría, -1 en contra, 0 ambos, null sin dato), fecha, nombre, cls (vía), p:[[lat,lon],…]}]
# El sentido está en tn:TrafficFlowDirection. Por recuadro da 503; por identificador, sí: TN_TRAFFICFLOWDIRECTION_SENT_<id del RoadLink sin VIAL_>
import sys,os,re,json,time,subprocess
C,OUT=sys.argv[1:3];os.makedirs(C,exist_ok=True)
U='https://servicios.idee.es/wfs-inspire/transportes?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&'
BB='BBOX=40.088,-3.785,40.116,-3.750,urn:ogc:def:crs:EPSG::4326'
def pide(q,f,ok,n=8):
    f=os.path.join(C,f)
    if os.path.exists(f):return open(f).read()
    for i in range(n):
        subprocess.run(['curl','-s','-m','100','-o',f+'.t',U+q]);t=open(f+'.t',errors='replace').read() if os.path.exists(f+'.t') else ''
        if ok in t:os.rename(f+'.t',f);return t
        time.sleep(1+2*i)
    return ''
L={};s=0;N=100
while 1:
    t=pide(f'TYPENAMES=tn-ro:RoadLink&{BB}&COUNT={N}&STARTINDEX={s}',f'rl{N}_{s}.xml','<wfs:FeatureCollection')
    if not t:sys.exit(f'el IGN no responde en la tanda {s}: vuelve a lanzarlo')
    m=re.findall(r'<tn-ro:RoadLink .*?</tn-ro:RoadLink>',t,re.S)
    for r in m:
        i=re.search(r'gml:id="TN-RO_ROADLINK_VIAL_(\w+?)"',r).group(1);p=re.search(r'<gml:posList[^>]*>([^<]+)',r).group(1).split()
        L[i]=dict(id=i,sen=None,fecha=re.search(r'beginLifespanVersion[^>]*>([\d-]+)',r).group(1),p=[[float(p[k]),float(p[k+1])] for k in range(0,len(p)-1,2)])
    print('tramos',s,len(m),flush=True);s+=N
    if len(m)<N:break
# sentido: tandas de 20 ids; si una falla, de uno en uno
ids=sorted(L);V={}
def lee(t):
    for r in re.findall(r'<tn:TrafficFlowDirection .*?</tn:TrafficFlowDirection>',t,re.S):
        i=re.search(r'gml:id="TN_TRAFFICFLOWDIRECTION_SENT_(\w+?)"',r).group(1);d=re.search(r'<tn:direction[^>]*href="([^"]*)"',r)
        V[i]=(d.group(1).split('/')[-1] if d else '',re.search(r'beginLifespanVersion[^>]*>([\d-]+)',r).group(1))
for f in os.listdir(C):
    if f.startswith('se_') and f.endswith('.xml'):lee(open(os.path.join(C,f)).read())
falta=[i for i in ids if i not in V]
for G in (25,5,1):   # el servicio corta a ratos con 503: tandas cada vez más pequeñas
    falta=[i for i in ids if i not in V]
    for k in range(0,len(falta),G):
        g=falta[k:k+G];t=pide('TYPENAMES=tn:TrafficFlowDirection&RESOURCEID='+','.join('TN_TRAFFICFLOWDIRECTION_SENT_'+i for i in g),f'se_{G}_{g[0]}.xml','<wfs:FeatureCollection',4 if G>1 else 6);t and lee(t)
    print('tandas de',G,': hay',len(V),'de',len(ids),flush=True)
M={'inDirection':1,'inOppositeDirection':-1,'bothDirections':0}
for i in ids:
    if i in V:L[i]['sen']=M.get(V[i][0]);L[i]['crudo']=V[i][0];L[i]['fechaS']=V[i][1]
json.dump([L[i] for i in ids],open(OUT,'w'))
import collections;print(len(L),collections.Counter((x.get('crudo'),x['sen']) for x in L.values()))
