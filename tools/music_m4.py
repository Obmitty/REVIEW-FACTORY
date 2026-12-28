#!/usr/bin/env python3
"""Mission 4's music, original, synthesised from scratch with the instruments of music_m3.py. One melody runs through all of it (TH, a music-box lullaby).
  dreamwood canopy and temple | dreamrun the sixty seconds | dream Sorrel's dream | lostfolk the way home | boss_moth: A almost silent, B the same tune backwards and warped, C the full orchestra, E the ending
python3 tools/music_m4.py [name ...]   prints the loop points for bossMusic('boss_moth',…) in index.html"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from music_m3 import *
# (beat, note, beats): sixteen bars of three, E minor leaning to G; it only comes home at the very end
TH=[(0,71,2),(2,76,1),(3,75,2),(5,71,1),(6,79,2),(8,78,1),(9,76,3),(12,74,2),(14,76,1),(15,71,2),(17,67,1),(18,69,2),(20,71,1),(21,66,3),
    (24,71,2),(26,76,1),(27,75,2),(29,71,1),(30,79,2),(32,83,1),(33,81,3),(36,79,2),(38,76,1),(39,74,2),(41,71,1),(42,69,1),(43,71,1),(44,66,1),(45,64,3)]
CH=[(40,(64,67,71)),(47,(63,66,71)),(36,(64,67,72)),(40,(64,67,71)),(43,(62,67,71)),(40,(64,67,71)),(45,(60,64,69)),(47,(63,66,69)),(40,(64,67,71)),(47,(63,66,71)),(36,(64,67,72)),(45,(60,64,69)),(43,(62,67,71)),(36,(60,64,67)),(47,(63,66,69)),(40,(64,67,71))]
def mbox(m,d=2.6,b=1.):                               # one tooth of the comb: bright click, thin body, uneven overtones
    t=T(d);f=hz(m);x=np.sin(TAU*f*t)*np.exp(-t*2.6)+.42*b*np.sin(TAU*f*2.997*t+1)*np.exp(-t*6)+.20*b*np.sin(TAU*f*6.27*t)*np.exp(-t*15)+.10*b*np.sin(TAU*f*9.1*t)*np.exp(-t*30)
    return x*env(len(t),.0015,.3)
def wingb(d=.55,g=1.):t=T(d);return low(rng.normal(0,1,len(t)),240,40)*np.sin(np.pi*np.minimum(1,t/d))**2*4*g
def box(M,b,g,oct=12,br=1.,sw=0,t0=0,pan=.5):
    for q,m,d in TH:M(mbox(m+oct,3.2,br),t0+q*b+(rng.random()*sw),g,pan+.12*((m%5)/5-.4))
def dreamwood():
    b=.92;M=Mix(48*b*2,1)
    for r in(0,1):
        t0=r*48*b
        for i,(lo,c) in enumerate(CH):
            M(strs(lo-12,3*b*1.25,fc=420,a=1.1,r=1.3),t0+i*3*b,.24,.5)
            for m in c:M(choir(m,3*b*1.3,'oo',a=1.2,r=1.4),t0+i*3*b,.055,.25+.09*(m%6))
        for q,m,d in TH:
            if r==0 and q<24 or r==1 and q>=24:M(mbox(m+12,3.4,.7),t0+q*b+rng.random()*.03,.16,.35+.3*((m%7)/7))
        for k in range(5):M(low(rng.normal(0,1,int(2.4*SR)),900,260)*env(int(2.4*SR),1.,1.2),t0+rng.random()*44*b,.05,rng.random())
    M.room(3.6,.6,3200);save(M.b,'dreamwood',-21)
def dream():
    b=.80;M=Mix(48*b,1)
    for i,(lo,c) in enumerate(CH):
        t0=i*3*b
        for m in(lo,)+c:M(ens(m,3*b*1.35,fc=900,v=5,cents=20,vib=.012,a=.7,r=1.),t0,.085,.2+.1*(m%6))
        for k in range(6):M(mbox(c[(0,1,2,1,2,1)[k]]+24,1.6,.4),t0+k*b/2,.055,.2+.12*k)
    box(M,b,.20,12,.9,.02);M.room(3.2,.65,3600);save(M.b,'dream',-19)
def dreamrun():
    b=60/152;M=Mix(48*b*2,1)
    for r in(0,1):
        t0=r*48*b
        for i,(lo,c) in enumerate(CH):
            for k in range(6):M(stac(lo+(0,12,7,12,0,12)[k],.18,1700),t0+(i*3+k/2)*b,.34 if k==0 else .20,.5);M(stac(c[k%3]+12,.13,3200),t0+(i*3+k/2)*b,.09,.7)
            M(drum(66,42,.7,5,.35),t0+i*3*b,.75);M(drum(120,90,.18,18,.9),t0+(i*3+2)*b,.22,.6)
            if r:
                for m in c:M(strs(m,3*b*1.05,fc=2200,a=.12,r=.25),t0+i*3*b,.07,.3)
        for q,m,d in TH:M(strs(m+(12 if r else 0),d*b*1.05,fc=3000,a=.05,r=.15),t0+q*b,.17,.4);M(mbox(m+12,1.4),t0+q*b,.12,.6)
    M.room(1.8,.3,3400);save(M.b,'dreamrun',-17)
def orch(M,b,t0,big):                                 # the lullaby, as it was meant to go
    for i,(lo,c) in enumerate(CH):
        s=t0+i*3*b;M(strs(lo-12,3*b*1.1,fc=700,a=.12,r=.4),s,.42,.5);M(brass(lo,3*b*.98,fc2=1200,a=.10,r=.3),s,.20 if big else .10,.55);M(drum(58,38,1.4,3.4,.3),s,.8 if big else .35)
        for m in c:M(choir(m,3*b*1.1,'ah',a=.25,r=.5),s,.10 if big else .06,.25+.09*(m%6));M(strs(m,3*b*1.05,fc=1900,a=.2,r=.4),s,.10,.3+.07*(m%5))
        for k in range(6):M(stac(c[(0,1,2,1,2,1)[k]]+12,.24,3000),s+k*b/2,.085 if big else .05,.72)
    for q,m,d in TH:
        s=t0+q*b;M(strs(m,d*b*1.06,fc=3400,a=.07,r=.2),s,.24,.38);M(strs(m+12,d*b*1.06,fc=4200,a=.07,r=.2),s,.15,.32);M(mbox(m+12,2.4),s,.10,.6);big and M(brass(m-12,d*b,fc2=2100,a=.05),s,.20,.58)
def lostfolk():
    b=.74;M=Mix(48*b*2,1);box(M,b,.22,12,.9,.01)
    for i,(lo,c) in enumerate(CH):
        for m in(lo,)+c:M(strs(m,3*b*1.2,fc=800+i*50,a=.6,r=.9),i*3*b,.05+.004*i,.3+.08*(m%6))
    orch(M,b,48*b,True);M.room(3.0,.5,3800);save(M.b,'lostfolk',-17)
def boss_moth():
    # A: wings in the dark, and the box turning somewhere
    b=32/48;A=Mix(32,1);t=0
    for k in range(16):A(wingb(.62,1.),k*2.0,.26,.25+.5*((k*5%8)/8));A(wingb(.5,.8),k*2.0+.42,.18,.3+.4*((k*5%8)/8))
    for q,m,d in TH:
        if (q//3)%4!=3:A(mbox(m+12,3.6,.8),q*b+rng.random()*.05,.17,.62-.25*((m%7)/7))
    A(ens(28,32*.97,fc=260,v=4,a=3,r=3),0,.13);[A(strs(m,7,fc=2600,a=3,r=3,v=6,cents=26),s,.028,p) for m,s,p in((87,4,.2),(86,13,.8),(90,22,.3))];A.room(4.2,.75,3200)
    # B: the same tune from its end to its beginning, every note played back to front, the pitch never quite still
    B=Mix(32,1);R0=Mix(32,1);box(R0,b,.30,12,1.);
    for q,m,d in TH:R0(ens(m,d*b*1.1,fc=1700,v=5,cents=16,a=.03,r=.3),q*b,.13,.4)
    R0.room(2.6,.6);x=R0.b[:,::-1];n=x.shape[1];tt=np.arange(n)/SR;wp=np.clip(np.arange(n)+SR*(.0065*np.sin(TAU*tt/32*13)+.0035*np.sin(TAU*tt/32*37)),0,n-1).astype(np.int64);x=x[:,wp];x=x*(1+.12*np.sin(TAU*tt/32*96));B.b[:,:n]+=x[:,:B.b.shape[1]]*1.15
    for i in range(16):
        s=i*2.0;lo=CH[15-i][0]
        for k in range(8):B(stac(lo-12+(0,0,12,0,1,0,12,6)[k],.20,1000),s+k*.25,.42 if k%4==0 else .24,.45+.1*(k%2))
        B(drum(62,36,1.1,4,.4),s,.9);B(drum(62,36,.7,6,.4),s+1.25,.45);B(strs(lo+24+(i%2),2.1,fc=2400,a=.5,r=.5,gl=-1),s,.12,.3);i%4==3 and [B(drum(96,60,.35,9,.7),s+1.+k*.25,.2+.08*k,.3+.12*k) for k in range(4)]
    B.room(2.2,.38,3000)
    # C: everybody, and the right way round
    C=Mix(32,1);orch(C,b,0,True)
    for i in range(16):
        for k in range(12):C(stac(CH[i][0]+(0,7,12)[k%3],.15,1500),i*2+k/6,.17 if k%3 else .28,.42)
        C(drum(110,80,.22,14,.9),i*2+4/3,.35,.6)
    C.room(2.4,.36,3600)
    I=Mix(8,0);[I(wingb(.7,1.),q,.4+.05*q,.5) for q in(.2,1.3,2.4,3.4,4.3,5.1)];I(drum(54,28,3,1.8,.4),.05,.8);[I(mbox(m,4,.8),q,.26) for q,m in((1.0,83),(2.2,88),(3.0,87),(4.6,83))];[I(strs(m,5.6,fc=1500,a=4.5,r=.3),1.2,.14) for m in(40,46,52)];I.room(3.6,.6,2800)
    E=Mix(9,0);E(drum(58,34,2.4,2,.4),.03,1.0);[E(strs(m,3.4,fc=2400,a=.03,r=2.4),.03,.16) for m in(40,52,59,64,67,71)];[E(choir(m,3.6,'ah',a=.05,r=2.4),.03,.13) for m in(64,67,71)];[E(mbox(m+12,4.5,.9),2.2+i*.62,.24-.015*i) for i,m in enumerate((69,71,66,64,71,76))];[E(strs(m,3.6,fc=900,a=1.,r=2.2),5.2,.10) for m in(40,52,59,64,68)];E.room(3.6,.65)
    bossfile3('boss_moth',I,A,B,C,E,2.0,-17.5,(1.,.42,1.,1.15,1.1))
if __name__=='__main__':
    for n in sys.argv[1:] or ['dreamwood','dream','dreamrun','lostfolk','boss_moth']:globals()[n]()
