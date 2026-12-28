#!/usr/bin/env python3
"""Mission 5's music, original, synthesised with the instruments of music_m3.py. D with a flat second and a sharp third (D Eb F# G A Bb C).
  glass the labyrinth, almost nothing: a drone, wind, one plucked string | storm the crossing
  boss_vesh: A the hunt (walking strings, war drums, horns), B the spiral (at a run, choir), C the heart (everything, the tune in choir and horns), E the ending
python3 tools/music_m5.py [name ...]   prints the loop points for bossMusic('boss_vesh',…)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from music_m3 import *
def pluck(m,d=3.,br=1.):                              # one gut string, close to the bridge
    t=T(d);f=hz(m);x=sum(np.sin(TAU*f*k*t*(1+.00012*k*k))*np.exp(-t*(1.1+.75*k))*np.sin(k*.55)/k**(1.15-.25*br) for k in range(1,13))
    return x*env(len(t),.002,.4)*.9
def wind(d,c=520,g=1.):
    t=T(d);return low(rng.normal(0,1,len(t)),c,90)*(.55+.45*np.sin(TAU*t/d*2+1))*env(len(t),d*.3,d*.35)*g
def grind(d=1.3,f=900):                               # glass over glass
    t=T(d);n=low(rng.normal(0,1,len(t)),f*2.2,f*.7);return n*(.5+.5*np.sin(TAU*(23+9*t/d)*t))*env(len(t),.12,.5)*2.2
def frame(hi=0,d=.5):return drum(150 if hi else 88,110 if hi else 62,d,11 if hi else 6,.8 if hi else .3)
# (beat, note, beats): the tune of the city, eight bars of four
TU=[(0,74,1.5),(1.5,75,.5),(2,78,1),(3,75,1),(4,74,3),(7,72,1),(8,70,1.5),(9.5,72,.5),(10,74,1),(11,70,1),(12,69,4),(16,81,1.5),(17.5,82,.5),(18,81,1),(19,79,1),(20,78,2),(22,79,1),(23,78,1),(24,75,1.5),(25.5,74,.5),(26,72,1),(27,75,1),(28,74,4)]
BS=[38,38,43,45,38,43,39,38]
def glass():
    M=Mix(56,1);M(ens(26,54,fc=260,v=5,a=5,r=5),0,.20);M(ens(38,54,fc=340,v=5,a=8,r=6),1,.07,.4)
    for i in range(7):M(wind(13,420+90*(i%3)),i*8,.10,.2+.1*i)
    for s,m in((3,62),(5.2,63),(13,66),(20,69),(22,67),(31,62),(39,58),(41.4,62),(48,63)):M(pluck(m,4.5),s,.20,.35+.3*rng.random())
    for s,m in((10,86),(27,87),(44,81)):M(strs(m,8,fc=2400,a=3,r=4,v=5,cents=24),s,.022,.7)
    for s in(17,35,51):M(grind(2.2,700),s,.035,rng.random())
    M.room(4.6,.8,3000);save(M.b,'glass',-22)
def storm():
    b=60/112;M=Mix(64*b,1)
    for i in range(16):
        t=i*4*b;M(ens(26 if i%4<3 else 27,4.2*b,fc=380,v=5,a=.3,r=.6),t,.20)
        for q,h,v in((0,0,.8),(1.5,1,.35),(2,1,.4),(3,0,.55),(3.5,1,.3)):M(frame(h),t+q*b,v,.4+.2*h)
        M(wind(4*b*1.6,900),t,.13,.2+.6*((i*5)%8)/8)
        if i%2:M(pluck((62,63,66,69)[i//2%4],2.5),t+b,.20,.6)
    M.room(2.6,.4,3000);save(M.b,'storm',-19)
def boss_vesh():                                     # 28 Dec 2026, second version (Tim: more epic). One tune, TU, from a whisper to everything. 120 to the minute
    b=.5;big=lambda d=1.1:drum(74,36,d,3.6,.55);hit=lambda:drum(210,150,.35,13,1.1)
    def beat(M,t,v,full):                            # one bar of war drums
        for q,g in((0,1.15),(1.5,.7),(2,.85),(3.5,.75)) if full else((0,1.),(2.5,.6)):M(big(),t+q*b,g*v,.5)
        for k in range(8):
            if full or k%2:M(frame(k%3==0),t+k*b/2,(.55 if k%4==2 else .32)*v,.28+.44*(k%2))
        if full:[M(hit(),t+q*b,.34*v,.6) for q in(1,3)]
    # A the hunt: low strings that never stop walking, drums from the first bar, the horns call twice
    A=Mix(32,1)
    for i in range(16):
        t=i*4*b;lo=BS[i%8];beat(A,t,.62+.2*(i>7),i%8>3)
        for k in range(8):A(stac(lo-12+(0,0,12,0,1,0,12,7)[k],.21,1100),t+k*b/2,.36 if k%4==0 else .23,.45)
        A(ens(lo-12,4*b,fc=340,v=5,a=.1,r=.4),t,.22)
    for r,oc in((0,0),(16,12)):
        for q,m,d in TU[:9]:A(brass(m-24+oc,d*b*1.05,fc2=1700),(r*2+q)*b+.0,.26,.42)
    for s in(6,14,22,30):A(grind(1.8,800),s,.09,.8)
    A.room(2.8,.42,3400)
    # B the spiral: the same walk at a run, choir on the off side, a drum roll into every fourth bar
    B=Mix(32,1)
    for i in range(16):
        t=i*4*b;lo=BS[i%8];up=.72+.28*i/15;beat(B,t,up,True)
        for k in range(16):B(stac(lo-(0 if k%4 else 12)+(0,7,12,7,1,7,12,7,4,7,12,7,1,7,12,13)[k],.13,1700),t+k*b/4,(.30 if k%4==0 else .17)*up,.36+.3*(k%2))
        for m in(lo-12,lo-5):B(brass(m,(1.4 if i%2 else 3.2)*b,fc2=2000),t,.24*up,.38+.24*(m>lo-10))
        B(choir(lo+(24 if i%4<2 else 25),3.6*b,'ah',a=.12,r=.4),t,.15*up,.6)
        if i%4==3:[B(drum(130,86,.28,11,.8),t+(2+k/4)*b,.22+.07*k,.3+.05*k) for k in range(8)]
        if i%4==3:B(strs(lo+31,2*b*2,fc=3000,a=.7,r=.3,gl=-5),t,.12,.5)
    for q,m,d in TU:B(brass(m-12,d*b*1.05,fc2=2400),(32+q)*b,.24,.55)
    B.room(2.4,.36,3600)
    # C the heart: choir and horns have the tune, strings run underneath, a bell on the bar, a third higher the second time
    C=Mix(32,1)
    for r in(0,1):
        for i,lo in enumerate(BS):
            t=(r*8+i)*4*b;beat(C,t,1.05,True);C(bell(lo+12,5,.7),t,.16,.5) if i%2==0 else None
            for k in range(16):C(stac(lo+(0,4,7,12,7,4,7,12,0,4,7,12,13,12,7,4)[k]+(12 if r else 0),.12,2300),t+k*b/4,(.24 if k%4==0 else .14),.3+.4*(k%2))
            for m,g in((lo-12,.34),(lo-5,.24),(lo,.22),(lo+4 if lo in(38,) else lo+7,.18)):C(brass(m,3.7*b,fc2=2300,a=.05,r=.2),t,g,.3+.1*(m%5))
            C(choir(lo+12,3.9*b,'ah',a=.08,r=.3),t,.16,.35);C(choir(lo+19,3.9*b,'ah',a=.08,r=.3),t,.13,.68)
            if i%4==3:[C(drum(130,86,.28,11,.8),t+(2+k/4)*b,.22+.07*k,.3+.05*k) for k in range(8)]
        for q,m,d in TU:
            C(choir(m,d*b*1.12,'ah',a=.05,r=.22),(r*32+q)*b,.44,.5);C(brass(m-12,d*b*1.05,fc2=3000,a=.03,r=.15),(r*32+q)*b,.34,.42);C(strs(m,d*b*1.05,fc=2600,a=.05,r=.2),(r*32+q)*b,.20,.6)
            if r:C(choir(m+(4 if m in(74,69,81) else 3),d*b*1.1,'ah',a=.06,r=.22),(32+q)*b,.24,.72);C(brass(m-24,d*b*1.05,fc2=1500,a=.04,r=.15),(32+q)*b,.22,.5)
    C.room(2.8,.40,4200)
    I=Mix(8,0);[I(wind(7,700),0,.4),I(big(2.4),.05,1.3),I(grind(3,500),.5,.2)]
    for k,m in enumerate((38,39,42,43)):I(brass(m-12,2.2,fc2=1600,a=.3,r=.9),1.2+k*1.0,.34);I(choir(m+24,1.7,'ah',a=.3,r=.6),1.2+k*1.0,.18)
    for k in range(12):I(drum(130,80,.3,10,.7),4.5+k*.125,.16+.05*k,.3+.03*k)
    I(big(2.),6.0,1.5);I.room(3.2,.5,3200)
    E=Mix(10,0);E(big(2.8),.03,1.5);[E(brass(m,3.4,fc2=2600,a=.02,r=2.2),.03,.26) for m in(26,38,45,50,54)];[E(choir(m,4.4,'ah',a=.04,r=2.8),.03,.22) for m in(62,66,69,74,78)];E(bell(50,7),.05,.3);E(big(1.8),1.5,.7);[E(grind(1.2,1400-200*k),1.2+.7*k,.10,.2+.2*k) for k in range(4)];[E(pluck(m,5),4.6+i*.9,.30) for i,m in enumerate((74,72,69,63,62))];E.room(4.2,.7,3400)
    bossfile3('boss_vesh',I,A,B,C,E,2.0,-17.0,(1.,.72,.92,1.18,1.05))
if __name__=='__main__':
    for n in sys.argv[1:] or ['glass','storm','boss_vesh']:globals()[n]()
