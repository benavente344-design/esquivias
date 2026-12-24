# Tercera fuente de contraste: flechas de sentido dibujadas en World_Street_Map de Esri (teselas z19). Se buscan por color y plantilla girada.
# Uso: sentidos_flechas.py teselas.png salida.json x0 z0 x1 z1  (metros del mapa)
import sys,json,math,numpy as np,cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
f,out=sys.argv[1:3];x0,z0,x1,z1=map(float,sys.argv[3:7])
A=np.array(Image.open(f).convert('RGB')).astype(np.int16);H,W=A.shape[:2]
r,g,b=A[...,0],A[...,1],A[...,2]
gr=(abs(r-g)<14)&(r-b>6)&(r-b<48)&(r<222)&(r>150)
N=cv2.filter2D(gr.astype(np.float32),-1,np.ones((3,3),np.float32))
R=9;C=np.argwhere(N>=6.5);C=C[(C[:,0]>R+4)&(C[:,1]>R+4)&(C[:,0]<H-R-5)&(C[:,1]<W-R-5)];print('candidatos',len(C))
I=np.clip((255-b)/85.,0,1).astype(np.float32);M=(((A.max(2)<150)|((r-b<6)&(r<235)))==0).astype(np.float32)  # M=0: letras, no cuentan
def kk(a,S=6):
    y,x=np.mgrid[0:(2*R+1)*S,0:(2*R+1)*S];y=(y+.5)/S-R-.5;x=(x+.5)/S-R-.5;c,s=math.cos(a),math.sin(a);u=x*c+y*s;v=-x*s+y*c
    # origen en el centro de la punta
    m=((u>-7.5)&(u<-1)&(abs(v)<.7))|((u>=-2)&(u<3.6)&(abs(v)<2.7*(3.6-u)/5.6));h=(u>-9)&(u<5.2)&(abs(v)<4)
    q=lambda t:t.reshape(2*R+1,S,2*R+1,S).mean((1,3)).astype(np.float32);return q(m).ravel(),q(h).ravel()
AN=list(range(0,360,10));T=[kk(math.radians(d)) for d in AN];TT=np.array([t for t,_ in T]);HH=np.array([h for _,h in T])
dy,dx=np.mgrid[-R:R+1,-R:R+1];dy=dy.ravel();dx=dx.ravel();best=np.full(len(C),-1.);bd=np.zeros(len(C),int);vis=np.zeros(len(C))
for s in range(0,len(C),4000):
    c=C[s:s+4000];Y=c[:,:1]+dy;X=c[:,1:]+dx;i=I[Y,X];m=M[Y,X]
    w=lambda a:a@HH.T
    n=w(m)+1e-6;si=w(m*i);sii=w(m*i*i);st=(m)@(HH*TT).T;stt=m@(HH*TT*TT).T;sit=(m*i)@(HH*TT).T
    cc=(sit-si*st/n)/np.sqrt(np.maximum((sii-si*si/n)*(stt-st*st/n),1e-6));v=st/(HH*TT).sum(1);cc[v<.4]=-1;k=cc.argmax(1);best[s:s+4000]=cc[np.arange(len(c)),k];bd[s:s+4000]=k
P=[];used=[]
for j in np.argsort(-best):
    if best[j]<.72:break
    y,x=C[j]
    if any((y-a)**2+(x-e)**2<144 for a,e in used):continue
    used.append((y,x));P.append([round(x0+(x+.5)/W*(x1-x0),1),round(z0+(y+.5)/H*(z1-z0),1),AN[bd[j]],round(float(best[j]),2)])
json.dump(P,open(out,'w'));print(len(P))
