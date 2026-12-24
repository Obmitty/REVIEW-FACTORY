import json,glob,re,os,wave,difflib,subprocess
import numpy as np
D=glob.glob('/tmp/claude-tool-results/*/')[0]
src=open('/home/claude/review-factory/index.html').read()
L={}
for m in re.finditer(r"'?((?:P\d{3}|M1-\d{3})[abc]?)'?:\[[\"'][^\"']+[\"'],\"((?:[^\"\\]|\\.)*)\"\]",src): L[m.group(1)]=m.group(2)
print(len(L),'lines in game')
P=lambda *a:['P%03d'%x if isinstance(x,int) else 'P'+x for x in a]
M=lambda *a:['M1-%03d'%x if isinstance(x,int) else 'M1-'+x for x in a]
B=[('134187477',M(24,26,28,30,31,33,35)),('134273083',M(47,51,53,54,55,57,58,60,64)),('134280989',P(8,10,12,65,67,68)),('134285571',P(13,15,17)),('134291598',P(16,18,'019a','019b','019c')),('134295183',P(42,43)),('134313488',P(49,51,52,54,55,57,59,73,75,76)),('134319982',P(37,39,41,44,70,72)),('134329683',P(9,11,14,66,69,71,74,77)),('134335560',P(38,40)+M(15,17,36,37)),('134343210',P(45,46,47,48,50,53,56,58)),('134350681',M(2,4,9,11,19,20,22)),('134357122',M(25,29,32,48,50,52,56,59,62)),('134369918',M(1,3,5,6,'007a','007b','007c',8,10,12,13)),('134381612',M(14,16,18,21,23,27,34,49,61,63)),('134389175',M(38,40,42)),('134394587',M(39,41,43,45,46)),('134397406',M(44))]
os.makedirs('out',exist_ok=True)
MAN={'134285571':[(.1,.8),(2.4,5.1),(6.7,11.7)],'134295183':[(.1,1.3),(4.4,6.3)],'134319982':[(.2,2.3),(3.4,4.6),(5.5,6.6),(7.4,8.4),(9.6,12.1),(13.0,14.2)],'134350681':[(.3,.7),(3.3,4.6),(6.6,7.0),(9.2,10.4),(12.0,13.2),(14.8,17.3),(19.0,20.2)],'134394587':[(.1,.4),(2.3,3.4),(4.8,5.3),(6.6,8.2),(9.1,13.1)],'134397406':[(.1,7.5)]}
TX=[]
for f in glob.glob(D+'toolu_*.txt'):
    try: d=json.load(open(f));TX.append(d['words'])
    except Exception: pass
nm=lambda t:re.sub(r'[^a-z]','',t.lower())
def words(tag,ids):
    if tag in MAN: return MAN[tag]
    A=[(nm(w),k) for k,i in enumerate(ids) for w in L[i].split() if nm(w)];a=[w for w,_ in A]
    best=max(TX,key=lambda T:difflib.SequenceMatcher(None,a,[nm(t['text']) for t in T],autojunk=False).ratio())
    b=[nm(t['text']) for t in best];sm=difflib.SequenceMatcher(None,a,b,autojunk=False);own=[None]*len(b)
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op!='insert':
            for j in range(j1,j2): own[j]=A[min(i2-1,i1+(j-j1))][1]
        if op!='equal': print('  ?',a[i1:i2],'->',b[j1:j2])
    return [(min(best[j]['start_ms'] for j in range(len(b)) if own[j]==k)/1000,max(best[j]['end_ms'] for j in range(len(b)) if own[j]==k)/1000) for k in range(len(ids))]
