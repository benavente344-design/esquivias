import numpy as np,sys
for f in sys.argv[1:]:
    x=np.fromfile(f,np.int16)/32768;d=np.abs(np.diff(x,2));n=240;m=len(d)//n;D=d[:m*n].reshape(m,n);pk=D.max(1);loc=np.array([np.median(pk[max(0,i-20):i+20]) for i in range(m)])
    ck=[(round(i*n/48000,2),round(pk[i]/max(loc[i],1e-4),1)) for i in range(m) if pk[i]>6*max(loc[i],.002)]
    e=np.sqrt((x[:m*n].reshape(m,n)**2).mean(1))+1e-6;L=20*np.log10(e);cuts=[]
    for i in range(20,m-20):
        if L[i]<min(np.median(L[i-14:i-4]),np.median(L[i+4:i+14]))-11 and np.median(L[i-14:i-4])>-45:cuts.append(round(i*n/48000,2))
    print(f,'pico',round(abs(x).max(),2),'chasquidos',len(ck),ck[:14],'cortes 5ms',len(cuts),cuts[:14])
