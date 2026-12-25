#!/usr/bin/env python3
"""Cuts Corin's effort and pain sounds out of a recording: python3 tools/grunts.py in.wav atk|hurt [keep,indices]
Writes audio/corin_<kind><n>.mp3. Every sound starts at once (no lead-in), so it lands with the blow."""
import sys,wave,os,subprocess,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));w=wave.open(sys.argv[1]);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
h=sr//200;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));v=e>max(.006,.05*e.max());S=[];i=0
while i<len(v):
    if v[i]:
        j=i;last=i
        while j<len(v) and j-last<30:                       # 0.15 s of quiet ends a sound
            if v[j]:last=j
            j+=1
        if last-i>8:S.append((i,last+1))
        i=j
    else:i+=1
keep=[int(q) for q in sys.argv[3].split(',')] if len(sys.argv)>3 else range(len(S))
for n,k in enumerate(keep):
    a,b=S[k];y=x[max(0,a*h-int(.004*sr)):b*h+int(.05*sr)].copy();y*=.80/np.abs(y).max();y[:40]*=np.linspace(0,1,40);m=int(.04*sr);y[-m:]*=np.linspace(1,0,m)
    z=np.fft.rfft(y*np.hanning(len(y)));f=np.fft.rfftfreq(len(y),1/sr);c=(np.abs(z)*f).sum()/np.abs(z).sum()
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','highpass=f=80','-b:a','64k',f'{R}/audio/corin_{sys.argv[2]}{n}.mp3'],input=y.astype(np.float32).tobytes(),check=True)
    print(sys.argv[2],n,'from',k,'%.2fs'%(len(y)/sr),'at %.2f'%(a*h/sr),'peak %.2f'%e[a:b].max(),'attack %.0fms'%(np.argmax(e[a:b])*5),'bright %d'%c)
