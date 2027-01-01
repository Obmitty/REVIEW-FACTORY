#!/usr/bin/env python3
"""Mission 6's music, original, synthesised with the instruments of music_m3.py. A minor with a raised sixth; one tune, WY, made from the shepherds' three notes (low, high, middle).
  stormclimb the cliffs, the chain road, the ridge | stormeye the calm in the middle
  boss_wyrm: A the chained peak (choir, drums, thunder on the beat), B the ride (strings at a run, the tune in the horns, wind), C the horn (one horn, alone, and it stops before the end: Corin plays the rest), E the answer
python3 tools/music_m6.py [name ...]   prints the loop points for bossMusic('boss_wyrm',…)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from music_m5 import *
WY=[(0,57,2),(2,69,2),(4,64,3),(7,67,1),(8,69,2),(10,71,1),(11,72,1),(12,67,4),(16,57,2),(18,69,2),(20,76,3),(23,74,1),(24,72,2),(26,71,1),(27,67,1),(28,69,4)]
BW=[33,33,36,31,33,38,28,33]
def thunder(d=3.,g=1.):
    t=T(d);x=low(rng.normal(0,1,len(t)),150,28)*np.exp(-t*1.1)*(1+.6*np.sin(TAU*3.1*t+1)*np.exp(-t))*7+low(rng.normal(0,1,len(t)),2600,500)*np.exp(-t*16)*.8
    return x*env(len(t),.004,.6)*g
def horn(m,d,g=1.):return (brass(m,d,fc2=1500,a=.10,r=min(.7,d*.3))+.35*ens(m,d,fc=900,v=3,a=.12,r=min(.7,d*.3)))*g
def stormclimb():
    b=60/92;M=Mix(64*b,1)
    for i in range(16):
        t=i*4*b;lo=BW[i%8];M(ens(lo,4.3*b,fc=300,v=5,a=.5,r=.9),t,.20);M(wind(4*b*1.7,500+260*(i%3)),t,.15,.15+.7*((i*5)%8)/8)
        for q,h,v in((0,0,.55),(2.5,0,.28),(3,1,.22)):M(frame(h),t+q*b,v*(1 if i%8>1 else .5),.4+.2*h)
        for k in range(8):
            if i%4>1:M(stac(lo+(12,19,24,19,12,19,22,19)[k],.20,1000),t+k*b/2,.11,.3+.4*(k%2))
        if i%4==0:M(drum(74,36,1.6,3.,.5),t,.5)
    for q,m,d in WY[:8]:M(horn(m,d*b*1.05),(16+q)*b,.13,.4)
    for q,m,d in WY[:3]:M(strs(m+12,d*b*1.2,fc=1900,a=.5,r=.8),(48+q)*b,.07,.65)
    M.room(3.2,.5,3000);save(M.b,'stormclimb',-20)
def stormeye():
    M=Mix(54,1);M(ens(33,52,fc=300,v=5,a=6,r=6),0,.15);M(ens(45,52,fc=420,v=5,a=8,r=6),1,.07,.4)
    for i in range(5):M(wind(15,300+60*(i%3)),i*10,.05,.2+.14*i)
    for s,m in((4,69),(9,76),(11,72),(19,67),(24,64),(31,69),(33.5,71),(36,72),(44,64)):M(pluck(m,5.5),s,.13,.35+.3*rng.random())
    for s,m in((7,81),(22,79),(38,76)):M(strs(m,9,fc=2200,a=3.5,r=4,v=5,cents=18),s,.03,.6)
    M(horn(57,5),15,.05,.15);M(horn(64,5),42,.045,.85)
    M.room(5.0,.9,3200);save(M.b,'stormeye',-23)
def boss_wyrm():
    b=.5;big=lambda d=1.2:drum(70,33,d,3.2,.6);hit=lambda:drum(210,150,.35,13,1.1)
    A=Mix(32,1)
    for i in range(16):
        t=i*4*b;lo=BW[i%8];v=.8+.25*(i>7)
        for q,g in((0,1.2),(1,.55),(2,1.0),(3,.55),(3.5,.5)):A(big(),t+q*b,g*v,.5)
        for k in range(8):A(frame(k%4==0),t+k*b/2,(.5 if k%4==2 else .26)*v,.3+.4*(k%2));A(stac(lo+(0,0,12,0,0,10,12,7)[k],.20,1000),t+k*b/2,(.36 if k%4==0 else .22),.45)
        if i%2==0:A(thunder(3.2),t,.42,.3+.4*((i//2)%2))
        for m,g in((lo,.30),(lo+7,.22)):A(brass(m,(3.4 if i%2 else 1.6)*b,fc2=1700,a=.03,r=.2),t,g,.4+.2*(m>lo))
        ch=(lo+24,lo+31) if i%4<3 else (lo+24,lo+30)
        for j,m in enumerate(ch):A(choir(m,3.8*b if i>7 or i%2 else 1.7*b,'ah',a=.05,r=.25),t,.20*v,.35+.3*j)
    for q,m,d in WY:A(choir(m,d*b*1.1,'ah',a=.05,r=.22),(32+q)*b,.34,.5);A(brass(m-12,d*b*1.05,fc2=2200),(32+q)*b,.26,.45)
    A.room(2.9,.42,3500)
    B=Mix(32,1)
    for i in range(16):
        t=i*4*b;lo=BW[i%8]+12;up=.8+.3*i/15
        for k in range(16):B(stac(lo+(12,19,24,27,24,19,24,27,12,19,24,28,31,28,24,19)[k]-(0 if i%8 in(0,1,4,7) else 1 if k%4==3 and i%8 in(2,3,5) else 0),.12,2400),t+k*b/4,(.22 if k%4==0 else .13)*up,.25+.5*((k*3)%8)/8)
        for q,g in((0,.95),(1.5,.5),(2.5,.6)):B(big(.8),t+q*b,g*up,.5)
        for k in range(8):B(frame(k%2==0,.3),t+k*b/2,.17*up,.3+.4*(k%2))
        B(wind(4*b*1.8,1500),t,.10,.15+.7*((i*3)%8)/8);B(ens(lo-12,4*b,fc=420,v=5,a=.1,r=.4),t,.17)
        B(choir(lo+19,3.8*b,'ah',a=.3,r=.5),t,.09*up,.6)
    for r,oc in((0,0),(1,12)):
        for q,m,d in WY:B(brass(m+(0 if r==0 else 0),d*b*1.06,fc2=2600,a=.03,r=.18),(r*32+q)*b,.34,.42);B(strs(m+12+oc*0,d*b*1.08,fc=3000,a=.06,r=.25),(r*32+q)*b,.20+.05*r,.62)
        if r:
            for q,m,d in WY:B(choir(m+12 if m<70 else m,d*b*1.1,'ah',a=.05,r=.25),(32+q)*b,.20,.5)
    B.room(2.6,.38,4200)
    C=Mix(32,1);C(ens(33,31,fc=240,v=5,a=3,r=3),0,.10)
    for i in range(2):C(wind(20,380),i*13,.05,.3+.4*i)
    for s,m,d in((1,57,2.2),(3.4,69,2.2),(5.8,64,3.6),(11,57,2.2),(13.4,69,2.2),(15.8,64,3.0),(19.2,67,1.2),(20.6,69,3.4)):C(horn(m,d),s,.30,.46)
    C(strs(76,7,fc=1500,a=3,r=3),24,.02,.6);C.room(4.6,.8,2600)
    I=Mix(6,0);I(thunder(4.5,1.2),.03,.9);I(big(2.4),.05,1.3)
    for k,m in enumerate((33,40,45)):I(brass(m,3.2-k*.6,fc2=1500,a=.3,r=.6),1.0+k*.8,.3);I(choir(m+24,2.6-k*.5,'ah',a=.4,r=.5),1.2+k*.8,.18)
    for k in range(12):I(drum(130,80,.3,10,.7),3.0+k*.125,.16+.06*k,.3+.03*k)
    I(thunder(2.),4.5,.6);I.room(3.,.45,3200)
    E=Mix(22,0);E(ens(45,20,fc=520,v=5,a=4.6,r=7),.2,.10)
    for s,m,d in((6.6,57,1.6),(8.3,69,1.6),(10,76,3.4),(13.4,74,.8),(14.2,72,1.4),(15.6,71,.8),(16.4,69,4.2)):E(strs(m,d*1.1,fc=2400,a=.15,r=.6),s,.16,.6);E(horn(m-12,d*1.05),s,.15,.4);E(choir(m,d*1.15,'ah',a=.12,r=.6),s,.12,.5)
    for s,lo in((6.6,45),(10,41),(13.4,43),(16.4,45)):E(ens(lo,3.6,fc=700,v=6,a=.3,r=1.2),s,.16);E(ens(lo+16 if lo!=45 else lo+15,3.6,fc=900,v=6,a=.4,r=1.2),s,.07,.3)
    for i,m in enumerate((81,76,73,69)):E(pluck(m,5),17+i*.7,.12,.3+.1*i)
    E.room(4.6,.8,3600)
    bossfile3('boss_wyrm',I,A,B,C,E,2.0,-17.0,(1.,.95,1.02,.62,.85))
if __name__=='__main__':
    for n in sys.argv[1:] or ['stormclimb','stormeye','boss_wyrm']:globals()[n]()
