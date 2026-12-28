#!/usr/bin/env python3
"""Works out how the mouth moves for every recorded line, once, ahead of time.
   python3 tools/mouths.py            all lines
   python3 tools/mouths.py P037 ...   just these
Reads the words from index.html and the voice from audio/<ID>.mp3, lines the two up (pocketsphinx, phone by phone) and writes audio/<ID>.json:
   {"f":30,"d":seconds,"o":"...","w":"..."}   one character per frame, base 36
   o = how far the jaw is open (0 shut, z wide open); w = lips (0 round "oo", i rest, z spread "ee")
M, B and P are written as fully shut. Where the voice is silent the mouth is shut. Needs ffmpeg, pip install pocketsphinx numpy."""
import re,sys,os,json,subprocess
import numpy as np
from pocketsphinx import Decoder,get_model_path
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));FPS=30
src=open(ROOT+'/index.html',encoding='utf8').read()
T={}
for m in re.finditer(r"""(?:'|\b)(P\d{3}[a-c]?|(?:M1|M2|M3|M4|M5|MT|LA|TK|EL?)-\d{3}[a-c]?|M5-T\d{2}|VS-\d{2}|M4-N\d|FB\d-\d{2}[a-c]?|M1-B\d{2})'?:\[(?:"[^"]+"|'[^']+'),"((?:[^"\\]|\\.)*)"\]""",src):T[m.group(1)]=m.group(2)
for m in re.finditer(r"""\['"((?:[^"\\]|\\.)*)"','((?:P|M1-)\d{3}[a-c])'\]""",src):T[m.group(2)+'r']=m.group(1).replace("\\'","'")
for m in re.finditer(r'''\[(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"),'(M[45]-\d{3}[a-c])'\]''',src):T[m.group(3)+'r']=(m.group(1) or m.group(2)).replace("\\'","'")
T.update(json.load(open(ROOT+'/tools/extra_lines.json',encoding='utf8')))   # thank-yous, the courier, side quests
EXTRA={'yarrow':'Y AE R OW','linnet':'L IH N AH T','bracken':'B R AE K AH N','morvane':'M AO R V EY N','saltmarsh':'S AO L T M AA R SH','wayfarer':'W EY F EH R ER','mirrorholm':'M IH R ER HH OW M',"seren's":'S EH R AH N Z',"tide's":'T AY D Z',"town's":'T AW N Z','elin':'EH L IH N','wilf':'W IH L F','hollis':'HH AA L IH S','seren':'S EH R AH N','maud':'M AO D','vale':'V EY L','corin':'K AO R IH N','pip':'P IH P','nell':'N EH L',"dad'd":'D AE D AH D',"d'you":'D Y UW',"kingsfall":'K IH NG Z F AO L',"strap's":'S T R AE P S',"roof's":'R UW F S',"keeper's":'K IY P ER Z',"they'll":'DH EY L','scorched':'S K AO R CH T',"didn't":'D IH D AH N T','undervault':'AH N D ER V AO L T','unkept':'AH N K EH P T','oathwright':'OW TH R AY T'}
V=dict(AA=(1,0),AE=(.92,.45),AH=(.62,.05),AO=(.78,-.7),AW=(.95,-.15),AY=(.95,.3),EH=(.66,.45),ER=(.42,-.3),EY=(.55,.75),IH=(.42,.5),IY=(.34,1),OW=(.62,-.85),OY=(.68,-.6),UH=(.38,-.65),UW=(.3,-1),
 W=(.16,-1),R=(.22,-.45),L=(.34,.1),Y=(.24,.7),HH=(.36,0),M=(0,0),B=(0,0),P=(0,0),F=(.10,.1),V=(.11,.1),TH=(.24,.1),DH=(.24,.1),S=(.14,.45),Z=(.15,.45),SH=(.2,-.6),ZH=(.2,-.6),CH=(.2,-.55),JH=(.2,-.55),T=(.2,.2),D=(.22,.2),N=(.22,.15),NG=(.3,.15),K=(.28,.1),G=(.28,.1),SIL=(0,0))
VOW={'AA','AE','AH','AO','AW','AY','EH','ER','EY','IH','IY','OW','OY','UH','UW'}
B36='0123456789abcdefghijklmnopqrstuvwxyz'
dec=Decoder(lm=None,loglevel='FATAL',beam=1e-80,wbeam=1e-60,pbeam=1e-80)
def words(t):
    t=t.lower().replace('’',"'").replace('—',' ').replace('-',' ')
    return [w.strip("'") for w in re.sub(r"[^a-z' ]",' ',t).split() if w.strip("'")]
def guess(w):
    if w.endswith("'s") and dec.lookup_word(w[:-2]):return dec.lookup_word(w[:-2])+' Z'
    if w.startswith('un') and dec.lookup_word(w[2:]):return 'AH N '+dec.lookup_word(w[2:])
    out=[];i=0;m2={'th':'TH','sh':'SH','ch':'CH','ee':'IY','oo':'UW','ou':'AW','ai':'EY','ea':'IY','ck':'K','ng':'NG'};m1=dict(a='AE',b='B',c='K',d='D',e='EH',f='F',g='G',h='HH',i='IH',j='JH',k='K',l='L',m='M',n='N',o='AO',p='P',q='K',r='R',s='S',t='T',u='AH',v='V',w='W',x='K',y='IY',z='Z')
    while i<len(w):
        if w[i:i+2] in m2:out.append(m2[w[i:i+2]]);i+=2
        elif w[i] in m1:out.append(m1[w[i]]);i+=1
        else:i+=1
    return ' '.join(out)
