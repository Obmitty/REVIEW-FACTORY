"""The Burning Road (27 Dec 2026): two original pieces and the sounds of falling rock and fire, all made here.
burnroad = seven beats to the bar, never settles; burnrun = the lava is behind him. Same samples and helpers as music_mine.py.
python3 tools/road_audio.py <folder for the samples> [music|fx]   ->  music/burnroad.mp3, burnrun.mp3; audio/foley/{fall,boom,sizz,vent,fire,roll,surge}N.mp3"""
import sys,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'music_mine.py'),encoding='utf8').read();exec(src[:src.index('B=3.6;p=P(')])
W=sys.argv[2] if len(sys.argv)>2 else 'all'
def road():
    e=.172;B=7*e;N=40;p=P(N*B,21);H=[38,38,39,38,38,41,39,37,38,38]                   # D, always pulled up a semitone
    for b in range(N):
        t=b*B;r=H[b//2%10];q=b//8;g=[.7,.85,1,.6,1.1][q]
        for k,v in((0,.62),(2,.30),(4,.50),(5,.24),(6,.30)):p.n('timpani',r,t+k*e,.5,v*g,rel=.35,wet=.35)
        for k in(0,3,4) if b%2 else (0,2,4,6):p.n('taiko_drum',45 if k else 41,t+k*e,.5,.55*g*(1 if k==0 else .6),pan=.15,rel=.4,wet=.4)
        for k in range(7):
            a=k in(0,2,4);p.n('contrabass',r+(1 if k==6 and b%2 else 0),t+k*e,e*.75,.34 if a else .2,rel=.07,wet=.12);p.n('cello',r+12+(0,0,0,1,0,6,1)[k],t+k*e,e*.75,.26 if a else .15,pan=.25,rel=.07,wet=.2)
            if q in(1,2,4):p.n('violin',r+36+(0,1,0,6,1,0,3)[k],t+k*e,e*.7,.10 if a else .06,pan=-.35,rel=.06,wet=.35)
        for m in(r+24,r+25 if b%4==3 else r+27):p.n('tremolo_strings',m,t,B,.12*g,pan=-.25,att=.08,rel=.3,wet=.45)
        if q in(2,4) and b%2==0:
            for m in(r,r+6,r+12):p.n('trombone',m,t,e*1.6,.26,pan=.2,att=.01,rel=.15,wet=.4);p.n('trombone',m+1,t+4*e,e*2.4,.24,pan=.2,att=.01,rel=.2,wet=.4)
        if b%8==7:
            for k in range(7):p.n('taiko_drum',43+k%3,t+k*e,.4,.3+.06*k,pan=-.3+.1*k,rel=.3,wet=.5)
        if b%16==12:p.n('tubular_bells',62,t,3,.13,pan=-.3,rel=2,wet=1)
    for b0,row in((8,[(62,3),(63,1),(68,2),(67,2)]),(16,[(74,2),(75,1),(74,1),(68,2),(69,2)]),(24,[(50,4),(56,2),(55,2)]),(32,[(74,1),(80,2),(79,1),(75,2),(74,2)])):
        t=b0*B
        for m,d in row:
            for u,v in((-12,.34),(0,.13)):p.n('french_horn',m+u,t,d*B*.96,v,pan=.1,att=.04,rel=.3,wet=.5,swell=.3)
            t+=d*B
    p.out('burnroad',-18.5,2.8)
def run():
    e=.148;B=8*e;N=32;p=P(N*B,22);H=[38,39,38,41,43,44,41,45]
    for b in range(N):
        t=b*B;r=H[b//4%8];u=b%4/3
        for k in range(8):
            a=k%4==0;p.n('contrabass',r,t+k*e,e*.7,.36 if a else .24,rel=.06,wet=.1)
            for h in(0,.5):p.n('cello',r+12+(0,0,1,0,0,3,1,0)[k],t+(k+h)*e,e*.36,.22 if a and not h else .13,pan=.25,rel=.05,wet=.2)
            p.n('violin',r+36+(0,1,3,1,0,1,6,3)[k],t+k*e,e*.7,.08+.05*u,pan=-.35,rel=.05,wet=.3)
            p.n('taiko_drum',45 if k%2 else 41,t+k*e,.4,(.62,.18,.3,.42,.5,.18,.42,.3)[k],pan=.1,rel=.3,wet=.35)
        for k,v in((0,.7),(3,.4),(4,.55),(6,.4)):p.n('timpani',r,t+k*e,.5,v,rel=.35,wet=.35)
        for m in(r+24,r+30):p.n('tremolo_strings',m+b%4,t,B,.10+.07*u,pan=-.2,att=.05,rel=.2,wet=.4)
        if b%2==0:
            for m in(r,r+7,r+12,r+13):p.n('trombone',m,t,e*2.2,.24,pan=.2,att=.01,rel=.15,wet=.4);p.n('trumpet',m+12,t+3*e,e*1.2,.10,pan=-.1,att=.01,rel=.12,wet=.4)
        if b%4==2:p.n('tubular_bells',r+24,t,2,.14,pan=-.3,rel=1.5,wet=.9)
    for b0,row in((8,[(62,2),(63,1),(65,1),(68,2),(67,2)]),(16,[(74,2),(72,1),(71,1),(75,2),(74,2)]),(24,[(74,1),(75,1),(77,2),(80,2),(81,2)])):
        t=b0*B
        for m,d in row:p.n('french_horn',m-12,t,d*B*.95,.36,pan=.1,att=.03,rel=.25,wet=.5,swell=.2);p.n('trumpet',m,t,d*B*.95,.12,pan=-.1,att=.03,rel=.25,wet=.5,swell=.2);t+=d*B
    p.out('burnrun',-17.5,3)
O=R+'/audio/foley/';rn=np.random.default_rng(4)
def band(n,lo,hi,s=1.):                                                    # noise with soft edges and the fall-off of real things
    X=np.fft.rfft(rn.normal(size=n));f=np.fft.rfftfreq(n,1/SR);x=np.fft.irfft(X/(1+(f/hi)**4)*(f/lo)**2/(1+(f/lo)**2)/np.maximum(1,f/200)**s,n);return x/np.abs(x).max()
def ex(n,a,d,t0=0):t=np.arange(n)/SR-t0;return np.where(t<0,0,np.minimum(1,np.maximum(t,0)/a)*np.exp(-np.maximum(t,0)/d))
def wander(n,hz,lo,hi):k=int(n/SR*hz)+4;return np.interp(np.arange(n)/SR*hz,np.arange(k),rn.uniform(lo,hi,k))
def crack(n,rate,lo=900,hi=6000,g=1.):
    x=np.zeros(n+4000)
    for i in rn.integers(0,n,int(n/SR*rate)):
        m=rn.integers(60,900);x[i:i+m]+=band(m+64,lo,hi,.4)[:m]*np.exp(-np.arange(m)/m*6)*rn.random()**2.5*g
    return x[:n]
def rocks(n,t0,cnt,spread):                                                # stones landing after the big one
    x=np.zeros(n+SR)
    for _ in range(cnt):
        i=int((t0+rn.random()**.7*spread)*SR);m=int(rn.uniform(.03,.10)*SR);f=rn.uniform(180,1100);t=np.arange(m)/SR
        if i<n:x[i:i+m]+=(np.sin(TAU*f*t+rn.random()*6)*.5+.8*band(m,f*.7,f*3))*np.exp(-t*60)*rn.uniform(.1,.6)*np.exp(-(i/SR-t0)/spread)
    return x[:n]
TAU=2*np.pi
def put(name,x,peak,loop=0):
    if loop:k=int(loop*SR);w=np.linspace(0,1,k);y=x[:-k].copy();y[:k]=y[:k]*np.sqrt(w)+x[-k:]*np.sqrt(1-w);x=y
    else:x=x.copy();x[-600:]*=np.linspace(1,0,600)
    x=np.tanh(x/np.abs(x).max()*1.5);x*=peak/np.abs(x).max();subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','96k',O+name+'.mp3'],input=x.astype(np.float32).tobytes(),check=True);print(name,round(len(x)/SR,2))
def fx():
    for i in range(2):                                                     # something heavy and burning coming down: tears the air, drops in pitch, louder and louder
        n=int(1.3*SR);t=np.arange(n)/SR;f=(520-90*i)*np.exp(-t*1.15)*(1+.02*wander(n,18,-1,1));ph=np.cumsum(f)/SR;x=(np.sin(TAU*ph)*.16+np.sin(TAU*ph*1.51)*.07)+band(n,160,1500,.8)*wander(n,34,.35,1)+.5*band(n,40,180);put('fall%d'%i,x*(t/1.3)**2.2,.8)
    for i in range(3):
        n=int(2.3*SR);t=np.arange(n)/SR;f0=62-6*i;x=1.3*np.sin(TAU*(f0*.5*t+f0*.05*(1-np.exp(-t*14))*1.6))*ex(n,.003,.34)+1.1*band(n,30,320,1.1)*ex(n,.002,.40)+.9*band(n,300,5200,.6)*ex(n,.001,.05)+.35*band(n,60,700)*ex(n,.05,.8)*wander(n,16,.4,1)+.8*rocks(n,.10,34,1.3)+.25*crack(n,24)*ex(n,.05,.9);put('boom%d'%i,x,.95)
    for i in range(2):n=int(1.1*SR);put('sizz%d'%i,band(n,1500,8500,.2)*ex(n,.01,.32)*wander(n,60,.5,1)+.7*crack(n,60)*ex(n,.01,.4)+.6*band(n,120,900)*ex(n,.004,.10),.7)
    n=int(2.0*SR);put('vent0',(band(n,55,900,.9)*wander(n,22,.55,1)+.25*band(n,900,5000,.4)*wander(n,40,.3,1)+.35*crack(n,40))*ex(n,.07,1.1),.9)
    n=int(3.4*SR);put('fire0',band(n,70,600,.9)*wander(n,11,.35,1)*.8+.16*band(n,700,4200,.3)*wander(n,17,.2,1)+1.0*crack(n,46),.8,.4)
    n=int(2.6*SR);x=.8*band(n,35,260,.9)*wander(n,9,.45,1)
    for q in np.arange(0,2.5,.17):x+=np.roll(rocks(n,0,5,.12),int((q+rn.random()*.05)*SR))*rn.uniform(.4,1)
    put('roll0',x,.85,.3)
    n=int(5*SR);put('surge0',band(n,26,200,.9)*wander(n,5,.55,1)+.34*band(n,220,1900,.7)*wander(n,8,.35,1)+.35*crack(n,26,300,3000)+.4*sum(np.roll(rocks(n,0,8,.4),int(q*SR)) for q in(.4,1.5,2.3,3.6,4.3)),.95,.6)
if W in('all','fx'):fx()
if W in('all','music'):road()
if W in('all','music','run'):run()
