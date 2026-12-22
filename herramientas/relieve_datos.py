"""Descarga el Modelo Digital del Terreno del IGN (PNOA-LiDAR) alrededor de Esquivias.
Uso: relieve_datos.py CARPETA   -> CARPETA/mdt05.npz (5 m, casco y afueras) y CARPETA/mdt25.npz (25 m, horizonte).
Servicio WCS https://servicios.idee.es/wcs-inspire/mdt. Se pide en ArcGrid porque el GeoTIFF viene redondeado a metros enteros.
Origen del mapa del juego (0,0) = 40.103999 N, 3.767500 O = UTM30 ETRS89 (434585.6, 4439582.5); x al este, z al sur."""
import sys,os,subprocess,numpy as np
OX,OY=434585.6,4439582.5
def get(cov,paso,R,out):
    x0=round((OX-R)/paso)*paso;y0=round((OY-R)/paso)*paso;n=int(2*R/paso)
    u=f"https://servicios.idee.es/wcs-inspire/mdt?service=WCS&version=2.0.1&request=GetCoverage&CoverageId={cov}&subset=x({x0},{x0+n*paso})&subset=y({y0},{y0+n*paso})&format=ArcGrid"
    t=subprocess.run(['curl','-sf','-m','400',u],capture_output=True,check=True).stdout.decode('latin1')
    t=t[t.index('ncols'):].split('\n');h={l.split()[0]:float(l.split()[1]) for l in t[:5]}
    nc,nr=int(h['ncols']),int(h['nrows']);v=[];k=5
    if 'NODATA' in t[5].upper():k=6
    for l in t[k:]:
        if l.startswith('--'):break
        v+=l.split()
    a=np.array(v[:nc*nr],float).reshape(nr,nc)
    np.savez_compressed(out,a=a,x0=h['xllcorner'],y1=h['yllcorner']+nr*h['cellsize'],c=h['cellsize']);print(out,a.shape,a.min(),a.max())
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True);get('Elevacion25830_5',5,2400,sys.argv[1]+'/mdt05.npz');get('Elevacion25830_25',25,7000,sys.argv[1]+'/mdt25.npz')
