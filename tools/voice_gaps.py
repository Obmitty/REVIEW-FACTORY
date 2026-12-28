#!/usr/bin/env python3
"""Cuts one recording of several lines by aligning it to the words (pocketsphinx, offline, no transcript needed); the cut falls in the longest silence between two lines.
plan.json = [{wav, ids:[ids, or "=text" for something to throw away], fx:"echo"|null}]; words from tools/extra_lines.json.   python3 tools/voice_gaps.py plan.json"""
import sys,json,wave,subprocess,os,re,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));src=open(ROOT+'/tools/mouths.py').read();exec(src[:src.index('def make(i)')].replace("os.path.abspath(__file__)","'"+ROOT+"/tools/x.py'"))
FX={'lantern':',aecho=0.92:0.5:38|83:0.16|0.09,treble=g=1.5:f=5200','echo':',aecho=0.9:0.6:60|130|210:0.2|0.13|0.07'}
def align(x,W):
    for w in W:
        if dec.lookup_word(w) is None:dec.add_word(w,EXTRA.get(w) or guess(w),True)
    rng=np.random.default_rng(1)
    for nz_,g in((0,1),(6,1),(10,.6),(20,1.4),(4,.4),(40,1)):
        z=np.clip(x.astype(float)*g+rng.normal(0,nz_+.01,len(x)),-32767,32767).astype(np.int16).tobytes()
        try:
            dec.set_align_text(' '.join(W));dec.start_utt();dec.process_raw(z,full_utt=True);dec.end_utt()
            if dec.hyp() is None:continue
            S=[(q.start_frame/100,(q.end_frame+1)/100) for q in dec.seg() if not re.match(r'[<\[+]',q.word)]
            if len(S)==len(W):return S
        except Exception:pass
if __name__=='__main__':
  for B in json.load(open(sys.argv[1])):
    w=wave.open(B['wav']);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;h=sr//100;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));v=e>max(.004,.02*np.percentile(e,98))
    X=[i[1:] if i[0]=='=' else T[i] for i in B['ids']];N=[len(words(t)) for t in X];S=align(pcm(B['wav']),[q for t in X for q in words(t)]);print(os.path.basename(B['wav'])[-23:],'' if S else 'NOT ALIGNED')
    k=0;R=[]
    if S:
        for n in N:R.append((S[k][0],S[k+n-1][1]));k+=n
    else:                                               # fall back on the longest silences; look at the numbers
        q=np.where(v)[0];g=sorted(sorted([(b-a,a,b) for a,b in zip(q[:-1],q[1:])],reverse=True)[:len(N)-1],key=lambda t:t[1]);st=[q[0]]+[t[2] for t in g];en=[t[1] for t in g]+[q[-1]];R=[(a/100,b/100) for a,b in zip(st,en)];print('   silences',[int(t[0]) for t in g])
    cut=[0]
    for a,b in zip(R[:-1],R[1:]):
        lo=int(max(a[0]+.15,a[1]-.5)*100);hi=min(len(v),int((b[0]+.4)*100));best=(0,(lo+hi)//2);r=0
        for f in range(lo,hi):
            r=0 if v[f] else r+1
            if r>best[0]:best=(r,f-r//2)
        cut.append(best[1])
    cut.append(len(v))
    for i,t,a,b in zip(B['ids'],X,cut[:-1],cut[1:]):
        if i[0]=='=':continue
        q=np.where(v[a:b])[0];y=x[max(0,(a+q[0])*h-int(.05*sr)):(a+q[-1]+1)*h+int(.14*sr)];o=[];z=0
        for f in range(0,len(y)-h,h):
            s=y[f:f+h];z=0 if np.sqrt((s**2).mean())>.006 else z+1
            if z<=70:o.append(s)                    # no pause inside a line longer than .7 s
        y=np.concatenate(o).copy();rm=np.sqrt((y[np.abs(y)>.01]**2).mean());y*=min(.105/rm,.93/np.abs(y).max());n=int(.008*sr);y[:n]*=np.linspace(0,1,n);y[-n*5:]*=np.linspace(1,0,n*5)
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','highpass=f=70'+FX.get(B.get('fx') or '','')+',alimiter=limit=0.95','-ac','1','-ar','24000','-b:a','56k',f'{ROOT}/audio/{i}.mp3'],input=y.astype(np.float32).tobytes(),check=True)
        c=len(t)/(len(y)/sr);print(f'  {i:15}{len(y)/sr:6.2f}s {c:5.1f} cps','  <<<' if not 8<c<24 else '',t[:50])
