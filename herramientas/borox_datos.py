"""Mapa de Borox para el juego. Uso: borox_datos.py DATOS [SALIDA]   (python3, numpy, scipy, shapely, pyproj)
DATOS lleva lo descargado (osm.json, edif.json...). Escribe borox_real.json (metros reales, como mapa_real.json) y borox.json (juego a 0,75, mismas claves que data.json)."""
import json,math,sys,os,subprocess,numpy as np,pyproj
from collections import Counter
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
H='/home/user/esquivias/herramientas'
DAT=sys.argv[1];OUT=sys.argv[2] if len(sys.argv)>2 else '.'
# Mismo marco que las calles de mapa_real.json (0,1 m de error; google.js aJ va en UTM sin girar y aquí se iría 33 m): UTM30 ETRS89 y luego el giro de campos.py y relieve.py
OX,OY=434585.6,4439582.5;MF=np.array([[1.00101419,-.00867488],[.00862479,1.00384197]]);MI=np.linalg.inv(MF);TR=pyproj.Transformer.from_crs(4326,25830,always_xy=True)
def aJ(la,lo):
    e,n=TR.transform(lo,la);x,z=MI@(e-OX,OY-n);return round(float(x),1),round(float(z),1)
ZONA=(300,1587,3950,5750)# rectángulo real que cubre la zona de Borox
EMP=(643.6,1586.8)# punto donde acaba hoy la carretera TO-2437 del mapa de Esquivias
rd=lambda f:json.load(open(DAT+'/'+f))
O=rd('osm.json')['elements'];N={e['id']:aJ(e['lat'],e['lon']) for e in O if e['type']=='node'};W={e['id']:e for e in O if e['type']=='way'};T=lambda e:e.get('tags',{})
D=dict(names=[],roads=[],b=[],land=[],pois=[],shops=[]);CAJ=box(*ZONA)
nom=lambda n:-1 if not n else (D['names'].index(n) if n in D['names'] else (D['names'].append(n),len(D['names'])-1)[1])
fl=lambda P:[round(v,1) for p in P for v in p]
VIA={'secondary_link':'secondary','tertiary_link':'tertiary','steps':'footway','construction':None}
for e in W.values():
    t=T(e);c=t.get('highway');c=VIA.get(c,c)
    if not c:continue
    P=[N[i] for i in e['nodes'] if i in N]
    if len(P)<2:continue
    g=LineString(P).intersection(CAJ)
    for q in getattr(g,'geoms',[g]):
        if q.geom_type!='LineString' or q.length<3:continue
        P=list(q.coords);o=t.get('oneway');r=[c,nom(t.get('name')),0]
        if o=='-1':P=P[::-1]
        if c=='tertiary' and math.dist(P[0],EMP)<30:P[0]=EMP
        elif c=='tertiary' and math.dist(P[-1],EMP)<30:P[-1]=EMP
        r[2]=fl(P)
        if o in('yes','-1'):r.append(1)
        D['roads'].append(r)
LND={'farmland':'farmland','orchard':'orchard','vineyard':'orchard','industrial':'industrial','cemetery':'cemetery','park':'park','playground':'playground','pitch':'pitch','stadium':'stadium','school':'school'}
for e in W.values():
    t=T(e);k=next((LND[t[a]] for a in('landuse','leisure','amenity') if t.get(a) in LND),None)
    if not k or 'building' in t or e['nodes'][0]!=e['nodes'][-1]:continue
    q=Polygon([N[i] for i in e['nodes']]).buffer(0).intersection(CAJ)
    for q in getattr(q,'geoms',[q]):
        if q.geom_type=='Polygon' and q.area>20:D['land'].append([k,[fl(q.exterior.coords)]])
