"""Saltmarsh's tune (27 Dec 2026): original, played by sampled instruments. Quiet harbour waltz in D: guitar, concertina, flute, cello, harp, bass.
Samples: FluidR3_GM (Frank Wen) via gleitz/midi-js-soundfonts, CC BY 3.0 - keep the credit in CREDITS.md.
python3 tools/music_salt.py <folder for the samples>   ->  music/saltmarsh.mp3   (loops without a seam)"""
import sys,os,re,base64,subprocess,urllib.request,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=sys.argv[1];SR=44100;BAR=2.16;Q=BAR/3;rng=np.random.default_rng(7)
N='C Db D Eb E F Gb G Ab A Bb B'.split();nm=lambda m:N[m%12]+str(m//12-1);SF={};NT={}
def smp(ins,m):
    if (ins,m) in NT:return NT[ins,m]
    if ins not in SF:
        f=f'{D}/sf_{ins}.js'
        if not os.path.exists(f):urllib.request.urlretrieve(f'https://raw.githubusercontent.com/gleitz/midi-js-soundfonts/gh-pages/FluidR3_GM/{ins}-mp3.js',f)
        SF[ins]=dict(re.findall(r'"([A-G]b?\d)": "data:audio/mp3;base64,([^"]+)"',open(f).read()))
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-ac','1','-ar',str(SR),'-f','f32le','-'],input=base64.b64decode(SF[ins][nm(m)]),capture_output=True,check=True).stdout,np.float32)
    NT[ins,m]=x;return x
BARS=44;L=int(BARS*BAR*SR);T=SR*6;out=np.zeros((L+T,2));send=np.zeros(L+T)
def note(ins,m,t,d,v,pan=0,att=.004,rel=.25,wet=.3,swell=0):
    x=smp(ins,m);n=min(len(x),int((d+rel)*SR));y=x[:n].astype(float).copy();a=int(att*SR);y[:a]*=np.linspace(0,1,a)**1.5;r=min(n,int(rel*SR));y[-r:]*=np.linspace(1,0,r)**1.6
    if swell:y*=1-swell+swell*np.sin(np.pi*np.linspace(0.08,.96,n))
    i=max(0,int((t+rng.normal(0,.007))*SR));y*=v*(1+rng.normal(0,.05));y=y[:len(out)-i];out[i:i+len(y),0]+=y*np.sqrt(.5-pan/2);out[i:i+len(y),1]+=y*np.sqrt(.5+pan/2);send[i:i+len(y)]+=y*wet
CH={'D':(38,[57,62,66]),'D/F':(42,[57,62,69]),'G':(43,[59,62,67]),'Bm':(47,[59,62,66]),'A':(45,[57,61,64]),'A7':(45,[55,61,64]),'Fm':(42,[57,61,66]),'Em':(40,[55,59,64]),'Gm':(43,[58,62,67]),'Asus':(45,[57,62,64])}
IN=['D','G','D','Asus'];A1=['D','D/F','G','D','Bm','G','Em','A'];A2=['D','Fm','G','D/F','Em','A7','D','D'];B1=['Bm','Fm','G','D','Em','Bm','G','A'];A3=['D','D/F','G','D','Em','A7','D','D'];C1=['G','D/F','Em','D','G','Gm','D','Asus']
H=IN+A1+A2+B1+A3+C1;assert len(H)==BARS
ma=[[(66,1),(69,1),(71,1)],[(69,2),(66,1)],[(67,1),(71,1),(74,1)],[(69,3)],[(71,1),(74,1),(73,.5),(71,.5)],[(71,1.5),(69,.5),(67,1)],[(64,1),(66,1),(67,1)],[(69,2.4)]]
mb=[[(66,1),(69,1),(71,1)],[(73,2),(69,1)],[(71,1),(74,1),(76,1)],[(78,2),(74,1)],[(76,1),(74,.5),(71,.5),(67,1)],[(69,1.5),(67,.5),(64,1)],[(62,3)],[]]
mc=[[(74,2),(73,.5),(71,.5)],[(69,2),(66,1)],[(67,1),(69,1),(71,1)],[(69,2),(66,1)],[(64,1),(67,1),(71,1)],[(74,2),(71,1)],[(71,1),(69,1),(67,1)],[(69,2.6)]]
md=[[(66,1),(69,1),(71,1)],[(69,2),(74,1)],[(71,1),(67,1),(71,1)],[(69,2),(66,1)],[(64,1),(67,1),(66,1)],[(64,2),(61,1)],[(62,3)],[]]
def tune(ins,bar,M,v,up=0,**k):
    for b,row in enumerate(M):
        t=(bar+b)*BAR
        for m,d in row:note(ins,m+up,t,d*Q*.96,v*(1.06 if t%BAR<.01 else .95),**k);t+=d*Q
for b,c in enumerate(H):
    t=b*BAR;lo,tr=CH[c];sec=0 if b<4 else 1 if b<12 else 2 if b<20 else 3 if b<28 else 4 if b<36 else 5
    pat=[(0,lo+12 if lo<43 else lo),(1,tr[0]),(2,tr[1]),(3,tr[2]),(4,tr[1]),(5,tr[0])]
    for k,m in pat:
        if sec==5 and k in(1,4):continue
        note('acoustic_guitar_nylon',m,t+k*Q/2,Q*2.2,.30*(1.15 if k==0 else .8 if k%2 else .9),pan=-.28,rel=.6,wet=.22)
    if sec in(1,2,3,4):note('acoustic_bass',lo if lo>=40 else lo+12,t,Q*2.6,.26,rel=.3,wet=.08)
    if sec>=2:note('cello',tr[0]-12 if tr[0]-12>=43 else tr[0],t,BAR*1.02,.15,pan=.22,att=.35,rel=.7,wet=.45,swell=.4)
    if sec>=2:note('string_ensemble_1',tr[1],t,BAR*1.02,.075,pan=.3,att=.5,rel=.9,wet=.6)
    if sec in(3,5):
        for k,m in enumerate([tr[0]+12,tr[1]+12,tr[2]+12]):note('orchestral_harp',m,t+k*Q+(.02*k),Q*3,.17,pan=.42,rel=1.0,wet=.5)
cz=dict(pan=.08,att=.05,rel=.16,wet=.34,swell=.35);fl=dict(pan=-.1,att=.06,rel=.2,wet=.5,swell=.35)
tune('accordion',4,ma,.17,**cz);tune('accordion',12,mb,.18,**cz);tune('flute',20,mc,.25,**fl);tune('accordion',28,md,.165,**cz);tune('flute',28,md,.10,12,**fl)
for b,m,d in((12,74,3),(14,71,3),(16,67,3),(21,73,3),(24,71,3),(26,71,3)):note('flute' if b<20 else 'accordion',m-12 if b>=20 else m,b*BAR,d*Q,.07,pan=-.2,att=.2,rel=.5,wet=.5)
for i,m in enumerate((78,74,71,69)):note('flute',m,(36+i*2)*BAR+Q,Q*2.6,.13,**fl)
n=int(2.6*SR);t=np.arange(n)/SR
for c in(0,1):   # a small stone room, dark
    ir=rng.normal(size=n)*np.exp(-t*2.6);F=np.fft.rfft(ir);f=np.fft.rfftfreq(n,1/SR);F*=1/(1+(f/2300)**2)*(f/(f+140));ir=np.fft.irfft(F);ir/=np.sqrt((ir**2).sum());m=len(send)+n;w=np.fft.irfft(np.fft.rfft(send,m)*np.fft.rfft(ir,m))[:len(send)];out[:,c]+=w*.55
out[:T]+=out[L:L+T];x=out[:L]                                                   # what still rings at the end goes under the beginning
r=np.sqrt((x**2).mean());x=x*(10**(-21.8/20)/r);x=np.tanh(x*1.05)/1.05;print('peak %.2f'%np.abs(x).max(),'len %.2f'%(L/SR))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','128k',R+'/music/saltmarsh.mp3'],input=x.astype(np.float32).tobytes(),check=True)
