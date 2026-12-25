#!/usr/bin/env python3
"""Taller: copias de trabajo para agentes, comprobación, fusión y APK. Salida corta siempre.
  taller.py nuevo NOMBRE…      copia el juego en $ESQ_W/NOMBRE (def. /tmp/esq) y guarda su base
  taller.py comprueba [CARPETA] sintaxis, nombres sin definir, marcas de fusión y tamaño
  taller.py junta CARPETA…     suma cada copia al repo; si hay choques no escribe esa copia y los enseña
  taller.py mapa [CARPETA]     regenera data.json (-r: y el relieve; necesita la malla del IGN en $MALLA)
  taller.py apk N SALIDA       compila (SDK, CLAVE y PASE en el entorno) y la prueba como en el móvil"""
import sys,os,re,shutil,subprocess as sp,json,difflib,tempfile
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(H);W=os.environ.get('ESQ_W','/tmp/esq');PR=H+'/pruebas'
FS={'index.html':'','data.json':'','mapa_real.json':'herramientas/'}
rd=lambda f:open(f,encoding='utf8').read()
def guion(f):
    o=tempfile.NamedTemporaryFile('w',suffix='.js',delete=False,encoding='utf8');o.write('\n;\n'.join(re.findall(r'<script>(.*?)</script>',rd(f),re.S)));o.close();return o.name
def comprueba(f):
    e=[];t=rd(f)
    if re.search(r'^(<{7}|>{7}|\|{7}) ',t,re.M):e.append('quedan marcas de fusión')
    s=guion(f)
    q=sp.run(['node','--check',s],capture_output=True,text=True)
    if q.returncode:e.append('sintaxis: '+q.stderr[:600])
    else:
        q=sp.run(['node',PR+'/indefinidos.mjs',s],capture_output=True,text=True)
        if q.returncode:e.append((q.stdout or q.stderr)[:900])
    os.unlink(s);return e
def choques(t):
    tk=lambda s:re.findall(r'\w+|\s+|.',s)
    for n,b in enumerate(re.findall(r'<<<<<<< .*?>>>>>>> [^\n]*\n',t,re.S)):
        A,r=b.split('|||||||',1);B,C=r.split('\n=======\n',1);A=A.split('\n',1)[1];B=B.split('\n',1)[1];C=C.rsplit('>>>>>>>',1)[0]
        print(f'  choque {n}')
        for k,X in(('repo ',A),('copia',C)):
            a,c=tk(B),tk(X)
            if len(a)*len(c)>3e7:print('   ',k,'(muy largo: míralo en el archivo)');continue
            for o,i,j,p,q in difflib.SequenceMatcher(None,a,c,autojunk=False).get_opcodes():
                if o!='equal':print('   ',k,repr(''.join(a[max(0,i-6):i])[-25:]),repr(''.join(a[i:j])[:200]),'→',repr(''.join(c[p:q])[:400]))
def nuevo(ns):
    for n in ns:
        d=os.path.join(W,n)
        if os.path.exists(d):print('ya existe, no la toco:',d);continue
        os.makedirs(d+'/base');os.makedirs(d+'/w')
        for f,c in FS.items():
            for x in(d,d+'/base'):shutil.copy(f'{R}/{c}{f}',x)
        open(d+'/PROGRESO.md','w').write(f'# {n}\n');print(d)
def mapa(d,rel=False):
    m=d+'/mapa_real.json' if os.path.exists(d+'/mapa_real.json') else H+'/mapa_real.json'
    sp.run(['python3',H+'/escalar_mapa.py',m,d+'/data.json','.75'],check=True,stdout=sp.DEVNULL)
    if rel:sp.run(['python3',H+'/relieve.py',os.environ['MALLA'],d+'/data.json',d+'/index.html'],check=True,stdout=sp.DEVNULL)
    print('data.json regenerado')
def junta(ds):
    mal=0
    for d in ds:
        d=os.path.abspath(d);q=sp.run(['git','merge-file','-p','--diff3','-L','repo','-L','base','-L','copia',R+'/index.html',d+'/base/index.html',d+'/index.html'],capture_output=True,text=True,encoding='utf8');n=q.returncode;sal=q.stdout
        if n:# misma línea larga tocada en sitios distintos: se vuelve a juntar palabra a palabra
            with tempfile.TemporaryDirectory() as T:
                for k,f in enumerate((R+'/index.html',d+'/base/index.html',d+'/index.html')):open(f'{T}/{k}','w',encoding='utf8').write(''.join(('¶' if w=='\n' else w)+'\n' for w in re.findall(r'\w+|[^\S\n]+|\n|[^\w\s]',rd(f))))
                w=sp.run(['git','merge-file','-p']+[f'{T}/{k}' for k in range(3)],capture_output=True,text=True,encoding='utf8')
                if w.returncode==0:sal=''.join('\n' if l=='¶' else l for l in w.stdout[:-1].split('\n'));n=0;print(os.path.basename(d),'juntado por palabras')
        if n:
            x=d+'/choques.html';open(x,'w',encoding='utf8').write(q.stdout);print(os.path.basename(d),n,'choques →',x);choques(q.stdout);mal=1;continue
        a,b,c=(json.loads(rd(f)) for f in(H+'/mapa_real.json',d+'/base/mapa_real.json',d+'/mapa_real.json'));ks=[k for k in c if c[k]!=b.get(k)];ch=[k for k in ks if a.get(k)!=b.get(k)]
        if ch:print(os.path.basename(d),'el mapa choca en',ch);mal=1;continue
        t=d+'/junto.html';open(t,'w',encoding='utf8').write(sal);e=comprueba(t)
        if e:print(os.path.basename(d),'junta mal:',*e);mal=1;continue
        shutil.copy(t,R+'/index.html')
        if ks:
            for k in ks:a[k]=c[k]
            crudo=rd(H+'/mapa_real.json');sep=(',',':') if '": ' not in crudo[:400] else None
            open(H+'/mapa_real.json','w',encoding='utf8').write(json.dumps(a,ensure_ascii='\\u' in crudo,separators=sep));mapa(R)
        print(os.path.basename(d),'junto',('· mapa: '+','.join(ks)+' (si cambian casas o calles: taller.py mapa -r)') if ks else '')
    return mal
def apk(n,o):
    o=os.path.abspath(o);sp.run([R+'/android/compilar.sh',o,n],check=True,stdout=sp.DEVNULL)
    d=tempfile.mkdtemp(prefix='apk_');sp.run([sys.executable,'-I','-m','zipfile','-e',o,d],check=True)
    ps=[sp.Popen(['node',f'{PR}/{k}',d+'/assets/juego/'],stdout=sp.PIPE,stderr=sp.STDOUT,text=True,cwd=d) for k in('apk_carga.js','apk_negro.js')]
    for p in ps:print(p.communicate()[0][-900:])
    print(o,os.path.getsize(o)//1024,'KB')
a=sys.argv[1:]
if not a:sys.exit(__doc__)
c,a=a[0],a[1:]
if c=='nuevo':nuevo(a)
elif c=='comprueba':
    d=a[0] if a else R;e=comprueba(d+'/index.html');print(*(e or [f'bien · {os.path.getsize(d+"/index.html")//1024} KB']),sep='\n');sys.exit(bool(e))
elif c=='junta':sys.exit(junta(a))
elif c=='mapa':mapa(os.path.abspath(([x for x in a if x!='-r']+[R])[0]),'-r' in a)
elif c=='apk':apk(*a)
else:sys.exit(__doc__)