# repaso a ojo contra la ortofoto (PNOA) y el LiDAR: huellas que en la foto son patio, solar, huerto o campo de fútbol (sitio y superficie), y casas que faltaban
SOBRA=[[1802.8,3665.7,109],[2003.8,3449.6,81],[2379.3,3027.5,12743],[2174.5,3839.7,299],[2164.3,3780.4,140],[2195.0,3715.0,176],[2118.8,3766.1,186],[2101.0,3693.2,91],[2088.3,3813.4,112],[2281.6,3678.2,204],[2484.1,3596.7,102],[2583.4,3754.2,62],[648.8,2308.0,79],[1917.1,3736.9,2652]]
CASAS=[[1682,3229,1696,3246,2],[1683.6,3280,1695.4,3292.6,2],[1592,3331,1608,3343,1],[1624.6,3360,1640,3368.6,2],[1596,3415,1610,3426,2],[1657,3423,1668.6,3441,2],[1765,3367,1778,3385,2],[1796,3365,1804.4,3383,2],[1795,3398.4,1805.4,3408.4,2],[1764,3448,1779.4,3459.4,2],[1797,3441,1807.4,3452,2],[1685,3449,1697,3460.6,2],[1685,3490,1700,3506.4,1],[1680,3514.4,1702.6,3529,1],[1793.4,3505,1809.4,3523,2],[1766,3548.6,1781.4,3559.6,2],[1843,3170,1855,3182,1],[2184.4,3754,2196.4,3769,2]]# solo se ven en la foto (x0,z0,x1,z1,plantas por la sombra)
LIDAR=[[2552.8,2927.5,2579.8,2932.9,2581.4,2924.7,2554.4,2919.4,1],[1702.3,3036.6,1667.7,3007.5,1660.7,3015.8,1695.3,3045.0,2],[2691.4,3156.5,2699.3,3132.2,2682.6,3126.8,2674.7,3151.1,2],[2319.7,3316.7,2295.2,3323.0,2298.4,3335.2,2322.8,3328.8,1],[2176.1,3379.9,2165.6,3359.1,2153.8,3365.1,2164.3,3385.8,2],[2300.3,3361.5,2300.3,3370.2,2311.5,3370.2,2311.5,3361.5,2],[2441.7,3386.4,2441.6,3375.2,2432.9,3375.3,2433.0,3386.5,2],[1825.4,3388.0,1825.6,3404.2,1836.8,3404.1,1836.7,3387.9,1],[2679.8,3511.0,2672.8,3540.1,2681.4,3542.2,2688.5,3513.1,2],[2656.7,3518.0,2656.7,3534.1,2662.5,3534.1,2662.5,3518.0,3],[2647.5,3545.0,2660.4,3540.6,2657.5,3532.2,2644.6,3536.6,3],[2515.2,3633.9,2515.3,3655.1,2529.1,3654.9,2528.9,3633.8,2],[2541.2,3643.0,2534.8,3632.9,2524.6,3639.3,2531.1,3649.4,3],[1843.3,3714.4,1843.3,3725.6,1854.5,3725.6,1854.5,3714.4,1],[2294.7,3718.8,2301.9,3738.3,2318.5,3732.1,2311.2,3712.6,2],[2132.4,3753.1,2132.3,3741.9,2121.1,3742.0,2121.1,3753.2,2],[1972.6,3778.6,1968.7,3796.6,1979.8,3799.0,1983.7,3781.0,3],[2216.7,3791.5,2190.7,3781.3,2182.4,3802.6,2208.4,3812.7,2],[2452.8,3831.1,2466.2,3824.1,2461.6,3815.5,2448.2,3822.5,3],[2217.1,3828.9,2229.2,3840.4,2236.3,3833.0,2224.2,3821.4,1],[2235.5,3916.9,2220.3,3889.2,2203.0,3898.7,2218.2,3926.4,2],[2247.6,3911.9,2235.4,3894.0,2224.4,3901.6,2236.6,3919.5,3],[1822.4,3904.1,1822.5,3915.3,1831.2,3915.2,1831.1,3904.0,1],[1515.0,3911.7,1515.1,3925.4,1531.3,3925.3,1531.2,3911.7,1],[1866.3,3912.8,1859.1,3926.5,1864.8,3929.5,1872.1,3915.9,2],[2117.3,4038.7,2108.6,4038.8,2108.7,4050.0,2117.4,4049.9,1],[2341.9,4126.5,2342.0,4137.5,2348.0,4137.5,2347.9,4126.5,2],[2403.3,4147.2,2403.2,4128.5,2384.4,4128.7,2384.6,4147.3,3],[2778.3,4828.3,2817.2,4823.4,2816.4,4816.9,2777.5,4821.8,3]]# las ve el LiDAR y las confirma la foto (4 esquinas, plantas por la altura)
MAN=json.loads(r'''{
"usos":[
["plaza",[[2220.0,3779.0,2261.0,3760.0,2267.0,3780.0,2270.0,3792.0,2248.0,3798.0,2252.0,3819.0,2250.0,3822.0,2212.0,3784.0,2220.0,3779.0]]],
["pitch",[[2309.0,2964.0,2368.0,2982.0,2356.0,3024.0,2296.0,3008.0,2309.0,2964.0]]]],
"shops":[
["The Corner",2370.0,3768.6,"bar"],
["Waikiki",2410.4,3788.6,"bar"],
["Bar Sorbete",2313.3,3789.7,"bar"],
["La Morera",2009.9,3421.4,"bar"],
["Hogar del Pensionista",2408.2,3721.8,"bar"],
["Restaurante La Taurina",2358.7,3889.1,"bar","meson"],
["Pizzería Mediterránea",2272.0,3984.2,"bar"],
["Bazar Alimentación",2460.1,3869.6,"tienda"],
["Turkesh kebab",2437.4,3636.8,"bar","kebab"],
["Supermercado La Despensa",2397.2,3397.1,"tienda","super"],
["Porcelanas Pavón",2455.2,3324.0,"tienda"],
["Le Bellas Shop",1950.4,3570.4,"tienda"],
["Frutas y verduras",2267.5,3862.0,"tienda","fruta"],
["La Despensa Express",2437.6,3387.0,"tienda","super"],
["Supermercados Dia",2416.1,3744.8,"tienda","super"],
["Chuches Azuquitar",2301.8,3853.2,"tienda","chuches"],
["Supermercados El Tostadero",2337.6,3803.7,"tienda","super"],
["Master Cadena",2380.5,3523.0,"tienda"],
["Cocinas Pama",2028.2,3400.5,"tienda"],
["Ferretería Sánchez Rojas",2434.8,3836.0,"tienda","ferre"],
["El Rincón de Pablo",2215.5,3769.7,"bar"],
["Farmacia",2317.0,3736.2,"farmacia"],
["Gema Martín",2447.6,3746.9,"peluqueria","pelu"],
["Peluquería Color's",2419.9,3569.3,"peluqueria","pelu"],
["Santander",2207.7,3792.3,"banco","santander"],
["Autolavados El Pavo",2482.4,3283.6,"servicio"],
["Talleres Metálicos Acc",2452.6,3911.4,"taller"],
["MADIAUTO",2453.3,3908.1,"taller"],
["Panadería El Foro",2278.2,3852.2,"tienda"],
["Cafetería La Sevillana",2432.5,3842.6,"bar"],
["PMH Motorsport",1329.6,2692.2,"taller"],
["Bricotubo",1331.1,2663.7,"taller","nave"],
["Puertas Metálicas del Tajo",1377.0,2566.9,"taller","nave"],
["Repair Box",1392.0,2688.5,"taller"],
["Azuquitar Eventos",1392.5,2587.6,"servicio"],
["Interpack",1414.6,2616.5,"taller","nave"],
["Udope 4x4",1421.7,2624.9,"taller"],
["Suministros Mano",1427.8,2635.0,"taller","nave"],
["Steinbox",1495.9,2872.4,"taller","nave"],
["LMA Manufacturing",1551.1,2863.5,"taller","nave"],
["Polyester Borox",1560.9,2803.8,"taller","nave"],
["Estudio de cocinas Berco",1614.2,2886.8,"taller","nave"],
["Vasomadrid",1619.0,3069.1,"taller","nave"],
["Recuperaciones Gil",1654.9,3185.2,"taller","campa"],
["Desguaces Borox",1664.2,3133.9,"taller","campa"],
["Ketydul",1723.8,2984.6,"taller","nave"],
["Soletes",2337.4,3753.7,"servicio","colegio"]],
"pois":[
["Ayuntamiento",2204.0,3779.0],
["Iglesia de Nuestra Señora de la Asunción",2262.0,3805.0],
["Ermita de Nuestra Señora de la Salud",2759.0,3752.0],
["CEIP Nuestra Señora de la Salud",2484.0,3846.0],
["Educación Infantil",2502.0,4214.0],
["Centro de Salud",2676.0,3381.0],
["Plaza de Toros",2440.0,4350.0],
["Campo de fútbol",2338.0,2993.0],
["Pabellón",2481.0,3254.0],
["Piscina municipal",2522.0,3233.0],
["Piscina cubierta",2508.0,3254.0],
["Casa de la Cultura",2450.0,3529.0],
["Biblioteca",2453.0,3539.0],
["Guardia Civil",2502.0,3352.0],
["Antiguo Cine",2334.0,3760.0],
["Antigua Bodega",2159.0,3820.0],
["Casa de Domingo Ortega",2218.0,3880.0],
["Casa de los Coroneles",1944.0,3754.0],
["Casa de los Pinos",1900.0,3691.0],
["Pasadizo de Juan Bolitas",2340.0,3692.0],
["Cementerio",2866.0,3836.0],
["Punto limpio",3010.0,3884.0],
["Báscula municipal",1345.0,2955.0],
["Plaza de la Constitución",2236.0,3785.0],
["Parada de autobús",2409.0,3712.0]],
"singulares":[
["Iglesia de la Asunción",2270,3805,{"alto":9.2,"torre":[2268,3795,27],"fotos":"tuscasasrurales.com y Wikimedia Commons (R. Ojeda), sin abrir las fotos"}],
["Ayuntamiento",2202,3779,{"alto":8.5,"plantas":2,"arcos":"planta baja abierta en arcos sobre la entrada a la plaza; gran balcón encima","fotos":"turismocastillalamancha.es, ficha plaza-de-la-constitucion-de-borox-102064"}],
["Ermita de la Salud",2764,3754,{"alto":9.1,"maximo":13.3,"punto_alto":[2763,3753]}],
["CEIP Nuestra Señora de la Salud",2486,3851,{"alto":8.7,"maximo":11.3}],
["Educación Infantil",2510,4207,{"alto":4.3,"maximo":5.8}],
["Centro de Salud",2676,3381,{"alto":4.8}],
["Casa de la Cultura y biblioteca",2456,3539,{"alto":8.6,"maximo":9.8}],
["Pabellón y piscina cubierta",2479,3227,{"alto":9.2,"maximo":9.9}],
["Plaza de Toros",2483,4343,{"alto":5.9,"nota":"maximo del graderio; ruedo a 0"}],
["Casa de los Coroneles",1951,3775,{"alto":7.6,"maximo":9.2}],
["Casa de Domingo Ortega",2220,3894,{"alto":6.5,"maximo":7.8}]],
"dudosos":[
["Gala Pub",2405.8,3685.9,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Muebles Borox L",2150.2,3657.7,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Peluqueria Y Estetica M & M",2037.7,3778.9,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Mecanizados Jescar",2312.8,3720.1,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Lozano Revidiego J D",2298.8,3324.3,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Panaderia Hnos Huerta",2370.8,3790.8,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Alimentacion y Bazar",2421.6,3775.8,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Bazar Super Mercado",2602.9,3459.2,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Portu Air 41 SL",2705.2,2693.1,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Bejo",2206.9,3431.5,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["BELLA Y VESTIDA BOROX",2269.8,3934.9,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["SILBO RURAL",2222.4,3863.8,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Evolution Sport-Dance",2432.6,4222.9,"Google Maps, sin horario ni reseñas que confirmen que sigue abierto"],
["Jesús Ramos Ocaña",2380.5,3523.0,"mismo local que Master Cadena"],
["Unicaja",2442,3863,"solo en OSM"],
["Caja Rural",2440,3844,"solo en OSM"],
["Correos",2460,3750,"solo en OSM"],
["Bar La Cantina",null,null,"cerrado en Google"],
["Md Fitness",null,null,"cerrado en Google"],
["Onay Bakery",null,null,"cerrado en Google"]],
"aparc":[
[2280,3876,2296,3950,2271,3950,2280,3876]]
}''')# puesto a mano: usos vistos en la foto, locales abiertos en Google Maps, lugares, singulares (altura del LiDAR) y locales dudosos, que no se ponen
DEP=[[1832.3,3179.9,8,3.2],[3501.4,3601.5,12.3,4.8],[3507.1,3640.8,15.3,3.2]]# depósitos redondos (centro, radio, altura)
for f in rd('edif.json'):# huellas del IGN (y las pocas de OSM) publicadas por Overture: plantas y contorno
    q=Polygon([aJ(y,x) for x,y in f['g']],[[aJ(y,x) for x,y in h] for h in f['hu']]).buffer(0)
    if q.geom_type!='Polygon':q=max(q.geoms,key=lambda g:g.area) if not q.is_empty else q
    if q.is_empty or q.area<4 or not CAJ.contains(q):continue
    if any(q.contains(Point(x,z)) and abs(q.area-A)<3 for x,z,A in SOBRA):continue
    D['b'].append([min(5,f['n'] or 1),{'industrial':'industrial','religious':'church','education':'school'}.get(f['s'],''),[fl(q.simplify(.2).exterior.coords)]+[fl(Polygon(h).simplify(.2).exterior.coords) for h in q.interiors if Polygon(h).area>4]])
