#!/usr/bin/env python3
"""Water that sounds like water (Tim, 28 Dec 2026: the old one was "like someone being digested").
Too dark and gurgling (drowning, swim, a slowed river, an eerie drone under water) sounds like a stomach; too bright and ticking sounds like crisps.
So: real splashes (CC0) with a smooth body of real river under them, and nothing slowed down.   python3 tools/water_sound.py SND"""
import sys,os,subprocess,numpy as np,librosa
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=44100;S=sys.argv[1]+'/';OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/audio/foley/';R=np.random.default_rng(5)
load=lambda f:librosa.load(f,sr=SR)[0]
def bp(x,lo=None,hi=None,n=2):
    if lo:x=sosfiltfilt(butter(n,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfiltfilt(butter(n,hi,'low',fs=SR,output='sos'),x)
    return x
def save(n,y,L,br='96k'):
    h=1323;m=len(y)//h;pk=np.sqrt((y[:m*h].reshape(m,-1)**2).mean(1)).max();y=y*min(L/pk,.93/np.abs(y).max())
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a',br,OUT+n+'.mp3'],input=y.astype(np.float32).tobytes(),check=True)
river=load(OUT+'L_river.mp3');river=river[int(.3*SR):-int(.3*SR)]
def bed(T,up,down,lo,hi):# a piece of river, shaped like a splash: a rush that dies away
    i=R.integers(0,len(river)-int(T*SR)-1);x=bp(river[i:i+int(T*SR)],lo,hi);x/=np.sqrt((x**2).mean());t=np.arange(len(x))/SR
    return x*np.minimum(1,t/up)*np.exp(-np.maximum(0,t-up)/down)
def cut(f,a,b,hi,g=1,r=1):
    x=load(S+f)[int(a*SR):int(b*SR)];x=np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x) if r!=1 else x
    x=bp(x,180,hi);x/=np.sqrt((x**2).max()+1e-9);n=int(.004*SR);x[:n]*=np.linspace(0,1,n);n=int(len(x)*.35);x[-n:]*=np.linspace(1,0,n)**1.5;return x*g
def mix(*P):
    n=max(len(x)+int(a*SR) for x,a in P);y=np.zeros(n)
    for x,a in P:i=int(a*SR);y[i:i+len(x)]+=x
    n=int(.02*SR);y[-n:]*=np.linspace(1,0,n);return y
def on(f):# where the splash itself starts
    x=load(S+f);e=np.abs(x);return max(0,np.where(e>e.max()*.12)[0][0]/SR-.01)
o1,o2,o3,o4=on('splash1_0.wav'),on('splash2_0.wav'),on('sl/splash_02.ogg'),on('sl/splash_11.ogg')
# a hand or a foot going in
small=[('sl/splash_02.ogg',o3,.42,1),('splash2_0.wav',o2,.40,1),('sl/splash_11.ogg',o4,.45,1),('splash1_0.wav',o1,.38,1.1),('sl/splash_02.ogg',o3,.42,.88),('splash2_0.wav',o2,.40,1.12)]
def splS(n):
    for i in range(n):f,a,d,r=small[i%6];save('splS%d'%i,mix((cut(f,a,a+d,4200,.55,r),0),(bed(.55,.03,.13,350,2600)*.16,0)),.20)
def splM(n):
    q=[('splash1_0.wav',o1,1.0,1),('splash2_0.wav',o2,.8,.95),('sl/splash_11.ogg',o4,.8,.92),('splash1_0.wav',o1,.9,.9)]
    for i in range(n):f,a,d,r=q[i%4];save('splM%d'%i,mix((cut(f,a,a+d,5600,.75,r),0),(bed(1.2,.05,.30,250,3200)*.20,0),(bed(.4,.01,.09,80,500)*.16,0)),.24)
def splB(n):
    for i in range(n):save('splB%d'%i,mix((cut('splash1_0.wav',o1,o1+1.4,6000,.8,.86+.08*i),0),(cut('splash2_0.wav',o2,o2+.8,5200,.5,.9),.07),(bed(2.0,.07,.52,200,3600)*.26,0),(bed(.7,.012,.16,60,420)*.30,0),(cut('sl/splash_02.ogg',o3,o3+.4,4200,.22,1),.55)),.27)
def drop(f0,d,g):# one air bubble: a short round note that rises
    t=np.arange(int(d*SR))/SR;f=f0*(1+1.1*t/d*.45);return g*np.sin(6.2832*np.cumsum(f)/SR)*np.exp(-t/(d*.28))*np.minimum(1,t/.004)
def bubble(n):
    for i in range(n):
        P=[];a=0
        for k in range(5+2*i):P.append((drop(R.uniform(420,980)*(1+.03*k),R.uniform(.05,.10),R.uniform(.35,1)),a));a+=R.uniform(.035,.11)
        save('bubble%d'%i,mix(*P,(bed(a+.2,.08,.25,300,1100)*.05,0)),.09)
def swish(n):# an arm drawn through the water, heard from under it: soft, round, no splash
    for i in range(n):
        T=.62+.10*i;j=R.integers(0,len(river)-int(T*SR)-1);x=river[j:j+int(T*SR)];t=np.arange(len(x))/len(x);lo,hi=bp(x,90,380,2),bp(x,200,820,2);lo/=lo.std();hi/=hi.std();e=np.sin(np.pi*t**.75)**2;save('swish%d'%i,e*(lo*(1-.6*np.sin(np.pi*t))+hi*.55*np.sin(np.pi*t)),.13)
def loop(x,T,X=1.5):
    n=int(T*SR);k=int(X*SR);y=x[:n].copy();w=np.linspace(0,1,k);y[:k]=y[:k]*np.sqrt(w)+x[n:n+k]*np.sqrt(1-w);p=int(.12*SR);return np.concatenate([y[-p:],y,y[:p]])
def shore():# small waves running in, one after the other, on a quiet bed
    T=30;n=int((T+1.5)*SR);x=np.concatenate([river,river[::-1]])[:n];t=np.arange(n)/SR
    b=[bp(x,120,700),bp(x,500,2000),bp(x,1500,5200)];b=[q/q.std() for q in b];y=.30*b[0]+.16*b[1]
    for a,g in [(0.4,.9),(6.6,1.1),(12.1,.8),(17.9,1.2),(24.2,.95)]:
        for off in (-T,0,T):
            u=t-a-off;e=np.where(u<0,0,np.where(u<1.5,(np.clip(u,0,None)/1.5)**2,np.exp(-(u-1.5)/1.15)));c=np.where(u<.7,0,np.where(u<1.6,(np.clip(u-.7,0,None)/.9)**2,np.exp(-(u-1.6)/.95)));y=y+g*(.42*b[0]*e+.62*b[1]*e+.34*b[2]*c)
    save('L_shore',loop(y,T),.10,'80k')
def under():# under the surface: the same water, far off and round, and now and then a few bubbles
    T=24;n=int((T+1.5)*SR);x=np.concatenate([river[::-1],river])[:n];t=np.arange(n)/SR;a=bp(x,45,260);b=bp(x,180,620);y=a/a.std()*(1+.35*np.sin(6.2832*t*3/T))+.30*b/b.std()*(1+.5*np.sin(6.2832*t*5/T+1))
    for s in (2.6,7.4,9.1,14.8,19.5,21.7):
        c=s
        for k in range(R.integers(2,6)):q=drop(R.uniform(380,760),R.uniform(.06,.11),R.uniform(.5,1.1));i=int(c*SR);y[i:i+len(q)]+=q;c+=R.uniform(.07,.2)
    save('L_under',loop(y,T),.085,'80k')
C=lambda k:len([f for f in os.listdir(OUT) if f.startswith(k) and f[len(k):-4].isdigit()])
splS(C('splS'));splM(C('splM'));splB(C('splB'));bubble(3);swish(4);shore();under()
