#!/usr/bin/env python3
"""The Spire Wyrm's music, second score (Tim, 1 Jan 2027: 'much more epic'), original, played on real instruments: the VSCO 2 Community Edition samples (public domain, CC0, github.com/sgossner/VSCO-2-CE).
  boss_wyrm: A the chained peak (D minor, low strings at a gallop, drums, the horns call) | B the ride (F major, everything runs, the tune over the top, up a tone for the second half) | C one horn alone, unfinished | E the answer
  stormclimb: the path up the mountain
python3 tools/music_wyrm.py SAMPLES [name ...]      prints the loop points for bossMusic('boss_wyrm',...)"""
import sys,os,glob,re,wave,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));S0=sys.argv[1];_a=sys.argv[:];sys.argv=sys.argv[:1]
from music_m6 import *
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11);RG=np.random.default_rng(77)
def rd(f,sec=7.):
    p=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-t',str(sec),'-f','f32le','-'],capture_output=True,check=True).stdout;x=np.frombuffer(p,np.float32).astype(float)
    if not len(x):return np.zeros(100)
    e=np.abs(x);i=int(np.argmax(e>.06*e.max()));x=x[max(0,i-int(.006*SR)):].copy();return x/max(1e-6,np.sqrt((x[:int(.9*SR)]**2).mean()))*.1
