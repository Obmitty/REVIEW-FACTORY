#!/usr/bin/env python3
"""Cuts one Speko recording per scene into audio/<ID>.mp3, by matching the transcript (word timings) to the script.
python3 tools/voice_batch.py plan.json   plan = [{wav, words: transcript.json|null, ids:[...], fx:"lantern"|"echo"|null, only:[...]|null}]
Prints the length and speed of every line and how well the heard words match the script."""
import json,sys,re,os,wave,difflib,subprocess
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));src=open(ROOT+'/index.html',encoding='utf8').read();L={}
for m in re.finditer(r"'?((?:P\d{3}|(?:M1|M2|M3|M4|M5|MT|LA|TK|EL?)-\d{3}|M5-T\d{2}|VS-\d{2}|FB\d-\d{2}|M1-B\d{2}|M4-N\d)[abc]?)'?:\[(?:\"[^\"]+\"|'[^']+'),\"((?:[^\"\\]|\\.)*)\"\]",src):L[m.group(1)]=m.group(2)
for m in re.finditer(r'''\[(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"),'((?:P|M\d-)\d{3}[a-c])'\]''',src):L[m.group(3)+'r']=(m.group(1) or m.group(2)).replace("\\'","'")   # his reply buttons
nm=lambda t:re.sub(r'[^a-z]','',t.lower())
FX={'lantern':',aecho=0.92:0.5:38|83:0.16|0.09,treble=g=1.5:f=5200','echo':',aecho=0.9:0.6:60|130|210:0.2|0.13|0.07'}
for B in json.load(open(sys.argv[1])):
    w=wave.open(B['wav']);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;ids=B['ids']
    h=sr//100;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));v=e>max(.004,.02*np.percentile(e,98))
    if B.get('words'):
        T=json.load(open(B['words']))['words'];b=[nm(t['text']) for t in T];A=[(nm(q),k) for k,i in enumerate(ids) for q in L[i].split() if nm(q)];a=[q for q,_ in A]
        own=list(range(len(b))) if len(b)==len(ids) else [None]*len(b)
        for op,i1,i2,j1,j2 in [] if len(b)==len(ids) else difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
            if op!='insert':
                for j in range(j1,j2):own[j]=A[min(i2-1,i1+(j-j1)*max(1,i2-i1)//max(1,j2-j1))][1]
        # each line's own stretch of time; a boundary sits in the longest quiet stretch between two lines
        W=[(min(T[j]['start_ms'] for j in range(len(b)) if own[j]==k)/1000,max(T[j]['end_ms'] for j in range(len(b)) if own[j]==k)/1000) for k in range(len(ids))];cut=[0]
        for k in range(len(ids)-1):
            lo=int(max(W[k][0]+.12,W[k][1]-.45)*100);hi=int((W[k+1][0]+.35)*100);best=(0,(lo+hi)//2);r=0
            for i in range(lo,min(hi+1,len(v))):
                r=0 if v[i] else r+1
                if r>best[0]:best=(r,i-r//2)
            cut.append(best[1])
        cut.append(len(v))
    else:cut=[0,len(v)]
    for k,i in enumerate(ids):
        if B.get('only') and i not in B['only']:continue
        q=np.where(v[cut[k]:cut[k+1]])[0]
        # a click shorter than 40 ms at either end is not speech
        a0=(cut[k]+q[0])*h;b0=(cut[k]+q[-1]+1)*h;y=x[max(0,a0-int(.05*sr)):b0+int(.14*sr)];g=[];out=[];z=0
        lim=int((B.get('gap') or .8)*100)
        for f in range(0,len(y)-h,h):
            s=y[f:f+h];z=0 if np.sqrt((s**2).mean())>.006 else z+1
            if z<=lim:out.append(s)
        y=np.concatenate(out).copy();rm=np.sqrt((y[np.abs(y)>.01]**2).mean());y*=min(.105/rm,.93/np.abs(y).max());n=int(.008*sr);y[:n]*=np.linspace(0,1,n);y[-n*5:]*=np.linspace(1,0,n*5)
        p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','highpass=f=70'+FX.get(B.get('fx'),'')+',alimiter=limit=0.95','-ac','1','-ar','24000','-b:a','56k',f'{ROOT}/audio/{i}.mp3'],input=y.astype(np.float32).tobytes(),check=True)
        print(f'{i:8}{len(y)/sr:6.2f}s {len(L[i])/(len(y)/sr):5.1f} cps  {L[i][:64]}')
