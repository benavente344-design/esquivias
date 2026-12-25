#!/usr/bin/env python3
"""resumen.py PRUEBA CODIGO REGISTRO: una palabra si va bien; si no, el final del registro. TODO=1 lo enseña siempre"""
import re,sys,os
n,c,f=sys.argv[1:4];t=open(f,errors='replace').read()
m=lambda r:[float(x) for x in re.findall(r,t)]
# qué tiene que cumplirse para no enseñar el detalle; sin entrada, solo se puede mirar
B={'nan':lambda:'carga ms' in t and 'NaN' not in t,'coche':lambda:m(r'"ins":(\d+)')==[0] and m(r'"stk":(\d+)')==[0] and m(r'golpes/km":([\d.]+)')[0]<4,
'trafico':lambda:'"colas"' in t and sum(m(r'"colas":(\d+)'))==0,'gente_fuera':lambda:m(r'fuera de casco (\d+)')[0]<=5,'gente_bar':lambda:m(r'en calzada (\d+)')==[0],
'sentidos':lambda:m(r'"contra":(\d+)')==[0],'puntos_mision':lambda:'sin punto: ninguno' in t,'audio':lambda:m(r'ganancias mal (\d+)')==[0] and 'running' in t,
'entrar_salir':lambda:t.count('-> true')==2,'moto':lambda:'levanta true' in t,'cuestas':lambda:max(m(r'deforma cm",([\d.]+)'))<.5 and max(m(r'rueda-suelo cm",([\d.]+)'))<2 and m(r'cambio medio °",([\d.]+)')[0]<.3,'caballito':lambda:'scooter' in t,'camara_dedo':lambda:'alto' in t,
'triangulos':lambda:len(m(r'max (\d+)k'))>=4 and max(m(r'max (\d+)k'))<520 and max(m(r'calls (\d+)'))<260}
try:ok=c=='0' and n in B and B[n]()
except (IndexError,ValueError):ok=False
if ok and not os.environ.get('TODO'):print(n,'bien')
else:
    L=[l[:400] for l in t.strip().split('\n')[-int(os.environ.get('N') or 8):]];print(f'== {n} {c}'+('' if ok or n not in B else ' MAL'));print('\n'.join(L))
