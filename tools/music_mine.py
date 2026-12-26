"""The Ashen Quarries (27 Dec 2026): three original pieces on sampled instruments. mine = slow percussion and low strings; mine_run = the same key at a run, strings trembling; daylight = warm, swelling, D major (also the first flashback).
Samples as in music_salt.py (FluidR3_GM, CC BY 3.0). python3 tools/music_mine.py <folder for the samples>  ->  music/mine.mp3, mine_run.mp3, daylight.mp3 (all loop)"""
import sys,os,re,base64,subprocess,urllib.request,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=sys.argv[1];SR=44100;N='C Db D Eb E F Gb G Ab A Bb B'.split();SF={};NT={}
def smp(ins,m):
    if (ins,m) in NT:return NT[ins,m]
    if ins not in SF:
        f=f'{D}/sf_{ins}.js'
        if not os.path.exists(f):urllib.request.urlretrieve(f'https://raw.githubusercontent.com/gleitz/midi-js-soundfonts/gh-pages/FluidR3_GM/{ins}-mp3.js',f)
        SF[ins]=dict(re.findall(r'"([A-G]b?\d)": "data:audio/mp3;base64,([^"]+)"',open(f).read()))
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-ac','1','-ar',str(SR),'-f','f32le','-'],input=base64.b64decode(SF[ins][N[m%12]+str(m//12-1)]),capture_output=True,check=True).stdout,np.float32);NT[ins,m]=x;return x
class P:
    def __init__(s,sec,seed):s.L=int(sec*SR);s.T=SR*6;s.o=np.zeros((s.L+s.T,2));s.w=np.zeros(s.L+s.T);s.r=np.random.default_rng(seed)
    def n(s,ins,m,t,d,v,pan=0,att=.004,rel=.3,wet=.35,swell=0):
        x=smp(ins,m);n=min(len(x),int((d+rel)*SR));y=x[:n].astype(float).copy();a=max(1,int(att*SR));y[:a]*=np.linspace(0,1,a)**1.4;r=min(n,int(rel*SR));y[-r:]*=np.linspace(1,0,r)**1.5
        if swell:y*=1-swell+swell*np.sin(np.pi*np.linspace(.05,.95,n))
        i=max(0,int((t+s.r.normal(0,.006))*SR));y=y[:len(s.o)-i]*v;s.o[i:i+len(y),0]+=y*np.sqrt(.5-pan/2);s.o[i:i+len(y),1]+=y*np.sqrt(.5+pan/2);s.w[i:i+len(y)]+=y*wet
    def out(s,name,db,dec=2.0,cut=2300):
        n=int(3.4*SR);t=np.arange(n)/SR
        for c in(0,1):
            ir=s.r.normal(size=n)*np.exp(-t*dec);F=np.fft.rfft(ir);f=np.fft.rfftfreq(n,1/SR);ir=np.fft.irfft(F/(1+(f/cut)**2)*(f/(f+90)));ir/=np.sqrt((ir**2).sum());m=len(s.w)+n;s.o[:,c]+=np.fft.irfft(np.fft.rfft(s.w,m)*np.fft.rfft(ir,m),m)[:len(s.w)]*.9
        s.o[:s.T]+=s.o[s.L:s.L+s.T];x=s.o[:s.L];x=x*(10**(db/20)/np.sqrt((x**2).mean()));x=np.tanh(x*1.05)/1.05;print(name,'%.1fs peak %.2f'%(s.L/SR,abs(x).max()))
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','128k',f'{R}/music/{name}.mp3'],input=x.astype(np.float32).tobytes(),check=True)
B=3.6;p=P(24*B,3);Lo=[38,38,41,40,38,38,36,37]          # D minor, one slow blow at a time
for b in range(24):
    t=b*B;r=Lo[b//3%8]
    p.n('timpani',38 if b%4!=3 else 36,t,2.4,.55,rel=1.2,wet=.6);p.n('timpani',38,t+B*.375,1,.22,rel=.9,wet=.6)
    if b%2:p.n('timpani',41,t+B*.75,1,.26,rel=.9,wet=.6)
    p.n('woodblock',[60,55,63][b%3],t+B*.5,.3,.10,pan=.5 if b%2 else -.5,wet=1.0)
    if b%3==0:p.n('contrabass',r,t,B*2.9,.42,att=.6,rel=1.4,wet=.4);p.n('cello',r+12,t,B*2.9,.20,pan=.2,att=.9,rel=1.4,wet=.5,swell=.4)
    if b%6==4:p.n('tubular_bells',62 if b%12==4 else 57,t+B*.25,3,.07,pan=-.35,rel=2,wet=1.0)
for t0,row in((6,[(62,2),(65,1),(64,3)]),(12,[(57,2),(62,1),(60,1),(61,2)]),(18,[(65,1.5),(64,1.5),(62,3)])):
    t=t0*B
    for m,d in row:p.n('cello',m-5+5,t,d*B*.95,.17,pan=-.15,att=.35,rel=.8,wet=.7,swell=.5);t+=d*B
p.out('mine',-22.5)
B=1.76;p=P(32*B,5);H=[38,38,41,36,38,38,43,45]
for b in range(32):
    t=b*B;r=H[b//2%8]
    for k,v in((0,.55),(.75,.26),(1.5,.36),(2,.42),(2.75,.26),(3.5,.36)):p.n('timpani',38 if r in(38,41) else 36 if r==36 else 40,t+k*B/4,.5,v,rel=.4,wet=.35)
    for k in range(8):p.n('contrabass',r,t+k*B/8,B/8*.8,.32 if k%2==0 else .2,rel=.09,wet=.15);p.n('cello',r+12,t+k*B/8,B/8*.8,.22 if k%4==0 else .13,pan=.2,rel=.09,wet=.2)
    for m in(r+24,r+(27 if r in(38,43) else 28)):p.n('tremolo_strings',m,t,B,.13,pan=-.3,att=.1,rel=.3,wet=.45)
    if b%8==6:p.n('taiko_drum',45,t+B*.5,1,.5,wet=.5);p.n('taiko_drum',45,t+B*.75,1,.6,wet=.5)
for t0,row in((8,[(62,2),(65,1),(64,1),(62,2),(57,2)]),(16,[(65,2),(67,1),(69,1),(70,2),(69,2)]),(24,[(74,2),(72,1),(70,1),(69,2),(61,2)])):
    t=t0*B
    for m,d in row:p.n('french_horn',m-12,t,d*B*.95,.30,pan=.1,att=.05,rel=.3,wet=.5,swell=.25);t+=d*B
p.out('mine_run',-20.5,2.8)
B=3.0;p=P(24*B,8);C=[(38,[62,66,69]),(43,[62,67,71]),(47,[62,66,71]),(45,[61,64,69]),(43,[59,62,67]),(42,[57,62,66]),(40,[59,64,67]),(45,[61,64,69])]
for b in range(24):
    t=b*B;lo,tr=C[b%8];g=[.55,.8,1.0][b//8]
    p.n('contrabass',lo,t,B,.28*g,att=.3,rel=.9);p.n('cello',lo+12,t,B,.20*g,pan=.2,att=.35,rel=.9,wet=.5)
    for i,m in enumerate(tr):p.n('string_ensemble_1',m,t,B*1.02,.13*g,pan=-.35+.35*i,att=.5,rel=1.1,wet=.6);p.n('orchestral_harp',m+(12 if b>=8 else 0),t+i*B/6+(B/2 if b%2 else 0),1.6,.15,pan=.4,rel=1.2,wet=.6)
    if b>=16:p.n('french_horn',tr[0]-12,t,B,.22,pan=-.2,att=.2,rel=.8,wet=.6);p.n('timpani',38 if b%2==0 else 45,t,1,.14,rel=1,wet=.6)
M=[[(69,2),(66,1)],[(67,1),(71,2)],[(74,2),(73,.5),(71,.5)],[(69,3)],[(71,1),(69,1),(67,1)],[(66,2),(62,1)],[(64,1),(67,1),(71,1)],[(69,3)]]
for o,ins,up,v in((0,'flute',0,.16),(8,'violin',0,.17),(16,'violin',12,.15),(16,'french_horn',-12,.18)):
    for b,row in enumerate(M):
        t=(o+b)*B
        for m,d in row:p.n(ins,m+up,t,d*B/3*.97,v,pan=.1,att=.10,rel=.4,wet=.6,swell=.3);t+=d*B/3
p.out('daylight',-21.5)
