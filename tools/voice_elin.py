import wave,numpy as np,glob,subprocess,os
D='/tmp/claude-tool-results/*/';A='/home/claude/review-factory/audio/'
def rd(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def f0(x,sr=24000):
    o=[]
    for i in range(0,len(x)-1200,480):
        y=x[i:i+1200]
        if np.sqrt((y**2).mean())<.03: continue
        y=y-y.mean();c=np.correlate(y,y,'full')[1199:];a,b=sr//450,sr//120;k=a+np.argmax(c[a:b])
        if c[k]>.45*c[0]: o.append(12*np.log2(sr/k/200))
    return o
S={'dc9d492b':{'M1-001':(0,.8),'M1-003':(1.45,2.9),'M1-005':(3.7,6.1),'M1-006':(6.5,7.4),'M1-008':(8.2,9.05),'M1-010':(10,13.15),'M1-012':(13.95,15.25),'M1-013':(16.1,17.7),'M1-014':(18,18.85),'M1-016':(19.4,22.6)},
 '0834e242':{'M1-018':(1.6,3.2),'M1-021':(4.6,5.4),'M1-023':(6.5,8.3),'M1-027':(9.3,10.2),'M1-034':(11.35,12.7),'M1-049':(13.6,16.25),'M1-061':(17.2,20.6),'M1-063':(21.2,22)}}
os.makedirs('/tmp/el',exist_ok=True);O=[];N=[]
for t,L in S.items():
    x=rd(glob.glob(D+'*'+t+'.wav')[0])
    for k,(a,b) in L.items():
        y=x[int(a*24000):min(len(x),int(b*24000))];h=240;e=np.sqrt((y[:len(y)//h*h].reshape(-1,h)**2).mean(1));out=[];q=0
        lim={'M1-016':22,'M1-061':26,'M1-005':38,'M1-023':38}.get(k,45)
        for i,v in enumerate(e):
            q=0 if v>.010 else q+1
            if q<=lim: out.append(y[i*h:i*h+h])
        y=np.concatenate(out).copy();rm=np.sqrt((y[np.abs(y)>.01]**2).mean());y*=min(.115/rm,.93/np.abs(y).max());y[:200]*=np.linspace(0,1,200);y[-960:]*=np.linspace(1,0,960)
        subprocess.run(['ffmpeg','-v','error','-y','-i',A+k+'.mp3','-ac','1','-ar','24000','/tmp/el/o.wav']);old=rd('/tmp/el/o.wav')
        po,pn=f0(old),f0(y);O+=po;N+=pn
        print(k,f'len {len(old)/24000:.2f}->{len(y)/24000:.2f}  pitch spread {np.std(po):.1f}->{np.std(pn):.1f}  mean {np.mean(po):.1f}->{np.mean(pn):.1f}')
        w=wave.open('/tmp/el/n.wav','wb');w.setparams((1,2,24000,0,'NONE',''));w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
        subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/el/n.wav','-af','highpass=f=70,alimiter=limit=0.95','-ac','1','-ar','24000','-b:a','56k','/tmp/el/'+k+'.mp3'],check=True)
print('all',np.std(O),np.std(N),np.mean(O),np.mean(N))