HU=unary_union([Polygon(list(zip(b[2][0][::2],b[2][0][1::2])),[list(zip(h[::2],h[1::2])) for h in b[2][1:]]).buffer(0) for b in D['b']]);EJ=unary_union([LineString(list(zip(r[2][::2],r[2][1::2]))) for r in D['roads'] if r[0] not in('path','footway','track')]).buffer(3)
N0=len(D['b'])
for q,n,t in [(box(*c[:4]),c[4],'') for c in CASAS]+[(Polygon(list(zip(c[:8:2],c[1:8:2]))),c[8],'') for c in LIDAR]+[(Point(x,z).buffer(r,4),1,'deposito') for x,z,r,h in DEP]:
    q=q.difference(HU.buffer(.15)).difference(EJ).buffer(-1).buffer(1,join_style=2);q=max(getattr(q,'geoms',[q]),key=lambda g:g.area) if not q.is_empty else q
    if q.area>25:HU=HU.union(q);D['b'].append([n,t,[fl(q.exterior.coords)]])
print('casas del repaso',len(D['b'])-N0)
D['land']+=MAN['usos'];D['shops']=MAN['shops'];D['pois']=MAN['pois']
json.dump(D,open(OUT+'/borox_real.json','w'),ensure_ascii=False,separators=(',',':'))
# alturas: MDSn de edificación del IGN (LiDAR menos terreno, 2,5 m), con las mismas cuentas que en Esquivias; esa capa viene corrida una celda (2,3 m al oeste y 2,4 al sur: con la corrección casan huella y altura en el 75 % de las celdas en vez del 58 %)
s=open(H+'/alturas.py').read();i=s.index('FIJOS={');j=s.index('\n',i);s=s[:i]+'FIJOS=set()'+s[j:];i=s.index('G=np.array([[x,z,1]');j=s.index('J,I=np.nonzero')
s=s[:i]+'MF=np.array([[1.00101419,-.00867488],[.00862479,1.00384197]]);MI=np.linalg.inv(MF);M=np.zeros((3,2));M[0]=MI[:,0];M[1]=-MI[:,1];M[2]=MI@(-434585.6,4439582.5)+[2.3,-2.4]\n'+s[j:]
open(DAT+'/_alt.py','w').write(s);subprocess.run([sys.executable,DAT+'/_alt.py',OUT+'/borox_real.json',OUT+'/borox_real.json',DAT+'/mds.asc'],check=True)
J=json.load(open(OUT+'/borox_real.json'));pol=lambda b:Polygon(list(zip(b[2][0][::2],b[2][0][1::2]))).buffer(0)
for nm,x,z,o in MAN['singulares']:# altura de la nave de la iglesia y la ermita (alturas.py deja 0 las iglesias); la torre y el arco del Ayuntamiento van en la ficha
    c=min((b for b in J['b'] if b[2]),key=lambda b:pol(b).distance(Point(x,z)))
    if c[1]=='church':c[3:]=[o['alto']]
    o['anillo']=fl(pol(c).simplify(.3).exterior.coords)
