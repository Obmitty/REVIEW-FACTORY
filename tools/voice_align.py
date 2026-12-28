# one "word" per line: dynamic programming over the heard words, so repeated short words cannot pull a line apart
import json,re,sys,subprocess,difflib
s=open('index.html',encoding='utf8').read()
def T(k):
    m=re.search(r"'?%s'?:\[[\"']\w+[\"'],\"((?:[^\"\\]|\\.)*)\"\]"%re.escape(k),s);return m.group(1)
nm=lambda t:re.sub(r'[^a-z]','',t.lower())
pl=json.load(open(sys.argv[1]));out=[]
for n,B in enumerate(pl):
    W=json.load(open(B['words']))['words'];b=[nm(w['text']) for w in W];ids=B['ids'];Q=[' '.join(nm(x) for x in T(k).replace('-',' ').split() if nm(x)) for k in ids]
    N=len(b);INF=1e9;C=[[INF]*(N+1) for _ in range(len(ids)+1)];P=[[0]*(N+1) for _ in range(len(ids)+1)];C[0][0]=0
    for i in range(1,len(ids)+1):
        for j in range(1,N+1):
            for k in range(max(0,j-26),j):
                if C[i-1][k]<INF:
                    c=C[i-1][k]+(1-difflib.SequenceMatcher(None,Q[i-1],' '.join(b[k:j]),autojunk=False).ratio())*(len(Q[i-1])+6)
                    if c<C[i][j]:C[i][j]=c;P[i][j]=k
    j=N;R=[]
    for i in range(len(ids),0,-1):k=P[i][j];R.append((k,j));j=k
    R.reverse();ws=[dict(text='x',start_ms=W[a]['start_ms'],end_ms=W[z-1]['end_ms']) for a,z in R]
    for i,(a,z) in zip(ids,R):print(i,'|',T(i)[:50],'|',' '.join(w['text'] for w in W[a:z]))
    f=f'/tmp/lw{n}.json';json.dump({'words':ws},open(f,'w'));out.append(dict(B,words=f))
json.dump(out,open('/tmp/lwp.json','w'))
