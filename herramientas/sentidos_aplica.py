# Pone en un mapa los sentidos de sentidos.json, por geometría (no por índice). Uso: python3 sentidos_aplica.py MAPA.json [SALIDA.json] [--quita]
# Sirve para mapa_real.json y para data.json (escala k). --quita: además deja de doble sentido lo que sentidos.json no trae.
import sys,json,os,math,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from r10_geo import Red
a=[v for v in sys.argv[1:] if v[0]!='-'];D=json.load(open(a[0]));K=D.get('k',1);S=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sentidos.json')))
R=Red([([(q['p'][k]*K,q['p'][k+1]*K) for k in range(0,len(q['p']),2)],q['o'],q['calle']) for q in S]);n=c=0;V=set()
for ro in D['roads']:
    if ro[0] in('footway','path','track','steps','cycleway'):continue
    o,cu,_,_=R.voto(ro[2],1.2);h=ro[3] if len(ro)>3 else 0
    v=o if o and cu>.6 else (0 if '--quita' in sys.argv else h or 0)
    n+=bool(v)
    if v!=(h or 0):
        c+=1;V.add(D['names'][ro[1]] if ro[1] is not None and ro[1]>=0 else '')
        del ro[3:];ro+=[v] if v else []
json.dump(D,open(a[1] if len(a)>1 else a[0],'w'),ensure_ascii=False,separators=(',',':'));print('sentido único',n,'de',len(D['roads']),'· cambian',c,'tramos de',len(V),'calles')