def pcm(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,check=True).stdout,np.int16)
def phones(x,text):
    ws=words(text)
    for w in ws:
        if dec.lookup_word(w) is None:
            p=EXTRA.get(w) or guess(w);print('   new word',w,p);dec.add_word(w,p,True)
    rng=np.random.default_rng(1);xf=x.astype(float)
    for pad,gain,noise in ((0,1,0),(.2,1,6),(.35,.6,10),(.1,1.6,14),(.5,1,25),(.25,.4,4)):      # a little silence or level change is often all it needs
        z=np.concatenate([np.zeros(int(pad*16000)),xf*gain,np.zeros(int(pad*16000))]);z=np.clip(z+rng.normal(0,noise,len(z)) if noise else z,-32767,32767).astype(np.int16);raw=z.tobytes()
        try:
            dec.set_align_text(' '.join(ws));dec.start_utt();dec.process_raw(raw,full_utt=True);dec.end_utt()
            if dec.hyp() is None:continue
            seg=[(re.sub(r'\(\d\)$','',q.word),q.start_frame/100-pad,(q.end_frame+1-q.start_frame)/100) for q in dec.seg()]
        except Exception:
            continue
        try:
            dec.set_alignment();dec.start_utt();dec.process_raw(raw,full_utt=True);dec.end_utt()
            return [(p.name,p.start/100-pad,p.duration/100) for w in dec.get_alignment() for p in w]
        except Exception:
            out=[]                                    # words found but not their sounds: share each word out
            for w,s0,l in seg:
                ph=(dec.lookup_word(w) or 'SIL').split();wt=[2 if p in VOW else 1 for p in ph];t=s0
                for p,q in zip(ph,wt):out.append((p,t,l*q/sum(wt)));t+=l*q/sum(wt)
            return out
    return None
def make(i):
    x=pcm(f'{ROOT}/audio/{i}.mp3');d=len(x)/16000;n=int(np.ceil(d*FPS))+1
    y=np.concatenate([[0.],np.asarray(x,float)/32768]);cs=np.concatenate([[0],np.cumsum(y*y)])
    def rms(t,w):a=int(np.clip((t-w)*16000,0,len(y)-1));b=int(np.clip((t+w)*16000,a+1,len(y)));return np.sqrt((cs[b]-cs[a])/(b-a))
    E=np.array([rms(k/FPS,.022) for k in range(n)]);pk=np.percentile(E,96)+1e-6;L=np.clip(E/pk,0,1.15);quiet=L<0.045
    P=phones(x,T.get(i,'')) if T.get(i) else None;o=np.zeros(n);w=np.zeros(n)
    if P:
        for k in range(n):
            t=k/FPS;so=sw=ss=0
            for (p,s,l) in P:                       # neighbours pull on each other, as real lips do
                c=s+l/2;q=V.get(p,(0,0));r=max(.035,l*.5)+(.02 if p in VOW else .008);g=np.exp(-((t-c)/r)**2)*(1.3 if p in('M','B','P','UW','W','OW') else 1)
                so+=g*q[0];sw+=g*q[1];ss+=g
            o[k]=so/(ss+.02);w[k]=sw/(ss+.02)
    else:o=.25+.6*L;w[:]=0
    o=o*(0.42+0.68*np.sqrt(np.clip(L,0,1)));o[quiet]=0
    if P:
        for (p,s,l) in P:
            if p in('M','B','P'):
                a=int(round(s*FPS));b=max(a+1,int(round((s+l)*FPS)));k=a+int(np.argmin(L[a:b+1])) if b<n else a
                for j in range(max(0,min(a,k)),min(n,max(b,k+1))):o[j]=0;w[j]*=.4
    # pauses: shut, not hovering
    run=0
    for k in range(n+1):
        if k<n and (quiet[k] or L[k]<.07):run+=1
        else:
            if run>=3:o[max(0,k-run):k]=0;w[max(0,k-run):k]*=.3
            run=0
    o[-1]=0;c=lambda v:B36[int(np.clip(round(v),0,35))]
    json.dump({'f':FPS,'d':round(d,3),'o':''.join(c(v*35) for v in o),'w':''.join(c(18+17*v) for v in w)},open(f'{ROOT}/audio/{i}.json','w'),separators=(',',':'))
    return P,L
if __name__=='__main__':
    ids=sys.argv[1:] or sorted(f[:-4] for f in os.listdir(ROOT+'/audio') if f.endswith('.mp3'))
    bad=0
    for i in ids:
        P,L=make(i)
        if not P:bad+=1;print(i,'loudness only:',T.get(i))
    print(len(ids),'lines,',bad,'without words')
