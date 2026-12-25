#!/usr/bin/env python3
"""Lee trozos de index.html sin tragarse el archivo (900 KB, líneas de miles de letras).
  ver.py nombre            definición completa de una función/constante (tope 4000 letras; -n 9000 para más)
  ver.py -u nombre         usos: línea y 70 letras a cada lado
  ver.py -s                bloques ("---------- título") con su línea
  ver.py -l 5290 5310      líneas, cortadas a 300 letras
  ver.py -m policia sonido  solo las líneas de MAP.md sobre esos temas (sin acentos vale)
  F=otra/index.html        lee otra copia"""
import re,sys,os
F=os.environ.get('F') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html')
t=open(F).read();a=sys.argv[1:];M=4000
if '-n' in a:i=a.index('-n');M=int(a[i+1]);del a[i:i+2]
ln=lambda i:t.count('\n',0,i)+1
def fin(i):
    # hasta que cierra la primera llave o acaba la sentencia; salta cadenas y comentarios
    p=0;j=i;v=False
    while j<len(t) and j-i<60000:
        c=t[j]
        if c in '"\'`':
            j+=1
            while t[j]!=c:j+=2 if t[j]=='\\' else 1
        elif t.startswith('//',j):j=t.find('\n',j);continue
        elif c in '{([':p+=1;v|=c=='{'
        elif c in '})]':
            p-=1
            if p==0 and c=='}' and t[i:i+8]=='function':return j+1
            if p<0:return j
        elif p==0 and c==';':return j+1
        j+=1
    return j
if not a:sys.exit(__doc__)
if a[0]=='-m':
    import unicodedata as U
    s=lambda x:''.join(c for c in U.normalize('NFD',x.lower()) if not U.combining(c))
    L=[l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','MAP.md')).read().split('\n') if l[:2] in('| ','- ') and not l.startswith('| Módulo')]
    K=[l for l in L if any(s(k) in s(l) for k in a[1:])];K.sort(key=lambda l:not any(s(k) in s(l.split('|')[1] if l[0]=='|' else l[:50]) for k in a[1:]))
    print('\n'.join(K[:14]) or 'nada en MAP.md; temas: '+' · '.join(l.split('|')[1].strip() for l in L if l[0]=='|'));sys.exit()
if a[0]=='-s':
    for m in re.finditer(r'^.*?-{4,}\s*(.+?)\s*-{4,}',t,re.M):print(ln(m.start()),m.group(1)[:90])
elif a[0]=='-l':
    L=t.split('\n')
    for i in range(int(a[1]),int(a[2])+1):print(i,L[i-1][:300])
elif a[0]=='-u':
    for m in list(re.finditer(r'(?<![\w$])'+re.escape(a[1])+r'(?![\w$])',t))[:40]:print(ln(m.start()),t[max(0,m.start()-70):m.end()+70].replace('\n','⏎'))
else:
    for n in a:
        q=re.escape(n);k=0
        for m in re.finditer(r'(?:async )?function '+q+r'\(|(?:(?:const|let|var) |[,;}] ?)'+q+r'=(?!=)',t):
            i=m.start();i+=t[i] in ',;}';s=t[i:fin(i)].strip();print(f'— {n} · línea {ln(i)} · {len(s)} letras\n{s[:M]}'+('\n…(sigue)' if len(s)>M else ''));k+=1
            if k==3:break
        if not k:print('no encuentro',n,'· prueba -u')
