#!/usr/bin/env python3
"""Two town pieces (29 Dec 2026), both original.
  sandwell  the big market town: a full bazaar band in D Hijaz over a maqsum beat (darbuka, frame drum, claps, oud, santur, shanai, strings, brass)
  hollow    Hollowwood while everybody sleeps: the drone breathes in and out like a sleeper, a slow heart, the moth's lullaby in broken pieces
Samples for sandwell: FluidR3_GM (Frank Wen) via gleitz/midi-js-soundfonts, CC BY 3.0. hollow has no samples.
python3 tools/music_towns.py <folder for the samples> [sandwell|hollow]   ->  music/<name>.mp3 (both loop)"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);A=sys.argv[2:] or['sandwell','hollow']
if 'sandwell' in A:
    src=open(H+'/music_mine.py').read();exec(compile(src[:src.index('B=3.6;p=P(')],H+'/music_mine.py','exec'))
    Q=60/126;BAR=4*Q;p=P(56*BAR,21);rg=np.random.default_rng(4)
    def add(x,t,v,pan=0,wet=.25):
        i=max(0,int((t+p.r.normal(0,.004))*SR));y=x[:len(p.o)-i]*v;p.o[i:i+len(y),0]+=y*np.sqrt(.5-pan/2);p.o[i:i+len(y),1]+=y*np.sqrt(.5+pan/2);p.w[i:i+len(y)]+=y*wet
    def bp(n,lo,hi):F=np.fft.rfft(rg.normal(size=n));f=np.fft.rfftfreq(n,1/SR);x=np.fft.irfft(F*(f>lo)*(f<hi),n);return x/abs(x).max()
    T_=lambda d:np.arange(int(d*SR))/SR
    def dum():t=T_(.42);return np.sin(6.283*(92*t+38*(1-np.exp(-t*30))/30))*np.exp(-t*11)+.25*bp(len(t),200,1400)*np.exp(-t*90)
    def tek(k=1.):t=T_(.16);return .34*np.sin(6.283*587.3*k*t)*np.exp(-t*62)+.24*np.sin(6.283*1174.7*k*t)*np.exp(-t*80)+.5*bp(len(t),1800,7500)*np.exp(-t*70)
    def riq():t=T_(.14);return sum(np.sin(6.283*f*t) for f in(5200,6630,7410,8870))*.05*np.exp(-t*44)+.5*bp(len(t),5000,12000)*np.exp(-t*45)
    def clap():
        t=T_(.2);x=np.zeros(len(t))
        for d in(0,.011,.019):
            i=int(d*SR);n=len(t)-i;x[i:]+=bp(n,900,3800)*np.exp(-t[:n]*48)
        return x*.7
    def big():t=T_(1.1);return np.sin(6.283*(56*t+30*(1-np.exp(-t*18))/18))*np.exp(-t*4.2)+.2*bp(len(t),80,500)*np.exp(-t*30)
    DU,TE,TK,RQ,CL,BG=[dum()for _ in'ab'],[tek()for _ in'abc'],[tek(1.4983)for _ in'ab'],[riq()for _ in'abc'],[clap()for _ in'abcd'],big()
    # what is playing: 0 street wakes | 1 tune | 2 answer, strings and brass | 3 drums and claps, santur | 4 tune, everybody | 5 answer, everybody | 6 way round to the top
    SEC=[0]*8+[1]*8+[2]*8+[3]*8+[4]*8+[5]*8+[6]*8
    for b in range(56):
        t=b*BAR;s=SEC[b];full=s in(2,4,5)
        for k,w in((0,'D'),(1,'T'),(3,'T'),(4,'D'),(6,'T')):add((DU if w=='D' else TE)[b%2],t+k*Q/2,.50 if w=='D' else .26,-.12)
        for k in range(16):
            if s!=0 or b>=4:
                if k%2 or rg.random()<.25:add(TK[k%2],t+k*Q/4,.07+.06*rg.random(),-.3)
            if k%2==0:add(RQ[k%3],t+k*Q/4,.17 if k%4==2 else .09,.4,.15)
        if s!=0:add(BG,t,.55 if full else .4,.1,.4)
        if full:add(BG,t+2.5*Q,.34,.1,.4)
        if s in(3,4,5):
            for k in(1,3):add(CL[(b+k)%4],t+k*Q,.34,.25*(-1)**k,.4);add(CL[(b+k+1)%4],t+k*Q+.012,.22,-.5,.4)
            if s==3 and b%2:add(CL[0],t+3.5*Q,.26,.4,.4)
        if b%8==7:
            for k in range(8):add(TE[k%3],t+2*Q+k*Q/4,.18+.05*k,.2)
    # D Hijaz: D Eb F# G A Bb C
    HR=['D','D','C','D','D','G','Eb','D'];HB=['G','G','C','D','G','Eb','C','D'];CHD={'D':(38,(62,66,69)),'C':(36,(60,64,67)),'G':(43,(62,67,70)),'Eb':(39,(63,67,70))}
    for b in range(56):
        t=b*BAR;s=SEC[b];lo,tr=CHD[(HB if s in(2,5) else HR)[b%8]]
        for k,m in((0,lo),(1.5,lo+12),(2,lo),(3,lo+7)):p.n('contrabass',m,t+k*Q,Q*.8,.46,rel=.12,wet=.12)
        rf=[lo+12,lo+24,lo+19,lo+24,lo+12,tr[0],tr[1],tr[2]] if b%2==0 else [tr[2],tr[1],tr[0],lo+19,tr[0],tr[1],tr[0],lo+19]
        if s!=2 or b%2:
            for k,m in enumerate(rf):p.n('acoustic_guitar_nylon',m,t+k*Q/2,Q*.7,.33 if k%2==0 else .24,pan=-.35,rel=.2,wet=.2)
        if s in(2,4,5):
            for i,m in enumerate(tr):p.n('string_ensemble_1',m,t,BAR*1.02,.10,pan=-.3+.3*i,att=.12,rel=.4,wet=.5)
            for k in(0,1.5,2.5,3):p.n('pizzicato_strings',tr[1]+12,t+k*Q,.3,.20,pan=.35,wet=.3);p.n('trumpet',tr[0],t+k*Q,.16,.055,pan=.3,rel=.08,wet=.4) if s==5 else None
        if s in(4,5):p.n('french_horn',tr[0],t,BAR,.13,pan=-.2,att=.08,rel=.4,wet=.5);p.n('french_horn',tr[2]-12,t,BAR,.13,pan=.2,att=.08,rel=.4,wet=.5)
    # tunes, in quarter notes; g = the little turn before a long note
    T1=[[(69,1),(70,.5),(69,.5),(67,.5),(66,.5),(67,1)],[(66,1),(63,.5),(66,.5),(62,2)],[(64,.5),(67,.5),(70,.5),(72,.5),(70,1),(67,1)],[(69,3),(0,1)],[(74,1),(72,.5),(70,.5),(69,.5),(70,.5),(69,1)],[(70,1),(69,.5),(67,.5),(67,1),(70,1)],[(67,.5),(66,.5),(63,1),(66,.5),(67,.5),(63,1)],[(62,3),(0,1)]]
    T2=[[(74,1.5),(75,.5),(74,1),(70,1)],[(74,.5),(72,.5),(70,.5),(69,.5),(67,2)],[(72,1.5),(74,.5),(72,1),(67,1)],[(69,.5),(70,.5),(69,.5),(67,.5),(66,2)],[(79,1.5),(78,.5),(75,1),(74,1)],[(75,.5),(74,.5),(72,.5),(70,.5),(70,2)],[(72,.5),(70,.5),(69,.5),(67,.5),(66,.5),(67,.5),(69,1)],[(74,3),(0,1)]]
    def tune(ins,b0,M,v,up=0,orn=1,**k):
        v*=1.45                                       # the tune sits on top of the drums
        for b,row in enumerate(M):
            t=(b0+b)*BAR
            for m,d in row:
                if m:
                    if orn and d>=1.5:p.n(ins,m+up+1,t,Q*.12,v*.8,**k);p.n(ins,m+up,t+Q*.125,d*Q-Q*.16,v,**k)
                    else:p.n(ins,m+up,t,d*Q*.92,v,**k)
                t+=d*Q
    sh=dict(pan=.12,att=.02,rel=.12,wet=.45);st=dict(pan=-.15,att=.04,rel=.2,wet=.5);ou=dict(pan=-.3,rel=.35,wet=.25)
    tune('acoustic_guitar_nylon',8,T1,.55,0,**ou);tune('shanai',8,T1,.15,0,**sh);tune('dulcimer',12,T1[4:],.24,12,pan=.4,rel=.5,wet=.35)
    tune('string_ensemble_1',16,T2,.24,0,0,**st);tune('violin',16,T2,.17,0,**st);tune('trumpet',20,T2[4:],.12,-12,0,pan=.2,att=.02,rel=.15,wet=.5)
    for b in range(24,32):                             # santur runs over drums and claps
        m0=[62,66,69,67,70,69,66,62][b-24];sc=[0,1,4,5,7,8,10,12];
        for k in range(16 if b%2 else 8):
            q=sc[(k*(3 if b%4<2 else 5)+b)%8];p.n('dulcimer',62+q+(12 if m0>66 else 0),b*BAR+k*(Q/4 if b%2 else Q/2),Q*.5,.30 if k%4==0 else .19,pan=.3,rel=.5,wet=.35)
        p.n('sitar',50,b*BAR,BAR,.16,pan=-.4,rel=.6,wet=.4)
    tune('shanai',32,T1,.17,0,**sh);tune('string_ensemble_1',32,T1,.22,12,0,**st);tune('acoustic_guitar_nylon',32,T1,.45,0,**ou);tune('dulcimer',32,T1,.22,12,0,pan=.4,rel=.5,wet=.35)
    tune('violin',40,T2,.19,0,**st);tune('string_ensemble_1',40,T2,.22,0,0,**st);tune('shanai',40,T2,.14,0,**sh);tune('trumpet',40,T2,.12,-12,0,pan=.2,att=.02,rel=.15,wet=.5)
    tune('acoustic_guitar_nylon',48,T1,.50,0,**ou);tune('dulcimer',52,T1[4:],.20,12,0,pan=.4,rel=.5,wet=.35)
    p.out('sandwell',-19.5,3.2,3200)
if 'hollow' in A:
    from music_m3 import *
    from music_m4 import mbox,TH
    B=7.2;M=Mix(14*B,1);r2=np.random.default_rng(9)       # one breath = 7.2 s; 14 breaths
    for i in range(14):
        t=i*B;root=[40,40,41,40,38,40,46,40,40,41,36,38,41,40][i]
        # in (rises, brighter) and out (falls, longer): voices and air together
        for m,g in((root-12,.42),(root,.22),(root+(6 if i%4==2 else 7),.10)):M(strs(m,4.0,fc=300,fc2=800,a=2.4,r=1.4),t,g,.5);M(strs(m-(1 if m>root-12 and i%3==1 else 0),4.4,fc=260,a=.8,r=3.2),t+3.1,g*.8,.45)
        M(hiss(2.8,900,500,1.9,.8),t+.2,.050,.35);M(hiss(3.4,520,330,.5,2.7),t+3.2,.066,.6)
        for m in(root+24,root+25 if i%2 else root+30):M(choir(m,5.6,'oo',a=2.2,r=2.8,cents=30),t+.4,.050,.2+.6*(m%2))
        # a heart that is much too slow
        for q,g in((0,.42),(.42,.28)):M(drum(50,38,1.3,4.2,.12),t+1.0+q,g,.5);M(drum(50,38,1.3,4.2,.12),t+4.6+q,g*.75,.5)
    # the lullaby, slowed, with notes missing and some of them wrong
    for j,(q,m,d) in enumerate(TH[:24]):
        if j%5==3:continue
        M(mbox(m+(12 if j%7 else 11),4.2,.5),1.5+q*2.72*48/24*.5+r2.random()*.12,.115,.3+.4*((m*5)%7)/7)
        if j%6==2:M(mbox(m+12,4,.3),1.5+q*2.72+.62,.045,.8)
    for i,(t,m) in enumerate(((11,70),(31,69),(52,71),(73,66),(90,70))):
        x=ens(m,3.6,fc=1300,v=3,cents=34,vib=.012,a=2.6,r=.3,gl=-1.5);M(x,t,.052,.15+.7*(i%2))      # something draws a bow behind the trees
    for k in range(7):                                  # wood takes the weight
        t0=5+k*13.7;n=int(.9*SR);u=np.arange(n)/SR;f=(150+60*r2.random())*(1+.25*u);x=np.sign(np.sin(TAU*np.cumsum(f*(.16+.1*np.sin(u*7+k)))/SR))*.0+low(rng.normal(0,1,n),520,160)*(np.sin(TAU*np.cumsum(26+20*np.sin(u*3.2))/SR)>.55);M(low(x,900,120)*env(n,.12,.5),t0,.42,r2.random())
    M.room(4.2,.75,2300);save(M.b,'hollow',-22.5,128)
