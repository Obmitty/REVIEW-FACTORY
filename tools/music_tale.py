#!/usr/bin/env python3
"""The story Corin's dad told, and the snow (Tim, 2 Jan 2027). Original, played on the VSCO 2 Community Edition samples (CC0), like tools/music_wyrm.py, whose instruments it borrows.
  tale_maj   before there was anything .. the Reach. 79.5 to the minute: bar 6 (15.1 s) = the world appears, bar 8 (21.1 s) = the real country, everything plays
  tale_dark  the Undervault. No key, no bar to hold on to: a heart, scraping strings, low brass that leans on one wrong note. 16 s in it stands in front of you
  tale_pro   the In-Between and the souls: one horn, a choir far off
  snowride   riding the board; snowride_f = the same bars, the fight over the top: both run together, the second is only turned up (LAYM in index.html)
  stormclimb_f = the fight layer for stormclimb (same 24 bars at 104)
python3 tools/music_tale.py SAMPLES [name ...]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));_b=sys.argv[:]
from music_wyrm import *
import music_wyrm as W
pick=W.pick;hu=W.hu
def sec(n):return int(n*SR)
CH.update({'DD':(38,(62,66,69)),'A/C#':(37,(61,64,69)),'Bm':(35,(59,62,66)),'GG':(31,(59,62,67)),'D/F#':(42,(57,62,66)),'Asus':(33,(57,62,64)),'AA':(33,(57,61,64)),'Bb^':(34,(58,62,65)),'C^':(36,(60,64,67)),'F#m':(42,(61,66,69)),'E':(40,(59,64,68))})
def fade(x,a,r):
    y=x.copy();n=min(len(y),sec(a));y[:n]*=np.linspace(0,1,n)**1.5
    n=min(len(y),sec(r));y[-n:]*=np.linspace(1,0,n)**1.2;return y
def bend(x,c):                                                                       # x read at a speed of 2**(c/12), c = semitones along the way
    q=2**(np.interp(np.linspace(0,1,len(x)),np.linspace(0,1,len(c)),c)/12);p=np.cumsum(q);p=p[p<len(x)-1];return np.interp(p,np.arange(len(x)),x)
def horns(M,N,t,b,g,tr=0):line(M,hn,N,t,b,g,.36,tr,.22);line(M,hn,N,t,b,g*.55,.30,tr-12,.22);line(M,tb,N,t,b,g*.5,.66,tr-12,.2)
TH=[(62,2),(69,2),(67,1),(66,1),(64,2),(66,1.5),(67,.5),(69,1),(74,1),(73,2),(71,2),(74,2),(78,3),(76,1),(74,2),(71,1),(74,1),(73,1),(74,1),(76,2),(81,4)]     # the Teller's tune: a fifth up, and it does not come down again
def ORGAN(m,d,a=.03,r=.5):                                                           # the samples' organ names its notes another way; this one is added up from pipes, 8', 4', 2 2/3' and 2'
    t=np.arange(int((d+r)*SR))/SR;f=440*2**((m-69)/12);x=sum(g*np.sin(2*np.pi*f*k*(1+e)*t+k) for k,g,e in((1,1.,0),(1,.5,.0012),(2,.55,.0006),(3,.28,-.0005),(4,.34,.0009),(6,.12,0),(8,.12,-.0008)) if f*k<9000)*.3;e=np.minimum(1,t/max(a,.02))*np.minimum(1,np.maximum(0,(d+r-t))/r);return x*e
def tale_maj():
    b=60/79.5;br=4*b;n=16;M=Mix(n*br,1);org=ORGAN;P=['DD','DD','GG','DD','Asus','DD','GG','Asus','DD','A/C#','Bm','GG','D/F#','GG','Bb^','C^']
    for m,g in((38,.14),(45,.08)):M((bl if m<40 else cl)(m,5*br,3.5,2.),0,g,.6)
    for i in range(n):
        t=i*br;c=P[i];lo,tr=CH[c];L=lo+12 if lo<36 else lo;k=min(1.,.25+.13*i) if i<5 else .85 if i<7 else 1.
        if i<7:
            for j in range(8):M(hp((tr*3)[j%6]+12*((j%6)//3)+(0 if i<2 else 0),2.6,0,1.),t+j*b/2+hu(),.10+.05*k,.25+.06*j)
            for m in tr:M(vl(m+(12 if i>2 else 0),br*1.02,.8,.9),t,.06+.10*k,.30);M(cl(m-12,br*1.02,.6,.8),t,.06+.10*k,.64)
            if i>1:
                for j,m in enumerate(tr):M(choir(m,br*1.02,'oo' if i<5 else 'ah',a=.5,r=.7),t,.05+.13*k,.3+.2*j)
        if i in(5,6):
            M(timp(lo%12+36),t,.55,.42);M(pick(BD),t,.6,.5);M(tu(L,br*.98,.05,.4),t,.34,.6)
            for m in tr:M(hq(m,br*.98,.1,.4),t,.26,.38);M(tb(m-12,br*.98,.08,.3),t,.20,.66)
            for q in range(16):M(vs(tr[q%3]+12+(12 if q%6>2 else 0),.1),t+q*b/4+hu(.004),.20+.01*q,.28)
        if i>=7:
            g=.72 if i==7 else 1.
            for q in range(16):
                ac=1. if q%4==0 else .6;S=[tr[0],tr[1],tr[2],tr[0]+12,tr[1]+12,tr[2]+12,tr[1]+12,tr[0]+12];M(vs(S[q%8]+12,.09),t+q*b/4+hu(.004),.34*ac*g,.27);M(as_(S[(q+3)%8],.09),t+q*b/4+hu(.004),.34*ac*g,.45)
                if q%2==0:M(cs(L+(0,7,12,7)[q//2%4],.18),t+q*b/4+hu(.004),.55*ac*g,.62)
            for m in tr:M(org(m,br*1.01,.03,.5),t,.10*g,.5);M(hn(m,br*.99,.03,.3),t,.20*g,.38);M(tb(m-12,br*.98,.03,.25),t,.24*g,.66);M(vl(m+12,br*1.02,.08,.5),t,.14*g,.3)
            M(org(L-12 if L>47 else L,br*1.01,.02,.5),t,.24*g,.5);M(tu(L,br*.98,.02,.3),t,.42*g,.6);M(bl(lo,br*.98,.03,.3),t,.30*g,.7)
            for j,m in enumerate(tr):M(choir(m+(12 if m<61 and i>10 else 0),br*1.01,'ah',a=.06,r=.5),t,.26*g,.28+.2*j)
            for q,h in((0,1.),(2,.55),(3,.35),(3.5,.45)):M(timp(lo%12+36),t+q*b,.55*h*g,.42)
            M(pick(BD),t,.9*g,.5);M(pick(GI),t,.45*g,.5);M(pick(GI),t+2*b,.28*g,.5)
            if i%2:
                for q in range(8):M(pick(SN),t+2*b+q*b/4,(.03+.018*q)*g,.55)
    for t,g in((5*br,.42),(7*br,.5),(8*br,.40),(12*br,.42),(14*br,.45)):M(pick(CY),t,g,.4)
    for t in(5*br,7*br,12*br):M(CR[0],t-min(len(CR[0])/SR,1.6*br),.30,.5)
    horns(M,[(50,2),(57,2),(62,4)],5*br,b,.5,12);horns(M,TH,7*br,b,.72);line(M,tp,TH,7*br,b,.40,.60,0,.2);line(M,vl,TH,7*br,b,.50,.25,12,.25);line(M,fl,TH,7*br,b,.12,.2,12,.2)
    M.room(3.6,.48,5200);loopfile(M,'tale_maj',-15.5,128)
def tale_dark():
    vt=Ins('Strings/Violin Section/Trem','.','top');ct=Ins('Strings/Cello Section/trem','.','top');bt=Ins('Strings/Solo Contrabass/Trem','.','top');GO=one('VSCO 1 Percussion/varMetal/Gong/**/*.wav',9.);GO=sorted(GO,key=len)[-4:];TR=one('Percussion/Timpani/Rolls/*.wav',6.)
    D=32.;M=Mix(D,1)
    def hit(t,g=1.,hi=1):
        M(pick(BD),t,1.5*g,.5);M(pick(GI),t,1.0*g,.45);M(pick(GI),t+.03,.8*g,.58);M(thunder(5.,1.),t,.7*g,.5);M(pick(GO),t,.55*g,.5);M(timp(37),t,.8*g,.42);M(timp(38),t,.7*g,.55)
        for m in(37,38,44,49,50):M(tb(max(41,m),2.6,0,1.1),t+hu(.01),.42*g,.6+.02*(m%4))
        for m in(36,37):M(tu(m,3.2,0,1.2),t,.55*g,.6)
        if hi:
            for i,m in enumerate((84,85,86,91,92)):M(fade(vt(m,1.7,0,.9),.0,1.),t+hu(.01),.34*g,.18+.06*i)
    def lub(t,g):M(pick(BD),t,.95*g,.5);M(timp(36),t,.35*g,.45);M(pick(BD),t+.24,.6*g,.5)
    hit(.0,1.)
    for m,g in((26,.30),(27,.22)):M(bl(max(28,m),D,1.,2.),0,g,.7)
    for m,a,g in((36,1.,.30),(37,3.,.26),(42,7.,.20)):M(fade(ct(m,D-a,1.,1.),1.5,2.),a,g,.62)
    for m,a,g in((73,3.5,.10),(74,5.,.11),(79,8.5,.12),(80,10.,.13)):M(fade(vt(m,16-a,1.,.2),2.5,.15),a,g,.25)
    t=2.2;i=0
    while t<15.2:lub(t,.45+.035*t);t+=1.15-.035*t;i+=1                                # the heart goes faster
    for k,(t0,n0,c) in enumerate(((5.4,76,(0,-1,-5,-12)),(8.1,71,(0,1,6,9)),(10.6,80,(0,-2,-3,-14)),(12.4,69,(0,3,7,15)),(13.6,74,(0,4,9,18)))):   # something sharp drawn along stone
        for j in range(4):M(fade(bend(vt(n0+j,3.4,.1,.3),[q*(1+.07*j) for q in c]),.25,.5),t0+hu(.03),.15+.02*k,.12+.22*j)
    for j,m in enumerate((49,50,56,61,62,67)):M(fade(choir(m,7.2,'oo',a=3.,r=.3),3.,.2),8.8,.10+.016*j,.2+.12*j);M(fade(choir(m,3.4,'ah',a=1.5,r=.1),1.8,.08),12.6,.14,.8-.12*j)
    for m,a in((41,9.),(42,10.6),(47,12.),(48,13.2)):M(fade(tb(m,16-a,.5,.1),1.6,.06),a,.26,.66);M(fade(hn(m+12,16-a,.5,.1),1.6,.06),a,.18,.36)
    M(fade(TR[-1],2.4,.1)[:sec(4)],12.,.6,.45);c=CR[0];M(c,16-len(c)/SR,.50,.5)
    hit(16.,1.45);hit(17.9,.95,0);hit(19.6,1.05,0)
    for q in range(40):                                                                 # it is awake: a limping run in the low strings
        t=16.6+q*.31+(.09 if q%3==1 else 0);n=(38,38,39,38,44,38,39,45)[q%8];M(cs(n,.14),t,.72*(1 if q%8==0 else .6),.63);M(bs(n-12 if n>40 else n,.16),t,.5,.7)
        if q%8 in(0,3,6):M(tbs(n+(12 if q%16>7 else 0),.25),t,.34,.66);M(pick(GI),t,.5,.5)
    for a,ms in((18.,(61,62,68,69)),(21.5,(62,63,69,74)),(25.,(64,65,71,76))):
        for j,m in enumerate(ms):M(choir(m,3.2,'ah',a=.25,r=.8),a,.24,.25+.17*j);M(fade(bend(vt(m+12,3.2,.1,.4),(0,.6,-.6,1.,-7)),.1,.7),a,.17,.15+.1*j)
    hit(28.5,.8,0);M.room(4.4,.55,4200);loopfile(M,'tale_dark',-14.5,128)
def tale_pro():
    D=36.;M=Mix(D,1)
    for m,g in((38,.14),(45,.10)):M((bl if m<40 else cl)(m,D,2.,2.),0,g,.6)
    M(wind(20,300),0,.05,.3);M(wind(20,420),15,.05,.7)
    for i,(ms) in enumerate(((50,57,62,65),(46,53,58,62),(43,50,58,62),(45,52,57,61),(50,57,62,65),(46,53,58,65))):
        for j,m in enumerate(ms):M(choir(m+(12 if j else 0),6.4,'oo',a=1.6,r=1.9),i*6,.13,.2+.2*j)
        M(timp(ms[0]%12+36),i*6,.16,.42)
        for j in range(6):M(hp(ms[j%4]+12*(1+j//4),3.,0,1.),i*6+1.+j*.62+hu(),.10,.25+.09*j)
    for s,m,d in((1.5,62,2.4),(4.,69,3.2),(7.4,65,2.),(9.6,64,1.2),(11.,62,4.),(18.5,62,2.4),(21.,70,3.4),(24.6,69,2.),(26.8,65,1.4),(28.4,64,5.)):M(hq(m,d,.15,.9),s,.34,.40)
    for s,m,d in((12.5,81,5.),(30.,82,2.6),(32.8,81,3.)):M(vl(m,d,1.2,1.5),s,.10,.28)
    M.room(4.8,.80,3600);loopfile(M,'tale_pro',-19)
RP=['DD','C^','GG','DD','Bm','GG','AA','AA'];RQ=['Bm','GG','DD','AA','Bm','GG','E','AA']
RA=[(69,1),(74,2),(76,1),(78,1.5),(76,.5),(74,1),(72,1),(71,1.5),(74,.5),(79,2),(78,3),(None,1),(78,1),(81,2),(78,1),(79,1),(78,.5),(76,.5),(74,2),(76,4),(73,2),(76,2)]
RB=[(78,2),(83,2),(81,1),(79,1),(78,1),(76,1),(78,1.5),(76,.5),(74,2),(76,2),(73,1),(69,1),(78,2),(83,1),(86,1),(85,1),(83,1),(81,2),(80,1.5),(83,.5),(88,2),(85,2),(81,2)]
rest=lambda N:[(m or 0,d) for m,d in N]
def snowride(part=0):
    b=60/138;br=4*b;n=24;M=Mix(n*br,1)
    for i in range(n):
        t=i*br;h=i//8;c=(RQ if h==1 else RP)[i%8];lo,tr=CH[c];L=lo+12 if lo<36 else lo;S=[tr[0],tr[1],tr[2],tr[0]+12,tr[1]+12,tr[0]+12,tr[2],tr[1]]
        if not part:
            for k in range(16):
                ac=1. if k%4==0 else .55;M(vs(S[k%8]+12,.08),t+k*b/4+hu(.003),.36*ac,.26);M(as_(S[(k+2)%8],.08),t+k*b/4+hu(.003),.38*ac,.46)
                if k%2==0:M(cs(L+(0,12,7,12,0,12,7,12)[k//2],.14),t+k*b/4+hu(.004),.52*(1 if k%8==0 else .55),.63)
                if k%4!=1:M(pick(SP),t+k*b/4,.055 if k%4 else .10,.58)
            for q,g in((0,.7),(1.5,.3),(2.5,.42),(3.5,.25)):M(pick(GI),t+q*b,.34*g,.5)
            M(bl(lo,br*.96,.03,.2),t,.22,.7)
            for m in tr:M(hq(m,br*.97,.06,.3),t,.13,.38)
            for k in range(8):M(hp(S[k]+12,1.4,0,.6),t+k*b/2+hu(),.08,.3+.05*k)
            if i%8==7:M(CR[0],t+br-min(len(CR[0])/SR,br),.12,.5)
            if i%8==0:M(pick(CY),t,.18,.4)
        else:
            for k in range(16):
                if k%4==1:continue
                ac=1. if k%8==0 else .6 if k%4==0 else .42;M(cs(L,.10),t+k*b/4+hu(.004),.85*ac,.62);M(bs(lo,.11),t+k*b/4+hu(.004),.6*ac,.7)
            for q,g in((0,1.),(.75,.45),(1.5,.7),(2,.8),(2.75,.45),(3.5,.65)):M(pick(GI),t+q*b,.75*g,.5)
            M(pick(BD),t,.95,.5);M(pick(BD),t+2.5*b,.5,.5);M(timp(lo%12+36),t,.55,.42);M(timp((lo+7)%12+36),t+2*b,.36,.42)
            for q in(1,3):M(pick(SN),t+q*b,.42,.55)
            for k in range(8):
                if k%2:M(pick(SN),t+k*b/2,.10,.56)
            for q,d in((0,.4),(1.5,.25),(3,.4)):
                for m in tr:M(tbs(m-12,d*b*1.6),t+q*b,.30,.66);M(ts(m+(12 if m<62 else 0),.16),t+q*b,.15,.6)
            M(tu(L,br*.9,0,.15),t,.36,.6)
            if h:
                for j,m in enumerate(tr):M(choir(m,br*.97,'ah',a=.05,r=.25),t,.20,.3+.2*j)
            if i%4==3:
                for k in range(8):M(pick(SN),t+2*b+k*b/4,.10+.05*k,.55)
            if i%4==0:M(pick(CY),t,.42,.4)
    N=[rest(RA),rest(RB),rest(RA)]
    for h in range(3):
        t=h*8*br
        if not part:line(M,(fl if h==0 else vl),N[h],t,b,.34 if h==0 else .40,.25,0 if h else 0,.15);line(M,hq if h==0 else hn,N[h],t,b,.34,.40,-12,.15)
        else:line(M,hn,N[h],t,b,.55,.36,-12,.14);h and line(M,tp,N[h],t,b,.34,.60,-12 if h==1 else 0,.12)
    M.room(2.3,.30,5400);loopfile(M,'snowride_f' if part else 'snowride',-15.5 if part else -18.5)
def snowride_f():snowride(1)
def stormclimb_f():
    b=60/104;br=4*b;M=Mix(24*br,1);P=['Dm','Dm','Bb','C','Dm','Gm','Bb','A']
    for i in range(24):
        t=i*br;c=P[i%8];lo,tr=CH[c];h=i//8;L=lo+12 if lo<36 else lo
        for k in range(16):
            if k%4==1:continue
            ac=1. if k%8==0 else .6 if k%4==0 else .42;M(cs(L+(0,0,0,0,0,0,7,0,0,0,0,0,12,0,7,3)[k],.11),t+k*b/4+hu(.004),.95*ac,.62);M(bs(lo,.12),t+k*b/4+hu(.004),.6*ac,.7)
        for q,g in((0,1.),(1.5,.6),(2.5,.7),(3,.5),(3.5,.55)):M(pick(GI),t+q*b,.75*g,.5)
        M(pick(BD),t,.95,.5);M(pick(BD),t+2.5*b,.55,.5);M(timp(lo%12+36),t,.55,.42)
        for q in(1,3):M(pick(SN),t+q*b,.36,.55)
        for q,d in((0,1.3),(1.5,.3),(2.5,.9)):
            for m in tr:M((tb if d>1 else tbs)(m-12,d*b,0,.1),t+q*b,.27,.66)
            M(tu(L,d*b,0,.1),t+q*b,.42,.6)
        for k in range(16):M(vs(tr[k%3]+12+(12 if k%6>2 else 0),.09),t+k*b/4+hu(.004),.24,.28)
        if h:
            for j,m in enumerate(tr):M(choir(m,br*.96,'ah',a=.05,r=.3),t,.20,.3+.2*j)
        if i%4==3:
            for k in range(8):M(pick(SN),t+2*b+k*b/4,.10+.045*k,.55)
        if i%4==0:M(pick(CY),t,.40,.4)
    for o in range(3):line(M,tp if o else hn,ME_A if o<2 else ME_A2,o*8*br,b,.36,.58,12 if o==1 else 0,.15)
    M.room(2.7,.34,4600);loopfile(M,'stormclimb_f',-16)
if __name__=='__main__':
    for n in _b[2:] or ['tale_maj','tale_dark','tale_pro','snowride','snowride_f','stormclimb_f']:globals()[n]()
