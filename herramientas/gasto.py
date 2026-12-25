#!/usr/bin/env python3
"""gasto.py [N]  gasto de las N últimas conversaciones (sesión y agentes): pasos, contexto al empezar y máximo, y miles de fichas releídas, nuevas y escritas"""
import json,glob,os,sys
fs=sorted(glob.glob(os.path.expanduser('~/.claude/projects/*/**/*.jsonl'),recursive=True),key=os.path.getmtime)[-int((sys.argv+['10'])[1]):]
K=('cache_read_input_tokens','cache_creation_input_tokens','input_tokens','output_tokens')
print('conversación                pasos inicio máximo releído nuevo escrito (miles)')
for f in fs:
    V={};t=''
    for l in open(f):
        try:d=json.loads(l)
        except ValueError:continue
        t=t or d.get('attributionAgent') or '';m=d.get('message') or {};u=m.get('usage')
        if u and m.get('id'):V[m['id']]=[u.get(k) or 0 for k in K]
    if not V:continue
    C=[v[0]+v[1]+v[2] for v in V.values()];s=lambda i:sum(v[i] for v in V.values())//1000
    print(f"{os.path.basename(f)[-14:-6]} {(t or 'sesión')[:20]:20}{len(V):4}{C[0]//1000:7}{max(C)//1000:7}{s(0):8}{s(1)+s(2):6}{s(3):8}")
