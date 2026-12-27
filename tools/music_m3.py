#!/usr/bin/env python3
"""Original music, synthesised from scratch (numpy only, no samples).
  omen_*  : one theme for the rifts (the five notes in OM) and its variations: sky, town, square, rift
  boss_*  : one file per boss = entrance | loop A | loop B (harder) | ending
python3 tools/music_m3.py [name ...]   writes music/<name>.mp3 and prints the loop points for index.html (OMEN and bossMusic)."""
import numpy as np,subprocess,sys,os
from functools import lru_cache
SR=32000;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));TAU=2*np.pi
OM=[0,6,5,1,-3]                                     # the rift theme: up a tritone, sinks, sinks further than it began
hz=lambda m:440*2**((m-69)/12)
rng=np.random.default_rng(11)
T=lambda d:np.arange(int(d*SR))/SR
def env(n,a,r):
    e=np.ones(n);A=min(n,max(1,int(a*SR)));R=min(n,max(1,int(r*SR)));e[:A]*=np.sin(np.linspace(0,np.pi/2,A))**2;e[-R:]*=np.cos(np.linspace(0,np.pi/2,R))**2;return e
@lru_cache(None)
def table(m,fc,kind):                               # one band-limited wave cycle
    f=hz(m);K=max(1,min(90,int(13000/f)));p=np.arange(4097)/4096*TAU;x=np.zeros(4097)
    for k in range(1,K+1):
        a=1/k if kind!='sq' else (1/k if k%2 else .12/k);a/=1+(k*f/fc)**2
        if kind=='ah':a=(k**-.55)*sum(g*np.exp(-((k*f-c)/w)**2) for c,w,g in ((640,190,1),(1080,220,.55),(2550,420,.22)))+(.25 if k==1 else 0)
        if kind=='oo':a=(k**-.7)*sum(g*np.exp(-((k*f-c)/w)**2) for c,w,g in ((330,150,1),(760,190,.4),(2300,400,.05)))+(.4 if k==1 else 0)
        x+=a*np.sin(k*p+(k*k*.7 if kind in('ah','oo') else 0))
    return x/np.abs(x).max()
def osc(tb,ph):
    q=(ph%1)*4096;i=q.astype(np.int32);return tb[i]+(tb[i+1]-tb[i])*(q-i)
def ens(m,d,fc=1800,kind='saw',v=4,cents=9,vib=.004,a=.1,r=.2,fc2=None,gl=0):  # a section of players; fc2 = opens up with the volume; gl = slides in from gl semitones
    t=T(d);n=len(t);e=env(n,a,r);x=np.zeros(n);y=np.zeros(n)
    for i in range(v):
        rt=5+rng.random();bend=1+vib*np.sin(TAU*rt*t+rng.random()*6)*np.minimum(1,t/.5);f=hz(m+(i-(v-1)/2)*2*cents/100/max(1,v-1))
        if gl:f=f*2**(gl*np.exp(-t*3.2)/12)
        ph=np.cumsum(f*bend*np.ones(n))/SR+rng.random();x+=osc(table(m,fc,kind),ph)
        if fc2:y+=osc(table(m,fc2,kind),ph)
    if fc2:x=x*(1-e**2)+y*e**2
    return x*e/v**.7
strs=lambda m,d,**k:ens(m,d,**{**dict(fc=1500,v=5,cents=12,a=.5,r=.6),**k})
stac=lambda m,d=.22,fc=1500:ens(m,d,fc=fc,v=4,cents=10,a=.008,r=d*.75,vib=0)
brass=lambda m,d,**k:ens(m,d,**{**dict(fc=350,fc2=2300,v=4,cents=8,a=.07,r=.18),**k})
choir=lambda m,d,k='ah',**o:ens(m,d,**{**dict(kind=k,v=6,cents=22,vib=.007,a=.5,r=.7),**o})
def bell(m,d=6,br=1.):
    t=T(d);f=hz(m);x=0
    for r,g,q in ((.5,.55,.42),(1,.8,.6),(1.19,.55,.75),(1.5,.28,1.0),(2,.75,.95),(2.51,.30,1.5),(2.67,.25,1.6),(3.01,.28,2.0),(4.17,.20,2.9),(5.43,.12,4.0)):
        x=x+g*(br if r>2 else 1)*np.sin(TAU*f*r*t+r)*np.exp(-t*q*(1+max(0,m-60)/26))*(1+.12*np.sin(TAU*(.7+r*.3)*t))
    return x*env(len(t),.002,.3)