n=0;done=set()
for tag,ids in B:
    f=glob.glob(D+f'*1798{tag}*.wav')[0];w=wave.open(f);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    h=sr//100;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));thr=max(0.004,0.02*np.percentile(e,98));v=e>thr
    # speech blocks with the gaps between them
    runs=[];i=0
    while i<len(v):
        if v[i]:
            j=i
            while j<len(v) and v[j:j+12].any(): j+=1
            if j-i>=6: runs.append([i,j])
            i=j
        else:i+=1
    W=words(tag,ids)
    seg=[]
    for k,(t0,t1) in enumerate(W):
        lo=t0-0.22;hi=t1+0.3
        if k: lo=max(lo,(W[k-1][1]+t0)/2)
        if k<len(W)-1: hi=min(hi,(t1+W[k+1][0])/2)
        idx=[z for z,(a,b) in enumerate(runs) if b/100>lo and a/100<hi]
        seg.append((idx[0],idx[-1]+1))
    for k in range(1,len(seg)):
        if seg[k][0]<seg[k-1][1]: print('OVERLAP',ids[k-1],ids[k])
    for id_,(q,r) in zip(ids,seg):
        a=max(0,runs[q][0]*h-int(.06*sr));b=min(len(x),runs[r-1][1]*h+int(.14*sr));y=x[a:b].copy()
        parts=[];pa=a
        for zz in range(q,r-1):
            g0,g1=runs[zz][1]*h,runs[zz+1][0]*h
            if g1-g0>.75*sr: parts.append(x[pa:g0+int(.3*sr)]);pa=g1-int(.3*sr)
        parts.append(x[pa:b]);y=np.concatenate(parts).copy()
        rm=np.sqrt((y[np.abs(y)>0.01]**2).mean());y*=min(0.105/rm,0.93/np.abs(y).max())
        z=int(.012*sr);y[:z]*=np.linspace(0,1,z);y[-z*4:]*=np.linspace(1,0,z*4)
        o=wave.open(f'out/{id_}.wav','wb');o.setparams((1,2,sr,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes());o.close()
        print(f"{id_:8} {a/sr:6.2f}-{b/sr:6.2f} {len(L[id_])/((b-a)/sr):5.1f}cps  {L[id_][:60]}");done.add(id_)
print('missing',sorted(set(L)-done))

def solo(tag,id_):
    global x
    f=glob.glob(D+f'*1798{tag}*.wav')[0];w=wave.open(f);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    i=np.where(np.abs(x)>0.012)[0];y=x[max(0,i[0]-1200):i[-1]+3000].copy();rm=np.sqrt((y[np.abs(y)>0.01]**2).mean());y*=min(0.105/rm,0.93/np.abs(y).max())
    o=wave.open(f'out/{id_}.wav','wb');o.setparams((1,2,sr,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes());o.close()
solo('134487820','P042');solo('134491390','M1-058');solo('134493651','P019c')
A='/home/claude/review-factory/audio/'
think={'P046','P047','P048'};vis={'M1-038','M1-039','M1-040','M1-041','M1-042','M1-043','M1-045','M1-046'}
for f in sorted(glob.glob('out/*.wav')):
    k=os.path.basename(f)[:-4];af='highpass=f=70'
    if k in think: af+=',lowpass=f=6500,aecho=0.9:0.5:45|90:0.22|0.12'
    if k in vis: af+=',aecho=0.9:0.6:60|130|210:0.2|0.13|0.07'
    if k=='M1-044': af+=',asetrate=24000*0.86,aresample=24000,atempo=1.1,bass=g=4:f=110,aecho=0.9:0.6:50|120|220:0.28|0.18|0.1'
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',af+',alimiter=limit=0.95','-ac','1','-ar','24000','-b:a','56k',A+k+'.mp3'],check=True)
f=glob.glob(D+'*1798134748734*.wav')[0];w=wave.open(f);sr=24000;x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
for k,ps in {'P019ar':[(0,1.12)],'P019br':[(2.297,3.165)],'P019cr':[(4.341,6.362)],'M1-007ar':[(7.225,8.485),(9.411,11.185)],'M1-007br':[(12.007,12.533)],'M1-007cr':[(13.437,99)]}.items():
    out=[]
    for a,b in ps: out+=[x[int(max(0,a-.06)*sr):int((b+.12)*sr)],np.zeros(int(.25*sr),np.float32)]
    y=np.concatenate(out[:-1]).copy();rm=np.sqrt((y[np.abs(y)>0.01]**2).mean());y*=min(0.105/rm,0.93/np.abs(y).max());o=wave.open('r.wav','wb');o.setparams((1,2,sr,0,'NONE',''));o.writeframes((y*32767).astype(np.int16).tobytes());o.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i','r.wav','-af','highpass=f=70,alimiter=limit=0.95','-ac','1','-b:a','56k',A+k+'.mp3'],check=True)