class Ins:
    def __init__(s,d,pat,vel,off=0,sec=7.):
        s.m={};s.c={}
        for f in sorted(glob.glob(f'{S0}/{d}/**/*.wav',recursive=True)):
            b=os.path.basename(f);q=re.search(pat,b)
            if not q:continue
            n=re.search(r'_([A-G])(#?)(\d)_',b)
            if not n:continue
            s.m.setdefault(12*(int(n[3])+1+off)+PC[n[1]]+(1 if n[2] else 0),[]).append(f)
        for k in s.m:
            g=lambda f:int((re.search(r'_v(\d)',f) or [0,1])[1]);t=(min if vel=='soft' else max)(map(g,s.m[k]));s.m[k]=[f for f in s.m[k] if g(f)==t]
        assert s.m,d;o=[]                                                                # some of them name their octaves one too low: listen, and put it right
        for k in sorted(s.m)[len(s.m)//4:][:5]:
            x=rd(s.m[k][0],1.2)[int(.05*SR):int(.5*SR)];w=len(x);F=np.fft.irfft(np.abs(np.fft.rfft(x*np.hanning(w),4*w))**2)[:w];a=int(SR/(440*2**((k+18-69)/12)));e={j:F[max(2,int(SR/(440*2**((k+j-69)/12))/1.03)):int(SR/(440*2**((k+j-69)/12))*1.03)+2].max() for j in(-12,0,12)};o.append(12 if e[12]>.80*e[0] else 0)
        sh=12 if np.mean(o)>6 else 0;s.m={k+sh:v for k,v in s.m.items()};print(d.split('/')[-2:],pat,'+%d'%sh,min(s.m),max(s.m));s.k=sorted(s.m);s.sec=sec;s.i=0
    def __call__(s,m,d,a=.0,r=.12):
        k=min(s.k,key=lambda q:abs(q-m));L=s.m[k];s.i+=1;f=L[s.i%len(L)];key=(f,m-k)
        if key not in s.c:
            x=rd(f,s.sec);q=2**((m-k)/12);s.c[key]=np.interp(np.arange(0,len(x)-1,q),np.arange(len(x)),x) if m!=k else x
        x=s.c[key];n=int((d+r)*SR);y=x[:n].copy()
        if len(y)<n and d>1.2 and len(x)>int(1.6*SR):                                  # longer than the recording: go round its middle, blended
            l0=int(.9*SR);z=x[l0:int(len(x)*.86)];w=int(.35*SR);o=x[:int(len(x)*.86)].copy();g=np.sqrt(np.linspace(0,1,w))
            while len(o)<n:o[-w:]=o[-w:]*g[::-1]+z[:w]*g;o=np.concatenate([o,z[w:]])
            y=o[:n].copy()
        e=np.ones(len(y));nr=min(len(y),int(r*SR));e[-nr:]=np.cos(np.linspace(0,np.pi/2,nr))**1.5
        if a>0:na=min(len(y),int(a*SR));e[:na]*=np.linspace(0,1,na)**.8
        return y*e
vs=Ins('Strings/Violin Section/Spic','.','top',sec=1.2);vl=Ins('Strings/Violin Section/susVib','.','top');as_=Ins('Strings/Viola Section/spic','.','top',sec=1.2);cs=Ins('Strings/Cello Section/spic','.','top',sec=1.2);cl=Ins('Strings/Cello Section/susvib','.','top');bs=Ins('Strings/Solo Contrabass/Spic','.','top',sec=1.2);bl=Ins('Strings/Solo Contrabass/SusVib','.','top')
hn=Ins('Brass/F Horn/sus','sus','top');hq=Ins('Brass/F Horn/sus','sus','soft');tp=Ins('Brass/Trumpet/sus','.','top');ts=Ins('Brass/Trumpet/stac','.','top',sec=1.);tb=Ins('Brass/Tenor Trombone/sus','.','top');tbs=Ins('Brass/Tenor Trombone/stac','.','top',sec=1.2);tu=Ins('Brass/Tuba/sus','.','top');fl=Ins('Woodwinds/Flute','expvib','top');fs=Ins('Woodwinds/Flute','stac','top',sec=.8);hp=Ins('Strings/Harp','_mf','top')
def one(pat,sec=5.):
    d,q=pat.rsplit('/',1);L=sorted(glob.glob(f'{S0}/{d}/**/{q}',recursive=True));assert L,pat;return[rd(f,sec) for f in L]
TIMP=[(lambda L:[rd(f,5) for f in L[-2:]])(sorted(glob.glob(f'{S0}/Percussion/Timpani/Timpani{i}_Hit_v*.wav'))) for i in range(1,6)]
def f0(x):
    y=x[int(.08*SR):int(.9*SR)];y=low(y,300,40);c=np.correlate(y[:12000],y[:12000],'full')[12000-1:];lo=int(SR/180);hi=int(SR/62);return 69+12*np.log2(SR/(lo+np.argmax(c[lo:hi]))/440)
TF=[f0(t[0]) for t in TIMP]
def timp(m,g=1.):
    i=int(np.argmin([abs((TF[k]-m+6)%12-6) for k in range(5)]));L=TIMP[i];x=L[int(RG.integers(len(L)))];dm=(m-TF[i]+6)%12-6;q=2**(dm/12);return np.interp(np.arange(0,len(x)-1,q),np.arange(len(x)),x)*g
BD=one('VSCO 1 Percussion/drums/bass/bdrum_f*.wav');BD=[b for b in BD if len(b)>.4*SR];GI=one('VSCO 1 Percussion/drums/other/ethnic/giant/EthnicLarge*_hit_f*.wav');SN=one('VSCO 1 Percussion/drums/snare/drum1/snare1_ff_*.wav',1.2);SP=one('VSCO 1 Percussion/drums/snare/drum1/snare1_mp_1.wav',.8);CY=one('VSCO 1 Percussion/varMetal/Cymbals/susp_hit_hardmall_f*.wav',6);CR=one('VSCO 1 Percussion/varMetal/Cymbals/susp_hit_woodmall_roll_cresc.wav',6)
pick=lambda L:L[int(RG.integers(len(L)))]
hu=lambda s=.006:float(RG.normal(0,s))
CH={'Dm':(38,(62,65,69)),'Bb':(34,(58,62,65)),'C':(36,(60,64,67)),'Gm':(31,(58,62,67)),'A':(33,(57,61,64)),'F':(41,(60,65,69)),'Am':(33,(60,64,69)),'G':(31,(59,62,67)),'D':(38,(62,66,69)),'Em':(40,(59,64,67)),'Cm':(36,(60,63,67)),'Eb':(39,(58,63,67)),'Csus':(36,(60,65,67))}
def line(M,I,N,t0,b,g,pan,tr=0,r=.16,a=.0,leg=1.02):
    q=0
    for m,d in N:
        if m:M(I(m+tr,d*b*leg,a,r),max(0,t0+q*b+hu()),g,pan)
        q+=d
ME_A=[(50,1),(62,3),(58,2),(65,2),(64,1.5),(62,.5),(60,2),(62,3),(57,1),(55,1),(67,3),(65,2),(62,2),(64,1),(65,1),(67,1),(64,1),(69,2),(73,2)]
ME_A2=[(62,1),(74,3),(70,2),(77,2),(76,1.5),(74,.5),(72,2),(74,2),(69,1),(72,1),(70,1),(79,3),(77,1.5),(76,.5),(74,2),(76,1),(77,1),(79,1),(81,1),(81,2),(85,2)]
ME_B=[(65,1),(77,3),(72,2),(76,1),(79,1),(77,1.5),(76,.5),(74,2),(74,1),(77,1),(82,2),(81,3),(79,.5),(77,.5),(79,2),(76,1),(72,1),(74,1),(70,1),(74,1),(79,1),(77,2),(79,1),(76,1)]
ME_B2=[(84,3),(81,1),(79,2),(76,1),(79,1),(81,1.5),(79,.5),(77,2),(74,1),(77,1),(82,1),(86,1),(84,3),(82,.5),(81,.5),(79,2),(84,2),(82,1),(81,1),(79,1),(77,1),(79,2),(76,2)]
def boss_wyrm():
    b=60/152;br=4*b;PA=['Dm','Bb','C','Dm','Gm','Bb','C','A'];A=Mix(32*br,1)
    for i in range(32):
        t=i*br;c=PA[i%8];lo,tr=CH[c];h=i//8;low2=lo+12 if lo<36 else lo
        for k in range(16):                                                              # the gallop
            if k%4==1:continue
            ac=1. if k%8==0 else .62 if k%4==0 else .42;n=(0,0,0,0,0,0,7,0,0,0,0,0,12,0,7,3 if c in('Dm','Gm') else 4)[k];A(cs(low2+n,.11),t+k*b/4+hu(.004),.95*ac,.62);A(bs(lo+(0 if lo>=33 else 0),.12),t+k*b/4+hu(.004),.60*ac,.7)
            if h:A(as_(low2+12+n,.10),t+k*b/4+hu(.004),.55*ac,.45)
        for q,g in((0,1.),(1.5,.5),(2.5,.62),(3.5,.45)):A(pick(GI),t+q*b,.62*g,.5)
        A(pick(BD),t,.85,.5);A(timp(lo%12+36,1.),t,.60,.42)
        if i%2:[A(timp(lo%12+36),t+(3+k/3)*b,.34+.08*k,.42) for k in range(3)]
        for q,d in((0,1.4),(1.5,.3),(2.5,.9)):                                           # trombones: chains
            if h==0 and q:continue
            for m in tr:A((tb if d>1 else tbs)(m-12,d*b,0,.10),t+q*b+hu(),.25,.66)
            A(tu(lo if lo>=34 else lo+12,d*b,0,.1),t+q*b,.42,.6)
        if h>0:
            for m in tr:A(cl(m-12,br*.98,.05,.3),t,.13,.66);A(vl(m+12,br*.98,.10,.3),t,.085,.3)
        if h==3:
            for j,m in enumerate(tr):A(choir(m,br*.95,'ah',a=.05,r=.25),t,.20,.3+.2*j)
            for k in range(16):A(vs(tr[k%3]+12+(12 if k%6>2 else 0),.09),t+k*b/4+hu(.004),.30,.28)
        if i%8==7:
            A(pick(CR)[-int(2*br*SR):] if len(CR[0])>2*br*SR else CR[0],t+br-min(len(CR[0])/SR,2*br),.20,.5)
            for k in range(8):A(pick(SN),t+2*b+k*b/4,.10+.045*k,.55)
        if i%8==0:A(pick(CY),t,.36,.4)
    for h,N,g in((1,ME_A,1.),(3,ME_A,1.)):
        line(A,hn,N,h*8*br,b,.66*g,.36);line(A,hn,N,h*8*br,b,.42*g,.30,-12);line(A,tb,N,h*8*br,b,.34*g,.66,-12)
    line(A,vl,ME_A2,2*8*br,b,.52,.26,0,.2);line(A,vl,ME_A2,2*8*br,b,.34,.34,-12,.2);line(A,hn,[(m and m-12,d) for m,d in ME_A2],2*8*br,b,.36,.4);line(A,tp,ME_A2,3*8*br,b,.34,.58,0);line(A,vl,ME_A2,3*8*br,b,.46,.25,0,.2)
    A.room(2.7,.34,4600)
    # the ride. Tim, 2 Jan 2027: the old one (F major, a flute running over it) was far too cheerful. D minor now, the same 32 bars, so every loop point stays: half-time drums under a run of low strings, low brass, a choir, one long tune that leans on B flat and C sharp
    B=Mix(32*br,1);P1=['Dm','Dm','Bb','Bb','Gm','Gm','A','A'];P2=['Dm','F','C','Bb','Gm','Dm','A','A']
    T1=[(62,3),(69,1),(67,2),(65,2),(70,6),(69,1),(65,1),(67,3),(65,1),(64,2),(62,2),(61,2),(64,2),(69,4)]
    T2=[(74,3),(77,1),(76,2),(72,2),(72,3),(74,1),(70,4),(70,2),(69,1),(67,1),(69,2),(65,2),(64,2),(65,1),(67,1),(73,4)]
    for i in range(32):
        t=i*br;h=i//8;c=(P2 if h==3 else P1)[i%8];lo,tr=CH[c];L=lo+12 if lo<36 else lo;thin=h==2 and i%8<4
        for k in range(16):                                                              # three, three, four, three, three: it lurches forward
            a=1. if k in(0,10) else .78 if k in(3,6,13) else .34;n=(0,0,12,0,0,7,0,0,12,0,0,0,7,0,0,1 if c=='A' else 3 if c in('Dm','Gm') else 2)[k]
            B(cs(L+n,.12),t+k*b/4+hu(.003),.95*a*(.7 if thin else 1),.62);B(bs(lo,.13),t+k*b/4+hu(.003),.62*a,.7)
            if not thin:B(as_(L+12+(0,0,0,7,7,7,3 if c!='A' else 4,3 if c!='A' else 4,3 if c!='A' else 4,3 if c!='A' else 4,0,0,0,7,7,7)[k],.10),t+k*b/4+hu(.003),.46*a,.45)
        for q,g in((0,1.35),(2,.5),(2.5,1.0),(3.25,.55)):
            if not(thin and q):B(pick(GI),t+q*b,.72*g,.5);B(pick(BD),t+q*b,.62*g,.5)
        B(timp(lo%12+36),t,.66,.42)
        if not thin:B(pick(SN),t+2*b,.55,.55);B(pick(GI),t+2*b,.5,.6)
        if i%2:[B(timp(lo%12+36+(0 if k<2 else 7)),t+(3+k/3)*b,.34+.09*k,.42) for k in range(3)]
        for m,g in((lo if lo>=34 else lo+12,.50),):B(tu(m,br*.97,.02,.25),t,g,.6)
        for m in(L,L+7 if c!='A' else L+7,L+12):B(tb(max(40,m),br*.96,.02,.2),t,.24 if h else .20,.66)
        for j,m in enumerate(tr):B(choir(m-(12 if h in(0,2) else 0),br*1.0,'oo' if thin else 'ah',a=.12 if h in(0,2) else .05,r=.35),t,(.20,.24,.22,.30)[h],.3+.2*j)
        if h in(1,3):
            S=[tr[0],tr[1],tr[2],tr[0]+12,tr[2],tr[1]]
            for k in range(16):B(vs(S[k%6]+12,.08),t+k*b/4+hu(.003),.32*(1. if k in(0,3,6,10,13) else .55),.26)
            for q in(0,.75,1.5,2.5,3.25):
                for m in tr:B(ts(m,.16),t+q*b,.13,.6);B(tbs(max(40,m-12),.2),t+q*b,.22,.66)
        if i%8==7:
            B(CR[0],t+br-min(len(CR[0])/SR,br*1.5),.30,.5)
            for k in range(8):B(pick(GI),t+2*b+k*b/4,.22+.07*k,.5);B(timp(33+12 if k%2 else 38),t+2*b+k*b/4,.22+.06*k,.42)
        if i%8==0:B(pick(CY),t,.50,.4)
    for o,N,up in((0,T1,0),(8,T1,1),(20,T1[7:],0),(24,T2,1)):
        t=o*br;line(B,hn,N,t,b,.74,.38,0 if up else 0,.25);line(B,hn,N,t,b,.50,.30,-12,.25);line(B,tb,N,t,b,.44,.66,-12,.22)
        for q,(m,d) in zip([sum(x[1] for x in N[:k]) for k in range(len(N))],N):B(choir(m,d*b*1.02,'ah',a=.05,r=.3),t+q*b,.24 if up else .16,.5)
        if up:line(B,tp,N,t,b,.40,.60,0,.2);line(B,vl,N,t,b,.50,.25,12 if o==8 else 0,.2);line(B,vl,N,t,b,.36,.34,0,.2)
    B.room(3.0,.40,4800)
    C=Mix(32,1)
    for m,g in((38,.16),(45,.12),(50,.07)):C((bl if m<40 else cl)(m,30,3.,2.5),0,g,.6)
    for i in range(2):C(wind(20,380),i*13,.05,.3+.4*i)
    for s,m,d in((1,50,2.2),(3.4,62,2.2),(5.8,57,3.6),(11,50,2.2),(13.4,62,2.2),(15.8,57,3.0),(19.2,60,1.2),(20.6,62,3.4)):C(hn(m,d,.06,.7),s,.42,.44)
    C(vl(69,7,2.5,2.5),24,.07,.3);C(vl(74,6,2.5,2.5),25,.05,.35);C.room(4.2,.75,3000)
    I=Mix(6.3,0);I(thunder(4.5,1.1),.03,.55);I(pick(BD),.05,1.2);I(timp(38),.05,1.);I(pick(CY),.05,.5)
    for m in(38,45,50,57):I(tb(max(41,m),2.6,0,.5),.05,.30,.62);I(hn(m+12,2.6,0,.5),.05,.24,.38)
    I(tu(38,2.6,0,.5),.05,.5)
    for k in range(14):I(timp(38),2.9+k*b/4*2*.5,.14+.05*k,.42);I(pick(GI),2.9+k*b/4,.10+.05*k,.5);I(cs(38,.1),2.9+k*b/4,.2+.05*k,.6);I(vs(62+(k%3)*3,.09),2.9+k*b/4,.12+.03*k,.3)
    I(CR[0],4.3-min(len(CR[0])/SR,2.4),.3,.5);I.room(2.7,.34,4600)
    E=Mix(22,0)
    for m,g in((50,.10),(57,.08)):E(cl(m,20,4.,6),.2,g,.6)
    for s,m,d in((6.6,62,1.6),(8.3,74,1.6),(10,81,3.4),(13.4,79,.8),(14.2,77,1.4),(15.6,76,.8),(16.4,74,4.6)):
        E(vl(m,d*1.05,.05,.5),s,.48,.27);E(vl(m-12,d*1.05,.05,.5),s,.34,.35);E(hn(m-12,d*1.02,.02,.4),s,.44,.4);E(fl(m+12 if m<80 else m,d,.05,.4),s,.14,.2);E(choir(m if m<78 else m-12,d*1.1,'ah',a=.1,r=.6),s,.13,.5)
    for s,c,d in((6.6,(38,50,57,62,66),3.3),(10,(34,46,53,58,62),3.3),(13.4,(36,48,55,60,64),2.9),(16.4,(38,50,57,62,66),5)):
        for m in c:E((bl if m<40 else cl)(m,d,.05,.9),s,.20,.64);E(hq(m,d,.05,.7) if m>45 else tu(max(34,m),d,.03,.7),s,.20,.5)
        E(timp(c[0]),s,.55,.42);E(pick(BD),s,.5,.5)
    E(pick(CY),10,.35,.4);E(pick(CY),16.4,.45,.4)
    for i,m in enumerate((62,66,69,74,78,81,86)):E(hp(m,3.5,0,1.),16.5+i*.11,.22,.25+.07*i);E(hp(m,3.5,0,1.),9.9+i*.07,.14,.25+.07*i)
    E.room(3.8,.55,4200);bossfile3('boss_wyrm',I,A,B,C,E,br,-16.0,(1.,1.,1.06,.55,.9))
def stormclimb():                                                                       # a march into the wind: it never arrives
    b=60/104;br=4*b;M=Mix(24*br,1);P=['Dm','Dm','Bb','C','Dm','Gm','Bb','A']
    for i in range(24):
        t=i*br;c=P[i%8];lo,tr=CH[c];h=i//8;L=lo+12 if lo<36 else lo;M(wind(br*1.7,480+240*(i%3)),t,.09,.15+.7*((i*5)%8)/8)
        for k in range(8):M(cs(L+(0,0,7,0,12,0,7,3)[k],.16),t+k*b/2+hu(.004),.55*(1. if k%4==0 else .55),.62);h and M(as_(tr[(k*2)%3],.13),t+k*b/2+hu(.004),.34*(1. if k%4==0 else .6),.45)
        for q,g in((0,.9),(2.5,.4),(3,.55)):M(pick(GI),t+q*b,.42*g,.5)
        M(timp(lo%12+36),t,.34,.42);M(bl(lo,br*.96,.05,.3),t,.22,.7)
        for m in tr:M(cl(m-12,br*.97,.15,.4),t,.10,.64);h==2 and M(vl(m+12,br*.97,.2,.4),t,.07,.3)
    for o in(1,2):line(M,hn,ME_A,o*8*br,b,.34+.1*(o==2),.38,0,.3)
    line(M,vl,ME_A2,2*8*br,b,.28,.27,0,.3);M.room(3.0,.45,3600);loopfile(M,'stormclimb',-19)
if __name__=='__main__':
    for n in _a[2:] or ['boss_wyrm','stormclimb']:globals()[n]()