def drum(f0=62,f1=44,d=.9,dec=5.,nz=.35):
    t=T(d);x=np.sin(TAU*(f1*t+(f0-f1)*(1-np.exp(-t*22))/22*4))*np.exp(-t*dec);n=low(rng.normal(0,1,len(t)),900)*np.exp(-t*38);return (x+n*nz*3)*env(len(t),.001,.1)
def low(x,fc,hp=0):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);H=1/(1+(f/fc)**4)
    if hp:H=H*(f/hp)**2/(1+(f/hp)**2)
    return np.fft.irfft(X*H,len(x))
def hiss(d,c,w,a,r):t=T(d);return low(rng.normal(0,1,len(t)),c+w,max(30,c-w))*env(len(t),a,r)
def anvil(d=1.6,f=1):
    t=T(d);return sum(g*np.sin(TAU*q*f*t+q)*np.exp(-t*z) for q,g,z in ((523,.5,5),(1187,.8,4),(1913,.7,5),(2741,.5,7),(3907,.35,10),(5279,.2,14)))*env(len(t),.001,.1)+low(rng.normal(0,1,len(t)),6000,1500)*np.exp(-t*70)*.8
def felt(m,d=5):
    t=T(d);f=hz(m);return sum(np.sin(TAU*f*k*(1+.0005*k*k)*t)*np.exp(-t*(.7+.6*k))/k**1.9 for k in range(1,8))*env(len(t),.012,.5)
def drip(f,d=.16):t=T(d);return np.sin(TAU*(f*t+f*3.2*t*t))*np.exp(-t*26)*env(len(t),.004,.05)
def howl(m,d):
    t=T(d);u=t/d;c=np.interp(u,[0,.18,.55,.8,1],[-7,0,.6,0,-6]);f=hz(m)*2**(c/12)*(1+.006*np.sin(TAU*5.5*t));ph=np.cumsum(f)/SR;return (osc(table(m,1400,'oo'),ph)+.6*osc(table(m,1400,'oo'),ph*1.006+.3))*env(len(t),.25,.6)
class Mix:
    def __init__(s,d,wrap):s.n=int(round(d*SR));s.w=wrap;s.b=np.zeros((2,s.n+(0 if wrap else 0)))
    def __call__(s,x,t,g=1.,p=.5):                  # p 0 left .. 1 right
        i=int(round(t*SR));a=p*np.pi/2
        if s.w:
            ix=(np.arange(len(x))+i)%s.n;np.add.at(s.b[0],ix,x*g*np.cos(a));np.add.at(s.b[1],ix,x*g*np.sin(a))
        else:
            k=min(len(x),s.n-i)
            if k>0:s.b[0,i:i+k]+=x[:k]*g*np.cos(a);s.b[1,i:i+k]+=x[:k]*g*np.sin(a)
    def room(s,sec=2.6,wet=.4,lp=2600):
        N=s.n if s.w else s.n+int(sec*SR);out=[];h=np.random.default_rng(5).normal(0,1,(2,int(sec*SR)))*np.exp(-np.arange(int(sec*SR))/SR*6.9/sec);f=np.fft.rfftfreq(N,1/SR)
        for c in(0,1):
            hh=np.zeros(N);np.add.at(hh,np.arange(h.shape[1])%N,h[c]);out.append(np.fft.irfft(np.fft.rfft(s.b[c],N)*np.fft.rfft(hh)/(1+(f/lp)**2),N)[:s.n])
        out=np.array(out);s.b=s.b+out*(np.sqrt((s.b**2).mean())/max(1e-9,np.sqrt((out**2).mean())))*wet;return s.b
