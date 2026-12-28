#!/usr/bin/env python3
"""Mission 5's music, original, synthesised with the instruments of music_m3.py. D with a flat second and a sharp third (D Eb F# G A Bb C).
  glass the labyrinth, almost nothing: a drone, wind, one plucked string | storm the crossing
  boss_vesh: A the hunt (drone, wind, a single string), B the spiral (drums come up, glass grinds), C the sun (wordless voice, low strings, frame drums), E the ending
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
def boss_vesh():
    A=Mix(32,1);A(ens(26,31,fc=280,v=5,a=3,r=3),0,.24);[A(wind(9,480),i*8,.13,.25+.17*i) for i in range(4)]
    for s,m in((1,62),(2.6,63),(8,62),(9,66),(10.5,63),(17,69),(18.6,70),(19.4,69),(25,62),(26,58),(27.6,57)):A(pluck(m,4),s,.30,.6)
    for s in(5.5,13.5,22,30):A(frame(0,.9),s,.25)
    A.room(4.2,.7,3000)
    b=.5;B=Mix(32,1)
    for i in range(16):
        t=i*4*b;up=.55+.45*i/15;lo=BS[i%8]
        for q,h,v in((0,0,1),(.75,1,.4),(1.5,0,.6),(2,1,.5),(2.5,1,.35),(3,0,.7),(3.5,1,.45)):B(frame(h),t+q*b,v*up,.4+.2*h)
        for k in range(8):B(stac(lo-12+(0,0,1,0,0,4,1,0)[k],.2,1000+60*i),t+k*b/2,(.34 if k%4==0 else .2)*up,.5)
        B(grind(1.5,600+120*(i%4)),t+b*(1+i%3),.10*up,.15+.7*(i%2))
        if i%2:B(strs(lo+36+(i%4==3),2*b*2,fc=2600,a=.4,r=.6,gl=-1),t,.07*up,.3)
        if i%4==3:[B(drum(120,80,.3,10,.7),t+(2+k/4)*b,.2+.06*k,.3+.05*k) for k in range(8)]
    B.room(2.2,.36,3000)
    C=Mix(32,1)
    for r in(0,1):
        for i,lo in enumerate(BS):
            t=(r*8+i)*4*b
            C(strs(lo-12,4*b*1.05,fc=700,a=.05,r=.3),t,.44);C(strs(lo,4*b*1.05,fc=1200,a=.05,r=.3),t,.24,.4);C(ens(lo+7,4*b,fc=900,a=.1,r=.3),t,.12,.6)
            for q,h,v in((0,0,1.1),(.5,1,.4),(1,1,.55),(1.5,0,.7),(2.5,0,.7),(3,1,.6),(3.5,1,.45),(3.75,1,.4)):C(frame(h),t+q*b,v,.38+.24*h)
            for k in range(8):C(pluck(lo+24+(0,1,4,5,7,5,4,1)[k],.7),t+k*b/2,.10,.75)
        for q,m,d in TU:
            C(choir(m,d*b*1.12,'ah',a=.06,r=.25),(r*32+q)*b,.34,.5);C(strs(m-12,d*b*1.05,fc=1900,a=.05,r=.2),(r*32+q)*b,.15,.36);r and C(choir(m+7 if m<76 else m-5,d*b*1.1,'ah',a=.09,r=.25),(r*32+q)*b,.10,.7)
    C.room(2.6,.42,3800)
    I=Mix(8,0);[I(wind(7,700),0,.4),I(grind(3,500),.6,.22),I(drum(50,26,3,1.8,.4),.05,.8),I(pluck(62,5),2.4,.5),I(pluck(63,5),4.2,.5),I(ens(26,7,fc=300,a=4,r=.6),.4,.4)];I.room(3.6,.6,2800)
    E=Mix(10,0);E(drum(58,30,2.8,1.8,.5),.03,1.);[E(strs(m,3.6,fc=2200,a=.03,r=2.6),.03,.17) for m in(38,50,57,62,66)];[E(choir(m,4,'ah',a=.05,r=2.6),.03,.14) for m in(74,78)];[E(grind(1.2,1400-200*k),.5+.7*k,.12,.2+.2*k) for k in range(4)];[E(pluck(m,5),4+i*.9,.34) for i,m in enumerate((74,72,69,63,62))];E.room(4.,.7,3000)
    bossfile3('boss_vesh',I,A,B,C,E,2.0,-17.5,(1.,.5,1.,1.15,1.05))
if __name__=='__main__':
    for n in sys.argv[1:] or ['glass','storm','boss_vesh']:globals()[n]()