J['singulares']=MAN['singulares'];J['dudosos']=MAN['dudosos'];json.dump(J,open(OUT+'/borox_real.json','w'),ensure_ascii=False,separators=(',',':'))
s=open(H+'/escalar_mapa.py').read();i=s.index('ZON=[');j=s.index('\n',i);open(DAT+'/_esc.py','w').write(s[:i]+'ZON=[]'+s[j:])
subprocess.run([sys.executable,DAT+'/_esc.py',OUT+'/borox_real.json',OUT+'/borox.json','.75'],check=True)
J=json.load(open(OUT+'/borox.json'));J['campos']=json.load(open(DAT+'/campos.json'));J['aparc']=[[round(v*.75,2) for v in p] for p in MAN['aparc']]
if os.path.exists(DAT+'/arboles.json'):J['arboles']=json.load(open(DAT+'/arboles.json'))# copas vistas en la foto: x,z,radio seguidos
json.dump(J,open(OUT+'/borox.json','w'),ensure_ascii=False,separators=(',',':'))
# relieve: relieve.py con el centro corrido. Malla de 433x433 a 6 m, nudos alineados con TERR_F; donde se pisan son idénticos y el borde se funde con la malla lejana
IDX=OUT+'/index.html';js="const s=require('fs').readFileSync(process.argv[1],'utf8');const i=s.indexOf('function terrDec'),f=new Function(s.slice(i,s.indexOf('return g}',i)+9)+';return terrDec')(),g=n=>s.match(new RegExp(n+\"='([^']*)'\"))[1];console.log(JSON.stringify([Array.from(f(g('TERR_F'),409)),Array.from(f(g('TERR_C'),129))]))"
open(DAT+'/_esq.json','w').write(subprocess.run(['node','-e',js,IDX],check=True,capture_output=True,text=True).stdout)
s=open(H+'/relieve.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
r("PASO=6.;M=409","PASO=6.;M=433");r("D=json.load(open(MAP));K=D['k']",'''CX,CZ=1650,2490;D=json.load(open(MAP));K=.75;cor=lambda p:[v-(CZ if i&1 else CX) for i,v in enumerate(p)]
for q in D['roads']:q[2]=cor(q[2])
for b in D['b']:b[2]=[cor(p) for p in b[2]]
for l in D['land']:l[1]=[cor(p) for p in l[1]]
D['pois']=[[p[0],p[1]-CX,p[2]-CZ] for p in D['pois']];EF,EC=[np.array(v,float) for v in json.load(open(DAT+'/_esq.json'))];EF=EF.reshape(409,409)*Q/100;EC=EC.reshape(129,129)''')
r("x,z=np.asarray(x)/K,np.asarray(z)/K;","x,z=(np.asarray(x)+CX)/K,(np.asarray(z)+CZ)/K;")
i=s.index("pm=next(");j=s.index("\n",i);s=s[:i]+s[j:]
i=s.index("C=np.round((f25");j=s.index("\n",i);s=s[:i]+"C=EC;_d=f25(Xc-CX,Zc-CZ)-C*QC/100;_n=(np.abs(Xc)<3000)&(Zc>-1500)&(Zc<4000);H0=float(np.median(_d[_n]));print('cota cero',round(H0,2),'desvio',round(float(np.std(_d[_n])),2))"+s[j:]
r("(np.asarray(z)+RC)","(np.asarray(z)+CZ+RC)");r("(np.asarray(x)+RC)","(np.asarray(x)+CX+RC)")
r("np.zeros((409,409))","np.zeros((M,M))");r("(_i<408)","(_i<M-1)");r("(m-1105)/(R-1105-6)","(m-R+119)/113")
i=s.index("for nm,r,w in((");j=s.index("):\n",i);s=s[:i]+"for nm,r,w in(('Plaza de Toros',34,3),('Ayuntamiento',12,1.5),('Iglesia de Nuestra Señora de la Asunción',26,2),('Piscina municipal',30,1.5)"+s[j:]
r("F=np.round(H*100/Q).astype(int)",'''ax,az=np.round(X+CX),np.round(Z+CZ);_x=np.minimum(ax,1224);_z=np.minimum(az,1224);_i=lambda v:((v+1224)/6).round().astype(int)
_E=EF[_i(_z),_i(_x)];_h=H[((_z-CZ+R)/6).round().astype(int),((_x-CX+R)/6).round().astype(int)];_t=np.clip(1-np.hypot(ax-_x,az-_z)/120,0,1);print('salto con TERR_F antes de casar',round(float(np.abs(_E-_h)[_t==1].max()),2),'en el borde',round(float(np.abs(_E-_h)[(_t<1)].max()),2));H=H+(_E-_h)*_t*_t*(3-2*_t)
F=np.round(H*100/Q).astype(int)''')
i=s.index("fb,cb=comp(F)");s=s[:i]+'''fb=comp(F);J=json.load(open(MAP));J['terr']=dict(x=CX,z=CZ,paso=6,n=M,q=Q,s=fb);json.dump(J,open(MAP,'w'),ensure_ascii=False,separators=(',',':'));np.savez(DAT+'/malla.npz',F=F*Q/100,EF=EF,CU=CU)
'''
open(DAT+'/_rel.py','w').write(s);subprocess.run([sys.executable,DAT+'/_rel.py',DAT,OUT+'/borox.json',IDX],check=True)
print({k:len(v) for k,v in J.items() if hasattr(v,'__len__')},os.path.getsize(OUT+'/borox.json')//1024,'KB')