EQ=[6,5]                                             # laptop speakers: less below 70 Hz, more above 700 Hz (dB)
def save(B,name,db,kb=112):
    f=np.fft.rfftfreq(B.shape[1],1/SR);H=10**((-EQ[0]/(1+(f/70)**4)+EQ[1]*(f/700)**2/(1+(f/700)**2))/20)*(f/28)**2/(1+(f/28)**2);B=np.fft.irfft(np.fft.rfft(B)*H,B.shape[1]);B=B/np.sqrt((B**2).mean())*10**(db/20);B=np.tanh(B*.95)/.95*.97;p=(np.clip(B.T,-1,1)*32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-c:a','libmp3lame','-b:a',f'{kb}k',f'{ROOT}/music/{name}.mp3'],input=p,check=True)
def loopfile(M,name,db,kb=112):                      # the first second is repeated at the end, so the loop points can sit half a second in: decoder padding cannot make a gap
    save(np.concatenate([M.b,M.b[:,:SR]],1),name,db,kb);L=M.n/SR;print(f"{name}: L:[.5,{.5+L:.4f}]")
def bossfile(name,I,A,B,E,bar,db,g=(1,1,1,1)):
    P=int(2.4*SR);z=np.zeros((2,int(.3*SR)));r=[np.sqrt((x**2).mean()) for x in(A.b,B.b)];a=A.b*g[1];b=B.b*g[2]*r[0]/r[1];pk=lambda x:max(np.sqrt((x[:,k:k+SR]**2).mean()) for k in range(0,x.shape[1]-SR,SR//4));i=I.b*g[0]*1.35*r[0]/pk(I.b);e=E.b*g[3]*1.35*r[0]/pk(E.b)
    n=I.n-int(2*SR)                                  # the entrance rings on for up to two seconds over the first bars
    x=np.zeros((2,n+A.n+P));x[:,:I.n]+=i;x[:,n:]+=np.concatenate([a,a[:,:P]],1);out=np.concatenate([x,z,b,b[:,:SR],z,e],1);s=(x.shape[1]+len(z[0]))/SR;eb=s+(B.n+SR)/SR+len(z[0])/SR
    save(out,name,db);print(f"{name}: at:{n/SR:.4f},bar:{bar:.4f},A:[{n/SR+2.2:.4f},{n/SR+2.2+A.n/SR:.4f}],B:[{s:.4f},{s+.5:.4f},{s+.5+B.n/SR:.4f}],E:[{eb:.4f},{E.n/SR:.2f}]")
# ---------------------------------------------------------------- the rifts
def omen_sky():
    M=Mix(48,1);t=np.arange(M.n)/SR
    for f,g in((36.7083,.5),(36.9167,.42),(73.4167,.25),(73.8125,.2),(110.25,.08)):M(np.sin(TAU*f*t)*(.6+.4*np.sin(TAU*t*2/48+f)),0,g*.3)
    for i,(a,b) in enumerate(((38,45),(39,45),(38,44),(39,46))):                     # low strings breathe in and out, rubbing a semitone
        for m in(a,b,a+12):M(strs(m,14,a=6,r=6,fc=700),i*12,.13,.3+.13*(m%4))
    for i,m in enumerate((86,87,92,87)):M(strs(m,9,a=4,r=4,fc=5000,cents=16),i*12+5,.030,.2+.2*i)
    for t0,tr,g in((7,50,.20),(30,48,.26)):                                         # the theme, far down in the voices
        for (q,d),s in zip(((0,3.4),(3,1.8),(4.5,3.3),(7.5,3.4),(10.5,5.5)),OM):M(choir(tr+s,d,'oo'),t0+q,g,.42);M(choir(tr+12+s,d,'ah',a=.8),t0+q,g*.55,.6);M(ens(tr-12+s,d,fc=500,a=.5,r=.7),t0+q,g*.5,.6)
    for i in range(8):M(drum(58,33,2.2,2.4,.2),i*6,.55);M(drum(52,31,1.8,3,.1),i*6+.62,.3)
    for i,q in enumerate((3.1,3.35,14.2,21.7,21.85,22.3,33.4,40.1,40.22,40.5,40.6,44.9,45.3,45.5,45.62,46.8,46.9)):M(anvil(.8,2.1+.23*(i*7%5)),q,.035+.02*(i%3),(i*.37)%1)
    for q in(18,42):M(hiss(6,1800,1400,5.6,.35),q,.035,.5)
    M.room(4.2,.75,2200);loopfile(M,'omen_sky',-21.5)
def omen_town():
    b=60/148;br=4*b;M=Mix(28*br,1);RT=[0,0,1,0,-4,1,0];PT=[0,0,1,0,0,6,0,1]
    for g,rt in enumerate(RT):
        for k in range(4):
            t0=(g*4+k)*br
            for i in range(8):
                s=PT[i] if (i+k)%8!=5 or k%2 else 5;ac=1. if i in(0,3,6) else .55;M(stac(38+rt+s,.2,1700),t0+i*b/2,.26*ac,.35);M(stac(26+rt+s,.2,900),t0+i*b/2,.26*ac,.5)
                if g>1:M(stac(62+rt+(0,1,0,6)[(i//2+k)%4],.15,4200),t0+i*b/2,.085*ac,.72);M(stac(62+rt+(1,0,6,0)[(i//2+k)%4],.13,4200),t0+i*b/2+b/4,.06,.78)
            for q,v in((0,1),(1.5,.7),(2.5,.45),(3,.85),(3.5,.5)):M(drum(76,50,.55,8,.6),t0+q*b,.62*v,.45)
            if k==3:[M(drum(96,66,.4,10,.7),t0+(2+j/4)*b,.18+.05*j,.3+.05*j) for j in range(8)]
            if g>0 and k%2==0:
                for m in(50,56,57):M(choir(m+rt,.55,'ah',a=.02,r=.35),t0,.17,.3+.1*(m%5))
        if g in(1,3,5):                                                              # the theme, shouted
            for (q,d),s in zip(((0,2.6),(3,.9),(4,2.8),(7,2.9),(10,5.4)),OM):
                for o,v in((50,.30),(62,.17)):M(brass(o+rt+s,d*b),g*4*br+q*b,v,.6)
        if g in(2,6):[M(bell(80+rt,1.6),g*4*br+q*2*b,.09,.8) for q in range(8)]      # somebody is ringing the alarm
        M(hiss(br*1.5,5200,3000,br*1.4,.1),g*4*br+2.5*br,.06,.5)
        if g in(3,4,6):M(strs(74+rt,4*br,a=2,r=.3,fc=4200,gl=-1),g*4*br,.10,.2);M(strs(75+rt,4*br,a=2,r=.3,fc=4200),g*4*br,.08,.25)
    M.room(1.8,.33,3200);loopfile(M,'omen_town',-17.5)
def omen_square():
    M=Mix(54,1);t=np.arange(M.n)/SR
    for f,g in((36.7037,.5),(73.4074,.10),(73.5185,.09)):M(np.sin(TAU*f*t)*(.55+.45*np.sin(TAU*t/54*2+f)),0,g*.32)
    for q,m,g in((2,62,.5),(5.5,68,.42),(7.5,67,.45),(11.5,63,.38),(17,59,.30),(27,62,.42),(30.5,68,.34),(32.8,67,.36),(43,50,.36),(43.1,38,.30)):M(felt(m,7),q,g,.46);M(felt(m-12,6),q+.02,g*.25,.4)
    for q,m in((9,86),(22,87),(35,86)):M(strs(m,12,a=5,r=6,fc=3800,v=3),q,.022,.7)
    for q in(20,48):M(bell(57,8,.4),q,.07,.85)
    for q in(0,13,29,41):M(hiss(11,500,330,5,5.5),q,.035,.3+.1*(q%5))
    M.room(5,.9,1900);loopfile(M,'omen_square',-25)
def omen_rift():
    M=Mix(24,1);t=np.arange(M.n)/SR
    for f,g in((73.4167,.4),(77.7917,.34),(110.0,.12),(36.7083,.4)):M(np.sin(TAU*f*t)*(.5+.5*np.sin(TAU*t*3/24+f)),0,g*.4)
    for i,m in enumerate((86,87,92)):M(strs(m,8,a=3.5,r=3.5,fc=5200,cents=20),i*8,.05,.2+.3*i)
    for (q,d),s in zip(((2,4),(6,2.5),(8.5,4),(12.5,4),(16.5,6)),OM):M(choir(62+s,d,'oo',a=1.2,r=1.4),q,.13,.5)
    M.room(4,.9,2400);loopfile(M,'omen_rift',-23,96)
# ---------------------------------------------------------------- the bosses
def boss_bell():                                     # a waltz for a crab with a bell on its back
    b=60/144;br=3*b;CH=dict(d=(38,57,62,65),f=(41,57,62,65),a=(33,57,61,64),g=(43,58,62,67),b=(34,58,62,65),e=(40,55,61,64))
    pr='ddaagbea'+'dfgbeada'+'bfgdeaad';W1=((0,74),(2,69),(3,77),(5,76),(6,73),(9,70),(10,69),(11,70),(12,74),(14,79),(15,77),(17,74),(18,73),(21,69));W2=((0,81),(2,79),(3,77),(5,74),(6,82),(9,81),(11,77),(12,76),(14,73),(15,70),(17,69),(18,74),(20,73),(21,74))
    W3=((0,70),(3,77),(5,76),(6,74),(8,70),(9,69),(12,73),(14,76),(15,81),(18,85),(20,81),(21,86))
    def part(hard):
        M=Mix(24*br,1)
        for i,c in enumerate(pr):
            t0=i*br;r,*c3=CH[c];M(stac(r,.42,900),t0,.55,.4);M(ens(r+12,.5,fc=700,a=.01,r=.35),t0,.25,.45);M(drum(70,46,.8,6,.35),t0,.5)
            for q in(1,2):
                for m in c3:M(stac(m,.17,2200),t0+q*b,.12,.3+.1*(m%5))
            for k in range(2 if not hard else 4):M(drip(500+rng.random()*900),t0+rng.random()*br,.06,rng.random())
            if hard:
                for k in range(6):M(stac(r+12+(0,0,7,0,12,7)[k],.14,1900),t0+k*b/2,.22 if k%2==0 else .15,.35)
                for k in range(6):M(drum(90,60,.35,11,.6),t0+k*b/2,(.5,.16,.3,.16,.36,.24)[k],.55)
                for m in c3:M(brass(m-12,br*.9,a=.03),t0,.10,.62)
        for w,o in((W1,0),(W2,8),(W3,16)):
            for q,m in w:
                M(bell(m,3.2),(o*3+q)*b,.24,.62);M(bell(m-12,3.6,.5),(o*3+q)*b,.12,.4)
                if hard:M(brass(m-12,b*1.7,fc2=2800),(o*3+q)*b,.24,.45);M(stac(m,.2,4500),(o*3+q)*b,.12,.7)
        for o in range(0,24,8):M(bell(38,7,.8),o*br,.40);M(hiss(br*4,700 if not hard else 1300,600,br*1.8,br*2),(o+5)*br,.10 if not hard else .2,.3+.02*o)
        M.room(2.6,.45,2600);return M
    I=Mix(9.5,0)
    for q,g in((.15,.5),(2.4,.7),(4.6,1.)):M_=I;M_(bell(38,6),q,g);M_(bell(45,5,.6),q,g*.25,.7);M_(drum(58,34,2,2.5,.3),q,g*.9)
    for k in range(16):I(drip(420+rng.random()*900),.4+k*.36,.10,rng.random())
    I(hiss(4,600,520,3.7,.25),3.45,.30);[I(strs(m,3.4,a=3,r=.3,fc=1500),4.1,.14,.3+.1*i) for i,m in enumerate((50,56,57,61))];I.room(2.6,.45)
    E=Mix(8,0);[E(stac(m,.4,1500),.05,.35) for m in(26,38,45,50)];E(drum(60,30,2.4,2,.4),.05,1.1);E(bell(38,7.5),.05,.8)
    for i,m in enumerate((81,77,74,70,69,65,62,61,62)):E(bell(m,4,.7),.7+i*.33+.03*i*i*.5,.20*(1-.05*i),.7-.04*i)
    E(bell(50,4,.4),5.0,.2);E(hiss(5,500,450,1.2,3.5),1,.16);E.room(3.4,.6)
    bossfile('boss_bell',I,part(0),part(1),E,br,-17,(1.1,1,1.12,1.25))
def boss_hound():                                    # running feet
    e=60/152/3;b=3*e;br=12*e;P=(0,0,0,3,0,0,1,0,0,-2,0,1);G=(1,0,.5,.8,0,.5,.9,0,.5,.8,.4,.6);RT=(0,0,0,0,1,1,0,0,-4,-4,-2,-2,0,0,1,1,5,3,1,-1)
    def part(hard):
        M=Mix(20*br,1)
        for i,rt in enumerate(RT):
            t0=i*br
            for k in range(12):
                M(stac(40+rt+P[k],.13,1900),t0+k*e,.27*(1.1 if k%3==0 else .65),.38);M(stac(28+rt+P[k],.14,900),t0+k*e,.26*(1.1 if k%3==0 else .6),.5)
                if G[k]:M(drum(84,54,.42,10,.6),t0+k*e,.60*G[k]*(1 if k%3==0 else .6),.55)
                if hard:M(stac(64+rt+(0,3,7,6,3,1)[k%6],.11,4600),t0+k*e,.12,.75);M(drum(150,110,.16,26,.9),t0+k*e,.14 if k%3 else .05,.25)
            if i%4==3:[M(drum(110,72,.3,12,.7),t0+(6+k)*e,.15+.05*k,.2+.1*k) for k in range(6)]
            if hard and i%2==0:
                for m in(52,59,64):M(brass(m+rt,b*.9,a=.02,fc2=2900),t0,.20,.6);M(brass(m+rt+1,b*.6,a=.02,fc2=2900),t0+b*1.67,.15,.6)
        call=((0,64,2),(2,71,1),(3,70,3),(6,67,1),(7,65,1),(8,64,5));ans=((0,72,2),(2,71,1),(3,67,2),(5,65,1),(6,63,2),(8,64,5))
        for bar,c in((2,call),(6,ans),(10,call),(14,ans)) if not hard else ((0,call),(4,ans),(8,call),(12,ans),(16,call)):
            for q,m,d in c:M(brass(m-(0 if not hard else 12)+(-2 if bar in(8,10) else 0),d*b*.95),bar*br+q*b,.26,.62);hard and M(brass(m+(-2 if bar in(8,10) else 0),d*b*.95,fc2=3200),bar*br+q*b,.18,.4)
        for bar in(5,13,19) if not hard else (3,7,11,15,19):M(howl(76 if bar%2 else 74,br*1.3),(bar-.3)*br,.16,.2+.04*bar)
        M.room(1.5,.28,3000);return M
    n=3;I=Mix(n*br+2,0);I(howl(76,2.4),.05,.30,.35);I(howl(71,2.2),.5,.2,.7)
    for k in range(n*12):
        v=(k/(n*12))**1.2;I(drum(84,54,.42,10,.6),k*e,(.15+.6*v)*(G[k%12] or .15));k>=12 and I(stac(28+P[k%12],.14,1000),k*e,.42*v)
        if k>=24:I(stac(40+P[k%12],.13,2000),k*e,.36*v)
    [I(brass(m,br*.95,a=br*.8,r=.05),(n-1)*br,.18,.6) for m in(52,58,59)];I.room(1.6,.3)
    E=Mix(5.5,0)
    for q in(.03,.03+2*e,.03+4*e):[E(brass(m,.3,a=.01,fc2=2600),q,.24) for m in(40,46,52,58)];E(drum(80,48,.8,6,.6),q,.9)
    E(howl(69,2.6),.9,.32,.4);E(drum(58,30,2.6,2,.4),1.05,1.1);[E(strs(m,3.6,a=.05,r=3,fc=900,gl=5),1.05,.3) for m in(28,40,47)];E.room(2.4,.5)
    bossfile('boss_hound',I,part(0),part(1),E,br,-16.5,(1.15,1,1.12,1.15))
def boss_morvane():                                  # he does not hurry
    b=1.;br=4.;CD=((36,(48,51,55)),(37,(49,53,56)),(36,(48,51,54)),(35,(47,50,56)),(32,(48,51,56)),(37,(49,52,56)),(31,(47,50,53)),(36,(48,51,55)))
    TH=((0,48,1.5),(1.5,54,.5),(2,53,2),(4,49,2.5),(6.5,48,.5),(7,45,1),(8,48,1.5),(9.5,51,.5),(10,54,2),(12,53,1),(13,50,1),(14,47,2),(16,56,1.5),(17.5,55,.5),(18,51,2),(20,52,2),(22,49,2),(24,47,1.5),(25.5,53,.5),(26,50,1),(27,47,1),(28,48,4))
    def part(hard):
        M=Mix(8*br,1)
        for i,(r,c) in enumerate(CD):
            t0=i*br
            for m in(r,r-12):M(ens(m,br*1.05,fc=520,fc2=1100,v=5,cents=10,a=.12,r=.4),t0,.42,.5)
            for m in c:M(choir(m,br*1.1,'oo' if not hard else 'ah',a=.7,r=.7),t0,.15 if not hard else .20,.25+.09*(m%6))
            for q,v in((0,1.),(2,.72)):M(drum(56,31,2.2,2.6,.45),t0+q,1.05*v);M(anvil(1.9,.42),t0+q,.10*v,.42)   # one foot, then the other
            M(drum(50,30,1.4,4,.2),t0+3.5,.3);i%2 and M(anvil(2.2,.8),t0+3,.13,.72)
            if hard:
                for k in range(16):M(stac(r+12+(0,0,1,0,0,6,0,1)[k%8],.2,1500),t0+k*b/4,.24 if k%4==0 else .15,.35)
                for k in range(8):M(drum(86,56,.4,9,.6),t0+k*b/2,(.5,.2,.35,.25,.45,.2,.35,.4)[k],.6)
                for m in c:M(brass(m,b*.5,a=.02),t0,.12,.6);M(brass(m,b*.45,a=.02),t0+2.5,.10,.6)
        for q,m,d in TH:
            M(brass(m-12,d*1.02,a=.12,fc2=1500),q,.42,.55);M(brass(m,d*1.02,a=.12,fc2=1700),q,.18,.45);hard and M(brass(m+12,d*1.02,a=.08,fc2=2500),q,.16,.62);hard and M(choir(m+24,d*1.05,'ah',a=.15,r=.3),q,.10,.4)
        M(hiss(5,2600,1800,4.6,.3),27,.05,.7);M.room(3.8,.5,2100);return M
    I=Mix(10,0);I(drum(56,28,3,1.8,.5),.05,1.2);I(anvil(3,.4),.05,.2);I(bell(36,7,.6),.05,.35)
    for m in(36,37,43):I(choir(m,7,'oo',a=5,r=.6),.9,.26,.3+.1*(m%5))
    I(hiss(3.2,3000,1400,2.9,.2),1.4,.07,.7);[I(drum(56,31,2.2,2.6,.45),q,v) for q,v in((3,.6),(5,.8),(7,1.))];[I(anvil(1.9,.42),q,.10) for q in(5,7)]
    for (q,d),s in zip(((2.2,1.4),(3.6,.6),(4.2,1.2),(5.4,1.2),(6.6,1.35)),OM):I(brass(36+s,d,a=.15,fc2=1300),q,.40)
    I.room(3.8,.55,2100)
    E=Mix(10,0);E(drum(56,27,3.4,1.5,.5),.05,1.3);E(anvil(3,.4),.05,.22);[E(brass(m,1.2,a=.02,fc2=2000),.05,.2) for m in(24,36,42,48)]
    for i,s in enumerate(OM):E(choir(48+s,2.0,'oo',a=.3,r=1),1.5+i*1.15,.32-.03*i)
    for m in(24,36,48,55):E(strs(m,4.6,a=.8,r=3.4,fc=600),5.3,.18)
    E(bell(48,4.5,.3),6.3,.16);E.room(4.2,.7,1800)
    bossfile('boss_morvane',I,part(0),part(1),E,br/2,-16.5,(1.15,1,1.12,1.2))
def bossfile3(name,I,A,B,C,E,bar,db,g=(1,1,1,1,1)):   # as bossfile, with a third loop between B and the ending
    P=int(2.4*SR);z=np.zeros((2,int(.3*SR)));rm=lambda x:np.sqrt((x**2).mean());r=rm(A.b);pk=lambda x:max(rm(x[:,k:k+SR]) for k in range(0,x.shape[1]-SR,SR//4))
    a=A.b*g[1];b=B.b*g[2]*r/rm(B.b);c=C.b*g[3]*r/rm(C.b);i=I.b*g[0]*1.35*r/pk(I.b);e=E.b*g[4]*1.35*r/pk(E.b);n=I.n-int(2*SR)
    x=np.zeros((2,n+A.n+P));x[:,:I.n]+=i;x[:,n:]+=np.concatenate([a,a[:,:P]],1);q=[x];pos=x.shape[1];pts=[]
    for l in (b,c):q+=[z,l,l[:,:SR]];pos+=z.shape[1];pts.append((pos/SR,pos/SR+.5,pos/SR+.5+l.shape[1]/SR));pos+=l.shape[1]+SR
    q+=[z,e];eb=(pos+z.shape[1])/SR;save(np.concatenate(q,1),name,db);f=lambda t:'['+','.join(f'{v:.4f}' for v in t)+']'
    print(f"{name}: at:{n/SR:.4f},bar:{bar:.4f},A:[{n/SR+2.2:.4f},{n/SR+2.2+A.n/SR:.4f}],B:{f(pts[0])},C:{f(pts[1])},E:[{eb:.4f},{E.n/SR:.2f}]")
def boss_foreman():                                  # iron on iron; the floor goes; then only a pulse and one note; then everything
    def one():
        b=60/92;br=4*b;M=Mix(16*br,1);RT=(0,0,1,0,0,0,-2,1)*2
        for i,rt in enumerate(RT):
            t0=i*br
            for q,v in((0,1.15),(1.5,.55),(2,.95),(3.5,.6),(3.75,.45)):M(drum(60,34,1.5,3.6,.4),t0+q*b,v)
            for q in range(4):M(anvil(1.3,.62 if q%2==0 else .78),t0+q*b,(.26,.17,.23,.17)[q],.38+.24*(q%2))
            for k in range(8):
                if k in(0,1,3,4,6,7):M(stac(25+rt+(0,0,0,0,1,0,6,1)[k],.3,900),t0+k*b/2,.46 if k%4==0 else .30,.5);M(stac(37+rt+(0,0,0,0,1,0,6,1)[k],.22,1500),t0+k*b/2,.16,.4)
            if i%4==3:[M(drum(92,60,.4,9,.7),t0+(3+k/4)*b,.25+.08*k,.3+.1*k) for k in range(4)]
            if i>3:
                for m in(25,37,44):M(ens(m+rt,br*.98,fc=420,fc2=1000,v=5,a=.2,r=.4),t0,.20,.5)
        for o in(4,12):
            for q,d,m in((0,3,37),(3,1,43),(4,3.5,42),(8,2,38),(10,2,37),(12,4,34)):M(brass(m,d*b,fc2=1500),o*br+q*b,.42,.55);M(brass(m+12,d*b,fc2=1700),o*br+q*b,.16,.6)
        M.room(2.6,.42,2400);return M
    def two():
        b=60/144;br=4*b;M=Mix(24*br,1);RT=(0,0,1,1,3,3,1,0)*3
        for i,rt in enumerate(RT):
            t0=i*br;h=i//8
            for k in range(8):
                M(drum(78,46,.5,8,.55),t0+k*b/2,(.95,.25,.45,.5,.8,.25,.55,.4)[k],.5);M(stac(25+rt+(0,0,12,0,0,1,12,6)[k],.17,1100),t0+k*b/2,.40 if k%2==0 else .27,.5);M(stac(37+rt+(0,0,12,0,0,1,12,6)[k],.15,2200),t0+k*b/2,.22,.38)
            for q in range(4):M(anvil(.8,.78 if q%2 else .62),t0+q*b,.17,.4+.2*(q%2))
            for k in range(16):M(stac(61+rt+(0,3,7,6)[k%4],.10,4600),t0+k*b/4,.05+.03*h,.74)
            if i%2:                                                                # the floor cracking
                q=t0+(2.5 if i%4==1 else 1.5)*b;M(low(rng.normal(0,1,int(.5*SR)),3800,300)*np.exp(-T(.5)*16),q,.55,.25+.5*((i*7%5)/5));M(drum(120,38,1.1,4,1.0),q,.8,.4)
        for h in range(3):                                                         # a line that only goes up
            for j,m in enumerate((49,50,52,53,55,56,58,61)):
                t0=(h*8+j)*br
                for o,v in((0,.30),(12,.17)):M(brass(m+o+(3 if h==2 else 0),br*.96,a=.05,fc2=2700),t0,v,.6)
                M(strs(m+24+(3 if h==2 else 0),br*1.02,a=.1,r=.2,fc=3800,gl=-1.5),t0,.15,.28)
        M.room(1.8,.3,3000);return M
    def three():
        b=60/168;br=4*b;M=Mix(16*br,1)
        for i in range(16):
            for k in range(8):M(drum(66,44,.32,13,.25),i*br+k*b/2,.62 if k%2==0 else .34,.5);M(stac(25,.12,520),i*br+k*b/2,.30 if k%4==0 else .16,.5)
        t=np.arange(M.n)/SR
        for f,g in((hz(85),.105),(hz(85)*2,.03),(hz(85)*1.0035,.07)):f=round(f*M.n/SR)*SR/M.n;M(np.sin(TAU*f*t+.6*np.sin(TAU*t*round(5*M.n/SR)*SR/M.n))*(.8+.2*np.sin(TAU*t*2*SR/M.n)),0,g,.5)
        M(strs(85,M.n/SR*.98,a=2,r=2,fc=5200,v=6,cents=5),0,.05,.35);M.room(2.2,.35,4200);return M
    I=Mix(8.5,0);I(drum(56,28,3,1.8,.5),.05,1.2);I(anvil(2.6,.42),.05,.3);[I(drum(60,34,1.8,3,.4),q,v) for q,v in((2.4,.6),(3.7,.75),(5.0,.95),(5.65,.6))];[I(anvil(1.8,.62),q,.18) for q in(3.7,5.0,5.98)]
    for m in(25,32,37,38):I(ens(m,5.6,fc=300,fc2=1300,v=5,a=5,r=.2),.9,.24,.5)
    I(hiss(3,900,500,2.8,.15),3.4,.12);I.room(2.8,.45,2200)
    E=Mix(9,0)
    for q in(.03,.45,.87):E(drum(62,32,1.6,3.4,.5),q,1.);E(anvil(1.6,.62),q,.3);[E(brass(m,.36,a=.01,fc2=2900),q,.2) for m in(37,44,49,53,56)]
    E(drum(56,28,3.2,1.7,.5),1.3,1.4);E(anvil(3,.42),1.3,.34);[E(brass(m,3.2,a=.02,r=1.4,fc2=2900),1.3,.21,.3+.05*i) for i,m in enumerate((25,37,44,49,53,56,61))];[E(choir(m,4.4,'ah',a=.1,r=2.4),1.3,.16) for m in(61,65,68)];[E(strs(m,5,a=.1,r=3.4,fc=2600),1.4,.10) for m in(49,56,73,77)]
    for i,m in enumerate((85,80,77,73)):E(bell(m,4,.6),3.4+i*.5,.12)
    E.room(3.4,.55);bossfile3('boss_foreman',I,one(),two(),three(),E,60/92*2,-16.5,(1.1,1,1.1,.62,1.3))
if __name__=='__main__':
    for n in sys.argv[1:] or ['omen_sky','omen_town','omen_square','omen_rift','boss_bell','boss_hound','boss_morvane','boss_foreman']:globals()[n]()
