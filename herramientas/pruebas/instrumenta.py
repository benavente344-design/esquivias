# copia de prueba con todo a la vista (__rn, __sc, __ms, __zau, __pp): python3 instrumenta.py ORIGEN DESTINO
import sys,os,shutil
o,d=sys.argv[1:];os.makedirs(d,exist_ok=True);shutil.copy(o+'/data.json',d)
t=open(o+'/index.html').read();a='requestAnimationFrame(loop);barra(100)';assert t.count(a)==1
b="""window.__rn=ren;window.__sc=scene;window.__cam=camera;window.__hAt=hAt;window.__sync=syncMeshes;window.__PKS=typeof PKS==='undefined'?0:PKS;window.__lkf=()=>[LKF,lk(),LITE,ECON];window.__pp=(e,s,q)=>pointOn(e,s,q,0);
window.__ms={say,habla,hisPreg,MISSIONS,misStart,failMission,get m(){return mission},PT,S,lv:n=>{S.fama=1e6;S.fr=1e6;S.fame=1e6;S.xp=1e6},GP,stX,run:v=>{running=v}};window.__tg=gpTgt;
"""
c="window.__zau={ENG,JOBS,audioTick,initAudio,SND,K,RADIO,EBUF,EWP,HB:typeof HB=='undefined'?0:HB,crashClank,noiseHit,footstep,horn,thunder,dog,plates,WX,hr:h=>{hour=h},set ac(v){AC=v},get AC(){return AC},run:v=>{running=v}};"
t=t.replace(a,b+'requestAnimationFrame(loop);'+c+'barra(100)').replace('function failMission(why){',"function failMission(why){window.__why=why+' estrellas '+wanted;")
# pista de pruebas: con window.__pista={sf,cob,col} el mundo es una explanada llana (prueba coche)
for x,y in (('function hAt(x,z){','return 0'),('insideB=(x,z)=>{','return false'),('function collide(o,r){','return __pista.col?__pista.col(o,r):0'),('function nearRoad(x,z,extra){','return __pista.sf!==0'),('__isCob=(x,z)=>{','return !!__pista.cob'),('function rampH(x,z){','return 0')):
    assert t.count(x)==1,x;t=t.replace(x,x+'if(window.__pista)'+y+';')
open(d+'/index.html','w').write(t)
